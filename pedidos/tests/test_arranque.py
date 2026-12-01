"""Arranque liviano: las bibliotecas pesadas no se importan al cargar las vistas (00-06).

Y la línea `aplicacion_lista` que mide la carga en cada arranque (05-01).
"""
import importlib
import logging
import re
import sys
from unittest import mock

from django.apps import apps
from django.test import TestCase


class CargaDiferidaWeasyprintTests(TestCase):
    def test_vistas_no_importan_weasyprint_al_cargar(self):
        import pedidos.views
        sys.modules.pop('weasyprint', None)
        importlib.reload(pedidos.views)
        self.assertNotIn('weasyprint', sys.modules)


# Solo el texto fijo y un número: sin usuario, ruta ni ningún otro dato.
LINEA_APLICACION_LISTA = re.compile(r'^aplicacion_lista segundos=(\d+\.\d{2})$')


class LineaAplicacionListaTests(TestCase):
    """05-01: `PedidosConfig.ready()` deja una sola línea INFO con los segundos de carga."""

    def _ejecutar_ready(self):
        config = apps.get_app_config('pedidos')
        # ready() no puede consultar la base: fallaría en un arranque con la base caída.
        with self.assertLogs('pedidos', level='INFO') as registro, self.assertNumQueries(0):
            config.ready()
        return [r for r in registro.records if 'aplicacion_lista' in r.getMessage()]

    def test_el_inicio_se_toma_al_importar_el_paquete(self):
        import pedidos
        self.assertIsInstance(pedidos.INICIO_CARGA, float)

    def test_ready_emite_una_sola_linea_info_con_segundos(self):
        lineas = self._ejecutar_ready()
        self.assertEqual(len(lineas), 1)
        linea = lineas[0]
        self.assertEqual(linea.levelno, logging.INFO)
        self.assertEqual(linea.name, 'pedidos.apps')
        coincidencia = LINEA_APLICACION_LISTA.match(linea.getMessage())
        self.assertIsNotNone(coincidencia, linea.getMessage())
        self.assertGreaterEqual(float(coincidencia.group(1)), 0)
        # Fuera de una petición: el filtro de contexto la dejará con metodo=-, ruta=- y usuario=-.
        self.assertFalse(hasattr(linea, 'request'))

    def test_si_el_calculo_falla_se_registra_y_el_arranque_sigue(self):
        with mock.patch('pedidos.INICIO_CARGA', None):
            lineas = self._ejecutar_ready()  # no levanta excepción
        self.assertEqual(len(lineas), 1)
        self.assertEqual(lineas[0].levelno, logging.WARNING)
        self.assertEqual(lineas[0].getMessage(), 'aplicacion_lista sin_cifra error=TypeError')

    def test_la_linea_no_se_repite_en_cada_peticion(self):
        with self.assertLogs('pedidos', level='INFO') as registro:
            self.client.get('/accounts/login/')
            self.client.get('/accounts/login/')
            logging.getLogger('pedidos').info('fin de la prueba')  # assertLogs exige al menos una línea
        self.assertEqual([r for r in registro.records if 'aplicacion_lista' in r.getMessage()], [])
