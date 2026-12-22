"""Compila los estilos de Tailwind en static/css/tailwind.css (08-05, RDA-010).

Uso, con las dependencias de Node instaladas (`pnpm install`):

    python scripts/compilar_css.py              compila, minifica y anota la huella de las fuentes
    python scripts/compilar_css.py --observar   recompila en cada cambio, sin huella (no se versiona)

La huella es un comentario al final del CSS. Si después cambia una plantilla, `index.js`, un `.py` de la
lista de Tailwind, la configuración o las versiones, la suite falla hasta que vuelvas a compilar.

Llama a Node: lo ejecuta el desarrollador. Ni los agentes ni el servidor lo corren.
"""
import argparse
import hashlib
import re
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CONFIGURACION = 'tailwind.config.js'
ENTRADA = 'frontend/entrada.css'
SALIDA = 'static/css/tailwind.css'
HERRAMIENTA = 'node_modules/tailwindcss/lib/cli.js'
PATRON_PIE = re.compile(rb'\s*/\*! huella-fuentes: [0-9a-f]{64} \*/\s*\Z')


class FuentesIncompletas(Exception):
    """Falta un archivo que debe entrar en la compilación."""


def archivos_de_fuentes(raiz):
    """Los archivos de los que depende el CSS, ordenados: lo que barre Tailwind, su configuración,
    la hoja de entrada y package.json (las versiones)."""
    raiz = Path(raiz)
    fijos = [raiz / CONFIGURACION, raiz / ENTRADA, raiz / 'package.json']
    for ruta in fijos:
        if not ruta.is_file():
            raise FuentesIncompletas(f'Falta {ruta.relative_to(raiz).as_posix()}.')
    configuracion = (raiz / CONFIGURACION).read_text(encoding='utf-8')
    lista = re.search(r'\bcontent\s*:\s*\[(?P<rutas>.*?)\]\s*,', configuracion, re.DOTALL)
    patrones = re.findall(r"""['"]([^'"]+)['"]""", lista.group('rutas')) if lista else []
    if not patrones:
        raise FuentesIncompletas(f'No encuentro la lista `content` en {CONFIGURACION}.')

    archivos = set(fijos)
    for patron in patrones:
        encontrados = [ruta for ruta in raiz.glob(patron.removeprefix('./')) if ruta.is_file()]
        if not encontrados:
            # Tailwind no avisaría: las clases de esa ruta simplemente no existirían en el CSS.
            raise FuentesIncompletas(f'La ruta «{patron}» de `content` no encuentra ningún archivo.')
        archivos.update(encontrados)
    return sorted(archivos, key=lambda ruta: ruta.relative_to(raiz).as_posix())


def huella_de_fuentes(raiz):
    """sha256 (hexadecimal) de las fuentes. CRLF cuenta como LF: Windows y el servidor calculan lo mismo."""
    raiz = Path(raiz)
    huella = hashlib.sha256()
    for ruta in archivos_de_fuentes(raiz):
        for parte in (ruta.relative_to(raiz).as_posix().encode('utf-8'),
                      ruta.read_bytes().replace(b'\r\n', b'\n')):
            huella.update(parte)
            huella.update(b'\0')
    return huella.hexdigest()


def anotar_huella(salida, huella):
    """Deja el CSS con fin de línea LF y una sola huella al final."""
    css = salida.read_bytes().replace(b'\r\n', b'\n')
    # La herramienta no reescribe la salida si no cambió: puede traer todavía la huella anterior.
    css = PATRON_PIE.sub(b'', css).rstrip(b'\n')
    salida.write_bytes(css + f'\n/*! huella-fuentes: {huella} */\n'.encode('ascii'))


def main(argumentos=None, raiz=RAIZ):
    analizador = argparse.ArgumentParser(description='Compila static/css/tailwind.css.')
    analizador.add_argument('--observar', action='store_true',
                            help='recompila en cada cambio y no anota la huella (Ctrl+C para salir)')
    opciones = analizador.parse_args(argumentos)
    raiz = Path(raiz)

    node = shutil.which('node')
    if node is None:
        print('No encuentro `node` en esta consola.', file=sys.stderr)
        return 1
    if not (raiz / HERRAMIENTA).is_file():
        print('Tailwind no está instalado: corre `pnpm install` en la raíz del proyecto.', file=sys.stderr)
        return 1
    try:
        # Se calcula antes de compilar: si algo cambia mientras tanto, la suite pedirá compilar de nuevo.
        huella = huella_de_fuentes(raiz)
    except FuentesIncompletas as error:
        print(error, file=sys.stderr)
        return 1

    comando = [node, HERRAMIENTA, '-c', CONFIGURACION, '-i', ENTRADA, '-o', SALIDA, '--minify']
    if opciones.observar:
        print('Observando cambios. Lo que se genera así NO se versiona: al terminar, compila sin --observar.')
        try:
            return subprocess.run(comando + ['--watch'], cwd=raiz).returncode
        except KeyboardInterrupt:
            return 0

    if subprocess.run(comando, cwd=raiz).returncode != 0:
        print(f'La compilación falló: {SALIDA} no quedó al día.', file=sys.stderr)
        return 1
    salida = raiz / SALIDA
    if not salida.is_file():
        print(f'La herramienta terminó sin crear {SALIDA}.', file=sys.stderr)
        return 1
    anotar_huella(salida, huella)
    tamano = f'{salida.stat().st_size:,}'.replace(',', '.')  # miles con punto
    print(f'Listo: {SALIDA}, {tamano} bytes, huella {huella[:12]}.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
