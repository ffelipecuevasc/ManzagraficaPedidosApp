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
que piden las vistas, G12 a G14 (08-04). La compilación local de Tailwind y los estáticos con huella, G15 a
G22 (08-05); G24 a G26 cubren las tipografías y el favicon (08-06 A) y G27 a G32, los íconos SVG (08-06 B),
al final de este archivo. Las librerías JavaScript, G33 a G39 (08-07), en `test_librerias.py`. Solo G22 y la parte dibujada de G31 usan la base de datos, porque dibujan pantallas.
"""
import ast
import importlib.util
import json
import re
import tempfile
from html.parser import HTMLParser
from pathlib import Path
from unittest import mock
from xml.etree import ElementTree

from django.conf import settings
from django.contrib.staticfiles import finders
from django.core.management import call_command
from django.template import TemplateDoesNotExist, TemplateSyntaxError, engines
from django.templatetags.static import static
from django.test import SimpleTestCase, TestCase, override_settings

from pedidos import base_datos

from .factorias import (
    crear_cliente, crear_cotizacion, crear_pago, crear_pedido, crear_producto, crear_superusuario,
)
from .test_seguridad_produccion import valores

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

# Las plantillas globales: las cuatro de D1 y D4 y las dos de 403 de la 09-01.
NOMBRES_GLOBALES = ('base.html', '404.html', '500.html', 'registration/login.html', '403.html', '403_csrf.html')

PATRON_STATIC = re.compile(r"""\{%\s*static\s+(['"])(?P<ruta>[^'"]+)\1\s*%\}""")
PATRON_EXTENDS = re.compile(r"""\{%\s*extends\s+(['"])(?P<nombre>[^'"]+)\1\s*%\}""")
# Con variable (sin comillas): las guardias no pueden resolverlo y lo cuentan aparte.
PATRON_STATIC_VARIABLE = re.compile(r"""\{%\s*static\s+(?!['"])""")
PATRON_EXTENDS_VARIABLE = re.compile(r"""\{%\s*extends\s+(?!['"])""")

MINIMO_STATIC = 12   # 3 en _head.html, index.js en base y acceso, 6 en los parciales de librerías y restaurar_bd.js
MINIMO_EXTENDS = 30  # 28 pantallas de pedidos/templates/pedidos/<dominio>/ más las páginas de error de templates/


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
            'templates/registration/login.html', 'templates/403.html', 'templates/403_csrf.html',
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
# 3 en la base, 16 en el menú, 1 en el acceso, 10 en los listados, 4 en las eliminaciones y 16 de librerías
# en los formularios (5 en pedido y en cotización, 3 en producto y en pago)
MINIMO_INCLUDE = 50
# _head, _nav, _nav_item, _mensajes, _paginacion, _estado_vacio, _confirmacion_post y los 5 de librerías (08-07)
MINIMO_PARCIALES = 12
MINIMO_PARCIALES_SENSIBLES = 4   # _nav, _nav_item, _mensajes y _confirmacion_post
# 15-02: piezas comunes creadas antes de que alguna pantalla las use, y la iteración que las aplica.
PARCIALES_PARA_DESPUES = {}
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
        # 15-02: el encabezado no se usa con `include` sino con su etiqueta.
        if any('{% encabezado_pagina' in ruta.read_text(encoding='utf-8') for ruta in _plantillas()):
            incluidos.add('partials/_encabezado_pagina.html')
        for archivo in archivos:
            with self.subTest(parcial=archivo.name):
                if archivo.name in PARCIALES_PARA_DESPUES:
                    # La lista se vence sola: en cuanto una pantalla lo usa, hay que sacarlo de ella.
                    self.assertNotIn(f'partials/{archivo.name}', incluidos,
                                     f'{archivo.name} ya se usa: sácalo de PARCIALES_PARA_DESPUES')
                else:
                    self.assertIn(f'partials/{archivo.name}', incluidos, f'{archivo.name} no lo incluye nadie')

    def test_g8_la_configuracion_de_tailwind_aparece_una_sola_vez(self):
        # 08-05: la configuración salió del <head>. Sigue habiendo una sola (un archivo), ninguna plantilla
        # define la suya y la hoja compilada se enlaza en un solo lugar.
        archivos = [ruta.name for carpeta in (BASE_DIR, BASE_DIR / 'frontend')
                    for ruta in carpeta.glob('tailwind.config*')]
        self.assertEqual(archivos, ['tailwind.config.js'])
        con_configuracion = [ruta.relative_to(BASE_DIR).as_posix() for ruta in _plantillas()
                             if 'tailwind.config' in ruta.read_text(encoding='utf-8')]
        self.assertEqual(con_configuracion, [])
        self.assertEqual([plantilla for plantilla, ruta in _referencias(PATRON_STATIC, 'ruta')
                          if ruta == 'css/tailwind.css'], ['templates/partials/_head.html'])

    def test_g9_la_base_y_el_acceso_incluyen_la_misma_cabeza(self):
        for relativa in ('templates/base.html', 'templates/registration/login.html'):
            with self.subTest(plantilla=relativa):
                texto = (BASE_DIR / relativa).read_text(encoding='utf-8')
                self.assertIn("partials/_head.html", texto)
                for recurso in ('fonts.googleapis.com', 'cdn.tailwindcss.com', 'index.css', 'tailwind.css'):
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
        from django import forms
        from django.core.paginator import Paginator

        class Formulario(forms.Form):
            nombre = forms.CharField()

        pagina = Paginator(list(range(25)), 10).page(2)
        return {
            '_head.html': {},
            '_jquery.html': {},
            '_select2_css.html': {},
            '_select2_js.html': {},
            '_summernote_css.html': {},
            '_summernote_js.html': {},
            '_nav.html': {},
            '_nav_item.html': {'ruta': 'lista_pedidos', 'icono': 'toc', 'texto': 'Listado Pedidos'},
            '_mensajes.html': {'messages': [Message(40, 'Error de prueba')]},
            '_paginacion.html': {'pagina': pagina, 'estilo': 'iconos', 'busqueda': 'a b', 'estado': 'PENDIENTE',
                                 'anterior': 'Anterior', 'siguiente': 'Siguiente', 'etiqueta': 'clientes'},
            '_estado_vacio.html': {'columnas': 6, 'presentacion': 'completa', 'icono': 'inbox', 'texto': 'Nada',
                                   'subtitulo': 'Nada de nada', 'enlace_url': '/x/', 'enlace_texto': 'Crear'},
            '_confirmacion_post.html': {'url_cancelar': '/x/', 'icono': 'delete', 'texto': 'Sí, Eliminar'},
            '_encabezado_pagina.html': {'titulo': 'Título', 'bajada': 'Bajada', 'acciones': '', 'clases': ''},
            '_boton.html': {'variante': 'principal', 'texto': 'Guardar'},
            '_boton_icono.html': {'etiqueta': 'Cerrar', 'icono': 'close-outline'},
            '_estado.html': {'estado': 'PENDIENTE'},
            '_zona_pedidos.html': {'pedidos': [], 'zona': 'critica', 'texto_vacio': 'Nada'},
            '_campo_formulario.html': {'campo': Formulario()['nombre']},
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


# ---------------------------------------------------------------------------------------------------
# 08-05 · Compilación local de Tailwind (G15 a G21)
#
# Tailwind deja de generarse en el navegador (CDN) y pasa a un archivo versionado, static/css/tailwind.css.
# La herramienta solo escribe las clases que encuentra escritas completas en los archivos de `content`, así
# que estas guardias vigilan tres riesgos: que vuelva el CDN, que el archivo quede desactualizado y que una
# clase quede fuera del barrido. La suite nunca ejecuta Node: lee los archivos como texto.
# ---------------------------------------------------------------------------------------------------
CONFIGURACION_TAILWIND = BASE_DIR / 'tailwind.config.js'
CSS_COMPILADO = BASE_DIR / 'static' / 'css' / 'tailwind.css'
GUION_DE_COMPILACION = BASE_DIR / 'scripts' / 'compilar_css.py'
INDEX_JS = BASE_DIR / 'static' / 'js' / 'index.js'
VERSIONES_DE_TAILWIND = {
    'tailwindcss': '3.4.17',
    '@tailwindcss/forms': '0.5.10',
    '@tailwindcss/typography': '0.5.16',
}
# Uno por cada fuente de clases que se puede perder: color del tema, modo oscuro, los dos complementos y
# las clases que solo están escritas en Python (pedidos/base_datos.py) o en static/js/index.js (15-10: el
# testigo de index.js era `bg-green-50`, que se retiró; lo reemplaza un nombre de celda de la tabla de ítems).
SELECTORES_TESTIGO = (
    r'\.bg-primary(?![\w\\-])', r'\.dark\\:', r'\.prose(?![\w\\-])', r'\.form-select(?![\w\\-])',
    r'\.fill-normal(?![\w\\-])', r"content-\\\[\\'Precio_unitario",
)
PATRON_HUELLA = re.compile(r'/\*! huella-fuentes: (?P<huella>[0-9a-f]{64}) \*/\s*$')
# Los tres colores del tema que la prueba del <head> exigía en la página antes de la 08-05. La herramienta
# los escribe como «R G B» (o en hexadecimal, si el minificador los acorta).
COLORES_TESTIGO = {
    'primary #FBBF24': r'(?i)(?<!\d)251 191 36(?!\d)|#fbbf24',
    'fondo #0A0A0A': r'(?i)(?<!\d)10 10 10(?!\d)|#0a0a0a',
    'tarjeta #171717': r'(?i)(?<!\d)23 23 23(?!\d)|#171717',
}

_UTILIDADES_DE_COLOR = r'(?:bg|text|border(?:-[trblxyse])?|ring|fill|stroke|from|via|to|outline|divide|decoration|shadow)'
_FAMILIAS = (r'(?:slate|gray|zinc|neutral|stone|red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|blue|'
             r'indigo|violet|purple|fuchsia|pink|rose)')
# Los colores del sistema de diseño (15-01). Desde la 15-07, base_datos.py solo escribe estos.
_TOKENS = (r'(?:fondo|tarjeta|elevada|linea|control|texto|apoyo|acento|foco|marca|'
           r'(?:critico|urgente|normal|agendar|info)(?:-(?:fondo|borde))?)')
PATRON_CLASE_DE_COLOR = re.compile(
    rf'(?<![\w-]){_UTILIDADES_DE_COLOR}-(?:{_FAMILIAS}-\d{{2,3}}|{_TOKENS}|white|black|primary)(?![\w-])')
# Armada por partes: el color o el tono llegan desde una etiqueta de plantilla o desde JavaScript.
PATRONES_DE_CLASE_POR_PARTES = (
    re.compile(rf"""(?<![\w-]){_UTILIDADES_DE_COLOR}-(?:{_FAMILIAS}-)?(?:\{{\{{|\{{%|\$\{{|['"]\s*\+)"""),
    re.compile(r'(?:\}\}|%\})-(?:50|[1-9]00|950)(?![\w-])'),
)
MINIMO_CLASES_DE_COLOR = 200


def _relativa(ruta):
    return ruta.relative_to(BASE_DIR).as_posix()


class GuardiaSinCompiladorDelCdnTests(SimpleTestCase):
    """G15: ninguna plantilla pide el compilador de internet ni repite su configuración."""

    def test_ninguna_plantilla_nombra_el_compilador_ni_su_configuracion(self):
        plantillas = _plantillas()
        self.assertGreaterEqual(len(plantillas), MINIMO_EXTENDS, 'no se estarían revisando las plantillas')
        for marca in ('cdn.tailwindcss.com', 'tailwind.config'):
            con_marca = [_relativa(ruta) for ruta in plantillas if marca in ruta.read_text(encoding='utf-8')]
            with self.subTest(marca=marca):
                self.assertEqual(con_marca, [], f'«{marca}»: los estilos salen de static/css/tailwind.css')


class GuardiaDeOrdenDeLaCascadaTests(SimpleTestCase):
    """G16: el CSS compilado se enlaza después de index.css, donde hoy queda el <style> del CDN."""

    def test_tailwind_css_se_enlaza_despues_de_index_css(self):
        texto = (PARCIALES / '_head.html').read_text(encoding='utf-8')
        rutas = [c.group('ruta') for c in PATRON_STATIC.finditer(texto)]
        self.assertIn('css/index.css', rutas)
        self.assertIn('css/tailwind.css', rutas, '_head.html no enlaza el CSS compilado')
        self.assertGreater(rutas.index('css/tailwind.css'), rutas.index('css/index.css'),
                           'tailwind.css va después de index.css para conservar quién gana')


class GuardiaDelCssCompiladoTests(SimpleTestCase):
    """G17: el CSS compilado existe, trae los selectores testigo y corresponde a las fuentes de hoy."""

    def _css(self):
        self.assertTrue(CSS_COMPILADO.is_file(), 'falta static/css/tailwind.css: python scripts/compilar_css.py')
        return CSS_COMPILADO.read_text(encoding='utf-8')

    def test_contiene_los_selectores_testigo(self):
        css = self._css()
        for patron in SELECTORES_TESTIGO:
            with self.subTest(selector=patron):
                self.assertRegex(css, patron, 'falta una fuente de clases en `content` o un complemento')

    def test_trae_los_colores_del_tema(self):
        css = self._css()
        for color, patron in COLORES_TESTIGO.items():
            with self.subTest(color=color):
                self.assertRegex(css, patron, f'la hoja compilada no trae {color}')

    def test_la_huella_coincide_con_las_fuentes(self):
        coincidencia = PATRON_HUELLA.search(self._css())
        self.assertIsNotNone(coincidencia, 'el CSS no termina con su huella: compila con el guion, sin --observar')
        self.assertTrue(GUION_DE_COMPILACION.is_file(), 'falta scripts/compilar_css.py')
        especificacion = importlib.util.spec_from_file_location('compilar_css', GUION_DE_COMPILACION)
        guion = importlib.util.module_from_spec(especificacion)
        especificacion.loader.exec_module(guion)
        # La regla de la huella vive solo en el guion: huella_de_fuentes(raiz) -> texto hexadecimal.
        self.assertEqual(
            coincidencia.group('huella'), guion.huella_de_fuentes(BASE_DIR),
            'cambiaron las fuentes y no se volvió a compilar: python scripts/compilar_css.py')


class GuardiaDelTextoAmarilloTests(SimpleTestCase):
    """G23 (parte B): el texto `primary` se lee en modo claro y Bebas Neue no cae en `cursive`."""

    def _css(self):
        self.assertTrue(CSS_COMPILADO.is_file(), 'falta static/css/tailwind.css: python scripts/compilar_css.py')
        return CSS_COMPILADO.read_text(encoding='utf-8')

    def test_index_css_no_usa_cursive_como_respaldo(self):
        texto = (BASE_DIR / 'static' / 'css' / 'index.css').read_text(encoding='utf-8')
        self.assertNotIn('cursive', texto, 'DESIGN.md pide sans-serif como respaldo de Bebas Neue (AUD-02-018)')

    def test_el_texto_primary_toma_su_color_de_la_variable(self):
        self.assertRegex(self._css(), r'\.text-primary\{[^}]*color:rgb\(var\(--texto-primary\)',
                         'el color de texto primary no sale de la variable: revisa textColor y compila')

    def test_la_variable_vale_cafe_en_claro_y_amarillo_en_oscuro(self):
        css = self._css()
        # 133 77 14 es #854D0E (6,85:1 sobre blanco); 251 191 36 es #FBBF24, el amarillo de siempre.
        for selector, color in ((r':root', '133 77 14'), (r'\.dark', '251 191 36')):
            with self.subTest(selector=selector):
                self.assertRegex(css, rf'{selector}\{{[^}}]*--texto-primary:\s*{color}')

    def test_el_fondo_primary_sigue_amarillo(self):
        self.assertRegex(self._css(), r'(?<![\\-])\.bg-primary\{[^}]*(251 191 36|#fbbf24)')


def _archivos_de_content():
    """Archivos que barre Tailwind, según el arreglo `content` de tailwind.config.js."""
    texto = CONFIGURACION_TAILWIND.read_text(encoding='utf-8')
    arreglo = re.search(r'\bcontent\s*:\s*\[(?P<rutas>.*?)\]\s*,', texto, re.DOTALL)
    archivos = set()
    for patron in re.findall(r"""['"]([^'"]+)['"]""", arreglo.group('rutas') if arreglo else ''):
        archivos.update(ruta.resolve() for ruta in BASE_DIR.glob(patron.removeprefix('./')) if ruta.is_file())
    return archivos


class GuardiaDePythonConClasesTests(SimpleTestCase):
    """G18: todo .py de la aplicación que escribe clases de color está en `content`."""

    def test_cada_py_con_clases_de_color_esta_en_content(self):
        con_clases = []
        for carpeta in ('pedidos', 'PedidosApp', 'scripts'):
            for ruta in sorted((BASE_DIR / carpeta).rglob('*.py')):
                if {'tests', 'migrations'} & set(ruta.relative_to(BASE_DIR).parts):
                    continue
                if PATRON_CLASE_DE_COLOR.search(ruta.read_text(encoding='utf-8')):
                    con_clases.append(ruta)
        self.assertIn(BASE_DIR / 'pedidos' / 'base_datos.py', con_clases, 'la guardia no estaría revisando nada')
        self.assertTrue(CONFIGURACION_TAILWIND.is_file(), 'falta tailwind.config.js')
        barridos = _archivos_de_content()
        for ruta in con_clases:
            with self.subTest(archivo=_relativa(ruta)):
                self.assertIn(ruta.resolve(), barridos, f'agrega {_relativa(ruta)} a `content`')


class GuardiaDeVersionesDeTailwindTests(SimpleTestCase):
    """G19: package.json fija Tailwind y sus complementos en las versiones que hoy sirve el CDN."""

    def test_las_tres_dependencias_estan_fijadas_con_version_exacta(self):
        paquete = json.loads((BASE_DIR / 'package.json').read_text(encoding='utf-8'))
        declaradas = paquete.get('devDependencies', {})
        for nombre, version in VERSIONES_DE_TAILWIND.items():
            with self.subTest(paquete=nombre):
                self.assertEqual(declaradas.get(nombre), version, f'{nombre} debe ser «{version}», sin ^ ni ~')


class GuardiaDeEstilosDeLaCabezaTests(SimpleTestCase):
    """G20: ningún <style> queda después del parcial de la cabeza (le ganaría el CSS compilado al revés)."""

    def test_ninguna_plantilla_pone_un_style_despues_del_parcial(self):
        revisadas = 0
        for ruta in _plantillas():
            cabeza = re.search(r'<head[\s>].*?</head>', ruta.read_text(encoding='utf-8'), re.DOTALL)
            if not cabeza or 'partials/_head.html' not in cabeza.group(0):
                continue
            revisadas += 1
            despues = cabeza.group(0).split('partials/_head.html', 1)[1]
            with self.subTest(plantilla=_relativa(ruta)):
                self.assertNotIn('<style', despues, f'{_relativa(ruta)}: el <style> va antes del include')
        self.assertGreaterEqual(revisadas, 2, 'se esperaban al menos base.html y registration/login.html')


class GuardiaSinClasesPorPartesTests(SimpleTestCase):
    """G21: las clases de color se escriben completas; la herramienta no arma las que llegan por partes."""

    def test_los_patrones_reconocen_las_formas_armadas_y_no_las_completas(self):
        for armada in ('text-{{ tono }}-500', 'bg-red-{{ n }}', 'bg-${color}-100', "'text-' + color",
                       'border-t-{% if x %}', '{{ color }}-700'):
            with self.subTest(armada=armada):
                self.assertTrue(any(p.search(armada) for p in PATRONES_DE_CLASE_POR_PARTES))
        for completa in ('{% endif %}text-red-500', 'photo-${id}', 'class="bg-primary {{ extra }}"'):
            with self.subTest(completa=completa):
                self.assertFalse(any(p.search(completa) for p in PATRONES_DE_CLASE_POR_PARTES))

    def test_ninguna_plantilla_ni_index_js_arma_clases_de_color(self):
        revisadas = 0
        for ruta in [*_plantillas(), INDEX_JS]:
            texto = ruta.read_text(encoding='utf-8')
            revisadas += len(PATRON_CLASE_DE_COLOR.findall(texto))
            armadas = [c.group(0) for p in PATRONES_DE_CLASE_POR_PARTES for c in p.finditer(texto)]
            with self.subTest(archivo=_relativa(ruta)):
                self.assertEqual(armadas, [], f'{_relativa(ruta)}: escribe la clase completa')
        self.assertGreaterEqual(revisadas, MINIMO_CLASES_DE_COLOR, 'la guardia no estaría revisando nada')


# ---------------------------------------------------------------------------------------------------
# 08-05 · Estáticos con huella en producción (G22, decisión D5 = B)
#
# Con SEGURIDAD_PRODUCCION=True, `collectstatic` le pone a cada archivo un nombre con la huella de su
# contenido y `{% static %}` escribe ese nombre. Sin la variable (local y pruebas) no cambia nada.
# ---------------------------------------------------------------------------------------------------
PATRON_ESTATICO_EN_HTML = re.compile(r"""(?:src|href)=["'](?P<url>/static/[^"']+)["']""")
PATRON_ESTATICO_CON_HUELLA = re.compile(r'^/static/[\w./-]+\.[0-9a-f]{12}\.\w+$')
ALMACENAMIENTO_CON_HUELLA = 'django.contrib.staticfiles.storage.ManifestStaticFilesStorage'
MINIMO_PANTALLAS_CON_RUTA = 33    # además: acceso, panel, 404 y 500


class _PantallasDibujadas:
    """Recorre las pantallas de la aplicación; cada clase decide qué revisa en `_comprobar(url, estado)`."""

    def _comprobar_pantallas(self):
        cliente = crear_cliente()
        producto = crear_producto()
        items = [{'producto': producto}]
        pedido = crear_pedido(cliente=cliente, items=items, valor_venta=11_900)
        cotizacion = crear_cotizacion(cliente=cliente, items=items, valor_total=11_900)
        pago = crear_pago(pedido=pedido, monto=1_000)

        urls = [
            '/pedidos/nuevo/', '/pedidos/lista/', f'/pedidos/{pedido.pk}/', f'/pedido/duplicar/{pedido.pk}/',
            f'/pedido/editar/{pedido.pk}/', f'/pedido/eliminar/{pedido.pk}/', '/pedidos/trabajo-semanal/',
            '/pedidos/estadisticas/',
            '/clientes/lista/', '/clientes/nuevo/', f'/clientes/editar/{cliente.pk}/',
            f'/clientes/eliminar/{cliente.pk}/',
            '/cotizaciones/lista/', '/cotizaciones/nueva/', f'/cotizaciones/detalle/{cotizacion.pk}/',
            f'/cotizaciones/editar/{cotizacion.pk}/', f'/cotizaciones/eliminar/{cotizacion.pk}/',
            f'/cotizaciones/convertir/{cotizacion.pk}/',
            '/productos/lista/', '/productos/nuevo/', f'/productos/editar/{producto.pk}/',
            f'/productos/eliminar/{producto.pk}/', f'/productos/{producto.pk}/',
            '/base_datos/respaldar_bd/', '/base_datos/restaurar_bd/', '/base_datos/estadisticas_bd/',
            '/pagos/lista/', '/pagos/ingresar/', f'/pagos/ingresar/{pedido.pk}/', f'/pagos/detalle/{pago.pk}/',
            f'/pagos/editar/{pago.pk}/', f'/pagos/eliminar/{pago.pk}/', '/pagos/estadisticas/',
        ]
        with self.subTest(pantalla='acceso'):
            self._comprobar('/accounts/login/')
        self.client.force_login(crear_superusuario())
        for url in urls:
            with self.subTest(pantalla=url):
                self._comprobar(url)
        with self.subTest(pantalla='panel'):
            # La mantención diaria no corre aquí: la prueba solo dibuja.
            with mock.patch('pedidos.views.panel.mantencion_si_corresponde'):
                self._comprobar('/')
        with self.subTest(pantalla='404'):
            self._comprobar('/no-existe/', estado=404)
        with self.subTest(pantalla='500'):
            self.client.raise_request_exception = False
            with mock.patch('pedidos.views.pagos.Paginator', side_effect=RuntimeError('forzado por G22')):
                with self.assertLogs('django.request', 'ERROR'):
                    self._comprobar('/pagos/lista/', estado=500)
        self.assertGreaterEqual(len(urls), MINIMO_PANTALLAS_CON_RUTA, 'faltan pantallas por dibujar')


class GuardiaDeEstaticosConHuellaTests(_PantallasDibujadas, TestCase):
    """G22: con la configuración de producción, los estáticos propios salen con huella en toda pantalla."""

    def test_sin_la_variable_los_estaticos_no_cambian(self):
        # Nace en verde: fija que local y las pruebas sigan igual. Su mutación es sacar STORAGES del `if`.
        self.assertFalse(settings.SEGURIDAD_PRODUCCION)
        self.assertNotEqual(settings.STORAGES['staticfiles']['BACKEND'], ALMACENAMIENTO_CON_HUELLA)

    def test_las_pantallas_se_dibujan_y_piden_estaticos_con_huella(self):
        almacenamiento = valores(SEGURIDAD_PRODUCCION='True')['STORAGES']
        with tempfile.TemporaryDirectory() as temporal:
            (Path(temporal) / 'backups').mkdir()
            # BASE_DIR temporal: las pantallas de la base de datos nunca leen el backups/ real.
            with override_settings(STORAGES=almacenamiento, STATIC_ROOT=Path(temporal) / 'staticfiles',
                                   BASE_DIR=Path(temporal), DEBUG=False):
                call_command('collectstatic', interactive=False, verbosity=0)
                self._comprobar_pantallas()

    def _comprobar(self, url, estado=200, minimo=2):
        respuesta = self.client.get(url)
        self.assertEqual(respuesta.status_code, estado, url)
        estaticos = PATRON_ESTATICO_EN_HTML.findall(respuesta.content.decode('utf-8'))
        self.assertGreaterEqual(len(estaticos), minimo, f'{url}: no se encontraron estáticos')
        sin_huella = [e for e in estaticos if not PATRON_ESTATICO_CON_HUELLA.match(e)]
        self.assertEqual(sin_huella, [], f'{url}: estáticos sin huella')


# ---------------------------------------------------------------------------------------------------
# 08-06, parte A · Tipografías propias y `favicon.ico` (G24 a G26)
#
# Inter y Bebas Neue salen de `static/fonts/` y se declaran en `index.css`; ninguna pantalla las pide a
# Google. La hoja de Material Icons salió con la parte B (G32).
# ---------------------------------------------------------------------------------------------------
HOJAS_DE_ESTILO = BASE_DIR / 'static' / 'css'
INDEX_CSS = HOJAS_DE_ESTILO / 'index.css'
TIPOGRAFIAS = BASE_DIR / 'static' / 'fonts'
LICENCIAS_DE_TIPOGRAFIAS = ('OFL-Inter.txt', 'OFL-BebasNeue.txt')
# Familia declarada y peso que debe cubrir. Inter es un archivo variable: el rango hace que `font-black`
# (900) se siga dibujando con 700, como con la hoja de Google.
TIPOGRAFIAS_ESPERADAS = {'Inter': '400 700', 'Bebas Neue': '400'}
PATRON_FONT_FACE = re.compile(r'@font-face\s*\{(?P<cuerpo>[^}]*)\}')
PATRON_DECLARACION = re.compile(r'(?P<nombre>[\w-]+)\s*:\s*(?P<valor>[^;]+);')
PATRON_URL_DE_CSS = re.compile(r"""url\(\s*(['"]?)(?P<url>.*?)\1\s*\)""")


class GuardiaSinHojaDeTipografiasExternaTests(SimpleTestCase):
    """G24: ninguna plantilla pide las tipografías a Google."""

    def test_ninguna_plantilla_pide_la_hoja_css2(self):
        plantillas = _plantillas()
        self.assertGreaterEqual(len(plantillas), MINIMO_EXTENDS, 'la guardia no estaría revisando nada')
        culpables = [_relativa(ruta) for ruta in plantillas
                     if 'fonts.googleapis.com/css2' in ruta.read_text(encoding='utf-8')]
        self.assertEqual(culpables, [], 'las tipografías se sirven desde static/fonts/')


class GuardiaDeTipografiasPropiasTests(SimpleTestCase):
    """G25: las dos tipografías están declaradas, cada `url()` de las hojas existe y van sus licencias."""

    def test_index_css_declara_las_dos_tipografias(self):
        declaradas = {}
        for bloque in PATRON_FONT_FACE.finditer(INDEX_CSS.read_text(encoding='utf-8')):
            datos = {d.group('nombre'): d.group('valor').strip()
                     for d in PATRON_DECLARACION.finditer(bloque.group('cuerpo'))}
            declaradas[datos.get('font-family', '').strip('\'"')] = datos
        self.assertEqual(sorted(declaradas), sorted(TIPOGRAFIAS_ESPERADAS))
        for familia, peso in TIPOGRAFIAS_ESPERADAS.items():
            with self.subTest(familia=familia):
                self.assertEqual(declaradas[familia].get('font-weight'), peso)
                self.assertEqual(declaradas[familia].get('font-display'), 'swap')
                self.assertIn('.woff2', declaradas[familia].get('src', ''))

    def test_cada_url_de_las_hojas_de_estilo_existe(self):
        # Una url() rota hace fallar `collectstatic` en el servidor (ManifestStaticFilesStorage).
        revisadas = 0
        for hoja in sorted(HOJAS_DE_ESTILO.glob('*.css')):
            for coincidencia in PATRON_URL_DE_CSS.finditer(hoja.read_text(encoding='utf-8')):
                url = coincidencia.group('url')
                if url.startswith(('data:', '#')):
                    continue
                revisadas += 1
                with self.subTest(hoja=hoja.name, url=url):
                    destino = hoja.parent / url.split('?')[0].split('#')[0]
                    self.assertTrue(destino.is_file(), f'{hoja.name}: «{url}» no existe')
                    if destino.suffix == '.woff2':
                        self.assertEqual(destino.read_bytes()[:4], b'wOF2', f'{url}: no es woff2')
        self.assertGreaterEqual(revisadas, len(TIPOGRAFIAS_ESPERADAS), 'la guardia no estaría revisando nada')

    def test_estan_los_textos_de_las_licencias(self):
        for nombre in LICENCIAS_DE_TIPOGRAFIAS:
            with self.subTest(licencia=nombre):
                ruta = TIPOGRAFIAS / nombre
                self.assertTrue(ruta.is_file(), f'falta static/fonts/{nombre}')
                self.assertIn('SIL OPEN FONT LICENSE', ruta.read_text(encoding='utf-8'))


class GuardiaDeFaviconTests(SimpleTestCase):
    """G26: `/favicon.ico` responde sin sesión y sin consultar la base, redirigiendo al ícono SVG."""

    def test_redirige_al_svg_sin_sesion(self):
        for metodo in (self.client.get, self.client.head):
            with self.subTest(metodo=metodo.__name__):
                self.assertRedirects(metodo('/favicon.ico'), static('img/favicon.svg'),
                                     status_code=302, fetch_redirect_response=False)

    def test_rechaza_post(self):
        self.assertEqual(self.client.post('/favicon.ico').status_code, 405)


# ---------------------------------------------------------------------------------------------------
# 08-06, parte B · Íconos SVG propios (G27 a G32)
#
# Cada ícono es un archivo de `static/icons/` que la etiqueta `{% icono %}` escribe dentro de la página,
# en un <span aria-hidden="true">. Un control que solo tiene un ícono se nombra con `aria-label`.
# ---------------------------------------------------------------------------------------------------
ICONOS = BASE_DIR / 'static' / 'icons'
PLANTILLA_BASE = PLANTILLAS_GLOBALES / 'base.html'
MINIMO_ICONOS = 100           # se esperan 110 nombres distintos
MINIMO_CONTROLES_SOLO_ICONO = 23    # en plantillas (15-05: tres «ver» pasaron a un parcial); index.js arma otro
PATRON_BOTON_ICONO = re.compile(r"""\{%\s*include\s+'partials/_boton_icono\.html'(?P<argumentos>.*?)%\}""", re.DOTALL)
PATRON_ETIQUETA_LITERAL = re.compile(r"""(?<![\w-])etiqueta=(['"])(?!\1)""")
# Los dos nombres que llegan en una variable: `icono='…'` de los include y el nivel del disco (base_datos.py).
VARIABLES_DE_ICONO = {'icono', 'disco.icono'}
PATRON_ICONO_LITERAL = re.compile(r"""\{%\s*icono\s+(['"])(?P<nombre>[^'"]*)\1""")
PATRON_ICONO_VARIABLE = re.compile(r"""\{%\s*icono\s+(?!['"])(?P<variable>[\w.]+)""")
PATRON_ICONO_EN_INCLUDE = re.compile(r"""(?<![\w-])icono=(['"])(?P<nombre>[^'"]*)\1""")
PATRON_ICONO_JS = re.compile(r"""iconoHtml\(\s*(['"])(?P<nombre>[^'"]*)\1""")
PATRON_PLANTILLA_DE_ICONOS = re.compile(r'<template id="iconos-js">(?P<cuerpo>.*?)</template>', re.DOTALL)


class _LectorDeControles(HTMLParser):
    """Anota cada enlace o botón (atributos, si trae ícono, si trae texto) y cada ícono de la página."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.controles, self.iconos, self._abiertos = [], [], []

    def handle_starttag(self, etiqueta, atributos):
        atributos = dict(atributos)
        if etiqueta in ('a', 'button'):
            self._abiertos.append({'atributos': atributos, 'icono': False, 'texto': False})
        if 'data-icono' in atributos:
            self.iconos.append(atributos)
            for control in self._abiertos:
                control['icono'] = True
        if etiqueta == 'img' and atributos.get('alt'):
            for control in self._abiertos:
                control['texto'] = True

    def handle_endtag(self, etiqueta):
        if etiqueta in ('a', 'button') and self._abiertos:
            self.controles.append(self._abiertos.pop())

    def handle_data(self, datos):
        if datos.strip():
            for control in self._abiertos:
                control['texto'] = True

    def solo_icono(self):
        return [c for c in self.controles if c['icono'] and not c['texto']]


def _leer_controles(html):
    lector = _LectorDeControles()
    lector.feed(html)
    lector.close()
    return lector


def _plantilla_como_html(texto):
    """La fuente de una plantilla sin etiquetas de Django; cada `{% icono %}` queda como una marca."""
    texto = re.sub(r'\{%\s*comment\s*%\}.*?\{%\s*endcomment\s*%\}|\{#.*?#\}', ' ', texto, flags=re.DOTALL)
    texto = re.sub(r'\{%\s*icono\b.*?%\}', '<i data-icono="x"></i>', texto, flags=re.DOTALL)
    texto = re.sub(r'\{%.*?%\}', ' ', texto, flags=re.DOTALL)
    return re.sub(r'\{\{.*?\}\}', 'x', texto, flags=re.DOTALL)


def _nombres_de_iconos_usados():
    """{nombre: dónde se usa} en la etiqueta, en `icono=`, en base_datos.py y en index.js."""
    usados = {}
    for ruta in _plantillas():
        texto = ruta.read_text(encoding='utf-8')
        for patron in (PATRON_ICONO_LITERAL, PATRON_ICONO_EN_INCLUDE):
            for coincidencia in patron.finditer(texto):
                usados.setdefault(coincidencia.group('nombre'), _relativa(ruta))
    for nivel in base_datos.NIVELES.values():
        usados.setdefault(nivel['icono'], 'pedidos/base_datos.py')
    for coincidencia in PATRON_ICONO_JS.finditer(INDEX_JS.read_text(encoding='utf-8')):
        usados.setdefault(coincidencia.group('nombre'), 'static/js/index.js')
    return usados


class GuardiaSinTipografiaDeIconosTests(SimpleTestCase):
    """G27: no queda `material-icons` en plantillas, `static/js/` ni `static/css/`."""

    def test_no_queda_la_tipografia_de_iconos(self):
        archivos = [*_plantillas(), *sorted((BASE_DIR / 'static' / 'js').rglob('*.js')),
                    *sorted(HOJAS_DE_ESTILO.rglob('*.css'))]
        self.assertGreaterEqual(len(archivos), MINIMO_EXTENDS, 'la guardia no estaría revisando nada')
        culpables = [_relativa(ruta) for ruta in archivos
                     if 'material-icons' in ruta.read_text(encoding='utf-8').lower()]
        self.assertEqual(culpables, [], 'los íconos se escriben con {% icono %}')


class GuardiaDeNombresDeIconosTests(SimpleTestCase):
    """G28: cada nombre usado tiene su SVG, no sobra ningún SVG y nada se escapa de la revisión."""

    def test_cada_nombre_tiene_su_svg_y_no_sobra_ninguno(self):
        usados = _nombres_de_iconos_usados()
        self.assertGreaterEqual(len(usados), MINIMO_ICONOS, 'la guardia no estaría revisando nada')
        archivos = {ruta.stem for ruta in ICONOS.glob('*.svg')}
        sin_archivo = sorted(f'{nombre} ({usados[nombre]})' for nombre in set(usados) - archivos)
        self.assertEqual(sin_archivo, [], 'íconos sin archivo en static/icons/')
        self.assertEqual(sorted(archivos - set(usados)), [], 'archivos de static/icons/ que nadie usa')

    def test_los_nombres_en_variables_son_los_conocidos(self):
        variables = {c.group('variable') for ruta in _plantillas()
                     for c in PATRON_ICONO_VARIABLE.finditer(ruta.read_text(encoding='utf-8'))}
        self.assertEqual(variables - VARIABLES_DE_ICONO, set(),
                         'un nombre de ícono en otra variable no lo revisa G28: amplíala antes de usarlo')

    def test_los_iconos_de_index_js_estan_en_la_plantilla_de_base(self):
        usados = {c.group('nombre') for c in PATRON_ICONO_JS.finditer(INDEX_JS.read_text(encoding='utf-8'))}
        bloque = PATRON_PLANTILLA_DE_ICONOS.search(PLANTILLA_BASE.read_text(encoding='utf-8'))
        self.assertIsNotNone(bloque, 'base.html no tiene <template id="iconos-js">')
        ofrecidos = {c.group('nombre') for c in PATRON_ICONO_LITERAL.finditer(bloque.group('cuerpo'))}
        self.assertTrue(usados, 'index.js no usa iconoHtml(): la guardia no estaría revisando nada')
        self.assertEqual(usados - ofrecidos, set(), 'iconoHtml() no encontraría estos íconos')


class GuardiaDeContenidoDeIconosTests(SimpleTestCase):
    """G29: cada SVG es un dibujo de 24 × 24 con el color del texto y sin nada que ejecute o enlace."""

    def test_cada_svg_es_un_dibujo_seguro(self):
        archivos = sorted(ICONOS.glob('*.svg'))
        self.assertGreaterEqual(len(archivos), MINIMO_ICONOS, 'la guardia no estaría revisando nada')
        for ruta in archivos:
            with self.subTest(icono=ruta.name):
                texto = ruta.read_text(encoding='utf-8')
                self.assertNotIn('<!', texto, 'sin DOCTYPE, entidades ni comentarios')
                raiz = ElementTree.fromstring(texto)
                self.assertEqual(raiz.tag, '{http://www.w3.org/2000/svg}svg')
                self.assertEqual(raiz.get('viewBox'), '0 0 24 24')
                self.assertIn('currentColor', texto)
                for elemento in raiz.iter():
                    self.assertNotIn(elemento.tag.rsplit('}', 1)[-1], ('script', 'style', 'foreignObject'))
                    for atributo in elemento.attrib:
                        nombre = atributo.rsplit('}', 1)[-1].lower()
                        self.assertFalse(nombre in ('href', 'style') or nombre.startswith('on'),
                                         f'atributo «{nombre}»')

    def test_va_la_licencia(self):
        licencia = ICONOS / 'LICENSE-MaterialSymbols.txt'
        self.assertTrue(licencia.is_file(), 'falta static/icons/LICENSE-MaterialSymbols.txt')
        self.assertIn('Apache License', licencia.read_text(encoding='utf-8'))


class GuardiaDeLaEtiquetaIconoTests(SimpleTestCase):
    """G30: la etiqueta oculta el ícono a los lectores, rechaza nombres raros y no rompe la página."""

    REGISTRO = 'pedidos.templatetags.iconos'

    def _dibujar(self, argumentos, **contexto):
        motor = engines['django']
        return motor.from_string('{% load iconos %}{% icono ' + argumentos + ' %}').render(contexto)

    def test_escribe_el_dibujo_oculto_y_con_sus_clases(self):
        html = self._dibujar("'delete-outline' 'mr-2 text-lg'")
        self.assertRegex(html, r'^<span class="icono mr-2 text-lg" data-icono="delete-outline" '
                               r'aria-hidden="true"><svg\b.*</svg></span>$')

    def test_el_nombre_puede_venir_en_una_variable(self):
        self.assertIn('data-icono="toc-outline"', self._dibujar('icono', icono='toc-outline'))

    def test_con_etiqueta_es_una_imagen_con_nombre(self):
        # En una variable: Django da por seguro un texto escrito en la propia plantilla y no lo escapa.
        html = self._dibujar("'info-outline' etiqueta=texto", texto='Impuesto <19 %>')
        self.assertIn('role="img"', html)
        self.assertIn('aria-label="Impuesto &lt;19 %&gt;"', html)
        self.assertNotIn('aria-hidden', html)

    def test_con_titulo_y_estado(self):
        html = self._dibujar("'refresh-outline' 'hidden' titulo='Cargando' estado='procesando'")
        self.assertIn('title="Cargando"', html)
        self.assertIn('data-icono-procesando', html)
        self.assertIn('aria-hidden="true"', html)

    def test_un_nombre_raro_no_lee_nada_y_queda_registrado(self):
        for raro in ('../secreto', 'a/b', 'A', 'x.svg', '', 'delete-outline" onload="x'):
            with self.subTest(nombre=raro):
                with self.assertLogs(self.REGISTRO, 'ERROR'):
                    html = self._dibujar('nombre', nombre=raro)
                self.assertEqual(html, '<span class="icono" aria-hidden="true"></span>')

    def test_si_falta_el_archivo_no_rompe_la_pagina(self):
        with self.assertLogs(self.REGISTRO, 'ERROR'):
            html = self._dibujar("'no-existe-este-icono' 'mr-2'")
        self.assertEqual(html, '<span class="icono mr-2" data-icono="no-existe-este-icono" '
                               'aria-hidden="true"></span>')


class GuardiaDeNombresDeControlesTests(SimpleTestCase):
    """G31 (plantillas e index.js): un enlace o botón que solo tiene un ícono lleva `aria-label`."""

    def test_en_las_plantillas(self):
        total = 0
        for ruta in _plantillas():
            fuente = ruta.read_text(encoding='utf-8')
            controles = _leer_controles(_plantilla_como_html(fuente)).solo_icono()
            total += len(controles)
            sin_nombre = [c['atributos'].get('class', '')[:60] for c in controles
                          if not (c['atributos'].get('aria-label') or '').strip()]
            # 15-08: los botones de fila salen de la pieza, y su `etiqueta` es el `aria-label`.
            incluidos = PATRON_BOTON_ICONO.findall(fuente)
            total += len(incluidos)
            sin_nombre += [argumentos[:60] for argumentos in incluidos
                           if not PATRON_ETIQUETA_LITERAL.search(argumentos)]
            with self.subTest(plantilla=_relativa(ruta)):
                self.assertEqual(sin_nombre, [], f'{_relativa(ruta)}: controles sin aria-label')
        self.assertGreaterEqual(total, MINIMO_CONTROLES_SOLO_ICONO, 'la guardia no estaría revisando nada')

    def test_en_index_js(self):
        texto = INDEX_JS.read_text(encoding='utf-8')
        texto = re.sub(r'\$\{\s*iconoHtml\([^)]*\)\s*\}', '<i data-icono="x"></i>', texto)
        texto = re.sub(r'\$\{[^{}]*\}', 'x', texto)
        controles = [control for c in re.finditer(r'<(a|button)\b.*?</\1>', texto, re.DOTALL)
                     for control in _leer_controles(c.group(0)).solo_icono()]
        self.assertGreaterEqual(len(controles), 1, 'la guardia no estaría revisando nada')
        for control in controles:
            self.assertTrue((control['atributos'].get('aria-label') or '').strip(), control['atributos'])


class GuardiaDeControlesDibujadosTests(_PantallasDibujadas, TestCase):
    """G31 (pantallas dibujadas): controles con nombre y ningún ícono expuesto sin querer."""

    def test_cada_pantalla_nombra_sus_controles_y_oculta_sus_iconos(self):
        self.iconos_revisados = 0
        with tempfile.TemporaryDirectory() as temporal:
            (Path(temporal) / 'backups').mkdir()
            with override_settings(BASE_DIR=Path(temporal)):
                self._comprobar_pantallas()
                # Las pantallas con búsqueda activa muestran además «Limpiar búsqueda».
                for url in ('/pedidos/lista/?busqueda=a', '/cotizaciones/lista/?busqueda=a'):
                    with self.subTest(pantalla=url):
                        self._comprobar(url)
        self.assertGreaterEqual(self.iconos_revisados, 200, 'la guardia no estaría revisando nada')

    def _comprobar(self, url, estado=200):
        respuesta = self.client.get(url)
        self.assertEqual(respuesta.status_code, estado, url)
        lector = _leer_controles(respuesta.content.decode('utf-8'))
        self.iconos_revisados += len(lector.iconos)
        sin_nombre = [c['atributos'] for c in lector.solo_icono()
                      if not (c['atributos'].get('aria-label') or '').strip()]
        self.assertEqual(sin_nombre, [], f'{url}: controles sin aria-label')
        expuestos = [i for i in lector.iconos if i.get('aria-hidden') != 'true'
                     and not (i.get('role') == 'img' and i.get('aria-label'))]
        self.assertEqual(expuestos, [], f'{url}: íconos que un lector de pantalla leería')


class GuardiaSinOrigenesDeTipografiasTests(SimpleTestCase):
    """G32: ninguna plantilla nombra los orígenes de las tipografías de Google."""

    def test_ninguna_plantilla_los_nombra(self):
        plantillas = _plantillas()
        self.assertGreaterEqual(len(plantillas), MINIMO_EXTENDS, 'la guardia no estaría revisando nada')
        culpables = [_relativa(ruta) for ruta in plantillas
                     if re.search(r'fonts\.(googleapis|gstatic)\.com', ruta.read_text(encoding='utf-8'))]
        self.assertEqual(culpables, [], 'no se pide nada a Google')
