"""15-09, etapa A · Formulario de pedido (crear y editar) con el sistema de diseño.

Solo cambia lo que se ve. Las dos primeras clases fijan lo que no puede cambiar: los `name` que envía cada
pantalla y sus consultas (medidos antes de tocar la plantilla).
"""
import re
from pathlib import Path

from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from ..models import Pedido
from . import ayudas
from .factorias import (crear_cliente, crear_item_pedido, crear_pago, crear_pedido, crear_producto,
                        crear_superusuario, crear_usuario)

NOMBRES_AL_CREAR = [
    'abono_inicial', 'cliente', 'csrfmiddlewaretoken', 'detalles_pedido', 'fecha_entrega',
    'imagen_referencia', 'items_json', 'metodo_pago', 'resumen_pedido', 'token_envio', 'valor_venta',
]
NOMBRES_AL_EDITAR = [
    'cliente', 'csrfmiddlewaretoken', 'detalles_pedido', 'fecha_entrega', 'imagen_referencia',
    'items_json', 'resumen_pedido', 'valor_venta',
]


def formulario_de(html):
    return re.search(r'<form[^>]*id="pedidoForm".*?</form>', html, re.S).group(0)


def nombres_de(html):
    return sorted(re.findall(r'<(?:input|select|textarea)\b[^>]*?\sname="([^"]+)"', formulario_de(html)))


def pedido_con_datos():
    pedido = crear_pedido(valor_venta=25_000)
    crear_item_pedido(pedido, crear_producto(), cantidad='2.5', precio_unitario=10_000)
    crear_pago(pedido=pedido, monto=5_000)
    return pedido


class CamposQueSeEnvianTests(TestCase):

    def test_al_crear(self):
        for usuario in (crear_usuario(), crear_superusuario()):
            with self.subTest(superusuario=usuario.is_superuser):
                self.client.force_login(usuario)
                html = self.client.get(reverse('crear_pedido')).content.decode()
                self.assertEqual(nombres_de(html), NOMBRES_AL_CREAR)

    def test_al_editar(self):
        self.client.force_login(crear_usuario())
        html = self.client.get(reverse('editar_pedido', args=[pedido_con_datos().pk])).content.decode()
        self.assertEqual(nombres_de(html), NOMBRES_AL_EDITAR)


class ConsultasDelFormularioTests(TestCase):

    def setUp(self):
        for _ in range(3):
            crear_cliente()
            crear_producto()
        self.client.force_login(crear_usuario())

    def test_crear(self):
        with self.assertNumQueries(7):
            self.client.get(reverse('crear_pedido'))

    def test_editar(self):
        # Con un ítem. La vista lee el producto de cada ítem por separado (anterior a la 15-09).
        ruta = reverse('editar_pedido', args=[pedido_con_datos().pk])
        with self.assertNumQueries(8):
            self.client.get(ruta)


def etiqueta_de(html, elemento, atributo):
    """La etiqueta de apertura `<elemento ...>` que lleva ese atributo."""
    coincidencia = re.search(rf'<{elemento}\b[^>]*?{re.escape(atributo)}[^>]*>', html, re.S)
    assert coincidencia, f'no está <{elemento} {atributo}>'
    return coincidencia.group(0)


def texto(html):
    return ' '.join(re.sub(r'<[^>]+>', ' ', html).split())


def seccion(html, identificador, siguiente):
    return html.split(f'id="{identificador}"', 1)[1].split(f'id="{siguiente}"', 1)[0]


class PantallaDeCrearPedidoTests(TestCase):

    def setUp(self):
        self.client.force_login(crear_superusuario())
        self.html = self.client.get(reverse('crear_pedido')).content.decode()
        self.formulario = formulario_de(self.html)

    def test_los_pasos_pendientes_se_leen_y_no_se_distinguen_por_opacidad(self):
        for identificador in ('section-productos', 'section-detalles-pedido', 'section-pago-pedido'):
            with self.subTest(paso=identificador):
                clases = etiqueta_de(self.formulario, 'div', f'id="{identificador}"')
                self.assertNotRegex(clases, r'(?<![\w-])(hidden|opacity-0)(?![\w-])')
                resto = self.formulario.split(f'id="{identificador}"', 1)[1]
                pendiente = etiqueta_de(resto, 'p', 'data-paso-pendiente')
                self.assertNotRegex(pendiente, r'(?<![\w-])hidden(?![\w-])')
                self.assertRegex(resto, r'data-paso-pendiente[^>]*>\s*Completa el paso anterior')
                cuerpo = etiqueta_de(resto, 'div', 'data-paso-cuerpo')
                self.assertRegex(cuerpo, r'(?<![\w-])hidden(?![\w-])')

    def test_cada_paso_lleva_su_numero_en_un_circulo_amarillo_y_sin_franja(self):
        numeros = re.findall(r'<span data-numero-paso class="([^"]*)">\s*(\d)\s*</span>', self.formulario)
        self.assertEqual([numero for _, numero in numeros], ['1', '2', '3', '4'])
        for clases, numero in numeros:
            with self.subTest(paso=numero):
                self.assertIn('bg-marca', clases.split())
                self.assertIn('rounded-completo', clases.split())
        self.assertNotIn('absolute left-0 top-0 bottom-0 w-1', self.formulario)

    def test_cada_tarjeta_contiene_sus_elementos_absolutos(self):
        # Sin `relative`, los textos `sr-only` se ubican contra la página: la alargan y corren la pantalla.
        tarjetas = [clases.split() for clases in re.findall(r'class="([^"]*)"', self.formulario)
                    if 'tarjeta' in clases.split()]
        self.assertEqual(len(tarjetas), 4)
        for clases in tarjetas:
            self.assertIn('relative', clases)

    def test_los_obligatorios_se_dicen_con_texto(self):
        for campo, obligatorio in (('id_cliente', True), ('id_resumen_pedido', True),
                                   ('id_fecha_entrega', False), ('id_valor_venta', False)):
            with self.subTest(campo=campo):
                etiqueta = re.search(rf'<label for="{campo}".*?</label>', self.formulario, re.S)
                self.assertIsNotNone(etiqueta)
                self.assertEqual('(obligatorio)' in texto(etiqueta.group(0)), obligatorio)

    def test_las_altas_rapidas_tienen_sus_etiquetas_unidas_a_su_campo(self):
        for campo, obligatorio in (('new_client_nombre', True), ('new_client_rut', True),
                                   ('new_client_telefono', True), ('new_client_email', False),
                                   ('new_prod_nombre', True), ('new_prod_unidad', False),
                                   ('new_prod_precio', False)):
            with self.subTest(campo=campo):
                etiqueta = re.search(rf'<label for="{campo}".*?</label>', self.formulario, re.S)
                self.assertIsNotNone(etiqueta)
                self.assertEqual('(obligatorio)' in texto(etiqueta.group(0)), obligatorio)

    def test_cancelar_va_abajo_junto_al_principal_y_no_en_el_encabezado(self):
        encabezado = re.search(r'<header data-encabezado.*?</header>', self.html, re.S).group(0)
        self.assertNotIn('Cancelar', texto(encabezado))
        botones = self.formulario.split('data-botones-finales', 1)[1]
        cancelar = botones.index(f'href="{reverse("dashboard")}"')
        self.assertIn('Cancelar', texto(botones))
        # En el DOM va primero y en el celular también: la vista y el teclado siguen el mismo orden (15-10).
        self.assertLess(cancelar, botones.index('id="btn-confirmar-pedido"'))
        contenedor = self.formulario.split('data-botones-finales', 1)[0][-300:] + botones[:300]
        self.assertIn('max-md:flex-col ', contenedor)
        self.assertNotIn('flex-col-reverse', contenedor)

    def test_los_botones_no_fuerzan_mayusculas(self):
        for boton in re.findall(r'<button\b[^>]*>', self.formulario, re.S):
            with self.subTest(boton=boton[:80]):
                self.assertNotRegex(boton, r'(?<![\w-])uppercase(?![\w-])')
        self.assertNotRegex(self.formulario, r'<span class="[^"]*uppercase[^"]*">\s*Agregar')

    def test_la_tabla_de_items_se_arma_en_bloques_en_el_celular(self):
        tabla = etiqueta_de(self.formulario, 'table', 'id="tabla-items"')
        self.assertIn('data-en-bloques', tabla)
        self.assertIn('role="table"', tabla)
        encabezados = re.findall(r'<th\b[^>]*class="([^"]*)"[^>]*>\s*(Cant\.|\$ Unit\.|Total)\s*</th>',
                                 self.formulario)
        self.assertEqual([nombre for _, nombre in encabezados], ['Cant.', '$ Unit.', 'Total'])
        for clases, nombre in encabezados:
            with self.subTest(columna=nombre):
                self.assertIn('text-right', clases.split())

    def test_ningun_texto_baja_de_12_px(self):
        self.assertNotRegex(self.formulario, r'text-\[(?:\d|1[01])px\]')


class PantallaDeEditarPedidoTests(TestCase):

    def setUp(self):
        self.client.force_login(crear_usuario())
        self.pedido = pedido_con_datos()
        Pedido.objects.filter(pk=self.pedido.pk).update(imagen_referencia='pedidos/zz.png')
        self.html = self.client.get(reverse('editar_pedido', args=[self.pedido.pk])).content.decode()
        self.formulario = formulario_de(self.html)

    def test_la_bajada_dice_que_se_esta_editando(self):
        encabezado = texto(re.search(r'<header data-encabezado.*?</header>', self.html, re.S).group(0))
        self.assertIn('Modifica los datos del pedido y guarda los cambios.', encabezado)
        self.assertNotIn('Sigue los pasos', encabezado)

    def test_cancelar_va_solo_abajo_junto_al_principal(self):
        encabezado = re.search(r'<header data-encabezado.*?</header>', self.html, re.S).group(0)
        self.assertNotIn('Cancelar', texto(encabezado))
        botones = self.formulario.split('data-botones-finales', 1)[1]
        self.assertIn('Cancelar', texto(botones))
        self.assertLess(botones.index(f'href="{reverse("dashboard")}"'), botones.index('id="btn-confirmar-pedido"'))

    def test_con_cliente_no_quedan_pasos_pendientes(self):
        pendientes = re.findall(r'<p data-paso-pendiente class="([^"]*)"', self.formulario)
        self.assertEqual(len(pendientes), 3)
        for clases in pendientes:
            self.assertIn('hidden', clases.split())

    def test_la_imagen_actual_sigue_con_su_casilla_para_eliminarla(self):
        self.assertEqual(nombres_de(self.html), sorted(NOMBRES_AL_EDITAR + ['imagen_referencia-clear']))
        etiqueta = etiqueta_de(self.formulario, 'label', 'for="imagen_referencia-clear_id"')
        self.assertIn('text-critico', etiqueta)
        self.assertIn('min-h-[44px]', etiqueta)
        self.assertNotRegex(etiqueta, r'(?<![\w-])uppercase(?![\w-])')

    def test_la_imagen_y_los_pagos_usan_los_tokens_del_sistema(self):
        imagen = self.formulario.split('for="id_imagen_referencia"', 1)[1].split('<input type="file"', 1)[0]
        pagos = self.formulario.split('id="pagos-del-pedido"', 1)[1].split('data-botones-finales', 1)[0]
        for nombre, bloque in (('imagen', imagen), ('pagos', pagos)):
            with self.subTest(bloque=nombre):
                self.assertNotRegex(bloque, r'(slate|neutral|gray|green|red|indigo)-\d{2,3}')

    def test_ingresar_pago_se_puede_tocar_y_no_fuerza_mayusculas(self):
        ruta = reverse('ingresar_pago', args=[self.pedido.pk])
        enlace = etiqueta_de(self.formulario, 'a', f'href="{ruta}"')
        self.assertIn('min-h-[44px]', enlace)
        self.assertNotRegex(enlace, r'(?<![\w-])uppercase(?![\w-])')


class ErroresJuntoAlCampoTests(TestCase):

    def setUp(self):
        self.client.force_login(crear_usuario())
        self.cliente = crear_cliente()

    def enviar(self, **datos):
        ruta = reverse('crear_pedido')
        envio = {'cliente': self.cliente.pk, 'resumen_pedido': 'Trabajo escrito', 'valor_venta': 1_000,
                 'fecha_entrega': '2026-12-31', 'detalles_pedido': '<p>Detalle escrito</p>'}
        envio.update(datos)
        with self.assertLogs('pedidos.views', 'INFO'):
            respuesta = self.client.post(ruta, ayudas.con_token(self.client, ruta, envio))
        self.assertEqual(respuesta.status_code, 200)
        return formulario_de(respuesta.content.decode())

    def assertErrorEnlazado(self, html, campo, elemento, nombre):
        mensaje = re.search(rf'<p id="error-{campo}"[^>]*>.*?</p>', html, re.S)
        self.assertIsNotNone(mensaje, f'sin mensaje para {campo}')
        self.assertIn('role="alert"', mensaje.group(0))
        self.assertIn('data-icono="warning-outline"', mensaje.group(0))
        self.assertTrue(texto(mensaje.group(0)))
        control = etiqueta_de(html, elemento, f'name="{nombre}"')
        self.assertIn(f'aria-describedby="error-{campo}"', control)
        self.assertIn('aria-invalid="true"', control)

    def test_campo_de_django(self):
        html = self.enviar(resumen_pedido='')
        self.assertErrorEnlazado(html, 'resumen_pedido', 'input', 'resumen_pedido')
        self.assertIn('value="2026-12-31"', etiqueta_de(html, 'input', 'name="fecha_entrega"'))
        self.assertIn('Detalle escrito', html)

    def test_abono(self):
        html = self.enviar(abono_inicial=5_000, metodo_pago='DEBITO')
        self.assertErrorEnlazado(html, 'abono_inicial', 'input', 'abono_inicial')
        self.assertIn('value="5000"', etiqueta_de(html, 'input', 'name="abono_inicial"'))
        self.assertIn('value="Trabajo escrito"', etiqueta_de(html, 'input', 'name="resumen_pedido"'))

    def test_imagen(self):
        html = self.enviar(imagen_referencia=SimpleUploadedFile('nota.png', b'esto no es una imagen'))
        self.assertErrorEnlazado(html, 'imagen_referencia', 'input', 'imagen_referencia')


class EstilosDelEditorTests(SimpleTestCase):

    def setUp(self):
        self.css = (Path(settings.BASE_DIR) / 'static/css/index.css').read_text(encoding='utf-8')

    def test_las_listas_se_ven_mientras_se_escribe(self):
        self.assertRegex(self.css, r'\.note-editable ul\s*\{[^}]*list-style:\s*disc')
        self.assertRegex(self.css, r'\.note-editable ol\s*\{[^}]*list-style:\s*decimal')
