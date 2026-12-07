"""Tablero «Trabajo Semanal» (07-01)."""
from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import render
from django.utils import timezone

from ..models import Pedido


@login_required
def trabajo_semanal(request):
    # 1. Definir Fechas
    hoy = timezone.localdate()  # Día de Chile (06-01)
    limite_semana = hoy + timedelta(days=7)

    # =========================================================================
    # OPTIMIZACIÓN 1: Prevenir N+1 (select_related)
    # =========================================================================
    # Al pedir activos, forzamos un INNER JOIN con 'cliente' desde el principio.
    # Así, cuando el HTML pida {{ pedido.cliente.nombre }}, el dato ya estará en memoria.
    activos = Pedido.objects.select_related('cliente').exclude(estado='TERMINADO')

    # 3. Clasificación
    criticos = activos.filter(fecha_entrega__lt=hoy).order_by('fecha_entrega')
    urgentes = activos.filter(fecha_entrega__range=[hoy, limite_semana]).order_by('fecha_entrega')
    normales = activos.filter(fecha_entrega__gt=limite_semana).order_by('fecha_entrega')

    # 4. Métricas
    # Usamos len() en lugar de .count() porque vamos a iterar sobre estos querysets
    # en el HTML sí o sí. Al usar len(), Django evalúa la consulta 1 sola vez,
    # ahorrando 3 viajes adicionales "SELECT COUNT" a la BD.
    total_criticos = len(criticos)
    total_urgentes = len(urgentes)
    total_activos = len(activos)

    total_presion = total_criticos + total_urgentes

    if total_activos > 0:
        nivel_presion = int((total_presion / total_activos) * 100)
    else:
        nivel_presion = 0

    # =========================================================================
    # OPTIMIZACIÓN 2: Procesamiento SQL (Día Peak)
    # =========================================================================
    # Le decimos a MySQL: "Toma los urgentes, agrúpalos por fecha, cuenta cuántos
    # hay en cada grupo, ordénalos de mayor a menor, y dame solo el ganador".
    peak_data = urgentes.values('fecha_entrega').annotate(
        cantidad=Count('id')
    ).order_by('-cantidad', 'fecha_entrega').first()

    if peak_data:
        dia_peak_date = peak_data['fecha_entrega']
        dia_peak_cantidad = peak_data['cantidad']
    else:
        dia_peak_date = None
        dia_peak_cantidad = 0

    context = {
        'criticos': criticos,
        'urgentes': urgentes,
        'normales': normales,
        'nivel_presion': nivel_presion,
        'dia_peak_date': dia_peak_date,
        'dia_peak_cantidad': dia_peak_cantidad,
        'hoy': hoy,
    }

    return render(request, 'pedidos/trabajo_semanal.html', context)
