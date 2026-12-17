"""Consultas por fila en plantillas (iteración 05-02, AUD-01-008).

Antes de la 05-02, las plantillas leían `saldo_pendiente` y `total_pagado_real`, propiedades del
modelo que hacen una consulta cada vez que se leen. En estadísticas de pagos eso daba ≈ 2 consultas
por deudor. Estas pruebas exigen:

1. Que el número de consultas no crezca con los deudores ni con los pagos (`assertNumQueries`).
2. Que la cifra que ve el usuario siga siendo `valor_venta − suma de pagos` (pasa antes y después).

Los pedidos se crean **sin ítems**: el +1 por ítem del detalle de pedido es AUD-05-036 (Épica 14,
D2 de la 05-02) y no debe mover estas cifras.

Con `es-cl`, `intcomma` separa los miles con un espacio duro (\\xa0), no con un punto
(ver `test_eliminar_pedido.py`); por eso las cifras se arman con `pesos()`.
"""
from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext

from . import ayudas
from .factorias import crear_pago, crear_pedido, crear_usuario

# Consultas fijas tras la 05-02, medidas en fábrica (bitácora 05-02). Si una cambia, la bitácora
# explica por qué: subir este número sin explicación es volver a abrir un N+1.
CONSULTAS_DETALLE_PEDIDO = 6   # antes 9: las 3 lecturas de propiedades
CONSULTAS_DETALLE_PAGO = 5     # antes 8: las 3 lecturas del saldo (`:149`, `:151`, `:154`)
CONSULTAS_FORMULARIO_CON_PEDIDO = 7  # antes 9: el monto sugerido y el saldo de la plantilla


def pesos(monto):
    """Cómo pinta la plantilla `${{ x|intcomma }}` con `es-cl`."""
    return '$' + f'{monto:,}'.replace(',', '\xa0')


def crear_deudor(valor_venta=10_000, pagado=4_000):
    """Pedido TERMINADO con saldo > 0. La factoría pone teléfono: se pinta el enlace de WhatsApp,
    que es el peor caso de la plantilla (lee el saldo dos veces)."""
    pedido = crear_pedido(valor_venta=valor_venta, estado='TERMINADO')
    if pagado:
        crear_pago(pedido, monto=pagado)
    return pedido


def contar(client, ruta):
    with CaptureQueriesContext(connection) as consultas:
        respuesta = client.get(ruta)
    return respuesta, len(consultas)


class EstadisticasPagosConsultasTests(TestCase):
    def setUp(self):
        self.client.force_login(crear_usuario())

    def test_consultas_no_crecen_con_los_deudores(self):
        crear_deudor()
        self.client.get('/pagos/estadisticas/')  # primera visita: sesión ya cargada
        _, con_uno = contar(self.client, '/pagos/estadisticas/')
        for _ in range(4):
            crear_deudor()
        with self.assertNumQueries(con_uno):
            respuesta = self.client.get('/pagos/estadisticas/')
        self.assertEqual(respuesta.status_code, 200)

    def test_saldo_mostrado_es_valor_menos_pagos(self):
        crear_deudor(valor_venta=12_345, pagado=2_345)      # saldo 10.000
        crear_deudor(valor_venta=7_777, pagado=0)            # sin pagos: saldo 7.777
        respuesta = self.client.get('/pagos/estadisticas/')
        self.assertContains(respuesta, pesos(10_000))
        self.assertContains(respuesta, pesos(7_777))


class DetallePedidoConsultasTests(TestCase):
    def setUp(self):
        self.client.force_login(crear_usuario())

    def _consultas(self, pedido):
        self.client.get(ayudas.ruta_del_detalle(pedido.pk))
        return contar(self.client, ayudas.ruta_del_detalle(pedido.pk))

    def test_consultas_fijas_sin_pagos(self):
        _, n = self._consultas(crear_pedido(valor_venta=10_000))
        self.assertEqual(n, CONSULTAS_DETALLE_PEDIDO)

    def test_consultas_fijas_con_tres_pagos(self):
        pedido = crear_pedido(valor_venta=10_000)
        for _ in range(3):
            crear_pago(pedido, monto=1_000)
        _, n = self._consultas(pedido)
        self.assertEqual(n, CONSULTAS_DETALLE_PEDIDO)

    def test_cifras_sin_pagos_con_pagos_y_con_pago_de_mas(self):
        casos = [
            (11_111, [], 11_111, 0),                 # sin pagos
            (10_000, [2_500, 1_500], 6_000, 4_000),  # parcial
            (10_000, [8_000, 4_000], -2_000, 12_000),  # pago de más: saldo negativo
        ]
        for valor, montos, saldo, pagado in casos:
            with self.subTest(valor=valor, montos=montos):
                pedido = crear_pedido(valor_venta=valor)
                for monto in montos:
                    crear_pago(pedido, monto=monto)
                respuesta = self.client.get(ayudas.ruta_del_detalle(pedido.pk))
                self.assertContains(respuesta, pesos(saldo))
                self.assertContains(respuesta, pesos(pagado))


class DetallePagoConsultasTests(TestCase):
    def setUp(self):
        self.client.force_login(crear_usuario())

    def test_saldo(self):
        pedido = crear_pedido(valor_venta=10_000)
        pago = crear_pago(pedido, monto=3_000)
        crear_pago(pedido, monto=1_000)
        respuesta = self.client.get(f'/pagos/detalle/{pago.pk}/')
        self.assertContains(respuesta, 'Saldo Pendiente: ' + pesos(6_000))

    def test_consultas_fijas(self):
        pedido = crear_pedido(valor_venta=10_000)
        pago = crear_pago(pedido, monto=3_000)
        self.client.get(f'/pagos/detalle/{pago.pk}/')
        _, n = contar(self.client, f'/pagos/detalle/{pago.pk}/')
        self.assertEqual(n, CONSULTAS_DETALLE_PAGO)


class FormularioPagoConsultasTests(TestCase):
    def setUp(self):
        self.client.force_login(crear_usuario())

    def test_saldo(self):
        pedido = crear_pedido(valor_venta=10_000)
        crear_pago(pedido, monto=3_500)
        respuesta = self.client.get(f'/pagos/ingresar/{pedido.pk}/')
        self.assertContains(respuesta, pesos(6_500))

    def test_consultas_fijas(self):
        pedido = crear_pedido(valor_venta=10_000)
        crear_pago(pedido, monto=3_500)
        self.client.get(f'/pagos/ingresar/{pedido.pk}/')
        _, n = contar(self.client, f'/pagos/ingresar/{pedido.pk}/')
        self.assertEqual(n, CONSULTAS_FORMULARIO_CON_PEDIDO)
