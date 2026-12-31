"""Servicios de ítems: leer el `items_json` del formulario y crear los ítems de un pedido o de una cotización (07-02, paso 9).

Consolida las cuatro copias del bucle que había en las vistas de crear y editar pedido y cotización. Se
llama **dentro** del `transaction.atomic()` de quien escribe (hoy, la vista; desde el paso 11, el
servicio): si un ítem falla, la excepción sale de aquí, el bloque se revierte y la captura de
`ERRORES_DE_ITEM` está fuera de él (03-02, 03-04, RDA-019).

La cantidad se convierte con `a_decimal` (bloque F, AUD-02-015): `Decimal`, nunca `float`. Después,
`_lineas` rechaza la que necesite más de dos decimales, que son los que guarda la columna (14-08, D2,
AUD-05-039): antes se redondeaba al guardar y el total quedaba calculado con otra cantidad.

La red de seguridad es `pedidos/tests/test_cantidades_items.py`, que recorre las cuatro puertas. No se
tocó durante la 07-02 y **se cambió a propósito** en la 14-08 (D2): 13 filas y los 3 casos de más de diez
cifras pasaron de guardado a rechazo.
"""
import json
import re
from decimal import Decimal, InvalidOperation

from ..models import ItemCotizacion, ItemPedido, Producto

# Fallos de un ítem que el servidor devuelve al formulario en vez de la página 500 (03-04, decisión 3-B).
# Son las cinco causas medidas en las pruebas: producto inexistente, JSON inválido, clave ausente y
# cantidad o precio no numéricos. Cualquier otra excepción sigue yendo a la página 500 (RDA-019).
ERRORES_DE_ITEM = (json.JSONDecodeError, KeyError, TypeError, ValueError, Producto.DoesNotExist)

# Lo que `float` hacía con los extremos y `Decimal` no (medido contra la conversión anterior):
# - Un número que un `float` no puede representar (de 2**1024 - 2**970 hacia arriba: la mitad entre el mayor
#   `float` y 2**1024) daba `inf`, y `inf` terminaba en la página 500. Un `Decimal` lo dejaría pasar tal cual
#   hasta MySQL, con cientos de cifras (o mil millones de caracteres con `1e999999999`): se devuelve
#   `Infinity` y sigue siendo la página 500.
# - Bajo `1e-400` un `float` daba 0.0; aquí, 0.
LIMITE_DE_FLOAT = Decimal(2 ** 1024 - 2 ** 970)
EXPONENTE_MINIMO = -400
# De las formas no finitas, `float` aceptaba solo estas (con signo y en cualquier combinación de mayúsculas);
# `Decimal` acepta además `sNaN` y `NaN123`, que `float` rechazaba con `ValueError`.
FORMAS_NO_FINITAS = ('nan', 'inf', 'infinity')
# `float` aceptaba un guion bajo solo entre dos dígitos (`"1_000"`); `Decimal` también acepta `"1__0"`,
# `"1_"` y `"_1"`.
GUION_BAJO_SUELTO = re.compile(r'(?<!\d)_|_(?!\d)')


class SinItems(Exception):
    """Al editar, el registro quedaría sin ítems (14-09): no se guarda nada.

    No está en `ERRORES_DE_ITEM`: no falló ningún ítem, falta poner al menos uno.
    """


class DemasiadosDecimales(ValueError):
    """La cantidad de una línea necesita más de dos decimales (14-08, D2): no se guarda nada.

    Es un `ValueError`, así que también cae en `ERRORES_DE_ITEM`: las vistas la capturan **antes**, para
    dar su propio aviso. `producto` es el nombre que se muestra a quien escribe; no va en el mensaje de la
    excepción para que no llegue a los registros.
    """

    def __init__(self, producto):
        super().__init__('La cantidad tiene más de dos decimales.')
        self.producto = producto


def tiene_mas_de_dos_decimales(cantidad):
    """Si el **valor** de `cantidad` (un `Decimal`) no cabe en dos decimales: 1.000 cabe y 1.005 no.

    Mira los dígitos, sin `float` ni `quantize` (que con un valor enorme lanza una excepción que no está en
    `ERRORES_DE_ITEM`). Los no finitos no se juzgan aquí: siguen como antes (ITM-05).
    """
    if not cantidad.is_finite():
        return False
    _, digitos, exponente = cantidad.as_tuple()
    # Con exponente -2 o mayor no hay tercer decimal. Si lo hay, todo lo que sigue al segundo debe ser cero.
    return exponente < -2 and any(digitos[exponente + 2:])


def a_decimal(valor):
    """Convierte la cantidad de una línea del `items_json` a `Decimal`, sin pasar por `float`.

    Recibe lo que devuelve `json.loads`: un número (el navegador manda un número JSON, `parseFloat` de
    `index.js`) o un texto (así lo mandan las pruebas). Un `float` se convierte por su `repr`, el texto más
    corto que lo identifica (es lo que escribe JavaScript), no por su valor binario exacto: 2.675 es 2.675.

    Mantiene el contrato con `ERRORES_DE_ITEM` (E4 de la iteración): un texto que no es número lanza
    `ValueError` (`Decimal` lanzaría `decimal.InvalidOperation`, que no es un `ValueError` y pasaría el
    aviso a la página 500) y `null`, una lista o un objeto lanzan `TypeError`. `NaN` e `Infinity` salen como
    valores no finitos, que el campo rechaza al guardar con la página 500, igual que antes.
    """
    if isinstance(valor, bool):
        # `true` y `false` se guardaban como 1 y 0 (`float(True)`): ITM-05 los deja pasar.
        resultado = Decimal(int(valor))
    elif isinstance(valor, float):
        resultado = Decimal(repr(valor))
    elif isinstance(valor, (int, str)):
        if isinstance(valor, str) and GUION_BAJO_SUELTO.search(valor):
            raise ValueError('La cantidad no es un número.')
        try:
            resultado = Decimal(valor)
        except InvalidOperation:
            raise ValueError('La cantidad no es un número.') from None
        if isinstance(valor, str) and not resultado.is_finite() \
                and valor.strip().lstrip('+-').lower() not in FORMAS_NO_FINITAS:
            raise ValueError('La cantidad no es un número.')
    else:
        raise TypeError('La cantidad debe ser un número o un texto.')

    if resultado.is_finite():
        # `copy_abs` y no `abs`: `abs` aplica el contexto y se desborda con `1e999999999`.
        if resultado.copy_abs() >= LIMITE_DE_FLOAT:
            return Decimal('Infinity')
        if resultado.adjusted() < EXPONENTE_MINIMO:
            return Decimal(0)
    return resultado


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
        cantidad = a_decimal(item['cantidad'])
        if tiene_mas_de_dos_decimales(cantidad):
            raise DemasiadosDecimales(producto_obj.nombre)
        yield producto_obj, cantidad, int(item['precio_unitario'])


def crear_items_de_pedido(pedido, items_json):
    """Crea los `ItemPedido` de `pedido` con las líneas de `items_json`. Devuelve cuántos creó."""
    creados = 0
    for producto_obj, cantidad, precio_unitario in _lineas(items_json):
        ItemPedido.objects.create(
            pedido=pedido,
            producto=producto_obj,
            cantidad=cantidad,
            precio_unitario=precio_unitario
        )
        creados += 1
    return creados


def crear_items_de_cotizacion(cotizacion, items_json):
    """Crea los `ItemCotizacion` de `cotizacion` con las líneas de `items_json`. Devuelve cuántos creó."""
    creados = 0
    for producto_obj, cantidad, precio_unitario in _lineas(items_json):
        ItemCotizacion.objects.create(
            cotizacion=cotizacion,
            producto=producto_obj,
            cantidad=cantidad,
            precio_unitario=precio_unitario
        )
        creados += 1
    return creados
