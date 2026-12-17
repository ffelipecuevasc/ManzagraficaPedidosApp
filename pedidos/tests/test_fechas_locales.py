"""Fechas locales y registro diario de métricas (iteración 06-01, AUD-02-003, AUD-01-006, AUD-02-007).

`USE_TZ` está activo: `timezone.now()` entrega un instante UTC y `.date()` sobre él da el día de UTC,
que entre las 21:00 y las 24:00 de Chile (horario de verano; 20:00 en invierno) ya es el siguiente.
Estas pruebas fijan la hora en la noche de Chile (el parche devuelve el instante en UTC, igual que
el `timezone.now()` real) y afirman el día y el mes de Chile.

Fallaban antes del arreglo: todas, salvo `FechaEmisionPorDefectoTests` (D6: confirma que el
`DateField` con `default=timezone.now` ya guarda el día de Chile) y el ensayo de la limpieza, que
dependía de la orden nueva.
"""
from datetime import date, timezone as tz
from unittest import mock
from io import StringIO

from django.core.management import call_command
from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext

from pedidos.models import Cotizacion, HistorialBD
from pedidos.utils import registrar_metricas_diarias

from . import ayudas
from .factorias import (
    crear_cotizacion, crear_pago, crear_pedido, crear_superusuario, crear_usuario, momento_chile,
)


def utc(anio, mes, dia, hora=12, minuto=0):
    """Instante de Chile expresado en UTC, como lo entrega `timezone.now()`."""
    return momento_chile(anio, mes, dia, hora=hora, minuto=minuto).astimezone(tz.utc)


NOCHE_15 = utc(2026, 10, 15, hora=22)          # UTC: 16 de octubre, 01:00
NOCHE_31_OCT = utc(2026, 10, 31, hora=22)      # UTC: 1 de noviembre, 01:00
NOCHE_31_DIC = utc(2026, 12, 31, hora=22)      # UTC: 1 de enero de 2027, 01:00


class ConSesion(TestCase):
    def setUp(self):
        self.usuario = crear_usuario()
        self.client.force_login(self.usuario)


# ---------------------------------------------------------------------------
# Chequeo diario de métricas (AUD-01-006): una fila por día de Chile, sin `__date`.
# ---------------------------------------------------------------------------
class ChequeoDiarioTests(TestCase):
    def registrar_a_las(self, momento):
        with ayudas.congelar_hora(momento):
            return registrar_metricas_diarias()

    def test_manana_y_noche_del_mismo_dia_dejan_una_fila(self):
        self.assertTrue(self.registrar_a_las(utc(2026, 10, 15, hora=10)))
        self.assertFalse(self.registrar_a_las(NOCHE_15))
        self.assertEqual(HistorialBD.objects.count(), 1)

    def test_antes_y_despues_de_medianoche_de_chile_dejan_dos_filas(self):
        self.registrar_a_las(utc(2026, 10, 15, hora=23, minuto=59))
        self.registrar_a_las(utc(2026, 10, 16, hora=0, minuto=1))
        self.assertEqual(HistorialBD.objects.count(), 2)

    def test_el_chequeo_no_usa_conversion_de_zona_en_la_base(self):
        with CaptureQueriesContext(connection) as consultas:
            self.registrar_a_las(NOCHE_15)
        sql = ' '.join(c['sql'] for c in consultas.captured_queries).upper()
        self.assertNotIn('CONVERT_TZ', sql)


# ---------------------------------------------------------------------------
# Bordes de día y mes por vista (AUD-02-003, F1 a F10)
# ---------------------------------------------------------------------------
class BordesPorVistaTests(ConSesion):
    def test_panel_cuenta_los_pedidos_del_mes_de_chile(self):  # F2
        crear_pedido(fecha_solicitud=utc(2026, 10, 31, hora=20))  # UTC: 31 oct, 23:00
        with ayudas.congelar_hora(NOCHE_31_OCT):
            respuesta = self.client.get('/')
        self.assertEqual(respuesta.context['pedidos_mes_count'], 1)

    def test_trabajo_semanal_usa_el_dia_de_chile(self):  # F5
        pedido = crear_pedido(estado='PENDIENTE', fecha_entrega=date(2026, 10, 15))
        with ayudas.congelar_hora(NOCHE_15):
            respuesta = self.client.get('/pedidos/trabajo-semanal/')
        self.assertEqual(respuesta.context['hoy'], date(2026, 10, 15))
        self.assertNotIn(pedido, list(respuesta.context['criticos']))
        self.assertIn(pedido, list(respuesta.context['urgentes']))

    def test_estadisticas_de_pedidos_usan_el_mes_de_chile(self):  # F3
        crear_pedido(fecha_solicitud=utc(2026, 10, 31, hora=20))
        with ayudas.congelar_hora(NOCHE_31_OCT):
            respuesta = self.client.get('/pedidos/estadisticas/')
        self.assertEqual(respuesta.context['total_mes_actual'], 1)

    def test_grafico_anual_usa_el_anio_de_chile(self):  # F4
        crear_pedido(fecha_solicitud=utc(2026, 12, 31, hora=20))
        with ayudas.congelar_hora(NOCHE_31_DIC):
            # La sesión se crea con el reloj fijado: si no, ya estaría vencida a esa hora.
            self.client.force_login(self.usuario)
            respuesta = self.client.get('/pedidos/estadisticas/')
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.context['year_actual'], '2026')
        diciembre = respuesta.context['lista_puntos'][11]
        self.assertEqual((diciembre['label'], diciembre['valor']), ('Dic', 1))

    def test_grafico_anual_cuenta_en_el_mes_de_chile(self):  # D3
        # 31 de julio a las 22:00 de Chile (UTC−4) es el 1 de agosto a las 02:00 UTC.
        crear_pedido(fecha_solicitud=utc(2026, 7, 31, hora=22))
        with ayudas.congelar_hora(utc(2026, 10, 15)):
            respuesta = self.client.get('/pedidos/estadisticas/')
        puntos = respuesta.context['lista_puntos']
        self.assertEqual((puntos[6]['valor'], puntos[7]['valor']), (1, 0))

    def test_grafico_anual_no_convierte_zona_en_la_base(self):  # D3, AUD-02-007
        with ayudas.congelar_hora(utc(2026, 10, 15)):
            with CaptureQueriesContext(connection) as consultas:
                self.client.get('/pedidos/estadisticas/')
        sql = ' '.join(c['sql'] for c in consultas.captured_queries).upper()
        self.assertNotIn('CONVERT_TZ', sql)

    def test_crear_cotizacion_propone_el_dia_de_chile(self):  # F6 y F7
        with ayudas.congelar_hora(NOCHE_15):
            respuesta = self.client.get('/cotizaciones/nueva/')
        self.assertEqual(respuesta.context['form'].initial['fecha_emision'], date(2026, 10, 15))
        self.assertEqual(respuesta.context['fecha_hoy'], '2026-10-15')

    def test_editar_cotizacion_usa_el_dia_de_chile(self):  # F7
        cotizacion = crear_cotizacion(fecha_emision=date(2026, 10, 1))
        with ayudas.congelar_hora(NOCHE_15):
            respuesta = self.client.get(f'/cotizaciones/editar/{cotizacion.pk}/')
        self.assertEqual(respuesta.context['fecha_hoy'], '2026-10-15')

    def test_convertir_sugiere_siete_dias_desde_el_dia_de_chile(self):  # F8
        cotizacion = crear_cotizacion(fecha_emision=date(2026, 10, 1))
        with ayudas.congelar_hora(NOCHE_15):
            respuesta = self.client.get(f'/cotizaciones/convertir/{cotizacion.pk}/')
        self.assertEqual(respuesta.context['fecha_sugerida'], date(2026, 10, 22))

    def test_estadisticas_de_pagos_usan_el_dia_de_chile(self):  # F9
        crear_pago(crear_pedido(valor_venta=50_000), monto=10_000, fecha=utc(2026, 10, 15))
        with ayudas.congelar_hora(NOCHE_31_OCT):
            respuesta = self.client.get('/pagos/estadisticas/')
        self.assertEqual(respuesta.context['hoy'], date(2026, 10, 31))


class VencimientoDeCotizacionTests(TestCase):  # F10
    def test_vence_al_terminar_el_dia_de_chile(self):
        # Emitida el 30 de septiembre con 15 días: vence el 15 de octubre (vigente todo ese día).
        cotizacion = crear_cotizacion(
            fecha_emision=date(2026, 9, 30), validez=15, estado='ENVIADA',
        )
        with ayudas.congelar_hora(NOCHE_15):
            self.assertFalse(cotizacion.esta_vencida)
        with ayudas.congelar_hora(utc(2026, 10, 16, hora=0, minuto=1)):
            self.assertTrue(cotizacion.esta_vencida)


class FechaEmisionPorDefectoTests(TestCase):  # D6, models/cotizaciones.py::Cotizacion.fecha_emision
    def test_el_campo_guarda_el_dia_de_chile(self):
        campo = Cotizacion._meta.get_field('fecha_emision')
        self.assertEqual(campo.get_prep_value(NOCHE_15), date(2026, 10, 15))

    def test_una_cotizacion_creada_de_noche_queda_con_el_dia_de_chile(self):
        cotizacion = crear_cotizacion(fecha_emision=NOCHE_15)
        cotizacion.refresh_from_db()
        self.assertEqual(cotizacion.fecha_emision, date(2026, 10, 15))


# ---------------------------------------------------------------------------
# Vistas de lectura sin escrituras (regla 5). Queda fuera el panel (`/`), única excepción: la
# primera visita del día ejecuta la mantención diaria (RDA-009 y RDA-026). `estadisticas_bd` dejó
# de escribir en la 06-02: su prueba (superusuario) está en `test_mantencion.py`.
# ---------------------------------------------------------------------------
class LecturaSinEscriturasTests(ConSesion):
    RUTAS = ['/pedidos/trabajo-semanal/', '/pedidos/estadisticas/', '/pagos/estadisticas/']

    def test_las_vistas_de_lectura_no_escriben(self):
        crear_pedido()
        for ruta in self.RUTAS:
            with self.subTest(ruta=ruta):
                with CaptureQueriesContext(connection) as consultas:
                    respuesta = self.client.get(ruta)
                self.assertEqual(respuesta.status_code, 200)
                escrituras = [
                    c['sql'] for c in consultas.captured_queries
                    if c['sql'].lstrip().upper().startswith(('INSERT', 'UPDATE', 'DELETE'))
                ]
                self.assertEqual(escrituras, [])

    def test_estadisticas_de_la_base_no_escriben(self):
        # 06-02: `estadisticas_bd` (solo superusuario) dejó de registrar las métricas con GET. Antes
        # insertaba una fila de `HistorialBD` en la primera visita del día.
        self.client.force_login(crear_superusuario())
        with ayudas.congelar_hora(utc(2026, 10, 15)):
            with CaptureQueriesContext(connection) as consultas:
                respuesta = self.client.get('/base_datos/estadisticas_bd/')
        self.assertEqual(respuesta.status_code, 200)
        escrituras = [
            c['sql'] for c in consultas.captured_queries
            if c['sql'].lstrip().upper().startswith(('INSERT', 'UPDATE', 'DELETE'))
        ]
        self.assertEqual(escrituras, [])
        self.assertEqual(HistorialBD.objects.count(), 0)

    def test_el_panel_registra_una_sola_fila_por_dia_de_chile(self):
        # De mañana y de noche (22:00, ya día siguiente en UTC): una sola fila (AUD-01-006).
        with ayudas.congelar_hora(utc(2026, 10, 15, hora=10)):
            self.client.get('/')
        with ayudas.congelar_hora(NOCHE_15):
            self.client.get('/')
            self.client.get('/')
        self.assertEqual(HistorialBD.objects.count(), 1)

    def test_la_segunda_visita_del_dia_no_escribe(self):
        with ayudas.congelar_hora(utc(2026, 10, 15, hora=10)):
            self.client.get('/')
            with CaptureQueriesContext(connection) as consultas:
                self.client.get('/')
        escrituras = [
            c['sql'] for c in consultas.captured_queries
            if c['sql'].lstrip().upper().startswith(('INSERT', 'UPDATE', 'DELETE'))
        ]
        self.assertEqual(escrituras, [])


# ---------------------------------------------------------------------------
# Orden `mantencion_diaria` (D2 = A): herramienta manual. Desde la 06-02 ejecuta los tres pasos
# (métricas, purga y respaldo); sus pruebas completas están en `test_mantencion.py`.
# ---------------------------------------------------------------------------
class MantencionDiariaTests(TestCase):
    def ejecutar(self, momento):
        salida = StringIO()
        with ayudas.congelar_hora(momento):
            with self.assertLogs('pedidos', 'INFO') as registros:
                call_command('mantencion_diaria', stdout=salida)
        return salida.getvalue(), '\n'.join(registros.output)

    def test_registra_las_metricas_una_vez_por_dia(self):
        self.ejecutar(utc(2026, 10, 15, hora=4, minuto=15))  # 04:15 de Chile
        self.ejecutar(utc(2026, 10, 15, hora=4, minuto=30))
        self.assertEqual(HistorialBD.objects.count(), 1)

    def test_deja_inicio_y_fin_en_el_registro(self):
        _, registro = self.ejecutar(utc(2026, 10, 15, hora=4, minuto=15))
        self.assertIn('mantencion_diaria: inicio', registro)
        self.assertIn('mantencion_diaria: fin', registro)


# ---------------------------------------------------------------------------
# Limpieza de duplicados históricos (D4 = A: conserva la primera fila de cada día de Chile).
# ---------------------------------------------------------------------------
class LimpiezaHistorialTests(TestCase):
    def fila(self, momento):
        with ayudas.congelar_hora(momento):
            return HistorialBD.objects.create(tamano_mb=1)

    def preparar(self):
        # 15 de octubre de Chile: tres filas (la de las 22:00 es el 16 en UTC). 16: una fila.
        self.primera = self.fila(utc(2026, 10, 15, hora=9))
        self.fila(utc(2026, 10, 15, hora=13))
        self.fila(NOCHE_15)
        self.unica = self.fila(utc(2026, 10, 16, hora=9))

    def limpiar(self, *argumentos):
        salida = StringIO()
        with self.assertLogs('pedidos', 'INFO'):
            call_command('limpiar_historial_bd', *argumentos, stdout=salida)
        return salida.getvalue()

    def test_por_defecto_es_ensayo_y_no_borra(self):
        self.preparar()
        salida = self.limpiar()
        self.assertEqual(HistorialBD.objects.count(), 4)
        self.assertIn('ENSAYO', salida)
        self.assertIn('sobrantes: 2', salida)

    def test_modo_real_deja_la_primera_fila_de_cada_dia_de_chile(self):
        self.preparar()
        self.limpiar('--ejecutar')
        self.assertEqual(
            sorted(HistorialBD.objects.values_list('pk', flat=True)),
            sorted([self.primera.pk, self.unica.pk]),
        )

    def test_sin_duplicados_no_borra_nada(self):
        self.fila(utc(2026, 10, 15))
        self.fila(utc(2026, 10, 16))
        self.limpiar('--ejecutar')
        self.assertEqual(HistorialBD.objects.count(), 2)

    def test_si_falla_a_mitad_no_borra_nada(self):
        self.preparar()
        with mock.patch('pedidos.management.commands.limpiar_historial_bd.verificar_resultado',
                        side_effect=RuntimeError('falla provocada')):
            with self.assertRaises(RuntimeError):
                call_command('limpiar_historial_bd', '--ejecutar', stdout=StringIO())
        self.assertEqual(HistorialBD.objects.count(), 4)
