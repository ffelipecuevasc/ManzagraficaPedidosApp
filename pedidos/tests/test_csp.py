"""Política de seguridad de contenido que bloquea (08-08, bloque B; G44).

La aplicación envía `Content-Security-Policy` con la política de D9 (solo `'self'`, `data:` en
imágenes y `frame-ancestors 'none'`): el navegador bloquea todo lo demás.

`CSP_MODO` (D7 y D8) es el único interruptor y se lee al importar `settings.py`, así que cada
valor se prueba en un proceso hijo, como en `test_seguridad_produccion.py`. Sin definir,
bloquea. Solo el texto exacto `observar` pasa a anotar sin bloquear y solo `apagar` quita las
cabeceras; cualquier otro valor bloquea y nunca detiene el arranque. Las pruebas que usan el
cliente suponen que el `.env` local no define `CSP_MODO`.
"""
import json
import os
import subprocess
import sys
from unittest import mock

from django.conf import settings
from django.core.management.utils import get_random_secret_key
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from .factorias import crear_cotizacion, crear_superusuario

CABECERA_OBSERVACION = 'Content-Security-Policy-Report-Only'
CABECERA_BLOQUEO = 'Content-Security-Policy'
MIDDLEWARE_CSP = 'django.middleware.csp.ContentSecurityPolicyMiddleware'
MIDDLEWARE_SEGURIDAD = 'django.middleware.security.SecurityMiddleware'

# Política de D9.
POLITICA_ESPERADA = {
    'default-src': ["'self'"],
    'script-src': ["'self'"],
    'style-src': ["'self'"],
    'img-src': ["'self'", 'data:'],
    'font-src': ["'self'"],
    'connect-src': ["'self'"],
    'object-src': ["'none'"],
    'base-uri': ["'self'"],
    'form-action': ["'self'"],
    'frame-ancestors': ["'none'"],
}
# Lo que abriría la puerta que la política cierra.
PERMISOS_PROHIBIDOS = ('unsafe-inline', 'unsafe-eval', 'unsafe-hashes', 'http:', 'https:', '*', 'nonce-', 'sha256-')

CODIGO_HIJO = (
    'import json; from django.conf import settings as s; s.INSTALLED_APPS; '
    'print(json.dumps({"CSP_MODO": s.CSP_MODO, "SECURE_CSP": s.SECURE_CSP, '
    '"SECURE_CSP_REPORT_ONLY": s.SECURE_CSP_REPORT_ONLY, '
    '"TIENE_CSP_OBSERVACION": hasattr(s, "CSP_OBSERVACION")}))'
)


def directivas(valor):
    """Convierte el texto de la cabecera en {directiva: [valores]}."""
    resultado = {}
    for parte in valor.split(';'):
        piezas = parte.split()
        if piezas:
            resultado[piezas[0]] = piezas[1:]
    return resultado


def cargar_configuracion(**variables):
    """Importa la configuración en un proceso hijo con esas variables de entorno.

    `CSP_MODO` y `CSP_OBSERVACION` no se heredan: cada caso dice cuáles quiere.
    """
    entorno = os.environ.copy()
    entorno.pop('CSP_MODO', None)
    entorno.pop('CSP_OBSERVACION', None)
    entorno.update({
        'DJANGO_SETTINGS_MODULE': 'PedidosApp.settings',
        'SEGURIDAD_PRODUCCION': 'False',
        'ALLOWED_HOSTS': 'localhost,127.0.0.1',
        'SECRET_KEY': get_random_secret_key(),
    })
    entorno.update(variables)
    return subprocess.run(
        [sys.executable, '-c', CODIGO_HIJO], cwd=settings.BASE_DIR, env=entorno,
        capture_output=True, text=True, encoding='utf-8', timeout=60,
    )


def valores(**variables):
    resultado = cargar_configuracion(**variables)
    if resultado.returncode != 0:
        raise AssertionError(f'La configuración no cargó: {resultado.stderr[-600:]}')
    return json.loads(resultado.stdout.strip().splitlines()[-1])


class InterruptorTests(SimpleTestCase):
    """D7 y D8: un solo interruptor con tres estados."""

    def comprobar_que_bloquea(self, datos):
        self.assertEqual(datos['SECURE_CSP'], POLITICA_ESPERADA)
        self.assertEqual(datos['SECURE_CSP_REPORT_ONLY'], {})

    def test_sin_definir_bloquea(self):
        datos = valores()
        self.assertIsNone(datos['CSP_MODO'])
        self.comprobar_que_bloquea(datos)

    def test_observar_anota_sin_bloquear(self):
        datos = valores(CSP_MODO='observar')
        self.assertEqual(datos['SECURE_CSP'], {})
        self.assertEqual(datos['SECURE_CSP_REPORT_ONLY'], POLITICA_ESPERADA)

    def test_apagar_no_deja_ninguna_politica(self):
        datos = valores(CSP_MODO='apagar')
        self.assertEqual(datos['SECURE_CSP'], {})
        self.assertEqual(datos['SECURE_CSP_REPORT_ONLY'], {})

    def test_cualquier_otro_valor_bloquea_y_arranca(self):
        for valor in ('', 'Observar', 'OBSERVAR', ' observar', 'observar ', 'Apagar', 'apagado', 'False',
                      'bloquear', '0'):
            with self.subTest(valor=valor):
                resultado = cargar_configuracion(CSP_MODO=valor)
                self.assertEqual(resultado.returncode, 0, resultado.stderr[-600:])
                self.comprobar_que_bloquea(json.loads(resultado.stdout.strip().splitlines()[-1]))

    def test_la_variable_de_la_04_09_ya_no_hace_nada(self):
        datos = valores(CSP_OBSERVACION='False')
        self.assertFalse(datos['TIENE_CSP_OBSERVACION'])
        self.comprobar_que_bloquea(datos)


class PoliticaTests(SimpleTestCase):
    """D9 y D10: lo que la política no puede traer."""

    def test_la_suite_corre_bloqueando(self):
        self.assertEqual(settings.SECURE_CSP, POLITICA_ESPERADA)
        self.assertEqual(settings.SECURE_CSP_REPORT_ONLY, {})

    def test_sin_permisos_que_la_abran(self):
        for directiva, permitidos in settings.SECURE_CSP.items():
            for permitido in permitidos:
                for prohibido in PERMISOS_PROHIBIDOS:
                    with self.subTest(directiva=directiva, permitido=permitido, prohibido=prohibido):
                        self.assertNotIn(prohibido, permitido)

    def test_las_imagenes_data_siguen_permitidas(self):
        # Sin `data:` se pierden las flechas de los selectores y las marcas de las casillas.
        self.assertIn('data:', settings.SECURE_CSP['img-src'])

    def test_sin_reportes_ni_upgrade(self):
        for directiva in ('report-uri', 'report-to', 'upgrade-insecure-requests'):
            self.assertNotIn(directiva, settings.SECURE_CSP)


class CabeceraTests(TestCase):
    """La cabecera que bloquea llega en páginas públicas, autenticadas, de error y en el PDF."""

    def setUp(self):
        self.usuario = crear_superusuario()

    def comprobar(self, respuesta, estado=200):
        self.assertEqual(respuesta.status_code, estado)
        self.assertIn(CABECERA_BLOQUEO, respuesta.headers)
        self.assertEqual(directivas(respuesta.headers[CABECERA_BLOQUEO]), POLITICA_ESPERADA)
        self.assertNotIn(CABECERA_OBSERVACION, respuesta.headers)

    def test_acceso_publico(self):
        self.comprobar(self.client.get('/accounts/login/'))

    def test_panel_autenticado(self):
        self.client.force_login(self.usuario)
        self.comprobar(self.client.get('/'))

    def test_pagina_404(self):
        self.client.force_login(self.usuario)
        self.comprobar(self.client.get('/ruta-que-no-existe-0808/'), estado=404)

    def test_pagina_500(self):
        self.client.force_login(self.usuario)
        self.client.raise_request_exception = False
        with mock.patch('pedidos.views.cotizaciones.render', side_effect=RuntimeError('falla de prueba')), \
                self.assertLogs('django.request', level='ERROR'):
            respuesta = self.client.get(reverse('lista_cotizaciones'))
        self.comprobar(respuesta, estado=500)

    def test_admin(self):
        self.comprobar(self.client.get('/acceso-manzagrafica-admin/login/'))

    def test_pdf_de_cotizacion(self):
        # D11: sin excepción para la vista del PDF mientras no se demuestre que la necesita.
        self.client.force_login(self.usuario)
        respuesta = self.client.get(reverse('exportar_cotizacion_pdf', args=[crear_cotizacion().pk]))
        self.assertEqual(respuesta.headers['Content-Type'], 'application/pdf')
        self.comprobar(respuesta)


class SinDuplicadosTests(TestCase):
    """`X-Frame-Options` se conserva junto a `frame-ancestors` (D9)."""

    def test_x_frame_options_sigue_en_deny(self):
        respuesta = self.client.get('/accounts/login/')
        self.assertEqual(respuesta.headers.get('X-Frame-Options'), 'DENY')


class OrdenMiddlewareTests(SimpleTestCase):
    """El middleware está una sola vez, justo después de SecurityMiddleware."""

    def test_una_vez_y_despues_de_security(self):
        self.assertEqual(settings.MIDDLEWARE.count(MIDDLEWARE_CSP), 1)
        posicion = settings.MIDDLEWARE.index(MIDDLEWARE_CSP)
        self.assertEqual(settings.MIDDLEWARE[posicion - 1], MIDDLEWARE_SEGURIDAD)


class OtrosModosEnRespuestaTests(TestCase):
    """Lo que ve el navegador con lo que dejan `observar` y `apagar`."""

    @override_settings(SECURE_CSP={}, SECURE_CSP_REPORT_ONLY=POLITICA_ESPERADA)
    def test_observar_solo_manda_la_de_observacion(self):
        respuesta = self.client.get('/accounts/login/')
        self.assertIn(CABECERA_OBSERVACION, respuesta.headers)
        self.assertNotIn(CABECERA_BLOQUEO, respuesta.headers)

    @override_settings(SECURE_CSP={}, SECURE_CSP_REPORT_ONLY={})
    def test_apagar_no_manda_ninguna(self):
        respuesta = self.client.get('/accounts/login/')
        self.assertNotIn(CABECERA_OBSERVACION, respuesta.headers)
        self.assertNotIn(CABECERA_BLOQUEO, respuesta.headers)
