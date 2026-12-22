"""Tiempo del PDF de cotización por partes (iteración 05-07, AUD-05-033).

MIDE, NO CORRIGE. Separa en qué parte se van los milisegundos de la descarga del PDF de
cotización (`exportar_cotizacion_pdf`, `pedidos/views/cotizaciones.py` desde la 07-01), sin cambiar la vista:

    1. Vista completa: `GET /cotizaciones/<id>/pdf/` con el cliente de pruebas de Django.
    2. Por partes, repitiendo los pasos de la vista en el mismo orden:
       a. consultas a la base (número y tiempo, con `CaptureQueriesContext`);
       b. render de la plantilla `pedidos/pdf/cotizacion_pdf.html` (sin el tiempo de sus consultas);
       c. generación del PDF (`weasyprint.HTML(...).write_pdf()`).
    3. Importación de WeasyPrint: se mide una sola vez, la primera en este proceso.

Dos cotizaciones de la réplica: la de más ítems y la de menos, identificadas solo por id.
7 corridas por cotización; se descartan las 2 primeras y se informa la mediana y el máximo
de la 3 a la 7 (método de la 05-03). Solo imprime ids, conteos, milisegundos y bytes:
nunca nombres, RUT, teléfonos, correos ni montos.

Solo lectura: corre solo con la base `manzagrafica_replica` en el MySQL local, y todo
ocurre dentro de una transacción que siempre se deshace (la sesión del inicio de sesión
incluida). Sin dependencias nuevas.

Uso (PowerShell 7, desde la raíz del repositorio, con el .venv activo y Docker encendido):

    $env:DB_NAME = "manzagrafica_replica"
    python scripts/diagnostico/tiempo_pdf_cotizacion.py
    Remove-Item Env:DB_NAME

Código de salida: 0 si midió; 1 si faltaron datos o la vista no respondió 200; 2 si no se ejecutó.
"""

import os
import statistics
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from consultas_por_pagina import (  # noqa: E402  (reutiliza las negativas de la 05-00)
    ErrorDeMedicion, motivo_rechazo_replica, motivo_rechazo_servidor, tabla_md,
)

CORRIDAS = 7
DESCARTE = 2
PARTES = ('consultas', 'render', 'pdf', 'suma_partes', 'vista')


def resumen(valores):
    """Mediana y máximo de las corridas que se conservan (3 a 7)."""
    utiles = valores[DESCARTE:]
    return statistics.median(utiles), max(utiles)


def ms(segundos):
    return segundos * 1000


def tiempo_consultas(capturadas):
    """Suma del tiempo que Django anota por consulta (en segundos, como texto)."""
    return sum(float(c['time']) for c in capturadas)


def elegir_cotizaciones():
    from django.db.models import Count
    from pedidos.models import Cotizacion

    base = Cotizacion.objects.annotate(n_items=Count('items'))
    mayor = base.order_by('-n_items', 'pk').values('pk', 'n_items').first()
    menor = base.order_by('n_items', 'pk').values('pk', 'n_items').first()
    if mayor is None:
        raise ErrorDeMedicion('La réplica no tiene cotizaciones.')
    elegidas = [('más ítems', mayor)]
    if menor['pk'] != mayor['pk']:
        elegidas.append(('menos ítems', menor))
    return elegidas


def medir_importacion():
    if 'weasyprint' in sys.modules:
        return None
    inicio = time.perf_counter()
    import weasyprint  # noqa: F401
    return ms(time.perf_counter() - inicio)


def medir_cotizacion(cliente, pk):
    from django.db import connection
    from django.shortcuts import get_object_or_404
    from django.template.loader import render_to_string
    from django.test.utils import CaptureQueriesContext
    from pedidos.models import Cotizacion
    import weasyprint

    ruta = f'/cotizaciones/{pk}/pdf/'
    datos = {p: [] for p in PARTES}
    n_consultas_vista = n_consultas_partes = bytes_pdf = None

    for _ in range(CORRIDAS):
        # 1. Vista completa (lo que paga el usuario, sin la red ni el arranque).
        with CaptureQueriesContext(connection) as cap_vista:
            inicio = time.perf_counter()
            respuesta = cliente.get(ruta)
            datos['vista'].append(ms(time.perf_counter() - inicio))
        if respuesta.status_code != 200:
            raise ErrorDeMedicion(f'La vista respondió {respuesta.status_code} para la cotización {pk}.')
        n_consultas_vista = len(cap_vista.captured_queries)
        bytes_pdf = len(respuesta.content)

        # 2. Las mismas partes, por separado.
        with CaptureQueriesContext(connection) as cap:
            inicio = time.perf_counter()
            cotizacion = get_object_or_404(Cotizacion, pk=pk)
            html_string = render_to_string('pedidos/pdf/cotizacion_pdf.html', {'cotizacion': cotizacion})
            t_render_con_consultas = time.perf_counter() - inicio
        t_consultas = tiempo_consultas(cap.captured_queries)
        n_consultas_partes = len(cap.captured_queries)

        inicio = time.perf_counter()
        weasyprint.HTML(string=html_string, base_url=f'http://testserver{ruta}').write_pdf()
        t_pdf = time.perf_counter() - inicio

        datos['consultas'].append(ms(t_consultas))
        datos['render'].append(ms(max(t_render_con_consultas - t_consultas, 0)))
        datos['pdf'].append(ms(t_pdf))
        datos['suma_partes'].append(ms(t_render_con_consultas + t_pdf))

    return datos, n_consultas_vista, n_consultas_partes, bytes_pdf


def ejecutar(emitir):
    import django
    from django.contrib.auth import get_user_model
    from django.db import connection, transaction
    from django.test import Client
    from django.test.utils import setup_test_environment, teardown_test_environment

    t_import = medir_importacion()
    resultados = []
    setup_test_environment()
    try:
        with transaction.atomic():
            try:
                usuario = get_user_model().objects.filter(is_active=True).order_by('pk').first()
                if usuario is None:
                    raise ErrorDeMedicion('La réplica no tiene ningún usuario activo.')
                cliente = Client()
                cliente.force_login(usuario)
                for etiqueta, fila in elegir_cotizaciones():
                    resultados.append((etiqueta, fila, *medir_cotizacion(cliente, fila['pk'])))
            finally:
                transaction.set_rollback(True)   # nada se confirma, ni la sesión
    finally:
        teardown_test_environment()

    emitir(f'# Tiempo del PDF de cotización · réplica `{connection.settings_dict["NAME"]}`')
    emitir(f'Django {django.get_version()} · MySQL {".".join(map(str, connection.mysql_version))} · '
           f'{CORRIDAS} corridas, se descartan {DESCARTE}; mediana y máximo de la 3 a la 7 (ms).')
    emitir('Importación de WeasyPrint (1.ª vez en el proceso): '
           + ('ya estaba cargado' if t_import is None else f'{t_import:.0f} ms'))
    for etiqueta, fila, datos, n_vista, n_partes, bytes_pdf in resultados:
        med_vista, _ = resumen(datos['vista'])
        filas = []
        for parte in PARTES:
            mediana, maximo = resumen(datos[parte])
            porcentaje = 100 * mediana / med_vista if med_vista else 0
            filas.append([parte, f'{mediana:.1f}', f'{maximo:.1f}', f'{porcentaje:.0f} %'])
        emitir('')
        emitir(f'## Cotización id {fila["pk"]} ({etiqueta}: {fila["n_items"]} ítems) · '
               f'consultas vista {n_vista}, partes {n_partes} · PDF {bytes_pdf} bytes')
        emitir('\n'.join(tabla_md(['parte', 'mediana', 'máximo', '% de la vista'], filas, derecha=(1, 2, 3))))
        emitir('Corridas 1 y 2 (descartadas), vista: '
               + ', '.join(f'{v:.0f}' for v in datos['vista'][:DESCARTE]) + ' ms')


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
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
    except ErrorDeMedicion as error:
        print(f'No se pudo medir: {error}')
        return 1
    except DatabaseError as error:
        print(f'No se pudo medir: error de base de datos ({type(error).__name__}). '
              '¿Está encendido el MySQL local (docker compose up -d)?')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
