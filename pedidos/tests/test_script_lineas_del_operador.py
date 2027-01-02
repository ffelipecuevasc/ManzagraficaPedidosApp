"""Pruebas del script del conteo de líneas (iteración 09-01, día 0).

No son regresiones (no corrigen un defecto): no consumen números R. Corren en la base de pruebas;
el script real solo corre en la réplica. Todos los datos son de fábrica.
"""

import contextlib
import importlib.util
import io
from decimal import Decimal
from pathlib import Path
from unittest import mock

from django.db import connection
from django.test import SimpleTestCase, TestCase, override_settings
from django.test.utils import CaptureQueriesContext

from pedidos.models import Cotizacion, ItemCotizacion, ItemPedido, Pedido, Producto
from pedidos.tests import factorias

RAIZ = Path(__file__).resolve().parents[2]
RUTA_SCRIPT = RAIZ / 'scripts' / 'diagnostico' / 'lineas_del_operador.py'


def cargar_script():
    spec = importlib.util.spec_from_file_location('lineas_del_operador', RUTA_SCRIPT)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


script = cargar_script()


def correr_main(argv):
    salida = io.StringIO()
    with contextlib.redirect_stdout(salida):
        codigo = script.main(argv)
    return codigo, salida.getvalue()


class RedondeoTests(SimpleTestCase):
    def test_d7_redondea_las_mitades_hacia_arriba(self):
        # El caso testigo de la iteración: la pantalla de hoy da 61.
        self.assertEqual(script.subtotal_d7(Decimal('2.05'), 30), 62)
        self.assertTrue(script.cambia_en_pantalla(Decimal('2.05'), 30))
        self.assertFalse(script.cambia_al_editar(Decimal('2.05'), 30))   # 61,5 al par también da 62

    def test_la_mitad_al_par_de_editar_cambia(self):
        self.assertEqual(script.subtotal_d7(Decimal('0.25'), 17850), 4463)
        self.assertTrue(script.cambia_al_editar(Decimal('0.25'), 17850))  # hoy propone 4462
        self.assertFalse(script.cambia_en_pantalla(Decimal('0.25'), 17850))

    def test_coincide_con_la_cuenta_con_enteros(self):
        for centesimas in range(0, 1_000):
            cantidad = Decimal(centesimas) / 100
            for precio in (30, 3_450, 17_850):
                self.assertEqual(script.subtotal_d7(cantidad, precio), (centesimas * precio + 50) // 100)


class ContarTests(SimpleTestCase):
    def test_cuenta_lineas_y_registros_por_separado(self):
        lineas = [
            (1, Decimal('1'), -5), (1, Decimal('1'), -7),      # dos líneas, un registro
            (2, Decimal('0'), 100), (3, Decimal('-1'), 100),
            (4, Decimal('2.05'), 30),                          # cambia en la pantalla
            (5, Decimal('0.25'), 17850),                       # cambia al editar
            (6, Decimal('1'), 100),
        ]
        filas = {nombre: (n, registros) for nombre, n, registros in script.contar(lineas)}
        self.assertEqual(filas, {
            'Todas las líneas': (7, 6),
            'Precio negativo': (2, 1),
            'Cantidad 0 o negativa': (2, 2),
            'Cambia respecto de la pantalla de hoy': (1, 1),
            'Cambia respecto de lo que propone «Editar»': (1, 1),
            'Cambia respecto de cualquiera de las dos': (2, 2),
        })


class GuardasTests(SimpleTestCase):
    databases = {'default'}

    def assertSeNiega(self, texto):
        with CaptureQueriesContext(connection) as capturadas:
            codigo, salida = correr_main([])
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
    def setUp(self):
        cliente = factorias.crear_cliente(nombre='Nombre Secreto', telefono='+56 9 1234 5678')
        producto = factorias.crear_producto(valor_neto=7140, nombre='Producto Secreto')

        def linea(cantidad, precio):
            return {'producto': producto, 'cantidad': Decimal(cantidad), 'precio_unitario': precio}

        factorias.crear_pedido(id=900_001, cliente=cliente, resumen_pedido='Resumen Secreto',
                               valor_venta=987_654, items=[linea('1', -987_654), linea('0', 7140)])
        factorias.crear_cotizacion(folio=800_001, cliente=cliente, resumen='Resumen Secreto',
                                   items=[linea('-2', 7140), linea('2.05', 30)])

    def correr(self):
        salida = io.StringIO()
        pedidos, cotizaciones = script.ejecutar(lambda texto: salida.write(texto + '\n'))
        return pedidos, cotizaciones, salida.getvalue()

    def test_cuenta_pedidos_y_cotizaciones_por_separado(self):
        pedidos, cotizaciones, salida = self.correr()
        self.assertEqual([fila[1] for fila in pedidos], [2, 1, 1, 0, 0, 0])
        self.assertEqual([fila[1] for fila in cotizaciones], [2, 0, 1, 1, 0, 1])
        self.assertIn('## Pedidos', salida)
        self.assertIn('## Cotizaciones', salida)

    def test_no_muestra_datos_ni_numeros(self):
        _, _, salida = self.correr()
        for prohibido in ('900001', '800001', 'Nombre Secreto', 'Resumen Secreto', 'Producto Secreto',
                          '1234 5678', '12.345.678-5', '987654', '987.654', '7140', '7.140'):
            self.assertNotIn(prohibido, salida)

    def test_corre_en_la_replica_y_no_escribe(self):
        modelos = (Pedido, ItemPedido, Cotizacion, ItemCotizacion, Producto)

        def foto():
            return [list(modelo.objects.order_by('pk').values()) for modelo in modelos]

        antes = foto()
        with mock.patch.dict(connection.settings_dict, {'NAME': 'manzagrafica_replica'}):
            with CaptureQueriesContext(connection) as capturadas:
                codigo, salida = correr_main([])
        self.assertEqual(codigo, 0)
        self.assertIn('## Cotizaciones', salida)
        self.assertEqual(foto(), antes)
        escrituras = [c['sql'] for c in capturadas.captured_queries
                      if c['sql'].lstrip().split(None, 1)[0].upper() in ('INSERT', 'UPDATE', 'DELETE')]
        self.assertEqual(escrituras, [])
