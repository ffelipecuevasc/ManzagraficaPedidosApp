# .claude · Permisos y hooks de Claude Code

`settings.json` define qué puede hacer Claude Code en este repositorio sin preguntar, qué debe consultar antes y qué tiene prohibido, qué servidor MCP del proyecto queda aprobado, y registra los hooks de `hooks/`. `mcp/` guarda las opciones de Playwright MCP. Este README explica cada grupo de reglas, cada hook y la configuración de Playwright. Ningún agente edita esta carpeta: la mantiene el desarrollador.

---

## 1. Cómo se resuelven las reglas

- Claude Code evalúa primero `deny`, luego `ask` y al final `allow`. La primera lista que calza decide, sin importar qué regla es más específica.
- Por eso una regla de `allow` nunca abre una excepción dentro de una de `ask` o `deny`. Ejemplo de este archivo: `Edit(/pedidos/**)` está en `allow`, pero `Edit(/pedidos/migrations/**)` está en `ask`, así que editar una migración siempre pregunta.
- Lo que no calza con ninguna regla queda en el comportamiento por defecto del modo de permisos activo (en el modo manual, Claude pregunta).
- Las rutas que empiezan con `/` se leen desde la raíz del proyecto. `**` cubre cualquier profundidad de carpetas.
- `Bash(comando *)` calza con el comando solo y con cualquier argumento detrás. `Bash(*texto*)` calza con cualquier comando que contenga ese texto.
- Las reglas `Edit(...)` valen para todas las herramientas que escriben archivos (Edit, Write, NotebookEdit).
- Las herramientas de un servidor MCP se nombran `mcp__<servidor>__<herramienta>`, por ejemplo `mcp__playwright__browser_navigate`.
- `settings.local.json`, si existe, es personal: no se versiona y no debe usarse para relajar las reglas de `deny`.
- Los cambios en `settings.json`, en `hooks/` y en `.mcp.json` se leen al abrir Claude Code: después de cambiarlos, cierra y abre la sesión, y revisa con `/hooks` y `/mcp`.

## 2. `allow` · Sin consulta

| Regla | Por qué |
| :---- | :------ |
| `runserver`, `test`, `check`, `sqlmigrate`, `showmigrations` | Son los comandos de verificación de cada iteración y no modifican la base ni el repositorio. |
| `makemigrations --check --dry-run` | Detecta cambios de modelo sin migración y no crea archivos. |
| `python -m pip list` y `show` | Solo leen el entorno instalado. |
| `git status`, `diff`, `log`, `show`, `blame` | Lectura del historial, necesaria para entender el código. |
| Edición de `pedidos/`, `docs/`, `scripts/` y `_planificacion/` | Son las carpetas de trabajo de cada iteración. Las excepciones (`pedidos/migrations/` y `_planificacion/README.md`) las cubren `ask` y `deny`. |
| Playwright: `browser_navigate`, `navigate_back`, `snapshot`, `take_screenshot`, `resize`, `click`, `hover`, `type`, `fill_form`, `select_option`, `press_key`, `wait_for`, `find`, `tabs`, `close`, `console_messages`, `network_requests`, `network_request`, `handle_dialog`, `emulate_media`, `evaluate`, `drag` | Leer, medir e interactuar con las pantallas del servidor de pruebas es la revisión de cada iteración (RDA-025). Desde el 2026-12-15 incluye `evaluate`, `network_request` y `drag`: la base es inventada y la sesión solo sirve ahí. Adónde puede ir el navegador, qué código puede correr y **cuándo hay que preguntarte** lo deciden los hooks (sección 6), que corren antes que estas reglas. |

## 3. `ask` · Requiere consulta

| Regla | Por qué |
| :---- | :------ |
| `makemigrations pedidos`, `migrate` | Crear o aplicar una migración es un cambio de esquema que debe clasificarse (Clase 1, 2 o 3) antes de existir. |
| `dbshell`, `shell`, `createsuperuser` | Abren acceso directo a los datos de la base local, que es una copia real de producción. |
| `collectstatic` | Escribe archivos estáticos generados en el disco. |
| `pip`, `pip install`, `pip uninstall` | Cada dependencia nueva pesa en el arranque en frío y en los 512 MiB del servidor. |
| `pnpm add`, `remove`, `update`, `install` | Igual que `pip`, y además cambia el archivo de bloqueo. |
| `docker` | Puede detener, borrar o recrear el contenedor con la réplica local de los datos. |
| `mysql`, `mysqldump` | Tocan la base directamente. La regla no puede distinguir entre la base local y la remota, así que siempre pregunta. |
| `git checkout`, `switch`, `branch`, `restore`, `stash` | El flujo es rama única `main`; además, `checkout` y `restore` pueden descartar cambios sin guardar. |
| `rm`, `mv` | Mover o borrar archivos requiere aprobación. |
| Edición de `pedidos/migrations/` | Una migración aplicada nunca se edita; una nueva se revisa con `sqlmigrate`. |
| Edición de `PedidosApp/`, `manage.py`, `requirements.txt`, `.gitignore`, `compose.yaml`, `package.json`, `pnpm-lock.yaml`, `tailwind.config.js` | Son archivos de configuración: un error en ellos rompe el arranque o el despliegue. `.env.example` también figura aquí, pero no cuenta: su edición está en `deny` (`Edit(**/.env.*)`), que gana. |
| Edición de `_planificacion/00_producto/logica-de-negocio.md` | Es el documento de reglas de negocio: debe seguir el ritmo de las iteraciones, pero cada edición se aprueba para que el desarrollador vea qué regla, estado o referencia cambia. |

**Además, los hooks preguntan por su cuenta**, aunque la herramienta esté en `allow`:

| Cuándo te pregunta | Por qué |
| :----------------- | :------ |
| Abrir el panel (`/`), o entrar con `next=/` | Corre la mantención diaria: puede ejecutar `mysqldump` y rotar los archivos de `backups/`. |
| Abrir «Respaldar BD» (y descargar un respaldo) o «Restaurar BD» | Generan, rotan o descargan archivos de `backups/`, o reemplazan el contenido de la base. Autorizar la entrada autoriza también los botones de esa pantalla. |
| `browser_evaluate` con código que cambia la página, o de más de 6.000 caracteres | Medir sobre una página alterada puede falsear la revisión. |

## 4. `deny` · Prohibido

| Regla | Por qué |
| :---- | :------ |
| `git commit`, `push`, `merge`, `pull`, `rebase`, `reset`, `tag`, `cherry-pick`, `revert`, `filter-branch`, `filter-repo` | Publicar, etiquetar o reescribir el historial lo hace solo el desarrollador. Las etiquetas son el botón de retroceso de cada despliegue. |
| Las mismas reglas de Git con `PowerShell(...)` | En Windows, Claude Code puede usar PowerShell en vez de Bash; sin estas reglas, el mismo comando pasaría por la otra herramienta. |
| `ssh`, `scp`, `sftp`, `rsync`, `pa` | Son las vías de acceso a PythonAnywhere. El agente nunca toca producción. |
| `flush`, `sqlflush` | Vacían la base de datos. No hay caso de uso legítimo para un agente. |
| `npm`, `npx`, `yarn`, `pnpm dlx` | El único gestor de Node es pnpm con dependencias fijadas; los otros generan archivos de bloqueo distintos, y `npx` y `pnpm dlx` ejecutan paquetes descargados en el momento, sin versión fija. |
| `node`, `pnpm exec` y cualquier comando que contenga `playwright`, en Bash y PowerShell | El navegador solo se usa a través del MCP, que pasa por los permisos y el hook. Con `node` o `pnpm exec` el agente podría lanzar Playwright por fuera y navegar a cualquier parte; con `pnpm add` de `playwright` podría cambiar la instalación. El costo: el agente tampoco puede listar `.playwright-mcp/` por consola (sí con Read). |
| Cualquier comando de Bash o PowerShell que nombre `AGENTS.md`, `DESIGN.md`, `README.md`, `.claude` o `.mcp.json` | Las reglas `Edit` no ven un `rm`, `mv`, `git rm`, `git checkout --` o `sed -i` por consola. El costo: el agente tampoco puede hacer `git log -- README.md`; leer con Read sigue funcionando. Límite: `rm *.md` borraría esos archivos sin nombrarlos; lo frena que `rm` está en `ask`. |
| Edición de `AGENTS.md`, `DESIGN.md`, `README.md` y `_planificacion/README.md` | Son los documentos inmutables: el agente propone cambios y el desarrollador los aplica. |
| Edición de `.claude/` (con reglas explícitas para `settings.json`, `settings.local.json` y `hooks/**`), `.mcp.json` y `.git/` | El agente no cambia sus propios permisos, sus hooks, la configuración de sus servidores MCP ni el repositorio interno de Git. |
| Lectura de `.env` en cualquier carpeta (`Read(**/.env)`) y de `.env.local`, `.env.development`, `.env.production` y `.env.test`; edición de `.env` y de cualquier `.env.*` (`Edit(**/.env.*)`) | `.env` contiene la clave secreta y las credenciales. `.env.example` sí se puede leer (es la plantilla sin valores), pero no editar: el agente propone su texto y el desarrollador lo aplica. Las variantes que no tienen regla propia las bloquea el hook `bloquear_lectura_env.py`. |
| Lectura de `backups/` en cualquier carpeta (`Read(**/backups/**)`) y edición de `backups/` en la raíz; lectura de `../respaldos/` (la carpeta de respaldos descargados, junto al proyecto) y de cualquier `respaldo_*.sql` | Los volcados contienen nombres, teléfonos y montos de clientes reales. La carpeta de respaldos se indica con una ruta relativa, no absoluta, para no depender del equipo. El patrón `respaldo_*.sql` usa el prefijo con que la aplicación nombra sus volcados, para no bloquear los guiones SQL de diagnóstico de `scripts/`. Si descargas un volcado con otro nombre, guárdalo fuera del repositorio. |
| Lectura de `../playwright-e2e/` | Tiene las credenciales del usuario de pruebas. Las usa el servidor MCP con `--secrets`; el agente solo escribe sus nombres (`E2E_USUARIO`, `E2E_CLAVE`). |
| WebFetch a `pythonanywhere.com`, `www.pythonanywhere.com` y `manzagrafica.pythonanywhere.com` | El panel y la API de PythonAnywhere son producción. La aplicación publicada tiene rutas que modifican datos con una simple visita, así que ni siquiera se lee desde el agente. La documentación de ayuda está en otro dominio y sigue disponible. |
| Playwright: `browser_run_code_unsafe`, `browser_file_upload`, `browser_drop` | La primera ejecuta código en el proceso de Node de Playwright (su propia descripción la llama equivalente a ejecución remota de código) y se salta el hook. Las otras dos suben archivos del equipo a una página. Ninguna hace falta para revisar pantallas. |

## 5. `.env`, `.env.example` y los límites de la protección

- **`.env.example` se puede leer desde el 2026-11-28.** Se quitaron `Read(./.env.*)` y `Read(**/.env.*)`, que lo bloqueaban. Como una regla `deny` no admite excepciones, las variantes comunes de `.env` tienen reglas propias y el hook cubre el resto.
- **Las reglas `Read` y `Edit` solo gobiernan las herramientas de Claude Code.** No ven un `cat`, un `grep -r`, un guion de Python ni un `docker compose config` que imprima las variables ya reemplazadas. Eso lo revisa el hook `bloquear_lectura_env.py` (sección 6).
- **El hook es una barrera heurística, no un sandbox.** No detecta un nombre armado por partes o codificado (por ejemplo `'.e' + 'nv'` o base64). Por eso el agente, además, excluye siempre `.env`, `.env.*`, `backups/` y la carpeta de respaldos en sus búsquedas.
- **Sin sandbox en Windows nativo.** El sandbox de Claude Code, que limitaría a nivel de sistema los archivos que leen los comandos, no existe en Windows nativo. Aquí las barreras para Bash y PowerShell son los hooks, la disciplina del agente y la revisión del desarrollador.

## 6. `hooks/` · Revisiones antes de ejecutar

Un hook es un programa que Claude Code ejecuta en un momento fijo del trabajo. Los de `PreToolUse` corren **antes** de usar una herramienta y antes de las reglas de permisos: si el hook sale con código 2, la herramienta no se ejecuta, aunque calce con una regla de `allow`, y Claude recibe el mensaje de error del hook para cambiar de camino. Si varios hooks calzan con la misma herramienta, corren todos y basta que uno bloquee.

| Hook | Cuándo corre | Qué hace | Por qué |
| :--- | :----------- | :------- | :------ |
| `bloquear_comandos_fragiles.py` | Antes de cada comando de `Bash` | Bloquea los heredocs (`<<EOF`), `python -c` con código de varias líneas y los comandos de más de 4.000 bytes, y le indica a Claude que escriba un archivo `.py` y lo ejecute aparte, o que use `Edit` | En Windows, Claude Code pasa cada comando a Git Bash dentro de un `bash -c` que corta la línea cerca de los 8 KB y desarma comillas y barras invertidas. El síntoma es `unexpected EOF while looking for matching`, y cada intento fallido gasta tokens. Lo explica `AGENTS.md`, sección 5, «Scripts y comandos largos». |
| `bloquear_lectura_env.py` | Antes de Read, Edit, Write, MultiEdit, NotebookEdit, Grep, Bash, PowerShell y cualquier herramienta MCP | Bloquea que se lea el contenido de `.env` o de una variante (salvo `.env.example`): rutas directas y enlaces simbólicos; comodines que lo alcanzan (`cat .e*`, `Get-Content *`); comandos que imprimen la configuración o el entorno (`diffsettings`, `docker compose config`, `docker inspect`, `printenv`, `env`, `env:` de PowerShell); código en línea y guiones que leen `os.environ`, `getenv` o `dotenv`; búsquedas recursivas que no excluyen `.env` (`grep -r` sin `--exclude='.env*'`, `rg --hidden`, `findstr /s`, `Select-String` sobre carpetas, `find -exec`); un Grep sobre la raíz sin `glob` ni `type`; y una herramienta MCP que reciba una ruta a `.env` | `.env` guarda la clave secreta y la contraseña de MySQL, y las reglas `Read` no ven la consola (sección 5). |
| `limitar_playwright_a_local.py` | Antes de cada herramienta `mcp__playwright__*` y de cada comando de Bash o PowerShell | Solo deja pasar direcciones `http://127.0.0.1:8001`, `http://localhost:8001` o `http://[::1]:8001` (y `about:blank`); bloquea cualquier texto con `pythonanywhere`; bloquea un `runserver` en el puerto 8001 que no lleve `DB_NAME=manzagrafica_e2e` y `DATABASE_URL=` vacía, y el mismo comando desde PowerShell. Además: solo acepta las herramientas de su lista revisada (una nueva se bloquea), exige que `filename` apunte dentro de `.playwright-mcp/`, bloquea el acceso sin `next` y **pregunta** antes de las pantallas sensibles (sección 3) | Las listas de orígenes de Playwright no son una barrera de seguridad ni aplican a las redirecciones (lo dice su propia ayuda). Este hook es lo que garantiza que el navegador del agente nunca abre producción ni la réplica con datos reales (RDA-025). `DATABASE_URL=` vacía hace falta porque `settings.py` la prefiere a `DB_NAME` si `.env` la define, y `load_dotenv` no pisa una variable que ya existe; PowerShell no puede dejarla vacía (la borra). Playwright resuelve `filename` contra la raíz del repositorio: sin el límite, una captura podría sobrescribir un archivo del proyecto. |
| `revisar_evaluate_playwright.py` | Antes de `browser_evaluate` | **Deja pasar** lo que lee (estilos, medidas, tiempos, textos). **Pregunta** si el código cambia la página o es muy largo. **Bloquea** red (`fetch`, `$.ajax`), navegación, clics simulados, código ofuscado, iframes, APIs del sistema y tocar el guardia de la página | Permite medir sin interrumpirte y deja para ti solo lo que puede falsear el resultado. Es una revisión léxica, no un sandbox: frena errores e instrucciones inyectadas comunes. |

Notas:

- Los cuatro hooks están escritos en Python y usan solo la biblioteca estándar: no dependen de Git Bash para leer la entrada ni de `jq`, que Git Bash no trae.
- `bloquear_comandos_fragiles.py` **falla abierto**: si recibe una entrada que no puede leer, deja pasar el comando, porque es un hook de comodidad. `bloquear_lectura_env.py`, `limitar_playwright_a_local.py` y `revisar_evaluate_playwright.py` **fallan cerrado**: ante un error propio, bloquean, porque son de seguridad.
- Si `python` no está en el PATH, Claude Code trata el fallo del hook como un error que no bloquea. Por eso los hooks de las herramientas de Playwright terminan en `|| exit 2` en `settings.json`: sin Python, el navegador queda bloqueado. Los demás (Bash, Read, Edit) dependen de que `python` funcione en la consola donde abres Claude Code.
- **Prueba automática** de los hooks de Playwright, desde la raíz del proyecto, después de cambiar uno o de actualizar `@playwright/mcp`. Debe decir que todos los casos son correctos:

  ```bash
  python .claude/hooks/pruebas/probar_hooks.py
  ```

- Para probarlos a mano desde la raíz del proyecto, en Git Bash (cada uno debe mostrar el mensaje y `2`):

  ```bash
  echo '{"tool_input":{"command":"cat <<EOF"}}' | python .claude/hooks/bloquear_comandos_fragiles.py; echo $?
  echo '{"tool_name":"Bash","tool_input":{"command":"cat .env"}}' | python .claude/hooks/bloquear_lectura_env.py; echo $?
  echo '{"tool_name":"mcp__playwright__browser_navigate","tool_input":{"url":"https://manzagrafica.pythonanywhere.com/"}}' | python .claude/hooks/limitar_playwright_a_local.py; echo $?
  ```

  Y estos deben mostrar `0`:

  ```bash
  echo '{"tool_name":"Read","tool_input":{"file_path":".env.example"}}' | python .claude/hooks/bloquear_lectura_env.py; echo $?
  echo '{"tool_name":"mcp__playwright__browser_navigate","tool_input":{"url":"http://127.0.0.1:8001/"}}' | python .claude/hooks/limitar_playwright_a_local.py; echo $?
  ```

## 7. Playwright MCP · navegador del agente, solo en desarrollo (RDA-025)

| Archivo | Qué tiene |
| :------ | :-------- |
| `../.mcp.json` (raíz del proyecto) | El servidor `playwright`: `node node_modules/@playwright/mcp/cli.js` (versión exacta en `package.json`, nunca `npx`), con `--config .claude/mcp/playwright.config.json`, `--output-dir .playwright-mcp` (excluida en `.gitignore`), `--secrets ../playwright-e2e/credenciales.txt` y `--no-webmcp` (no acepta herramientas que registre la página). |
| `mcp/playwright.config.json` | Microsoft Edge instalado (`channel: msedge`, sin descargar navegadores), sin ventana, perfil en memoria (`isolated`), ventana de 360 × 800, `es-CL` y hora de Santiago, service workers bloqueados, sin guardar la sesión. `initScript`: carga `inicio-pagina.js` en cada página. `allowedOrigins`: el puerto 8001 y los cinco CDN que aún cargan las plantillas (la Épica 08 los retira uno por uno). `blockedOrigins`: la réplica (puerto 8000), los dominios de PythonAnywhere, WhatsApp y LinkedIn. |
| `mcp/inicio-pagina.js` | El **guardia de página**, que solo existe en el navegador del agente. Los enlaces a WhatsApp, correo y otros sitios no se abren: la dirección queda en la consola como `[MG-GUARDIA]`, que es lo que hay que comprobar. Un clic hacia el panel, «Respaldar BD» o «Restaurar BD» tampoco entra: obliga a usar `browser_navigate`, donde el hook te pregunta. Su lista de pantallas repite `RUTAS_SENSIBLES` de `limitar_playwright_a_local.py`: se cambian juntas. |
| `settings.json` | `enabledMcpjsonServers: ["playwright"]`: solo ese servidor de `.mcp.json` queda aprobado; uno nuevo que alguien agregue al archivo no arranca sin tu aprobación. Más los permisos de las secciones 2 a 4. |

- `file://` está bloqueado por Playwright de fábrica (no se usa `--allow-unrestricted-file-access`), y además `bloquear_lectura_env.py` frena cualquier ruta a `.env`.
- Para ver el navegador mientras trabaja el agente, cambia `"headless": true` por `false` y reinicia Claude Code.
- Instalación, base inventada `manzagrafica_e2e`, usuario de pruebas, primera conexión y mantenimiento: `docs/operacion/pruebas.md`, sección 11.
- Estos permisos y hooks son de Claude Code. Otro agente (Antigravity, Codex) no los lee: si usa un MCP de navegador, rigen solo las reglas escritas de `AGENTS.md`.
