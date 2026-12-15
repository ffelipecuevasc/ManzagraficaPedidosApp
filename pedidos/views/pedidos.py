"""Vistas de pedidos: creación, edición, listado, detalle, estado, duplicación y eliminación (07-01)."""
import json
import logging
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, Q, Sum, Value
from django.db.models.functions import Coalesce
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST, require_http_methods

from .. import envio_unico
from ..consultas import con_saldos
from ..eventos import registrar_evento
from ..forms import ClienteForm, PedidoEdicionForm, PedidoForm, ReabrirPedidoForm
from ..models import Cliente, ItemPedido, Pago, Pedido, Producto
from ..services.pagos import actualizar_estado_pago_pedido
from .comun import ERRORES_DE_ITEM, TEXTO_ITEM_FALLIDO, _avisar_formulario_vencido

# Nombre fijo (D2 de la 07-01): la línea de producción sigue diciendo registrador=pedidos.views.
logger = logging.getLogger('pedidos.views')


# Textos aprobados por el desarrollador el 2026-11-04.
TEXTO_IMAGEN = 'Vuelve a elegir la imagen de referencia: el navegador no la conserva.'
# Aprobado por el desarrollador el 2026-12-01 (14-06, D1 A, AUD-05-037).
TEXTO_ABONO_AL_EDITAR = 'Los pagos no se registran al editar. Usa "Ingresar Pago" en el detalle del pedido'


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
