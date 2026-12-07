"""Lo que comparten varios módulos de vistas (07-01).

No importa ningún módulo hermano de `pedidos.views`: los demás importan de aquí y nunca al revés,
para que no haya importaciones circulares.
"""
from django.contrib import messages
from ..models import Producto
import json
import logging

# Nombre fijo (D2 de la 07-01): la línea de producción sigue diciendo registrador=pedidos.views.
logger = logging.getLogger('pedidos.views')


# Fallos de un ítem que el servidor devuelve al formulario en vez de la página 500 (03-04, decisión 3-B).
# Son las cinco causas medidas en las pruebas: producto inexistente, JSON inválido, clave ausente y
# cantidad o precio no numéricos. Cualquier otra excepción sigue yendo a la página 500 (RDA-019).
ERRORES_DE_ITEM = (json.JSONDecodeError, KeyError, TypeError, ValueError, Producto.DoesNotExist)

# Textos aprobados por el desarrollador el 2026-11-04.
TEXTO_ITEM_FALLIDO = ('No pudimos guardar el detalle de productos. Lo que escribiste sigue en pantalla: '
                      'revísalo y vuelve a guardar. Si el problema sigue, avisa en qué pantalla estabas y a qué hora.')
TEXTO_FORMULARIO_VENCIDO = 'Este formulario venció y no se guardó. Revisa los datos y vuelve a guardar.'


def _avisar_formulario_vencido(request):
    """Un envío sin token válido no crea nada: se deja una línea INFO (sin el contenido) y se avisa al usuario."""
    logger.info('Envío sin token válido; no se guardó nada', extra={'request': request})
    messages.error(request, TEXTO_FORMULARIO_VENCIDO)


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


def es_superusuario(user):
    return user.is_superuser
