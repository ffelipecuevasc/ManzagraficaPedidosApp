"""Hook PreToolUse de Claude Code: revisa el código de `browser_evaluate` antes de ejecutarlo (RDA-025).

`browser_evaluate` está en `allow` de `settings.json`, para que el agente mida pantallas sin pedir
permiso cada vez. Este hook decide cuándo NO dejarlo pasar solo. Tiene tres salidas:

- BLOQUEA (código 2): red, navegación, código dinámico u ofuscado, el objeto global como valor,
  iframes, APIs del sistema, acciones simuladas (`.click()`, `dispatchEvent`) y el guardia
  [MG-GUARDIA] de `.claude/mcp/inicio-pagina.js`. El agente corrige y sigue, sin molestar a nadie.
- PREGUNTA (código 0 y JSON con «ask»): el código cambia la página (DOM, clases, estilos, valores,
  almacenamiento) o es muy largo. Medir sobre una página alterada puede falsear la revisión, así
  que esa decisión es del desarrollador.
- DEJA PASAR (código 0, sin decisión): lecturas, como `getComputedStyle`, `getBoundingClientRect`,
  `querySelectorAll`, `matchMedia`, `scrollWidth`, `document.fonts`, `performance`, scroll y foco.

Adaptado del hook equivalente de La Jardinera Florería (JavaScript). Aquí se agrega jQuery, que las
plantillas cargan y que tiene sus propios atajos de red (`$.ajax`) y de cambio del DOM (`.addClass`).

Son reglas léxicas: frenan errores del agente e instrucciones inyectadas comunes, no a un atacante
decidido. Las otras barreras son `limitar_playwright_a_local.py`, el guardia de la página y la base
inventada. Falla cerrado. Solo biblioteca estándar.
Prueba: python .claude/hooks/pruebas/probar_hooks.py
"""

import json
import re
import sys

HOOK = "revisar_evaluate_playwright"
HERRAMIENTA = "mcp__playwright__browser_evaluate"
LARGO_MAXIMO = 6000  # caracteres; un guion que mide contraste en una pantalla ocupa unos 3.000

# Asignación (=, +=, -=) que no sea comparación (==, ===) ni flecha (=>).
ASIGNA = r"\s*[+\-]?=(?![=>])"
GLOBALES = r"(?<![\w$.])(?:self|top|parent|frames|opener)"

PROHIBIDO = [
    (r"\b(?:fetch|XMLHttpRequest|WebSocket|EventSource|sendBeacon|RTCPeerConnection|WebTransport"
     r"|importScripts|serviceWorker)\b|(?:\$|\bjQuery)\s*\.\s*(?:ajax|get|post|getJSON|getScript)\b"
     r"|(?<!fonts)\.\s*load\s*\(",
     "red desde la página (fetch, XMLHttpRequest, $.ajax...). Para ver peticiones usa "
     "browser_network_requests y browser_network_request"),
    (r"\bimport\s*\(|\b(?:Shared)?Worker\s*\(|\bnew\s+Image\b",
     "carga de módulos, workers o imágenes desde el código"),
    (r"(?i)\bcreateElement(?:NS)?\s*\(\s*(?:[^,)]*,\s*)?['\"`]\s*(?:script|iframe|frame|link|style|object"
     r"|embed|img|picture|source|video|audio|form|base|meta|portal)\b",
     "crear elementos que cargan recursos o código (script, iframe, link, img, form...). "
     "Un canvas o un div para medir sí está permitido"),
    (r"\.\s*(?:src|srcset|href|action|formAction)\s*=(?![=>])",
     "asignar una dirección (src, href, action) desde el código"),
    (r"\blocation\b",
     "location. La dirección actual viene en la respuesta de cada herramienta; para navegar usa browser_navigate"),
    (r"\bopen\s*\(|\bopen\s*\.\s*(?:call|apply|bind)\b"
     r"|\b(?:window|globalThis|self|top|parent|frames|opener)\s*\.\s*open\b",
     "window.open u open()"),
    (r"\.\s*(?:submit|requestSubmit)\s*\(",
     "enviar un formulario desde el código. Llénalo con browser_fill_form y envíalo con browser_click"),
    (r"\.\s*(?:click|dblclick|trigger|triggerHandler)\s*\(|\bdispatchEvent\s*\(|\.\s*click(?:Confirm|Cancel|Deny)\s*\(",
     "acciones simuladas (.click(), .trigger(), dispatchEvent). Usa browser_click, browser_hover o "
     "browser_press_key, para que la prueba sea real y quede registrada"),
    (r"\bhistory\s*\.\s*(?:go|back|forward)\b",
     "navegar por el historial. Usa browser_navigate_back"),
    (r"\b(?:eval|globalEval|Function|constructor|Reflect|TextDecoder|atob|btoa|unescape|decodeURI"
     r"|decodeURIComponent|fromCharCode|fromCodePoint)\b|__proto__|\bwith\s*\(",
     "código dinámico u ofuscado (eval, Function, constructor, atob, fromCharCode...)"),
    (r"\b(?:setTimeout|setInterval)\s*\(\s*['\"`]",
     "setTimeout o setInterval con texto en vez de una función"),
    (r"\\x[0-9a-fA-F]{2}|\\u\{?[0-9a-fA-F]",
     "secuencias de escape \\x o \\u. Escribe los caracteres tal cual (á, ñ, ó...)"),
    (r"['\"`]\s*\+\s*['\"`]",
     "cadenas armadas por partes ('a' + 'b'). Usa una sola cadena o una plantilla `${a}b`"),
    (r"\[\s*['\"`][\w$]+['\"`]\s*\]\s*(?:\?\.)?\s*\(",
     "llamar a un método por su nombre entre corchetes (el['click']()). Usa el punto"),
    (r"(?<![\w$.])(?:window|globalThis|this)\b(?=\s*(?:\?\.)?\s*\[|\s*[),;\]}]|\s*$)",
     "el objeto global como valor o con corchetes (window[...]). Usa las propiedades por nombre: "
     "innerWidth, scrollY, getComputedStyle(), matchMedia()"),
    (GLOBALES + r"\s*(?:\?\.)?\s*\[|" + GLOBALES + r"\s*\)",
     "self, top, parent, frames u opener como valor o con corchetes"),
    (r"\b(?:defaultView|contentWindow|contentDocument|postMessage)\b",
     "acceso a otras ventanas o iframes (defaultView, contentWindow, postMessage)"),
    (r"\b(?:clipboard|credentials|geolocation|getUserMedia|getDisplayMedia|Notification"
     r"|showOpenFilePicker|showSaveFilePicker)\b",
     "APIs del sistema (portapapeles, credenciales, ubicación, cámara, archivos)"),
    (r"__mgGuardia|MG-GUARDIA",
     "el guardia de .claude/mcp/inicio-pagina.js"),
]

CAMBIA_LA_PAGINA = [
    r"\.\s*(?:innerHTML|outerHTML|innerText|outerText|textContent|nodeValue|className|value|checked|hidden"
    r"|disabled|open|cssText|adoptedStyleSheets)" + ASIGNA,
    r"\.\s*style\s*(?:\.\s*[\w$]+|\[[^\]]*\])?" + ASIGNA,
    r"\.\s*dataset\s*(?:\.\s*[\w$]+|\[[^\]]*\])" + ASIGNA,
    r"\.\s*classList\s*\.\s*(?:add|remove|toggle|replace)\s*\(",
    r"\.\s*(?:setAttribute|setAttributeNS|removeAttribute|toggleAttribute|setProperty|removeProperty|append"
    r"|appendChild|prepend|insertBefore|insertAdjacentHTML|insertAdjacentElement|insertAdjacentText|replaceWith"
    r"|replaceChildren|replaceChild|removeChild|remove|before|after|attachShadow|show|showModal|close|showPopover"
    r"|hidePopover|togglePopover|requestFullscreen|reset|setSelectionRange|setRangeText|setCustomValidity"
    r"|insertRule|deleteRule|replaceSync)\s*\(",
    # Atajos de jQuery que escriben. `.text()` o `.val()` sin argumento leen y pasan.
    r"\.\s*(?:addClass|removeClass|toggleClass|removeAttr|removeProp|empty|detach|hide|toggle|fadeIn|fadeOut"
    r"|fadeToggle|slideUp|slideDown|slideToggle|animate|wrap|wrapAll|wrapInner|unwrap|appendTo|prependTo"
    r"|insertAfter|summernote|select2)\s*\(",
    r"\.\s*(?:html|text|val)\s*\(\s*[^)\s]",
    r"\.\s*(?:css|attr|prop)\s*\(\s*(?:\{|[^(),]*,)",
    r"\bSwal\s*\.\s*\w+\s*\(",
    r"\bdocument\s*\.\s*(?:write|writeln|execCommand|designMode)\b",
    r"\b(?:localStorage|sessionStorage)\s*\.\s*(?:setItem|removeItem|clear)\s*\(",
    r"\b(?:localStorage|sessionStorage)\s*(?:\.\s*[\w$]+|\[[^\]]*\])" + ASIGNA,
    r"\bdocument\s*\.\s*cookie" + ASIGNA,
    r"\b(?:indexedDB|caches)\b",
    r"\bhistory\s*\.\s*(?:pushState|replaceState)\b",
    r"\bObject\s*\.\s*(?:defineProperty|defineProperties|setPrototypeOf)\s*\("
    r"|\bObject\s*\.\s*assign\s*\(\s*(?!\{)",
]

PROHIBIDO = [(re.compile(patron), motivo) for patron, motivo in PROHIBIDO]
CAMBIA_LA_PAGINA = [re.compile(patron) for patron in CAMBIA_LA_PAGINA]


def versiones(codigo: str) -> list[str]:
    """El código tal cual y sin comentarios: `fe/**/tch` queda como `fetch` y se detecta.

    Los «...» de propagación pasan a espacio, para que `[...window]` cuente como uso de window.
    """
    sin_comentarios = re.sub(r"/\*[\s\S]*?\*/", "", codigo)
    sin_comentarios = re.sub(r"(^|[^:])//[^\n]*", r"\1", sin_comentarios)
    return [t.replace("...", " ") for t in (codigo, sin_comentarios)]


def revisar(codigo) -> tuple[str, str] | None:
    """Devuelve («bloquear» | «preguntar», motivo), o None si puede pasar."""
    if not isinstance(codigo, str) or not codigo.strip():
        return "bloquear", "browser_evaluate llegó sin el parámetro `function` (¿cambió la versión de @playwright/mcp?)"
    textos = versiones(codigo)
    for patron, motivo in PROHIBIDO:
        if any(patron.search(t) for t in textos):
            return "bloquear", f"browser_evaluate no puede usar {motivo}"
    if any(patron.search(t) for patron in CAMBIA_LA_PAGINA for t in textos):
        return "preguntar", ("el código CAMBIA la página (DOM, clases, estilos, valores o almacenamiento). "
                             "Medir sobre una página alterada puede falsear la revisión. ¿Lo autorizas?")
    if len(codigo) > LARGO_MAXIMO:
        return "preguntar", (f"el código mide {len(codigo)} caracteres (máximo sin preguntar: {LARGO_MAXIMO}). "
                             "Revísalo antes de autorizarlo.")
    return None


def main() -> int:
    try:
        sys.stdin.reconfigure(encoding="utf-8")
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
        datos = json.load(sys.stdin)
        if datos.get("tool_name") != HERRAMIENTA:
            return 0
        decision = revisar((datos.get("tool_input") or {}).get("function"))
    except Exception as error:  # falla cerrado
        decision = ("bloquear", f"el hook no pudo revisar la llamada ({type(error).__name__})")
    if decision is None:
        return 0
    accion, motivo = decision
    if accion == "preguntar":
        json.dump({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": f"[{HOOK}] {motivo}",
        }}, sys.stdout, ensure_ascii=False)
        return 0
    sys.stderr.write(f"Bloqueado por .claude/hooks/{HOOK}.py: {motivo}. Corrige el código y sigue; "
                     "no busques otra forma de hacer lo mismo.")
    return 2


if __name__ == "__main__":
    sys.exit(main())
