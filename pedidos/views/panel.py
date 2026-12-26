"""Panel de control: la portada, que además dispara la mantención diaria (RDA-009, RDA-026) (07-01)."""
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils import timezone

from .. import base_datos
from ..mantencion import mantencion_si_corresponde
from ..selectors.panel import clientes_con_mas_pedidos, indicadores_del_panel


# ==========================================
# PANEL DE CONTROL
# ==========================================
@login_required
def dashboard(request):
    # ==========================================
    # 0. MANTENCIÓN DIARIA
    # ==========================================
    # Única excepción a las reglas 5 y 8.10 (AGENTS.md; RDA-009 y RDA-026): la primera visita del
    # día de Chile ejecuta métricas, purga y respaldo (los días 1 y 15), cada paso aislado. Las
    # siguientes visitas no escriben. Nunca hace fallar al panel: un fallo queda en server.log.
    mantencion_si_corresponde(request)

    ahora = timezone.localtime()
    hoy = ahora.date()  # Día de Chile (06-01, AUD-02-003)

    # ==========================================
    # 1. TARJETA DEL ÚLTIMO RESPALDO BD (Lectura de archivos, no BD)
    # ==========================================
    # 06-04 (P2): la misma función que la pantalla de estadísticas. Por la fecha del nombre, no la de
    # modificación; sin `emergencia_` ni vacíos. Sin consultas a la base.
    ultimo = base_datos.ultimo_respaldo(hoy=hoy)
    ultimo_respaldo_fecha = ultimo.momento if ultimo else None
    ultimo_respaldo_dias = ultimo.dias if ultimo else None
    # El mismo criterio de alerta que la pantalla de la base de datos (15-04).
    respaldo_en_alerta = ultimo is None or ultimo.dias > base_datos.DIAS_ALERTA_RESPALDO

    # =========================================================================
    # OPTIMIZACIÓN: 1 SOLA CONSULTA PARA TODAS LAS TARJETAS Y EL GRÁFICO (en el selector, 07-02)
    # =========================================================================
    conteos = indicadores_del_panel(hoy)

    # Asignación de variables (el selector ya deja en 0 lo que no hay)
    criticos_count = conteos['criticos']
    urgentes_count = conteos['urgentes']
    pedidos_mes_count = conteos['mes_actual']

    total_pedidos = conteos['mes_actual']
    pendientes = conteos['mes_pendientes']
    en_proceso = conteos['mes_en_proceso']
    completados = conteos['mes_completados']

    # Cálculo de porcentajes y de los cortes del gráfico circular (SVG)
    if total_pedidos > 0:
        pct_pendientes = (pendientes / total_pedidos) * 100
        pct_en_proceso = (en_proceso / total_pedidos) * 100
        stop_1 = pct_pendientes
        stop_2 = pct_pendientes + pct_en_proceso
    else:
        stop_1 = 0
        stop_2 = 0

    pct_text_pendientes = round((pendientes / total_pedidos * 100)) if total_pedidos > 0 else 0
    pct_text_proceso = round((en_proceso / total_pedidos * 100)) if total_pedidos > 0 else 0
    pct_text_completados = round((completados / total_pedidos * 100)) if total_pedidos > 0 else 0

    # ==========================================
    # B. Datos para Gráfico de Barras (Top Clientes Histórico)
    # ==========================================
    top_clientes = clientes_con_mas_pedidos()

    max_pedidos = top_clientes[0].num_pedidos if top_clientes else 1

    # ==========================================
    # 3. CONTEXTO
    # ==========================================
    context = {
        'ultimo_respaldo_fecha': ultimo_respaldo_fecha,
        'ultimo_respaldo_dias': ultimo_respaldo_dias,
        'respaldo_en_alerta': respaldo_en_alerta,
        'criticos_count': criticos_count,
        'urgentes_count': urgentes_count,
        'pedidos_mes_count': pedidos_mes_count,
        'fecha_actual': ahora,
        'total_pedidos': total_pedidos,
        'pendientes': pendientes,
        'en_proceso': en_proceso,
        'completados': completados,
        'donut_stop_1': stop_1,
        'donut_stop_2': stop_2,
        'pct_pendientes': pct_text_pendientes,
        'pct_proceso': pct_text_proceso,
        'pct_completados': pct_text_completados,
        'top_clientes': top_clientes,
        'max_pedidos': max_pedidos,
    }

    return render(request, 'pedidos/panel/dashboard.html', context)
