"""Resumidor de la medición del navegador (iteración 08-01, paso 5; supuesto S8, método M12).

Para qué sirve: cada carga de página medida con Playwright MCP deja un archivo `m-*.json` en
`.playwright-mcp/` (la salida del script de M8). Este script **lee esos archivos y calcula las tablas**: las
medianas no se sacan a ojo ni a mano, para que la 08-09 haga exactamente la misma cuenta que la 08-01.

De solo lectura y sin dependencias (biblioteca estándar: `json`, `statistics`, `pathlib`). No abre la base de
datos ni la red, no escribe ningún archivo y solo mira los archivos que se llaman `m-*.json`.

Nombre de cada archivo: `m-<vista>-<modo>-<estado>-<n>.json`, con
    vista:  R (acceso), V1 (detalle de pedido), V2 (listado), V3 (Trabajo Semanal) o V4 (Nuevo pedido)
    modo:   claro u oscuro
    estado: tibia (n = número de carga; el 0 es el calentamiento y no cuenta) o fria (n = número de sesión)
    -rN:    sufijo opcional de la tanda (M7: si una celda tuvo mucho ruido se repite una vez y se informan las
            dos tandas sin promediarlas); sin sufijo es la tanda 1.
Ejemplos: `m-V1-oscuro-tibia-3.json`, `m-R-claro-fria-2.json`, `m-V1-claro-tibia-3-r2.json`.

Qué imprime (tablas de la iteración): A (tiempos en caché tibia), B (tiempos en caché fría), C (peso y
peticiones en frío, reconstruidos por vista), D (reparto por host), las celdas con ruido, las cargas
descartadas (M9), los archivos ilegibles y la fila de cada carga. La tabla E (hoja de la sesión) y la F
(recursos medidos a mano) son manuales; la F se entrega con `--a-mano`.

Uso, desde la raíz del repositorio:

    python scripts/diagnostico/resumir_medicion_navegador.py
    python scripts/diagnostico/resumir_medicion_navegador.py .playwright-mcp --a-mano ruta/recursos.json

`--a-mano` es un JSON con una lista de objetos `{"host", "ruta", "transferido_kb", "tamano_kb"}`: los recursos
de otro dominio que no informaron su tamaño y que el desarrollador midió con las herramientas del navegador
(M13). Para esos recursos se usan esos valores; como la pestaña Red no separa el tamaño comprimido, se toma
el transferido como comprimido (aproximación).

Código de salida: 0 si imprimió las tablas; 1 si no hay archivos de medición; 2 si no se ejecutó (carpeta o
archivo `--a-mano` inválidos).
"""

import argparse
import json
import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
CARPETA_POR_DEFECTO = RAIZ / '.playwright-mcp'

ORDEN_VISTAS = ['R', 'V1', 'V2', 'V3', 'V4']
NOMBRES_VISTA = {
    'R': 'R Acceso', 'V1': 'V1 Detalle de pedido', 'V2': 'V2 Listado de pedidos',
    'V3': 'V3 Trabajo Semanal', 'V4': 'V4 Nuevo pedido',
}
MODOS = ['claro', 'oscuro']
HOST_PROPIO_POR_DEFECTO = '127.0.0.1:8001'
HOST_TAILWIND = 'cdn.tailwindcss.com'
BYTES_POR_KB = 1000          # kB como en las herramientas del navegador (D1, M13)
UMBRAL_RUIDO = 0.5           # M7: (máx − mín) / mediana
COLUMNAS_RUIDO = (('fcp', 'FCP'), ('lcp', 'LCP'), ('carga', 'Carga'), ('listo', 'Listo'))
PATRON_NOMBRE = re.compile(
    r'^m-(?P<vista>R|V[1-4])-(?P<modo>claro|oscuro)-(?P<estado>tibia|fria)-(?P<n>\d+)(?:-r(?P<tanda>\d+))?\.json$')


class SinMediciones(Exception):
    """La carpeta no tiene ningún archivo `m-*.json`."""


# ----------------------------------------------------------------------------------------
# Lectura
# ----------------------------------------------------------------------------------------

def parsear_nombre(nombre):
    """Descompone el nombre de un archivo de medición, o devuelve None si no lo es."""
    coincidencia = PATRON_NOMBRE.match(nombre)
    if not coincidencia:
        return None
    return {'vista': coincidencia['vista'], 'modo': coincidencia['modo'], 'estado': coincidencia['estado'],
            'n': int(coincidencia['n']), 'tanda': int(coincidencia['tanda'] or 1)}


def _como_objeto(texto):
    """Interpreta `texto` como JSON; si el resultado es un texto con JSON adentro, lo interpreta otra vez."""
    valor = json.loads(texto)
    if isinstance(valor, str):
        valor = json.loads(valor)
    return valor


def leer_carga(texto):
    """Devuelve la carga (el objeto que entrega el script de M8) contenida en `texto`.

    Acepta el JSON limpio, el JSON dentro de un texto (doblemente codificado) y el JSON dentro de un bloque
    de código con texto alrededor. El formato exacto en que Playwright guarda el archivo se confirma en el
    sondeo 6(c); este lector tolera las variantes razonables. Lanza `ValueError` si no es una carga.
    """
    texto = texto.lstrip('﻿').strip()
    candidatos = [texto]
    if '{' in texto and '}' in texto:
        candidatos.append(texto[texto.index('{'):texto.rindex('}') + 1])
    for candidato in candidatos:
        try:
            valor = _como_objeto(candidato)
        except (json.JSONDecodeError, RecursionError):
            continue
        if isinstance(valor, dict) and 'navegacion' in valor and 'recursos' in valor:
            return valor
    raise ValueError('el archivo no contiene una carga de M8 (faltan «navegacion» o «recursos»)')


def leer_a_mano(ruta):
    """Lee la tabla F: `{(host, ruta): (bytes transferidos, bytes descomprimidos)}`. Lanza `ValueError` si no sirve."""
    try:
        filas = json.loads(Path(ruta).read_text(encoding='utf-8-sig'))
        return {
            (fila['host'], fila['ruta']): (round(float(fila['transferido_kb']) * BYTES_POR_KB),
                                           round(float(fila['tamano_kb']) * BYTES_POR_KB))
            for fila in filas
        }
    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
        raise ValueError(f'no se pudo leer la tabla de recursos medidos a mano ({type(error).__name__})') from error


# ----------------------------------------------------------------------------------------
# Cálculo
# ----------------------------------------------------------------------------------------

def mediana_rango(valores):
    """`(mediana, mínimo, máximo)` de una lista de números, o None si está vacía."""
    valores = [v for v in valores if v is not None]
    if not valores:
        return None
    return statistics.median(valores), min(valores), max(valores)


def motivo_descarte(carga):
    """Por qué una carga no vale (M9) o None. Un `estado` 0 en un recurso de otro dominio es lo normal."""
    estado = (carga.get('navegacion') or {}).get('estado')
    if estado and estado != 200:
        return f'el documento respondió {estado}'
    for recurso in carga.get('recursos') or []:
        if (recurso.get('estado') or 0) >= 400:
            return f'un recurso respondió {recurso["estado"]} ({recurso.get("host")})'
    return None


def es_local(host):
    return host.split(':')[0] in ('127.0.0.1', 'localhost')


def host_propio(recursos):
    """El host del propio servidor: el local más frecuente entre los recursos (el documento no informa el suyo)."""
    cuenta = defaultdict(int)
    for recurso in recursos:
        if es_local(recurso['host']):
            cuenta[recurso['host']] += 1
    return max(cuenta, key=cuenta.get) if cuenta else HOST_PROPIO_POR_DEFECTO


def metricas_carga(carga):
    """Los números de una carga que entran a las tablas. «Listo» solo vale si hubo quietud (M8)."""
    nav = carga.get('navegacion') or {}
    recursos = carga.get('recursos') or []
    pintura = carga.get('pintura') or {}
    fines = [r['fin'] for r in recursos if r.get('fin') is not None]
    listo_bruto = carga.get('listo')
    if listo_bruto is None and nav.get('carga') is not None:
        listo_bruto = max([nav['carga']] + fines)
    quietud = bool(carga.get('quietud'))
    tailwind = [r['fin'] for r in recursos if r['host'] == HOST_TAILWIND]
    return {
        'ttfb': nav.get('ttfb'), 'fcp': pintura.get('first-contentful-paint'), 'lcp': carga.get('lcp'),
        'dcl': nav.get('dcl'), 'carga': nav.get('carga'),
        'listo': listo_bruto if quietud else None, 'listo_bruto': listo_bruto, 'quietud': quietud,
        'espera': carga.get('esperaMs'), 'cls': carga.get('cls'),
        't_tailwind': max(tailwind) if tailwind else None,
        'peticiones': 1 + len(recursos),
        'red': (nav.get('red') or 0) + sum(r.get('red') or 0 for r in recursos),
        'descomprimido': (nav.get('descomprimido') or 0) + sum(r.get('descomprimido') or 0 for r in recursos),
    }


def _sin_tamano(tamanos):
    return not any(tamanos)


def reconstruir_frio(sesion, a_mano=None):
    """Peso y peticiones de cada vista en frío, reconstruidos desde una sesión (M6).

    `sesion` es `{vista: carga}` de **una** sesión fría. Las vistas se recorren en el orden fijo R, V1, V2, V3
    y V4. Cada URL (host y ruta) se cuenta **una vez por vista**, con el tamaño que tuvo la primera vez que
    viajó por la red en la sesión: así importa poco que el acceso ya haya dejado en caché lo compartido
    (Tailwind, fuentes, jQuery, `index.css`); cada archivo se cuenta como si la vista hubiera sido la primera.
    Un recurso de otro dominio con los tres tamaños en cero «no informó su tamaño»: se cuenta aparte y, si el
    desarrollador lo midió a mano (`a_mano`), se completa con sus valores.
    """
    a_mano = a_mano or {}
    vistos = {}                    # (host, ruta) -> (red, comprimido, descomprimido) de su primera transferencia
    resultado = {}
    for vista in ORDEN_VISTAS:
        if vista not in sesion:
            continue
        carga = sesion[vista]
        nav = carga.get('navegacion') or {}
        recursos = carga.get('recursos') or []
        propio = host_propio(recursos)
        claves = []
        for recurso in recursos:
            clave = (recurso['host'], recurso['ruta'])
            tamanos = (recurso.get('red') or 0, recurso.get('comprimido') or 0, recurso.get('descomprimido') or 0)
            if clave not in vistos or (_sin_tamano(vistos[clave]) and not _sin_tamano(tamanos)):
                vistos[clave] = tamanos
            if clave not in claves:
                claves.append(clave)

        filas = [(propio, (nav.get('red') or 0, nav.get('comprimido') or 0, nav.get('descomprimido') or 0))]
        sin_tamano = a_mano_usados = 0
        for host, ruta in claves:
            tamanos = vistos[(host, ruta)]
            if not es_local(host) and _sin_tamano(tamanos):
                sin_tamano += 1
                if (host, ruta) in a_mano:
                    red, descomprimido = a_mano[(host, ruta)]
                    tamanos = (red, red, descomprimido)      # el transferido hace de comprimido (aproximación)
                    a_mano_usados += 1
            filas.append((host, tamanos))

        por_host = {}
        for host, (red, _, descomprimido) in filas:
            acumulado = por_host.setdefault(host, {'peticiones': 0, 'red': 0, 'descomprimido': 0})
            acumulado['peticiones'] += 1
            acumulado['red'] += red
            acumulado['descomprimido'] += descomprimido
        externos = {host for host, _ in filas if not es_local(host)}
        resultado[vista] = {
            'peticiones': len(filas),
            'externas': sum(1 for host, _ in filas if not es_local(host)),
            'hosts_externos': len(externos),
            'red': sum(t[0] for _, t in filas),
            'comprimido': sum(t[1] for _, t in filas),
            'descomprimido': sum(t[2] for _, t in filas),
            'sin_tamano': sin_tamano, 'a_mano': a_mano_usados, 'por_host': por_host,
        }
    return resultado


# ----------------------------------------------------------------------------------------
# Formato
# ----------------------------------------------------------------------------------------

def formato_ms(valor):
    """Un número sin decimales si es entero y con una coma decimal si no; «—» si no hay dato."""
    if valor is None:
        return '—'
    valor = round(valor, 1)
    return str(int(valor)) if valor == int(valor) else f'{valor:.1f}'.replace('.', ',')


def formato_cls(valor):
    return '—' if valor is None else f'{valor:.3f}'.replace('.', ',')


def formato_kb(bytes_):
    """Bytes en kB (1 kB = 1.000 bytes), con un decimal, coma decimal y punto de miles."""
    return f'{bytes_ / BYTES_POR_KB:,.1f}'.replace(',', '#').replace('.', ',').replace('#', '.')


def formato_estadistica(valores, formato=formato_ms):
    """`mediana (mín–máx)` o «—» si no hay valores."""
    resultado = mediana_rango(valores)
    if resultado is None:
        return '—'
    mediana, minimo, maximo = resultado
    return f'{formato(mediana)} ({formato(minimo)}–{formato(maximo)})'


def tabla(encabezados, filas):
    lineas = ['| ' + ' | '.join(encabezados) + ' |', '|' + '|'.join(' :-- ' for _ in encabezados) + '|']
    lineas += ['| ' + ' | '.join(str(c) for c in fila) + ' |' for fila in filas]
    return lineas


# ----------------------------------------------------------------------------------------
# Armado de las tablas
# ----------------------------------------------------------------------------------------

def cargar_carpeta(carpeta):
    """Lee los `m-*.json`. Devuelve `(cargas, ilegibles)`; cada carga es un diccionario con su nombre y sus datos."""
    cargas, ilegibles = [], []
    for ruta in sorted(Path(carpeta).iterdir()):
        datos = parsear_nombre(ruta.name) if ruta.is_file() else None
        if datos is None:
            continue
        try:
            contenido = leer_carga(ruta.read_text(encoding='utf-8-sig'))
        except (OSError, UnicodeDecodeError, ValueError):
            ilegibles.append(ruta.name)      # solo el nombre: nunca el contenido
            continue
        cargas.append({**datos, 'archivo': ruta.name, 'carga': contenido, 'metricas': metricas_carga(contenido),
                       'descarte': motivo_descarte(contenido)})
    if not cargas and not ilegibles:
        raise SinMediciones(str(carpeta))
    return cargas, ilegibles


def _validas(cargas):
    """Cargas que entran a las estadísticas: sin descarte y sin el calentamiento (n = 0)."""
    return [c for c in cargas if c['descarte'] is None and c['n'] >= 1]


def _etiqueta_modo(modo, tanda, tandas):
    return f'{modo} · tanda {tanda}' if len(tandas) > 1 else modo


def _fila_de_tiempos(vista, etiqueta_modo, grupo):
    m = [c['metricas'] for c in grupo]
    con_quietud = sum(1 for x in m if x['quietud'])
    q = f'{con_quietud}/{len(m)}' + (' (no estable)' if len(m) - con_quietud > 1 else '')
    return [vista, etiqueta_modo,
            *(formato_estadistica([x[k] for x in m]) for k in ('ttfb', 'fcp', 'lcp', 'dcl', 'carga', 'listo')),
            q, formato_estadistica([x['t_tailwind'] for x in m]),
            formato_estadistica([x['cls'] for x in m], formato_cls)]


ENCABEZADO_TIEMPOS = ['Vista', 'Modo', 'TTFB', 'FCP', 'LCP', 'DCL', 'Carga', 'Listo', 'Q', 'T_tailwind', 'CLS']


def _celdas(cargas, estado):
    """Agrupa las cargas válidas de un estado por `(vista, modo, tanda)`."""
    grupos = defaultdict(list)
    for c in _validas(cargas):
        if c['estado'] == estado:
            grupos[(c['vista'], c['modo'], c['tanda'])].append(c)
    return grupos


def _claves_ordenadas(grupos):
    return sorted(grupos, key=lambda k: (ORDEN_VISTAS.index(k[0]), MODOS.index(k[1]), k[2]))


def tabla_tiempos(cargas, estado, etiquetar_vista):
    grupos = _celdas(cargas, estado)
    tandas = defaultdict(set)
    for vista, modo, tanda in grupos:
        tandas[(vista, modo)].add(tanda)
    filas = [
        _fila_de_tiempos(etiquetar_vista(vista), _etiqueta_modo(modo, tanda, tandas[(vista, modo)]),
                         grupos[(vista, modo, tanda)])
        for vista, modo, tanda in _claves_ordenadas(grupos)
    ]
    return tabla(ENCABEZADO_TIEMPOS, filas)


def sesiones_frias(cargas):
    """`{(modo, tanda, sesión): {vista: carga}}` con las cargas frías válidas."""
    sesiones = defaultdict(dict)
    for c in _validas(cargas):
        if c['estado'] == 'fria':
            sesiones[(c['modo'], c['tanda'], c['n'])][c['vista']] = c['carga']
    return sesiones


def tablas_peso(cargas, a_mano):
    """Tablas C y D: la mediana, entre las sesiones frías, de la reconstrucción de cada vista."""
    por_celda = defaultdict(list)       # (vista, modo, tanda) -> [reconstrucción de cada sesión]
    for (modo, tanda, _), sesion in sorted(sesiones_frias(cargas).items()):
        for vista, datos in reconstruir_frio(sesion, a_mano).items():
            por_celda[(vista, modo, tanda)].append(datos)
    tandas = defaultdict(set)
    for vista, modo, tanda in por_celda:
        tandas[(vista, modo)].add(tanda)

    filas_c, filas_d = [], []
    for clave in _claves_ordenadas(por_celda):
        vista, modo, tanda = clave
        datos = por_celda[clave]
        etiqueta = _etiqueta_modo(modo, tanda, tandas[(vista, modo)])

        def mediana(campo):
            return statistics.median(d[campo] for d in datos)
        filas_c.append([NOMBRES_VISTA[vista], etiqueta, formato_ms(mediana('peticiones')),
                        formato_ms(mediana('externas')), formato_ms(mediana('hosts_externos')),
                        formato_kb(mediana('red')), formato_kb(mediana('comprimido')),
                        formato_kb(mediana('descomprimido')), formato_ms(mediana('sin_tamano')),
                        formato_ms(mediana('a_mano'))])
        hosts = sorted({h for d in datos for h in d['por_host']}, key=lambda h: (not es_local(h), h))
        for host in hosts:
            con_host = [d['por_host'][host] for d in datos if host in d['por_host']]
            filas_d.append([NOMBRES_VISTA[vista], etiqueta, host,
                            formato_ms(statistics.median(x['peticiones'] for x in con_host)),
                            formato_kb(statistics.median(x['red'] for x in con_host)),
                            formato_kb(statistics.median(x['descomprimido'] for x in con_host))])
    tabla_c = tabla(['Vista', 'Modo', 'Peticiones totales', 'Externas', 'Hosts externos', 'Transferido (KB)',
                     'Comprimido (KB)', 'Descomprimido (KB)', 'Recursos sin tamaño (n)', 'De ellos, medidos a mano'],
                    filas_c)
    tabla_d = tabla(['Vista', 'Modo', 'Host', 'Peticiones', 'Transferido (KB)', 'Descomprimido (KB)'], filas_d)
    return tabla_c, tabla_d


def celdas_con_ruido(cargas):
    """Celdas donde `(máx − mín) / mediana` supera el umbral en alguna columna de tiempo (M7)."""
    avisos = []
    for estado in ('tibia', 'fria'):
        grupos = _celdas(cargas, estado)
        for vista, modo, tanda in _claves_ordenadas(grupos):
            grupo = grupos[(vista, modo, tanda)]
            for clave, nombre in COLUMNAS_RUIDO:
                resultado = mediana_rango([c['metricas'][clave] for c in grupo])
                if resultado is None or resultado[0] <= 0:
                    continue
                mediana, minimo, maximo = resultado
                if (maximo - minimo) / mediana > UMBRAL_RUIDO:
                    avisos.append(f'- {NOMBRES_VISTA[vista]} · {modo} · {estado} (tanda {tanda}): {nombre} '
                                  f'{formato_ms(mediana)} ({formato_ms(minimo)}–{formato_ms(maximo)})')
    return avisos


def recurso_final(carga):
    """Host y ruta del último recurso en terminar (lo que seguía llegando al alcanzar el tope), o «sin dato»."""
    ultimo = carga.get('ultimoRecurso')
    return f'{ultimo.get("host")}{ultimo.get("ruta")}' if ultimo else 'sin dato'


def fila_por_carga(cargas):
    filas = []
    for c in cargas:
        m = c['metricas']
        if c['descarte']:
            situacion = f'descartada: {c["descarte"]}'
        elif c['n'] == 0:
            situacion = 'calentamiento (no cuenta)'
        else:
            situacion = 'válida'
        listo = formato_ms(m['listo']) if m['quietud'] else f'≥{formato_ms(m["listo_bruto"])}'
        filas.append([c['archivo'], situacion, 'sí' if m['quietud'] else 'tope', formato_ms(m['espera']),
                      formato_ms(m['ttfb']), formato_ms(m['fcp']), formato_ms(m['lcp']), formato_ms(m['dcl']),
                      formato_ms(m['carga']), listo, m['peticiones'], formato_kb(m['red']),
                      formato_kb(m['descomprimido']), formato_cls(m['cls'])])
    return tabla(['Archivo', 'Situación', 'Quietud', 'Espera (ms)', 'TTFB', 'FCP', 'LCP', 'DCL', 'Carga', 'Listo',
                  'Peticiones', 'Transferido (KB)', 'Descomprimido (KB)', 'CLS'], filas)


def resumir(carpeta, a_mano=None):
    """Lee la carpeta y devuelve, como lista de líneas, todas las tablas. Lanza `SinMediciones` si no hay archivos."""
    cargas, ilegibles = cargar_carpeta(carpeta)
    tabla_c, tabla_d = tablas_peso(cargas, a_mano)
    descartadas = [c for c in cargas if c['descarte']]
    topes = [c for c in _validas(cargas) if not c['metricas']['quietud']]

    lineas = [
        '# Resumen de la medición del navegador (08-01, M12)', '',
        f'Archivos leídos: {len(cargas)} (válidos {len(_validas(cargas))}). Cada celda muestra '
        '`mediana (mín–máx)`; los tiempos van en ms desde el inicio de la navegación; 1 KB = 1.000 bytes.', '',
        '## Tabla A · Tiempos, caché tibia', ''] + tabla_tiempos(cargas, 'tibia', lambda v: NOMBRES_VISTA[v]) + [
        '', '## Tabla B · Tiempos, caché fría (solo el acceso es frío de verdad; † = primera visita tras ingresar)',
        ''] + tabla_tiempos(cargas, 'fria', lambda v: NOMBRES_VISTA[v] if v == 'R' else f'{v} †') + [
        '', '## Tabla C · Peso y peticiones en frío, reconstruidos por vista (mediana de las sesiones)', ''] + tabla_c + [
        '', '## Tabla D · Reparto por host (mediana de las sesiones)', ''] + tabla_d + [
        '', f'## Ruido (M7: (máx − mín) / mediana > {str(UMBRAL_RUIDO).replace(".", ",")} en FCP, LCP, Carga o Listo)',
        ''] + (celdas_con_ruido(cargas) or ['Ninguna celda supera el umbral.']) + [
        '', f'## Cargas que alcanzaron el tope de quietud (entran a todas las medianas menos a «Listo»): {len(topes)}']
    lineas += [f'- {c["archivo"]}: lo último en llegar fue {recurso_final(c["carga"])}' for c in topes]
    lineas += ['', f'## Cargas descartadas (M9): {len(descartadas)}']
    lineas += [f'- {c["archivo"]}: {c["descarte"]}' for c in descartadas]
    lineas += ['', f'## Archivos ilegibles (no son una carga de M8): {len(ilegibles)}']
    lineas += [f'- {nombre}' for nombre in ilegibles]
    lineas += ['', '## Fila por carga', ''] + fila_por_carga(cargas)
    return lineas


# ----------------------------------------------------------------------------------------
# Programa principal
# ----------------------------------------------------------------------------------------

def crear_parser():
    parser = argparse.ArgumentParser(
        description='Calcula las medianas y los pesos de la medición del navegador (iteración 08-01). '
                    'De solo lectura: no escribe ningún archivo.',
    )
    parser.add_argument('carpeta', nargs='?', default=str(CARPETA_POR_DEFECTO),
                        help='Carpeta con los archivos m-*.json (por defecto, .playwright-mcp/).')
    parser.add_argument('--a-mano', metavar='ARCHIVO',
                        help='JSON con los recursos de otro dominio medidos a mano (tabla F, M13).')
    return parser


def main(argv=None):
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')   # en Windows, para que salgan bien las tildes
    args = crear_parser().parse_args(argv)
    carpeta = Path(args.carpeta)
    if not carpeta.is_dir():
        print(f'NO SE EJECUTA: la carpeta {carpeta.name!r} no existe.')
        return 2
    try:
        a_mano = leer_a_mano(args.a_mano) if args.a_mano else None
    except ValueError as error:
        print(f'NO SE EJECUTA: {error}.')
        return 2
    try:
        lineas = resumir(carpeta, a_mano)
    except SinMediciones:
        print('No hay archivos de medición (m-*.json) en esa carpeta.')
        return 1
    print('\n'.join(lineas))
    return 0


if __name__ == '__main__':
    sys.exit(main())
