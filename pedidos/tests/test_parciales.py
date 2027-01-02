"""Parciales de plantilla (08-03): pruebas de caracterización y regresiones de la paginación.

Las pruebas C1 a C7 fijan **cómo se ve hoy** cada pieza que la 08-03 saca de `base.html`, de `login.html`
y de los listados. Se escribieron **antes** de mover nada, contra el código de entonces, y deben seguir en
verde después de cada parcial: si una cae, el parcial cambió lo que el navegador recibe.

Las pruebas R1 a R3 (decisión D6 = B) piden que los enlaces de página codifiquen la búsqueda. Se escribieron
en rojo (el marcado de pedidos, productos y cotizaciones no la codificaba) y pasan al llegar `_paginacion`.

Las que dibujan la base o el acceso no usan base de datos: arman la petición con `RequestFactory`, le ponen
la ruta resuelta (de ahí sale el enlace activo del menú) y un usuario sin guardar.
"""
import re
from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import User
from django.contrib.messages.storage.base import Message
from django.template.loader import render_to_string
from django.test import Client, RequestFactory, SimpleTestCase, TestCase
from django.urls import resolve, reverse

from .factorias import (
    crear_cliente, crear_cotizacion, crear_pago, crear_pedido, crear_producto, crear_superusuario, crear_usuario,
)

# nombre de la ruta -> (acordeón que la contiene o None, texto del enlace). Son los 17 enlaces del menú.
MENU = {
    'dashboard': (None, 'Panel de Control'),
    'estadisticas_pedidos': ('menu-pedidos', 'Estadísticas Pedidos'),
    'lista_pedidos': ('menu-pedidos', 'Listado Pedidos'),
    'crear_pedido': ('menu-pedidos', 'Nuevo Pedido'),
    'trabajo_semanal': ('menu-pedidos', 'Trabajo Semanal'),
    'estadisticas_pagos': ('menu-pagos', 'Estadísticas Pagos'),
    'lista_pagos': ('menu-pagos', 'Listado Pagos'),
    'ingresar_pago_general': ('menu-pagos', 'Nuevo Pago'),
    'lista_cotizaciones': ('menu-cotizaciones', 'Listado Cotizaciones'),
    'crear_cotizacion': ('menu-cotizaciones', 'Nueva Cotización'),
    'lista_productos': ('menu-productos', 'Listado Productos'),
    'crear_producto': ('menu-productos', 'Nuevo Producto'),
    'lista_clientes': ('menu-clientes', 'Directorio Clientes'),
    'crear_cliente': ('menu-clientes', 'Agregar Cliente'),
    'estadisticas_bd': ('menu-configuracion', 'Estadísticas BD'),
    'respaldar_bd': ('menu-configuracion', 'Respaldar BD'),
    'restaurar_bd': ('menu-configuracion', 'Restaurar BD'),
}

# Recursos del <head>, en el orden de hoy (copiado de la salida del código de la 08-02, no deducido).
# 08-05: sale el compilador de internet y entra la hoja compilada, al final, donde quedaban sus estilos.
# 08-06, parte A: sale la hoja de las tipografías (las declara index.css).
# 08-06, parte B: salen la hoja de Material Icons y los dos preconnect (los íconos son SVG propios).
# 08-07: ni la base ni el acceso piden librerías; cada formulario pide las suyas (G37, test_librerias.py).
HEAD_BASE = HEAD_ACCESO = ['/static/img/favicon.svg', '/static/css/index.css', '/static/css/tailwind.css']
# 08-08: el acceso suma su script del doble envío, que antes iba escrito en la plantilla.
SCRIPTS_BASE = ['/static/js/index.js']
SCRIPTS_ACCESO = [*SCRIPTS_BASE, '/static/js/acceso.js']


# El menú completo es el de un superusuario (09-01). Sin guardar: no usa base de datos.
SUPERUSUARIO = User(username='probador', is_superuser=True)


def dibujar(plantilla, nombre_ruta='lista_pedidos', usuario=None, **contexto):
    """Dibuja una plantilla completa como la dibujaría una vista: con `request`, `user` y token CSRF."""
    ruta = reverse(nombre_ruta) if nombre_ruta else '/pedidos/1/'
    peticion = RequestFactory().get(ruta)
    peticion.resolver_match = resolve(ruta)
    peticion.user = usuario or User(username='probador')
    return render_to_string(plantilla, contexto, request=peticion)


def texto(html):
    """El texto visible aproximado: sin etiquetas y con los espacios colapsados."""
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', html)).strip()


def recursos_del_head(html):
    cabeza = re.search(r'<head>(.*?)</head>', html, re.S).group(1)
    return re.findall(r'<(?:link|script)\b[^>]*?\b(?:href|src)="([^"]+)"', cabeza)


def scripts_del_cuerpo(html):
    cuerpo = html.split('</head>', 1)[1]
    return re.findall(r'<script\b[^>]*?\bsrc="([^"]+)"', cuerpo)


def enlaces_activos(html):
    """Enlaces `<a>` del menú que llevan `aria-current="page"` (lo que lee `index.js`) y su acordeón."""
    contenedores = [(m.start(), m.group(1)) for m in re.finditer(r'<div id="(menu-[a-z]+)" class="accordion-content', html)]
    activos = []
    for m in re.finditer(r'<a\s[^>]*aria-current="page"[^>]*>(.*?)</a>', html, re.S):
        anteriores = [nombre for inicio, nombre in contenedores if inicio < m.start()]
        # El panel de control va antes de todos los acordeones; los demás, dentro del último que se abrió antes.
        acordeon = anteriores[-1] if anteriores else None
        activos.append((acordeon, texto(m.group(1))))
    return activos


def enlaces_de_pagina(html):
    """Los `href` que empiezan con `?page=`, con `&amp;` leído como `&` (los dos se ven igual en el navegador)."""
    return [href.replace('&amp;', '&') for href in re.findall(r'<a\s[^>]*href="(\?page=[^"]*)"', html)]


class MenuTests(SimpleTestCase):
    """C1: el menú marca su ruta y es el contrato con `index.js` (`.accordion-content a[aria-current="page"]`).

    Lo que no ve un operador está en `test_permisos.py`.
    """

    def test_cada_ruta_del_menu_marca_su_enlace_y_su_acordeon(self):
        for nombre, (acordeon, enlace) in MENU.items():
            with self.subTest(ruta=nombre):
                html = dibujar('base.html', nombre, usuario=SUPERUSUARIO)
                activos = enlaces_activos(html)
                self.assertEqual(len(activos), 1, f'{nombre}: debe haber un solo enlace activo, hay {activos}')
                self.assertEqual(activos[0][0], acordeon)
                self.assertTrue(activos[0][1].endswith(enlace), f'{nombre}: marca «{activos[0][1]}»')

    def test_el_menu_tiene_sus_seis_acordeones_y_sus_diecisiete_enlaces(self):
        html = dibujar('base.html', usuario=SUPERUSUARIO)
        self.assertEqual(len(re.findall(r'class="btn-accordion\b', html)), 6)
        self.assertEqual(len(re.findall(r'<div id="menu-[a-z]+" class="accordion-content', html)), 6)
        for nombre in MENU:
            with self.subTest(ruta=nombre):
                self.assertIn(f'href="{reverse(nombre)}"', html)

    def test_una_pantalla_fuera_del_menu_no_marca_ningun_enlace(self):
        self.assertEqual(enlaces_activos(dibujar('base.html', None)), [])

    def test_el_menu_trae_el_usuario_el_cierre_de_sesion_y_el_boton_de_tema(self):
        html = dibujar('base.html', usuario=User(username='probador'))
        self.assertIn('id="theme-toggle"', html)
        self.assertIn(f'action="{reverse("logout")}"', html)
        self.assertIn('probador', texto(html))
        self.assertRegex(html, r'>\s*PR\s*<')  # las dos primeras letras del usuario, en el círculo


class CabezaTests(SimpleTestCase):
    """C2: el <head> de la base y del acceso, con sus recursos en el orden exacto de hoy."""

    def test_la_base_pide_sus_recursos_en_el_mismo_orden(self):
        html = dibujar('base.html')
        self.assertEqual(recursos_del_head(html), HEAD_BASE)
        self.assertEqual(scripts_del_cuerpo(html), SCRIPTS_BASE)

    def test_el_acceso_pide_sus_recursos_en_el_mismo_orden(self):
        html = dibujar('registration/login.html', 'login')
        self.assertEqual(recursos_del_head(html), HEAD_ACCESO)
        self.assertEqual(scripts_del_cuerpo(html), SCRIPTS_ACCESO)

    def test_cada_pagina_pide_una_vez_los_estilos_compilados_con_el_tema_de_siempre(self):
        # Antes (compilador en el navegador): una sola configuración por página, después del compilador y con
        # los colores del tema. Desde la 08-05: la página pide una sola vez la hoja compilada, después de
        # index.css, no trae compilador ni configuración, y el tema vive en tailwind.config.js. Que la hoja
        # salga de esa configuración y traiga esos colores lo comprueba G17.
        for plantilla, ruta in (('base.html', 'lista_pedidos'), ('registration/login.html', 'login')):
            with self.subTest(plantilla=plantilla):
                html = dibujar(plantilla, ruta)
                self.assertNotIn('cdn.tailwindcss.com', html)
                self.assertNotIn('tailwind.config', html)
                self.assertEqual(html.count('/static/css/tailwind.css'), 1)
                self.assertLess(html.index('/static/css/index.css'), html.index('/static/css/tailwind.css'))
        configuracion = (Path(settings.BASE_DIR) / 'tailwind.config.js').read_text(encoding='utf-8')
        for declaracion in (
            "darkMode: 'class'", "primary: '#FBBF24'",
            "display: ['Bebas Neue', 'sans-serif']", "sans: ['Inter', 'sans-serif']",
            "require('@tailwindcss/forms')", "require('@tailwindcss/typography')",
        ):
            with self.subTest(declaracion=declaracion):
                self.assertIn(declaracion, configuracion)
        # 15-10 (G2): los nombres antiguos se retiraron; los reemplazan `fondo`, `tarjeta` y `linea`.
        for retirado in ('background-light', 'background-dark', 'card-dark', 'border-dark'):
            with self.subTest(retirado=retirado):
                self.assertNotIn(retirado, configuracion)

    def test_el_acceso_conserva_lo_suyo(self):
        html = dibujar('registration/login.html', 'login')
        self.assertIn('<title>Iniciar sesión - Manza Gráfica</title>', html)
        # 08-06, parte B: su <style> (redefinía la tipografía de íconos) se fue con ella; lo suyo son el
        # script del doble envío y los dos íconos que ese script alterna.
        self.assertNotIn('<style', html)
        self.assertIn('data-icono="login-outline" aria-hidden="true" data-icono-normal><svg', html)
        self.assertIn('data-icono="autorenew-outline" aria-hidden="true" data-icono-procesando><svg', html)
        self.assertIn('id="form-acceso"', html)
        self.assertIn('/static/js/acceso.js', html)  # 08-08: el script vive en su archivo
        self.assertNotIn('select2', html)

    def test_la_base_deja_su_titulo_y_sus_bloques_a_las_pantallas(self):
        html = dibujar('base.html')
        self.assertIn('<title>Manzagrafica App</title>', html)
        self.assertIn('<html lang="es" class="dark">', html)


class MensajesTests(SimpleTestCase):
    """C3: la base pinta solo los mensajes de error."""

    def test_un_mensaje_de_error_se_pinta_con_role_alert(self):
        html = dibujar('base.html', messages=[Message(40, 'No se pudo guardar el pedido')])
        self.assertIn('role="alert"', html)
        self.assertIn('No se pudo guardar el pedido', html)

    def test_un_mensaje_de_exito_no_se_pinta(self):
        html = dibujar('base.html', messages=[Message(25, 'Pedido guardado con éxito')])
        self.assertNotIn('Pedido guardado con éxito', html)
        self.assertNotIn('role="alert"', html)

    def test_sin_mensajes_no_hay_caja_de_error(self):
        self.assertNotIn('role="alert"', dibujar('base.html'))


class CierreDeSesionTests(TestCase):
    """C7: el formulario de cierre de sesión del menú lleva su token CSRF y funciona con la protección activa."""

    def test_el_cierre_de_sesion_funciona_con_la_comprobacion_de_csrf_activa(self):
        cliente = Client(enforce_csrf_checks=True)
        cliente.force_login(crear_usuario())
        pagina = cliente.get(reverse('lista_pedidos')).content.decode()
        formulario = re.search(rf'<form action="{re.escape(reverse("logout"))}".*?</form>', pagina, re.S)
        self.assertIsNotNone(formulario, 'el menú no trae el formulario de cierre de sesión')
        token = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', formulario.group(0))
        self.assertIsNotNone(token, 'el formulario de cierre de sesión no trae token CSRF')

        respuesta = cliente.post(reverse('logout'), {'csrfmiddlewaretoken': token.group(1)})

        self.assertNotEqual(respuesta.status_code, 403)
        self.assertIn(respuesta.status_code, (200, 302))
        self.assertEqual(cliente.get(reverse('lista_pedidos')).status_code, 302)  # ya no hay sesión

    def test_sin_token_el_cierre_de_sesion_se_rechaza(self):
        cliente = Client(enforce_csrf_checks=True)
        cliente.force_login(crear_usuario())
        self.assertEqual(cliente.post(reverse('logout')).status_code, 403)


class PaginacionTests(TestCase):
    """C4: los enlaces de página de cada listado, con los filtros que hoy conservan y su presentación."""

    def setUp(self):
        self.client.force_login(crear_usuario())

    def test_pedidos_conserva_busqueda_y_estado_y_usa_iconos(self):
        cliente = crear_cliente(nombre='Alfa Cliente')
        for _ in range(11):
            crear_pedido(cliente=cliente)
        ruta = reverse('lista_pedidos') + '?busqueda=Alfa&estado=PENDIENTE'

        primera = self.client.get(ruta).content.decode()
        segunda = self.client.get(ruta + '&page=2').content.decode()

        self.assertEqual(enlaces_de_pagina(primera), ['?page=2&busqueda=Alfa&estado=PENDIENTE'])
        self.assertEqual(enlaces_de_pagina(segunda), ['?page=1&busqueda=Alfa&estado=PENDIENTE'])
        self.assertIn('Página 1 de 2', texto(primera))
        self.assertIn('data-icono="chevron-right-outline" aria-hidden="true"><svg', primera)
        self.assertIn('data-icono="chevron-left-outline" aria-hidden="true"><svg', segunda)

    def test_cotizaciones_conserva_busqueda_y_estado_y_usa_iconos(self):
        cliente = crear_cliente(nombre='Alfa Cliente')
        for _ in range(11):
            crear_cotizacion(cliente=cliente)
        ruta = reverse('lista_cotizaciones') + '?busqueda=Alfa&estado=BORRADOR'

        primera = self.client.get(ruta).content.decode()

        self.assertEqual(enlaces_de_pagina(primera), ['?page=2&busqueda=Alfa&estado=BORRADOR'])
        self.assertIn('Página 1 de 2', texto(primera))
        self.assertIn('data-icono="chevron-right-outline" aria-hidden="true"><svg', primera)

    def test_clientes_conserva_la_busqueda_y_muestra_el_conteo(self):
        for _ in range(11):
            crear_cliente(nombre='Alfa Cliente')

        primera = self.client.get(reverse('lista_clientes') + '?busqueda=Alfa').content.decode()

        self.assertEqual(enlaces_de_pagina(primera), ['?page=2&busqueda=Alfa'])
        self.assertIn('Página 1 de 2', texto(primera))
        self.assertIn('1 a 10 de 11 clientes', texto(primera))
        self.assertIn('Siguiente', texto(primera))

    def test_productos_conserva_la_busqueda_y_usa_texto(self):
        for _ in range(11):
            crear_producto(nombre='Alfa Producto')

        segunda = self.client.get(reverse('lista_productos') + '?busqueda=Alfa&page=2').content.decode()

        self.assertEqual(enlaces_de_pagina(segunda), ['?page=1&busqueda=Alfa'])
        self.assertIn('Página 2 de 2', texto(segunda))
        self.assertIn('Anterior', texto(segunda))

    def test_pagos_no_tiene_filtros_y_usa_texto_corto(self):
        pedido = crear_pedido()
        for _ in range(11):
            crear_pago(pedido=pedido)

        primera = self.client.get(reverse('lista_pagos')).content.decode()

        self.assertEqual(enlaces_de_pagina(primera), ['?page=2'])
        self.assertIn('Página 1 de 2', texto(primera))
        self.assertIn('Sig', texto(primera))

    def test_un_listado_de_una_sola_pagina_no_muestra_paginacion(self):
        crear_cliente()
        for nombre in ('lista_pedidos', 'lista_clientes', 'lista_productos', 'lista_pagos', 'lista_cotizaciones'):
            with self.subTest(listado=nombre):
                self.assertEqual(enlaces_de_pagina(self.client.get(reverse(nombre)).content.decode()), [])


class EstadosVaciosTests(TestCase):
    """C5: cada listado sin filas muestra su mensaje, su ícono y su ancho de celda de hoy."""

    # listado -> (columnas del <td>, ícono, textos que se ven)
    ESPERADO = {
        'lista_pedidos': (6, 'inbox-outline', ['No se encontraron pedidos. Intenta con otra búsqueda o crea uno nuevo.']),
        'lista_cotizaciones': (7, 'request-quote-outline', ['No hay cotizaciones registradas con estos criterios.']),
        'lista_clientes': (4, 'group-outline', [
            'No hay clientes registrados', 'Comienza agregando tu primer cliente al sistema.', 'Crear Cliente Ahora']),
        'lista_productos': (6, 'inventory-2-outline', [
            'No hay productos registrados', 'Comienza armando tu catálogo.', 'Crear Primer Producto']),
        'lista_pagos': (7, 'money-off', ['No se han registrado pagos aún.']),
    }

    def setUp(self):
        # Superusuario (09-01): a un operador el listado de productos no le ofrece crear el primero.
        self.client.force_login(crear_superusuario())

    def test_cada_listado_vacio_muestra_su_mensaje(self):
        for nombre, (columnas, icono, frases) in self.ESPERADO.items():
            with self.subTest(listado=nombre):
                html = self.client.get(reverse(nombre)).content.decode()
                celda = re.search(rf'<td colspan="{columnas}"[^>]*>(.*?)</td>', html, re.S)
                self.assertIsNotNone(celda, f'{nombre}: no hay una celda de {columnas} columnas')
                self.assertIn(f'data-icono="{icono}" aria-hidden="true"><svg', celda.group(1))
                for frase in frases:
                    self.assertIn(frase, texto(celda.group(1)))

    def test_clientes_y_productos_vacios_ofrecen_crear_el_primero(self):
        clientes = self.client.get(reverse('lista_clientes')).content.decode()
        productos = self.client.get(reverse('lista_productos')).content.decode()
        self.assertIn(f'href="{reverse("crear_cliente")}" class="text-primary hover:underline', clientes)
        self.assertIn(f'href="{reverse("crear_producto")}" class="text-primary hover:underline', productos)


class ConfirmacionTests(TestCase):
    """C6: las páginas de eliminar y su formulario de confirmación."""

    def setUp(self):
        self.client.force_login(crear_superusuario())   # Eliminar es solo de superusuario (09-01).

    def comprobar(self, ruta, cancelar, boton, icono):
        html = self.client.get(ruta).content.decode()
        formulario = re.search(r'<form method="post"[^>]*>.*?</form>', html, re.S)
        self.assertIsNotNone(formulario, f'{ruta}: no hay formulario POST')
        formulario = formulario.group(0)
        self.assertIn('data-bloquear-envio="Eliminando…"', formulario)
        self.assertIn('name="csrfmiddlewaretoken"', formulario)
        self.assertIn(f'href="{cancelar}"', formulario)
        self.assertIn('Cancelar', texto(formulario))
        self.assertIn(f'data-icono="{icono}" aria-hidden="true"><svg', formulario)
        self.assertIn(boton, texto(formulario))
        self.assertIn('bg-red-600', formulario)
        return formulario

    def test_eliminar_cliente(self):
        cliente = crear_cliente()
        self.comprobar(reverse('eliminar_cliente', args=[cliente.pk]), reverse('lista_clientes'),
                       'Eliminar cliente', 'delete-forever-outline')

    def test_eliminar_producto(self):
        producto = crear_producto()
        self.comprobar(reverse('eliminar_producto', args=[producto.pk]), reverse('lista_productos'),
                       'Eliminar producto', 'delete-forever-outline')

    def test_eliminar_cotizacion(self):
        cotizacion = crear_cotizacion()
        self.comprobar(reverse('eliminar_cotizacion', args=[cotizacion.pk]), reverse('lista_cotizaciones'),
                       'Eliminar cotización', 'delete-outline')

    def test_eliminar_pago(self):
        pago = crear_pago()
        self.comprobar(reverse('eliminar_pago', args=[pago.pk]), reverse('detalle_pedido', args=[pago.pedido_id]),
                       'Eliminar pago', 'delete-forever-outline')

    def test_eliminar_pedido_conserva_su_doble_confirmacion(self):
        # No entra al parcial (04-10): lleva `pagos_vistos` y, con pagos, el campo «escribe ELIMINAR».
        pedido = crear_pedido()
        crear_pago(pedido=pedido)
        formulario = self.comprobar(reverse('eliminar_pedido', args=[pedido.pk]),
                                    reverse('detalle_pedido', args=[pedido.pk]), 'Eliminar pedido',
                                    'delete-forever-outline')
        self.assertIn('name="pagos_vistos"', formulario)
        self.assertIn('name="confirmacion"', formulario)


class CodificacionDeLaBusquedaTests(TestCase):
    """R1 a R3 (D6 = B): los enlaces de página codifican la búsqueda, como ya hace la lista de clientes.

    Una búsqueda con `&`, `#` o `+` perdía parte de su texto al pasar de página.
    """

    BUSQUEDA = 'Tom & Jerry'
    CODIFICADA = 'busqueda=Tom%20%26%20Jerry'

    def setUp(self):
        self.client.force_login(crear_usuario())

    def test_r1_pedidos_codifica_la_busqueda(self):
        cliente = crear_cliente(nombre=self.BUSQUEDA)
        for _ in range(11):
            crear_pedido(cliente=cliente)

        respuesta = self.client.get(reverse('lista_pedidos'), {'busqueda': self.BUSQUEDA})

        self.assertContains(respuesta, f'?page=2&amp;{self.CODIFICADA}')

    def test_r2_productos_codifica_la_busqueda(self):
        for _ in range(11):
            crear_producto(nombre=self.BUSQUEDA)

        respuesta = self.client.get(reverse('lista_productos'), {'busqueda': self.BUSQUEDA})

        self.assertContains(respuesta, f'?page=2&amp;{self.CODIFICADA}')

    def test_r3_cotizaciones_codifica_la_busqueda(self):
        cliente = crear_cliente(nombre=self.BUSQUEDA)
        for _ in range(11):
            crear_cotizacion(cliente=cliente)

        respuesta = self.client.get(reverse('lista_cotizaciones'), {'busqueda': self.BUSQUEDA})

        self.assertContains(respuesta, f'?page=2&amp;{self.CODIFICADA}')
