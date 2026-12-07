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
        # 07-01: `pedidos.views` es un paquete. `importlib.reload` volvería a ejecutar solo su
        # `__init__.py` y dejaría los submódulos en caché, así que se quitan todos y se importan de
        # nuevo. Al terminar se restauran los originales: las URL y los parches de las demás pruebas
        # usan esos objetos, no los de esta importación.
        import pedidos
        import pedidos.views
        originales = {n: m for n, m in sys.modules.items() if n == 'pedidos.views' or n.startswith('pedidos.views.')}
        paquete_original = pedidos.views
        self.assertGreater(len(originales), 1, 'se esperaba el paquete con sus submódulos')

        def restaurar():
            for nombre in [n for n in sys.modules if n == 'pedidos.views' or n.startswith('pedidos.views.')]:
                del sys.modules[nombre]
            sys.modules.update(originales)
            pedidos.views = paquete_original

        self.addCleanup(restaurar)
        for nombre in originales:
            del sys.modules[nombre]
        sys.modules.pop('weasyprint', None)

        importlib.import_module('pedidos.views')

        self.assertIn('pedidos.views.cotizaciones', sys.modules)  # se cargó de verdad, no desde caché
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
