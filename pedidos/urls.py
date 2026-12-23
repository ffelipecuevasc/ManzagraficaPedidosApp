from django.contrib.auth.decorators import login_required
from django.urls import path
from django.views.generic import RedirectView

from . import views

urlpatterns = [
    # ROBOTS Y FAVICON
    path('robots.txt', views.robots_txt, name='robots_txt'),
    path('favicon.ico', views.favicon_ico, name='favicon_ico'),

    # PANEL DE CONTROL
    path('', views.dashboard, name='dashboard'),

    # PEDIDOS
    path('pedidos/nuevo/', views.crear_pedido, name='crear_pedido'),
    path('pedidos/lista/', views.lista_pedidos, name='lista_pedidos'),
    path('pedidos/<int:pk>/', views.detalle_pedido, name='detalle_pedido'),
    # 07-04 (D3, P1 A): la dirección antigua `<n>/` redirige para siempre a `pedidos/<n>/`. Lleva nombre
    # propio (el inventario de rutas de las pruebas lo exige) y `login_required`, como el resto.
    path('<int:pk>/', login_required(RedirectView.as_view(pattern_name='detalle_pedido', permanent=True)),
         name='detalle_pedido_antiguo'),
    path('pedido/<int:pk>/cambiar/<str:nuevo_estado>/', views.cambiar_estado_pedido, name='cambiar_estado'),
    path('pedido/duplicar/<int:pk>/', views.duplicar_pedido, name='duplicar_pedido'),
    path('pedido/editar/<int:pk>/', views.editar_pedido, name='editar_pedido'),
    path('pedido/eliminar/<int:pk>/', views.eliminar_pedido, name='eliminar_pedido'),
    path('pedidos/trabajo-semanal/', views.trabajo_semanal, name='trabajo_semanal'),
    path('pedidos/estadisticas/', views.estadisticas_pedidos, name='estadisticas_pedidos'),

    # CLIENTES
    path('api/cliente/nuevo/', views.api_crear_cliente_rapido, name='api_crear_cliente_rapido'),
    path('clientes/lista/', views.lista_clientes, name='lista_clientes'),
    path('clientes/nuevo/', views.crear_cliente, name='crear_cliente'),
    path('clientes/editar/<int:pk>/', views.editar_cliente, name='editar_cliente'),
    path('clientes/eliminar/<int:pk>/', views.eliminar_cliente, name='eliminar_cliente'),

    # COTIZACIONES (NUEVO MÓDULO FASE A)
    path('cotizaciones/lista/', views.lista_cotizaciones, name='lista_cotizaciones'),
    path('cotizaciones/nueva/', views.crear_cotizacion, name='crear_cotizacion'),
    path('cotizaciones/detalle/<int:pk>/', views.detalle_cotizacion, name='detalle_cotizacion'),
    path('cotizaciones/editar/<int:pk>/', views.editar_cotizacion, name='editar_cotizacion'),
    path('cotizaciones/eliminar/<int:pk>/', views.eliminar_cotizacion, name='eliminar_cotizacion'),
    path('cotizaciones/convertir/<int:pk>/', views.convertir_a_pedido, name='convertir_a_pedido'),
    path('cotizaciones/<int:pk>/pdf/', views.exportar_cotizacion_pdf, name='exportar_cotizacion_pdf'),

    # PRODUCTOS
    path('productos/lista/', views.lista_productos, name='lista_productos'),
    path('productos/nuevo/', views.crear_producto, name='crear_producto'),
    path('productos/editar/<int:pk>/', views.editar_producto, name='editar_producto'),
    path('productos/eliminar/<int:pk>/', views.eliminar_producto, name='eliminar_producto'),
    path('api/producto/nuevo/', views.api_crear_producto_rapido, name='api_crear_producto_rapido'),
    path('productos/<int:pk>/', views.detalle_producto, name='detalle_producto'),

    # GESTIÓN DE BD
    path('base_datos/respaldar_bd/', views.respaldar_bd, name='respaldar_bd'),
    path('base_datos/respaldar_bd/accion/', views.generar_respaldo_bd, name='generar_respaldo_bd'),
    path('base_datos/respaldar_bd/descargar/<str:nombre>/', views.descargar_respaldo_bd, name='descargar_respaldo_bd'),
    path('base_datos/restaurar_bd/', views.restaurar_bd, name='restaurar_bd'),
    path('base_datos/estadisticas_bd/', views.estadisticas_bd, name='estadisticas_bd'),

    # PAGOS
    path('pagos/lista/', views.lista_pagos, name='lista_pagos'),
    path('pagos/ingresar/', views.ingresar_pago, name='ingresar_pago_general'),
    path('pagos/ingresar/<int:pedido_id>/', views.ingresar_pago, name='ingresar_pago'),
    path('pagos/detalle/<int:pk>/', views.detalle_pago, name='detalle_pago'),
    path('pagos/editar/<int:pk>/', views.editar_pago, name='editar_pago'),
    path('pagos/eliminar/<int:pk>/', views.eliminar_pago, name='eliminar_pago'),
    path('pagos/estadisticas/', views.estadisticas_pagos, name='estadisticas_pagos'),
]