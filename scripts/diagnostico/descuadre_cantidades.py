"""Registros con el total descuadrado respecto de las cantidades (iteración 14-08, AUD-05-039). SOLO LECTURA.

Cuenta, por separado, pedidos (`valor_venta`) y cotizaciones (`valor_total`). No corrige nada.

Cada registro se recalcula con las cantidades guardadas, por línea y sumando:
    - S_nav: como lo hace la pantalla, `Math.round(cantidad * precio)` en coma flotante.
    - S_srv: como lo hace el servidor al abrir «Editar», `int(round(cantidad * precio))`.
y cae en la PRIMERA categoría que cumpla:
    1. Sin ítems: no hay líneas.
    2. Cuadra: total = S_srv.
    3. Medio peso: el total se arma eligiendo, línea por línea, uno de los dos redondeos (entre la
       suma de los menores y la de los mayores). Al editar, la pantalla mezcla los dos.
    4. Con IVA: total a no más de $2 de S_nav x 1,19.
    5. Compatible con decimales perdidos: el total cabe en el margen que dejan las cantidades
       guardadas (cantidad -/+ 0,005). Una línea «Unitario» con cantidad entera no tiene margen:
       suma su valor exacto. «Compatible» no significa «causado»: la cantidad original no se guardó.
    6. Sin explicar: lo demás.

Imprime solo conteos. Con `--ids` agrega los números de la categoría 5 (pedido, o folio de la
cotización) para revisarlos en la aplicación: no se copian a ningún documento. Nunca cliente,
teléfono, RUT, resumen ni montos.

Solo corre con la base `manzagrafica_replica` en el MySQL local: con cualquier otra, o en el
servidor, se niega antes de la primera consulta. Todo ocurre dentro de una transacción que siempre se
deshace. Sin dependencias nuevas.

Uso (PowerShell 7, desde la raíz del repositorio, con el .venv activo y Docker encendido):

    $env:DB_NAME = "manzagrafica_replica"
    python scripts/diagnostico/descuadre_cantidades.py
    Remove-Item Env:DB_NAME

Código de salida: 0 si contó; 1 si hubo un error de base de datos; 2 si no se ejecutó.
"""

import argparse
import math
import os
import re
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from consultas_por_pagina import (  # noqa: E402  (guardas y tabla de la 05-00)
    motivo_rechazo_replica, motivo_rechazo_servidor, tabla_md,
)

SIN_ITEMS, CUADRA, MEDIO_PESO, CON_IVA, DECIMALES_PERDIDOS, SIN_EXPLICAR = range(1, 7)
CATEGORIAS = {
    SIN_ITEMS: 'Sin ítems',
    CUADRA: 'Cuadra',
    MEDIO_PESO: 'Medio peso',
    CON_IVA: 'Con IVA',
    DECIMALES_PERDIDOS: 'Compatible con decimales perdidos',
    SIN_EXPLICAR: 'Sin explicar',
}
MARGEN_DE_CANTIDAD = Decimal('0.005')
FACTOR_IVA = Decimal('1.19')
TOLERANCIA_IVA = 2
RANGOS = ('hasta $2', 'de $3 a $100', 'más de $100')

NOTA_DE_CONVERSION = 'Abono inicial por conversión'
PEDIDO_EN_EL_RESUMEN = re.compile(r'en el pedido #(\d+)')


# ----------------------------------------------------------------------------------------
# Funciones puras (sin base de datos).
# ----------------------------------------------------------------------------------------

def redondeo_js(x):
    """`Math.round` de JavaScript sobre un `float`: al entero más cercano y la mitad hacia arriba.

    No es `floor(x + 0.5)`: esa suma redondea y con 0.49999999999999994 daría 1.
    """
    piso = math.floor(x)
    return piso + 1 if x - piso >= 0.5 else piso


def subtotal_navegador(cantidad, precio):
    """El de `index.js`: producto en coma flotante (0.29 x 3450 da 1000, no 1001)."""
    return redondeo_js(float(cantidad) * precio)


def subtotal_servidor(cantidad, precio):
    """El de la precarga de «Editar» (`views/pedidos.py` y `views/cotizaciones.py`): mitad al par."""
    return int(round(cantidad * precio))


def lleva_margen(cantidad, unidad):
    """Una línea «Unitario» con cantidad entera no pudo perder decimales: la pantalla no los agrega."""
    return unidad != 'UNITARIO' or cantidad != cantidad.to_integral_value()


def limites(cantidad, precio, unidad):
    """(mínimo, máximo) que pudo sumar la línea en la pantalla antes de guardar la cantidad con dos decimales."""
    if not lleva_margen(cantidad, unidad):
        exacto = subtotal_navegador(cantidad, precio)
        return exacto, exacto
    extremos = (subtotal_navegador(cantidad - MARGEN_DE_CANTIDAD, precio),
                subtotal_navegador(cantidad + MARGEN_DE_CANTIDAD, precio))
    return min(extremos), max(extremos)


def clasificar(total, lineas):
    """Categoría (1 a 6) de un registro. `lineas`: lista de (cantidad `Decimal`, precio, unidad)."""
    if not lineas:
        return SIN_ITEMS
    navegador = [subtotal_navegador(c, p) for c, p, _ in lineas]
    servidor = [subtotal_servidor(c, p) for c, p, _ in lineas]
    if total == sum(servidor):
        return CUADRA
    # Las dos formas de redondear difieren a lo más en $1 por línea: todo entero entre ambas sumas se
    # puede armar eligiendo una por línea.
    if sum(map(min, navegador, servidor)) <= total <= sum(map(max, navegador, servidor)):
        return MEDIO_PESO
    if abs(total - sum(navegador) * FACTOR_IVA) <= TOLERANCIA_IVA:
        return CON_IVA
    # Si ninguna línea lleva margen, este intervalo es un solo valor que ya quedó en la categoría 2.
    minimos, maximos = zip(*(limites(*linea) for linea in lineas))
    if sum(minimos) <= total <= sum(maximos):
        return DECIMALES_PERDIDOS
    return SIN_EXPLICAR


def rango(diferencia):
    if diferencia <= 2:
        return RANGOS[0]
    return RANGOS[1] if diferencia <= 100 else RANGOS[2]


def evaluar(numero, total, lineas):
    """Fila de un registro: número, categoría y cuánto cambiaría el total al abrir «Editar» y guardar."""
    propuesto = sum(subtotal_servidor(c, p) for c, p, _ in lineas)
    return {
        'numero': numero,
        'categoria': clasificar(total, lineas),
        'propuesto': propuesto,
        'diferencia': abs(total - propuesto),
    }


# ----------------------------------------------------------------------------------------
# Consultas (solo lectura). Se leen únicamente columnas numéricas y la unidad del producto.
# ----------------------------------------------------------------------------------------

def _lineas_por_registro(modelo_item, campo):
    lineas = defaultdict(list)
    consulta = modelo_item.objects.order_by('pk').values_list(
        campo, 'cantidad', 'precio_unitario', 'producto__unidad')
    for registro, cantidad, precio, unidad in consulta:
        lineas[registro].append((cantidad, precio, unidad))
    return lineas


def consultar_pedidos():
    from django.db.models import Sum
    from pedidos.models import ItemPedido, Pago, Pedido, RegistroEvento

    lineas = _lineas_por_registro(ItemPedido, 'pedido_id')
    pagado = dict(Pago.objects.values_list('pedido_id').annotate(Sum('monto')).order_by())

    # Origen: solo se puede saber por el evento (se purga y no existe antes del 2026-10-25) o por la
    # nota del abono inicial de la conversión. Los conteos son un mínimo.
    de_conversion = set(Pago.objects.filter(nota__startswith=NOTA_DE_CONVERSION)
                        .values_list('pedido_id', flat=True))
    for resumen in (RegistroEvento.objects.filter(tipo='cotizacion_convertida')
                    .values_list('resumen', flat=True)):
        hallado = PEDIDO_EN_EL_RESUMEN.search(resumen)
        if hallado:
            de_conversion.add(int(hallado.group(1)))
    de_reabrir = set(RegistroEvento.objects.filter(tipo='pedido_duplicado', entidad='pedido')
                     .values_list('entidad_id', flat=True))

    filas = []
    for pk, total in Pedido.objects.order_by('pk').values_list('pk', 'valor_venta'):
        fila = evaluar(pk, total, lineas.get(pk, []))
        fila['tiene_pagos'] = pk in pagado
        fila['saldo_negativo'] = pagado.get(pk, 0) > fila['propuesto']
        fila['de_conversion'] = pk in de_conversion
        fila['de_reabrir'] = pk in de_reabrir
        filas.append(fila)
    return filas


def consultar_cotizaciones():
    from pedidos.models import Cotizacion, ItemCotizacion

    lineas = _lineas_por_registro(ItemCotizacion, 'cotizacion_id')
    return [evaluar(folio, total, lineas.get(pk, []))
            for pk, folio, total in Cotizacion.objects.order_by('folio')
            .values_list('pk', 'folio', 'valor_total')]


# ----------------------------------------------------------------------------------------
# Salida.
# ----------------------------------------------------------------------------------------

def _tabla(encabezados, filas, derecha):
    return '\n'.join(tabla_md(encabezados, filas, derecha=derecha))


def _informar(emitir, titulo, filas, con_pagos):
    conteo = Counter(f['categoria'] for f in filas)
    emitir(f'## {titulo}')
    emitir('')
    tabla = [[n, nombre, conteo[n]] for n, nombre in CATEGORIAS.items()]
    tabla.append(['', 'Total', len(filas)])
    emitir(_tabla(['N.º', 'Categoría', 'Registros'], tabla, (0, 2)))
    emitir('')

    compatibles = [f for f in filas if f['categoria'] == DECIMALES_PERDIDOS]
    emitir(f'### {titulo}: detalle de la categoría 5 ({len(compatibles)})')
    emitir('')
    if con_pagos:
        emitir(f"- Con pagos: {sum(f['tiene_pagos'] for f in compatibles)}")
        emitir('- Quedarían con saldo negativo al abrir «Editar» y guardar: '
               f"{sum(f['saldo_negativo'] for f in compatibles)}")
        emitir(f"- Vienen de una conversión de cotización (al menos): {sum(f['de_conversion'] for f in compatibles)}")
        emitir(f"- Vienen de «Reabrir» (al menos): {sum(f['de_reabrir'] for f in compatibles)}")
        emitir('')
    por_rango = Counter(rango(f['diferencia']) for f in compatibles)
    emitir(_tabla(['Cuánto cambiaría el total', 'Registros'], [[r, por_rango[r]] for r in RANGOS], (1,)))
    emitir('')


def _numeros(filas):
    hallados = [f"#{f['numero']}" for f in filas if f['categoria'] == DECIMALES_PERDIDOS]
    return ', '.join(hallados) or 'ninguno'


def ejecutar(emitir, con_ids=False):
    """Consulta dentro de una transacción que se deshace e imprime los conteos."""
    from django.db import connection, transaction

    with transaction.atomic():
        try:
            pedidos = consultar_pedidos()
            cotizaciones = consultar_cotizaciones()
        finally:
            transaction.set_rollback(True)   # nada se confirma

    emitir(f'# Total descuadrado respecto de las cantidades · base `{connection.settings_dict["NAME"]}`')
    emitir('')
    emitir('Solo lectura. Cada registro cuenta en la primera categoría que cumple. «Cuánto cambiaría el total» '
           'es la diferencia entre el total guardado y el que hoy propone «Editar».')
    emitir('')
    _informar(emitir, 'Pedidos', pedidos, con_pagos=True)
    _informar(emitir, 'Cotizaciones', cotizaciones, con_pagos=False)
    if con_ids:
        emitir('## Números de la categoría 5 (solo para revisarlos en la aplicación; no los copies a ningún '
               'documento)')
        emitir('')
        emitir(f'- Pedidos: {_numeros(pedidos)}')
        emitir(f'- Cotizaciones (folio): {_numeros(cotizaciones)}')
    return pedidos, cotizaciones


def crear_parser():
    parser = argparse.ArgumentParser(
        description='Totales descuadrados respecto de las cantidades (solo lectura, solo réplica).')
    parser.add_argument('--ids', action='store_true',
                        help='Muestra en pantalla los números de la categoría 5. No los copies a documentos.')
    return parser


def main(argv=None):
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    argumentos = crear_parser().parse_args(argv)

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
        ejecutar(print, argumentos.ids)
    except DatabaseError as error:
        print(f'No se pudo consultar: error de base de datos ({type(error).__name__}). '
              '¿Está encendido el MySQL local (docker compose up -d)?')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
