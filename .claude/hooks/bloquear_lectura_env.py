"""Hook PreToolUse de Claude Code: impide leer el contenido de `.env`, directa o indirectamente.

`.env` guarda la clave secreta de Django y la contraseña de MySQL. Las reglas `Read(...)` de
`settings.json` solo gobiernan las herramientas de lectura de Claude Code; no ven un `cat`, un
`grep -r`, un guion de Python ni un `docker compose config` que imprima las variables ya
interpoladas. Este hook revisa cada llamada antes de ejecutarla y la bloquea (código 2) si
puede exponer el contenido de `.env` o de una variante (`.env.local`, `.env.production`...).

`.env.example` queda permitido: es la plantilla sin valores.

A diferencia de `bloquear_comandos_fragiles.py`, este hook **falla cerrado**: si no puede leer
su entrada, bloquea. Un hook de comodidad puede dejar pasar ante un error suyo; uno de
seguridad no.

Usa solo la biblioteca estándar. Es una barrera heurística, no un sandbox: no detecta un
nombre armado por partes ni codificado (ver `.claude/README.md`).
"""

import fnmatch
import json
import os
import re
import sys

PERMITIDOS = {".env.example"}  # variantes que sí se pueden leer (en minúsculas)
TAMANO_MAXIMO_GUION = 1_000_000  # bytes que se revisan de un guion antes de ejecutarlo

# `.env` como nombre de archivo, con o sin sufijos (`.env.local`, `.env.example`).
# No calza con `.venv`, `.envrc`, `config.env` ni `process.env`.
REFERENCIA_ENV = re.compile(r"(?<![\w.\-$])\.env((?:\.[\w\-]+)*)(?![\w\-])", re.IGNORECASE)

# Argumentos que EXCLUYEN archivos de una búsqueda: se quitan antes de buscar `.env`,
# porque `grep -r --exclude=.env` es justamente lo que se quiere permitir.
EXCLUSIONES = [
    re.compile(r"--exclude(?:-dir)?(?:=|\s+)(['\"]?)[^\s'\"]*\1"),               # grep
    re.compile(r"(?:-g|--glob|--iglob)(?:=|\s+)(['\"]?)![^\s'\"]*\1"),             # rg, solo con «!»
    re.compile(r"-Exclude\s+(['\"]?)[^\s'\"]*\1", re.IGNORECASE),                  # PowerShell
    re.compile(r"(['\"]?):(?:!|\^|\(exclude\))[^\s'\"]*\1"),                       # git, pathspec
    re.compile(r"(?:!|-not)\s+-i?name\s+(['\"]?)[^\s'\"]*\1"),                     # find
]

# Comandos que imprimen variables de entorno o la configuración ya cargada desde `.env`.
COMANDOS_QUE_EXPONEN = [
    (re.compile(r"\bdiffsettings\b"), "`diffsettings` imprime la configuración cargada desde .env"),
    (re.compile(r"\bdocker(?:-compose|\s+compose)\b[^;&|]*\bconfig\b"),
     "`docker compose config` imprime compose.yaml con las variables de .env ya reemplazadas"),
    (re.compile(r"\bdocker\b[^;&|]*\binspect\b"),
     "`docker inspect` muestra las variables del contenedor (MYSQL_ROOT_PASSWORD)"),
    (re.compile(r"\bprintenv\b"), "`printenv` imprime las variables de entorno"),
    (re.compile(r"(?:^|[;&|(]\s*|\bxargs\s+|\bexec\s+)env\s*(?:$|[;&|)>])"),
     "`env` sin comando imprime las variables de entorno"),
    (re.compile(r"(?:^|[;&|(]\s*)(?:set|export\s+-p|declare\s+-x)\s*(?:$|[;&|)>])"),
     "el comando imprime las variables de entorno"),
    (re.compile(r"GetEnvironmentVariables?\b", re.IGNORECASE),
     "el comando lee variables de entorno"),
]

# Señales de que un código en línea o un guion lee secretos o variables de entorno.
LECTURA_DE_SECRETOS = re.compile(
    r"dotenv|\bgetenv\b|\benviron\b(?!\s*\.\s*setdefault)|process\.env|GetEnvironmentVariable"
    r"|SECRET_KEY|DB_PASSWORD|DATABASE_URL|settings\.DATABASES",
    re.IGNORECASE,
)
# En un guion basta con detectar el acceso: un comentario que nombra DB_PASSWORD no lo lee.
LECTURA_EN_GUION = re.compile(
    r"\b(?:load_dotenv|dotenv_values|find_dotenv)\b"
    r"|\b(?:from|import)\s+dotenv\b"
    r"|(?:import_module|__import__)\s*\(\s*['\"]dotenv"
    r"|\bgetenv\b|\benviron\b(?!\s*\.\s*setdefault)|process\.env|GetEnvironmentVariable"
    r"|settings\s*\.\s*(?:SECRET_KEY|DATABASES)",
    re.IGNORECASE,
)
CODIGO_EN_LINEA = re.compile(
    r"\b(?:python[0-9.]*|py|node|bash|sh|pwsh|powershell)(?:\.exe)?\b[^;&|]*\s"
    r"(?:-c|-e|-p|--eval|--print|-Command)\b",
    re.IGNORECASE,
)
GUION = re.compile(r"[^\s'\"|;&<>()]+\.(?:py|js|mjs|cjs|sh|bash|ps1)\b", re.IGNORECASE)
REDIRECCION_ENTRADA = re.compile(r"<\s*(['\"]?)([^\s'\"|;&<>()]+)\1")
TOKEN = re.compile(r"[^\s'\"|;&<>()]+")

# Para saber si un comando EJECUTA código: se parte en segmentos (;, &, |, &&, ||, saltos de
# línea) y se mira la primera palabra de cada uno, sin asignaciones ni prefijos como `time`.
SEPARADORES = re.compile(r"&&|\|\||[;&|\n]")
PREFIJOS = re.compile(r"^(?:[A-Za-z_]\w*=\S*\s+|(?:sudo|time|exec|nohup|command|env)\s+)*")
INTERPRETE = re.compile(
    r"^(?:[^\s'\"]*[\\/])?"
    r"(?:python[0-9.]*|py|node|deno|bun|bash|sh|zsh|pwsh|powershell|uv|poetry|pipenv|source|\.)"
    r"(?:\.exe)?['\"]?(?=\s|$)",
    re.IGNORECASE,
)

MENSAJE = (
    "Bloqueado por .claude/hooks/bloquear_lectura_env.py: {motivo}. "
    "Está prohibido leer el contenido de .env y de sus variantes (AGENTS.md, sección 6). "
    "Si necesitas saber qué variables existen, lee .env.example. Si necesitas un valor, "
    "pídele al desarrollador que confirme lo que haga falta, sin copiar el valor. En búsquedas "
    "recursivas, limita la ruta a una carpeta de código (pedidos/, docs/, scripts/) o excluye .env "
    "(grep --exclude='.env*', rg sin --hidden, git grep). No reintentes por otro camino."
)


def nombre_de(ruta: str) -> str:
    return re.split(r"[\\/]", ruta.rstrip("\\/"))[-1]


def es_env_prohibido(ruta: str) -> bool:
    """True si la ruta (o el destino real de un enlace) es .env o una variante no permitida."""
    candidatos = [ruta]
    try:
        candidatos.append(os.path.realpath(ruta))
    except (OSError, ValueError):
        pass
    for candidato in candidatos:
        nombre = nombre_de(candidato).lower()
        if (nombre == ".env" or nombre.startswith(".env.")) and nombre not in PERMITIDOS:
            return True
    return False


def menciona_env(texto: str) -> bool:
    for coincidencia in REFERENCIA_ENV.finditer(texto):
        if (".env" + coincidencia.group(1)).lower() not in PERMITIDOS:
            return True
    return False


def sin_exclusiones(texto: str) -> str:
    for patron in EXCLUSIONES:
        texto = patron.sub(" ", texto)
    return texto


def comodin_alcanza_env(token: str, es_powershell: bool) -> bool:
    """`cat .e*` o `Get-Content *` también abren .env aunque no lo nombren."""
    if not any(c in token for c in "*?["):
        return False
    nombre = nombre_de(token)
    # En Bash un comodín no alcanza archivos que empiezan con punto si él no empieza con punto.
    if not es_powershell and not nombre.startswith("."):
        return False
    return fnmatch.fnmatch(".env", nombre.lower())


def guion_lee_secretos(ruta: str, cwd: str) -> bool:
    completa = ruta if os.path.isabs(ruta) else os.path.join(cwd or ".", ruta)
    try:
        if not os.path.isfile(completa) or os.path.getsize(completa) > TAMANO_MAXIMO_GUION:
            return False
        with open(completa, encoding="utf-8", errors="ignore") as archivo:
            contenido = archivo.read()
    except OSError:
        return False
    return menciona_env(contenido) or bool(LECTURA_EN_GUION.search(contenido))


def busqueda_recursiva_sin_exclusion(comando: str) -> str | None:
    excluye_env = re.search(r"(?:--exclude|-g|--glob|--iglob|-Exclude)(?:=|\s+)['\"]?!?\.env",
                            comando, re.IGNORECASE)
    if re.search(r"\b[ef]?grep\b[^;&|]*\s(?:-[a-zA-Z]*[rR][a-zA-Z]*|--recursive|"
                 r"--dereference-recursive)(?=\s|$)", comando) and not excluye_env:
        return "`grep -r` recorre archivos ocultos e incluye .env; agrega --exclude='.env*'"
    if re.search(r"\b(?:rg|ripgrep)\b[^;&|]*\s(?:--hidden|--no-ignore\S*|-[a-zA-Z]*u[a-zA-Z]*|-\.)"
                 r"(?=\s|$)", comando) and not excluye_env:
        return "`rg` con --hidden, -u o --no-ignore incluye .env; agrega -g '!.env*'"
    if re.search(r"\bgit\s+grep\b[^;&|]*--(?:untracked|no-index)", comando) and not excluye_env:
        return "`git grep --untracked` o `--no-index` incluye .env"
    if re.search(r"\bfindstr\b[^;&|]*\s/s\b", comando, re.IGNORECASE):
        return "`findstr /s` recorre carpetas e incluye .env"
    if (re.search(r"\b(?:select-string|sls)\b", comando, re.IGNORECASE)
            and re.search(r"-recurse|\b(?:get-childitem|gci|dir|ls)\b", comando, re.IGNORECASE)
            and not excluye_env):
        return "`Select-String` sobre una carpeta incluye .env; agrega -Exclude '.env*'"
    if re.search(r"(?:^|[;&|(]\s*)(?:ag|ack)\s", comando):
        return "`ag` y `ack` pueden incluir .env; usa git grep"
    if re.search(r"\bfind\b", comando) and re.search(r"-exec|-ok\b|\bxargs\b", comando):
        limpio = sin_exclusiones(comando)
        nombres = [n.strip("'\"") for n in re.findall(r"-i?name\s+(\S+)", limpio)]
        if not nombres or any(fnmatch.fnmatch(".env", n.lower()) for n in nombres):
            return "`find` con -exec o xargs puede abrir .env; filtra con -name '*.py' o similar"
    return None


def ejecuta_codigo(comando: str) -> bool:
    """True si algún segmento del comando corre un intérprete o un guion (`./x.py`, `.\\x.ps1`).

    Leer el texto de un guion (`cat`, `sed`, `git diff`) no expone secretos: el código fuente
    no guarda valores. El riesgo aparece al EJECUTARLO, porque puede imprimir lo que lee.
    """
    for segmento in SEPARADORES.split(comando):
        inicio = PREFIJOS.sub("", segmento.strip().lstrip("('\""))
        if not inicio:
            continue
        if INTERPRETE.match(inicio):
            return True
        primero = TOKEN.match(inicio)
        if primero and GUION.fullmatch(primero.group(0)):
            return True
    return False


def revisar_comando(comando: str, cwd: str, es_powershell: bool) -> str | None:
    limpio = sin_exclusiones(comando)
    if menciona_env(limpio):
        return "el comando nombra .env o una de sus variantes"
    for token in TOKEN.findall(limpio):
        if comodin_alcanza_env(token, es_powershell):
            return f"el comodín `{token}` también abre .env"
    for patron, motivo in COMANDOS_QUE_EXPONEN:
        if patron.search(comando):
            return motivo
    for coincidencia in re.finditer(r"\benv:(\w*)", comando, re.IGNORECASE):
        resto = comando[coincidencia.end(1):]
        if not (coincidencia.group(1) and re.match(r"\s*=(?!=)", resto)):
            return "el comando lee variables de entorno de PowerShell (env:)"
    if CODIGO_EN_LINEA.search(comando) and LECTURA_DE_SECRETOS.search(comando):
        return "el código en línea lee variables de entorno o secretos"
    # Solo se revisa el contenido de los guiones cuando el comando ejecuta código. Si ejecuta
    # algo, se revisan TODOS los guiones nombrados (cubre `cat x.py | python -`).
    if ejecuta_codigo(comando):
        rutas = GUION.findall(comando) + [m.group(2) for m in REDIRECCION_ENTRADA.finditer(comando)]
        for ruta in rutas:
            if guion_lee_secretos(ruta.strip("'\""), cwd):
                return f"el guion `{ruta}` lee .env, variables de entorno o secretos"
    return busqueda_recursiva_sin_exclusion(comando)


def revisar_grep(entrada: dict, cwd: str) -> str | None:
    ruta = entrada.get("path") or cwd or "."
    filtro = entrada.get("glob") or ""
    if es_env_prohibido(ruta) or menciona_env(filtro):
        return "la búsqueda apunta a .env"
    if filtro and fnmatch.fnmatch(".env", nombre_de(filtro).lower()):
        return f"el filtro `{filtro}` también abre .env"
    # Una búsqueda sobre una carpeta que contiene .env necesita un filtro que lo deje fuera.
    raiz = os.environ.get("CLAUDE_PROJECT_DIR") or cwd
    env_raiz = os.path.join(raiz, ".env") if raiz else ""
    if env_raiz and os.path.isfile(env_raiz):
        alcance = os.path.realpath(ruta if os.path.isabs(ruta) else os.path.join(cwd or ".", ruta))
        if os.path.realpath(env_raiz).startswith(alcance.rstrip("\\/") + os.sep):
            tipo = (entrada.get("type") or "").lower()
            if not filtro and (not tipo or "env" in tipo):
                return ("la búsqueda recorre la raíz del proyecto, donde está .env; "
                        "agrega glob (por ejemplo '*.py') o type, o limita path a una carpeta de código")
    return None


def textos(valor):
    if isinstance(valor, str):
        yield valor
    elif isinstance(valor, dict):
        for v in valor.values():
            yield from textos(v)
    elif isinstance(valor, list):
        for v in valor:
            yield from textos(v)


def motivo_de_bloqueo(datos: dict) -> str | None:
    herramienta = datos.get("tool_name") or ""
    entrada = datos.get("tool_input") or {}
    cwd = datos.get("cwd") or ""
    if herramienta in ("Bash", "PowerShell"):
        return revisar_comando(entrada.get("command") or "", cwd, herramienta == "PowerShell")
    if herramienta == "Grep":
        return revisar_grep(entrada, cwd)
    if herramienta.startswith("mcp__"):
        # Un MCP (por ejemplo, un navegador) no debe abrir file:///.../.env ni subirlo a una página.
        if any(menciona_env(sin_exclusiones(t)) for t in textos(entrada)):
            return "la herramienta MCP recibe una ruta o dirección que apunta a .env"
        return None
    for campo in ("file_path", "notebook_path", "path"):
        valor = entrada.get(campo)
        if isinstance(valor, str) and es_env_prohibido(valor):
            return f"la herramienta {herramienta} apunta a .env"
    return None


def main() -> int:
    try:
        sys.stdin.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
        datos = json.load(sys.stdin)
        motivo = motivo_de_bloqueo(datos)
    except Exception as error:  # falla cerrado: ante la duda, no se ejecuta
        sys.stderr.write(MENSAJE.format(motivo=f"el hook no pudo revisar la llamada ({type(error).__name__})"))
        return 2
    if motivo is None:
        return 0
    sys.stderr.write(MENSAJE.format(motivo=motivo))
    return 2


if __name__ == "__main__":
    sys.exit(main())