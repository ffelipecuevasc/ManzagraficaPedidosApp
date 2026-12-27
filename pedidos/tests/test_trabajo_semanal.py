"""Trabajo Semanal (15-05, etapa A): zonas, plazo en palabras, carga de ocho días y tramos de presión.

Datos inventados y «hoy» fijo (15 de octubre de 2026), para que las fechas no dependan del calendario.
"""
import re
from datetime import date, timedelta
from datetime import timezone as tz

from django.test import SimpleTestCase, TestCase

from pedidos.selectors import trabajo_semanal as selector

from . import ayudas
from .factorias import crear_pedido, crear_usuario, momento_chile

HOY = date(2026, 10, 15)
# 22:00 de Chile: en UTC ya es el 16.
NOCHE = momento_chile(2026, 10, 15, hora=22).astimezone(tz.utc)
RUTA = '/pedidos/trabajo-semanal/'


def en(dias):
    return HOY + timedelta(days=dias)


class _Tablero(TestCase):
    def setUp(self):
        self.client.force_login(crear_usuario())

    def pedido(self, dias, estado='PENDIENTE'):
        return crear_pedido(estado=estado, fecha_entrega=None if dias is None else en(dias))

    def abrir(self, momento=ayudas.MEDIODIA):
        with ayudas.congelar_hora(momento):
            respuesta = self.client.get(RUTA)
        self.assertEqual(respuesta.status_code, 200)
        return respuesta


class PlazoEnPalabrasTests(SimpleTestCase):
    CASOS = (
        (-9, '9 días de atraso'), (-2, '2 días de atraso'), (-1, '1 día de atraso'),
        (0, 'Hoy'), (1, 'Mañana'), (2, 'En 2 días'), (3, 'En 3 días'), (30, 'En 30 días'),
    )

    def test_cada_caso(self):
        for dias, texto in self.CASOS:
            with self.subTest(dias=dias):
                self.assertEqual(selector.plazo_en_palabras(en(dias), HOY), texto)


class PlazoEnLaPantallaTests(_Tablero):
    def plazos(self, momento):
        contexto = self.abrir(momento).context
        return {p.pk: p.plazo for zona in ('criticos', 'urgentes', 'normales') for p in contexto[zona]}

    def test_a_las_22_de_chile_se_cuenta_desde_el_dia_de_chile(self):
        esperado = {
            self.pedido(-1).pk: '1 día de atraso',
            self.pedido(0).pk: 'Hoy',
            self.pedido(1).pk: 'Mañana',
            self.pedido(8).pk: 'En 8 días',
        }
        for momento in (ayudas.MEDIODIA, NOCHE):
            with self.subTest(momento=momento):
                self.assertEqual(self.plazos(momento), esperado)


class ZonasTests(_Tablero):
    def pks(self, pedidos):
        return [p.pk for p in pedidos]

    def test_cada_zona_va_por_fecha_de_entrega_y_en_empate_por_id(self):
        # Se crean desordenados: el orden no puede salir del orden de inserción.
        atrasado_ayer = self.pedido(-1)
        atrasado_viejo_a = self.pedido(-5)
        atrasado_viejo_b = self.pedido(-5)
        en_tres_a = self.pedido(3)
        hoy = self.pedido(0)
        en_tres_b = self.pedido(3, estado='EN_PROCESO')
        futuro_lejano = self.pedido(30)
        futuro_a = self.pedido(8)
        futuro_b = self.pedido(8)

        contexto = self.abrir().context

        self.assertEqual(self.pks(contexto['criticos']),
                         self.pks([atrasado_viejo_a, atrasado_viejo_b, atrasado_ayer]))
        self.assertEqual(self.pks(contexto['urgentes']), self.pks([hoy, en_tres_a, en_tres_b]))
        self.assertEqual(self.pks(contexto['normales']), self.pks([futuro_a, futuro_b, futuro_lejano]))

    def test_sin_fecha_no_va_a_ninguna_zona_pero_cuenta_en_el_total(self):
        atrasado = self.pedido(-1)
        sin_fecha = self.pedido(None)
        self.pedido(-1, estado='TERMINADO')

        contexto = self.abrir().context

        zonas = [p.pk for zona in ('criticos', 'urgentes', 'normales') for p in contexto[zona]]
        self.assertEqual(zonas, [atrasado.pk])
        self.assertNotIn(sin_fecha.pk, zonas)
        self.assertEqual(contexto['nivel_presion'], 50)    # 1 de 2 activos


class TramosDePresionTests(_Tablero):
    def test_los_cuatro_tramos_suman_los_activos(self):
        for dias in (-3, -1, 0, 2, 7, 8, None, None, None):
            self.pedido(dias)
        self.pedido(None, estado='TERMINADO')

        tramos = self.abrir().context['tramos_presion']

        self.assertEqual(tramos, {'atrasados': 2, 'esta_semana': 3, 'futuros': 1, 'sin_fecha': 3})

    def test_sin_pedidos_los_tramos_son_cero(self):
        contexto = self.abrir().context

        self.assertEqual(contexto['tramos_presion'],
                         {'atrasados': 0, 'esta_semana': 0, 'futuros': 0, 'sin_fecha': 0})
        self.assertEqual(contexto['nivel_presion'], 0)


class CargaDeLaSemanaTests(_Tablero):
    def carga(self):
        return self.abrir().context['carga_semana']

    def test_son_ocho_dias_con_cero_en_los_vacios_y_suman_los_urgentes(self):
        for dias in (-1, 0, 2, 2, 2, 7, 7, 8, None):
            self.pedido(dias)
        self.pedido(3, estado='TERMINADO')

        contexto = self.abrir().context
        carga = contexto['carga_semana']

        self.assertEqual([d.fecha for d in carga], [en(n) for n in range(8)])
        self.assertEqual([d.cantidad for d in carga], [1, 0, 3, 0, 0, 0, 0, 2])
        self.assertEqual(sum(d.cantidad for d in carga), len(contexto['urgentes']))
        self.assertEqual([d.es_el_mas_exigente for d in carga], [n == 2 for n in range(8)])
        self.assertEqual((contexto['dia_peak_date'], contexto['dia_peak_cantidad']), (en(2), 3))

    def test_en_empate_gana_la_fecha_mas_proxima(self):
        for dias in (5, 5, 1, 1, 3):
            self.pedido(dias)

        contexto = self.abrir().context

        self.assertEqual([d.fecha for d in contexto['carga_semana'] if d.es_el_mas_exigente], [en(1)])
        self.assertEqual((contexto['dia_peak_date'], contexto['dia_peak_cantidad']), (en(1), 2))

    def test_sin_entregas_son_ocho_ceros_y_ningun_dia_marcado(self):
        for dias in (-1, 8, None):
            self.pedido(dias)

        carga = self.carga()

        self.assertEqual([d.cantidad for d in carga], [0] * 8)
        self.assertFalse(any(d.es_el_mas_exigente for d in carga))


class TotalesEnLaPantallaTests(_Tablero):
    """Las zonas son listas: `lista.count` dejaría el total en blanco sin dar error."""

    ROTULOS = ('Total Atrasados', 'Total Semanal', 'Total Futuros')

    def totales(self):
        html = self.abrir().content.decode('utf-8')
        encontrados = []
        for rotulo in self.ROTULOS:
            cifra = re.search(rf'{rotulo}</p>\s*<div[^>]*>\s*(\d*)\s*</div>', html)
            self.assertIsNotNone(cifra, f'no está el total «{rotulo}»')
            encontrados.append(cifra.group(1))
        return encontrados

    def test_los_tres_totales_muestran_su_cifra(self):
        for dias in (-1, -2, 0, 1, 2, 9):
            self.pedido(dias)

        self.assertEqual(self.totales(), ['2', '3', '1'])

    def test_sin_pedidos_los_tres_totales_dicen_cero(self):
        self.assertEqual(self.totales(), ['0', '0', '0'])


class ConsultasTests(_Tablero):
    """Antes de la 15-05 la pantalla hacía 8. Ahora: sesión, usuario y una sola carga de pedidos activos."""

    CONSULTAS = 3

    def test_no_crecen_con_los_pedidos(self):
        with ayudas.congelar_hora():
            with self.assertNumQueries(self.CONSULTAS):
                self.client.get(RUTA)

        for dias in (-4, -1, 0, 0, 3, 7, 9, 20, None):
            self.pedido(dias)

        with ayudas.congelar_hora():
            with self.assertNumQueries(self.CONSULTAS):
                self.client.get(RUTA)

    def test_el_selector_carga_una_vez_con_el_cliente_y_no_vuelve_a_consultar(self):
        for dias in (-1, 0, 9, None):
            self.pedido(dias)

        with self.assertNumQueries(1):
            tablero = selector.tablero_semanal(HOY)
            for grupo in (tablero.activos, tablero.criticos, tablero.urgentes, tablero.normales,
                          tablero.sin_fecha):
                [p.cliente.nombre for p in grupo]
            selector.carga_de_la_semana(tablero.urgentes, HOY)
            selector.tramos_de_presion(tablero)
