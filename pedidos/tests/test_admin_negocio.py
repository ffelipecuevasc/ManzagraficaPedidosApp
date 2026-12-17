"""El admin de los modelos de negocio (07-04, D5, AUD-02-012).

`PedidoAdmin` ya no cambia el estado desde el listado (`list_editable`) ni consulta el saldo por fila;
`Pago`, `ItemPedido`, `Cotizacion`, `ItemCotizacion` y `HistorialBD` se registran en solo lectura y solo
para superusuarios, como `RegistroEventoAdmin` (que sigue probándose en `test_admin_eventos.py`).
`SecuenciaFolio` queda fuera (S6).
"""
import ast

from django.conf import settings
from django.db import connection
from django.test import SimpleTestCase, TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from pedidos.models import Cotizacion, HistorialBD, ItemCotizacion, ItemPedido, Pago, Pedido

from . import factorias

SOLO_LECTURA = ('pago', 'itempedido', 'cotizacion', 'itemcotizacion', 'historialbd')


def crear_fila(modelo):
    """Una fila del modelo, con relaciones propias (sin compartir cliente ni pedido entre filas)."""
    if modelo == 'pago':
        # Con autor: `registrado_por` es una FK que admite nulo y el admin no la sigue solo (07-04, M8).
        return factorias.crear_pago(factorias.crear_pedido(valor_venta=10_000),
                                    registrado_por=factorias.crear_usuario())
    if modelo == 'itempedido':
        return factorias.crear_item_pedido(factorias.crear_pedido())
    if modelo == 'cotizacion':
        return factorias.crear_cotizacion()
    if modelo == 'itemcotizacion':
        return factorias.crear_item_cotizacion(factorias.crear_cotizacion())
    return HistorialBD.objects.create(tamano_mb=1)


def url(modelo, accion, *args):
    return reverse(f'admin:pedidos_{modelo}_{accion}', args=args)


class PedidoAdminTests(TestCase):
    def setUp(self):
        self.client.force_login(factorias.crear_superusuario())

    def test_el_listado_no_deja_editar_el_estado_ni_muestra_el_saldo(self):
        pedido = factorias.crear_pedido(estado='PENDIENTE', valor_venta=10_000)
        listado = reverse('admin:pedidos_pedido_changelist')

        respuesta = self.client.get(listado)
        self.client.post(listado, {'form-TOTAL_FORMS': '1', 'form-INITIAL_FORMS': '1',
                                   'form-0-id': pedido.pk, 'form-0-estado': 'TERMINADO', '_save': 'Guardar'})

        self.assertNotContains(respuesta, 'name="form-0-estado"')
        self.assertNotContains(respuesta, 'Saldo pendiente')
        pedido.refresh_from_db()
        self.assertEqual(pedido.estado, 'PENDIENTE')

    def test_las_consultas_del_listado_no_crecen_con_las_filas(self):
        def consultas():
            with CaptureQueriesContext(connection) as capturadas:
                self.client.get(reverse('admin:pedidos_pedido_changelist'))
            return len(capturadas)

        for _ in range(3):
            factorias.crear_pago(factorias.crear_pedido(valor_venta=10_000))
        con_pocas = consultas()
        for _ in range(17):
            factorias.crear_pago(factorias.crear_pedido(valor_venta=10_000))

        self.assertEqual(Pedido.objects.count(), 20)
        self.assertEqual(consultas(), con_pocas)


class AdminDeSoloLecturaTests(TestCase):
    def setUp(self):
        self.admin = factorias.crear_superusuario()
        self.client.force_login(self.admin)

    def test_un_superusuario_ve_el_listado_y_el_detalle_de_los_cinco(self):
        for modelo in SOLO_LECTURA:
            with self.subTest(modelo=modelo):
                fila = crear_fila(modelo)
                self.assertEqual(self.client.get(url(modelo, 'changelist')).status_code, 200)
                self.assertEqual(self.client.get(url(modelo, 'change', fila.pk)).status_code, 200)

    def test_agregar_cambiar_y_eliminar_responden_403(self):
        for modelo in SOLO_LECTURA:
            with self.subTest(modelo=modelo):
                fila = crear_fila(modelo)
                self.assertEqual(self.client.get(url(modelo, 'add')).status_code, 403)
                self.assertEqual(self.client.post(url(modelo, 'change', fila.pk), {}).status_code, 403)
                self.assertEqual(self.client.get(url(modelo, 'delete', fila.pk)).status_code, 403)
                self.assertEqual(self.client.post(url(modelo, 'delete', fila.pk), {'post': 'yes'}).status_code, 403)

    def test_las_filas_siguen_ahi_tras_los_intentos(self):
        crear_fila('pago')
        self.client.post(url('pago', 'delete', Pago.objects.get().pk), {'post': 'yes'})

        self.assertEqual(Pago.objects.count(), 1)

    def test_un_usuario_que_no_es_superusuario_no_los_ve(self):
        modelos = {'pago': Pago, 'itempedido': ItemPedido, 'cotizacion': Cotizacion,
                   'itemcotizacion': ItemCotizacion, 'historialbd': HistorialBD}
        for modelo in SOLO_LECTURA:
            crear_fila(modelo)
        antes = {m: x.objects.count() for m, x in modelos.items()}
        for descripcion, usuario in (('operador', factorias.crear_usuario()),
                                     ('staff sin ser superusuario', factorias.crear_usuario(is_staff=True))):
            self.client.force_login(usuario)
            for modelo in SOLO_LECTURA:
                with self.subTest(usuario=descripcion, modelo=modelo):
                    respuesta = self.client.get(url(modelo, 'changelist'))
                    self.assertIn(respuesta.status_code, (302, 403))
                    if respuesta.status_code == 302:
                        self.assertIn('login', respuesta.url)
            self.assertEqual({m: x.objects.count() for m, x in modelos.items()}, antes)

    def test_las_consultas_de_cada_listado_no_crecen_con_las_filas(self):
        def consultas(modelo):
            with CaptureQueriesContext(connection) as capturadas:
                respuesta = self.client.get(url(modelo, 'changelist'))
            self.assertEqual(respuesta.status_code, 200)
            return len(capturadas)

        for modelo in SOLO_LECTURA:
            with self.subTest(modelo=modelo):
                for _ in range(3):
                    crear_fila(modelo)
                con_pocas = consultas(modelo)
                for _ in range(17):
                    crear_fila(modelo)
                self.assertEqual(consultas(modelo), con_pocas)

    def test_el_detalle_de_una_cotizacion_muestra_su_html_escapado(self):
        cotizacion = factorias.crear_cotizacion(detalles='<script>alert(1)</script>')

        respuesta = self.client.get(url('cotizacion', 'change', cotizacion.pk))

        self.assertNotContains(respuesta, '<script>alert(1)</script>')


class SinListEditableTests(SimpleTestCase):
    def test_ningun_admin_declara_list_editable(self):
        arbol = ast.parse((settings.BASE_DIR / 'pedidos' / 'admin.py').read_text(encoding='utf-8'))
        asignados = [n.lineno for n in ast.walk(arbol) if isinstance(n, ast.Assign)
                     for t in n.targets if getattr(t, 'id', '') == 'list_editable']

        self.assertEqual(asignados, [])
