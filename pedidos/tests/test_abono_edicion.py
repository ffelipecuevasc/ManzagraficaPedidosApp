"""Abono al editar un pedido (14-06, AUD-05-037, Crítica).

Hasta la 14-06, la edición mostraba «Monto a Abonar» y `editar_pedido` descartaba en silencio lo
escrito: no creaba pagos. Decisiones del desarrollador (2026-12-01): D1 A (rechazar con aviso y no
guardar nada), D2 A (formulario de edición sin `abono_inicial` y revisión explícita de
`request.POST`), D3 A (pagado, saldo y pagos en solo lectura, con botón «Ingresar Pago»).

R22 y R23 se escribieron antes del arreglo y fallaban con el código anterior; sin marcas
`expectedFailure` porque se corrigen en la misma iteración. Ids desde 1.000 (lección de la 14-01).

TestCase no confirma la transacción: los eventos (`on_commit`) se ejecutan con
`captureOnCommitCallbacks(execute=True)`.
"""
import html

from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext

from pedidos.models import Pago, Pedido, RegistroEvento

from . import ayudas
from .factorias import crear_cliente, crear_item_pedido, crear_pago, crear_pedido, crear_producto, crear_usuario

# Texto aprobado por el desarrollador el 2026-12-01 (D1 A). Literal a propósito.
TEXTO_ABONO_AL_EDITAR = 'Los pagos no se registran al editar. Usa "Ingresar Pago" en el detalle del pedido'


class EdicionBase(TestCase):
    def setUp(self):
        self.usuario = crear_usuario()
        self.client.force_login(self.usuario)
        self.cliente = crear_cliente()
        self.producto = crear_producto(valor_neto=10_000)
        self.pedido = crear_pedido(id=1061, cliente=self.cliente, resumen_pedido='Original', valor_venta=40_000,
                                   items=[{'producto': self.producto, 'cantidad': '2', 'precio_unitario': 20_000}])
        self.pago = crear_pago(self.pedido, monto=20_000)
        self.ruta = f'/pedido/editar/{self.pedido.pk}/'
        self.items = ayudas.items_json((self.producto, '3', 13_000))

    def datos(self, **campos):
        datos = {'cliente': self.cliente.pk, 'resumen_pedido': 'Resumen cambiado', 'valor_venta': 40_000,
                 'items_json': self.items}
        datos.update(campos)
        return {clave: valor for clave, valor in datos.items() if valor is not None}

    def enviar(self, **campos):
        with self.captureOnCommitCallbacks(execute=True):
            return self.client.post(self.ruta, self.datos(**campos))

    def pagos(self):
        return list(Pago.objects.order_by('pk').values_list('pk', 'monto', 'pedido_id'))


# ---------------------------------------------------------------------------
# T1 · R22 · El abono al editar no se pierde en silencio (D1 A)
# ---------------------------------------------------------------------------
class AbonoAlEditarTests(EdicionBase):
    def test_r22_abono_al_editar_se_rechaza_con_aviso_y_no_guarda_nada(self):
        antes = self.pagos()

        respuesta = self.enviar(abono_inicial='20000', metodo_pago='TRANSFERENCIA')

        self.assertEqual(respuesta.status_code, 200)  # no redirige: el formulario vuelve
        self.assertContains(respuesta, 'role="alert"')
        self.assertContains(respuesta, html.escape(TEXTO_ABONO_AL_EDITAR))
        self.assertEqual(self.pagos(), antes)
        self.pedido.refresh_from_db()
        self.assertEqual((self.pedido.resumen_pedido, self.pedido.valor_venta), ('Original', 40_000))
        item = self.pedido.items.get()
        self.assertEqual(item.precio_unitario, 20_000)
        self.assertFalse(RegistroEvento.objects.filter(tipo='pedido_modificado').exists())
        # Lo escrito vuelve al formulario (contrato de la 03-04, decisión 4-A).
        self.assertEqual(respuesta.context['items_json'], self.items)
        self.assertContains(respuesta, 'Resumen cambiado')

    def test_r22_abono_mayor_que_el_valor_tambien_se_rechaza_con_el_mismo_aviso(self):
        respuesta = self.enviar(abono_inicial='90000')

        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, html.escape(TEXTO_ABONO_AL_EDITAR))
        self.assertEqual(Pago.objects.count(), 1)


# ---------------------------------------------------------------------------
# T1b · Valores inofensivos (página abierta antes del despliegue) se guardan con normalidad
# ---------------------------------------------------------------------------
class ValoresInofensivosTests(EdicionBase):
    def test_vacio_cero_o_ausente_guardan_normalmente(self):
        for valor in ('', '0', None):
            with self.subTest(abono_inicial=valor):
                respuesta = self.enviar(abono_inicial=valor, resumen_pedido=f'Guardado {valor!r}')

                self.assertRedirects(respuesta, ayudas.ruta_del_detalle(self.pedido.pk), fetch_redirect_response=False)
                self.pedido.refresh_from_db()
                self.assertEqual(self.pedido.resumen_pedido, f'Guardado {valor!r}')
                self.assertEqual(Pago.objects.count(), 1)

    def test_valor_no_numerico_no_produce_un_500_ni_crea_pagos(self):
        respuesta = self.enviar(abono_inicial='abc')

        self.assertIn(respuesta.status_code, (200, 302))
        self.assertEqual(Pago.objects.count(), 1)


# ---------------------------------------------------------------------------
# T2 · R23 · La edición no ofrece el campo de abono editable (D2 A)
# ---------------------------------------------------------------------------
class EdicionSinCampoDeAbonoTests(EdicionBase):
    def test_r23_la_edicion_no_ofrece_abono_ni_metodo_de_pago(self):
        respuesta = self.client.get(self.ruta)

        self.assertEqual(respuesta.status_code, 200)
        nombres = [campo.get('name') for campo in ayudas.campos_input(respuesta.content.decode())]
        self.assertNotIn('abono_inicial', nombres)
        self.assertNotContains(respuesta, 'name="metodo_pago"')
        self.assertNotContains(respuesta, 'Monto a Abonar')
        self.assertNotIn('abono_inicial', respuesta.context['form'].fields)


# ---------------------------------------------------------------------------
# T3 · La creación conserva el pago inicial
# ---------------------------------------------------------------------------
class CreacionConservaElAbonoTests(TestCase):
    def setUp(self):
        self.client.force_login(crear_usuario())
        self.cliente = crear_cliente()
        self.producto = crear_producto()

    def crear(self, **campos):
        datos = {'cliente': self.cliente.pk, 'resumen_pedido': 'Nuevo', 'valor_venta': 30_000,
                 'items_json': ayudas.items_json((self.producto, '1', 30_000))}
        datos.update(campos)
        datos = ayudas.con_token(self.client, '/pedidos/nuevo/', datos)
        with self.captureOnCommitCallbacks(execute=True):
            return self.client.post('/pedidos/nuevo/', datos)

    def test_la_creacion_sigue_ofreciendo_el_abono(self):
        respuesta = self.client.get('/pedidos/nuevo/')

        self.assertContains(respuesta, 'name="abono_inicial"')
        self.assertContains(respuesta, 'name="metodo_pago"')
        self.assertContains(respuesta, 'Monto a Abonar')

    def test_abono_al_crear_crea_el_pago(self):
        self.crear(abono_inicial='10000', metodo_pago='TRANSFERENCIA')

        pago = Pago.objects.get()
        self.assertEqual((pago.monto, pago.metodo), (10_000, 'TRANSFERENCIA'))

    def test_sin_abono_no_hay_pago_y_el_abono_mayor_que_el_valor_da_error(self):
        self.crear(abono_inicial='')
        with self.assertLogs('pedidos.views', 'INFO'):
            respuesta = self.crear(abono_inicial='90000')

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(Pedido.objects.count(), 1)
        self.assertFalse(Pago.objects.exists())


# ---------------------------------------------------------------------------
# T4 · La edición muestra los pagos en solo lectura (D3 A)
# ---------------------------------------------------------------------------
class PagosEnSoloLecturaTests(EdicionBase):
    def test_muestra_pagado_saldo_pagos_y_boton_ingresar_pago(self):
        crear_pago(self.pedido, monto=5_000, metodo='EFECTIVO')

        respuesta = self.client.get(self.ruta)

        self.assertContains(respuesta, 'id="pagos-del-pedido"')
        # `intcomma` con `es-cl` separa los miles con un espacio duro, igual que el detalle del pedido (14-01).
        self.assertContains(respuesta, '$25\xa0000')  # pagado
        self.assertContains(respuesta, '$15\xa0000')  # saldo
        self.assertContains(respuesta, 'data-pago=', count=2)
        self.assertContains(respuesta, 'href="/pagos/ingresar/1061/"')
        self.assertContains(respuesta, 'Ingresar Pago')

    def test_consultas_constantes_con_el_numero_de_pagos(self):
        def consultas():
            with CaptureQueriesContext(connection) as contexto:
                self.assertEqual(self.client.get(self.ruta).status_code, 200)
            return len(contexto)

        crear_pago(self.pedido, monto=1_000)  # 2 pagos
        con_dos = consultas()
        for _ in range(8):  # 10 pagos
            crear_pago(self.pedido, monto=1_000)
        con_diez = consultas()

        self.assertEqual(con_dos, con_diez)
