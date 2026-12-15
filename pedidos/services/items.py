"""Servicios de ítems: leer el `items_json` del formulario y crear los ítems de un pedido o de una cotización (07-02, paso 9).

Consolida las cuatro copias del bucle que había en las vistas de crear y editar pedido y cotización. Se
llama **dentro** del `transaction.atomic()` de quien escribe (hoy, la vista; desde el paso 11, el
servicio): si un ítem falla, la excepción sale de aquí, el bloque se revierte y la captura de
`ERRORES_DE_ITEM` está fuera de él (03-02, 03-04, RDA-019).

La conversión de la cantidad sigue siendo `float(...)`, **igual que antes**: cambiarla es el bloque F
(AUD-02-015) y su red de seguridad es `pedidos/tests/test_cantidades_items.py`.
"""
import json

from ..models import ItemCotizacion, ItemPedido, Producto

# Fallos de un ítem que el servidor devuelve al formulario en vez de la página 500 (03-04, decisión 3-B).
# Son las cinco causas medidas en las pruebas: producto inexistente, JSON inválido, clave ausente y
# cantidad o precio no numéricos. Cualquier otra excepción sigue yendo a la página 500 (RDA-019).
ERRORES_DE_ITEM = (json.JSONDecodeError, KeyError, TypeError, ValueError, Producto.DoesNotExist)


def _lineas(items_json):
    """Las líneas del `items_json`: (producto, cantidad, precio unitario), una por una y en orden.

    Es un generador: cada línea se lee y se convierte justo antes de crearse, como el bucle de antes
    (el producto, luego la cantidad y el precio), así que un fallo en una línea llega después de haber
    creado las anteriores y el bloque transaccional de quien llama las revierte.
    """
    data_items = json.loads(items_json)
    for item in data_items:
        # item es: {'producto_id': '5', 'cantidad': 2, 'precio_unitario': 15000, ...}
        producto_obj = Producto.objects.get(pk=item['producto_id'])
        yield producto_obj, float(item['cantidad']), int(item['precio_unitario'])


def crear_items_de_pedido(pedido, items_json):
    """Crea los `ItemPedido` de `pedido` con las líneas de `items_json`."""
    for producto_obj, cantidad, precio_unitario in _lineas(items_json):
        ItemPedido.objects.create(
            pedido=pedido,
            producto=producto_obj,
            cantidad=cantidad,
            precio_unitario=precio_unitario
        )


def crear_items_de_cotizacion(cotizacion, items_json):
    """Crea los `ItemCotizacion` de `cotizacion` con las líneas de `items_json`."""
    for producto_obj, cantidad, precio_unitario in _lineas(items_json):
        ItemCotizacion.objects.create(
            cotizacion=cotizacion,
            producto=producto_obj,
            cantidad=cantidad,
            precio_unitario=precio_unitario
        )
