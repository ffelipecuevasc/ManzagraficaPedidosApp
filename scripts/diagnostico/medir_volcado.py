"""Tiempo del volcado de la base (iteración 06-02, D3 = A).

MIDE, NO CORRIGE. El respaldo automático de los días 1 y 15 corre dentro de la primera visita al
panel y retiene al único worker mientras `mysqldump` trabaja. Antes de fijar el tope del volcado y
el umbral de esa visita hay que saber cuánto tarda. Este script repite el volcado varias veces y
anota, por corrida:

    - el tiempo de pared (`time.perf_counter()`);
    - la CPU de los procesos hijos, o sea de `mysqldump` (solo donde existe `resource`: Linux);
    - el tamaño del archivo.

**Cómo hace el volcado** (lo elige solo y el informe lo dice):

    1. Con `mysqldump` en el PATH: llama a `generar_respaldo_mysql(prefijo='medicion')`, la misma
       función que usan el botón de la pantalla de la base y la mantención.
    2. Sin `mysqldump` (el PC del desarrollador no lo tiene ni se instala, `replica-local.md`) y con
       `docker`: ejecuta `docker exec manzagrafica-mysql sh -c 'exec mysqldump …'` contra el
       contenedor de la réplica. La contraseña de root la lee `sh` DENTRO del contenedor
       (`$MYSQL_ROOT_PASSWORD`, como en `replica-local.md`): este script no la lee, no la pasa por
       el equipo ni la imprime. Esta medición **incluye el costo del propio `docker exec`** (unas
       décimas de segundo) y **no pasa por `generar_respaldo_mysql()`**: mide el volcado, no esa
       función. Es la medición que se hizo a mano el 2026-12-04 (15 corridas, de 0,281 a 0,371 s).
    3. Sin ninguno de los dos, se niega y lo explica.

La corrida 1 va aparte (caché fría); se informa mínimo, mediana y máximo de todas las corridas y de
la 2 en adelante. Solo imprime números: nunca nombres, teléfonos, correos ni montos.

Seguridad:
    - Corre solo con la base `manzagrafica_replica` en el MySQL local (misma negativa que
      `consultas_por_pagina.py`); con cualquier otra se niega sin conectarse. El volcado por
      `docker exec` apunta siempre a `manzagrafica_replica`, nunca a otra base.
    - Los volcados van a una carpeta temporal (se apunta `BASE_DIR` solo en este proceso), así que
      nada queda en `backups/` ni la rotación por cantidad toca sus respaldos. La carpeta se borra
      al terminar.
    - Los dos métodos dan un PISO, no la cifra de producción: la réplica corre MySQL en Docker en la
      misma máquina, sin la red hacia el servidor de PythonAnywhere. El dato de producción se mide
      el día 0 con `python manage.py mantencion_diaria --forzar-respaldo` en la consola.

Uso (PowerShell 7, desde la raíz del repositorio, con el .venv activo y Docker encendido; lo ejecuta
el desarrollador, no el agente):

    $env:DB_NAME = "manzagrafica_replica"
    python scripts/diagnostico/medir_volcado.py
    python scripts/diagnostico/medir_volcado.py --corridas 15
    Remove-Item Env:DB_NAME

Código de salida: 0 si midió; 1 si el volcado falló; 2 si no se ejecutó.
"""

import argparse
import os
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from consultas_por_pagina import (  # noqa: E402  (reutiliza las negativas de la 05-00)
    BASE_REPLICA, ErrorDeMedicion, motivo_rechazo_replica, motivo_rechazo_servidor, tabla_md,
)

CORRIDAS_POR_DEFECTO = 10
MINIMO_DE_CORRIDAS = 10          # D3 = A: al menos 10 corridas
PREFIJO = 'medicion'

CONTENEDOR = 'manzagrafica-mysql'  # `container_name` de compose.yaml (replica-local.md)
# Lo ejecuta `sh` dentro del contenedor: la contraseña es la variable de entorno del contenedor, que
# `sh` expande allí. Con la lista de argumentos de `subprocess` no hay shell en el equipo que la expanda.
COMANDO_EN_CONTENEDOR = ('exec mysqldump -uroot -p"$MYSQL_ROOT_PASSWORD" --no-tablespaces '
                         f'--set-gtid-purged=OFF {BASE_REPLICA}')

METODO_MYSQLDUMP = 'generar_respaldo_mysql'
METODO_DOCKER = 'docker exec'
DESCRIPCION_DEL_METODO = {
    METODO_MYSQLDUMP: ('`generar_respaldo_mysql()` (la misma función de la mantención y del botón web), '
                       'con el `mysqldump` del PATH'),
    METODO_DOCKER: (f'`docker exec` contra el contenedor `{CONTENEDOR}` (incluye su costo, unas décimas de '
                    'segundo; no pasa por `generar_respaldo_mysql()`: mide el volcado, no esa función)'),
}
SUGERENCIA_DOCKER = f'¿Está encendido el contenedor `{CONTENEDOR}` (`docker compose up -d`)?'

try:
    import resource
except ImportError:              # Windows: no se puede medir la CPU de los hijos
    resource = None


def resumen(valores):
    """Mínimo, mediana y máximo."""
    return min(valores), statistics.median(valores), max(valores)


def cpu_de_hijos():
    """CPU acumulada de los procesos hijos terminados (segundos), o None si no se puede medir."""
    if resource is None:
        return None
    uso = resource.getrusage(resource.RUSAGE_CHILDREN)
    return uso.ru_utime + uso.ru_stime


def esperar_otro_segundo(ultimo):
    """El nombre del respaldo lleva la hora al segundo: espera para que dos corridas no coincidan."""
    while int(time.time()) == ultimo:
        time.sleep(0.05)
    return int(time.time())


def medir(generar, corridas):
    """Corre `generar` `corridas` veces y devuelve una lista de (segundos, cpu_hijos, bytes)."""
    datos = []
    ultimo = None
    for _ in range(corridas):
        ultimo = esperar_otro_segundo(ultimo)
        cpu_antes = cpu_de_hijos()
        inicio = time.perf_counter()
        ruta = generar(prefijo=PREFIJO)
        segundos = time.perf_counter() - inicio
        cpu_despues = cpu_de_hijos()
        cpu = None if cpu_antes is None else cpu_despues - cpu_antes
        datos.append((segundos, cpu, os.path.getsize(ruta)))
    return datos


def primera_linea_util(stderr):
    """Primera línea con contenido de la salida de error, sin el aviso de «contraseña en la línea de
    comandos» de `mysqldump` (no dice nada útil). Nunca más de 200 caracteres."""
    texto = (stderr or b'').decode('utf-8', errors='replace')
    for linea in texto.splitlines():
        if linea.strip() and 'Using a password on the command line' not in linea:
            return linea.strip()[:200]
    return ''


def volcar_con_docker(prefijo=PREFIJO):
    """Volcado de la réplica con `docker exec` (para el PC que no tiene `mysqldump`).

    Misma firma que `generar_respaldo_mysql`: escribe `<prefijo>_<fecha>.sql` en `BASE_DIR/backups/`
    (que `ejecutar` apunta a una carpeta temporal) y devuelve la ruta. Si falla, borra el parcial.
    """
    from django.conf import settings

    carpeta = os.path.join(settings.BASE_DIR, 'backups')
    os.makedirs(carpeta, exist_ok=True)
    ruta = os.path.join(carpeta, f'{prefijo}_{datetime.now():%d-%m-%Y_%H-%M-%S}.sql')
    comando = ['docker', 'exec', CONTENEDOR, 'sh', '-c', COMANDO_EN_CONTENEDOR]
    try:
        with open(ruta, 'wb') as archivo:
            subprocess.run(comando, stdout=archivo, stderr=subprocess.PIPE, check=True)
    except subprocess.CalledProcessError as error:
        _borrar_si_existe(ruta)
        motivo = primera_linea_util(error.stderr) or 'sin detalle'
        raise ErrorDeMedicion(f'`docker exec` falló ({motivo}). {SUGERENCIA_DOCKER}') from error
    except OSError as error:
        _borrar_si_existe(ruta)
        raise ErrorDeMedicion(f'No se pudo ejecutar `docker` ({type(error).__name__}). '
                              f'{SUGERENCIA_DOCKER}') from error
    return ruta


def _borrar_si_existe(ruta):
    try:
        os.remove(ruta)
    except FileNotFoundError:
        pass  # Nunca llegó a crearse: no queda nada que limpiar.


def elegir_volcado():
    """Elige cómo volcar: `(método, función)`. `mysqldump` en el PATH manda; si no, `docker`."""
    if shutil.which('mysqldump'):
        from pedidos.utils import generar_respaldo_mysql
        return METODO_MYSQLDUMP, generar_respaldo_mysql
    if shutil.which('docker'):
        return METODO_DOCKER, volcar_con_docker
    raise ErrorDeMedicion('No hay `mysqldump` ni `docker` en el PATH: sin uno de los dos no se puede '
                          'medir el volcado. Enciende Docker (`docker compose up -d`) o instala el '
                          'cliente de MySQL en un equipo que lo permita.')


def informe(emitir, datos, base, version_mysql, metodo=METODO_MYSQLDUMP):
    segundos = [d[0] for d in datos]
    tamanos = sorted({d[2] for d in datos})
    emitir(f'# Tiempo del volcado · réplica `{base}`')
    emitir(f'MySQL {version_mysql} · {len(datos)} corridas.')
    emitir(f'Método: {DESCRIPCION_DEL_METODO[metodo]}.')
    emitir('Es un piso, no la cifra de producción: la réplica es local, sin la red hacia PythonAnywhere.')
    emitir('')
    filas = []
    for numero, (seg, cpu, tamano) in enumerate(datos, start=1):
        filas.append([numero, f'{seg:.3f}', 'no medible' if cpu is None else f'{cpu:.3f}', f'{tamano:,}'.replace(',', '.')])
    emitir('\n'.join(tabla_md(['corrida', 'pared (s)', 'CPU hijos (s)', 'bytes'], filas, derecha=(0, 1, 2, 3))))
    emitir('')
    emitir(f'Corrida 1 (caché fría): {datos[0][0]:.3f} s.')
    resumenes = [('todas', segundos)]
    if len(segundos) > 1:
        resumenes.append(('2 en adelante', segundos[1:]))
    filas = [[nombre, *(f'{v:.3f}' for v in resumen(valores))] for nombre, valores in resumenes]
    emitir('\n'.join(tabla_md(['corridas', 'mínimo (s)', 'mediana (s)', 'máximo (s)'], filas, derecha=(1, 2, 3))))
    emitir('')
    emitir('Tamaño del volcado: ' + (f'{tamanos[0]:,}'.replace(',', '.') + ' bytes' if len(tamanos) == 1 else
           f'entre {tamanos[0]:,} y {tamanos[-1]:,} bytes'.replace(',', '.')))
    if len(datos) < MINIMO_DE_CORRIDAS:
        emitir(f'AVISO: D3 pide al menos {MINIMO_DE_CORRIDAS} corridas; esta tuvo {len(datos)}.')
    if resource is None:
        emitir('Nota: en este sistema no existe `resource`; la CPU de `mysqldump` solo se mide en Linux.')


def ejecutar(emitir, corridas=CORRIDAS_POR_DEFECTO, generar=None, metodo=None):
    """Mide con los volcados en una carpeta temporal que siempre se borra.

    Sin `generar`, elige el método solo (`elegir_volcado`) y lo dice en el informe.
    """
    from django.conf import settings
    from django.db import connection

    if generar is None:
        metodo, generar = elegir_volcado()      # antes de crear nada: sin método, no se hace nada
    metodo = metodo or METODO_MYSQLDUMP

    base = connection.settings_dict['NAME']
    original = settings.BASE_DIR
    with tempfile.TemporaryDirectory(prefix='medicion_volcado_') as carpeta:
        # `generar_respaldo_mysql` lee BASE_DIR cuando corre: sus archivos y su rotación quedan aquí.
        settings.BASE_DIR = carpeta
        try:
            datos = medir(generar, corridas)
        finally:
            settings.BASE_DIR = original
    informe(emitir, datos, base, '.'.join(map(str, connection.mysql_version)), metodo)


def main(argv=None):
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description='Mide el tiempo del volcado de la réplica (06-02, D3).')
    parser.add_argument('--corridas', type=int, default=CORRIDAS_POR_DEFECTO,
                        help=f'Número de corridas (por defecto {CORRIDAS_POR_DEFECTO}; D3 pide al menos '
                             f'{MINIMO_DE_CORRIDAS}).')
    argumentos = parser.parse_args(argv)
    if argumentos.corridas < 1:
        print('NO SE EJECUTA: --corridas debe ser al menos 1.')
        return 2

    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'PedidosApp.settings')
    import django
    from django.conf import settings
    from django.core.exceptions import ImproperlyConfigured
    from django.db import connection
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
        ejecutar(print, argumentos.corridas)
    except ErrorDeMedicion as error:
        print(f'No se pudo medir: {error}')
        return 1
    except Exception as error:  # noqa: BLE001  (script de diagnóstico, lo lee el desarrollador)
        primera_linea = (str(error).splitlines() or [''])[0][:200]
        print(f'No se pudo medir: el volcado falló ({type(error).__name__}: {primera_linea}). '
              '¿Está el MySQL local encendido (`docker compose up -d`)?')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
