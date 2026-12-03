"""Limpieza de filas duplicadas de `HistorialBD` (iteración 06-01, AUD-01-006; D4 = A).

Conserva la **primera** fila de cada día de Chile y borra las demás. Por defecto es un
**ensayo**: solo cuenta. Con `--ejecutar` borra dentro de una transacción; si algo falla, no se
borra nada. Solo registra conteos (la tabla es técnica: no tiene datos de clientes).

Antes del modo real en producción: respaldo descargado y verificado (docs/operacion/respaldo.md)
y ensayo previo en la réplica.
"""
import logging
from collections import defaultdict

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from pedidos.models import HistorialBD

logger = logging.getLogger('pedidos.mantencion')


def filas_sobrantes():
    """Ids a borrar: todas las filas de cada día de Chile salvo la primera (por instante y id)."""
    por_dia = defaultdict(list)
    for pk, momento in HistorialBD.objects.order_by('fecha_registro', 'pk').values_list(
            'pk', 'fecha_registro'):
        por_dia[timezone.localdate(momento)].append(pk)
    sobrantes = [pk for ids in por_dia.values() for pk in ids[1:]]
    return len(por_dia), sobrantes


def verificar_resultado(dias_esperados):
    """Comprueba, dentro de la transacción, que quedó exactamente una fila por día."""
    dias, sobrantes = filas_sobrantes()
    if sobrantes or dias != dias_esperados:
        raise CommandError(
            f'Resultado inesperado: {dias} días y {len(sobrantes)} sobrantes; se deshace todo.')


class Command(BaseCommand):
    help = 'Borra las filas duplicadas de HistorialBD (una por día de Chile). Ensayo por defecto.'

    def add_arguments(self, parser):
        parser.add_argument('--ejecutar', action='store_true',
                            help='Borra de verdad. Sin esta opción solo cuenta (ensayo).')

    def handle(self, *args, **opciones):
        total = HistorialBD.objects.count()
        dias, sobrantes = filas_sobrantes()
        modo = 'REAL' if opciones['ejecutar'] else 'ENSAYO'
        resumen = f'filas: {total}; días de Chile: {dias}; sobrantes: {len(sobrantes)}'
        logger.info('limpiar_historial_bd %s: %s', modo, resumen)
        self.stdout.write(f'{modo} · {resumen}')

        if not opciones['ejecutar']:
            self.stdout.write('Ensayo: no se borró nada. Para borrar, agrega --ejecutar.')
            return

        # La captura va fuera del bloque atómico (regla 3): una excepción deshace todo.
        with transaction.atomic():
            borradas, _ = HistorialBD.objects.filter(pk__in=sobrantes).delete()
            verificar_resultado(dias)
        restantes = HistorialBD.objects.count()
        logger.info('limpiar_historial_bd REAL: borradas %s; quedan %s', borradas, restantes)
        self.stdout.write(f'Borradas: {borradas}. Quedan: {restantes} (una por día de Chile).')
