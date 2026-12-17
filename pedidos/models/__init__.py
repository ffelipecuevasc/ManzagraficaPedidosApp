"""Modelos de la aplicación, un módulo por dominio (07-03, RDA-015, punto 4).

A diferencia de `views/`, `services/` y `selectors/`, este `__init__.py` **reexporta** todos los modelos: es la
excepción declarada a «`__init__.py` sin reexportar» (D2 de la 07-03). La razón es de Django: al arrancar importa
solo el paquete `pedidos.models` (`AppConfig.import_models`) y registra las clases que este archivo deja a la
vista. Un modelo que no se importa aquí no da ningún error: simplemente deja de existir para el ORM y para
`makemigrations`, que propondría borrar su tabla.

También por eso el resto del código sigue escribiendo `from .models import Pedido` (o `from pedidos.models import
Pedido`): nadie importa un submódulo, el paquete es la única puerta. Un modelo nuevo se agrega en el módulo de su
dominio, en este `__init__.py` y en `__all__`; las guardias de `pedidos/tests/test_capas.py` lo exigen.

El orden de las importaciones pone primero lo que otros módulos necesitan: `clientes` y `productos`, después
`pedidos` y `pagos` (que usa `pedidos`) y por último `cotizaciones` y `registros`.
"""
from .clientes import Cliente
from .productos import Producto
from .pedidos import ItemPedido, Pedido
from .pagos import Pago
from .cotizaciones import Cotizacion, ItemCotizacion, SecuenciaFolio
from .registros import HistorialBD, RegistroEvento

__all__ = [
    'Cliente',
    'Producto',
    'Pedido',
    'ItemPedido',
    'Pago',
    'SecuenciaFolio',
    'Cotizacion',
    'ItemCotizacion',
    'HistorialBD',
    'RegistroEvento',
]
