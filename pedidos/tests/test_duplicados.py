"""Duplicados históricos de pedidos, de solo lectura (iteración 06-04, bloque B; D2, P12 y P13).

Un duplicado es un pedido del mismo cliente, con los mismos ítems (producto y cantidad), creado con
hasta 60 s de diferencia de otro (inclusive, entre consecutivos). La consulta solo cuenta: nunca
borra, nunca escribe y no deja eventos. El instante es `fecha_solicitud`. La salida lleva conteos y,
solo con `--ids`, números de pedido y fechas: nunca nombres, resúmenes ni montos.

Los datos son ficticios: las pruebas crean sus propios clientes y usuarios con las factorías.
"""
import inspect
from datetime import datetime, timedelta, timezone as zona
from decimal import Decimal
from io import StringIO
from unittest import mock

from django.core.management import call_command
from django.db import connection
from django.test import SimpleTestCase, TestCase
from django.test.utils import CaptureQueriesContext

from pedidos import duplicados
from pedidos.models import (
    Cliente, HistorialBD, ItemPedido, Pago, Pedido, Producto, RegistroEvento,
)

from . import factorias

def conteos():
    return {modelo.__name__: modelo.objects.count()
            for modelo in (Pedido, ItemPedido, Pago, Cliente, Producto, RegistroEvento, HistorialBD)}


class DuplicadosBase(TestCase):
    def setUp(self):
        self.cliente = factorias.crear_cliente()
        self.producto = factorias.crear_producto()
        self.otro_producto = factorias.crear_producto()
        self.t0 = factorias.momento_chile(2026, 12, 1, 10, 0)

    def pedido(self, segundos=0, cliente=None, items=None, momento=None, **campos):
        """Un pedido creado `segundos` después de `t0` (o en `momento`); por defecto 2 de un producto."""
        if items is None:
            items = [{'producto': self.producto, 'cantidad': '2'}]
        if momento is None:
            momento = self.t0 + timedelta(seconds=segundos)
        return factorias.crear_pedido(cliente=cliente or self.cliente, items=items,
                                      fecha_solicitud=momento, **campos)

    def limpiar(self):
        ItemPedido.objects.all().delete()
        Pedido.objects.all().delete()


# ---------------------------------------------------------------------------
# B1 a B4 · La definición de «duplicado»
# ---------------------------------------------------------------------------
class DefinicionTests(DuplicadosBase):
    def test_b1_mismo_cliente_mismos_items_a_diez_segundos(self):
        a, b = self.pedido(0), self.pedido(10)
        resultado = duplicados.buscar_duplicados()
        self.assertEqual(resultado.pedidos_revisados, 2)
        self.assertEqual(len(resultado.grupos), 1)
        self.assertEqual(resultado.pedidos_en_grupos, 2)
        self.assertEqual(resultado.sobrantes, 1)
        self.assertEqual(resultado.grupos[0].pedidos, (a.pk, b.pk))

    def test_b2_borde_de_60_segundos_inclusive(self):
        self.pedido(0)
        self.pedido(60)                                  # exactamente 60,000000 s: entra
        self.assertEqual(len(duplicados.buscar_duplicados().grupos), 1)
        self.limpiar()
        self.pedido(0)
        self.pedido(momento=self.t0 + timedelta(seconds=60, microseconds=1))   # 60,000001 s: no
        self.assertEqual(len(duplicados.buscar_duplicados().grupos), 0)

    def test_b3_lo_que_no_cuenta_y_lo_que_si(self):
        otro_cliente = factorias.crear_cliente()
        casos_que_no = {
            'otro cliente': dict(cliente=otro_cliente),
            'otro producto': dict(items=[{'producto': self.otro_producto, 'cantidad': '2'}]),
            'otra cantidad': dict(items=[{'producto': self.producto, 'cantidad': '3'}]),
            'un ítem de más': dict(items=[{'producto': self.producto, 'cantidad': '2'},
                                          {'producto': self.otro_producto, 'cantidad': '1'}]),
        }
        for descripcion, campos in casos_que_no.items():
            with self.subTest(no_cuenta=descripcion):
                self.limpiar()
                self.pedido(0)
                self.pedido(10, **campos)
                self.assertEqual(len(duplicados.buscar_duplicados().grupos), 0)

        casos_que_si = {
            'cantidad 2 y 2,00': dict(items=[{'producto': self.producto, 'cantidad': '2.00'}]),
            'otro precio unitario': dict(items=[{'producto': self.producto, 'cantidad': '2',
                                                 'precio_unitario': 99_999}]),
        }
        for descripcion, campos in casos_que_si.items():
            with self.subTest(si_cuenta=descripcion):
                self.limpiar()
                self.pedido(0)
                self.pedido(10, **campos)
                self.assertEqual(len(duplicados.buscar_duplicados().grupos), 1)

        with self.subTest(si_cuenta='ítems en otro orden'):
            self.limpiar()
            dos = [{'producto': self.producto, 'cantidad': '2'},
                   {'producto': self.otro_producto, 'cantidad': '1'}]
            self.pedido(0, items=dos)
            self.pedido(10, items=list(reversed(dos)))
            self.assertEqual(len(duplicados.buscar_duplicados().grupos), 1)

    def test_b4_cadena_entre_consecutivos(self):
        # A–B 40 s y B–C 40 s: C está a 80 s de A, pero la cadena es entre consecutivos.
        a, b, c = self.pedido(0), self.pedido(40), self.pedido(80)
        resultado = duplicados.buscar_duplicados()
        self.assertEqual([g.pedidos for g in resultado.grupos], [(a.pk, b.pk, c.pk)])
        self.assertEqual((resultado.pedidos_en_grupos, resultado.sobrantes), (3, 2))
        self.assertEqual(resultado.de_tres_o_mas, 1)

        # A–B 40 s y B–C 70 s: un grupo de 2 y C suelto.
        self.limpiar()
        a, b, c = self.pedido(0), self.pedido(40), self.pedido(110)
        resultado = duplicados.buscar_duplicados()
        self.assertEqual([g.pedidos for g in resultado.grupos], [(a.pk, b.pk)])
        self.assertEqual((resultado.pedidos_en_grupos, resultado.sobrantes), (2, 1))

    def test_b8_el_orden_es_por_fecha_solicitud_y_no_por_id(self):
        # Ids crecientes con fechas desordenadas: por id, 90 → 0 → 50 cortaría la cadena.
        primero, segundo, tercero = self.pedido(90), self.pedido(0), self.pedido(50)
        resultado = duplicados.buscar_duplicados()
        self.assertEqual([g.pedidos for g in resultado.grupos],
                         [(segundo.pk, tercero.pk, primero.pk)])


# ---------------------------------------------------------------------------
# B5 a B7 · Sin ítems, desgloses y mes de Chile
# ---------------------------------------------------------------------------
class DesgloseTests(DuplicadosBase):
    def test_b5_sin_items_cuenta_pero_se_separa(self):
        self.pedido(0, items=())
        self.pedido(20, items=())
        resultado = duplicados.buscar_duplicados()
        self.assertEqual(len(resultado.grupos), 1)
        self.assertEqual(resultado.sin_items, 1)

    def test_b6_desgloses(self):
        valor = {'resumen_pedido': 'Mismo resumen', 'valor_venta': 5_000}
        self.pedido(0, **valor)
        self.pedido(3, **valor)                                  # grupo de 2, ≤ 5 s, todo igual
        otro = factorias.crear_cliente()
        self.pedido(0, cliente=otro, resumen_pedido='Uno', valor_venta=1_000)
        self.pedido(30, cliente=otro, resumen_pedido='Dos', valor_venta=2_000)
        self.pedido(60, cliente=otro, resumen_pedido='Tres', valor_venta=3_000)   # grupo de 3
        resultado = duplicados.buscar_duplicados()
        self.assertEqual(len(resultado.grupos), 2)
        self.assertEqual((resultado.de_dos, resultado.de_tres_o_mas), (1, 1))
        self.assertEqual((resultado.hasta_5s, resultado.de_5_a_60s), (1, 1))
        self.assertEqual((resultado.mismo_resumen, resultado.mismo_valor), (1, 1))
        self.assertEqual(resultado.sin_items, 0)
        self.assertEqual(resultado.pedidos_en_grupos, 5)
        self.assertEqual(resultado.sobrantes, 3)

    def test_b7_el_mes_es_el_de_chile_y_no_el_de_utc(self):
        # 2026-12-01 02:30 UTC son las 23:30 del 30-11 en Chile (horario de verano, UTC-3).
        inicio = datetime(2026, 12, 1, 2, 30, tzinfo=zona.utc)
        self.pedido(momento=inicio)
        self.pedido(momento=inicio + timedelta(seconds=10))
        resultado = duplicados.buscar_duplicados()
        self.assertEqual(resultado.por_mes, {'2026-11': 1})
        self.assertEqual(resultado.grupos[0].mes, '2026-11')

    def test_b7_bis_los_meses_salen_ordenados(self):
        for mes in (3, 1, 2):
            inicio = factorias.momento_chile(2026, mes, 10)
            self.pedido(momento=inicio)
            self.pedido(momento=inicio + timedelta(seconds=5))
        self.assertEqual(list(duplicados.buscar_duplicados().por_mes), ['2026-01', '2026-02', '2026-03'])


# ---------------------------------------------------------------------------
# B9 y B10 · Solo lectura y consultas constantes
# ---------------------------------------------------------------------------
class SoloLecturaTests(DuplicadosBase):
    def test_b9_no_escribe_ni_deja_eventos_ni_pide_migracion(self):
        self.pedido(0)
        self.pedido(10)
        antes = conteos()
        with mock.patch('pedidos.eventos.registrar_evento') as evento, \
                CaptureQueriesContext(connection) as consultas:
            duplicados.buscar_duplicados()
            call_command('contar_duplicados', stdout=StringIO())
        self.assertEqual(conteos(), antes)
        evento.assert_not_called()
        escrituras = [c['sql'] for c in consultas.captured_queries if c['sql'].lstrip().upper().startswith(
            ('INSERT', 'UPDATE', 'DELETE', 'CREATE', 'ALTER', 'DROP', 'REPLACE', 'TRUNCATE'))]
        self.assertEqual(escrituras, [])
        # Sin migración: `makemigrations --check` sale con error si hay cambios de modelo sin migrar.
        call_command('makemigrations', check=True, dry_run=True, verbosity=0)

    def test_b9_el_codigo_nuevo_no_tiene_como_escribir_ni_imprimir(self):
        from pedidos.management.commands import contar_duplicados
        prohibidos = ('.delete(', '.save(', '.create(', '.update(', 'bulk_', 'get_or_create',
                      'update_or_create', 'registrar_evento', 'transaction', 'print(', '.raw(', 'cursor(')
        for modulo in (duplicados, contar_duplicados):
            fuente = inspect.getsource(modulo)
            for token in prohibidos:
                with self.subTest(modulo=modulo.__name__, token=token):
                    self.assertNotIn(token, fuente)

    def test_b10_las_consultas_no_crecen_con_los_pedidos(self):
        def construir(cantidad):
            Pedido.objects.all().delete()
            for i in range(cantidad):
                cliente = factorias.crear_cliente()
                items = [{'producto': self.producto, 'cantidad': str(i % 4 + 1)},
                         {'producto': self.otro_producto, 'cantidad': '1'}]
                self.pedido(i * 1000, cliente=cliente, items=items)
                if i % 5 == 0:                                 # cada quinto tiene su duplicado
                    self.pedido(i * 1000 + 5, cliente=cliente, items=items)

        cuentas = {}
        for cantidad in (10, 200):
            construir(cantidad)
            with CaptureQueriesContext(connection) as consultas:
                resultado = duplicados.buscar_duplicados()
            self.assertEqual(len(resultado.grupos), len(range(0, cantidad, 5)))
            cuentas[cantidad] = len(consultas)
        self.assertEqual(cuentas[10], cuentas[200])
        self.assertEqual(cuentas[200], 2)          # pedidos y, solo de los candidatos, sus ítems

    def test_b10_bis_sin_candidatos_es_una_sola_consulta(self):
        self.pedido(0)
        self.pedido(500)                           # mismo cliente, pero a más de 60 s
        with CaptureQueriesContext(connection) as consultas:
            resultado = duplicados.buscar_duplicados()
        self.assertEqual((len(resultado.grupos), len(consultas)), (0, 1))


# ---------------------------------------------------------------------------
# B11 y B12 · La orden
# ---------------------------------------------------------------------------
class OrdenTests(DuplicadosBase):
    def ejecutar(self, **opciones):
        salida = StringIO()
        with mock.patch('builtins.print') as imprimir, self.assertNoLogs('pedidos', level='DEBUG'):
            call_command('contar_duplicados', stdout=salida, **opciones)
        imprimir.assert_not_called()
        return salida.getvalue()

    def test_b11_la_salida_lleva_conteos_y_nunca_datos_de_clientes(self):
        cliente = factorias.crear_cliente(nombre='Cliente Reservado Ñandú', telefono='+56 9 7777 7777')
        campos = {'resumen_pedido': 'Resumen reservado del trabajo', 'valor_venta': 987_654}
        a = self.pedido(0, cliente=cliente, **campos)
        b = self.pedido(3, cliente=cliente, **campos)
        texto = self.ejecutar()

        self.assertIn('solo lectura', texto)
        self.assertIn('Pedidos revisados: 2', texto)
        self.assertIn('Grupos de duplicados: 1', texto)
        self.assertIn('sobrantes: 1', texto)
        self.assertIn('2026-12: 1', texto)                 # por mes de Chile
        self.assertIn('Es un piso: los duplicados que ya se borraron no aparecen', texto)
        reservados = ('Reservado', 'Ñandú', '7777 7777', 'Resumen reservado', '987.654', '987654', '+56')
        for reservado in reservados:
            self.assertNotIn(reservado, texto)
        self.assertNotIn('#', texto)                       # sin --ids no hay números de pedido

        con_ids = self.ejecutar(ids=True)
        self.assertIn(f'#{a.pk}', con_ids)
        self.assertIn(f'#{b.pk}', con_ids)
        self.assertIn('01-12-2026 10:00:00', con_ids)      # fecha de Chile del primero del grupo
        for reservado in reservados:
            self.assertNotIn(reservado, con_ids)

    def test_b11_bis_puntos_de_miles_y_coma_decimal(self):
        resultado = duplicados.Resultado(pedidos_revisados=1234, grupos=())
        with mock.patch('pedidos.duplicados.buscar_duplicados', return_value=resultado):
            texto = self.ejecutar()
        self.assertIn('Pedidos revisados: 1.234', texto)
        self.assertRegex(texto, r'Tiempo de la consulta: \d+,\d{3} s')

    def test_b12_sin_pedidos_y_con_un_solo_pedido(self):
        for preparar in (lambda: None, lambda: self.pedido(0)):
            with self.subTest(pedidos=Pedido.objects.count()):
                preparar()
                texto = self.ejecutar()
                self.assertIn('Grupos de duplicados: 0', texto)
                self.assertIn('sobrantes: 0', texto)
                self.assertIn('Es un piso', texto)
        self.assertEqual(len(duplicados.buscar_duplicados().grupos), 0)


# ---------------------------------------------------------------------------
# Funciones puras (sin base de datos)
# ---------------------------------------------------------------------------
class FuncionesPurasTests(SimpleTestCase):
    def test_la_firma_ignora_el_orden_y_compara_decimales_por_valor(self):
        a = duplicados.firma_de_items([(2, Decimal('1.00')), (1, Decimal('2'))])
        b = duplicados.firma_de_items([(1, Decimal('2.00')), (2, Decimal('1'))])
        self.assertEqual(a, b)
        self.assertEqual(duplicados.firma_de_items([(1, Decimal('20.00'))]),
                         duplicados.firma_de_items([(1, Decimal('20'))]))
        self.assertNotEqual(duplicados.firma_de_items([(1, Decimal('2'))]),
                            duplicados.firma_de_items([(1, Decimal('3'))]))
        self.assertEqual(duplicados.firma_de_items([]), ())

    def test_la_firma_repetida_cuenta_dos_veces_el_mismo_producto(self):
        # Dos líneas del mismo producto no son una sola línea con la suma: son otro pedido.
        dos_lineas = duplicados.firma_de_items([(1, Decimal('1')), (1, Decimal('1'))])
        una_linea = duplicados.firma_de_items([(1, Decimal('2'))])
        self.assertNotEqual(dos_lineas, una_linea)

    def test_candidatos_son_los_vecinos_del_mismo_cliente_a_60_s_o_menos(self):
        base = datetime(2026, 12, 1, 13, 0, tzinfo=zona.utc)
        fila = duplicados.FilaPedido
        filas = [
            fila(1, 10, base, 'a', 0),
            fila(2, 10, base + timedelta(seconds=60), 'a', 0),      # vecino de 1 a 60 s
            fila(3, 10, base + timedelta(seconds=500), 'a', 0),     # solo
            fila(4, 11, base, 'a', 0),                              # otro cliente: solo
        ]
        self.assertEqual(duplicados.candidatos(filas), {1, 2})

    def test_agrupar_ordena_aunque_las_filas_lleguen_desordenadas(self):
        base = datetime(2026, 12, 1, 13, 0, tzinfo=zona.utc)
        fila = duplicados.FilaPedido
        filas = [fila(3, 10, base + timedelta(seconds=90), 'a', 0),
                 fila(1, 10, base, 'a', 0),
                 fila(2, 10, base + timedelta(seconds=50), 'a', 0)]
        items = {1: ((7, Decimal('1')),), 2: ((7, Decimal('1')),), 3: ((7, Decimal('1')),)}
        grupos = duplicados.agrupar(filas, items)
        self.assertEqual([g.pedidos for g in grupos], [(1, 2, 3)])
        self.assertEqual(grupos[0].diferencia_maxima, timedelta(seconds=50))

    def test_el_resultado_vacio_no_divide_ni_falla(self):
        resultado = duplicados.Resultado(pedidos_revisados=0, grupos=())
        self.assertEqual((resultado.pedidos_en_grupos, resultado.sobrantes, resultado.por_mes), (0, 0, {}))
        self.assertEqual(duplicados.VENTANA, timedelta(seconds=60))
