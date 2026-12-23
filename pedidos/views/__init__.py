"""Vistas de la aplicación, un módulo por dominio (07-01, RDA-015).

Este archivo solo reexporta las vistas, para que `pedidos/urls.py` siga usando `views.crear_pedido` y
`PedidosApp/urls.py` siga apuntando a `'pedidos.views.error_404'` sin cambios.

Exporta **solo** vistas (D1 de la 07-01). Las funciones auxiliares, constantes y nombres importados
(`registrar_evento`, `generar_respaldo_mysql`, `Paginator`...) viven en su módulo y no se ven desde
aquí: así, una prueba que parche `pedidos.views.registrar_evento` falla con `AttributeError` en vez de
parchar una copia que ninguna vista usa. Para parchar, apunta al módulo donde se usa el nombre, por
ejemplo `pedidos.views.pagos.registrar_evento`.

Dependencias en una sola dirección: `comun` no importa ningún módulo hermano; los módulos de dominio
importan de `comun` y nunca entre sí; este archivo importa de todos.
"""
from .clientes import api_crear_cliente_rapido, crear_cliente, editar_cliente, eliminar_cliente, lista_clientes
from .cotizaciones import (convertir_a_pedido, crear_cotizacion, detalle_cotizacion, editar_cotizacion,
                           eliminar_cotizacion, exportar_cotizacion_pdf, lista_cotizaciones)
from .errores import error_404, error_500, favicon_ico, robots_txt
from .estadisticas import estadisticas_pagos, estadisticas_pedidos
from .pagos import detalle_pago, editar_pago, eliminar_pago, ingresar_pago, lista_pagos
from .panel import dashboard
from .pedidos import (cambiar_estado_pedido, crear_pedido, detalle_pedido, duplicar_pedido, editar_pedido,
                      eliminar_pedido, lista_pedidos)
from .productos import (api_crear_producto_rapido, crear_producto, detalle_producto, editar_producto,
                        eliminar_producto, lista_productos)
from .respaldos import (descargar_respaldo_bd, estadisticas_bd, generar_respaldo_bd, respaldar_bd,
                        restaurar_bd)
from .trabajo_semanal import trabajo_semanal

__all__ = [
    # Pedidos
    'crear_pedido', 'editar_pedido', 'eliminar_pedido', 'detalle_pedido', 'cambiar_estado_pedido',
    'lista_pedidos', 'duplicar_pedido',
    # Cotizaciones
    'lista_cotizaciones', 'crear_cotizacion', 'editar_cotizacion', 'detalle_cotizacion',
    'eliminar_cotizacion', 'convertir_a_pedido', 'exportar_cotizacion_pdf',
    # Clientes
    'lista_clientes', 'crear_cliente', 'editar_cliente', 'eliminar_cliente', 'api_crear_cliente_rapido',
    # Productos
    'lista_productos', 'crear_producto', 'editar_producto', 'eliminar_producto', 'detalle_producto',
    'api_crear_producto_rapido',
    # Pagos
    'lista_pagos', 'ingresar_pago', 'editar_pago', 'eliminar_pago', 'detalle_pago',
    # Respaldos y base de datos
    'respaldar_bd', 'descargar_respaldo_bd', 'generar_respaldo_bd', 'restaurar_bd', 'estadisticas_bd',
    # Estadísticas, panel y trabajo semanal
    'estadisticas_pedidos', 'estadisticas_pagos', 'dashboard', 'trabajo_semanal',
    # Errores, robots.txt y favicon.ico
    'error_404', 'error_500', 'robots_txt', 'favicon_ico',
]
