"""Script versionado `scripts/diagnostico/consultas_por_pagina.py` (05-00, pasos 5 y 6).

Solo prueba lo que no necesita datos: las funciones puras y, sobre todo, la negativa de
`--replica` con una base que no es la réplica. Son `SimpleTestCase`: si el script intentara
consultar la base, Django haría fallar la prueba. El modo fábrica (que crea su propia base
efímera) no se corre desde la suite: se corre a mano y su salida va a la bitácora.
"""
import contextlib
import importlib.util
import io
import tempfile
from pathlib import Path
from unittest import mock

from django.conf import settings
from django.test import SimpleTestCase, override_settings

RUTA_SCRIPT = Path(__file__).resolve().parents[2] / 'scripts' / 'diagnostico' / 'consultas_por_pagina.py'


def cargar_script():
    spec = importlib.util.spec_from_file_location('consultas_por_pagina', RUTA_SCRIPT)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class NegativaDeReplicaTests(SimpleTestCase):
    """`--replica` solo corre con `manzagrafica_replica`; con otra base se niega sin consultar nada."""

    def setUp(self):
        self.script = cargar_script()

    def ejecutar(self, argv):
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            codigo = self.script.main(argv)
        return codigo, salida.getvalue()

    def test_con_la_base_de_pruebas_se_niega(self):
        # Durante la suite la base activa es `test_manzagrafica`, que no es la réplica.
        codigo, salida = self.ejecutar(['--replica'])
        self.assertEqual(codigo, 2)
        self.assertIn('NO SE EJECUTA', salida)
        self.assertIn('manzagrafica_replica', salida)

    def test_con_la_base_local_o_de_produccion_se_niega(self):
        for nombre in ('manzagrafica_local', 'manzagrafica'):
            with self.subTest(base=nombre):
                with mock.patch.dict(settings.DATABASES['default'], {'NAME': nombre}):
                    codigo, salida = self.ejecutar(['--replica'])
                self.assertEqual(codigo, 2)
                self.assertIn(f'{nombre!r}', salida)

    def test_con_database_url_se_niega_aunque_la_base_sea_la_replica(self):
        with mock.patch.dict(settings.DATABASES['default'], {'NAME': 'manzagrafica_replica'}):
            with override_settings(DATABASE_URL='mysql://usuario:clave@servidor.remoto:3306/manzagrafica'):
                codigo, salida = self.ejecutar(['--replica'])
        self.assertEqual(codigo, 2)
        self.assertIn('DATABASE_URL', salida)
        self.assertNotIn('clave', salida)       # nunca imprime la cadena de conexión

    def test_con_un_servidor_no_local_se_niega(self):
        with mock.patch.dict(settings.DATABASES['default'],
                             {'NAME': 'manzagrafica_replica', 'HOST': 'bd.ejemplo.invalido'}):
            codigo, salida = self.ejecutar(['--replica'])
        self.assertEqual(codigo, 2)
        self.assertIn('no es local', salida)

    def test_salida_fuera_de_las_bitacoras_se_niega(self):
        with tempfile.TemporaryDirectory() as carpeta:
            codigo, salida = self.ejecutar(['--salida', str(Path(carpeta) / 'cifras.txt')])
        self.assertEqual(codigo, 2)
        self.assertIn('--salida', salida)

    def test_salida_no_sobrescribe_un_archivo_existente(self):
        existente = Path(__file__).resolve().parents[2] / '_planificacion' / '99_bitacora' / 'epica-05-rendimiento' / 'bitacora-05-00-analisis.md'
        codigo, salida = self.ejecutar(['--salida', str(existente)])
        self.assertEqual(codigo, 2)
        self.assertIn('no sobrescribe', salida)


class FuncionesPurasTests(SimpleTestCase):
    def setUp(self):
        self.script = cargar_script()

    def test_normalizar_ruta_quita_numeros_y_cadena_de_consulta(self):
        self.assertEqual(self.script.normalizar_ruta('/1234/'), '/N/')
        self.assertEqual(self.script.normalizar_ruta('/pagos/detalle/17/'), '/pagos/detalle/N/')
        self.assertEqual(self.script.normalizar_ruta('/pedidos/lista/?busqueda=Pedro&page=2'), '/pedidos/lista/')
        self.assertEqual(self.script.normalizar_ruta('/pagos/ingresar/'), '/pagos/ingresar/')

    def test_tipo_consulta_clasifica_por_la_primera_palabra(self):
        self.assertEqual(self.script.tipo_consulta('SELECT 1'), 'SELECT')
        self.assertEqual(self.script.tipo_consulta('  insert into x values (1)'), 'INSERT')
        self.assertEqual(self.script.tipo_consulta('UPDATE x SET a = 1'), 'UPDATE')
        self.assertEqual(self.script.tipo_consulta('SAVEPOINT `s1`'), 'OTRAS')
        self.assertEqual(self.script.tipo_consulta(''), 'OTRAS')

    def test_veredicto_y_pendiente(self):
        # Constante: misma cuenta con más filas.
        self.assertEqual(self.script.veredicto(9, 9, 10, 30), 'constante')
        self.assertEqual(self.script.pendiente_por_fila(9, 9, 10, 30), 0)
        # N+1: una consulta más por fila (de 15 a 35 con 20 filas más).
        self.assertEqual(self.script.veredicto(15, 35, 10, 30), 'crece con N')
        self.assertEqual(self.script.pendiente_por_fila(15, 35, 10, 30), 1)
        # Si el volumen no cambió no se puede calcular la pendiente, y si la cuenta cambió se avisa.
        self.assertIsNone(self.script.pendiente_por_fila(5, 5, 10, 10))
        self.assertEqual(self.script.veredicto(5, 6, 10, 10), 'cambia sin cambiar el volumen (revisar)')

    def test_aviso_del_panel_solo_si_escribio_en_la_segunda_llamada(self):
        self.assertIsNone(self.script.aviso_panel(0))
        self.assertIn('AUD-01-006', self.script.aviso_panel(1))

    def test_veredicto_de_pantalla_gana_lo_peor(self):
        self.assertEqual(self.script.veredicto_pantalla(['constante', 'constante']), 'constante')
        self.assertEqual(self.script.veredicto_pantalla(['constante', 'crece con N']), 'crece con N')
        self.assertEqual(self.script.veredicto_pantalla(['constante', 'cambia sin cambiar el volumen (revisar)']),
                         'revisar')
