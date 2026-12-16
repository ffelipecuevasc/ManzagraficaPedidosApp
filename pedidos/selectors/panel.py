"""Selectores del panel de control (07-02): las cifras de las tarjetas y el ranking de clientes.

Salieron de la vista `dashboard` sin cambios. La mantención diaria **no** está aquí: escribe, recibe la
petición y es la excepción documentada de la regla 5 (RDA-009 y RDA-026), así que se queda en la vista.
`hoy` entra como parámetro: la vista lo obtiene en hora de Chile (`AGENTS.md`, 8.6).
"""
from datetime import timedelta

from django.db.models import Count, Q

from ..models import Cliente, Pedido
from ..utils import limites_del_mes


def indicadores_del_panel(hoy):
    """Las seis cifras de las tarjetas y de la dona en **una sola consulta** (`aggregate` con `Q`).

    `criticos` (atrasados y no terminados), `urgentes` (próximos 7 días y no terminados) y, del mes de
    `hoy`, `mes_actual`, `mes_pendientes`, `mes_en_proceso` y `mes_completados`. Sin pedidos, todo en 0.
    """
    limite_semana = hoy + timedelta(days=7)
    inicio_mes_actual, _ = limites_del_mes(hoy.year, hoy.month)

    # Convertimos 7 viajes a la base de datos en 1 solo usando aggregate y Q objects
    conteos = Pedido.objects.aggregate(
        # Tarjeta 2: Críticos (Atrasados y no terminados)
        criticos=Count('id', filter=~Q(estado='TERMINADO') & Q(fecha_entrega__lt=hoy)),

        # Tarjeta 3: Urgentes (Próximos 7 días y no terminados)
        urgentes=Count('id', filter=~Q(estado='TERMINADO') & Q(fecha_entrega__range=[hoy, limite_semana])),

        # Tarjeta 4 y Total Dona: Mes Actual
        mes_actual=Count('id', filter=Q(fecha_solicitud__gte=inicio_mes_actual)),

        # Dona: Pendientes del mes
        mes_pendientes=Count('id', filter=Q(fecha_solicitud__gte=inicio_mes_actual) & Q(estado='PENDIENTE')),

        # Dona: En proceso del mes
        mes_en_proceso=Count('id', filter=Q(fecha_solicitud__gte=inicio_mes_actual) & Q(estado='EN_PROCESO')),

        # Dona: Completados del mes
        mes_completados=Count('id', filter=Q(fecha_solicitud__gte=inicio_mes_actual) & Q(estado='TERMINADO'))
    )
    return {clave: valor or 0 for clave, valor in conteos.items()}


def clientes_con_mas_pedidos():
    """Los cinco clientes con más pedidos (histórico), con `num_pedidos`. La consulta va sin evaluar."""
    return Cliente.objects.annotate(
        num_pedidos=Count('pedido')
    ).order_by('-num_pedidos')[:5]
