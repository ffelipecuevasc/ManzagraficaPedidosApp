# Evidencia 06-02 · Orden de mantención diaria (despliegue y día 0)

- **Iteración:** [iteracion-06-02](../iteracion-06-02-orden-de-mantencion-diaria.md) · [bitácora de la fase 2](../../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-02-fase-2.md)
- **Fecha del pedido:** 2026-12-04 (horas de Chile)
- **Pedido por:** Claude Code (Sonnet 5.5)
- **Etiqueta:** `v6.2-mantencion-diaria` (propuesta del agente; la crea el desarrollador sobre el commit de la fase 2). **Partida y retroceso: `v6.1-fechas-locales`** (`83b7988`) [documento: despliegue.md, sección 5].
- **Quién ejecuta:** todo lo de este archivo lo ejecuta el **desarrollador**. El agente no ejecuta nada en producción (`AGENTS.md`, sección 6).
- **Cambio de esquema:** ninguno (`makemigrations --check --dry-run`: «No changes detected»). Sin `pip` y sin `collectstatic`.
- **Respaldo previo:** **obligatorio** (la purga borra filas de `RegistroEvento` y el respaldo rota los volcados). Va primero y antes del checkout.
- **Criterios que dependen de esta evidencia:** 5 (día 0: orden manual, respaldo manual verificado, primera y segunda visita del panel) y 6 (CPU con hijos y tiempo de pared de la orden en producción) de la iteración; el 8 (primer respaldo automático de un día 1 o 15) no bloquea.

> Este archivo existe solo porque el agente no puede tocar PythonAnywhere ni la base de producción. Lo que está marcado **`[consola]`** falta que lo pegue el desarrollador. Lo marcado **dicho** lo afirmó el desarrollador sin pegar la salida. Lo que no consta se escribe «No consta».

## Qué intentó el agente

| Dato | Qué intentó en local | Por qué se necesita producción |
| :--- | :------------------- | :----------------------------- |
| Tiempo del volcado | Las pruebas reemplazan `generar_respaldo_mysql`; `medir_volcado.py` no sirve en el PC (sin `mysqldump`). El desarrollador midió la réplica con `docker exec` | La réplica es un piso (MySQL local, sin la red hacia PythonAnywhere). El dato real del volcado y la CPU con hijos solo existen en el servidor |
| Primera visita del día con la mantención | Probada con hora congelada y volcado reemplazado (`pedidos/tests/test_mantencion.py`, 68 pruebas) | La hora real, el `server.log` y el comportamiento de la web app publicada |
| Respaldo manual verificado (RDA-021) | — | El volcado de producción vive en el servidor |

## 0. Comprobaciones previas en el PC (lista de `despliegue.md`, sección 2)

**[PC · PowerShell 7]**, con Docker encendido:

```powershell
python manage.py test pedidos
$env:DEBUG = "False"
python manage.py check --deploy
Remove-Item Env:DEBUG
python manage.py makemigrations --check --dry-run
python manage.py showmigrations pedidos
```

| # | Comprobación | Resultado |
| :- | :----------- | :-------- |
| 1 | Pruebas en verde | Agente, local [consola]: ver la sección «Pruebas» de la bitácora de la fase 2. Repítelo tú antes de etiquetar: `OK`, sin fallos |
| 2 | `check --deploy` | Local con `SEGURIDAD_PRODUCCION` apagada salen las cinco de siempre (W004, W008, W009, W012, W016); en el servidor, **solo W005 y W021** (`despliegue.md`, sección 2). `[consola]` PENDIENTE_DESARROLLADOR |
| 3 | `makemigrations --check --dry-run` | **Comprobado (agente, local [consola]):** «No changes detected» |
| 4 | Migraciones nuevas | **Ninguna.** `showmigrations`: la misma lista que el servidor |
| 5 | Respaldo verificado | Sección 1 |
| 7 | Etiqueta anotada publicada | Sección 2 |

## 1. Respaldo previo (obligatorio)

Sigue `docs/operacion/respaldo.md`, secciones 2 y 3. **Hazlo con `v6.1-fechas-locales` activo, antes del checkout.**

**[PA · Bash]** (define antes `PROYECTO` y `VENV`, `despliegue.md`, sección 0):

```bash
ls -1 "$PROYECTO/backups"
```

→ Lista antes (solo nombres): `[consola]` PENDIENTE_DESARROLLADOR

Genera **un solo** respaldo con el botón «Generar Nuevo Respaldo BD» y descárgalo directo a tu carpeta de respaldos. Después, **[PC · PowerShell 7]**:

```powershell
python scripts\verificar_respaldo.py "<ruta del volcado>"
$LASTEXITCODE
(Get-FileHash "<ruta del volcado>" -Algorithm SHA256).Hash.ToLower()
```

→ Resultado (archivo, bytes, SHA-256, `VÁLIDO` 20 de 20, `RESULTADO: CUMPLE D2`, código `0`): `[consola]` PENDIENTE_DESARROLLADOR

- **Riesgo R3 (ya ocurrió una vez):** cada respaldo nuevo empuja fuera uno de los 5, también uno manual. El 2026-12-04 a las 12:21 la corrida de medición en producción empujó fuera `respaldo_01-12-2026_10-08-08.sql` [dicho]. Por eso **descarga y verifica cada respaldo antes de generar el siguiente** (este de la sección 1 y el forzado de la sección 4).
- Si la verificación falla, no sigas (`respaldo.md`, «Si la verificación falla»).

## 2. Etiqueta anotada (PC)

La crea el desarrollador después de hacer commit y `git push` de `main` (`despliegue.md`, sección 1). **[PC · PowerShell 7]**:

```powershell
git status --short
git log --oneline -n 3
git push origin main
$hoy = Get-Date -Format "yyyy-MM-dd"
git tag -a v6.2-mantencion-diaria -m "Iteración 06-02 · desplegada el $hoy"
git push origin v6.2-mantencion-diaria
git tag -n v6.2-mantencion-diaria
git ls-remote --tags origin v6.2-mantencion-diaria
git diff --stat v6.1-fechas-locales v6.2-mantencion-diaria -- . ":(exclude)_planificacion" ":(exclude)docs"
```

- `git status --short` **no debe mostrar nada** antes de etiquetar. `ls-remote` debe devolver una línea. Si `push` dice `rejected` o `already exists`, no la fuerces: usa el correlativo siguiente.
- El diff debe mostrar solo código de esta iteración (`pedidos/mantencion.py`, `pedidos/utils.py`, `pedidos/views.py`, `pedidos/management/commands/mantencion_diaria.py` y pruebas/scripts). Un archivo ajeno: detente.

→ Commit etiquetado y diff (archivos, líneas): `[consola]` PENDIENTE_DESARROLLADOR

## 3. Despliegue en PythonAnywhere (`despliegue.md`, sección 3)

**[PA · Bash]**

```bash
PROYECTO="/home/manzagrafica/ManzagraficaPedidosApp"
VENV="/home/manzagrafica/ManzagraficaPedidosApp/venv"
test -f "$PROYECTO/manage.py" && test -x "$VENV/bin/python" && echo "PROYECTO y VENV correctos"
cd "$PROYECTO"
source "$VENV/bin/activate"
git status --short
git rev-parse --short HEAD
git describe --tags --always
L=/var/log/manzagrafica.pythonanywhere.com.server.log
grep -c "nivel=ERROR" "$L"
```

→ `git status --short` **vacío**; `git describe` = `v6.1-fechas-locales`; conteo previo de `nivel=ERROR` (el 2026-12-03 eran 5): `[consola]` PENDIENTE_DESARROLLADOR

Trae y fija la etiqueta. **Solo `fetch` y `checkout`: nunca `git pull`, `merge`, `rebase`, `reset` ni el checkout de una rama** (incidente del 2026-11-03). El prompt debe decir `(HEAD detached at …)`:

```bash
git fetch origin --tags
git checkout v6.2-mantencion-diaria
git describe --tags
git diff --stat v6.1-fechas-locales v6.2-mantencion-diaria -- requirements.txt pedidos/migrations pedidos/static
python manage.py showmigrations pedidos
python manage.py migrate --plan
python manage.py check --deploy
```

→ Esperado: `git describe` responde exactamente `v6.2-mantencion-diaria`; el diff de `requirements.txt`, migraciones y estáticos **vacío**; `migrate --plan` → `No planned migration operations.`; `check --deploy` **solo W005 y W021**. Si falta una de las cuatro, **no hagas el Reload** (el worker sigue con el código anterior y vuelves con el paso 6): `[consola]` PENDIENTE_DESARROLLADOR

**Un solo Reload.** **[PA · Panel]** pestaña **Web** → **Reload manzagrafica.pythonanywhere.com**. Anota la hora aproximada del clic. Después, **[PA · Bash]**, con `DESDE_CL` unos minutos **antes** del clic, en hora de Chile y sin `<` ni `>`:

```bash
S=/var/log/manzagrafica.pythonanywhere.com.server.log
DESDE_CL="2026-12-04 00:00:00"
echo "$DESDE_CL" | grep -qE '^[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}$' && echo "DESDE_CL válido"
for f in "$S" "$S".*; do [ -f "$f" ] && zcat -f "$f"; done \
  | awk -v d="$DESDE_CL" '/^20[0-9][0-9]-[0-9][0-9]-[0-9][0-9] [0-9:]+ \*\*\* Starting uWSGI/ && substr($0,1,19) >= d { print substr($0,1,19), "Starting uWSGI" }' \
  | sort
```

(Ajusta la fecha y la hora de `DESDE_CL`; el valor de arriba es solo un ejemplo.) → Esperado: **una sola** línea `Starting uWSGI`; esa hora es la oficial del Reload: `[consola]` PENDIENTE_DESARROLLADOR

## 4. Día 0 (RDA-021)

**[PA · Bash]**, con el `venv` activo, en el proyecto. Todo en orden; no abras el navegador entre los pasos 1 y 4.

**4.1 Conteo antes.** La orden de limpieza en modo ensayo **solo cuenta**, no borra:

```bash
python manage.py limpiar_historial_bd
```

→ `filas: N` (el 2026-12-03 eran 144 filas en 144 días; hoy se esperan 145 si abriste el panel hoy): `[consola]` PENDIENTE_DESARROLLADOR

**4.2 Orden manual con respaldo forzado** (respaldo manual del día 0, RDA-021; el respaldo del paso 1 ya debe estar descargado y verificado, por R3):

```bash
python manage.py mantencion_diaria --forzar-respaldo
ls -1 "$PROYECTO/backups"
grep "mantencion_diaria" "$L" | tail -n 8 | cut -c1-300
```

→ Pega **la salida completa** de la orden: los tres pasos con su tiempo, el `Tiempo total` y la `CPU (con procesos hijos)`. **El tiempo del paso `respaldo` es el dato de producción de D3:** compáralo con el tope de 15 s (`TOPE_VOLCADO_SEGUNDOS`) y con la corrida del 2026-12-04 a las 12:21, 2,359 s [dicho]. Si el paso `respaldo` sale `fallido` por el tope, **detente**: avisa, no repitas la orden. Esperado: `metricas` en `hecho` o `no corresponde hoy` (si la fila de hoy ya existe), `purga` en `hecho` (0 eventos eliminados) y `respaldo` en `hecho` (está forzado), sin `ERROR`: `[consola]` PENDIENTE_DESARROLLADOR

→ Lista de `backups/` después (solo nombres; debe aparecer un `respaldo_…` nuevo y habrá salido uno de los 5, R3): `[consola]` PENDIENTE_DESARROLLADOR

**4.3 Verificar el respaldo forzado** (criterio 5 y RDA-021). Descárgalo desde la pestaña **Files** (`backups/<nombre que dijo la orden>`) y, en el PC:

```powershell
python scripts\verificar_respaldo.py "<ruta del volcado>"
$LASTEXITCODE
```

→ `VÁLIDO` 20 de 20, `CUMPLE D2`, código `0`, SHA-256: `[consola]` PENDIENTE_DESARROLLADOR

**4.4 «Estadísticas» de la base no escribe** (superusuario: `/base_datos/estadisticas_bd/`). Antes de abrir el panel:

1. Abre «Estadísticas» **una vez**.
2. **[PA · Bash]** `python manage.py limpiar_historial_bd` → `filas` debe ser **igual** al del paso 4.1.

→ Hora de la visita, `filas` antes y después: `[consola]` PENDIENTE_DESARROLLADOR

**4.5 Panel dos veces.** Ábrelo **dos veces** seguidas (anota la hora de cada visita: el 2026-12-03 no constó). Después, **[PA · Bash]**:

```bash
python manage.py limpiar_historial_bd
grep "mantencion_diaria" "$L" | tail -n 8 | cut -c1-300
```

→ `filas` después: **como mucho una más** que en 4.1. Si hoy ya había una fila (visitas anteriores al despliegue), no cambia y **la mantención no corre sola hoy**: la fila del día es la marca de «primera visita» (por eso 4.2 se hace a mano). La **primera visita** de verdad se comprueba mañana (sección 5). Si el panel sí escribió la fila, el registro debe traer **un solo** bloque `inicio … fin` con el `tiempo` y la `CPU`; la segunda visita no agrega nada. `[consola]` PENDIENTE_DESARROLLADOR

**4.6 Pantallas y errores.** Abre el listado de pedidos (`/pedidos/lista/`) y el detalle de un pedido (`despliegue.md`, 3.7), sin errores. Cuenta los errores **después** de usar el navegador:

```bash
grep -c "nivel=ERROR" "$L"
grep "nivel=" "$L" | tail -n 20 | cut -c1-200
```

→ Conteo de `nivel=ERROR` (debe ser el de la sección 3: ningún `ERROR` nuevo) y, si hay líneas `nivel=WARNING` de `mantencion_diaria`, solo el tipo y la hora (sin copiar el texto completo): `[consola]` PENDIENTE_DESARROLLADOR

### Resultado del día 0

| Punto | Resultado | Origen |
| :---- | :-------- | :----- |
| 4.1 Conteo antes | | `[consola]` PENDIENTE_DESARROLLADOR |
| 4.2 Orden manual: tiempo de pared y CPU (con hijos), por paso y total | | `[consola]` PENDIENTE_DESARROLLADOR |
| 4.3 Respaldo forzado verificado | | `[consola]` PENDIENTE_DESARROLLADOR |
| 4.4 «Estadísticas» sin escritura (conteo antes = después) | | `[consola]` PENDIENTE_DESARROLLADOR |
| 4.5 Panel dos veces: conteo y registro | | `[consola]` PENDIENTE_DESARROLLADOR |
| 4.6 Pantallas y conteo de `nivel=ERROR` | | `[consola]` PENDIENTE_DESARROLLADOR |

## 5. Día siguiente (no bloquea el cierre)

Abre el panel **una vez** al día siguiente y repite el conteo. La primera visita del día de Chile ejecuta la mantención sola:

```bash
python manage.py limpiar_historial_bd
grep "mantencion_diaria" "$L" | tail -n 8 | cut -c1-300
```

→ **Una fila más** (la del nuevo día) y un bloque `inicio … fin`: `metricas` `hecho`, `purga` `hecho` (0 eventos), `respaldo` `no corresponde hoy` (el corte del 01-12-2026 ya tiene respaldo, el del día 0), el `tiempo` de la visita por debajo de los 5 s del umbral y sin líneas `WARNING`. Resultado: `[consola]` PENDIENTE_DESARROLLADOR

**Primer respaldo automático de un día 1 o 15:** el próximo es el **2026-12-15** [inferido por calendario]: la primera visita al panel de ese día (o la primera posterior) genera el respaldo y deja el evento `respaldo_generado` sin usuario en la pantalla de registros. Sin plazo y **sin bloquear el cierre** (criterio 8, RDA-021). Resultado: `PENDIENTE_DESARROLLADOR`

## 6. Regla de retroceso y retroceso (`retroceso.md`, caso 1)

Retrocede ante cualquiera de estas señales:

- Un **5xx** en el panel o en «Estadísticas».
- Más de **una fila de `HistorialBD` por día de Chile**.
- La primera visita del día tarda de forma sostenida **más que el umbral** (aparece el `WARNING` cada día) o el panel se queda esperando.
- Cifras incoherentes en el panel.

Sin migraciones, el retroceso es el **caso 1**. **[PA · Bash]**:

```bash
cd "$PROYECTO"
source "$VENV/bin/activate"
git describe --tags
git checkout v6.1-fechas-locales
git describe --tags
python manage.py check
```

→ `git describe` debe responder `v6.1-fechas-locales` y `check`, `System check identified no issues (0 silenced).` Luego **[PA · Panel]** un **Reload**, y verifica panel, listado y detalle y el registro de errores (`despliegue.md`, 3.7). Anota la hora de término en el registro de retrocesos de `retroceso.md` (sección 6).

- Al retroceder, el panel vuelve a registrar solo las métricas (sin purga ni respaldo) y `estadisticas_bd` vuelve a escribir la fila del día.
- **Una purga borró de más:** caso 3 (restaurar el respaldo de la sección 1), decisión del desarrollador con los conteos a la vista. Se esperan 0 filas purgables hasta ~2027-10-25.
- **Los respaldos que la rotación sacó no se recuperan** con el retroceso del código (R3).

## Pendientes de esta evidencia

- `[consola]` PENDIENTE_DESARROLLADOR: todo lo marcado arriba (secciones 0 a 5).
- `PENDIENTE_DESARROLLADOR`: la fecha vigente de «Run until» de la web app (heredado de la 06-01; no consta cuál rige hoy).
- No consta: la hora de las visitas al panel del día 0 hasta que las anotes.
