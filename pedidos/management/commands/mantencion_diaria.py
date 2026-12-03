"""Orden de mantención diaria (RDA-009; iteración 06-01, D2 = A).

El disparador habitual es la primera visita del día al panel (RDA-009, actualización
2026-12-03). Esta orden hace lo mismo y sirve para correrlo a mano desde una consola, sin
esperar una visita. En la 06-01 tiene un solo paso, las métricas de `HistorialBD`.

Inicio y fin quedan en el registro (`server.log`), no en la tabla de eventos: su inventario de
tipos es cerrado y sumar uno es una migración (RDA-008).
"""
import logging
import time

from django.core.management.base import BaseCommand
from django.utils import timezone

from pedidos.utils import registrar_metricas_diarias

logger = logging.getLogger('pedidos.mantencion')


class Command(BaseCommand):
    help = 'Mantención diaria: registra las métricas del día de Chile (una fila por día).'

    def handle(self, *args, **opciones):
        cpu_inicial = time.process_time()
        logger.info('mantencion_diaria: inicio (día de Chile %s)', timezone.localdate().isoformat())

        creada = registrar_metricas_diarias()
        resultado = 'fila creada' if creada else 'ya existía la fila del día'

        cpu = time.process_time() - cpu_inicial
        logger.info('mantencion_diaria: fin; métricas: %s; CPU %.2f s', resultado, cpu)
        self.stdout.write(f'Métricas: {resultado}. CPU: {cpu:.2f} s.')
