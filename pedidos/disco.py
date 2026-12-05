"""Medición del disco de solo lectura (iteración 06-03, D2, D4, D5 y RDA-027).

Mide cuánto ocupan `backups/`, `media/` y `media/referencias/` (esta última está dentro de `media/`
y no se cuenta dos veces), calcula el porcentaje de la cuota de 512 MiB y, si hay base fija, el nivel
(amarillo desde el 70 %, rojo desde el 85 %). La orden `python manage.py medir_disco` la muestra; la
pantalla de la base es de la 06-04.

Reglas:

- **Solo lectura.** Mira nombres y tamaños; no abre ningún archivo, no escribe en el disco ni en la
  base, no deja eventos (RDA-008) y no escribe líneas de registro en el camino normal (P6). Un fallo
  inesperado sí deja `logger`, como pide la regla 8.4.
- **Es un piso.** No incluye el código, el entorno ni la caché. La base MySQL (V1) y los registros de
  PythonAnywhere (V2) no cuentan contra la cuota (medido el 2026-12-05). Por eso el porcentaje se
  calcula sobre lo medido más una **base fija** (P12 = B), constante fijada en la fase 2 con la cifra
  del panel. Si valiera `None` **no se calcula el nivel**: nunca un «normal» falso.
- **Tope de tiempo** (P7): si el recorrido pasa el tope, se corta y el resultado queda `completa=False`
  (sigue siendo un piso) y **sin nivel**. Con `TOPE_MEDICION_SEGUNDOS = None` no corta.
- **Nivel solo referencial fuera de producción:** la base fija es la de producción; en la réplica o en
  una máquina de desarrollo el porcentaje y el nivel no describen ningún disco real.
- **Enteros para los umbrales:** `usado * 100 >= cuota * 70`, sin decimales, para que el borde exacto
  caiga donde debe.
- No corre en la mantención diaria ni en ninguna petición (aviso 3 y 5 de la redacción de la 06-03).
"""
import logging
import os
import time
from dataclasses import dataclass

from django.conf import settings
from django.db import DatabaseError
from django.utils import timezone

from .utils import ClasificacionRespaldos, clasificar_respaldos, listar_respaldos, obtener_peso_real_bd

logger = logging.getLogger(__name__)

MIB = 1024 * 1024
CUOTA_BYTES = 512 * MIB          # Cuota del plan gratuito (AGENTS.md, sección 4).
UMBRAL_AMARILLO = 70             # Porcentaje de la cuota desde el que el nivel es amarillo.
UMBRAL_ROJO = 85                 # Porcentaje de la cuota desde el que el nivel es rojo.

NORMAL = 'normal'
AMARILLO = 'amarillo'
ROJO = 'rojo'

# Constantes de la fase 2 (2026-12-05), fijadas con mediciones del desarrollador:
#
# - Tope de tiempo del recorrido, en segundos (P7): 2,0, dicho por el desarrollador. Medido: 11
#   corridas en la réplica (la primera, en frío, 0,155 s; las otras diez, 0,012 a 0,014 s). La réplica no
#   trae `media/`. En producción solo se midió con `find` y `du` (6 archivos en `backups/` y 10 en `media/`);
#   no se cronometró `medir_disco` allí. Es un margen de más de 10 veces sobre la corrida en frío local.
# - Base fija en bytes (P12 = B): lo que cuenta la cuenta y la orden no recorre (código, entorno y caché,
#   por ejemplo `~/.cache`, 32 MiB). Es el uso del panel de PythonAnywhere menos el total medido a la misma
#   hora, ambos de producción con `v6.2` el 2026-12-05 (20:24 UTC):
#       panel: 206,1 «MB» de 512,0 y `du -sk ~` = 211.020 KiB = 216.084.480 bytes (206,07 MiB: el panel
#       rotula «MB» pero cuenta en MiB);
#       medido: `backups/` 8.170.235 + `media/` 2.741.807 = 10.912.042 bytes (bytes aparentes);
#       base fija = 216.084.480 - 10.912.042 = 205.172.438 bytes (195,7 MiB).
#   La base MySQL no entra en la cuota (V1) ni los registros de `/var/log` (V2): el panel coincide con
#   `du` del directorio personal más `/tmp`. Revísala en cada despliegue: si el panel y (base fija + medido)
#   difieren en más de 2 MiB, hay que recalibrarla (docs/operacion/mantencion-diaria.md, sección 8).
#   Aviso: `du` cuenta bloques y la orden bytes aparentes, así que la medición subestima unos 2 KiB por
#   cada archivo chico nuevo de `media/`; la base fija absorbe la diferencia de hoy, no la de mañana.
TOPE_MEDICION_SEGUNDOS = 2.0
BASE_FIJA_BYTES = 205_172_438

_CONSTANTE = object()   # «Usa el valor de la constante del módulo»; `None` ya significa «sin valor».


def nivel_de(usado, cuota=CUOTA_BYTES):
    """Nivel del uso (`usado` y `cuota` en bytes enteros): rojo desde 85 %, amarillo desde 70 %."""
    if usado * 100 >= cuota * UMBRAL_ROJO:
        return ROJO
    if usado * 100 >= cuota * UMBRAL_AMARILLO:
        return AMARILLO
    return NORMAL


def formatear_numero(valor, decimales=0):
    """Número a la chilena: punto de miles y coma decimal (`1.234,5`)."""
    texto = f'{valor:,.{decimales}f}'
    return texto.replace(',', '\0').replace('.', ',').replace('\0', '.')


def formatear_mib(bytes_):
    return f'{formatear_numero(bytes_ / MIB, 1)} MiB'


@dataclass
class UsoCarpeta:
    bytes: int = 0
    archivos: int = 0


@dataclass
class MedicionDisco:
    backups: UsoCarpeta
    media: UsoCarpeta
    referencias: UsoCarpeta          # Está dentro de `media/`.
    reparto: ClasificacionRespaldos  # Vista previa de la rotación; no se borra nada.
    total_medido: int                # backups + media, en bytes.
    cuota: int
    porcentaje_medido: float         # Solo lo medido, como porcentaje de la cuota.
    base_fija: int | None
    usado: int | None                # total_medido + base_fija; `None` sin base fija.
    porcentaje: float | None
    nivel: str | None                # `None` sin base fija o con la medición incompleta: no se calcula.
    completa: bool
    segundos: float
    peso_base_mib: float | None      # Informativo; no entra en el porcentaje (P8).
    hoy: object


class _Recorrido:
    """Cuenta bytes y archivos de un árbol, con tope de tiempo y un subárbol aparte."""

    def __init__(self, reloj, limite, aparte=None):
        self.reloj = reloj
        self.limite = limite
        self.aparte = aparte
        self.total = UsoCarpeta()
        self.subtotal = UsoCarpeta()
        self.completa = True

    def vencido(self):
        return self.limite is not None and self.reloj() >= self.limite

    def sumar(self, tamano, en_aparte):
        self.total.bytes += tamano
        self.total.archivos += 1
        if en_aparte:
            self.subtotal.bytes += tamano
            self.subtotal.archivos += 1


def _recorrer(ruta, estado, en_aparte=False):
    try:
        with os.scandir(ruta) as entradas:
            for entrada in entradas:
                if estado.vencido():
                    estado.completa = False
                    return
                try:
                    if entrada.is_symlink():
                        continue  # No se siguen enlaces: no se cuenta lo que está fuera de la carpeta.
                    if entrada.is_dir(follow_symlinks=False):
                        _recorrer(entrada.path, estado, en_aparte or entrada.path == estado.aparte)
                        if not estado.completa:
                            return
                        continue
                    tamano = entrada.stat(follow_symlinks=False).st_size
                except FileNotFoundError:
                    continue  # Desapareció a mitad del recorrido: ya no ocupa nada.
                estado.sumar(tamano, en_aparte)
    except FileNotFoundError:
        return  # La carpeta no existe: vale 0.
    except OSError:
        estado.completa = False
        logger.warning('medir_disco: no se pudo leer una carpeta; la medición queda incompleta',
                       exc_info=True)


def medir_disco(base_dir=None, hoy=None, tope_segundos=_CONSTANTE, base_fija=_CONSTANTE,
                cuota=CUOTA_BYTES, reloj=time.monotonic, incluir_base=True):
    """Mide el disco (solo lectura) y devuelve una `MedicionDisco`. Ver el docstring del módulo."""
    base_dir = settings.BASE_DIR if base_dir is None else base_dir
    hoy = timezone.localdate() if hoy is None else hoy
    tope = TOPE_MEDICION_SEGUNDOS if tope_segundos is _CONSTANTE else tope_segundos
    base_fija = BASE_FIJA_BYTES if base_fija is _CONSTANTE else base_fija

    inicio = reloj()
    limite = None if tope is None else inicio + tope
    carpeta_backups = os.path.join(str(base_dir), 'backups')
    carpeta_media = os.path.join(str(base_dir), 'media')

    en_backups = _Recorrido(reloj, limite)
    _recorrer(carpeta_backups, en_backups)
    en_media = _Recorrido(reloj, limite, aparte=os.path.join(carpeta_media, 'referencias'))
    _recorrer(carpeta_media, en_media)

    reparto = clasificar_respaldos(listar_respaldos(carpeta_backups), hoy)

    peso_base = None
    if incluir_base:
        try:
            peso_base = obtener_peso_real_bd()
        except DatabaseError:
            logger.exception('medir_disco: no se pudo leer el tamaño de la base')

    total = en_backups.total.bytes + en_media.total.bytes
    completa = en_backups.completa and en_media.completa
    usado = None if base_fija is None else total + base_fija
    # Un recorrido cortado es un piso aún más bajo: no se declara un nivel (un «normal» sería falso).
    nivel = None if usado is None or not completa else nivel_de(usado, cuota)
    return MedicionDisco(
        backups=en_backups.total, media=en_media.total, referencias=en_media.subtotal,
        reparto=reparto, total_medido=total, cuota=cuota,
        porcentaje_medido=total * 100 / cuota,
        base_fija=base_fija, usado=usado,
        porcentaje=None if usado is None else usado * 100 / cuota,
        nivel=nivel,
        completa=completa,
        segundos=reloj() - inicio,
        peso_base_mib=peso_base,
        hoy=hoy,
    )
