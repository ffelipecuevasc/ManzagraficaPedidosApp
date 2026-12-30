"""15-10, etapa B · Cierre visual: coherencia, limpieza y las correcciones aprobadas.

La suite nunca ejecuta Node ni un navegador: lee plantillas y scripts como texto y dibuja las pantallas. El
contraste, el orden del teclado y la impresión se miden aparte, en el navegador.
"""
import re
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from .factorias import (crear_cliente, crear_cotizacion, crear_item_pedido, crear_pago, crear_pedido,
                        crear_producto, crear_superusuario)
from .test_formularios_diseno import clases_de, etiqueta_de, principal, texto
from .test_plantillas_y_estaticos import _plantillas

BASE_DIR = Path(settings.BASE_DIR)
INDEX_JS = BASE_DIR / 'static' / 'js' / 'index.js'
INDEX_CSS = BASE_DIR / 'static' / 'css' / 'index.css'
CSS_COMPILADO = BASE_DIR / 'static' / 'css' / 'tailwind.css'
PANTALLAS = BASE_DIR / 'pedidos' / 'templates' / 'pedidos'
PLANTILLAS_GLOBALES = BASE_DIR / 'templates'


def leer(ruta):
    return Path(ruta).read_text(encoding='utf-8')


def sin_comentarios(codigo):
    codigo = re.sub(r'\{%\s*comment\s*%\}.*?\{%\s*endcomment\s*%\}|\{#.*?#\}', ' ', codigo, flags=re.DOTALL)
    return re.sub(r'/\*.*?\*/|(?<![:\'"\w])//[^\n]*', ' ', codigo, flags=re.DOTALL)


# ---------------------------------------------------------------------------------------------------
# M16 · Que no vuelva
# ---------------------------------------------------------------------------------------------------
# Regla -> (patrón, un ejemplo que debe encontrar).
RETIRADO = {
    'tono rose, amber o green': (r'-(?:rose|amber|green)-\d{2,3}', 'hover:bg-green-800'),
    'animación retirada o sin definir': (r'animate-(?:pulse|bounce|ping|fade)', 'animate-fade-in-up'),
    'texto de menos de 12 px': (r'text-\[(?:\d|1[01])px\]', 'text-[10px]'),
    'familia antigua de íconos': (r'material-(?:icons|symbols-(?:outlined|rounded))', 'class="material-icons"'),
    'texto «Completado» o «Sin Agendar»': (r'\bCompletado\b|Sin Agendar', '<span>Completado</span>'),
    'fila invertida': (r'flex-col-reverse', 'max-md:flex-col-reverse'),
    'token antiguo': (r'background-(?:light|dark)|card-dark|border-dark', 'dark:bg-card-dark'),
}
# Solo en plantillas: en un script, `.style` es una propiedad y no un atributo.
SOLO_EN_PLANTILLAS = {
    'atributo style o etiqueta <style>': (r'(?<![\w.-])style\s*=|<style[\s>]', '<div style="x">'),
}


class CoherenciaTests(SimpleTestCase):
    """El PDF de cotización es la única excepción: tiene sus propios estilos."""

    def plantillas(self):
        revisadas = [ruta for ruta in _plantillas() if ruta.parent.name != 'pdf']
        self.assertGreaterEqual(len(revisadas), 40, 'la guardia no estaría revisando nada')
        return revisadas

    def test_los_patrones_encuentran_su_ejemplo(self):
        for regla, (patron, ejemplo) in {**RETIRADO, **SOLO_EN_PLANTILLAS}.items():
            with self.subTest(regla=regla):
                self.assertRegex(ejemplo, patron)

    def test_nada_retirado_en_plantillas_ni_scripts(self):
        plantillas = self.plantillas()
        scripts = sorted((BASE_DIR / 'static' / 'js').rglob('*.js'))
        for reglas, archivos in ((RETIRADO, plantillas + scripts), (SOLO_EN_PLANTILLAS, plantillas)):
            codigos = {ruta: sin_comentarios(leer(ruta)) for ruta in archivos}
            for regla, (patron, _) in reglas.items():
                with self.subTest(regla=regla):
                    culpables = [ruta.relative_to(BASE_DIR).as_posix() for ruta, codigo in codigos.items()
                                 if re.search(patron, codigo)]
                    self.assertEqual(culpables, [])


# ---------------------------------------------------------------------------------------------------
# M1 a M15 y G1
# ---------------------------------------------------------------------------------------------------
class Datos(TestCase):
    def setUp(self):
        self.client.force_login(crear_superusuario())
        self.cliente = crear_cliente()
        self.producto = crear_producto()
        self.pedido = crear_pedido(cliente=self.cliente, valor_venta=25_000)
        crear_item_pedido(self.pedido, self.producto)
        crear_pago(pedido=self.pedido, monto=5_000)
        self.cotizacion = crear_cotizacion(cliente=self.cliente, valor_total=25_000)

    def html(self, nombre, *argumentos):
        return principal(self.client.get(reverse(nombre, args=argumentos)).content.decode())


class MetodoDePagoSinAtenuarTests(Datos):
    """M1: con abono 0 el método sigue deshabilitado, pero su texto se lee."""

    def test_el_bloque_no_se_atenua_y_la_lista_tampoco(self):
        for pantalla, html in (('convertir', self.html('convertir_a_pedido', self.cotizacion.pk)),
                               ('crear pedido', self.html('crear_pedido'))):
            with self.subTest(pantalla=pantalla):
                bloque = etiqueta_de(html, 'div', 'id="container-metodo"')
                self.assertNotIn('opacity-', bloque)
                lista = etiqueta_de(html, 'select', 'name="metodo_pago"')
                self.assertIn('disabled', lista)
                self.assertIn('disabled:opacity-100', clases_de(lista))

    def test_el_guion_no_vuelve_a_atenuarlo(self):
        self.assertNotIn('containerMetodo', leer(INDEX_JS))


class ImagenDelAccesoTests(SimpleTestCase):
    """M3 (opción B): la imagen completa solo cuando la ventana es más alta que 7:5."""

    VARIANTE = '[@media(min-width:1024px)_and_(max-aspect-ratio:7/5)]:object-contain'

    def test_la_plantilla_la_pide(self):
        imagen = re.search(r'<img\b[^>]*>', leer(PLANTILLAS_GLOBALES / 'registration' / 'login.html'), re.S)
        self.assertIn(self.VARIANTE, clases_de(imagen.group(0)))

    def test_la_regla_esta_compilada(self):
        self.assertRegex(leer(CSS_COMPILADO), r'max-aspect-ratio:\s*7/5')


class EtiquetasDePagoTests(Datos):
    """M5: «Pagado» y «Saldo pendiente», con el mismo color en todas partes."""

    def test_editar_pedido_dice_saldo_pendiente_en_urgente(self):
        pagos = self.html('editar_pedido', self.pedido.pk).split('id="pagos-del-pedido"', 1)[1]
        tarjeta = re.search(r'<div[^>]*>\s*<p[^>]*>Saldo pendiente</p>\s*<p[^>]*>', pagos)
        self.assertIsNotNone(tarjeta)
        self.assertIn('text-urgente', tarjeta.group(0))
        self.assertNotIn('critico', tarjeta.group(0))

    def test_no_queda_totalmente(self):
        for plantilla in ('pagos/pago_detail.html', 'estadisticas/estadisticas_pagos.html'):
            with self.subTest(plantilla=plantilla):
                self.assertNotIn('Totalmente', leer(PANTALLAS / plantilla))


class TitulosTests(Datos):
    """M8 y M13: Bebas y tipo oración en las confirmaciones y en el aviso."""

    TITULOS = {
        'pedidos/pedido_confirm_delete.html': '¿Eliminar pedido #',
        'cotizaciones/cotizacion_confirm_delete.html': '¿Eliminar cotización?',
        'pagos/pago_confirm_delete.html': '¿Eliminar el pago de $',
        'clientes/cliente_confirm_delete.html': '¿Estás seguro?',
        'productos/producto_confirm_delete.html': '¿Eliminar producto del inventario?',
        'pedidos/pedido_duplicar.html': '¿Reabrir el pedido #',
        'cotizaciones/cotizacion_convertir.html': 'Convertir en pedido',
    }

    def test_el_titulo_de_cada_confirmacion(self):
        for plantilla, titulo in self.TITULOS.items():
            with self.subTest(plantilla=plantilla):
                h1 = re.search(r'<h1 class="([^"]*)">\s*(.*?)\s*</h1>', leer(PANTALLAS / plantilla), re.S)
                self.assertIn('font-display', h1.group(1).split())
                self.assertTrue(h1.group(2).startswith(titulo), h1.group(2))

    def test_el_titulo_del_aviso_del_sistema(self):
        base = leer(PLANTILLAS_GLOBALES / 'base.html')
        h3 = re.search(r'<h3 class="([^"]*)"\s+id="modal-alerta-titulo">\s*(.*?)\s*</h3>', base, re.S)
        self.assertIn('font-display', h3.group(1).split())
        self.assertEqual(h3.group(2), 'Acción no permitida')
        titulos = re.findall(r"showGlobalAlert\(\s*'([^']*)'", leer(INDEX_JS))
        self.assertGreaterEqual(len(titulos), 5, 'no se estaría revisando nada')
        for titulo in titulos:
            with self.subTest(titulo=titulo):
                self.assertEqual(titulo, titulo.capitalize())

    def test_el_detalle_de_producto(self):
        codigo = leer(PANTALLAS / 'productos' / 'producto_detail.html')
        self.assertIn('{% block title %}{{ producto.nombre }} - Detalle - Manza Gráfica{% endblock %}', codigo)
        self.assertIn('>Zona de riesgo</h2>', codigo)


class AvisoDelSistemaTests(SimpleTestCase):
    """M9 y M10."""

    def test_entendido_no_es_un_boton_de_peligro(self):
        boton = etiqueta_de(leer(PLANTILLAS_GLOBALES / 'base.html'), 'button', 'id="btn-cerrar-alerta"')
        self.assertIn('bg-marca', clases_de(boton))
        self.assertNotRegex(boton, r'-red-\d')

    def test_el_alta_rapida_no_usa_el_aviso_del_navegador_ni_muestra_json(self):
        codigo = leer(INDEX_JS)
        self.assertNotRegex(codigo, r'(?<![\w.])alert\(')
        self.assertNotIn('JSON.stringify(data.errors)', codigo)


class LoQueNadieUsaTests(SimpleTestCase):
    """M11 y M12."""

    def test_no_queda_la_ventana_de_confirmacion_sin_uso(self):
        detalle = leer(PANTALLAS / 'pedidos' / 'pedido_detail.html')
        codigo = leer(INDEX_JS)
        for resto, donde in (('modal-confirmacion', detalle), ('modal-btn-', detalle),
                             ('initDetailModals', codigo), ('data-confirm', codigo)):
            with self.subTest(resto=resto):
                self.assertNotIn(resto, donde)

    def test_index_css_sin_reglas_muertas(self):
        css = re.sub(r'/\*.*?\*/', ' ', leer(INDEX_CSS), flags=re.DOTALL)
        for patron in (r'\.card(?![\w-])', r'\.no-print', r'\.print\\:(?:border|text|bg)', r'\.chart-grid',
                       r'#id_valor_total', r'\.rotate-180'):
            with self.subTest(regla=patron):
                self.assertNotRegex(css, patron)
        self.assertRegex(css, r'\.print\\:hidden\s*\{\s*display:\s*none\s*!important')


class ControlesDeItemsTests(Datos):
    """M14 y M15."""

    def test_la_casilla_de_editar_el_precio_mide_24_px(self):
        for nombre in ('crear_pedido', 'crear_cotizacion'):
            with self.subTest(pantalla=nombre):
                casilla = etiqueta_de(self.html(nombre), 'input', 'id="casilla-editar-precio"')
                self.assertTrue({'h-6', 'w-6'} <= set(clases_de(casilla)), casilla)

    def test_la_cruz_de_select2_mide_24_px(self):
        regla = re.search(r'\.select2-selection__clear\s*\{(?P<cuerpo>[^}]*)\}', leer(INDEX_CSS))
        self.assertIsNotNone(regla)
        self.assertRegex(regla.group('cuerpo'), r'min-width:\s*24px')
        self.assertRegex(regla.group('cuerpo'), r'height:\s*24px')

    def test_cada_boton_de_quitar_dice_que_item_quita(self):
        self.assertIn('aria-label="Quitar ítem ${index + 1}"', leer(INDEX_JS))

    def test_en_el_celular_la_papelera_va_donde_esta_en_el_codigo(self):
        # Última celda de la fila: se ve al final del bloque, después del precio y del total.
        clases = re.search(r"quitar: '([^']*)'", leer(INDEX_JS)).group(1).split()
        self.assertIn('max-md:col-span-2', clases)
        self.assertFalse([c for c in clases if re.search(r'(?:row|col)-start', c)], clases)


class ContadoresDeRespaldarTests(SimpleTestCase):
    """G1: los cuatro contadores, con tarjetas y colores del sistema."""

    def test_usan_los_tokens(self):
        codigo = leer(PANTALLAS / 'base_de_datos' / 'respaldar_bd.html')
        self.assertNotRegex(codigo, r'-(?:slate|neutral|gray|green|purple|orange)-\d{2,3}')
        self.assertNotRegex(codigo, r'(?<![\w-])(?:uppercase|font-black)(?![\w-])')
        contadores = codigo.split('<section', 1)[0]
        self.assertEqual(len(re.findall(r'<div class="tarjeta\b', contadores)), 4)
