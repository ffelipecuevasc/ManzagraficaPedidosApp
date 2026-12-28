"""Selectores del tablero «Trabajo Semanal» (07-02, 15-05 y 15-06): los pedidos activos por fecha de entrega.

Desde la 15-05 los pedidos activos se cargan **una sola vez** y todo lo demás (zonas, plazos, carga de la
semana y tramos de presión) se calcula en Python sobre esa lista, sin más consultas. Por eso las zonas son
**listas**: en una plantilla se cuentan con `|length`, porque `lista.count` queda en blanco sin dar error.

`TableroSemanal` y `DiaDeCarga` son `@dataclass`: la regla de la 07-02 («`dataclass` solo para un resultado
compuesto») cubre un resultado compuesto de un **servicio o de un selector** (07-04, P5 A; RDA-015, punto 5).
"""
from collections import Counter
from dataclasses import dataclass
from datetime import date, timedelta

from django.utils import timezone

from ..models import Pedido

# «Esta semana» (urgentes) va desde hoy hasta hoy más estos días, ambos incluidos (TAB-01).
DIAS_DE_LA_SEMANA = 7


@dataclass
class TableroSemanal:
    """Los pedidos activos (`activos`) y su clasificación.

    Cada uno con fecha de entrega trae además `plazo`, y cada uno sin ella, `antiguedad`.
    """
    activos: list
    criticos: list      # entrega vencida (antes de hoy)
    urgentes: list      # entrega de hoy a 7 días
    normales: list      # entrega a más de 7 días
    por_agendar: list   # sin fecha de entrega, del más antiguo al más reciente (TAB-03)


@dataclass
class DiaDeCarga:
    """Una columna de la carga de la semana."""
    fecha: date
    cantidad: int
    es_el_mas_exigente: bool


def plazo_en_palabras(fecha_entrega, hoy):
    """Cuánto falta o cuánto va de atraso: «1 día de atraso», «Hoy», «Mañana», «En 3 días»."""
    dias = (fecha_entrega - hoy).days
    if dias < -1:
        return f'{-dias} días de atraso'
    if dias == -1:
        return '1 día de atraso'
    if dias == 0:
        return 'Hoy'
    if dias == 1:
        return 'Mañana'
    return f'En {dias} días'


def antiguedad_en_palabras(fecha_solicitud, hoy):
    """Hace cuánto se pidió: «hoy», «hace 1 día», «hace 47 días». Recibe el día de Chile de la solicitud."""
    dias = (hoy - fecha_solicitud).days
    if dias <= 0:
        return 'hoy'
    if dias == 1:
        return 'hace 1 día'
    return f'hace {dias} días'


def tablero_semanal(hoy):
    """Arma el tablero de los pedidos que no están `TERMINADO`, clasificados por `fecha_entrega`.

    Una consulta: `select_related` trae el cliente en el mismo viaje y el orden (fecha y, en empate, id)
    se conserva al repartir los pedidos en las zonas.
    """
    limite_semana = hoy + timedelta(days=DIAS_DE_LA_SEMANA)
    activos = list(
        Pedido.objects.select_related('cliente')
        .exclude(estado='TERMINADO')
        .order_by('fecha_entrega', 'id')
    )

    criticos, urgentes, normales, por_agendar = [], [], [], []
    for pedido in activos:
        if pedido.fecha_entrega is None:
            solicitado = timezone.localtime(pedido.fecha_solicitud).date()     # día de Chile
            pedido.antiguedad = antiguedad_en_palabras(solicitado, hoy)        # solo en memoria
            por_agendar.append(pedido)
            continue
        pedido.plazo = plazo_en_palabras(pedido.fecha_entrega, hoy)  # solo en memoria: no se guarda
        if pedido.fecha_entrega < hoy:
            criticos.append(pedido)
        elif pedido.fecha_entrega <= limite_semana:
            urgentes.append(pedido)
        else:
            normales.append(pedido)

    por_agendar.sort(key=lambda pedido: (pedido.fecha_solicitud, pedido.id))
    return TableroSemanal(activos, criticos, urgentes, normales, por_agendar)


def dia_peak(urgentes):
    """El día con más pedidos urgentes: `(fecha, cantidad)`, o `(None, 0)` si no hay.

    En un empate gana la fecha más próxima.
    """
    if not urgentes:
        return None, 0
    por_dia = Counter(pedido.fecha_entrega for pedido in urgentes)
    fecha = min(por_dia, key=lambda dia: (-por_dia[dia], dia))
    return fecha, por_dia[fecha]


def carga_de_la_semana(urgentes, hoy):
    """Las entregas de cada uno de los ocho días, de hoy a hoy + 7; los días sin entregas van con 0."""
    por_dia = Counter(pedido.fecha_entrega for pedido in urgentes)
    mas_exigente, _ = dia_peak(urgentes)
    dias = [hoy + timedelta(days=n) for n in range(DIAS_DE_LA_SEMANA + 1)]
    return [DiaDeCarga(dia, por_dia[dia], dia == mas_exigente) for dia in dias]


def tramos_de_presion(tablero):
    """Cómo se reparten los pedidos activos; los cuatro tramos suman el total."""
    return {
        'atrasados': len(tablero.criticos),
        'esta_semana': len(tablero.urgentes),
        'futuros': len(tablero.normales),
        'sin_fecha': len(tablero.por_agendar),     # en pantalla, «Por agendar»
    }
