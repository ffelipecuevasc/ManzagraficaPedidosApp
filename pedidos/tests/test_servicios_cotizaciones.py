"""Pruebas directas de los servicios de cotizaciones, sin cliente HTTP (07-02, bloque B).

`convertir_cotizacion` es la operación más compleja: bloquea la cotización, arma el formulario de la
conversión **con el `valor_total` leído después del bloqueo**, crea el pedido, copia los ítems, crea el
abono y su estado financiero, cierra la cotización y deja el evento, todo en una sola transacción
(03-03, AUD-02-005). Estas pruebas fijan lo que hacía la vista antes de moverla; las pruebas por HTTP
de `test_fronteras_transaccionales.py` y `test_cotizaciones.py` siguen siendo el oráculo de la vista.

`valor_venta` sigue siendo el `valor_total` de la cotización, sin IVA: AUD-02-014 está en la Épica 14
(RDA-029, puntos 8 y 9 abiertos; D4 de la 07-02). No se toca aquí.
"""
import inspect
from datetime import date
from unittest import mock

from django.http import Http404
from django.test import TestCase

from pedidos.models import ItemPedido, Pago, Pedido, RegistroEvento

from .factorias import crear_cliente, crear_cotizacion, crear_producto, crear_usuario

FECHA = '2026-10-30'


class ConvertirCotizacionDirectoTests(TestCase):
    def setUp(self):
        from pedidos.services import cotizaciones
        self.servicio = cotizaciones
        self.usuario = crear_usuario()
        self.cliente = crear_cliente()
        self.producto = crear_producto(valor_neto=10_000)
        self.cotizacion = crear_cotizacion(
            cliente=self.cliente, valor_total=50_000, estado='ENVIADA', items=[
                {'producto': self.producto, 'cantidad': '2.5', 'precio_unitario': 10_000},
                {'producto': crear_producto(valor_neto=5_000), 'cantidad': '1', 'precio_unitario': 25_000},
            ])

    def convertir(self, pk=None, abono='0', metodo='TRANSFERENCIA', **campos):
        datos = {'fecha_entrega': FECHA, 'valor_abonado': abono}
        datos.update(campos)
        with self.captureOnCommitCallbacks(execute=True):
            return self.servicio.convertir_cotizacion(pk or self.cotizacion.pk, self.usuario, datos, metodo)

    def nada_creado(self):
        self.cotizacion.refresh_from_db()
        self.assertEqual((Pedido.objects.count(), ItemPedido.objects.count(), Pago.objects.count(),
                          RegistroEvento.objects.count(), self.cotizacion.estado),
                         (0, 0, 0, 0, 'ENVIADA'))

    def test_sin_abono_crea_el_pedido_con_sus_items_y_cierra_la_cotizacion(self):
        resultado = self.convertir()

        self.assertEqual(resultado.estado, self.servicio.CONVERTIDA)
        pedido = Pedido.objects.get()
        self.assertEqual(resultado.pedido, pedido)
        self.assertEqual(
            (pedido.cliente, pedido.resumen_pedido, pedido.detalles_pedido, pedido.estado,
             pedido.estado_pago, pedido.fecha_entrega, pedido.creado_por),
            (self.cliente, self.cotizacion.resumen, self.cotizacion.detalles, 'PENDIENTE',
             'PENDIENTE', date(2026, 10, 30), self.usuario))
        self.assertEqual(sorted(pedido.items.values_list('producto_id', 'cantidad', 'precio_unitario')),
                         sorted(self.cotizacion.items.values_list('producto_id', 'cantidad', 'precio_unitario')))
        self.assertEqual(Pago.objects.count(), 0)
        self.cotizacion.refresh_from_db()
        self.assertEqual(self.cotizacion.estado, 'ACEPTADA')

    def test_el_valor_de_venta_es_el_valor_total_de_la_cotizacion_sin_iva(self):
        # AUD-02-014 (D4 de la 07-02): se conserva el comportamiento actual; la Épica 14 lo cambia.
        self.convertir()

        self.assertEqual(Pedido.objects.get().valor_venta, 50_000)

    def test_con_abono_parcial_crea_el_pago_y_deja_el_pedido_parcial(self):
        resultado = self.convertir(abono='5000', metodo='EFECTIVO')

        pago = Pago.objects.get()
        self.assertEqual((pago.pedido, pago.monto, pago.metodo, pago.registrado_por),
                         (resultado.pedido, 5_000, 'EFECTIVO', self.usuario))
        self.assertEqual(pago.nota, f'Abono inicial por conversión de la cotización folio {self.cotizacion.folio}')
        resultado.pedido.refresh_from_db()
        self.assertEqual(resultado.pedido.estado_pago, 'PARCIAL')

    def test_con_abono_igual_al_total_deja_el_pedido_pagado(self):
        resultado = self.convertir(abono='50000')

        resultado.pedido.refresh_from_db()
        self.assertEqual(resultado.pedido.estado_pago, 'PAGADO')

    def test_con_total_cero_cualquier_abono_se_acepta(self):
        self.cotizacion.valor_total = 0
        self.cotizacion.save()

        self.convertir(abono='1000')

        self.assertEqual(Pago.objects.get().monto, 1_000)

    def test_deja_un_evento_con_el_resumen_de_siempre(self):
        resultado = self.convertir()

        evento = RegistroEvento.objects.get()
        self.assertEqual((evento.tipo, evento.entidad, evento.entidad_id, evento.usuario),
                         ('cotizacion_convertida', 'cotizacion', self.cotizacion.pk, self.usuario))
        self.assertEqual(evento.resumen,
                         f'Cotización folio {self.cotizacion.folio} convertida en el pedido #{resultado.pedido.pk}')

    def test_una_cotizacion_ya_aceptada_no_crea_nada(self):
        self.cotizacion.estado = 'ACEPTADA'
        self.cotizacion.save()

        resultado = self.convertir(abono='5000')

        self.assertEqual(resultado.estado, self.servicio.YA_ACEPTADA)
        self.assertIsNone(resultado.pedido)
        self.assertEqual((Pedido.objects.count(), Pago.objects.count(), RegistroEvento.objects.count()), (0, 0, 0))

    def test_convertir_dos_veces_deja_un_pedido_y_un_solo_pago(self):
        primera = self.convertir(abono='5000')
        segunda = self.convertir(abono='5000')

        self.assertEqual((primera.estado, segunda.estado),
                         (self.servicio.CONVERTIDA, self.servicio.YA_ACEPTADA))
        self.assertEqual((Pedido.objects.count(), Pago.objects.count()), (1, 1))

    def test_datos_invalidos_devuelven_el_formulario_y_no_escriben(self):
        casos = [
            ('fecha vacía', {'fecha_entrega': ''}, 'fecha_entrega'),
            ('fecha ilegible', {'fecha_entrega': 'no-es-fecha'}, 'fecha_entrega'),
            ('abono no numérico', {'abono': 'veinte'}, 'valor_abonado'),
            ('abono negativo', {'abono': '-5000'}, 'valor_abonado'),
            ('abono mayor que el total', {'abono': '50001'}, 'valor_abonado'),
        ]
        for descripcion, campos, campo in casos:
            with self.subTest(descripcion):
                resultado = self.convertir(**campos)

                self.assertEqual(resultado.estado, self.servicio.FORMULARIO_INVALIDO)
                self.assertIn(campo, resultado.form.errors)
                self.assertIsNone(resultado.pedido)
                self.nada_creado()

    def test_el_resultado_trae_la_cotizacion_para_pintar_la_pagina(self):
        resultado = self.convertir(abono='99999')

        self.assertEqual(resultado.cotizacion.pk, self.cotizacion.pk)

    def test_una_cotizacion_inexistente_responde_404(self):
        with self.assertRaises(Http404):
            self.convertir(pk=999_999)

    def test_un_fallo_al_final_no_deja_nada_a_medias(self):
        with mock.patch.object(self.servicio, 'registrar_evento', side_effect=RuntimeError('falla de prueba')):
            with self.assertRaises(RuntimeError):
                self.convertir(abono='5000')

        self.nada_creado()

    def test_un_fallo_al_copiar_los_items_no_deja_nada_a_medias(self):
        with mock.patch.object(ItemPedido.objects, 'create', side_effect=RuntimeError('falla de prueba')):
            with self.assertRaises(RuntimeError):
                self.convertir(abono='5000')

        self.nada_creado()

    def test_la_frontera_es_una_transaccion_con_bloqueo_y_sin_captura_amplia(self):
        fuente = inspect.getsource(self.servicio.convertir_cotizacion)
        self.assertEqual(fuente.count('transaction.atomic()'), 1)
        self.assertEqual(fuente.count('select_for_update()'), 1)
        self.assertNotIn('except', fuente)

    def test_no_recibe_la_peticion(self):
        parametros = inspect.signature(self.servicio.convertir_cotizacion).parameters
        self.assertNotIn('request', parametros)
