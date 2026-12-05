"""Orden `medir_disco` (iteración 06-03, D2 y D5; RDA-027).

Muestra cuánto ocupan `backups/`, `media/` y `media/referencias/`, el porcentaje de la cuota de
512 MiB y, si hay base fija, el nivel; además, cómo repartiría la rotación los respaldos que hay
(vista previa: **no borra nada**). Es de solo lectura: no escribe en el disco ni en la base, no deja
eventos ni líneas de registro. La lógica vive en `pedidos.disco`.

No imprime nombres de imágenes ni rutas; de los respaldos solo imprime sus nombres, que son fechas.
"""
from django.core.management.base import BaseCommand

from pedidos import disco
from pedidos.disco import formatear_mib, formatear_numero

_MB = 1_000_000


def _tamano(uso):
    return (f'{formatear_mib(uso.bytes)} ({formatear_numero(uso.bytes / _MB, 1)} MB) '
            f'en {formatear_numero(uso.archivos)} archivo(s)')


class Command(BaseCommand):
    help = ('Mide el disco (solo lectura): backups/, media/ y media/referencias/, el porcentaje de '
            'la cuota de 512 MiB y la vista previa de la rotación de respaldos. No borra nada.')

    def handle(self, *args, **opciones):
        m = disco.medir_disco()
        escribir = self.stdout.write

        escribir(f'Medición del disco (solo lectura) · día de Chile {m.hoy:%d-%m-%Y}')
        escribir(f'Cuota del plan: {formatear_mib(m.cuota)} ({formatear_numero(m.cuota)} bytes).')
        escribir('Unidades: 1 MiB = 1.048.576 bytes. El panel de PythonAnywhere rotula «MB» pero cuenta en '
                 'MiB (medido el 2026-12-05). Las cifras en MB de 1.000.000 bytes van solo como referencia.')
        escribir('')
        escribir(f'  backups/: {_tamano(m.backups)}')
        escribir(f'  media/: {_tamano(m.media)}')
        escribir(f'    media/referencias/ (incluida en media/): {_tamano(m.referencias)}')
        escribir('  registros: no se miden. Los de PythonAnywhere están fuera de tu carpeta y no cuentan '
                 'contra la cuota (V2, medido el 2026-12-05); la aplicación no tiene registros propios.')
        escribir(f'Total medido: {formatear_mib(m.total_medido)} '
                 f'({formatear_numero(m.total_medido / _MB, 1)} MB; '
                 f'{formatear_numero(m.porcentaje_medido, 1)} % de la cuota). '
                 f'Exacto: {formatear_numero(m.total_medido)} bytes.')
        escribir('Es un piso: no incluye el código, el entorno ni la caché (los cubre la base fija, más '
                 'abajo). La base de datos MySQL no cuenta contra la cuota (V1, medido el 2026-12-05).')
        escribir('')

        if m.base_fija is None:
            escribir('Base fija: sin valor. Mientras no tenga valor no se calcula el nivel: un «normal» sería falso.')
        else:
            escribir(f'Base fija: {formatear_mib(m.base_fija)} (código, entorno y caché que esta orden no recorre; '
                     'es la de producción, así que fuera de producción el nivel es solo referencial).')
            escribir(f'Usado estimado: {formatear_mib(m.usado)} = {formatear_numero(m.porcentaje, 1)} % de la '
                     f'cuota (solo lo medido: {formatear_numero(m.porcentaje_medido, 1)} %).')
            if m.nivel is None:
                escribir('Nivel: no se calcula porque la medición quedó incompleta (el porcentaje de arriba '
                         'es un piso).')
            else:
                escribir(f'Nivel: {m.nivel} (amarillo desde {disco.UMBRAL_AMARILLO} %, '
                         f'rojo desde {disco.UMBRAL_ROJO} %).')

        if m.peso_base_mib is None:
            escribir('Tamaño de la base (informativo, no entra en el porcentaje): no disponible.')
        else:
            escribir(f'Tamaño de la base (informativo, no entra en el porcentaje): '
                     f'{formatear_numero(m.peso_base_mib, 1)} MiB.')
        escribir('')

        reparto = m.reparto
        solo_cajon_2 = [n for n in reparto.cajon_2 if n not in reparto.cajon_1]
        escribir('Reparto de backups/ (vista previa de la rotación; no borra nada):')
        escribir(f'  Cajón 1 (los 5 más recientes): {len(reparto.cajon_1)}')
        escribir(f'  Cajón 2 (protegidos por un corte, fuera del cajón 1): {len(solo_cajon_2)}')
        for nombre in solo_cajon_2:
            escribir(f'    · {nombre}')
        escribir(f'  Se borrarían: {len(reparto.a_borrar)}')
        for nombre in reparto.a_borrar:
            escribir(f'    · {nombre}')
        escribir(f'  Fuera de la rotación (no se cuentan ni se borran): {len(reparto.ignorados)}')
        escribir('')

        segundos = formatear_numero(m.segundos, 3)
        if m.completa:
            escribir(f'Tiempo de la medición: {segundos} s (completa).')
        else:
            escribir(f'Tiempo de la medición: {segundos} s. Medición INCOMPLETA: se cortó por el tope de '
                     'tiempo o no se pudo leer una carpeta; las cifras son aún más bajas que lo real.')
