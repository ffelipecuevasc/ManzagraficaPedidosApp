"""Mantención diaria: orquestación en la primera visita del día (iteración 06-02, RDA-009 y RDA-026).

Fase 1 de la 06-02: pruebas 1 a 3 y 5 a 10 de la iteración (la 4 y la 4 bis, «ponerse al día» y
«tope del volcado» del paso de respaldo, son de la fase 2). Más la prueba de que los nombres de los
respaldos y la rotación toleran la marca del corte, y la del tope como parámetro de
`generar_respaldo_mysql` (sin ejecutar nada).

Ninguna prueba ejecuta `mysqldump`: `generar_respaldo_mysql` se reemplaza donde la busca la
mantención (`pedidos.mantencion`), como hace R6c (`docs/operacion/pruebas.md`), y `BASE_DIR`
apunta a una carpeta temporal. La hora se congela con `ayudas.congelar_hora`.

Todas fallaban antes de la implementación: el módulo `pedidos.mantencion` no existía.
"""
import contextlib
import os
import re
import subprocess
import tempfile
from datetime import date, timedelta, timezone as tz
from io import StringIO
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import connection
from django.test import TestCase, override_settings
from django.test.utils import CaptureQueriesContext
from django.utils import timezone

from pedidos import mantencion, utils
from pedidos.models import HistorialBD, RegistroEvento

from . import ayudas
from .factorias import crear_evento, crear_pedido, crear_superusuario, momento_chile

TEXTO_TECNICO = 'detalle-tecnico /ruta/secreta mysqldump: error 1045'


def utc(anio, mes, dia, hora=12, minuto=0):
    """Instante de Chile expresado en UTC, como lo entrega `timezone.now()`."""
    return momento_chile(anio, mes, dia, hora=hora, minuto=minuto).astimezone(tz.utc)


def nombre_de_respaldo(dia, prefijo='respaldo', hora='08-00-00'):
    """Nombre que da `generar_respaldo_mysql`: `<prefijo>_dd-mm-aaaa_HH-MM-SS.sql`."""
    return f'{prefijo}_{dia:%d-%m-%Y}_{hora}.sql'


def es_escritura(sql):
    return sql.lstrip().upper().startswith(('INSERT', 'UPDATE', 'DELETE'))


class MantencionBase(TestCase):
    """Carpeta de respaldos temporal y `generar_respaldo_mysql` reemplazado por uno que escribe
    un archivo con el nombre que le daría la hora congelada (sin ejecutar `mysqldump`)."""

    def setUp(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        ajuste = override_settings(BASE_DIR=carpeta.name)
        ajuste.enable()
        self.addCleanup(ajuste.disable)
        self.backups = os.path.join(carpeta.name, 'backups')
        os.makedirs(self.backups)

        parche = mock.patch.object(mantencion, 'generar_respaldo_mysql',
                                   side_effect=self.escribir_respaldo)
        self.generar = parche.start()
        self.addCleanup(parche.stop)

        self.superusuario = crear_superusuario()
        self.client.force_login(self.superusuario)

    def escribir_respaldo(self, prefijo='respaldo', tope_segundos=None):
        ahora = timezone.localtime()
        ruta = os.path.join(self.backups, f'{prefijo}_{ahora:%d-%m-%Y_%H-%M-%S}.sql')
        with open(ruta, 'wb') as archivo:
            archivo.write(ayudas.VOLCADO_VALIDO)
        return ruta

    def respaldo_previo(self, dia, **opciones):
        """Deja en `backups/` un respaldo fechado el `dia`, como los que dejó una visita o el botón."""
        ruta = os.path.join(self.backups, nombre_de_respaldo(dia, **opciones))
        with open(ruta, 'wb') as archivo:
            archivo.write(ayudas.VOLCADO_VALIDO)
        return ruta

    def nombres_en_backups(self):
        return sorted(os.listdir(self.backups))

    def visitar_panel(self, momento):
        with ayudas.congelar_hora(momento):
            return self.client.get('/')

    def huella(self):
        """Lo que la mantención deja: filas de métricas, eventos y archivos de respaldo."""
        return {
            'metricas': HistorialBD.objects.count(),
            'eventos': sorted(RegistroEvento.objects.values_list('tipo', flat=True)),
            'respaldos': len(self.nombres_en_backups()),
        }


# ---------------------------------------------------------------------------
# 1. Pasos independientes: un fallo no impide los otros ni rompe el panel
# ---------------------------------------------------------------------------
class PasosIndependientesTests(MantencionBase):
    MOMENTO = utc(2026, 10, 15)

    def setUp(self):
        super().setUp()
        # Un evento de hace 366 días: la purga lo elimina si corre.
        crear_evento(momento=self.MOMENTO - timedelta(days=366))

    def visitar_con_error(self, parche):
        """Visita el panel con el paso roto; devuelve la respuesta y el registro de errores."""
        with parche, self.assertLogs('pedidos.mantencion', 'ERROR') as registros:
            respuesta = self.visitar_panel(self.MOMENTO)
        return respuesta, registros

    def assertErrorRegistrado(self, registros, paso):
        errores = [r for r in registros.records if r.levelname == 'ERROR']
        self.assertEqual(len(errores), 1, [r.getMessage() for r in registros.records])
        self.assertIn(paso, errores[0].getMessage())
        self.assertIsNotNone(errores[0].exc_info, 'el registro debe llevar la traza')

    def assertSinTextoTecnico(self, respuesta):
        self.assertEqual(respuesta.status_code, 200)
        contenido = respuesta.content.decode()
        self.assertNotIn(TEXTO_TECNICO, contenido)
        self.assertNotIn('Traceback', contenido)

    def test_si_falla_la_purga_las_metricas_y_el_respaldo_se_ejecutan(self):
        parche = mock.patch.object(mantencion, 'purgar_eventos', side_effect=RuntimeError(TEXTO_TECNICO))
        respuesta, registros = self.visitar_con_error(parche)
        self.assertSinTextoTecnico(respuesta)
        self.assertErrorRegistrado(registros, 'purga')
        self.assertEqual(HistorialBD.objects.count(), 1)
        self.assertEqual(self.generar.call_count, 1)
        self.assertEqual(RegistroEvento.objects.count(), 1, 'la purga falló: el evento viejo sigue')

    def test_si_falla_el_respaldo_las_metricas_y_la_purga_ya_quedaron_hechas(self):
        self.generar.side_effect = RuntimeError(TEXTO_TECNICO)
        with self.assertLogs('pedidos.mantencion', 'ERROR') as registros:
            respuesta = self.visitar_panel(self.MOMENTO)
        self.assertSinTextoTecnico(respuesta)
        self.assertErrorRegistrado(registros, 'respaldo')
        self.assertEqual(HistorialBD.objects.count(), 1)
        self.assertEqual(RegistroEvento.objects.count(), 0)
        self.assertEqual(self.nombres_en_backups(), [])

    def test_si_fallan_las_metricas_la_purga_y_el_respaldo_se_ejecutan(self):
        parche = mock.patch.object(mantencion, 'registrar_metricas_diarias',
                                   side_effect=RuntimeError(TEXTO_TECNICO))
        respuesta, registros = self.visitar_con_error(parche)
        self.assertSinTextoTecnico(respuesta)
        self.assertErrorRegistrado(registros, 'metricas')
        self.assertEqual(RegistroEvento.objects.count(), 0, 'la purga corrió')
        self.assertEqual(self.generar.call_count, 1)

    def test_el_error_del_paso_lleva_el_contexto_de_la_peticion(self):
        parche = mock.patch.object(mantencion, 'purgar_eventos', side_effect=RuntimeError(TEXTO_TECNICO))
        _, registros = self.visitar_con_error(parche)
        registro = registros.records[0]
        self.assertEqual(registro.request.user, self.superusuario)

    def test_la_orden_manual_tambien_aisla_los_pasos(self):
        with mock.patch.object(mantencion, 'purgar_eventos', side_effect=RuntimeError(TEXTO_TECNICO)), \
                self.assertLogs('pedidos.mantencion', 'ERROR'), ayudas.congelar_hora(self.MOMENTO):
            resultado = mantencion.ejecutar_mantencion()
        self.assertEqual(resultado.pasos['purga'].estado, mantencion.FALLIDO)
        self.assertEqual(resultado.pasos['metricas'].estado, mantencion.HECHO)
        self.assertEqual(resultado.pasos['respaldo'].estado, mantencion.HECHO)


# ---------------------------------------------------------------------------
# 2. El día de respaldo es el de Chile (corte del 1 y del 15), no el de UTC
# ---------------------------------------------------------------------------
class DiaDeRespaldoTests(MantencionBase):
    """Cada caso deja en `backups/` el respaldo del corte anterior al de hoy y mira si la visita
    genera uno nuevo. Sin esa marca, el corte pendiente se respalda (ponerse al día, fase 2)."""

    CASOS = [
        # (descripción, momento, fecha del último respaldo, ¿respalda?)
        ('1 de octubre a las 22:00 de Chile (ya es 2 en UTC)', utc(2026, 10, 1, 22), date(2026, 9, 15), True),
        ('1 de octubre a mediodía', utc(2026, 10, 1), date(2026, 9, 15), True),
        ('15 de octubre', utc(2026, 10, 15), date(2026, 10, 1), True),
        ('1 de noviembre (cambio de mes)', utc(2026, 11, 1), date(2026, 10, 15), True),
        ('14 de octubre', utc(2026, 10, 14), date(2026, 10, 1), False),
        ('14 de octubre a las 22:00 de Chile (ya es 15 en UTC)', utc(2026, 10, 14, 22), date(2026, 10, 1), False),
        ('16 de octubre', utc(2026, 10, 16), date(2026, 10, 15), False),
        ('28 de octubre', utc(2026, 10, 28), date(2026, 10, 15), False),
        ('29 de octubre', utc(2026, 10, 29), date(2026, 10, 15), False),
        ('30 de octubre', utc(2026, 10, 30), date(2026, 10, 15), False),
        ('31 de octubre', utc(2026, 10, 31), date(2026, 10, 15), False),
        ('31 de octubre a las 21:30 de Chile (ya es 1 en UTC)', utc(2026, 10, 31, 21, 30),
         date(2026, 10, 15), False),
    ]

    def test_respalda_solo_el_dia_del_corte_en_hora_de_chile(self):
        for descripcion, momento, ultimo_respaldo, respalda in self.CASOS:
            with self.subTest(descripcion):
                self.generar.reset_mock()
                for nombre in self.nombres_en_backups():
                    os.remove(os.path.join(self.backups, nombre))
                HistorialBD.objects.all().delete()
                self.respaldo_previo(ultimo_respaldo)
                self.visitar_panel(momento)
                self.assertEqual(self.generar.call_count, 1 if respalda else 0)

    def test_el_corte_de_las_21_30_del_31_usa_el_dia_de_chile_y_no_el_de_utc(self):
        # En UTC ya es 1 de noviembre: con el día de UTC habría respaldado.
        self.assertEqual(utc(2026, 10, 31, 21, 30).date(), date(2026, 11, 1))
        self.respaldo_previo(date(2026, 10, 15))
        self.visitar_panel(utc(2026, 10, 31, 21, 30))
        self.generar.assert_not_called()

    def test_el_dia_del_corte_se_decide_con_la_fecha_local(self):
        self.assertEqual(mantencion.corte_vigente(date(2026, 10, 14)), date(2026, 10, 1))
        self.assertEqual(mantencion.corte_vigente(date(2026, 10, 15)), date(2026, 10, 15))
        self.assertEqual(mantencion.corte_vigente(date(2026, 10, 31)), date(2026, 10, 15))
        self.assertEqual(mantencion.corte_vigente(date(2026, 11, 1)), date(2026, 11, 1))
        self.assertEqual(mantencion.corte_vigente(date(2027, 1, 3)), date(2027, 1, 1))


# ---------------------------------------------------------------------------
# 3. Una sola vez por día de Chile
# ---------------------------------------------------------------------------
class UnaVezPorDiaTests(MantencionBase):
    MANANA = utc(2026, 10, 15, 10)
    NOCHE = utc(2026, 10, 15, 22)       # UTC: 16 de octubre, 01:00

    def test_la_primera_visita_ejecuta_los_tres_pasos(self):
        crear_evento(momento=self.MANANA - timedelta(days=366))
        with self.captureOnCommitCallbacks(execute=True):
            self.visitar_panel(self.MANANA)
        self.assertEqual(HistorialBD.objects.count(), 1)
        self.assertEqual(RegistroEvento.objects.filter(tipo='pedido_creado').count(), 0)
        self.assertEqual(self.generar.call_count, 1)

    def test_la_segunda_visita_del_dia_no_ejecuta_ningun_paso(self):
        with self.captureOnCommitCallbacks(execute=True):
            self.visitar_panel(self.MANANA)
        self.generar.reset_mock()
        with ayudas.congelar_hora(self.NOCHE):       # mismo día de Chile, ya otro día en UTC
            with CaptureQueriesContext(connection) as consultas:
                respuesta = self.client.get('/')
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual([c['sql'] for c in consultas.captured_queries if es_escritura(c['sql'])], [])
        self.generar.assert_not_called()
        self.assertEqual(HistorialBD.objects.count(), 1)

    def test_la_primera_visita_del_dia_siguiente_de_chile_si_ejecuta(self):
        self.visitar_panel(self.NOCHE)
        with ayudas.congelar_hora(utc(2026, 10, 16, 0, 1)):
            with CaptureQueriesContext(connection) as consultas:
                self.client.get('/')
        self.assertEqual(HistorialBD.objects.count(), 2)
        sql = [c['sql'] for c in consultas.captured_queries if es_escritura(c['sql'])]
        self.assertTrue(any(s.upper().startswith('DELETE') for s in sql), 'la purga corrió')

    def test_la_orden_manual_no_duplica_lo_que_ya_hizo_la_visita(self):
        with self.captureOnCommitCallbacks(execute=True):
            self.visitar_panel(self.MANANA)
        antes = self.huella()
        with self.captureOnCommitCallbacks(execute=True), ayudas.congelar_hora(self.NOCHE):
            call_command('mantencion_diaria', stdout=StringIO())
        self.assertEqual(self.huella(), antes)


# ---------------------------------------------------------------------------
# 5. Purga de eventos
# ---------------------------------------------------------------------------
class PurgaTests(MantencionBase):
    MOMENTO = utc(2026, 10, 15)

    def ejecutar(self):
        with ayudas.congelar_hora(self.MOMENTO):
            return mantencion.ejecutar_mantencion()

    def test_elimina_solo_los_eventos_anteriores_a_la_retencion(self):
        viejo = crear_evento(momento=self.MOMENTO - timedelta(days=366))
        reciente = crear_evento(momento=self.MOMENTO - timedelta(days=364))
        resultado = self.ejecutar()
        self.assertEqual(list(RegistroEvento.objects.values_list('pk', flat=True)), [reciente.pk])
        self.assertFalse(RegistroEvento.objects.filter(pk=viejo.pk).exists())
        self.assertEqual(resultado.pasos['purga'].estado, mantencion.HECHO)
        self.assertEqual(resultado.pasos['purga'].cantidad, 1)

    def test_registra_cuantos_elimino(self):
        for dias in (400, 380, 366):
            crear_evento(momento=self.MOMENTO - timedelta(days=dias))
        with self.assertLogs('pedidos.mantencion', 'INFO') as registros:
            with ayudas.congelar_hora(self.MOMENTO):
                mantencion.ejecutar_mantencion()
        linea = next(r for r in registros.output if 'paso purga' in r)
        self.assertIn('3', linea)

    def test_sin_eventos_viejos_no_corresponde(self):
        resultado = self.ejecutar()
        self.assertEqual(resultado.pasos['purga'].cantidad, 0)

    def test_el_borrado_es_atomico_si_falla_no_queda_nada_a_medias(self):
        crear_evento(momento=self.MOMENTO - timedelta(days=366))
        crear_evento(momento=self.MOMENTO - timedelta(days=367))

        def borrar_y_fallar(*args, **kwargs):
            RegistroEvento.objects.all().delete()
            raise RuntimeError('falla provocada después de borrar')

        with mock.patch.object(mantencion, 'purgar_eventos', side_effect=borrar_y_fallar), \
                self.assertLogs('pedidos.mantencion', 'ERROR'), ayudas.congelar_hora(self.MOMENTO):
            resultado = mantencion.ejecutar_mantencion()
        self.assertEqual(resultado.pasos['purga'].estado, mantencion.FALLIDO)
        self.assertEqual(RegistroEvento.objects.count(), 2, 'la transacción se revirtió completa')


# ---------------------------------------------------------------------------
# 6. Registro de la ejecución: inicio, un resultado por paso con su tiempo, fin con CPU
# ---------------------------------------------------------------------------
class RegistroDeLaEjecucionTests(MantencionBase):
    MOMENTO = utc(2026, 10, 15)

    def ejecutar(self):
        salida = StringIO()
        with ayudas.congelar_hora(self.MOMENTO), contextlib.redirect_stdout(salida):
            with self.assertLogs('pedidos.mantencion', 'INFO') as registros:
                resultado = mantencion.ejecutar_mantencion()
        return resultado, registros.output, salida.getvalue()

    def test_deja_inicio_un_resultado_por_paso_con_su_tiempo_y_fin(self):
        _, lineas, _ = self.ejecutar()
        texto = '\n'.join(lineas)
        self.assertEqual(len([l for l in lineas if 'mantencion_diaria: inicio' in l]), 1)
        self.assertEqual(len([l for l in lineas if 'mantencion_diaria: fin' in l]), 1)
        self.assertIn('día de Chile 2026-10-15', texto)
        for paso in ('metricas', 'purga', 'respaldo'):
            with self.subTest(paso):
                coincidencias = [l for l in lineas if f'paso {paso}:' in l]
                self.assertEqual(len(coincidencias), 1)
                self.assertRegex(coincidencias[0], r'en \d+\.\d{2} s')
        self.assertRegex(next(l for l in lineas if 'mantencion_diaria: fin' in l), r'tiempo \d+\.\d{2} s')

    def test_los_pasos_se_ejecutan_en_orden_metricas_purga_respaldo(self):
        _, lineas, _ = self.ejecutar()
        orden = [re.search(r'paso (\w+):', l).group(1) for l in lineas if 'paso ' in l]
        self.assertEqual(orden, ['metricas', 'purga', 'respaldo'])

    def test_el_resultado_de_cada_paso_dice_hecho_o_no_corresponde(self):
        resultado, _, _ = self.ejecutar()
        self.assertEqual(resultado.pasos['metricas'].estado, mantencion.HECHO)
        self.assertEqual(resultado.pasos['respaldo'].estado, mantencion.HECHO)
        segunda, _, _ = self.ejecutar()
        self.assertEqual(segunda.pasos['metricas'].estado, mantencion.NO_CORRESPONDE)
        self.assertEqual(segunda.pasos['respaldo'].estado, mantencion.NO_CORRESPONDE)

    def test_ningun_print_ni_salida_estandar(self):
        with mock.patch('builtins.print') as imprimir:
            _, _, salida = self.ejecutar()
        imprimir.assert_not_called()
        self.assertEqual(salida, '')
        codigo = Path(mantencion.__file__).read_text(encoding='utf-8')
        self.assertNotRegex(codigo, r'(?m)^\s*print\(', 'regla 8.8: nada de print en código de aplicación')
        self.assertNotIn('str(e)', codigo)

    def test_la_cpu_suma_la_de_los_procesos_hijos(self):
        uso = [SimpleNamespace(ru_utime=1.0, ru_stime=0.5), SimpleNamespace(ru_utime=3.0, ru_stime=1.5)]
        falso = SimpleNamespace(RUSAGE_CHILDREN=-1, getrusage=mock.Mock(side_effect=uso))
        with mock.patch.object(mantencion, 'resource', falso):
            resultado, lineas, _ = self.ejecutar()
        self.assertTrue(resultado.cpu_incluye_hijos)
        self.assertGreaterEqual(resultado.cpu, 3.0)     # 3,0 s de hijos más la del proceso
        self.assertIn('con procesos hijos', next(l for l in lineas if 'mantencion_diaria: fin' in l))

    def test_sin_el_modulo_resource_la_cpu_degrada_sin_romper(self):
        # Windows (el PC del desarrollador) no tiene `resource`.
        with mock.patch.object(mantencion, 'resource', None):
            resultado, lineas, _ = self.ejecutar()
        self.assertFalse(resultado.cpu_incluye_hijos)
        self.assertIsNotNone(resultado.cpu)
        linea = next(l for l in lineas if 'mantencion_diaria: fin' in l)
        self.assertIn('sin procesos hijos', linea)

    def test_el_tope_y_el_umbral_son_los_que_fijo_el_desarrollador(self):
        # Fase 2 (2026-12-04, D3): fijados tras medir. 15 s de tope del volcado (producción: 2,359 s
        # con una corrida; réplica: 0,28 a 0,37 s) y 5 s de umbral de la primera visita.
        self.assertEqual(mantencion.TOPE_VOLCADO_SEGUNDOS, 15)
        self.assertEqual(mantencion.UMBRAL_PRIMERA_VISITA_SEGUNDOS, 5)

    def test_avisa_si_la_visita_pasa_el_umbral_cuando_el_desarrollador_lo_fija(self):
        with mock.patch.object(mantencion, 'UMBRAL_PRIMERA_VISITA_SEGUNDOS', 0.0):
            with ayudas.congelar_hora(self.MOMENTO), self.assertLogs('pedidos.mantencion', 'WARNING') as registros:
                mantencion.ejecutar_mantencion()
        self.assertIn('umbral', registros.output[0])


# ---------------------------------------------------------------------------
# 7. Cero escrituras con GET en estadisticas_bd (la excepción es solo del panel)
# ---------------------------------------------------------------------------
class EstadisticasBdSinEscrituraTests(MantencionBase):
    # La prueba de cero escrituras con GET de `estadisticas_bd` (superusuario) vive junto a las
    # demás vistas de lectura, en `test_fechas_locales.LecturaSinEscriturasTests`.
    def test_estadisticas_bd_no_llama_a_la_mantencion(self):
        with mock.patch.object(mantencion, 'ejecutar_mantencion') as ejecutar:
            self.client.get('/base_datos/estadisticas_bd/')
        ejecutar.assert_not_called()


# ---------------------------------------------------------------------------
# 8. Orden manual `mantencion_diaria`
# ---------------------------------------------------------------------------
class OrdenManualTests(MantencionBase):
    MOMENTO = utc(2026, 10, 15)

    def ejecutar(self, momento=None, *argumentos):
        salida = StringIO()
        with self.captureOnCommitCallbacks(execute=True), ayudas.congelar_hora(momento or self.MOMENTO):
            call_command('mantencion_diaria', *argumentos, stdout=salida)
        return salida.getvalue()

    def test_imprime_el_resumen_por_paso(self):
        salida = self.ejecutar()
        for paso in ('metricas', 'purga', 'respaldo'):
            with self.subTest(paso):
                self.assertIn(f'{paso}:', salida)
        self.assertIn('CPU', salida)
        self.assertRegex(salida, r'\d+\.\d{2} s')

    def test_deja_las_mismas_filas_y_eventos_que_la_visita(self):
        self.ejecutar()
        por_orden = self.huella()
        self.assertEqual(por_orden, {'metricas': 1, 'eventos': ['respaldo_generado'], 'respaldos': 1})

    def test_la_visita_deja_lo_mismo_que_la_orden(self):
        with self.captureOnCommitCallbacks(execute=True):
            self.visitar_panel(self.MOMENTO)
        self.assertEqual(self.huella(), {'metricas': 1, 'eventos': ['respaldo_generado'], 'respaldos': 1})

    def test_un_dia_sin_corte_no_respalda_salvo_que_se_fuerce(self):
        self.respaldo_previo(date(2026, 10, 15))
        dia_16 = utc(2026, 10, 16)
        self.ejecutar(dia_16)
        self.generar.assert_not_called()
        salida = self.ejecutar(dia_16, '--forzar-respaldo')
        self.assertEqual(self.generar.call_count, 1)
        self.assertIn('respaldo:', salida)

    def test_forzar_el_respaldo_no_salta_la_purga_ni_las_metricas(self):
        crear_evento(momento=self.MOMENTO - timedelta(days=366))
        self.respaldo_previo(date(2026, 10, 15))
        self.ejecutar(self.MOMENTO, '--forzar-respaldo')
        self.assertEqual(HistorialBD.objects.count(), 1)
        self.assertEqual(RegistroEvento.objects.filter(tipo='pedido_creado').count(), 0)

    def test_si_un_paso_falla_imprime_el_resumen_y_termina_con_error(self):
        self.generar.side_effect = RuntimeError(TEXTO_TECNICO)
        salida = StringIO()
        with ayudas.congelar_hora(self.MOMENTO), self.assertLogs('pedidos.mantencion', 'ERROR'):
            with self.assertRaises(CommandError) as contexto:
                call_command('mantencion_diaria', stdout=salida)
        self.assertIn('respaldo:', salida.getvalue())
        self.assertNotIn(TEXTO_TECNICO, salida.getvalue())
        self.assertNotIn(TEXTO_TECNICO, str(contexto.exception))


# ---------------------------------------------------------------------------
# 9. Eventos (D4 = A): sin tipos nuevos y sin migración
# ---------------------------------------------------------------------------
class EventosDelRespaldoTests(MantencionBase):
    MOMENTO = utc(2026, 10, 15)

    def visitar(self, momento=None):
        with self.captureOnCommitCallbacks(execute=True):
            return self.visitar_panel(momento or self.MOMENTO)

    def test_un_respaldo_automatico_deja_respaldo_generado_sin_usuario(self):
        self.visitar()
        evento = RegistroEvento.objects.get()
        self.assertEqual(evento.tipo, 'respaldo_generado')
        self.assertIsNone(evento.usuario)
        self.assertTrue(evento.resumen.startswith('Origen: mantencion_diaria ·'), evento.resumen)

    def test_el_evento_lleva_solo_el_nombre_del_archivo_sin_datos_de_negocio(self):
        self.visitar()
        evento = RegistroEvento.objects.get()
        nombre = self.nombres_en_backups()[0]
        self.assertIn(nombre, evento.resumen)
        self.assertNotIn(self.backups, evento.resumen, 'sin rutas del servidor')
        self.assertEqual(evento.entidad, 'respaldo')

    def test_no_hay_tipo_de_evento_nuevo_ni_migracion_pendiente(self):
        # `makemigrations --check` sale con código 1 si un cambio de modelos pide migración.
        call_command('makemigrations', 'pedidos', check=True, dry_run=True, stdout=StringIO())

    def test_si_el_evento_no_se_escribe_el_corte_igual_queda_marcado(self):
        # R9: la marca del corte es el archivo en `backups/`, no el evento. `registrar_evento`
        # absorbe sus errores, así que un evento perdido no repite el respaldo.
        with mock.patch.object(RegistroEvento.objects, 'create', side_effect=RuntimeError('sin evento')), \
                self.assertLogs('pedidos.eventos', 'ERROR'):
            self.visitar()
        self.assertEqual(RegistroEvento.objects.count(), 0)
        self.assertEqual(len(self.nombres_en_backups()), 1)
        self.visitar(utc(2026, 10, 16))                  # primera visita del día siguiente
        self.assertEqual(self.generar.call_count, 1, 'el corte del 15 ya estaba respaldado')


# ---------------------------------------------------------------------------
# 10. Consultas del panel (regla 12): lo medido antes de la 06-02 con el mismo método
#     (superusuario, un pedido, a mediodía de Chile; la sesión ya iniciada): primera visita 11
#     consultas y segunda 5.
# ---------------------------------------------------------------------------
class ConsultasDelPanelTests(MantencionBase):
    CONSULTAS_SEGUNDA_VISITA_ANTES = 5
    # Primera visita (medida después): 15. Suma a las 11 de antes la comprobación de «primera
    # visita», la purga (en TestCase, con su savepoint) y el paso de respaldo, que no consulta la base.
    CONSULTAS_PRIMERA_VISITA = 15

    def contar(self):
        with ayudas.congelar_hora(utc(2026, 10, 15)):
            with CaptureQueriesContext(connection) as consultas:
                self.client.get('/')
        return len(consultas.captured_queries)

    def test_la_segunda_visita_cuesta_lo_mismo_que_antes_de_la_mantencion(self):
        crear_pedido()
        self.contar()
        self.assertEqual(self.contar(), self.CONSULTAS_SEGUNDA_VISITA_ANTES)

    def test_la_primera_visita_con_los_tres_pasos(self):
        crear_pedido()
        self.assertEqual(self.contar(), self.CONSULTAS_PRIMERA_VISITA)


# ---------------------------------------------------------------------------
# 4. Ponerse al día (D2 = A): si nadie abrió el panel el 1 o el 15, la primera visita posterior respalda
# ---------------------------------------------------------------------------
class PonerseAlDiaTests(MantencionBase):
    def test_sin_respaldo_del_corte_del_1_una_visita_el_dia_3_respalda(self):
        self.respaldo_previo(date(2026, 9, 15))
        self.visitar_panel(utc(2026, 10, 3))
        self.assertEqual(self.generar.call_count, 1)

    def test_una_segunda_visita_el_mismo_dia_no_repite(self):
        self.respaldo_previo(date(2026, 9, 15))
        self.visitar_panel(utc(2026, 10, 3, 9))
        self.visitar_panel(utc(2026, 10, 3, 18))
        self.assertEqual(self.generar.call_count, 1)

    def test_con_la_marca_puesta_no_repite_aunque_la_visita_sea_tardia(self):
        self.respaldo_previo(date(2026, 10, 1))
        self.visitar_panel(utc(2026, 10, 3))
        self.generar.assert_not_called()

    def test_el_respaldo_tardio_cubre_el_corte_y_se_hace_otro_recien_el_15(self):
        self.respaldo_previo(date(2026, 9, 15))
        recorrido = [(utc(2026, 10, 3), 1), (utc(2026, 10, 10), 1), (utc(2026, 10, 14), 1),
                     (utc(2026, 10, 15), 2), (utc(2026, 10, 16), 2)]
        for momento, llamadas in recorrido:
            with self.subTest(momento=momento):
                self.visitar_panel(momento)
                self.assertEqual(self.generar.call_count, llamadas)

    def test_cambio_de_mes_el_corte_del_1_pendiente_se_respalda_el_2(self):
        # Último respaldo: el del 1 de octubre. Nadie abrió el panel el 15 ni el 1 de noviembre.
        self.respaldo_previo(date(2026, 10, 1))
        self.visitar_panel(utc(2026, 11, 2))
        self.assertEqual(self.generar.call_count, 1)
        self.assertIn(nombre_de_respaldo(date(2026, 11, 2), hora='12-00-00'), self.nombres_en_backups())

    def test_un_respaldo_del_15_no_cubre_el_corte_del_1_del_mes_siguiente(self):
        self.respaldo_previo(date(2026, 10, 15))
        self.visitar_panel(utc(2026, 11, 2))
        self.assertEqual(self.generar.call_count, 1)

    def test_un_corte_del_15_pendiente_se_respalda_el_16_sin_confundirlo_con_el_del_1(self):
        self.respaldo_previo(date(2026, 10, 1))
        self.visitar_panel(utc(2026, 10, 16))
        self.assertEqual(self.generar.call_count, 1)

    def test_el_cambio_de_anio_respalda_el_corte_del_1_de_enero(self):
        self.respaldo_previo(date(2026, 12, 1))
        with ayudas.congelar_hora(utc(2027, 1, 1)):
            # La sesión de `setUp` vence antes de 2027: se inicia con el reloj fijado.
            self.client.force_login(self.superusuario)
        self.visitar_panel(utc(2027, 1, 1))
        self.assertEqual(self.generar.call_count, 1)    # corte del 1 de enero pendiente
        self.generar.reset_mock()
        self.visitar_panel(utc(2027, 1, 2))
        self.generar.assert_not_called()


# ---------------------------------------------------------------------------
# 4 bis. Tope del volcado (D3 = A): un volcado que lo excede no rompe el panel, no deja un .sql
# parcial, deja el corte pendiente y no se reintenta el mismo día (decisión 1)
# ---------------------------------------------------------------------------
class TopeDelVolcadoTests(MantencionBase):
    MOMENTO = utc(2026, 10, 15)

    def setUp(self):
        super().setUp()
        # `generar_respaldo_mysql` lanza esto cuando `mysqldump` pasa el tope (y ya borró el parcial).
        self.generar.side_effect = utils.RespaldoExcedioTope(TEXTO_TECNICO)

    def visitar_con_corte(self, momento=None):
        with self.assertLogs('pedidos.mantencion', 'WARNING') as registros:
            respuesta = self.visitar_panel(momento or self.MOMENTO)
        return respuesta, registros

    def test_el_panel_no_se_rompe_y_no_muestra_texto_tecnico(self):
        respuesta, _ = self.visitar_con_corte()
        self.assertEqual(respuesta.status_code, 200)
        contenido = respuesta.content.decode()
        for texto in (TEXTO_TECNICO, 'RespaldoExcedioTope', 'Traceback', 'mysqldump'):
            self.assertNotIn(texto, contenido)

    def test_las_metricas_y_la_purga_ya_quedaron_hechas(self):
        crear_evento(momento=self.MOMENTO - timedelta(days=366))
        self.visitar_con_corte()
        self.assertEqual(HistorialBD.objects.count(), 1)
        self.assertEqual(RegistroEvento.objects.count(), 0)

    def test_no_deja_un_archivo_parcial_ni_evento(self):
        with self.captureOnCommitCallbacks(execute=True):
            self.visitar_con_corte()
        self.assertEqual(self.nombres_en_backups(), [])
        self.assertEqual(RegistroEvento.objects.count(), 0)

    def test_se_registra_de_forma_legible_sin_traza_ni_nombres_de_clase(self):
        _, registros = self.visitar_con_corte()
        self.assertEqual([r.levelname for r in registros.records], ['WARNING'])
        mensaje = registros.records[0].getMessage()
        self.assertIn('tope de 15 s', mensaje)
        self.assertIn('15-10-2026', mensaje)                  # el corte que queda pendiente
        self.assertIn('día siguiente', mensaje)
        self.assertIsNone(registros.records[0].exc_info, 'un corte por tope es esperado: sin traza')
        self.assertNotIn(TEXTO_TECNICO, mensaje)
        self.assertNotIn('RespaldoExcedioTope', mensaje)

    def test_el_resultado_del_paso_dice_que_el_corte_queda_pendiente(self):
        with ayudas.congelar_hora(self.MOMENTO), self.assertLogs('pedidos.mantencion', 'WARNING'):
            resultado = mantencion.ejecutar_mantencion()
        paso = resultado.pasos['respaldo']
        self.assertEqual(paso.estado, mantencion.FALLIDO)
        self.assertIn('tope', paso.detalle)
        self.assertIn('pendiente', paso.detalle)
        self.assertNotIn(TEXTO_TECNICO, paso.detalle)

    def test_la_mantencion_le_pasa_el_tope_al_volcado(self):
        self.visitar_con_corte()
        self.assertEqual(self.generar.call_args.kwargs['tope_segundos'], 15)

    def test_no_se_reintenta_el_mismo_dia(self):
        self.visitar_con_corte(utc(2026, 10, 15, 9))
        self.visitar_panel(utc(2026, 10, 15, 11))
        self.visitar_panel(utc(2026, 10, 15, 22))
        self.assertEqual(self.generar.call_count, 1)

    def test_el_corte_queda_pendiente_para_el_dia_siguiente(self):
        self.visitar_con_corte(utc(2026, 10, 15, 9))
        self.generar.side_effect = self.escribir_respaldo     # el volcado esta vez cabe en el tope
        self.visitar_panel(utc(2026, 10, 16, 9))
        self.assertEqual(self.generar.call_count, 2)
        self.assertEqual(self.nombres_en_backups(), [nombre_de_respaldo(date(2026, 10, 16), hora='09-00-00')])
        self.visitar_panel(utc(2026, 10, 17, 9))
        self.assertEqual(self.generar.call_count, 2, 'ya cubierto: no hay más intentos')

    def test_la_orden_manual_informa_y_termina_con_error_sin_texto_tecnico(self):
        salida = StringIO()
        with ayudas.congelar_hora(self.MOMENTO), self.assertLogs('pedidos.mantencion', 'WARNING'):
            with self.assertRaises(CommandError) as contexto:
                call_command('mantencion_diaria', stdout=salida)
        self.assertIn('respaldo:', salida.getvalue())
        self.assertIn('tope', salida.getvalue())
        self.assertNotIn(TEXTO_TECNICO, salida.getvalue() + str(contexto.exception))


# ---------------------------------------------------------------------------
# Umbral de la primera visita (D3 = A): una visita lenta deja un WARNING
# ---------------------------------------------------------------------------
class UmbralDeLaPrimeraVisitaTests(MantencionBase):
    MOMENTO = utc(2026, 10, 15)

    @staticmethod
    def reloj_que_avanza(segundos):
        """Reloj falso: cada lectura es `segundos` posterior a la anterior (sin esperar de verdad)."""
        contador = iter(range(0, 10_000))
        return lambda: next(contador) * segundos

    def ejecutar(self, segundos_por_lectura):
        with mock.patch.object(mantencion.time, 'perf_counter', side_effect=self.reloj_que_avanza(segundos_por_lectura)), \
                ayudas.congelar_hora(self.MOMENTO):
            return mantencion.ejecutar_mantencion()

    def test_una_visita_que_pasa_el_umbral_deja_un_warning_legible(self):
        with self.assertLogs('pedidos.mantencion', 'WARNING') as registros:
            resultado = self.ejecutar(3.0)                    # 7 intervalos de 3 s: 21 s
        self.assertGreater(resultado.segundos, mantencion.UMBRAL_PRIMERA_VISITA_SEGUNDOS)
        self.assertEqual([r.levelname for r in registros.records], ['WARNING'])
        mensaje = registros.records[0].getMessage()
        self.assertIn('21.00 s', mensaje)
        self.assertIn('umbral de 5.00 s', mensaje)
        self.assertIsNone(registros.records[0].exc_info)

    def test_una_visita_rapida_no_deja_warning(self):
        with self.assertNoLogs('pedidos.mantencion', 'WARNING'):
            self.ejecutar(0.01)

    def test_justo_en_el_umbral_no_avisa(self):
        # El umbral se pasa, no se alcanza: 7 intervalos de 0,5 s (exactos en binario) suman 3,5 s.
        with mock.patch.object(mantencion, 'UMBRAL_PRIMERA_VISITA_SEGUNDOS', 3.5):
            with self.assertNoLogs('pedidos.mantencion', 'WARNING'):
                self.ejecutar(0.5)

    def test_el_aviso_no_depende_de_que_el_volcado_haya_corrido(self):
        # Con el corte ya cubierto, igual avisa si las métricas y la purga tardaron.
        self.respaldo_previo(date(2026, 10, 15))
        with self.assertLogs('pedidos.mantencion', 'WARNING'):
            self.ejecutar(3.0)


# ---------------------------------------------------------------------------
# Marca del corte: los nombres de los respaldos y la rotación la toleran (decisión 2)
# ---------------------------------------------------------------------------
class MarcaDelCorteTests(MantencionBase):
    CORTE = date(2026, 10, 15)

    def cubierto(self):
        return mantencion.hay_respaldo_desde(self.CORTE)

    def test_un_respaldo_manual_o_automatico_del_dia_del_corte_o_posterior_lo_cubre(self):
        self.assertFalse(self.cubierto())
        self.respaldo_previo(date(2026, 10, 14))
        self.assertFalse(self.cubierto(), 'uno anterior al corte no lo cubre')
        self.respaldo_previo(self.CORTE, hora='23-59-59')
        self.assertTrue(self.cubierto())

    def test_uno_posterior_al_corte_tambien_lo_cubre(self):
        self.respaldo_previo(date(2026, 10, 20))
        self.assertTrue(self.cubierto())

    def test_los_nombres_que_no_son_respaldos_se_ignoran_sin_romper(self):
        for nombre in ('notas.txt', 'respaldo_final.sql', 'respaldo_31-02-2026_08-00-00.sql',
                       'respaldo_15-10-2026.sql', '.gitkeep', 'respaldo_15-10-2026_08-00-00.sql.parcial'):
            with open(os.path.join(self.backups, nombre), 'wb') as archivo:
                archivo.write(b'x')
        os.mkdir(os.path.join(self.backups, 'tmp'))
        self.assertFalse(self.cubierto())

    def test_el_respaldo_de_emergencia_y_los_de_medicion_no_cubren_el_corte(self):
        self.respaldo_previo(self.CORTE, prefijo='emergencia')
        self.respaldo_previo(self.CORTE, prefijo='medicion')
        self.assertFalse(self.cubierto())

    def test_sin_carpeta_de_respaldos_no_hay_marca(self):
        os.rmdir(self.backups)
        self.assertFalse(self.cubierto())

    def test_la_rotacion_nunca_borra_la_marca(self):
        # 06-03 (dos cajones). Seis respaldos: el que marca el corte es el más reciente de todos y
        # está en el cajón 1; además el primero (día 1) es el primero ≥ el corte del 1-10 y queda
        # protegido en el cajón 2, así que no se borra ninguno. El orden es el del nombre, no el de
        # la fecha de modificación.
        for i, dia in enumerate((15, 5, 4, 3, 2, 1)):
            ruta = self.respaldo_previo(date(2026, 10, dia))
            os.utime(ruta, (1_700_000_000 + i, 1_700_000_000 + i))   # la fecha de modificación va al revés
        utils.limpiar_backups_antiguos(self.backups, hoy=date(2026, 10, 15))
        self.assertEqual(len(self.nombres_en_backups()), 6)
        self.assertTrue(self.cubierto())

    def test_la_rotacion_no_toca_el_de_emergencia_ni_lo_cuenta(self):
        emergencia = self.respaldo_previo(date(2026, 10, 1), prefijo='emergencia')
        for dia in range(2, 9):
            self.respaldo_previo(date(2026, 10, dia))
        utils.limpiar_backups_antiguos(self.backups, hoy=date(2026, 10, 9))
        self.assertTrue(os.path.exists(emergencia))


# ---------------------------------------------------------------------------
# Tope del volcado como parámetro de `generar_respaldo_mysql` (decisión 3). Solo el parámetro:
# la prueba de la mantención con el tope (4 bis) y su valor son de la fase 2.
# ---------------------------------------------------------------------------
class TopeComoParametroTests(TestCase):
    def setUp(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        parche = mock.patch.object(utils.settings, 'BASE_DIR', carpeta.name)
        parche.start()
        self.addCleanup(parche.stop)
        self.backups = os.path.join(carpeta.name, 'backups')

    def sql_en_backups(self):
        return sorted(os.listdir(self.backups)) if os.path.isdir(self.backups) else []

    def test_sin_tope_el_volcado_no_tiene_limite_de_tiempo(self):
        with mock.patch.object(utils.subprocess, 'run') as ejecutar:
            utils.generar_respaldo_mysql()
        self.assertIsNone(ejecutar.call_args.kwargs['timeout'])

    def test_con_tope_se_lo_pasa_al_volcado(self):
        with mock.patch.object(utils.subprocess, 'run') as ejecutar:
            utils.generar_respaldo_mysql(tope_segundos=7)
        self.assertEqual(ejecutar.call_args.kwargs['timeout'], 7)

    def test_si_pasa_el_tope_se_borra_el_parcial_y_se_avisa_con_una_excepcion_propia(self):
        corte = subprocess.TimeoutExpired('mysqldump', 7)
        with mock.patch.object(utils.subprocess, 'run', side_effect=corte):
            with self.assertRaises(utils.RespaldoExcedioTope):
                utils.generar_respaldo_mysql(tope_segundos=7)
        self.assertEqual(self.sql_en_backups(), [])
