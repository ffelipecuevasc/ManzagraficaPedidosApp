"""Lo que comparten varios módulos de vistas (07-01).

No importa ningún módulo hermano de `pedidos.views`: los demás importan de aquí y nunca al revés,
para que no haya importaciones circulares.
"""
from functools import wraps

from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse
import logging

# Nombre fijo (D2 de la 07-01): la línea de producción sigue diciendo registrador=pedidos.views.
logger = logging.getLogger('pedidos.views')


# `ERRORES_DE_ITEM` pasó a `pedidos/services/items.py` (07-02, paso 9): lo lanzan los servicios y lo
# capturan las vistas fuera del bloque transaccional.

# Textos aprobados por el desarrollador el 2026-11-04.
TEXTO_ITEM_FALLIDO = ('No pudimos guardar el detalle de productos. Lo que escribiste sigue en pantalla: '
                      'revísalo y vuelve a guardar. Si el problema sigue, avisa en qué pantalla estabas y a qué hora.')
TEXTO_FORMULARIO_VENCIDO = 'Este formulario venció y no se guardó. Revisa los datos y vuelve a guardar.'
# 14-09 (AUD-05-040): editar exige al menos un ítem. La primera frase es el título del aviso.
TEXTO_SIN_ITEMS = ('No se guardó: falta al menos un producto. Agrega al menos uno a la lista y vuelve a guardar. '
                   'El total se calculará con los productos de la lista; lo que estaba guardado no cambió.')
# 14-08 (AUD-05-039, D2). Se completa con `.format(producto=...)`; la primera frase es el título del aviso.
TEXTO_DEMASIADOS_DECIMALES = (
    'No se guardó: hay una cantidad con más de dos decimales. Revisa «{producto}»: quítalo de la lista, '
    'agrégalo de nuevo con dos decimales como máximo (por ejemplo, 1,25) y vuelve a guardar. Lo demás que '
    'escribiste sigue en pantalla.')


def _avisar_formulario_vencido(request):
    """Un envío sin token válido no crea nada: se deja una línea INFO (sin el contenido) y se avisa al usuario."""
    logger.info('Envío sin token válido; no se guardó nada', extra={'request': request})
    messages.error(request, TEXTO_FORMULARIO_VENCIDO)


def _avisar_demasiados_decimales(request, error):
    """Es un dato mal escrito, no una falla: línea INFO sin nombres ni contenido, y aviso con el producto."""
    logger.info('Cantidad con más de dos decimales; no se guardó nada', extra={'request': request})
    messages.error(request, TEXTO_DEMASIADOS_DECIMALES.format(producto=error.producto), extra_tags='con_titulo')


# `actualizar_estado_pago_pedido` pasó a `pedidos/services/pagos.py` (07-02, paso 4).


# La frase de `403.html`, para la respuesta JSON de la API (09-01, D12).
TEXTO_SIN_ACCESO = 'No tienes acceso a esta página. Si necesitas entrar, pídeselo a quien administra el sistema.'


def solo_superusuario(vista=None, *, en_json=False):
    """Deja pasar solo a un superusuario; a los demás, 403 (09-01; RDA-017 y RDA-030).

    Va **debajo** de `@login_required` (un anónimo sigue yendo al acceso) y encima de `require_POST` o
    `require_safe`: el 403 llega antes de mirar el método y de buscar el objeto. Con `en_json=True` responde
    con el contrato de la API, `{"success": false, "errors": {...}}`, que `index.js` ya muestra.
    """
    def decorar(funcion):
        @wraps(funcion)
        def envuelta(request, *args, **kwargs):
            if request.user.is_superuser:
                return funcion(request, *args, **kwargs)
            if en_json:
                return JsonResponse({'success': False, 'errors': {'__all__': [TEXTO_SIN_ACCESO]}}, status=403)
            raise PermissionDenied
        return envuelta
    return decorar if vista is None else decorar(vista)
