"""Pruebas del script del conteo de totales descuadrados (iteración 14-08, etapa A).

No son regresiones (no corrigen un defecto): no consumen números R. Corren en la base de pruebas;
el script real solo corre en la réplica. Todos los datos son de fábrica.
"""

import contextlib
import importlib.util
import io
import re
from decimal import Decimal
from pathlib import Path
from unittest import mock

from django.db import connection
from django.test import SimpleTestCase, TestCase, override_settings
from django.test.utils import CaptureQueriesContext

from pedidos.models import Cotizacion, ItemCotizacion, ItemPedido, Pago, Pedido, Producto, RegistroEvento
from pedidos.tests import factorias

RAIZ = Path(__file__).resolve().parents[2]
RUTA_SCRIPT = RAIZ / 'scripts' / 'diagnostico' / 'descuadre_cantidades.py'


def cargar_script():
    spec = importlib.util.spec_from_file_location('descuadre_cantidades', RUTA_SCRIPT)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


script = cargar_script()


def correr_main(argv):
    salida = io.StringIO()
    with contextlib.redirect_stdout(salida):
        codigo = script.main(argv)
    return codigo, salida.getvalue()


def metro(cantidad, precio):
    return (Decimal(cantidad), precio, 'METRO_CUADRADO')


def unidad(cantidad, precio):
    return (Decimal(cantidad), precio, 'UNITARIO')


class RedondeosTests(SimpleTestCase):
    def test_coma_flotante_como_el_navegador(self):
        self.assertEqual(script.subtotal_navegador(Decimal('0.29'), 3450), 1000)   # no 1001
        # Con Decimal y mitad hacia arriba daría 1001, y ese total quedaría como «medio peso».
        self.assertEqual(script.clasificar(1001, [metro('0.29', 3450)]), script.DECIMALES_PERDIDOS)

    def test_math_round(self):
        casos = [(2.5, 3), (3.5, 4), (2.4999, 2), (0.49999999999999994, 0), (-2.5, -2), (-2.6, -3)]
        for valor, esperado in casos:
            with self.subTest(valor=valor):
                self.assertEqual(script.redondeo_js(valor), esperado)

    def test_medio_peso_de_0_25_por_17850(self):
        self.assertEqual(script.subtotal_navegador(Decimal('0.25'), 17850), 4463)
        self.assertEqual(script.subtotal_servidor(Decimal('0.25'), 17850), 4462)


class ClasificacionTests(SimpleTestCase):
    def assertCategorias(self, lineas, casos):
        for total, esperada in casos:
            with self.subTest(total=total):
                self.assertEqual(script.clasificar(total, lineas), esperada)

    def test_sin_items(self):
        self.assertCategorias([], [(0, script.SIN_ITEMS), (5_000, script.SIN_ITEMS)])

    def test_cuadra(self):
        self.assertCategorias([unidad('1', 10_000)], [(10_000, script.CUADRA), (10_001, script.SIN_EXPLICAR)])

    def test_medio_peso_en_una_linea(self):
        self.assertCategorias([metro('0.25', 17850)], [
            (4462, script.CUADRA),                # redondeo del servidor
            (4463, script.MEDIO_PESO),            # redondeo del navegador
            (4461, script.DECIMALES_PERDIDOS),    # un peso bajo el mínimo
            (4464, script.DECIMALES_PERDIDOS),    # un peso sobre el máximo
        ])

    def test_medio_peso_con_los_dos_redondeos_mezclados(self):
        # Una línea precargada por el servidor (4462) y otra agregada en la pantalla (4463).
        lineas = [metro('0.25', 17850), metro('0.25', 17850)]
        self.assertCategorias(lineas, [
            (8924, script.CUADRA),
            (8925, script.MEDIO_PESO),
            (8926, script.MEDIO_PESO),
            (8923, script.DECIMALES_PERDIDOS),    # un peso bajo el mínimo
            (8927, script.DECIMALES_PERDIDOS),    # un peso sobre el máximo
        ])

    def test_con_iva_y_sus_bordes(self):
        self.assertCategorias([unidad('1', 10_000)], [
            (11_898, script.CON_IVA), (11_900, script.CON_IVA), (11_902, script.CON_IVA),
            (11_897, script.SIN_EXPLICAR), (11_903, script.SIN_EXPLICAR),
        ])

    def test_decimales_perdidos_y_sus_bordes(self):
        # La reproducción de la iteración: 1,005 x 7.140 sumó 7.176 y quedó guardado 1,01.
        self.assertCategorias([metro('1.01', 7140)], [
            (7175, script.SIN_EXPLICAR), (7176, script.DECIMALES_PERDIDOS),
            (7247, script.DECIMALES_PERDIDOS), (7248, script.SIN_EXPLICAR),
        ])

    def test_linea_unitaria_entera_no_tiene_margen(self):
        lineas = [unidad('10', 10_000), metro('1', 7140)]
        self.assertCategorias(lineas, [
            (107_060, script.SIN_EXPLICAR),       # rebajado $80 a mano: cabía con margen en las 10 unidades
            (107_103, script.SIN_EXPLICAR), (107_104, script.DECIMALES_PERDIDOS),
            (107_176, script.DECIMALES_PERDIDOS), (107_177, script.SIN_EXPLICAR),
        ])
        self.assertCategorias([unidad('2.00', 10_000)], [(20_030, script.SIN_EXPLICAR)])

    def test_linea_unitaria_con_decimales_guardados_lleva_margen(self):
        self.assertCategorias([unidad('2.50', 10_000)], [
            (24_949, script.SIN_EXPLICAR), (24_950, script.DECIMALES_PERDIDOS),
            (25_050, script.DECIMALES_PERDIDOS), (25_051, script.SIN_EXPLICAR),
        ])

    def test_precedencia(self):
        casos = [
            ('2 antes que 4: todo en $0', [unidad('1', 0)], 0, script.CUADRA),
            ('2 antes que 5', [metro('1.01', 7140)], 7211, script.CUADRA),
            ('3 antes que 4 y que 5', [metro('0.25', 10)], 3, script.MEDIO_PESO),
            ('4 antes que 5', [metro('0.02', 100_000)], 2380, script.CON_IVA),
        ]
        for nombre, lineas, total, esperada in casos:
            with self.subTest(nombre):
                self.assertEqual(script.clasificar(total, lineas), esperada)

    def test_rangos_de_diferencia(self):
        self.assertEqual([script.rango(d) for d in (1, 2, 3, 100, 101)],
                         ['hasta $2', 'hasta $2', 'de $3 a $100', 'de $3 a $100', 'más de $100'])


class GuardasTests(SimpleTestCase):
    databases = {'default'}

    def assertSeNiega(self, texto):
        with CaptureQueriesContext(connection) as capturadas:
            codigo, salida = correr_main(['--ids'])
        self.assertEqual(codigo, 2)
        self.assertIn('NO SE EJECUTA', salida)
        self.assertIn(texto, salida)
        self.assertEqual(len(capturadas.captured_queries), 0)

    def test_se_niega_con_otra_base_antes_de_consultar(self):
        self.assertSeNiega('manzagrafica_replica')

    def test_se_niega_en_el_servidor(self):
        replica = {'NAME': 'manzagrafica_replica', 'HOST': 'base.ejemplo.invalid'}
        with mock.patch.dict(connection.settings_dict, replica):
            self.assertSeNiega('no es local')
        with mock.patch.dict(connection.settings_dict, {'NAME': 'manzagrafica_replica'}):
            with override_settings(DATABASE_URL='mysql://ejemplo'):
                self.assertSeNiega('DATABASE_URL')


class ConteoTests(TestCase):
    """Con registros de fábrica: números altos, para distinguirlos de cualquier conteo."""

    def setUp(self):
        self.cliente = factorias.crear_cliente(nombre='Nombre Secreto', telefono='+56 9 1234 5678')
        self.metro = factorias.crear_producto(valor_neto=7140, nombre='Producto Secreto',
                                              unidad='METRO_CUADRADO')

    def pedido(self, numero, total, cantidad=None, precio=7140, pagado=None, nota=''):
        items = [] if cantidad is None else [
            {'producto': self.metro, 'cantidad': cantidad, 'precio_unitario': precio}]
        pedido = factorias.crear_pedido(id=numero, cliente=self.cliente, items=items, valor_venta=total,
                                        resumen_pedido='Resumen Secreto')
        if pagado is not None:
            factorias.crear_pago(pedido=pedido, monto=pagado, nota=nota)
        return pedido

    def cotizacion(self, folio, total, cantidad):
        return factorias.crear_cotizacion(
            folio=folio, cliente=self.cliente, resumen='Resumen Secreto', valor_total=total,
            items=[{'producto': self.metro, 'cantidad': cantidad, 'precio_unitario': 7140}])

    def armar(self):
        # 1,014 x 7.140 = 7.240; «Editar» propone 7.211: cambia $29 y, pagado completo, queda negativo.
        self.pedido(900_001, 7240, '1.01', pagado=7240,
                    nota='Abono inicial por conversión de la cotización folio 7')
        # 1,004 x 100.000: cambia $400. Sin pagos y creado con «Reabrir».
        self.pedido(900_002, 100_400, '1.00', precio=100_000)
        factorias.crear_evento(tipo='pedido_duplicado', entidad='pedido', entidad_id=900_002)
        # Cambia $1. Convertido desde una cotización, según el evento.
        self.pedido(900_003, 301, '1.00', precio=300, pagado=100)
        factorias.crear_evento(tipo='cotizacion_convertida', entidad='cotizacion', entidad_id=1,
                               resumen='Cotización folio 8 convertida en el pedido #900003')
        self.pedido(900_004, 7211, '1.01')                 # cuadra
        self.pedido(900_005, 5000)                         # sin ítems
        self.cotizacion(800_001, 7176, '1.01')             # compatible
        self.cotizacion(800_002, 7140, '1.00')             # cuadra

    def correr(self, **kwargs):
        salida = io.StringIO()
        pedidos, cotizaciones = script.ejecutar(lambda texto: salida.write(texto + '\n'), **kwargs)
        return pedidos, cotizaciones, salida.getvalue()

    def test_cuenta_pedidos_y_cotizaciones_por_separado(self):
        self.armar()
        pedidos, cotizaciones, salida = self.correr()
        self.assertEqual({f['numero']: f['categoria'] for f in pedidos},
                         {900_001: 5, 900_002: 5, 900_003: 5, 900_004: 2, 900_005: 1})
        self.assertEqual({f['numero']: f['categoria'] for f in cotizaciones}, {800_001: 5, 800_002: 2})
        self.assertIn('detalle de la categoría 5 (3)', salida)
        self.assertIn('detalle de la categoría 5 (1)', salida)
        de_pedidos, de_cotizaciones = salida.split('## Cotizaciones', 1)
        self.assertIn('- Con pagos: 2', de_pedidos)
        self.assertIn('guardar: 1', de_pedidos)
        self.assertIn('conversión de cotización (al menos): 2', de_pedidos)
        self.assertIn('«Reabrir» (al menos): 1', de_pedidos)
        for rango in ('hasta $2', 'de $3 a $100', 'más de $100'):
            self.assertRegex(de_pedidos, rf'\| {re.escape(rango)} +\| +1 \|')
        self.assertNotIn('Con pagos', de_cotizaciones)
        self.assertRegex(de_cotizaciones, r'\| de \$3 a \$100 +\| +1 \|')

    def test_sin_ids_no_muestra_numeros_ni_datos(self):
        self.armar()
        _, _, salida = self.correr()
        for prohibido in ('900001', '900002', '900003', '900004', '900005', '800001', '800002',
                          'Nombre Secreto', 'Resumen Secreto', 'Producto Secreto', '1234 5678',
                          '12.345.678-5', '7240', '7.240', '100400', '100.400'):
            self.assertNotIn(prohibido, salida)

    def test_con_ids_solo_muestra_la_categoria_5(self):
        self.armar()
        with mock.patch.dict(connection.settings_dict, {'NAME': 'manzagrafica_replica'}):
            codigo, salida = correr_main(['--ids'])
        self.assertEqual(codigo, 0)
        self.assertIn('- Pedidos: #900001, #900002, #900003', salida)
        self.assertIn('- Cotizaciones (folio): #800001', salida)
        for prohibido in ('900004', '900005', '800002', 'Nombre Secreto', 'Resumen Secreto', '1234 5678'):
            self.assertNotIn(prohibido, salida)

    def test_no_escribe_en_la_base(self):
        self.armar()

        def foto():
            modelos = (Pedido, ItemPedido, Pago, Cotizacion, ItemCotizacion, Producto, RegistroEvento)
            return [list(modelo.objects.order_by('pk').values()) for modelo in modelos]

        antes = foto()
        with CaptureQueriesContext(connection) as capturadas:
            self.correr(con_ids=True)
        self.assertEqual(foto(), antes)
        escrituras = [c['sql'] for c in capturadas.captured_queries
                      if c['sql'].lstrip().split(None, 1)[0].upper() in ('INSERT', 'UPDATE', 'DELETE')]
        self.assertEqual(escrituras, [])
