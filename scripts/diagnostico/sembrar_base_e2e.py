"""Siembra de la base inventada `manzagrafica_e2e` (iteración 08-01, paso 3; decisión D3).

Para qué sirve: la medición del navegador (08-01 y 08-09) y la revisión de pantallas con Playwright MCP
necesitan **los mismos datos cada vez**. «Nuevo pedido» pesa según cuántos clientes y productos existan
(cada cliente es una `<option>`), y Trabajo Semanal muestra todos los pedidos no terminados repartidos en
tres zonas según su fecha de entrega. Con una base casi vacía, la medición subestimaría justo esas pantallas.

Qué hace
--------
1. **Se niega a correr** salvo que la base sea `manzagrafica_e2e`, el servidor sea local y `DATABASE_URL`
   no esté definida. Lo comprueba dos veces, **antes de borrar nada**: primero con la configuración y
   después preguntándole al servidor qué base tiene realmente conectada (`SELECT DATABASE()`).
2. **Vacía las tablas de negocio y las vuelve a llenar**, todo dentro de una sola transacción: si algo
   falla a mitad de camino, la base queda como estaba. Las tablas de negocio son pagos, ítems de pedido,
   ítems de cotización, pedidos, cotizaciones, clientes y productos. **No toca usuarios** (tampoco al
   usuario de pruebas), sesiones, el registro de eventos ni el historial diario.
3. **Sin azar**: nombres con contador (`Cliente de Prueba N`), teléfonos `+56 9 0000 NNNN`, un RUT
   sintético, y todo reparto por turno. Dos corridas el mismo día dejan los mismos recuentos.
4. **Fechas relativas a hoy en hora de Chile** (`timezone.localdate()`): las zonas de Trabajo Semanal son
   siempre las mismas. Se siembra **el mismo día de la medición**; si la siembra y la medición quedan a uno
   y otro lado de la medianoche de Chile, las zonas se corren un día y hay que volver a sembrar.

Volumen (D3): 872 clientes, 55 productos, 5 pedidos críticos, 27 urgentes y 2 futuros (cifras de producción
dichas por el desarrollador el 2026-12-17) y 20 terminados, uno de ellos el de detalle (4 ítems y 2 pagos).
Desde la 15-06, además, 4 pedidos activos sin fecha de entrega, para la zona «Por Agendar» (la cantidad que
había en producción el 2026-11-28). La guardia G2 exige que el propio selector del tablero clasifique
exactamente 5, 27, 2 y 4.

Uso, desde la raíz del repositorio, con el MySQL local encendido (`docker compose up -d`) y la base ya
migrada. **Siempre con la base de pruebas explícita**:

    DATABASE_URL= DB_NAME=manzagrafica_e2e python scripts/diagnostico/sembrar_base_e2e.py

Código de salida: 0 si sembró; 1 si falló después de empezar (la transacción se deshace); 2 si se negó.
"""

import argparse
import os
import sys
from datetime import datetime, time, timedelta
from decimal import Decimal
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))

BASE_E2E = 'manzagrafica_e2e'
HOSTS_LOCALES = {'', '127.0.0.1', 'localhost'}

# Volumen (decisión D3 de la 08-01).
CLIENTES = 872
PRODUCTOS = 55
CRITICOS = 5
URGENTES = 27
FUTUROS = 2
TERMINADOS = 20
SIN_FECHA = 4       # activos sin fecha de entrega (15-06)

RESUMEN_DETALLE = 'Pedido sembrado de detalle'
ITEMS_DETALLE = 4
PAGOS_DETALLE = 2
RUT_SINTETICO = '12.345.678-5'    # el mismo RUT válido y ficticio que usan las factorías de pruebas
UNIDADES = ('UNITARIO', 'METRO_CUADRADO', 'METRO_LINEAL')


class ErrorDeSiembra(Exception):
    """La siembra no puede continuar (por ejemplo, la base conectada no es la de pruebas)."""


# ----------------------------------------------------------------------------------------
# Guardias (no usan la base)
# ----------------------------------------------------------------------------------------

def motivo_rechazo(nombre_base, host, database_url):
    """Por qué NO se puede sembrar con esta configuración (o None). Evita tocar datos reales por error."""
    if database_url:
        return ('DATABASE_URL está definida: podría apuntar a producción. '
                'Este script solo corre con la base local de Docker.')
    if not nombre_base:
        return f'Falta el nombre de la base. Define DB_NAME={BASE_E2E} solo en esta sesión de la consola.'
    if nombre_base != BASE_E2E:
        return (f'Este script solo siembra la base {BASE_E2E!r} y la base actual es {nombre_base!r}. '
                f'Define DB_NAME={BASE_E2E} solo en esta sesión de la consola, antes de correr el script.')
    if (host or '') not in HOSTS_LOCALES:
        return f'El servidor de base de datos ({host!r}) no es local. Solo se acepta 127.0.0.1 o localhost.'
    return None


def verificar_base_conectada():
    """Segunda barrera: le pregunta al servidor qué base tiene conectada, antes de borrar nada."""
    from django.db import connection

    if connection.vendor != 'mysql':
        raise ErrorDeSiembra(f'La base conectada no es MySQL ({connection.vendor}).')
    with connection.cursor() as cursor:
        cursor.execute('SELECT DATABASE()')
        nombre = cursor.fetchone()[0]
    if nombre != BASE_E2E:
        raise ErrorDeSiembra(f'La base conectada ({nombre!r}) no es {BASE_E2E!r}.')


# ----------------------------------------------------------------------------------------
# Siembra
# ----------------------------------------------------------------------------------------

def momento_chile(fecha, hora=12):
    """Instante consciente de la fecha dada, a esa hora, en la zona horaria del proyecto."""
    from django.utils import timezone
    return timezone.make_aware(datetime.combine(fecha, time(hora)))


def vaciar_tablas_de_negocio():
    """Borra, en un orden que respeta las relaciones protegidas, solo las tablas de negocio."""
    from pedidos.models import Cliente, Cotizacion, ItemCotizacion, ItemPedido, Pago, Pedido, Producto

    for modelo in (Pago, ItemPedido, ItemCotizacion, Pedido, Cotizacion, Cliente, Producto):
        modelo.objects.all().delete()


def crear_productos():
    from pedidos.models import Producto

    # `save()` calcula el IVA y el valor bruto, por eso no se usa `bulk_create`.
    return [
        Producto.objects.create(
            nombre=f'Producto de Prueba {i}', descripcion='Producto inventado para medir.',
            unidad=UNIDADES[i % len(UNIDADES)], valor_neto=1_000 * (5 + i % 20),
        )
        for i in range(1, PRODUCTOS + 1)
    ]


def crear_clientes():
    from pedidos.models import Cliente

    Cliente.objects.bulk_create([
        Cliente(nombre=f'Cliente de Prueba {i}', rut=RUT_SINTETICO, telefono=f'+56 9 0000 {i:04d}')
        for i in range(1, CLIENTES + 1)
    ])
    # En MySQL `bulk_create` no devuelve las claves: se vuelven a leer, en el orden de creación.
    return list(Cliente.objects.order_by('pk'))


def especificar_pedidos(hoy):
    """Lista, sin tocar la base, los pedidos a crear: `(fecha_entrega, estado, es_detalle)`.

    Reparto determinista: 5 críticos en cinco días distintos (de hoy − 5 a hoy − 1); 27 urgentes por turno
    en los ocho días de hoy a hoy + 7 (los tres primeros días reciben 4 y los otros cinco, 3: 27 = 3 × 4 +
    5 × 3); 2 futuros, a hoy + 8 y a hoy + 15; 20 terminados con entregas pasadas, que el tablero excluye.
    Al final, 4 activos sin fecha (15-06): van al final para que los demás pedidos queden como antes.
    """
    dias = (
        [-(CRITICOS - i) for i in range(CRITICOS)]
        + [i % 8 for i in range(URGENTES)]
        + [8, 15][:FUTUROS]
    )
    activos = [(hoy + timedelta(days=d), 'PENDIENTE' if i % 2 == 0 else 'EN_PROCESO', False)
               for i, d in enumerate(dias)]
    terminados = [(hoy - timedelta(days=10 + i), 'TERMINADO', i == 0) for i in range(TERMINADOS)]
    sin_fecha = [(None, 'PENDIENTE' if i % 2 == 0 else 'EN_PROCESO', False) for i in range(SIN_FECHA)]
    return activos + terminados + sin_fecha


def crear_pedidos(hoy, clientes, productos):
    """Crea los pedidos con sus ítems y pagos. Cada pedido queda coherente (valor, pagos y estado de pago)."""
    from pedidos.models import ItemPedido, Pago, Pedido
    from pedidos.services.pagos import actualizar_estado_pago_pedido

    for k, (entrega, estado, es_detalle) in enumerate(especificar_pedidos(hoy)):
        elegidos = [productos[k % len(productos)]]
        if es_detalle:
            elegidos = [productos[(k + 11 * j) % len(productos)] for j in range(ITEMS_DETALLE)]
        elif estado != 'TERMINADO' and k % 3 == 0:
            elegidos.append(productos[(k + 7) % len(productos)])
        lineas = [(p, Decimal(1 + (k + j) % 4), p.valor_bruto) for j, p in enumerate(elegidos)]
        valor = int(sum(cantidad * precio for _, cantidad, precio in lineas))

        pedido = Pedido.objects.create(
            cliente=clientes[(k * 13) % len(clientes)],
            resumen_pedido=RESUMEN_DETALLE if es_detalle else f'Pedido de prueba {k + 1}',
            detalles_pedido='<p>Detalle inventado para medir.</p>',
            fecha_solicitud=momento_chile(hoy - timedelta(days=20 + k % 40)),
            fecha_entrega=entrega, valor_venta=valor, estado=estado, prioridad=1 + k % 3,
        )
        ItemPedido.objects.bulk_create([
            ItemPedido(pedido=pedido, producto=p, cantidad=cantidad, precio_unitario=precio)
            for p, cantidad, precio in lineas
        ])

        if es_detalle:
            montos = [valor // 2, valor - valor // 2]               # dos pagos que suman el total
        elif estado == 'TERMINADO':
            montos = [valor]
        elif k % 3 == 0:
            montos = [valor * 2 // 5]                               # abono parcial
        else:
            montos = []
        Pago.objects.bulk_create([
            Pago(pedido=pedido, monto=monto, fecha=momento_chile(hoy - timedelta(days=1 + j)), metodo='EFECTIVO')
            for j, monto in enumerate(montos)
        ])
        actualizar_estado_pago_pedido(pedido)        # la misma regla de la aplicación: PAGADO, PARCIAL o PENDIENTE


def recuentos(hoy):
    """Cuenta lo que hay en la base. Las zonas salen del selector real del tablero, no de una copia de su regla."""
    from pedidos.models import Cliente, Cotizacion, ItemPedido, Pago, Pedido, Producto
    from pedidos.selectors.trabajo_semanal import tablero_semanal

    tablero = tablero_semanal(hoy)
    detalle = Pedido.objects.filter(resumen_pedido=RESUMEN_DETALLE).first()
    return {
        'fecha_base': hoy,
        'clientes': Cliente.objects.count(),
        'productos': Producto.objects.count(),
        'pedidos': Pedido.objects.count(),
        'items': ItemPedido.objects.count(),
        'pagos': Pago.objects.count(),
        'cotizaciones': Cotizacion.objects.count(),
        'activos': len(tablero.activos),
        'criticos': len(tablero.criticos),
        'urgentes': len(tablero.urgentes),
        'futuros': len(tablero.normales),
        'terminados': Pedido.objects.filter(estado='TERMINADO').count(),
        'sin_fecha': Pedido.objects.filter(fecha_entrega__isnull=True).count(),
        'items_detalle': detalle.items.count() if detalle else 0,
        'pagos_detalle': detalle.pagos.count() if detalle else 0,
    }


def sembrar(hoy):
    """Vacía las tablas de negocio y las vuelve a llenar para la fecha base `hoy`. Devuelve los recuentos.

    Todo ocurre en una sola transacción: ante cualquier error, la base queda como estaba. Esta función no
    comprueba qué base está conectada: eso lo hace `main` antes de llamarla.
    """
    from django.db import transaction

    with transaction.atomic():
        vaciar_tablas_de_negocio()
        productos = crear_productos()
        clientes = crear_clientes()
        crear_pedidos(hoy, clientes, productos)
        return recuentos(hoy)


# ----------------------------------------------------------------------------------------
# Programa principal
# ----------------------------------------------------------------------------------------

def informe(r):
    filas = [
        ('Fecha base (hoy en Chile)', r['fecha_base'].isoformat()),
        ('Clientes', r['clientes']), ('Productos', r['productos']),
        ('Pedidos', r['pedidos']), ('Ítems de pedido', r['items']), ('Pagos', r['pagos']),
        ('Cotizaciones', r['cotizaciones']),
        ('Trabajo Semanal · activos (no terminados)', r['activos']),
        ('Trabajo Semanal · críticos', r['criticos']), ('Trabajo Semanal · urgentes', r['urgentes']),
        ('Trabajo Semanal · futuros', r['futuros']),
        ('Pedidos terminados', r['terminados']), ('Pedidos sin fecha de entrega', r['sin_fecha']),
        ('Pedido de detalle · ítems', r['items_detalle']), ('Pedido de detalle · pagos', r['pagos_detalle']),
    ]
    print(f'Siembra de {BASE_E2E} lista. Recuentos:')
    for nombre, valor in filas:
        print(f'  {nombre}: {valor}')
    print(f'El pedido de detalle se identifica por su resumen: «{RESUMEN_DETALLE}».')


def crear_parser():
    return argparse.ArgumentParser(
        description=f'Siembra la base inventada {BASE_E2E} (iteración 08-01). Sin opciones: la base la fija '
                    f'DB_NAME={BASE_E2E} con DATABASE_URL vacía, y el script se niega a correr con cualquier otra.',
    )


def main(argv=None):
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')   # en Windows, para que salgan bien las tildes
    crear_parser().parse_args(argv)

    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'PedidosApp.settings')
    import django
    from django.conf import settings
    from django.core.exceptions import ImproperlyConfigured
    from django.db import DatabaseError, connection
    try:
        django.setup()
        # `settings_dict` es la configuración de la conexión; leerla no abre ninguna conexión.
        base = connection.settings_dict
    except ImproperlyConfigured as error:
        print(f'NO SE EJECUTA: la configuración de Django no está completa ({error}).')
        return 2

    # Primera barrera: antes de hacer cualquier consulta.
    motivo = motivo_rechazo(base.get('NAME'), base.get('HOST'), getattr(settings, 'DATABASE_URL', None))
    if motivo:
        print(f'NO SE EJECUTA: {motivo}')
        return 2

    from django.utils import timezone
    try:
        verificar_base_conectada()     # segunda barrera, todavía sin borrar nada
        resultado = sembrar(timezone.localdate())
    except ErrorDeSiembra as error:
        print(f'NO SE SIEMBRA: {error}')
        return 1
    except DatabaseError as error:
        print(f'No se pudo sembrar: error de base de datos ({type(error).__name__}); no se confirmó ningún cambio. '
              '¿Está encendido el MySQL local (docker compose up -d) y la base migrada?')
        return 1
    informe(resultado)
    return 0


if __name__ == '__main__':
    sys.exit(main())
