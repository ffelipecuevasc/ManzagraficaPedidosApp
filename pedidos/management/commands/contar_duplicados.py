"""Orden `contar_duplicados` (iteración 06-04, bloque B; D2, P12 y P13).

Cuenta los pedidos duplicados históricos: mismo cliente, mismos ítems (producto y cantidad) y hasta 60 s
de diferencia entre consecutivos, con `fecha_solicitud` como instante. **Solo lee**: no borra, no escribe,
no deja eventos ni líneas de registro. La lógica vive en `pedidos.duplicados`.

La salida lleva conteos. No imprime nombres de clientes, resúmenes ni montos. Con `--ids` agrega, para
quien la corre, los números de pedido de cada grupo y la fecha del primero (hora de Chile): sirven para
buscarlos en la aplicación y llevarlos al cliente, que confirma caso por caso antes de borrar cualquier
cosa. Esos números se quedan en la consola: la evidencia lleva solo conteos.
"""
import time

from django.core.management.base import BaseCommand
from django.utils import timezone

from pedidos import duplicados
from pedidos.disco import formatear_numero


class Command(BaseCommand):
    help = ('Cuenta los pedidos duplicados históricos (mismo cliente, mismos ítems, hasta 60 s de '
            'diferencia). Solo lectura: no borra nada. Con --ids lista los números de pedido de cada grupo.')

    def add_arguments(self, parser):
        parser.add_argument('--ids', action='store_true', dest='ids',
                            help='Agrega los números de pedido y la fecha de cada grupo (sin nombres).')

    def handle(self, *args, **opciones):
        escribir = self.stdout.write
        numero = formatear_numero

        inicio = time.perf_counter()
        resultado = duplicados.buscar_duplicados()
        segundos = time.perf_counter() - inicio

        escribir('Duplicados históricos (solo lectura; no se borra nada)')
        escribir('Definición: mismo cliente, mismos ítems (producto y cantidad) y hasta 60 s de diferencia '
                 'entre pedidos consecutivos, con la fecha de solicitud como instante.')
        escribir(f'Pedidos revisados: {numero(resultado.pedidos_revisados)}')
        escribir(f'Grupos de duplicados: {numero(len(resultado.grupos))} · '
                 f'pedidos en grupos: {numero(resultado.pedidos_en_grupos)} · '
                 f'sobrantes: {numero(resultado.sobrantes)}')
        escribir(f'  de 2 pedidos: {numero(resultado.de_dos)} · de 3 o más: {numero(resultado.de_tres_o_mas)}')
        escribir(f'  diferencia máxima de hasta 5 s: {numero(resultado.hasta_5s)} · '
                 f'de más de 5 s y hasta 60 s: {numero(resultado.de_5_a_60s)}')
        escribir(f'  sin ítems (firma vacía, evidencia débil): {numero(resultado.sin_items)}')
        escribir(f'  con el mismo resumen: {numero(resultado.mismo_resumen)} · '
                 f'con el mismo valor de venta: {numero(resultado.mismo_valor)}')

        escribir('Por mes de Chile (el del primer pedido del grupo):')
        if resultado.por_mes:
            for mes, cantidad in resultado.por_mes.items():
                escribir(f'  {mes}: {numero(cantidad)}')
        else:
            escribir('  ninguno')

        if opciones['ids']:
            escribir('')
            escribir('Grupos (números de pedido y fecha del primero, hora de Chile; sin nombres):')
            for grupo in resultado.grupos:
                pedidos = ', '.join(f'#{pedido}' for pedido in grupo.pedidos)
                fecha = timezone.localtime(grupo.momento_inicial).strftime('%d-%m-%Y %H:%M:%S')
                diferencia = numero(grupo.diferencia_maxima.total_seconds(), 1)
                escribir(f'  · pedidos {pedidos} · {fecha} · diferencia máxima {diferencia} s')

        escribir('')
        escribir(f'Tiempo de la consulta: {numero(segundos, 3)} s.')
        escribir('Es un piso: los duplicados que ya se borraron no aparecen.')
