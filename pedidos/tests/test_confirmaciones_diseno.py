"""15-09, etapa C · Confirmaciones de eliminar, aviso emergente y páginas de error.

Solo cambia lo que se ve. `CamposQueSeEnvianTests`, `GetNoBorraTests` y `ConsultasTests` fijan lo que no puede
cambiar (medido antes de tocar las plantillas).
"""
import re
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import RequestFactory, SimpleTestCase, TestCase
from django.urls import reverse
from django.utils.functional import SimpleLazyObject

from ..models import Cliente, Cotizacion, ItemCotizacion, ItemPedido, Pago, Pedido, Producto
from ..views.errores import error_500
from .factorias import (crear_cliente, crear_cotizacion, crear_item_cotizacion, crear_item_pedido, crear_pago,
                        crear_pedido, crear_producto, crear_superusuario)
from .test_formularios_diseno import principal, texto

PLANTILLAS = settings.BASE_DIR / 'pedidos' / 'templates' / 'pedidos'
CONFIRMACIONES = [
    PLANTILLAS / 'pedidos' / 'pedido_confirm_delete.html',
    PLANTILLAS / 'cotizaciones' / 'cotizacion_confirm_delete.html',
    PLANTILLAS / 'pagos' / 'pago_confirm_delete.html',
    PLANTILLAS / 'clientes' / 'cliente_confirm_delete.html',
    PLANTILLAS / 'productos' / 'producto_confirm_delete.html',
]
DE_ERROR = [settings.BASE_DIR / 'templates' / nombre
            for nombre in ('403.html', '403_csrf.html', '404.html', '500.html')]
PARCIAL = settings.BASE_DIR / 'templates' / 'partials' / '_confirmacion_post.html'


def fuente(ruta):
    return Path(ruta).read_text(encoding='utf-8')


class Datos(TestCase):
    """Un registro de cada tipo que se puede eliminar. El pedido tiene un pago: pide escribir la palabra."""

    def setUp(self):
        self.client.force_login(crear_superusuario())
        self.cliente = crear_cliente()
        self.producto = crear_producto()
        self.pedido = crear_pedido(cliente=self.cliente, valor_venta=25_000)
        crear_item_pedido(self.pedido, self.producto)
        self.pago = crear_pago(pedido=self.pedido, monto=5_000)
        self.cotizacion = crear_cotizacion(cliente=self.cliente, valor_total=25_000)
        crear_item_cotizacion(self.cotizacion, self.producto)
        # Sin historial: se pueden borrar.
        self.cliente_libre = crear_cliente()
        self.producto_libre = crear_producto()

    def ruta(self, pantalla):
        nombre, pk = {
            'pedido': ('eliminar_pedido', self.pedido.pk),
            'cotizacion': ('eliminar_cotizacion', self.cotizacion.pk),
            'pago': ('eliminar_pago', self.pago.pk),
            'cliente': ('eliminar_cliente', self.cliente_libre.pk),
            'producto': ('eliminar_producto', self.producto_libre.pk),
        }[pantalla]
        return reverse(nombre, args=[pk])

    def html(self, pantalla):
        return self.client.get(self.ruta(pantalla)).content.decode()

    def formulario(self, pantalla):
        return re.search(r'<form method="post"[^>]*>.*?</form>', principal(self.html(pantalla)), re.S).group(0)


NOMBRES = {
    'pedido': ['confirmacion', 'csrfmiddlewaretoken', 'pagos_vistos'],
    'cotizacion': ['csrfmiddlewaretoken'],
    'pago': ['csrfmiddlewaretoken'],
    'cliente': ['csrfmiddlewaretoken'],
    'producto': ['csrfmiddlewaretoken'],
}


class CamposQueSeEnvianTests(Datos):

    def test_cada_confirmacion_envia_los_mismos_campos(self):
        for pantalla, nombres in NOMBRES.items():
            with self.subTest(pantalla=pantalla):
                encontrados = re.findall(r'<input\b[^>]*?\sname="([^"]+)"', self.formulario(pantalla))
                self.assertEqual(sorted(encontrados), nombres)

    def test_la_palabra_que_se_escribe_conserva_su_campo(self):
        campo = re.search(r'<input\b[^>]*id="confirmacion"[^>]*>', self.formulario('pedido'), re.S).group(0)
        for atributo in ('name="confirmacion"', 'required', 'autocomplete="off"', 'autocapitalize="characters"',
                         'spellcheck="false"', 'aria-describedby="aviso-pagos"'):
            self.assertIn(atributo, campo)
        self.assertIn('id="aviso-pagos"', self.html('pedido'))


class GetNoBorraTests(Datos):

    def test_abrir_la_confirmacion_no_borra_nada(self):
        modelos = (Pedido, ItemPedido, Pago, Cotizacion, ItemCotizacion, Cliente, Producto)
        antes = [modelo.objects.count() for modelo in modelos]
        for pantalla in NOMBRES:
            with self.subTest(pantalla=pantalla):
                self.assertEqual(self.client.get(self.ruta(pantalla)).status_code, 200)
                self.assertEqual([modelo.objects.count() for modelo in modelos], antes)


CONSULTAS = {'pedido': 4,'cotizacion': 4, 'pago': 5, 'cliente': 3, 'producto': 3}


class ConsultasTests(Datos):

    def test_cada_confirmacion_hace_las_mismas_consultas(self):
        for pantalla, cantidad in CONSULTAS.items():
            with self.subTest(pantalla=pantalla), self.assertNumQueries(cantidad):
                self.client.get(self.ruta(pantalla))


class ConfirmacionesTests(Datos):

    # pantalla -> (botón, lo que dice que se elimina, consecuencia)
    ESPERADO = {
        'pedido': ('Eliminar pedido', '¿Eliminar pedido #', 'no se puede deshacer'),
        'cotizacion': ('Eliminar cotización', 'borrar la cotización #', 'irreversible'),
        'pago': ('Eliminar pago', '¿Eliminar el pago de $', 'no se puede deshacer'),
        'cliente': ('Eliminar cliente', 'eliminar al cliente', 'no se puede deshacer'),
        'producto': ('Eliminar producto', 'borrar el ítem', 'no se puede deshacer'),
    }

    def test_dicen_que_se_elimina_la_consecuencia_y_el_boton_nombra_la_accion(self):
        for pantalla, (boton, que, consecuencia) in self.ESPERADO.items():
            with self.subTest(pantalla=pantalla):
                contenido = texto(principal(self.html(pantalla)))
                self.assertIn(que, contenido)
                self.assertIn(consecuencia, contenido)
                envio = re.search(r'<button type="submit".*?</button>', self.formulario(pantalla), re.S).group(0)
                self.assertEqual(texto(envio), boton)
                self.assertIn('bg-red-600', envio)
                self.assertIn('min-h-[44px]', envio)

    def test_cancelar_es_el_boton_secundario(self):
        for pantalla in self.ESPERADO:
            with self.subTest(pantalla=pantalla):
                enlace = re.search(r'<a\b[^>]*>(?:(?!</a>).)*?Cancelar\s*</a>', self.formulario(pantalla), re.S)
                self.assertIsNotNone(enlace)
                self.assertIn('border-control', enlace.group(0))
                self.assertIn('min-h-[44px]', enlace.group(0))

    def test_se_conservan_el_bloqueo_del_envio_y_el_token(self):
        for pantalla in self.ESPERADO:
            with self.subTest(pantalla=pantalla):
                formulario = self.formulario(pantalla)
                self.assertIn('data-bloquear-envio="Eliminando…"', formulario)
                self.assertIn('name="csrfmiddlewaretoken"', formulario)

    def test_producto_usado_explica_el_rechazo_sin_parpadear(self):
        ruta = reverse('eliminar_producto', args=[self.producto.pk])
        html = principal(self.client.post(ruta).content.decode())
        self.assertTrue(Producto.objects.filter(pk=self.producto.pk).exists())
        self.assertIn('Acción denegada', texto(html))
        self.assertIn('no está permitido borrarlo', texto(html))
        self.assertIn('role="alert"', html)
        self.assertNotIn('animate-', html)
        self.assertNotIn('hover:scale', html)
        self.assertNotIn('<form', html)
        self.assertIn(f'href="{reverse("lista_productos")}"', html)


class SinColoresFueraDelSistemaTests(SimpleTestCase):

    def test_sin_tonos_sueltos_ni_parpadeos(self):
        for ruta in CONFIRMACIONES + DE_ERROR + [PARCIAL]:
            with self.subTest(plantilla=ruta.name):
                codigo = fuente(ruta)
                self.assertNotRegex(codigo, r'\b(amber|slate|neutral|yellow)-\d')
                self.assertNotIn('animate-', codigo)
                self.assertNotIn('transition-all', codigo)
                self.assertNotIn('hover:scale', codigo)


class Error404Tests(TestCase):

    def test_dice_que_paso_y_lleva_al_panel(self):
        self.client.force_login(crear_superusuario())
        respuesta = self.client.get('/no-existe/')
        self.assertEqual(respuesta.status_code, 404)
        contenido = principal(respuesta.content.decode())
        self.assertIn('La página que estás buscando no existe', texto(contenido))
        self.assertIn(f'href="{reverse("dashboard")}"', contenido)


class Error500SinBaseDeDatosTests(SimpleTestCase):
    """`SimpleTestCase` prohíbe las consultas: cualquiera hace fallar la prueba."""

    def respuesta(self):
        peticion = RequestFactory().get('/pedidos/lista/')
        # Como con la base caída: saber quién es el usuario obliga a consultarla.
        peticion.user = SimpleLazyObject(lambda: get_user_model().objects.get(pk=1))
        return error_500(peticion)

    def test_se_dibuja_sin_base_de_datos(self):
        respuesta = self.respuesta()
        self.assertEqual(respuesta.status_code, 500)
        html = respuesta.content.decode()
        self.assertIn('Algo salió mal', html)
        self.assertIn('css/tailwind.css', html)
        self.assertIn('js/index.js', html)
        contenido = principal(html)
        self.assertIn(f'href="{reverse("dashboard")}"', contenido)
        self.assertIn('data-accion="recargar"', contenido)

    def test_el_menu_no_muestra_usuario_ni_ofrece_iniciar_sesion(self):
        """Sin contexto no se sabe quién es: no se le dice que inicie sesión."""
        html = self.respuesta().content.decode()
        self.assertIn('id="menu-lateral"', html)
        self.assertNotIn('Iniciar Sesión', html)
        self.assertNotIn('Cerrar sesión', html)


class TextosDelEmergenteTests(SimpleTestCase):

    def test_el_nombre_del_producto_se_escribe_como_texto(self):
        codigo = fuente(settings.BASE_DIR / 'static' / 'js' / 'index.js')
        self.assertNotRegex(codigo, r'<[^>\n]+>\$\{prodNombre\}')
        self.assertRegex(codigo, r'\.textContent\s*=\s*prodNombre\b')


class TextosDecididosTests(Datos):

    def test_telefono_y_descripcion_con_tilde(self):
        for ruta, etiqueta in (
            (reverse('crear_cliente'), 'Teléfono'),
            (reverse('editar_cliente', args=[self.cliente.pk]), 'Teléfono'),
            (reverse('crear_producto'), 'Descripción'),
            (reverse('editar_producto', args=[self.producto.pk]), 'Descripción'),
        ):
            with self.subTest(ruta=ruta):
                etiquetas = [texto(e) for e in re.findall(
                    r'<label\b[^>]*>.*?</label>', self.client.get(ruta).content.decode(), re.S)]
                self.assertTrue(any(e.startswith(etiqueta) for e in etiquetas), etiquetas)

    def test_restaurar_habla_de_tu_y_su_exito_no_rebota(self):
        html = texto(self.client.get(reverse('restaurar_bd')).content.decode())
        self.assertIn('Procede con extrema precaución.', html)
        self.assertNotIn('Proceda', html)
        codigo = fuente(PLANTILLAS / 'base_de_datos' / 'restaurar_bd.html')
        self.assertNotIn('animate-bounce', codigo)
