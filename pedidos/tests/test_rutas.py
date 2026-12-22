"""La ruta del detalle del pedido y la guardia de la raíz (07-04, D3, AUD-01-024).

El detalle vive en `pedidos/<n>/` (misma vista y mismo nombre, `detalle_pedido`); la dirección antigua
`/<n>/` redirige de forma permanente (P1 A: con el nombre `detalle_pedido_antiguo` y `login_required`).
Ningún otro patrón de `pedidos/urls.py` puede empezar con un conversor: una ruta numérica en la raíz
captura direcciones de otros temas y no dice de qué es el número.
"""
from django.test import TestCase
from django.urls import reverse

from pedidos import urls as rutas_pedidos

from . import factorias

NOMBRE_DE_LA_REDIRECCION = 'detalle_pedido_antiguo'


class DetalleDelPedidoTests(TestCase):
    def setUp(self):
        self.client.force_login(factorias.crear_usuario())

    def test_el_detalle_vive_en_pedidos_n(self):
        self.assertEqual(reverse('detalle_pedido', args=[7]), '/pedidos/7/')
        pedido = factorias.crear_pedido(valor_venta=10_000)

        respuesta = self.client.get(f'/pedidos/{pedido.pk}/')

        self.assertEqual(respuesta.status_code, 200)
        self.assertTemplateUsed(respuesta, 'pedidos/pedidos/pedido_detail.html')

    def test_la_direccion_antigua_redirige_de_forma_permanente(self):
        pedido = factorias.crear_pedido()

        respuesta = self.client.get(f'/{pedido.pk}/')

        self.assertRedirects(respuesta, f'/pedidos/{pedido.pk}/', status_code=301,
                             fetch_redirect_response=False)

    def test_la_direccion_antigua_de_un_pedido_inexistente_termina_en_404(self):
        respuesta = self.client.get('/999999/')
        self.assertRedirects(respuesta, '/pedidos/999999/', status_code=301, fetch_redirect_response=False)
        self.assertEqual(self.client.get('/pedidos/999999/').status_code, 404)

    def test_las_rutas_de_texto_no_las_captura_la_numerica(self):
        self.assertEqual(self.client.get('/pedidos/nuevo/').status_code, 200)
        self.assertEqual(self.client.get('/pedidos/lista/').status_code, 200)
        self.assertEqual(self.client.get('/pedidos/trabajo-semanal/').status_code, 200)

    def test_un_anonimo_en_la_direccion_antigua_va_al_acceso(self):
        self.client.logout()

        respuesta = self.client.get('/5/')

        self.assertRedirects(respuesta, '/accounts/login/?next=/5/', fetch_redirect_response=False)


class RaizSinConversoresTests(TestCase):
    def test_ningun_patron_empieza_con_un_conversor_salvo_la_redireccion_antigua(self):
        en_la_raiz = [(patron.name, str(patron.pattern)) for patron in rutas_pedidos.urlpatterns
                      if str(patron.pattern).startswith('<')]

        self.assertEqual([nombre for nombre, _ in en_la_raiz], [NOMBRE_DE_LA_REDIRECCION], en_la_raiz)
