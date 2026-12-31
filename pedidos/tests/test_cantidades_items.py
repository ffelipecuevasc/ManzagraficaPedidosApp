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

**Cambio deliberado (14-08, D2, decidido el 2026-12-30; R24).** La cantidad admite como máximo dos
decimales: 13 filas de la tabla y los 3 casos de más de diez cifras pasan de `guardado` a `rechazo`.
Ninguna fila se borra; cada una anota lo que guardaba antes. Lo de arriba sobre redondear la mitad vale
hasta la 14-08. Manda el valor, no el texto: `1.000` se acepta. Los negativos también se rechazan con tres
decimales (P3); con dos o menos quedan como antes, igual que el resto de ITM-05.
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
RECHAZO = 'rechazo'      # 200: aviso propio con el nombre del producto, registro INFO y no se guarda nada (14-08)

# (nombre, fragmento JSON de `cantidad` o None si la clave falta, resultado, cantidad guardada o None)
TABLA = [
    # Como los manda el navegador: un número JSON
    ('número 2', '2', GUARDADO, '2.00'),
    ('número 1.5', '1.5', GUARDADO, '1.50'),
    ('número 0.5', '0.5', GUARDADO, '0.50'),
    ('número 1.125 (mitad hacia arriba)', '1.125', RECHAZO, None),  # antes de la 14-08: guardado 1.13
    ('número 2.675', '2.675', RECHAZO, None),  # antes: 2.68
    ('número 0.005', '0.005', RECHAZO, None),  # antes: 0.01
    ('número 0.004', '0.004', RECHAZO, None),  # antes: 0.00
    ('número 0.015', '0.015', RECHAZO, None),  # antes: 0.02
    ('número 0.285', '0.285', RECHAZO, None),  # antes: 0.29
    ('número 1.005', '1.005', RECHAZO, None),  # antes: 1.01
    ('número 1e-3', '1e-3', RECHAZO, None),  # antes: 0.00
    ('número 1E2', '1E2', GUARDADO, '100.00'),
    ('número -1', '-1', GUARDADO, '-1.00'),
    ('número 0', '0', GUARDADO, '0.00'),
    ('número 99999999.99', '99999999.99', GUARDADO, '99999999.99'),
    # Depende del truncado silencioso (AUD-02-020): un valor fuera de rango se recorta al máximo de la
    # columna porque el modo SQL (como el de producción) no es estricto; con `STRICT_TRANS_TABLES`
    # daría error (`pruebas.md`, sección 4).
    ('número 100000000 (se recorta)', '100000000', GUARDADO, '99999999.99'),
    ('número 12345678.904', '12345678.904', RECHAZO, None),  # antes: 12345678.90
    ('número NaN', 'NaN', ERROR_500, None),
    ('número Infinity', 'Infinity', ERROR_500, None),
    ('número -Infinity', '-Infinity', ERROR_500, None),
    # Como las mandan las pruebas: un texto
    ('texto "2.5"', '"2.5"', GUARDADO, '2.50'),
    ('texto "1.125"', '"1.125"', RECHAZO, None),  # antes: 1.13
    ('texto "2.675"', '"2.675"', RECHAZO, None),  # antes: 2.68
    ('texto "0.004"', '"0.004"', RECHAZO, None),  # antes: 0.00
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
    # Filas del bloque F (paso 23), agregadas **antes** de cambiar la conversión y medidas con `float`: pasan
    # igual con `float` y con `Decimal`. Son los extremos donde `Decimal` trata distinto lo que `float` aceptaba
    # (texto con guion bajo, formas no finitas, desbordes) y un par de empates más.
    ('número 8.325', '8.325', RECHAZO, None),  # antes: 8.33
    ('número 1e400 (desborda el float)', '1e400', ERROR_500, None),
    ('número -1e400', '-1e400', ERROR_500, None),
    ('número 1e-400 (se queda en cero)', '1e-400', GUARDADO, '0.00'),
    ('número entero de 401 cifras', '1' + '0' * 400, ERROR_500, None),
    ('texto "1e400"', '"1e400"', ERROR_500, None),
    ('texto "1e999999999"', '"1e999999999"', ERROR_500, None),
    ('texto "1e-999999999"', '"1e-999999999"', GUARDADO, '0.00'),
    ('texto "-inf"', '"-inf"', ERROR_500, None),
    ('texto " Infinity " (con espacios)', '" Infinity "', ERROR_500, None),
    ('texto "+nan"', '"+nan"', ERROR_500, None),
    ('texto "snan"', '"snan"', AVISO, None),
    ('texto "nan123"', '"nan123"', AVISO, None),
    ('texto "1_000" (guion bajo entre dígitos)', '"1_000"', GUARDADO, '1000.00'),
    ('texto "1__0"', '"1__0"', AVISO, None),
    ('texto "_1"', '"_1"', AVISO, None),
    ('texto "1_"', '"1_"', AVISO, None),
    ('texto "0x10"', '"0x10"', AVISO, None),
    ('texto "5."', '"5."', GUARDADO, '5.00'),
    ('texto ".5"', '".5"', GUARDADO, '0.50'),
    ('texto "+2"', '"+2"', GUARDADO, '2.00'),
    ('texto "-0"', '"-0"', GUARDADO, '0.00'),
    ('texto con tabulación', '" 3\\t"', GUARDADO, '3.00'),
    ('texto con dígito arábigo', '"\\u0663"', GUARDADO, '3.00'),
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

    def comprobar_rechazo(self, puerta, items):
        with self.assertLogs('pedidos.views', 'INFO') as registro:
            respuesta, guardadas = puerta(items)
            self.assertEqual(respuesta.status_code, 200)
            ayudas.assertAviso(self, respuesta, ayudas.TEXTO_DEMASIADOS_DECIMALES.format(producto=self.producto.nombre))
        self.assertEqual(guardadas, [])
        self.assertEqual([linea.levelname for linea in registro.records], ['INFO'])

    def puertas(self):
        return self.crear_pedido, self.editar_pedido, self.crear_cotizacion, self.editar_cotizacion

    # P3: un negativo se trata igual que antes solo con hasta dos decimales. No está en la tabla (R24).
    def test_r24_un_negativo_con_tres_decimales_tambien_se_rechaza(self):
        for puerta in self.puertas():
            with self.subTest(puerta=puerta.__name__):
                self.comprobar_rechazo(puerta, self.items_json('-1.005'))

    # Resguardo (pasa antes y después): manda el valor, no el texto.
    def test_hasta_dos_decimales_se_acepta_en_las_cuatro_puertas(self):
        for puerta in self.puertas():
            for crudo, cantidad in (('1.50', '1.50'), ('1.000', '1.00'), ('"2.50"', '2.50')):
                with self.subTest(puerta=puerta.__name__, entrada=crudo):
                    respuesta, guardadas = puerta(self.items_json(crudo))
                    self.assertEqual(respuesta.status_code, 302)
                    self.assertEqual(guardadas, [Decimal(cantidad)])

    def comprobar_tabla(self, puerta):
        for nombre, crudo, esperado, cantidad in TABLA:
            with self.subTest(entrada=nombre):
                items = self.items_json(crudo)
                if esperado == GUARDADO:
                    respuesta, guardadas = puerta(items)
                    self.assertEqual(respuesta.status_code, 302)
                    self.assertEqual(guardadas, [Decimal(cantidad)])
                elif esperado == RECHAZO:
                    self.comprobar_rechazo(puerta, items)
                else:
                    with self.assertLogs(level='ERROR'):
                        respuesta, guardadas = puerta(items)
                    self.assertEqual(guardadas, [])
                    if esperado == AVISO:
                        self.assertEqual(respuesta.status_code, 200)
                        ayudas.assertAviso(self, respuesta, ayudas.TEXTO_ITEM_FALLIDO)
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


@override_settings(DEBUG=False)
class CantidadConMasDeDiezCifrasTests(TestCase):
    """Lo único que el bloque F (AUD-02-015) cambia de lo que se guarda, y por qué.

    Hasta 10 cifras significativas el resultado es **el mismo** que con `float` (la tabla de arriba y 240.000
    entradas aleatorias comparadas contra la conversión anterior, sin una diferencia). Con más de 10, el campo
    `DecimalField(10, 2)` redondeaba un `float` a 10 cifras antes de mandarlo a MySQL, y MySQL volvía a
    redondear a 2 decimales: un doble redondeo. `1234567.8949` pasaba a `1234567.895` y se guardaba como
    `1234567.90`, no como `1234567.89`. Con `Decimal` el valor llega exacto y MySQL redondea una sola vez.
    No hay una cantidad real con tantas cifras (un tercer decimal ya es raro: ITM-05); se deja fijado para
    que el cambio no pase inadvertido. Igualarlo exigiría reintroducir el `float`.

    Desde la 14-08 (R24) las tres entradas se **rechazan**, porque tienen más de dos decimales. El cálculo con
    un solo redondeo lo sigue cubriendo `test_servicios_items`, sobre `a_decimal`. Antes guardaban 1234567.89,
    1234567.89 y 3162465.90.
    """

    def test_r24_mas_de_dos_decimales_se_rechaza_tambien_con_mas_de_diez_cifras(self):
        self.client.force_login(crear_usuario())
        cliente = crear_cliente()
        producto = crear_producto(valor_neto=10_000)
        manana = (timezone.localdate() + timedelta(days=5)).isoformat()
        for crudo in ('1234567.8949', '"1234567.8949"', '3.1624659048e6'):
            with self.subTest(entrada=crudo):
                ItemPedido.objects.all().delete()
                items = (f'[{{"producto_id": "{producto.pk}", "precio_unitario": 1000, "cantidad": {crudo}}}]')
                respuesta = self.client.post('/pedidos/nuevo/', ayudas.con_token(self.client, '/pedidos/nuevo/', {
                    'cliente': cliente.pk, 'resumen_pedido': 'R', 'fecha_entrega': manana,
                    'valor_venta': 1000, 'items_json': items}))
                self.assertEqual(respuesta.status_code, 200)
                ayudas.assertAviso(self, respuesta, ayudas.TEXTO_DEMASIADOS_DECIMALES.format(producto=producto.nombre))
                self.assertFalse(ItemPedido.objects.exists())
