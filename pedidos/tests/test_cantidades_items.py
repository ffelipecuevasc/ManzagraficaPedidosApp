"""Caracterización de la cantidad de un ítem: qué se guarda hoy con cada entrada (07-02, paso 9).

Fija el comportamiento **actual** de las cuatro puertas que crean ítems (crear y editar pedido, crear y
editar cotización) con una tabla de entradas, tal como las manda el navegador (un **número** JSON:
`index.js` usa `parseFloat`) y como las mandan las pruebas (un **texto**). Los valores se midieron
corriendo el código de la 07-01 (2026-12-15), antes de mover nada, y son la red de seguridad del bloque
F (AUD-02-015): cuando la cantidad pase por `Decimal`, **ninguna fila de esta tabla puede cambiar**.

Hechos que la tabla deja a la vista (medidos, no inferidos):

- La mitad se redondea hacia arriba: 1,125 → 1,13; 0,005 → 0,01; 1,005 → 1,01. El redondeo ocurre en
  Django antes de MySQL.
- Un valor sobre el máximo de `DecimalField(10, 2)` se recorta a 99999999,99 en silencio (el modo SQL de
  producción no es estricto, AUD-02-020).
- Cero, negativos y `false` se guardan; el servidor no los rechaza (ITM-05: la regla de la cantidad
  vive solo en el navegador).
- Un texto que no es número (`"abc"`, `"1,5"`, `""`), `null`, una lista, un objeto o la clave ausente
  devuelven el formulario con el aviso fijo (`ERRORES_DE_ITEM`); `NaN` e `Infinity` (que `json.loads`
  acepta) responden la página 500.

No es una opinión sobre qué debería pasar: es lo que pasa. Cambiarlo es otra decisión (ITM-05).
"""
from datetime import timedelta
from decimal import Decimal

from django.test import TestCase, override_settings
from django.utils import timezone

from pedidos.models import ItemCotizacion, ItemPedido

from . import ayudas
from .factorias import crear_cliente, crear_cotizacion, crear_pedido, crear_producto, crear_usuario

GUARDADO = 'guardado'
AVISO = 'aviso'          # 200: el formulario vuelve con TEXTO_ITEM_FALLIDO y no se guarda nada
ERROR_500 = 'http500'    # la página 500 y no se guarda nada

# (nombre, fragmento JSON de `cantidad` o None si la clave falta, resultado, cantidad guardada o None)
TABLA = [
    # Como los manda el navegador: un número JSON
    ('número 2', '2', GUARDADO, '2.00'),
    ('número 1.5', '1.5', GUARDADO, '1.50'),
    ('número 0.5', '0.5', GUARDADO, '0.50'),
    ('número 1.125 (mitad hacia arriba)', '1.125', GUARDADO, '1.13'),
    ('número 2.675', '2.675', GUARDADO, '2.68'),
    ('número 0.005', '0.005', GUARDADO, '0.01'),
    ('número 0.004', '0.004', GUARDADO, '0.00'),
    ('número 0.015', '0.015', GUARDADO, '0.02'),
    ('número 0.285', '0.285', GUARDADO, '0.29'),
    ('número 1.005', '1.005', GUARDADO, '1.01'),
    ('número 1e-3', '1e-3', GUARDADO, '0.00'),
    ('número 1E2', '1E2', GUARDADO, '100.00'),
    ('número -1', '-1', GUARDADO, '-1.00'),
    ('número 0', '0', GUARDADO, '0.00'),
    ('número 99999999.99', '99999999.99', GUARDADO, '99999999.99'),
    # Depende del truncado silencioso (AUD-02-020): un valor fuera de rango se recorta al máximo de la
    # columna porque el modo SQL (como el de producción) no es estricto; con `STRICT_TRANS_TABLES`
    # daría error (`pruebas.md`, sección 4).
    ('número 100000000 (se recorta)', '100000000', GUARDADO, '99999999.99'),
    ('número 12345678.904', '12345678.904', GUARDADO, '12345678.90'),
    ('número NaN', 'NaN', ERROR_500, None),
    ('número Infinity', 'Infinity', ERROR_500, None),
    ('número -Infinity', '-Infinity', ERROR_500, None),
    # Como las mandan las pruebas: un texto
    ('texto "2.5"', '"2.5"', GUARDADO, '2.50'),
    ('texto "1.125"', '"1.125"', GUARDADO, '1.13'),
    ('texto "2.675"', '"2.675"', GUARDADO, '2.68'),
    ('texto "0.004"', '"0.004"', GUARDADO, '0.00'),
    ('texto " 3 " (con espacios)', '" 3 "', GUARDADO, '3.00'),
    ('texto "1e2"', '"1e2"', GUARDADO, '100.00'),
    ('texto "1,5" (coma)', '"1,5"', AVISO, None),
    ('texto "abc"', '"abc"', AVISO, None),
    ('texto vacío', '""', AVISO, None),
    ('texto "nan"', '"nan"', ERROR_500, None),
    ('texto "inf"', '"inf"', ERROR_500, None),
    # Otros tipos JSON
    ('null', 'null', AVISO, None),
    ('true', 'true', GUARDADO, '1.00'),
    ('false', 'false', GUARDADO, '0.00'),
    ('lista vacía', '[]', AVISO, None),
    ('objeto vacío', '{}', AVISO, None),
    ('clave ausente', None, AVISO, None),
]


@override_settings(DEBUG=False)
class CantidadDeUnItemTests(TestCase):
    def setUp(self):
        self.client.raise_request_exception = False
        self.client.force_login(crear_usuario())
        self.cliente = crear_cliente()
        self.producto = crear_producto(valor_neto=10_000)
        self.manana = (timezone.localdate() + timedelta(days=5)).isoformat()

    def items_json(self, crudo):
        base = f'"producto_id": "{self.producto.pk}", "precio_unitario": 1000'
        return '[{' + base + ('' if crudo is None else f', "cantidad": {crudo}') + '}]'

    # Las cuatro puertas: cada una devuelve (respuesta, cantidades guardadas)
    def crear_pedido(self, items):
        ItemPedido.objects.all().delete()
        respuesta = self.client.post('/pedidos/nuevo/', ayudas.con_token(self.client, '/pedidos/nuevo/', {
            'cliente': self.cliente.pk, 'resumen_pedido': 'R', 'fecha_entrega': self.manana,
            'valor_venta': 1000, 'items_json': items}))
        return respuesta, list(ItemPedido.objects.values_list('cantidad', flat=True))

    def editar_pedido(self, items):
        pedido = crear_pedido(cliente=self.cliente, valor_venta=1000)
        respuesta = self.client.post(f'/pedido/editar/{pedido.pk}/', {
            'cliente': self.cliente.pk, 'resumen_pedido': 'R', 'fecha_entrega': self.manana,
            'valor_venta': 1000, 'items_json': items})
        return respuesta, list(ItemPedido.objects.filter(pedido=pedido).values_list('cantidad', flat=True))

    def datos_cotizacion(self, items):
        return {'cliente': self.cliente.pk, 'resumen': 'C', 'detalles': '<p>D</p>', 'valor_total': 1000,
                'validez': 15, 'fecha_emision': timezone.localdate().isoformat(), 'items_json': items}

    def crear_cotizacion(self, items):
        ItemCotizacion.objects.all().delete()
        datos = ayudas.con_token(self.client, '/cotizaciones/nueva/', self.datos_cotizacion(items))
        respuesta = self.client.post('/cotizaciones/nueva/', datos)
        return respuesta, list(ItemCotizacion.objects.values_list('cantidad', flat=True))

    def editar_cotizacion(self, items):
        cotizacion = crear_cotizacion(cliente=self.cliente, valor_total=1000)
        respuesta = self.client.post(f'/cotizaciones/editar/{cotizacion.pk}/', self.datos_cotizacion(items))
        return respuesta, list(ItemCotizacion.objects.filter(cotizacion=cotizacion)
                               .values_list('cantidad', flat=True))

    def comprobar_tabla(self, puerta):
        for nombre, crudo, esperado, cantidad in TABLA:
            with self.subTest(entrada=nombre):
                items = self.items_json(crudo)
                if esperado == GUARDADO:
                    respuesta, guardadas = puerta(items)
                    self.assertEqual(respuesta.status_code, 302)
                    self.assertEqual(guardadas, [Decimal(cantidad)])
                else:
                    with self.assertLogs(level='ERROR'):
                        respuesta, guardadas = puerta(items)
                    self.assertEqual(guardadas, [])
                    if esperado == AVISO:
                        self.assertEqual(respuesta.status_code, 200)
                        self.assertContains(respuesta, ayudas.TEXTO_ITEM_FALLIDO)
                    else:
                        self.assertEqual(respuesta.status_code, 500)

    def test_crear_pedido(self):
        self.comprobar_tabla(self.crear_pedido)

    def test_editar_pedido(self):
        self.comprobar_tabla(self.editar_pedido)

    def test_crear_cotizacion(self):
        self.comprobar_tabla(self.crear_cotizacion)

    def test_editar_cotizacion(self):
        self.comprobar_tabla(self.editar_cotizacion)
