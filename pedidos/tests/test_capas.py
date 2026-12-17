"""Guardias de la capa de servicios y selectores (07-02, RDA-015; D1 y D7).

Fijan la forma nueva para que no se degrade, igual que `test_modulos_vistas.py` con las vistas:

- `services/` y `selectors/` no reexportan nada desde `__init__.py` (un parche sobre un nombre mal
  apuntado falla con `AttributeError` en vez de parchar una copia que nadie usa);
- ningún módulo supera el tope de 450 líneas (D3 de la 07-01);
- ningún servicio recibe la petición, ni importa `redirect`, `render`, `messages`, `HttpRequest` ni
  `logging` (D7, reglas 1, 2 y 5); los selectores tampoco registran;
- los selectores solo leen (D7, regla 7);
- las dependencias van en un solo sentido (D7, regla 6);
- las fronteras transaccionales vigentes (tabla E2 de la iteración) se conservan: el `atomic` y el
  evento dentro, sin captura dentro del bloque y sin `except Exception` en los servicios;
- las vistas ya movidas no abren transacciones ni registran eventos;
- (bloque F, AUD-02-015) ningún servicio usa `float`: la cantidad se convierte con `a_decimal`, y las dos
  lecturas que arman el JSON del JavaScript son las únicas con `float(item.cantidad)`.

Se amplía en cada paso de la 07-02 con el módulo que se mueve.

Modelos por dominio (07-03, D1 a D7; guardias 1 a 8 de su sección «Guardias»):

- **`models/__init__.py` es la excepción declarada** a «`__init__.py` sin reexportar» de `services/` y
  `selectors/`: Django importa solo el paquete `pedidos.models` y registra únicamente las clases que ese
  `__init__.py` deja a la vista (`django/apps/config.py`, `import_models`), así que un modelo que no se
  reexporta desaparece sin error. Por eso reexporta los diez modelos y define `__all__` (D2);
- todo modelo definido en un módulo está en `__all__` y Django lo registra: los tres conjuntos son el mismo;
- los módulos no forman ciclos y solo importan a los hermanos de la tabla `DEPENDENCIAS_DE_MODELOS`;
- ningún módulo supera el tope de 450 líneas, `__init__.py` incluido;
- ningún módulo usa un nombre global sin definir (un método movido sin su importación tiene el mismo código
  y pasa cualquier comparación de texto; falla con `NameError` recién al ejecutarse);
- `pedidos/models.py` ya no existe: `pedidos.models` es un paquete;
- nadie importa un submódulo de los modelos desde fuera: la única puerta es el paquete (D2);
- los modelos no importan capas superiores (`views`, `services`, `selectors`, `forms`, `utils`...).
"""
import ast
import builtins
import importlib
import inspect
import symtable

from django.apps import apps
from django.conf import settings
from django.test import SimpleTestCase

TOPE_DE_LINEAS = 450
RAIZ = settings.BASE_DIR / 'pedidos'
SERVICIOS = RAIZ / 'services'
SELECTORES = RAIZ / 'selectors'
MODELOS = RAIZ / 'models'

# 07-03, D1 y E2: los seis módulos de modelos y de qué hermanos puede importar cada uno (nombres relativos al
# paquete). Es un árbol: `pagos → pedidos → clientes y productos` y `cotizaciones → clientes y productos`.
DEPENDENCIAS_DE_MODELOS = {
    'clientes': set(),
    'productos': set(),
    'registros': set(),
    'pedidos': {'clientes', 'productos'},
    'pagos': {'pedidos'},
    'cotizaciones': {'clientes', 'productos'},
}
# Los diez modelos de la aplicación (07-03, D1). Un modelo nuevo se agrega aquí al crearlo.
NOMBRES_DE_MODELOS = {'Cliente', 'Producto', 'Pedido', 'ItemPedido', 'Pago', 'SecuenciaFolio', 'Cotizacion',
                      'ItemCotizacion', 'HistorialBD', 'RegistroEvento'}
# Carpetas donde nadie puede importar un submódulo de los modelos (guardia 7).
CARPETAS_DE_CODIGO = (RAIZ, settings.BASE_DIR / 'PedidosApp', settings.BASE_DIR / 'scripts')

# D7, regla 6: de qué hermanos puede importar cada módulo (nombres relativos al paquete).
DEPENDENCIAS_DE_SERVICIOS = {
    'items': set(),
    'pagos': set(),
    'pedidos': {'items', 'pagos'},
    'cotizaciones': {'items', 'pagos'},
}
SELECTORES_PERMITIDOS_A_SERVICIOS = {'pedidos'}
DEPENDENCIAS_DE_SELECTORES = {
    'pedidos': set(), 'panel': set(), 'trabajo_semanal': set(), 'respaldos': set(),
    'estadisticas': {'pedidos'},
    'clientes': set(),   # 07-04 (P3 A): la lista de clientes
}

ESCRITURAS_DEL_ORM = {'save', 'create', 'delete', 'update', 'bulk_create', 'bulk_update',
                      'get_or_create', 'update_or_create'}

# Tabla E2: función de servicio -> (bloques `atomic`, ¿evento dentro del bloque?, `select_for_update`).
# El segundo valor: True = el evento va dentro del bloque; False = la función no registra evento;
# 'fuera' = registra un evento y no tiene bloque (`cambiar_estado_pedido`, como la vista de antes).
FRONTERAS = {
    ('pedidos', 'crear_pedido'): (1, True, 0),
    ('pedidos', 'editar_pedido'): (1, True, 0),
    ('pedidos', 'eliminar_pedido'): (1, True, 0),
    ('pedidos', 'duplicar_pedido'): (1, True, 0),
    ('pedidos', 'cambiar_estado_pedido'): (0, 'fuera', 0),
    ('cotizaciones', 'crear_cotizacion'): (1, False, 0),
    ('cotizaciones', 'editar_cotizacion'): (1, False, 0),
    ('cotizaciones', 'convertir_cotizacion'): (1, True, 1),
    ('pagos', 'registrar_pago'): (1, True, 0),
    ('pagos', 'modificar_pago'): (1, True, 0),
    ('pagos', 'eliminar_pago'): (1, True, 0),
}

# (módulo de la vista, vista) que ya delegan en un servicio: no abren transacciones ni registran eventos.
VISTAS_MOVIDAS = [
    ('pedidos.views.pedidos', 'crear_pedido'),
    ('pedidos.views.pedidos', 'editar_pedido'),
    ('pedidos.views.pedidos', 'eliminar_pedido'),
    ('pedidos.views.pedidos', 'duplicar_pedido'),
    ('pedidos.views.pedidos', 'cambiar_estado_pedido'),
    ('pedidos.views.cotizaciones', 'crear_cotizacion'),
    ('pedidos.views.cotizaciones', 'editar_cotizacion'),
    ('pedidos.views.cotizaciones', 'convertir_a_pedido'),
    ('pedidos.views.pagos', 'ingresar_pago'),
    ('pedidos.views.pagos', 'editar_pago'),
    ('pedidos.views.pagos', 'eliminar_pago'),
]


def arbol(archivo):
    return ast.parse(archivo.read_text(encoding='utf-8'))


def archivos(carpeta):
    return sorted(a for a in carpeta.glob('*.py') if a.name != '__init__.py')


def importaciones(arbol_):
    """Módulos que importa el árbol: (nivel, módulo, nombres)."""
    for nodo in ast.walk(arbol_):
        if isinstance(nodo, ast.ImportFrom):
            yield nodo.level, nodo.module or '', [a.name for a in nodo.names]
        elif isinstance(nodo, ast.Import):
            for a in nodo.names:
                yield 0, a.name, []


def es_atomic(nodo):
    return isinstance(nodo, ast.With) and any('atomic' in ast.dump(i.context_expr) for i in nodo.items)


def llamadas(nodo, nombre):
    return [n for n in ast.walk(nodo) if isinstance(n, ast.Call)
            and (getattr(n.func, 'id', '') == nombre or getattr(n.func, 'attr', '') == nombre)]


class FormaDeLosPaquetesTests(SimpleTestCase):
    def test_los_init_no_definen_ni_reexportan_nombres(self):
        for carpeta in (SERVICIOS, SELECTORES):
            with self.subTest(carpeta=carpeta.name):
                cuerpo = arbol(carpeta / '__init__.py').body
                solo_docstring = all(isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant) for n in cuerpo)
                self.assertTrue(solo_docstring, 'el __init__.py solo puede llevar su docstring (D1)')

    def test_ningun_modulo_supera_el_tope_de_lineas(self):
        for carpeta in (SERVICIOS, SELECTORES):
            for archivo in sorted(carpeta.glob('*.py')):
                with self.subTest(archivo=f'{carpeta.name}/{archivo.name}'):
                    lineas = len(archivo.read_text(encoding='utf-8').splitlines())
                    self.assertLessEqual(lineas, TOPE_DE_LINEAS)


class ServiciosSinProtocoloHttpTests(SimpleTestCase):
    NOMBRES_PROHIBIDOS = {'redirect', 'render', 'messages', 'HttpRequest', 'logging'}

    def test_ningun_servicio_recibe_la_peticion(self):
        for archivo in archivos(SERVICIOS):
            for nodo in arbol(archivo).body:
                if isinstance(nodo, ast.FunctionDef):
                    with self.subTest(funcion=f'{archivo.stem}.{nodo.name}'):
                        parametros = {a.arg for a in nodo.args.args + nodo.args.kwonlyargs}
                        self.assertNotIn('request', parametros)

    def test_los_servicios_no_importan_protocolo_http_ni_registro(self):
        for archivo in archivos(SERVICIOS):
            nombres = set()
            for _, modulo, importados in importaciones(arbol(archivo)):
                nombres.update(importados)
                nombres.add(modulo.split('.')[-1])
            with self.subTest(archivo=archivo.name):
                self.assertEqual(nombres & self.NOMBRES_PROHIBIDOS, set())

    def test_los_selectores_no_registran(self):
        for archivo in archivos(SELECTORES):
            nombres = set()
            for _, modulo, importados in importaciones(arbol(archivo)):
                nombres.update(importados)
                nombres.add(modulo.split('.')[-1])
            with self.subTest(archivo=archivo.name):
                self.assertNotIn('logging', nombres)


class SelectoresSoloLeenTests(SimpleTestCase):
    def test_ningun_selector_escribe(self):
        for archivo in archivos(SELECTORES):
            escrituras = [n.lineno for n in ast.walk(arbol(archivo)) if isinstance(n, ast.Call)
                          and getattr(n.func, 'attr', '') in ESCRITURAS_DEL_ORM]
            with self.subTest(archivo=archivo.name):
                self.assertEqual(escrituras, [])


def hermanos_importados(archivo):
    """Módulos hermanos que importa `archivo`: `from .pagos import x` y también `from . import pagos`."""
    hermanos = set()
    for nivel, modulo, nombres in importaciones(arbol(archivo)):
        if nivel == 1:
            hermanos.update([modulo.split('.')[0]] if modulo else nombres)
    return hermanos


class DependenciasTests(SimpleTestCase):
    def test_los_servicios_importan_solo_los_hermanos_permitidos(self):
        for archivo in archivos(SERVICIOS):
            with self.subTest(archivo=archivo.name):
                permitidos = DEPENDENCIAS_DE_SERVICIOS.get(archivo.stem)
                self.assertIsNotNone(permitidos, f'{archivo.name} no está en la tabla de dependencias (D7)')
                self.assertLessEqual(hermanos_importados(archivo) & set(DEPENDENCIAS_DE_SERVICIOS), permitidos)

    def test_los_servicios_solo_importan_selectores_permitidos(self):
        for archivo in archivos(SERVICIOS):
            with self.subTest(archivo=archivo.name):
                usados = set()
                for nivel, modulo, importados in importaciones(arbol(archivo)):
                    if nivel == 2 and modulo == 'selectors':
                        usados.update(importados)
                    elif nivel == 2 and modulo.startswith('selectors.'):
                        usados.add(modulo.split('.', 1)[1])
                self.assertLessEqual(usados, SELECTORES_PERMITIDOS_A_SERVICIOS)

    def test_los_selectores_no_importan_servicios_ni_vistas(self):
        for archivo in archivos(SELECTORES):
            with self.subTest(archivo=archivo.name):
                destinos = {modulo.split('.')[0] for nivel, modulo, _ in importaciones(arbol(archivo)) if nivel == 2}
                self.assertEqual(destinos & {'services', 'views'}, set())
                permitidos = DEPENDENCIAS_DE_SELECTORES.get(archivo.stem)
                self.assertIsNotNone(permitidos, f'{archivo.name} no está en la tabla de dependencias (D7)')
                self.assertLessEqual(hermanos_importados(archivo) & set(DEPENDENCIAS_DE_SELECTORES), permitidos)

    def test_los_servicios_no_importan_vistas(self):
        for archivo in archivos(SERVICIOS):
            with self.subTest(archivo=archivo.name):
                destinos = {modulo.split('.')[0] for nivel, modulo, _ in importaciones(arbol(archivo)) if nivel == 2}
                self.assertNotIn('views', destinos)


class FronterasTransaccionalesTests(SimpleTestCase):
    """La tabla E2 de la 07-02: el bloque y el evento donde estaban."""

    def funcion(self, modulo, nombre):
        for nodo in arbol(SERVICIOS / f'{modulo}.py').body:
            if isinstance(nodo, ast.FunctionDef) and nodo.name == nombre:
                return nodo
        self.fail(f'no existe services/{modulo}.py::{nombre}')

    def test_cada_servicio_conserva_su_frontera(self):
        for (modulo, nombre), (bloques, evento_dentro, bloqueos) in FRONTERAS.items():
            with self.subTest(servicio=f'{modulo}.{nombre}'):
                funcion = self.funcion(modulo, nombre)
                atomics = [n for n in ast.walk(funcion) if es_atomic(n)]
                self.assertEqual(len(atomics), bloques)
                eventos = llamadas(funcion, 'registrar_evento')
                if evento_dentro is True:
                    self.assertEqual(len(eventos), 1)
                    self.assertTrue(any(eventos[0] in list(ast.walk(a)) for a in atomics),
                                    'el evento debe escribirse dentro del bloque (on_commit)')
                elif evento_dentro == 'fuera':
                    self.assertEqual(len(eventos), 1)
                    self.assertFalse(any(eventos[0] in list(ast.walk(a)) for a in atomics))
                else:
                    self.assertEqual(eventos, [], 'esta operación nunca dejó evento (RDA-008)')
                self.assertEqual(len(llamadas(funcion, 'select_for_update')), bloqueos)
                self.assertEqual([n for n in ast.walk(funcion) if isinstance(n, ast.Try)], [],
                                 'la captura va fuera del bloque, en la vista (AGENTS.md, 8.3)')

    def test_ningun_servicio_captura_excepciones_amplias(self):
        for archivo in archivos(SERVICIOS):
            amplias = [n.lineno for n in ast.walk(arbol(archivo)) if isinstance(n, ast.ExceptHandler)
                       and (n.type is None or ast.unparse(n.type) in ('Exception', 'BaseException'))]
            with self.subTest(archivo=archivo.name):
                self.assertEqual(amplias, [])


class ItemsTests(SimpleTestCase):
    """Guardia 8 de la 07-02: `ERRORES_DE_ITEM` vive en `services/items.py` y las vistas importan esa tupla."""

    def test_las_vistas_capturan_la_tupla_del_servicio(self):
        from pedidos.services import items
        for modulo in ('pedidos.views.pedidos', 'pedidos.views.cotizaciones'):
            with self.subTest(modulo=modulo):
                self.assertIs(importlib.import_module(modulo).ERRORES_DE_ITEM, items.ERRORES_DE_ITEM)

    def test_las_vistas_ya_no_leen_ni_crean_items_por_su_cuenta(self):
        for modulo in ('pedidos.views.pedidos', 'pedidos.views.cotizaciones'):
            fuente = inspect.getsource(importlib.import_module(modulo))
            with self.subTest(modulo=modulo):
                self.assertNotIn('json.loads', fuente)
                self.assertNotIn("item['producto_id']", fuente)
                self.assertNotIn("float(item['cantidad'])", fuente)


class LecturasTests(SimpleTestCase):
    """Bloque D de la 07-02: las lecturas viven en `selectors/` y `consultas.py` ya no existe (D2 y D3)."""

    def test_consultas_py_ya_no_existe(self):
        import importlib.util
        self.assertFalse((RAIZ / 'consultas.py').exists())
        self.assertIsNone(importlib.util.find_spec('pedidos.consultas'))

    def test_con_saldos_vive_en_el_selector_de_pedidos(self):
        from pedidos.selectors import pedidos
        self.assertEqual(pedidos.con_saldos.__module__, 'pedidos.selectors.pedidos')

    def test_las_vistas_de_lectura_no_arman_consultas_ni_importan_modelos(self):
        for nombre in ('panel', 'estadisticas', 'trabajo_semanal'):
            arbol_ = arbol(RAIZ / 'views' / f'{nombre}.py')
            modelos = [n for n in ast.walk(arbol_) if isinstance(n, ast.ImportFrom) and n.level == 2
                       and n.module == 'models']
            llamadas_orm = [n.lineno for n in ast.walk(arbol_) if isinstance(n, ast.Call)
                            and getattr(n.func, 'attr', '') in ('aggregate', 'annotate', 'filter', 'exclude')]
            with self.subTest(vista=nombre):
                self.assertEqual(modelos, [], 'la vista de lectura no importa modelos: usa su selector')
                self.assertEqual(llamadas_orm, [])

    def test_lista_pedidos_no_arma_su_consulta(self):
        fuente = inspect.getsource(importlib.import_module('pedidos.views.pedidos').lista_pedidos)
        for texto in ('.aggregate(', '.annotate(', '.filter(', '.order_by(', 'select_related'):
            with self.subTest(texto=texto):
                self.assertNotIn(texto, fuente)

    def test_lista_clientes_no_arma_su_consulta(self):
        # 07-04, P3 A: la consulta de la lista de clientes vive en `selectors/clientes.py`.
        fuente = inspect.getsource(importlib.import_module('pedidos.views.clientes').lista_clientes)
        for texto in ('.aggregate(', '.annotate(', '.filter(', '.order_by(', 'select_related', 'Count(', 'Q('):
            with self.subTest(texto=texto):
                self.assertNotIn(texto, fuente)
        selector = importlib.import_module('pedidos.selectors.clientes')
        self.assertEqual(selector.clientes_de_la_lista.__module__, 'pedidos.selectors.clientes')

    def test_la_lista_de_respaldos_vive_en_el_selector_y_la_vista_conserva_lo_que_las_pruebas_parchan(self):
        from pedidos.selectors import respaldos as selector
        vista = importlib.import_module('pedidos.views.respaldos')
        self.assertEqual(selector.filas_de_respaldos.__module__, 'pedidos.selectors.respaldos')
        for nombre in ('filas_de_respaldos', '_origenes_de_respaldos', '_texto_de_rotacion'):
            with self.subTest(nombre=nombre):
                self.assertNotIn(f'def {nombre}', inspect.getsource(vista))
        # Los 29 parches de `views.respaldos` (07-01) apuntan a estos nombres: tienen que seguir ahí.
        for nombre in ('listar_respaldos', 'registrar_evento', 'generar_respaldo_mysql', 'restaurar_bd_mysql',
                       'TOPE_VOLCADO_BYTES', 'TEXTO_VOLCADO_INVALIDO', 'TEXTO_CONFIRMACION', 'FileSystemStorage'):
            with self.subTest(parcheado=nombre):
                self.assertTrue(hasattr(vista, nombre))


class VistasDeEscrituraTests(SimpleTestCase):
    """Guardia 7 de la 07-02: las tres vistas de escritura no importan `transaction` ni `registrar_evento`."""

    def test_los_modulos_de_pedidos_cotizaciones_y_pagos_no_abren_transacciones_ni_registran_eventos(self):
        for nombre in ('pedidos', 'cotizaciones', 'pagos'):
            archivo = RAIZ / 'views' / f'{nombre}.py'
            arbol_ = arbol(archivo)
            importados = set()
            for _, modulo, nombres in importaciones(arbol_):
                importados.update(nombres)
                importados.add(modulo.split('.')[-1])
            with self.subTest(modulo=nombre):
                self.assertNotIn('transaction', importados)
                self.assertNotIn('registrar_evento', importados)
                self.assertEqual([n.lineno for n in ast.walk(arbol_) if es_atomic(n)], [])
                self.assertEqual(llamadas(arbol_, 'registrar_evento'), [])


# Guardia 9 (bloque F, AUD-02-015): las dos únicas lecturas que siguen usando `float(` sobre una cantidad.
# Arman el JSON que lee el JavaScript de la interfaz (`'cantidad': float(item.cantidad)`): no escriben nada.
LECTURAS_CON_FLOAT_PERMITIDAS = {
    'pedidos': "float(item.cantidad)",
    'cotizaciones': "float(item.cantidad)",
}


def usos_de_float(arbol_):
    """Los usos del nombre `float` que convierten algo: `float(...)`, `map(float, ...)`, `parse_float=float`.

    No cuenta `isinstance(x, float)`: preguntar por el tipo no convierte nada (`a_decimal` lo necesita para
    distinguir el número que manda el navegador del texto que mandan las pruebas).
    """
    de_isinstance = {id(a) for n in ast.walk(arbol_) if isinstance(n, ast.Call)
                     and getattr(n.func, 'id', '') == 'isinstance' for a in ast.walk(n)}
    return [n for n in ast.walk(arbol_) if isinstance(n, ast.Name) and n.id == 'float'
            and id(n) not in de_isinstance]


def lecturas_de_cantidad(arbol_):
    """Los diccionarios `{'cantidad': <valor>}` del árbol: (línea, texto del valor)."""
    return [(n.lineno, ast.unparse(valor)) for n in ast.walk(arbol_) if isinstance(n, ast.Dict)
            for clave, valor in zip(n.keys, n.values)
            if isinstance(clave, ast.Constant) and clave.value == 'cantidad']


class CantidadesSinFloatTests(SimpleTestCase):
    """Guardia 9 de la 07-02 (bloque F): ninguna cantidad que se guarda pasa por `float`."""

    def test_ningun_servicio_usa_float(self):
        # Cualquier uso del nombre `float` en `services/`, no solo en `items.py`: hoy no hay otro y ninguno
        # tiene por qué haberlo (los montos son enteros y las cantidades, `Decimal`; AGENTS.md, regla 13).
        for archivo in archivos(SERVICIOS):
            with self.subTest(archivo=archivo.name):
                self.assertEqual([n.lineno for n in usos_de_float(arbol(archivo))], [],
                                 'una cantidad se convierte con `a_decimal`, nunca con `float`')

    def test_las_dos_lecturas_con_float_siguen_existiendo_y_son_las_unicas_de_las_vistas_de_items(self):
        for modulo, esperado in LECTURAS_CON_FLOAT_PERMITIDAS.items():
            arbol_ = arbol(RAIZ / 'views' / f'{modulo}.py')
            with self.subTest(vista=modulo):
                self.assertEqual([texto for _, texto in lecturas_de_cantidad(arbol_)], [esperado])
                # Un solo `float` en todo el módulo, y es esa lectura: la vista no convierte nada que se guarde.
                self.assertEqual(len(usos_de_float(arbol_)), 1)


class VistasMovidasTests(SimpleTestCase):
    def test_las_vistas_movidas_no_abren_transacciones_ni_registran_eventos(self):
        for modulo, nombre in VISTAS_MOVIDAS:
            with self.subTest(vista=f'{modulo}.{nombre}'):
                fuente = inspect.getsource(getattr(importlib.import_module(modulo), nombre))
                self.assertNotIn('transaction', fuente)
                self.assertNotIn('registrar_evento', fuente)
                self.assertNotIn('select_for_update', fuente)


# --- Modelos por dominio (07-03, D1 a D7): guardias 1 a 8 ---------------------------------------------------

def modulos_de_modelos(caso):
    """Los archivos de `pedidos/models/` sin su `__init__.py`, por nombre de módulo.

    Falla si la carpeta no existe o si los módulos no son los seis de D1: sin esa comprobación, un `glob` sobre una
    carpeta inexistente da una lista vacía y todas las guardias de abajo pasarían sin mirar nada.
    """
    caso.assertTrue(MODELOS.is_dir(), 'pedidos/models/ no existe (07-03, D1)')
    modulos = {archivo.stem: archivo for archivo in archivos(MODELOS)}
    caso.assertEqual(set(modulos), set(DEPENDENCIAS_DE_MODELOS), 'los módulos de modelos son los seis de D1')
    return modulos


def es_un_modelo(clase):
    """¿La clase hereda de `models.Model`? (los diez modelos lo escriben así)."""
    return any(ast.unparse(base) == 'models.Model' for base in clase.bases)


def nombres_globales_sin_definir(modulo):
    """Nombres que el código del módulo usa como globales y que ni el módulo ni el lenguaje definen.

    `symtable` sigue cada función, método y clase anidada: un `Sum` o un `timezone` que quedó sin importar aparece
    aquí aunque el método tenga el mismo texto y el mismo hash que antes de moverlo (07-03, E6).
    """
    faltan = set()

    def recorrer(tabla):
        for simbolo in tabla.get_symbols():
            nombre = simbolo.get_name()
            if (simbolo.is_global() and simbolo.is_referenced()
                    and not hasattr(modulo, nombre) and not hasattr(builtins, nombre)):
                faltan.add(nombre)
        for hija in tabla.get_children():
            recorrer(hija)

    recorrer(symtable.symtable(inspect.getsource(modulo), modulo.__file__, 'exec'))
    return faltan


def importa_un_submodulo_de_los_modelos(arbol_):
    """Las importaciones del árbol que entran por un submódulo de los modelos y no por el paquete.

    Cubre `from .models.clientes import X`, `from ..models.clientes import X`, `from pedidos.models.clientes import X`,
    `from .models import clientes` e `import pedidos.models.clientes`. `from .models import Cliente` es la forma buena.
    """
    encontradas = []
    for nodo in ast.walk(arbol_):
        if isinstance(nodo, ast.ImportFrom):
            partes = (nodo.module or '').split('.')
            if partes[:1] == ['models']:
                resto = partes[1:]
            elif partes[:2] == ['pedidos', 'models']:
                resto = partes[2:]
            else:
                continue
            if resto or any(alias.name in DEPENDENCIAS_DE_MODELOS for alias in nodo.names):
                encontradas.append(nodo.lineno)
        elif isinstance(nodo, ast.Import):
            if any(alias.name.startswith('pedidos.models.') for alias in nodo.names):
                encontradas.append(nodo.lineno)
    return encontradas


def ciclo_entre_modulos(grafo):
    """Un ciclo del grafo `{módulo: {hermanos que importa}}` como lista de nombres, o `None` si es un árbol."""
    def buscar(nombre, camino):
        if nombre in camino:
            return camino[camino.index(nombre):] + [nombre]
        for vecino in sorted(grafo.get(nombre, ())):
            ciclo = buscar(vecino, camino + [nombre])
            if ciclo:
                return ciclo
        return None

    for nombre in sorted(grafo):
        ciclo = buscar(nombre, [])
        if ciclo:
            return ciclo
    return None


class PaqueteDeModelosTests(SimpleTestCase):
    """Guardias 1, 2 y 6 de la 07-03: el paquete reexporta y es la única puerta; `models.py` ya no existe."""

    def test_el_init_reexporta_y_declara_su_excepcion(self):
        # Guardia 1: excepción declarada a «`__init__.py` sin reexportar» de services/ y selectors/ (D2).
        modulos_de_modelos(self)
        arbol_ = arbol(MODELOS / '__init__.py')
        docstring = ast.get_docstring(arbol_)
        self.assertIsNotNone(docstring, 'el __init__.py de los modelos explica por qué reexporta')
        self.assertIn('reexporta', docstring)
        asignaciones = [n for n in arbol_.body if isinstance(n, ast.Assign)
                        and any(isinstance(t, ast.Name) and t.id == '__all__' for t in n.targets)]
        self.assertEqual(len(asignaciones), 1, 'el __init__.py define __all__')
        self.assertEqual([n.name for n in arbol_.body if isinstance(n, (ast.ClassDef, ast.FunctionDef))], [],
                         'el __init__.py reexporta, no define clases ni funciones')

    def test_todo_modelo_definido_esta_exportado_y_registrado(self):
        # Guardia 2: Django registra solo lo que el __init__.py importa (07-03, E4); sin esta guardia, un modelo
        # fuera de él desaparece sin error.
        modulos = modulos_de_modelos(self)
        definidos = {clase.name for archivo in modulos.values() for clase in arbol(archivo).body
                     if isinstance(clase, ast.ClassDef) and es_un_modelo(clase)}
        paquete = importlib.import_module('pedidos.models')
        exportados = set(paquete.__all__)
        registrados = {modelo.__name__ for modelo in apps.get_app_config('pedidos').get_models()}
        self.assertEqual(definidos, NOMBRES_DE_MODELOS, 'los diez modelos de D1, y solo esos')
        self.assertEqual(definidos, exportados, 'todo modelo definido va en __all__')
        self.assertEqual(definidos, registrados, 'todo modelo definido lo registra Django')
        for nombre in sorted(exportados):
            with self.subTest(modelo=nombre):
                modulo = getattr(paquete, nombre).__module__
                self.assertIn(modulo.removeprefix('pedidos.models.'), set(DEPENDENCIAS_DE_MODELOS))
                self.assertTrue(modulo.startswith('pedidos.models.'))

    def test_pedidos_models_ya_no_es_un_archivo(self):
        # Guardia 6, como la de `consultas.py` en la 07-02.
        import importlib.util
        self.assertFalse((RAIZ / 'models.py').exists())
        self.assertTrue(hasattr(importlib.import_module('pedidos.models'), '__path__'), 'pedidos.models es un paquete')
        self.assertIsNotNone(importlib.util.find_spec('pedidos.models').submodule_search_locations)


class DependenciasDeModelosTests(SimpleTestCase):
    """Guardias 3, 4, 5 y 8 de la 07-03: la forma de los módulos de modelos."""

    def test_los_modulos_forman_un_arbol_y_solo_importan_los_hermanos_permitidos(self):
        # Guardia 3 (tabla E2).
        modulos = modulos_de_modelos(self)
        grafo = {nombre: hermanos_importados(archivo) & set(DEPENDENCIAS_DE_MODELOS)
                 for nombre, archivo in modulos.items()}
        for nombre, importados in grafo.items():
            with self.subTest(modulo=nombre):
                self.assertLessEqual(importados, DEPENDENCIAS_DE_MODELOS[nombre])
        self.assertIsNone(ciclo_entre_modulos(grafo), 'no hay ciclos entre los módulos de modelos')

    def test_ningun_modulo_de_modelos_supera_el_tope_de_lineas(self):
        # Guardia 4: mismo criterio que views/, services/ y selectors/, `__init__.py` incluido.
        modulos_de_modelos(self)
        for archivo in sorted(MODELOS.glob('*.py')):
            with self.subTest(archivo=f'models/{archivo.name}'):
                self.assertLessEqual(len(archivo.read_text(encoding='utf-8').splitlines()), TOPE_DE_LINEAS)

    def test_ningun_modulo_usa_un_nombre_global_sin_definir(self):
        # Guardia 5 (agregada por la redacción, aviso 3): lo que el volcado de métodos no ve.
        for nombre in modulos_de_modelos(self):
            with self.subTest(modulo=nombre):
                modulo = importlib.import_module(f'pedidos.models.{nombre}')
                self.assertEqual(nombres_globales_sin_definir(modulo), set(),
                                 'un nombre usado y nunca importado falla con NameError al ejecutarse')

    def test_los_modelos_no_importan_capas_superiores(self):
        # Guardia 8: solo Django, la biblioteca estándar, `..validadores` y los hermanos.
        for nombre, archivo in modulos_de_modelos(self).items():
            destinos = set()
            for nivel, modulo, importados in importaciones(arbol(archivo)):
                if nivel >= 2:
                    destinos.update([modulo.split('.')[0]] if modulo else importados)
                elif nivel == 0 and modulo.split('.')[0] == 'pedidos':
                    destinos.add(modulo)
            with self.subTest(modulo=nombre):
                self.assertLessEqual(destinos, {'validadores'},
                                     'los modelos no importan views, services, selectors, forms ni utils')


class NadieImportaUnSubmoduloDeLosModelosTests(SimpleTestCase):
    """Guardia 7 de la 07-03: el paquete es la única puerta (D2)."""

    def test_ningun_archivo_importa_un_submodulo_de_los_modelos(self):
        modulos_de_modelos(self)
        archivos_de_codigo = sorted(a for carpeta in CARPETAS_DE_CODIGO if carpeta.is_dir() for a in carpeta.rglob('*.py')
                                    if MODELOS not in a.parents)
        self.assertGreater(len(archivos_de_codigo), 100, 'la guardia recorre el código de la aplicación')
        for archivo in archivos_de_codigo:
            encontradas = importa_un_submodulo_de_los_modelos(arbol(archivo))
            with self.subTest(archivo=str(archivo.relative_to(settings.BASE_DIR))):
                self.assertEqual(encontradas, [], 'importa un submódulo de pedidos.models: usa `from .models import X`')
