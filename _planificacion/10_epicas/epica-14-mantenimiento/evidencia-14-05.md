# Evidencia 14-05 · Fecha de entrega e ícono de calendario

- **Fecha del pedido:** 2026-11-28
- **Pedido por:** Claude Code (Sonnet 5.5), para que el desarrollador la complete y el agente la dé por registrada.
- **Iteración:** [14-05](iteracion-14-05-fecha-de-entrega-e-icono-de-calendario.md). Etiqueta propuesta **`v14.4-fecha-entrega`**; partida y **destino de retroceso `v14.3-rut-y-folio`** (`d8be534`).
- **Criterios que dependen de esta evidencia:** 3 (en producción), 5 (en producción), 8 y 9 de la iteración.
- **Estado (2026-11-28):** **Pendiente.** La parte del agente (A1) está hecha en local; todo lo demás espera al desarrollador. Lo que no se informe queda como «No informado»: nada se completa por inferencia.

> Este archivo existe porque el agente no puede tocar producción ni la réplica, crear etiquetas ni abrir respaldos. Responde solo lo que se pide. **Sin datos de clientes:** nada de nombres, teléfonos ni RUT reales (usa solo los sintéticos `12.345.678-5` y `11.111.111-1`); solo conteos, horas, códigos y tipos de error. Nunca pegues el texto completo de una línea del registro.
>
> **Orden:** parte A (tu PC: pruebas, réplica y respaldo) → parte B (etiqueta y servidor) → parte C (día 0, el mismo día) → parte D (retroceso, **solo si** se cumple su regla) → parte E (datos para la fila de `despliegue.md`, sección 5).
>
> **Terminales** (`docs/operacion/despliegue.md`, sección 0): **[PC · PowerShell 7]** en la raíz del repositorio con `.venv` activo; **[PA · Bash]** consola Bash de PythonAnywhere con el entorno virtual activo (`source "$VENV/bin/activate"`, prompt `(venv)`); **[PA · Panel]**; **[Navegador]**. Pasos completos en `despliegue.md`, sección 3.18.
>
> **Horas:** `server.log` está en **hora de Chile**; `error.log` y la consola de PythonAnywhere, en **UTC** (en noviembre, Chile = UTC−3).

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
| Versión en producción | `v14.3-rut-y-folio`, `d8be534` | [doc] 14-04 |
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
| 4 | Suite completa | 514, `OK (expected failures=3)` | `Ran 514 tests in 750.781s`, `OK (expected failures=3)` | Hecho (agente) |
| 5 | `check` y `makemigrations --check --dry-run` | Sin problemas; `No changes detected` | Sin problemas; `No changes detected` | Hecho (agente) |
| 6 | Consultas de `GET /pedido/editar/<id>/` (pedido con 3 ítems) | Iguales antes y después | 9 antes y 9 después | Hecho (agente) |

### A2. Réplica (puerto 8000, datos reales): solo la hace el desarrollador

**[Navegador]** contra la réplica, **sin guardar nada**:

| # | Caso | Esperado | Resultado | Estado |
| :- | :--- | :------- | :-------- | :----- |
| 1 | Abrir `/pedido/editar/<id>/` de un pedido real **con** fecha | La fecha aparece **llena** (`dd-mm-aaaa` en pantalla); sin aviso `does not conform` en la consola (`F12`) | | No informado |
| 2 | Abrir la edición de uno de los pedidos **sin** fecha | El campo aparece vacío; no se guarda | | No informado |
| 3 | Modo oscuro (botón «Modo Oscuro») en esos formularios | El ícono del calendario se distingue | | No informado |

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
| Nombre del archivo | | | No informado |
| Tamaño (bytes) | | | No informado |
| SHA-256 | | | No informado |
| `verificar_respaldo.py` | `VÁLIDO`, **20 de 20** (script vigente) | | No informado |
| `revisar_volcado_d2.py` | `RESULTADO: CUMPLE D2` | | No informado |
| Código de salida | `0` | | No informado |
| Hora (rotación en `error.log`, UTC) | Anterior al checkout | | No informado |

Si algo no cumple, no sigas.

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
| 1 | `git status --short` | Sin salida | | No informado |
| 2 | `HEAD` y `origin/main` | El mismo hash | | No informado |
| 3 | `git diff --stat` | `pedidos/forms.py`, `pedidos/static/pedidos/css/index.css`, `pedidos/tests/ayudas.py`, `pedidos/tests/test_fechas.py` y documentos; **no** `requirements.txt`, `pedidos/migrations/`, `pedidos/models.py`, `PedidosApp/settings.py`, plantillas ni `index.js` | | No informado |
| 4 | `git tag -n` | `Iteración 14-05 · desplegada el <fecha de hoy>` | | No informado |
| 5 | `push` | `[new tag]`; si dice `already exists` o `rejected`, **no fuerces**: usa el correlativo siguiente | | No informado |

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
| 1 | Prompt `(venv)` y `which python` | El entorno virtual | | No informado |
| 2 | `git status --short` | Sin salida | | No informado |
| 3 | `git describe --tags` | `v14.3-rut-y-folio` (`d8be534`) | | No informado |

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
| 1 | `describe` | `v14.4-fecha-entrega` | | No informado |
| 2 | `rev-parse` | El hash de la etiqueta | | No informado |
| 3 | `git status --short` | Sin salida | | No informado |
| 4 | `collectstatic` | `1 static file copied` (`index.css`), sin errores | | No informado |

### B4. Revisión antes del Reload

**[PA · Bash]**

```bash
python manage.py migrate --plan
python manage.py check --deploy
```

| # | Comprobación | Esperado | Resultado | Estado |
| :- | :----------- | :------- | :-------- | :----- |
| 1 | `migrate --plan` | `No planned migration operations.` | | No informado |
| 2 | `check --deploy` | Solo W005 y W021 | | No informado |

Si sale otra cosa, **no recargues**: `git checkout v14.3-rut-y-folio`.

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
| 1 | `DESDE_CL` y «válido» | Hora de Chile de un minuto antes y `DESDE_CL válido` | | No informado |
| 2 | «Starting uWSGI» | **Una** línea; anota su hora (es la hora oficial del Reload) | | No informado |

Después del Reload, **`Ctrl+F5`** en cada equipo (carga el `index.css` nuevo).

## Parte C · Día 0 (el mismo día, RDA-021)

Sin esperas de 3, 5 ni 7 días. **[Navegador]** en ventana privada. **No guardes cambios en clientes reales ni en pedidos reales.** **No crees ninguna cotización de prueba** (consumiría un folio que no se reutiliza). Para escribir un RUT usa solo los sintéticos.

| # | Caso | Esperado | Resultado | Estado |
| :- | :--- | :------- | :-------- | :----- |
| 1 | Acceso y panel | Sin 500 | | No informado |
| 2 | Crear un **cliente de prueba** (RUT `11.111.111-1`) y, con él, un **pedido de prueba con fecha** | Se crea | | No informado |
| 3 | Abrir la edición del pedido de prueba | La fecha aparece **llena**; sin aviso `does not conform` en la consola (`F12`) | | No informado |
| 4 | Guardar **sin tocar la fecha** y abrir el detalle | El detalle muestra la misma fecha | | No informado |
| 5 | Abrir (**sin guardar**) la edición de un pedido real con fecha | Aparece llena (solo lectura; no se anota nada del pedido) | | No informado |
| 6 | Modo oscuro (botón «Modo Oscuro»): nuevo pedido, edición y reabrir | El ícono del calendario se distingue | | No informado |
| 7 | Abrir (**sin enviar**) la pantalla de conversión de una cotización existente | Fecha sugerida y el ícono visible en modo oscuro | | No informado |
| 8 | Reabrir el pedido de prueba (crea otro) y **borrar los dos pedidos** con el aviso de confirmación, y **después** el cliente de prueba (`PROTECT` impide el orden inverso) | Los tres borrados | | No informado |
| 9 | Consola del navegador (`F12`) en esas pantallas | Sin el aviso `does not conform to the required format` | | No informado |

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
| 10 | Hora del conteo (Chile) | Anotar | | No informado |
| 11 | `coincidencias desde el arranque` | `0` | | No informado |
| 12 | `error.log` desde la hora UTC del arranque | Sin entradas nuevas (salvo, a lo más, el `INFO` «Respaldo antiguo eliminado» de la rotación del respaldo previo) | | No informado |

## Parte D · Retroceso (solo si se cumple la regla)

**Regla (D7):** se retrocede si **(a)** editar un pedido con fecha la deja vacía al guardar; **(b)** `/pedido/editar/<id>/` responde `5xx`; o **(c)** algún formulario queda roto o ilegible en modo oscuro. Un `5xx` en otra ruta se investiga.

- Destino: `v14.3-rut-y-folio`, `retroceso.md`, caso 1: checkout, **`collectstatic --noinput`**, `check` y un Reload. No hay respaldo que restaurar.

| # | Dato | Resultado | Estado |
| :- | :--- | :-------- | :----- |
| 1 | ¿Se retrocedió? (sí/no y por qué) | | No informado |
| 2 | Caso de `retroceso.md` aplicado y hora (Chile) | | No informado |
| 3 | Etiqueta de destino y `git describe` posterior | | No informado |
| 4 | Resultado de la verificación posterior | | No informado |

## Parte E · Datos para la fila de `despliegue.md`, sección 5

| Campo | Valor | Estado |
| :---- | :---- | :----- |
| Fecha y hora del Reload (`Starting uWSGI`, Chile) | | No informado |
| Etiqueta | `v14.4-fecha-entrega` | No informado |
| Commit de la etiqueta | | No informado |
| Iteración | 14-05 (fecha de entrega e ícono de calendario; partida y retroceso `v14.3-rut-y-folio`); sin migraciones ni `pip`, con `collectstatic` (`index.css`) y `Ctrl+F5` | |
| Respaldo previo (nombre, tamaño, SHA-256, resultado) | | No informado |
| Resultado general | | No informado |
| Pruebas previas | Las de A1 (514 o más, `OK (expected failures=3)`, en local) | |
| Retroceso del despliegue siguiente | `v14.4-fecha-entrega` (previo `v14.3-rut-y-folio`) | |

## Aparte de la iteración (D2): lo que decide el desarrollador

| Dato | Resultado | Estado |
| :--- | :-------- | :----- |
| ¿Revisaste el pedido con edición registrada y sin fecha? (sí/no; sin nombres ni montos) | | No informado |
| ¿Avisaste al dueño, si hacía falta? (sí/no) | | No informado |
| Los 4 pedidos activos sin fecha: ¿el dueño debe completarlos? (`PENDIENTE_CLIENTE`) | | No informado |

## Desviaciones de la ejecución

Se llena durante la ejecución: qué estaba previsto, qué pasó y qué efecto tuvo.

| # | Estaba previsto | Pasó | Efecto |
| :- | :-------------- | :--- | :----- |
| | | | |

## Hallazgos nuevos

| ID | Qué | Gravedad (propuesta) | Origen |
| :- | :-- | :------------------- | :----- |
| (sin AUD) | El foco de los campos de formulario en modo oscuro es **azul**, no amarillo: `index.css` pide borde y sombra amarillos, pero en pantalla sale borde gris y anillo azul [navegador]. **Causa inferida, no comprobada:** la regla `.dark form input[type="date"]` (con `!important`, más específica) fija el borde gris y el anillo del plugin de formularios de Tailwind gana a la sombra de `index.css`. Lo muestran también los campos de texto, no solo el de fecha. El foco **sí es visible**; `DESIGN.md` deja «estilo de foco» como `PENDIENTE_DESARROLLADOR` | Baja | Revisión de la 14-05, Playwright, `manzagrafica_e2e`, 2026-11-28 |
| (sin AUD) | A 360 px el menú lateral fijo de 256 px deja el campo de fecha en unos 35 px: el campo y el ícono no se ven. Ya registrado (panel a 360 px); aquí se confirma en editar pedido y en convertir cotización | Sin clasificar | Ídem |
| AUD-02-003 (nota) | En la pantalla de conversión, la «fecha sugerida» salió 2026-12-06 cuando en Chile era 2026-11-28 a las 21:1x (UTC: 2026-11-29): usa el día UTC. Confirma la nota de la 14-05 sobre `fecha_sugerida` | Familia de AUD-02-003 | Ídem |

## Qué no consta (se completa al cerrar)

- Lo que el desarrollador no informe queda aquí, con su motivo.
- La revisión a 360 px del ícono en las cuatro pantallas **no es evaluable** por el menú lateral (ver «Hallazgos nuevos»).
