"""Pruebas directas de los servicios de pedidos, sin cliente HTTP (07-02, paso 11).

Cada servicio que escribe varias filas lo hace en un solo `transaction.atomic()` y deja el evento dentro
del bloque (03-03, RDA-019): si algo falla, no queda nada, ni evento. La captura de `ERRORES_DE_ITEM`
está **fuera**, en la vista; el servicio deja salir la excepción. `cambiar_estado_pedido` **no** abre
transacción, como la vista de antes (E2 de la iteración). Las pruebas por HTTP (`test_pedidos`,
`test_fronteras_transaccionales`, `test_envio_unico`, `test_eliminar_pedido`, `test_duplicar_items`)
siguen siendo el oráculo de las vistas.
"""
import inspect
import json
from datetime import date
from decimal import Decimal
from unittest import mock

from django.http import Http404
from django.test import TestCase

from pedidos.forms import PedidoEdicionForm, PedidoForm
from pedidos.models import ItemPedido, Pago, Pedido, RegistroEvento

from .factorias import crear_cliente, crear_pago, crear_pedido, crear_producto, crear_usuario


def linea(producto, cantidad='1', precio=1_000, **cambios):
    datos = {'producto_id': str(producto.pk), 'cantidad': cantidad, 'precio_unitario': precio}
    datos.update(cambios)
    return datos


class PedidosDirectosBase(TestCase):
    def setUp(self):
        from pedidos.services import pedidos
        self.servicio = pedidos
        self.usuario = crear_usuario()
        self.cliente = crear_cliente()
        self.producto = crear_producto(valor_neto=10_000)

    def con_eventos(self):
        return self.captureOnCommitCallbacks(execute=True)

    def falla_al_final(self):
        return mock.patch.object(self.servicio, 'registrar_evento', side_effect=RuntimeError('falla de prueba'))

    def evento_unico(self):
        eventos = list(RegistroEvento.objects.all())
        self.assertEqual(len(eventos), 1, [e.resumen for e in eventos])
        return eventos[0]

    def assertFrontera(self, funcion, atomics=1):
        fuente = inspect.getsource(funcion)
        self.assertEqual(fuente.count('transaction.atomic()'), atomics)
        self.assertNotIn('except', fuente)
        self.assertNotIn('request', inspect.signature(funcion).parameters)


class CrearPedidoDirectoTests(PedidosDirectosBase):
    def crear(self, items=None, abono='', metodo='EFECTIVO', **campos):
        datos = {'cliente': self.cliente.pk, 'resumen_pedido': 'Nuevo', 'valor_venta': 10_000,
                 'abono_inicial': abono}
        datos.update(campos)
        form = PedidoForm(datos)
        self.assertTrue(form.is_valid(), form.errors)
        items_json = json.dumps(items) if items is not None else None
        with self.con_eventos():
            return self.servicio.crear_pedido(form, self.usuario, items_json, metodo)

    def test_guarda_el_pedido_con_su_autor_y_lo_devuelve(self):
        pedido = self.crear()

        self.assertEqual(Pedido.objects.get(), pedido)
        self.assertEqual((pedido.cliente, pedido.resumen_pedido, pedido.valor_venta, pedido.creado_por,
                          pedido.estado, pedido.estado_pago),
                         (self.cliente, 'Nuevo', 10_000, self.usuario, 'PENDIENTE', 'PENDIENTE'))
        self.assertEqual((Pago.objects.count(), ItemPedido.objects.count()), (0, 0))

    def test_crea_los_items_que_llegan(self):
        pedido = self.crear(items=[linea(self.producto, '2.5', 4_000), linea(self.producto, '1', 2_000)])

        self.assertEqual(sorted(pedido.items.values_list('cantidad', 'precio_unitario')),
                         [(Decimal('1.00'), 2_000), (Decimal('2.50'), 4_000)])

    def test_sin_items_no_crea_items(self):
        for items in (None, ''):
            with self.subTest(items=items):
                form = PedidoForm({'cliente': self.cliente.pk, 'resumen_pedido': 'X', 'valor_venta': 1})
                self.assertTrue(form.is_valid())
                pedido = self.servicio.crear_pedido(form, self.usuario, items, 'EFECTIVO')
                self.assertEqual(pedido.items.count(), 0)

    def test_con_abono_crea_el_pago_y_el_estado_sigue_al_pago(self):
        pedido = self.crear(abono='4000', metodo='TRANSFERENCIA')

        pago = Pago.objects.get()
        self.assertEqual((pago.pedido, pago.monto, pago.metodo, pago.registrado_por, pago.nota),
                         (pedido, 4_000, 'TRANSFERENCIA', self.usuario, 'Abono inicial al crear pedido'))
        pedido.refresh_from_db()
        self.assertEqual(pedido.estado_pago, 'PARCIAL')

    def test_con_abono_igual_al_total_deja_el_pedido_pagado(self):
        pedido = self.crear(abono='10000')

        pedido.refresh_from_db()
        self.assertEqual(pedido.estado_pago, 'PAGADO')

    def test_deja_un_evento_con_el_resumen_de_siempre(self):
        pedido = self.crear()
        evento = self.evento_unico()
        self.assertEqual((evento.tipo, evento.entidad, evento.entidad_id, evento.usuario),
                         ('pedido_creado', 'pedido', pedido.pk, self.usuario))
        self.assertEqual(evento.resumen, f'Pedido #{pedido.pk} creado')

    def test_el_evento_con_abono_lo_dice(self):
        pedido = self.crear(abono='4000')
        self.assertEqual(self.evento_unico().resumen, f'Pedido #{pedido.pk} creado con abono inicial')

    def test_un_item_que_falla_no_deja_pedido_ni_items_ni_pago_ni_evento(self):
        items = [linea(self.producto), linea(self.producto, cantidad='abc')]

        with self.assertRaises(ValueError):
            self.crear(items=items, abono='4000')

        self.assertEqual((Pedido.objects.count(), ItemPedido.objects.count(), Pago.objects.count(),
                          RegistroEvento.objects.count()), (0, 0, 0, 0))

    def test_un_fallo_al_final_no_deja_nada_a_medias(self):
        with self.falla_al_final():
            with self.assertRaises(RuntimeError):
                self.crear(items=[linea(self.producto)], abono='4000')

        self.assertEqual((Pedido.objects.count(), ItemPedido.objects.count(), Pago.objects.count(),
                          RegistroEvento.objects.count()), (0, 0, 0, 0))

    def test_la_frontera_es_una_transaccion_sin_captura(self):
        self.assertFrontera(self.servicio.crear_pedido)


class EditarPedidoDirectoTests(PedidosDirectosBase):
    def setUp(self):
        super().setUp()
        self.viejo = crear_producto(valor_neto=4_000)
        self.pedido = crear_pedido(cliente=self.cliente, valor_venta=10_000, items=[
            {'producto': self.viejo, 'cantidad': '2', 'precio_unitario': 5_000}])

    def editar(self, items=None, valor=15_000, resumen='Editado'):
        form = PedidoEdicionForm({'cliente': self.cliente.pk, 'resumen_pedido': resumen, 'valor_venta': valor},
                                 instance=self.pedido)
        self.assertTrue(form.is_valid(), form.errors)
        items_json = json.dumps(items) if items is not None else None
        with self.con_eventos():
            return self.servicio.editar_pedido(form, self.usuario, items_json)

    def items_actuales(self):
        return list(self.pedido.items.values_list('producto_id', 'cantidad', 'precio_unitario'))

    def test_guarda_los_cambios_y_devuelve_el_pedido(self):
        pedido = self.editar(resumen='Cambiado')

        self.pedido.refresh_from_db()
        self.assertEqual((pedido.pk, self.pedido.resumen_pedido, self.pedido.valor_venta), (self.pedido.pk, 'Cambiado', 15_000))

    def test_sin_items_conserva_los_que_tenia(self):
        self.editar(items=None)
        self.assertEqual(self.items_actuales(), [(self.viejo.pk, Decimal('2.00'), 5_000)])

    def test_con_items_reemplaza_a_todos(self):
        self.editar(items=[linea(self.producto, '3', 4_000)])
        self.assertEqual(self.items_actuales(), [(self.producto.pk, Decimal('3.00'), 4_000)])

    def test_recalcula_el_estado_financiero(self):
        crear_pago(self.pedido, monto=10_000)
        self.pedido.estado_pago = 'PAGADO'
        self.pedido.save()

        self.editar(valor=20_000)

        self.pedido.refresh_from_db()
        self.assertEqual(self.pedido.estado_pago, 'PARCIAL')

    def test_deja_un_evento_con_el_resumen_de_siempre(self):
        self.editar()
        evento = self.evento_unico()
        self.assertEqual((evento.tipo, evento.entidad, evento.entidad_id, evento.usuario),
                         ('pedido_modificado', 'pedido', self.pedido.pk, self.usuario))
        self.assertEqual(evento.resumen, f'Pedido #{self.pedido.pk} modificado')

    def test_un_item_que_falla_deja_los_items_y_el_valor_anteriores(self):
        with self.assertRaises(ValueError):
            self.editar(items=[linea(self.producto), linea(self.producto, precio='abc')], resumen='Perdido')

        self.pedido.refresh_from_db()
        self.assertEqual((self.pedido.resumen_pedido == 'Perdido', self.pedido.valor_venta), (False, 10_000))
        self.assertEqual(self.items_actuales(), [(self.viejo.pk, Decimal('2.00'), 5_000)])
        self.assertEqual(RegistroEvento.objects.count(), 0)

    def test_un_fallo_al_final_revierte_los_items_nuevos(self):
        with self.falla_al_final():
            with self.assertRaises(RuntimeError):
                self.editar(items=[linea(self.producto, '3', 4_000)])

        self.pedido.refresh_from_db()
        self.assertEqual(self.pedido.valor_venta, 10_000)
        self.assertEqual(self.items_actuales(), [(self.viejo.pk, Decimal('2.00'), 5_000)])
        self.assertEqual(RegistroEvento.objects.count(), 0)

    def test_la_frontera_es_una_transaccion_sin_captura(self):
        self.assertFrontera(self.servicio.editar_pedido)


class EliminarPedidoDirectoTests(PedidosDirectosBase):
    def setUp(self):
        super().setUp()
        self.pedido = crear_pedido(cliente=self.cliente, valor_venta=20_000, items=[
            {'producto': self.producto, 'cantidad': '1', 'precio_unitario': 20_000}])

    def eliminar(self, pk=None, vistos=None, confirmacion=''):
        with self.con_eventos():
            return self.servicio.eliminar_pedido(pk or self.pedido.pk, self.usuario, vistos, confirmacion)

    def assertNadaBorrado(self, pagos=0):
        self.assertTrue(Pedido.objects.filter(pk=self.pedido.pk).exists())
        self.assertEqual((Pago.objects.count(), ItemPedido.objects.count(), RegistroEvento.objects.count()),
                         (pagos, 1, 0))

    def test_sin_pagos_se_elimina_sin_confirmacion(self):
        resultado = self.eliminar()

        self.assertEqual(resultado.estado, self.servicio.ELIMINADO)
        self.assertEqual((Pedido.objects.count(), ItemPedido.objects.count()), (0, 0))
        evento = self.evento_unico()
        self.assertEqual((evento.tipo, evento.entidad, evento.entidad_id, evento.usuario),
                         ('pedido_eliminado', 'pedido', self.pedido.pk, self.usuario))
        self.assertEqual(evento.resumen, f'Pedido #{self.pedido.pk} eliminado, sin pagos')

    def test_con_pagos_y_confirmacion_borra_todo_y_registra_la_cantidad(self):
        crear_pago(self.pedido, monto=5_000)
        crear_pago(self.pedido, monto=7_000)

        resultado = self.eliminar(vistos='2', confirmacion='ELIMINAR')

        self.assertEqual(resultado.estado, self.servicio.ELIMINADO)
        self.assertEqual((Pedido.objects.count(), Pago.objects.count(), ItemPedido.objects.count()), (0, 0, 0))
        resumen = self.evento_unico().resumen
        self.assertEqual(resumen, f'Pedido #{self.pedido.pk} eliminado, con 2 pagos')
        self.assertNotIn('12', resumen.replace(str(self.pedido.pk), ''))  # nunca el monto

    def test_un_pago_va_en_singular(self):
        crear_pago(self.pedido, monto=5_000)

        self.eliminar(vistos='1', confirmacion='ELIMINAR')

        self.assertEqual(self.evento_unico().resumen, f'Pedido #{self.pedido.pk} eliminado, con 1 pago')

    def test_los_espacios_alrededor_de_eliminar_se_aceptan(self):
        crear_pago(self.pedido, monto=5_000)

        resultado = self.eliminar(vistos='1', confirmacion='  ELIMINAR ')

        self.assertEqual(resultado.estado, self.servicio.ELIMINADO)

    def test_con_pagos_sin_confirmacion_no_borra_y_devuelve_el_pedido_con_sus_cifras(self):
        crear_pago(self.pedido, monto=5_000)
        crear_pago(self.pedido, monto=7_000)

        for confirmacion in ('', 'eliminar', 'ELIMINAR!'):
            with self.subTest(confirmacion=confirmacion):
                resultado = self.eliminar(vistos='2', confirmacion=confirmacion)

                self.assertEqual(resultado.estado, self.servicio.CONFIRMACION)
                self.assertEqual((resultado.pedido.cantidad_pagos, resultado.pedido.total_pagos), (2, 12_000))
                self.assertNadaBorrado(pagos=2)

    def test_si_cambio_la_cantidad_de_pagos_no_borra(self):
        crear_pago(self.pedido, monto=5_000)
        crear_pago(self.pedido, monto=7_000)

        resultado = self.eliminar(vistos='1', confirmacion='ELIMINAR')

        self.assertEqual(resultado.estado, self.servicio.CAMBIO)
        self.assertEqual(resultado.pedido.cantidad_pagos, 2)
        self.assertNadaBorrado(pagos=2)

    def test_pagos_aparecidos_en_un_pedido_que_se_vio_sin_pagos_no_se_borran(self):
        crear_pago(self.pedido, monto=5_000)

        resultado = self.eliminar(vistos='0')

        self.assertEqual(resultado.estado, self.servicio.CAMBIO)
        self.assertNadaBorrado(pagos=1)

    def test_con_pagos_sin_cantidad_vista_no_se_borra(self):
        crear_pago(self.pedido, monto=5_000)

        resultado = self.eliminar(vistos=None, confirmacion='ELIMINAR')

        self.assertEqual(resultado.estado, self.servicio.CAMBIO)
        self.assertNadaBorrado(pagos=1)

    def test_un_pedido_inexistente_responde_404(self):
        with self.assertRaises(Http404):
            self.eliminar(pk=999_999)

    def test_si_delete_falla_no_cambia_nada_ni_hay_evento(self):
        crear_pago(self.pedido, monto=5_000)

        with mock.patch.object(Pedido, 'delete', side_effect=RuntimeError('falla forzada')):
            with self.assertRaises(RuntimeError):
                self.eliminar(vistos='1', confirmacion='ELIMINAR')

        self.assertNadaBorrado(pagos=1)

    def test_un_fallo_al_final_conserva_todo(self):
        with self.falla_al_final():
            with self.assertRaises(RuntimeError):
                self.eliminar()

        self.assertNadaBorrado()

    def test_la_frontera_es_una_transaccion_sin_captura(self):
        fuente = inspect.getsource(self.servicio.eliminar_pedido)
        self.assertEqual(fuente.count('transaction.atomic()'), 1)
        self.assertNotIn('except', fuente)
        self.assertNotIn('request', inspect.signature(self.servicio.eliminar_pedido).parameters)


class DuplicarPedidoDirectoTests(PedidosDirectosBase):
    def setUp(self):
        super().setUp()
        self.otro = crear_producto(valor_neto=3_000)
        self.original = crear_pedido(cliente=self.cliente, valor_venta=17_500, estado='TERMINADO', items=[
            {'producto': self.producto, 'cantidad': '2', 'precio_unitario': 5_000},
            {'producto': self.otro, 'cantidad': '1.5', 'precio_unitario': 3_000},
        ])
        crear_pago(self.original, monto=17_500)

    def duplicar(self):
        with self.con_eventos():
            return self.servicio.duplicar_pedido(self.original, date(2026, 12, 30), self.usuario)

    def test_crea_un_pedido_nuevo_pendiente_con_los_items_y_sin_pagos(self):
        nuevo = self.duplicar()

        self.assertNotEqual(nuevo.pk, self.original.pk)
        self.assertEqual((nuevo.cliente, nuevo.resumen_pedido, nuevo.valor_venta, nuevo.estado,
                          nuevo.fecha_entrega, nuevo.creado_por),
                         (self.cliente, self.original.resumen_pedido, 17_500, 'PENDIENTE',
                          date(2026, 12, 30), self.usuario))
        self.assertEqual(sorted(nuevo.items.values_list('producto_id', 'cantidad', 'precio_unitario')),
                         sorted(self.original.items.values_list('producto_id', 'cantidad', 'precio_unitario')))
        self.assertEqual(nuevo.pagos.count(), 0)
        self.assertEqual(self.original.pagos.count(), 1)

    def test_deja_un_evento_con_el_resumen_de_siempre(self):
        nuevo = self.duplicar()

        evento = self.evento_unico()
        self.assertEqual((evento.tipo, evento.entidad, evento.entidad_id, evento.usuario),
                         ('pedido_duplicado', 'pedido', nuevo.pk, self.usuario))
        self.assertEqual(evento.resumen, f'Pedido #{nuevo.pk} duplicado desde el pedido #{self.original.pk}')

    def test_si_falla_la_copia_de_items_no_queda_pedido_ni_evento(self):
        antes = Pedido.objects.count()

        with mock.patch.object(ItemPedido.objects, 'bulk_create', side_effect=RuntimeError('falla')):
            with self.assertRaises(RuntimeError):
                self.duplicar()

        self.assertEqual((Pedido.objects.count(), RegistroEvento.objects.count()), (antes, 0))

    def test_un_fallo_al_final_no_deja_nada(self):
        antes = (Pedido.objects.count(), ItemPedido.objects.count())

        with self.falla_al_final():
            with self.assertRaises(RuntimeError):
                self.duplicar()

        self.assertEqual((Pedido.objects.count(), ItemPedido.objects.count(), RegistroEvento.objects.count()),
                         (*antes, 0))

    def test_la_frontera_es_una_transaccion_sin_captura(self):
        self.assertFrontera(self.servicio.duplicar_pedido)


class CambiarEstadoDirectoTests(PedidosDirectosBase):
    def setUp(self):
        super().setUp()
        self.pedido = crear_pedido(cliente=self.cliente, valor_venta=1_000)

    def cambiar(self, estado):
        with self.con_eventos():
            return self.servicio.cambiar_estado_pedido(self.pedido, estado, self.usuario)

    def test_cambia_el_estado_y_deja_el_evento(self):
        self.assertTrue(self.cambiar('EN_PROCESO'))

        self.pedido.refresh_from_db()
        self.assertEqual(self.pedido.estado, 'EN_PROCESO')
        evento = self.evento_unico()
        self.assertEqual((evento.tipo, evento.entidad, evento.entidad_id, evento.usuario),
                         ('pedido_estado_cambiado', 'pedido', self.pedido.pk, self.usuario))
        self.assertEqual(evento.resumen, f'Pedido #{self.pedido.pk}: PENDIENTE -> EN_PROCESO')

    def test_el_mismo_estado_no_deja_evento(self):
        self.assertFalse(self.cambiar('PENDIENTE'))

        self.assertEqual(RegistroEvento.objects.count(), 0)

    def test_un_estado_inexistente_no_cambia_nada(self):
        self.assertFalse(self.cambiar('NO_EXISTE'))

        self.pedido.refresh_from_db()
        self.assertEqual((self.pedido.estado, RegistroEvento.objects.count()), ('PENDIENTE', 0))

    def test_cualquier_transicion_se_acepta_incluso_retroceder(self):
        self.cambiar('TERMINADO')
        self.cambiar('PENDIENTE')

        self.pedido.refresh_from_db()
        self.assertEqual(self.pedido.estado, 'PENDIENTE')

    def test_no_toca_el_estado_financiero(self):
        self.pedido.estado_pago = 'PARCIAL'
        self.pedido.save()

        self.cambiar('TERMINADO')

        self.pedido.refresh_from_db()
        self.assertEqual(self.pedido.estado_pago, 'PARCIAL')

    def test_no_abre_transaccion_como_la_vista_de_antes(self):
        fuente = inspect.getsource(self.servicio.cambiar_estado_pedido)
        self.assertNotIn('transaction', fuente)
        self.assertNotIn('request', inspect.signature(self.servicio.cambiar_estado_pedido).parameters)
