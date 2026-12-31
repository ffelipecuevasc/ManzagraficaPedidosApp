"""Una cantidad con más de dos decimales no se guarda (14-08, AUD-05-039, Crítica).

La base guarda dos decimales y el navegador calculaba el total con todos: «1,005» se guardaba como 1,01
con el total de 1,005, y al abrir «Editar» el total cambiaba solo. Decisiones del desarrollador
(2026-12-30): la pantalla avisa y no agrega el ítem (D1); el servidor lo rechaza en las cuatro puertas y
no guarda nada (D2).

R25 y R26 se escribieron antes del arreglo y fallaban con el código anterior. R24 está en
`test_cantidades_items.py`, que ya recorre las cuatro puertas. R26 lee el texto de `index.js`: lo que hace
el navegador se verifica a mano. R27 (medio peso) se verifica solo en el navegador.

TestCase no confirma la transacción: los eventos (`on_commit`) se ejecutan con
`captureOnCommitCallbacks(execute=True)`.
"""
from django.conf import settings
from django.test import TestCase
from django.utils import timezone

from pedidos.models import Cotizacion, Pago, Pedido, RegistroEvento

from . import ayudas
from .factorias import crear_cliente, crear_cotizacion, crear_pedido, crear_producto, crear_usuario

TOTAL = 50_000


class CantidadesDecimalesBase(TestCase):
    def setUp(self):
        self.client.force_login(crear_usuario())
        self.cliente = crear_cliente()
        self.bueno = crear_producto(valor_neto=10_000)
        self.malo = crear_producto(valor_neto=10_000)

    def datos_pedido(self, items_json):
        return {'cliente': self.cliente.pk, 'resumen_pedido': 'Cambiado', 'valor_venta': 30_050,
                'items_json': items_json}

    def datos_cotizacion(self, items_json):
        return {'cliente': self.cliente.pk, 'resumen': 'Cambiada', 'detalles': 'd', 'valor_total': 30_050,
                'validez': 15, 'fecha_emision': timezone.localdate().isoformat(), 'items_json': items_json}

    def enviar(self, ruta, datos):
        with self.captureOnCommitCallbacks(execute=True):
            return self.client.post(ruta, datos)


class AvisoDelServidorTests(CantidadesDecimalesBase):
    """R25: el aviso nombra el producto, lo escrito sigue en pantalla y lo guardado no se toca."""

    def lineas(self):
        # La primera línea es válida y alcanza a crearse: el rechazo de la segunda tiene que revertirla.
        return ayudas.items_json((self.bueno, '2', 10_000), (self.malo, '1.005', 10_000))

    def comprobar_aviso(self, ruta, datos):
        with self.assertLogs('pedidos.views', 'INFO') as registro:
            respuesta = self.enviar(ruta, datos)
            ayudas.assertAviso(self, respuesta, ayudas.TEXTO_DEMASIADOS_DECIMALES.format(producto=self.malo.nombre))
        self.assertEqual(respuesta.context['items_json'], datos['items_json'])
        # Es un dato mal escrito, no una falla: una línea INFO y sin contenido.
        self.assertEqual([linea.levelname for linea in registro.records], ['INFO'])
        self.assertNotIn(self.malo.nombre, registro.output[0])
        return respuesta

    def test_r25_al_crear_un_pedido(self):
        datos = ayudas.con_token(self.client, '/pedidos/nuevo/', {
            **self.datos_pedido(self.lineas()), 'abono_inicial': 5_000, 'metodo_pago': 'EFECTIVO'})

        respuesta = self.comprobar_aviso('/pedidos/nuevo/', datos)

        self.assertEqual(respuesta.context['token_envio'], datos['token_envio'])
        self.assertEqual((Pedido.objects.count(), Pago.objects.count(), RegistroEvento.objects.count()), (0, 0, 0))

    def test_r25_al_crear_una_cotizacion(self):
        datos = ayudas.con_token(self.client, '/cotizaciones/nueva/', self.datos_cotizacion(self.lineas()))

        respuesta = self.comprobar_aviso('/cotizaciones/nueva/', datos)

        self.assertEqual(respuesta.context['token_envio'], datos['token_envio'])
        self.assertEqual((Cotizacion.objects.count(), RegistroEvento.objects.count()), (0, 0))

    def test_r25_al_editar_un_pedido_quedan_intactos_los_items_y_el_total(self):
        pedido = crear_pedido(cliente=self.cliente, resumen_pedido='Original', valor_venta=TOTAL,
                              items=[{'producto': self.bueno, 'cantidad': '2', 'precio_unitario': 25_000}])
        items = list(pedido.items.values_list('pk', 'cantidad', 'precio_unitario'))

        self.comprobar_aviso(f'/pedido/editar/{pedido.pk}/', self.datos_pedido(self.lineas()))

        pedido.refresh_from_db()
        self.assertEqual((pedido.valor_venta, pedido.resumen_pedido), (TOTAL, 'Original'))
        self.assertEqual(list(pedido.items.values_list('pk', 'cantidad', 'precio_unitario')), items)
        self.assertEqual(RegistroEvento.objects.count(), 0)

    def test_r25_al_editar_una_cotizacion_quedan_intactos_los_items_y_el_total(self):
        cotizacion = crear_cotizacion(cliente=self.cliente, resumen='Original', valor_total=TOTAL,
                                      items=[{'producto': self.bueno, 'cantidad': '2', 'precio_unitario': 25_000}])
        items = list(cotizacion.items.values_list('pk', 'cantidad', 'precio_unitario'))

        self.comprobar_aviso(f'/cotizaciones/editar/{cotizacion.pk}/', self.datos_cotizacion(self.lineas()))

        cotizacion.refresh_from_db()
        self.assertEqual((cotizacion.valor_total, cotizacion.resumen), (TOTAL, 'Original'))
        self.assertEqual(list(cotizacion.items.values_list('pk', 'cantidad', 'precio_unitario')), items)


class PantallaTests(TestCase):
    def test_r26_agregar_revisa_los_decimales_antes_de_sumar_el_item(self):
        guion = (settings.BASE_DIR / 'static' / 'js' / 'index.js').read_text(encoding='utf-8')
        # Desde que se pulsa «Agregar» hasta que el ítem entra en la lista.
        antes_de_agregar = guion.split("btnAgregar.addEventListener('click'")[1].split('items.push(')[0]

        self.assertIn('Number(cantidad.toFixed(2)) !== cantidad', antes_de_agregar)
        self.assertIn('Demasiados decimales', antes_de_agregar)
        self.assertIn('La cantidad puede tener como máximo dos decimales (por ejemplo, 1,25). No se agregó el '
                      'producto: corrige la cantidad y agrégalo de nuevo.', antes_de_agregar)


class ResguardoTests(CantidadesDecimalesBase):
    """Pasa antes y después: ningún valor ya guardado puede rechazarse al editar."""

    def lineas_guardadas(self):
        return [{'producto': self.bueno, 'cantidad': cantidad, 'precio_unitario': 1}
                for cantidad in ('0.29', '1.13', '99999999.99')]

    def test_editar_sin_cambios_items_de_dos_decimales_no_se_rechaza(self):
        pedido = crear_pedido(cliente=self.cliente, valor_venta=TOTAL, items=self.lineas_guardadas())
        cotizacion = crear_cotizacion(cliente=self.cliente, valor_total=TOTAL, items=self.lineas_guardadas())

        for registro, ruta, datos in (
                (pedido, f'/pedido/editar/{pedido.pk}/', self.datos_pedido),
                (cotizacion, f'/cotizaciones/editar/{cotizacion.pk}/', self.datos_cotizacion)):
            with self.subTest(ruta):
                antes = list(registro.items.order_by('pk').values_list('cantidad', flat=True))
                # Exactamente lo que la pantalla precarga y el navegador devuelve sin tocar nada.
                precargados = self.client.get(ruta).context['items_json']

                respuesta = self.enviar(ruta, datos(precargados))

                self.assertEqual(respuesta.status_code, 302)
                self.assertEqual(list(registro.items.order_by('pk').values_list('cantidad', flat=True)), antes)
