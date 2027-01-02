"""15-02, etapa A · Navegación adaptable: menú lateral, barra del celular, enlace activo y cierre de sesión.

La suite no ejecuta JavaScript: aquí se fija el marcado que `index.js` necesita y se lee el script como
texto. Abrir, cerrar, el foco y el desplazamiento se comprueban en el navegador (bitácora 15-02).
"""
import re
import tempfile
from pathlib import Path
from unittest import mock

from django.conf import settings
from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from .factorias import crear_superusuario
from .test_parciales import MENU, SUPERUSUARIO, dibujar, enlaces_activos, texto

BASE_DIR = Path(settings.BASE_DIR)
INDEX_JS = BASE_DIR / 'static' / 'js' / 'index.js'
CSS_COMPILADO = BASE_DIR / 'static' / 'css' / 'tailwind.css'

ALTO_DE_ENLACE = 'min-h-[44px]'
ANCHO_MAXIMO = 'max-w-[1440px]'


def clases(etiqueta):
    encontrado = re.search(r'\bclass="([^"]*)"', etiqueta)
    return encontrado.group(1).split() if encontrado else []


def menu_principal(html):
    """El <nav aria-label="Principal"> completo, o un texto vacío."""
    encontrado = re.search(r'<nav\b[^>]*aria-label="Principal"[^>]*>(.*?)</nav>', html, re.S)
    return encontrado.group(1) if encontrado else ''


def etiqueta_con_id(html, identificador):
    """La etiqueta de apertura que lleva ese `id`, o un texto vacío."""
    encontrado = re.search(rf'<[a-z]+\b[^>]*\bid="{identificador}"[^>]*>', html)
    return encontrado.group(0) if encontrado else ''


class MenuPrincipalTests(SimpleTestCase):
    def test_conserva_las_rutas_los_textos_y_el_orden(self):
        html = dibujar('base.html', usuario=SUPERUSUARIO)
        enlaces = [(href, texto(contenido))
                   for href, contenido in re.findall(r'<a\s[^>]*href="([^"]+)"[^>]*>(.*?)</a>', html, re.S)]
        del_menu = [(reverse(nombre), enlace) for nombre, (_, enlace) in MENU.items()]
        self.assertEqual([par for par in enlaces if par in del_menu], del_menu)

    def test_el_menu_es_una_navegacion_con_nombre_y_trae_sus_17_enlaces(self):
        menu = menu_principal(dibujar('base.html', usuario=SUPERUSUARIO))
        self.assertEqual(len(re.findall(r'<a\s', menu)), len(MENU))

    def test_cada_enlace_y_cada_acordeon_miden_al_menos_44_px(self):
        menu = menu_principal(dibujar('base.html', usuario=SUPERUSUARIO))
        controles = re.findall(r'<(?:a|button)\b[^>]*>', menu)
        self.assertEqual(len(controles), len(MENU) + 6)
        for control in controles:
            with self.subTest(control=control[:90]):
                self.assertIn(ALTO_DE_ENLACE, clases(control))

    def test_cada_acordeon_declara_que_controla_y_que_parte_cerrado(self):
        html = dibujar('base.html', usuario=SUPERUSUARIO)
        botones = re.findall(r'<button\b[^>]*\bclass="btn-accordion\b[^>]*>', html)
        self.assertEqual(len(botones), 6)
        for boton in botones:
            with self.subTest(boton=boton[:90]):
                destino = re.search(r'data-target="#([\w-]+)"', boton).group(1)
                self.assertIn(f'aria-controls="{destino}"', boton)
                self.assertIn('aria-expanded="false"', boton)
                self.assertIn(f'<div id="{destino}" class="accordion-content', html)

    def test_el_enlace_activo_no_pinta_amarillo_sobre_amarillo_palido(self):
        # El contraste se mide en el navegador; aquí se fija que el texto use el token `texto`.
        for nombre in ('dashboard', 'lista_pedidos'):
            with self.subTest(ruta=nombre):
                activo = re.search(r'<a\s[^>]*aria-current="page"[^>]*>', dibujar('base.html', nombre))
                self.assertIsNotNone(activo, f'{nombre}: no hay enlace activo')
                self.assertIn('text-texto', clases(activo.group(0)))
                self.assertIn('bg-urgente-fondo', clases(activo.group(0)))


class EnlaceActivoEnPantallasTests(TestCase):
    """Cada pantalla del menú responde 200 y marca un solo enlace con `aria-current="page"`."""

    def setUp(self):
        self.client.force_login(crear_superusuario())
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        (Path(temporal.name) / 'backups').mkdir()
        # Las pantallas de la base de datos nunca leen el backups/ real.
        ajuste = override_settings(BASE_DIR=Path(temporal.name))
        ajuste.enable()
        self.addCleanup(ajuste.disable)

    def test_cada_pantalla_del_menu_marca_un_solo_enlace(self):
        for nombre, (acordeon, enlace) in MENU.items():
            with self.subTest(ruta=nombre):
                with mock.patch('pedidos.views.panel.mantencion_si_corresponde'):
                    respuesta = self.client.get(reverse(nombre))
                self.assertEqual(respuesta.status_code, 200)
                html = respuesta.content.decode()
                self.assertEqual(html.count('aria-current="page"'), 1)
                activos = enlaces_activos(html)
                self.assertEqual(len(activos), 1)
                self.assertEqual(activos[0][0], acordeon)
                self.assertTrue(activos[0][1].endswith(enlace), activos[0][1])


class BarraDelCelularTests(SimpleTestCase):
    def setUp(self):
        self.html = dibujar('base.html')

    def test_el_boton_que_abre_el_menu(self):
        boton = etiqueta_con_id(self.html, 'btn-abrir-menu')
        for atributo in ('type="button"', 'aria-label="Abrir el menú"', 'aria-controls="menu-lateral"',
                         'aria-expanded="false"'):
            with self.subTest(atributo=atributo):
                self.assertIn(atributo, boton)

    def test_el_boton_que_cierra_el_menu(self):
        boton = etiqueta_con_id(self.html, 'btn-cerrar-menu')
        self.assertIn('type="button"', boton)
        self.assertIn('aria-label="Cerrar el menú"', boton)
        self.assertIn('lg:hidden', clases(boton))

    def test_la_barra_mide_64_px_y_solo_se_ve_bajo_1024_px(self):
        barra = clases(etiqueta_con_id(self.html, 'barra-movil'))
        self.assertIn('h-16', barra)
        self.assertIn('lg:hidden', barra)

    def test_el_menu_parte_oculto_en_el_celular_y_fijo_desde_1024_px(self):
        menu = clases(etiqueta_con_id(self.html, 'menu-lateral'))
        for clase in ('hidden', 'lg:flex', 'w-64'):
            with self.subTest(clase=clase):
                self.assertIn(clase, menu)

    def test_hay_un_fondo_oscurecido_y_oculto(self):
        fondo = clases(etiqueta_con_id(self.html, 'fondo-menu'))
        self.assertIn('hidden', fondo)
        self.assertIn('lg:hidden', fondo)

    def test_la_barra_y_el_contenido_se_marcan_para_quedar_inertes(self):
        for identificador in ('barra-movil', 'contenido'):
            with self.subTest(id=identificador):
                self.assertIn('data-fuera-del-menu', etiqueta_con_id(self.html, identificador))


class ContenidoTests(SimpleTestCase):
    """DESIGN.md 4: márgenes de 16, 24 y 32 px y ancho máximo de 1440 px."""

    def test_los_margenes_y_el_ancho_maximo(self):
        html = dibujar('base.html', messages=[])
        principal = clases(etiqueta_con_id(html, 'contenido'))
        for clase in ('p-4', 'md:p-6', 'lg:p-8', 'min-w-0'):
            with self.subTest(clase=clase):
                self.assertIn(clase, principal)
        self.assertNotIn('ml-64', principal)
        envoltura = re.search(r'<main\b[^>]*>\s*(<div\b[^>]*>)', html)
        self.assertIsNotNone(envoltura, 'el contenido no tiene su envoltura')
        for clase in (ANCHO_MAXIMO, 'mx-auto'):
            with self.subTest(clase=clase):
                self.assertIn(clase, clases(envoltura.group(1)))


class CerrarSesionTests(SimpleTestCase):
    def test_es_un_formulario_post_con_un_boton_de_icono_con_nombre(self):
        html = dibujar('base.html', usuario=User(username='probador'))
        formulario = re.search(rf'<form action="{reverse("logout")}" method="post"[^>]*>(.*?)</form>', html, re.S)
        self.assertIsNotNone(formulario)
        cuerpo = formulario.group(1)
        self.assertIn('name="csrfmiddlewaretoken"', cuerpo)
        boton = re.search(r'<button\b[^>]*>', cuerpo).group(0)
        self.assertIn('type="submit"', boton)
        self.assertIn('aria-label="Cerrar sesión"', boton)
        self.assertIn('data-icono="logout"', cuerpo)
        self.assertEqual(texto(re.sub(r'<svg\b.*?</svg>', '', cuerpo, flags=re.S)), '')


class ScriptDelMenuTests(SimpleTestCase):
    def setUp(self):
        self.codigo = INDEX_JS.read_text(encoding='utf-8')

    def test_la_seccion_se_abre_con_el_enlace_de_la_pagina_actual(self):
        self.assertIn('.accordion-content a[aria-current="page"]', self.codigo)
        self.assertNotIn('a.text-primary', self.codigo)
        self.assertIn("setAttribute('aria-expanded'", self.codigo)

    def test_no_deja_avisos_propios_en_la_consola(self):
        for llamada in ('console.log(', 'console.warn('):
            with self.subTest(llamada=llamada):
                self.assertNotIn(llamada, self.codigo)

    def test_el_menu_usa_inert_escape_y_el_corte_de_1024_px(self):
        for fragmento in ('.inert = ', "'Escape'", "matchMedia('(min-width: 1024px)')",
                          "getElementById('menu-lateral')", '[data-fuera-del-menu]'):
            with self.subTest(fragmento=fragmento):
                self.assertIn(fragmento, self.codigo)


class ClasesCompiladasTests(SimpleTestCase):
    """Las clases nuevas solo existen si se compilaron los estilos (`scripts/compilar_css.py`)."""

    CLASES = (ALTO_DE_ENLACE, ANCHO_MAXIMO, 'lg:flex', 'lg:static', 'lg:p-8', 'md:p-6', 'bg-urgente-fondo',
              'text-texto', 'text-apoyo', 'border-linea')

    def test_las_clases_del_menu_estan_en_el_css_compilado(self):
        css = CSS_COMPILADO.read_text(encoding='utf-8')
        for clase in self.CLASES:
            selector = '.' + re.sub(r'([:/\[\]])', r'\\\1', clase)
            with self.subTest(clase=clase):
                self.assertRegex(css, re.escape(selector) + r'(?![\w\\/-])')
