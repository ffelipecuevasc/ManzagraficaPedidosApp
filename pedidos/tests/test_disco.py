"""Medición del disco de solo lectura y orden `medir_disco` (iteración 06-03, D2, D4, D5, P6 a P12).

La función mide `backups/`, `media/` y `media/referencias/` (esta última dentro de `media/`), sin
escribir nada en el disco ni en la base y sin dejar eventos ni líneas de registro. Los umbrales se
comparan con enteros. La base fija (P12) y el tope de tiempo (P7) se fijaron en la fase 2
(2026-12-05) con las mediciones del desarrollador; sin base fija (`None`) o con la medición
incompleta no se calcula el nivel.
"""
import contextlib
import os
import tempfile
from datetime import date
from io import StringIO
from types import SimpleNamespace
from unittest import mock

from django.core.management import call_command
from django.db import DatabaseError, connection
from django.test import SimpleTestCase, TestCase, override_settings
from django.test.utils import CaptureQueriesContext

from pedidos import disco
from pedidos.models import HistorialBD, RegistroEvento

from .test_rotacion_respaldos import SECUENCIA_01_AL_04, nombre

CUOTA = 512 * 1024 * 1024

# Producción con `v6.2`, 2026-12-05 (consola del desarrollador, `find` y `du`): `backups/` 8.170.235 B
# (5 respaldos y un `.gitkeep` de 0 B); `media/` 2.741.807 B en 10 archivos, 728.847 B de ellos en
# `media/referencias/` (2 archivos). El panel marcó 206,1 de 512,0 y `du -sk ~` 211.020 KiB.
BACKUPS_PRODUCCION = 8_170_235
MEDIA_PRODUCCION = 2_741_807
REFERENCIAS_PRODUCCION = 728_847
TOTAL_MEDIDO_PRODUCCION = BACKUPS_PRODUCCION + MEDIA_PRODUCCION      # 10.912.042
PANEL_EN_BYTES = 216_084_480                                         # 211.020 KiB


class NivelTests(SimpleTestCase):
    def test_con_una_cuota_redonda_los_bordes_son_exactos(self):
        niveles = {usado: disco.nivel_de(usado, 1000) for usado in (0, 699, 700, 849, 850, 1000, 5000)}
        self.assertEqual(niveles, {0: 'normal', 699: 'normal', 700: 'amarillo', 849: 'amarillo',
                                   850: 'rojo', 1000: 'rojo', 5000: 'rojo'})

    def test_con_los_512_mib_el_borde_es_el_primer_byte_que_alcanza_el_porcentaje(self):
        # 70 % de 536.870.912 = 375.809.638,4 y 85 % = 456.340.275,2: se compara con enteros.
        self.assertEqual(disco.nivel_de(375_809_638, CUOTA), 'normal')
        self.assertEqual(disco.nivel_de(375_809_639, CUOTA), 'amarillo')
        self.assertEqual(disco.nivel_de(456_340_275, CUOTA), 'amarillo')
        self.assertEqual(disco.nivel_de(456_340_276, CUOTA), 'rojo')

    def test_las_constantes_son_las_decididas(self):
        self.assertEqual(disco.CUOTA_BYTES, CUOTA)
        self.assertEqual((disco.UMBRAL_AMARILLO, disco.UMBRAL_ROJO), (70, 85))
        # Fase 2 (2026-12-05): tope dicho por el desarrollador; base fija = panel - total medido.
        self.assertEqual(disco.TOPE_MEDICION_SEGUNDOS, 2.0)
        self.assertEqual(disco.BASE_FIJA_BYTES, PANEL_EN_BYTES - TOTAL_MEDIDO_PRODUCCION)
        self.assertEqual(disco.BASE_FIJA_BYTES, 205_172_438)

    def test_el_panel_cuenta_en_mib_aunque_diga_mb(self):
        # `du -sk ~` dio 211.020 KiB a la misma hora en que el panel marcó 206,1 «MB» de 512,0.
        self.assertEqual(PANEL_EN_BYTES, 211_020 * 1024)
        self.assertEqual(round(PANEL_EN_BYTES / disco.MIB, 1), 206.1)
        self.assertNotEqual(round(PANEL_EN_BYTES / 1_000_000, 1), 206.1)   # 216,1 si fueran MB de verdad

    def test_formato_chileno_de_las_cifras(self):
        self.assertEqual(disco.formatear_numero(536870912), '536.870.912')
        self.assertEqual(disco.formatear_numero(17.26, 1), '17,3')
        self.assertEqual(disco.formatear_mib(1048576), '1,0 MiB')
        self.assertEqual(disco.formatear_mib(0), '0,0 MiB')


class BaseDeMedicion(TestCase):
    def setUp(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.raiz = carpeta.name
        ajuste = override_settings(BASE_DIR=self.raiz)
        ajuste.enable()
        self.addCleanup(ajuste.disable)

    def escribir(self, relativa, tamano=1):
        ruta = os.path.join(self.raiz, *relativa.split('/'))
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        with open(ruta, 'wb') as archivo:
            archivo.write(b'x' * tamano)
        return ruta

    def foto(self):
        """Nombre, tamaño y fecha de modificación de todo lo que hay bajo la raíz."""
        resultado = {}
        for carpeta, _, archivos in os.walk(self.raiz):
            resultado[carpeta] = None
            for archivo in archivos:
                ruta = os.path.join(carpeta, archivo)
                estado = os.stat(ruta)
                resultado[ruta] = (estado.st_size, estado.st_mtime_ns)
        return resultado


class MedicionTests(BaseDeMedicion):
    def test_suma_bytes_y_archivos_sin_contar_dos_veces_las_referencias(self):
        self.escribir('backups/respaldo_01-12-2026_08-00-00.sql', 100)
        self.escribir('backups/tmp/subida.sql', 50)               # `tmp/` también ocupa disco
        self.escribir('media/pedidos/a.png', 30)
        self.escribir('media/referencias/b.png', 20)
        self.escribir('media/referencias/sub/c.png', 10)
        medicion = disco.medir_disco(incluir_base=False)
        self.assertEqual((medicion.backups.bytes, medicion.backups.archivos), (150, 2))
        self.assertEqual((medicion.media.bytes, medicion.media.archivos), (60, 3))
        self.assertEqual((medicion.referencias.bytes, medicion.referencias.archivos), (30, 2))
        self.assertEqual(medicion.total_medido, 210)   # las referencias están dentro de media/
        self.assertTrue(medicion.completa)

    def test_las_carpetas_inexistentes_valen_cero(self):
        medicion = disco.medir_disco(incluir_base=False)
        self.assertEqual(medicion.total_medido, 0)
        self.assertEqual((medicion.referencias.bytes, medicion.referencias.archivos), (0, 0))
        self.assertTrue(medicion.completa)

    def test_los_sql_que_no_son_respaldos_entran_en_el_tamano_y_se_reportan_aparte(self):
        self.escribir('backups/notas.txt', 7)
        self.escribir('backups/volcado_a_mano.sql', 9)
        self.escribir('backups/respaldo_01-12-2026_08-00-00.sql', 100)
        medicion = disco.medir_disco(incluir_base=False)
        self.assertEqual(medicion.backups.bytes, 116)
        self.assertEqual(set(medicion.reparto.ignorados), {'notas.txt', 'volcado_a_mano.sql'})

    def test_sin_base_fija_no_hay_porcentaje_ni_nivel(self):
        self.escribir('backups/respaldo_01-12-2026_08-00-00.sql', 100)
        medicion = disco.medir_disco(incluir_base=False, base_fija=None)
        self.assertIsNone(medicion.base_fija)
        self.assertIsNone(medicion.usado)
        self.assertIsNone(medicion.porcentaje)
        self.assertIsNone(medicion.nivel)
        self.assertEqual(medicion.porcentaje_medido, 100 * 100 / CUOTA)   # el piso sí se informa

    def test_con_base_fija_el_nivel_sale_de_lo_medido_mas_la_base(self):
        self.escribir('backups/respaldo_01-12-2026_08-00-00.sql', 10)
        medicion = disco.medir_disco(incluir_base=False, cuota=1000, base_fija=690)
        self.assertEqual((medicion.usado, medicion.porcentaje, medicion.nivel), (700, 70.0, 'amarillo'))
        self.assertEqual(disco.medir_disco(incluir_base=False, cuota=1000, base_fija=839).nivel, 'amarillo')
        self.assertEqual(disco.medir_disco(incluir_base=False, cuota=1000, base_fija=840).nivel, 'rojo')
        self.assertEqual(disco.medir_disco(incluir_base=False, cuota=1000, base_fija=0).nivel, 'normal')

    def test_la_base_fija_se_lee_de_la_constante_si_no_se_pasa(self):
        with mock.patch.object(disco, 'BASE_FIJA_BYTES', 123):
            self.assertEqual(disco.medir_disco(incluir_base=False).base_fija, 123)

    def test_la_vista_previa_dice_que_borraria_y_no_borra_nada(self):
        for n in SECUENCIA_01_AL_04:
            self.escribir(f'backups/{n}', 1)
        antes = self.foto()
        medicion = disco.medir_disco(incluir_base=False, hoy=date(2026, 12, 4))
        self.assertEqual(set(medicion.reparto.a_borrar), {nombre(date(2026, 12, 1), '14-05-14'),
                                                          nombre(date(2026, 12, 1), '20-08-25')})
        self.assertEqual(self.foto(), antes)

    def test_es_de_solo_lectura(self):
        self.escribir('backups/respaldo_01-12-2026_08-00-00.sql', 5)
        self.escribir('media/referencias/foto.png', 5)
        antes = self.foto()
        eventos, historial = RegistroEvento.objects.count(), HistorialBD.objects.count()
        with mock.patch('pedidos.eventos.registrar_evento') as evento, \
                CaptureQueriesContext(connection) as consultas, \
                self.assertNoLogs('pedidos', level='DEBUG'):
            disco.medir_disco()
        self.assertEqual(self.foto(), antes)
        evento.assert_not_called()
        self.assertEqual((RegistroEvento.objects.count(), HistorialBD.objects.count()), (eventos, historial))
        escrituras = [c['sql'] for c in consultas if c['sql'].lstrip().upper().startswith(
            ('INSERT', 'UPDATE', 'DELETE', 'CREATE', 'ALTER', 'DROP'))]
        self.assertEqual(escrituras, [])

    def test_consultas_a_la_base(self):
        with CaptureQueriesContext(connection) as sin_base:
            disco.medir_disco(incluir_base=False)
        self.assertEqual(len(sin_base), 0)
        with CaptureQueriesContext(connection) as con_base:
            disco.medir_disco()
        self.assertEqual(len(con_base), 1)   # la lectura de `information_schema` (P8)

    def test_el_peso_de_la_base_va_aparte_y_no_entra_en_el_total(self):
        self.escribir('backups/respaldo_01-12-2026_08-00-00.sql', 100)
        with mock.patch.object(disco, 'obtener_peso_real_bd', return_value=12.5):
            medicion = disco.medir_disco()
        self.assertEqual(medicion.peso_base_mib, 12.5)
        self.assertEqual(medicion.total_medido, 100)

    def test_si_la_base_no_responde_se_registra_y_la_medicion_sigue(self):
        with mock.patch.object(disco, 'obtener_peso_real_bd', side_effect=DatabaseError('caída')), \
                self.assertLogs('pedidos.disco', 'ERROR'):
            medicion = disco.medir_disco()
        self.assertIsNone(medicion.peso_base_mib)

    def test_el_tope_de_tiempo_corta_el_recorrido_y_lo_dice(self):
        for i in range(10):
            self.escribir(f'media/pedidos/{i}.png', 1)
        segundos = iter(range(1000))
        medicion = disco.medir_disco(incluir_base=False, tope_segundos=2.5, reloj=lambda: float(next(segundos)))
        self.assertFalse(medicion.completa)
        self.assertLess(medicion.media.archivos, 10)
        completa = disco.medir_disco(incluir_base=False, tope_segundos=None)
        self.assertTrue(completa.completa)
        self.assertEqual(completa.media.archivos, 10)

    def test_el_tope_se_lee_de_la_constante_si_no_se_pasa(self):
        self.escribir('media/pedidos/a.png', 1)
        with mock.patch.object(disco, 'TOPE_MEDICION_SEGUNDOS', 0):
            self.assertFalse(disco.medir_disco(incluir_base=False).completa)

    def test_el_tope_decidido_corta_a_los_2_segundos_y_no_antes(self):
        # Prueba 15 con el valor de la fase 2: el reloj avanza medio segundo por lectura.
        for i in range(10):
            self.escribir(f'media/pedidos/{i}.png', 1)
        lecturas = iter(x * 0.5 for x in range(1000))
        cortada = disco.medir_disco(incluir_base=False, reloj=lambda: next(lecturas))
        self.assertFalse(cortada.completa)
        # Inicio en 0,0 (límite 2,0). Lecturas: 0,5 (la carpeta `pedidos`), 1,0 y 1,5 (dos archivos
        # contados) y 2,0: vence, así que el tercero ya no se cuenta.
        self.assertEqual(cortada.media.archivos, 2)
        # Un reloj que no avanza nunca llega a los 2 segundos: la medición queda completa.
        entera = disco.medir_disco(incluir_base=False, reloj=lambda: 0.0)
        self.assertTrue(entera.completa)
        self.assertEqual(entera.media.archivos, 10)

    def escribir_produccion(self):
        """La misma foto de bytes que la producción del 2026-12-05 (los nombres son inventados)."""
        for dia in (1, 3, 4):
            self.escribir(f'backups/{nombre(date(2026, 12, dia), "10-00-00")}', 1_634_047)
        for dia in (4, 5):
            self.escribir(f'backups/{nombre(date(2026, 12, dia), "12-00-00")}', 1_634_047)
        self.escribir('backups/.gitkeep', 0)
        for i in range(8):
            self.escribir(f'media/pedidos/{i}.png', 251_620)
        self.escribir('media/referencias/a.png', 364_423)
        self.escribir('media/referencias/b.png', 364_424)

    def test_con_la_base_decidida_la_produccion_del_2026_12_05_es_normal_y_da_40_2_por_ciento(self):
        self.escribir_produccion()
        medicion = disco.medir_disco(incluir_base=False, hoy=date(2026, 12, 5))
        self.assertEqual((medicion.backups.bytes, medicion.media.bytes, medicion.referencias.bytes),
                         (BACKUPS_PRODUCCION, MEDIA_PRODUCCION, REFERENCIAS_PRODUCCION))
        self.assertEqual(medicion.total_medido, TOTAL_MEDIDO_PRODUCCION)
        self.assertEqual(medicion.base_fija, 205_172_438)
        self.assertEqual(medicion.usado, PANEL_EN_BYTES)
        self.assertEqual(round(medicion.porcentaje, 1), 40.2)
        self.assertEqual(medicion.nivel, 'normal')
        self.assertTrue(medicion.completa)

    def test_con_el_tope_vencido_la_medicion_queda_incompleta_y_sin_nivel(self):
        self.escribir_produccion()
        with mock.patch.object(disco, 'TOPE_MEDICION_SEGUNDOS', 0):
            medicion = disco.medir_disco(incluir_base=False)
        self.assertFalse(medicion.completa)
        self.assertIsNone(medicion.nivel)      # un piso cortado no puede decir «normal»
        self.assertLess(medicion.total_medido, TOTAL_MEDIDO_PRODUCCION)

    def test_una_carpeta_ilegible_tambien_deja_la_medicion_incompleta_y_sin_nivel(self):
        self.escribir('media/pedidos/a.png', 1)
        media = os.path.join(self.raiz, 'media')
        original = os.scandir

        def scandir(ruta):
            if ruta == media:
                raise PermissionError('sin permiso')
            return original(ruta)

        with mock.patch.object(disco.os, 'scandir', side_effect=scandir), \
                self.assertLogs('pedidos.disco', 'WARNING'):
            medicion = disco.medir_disco(incluir_base=False)
        self.assertFalse(medicion.completa)
        self.assertIsNone(medicion.nivel)

    def test_no_sigue_enlaces_simbolicos(self):
        with tempfile.TemporaryDirectory() as fuera:
            with open(os.path.join(fuera, 'grande.bin'), 'wb') as archivo:
                archivo.write(b'x' * 1000)
            os.makedirs(os.path.join(self.raiz, 'media'))
            try:
                os.symlink(fuera, os.path.join(self.raiz, 'media', 'enlace'), target_is_directory=True)
            except (OSError, NotImplementedError):
                self.skipTest('Este sistema no permite crear enlaces simbólicos sin privilegios.')
            self.escribir('media/pedidos/a.png', 5)
            medicion = disco.medir_disco(incluir_base=False)
        self.assertEqual(medicion.media.bytes, 5)

    def test_un_archivo_que_desaparece_a_mitad_del_recorrido_se_ignora(self):
        def entrada(nombre_, tamano):
            def estado(follow_symlinks=False):
                if tamano is None:
                    raise FileNotFoundError(nombre_)
                return SimpleNamespace(st_size=tamano)
            return SimpleNamespace(name=nombre_, path=os.path.join(self.raiz, 'media', nombre_),
                                   is_symlink=lambda: False, is_dir=lambda follow_symlinks=False: False,
                                   is_file=lambda follow_symlinks=False: True, stat=estado)

        entradas = [entrada('se_fue.png', None), entrada('queda.png', 7)]
        media = os.path.join(self.raiz, 'media')
        original = os.scandir

        def scandir(ruta):
            return contextlib.nullcontext(entradas) if ruta == media else original(ruta)

        with mock.patch.object(disco.os, 'scandir', side_effect=scandir):
            medicion = disco.medir_disco(incluir_base=False)
        self.assertEqual((medicion.media.bytes, medicion.media.archivos), (7, 1))
        self.assertTrue(medicion.completa)


class OrdenMedirDiscoTests(BaseDeMedicion):
    def ejecutar(self, **opciones):
        salida = StringIO()
        with mock.patch('builtins.print') as imprimir, self.assertNoLogs('pedidos', level='DEBUG'):
            call_command('medir_disco', stdout=salida, **opciones)
        imprimir.assert_not_called()
        return salida.getvalue()

    def test_muestra_totales_unidades_y_que_es_un_piso(self):
        self.escribir('backups/respaldo_01-12-2026_08-00-00.sql', 2 * 1024 * 1024)
        self.escribir('media/referencias/foto.png', 1024 * 1024)
        texto = self.ejecutar()
        for esperado in ('backups/: 2,0 MiB', 'media/: 1,0 MiB', 'media/referencias/', 'Total medido: 3,0 MiB',
                         'piso', 'registros: no se miden', 'no cuentan contra la cuota (V2',
                         'La base de datos MySQL no cuenta contra la cuota (V1',
                         '536.870.912', '1.048.576', 'MB',
                         'Tamaño de la base', 'no entra en el porcentaje'):
            self.assertIn(esperado, texto)

    def test_sin_base_fija_lo_dice_y_no_calcula_el_nivel(self):
        with mock.patch.object(disco, 'BASE_FIJA_BYTES', None):
            texto = self.ejecutar()
        self.assertIn('Base fija: sin valor', texto)
        self.assertIn('no se calcula el nivel', texto)
        self.assertNotIn('Nivel: normal', texto)

    def test_con_la_base_decidida_muestra_su_valor_y_el_nivel_normal(self):
        texto = self.ejecutar()
        self.assertIn('Base fija: 195,7 MiB', texto)     # 205.172.438 bytes
        self.assertIn('Nivel: normal', texto)
        self.assertIn('Tiempo de la medición', texto)
        self.assertIn('(completa)', texto)

    def test_las_unidades_dicen_que_el_panel_cuenta_en_mib(self):
        texto = self.ejecutar()
        self.assertIn('El panel de PythonAnywhere rotula «MB» pero cuenta en MiB', texto)
        self.assertNotIn('no se sabe', texto)
        self.assertNotIn('fase 2', texto)
        self.assertNotIn('por verificar', texto)

    def test_con_la_medicion_incompleta_no_muestra_nivel(self):
        self.escribir('media/pedidos/a.png', 1)
        with mock.patch.object(disco, 'TOPE_MEDICION_SEGUNDOS', 0):
            texto = self.ejecutar()
        self.assertIn('Nivel: no se calcula', texto)
        self.assertNotIn('Nivel: normal', texto)
        self.assertIn('INCOMPLETA', texto)

    def test_con_base_fija_muestra_las_dos_cifras_y_el_nivel(self):
        self.escribir('backups/respaldo_01-12-2026_08-00-00.sql', 1024 * 1024)
        with mock.patch.object(disco, 'BASE_FIJA_BYTES', 100 * 1024 * 1024):
            texto = self.ejecutar()
        self.assertIn('Base fija: 100,0 MiB', texto)
        self.assertIn('Nivel: normal', texto)
        self.assertIn('19,7 %', texto)      # (1 + 100) MiB de 512, con coma decimal
        self.assertIn('solo lo medido: 0,2 %', texto)

    def test_no_imprime_nombres_de_imagenes_ni_rutas(self):
        self.escribir('media/referencias/secreto-cliente.png', 5)
        self.escribir('media/pedidos/otro-cliente.png', 5)
        texto = self.ejecutar()
        self.assertNotIn('secreto-cliente', texto)
        self.assertNotIn('otro-cliente', texto)
        self.assertNotIn(self.raiz, texto)

    def test_la_vista_previa_lista_los_respaldos_que_borraria(self):
        for n in SECUENCIA_01_AL_04:
            self.escribir(f'backups/{n}', 1)
        with mock.patch.object(disco.timezone, 'localdate', return_value=date(2026, 12, 4)):
            texto = self.ejecutar()
        self.assertIn('no borra nada', texto)
        self.assertIn('Cajón 1 (los 5 más recientes): 5', texto)
        self.assertIn('Cajón 2 (protegidos por un corte, fuera del cajón 1): 1', texto)
        self.assertIn('Se borrarían: 2', texto)
        self.assertIn(nombre(date(2026, 12, 1), '14-05-14'), texto)
        self.assertEqual(len(os.listdir(os.path.join(self.raiz, 'backups'))), 8)   # no borró nada

    def test_avisa_si_la_medicion_quedo_incompleta(self):
        self.escribir('media/pedidos/a.png', 1)
        with mock.patch.object(disco, 'TOPE_MEDICION_SEGUNDOS', 0):
            texto = self.ejecutar()
        self.assertIn('INCOMPLETA', texto)
