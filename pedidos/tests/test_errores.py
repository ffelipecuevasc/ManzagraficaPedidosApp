"""Manejo de errores sin middleware propio: 404, 500 y trazas completas (01-03).

Con DEBUG=False forzado, como en producción. El cliente de pruebas no relanza la excepción
de la vista (`raise_request_exception = False`), para ver la respuesta que recibe el usuario.
"""
import logging
from unittest import mock

from django.conf import settings
from django.test import TestCase, override_settings

from . import ayudas
from .factorias import crear_cliente, crear_usuario
from .test_registro import formatear_como_error_log


@override_settings(DEBUG=False)
class ErroresSinMiddlewareTests(TestCase):
    def setUp(self):
        self.client.raise_request_exception = False
        self.client.force_login(crear_usuario())

    def test_middleware_propio_retirado(self):
        self.assertNotIn('pedidos.middleware.ErrorHandlingMiddleware', settings.MIDDLEWARE)
        with self.assertRaises(ImportError):
            import pedidos.middleware  # noqa: F401

    def test_decorador_transaccion_segura_retirado(self):
        # 03-01, opción C (RDA-019): el decorador no abría transacción y duplicaba a Django.
        with self.assertRaises(ImportError):
            import pedidos.decorators  # noqa: F401
        # 07-01: las vistas son un paquete; se lee cada módulo de pedidos/views/. 07-02: y los de
        # pedidos/services/ y pedidos/selectors/.
        codigo_vistas = '\n'.join(
            ruta.read_text(encoding='utf-8')
            for paquete in ('views', 'services', 'selectors')
            for ruta in sorted((settings.BASE_DIR / 'pedidos' / paquete).glob('*.py')))
        self.assertIn('def crear_pedido', codigo_vistas)  # la lectura encontró las vistas y los servicios
        self.assertIn('def conteos_por_estado', codigo_vistas)  # y los selectores
        self.assertNotIn('transaccion_segura', codigo_vistas)

    def test_error_en_vista_que_usaba_el_decorador_deja_una_sola_linea_con_traza(self):
        # Antes de la 03-01 quedaban dos: la del decorador y el resumen de django.request.
        cliente = crear_cliente()
        with mock.patch('pedidos.views.clientes.ClienteForm', side_effect=RuntimeError('fallo unico')):
            with self.assertLogs(level='ERROR') as capturado:
                respuesta = self.client.get(f'/clientes/editar/{cliente.pk}/')
        self.assertEqual(respuesta.status_code, 500)
        self.assertEqual([r.name for r in capturado.records], ['django.request'])
        linea = formatear_como_error_log(capturado.records[0])
        self.assertIn(f'ruta=/clientes/editar/{cliente.pk}/', linea)
        self.assertIn('Traceback (most recent call last):', linea)
        self.assertIn('RuntimeError: fallo unico', linea)

    def test_pedido_inexistente_responde_404_con_su_plantilla(self):
        respuesta = self.client.get(ayudas.ruta_del_detalle(999999))
        self.assertEqual(respuesta.status_code, 404)
        self.assertTemplateUsed(respuesta, 'pedidos/errors/404.html')

    def test_excepcion_en_vista_sin_decorador_responde_500_con_traza(self):
        with mock.patch('pedidos.views.pagos.Paginator', side_effect=RuntimeError('fallo forzado sin decorador')):
            with self.assertLogs('django.request', 'ERROR') as capturado:
                respuesta = self.client.get('/pagos/lista/')
        self.assertEqual(respuesta.status_code, 500)
        self.assertTemplateUsed(respuesta, 'pedidos/errors/500.html')
        registro = capturado.records[0]
        self.assertIsNotNone(registro.exc_info)
        linea = formatear_como_error_log(registro)
        self.assertIn('metodo=GET ruta=/pagos/lista/ usuario=', linea)
        self.assertIn('excepcion=RuntimeError', linea)
        self.assertIn('Traceback (most recent call last):', linea)
        self.assertIn('RuntimeError: fallo forzado sin decorador', linea)

    def test_excepcion_en_vista_que_tenia_el_decorador_registra_vista_y_traza(self):
        # Desde la 03-01 (RDA-019) la línea la deja django.request; la vista aparece en la traza.
        cliente = crear_cliente()
        with mock.patch('pedidos.views.clientes.ClienteForm', side_effect=RuntimeError('fallo forzado en la vista')):
            with self.assertLogs('django.request', 'ERROR') as capturado:
                respuesta = self.client.get(f'/clientes/editar/{cliente.pk}/')
        self.assertEqual(respuesta.status_code, 500)
        self.assertTemplateUsed(respuesta, 'pedidos/errors/500.html')
        linea = formatear_como_error_log(capturado.records[0])
        self.assertIn('registrador=django.request', linea)
        self.assertIn(f'ruta=/clientes/editar/{cliente.pk}/', linea)
        self.assertIn('excepcion=RuntimeError', linea)
        self.assertIn('editar_cliente', linea)
        self.assertIn('RuntimeError: fallo forzado en la vista', linea)

    # Retirada en la 04-01: `test_regresion_eliminar_pago_deja_tipo_y_traza` afirmaba el 500 de
    # AUD-02-002 «mientras exista». Con `pago_confirm_delete.html` (P1) el GET responde 200 y ya
    # no hay error que registrar. La traza completa en el registro la siguen cubriendo las demás
    # pruebas de este archivo (fallo forzado en la vista).

    def test_pagina_500_sin_detalles_tecnicos(self):
        with mock.patch('pedidos.views.pagos.Paginator', side_effect=RuntimeError('detalle-secreto-de-la-excepcion')):
            with self.assertLogs('django.request', 'ERROR'):
                respuesta = self.client.get('/pagos/lista/')
        html = respuesta.content.decode()
        self.assertEqual(respuesta.status_code, 500)
        self.assertIn('Algo salió mal', html)
        # Cómo se informa un error (03-04, RDA-013): pantalla y hora, sin identificador.
        self.assertIn(ayudas.TEXTO_PAGINA_500, html)
        self.assertNotIn('qué estabas haciendo', html)
        self.assertNotIn('detalle-secreto-de-la-excepcion', html)
        self.assertNotIn('Traceback', html)
        self.assertNotIn('RuntimeError', html)
        self.assertNotIn('correos', html)
        self.assertNotIn('ERROR</span>', html)  # sin el código «500 ERROR»


class PrintsDiagnosticoTests(TestCase):
    def test_borrado_de_respaldos_antiguos_se_registra(self):
        import tempfile
        from datetime import date

        from pedidos import utils

        # 06-03: la rotación solo reconoce `respaldo_dd-mm-aaaa_HH-MM-SS.sql`; se usa una carpeta real.
        with tempfile.TemporaryDirectory() as carpeta:
            for nombre in ('respaldo_01-01-2026_00-00-00.sql', 'respaldo_02-01-2026_00-00-00.sql'):
                with open(f'{carpeta}/{nombre}', 'wb') as archivo:
                    archivo.write(b'x')
            with self.assertLogs('pedidos.utils', 'INFO') as capturado:
                utils.limpiar_backups_antiguos(carpeta, mantener=1, hoy=date(2026, 12, 4))
        self.assertIn('Respaldo antiguo eliminado: ', capturado.output[0])
        self.assertIn('respaldo_01-01-2026_00-00-00.sql', capturado.output[0])

    def test_creacion_de_pedido_invalida_registra_solo_nombres_de_campos(self):
        self.client.force_login(crear_usuario())
        with self.assertLogs('pedidos.views', 'INFO') as capturado:
            self.client.post('/pedidos/nuevo/', ayudas.con_token(
                self.client, '/pedidos/nuevo/', {'resumen_pedido': 'texto-del-usuario-123'}))
        salida = '\n'.join(capturado.output)
        self.assertIn('Formulario de pedido inválido', salida)
        self.assertNotIn('texto-del-usuario-123', salida)
