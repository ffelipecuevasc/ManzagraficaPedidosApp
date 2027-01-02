"""Vistas de pedidos: creación, edición, listado, detalle, estado, duplicación y eliminación (07-01)."""
import json
import logging
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST, require_http_methods

from .. import envio_unico
from ..forms import ClienteForm, PedidoEdicionForm, PedidoForm, ReabrirPedidoForm
from ..models import Cliente, Pedido, Producto
from ..selectors.pedidos import con_saldos, conteos_por_estado, pedido_con_pagos, pedidos_de_la_lista
from ..selectors.trabajo_semanal import plazo_en_palabras
from ..services import pedidos as servicios_pedidos
from ..services.items import ERRORES_DE_ITEM, DemasiadosDecimales, SinItems
from .comun import (TEXTO_ITEM_FALLIDO, TEXTO_SIN_ITEMS, _avisar_demasiados_decimales,
                    _avisar_formulario_vencido, solo_superusuario)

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
                # El pedido, sus ítems, el abono, el estado financiero y el evento los escribe el servicio
                # en una sola transacción (07-02). Si un ítem falla, la excepción sale del servicio con todo
                # revertido y la atiende el except de más abajo (03-04); cualquier otra excepción responde
                # 500 con la traza en server.log. El método del abono lo lee la vista, con su valor por defecto.
                pedido = servicios_pedidos.crear_pedido(
                    form, request.user, request.POST.get('items_json'), request.POST.get('metodo_pago', 'EFECTIVO'))

                envio_unico.consumir(request, token, pedido.pk)
                return redirect('detalle_pedido', pk=pedido.pk)
            except DemasiadosDecimales as error:
                # 14-08 (D2): el atomic ya revirtió todo. Va antes que ERRORES_DE_ITEM porque es un ValueError.
                _avisar_demasiados_decimales(request, error)
                # El guardado llegó a asignar un pk al objeto en memoria: se vuelve a armar el formulario.
                form = PedidoForm(request.POST)
            except ERRORES_DE_ITEM:
                # Un ítem no se pudo guardar: el atomic ya revirtió todo. Se registra con la traza y se
                # devuelve el formulario con lo que escribió el usuario (03-04, decisiones 3-B y 4-A).
                logger.exception('Un ítem del pedido no se pudo guardar', extra={'request': request})
                messages.error(request, TEXTO_ITEM_FALLIDO, extra_tags='con_titulo')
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

    return render(request, 'pedidos/pedidos/pedido_form.html', context)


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
            # unidad, en el servicio (07-02, 03-03, RDA-019). Si algo falla, la excepción sale del bloque:
            # quedan los ítems y el valor anteriores y no se escribe el evento. Las causas conocidas de un
            # ítem fallido las atiende el except (03-04); cualquier otra responde 500 con la traza.
            try:
                pedido = servicios_pedidos.editar_pedido(form, request.user, request.POST.get('items_json'))
                # Redirigir al detalle del pedido editado
                return redirect('detalle_pedido', pk=pedido.pk)
            except SinItems:
                # 14-09: no quedaba ningún ítem y el atomic ya revirtió todo. Falta un dato, no es una falla.
                logger.info('Edición de pedido sin ítems; no se guardó nada', extra={'request': request})
                messages.error(request, TEXTO_SIN_ITEMS, extra_tags='con_titulo')
                # El total lo calcula la pantalla: vuelve con el guardado y no con el que llegó (0 si la lista
                # va vacía). El resto del formulario vuelve como lo dejó el usuario.
                pedido.refresh_from_db()
                datos = request.POST.copy()
                datos['valor_venta'] = pedido.valor_venta
                form = PedidoEdicionForm(datos, instance=pedido)
            except DemasiadosDecimales as error:
                # 14-08 (D2): el atomic ya revirtió todo. Va antes que ERRORES_DE_ITEM porque es un ValueError.
                _avisar_demasiados_decimales(request, error)
                # El formulario ya había escrito en el objeto lo enviado: se relee para que «Pagos del
                # Pedido» muestre lo guardado. Los campos siguen con lo que escribió el usuario.
                pedido.refresh_from_db()
            except ERRORES_DE_ITEM:
                # Un ítem no se pudo guardar: el atomic ya revirtió todo y la base conserva los ítems y el
                # valor anteriores. Se devuelve el formulario con lo que escribió el usuario (03-04, 3-B y 4-A).
                logger.exception('Un ítem del pedido no se pudo guardar al editar', extra={'request': request})
                messages.error(request, TEXTO_ITEM_FALLIDO, extra_tags='con_titulo')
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

    return render(request, 'pedidos/pedidos/pedido_form.html', {
        'form': form,
        'productos_disponibles': productos_disponibles,
        'items_json': items_json,  # ¡Aquí enviamos los datos al HTML!
        # Solo lectura (14-06, D3 A): una consulta para todos los pagos, sin importar cuántos sean.
        'pedido_finanzas': pedido,
        'pagos': list(pedido.pagos.all()),
    })


@login_required
@solo_superusuario
def eliminar_pedido(request, pk):
    # 04-10: con pagos, se informa cuántos y cuánto suman y se exige escribir ELIMINAR.
    # El agregado va en la misma consulta del pedido (sin consulta adicional): `pedido_con_pagos`, 07-02.
    error = None
    if request.method == 'POST':
        # Recuento, comprobación y borrado, en el mismo atomic del servicio (regla 8.3).
        resultado = servicios_pedidos.eliminar_pedido(
            pk, request.user, request.POST.get('pagos_vistos'), request.POST.get('confirmacion', ''))
        if resultado.estado == servicios_pedidos.ELIMINADO:
            return redirect('lista_pedidos')
        error = resultado.estado  # 'cambio' o 'confirmacion': la pantalla se vuelve a pintar
        pedido = resultado.pedido
    else:
        pedido = get_object_or_404(pedido_con_pagos(), pk=pk)
    return render(request, 'pedidos/pedidos/pedido_confirm_delete.html', {'pedido': pedido, 'error': error})


@login_required
def detalle_pedido(request, pk):
    # 05-02: el pagado y el saldo vienen anotados en la misma consulta (antes, 3 consultas extra).
    pedido = get_object_or_404(con_saldos(Pedido.objects.all()), pk=pk)
    # 15-08: el plazo se dice solo en lo que sigue abierto, con las frases del trabajo semanal.
    plazo, atrasado = None, False
    if pedido.estado in ('PENDIENTE', 'EN_PROCESO') and pedido.fecha_entrega:
        hoy = timezone.localdate()
        plazo = plazo_en_palabras(pedido.fecha_entrega, hoy)
        atrasado = pedido.fecha_entrega < hoy
    # La barra usa lo ya anotado: `porcentaje_pagado` volvería a sumar los pagos. Misma regla (PAG-04 y
    # PAG-06: se trunca y con total 0 es 100), sin pasar del ancho de la barra.
    avance = 100 if pedido.valor_venta == 0 else min(100, pedido.pagado_db * 100 // pedido.valor_venta)
    return render(request, 'pedidos/pedidos/pedido_detail.html',
                  {'pedido': pedido, 'plazo': plazo, 'atrasado': atrasado, 'avance': avance})


@login_required
@require_POST  # Solo POST con CSRF (04-01, AUD-02-006); más interno para que un anónimo vaya al acceso.
def cambiar_estado_pedido(request, pk, nuevo_estado):
    pedido = get_object_or_404(Pedido, pk=pk)

    # Un estado inexistente no cambia nada; la regla y el evento viven en el servicio (07-02).
    servicios_pedidos.cambiar_estado_pedido(pedido, nuevo_estado, request.user)

    return redirect('detalle_pedido', pk=pk)


@login_required
def lista_pedidos(request):
    # Los cuatro conteos en una sola consulta y la consulta de la lista, en los selectores (07-02).
    conteos = conteos_por_estado()
    total_pedidos = conteos['total']
    pendientes = conteos['pendientes']
    en_proceso = conteos['en_proceso']
    completados = conteos['completados']

    orden = request.GET.get('orden', '-fecha_solicitud')  # Default: Lo más nuevo primero
    estado_filter = request.GET.get('estado')
    busqueda = request.GET.get('busqueda')
    pedidos = pedidos_de_la_lista(estado_filter, busqueda, orden)

    # Paginación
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

    return render(request, 'pedidos/pedidos/pedido_list.html', context)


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
        # Pedido e ítems en una sola transacción, en el servicio (regla 8.3, 07-02): si falla la copia,
        # no queda nada; el evento usa on_commit, así que tampoco queda evento.
        nuevo_pedido = servicios_pedidos.duplicar_pedido(original, form.cleaned_data['fecha_entrega'], request.user)
        return redirect('detalle_pedido', pk=nuevo_pedido.pk)

    return render(request, 'pedidos/pedidos/pedido_duplicar.html', {'pedido': original, 'form': form})
