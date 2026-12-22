"""`scripts/compilar_css.py` (08-05): la huella de las fuentes y cuándo se anota.

La suite nunca ejecuta Node: la herramienta de Tailwind se simula. Lo que se prueba es lo que decide el guion:
qué archivos entran en la huella, que no dependa del fin de línea (Windows y el servidor deben calcular lo
mismo) y que solo se anote después de una compilación que terminó bien. La guardia G17
(`test_plantillas_y_estaticos.py`) usa la misma función para saber si el CSS versionado está al día.
"""
import contextlib
import importlib.util
import io
import re
import tempfile
from pathlib import Path
from unittest import mock

from django.conf import settings
from django.test import SimpleTestCase

RUTA_SCRIPT = Path(__file__).resolve().parents[2] / 'scripts' / 'compilar_css.py'
PATRON_PIE = re.compile(r'/\*! huella-fuentes: ([0-9a-f]{64}) \*/')

CONFIGURACION = """module.exports = {
  content: [
    './plantillas/**/*.html',
    './formularios.py',
  ],
};
"""
FUENTES = {
    'tailwind.config.js': CONFIGURACION,
    'frontend/entrada.css': '@tailwind base;\n@tailwind utilities;\n',
    'package.json': '{"devDependencies": {"tailwindcss": "3.4.17"}}\n',
    'plantillas/pagina.html': '<p class="uno">\n</p>\n',
    'formularios.py': "CLASE = 'dos'\n",
}


def cargar_guion():
    especificacion = importlib.util.spec_from_file_location('compilar_css', RUTA_SCRIPT)
    guion = importlib.util.module_from_spec(especificacion)
    especificacion.loader.exec_module(guion)
    return guion


class ProyectoDePrueba(SimpleTestCase):
    """Un proyecto mínimo en una carpeta temporal: nunca se toca el repositorio."""

    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.raiz = Path(temporal.name)
        for relativa, contenido in FUENTES.items():
            self.escribir(relativa, contenido)
        self.guion = cargar_guion()

    def escribir(self, relativa, contenido):
        ruta = self.raiz / relativa
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_bytes(contenido.encode('utf-8'))


class HuellaTests(ProyectoDePrueba):

    def test_cubre_lo_que_barre_tailwind_la_configuracion_la_entrada_y_las_versiones(self):
        rutas = [ruta.relative_to(self.raiz).as_posix() for ruta in self.guion.archivos_de_fuentes(self.raiz)]
        self.assertEqual(rutas, sorted(FUENTES))

    def test_no_depende_del_fin_de_linea(self):
        antes = self.guion.huella_de_fuentes(self.raiz)
        for relativa, contenido in FUENTES.items():
            self.escribir(relativa, contenido.replace('\n', '\r\n'))
        self.assertEqual(self.guion.huella_de_fuentes(self.raiz), antes)

    def test_cambia_si_cambia_cualquier_fuente(self):
        antes = self.guion.huella_de_fuentes(self.raiz)
        for relativa, contenido in FUENTES.items():
            with self.subTest(archivo=relativa):
                self.escribir(relativa, contenido + ' ')
                self.assertNotEqual(self.guion.huella_de_fuentes(self.raiz), antes)
                self.escribir(relativa, contenido)

    def test_un_archivo_nuevo_en_una_ruta_barrida_cambia_la_huella(self):
        antes = self.guion.huella_de_fuentes(self.raiz)
        self.escribir('plantillas/otra/nueva.html', '<p></p>\n')
        self.assertNotEqual(self.guion.huella_de_fuentes(self.raiz), antes)

    def test_una_ruta_de_content_sin_archivos_se_informa(self):
        (self.raiz / 'formularios.py').unlink()
        with self.assertRaisesRegex(self.guion.FuentesIncompletas, r'formularios\.py'):
            self.guion.huella_de_fuentes(self.raiz)

    def test_las_fuentes_del_proyecto_real_incluyen_lo_que_puede_traer_clases(self):
        raiz = Path(settings.BASE_DIR)
        rutas = {ruta.relative_to(raiz).as_posix() for ruta in self.guion.archivos_de_fuentes(raiz)}
        for relativa in ('templates/base.html', 'templates/partials/_head.html', 'static/js/index.js',
                         'pedidos/base_datos.py', 'pedidos/forms.py', 'tailwind.config.js',
                         'frontend/entrada.css', 'package.json'):
            with self.subTest(archivo=relativa):
                self.assertIn(relativa, rutas)
        self.assertNotIn('static/css/tailwind.css', rutas, 'la salida no puede entrar en su propia huella')


class CompilacionTests(ProyectoDePrueba):
    """`main` con `node` y `subprocess` simulados."""

    def setUp(self):
        super().setUp()
        self.escribir('node_modules/tailwindcss/lib/cli.js', '// simulada\n')
        self.salida = self.raiz / 'static' / 'css' / 'tailwind.css'
        self.codigo_de_salida = 0

    def correr(self, *argumentos, node='node'):
        def herramienta(comando, cwd):
            # Como la real: escribe la salida solo si compila y no la reescribe si ya era idéntica.
            self.assertEqual(Path(cwd), self.raiz)
            if self.codigo_de_salida == 0:
                self.salida.parent.mkdir(parents=True, exist_ok=True)
                if not (self.salida.is_file() and self.salida.read_bytes() == b'.uno{}'):
                    self.salida.write_bytes(b'.uno{}')
            return mock.Mock(returncode=self.codigo_de_salida)

        with mock.patch.object(self.guion, 'shutil') as shutil, \
                mock.patch.object(self.guion, 'subprocess') as subprocess, \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            shutil.which.return_value = node
            subprocess.run.side_effect = herramienta
            codigo = self.guion.main(list(argumentos), raiz=self.raiz)
        return codigo, subprocess.run

    def pies(self):
        return PATRON_PIE.findall(self.salida.read_text(encoding='utf-8'))

    def test_compila_minificado_y_anota_una_sola_huella(self):
        for _ in range(2):
            codigo, ejecutar = self.correr()
            self.assertEqual(codigo, 0)
        self.assertEqual(ejecutar.call_args.args[0], [
            'node', 'node_modules/tailwindcss/lib/cli.js', '-c', 'tailwind.config.js',
            '-i', 'frontend/entrada.css', '-o', 'static/css/tailwind.css', '--minify',
        ])
        self.assertEqual(self.pies(), [self.guion.huella_de_fuentes(self.raiz)])
        self.assertNotIn(b'\r', self.salida.read_bytes())

    def test_si_la_herramienta_falla_no_anota_nada(self):
        self.correr()
        anterior = self.salida.read_bytes()
        self.escribir('formularios.py', "CLASE = 'tres'\n")
        self.codigo_de_salida = 1

        codigo, _ = self.correr()

        self.assertEqual(codigo, 1)
        self.assertEqual(self.salida.read_bytes(), anterior, 'la huella vieja debe seguir: así G17 avisa')

    def test_observar_compila_en_continuo_y_no_anota_huella(self):
        codigo, ejecutar = self.correr('--observar')
        self.assertEqual(codigo, 0)
        self.assertIn('--watch', ejecutar.call_args.args[0])
        self.assertEqual(self.pies(), [])

    def test_sin_node_avisa_y_no_ejecuta_nada(self):
        codigo, ejecutar = self.correr(node=None)
        self.assertEqual(codigo, 1)
        ejecutar.assert_not_called()

    def test_sin_las_dependencias_instaladas_avisa_y_no_ejecuta_nada(self):
        (self.raiz / 'node_modules' / 'tailwindcss' / 'lib' / 'cli.js').unlink()
        codigo, ejecutar = self.correr()
        self.assertEqual(codigo, 1)
        ejecutar.assert_not_called()
