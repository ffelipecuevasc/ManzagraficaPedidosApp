"""Orden de mantención diaria (RDA-009 y RDA-026; iteraciones 06-01 y 06-02).

El disparador habitual es la primera visita del día de Chile al panel. Esta orden ejecuta los
mismos tres pasos (métricas, purga de eventos y respaldo de los días 1 y 15) desde una consola,
sin esperar una visita: la lógica vive en `pedidos.mantencion` y no se repite aquí.

Inicio, fin y resultado de cada paso quedan en el registro (`server.log`), no en la tabla de
eventos: su inventario de tipos es cerrado y sumar uno es una migración (RDA-008). Con
`--forzar-respaldo` genera un respaldo aunque el corte ya esté cubierto (por ejemplo el día 0 de un
despliegue); las métricas y la purga siguen sus propias reglas.
"""
from django.core.management.base import BaseCommand, CommandError

from pedidos.mantencion import FALLIDO, ejecutar_mantencion


class Command(BaseCommand):
    help = ('Mantención diaria: métricas del día de Chile, purga de eventos antiguos y respaldo '
            'de los días 1 y 15. Cada paso es independiente.')

    def add_arguments(self, parser):
        parser.add_argument(
            '--forzar-respaldo', action='store_true',
            help='Genera un respaldo aunque el corte de los días 1 y 15 ya tenga uno.',
        )

    def handle(self, *args, **opciones):
        resultado = ejecutar_mantencion(forzar_respaldo=opciones['forzar_respaldo'])

        self.stdout.write(f'Mantención del día de Chile {resultado.dia:%d-%m-%Y}:')
        for paso in resultado.pasos.values():
            self.stdout.write(f'  {paso.nombre}: {paso.estado} ({paso.detalle}) en {paso.segundos:.2f} s.')
        cpu_de = 'con procesos hijos' if resultado.cpu_incluye_hijos else 'sin procesos hijos'
        self.stdout.write(f'Tiempo total: {resultado.segundos:.2f} s. CPU: {resultado.cpu:.2f} s ({cpu_de}).')

        fallidos = [paso.nombre for paso in resultado.pasos.values() if paso.estado == FALLIDO]
        if fallidos:
            # Sin el texto de la excepción: el detalle y la traza quedaron en server.log.
            raise CommandError(f'Fallaron estos pasos: {", ".join(fallidos)}. Revisa server.log.')
