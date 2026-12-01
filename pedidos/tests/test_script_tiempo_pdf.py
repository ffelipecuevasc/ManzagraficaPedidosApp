"""Script versionado `scripts/diagnostico/tiempo_pdf_cotizacion.py` (05-07, AUD-05-033).

Cubre lo que el script promete, sin réplica y sin generar un PDF real:
    (a) se niega con cualquier base que no sea `manzagrafica_replica`, sin consultar;
    (b) descarta las 2 primeras corridas y usa la mediana y el máximo de la 3 a la 7;
    (c) no imprime nombres, RUT ni montos;
    (d) no deja cambios en la base (la transacción se deshace).

Para (c) y (d) se corre `ejecutar()` sobre la base de pruebas con datos de fábrica y con
`weasyprint.HTML` reemplazado por un doble: se mide el camino completo del script, no WeasyPrint.
"""
import contextlib
import importlib.util
import io
from pathlib import Path
from unittest import mock

from django.conf import settings
from django.contrib.sessions.models import Session
from django.test import SimpleTestCase, TestCase

from pedidos.models import Cotizacion, ItemCotizacion
from pedidos.tests.factorias import (
    crear_cliente, crear_cotizacion, crear_producto, crear_usuario,
)

RUTA_SCRIPT = Path(__file__).resolve().parents[2] / 'scripts' / 'diagnostico' / 'tiempo_pdf_cotizacion.py'


def cargar_script():
    spec = importlib.util.spec_from_file_location('tiempo_pdf_cotizacion', RUTA_SCRIPT)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def ejecutar_main(script):
    salida = io.StringIO()
    with contextlib.redirect_stdout(salida):
        codigo = script.main()
    return codigo, salida.getvalue()


class NegativaDeReplicaTests(SimpleTestCase):
    """(a) Con otra base se niega con código 2 antes de consultar (SimpleTestCase no deja consultar)."""

    def setUp(self):
        self.script = cargar_script()

    def test_con_la_base_de_pruebas_se_niega(self):
        codigo, salida = ejecutar_main(self.script)
        self.assertEqual(codigo, 2)
        self.assertIn('NO SE EJECUTA', salida)
        self.assertIn('manzagrafica_replica', salida)

    def test_con_la_base_local_o_de_produccion_se_niega(self):
        for nombre in ('manzagrafica_local', 'manzagrafica', 'manzagrafica_e2e'):
            with self.subTest(base=nombre):
                with mock.patch.dict(settings.DATABASES['default'], {'NAME': nombre}):
                    codigo, salida = ejecutar_main(self.script)
                self.assertEqual(codigo, 2)
                self.assertIn(f'{nombre!r}', salida)

    def test_con_un_servidor_no_local_se_niega_aunque_la_base_sea_la_replica(self):
        with mock.patch.dict(settings.DATABASES['default'],
                             {'NAME': 'manzagrafica_replica', 'HOST': 'bd.ejemplo.invalido'}):
            codigo, salida = ejecutar_main(self.script)
        self.assertEqual(codigo, 2)
        self.assertIn('no es local', salida)


class ResumenTests(SimpleTestCase):
    """(b) Las corridas 1 y 2 no cuentan, aunque sean las más lentas."""

    def setUp(self):
        self.script = cargar_script()

    def test_constantes_del_metodo_de_la_05_03(self):
        self.assertEqual(self.script.CORRIDAS, 7)
        self.assertEqual(self.script.DESCARTE, 2)

    def test_descarta_las_dos_primeras_y_usa_mediana_y_maximo_de_la_3_a_la_7(self):
        corridas = [9000, 8000, 10, 50, 30, 20, 40]
        self.assertEqual(self.script.resumen(corridas), (30, 50))

    def test_mediana_con_valores_repetidos(self):
        self.assertEqual(self.script.resumen([1, 1, 5, 5, 5, 7, 9]), (5, 9))


class EjecucionSobreLaBaseDePruebasTests(TestCase):
    """(c) y (d): el camino completo del script, con WeasyPrint reemplazado por un doble."""

    NOMBRE = 'Cliente Confidencial Prueba'
    RUT = '11.111.111-1'
    PRECIO = 987_654

    def setUp(self):
        self.script = cargar_script()
        crear_usuario()
        cliente = crear_cliente(nombre=self.NOMBRE, rut=self.RUT)
        producto = crear_producto(nombre='Producto Secreto Prueba')
        item = {'producto': producto, 'precio_unitario': self.PRECIO}
        crear_cotizacion(cliente=cliente, items=[item, item, item], valor_total=self.PRECIO * 3)
        crear_cotizacion(cliente=cliente, items=[item], valor_total=self.PRECIO)

    def ejecutar(self):
        lineas = []
        html_falso = mock.MagicMock()
        html_falso.return_value.write_pdf.return_value = b'%PDF-falso'
        # La suite ya preparó el entorno de pruebas: el script no debe hacerlo de nuevo.
        with mock.patch('weasyprint.HTML', html_falso), \
                mock.patch('django.test.utils.setup_test_environment'), \
                mock.patch('django.test.utils.teardown_test_environment'):
            self.script.ejecutar(lineas.append)
        return '\n'.join(lineas), html_falso

    def test_mide_las_dos_cotizaciones_sin_generar_un_pdf_real(self):
        texto, html_falso = self.ejecutar()
        self.assertIn('más ítems: 3 ítems', texto)
        self.assertIn('menos ítems: 1 ítems', texto)
        # Vista + partes, 7 corridas por cotización: 2 × 7 × 2 = 28 PDF «generados» por el doble.
        self.assertEqual(html_falso.return_value.write_pdf.call_count, 28)

    def test_no_imprime_nombres_rut_ni_montos(self):
        texto, _ = self.ejecutar()
        for prohibido in (self.NOMBRE, 'Producto Secreto Prueba', self.RUT, '11111111',
                          str(self.PRECIO), '987.654', str(self.PRECIO * 3), '2.962.962'):
            with self.subTest(prohibido=prohibido):
                self.assertNotIn(prohibido, texto)

    def test_no_deja_cambios_en_la_base(self):
        antes = (Session.objects.count(), Cotizacion.objects.count(), ItemCotizacion.objects.count())
        self.ejecutar()
        despues = (Session.objects.count(), Cotizacion.objects.count(), ItemCotizacion.objects.count())
        # `force_login` crea una sesión dentro del script: si la transacción no se deshiciera, quedaría.
        self.assertEqual(antes, despues)
