"""`scripts/copiar_librerias.py` (08-07): qué copia, qué anota y cuándo se niega.

Trabaja siempre en una carpeta temporal con paquetes inventados: no lee `node_modules/`, que no existe en el
servidor ni en una copia recién clonada, y no toca `static/vendor/`.
"""
import hashlib
import importlib.util
import json
import tempfile
from pathlib import Path

from django.test import SimpleTestCase

RUTA_SCRIPT = Path(__file__).resolve().parents[2] / 'scripts' / 'copiar_librerias.py'
LIBRERIAS = {'demo': {'dist/demo.min.js': 'demo.min.js', 'dist/font/a.woff': 'font/a.woff', 'LICENSE': 'LICENSE'}}


def cargar_guion():
    especificacion = importlib.util.spec_from_file_location('copiar_librerias', RUTA_SCRIPT)
    guion = importlib.util.module_from_spec(especificacion)
    especificacion.loader.exec_module(guion)
    return guion


class CopiarLibreriasTests(SimpleTestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.raiz = Path(temporal.name)
        self.guion = cargar_guion()
        self.escribir('package.json', b'{"devDependencies": {"demo": "1.2.3"}}')
        self.escribir('node_modules/demo/package.json', b'{"version": "1.2.3", "license": "MIT"}')
        self.escribir('node_modules/demo/dist/demo.min.js', b'var a=1;\r\nvar b=2;\n')
        self.escribir('node_modules/demo/dist/font/a.woff', bytes(range(256)))
        self.escribir('node_modules/demo/dist/otro.js', b'no se copia')
        self.escribir('node_modules/demo/LICENSE', b'MIT\n')

    def escribir(self, relativa, contenido):
        ruta = self.raiz / relativa
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_bytes(contenido)

    def copiados(self):
        vendor = self.raiz / 'static' / 'vendor'
        return {r.relative_to(vendor).as_posix() for r in vendor.rglob('*') if r.is_file()}

    def test_copia_solo_la_lista_y_sin_cambiar_un_byte(self):
        self.guion.copiar(self.raiz, LIBRERIAS)
        self.assertEqual(self.copiados(),
                         {'manifiesto.json', 'demo/demo.min.js', 'demo/font/a.woff', 'demo/LICENSE'})
        for desde, hasta in LIBRERIAS['demo'].items():
            with self.subTest(archivo=hasta):
                self.assertEqual((self.raiz / 'static/vendor/demo' / hasta).read_bytes(),
                                 (self.raiz / 'node_modules/demo' / desde).read_bytes())

    def test_el_manifiesto_lleva_version_licencia_tamano_y_huella(self):
        self.guion.copiar(self.raiz, LIBRERIAS)
        manifiesto = json.loads((self.raiz / 'static/vendor/manifiesto.json').read_text(encoding='utf-8'))
        self.assertEqual((manifiesto['demo']['version'], manifiesto['demo']['licencia']), ('1.2.3', 'MIT'))
        self.assertEqual(manifiesto['demo']['archivos']['demo.min.js'],
                         {'bytes': 19, 'sha256': hashlib.sha256(b'var a=1;\r\nvar b=2;\n').hexdigest()})

    def test_borra_lo_que_quedo_de_la_version_anterior(self):
        self.escribir('static/vendor/demo/viejo.js', b'viejo')
        self.guion.copiar(self.raiz, LIBRERIAS)
        self.assertNotIn('demo/viejo.js', self.copiados())

    def test_se_niega_sin_escribir_nada(self):
        casos = {
            'otra version': ('node_modules/demo/package.json', b'{"version": "1.2.4", "license": "MIT"}'),
            'version no pedida': ('package.json', b'{"devDependencies": {}}'),
        }
        for caso, (ruta, contenido) in casos.items():
            with self.subTest(caso=caso):
                original = (self.raiz / ruta).read_bytes()
                self.escribir(ruta, contenido)
                with self.assertRaises(self.guion.CopiaImposible):
                    self.guion.copiar(self.raiz, LIBRERIAS)
                self.assertFalse((self.raiz / 'static').exists())
                self.escribir(ruta, original)

    def test_se_niega_si_falta_un_archivo_o_el_paquete(self):
        for librerias in ({'demo': {'dist/no-existe.js': 'x.js'}}, {'ausente': {}}):
            with self.subTest(librerias=librerias), self.assertRaises(self.guion.CopiaImposible):
                self.guion.copiar(self.raiz, librerias)
        self.assertFalse((self.raiz / 'static').exists())
