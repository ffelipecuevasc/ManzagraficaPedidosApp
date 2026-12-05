# Evidencia 06-02 · Orden de mantención diaria (despliegue y día 0)

- **Iteración:** [iteracion-06-02](../iteracion-06-02-orden-de-mantencion-diaria.md) · [bitácora de la fase 2](../../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-02-fase-2.md)
- **Fecha del pedido:** 2026-12-04 (horas de Chile)
- **Pedido por:** Claude Code (Sonnet 5.5)
- **Estado de esta evidencia (2026-12-05):** **completa.** El día 0 (viernes 2026-12-04) con lo que el desarrollador pegó de la consola; la primera visita automática real (2026-12-05) en la sección 5, con la fila de `HistorialBD` del día como evidencia principal. La iteración quedó **`Terminada` el 2026-12-05** (decisión del desarrollador), con la salvedad de la sección 5 (el tiempo de la visita web no consta). ~~Queda `[consola pendiente]` solo lo del 2026-12-05. La iteración sigue `En revisión`.~~ Todas las horas son de Chile, salvo donde se dice UTC.
- **Etiqueta:** `v6.2-mantencion-diaria` (anotada, objeto `9e3d960`) sobre el commit `652f096` [consola]. **Partida y retroceso: `v6.1-fechas-locales`** (`83b7988`) [documento: despliegue.md, sección 5].
- **Quién ejecuta:** todo lo de este archivo lo ejecuta el **desarrollador**. El agente no ejecuta nada en producción (`AGENTS.md`, sección 6).
- **Cambio de esquema:** ninguno (`makemigrations --check --dry-run`: «No changes detected»). Sin `pip` y sin `collectstatic`.
- **Respaldo previo:** **obligatorio** (la purga borra filas de `RegistroEvento` y el respaldo rota los volcados). Va primero y antes del checkout.
- **Criterios que dependen de esta evidencia:** 5 (día 0: orden manual, respaldo manual verificado, primera y segunda visita del panel) y 6 (CPU con hijos y tiempo de pared de la orden en producción) de la iteración; el 8 (primer respaldo automático de un día 1 o 15) no bloquea.

> Este archivo existe solo porque el agente no puede tocar PythonAnywhere ni la base de producción. **Cómo se lee (completado el 2026-12-04):** **Comprobado (consola)** es lo que el desarrollador pegó o informó de una consola (PC o PythonAnywhere) ese día; **[inferido]** es una deducción del agente, por confirmar; **`[consola pendiente]`** es lo que falta (solo la sección 5, del 2026-12-05). Lo que no se informó se escribe «No consta».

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
| 1 | Pruebas en verde | **Comprobado (consola, desarrollador):** 671 pruebas, `OK` (el agente había obtenido lo mismo en local: 671, `OK`, 716 s) |
| 2 | `check --deploy` | **No consta** la salida local (con `SEGURIDAD_PRODUCCION` apagada salen las cinco de siempre, W004, W008, W009, W012 y W016). En el servidor, **solo W005 y W021** (sección 3) |
| 3 | `makemigrations --check --dry-run` | **Comprobado (consola, desarrollador):** sin cambios (el agente: «No changes detected») |
| 4 | Migraciones nuevas | **Ninguna.** `showmigrations` en el servidor: `0001` a `0012`, todas `[X]` (sección 3) |
| 5 | Respaldo verificado | Sección 1 |
| 7 | Etiqueta anotada publicada | Sección 2 (el servidor la trajo con `git fetch origin --tags`; la salida de `ls-remote` no se informó) |

## 1. Respaldo previo (obligatorio)

Sigue `docs/operacion/respaldo.md`, secciones 2 y 3. **Hazlo con `v6.1-fechas-locales` activo, antes del checkout.**

**[PA · Bash]** (define antes `PROYECTO` y `VENV`, `despliegue.md`, sección 0):

```bash
ls -1 "$PROYECTO/backups"
```

→ Lista antes (solo nombres): **No consta** (no se informó la lista previa; el resultado de la rotación está en la sección 4.2).

Genera **un solo** respaldo con el botón «Generar Nuevo Respaldo BD» y descárgalo directo a tu carpeta de respaldos. Después, **[PC · PowerShell 7]**:

```powershell
python scripts\verificar_respaldo.py "<ruta del volcado>"
$LASTEXITCODE
(Get-FileHash "<ruta del volcado>" -Algorithm SHA256).Hash.ToLower()
```

→ Resultado: **Comprobado (consola):** `respaldo_04-12-2026_15-12-24.sql` (generado con el botón), **1.634.826 bytes**, `VÁLIDO` **20 de 20** tablas. Es **anterior al checkout** (15:12 frente a las 15:22) [inferido por las horas del nombre y del checkout]. **No consta:** el SHA-256, `CUMPLE D2` y el código de salida de este respaldo.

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

→ **Comprobado (consola):** etiqueta **anotada** `v6.2-mantencion-diaria` (objeto `9e3d960`) sobre el commit **`652f096`**. Diff contra `v6.1-fechas-locales`: **12 archivos de código, +1.494 −43**; **sin cambios** en `requirements.txt`, migraciones ni estáticos. **No consta:** la lista de los 12 archivos ni la salida de `git ls-remote`.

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

→ **Comprobado (consola):** conteo previo de `nivel=ERROR` en `server.log`: **5** (igual que el 2026-12-03). **No consta:** la salida de `git status --short`, el `git rev-parse` y el `git describe` previos al checkout (se informó el checkout a las **15:22**).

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

→ Esperado: `git describe` responde exactamente `v6.2-mantencion-diaria`; el diff de `requirements.txt`, migraciones y estáticos **vacío**; `migrate --plan` → `No planned migration operations.`; `check --deploy` **solo W005 y W021**. Si falta una de las cuatro, **no hagas el Reload** (el worker sigue con el código anterior y vuelves con el paso 6).

→ **Comprobado (consola), checkout a las 15:22:** `showmigrations pedidos`: **`0001` a `0012`, todas `[X]`**; `migrate --plan`: **sin operaciones** (además mostró `mysql.W002`, de configuración: ver «Hallazgos»); `check --deploy`: **solo W005 y W021**. El diff de `requirements.txt`, migraciones y estáticos salió vacío (sección 2). **No consta** la salida literal de `git describe` tras el checkout.

**Un solo Reload.** **[PA · Panel]** pestaña **Web** → **Reload manzagrafica.pythonanywhere.com**. Anota la hora aproximada del clic. Después, **[PA · Bash]**, con `DESDE_CL` unos minutos **antes** del clic, en hora de Chile y sin `<` ni `>`:

```bash
S=/var/log/manzagrafica.pythonanywhere.com.server.log
DESDE_CL="2026-12-04 00:00:00"
echo "$DESDE_CL" | grep -qE '^[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}$' && echo "DESDE_CL válido"
for f in "$S" "$S".*; do [ -f "$f" ] && zcat -f "$f"; done \
  | awk -v d="$DESDE_CL" '/^20[0-9][0-9]-[0-9][0-9]-[0-9][0-9] [0-9:]+ \*\*\* Starting uWSGI/ && substr($0,1,19) >= d { print substr($0,1,19), "Starting uWSGI" }' \
  | sort
```

(Ajusta la fecha y la hora de `DESDE_CL`; el valor de arriba es solo un ejemplo.) → Esperado: **una sola** línea `Starting uWSGI`; esa hora es la oficial del Reload.

→ **Comprobado (consola):** `Starting uWSGI` a las **15:24:54** (hora oficial del reinicio), **sin trazas**. El desarrollador anotó el Reload a las **15:25** (hora aproximada del clic; por la regla de `despliegue.md`, sección 3.6, vale la de `Starting uWSGI`). `nivel=ERROR` en `server.log`: **5 antes y 5 después**. **No consta** el valor de `DESDE_CL` que se usó ni que el filtro haya devuelto exactamente una línea (se informó un reinicio, sin trazas).

## 4. Día 0 (RDA-021)

**[PA · Bash]**, con el `venv` activo, en el proyecto. Todo en orden; no abras el navegador entre los pasos 1 y 4.

**4.1 Conteo antes.** La orden de limpieza en modo ensayo **solo cuenta**, no borra:

```bash
python manage.py limpiar_historial_bd
```

→ **Comprobado (consola):** **145 filas, 145 días de Chile, 0 sobrantes** (el 2026-12-03 eran 144 filas en 144 días: una fila más, la del nuevo día de Chile). Es el conteo que esperaba el pendiente F3 de la 06-01 (145 filas el 2026-12-04): **cumplido**. No se informó la hora de este conteo.

**4.2 Orden manual con respaldo forzado** (respaldo manual del día 0, RDA-021; el respaldo del paso 1 ya debe estar descargado y verificado, por R3):

```bash
python manage.py mantencion_diaria --forzar-respaldo
ls -1 "$PROYECTO/backups"
grep "mantencion_diaria" "$L" | tail -n 8 | cut -c1-300
```

→ Pega **la salida completa** de la orden: los tres pasos con su tiempo, el `Tiempo total` y la `CPU (con procesos hijos)`. **El tiempo del paso `respaldo` es el dato de producción de D3:** compáralo con el tope de 15 s (`TOPE_VOLCADO_SEGUNDOS`) y con la corrida del 2026-12-04 a las 12:21, 2,359 s [dicho]. Si el paso `respaldo` sale `fallido` por el tope, **detente**: avisa, no repitas la orden. Esperado: `metricas` en `hecho` o `no corresponde hoy` (si la fila de hoy ya existe), `purga` en `hecho` (0 eventos eliminados) y `respaldo` en `hecho` (está forzado), sin `ERROR`.

> **Corrección del 2026-12-04 (hallazgo a):** la orden manual **no escribe en `server.log`**. Ese archivo es la salida de error de la web app; la consola de PythonAnywhere es otro proceso y su registro (`inicio`, `paso …`, `fin`) sale **en la propia consola, por la salida de error**. Por eso los `grep "mantencion_diaria" "$L"` de este paso y de la sección 5 solo encuentran líneas de **visitas al panel**, no de la orden manual. Para guardar el registro de una corrida manual, pega lo que imprime la consola.

→ **Comprobado (consola), 15:30:** `metricas`: **no corresponde hoy** (la fila del día ya existía); `purga`: **0 eventos** en **0,13 s**; `respaldo`: **`respaldo_04-12-2026_15-30-22.sql`** en **2,49 s** (tope de 15 s: unas 6 veces de margen); **tiempo total 2,86 s; CPU 0,07 s**. En Linux la CPU de la orden suma los procesos hijos [código: `_cpu_total`]. Los 2,49 s del respaldo son del mismo orden que la corrida de las 12:21 (2,359 s [dicho]): **dos datos de producción**, ambos muy por debajo del tope de 15 s y del umbral de 5 s. **No consta:** el tiempo del paso `metricas`, que la salida de la orden haya traído `ERROR`, ni la salida completa pegada (solo las cifras).

→ Lista de `backups/` después (**Comprobado (consola)**): **5 respaldos** (**03-12 ×2 y 04-12 ×3**) **y el directorio `tmp`**. **Se perdieron los dos respaldos del 01-12: el riesgo R3 se materializó** (rotación por cantidad, no se toca hasta la 06-03). Los tres del 04-12 son el de las 12:21 (medición), el de las 15:12:24 (previo, sección 1) y el forzado de las 15:30:22 [inferido por los nombres].

**4.3 Verificar el respaldo forzado** (criterio 5 y RDA-021). Descárgalo desde la pestaña **Files** (`backups/<nombre que dijo la orden>`) y, en el PC:

```powershell
python scripts\verificar_respaldo.py "<ruta del volcado>"
$LASTEXITCODE
```

→ **Comprobado (consola):** `respaldo_04-12-2026_15-30-22.sql`, **1.634.952 bytes**, `VÁLIDO` **20 de 20**, código **`0`**, SHA-256 **`8fad0e7e39c002fca323ef79bd4207dbbcc1c152645de52cb5345e429fbcd269`**. **No consta** el texto `CUMPLE D2` (no se informó). Criterio 5 (respaldo manual verificado, RDA-021): **cumplido**.

**4.4 «Estadísticas» de la base no escribe** (superusuario: `/base_datos/estadisticas_bd/`). Antes de abrir el panel:

1. Abre «Estadísticas» **una vez**.
2. **[PA · Bash]** `python manage.py limpiar_historial_bd` → `filas` debe ser **igual** al del paso 4.1.

→ **Comprobado (consola) y dicho:** «Estadísticas» **no escribió** nada. El conteo se informó **una sola vez después de todo el uso del navegador** (4.4 y 4.5 juntos): **145 filas, 5 respaldos y 5 `nivel=ERROR`**, igual que antes de abrir las pantallas (145 filas del 4.1; 5 respaldos del 4.2; 5 errores de la sección 3). **No consta** el conteo separado entre «Estadísticas» y el panel, ni la hora de las visitas.

**4.5 Panel dos veces.** Ábrelo **dos veces** seguidas (anota la hora de cada visita: el 2026-12-03 no constó). Después, **[PA · Bash]**:

```bash
python manage.py limpiar_historial_bd
grep "mantencion_diaria" "$L" | tail -n 8 | cut -c1-300
```

→ `filas` después: **como mucho una más** que en 4.1. Si hoy ya había una fila (visitas anteriores al despliegue), no cambia y **la mantención no corre sola hoy**: la fila del día es la marca de «primera visita» (por eso 4.2 se hace a mano). La **primera visita** de verdad se comprueba mañana (sección 5). Si el panel sí escribió la fila, el registro debe traer **un solo** bloque `inicio … fin` con el `tiempo` y la `CPU`; la segunda visita no agrega nada.

→ **Comprobado (consola) y dicho:** el panel se abrió **dos veces** sin que apareciera **ninguna fila nueva ni ningún respaldo nuevo** (145 filas y 5 respaldos tras las visitas, como antes). Como la fila de hoy ya existía, **la mantención no corrió sola** el día 0: es lo esperado (la fila del día es la marca de «primera visita»). Esas visitas **tampoco dejan líneas de `mantencion_diaria` en `server.log`** [dicho; hallazgo a, esperado por diseño: sin primera visita, no se registra nada]. **No consta:** la hora de las dos visitas. La primera visita real queda para el 2026-12-05 (sección 5).

**4.6 Pantallas y errores.** Abre el listado de pedidos (`/pedidos/lista/`) y el detalle de un pedido (`despliegue.md`, 3.7), sin errores. Cuenta los errores **después** de usar el navegador:

```bash
grep -c "nivel=ERROR" "$L"
grep "nivel=" "$L" | tail -n 20 | cut -c1-200
```

→ Conteo de `nivel=ERROR` (debe ser el de la sección 3: ningún `ERROR` nuevo) y, si hay líneas `nivel=WARNING` de `mantencion_diaria`, solo el tipo y la hora (sin copiar el texto completo).

→ **Comprobado (consola) y dicho:** las pantallas de pedidos, cotizaciones y clientes abren bien [dicho]. `nivel=ERROR`: **5 antes y 5 después** del Reload y del uso del navegador (**ningún `ERROR` nuevo**); `Starting uWSGI` sin trazas. **No consta** que se haya abierto el detalle de un pedido (el procedimiento de `despliegue.md`, 3.7, lo pide) ni si hubo líneas `WARNING`.

### Resultado del día 0

| Punto | Resultado | Origen |
| :---- | :-------- | :----- |
| 4.1 Conteo antes | 145 filas, 145 días de Chile, 0 sobrantes (cierra F3) | Comprobado (consola) |
| 4.2 Orden manual: tiempo de pared y CPU, por paso y total | `metricas` no corresponde hoy; `purga` 0 eventos en 0,13 s; `respaldo` 2,49 s (tope 15 s); total 2,86 s; CPU 0,07 s (15:30) | Comprobado (consola) |
| 4.2 Rotación | 5 respaldos (03-12 ×2, 04-12 ×3) y `tmp`; se perdieron los dos del 01-12 (**R3 materializado**) | Comprobado (consola) |
| 4.3 Respaldo forzado verificado | `respaldo_04-12-2026_15-30-22.sql`, 1.634.952 bytes, `VÁLIDO` 20 de 20, código 0, SHA-256 `8fad0e7e…d269`; no consta `CUMPLE D2` | Comprobado (consola) |
| 4.4 «Estadísticas» sin escritura | Sin escritura; conteo informado una sola vez, después de todo el uso: 145 filas | Comprobado (consola) y dicho |
| 4.5 Panel dos veces | Sin fila ni respaldo nuevos (145 filas, 5 respaldos); la mantención no corrió sola (la fila de hoy ya existía); hora de las visitas: no consta | Comprobado (consola) y dicho |
| 4.6 Pantallas y `nivel=ERROR` | Pedidos, cotizaciones y clientes abren bien; `nivel=ERROR`: 5 antes y 5 después | Dicho y comprobado (consola) |

## 5. Día siguiente: la primera visita automática real (2026-12-05)

Se abre el panel **una vez** al día siguiente y se repite el conteo. La primera visita del día de Chile ejecuta la mantención sola:

```bash
python manage.py limpiar_historial_bd
grep "mantencion_diaria" "$L" | tail -n 8 | cut -c1-300
```

→ Lo que se esperaba: **una fila más** (la del nuevo día) y un bloque `inicio … fin` en `server.log`: `metricas` `hecho`, `purga` `hecho` (0 eventos), `respaldo` `no corresponde hoy` (el corte del 01-12-2026 ya tiene respaldo), el `tiempo` de la visita por debajo de los 5 s del umbral y sin líneas `WARNING`.

> **Corrección del 2026-12-05.** El `grep` sobre `server.log` **no sirvió como prueba**: los logs de PythonAnywhere no son una prueba fiable de que la mantención corrió (ver los datos de abajo). La prueba principal es **la fila de `HistorialBD` del día y su hora**, que solo crea la mantención. Lo que la sección decía de que «la primera visita llega por la web y su registro sí va a `server.log`» **no se pudo comprobar**.

### Resultado (2026-12-05; datos de la consola y de los archivos de log entregados por el desarrollador)

**Verificado** = comprobado en la base, en la consola o en un archivo de log que el desarrollador entregó. **Inferido** = deducción, por confirmar. Sin direcciones IP ni cadenas de consulta: solo rutas y horas.

| Dato | Resultado | Origen |
| :--- | :-------- | :----- |
| Antes de la visita | **145 filas**, 5 respaldos, 5 `nivel=ERROR`. Sin tareas programadas: la pestaña **Tasks** está vacía | Verificado (consola); lo de Tasks, dicho |
| Después de la visita | **146 filas, 146 días de Chile, 0 sobrantes**; **los mismos 5 respaldos** (el corte del día 1 ya tenía respaldo: no correspondía respaldar); **5** `nivel=ERROR` | Verificado (consola) |
| Segunda visita | **No creó otra fila** | Verificado (consola) |
| Hora de la fila del día | Se creó el **2026-12-05 a las 16:17:24 UTC (13:17:24, hora de Chile)** | Verificado en la base |
| Quién crea esa fila | El único código que la crea es la mantención (`pedidos/mantencion.py`, paso `metricas`, que llama a `registrar_metricas_diarias`); la única otra escritura es la de las pruebas, y el panel de administración no registra el modelo | Verificado leyendo el código |
| Hora que anotó el desarrollador | 13:19 y 13:20 (las dos visitas). La diferencia de unos 2 minutos con las 13:17:24 se atribuye a la anotación | Dicho; la atribución es **inferida** |
| Log de accesos | A las 16:18:55 UTC (13:18:55 de Chile) hay un `GET /pedidos/lista/` con el panel (`/`) como referer: coherente con una visita previa al panel | Verificado en el log de accesos; la coherencia es **inferida** |
| Líneas de `mantencion_diaria` en los logs | **Ninguna**, en `server.log`, `error.log` ni `access.log` (rotados incluidos) | Verificado (archivos entregados) |
| Control de los logs | El respaldo del botón del 2026-12-04 a las 15:12 (hora de Chile) **existe como archivo**, pero ni esa petición ni el mensaje «Respaldo antiguo eliminado» de su rotación aparecen en el log de accesos, en `error.log` ni en `server.log` | Verificado (archivos entregados) |
| Qué se concluye del control | Los logs de la consola de PythonAnywhere están **incompletos o van atrasados**: que falte una línea no prueba que algo no ocurrió | **Inferido** |
| Tiempo de la mantención en la web | **No consta.** La única medición del tiempo de la mantención es la de la orden manual del día 0: **2,86 s** (el umbral de 5 s es informativo: solo deja un `WARNING`) | No consta; orden manual: verificado (sección 4.2) |

**Criterio no cumplido: «línea con tiempo y CPU de la visita web».** No se vio, en ningún log, el bloque `inicio … fin` con el `tiempo` y la `CPU` de la visita al panel. No se puede afirmar ni negar que se escribió: no hay evidencia fiable en ninguno de los dos sentidos. **Salvedad del cierre:** el tiempo de la primera visita web no está medido en producción; solo el de la orden manual.

**Hallazgo (b)** (la línea «fin» duplicada de la orden manual): sin evidencia nueva; **sigue abierto**.

**Cierre (decisión del desarrollador, 2026-12-05, dicha por él en el chat):** la 06-02 queda **`Terminada`** con la fila de `HistorialBD` del día como evidencia principal, porque los logs de PythonAnywhere no son confiables como prueba. Lo que prueba la fila: la mantención se ejecutó en la primera visita del día de Chile (146 filas, una por día), no se repitió en la segunda visita y no creó ningún respaldo ese día (los mismos 5). Lo que **no** prueba: el tiempo de esa visita, ni que la purga y el chequeo del respaldo hayan corrido. Esos dos pasos no dejan huella visible ese día: el respaldo no correspondía (el corte del día 1 ya estaba cubierto) y la purga no tenía nada que borrar (se esperan 0 eventos purgables hasta ~2027-10-25 [inferido]). Los cubren las pruebas automatizadas y la corrida manual del día 0.

**Primer respaldo automático de un día 1 o 15:** el próximo es el **2026-12-15** [inferido por calendario]: la primera visita al panel de ese día (o la primera posterior) genera el respaldo y deja el evento `respaldo_generado` sin usuario en la pantalla de registros. Sin plazo y **sin bloquear el cierre** (criterio 8, RDA-021). Resultado: `PENDIENTE_DESARROLLADOR`

## Hallazgos del día 0 (2026-12-04)

Ninguno bloquea; se abren en el [registro de pendientes](../../../00_producto/registro-pendientes.md) (sección 3).

- **(a) La orden manual no deja líneas en `server.log`** (última línea de `Starting uWSGI`: 15:24:54, anterior a la corrida de las 15:30) [consola, dicho]. Tampoco las visitas al panel con fila del día ya existente. **Lo segundo es por diseño** (sin primera visita, `mantencion_si_corresponde` no ejecuta ni registra nada) [código]. **Lo primero se explica** porque `server.log` es la salida de error de la web app y la consola es otro proceso: su registro sale por la salida de error de la propia consola [inferido; `settings.LOGGING` manda todo a `stderr`]. Consecuencia: la corrida manual solo queda como lo que se pegue de la consola, y la documentación (`mantencion-diaria.md`) decía lo contrario (corregida el 2026-12-04). Si se quisiera un registro durable de la orden manual, **hace falta una decisión** (RDA-026 dice «`server.log`»; RDA-008 cierra el inventario de eventos).
- **(b) «`fin; tiempo 2.86 s`» salió dos veces** en la corrida forzada [dicho]. En el código hay una sola llamada a `logger.info(...)` con esa línea [código] y las pruebas esperan exactamente una por ejecución (`test_deja_inicio_un_resultado_por_paso_con_su_tiempo_y_fin`). Causas posibles, sin confirmar [inferido]: un manejador duplicado en el proceso de la consola (entonces también se duplicarían `inicio` y `paso …`), o que se hayan leído juntas la línea del registro (`fin; tiempo …`) y la salida estándar de la orden (`Tiempo total: …`). Para distinguirlas hace falta la salida completa de la consola. `PENDIENTE_DESARROLLADOR`.
- **(c) `tmp` en `backups/`** tiene fecha del 19-11 [dicho], de un procedimiento de subida anterior [inferido por la fecha: la restauración de la 04-04 subió el archivo a `backups/tmp/`]. No afecta a la mantención: `hay_respaldo_desde` ignora lo que no es un `respaldo_….sql` (probado en `MarcaDelCorteTests`) y la rotación solo cuenta archivos `.sql`.
- **`mysql.W002` en `migrate --plan`:** **no es nuevo ni viene de v6.2.** Aparece desde la 00-05 y consta en la 00-07 y en los despliegues de `v5.1`, `v5.2` y `v14.5` (`despliegue.md`, sección 5); es el `sql_mode` de producción sin modo estricto, decidido en la 00-03 (AUD-02-020: esperada, no se silencia). Sin acción.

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

- ~~`[consola pendiente]` (2026-12-05, sección 5): la primera visita automática real~~ **Hecha el 2026-12-05** (sección 5): 146 filas, 5 respaldos y 5 `ERROR`; la fila del día es la prueba. **Criterio no cumplido:** la línea con el tiempo y la CPU de la visita web (ningún log de PythonAnywhere la muestra, y esos logs no son fiables). La 06-02 pasó a `Terminada` el 2026-12-05 por decisión del desarrollador, con esa salvedad.
- `PENDIENTE_DESARROLLADOR`: el **primer respaldo automático** de un día 1 o 15 (próximo, 2026-12-15); no bloquea el cierre (criterio 8, RDA-021).
- `PENDIENTE_DESARROLLADOR`: la salida completa de la consola de la corrida de las 15:30 (hallazgo b) y la decisión sobre el registro de la orden manual (hallazgo a).
- `PENDIENTE_DESARROLLADOR`: la fecha vigente de «Run until» de la web app (heredado de la 06-01; no consta cuál rige hoy).
- No consta: la hora de las visitas al panel del día 0, `CUMPLE D2` de los dos respaldos, el SHA-256 del respaldo previo, la lista de los 12 archivos del diff y la salida de `ls-remote`.
