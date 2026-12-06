from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, login_not_required, user_passes_test
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.contrib import messages
from django.core.files.storage import FileSystemStorage
from django.db.models import Q, Count, Sum, F, ProtectedError, Value, IntegerField
from django.db.models.functions import Coalesce
from django.http import Http404, JsonResponse, FileResponse, HttpResponse
from django.views.decorators.http import require_POST, require_safe, require_http_methods
from django.utils import timezone
from django.template.loader import render_to_string
from django.db import transaction
from .models import Pedido, Cliente, Cotizacion, Producto, ItemPedido, ItemCotizacion, HistorialBD, Pago, RegistroEvento
from .forms import PedidoForm, PedidoEdicionForm, ClienteForm, CotizacionForm, ProductoForm, PagoForm, ConversionCotizacionForm, ReabrirPedidoForm
from .eventos import registrar_evento
from .consultas import con_saldos
from . import base_datos, envio_unico
from .mantencion import mantencion_si_corresponde
from .disco import formatear_mib
from .utils import (generar_respaldo_mysql, restaurar_bd_mysql,
                    volcado_valido, TOPE_VOLCADO_BYTES, PREFIJO_EMERGENCIA, limites_del_mes,
                    clasificar_respaldos, listar_respaldos, momento_del_respaldo, momento_descargable,
                    RESPALDOS_RECIENTES, DIAS_DE_PROTECCION)
from datetime import timedelta, datetime
from django.conf import settings
import json
import logging
from decimal import Decimal, InvalidOperation
import os

logger = logging.getLogger(__name__)

# Restauración endurecida (04-04): textos fijos, sin detalles técnicos.
TEXTO_VOLCADO_INVALIDO = ('El archivo no es un respaldo válido de esta aplicación (o supera los 20 MB). '
                          'No se tocó la base.')
TEXTO_CONFIRMACION = 'Para restaurar, escribe RESTAURAR en el campo de confirmación. No se tocó la base.'

# Fallos de un ítem que el servidor devuelve al formulario en vez de la página 500 (03-04, decisión 3-B).
# Son las cinco causas medidas en las pruebas: producto inexistente, JSON inválido, clave ausente y
# cantidad o precio no numéricos. Cualquier otra excepción sigue yendo a la página 500 (RDA-019).
ERRORES_DE_ITEM = (json.JSONDecodeError, KeyError, TypeError, ValueError, Producto.DoesNotExist)

# Textos aprobados por el desarrollador el 2026-11-04.
TEXTO_ITEM_FALLIDO = ('No pudimos guardar el detalle de productos. Lo que escribiste sigue en pantalla: '
                      'revísalo y vuelve a guardar. Si el problema sigue, avisa en qué pantalla estabas y a qué hora.')
TEXTO_IMAGEN = 'Vuelve a elegir la imagen de referencia: el navegador no la conserva.'
TEXTO_FORMULARIO_VENCIDO = 'Este formulario venció y no se guardó. Revisa los datos y vuelve a guardar.'
# Aprobado por el desarrollador el 2026-12-01 (14-06, D1 A, AUD-05-037).
TEXTO_ABONO_AL_EDITAR = 'Los pagos no se registran al editar. Usa "Ingresar Pago" en el detalle del pedido'


def _avisar_formulario_vencido(request):
    """Un envío sin token válido no crea nada: se deja una línea INFO (sin el contenido) y se avisa al usuario."""
    logger.info('Envío sin token válido; no se guardó nada', extra={'request': request})
    messages.error(request, TEXTO_FORMULARIO_VENCIDO)


def _abono_devuelto(request):
    """El abono que escribió el usuario, para devolverlo al formulario de creación (03-04).

    Solo si es un número mayor que 0, la misma condición con que `index.js` habilita el método de pago:
    un `<select>` deshabilitado no se envía y el pedido se guardaría sin su pago inicial.
    """
    crudo = request.POST.get('abono_inicial', '').strip()
    try:
        abono = Decimal(crudo)
    except InvalidOperation:
        return ''
    return crudo if abono.is_finite() and abono > 0 else ''


def _avisar_si_se_pierde_la_imagen(request):
    """El navegador no vuelve a rellenar un campo de archivo: si traía una imagen, se avisa."""
    if 'imagen_referencia' in request.FILES:
        messages.error(request, TEXTO_IMAGEN)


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

# ==========================================
# FUNCIÓN AUXILIAR - Para determinar estado de pago
# ==========================================
def actualizar_estado_pago_pedido(pedido):
    """Recalcula y guarda el estado financiero del pedido basado en sus pagos.

    Se llama dentro del mismo `transaction.atomic` que escribe el pago o el valor de venta
    (03-03, AUD-02-004). Guarda solo `estado_pago`, para no pisar otros campos con valores viejos.
    """
    if pedido.saldo_pendiente <= 0:
        pedido.estado_pago = 'PAGADO'
    elif pedido.total_pagado_real > 0:
        pedido.estado_pago = 'PARCIAL'
    else:
        pedido.estado_pago = 'PENDIENTE'
    pedido.save(update_fields=['estado_pago'])

# ==========================================
# GESTIÓN DE PEDIDOS
# ==========================================

@login_required
def crear_pedido(request):
    cliente_form = ClienteForm()
    productos_disponibles = Producto.objects.all().order_by('nombre')
    clientes = Cliente.objects.all()
    estado_envio, token = None, None

    if request.method == 'POST':
        # Envío único (03-04, AUD-04-001): un envío repetido termina en el pedido ya creado.
        estado_envio, token, ya_creado = envio_unico.estado(request, 'pedido')
        if estado_envio == envio_unico.USADO:
            return redirect('detalle_pedido', pk=ya_creado)

        form = PedidoForm(request.POST, request.FILES)

        if estado_envio == envio_unico.INVALIDO:
            _avisar_formulario_vencido(request)
        elif form.is_valid():
            try:
                with transaction.atomic():
                    # 1. Guardar el Pedido (Padre) - REGLA DE ORO: Legacy en 0
                    pedido = form.save(commit=False)
                    pedido.creado_por = request.user

                    # Calculamos el estado de pago inicial (PENDIENTE por defecto)
                    # Como el abono va a la tabla Pago, el pedido nace "debiendo el 100%" técnicamente
                    # hasta que consultemos la tabla Pago, pero por ahora lo dejamos limpio.
                    pedido.estado_pago = 'PENDIENTE'

                    pedido.save()

                    # 2. Procesar los Ítems (Hijos)
                    # Si un ítem falla, la excepción sale del bloque atomic: se revierte todo (pedido, ítems
                    # y pago) (03-02, RDA-019). Las causas conocidas las atiende el except de más abajo
                    # (03-04); cualquier otra excepción responde 500 con la traza en server.log.
                    items_json = request.POST.get('items_json')
                    if items_json:
                        data_items = json.loads(items_json)
                        for item in data_items:
                            producto_obj = Producto.objects.get(pk=item['producto_id'])
                            ItemPedido.objects.create(
                                pedido=pedido,
                                producto=producto_obj,
                                cantidad=float(item['cantidad']),
                                precio_unitario=int(item['precio_unitario'])
                            )

                    # 3. Lógica de Pago (CORREGIDA: Variable segura y flujo directo)
                    # Extraemos el valor del formulario de manera segura
                    abono_inicial = form.cleaned_data.get('abono_inicial')

                    # Si el usuario ingresó un monto, creamos el registro en la tabla Pago
                    if abono_inicial and abono_inicial > 0:
                        # Capturar el metodo desde el HTML
                        metodo_seleccionado = request.POST.get('metodo_pago', 'EFECTIVO')

                        # Crear el registro de Pago (Aquí vive el dato real)
                        Pago.objects.create(
                            pedido=pedido,
                            monto=abono_inicial,
                            metodo=metodo_seleccionado,
                            fecha=timezone.now(),
                            registrado_por=request.user,
                            nota='Abono inicial al crear pedido'
                        )

                        # El estado financiero sigue al pago, dentro de la misma transacción (03-03, R10).
                        actualizar_estado_pago_pedido(pedido)

                        # OJO: NO actualizamos pedido.valor_abonado.
                        # Se mantiene en 0 como solicitaste.

                    # Evento de auditoría (01-04): se escribe cuando la transacción se confirma.
                    con_abono = ' con abono inicial' if abono_inicial and abono_inicial > 0 else ''
                    registrar_evento('pedido_creado', request.user, 'pedido', pedido.pk,
                                     f'Pedido #{pedido.pk} creado{con_abono}')

                envio_unico.consumir(request, token, pedido.pk)
                return redirect('detalle_pedido', pk=pedido.pk)
            except ERRORES_DE_ITEM:
                # Un ítem no se pudo guardar: el atomic ya revirtió todo. Se registra con la traza y se
                # devuelve el formulario con lo que escribió el usuario (03-04, decisiones 3-B y 4-A).
                logger.exception('Un ítem del pedido no se pudo guardar', extra={'request': request})
                messages.error(request, TEXTO_ITEM_FALLIDO)
                # El guardado llegó a asignar un pk al objeto en memoria: se vuelve a armar el formulario.
                form = PedidoForm(request.POST)

        else:
            # Solo los nombres de los campos: los mensajes pueden repetir lo que escribió el usuario.
            logger.info('Formulario de pedido inválido; campos con error: %s',
                        ', '.join(sorted(form.errors)), extra={'request': request})

        _avisar_si_se_pierde_la_imagen(request)
    else:
        form = PedidoForm()

    context = {
        'form': form,
        'cliente_form': cliente_form,
        'productos_disponibles': productos_disponibles,
        'clientes': clientes,
        'productos': productos_disponibles,
        # Lo que el usuario ya armó (03-04, decisión 4-A): los ítems y el método del abono.
        'items_json': request.POST.get('items_json', ''),
        'metodo_pago': request.POST.get('metodo_pago', ''),
        'abono_devuelto': _abono_devuelto(request),
        # El token que ya trajo el envío sigue valiendo mientras no se guarde; si no, uno nuevo.
        'token_envio': token if estado_envio == envio_unico.NUEVO else envio_unico.emitir(request, 'pedido'),
    }

    return render(request, 'pedidos/pedido_form.html', context)

@login_required
def editar_pedido(request, pk):
    # Pagado y saldo anotados en la misma consulta del pedido (05-02), para mostrarlos en solo lectura (14-06, D3 A).
    pedido = get_object_or_404(con_saldos(Pedido.objects.all()), pk=pk)
    productos_disponibles = Producto.objects.all().order_by('nombre')

    if request.method == 'POST':
        form = PedidoEdicionForm(request.POST, request.FILES, instance=pedido)
        if _abono_devuelto(request):
            # 14-06 (D1 A, AUD-05-037): la edición no registra pagos. Un abono mayor que 0 (una página
            # abierta antes del despliegue) se rechaza con aviso y no se guarda nada: antes se perdía
            # en silencio. Vacío, 0 o un valor no numérico no lo activan y el pedido se guarda.
            logger.info('Edición de pedido con abono; no se guardó nada', extra={'request': request})
            messages.error(request, TEXTO_ABONO_AL_EDITAR)
        elif form.is_valid():
            # El pedido, el borrado y la recreación de ítems y el estado financiero son una sola
            # unidad (03-03, RDA-019). Si algo falla, la excepción sale del bloque atomic: quedan los
            # ítems y el valor anteriores y no se escribe el evento. Las causas conocidas de un ítem
            # fallido las atiende el except (03-04); cualquier otra responde 500 con la traza.
            try:
                with transaction.atomic():
                    pedido = form.save()

                    items_json = request.POST.get('items_json')
                    if items_json:
                        pedido.items.all().delete()  # Borrón
                        data_items = json.loads(items_json)
                        for item in data_items:
                            producto_obj = Producto.objects.get(pk=item['producto_id'])
                            ItemPedido.objects.create(
                                pedido=pedido,
                                producto=producto_obj,
                                cantidad=float(item['cantidad']),
                                precio_unitario=int(item['precio_unitario'])
                            )

                    # El valor de venta pudo cambiar (R11).
                    actualizar_estado_pago_pedido(pedido)
                    registrar_evento('pedido_modificado', request.user, 'pedido', pedido.pk,
                                     f'Pedido #{pedido.pk} modificado')
                # Redirigir al detalle del pedido editado
                return redirect('detalle_pedido', pk=pedido.pk)
            except ERRORES_DE_ITEM:
                # Un ítem no se pudo guardar: el atomic ya revirtió todo y la base conserva los ítems y el
                # valor anteriores. Se devuelve el formulario con lo que escribió el usuario (03-04, 3-B y 4-A).
                logger.exception('Un ítem del pedido no se pudo guardar al editar', extra={'request': request})
                messages.error(request, TEXTO_ITEM_FALLIDO)
        _avisar_si_se_pierde_la_imagen(request)
    else:
        form = PedidoEdicionForm(instance=pedido)

    # --- NUEVO: PRE-CARGA DE ÍTEMS PARA EL FRONTEND ---
    items_list = []
    for item in pedido.items.all():
        items_list.append({
            'producto_id': item.producto.id,
            'nombre': item.producto.nombre,
            'unidad': item.producto.get_unidad_display(),
            'cantidad': float(item.cantidad),
            'precio_unitario': item.precio_unitario,
            'subtotal': int(round(item.cantidad * item.precio_unitario))
        })
    # --------------------------------------------------

    # Si el formulario vuelve con un error, van los ítems que el usuario envió y no los de la base
    # (03-04, decisión 4-A). Sin ítems en el envío, quedan los de la base.
    items_json = request.POST.get('items_json') or json.dumps(items_list)

    return render(request, 'pedidos/pedido_form.html', {
        'form': form,
        'productos_disponibles': productos_disponibles,
        'items_json': items_json,  # ¡Aquí enviamos los datos al HTML!
        # Solo lectura (14-06, D3 A): una consulta para todos los pagos, sin importar cuántos sean.
        'pedido_finanzas': pedido,
        'pagos': list(pedido.pagos.all()),
    })

@login_required
def eliminar_pedido(request, pk):
    # 04-10: con pagos, se informa cuántos y cuánto suman y se exige escribir ELIMINAR.
    # El agregado va en la misma consulta del pedido (sin consulta adicional).
    con_pagos = Pedido.objects.annotate(
        cantidad_pagos=Count('pagos'),
        total_pagos=Coalesce(Sum('pagos__monto'), Value(0)),
    )
    error = None
    if request.method == 'POST':
        vistos = request.POST.get('pagos_vistos')
        confirmacion = request.POST.get('confirmacion', '').strip()
        with transaction.atomic():
            # Recuento, comprobación y borrado en el mismo atomic (regla 8.3).
            pedido = get_object_or_404(con_pagos, pk=pk)
            cantidad = pedido.cantidad_pagos
            if (vistos is not None or cantidad > 0) and vistos != str(cantidad):
                error = 'cambio'
            elif cantidad > 0 and confirmacion != 'ELIMINAR':
                error = 'confirmacion'
            else:
                pedido.delete()
                if cantidad:
                    detalle = f'con {cantidad} pago' + ('s' if cantidad != 1 else '')
                else:
                    detalle = 'sin pagos'
                # Solo la cantidad, nunca el monto (models.py, RegistroEvento).
                registrar_evento('pedido_eliminado', request.user, 'pedido', pk,
                                 f'Pedido #{pk} eliminado, {detalle}')
        if error is None:
            return redirect('lista_pedidos')
    else:
        pedido = get_object_or_404(con_pagos, pk=pk)
    return render(request, 'pedidos/pedido_confirm_delete.html', {'pedido': pedido, 'error': error})

@login_required
def detalle_pedido(request, pk):
    # 05-02: el pagado y el saldo vienen anotados en la misma consulta (antes, 3 consultas extra).
    pedido = get_object_or_404(con_saldos(Pedido.objects.all()), pk=pk)
    return render(request, 'pedidos/pedido_detail.html', {'pedido': pedido})

@login_required
@require_POST  # Solo POST con CSRF (04-01, AUD-02-006); más interno para que un anónimo vaya al acceso.
def cambiar_estado_pedido(request, pk, nuevo_estado):
    pedido = get_object_or_404(Pedido, pk=pk)

    # Validar que el nuevo estado sea una opción válida
    opciones_validas = [opcion[0] for opcion in Pedido.ESTADO_CHOICES]

    if nuevo_estado in opciones_validas:
        estado_anterior = pedido.estado
        pedido.estado = nuevo_estado
        pedido.save()
        if estado_anterior != nuevo_estado:
            registrar_evento('pedido_estado_cambiado', request.user, 'pedido', pedido.pk,
                             f'Pedido #{pedido.pk}: {estado_anterior} -> {nuevo_estado}')

    return redirect('detalle_pedido', pk=pk)

@login_required
def lista_pedidos(request):
    # =========================================================================
    # OPTIMIZACIÓN 1: Unificar las 4 consultas de conteo en 1 sola (aggregate)
    # =========================================================================
    conteos = Pedido.objects.aggregate(
        total=Count('id'),
        pendientes=Count('id', filter=Q(estado='PENDIENTE')),
        en_proceso=Count('id', filter=Q(estado='EN_PROCESO')),
        completados=Count('id', filter=Q(estado='TERMINADO'))
    )

    total_pedidos = conteos['total'] or 0
    pendientes = conteos['pendientes'] or 0
    en_proceso = conteos['en_proceso'] or 0
    completados = conteos['completados'] or 0

    # =========================================================================
    # OPTIMIZACIÓN 2: Prevenir N+1 usando select_related('cliente')
    # =========================================================================
    # Base QuerySet: Trae los pedidos Y los clientes asociados en un solo viaje.
    pedidos = Pedido.objects.select_related('cliente').all()

    # 2. Lógica de Ordenamiento (Sorting)
    orden = request.GET.get('orden', '-fecha_solicitud')  # Default: Lo más nuevo primero

    campos_permitidos = [
        'cliente__nombre', '-cliente__nombre',
        'estado', '-estado',
        'fecha_entrega', '-fecha_entrega',
        'fecha_solicitud', '-fecha_solicitud',
        'id', '-id'
    ]

    if orden in campos_permitidos:
        pedidos = pedidos.order_by(orden)
    else:
        pedidos = pedidos.order_by('-fecha_solicitud')

    # 3. Filtros Existentes (Estado)
    estado_filter = request.GET.get('estado')
    if estado_filter:
        pedidos = pedidos.filter(estado=estado_filter)

    # 4. Búsqueda - Solo Cliente y Teléfono
    busqueda = request.GET.get('busqueda')
    if busqueda:
        pedidos = pedidos.filter(
            Q(cliente__nombre__icontains=busqueda) |
            Q(cliente__telefono__icontains=busqueda)
        )

    # 5. Paginación
    paginator = Paginator(pedidos, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'total_pedidos': total_pedidos,
        'pendientes': pendientes,
        'en_proceso': en_proceso,
        'completados': completados,
        'pedidos': page_obj,
        'page_obj': page_obj,
        'busqueda': busqueda,
        'estado_filter': estado_filter,
        'orden': orden,
        'is_paginated': page_obj.has_other_pages(),
    }

    return render(request, 'pedidos/pedido_list.html', context)

@login_required
@require_http_methods(['GET', 'HEAD', 'POST'])
def duplicar_pedido(request, pk):
    """Reabrir Pedido (14-02, AUD-05-012).

    GET solo muestra la página que pide la fecha de entrega (D4); no escribe (regla 8.5). Es una
    excepción al «solo POST» de la 04-01, como P1. POST valida la fecha y crea el pedido nuevo con
    los ítems del original (producto, cantidad y precio unitario, D1), sin pagos, con el mismo
    `valor_venta` (D3), en estado PENDIENTE y con quien reabre como autor (04-01, AUD-02-028).
    """
    # Cliente y cantidad de ítems en la misma consulta del pedido (regla 8.12).
    original = get_object_or_404(
        Pedido.objects.select_related('cliente').annotate(cantidad_items=Count('items')), pk=pk)
    form = ReabrirPedidoForm(request.POST if request.method == 'POST' else None)

    if request.method == 'POST' and form.is_valid():
        # Pedido e ítems en una sola transacción (regla 8.3): si falla la copia, no queda nada.
        # El evento usa on_commit, así que tampoco queda evento.
        with transaction.atomic():
            nuevo_pedido = Pedido.objects.create(
                cliente=original.cliente,
                resumen_pedido=original.resumen_pedido,
                detalles_pedido=original.detalles_pedido,
                valor_venta=original.valor_venta,
                estado='PENDIENTE',
                fecha_entrega=form.cleaned_data['fecha_entrega'],
                imagen_referencia=original.imagen_referencia,  # misma ruta, sin copiar el archivo
                creado_por=request.user,
            )
            ItemPedido.objects.bulk_create([
                ItemPedido(pedido=nuevo_pedido, producto_id=item.producto_id,
                           cantidad=item.cantidad, precio_unitario=item.precio_unitario)
                for item in original.items.all()
            ])
            registrar_evento('pedido_duplicado', request.user, 'pedido', nuevo_pedido.pk,
                             f'Pedido #{nuevo_pedido.pk} duplicado desde el pedido #{original.pk}')
        return redirect('detalle_pedido', pk=nuevo_pedido.pk)

    return render(request, 'pedidos/pedido_duplicar.html', {'pedido': original, 'form': form})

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

# ==========================================
# GESTIÓN DE CLIENTES
# ==========================================
@login_required
def lista_clientes(request):
    # Anotar clientes con el total de pedidos
    clientes = Cliente.objects.annotate(total_pedidos=Count('pedido'))

    # Búsqueda
    busqueda = request.GET.get('busqueda')
    if busqueda:
        clientes = clientes.filter(
            Q(nombre__icontains=busqueda) |
            Q(email__icontains=busqueda) |
            Q(telefono__icontains=busqueda)
        )

    # Calcular clientes activos (aquellos con más de 0 pedidos)
    # Nota: Usamos la lista anotada para filtrar en Python o hacemos otra query.
    # Para eficiencia, podemos contar sobre el QuerySet anotado:
    clientes_activos = clientes.filter(total_pedidos__gt=0).count()

    # Obtener el cliente top (con más pedidos)
    top_cliente = clientes.order_by('-total_pedidos').first()

    context = {
        'clientes': clientes,
        'clientes_activos': clientes_activos,
        'clientes_nuevos': 0,  # Placeholder
        'top_cliente': top_cliente,
        'busqueda': busqueda,
    }
    return render(request, 'pedidos/cliente_list.html', context)

@login_required
def crear_cliente(request):
    if request.method == 'POST':
        form = ClienteForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('lista_clientes')
    else:
        form = ClienteForm()

    return render(request, 'pedidos/cliente_form.html', {'form': form})

@login_required
def editar_cliente(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    if request.method == 'POST':
        form = ClienteForm(request.POST, instance=cliente)
        if form.is_valid():
            form.save()
            return redirect('lista_clientes')
    else:
        form = ClienteForm(instance=cliente)

    return render(request, 'pedidos/cliente_form.html', {'form': form})

@login_required
def eliminar_cliente(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    error = None
    if request.method == 'POST':
        # 04-06: Pedido.cliente y Cotizacion.cliente son PROTECT. delete() abre y revierte su
        # propia transacción; el ProtectedError se captura fuera de ella (AGENTS.md, regla 8.3).
        # El rechazo no registra evento (D3): no cambió ningún dato.
        try:
            cliente.delete()
        except ProtectedError:
            error = ('No se puede eliminar este cliente porque tiene pedidos o cotizaciones registrados. '
                     'Para conservar su historial, no está permitido borrarlo.')
        else:
            registrar_evento('cliente_eliminado', request.user, 'cliente', pk, f'Cliente #{pk} eliminado')
            return redirect('lista_clientes')
    return render(request, 'pedidos/cliente_confirm_delete.html', {'cliente': cliente, 'error': error})

@login_required
@require_POST
def api_crear_cliente_rapido(request):
    form = ClienteForm(request.POST)
    if form.is_valid():
        cliente = form.save()
        return JsonResponse({
            'success': True,
            'id': cliente.id,
            'nombre': cliente.nombre,
            'telefono': cliente.telefono
        })
    else:
        return JsonResponse({
            'success': False,
            'errors': form.errors
        })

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

# ==========================================
# GESTIÓN DE COTIZACIONES
# ==========================================

@login_required
def lista_cotizaciones(request):
    # 1. Base QuerySet
    cotizaciones = Cotizacion.objects.all().order_by('-created_at')

    # 2. Filtros (Estado)
    estado_filter = request.GET.get('estado')
    if estado_filter:
        cotizaciones = cotizaciones.filter(estado=estado_filter)

    # 3. Búsqueda
    busqueda = request.GET.get('busqueda')
    if busqueda:
        filtro = Q(cliente__nombre__icontains=busqueda) | Q(resumen__icontains=busqueda)
        # 14-04: también por folio exacto, con o sin «#» delante.
        numero = busqueda.strip().lstrip('#').strip()
        if numero.isdigit():
            filtro |= Q(folio=int(numero))
        cotizaciones = cotizaciones.filter(filtro)

    # 4. Paginación
    paginator = Paginator(cotizaciones, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'cotizaciones': page_obj,
        'page_obj': page_obj,
        'busqueda': busqueda,
        'estado_filter': estado_filter,
        'is_paginated': page_obj.has_other_pages(),
    }
    return render(request, 'pedidos/cotizacion_list.html', context)

@login_required
def crear_cotizacion(request):
    # Inicializamos ClienteForm por si queremos crear cliente rápido (igual que en Pedidos)
    cliente_form = ClienteForm()
    # NECESARIO: Cargar productos para que el Select2 funcione en el template
    productos_disponibles = Producto.objects.all().order_by('nombre')

    estado_envio, token = None, None

    if request.method == 'POST':
        # Envío único (03-04, AUD-04-001): un envío repetido termina en la cotización ya creada.
        estado_envio, token, ya_creada = envio_unico.estado(request, 'cotizacion')
        if estado_envio == envio_unico.USADO:
            return redirect('detalle_cotizacion', pk=ya_creada)

        form = CotizacionForm(request.POST)
        if estado_envio == envio_unico.INVALIDO:
            _avisar_formulario_vencido(request)
        elif form.is_valid():
            # La cotización y sus ítems son una sola unidad (03-03, RDA-019). Si un ítem falla, la
            # excepción sale del bloque atomic y se revierte todo. Las causas conocidas las atiende el
            # except (03-04); cualquier otra responde 500 con la traza en server.log.
            try:
                with transaction.atomic():
                    cotizacion = form.save()

                    # --- Guardar Ítems (Espejo de crear_pedido) ---
                    items_json = request.POST.get('items_json')
                    if items_json:
                        data_items = json.loads(items_json)
                        for item in data_items:
                            # item es: {'producto_id': '5', 'cantidad': 2, 'precio_unitario': 15000, ...}
                            producto_obj = Producto.objects.get(pk=item['producto_id'])

                            ItemCotizacion.objects.create(
                                cotizacion=cotizacion,
                                producto=producto_obj,
                                cantidad=float(item['cantidad']),
                                precio_unitario=int(item['precio_unitario'])
                            )
                    # -----------------------------------------------

                # Redirigimos al detalle para revisar antes de "enviar"
                envio_unico.consumir(request, token, cotizacion.pk)
                return redirect('detalle_cotizacion', pk=cotizacion.pk)
            except ERRORES_DE_ITEM:
                # Un ítem no se pudo guardar: el atomic ya revirtió todo (03-04, decisiones 3-B y 4-A).
                logger.exception('Un ítem de la cotización no se pudo guardar', extra={'request': request})
                messages.error(request, TEXTO_ITEM_FALLIDO)
                # El guardado llegó a asignar un pk al objeto en memoria: se vuelve a armar el formulario.
                form = CotizacionForm(request.POST)
    else:
        form = CotizacionForm(initial={'fecha_emision': timezone.localdate()})

    return render(request, 'pedidos/cotizacion_form.html', {
        'form': form,
        'cliente_form': cliente_form,
        'productos_disponibles': productos_disponibles,
        'fecha_hoy': timezone.localdate().isoformat(),
        # Lo que el usuario ya armó, si el formulario vuelve con un error (03-04, decisión 4-A).
        'items_json': request.POST.get('items_json', ''),
        'token_envio': token if estado_envio == envio_unico.NUEVO else envio_unico.emitir(request, 'cotizacion'),
    })

@login_required
def editar_cotizacion(request, pk):
    cotizacion = get_object_or_404(Cotizacion, pk=pk)
    productos_disponibles = Producto.objects.all().order_by('nombre')

    if cotizacion.estado == 'ACEPTADA':
        return redirect('detalle_cotizacion', pk=pk)

    if request.method == 'POST':
        form = CotizacionForm(request.POST, instance=cotizacion)
        if form.is_valid():
            # Borrar y recrear los ítems va junto con el guardado de la cotización (03-03, RDA-019):
            # si algo falla, la excepción sale del bloque y quedan los ítems y el valor anteriores.
            try:
                with transaction.atomic():
                    cotizacion = form.save()

                    items_json = request.POST.get('items_json')
                    if items_json:
                        cotizacion.items.all().delete()
                        data_items = json.loads(items_json)
                        for item in data_items:
                            producto_obj = Producto.objects.get(pk=item['producto_id'])
                            ItemCotizacion.objects.create(
                                cotizacion=cotizacion,
                                producto=producto_obj,
                                cantidad=float(item['cantidad']),
                                precio_unitario=int(item['precio_unitario'])
                            )
                return redirect('detalle_cotizacion', pk=pk)
            except ERRORES_DE_ITEM:
                # Un ítem no se pudo guardar: el atomic ya revirtió todo y la base conserva los ítems y el
                # valor anteriores. Se devuelve el formulario con lo que escribió el usuario (03-04, 3-B y 4-A).
                logger.exception('Un ítem de la cotización no se pudo guardar al editar',
                                 extra={'request': request})
                messages.error(request, TEXTO_ITEM_FALLIDO)
    else:
        form = CotizacionForm(instance=cotizacion)

    # --- NUEVO: PRE-CARGA DE ÍTEMS ---
    items_list = []
    for item in cotizacion.items.all():
        items_list.append({
            'producto_id': item.producto.id,
            'nombre': item.producto.nombre,
            'unidad': item.producto.get_unidad_display(),
            'cantidad': float(item.cantidad),
            'precio_unitario': item.precio_unitario,
            'subtotal': int(round(item.cantidad * item.precio_unitario))
        })
    # ---------------------------------

    # Si el formulario vuelve con un error, van los ítems que el usuario envió y no los de la base
    # (03-04, decisión 4-A). Sin ítems en el envío, quedan los de la base.
    items_json = request.POST.get('items_json') or json.dumps(items_list)

    return render(request, 'pedidos/cotizacion_form.html', {
        'form': form,
        'productos_disponibles': productos_disponibles,
        'fecha_hoy': timezone.localdate().isoformat(),
        'items_json': items_json  # ¡Enviamos los datos!
    })

@login_required
def detalle_cotizacion(request, pk):
    cotizacion = get_object_or_404(Cotizacion, pk=pk)
    return render(request, 'pedidos/cotizacion_detail.html', {'cotizacion': cotizacion})

@login_required
def eliminar_cotizacion(request, pk):
    cotizacion = get_object_or_404(Cotizacion, pk=pk)
    if request.method == 'POST':
        cotizacion.delete()
        return redirect('lista_cotizaciones')
    return render(request, 'pedidos/cotizacion_confirm_delete.html', {'cotizacion': cotizacion})

@login_required
def convertir_a_pedido(request, pk):
    """
    Toma una cotización y crea un Pedido.
    Copia el cliente, datos, productos y GENERA EL PAGO INICIAL SI EXISTE.

    Todo va en una sola transacción (03-03, AUD-02-005, RDA-019): el pedido, sus ítems, el pago,
    el estado financiero y el cierre de la cotización se confirman juntos o no queda nada. La
    cotización se bloquea mientras se convierte, y una ya aceptada vuelve a su detalle sin crear
    nada (la pantalla de detalle ya la muestra como ACEPTADA).
    """
    cotizacion = get_object_or_404(Cotizacion, pk=pk)

    if request.method == 'POST':
        with transaction.atomic():
            cotizacion = get_object_or_404(Cotizacion.objects.select_for_update(), pk=pk)
            if cotizacion.estado == 'ACEPTADA':
                return redirect('detalle_cotizacion', pk=pk)

            # 1. Validar los datos del formulario (fecha y abono)
            form = ConversionCotizacionForm(request.POST, valor_total=cotizacion.valor_total)
            if form.is_valid():
                abono = form.cleaned_data['valor_abonado']

                # 2. Crear el Pedido (Cabecera)
                # IMPORTANTE: Inicializamos valor_abonado en 0. Si hay abono, lo sumará la lógica de Pago.
                pedido = Pedido.objects.create(
                    cliente=cotizacion.cliente,
                    resumen_pedido=cotizacion.resumen,
                    detalles_pedido=cotizacion.detalles,
                    valor_venta=cotizacion.valor_total,
                    fecha_entrega=form.cleaned_data['fecha_entrega'],
                    estado='PENDIENTE',
                    creado_por=request.user
                )

                # 3. Traspasar Productos
                for item_cot in cotizacion.items.all():
                    ItemPedido.objects.create(
                        pedido=pedido,
                        producto=item_cot.producto,
                        cantidad=item_cot.cantidad,
                        precio_unitario=item_cot.precio_unitario
                    )

                # 4. --- LÓGICA DE PAGO INICIAL ---
                if abono > 0:
                    metodo = request.POST.get('metodo_pago', 'TRANSFERENCIA')
                    Pago.objects.create(
                        pedido=pedido,
                        monto=abono,
                        metodo=metodo,
                        fecha=timezone.now(),
                        registrado_por=request.user,
                        nota=f'Abono inicial por conversión de la cotización folio {cotizacion.folio}'
                    )

                    # Calcular estado financiero
                    actualizar_estado_pago_pedido(pedido)
                # ---------------------------------------------

                # 5. Cerrar la Cotización
                cotizacion.estado = 'ACEPTADA'
                cotizacion.save()
                registrar_evento('cotizacion_convertida', request.user, 'cotizacion', cotizacion.pk,
                                 f'Cotización folio {cotizacion.folio} convertida en el pedido #{pedido.pk}')

                # 6. Redirigir al nuevo pedido
                messages.success(request, f"Cotización convertida exitosamente en el Pedido #{pedido.id}")
                return redirect('detalle_pedido', pk=pedido.pk)
        # Datos inválidos: no se escribió nada; la página vuelve con los errores y lo escrito.
    else:
        if cotizacion.estado == 'ACEPTADA':
            return redirect('detalle_cotizacion', pk=pk)
        form = ConversionCotizacionForm(valor_total=cotizacion.valor_total)

    context = {
        'cotizacion': cotizacion,
        'form': form,
        'fecha_sugerida': timezone.localdate() + timedelta(days=7)
    }
    return render(request, 'pedidos/cotizacion_convertir.html', context)

@login_required
def exportar_cotizacion_pdf(request, pk):
    # 1. Obtener la cotización
    cotizacion = get_object_or_404(Cotizacion, pk=pk)

    # 2. Renderizar el HTML con los datos
    html_string = render_to_string('pedidos/cotizacion_pdf.html', {
        'cotizacion': cotizacion
    })

    # 3. Crear el objeto HTML de WeasyPrint.
    # Se importa aquí y no en la cabecera: WeasyPrint es pesado y solo lo usa esta vista.
    # Con un único worker que hiberna, importarlo al arrancar alarga cada arranque en frío.
    # Si su importación falla, el error aparece al exportar el PDF y no impide iniciar la app.
    import weasyprint

    html = weasyprint.HTML(string=html_string, base_url=request.build_absolute_uri())

    # 4. Generar el PDF
    result = html.write_pdf()

    # 5. Crear la respuesta HTTP con el tipo de contenido PDF
    response = HttpResponse(content_type='application/pdf')
    # 'inline' para ver en navegador, 'attachment' para descargar directo
    response['Content-Disposition'] = f'inline; filename="Cotizacion_{cotizacion.folio}.pdf"'
    response.write(result)

    return response

# ==========================================
# GESTIÓN DE PRODUCTOS (INVENTARIO)
# ==========================================

@login_required
def lista_productos(request):
    # 1. Base QuerySet
    productos = Producto.objects.all().order_by('-fecha_ingreso')

    # 2. Búsqueda
    busqueda = request.GET.get('busqueda')
    if busqueda:
        productos = productos.filter(
            Q(nombre__icontains=busqueda) |
            Q(descripcion__icontains=busqueda)
        )

    # 3. Paginación (10 productos por página)
    paginator = Paginator(productos, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'productos': page_obj,
        'page_obj': page_obj,
        'busqueda': busqueda,
        'total_productos': Producto.objects.count(),
        'is_paginated': page_obj.has_other_pages(),
    }
    return render(request, 'pedidos/producto_list.html', context)

@login_required
def crear_producto(request):
    if request.method == 'POST':
        form = ProductoForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('lista_productos')
    else:
        form = ProductoForm()

    return render(request, 'pedidos/producto_form.html', {'form': form})

@login_required
def editar_producto(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        form = ProductoForm(request.POST, instance=producto)
        if form.is_valid():
            form.save()
            return redirect('lista_productos')
    else:
        form = ProductoForm(instance=producto)

    return render(request, 'pedidos/producto_form.html', {'form': form})

@login_required
def eliminar_producto(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    error_message = None  # Variable para guardar el mensaje de error

    if request.method == 'POST':
        try:
            producto.delete()
            registrar_evento('producto_eliminado', request.user, 'producto', pk, f'Producto #{pk} eliminado')
            return redirect('lista_productos')
        except ProtectedError:
            # Aquí capturamos el bloqueo de seguridad
            error_message = "No se puede eliminar este producto porque ya forma parte de Pedidos o Cotizaciones históricas. Para mantener la integridad de los datos, no está permitido borrarlo."

    return render(request, 'pedidos/producto_confirm_delete.html', {
        'producto': producto,
        'error': error_message  # Pasamos el error al HTML
    })

@login_required
def detalle_producto(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    return render(request, 'pedidos/producto_detail.html', {'producto': producto})

@login_required
@require_POST
def api_crear_producto_rapido(request):
    """
    Endpoint AJAX para crear productos desde el formulario de pedido.
    Recibe 'valor_neto', deja que el modelo calcule el IVA/Bruto,
    y retorna el 'valor_bruto' como precio sugerido.
    """
    form = ProductoForm(request.POST)
    if form.is_valid():
        producto = form.save()  # El modelo calcula iva y valor_bruto aquí

        return JsonResponse({
            'success': True,
            'id': producto.id,
            'nombre': producto.nombre,
            # Devolvemos el valor_bruto para el JS
            'precio': producto.valor_bruto,
            # NUEVO: Devolvemos el nombre legible de la unidad para la tabla (ej: "Metro Cuadrado")
            'unidad': producto.get_unidad_display()
        })
    else:
        return JsonResponse({
            'success': False,
            'errors': form.errors
        })

# ==========================================
# BASE DE DATOS - RESPALDOS & RESTAURACIONES
# ==========================================

def es_superusuario(user):
    return user.is_superuser

# 06-04, bloque C. Hasta dónde se busca el evento que dice quién generó un respaldo (P9). Un evento más
# antiguo ya no cuenta: el archivo se muestra «Sin registro de origen».
DIAS_DE_EVENTOS_DE_RESPALDO = 400
ORIGEN_MANTENCION = 'Mantención diaria'
ORIGEN_MANUAL = 'Manual'
ORIGEN_SIN_REGISTRO = 'Sin registro de origen'
ORIGEN_EMERGENCIA = 'Previo a una restauración'
TEXTO_CAJON_1 = 'Cajón 1'
TEXTO_A_BORRAR = 'Se borraría en la próxima rotación'
TEXTO_FUERA_DE_LA_ROTACION = 'Fuera de la rotación'
TEXTO_EMERGENCIA = 'Fuera de los cajones: se conserva solo el último'


def _origenes_de_respaldos(nombres):
    """Origen de cada nombre de `nombres` según el evento `respaldo_generado`: una sola consulta.

    Sin usuario es la mantención diaria; con usuario, el botón (límites en la iteración 06-04, P9). El
    nombre se busca dentro del resumen del evento. Sin evento, el nombre no figura en el resultado.
    """
    if not nombres:
        return {}
    desde = timezone.now() - timedelta(days=DIAS_DE_EVENTOS_DE_RESPALDO)
    eventos = (RegistroEvento.objects.filter(tipo='respaldo_generado', momento__gte=desde)
               .order_by('-momento').values_list('resumen', 'usuario_id'))
    origenes = {}
    for resumen, usuario_id in eventos:
        for nombre in nombres:
            if nombre not in origenes and nombre in resumen:
                origenes[nombre] = ORIGEN_MANUAL if usuario_id else ORIGEN_MANTENCION
    return origenes


def _texto_de_rotacion(nombre, clasificacion, cortes_de):
    """«Cajón 1», «Protegido por el corte del …» y «Se borraría …», como los decide `clasificar_respaldos`."""
    partes = []
    if nombre in clasificacion.cajon_1:
        partes.append(TEXTO_CAJON_1)
    cortes = sorted(cortes_de.get(nombre, ()))
    if cortes:
        texto = f'Protegido por el corte del {cortes[-1]:%d-%m-%Y}'
        if len(cortes) > 1:
            resto = len(cortes) - 1
            texto += f' y {resto} corte{"s" if resto > 1 else ""} más'
        partes.append(texto)
    if not partes:
        partes.append(TEXTO_A_BORRAR if nombre in clasificacion.a_borrar else TEXTO_FUERA_DE_LA_ROTACION)
    return ' · '.join(partes)


def filas_de_respaldos(directorio, hoy):
    """Las filas de la lista de respaldos: fecha del nombre, tamaño, origen y lugar en la rotación (06-04, P8).

    Solo lee nombres y tamaños (`listar_respaldos`) y una vez los eventos; no abre ni escribe nada. Primero
    los respaldos reconocidos, del más reciente al más antiguo; después los `emergencia_`; al final lo que
    no es de respaldo. `emergencia_` no entra en la rotación (D5 de la 04-04 y de la 06-04).
    """
    archivos = listar_respaldos(directorio)
    clasificacion = clasificar_respaldos(archivos, hoy)
    cortes_de = {}
    for corte, protegido in clasificacion.por_corte.items():
        if protegido is not None:
            cortes_de.setdefault(protegido, []).append(corte)
    reconocidos = [nombre for nombre, _ in archivos if momento_del_respaldo(nombre) is not None]
    origenes = _origenes_de_respaldos(reconocidos)

    filas = []
    for nombre, tamano in archivos:
        if not nombre.endswith('.sql'):
            continue  # `.gitkeep` y lo que no es un volcado no se lista (como antes).
        momento = momento_del_respaldo(nombre)
        emergencia = momento is None and nombre.startswith(PREFIJO_EMERGENCIA) \
            and momento_descargable(nombre) is not None
        if emergencia:
            momento, grupo = momento_descargable(nombre), 1
            origen, rotacion = ORIGEN_EMERGENCIA, TEXTO_EMERGENCIA
        elif momento is not None:
            grupo = 0
            origen = origenes.get(nombre, ORIGEN_SIN_REGISTRO)
            rotacion = _texto_de_rotacion(nombre, clasificacion, cortes_de)
        else:
            grupo, origen, rotacion = 2, '—', TEXTO_FUERA_DE_LA_ROTACION
        filas.append({
            'nombre': nombre, 'momento': momento, 'grupo': grupo,
            'fecha_texto': f'{momento:%d-%m-%Y %H:%M}' if momento else '—',
            'tamano_texto': formatear_mib(tamano), 'origen': origen, 'rotacion': rotacion,
            # El color de la insignia; el texto de `rotacion` y el ícono dicen lo mismo (no solo color).
            'tono': 'borrar' if rotacion == TEXTO_A_BORRAR else
                    'conserva' if grupo == 0 else 'fuera',
            'descargable': momento is not None, 'emergencia': emergencia,
        })
    filas.sort(key=lambda fila: fila['nombre'])
    filas.sort(key=lambda fila: fila['momento'] or datetime.min, reverse=True)
    filas.sort(key=lambda fila: fila['grupo'])
    return filas


@login_required
@user_passes_test(es_superusuario)
def respaldar_bd(request):
    """
    Vista Dashboard: Muestra métricas y la lista de respaldos del servidor (06-04, bloque C).
    """
    # 1. Recopilar Métricas de la BD actual
    metricas = {
        'total_pedidos': Pedido.objects.count(),
        'total_clientes': Cliente.objects.count(),
        'total_cotizaciones': Cotizacion.objects.count(),
        'total_productos': Producto.objects.count(),
    }

    # 2. Listar la carpeta 'backups': por la fecha del nombre, con origen y lugar en la rotación.
    backup_dir = os.path.join(settings.BASE_DIR, 'backups')
    return render(request, 'pedidos/respaldar_bd.html', {
        'metricas': metricas,
        'backups': filas_de_respaldos(backup_dir, timezone.localdate()),
        'respaldos_recientes': RESPALDOS_RECIENTES,
        'dias_de_proteccion': DIAS_DE_PROTECCION,
    })


@login_required
@user_passes_test(es_superusuario)
@require_safe  # Solo GET y HEAD (lectura): descargar un respaldo que ya existe no escribe nada (D3, RDA-028).
def descargar_respaldo_bd(request, nombre):
    """Entrega un `respaldo_…` o un `emergencia_…` que ya está en `backups/` (06-04, P10 y D5).

    Los volcados traen datos personales (RDA-002), así que hay dos guardas y un solo 404 para todo fallo:
    (1) el nombre cumple el patrón ASCII estricto con fecha y hora reales; (2) ese nombre está entre los
    archivos regulares que devuelve `listar_respaldos`. La ruta se arma con el nombre **del listado**, nunca
    con el texto recibido. No escribe en la base ni en el disco; deja solo una línea INFO.
    """
    if momento_descargable(nombre) is None:
        raise Http404
    directorio = os.path.join(settings.BASE_DIR, 'backups')
    del_listado = next((existente for existente, _ in listar_respaldos(directorio) if existente == nombre), None)
    if del_listado is None:
        raise Http404
    try:
        archivo = open(os.path.join(directorio, del_listado), 'rb')
    except FileNotFoundError:
        raise Http404  # Desapareció entre el listado y la apertura: el mismo 404.
    logger.info('Descarga de respaldo: %s', del_listado, extra={'request': request})
    respuesta = FileResponse(archivo, as_attachment=True, filename=del_listado,
                             content_type='application/octet-stream')
    respuesta['Cache-Control'] = 'no-store'
    return respuesta

@login_required
@user_passes_test(es_superusuario)
@require_POST  # Solo POST con CSRF (04-01, AUD-02-006 y AUD-03-002); el más interno, después del permiso.
def generar_respaldo_bd(request):
    """
    Acción: Genera el .sql y fuerza la descarga.
    """
    try:
        ruta_archivo = generar_respaldo_mysql()
        registrar_evento('respaldo_generado', request.user, 'respaldo', None,
                         f'Respaldo {os.path.basename(ruta_archivo)} generado')
        archivo = open(ruta_archivo, 'rb')
        response = FileResponse(archivo)
        nombre_archivo = os.path.basename(ruta_archivo)
        response['Content-Disposition'] = f'attachment; filename="{nombre_archivo}"'
        return response
    except Exception:
        # El detalle técnico (salida de mysqldump, rutas) va solo a server.log.
        logger.exception('Error al generar el respaldo', extra={'request': request})
        messages.error(request, 'No se pudo generar el respaldo. El detalle quedó en el registro del servidor.')
        return redirect('respaldar_bd')

@login_required
@user_passes_test(es_superusuario)
def restaurar_bd(request):
    """
    Vista delicada:
    1. GET: Muestra el formulario de advertencia y carga.
    2. POST: Recibe el archivo, hace un respaldo de emergencia y restaura la BD.
    """
    if request.method == 'POST':
        # 1. Validar que se envió un archivo
        if 'archivo_sql' not in request.FILES:
            messages.error(request, "No se seleccionó ningún archivo.")
            return redirect('restaurar_bd')

        archivo = request.FILES['archivo_sql']

        # 2. Validar extensión, sin distinguir mayúsculas (04-04, punto 1)
        if not archivo.name.lower().endswith('.sql'):
            messages.error(request, "Error: El archivo debe tener extensión .sql")
            return redirect('restaurar_bd')

        # 3. Confirmación escrita, verificada por el servidor (04-04, D3). Mismo criterio que
        # ELIMINAR en eliminar_pedido (04-10): strip() y coincidencia exacta, con mayúsculas.
        if request.POST.get('confirmacion', '').strip() != 'RESTAURAR':
            messages.error(request, TEXTO_CONFIRMACION)
            return redirect('restaurar_bd')

        # 4. Tope de tamaño (D1), antes de guardar nada en el disco.
        if archivo.size > TOPE_VOLCADO_BYTES:
            messages.error(request, TEXTO_VOLCADO_INVALIDO)
            return redirect('restaurar_bd')

        respaldo_previo = None  # nombre del respaldo de emergencia, si llega a generarse
        ruta_absoluta = None
        try:
            # 5. Guardar el archivo temporalmente en 'backups/tmp/'
            # (Usamos FileSystemStorage para manejar la subida de forma segura)
            ruta_tmp = os.path.join(settings.BASE_DIR, 'backups', 'tmp')
            if not os.path.exists(ruta_tmp):
                os.makedirs(ruta_tmp)

            fs = FileSystemStorage(location=ruta_tmp)
            nombre_archivo = fs.save(archivo.name, archivo)
            ruta_absoluta = fs.path(nombre_archivo)

            # 6. Estructura del volcado (D2), antes del respaldo de emergencia.
            if not volcado_valido(ruta_absoluta):
                messages.error(request, TEXTO_VOLCADO_INVALIDO)
                return redirect('restaurar_bd')

            # ====================================================
            # EL AIRBAG: Respaldo de Emergencia Automático
            # ====================================================
            try:
                ruta_emergencia = generar_respaldo_mysql(prefijo='emergencia')  # Si esto falla, NO restauramos
                # Punto 2: un respaldo vacío o incompleto vale lo mismo que uno fallido.
                if not volcado_valido(ruta_emergencia):
                    os.remove(ruta_emergencia)  # inservible: no debe pasar por el último de emergencia
                    raise ValueError('El respaldo de emergencia no cumple la estructura de un volcado (D2)')
                respaldo_previo = os.path.basename(ruta_emergencia)
            except Exception:
                # Si no podemos hacer el respaldo de seguridad, ABORTAMOS la misión.
                # Es mejor no restaurar que restaurar sin red de seguridad.
                logger.exception('Error al crear el respaldo de seguridad previo a restaurar',
                                 extra={'request': request})
                messages.error(request, 'Operación cancelada: no se pudo crear el respaldo de seguridad '
                                        'previo, así que la base no se tocó.')
                return redirect('restaurar_bd')

            # ====================================================
            # LA RESTAURACIÓN: El momento de la verdad
            # ====================================================
            # D4: constancia en server.log antes, que sobrevive al reemplazo de la tabla de eventos.
            logger.info('Restauración iniciada: usuario=%s archivo=%s emergencia=%s',
                        request.user.username, archivo.name, respaldo_previo, extra={'request': request})
            try:
                restaurar_bd_mysql(ruta_absoluta)
            except Exception:
                logger.info('Restauración terminada: resultado=fallida', extra={'request': request})
                raise
            logger.info('Restauración terminada: resultado=correcta', extra={'request': request})
            # Después de restaurar: la restauración reemplaza la tabla de eventos. Si el volcado no
            # trae al usuario que restauró, el evento va con usuario nulo (D4).
            autor = request.user if User.objects.filter(pk=request.user.pk).exists() else None
            registrar_evento('restauracion_ejecutada', autor, 'base_de_datos', None,
                             'Base de datos restaurada desde un archivo .sql, con respaldo previo')

            # Si llegamos aquí, es porque salió bien
            messages.success(request, f"¡Éxito! La base de datos fue restaurada con el archivo: {archivo.name}. "
                                      f"Respaldo de seguridad previo: {respaldo_previo}.")

        except Exception:
            # El detalle técnico (salida de mysql, rutas) va solo a server.log.
            logger.exception('Error en la restauración de la base de datos', extra={'request': request})
            mensaje = ('La restauración falló. La base puede haber quedado restaurada en parte: '
                       'revisa el registro del servidor antes de seguir.')
            if respaldo_previo:
                # Solo el nombre del archivo: la carpeta del servidor no se menciona (03-04, decisión 9-A).
                mensaje += f' El respaldo de seguridad previo es {respaldo_previo}.'
            messages.error(request, mensaje)
        finally:
            # Punto 6: la subida se borra siempre, también si la restauración falla.
            if ruta_absoluta and os.path.exists(ruta_absoluta):
                try:
                    os.remove(ruta_absoluta)
                except OSError:
                    logger.warning('No se pudo borrar el archivo subido para restaurar', exc_info=True,
                                   extra={'request': request})

        return redirect('restaurar_bd')

    # Si es GET, solo mostramos el formulario
    return render(request, 'pedidos/restaurar_bd.html')

@login_required
@user_passes_test(es_superusuario)
def estadisticas_bd(request):
    """
    Estadísticas de la base de datos (06-04, bloque A): disco, último respaldo, última mantención,
    filas por tabla y crecimiento mensual. Solo lectura (regla 5): no escribe y no llama a la
    mantención diaria, que dispara el panel (06-02, RDA-026). Toda `HistorialBD` sale de una sola
    consulta; el disco, de una sola medición (`pedidos/base_datos.py`).
    """
    return render(request, 'pedidos/estadisticas_bd.html', base_datos.contexto_estadisticas())

# ==========================================
# GESTIÓN DE PAGOS
# ==========================================

@login_required
def lista_pagos(request):
    """
    Vista para listar el historial de pagos.
    """
    # 1. Organizamos los pagos por ID para mostrarlos de forma descendente
    pagos = Pago.objects.select_related('pedido', 'pedido__cliente').all().order_by('-id')

    # 2. Paginación (10 por página)
    paginator = Paginator(pagos, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # 3. Renderizado
    return render(request, 'pedidos/pago_list.html', {'pagos': page_obj})

@login_required
def ingresar_pago(request, pedido_id=None):
    """
    Vista para registrar un nuevo pago.
    Puede venir con un pedido pre-seleccionado (desde el detalle) o vacío.
    """
    pedido_obj = None
    initial_data = {}

    # 1. Lógica GET (Pre-llenado)
    if pedido_id:
        # 05-02: saldo anotado; la vista y la plantilla lo leen sin consultar de nuevo.
        pedido_obj = get_object_or_404(con_saldos(Pedido.objects.all()), pk=pedido_id)
        initial_data = {
            'pedido': pedido_obj,
            'monto': pedido_obj.saldo_db  # Sugerimos pagar el total restante
        }

    estado_envio, token = None, None

    if request.method == 'POST':
        # Envío único (03-04, AUD-04-001): un envío repetido termina donde terminó el primero.
        estado_envio, token, _ = envio_unico.estado(request, 'pago')
        if estado_envio == envio_unico.USADO:
            return redirect('lista_pagos')

        form = PagoForm(request.POST)
        if estado_envio == envio_unico.INVALIDO:
            _avisar_formulario_vencido(request)
        elif form.is_valid():
            # El pago, el estado financiero del pedido y el evento van juntos (03-03, AUD-02-004).
            with transaction.atomic():
                pago = form.save(commit=False)
                pago.registrado_por = request.user
                pago.save()

                pedido_relacionado = pago.pedido
                actualizar_estado_pago_pedido(pedido_relacionado)
                registrar_evento('pago_registrado', request.user, 'pago', pago.pk,
                                 f'Pago #{pago.pk} registrado en el pedido #{pedido_relacionado.pk}')

            messages.success(request, f"Pago de ${pago.monto} registrado correctamente.")
            envio_unico.consumir(request, token, pago.pk)
            return redirect('lista_pagos')
    else:
        form = PagoForm(initial=initial_data)

    return render(request, 'pedidos/pago_form.html', {
        'form': form,
        'pedido_obj': pedido_obj,
        'token_envio': token if estado_envio == envio_unico.NUEVO else envio_unico.emitir(request, 'pago'),
    })

@login_required
def editar_pago(request, pk):
    """
    Permite modificar un pago existente (ej: corregir monto o metodo).
    Recalcula la deuda del pedido al guardar.
    """
    pago = get_object_or_404(Pago, pk=pk)
    # 05-02: `pago_form.html` lee `saldo_db`; el pedido se trae anotado (misma cantidad de
    # consultas que `pago.pedido`). Al escribir, `actualizar_estado_pago_pedido` relee la base.
    pedido_asociado = con_saldos(Pedido.objects.all()).get(pk=pago.pedido_id)

    if request.method == 'POST':
        form = PagoForm(request.POST, instance=pago)
        if form.is_valid():
            # El pago y el estado de los pedidos afectados van juntos (03-03, R12). `pedido_asociado`
            # se leyó antes de armar el formulario, así que sigue siendo el pedido anterior del pago.
            with transaction.atomic():
                pago_guardado = form.save()

                # CRÍTICO: Recalcular estado del pedido porque el monto pudo cambiar
                actualizar_estado_pago_pedido(pago_guardado.pedido)
                if pedido_asociado.pk != pago_guardado.pedido_id:
                    # El pago cambió de pedido: el anterior también deja de contarlo.
                    actualizar_estado_pago_pedido(pedido_asociado)
                registrar_evento('pago_modificado', request.user, 'pago', pago_guardado.pk,
                                 f'Pago #{pago_guardado.pk} modificado en el pedido #{pago_guardado.pedido_id}')

            messages.success(request, 'Pago actualizado correctamente.')
            return redirect('detalle_pedido', pago_guardado.pedido.id)
    else:
        form = PagoForm(instance=pago)

    return render(request, 'pedidos/pago_form.html', {
        'form': form,
        'pedido_obj': pedido_asociado,
        'titulo': f'Editar Pago #{pago.id}'  # Para cambiar el título en el HTML
    })

@login_required
def eliminar_pago(request, pk):
    """
    Elimina un pago y actualiza el estado del pedido asociado.
    (Ej: Si borras el pago que completaba la deuda, el pedido vuelve a 'PARCIAL').
    """
    pago = get_object_or_404(Pago, pk=pk)
    pedido = pago.pedido  # Guardamos la referencia antes de borrarlo

    if request.method == 'POST':
        monto_eliminado = pago.monto
        # Borrar el pago y recalcular el pedido son una sola unidad (03-03).
        with transaction.atomic():
            pago.delete()

            # CRÍTICO: Recalcular estado del pedido tras la eliminación
            actualizar_estado_pago_pedido(pedido)
            registrar_evento('pago_eliminado', request.user, 'pago', pk,
                             f'Pago #{pk} eliminado del pedido #{pedido.pk}')

        messages.warning(request, f'Se eliminó el pago de ${monto_eliminado}. El saldo del pedido ha sido actualizado.')
        return redirect('detalle_pedido', pedido.id)

    return render(request, 'pedidos/pago_confirm_delete.html', {'pago': pago})

@login_required
def detalle_pago(request, pk):
    """
    Vista para ver el comprobante/detalle de un pago específico.
    """
    pago = get_object_or_404(Pago, pk=pk)
    # 05-02: se deja en `pago.pedido` el pedido anotado, para que la plantilla lea `saldo_db`
    # sin una consulta por cada lectura del saldo.
    pago.pedido = con_saldos(Pedido.objects.all()).get(pk=pago.pedido_id)
    return render(request, 'pedidos/pago_detail.html', {'pago': pago})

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

# ==========================================
# GESTIÓN DE ERRORES HTTP
# ==========================================

def error_404(request, exception):
    return render(request, 'pedidos/errors/404.html', status=404)

def error_500(request):
    return render(request, 'pedidos/errors/500.html', status=500)


@login_not_required
@require_safe
def robots_txt(request):
    """Pide a los buscadores no indexar la app. Es pública y no renderiza plantillas."""
    return HttpResponse("User-agent: *\nDisallow: /\n", content_type="text/plain; charset=utf-8")
