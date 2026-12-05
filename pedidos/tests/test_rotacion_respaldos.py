"""Rotación de respaldos en dos cajones (iteración 06-03, D1; AUD-02-019).

Cajón 1: los 5 más recientes. Cajón 2: por cada corte (día 1 y 15) de los últimos 90 días, el
primer respaldo con fecha igual o posterior al corte. Lo que no es `respaldo_dd-mm-aaaa_HH-MM-SS.sql`
no se cuenta ni se borra (P2).

Las pruebas de la clasificación son puras: reciben nombres y tamaños, no tocan el disco ni
ejecutan `mysqldump`. Las de carpeta usan una carpeta temporal con archivos de 1 byte.
"""
import os
import random
import tempfile
from datetime import date, timedelta, timezone as tz
from unittest import mock

from django.test import SimpleTestCase

from pedidos import utils

from . import ayudas
from .factorias import momento_chile


def nombre(dia, hora='08-00-00', prefijo='respaldo'):
    """Nombre que da `generar_respaldo_mysql`: `<prefijo>_dd-mm-aaaa_HH-MM-SS.sql`."""
    return f'{prefijo}_{dia:%d-%m-%Y}_{hora}.sql'


def con_tamano(*nombres, tamano=1):
    return [(n, tamano) for n in nombres]


def clasificar(nombres, hoy, **opciones):
    return utils.clasificar_respaldos(con_tamano(*nombres), hoy, **opciones)


# Los cinco más recientes de varios escenarios: ocupan el cajón 1 para que el cajón 2 se vea solo.
def recientes_de(mes, dias):
    return [nombre(date(2026, mes, d)) for d in dias]


# La secuencia real: tres respaldos del 01-12, dos del 03-12 y tres del 04-12 (horas del registro
# donde constan; las demás, ficticias).
SECUENCIA_01_AL_04 = [
    nombre(date(2026, 12, 1), '10-08-08'),
    nombre(date(2026, 12, 1), '14-05-14'),
    nombre(date(2026, 12, 1), '20-08-25'),
    nombre(date(2026, 12, 3), '12-24-22'),
    nombre(date(2026, 12, 3), '20-44-38'),
    nombre(date(2026, 12, 4), '12-21-00'),
    nombre(date(2026, 12, 4), '15-12-24'),
    nombre(date(2026, 12, 4), '15-30-22'),
]


# ---------------------------------------------------------------------------
# Cortes de la ventana
# ---------------------------------------------------------------------------
class CortesDeLaVentanaTests(SimpleTestCase):
    def test_cruza_el_cambio_de_anio(self):
        self.assertEqual(utils.cortes_de_la_ventana(date(2027, 1, 10)), [
            date(2026, 10, 15), date(2026, 11, 1), date(2026, 11, 15),
            date(2026, 12, 1), date(2026, 12, 15), date(2027, 1, 1)])

    def test_el_dia_31_no_inventa_el_corte_del_mes_siguiente(self):
        self.assertEqual(utils.cortes_de_la_ventana(date(2026, 12, 31)), [
            date(2026, 10, 15), date(2026, 11, 1), date(2026, 11, 15),
            date(2026, 12, 1), date(2026, 12, 15)])

    def test_el_corte_de_hoy_cuenta_y_el_de_manana_no(self):
        self.assertEqual(utils.cortes_de_la_ventana(date(2026, 12, 15))[-1], date(2026, 12, 15))
        self.assertEqual(utils.cortes_de_la_ventana(date(2026, 12, 14))[-1], date(2026, 12, 1))

    def test_el_corte_justo_a_90_dias_entra_y_el_de_91_no(self):
        # 2026-12-14 menos 90 días es 2026-09-15: entra. 2026-12-15 menos 90 días es 2026-09-16: ya no.
        self.assertEqual(utils.cortes_de_la_ventana(date(2026, 12, 14))[0], date(2026, 9, 15))
        self.assertEqual(utils.cortes_de_la_ventana(date(2026, 12, 15))[0], date(2026, 10, 1))

    def test_la_ventana_tiene_entre_cinco_y_siete_cortes(self):
        cantidades = {len(utils.cortes_de_la_ventana(date(2026, 1, 1) + timedelta(days=i))) for i in range(730)}
        self.assertLessEqual(cantidades, {5, 6, 7})
        self.assertEqual(max(cantidades), 7)

    def test_el_dia_del_corte_se_obtiene_del_calendario(self):
        self.assertEqual(utils.corte_vigente(date(2026, 10, 14)), date(2026, 10, 1))
        self.assertEqual(utils.corte_vigente(date(2026, 10, 31)), date(2026, 10, 15))


# ---------------------------------------------------------------------------
# Clasificación pura
# ---------------------------------------------------------------------------
class ClasificacionTests(SimpleTestCase):
    HOY = date(2026, 12, 4)

    def test_con_cinco_o_menos_no_borra_nada(self):
        nombres = [nombre(date(2026, 11, d)) for d in range(1, 6)]
        self.assertEqual(clasificar(nombres, self.HOY).a_borrar, ())
        self.assertEqual(clasificar([], self.HOY).a_borrar, ())

    def test_cajon_1_son_los_cinco_mas_recientes_segun_el_nombre_no_el_orden_de_entrada(self):
        nombres = [nombre(date(2026, 1, d)) for d in (7, 2, 5, 1, 6, 3, 4)]
        resultado = clasificar(nombres, self.HOY)
        self.assertEqual(set(resultado.cajon_1), {nombre(date(2026, 1, d)) for d in (3, 4, 5, 6, 7)})
        self.assertEqual(set(resultado.a_borrar), {nombre(date(2026, 1, 1)), nombre(date(2026, 1, 2))})
        # Del más antiguo al más nuevo, para que el borrado empiece por el más viejo.
        self.assertEqual(resultado.a_borrar, (nombre(date(2026, 1, 1)), nombre(date(2026, 1, 2))))

    def test_la_hora_del_nombre_desempata_el_mismo_dia(self):
        nombres = [nombre(date(2026, 1, 1), h) for h in ('09-00-00', '08-00-00', '10-00-00',
                                                        '11-00-00', '12-00-00', '13-00-00')]
        self.assertEqual(clasificar(nombres, self.HOY).a_borrar, (nombre(date(2026, 1, 1), '08-00-00'),))

    def test_la_secuencia_del_01_al_04_de_diciembre_conserva_el_primero_del_corte(self):
        resultado = clasificar(SECUENCIA_01_AL_04, self.HOY)
        primero = nombre(date(2026, 12, 1), '10-08-08')
        self.assertEqual(resultado.por_corte[date(2026, 12, 1)], primero)
        self.assertIn(primero, resultado.cajon_2)
        self.assertEqual(set(resultado.a_borrar), {nombre(date(2026, 12, 1), '14-05-14'),
                                                   nombre(date(2026, 12, 1), '20-08-25')})
        self.assertEqual(len(SECUENCIA_01_AL_04) - len(resultado.a_borrar), 6)

    def test_un_respaldo_del_14_no_cubre_el_corte_del_15_ni_uno_del_31_el_del_1(self):
        a, b = nombre(date(2026, 10, 14)), nombre(date(2026, 10, 31))
        nuevos = [nombre(date(2026, 11, 2), f'{h:02d}-00-00') for h in range(5)]
        resultado = clasificar([a, b] + nuevos, date(2026, 11, 2))
        self.assertEqual(resultado.por_corte[date(2026, 10, 15)], b)   # el del 14 no lo cubre
        self.assertEqual(resultado.por_corte[date(2026, 10, 1)], a)
        self.assertEqual(resultado.por_corte[date(2026, 11, 1)], nuevos[0])  # el del 31 no lo cubre
        self.assertEqual(set(resultado.cajon_2), {a, b, nuevos[0]})

    def test_un_respaldo_fechado_el_dia_del_corte_lo_cubre(self):
        igual = nombre(date(2026, 10, 15), '23-59-59')
        resultado = clasificar([nombre(date(2026, 10, 14)), igual], date(2026, 10, 20))
        self.assertEqual(resultado.por_corte[date(2026, 10, 15)], igual)

    def test_un_corte_sin_respaldo_no_protege_nada_ni_falla(self):
        # Todo es anterior al corte del 15-10: ese corte queda sin protegido.
        resultado = clasificar([nombre(date(2026, 10, 3))], date(2026, 10, 20))
        self.assertIsNone(resultado.por_corte[date(2026, 10, 15)])
        self.assertEqual(resultado.a_borrar, ())

    def test_si_el_primero_posterior_es_de_semanas_despues_ese_es_el_protegido(self):
        tarde = nombre(date(2026, 11, 20))
        resultado = clasificar([nombre(date(2026, 9, 1)), tarde] + recientes_de(11, range(21, 26)),
                               date(2026, 11, 26))
        self.assertEqual(resultado.por_corte[date(2026, 10, 15)], tarde)

    def test_un_archivo_que_protege_a_dos_cortes_se_cuenta_una_vez(self):
        unico = nombre(date(2026, 11, 20))
        resultado = clasificar([unico], date(2026, 11, 26))
        self.assertEqual(resultado.por_corte[date(2026, 10, 15)], unico)
        self.assertEqual(resultado.por_corte[date(2026, 11, 15)], unico)
        self.assertEqual(resultado.cajon_2, (unico,))

    def test_el_cajon_2_solo_pierde_un_archivo_cuando_su_corte_sale_de_la_ventana(self):
        x = nombre(date(2026, 9, 16))
        resto = [nombre(date(2026, 10, 2))] + recientes_de(12, range(1, 5))
        el_dia_90 = clasificar([x] + resto, date(2026, 12, 14))   # el corte del 15-09 aún entra
        self.assertNotIn(x, el_dia_90.a_borrar)
        self.assertEqual(el_dia_90.por_corte[date(2026, 9, 15)], x)
        el_dia_91 = clasificar([x] + resto, date(2026, 12, 15))   # ya salió
        self.assertIn(x, el_dia_91.a_borrar)

    def test_los_nombres_que_no_son_de_respaldo_ni_cuentan_ni_se_borran(self):
        raros = ['notas.txt', 'respaldo_final.sql', 'respaldo_31-02-2026_08-00-00.sql',
                 'respaldo_15-10-2026.sql', '.gitkeep', 'respaldo_15-10-2026_08-00-00.sql.parcial',
                 'medicion_15-10-2026_08-00-00.sql', 'respaldo_15-10-2026_25-00-00.sql']
        nombres = [nombre(date(2026, 1, d)) for d in range(1, 8)]
        resultado = clasificar(raros + nombres, self.HOY)
        self.assertEqual(set(resultado.ignorados), set(raros))
        self.assertEqual(set(resultado.a_borrar), {nombres[0], nombres[1]})   # solo cuentan los reconocidos

    def test_el_de_emergencia_queda_fuera_de_la_cuenta_y_de_los_cajones(self):
        emergencia = nombre(date(2026, 12, 4), prefijo='emergencia')
        nombres = [nombre(date(2026, 1, d)) for d in range(1, 6)]
        resultado = clasificar([emergencia] + nombres, self.HOY)
        self.assertEqual(resultado.a_borrar, ())
        self.assertIn(emergencia, resultado.ignorados)
        self.assertNotIn(emergencia, resultado.cajon_1 + resultado.cajon_2)

    def test_un_respaldo_vacio_no_protege_a_un_corte(self):
        vacio, sano = nombre(date(2026, 12, 1), '09-00-00'), nombre(date(2026, 12, 2))
        nuevos = recientes_de(12, range(3, 8))
        resultado = utils.clasificar_respaldos(
            [(vacio, 0), (sano, 1)] + con_tamano(*nuevos), date(2026, 12, 8))
        self.assertEqual(resultado.por_corte[date(2026, 12, 1)], sano)
        self.assertIn(vacio, resultado.a_borrar)

    def test_nunca_borra_el_mas_reciente_y_es_idempotente(self):
        azar = random.Random(20261205)
        for _ in range(200):
            nombres = {nombre(date(2026, azar.randint(7, 12), azar.randint(1, 28)),
                              f'{azar.randint(0, 23):02d}-{azar.randint(0, 59):02d}-00')
                       for _ in range(azar.randint(0, 20))}
            hoy = date(2026, 12, azar.randint(1, 31))
            primera = clasificar(sorted(nombres), hoy)
            if nombres:
                self.assertNotIn(max(nombres, key=utils.momento_del_respaldo), primera.a_borrar)
            quedan = nombres - set(primera.a_borrar)
            self.assertEqual(clasificar(sorted(quedan), hoy).a_borrar, ())
            self.assertLessEqual(len(quedan), 5 + 7)


# ---------------------------------------------------------------------------
# Sobre una carpeta (archivos de 1 byte)
# ---------------------------------------------------------------------------
class RotacionEnCarpetaTests(SimpleTestCase):
    def setUp(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.backups = carpeta.name

    def crear(self, *nombres, contenido=b'x'):
        for n in nombres:
            with open(os.path.join(self.backups, n), 'wb') as archivo:
                archivo.write(contenido)

    def nombres(self):
        return sorted(os.listdir(self.backups))

    def hora_de_chile(self, y, m, d, hora=16):
        return ayudas.congelar_hora(momento_chile(y, m, d, hora=hora).astimezone(tz.utc))

    def test_la_secuencia_del_01_al_04_de_diciembre_en_disco(self):
        self.crear(*SECUENCIA_01_AL_04)
        with self.hora_de_chile(2026, 12, 4):
            utils.limpiar_backups_antiguos(self.backups)
        self.assertEqual(len(self.nombres()), 6)
        self.assertIn(nombre(date(2026, 12, 1), '10-08-08'), self.nombres())

    def test_hoy_es_el_dia_de_chile_no_el_de_utc(self):
        # A las 22:00 de Chile del 14-12 ya es 15-12 en UTC: el corte del 15 todavía no existe.
        with self.hora_de_chile(2026, 12, 14, hora=22):
            self.assertEqual(utils.cortes_de_la_ventana(utils.timezone.localdate())[-1], date(2026, 12, 1))

    def test_ignora_directorios_aunque_se_llamen_como_un_respaldo(self):
        os.mkdir(os.path.join(self.backups, 'tmp'))
        with open(os.path.join(self.backups, 'tmp', nombre(date(2026, 1, 1))), 'wb') as archivo:
            archivo.write(b'x')
        os.mkdir(os.path.join(self.backups, nombre(date(2026, 1, 2))))   # un directorio con nombre de respaldo
        self.crear(*[nombre(date(2026, 1, d)) for d in range(3, 12)])
        with self.hora_de_chile(2026, 12, 4):
            utils.limpiar_backups_antiguos(self.backups)
        self.assertTrue(os.path.isdir(os.path.join(self.backups, 'tmp')))
        self.assertTrue(os.path.isfile(os.path.join(self.backups, 'tmp', nombre(date(2026, 1, 1)))))
        self.assertTrue(os.path.isdir(os.path.join(self.backups, nombre(date(2026, 1, 2)))))
        archivos = [n for n in self.nombres() if os.path.isfile(os.path.join(self.backups, n))]
        self.assertEqual(len(archivos), 5)

    def test_no_toca_lo_que_no_reconoce_y_deja_el_de_emergencia(self):
        otros = ['notas.txt', 'volcado_a_mano.sql', 'medicion_01-01-2026_00-00-00.sql',
                 nombre(date(2026, 1, 1), prefijo='emergencia')]
        self.crear(*otros, *[nombre(date(2026, 1, d)) for d in range(1, 8)])
        with self.hora_de_chile(2026, 12, 4):
            utils.limpiar_backups_antiguos(self.backups)
        for otro in otros:
            self.assertIn(otro, self.nombres())
        self.assertEqual(len([n for n in self.nombres() if n.startswith('respaldo_')]), 5)

    def test_un_error_al_borrar_se_registra_y_sigue_con_los_demas(self):
        self.crear(*[nombre(date(2026, 1, d)) for d in range(1, 9)])
        original = os.remove

        def remove(ruta):
            if ruta.endswith(nombre(date(2026, 1, 1))):
                raise PermissionError('sin permiso')
            original(ruta)

        with self.hora_de_chile(2026, 12, 4), mock.patch.object(utils.os, 'remove', side_effect=remove), \
                self.assertLogs('pedidos.utils', 'WARNING') as registros:
            utils.limpiar_backups_antiguos(self.backups)
        self.assertIn('Error al borrar respaldo antiguo', registros.output[0])
        self.assertIn(nombre(date(2026, 1, 1)), self.nombres())       # el que falló sigue
        self.assertNotIn(nombre(date(2026, 1, 2)), self.nombres())    # el siguiente sí se borró

    def test_un_archivo_que_ya_no_esta_se_trata_como_borrado(self):
        self.crear(*[nombre(date(2026, 1, d)) for d in range(1, 8)])
        with self.hora_de_chile(2026, 12, 4), mock.patch.object(utils.os, 'remove', side_effect=FileNotFoundError):
            utils.limpiar_backups_antiguos(self.backups)   # no lanza ni registra advertencias

    def test_la_carpeta_inexistente_no_falla(self):
        utils.limpiar_backups_antiguos(os.path.join(self.backups, 'no-existe'), hoy=date(2026, 12, 4))

    def test_el_mensaje_de_borrado_nombra_el_archivo(self):
        self.crear(nombre(date(2026, 1, 1)), nombre(date(2026, 1, 2)))
        with self.assertLogs('pedidos.utils', 'INFO') as registros:
            utils.limpiar_backups_antiguos(self.backups, mantener=1, hoy=date(2026, 12, 4))
        self.assertIn(f'Respaldo antiguo eliminado: {os.path.join(self.backups, nombre(date(2026, 1, 1)))}',
                      registros.output[0])

    def test_generar_respaldo_aplica_la_rotacion_con_los_cinco_recientes(self):
        with mock.patch.object(utils.settings, 'BASE_DIR', self.backups), \
                mock.patch.object(utils.subprocess, 'run'), \
                mock.patch.object(utils, 'limpiar_backups_antiguos') as rotacion:
            utils.generar_respaldo_mysql()
        rotacion.assert_called_once_with(os.path.join(self.backups, 'backups'), mantener=utils.RESPALDOS_RECIENTES)
        self.assertEqual(utils.RESPALDOS_RECIENTES, 5)
