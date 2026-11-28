"""Hook PreToolUse de Claude Code: el navegador de Playwright solo trabaja contra el servidor local de pruebas.

Las listas `allowedOrigins` y `blockedOrigins` de `.claude/mcp/playwright.config.json` son una
comodidad de Playwright: su propia documentación advierte que no son una barrera de seguridad
y que no aplican a las redirecciones. La barrera real es este hook, que corre en Claude Code
antes de cada herramienta (RDA-025):

1. Toda dirección que reciba una herramienta `mcp__playwright__*` debe ser
   `http://127.0.0.1:8001`, `http://localhost:8001` o `http://[::1]:8001` (o `about:blank`).
   Cualquier mención de `pythonanywhere` se bloquea, venga en una dirección o no.
2. El servidor del puerto 8001 solo se puede levantar contra la base de datos inventada
   `manzagrafica_e2e`, nunca contra la réplica: `DATABASE_URL= DB_NAME=manzagrafica_e2e
   python manage.py runserver 127.0.0.1:8001`, desde Bash. `DATABASE_URL=` vacía es
   necesaria porque, si existe en `.env`, `settings.py` la prefiere a `DB_NAME`, y
   `load_dotenv` no pisa una variable que ya existe aunque esté vacía.
   Solo se revisan los comandos que **lanzan** `runserver`: una consulta como `ps | grep runserver`,
   `pgrep -f runserver` o `curl http://127.0.0.1:8001/` pasa, y sirve para comprobar que el
   servidor quedó apagado.

Falla cerrado: si no puede leer su entrada, bloquea. Usa solo la biblioteca estándar.
"""

import json
import re
import sys
from urllib.parse import urlsplit

PUERTO_E2E = 8001
HOSTS_LOCALES = {"127.0.0.1", "localhost", "::1"}
BASE_E2E = "manzagrafica_e2e"

DIRECCION = re.compile(r"\b[a-z][a-z0-9+.\-]*:(?://)?[^\s'\"<>`)]+", re.IGNORECASE)
ESQUEMAS_REVISADOS = {"http", "https", "ws", "wss", "file", "ftp", "javascript", "data", "blob", "view-source", "chrome", "edge"}

# Tramos de un comando: se separan por `;`, `&`, `|`, saltos de línea, comillas invertidas y paréntesis.
SEPARADORES = re.compile(r"[;&|\n`()]")
CONTINUACION_DE_LINEA = re.compile(r"[\\`]\r?\n")
VARIABLES_AL_INICIO = re.compile(r"^\s*(?:[A-Za-z_]\w*=(?:'[^']*'|\"[^\"]*\"|\S*)\s+)*")
# Comandos que solo consultan o detienen procesos: pueden nombrar `runserver` sin lanzarlo.
COMANDOS_DE_CONSULTA = {
    "grep", "egrep", "fgrep", "rg", "ps", "pgrep", "pkill", "kill", "lsof", "ss", "netstat", "curl",
    "tasklist", "taskkill", "findstr", "wmic", "echo", "printf",
    "select-string", "sls", "get-process", "get-ciminstance", "get-wmiobject", "get-nettcpconnection",
    "where-object", "where", "?", "stop-process", "invoke-webrequest", "iwr", "test-netconnection",
}

MENSAJE = (
    "Bloqueado por .claude/hooks/limitar_playwright_a_local.py: {motivo}. "
    "El navegador de Playwright solo trabaja contra el servidor local de pruebas, "
    f"http://127.0.0.1:{PUERTO_E2E}, levantado con la base inventada {BASE_E2E} (RDA-025). "
    "Producción (PythonAnywhere) la revisa solo el desarrollador. No reintentes por otro camino."
)


def direccion_permitida(texto: str) -> bool:
    if texto.strip().lower() == "about:blank":
        return True
    try:
        partes = urlsplit(texto.strip())
        puerto = partes.port
    except ValueError:
        return False
    return (partes.scheme.lower() == "http"
            and (partes.hostname or "").lower() in HOSTS_LOCALES
            and puerto == PUERTO_E2E
            and not partes.username and not partes.password)


def textos(valor):
    if isinstance(valor, str):
        yield valor
    elif isinstance(valor, dict):
        for v in valor.values():
            yield from textos(v)
    elif isinstance(valor, list):
        for v in valor:
            yield from textos(v)


def revisar_playwright(herramienta: str, entrada: dict) -> str | None:
    for texto in textos(entrada):
        if "pythonanywhere" in texto.lower():
            return "la herramienta recibe una dirección o un texto de PythonAnywhere (producción)"
        for coincidencia in DIRECCION.finditer(texto):
            direccion = coincidencia.group(0).rstrip(".,;")
            esquema = direccion.split(":", 1)[0].lower()
            if esquema in ESQUEMAS_REVISADOS and not direccion_permitida(direccion):
                return f"la dirección `{direccion[:120]}` no es el servidor local de pruebas"
    if herramienta == "mcp__playwright__browser_navigate":
        url = entrada.get("url")
        if not isinstance(url, str) or not direccion_permitida(url):
            return f"`browser_navigate` solo acepta http://127.0.0.1:{PUERTO_E2E}/..."
    return None


def es_consulta(segmento: str) -> bool:
    """True si el tramo empieza con un comando que solo mira (grep, ps, curl, netstat...).

    Un comando de consulta puede nombrar `runserver` (por ejemplo `ps | grep runserver`) sin
    lanzar nada. Lo que no se reconoce como consulta se revisa igual: ante la duda, se bloquea.
    """
    sin_variables = VARIABLES_AL_INICIO.sub("", segmento)
    primera = re.match(r"\S+", sin_variables)
    if not primera:
        return False
    nombre = re.split(r"[\\/]", primera.group(0).strip("'\""))[-1].lower()
    return re.sub(r"\.exe$", "", nombre) in COMANDOS_DE_CONSULTA


def revisar_comando(comando: str, es_powershell: bool) -> str | None:
    if not re.search(r"\brunserver\b", comando):
        return None
    # El puerto se busca en todo el comando (así `ADDR=127.0.0.1:8001; ... runserver $ADDR`
    # tampoco pasa); las variables y la consulta/lanzamiento se miran tramo por tramo.
    if not re.search(rf"(?<!\d){PUERTO_E2E}(?!\d)", comando):
        return None
    unido = CONTINUACION_DE_LINEA.sub(" ", comando)
    for tramo in SEPARADORES.split(unido):
        if not re.search(r"\brunserver\b", tramo) or es_consulta(tramo):
            continue
        if es_powershell:
            return ("el servidor de pruebas para Playwright se levanta desde Bash, no desde PowerShell "
                    "(PowerShell no puede dejar DATABASE_URL vacía: la borra, y entonces .env la vuelve a cargar)")
        if not re.search(rf"(?:^|[\s;&|(])DB_NAME=['\"]?{BASE_E2E}['\"]?(?=\s)", tramo):
            return f"el puerto {PUERTO_E2E} es solo para la base {BASE_E2E}; antepone DB_NAME={BASE_E2E}"
        if not re.search(r"(?:^|[\s;&|(])DATABASE_URL=(?:''|\"\")?(?=\s)", tramo):
            return "antepone DATABASE_URL= (vacía) para que settings.py use DB_NAME y no una DATABASE_URL de .env"
    return None


def motivo_de_bloqueo(datos: dict) -> str | None:
    herramienta = datos.get("tool_name") or ""
    entrada = datos.get("tool_input") or {}
    if herramienta.startswith("mcp__playwright__"):
        return revisar_playwright(herramienta, entrada)
    if herramienta in ("Bash", "PowerShell"):
        return revisar_comando(entrada.get("command") or "", herramienta == "PowerShell")
    return None


def main() -> int:
    try:
        sys.stdin.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
        motivo = motivo_de_bloqueo(json.load(sys.stdin))
    except Exception as error:  # falla cerrado
        sys.stderr.write(MENSAJE.format(motivo=f"el hook no pudo revisar la llamada ({type(error).__name__})"))
        return 2
    if motivo is None:
        return 0
    sys.stderr.write(MENSAJE.format(motivo=motivo))
    return 2


if __name__ == "__main__":
    sys.exit(main())
