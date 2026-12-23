"""Íconos SVG propios: `{% icono 'nombre' 'clases' %}` (iteración 08-06, D4 = A y D5 = A).

El dibujo sale de `static/icons/<nombre>.svg`, se lee una vez por proceso y se escribe dentro de la
página, en un <span> que lleva las mismas clases que llevaba el ícono de la tipografía: el color lo da
`currentColor` y el tamaño, el `font-size` de la caja (`.icono` en `index.css`). El ícono es decorativo
(`aria-hidden`) salvo que se le dé una `etiqueta`, que lo vuelve una imagen con nombre.

La etiqueta no puede romper una pantalla, ni la de error 500: con un nombre raro o sin archivo deja la
caja vacía y lo registra.
"""
import logging
import re
from functools import lru_cache
from pathlib import Path

from django import template
from django.utils.html import format_html, format_html_join
from django.utils.safestring import mark_safe

logger = logging.getLogger(__name__)
register = template.Library()

# Desde la ubicación de este módulo y no desde `settings.BASE_DIR`, que las pruebas reemplazan.
CARPETA_DE_ICONOS = Path(__file__).resolve().parents[2] / 'static' / 'icons'
NOMBRE_VALIDO = re.compile(r'[a-z0-9-]+')
ESTADOS = {
    'normal': mark_safe(' data-icono-normal'),
    'procesando': mark_safe(' data-icono-procesando'),
}


@lru_cache(maxsize=None)
def _dibujo(nombre):
    """El SVG ya revisado por las guardias (G29). Un error no queda en la memoria: se reintenta."""
    return mark_safe((CARPETA_DE_ICONOS / f'{nombre}.svg').read_text(encoding='utf-8').strip())


@register.simple_tag
def icono(nombre, clases='', *, etiqueta='', titulo='', estado=''):
    nombre = str(nombre)
    atributos = [('class', f'icono {clases}'.strip())]
    dibujo = ''
    if NOMBRE_VALIDO.fullmatch(nombre):
        atributos.append(('data-icono', nombre))
        try:
            dibujo = _dibujo(nombre)
        except (OSError, UnicodeDecodeError):
            logger.exception('No se pudo leer el ícono «%s»', nombre)
    else:
        logger.error('Nombre de ícono no válido: %r', nombre)
    if etiqueta:
        atributos += [('role', 'img'), ('aria-label', etiqueta)]
    else:
        atributos.append(('aria-hidden', 'true'))
    if titulo:
        atributos.append(('title', titulo))
    return format_html('<span{}{}>{}</span>', format_html_join('', ' {}="{}"', atributos),
                       ESTADOS.get(estado, ''), dibujo)
