"""Pruebas directas de los servicios de pagos, sin cliente HTTP (07-02, paso 10).

Cada servicio escribe el pago y el estado financiero de los pedidos afectados y deja el evento, todo en
un solo `transaction.atomic()` (03-03, AUD-02-004, R12). Estas pruebas fijan lo que hacían las vistas
antes de moverlas; las pruebas por HTTP (`test_pedidos.PagosTests`, `test_pagos`, `test_pagos_ids`,
`test_fronteras_transaccionales`) siguen siendo el oráculo de la vista.

Dos trampas que estas pruebas cubren a propósito:

- `modificar_pago`: al validar, el `ModelForm` ya cambió `pago.pedido_id` en memoria. El pedido anterior
  lo captura la vista **antes** de armar el formulario y se lo pasa al servicio.
- `eliminar_pago`: tras `pago.delete()` el `pk` de la instancia queda en `None`; el evento debe llevar el
  `pk` capturado antes de borrar.
"""
import inspect
from unittest import mock

from django.test import TestCase

from pedidos.forms import PagoForm
from pedidos.models import Pago, Pedido, RegistroEvento

from .factorias import crear_pago, crear_pedido, crear_usuario


class PagosDirectosBase(TestCase):
    def setUp(self):
        from pedidos.services import pagos
        self.servicio = pagos
        self.usuario = crear_usuario()
        self.pedido = crear_pedido(valor_venta=10_000)

    def datos(self, pedido=None, monto=4_000, metodo='EFECTIVO', nota=''):
        return {'pedido': (pedido or self.pedido).pk, 'monto': monto, 'metodo': metodo, 'nota': nota}

    def estado(self, pedido=None):
        pedido = pedido or self.pedido
        pedido.refresh_from_db()
        return pedido.estado_pago

    def con_eventos(self):
        return self.captureOnCommitCallbacks(execute=True)

    def falla_al_final(self):
        return mock.patch.object(self.servicio, 'registrar_evento', side_effect=RuntimeError('falla de prueba'))


class RegistrarPagoDirectoTests(PagosDirectosBase):
    def registrar(self, **campos):
        form = PagoForm(self.datos(**campos))
        self.assertTrue(form.is_valid(), form.errors)
        with self.con_eventos():
            return self.servicio.registrar_pago(form, self.usuario)

    def test_guarda_el_pago_con_su_autor_y_lo_devuelve(self):
        pago = self.registrar(monto=4_000, metodo='TRANSFERENCIA', nota='abono')

        self.assertEqual(Pago.objects.get(), pago)
        self.assertEqual((pago.pedido, pago.monto, pago.metodo, pago.nota, pago.registrado_por),
                         (self.pedido, 4_000, 'TRANSFERENCIA', 'abono', self.usuario))

    def test_el_estado_financiero_sigue_al_pago(self):
        self.registrar(monto=4_000)
        self.assertEqual(self.estado(), 'PARCIAL')

        self.registrar(monto=6_000)
        self.assertEqual(self.estado(), 'PAGADO')

    def test_deja_un_evento_con_el_resumen_de_siempre(self):
        pago = self.registrar()

        evento = RegistroEvento.objects.get()
        self.assertEqual((evento.tipo, evento.entidad, evento.entidad_id, evento.usuario),
                         ('pago_registrado', 'pago', pago.pk, self.usuario))
        self.assertEqual(evento.resumen, f'Pago #{pago.pk} registrado en el pedido #{self.pedido.pk}')

    def test_un_fallo_al_final_no_deja_pago_ni_estado_ni_evento(self):
        with self.falla_al_final():
            with self.assertRaises(RuntimeError):
                self.registrar()

        self.assertEqual((Pago.objects.count(), self.estado(), RegistroEvento.objects.count()), (0, 'PENDIENTE', 0))

    def test_la_frontera_es_una_transaccion_sin_captura(self):
        fuente = inspect.getsource(self.servicio.registrar_pago)
        self.assertEqual(fuente.count('transaction.atomic()'), 1)
        self.assertNotIn('except', fuente)
        self.assertNotIn('request', inspect.signature(self.servicio.registrar_pago).parameters)


class ModificarPagoDirectoTests(PagosDirectosBase):
    def setUp(self):
        super().setUp()
        self.pago = crear_pago(self.pedido, monto=10_000)
        self.pedido.estado_pago = 'PAGADO'
        self.pedido.save()

    def modificar(self, **campos):
        # Como la vista: el pedido anterior se lee ANTES de armar el formulario.
        anterior = Pedido.objects.get(pk=self.pago.pedido_id)
        form = PagoForm(self.datos(**campos), instance=self.pago)
        self.assertTrue(form.is_valid(), form.errors)
        with self.con_eventos():
            return self.servicio.modificar_pago(form, self.usuario, anterior)

    def test_cambiar_el_monto_recalcula_el_estado(self):
        pago = self.modificar(monto=3_000)

        self.pago.refresh_from_db()
        self.assertEqual((pago, self.pago.monto), (self.pago, 3_000))
        self.assertEqual(self.estado(), 'PARCIAL')

    def test_cambiar_de_pedido_recalcula_los_dos(self):
        otro = crear_pedido(valor_venta=5_000)

        self.modificar(pedido=otro, monto=5_000)

        self.pago.refresh_from_db()
        self.assertEqual(self.pago.pedido, otro)
        self.assertEqual((self.estado(), self.estado(otro)), ('PENDIENTE', 'PAGADO'))

    def test_deja_un_evento_con_el_resumen_de_siempre(self):
        self.modificar(monto=3_000)

        evento = RegistroEvento.objects.get()
        self.assertEqual((evento.tipo, evento.entidad, evento.entidad_id, evento.usuario),
                         ('pago_modificado', 'pago', self.pago.pk, self.usuario))
        self.assertEqual(evento.resumen, f'Pago #{self.pago.pk} modificado en el pedido #{self.pedido.pk}')

    def test_un_fallo_al_final_deja_el_pago_y_los_estados_como_estaban(self):
        otro = crear_pedido(valor_venta=5_000)

        with self.falla_al_final():
            with self.assertRaises(RuntimeError):
                self.modificar(pedido=otro, monto=5_000)

        pago = Pago.objects.get()
        self.assertEqual((pago.monto, pago.pedido_id, self.estado(), self.estado(otro), RegistroEvento.objects.count()),
                         (10_000, self.pedido.pk, 'PAGADO', 'PENDIENTE', 0))

    def test_la_frontera_es_una_transaccion_sin_captura(self):
        fuente = inspect.getsource(self.servicio.modificar_pago)
        self.assertEqual(fuente.count('transaction.atomic()'), 1)
        self.assertNotIn('except', fuente)
        self.assertNotIn('request', inspect.signature(self.servicio.modificar_pago).parameters)


class EliminarPagoDirectoTests(PagosDirectosBase):
    def setUp(self):
        super().setUp()
        self.pago = crear_pago(self.pedido, monto=10_000)
        self.pedido.estado_pago = 'PAGADO'
        self.pedido.save()

    def eliminar(self):
        with self.con_eventos():
            return self.servicio.eliminar_pago(self.pago, self.usuario)

    def test_borra_el_pago_y_recalcula_el_estado(self):
        self.eliminar()

        self.assertEqual((Pago.objects.count(), self.estado()), (0, 'PENDIENTE'))

    def test_con_otro_pago_que_queda_el_pedido_vuelve_a_parcial(self):
        crear_pago(self.pedido, monto=2_000)
        self.pedido.estado_pago = 'PAGADO'
        self.pedido.save()

        self.eliminar()

        self.assertEqual((Pago.objects.count(), self.estado()), (1, 'PARCIAL'))

    def test_el_evento_lleva_el_pk_del_pago_borrado(self):
        # Tras `delete()` el pk de la instancia queda en None: el evento usa el capturado antes.
        pk = self.pago.pk

        self.eliminar()

        evento = RegistroEvento.objects.get()
        self.assertEqual((evento.tipo, evento.entidad, evento.entidad_id, evento.usuario),
                         ('pago_eliminado', 'pago', pk, self.usuario))
        self.assertEqual(evento.resumen, f'Pago #{pk} eliminado del pedido #{self.pedido.pk}')

    def test_un_fallo_al_final_conserva_el_pago_y_el_estado(self):
        with self.falla_al_final():
            with self.assertRaises(RuntimeError):
                self.eliminar()

        self.assertEqual((Pago.objects.count(), self.estado(), RegistroEvento.objects.count()), (1, 'PAGADO', 0))

    def test_la_frontera_es_una_transaccion_sin_captura(self):
        fuente = inspect.getsource(self.servicio.eliminar_pago)
        self.assertEqual(fuente.count('transaction.atomic()'), 1)
        self.assertNotIn('except', fuente)
        self.assertNotIn('request', inspect.signature(self.servicio.eliminar_pago).parameters)
