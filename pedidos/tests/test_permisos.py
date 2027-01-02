"""Control de acceso por rol (iteración 09-01, etapa A; RDA-030).

Operador: usuario activo sin `is_superuser`. R32 a R35 se escribieron antes del cambio y fallaban con
el código anterior. Además: la matriz completa de rutas y lo que la pantalla muestra a cada rol.
La validación de precio y total (etapa B) y el evento (etapa C) no se prueban aquí todavía.
"""
import os
from unittest import mock

from django.test import Client, TestCase
from django.urls import reverse

from pedidos import views
from pedidos.models import (
    Cliente, Cotizacion, HistorialBD, ItemCotizacion, ItemPedido, Pago, Pedido, Producto,
    RegistroEvento,
)

from .factorias import (
    crear_cliente, crear_cotizacion, crear_pago, crear_pedido, crear_producto,
    crear_superusuario, crear_usuario,
)
from .test_acceso import CarpetaTemporalMixin, rutas_de_pedidos

# La matriz de la iteración: las 13 rutas solo para superusuario.
RUTAS_DE_PRODUCTO = ('crear_producto', 'editar_producto', 'eliminar_producto', 'api_crear_producto_rapido')
RUTAS_DE_ELIMINACION = ('eliminar_pedido', 'eliminar_pago', 'eliminar_cliente', 'eliminar_cotizacion')
RUTAS_DE_BASE_DE_DATOS = ('respaldar_bd', 'generar_respaldo_bd', 'descargar_respaldo_bd', 'restaurar_bd',
                          'estadisticas_bd')
SOLO_SUPERUSUARIO = RUTAS_DE_PRODUCTO + RUTAS_DE_ELIMINACION + RUTAS_DE_BASE_DE_DATOS

SIN_ACCESO = ('No tienes acceso a esta página.', 'Si necesitas entrar, pídeselo a quien administra el sistema.')
VENCIDO = ('Este formulario venció y no se guardó.', 'Vuelve atrás, recarga la página y envíalo otra vez.')
RESPALDO = 'respaldo_01-12-2026_10-00-00.sql'
PRODUCTO_NUEVO = {'nombre': 'Producto de operador', 'unidad': 'UNITARIO', 'valor_neto': 1_000}


def foto():
    """Todas las filas de negocio, con sus valores: detecta creaciones, cambios y borrados."""
    modelos = (Cliente, Pedido, ItemPedido, Pago, Producto, Cotizacion, ItemCotizacion,
               HistorialBD, RegistroEvento)
    return {modelo.__name__: list(modelo.objects.order_by('pk').values()) for modelo in modelos}


class DatosMixin:
    """Un registro de cada tipo; el producto, el cliente libre y la cotización se pueden eliminar."""

    def setUp(self):
        super().setUp()
        self.cliente = crear_cliente()
        self.cliente_libre = crear_cliente()
        self.producto = crear_producto()
        self.producto_libre = crear_producto()
        self.pedido = crear_pedido(cliente=self.cliente, valor_venta=11_900,
                                   items=[{'producto': self.producto, 'precio_unitario': 11_900}])
        self.pago = crear_pago(self.pedido, monto=4_000)
        self.cotizacion = crear_cotizacion(cliente=self.cliente, valor_total=11_900, estado='ENVIADA',
                                           items=[{'producto': self.producto, 'precio_unitario': 11_900}])

    def ruta(self, nombre):
        pk = {
            'editar_producto': self.producto.pk, 'eliminar_producto': self.producto_libre.pk,
            'detalle_producto': self.producto.pk,
            'eliminar_cliente': self.cliente_libre.pk, 'editar_cliente': self.cliente.pk,
            'eliminar_pedido': self.pedido.pk, 'eliminar_pago': self.pago.pk,
            'editar_pago': self.pago.pk, 'detalle_pago': self.pago.pk,
            'eliminar_cotizacion': self.cotizacion.pk, 'editar_cotizacion': self.cotizacion.pk,
            'detalle_cotizacion': self.cotizacion.pk, 'convertir_a_pedido': self.cotizacion.pk,
            'exportar_cotizacion_pdf': self.cotizacion.pk,
            'detalle_pedido': self.pedido.pk, 'detalle_pedido_antiguo': self.pedido.pk,
            'editar_pedido': self.pedido.pk, 'duplicar_pedido': self.pedido.pk,
        }
        if nombre == 'cambiar_estado':
            return reverse(nombre, args=[self.pedido.pk, 'PENDIENTE'])
        if nombre == 'ingresar_pago':
            return reverse(nombre, args=[self.pedido.pk])
        if nombre == 'descargar_respaldo_bd':
            return reverse(nombre, args=[RESPALDO])
        return reverse(nombre, args=[pk[nombre]] if nombre in pk else [])

    def assertSinAcceso(self, respuesta):
        self.assertEqual(respuesta.status_code, 403)
        self.assertTemplateUsed(respuesta, '403.html')


class OperadorProductosTests(DatosMixin, TestCase):
    def test_r32_un_operador_no_crea_edita_ni_elimina_productos(self):
        self.client.force_login(crear_usuario())
        antes = foto()

        for nombre in ('crear_producto', 'editar_producto', 'eliminar_producto'):
            for metodo in ('get', 'post'):
                with self.subTest(ruta=nombre, metodo=metodo):
                    datos = PRODUCTO_NUEVO if metodo == 'post' else {}
                    self.assertSinAcceso(getattr(self.client, metodo)(self.ruta(nombre), datos))

        with self.subTest(ruta='api_crear_producto_rapido'):
            respuesta = self.client.post(reverse('api_crear_producto_rapido'), PRODUCTO_NUEVO)
            self.assertEqual(respuesta.status_code, 403)
            self.assertEqual(respuesta['Content-Type'], 'application/json')
            self.assertEqual(respuesta.json(), {'success': False, 'errors': {'__all__': [' '.join(SIN_ACCESO)]}})

        self.assertEqual(foto(), antes)


class OperadorEliminacionesTests(DatosMixin, TestCase):
    def test_r33_un_operador_no_elimina_pedidos_pagos_clientes_ni_cotizaciones(self):
        self.client.force_login(crear_usuario())
        antes = foto()
        # Con lo que un superusuario necesita para borrar: el pedido tiene un pago.
        datos = {'eliminar_pedido': {'pagos_vistos': '1', 'confirmacion': 'ELIMINAR'}}

        # El pago va antes que el pedido: si el pedido se borrara, se lo llevaría en cascada.
        for nombre in ('eliminar_pago', 'eliminar_pedido', 'eliminar_cliente', 'eliminar_cotizacion'):
            for metodo in ('get', 'post'):
                with self.subTest(ruta=nombre, metodo=metodo):
                    with self.captureOnCommitCallbacks(execute=True):   # el evento se escribe al confirmar
                        respuesta = getattr(self.client, metodo)(
                            self.ruta(nombre), datos.get(nombre, {}) if metodo == 'post' else {})
                    self.assertSinAcceso(respuesta)

        self.assertEqual(foto(), antes)


class OperadorBaseDeDatosTests(CarpetaTemporalMixin, DatosMixin, TestCase):
    def setUp(self):
        super().setUp()
        os.makedirs(os.path.join(self.carpeta, 'backups'))
        with open(os.path.join(self.carpeta, 'backups', RESPALDO), 'wb') as archivo:
            archivo.write(b'-- volcado ficticio\n')

    def test_r34_un_operador_recibe_403_en_la_base_de_datos(self):
        self.client.force_login(crear_usuario())
        antes = foto()

        with mock.patch.object(views.respaldos, 'generar_respaldo_mysql') as generar, \
                mock.patch.object(views.respaldos, 'restaurar_bd_mysql') as restaurar, \
                mock.patch('pedidos.disco.medir_disco') as medir:
            for nombre in RUTAS_DE_BASE_DE_DATOS:
                for metodo in ('get', 'post'):
                    with self.subTest(ruta=nombre, metodo=metodo):
                        respuesta = getattr(self.client, metodo)(self.ruta(nombre))
                        self.assertSinAcceso(respuesta)
                        self.assertNotIn(b'volcado ficticio', respuesta.content)

        generar.assert_not_called()
        restaurar.assert_not_called()
        medir.assert_not_called()
        self.assertEqual(foto(), antes)
        self.assertEqual(os.listdir(os.path.join(self.carpeta, 'backups')), [RESPALDO])


class PaginasDe403Tests(TestCase):
    def assertPaginaDelProyecto(self, respuesta, plantilla, textos):
        self.assertEqual(respuesta.status_code, 403)
        self.assertTemplateUsed(respuesta, plantilla)
        self.assertTemplateUsed(respuesta, 'base.html')
        html = respuesta.content.decode()
        for texto in textos:
            self.assertIn(texto, html)
        self.assertIn(f'href="{reverse("dashboard")}"', html)
        self.assertNotIn('<style', html)
        self.assertNotIn('style=', html)
        self.assertNotIn('CSRF', html)   # sin el motivo técnico

    def test_r35_la_falla_de_csrf_usa_la_pagina_del_proyecto(self):
        anonimo = Client(enforce_csrf_checks=True)
        con_sesion = Client(enforce_csrf_checks=True)
        con_sesion.force_login(crear_usuario())

        for quien, navegador, ruta in (('anónimo, en el acceso', anonimo, reverse('login')),
                                       ('con sesión', con_sesion, reverse('crear_cliente'))):
            with self.subTest(quien):
                respuesta = navegador.post(ruta, {'nombre': 'x'})
                self.assertPaginaDelProyecto(respuesta, '403_csrf.html', VENCIDO)
        self.assertFalse(Cliente.objects.exists())

    def test_r35_el_403_usa_la_pagina_del_proyecto(self):
        self.client.force_login(crear_usuario())

        respuesta = self.client.get(reverse('crear_producto'))

        self.assertPaginaDelProyecto(respuesta, '403.html', SIN_ACCESO)


class MatrizDeRutasTests(CarpetaTemporalMixin, DatosMixin, TestCase):
    """Las 43 rutas: un operador recibe 403 en las 13 de superusuario y en ninguna otra."""

    def setUp(self):
        super().setUp()
        os.makedirs(os.path.join(self.carpeta, 'backups'))
        with open(os.path.join(self.carpeta, 'backups', RESPALDO), 'wb') as archivo:
            archivo.write(b'-- volcado ficticio\n')
        # El panel dispara la mantención diaria (que los días 1 y 15 respalda): aquí no interesa.
        parche = mock.patch.object(views.panel, 'mantencion_si_corresponde')
        parche.start()
        self.addCleanup(parche.stop)

    def estados(self):
        """(nombre, código del GET) de todas las rutas, con registros que existen."""
        for nombre, _ in rutas_de_pedidos():
            respuesta = self.client.get(self.ruta(nombre))
            if hasattr(respuesta, 'streaming_content'):
                b''.join(respuesta.streaming_content)
            yield nombre, respuesta.status_code

    def test_la_matriz_tiene_13_rutas_que_existen(self):
        self.assertEqual(len(set(SOLO_SUPERUSUARIO)), 13)
        self.assertLessEqual(set(SOLO_SUPERUSUARIO), {nombre for nombre, _ in rutas_de_pedidos()})

    def test_operador(self):
        self.client.force_login(crear_usuario())

        for nombre, codigo in self.estados():
            with self.subTest(ruta=nombre):
                if nombre in SOLO_SUPERUSUARIO:
                    self.assertEqual(codigo, 403)
                else:
                    self.assertIn(codigo, (200, 301, 302, 405))

    def test_superusuario(self):
        self.client.force_login(crear_superusuario())

        for nombre, codigo in self.estados():
            with self.subTest(ruta=nombre):
                self.assertIn(codigo, (200, 301, 302, 405))

    def test_en_una_ruta_de_superusuario_el_403_llega_antes_de_buscar_el_objeto(self):
        self.client.force_login(crear_usuario())

        for ruta in ('/productos/editar/999999/', '/productos/eliminar/999999/', '/pedido/eliminar/999999/',
                     '/pagos/eliminar/999999/', '/clientes/eliminar/999999/', '/cotizaciones/eliminar/999999/'):
            with self.subTest(ruta=ruta):
                self.assertEqual(self.client.get(ruta).status_code, 403)


class InterfazPorRolTests(DatosMixin, TestCase):
    """La tabla de interfaz de la iteración: el operador no ve nada de esto y el superusuario, todo."""

    def elementos(self):
        """(pantalla, marcas que solo ve un superusuario)."""
        def enlace(nombre):
            return f'href="{self.ruta(nombre)}"'

        menu = [enlace('crear_producto'), enlace('estadisticas_bd'), enlace('respaldar_bd'),
                enlace('restaurar_bd'), 'id="menu-configuracion"']
        rapida = ['id="btn-toggle-crear-producto"', 'id="form-crear-producto-rapido"',
                  reverse('api_crear_producto_rapido')]
        productos = [enlace('editar_producto'), f'href="{reverse("eliminar_producto", args=[self.producto.pk])}"']
        return (
            ('lista_clientes', menu + [f'href="{reverse("eliminar_cliente", args=[self.cliente.pk])}"']),
            ('lista_productos', menu + productos),
            ('detalle_producto', menu + productos),
            ('lista_pedidos', menu + [enlace('eliminar_pedido')]),
            ('detalle_pedido', menu + [enlace('eliminar_pedido'), enlace('eliminar_pago')]),
            ('lista_pagos', menu + [enlace('eliminar_pago')]),
            ('lista_cotizaciones', menu + [enlace('eliminar_cotizacion')]),
            ('detalle_cotizacion', menu + [enlace('eliminar_cotizacion')]),
            ('crear_pedido', menu + rapida),
            ('editar_pedido', menu + rapida),
            ('crear_cotizacion', menu + rapida),
            ('editar_cotizacion', menu + rapida),
        )

    def html(self, nombre):
        respuesta = self.client.get(self.ruta(nombre))
        self.assertEqual(respuesta.status_code, 200)
        return respuesta.content.decode()

    def test_un_operador_no_ve_lo_que_no_puede_usar(self):
        self.client.force_login(crear_usuario())

        for pantalla, marcas in self.elementos():
            html = self.html(pantalla)
            for marca in marcas:
                with self.subTest(pantalla=pantalla, marca=marca):
                    self.assertNotIn(marca, html)

    def test_un_superusuario_los_ve_todos(self):
        self.client.force_login(crear_superusuario())

        for pantalla, marcas in self.elementos():
            html = self.html(pantalla)
            for marca in marcas:
                with self.subTest(pantalla=pantalla, marca=marca):
                    self.assertIn(marca, html)

    def test_un_operador_conserva_lo_que_si_puede_hacer(self):
        self.client.force_login(crear_usuario())

        for pantalla, marcas in (
                ('lista_productos', [f'href="{reverse("detalle_producto", args=[self.producto.pk])}"']),
                ('detalle_pedido', [f'href="{self.ruta("editar_pedido")}"', f'href="{self.ruta("editar_pago")}"']),
                ('lista_clientes', [f'href="{self.ruta("editar_cliente")}"']),
                ('detalle_cotizacion', [f'href="{self.ruta("editar_cotizacion")}"']),
                ('crear_pedido', ['id="btn-toggle-crear"', reverse('api_crear_cliente_rapido')])):
            html = self.html(pantalla)
            for marca in marcas:
                with self.subTest(pantalla=pantalla, marca=marca):
                    self.assertIn(marca, html)

    def test_con_el_catalogo_vacio_solo_el_superusuario_ve_como_crear_el_primero(self):
        ItemPedido.objects.all().delete()
        ItemCotizacion.objects.all().delete()
        Producto.objects.all().delete()

        self.client.force_login(crear_usuario())
        self.assertNotIn('Crear Primer Producto', self.html('lista_productos'))
        self.client.force_login(crear_superusuario())
        self.assertIn('Crear Primer Producto', self.html('lista_productos'))
