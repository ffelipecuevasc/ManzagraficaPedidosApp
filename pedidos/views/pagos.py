"""Vistas de pagos (07-01)."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from .. import envio_unico
from ..consultas import con_saldos
from ..eventos import registrar_evento
from ..forms import PagoForm
from ..models import Pago, Pedido
from ..services.pagos import actualizar_estado_pago_pedido
from .comun import _avisar_formulario_vencido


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
