"""Fecha de entrega e ícono de calendario (iteración 14-05, AUD-05-026 y AUD-05-025).

Con `es-cl`, un `DateInput` sin `format` pinta `dd/mm/aaaa`; el navegador exige `aaaa-mm-dd` en un
`<input type="date">`, descarta el valor y envía vacío, y guardar sin retocar la fecha la borra.
`ayudas.valor_que_envia_un_input_date` emula esa regla del navegador.

Fallan antes del arreglo (las 6 rojas): `test_editar_pinta_la_fecha_de_entrega_en_iso`,
`test_editar_y_guardar_sin_tocar_la_fecha_la_conserva`, `test_dia_y_mes_de_un_digito_se_pintan_con_cero`,
`test_formulario_de_cotizacion_pinta_la_fecha_en_iso`, `test_todo_campo_type_date_pinta_iso` y
`test_css_declara_color_scheme_dark_en_el_campo_de_fecha`. El resto fija lo que no debe cambiar.
"""
import re
from datetime import date
from pathlib import Path

from django import forms
from django.test import SimpleTestCase, TestCase

from pedidos.forms import (
    ConversionCotizacionForm, CotizacionForm, PedidoForm, ReabrirPedidoForm,
)
from pedidos.models import Pedido

from . import ayudas
from .factorias import (
    crear_cliente, crear_cotizacion, crear_pedido, crear_producto, crear_usuario,
)

FECHA = date(2026, 12, 15)
FECHA_ISO = '2026-12-15'
CSS = Path(__file__).resolve().parents[2] / 'static' / 'css' / 'index.css'


class BaseDeFechas(TestCase):
    def setUp(self):
        self.usuario = crear_usuario()
        self.client.force_login(self.usuario)

    def ejecutar_post(self, ruta, datos):
        with self.captureOnCommitCallbacks(execute=True):
            return self.client.post(ruta, datos)


class AyudaNavegadorTests(SimpleTestCase):
    def test_valor_que_envia_un_input_date(self):
        self.assertEqual(ayudas.valor_que_envia_un_input_date(FECHA_ISO), FECHA_ISO)
        for valor in ('15/12/2026', '2026-1-5', '2026-13-45', '', None):
            with self.subTest(valor=valor):
                self.assertEqual(ayudas.valor_que_envia_un_input_date(valor), '')


class FechaDeEntregaAlEditarTests(BaseDeFechas):
    def setUp(self):
        super().setUp()
        # Con un ítem: desde la 14-09 no se puede guardar la edición de un pedido sin ítems.
        self.pedido = crear_pedido(valor_venta=10_000, fecha_entrega=FECHA, items=[{}])
        self.ruta = f'/pedido/editar/{self.pedido.pk}/'

    def datos(self, fecha):
        return {'cliente': self.pedido.cliente.pk, 'resumen_pedido': 'Resumen', 'valor_venta': 10_000,
                'fecha_entrega': fecha}

    def pintado(self, pedido=None):
        ruta = self.ruta if pedido is None else f'/pedido/editar/{pedido.pk}/'
        respuesta = self.client.get(ruta)
        self.assertEqual(respuesta.status_code, 200)
        return ayudas.valor_pintado(respuesta.content.decode(), 'fecha_entrega')

    def guardar_como_el_navegador(self, pedido=None):
        """Abre la edición y guarda sin tocar la fecha, como un navegador que respeta el estándar."""
        pedido = pedido or self.pedido
        enviado = ayudas.valor_que_envia_un_input_date(self.pintado(pedido))
        respuesta = self.ejecutar_post(f'/pedido/editar/{pedido.pk}/', self.datos(enviado))
        self.assertRedirects(respuesta, ayudas.ruta_del_detalle(pedido.pk), fetch_redirect_response=False)
        pedido.refresh_from_db()

    def test_editar_pinta_la_fecha_de_entrega_en_iso(self):
        self.assertEqual(self.pintado(), FECHA_ISO)

    def test_editar_y_guardar_sin_tocar_la_fecha_la_conserva(self):
        self.guardar_como_el_navegador()

        self.assertEqual(self.pedido.fecha_entrega, FECHA)

    def test_dia_y_mes_de_un_digito_se_pintan_con_cero(self):
        # El estándar exige dos dígitos de día y de mes: `2026-03-05`, no `2026-3-5` ni `5/3/2026`.
        pedido = crear_pedido(fecha_entrega=date(2026, 3, 5))

        self.assertEqual(self.pintado(pedido), '2026-03-05')

    def test_editar_cambiando_la_fecha_la_guarda(self):
        self.ejecutar_post(self.ruta, self.datos('2026-12-20'))

        self.pedido.refresh_from_db()
        self.assertEqual(self.pedido.fecha_entrega, date(2026, 12, 20))

    def test_vaciar_la_fecha_a_proposito_la_deja_vacia(self):
        self.ejecutar_post(self.ruta, self.datos(''))

        self.pedido.refresh_from_db()
        self.assertIsNone(self.pedido.fecha_entrega)

    def test_pedido_sin_fecha_pinta_campo_vacio_y_no_inventa_una(self):
        sin_fecha = crear_pedido(valor_venta=5_000, items=[{}])

        self.assertEqual(self.pintado(sin_fecha), '')
        self.guardar_como_el_navegador(sin_fecha)
        self.assertIsNone(sin_fecha.fecha_entrega)

    def test_error_de_validacion_conserva_la_fecha_enviada(self):
        datos = self.datos(FECHA_ISO)
        del datos['cliente']  # el formulario no es válido: se repinta con lo enviado

        respuesta = self.ejecutar_post(self.ruta, datos)

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(ayudas.valor_pintado(respuesta.content.decode(), 'fecha_entrega'), FECHA_ISO)
        self.pedido.refresh_from_db()
        self.assertEqual(self.pedido.fecha_entrega, FECHA)


class FechaDeEmisionTests(BaseDeFechas):
    def setUp(self):
        super().setUp()
        self.cotizacion = crear_cotizacion(valor_total=10_000, fecha_emision=FECHA, items=[
            {'producto': crear_producto(), 'cantidad': '1', 'precio_unitario': 10_000}])

    def test_formulario_de_cotizacion_pinta_la_fecha_en_iso(self):
        # La plantilla escribe el campo a mano y esquiva el widget; el widget debe estar bien igual.
        formulario = CotizacionForm(instance=self.cotizacion)

        self.assertEqual(ayudas.valor_pintado(str(formulario['fecha_emision']), 'fecha_emision'), FECHA_ISO)

    def test_editar_cotizacion_conserva_la_fecha_de_emision(self):
        ruta = f'/cotizaciones/editar/{self.cotizacion.pk}/'
        pintado = ayudas.valor_pintado(self.client.get(ruta).content.decode(), 'fecha_emision')
        datos = {
            'cliente': self.cotizacion.cliente.pk, 'resumen': 'Resumen', 'detalles': '<p>Detalle</p>',
            'valor_total': 10_000, 'validez': 15,
            'fecha_emision': ayudas.valor_que_envia_un_input_date(pintado),
            'items_json': ayudas.items_json((crear_producto(), '1', 10_000)),
        }

        respuesta = self.ejecutar_post(ruta, datos)

        self.assertRedirects(respuesta, f'/cotizaciones/detalle/{self.cotizacion.pk}/',
                             fetch_redirect_response=False)
        self.cotizacion.refresh_from_db()
        self.assertEqual(self.cotizacion.fecha_emision, FECHA)


class ReabrirPedidoTests(SimpleTestCase):
    def test_reabrir_sigue_pintando_iso(self):
        formulario = ReabrirPedidoForm(initial={'fecha_entrega': FECHA})

        self.assertEqual(ayudas.valor_pintado(str(formulario['fecha_entrega']), 'fecha_entrega'), FECHA_ISO)


class GuardiaDeFormatoTests(SimpleTestCase):
    """Todo campo de fecha que se pinte con `type="date"` debe escribir `aaaa-mm-dd`."""

    FORMULARIOS = (
        (PedidoForm, {}),
        (CotizacionForm, {}),
        (ReabrirPedidoForm, {}),
        (ConversionCotizacionForm, {'valor_total': 0}),
    )

    def test_todo_campo_type_date_pinta_iso(self):
        revisados = set()
        for clase, argumentos in self.FORMULARIOS:
            campos = [nombre for nombre, campo in clase(**argumentos).fields.items()
                      if isinstance(campo, forms.DateField) and campo.widget.input_type == 'date']
            formulario = clase(initial={nombre: FECHA for nombre in campos}, **argumentos)
            for nombre in campos:
                with self.subTest(formulario=clase.__name__, campo=nombre):
                    self.assertEqual(ayudas.valor_pintado(str(formulario[nombre]), nombre), FECHA_ISO)
                revisados.add((clase.__name__, nombre))
        # La guardia no puede pasar en vacío: estos tres campos siguen revisándose.
        self.assertTrue({('PedidoForm', 'fecha_entrega'), ('CotizacionForm', 'fecha_emision'),
                         ('ReabrirPedidoForm', 'fecha_entrega')} <= revisados)


class ModoOscuroFechaTests(BaseDeFechas):
    def test_css_declara_color_scheme_dark_en_el_campo_de_fecha(self):
        css = re.sub(r'/\*.*?\*/', '', CSS.read_text(encoding='utf-8'), flags=re.DOTALL)
        reglas = re.findall(r'([^{}]+)\{([^{}]*)\}', css)

        # El selector sin `form` delante: no depende de que el campo esté dentro de un formulario.
        coincidencias = [
            cuerpo for selectores, cuerpo in reglas
            if any(s.strip() == '.dark input[type="date"]' for s in selectores.split(','))
            and re.search(r'color-scheme\s*:\s*dark', cuerpo)
        ]
        self.assertTrue(coincidencias, 'Falta `.dark input[type="date"] { color-scheme: dark; }` en index.css.')

    def test_campos_de_fecha_sin_estilos_en_linea(self):
        # Control para la 08-08: el arreglo del ícono no puede ir como `style=` en la plantilla.
        pedido = crear_pedido(estado='TERMINADO', fecha_entrega=FECHA)
        cotizacion = crear_cotizacion(cliente=crear_cliente(), estado='ENVIADA', valor_total=10_000)
        rutas = {
            'pedido_form': '/pedidos/nuevo/',
            'pedido_duplicar': f'/pedido/duplicar/{pedido.pk}/',
            'cotizacion_convertir': f'/cotizaciones/convertir/{cotizacion.pk}/',
        }
        for pantalla, ruta in rutas.items():
            with self.subTest(pantalla=pantalla):
                respuesta = self.client.get(ruta)
                self.assertEqual(respuesta.status_code, 200)
                campos = [campo for campo in ayudas.campos_input(respuesta.content.decode())
                          if campo.get('type') == 'date']
                self.assertTrue(campos, 'La pantalla debería tener un campo de fecha.')
                for campo in campos:
                    self.assertNotIn('style', campo)
        self.assertEqual(Pedido.objects.count(), 1)  # los GET no escriben
