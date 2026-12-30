"""15-09, etapa B · Los demás formularios con el sistema de diseño.

Solo cambia lo que se ve. Las dos primeras clases fijan lo que no puede cambiar: los `name` que envía cada
pantalla y sus consultas (medidos antes de tocar las plantillas).
"""
import re
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from ..models import Cotizacion
from . import ayudas
from .factorias import (crear_cliente, crear_cotizacion, crear_item_cotizacion, crear_pago, crear_pedido,
                        crear_producto, crear_superusuario)


def principal(html):
    """El contenido de la pantalla, sin el menú ni la barra (que tienen su propio formulario de salida)."""
    return re.search(r'<main\b.*?</main>', html, re.S).group(0)


def nombres_de(html):
    return sorted(re.findall(r'<(?:input|select|textarea)\b[^>]*?\sname="([^"]+)"', principal(html)))


class Datos(TestCase):
    """Un registro de cada tipo, con los que se abren las pantallas de la etapa B."""

    def setUp(self):
        self.client.force_login(crear_superusuario())
        self.cliente = crear_cliente()
        self.producto = crear_producto()
        self.cotizacion = crear_cotizacion(cliente=self.cliente, valor_total=25_000)
        crear_item_cotizacion(self.cotizacion, self.producto, cantidad='2.5', precio_unitario=10_000)
        self.pedido = crear_pedido(cliente=self.cliente, valor_venta=25_000)
        self.pago = crear_pago(pedido=self.pedido, monto=5_000)

    def ruta(self, pantalla):
        nombre, argumento = {
            'crear_cotizacion': ('crear_cotizacion', None),
            'editar_cotizacion': ('editar_cotizacion', self.cotizacion.pk),
            'convertir_a_pedido': ('convertir_a_pedido', self.cotizacion.pk),
            'duplicar_pedido': ('duplicar_pedido', self.pedido.pk),
            'ingresar_pago_general': ('ingresar_pago_general', None),
            'ingresar_pago': ('ingresar_pago', self.pedido.pk),
            'editar_pago': ('editar_pago', self.pago.pk),
            'crear_cliente': ('crear_cliente', None),
            'editar_cliente': ('editar_cliente', self.cliente.pk),
            'crear_producto': ('crear_producto', None),
            'editar_producto': ('editar_producto', self.producto.pk),
            'restaurar_bd': ('restaurar_bd', None),
        }[pantalla]
        return reverse(nombre, args=[argumento] if argumento else [])

    def html(self, pantalla):
        return self.client.get(self.ruta(pantalla)).content.decode()


COTIZACION = ['cliente', 'csrfmiddlewaretoken', 'detalles', 'fecha_emision', 'items_json', 'resumen',
              'validez', 'valor_total']
PAGO = ['csrfmiddlewaretoken', 'metodo', 'monto', 'nota', 'pedido']
CLIENTE = ['csrfmiddlewaretoken', 'email', 'nombre', 'rut', 'telefono']
PRODUCTO = ['csrfmiddlewaretoken', 'descripcion', 'nombre', 'unidad', 'valor_neto']

NOMBRES = {
    'crear_cotizacion': sorted(COTIZACION + ['token_envio']),
    'editar_cotizacion': COTIZACION,
    'convertir_a_pedido': ['csrfmiddlewaretoken', 'fecha_entrega', 'metodo_pago', 'valor_abonado'],
    'duplicar_pedido': ['csrfmiddlewaretoken', 'fecha_entrega'],
    'ingresar_pago_general': sorted(PAGO + ['token_envio']),
    'ingresar_pago': sorted(PAGO + ['token_envio']),
    'editar_pago': PAGO,
    'crear_cliente': CLIENTE,
    'editar_cliente': CLIENTE,
    'crear_producto': PRODUCTO,
    'editar_producto': PRODUCTO,
    'restaurar_bd': ['archivo_sql', 'confirmacion', 'csrfmiddlewaretoken'],
}


class CamposQueSeEnvianTests(Datos):

    def test_cada_pantalla_envia_los_mismos_campos(self):
        for pantalla, nombres in NOMBRES.items():
            with self.subTest(pantalla=pantalla):
                self.assertEqual(nombres_de(self.html(pantalla)), nombres)

    def test_los_controles_conservan_las_clases_que_activan_sus_guiones(self):
        """`index.js` activa el buscador y el editor por clase."""
        for pantalla, name, clase in (
            ('crear_cotizacion', 'cliente', 'select2'),
            ('editar_cotizacion', 'cliente', 'select2'),
            ('crear_cotizacion', 'detalles', 'summernote-editor'),
            ('ingresar_pago_general', 'pedido', 'select2'),
            ('editar_pago', 'pedido', 'select2'),
            ('crear_producto', 'descripcion', 'summernote-editor'),
        ):
            with self.subTest(pantalla=pantalla, name=name):
                control = re.search(rf'<(?:select|textarea)\b[^>]*name="{name}"[^>]*>', self.html(pantalla))
                self.assertIsNotNone(control)
                clases = re.search(r'class="([^"]*)"', control.group(0))
                self.assertIn(clase, clases.group(1).split() if clases else [])


CONSULTAS = {
    'crear_cotizacion': 7,
    'editar_cotizacion': 7,   # Con un ítem.
    'convertir_a_pedido': 4,
    'duplicar_pedido': 3,
    'ingresar_pago_general': 6,   # Con un pedido en la lista.
    'ingresar_pago': 7,
    'editar_pago': 6,
    'crear_cliente': 2,
    'editar_cliente': 3,
    'crear_producto': 2,
    'editar_producto': 3,
    'restaurar_bd': 2,
}


class ConsultasDeLosFormulariosTests(Datos):

    def test_cada_pantalla_hace_las_mismas_consultas(self):
        for pantalla, cantidad in CONSULTAS.items():
            with self.subTest(pantalla=pantalla), self.assertNumQueries(cantidad):
                self.client.get(self.ruta(pantalla))


def texto(html):
    return ' '.join(re.sub(r'<[^>]+>', ' ', html).split())


def etiqueta_de(html, elemento, atributo):
    """La etiqueta de apertura `<elemento ...>` que lleva ese atributo."""
    coincidencia = re.search(rf'<{elemento}\b[^>]*?{re.escape(atributo)}[^>]*>', html, re.S)
    assert coincidencia, f'no está <{elemento} {atributo}>'
    return coincidencia.group(0)


def clases_de(etiqueta):
    return re.search(r'class="([^"]*)"', etiqueta).group(1).split()


def encabezado_de(html):
    return re.search(r'<header data-encabezado.*?</header>', html, re.S).group(0)


class PantallaComunTests(Datos):

    # Pantalla -> destino de su «Cancelar».
    CANCELAR = {
        'crear_cotizacion': 'lista_cotizaciones',
        'editar_cotizacion': 'lista_cotizaciones',
        'ingresar_pago_general': 'lista_pagos',
        'ingresar_pago': 'detalle_pedido',
        'editar_pago': 'detalle_pedido',
        'crear_cliente': 'lista_clientes',
        'editar_cliente': 'lista_clientes',
        'crear_producto': 'lista_productos',
        'editar_producto': 'lista_productos',
    }

    def test_cancelar_va_solo_abajo_antes_del_principal_en_el_codigo(self):
        for pantalla, destino in self.CANCELAR.items():
            with self.subTest(pantalla=pantalla):
                html = principal(self.html(pantalla))
                self.assertNotRegex(texto(encabezado_de(html)), r'Cancelar|Volver')
                argumentos = [self.pedido.pk] if destino == 'detalle_pedido' else []
                botones = html.split('data-botones-finales', 1)[1]
                enlace = botones.index(f'href="{reverse(destino, args=argumentos)}"')
                self.assertIn('Cancelar', texto(botones))
                self.assertLess(enlace, botones.index('type="submit"'))

    def test_restaurar_cancela_hacia_el_panel(self):
        # Se revisa el enlace: abrirlo correría la mantención diaria del panel.
        html = principal(self.html('restaurar_bd'))
        self.assertIn('data-botones-finales', html)
        botones = html.split('data-botones-finales', 1)[1]
        enlace = re.search(rf'<a href="{reverse("dashboard")}"[^>]*>(.*?)</a>', botones, re.S)
        self.assertIsNotNone(enlace)
        self.assertEqual(texto(enlace.group(1)), 'Cancelar')
        self.assertIn('border-control', clases_de(enlace.group(0).split('>', 1)[0] + '>'))
        self.assertLess(enlace.start(), botones.index('id="btn-alerta-restaurar"'))

    def test_en_el_celular_el_principal_queda_abajo(self):
        # 15-10 (M4): sin invertir la fila, la vista y el teclado siguen el orden del código.
        for pantalla in list(self.CANCELAR) + ['convertir_a_pedido', 'duplicar_pedido', 'restaurar_bd']:
            with self.subTest(pantalla=pantalla):
                botones = etiqueta_de(principal(self.html(pantalla)), 'div', 'data-botones-finales')
                clases = clases_de(botones)
                self.assertTrue({'max-md:flex-col', 'flex-col'} & set(clases), clases)
                self.assertFalse({'max-md:flex-col-reverse', 'flex-col-reverse'} & set(clases), clases)

    def test_los_botones_no_fuerzan_mayusculas_ni_llevan_sombra(self):
        for pantalla in NOMBRES:
            for boton in re.findall(r'<button\b[^>]*>', principal(self.html(pantalla)), re.S):
                with self.subTest(pantalla=pantalla, boton=boton[:90]):
                    self.assertNotRegex(boton, r'(?<![\w-])uppercase(?![\w-])')
                    self.assertNotRegex(boton, r'(?<![\w-])(hover:)?shadow(-(sm|md|lg|xl))?(?![\w-])')

    def test_ningun_texto_baja_de_12_px(self):
        for pantalla in NOMBRES:
            with self.subTest(pantalla=pantalla):
                self.assertNotRegex(principal(self.html(pantalla)), r'text-\[(?:\d|1[01])px\]')

    def test_ningun_gris_claro_que_no_se_lee(self):
        # slate-400 sobre blanco da 2,6:1. Las tarjetas de Reabrir y de confirmación quedan como están.
        for pantalla in [p for p in NOMBRES if p != 'duplicar_pedido']:
            with self.subTest(pantalla=pantalla):
                self.assertNotRegex(principal(self.html(pantalla)), r'(?<![\w:-])text-slate-400(?![\w-])')

    def test_los_obligatorios_se_dicen_con_texto(self):
        casos = {
            'crear_cliente': {'id_nombre': True, 'id_rut': True, 'id_telefono': True, 'id_email': False},
            'crear_producto': {'id_nombre': True, 'id_unidad': True, 'input-neto': True,
                               'id_descripcion': False},
            'ingresar_pago_general': {'id_pedido': True, 'id_monto': True, 'id_metodo': True, 'id_nota': False},
            'crear_cotizacion': {'id_cliente': True, 'id_resumen': True, 'id_detalles': True,
                                 'id_valor_venta': False, 'id_validez': True, 'id_fecha_emision': False},
            'convertir_a_pedido': {'fecha_entrega': True, 'valor_abonado': False},
            'restaurar_bd': {'archivo_sql': True, 'confirmacion': True},
        }
        for pantalla, campos in casos.items():
            html = principal(self.html(pantalla))
            for campo, obligatorio in campos.items():
                with self.subTest(pantalla=pantalla, campo=campo):
                    etiqueta = re.search(rf'<label[^>]*?for="{campo}".*?</label>', html, re.S)
                    self.assertIsNotNone(etiqueta, f'sin etiqueta para {campo}')
                    self.assertEqual('(obligatorio)' in texto(etiqueta.group(0)), obligatorio)

    def test_el_iva_del_producto_se_dice_una_vez(self):
        etiqueta = re.search(r'<label for="input-neto".*?</label>', self.html('crear_producto'), re.S)
        self.assertEqual(texto(etiqueta.group(0)), 'Valor Neto (Sin IVA) (obligatorio)')

    def test_el_archivo_de_restaurar_tiene_etiqueta(self):
        etiqueta = re.search(r'<label for="archivo_sql".*?</label>', self.html('restaurar_bd'), re.S)
        self.assertEqual(texto(etiqueta.group(0)), 'Archivo de respaldo (.sql) (obligatorio)')

    def test_pago_convertir_y_restaurar_usan_los_colores_del_sistema(self):
        for pantalla in ('ingresar_pago', 'editar_pago'):
            with self.subTest(pantalla=pantalla):
                self.assertNotRegex(principal(self.html(pantalla)), r'(blue|rose|emerald|red|yellow-5)-\d')
        abono = principal(self.html('convertir_a_pedido')).split('id="container-abono"', 1)
        self.assertIn('bg-urgente-fondo', abono[0].rsplit('<div', 1)[1])
        restaurar = principal(self.html('restaurar_bd'))
        # El rojo 600 y 700 es el de los botones de peligro (DESIGN.md 5.1); lo demás pasa a `critico`.
        self.assertNotRegex(restaurar, r'-red-(?!600|700)\d')


class PasosDeLaCotizacionTests(Datos):

    def formulario(self, pantalla='crear_cotizacion'):
        return principal(self.html(pantalla))

    def test_los_pasos_pendientes_se_leen(self):
        html = self.formulario()
        for identificador in ('section-productos', 'section-detalles-pedido'):
            with self.subTest(paso=identificador):
                clases = etiqueta_de(html, 'div', f'id="{identificador}"')
                self.assertNotRegex(clases, r'(?<![\w-])(hidden|opacity-0)(?![\w-])')
                resto = html.split(f'id="{identificador}"', 1)[1]
                self.assertRegex(resto, r'data-paso-pendiente[^>]*>\s*Completa el paso anterior')
                self.assertIn('hidden', clases_de(etiqueta_de(resto, 'div', 'data-paso-cuerpo')))

    def test_numero_en_circulo_amarillo_sin_franja_y_tarjetas_con_relative(self):
        html = self.formulario()
        numeros = re.findall(r'<span data-numero-paso class="([^"]*)">\s*(\d)\s*</span>', html)
        self.assertEqual([numero for _, numero in numeros], ['1', '2', '3'])
        for clases, numero in numeros:
            self.assertIn('bg-marca', clases.split())
        self.assertNotIn('absolute left-0 top-0 bottom-0 w-1', html)
        tarjetas = [c.split() for c in re.findall(r'class="([^"]*)"', html) if 'tarjeta' in c.split()]
        self.assertEqual(len(tarjetas), 3)
        for clases in tarjetas:
            self.assertIn('relative', clases)

    def test_la_tabla_se_arma_en_bloques_y_sus_encabezados_van_en_tipo_oracion(self):
        for pantalla in ('crear_cotizacion', 'editar_cotizacion'):
            with self.subTest(pantalla=pantalla):
                html = self.formulario(pantalla)
                tabla = etiqueta_de(html, 'table', 'id="tabla-items"')
                self.assertIn('data-en-bloques', tabla)
                self.assertIn('role="table"', tabla)
                self.assertNotIn('uppercase', clases_de(etiqueta_de(html, 'thead', 'role="rowgroup"')))

    def test_los_titulos_de_las_altas_rapidas_van_en_tipo_oracion(self):
        for pantalla, titulos in (('crear_cotizacion', ('Nuevo cliente', 'Crear nuevo producto (express)')),
                                  ('crear_pedido', ('Crear nuevo cliente (express)',
                                                    'Crear nuevo producto (express)'))):
            html = (principal(self.client.get(reverse(pantalla)).content.decode()))
            hallados = [(texto(t), a) for a, t in re.findall(r'<h[34] class="([^"]*)">(.*?)</h[34]>', html, re.S)]
            for titulo in titulos:
                with self.subTest(pantalla=pantalla, titulo=titulo):
                    clases = dict(hallados).get(titulo)
                    self.assertIsNotNone(clases, hallados)
                    self.assertNotIn('uppercase', clases.split())

    def test_la_tabla_del_pedido_tambien_va_en_tipo_oracion(self):
        html = principal(self.client.get(reverse('crear_pedido')).content.decode())
        self.assertNotIn('uppercase', clases_de(etiqueta_de(html, 'thead', 'role="rowgroup"')))

    def test_el_boton_principal_aparece_con_el_cliente(self):
        self.assertIn('hidden', clases_de(etiqueta_de(self.formulario(), 'button', 'data-paso-accion')))
        boton = etiqueta_de(self.formulario('editar_cotizacion'), 'button', 'data-paso-accion')
        self.assertNotIn('hidden', clases_de(boton))


class ErroresJuntoAlCampoTests(Datos):

    def enviar(self, pantalla, datos, con_token=False):
        ruta = self.ruta(pantalla)
        if con_token:
            datos = ayudas.con_token(self.client, ruta, datos)
        respuesta = self.client.post(ruta, datos)
        self.assertEqual(respuesta.status_code, 200)
        return principal(respuesta.content.decode())

    def assertErrorEnlazado(self, html, campo, elemento, nombre):
        mensaje = re.search(rf'<p id="error-{campo}"[^>]*>.*?</p>', html, re.S)
        self.assertIsNotNone(mensaje, f'sin mensaje para {campo}')
        self.assertIn('role="alert"', mensaje.group(0))
        self.assertIn('data-icono="warning-outline"', mensaje.group(0))
        self.assertTrue(texto(mensaje.group(0)))
        control = etiqueta_de(html, elemento, f'name="{nombre}"')
        self.assertRegex(control, rf'aria-describedby="[^"]*\berror-{campo}\b[^"]*"')
        self.assertIn('aria-invalid="true"', control)

    def test_cliente(self):
        html = self.enviar('crear_cliente', {'nombre': '', 'rut': 'abc', 'telefono': '123'})
        self.assertErrorEnlazado(html, 'nombre', 'input', 'nombre')
        self.assertErrorEnlazado(html, 'rut', 'input', 'rut')
        self.assertIn('value="123"', etiqueta_de(html, 'input', 'name="telefono"'))

    def test_producto(self):
        html = self.enviar('crear_producto', {'nombre': 'ZZ escrito', 'unidad': 'UNITARIO', 'valor_neto': ''})
        self.assertErrorEnlazado(html, 'valor_neto', 'input', 'valor_neto')
        self.assertIn('value="ZZ escrito"', etiqueta_de(html, 'input', 'name="nombre"'))

    def test_pago(self):
        html = self.enviar('ingresar_pago_general',
                           {'pedido': self.pedido.pk, 'monto': '', 'metodo': 'DEBITO', 'nota': 'ZZ nota'},
                           con_token=True)
        self.assertErrorEnlazado(html, 'monto', 'input', 'monto')
        self.assertIn('ZZ nota', html)

    def test_conversion(self):
        html = self.enviar('convertir_a_pedido', {'fecha_entrega': '', 'valor_abonado': '999999'})
        self.assertErrorEnlazado(html, 'fecha_entrega', 'input', 'fecha_entrega')
        self.assertErrorEnlazado(html, 'valor_abonado', 'input', 'valor_abonado')
        self.assertIn('value="999999"', etiqueta_de(html, 'input', 'name="valor_abonado"'))

    def test_reabrir(self):
        html = self.enviar('duplicar_pedido', {'fecha_entrega': '2020-01-01'})
        self.assertErrorEnlazado(html, 'fecha_entrega', 'input', 'fecha_entrega')
        mensaje = re.search(r'<p id="error-fecha_entrega"[^>]*>.*?</p>', html, re.S).group(0)
        self.assertIn('No se creó ningún pedido.', texto(mensaje))
        self.assertIn('value="2020-01-01"', etiqueta_de(html, 'input', 'name="fecha_entrega"'))


class CotizacionSinDetallesTests(Datos):
    """El navegador no puede avisar de un campo que el editor esconde: lo hace el servidor, junto al campo."""

    def test_el_campo_no_lleva_el_required_que_frenaba_el_envio_en_silencio(self):
        for pantalla in ('crear_cotizacion', 'editar_cotizacion'):
            with self.subTest(pantalla=pantalla):
                campo = etiqueta_de(principal(self.html(pantalla)), 'textarea', 'name="detalles"')
                self.assertNotRegex(campo, r'(?<![\w-])required(?![\w-])')

    def test_sin_detalles_no_se_guarda_y_el_error_sale_junto_al_campo(self):
        antes = Cotizacion.objects.count()
        envio = {'cliente': self.cliente.pk, 'resumen': 'ZZ escrito', 'detalles': '', 'valor_total': 7_000,
                 'validez': 15, 'fecha_emision': '2026-12-29',
                 'items_json': ayudas.items_json((self.producto, '1', 7_000))}
        ruta = reverse('crear_cotizacion')
        for pantalla, datos in (('crear_cotizacion', ayudas.con_token(self.client, ruta, envio)),
                                ('editar_cotizacion', envio)):
            with self.subTest(pantalla=pantalla):
                respuesta = self.client.post(self.ruta(pantalla), datos)
                self.assertEqual(respuesta.status_code, 200)
                html = principal(respuesta.content.decode())
                mensaje = re.search(r'<p id="error-detalles"[^>]*>.*?</p>', html, re.S)
                self.assertIsNotNone(mensaje)
                self.assertIn('role="alert"', mensaje.group(0))
                control = etiqueta_de(html, 'textarea', 'name="detalles"')
                self.assertIn('aria-describedby="error-detalles"', control)
                self.assertIn('value="ZZ escrito"', etiqueta_de(html, 'input', 'name="resumen"'))
                self.assertIn('precio_unitario', etiqueta_de(html, 'input', 'name="items_json"'))
        self.assertEqual(Cotizacion.objects.count(), antes)
        self.assertEqual(self.cotizacion.items.count(), 1)


def codigo_estatico(ruta):
    return (Path(settings.BASE_DIR) / ruta).read_text(encoding='utf-8')


class GuionesYEstilosTests(SimpleTestCase):

    def test_el_nombre_del_cliente_se_escribe_como_texto(self):
        codigo = codigo_estatico('static/js/index.js')
        for plantilla in re.findall(r'innerHTML\s*=\s*`[^`]*`', codigo, re.S):
            self.assertNotIn('nombreCliente', plantilla)
        self.assertRegex(codigo, r'\.textContent\s*=\s*nombreCliente\b')

    def test_en_oscuro_los_campos_usan_el_token_elevada(self):
        self.assertNotRegex(codigo_estatico('static/css/index.css'), r'background-color:\s*#262626')
        self.assertNotIn('#262626', codigo_estatico('static/js/index.js'))
