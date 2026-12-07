"""Panel de control: la portada, que además dispara la mantención diaria (RDA-009, RDA-026) (07-01)."""
from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import render
from django.utils import timezone

from .. import base_datos
from ..mantencion import mantencion_si_corresponde
from ..models import Cliente, Pedido
from ..utils import limites_del_mes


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
    # 1. TARJETA 1 (VERDE): ÚLTIMO RESPALDO BD (Lectura de archivos, no BD)
    # ==========================================
    # 06-04 (P2): la misma función que la pantalla de estadísticas. Por la fecha del nombre, no la de
    # modificación; sin `emergencia_` ni vacíos. Sin consultas a la base.
    ultimo = base_datos.ultimo_respaldo(hoy=hoy)
    ultimo_respaldo_fecha = ultimo.momento if ultimo else None

    # =========================================================================
    # OPTIMIZACIÓN: 1 SOLA CONSULTA PARA TODAS LAS TARJETAS Y EL GRÁFICO
    # =========================================================================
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

    # Asignación de variables con fallback a 0
    criticos_count = conteos['criticos'] or 0
    urgentes_count = conteos['urgentes'] or 0
    pedidos_mes_count = conteos['mes_actual'] or 0

    total_pedidos = conteos['mes_actual'] or 0
    pendientes = conteos['mes_pendientes'] or 0
    en_proceso = conteos['mes_en_proceso'] or 0
    completados = conteos['mes_completados'] or 0

    # Cálculo de Porcentajes (Conic Gradient CSS)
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
    top_clientes = Cliente.objects.annotate(
        num_pedidos=Count('pedido')
    ).order_by('-num_pedidos')[:5]

    max_pedidos = top_clientes[0].num_pedidos if top_clientes else 1

    # ==========================================
    # 3. CONTEXTO
    # ==========================================
    context = {
        'ultimo_respaldo_fecha': ultimo_respaldo_fecha,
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

    return render(request, 'pedidos/dashboard.html', context)
