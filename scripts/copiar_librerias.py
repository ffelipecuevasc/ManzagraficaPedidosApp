"""Copia las librerías JavaScript de node_modules/ a static/vendor/ (08-07, RDA-033).

Uso, con las dependencias de Node instaladas (`pnpm install`):

    python scripts/copiar_librerias.py

Copia solo los archivos de la lista LIBRERIAS, sin cambiarles un byte, y escribe
`static/vendor/manifiesto.json` con la versión, la licencia, el tamaño y el SHA-256 de cada uno. La suite
compara los archivos con ese manifiesto y las versiones con `package.json` (guardia G34).

Para actualizar una librería: el desarrollador cambia la versión con `pnpm add -DE`, corre este guion y revisa
los flujos de docs/operacion/pruebas.md. Los archivos de static/vendor/ no se editan a mano.

No llama a Node ni usa la red. El servidor no lo corre: recibe los archivos ya versionados.
"""
import hashlib
import json
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DESTINO = 'static/vendor'
MANIFIESTO = 'manifiesto.json'

# paquete -> {archivo dentro del paquete: archivo dentro de static/vendor/<paquete>/}
LIBRERIAS = {
    'jquery': {
        'dist/jquery.min.js': 'jquery.min.js',
        'LICENSE.txt': 'LICENSE.txt',
    },
    'select2': {
        'dist/js/select2.min.js': 'select2.min.js',
        'dist/css/select2.min.css': 'select2.min.css',
        'LICENSE.md': 'LICENSE.md',
    },
    'summernote': {
        'dist/summernote-lite.min.js': 'summernote-lite.min.js',
        # El script nombra su mapa en la última línea: sin él, `collectstatic` con huella falla.
        'dist/summernote-lite.min.js.map': 'summernote-lite.min.js.map',
        'dist/summernote-lite.min.css': 'summernote-lite.min.css',
        'dist/font/summernote.eot': 'font/summernote.eot',
        'dist/font/summernote.ttf': 'font/summernote.ttf',
        'dist/font/summernote.woff': 'font/summernote.woff',
        'dist/font/summernote.woff2': 'font/summernote.woff2',
        'dist/lang/summernote-es-ES.min.js': 'lang/summernote-es-ES.min.js',
        'LICENSE': 'LICENSE',
    },
}


class CopiaImposible(Exception):
    """Falta un paquete o un archivo, o la versión instalada no es la de package.json."""


def _leer_json(ruta):
    return json.loads(ruta.read_text(encoding='utf-8'))


def revisar(raiz, librerias=LIBRERIAS):
    """Comprueba todo antes de escribir nada. Devuelve {paquete: (versión, licencia)}."""
    raiz = Path(raiz)
    pedidas = _leer_json(raiz / 'package.json').get('devDependencies', {})
    datos = {}
    for paquete, archivos in librerias.items():
        origen = raiz / 'node_modules' / paquete
        if not (origen / 'package.json').is_file():
            raise CopiaImposible(f'Falta node_modules/{paquete}: corre `pnpm install`.')
        instalado = _leer_json(origen / 'package.json')
        if instalado['version'] != pedidas.get(paquete):
            raise CopiaImposible(f'{paquete}: está instalada la {instalado["version"]} y package.json '
                                 f'pide la {pedidas.get(paquete)}.')
        faltan = [archivo for archivo in archivos if not (origen / archivo).is_file()]
        if faltan:
            raise CopiaImposible(f'{paquete}: no encuentro {", ".join(faltan)}.')
        datos[paquete] = (instalado['version'], instalado['license'])
    return datos


def copiar(raiz=RAIZ, librerias=LIBRERIAS):
    """Rehace la carpeta de cada librería y escribe el manifiesto. Devuelve el manifiesto."""
    raiz = Path(raiz)
    manifiesto = {}
    for paquete, (version, licencia) in revisar(raiz, librerias).items():
        origen = raiz / 'node_modules' / paquete
        destino = raiz / DESTINO / paquete
        if destino.exists():
            shutil.rmtree(destino)    # así no queda un archivo de la versión anterior
        archivos = {}
        for desde, hasta in sorted(librerias[paquete].items(), key=lambda par: par[1]):
            contenido = (origen / desde).read_bytes()
            (destino / hasta).parent.mkdir(parents=True, exist_ok=True)
            (destino / hasta).write_bytes(contenido)
            archivos[hasta] = {'bytes': len(contenido), 'sha256': hashlib.sha256(contenido).hexdigest()}
        manifiesto[paquete] = {'version': version, 'licencia': licencia, 'archivos': archivos}
    texto = json.dumps(manifiesto, indent=2, ensure_ascii=False) + '\n'
    (raiz / DESTINO / MANIFIESTO).write_bytes(texto.encode('utf-8'))
    return manifiesto


def main():
    try:
        manifiesto = copiar()
    except CopiaImposible as error:
        print(error, file=sys.stderr)
        return 1
    for paquete, datos in manifiesto.items():
        peso = sum(archivo['bytes'] for archivo in datos['archivos'].values())
        print(f'{paquete} {datos["version"]}: {len(datos["archivos"])} archivos, {peso} bytes')
    return 0


if __name__ == '__main__':
    sys.exit(main())
