import logging
import time

from django.apps import AppConfig

logger = logging.getLogger(__name__)


class PedidosConfig(AppConfig):
    name = "pedidos"

    def ready(self):
        from . import senales  # noqa: F401  (conecta las señales de acceso)
        self._registrar_carga()

    def _registrar_carga(self):
        """Iteración 05-01: una línea INFO con los segundos desde que se importó `pedidos`.

        Django llama a ready() una vez por proceso: en cada arranque del worker de uWSGI y
        también en cada orden de manage.py (check, migrate, test, runserver...). No consulta la
        base ni lee una petición, así que la línea no lleva datos personales. Si el cálculo
        falla, se registra y el arranque sigue (AGENTS.md, regla 8.4): una línea de diagnóstico
        nunca puede tumbar la aplicación. Detalle en docs/operacion/arranque-en-frio.md.
        """
        try:
            segundos = time.perf_counter() - getattr(self.module, 'INICIO_CARGA', None)
        except TypeError as error:  # INICIO_CARGA falta o no es un número
            logger.warning('aplicacion_lista sin_cifra error=%s', type(error).__name__)
            return
        logger.info('aplicacion_lista segundos=%.2f', segundos)
