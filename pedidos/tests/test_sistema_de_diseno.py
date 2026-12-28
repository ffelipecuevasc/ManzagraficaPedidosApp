"""15-01 · Sistema de diseño: tokens, foco, borde de campos, movimiento reducido y aviso de descuento.

Los valores son los de `DESIGN.md`, sección 2.4. La suite nunca ejecuta Node: lee los archivos como texto.
"""
import re
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase

from pedidos import base_datos

BASE_DIR = Path(settings.BASE_DIR)
CSS_COMPILADO = BASE_DIR / 'static' / 'css' / 'tailwind.css'
INDEX_CSS = BASE_DIR / 'static' / 'css' / 'index.css'
INDEX_JS = BASE_DIR / 'static' / 'js' / 'index.js'
CONFIGURACION_TAILWIND = BASE_DIR / 'tailwind.config.js'

# Token: (claro, oscuro).
TOKENS = {
    'fondo': ('#F9FAFB', '#0A0A0A'),
    'tarjeta': ('#FFFFFF', '#171717'),
    'elevada': ('#F1F5F9', '#1F1F1F'),
    'linea': ('#E2E8F0', '#262626'),
    'control': ('#64748B', '#737373'),
    'texto': ('#0F172A', '#F1F5F9'),
    'apoyo': ('#475569', '#94A3B8'),
    'acento': ('#854D0E', '#FBBF24'),
    'foco': ('#0F172A', '#FBBF24'),
    'marca': ('#FBBF24', '#FBBF24'),
    'critico': ('#B91C1C', '#F87171'),
    'critico-fondo': ('#FEF2F2', '#2A1414'),
    'critico-borde': ('#FECACA', '#4C1D1D'),
    'urgente': ('#854D0E', '#FBBF24'),
    'urgente-fondo': ('#FEFCE8', '#29210F'),
    'urgente-borde': ('#FDE68A', '#4D3A0B'),
    'normal': ('#047857', '#34D399'),
    'normal-fondo': ('#ECFDF5', '#0F231C'),
    'normal-borde': ('#A7F3D0', '#14432F'),
    'agendar': ('#6D28D9', '#A78BFA'),
    'agendar-fondo': ('#F5F3FF', '#1E1930'),
    'agendar-borde': ('#DDD6FE', '#3B2F66'),
    'info': ('#1D4ED8', '#60A5FA'),
    'info-fondo': ('#EFF6FF', '#131F33'),
    'info-borde': ('#BFDBFE', '#1E3A66'),
}
COLORES_CON_SIGNIFICADO = ('critico', 'urgente', 'normal', 'agendar', 'info')

# Nombre en el tema: valor. Tipografía (DESIGN.md 3.1), radios y sombra (sección 4).
TAMANOS = {
    'titulo-pagina': '2.75rem', 'titulo-pagina-movil': '2.25rem',
    'titulo-zona': '1.75rem', 'titulo-zona-movil': '1.625rem',
    'cifra-principal': '4rem', 'cifra-principal-mayor': '4.5rem',
    'cifra-secundaria': '2.25rem', 'cifra-secundaria-mayor': '3rem',
    'titulo-tarjeta': '1.125rem', 'cuerpo': '0.875rem', 'campo': '1rem',
    'leyenda': '0.75rem', 'leyenda-mayor': '0.8125rem',
}
RADIOS = {'campo': '0.5rem', 'tarjeta': '0.75rem', 'completo': '9999px'}
SOMBRA = 'suave'


def _canales(hexadecimal):
    return ' '.join(str(int(hexadecimal[i:i + 2], 16)) for i in (1, 3, 5))


def _sin_comentarios(texto):
    return re.sub(r'/\*.*?\*/', '', texto, flags=re.DOTALL)


def _reglas(css):
    """[(selectores, declaraciones)] de cada regla sin llaves dentro."""
    reglas = []
    for selector, cuerpo in re.findall(r'([^{}]+)\{([^{}]*)\}', _sin_comentarios(css)):
        selectores = [' '.join(s.split()) for s in selector.split(',')]
        declaraciones = {}
        for declaracion in cuerpo.split(';'):
            nombre, separador, valor = declaracion.partition(':')
            if separador:
                declaraciones[nombre.strip()] = ' '.join(valor.split())
        reglas.append((selectores, declaraciones))
    return reglas


class TokensEnElCssCompiladoTests(SimpleTestCase):
    def _variables(self, selector):
        css = _sin_comentarios(CSS_COMPILADO.read_text(encoding='utf-8'))
        variables = {}
        for cuerpo in re.findall(rf'(?:^|(?<=[{{}}])){selector}\{{([^{{}}]*)\}}', css):
            for nombre, valor in re.findall(r'--([\w-]+):\s*([^;]+)', cuerpo):
                variables[nombre] = valor.strip()
        return variables

    def _comprobar_modo(self, selector, indice):
        variables = self._variables(selector)
        for token, valores in TOKENS.items():
            with self.subTest(token=token):
                valor = variables.get(token, '')
                alias = re.fullmatch(r'var\(--([\w-]+)\)', valor)
                if alias:
                    valor = variables.get(alias.group(1), '')
                self.assertEqual(valor, _canales(valores[indice]), f'--{token} en {selector}')

    def test_los_tokens_existen_en_claro(self):
        self._comprobar_modo(':root', 0)

    def test_los_tokens_existen_en_oscuro(self):
        self._comprobar_modo(r'\.dark', 1)

    def test_la_sombra_es_suave_en_claro_y_no_existe_en_oscuro(self):
        self.assertRegex(self._variables(':root').get('sombra-suave', ''),
                         r'^0 1px 2px rgba\(15,\s*23,\s*42,\s*0?\.06\)$')
        self.assertEqual(self._variables(r'\.dark').get('sombra-suave'), '0 0 #0000')


class FocoYMovimientoEnElCssCompiladoTests(SimpleTestCase):
    def _css(self):
        return _sin_comentarios(CSS_COMPILADO.read_text(encoding='utf-8'))

    def test_el_foco_es_un_contorno_de_2px_separado_2px_con_el_token(self):
        self.assertRegex(
            self._css(),
            r'(?<![\w\\-]):focus-visible\{outline:2px solid rgb\(var\(--foco\)\)\s*!important;'
            r'outline-offset:2px\s*!important\}')

    def test_con_movimiento_reducido_no_hay_transiciones_ni_giros(self):
        bloque = re.search(r'@media \(prefers-reduced-motion:\s*reduce\)\{\*[^{}]*\{(?P<cuerpo>[^{}]*)\}',
                           self._css())
        self.assertIsNotNone(bloque, 'falta la regla global de movimiento reducido')
        cuerpo = bloque.group('cuerpo')
        for declaracion in (r'transition:none\s*!important', r'animation-duration:0?\.01ms\s*!important',
                            r'animation-delay:0s\s*!important', r'animation-iteration-count:1\s*!important',
                            r'scroll-behavior:auto\s*!important'):
            with self.subTest(declaracion=declaracion):
                self.assertRegex(cuerpo, declaracion)


class ClasesDePythonEnElCssCompiladoTests(SimpleTestCase):
    def test_las_clases_de_base_datos_estan_compiladas(self):
        css = CSS_COMPILADO.read_text(encoding='utf-8')
        clases = {clase for nivel in base_datos.NIVELES.values()
                  for clave in ('insignia', 'relleno') for clase in nivel[clave].split()}
        clases |= {'fill-control'}  # sin nivel
        # Con los tokens cada color es una sola clase para los dos modos: 2 de insignia y 1 de relleno por nivel.
        self.assertGreaterEqual(len(clases), 10, 'no se estaría revisando nada')
        for clase in sorted(clases):
            selector = '.' + re.sub(r'([:/])', r'\\\1', clase)
            with self.subTest(clase=clase):
                self.assertRegex(css, re.escape(selector) + r'(?![\w\\/-])')


class TemaDeTailwindTests(SimpleTestCase):
    def setUp(self):
        self.configuracion = CONFIGURACION_TAILWIND.read_text(encoding='utf-8')

    def test_cada_color_del_tema_sale_de_su_variable(self):
        for token in TOKENS:
            with self.subTest(token=token):
                self.assertIn(f"'rgb(var(--{token}) / <alpha-value>)'", self.configuracion)
        for significado in COLORES_CON_SIGNIFICADO:
            with self.subTest(significado=significado):
                self.assertRegex(
                    self.configuracion,
                    rf"{significado}: \{{\s*DEFAULT: 'rgb\(var\(--{significado}\) / <alpha-value>\)',\s*"
                    rf"fondo: 'rgb\(var\(--{significado}-fondo\) / <alpha-value>\)',\s*"
                    rf"borde: 'rgb\(var\(--{significado}-borde\) / <alpha-value>\)',?\s*\}}")

    def test_la_escala_los_radios_y_la_sombra_tienen_nombre(self):
        for nombre, valor in {**TAMANOS, **RADIOS}.items():
            with self.subTest(nombre=nombre):
                self.assertRegex(self.configuracion, rf"'?{nombre}'?: '{re.escape(valor)}'")
        self.assertIn(f"{SOMBRA}: 'var(--sombra-{SOMBRA})'", self.configuracion)

    def test_ningun_tamano_ni_sombra_se_llama_como_un_color(self):
        # `text-X` sirve para color y para tamaño, y `shadow-X` para color y para sombra.
        colores = {token.split('-')[0] for token in TOKENS}
        self.assertEqual(colores & (set(TAMANOS) | {SOMBRA}), set())


class BordeYFocoDeLosCamposTests(SimpleTestCase):
    CAMPOS = re.compile(r'input|(?<![\w-])select(?![\w-])|textarea|\.custom-input|\.form-control|'
                        r'\.select2-selection--single|\.select2-search__field|\.note-editor')

    def setUp(self):
        self.reglas = _reglas(INDEX_CSS.read_text(encoding='utf-8'))

    def test_todo_borde_de_campo_usa_el_token_control(self):
        revisados = 0
        for selectores, declaraciones in self.reglas:
            if not any(self.CAMPOS.search(s) for s in selectores):
                continue
            for propiedad in ('border', 'border-color'):
                if propiedad in declaraciones:
                    revisados += 1
                    with self.subTest(selector=selectores[0], propiedad=propiedad):
                        self.assertIn('var(--control)', declaraciones[propiedad])
        self.assertGreaterEqual(revisados, 10, 'no se estaría revisando nada')

    def test_los_campos_que_faltaban_tambien_usan_control(self):
        con_control = {s for selectores, d in self.reglas for s in selectores
                       if 'var(--control)' in d.get('border', '') + d.get('border-color', '')}
        for selector in ('form input[type="text"]', '.dark form input[type="text"]', 'input[type="search"]',
                         'input[type="file"]', '.dark input[type="file"]',
                         'input[type="checkbox"]:not(:checked)', '.note-editor.note-frame',
                         '.select2-container--default .select2-selection--single'):
            with self.subTest(selector=selector):
                self.assertIn(selector, con_control)

    def test_index_css_no_quita_el_contorno_del_foco(self):
        for selectores, declaraciones in self.reglas:
            if any(':focus' in s for s in selectores):
                with self.subTest(selector=selectores[0]):
                    self.assertNotIn(declaraciones.get('outline', '').split(' ')[0], ('none', '0'))

    def test_un_campo_enfocado_no_muestra_la_sombra_del_complemento(self):
        for elemento in ('input:focus', 'select:focus', 'textarea:focus'):
            with self.subTest(elemento=elemento):
                self.assertTrue(any(elemento in selectores and d.get('box-shadow') == 'none !important'
                                    for selectores, d in self.reglas))

    def test_el_foco_del_editor_se_dibuja_en_su_marco(self):
        # El marco tiene `overflow: hidden` y recorta el contorno global del área de texto.
        marco = '.note-editor.note-frame:has(.note-editable:focus-visible)'
        reglas = [d for selectores, d in self.reglas if marco in selectores]
        self.assertTrue(reglas, 'el foco del editor de texto queda recortado y no se ve')
        self.assertEqual(reglas[0].get('outline'), '2px solid rgb(var(--foco))')
        self.assertEqual(reglas[0].get('outline-offset'), '2px')

    def test_la_opcion_resaltada_de_select2_usa_el_token_de_foco(self):
        reglas = [d for selectores, d in self.reglas
                  if any('.select2-results__option--highlighted' in s for s in selectores)]
        self.assertTrue(reglas, 'sin regla, en modo claro se ve el azul de la librería')
        for declaraciones in reglas:
            self.assertIn('var(--foco)', declaraciones.get('background-color', ''))


class AvisoDeDescuentoTests(SimpleTestCase):
    def test_index_js_no_tiene_amber(self):
        self.assertNotIn('amber', INDEX_JS.read_text(encoding='utf-8'))

    def test_el_aviso_usa_el_token_urgente_y_la_clase_esta_compilada(self):
        self.assertRegex(INDEX_JS.read_text(encoding='utf-8'), r"aviso\.className = '[^']*(?<![\w-])text-urgente[ ']")
        self.assertRegex(CSS_COMPILADO.read_text(encoding='utf-8'),
                         r'\.text-urgente\{[^}]*color:rgb\(var\(--urgente\)')
