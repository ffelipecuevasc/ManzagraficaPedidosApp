"""Estadísticas de pedidos y de pagos (07-01)."""
from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q, Sum
from django.shortcuts import render
from django.utils import timezone

from ..consultas import con_saldos
from ..models import Pago, Pedido
from ..utils import limites_del_mes


@login_required
def estadisticas_pedidos(request):
    """
    Vista de Analítica de Ventas y Pedidos.
    FASE 1 COMPLETADA: Fechas + Queries + Gráfico SVG.
    """
    # 1. Definir el "Ahora"
    hoy = timezone.localdate()  # Día de Chile (06-01, AUD-02-003)

    # ---------------------------------------------------------
    # A. DEFINICIÓN DE RANGOS TEMPORALES (instantes de Chile, AGENTS.md regla 6)
    # ---------------------------------------------------------
    inicio_mes_actual, _ = limites_del_mes(hoy.year, hoy.month)
    mes_anterior = (hoy.replace(day=1) - timedelta(days=1))
    inicio_mes_anterior, _ = limites_del_mes(mes_anterior.year, mes_anterior.month)

    # ---------------------------------------------------------
    # B. CONSULTAS (KPIs)
    # ---------------------------------------------------------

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
    # ---------------------------------------------------------
    # C. DATOS PARA EL GRÁFICO (Enero a Diciembre del Año Actual)
    # ---------------------------------------------------------
    year_actual = str(hoy.year)

    # 1. Crear una plantilla de 12 meses en cero
    meses_nombres = ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun', 'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic']
    datos_anuales = [{'mes_idx': i, 'label': meses_nombres[i - 1], 'total': 0} for i in range(1, 13)]

    # 2. Una sola consulta: 12 rangos de instantes de Chile con Count filtrado (06-01, D3).
    #    Sin TruncMonth: la base no convierte zona horaria (AGENTS.md, regla 6; AUD-02-007).
    rangos = [limites_del_mes(hoy.year, mes) for mes in range(1, 13)]
    datos_bd = Pedido.objects.filter(
        fecha_solicitud__gte=rangos[0][0], fecha_solicitud__lt=rangos[11][1]
    ).aggregate(**{
        f'mes_{mes}': Count('id', filter=Q(fecha_solicitud__gte=inicio, fecha_solicitud__lt=fin))
        for mes, (inicio, fin) in enumerate(rangos, start=1)
    })

    # 3. Fusionar datos reales con nuestra plantilla de 12 meses
    for dato in datos_anuales:
        dato['total'] = datos_bd[f"mes_{dato['mes_idx']}"]

    # ---------------------------------------------------------
    # D. LÓGICA SVG (GEOMETRÍA - Corregida)
    # ---------------------------------------------------------
    puntos_svg = ""
    area_svg = ""
    lista_puntos = []

    # 1. Escala Vertical (Eje Y)
    valores = [d['total'] for d in datos_anuales]
    max_val = max(valores)
    max_y = max_val * 1.2 if max_val > 0 else 10  # 20% de aire arriba

    # 2. Configuración Canvas SVG (1000x400)
    canvas_height = 400
    canvas_width = 1000
    padding_top = 50
    padding_bottom = 50
    util_height = canvas_height - padding_top - padding_bottom

    # 3. Calcular Coordenadas exactas para los 12 meses
    cantidad_puntos = 12
    step_x = canvas_width / (cantidad_puntos - 1)
    coords = []

    for i, dato in enumerate(datos_anuales):
        cx = int(i * step_x)
        valor = float(dato['total'])
        cy = int((canvas_height - padding_bottom) - ((valor / max_y) * util_height))

        coords.append(f"{cx},{cy}")

        lista_puntos.append({
            'x': str(cx),
            'y': str(cy),
            'label': dato['label'],
            'valor': int(valor),
        })

    # 4. Construir Path SVG
    puntos_svg = "M " + " L ".join(coords)
    area_svg = f"{puntos_svg} V {canvas_height} H 0 Z"

    context = {
        # ... (Mantienes tus KPIs existentes aquí) ...
        'total_mes_actual': total_mes_actual,
        'crecimiento_pct': round(crecimiento_pct, 1),
        'eficiencia_pct': round(eficiencia_pct, 1),

        # Nuevas variables del Gráfico Anual
        'year_actual': year_actual,
        'puntos_svg': puntos_svg,
        'area_svg': area_svg,
        'lista_puntos': lista_puntos,
        'max_y_label': int(max_y),
        'mitad_y_label': int(max_y / 2)
    }

    return render(request, 'pedidos/estadisticas_pedidos.html', context)


@login_required
def estadisticas_pagos(request):
    """
    Vista de Dashboard Financiero.
    Calcula KPIs, Barras de Progreso y Tabla de Deudores (ULTRA OPTIMIZADO).
    """

    # =========================================================================
    # PASO 0: PREPARAR EL TERRENO (La "Query Maestra")
    # =========================================================================
    # 05-02: la misma anotación de siempre, ahora en `pedidos/consultas.py` para reutilizarla.
    pedidos_financieros = con_saldos(Pedido.objects.all())

    # =========================================================================
    # SECCIÓN 1: KPIs (TARJETAS SUPERIORES) - Optimizado de 5 queries a 1
    # =========================================================================
    kpis = pedidos_financieros.aggregate(
        deuda_critica_total=Sum('saldo_db', filter=Q(estado='TERMINADO', saldo_db__gt=0)),
        deuda_critica_cantidad=Count('id', filter=Q(estado='TERMINADO', saldo_db__gt=0)),
        riesgo_total_monto=Sum('valor_venta', filter=Q(estado='EN_PROCESO', pagado_db=0)),
        riesgo_cantidad=Count('id', filter=Q(estado='EN_PROCESO', pagado_db=0)),
        proyeccion_total=Sum('saldo_db', filter=Q(saldo_db__gt=0)),
    )

    deuda_critica_total = kpis['deuda_critica_total'] or 0
    deuda_critica_cantidad = kpis['deuda_critica_cantidad'] or 0
    riesgo_total_monto = kpis['riesgo_total_monto'] or 0
    riesgo_cantidad = kpis['riesgo_cantidad'] or 0
    proyeccion_total = kpis['proyeccion_total'] or 0

    # =========================================================================
    # SECCIÓN 2: BARRAS DE PROGRESO - Optimizado de 3 queries a 1
    # =========================================================================
    activos_qs = pedidos_financieros.exclude(estado='ENTREGADO')

    agregados_activos = activos_qs.aggregate(
        total=Count('id'),
        pagados=Count('id', filter=Q(saldo_db__lte=0)),
        sin_abono=Count('id', filter=Q(pagado_db=0))
    )

    total_activos = agregados_activos['total'] or 0
    pagados_count = agregados_activos['pagados'] or 0
    sin_abono_count = agregados_activos['sin_abono'] or 0

    if total_activos > 0:
        pct_pagados = int((pagados_count / total_activos) * 100)
        pct_sin_abono = int((sin_abono_count / total_activos) * 100)

        # Parciales es el remanente
        parcial_count = total_activos - (pagados_count + sin_abono_count)
        pct_parcial = 100 - (pct_pagados + pct_sin_abono)
        if pct_parcial < 0: pct_parcial = 0
    else:
        pct_pagados = pct_sin_abono = pct_parcial = 0
        pagados_count = sin_abono_count = parcial_count = 0

    # =========================================================================
    # SECCIÓN 3: TABLA DE GESTIÓN (TOP DEUDORES) - Optimizado (Cero N+1)
    # =========================================================================
    # CRÍTICO: Agregamos select_related('cliente') para que el HTML no bombardee la BD
    deudores_list = pedidos_financieros.filter(
        estado='TERMINADO',
        saldo_db__gt=0
    ).select_related('cliente').order_by('fecha_entrega')

    hoy = timezone.localdate()  # Día de Chile (06-01)

    # =========================================================================
    # NUEVO KPI: INGRESOS REALES DEL MES EN CURSO
    # =========================================================================
    inicio_mes, fin_mes = limites_del_mes(hoy.year, hoy.month)  # Mes de Chile (06-01, AUD-02-003)
    ingresos_mes_actual = Pago.objects.filter(fecha__gte=inicio_mes, fecha__lt=fin_mes).aggregate(total=Sum('monto'))['total'] or 0

    # =========================================================================
    # CONTEXTO FINAL
    # =========================================================================
    context = {
        'deuda_critica_total': deuda_critica_total,
        'deuda_critica_cantidad': deuda_critica_cantidad,
        'riesgo_total_monto': riesgo_total_monto,
        'riesgo_cantidad': riesgo_cantidad,
        'proyeccion_total': proyeccion_total,
        'ingresos_mes_actual': ingresos_mes_actual,
        'pct_pagados': pct_pagados,
        'count_pagados': pagados_count,
        'pct_parcial': pct_parcial,
        'count_parcial': parcial_count,
        'pct_sin_abono': pct_sin_abono,
        'count_sin_abono': sin_abono_count,
        'deudores_list': deudores_list,
        'hoy': hoy,
    }

    return render(request, 'pedidos/estadisticas_pagos.html', context)
