"""Selectores de las estadísticas de pedidos y de pagos (07-02).

Salieron de las vistas `estadisticas_pedidos` y `estadisticas_pagos` sin cambios en las consultas. La
geometría del gráfico SVG (presentación pura, sin base de datos) se queda en la vista. Las fechas entran
como parámetro, ya en hora de Chile (`AGENTS.md`, 8.6), y los filtros sobre fechas usan rangos de
instantes, nunca `__date` ni `TruncMonth` (`utils.limites_del_mes`).
"""
from datetime import timedelta

from django.db.models import Count, Q, Sum

from ..models import Pago, Pedido
from ..utils import limites_del_mes
from .pedidos import con_saldos


# ---------------------------------------------------------
# Estadísticas de pedidos
# ---------------------------------------------------------
def kpis_de_pedidos(hoy):
    """Pedidos del mes de `hoy`, crecimiento contra el mes anterior y eficiencia (3 consultas).

    Devuelve `total_mes_actual`, `crecimiento_pct` y `eficiencia_pct` sin redondear (la vista redondea a
    un decimal). La eficiencia es el porcentaje de los pedidos de este mes que ya están terminados.
    """
    # Definición de rangos temporales (instantes de Chile, AGENTS.md regla 6)
    inicio_mes_actual, _ = limites_del_mes(hoy.year, hoy.month)
    mes_anterior = (hoy.replace(day=1) - timedelta(days=1))
    inicio_mes_anterior, _ = limites_del_mes(mes_anterior.year, mes_anterior.month)

    # KPI 1: TOTAL PEDIDOS MES ACTUAL
    pedidos_mes_actual = Pedido.objects.filter(fecha_solicitud__gte=inicio_mes_actual)
    total_mes_actual = pedidos_mes_actual.count()

    # KPI 2: CRECIMIENTO VS MES ANTERIOR
    pedidos_mes_anterior = Pedido.objects.filter(
        fecha_solicitud__gte=inicio_mes_anterior, fecha_solicitud__lt=inicio_mes_actual
    ).count()

    if pedidos_mes_anterior > 0:
        crecimiento_pct = ((total_mes_actual - pedidos_mes_anterior) / pedidos_mes_anterior) * 100
    else:
        crecimiento_pct = 100 if total_mes_actual > 0 else 0

    # KPI 3: TASA DE EFICIENCIA (COMPLETADOS VS TOTALES DEL MES)
    # Cuántos de los pedidos de ESTE mes ya están terminados
    completados_mes = pedidos_mes_actual.filter(estado='TERMINADO').count()

    if total_mes_actual > 0:
        eficiencia_pct = (completados_mes / total_mes_actual) * 100
    else:
        eficiencia_pct = 0
    return {'total_mes_actual': total_mes_actual, 'crecimiento_pct': crecimiento_pct,
            'eficiencia_pct': eficiencia_pct}


def pedidos_por_mes(anio):
    """Cuántos pedidos se solicitaron en cada mes (enero a diciembre) de `anio`: doce cifras, una consulta.

    Una sola consulta: 12 rangos de instantes de Chile con `Count` filtrado (06-01, D3). Sin `TruncMonth`:
    la base no convierte zona horaria (AGENTS.md, regla 6; AUD-02-007).
    """
    rangos = [limites_del_mes(anio, mes) for mes in range(1, 13)]
    datos_bd = Pedido.objects.filter(
        fecha_solicitud__gte=rangos[0][0], fecha_solicitud__lt=rangos[11][1]
    ).aggregate(**{
        f'mes_{mes}': Count('id', filter=Q(fecha_solicitud__gte=inicio, fecha_solicitud__lt=fin))
        for mes, (inicio, fin) in enumerate(rangos, start=1)
    })
    return [datos_bd[f'mes_{mes}'] for mes in range(1, 13)]


# ---------------------------------------------------------
# Estadísticas de pagos
# ---------------------------------------------------------
def kpis_de_deuda():
    """Las cinco cifras de las tarjetas superiores en una consulta (la «query maestra», 05-02).

    `deuda_critica_total` y `deuda_critica_cantidad` (terminados con saldo), `riesgo_total_monto` y
    `riesgo_cantidad` (en proceso sin ningún pago) y `proyeccion_total` (todo saldo pendiente).
    """
    kpis = con_saldos(Pedido.objects.all()).aggregate(
        deuda_critica_total=Sum('saldo_db', filter=Q(estado='TERMINADO', saldo_db__gt=0)),
        deuda_critica_cantidad=Count('id', filter=Q(estado='TERMINADO', saldo_db__gt=0)),
        riesgo_total_monto=Sum('valor_venta', filter=Q(estado='EN_PROCESO', pagado_db=0)),
        riesgo_cantidad=Count('id', filter=Q(estado='EN_PROCESO', pagado_db=0)),
        proyeccion_total=Sum('saldo_db', filter=Q(saldo_db__gt=0)),
    )
    return {clave: valor or 0 for clave, valor in kpis.items()}


def barras_de_progreso():
    """Pedidos activos (sin los `ENTREGADO`): `total`, `pagados` y `sin_abono`, en una consulta."""
    activos_qs = con_saldos(Pedido.objects.all()).exclude(estado='ENTREGADO')

    agregados_activos = activos_qs.aggregate(
        total=Count('id'),
        pagados=Count('id', filter=Q(saldo_db__lte=0)),
        sin_abono=Count('id', filter=Q(pagado_db=0))
    )
    return {clave: valor or 0 for clave, valor in agregados_activos.items()}


def deudores():
    """Los pedidos terminados con saldo, por fecha de entrega y con el cliente cargado. Sin evaluar."""
    # Agregamos select_related('cliente') para que el HTML no bombardee la BD
    return con_saldos(Pedido.objects.all()).filter(
        estado='TERMINADO',
        saldo_db__gt=0
    ).select_related('cliente').order_by('fecha_entrega')


def ingresos_del_mes(hoy):
    """Lo pagado en el mes de `hoy` (mes de Chile, 06-01, AUD-02-003): la suma de los pagos, 0 si no hay."""
    inicio_mes, fin_mes = limites_del_mes(hoy.year, hoy.month)
    return Pago.objects.filter(fecha__gte=inicio_mes, fecha__lt=fin_mes).aggregate(total=Sum('monto'))['total'] or 0
