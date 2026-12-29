"""Estadísticas de pedidos y de pagos (07-01; las consultas viven en `selectors/estadisticas.py`, 07-02)."""
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils import timezone

from ..selectors import estadisticas as selectores


@login_required
def estadisticas_pedidos(request):
    """
    Vista de Analítica de Ventas y Pedidos.
    FASE 1 COMPLETADA: Fechas + Queries + Gráfico SVG.
    """
    # 1. Definir el "Ahora"
    hoy = timezone.localdate()  # Día de Chile (06-01, AUD-02-003)

    # ---------------------------------------------------------
    # B. CONSULTAS (KPIs): en el selector (07-02)
    # ---------------------------------------------------------
    kpis = selectores.kpis_de_pedidos(hoy)
    total_mes_actual = kpis['total_mes_actual']
    crecimiento_pct = kpis['crecimiento_pct']
    eficiencia_pct = kpis['eficiencia_pct']

    # ---------------------------------------------------------
    # C. DATOS PARA EL GRÁFICO (Enero a Diciembre del Año Actual)
    # ---------------------------------------------------------
    year_actual = str(hoy.year)

    # 1. Crear una plantilla de 12 meses en cero
    meses_nombres = ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun', 'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic']
    datos_anuales = [{'mes_idx': i, 'label': meses_nombres[i - 1], 'total': 0} for i in range(1, 13)]

    # 2. Una sola consulta (en el selector): 12 rangos de instantes de Chile con Count filtrado (06-01, D3).
    totales_por_mes = selectores.pedidos_por_mes(hoy.year)

    # 3. Fusionar datos reales con nuestra plantilla de 12 meses
    for dato in datos_anuales:
        dato['total'] = totales_por_mes[dato['mes_idx'] - 1]

    # ---------------------------------------------------------
    # D. LÓGICA SVG (GEOMETRÍA - Corregida): presentación pura, se queda en la vista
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
            # 15-08: el mismo punto en porcentaje, para los textos que van fuera del dibujo estirado.
            'px': f'{cx * 100 / canvas_width:g}',
            'py': f'{cy * 100 / canvas_height:g}',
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

    return render(request, 'pedidos/estadisticas/estadisticas_pedidos.html', context)


@login_required
def estadisticas_pagos(request):
    """
    Vista de Dashboard Financiero.
    Calcula KPIs, Barras de Progreso y Tabla de Deudores (ULTRA OPTIMIZADO).
    Las consultas (la «query maestra» con `con_saldos`, 05-02) viven en `selectors/estadisticas.py` (07-02).
    """

    # =========================================================================
    # SECCIÓN 1: KPIs (TARJETAS SUPERIORES) - Optimizado de 5 queries a 1
    # =========================================================================
    kpis = selectores.kpis_de_deuda()
    deuda_critica_total = kpis['deuda_critica_total']
    deuda_critica_cantidad = kpis['deuda_critica_cantidad']
    riesgo_total_monto = kpis['riesgo_total_monto']
    riesgo_cantidad = kpis['riesgo_cantidad']
    proyeccion_total = kpis['proyeccion_total']

    # =========================================================================
    # SECCIÓN 2: BARRAS DE PROGRESO - Optimizado de 3 queries a 1
    # =========================================================================
    agregados_activos = selectores.barras_de_progreso()

    total_activos = agregados_activos['total']
    pagados_count = agregados_activos['pagados']
    sin_abono_count = agregados_activos['sin_abono']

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
    # La consulta va sin evaluar: la plantilla la recorre (con `select_related('cliente')`).
    deudores_list = selectores.deudores()

    hoy = timezone.localdate()  # Día de Chile (06-01)

    # =========================================================================
    # NUEVO KPI: INGRESOS REALES DEL MES EN CURSO
    # =========================================================================
    ingresos_mes_actual = selectores.ingresos_del_mes(hoy)  # Mes de Chile (06-01, AUD-02-003)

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

    return render(request, 'pedidos/estadisticas/estadisticas_pagos.html', context)
