"""Selectores de pedidos (07-02): saldos, pagos, conteos y la consulta de la lista.

`con_saldos` salió de `pedidos/consultas.py` (iteración 05-02, AUD-01-008) **tal cual**; `consultas.py`
se eliminó (D2 de la 07-02). Los demás salieron de las vistas `lista_pedidos` y `eliminar_pedido`.
Solo leen: no llaman a `save`, `create`, `delete` ni `update`.
"""
from django.db.models import Count, F, IntegerField, Q, Sum, Value
from django.db.models.functions import Coalesce

from ..models import Pedido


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


def pedido_con_pagos():
    """Los pedidos con la cantidad de sus pagos y el total (04-10), anotados en la misma consulta.

    El agregado va en la consulta del pedido, sin consulta adicional; el evento de eliminar guarda la
    cantidad y nunca el monto.
    """
    return Pedido.objects.annotate(
        cantidad_pagos=Count('pagos'),
        total_pagos=Coalesce(Sum('pagos__monto'), Value(0)),
    )


# Campos por los que se puede ordenar la lista de pedidos (lo que llega en `?orden=`).
ORDENES_PERMITIDOS = [
    'cliente__nombre', '-cliente__nombre',
    'estado', '-estado',
    'fecha_entrega', '-fecha_entrega',
    'fecha_solicitud', '-fecha_solicitud',
    'id', '-id'
]


def conteos_por_estado():
    """Los cuatro conteos de la lista de pedidos en una sola consulta (`aggregate`).

    Devuelve `total`, `pendientes`, `en_proceso` y `completados`; sin pedidos, todos en 0.
    """
    conteos = Pedido.objects.aggregate(
        total=Count('id'),
        pendientes=Count('id', filter=Q(estado='PENDIENTE')),
        en_proceso=Count('id', filter=Q(estado='EN_PROCESO')),
        completados=Count('id', filter=Q(estado='TERMINADO'))
    )
    return {clave: valor or 0 for clave, valor in conteos.items()}


def pedidos_de_la_lista(estado, busqueda, orden):
    """La consulta de la lista de pedidos, sin evaluar: con el cliente cargado, filtrada y ordenada.

    `orden` es el texto que llegó (`?orden=`); si no es uno de `ORDENES_PERMITIDOS` se ordena por
    `-fecha_solicitud`. `estado` filtra por estado y `busqueda` por nombre o teléfono del cliente.
    La paginación la hace la vista.
    """
    # Base QuerySet: Trae los pedidos Y los clientes asociados en un solo viaje (select_related).
    pedidos = Pedido.objects.select_related('cliente').all()

    # Ordenamiento (Sorting)
    if orden in ORDENES_PERMITIDOS:
        pedidos = pedidos.order_by(orden)
    else:
        pedidos = pedidos.order_by('-fecha_solicitud')

    # Filtro por estado
    if estado:
        pedidos = pedidos.filter(estado=estado)

    # Búsqueda - Solo Cliente y Teléfono
    if busqueda:
        pedidos = pedidos.filter(
            Q(cliente__nombre__icontains=busqueda) |
            Q(cliente__telefono__icontains=busqueda)
        )
    return pedidos
