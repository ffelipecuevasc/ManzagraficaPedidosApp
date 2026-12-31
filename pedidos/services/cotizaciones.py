"""Servicios de cotizaciones: crear, editar y convertir en pedido (07-02, bloques B y C).

`crear_cotizacion` y `editar_cotizacion` son el guardado de la cotización con sus ítems, en un solo
bloque y sin evento, como las vistas de antes. `convertir_cotizacion` es el cuerpo de la antigua vista `convertir_a_pedido`, sin cambios de fondo. Todo
va en una sola transacción (03-03, AUD-02-005, RDA-019): el pedido, sus ítems, el pago, el estado
financiero y el cierre de la cotización se confirman juntos o no queda nada. La cotización se bloquea
mientras se convierte, y una ya aceptada no crea nada.

El formulario de la conversión se arma **dentro del bloqueo**, con el `valor_total` leído después de él
(D7, regla 4 de la 07-02): validar antes movería esa lectura fuera de la frontera.

`valor_venta` sigue siendo el `valor_total` de la cotización, sin IVA: AUD-02-014 está en la Épica 14
(RDA-029, puntos 8 y 9 abiertos; D4 de la 07-02).
"""
from dataclasses import dataclass
from typing import Any

from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone

from ..eventos import registrar_evento
from ..forms import ConversionCotizacionForm
from ..models import Cotizacion, ItemPedido, Pago, Pedido
from . import items as servicios_items
from .pagos import actualizar_estado_pago_pedido

CONVERTIDA = 'convertida'
YA_ACEPTADA = 'ya_aceptada'
FORMULARIO_INVALIDO = 'formulario_invalido'


@dataclass
class ResultadoConversion:
    """Qué pasó al convertir: `estado` y, según el caso, el pedido creado o el formulario con sus errores."""
    estado: str
    cotizacion: Cotizacion
    pedido: Pedido | None = None
    form: Any = None


def crear_cotizacion(form, items_json):
    """Guarda una cotización nueva con sus ítems. Devuelve la cotización.

    `form` es un `CotizacionForm` ya validado; `items_json` es el texto del navegador, tal cual. No deja
    evento (el inventario de eventos es cerrado, RDA-008). La cotización y sus ítems son una sola unidad
    (03-03, RDA-019): si un ítem falla, la excepción sale del bloque y se revierte todo; la vista atiende
    las causas conocidas (03-04) y cualquier otra responde 500 con la traza en server.log.
    """
    with transaction.atomic():
        cotizacion = form.save()

        # --- Guardar Ítems (Espejo de crear_pedido) ---
        if items_json:
            servicios_items.crear_items_de_cotizacion(cotizacion, items_json)
        # -----------------------------------------------
    return cotizacion


def editar_cotizacion(form, items_json):
    """Guarda los cambios de una cotización y reemplaza sus ítems si llegan. Devuelve la cotización.

    `form` es un `CotizacionForm` ya validado, con la cotización como instancia. Borrar y recrear los
    ítems va junto con el guardado (03-03, RDA-019): si algo falla, la excepción sale del bloque y
    quedan los ítems y el valor anteriores. Si la cotización quedara sin ítems, lanza `SinItems` (14-09).
    No deja evento. El rechazo de una cotización `ACEPTADA` lo hace la vista, antes del formulario.
    """
    with transaction.atomic():
        cotizacion = form.save()

        if items_json:
            cotizacion.items.all().delete()
            quedan = servicios_items.crear_items_de_cotizacion(cotizacion, items_json)
        else:
            quedan = cotizacion.items.exists()
        # Sin ítems, el total quedaba en 0 (14-09, AUD-05-040). Sale del bloque y revierte todo.
        if not quedan:
            raise servicios_items.SinItems
    return cotizacion


def convertir_cotizacion(pk, usuario, datos, metodo_pago):
    """
    Toma una cotización y crea un Pedido.
    Copia el cliente, datos, productos y GENERA EL PAGO INICIAL SI EXISTE.

    `datos` son los campos del formulario de la conversión (fecha de entrega y abono) y `metodo_pago`
    el método del abono, que la vista lee de la petición con su valor por defecto.
    """
    with transaction.atomic():
        cotizacion = get_object_or_404(Cotizacion.objects.select_for_update(), pk=pk)
        if cotizacion.estado == 'ACEPTADA':
            return ResultadoConversion(YA_ACEPTADA, cotizacion)

        # 1. Validar los datos del formulario (fecha y abono)
        form = ConversionCotizacionForm(datos, valor_total=cotizacion.valor_total)
        if not form.is_valid():
            return ResultadoConversion(FORMULARIO_INVALIDO, cotizacion, form=form)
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
            creado_por=usuario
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
            Pago.objects.create(
                pedido=pedido,
                monto=abono,
                metodo=metodo_pago,
                fecha=timezone.now(),
                registrado_por=usuario,
                nota=f'Abono inicial por conversión de la cotización folio {cotizacion.folio}'
            )

            # Calcular estado financiero
            actualizar_estado_pago_pedido(pedido)
        # ---------------------------------------------

        # 5. Cerrar la Cotización
        cotizacion.estado = 'ACEPTADA'
        cotizacion.save()
        registrar_evento('cotizacion_convertida', usuario, 'cotizacion', cotizacion.pk,
                         f'Cotización folio {cotizacion.folio} convertida en el pedido #{pedido.pk}')

        return ResultadoConversion(CONVERTIDA, cotizacion, pedido=pedido)
