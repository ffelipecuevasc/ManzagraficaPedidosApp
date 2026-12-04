"""Script versionado `scripts/diagnostico/medir_volcado.py` (06-02, D3 = A).

Cubre lo que el script promete, sin ejecutar `mysqldump` ni tocar la réplica:
    (a) se niega con cualquier base que no sea `manzagrafica_replica`, sin consultar;
    (b) resume con mínimo, mediana y máximo;
    (c) mide con una función de volcado reemplazada, en una carpeta temporal que se borra y sin
        dejar `BASE_DIR` cambiado;
    (d) avisa si hay menos de 10 corridas y no imprime nada que no sea un número.
"""
import contextlib
import importlib.util
import io
import os
from pathlib import Path
from unittest import mock

from django.conf import settings
from django.test import SimpleTestCase, TestCase

RUTA_SCRIPT = Path(__file__).resolve().parents[2] / 'scripts' / 'diagnostico' / 'medir_volcado.py'


def cargar_script():
    spec = importlib.util.spec_from_file_location('medir_volcado', RUTA_SCRIPT)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def ejecutar_main(script, *argumentos):
    salida = io.StringIO()
    with contextlib.redirect_stdout(salida):
        codigo = script.main(list(argumentos))
    return codigo, salida.getvalue()


class NegativaDeReplicaTests(SimpleTestCase):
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

    def test_sin_corridas_no_se_ejecuta(self):
        codigo, salida = ejecutar_main(self.script, '--corridas', '0')
        self.assertEqual(codigo, 2)
        self.assertIn('NO SE EJECUTA', salida)


class ResumenTests(SimpleTestCase):
    def setUp(self):
        self.script = cargar_script()

    def test_minimo_mediana_y_maximo(self):
        self.assertEqual(self.script.resumen([0.9, 0.3, 0.5, 2.0, 0.4]), (0.3, 0.5, 2.0))

    def test_pide_al_menos_diez_corridas_por_defecto(self):
        self.assertEqual(self.script.CORRIDAS_POR_DEFECTO, 10)
        self.assertEqual(self.script.MINIMO_DE_CORRIDAS, 10)


class MedicionConVolcadoReemplazadoTests(TestCase):
    """(c) y (d): el camino completo del script con una función que escribe un archivo pequeño."""

    def setUp(self):
        self.script = cargar_script()
        self.rutas = []
        # No espera un segundo entre corridas: el volcado es un doble.
        parche = mock.patch.object(self.script, 'esperar_otro_segundo', return_value=0)
        parche.start()
        self.addCleanup(parche.stop)

    def volcado_falso(self, prefijo='respaldo'):
        ruta = os.path.join(settings.BASE_DIR, f'{prefijo}_falso_{len(self.rutas)}.sql')
        with open(ruta, 'wb') as archivo:
            archivo.write(b'-- volcado de prueba\n')
        self.rutas.append(ruta)
        return ruta

    def ejecutar(self, corridas):
        lineas = []
        self.script.ejecutar(lineas.append, corridas, generar=self.volcado_falso)
        return '\n'.join(lineas)

    def test_mide_las_corridas_pedidas_con_el_prefijo_de_medicion(self):
        texto = self.ejecutar(10)
        self.assertEqual(len(self.rutas), 10)
        self.assertTrue(all(os.path.basename(r).startswith('medicion_') for r in self.rutas))
        self.assertIn('Corrida 1 (caché fría)', texto)
        self.assertIn('mediana (s)', texto)
        self.assertNotIn('AVISO', texto)

    def test_los_volcados_van_a_una_carpeta_temporal_que_se_borra(self):
        original = settings.BASE_DIR
        self.ejecutar(3)
        self.assertEqual(settings.BASE_DIR, original)
        carpetas = {os.path.dirname(r) for r in self.rutas}
        self.assertEqual(len(carpetas), 1)
        carpeta = carpetas.pop()
        self.assertNotEqual(Path(carpeta), Path(original) / 'backups')
        self.assertFalse(os.path.exists(carpeta), 'la carpeta temporal se borra al terminar')

    def test_avisa_si_son_menos_de_diez_corridas(self):
        self.assertIn('AVISO', self.ejecutar(3))

    def test_imprime_solo_numeros_y_encabezados(self):
        texto = self.ejecutar(10)
        self.assertNotIn(str(settings.BASE_DIR), texto)
        self.assertNotIn('.sql', texto)
