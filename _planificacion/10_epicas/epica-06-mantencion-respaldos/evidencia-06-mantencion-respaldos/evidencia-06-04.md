# Evidencia 06-04 · Rediseño del módulo de base de datos

- **Fecha del pedido:** 2026-12-06
- **Pedido por:** Claude Code (Sonnet 5.5), al cerrar el trabajo local de la iteración (tandas 1 a 3; commits `bd278b4`, `a4cbfa3` y `0a33eea`)
- **Criterios que dependen de esta evidencia:** el **umbral de tiempo** de la medición del disco dentro de la petición (D7, `PENDIENTE_DESARROLLADOR`); el costo del disco en la petición; la coincidencia de «último respaldo», «última mantención» y «origen» con el servidor; **el SHA-256 de la descarga** (D3 y D5); la corrida de `contar_duplicados` en producción; `migrate --plan` sin operaciones; el conteo de superusuarios (R1); y, sin bloquear el cierre, la primera mantención automática de un día 1 o 15 y la recalibración de la base fija. Etiqueta propuesta **`v6.4-modulo-bd`** (la crea el desarrollador); retroceso **`v6.3-gestion-disco`**.
- **Estado (2026-12-06, noche):** **respondida por el desarrollador, con huecos.** Respondidos los pasos 1 a 4 y 7 a 10 y el chequeo final, con lo que el desarrollador informó; los pasos 5 y 6 y varios datos sueltos **no se informaron** y se marcan «No informado». El paso 11 queda ~~**pendiente para el 2026-12-15** y no bloquea el cierre~~ **(actualizado el 2026-12-15: respondido, con un hueco; ver el paso 11)**. ~~**pedida, sin respuestas.** Ningún paso de este archivo se ha ejecutado en producción.~~
- **Origen de las respuestas:** todo lo de producción es **[dicho]** por el desarrollador (un resumen en el chat, no las salidas completas de la consola); el agente no ejecutó nada en producción. **[medido por el agente]** es solo lo que el agente comprobó en local con comandos de solo lectura de `git` (etiqueta, objeto y diferencias). **[derivado]** es una cuenta del agente sobre esos datos. **«No informado»** quiere decir que el dato no venía en el resumen, **no** que el paso no se haya hecho. **(Agregado el 2026-12-15, paso 11)** **[consola del desarrollador, 2026-12-15]** son las salidas que pegó; **[captura del desarrollador, 2026-12-15]**, las pantallas de producción que adjuntó; **[log]**, las líneas del log de PythonAnywhere que pegó, siempre **complementarias** (RDA-026).

> Este archivo existe solo porque el agente no puede obtener estos datos por su cuenta. Responde solo lo que se pide. **Sin IP ni datos de clientes:** solo tamaños, conteos, tiempos y nombres de respaldo (que son fechas). Los **números de pedido** de `contar_duplicados --ids` se quedan en tu consola: no los pegues aquí.

## Qué intentó el agente

| Dato | Qué intentó en local | Por qué se necesita producción |
| :--- | :------------------- | :----------------------------- |
| Tiempo de la petición de «Estadísticas» (umbral de D7) | Las pruebas no miden tiempo (frágil). En el servidor de pruebas (8001), la medición del disco duró de 0,000 a 0,001 s sobre una carpeta ficticia de pocos archivos: **no dice nada de producción** [medido en la tanda 2] | Solo el desarrollador ve la pestaña Red contra el servidor real, con `media/` real y un solo worker |
| Coincidencia de pantalla y servidor (disco, último respaldo, última mantención, origen) | Pruebas A1 a A17 y C1 a C3 con carpetas temporales y datos de factoría; revisión con Playwright contra la base inventada; revisión del desarrollador con la réplica (146 filas de `HistorialBD`): «sin observaciones» [dicho] | `backups/` y la base de producción: el agente no los abre (`AGENTS.md`, sección 6) y la réplica no trae los respaldos ni `media/` de producción |
| SHA-256 y tiempo de una descarga real | La prueba C4 compara los bytes entregados con los del archivo en una carpeta temporal | El volcado real pesa ≈ 1,6 MB y pasa por la red hacia el PC del desarrollador |
| `contar_duplicados` en producción | 21 pruebas con datos sintéticos; la réplica la corrió el desarrollador (abajo) | La tabla de producción es más grande y la CPU de la consola cuenta contra los 100 s diarios |
| Superusuarios, base fija, `migrate --plan`, primera mantención del día 15 | Nada: dependen del servidor y del calendario | Solo el desarrollador ve el servidor |

## Lo que ya se midió en local (contexto, no se pide de nuevo)

| Dato | Valor | Origen |
| :--- | :---- | :----- |
| Suite completa | **875 pruebas, `OK` (2 omitidas)**: 751 de la línea base + 21 + 50 + 53 nuevas | [medido por el agente, 2026-12-06]; la misma cifra la informó el desarrollador |
| Consultas propias | `estadisticas_bd` 5 → **1**; `respaldar_bd` 4 → **5**; `dashboard` sin cambio (3) | [medido por el agente, pruebas A16, C13 y A17] |
| `contar_duplicados` en la **réplica** | **1.080** pedidos revisados; **1** grupo de 2 pedidos, diferencia máxima de hasta 5 s, mismo resumen y mismo valor, mes 2026-10; consulta de **0,106 s**; 10 corridas completas de **0,845 a 1,022 s** (mediana ≈ 0,91 s) | [consola del desarrollador, 2026-12-06]. **No consta** si ese grupo es el que originó AUD-04-001 (la fecha de carga de la réplica es «No informado») |
| Revisión visual (Playwright, 360 y 1280 px, claro y oscuro) y con datos de la réplica | Sin observaciones; contraste nominal calculado (el más justo: cabecera de la lista en claro, 4,55:1) | [medido por el agente] y [dicho por el desarrollador] |
| Umbral de tiempo de la medición | ~~**Abierto.**~~ **Fijado el 2026-12-06 en 1,0 s** por el desarrollador [dicho], tras las cinco aperturas del paso 3. Era la propuesta del agente (la mitad del tope de 2,0 s y casi tres veces la peor corrida de consola, 0,363 s) | D7, [documento: iteración] |

## Cómo usar este archivo

**Orden.** Los pasos 1 a 10 son del **día 0** (el día del despliegue, en este orden). El paso 11 es del **2026-12-15** [inferido por calendario: el siguiente día 15] y **no bloquea el cierre**. **(Hecho el 2026-12-15.)**

**Terminales** (como en `despliegue.md`, sección 0):

| Marca | Terminal |
| :---- | :------- |
| **[PC · PowerShell 7]** | `pwsh` en tu computador, en la raíz del repositorio, con el `.venv` activo |
| **[PA · Bash]** | Consola Bash de PythonAnywhere |
| **[PA · Panel]** | Panel web de PythonAnywhere (pestañas Web, Files) |
| **[Navegador]** | El navegador, con sesión de superusuario, en `https://manzagrafica.pythonanywhere.com` |

**Al abrir cada consola Bash**, define las variables (se pierden al cerrarla):

**[PA · Bash]**

```bash
PROYECTO="/home/manzagrafica/ManzagraficaPedidosApp"
VENV="/home/manzagrafica/ManzagraficaPedidosApp/venv"
test -f "$PROYECTO/manage.py" && test -x "$VENV/bin/python" && echo "PROYECTO y VENV correctos"
cd "$PROYECTO"
source "$VENV/bin/activate"
```

Esperado: `PROYECTO y VENV correctos`.

**Reglas que valen en todos los pasos**

- En la consola del servidor solo se ejecutan `git fetch origin --tags` y `git checkout <etiqueta>`. **Nunca** `git pull`, `merge`, `rebase`, `reset` ni el checkout de una rama. El prompt debe decir `(HEAD detached at <etiqueta>)`.
- **Cada respaldo nuevo empuja el cajón 1** (los 5 más recientes). Los pasos 1 y 7 generan respaldos: lee antes el reparto del paso 1 y baja los que quieras conservar.
- La consola Bash consume tus 100 s diarios de CPU. Anota el consumo al final del día 0 (paso «Chequeo final»).
- **Los logs de PythonAnywhere no son prueba fiable** (RDA-026, actualización del 2026-12-05): sirven para diagnosticar, nunca para concluir que algo no ocurrió. Las pruebas de este archivo son la pantalla, la consola, los archivos y la base.
- Anota solo tamaños, conteos, tiempos, nombres de respaldo y tipos de error con su hora. Nunca nombres, teléfonos, correos ni montos de clientes.

---

## Qué necesito del desarrollador

### Paso 1 · Respaldo previo de rutina, descargado y verificado

- **Para qué:** protocolo de `respaldo.md` (secciones 2 y 3) antes de cada despliegue. Esta iteración no escribe en la base ni borra archivos: el respaldo es de rutina, no por riesgo de datos. **Recuerda que el respaldo nuevo empuja el cajón 1.**
- **Cómo obtenerlo.**

**[PA · Bash]** El estado de partida y el reparto de la rotación (solo lectura):

```bash
git describe --tags
git rev-parse --short HEAD
git status --short
ls -l backups/
python manage.py medir_disco
ls -1 backups/ | awk -F'[_.-]' '/^respaldo_/ {print $4"-"$3"-"$2"_"$5"-"$6"-"$7, $0}' | sort | cut -d' ' -f2
```

- `git describe --tags` debe responder `v6.3-gestion-disco`; `git status --short`, nada.
- La última orden lista los `respaldo_…` **del más antiguo al más reciente por la fecha del nombre** (no por la de modificación). **Los cinco últimos de esa lista son el cajón 1**; el primero de esos cinco es el que un respaldo nuevo saca del cajón 1. Si quieres conservarlo y ningún corte lo protege (`medir_disco`, «Reparto de backups/»), **bájalo antes** desde la pestaña **Files**.
- `ls -l` muestra la hora en UTC; el nombre lleva la hora de Chile.

**[Navegador]** Abre «Respaldar BD» (`/base_datos/respaldar_bd/`) y pulsa **una sola vez** «Generar Nuevo Respaldo BD». El navegador descarga el `.sql`: guárdalo **directamente** en la carpeta de respaldos (no en `Descargas`; `respaldo.md`, sección 4). Este respaldo lo genera `v6.3`, antes del checkout.

**[PC · PowerShell 7]** Verifícalo:

```powershell
$ruta = "<ruta del volcado descargado>"
python scripts\verificar_respaldo.py $ruta
$LASTEXITCODE
(Get-Item $ruta).Length
(Get-FileHash $ruta -Algorithm SHA256).Hash.ToLower()
```

**[PA · Bash]** Comprueba que el archivo existe en el servidor y cuántos hay:

```bash
ls -l backups/
```

- **Lo esperado:** `VÁLIDO`, código `0`, `20 de 20` tablas y `RESULTADO: CUMPLE D2`; el SHA-256 de la última orden coincide con la línea `SHA-256` del informe.
- **Respuesta:**

| Dato | Valor |
| :--- | :---- |
| Etiqueta y commit en producción antes del despliegue | `v6.3-gestion-disco` (`25bfdee`) [dicho; coincide con el retroceso de `despliegue.md`] |
| Cajón 1 / solo cajón 2 / se borrarían (de `medir_disco`) | No informado. Solo consta que `backups/` **quedó con 6 respaldos** [dicho] (en qué paso, no consta) |
| Archivo que quisiste resguardar (nombre) y si lo bajaste | No informado |
| Nombre del respaldo previo (hora de Chile) | `respaldo_06-12-2026_21-02-20.sql` [dicho] |
| Veredicto, código, tablas, `CUMPLE D2` | `VÁLIDO` [dicho]. Código, tablas y `CUMPLE D2`: no informados |
| Tamaño (bytes) y SHA-256 (12 primeros) | 1.636.192 bytes; SHA-256 `1f517c36…` [dicho] |

### Paso 2 · Etiqueta anotada y despliegue (como `v6.3`: fetch + checkout, nunca pull)

- **Para qué:** desplegar **sobre la etiqueta, no sobre la punta de `main`** (RDA-007), sin migraciones, sin `pip` y **sin `collectstatic`** [inferido: la iteración no toca estáticos ni `requirements.txt`; los diffs de abajo lo comprueban].
- **Cómo hacerlo.**

**[PC · PowerShell 7]** Antes de etiquetar:

```powershell
git status --short
git fetch origin
git status -sb
python manage.py test pedidos
python manage.py makemigrations --check --dry-run
$env:DEBUG = "False"
python manage.py check --deploy
Remove-Item Env:DEBUG
git diff --stat 0a33eea..HEAD -- . ":(exclude)_planificacion" ":(exclude)docs"
```

- `git status --short` vacío y `main` igual a `origin/main` (haz el commit de este cierre documental y `git push origin main` antes).
- Suite: **875 `OK` (skipped=2)**. `makemigrations`: `No changes detected`. `check --deploy` **en local:** ~~lo esperado es solo `W005` y `W021`~~ **(corregido el 2026-12-06, dicho por el desarrollador)** en el PC salen `W004`, `W008`, `W009`, `W012` y `W016`; la causa no se informó (el agente no lee `.env`) y esas advertencias **no cuentan como resultado del despliegue**: **el `check --deploy` que cuenta es el del servidor** (más abajo), que da solo `W005` y `W021`. Si responde `ImproperlyConfigured` por la clave secreta local, usa la variante de `despliegue.md`, sección 2 (`$env:SECRET_KEY` con una clave generada solo para ese comando).
- ~~El último `diff` debe salir **vacío**: entre el último commit de código (`0a33eea`) y `HEAD` solo hay documentos.~~ **(Corregido el 2026-12-06)** Sale con **un solo archivo, `AGENTS.md`** (4 inserciones, 2 eliminaciones): el desarrollador lo actualizó en el commit de la etiqueta (`21de5e8`) con los textos que la 06-04 dejó propuestos. Es un documento, no código de la aplicación [medido por el agente: `git diff --stat 0a33eea v6.4-modulo-bd -- . ":(exclude)_planificacion" ":(exclude)docs"`].

**[PC · PowerShell 7]** Etiqueta (sobre `HEAD`, el commit de este cierre):

```powershell
$hoy = Get-Date -Format "yyyy-MM-dd"
git tag -a v6.4-modulo-bd -m "Iteración 06-04 · desplegada el $hoy"
git push origin v6.4-modulo-bd
git tag -n v6.4-modulo-bd
git ls-remote --tags origin v6.4-modulo-bd
git rev-parse --short v6.4-modulo-bd
```

`ls-remote` devuelve una línea. Si `push` responde `rejected` o `already exists`, no la fuerces: usa el correlativo siguiente.

**[PA · Bash]** Traer la versión (con el respaldo del paso 1 ya descargado y verificado):

```bash
cd "$PROYECTO"
source "$VENV/bin/activate"
git status --short
git rev-parse --short HEAD
git describe --tags
grep -c "nivel=ERROR" /var/log/manzagrafica.pythonanywhere.com.server.log
git fetch origin --tags
git checkout v6.4-modulo-bd
git describe --tags
git diff --stat v6.3-gestion-disco v6.4-modulo-bd -- requirements.txt
git diff --stat v6.3-gestion-disco v6.4-modulo-bd -- pedidos/static
git diff --stat v6.3-gestion-disco v6.4-modulo-bd -- pedidos/migrations
python manage.py migrate --plan
python manage.py check --deploy
```

- `git status --short` vacío; `git describe --tags` antes: `v6.3-gestion-disco`; después: exactamente `v6.4-modulo-bd`.
- Los **tres `diff --stat` deben salir vacíos**: si no, detente (hay `pip`, estáticos o una migración que esta iteración no debería traer).
- `migrate --plan`: **`No planned migration operations.`** (más `mysql.W002`, conocida y anterior: AUD-02-020, 06-05). `check --deploy`: solo `W005` y `W021`.
- El conteo de `nivel=ERROR` de la quinta línea es el **«antes»**: anótalo.

**[PA · Panel]** Pestaña **Web** → **Reload manzagrafica.pythonanywhere.com** (**un solo** Reload). La hora oficial es la de `Starting uWSGI`:

**[PA · Bash]**

```bash
S=/var/log/manzagrafica.pythonanywhere.com.server.log
DESDE_CL="AAAA-MM-DD HH:MM:SS"
echo "$DESDE_CL" | grep -qE '^[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}$' && echo "DESDE_CL válido"
for f in "$S" "$S".*; do [ -f "$f" ] && zcat -f "$f"; done \
  | awk -v d="$DESDE_CL" '/^20[0-9][0-9]-[0-9][0-9]-[0-9][0-9] [0-9:]+ \*\*\* Starting uWSGI/ && substr($0,1,19) >= d { print substr($0,1,19), "Starting uWSGI" }' \
  | sort
```

(`DESDE_CL` en hora de Chile, unos minutos antes del Reload.) **Una sola línea** = un solo reinicio.

**[Navegador]** Ventana privada: acceso, panel (`/`), listado de pedidos y detalle de un pedido cargan sin 400 ni 500.

- **Respuesta:**

| Dato | Valor |
| :--- | :---- |
| Suite en el PC, `makemigrations`, `check --deploy` (PC) | Suite y `makemigrations`: no informados. `check --deploy` en el PC: `W004`, `W008`, `W009`, `W012` y `W016` (no cuenta; ver arriba) [dicho] |
| Etiqueta y commit (`git rev-parse --short`) | `v6.4-modulo-bd`, commit **`21de5e8`**, objeto de la etiqueta **`c5fcd08`** [dicho]. [Medido por el agente en local: la etiqueta es anotada, su objeto es `c5fcd08` y apunta a `21de5e8`; `v6.3-gestion-disco` apunta a `25bfdee`] |
| Los tres `diff --stat` | **Vacíos** (sin cambios en `requirements.txt`, estáticos ni migraciones) [dicho]. [Medido por el agente en local: `git diff --stat v6.3-gestion-disco v6.4-modulo-bd` sobre los tres, salida vacía] |
| `migrate --plan`; advertencias de `check --deploy` | `migrate --plan`: la salida literal no se informó (las migraciones no cambian: diff vacío). `check --deploy` **del servidor**: solo `W005` y `W021` [dicho] |
| `nivel=ERROR` antes | **5** (`OSError: write error`, del 30-11 al 03-12) [dicho] |
| Reinicio efectivo (`Starting uWSGI`, hora de Chile) y número de líneas | **Reload hacia las 21:49** [dicho; hora aproximada]. **No hay línea `Starting uWSGI` que lo confirme:** el desarrollador informa que el log no registra el Reload. El número de Reloads no se informó |
| Pantallas de verificación | **Probado con la pantalla nueva** («Estadísticas BD» y «Respaldar BD», que solo existen en `v6.4`) [dicho]. Panel, listado y detalle de pedido: no informados por separado |

### Paso 3 · Disco: cinco aperturas de «Estadísticas» y comparación con `medir_disco`

- **Para qué:** fijar el **umbral de tiempo** (D7) y comprobar que la pantalla y la orden **coinciden**. Es el único criterio que depende de la petición completa: nunca se midió.
- **Cómo obtenerlo.**

**[Navegador]** Abre «Estadísticas BD» (`/base_datos/estadisticas_bd/`) **cinco veces** (recarga la página; la primera suele ser la más lenta). Con las herramientas del navegador abiertas en la pestaña **Red** (con «Deshabilitar caché»), anota por apertura el **tiempo total de la petición del documento** (la fila `estadisticas_bd/`) y, en la sección «Uso del disco», la línea **«Medido en X s»**, el porcentaje, el nivel y el total medido en MiB. Si algo dice «Medición incompleta», anótalo.

**[PA · Bash]** Justo después de la quinta apertura:

```bash
python manage.py medir_disco
```

- **Lo esperado:** el **porcentaje, el nivel y el «Total medido»** (MiB con un decimal) de la pantalla coinciden con los de la orden. Una diferencia mínima es posible si algún archivo cambió entre una y otra: anótala, no la corrijas.
- **El umbral lo fijas tú** (`PENDIENTE_DESARROLLADOR`). Propuesta: **1,0 s** para la medición («Medido en X s»). Si la medición lo pasa, o sale incompleta de forma repetida, **rige la escalera** de la iteración («El costo del disco en la petición»); cada peldaño es otro cambio y otro despliegue, fuera del día 0.
- **Respuesta:**

| Apertura | Tiempo de la petición (Red) | «Medido en» (pantalla) | ¿Completa? | % y nivel | Total medido (MiB) |
| :------- | :-------------------------- | :--------------------- | :--------- | :-------- | :----------------- |
| 1 (primera) | **656 ms** | dentro de 0,004 a 0,013 s (rango de las cinco; por apertura no informado) | No informado | 40,6 % [dicho; las cinco no se informaron por separado] | No informado (207,6 MiB estimados) |
| 2 | **686 ms** (la más lenta) | ídem | No informado | ídem | ídem |
| 3 | **665 ms** | ídem | No informado | ídem | ídem |
| 4 | **344 ms** | ídem | No informado | ídem | ídem |
| 5 | **287 ms** | ídem | No informado | ídem | ídem |

| Dato | Valor |
| :--- | :---- |
| `medir_disco`: porcentaje, nivel, «Total medido» (MiB y bytes de «Exacto»), «Tiempo de la medición» | **40,6 % estimado (207,6 MiB)** [dicho]. Nivel, bytes de «Exacto» y tiempo de la orden: no informados (el nivel sería «normal» porque 40,6 % está bajo el 70 % [inferido]) |
| ¿Coinciden pantalla y orden? | **No se informó la comparación por separado**: el resumen trae una sola cifra (40,6 %, 207,6 MiB) |
| **Umbral fijado por el desarrollador** (s) y si alguna apertura lo pasó | **1,0 s** [dicho]. **Ninguna apertura lo pasa** [derivado]: la «Medido en» más alta fue 0,013 s y la petición completa más lenta, 686 ms. La primera apertura (656 ms) no fue la más lenta |

### Paso 4 · Recalibrar la base fija

- **Para qué:** regla de la 06-03: si el panel de PythonAnywhere y *(base fija + total medido)* difieren en **más de 2 MiB**, hay una base fija nueva. La 06-03 dejó anotado que la efectiva subió 1,4 MiB en horas (causa no informada); este despliegue cambia código.
- **Cómo obtenerlo.** Todo **en el mismo minuto**. **[PA · Panel]**: anota el **uso de disco** del panel (valor y límite) con fecha y hora. Después:

**[PA · Bash]**

```bash
python manage.py medir_disco
du -sk ~
```

**[PC · PowerShell 7]** Con tus cifras (el panel cuenta en **MiB** aunque rotule «MB»; la base fija vigente es **205.172.438** bytes):

```powershell
$panelMiB = 0.0      # uso del panel, con punto decimal
$exacto = 0          # bytes de «Exacto» en la línea «Total medido» de medir_disco
$baseFija = 205172438
($panelMiB * 1MB - ($exacto + $baseFija)) / 1MB
```

- El resultado es la diferencia en MiB. **Si su valor absoluto pasa de 2**, calcula la base nueva: `[math]::Round($panelMiB * 1MB - $exacto)`. Cambiarla es un cambio de `pedidos/disco.py` y otro despliegue: **no se hace el día 0**; se anota. El panel redondea a un decimal (± 0,05 MiB).
- `du -sk ~` debería coincidir con el panel (V1: la base MySQL no cuenta contra la cuota).
- **Respuesta:**

| Dato | Valor |
| :--- | :---- |
| Panel (valor, límite, fecha y hora) | **210,3 MB** (rotulado «MB», cuenta MiB), **41 %** [dicho]. Límite (512) y fecha y hora: no informados |
| `du -sk ~` (KiB) | **215.328 KiB** [dicho] (= 210,3 MiB [derivado]: coincide con el panel, como el 2026-12-05) |
| «Exacto» de `medir_disco` (bytes) | No informado |
| Diferencia calculada (MiB) y si pasa de 2 | **+2,66 MiB, pasa de 2** [dicho] → **base fija nueva: 207.939.351 B**, calculada con `du` [dicho]. [Derivado: 207.939.351 − 205.172.438 = 2.766.913 B = 2,64 MiB; la diferencia con 2,66 cabe en el redondeo del panel, ± 0,05 MiB.] **No se cambia el día 0:** se anota para el próximo cambio de `pedidos/disco.py` (pendiente b) |

### Paso 5 · Último respaldo: la pantalla coincide con los nombres de `backups/`

- **Para qué:** el «último respaldo» sale **de la fecha del nombre**, no de la de modificación; no cuentan `emergencia_…`, los vacíos ni los nombres ajenos (P1).
- **Cómo obtenerlo.**

**[PA · Bash]**

```bash
ls -l backups/
ls -1 backups/ | awk -F'[_.-]' '/^respaldo_/ {print $4"-"$3"-"$2"_"$5"-"$6"-"$7, $0}' | sort | cut -d' ' -f2 | tail -n 3
find backups -maxdepth 1 -name 'respaldo_*.sql' -size 0
ls -l backups/ | grep -c emergencia_
python manage.py medir_disco
```

- La segunda orden muestra los tres `respaldo_…` más recientes **por la fecha del nombre**; el último es el que debe mostrar la pantalla. La tercera lista los vacíos (la pantalla no los cuenta; lo normal es ninguno). La cuarta cuenta los `emergencia_` (si hay, la pantalla no los toma como «último»).

**[Navegador]** En «Estadísticas BD», sección «Último respaldo»: anota la fecha y hora, la antigüedad, si hay alerta y la línea «Corte vigente». En «Respaldar BD», compara la lista con lo de arriba: el **orden**, la fecha de cada fila (la del nombre) y la columna **«Rotación»** frente al reparto de `medir_disco` («Cajón 1», «Solo cajón 2» y «Se borrarían»).

- **Lo esperado:** el nombre más reciente de la lista = la fecha y hora de la pantalla; «Se borraría en la próxima rotación» marca exactamente los archivos de «Se borrarían» de `medir_disco`.
- **Respuesta:**

| Dato | Valor |
| :--- | :---- |
| Respaldo más reciente por nombre (`ls`) | **No informado** (el paso 5 no vino en el resumen). Solo consta que `backups/` quedó con 6 respaldos [dicho] |
| Fecha y hora, antigüedad y alerta en la pantalla; «Corte vigente» | No informado |
| ¿Hay vacíos o `emergencia_`? (cuántos) | No informado |
| ¿Coincide la lista de «Respaldar BD» con `medir_disco`? (cuáles difieren) | No informado |

### Paso 6 · Última mantención: la pantalla coincide con la base

- **Para qué:** la prueba de que la mantención corre es la **fila de `HistorialBD`** (RDA-026), no los logs.
- **Cómo obtenerlo.**

**[PA · Bash]** (ambas solo leen; ninguna muestra datos de clientes)

```bash
python manage.py limpiar_historial_bd
python manage.py shell -c "from django.utils import timezone; from pedidos.models import HistorialBD; [print(timezone.localtime(f)) for f in HistorialBD.objects.order_by('-fecha_registro').values_list('fecha_registro', flat=True)[:3]]"
python manage.py shell -c "from django.utils import timezone; from pedidos.models import HistorialBD; print(sorted({timezone.localtime(f).date().isoformat() for f in HistorialBD.objects.order_by('-fecha_registro').values_list('fecha_registro', flat=True)[:40]})[-31:])"
```

- La primera (modo ensayo, **solo cuenta**) da `filas`, días de Chile y sobrantes: lo normal es **una fila por día y 0 sobrantes**. La segunda imprime la hora, **en Chile**, de las tres últimas filas. La tercera imprime los últimos días de Chile **con** fila: los que falten entre ellos, dentro de los últimos 30 sin contar hoy, son los «días sin fila».

**[Navegador]** En «Estadísticas BD», sección «Última mantención»: anota la fecha y hora, la antigüedad y «Días sin fila en los últimos 30 días (sin contar hoy)».

- **Lo esperado:** la fecha y hora de la pantalla = la primera línea de la segunda orden (al minuto); «Días sin fila» = los días que faltan en la lista de la tercera. **Un día sin fila no es un fallo:** nadie abrió el panel ese día. La fila prueba que la mantención **empezó**, no que la purga y el respaldo terminaron bien.
- **Respuesta:**

| Dato | Valor |
| :--- | :---- |
| `limpiar_historial_bd`: filas, días de Chile, sobrantes | **No informado** (el paso 6 no vino en el resumen) |
| Hora de las tres últimas filas (Chile) | No informado |
| Pantalla: fecha y hora, antigüedad | No informado |
| Días sin fila: pantalla y cuenta propia | No informado |
| ¿Coinciden? | No informado |

### Paso 7 · Origen: «Mantención diaria» y «Manual»

- **Para qué:** el origen sale del evento `respaldo_generado` (P9): sin usuario es «Mantención diaria»; con usuario, «Manual»; sin evento, «Sin registro de origen».
- **Cómo hacerlo.** **[PA · Bash]** Mira primero el reparto (pasos 1, 3 y 5): **cada respaldo nuevo empuja el cajón 1.** Después, un respaldo forzado:

```bash
python manage.py mantencion_diaria --forzar-respaldo
python manage.py shell -c "from pedidos.models import RegistroEvento as R; print([(str(e.momento), e.usuario_id, e.resumen) for e in R.objects.filter(tipo='respaldo_generado').order_by('-momento')[:4]])"
ls -l backups/
```

**[Navegador]** **Decidido por el desarrollador el 2026-12-06 (D10):** para el origen «Manual» **se reutiliza el respaldo previo del paso 1; no se genera otro con el botón**, para no provocar otra rotación. Abre «Respaldar BD» y lee la columna «Origen» de esa fila y de la del forzado.

- **Esto depende de que el respaldo del paso 1 haya salido del botón web** (el evento `respaldo_generado` lleva entonces el `usuario_id` de quien pulsó). **Si salió por otra vía**, no se puede ver «Manual» sin generar otro, y D10 lo prohíbe: anótalo y **no lo repitas**. Qué dice la pantalla en cada caso [inferido de P9]: con `--forzar-respaldo` o la mantención (sin usuario), «Mantención diaria»; con `mysqldump` a mano desde una consola o subido por **Files** (sin evento), «Sin registro de origen». Como alternativa sin generar nada, mira si el respaldo del botón del día 0 de la 06-03 (usuario 1) sigue en `backups/`: debería leerse «Manual» (si ya lo borró la rotación, no hay con qué).
- **Lo esperado:** el forzado, con `usuario_id` en `None` y «Origen: mantencion_diaria», se lee **«Mantención diaria»**; el del paso 1 (botón), con `usuario_id` de un usuario, **«Manual»**. Los dos de la 06-03 (forzado con usuario `None`, botón con usuario 1) deberían leerse igual mientras sigan en `backups/` [documento: evidencia-06-03, D]. **Límites conocidos** (se dicen en la iteración, P9): «Mantención diaria» incluye también la orden manual y `--forzar-respaldo`; un respaldo de un usuario borrado se leería «Mantención diaria»; un evento purgado o perdido da «Sin registro de origen».
- Verifica con `scripts/verificar_respaldo.py` el respaldo nuevo si lo bajas (protocolo).
- **Respuesta:**

| Dato | Valor |
| :--- | :---- |
| Nombre del respaldo forzado y su evento (`usuario_id`, origen en el resumen) | No informado (si se corrió el forzado, no se informó) |
| Respaldo del paso 1 (reutilizado, D10): ¿salió del botón? Su `usuario_id` | No informado de forma explícita. **Dato posterior (2026-12-15):** el evento `respaldo_generado` de `respaldo_06-12-2026_21-02-20.sql` tiene `usuario_id` **1** y su resumen no trae «Origen: mantencion_diaria»: **salió del botón web** [consola 15-12; derivado] |
| Origen que muestra la pantalla para el forzado y para el del paso 1 | **«El Origen en pantalla coincide con los eventos `respaldo_generado`»** [dicho]. Los valores concretos («Manual», «Mantención diaria», «Sin registro de origen») no se informaron |
| Los de la 06-03: ¿siguen y qué origen muestran? | No informado el 06-12. **Dato posterior:** la captura de «Respaldar BD» del 15-12 los muestra: **05-12 19:08 «Mantención diaria»** y **05-12 19:09 «Manual»**, como se esperaba; el del 06-12 21:02 se lee **«Manual»** [captura 15-12, entregada antes en el chat] |
| Rotación: ¿se borró algo? (nombres) | No informado |

### Paso 8 · Descarga: SHA-256, nombres inválidos, cero escrituras y tiempo

- **Para qué:** D3 y D5. **Es el criterio más delicado** (RDA-002: los volcados traen datos de clientes). **Motivo de retroceso inmediato del bloque C:** cualquier 200 con un nombre que no esté en `backups/`.
- **Cómo hacerlo.**

**[PA · Bash]** **Antes** de descargar: una huella de la carpeta y el conteo de eventos (no cambian si la descarga no escribe):

```bash
ls -l --time-style=full-iso backups/ | sha256sum
python manage.py shell -c "from pedidos.models import RegistroEvento as R; print(R.objects.count())"
ls -1 backups/ | awk -F'[_.-]' '/^respaldo_/ {print $4"-"$3"-"$2"_"$5"-"$6"-"$7, $0}' | sort | cut -d' ' -f2 | head -n 5
```

(La última lista los `respaldo_…` más antiguos por nombre; elige **el más antiguo del cajón 2**, el que dice «Protegido por el corte del …» en «Respaldar BD».)

**[Navegador]** En «Respaldar BD», pulsa **«Descargar»** en esa fila. Guarda el archivo **directamente** en la carpeta de respaldos (no en `Descargas`). En la pestaña **Red**, anota el **tiempo** de la descarga y los bytes. Con **un solo worker**, una descarga lenta retiene la aplicación mientras dura.

**[PA · Bash]** **Después** de descargar (con nadie más usando la aplicación):

```bash
sha256sum backups/<nombre del respaldo descargado>
ls -l --time-style=full-iso backups/ | sha256sum
python manage.py shell -c "from pedidos.models import RegistroEvento as R; print(R.objects.count())"
```

**[PC · PowerShell 7]**

```powershell
$ruta = "<ruta del archivo descargado>"
(Get-FileHash $ruta -Algorithm SHA256).Hash.ToLower()
(Get-Item $ruta).Length
python scripts\verificar_respaldo.py $ruta
$LASTEXITCODE
```

- **Lo esperado:** el SHA-256 del servidor (`sha256sum`) **es igual** al del PC; `VÁLIDO`, código `0`; la huella de `ls -l` y el conteo de eventos **no cambiaron** con la descarga (la descarga no escribe).

**[Navegador]** Nombres inválidos, **con la sesión iniciada** (cada uno debe dar **404**, la misma página de error):

```text
https://manzagrafica.pythonanywhere.com/base_datos/respaldar_bd/descargar/respaldo_31-02-2026_10-00-00.sql/
https://manzagrafica.pythonanywhere.com/base_datos/respaldar_bd/descargar/medicion_01-12-2026_10-00-00.sql/
https://manzagrafica.pythonanywhere.com/base_datos/respaldar_bd/descargar/respaldo_01-01-2026_00-00-01.sql/
```

(El tercero tiene forma válida pero no existe.) Después, en una **ventana privada, sin sesión**, abre una descarga válida: debe llevarte al acceso (302), **sin entregar el archivo**.

**[PA · Bash]** Si existe un `emergencia_…sql` (solo existe si alguien restauró; **no generes uno a propósito**: exige restaurar la base):

```bash
ls -l backups/ | grep emergencia_
sha256sum backups/<nombre del emergencia_>
```

Si existe, bájalo desde «Respaldar BD» (fila con la etiqueta «Emergencia») y compara su SHA-256 igual que el otro.

- **Respuesta:**

| Dato | Valor |
| :--- | :---- |
| Archivo descargado (nombre) y bytes | `respaldo_03-12-2026_20-44-38.sql`, **1.635.979 bytes** [dicho] |
| SHA-256 en el servidor y en el PC (12 primeros) y si coinciden | **`1e7eefda…`, igual en el servidor y en el PC** [dicho]. **Contraste con un documento:** el nombre, el tamaño y el comienzo del SHA-256 coinciden con los que `despliegue.md` (fila de `v6.1`) registra para ese archivo el 2026-12-03 (`1e7eefdaf058…5677`, 1.635.979 bytes) [derivado]: el archivo no cambió en tres días |
| `verificar_respaldo.py`: veredicto y código | `VÁLIDO` [dicho]. Código: no informado |
| Huella de `ls -l` y conteo de eventos, antes y después (¿iguales?) | **No informado.** Que la descarga no escribe está probado en local (C4), no medido en producción |
| Tiempo de la descarga (Red) | **NO MEDIDO** [dicho] (pendiente g) |
| Los tres nombres inválidos: ¿404 los tres? | **Sí, 404 los tres** [dicho] |
| Sin sesión: ¿redirige al acceso? | **Sí, redirige al acceso** [dicho] |
| `emergencia_…`: ¿existe? SHA-256 en servidor y PC | No informado |

### Paso 9 · Superusuarios

- **Para qué:** el riesgo 4 de la iteración: **cualquier sesión de superusuario puede bajar todos los volcados**, incluidos los antiguos. No consta cuántos hay.
- **Cómo obtenerlo.** **[PA · Bash]** (un número, sin nombres):

```bash
python manage.py shell -c "from django.contrib.auth import get_user_model as g; U = g().objects; print('superusuarios:', U.filter(is_superuser=True).count(), 'activos:', U.filter(is_active=True).count())"
```

- **Respuesta:**

| Dato | Valor |
| :--- | :---- |
| Superusuarios / usuarios activos | **1** superusuario [dicho]. Usuarios activos: no informado |

### Paso 10 · Duplicados históricos en producción (solo lectura)

- **Para qué:** responder «¿hubo duplicados en días anteriores?» (AUD-04-001) con conteos, y medir el costo en la consola. **Solo cuenta, nunca borra** (D2). **El conteo es un piso:** los duplicados que el cliente ya borró no aparecen.
- **Cómo obtenerlo.** **[PA · Bash]**

```bash
python manage.py contar_duplicados
time python manage.py contar_duplicados > /dev/null
time python manage.py contar_duplicados > /dev/null
time python manage.py contar_duplicados > /dev/null
```

- La primera muestra los conteos (lo único que se pega). Las otras tres dan `real`, `user` y `sys` (la CPU es `user` + `sys`; cuenta contra tus 100 s diarios). **No hay umbral para esta orden y no lo inventé.**
- `--ids` (opcional, **solo en tu consola, sin redirigir a un archivo**): `python manage.py contar_duplicados --ids` lista los números de pedido y la fecha de cada grupo, sin nombres. **No los pegues aquí**: el cliente confirma caso por caso antes de borrar cualquier cosa.
- **Para comparar** (réplica, [consola del desarrollador]): 1.080 pedidos; 1 grupo de 2; diferencia ≤ 5 s; mismo resumen y mismo valor; mes 2026-10; consulta de 0,106 s.
- **Respuesta:**

| Dato | Valor |
| :--- | :---- |
| Pedidos revisados | **1.090** [dicho] |
| Grupos · pedidos en grupos · sobrantes | **1** grupo · 2 pedidos · 1 sobrante [derivado de «1 grupo de 2»] |
| De 2 · de 3 o más | 1 · 0 [dicho] |
| Hasta 5 s · más de 5 y hasta 60 s | 1 · 0 (diferencia **≤ 5 s**) [dicho] |
| Sin ítems · mismo resumen · mismo valor | No informado |
| Por mes de Chile | No informado |
| «Tiempo de la consulta» (de la primera corrida) | **0,082 s** [dicho] |
| `real`, `user`, `sys` de las tres corridas | No informado |

**Después del conteo (dicho por el desarrollador).** Con la autorización del cliente, el desarrollador **borró un pedido del grupo**, fuera de la aplicación y de esta iteración (la orden solo cuenta, D2). Quedan **1.089** pedidos y **un conteo nuevo da 0 grupos**. **El conteo es un piso:** lo que el cliente borró antes no aparece, y este grupo ya no se puede volver a ver. **No se anotan números de pedido** (se quedan en la consola del desarrollador).

### Chequeo final (al terminar todo el uso del navegador del día 0)

**[PA · Bash]**

```bash
L=/var/log/manzagrafica.pythonanywhere.com.server.log
TZ=America/Santiago date "+%F %T (hora de Chile)"
grep -c "nivel=ERROR" $L
grep "nivel=" $L | tail -n 20 | cut -c1-200
python manage.py limpiar_historial_bd
ls -l backups/
```

- El conteo de `nivel=ERROR` **no debe subir** respecto del «antes» del paso 2. Si hay errores nuevos, copia **solo el tipo y la hora**. `limpiar_historial_bd` (ensayo) debe seguir en **0 sobrantes**.
- Anota la **CPU usada** del día en el panel de PythonAnywhere (de los 100 s diarios de consolas y tareas).
- **Respuesta:**

| Dato | Valor |
| :--- | :---- |
| `nivel=ERROR` después (y tipos y horas de los nuevos, si hay) | **5**, igual que antes: los mismos `OSError: write error` del 30-11 al 03-12; ninguno nuevo [dicho]. Es un dato complementario: los logs no son prueba fiable (RDA-026) |
| `limpiar_historial_bd`: filas, días, sobrantes | No informado |
| CPU del día (s de 100) | **13,64 s** de 100 [dicho] (el 2026-12-05 fueron 13,19 s [documento: `despliegue.md`, fila de `v6.3`]) |

### Paso 11 · Primera mantención automática de un día 1 o 15 (2026-12-15; no bloquea el cierre)

- **Para qué:** es el pendiente no bloqueante de la 06-02 y de la 06-03. Con `v6.4` desplegada, **la pantalla lo muestra sin logs**: la hora de la fila de `HistorialBD` y un respaldo con origen «Mantención diaria».
- **Cómo hacerlo.** **Antes** de abrir nada ese día (si alguien abrió el panel antes, esa fue la primera visita; anótalo):

**[PA · Bash]**

```bash
ls -l backups/
python manage.py shell -c "from django.utils import timezone; from pedidos.models import HistorialBD; [print(timezone.localtime(f)) for f in HistorialBD.objects.order_by('-fecha_registro').values_list('fecha_registro', flat=True)[:3]]"
```

**[Navegador]** Abre el panel (`/`) **una vez** (esa visita **ejecuta la mantención y el respaldo del corte**: el único worker queda ocupado). En la pestaña **Red**, anota el **tiempo total** de esa petición. Después abre «Estadísticas BD» y «Respaldar BD».

**[PA · Bash]** **Después:**

```bash
ls -l backups/
python manage.py shell -c "from django.utils import timezone; from pedidos.models import HistorialBD; [print(timezone.localtime(f)) for f in HistorialBD.objects.order_by('-fecha_registro').values_list('fecha_registro', flat=True)[:3]]"
python manage.py shell -c "from pedidos.models import RegistroEvento as R; print([(str(e.momento), e.usuario_id, e.resumen) for e in R.objects.filter(tipo='respaldo_generado').order_by('-momento')[:2]])"
grep "mantencion_diaria" /var/log/manzagrafica.pythonanywhere.com.server.log | cut -c1-200
```

- **Lo esperado:** un respaldo `respaldo_15-12-2026_…sql` nuevo; una fila nueva de `HistorialBD` con la hora de la visita; en la pantalla, «Última mantención» con esa hora, «Corte vigente: 15-12-2026 · con respaldo» y el respaldo nuevo con origen **«Mantención diaria»**; el evento más reciente con `usuario_id` en `None`. La última orden (los logs) **es complementaria y puede no mostrar nada**: no concluyas nada de su ausencia.
- **Riesgo conocido:** el 2026-12-05 el volcado tardó 5,14 s y la primera visita con respaldo **podría pasar el umbral de 5 s** (`WARNING`, no es un error) [documento: evidencia-06-03, E]; el tope del volcado es de 15 s.
- ~~**Estado (2026-12-06): pendiente para el 2026-12-15. No bloquea el cierre.** Se llena ese día; nada de abajo se ha respondido.~~ **Estado (2026-12-15): respondido, con un hueco: el tiempo de la petición del panel no se midió.** No bloqueaba el cierre y no lo cambia.
- **Qué se hizo distinto de lo pedido** [dicho por el desarrollador]: **no ejecutó los comandos «antes»** (`ls -l backups/` y las tres últimas filas de `HistorialBD`) **ni abrió la pestaña Red**: lo olvidó. Los comandos «después» se corrieron hacia las **10:52** de Chile [derivado: el prompt de la consola marca 13:52 UTC], unos 40 minutos después de la mantención (10:12:55). De la orden de las tres filas de `HistorialBD` solo quedó pegada **una línea** (la última, `2026-12-07 16:55:44.271944-03:00`); `ls -l backups/` «después» no se pegó.
- **Qué mide el umbral** [código: `ejecutar_mantencion`, `pedidos/mantencion.py`]: los 5 s se comparan con el tiempo de la **mantención** (`resultado.segundos`), no con el de la petición completa. El `WARNING` se puede juzgar, por tanto, sin la pestaña Red; el tiempo de la petición sigue siendo un dato aparte.
- **Respuesta:**

| Dato | Valor |
| :--- | :---- |
| ¿Fue la primera visita del día? Hora (Chile) | **Sí, hacia las 10:12:55** [derivado]. La mantención empezó a esa hora [log: `inicio (día de Chile 2026-12-15)`] y **fue la que hizo el respaldo del corte**: si otra hubiera corrido antes ese día, habría respaldado ella y esta habría dicho «no corresponde hoy» (como el 06-12, el 07-12 y el 14-12 en el mismo log). Es una deducción: los comandos «antes» no se ejecutaron y el log es complementario |
| Tiempo total de la petición del panel (Red) | **NO MEDIDO** [dicho: olvido]. **Dato del servidor que no lo reemplaza** [log]: la mantención tardó **3,45 s** (10:12:55 a 10:12:59); métricas 0,23 s, purga 0,05 s y el resto, ≈ 3,17 s, el respaldo [derivado: 3,45 − 0,23 − 0,05]; CPU **0,11 s** «con procesos hijos». La petición completa dura **al menos** esos 3,45 s más el armado del panel [inferido: la mantención corre dentro de la petición]. No se puede repetir: la segunda visita del día no ejecuta la mantención |
| Respaldo nuevo (nombre) y origen en la pantalla | **`respaldo_15-12-2026_10-12-56.sql`**, 15-12-2026 10:12, **1,6 MiB**; origen **«Mantención diaria»**; rotación **«Cajón 1 · Protegido por el corte del 15-12-2026»** [captura de «Respaldar BD»]. El log lo confirma: `paso respaldo: hecho (respaldo_15-12-2026_10-12-56.sql (corte del 1…` (la línea quedó cortada a 200 caracteres). Tamaño exacto en bytes: no informado (falta el `ls -l` «después») |
| Fila nueva de `HistorialBD` (hora) y evento (`usuario_id`) | **Fila:** «Última mantención» **15-12-2026 10:12**, «Hoy» [captura de «Estadísticas BD»]; el log marca `paso metricas: hecho (fila creada)` a las 10:12:56. Que sea la **única** del día no se comprobó con la salida de consola (solo quedó pegada la tercera línea, la del 07-12 16:55:44, que coincide con la fila creada ese día en el log [derivado]). **Evento** `respaldo_generado`: **2026-12-15 13:12:59 UTC (= 10:12:59 Chile), `usuario_id` `None`**, resumen «Origen: mantencion_diaria · Respaldo respaldo_15-12-2026_10-12-56.sql generado» [consola]. El evento anterior es el del respaldo del paso 1: 2026-12-07 00:02:25 UTC (= 06-12 21:02:25 Chile), `usuario_id` **1** |
| `WARNING` por umbral o tope, si salió | **Ninguno** [log y código]. La mantención duró 3,45 s, bajo el umbral de 5 s; el código solo avisa si pasa de 5 s, y ese aviso empezaría con «mantencion_diaria:», así que el `grep` de la consola lo habría mostrado. Que no salga en el log no prueba nada por sí solo (RDA-026), pero **la duración de 3,45 s lo descarta** [derivado]. El tope de 15 s tampoco se alcanzó: el volcado terminó y dejó archivo |

**Otros datos de la misma observación** (no los pedía el paso; son lo que mostró la pantalla y la consola):

| Dato | Valor |
| :--- | :---- |
| Versión en producción ese día | El prompt de la consola dice `(HEAD detached at v6.4-modulo-bd)` [consola]: producción seguía en `v6.4-modulo-bd`, antes del despliegue de la 07-01 |
| «Estadísticas BD»: último respaldo y última mantención | Último respaldo **15-12-2026 10:12**, «Hoy»; **«Corte vigente: 15-12-2026 · con respaldo»**. Última mantención **15-12-2026 10:12**, «Hoy». Días sin fila en los últimos 30 (sin contar hoy): **13 de 30** [captura] |
| Uso del disco | **40,6 %, «Normal»**; 207,7 MiB de 512,0 MiB (el día 0: 207,6 MiB estimados, 40,6 %). Respaldos 9,4 MiB (de ellas, referencias 0,7 MiB); imágenes 2,6 MiB; total medido 12,0 MiB; **«Medido en 0,014 s»**, muy bajo el umbral de 1,0 s [captura] |
| Base fija | La pantalla muestra **195,7 MiB**, que equivale a la base vigente de 205.172.438 B [derivado: 195,7 × 1.048.576 ≈ 205,2 millones]. **La recalibración del paso 4 sigue sin aplicarse** (base nueva calculada: 207.939.351 B), como estaba previsto |
| Tamaño de la base y filas | Base **2,48 MiB**; crecimiento del mes **+0,07 MiB (+2,9 %)**. Filas, cifras del 15-12-2026: pedidos **1.124** (+73 en el mes), clientes **930** (+58), cotizaciones **36** (+3), productos **62** (+2) [captura] |

- **Lectura contra «Lo esperado»:** respaldo nuevo `respaldo_15-12-2026_…sql` **sí**; fila nueva con la hora de la visita **sí** (10:12 en pantalla); «Última mantención» con esa hora, «Corte vigente: 15-12-2026 · con respaldo» y origen «Mantención diaria» **sí**; evento con `usuario_id` en `None` **sí**. **Cumple todo lo esperado, salvo la medición de la petición en la pestaña Red.**

---

## Qué criterios cierra cada paso

| Paso | Criterio de la iteración | Resultado (2026-12-06; el paso 11, 2026-12-15) |
| :--- | :----------------------- | :--------------------- |
| 2 | `migrate --plan` sin operaciones; sin migración; un solo reinicio | **Sin migración** (diff vacío, dicho y medido en local). `migrate --plan` literal y número de Reloads: no informados; el reinicio no se pudo confirmar por el log |
| 3 | Costo del disco en la petición medido el día 0 contra el umbral que fija el desarrollador; la pantalla y `medir_disco` coinciden | **Cumplido el costo:** cinco aperturas de 287 a 686 ms, «Medido en» ≤ 0,013 s, umbral 1,0 s. **La coincidencia pantalla–orden no se informó por separado** |
| 4 | Recalibración de la base fija (no bloquea el cierre si la diferencia no pasa de 2 MiB) | **Pasa de 2 MiB (+2,66):** base nueva 207.939.351 B, **sin aplicar** (próximo cambio de `disco.py`) |
| 5, 6, 7 | «Último respaldo», «última mantención» y «origen» coinciden con el servidor | **Origen: coincide con los eventos** [dicho]. **Pasos 5 y 6: no informados** |
| 8 | **SHA-256 de la descarga igual en servidor y PC**; los nombres inválidos dan 404; la descarga no escribe | **SHA-256 igual; tres 404; sin sesión redirige.** «No escribe»: probado en local, no informado en producción. Tiempo de descarga **no medido** |
| 9 | Riesgo 4: número de superusuarios | **1** |
| 10 | Duplicados corridos en producción, solo en conteos | **Hecho:** 1.090 pedidos, 1 grupo de 2, 0,082 s. Tiempo de CPU (`real`, `user`, `sys`) no informado |
| 11 | Primera mantención automática (no bloquea el cierre) | ~~**Pendiente 2026-12-15**~~ **Hecho el 2026-12-15, con un hueco:** respaldo `respaldo_15-12-2026_10-12-56.sql`, origen «Mantención diaria»; fila creada 10:12:56; evento con `usuario_id` `None`; mantención de **3,45 s** (bajo el umbral de 5 s), sin `WARNING`. **Tiempo de la petición (Red): no medido** |

## Lo que no se pudo verificar

- **Todo lo de producción es [dicho]:** el agente no ejecuta nada en PythonAnywhere, no abre `backups/` y no lee `.env` (`AGENTS.md`, sección 6); lo único que comprobó él es lo de `git` en local (etiqueta, objeto y diferencias).
- ~~**El tiempo de la petición de «Estadísticas»** con `media/` real y un solo worker: nunca se midió (paso 3).~~ **Medido el 2026-12-06** [dicho]: 287 a 686 ms en cinco aperturas.
- ~~**El SHA-256 y el tiempo de una descarga real** (paso 8)~~ **El SHA-256 se comparó** [dicho]. **El tiempo de la descarga sigue sin medirse.** Siguen sin verse las **cabeceras de seguridad que emite hoy producción** (HSTS, `X-Frame-Options`; el registro dice que no constaban el 2026-11-27). La descarga lleva `Cache-Control: no-store` y `application/octet-stream` [probado en local].
- **No informados el 2026-12-06 (no significa que no se hicieran):** los pasos 5 y 6 completos (último respaldo, última mantención y días sin fila, con `limpiar_historial_bd`); el reparto de la rotación del paso 1 y si el respaldo previo salió del botón web (de eso depende leer «Manual», D10); si se corrió el respaldo forzado del paso 7 y qué origen mostró cada fila; la coincidencia entre la pantalla y `medir_disco` en el paso 3; la huella de `ls -l` y el conteo de eventos antes y después de la descarga; si existe un `emergencia_`; `real`, `user` y `sys` de `contar_duplicados`; la suite y `makemigrations` en el PC; la salida literal de `migrate --plan`; y el conteo de `limpiar_historial_bd` del chequeo final.
- **Paso 11 (2026-12-15), lo que no se pudo verificar:** el tiempo de la petición del panel (pestaña Red, no medido); el «antes» (`ls -l backups/` y las tres últimas filas de `HistorialBD`), que no se ejecutó; que la fila del 15-12 sea la **única** del día (solo quedó pegada una de las tres líneas); el tamaño exacto del respaldo en bytes y el `ls -l` «después». Que fue la primera mantención del día se **deduce** del log y del mecanismo (ver la tabla del paso 11), no de una salida «antes». Los datos de producción siguen siendo [dicho] o [captura]; el agente no ejecutó nada en PythonAnywhere.
- **El reinicio no se confirmó por el log:** el log no registra el Reload (pendiente e); se probó con la pantalla nueva.
- **La prueba del enlace simbólico con nombre válido (C8)** está **omitida en Windows** (crear enlaces exige privilegios); se ejecuta donde el sistema lo permite. En producción (Linux) **no se ha corrido**. Mitigación: `listar_respaldos` descarta los enlaces simbólicos, así que la segunda guarda los rechaza [código].
- **Si el grupo de duplicados de la réplica o el de producción es el caso documentado del 2026-10-27 (AUD-04-001).** El desarrollador informa dos casos de doble envío, del **13-10 y del 27-10** [dicho; el año no se dijo, y el caso documentado es del 2026-10-27]; la relación entre esos dos y el grupo que encontró el conteo no consta (la fecha de carga de la réplica es «No informado»; el mes del grupo de producción no se informó).
- **El contraste renderizado** de las pantallas (solo el nominal, calculado).