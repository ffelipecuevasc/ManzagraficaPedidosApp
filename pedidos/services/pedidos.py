"""Servicios de pedidos: crear, editar, eliminar, duplicar y cambiar el estado (07-02, paso 11).

Cada servicio que escribe varias filas abre su propio `transaction.atomic()` y deja el evento dentro del
bloque (03-03, RDA-019): el evento se escribe con `on_commit`, así que un bloque revertido no deja
rastro. La excepción sale del bloque y la vista captura `ERRORES_DE_ITEM` **fuera** (03-02, 03-04). No
reciben la petición: reciben el formulario ya validado (o los datos sueltos) y el usuario. Mensajes,
redirecciones, `envio_unico` y los valores por defecto (`'EFECTIVO'`) se quedan en la vista.

`cambiar_estado_pedido` **no** abre transacción, igual que la vista de antes (E2 de la 07-02).
"""
from dataclasses import dataclass

from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone

from ..eventos import registrar_evento
from ..models import ItemPedido, Pago, Pedido
from ..selectors.pedidos import pedido_con_pagos
from . import items as servicios_items
from .pagos import actualizar_estado_pago_pedido

ELIMINADO = 'eliminado'
CAMBIO = 'cambio'              # cambió la cantidad de pagos desde que el usuario la vio
CONFIRMACION = 'confirmacion'  # con pagos, falta escribir ELIMINAR


@dataclass
class ResultadoEliminacionPedido:
    """Qué pasó al eliminar: `estado` y el pedido (anotado con sus pagos) para pintar la pantalla."""
    estado: str
    pedido: Pedido


def crear_pedido(form, usuario, items_json, metodo_pago):
    """Guarda un pedido nuevo con sus ítems y su abono inicial, y deja el evento. Devuelve el pedido.

    `form` es un `PedidoForm` ya validado; `items_json` es el texto que mandó el navegador, tal cual (la
    lectura del JSON queda dentro de la frontera); `metodo_pago` es el del abono, con el valor por
    defecto que le puso la vista.
    """
    with transaction.atomic():
        # 1. Guardar el Pedido (Padre) - REGLA DE ORO: Legacy en 0
        pedido = form.save(commit=False)
        pedido.creado_por = usuario

        # Calculamos el estado de pago inicial (PENDIENTE por defecto)
        # Como el abono va a la tabla Pago, el pedido nace "debiendo el 100%" técnicamente
        # hasta que consultemos la tabla Pago, pero por ahora lo dejamos limpio.
        pedido.estado_pago = 'PENDIENTE'

        pedido.save()

        # 2. Procesar los Ítems (Hijos)
        # Si un ítem falla, la excepción sale del bloque atomic: se revierte todo (pedido, ítems
        # y pago) (03-02, RDA-019). La vista atiende las causas conocidas (03-04); cualquier otra
        # excepción responde 500 con la traza en server.log.
        if items_json:
            servicios_items.crear_items_de_pedido(pedido, items_json)

        # 3. Lógica de Pago (CORREGIDA: Variable segura y flujo directo)
        # Extraemos el valor del formulario de manera segura
        abono_inicial = form.cleaned_data.get('abono_inicial')

        # Si el usuario ingresó un monto, creamos el registro en la tabla Pago
        if abono_inicial and abono_inicial > 0:
            # Crear el registro de Pago (Aquí vive el dato real)
            Pago.objects.create(
                pedido=pedido,
                monto=abono_inicial,
                metodo=metodo_pago,
                fecha=timezone.now(),
                registrado_por=usuario,
                nota='Abono inicial al crear pedido'
            )

            # El estado financiero sigue al pago, dentro de la misma transacción (03-03, R10).
            actualizar_estado_pago_pedido(pedido)

            # OJO: NO actualizamos pedido.valor_abonado.
            # Se mantiene en 0 como solicitaste.

        # Evento de auditoría (01-04): se escribe cuando la transacción se confirma.
        con_abono = ' con abono inicial' if abono_inicial and abono_inicial > 0 else ''
        registrar_evento('pedido_creado', usuario, 'pedido', pedido.pk,
                         f'Pedido #{pedido.pk} creado{con_abono}')
    return pedido


def editar_pedido(form, usuario, items_json):
    """Guarda los cambios de un pedido, reemplaza sus ítems si llegan y recalcula el estado financiero.

    `form` es un `PedidoEdicionForm` ya validado, con el pedido como instancia. Si no llegan ítems, se
    conservan los que tenía. Si el pedido quedara sin ítems, lanza `SinItems` y no se guarda nada
    (14-09). Devuelve el pedido.
    """
    # El pedido, el borrado y la recreación de ítems y el estado financiero son una sola
    # unidad (03-03, RDA-019). Si algo falla, la excepción sale del bloque atomic: quedan los
    # ítems y el valor anteriores y no se escribe el evento.
    with transaction.atomic():
        pedido = form.save()

        if items_json:
            pedido.items.all().delete()  # Borrón
            quedan = servicios_items.crear_items_de_pedido(pedido, items_json)
        else:
            quedan = pedido.items.exists()
        # Sin ítems, el total quedaba en 0 (14-09, AUD-05-040). Sale del bloque y revierte todo.
        if not quedan:
            raise servicios_items.SinItems

        # El valor de venta pudo cambiar (R11).
        actualizar_estado_pago_pedido(pedido)
        registrar_evento('pedido_modificado', usuario, 'pedido', pedido.pk,
                         f'Pedido #{pedido.pk} modificado')
    return pedido


def eliminar_pedido(pk, usuario, pagos_vistos, confirmacion):
    """Elimina un pedido (y sus pagos e ítems, en cascada) si el usuario confirmó lo que vio (04-10).

    `pagos_vistos` es la cantidad de pagos que mostró la pantalla (texto o `None`) y `confirmacion` lo
    que escribió el usuario. Con pagos hay que escribir ELIMINAR (con `strip()`) y que la cantidad vista
    coincida con la real. Devuelve un `ResultadoEliminacionPedido`; solo `ELIMINADO` escribe.
    """
    confirmacion = (confirmacion or '').strip()
    with transaction.atomic():
        # Recuento, comprobación y borrado en el mismo atomic (regla 8.3).
        pedido = get_object_or_404(pedido_con_pagos(), pk=pk)
        cantidad = pedido.cantidad_pagos
        if (pagos_vistos is not None or cantidad > 0) and pagos_vistos != str(cantidad):
            return ResultadoEliminacionPedido(CAMBIO, pedido)
        if cantidad > 0 and confirmacion != 'ELIMINAR':
            return ResultadoEliminacionPedido(CONFIRMACION, pedido)
        pedido.delete()
        if cantidad:
            detalle = f'con {cantidad} pago' + ('s' if cantidad != 1 else '')
        else:
            detalle = 'sin pagos'
        # Solo la cantidad, nunca el monto (models/registros.py::RegistroEvento).
        registrar_evento('pedido_eliminado', usuario, 'pedido', pk,
                         f'Pedido #{pk} eliminado, {detalle}')
        return ResultadoEliminacionPedido(ELIMINADO, pedido)


def duplicar_pedido(original, fecha_entrega, usuario):
    """Reabrir Pedido (14-02, AUD-05-012): crea un pedido nuevo con los ítems del original.

    Copia producto, cantidad y precio unitario de cada ítem (D1), sin pagos, con el mismo `valor_venta`
    (D3), en estado PENDIENTE y con quien reabre como autor (04-01, AUD-02-028). Devuelve el pedido nuevo.
    """
    # Pedido e ítems en una sola transacción (regla 8.3): si falla la copia, no queda nada.
    # El evento usa on_commit, así que tampoco queda evento.
    with transaction.atomic():
        nuevo_pedido = Pedido.objects.create(
            cliente=original.cliente,
            resumen_pedido=original.resumen_pedido,
            detalles_pedido=original.detalles_pedido,
            valor_venta=original.valor_venta,
            estado='PENDIENTE',
            fecha_entrega=fecha_entrega,
            imagen_referencia=original.imagen_referencia,  # misma ruta, sin copiar el archivo
            creado_por=usuario,
        )
        ItemPedido.objects.bulk_create([
            ItemPedido(pedido=nuevo_pedido, producto_id=item.producto_id,
                       cantidad=item.cantidad, precio_unitario=item.precio_unitario)
            for item in original.items.all()
        ])
        registrar_evento('pedido_duplicado', usuario, 'pedido', nuevo_pedido.pk,
                         f'Pedido #{nuevo_pedido.pk} duplicado desde el pedido #{original.pk}')
    return nuevo_pedido


def cambiar_estado_pedido(pedido, nuevo_estado, usuario):
    """Cambia el estado operativo del pedido (PED-07): cualquier transición, incluso retroceder.

    Sin transacción, como la vista de antes. Un estado inexistente no cambia nada. Nunca toca el estado
    financiero. Devuelve `True` si el estado cambió.
    """
    # Validar que el nuevo estado sea una opción válida
    opciones_validas = [opcion[0] for opcion in Pedido.ESTADO_CHOICES]

    if nuevo_estado not in opciones_validas:
        return False
    estado_anterior = pedido.estado
    pedido.estado = nuevo_estado
    pedido.save()
    if estado_anterior != nuevo_estado:
        registrar_evento('pedido_estado_cambiado', usuario, 'pedido', pedido.pk,
                         f'Pedido #{pedido.pk}: {estado_anterior} -> {nuevo_estado}')
        return True
    return False
