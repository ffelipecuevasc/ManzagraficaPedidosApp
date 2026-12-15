"""Pruebas directas del servicio de ítems, sin cliente HTTP (07-02, paso 9).

La red de seguridad de la cantidad es `test_cantidades_items.py` (por las cuatro puertas HTTP). Aquí se
fija la forma del servicio: qué crea, en qué orden lee cada línea y qué excepciones deja salir.
"""
import json
from decimal import Decimal

from django.db import transaction
from django.test import TestCase

from pedidos.models import ItemCotizacion, ItemPedido, Producto
from pedidos.services import items as servicio

from .factorias import crear_cotizacion, crear_pedido, crear_producto


def linea(producto, cantidad='1', precio=1_000, **cambios):
    datos = {'producto_id': str(producto.pk), 'cantidad': cantidad, 'precio_unitario': precio}
    datos.update(cambios)
    return datos


class CrearItemsTests(TestCase):
    def setUp(self):
        self.producto = crear_producto(valor_neto=10_000)
        self.otro = crear_producto(valor_neto=5_000)

    def test_crea_los_items_de_un_pedido_en_orden(self):
        pedido = crear_pedido()
        items_json = json.dumps([linea(self.producto, '2.5', 4_000), linea(self.otro, 1, 7_000)])

        servicio.crear_items_de_pedido(pedido, items_json)

        self.assertEqual(list(pedido.items.order_by('pk').values_list('producto_id', 'cantidad', 'precio_unitario')),
                         [(self.producto.pk, Decimal('2.50'), 4_000), (self.otro.pk, Decimal('1.00'), 7_000)])

    def test_crea_los_items_de_una_cotizacion(self):
        cotizacion = crear_cotizacion()

        servicio.crear_items_de_cotizacion(cotizacion, json.dumps([linea(self.producto, '3', 2_000)]))

        self.assertEqual(list(cotizacion.items.values_list('producto_id', 'cantidad', 'precio_unitario')),
                         [(self.producto.pk, Decimal('3.00'), 2_000)])
        self.assertEqual(ItemPedido.objects.count(), 0)

    def test_una_lista_vacia_no_crea_nada(self):
        pedido = crear_pedido()

        servicio.crear_items_de_pedido(pedido, '[]')

        self.assertEqual(pedido.items.count(), 0)

    def test_cada_linea_falla_con_una_de_las_excepciones_conocidas(self):
        casos = [
            ('producto inexistente', json.dumps([linea(self.producto, producto_id='999999')]), Producto.DoesNotExist),
            ('JSON inválido', '[{"producto_id":', json.JSONDecodeError),
            ('clave ausente', json.dumps([{'cantidad': '1', 'precio_unitario': 1_000}]), KeyError),
            ('cantidad no numérica', json.dumps([linea(self.producto, cantidad='abc')]), ValueError),
            ('precio no numérico', json.dumps([linea(self.producto, precio='abc')]), ValueError),
            ('cantidad nula', json.dumps([linea(self.producto, cantidad=None)]), TypeError),
        ]
        for descripcion, items_json, excepcion in casos:
            with self.subTest(descripcion):
                with self.assertRaises(excepcion):
                    servicio.crear_items_de_pedido(crear_pedido(), items_json)

    def test_las_excepciones_conocidas_estan_en_la_tupla_de_la_vista(self):
        for excepcion in (Producto.DoesNotExist, json.JSONDecodeError, KeyError, ValueError, TypeError):
            with self.subTest(excepcion=excepcion.__name__):
                self.assertTrue(issubclass(excepcion, servicio.ERRORES_DE_ITEM))

    def test_la_segunda_linea_que_falla_deja_a_la_primera_creada_hasta_que_el_bloque_revierte(self):
        # El servicio no abre transacción: la abre quien lo llama. Dentro del bloque la primera línea
        # ya existe; al salir la excepción del bloque, el pedido queda sin ítems (03-02).
        pedido = crear_pedido()
        items_json = json.dumps([linea(self.producto), linea(self.otro, cantidad='abc')])

        with self.assertRaises(ValueError):
            with transaction.atomic():
                servicio.crear_items_de_pedido(pedido, items_json)
                self.fail('la segunda línea debía fallar')  # pragma: no cover

        self.assertEqual(pedido.items.count(), 0)

    def test_la_primera_linea_se_crea_antes_de_leer_la_segunda(self):
        pedido = crear_pedido()
        items_json = json.dumps([linea(self.producto), linea(self.otro, precio='abc')])
        try:
            with transaction.atomic():
                try:
                    servicio.crear_items_de_pedido(pedido, items_json)
                except ValueError:
                    self.assertEqual(pedido.items.count(), 1)
                    raise
        except ValueError:
            pass
        self.assertEqual(pedido.items.count(), 0)

    def test_el_servicio_no_abre_transaccion_ni_registra_eventos(self):
        # El docstring del módulo nombra el bloque de quien llama: se comprueban los nombres que usa el código.
        for nombre in ('transaction', 'registrar_evento'):
            self.assertFalse(hasattr(servicio, nombre), nombre)
