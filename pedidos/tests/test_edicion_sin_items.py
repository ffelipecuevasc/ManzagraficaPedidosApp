"""Editar un registro sin ítems no puede dejar su total en $0 (14-09, AUD-05-040, Crítica).

Hasta la 14-09, «Editar» sobre un pedido o una cotización sin ítems sumaba una lista vacía, escribía 0 en
el total y, al guardar, lo dejaba así. Decisiones del desarrollador (2026-12-31): editar exige al menos un
ítem, en pantalla y en el servidor; sin `items_json` se conservan los que haya; una lista vacía se rechaza
y no se guarda nada; al cargar sin ítems la pantalla no pisa el total. Al crear no se exige.

R28 a R31 se escribieron antes del arreglo y fallaban con el código anterior. R31 lee el HTML y el texto de
`index.js`: lo que hace el navegador se verifica a mano (bitácora de la 14-09).

TestCase no confirma la transacción: los eventos (`on_commit`) se ejecutan con
`captureOnCommitCallbacks(execute=True)`.
"""
import re

from django.conf import settings
from django.test import TestCase
from django.utils import timezone

from pedidos.models import Cotizacion, Pedido, RegistroEvento

from . import ayudas
from .factorias import crear_cliente, crear_cotizacion, crear_pedido, crear_producto, crear_usuario

# Literal a propósito: si el texto de la aplicación cambia, la prueba lo nota.
TEXTO_SIN_ITEMS = ('No se guardó: falta al menos un producto. Agrega al menos uno a la lista y vuelve a guardar. '
                   'El total se calculará con los productos de la lista; lo que estaba guardado no cambió.')
# Lo que cuenta como lista vacía: ninguna de las tres crea un ítem.
LISTAS_VACIAS = ('[]', '{}', '""')
TOTAL = 50_000


class EdicionSinItemsBase(TestCase):
    def setUp(self):
        self.client.force_login(crear_usuario())
        self.cliente = crear_cliente()
        self.producto = crear_producto(valor_neto=10_000)

    def linea(self):
        return {'producto': self.producto, 'cantidad': '2', 'precio_unitario': 25_000}

    def pedido(self, con_items=False):
        return crear_pedido(cliente=self.cliente, resumen_pedido='Original', valor_venta=TOTAL,
                            items=[self.linea()] if con_items else [])

    def cotizacion(self, con_items=False):
        return crear_cotizacion(cliente=self.cliente, resumen='Original', valor_total=TOTAL,
                                items=[self.linea()] if con_items else [])

    def enviar(self, ruta, datos, items_json):
        if items_json is not None:
            datos = {**datos, 'items_json': items_json}
        with self.captureOnCommitCallbacks(execute=True):
            return self.client.post(ruta, datos)

    def editar_pedido(self, pedido, items_json, valor=TOTAL):
        return self.enviar(f'/pedido/editar/{pedido.pk}/', {
            'cliente': self.cliente.pk, 'resumen_pedido': 'Cambiado', 'valor_venta': valor}, items_json)

    def editar_cotizacion(self, cotizacion, items_json, valor=TOTAL):
        return self.enviar(f'/cotizaciones/editar/{cotizacion.pk}/', {
            'cliente': self.cliente.pk, 'resumen': 'Cambiada', 'detalles': 'd', 'valor_total': valor,
            'validez': 15, 'fecha_emision': timezone.localdate().isoformat()}, items_json)

    def foto_del_pedido(self, pedido):
        guardado = Pedido.objects.get(pk=pedido.pk)
        return (guardado.valor_venta, guardado.resumen_pedido, guardado.estado_pago,
                list(guardado.items.order_by('pk').values_list('pk', 'cantidad', 'precio_unitario')),
                RegistroEvento.objects.count())

    def foto_de_la_cotizacion(self, cotizacion):
        guardada = Cotizacion.objects.get(pk=cotizacion.pk)
        return (guardada.valor_total, guardada.resumen,
                list(guardada.items.order_by('pk').values_list('pk', 'cantidad', 'precio_unitario')))


class ListaVaciaTests(EdicionSinItemsBase):
    def test_r28_editar_un_pedido_con_la_lista_vacia_no_guarda_nada(self):
        for con_items in (False, True):
            for vacia in LISTAS_VACIAS:
                with self.subTest(con_items=con_items, items_json=vacia):
                    pedido = self.pedido(con_items)
                    antes = self.foto_del_pedido(pedido)

                    with self.assertLogs('pedidos.views', 'INFO'):
                        respuesta = self.editar_pedido(pedido, vacia, valor=0)

                        ayudas.assertAviso(self, respuesta, TEXTO_SIN_ITEMS)
                    self.assertEqual(self.foto_del_pedido(pedido), antes)
                    # El campo del total y la caja de los pagos muestran lo guardado, no lo enviado.
                    self.assertEqual(ayudas.valor_pintado(respuesta.content.decode(), 'valor_venta'), str(TOTAL))
                    self.assertEqual(respuesta.context['pedido_finanzas'].valor_venta, TOTAL)

    def test_r29_editar_una_cotizacion_con_la_lista_vacia_no_guarda_nada(self):
        for con_items in (False, True):
            for vacia in LISTAS_VACIAS:
                with self.subTest(con_items=con_items, items_json=vacia):
                    cotizacion = self.cotizacion(con_items)
                    antes = self.foto_de_la_cotizacion(cotizacion)

                    with self.assertLogs('pedidos.views', 'INFO'):
                        respuesta = self.editar_cotizacion(cotizacion, vacia, valor=0)

                        ayudas.assertAviso(self, respuesta, TEXTO_SIN_ITEMS)
                    self.assertEqual(self.foto_de_la_cotizacion(cotizacion), antes)
                    self.assertEqual(ayudas.valor_pintado(respuesta.content.decode(), 'valor_total'), str(TOTAL))


class SinItemsJsonTests(EdicionSinItemsBase):
    def test_r30_sin_items_json_un_registro_sin_items_no_se_guarda(self):
        for items_json in (None, ''):
            with self.subTest('pedido', items_json=items_json):
                pedido = self.pedido()
                antes = self.foto_del_pedido(pedido)

                with self.assertLogs('pedidos.views', 'INFO'):
                    ayudas.assertAviso(self, self.editar_pedido(pedido, items_json), TEXTO_SIN_ITEMS)
                self.assertEqual(self.foto_del_pedido(pedido), antes)

            with self.subTest('cotización', items_json=items_json):
                cotizacion = self.cotizacion()
                antes = self.foto_de_la_cotizacion(cotizacion)

                with self.assertLogs('pedidos.views', 'INFO'):
                    ayudas.assertAviso(self, self.editar_cotizacion(cotizacion, items_json), TEXTO_SIN_ITEMS)
                self.assertEqual(self.foto_de_la_cotizacion(cotizacion), antes)


class PantallaTests(EdicionSinItemsBase):
    def test_r31_la_pantalla_no_pisa_el_total_y_exige_items_solo_al_editar(self):
        pedido, cotizacion = self.pedido(), self.cotizacion()
        for ruta, exige in (('/pedidos/nuevo/', False), (f'/pedido/editar/{pedido.pk}/', True),
                            ('/cotizaciones/nueva/', False), (f'/cotizaciones/editar/{cotizacion.pk}/', True)):
            with self.subTest(ruta):
                pagina = self.client.get(ruta).content.decode()
                etiqueta = re.search(r'<form[^>]*id="pedidoForm"[^>]*>', pagina).group(0)

                self.assertEqual('data-exige-items' in etiqueta, exige)

        guion = (settings.BASE_DIR / 'static' / 'js' / 'index.js').read_text(encoding='utf-8')
        self.assertIn('if (items.length) setTimeout(() => renderTable(), 100);', guion)
        self.assertIn("formulario.hasAttribute('data-exige-items')", guion)


class ResguardoTests(EdicionSinItemsBase):
    """Pasan antes y después del arreglo: lo que no puede cambiar."""

    def test_sin_items_json_se_conservan_los_items_existentes(self):
        pedido, cotizacion = self.pedido(con_items=True), self.cotizacion(con_items=True)
        items_pedido = self.foto_del_pedido(pedido)[3]
        items_cotizacion = self.foto_de_la_cotizacion(cotizacion)[2]

        self.assertEqual(self.editar_pedido(pedido, None).status_code, 302)
        self.assertEqual(self.editar_cotizacion(cotizacion, '').status_code, 302)

        self.assertEqual(self.foto_del_pedido(pedido)[1], 'Cambiado')
        self.assertEqual(self.foto_del_pedido(pedido)[3], items_pedido)
        self.assertEqual(self.foto_de_la_cotizacion(cotizacion)[1], 'Cambiada')
        self.assertEqual(self.foto_de_la_cotizacion(cotizacion)[2], items_cotizacion)

    def test_agregar_un_item_a_un_registro_sin_items_guarda(self):
        pedido, cotizacion = self.pedido(), self.cotizacion()
        lista = ayudas.items_json((self.producto, '3', 12_000))

        self.assertEqual(self.editar_pedido(pedido, lista, valor=36_000).status_code, 302)
        self.assertEqual(self.editar_cotizacion(cotizacion, lista, valor=36_000).status_code, 302)

        self.assertEqual((self.foto_del_pedido(pedido)[0], len(self.foto_del_pedido(pedido)[3])), (36_000, 1))
        foto = self.foto_de_la_cotizacion(cotizacion)
        self.assertEqual((foto[0], len(foto[2])), (36_000, 1))

    def test_crear_sin_items_sigue_permitido(self):
        datos = ayudas.con_token(self.client, '/pedidos/nuevo/', {
            'cliente': self.cliente.pk, 'resumen_pedido': 'Sin ítems', 'valor_venta': 0, 'items_json': '[]'})
        self.assertEqual(self.client.post('/pedidos/nuevo/', datos).status_code, 302)

        datos = ayudas.con_token(self.client, '/cotizaciones/nueva/', {
            'cliente': self.cliente.pk, 'resumen': 'Sin ítems', 'detalles': 'd', 'valor_total': 0, 'validez': 15,
            'fecha_emision': timezone.localdate().isoformat(), 'items_json': '[]'})
        self.assertEqual(self.client.post('/cotizaciones/nueva/', datos).status_code, 302)

        self.assertEqual((Pedido.objects.get().items.count(), Cotizacion.objects.get().items.count()), (0, 0))
