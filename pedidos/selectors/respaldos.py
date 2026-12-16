"""Selector de la lista de respaldos (07-02, D3): lee nombres, tamaños y eventos; no abre ni escribe nada.

`filas_de_respaldos`, `_origenes_de_respaldos` y `_texto_de_rotacion`, con sus constantes, salieron de
`pedidos/views/respaldos.py` sin cambios (06-04, bloque C). Las vistas de la base de datos siguen
usando `listar_respaldos`, `registrar_evento` y `open` desde su propio módulo: las pruebas parchan esos
nombres allí y no deben cambiar.
"""
from datetime import datetime, timedelta

from django.utils import timezone

from ..disco import formatear_mib
from ..models import RegistroEvento
from ..utils import (PREFIJO_EMERGENCIA, clasificar_respaldos, listar_respaldos, momento_del_respaldo,
                     momento_descargable)

# 06-04, bloque C. Hasta dónde se busca el evento que dice quién generó un respaldo (P9). Un evento más
# antiguo ya no cuenta: el archivo se muestra «Sin registro de origen».
DIAS_DE_EVENTOS_DE_RESPALDO = 400
ORIGEN_MANTENCION = 'Mantención diaria'
ORIGEN_MANUAL = 'Manual'
ORIGEN_SIN_REGISTRO = 'Sin registro de origen'
ORIGEN_EMERGENCIA = 'Previo a una restauración'
TEXTO_CAJON_1 = 'Cajón 1'
TEXTO_A_BORRAR = 'Se borraría en la próxima rotación'
TEXTO_FUERA_DE_LA_ROTACION = 'Fuera de la rotación'
TEXTO_EMERGENCIA = 'Fuera de los cajones: se conserva solo el último'


def _origenes_de_respaldos(nombres):
    """Origen de cada nombre de `nombres` según el evento `respaldo_generado`: una sola consulta.

    Sin usuario es la mantención diaria; con usuario, el botón (límites en la iteración 06-04, P9). El
    nombre se busca dentro del resumen del evento. Sin evento, el nombre no figura en el resultado.
    """
    if not nombres:
        return {}
    desde = timezone.now() - timedelta(days=DIAS_DE_EVENTOS_DE_RESPALDO)
    eventos = (RegistroEvento.objects.filter(tipo='respaldo_generado', momento__gte=desde)
               .order_by('-momento').values_list('resumen', 'usuario_id'))
    origenes = {}
    for resumen, usuario_id in eventos:
        for nombre in nombres:
            if nombre not in origenes and nombre in resumen:
                origenes[nombre] = ORIGEN_MANUAL if usuario_id else ORIGEN_MANTENCION
    return origenes


def _texto_de_rotacion(nombre, clasificacion, cortes_de):
    """«Cajón 1», «Protegido por el corte del …» y «Se borraría …», como los decide `clasificar_respaldos`."""
    partes = []
    if nombre in clasificacion.cajon_1:
        partes.append(TEXTO_CAJON_1)
    cortes = sorted(cortes_de.get(nombre, ()))
    if cortes:
        texto = f'Protegido por el corte del {cortes[-1]:%d-%m-%Y}'
        if len(cortes) > 1:
            resto = len(cortes) - 1
            texto += f' y {resto} corte{"s" if resto > 1 else ""} más'
        partes.append(texto)
    if not partes:
        partes.append(TEXTO_A_BORRAR if nombre in clasificacion.a_borrar else TEXTO_FUERA_DE_LA_ROTACION)
    return ' · '.join(partes)


def filas_de_respaldos(directorio, hoy):
    """Las filas de la lista de respaldos: fecha del nombre, tamaño, origen y lugar en la rotación (06-04, P8).

    Solo lee nombres y tamaños (`listar_respaldos`) y una vez los eventos; no abre ni escribe nada. Primero
    los respaldos reconocidos, del más reciente al más antiguo; después los `emergencia_`; al final lo que
    no es de respaldo. `emergencia_` no entra en la rotación (D5 de la 04-04 y de la 06-04).
    """
    archivos = listar_respaldos(directorio)
    clasificacion = clasificar_respaldos(archivos, hoy)
    cortes_de = {}
    for corte, protegido in clasificacion.por_corte.items():
        if protegido is not None:
            cortes_de.setdefault(protegido, []).append(corte)
    reconocidos = [nombre for nombre, _ in archivos if momento_del_respaldo(nombre) is not None]
    origenes = _origenes_de_respaldos(reconocidos)

    filas = []
    for nombre, tamano in archivos:
        if not nombre.endswith('.sql'):
            continue  # `.gitkeep` y lo que no es un volcado no se lista (como antes).
        momento = momento_del_respaldo(nombre)
        emergencia = momento is None and nombre.startswith(PREFIJO_EMERGENCIA) \
            and momento_descargable(nombre) is not None
        if emergencia:
            momento, grupo = momento_descargable(nombre), 1
            origen, rotacion = ORIGEN_EMERGENCIA, TEXTO_EMERGENCIA
        elif momento is not None:
            grupo = 0
            origen = origenes.get(nombre, ORIGEN_SIN_REGISTRO)
            rotacion = _texto_de_rotacion(nombre, clasificacion, cortes_de)
        else:
            grupo, origen, rotacion = 2, '—', TEXTO_FUERA_DE_LA_ROTACION
        filas.append({
            'nombre': nombre, 'momento': momento, 'grupo': grupo,
            'fecha_texto': f'{momento:%d-%m-%Y %H:%M}' if momento else '—',
            'tamano_texto': formatear_mib(tamano), 'origen': origen, 'rotacion': rotacion,
            # El color de la insignia; el texto de `rotacion` y el ícono dicen lo mismo (no solo color).
            'tono': 'borrar' if rotacion == TEXTO_A_BORRAR else
                    'conserva' if grupo == 0 else 'fuera',
            'descargable': momento is not None, 'emergencia': emergencia,
        })
    filas.sort(key=lambda fila: fila['nombre'])
    filas.sort(key=lambda fila: fila['momento'] or datetime.min, reverse=True)
    filas.sort(key=lambda fila: fila['grupo'])
    return filas
