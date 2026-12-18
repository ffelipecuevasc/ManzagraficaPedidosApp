"""Estáticos y plantillas globales (08-02): guardias contra referencias rotas.

Por qué existen
---------------
- `{% static 'ruta' %}` solo escribe una dirección: no comprueba que el archivo exista (el
  almacenamiento por defecto no falla). Un nombre mal escrito deja la página sin estilos y sin ningún
  error. G1 resuelve cada ruta con los buscadores de estáticos de Django.
- `{% extends 'nombre' %}` se resuelve recién al mostrar la pantalla. Una suite que no abre las 33
  pantallas no vería un nombre mal escrito. G2 resuelve cada nombre sin abrir ninguna pantalla.
- G3 fija la configuración que hace que las dos cosas anteriores funcionen y G4 impide que vuelvan los
  restos de las carpetas viejas (con dos carpetas fuente, Django copiaría el mismo nombre dos veces).

Las guardias leen las plantillas **como texto** con expresiones regulares: no necesitan datos ni base de
datos. Cada una exige un mínimo de coincidencias para no pasar en vacío si la expresión se rompe.
No cubren `{% include %}` (hoy ninguna plantilla lo usa; lo introduce la 08-03).
"""
import re
from pathlib import Path

from django.conf import settings
from django.contrib.staticfiles import finders
from django.template import TemplateDoesNotExist, TemplateSyntaxError, engines
from django.test import SimpleTestCase

BASE_DIR = Path(settings.BASE_DIR)
PLANTILLAS_GLOBALES = BASE_DIR / 'templates'
CARPETAS_DE_PLANTILLAS = (PLANTILLAS_GLOBALES, BASE_DIR / 'pedidos' / 'templates')

# Las cuatro plantillas globales de D1 y D4 (la 403 queda con la 09-01).
NOMBRES_GLOBALES = ('base.html', '404.html', '500.html', 'registration/login.html')

PATRON_STATIC = re.compile(r"""\{%\s*static\s+(['"])(?P<ruta>[^'"]+)\1\s*%\}""")
PATRON_EXTENDS = re.compile(r"""\{%\s*extends\s+(['"])(?P<nombre>[^'"]+)\1\s*%\}""")
# Con variable (sin comillas): las guardias no pueden resolverlo y lo cuentan aparte.
PATRON_STATIC_VARIABLE = re.compile(r"""\{%\s*static\s+(?!['"])""")
PATRON_EXTENDS_VARIABLE = re.compile(r"""\{%\s*extends\s+(?!['"])""")

MINIMO_STATIC = 6    # las seis de base.html y login.html
MINIMO_EXTENDS = 30  # 28 plantillas de pedidos/templates/pedidos/ más 404.html y 500.html


def _plantillas():
    """Rutas de todas las plantillas .html de las carpetas del proyecto."""
    return sorted(ruta for carpeta in CARPETAS_DE_PLANTILLAS for ruta in carpeta.rglob('*.html'))


def _referencias(patron, grupo):
    """Lista de (plantilla relativa a la raíz del proyecto, valor del grupo) de cada coincidencia."""
    encontradas = []
    for ruta in _plantillas():
        texto = ruta.read_text(encoding='utf-8')
        for coincidencia in patron.finditer(texto):
            encontradas.append((ruta.relative_to(BASE_DIR).as_posix(), coincidencia.group(grupo)))
    return encontradas


def _con_variable(patron):
    return [ruta.relative_to(BASE_DIR).as_posix() for ruta in _plantillas()
            if patron.search(ruta.read_text(encoding='utf-8'))]


class GuardiaDeEstaticosTests(SimpleTestCase):
    """G1: cada `{% static %}` literal apunta a un archivo que existe en alguna carpeta fuente."""

    def test_cada_static_literal_se_resuelve(self):
        referencias = _referencias(PATRON_STATIC, 'ruta')

        self.assertGreaterEqual(
            len(referencias), MINIMO_STATIC,
            f'solo se encontraron {len(referencias)} {{% static %}}: la expresión regular no estaría revisando nada')
        for plantilla, ruta in referencias:
            with self.subTest(plantilla=plantilla, ruta=ruta):
                self.assertIsNotNone(
                    finders.find(ruta), f'{plantilla}: «{ruta}» no existe en ninguna carpeta fuente de estáticos')

    def test_ningun_static_usa_una_variable(self):
        # Si algún día aparece uno, la guardia no puede resolverlo: se avisa en vez de pasar en silencio.
        self.assertEqual(
            _con_variable(PATRON_STATIC_VARIABLE), [],
            '{% static %} con variable: la guardia G1 no lo resuelve; amplíala antes de usarlo')


class GuardiaDeHerenciaTests(SimpleTestCase):
    """G2: cada `{% extends %}` literal nombra una plantilla que existe, y las globales salen de `templates/`."""

    def test_cada_extends_literal_se_resuelve(self):
        referencias = _referencias(PATRON_EXTENDS, 'nombre')

        self.assertGreaterEqual(
            len(referencias), MINIMO_EXTENDS,
            f'solo se encontraron {len(referencias)} {{% extends %}}: la expresión regular no estaría revisando nada')
        motor = engines['django']
        for plantilla, nombre in referencias:
            with self.subTest(plantilla=plantilla, nombre=nombre):
                try:
                    motor.get_template(nombre)
                except (TemplateDoesNotExist, TemplateSyntaxError) as error:
                    self.fail(f'{plantilla}: «{nombre}» no se puede cargar ({type(error).__name__})')

    def test_ningun_extends_usa_una_variable(self):
        self.assertEqual(
            _con_variable(PATRON_EXTENDS_VARIABLE), [],
            '{% extends %} con variable: la guardia G2 no lo resuelve; amplíala antes de usarlo')

    def test_las_plantillas_globales_salen_de_la_carpeta_global(self):
        # Django busca primero en DIRS y después en las aplicaciones: se comprueba el origen real de
        # cada una para detectar que otra carpeta o aplicación se la «robe» por el orden de búsqueda.
        motor = engines['django']
        for nombre in NOMBRES_GLOBALES:
            with self.subTest(nombre=nombre):
                origen = Path(motor.get_template(nombre).origin.name).resolve()
                self.assertTrue(
                    origen.is_relative_to(PLANTILLAS_GLOBALES.resolve()),
                    f'«{nombre}» se carga desde {origen}, no desde {PLANTILLAS_GLOBALES}')


class GuardiaDeConfiguracionTests(SimpleTestCase):
    """G3: la configuración que hace funcionar las carpetas globales."""

    def test_dirs_y_staticfiles_dirs_apuntan_a_las_carpetas_globales(self):
        self.assertEqual(settings.TEMPLATES[0]['DIRS'], [BASE_DIR / 'templates'])
        self.assertTrue(settings.TEMPLATES[0]['APP_DIRS'])
        self.assertEqual(settings.STATICFILES_DIRS, [BASE_DIR / 'static'])

    def test_static_root_sigue_siendo_el_destino_y_no_esta_dentro_de_las_fuentes(self):
        # Django lo exige (staticfiles.E002) y confundir `static/` con `staticfiles/` rompe el despliegue.
        self.assertEqual(settings.STATIC_ROOT, BASE_DIR / 'staticfiles')
        destino = Path(settings.STATIC_ROOT).resolve()
        self.assertTrue(settings.STATICFILES_DIRS, 'sin STATICFILES_DIRS la comprobación no revisaría nada')
        for fuente in settings.STATICFILES_DIRS:
            with self.subTest(fuente=str(fuente)):
                self.assertFalse(destino.is_relative_to(Path(fuente).resolve()))
                self.assertNotEqual(destino, Path(fuente).resolve())


class GuardiaSinRestosTests(SimpleTestCase):
    """G4: las carpetas viejas no vuelven y lo movido está en su lugar nuevo."""

    def test_pedidos_static_no_contiene_archivos(self):
        # Importa que no haya archivos: Git no versiona carpetas vacías, así que una vacía no existe en el
        # repositorio ni en el servidor.
        archivos = [ruta.relative_to(BASE_DIR).as_posix()
                    for ruta in (BASE_DIR / 'pedidos' / 'static').rglob('*') if ruta.is_file()]
        self.assertEqual(archivos, [], 'los estáticos viven en static/ (raíz); pedidos/static/ no se vuelve a usar')

    def test_las_paginas_de_error_ya_no_estan_dentro_de_pedidos(self):
        archivos = [ruta.relative_to(BASE_DIR).as_posix()
                    for ruta in (BASE_DIR / 'pedidos' / 'templates' / 'pedidos' / 'errors').rglob('*')
                    if ruta.is_file()]
        self.assertEqual(archivos, [], 'las páginas de error viven en templates/ (raíz)')

    def test_lo_movido_existe_en_su_lugar_nuevo(self):
        esperados = (
            'static/css/index.css', 'static/js/index.js', 'static/img/favicon.svg',
            'templates/base.html', 'templates/404.html', 'templates/500.html',
            'templates/registration/login.html',
        )
        for relativa in esperados:
            with self.subTest(archivo=relativa):
                self.assertTrue((BASE_DIR / relativa).is_file(), f'falta {relativa}')

    def test_las_plantillas_movidas_ya_no_estan_en_su_lugar_viejo(self):
        viejos = (
            'pedidos/templates/pedidos/base.html', 'pedidos/templates/registration/login.html',
            'pedidos/static/pedidos/css/index.css', 'pedidos/static/pedidos/js/index.js',
            'pedidos/static/pedidos/img/favicon.svg',
        )
        for relativa in viejos:
            with self.subTest(archivo=relativa):
                self.assertFalse((BASE_DIR / relativa).exists(), f'{relativa} debía moverse')
