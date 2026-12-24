"""Librerías JavaScript sin CDN (08-07, RDA-033): guardias G33 a G39.

Por qué existen
---------------
- Una librería que falta no da error en el servidor: el formulario se dibuja igual y el editor o el buscador
  simplemente no aparecen. G37 fija, pantalla por pantalla, qué librerías se piden y en qué orden.
- Los archivos de `static/vendor/` no se editan ni los puede cambiar Git (`.gitattributes`): G34 compara cada
  uno con el SHA-256 del manifiesto que escribe `scripts/copiar_librerias.py`.
- G33 y G35 impiden que vuelvan un CDN o SweetAlert2; G36, que el aviso de «Restaurar BD» se salte con Enter;
  G38 y G39, los manejadores en línea que la política estricta de la 08-08 bloquearía.

Lo que ocurre en el navegador (editor, buscador, tabla de ítems) no se prueba aquí: son los flujos F1 a F7 de
`docs/operacion/pruebas.md`.
"""
import hashlib
import json
import re
import tempfile
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase, TestCase, override_settings

from .test_plantillas_y_estaticos import MINIMO_EXTENDS, _PantallasDibujadas, _plantillas

BASE_DIR = Path(settings.BASE_DIR)
VENDOR = BASE_DIR / 'static' / 'vendor'
JS_PROPIO = BASE_DIR / 'static' / 'js'
PAQUETES = {'jquery', 'select2', 'summernote'}

PATRON_SCRIPT = re.compile(r'<script\b[^>]*\bsrc=["\'](?P<url>[^"\']+)["\']', re.IGNORECASE)
PATRON_ENLACE = re.compile(r'<link\b[^>]*>', re.IGNORECASE)
PATRON_HREF = re.compile(r'\bhref=["\'](?P<url>[^"\']+)["\']')
PATRON_EXTERNA = re.compile(r'^(?:https?:)?//', re.IGNORECASE)


def scripts_de(html):
    return PATRON_SCRIPT.findall(html)


def hojas_de(html):
    return [PATRON_HREF.search(enlace).group('url') for enlace in PATRON_ENLACE.findall(html)
            if 'stylesheet' in enlace and PATRON_HREF.search(enlace)]


class GuardiaSinCdnTests(SimpleTestCase):
    """G33 y G35: nada de otro dominio y nada de SweetAlert2."""

    def test_g33_ninguna_plantilla_pide_scripts_ni_hojas_a_otro_dominio(self):
        plantillas = [ruta for ruta in _plantillas() if ruta.parent.name != 'pdf']
        self.assertGreaterEqual(len(plantillas), MINIMO_EXTENDS, 'la guardia no estaría revisando nada')
        revisados = 0
        for ruta in plantillas:
            texto = ruta.read_text(encoding='utf-8')
            # Con comillas dentro de {% static '…' %} el patrón cortaría la dirección: se quitan primero.
            texto = re.sub(r"\{%\s*static\s+['\"]([^'\"]+)['\"]\s*%\}", r'/static/\1', texto)
            recursos = scripts_de(texto) + hojas_de(texto)
            revisados += len(recursos)
            with self.subTest(plantilla=ruta.name):
                self.assertEqual([url for url in recursos if PATRON_EXTERNA.match(url)], [])
        self.assertGreaterEqual(revisados, 4, 'la guardia no estaría revisando nada')

    def test_g35_nadie_usa_sweetalert(self):
        propios = sorted(JS_PROPIO.glob('*.js'))
        self.assertIn('index.js', [ruta.name for ruta in propios])
        culpables = [ruta.name for ruta in [*_plantillas(), *propios]
                     if re.search(r'\bSwal\b|sweetalert', ruta.read_text(encoding='utf-8'), re.IGNORECASE)]
        self.assertEqual(culpables, [])


class GuardiaDeArchivosDeLibreriasTests(SimpleTestCase):
    """G34: los archivos copiados son los del manifiesto y las versiones, las de package.json."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        ruta = VENDOR / 'manifiesto.json'
        cls.manifiesto = json.loads(ruta.read_text(encoding='utf-8')) if ruta.is_file() else {}

    def test_estan_las_tres_librerias_con_la_version_de_package_json(self):
        self.assertEqual(set(self.manifiesto), PAQUETES, 'corre scripts/copiar_librerias.py')
        pedidas = json.loads((BASE_DIR / 'package.json').read_text(encoding='utf-8'))['devDependencies']
        for paquete, datos in self.manifiesto.items():
            with self.subTest(paquete=paquete):
                self.assertEqual(datos['version'], pedidas[paquete])
                self.assertEqual(datos['licencia'], 'MIT')
                self.assertTrue([a for a in datos['archivos'] if a.startswith('LICENSE')], 'falta la licencia')

    def test_cada_archivo_coincide_con_su_huella(self):
        self.assertTrue(self.manifiesto, 'corre scripts/copiar_librerias.py')
        for paquete, datos in self.manifiesto.items():
            for archivo, esperado in datos['archivos'].items():
                with self.subTest(archivo=f'{paquete}/{archivo}'):
                    contenido = (VENDOR / paquete / archivo).read_bytes()
                    self.assertEqual(hashlib.sha256(contenido).hexdigest(), esperado['sha256'])
                    self.assertEqual(len(contenido), esperado['bytes'])

    def test_no_hay_archivos_fuera_del_manifiesto(self):
        anotados = {f'{paquete}/{archivo}' for paquete, datos in self.manifiesto.items()
                    for archivo in datos['archivos']} | {'manifiesto.json'}
        presentes = {r.relative_to(VENDOR).as_posix() for r in VENDOR.rglob('*') if r.is_file()}
        self.assertEqual(presentes, anotados)

    def test_git_no_cambia_sus_bytes(self):
        self.assertIn('static/vendor/** -text',
                      (BASE_DIR / '.gitattributes').read_text(encoding='utf-8').splitlines())


class GuardiaDelDialogoDeRestaurarTests(SimpleTestCase):
    """G36: el aviso de «Restaurar BD» es un <dialog> y también detiene el Enter."""

    def setUp(self):
        self.plantilla = (BASE_DIR / 'pedidos/templates/pedidos/base_de_datos/restaurar_bd.html').read_text(
            encoding='utf-8')
        ruta = JS_PROPIO / 'restaurar_bd.js'
        self.script = ruta.read_text(encoding='utf-8') if ruta.is_file() else ''

    def test_la_plantilla_tiene_el_dialogo_y_ningun_script_en_linea(self):
        self.assertRegex(self.plantilla, r'<dialog\b[^>]*id="dialogo-restaurar"')
        self.assertRegex(self.plantilla, r'<dialog\b[^>]*aria-labelledby=')
        self.assertRegex(self.plantilla, r'id="btn-cancelar-restaurar"[^>]*\bautofocus\b')
        self.assertNotRegex(self.plantilla, r'<script(?![^>]*\bsrc=)')
        self.assertIn("{% static 'js/restaurar_bd.js' %}", self.plantilla)

    def test_el_script_intercepta_el_envio_y_no_solo_el_clic(self):
        self.assertRegex(self.script, r"formulario\.addEventListener\('submit'")
        envio = self.script.split("addEventListener('submit'", 1)[1]
        self.assertLess(envio.index('preventDefault()'), envio.index('showModal()'),
                        'primero se detiene el envío y después se pregunta: si el diálogo falla, no se envía')


class GuardiaSinManejadoresEnLineaTests(SimpleTestCase):
    """G38 y G39: lo que la política estricta de la 08-08 bloquearía y un `nonce` no arregla."""

    def test_g38_index_js_no_escribe_atributos_on(self):
        texto = (JS_PROPIO / 'index.js').read_text(encoding='utf-8')
        self.assertIn('renderTable', texto)
        self.assertEqual(re.findall(r'\son[a-z]+\s*=\s*["\'][^"\']*', texto), [])

    def test_g38_el_nombre_del_item_se_escribe_como_texto(self):
        texto = (JS_PROPIO / 'index.js').read_text(encoding='utf-8')
        self.assertNotIn('${item.nombre}', texto)
        self.assertNotIn('${item.unidad}', texto)
        self.assertIn('.textContent = item.nombre', texto)

    def test_g39_el_formulario_de_pago_no_usa_jquery_en_linea(self):
        texto = (BASE_DIR / 'pedidos/templates/pedidos/pagos/pago_form.html').read_text(encoding='utf-8')
        self.assertNotIn('$(', texto)
        self.assertNotRegex(texto, r'<script(?![^>]*\bsrc=)')


# Qué pide cada pantalla, en orden. Lo que no está aquí no pide ninguna librería (listados, detalles, acceso,
# panel, errores). Las hojas de las librerías van antes de index.css, que las corrige.
JQUERY = '/static/vendor/jquery/jquery.min.js'
SELECT2 = '/static/vendor/select2/select2.min.js'
EDITOR = ['/static/vendor/summernote/summernote-lite.min.js',
          '/static/vendor/summernote/lang/summernote-es-ES.min.js']
SELECT2_CSS = '/static/vendor/select2/select2.min.css'
EDITOR_CSS = '/static/vendor/summernote/summernote-lite.min.css'
HOJAS_PROPIAS = ['/static/css/index.css', '/static/css/tailwind.css']

COMPLETAS = ([JQUERY, SELECT2, *EDITOR], [SELECT2_CSS, EDITOR_CSS])
SOLO_EDITOR = ([JQUERY, *EDITOR], [EDITOR_CSS])
SOLO_BUSCADOR = ([JQUERY, SELECT2], [SELECT2_CSS])
NINGUNA = ([], [])
LIBRERIAS_POR_RUTA = [
    (r'^/pedidos/nuevo/$', COMPLETAS),
    (r'^/pedido/editar/\d+/$', COMPLETAS),
    (r'^/cotizaciones/nueva/$', COMPLETAS),
    (r'^/cotizaciones/editar/\d+/$', COMPLETAS),
    (r'^/productos/nuevo/$', SOLO_EDITOR),
    (r'^/productos/editar/\d+/$', SOLO_EDITOR),
    (r'^/pagos/ingresar/$', SOLO_BUSCADOR),
    (r'^/pagos/editar/\d+/$', SOLO_BUSCADOR),
]


# Script propio que una pantalla pide además de `index.js` (restaurar: 08-07; el resto: 08-08).
SCRIPTS_DE_PANTALLA = [
    (r'^/accounts/login/$', '/static/js/acceso.js'),
    (r'^/pedidos/nuevo/$|^/pedido/editar/\d+/$', '/static/js/pedido_envio.js'),
    (r'^/productos/(nuevo|editar/\d+)/$', '/static/js/producto_bruto.js'),
    (r'^/base_datos/restaurar_bd/$', '/static/js/restaurar_bd.js'),
]


class GuardiaDeLibreriasPorPaginaTests(_PantallasDibujadas, TestCase):
    """G37: cada pantalla pide sus librerías, en orden, y ninguna otra."""

    def test_cada_pantalla_pide_lo_suyo(self):
        self.con_librerias = 0
        with tempfile.TemporaryDirectory() as temporal:
            (Path(temporal) / 'backups').mkdir()
            with override_settings(BASE_DIR=Path(temporal)):
                self._comprobar_pantallas()
        self.assertEqual(self.con_librerias, len(LIBRERIAS_POR_RUTA), 'faltan formularios por revisar')

    def _comprobar(self, url, estado=200):
        respuesta = self.client.get(url)
        self.assertEqual(respuesta.status_code, estado, url)
        html = respuesta.content.decode('utf-8')
        scripts, hojas = next((esperado for patron, esperado in LIBRERIAS_POR_RUTA if re.match(patron, url)),
                              NINGUNA)
        self.con_librerias += bool(scripts)
        propios = ['/static/js/index.js']
        propios += [archivo for patron, archivo in SCRIPTS_DE_PANTALLA if re.match(patron, url)]
        self.assertEqual(scripts_de(html), [*scripts, *propios], url)
        self.assertEqual(hojas_de(html), [*hojas, *HOJAS_PROPIAS], url)

        # Y al revés: un campo que espera una librería no puede quedar en una pantalla que no la pide.
        self.assertEqual('summernote-editor' in html, EDITOR_CSS in hojas, f'{url}: campo con editor')
        self.assertEqual(bool(re.search(r'<select\b[^>]*\bselect2\b', html)), SELECT2_CSS in hojas,
                         f'{url}: selector con buscador')
