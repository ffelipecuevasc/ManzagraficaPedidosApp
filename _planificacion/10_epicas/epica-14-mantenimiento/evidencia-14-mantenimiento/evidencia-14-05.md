# Evidencia 14-05 · Fecha de entrega e ícono de calendario

- **Fecha del pedido:** 2026-11-28
- **Pedido por:** Claude Code (Sonnet 5.5), para que el desarrollador la complete y el agente la dé por registrada.
- **Iteración:** [14-05](../iteracion-14-05-fecha-de-entrega-e-icono-de-calendario.md). Etiqueta **`v14.4-fecha-entrega`** (`5e174a7`); partida y **destino de retroceso `v14.3-rut-y-folio`** (`d8be534`).
- **Criterios que dependen de esta evidencia:** 3 (en producción), 5 (en producción), 8 y 9 de la iteración.
- **Estado (2026-11-28, cierre):** **cerrada.** La iteración quedó **Terminada · verificada en producción** el 2026-11-28 ([bitacora-14-05-cierre](../../../99_bitacora/epica-14-mantenimiento/bitacora-14-05-cierre.md)). `v14.4-fecha-entrega` (`5e174a7`); un solo «Starting uWSGI» a las 22:00:26 (hora de Chile); sin retroceso. Registradas todas las partes; A2 (réplica) quedó informado [dicho]. Lo que sigue «No informado» se conserva así y queda en el registro: ventana privada, `Ctrl+F5` en producción, hora del último uso, valor de la fecha sugerida y lo «Aparte (D2)».
- ~~**Estado (2026-11-28, tras el despliegue):** **Desplegada, día 0 correcto; pendiente de cierre.** Siguen «No informado» la revisión de la réplica (A2) y lo «Aparte (D2)». El cierre de la iteración va aparte: la iteración sigue **En revisión**, y AUD-05-025 y AUD-05-026 siguen abiertos.~~
- ~~**Estado (2026-11-28):** **Pendiente.** La parte del agente (A1) está hecha en local; todo lo demás espera al desarrollador.~~

> Este archivo existe porque el agente no puede tocar producción ni la réplica, crear etiquetas ni abrir respaldos. Responde solo lo que se pide. **Sin datos de clientes:** nada de nombres, teléfonos ni RUT reales (usa solo los sintéticos `12.345.678-5` y `11.111.111-1`); solo conteos, horas, códigos y tipos de error. Nunca pegues el texto completo de una línea del registro.
>
> **Orden:** parte A (tu PC: pruebas, réplica y respaldo) → parte B (etiqueta y servidor) → parte C (día 0, el mismo día) → parte D (retroceso, **solo si** se cumple su regla) → parte E (datos para la fila de `despliegue.md`, sección 5).
>
> **Terminales** (`../../../../docs/operacion/despliegue.md`, sección 0): **[PC · PowerShell 7]** en la raíz del repositorio con `.venv` activo; **[PA · Bash]** consola Bash de PythonAnywhere con el entorno virtual activo (`source "$VENV/bin/activate"`, prompt `(venv)`); **[PA · Panel]**; **[Navegador]**. Pasos completos en `despliegue.md`, sección 3.18.
>
> **Horas:** `server.log` está en **hora de Chile**; `error.log` y la consola de PythonAnywhere, en **UTC** (en noviembre, Chile = UTC−3).
>
> **Rótulos:** **[consola]** salida informada por el desarrollador; **[dicho]** dicho por el desarrollador, sin salida; **[inferido]** conclusión del agente, no comprobada. Lo no informado queda como «No informado».

## Qué intentó el agente

| Dato | Qué intentó en local | Por qué se necesita producción |
| :--- | :------------------- | :----------------------------- |
| La fecha se conserva al editar y se ve el ícono | 14 pruebas en la base de prueba (`test_…`) y revisión con Playwright MCP contra `manzagrafica_e2e` (1280 px, claro y oscuro) | Los datos reales y el comportamiento de la aplicación publicada (cabeceras, caché del CSS, `collectstatic`) no se pueden reproducir en local |
| Respaldo previo verificado | No aplica en local | El agente no abre ni genera respaldos de producción |
| Un solo Reload y registros sin errores | No aplica en local | Registros de PythonAnywhere |
| Pedidos reales con fecha | No aplica | Prohibido leer la réplica y producción |

## Decisiones que fijan estos pasos

| Tema | Decisión | Dónde se aplica |
| :--- | :------- | :-------------- |
| Respaldo | De rutina, previo y verificado con 20 tablas; **sin respaldo posterior** (D5) | A3 |
| Etiqueta | `v14.4-fecha-entrega` (D6) | B1 |
| Retroceso | A `v14.3-rut-y-folio` si la fecha queda vacía al guardar, si `/pedido/editar/<id>/` responde `5xx` o si un formulario queda roto en modo oscuro (D7) | D |
| Fechas ya perdidas | Sin paso único; el desarrollador revisa aparte el pedido con edición registrada y avisa al dueño si hace falta (D2) | «Aparte» |
| Día 0 | Con un cliente de prueba (RUT sintético) y **sin cotización de prueba** (consumiría un folio) | C |

## Punto de partida

| Dato | Valor | Origen |
| :--- | :---- | :----- |
| Versión en producción | `v14.3-rut-y-folio`, `d8be534` | [doc] 14-04; [consola] B2.3 |
| Última migración aplicada | `0012_folio_unico` | [doc] 14-04 |
| Tablas del respaldo vigente | 20 | [doc] `verificar_respaldo.py` |
| Pedidos sin fecha de entrega | 22 (4 `EN_PROCESO`, 18 `TERMINADO`) | [consola] 2026-11-28 |
| Sin fecha y con edición registrada | 1 | [consola] 2026-11-28 |
| Activos sin fecha | 4 | [consola] 2026-11-28 |
| Ediciones de pedido en el registro de eventos | 13; la primera, 2026-10-31 18:09 UTC | [consola] 2026-11-28 |

Son una **cota**, no una prueba de pérdida (el campo es opcional).

## Parte A · Tu PC: pruebas, réplica y respaldo

### A1. Pruebas (las hizo el agente en local, en la base `test_…`)

| # | Comprobación | Esperado | Resultado | Estado |
| :- | :----------- | :------- | :-------- | :----- |
| 1 | Línea base antes de tocar nada | 500, `OK (expected failures=3)` | `Ran 500 tests in 1076.442s`, `OK (expected failures=3)` | Hecho (agente) |
| 2 | `test_fechas` antes del arreglo | Fallan exactamente la 1, 2, 3, 8, 10 y 12 (la 10 con dos subcasos); pasan las otras 8 | `Ran 15 tests`, `FAILED (failures=7)`: las 6 rojas (7 fallos por los dos subcasos de la 10); las otras 8 y la medición, `ok` | Hecho (agente) |
| 3 | `test_fechas` después del arreglo | Las 14 en verde | `Ran 15 tests`, `OK` | Hecho (agente) |
| 4 | Suite completa | 514, `OK (expected failures=3)` | Agente: `Ran 514 tests in 750.781s`, `OK (expected failures=3)`. **Desarrollador (2026-11-28):** 514, `OK (expected failures=3)` | Hecho (agente); comprobado (consola del desarrollador, 2026-11-28) |
| 5 | `check` y `makemigrations --check --dry-run` | Sin problemas; `No changes detected` | Agente: sin problemas; `No changes detected`. **Desarrollador:** `makemigrations --check` sin cambios | Hecho (agente); `makemigrations`, comprobado (consola del desarrollador) |
| 6 | Consultas de `GET /pedido/editar/<id>/` (pedido con 3 ítems) | Iguales antes y después | 9 antes y 9 después | Hecho (agente) |

### A2. Réplica (puerto 8000, datos reales): solo la hace el desarrollador

**[Navegador]** contra la réplica, **sin guardar nada**:

| # | Caso | Esperado | Resultado | Estado |
| :- | :--- | :------- | :-------- | :----- |
| 1 | Abrir `/pedido/editar/<id>/` de un pedido real **con** fecha | La fecha aparece **llena** (`dd-mm-aaaa` en pantalla); sin aviso `does not conform` en la consola (`F12`) | Fecha llena en un pedido real con fecha. El aviso de consola no se informó en la réplica | Comprobado (dicho); la consola, no informada |
| 2 | Abrir la edición de uno de los pedidos **sin** fecha | El campo aparece vacío; no se guarda | Vacía en uno sin fecha | Comprobado (dicho) |
| 3 | Modo oscuro (botón «Modo Oscuro») en esos formularios | El ícono del calendario se distingue | Ícono visible en oscuro, **también a 360 px** (lo vio el desarrollador). Playwright **no** pudo evaluar el ícono a 360 px, porque el menú lateral deja el campo en unos 35 px; el menú lateral es el hallazgo ya registrado. Ambas cosas constan; no se afirma por qué el desarrollador lo vio bien a 360 px. Hizo falta `Ctrl+F5` | Comprobado (dicho) |

### A3. Respaldo de producción ANTES (con `v14.3-rut-y-folio` activo)

Genera desde la app («Respaldar BD», **un solo clic**) y descarga a tu carpeta de respaldos, fuera del repositorio. **[PC · PowerShell 7]**:

```powershell
python scripts\verificar_respaldo.py "<ruta del respaldo descargado>"
python scripts\diagnostico\revisar_volcado_d2.py "<ruta del respaldo descargado>"
$LASTEXITCODE
Get-FileHash "<ruta del respaldo descargado>" -Algorithm SHA256
```

| Dato | Esperado | Resultado | Estado |
| :--- | :------- | :-------- | :----- |
| Nombre del archivo | | `respaldo_28-11-2026_21-51-05.sql` | Comprobado (consola) |
| Tamaño (bytes) | | 1.604.648 | Comprobado (consola) |
| SHA-256 | | `488c1376…a391` | Comprobado (consola) |
| `verificar_respaldo.py` | `VÁLIDO`, **20 de 20** (script vigente) | `VÁLIDO`, 20 de 20 | Comprobado (consola) |
| `revisar_volcado_d2.py` | `RESULTADO: CUMPLE D2` | `CUMPLE D2` | Comprobado (consola) |
| Código de salida | `0` | `0` | Comprobado (consola) |
| Hora (rotación en `error.log`, UTC) | Anterior al checkout | 00:51:09 UTC (21:51:09, hora de Chile), anterior al checkout de ~00:58 UTC | Comprobado (consola) |

## Parte B · Etiqueta y servidor

### B1. Etiqueta (PC)

**[PC · PowerShell 7]** (`despliegue.md`, sección 1; el día del despliegue):

```powershell
git status --short
git fetch origin --tags
git rev-parse --short HEAD
git rev-parse --short origin/main
git diff --stat v14.3-rut-y-folio HEAD
$hoy = Get-Date -Format "yyyy-MM-dd"
git tag -a v14.4-fecha-entrega -m "Iteración 14-05 · desplegada el $hoy"
git tag -n v14.4-fecha-entrega
git push origin v14.4-fecha-entrega
```

| # | Comprobación | Esperado | Resultado | Estado |
| :- | :----------- | :------- | :-------- | :----- |
| 1 | `git status --short` | Sin salida | Árbol limpio | Comprobado (consola) |
| 2 | `HEAD` y `origin/main` | El mismo hash | `5e174a7` en ambos | Comprobado (consola) |
| 3 | `git diff --stat` | `../../../../pedidos/forms.py`, `pedidos/static/pedidos/css/index.css`, `pedidos/tests/ayudas.py`, `pedidos/tests/test_fechas.py` y documentos; **no** `requirements.txt`, `pedidos/migrations/`, `pedidos/models.py`, `PedidosApp/settings.py`, plantillas ni `index.js` | **33 archivos (+2750 −117)**, sin `../../../../requirements.txt`, migraciones, `models.py`, `settings.py`, plantillas ni `index.js`, **pero con el equipamiento de Playwright MCP (RDA-025): `.mcp.json`, `.claude/`, `package.json`, `pnpm-lock.yaml` y `.gitignore`**, que esta fila no preveía (desviación 1) | Comprobado (consola), con desviación 1 |
| 4 | `git tag -n` | `Iteración 14-05 · desplegada el <fecha de hoy>` | Etiqueta anotada «desplegada el 2026-11-28» | Comprobado (consola) |
| 5 | `push` | `[new tag]`; si dice `already exists` o `rejected`, **no fuerces**: usa el correlativo siguiente | `[new tag]` | Comprobado (consola) |

### B2. Servidor antes

**[PA · Bash]**

```bash
cd "$PROYECTO"
source "$VENV/bin/activate"
which python
git status --short
git rev-parse --short HEAD
git describe --tags
```

| # | Comprobación | Esperado | Resultado | Estado |
| :- | :----------- | :------- | :-------- | :----- |
| 1 | Prompt `(venv)` y `which python` | El entorno virtual | `(venv)`; `which python` apunta al entorno virtual | Comprobado (consola) |
| 2 | `git status --short` | Sin salida | Árbol limpio | Comprobado (consola) |
| 3 | `git describe --tags` | `v14.3-rut-y-folio` (`d8be534`) | `v14.3-rut-y-folio`. Sin `rev-parse`; `d8be534` consta en el mensaje del checkout (desviación 2) | Comprobado (consola), salvo el `rev-parse` |

### B3. Checkout y estáticos

**[PA · Bash]** (**no** `git pull`):

```bash
git fetch origin --tags
git checkout v14.4-fecha-entrega
git describe --tags
git rev-parse --short HEAD
git status --short
python manage.py collectstatic --noinput
```

| # | Comprobación | Esperado | Resultado | Estado |
| :- | :----------- | :------- | :-------- | :----- |
| 1 | `describe` | `v14.4-fecha-entrega` | `git describe --tags` en PythonAnywhere = **`v14.4-fecha-entrega`** (texto literal, informado el 2026-11-28 tras el cierre). ~~`describe` y `HEAD` informados como `5e174a7`; el texto literal de `describe` no se informó por separado~~ | Comprobado (consola) |
| 2 | `rev-parse` | El hash de la etiqueta | `5e174a7`; el `fetch` trajo `d8be534..5e174a7` y la etiqueta | Comprobado (consola) |
| 3 | `git status --short` | Sin salida | Árbol limpio | Comprobado (consola) |
| 4 | `collectstatic` | `1 static file copied` (`index.css`), sin errores | `1 static file copied, 132 unmodified`; que el archivo copiado sea `index.css` es [inferido] (la salida no lo nombra) | Comprobado (consola) |

### B4. Revisión antes del Reload

**[PA · Bash]**

```bash
python manage.py migrate --plan
python manage.py check --deploy
```

| # | Comprobación | Esperado | Resultado | Estado |
| :- | :----------- | :------- | :-------- | :----- |
| 1 | `migrate --plan` | `No planned migration operations.` | Sin operaciones planificadas; además la advertencia `mysql.W002` (modo estricto, AUD-02-020: esperada, no se silencia) | Comprobado (consola) |
| 2 | `check --deploy` | Solo W005 y W021 | Solo W005 y W021 | Comprobado (consola) |

### B5. Un solo Reload

Calcula y valida `DESDE_CL` justo antes de pulsar Reload, en la misma consola:

```bash
DESDE_CL="$(TZ=America/Santiago date -d '1 minute ago' '+%Y-%m-%d %H:%M:%S')"
echo "DESDE_CL=$DESDE_CL"
echo "$DESDE_CL" | grep -qE '^[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}$' && echo "DESDE_CL válido"
```

**[PA · Panel]** Reload **una vez**. Después, **[PA · Bash]**:

```bash
S=/var/log/manzagrafica.pythonanywhere.com.server.log
for f in "$S" "$S".*; do [ -f "$f" ] && zcat -f "$f"; done \
  | awk -v d="$DESDE_CL" '/^20[0-9][0-9]-[0-9][0-9]-[0-9][0-9] [0-9:]+ \*\*\* Starting uWSGI/ && substr($0,1,19) >= d { print substr($0,1,19), "Starting uWSGI" }' \
  | sort
```

| # | Dato | Esperado | Resultado | Estado |
| :- | :--- | :------- | :-------- | :----- |
| 1 | `DESDE_CL` y «válido» | Hora de Chile de un minuto antes y `DESDE_CL válido` | `DESDE_CL=2026-11-28 21:58:51` y `DESDE_CL válido` | Comprobado (consola) |
| 2 | «Starting uWSGI» | **Una** línea; anota su hora (es la hora oficial del Reload) | Una sola, a las **22:00:26** (hora de Chile; 01:00:26 UTC) | Comprobado (consola) |

Después del Reload, **`Ctrl+F5`** en cada equipo (carga el `index.css` nuevo): **No informado** si se hizo (ver C).

## Parte C · Día 0 (el mismo día, RDA-021)

Sin esperas de 3, 5 ni 7 días. **[Navegador]** en ventana privada. **No guardes cambios en clientes reales ni en pedidos reales.** **No crees ninguna cotización de prueba** (consumiría un folio que no se reutiliza). Para escribir un RUT usa solo los sintéticos.

Los casos 1 a 9 los informó el desarrollador como **correctos [dicho]**. El nombre del cliente de prueba (ficticio) no se anota. **No informado:** si se usó ventana privada, si se hizo `Ctrl+F5`, la hora del último uso de las pantallas y el valor de la fecha sugerida en la pantalla de conversión.

| # | Caso | Esperado | Resultado | Estado |
| :- | :--- | :------- | :-------- | :----- |
| 1 | Acceso y panel | Sin 500 | Correcto | Comprobado (dicho) |
| 2 | Crear un **cliente de prueba** (RUT `11.111.111-1`) y, con él, un **pedido de prueba con fecha** | Se crea | Correcto | Comprobado (dicho) |
| 3 | Abrir la edición del pedido de prueba | La fecha aparece **llena**; sin aviso `does not conform` en la consola (`F12`) | Fecha llena y sin aviso `does not conform` | Comprobado (dicho) |
| 4 | Guardar **sin tocar la fecha** y abrir el detalle | El detalle muestra la misma fecha | Guardar sin tocar conservó la fecha | Comprobado (dicho) |
| 5 | Abrir (**sin guardar**) la edición de un pedido real con fecha | Aparece llena (solo lectura; no se anota nada del pedido) | Correcto | Comprobado (dicho) |
| 6 | Modo oscuro (botón «Modo Oscuro»): nuevo pedido, edición y reabrir | El ícono del calendario se distingue | Ícono visible | Comprobado (dicho) |
| 7 | Abrir (**sin enviar**) la pantalla de conversión de una cotización existente | Fecha sugerida y el ícono visible en modo oscuro | Correcto; el valor de la fecha sugerida no se informó | Comprobado (dicho); el valor, no informado |
| 8 | Reabrir el pedido de prueba (crea otro) y **borrar los dos pedidos** con el aviso de confirmación, y **después** el cliente de prueba (`PROTECT` impide el orden inverso) | Los tres borrados | Pedidos y cliente de prueba borrados en ese orden | Comprobado (dicho) |
| 9 | Consola del navegador (`F12`) en esas pantallas | Sin el aviso `does not conform to the required format` | Sin el aviso | Comprobado (dicho) |

**Registros desde el último «Starting uWSGI»**, contados **después** de usar las pantallas (anota la hora del conteo, en Chile). **[PA · Bash]**:

```bash
S=/var/log/manzagrafica.pythonanywhere.com.server.log
E=/var/log/manzagrafica.pythonanywhere.com.error.log
TZ=America/Santiago date "+%F %T (hora de Chile)"
awk 'FNR==NR { if (/\*\*\* Starting uWSGI/) n=FNR; next } FNR==n { print substr($0,1,19), "último Starting uWSGI" } FNR>n && /Traceback|OperationalError|IntegrityError|gone away|TemplateDoesNotExist/ { c++ } END { print "coincidencias desde el arranque:", c+0 }' "$S" "$S"
tail -n 80 "$E"
```

| # | Dato | Esperado | Resultado | Estado |
| :- | :--- | :------- | :-------- | :----- |
| 10 | Hora del conteo (Chile) | Anotar | 22:09:38 (01:09:38 UTC). Que haya sido después del último uso de las pantallas: no se informó la hora de ese uso | Comprobado (consola) |
| 11 | `coincidencias desde el arranque` | `0` | `0` | Comprobado (consola) |
| 12 | `error.log` desde la hora UTC del arranque | Sin entradas nuevas (salvo, a lo más, el `INFO` «Respaldo antiguo eliminado» de la rotación del respaldo previo) | Sin entradas posteriores al arranque; la última, 00:51:09 UTC, es la rotación del respaldo A3 [inferido por la hora]. Último `OSError`: 2026-11-18 18:40:18 UTC. **Observación sin interpretar:** en el `tail` apareció repetida una línea antigua (2026-11-19 04:29:34,131) dentro del bloque del 2026-10-23, como ya ocurrió en el despliegue de la 04-07 | Comprobado (consola) |

## Parte D · Retroceso (solo si se cumple la regla)

**Regla (D7):** se retrocede si **(a)** editar un pedido con fecha la deja vacía al guardar; **(b)** `/pedido/editar/<id>/` responde `5xx`; o **(c)** algún formulario queda roto o ilegible en modo oscuro. Un `5xx` en otra ruta se investiga.

- Destino: `v14.3-rut-y-folio`, `retroceso.md`, caso 1: checkout, **`collectstatic --noinput`**, `check` y un Reload. No hay respaldo que restaurar.

| # | Dato | Resultado | Estado |
| :- | :--- | :-------- | :----- |
| 1 | ¿Se retrocedió? (sí/no y por qué) | No: no se cumplió la regla D7. PythonAnywhere seguía en `v14.4-fecha-entrega` a las 01:09 UTC (22:09, hora de Chile) | Comprobado (consola) |
| 2 | Caso de `retroceso.md` aplicado y hora (Chile) | No aplica | No aplica |
| 3 | Etiqueta de destino y `git describe` posterior | No aplica | No aplica |
| 4 | Resultado de la verificación posterior | No aplica | No aplica |

## Parte E · Datos para la fila de `despliegue.md`, sección 5

| Campo | Valor | Estado |
| :---- | :---- | :----- |
| Fecha y hora del Reload (`Starting uWSGI`, Chile) | 2026-11-28 22:00:26 (un solo arranque; 01:00:26 UTC); checkout hacia las 00:58 UTC (21:58 en Chile) | Comprobado (consola) |
| Etiqueta | `v14.4-fecha-entrega` | Comprobado (consola) |
| Commit de la etiqueta | `5e174a7` | Comprobado (consola) |
| Iteración | 14-05 (fecha de entrega e ícono de calendario, AUD-05-026 y AUD-05-025; partida y retroceso `v14.3-rut-y-folio`); sin migraciones ni `pip`, **con `collectstatic`** (`1 static file copied, 132 unmodified`; `index.css` [inferido]) y `Ctrl+F5` | |
| Respaldo previo (nombre, tamaño, SHA-256, resultado) | `respaldo_28-11-2026_21-51-05.sql`, 1.604.648 bytes, `488c1376…a391`, `VÁLIDO` 20 de 20, `CUMPLE D2`, código 0; con `v14.3` activo, antes del checkout | Comprobado (consola) |
| Resultado general | Correcto, sin retroceso. Día 0 correcto [dicho]; 0 coincidencias de error desde el arranque, contadas a las 22:09:38 (consola). Desviación sin efecto en el código que corre: el diff trajo el equipamiento de Playwright MCP | Comprobado (consola y dicho) |
| Pruebas previas | 514, `OK (expected failures=3)`, en local (agente), sobre el árbol de trabajo anterior al commit. Que `5e174a7` tenga el mismo código es [inferido]: el diff trae además los archivos de Playwright MCP; no se repitieron sobre la etiqueta. ~~Solo la corrida del agente~~ **Tras el despliegue (2026-11-28) el desarrollador informó 514, `OK (expected failures=3)`** [consola]; sobre qué commit, no se informó | Hecho (agente); comprobado (consola del desarrollador); la equivalencia con `5e174a7`, [inferido] |
| Retroceso del despliegue siguiente | `v14.4-fecha-entrega` (previo `v14.3-rut-y-folio`), con `collectstatic` | |

## Aparte de la iteración (D2): lo que decide el desarrollador

| Dato | Resultado | Estado |
| :--- | :-------- | :----- |
| ¿Revisaste el pedido con edición registrada y sin fecha? (sí/no; sin nombres ni montos) | | No informado |
| ¿Avisaste al dueño, si hacía falta? (sí/no) | | No informado |
| Los 4 pedidos activos sin fecha: ¿el dueño debe completarlos? (`PENDIENTE_CLIENTE`) | | No informado |

## Desviaciones de la ejecución

| # | Estaba previsto | Pasó | Efecto |
| :- | :-------------- | :--- | :----- |
| 1 | B1, fila 3: el diff mostraría solo `forms.py`, `index.css`, las pruebas y documentos | El diff fue de 33 archivos (+2750 −117) y trajo además el equipamiento de Playwright MCP (RDA-025): `../../../../.mcp.json`, `.claude/`, `package.json`, `pnpm-lock.yaml` y `.gitignore` [consola] | Sin efecto en el código que corre: no hay `../../../../requirements.txt`, migraciones, `models.py`, `settings.py`, plantillas ni `index.js`. Los archivos del MCP llegaron al árbol del servidor con el checkout (ver «Avisos») |
| 2 | B2, fila 3: `rev-parse` antes del checkout | Se informó `describe` (`v14.3-rut-y-folio`) y no el `rev-parse`; `d8be534` consta en el mensaje del checkout [consola] | Ninguno: consta el cambio `d8be534..5e174a7`. El texto de `describe` posterior al checkout se informó después del despliegue: `v14.4-fecha-entrega` |
| 3 | C: ventana privada, `Ctrl+F5`, hora del último uso y valor de la fecha sugerida registrados | No se informaron | No se sabe si el conteo de errores fue posterior al último uso. Que el día 0 se hizo con el CSS nuevo es [inferido] de que el ícono se vio en oscuro |

## Avisos (sin decidir)

- **RDA-025, punto 1, frente a los archivos del MCP en el servidor.** La decisión dice que el MCP «nunca se instala, configura ni usa en PythonAnywhere». El `checkout` de `v14.4-fecha-entrega` dejó en el árbol de PythonAnywhere los archivos del equipamiento de Playwright MCP (`../../../../.mcp.json`, `.claude/`, `package.json`, `pnpm-lock.yaml`, `.gitignore`), porque están versionados en `main`. Son **solo archivos**: no consta que se haya instalado nada, no hay `pnpm` ni Node en el servidor y el despliegue no los ejecuta [inferido]. Sin decidir: si basta con que estén en el árbol, si se excluyen del servidor, o si la RDA se aclara. Registrado en el registro de pendientes (`PENDIENTE_DESARROLLADOR`).

## Hallazgos nuevos

| ID | Qué | Gravedad (propuesta) | Origen |
| :- | :-- | :------------------- | :----- |
| (sin AUD) | El foco de los campos de formulario en modo oscuro es **azul**, no amarillo: `index.css` pide borde y sombra amarillos, pero en pantalla sale borde gris y anillo azul [navegador]. **Causa inferida, no comprobada:** la regla `.dark form input[type="date"]` (con `!important`, más específica) fija el borde gris y el anillo del plugin de formularios de Tailwind gana a la sombra de `index.css`. Lo muestran también los campos de texto, no solo el de fecha. El foco **sí es visible**; `../../../../DESIGN.md` deja «estilo de foco» como `PENDIENTE_DESARROLLADOR` | Baja | Revisión de la 14-05, Playwright, `manzagrafica_e2e`, 2026-11-28 |
| (sin AUD) | A 360 px el menú lateral fijo de 256 px deja el campo de fecha en unos 35 px: el campo y el ícono no se ven. Ya registrado (panel a 360 px); aquí se confirma en editar pedido y en convertir cotización | Sin clasificar | Ídem |
| AUD-02-003 (nota) | En la pantalla de conversión, la «fecha sugerida» salió 2026-12-06 cuando en Chile era 2026-11-28 a las 21:1x (UTC: 2026-11-29): usa el día UTC. Confirma la nota de la 14-05 sobre `fecha_sugerida` | Familia de AUD-02-003 | Ídem |

## Qué no consta (se completa al cerrar)

- ~~**A2:** la revisión de la réplica (casos 1 a 3): no se informó.~~ **Informada el 2026-11-28 [dicho]** (ver A2). Sigue sin constar el aviso de consola en la réplica (caso 1).
- **«Aparte (D2)»:** si se revisó el pedido con edición registrada (el pedido 1014 [dicho]), si se avisó al dueño y qué pasa con los 4 activos sin fecha: no se informó.
- **B2, fila 3:** el `rev-parse` antes del checkout (consta `d8be534` en el mensaje del checkout). ~~**B3, fila 1:** el texto literal de `git describe` después del checkout.~~ Informado el 2026-11-28: `v14.4-fecha-entrega`.
- **B3, fila 4:** el nombre del archivo estático copiado (`index.css` es inferido).
- **C:** ventana privada, `Ctrl+F5`, hora del último uso de las pantallas, valor de la fecha sugerida y nombre del cliente de prueba (ficticio, no se anota por decisión).
- **Pruebas sobre `5e174a7`:** ~~no se repitieron; constan las del árbol de trabajo anterior al commit~~ el desarrollador informó el 2026-11-28 514, `OK (expected failures=3)` y `makemigrations --check` sin cambios [consola] (A1, filas 4 y 5); sobre qué commit las corrió no se informó.
- La revisión a 360 px del ícono con Playwright **no es evaluable** por el menú lateral (ver «Hallazgos nuevos»); el desarrollador lo vio bien a 360 px en la réplica [dicho]. No se afirma la causa de la diferencia.
