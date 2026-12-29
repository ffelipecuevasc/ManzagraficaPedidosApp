"""Sin código en línea (08-08, bloque A, RDA-034): guardias G40 a G43 y G45 a G48.

Por qué existen
---------------
- La política de contenido estricta no deja correr un `<script>` escrito en la página, un `onclick` ni
  un `style`. Lo bloqueado **no avisa**: un botón no hace nada y una barra se ve completa.
- Un estilo o un manejador nuevo se escribe en un minuto; estas guardias lo detienen antes.
- El editor inserta como HTML lo que recibe: el formulario tiene que entregarle el valor limpio.

Leen código y HTML, así que no prueban lo que hace el navegador: eso son los flujos de la iteración.
G44 (la política misma) llega con el bloque B.
"""
import html as html_estandar
import re
import tempfile
from datetime import timedelta
from pathlib import Path
from unittest import mock

from django.conf import settings
from django.template.loader import render_to_string
from django.test import SimpleTestCase, TestCase, override_settings
from django.utils import timezone

from . import ayudas
from .factorias import (crear_cliente, crear_cotizacion, crear_pago, crear_pedido, crear_producto,
                        crear_superusuario)
from .test_plantillas_y_estaticos import MINIMO_EXTENDS, _PantallasDibujadas, _plantillas

BASE_DIR = Path(settings.BASE_DIR)
JS_PROPIO = BASE_DIR / 'static' / 'js'

# Un `<script>` sin `src` (los bloques de datos `application/json` no se ejecutan y la política no los mira).
PATRON_SCRIPT_EN_LINEA = re.compile(r'<script\b(?![^>]*\bsrc=)(?![^>]*type="application/(?:ld\+)?json")[^>]*>')
PATRON_MANEJADOR = re.compile(r'<[a-zA-Z][^<>]*?\son[a-z]+\s*=')
PATRON_ESTILO_EN_ATRIBUTO = re.compile(r'<[a-zA-Z][^<>]*?\sstyle\s*=')
PATRON_BLOQUE_DE_ESTILO = re.compile(r'<style\b')
PATRON_COMENTARIO_DJANGO = re.compile(r'\{#.*?#\}|\{%\s*comment\s*%\}.*?\{%\s*endcomment\s*%\}', re.DOTALL)
# Una etiqueta de Django lleva `<`, `>` o comillas que confundirían los patrones de atributos.
PATRON_ETIQUETA_DJANGO = re.compile(r'\{%.*?%\}|\{\{.*?\}\}', re.DOTALL)


def _plantillas_del_navegador():
    """Todas las plantillas menos la del PDF: la lee WeasyPrint en el servidor, no el navegador."""
    rutas = [ruta for ruta in _plantillas() if ruta.parent.name != 'pdf']
    assert len(rutas) >= MINIMO_EXTENDS, 'la guardia no estaría revisando nada'
    return rutas


def _fuente(ruta):
    texto = PATRON_COMENTARIO_DJANGO.sub('', ruta.read_text(encoding='utf-8'))
    return PATRON_ETIQUETA_DJANGO.sub('x', texto)


def _culpables(patron):
    return [ruta.relative_to(BASE_DIR).as_posix() for ruta in _plantillas_del_navegador()
            if patron.search(_fuente(ruta))]


class GuardiasDePlantillasTests(SimpleTestCase):
    """G40 a G42: nada escrito en línea en las plantillas que lee el navegador."""

    def test_g40_ningun_script_en_linea(self):
        self.assertEqual(_culpables(PATRON_SCRIPT_EN_LINEA), [])

    def test_g41_ningun_manejador_en_linea(self):
        self.assertEqual(_culpables(PATRON_MANEJADOR), [])

    def test_g42_ningun_atributo_style(self):
        self.assertEqual(_culpables(PATRON_ESTILO_EN_ATRIBUTO), [])

    def test_g42_ningun_bloque_style(self):
        self.assertEqual(_culpables(PATRON_BLOQUE_DE_ESTILO), [])


class GuardiaDePantallasDibujadasTests(_PantallasDibujadas, TestCase):
    """G43: lo mismo sobre el HTML que sale, para cubrir controles de formulario y etiquetas propias."""

    PATRONES = {'script en línea': PATRON_SCRIPT_EN_LINEA, 'manejador on…=': PATRON_MANEJADOR,
                'atributo style': PATRON_ESTILO_EN_ATRIBUTO, 'bloque style': PATRON_BLOQUE_DE_ESTILO}

    def test_g43_ninguna_pantalla_sale_con_codigo_en_linea(self):
        with tempfile.TemporaryDirectory() as temporal:
            (Path(temporal) / 'backups').mkdir()
            with override_settings(BASE_DIR=Path(temporal)):
                self._comprobar_pantallas()

    def _comprobar(self, url, estado=200):
        respuesta = self.client.get(url)
        self.assertEqual(respuesta.status_code, estado, url)
        pagina = respuesta.content.decode('utf-8')
        encontrados = [nombre for nombre, patron in self.PATRONES.items() if patron.search(pagina)]
        self.assertEqual(encontrados, [], url)


# Lo que dejaría una fila anterior a la 04-07 o escrita sin pasar por el formulario.
SUCIO = '<p style="color: red">texto</p><img src="no-existe" onerror="window.marca = 1">'
LIMPIO = '<p>texto</p>'


class ContenidoDelEditorTests(TestCase):
    """G45: los tres campos del editor reciben el valor limpio, sin cambiar lo guardado."""

    def setUp(self):
        self.client.force_login(crear_superusuario())
        self.cliente = crear_cliente()
        self.producto = crear_producto(descripcion=SUCIO)
        self.pedido = crear_pedido(cliente=self.cliente, detalles_pedido=SUCIO, valor_venta=11_900)
        self.cotizacion = crear_cotizacion(cliente=self.cliente, detalles=SUCIO, valor_total=11_900)

    def campos(self):
        return (('detalles_pedido', f'/pedido/editar/{self.pedido.pk}/', self.pedido),
                ('detalles', f'/cotizaciones/editar/{self.cotizacion.pk}/', self.cotizacion),
                ('descripcion', f'/productos/editar/{self.producto.pk}/', self.producto))

    def contenido(self, respuesta, campo):
        pagina = respuesta.content.decode('utf-8')
        encontrado = re.search(rf'<textarea[^>]*\bname="{campo}"[^>]*>(.*?)</textarea>', pagina, re.DOTALL)
        self.assertIsNotNone(encontrado, f'no está el área de texto {campo}')
        return html_estandar.unescape(encontrado.group(1)).strip()

    def test_g45_al_abrir_la_edicion(self):
        for campo, ruta, objeto in self.campos():
            with self.subTest(campo):
                self.assertEqual(self.contenido(self.client.get(ruta), campo), LIMPIO)
                objeto.refresh_from_db()
                self.assertEqual(getattr(objeto, campo), SUCIO, 'abrir el formulario no cambia lo guardado')

    def test_g45_cuando_el_formulario_vuelve_con_errores(self):
        items = ayudas.items_json((self.producto, '1', 11_900))
        envios = {
            'detalles_pedido': {'cliente': self.cliente.pk, 'resumen_pedido': '', 'valor_venta': 11_900,
                                'items_json': items},
            'detalles': {'cliente': self.cliente.pk, 'resumen': '', 'valor_total': 11_900, 'validez': 15,
                         'fecha_emision': '2026-10-15', 'items_json': items},
            'descripcion': {'nombre': '', 'unidad': 'UNITARIO', 'valor_neto': 10_000},
        }
        for campo, ruta, objeto in self.campos():
            with self.subTest(campo):
                respuesta = self.client.post(ruta, {**envios[campo], campo: SUCIO})
                self.assertEqual(respuesta.status_code, 200)
                self.assertEqual(self.contenido(respuesta, campo), LIMPIO)
                objeto.refresh_from_db()
                self.assertEqual(getattr(objeto, campo), SUCIO, 'un envío con errores no guarda nada')


class GuardiaDelEditorTests(SimpleTestCase):
    """G46: el editor se crea sin su cuadro de ayuda, que arma estilos en línea (D5)."""

    def test_g46_index_js_quita_el_cuadro_de_ayuda(self):
        codigo = (JS_PROPIO / 'index.js').read_text(encoding='utf-8')
        self.assertIn('delete modulos.helpDialog', codigo)
        self.assertRegex(codigo, r'modules:\s*modulos')


PATRON_TRAMO = re.compile(r'data-tramo="(\w+)"[^>]*?stroke-dasharray="([^"]*)"', re.DOTALL)
PATRON_BARRA = re.compile(r'<rect data-barra="(\w+)" width="([^"]*)"')


class GraficosSvgTests(TestCase):
    """G47: barras y gráficos muestran los valores del contexto en atributos SVG, sin coma decimal."""

    def setUp(self):
        self.client.force_login(crear_superusuario())
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        (Path(temporal.name) / 'backups').mkdir()
        parche = self.settings(BASE_DIR=Path(temporal.name))
        parche.enable()
        self.addCleanup(parche.disable)

    def pagina(self, url):
        respuesta = self.client.get(url)
        self.assertEqual(respuesta.status_code, 200)
        return respuesta, respuesta.content.decode('utf-8')

    def panel(self):
        # La mantención diaria no es parte de lo que se prueba aquí.
        with mock.patch('pedidos.views.panel.mantencion_si_corresponde'):
            return self.pagina('/')

    def test_g47_panel_con_datos(self):
        uno, otro = crear_cliente(), crear_cliente()
        crear_pedido(cliente=uno, estado='PENDIENTE')
        crear_pedido(cliente=uno, estado='EN_PROCESO')
        crear_pedido(cliente=otro, estado='TERMINADO')

        respuesta, pagina = self.panel()

        tramos = dict(PATRON_TRAMO.findall(pagina))
        for nombre, clave in (('pendientes', 'donut_stop_1'), ('en_proceso', 'donut_stop_2')):
            valor, resto = tramos[nombre].split()
            self.assertEqual((float(valor), resto), (respuesta.context[clave], '100'))
        self.assertEqual([ancho for _, ancho in PATRON_BARRA.findall(pagina)], ['100%', '50%'])

    def test_g47_panel_sin_datos(self):
        _, pagina = self.panel()

        self.assertEqual(dict(PATRON_TRAMO.findall(pagina)), {'pendientes': '0 100', 'en_proceso': '0 100'})
        self.assertEqual(PATRON_BARRA.findall(pagina), [])

    def test_g47_estadisticas_de_pagos(self):
        total = crear_pedido(valor_venta=1_000)
        crear_pago(pedido=total, monto=1_000)
        abonado = crear_pedido(valor_venta=1_000)
        crear_pago(pedido=abonado, monto=100)
        crear_pedido(valor_venta=1_000)

        respuesta, pagina = self.pagina('/pagos/estadisticas/')

        self.assertEqual(dict(PATRON_BARRA.findall(pagina)),
                         {nombre: f'{respuesta.context[f"pct_{nombre}"]}%'
                          for nombre in ('pagados', 'parcial', 'sin_abono')})

    def test_g47_estadisticas_de_pagos_sin_datos(self):
        _, pagina = self.pagina('/pagos/estadisticas/')

        self.assertEqual(dict(PATRON_BARRA.findall(pagina)),
                         {'pagados': '0%', 'parcial': '0%', 'sin_abono': '0%'})

    def test_g47_trabajo_semanal(self):
        for hay_pedido in (False, True):
            with self.subTest(hay_pedido=hay_pedido):
                if hay_pedido:
                    crear_pedido(fecha_entrega=timezone.localdate() - timedelta(days=1))  # atrasado
                respuesta, pagina = self.pagina('/pedidos/trabajo-semanal/')
                self.assertEqual(respuesta.context['nivel_presion'] > 0, hay_pedido)
                # 15-05: el anillo pasó a ser una barra; la medida sigue yendo en un atributo del SVG.
                tramos = dict(re.findall(r'<rect data-tramo="(\w+)" x="[^"]*" width="([^"]*)%"', pagina))
                self.assertEqual(tramos, {'atrasados': '100.0'} if hay_pedido else {})


class ScriptsFueraDeLaPaginaTests(TestCase):
    """G48: lo que estaba en línea vive en su archivo y la pantalla lo pide."""

    def codigo(self, nombre):
        ruta = JS_PROPIO / nombre
        self.assertTrue(ruta.is_file(), f'falta static/js/{nombre}')
        return ruta.read_text(encoding='utf-8')

    def test_g48_el_acceso(self):
        pagina = self.client.get('/accounts/login/').content.decode('utf-8')
        codigo = self.codigo('acceso.js')

        self.assertIn('/static/js/acceso.js', pagina)
        for fragmento in ("getElementById('form-acceso')", "getElementById('btn-acceso')",
                          'preventDefault()', "'pageshow'"):
            self.assertIn(fragmento, codigo)

    def test_g48_el_pedido(self):
        self.client.force_login(crear_superusuario())
        pedido = crear_pedido()
        codigo = self.codigo('pedido_envio.js')

        for fragmento in ("getElementById('pedidoForm')", "getElementById('btn-confirmar-pedido')",
                          'preventDefault()', "'pageshow'"):
            self.assertIn(fragmento, codigo)
        for ruta in ('/pedidos/nuevo/', f'/pedido/editar/{pedido.pk}/'):
            with self.subTest(ruta):
                self.assertIn('/static/js/pedido_envio.js', self.client.get(ruta).content.decode('utf-8'))

    def test_g48_el_producto(self):
        self.client.force_login(crear_superusuario())
        producto = crear_producto()
        codigo = self.codigo('producto_bruto.js')

        for fragmento in ("getElementById('input-neto')", "getElementById('input-bruto-visual')",
                          'neto * 1.19', "toLocaleString('es-CL')"):
            self.assertIn(fragmento, codigo)
        for ruta in ('/productos/nuevo/', f'/productos/editar/{producto.pk}/'):
            with self.subTest(ruta):
                self.assertIn('/static/js/producto_bruto.js', self.client.get(ruta).content.decode('utf-8'))

    def test_g48_imprimir_y_recargar(self):
        self.client.force_login(crear_superusuario())
        pago = crear_pago()
        codigo = self.codigo('index.js')

        self.assertIn('window.print()', codigo)
        self.assertIn('window.location.reload()', codigo)
        self.assertIn("closest('[data-accion]')", codigo)
        for ruta in (f'/pedidos/{pago.pedido_id}/', f'/pagos/detalle/{pago.pk}/'):
            with self.subTest(ruta):
                self.assertIn('data-accion="imprimir"', self.client.get(ruta).content.decode('utf-8'))
        # 15-09: el botón sale del parcial: se mira la página dibujada, no la plantilla.
        self.assertIn('data-accion="recargar"', render_to_string('500.html'))
