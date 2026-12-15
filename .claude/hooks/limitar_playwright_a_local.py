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
3. Solo pasan las herramientas de `PERMITIDAS`, revisadas en @playwright/mcp 0.0.86. Una que aparezca
   al actualizar se bloquea hasta que alguien la revise.
4. `filename` solo puede apuntar dentro de `.playwright-mcp/`. Playwright lo resuelve contra la raíz del
   repositorio: sin este límite, una captura podría sobrescribir un archivo del proyecto.
5. PREGUNTA al desarrollador (no bloquea) antes de abrir las pantallas de `RUTAS_SENSIBLES`: el panel
   corre la mantención diaria, y respaldar o restaurar tocan `backups/` y la base.

Falla cerrado: si no puede leer su entrada, bloquea. Usa solo la biblioteca estándar.
"""

import json
import posixpath
import re
import sys
from urllib.parse import parse_qs, unquote, urlsplit

PUERTO_E2E = 8001
HOSTS_LOCALES = {"127.0.0.1", "localhost", "::1"}
BASE_E2E = "manzagrafica_e2e"
CARPETA_SALIDA = ".playwright-mcp"

PERMITIDAS = {
    "browser_navigate", "browser_navigate_back", "browser_snapshot", "browser_take_screenshot",
    "browser_resize", "browser_click", "browser_hover", "browser_type", "browser_fill_form",
    "browser_select_option", "browser_press_key", "browser_wait_for", "browser_find", "browser_tabs",
    "browser_close", "browser_console_messages", "browser_network_requests", "browser_network_request",
    "browser_handle_dialog", "browser_emulate_media", "browser_evaluate", "browser_drag",
}

# Pantallas que hacen algo fuera de la página con solo entrar, o que tienen un botón que lo hace.
# El guardia de `.claude/mcp/inicio-pagina.js` repite esta lista para los clics: se cambian juntas.
RUTAS_SENSIBLES = {
    "/": "el panel corre la mantención diaria: puede ejecutar mysqldump y rotar los archivos de backups/",
    "/base_datos/respaldar_bd": "desde esta pantalla se generan, se rotan y se descargan respaldos de backups/",
    "/base_datos/restaurar_bd": "esta pantalla reemplaza el contenido completo de la base",
}
RUTA_DE_ACCESO = "/accounts/login"

DIRECCION = re.compile(r"\b[a-z][a-z0-9+.\-]*:(?://)?[^\s'\"<>`)]+", re.IGNORECASE)
ESPACIO_DE_NOMBRES = "http://www.w3.org/"  # `createElementNS`: es un nombre, no una dirección
ESQUEMAS_EN_CODIGO = {"http", "https", "ws", "wss", "file", "ftp"}  # en JavaScript, `data:` suele ser una clave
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


def archivo_permitido(texto: str) -> bool:
    ruta = texto.replace("\\", "/")
    if ruta.startswith("/") or ":" in ruta or "~" in ruta:
        return False
    partes = ruta.split("/")
    return len(partes) > 1 and partes[0] == CARPETA_SALIDA and not {"", ".", ".."} & set(partes[1:])


def ruta_normal(ruta: str) -> str:
    """`/base_datos//respaldar_bd/` y `/%62ase_datos/...` son la misma pantalla que la ruta simple."""
    return posixpath.normpath("/" + unquote(ruta).replace("\\", "/").lstrip("/")).lower()


def motivo_sensible(ruta: str) -> str | None:
    ruta = ruta_normal(ruta)
    for sensible, motivo in RUTAS_SENSIBLES.items():
        if ruta == sensible or (sensible != "/" and ruta.startswith(sensible + "/")):
            return motivo
    return None


def revisar_destino(url: str) -> tuple[str, str] | None:
    """Revisa una dirección que el navegador va a abrir (ya se sabe que es local)."""
    partes = urlsplit(url.strip())
    if partes.scheme.lower() != "http":
        return None  # about:blank
    ruta = partes.path or "/"
    if ruta_normal(ruta) == RUTA_DE_ACCESO:
        siguiente = (parse_qs(partes.query).get("next") or [""])[0]
        if not siguiente:
            return "bloquear", ("el acceso sin `next` termina en el panel, que corre la mantención diaria; entra por "
                                f"http://127.0.0.1:{PUERTO_E2E}/accounts/login/?next=/pedidos/lista/")
        ruta = urlsplit(siguiente).path or "/"
    motivo = motivo_sensible(ruta)
    if motivo:
        return "preguntar", (f"el agente quiere abrir {ruta}: {motivo}. Autoriza solo si el servidor del puerto "
                             f"{PUERTO_E2E} usa una carpeta de respaldos ficticia (docs/operacion/pruebas.md, 11.9) "
                             "o si aceptas que toque la real.")
    return None


def cadenas(valor, clave=""):
    if isinstance(valor, str):
        yield clave, valor
    elif isinstance(valor, dict):
        for k, v in valor.items():
            yield from cadenas(v, k)
    elif isinstance(valor, list):
        for v in valor:
            yield from cadenas(v, clave)


def revisar_playwright(herramienta: str, entrada: dict) -> tuple[str, str] | None:
    corta = herramienta.removeprefix("mcp__playwright__")
    if corta not in PERMITIDAS:
        return "bloquear", f"`{corta}` no está en la lista de herramientas revisadas"
    esquemas = ESQUEMAS_EN_CODIGO if corta == "browser_evaluate" else ESQUEMAS_REVISADOS
    for clave, texto in cadenas(entrada):
        if "pythonanywhere" in texto.lower():
            return "bloquear", "la herramienta recibe una dirección o un texto de PythonAnywhere (producción)"
        if clave == "filename" and not archivo_permitido(texto):
            return "bloquear", f"`filename` solo puede apuntar dentro de {CARPETA_SALIDA}/ (llegó `{texto[:120]}`)"
        for coincidencia in DIRECCION.finditer(texto):
            direccion = coincidencia.group(0).rstrip(".,;")
            esquema = direccion.split(":", 1)[0].lower()
            if corta == "browser_evaluate" and direccion.startswith(ESPACIO_DE_NOMBRES):
                continue
            if esquema in esquemas and not direccion_permitida(direccion):
                return "bloquear", f"la dirección `{direccion[:120]}` no es el servidor local de pruebas"
    url = entrada.get("url")
    if corta == "browser_navigate" or url is not None:
        if not isinstance(url, str) or not direccion_permitida(url):
            return "bloquear", f"`{corta}` solo acepta http://127.0.0.1:{PUERTO_E2E}/..."
        return revisar_destino(url)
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


def decidir(datos: dict) -> tuple[str, str] | None:
    """Devuelve («bloquear» | «preguntar», motivo), o None si puede pasar."""
    herramienta = datos.get("tool_name") or ""
    entrada = datos.get("tool_input") or {}
    if herramienta.startswith("mcp__playwright__"):
        return revisar_playwright(herramienta, entrada)
    if herramienta in ("Bash", "PowerShell"):
        motivo = revisar_comando(entrada.get("command") or "", herramienta == "PowerShell")
        return ("bloquear", motivo) if motivo else None
    return None


def main() -> int:
    try:
        sys.stdin.reconfigure(encoding="utf-8")
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
        decision = decidir(json.load(sys.stdin))
    except Exception as error:  # falla cerrado
        decision = ("bloquear", f"el hook no pudo revisar la llamada ({type(error).__name__})")
    if decision is None:
        return 0
    accion, motivo = decision
    if accion == "preguntar":
        json.dump({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": f"[limitar_playwright_a_local] {motivo}",
        }}, sys.stdout, ensure_ascii=False)
        return 0
    sys.stderr.write(MENSAJE.format(motivo=motivo))
    return 2


if __name__ == "__main__":
    sys.exit(main())
