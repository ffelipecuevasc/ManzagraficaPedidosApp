"""Servicios de pagos y del estado financiero del pedido (07-02).

Cada servicio abre su propio `transaction.atomic()` (03-03, AUD-02-004, R12): el pago, el estado
financiero de los pedidos afectados y el evento se confirman juntos o no queda nada. La excepción sale
del bloque y la vista la deja a Django (RDA-019). No reciben la petición: reciben el formulario ya
validado (o el pago) y el usuario.
"""
from django.db import transaction

from ..eventos import registrar_evento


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


def registrar_pago(form, usuario):
    """Guarda un pago nuevo con su autor, recalcula el estado del pedido y deja el evento.

    `form` es un `PagoForm` ya validado. Devuelve el pago guardado.
    """
    # El pago, el estado financiero del pedido y el evento van juntos (03-03, AUD-02-004).
    with transaction.atomic():
        pago = form.save(commit=False)
        pago.registrado_por = usuario
        pago.save()

        pedido_relacionado = pago.pedido
        actualizar_estado_pago_pedido(pedido_relacionado)
        registrar_evento('pago_registrado', usuario, 'pago', pago.pk,
                         f'Pago #{pago.pk} registrado en el pedido #{pedido_relacionado.pk}')
    return pago


def modificar_pago(form, usuario, pedido_anterior):
    """Guarda los cambios de un pago y recalcula el estado de los pedidos afectados.

    `form` es un `PagoForm` ya validado, con el pago como instancia. `pedido_anterior` es el pedido que
    tenía el pago **antes** de armar el formulario: al validar, el `ModelForm` ya cambió el pedido del
    pago en memoria, así que la vista lo captura primero y lo pasa aquí. Devuelve el pago guardado.
    """
    # El pago y el estado de los pedidos afectados van juntos (03-03, R12).
    with transaction.atomic():
        pago_guardado = form.save()

        # CRÍTICO: Recalcular estado del pedido porque el monto pudo cambiar
        actualizar_estado_pago_pedido(pago_guardado.pedido)
        if pedido_anterior.pk != pago_guardado.pedido_id:
            # El pago cambió de pedido: el anterior también deja de contarlo.
            actualizar_estado_pago_pedido(pedido_anterior)
        registrar_evento('pago_modificado', usuario, 'pago', pago_guardado.pk,
                         f'Pago #{pago_guardado.pk} modificado en el pedido #{pago_guardado.pedido_id}')
    return pago_guardado


def eliminar_pago(pago, usuario):
    """Elimina un pago y actualiza el estado del pedido asociado.

    (Ej: Si borras el pago que completaba la deuda, el pedido vuelve a 'PARCIAL').
    Tras `pago.delete()` el `pk` de la instancia queda en `None`: el evento usa el capturado antes.
    """
    pk = pago.pk
    pedido = pago.pedido  # Guardamos la referencia antes de borrarlo
    # Borrar el pago y recalcular el pedido son una sola unidad (03-03).
    with transaction.atomic():
        pago.delete()

        # CRÍTICO: Recalcular estado del pedido tras la eliminación
        actualizar_estado_pago_pedido(pedido)
        registrar_evento('pago_eliminado', usuario, 'pago', pk,
                         f'Pago #{pk} eliminado del pedido #{pedido.pk}')
