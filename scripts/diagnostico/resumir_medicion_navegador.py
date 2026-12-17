"""Resumidor de la medición del navegador (iteración 08-01, paso 5; supuesto S8, método M12).

Método ajustado tras el sondeo del 2026-12-17: Playwright MCP **no usa la caché del navegador** (cada carga
vuelve a descargar todo), así que no existe la serie «fría» y «tibia»: hay **una sola serie por pantalla y
modo**, con una carga de calentamiento (no cuenta) y cinco medidas, y el peso y las peticiones salen de
**cada carga**, sin reconstruir nada por URL única. La caché real la mide el desarrollador con F12.

Para qué sirve: cada carga de página medida con Playwright MCP deja un archivo `m-*.json` en
`.playwright-mcp/` (la salida del script de M8) y, una vez por pantalla y modo, un archivo `p-*.txt` con la
lista de peticiones que ve Playwright (`browser_network_requests` con `static: true`). Este script **lee esos
archivos y calcula las tablas**: las medianas no se sacan a ojo ni a mano, para que la 08-09 haga exactamente
la misma cuenta que la 08-01.

De solo lectura y sin dependencias (biblioteca estándar: `json`, `statistics`, `pathlib`, `urllib`). No abre la
base de datos ni la red, no escribe ningún archivo y solo mira los archivos `m-*.json` y `p-*.txt`.

Nombres de archivo:
    m-<vista>-<modo>-<n>.json   una carga de M8; n = 0 es el calentamiento (no cuenta) y n = 1 a 5, las medidas
    p-<vista>-<modo>.txt        la lista de peticiones de la pantalla (una línea por petición)
    vista: R (acceso), V1 (detalle de pedido), V2 (listado), V3 (Trabajo Semanal) o V4 (Nuevo pedido)
    modo:  claro u oscuro
    -rN:   sufijo opcional de la tanda (M7: si una celda tuvo mucho ruido se repite una vez y se informan las
           dos tandas sin promediarlas); sin sufijo es la tanda 1.
Ejemplos: `m-V1-oscuro-3.json`, `m-R-claro-0.json`, `m-V1-claro-3-r2.json`, `p-V4-oscuro.txt`.

Formato de los archivos (comprobado el 2026-12-17): `browser_evaluate` guarda lo que devuelve
`JSON.stringify(objeto)` como el JSON de una cadena (doble codificación); `browser_network_requests` guarda
texto plano, `N. [GET] URL => [estado] motivo`.

Qué imprime: A (tiempos), B (peso y peticiones por pantalla y modo), C (reparto por host), las celdas con ruido,
las cargas con tope de quietud o descartadas, las pantallas sin lista de peticiones, los archivos ilegibles y la
fila de cada carga. La hoja de la sesión (tabla D) es manual; la tabla E (recursos medidos a mano) se entrega
con `--a-mano`.

Uso, desde la raíz del repositorio:

    python scripts/diagnostico/resumir_medicion_navegador.py
    python scripts/diagnostico/resumir_medicion_navegador.py .playwright-mcp --a-mano ruta/recursos.json

`--a-mano` es un JSON con una lista de objetos `{"host", "ruta", "transferido_kb", "tamano_kb"}`: los recursos
que la API de rendimiento no midió y que el desarrollador midió con las herramientas del navegador (M13). Esos
valores completan los recursos que vinieron con tamaño 0 y **agregan** los que la API no registró pero que la
lista de Playwright sí ve (por ejemplo, las fuentes). Como la pestaña Red no separa el tamaño comprimido, se toma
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
from urllib.parse import urlsplit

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
    r'^m-(?P<vista>R|V[1-4])-(?P<modo>claro|oscuro)-(?P<n>\d+)(?:-r(?P<tanda>\d+))?\.json$')
PATRON_NOMBRE_PETICIONES = re.compile(
    r'^p-(?P<vista>R|V[1-4])-(?P<modo>claro|oscuro)(?:-r(?P<tanda>\d+))?\.txt$')
PATRON_LINEA_PETICION = re.compile(r'^\s*\d+\.\s+\[(?P<metodo>[A-Z]+)\]\s+(?P<url>\S+)\s+=>\s+\[(?P<estado>\d{3})\]')


class SinMediciones(Exception):
    """La carpeta no tiene ningún archivo de medición."""


# ----------------------------------------------------------------------------------------
# Lectura
# ----------------------------------------------------------------------------------------

def parsear_nombre(nombre):
    """Descompone el nombre de un archivo de carga (`m-V1-claro-3.json`), o devuelve None si no lo es."""
    coincidencia = PATRON_NOMBRE.match(nombre)
    if not coincidencia:
        return None
    return {'vista': coincidencia['vista'], 'modo': coincidencia['modo'], 'n': int(coincidencia['n']),
            'tanda': int(coincidencia['tanda'] or 1)}


def parsear_nombre_peticiones(nombre):
    """Descompone el nombre de una lista de peticiones (`p-V1-claro.txt`), o devuelve None si no lo es."""
    coincidencia = PATRON_NOMBRE_PETICIONES.match(nombre)
    if not coincidencia:
        return None
    return {'vista': coincidencia['vista'], 'modo': coincidencia['modo'], 'tanda': int(coincidencia['tanda'] or 1)}


def _como_objeto(texto):
    """Interpreta `texto` como JSON; si el resultado es un texto con JSON adentro, lo interpreta otra vez."""
    valor = json.loads(texto)
    if isinstance(valor, str):
        valor = json.loads(valor)
    return valor


def leer_carga(texto):
    """Devuelve la carga (el objeto que entrega el script de M8) contenida en `texto`.

    El formato real, comprobado el 2026-12-17, es el de `JSON.stringify(objeto)` guardado por `browser_evaluate`:
    el JSON de una cadena (doble codificación). También acepta el JSON limpio y el JSON dentro de un bloque de
    código con texto alrededor. Un archivo cortado no se acepta. Lanza `ValueError` si no es una carga.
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


def leer_peticiones(texto):
    """Lee la lista de `browser_network_requests`: una lista de `{host, ruta, estado, metodo}`.

    Cada petición es una línea `N. [GET] URL => [200] OK`; las demás líneas (cabeceras, vacías) se ignoran.
    La redirección cuenta como una petición. Lanza `ValueError` si no hay ninguna.
    """
    peticiones = []
    for linea in texto.lstrip('﻿').splitlines():
        coincidencia = PATRON_LINEA_PETICION.match(linea)
        if not coincidencia:
            continue
        partes = urlsplit(coincidencia['url'])
        peticiones.append({'metodo': coincidencia['metodo'], 'host': partes.netloc,
                           'ruta': partes.path or '/', 'estado': int(coincidencia['estado'])})
    if not peticiones:
        raise ValueError('el archivo no contiene ninguna petición (líneas «N. [GET] URL => [estado]»)')
    return peticiones


def leer_a_mano(ruta):
    """Lee la tabla E: `{(host, ruta): (bytes transferidos, bytes descomprimidos)}`. Lanza `ValueError` si no sirve."""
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
    """Los números de tiempo de una carga que entran a la tabla A. «Listo» solo vale si hubo quietud (M8)."""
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


def peso_de_carga(carga, peticiones=None, a_mano=None):
    """Peso y peticiones de **una** carga (tablas B y C). Sin reconstrucción: cada entrada de la carga suma.

    - El peso sale de la API de rendimiento: el documento más cada recurso, tal como los entrega M8.
    - El conteo de peticiones sale de la lista de Playwright (`peticiones`) si se tiene; si no, de la API (el
      documento más los recursos) y se avisa. La API no ve las fuentes de `fonts.gstatic.com` y cuenta como una sola
      la redirección de Tailwind; la lista de Playwright las ve.
    - Un recurso de otro dominio con los tres tamaños en cero «no informó su tamaño». Si el desarrollador lo
      midió a mano (`a_mano`), se completa. Además, lo medido a mano que la lista de Playwright ve y la API no
      registró se **agrega**. Lo que no está medido a mano cuenta como «sin tamaño» y no aporta bytes.
    """
    a_mano = a_mano or {}
    nav = carga.get('navegacion') or {}
    recursos = carga.get('recursos') or []
    propio = host_propio(recursos)
    entradas = [(propio, (nav.get('red') or 0, nav.get('comprimido') or 0, nav.get('descomprimido') or 0))]
    claves_api = set()
    sin_tamano = a_mano_usados = 0
    for recurso in recursos:
        clave = (recurso['host'], recurso['ruta'])
        claves_api.add(clave)
        tamanos = (recurso.get('red') or 0, recurso.get('comprimido') or 0, recurso.get('descomprimido') or 0)
        if not es_local(recurso['host']) and _sin_tamano(tamanos):
            sin_tamano += 1
            if clave in a_mano:
                red, descomprimido = a_mano[clave]
                tamanos = (red, red, descomprimido)      # el transferido hace de comprimido (aproximación)
                a_mano_usados += 1
        entradas.append((recurso['host'], tamanos))

    if peticiones is not None:
        agregadas = set()
        for peticion in peticiones:
            clave = (peticion['host'], peticion['ruta'])
            if es_local(peticion['host']) or clave in claves_api or clave in agregadas:
                continue
            agregadas.add(clave)            # la lista de Playwright la ve y la API no la registró
            sin_tamano += 1
            if clave in a_mano:
                red, descomprimido = a_mano[clave]
                entradas.append((peticion['host'], (red, red, descomprimido)))
                a_mano_usados += 1

    if peticiones is not None:
        fuente, hosts_de_peticiones = 'Playwright', [p['host'] for p in peticiones]
    else:
        fuente = 'API'
        hosts_de_peticiones = [host for host, _ in entradas[:1 + len(recursos)]]
    por_host = {}
    for host in hosts_de_peticiones:
        por_host.setdefault(host, {'peticiones': 0, 'red': 0, 'descomprimido': 0})['peticiones'] += 1
    for host, (red, _, descomprimido) in entradas:
        acumulado = por_host.setdefault(host, {'peticiones': 0, 'red': 0, 'descomprimido': 0})
        acumulado['red'] += red
        acumulado['descomprimido'] += descomprimido
    externos = {host for host in hosts_de_peticiones if not es_local(host)}
    return {
        'peticiones': len(hosts_de_peticiones), 'peticiones_api': 1 + len(recursos), 'fuente_peticiones': fuente,
        'externas': sum(1 for host in hosts_de_peticiones if not es_local(host)), 'hosts_externos': len(externos),
        'red': sum(t[0] for _, t in entradas), 'comprimido': sum(t[1] for _, t in entradas),
        'descomprimido': sum(t[2] for _, t in entradas),
        'sin_tamano': sin_tamano, 'a_mano': a_mano_usados, 'por_host': por_host,
    }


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
    """Lee los `m-*.json` y los `p-*.txt`. Devuelve `(cargas, listas, ilegibles)`.

    `listas` es `{(vista, modo, tanda): [peticiones]}`. De un archivo ilegible solo se guarda el nombre.
    """
    cargas, listas, ilegibles = [], {}, []
    for ruta in sorted(Path(carpeta).iterdir()):
        if not ruta.is_file():
            continue
        datos = parsear_nombre(ruta.name)
        if datos is not None:
            try:
                contenido = leer_carga(ruta.read_text(encoding='utf-8-sig'))
            except (OSError, UnicodeDecodeError, ValueError):
                ilegibles.append(ruta.name)      # solo el nombre: nunca el contenido
                continue
            cargas.append({**datos, 'archivo': ruta.name, 'carga': contenido, 'metricas': metricas_carga(contenido),
                           'descarte': motivo_descarte(contenido)})
            continue
        datos = parsear_nombre_peticiones(ruta.name)
        if datos is not None:
            try:
                listas[(datos['vista'], datos['modo'], datos['tanda'])] = leer_peticiones(
                    ruta.read_text(encoding='utf-8-sig'))
            except (OSError, UnicodeDecodeError, ValueError):
                ilegibles.append(ruta.name)
    if not cargas and not ilegibles:
        raise SinMediciones(str(carpeta))
    return cargas, listas, ilegibles


def _validas(cargas):
    """Cargas que entran a las estadísticas: sin descarte y sin el calentamiento (n = 0)."""
    return [c for c in cargas if c['descarte'] is None and c['n'] >= 1]


def _celdas(cargas):
    """Agrupa las cargas válidas por `(vista, modo, tanda)`."""
    grupos = defaultdict(list)
    for c in _validas(cargas):
        grupos[(c['vista'], c['modo'], c['tanda'])].append(c)
    return grupos


def _claves_ordenadas(grupos):
    return sorted(grupos, key=lambda k: (ORDEN_VISTAS.index(k[0]), MODOS.index(k[1]), k[2]))


def _etiqueta_modo(modo, tanda, tandas):
    return f'{modo} · tanda {tanda}' if len(tandas) > 1 else modo


def _tandas_por_celda(claves):
    tandas = defaultdict(set)
    for vista, modo, tanda in claves:
        tandas[(vista, modo)].add(tanda)
    return tandas


def _fila_de_tiempos(vista, etiqueta_modo, grupo):
    m = [c['metricas'] for c in grupo]
    con_quietud = sum(1 for x in m if x['quietud'])
    q = f'{con_quietud}/{len(m)}' + (' (no estable)' if len(m) - con_quietud > 1 else '')
    return [vista, etiqueta_modo,
            *(formato_estadistica([x[k] for x in m]) for k in ('ttfb', 'fcp', 'lcp', 'dcl', 'carga', 'listo')),
            q, formato_estadistica([x['t_tailwind'] for x in m]),
            formato_estadistica([x['cls'] for x in m], formato_cls)]


ENCABEZADO_TIEMPOS = ['Vista', 'Modo', 'TTFB', 'FCP', 'LCP', 'DCL', 'Carga', 'Listo', 'Q', 'T_tailwind', 'CLS']


def tabla_tiempos(cargas):
    """Tabla A: una sola serie por pantalla y modo (mediana y rango de las cargas medidas)."""
    grupos = _celdas(cargas)
    tandas = _tandas_por_celda(grupos)
    filas = [
        _fila_de_tiempos(NOMBRES_VISTA[vista], _etiqueta_modo(modo, tanda, tandas[(vista, modo)]),
                         grupos[(vista, modo, tanda)])
        for vista, modo, tanda in _claves_ordenadas(grupos)
    ]
    return tabla(ENCABEZADO_TIEMPOS, filas)


def tablas_peso(cargas, listas, a_mano):
    """Tablas B y C. Devuelve `(tabla_b, tabla_c, celdas_sin_lista)`; el peso sale de cada carga y se resume con la mediana."""
    grupos = _celdas(cargas)
    tandas = _tandas_por_celda(grupos)
    filas_b, filas_c, sin_lista = [], [], []
    for clave in _claves_ordenadas(grupos):
        vista, modo, tanda = clave
        etiqueta = _etiqueta_modo(modo, tanda, tandas[(vista, modo)])
        peticiones = listas.get(clave)
        if peticiones is None:
            sin_lista.append(f'{NOMBRES_VISTA[vista]} · {etiqueta}')
        pesos = [peso_de_carga(c['carga'], peticiones, a_mano) for c in grupos[clave]]

        def mediana(campo):
            return statistics.median(p[campo] for p in pesos)
        filas_b.append([NOMBRES_VISTA[vista], etiqueta, formato_ms(mediana('peticiones')),
                        formato_ms(mediana('peticiones_api')), formato_ms(mediana('externas')),
                        formato_ms(mediana('hosts_externos')), formato_kb(mediana('red')),
                        formato_kb(mediana('comprimido')), formato_kb(mediana('descomprimido')),
                        formato_ms(mediana('sin_tamano')), formato_ms(mediana('a_mano'))])
        hosts = sorted({h for p in pesos for h in p['por_host']}, key=lambda h: (not es_local(h), h))
        for host in hosts:
            con_host = [p['por_host'][host] for p in pesos if host in p['por_host']]
            filas_c.append([NOMBRES_VISTA[vista], etiqueta, host,
                            formato_ms(statistics.median(x['peticiones'] for x in con_host)),
                            formato_kb(statistics.median(x['red'] for x in con_host)),
                            formato_kb(statistics.median(x['descomprimido'] for x in con_host))])
    tabla_b = tabla(['Vista', 'Modo', 'Peticiones (lista de Playwright)', 'Peticiones (API)', 'Externas',
                     'Hosts externos', 'Transferido (KB)', 'Comprimido (KB)', 'Descomprimido (KB)',
                     'Recursos sin tamaño (n)', 'De ellos, medidos a mano'], filas_b)
    tabla_c = tabla(['Vista', 'Modo', 'Host', 'Peticiones', 'Transferido (KB)', 'Descomprimido (KB)'], filas_c)
    return tabla_b, tabla_c, sin_lista


def celdas_con_ruido(cargas):
    """Celdas donde `(máx − mín) / mediana` supera el umbral en alguna columna de tiempo (M7)."""
    avisos = []
    grupos = _celdas(cargas)
    for vista, modo, tanda in _claves_ordenadas(grupos):
        grupo = grupos[(vista, modo, tanda)]
        for clave, nombre in COLUMNAS_RUIDO:
            resultado = mediana_rango([c['metricas'][clave] for c in grupo])
            if resultado is None or resultado[0] <= 0:
                continue
            mediana, minimo, maximo = resultado
            if (maximo - minimo) / mediana > UMBRAL_RUIDO:
                avisos.append(f'- {NOMBRES_VISTA[vista]} · {modo} (tanda {tanda}): {nombre} '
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
                  'Peticiones (API)', 'Transferido (KB)', 'Descomprimido (KB)', 'CLS'], filas)


def resumir(carpeta, a_mano=None):
    """Lee la carpeta y devuelve, como lista de líneas, todas las tablas. Lanza `SinMediciones` si no hay archivos."""
    cargas, listas, ilegibles = cargar_carpeta(carpeta)
    tabla_b, tabla_c, sin_lista = tablas_peso(cargas, listas, a_mano)
    descartadas = [c for c in cargas if c['descarte']]
    topes = [c for c in _validas(cargas) if not c['metricas']['quietud']]

    lineas = [
        '# Resumen de la medición del navegador (08-01, M12)', '',
        f'Archivos de carga leídos: {len(cargas)} (válidos {len(_validas(cargas))}); listas de peticiones: {len(listas)}. '
        'Una sola serie por pantalla y modo (Playwright MCP no usa la caché). Cada celda muestra '
        '`mediana (mín–máx)`; los tiempos van en ms desde el inicio de la navegación; 1 KB = 1.000 bytes.', '',
        '## Tabla A · Tiempos', ''] + tabla_tiempos(cargas) + [
        '', '## Tabla B · Peso y peticiones por pantalla y modo (mediana de las cargas)', ''] + tabla_b + [
        '', '## Tabla C · Reparto por host (mediana de las cargas)', ''] + tabla_c + [
        '', f'## Ruido (M7: (máx − mín) / mediana > {str(UMBRAL_RUIDO).replace(".", ",")} en FCP, LCP, Carga o Listo)',
        ''] + (celdas_con_ruido(cargas) or ['Ninguna celda supera el umbral.']) + [
        '', f'## Cargas que alcanzaron el tope de quietud (entran a todas las medianas menos a «Listo»): {len(topes)}']
    lineas += [f'- {c["archivo"]}: lo último en llegar fue {recurso_final(c["carga"])}' for c in topes]
    lineas += ['', f'## Cargas descartadas (M9): {len(descartadas)}']
    lineas += [f'- {c["archivo"]}: {c["descarte"]}' for c in descartadas]
    lineas += ['', f'## Sin lista de peticiones de Playwright (el conteo salió de la API): {len(sin_lista)}']
    lineas += [f'- {nombre}' for nombre in sin_lista]
    lineas += ['', f'## Archivos ilegibles (no son una carga de M8 ni una lista de peticiones): {len(ilegibles)}']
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
                        help='Carpeta con los archivos m-*.json y p-*.txt (por defecto, .playwright-mcp/).')
    parser.add_argument('--a-mano', metavar='ARCHIVO',
                        help='JSON con los recursos medidos a mano (tabla E, M13).')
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
