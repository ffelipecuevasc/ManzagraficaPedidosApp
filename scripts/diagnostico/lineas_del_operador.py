"""Líneas guardadas que la validación del operador tocaría (iteración 09-01, día 0). SOLO LECTURA.

Cuenta por separado las líneas de pedidos y de cotizaciones, y cuántos registros las tienen:

- Precio negativo: el operador no podrá volver a guardar ese registro (P2).
- Cantidad 0 o negativa: lo mismo (P1).
- Subtotal que cambia con D7 (`Decimal`, mitades hacia arriba) respecto de:
    - la pantalla de hoy: `Math.round(cantidad * precio)` en coma flotante;
    - lo que hoy propone «Editar»: `int(round(cantidad * precio))`, mitad al par.

Imprime solo conteos: nunca cliente, teléfono, RUT, resumen, producto, montos ni números de registro.

Solo corre con la base `manzagrafica_replica` en el MySQL local: con cualquier otra, o en el
servidor, se niega antes de la primera consulta. Todo ocurre dentro de una transacción que siempre se
deshace. Sin dependencias nuevas.

Uso (PowerShell 7, desde la raíz del repositorio, con el .venv activo y Docker encendido):

    $env:DB_NAME = "manzagrafica_replica"
    python scripts/diagnostico/lineas_del_operador.py
    Remove-Item Env:DB_NAME

Código de salida: 0 si contó; 1 si hubo un error de base de datos; 2 si no se ejecutó.
"""

import argparse
import os
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from consultas_por_pagina import (  # noqa: E402  (guardas y tabla de la 05-00)
    motivo_rechazo_replica, motivo_rechazo_servidor, tabla_md,
)
from descuadre_cantidades import subtotal_navegador, subtotal_servidor  # noqa: E402  (los dos de hoy)


# ----------------------------------------------------------------------------------------
# Funciones puras (sin base de datos).
# ----------------------------------------------------------------------------------------

def subtotal_d7(cantidad, precio):
    """El de D7: `Decimal`, mitades hacia arriba. Con valores no negativos, es la cuenta con enteros."""
    return int((cantidad * precio).quantize(Decimal('1'), rounding=ROUND_HALF_UP))


def cambia_en_pantalla(cantidad, precio):
    return subtotal_navegador(cantidad, precio) != subtotal_d7(cantidad, precio)


def cambia_al_editar(cantidad, precio):
    return subtotal_servidor(cantidad, precio) != subtotal_d7(cantidad, precio)


CONDICIONES = (
    ('Precio negativo', lambda cantidad, precio: precio < 0),
    ('Cantidad 0 o negativa', lambda cantidad, precio: cantidad <= 0),
    ('Cambia respecto de la pantalla de hoy', cambia_en_pantalla),
    ('Cambia respecto de lo que propone «Editar»', cambia_al_editar),
    ('Cambia respecto de cualquiera de las dos',
     lambda cantidad, precio: cambia_en_pantalla(cantidad, precio) or cambia_al_editar(cantidad, precio)),
)


def contar(lineas):
    """`lineas`: iterable de (registro, cantidad `Decimal`, precio). Devuelve [(nombre, líneas, registros)]."""
    lineas = list(lineas)
    filas = [('Todas las líneas', len(lineas), len({registro for registro, _, _ in lineas}))]
    for nombre, cumple in CONDICIONES:
        halladas = [registro for registro, cantidad, precio in lineas if cumple(cantidad, precio)]
        filas.append((nombre, len(halladas), len(set(halladas))))
    return filas


# ----------------------------------------------------------------------------------------
# Consultas (solo lectura). Se leen únicamente el registro, la cantidad y el precio.
# ----------------------------------------------------------------------------------------

def ejecutar(emitir):
    """Consulta dentro de una transacción que se deshace e imprime los conteos."""
    from django.db import connection, transaction
    from pedidos.models import ItemCotizacion, ItemPedido

    with transaction.atomic():
        try:
            pedidos = contar(ItemPedido.objects.values_list('pedido_id', 'cantidad', 'precio_unitario'))
            cotizaciones = contar(ItemCotizacion.objects.values_list('cotizacion_id', 'cantidad',
                                                                     'precio_unitario'))
        finally:
            transaction.set_rollback(True)   # nada se confirma

    emitir(f'# Líneas que la validación del operador tocaría · base `{connection.settings_dict["NAME"]}`')
    emitir('')
    emitir('Solo lectura. «Registros» es cuántos tienen al menos una línea en esa condición. Una línea puede '
           'estar en más de una fila.')
    for titulo, filas in (('Pedidos', pedidos), ('Cotizaciones', cotizaciones)):
        emitir('')
        emitir(f'## {titulo}')
        emitir('')
        emitir('\n'.join(tabla_md(['Condición', 'Líneas', 'Registros'], filas, derecha=(1, 2))))
    return pedidos, cotizaciones


def main(argv=None):
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    argparse.ArgumentParser(
        description='Líneas que la validación del operador tocaría (solo lectura, solo réplica).'
    ).parse_args(argv)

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
        ejecutar(print)
    except DatabaseError as error:
        print(f'No se pudo consultar: error de base de datos ({type(error).__name__}). '
              '¿Está encendido el MySQL local (docker compose up -d)?')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
