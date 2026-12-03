"""Conciliación de abonos perdidos (iteración 14-07, AUD-05-037). SOLO LECTURA.

Lista los pedidos TERMINADO o ENTREGADO cuyo saldo es mayor que 0, y los pedidos activos con
saldo que se editaron después de su último pago, para que el dueño los contraste con sus
comprobantes. No corrige nada: los pagos que falten se registran por la
interfaz normal («Ingresar Pago»), con la fecha real y la nota «Regularización de diciembre
de 2026». Nunca con un script ni con el admin.

Criterio (decisiones D1 a D5 del 2026-12-03):
    - Universo: saldo > 0 y, además, una de dos:
        * estado TERMINADO o ENTREGADO (marcas A y B), o
        * estado activo (PENDIENTE o EN_PROCESO; todo estado que no sea TERMINADO ni ENTREGADO)
          con edición posterior al último pago o con edición y sin pagos (siempre marca A, D5 = B).
          Un activo sin edición posterior no entra: es deuda normal en curso.
      El saldo es el valor de venta menos la suma de los pagos, calculada con `annotate` y
      `Coalesce`. No lee `estado_pago`. El modelo no tiene estados cancelados ni anulados.
    - Marca A (más sospechosa): tiene un evento `pedido_modificado` posterior a su último pago,
      o no tiene pagos y sí tiene edición.
    - Marca B (sin evidencia): saldo mayor que 0 sin edición posterior registrada.
    - Cobertura: el evento `pedido_modificado` existe desde el 2026-10-25 y se purga a los
      365 días; antes de eso solo puede salir la marca B. La salida lo informa.

Por pedido imprime solo: id, estado, valor de venta, total pagado, saldo, fecha de solicitud, fecha
del último pago, fecha de la última edición y marca. Nunca cliente, teléfono, RUT ni notas.

Solo corre con la base `manzagrafica_replica` en el MySQL local: con cualquier otra se niega
antes de la primera consulta. Todo ocurre dentro de una transacción que siempre se deshace.
`--csv RUTA` guarda la misma lista en CSV, solo fuera del repositorio (tiene datos reales).
Sin dependencias nuevas.

Uso (PowerShell 7, desde la raíz del repositorio, con el .venv activo y Docker encendido):

    $env:DB_NAME = "manzagrafica_replica"
    python scripts/diagnostico/abonos_perdidos.py --csv "$HOME\\Documents\\abonos-perdidos.csv"
    Remove-Item Env:DB_NAME

Código de salida: 0 si listó; 1 si hubo un error de base de datos; 2 si no se ejecutó.
"""

import argparse
import csv
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from consultas_por_pagina import (  # noqa: E402  (guardas y tabla de la 05-00)
    motivo_rechazo_replica, motivo_rechazo_servidor, tabla_md,
)

ESTADOS_FINALES = ('TERMINADO', 'ENTREGADO')   # el resto (PENDIENTE, EN_PROCESO) es activo
TIPO_EDICION = 'pedido_modificado'
INICIO_EVENTO = '2026-10-25'   # dato del encargo (bitacora-01-01), no verificado contra la base
COLUMNAS = ['pedido', 'estado', 'valor_venta', 'total_pagado', 'saldo', 'fecha_solicitud',
            'ultimo_pago', 'ultima_edicion', 'marca']


# ----------------------------------------------------------------------------------------
# Funciones puras (sin base de datos).
# ----------------------------------------------------------------------------------------

def marca(ultimo_pago, ultima_edicion):
    """'A' si hubo edición posterior al último pago (o edición sin pagos); 'B' en otro caso."""
    if ultima_edicion is None:
        return 'B'
    if ultimo_pago is None or ultima_edicion > ultimo_pago:
        return 'A'
    return 'B'


def entra(estado, saldo, marca_pedido):
    """Final con saldo: siempre. Activo con saldo: solo con marca A (edición posterior al último pago)."""
    if saldo <= 0:
        return False
    return estado in ESTADOS_FINALES or marca_pedido == 'A'


def ruta_csv_permitida(texto):
    """Devuelve (ruta, None) si `--csv` es válida, o (None, motivo) si no lo es."""
    ruta = Path(texto)
    if not ruta.is_absolute():
        ruta = Path.cwd() / ruta
    ruta = ruta.resolve()
    raiz = RAIZ.resolve()
    if ruta == raiz or raiz in ruta.parents:
        return None, ('--csv no puede quedar dentro del repositorio: la lista tiene datos reales. '
                      'Guárdala fuera, junto a los respaldos.')
    if not ruta.parent.is_dir():
        return None, 'La carpeta de --csv no existe.'
    return ruta, None


def fecha(valor):
    """Fecha en hora de Chile (dd-mm-aaaa) o '-' si no hay."""
    if valor is None:
        return '-'
    from django.utils import timezone
    return timezone.localtime(valor).strftime('%d-%m-%Y')


def pesos(monto):
    return '$' + f'{int(monto):,}'.replace(',', '.')


# ----------------------------------------------------------------------------------------
# Consulta (solo lectura).
# ----------------------------------------------------------------------------------------

def consultar():
    """Filas del universo, marca A primero. Cada fila es un diccionario sin datos personales."""
    from django.db.models import F, IntegerField, Max, OuterRef, Subquery, Sum, Value
    from django.db.models.functions import Coalesce
    from pedidos.models import Pedido, RegistroEvento

    ultima_edicion = (RegistroEvento.objects
                      .filter(tipo=TIPO_EDICION, entidad='pedido', entidad_id=OuterRef('pk'))
                      .order_by('-momento').values('momento')[:1])
    # Todos los estados: el filtro fino (activos solo con marca A) lo hace `entra`, en Python.
    pedidos = (Pedido.objects
               .annotate(total_pagado=Coalesce(Sum('pagos__monto'), Value(0), output_field=IntegerField()),
                         ultimo_pago=Max('pagos__fecha'),
                         ultima_edicion=Subquery(ultima_edicion))
               .filter(total_pagado__lt=F('valor_venta'))
               .order_by('pk')
               .values('pk', 'estado', 'valor_venta', 'total_pagado', 'fecha_solicitud',
                       'ultimo_pago', 'ultima_edicion'))
    filas = []
    for p in pedidos:
        saldo = int(p['valor_venta']) - int(p['total_pagado'])
        marca_pedido = marca(p['ultimo_pago'], p['ultima_edicion'])
        if not entra(p['estado'], saldo, marca_pedido):
            continue
        filas.append({
            'pedido': p['pk'],
            'estado': p['estado'],
            'valor_venta': int(p['valor_venta']),
            'total_pagado': int(p['total_pagado']),
            'saldo': saldo,
            'fecha_solicitud': p['fecha_solicitud'],
            'ultimo_pago': p['ultimo_pago'],
            'ultima_edicion': p['ultima_edicion'],
            'marca': marca_pedido,
        })
    filas.sort(key=lambda f: (f['marca'], f['pedido']))
    return filas


def primer_evento_edicion():
    from django.db.models import Min
    from pedidos.models import RegistroEvento
    return RegistroEvento.objects.filter(tipo=TIPO_EDICION).aggregate(m=Min('momento'))['m']


def ejecutar(emitir, ruta_csv=None):
    """Consulta dentro de una transacción que se deshace, imprime la tabla y, si se pide, el CSV."""
    from django.db import connection, transaction
    from pedidos.eventos import RETENCION_EVENTOS_DIAS

    with transaction.atomic():
        try:
            filas = consultar()
            primero = primer_evento_edicion()
        finally:
            transaction.set_rollback(True)   # nada se confirma

    emitir(f'# Abonos posiblemente perdidos · base `{connection.settings_dict["NAME"]}`')
    emitir('Pedidos TERMINADO o ENTREGADO con saldo mayor que 0, y pedidos activos (PENDIENTE o '
           'EN_PROCESO) con saldo y edición posterior a su último pago. Marca A: editado después de su '
           'último pago (o editado sin pagos). Marca B: sin edición posterior registrada (solo terminados '
           'o entregados).')
    emitir(f'Cobertura: el evento `{TIPO_EDICION}` existe desde el {INICIO_EVENTO} (dato del encargo) '
           f'y se conserva {RETENCION_EVENTOS_DIAS} días. Primer evento hallado en esta base: '
           f'{fecha(primero) if primero else "ninguno"}. Antes de esa fecha solo puede salir la marca B.')
    emitir('')
    tabla = [[f['pedido'], f['estado'], pesos(f['valor_venta']), pesos(f['total_pagado']),
              pesos(f['saldo']), fecha(f['fecha_solicitud']), fecha(f['ultimo_pago']),
              fecha(f['ultima_edicion']), f['marca']] for f in filas]
    emitir('\n'.join(tabla_md(['Pedido', 'Estado', 'Valor venta', 'Pagado', 'Saldo', 'Solicitud',
                               'Último pago', 'Última edición', 'Marca'], tabla, derecha=(0, 2, 3, 4))))
    emitir('')
    resumen = []
    for m in ('A', 'B'):
        del_grupo = [f for f in filas if f['marca'] == m]
        resumen.append([m, len(del_grupo), pesos(sum(f['saldo'] for f in del_grupo))])
    resumen.append(['Total', len(filas), pesos(sum(f['saldo'] for f in filas))])
    emitir('\n'.join(tabla_md(['Marca', 'Pedidos', 'Suma de saldos'], resumen, derecha=(1, 2))))

    if ruta_csv is not None:
        with open(ruta_csv, 'w', newline='', encoding='utf-8-sig') as archivo:
            escritor = csv.writer(archivo, delimiter=';')
            escritor.writerow(COLUMNAS)
            for f in filas:
                escritor.writerow([f['pedido'], f['estado'], f['valor_venta'], f['total_pagado'], f['saldo'],
                                   fecha(f['fecha_solicitud']), fecha(f['ultimo_pago']),
                                   fecha(f['ultima_edicion']), f['marca']])
        emitir('')
        emitir(f'CSV guardado fuera del repositorio ({len(filas)} filas).')
    return filas


def crear_parser():
    parser = argparse.ArgumentParser(description='Abonos posiblemente perdidos (solo lectura, solo réplica).')
    parser.add_argument('--csv', metavar='RUTA', help='Guarda la lista en CSV, fuera del repositorio.')
    return parser


def main(argv=None):
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    argumentos = crear_parser().parse_args(argv)

    ruta_csv = None
    if argumentos.csv:
        ruta_csv, motivo = ruta_csv_permitida(argumentos.csv)
        if motivo:
            print(f'NO SE EJECUTA: {motivo}')
            return 2

    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'PedidosApp.settings')
    import django
    from django.conf import settings
    from django.core.exceptions import ImproperlyConfigured
    from django.db import DatabaseError, connection
    try:
        django.setup()
        base = connection.settings_dict
    except ImproperlyConfigured as error:
        print(f'NO SE EJECUTA: la configuración de Django no está completa ({error}).')
        return 2

    motivo = (motivo_rechazo_servidor(base.get('HOST'), getattr(settings, 'DATABASE_URL', None))
              or motivo_rechazo_replica(base.get('NAME')))
    if motivo:
        print(f'NO SE EJECUTA: {motivo}')
        return 2

    try:
        ejecutar(print, ruta_csv)
    except DatabaseError as error:
        print(f'No se pudo consultar: error de base de datos ({type(error).__name__}). '
              '¿Está encendido el MySQL local (docker compose up -d)?')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
