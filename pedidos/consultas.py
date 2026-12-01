"""Consultas de lectura reutilizables (iteración 05-02, AUD-01-008).

La Épica 07 (07-02) moverá estas funciones a `selectors` por dominio; mientras tanto viven aquí
para que las vistas no repitan la misma anotación.
"""
from django.db.models import F, IntegerField, Sum, Value
from django.db.models.functions import Coalesce


def con_saldos(queryset):
    """Agrega a cada pedido `pagado_db` (suma de sus pagos) y `saldo_db` (valor_venta − pagado_db).

    Es la versión en SQL de las propiedades `Pedido.total_pagado_real` y `Pedido.saldo_pendiente`:
    la base calcula ambas cifras en la misma consulta del pedido (un `LEFT JOIN` a pagos con
    `GROUP BY`), en vez de una consulta extra cada vez que la plantilla lee la propiedad.

    `Coalesce(..., 0)`: un pedido sin pagos da `SUM = NULL` en SQL; así queda en 0, igual que la
    propiedad. Las cifras que ve el usuario no cambian.

    TRAMPA DE LAS DOS SUMAS: esta anotación une **solo** la tabla de pagos. Si al mismo conjunto
    se le agrega otra unión de uno a muchos (por ejemplo `items` en un `filter`, `annotate` o
    `Sum`), cada pago se repite una vez por ítem y `pagado_db` sale multiplicado. Para leer ítems
    usa `prefetch_related('items')` (consulta aparte) o una subconsulta, nunca otra unión aquí.

    Las propiedades del modelo se quedan: `actualizar_estado_pago_pedido` las usa al escribir,
    dentro de `transaction.atomic`, y necesita leer la base en ese instante.
    """
    return queryset.annotate(
        pagado_db=Coalesce(Sum('pagos__monto'), Value(0), output_field=IntegerField()),
    ).annotate(
        saldo_db=F('valor_venta') - F('pagado_db'),
    )
