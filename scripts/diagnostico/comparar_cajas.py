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


def comparar_captura(antes, despues):
    """Devuelve (detalles, comparados, mayor desplazamiento en px) de una captura."""
    detalles, comparados, mayor = [], 0, 0.0
    if antes['resumen']['ancho'] != despues['resumen']['ancho']:
        detalles.append(f'ancho distinto: {antes["resumen"]["ancho"]} y {despues["resumen"]["ancho"]}')
    # Elementos: [etiqueta, clases, x, y, ancho, alto]. Textos: [etiqueta, familia, grosor, x, y, ancho, alto].
    for nombre, largo in (('cajas', 2), ('textos', 3)):
        for viejo, nuevo in emparejar(antes[nombre], despues[nombre], largo, nombre, detalles):
            comparados += 1
            distancia = desplazamiento(viejo[largo:], nuevo[largo:])
            mayor = max(mayor, distancia)
            if distancia > TOLERANCIA_PX:
                detalles.append(f'{nombre}: {" ".join(map(str, viejo[:largo]))[:80]} '
                                f'{viejo[largo:]} -> {nuevo[largo:]}')
    return detalles, comparados, mayor


def comparar_imagenes(carpeta):
    """Líneas sobre las imágenes con el mismo nombre en `antes/` y `despues/`; y si alguna difiere."""
    try:
        from PIL import Image, ImageChops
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
            zona = ImageChops.difference(a.convert('RGB'), d.convert('RGB')).getbbox()
        if zona:
            lineas.append(f'  - {nombre}: cambia la zona {zona}')
            distintas += 1
    return [f'Imágenes comparadas: {len(nombres)}; con diferencias: {distintas}'] + lineas, bool(distintas)


def comparar(carpeta):
    """Devuelve (líneas del informe, código de salida)."""
    antes, despues = capturas(carpeta / 'antes'), capturas(carpeta / 'despues')
    comunes = sorted(antes.keys() & despues.keys())
    sueltas = sorted(antes.keys() ^ despues.keys())
    lineas = [f'Capturas: antes {len(antes)}, después {len(despues)}, comparadas {len(comunes)}']
    if sueltas:
        lineas.append(f'Sin pareja: {", ".join(sueltas)}')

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
            detalle += [f'  - {linea}' for linea in detalles[:DETALLES_POR_CAPTURA]]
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
        (carpeta / 'comparacion-cajas.txt').write_text('\n'.join(lineas) + '\n', encoding='utf-8', newline='\n')
    sys.stdout.write('\n'.join(lineas) + '\n')
    return codigo


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
