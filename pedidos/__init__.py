"""Aplicación de pedidos, cotizaciones y pagos de Manza Gráfica.

INICIO_CARGA (iteración 05-01): instante en que Python importa este paquete, el primer código de
`pedidos` que corre al arrancar. Django lo importa al configurar el registro (`settings.LOGGING`
apunta a `pedidos.registro`), dentro de `django.setup()` y antes de cargar las aplicaciones.
`PedidosConfig.ready()` lo resta para escribir la línea `aplicacion_lista`.

Queda fuera de la cuenta lo anterior a este punto: el arranque de Python y de uWSGI, importar
Django y leer `PedidosApp/settings.py`. También lo posterior a `ready()`: cargar el middleware y
la primera petición (URL y vistas). Por eso la cifra siempre es menor que el `ready in` de uWSGI.
"""
import time

INICIO_CARGA = time.perf_counter()
