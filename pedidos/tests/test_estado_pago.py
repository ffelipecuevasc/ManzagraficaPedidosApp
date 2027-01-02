"""`estado_pago` sigue a los pagos en todo el ciclo de un pedido (07-04, D4, AUD-01-026).

Prueba de caracterización: se espera en verde. `estado_pago` es una doble fuente de verdad (se guarda en
`Pedido` y se deriva de los pagos); esta prueba encadena las escrituras reales por las vistas y los
servicios y, **después de cada una**, compara el campo con el oráculo `ayudas.estado_pago_esperado`, que
suma los pagos en Python sin usar el modelo ni el servicio. No repara filas históricas (decisión 6-A de
la 03-03) y usa valores mayores que cero: el caso de `valor_venta = 0` queda fuera (registro, sección 4).
Si falla, no se corrige aquí (P4 de la 07-04, `AGENTS.md`, sección 11).
"""
from datetime import timedelta

from django.test import TestCase
from django.utils import timezone

from pedidos.models import Pago, Pedido

from . import ayudas, factorias


class EstadoPagoSigueALosPagosTests(TestCase):
    def setUp(self):
        self.client.force_login(factorias.crear_superusuario())   # 09-01: el ciclo elimina un pago.
        self.cliente = factorias.crear_cliente()
        self.pedidos = []   # todos los pedidos que el ciclo va creando

    def enviar(self, ruta, datos):
        datos = ayudas.con_token(self.client, ruta, datos)
        with self.captureOnCommitCallbacks(execute=True):
            respuesta = self.client.post(ruta, datos)
        self.assertEqual(respuesta.status_code, 302, f'{ruta}: {respuesta.status_code}')
        return respuesta

    def comprobar(self, paso, **esperado):
        """Cada pedido conocido coincide con el oráculo; `esperado` fija además el valor de algunos."""
        for pedido in self.pedidos:
            pedido.refresh_from_db()
            self.assertEqual(pedido.estado_pago, ayudas.estado_pago_esperado(pedido),
                             f'{paso}: el pedido {pedido.pk} no coincide con sus pagos')
        for nombre, estado in esperado.items():
            self.assertEqual(getattr(self, nombre).estado_pago, estado, f'{paso}: {nombre}')

    def test_estado_pago_sigue_a_los_pagos_en_todo_el_ciclo(self):
        # (a) Crear un pedido con abono parcial.
        # Con un ítem: desde la 14-09 no se puede guardar la edición de un pedido sin ítems.
        self.enviar('/pedidos/nuevo/', {
            'cliente': self.cliente.pk, 'resumen_pedido': 'Ciclo', 'valor_venta': 10_000,
            'abono_inicial': 4_000,
            'items_json': ayudas.items_json((factorias.crear_producto(), '1', 10_000))})
        self.pedido = Pedido.objects.get()
        self.pedidos.append(self.pedido)
        self.comprobar('a) crear con abono', pedido='PARCIAL')

        datos_edicion = {'cliente': self.cliente.pk, 'resumen_pedido': 'Ciclo'}

        # (b) Editar el pedido: el valor de venta pasa a lo ya abonado, sube y vuelve a 10.000.
        self.enviar(f'/pedido/editar/{self.pedido.pk}/', {**datos_edicion, 'valor_venta': 4_000})
        self.comprobar('b1) editar a lo abonado', pedido='PAGADO')
        self.enviar(f'/pedido/editar/{self.pedido.pk}/', {**datos_edicion, 'valor_venta': 20_000})
        self.comprobar('b2) editar al alza', pedido='PARCIAL')
        self.enviar(f'/pedido/editar/{self.pedido.pk}/', {**datos_edicion, 'valor_venta': 10_000})
        self.comprobar('b3) editar a 10.000', pedido='PARCIAL')

        # (c) Crear un pago que completa la deuda.
        self.enviar('/pagos/ingresar/', {
            'pedido': self.pedido.pk, 'monto': 6_000, 'metodo': 'EFECTIVO', 'nota': ''})
        self.comprobar('c) crear pago que completa', pedido='PAGADO')
        pago = Pago.objects.filter(pedido=self.pedido).order_by('-id').first()

        # (d) Editar ese pago a un monto menor.
        self.enviar(f'/pagos/editar/{pago.pk}/', {
            'pedido': self.pedido.pk, 'monto': 3_000, 'metodo': 'EFECTIVO', 'nota': ''})
        self.comprobar('d) editar el pago a menos', pedido='PARCIAL')

        # (e) Eliminar ese pago y después el abono inicial.
        self.enviar(f'/pagos/eliminar/{pago.pk}/', {})
        self.comprobar('e1) eliminar el pago', pedido='PARCIAL')
        abono = Pago.objects.get(pedido=self.pedido)
        self.enviar(f'/pagos/eliminar/{abono.pk}/', {})
        self.comprobar('e2) eliminar el abono inicial', pedido='PENDIENTE')

        # (f) Convertir cotizaciones: con abono parcial y sin abono.
        for valor_abonado, esperado in ((5_000, 'PARCIAL'), (0, 'PENDIENTE')):
            cotizacion = factorias.crear_cotizacion(
                cliente=self.cliente, valor_total=20_000, estado='ENVIADA',
                items=[{'cantidad': '2', 'precio_unitario': 10_000}])
            self.enviar(f'/cotizaciones/convertir/{cotizacion.pk}/', {
                'fecha_entrega': '2026-12-30', 'valor_abonado': valor_abonado})
            convertido = Pedido.objects.order_by('-id').first()
            self.assertNotIn(convertido, self.pedidos)
            self.pedidos.append(convertido)
            self.convertido = convertido
            self.comprobar(f'f) convertir con abono {valor_abonado}', convertido=esperado)

        # (g) Duplicar un pedido ya pagado: el nuevo nace sin pagos y el original no cambia.
        self.enviar('/pagos/ingresar/', {
            'pedido': self.pedido.pk, 'monto': 10_000, 'metodo': 'EFECTIVO', 'nota': ''})
        self.comprobar('g0) pagar el original', pedido='PAGADO')
        self.enviar(f'/pedido/duplicar/{self.pedido.pk}/', {
            'fecha_entrega': (timezone.localdate() + timedelta(days=2)).isoformat()})
        copia = Pedido.objects.order_by('-id').first()
        self.assertNotIn(copia, self.pedidos)
        self.pedidos.append(copia)
        self.copia = copia
        self.comprobar('g) duplicar', pedido='PAGADO', copia='PENDIENTE')
