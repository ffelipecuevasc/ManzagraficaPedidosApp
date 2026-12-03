"""Pruebas del script de abonos perdidos (iteración 14-07).

No son regresiones (no corrigen un defecto): no consumen números R. Corren en la base de
pruebas; el script real solo corre en la réplica.
"""

import contextlib
import importlib.util
import io
import tempfile
from pathlib import Path

from django.db import connection
from django.test import SimpleTestCase, TestCase
from django.test.utils import CaptureQueriesContext

from pedidos.models import Pago, Pedido, RegistroEvento
from pedidos.tests import factorias
from pedidos.tests.factorias import momento_chile

RAIZ = Path(__file__).resolve().parents[2]
RUTA_SCRIPT = RAIZ / 'scripts' / 'diagnostico' / 'abonos_perdidos.py'


def cargar_script():
    spec = importlib.util.spec_from_file_location('abonos_perdidos', RUTA_SCRIPT)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


script = cargar_script()


def correr_main(argv):
    salida = io.StringIO()
    with contextlib.redirect_stdout(salida):
        codigo = script.main(argv)
    return codigo, salida.getvalue()


class GuardasTests(SimpleTestCase):
    databases = {'default'}

    def test_se_niega_con_otra_base_antes_de_consultar(self):
        with CaptureQueriesContext(connection) as capturadas:
            codigo, salida = correr_main([])
        self.assertEqual(codigo, 2)
        self.assertIn('NO SE EJECUTA', salida)
        self.assertEqual(len(capturadas.captured_queries), 0)

    def test_csv_dentro_del_repositorio_se_rechaza(self):
        ruta, motivo = script.ruta_csv_permitida(str(RAIZ / 'abonos.csv'))
        self.assertIsNone(ruta)
        self.assertIn('repositorio', motivo)
        codigo, salida = correr_main(['--csv', str(RAIZ / 'scripts' / 'abonos.csv')])
        self.assertEqual(codigo, 2)
        self.assertIn('dentro del repositorio', salida)

    def test_csv_fuera_del_repositorio_se_acepta(self):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta, motivo = script.ruta_csv_permitida(str(Path(carpeta) / 'abonos.csv'))
        self.assertIsNone(motivo)
        self.assertIsNotNone(ruta)

    def test_marca_pura(self):
        antes, despues = momento_chile(2026, 11, 1), momento_chile(2026, 11, 2)
        self.assertEqual(script.marca(antes, despues), 'A')
        self.assertEqual(script.marca(None, despues), 'A')
        self.assertEqual(script.marca(despues, antes), 'B')
        self.assertEqual(script.marca(antes, None), 'B')
        self.assertEqual(script.marca(None, None), 'B')


class ClasificacionTests(TestCase):
    def setUp(self):
        self.cliente = factorias.crear_cliente(nombre='Nombre Secreto', telefono='+56 9 1234 5678')

    def pedido(self, estado='TERMINADO', valor=20_000):
        return factorias.crear_pedido(cliente=self.cliente, estado=estado, valor_venta=valor)

    def editar(self, pedido, momento):
        factorias.crear_evento(momento=momento, tipo='pedido_modificado', entidad='pedido',
                               entidad_id=pedido.pk)

    def pagar(self, pedido, momento, monto=5_000):
        factorias.crear_pago(pedido=pedido, monto=monto, fecha=momento, nota='Nota privada')

    def armar(self):
        dia1, dia2 = momento_chile(2026, 11, 10), momento_chile(2026, 11, 20)
        self.pago_luego_edicion = self.pedido()
        self.pagar(self.pago_luego_edicion, dia1)
        self.editar(self.pago_luego_edicion, dia2)

        self.edicion_luego_pago = self.pedido(estado='ENTREGADO')
        self.editar(self.edicion_luego_pago, dia1)
        self.pagar(self.edicion_luego_pago, dia2)

        self.sin_pagos_editado = self.pedido()
        self.editar(self.sin_pagos_editado, dia1)

        self.sin_pagos_sin_edicion = self.pedido()

        self.pagado_completo = self.pedido()
        self.pagar(self.pagado_completo, dia1, monto=20_000)
        self.editar(self.pagado_completo, dia2)

        # Activos (D5 = B): entran solo con edición posterior al último pago, siempre con marca A.
        self.activo_editado_sin_pagos = self.pedido(estado='EN_PROCESO')
        self.editar(self.activo_editado_sin_pagos, dia1)

        self.activo_pago_luego_edicion = self.pedido(estado='PENDIENTE')
        self.pagar(self.activo_pago_luego_edicion, dia1)
        self.editar(self.activo_pago_luego_edicion, dia2)

        self.activo_edicion_luego_pago = self.pedido(estado='EN_PROCESO')
        self.editar(self.activo_edicion_luego_pago, dia1)
        self.pagar(self.activo_edicion_luego_pago, dia2)

        self.activo_sin_edicion = self.pedido(estado='PENDIENTE')
        self.pagar(self.activo_sin_edicion, dia1)

        self.activo_pagado_y_editado = self.pedido(estado='EN_PROCESO')
        self.pagar(self.activo_pagado_y_editado, dia1, monto=20_000)
        self.editar(self.activo_pagado_y_editado, dia2)

        # Un evento de otra entidad con el mismo id no cuenta como edición.
        factorias.crear_evento(momento=dia2, tipo='pedido_modificado', entidad='pago',
                               entidad_id=self.sin_pagos_sin_edicion.pk)

    def correr(self, **kwargs):
        salida = io.StringIO()
        filas = script.ejecutar(lambda texto: salida.write(texto + '\n'), **kwargs)
        return filas, salida.getvalue()

    def test_clasifica_a_y_b(self):
        self.armar()
        filas, _ = self.correr()
        marcas = {f['pedido']: f['marca'] for f in filas}
        self.assertEqual(marcas, {
            self.pago_luego_edicion.pk: 'A',
            self.sin_pagos_editado.pk: 'A',
            self.activo_editado_sin_pagos.pk: 'A',
            self.activo_pago_luego_edicion.pk: 'A',
            self.edicion_luego_pago.pk: 'B',
            self.sin_pagos_sin_edicion.pk: 'B',
        })
        self.assertEqual([f['marca'] for f in filas], ['A', 'A', 'A', 'A', 'B', 'B'])
        estados = {f['pedido']: f['estado'] for f in filas}
        self.assertEqual(estados[self.activo_pago_luego_edicion.pk], 'PENDIENTE')
        self.assertEqual(estados[self.edicion_luego_pago.pk], 'ENTREGADO')
        fila = next(f for f in filas if f['pedido'] == self.pago_luego_edicion.pk)
        self.assertEqual((fila['valor_venta'], fila['total_pagado'], fila['saldo']), (20_000, 5_000, 15_000))

    def test_activos_sin_edicion_posterior_no_entran(self):
        self.armar()
        filas, _ = self.correr()
        ids = {f['pedido'] for f in filas}
        for fuera in (self.activo_edicion_luego_pago, self.activo_sin_edicion,
                      self.activo_pagado_y_editado, self.pagado_completo):
            self.assertNotIn(fuera.pk, ids)

    def test_entra_pura(self):
        self.assertTrue(script.entra('TERMINADO', 1, 'B'))
        self.assertTrue(script.entra('EN_PROCESO', 1, 'A'))
        self.assertFalse(script.entra('PENDIENTE', 1, 'B'))
        self.assertFalse(script.entra('ENTREGADO', 0, 'A'))
        self.assertFalse(script.entra('EN_PROCESO', 0, 'A'))

    def test_salida_sin_datos_personales_y_con_conteos(self):
        self.armar()
        _, salida = self.correr()
        for prohibido in ('Nombre Secreto', '+56 9 1234 5678', '1234 5678', 'Nota privada', '12.345.678-5'):
            self.assertNotIn(prohibido, salida)
        self.assertIn('| A     |       4 |', salida)
        self.assertIn('| Estado ', salida)
        self.assertIn('EN_PROCESO', salida)
        self.assertIn('365 días', salida)
        self.assertIn('2026-10-25', salida)

    def test_csv_sin_datos_personales(self):
        self.armar()
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / 'abonos.csv'
            self.correr(ruta_csv=ruta)
            contenido = ruta.read_text(encoding='utf-8-sig')
        lineas = contenido.strip().splitlines()
        self.assertEqual(len(lineas), 7)
        self.assertTrue(lineas[0].startswith('pedido;estado;'))
        self.assertIn(';PENDIENTE;', contenido)
        self.assertNotIn('Nombre Secreto', contenido)
        self.assertNotIn('1234 5678', contenido)

    def test_no_escribe_en_la_base(self):
        self.armar()

        def foto():
            return (list(Pedido.objects.order_by('pk').values()),
                    list(Pago.objects.order_by('pk').values()),
                    list(RegistroEvento.objects.order_by('pk').values()))

        antes = foto()
        with CaptureQueriesContext(connection) as capturadas:
            self.correr()
        self.assertEqual(foto(), antes)
        escrituras = [c['sql'] for c in capturadas.captured_queries
                      if c['sql'].lstrip().split(None, 1)[0].upper() in ('INSERT', 'UPDATE', 'DELETE')]
        self.assertEqual(escrituras, [])
