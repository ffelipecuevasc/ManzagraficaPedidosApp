from django.db import connection
from django.utils import timezone
from .models import HistorialBD, Pedido, Cliente, Cotizacion, Producto
from datetime import date, datetime, time, timedelta
from django.conf import settings
from contextlib import contextmanager
from dataclasses import dataclass
import codecs
import glob
import re
import logging
import subprocess
import os
import tempfile

logger = logging.getLogger(__name__)


@contextmanager
def archivo_opciones_mysql(db_password):
    """
    Archivo temporal de opciones con la contraseña de la base (04-03, D1).

    Así la contraseña no viaja en los argumentos de mysqldump ni de mysql, que en un servidor
    compartido otros usuarios pueden ver con `ps`. El archivo nace con permisos solo para el
    dueño (mkstemp), en la carpeta temporal del sistema (nunca en backups/), y se borra
    siempre en el finally, también si el comando falla. Entrega la ruta del archivo.
    """
    descriptor, ruta = tempfile.mkstemp(prefix='mysql_opciones_', suffix='.cnf')
    try:
        # Entre comillas dobles, MySQL interpreta \\ y \" como escapes.
        valor = (db_password or '').replace('\\', '\\\\').replace('"', '\\"')
        with os.fdopen(descriptor, 'w', encoding='utf-8') as archivo:
            archivo.write(f'[client]\npassword="{valor}"\n')
        yield ruta
    finally:
        try:
            os.remove(ruta)
        except FileNotFoundError:
            pass  # Ya no está: no queda nada que limpiar.

# ==========================================
# VALIDACIÓN DE VOLCADOS (iteración 04-04, D1 y D2)
# ==========================================

# D1: tope de 20 MB para un volcado a restaurar, más de diez veces el respaldo medido
# (1.545.818 bytes el 2026-11-19). Se revisa si la base crece.
TOPE_VOLCADO_BYTES = 20 * 1024 * 1024

PREFIJO_EMERGENCIA = 'emergencia_'

# D2: sentencias que un volcado de esta aplicación nunca trae (mysqldump sin --databases).
# Se buscan al inicio de una línea, también dentro de un comentario condicional /*!NNNNN ... */.
# Los datos van en INSERT de una sola línea, así que una palabra dentro de un texto no cuenta.
_SENTENCIA_PROHIBIDA = re.compile(
    rb'^\s*(?:/\*!\d*\s*)?(?:CREATE\s+DATABASE|DROP\s+DATABASE|USE\s|GRANT\s|CREATE\s+USER)',
    re.IGNORECASE,
)
_TABLAS_OBLIGATORIAS = {
    'tabla_pedidos_pedido': b'CREATE TABLE `pedidos_pedido`',
    'tabla_django_migrations': b'CREATE TABLE `django_migrations`',
}


def revisar_volcado(ruta):
    """
    Revisa un volcado contra las reglas de D2 sin devolver nada de su contenido.

    Devuelve un diccionario {regla: True/False}. Sobre el tope (D1) no se lee el archivo y
    las reglas de contenido quedan en False. Se lee línea por línea (no se carga entero).
    """
    tamano = os.path.getsize(ruta)
    reglas = {
        'no_vacio': tamano > 0,
        'dentro_del_tope': tamano <= TOPE_VOLCADO_BYTES,
        'texto_utf8': False,
        'cabecera_mysql_dump': False,
        'linea_de_cierre': False,
        'tabla_pedidos_pedido': False,
        'tabla_django_migrations': False,
        'sin_sentencias_prohibidas': False,
    }
    if not reglas['no_vacio'] or not reglas['dentro_del_tope']:
        return reglas

    decodificador = codecs.getincrementaldecoder('utf-8')()
    utf8 = True
    primera = ultima = None
    tablas = dict.fromkeys(_TABLAS_OBLIGATORIAS, False)
    prohibida = False
    with open(ruta, 'rb') as archivo:
        for linea in archivo:
            if utf8:
                try:
                    decodificador.decode(linea)
                except UnicodeDecodeError:
                    utf8 = False
            if linea.strip():
                if primera is None:
                    primera = linea
                ultima = linea
            for regla, marca in _TABLAS_OBLIGATORIAS.items():
                if not tablas[regla] and linea.startswith(marca):
                    tablas[regla] = True
            if not prohibida and _SENTENCIA_PROHIBIDA.match(linea):
                prohibida = True
    if utf8:
        try:
            decodificador.decode(b'', final=True)
        except UnicodeDecodeError:
            utf8 = False

    reglas.update(tablas)
    reglas['texto_utf8'] = utf8
    reglas['cabecera_mysql_dump'] = primera is not None and primera.startswith(b'-- MySQL dump')
    reglas['linea_de_cierre'] = ultima is not None and ultima.startswith(b'-- Dump completed')
    reglas['sin_sentencias_prohibidas'] = not prohibida
    return reglas


def volcado_valido(ruta):
    """True si el volcado cumple todas las reglas de D2 (la misma función valida la subida y el
    respaldo de emergencia)."""
    return all(revisar_volcado(ruta).values())


def _borrar_si_existe(ruta):
    try:
        os.remove(ruta)
    except FileNotFoundError:
        pass  # Nunca llegó a crearse: no queda nada que limpiar.


class RespaldoExcedioTope(Exception):
    """El volcado pasó el tope de tiempo: se cortó y no quedó ningún .sql parcial (06-02, D3)."""


def generar_respaldo_mysql(prefijo='respaldo', tope_segundos=None):
    """
    Genera un respaldo .sql de la base de datos MySQL configurada en 'default'.
    Guarda el archivo en la carpeta 'backups/' y aplica la rotación en dos cajones (06-03, RDA-027):
    los 5 más recientes y, por cada corte de los días 1 y 15 de los últimos 90 días, el primer
    respaldo con fecha igual o posterior (`limpiar_backups_antiguos`).
    Retorna la ruta absoluta del archivo generado.

    Con prefijo='emergencia' (04-04, D5) es el respaldo previo a restaurar: queda fuera de la
    rotación y se conserva solo el último.

    `tope_segundos` (06-02, D3) corta el volcado si pasa ese tiempo: lo usa solo la mantención
    diaria, que corre dentro de una petición y retiene al único worker. Sin valor (el botón de
    la pantalla de la base) el volcado no tiene tope. Al cortarse se borra el .sql parcial y se
    lanza `RespaldoExcedioTope`.
    """
    # 1. Obtener configuración de la BD
    db_config = settings.DATABASES['default']
    db_name = db_config['NAME']
    db_user = db_config['USER']
    db_password = db_config['PASSWORD']
    db_host = db_config['HOST']
    # db_port = db_config.get('PORT', '3306') # Opcional si usaras puerto no estándar

    # 2. Definir rutas y nombre de archivo
    backup_dir = os.path.join(settings.BASE_DIR, 'backups')
    timestamp = datetime.now().strftime('%d-%m-%Y_%H-%M-%S')
    filename = f"{prefijo}_{timestamp}.sql"
    filepath = os.path.join(backup_dir, filename)

    # Asegurar que el directorio exista (redundancia de seguridad)
    if not os.path.exists(backup_dir):
        os.makedirs(backup_dir)

    # 3. Construir el comando mysqldump
    # Nota: No usamos shell=True ni redirección '>' para evitar problemas de inyección
    # y manejo de caracteres especiales como '$' en el nombre de la BD.
    # Escribimos el archivo directamente desde Python.

    # IMPORTANTE: --no-tablespaces evita el error de permisos en PythonAnywhere
    # --set-gtid-purged=OFF evita problemas de metadatos al restaurar
    # La contraseña va en el archivo temporal de opciones, que debe ser el primer argumento (04-03, D1).
    try:
        with archivo_opciones_mysql(db_password) as opciones, open(filepath, 'w') as f:
            dump_cmd = [
                'mysqldump',
                f'--defaults-extra-file={opciones}',
                f'-h{db_host}',
                f'-u{db_user}',
                '--no-tablespaces',
                '--set-gtid-purged=OFF',
                db_name
            ]
            # Ejecutamos el comando y enviamos la salida (stdout) al archivo
            subprocess.run(dump_cmd, stdout=f, stderr=subprocess.PIPE, check=True,
                           timeout=tope_segundos)
    except subprocess.TimeoutExpired as e:
        # `run` ya mató a mysqldump; queda borrar lo que alcanzó a escribir (06-02, R2).
        _borrar_si_existe(filepath)
        raise RespaldoExcedioTope(f'El volcado pasó el tope de {tope_segundos} s y se cortó') from e
    except subprocess.CalledProcessError as e:
        # Si falla (ej: contraseña incorrecta), borramos el archivo vacío y lanzamos error
        _borrar_si_existe(filepath)
        raise Exception(f"Error al generar respaldo MySQL: {e.stderr.decode()}") from e
    except Exception:
        # 04-04, punto 5: ante cualquier otro fallo (sin mysqldump, disco) tampoco queda un .sql
        # vacío que la rotación cuente entre los cinco. La excepción sigue su curso.
        _borrar_si_existe(filepath)
        raise

    # 4. POLÍTICA DE ROTACIÓN (06-03, RDA-027): dos cajones, ver `limpiar_backups_antiguos`.
    limpiar_backups_antiguos(backup_dir, mantener=RESPALDOS_RECIENTES)

    # D5: del respaldo de emergencia se conserva solo el último.
    if filename.startswith(PREFIJO_EMERGENCIA):
        for anterior in glob.glob(os.path.join(backup_dir, f'{PREFIJO_EMERGENCIA}*.sql')):
            if os.path.basename(anterior) != filename:
                try:
                    os.remove(anterior)
                    logger.info("Respaldo de emergencia anterior eliminado: %s", anterior)
                except OSError:
                    logger.warning("Error al borrar el respaldo de emergencia %s", anterior, exc_info=True)

    return filepath

# ==========================================
# ROTACIÓN DE RESPALDOS (iteración 06-03, D1, RDA-027)
# ==========================================
PREFIJO_RESPALDO = 'respaldo'
DIAS_DE_CORTE = (1, 15)
RESPALDOS_RECIENTES = 5       # Cajón 1: los más recientes.
DIAS_DE_PROTECCION = 90       # Cajón 2: los cortes de los últimos 90 días (extremos incluidos).

# `<prefijo>_dd-mm-aaaa_HH-MM-SS.sql`, el nombre que da `generar_respaldo_mysql`. Solo estos nombres
# rotan: el de emergencia (04-04, D5) tiene su propia regla y todo lo demás ni se cuenta ni se borra.
#
# 06-04, bloque C (R12): `re.ASCII` (sin él, `\d` acepta dígitos de otros alfabetos) y `fullmatch`
# (con `$`, un salto de línea final también coincidía). Lo usa `momento_del_respaldo`.
_FECHA_Y_HORA = r'(\d{2})-(\d{2})-(\d{4})_(\d{2})-(\d{2})-(\d{2})\.sql'
_NOMBRE_DE_RESPALDO = re.compile(rf'{PREFIJO_RESPALDO}_{_FECHA_Y_HORA}', re.ASCII)

# Lo que la descarga acepta (06-04, D5): `respaldo_…` o `emergencia_…`, con el mismo cuidado. Es un patrón
# aparte: la rotación NO pasa a reconocer `emergencia_` (D3 de la 06-03).
_NOMBRE_DESCARGABLE = re.compile(rf'(?:{PREFIJO_RESPALDO}_|{PREFIJO_EMERGENCIA}){_FECHA_Y_HORA}', re.ASCII)


def _momento_del_nombre(patron, nombre):
    coincidencia = patron.fullmatch(nombre)
    if coincidencia is None:
        return None
    dia, mes, anio, hora, minuto, segundo = (int(valor) for valor in coincidencia.groups())
    try:
        return datetime(anio, mes, dia, hora, minuto, segundo)
    except ValueError:
        return None  # Una fecha u hora imposible: no es un respaldo nuestro.


def momento_del_respaldo(nombre):
    """Fecha y hora (de Chile, sin zona) que lleva el nombre de un respaldo; `None` si no es uno."""
    return _momento_del_nombre(_NOMBRE_DE_RESPALDO, nombre)


def momento_descargable(nombre):
    """Fecha y hora del nombre de un archivo que la pantalla puede entregar (`respaldo_…` o `emergencia_…`);
    `None` si el nombre no es de uno. Es la primera guarda de la descarga (06-04, P10 y D5)."""
    return _momento_del_nombre(_NOMBRE_DESCARGABLE, nombre)


def fecha_del_respaldo(nombre):
    """Fecha de Chile del nombre de un respaldo; `None` si el nombre no es de un respaldo."""
    momento = momento_del_respaldo(nombre)
    return None if momento is None else momento.date()


def corte_vigente(hoy):
    """El último corte (día 1 o 15) que ya pasó o es hoy, como fecha de Chile."""
    return date(hoy.year, hoy.month, 15 if hoy.day >= 15 else 1)


def cortes_de_la_ventana(hoy, dias=DIAS_DE_PROTECCION):
    """Los cortes (días 1 y 15) con `hoy - dias <= corte <= hoy`, del más antiguo al más reciente."""
    desde = hoy - timedelta(days=dias)
    cortes = []
    anio, mes = desde.year, desde.month
    while date(anio, mes, 1) <= hoy:
        cortes.extend(corte for corte in (date(anio, mes, dia) for dia in DIAS_DE_CORTE)
                      if desde <= corte <= hoy)
        anio, mes = (anio + 1, 1) if mes == 12 else (anio, mes + 1)
    return cortes


@dataclass(frozen=True)
class ClasificacionRespaldos:
    """Qué hace la rotación con cada archivo de `backups/`. Solo nombres: ninguna ruta ni contenido."""
    cajon_1: tuple      # Los más recientes, del más nuevo al más antiguo.
    cajon_2: tuple      # Protegidos por un corte (puede incluir archivos que también están en el cajón 1).
    a_borrar: tuple     # Los que no están en ningún cajón, del más antiguo al más nuevo.
    ignorados: tuple    # Nombres que no son de respaldo: ni se cuentan ni se borran.
    por_corte: dict     # Corte -> nombre del respaldo que lo protege, o `None` si no hay.


def clasificar_respaldos(respaldos, hoy, recientes=RESPALDOS_RECIENTES, dias=DIAS_DE_PROTECCION):
    """Decide qué conservar y qué borrar; no toca el disco. `respaldos` es un iterable de (nombre, bytes).

    Cajón 1: los `recientes` más recientes por la fecha y hora del nombre. Cajón 2: por cada corte de
    la ventana, el primer respaldo no vacío con fecha igual o posterior al corte. Se borra el resto.
    """
    reconocidos, ignorados = [], []
    for nombre, tamano in respaldos:
        momento = momento_del_respaldo(nombre)
        if momento is None:
            ignorados.append(nombre)
        else:
            reconocidos.append((momento, nombre, tamano))
    reconocidos.sort()

    cajon_1 = [nombre for _, nombre, _ in reconocidos[max(len(reconocidos) - recientes, 0):]]
    cajon_1.reverse()

    por_corte = {}
    for corte in cortes_de_la_ventana(hoy, dias):
        por_corte[corte] = next((nombre for momento, nombre, tamano in reconocidos
                                 if tamano > 0 and momento.date() >= corte), None)
    protegidos = {nombre for nombre in por_corte.values() if nombre is not None}

    conservados = set(cajon_1) | protegidos
    return ClasificacionRespaldos(
        cajon_1=tuple(cajon_1),
        cajon_2=tuple(nombre for _, nombre, _ in reconocidos if nombre in protegidos),
        a_borrar=tuple(nombre for _, nombre, _ in reconocidos if nombre not in conservados),
        ignorados=tuple(sorted(ignorados)),
        por_corte=por_corte,
    )


def listar_respaldos(directorio):
    """(nombre, bytes) de los archivos regulares de `directorio`, sin entrar en subcarpetas ni seguir
    enlaces. Solo mira nombres y tamaños; nunca abre un archivo. Sin carpeta: lista vacía."""
    archivos = []
    try:
        with os.scandir(directorio) as entradas:
            for entrada in entradas:
                try:
                    if entrada.is_symlink() or not entrada.is_file(follow_symlinks=False):
                        continue
                    archivos.append((entrada.name, entrada.stat(follow_symlinks=False).st_size))
                except FileNotFoundError:
                    continue  # Desapareció mientras se listaba: ya no hay nada que contar.
    except FileNotFoundError:
        return []  # Todavía no hay carpeta: no hay respaldos.
    return archivos


def limpiar_backups_antiguos(directorio, mantener=RESPALDOS_RECIENTES, hoy=None,
                             dias_de_proteccion=DIAS_DE_PROTECCION):
    """Rota los respaldos de `directorio` en dos cajones y devuelve la clasificación que aplicó.

    Cajón 1: los `mantener` más recientes. Cajón 2: por cada corte (día 1 y 15) de los últimos
    `dias_de_proteccion` días, el primer respaldo con fecha igual o posterior al corte. Se borra lo
    demás, empezando por lo más antiguo. Solo rotan los `respaldo_dd-mm-aaaa_HH-MM-SS.sql`: el de
    emergencia y cualquier otro archivo ni se cuentan ni se borran. `hoy` es el día de Chile.
    """
    if hoy is None:
        hoy = timezone.localdate()
    clasificacion = clasificar_respaldos(listar_respaldos(directorio), hoy, mantener, dias_de_proteccion)
    for nombre in clasificacion.a_borrar:
        ruta = os.path.join(directorio, nombre)
        try:
            os.remove(ruta)
        except FileNotFoundError:
            continue  # Otro proceso (una consola) ya lo borró: el resultado es el mismo.
        except OSError:
            logger.warning("Error al borrar respaldo antiguo %s", ruta, exc_info=True)
        else:
            logger.info("Respaldo antiguo eliminado: %s", ruta)
    return clasificacion

def restaurar_bd_mysql(ruta_archivo_sql):
    """
    Restaura la base de datos configurada en 'default' usando un archivo .sql.
    ADVERTENCIA: Esta acción sobrescribe los datos actuales con los del archivo.
    """
    # 1. Validar existencia del archivo
    if not os.path.exists(ruta_archivo_sql):
        raise FileNotFoundError(f"No se encontró el archivo de respaldo: {ruta_archivo_sql}")

    # 2. Obtener credenciales (Reutilizamos la lógica segura de settings)
    db_config = settings.DATABASES['default']
    db_name = db_config['NAME']
    db_user = db_config['USER']
    db_password = db_config['PASSWORD']
    db_host = db_config['HOST']

    # 3. Construir comando de restauración
    # Estructura: mysql --defaults-extra-file=<opciones> -h host -u user nombre_bd
    # La contraseña va en el archivo temporal de opciones, nunca en los argumentos (04-03, D1).
    # Nota: No pasamos el archivo aquí, lo pasaremos vía 'stdin' (entrada estándar)
    try:
        # Abrimos el archivo SQL en modo lectura
        with archivo_opciones_mysql(db_password) as opciones, open(ruta_archivo_sql, 'r') as f:
            restore_cmd = [
                'mysql',
                f'--defaults-extra-file={opciones}',
                f'-h{db_host}',
                f'-u{db_user}',
                db_name
            ]
            # Ejecutamos 'mysql' inyectándole el contenido del archivo como si escribiéramos en la consola
            # Esto evita el uso de 'shell=True' y es más seguro contra inyecciones
            subprocess.run(restore_cmd, stdin=f, check=True)

    except FileNotFoundError:
        # Este error ocurre si el sistema operativo no encuentra el ejecutable 'mysql'
        # Común en Windows si no está en las Variables de Entorno (PATH)
        raise Exception(
            "Error de Sistema: No se encontró el comando 'mysql'. "
            "Si estás en local (Windows), asegúrate de que la carpeta 'bin' de MySQL Server esté en tu PATH."
        )
    except subprocess.CalledProcessError as e:
        # Este error ocurre si MySQL intenta ejecutar el SQL y falla (ej: archivo corrupto)
        raise Exception(f"Error al ejecutar la restauración en MySQL: El proceso falló.")

    return True

# ==========================================
# GESTIÓN DE ESTADÍSTICAS (PESO BD)
# ==========================================

def obtener_peso_real_bd():
    """
    Consulta directamente a MySQL (information_schema) el peso real en disco
    de la base de datos (Datos + Índices).
    Retorna el valor en MB (float).
    """
    # Obtenemos el nombre real de la BD desde settings
    db_name = settings.DATABASES['default']['NAME']

    # Query técnica para sumar el tamaño de datos e índices de todas las tablas
    sql = """
          SELECT SUM(data_length + index_length)
          FROM information_schema.TABLES
          WHERE table_schema = %s \
          """

    with connection.cursor() as cursor:
        cursor.execute(sql, [db_name])
        resultado = cursor.fetchone()

    # Si hay resultado, convertimos Bytes a Megabytes
    if resultado and resultado[0]:
        bytes_total = resultado[0]
        mb_total = round(bytes_total / (1024 * 1024), 2)
        return mb_total

    return 0.00

def inicio_del_dia(dia):
    """Instante de las 00:00 de Chile del `dia` (una `date`), en la zona actual.

    Se construye la medianoche como fecha y se vuelve instante con `make_aware`, en lugar de
    sumar horas a un instante: así un cambio de horario no corre el borde (06-01).
    """
    return timezone.make_aware(datetime.combine(dia, time.min))


def limites_del_dia(dia):
    """Rango `[inicio, fin)` de instantes del día de Chile `dia`, para filtrar con __gte y __lt."""
    return inicio_del_dia(dia), inicio_del_dia(dia + timedelta(days=1))


def limites_del_mes(anio, mes):
    """Rango `[inicio, fin)` de instantes del mes de Chile."""
    siguiente = date(anio + 1, 1, 1) if mes == 12 else date(anio, mes + 1, 1)
    return inicio_del_dia(date(anio, mes, 1)), inicio_del_dia(siguiente)


def registrar_metricas_diarias():
    """
    Función inteligente:
    1. Verifica si YA registramos el peso HOY.
    2. Si NO, calcula el peso y guarda una foto del estado actual.
    3. Si SI, no hace nada (para no llenar la tabla de duplicados).
    """
    # 1. Check de duplicados: ¿ya hay una fila en el día de Chile? Rango de instantes, sin
    #    `__date` (AGENTS.md, regla 6; 06-01, AUD-01-006).
    inicio, fin = limites_del_dia(timezone.localdate())
    if HistorialBD.objects.filter(fecha_registro__gte=inicio, fecha_registro__lt=fin).exists():
        return False  # Ya se corrió hoy, no hacemos nada

    # 2. Calcular Peso Real
    peso_mb = obtener_peso_real_bd()

    # 3. Recopilar métricas de negocio
    total_pedidos = Pedido.objects.count()
    total_clientes = Cliente.objects.count()
    total_cotizaciones = Cotizacion.objects.count()
    total_productos = Producto.objects.count()

    # 4. Guardar la "foto" en el historial
    HistorialBD.objects.create(
        tamano_mb=peso_mb,
        total_pedidos=total_pedidos,
        total_clientes=total_clientes,
        total_cotizaciones=total_cotizaciones,
        total_productos=total_productos
    )

    return True  # Se creó un nuevo registro exitosamente