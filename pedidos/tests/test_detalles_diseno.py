"""Detalles con el sistema de diseño (iteración 15-08, etapa B).

Se escribieron antes de tocar las plantillas, salvo las acciones por estado y los formularios POST, que ya se
cumplían y quedan como caracterización: el rediseño no puede cambiarlos.
"""
import re
from datetime import timedelta
from pathlib import Path

from django.conf import settings
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .factorias import (
    crear_cotizacion, crear_pago, crear_pedido, crear_producto, crear_superusuario, momento_chile,
)
from .test_listados_diseno import contenido, nombres_accesibles
from .test_parciales import texto

PLANTILLAS = Path(settings.BASE_DIR) / 'pedidos' / 'templates' / 'pedidos'
INDEX_CSS = Path(settings.BASE_DIR) / 'static' / 'css' / 'index.css'


def marcado(html, marca):
    """La etiqueta de apertura y el contenido del primer elemento que lleva `marca`."""
    encontrado = re.search(rf'<(\w+)\b[^>]*\b{marca}\b[^>]*>(.*?)</\1>', html, re.S)
    return (encontrado.group(0).split('>', 1)[0], encontrado.group(2)) if encontrado else None


class DetallesBase(TestCase):

    def setUp(self):
        # Superusuario (09-01): los detalles se miran con todas sus acciones, incluida eliminar.
        self.client.force_login(crear_superusuario())

    def pantalla(self, nombre, registro):
        respuesta = self.client.get(reverse(nombre, args=[registro.pk]))
        self.assertEqual(respuesta.status_code, 200)
        return contenido(respuesta.content.decode())

    def pedido(self, **campos):
        return self.pantalla('detalle_pedido', crear_pedido(**campos))


class FechaYHoraTests(DetallesBase):
    """B6 y B7: el detalle de pago escribe la fecha completa y la hora de 24 horas."""

    def setUp(self):
        super().setUp()
        self.pago = crear_pago()
        # La fecha del pago se asigna sola al crear: la de la prueba se escribe después.
        type(self.pago).objects.filter(pk=self.pago.pk).update(fecha=momento_chile(2026, 12, 23, 14, 5))

    def test_la_fecha_se_lee_completa(self):
        self.assertIn('23 de diciembre, 2026', texto(self.pantalla('detalle_pago', self.pago)))

    def test_la_hora_va_en_24_horas_y_sin_sufijo(self):
        visible = texto(self.pantalla('detalle_pago', self.pago))
        self.assertIn('14:05', visible)
        self.assertIsNone(re.search(r'14:05\s*[AaPp]\.?\s?[Mm]', visible), 'la hora de 24 horas no lleva sufijo')


class SaldoTests(DetallesBase):
    """B2: el saldo es la cifra principal; sin deuda no lleva el color crítico."""

    def saldo(self, total, pagos):
        pedido = crear_pedido(valor_venta=total)
        for monto in pagos:
            crear_pago(pedido=pedido, monto=monto)
        html = self.pantalla('detalle_pedido', pedido)
        return marcado(html, 'data-saldo'), html

    def test_con_deuda_va_en_urgente(self):
        (apertura, cifra), html = self.saldo(10_000, [2_500])
        self.assertIn('text-urgente', apertura)
        self.assertIn('$7\xa0500', cifra)
        self.assertNotIn('Pagado totalmente', texto(html))
        self.assertIn('/pagos/ingresar/', html)

    def test_en_cero_va_en_normal_con_pagado(self):
        (apertura, cifra), html = self.saldo(10_000, [10_000])
        self.assertIn('text-normal', apertura)
        self.assertNotIn('critico', apertura)
        self.assertIn('$0', cifra)
        self.assertIsNotNone(marcado(html, 'data-pagado'))
        self.assertNotIn('/pagos/ingresar/', html)

    def test_pagado_de_mas_conserva_el_rojo_de_hoy_y_no_admite_pagos(self):
        (apertura, cifra), html = self.saldo(10_000, [12_000])
        self.assertIn('text-critico', apertura)
        self.assertIn('$-2\xa0000', cifra)
        self.assertIsNotNone(marcado(html, 'data-pagado'))
        self.assertNotIn('/pagos/ingresar/', html)


class BarraDeAvanceTests(DetallesBase):
    """B2: barra en SVG con atributos; el porcentaje se trunca (PAG-06) y con total 0 es 100 (PAG-04)."""

    def assert_avance(self, total, pagos, esperado):
        pedido = crear_pedido(valor_venta=total)
        for monto in pagos:
            crear_pago(pedido=pedido, monto=monto)
        html = self.pantalla('detalle_pedido', pedido)
        barra = re.search(r'<svg\b[^>]*aria-label="([^"]*)"[^>]*>(.*?)</svg>', html, re.S)
        self.assertIsNotNone(barra, 'falta la barra de avance')
        self.assertEqual(barra.group(1), f'{esperado} % pagado')
        self.assertIn(f'width="{esperado}%"', barra.group(2))
        self.assertIn('role="img"', barra.group(0))

    def test_los_porcentajes(self):
        for total, pagos, esperado in ((100, [29], 29), (10_000, [], 0), (10_000, [10_000], 100),
                                       (10_000, [12_000], 100), (0, [], 100)):
            with self.subTest(total=total, pagos=pagos):
                self.assert_avance(total, pagos, esperado)


class PlazoTests(DetallesBase):
    """B1: el plazo se dice solo en pedidos pendientes y en proceso que tienen fecha."""

    def entrega(self, estado, dias):
        fecha = None if dias is None else timezone.localdate() + timedelta(days=dias)
        return marcado(self.pedido(estado=estado, fecha_entrega=fecha), 'data-entrega')

    def test_en_los_estados_abiertos(self):
        for estado in ('PENDIENTE', 'EN_PROCESO'):
            for dias, frase, atrasado in ((-9, '9 días de atraso', True), (-1, '1 día de atraso', True),
                                          (0, 'hoy', False), (1, 'mañana', False), (3, 'en 3 días', False)):
                with self.subTest(estado=estado, dias=dias):
                    apertura, cuerpo = self.entrega(estado, dias)
                    self.assertTrue(texto(cuerpo).endswith(f', {frase}'), texto(cuerpo))
                    self.assertEqual('text-critico' in apertura, atrasado)

    def test_un_pedido_terminado_muestra_solo_la_fecha(self):
        apertura, cuerpo = self.entrega('TERMINADO', -9)
        self.assertRegex(texto(cuerpo), r'^Entrega: \d{2} [a-z]{3} \d{4}$')
        self.assertNotIn('text-critico', apertura)

    def test_sin_fecha_no_se_dibuja_la_entrega(self):
        for estado in ('PENDIENTE', 'TERMINADO'):
            with self.subTest(estado=estado):
                self.assertIsNone(self.entrega(estado, None))


class AccionesPorEstadoTests(DetallesBase):
    """B3: cada estado ofrece las mismas acciones de antes, con los mismos formularios POST."""

    def acciones(self, estado):
        pedido = crear_pedido(estado=estado)
        html = self.pantalla('detalle_pedido', pedido)
        formularios = re.findall(rf'<form method="post" action="/pedido/{pedido.pk}/cambiar/(\w+)/"'
                                 r'[^>]*data-bloquear-envio="Guardando…"[^>]*>\s*<input type="hidden" '
                                 r'name="csrfmiddlewaretoken"', html)
        enlaces = [accion for accion in ('duplicar', 'editar', 'eliminar')
                   if f'href="/pedido/{accion}/{pedido.pk}/"' in html]
        return formularios, enlaces

    def test_por_estado(self):
        esperado = {
            'PENDIENTE': (['EN_PROCESO'], ['editar', 'eliminar']),
            'EN_PROCESO': (['TERMINADO'], ['editar', 'eliminar']),
            'TERMINADO': ([], ['duplicar', 'editar', 'eliminar']),
            'ENTREGADO': ([], ['editar', 'eliminar']),
        }
        for estado, acciones in esperado.items():
            with self.subTest(estado=estado):
                self.assertEqual(self.acciones(estado), acciones)

    def test_una_cotizacion_aceptada_no_ofrece_convertir_editar_ni_eliminar(self):
        for estado, ofrece in (('BORRADOR', True), ('ENVIADA', True), ('ACEPTADA', False)):
            with self.subTest(estado=estado):
                cotizacion = crear_cotizacion(estado=estado)
                html = self.pantalla('detalle_cotizacion', cotizacion)
                for ruta in ('convertir_a_pedido', 'editar_cotizacion', 'eliminar_cotizacion'):
                    self.assertEqual(f'href="{reverse(ruta, args=[cotizacion.pk])}"' in html, ofrece, ruta)


class BotonesDePagoTests(DetallesBase):
    """Editar y eliminar un pago dicen cuál, y se ven sin pasar el puntero (decidido el 2026-12-29)."""

    def test_con_el_numero_y_siempre_a_la_vista(self):
        pago = crear_pago()
        html = self.pantalla('detalle_pedido', pago.pedido)
        self.assertEqual(nombres_accesibles('<main' + html),
                         [f'Editar el pago {pago.pk}', f'Eliminar el pago {pago.pk}'])
        self.assertNotIn('opacity-0', html)


class SinAmberTests(DetallesBase):
    """D3: el detalle de pago usa los tokens del sistema."""

    def test_la_plantilla_no_tiene_tonos_amber(self):
        self.assertNotIn('amber', (PLANTILLAS / 'pagos' / 'pago_detail.html').read_text(encoding='utf-8'))

    def test_el_estado_del_pedido_usa_tokens(self):
        for monto, frase, token in ((4_000, 'Saldo pendiente: $6\xa0000', 'text-urgente'),
                                    (10_000, 'Pagado', 'text-normal')):
            with self.subTest(frase=frase):
                pago = crear_pago(pedido=crear_pedido(valor_venta=10_000), monto=monto)
                apertura, cuerpo = marcado(self.pantalla('detalle_pago', pago), 'data-estado-de-pago')
                self.assertIn(token, apertura)
                self.assertIn(frase, cuerpo)


class ImpresionTests(DetallesBase):
    """B5 (AUD-05-028): los detalles de pedido y de pago imprimen el registro, sin menú ni botones."""

    def test_solo_los_dos_detalles_marcan_su_registro(self):
        marcadas = sorted(ruta.name for ruta in PLANTILLAS.rglob('*.html')
                          if 'data-imprimible' in ruta.read_text(encoding='utf-8'))
        self.assertEqual(marcadas, ['pago_detail.html', 'pedido_detail.html'])

    def test_las_acciones_no_se_imprimen(self):
        pago = crear_pago()
        for nombre, registro in (('detalle_pedido', pago.pedido), ('detalle_pago', pago)):
            with self.subTest(pantalla=nombre):
                html = self.pantalla(nombre, registro)
                region = elemento(html, html.rindex('<', 0, html.index('data-imprimible')))
                # Lo que queda al quitar los bloques que no se imprimen: ningún botón ni enlace de acción.
                impreso = sin_bloques_de_pantalla(region)
                self.assertNotIn('<button', impreso)
                self.assertNotRegex(impreso, r'href="/(?:pedidos?|pagos?)/(?!lista)')
                self.assertNotIn('wa.me', impreso)

    def test_la_hoja_de_impresion_deja_ver_lo_marcado(self):
        css = INDEX_CSS.read_text(encoding='utf-8')
        # El bloque termina en la primera llave de cierre que no está sangrada.
        bloque = css[css.index('@media print'):].split('\n}', 1)[0]
        self.assertIn('[data-imprimible]', bloque)
        self.assertIn('visibility: visible', bloque)
        # Todo lo nuevo depende de la marca: las demás pantallas quedan como estaban.
        for selector in re.findall(r'^\s*([^{}@/*]+?)\s*\{', bloque.split('data-imprimible: inicio', 1)[1], re.M):
            for parte in selector.split(','):
                self.assertIn('data-imprimible', parte, f'selector sin la marca: {parte}')


def elemento(html, desde):
    """El elemento completo que se abre en `desde`, con lo que contiene."""
    apertura = re.compile(r'<(\w+)\b[^>]*>').match(html, desde)
    profundidad = 1
    for otra in re.finditer(rf'<(/?){apertura.group(1)}\b[^>]*>', html[apertura.end():]):
        profundidad += -1 if otra.group(1) else 1
        if profundidad == 0:
            return html[desde:apertura.end() + otra.end()]
    return html[desde:]


def sin_bloques_de_pantalla(html):
    """Quita los elementos con la clase `print:hidden`, con todo lo que contienen."""
    patron = r'<\w+\b[^>]*\bclass="[^"]*(?<![\w-])print:hidden(?![\w-])[^"]*"[^>]*>'
    while apertura := re.search(patron, html):
        html = html[:apertura.start()] + html[apertura.start() + len(elemento(html, apertura.start())):]
    return html


class NadaEnLineaTests(DetallesBase):
    """Ningún detalle escribe estilos ni manejadores en la página (CSP)."""

    def test_los_cuatro_detalles(self):
        pago = crear_pago()
        for nombre, registro in (('detalle_pedido', pago.pedido), ('detalle_pago', pago),
                                 ('detalle_cotizacion', crear_cotizacion()),
                                 ('detalle_producto', crear_producto())):
            with self.subTest(pantalla=nombre):
                self.assertIsNone(re.search(r'\sstyle=|<style|\son[a-z]+=', self.pantalla(nombre, registro)))
