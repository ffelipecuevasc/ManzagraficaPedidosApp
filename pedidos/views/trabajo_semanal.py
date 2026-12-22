"""Tablero «Trabajo Semanal» (07-01; las consultas viven en `selectors/trabajo_semanal.py`, 07-02)."""
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils import timezone

from ..selectors.trabajo_semanal import dia_peak, tablero_semanal


@login_required
def trabajo_semanal(request):
    # 1. Definir Fechas
    hoy = timezone.localdate()  # Día de Chile (06-01)

    # 2. Clasificación (select_related y filtros, en el selector): los querysets llegan sin evaluar.
    tablero = tablero_semanal(hoy)
    criticos = tablero.criticos
    urgentes = tablero.urgentes
    normales = tablero.normales
    activos = tablero.activos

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

    # Procesamiento SQL (Día Peak): en el selector, una consulta.
    dia_peak_date, dia_peak_cantidad = dia_peak(urgentes)

    context = {
        'criticos': criticos,
        'urgentes': urgentes,
        'normales': normales,
        'nivel_presion': nivel_presion,
        'dia_peak_date': dia_peak_date,
        'dia_peak_cantidad': dia_peak_cantidad,
        'hoy': hoy,
    }

    return render(request, 'pedidos/trabajo_semanal/trabajo_semanal.html', context)
