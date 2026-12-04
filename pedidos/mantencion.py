"""Mantención diaria: métricas, purga de eventos y respaldo (iteración 06-02, RDA-009 y RDA-026).

Un solo punto de entrada para los dos disparadores:

- `mantencion_si_corresponde`: lo llama el panel (`dashboard`). Ejecuta los tres pasos solo en la
  primera visita del día de Chile; las siguientes no hacen nada (una consulta de lectura).
- `ejecutar_mantencion`: lo llama la orden `mantencion_diaria` desde una consola. No mira la
  «primera visita»: cada paso ya es idempotente por sí mismo (la fila de `HistorialBD` del día, la
  purga que no encuentra nada y la marca del corte en `backups/`).

Los pasos corren en orden métricas → purga → respaldo (lo más caro al final: si falla o se corta,
lo barato ya quedó hecho) y cada uno está aislado: un fallo queda en `server.log` con su traza y
no impide los otros ni rompe el panel (AGENTS.md, regla 8.4). La ejecución se registra en el
registrador `pedidos.mantencion`: inicio, resultado de cada paso con su tiempo, y fin con el tiempo
de pared y la CPU (D4 = A, RDA-026: sin tipos de evento nuevos). El único evento es
`respaldo_generado`, sin usuario, por cada respaldo automático.

Respaldo (D2 = A y decisiones del 2026-12-03): el calendario son los días 1 y 15. En vez de mirar
solo si «hoy» es 1 o 15, el paso mira cuál fue el último corte (el 1 o el 15 más reciente que ya
pasó) y si en `backups/` hay un respaldo, manual o automático, con fecha en el nombre igual o
posterior. Si no hay, respalda: así un corte en que nadie abrió el panel se pone al día en la
primera visita posterior. Un solo intento por día de Chile (el que hace la primera visita): si el
volcado se corta, el corte queda pendiente para la visita del día siguiente.
"""
import logging
import os
import re
import time
from dataclasses import dataclass, field
from datetime import date

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from .eventos import RETENCION_EVENTOS_DIAS, purgar_eventos, registrar_evento
from .models import HistorialBD
from .utils import RespaldoExcedioTope, generar_respaldo_mysql, limites_del_dia, registrar_metricas_diarias

try:
    import resource  # Solo existe en Linux y macOS (PythonAnywhere); en Windows no.
except ImportError:  # pragma: no cover - depende del sistema operativo
    resource = None

logger = logging.getLogger('pedidos.mantencion')

# Fijados por el desarrollador el 2026-12-04 (06-02, D3), después de medir el volcado:
#   - réplica local (15 corridas con `docker exec`): de 0,281 a 0,371 s, promedio 0,302 s. Es un piso:
#     MySQL corre en la misma máquina, sin la red hacia PythonAnywhere;
#   - producción (una sola corrida, con v6.1, `generar_respaldo_mysql()`): 2,359 s. Referencias de
#     noviembre: 0,861 s y 1,994 s.
# Con un solo dato de producción, el tope es amplio a propósito (unas 6 veces la corrida medida): corta
# un volcado trabado, no uno lento. Revísalos si el volcado crece (hoy 1,6 MB) o si el tiempo de la
# primera visita, que queda en `server.log`, se acerca al umbral.
TOPE_VOLCADO_SEGUNDOS = 15             # Segundos tras los cuales se corta el volcado de la mantención.
UMBRAL_PRIMERA_VISITA_SEGUNDOS = 5     # Segundos de la mantención de la primera visita que se consideran lentos.

# Resultado de un paso.
HECHO = 'hecho'
NO_CORRESPONDE = 'no corresponde hoy'
FALLIDO = 'fallido'

DIAS_DE_CORTE = (1, 15)
PREFIJO_RESPALDO = 'respaldo'
# `<prefijo>_dd-mm-aaaa_HH-MM-SS.sql`, el nombre que da `generar_respaldo_mysql`. Solo cuentan los
# `respaldo_`: el de emergencia (previo a restaurar) y los de medición no cubren el corte.
_NOMBRE_DE_RESPALDO = re.compile(
    rf'^{PREFIJO_RESPALDO}_(\d{{2}})-(\d{{2}})-(\d{{4}})_\d{{2}}-\d{{2}}-\d{{2}}\.sql$'
)


@dataclass
class ResultadoPaso:
    nombre: str
    estado: str
    detalle: str = ''
    cantidad: int | None = None
    segundos: float = 0.0


@dataclass
class ResultadoMantencion:
    dia: date
    pasos: dict = field(default_factory=dict)
    segundos: float = 0.0
    cpu: float | None = None
    cpu_incluye_hijos: bool = False

    @property
    def fallo_algun_paso(self):
        return any(paso.estado == FALLIDO for paso in self.pasos.values())


# ---------------------------------------------------------------------------
# Corte de respaldo y su marca en backups/
# ---------------------------------------------------------------------------
def corte_vigente(hoy):
    """El último corte (día 1 o 15) que ya pasó o es hoy, como fecha de Chile."""
    return date(hoy.year, hoy.month, 15 if hoy.day >= 15 else 1)


def _fecha_del_respaldo(nombre):
    """Fecha de Chile que lleva el nombre de un respaldo; `None` si el nombre no es de un respaldo."""
    coincidencia = _NOMBRE_DE_RESPALDO.match(nombre)
    if coincidencia is None:
        return None
    dia, mes, anio = (int(valor) for valor in coincidencia.groups())
    try:
        return date(anio, mes, dia)
    except ValueError:
        return None  # Un nombre con fecha imposible no es un respaldo nuestro.


def hay_respaldo_desde(corte):
    """¿Hay en `backups/` un respaldo con fecha en el nombre igual o posterior al `corte`?

    La marca es el archivo mismo, no el evento `respaldo_generado`: `registrar_evento` absorbe sus
    errores (R9) y un evento perdido repetiría el respaldo. La rotación por cantidad conserva los 5
    más recientes, así que el más reciente, que es el que marca el corte, nunca se la lleva.
    """
    directorio = os.path.join(settings.BASE_DIR, 'backups')
    try:
        nombres = os.listdir(directorio)
    except FileNotFoundError:
        return False  # Todavía no hay carpeta: no hay respaldos.
    return any((fecha := _fecha_del_respaldo(nombre)) is not None and fecha >= corte for nombre in nombres)


# ---------------------------------------------------------------------------
# Pasos: cada uno devuelve (estado, detalle, cantidad) o lanza una excepción
# ---------------------------------------------------------------------------
def _paso_metricas(hoy, forzar_respaldo):
    if registrar_metricas_diarias():
        return HECHO, 'fila creada', None
    return NO_CORRESPONDE, 'ya existía la fila del día', None


def _paso_purga(hoy, forzar_respaldo):
    # El borrado va en su propio `atomic` y la captura de un fallo, fuera (regla 8.3): si algo
    # falla, no queda nada a medias.
    with transaction.atomic():
        eliminados = purgar_eventos(RETENCION_EVENTOS_DIAS, timezone.now())
    return HECHO, f'{eliminados} evento(s) eliminado(s)', eliminados


def _paso_respaldo(hoy, forzar_respaldo):
    corte = corte_vigente(hoy)
    if not forzar_respaldo and hay_respaldo_desde(corte):
        return NO_CORRESPONDE, f'el corte del {corte:%d-%m-%Y} ya tiene respaldo', None
    try:
        ruta = generar_respaldo_mysql(tope_segundos=TOPE_VOLCADO_SEGUNDOS)
    except RespaldoExcedioTope:
        # Un corte por el tope es una condición esperada, no un error de programa: `generar_respaldo_mysql`
        # ya mató a `mysqldump` y borró el .sql parcial. Se deja una línea legible, sin traza, y el
        # corte sigue sin marca: se reintenta en la primera visita del día siguiente (un intento por día).
        logger.warning('mantencion_diaria: el volcado pasó el tope de %s s y se cortó; el corte del %s '
                       'queda pendiente para la primera visita del día siguiente',
                       TOPE_VOLCADO_SEGUNDOS, f'{corte:%d-%m-%Y}')
        return (FALLIDO, f'cortado por el tope de {TOPE_VOLCADO_SEGUNDOS} s; '
                         f'el corte del {corte:%d-%m-%Y} queda pendiente', None)
    nombre = os.path.basename(ruta)
    # Evento de sistema (sin usuario): solo el nombre del archivo, sin rutas ni datos de negocio.
    registrar_evento('respaldo_generado', None, 'respaldo', None,
                     f'Origen: mantencion_diaria · Respaldo {nombre} generado')
    motivo = 'forzado' if forzar_respaldo else f'corte del {corte:%d-%m-%Y}'
    return HECHO, f'{nombre} ({motivo})', None


PASOS = (('metricas', _paso_metricas), ('purga', _paso_purga), ('respaldo', _paso_respaldo))


# ---------------------------------------------------------------------------
# Medición: tiempo de pared y CPU (con procesos hijos donde se puede)
# ---------------------------------------------------------------------------
def _cpu_total():
    """CPU del proceso más la de sus hijos terminados (el volcado corre en un hijo), en segundos.

    `time.process_time()` no cuenta a los hijos. `resource` no existe en Windows: ahí solo se mide
    el proceso y `ResultadoMantencion.cpu_incluye_hijos` queda en False.
    """
    cpu = time.process_time()
    if resource is not None:
        hijos = resource.getrusage(resource.RUSAGE_CHILDREN)
        cpu += hijos.ru_utime + hijos.ru_stime
    return cpu


def _ejecutar_paso(nombre, funcion, hoy, forzar_respaldo, request):
    inicio = time.perf_counter()
    try:
        estado, detalle, cantidad = funcion(hoy, forzar_respaldo)
    except Exception:  # noqa: BLE001
        # Captura amplia permitida (AGENTS.md, regla 8.4): el paso corre dentro de una petición
        # y no puede hacer fallar al usuario. Siempre queda en el registro, con su traza.
        extra = {'request': request} if request is not None else None
        logger.exception('mantencion_diaria: falló el paso %s', nombre, extra=extra)
        estado, detalle, cantidad = FALLIDO, 'falló; el detalle quedó en el registro del servidor', None
    paso = ResultadoPaso(nombre, estado, detalle, cantidad, time.perf_counter() - inicio)
    logger.info('mantencion_diaria: paso %s: %s (%s) en %.2f s', nombre, estado, detalle, paso.segundos)
    return paso


def ejecutar_mantencion(forzar_respaldo=False, request=None):
    """Ejecuta los tres pasos, aislados, y devuelve un `ResultadoMantencion`. Nunca lanza.

    `forzar_respaldo` respalda aunque el corte ya esté cubierto (lo usa la orden manual, por
    ejemplo el día 0 de un despliegue); las métricas y la purga siguen sus propias reglas.
    """
    hoy = timezone.localdate()
    resultado = ResultadoMantencion(dia=hoy, cpu_incluye_hijos=resource is not None)
    logger.info('mantencion_diaria: inicio (día de Chile %s)', hoy.isoformat())
    inicio = time.perf_counter()
    cpu_inicial = _cpu_total()

    for nombre, funcion in PASOS:
        resultado.pasos[nombre] = _ejecutar_paso(nombre, funcion, hoy, forzar_respaldo, request)

    resultado.segundos = time.perf_counter() - inicio
    resultado.cpu = _cpu_total() - cpu_inicial
    cpu_de = 'con procesos hijos' if resultado.cpu_incluye_hijos else 'sin procesos hijos'
    logger.info('mantencion_diaria: fin; tiempo %.2f s; CPU %.2f s (%s)', resultado.segundos, resultado.cpu, cpu_de)
    umbral = UMBRAL_PRIMERA_VISITA_SEGUNDOS
    if umbral is not None and resultado.segundos > umbral:
        logger.warning('mantencion_diaria: la visita tardó %.2f s y pasó el umbral de %.2f s',
                       resultado.segundos, umbral)
    return resultado


def mantencion_si_corresponde(request=None):
    """Ejecuta la mantención solo en la primera visita del día de Chile; `None` si no corresponde.

    La marca de «ya se ejecutó hoy» es la fila de `HistorialBD` del día (RDA-009): la crea el paso
    de métricas, así que desde la segunda visita esto cuesta una consulta de lectura. Nunca lanza:
    el panel no puede fallar por la mantención (regla 8.4).
    """
    try:
        inicio, fin = limites_del_dia(timezone.localdate())
        if HistorialBD.objects.filter(fecha_registro__gte=inicio, fecha_registro__lt=fin).exists():
            return None
        return ejecutar_mantencion(request=request)
    except Exception:  # noqa: BLE001
        # Captura amplia permitida (regla 8.4): ver `_ejecutar_paso`.
        extra = {'request': request} if request is not None else None
        logger.exception('mantencion_diaria: falló la comprobación de la primera visita del día', extra=extra)
        return None
