"""Consultas por pantalla (iteración 05-00, pasos 5 y 6).

MIDE, NO CORRIGE: cuenta cuántas consultas a la base hace cada pantalla importante y si ese
número crece con la cantidad de filas (el famoso «N+1»). No cambia vistas, plantillas ni
modelos: la 05-02 es la que corrige. Usa el cliente de pruebas de Django (`django.test.Client`)
y `CaptureQueriesContext`, así que no instala nada ni abre ningún puerto.

Pantallas medidas (siete; el admin queda fuera por «sin uso», decisión D8):
    detalle de pedido, listado de pedidos, trabajo semanal, panel, estadísticas de pagos,
    detalle de pago y formulario de pago.

Dos modos
---------
Modo fábrica (el de por defecto): crea una base de pruebas efímera (`test_manzagrafica`, la
misma que usa `manage.py test`), arma datos ficticios con las factorías de
`pedidos/tests/factorias.py`, mide con N = 10 y con 3N = 30 pedidos, y destruye la base al
terminar. Nunca toca una base real.

Modo --replica: mide sobre los datos reales de la réplica local. Solo corre si la base es
`manzagrafica_replica`; con cualquier otra se niega antes de hacer ninguna consulta. No crea
ni borra nada: todo ocurre dentro de una transacción que siempre se deshace (hasta la sesión
del inicio de sesión y el registro diario del panel). Solo imprime conteos, tiempos y rutas
normalizadas (`/N/`): nunca nombres, teléfonos, RUT, IP ni cadenas de consulta (AUD-04-003).

Uso, desde la raíz del repositorio, con el .venv activo y el MySQL local encendido
(`docker compose up -d`):

    python scripts/diagnostico/consultas_por_pagina.py
    python scripts/diagnostico/consultas_por_pagina.py --salida _planificacion/99_bitacora/epica-05-rendimiento/salida.txt

    # PowerShell, solo la réplica (tú la corres):
    $env:DB_NAME = "manzagrafica_replica"
    python scripts/diagnostico/consultas_por_pagina.py --replica
    Remove-Item Env:DB_NAME

Código de salida: 0 si midió todo; 1 si una pantalla no respondió 200 o faltaron datos;
2 si no se ejecutó (uso incorrecto, base que no corresponde o `--salida` no permitida).
"""

import argparse
import os
import re
import statistics
import sys
import time
from collections import Counter
from dataclasses import dataclass, field
from datetime import timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))

BASE_REPLICA = 'manzagrafica_replica'
HOSTS_LOCALES = {'', '127.0.0.1', 'localhost'}
# `--salida` solo puede escribir dentro de la carpeta de bitácoras (y nunca sobre un archivo que ya existe).
CARPETA_SALIDA = RAIZ / '_planificacion' / '99_bitacora'
N = 10          # volumen chico (decisión D4 de la 05-00)
FACTOR = 3      # volumen grande = 3N
LLAMADAS = 2    # cada pantalla se pide dos veces: la 1.ª y la 2.ª se informan por separado
REPETICIONES_REPLICA = 10
TIPOS = ('SELECT', 'INSERT', 'UPDATE', 'OTRAS')

# Cómo se reparten los pedidos «generales» del modo fábrica (se repiten en ciclo).
ESTADOS = ['TERMINADO', 'EN_PROCESO', 'TERMINADO', 'PENDIENTE', 'ENTREGADO']
DIAS_ENTREGA = [-3, 3, 20]          # atrasado, esta semana, más adelante


class ErrorDeMedicion(Exception):
    """Algo impidió medir (faltan datos, o una pantalla no respondió 200)."""


def sin_volcado_real():
    """Reemplaza el volcado de la mantención diaria mientras se mide (06-02).

    El panel (`/`) corre la mantención en la primera visita del día y, si el corte de los días 1 y
    15 está pendiente, generaría un respaldo real con `mysqldump`: un archivo en `backups/` y la
    rotación de los existentes, que ninguna transacción deshace. Medir no debe dejar eso.
    """
    from unittest import mock
    return mock.patch('pedidos.mantencion.generar_respaldo_mysql', return_value='respaldo_de_medicion.sql')


# ----------------------------------------------------------------------------------------
# Funciones puras (no usan Django ni la base): por eso se pueden probar sin base de datos.
# ----------------------------------------------------------------------------------------

def tipo_consulta(sql):
    """Clasifica una consulta por su primera palabra. Solo mira el tipo; el SQL no se guarda."""
    palabra = sql.lstrip().split(None, 1)[0].upper() if sql.strip() else ''
    return palabra if palabra in ('SELECT', 'INSERT', 'UPDATE') else 'OTRAS'


def normalizar_ruta(ruta):
    """Quita la cadena de consulta y cambia cada número por N: `/pagos/detalle/17/?x=1` -> `/pagos/detalle/N/`."""
    return re.sub(r'/\d+(?=/|$)', '/N', ruta.split('?', 1)[0])


def pendiente_por_fila(c_chico, c_grande, v_chico, v_grande):
    """Consultas que se suman por cada fila más. None si el volumen no cambió (no se puede calcular)."""
    if v_grande == v_chico:
        return None
    return (c_grande - c_chico) / (v_grande - v_chico)


def veredicto(c_chico, c_grande, v_chico, v_grande):
    """«constante» si la cuenta no cambió; «crece con N» si cambió al crecer el volumen."""
    if c_chico == c_grande:
        return 'constante'
    if v_grande != v_chico:
        return 'crece con N'
    return 'cambia sin cambiar el volumen (revisar)'


def veredicto_pantalla(veredictos):
    """Resume los casos de una pantalla: gana lo peor."""
    if any(v == 'crece con N' for v in veredictos):
        return 'crece con N'
    if any(v.startswith('cambia') for v in veredictos):
        return 'revisar'
    return 'constante'


def motivo_rechazo_servidor(host, database_url):
    """Por qué NO se puede medir con esta configuración (o None). Evita tocar producción por error."""
    if database_url:
        return ('DATABASE_URL está definida: podría apuntar a producción. '
                'Este script solo corre con la base local de Docker.')
    if (host or '') not in HOSTS_LOCALES:
        return f'El servidor de base de datos ({host!r}) no es local. Solo se acepta 127.0.0.1 o localhost.'
    return None


def motivo_rechazo_replica(nombre_base):
    """Por qué NO se puede usar --replica con esta base (o None)."""
    if nombre_base != BASE_REPLICA:
        return (f'--replica solo corre con la base {BASE_REPLICA!r} y la base actual es {nombre_base!r}. '
                f'Define DB_NAME={BASE_REPLICA} solo en esta sesión de la consola, antes de correr el script.')
    return None


def ruta_salida_permitida(texto):
    """Devuelve (ruta, None) si `--salida` es válida, o (None, motivo) si no lo es."""
    ruta = Path(texto)
    if not ruta.is_absolute():
        ruta = Path.cwd() / ruta
    ruta = ruta.resolve()
    if CARPETA_SALIDA.resolve() not in ruta.parents:
        return None, f'--salida debe quedar dentro de {CARPETA_SALIDA.relative_to(RAIZ).as_posix()}/.'
    if ruta.exists():
        return None, '--salida no sobrescribe archivos que ya existen: elige otro nombre.'
    if not ruta.parent.is_dir():
        return None, 'La carpeta de --salida no existe.'
    return ruta, None


def tabla_md(encabezados, filas, derecha=()):
    """Arma una tabla Markdown con las columnas alineadas. `derecha` = índices de columnas numéricas."""
    filas = [[str(c) for c in fila] for fila in filas]
    anchos = [max(len(str(x)) for x in col) for col in zip(encabezados, *filas)]

    def linea(celdas):
        return '| ' + ' | '.join(
            (c.rjust(a) if i in derecha else c.ljust(a)) for i, (c, a) in enumerate(zip(celdas, anchos))
        ) + ' |'

    separador = '| ' + ' | '.join(
        ('-' * (a - 1) + ':') if i in derecha else (':' + '-' * (a - 1)) for i, a in enumerate(anchos)
    ) + ' |'
    return [linea(list(encabezados)), separador] + [linea(f) for f in filas]


def aviso_panel(inserts_segunda_llamada):
    """Texto de aviso si el panel escribió también en la 2.ª llamada (o None).

    El panel solo debería escribir en la primera visita del día. Pero compara la fecha de la fila (en
    hora de Chile) con la fecha UTC de «hoy» (AUD-01-006 y AUD-02-003, que corrige la 06-01). En las
    últimas horas de la noche en Chile esas dos fechas no coinciden, la comprobación falla y el panel
    escribe en CADA visita: la cuenta sube de 5 a 11 consultas.
    """
    if not inserts_segunda_llamada:
        return None
    return ('ATENCIÓN: el panel también escribió en la 2.ª llamada. Es el defecto conocido de la fecha UTC '
            '(AUD-01-006 y AUD-02-003, que corrige la 06-01): ocurre en las últimas horas de la noche en '
            'Chile, cuando la fecha UTC ya es la del día siguiente. De día la 2.ª llamada del panel '
            'cuesta 5 consultas; con este defecto, 11. Las cifras del panel dependen de la hora de la corrida.')


def formato_tipos(tipos):
    """`SELECT / INSERT / UPDATE / otras` de una llamada, como «12 / 0 / 0 / 0»."""
    return ' / '.join(str(tipos.get(t, 0)) for t in TIPOS)


# ----------------------------------------------------------------------------------------
# Datos de una medición
# ----------------------------------------------------------------------------------------

@dataclass
class Llamada:
    estado_http: int
    total: int
    tipos: dict


@dataclass
class Medicion:
    pantalla: str
    caso: str
    clave: str       # identifica el mismo caso entre N y 3N
    ruta: str        # ya normalizada
    unidad: str      # qué es el «volumen» de este caso (filas de la página, pagos, deudores…)
    volumen: int
    llamadas: list = field(default_factory=list)
    tiempos_ms: list = field(default_factory=list)


def medir_caso(usuario, pantalla, caso, clave, ruta, unidad, volumen, repeticiones=0):
    """Pide la ruta dos veces con un cliente de pruebas ya autenticado y cuenta las consultas."""
    from django.db import connection
    from django.test import Client
    from django.test.utils import CaptureQueriesContext

    cliente = Client()
    cliente.force_login(usuario)   # sesión nueva por caso: un caso no hereda estado del anterior
    medicion = Medicion(pantalla, caso, clave, normalizar_ruta(ruta), unidad, volumen)

    for _ in range(LLAMADAS):
        # CaptureQueriesContext anota cada consulta que la base recibe mientras dura el `with`.
        with CaptureQueriesContext(connection) as capturadas:
            respuesta = cliente.get(ruta)
        tipos = Counter(tipo_consulta(c['sql']) for c in capturadas.captured_queries)
        medicion.llamadas.append(Llamada(respuesta.status_code, len(capturadas.captured_queries), dict(tipos)))

    if repeticiones:
        # El tiempo se mide aparte, sin el contexto que anota consultas (para no sumarle su costo).
        # Se pide una vez más de lo necesario y se descarta la primera.
        tiempos = []
        for _ in range(repeticiones + 1):
            inicio = time.perf_counter()
            cliente.get(ruta)
            tiempos.append((time.perf_counter() - inicio) * 1000)
        medicion.tiempos_ms = tiempos[1:]
    return medicion


def contar_deudores(solo_con_whatsapp=False):
    """Pedidos TERMINADO con saldo por pagar: los que recorre la tabla de `estadisticas_pagos`."""
    from django.db.models import F, IntegerField, Sum, Value
    from django.db.models.functions import Coalesce
    from pedidos.models import Pedido

    deudores = Pedido.objects.annotate(
        pagado=Coalesce(Sum('pagos__monto'), Value(0), output_field=IntegerField())
    ).filter(estado='TERMINADO', valor_venta__gt=F('pagado'))
    if solo_con_whatsapp:
        deudores = deudores.exclude(cliente__telefono='')
    return deudores.count()


# ----------------------------------------------------------------------------------------
# Modo fábrica
# ----------------------------------------------------------------------------------------

def crear_generales(desde, hasta, producto):
    """Crea pedidos «generales»: cada uno con su cliente, 1 ítem y 1 pago parcial de $4.000."""
    from django.utils import timezone
    from pedidos.tests.factorias import crear_cliente, crear_pago, crear_pedido

    hoy = timezone.localdate()
    for i in range(desde, hasta):
        pedido = crear_pedido(
            cliente=crear_cliente(),
            estado=ESTADOS[i % len(ESTADOS)],
            fecha_entrega=hoy + timedelta(days=DIAS_ENTREGA[i % len(DIAS_ENTREGA)]),
            valor_venta=10_000,
            items=[{'producto': producto, 'cantidad': 1, 'precio_unitario': 10_000}],
        )
        crear_pago(pedido, monto=4_000)


def crear_especial(n_pagos, producto, n_items=None):
    """Pedido ENTREGADO (no es deudor ni entra al tablero crítico) con `n_pagos` pagos y `n_items` ítems.

    Si no se indica `n_items`, tiene tantos ítems como pagos. Separarlos sirve para saber cuál de los
    dos (pagos o ítems) es el que hace crecer las consultas del detalle.
    """
    from django.utils import timezone
    from pedidos.tests.factorias import crear_cliente, crear_item_pedido, crear_pago, crear_pedido

    n_items = n_pagos if n_items is None else n_items
    pedido = crear_pedido(
        cliente=crear_cliente(), estado='ENTREGADO', valor_venta=100_000,
        fecha_entrega=timezone.localdate() + timedelta(days=20),
    )
    for _ in range(n_items):
        crear_item_pedido(pedido, producto=producto, cantidad=1, precio_unitario=1_000)
    for _ in range(n_pagos):
        crear_pago(pedido, monto=1_000)
    return pedido


def borrar_especial(pedido):
    """Los pedidos especiales se borran después de medir para no alterar el volumen de las demás pantallas."""
    cliente = pedido.cliente
    pedido.pagos.all().delete()
    pedido.items.all().delete()
    pedido.delete()
    cliente.delete()


def medir_etapa_fabrica(usuario, producto, n):
    """Con `n` pedidos generales ya creados, mide todas las pantallas. Devuelve {clave: Medicion}."""
    from pedidos.models import Cliente, HistorialBD, Pedido

    resultados = {}

    def guardar(medicion):
        resultados[medicion.clave] = medicion

    total = Pedido.objects.count()
    activos = Pedido.objects.exclude(estado='TERMINADO').count()
    pendientes = Pedido.objects.filter(estado='PENDIENTE').count()

    # --- Panel. Se vacía el historial para que la 1.ª llamada incluya el registro «de la primera visita del día».
    HistorialBD.objects.all().delete()
    guardar(medir_caso(usuario, 'Panel', 'sin filtros', 'panel', '/', 'pedidos', total))

    # --- Listado: la página tiene tope de 10 filas, así que con N = 10 y 3N = 30 la página completa
    # es igual. Por eso se agrega un caso filtrado por estado, que sí cambia de tamaño (2 -> 6 filas).
    guardar(medir_caso(usuario, 'Listado de pedidos', 'página completa', 'lista_completa',
                       '/pedidos/lista/', 'filas en la página', min(10, total)))
    guardar(medir_caso(usuario, 'Listado de pedidos', 'filtrado por estado', 'lista_filtrada',
                       '/pedidos/lista/?estado=PENDIENTE', 'filas en la página', min(10, pendientes)))

    guardar(medir_caso(usuario, 'Trabajo semanal', 'sin filtros', 'semanal',
                       '/pedidos/trabajo-semanal/', 'pedidos activos', activos))

    # --- Estadísticas de pagos: peor caso (todos los deudores con WhatsApp) y mejor caso (ninguno).
    deudores = contar_deudores()
    guardar(medir_caso(usuario, 'Estadísticas de pagos', 'peor caso (con WhatsApp)', 'estadisticas_peor',
                       '/pagos/estadisticas/', 'deudores', deudores))
    telefonos = list(Cliente.objects.values_list('pk', 'telefono'))
    Cliente.objects.update(telefono='')
    guardar(medir_caso(usuario, 'Estadísticas de pagos', 'mejor caso (sin WhatsApp)', 'estadisticas_mejor',
                       '/pagos/estadisticas/', 'deudores', deudores))
    for pk, telefono in telefonos:      # se devuelven los teléfonos: la etapa siguiente parte igual
        Cliente.objects.filter(pk=pk).update(telefono=telefono)

    guardar(medir_caso(usuario, 'Formulario de pago', 'selector general', 'pago_general',
                       '/pagos/ingresar/', 'pedidos', total))

    # --- Pedidos especiales para el detalle: sin pagos, con 3 pagos y con n pagos (y n ítems);
    # y dos más que separan los ítems de los pagos (n ítems sin pagos, y n pagos sin ítems).
    sin_pagos = crear_especial(0, producto)
    con_tres = crear_especial(3, producto)
    con_n = crear_especial(n, producto)
    solo_items = crear_especial(0, producto, n_items=n)
    solo_pagos = crear_especial(n, producto, n_items=0)
    pago_de_n = con_n.pagos.order_by('pk').first()
    try:
        guardar(medir_caso(usuario, 'Detalle de pedido', 'sin pagos ni ítems', 'detalle_0',
                           f'/pedidos/{sin_pagos.pk}/', 'pagos e ítems', 0))
        guardar(medir_caso(usuario, 'Detalle de pedido', '3 pagos y 3 ítems', 'detalle_3',
                           f'/pedidos/{con_tres.pk}/', 'pagos e ítems', 3))
        guardar(medir_caso(usuario, 'Detalle de pedido', 'N pagos y N ítems', 'detalle_n',
                           f'/pedidos/{con_n.pk}/', 'pagos e ítems', n))
        guardar(medir_caso(usuario, 'Detalle de pedido', 'N ítems y 0 pagos', 'detalle_items',
                           f'/pedidos/{solo_items.pk}/', 'ítems', n))
        guardar(medir_caso(usuario, 'Detalle de pedido', 'N pagos y 0 ítems', 'detalle_solo_pagos',
                           f'/pedidos/{solo_pagos.pk}/', 'pagos', n))
        guardar(medir_caso(usuario, 'Detalle de pago', 'de un pedido con N pagos', 'pago_detalle',
                           f'/pagos/detalle/{pago_de_n.pk}/', 'pagos del pedido', n))
        guardar(medir_caso(usuario, 'Formulario de pago', 'con pedido (N pagos)', 'pago_con_pedido',
                           f'/pagos/ingresar/{con_n.pk}/', 'pagos del pedido', n))
    finally:
        for pedido in (solo_pagos, solo_items, con_n, con_tres, sin_pagos):
            borrar_especial(pedido)
    return resultados


def ejecutar_fabrica(emitir):
    """Crea la base efímera, mide con N y 3N, y la destruye siempre (aunque algo falle)."""
    import django
    from django.db import connection
    from django.test.runner import DiscoverRunner
    from django.test.utils import setup_test_environment, teardown_test_environment
    from pedidos.tests.factorias import crear_producto, crear_usuario

    # El mismo mecanismo que usa `manage.py test`: crea `test_manzagrafica`, corre las migraciones y,
    # al final, la destruye. `interactive=False` evita la pregunta si quedó una base de pruebas vieja.
    ejecutor = DiscoverRunner(verbosity=0, interactive=False)
    setup_test_environment()
    volcado = sin_volcado_real()
    volcado.start()
    configuracion = ejecutor.setup_databases()
    try:
        nombre = connection.settings_dict['NAME']
        if not nombre.startswith('test_'):     # cinturón de seguridad: jamás medir sobre una base real
            raise ErrorDeMedicion(f'La base activa ({nombre!r}) no es una base de pruebas.')

        usuario = crear_usuario('medidor-consultas')
        producto = crear_producto()
        etapas = {}
        creados = 0
        for n in (N, N * FACTOR):
            crear_generales(creados, n, producto)
            creados = n
            etapas[n] = medir_etapa_fabrica(usuario, producto, n)
        version_mysql = '.'.join(map(str, connection.mysql_version))
        informe_fabrica(emitir, etapas[N], etapas[N * FACTOR], django.get_version(), version_mysql)
    finally:
        ejecutor.teardown_databases(configuracion)
        volcado.stop()
        teardown_test_environment()
    return codigo_de_salida(list(etapas[N].values()) + list(etapas[N * FACTOR].values()))


def informe_fabrica(emitir, chico, grande, version_django, version_mysql):
    from django.utils import timezone

    emitir('Consultas por pantalla · iteración 05-00 · modo fábrica')
    emitir(f'Fecha: {timezone.localdate().isoformat()} · Python {sys.version.split()[0]} · '
           f'Django {version_django} · MySQL {version_mysql}')
    emitir(f'Base de pruebas efímera (se crea y se destruye). N = {N} y 3N = {N * FACTOR} pedidos generales: '
           'cada uno con su cliente, 1 ítem y 1 pago parcial de $4.000 (datos ficticios de las factorías).')
    emitir('Cada pantalla se pide dos veces; «1.ª» y «2.ª» son las consultas de cada llamada. '
           'La pendiente usa la 2.ª llamada. Veredicto «constante»: la cuenta no cambió al crecer el volumen.')
    emitir('')

    filas, filas_tipos, por_pantalla, orden = [], [], {}, []
    for clave, c in chico.items():
        g = grande[clave]
        p10, p30 = c.llamadas[1].total, g.llamadas[1].total
        pendiente = pendiente_por_fila(p10, p30, c.volumen, g.volumen)
        v = veredicto(p10, p30, c.volumen, g.volumen)
        if c.pantalla not in por_pantalla:
            por_pantalla[c.pantalla] = []
            orden.append(c.pantalla)
        por_pantalla[c.pantalla].append(v)
        filas.append([
            c.pantalla, c.caso, c.ruta, f'{c.volumen} → {g.volumen} {c.unidad}',
            c.llamadas[0].total, p10, g.llamadas[0].total, p30,
            '—' if pendiente is None else f'{pendiente:+.2f}', v,
        ])
        filas_tipos.append([c.pantalla, c.caso, formato_tipos(c.llamadas[1].tipos), formato_tipos(g.llamadas[1].tipos)])

    emitir('Consultas por pantalla (volumen de N → 3N)')
    for linea in tabla_md(['Pantalla', 'Caso', 'Ruta', 'Volumen', '1.ª N', '2.ª N', '1.ª 3N', '2.ª 3N',
                           'Pendiente por fila', 'Veredicto'], filas, derecha=(4, 5, 6, 7, 8)):
        emitir(linea)
    emitir('')
    emitir('Consultas por tipo, 2.ª llamada (SELECT / INSERT / UPDATE / otras)')
    for linea in tabla_md(['Pantalla', 'Caso', 'Con N', 'Con 3N'], filas_tipos):
        emitir(linea)
    emitir('')
    emitir('Veredicto por pantalla')
    for linea in tabla_md(['Pantalla', 'Veredicto'],
                          [[p, veredicto_pantalla(por_pantalla[p])] for p in orden]):
        emitir(linea)
    emitir('')
    panel = chico['panel']
    emitir('Panel: en la 1.ª llamada se vació el historial diario, así que incluye la escritura de la primera '
           f'visita del día (INSERT en la 1.ª llamada: {panel.llamadas[0].tipos.get("INSERT", 0)}; '
           f'en la 2.ª: {panel.llamadas[1].tipos.get("INSERT", 0)}).')
    aviso = aviso_panel(panel.llamadas[1].tipos.get('INSERT', 0)) or aviso_panel(
        grande['panel'].llamadas[1].tipos.get('INSERT', 0))
    if aviso:
        emitir(aviso)


# ----------------------------------------------------------------------------------------
# Modo réplica (solo lectura: todo se deshace al final)
# ----------------------------------------------------------------------------------------

def elegir_filas_replica():
    """Elige filas reales por sus conteos. Devuelve solo ids (nunca se imprimen) y números."""
    from django.db.models import Count
    from pedidos.models import Pago, Pedido

    pedidos = Pedido.objects.annotate(
        n_pagos=Count('pagos', distinct=True), n_items=Count('items', distinct=True)
    )
    return {
        'sin_pagos': pedidos.filter(n_pagos=0).order_by('pk').first(),
        'mas_pagos': pedidos.order_by('-n_pagos', 'pk').first(),
        'mas_items': pedidos.order_by('-n_items', 'pk').first(),
        'total_pedidos': Pedido.objects.count(),
        'total_pagos': Pago.objects.count(),
    }


def medir_replica(usuario, repeticiones):
    """Mide las siete pantallas sobre filas reales. Devuelve (lista de Medicion, notas)."""
    from pedidos.models import Pago, Pedido

    filas = elegir_filas_replica()
    total = filas['total_pedidos']
    if total == 0:
        raise ErrorDeMedicion('La réplica no tiene pedidos.')
    activos = Pedido.objects.exclude(estado='TERMINADO').count()
    deudores = contar_deudores()
    con_whatsapp = contar_deudores(solo_con_whatsapp=True)
    mas = filas['mas_pagos']
    sin = filas['sin_pagos']

    mediciones = [
        medir_caso(usuario, 'Panel', 'sin filtros', 'panel', '/', 'pedidos', total, repeticiones),
        medir_caso(usuario, 'Listado de pedidos', 'página completa', 'lista_completa',
                   '/pedidos/lista/', 'filas en la página', min(10, total), repeticiones),
        medir_caso(usuario, 'Trabajo semanal', 'sin filtros', 'semanal',
                   '/pedidos/trabajo-semanal/', 'pedidos activos', activos, repeticiones),
        medir_caso(usuario, 'Estadísticas de pagos', 'datos reales', 'estadisticas',
                   '/pagos/estadisticas/', 'deudores', deudores, repeticiones),
        medir_caso(usuario, 'Formulario de pago', 'selector general', 'pago_general',
                   '/pagos/ingresar/', 'pedidos', total, repeticiones),
    ]
    if sin is not None:
        mediciones.append(medir_caso(usuario, 'Detalle de pedido', 'sin pagos', 'detalle_0',
                                     f'/pedidos/{sin.pk}/', 'pagos', 0, repeticiones))
    mediciones.append(medir_caso(usuario, 'Detalle de pedido', 'con más pagos', 'detalle_max',
                                 f'/pedidos/{mas.pk}/', 'pagos', mas.n_pagos, repeticiones))
    items = filas['mas_items']
    mediciones.append(medir_caso(usuario, 'Detalle de pedido', 'con más ítems', 'detalle_max_items',
                                 f'/pedidos/{items.pk}/', 'ítems', items.n_items, repeticiones))
    pago = Pago.objects.filter(pedido=mas).order_by('pk').first()
    if pago is not None:
        mediciones.append(medir_caso(usuario, 'Detalle de pago', 'del pedido con más pagos', 'pago_detalle',
                                     f'/pagos/detalle/{pago.pk}/', 'pagos del pedido', mas.n_pagos, repeticiones))
    mediciones.append(medir_caso(usuario, 'Formulario de pago', 'con pedido (el de más pagos)', 'pago_con_pedido',
                                 f'/pagos/ingresar/{mas.pk}/', 'pagos del pedido', mas.n_pagos, repeticiones))

    notas = {
        'pedidos': total, 'pagos': filas['total_pagos'], 'activos': activos,
        'deudores': deudores, 'deudores_con_whatsapp': con_whatsapp,
        'max_pagos_en_un_pedido': mas.n_pagos, 'max_items_en_un_pedido': mas.n_items,
        'sin_caso_sin_pagos': sin is None,
    }
    return mediciones, notas


def ejecutar_replica(repeticiones, emitir):
    """Mide la réplica dentro de una transacción que siempre se deshace."""
    import django
    from django.contrib.auth import get_user_model
    from django.contrib.sessions.models import Session
    from django.db import connection, transaction
    from django.test.utils import setup_test_environment, teardown_test_environment
    from django.utils import timezone
    from pedidos.models import HistorialBD

    def conteos():
        return HistorialBD.objects.count(), Session.objects.count()

    antes = conteos()
    setup_test_environment()      # agrega el host `testserver` a ALLOWED_HOSTS, solo en este proceso
    volcado = sin_volcado_real()
    volcado.start()
    try:
        with transaction.atomic():
            try:
                usuario = get_user_model().objects.filter(is_active=True).order_by('pk').first()
                if usuario is None:
                    raise ErrorDeMedicion('La réplica no tiene ningún usuario activo para iniciar sesión.')
                mediciones, notas = medir_replica(usuario, repeticiones)
            finally:
                # Pase lo que pase, nada de lo anterior se confirma: ni la sesión del inicio de
                # sesión, ni `last_login`, ni el registro diario que hace el panel.
                transaction.set_rollback(True)
    finally:
        volcado.stop()
        teardown_test_environment()
    despues = conteos()

    version_mysql = '.'.join(map(str, connection.mysql_version))
    informe_replica(emitir, mediciones, notas, antes, despues, repeticiones,
                    django.get_version(), version_mysql, timezone.localdate().isoformat(),
                    connection.settings_dict['NAME'])
    return codigo_de_salida(mediciones)


def informe_replica(emitir, mediciones, notas, antes, despues, repeticiones, version_django, version_mysql,
                    fecha, base):
    emitir('Consultas por pantalla · iteración 05-00 · modo réplica (solo lectura)')
    emitir(f'Fecha: {fecha} · Python {sys.version.split()[0]} · Django {version_django} · MySQL {version_mysql} · '
           f'base: {base}')
    emitir('Se usó un usuario activo existente (no se imprime). Todo corrió dentro de una transacción que se '
           'deshizo: nada quedó escrito.')
    emitir('Cada pantalla se pide dos veces; «1.ª» y «2.ª» son las consultas de cada llamada.')
    emitir('')
    emitir('Volumen de la réplica: '
           f'{notas["pedidos"]} pedidos ({notas["activos"]} activos), {notas["pagos"]} pagos, '
           f'{notas["deudores"]} deudores ({notas["deudores_con_whatsapp"]} con WhatsApp). '
           f'El pedido con más pagos tiene {notas["max_pagos_en_un_pedido"]} pagos y '
           f'{notas["max_items_en_un_pedido"]} ítems.')
    emitir('')

    encabezados = ['Pantalla', 'Caso', 'Ruta', 'Volumen', '1.ª', '2.ª', 'SELECT / INSERT / UPDATE / otras (2.ª)']
    if repeticiones:
        encabezados.append(f'Tiempo en ms, mediana y máximo de {repeticiones}')
    filas = []
    for m in mediciones:
        fila = [m.pantalla, m.caso, m.ruta, f'{m.volumen} {m.unidad}', m.llamadas[0].total, m.llamadas[1].total,
                formato_tipos(m.llamadas[1].tipos)]
        if repeticiones:
            fila.append(f'{statistics.median(m.tiempos_ms):.0f} / {max(m.tiempos_ms):.0f}')
        filas.append(fila)
    for linea in tabla_md(encabezados, filas, derecha=(4, 5)):
        emitir(linea)
    emitir('')
    panel = next(m for m in mediciones if m.clave == 'panel')
    emitir('Panel: la escritura del día (INSERT en el historial) en la 1.ª llamada: '
           f'{"sí" if panel.llamadas[0].tipos.get("INSERT", 0) else "no"} '
           f'(INSERT en la 1.ª: {panel.llamadas[0].tipos.get("INSERT", 0)}; en la 2.ª: '
           f'{panel.llamadas[1].tipos.get("INSERT", 0)}). Se deshizo con el resto.')
    aviso = aviso_panel(panel.llamadas[1].tipos.get('INSERT', 0))
    if aviso:
        emitir(aviso)
    if notas['sin_caso_sin_pagos']:
        emitir('No hay ningún pedido sin pagos en la réplica: se omitió el caso «detalle de pedido sin pagos».')
    emitir('Escrituras que quedaron confirmadas (historial, sesiones): '
           f'{despues[0] - antes[0]}, {despues[1] - antes[1]}.')
    emitir('Estadísticas de pagos: es el caso real de la réplica; el peor y el mejor caso se miden en modo fábrica.')


def codigo_de_salida(mediciones):
    """1 si alguna llamada no respondió 200 (esa cifra no sirve), 0 si todo salió bien."""
    malas = [m for m in mediciones for ll in m.llamadas if ll.estado_http != 200]
    if malas:
        print('AVISO: pantallas que no respondieron 200 (sus cifras no valen): '
              + ', '.join(sorted({f'{m.pantalla} ({m.caso})' for m in malas})))
        return 1
    return 0


# ----------------------------------------------------------------------------------------
# Programa principal
# ----------------------------------------------------------------------------------------

def crear_parser():
    parser = argparse.ArgumentParser(
        description='Cuenta las consultas a la base que hace cada pantalla (iteración 05-00). '
                    'Mide, no corrige.',
    )
    parser.add_argument('--replica', action='store_true',
                        help=f'Mide sobre la réplica local ({BASE_REPLICA}); solo lectura. '
                             'Sin esta opción corre el modo fábrica, con datos ficticios.')
    parser.add_argument('--salida', metavar='ARCHIVO',
                        help='Guarda también las cifras en este archivo, dentro de _planificacion/99_bitacora/. '
                             'No sobrescribe archivos que ya existen.')
    parser.add_argument('--repeticiones', type=int, metavar='R',
                        help=f'Veces que se repite cada pantalla para medir el tiempo (se descarta la primera). '
                             f'Por defecto: {REPETICIONES_REPLICA} en la réplica y 0 en modo fábrica.')
    return parser


def main(argv=None):
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')   # en Windows, para que salgan bien las tildes
    args = crear_parser().parse_args(argv)
    repeticiones = args.repeticiones if args.repeticiones is not None else (
        REPETICIONES_REPLICA if args.replica else 0)
    if repeticiones < 0:
        print('NO SE EJECUTA: --repeticiones no puede ser negativa.')
        return 2

    ruta_salida = None
    if args.salida:
        ruta_salida, motivo = ruta_salida_permitida(args.salida)
        if motivo:
            print(f'NO SE EJECUTA: {motivo}')
            return 2

    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'PedidosApp.settings')
    import django
    from django.conf import settings
    from django.core.exceptions import ImproperlyConfigured
    from django.db import connection
    try:
        django.setup()
        # `settings_dict` es la configuración de la conexión; leerla no abre ninguna conexión.
        base = connection.settings_dict
    except ImproperlyConfigured as error:
        print(f'NO SE EJECUTA: la configuración de Django no está completa ({error}).')
        return 2

    # Primero las negativas, antes de hacer cualquier consulta.
    motivo = motivo_rechazo_servidor(base.get('HOST'), getattr(settings, 'DATABASE_URL', None))
    if motivo is None and args.replica:
        motivo = motivo_rechazo_replica(base.get('NAME'))
    if motivo:
        print(f'NO SE EJECUTA: {motivo}')
        return 2

    lineas = []

    def emitir(texto):
        print(texto)
        lineas.append(texto)

    from django.db import DatabaseError
    try:
        codigo = ejecutar_replica(repeticiones, emitir) if args.replica else ejecutar_fabrica(emitir)
    except ErrorDeMedicion as error:
        print(f'No se pudo medir: {error}')
        return 1
    except DatabaseError as error:
        print(f'No se pudo medir: error de base de datos ({type(error).__name__}). '
              '¿Está encendido el MySQL local (docker compose up -d)?')
        return 1

    if ruta_salida is not None:
        ruta_salida.write_text('\n'.join(lineas) + '\n', encoding='utf-8')
        print(f'Cifras guardadas en {ruta_salida.relative_to(RAIZ).as_posix()}')
    return codigo


if __name__ == '__main__':
    sys.exit(main())
