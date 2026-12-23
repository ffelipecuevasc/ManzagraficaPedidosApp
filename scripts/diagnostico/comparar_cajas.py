"""Compara las cajas de cada pantalla «antes» y «después» de un cambio visual. Iteración 08-06, D12.

Uso, desde la raíz del repositorio:

    python scripts/diagnostico/comparar_cajas.py <carpeta>

`<carpeta>` contiene `antes/` y `despues/`, con las capturas `<modo>-<ancho>-<NN>-<nombre>.json` que tomó
el navegador de pruebas (la función está en la bitácora de ejecución de la 08-06) y, opcionalmente,
imágenes `.png` con el mismo nombre en los dos lados. Cada captura trae la caja de cada elemento y la de
cada tramo de texto, con su familia y su grosor. El script solo lee esas capturas y escribe el informe en
`<carpeta>/comparacion-cajas.txt`. No usa Django, ni la base, ni la red.

Informa las cajas que se movieron o cambiaron de tamaño más de 1 px, los tramos de texto que cambian de
familia o de grosor, los elementos que sobran o faltan y, en las imágenes, la zona que cambia.

Capturas con íconos (parte B): traen la clave `iconos` (cuántos hay) y cada fila marca si está **dentro**
de un ícono; en las cajas, además, si **es** la caja de un ícono. El interior (el dibujo o el nombre de la
tipografía) no se compara, porque cambia a propósito; la caja del ícono sí. En las imágenes se tapa esa
caja en los dos lados, y se avisa si cambia la cantidad de íconos.

Del interior sí se compara **dónde queda el dibujo**: la caja del glifo (antes) contra la del SVG (después),
ícono por ícono, para que ninguno quede corrido o descentrado dentro de una caja que no cambió.

En pantalla salen pocos detalles por captura; `comparacion-cajas.txt` los trae todos.

Código de salida: 0 sin diferencias; 1 con diferencias; 2 si no hay capturas o falta alguna en un lado.
"""
import json
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

NOMBRE_DE_CAPTURA = re.compile(r'^(claro|oscuro)-(360|1280)-\d\d-.+\.json$')
TOLERANCIA_PX = 1.0
DETALLES_POR_CAPTURA = 8
# 08-06: las clases de ícono que cambiaron al pasar .icono a inline-flex, como (empieza, termina antes, termina
# después). Se emparejan como la misma caja, solo en las cajas de ícono; su posición y su tamaño se siguen
# comparando. El informe las nombra. Van sin clases de color: la guardia G18 las pediría en `content`.
CLASES_RENOMBRADAS = (
    ('mr-2 text-lg hidden ', 'dark:block', 'dark:inline-flex'),
    ('', 'block text-xl', 'flex text-xl'),
    ('text-4xl mb-2 ', ' block', ' flex justify-center'),
)


def renombrar(clases):
    """Las clases de una caja de ícono del «antes», escritas como quedaron en el «después»."""
    for inicio, antes, despues in CLASES_RENOMBRADAS:
        if clases.startswith(inicio) and clases.endswith(antes):
            return clases.removesuffix(antes) + despues
    return clases



def capturas(carpeta):
    return {r.name: r for r in carpeta.glob('*.json') if NOMBRE_DE_CAPTURA.match(r.name)}


def desplazamiento(caja_antes, caja_despues):
    """La mayor diferencia, en px, entre las dos cajas [x, y, ancho, alto]."""
    return max(abs(a - b) for a, b in zip(caja_antes, caja_despues))


def emparejar(antes, despues, largo_de_clave, etiqueta, detalles):
    """Empareja dos listas por sus primeros campos y avisa de lo que sobra o falta."""
    claves = [[tuple(fila[:largo_de_clave]) for fila in lado] for lado in (antes, despues)]
    emparejador = SequenceMatcher(None, claves[0], claves[1], autojunk=False)
    for operacion, a1, a2, b1, b2 in emparejador.get_opcodes():
        if operacion == 'equal':
            yield from zip(antes[a1:a2], despues[b1:b2])
        else:
            detalles.append(f'{etiqueta}: {operacion}; antes {claves[0][a1:a2][:3]}; después {claves[1][b1:b2][:3]}')


def preparar(captura):
    """Las cajas y los textos sin el interior de los íconos, como [clave..., x, y, ancho, alto]."""
    if 'iconos' not in captura:
        return {'cajas': captura['cajas'], 'textos': captura['textos']}
    # Cajas: [..., es_icono, dentro]. Textos: [..., dentro].
    cajas = [[fila[0], renombrar(fila[1]) if fila[6] else fila[1], *fila[2:]] for fila in captura['cajas']]
    return {'cajas': [fila[:6] for fila in cajas if not fila[7]],
            'textos': [fila[:7] for fila in captura['textos'] if not fila[7]]}


def cajas_de_iconos(captura):
    """[x, y, ancho, alto] de cada ícono; vacío en las capturas sin íconos marcados."""
    return [fila[2:6] for fila in captura['cajas'] if fila[6]] if 'iconos' in captura else []


def dibujos_de_iconos(captura):
    """[x, y, ancho, alto] de cada dibujo: el SVG o, en las capturas con la tipografía, el glifo."""
    if 'iconos' not in captura:
        return []
    return ([fila[2:6] for fila in captura['cajas'] if fila[0] == 'svg' and fila[7]]
            or [fila[3:7] for fila in captura['textos'] if fila[7]])


def comparar_captura(antes, despues):
    """Devuelve (detalles, comparados, mayor desplazamiento en px) de una captura."""
    detalles, comparados, mayor = [], 0, 0.0
    if antes['resumen']['ancho'] != despues['resumen']['ancho']:
        detalles.append(f'ancho distinto: {antes["resumen"]["ancho"]} y {despues["resumen"]["ancho"]}')
    if antes.get('iconos') != despues.get('iconos'):
        detalles.append(f'cantidad de íconos distinta: {antes.get("iconos")} y {despues.get("iconos")}')
    viejas, nuevas = preparar(antes), preparar(despues)
    # Elementos: [etiqueta, clases, x, y, ancho, alto]. Textos: [etiqueta, familia, grosor, x, y, ancho, alto].
    for nombre, largo in (('cajas', 2), ('textos', 3)):
        for viejo, nuevo in emparejar(viejas[nombre], nuevas[nombre], largo, nombre, detalles):
            comparados += 1
            distancia = desplazamiento(viejo[largo:], nuevo[largo:])
            mayor = max(mayor, distancia)
            if distancia > TOLERANCIA_PX:
                detalles.append(f'{nombre}: {" ".join(map(str, viejo[:largo]))[:80]} '
                                f'{viejo[largo:]} -> {nuevo[largo:]}')
    viejos, nuevos = dibujos_de_iconos(antes), dibujos_de_iconos(despues)
    if len(viejos) != len(nuevos):
        detalles.append(f'dibujos: antes {len(viejos)}, después {len(nuevos)}')
    else:
        clases = [fila[1] for fila in despues['cajas'] if fila[6]] if 'iconos' in despues else []
        for indice, (viejo, nuevo) in enumerate(zip(viejos, nuevos)):
            comparados += 1
            distancia = desplazamiento(viejo, nuevo)
            mayor = max(mayor, distancia)
            if distancia > TOLERANCIA_PX:
                detalles.append(f'dibujo {indice} «{clases[indice][:60]}» {viejo} -> {nuevo}')
    return detalles, comparados, mayor


def comparar_imagenes(carpeta):
    """Líneas sobre las imágenes con el mismo nombre en `antes/` y `despues/`; y si alguna difiere."""
    try:
        from PIL import Image, ImageChops, ImageDraw
    except ImportError:
        return ['Imágenes: sin Pillow, no se compararon.'], False
    nombres = sorted({r.name for r in (carpeta / 'antes').glob('*.png')}
                     & {r.name for r in (carpeta / 'despues').glob('*.png')})
    lineas, distintas = [], 0
    for nombre in nombres:
        with Image.open(carpeta / 'antes' / nombre) as a, Image.open(carpeta / 'despues' / nombre) as d:
            if a.size != d.size:
                lineas.append(f'  - {nombre}: tamaño {a.size} -> {d.size}')
                distintas += 1
                continue
            viejas, nuevas = a.convert('RGB'), d.convert('RGB')
        tapadas = []
        for lado in ('antes', 'despues'):
            volcado = carpeta / lado / Path(nombre).with_suffix('.json').name
            if volcado.is_file():
                tapadas += cajas_de_iconos(json.loads(volcado.read_text(encoding='utf-8')))
        for x, y, ancho, alto in tapadas:
            if ancho > 0 and alto > 0:
                for imagen in (viejas, nuevas):
                    ImageDraw.Draw(imagen).rectangle((x - 1, y - 1, x + ancho + 1, y + alto + 1), fill='black')
        zona = ImageChops.difference(viejas, nuevas).getbbox()
        if zona:
            lineas.append(f'  - {nombre}: cambia la zona {zona}')
            distintas += 1
    return [f'Imágenes comparadas: {len(nombres)}; con diferencias: {distintas}'] + lineas, bool(distintas)


def comparar(carpeta, por_captura=DETALLES_POR_CAPTURA):
    """Devuelve (líneas del informe, código de salida). Con `por_captura=None` van todos los detalles."""
    antes, despues = capturas(carpeta / 'antes'), capturas(carpeta / 'despues')
    comunes = sorted(antes.keys() & despues.keys())
    sueltas = sorted(antes.keys() ^ despues.keys())
    lineas = [f'Capturas: antes {len(antes)}, después {len(despues)}, comparadas {len(comunes)}']
    if sueltas:
        lineas.append(f'Sin pareja: {", ".join(sueltas)}')
    lineas += [f'Clase de ícono renombrada: «{inicio}…{antes}» -> «{inicio}…{despues}»'
               for inicio, antes, despues in CLASES_RENOMBRADAS]

    total, mayor_de_todas, con_diferencias, detalle = 0, 0.0, 0, []
    for nombre in comunes:
        a = json.loads(antes[nombre].read_text(encoding='utf-8'))
        d = json.loads(despues[nombre].read_text(encoding='utf-8'))
        detalles, comparados, mayor = comparar_captura(a, d)
        total += comparados
        mayor_de_todas = max(mayor_de_todas, mayor)
        if detalles:
            con_diferencias += 1
            detalle.append(f'* {nombre}: {len(detalles)} diferencias')
            detalle += [f'  - {linea}' for linea in detalles[:por_captura]]
    lineas.append(f'Cajas y textos comparados: {total}; capturas con diferencias de más de '
                  f'{TOLERANCIA_PX} px o de estructura: {con_diferencias}; mayor desplazamiento: {mayor_de_todas:.1f} px')

    de_imagenes, imagenes_distintas = comparar_imagenes(carpeta)
    lineas += detalle + de_imagenes
    if not comunes or sueltas:
        codigo = 2
    else:
        codigo = int(bool(con_diferencias or imagenes_distintas))
    lineas.append(['RESULTADO: sin diferencias', 'RESULTADO: HAY DIFERENCIAS', 'RESULTADO: FALTAN CAPTURAS'][codigo])
    return lineas, codigo


def main(argumentos):
    for flujo in (sys.stdout, sys.stderr):
        flujo.reconfigure(encoding='utf-8')
    if len(argumentos) != 1:
        sys.stderr.write(__doc__)
        return 2
    carpeta = Path(argumentos[0])
    lineas, codigo = comparar(carpeta)
    if carpeta.is_dir():
        completas, _ = comparar(carpeta, por_captura=None)
        (carpeta / 'comparacion-cajas.txt').write_text('\n'.join(completas) + '\n', encoding='utf-8', newline='\n')
    sys.stdout.write('\n'.join(lineas) + '\n')
    return codigo


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
