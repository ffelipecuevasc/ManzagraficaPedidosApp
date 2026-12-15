"""Prueba los hooks de Playwright igual que los llama Claude Code: JSON por la entrada estándar.

Lo ejecuta el desarrollador desde la raíz del repositorio, después de cambiar un hook o de actualizar
@playwright/mcp:  python .claude/hooks/pruebas/probar_hooks.py
Solo biblioteca estándar. No abre el navegador, no toca la base y no escribe archivos.
"""

import json
import subprocess
import sys
from pathlib import Path

HOOKS = Path(__file__).resolve().parent.parent
LOCAL = "limitar_playwright_a_local.py"
EVALUA = "revisar_evaluate_playwright.py"
ENV = "bloquear_lectura_env.py"
B = "http://127.0.0.1:8001"
LANZAR = "python manage.py runserver 127.0.0.1:8001"


def pw(herramienta, **entrada):
    return {"tool_name": f"mcp__playwright__{herramienta}", "tool_input": entrada}


def ir(url):
    return pw("browser_navigate", url=url)


def js(codigo):
    return pw("browser_evaluate", function=codigo)


def consola(comando, herramienta="Bash"):
    return {"tool_name": herramienta, "tool_input": {"command": comando}}


CASOS = [
    # --- Direcciones
    (LOCAL, "pasa", ir(f"{B}/pedidos/lista/")),
    (LOCAL, "pasa", ir("http://localhost:8001/pagos/lista/?pagina=2")),
    (LOCAL, "pasa", ir("about:blank")),
    (LOCAL, "pasa", ir(f"{B}/base_datos/estadisticas_bd/")),
    (LOCAL, "pasa", ir(f"{B}/accounts/login/?next=/pedidos/lista/")),
    (LOCAL, "bloquea", ir("http://127.0.0.1:8000/pedidos/lista/")),
    (LOCAL, "bloquea", ir("https://127.0.0.1:8001/")),
    (LOCAL, "bloquea", ir("http://127.0.0.1:8001@ejemplo.cl/")),
    (LOCAL, "bloquea", ir("https://manzagrafica.pythonanywhere.com/")),
    (LOCAL, "bloquea", ir("https://wa.me/56900000001")),
    (LOCAL, "bloquea", ir("file:///C:/proyecto/backups/")),
    (LOCAL, "bloquea", pw("browser_navigate")),
    (LOCAL, "bloquea", pw("browser_tabs", action="new", url="https://ejemplo.cl/")),
    (LOCAL, "pasa", pw("browser_tabs", action="new", url=f"{B}/clientes/lista/")),
    (LOCAL, "pasa", pw("browser_tabs", action="list")),
    # --- Pantallas sensibles
    (LOCAL, "pregunta", ir(B)),
    (LOCAL, "pregunta", ir(f"{B}/")),
    (LOCAL, "pregunta", ir(f"{B}/?x=1")),
    (LOCAL, "pregunta", pw("browser_tabs", action="new", url=f"{B}/")),
    (LOCAL, "pregunta", ir(f"{B}/base_datos/respaldar_bd/")),
    (LOCAL, "pregunta", ir(f"{B}/base_datos//respaldar_bd/")),
    (LOCAL, "pregunta", ir(f"{B}/%62ase_datos/respaldar_bd/")),
    (LOCAL, "pregunta", ir(f"{B}/base_datos/respaldar_bd/descargar/x.sql/")),
    (LOCAL, "pregunta", ir(f"{B}/base_datos/restaurar_bd/")),
    (LOCAL, "pregunta", ir(f"{B}/accounts/login/?next=/")),
    (LOCAL, "pregunta", ir(f"{B}/accounts/login/?next=/base_datos/restaurar_bd/")),
    (LOCAL, "bloquea", ir(f"{B}/accounts/login/")),
    # --- Herramientas y archivos
    (LOCAL, "pasa", pw("browser_click", element="Botón Guardar", target="e12")),
    (LOCAL, "pasa", pw("browser_type", target="e3", text="Entrega: retira en tienda, 2 x 1 m")),
    (LOCAL, "pasa", pw("browser_fill_form", fields=[{"name": "Correo", "value": "prueba@ejemplo.cl"}])),
    (LOCAL, "pasa", pw("browser_network_request", index=3)),
    (LOCAL, "pasa", pw("browser_drag", startTarget="e1", endTarget="e2")),
    (LOCAL, "pasa", pw("browser_take_screenshot", filename=".playwright-mcp/listado-360.png")),
    (LOCAL, "bloquea", pw("browser_take_screenshot", filename="listado.png")),
    (LOCAL, "bloquea", pw("browser_take_screenshot", filename="pedidos/static/pedidos/img/logo.png")),
    (LOCAL, "bloquea", pw("browser_snapshot", filename=".playwright-mcp/../AGENTS.md")),
    (LOCAL, "bloquea", pw("browser_snapshot", filename="C:\\Windows\\x.md")),
    (LOCAL, "bloquea", pw("browser_run_code_unsafe", code="async (page) => 1")),
    (LOCAL, "bloquea", pw("browser_file_upload", paths=["backups/respaldo.sql"])),
    (LOCAL, "bloquea", pw("browser_herramienta_nueva")),
    # --- Código: lecturas que pasan
    (EVALUA, "pasa", js("() => document.documentElement.scrollWidth > innerWidth")),
    (EVALUA, "pasa", js("() => [...document.querySelectorAll('a')].map(a => getComputedStyle(a).color)")),
    (EVALUA, "pasa", js("(el) => el.getBoundingClientRect().toJSON()")),
    (EVALUA, "pasa", js("() => matchMedia('(prefers-color-scheme: dark)').matches")),
    (EVALUA, "pasa", js("() => localStorage.getItem('color-theme')")),
    (EVALUA, "pasa", js("() => $('.btn-accordion').length + $('#id_resumen').val().length")),
    (EVALUA, "pasa", js("() => performance.getEntriesByType('resource').map(r => r.transferSize)")),
    (EVALUA, "pasa", js("() => { const c = document.createElement('canvas'); return c.getContext('2d') !== null; }")),
    (EVALUA, "pasa", js("() => { scrollTo(0, 500); return scrollY; }")),
    (EVALUA, "pasa", js("() => document.querySelectorAll('[style]').length === 0")),
    (LOCAL, "pasa", js("() => ({data:document.title, url:document.URL})")),
    (LOCAL, "pasa", js("() => document.createElementNS('http://www.w3.org/2000/svg', 'svg').tagName")),
    (LOCAL, "bloquea", js("() => 'https://ejemplo.cl/?d=1'")),
    # --- Código: cambia la página, pregunta
    (EVALUA, "pregunta", js("() => document.documentElement.classList.add('dark')")),
    (EVALUA, "pregunta", js("() => { document.querySelector('aside').style.display = 'none'; }")),
    (EVALUA, "pregunta", js("() => $('aside').addClass('hidden')")),
    (EVALUA, "pregunta", js("() => $('aside').css('display', 'none')")),
    (EVALUA, "pregunta", js("() => $('#id_resumen').val('x')")),
    (EVALUA, "pregunta", js("() => localStorage.setItem('color-theme', 'dark')")),
    (EVALUA, "pregunta", js("() => 1 /*" + "x" * 6000 + "*/")),
    # --- Código: prohibido
    (EVALUA, "bloquea", js("() => fetch('/pedidos/lista/')")),
    (EVALUA, "bloquea", js("() => fe/**/tch('/pedidos/lista/')")),
    (EVALUA, "bloquea", js("() => $.post('/pedido/eliminar/1/')")),
    (EVALUA, "bloquea", js("() => $('#x').load('/')")),
    (EVALUA, "bloquea", js("() => document.querySelector('form').submit()")),
    (EVALUA, "bloquea", js("() => document.querySelector('button').click()")),
    (EVALUA, "bloquea", js("() => document.querySelector('button')['click']()")),
    (EVALUA, "bloquea", js("() => $('button').trigger('click')")),
    (EVALUA, "bloquea", js("() => { location.href = '/'; }")),
    (EVALUA, "bloquea", js("() => window['fe' + 'tch']('/')")),
    (EVALUA, "bloquea", js("() => eval('1')")),
    (EVALUA, "bloquea", js("() => { window.__mgGuardia = false; }")),
    (EVALUA, "bloquea", js("")),
    (EVALUA, "bloquea", pw("browser_evaluate")),
    (EVALUA, "pasa", pw("browser_snapshot")),
    # --- Servidor de pruebas (sin cambios)
    (LOCAL, "pasa", consola(f"DATABASE_URL= DB_NAME=manzagrafica_e2e {LANZAR}")),
    (LOCAL, "bloquea", consola(LANZAR)),
    (LOCAL, "bloquea", consola(f"DB_NAME=manzagrafica_e2e {LANZAR}")),
    (LOCAL, "bloquea", consola(f"DATABASE_URL= DB_NAME=manzagrafica_replica {LANZAR}")),
    (LOCAL, "bloquea", consola(f"DATABASE_URL= DB_NAME=manzagrafica_e2e {LANZAR}", "PowerShell")),
    (LOCAL, "pasa", consola("ps aux | grep 'runserver 127.0.0.1:8001'")),
    (LOCAL, "pasa", consola("python manage.py runserver 127.0.0.1:8000")),
    # --- Secretos
    (ENV, "bloquea", ir("file:///C:/proyecto/.env")),
    (ENV, "pasa", ir(f"{B}/pedidos/lista/")),
    # --- Entrada ilegible: fallan cerrado
    (LOCAL, "bloquea", "esto no es JSON"),
    (EVALUA, "bloquea", "esto no es JSON"),
]


def resultado(hook, datos):
    entrada = datos if isinstance(datos, str) else json.dumps(datos, ensure_ascii=False)
    p = subprocess.run([sys.executable, str(HOOKS / hook)], input=entrada.encode("utf-8"), capture_output=True)
    if p.returncode == 2:
        return "bloquea"
    if p.returncode != 0:
        return f"error {p.returncode}"
    if not p.stdout.strip():
        return "pasa"
    salida = json.loads(p.stdout.decode("utf-8"))
    return {"ask": "pregunta"}.get(salida["hookSpecificOutput"]["permissionDecision"], "otra decisión")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    fallos = 0
    for hook, esperado, datos in CASOS:
        obtenido = resultado(hook, datos)
        if obtenido != esperado:
            fallos += 1
            print(f"FALLA  {hook}: esperado «{esperado}», obtenido «{obtenido}»\n       {str(datos)[:200]}")
    print(f"{len(CASOS) - fallos} de {len(CASOS)} casos correctos.")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
