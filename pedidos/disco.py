"""Medición del disco de solo lectura (iteración 06-03, D2, D4, D5 y RDA-027).

Mide cuánto ocupan `backups/`, `media/` y `media/referencias/` (esta última está dentro de `media/`
y no se cuenta dos veces), calcula el porcentaje de la cuota de 512 MiB y, si hay base fija, el nivel
(amarillo desde el 70 %, rojo desde el 85 %). La orden `python manage.py medir_disco` la muestra; la
pantalla de la base es de la 06-04.

Reglas:

- **Solo lectura.** Mira nombres y tamaños; no abre ningún archivo, no escribe en el disco ni en la
  base, no deja eventos (RDA-008) y no escribe líneas de registro en el camino normal (P6). Un fallo
  inesperado sí deja `logger`, como pide la regla 8.4.
- **Es un piso.** No incluye el código, el entorno ni la caché, ni los registros de PythonAnywhere
  (V2) y no se sabe si la base cuenta contra la cuota (V1). Por eso el porcentaje se calcula sobre
  lo medido más una **base fija** (P12 = B), constante que se fija en la fase 2 con la cifra del
  panel. Mientras valga `None` **no se calcula el nivel**: nunca un «normal» falso.
- **Tope de tiempo** (P7): si el recorrido pasa el tope, se corta y el resultado queda `completa=False`
  (sigue siendo un piso). `TOPE_MEDICION_SEGUNDOS` vale `None` hasta la fase 2 y entonces no corta.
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

# Fase 2 (los fija el desarrollador con mediciones; mientras valgan `None` no cortan ni calculan):
#   - tope de tiempo del recorrido, en segundos (P7): tras ≥ 10 corridas de `medir_disco` en la
#     réplica y 3 en producción. La réplica no trae `media/`, así que ese tiempo solo sale de producción;
#   - base fija en bytes (P12 = B): lo que usa la cuenta y la orden no recorre (código, entorno, caché).
#     Es la cifra de uso del panel de PythonAnywhere menos el total medido en el mismo momento.
TOPE_MEDICION_SEGUNDOS = None
BASE_FIJA_BYTES = None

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
    nivel: str | None                # `None` si no hay base fija: no se calcula.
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
    usado = None if base_fija is None else total + base_fija
    return MedicionDisco(
        backups=en_backups.total, media=en_media.total, referencias=en_media.subtotal,
        reparto=reparto, total_medido=total, cuota=cuota,
        porcentaje_medido=total * 100 / cuota,
        base_fija=base_fija, usado=usado,
        porcentaje=None if usado is None else usado * 100 / cuota,
        nivel=None if usado is None else nivel_de(usado, cuota),
        completa=en_backups.completa and en_media.completa,
        segundos=reloj() - inicio,
        peso_base_mib=peso_base,
        hoy=hoy,
    )
