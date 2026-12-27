"""Pruebas de equivalencia de los selectores de lectura, sin cliente HTTP (07-02, pasos 14 a 16).

Cada selector devuelve **las mismas cifras y hace las mismas consultas** que el código de la vista del
que salió (D7, reglas 7 y 8). Las cifras salen de la línea base medida el 2026-12-15 con la vista de
antes, sobre estos mismos datos inventados: 9 pedidos con estados, fechas de entrega y pagos conocidos.
Las pruebas por HTTP (`test_consultas_por_fila`, `test_dinero`, `test_pedidos`...) siguen siendo el
oráculo de las pantallas; aquí se fija el contrato del selector.

Los datos dependen solo de «hoy» en hora de Chile (las entregas van de hoy − 3 a hoy + 5 días), no del
día del calendario.
"""
import os
import tempfile
from datetime import date, timedelta

from django.test import TestCase
from django.utils import timezone

from pedidos.models import Pedido

from . import ayudas
from .factorias import crear_cliente, crear_evento, crear_pago, crear_pedido, crear_producto, crear_superusuario, momento_chile

ESTADOS = ['PENDIENTE', 'EN_PROCESO', 'TERMINADO']


class DatosDeLectura(TestCase):
    """9 pedidos: estados en ciclo, entrega de hoy − 3 a hoy + 5, y pagos de 3.000 × i salvo en los i múltiplos de 3."""

    def setUp(self):
        self.hoy = timezone.localdate()
        self.ana = crear_cliente(nombre='Ana de prueba', telefono='+56 9 1111 1111')
        self.beto = crear_cliente(nombre='Beto de prueba', telefono='+56 9 2222 2222')
        producto = crear_producto(valor_neto=10_000)
        self.pedidos = []
        for i in range(9):
            pedido = crear_pedido(
                cliente=self.ana if i % 2 else self.beto, valor_venta=10_000 * (i + 1),
                estado=ESTADOS[i % 3], fecha_entrega=self.hoy + timedelta(days=i - 3),
                items=[{'producto': producto, 'cantidad': '1.5', 'precio_unitario': 10_000}])
            if i % 3:
                crear_pago(pedido, monto=3_000 * i)
            self.pedidos.append(pedido)

    def pks(self, indices):
        return [self.pedidos[i].pk for i in indices]


class SelectoresDePedidosTests(DatosDeLectura):
    def setUp(self):
        super().setUp()
        from pedidos.selectors import pedidos
        self.selector = pedidos

    def test_con_saldos_anota_lo_pagado_y_el_saldo_en_la_misma_consulta(self):
        with self.assertNumQueries(1):
            filas = {p.pk: (p.pagado_db, p.saldo_db) for p in self.selector.con_saldos(Pedido.objects.all())}

        self.assertEqual(filas[self.pedidos[0].pk], (0, 10_000))      # sin pagos: el SUM nulo queda en 0
        self.assertEqual(filas[self.pedidos[2].pk], (6_000, 24_000))
        self.assertEqual(filas[self.pedidos[8].pk], (24_000, 66_000))

    def test_con_saldos_no_multiplica_el_pago_por_los_items(self):
        # La trampa de las dos sumas: los pedidos tienen ítems y la anotación solo une los pagos.
        pedido = next(p for p in self.selector.con_saldos(Pedido.objects.filter(pk=self.pedidos[4].pk)))
        self.assertEqual(pedido.pagado_db, 12_000)

    def test_pedido_con_pagos_trae_la_cantidad_y_el_total_en_la_misma_consulta(self):
        crear_pago(self.pedidos[2], monto=1_000)

        with self.assertNumQueries(1):
            pedido = self.selector.pedido_con_pagos().get(pk=self.pedidos[2].pk)

        self.assertEqual((pedido.cantidad_pagos, pedido.total_pagos), (2, 7_000))

    def test_conteos_por_estado(self):
        with self.assertNumQueries(1):
            conteos = self.selector.conteos_por_estado()

        self.assertEqual(conteos, {'total': 9, 'pendientes': 3, 'en_proceso': 3, 'completados': 3})

    def test_conteos_por_estado_sin_pedidos_son_cero(self):
        Pedido.objects.all().delete()

        self.assertEqual(self.selector.conteos_por_estado(),
                         {'total': 0, 'pendientes': 0, 'en_proceso': 0, 'completados': 0})

    def test_la_lista_sin_filtros_va_del_mas_nuevo_al_mas_antiguo_con_el_cliente_cargado(self):
        with self.assertNumQueries(1):
            lista = list(self.selector.pedidos_de_la_lista(None, None, '-fecha_solicitud'))
            nombres = [p.cliente.nombre for p in lista]  # `select_related`: sin consultas por fila

        self.assertEqual(len(lista), 9)
        self.assertEqual(nombres.count('Ana de prueba'), 4)

    def test_filtra_por_estado_y_ordena_por_lo_pedido(self):
        lista = self.selector.pedidos_de_la_lista('PENDIENTE', None, 'id')

        self.assertEqual([p.pk for p in lista], self.pks([0, 3, 6]))

    def test_un_orden_que_no_esta_permitido_vuelve_al_de_siempre(self):
        lista = self.selector.pedidos_de_la_lista(None, None, 'valor_venta; DROP TABLE')

        self.assertEqual(tuple(lista.query.order_by), ('-fecha_solicitud',))

    def test_busca_por_nombre_o_telefono_del_cliente(self):
        por_nombre = self.selector.pedidos_de_la_lista(None, 'Ana', 'id')
        por_telefono = self.selector.pedidos_de_la_lista(None, '2222', 'id')

        self.assertEqual([p.pk for p in por_nombre], self.pks([1, 3, 5, 7]))
        self.assertEqual([p.pk for p in por_telefono], self.pks([0, 2, 4, 6, 8]))

    def test_no_escribe(self):
        with self.assertNumQueries(1):
            self.selector.conteos_por_estado()


class SelectoresDelPanelTests(DatosDeLectura):
    def setUp(self):
        super().setUp()
        from pedidos.selectors import panel
        self.selector = panel

    def test_indicadores_del_panel_en_una_sola_consulta(self):
        with self.assertNumQueries(1):
            indicadores = self.selector.indicadores_del_panel(self.hoy)

        self.assertEqual(indicadores, {'criticos': 2, 'urgentes': 4, 'mes_actual': 9, 'mes_pendientes': 3,
                                       'mes_en_proceso': 3, 'mes_completados': 3})

    def test_sin_pedidos_todo_es_cero(self):
        Pedido.objects.all().delete()

        self.assertEqual(set(self.selector.indicadores_del_panel(self.hoy).values()), {0})

    def test_los_clientes_con_mas_pedidos_vienen_en_orden_y_con_su_cuenta(self):
        with self.assertNumQueries(1):
            clientes = [(c.nombre, c.num_pedidos) for c in self.selector.clientes_con_mas_pedidos()]

        self.assertEqual(clientes, [('Beto de prueba', 5), ('Ana de prueba', 4)])

    def test_solo_los_cinco_primeros(self):
        for _ in range(5):
            crear_pedido(cliente=crear_cliente())

        self.assertEqual(len(list(self.selector.clientes_con_mas_pedidos())), 5)

    def test_devuelve_la_consulta_sin_evaluar(self):
        with self.assertNumQueries(0):
            self.selector.clientes_con_mas_pedidos()


class SelectoresDeEstadisticasTests(DatosDeLectura):
    def setUp(self):
        super().setUp()
        from pedidos.selectors import estadisticas
        self.selector = estadisticas

    def test_los_kpis_de_pedidos_en_tres_consultas(self):
        with self.assertNumQueries(3):
            kpis = self.selector.kpis_de_pedidos(self.hoy)

        self.assertEqual(kpis['total_mes_actual'], 9)
        self.assertEqual(kpis['crecimiento_pct'], 100)              # sin mes anterior y con pedidos: 100
        self.assertAlmostEqual(kpis['eficiencia_pct'], 100 / 3)     # 3 de 9 terminados

    def test_el_crecimiento_compara_con_el_mes_anterior(self):
        anterior = (self.hoy.replace(day=1) - timedelta(days=1)).replace(day=15)
        Pedido.objects.filter(pk__in=self.pks([0, 1, 2])).update(
            fecha_solicitud=momento_chile(anterior.year, anterior.month, anterior.day))

        kpis = self.selector.kpis_de_pedidos(self.hoy)

        self.assertEqual((kpis['total_mes_actual'], kpis['crecimiento_pct']), (6, 100.0))  # (6 − 3) / 3

    def test_sin_pedidos_los_kpis_son_cero(self):
        Pedido.objects.all().delete()

        kpis = self.selector.kpis_de_pedidos(self.hoy)

        self.assertEqual((kpis['total_mes_actual'], kpis['crecimiento_pct'], kpis['eficiencia_pct']), (0, 0, 0))

    def test_pedidos_por_mes_son_doce_cifras_en_una_consulta(self):
        with self.assertNumQueries(1):
            meses = self.selector.pedidos_por_mes(self.hoy.year)

        esperado = [0] * 12
        esperado[self.hoy.month - 1] = 9
        self.assertEqual(meses, esperado)

    def test_los_kpis_de_deuda_en_una_consulta(self):
        with self.assertNumQueries(1):
            kpis = self.selector.kpis_de_deuda()

        self.assertEqual(kpis, {'deuda_critica_total': 135_000, 'deuda_critica_cantidad': 3,
                                'riesgo_total_monto': 0, 'riesgo_cantidad': 0, 'proyeccion_total': 369_000})

    def test_los_kpis_de_deuda_sin_pedidos_son_cero(self):
        Pedido.objects.all().delete()

        self.assertEqual(set(self.selector.kpis_de_deuda().values()), {0})

    def test_las_barras_de_progreso_en_una_consulta(self):
        with self.assertNumQueries(1):
            barras = self.selector.barras_de_progreso()

        self.assertEqual(barras, {'total': 9, 'pagados': 0, 'sin_abono': 3})

    def test_las_barras_excluyen_los_entregados(self):
        Pedido.objects.filter(pk=self.pedidos[0].pk).update(estado='ENTREGADO')

        self.assertEqual(self.selector.barras_de_progreso()['total'], 8)

    def test_los_deudores_son_los_terminados_con_saldo_por_fecha_de_entrega(self):
        with self.assertNumQueries(1):
            deudores = [(p.pk, p.saldo_db, p.cliente.nombre) for p in self.selector.deudores()]

        self.assertEqual([d[0] for d in deudores], self.pks([2, 5, 8]))
        self.assertEqual([d[1] for d in deudores], [24_000, 45_000, 66_000])

    def test_los_deudores_se_devuelven_sin_evaluar(self):
        with self.assertNumQueries(0):
            self.selector.deudores()

    def test_los_ingresos_del_mes_suman_los_pagos_del_mes(self):
        with self.assertNumQueries(1):
            self.assertEqual(self.selector.ingresos_del_mes(self.hoy), 81_000)

    def test_los_ingresos_de_un_mes_sin_pagos_son_cero(self):
        self.assertEqual(self.selector.ingresos_del_mes(date(2020, 1, 15)), 0)


class SelectorDelTrabajoSemanalTests(DatosDeLectura):
    def setUp(self):
        super().setUp()
        from pedidos.selectors import trabajo_semanal
        self.selector = trabajo_semanal

    def test_el_tablero_se_arma_en_una_consulta(self):    # 15-05: antes eran querysets sin evaluar
        with self.assertNumQueries(1):
            self.selector.tablero_semanal(self.hoy)

    def test_clasifica_los_pedidos_activos_por_fecha_de_entrega(self):
        tablero = self.selector.tablero_semanal(self.hoy)

        self.assertEqual([p.pk for p in tablero.criticos], self.pks([0, 1]))
        self.assertEqual([p.pk for p in tablero.urgentes], self.pks([3, 4, 6, 7]))
        self.assertEqual(list(tablero.normales), [])
        self.assertEqual(len(tablero.activos), 6)    # los terminados no cuentan

    def test_recorrer_los_grupos_no_consulta_y_el_cliente_viene_cargado(self):
        tablero = self.selector.tablero_semanal(self.hoy)

        with self.assertNumQueries(0):
            for grupo in (tablero.criticos, tablero.urgentes, tablero.activos):
                [p.cliente.nombre for p in grupo]

    def test_los_pedidos_a_mas_de_siete_dias_son_normales(self):
        lejano = crear_pedido(cliente=self.ana, fecha_entrega=self.hoy + timedelta(days=30))

        tablero = self.selector.tablero_semanal(self.hoy)

        self.assertEqual([p.pk for p in tablero.normales], [lejano.pk])

    def test_el_dia_peak_es_el_de_mas_urgentes_y_en_empate_el_mas_cercano(self):
        tablero = self.selector.tablero_semanal(self.hoy)

        with self.assertNumQueries(0):
            self.assertEqual(self.selector.dia_peak(tablero.urgentes), (self.hoy, 1))

    def test_el_dia_peak_con_dos_urgentes_el_mismo_dia(self):
        crear_pedido(cliente=self.ana, fecha_entrega=self.hoy + timedelta(days=2))
        crear_pedido(cliente=self.ana, fecha_entrega=self.hoy + timedelta(days=2))

        tablero = self.selector.tablero_semanal(self.hoy)

        # El pedido de hoy + 2 de los datos está TERMINADO: no es urgente, así que el día suma solo los dos nuevos.
        self.assertEqual(self.selector.dia_peak(tablero.urgentes), (self.hoy + timedelta(days=2), 2))

    def test_sin_urgentes_no_hay_dia_peak(self):
        Pedido.objects.all().delete()

        tablero = self.selector.tablero_semanal(self.hoy)

        self.assertEqual(self.selector.dia_peak(tablero.urgentes), (None, 0))


class SelectorDeLaListaDeRespaldosTests(TestCase):
    """`filas_de_respaldos` (D3 de la 07-02): lee nombres, tamaños y los eventos; no abre ni escribe nada."""

    def setUp(self):
        from pedidos.selectors import respaldos
        self.selector = respaldos
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.carpeta = carpeta.name
        for nombre in ['respaldo_15-12-2026_08-00-00.sql', 'respaldo_14-12-2026_08-00-00.sql',
                       'respaldo_01-12-2026_08-00-00.sql', 'respaldo_01-10-2026_08-00-00.sql',
                       'emergencia_10-12-2026_09-00-00.sql', 'medicion_01-12-2026_10-00-00.sql',
                       'notas.sql', '.gitkeep', 'datos.txt']:
            with open(os.path.join(self.carpeta, nombre), 'wb') as archivo:
                archivo.write(b'x' * (len(nombre) * 100))
        superusuario = crear_superusuario()
        crear_evento(momento=momento_chile(2026, 12, 14), tipo='respaldo_generado', usuario=None,
                     entidad='respaldo', entidad_id=None,
                     resumen='Respaldo generado: respaldo_14-12-2026_08-00-00.sql')
        crear_evento(momento=momento_chile(2026, 12, 15), tipo='respaldo_generado', usuario=superusuario,
                     entidad='respaldo', entidad_id=None,
                     resumen='Respaldo generado: respaldo_15-12-2026_08-00-00.sql')

    def filas(self):
        with ayudas.congelar_hora(momento_chile(2026, 12, 15)):
            return self.selector.filas_de_respaldos(self.carpeta, date(2026, 12, 15))

    def test_las_filas_van_por_grupo_y_del_mas_reciente_al_mas_antiguo(self):
        self.assertEqual([f['nombre'] for f in self.filas()], [
            'respaldo_15-12-2026_08-00-00.sql', 'respaldo_14-12-2026_08-00-00.sql',
            'respaldo_01-12-2026_08-00-00.sql', 'respaldo_01-10-2026_08-00-00.sql',
            'emergencia_10-12-2026_09-00-00.sql', 'medicion_01-12-2026_10-00-00.sql', 'notas.sql'])
        self.assertEqual([f['grupo'] for f in self.filas()], [0, 0, 0, 0, 1, 2, 2])

    def test_el_origen_sale_del_evento_y_la_rotacion_de_los_cajones(self):
        filas = {f['nombre']: f for f in self.filas()}

        self.assertEqual(filas['respaldo_15-12-2026_08-00-00.sql']['origen'], 'Manual')
        self.assertEqual(filas['respaldo_14-12-2026_08-00-00.sql']['origen'], 'Mantención diaria')
        self.assertEqual(filas['respaldo_01-12-2026_08-00-00.sql']['origen'], 'Sin registro de origen')
        self.assertEqual(filas['respaldo_15-12-2026_08-00-00.sql']['rotacion'],
                         'Cajón 1 · Protegido por el corte del 15-12-2026')
        self.assertEqual(filas['respaldo_14-12-2026_08-00-00.sql']['rotacion'], 'Cajón 1')
        self.assertEqual(filas['respaldo_01-12-2026_08-00-00.sql']['rotacion'],
                         'Cajón 1 · Protegido por el corte del 01-12-2026 y 3 cortes más')

    def test_la_emergencia_y_los_que_no_son_de_respaldo_quedan_fuera_de_la_rotacion(self):
        filas = {f['nombre']: f for f in self.filas()}

        emergencia = filas['emergencia_10-12-2026_09-00-00.sql']
        self.assertEqual((emergencia['origen'], emergencia['rotacion'], emergencia['emergencia'],
                          emergencia['descargable'], emergencia['tono']),
                         ('Previo a una restauración', 'Fuera de los cajones: se conserva solo el último',
                          True, True, 'fuera'))
        ajeno = filas['medicion_01-12-2026_10-00-00.sql']
        self.assertEqual((ajeno['origen'], ajeno['rotacion'], ajeno['descargable'], ajeno['fecha_texto']),
                         ('—', 'Fuera de la rotación', False, '—'))

    def test_la_fecha_sale_del_nombre_y_el_tamano_en_mib(self):
        fila = self.filas()[0]

        self.assertEqual((fila['fecha_texto'], fila['tamano_texto'], fila['tono']),
                         ('15-12-2026 08:00', '0,0 MiB', 'conserva'))

    def test_no_lista_lo_que_no_es_un_volcado(self):
        nombres = [f['nombre'] for f in self.filas()]

        self.assertNotIn('.gitkeep', nombres)
        self.assertNotIn('datos.txt', nombres)

    def test_los_eventos_se_leen_en_una_sola_consulta(self):
        with self.assertNumQueries(1):
            self.filas()
