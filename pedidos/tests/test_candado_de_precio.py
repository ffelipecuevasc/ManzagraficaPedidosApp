"""Candado de precio y aviso de descuento (08-10, RDA-035): guardias G49 a G55 y pruebas C1 a C3.

Por qué existen
---------------
- El precio de un ítem se escribe en dos lugares (el campo de agregar y cada fila) y un candado en
  uno solo no sirve.
- Las dos pantallas comparten `index.js`: el aviso es solo de los pedidos.
- Lo más caro que puede pasar es cambiar sin querer un precio ya guardado (C1).

**No es seguridad.** El servidor sigue guardando el precio que llega (C2); lo cierra la validación de
la Épica 09. Las guardias leen HTML y código, así que no prueban lo que hace el navegador: eso son los
flujos F1 a F8 de la iteración.
"""
import json
import re
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase, TestCase

from pedidos.models import ItemPedido

from . import ayudas
from .factorias import (crear_cliente, crear_cotizacion, crear_pedido, crear_producto,
                        crear_superusuario, crear_usuario)

ID_CASILLA = 'casilla-editar-precio'
TEXTO_SOLO_ADMINISTRADOR = 'Solo un administrador puede cambiar'


def _etiqueta_de_apertura(html, identificador):
    """La etiqueta de apertura del elemento con ese `id`, o '' si no está."""
    coincidencia = re.search(rf'<[a-z]+\b[^<>]*\bid="{identificador}"[^<>]*>', html)
    return coincidencia.group(0) if coincidencia else ''


class _Pantallas(TestCase):
    """Los cuatro formularios con ítems: crear y editar, pedido y cotización."""

    def setUp(self):
        self.client.force_login(crear_superusuario())
        self.pedido = crear_pedido()
        self.cotizacion = crear_cotizacion()

    def html(self, ruta):
        respuesta = self.client.get(ruta)
        self.assertEqual(respuesta.status_code, 200, ruta)
        return respuesta.content.decode()

    def rutas_de_pedido(self):
        return ('/pedidos/nuevo/', f'/pedido/editar/{self.pedido.pk}/')

    def rutas_de_cotizacion(self):
        return ('/cotizaciones/nueva/', f'/cotizaciones/editar/{self.cotizacion.pk}/')

    def rutas(self):
        return self.rutas_de_pedido() + self.rutas_de_cotizacion()


class CasillaDelCandadoTests(_Pantallas):
    def test_g49_el_superusuario_tiene_la_casilla_desmarcada(self):
        for ruta in self.rutas():
            with self.subTest(ruta):
                html = self.html(ruta)
                casillas = [campo for campo in ayudas.campos_input(html) if campo.get('id') == ID_CASILLA]
                self.assertEqual(len(casillas), 1)
                self.assertEqual(casillas[0].get('type'), 'checkbox')
                self.assertEqual(casillas[0].get('autocomplete'), 'off')
                self.assertNotIn('checked', casillas[0])
                self.assertNotIn('name', casillas[0], 'la casilla no se envía')
                self.assertIn(f'<label for="{ID_CASILLA}"', html)

    def test_g50_un_usuario_comun_no_tiene_la_casilla_y_lee_por_que(self):
        self.client.force_login(crear_usuario())
        for ruta in self.rutas():
            with self.subTest(ruta):
                html = self.html(ruta)
                self.assertNotIn(ID_CASILLA, html)
                self.assertIn(TEXTO_SOLO_ADMINISTRADOR, html)

    def test_g51_el_campo_de_precio_sale_cerrado_y_sin_cero_de_muestra(self):
        for ruta in self.rutas():
            with self.subTest(ruta):
                html = self.html(ruta)
                campo = _etiqueta_de_apertura(html, 'input-precio')
                self.assertRegex(campo, r'\sreadonly\b')
                self.assertNotIn('placeholder', campo)
                self.assertNotIn('value=', campo)
                self.assertIn('for="input-precio"', html)

    def test_g52_solo_el_pedido_declara_el_aviso_de_descuento(self):
        for ruta in self.rutas_de_pedido():
            with self.subTest(ruta):
                html = self.html(ruta)
                self.assertIn('data-umbral-descuento="15"', _etiqueta_de_apertura(html, 'pedidoForm'))
                self.assertIn('aria-live="polite"', _etiqueta_de_apertura(html, 'region-aviso-precio'))
        for ruta in self.rutas_de_cotizacion():
            with self.subTest(ruta):
                html = self.html(ruta)
                self.assertNotIn('data-umbral-descuento', html)
                self.assertNotIn('region-aviso-precio', html)


class CandadoEnElCodigoTests(SimpleTestCase):
    """G53 a G55: lo que hace `index.js` con los precios. El navegador lo prueban los flujos."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.codigo = (Path(settings.BASE_DIR) / 'static' / 'js' / 'index.js').read_text(encoding='utf-8')

    def test_g53_los_precios_de_las_filas_se_cierran_y_tienen_nombre(self):
        # La fila, no solo el campo de agregar: un candado en un solo lugar no sirve.
        self.assertIn('precioFila.readOnly = !candadoAbierto();', self.codigo)
        self.assertRegex(self.codigo, r"setAttribute\('aria-label',\s*`Precio unitario de ")

    def test_g54_el_limite_se_compara_con_enteros(self):
        self.assertRegex(self.codigo, r'precio \* 100 < catalogo \* \(100 - umbral\)')
        self.assertNotRegex(self.codigo, r'catalogo\s*\*\s*0\.')

    def test_g55_el_precio_vacio_no_se_guarda_como_cero(self):
        self.assertIn('Escribe el precio', self.codigo)
        self.assertRegex(self.codigo, r'inputPrecio\.value = catalogo > 0 \? catalogo : \'\'')
        # Una fila vaciada vuelve a su precio: a $0 solo se llega escribiendo el 0.
        self.assertRegex(self.codigo, r"e\.target\.value\.trim\(\) === ''")


class PreciosEnElServidorTests(TestCase):
    """C1 a C3: caracterización. Pasan antes y después: la 08-10 no toca el servidor."""

    def setUp(self):
        self.usuario = crear_usuario()
        self.client.force_login(self.usuario)
        self.cliente = crear_cliente()

    def crear_por_la_pantalla(self, *items):
        datos = {'cliente': self.cliente.pk, 'resumen_pedido': 'Pedido de prueba', 'valor_venta': 0,
                 'items_json': ayudas.items_json(*items)}
        ruta = '/pedidos/nuevo/'
        respuesta = self.client.post(ruta, ayudas.con_token(self.client, ruta, datos))
        self.assertEqual(respuesta.status_code, 302)

    def test_c1_editar_sin_tocar_precios_conserva_los_guardados(self):
        producto = crear_producto(valor_neto=10_000)
        pedido = crear_pedido(cliente=self.cliente, valor_venta=9_000, items=[
            {'producto': producto, 'cantidad': '1', 'precio_unitario': 9_000}])
        producto.valor_neto = 20_000
        producto.save()

        precargados = self.client.get(f'/pedido/editar/{pedido.pk}/').context['items_json']
        self.assertEqual(json.loads(precargados)[0]['precio_unitario'], 9_000)
        self.client.post(f'/pedido/editar/{pedido.pk}/', {
            'cliente': self.cliente.pk, 'resumen_pedido': 'Editado', 'valor_venta': 9_000,
            'items_json': precargados})

        self.assertEqual(ItemPedido.objects.get().precio_unitario, 9_000)

    def test_c2_el_servidor_acepta_otro_precio_de_un_usuario_comun(self):
        # El hueco que cierra la validación de la Épica 09 (RDA-035): esta prueba cambiará ahí.
        producto = crear_producto(valor_neto=10_000)

        self.crear_por_la_pantalla((producto, '1', 1))

        self.assertEqual(ItemPedido.objects.get().precio_unitario, 1)

    def test_c3_un_item_gratis_se_guarda(self):
        # Respuesta del dueño (2026-12-24): hay ítems gratis, anotados con $0. La validación de la
        # Épica 09 tiene que seguir aceptando el 0.
        sin_precio = crear_producto(valor_neto=0)
        con_precio = crear_producto(valor_neto=10_000)

        self.crear_por_la_pantalla((sin_precio, '1', 0), (con_precio, '1', 0))

        self.assertEqual(sorted(ItemPedido.objects.values_list('producto_id', 'precio_unitario')),
                         sorted([(sin_precio.pk, 0), (con_precio.pk, 0)]))
