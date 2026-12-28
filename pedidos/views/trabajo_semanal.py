"""Tablero «Trabajo Semanal» (07-01; las consultas viven en `selectors/trabajo_semanal.py`, 07-02)."""
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils import timezone

from ..selectors.trabajo_semanal import (
    carga_de_la_semana, dia_peak, tablero_semanal, tramos_de_presion,
)


def barra_de_presion(tramos):
    """Posición y ancho, en porcentaje, de cada tramo de la barra: solo dibujo, no cambia las cifras."""
    total = sum(tramos.values())
    barra, anteriores = [], 0
    for clave, cantidad in tramos.items():
        barra.append({'clave': clave, 'cantidad': cantidad,
                      'x': round(anteriores * 100 / total, 2) if total else 0,
                      'ancho': round(cantidad * 100 / total, 2) if total else 0})
        anteriores += cantidad
    return barra


@login_required
def trabajo_semanal(request):
    hoy = timezone.localdate()  # Día de Chile (06-01)

    # Una sola consulta: el selector carga los activos y los clasifica en Python (15-05).
    tablero = tablero_semanal(hoy)

    # Nivel de presión (TAB-01): atrasados más urgentes sobre activos, también los que no tienen fecha.
    total_presion = len(tablero.criticos) + len(tablero.urgentes)
    total_activos = len(tablero.activos)
    nivel_presion = int((total_presion / total_activos) * 100) if total_activos else 0

    dia_peak_date, dia_peak_cantidad = dia_peak(tablero.urgentes)
    tramos_presion = tramos_de_presion(tablero)

    context = {
        'criticos': tablero.criticos,
        'urgentes': tablero.urgentes,
        'normales': tablero.normales,
        'por_agendar': tablero.por_agendar,
        'nivel_presion': nivel_presion,
        'tramos_presion': tramos_presion,
        'barra_presion': barra_de_presion(tramos_presion),
        'total_activos': total_activos,
        'dia_peak_date': dia_peak_date,
        'dia_peak_cantidad': dia_peak_cantidad,
        'carga_semana': carga_de_la_semana(tablero.urgentes, hoy),
        'hoy': hoy,
    }

    return render(request, 'pedidos/trabajo_semanal/trabajo_semanal.html', context)
