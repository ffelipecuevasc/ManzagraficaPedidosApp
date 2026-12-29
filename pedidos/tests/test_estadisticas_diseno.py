"""Estadísticas de pedidos y de pagos con el sistema de diseño (iteración 15-08, etapa C).

Se escribieron antes de tocar las plantillas, salvo los enlaces de WhatsApp, «Sin WhatsApp» y el texto del
estado vacío, que ya se cumplían y quedan como caracterización: el rediseño no puede cambiarlos.
"""
import re
from datetime import timedelta
from pathlib import Path

from django.conf import settings
from django.test import TestCase
from django.urls import reverse
from django.utils import formats, timezone

from .factorias import crear_cliente, crear_pago, crear_pedido, crear_usuario
from .test_listados_diseno import contenido
from .test_parciales import texto

PLANTILLAS = Path(settings.BASE_DIR) / 'pedidos' / 'templates' / 'pedidos' / 'estadisticas'
VERDE_WHATSAPP = 'bg-[#25D366]'
MESES = ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun', 'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic']


def enlaces_de_whatsapp(html):
    """[(href, clases)] de cada enlace a wa.me."""
    return [(re.search(r'href="([^"]*)"', atributos).group(1), re.search(r'class="([^"]*)"', atributos).group(1))
            for atributos in re.findall(r'<a\b((?:\s+[\w-]+="[^"]*")+)\s*>', html) if 'https://wa.me/' in atributos]


class EstadisticasBase(TestCase):

    def setUp(self):
        self.client.force_login(crear_usuario())

    def pantalla(self, nombre, *argumentos):
        respuesta = self.client.get(reverse(nombre, args=argumentos))
        self.assertEqual(respuesta.status_code, 200)
        return contenido(respuesta.content.decode())

    def deudor(self, dias=-3, telefono='+56 9 0000 0000', total=10_000, abono=2_500):
        pedido = crear_pedido(cliente=crear_cliente(telefono=telefono), estado='TERMINADO', valor_venta=total,
                              fecha_entrega=timezone.localdate() + timedelta(days=dias))
        crear_pago(pedido=pedido, monto=abono)
        return pedido


class WhatsAppTests(EstadisticasBase):

    def test_los_dos_botones_van_en_verde_con_texto_negro(self):
        pedido = self.deudor()
        for pantalla in (self.pantalla('estadisticas_pagos'), self.pantalla('detalle_pedido', pedido.pk)):
            (_, clases), = enlaces_de_whatsapp(pantalla)
            for clase in (VERDE_WHATSAPP, 'text-black', 'min-h-[44px]'):
                self.assertIn(clase, clases.split())
            self.assertNotIn('text-white', clases)

    def test_el_enlace_y_el_mensaje_no_cambian(self):
        pedido = self.deudor()
        numero, nombre = formats.localize(pedido.id), pedido.cliente.nombre
        (cobrar, _), = enlaces_de_whatsapp(self.pantalla('estadisticas_pagos'))
        self.assertEqual(cobrar, (
            f'https://wa.me/56900000000?text=Hola {nombre}! Te escribimos de Manza Gráfica. Tu pedido #{numero} '
            f'({pedido.resumen_pedido}) está TERMINADO y listo para retiro. El saldo pendiente es de $7\xa0500.'))
        (enviar, _), = enlaces_de_whatsapp(self.pantalla('detalle_pedido', pedido.pk))
        self.assertEqual(enviar, (
            f'https://wa.me/56900000000?text=Hola {nombre}! Te escribo de Manza Gráfica por el pedido #{numero}: '
            f'{pedido.resumen_pedido}.'))

    def test_sin_telefono_lo_dice(self):
        self.deudor(telefono='')
        html = self.pantalla('estadisticas_pagos')
        self.assertIn('Sin WhatsApp', texto(html))
        self.assertEqual(enlaces_de_whatsapp(html), [])


class SistemaTests(EstadisticasBase):
    """C1: tokens, sin mayúsculas ni íconos gigantes y nada bajo 12 px."""

    PROHIBIDO = (
        r'text-\[\d+px\]', r'(?<![\w-])uppercase(?![\w-])', r'text-[789]xl', r'style=', r'amber',
        r'(?:bg|text|border|fill|from|to)-(?:slate|gray|neutral|red|yellow|green|emerald)-\d',
        r'(?<![\w-])text-white(?![\w-])',
    )

    def test_las_dos_plantillas_usan_el_sistema(self):
        for nombre in ('estadisticas_pedidos.html', 'estadisticas_pagos.html'):
            fuente = (PLANTILLAS / nombre).read_text(encoding='utf-8')
            for patron in self.PROHIBIDO:
                with self.subTest(plantilla=nombre, patron=patron):
                    self.assertEqual(re.findall(patron, fuente), [])
            with self.subTest(plantilla=nombre):
                self.assertIn('tarjeta', fuente)
                self.assertIn('font-display', fuente)

    def test_las_barras_no_localizan_su_ancho(self):
        fuente = (PLANTILLAS / 'estadisticas_pagos.html').read_text(encoding='utf-8')
        self.assertIn('{% localize off %}', fuente)


class CobranzaTests(EstadisticasBase):

    def test_la_tabla_se_vuelve_lista_en_el_celular(self):
        self.deudor()
        html = self.pantalla('estadisticas_pagos')
        for marca in ('role="table"', 'role="row"', 'role="rowheader"', 'scope="row"', 'max-md:block'):
            self.assertIn(marca, html)

    def test_el_estado_es_el_comun(self):
        self.deudor()
        html = self.pantalla('estadisticas_pagos')
        self.assertRegex(html, r'bg-emerald-500[^>]*></span>\s*Terminado\s*</span>')
        self.assertNotRegex(html, r'>\s*TERMINADO\s*<')

    def test_la_fila_conserva_sus_datos(self):
        pedido = self.deudor(dias=-10)
        visible = texto(self.pantalla('estadisticas_pagos'))
        # `texto` junta los espacios: el separador de miles queda como un espacio normal.
        for dato in (pedido.cliente.nombre, pedido.resumen_pedido, '+56 9 0000 0000', '$7 500', 'Hace',
                     'Cobrar (WhatsApp)'):
            self.assertIn(dato, visible)

    def test_sin_fecha_de_entrega_no_queda_un_rotulo_suelto(self):
        pedido = self.deudor()
        type(pedido).objects.filter(pk=pedido.pk).update(fecha_entrega=None)
        self.assertNotIn('Entrega </span>', self.pantalla('estadisticas_pagos'))

    def test_sin_deuda_conserva_su_mensaje(self):
        visible = texto(self.pantalla('estadisticas_pagos'))
        self.assertIn('¡Excelente! No hay deuda crítica pendiente.', visible)
        self.assertIn('Todos los pedidos terminados han sido pagados.', visible)


class GraficoTests(EstadisticasBase):
    """El dibujo se estira; los textos y los puntos van en capas sin estirar, ubicados en porcentajes."""

    def setUp(self):
        super().setUp()
        crear_pedido()
        self.html = self.pantalla('estadisticas_pedidos')
        self.svg = re.findall(r'<svg\b[^>]*>.*?</svg>', self.html, re.S)

    def capa(self, marca):
        encontrada, = [svg for svg in self.svg if marca in svg.split('>', 1)[0]]
        self.assertNotIn('viewBox', encontrada.split('>', 1)[0])
        return encontrada

    def test_el_dibujo_estirado_no_lleva_textos_ni_puntos(self):
        dibujo, = [svg for svg in self.svg if 'preserveAspectRatio="none"' in svg]
        self.assertNotIn('<text', dibujo)
        self.assertNotIn('<circle', dibujo)

    def test_la_linea_se_dibuja_completa(self):
        # La animación dibuja 1.000 unidades y la línea puede medir más: `pathLength` la ajusta a 1.000.
        self.assertRegex(self.html, r'<path class="line-curve"\s+pathLength="1000"')

    def test_cada_punto_queda_sobre_su_mes(self):
        puntos = re.findall(r'<circle cx="([\d.]+)%" cy="[\d.]+%"', self.capa('data-puntos'))
        meses = re.findall(r'<text x="([\d.]+)%"[^>]*>\s*(\w{3})\s*</text>', self.capa('data-eje="x"'))
        self.assertEqual([mes for _, mes in meses], MESES)
        self.assertEqual(puntos, [x for x, _ in meses])
        self.assertEqual((puntos[0], puntos[-1]), ('0', '100'))

    def test_los_textos_del_grafico_miden_12_px(self):
        capas = self.capa('data-puntos') + self.capa('data-eje="x"') + self.capa('data-eje="y"')
        textos = re.findall(r'<text\b[^>]*>', capas)
        self.assertEqual(len(textos), 27)  # 12 cantidades, 12 meses y 3 del eje vertical
        for etiqueta in textos:
            self.assertIn('text-leyenda', etiqueta)
            self.assertNotIn('font-size', etiqueta)

    def test_en_el_celular_va_un_mes_por_medio(self):
        etiquetas = re.findall(r'<text ([^>]*)>\s*\w{3}\s*</text>', self.capa('data-eje="x"'))
        self.assertEqual(['max-sm:hidden' in etiqueta for etiqueta in etiquetas], [False, True] * 6)
