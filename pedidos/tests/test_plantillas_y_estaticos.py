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
Los `{% include %}` los cubren G5 a G11 (08-03) y las carpetas por dominio de las pantallas, con los nombres
que piden las vistas, G12 a G14 (08-04), al final de este archivo.
"""
import ast
import re
from pathlib import Path

from django.conf import settings
from django.contrib.staticfiles import finders
from django.template import TemplateDoesNotExist, TemplateSyntaxError, engines
from django.test import SimpleTestCase

BASE_DIR = Path(settings.BASE_DIR)
PLANTILLAS_GLOBALES = BASE_DIR / 'templates'
CARPETAS_DE_PLANTILLAS = (PLANTILLAS_GLOBALES, BASE_DIR / 'pedidos' / 'templates')

# Las pantallas: una carpeta por dominio y ninguna plantilla suelta (08-04). Una pantalla de un dominio
# nuevo obliga a declarar aquí su carpeta: la carpeta se decide, no se improvisa.
PANTALLAS = BASE_DIR / 'pedidos' / 'templates' / 'pedidos'
DOMINIOS = {
    'base_de_datos', 'clientes', 'cotizaciones', 'estadisticas', 'pagos', 'panel', 'pdf', 'pedidos',
    'productos', 'trabajo_semanal',
}
MINIMO_LISTADOS = 5    # pedidos, cotizaciones, clientes, productos y pagos

# Las cuatro plantillas globales de D1 y D4 (la 403 queda con la 09-01).
NOMBRES_GLOBALES = ('base.html', '404.html', '500.html', 'registration/login.html')

PATRON_STATIC = re.compile(r"""\{%\s*static\s+(['"])(?P<ruta>[^'"]+)\1\s*%\}""")
PATRON_EXTENDS = re.compile(r"""\{%\s*extends\s+(['"])(?P<nombre>[^'"]+)\1\s*%\}""")
# Con variable (sin comillas): las guardias no pueden resolverlo y lo cuentan aparte.
PATRON_STATIC_VARIABLE = re.compile(r"""\{%\s*static\s+(?!['"])""")
PATRON_EXTENDS_VARIABLE = re.compile(r"""\{%\s*extends\s+(?!['"])""")

MINIMO_STATIC = 4    # desde la 08-03: el ícono y index.css en _head.html, más index.js en base.html y login.html
MINIMO_EXTENDS = 30  # 28 pantallas de pedidos/templates/pedidos/<dominio>/ más 404.html y 500.html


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


# ---------------------------------------------------------------------------------------------------
# 08-03 · Parciales de plantilla (G5 a G11)
#
# `{% include %}` con un nombre mal escrito compila bien y falla recién al dibujar la pantalla: G5 resuelve
# cada nombre. Con `only`, `{% csrf_token %}` sale vacío sin avisar: G6 lo vigila. G7 a G10 fijan la
# estructura (sin parciales huérfanos, una sola cabeza, una sola paginación) y G11 dibuja cada parcial.
# ---------------------------------------------------------------------------------------------------
PARCIALES = PLANTILLAS_GLOBALES / 'partials'
PATRON_INCLUDE = re.compile(r"""\{%\s*include\s+(['"])(?P<nombre>[^'"]+)\1(?P<resto>[^%]*)%\}""")
PATRON_INCLUDE_VARIABLE = re.compile(r"""\{%\s*include\s+(?!['"])""")
MINIMO_INCLUDE = 34              # 3 en la base, 16 en el menú, 1 en el acceso, 10 en los listados y 4 en las eliminaciones
MINIMO_PARCIALES = 7             # _head, _nav, _nav_item, _mensajes, _paginacion, _estado_vacio y _confirmacion_post
MINIMO_PARCIALES_SENSIBLES = 4   # _nav, _nav_item, _mensajes y _confirmacion_post
# Si un parcial usa algo de esto, no puede incluirse con `only` (el contexto aislado lo borra).
MARCAS_SENSIBLES = ('{% csrf_token %}', 'request.', 'user.', 'messages')


def _includes_completos():
    """Lista de (plantilla, nombre incluido, resto de la etiqueta) de cada `{% include %}` literal."""
    encontrados = []
    for ruta in _plantillas():
        for coincidencia in PATRON_INCLUDE.finditer(ruta.read_text(encoding='utf-8')):
            encontrados.append((ruta.relative_to(BASE_DIR).as_posix(), coincidencia.group('nombre'),
                                coincidencia.group('resto')))
    return encontrados


class GuardiaDeIncludesTests(SimpleTestCase):
    """G5: cada `{% include %}` literal nombra un parcial que existe."""

    def test_cada_include_literal_se_resuelve(self):
        referencias = _referencias(PATRON_INCLUDE, 'nombre')

        self.assertGreaterEqual(
            len(referencias), MINIMO_INCLUDE,
            f'solo se encontraron {len(referencias)} {{% include %}}: faltan parciales o la expresión está rota')
        motor = engines['django']
        for plantilla, nombre in referencias:
            with self.subTest(plantilla=plantilla, nombre=nombre):
                try:
                    motor.get_template(nombre)
                except (TemplateDoesNotExist, TemplateSyntaxError) as error:
                    self.fail(f'{plantilla}: «{nombre}» no se puede cargar ({type(error).__name__})')

    def test_ningun_include_usa_una_variable(self):
        self.assertEqual(
            _con_variable(PATRON_INCLUDE_VARIABLE), [],
            '{% include %} con variable: la guardia G5 no lo resuelve; amplíala antes de usarlo')

    def test_los_parciales_salen_de_la_carpeta_global(self):
        motor = engines['django']
        nombres = sorted({nombre for _, nombre, _ in _includes_completos() if nombre.startswith('partials/')})
        self.assertGreaterEqual(len(nombres), MINIMO_PARCIALES)
        for nombre in nombres:
            with self.subTest(nombre=nombre):
                origen = Path(motor.get_template(nombre).origin.name).resolve()
                self.assertTrue(origen.is_relative_to(PARCIALES.resolve()), f'«{nombre}» sale de {origen}')


class GuardiaDeOnlyTests(SimpleTestCase):
    """G6: un parcial con formulario o que usa `request`, `user` o `messages` no se incluye con `only`."""

    def test_los_parciales_sensibles_no_se_incluyen_con_only(self):
        sensibles = set()
        for plantilla, nombre, resto in _includes_completos():
            if not nombre.startswith('partials/'):
                continue
            contenido = (PLANTILLAS_GLOBALES / nombre).read_text(encoding='utf-8')
            if any(marca in contenido for marca in MARCAS_SENSIBLES):
                sensibles.add(nombre)
                with self.subTest(plantilla=plantilla, parcial=nombre):
                    self.assertNotRegex(resto, r'\bonly\b',
                                        f'{plantilla}: «{nombre}» usa el contexto y no puede incluirse con `only`')
        self.assertGreaterEqual(
            len(sensibles), MINIMO_PARCIALES_SENSIBLES,
            f'solo se revisaron {len(sensibles)} parciales sensibles: la guardia no estaría revisando nada')


class GuardiaDeParcialesTests(SimpleTestCase):
    """G7 a G10: sin parciales huérfanos, una sola configuración de Tailwind, una sola cabeza y una sola paginación."""

    def test_g7_todo_parcial_se_incluye_en_alguna_parte(self):
        archivos = sorted(PARCIALES.glob('_*.html')) if PARCIALES.is_dir() else []
        self.assertGreaterEqual(len(archivos), MINIMO_PARCIALES, 'faltan parciales en templates/partials/')
        incluidos = {nombre for _, nombre, _ in _includes_completos()}
        for archivo in archivos:
            with self.subTest(parcial=archivo.name):
                self.assertIn(f'partials/{archivo.name}', incluidos, f'{archivo.name} no lo incluye nadie')

    def test_g8_la_configuracion_de_tailwind_aparece_una_sola_vez(self):
        con_configuracion = [ruta.relative_to(BASE_DIR).as_posix() for ruta in _plantillas()
                             if 'tailwind.config' in ruta.read_text(encoding='utf-8')]
        self.assertEqual(con_configuracion, ['templates/partials/_head.html'])

    def test_g9_la_base_y_el_acceso_incluyen_la_misma_cabeza(self):
        for relativa in ('templates/base.html', 'templates/registration/login.html'):
            with self.subTest(plantilla=relativa):
                texto = (BASE_DIR / relativa).read_text(encoding='utf-8')
                self.assertIn("partials/_head.html", texto)
                for recurso in ('fonts.googleapis.com', 'cdn.tailwindcss.com', 'index.css'):
                    self.assertNotIn(recurso, texto, f'{relativa} repite el recurso {recurso} de la cabeza')

    def test_g10_la_paginacion_vive_solo_en_su_parcial(self):
        # `rglob` (08-04): las pantallas viven en carpetas por dominio. El mínimo evita que pase en vacío.
        fuera = []
        listados = 0
        for ruta in sorted(PANTALLAS.rglob('*.html')):
            listados += ruta.name.endswith('_list.html')
            texto = ruta.read_text(encoding='utf-8')
            if 'next_page_number' in texto or 'previous_page_number' in texto:
                fuera.append(ruta.name)
        self.assertGreaterEqual(listados, MINIMO_LISTADOS, f'solo se revisaron {listados} listados')
        self.assertEqual(fuera, [], 'estos listados repiten el marcado de la paginación')


class GuardiaDeParcialesDibujablesTests(SimpleTestCase):
    """G11: cada parcial se dibuja con un contexto mínimo (un `{% load %}` que falta lanzaría un error)."""

    @staticmethod
    def _contextos():
        from django.contrib.messages.storage.base import Message
        from django.core.paginator import Paginator
        pagina = Paginator(list(range(25)), 10).page(2)
        return {
            '_head.html': {'con_librerias': True},
            '_nav.html': {},
            '_nav_item.html': {'ruta': 'lista_pedidos', 'icono': 'toc', 'texto': 'Listado Pedidos'},
            '_mensajes.html': {'messages': [Message(40, 'Error de prueba')]},
            '_paginacion.html': {'pagina': pagina, 'estilo': 'iconos', 'busqueda': 'a b', 'estado': 'PENDIENTE',
                                 'anterior': 'Anterior', 'siguiente': 'Siguiente', 'etiqueta': 'clientes'},
            '_estado_vacio.html': {'columnas': 6, 'presentacion': 'completa', 'icono': 'inbox', 'texto': 'Nada',
                                   'subtitulo': 'Nada de nada', 'enlace_url': '/x/', 'enlace_texto': 'Crear'},
            '_confirmacion_post.html': {'url_cancelar': '/x/', 'icono': 'delete', 'texto': 'Sí, Eliminar'},
        }

    def test_cada_parcial_tiene_su_contexto_de_prueba(self):
        archivos = {archivo.name for archivo in PARCIALES.glob('_*.html')} if PARCIALES.is_dir() else set()
        self.assertEqual(archivos, set(self._contextos()),
                         'un parcial nuevo debe agregar su contexto mínimo a esta prueba')

    def test_cada_parcial_se_dibuja(self):
        from django.contrib.auth.models import User
        from django.template.loader import render_to_string
        from django.test import RequestFactory
        from django.urls import resolve

        peticion = RequestFactory().get('/pedidos/lista/')
        peticion.resolver_match = resolve('/pedidos/lista/')
        peticion.user = User(username='probador')
        for nombre, contexto in self._contextos().items():
            with self.subTest(parcial=nombre):
                html = render_to_string(f'partials/{nombre}', contexto, request=peticion)
                self.assertTrue(html.strip(), f'{nombre} se dibujó vacío')


# ---------------------------------------------------------------------------------------------------
# 08-04 · Plantillas por dominio (G12 a G14)
#
# El nombre de una plantilla incluye su carpeta, y ni Python ni Django lo validan al cargar una vista: un
# nombre mal escrito falla recién al abrir la pantalla. G12 fija las carpetas, G13 resuelve cada nombre que
# piden las vistas y G14 detecta las plantillas que nadie pide.
# ---------------------------------------------------------------------------------------------------
VISTAS = BASE_DIR / 'pedidos' / 'views'
MINIMO_LLAMADAS = 36    # 34 pantallas de `pedidos/` (cinco formularios se piden dos veces), la 404 y la 500
MINIMO_PANTALLAS = 29
# Donde estaban las 29 antes de la 08-04: todas sueltas en la raíz de `pedidos/templates/pedidos/`.
PANTALLAS_ANTES_SUELTAS = (
    'cliente_confirm_delete', 'cliente_form', 'cliente_list', 'cotizacion_confirm_delete',
    'cotizacion_convertir', 'cotizacion_detail', 'cotizacion_form', 'cotizacion_list', 'cotizacion_pdf',
    'dashboard', 'estadisticas_bd', 'estadisticas_pagos', 'estadisticas_pedidos', 'pago_confirm_delete',
    'pago_detail', 'pago_form', 'pago_list', 'pedido_confirm_delete', 'pedido_detail', 'pedido_duplicar',
    'pedido_form', 'pedido_list', 'producto_confirm_delete', 'producto_detail', 'producto_form',
    'producto_list', 'respaldar_bd', 'restaurar_bd', 'trabajo_semanal',
)
# Función que dibuja una plantilla -> posición del argumento con su nombre.
FUNCIONES_QUE_DIBUJAN = {'render': 1, 'render_to_string': 0}


def _llamadas_de_las_vistas():
    """Lista de (módulo:línea, nombre) de cada `render` o `render_to_string` de las vistas.

    El nombre es None si no es un texto literal: la guardia no puede resolverlo.
    """
    llamadas = []
    for ruta in sorted(VISTAS.glob('*.py')):
        for nodo in ast.walk(ast.parse(ruta.read_text(encoding='utf-8'))):
            if not (isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name)
                    and nodo.func.id in FUNCIONES_QUE_DIBUJAN):
                continue
            posicion = FUNCIONES_QUE_DIBUJAN[nodo.func.id]
            argumento = nodo.args[posicion] if len(nodo.args) > posicion else None
            literal = isinstance(argumento, ast.Constant) and isinstance(argumento.value, str)
            llamadas.append((f'{ruta.name}:{nodo.lineno}', argumento.value if literal else None))
    return llamadas


def _usos_de_template_name():
    """Vistas que nombran la plantilla con `template_name` (las basadas en clases), que G13 no resuelve."""
    usos = []
    for ruta in sorted(VISTAS.glob('*.py')):
        for nodo in ast.walk(ast.parse(ruta.read_text(encoding='utf-8'))):
            es_atributo = isinstance(nodo, ast.Name) and nodo.id == 'template_name'
            es_argumento = isinstance(nodo, ast.keyword) and nodo.arg == 'template_name'
            if es_atributo or es_argumento:
                usos.append(f'{ruta.name}:{nodo.lineno}')
    return usos


class GuardiaDeCarpetasDePantallasTests(SimpleTestCase):
    """G12: ninguna pantalla suelta, las carpetas declaradas y nada en su lugar viejo."""

    def test_no_hay_plantillas_sueltas(self):
        sueltas = sorted(ruta.name for ruta in PANTALLAS.glob('*.html'))
        self.assertEqual(sueltas, [], 'cada pantalla va en la carpeta de su dominio')

    def test_las_carpetas_son_exactamente_las_declaradas(self):
        # Solo cuentan las carpetas con archivos: Git no versiona las vacías.
        carpetas = {ruta.relative_to(PANTALLAS).parts[0] for ruta in PANTALLAS.rglob('*')
                    if ruta.is_file() and ruta.parent != PANTALLAS}
        self.assertEqual(carpetas, DOMINIOS, 'una carpeta nueva se declara en DOMINIOS')

    def test_las_pantallas_ya_no_estan_en_su_lugar_viejo(self):
        self.assertGreaterEqual(len(PANTALLAS_ANTES_SUELTAS), MINIMO_PANTALLAS)
        for nombre in PANTALLAS_ANTES_SUELTAS:
            with self.subTest(plantilla=nombre):
                self.assertFalse((PANTALLAS / f'{nombre}.html').exists(), f'{nombre}.html debía moverse')


class GuardiaDeNombresEnVistasTests(SimpleTestCase):
    """G13: cada nombre de plantilla que pide una vista existe."""

    def test_cada_plantilla_que_pide_una_vista_se_resuelve(self):
        llamadas = _llamadas_de_las_vistas()

        self.assertGreaterEqual(
            len(llamadas), MINIMO_LLAMADAS,
            f'solo se encontraron {len(llamadas)} llamadas: la guardia no estaría revisando nada')
        motor = engines['django']
        for lugar, nombre in llamadas:
            if nombre is None:
                continue  # lo informa la prueba de abajo
            with self.subTest(lugar=lugar, nombre=nombre):
                try:
                    motor.get_template(nombre)
                except (TemplateDoesNotExist, TemplateSyntaxError) as error:
                    self.fail(f'{lugar}: «{nombre}» no se puede cargar ({type(error).__name__})')

    def test_ninguna_vista_nombra_la_plantilla_de_otra_forma(self):
        con_variable = [lugar for lugar, nombre in _llamadas_de_las_vistas() if nombre is None]
        self.assertEqual(con_variable, [], 'nombre que no es un texto literal: amplía G13 antes de usarlo')
        self.assertEqual(_usos_de_template_name(), [], 'vista con `template_name`: amplía G13 antes de usarlo')


class GuardiaSinPantallasHuerfanasTests(SimpleTestCase):
    """G14: cada pantalla la pide una vista o una etiqueta `extends` o `include`."""

    def test_ninguna_pantalla_queda_sin_quien_la_pida(self):
        raiz = BASE_DIR / 'pedidos' / 'templates'
        pantallas = sorted(ruta.relative_to(raiz).as_posix() for ruta in PANTALLAS.rglob('*.html'))
        self.assertGreaterEqual(
            len(pantallas), MINIMO_PANTALLAS,
            f'solo se encontraron {len(pantallas)} pantallas: la guardia no estaría revisando nada')
        pedidas = {nombre for _, nombre in _llamadas_de_las_vistas()}
        pedidas |= {nombre for patron in (PATRON_EXTENDS, PATRON_INCLUDE)
                    for _, nombre in _referencias(patron, 'nombre')}
        for nombre in pantallas:
            with self.subTest(plantilla=nombre):
                self.assertIn(nombre, pedidas, f'«{nombre}» no la pide nadie')
