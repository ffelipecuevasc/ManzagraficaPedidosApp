"""15-04 · Panel de control: orden y estado de las tarjetas, último respaldo, gráficos y anclas.

El número de consultas no se repite aquí: lo fija `test_a17_el_panel_mantiene_sus_consultas`.
"""
import re
import tempfile
from datetime import timedelta
from pathlib import Path
from unittest import mock

from django.conf import settings
from django.test import TestCase
from django.utils import timezone

from .ayudas import MEDIODIA, congelar_hora
from .factorias import crear_cliente, crear_pedido, crear_superusuario
from .test_parciales import texto

ORDEN = ['critica', 'urgente', 'mes', 'respaldo']
PLANTILLA = Path(settings.BASE_DIR) / 'pedidos/templates/pedidos/panel/dashboard.html'


def hoy():
    return timezone.localtime(MEDIODIA).date()


class _Panel(TestCase):

    def setUp(self):
        self.client.force_login(crear_superusuario())
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.carpeta = Path(temporal.name) / 'backups'
        self.carpeta.mkdir()
        parche = self.settings(BASE_DIR=Path(temporal.name))
        parche.enable()
        self.addCleanup(parche.disable)

    def respaldo(self, hace_dias):
        fecha = hoy() - timedelta(days=hace_dias)
        (self.carpeta / f'respaldo_{fecha:%d-%m-%Y}_10-12-00.sql').write_bytes(b'x')
        return fecha

    def abrir(self):
        # La mantención diaria no es parte de lo que se prueba aquí.
        with congelar_hora(), mock.patch('pedidos.views.panel.mantencion_si_corresponde'):
            respuesta = self.client.get('/')
        self.assertEqual(respuesta.status_code, 200)
        return respuesta, respuesta.content.decode('utf-8')

    def tarjeta(self, html, nombre):
        """(etiqueta de apertura, contenido) de la tarjeta marcada con `data-tarjeta`."""
        encontrada = re.search(rf'(<(a|div)\b[^>]*data-tarjeta="{nombre}"[^>]*>)(.*?)</\2>', html, re.S)
        self.assertIsNotNone(encontrada, f'no está la tarjeta {nombre}')
        return encontrada.group(1), encontrada.group(3)

    def pedido_atrasado(self):
        return crear_pedido(estado='PENDIENTE', fecha_entrega=hoy() - timedelta(days=1), fecha_solicitud=MEDIODIA)

    def pedido_urgente(self):
        return crear_pedido(estado='PENDIENTE', fecha_entrega=hoy() + timedelta(days=2), fecha_solicitud=MEDIODIA)


class TarjetasTests(_Panel):

    def test_las_cuatro_van_en_su_orden(self):
        _, html = self.abrir()

        self.assertEqual(re.findall(r'data-tarjeta="(\w+)"', html), ORDEN)

    def test_las_zonas_enlazan_con_su_ancla_con_y_sin_pedidos(self):
        for con_pedidos in (False, True):
            with self.subTest(con_pedidos=con_pedidos):
                if con_pedidos:
                    self.pedido_atrasado()
                    self.pedido_urgente()
                _, html = self.abrir()
                for nombre in ('critica', 'urgente'):
                    apertura, _ = self.tarjeta(html, nombre)
                    self.assertTrue(apertura.startswith('<a '), apertura)
                    self.assertIn(f'href="/pedidos/trabajo-semanal/#zona-{nombre}"', apertura)
                for nombre in ('mes', 'respaldo'):
                    self.assertTrue(self.tarjeta(html, nombre)[0].startswith('<div '))

    def test_con_conteo_cero_la_zona_va_neutra_y_dice_todo_al_dia(self):
        _, html = self.abrir()

        for nombre in ('critica', 'urgente'):
            with self.subTest(nombre):
                apertura, dentro = self.tarjeta(html, nombre)
                self.assertIn('Todo al día', texto(dentro))
                self.assertIn('bg-tarjeta', apertura)
                self.assertNotIn('-fondo', apertura)

    def test_con_pedidos_la_zona_lleva_su_color_su_cifra_y_su_texto(self):
        self.pedido_atrasado()
        self.pedido_urgente()
        self.pedido_urgente()

        _, html = self.abrir()

        casos = (('critica', 'bg-critico-fondo', '1', 'Pedidos atrasados'),
                 ('urgente', 'bg-urgente-fondo', '2', 'Se entregan en 7 días'))
        for nombre, fondo, cifra, leyenda in casos:
            with self.subTest(nombre):
                apertura, dentro = self.tarjeta(html, nombre)
                self.assertIn(fondo, apertura)
                self.assertRegex(dentro, rf'data-cifra[^>]*>\s*{cifra}\s*<')
                self.assertIn(leyenda, texto(dentro))
                self.assertNotIn('Todo al día', texto(dentro))


class RespaldoTests(_Panel):

    def comprobar(self, valor, leyenda, en_alerta, dias):
        respuesta, html = self.abrir()
        apertura, dentro = self.tarjeta(html, 'respaldo')
        self.assertEqual(respuesta.context['ultimo_respaldo_dias'], dias)
        self.assertRegex(texto(dentro), rf'Respaldo BD {valor} {leyenda}')
        self.assertEqual('bg-critico-fondo' in apertura, en_alerta, apertura)

    def test_de_hoy(self):
        self.respaldo(0)

        self.comprobar('Hoy 10:12', 'Último respaldo guardado', False, 0)

    def test_de_ayer(self):
        self.respaldo(1)

        self.comprobar('Ayer 10:12', 'Último respaldo guardado', False, 1)

    def test_de_hace_16_dias_todavia_no_alerta_y_lleva_dia_y_mes(self):
        fecha = self.respaldo(16)
        mes = ('ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic')[fecha.month - 1]

        self.comprobar(f'{fecha.day} {mes} 10:12', 'Último respaldo guardado', False, 16)

    def test_de_hace_17_dias_es_critico_y_lo_dice(self):
        self.respaldo(17)

        self.comprobar(r'\d{1,2} \w{3} 10:12', 'Último respaldo hace 17 días', True, 17)

    def test_sin_respaldo_es_critico_y_lo_dice(self):
        self.comprobar('Sin copias', 'No hay respaldos guardados', True, None)


class GraficosDelPanelTests(_Panel):

    def test_el_grafico_se_lee_con_las_tres_cifras(self):
        for estado in ('PENDIENTE', 'EN_PROCESO', 'EN_PROCESO', 'TERMINADO', 'TERMINADO', 'TERMINADO'):
            crear_pedido(estado=estado, fecha_solicitud=MEDIODIA)

        _, html = self.abrir()

        grafico = re.search(r'<svg[^>]*data-grafico="distribucion"[^>]*>', html)
        self.assertIsNotNone(grafico)
        self.assertIn('role="img"', grafico.group(0))
        self.assertRegex(grafico.group(0),
                         r'aria-label="6 pedidos en \w+: 1 pendiente, 2 en proceso y 3 terminados"')
        self.assertEqual(len(re.findall(r'data-separacion', html)), 3)
        self.assertNotIn('Todavía no hay pedidos este mes', html)

    def test_con_un_solo_estado_el_anillo_no_lleva_cortes(self):
        crear_pedido(estado='EN_PROCESO', fecha_solicitud=MEDIODIA)

        _, html = self.abrir()

        self.assertEqual(re.findall(r'data-separacion', html), [])

    def test_mes_sin_pedidos(self):
        _, html = self.abrir()

        self.assertIn('Todavía no hay pedidos este mes', texto(html))
        self.assertIn('aria-label="Todavía no hay pedidos este mes"', html)
        self.assertEqual(re.findall(r'data-separacion|data-leyenda', html), [])
        # El anillo de fondo queda neutro: no dice «terminado».
        self.assertRegex(html, r'data-anillo[^>]*class="stroke-linea"')

    def test_las_barras_son_de_un_solo_amarillo_con_borde(self):
        uno, otro = crear_cliente(), crear_cliente()
        for cliente in (uno, uno, otro):
            crear_pedido(cliente=cliente, fecha_solicitud=MEDIODIA)

        _, html = self.abrir()

        barras = re.findall(r'<rect data-barra="cliente"[^>]*class="([^"]*)"', html)
        self.assertEqual(barras, ['fill-marca stroke-acento'] * 2)
        self.assertIn('Pedidos históricos de cada cliente', html)
        self.assertIn('2 pedidos', texto(html))
        self.assertRegex(texto(html), r'\b1 pedido\b(?!s)')


class PresentacionTests(_Panel):

    def test_estadisticas_es_secundario_y_trabajo_semanal_principal(self):
        _, html = self.abrir()

        for ruta, clase in (('/pagos/estadisticas/', 'border-control'), ('/pedidos/trabajo-semanal/', 'bg-marca')):
            with self.subTest(ruta):
                cabecera = re.search(r'<header data-encabezado.*?</header>', html, re.S).group(0)
                enlace = re.search(rf'<a href="{ruta}"[^>]*>', cabecera)
                self.assertIsNotNone(enlace)
                self.assertIn(clase, enlace.group(0))

    def test_la_plantilla_no_parpadea_ni_usa_estilos_ni_amber(self):
        plantilla = PLANTILLA.read_text(encoding='utf-8')

        for prohibido in ('animate-pulse', 'style=', '<style', 'amber'):
            with self.subTest(prohibido):
                self.assertNotIn(prohibido, plantilla)


class AnclasDeTrabajoSemanalTests(TestCase):

    def test_las_dos_zonas_tienen_su_ancla_vacias_o_no(self):
        self.client.force_login(crear_superusuario())
        for con_pedidos in (False, True):
            with self.subTest(con_pedidos=con_pedidos):
                if con_pedidos:
                    crear_pedido(estado='PENDIENTE', fecha_entrega=timezone.localdate() - timedelta(days=1))
                    crear_pedido(estado='PENDIENTE', fecha_entrega=timezone.localdate() + timedelta(days=1))
                html = self.client.get('/pedidos/trabajo-semanal/').content.decode('utf-8')
                for ancla, titulo in (('zona-critica', 'Zona Crítica'), ('zona-urgente', 'Zona Urgente')):
                    seccion = re.search(rf'<section id="{ancla}">(.*?)</section>', html, re.S)
                    self.assertIsNotNone(seccion, f'falta el ancla {ancla}')
                    self.assertIn(titulo, seccion.group(1))
