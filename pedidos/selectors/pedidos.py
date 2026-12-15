"""Selectores de pedidos (07-02).

Hoy solo `pedido_con_pagos`, que usan `eliminar_pedido` (la vista, en el GET) y el servicio de eliminar
(en el POST). `con_saldos` y las lecturas de la lista se suman en el bloque D.
"""
from django.db.models import Count, Sum, Value
from django.db.models.functions import Coalesce

from ..models import Pedido


def pedido_con_pagos():
    """Los pedidos con la cantidad de sus pagos y el total (04-10), anotados en la misma consulta.

    El agregado va en la consulta del pedido, sin consulta adicional; el evento de eliminar guarda la
    cantidad y nunca el monto.
    """
    return Pedido.objects.annotate(
        cantidad_pagos=Count('pagos'),
        total_pagos=Coalesce(Sum('pagos__monto'), Value(0)),
    )
