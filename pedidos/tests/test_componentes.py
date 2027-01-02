"""15-02, etapa B: piezas comunes, encabezado único, aviso de error y sección del menú.

Las pruebas de `EncabezadosDeSiempreTests` son de caracterización: fijan el título, la bajada y las acciones
que cada pantalla ya tenía, para que el paso al parcial no cambie nada de eso.
"""
import re
import tempfile
from pathlib import Path
from unittest import mock

from django import forms
from django.conf import settings
from django.contrib.messages.storage.base import Message
from django.template import Context, Template, TemplateSyntaxError
from django.template.loader import render_to_string
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import URLPattern, resolve

from pedidos import urls

from . import ayudas
from .factorias import crear_cliente, crear_superusuario
from .test_parciales import MENU, SUPERUSUARIO, dibujar, enlaces_activos, texto
from .test_plantillas_y_estaticos import _PantallasDibujadas, _plantillas

ITEM_FALLIDO_TITULO = 'No pudimos guardar el detalle de productos.'

# Rutas que no están en el menú -> la sección que deben abrir (decisión del 2026-12-25).
SECCION_DE_RUTA = {
    'detalle_pedido': 'menu-pedidos', 'editar_pedido': 'menu-pedidos', 'eliminar_pedido': 'menu-pedidos',
    'duplicar_pedido': 'menu-pedidos',
    'editar_cliente': 'menu-clientes', 'eliminar_cliente': 'menu-clientes',
    'detalle_cotizacion': 'menu-cotizaciones', 'editar_cotizacion': 'menu-cotizaciones',
    'eliminar_cotizacion': 'menu-cotizaciones', 'convertir_a_pedido': 'menu-cotizaciones',
    'detalle_producto': 'menu-productos', 'editar_producto': 'menu-productos',
    'eliminar_producto': 'menu-productos',
    'ingresar_pago': 'menu-pagos', 'detalle_pago': 'menu-pagos', 'editar_pago': 'menu-pagos',
    'eliminar_pago': 'menu-pagos',
}
# Rutas que no dibujan una pantalla con menú.
RUTAS_SIN_PANTALLA = {
    'robots_txt', 'favicon_ico', 'detalle_pedido_antiguo', 'cambiar_estado', 'api_crear_cliente_rapido',
    'api_crear_producto_rapido', 'exportar_cotizacion_pdf', 'generar_respaldo_bd', 'descargar_respaldo_bd',
}
# Pantallas cuyo título va dentro de su tarjeta central: no llevan el encabezado de página.
RUTAS_CON_TITULO_EN_TARJETA = {
    'eliminar_pedido', 'duplicar_pedido', 'eliminar_cliente', 'eliminar_cotizacion', 'convertir_a_pedido',
    'eliminar_producto', 'eliminar_pago', 'login',
}


def parcial(nombre, **contexto):
    return render_to_string(f'partials/{nombre}', contexto)


class PantallasRecogidas(_PantallasDibujadas):
    """Dibuja todas las pantallas y guarda su HTML: {(ruta o estado): html}."""

    def recoger(self):
        self.paginas = {}
        with tempfile.TemporaryDirectory() as temporal:
            (Path(temporal) / 'backups').mkdir()
            with override_settings(BASE_DIR=Path(temporal)):
                self._comprobar_pantallas()
        return self.paginas

    def _comprobar(self, url, estado=200):
        respuesta = self.client.get(url)
        self.assertEqual(respuesta.status_code, estado, url)
        nombre = resolve(url).url_name if estado == 200 else str(estado)
        self.paginas.setdefault(nombre, []).append(respuesta.content.decode('utf-8'))


class UnSoloTituloTests(PantallasRecogidas, TestCase):

    def test_cada_pantalla_tiene_exactamente_un_h1(self):
        for nombre, paginas in self.recoger().items():
            for html in paginas:
                with self.subTest(pantalla=nombre):
                    self.assertEqual(len(re.findall(r'<h1[\s>]', html)), 1)

    def test_el_encabezado_comun_esta_en_cada_pantalla_salvo_las_de_tarjeta(self):
        for nombre, paginas in self.recoger().items():
            esperado = 0 if nombre in RUTAS_CON_TITULO_EN_TARJETA or nombre in ('404', '500') else 1
            for html in paginas:
                with self.subTest(pantalla=nombre):
                    self.assertEqual(len(re.findall(r'<header data-encabezado\b', html)), esperado)


class SeccionDelMenuTests(PantallasRecogidas, TestCase):

    def test_cada_pantalla_fuera_del_menu_abre_su_seccion_y_no_marca_enlace(self):
        paginas = self.recoger()
        for nombre, seccion in SECCION_DE_RUTA.items():
            with self.subTest(ruta=nombre):
                html = paginas[nombre][0]
                marcadas = re.findall(r'<div id="(menu-[a-z]+)" class="accordion-content[^"]*" data-seccion-actual', html)
                self.assertEqual(marcadas, [seccion])
                self.assertEqual(enlaces_activos(html), [])

    def test_en_las_pantallas_del_menu_manda_el_enlace(self):
        for nombre, (acordeon, _) in MENU.items():
            with self.subTest(ruta=nombre):
                html = dibujar('base.html', nombre, usuario=SUPERUSUARIO)
                self.assertNotIn('data-seccion-actual', html)
                self.assertEqual([a for a, _ in enlaces_activos(html)], [acordeon])

    def test_toda_ruta_con_pantalla_esta_en_el_menu_o_tiene_seccion(self):
        nombres = {patron.name for patron in urls.urlpatterns if isinstance(patron, URLPattern)}
        sin_lugar = nombres - set(MENU) - set(SECCION_DE_RUTA) - RUTAS_SIN_PANTALLA
        self.assertEqual(sin_lugar, set(), 'una pantalla nueva necesita su sección en componentes.py')

    def test_index_js_abre_la_seccion_marcada(self):
        codigo = (Path(settings.BASE_DIR) / 'static/js/index.js').read_text(encoding='utf-8')
        self.assertIn('.accordion-content[data-seccion-actual]', codigo)


class EncabezadosDeSiempreTests(PantallasRecogidas, TestCase):
    """Caracterización: título, bajada y acciones de cada pantalla, como antes del parcial."""

    TITULOS = {
        'dashboard': ('Panel de Control', 'Visión estratégica y métricas de rendimiento.',
                      ['/pagos/estadisticas/', '/pedidos/trabajo-semanal/']),
        'lista_pedidos': ('Gestión de Pedidos', 'Administra y realiza el seguimiento de todos los trabajos.',
                          ['/pedidos/nuevo/']),
        'crear_pedido': ('Registrar Nuevo Pedido', 'Sigue los pasos para crear la orden de trabajo.', ['/']),
        'editar_pedido': ('Editar Pedido #', 'Modifica los datos del pedido y guarda los cambios.', ['/']),
        'detalle_pedido': ('Pedido #','Información completa y seguimiento del trabajo.',
                           ['/pedidos/lista/', 'data-accion="imprimir"']),
        'trabajo_semanal': ('Trabajo Semanal', 'Pedidos activos ordenados por su fecha de entrega.',
                            ['/pedidos/nuevo/']),
        'estadisticas_pedidos': ('Estadísticas de Pedidos',
                                 'Métricas de rendimiento comercial y eficiencia operacional en la imprenta.', []),
        'lista_clientes': ('Administración de Clientes',
                           'Gestiona la base de datos de tus clientes y sus contactos.', ['/clientes/nuevo/']),
        'crear_cliente': ('Registrar Nuevo Cliente', 'Completa la información para gestionar este cliente.',
                          ['/clientes/lista/']),
        'editar_cliente': ('Editar Cliente', 'Completa la información para gestionar este cliente.',
                           ['/clientes/lista/']),
        'lista_cotizaciones': ('Gestión de Cotizaciones',
                               'Crea, envía y convierte presupuestos en pedidos reales.', ['/cotizaciones/nueva/']),
        'crear_cotizacion': ('Crear Nueva Cotización', 'Prepara una propuesta comercial profesional.',
                             ['/cotizaciones/lista/']),
        'editar_cotizacion': ('Editar Cotización #', 'Prepara una propuesta comercial profesional.',
                              ['/cotizaciones/lista/']),
        'detalle_cotizacion': ('Detalle de Cotización', 'Revisa los detalles antes de enviar o convertir.',
                               ['/cotizaciones/lista/', '/pdf/']),
        'lista_productos': ('Catálogo de Productos', 'Gestiona el inventario de productos y servicios disponibles.',
                            ['/productos/nuevo/']),
        'crear_producto': ('Crear Nuevo Producto', 'Define los detalles del ítem para tu catálogo.',
                           ['/productos/lista/']),
        'editar_producto': ('Editar Producto', 'Define los detalles del ítem para tu catálogo.',
                            ['/productos/lista/']),
        'detalle_producto': ('Ficha del Producto', 'Información técnica y financiera del ítem.',
                             ['/productos/lista/', '/productos/editar/']),
        'lista_pagos': ('Historial de Pagos', 'Registro global de ingresos y flujo de caja.', ['/pagos/ingresar/']),
        'ingresar_pago_general': ('Registrar Nuevo Ingreso',
                                  'Gestiona los flujos de dinero asociados a los pedidos.', ['/pagos/lista/']),
        'ingresar_pago': ('Registrar Nuevo Ingreso', 'Gestiona los flujos de dinero asociados a los pedidos.',
                          ['/pedidos/']),
        'editar_pago': ('Editar Pago #', 'Gestiona los flujos de dinero asociados a los pedidos.', ['/pedidos/']),
        'detalle_pago': ('Detalle del Pago', 'Comprobante de transacción y auditoría.',
                         ['/pagos/lista/', '/pagos/editar/', 'data-accion="imprimir"']),
        'estadisticas_pagos': ('Estadísticas de Pagos',
                               'Gestión de saldos pendientes, flujo de caja y estado de cobranza.',
                               ['/pagos/lista/']),
        'estadisticas_bd': ('Estadísticas de la base de datos',
                            'Cuánto disco queda, cuál es el último respaldo, si la mantención diaria está corriendo y '
                            'cuánto crece la base.', []),
        'respaldar_bd': ('Respaldos de la Base de Datos',
                         'Monitoreo de registros y copias de seguridad de la base de datos MySQL.',
                         ['action="/base_datos/respaldar_bd/accion/"', 'data-bloquear-envio="Generando…"',
                          'data-desbloquear-ms="10000"', 'name="csrfmiddlewaretoken"']),
        'restaurar_bd': ('Restaurar Base de Datos',
                         'Esta acción permite sobrescribir toda la información actual del sistema utilizando un '
                         'archivo de respaldo (.sql). Procede con extrema precaución.', []),
    }

    def test_cada_encabezado_conserva_su_titulo_su_bajada_y_sus_acciones(self):
        paginas = self.recoger()
        for nombre, (titulo, bajada, acciones) in self.TITULOS.items():
            with self.subTest(ruta=nombre):
                # `ingresar_pago` comparte URL base con el ingreso general: el nombre los distingue.
                html = paginas[nombre][0]
                contenido = html.split('<main', 1)[1]
                h1 = re.search(r'<h1[^>]*>(.*?)</h1>', contenido, re.S)
                self.assertIsNotNone(h1)
                self.assertTrue(texto(h1.group(1)).startswith(titulo), texto(h1.group(1)))
                self.assertIn(bajada, texto(contenido))
                for accion in acciones:
                    if accion.startswith(('data-', 'action=', 'name=')):
                        self.assertIn(accion, contenido)
                    else:
                        self.assertRegex(contenido, rf'href="\s*[^"]*{re.escape(accion)}')


class EstadoTests(SimpleTestCase):

    def test_cada_estado_sale_con_su_nombre_y_su_color(self):
        casos = (('PENDIENTE', 'Pendiente', 'bg-red-500'), ('EN_PROCESO', 'En proceso', 'bg-marca'),
                 ('TERMINADO', 'Terminado', 'bg-emerald-500'), ('ANULADO', 'ANULADO', 'bg-slate-400'))
        for valor, nombre, punto in casos:
            with self.subTest(estado=valor):
                html = parcial('_estado.html', estado=valor)
                self.assertEqual(texto(html), nombre)
                self.assertIn(punto, html)
                self.assertIn('aria-hidden="true"', html)


class BotonTests(SimpleTestCase):

    def test_las_tres_variantes(self):
        casos = (('principal', 'bg-marca'), ('secundario', 'border-control'), ('peligro', 'bg-red-600'))
        for variante, clase in casos:
            with self.subTest(variante=variante):
                html = parcial('_boton.html', variante=variante, texto='Guardar')
                self.assertIn('<button type="button"', html)
                self.assertIn(clase, html)
                self.assertIn('min-h-[44px]', html)
                self.assertEqual(texto(html), 'Guardar')

    def test_con_url_es_un_enlace_y_con_tipo_envia(self):
        enlace = parcial('_boton.html', variante='principal', texto='Ir', url='/x/', icono='add-outline')
        self.assertIn('<a href="/x/"', enlace)
        self.assertNotIn('<button', enlace)
        self.assertIn('data-icono="add-outline"', enlace)
        self.assertIn('<button type="submit"', parcial('_boton.html', variante='peligro', texto='Sí', tipo='submit'))


class BotonDeIconoTests(SimpleTestCase):

    def test_lleva_su_nombre(self):
        html = parcial('_boton_icono.html', etiqueta='Cerrar sesión', icono='logout', tipo='submit',
                       clases='text-apoyo')
        self.assertIn('<button type="submit"', html)
        self.assertIn('aria-label="Cerrar sesión"', html)
        self.assertIn('data-icono="logout"', html)
        self.assertIn('text-apoyo', html)
        self.assertEqual(texto(html), '')

    def test_con_url_es_un_enlace_y_el_numero_completa_la_etiqueta(self):
        html = parcial('_boton_icono.html', etiqueta='Ver el pedido', numero=357, url='/pedidos/357/',
                       icono='visibility-outline')
        self.assertRegex(html, r'^\s*<a href="/pedidos/357/" aria-label="Ver el pedido 357"')
        self.assertIn('</a>', html)
        self.assertNotIn('<button', html)
        self.assertNotIn('type=', html)

    def test_cada_uso_entrega_la_etiqueta(self):
        usos = []
        for ruta in _plantillas():
            usos += re.findall(r"""\{%\s*include\s+'partials/_boton_icono\.html'([^%]*)%\}""",
                               ruta.read_text(encoding='utf-8'))
        self.assertTrue(usos, 'nadie usa el botón de ícono: la guardia no revisaría nada')
        for argumentos in usos:
            with self.subTest(argumentos=argumentos):
                self.assertRegex(argumentos, r"""etiqueta=('[^']+'|"[^"]+")""")


class CampoFormularioTests(SimpleTestCase):

    def test_etiqueta_campo_ayuda_y_error(self):
        class Formulario(forms.Form):
            nombre = forms.CharField(label='Nombre', help_text='Como sale en la factura.')

        formulario = Formulario(data={'nombre': ''})
        formulario.is_valid()
        html = parcial('_campo_formulario.html', campo=formulario['nombre'])
        self.assertIn('<label for="id_nombre"', html)
        self.assertIn('name="nombre"', html)
        self.assertIn('id="id_nombre_helptext"', html)
        self.assertIn('id="id_nombre_error"', html)
        self.assertIn('text-critico', html)
        self.assertIn('Como sale en la factura.', html)


class TarjetaTests(SimpleTestCase):

    def test_la_clase_tarjeta_usa_los_tokens(self):
        entrada = (Path(settings.BASE_DIR) / 'frontend/entrada.css').read_text(encoding='utf-8')
        regla = re.search(r'\.tarjeta\s*\{\s*@apply\s+([^;]+);', entrada)
        self.assertIsNotNone(regla, 'frontend/entrada.css no define .tarjeta')
        for clase in ('bg-tarjeta', 'border-linea', 'rounded-tarjeta', 'shadow-suave'):
            self.assertIn(clase, regla.group(1).split())


class BarrasDeTarjetaTests(SimpleTestCase):
    """La barra lateral de una tarjeta se posiciona contra ella: sin `relative`, se va al borde de la página.

    Antes de la etapa A el menú fijo la tapaba.
    """

    def test_cada_barra_queda_dentro_de_su_tarjeta(self):
        patron = re.compile(r'<div[^>]*?class="([^"]*)"\s*>\s*<div class="absolute left-0 top-0 bottom-0 w-1\b')
        total = 0
        for ruta in _plantillas():
            for clases in patron.findall(ruta.read_text(encoding='utf-8')):
                total += 1
                with self.subTest(plantilla=ruta.name, clases=clases[:60]):
                    self.assertIn('relative', clases.split())
        # La 15-09 retiró las 7 franjas que había. Sin ninguna, se comprueba que el patrón seguiría viéndolas.
        muestra = '<div class="relative">\n    <div class="absolute left-0 top-0 bottom-0 w-1 bg-marca"></div>'
        self.assertEqual(patron.findall(muestra), ['relative'], f'la guardia no estaría revisando nada ({total})')


class EtiquetaDeEncabezadoTests(SimpleTestCase):

    def dibujar_etiqueta(self, fuente, **contexto):
        return Template('{% load componentes %}' + fuente).render(Context(contexto))

    def test_titulo_bajada_y_acciones_en_su_lugar(self):
        html = self.dibujar_etiqueta(
            '{% encabezado_pagina clases="print:hidden" %}Título {{ n }}'
            '{% bajada %}Con <strong>fuerza</strong>'
            '{% acciones %}<form method="post">{% csrf_token %}</form>'
            '{% fin_encabezado_pagina %}', n='<b>', csrf_token='abc')
        self.assertRegex(html, r'<header data-encabezado class="[^"]*print:hidden')
        self.assertIn('Título &lt;b&gt;', html)  # lo que venía escapado sigue escapado
        self.assertRegex(html, r'<p[^>]*>Con <strong>fuerza</strong></p>')
        self.assertIn('name="csrfmiddlewaretoken" value="abc"', html)

    def test_sin_bajada_ni_acciones_no_deja_cajas_vacias(self):
        html = self.dibujar_etiqueta('{% encabezado_pagina %}Solo título{% fin_encabezado_pagina %}')
        self.assertEqual(len(re.findall(r'<h1[\s>]', html)), 1)
        self.assertNotIn('<p', html)

    def test_una_seccion_repetida_es_un_error(self):
        with self.assertRaises(TemplateSyntaxError):
            Template('{% load componentes %}{% encabezado_pagina %}a{% bajada %}b{% bajada %}c'
                     '{% fin_encabezado_pagina %}')


class AvisoDeErrorTests(TestCase):

    def test_el_item_fallido_lleva_la_primera_frase_de_titulo(self):
        html = dibujar('base.html', messages=[Message(40, ayudas.TEXTO_ITEM_FALLIDO, extra_tags='con_titulo')])
        self.assertRegex(html, rf'<p class="font-semibold">{ITEM_FALLIDO_TITULO}</p>')
        self.assertEqual(ayudas.texto_de_los_avisos(html), [ayudas.TEXTO_ITEM_FALLIDO])

    def test_un_aviso_sin_marca_no_se_parte(self):
        html = dibujar('base.html', messages=[Message(40, 'Primera frase. Segunda frase.')])
        self.assertIn('Primera frase. Segunda frase.', html)
        self.assertNotIn('font-semibold">Primera frase.</p>', html)

    def test_el_icono_y_la_primera_linea_miden_lo_mismo(self):
        html = dibujar('base.html', messages=[Message(40, 'Algo pasó.')])
        aviso = re.search(r'<div role="alert"[^>]*>.*?</div>', html, re.S).group(0)
        self.assertNotIn('mt-0.5', aviso)
        self.assertIn('leading-5', aviso)
        self.assertRegex(aviso, r'class="icono [^"]*text-xl[^"]*leading-5')

    def test_la_vista_marca_el_item_fallido(self):
        self.client.force_login(crear_superusuario())
        datos = {'cliente': crear_cliente().pk, 'resumen_pedido': 'Con ítem fallido', 'valor_venta': 1_000,
                 'items_json': '[{"producto_id":"999999","cantidad":"1","precio_unitario":1000}]'}

        with self.assertLogs('pedidos.views', 'ERROR'):
            respuesta = self.client.post('/pedidos/nuevo/', ayudas.con_token(self.client, '/pedidos/nuevo/', datos))

        self.assertContains(respuesta, f'<p class="font-semibold">{ITEM_FALLIDO_TITULO}</p>')
        ayudas.assertAviso(self, respuesta, ayudas.TEXTO_ITEM_FALLIDO)
