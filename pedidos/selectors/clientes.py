"""Selectores de clientes (07-04, P3 A): la lista paginada y sus totales. Solo lee.

La consulta salió de la vista `lista_clientes` y suma el orden que no tenía (P2 A): sin orden, las páginas de
un `Paginator` no son estables.
"""
from django.db.models import Count, Q

from ..models import Cliente


def clientes_de_la_lista(busqueda=None):
    """Los clientes con su total de pedidos (`total_pedidos`), del más nuevo al más antiguo.

    La búsqueda es la de siempre: el texto dentro del nombre, el email o el teléfono, sin distinguir
    mayúsculas. Devuelve un `QuerySet` sin evaluar: la vista lo pagina y los totales se calculan sobre
    este mismo conjunto filtrado.
    """
    clientes = Cliente.objects.annotate(total_pedidos=Count('pedido'))
    if busqueda:
        clientes = clientes.filter(
            Q(nombre__icontains=busqueda) |
            Q(email__icontains=busqueda) |
            Q(telefono__icontains=busqueda)
        )
    return clientes.order_by('-id')


def totales_de_clientes(clientes):
    """`(activos, principal)` de **todos** los clientes del conjunto, no solo los de una página.

    Activos son los que tienen al menos un pedido. El principal es el de más pedidos; si hay empate, el de
    menor `id` (el más antiguo), para que no dependa del orden en que MySQL devuelva las filas.
    """
    activos = clientes.filter(total_pedidos__gt=0).count()
    principal = clientes.order_by('-total_pedidos', 'id').first()
    return activos, principal
