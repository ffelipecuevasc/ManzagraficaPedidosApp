"""Compara las capturas de estilos «antes» (CDN de Tailwind) y «después» (CSS compilado). Iteración 08-05, paso 19.

Uso, desde la raíz del repositorio:

    python scripts/diagnostico/comparar_estilos.py <carpeta>

`<carpeta>` contiene `antes/` y `despues/`, con las capturas `<modo>-<ancho>-<NN>-<nombre>.json` que tomó
el navegador de pruebas (el método está en la bitácora de la 08-05). El script solo lee esas capturas (y
`static/css/tailwind.css`, para los `@keyframes`) y escribe el informe completo en
`<carpeta>/comparacion-estilos.txt`. No usa Django, ni la base, ni la red.

Informa:

(a) los selectores que generaba el CDN y que no están en `tailwind.css`. Los dos lados los entrega el
    navegador ya normalizados, así que las reglas que une el minificador se comparan igual, una a una;
(b) las propiedades calculadas que cambian en algún elemento (también en `::before`, `::after` y
    `::placeholder`), agrupadas por propiedad y par de valores, y los elementos que sobran o faltan;
y comprueba que ninguna pantalla «después» pida el CDN.

Código de salida: 0 sin diferencias; 1 con diferencias; 2 si faltan capturas.
"""
import json
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

NOMBRE_DE_CAPTURA = re.compile(r'^(claro|oscuro)-(360|1280)-\d\d-.+\.json$')
CAPTURAS_ESPERADAS = 96
PARTES = ('', '::before', '::after', '::placeholder')
LIMITE_EN_PANTALLA = 60
# La captura «antes» del acceso guardó las clases cortadas a 100 caracteres: se empareja por ese comienzo.
LARGO_DE_CLASES = 100
# La captura «después» no lista los @keyframes: esos se buscan en la hoja compilada.
HOJA_COMPILADA = Path(__file__).resolve().parents[2] / 'static' / 'css' / 'tailwind.css'


def recortar(texto, largo=90):
    return texto if len(texto) <= largo else texto[:largo - 1] + '…'


def capturas(carpeta):
    return {r.name: r for r in carpeta.glob('*.json') if NOMBRE_DE_CAPTURA.match(r.name)}


def describir(elemento):
    etiqueta, clases = elemento[0], elemento[1]
    return recortar(f'<{etiqueta} class="{clases}">' if clases else f'<{etiqueta}>')


def clave(elemento):
    return elemento[0], elemento[1][:LARGO_DE_CLASES]


def propiedades(captura, indice):
    """Las propiedades calculadas de una combinación, por nombre; None si el elemento no existe (-1)."""
    if indice == -1:
        return None
    return dict(zip(captura['nombres'], captura['estilos'][indice]))


def comparar_pantalla(nombre, antes, despues, diferencias, estructura):
    """Compara elemento por elemento una captura. Devuelve cuántos elementos quedaron emparejados."""
    viejos, nuevos = antes['elementos'], despues['elementos']
    emparejador = SequenceMatcher(None, [clave(e) for e in viejos], [clave(e) for e in nuevos], autojunk=False)
    vistos = {}
    comparados = 0
    for operacion, a1, a2, b1, b2 in emparejador.get_opcodes():
        if operacion != 'equal':
            estructura.append((nombre, operacion, [describir(e) for e in viejos[a1:a2]],
                               [describir(e) for e in nuevos[b1:b2]]))
            continue
        for viejo, nuevo in zip(viejos[a1:a2], nuevos[b1:b2]):
            comparados += 1
            for parte, i, j in zip(PARTES, viejo[2:], nuevo[2:]):
                if (i, j) not in vistos:
                    x, y = propiedades(antes, i), propiedades(despues, j)
                    if x is None or y is None:
                        vistos[i, j] = [] if x is y else [('(existe)', str(x is not None), str(y is not None))]
                    else:
                        vistos[i, j] = [(p, x.get(p, '(sin la propiedad)'), y.get(p, '(sin la propiedad)'))
                                        for p in sorted(x.keys() | y.keys()) if x.get(p) != y.get(p)]
                for propiedad, valor_antes, valor_despues in vistos[i, j]:
                    grupo = diferencias.setdefault(
                        (propiedad + parte, valor_antes, valor_despues),
                        {'veces': 0, 'capturas': set(), 'ejemplo': describir(nuevo)})
                    grupo['veces'] += 1
                    grupo['capturas'].add(nombre)
    return comparados


def comparar(carpeta):
    """Devuelve (líneas del informe, código de salida)."""
    antes, despues = capturas(carpeta / 'antes'), capturas(carpeta / 'despues')
    comunes = sorted(antes.keys() & despues.keys())
    lineas = [f'Capturas: antes {len(antes)}, después {len(despues)}, comparadas {len(comunes)} '
              f'(se esperan {CAPTURAS_ESPERADAS})']
    for titulo, sobra in (('Solo en antes', antes.keys() - despues.keys()),
                          ('Solo en después', despues.keys() - antes.keys())):
        if sobra:
            lineas.append(f'{titulo}: {", ".join(sorted(sobra))}')
    if not comunes:
        return lineas, 2

    selectores_cdn, selectores_compilados = set(), set()
    con_cdn, sin_compilado, antes_sin_cdn, anchos_distintos = [], [], [], []
    diferencias, estructura, comparados = {}, [], 0
    for nombre in comunes:
        a = json.loads(antes[nombre].read_text(encoding='utf-8'))
        d = json.loads(despues[nombre].read_text(encoding='utf-8'))
        selectores_cdn.update(a['selectores'])
        selectores_compilados.update(d['selectores'])
        if any('tailwindcss.com' in h for h in d['head']):
            con_cdn.append(nombre)
        if not any('css/tailwind.' in h for h in d['head']):
            sin_compilado.append(nombre)
        if not any('tailwindcss.com' in h for h in a['head']):
            antes_sin_cdn.append(nombre)
        if a['resumen']['ancho'] != d['resumen']['ancho']:
            anchos_distintos.append(nombre)
        comparados += comparar_pantalla(nombre, a, d, diferencias, estructura)

    lineas.append(f'<head> «después»: piden el CDN {len(con_cdn)}; sin css/tailwind.css {len(sin_compilado)}. '
                  f'<head> «antes» sin el CDN: {len(antes_sin_cdn)}. Anchos distintos: {len(anchos_distintos)}')
    for titulo, nombres in (('Piden el CDN', con_cdn), ('Sin tailwind.css', sin_compilado),
                            ('«antes» sin CDN', antes_sin_cdn), ('Ancho distinto', anchos_distintos)):
        if nombres:
            lineas.append(f'  {titulo}: {", ".join(nombres)}')

    hoja = HOJA_COMPILADA.read_text(encoding='utf-8') if HOJA_COMPILADA.is_file() else ''
    faltan = sorted(s for s in selectores_cdn - selectores_compilados
                    if not (s.startswith('@keyframes ') and f'{s}{{' in hoja))
    lineas += ['', f'(a) Selectores: CDN {len(selectores_cdn)}; tailwind.css {len(selectores_compilados)}; '
                   f'del CDN que faltan en tailwind.css: {len(faltan)}']
    lineas += [f'  - {s}' for s in faltan]

    pantallas_con_estilo = {n for g in diferencias.values() for n in g['capturas']}
    lineas += ['', f'(b) Elementos comparados: {comparados}; diferencias de propiedad distintas: {len(diferencias)} '
                   f'en {len(pantallas_con_estilo)} capturas; diferencias de estructura: {len(estructura)}']
    for (propiedad, va, vd), g in sorted(diferencias.items(), key=lambda par: (-par[1]['veces'], par[0])):
        ejemplos = sorted(g['capturas'])
        lineas.append(f'  - {propiedad}: «{recortar(va, 60)}» -> «{recortar(vd, 60)}» | {g["veces"]} veces en '
                      f'{len(ejemplos)} capturas (p. ej. {ejemplos[0]}) | {g["ejemplo"]}')
    for nombre, operacion, quitados, puestos in estructura:
        lineas.append(f'  * estructura en {nombre}: {operacion}; antes {quitados[:4]}; después {puestos[:4]}')

    if len(comunes) < CAPTURAS_ESPERADAS:
        return lineas, 2
    hay = bool(faltan or diferencias or estructura or con_cdn or sin_compilado or anchos_distintos)
    lineas += ['', 'RESULTADO: HAY DIFERENCIAS' if hay else 'RESULTADO: sin diferencias']
    return lineas, int(hay)


def main(argumentos):
    for flujo in (sys.stdout, sys.stderr):
        flujo.reconfigure(encoding='utf-8')
    if len(argumentos) != 1:
        sys.stderr.write(__doc__)
        return 2
    carpeta = Path(argumentos[0])
    lineas, codigo = comparar(carpeta)
    informe = carpeta / 'comparacion-estilos.txt'
    if informe.parent.is_dir():
        informe.write_text('\n'.join(lineas) + '\n', encoding='utf-8', newline='\n')
    sys.stdout.write('\n'.join(lineas[:LIMITE_EN_PANTALLA]) + '\n')
    if len(lineas) > LIMITE_EN_PANTALLA:
        sys.stdout.write(f'… {len(lineas) - LIMITE_EN_PANTALLA} líneas más en el informe.\n')
        sys.stdout.write(lineas[-1] + '\n')
    sys.stdout.write(f'Informe: {informe}\n')
    return codigo


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
