"""Selectores del tablero «Trabajo Semanal» (07-02): los pedidos activos clasificados por fecha de entrega.

Salieron de la vista `trabajo_semanal` sin cambios en las consultas. Devuelven **querysets sin evaluar**:
la vista llama `len()` sobre cada uno (una consulta por grupo, que la plantilla reutiliza al recorrerlos),
como antes; evaluar de más o de menos cambiaría el número de consultas de la pantalla.

`TableroSemanal` es un `@dataclass`: la regla de la 07-02 («`dataclass` solo para un resultado compuesto»)
cubre un resultado compuesto de un **servicio o de un selector** (07-04, P5 A; RDA-015, punto 5).
"""
from dataclasses import dataclass
from datetime import timedelta

from django.db.models import Count, QuerySet

from ..models import Pedido


@dataclass
class TableroSemanal:
    """Los pedidos activos (`activos`) y su clasificación; todos sin evaluar."""
    activos: QuerySet
    criticos: QuerySet   # entrega vencida (antes de hoy)
    urgentes: QuerySet   # entrega de hoy a 7 días
    normales: QuerySet   # entrega a más de 7 días


def tablero_semanal(hoy):
    """Arma el tablero de los pedidos que no están `TERMINADO`, clasificados por `fecha_entrega`."""
    limite_semana = hoy + timedelta(days=7)

    # Prevenir N+1 (select_related): un INNER JOIN con 'cliente' desde el principio, así el HTML
    # lee el nombre sin otra consulta.
    activos = Pedido.objects.select_related('cliente').exclude(estado='TERMINADO')

    # Clasificación
    criticos = activos.filter(fecha_entrega__lt=hoy).order_by('fecha_entrega')
    urgentes = activos.filter(fecha_entrega__range=[hoy, limite_semana]).order_by('fecha_entrega')
    normales = activos.filter(fecha_entrega__gt=limite_semana).order_by('fecha_entrega')
    return TableroSemanal(activos, criticos, urgentes, normales)


def dia_peak(urgentes):
    """El día con más pedidos urgentes: `(fecha, cantidad)`, o `(None, 0)` si no hay.

    Procesamiento en SQL (una consulta): agrupa por fecha, cuenta, ordena de mayor a menor (y por fecha
    en un empate) y toma el primero.
    """
    peak_data = urgentes.values('fecha_entrega').annotate(
        cantidad=Count('id')
    ).order_by('-cantidad', 'fecha_entrega').first()

    if peak_data:
        return peak_data['fecha_entrega'], peak_data['cantidad']
    return None, 0
