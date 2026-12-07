"""Guardias de la forma del paquete `pedidos.views` (07-01, RDA-015).

La 07-01 partió `pedidos/views.py` en un módulo por dominio sin cambiar el comportamiento. Estas
pruebas fijan la forma nueva para que no se degrade:

- cada ruta de la aplicación resuelve a una vista que vive en un módulo de `pedidos.views`;
- ningún módulo supera el tope de líneas (D3);
- `pedidos.views` exporta solo vistas (D1): un parche sobre un nombre que no es vista falla con
  `AttributeError` en vez de parchar una copia que nadie usa;
- el registrador se llama `pedidos.views` en todos los módulos que registran (D2);
- las dependencias van en una sola dirección: `comun` no importa hermanos y ningún módulo de dominio
  importa a otro.
"""
import ast
import importlib
import pkgutil
import types

from django.conf import settings
from django.test import SimpleTestCase
from django.urls import URLPattern, URLResolver, get_resolver

from pedidos import views

TOPE_DE_LINEAS = 450  # D3 de la 07-01, confirmado con el wc -l real de pedidos.py (420).
CARPETA = settings.BASE_DIR / 'pedidos' / 'views'


def modulos_del_paquete():
    return [importlib.import_module(f'pedidos.views.{nombre}')
            for _, nombre, _ in pkgutil.iter_modules(views.__path__)]


def vistas_de_las_rutas(patrones=None):
    """Las funciones de vista de las rutas de `pedidos/urls.py` (incluidas por el urlconf raíz)."""
    for patron in get_resolver().url_patterns if patrones is None else patrones:
        if isinstance(patron, URLResolver):
            yield from vistas_de_las_rutas(patron.url_patterns)
        elif isinstance(patron, URLPattern):
            modulo = getattr(patron.callback, '__module__', '')
            if modulo.startswith('pedidos.'):
                yield patron.callback


class FormaDelPaqueteTests(SimpleTestCase):
    def test_las_rutas_de_la_aplicacion_resuelven_a_un_modulo_de_vistas(self):
        vistas = list(vistas_de_las_rutas())
        self.assertTrue(vistas)
        for vista in vistas:
            with self.subTest(vista=vista.__name__):
                self.assertTrue(vista.__module__.startswith('pedidos.views.'), vista.__module__)
                self.assertIs(getattr(views, vista.__name__), vista)

    def test_los_manejadores_de_error_siguen_en_pedidos_views(self):
        raiz = importlib.import_module(settings.ROOT_URLCONF)
        for nombre in ('handler404', 'handler500'):
            with self.subTest(manejador=nombre):
                ruta = getattr(raiz, nombre)
                modulo, funcion = ruta.rsplit('.', 1)
                self.assertEqual(modulo, 'pedidos.views')
                self.assertTrue(callable(getattr(views, funcion)))

    def test_ningun_modulo_supera_el_tope_de_lineas(self):
        archivos = sorted(CARPETA.glob('*.py'))
        self.assertGreater(len(archivos), 1)
        for archivo in archivos:
            with self.subTest(archivo=archivo.name):
                lineas = len(archivo.read_text(encoding='utf-8').splitlines())
                self.assertLessEqual(lineas, TOPE_DE_LINEAS)


class ExportacionesTests(SimpleTestCase):
    """D1: `pedidos.views` exporta las vistas de las rutas y los dos manejadores de error, nada más."""

    def test_exporta_exactamente_las_vistas_de_las_rutas_y_los_manejadores(self):
        esperado = {vista.__name__ for vista in vistas_de_las_rutas()} | {'error_404', 'error_500'}
        self.assertEqual(set(views.__all__), esperado)

    def test_no_expone_nombres_publicos_fuera_de_all(self):
        publicos = {nombre for nombre, valor in vars(views).items()
                    if not nombre.startswith('_') and not isinstance(valor, types.ModuleType)}
        self.assertEqual(publicos, set(views.__all__))

    def test_los_nombres_que_las_pruebas_parchan_no_estan_en_el_paquete(self):
        for nombre in ('registrar_evento', 'generar_respaldo_mysql', 'restaurar_bd_mysql', 'Paginator',
                       'ClienteForm', 'mantencion_si_corresponde', 'settings', 'logger'):
            with self.subTest(nombre=nombre):
                self.assertFalse(hasattr(views, nombre))


class RegistradorYDependenciasTests(SimpleTestCase):
    def test_el_registrador_de_cada_modulo_se_llama_pedidos_views(self):
        con_logger = [m for m in modulos_del_paquete() if hasattr(m, 'logger')]
        self.assertTrue(con_logger)
        for modulo in con_logger:
            with self.subTest(modulo=modulo.__name__):
                self.assertEqual(modulo.logger.name, 'pedidos.views')

    def test_las_dependencias_entre_modulos_van_en_una_sola_direccion(self):
        for archivo in sorted(CARPETA.glob('*.py')):
            if archivo.name == '__init__.py':
                continue
            arbol = ast.parse(archivo.read_text(encoding='utf-8'))
            hermanos = {nodo.module for nodo in ast.walk(arbol)
                        if isinstance(nodo, ast.ImportFrom) and nodo.level == 1}
            with self.subTest(archivo=archivo.name):
                if archivo.name == 'comun.py':
                    self.assertEqual(hermanos, set())
                else:
                    self.assertLessEqual(hermanos, {'comun'})
