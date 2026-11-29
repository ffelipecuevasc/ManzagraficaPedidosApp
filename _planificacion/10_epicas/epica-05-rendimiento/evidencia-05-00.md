# Evidencia 05-00 · Medición inicial del servidor

- **Fecha del pedido:** 2026-11-28
- **Pedido por:** Claude Code (Sonnet 5.5), para que el desarrollador la complete y el agente la consolide en [bitacora-05-00-produccion](../../99_bitacora/epica-05-rendimiento/bitacora-05-00-produccion.md) (todavía no existe: se crea al responder).
- **Iteración:** [05-00](iteracion-05-00-medicion-inicial-del-servidor.md). **No hay despliegue ni etiqueta.** Versión estable vigente en producción: `v14.4-fecha-entrega`.
- **Criterios que dependen de esta evidencia:** 1, 3, 4, 5 y 6 de la iteración (y el 2, en la parte E).
- **Estado (2026-11-28):** **Pendiente.** Todas las partes esperan al desarrollador. Ninguna cifra de este archivo se ha medido.

> Este archivo existe porque el agente no puede acceder a PythonAnywhere ni a los registros del servidor, y porque no se puede reproducir en local lo que ahí ocurre (`_planificacion/README.md`, 5.5). Responde solo lo que se pide.
>
> **Reglas de privacidad (AUD-04-003 y `AGENTS.md`, 7.4):** nada de nombres, teléfonos, correos, RUT ni montos; **ninguna IP; ninguna cadena de consulta** (lo que va después de `?` en una dirección: ahí quedan los nombres y teléfonos buscados). Solo conteos, horas, códigos, tiempos y rutas con `N` en lugar de cada número. **Nunca pegues una línea cruda del registro.** La única excepción son las muestras de A2, que salen ya recortadas por el filtro `limpiar` y que debes mirar antes de pegar.
>
> **Orden:** A → B (con esto se fijan las tres vistas) → C y D. La parte E es de tu PC. **Haz A y B antes de C y D:** la muestra de A2 puede obligar a corregir los comandos de C y D, y yo los ajusto antes de que los corras.
>
> **Terminales** (`docs/operacion/despliegue.md`, sección 0): **[PA · Bash]** consola Bash de PythonAnywhere; **[PC · PowerShell 7]** en la raíz del repositorio con `.venv` activo; **[PA · Panel]**.
>
> **Horas:** `access.log` está en **UTC**; `server.log`, en **hora de Chile** (en noviembre, Chile = UTC−3; en invierno, UTC−4). Convierte con cuidado al cruzar.
>
> **Rótulos:** **[consola]** salida informada por el desarrollador; **[dicho]** dicho por el desarrollador, sin salida; **[inferido]** conclusión del agente, no comprobada. Lo no informado queda como «No informado».
>
> **CPU:** la cuota de las consolas es de 100 s diarios. Los recorridos de los registros son livianos (unas 96 peticiones por día en el panel el 2026-10-20 [doc]); la 00-01 gastó de 3 a 5 s. Anota el uso del Dashboard antes y después (parte F). Si el día va justo, hazlo al siguiente.
>
> **Todos los comandos son de solo lectura.** No modifican archivos, no escriben en `/var/log`, no recargan la aplicación ni tocan la base de datos.

## Qué intentó el agente

| Dato | Qué intentó en local | Por qué se necesita producción |
| :--- | :------------------- | :----------------------------- |
| Peticiones por ruta, 499 y tiempo de respuesta reales | Nada: no hay `access.log` en el repositorio ni en la réplica | Los registros están solo en PythonAnywhere (`despliegue.md`, sección 0) |
| Desconexiones (`Broken pipe`, `SIGPIPE`) por ruta | Nada: no hay `server.log` local con tráfico real | Ídem; además la línea real de `Broken pipe` no consta en ningún documento |
| Costo de una recarga con arranques ya registrados | Nada: los reinicios reales solo constan en `server.log` | Ídem |
| Consultas por pantalla | **Sí**, en la iteración: el script del alcance D (modo fábrica, en local) | La parte E (réplica) la corres tú: usa una cuenta real |
| Formato de la línea de `access.log` y de `server.log` | No se inventa: se pide una muestra recortada (A2) | El formato **no está documentado**; solo consta que `response-time` existe (`evidencia-03-05.md:607`) |

## Decisiones que fijan estos pasos

| Tema | Decisión | Dónde se aplica |
| :--- | :------- | :-------------- |
| Premisa | Se mide por ruta; no se afirma que sea el listado (D1) | C |
| Tres vistas | Propuesta: panel, listado de pedidos y trabajo semanal; **las fija el conteo de la parte B** (D2) | B |
| Pantallas | Las tres y cinco complementarias: ocho en total (D3) | B, C, E |
| Recarga | Con los `Starting uWSGI` ya registrados; **no se recarga** (D6) | D |
| Sin despliegue | No hay etiqueta, respaldo previo ni retroceso (D7) | — |

## Punto de partida

| Dato | Valor | Origen |
| :--- | :---- | :----- |
| Versión en producción | `v14.4-fecha-entrega` (`5e174a7`) | [doc] 14-05 |
| Línea base de desconexiones | 39 `Broken pipe` en 89 días (2026-07-23 a 2026-10-20); 152 `SIGPIPE`; 0 `write error` | [doc] `linea-base-produccion.md:150-155` |
| Tasa posterior | 0,69 `Broken pipe` por día y 2,1 `SIGPIPE` por día (2026-10-24 a 2026-11-18) | [doc] `evidencia-00-06.md:299-300` |
| Cifra de recarga de referencia | 2 recargas del 2026-10-27 (502 unos 10 s; primera respuesta de 5,6 a 9 s) | [doc] `auditoria-tecnica.md:212` y `:215` |
| Réplica | Volcado del 2026-11-27, 19 tablas, migraciones hasta `0012` | [doc] `replica-local.md:239` |

## Parte A · Registros disponibles y formato

Una sola vez, en **[PA · Bash]**:

```bash
D=manzagrafica.pythonanywhere.com; L=/var/log
limpiar() { sed -E 's/[0-9]{1,3}(\.[0-9]{1,3}){3}/<IP>/g; s/\?[^ "]*/?<recortado>/g'; }
```

`limpiar` cambia cualquier dirección IPv4 por `<IP>` y todo lo que va después de un `?` por `?<recortado>`. **No cubre IPv6 ni nombres dentro de una ruta:** mira lo que pegues.

### A1. Archivos y ventana

```bash
ls -l --time-style=long-iso $L/$D.access.log* $L/$D.server.log* | awk '{print $5, $6, $7, $8}'
```

Imprime tamaño, fecha, hora y nombre de cada archivo (los rotados y comprimidos también).

| Archivo | Bytes | Fecha y hora de modificación |
| :------ | :---- | :--------------------------- |
| *(una fila por archivo)* | | |

### A2. Muestra recortada del formato

```bash
zcat -f $L/$D.access.log* | grep -m1 'GET /pedidos/lista/' | limpiar
zcat -f $L/$D.access.log* | grep -m1 'response-time' | limpiar
zcat -f $L/$D.access.log* | grep -m1 '" 499 ' | limpiar
zcat -f $L/$D.server.log* | grep -m2 'Broken pipe' | limpiar
zcat -f $L/$D.server.log* | grep -m2 'SIGPIPE' | limpiar
zcat -f $L/$D.server.log* | grep -m1 'Starting uWSGI' | limpiar
```

Si un comando no imprime nada, anótalo («sin líneas»). Antes de pegar, revisa que no quede ninguna IP (incluida IPv6), nombre, teléfono ni dirección con datos. Si algo sobra, reemplázalo a mano por `<recortado>`.

| Línea | Muestra recortada |
| :---- | :---------------- |
| `access.log`, listado de pedidos | |
| `access.log`, con `response-time` | |
| `access.log`, un 499 | |
| `server.log`, `Broken pipe` (1.ª) | |
| `server.log`, `Broken pipe` (2.ª) | |
| `server.log`, `SIGPIPE` (1.ª) | |
| `server.log`, `SIGPIPE` (2.ª) | |
| `server.log`, `Starting uWSGI` | |

**Qué se decide con esta muestra:** (a) dónde queda el código y la ruta en la línea de `access.log`, (b) si `response-time` está al final y en qué unidad, (c) **si la línea de `Broken pipe` de `server.log` trae la ruta** (`GET /...`); si no la trae, C3 no sirve y se cruza por el segundo (C1 y C2), (d) con qué prefijo empiezan las líneas de `server.log`. Con eso corrijo los comandos de C y D antes de que los corras.

### A3. Cobertura de `response-time`

```bash
zcat -f $L/$D.access.log* | awk '/"(GET|POST|HEAD) /{n++} /response-time=/{r++} END{printf "peticiones=%d con_response_time=%d\n", n, r}'
```

| Peticiones | Con `response-time` |
| :--------- | :------------------ |
| | |

### A4. Días con registro

```bash
zcat -f $L/$D.access.log* | grep -oE '\[[0-9]{2}/[A-Za-z]{3}/[0-9]{4}' | sort | uniq -c
zcat -f $L/$D.server.log* | grep -oE '^20[0-9]{2}-[0-9]{2}-[0-9]{2}' | sort | uniq -c
```

Cada línea es «cantidad de líneas, día». No se pegan las líneas, solo el conteo.

| Registro | Primera fecha | Última fecha | Días con líneas | Líneas totales (suma) |
| :------- | :------------ | :----------- | :-------------- | :-------------------- |
| `access.log` | | | | |
| `server.log` | | | | |

## Parte B · Peticiones por ruta (fija las tres vistas)

**[PA · Bash]**. El patrón de extracción (`"(GET|POST) ruta" código`) es el que ya se usó en la 03-05 (parte D3) y entregó resultados. La normalización cambia cada número de la ruta por `N` y descarta lo que viene después de `?`. Si la muestra de A2 lo desmiente, lo corrijo antes de que lo corras.

### B1. Rutas más pedidas

Una sola tubería, sin archivos temporales. Imprime las 80 rutas más pedidas y, por separado (por la salida de errores, así el orden no lo mezcla), la línea `TOTAL` con las peticiones consideradas.

```bash
zcat -f $L/$D.access.log* \
 | sed -nE 's/.*"(GET|POST|HEAD) ([^ ?]*)[^"]*" ([0-9]{3}) .*/\1 \2 \3/p' \
 | sed -E 's#/[0-9]+(/|$)#/N\1#g' \
 | grep -vE '^[A-Z]+ /(static|media)/|favicon|robots.txt' \
 | awk '{k=$1" "$2; t[k]++; n++; if($3==499) c[k]++; if($3>=500) e[k]++} END{printf "TOTAL %d\n", n > "/dev/stderr"; for(k in t) printf "%6d %5d %5d %s\n", t[k], c[k]+0, e[k]+0, k}' \
 | sort -rn | head -n 81
```

Columnas: **total de peticiones**, **499**, **5xx**, método y ruta.

| # | Total | 499 | 5xx | Método y ruta (normalizada) |
| :- | ----: | --: | --: | :-------------------------- |
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |
| … | | | | *(hasta 80 filas)* |

El total de peticiones consideradas (`TOTAL`): ______.

### B2. Las ocho pantallas en ese conteo

Rellénala **a partir de B1** (si una no aparece entre las 80, anótala como «fuera de las 80», no como 0). Los 499 y 5xx por pantalla, con su total, son el denominador de la parte C.

| Pantalla | Método y ruta normalizada | Total | 499 | 5xx |
| :------- | :------------------------ | ----: | --: | --: |
| Panel (propuesta 1.ª) | `GET /` | | | |
| Listado de pedidos (propuesta 2.ª) | `GET /pedidos/lista/` | | | |
| Trabajo semanal (propuesta 3.ª) | `GET /pedidos/trabajo-semanal/` | | | |
| Estadísticas de pagos | `GET /pagos/estadisticas/` | | | |
| Detalle de pedido | `GET /N/` | | | |
| Detalle de pago | `GET /pagos/detalle/N/` | | | |
| Formulario de pago | `GET /pagos/ingresar/` y `GET /pagos/ingresar/N/` (suma) | | | |
| Admin, lista de pedidos | `GET …/pedidos/pedido/` | | | |

### B3. Decisión de las tres vistas (la llenan el desarrollador y el agente)

| Pregunta | Respuesta |
| :------- | :-------- |
| ¿Las tres rutas más pedidas **entre las pantallas de la lista** coinciden con la propuesta (panel, listado, trabajo semanal)? | |
| Si no coinciden: ¿cuáles son las tres que se fijan? (D2: decide el desarrollador) | |
| ¿Hay una ruta mucho más pedida que no está en la lista de ocho? (se anota; **no** entra sin decisión) | |
| Fecha de la decisión | |

## Parte C · Desconexiones por ruta y tiempo de respuesta

**[PA · Bash]**. Con la parte A resuelta y los comandos confirmados.

### C1. 499 con hora y ruta (`access.log`, UTC)

```bash
zcat -f $L/$D.access.log* \
 | sed -nE 's/.*\[([0-9]{2}\/[A-Za-z]{3}\/[0-9]{4}:[0-9:]{8}) [^]]*\] "(GET|POST|HEAD) ([^ ?]*)[^"]*" 499 .*/\1 \2 \3/p' \
 | sed -E 's#/[0-9]+(/|$)#/N\1#g' | head -n 300
```

Cada línea: hora **UTC**, método y ruta con `N`. Sin IP ni cadena de consulta. Anota cuántas líneas salieron y pega las primeras 300.

| Hora (UTC) | Método y ruta |
| :--------- | :------------ |
| *(una fila por 499; o «sin 499»)* | |

### C2. `Broken pipe` y `SIGPIPE` por día (`server.log`, hora de Chile)

```bash
zcat -f $L/$D.server.log* | awk '/^20[0-9][0-9]-[0-9][0-9]-[0-9][0-9] / && /Broken pipe|SIGPIPE|write error/ { d=substr($0,1,10); k[d]=1; if (/Broken pipe/) b[d]++; if (/SIGPIPE/) s[d]++; if (/write error/) w[d]++ } END { for (d in k) printf "%s broken_pipe=%d sigpipe=%d write_error=%d\n", d, b[d]+0, s[d]+0, w[d]+0 }' | sort
```

Cuenta por **fecha de cada línea** (el método de la 00-06, `linea-base-produccion.md:146`), no por archivo.

| Día (Chile) | `Broken pipe` | `SIGPIPE` | `write error` |
| :---------- | ------------: | --------: | ------------: |
| *(una fila por día con líneas)* | | | |
| **Total de la ventana** | | | |

### C2b. Hora de cada desconexión (para cruzar con C1 por el segundo)

```bash
zcat -f $L/$D.server.log* | awk '/^20[0-9][0-9]-[0-9][0-9]-[0-9][0-9] / && /Broken pipe|SIGPIPE/ { print substr($0,1,19) }' | head -n 400
```

Imprime solo la fecha y la hora (Chile) de cada línea. Yo convierto a UTC (+3 h en horario de verano, +4 en invierno) y cruzo con C1.

| Hora (Chile) |
| :----------- |
| *(una por línea; hasta 400)* |

### C3. Desconexiones por ruta, **solo si la muestra A2 mostró la ruta** en la línea de `Broken pipe`

```bash
zcat -f $L/$D.server.log* | grep -E 'Broken pipe|SIGPIPE' | grep -oE '(GET|POST|HEAD) /[^ ?]*' | sed -E 's#/[0-9]+(/|$)#/N\1#g' | sort | uniq -c | sort -rn
```

Si A2 no mostró la ruta, **no lo corras**: anota «no aplica».

| Cantidad | Método y ruta |
| -------: | :------------ |
| | |

### C4. `response-time` por ruta (`access.log`)

```bash
rt() {
  zcat -f $L/$D.access.log* \
   | grep -E "\"GET $1(\?[^ ]*)? HTTP" \
   | grep -oE 'response-time=[0-9.]+' | cut -d= -f2 | sort -n \
   | awk -v r="$1" '{a[NR]=$1} END{ if (NR==0) { printf "%s sin_datos\n", r } else { i=int(NR*0.95); if (i<NR*0.95) i++; if (i<1) i=1; printf "%s n=%d mediana=%s p95=%s max=%s\n", r, NR, a[int((NR+1)/2)], a[i], a[NR] } }'
}
rt /
rt /pedidos/lista/
rt /pedidos/trabajo-semanal/
rt /pagos/estadisticas/
rt '/[0-9]+/'
rt '/pagos/detalle/[0-9]+/'
rt '/pagos/ingresar/([0-9]+/)?'
rt '/[^ ?]*/pedidos/pedido/'
```

La unidad se supone en **segundos** (`evidencia-03-05.md:606`: «si todas salen mayores de 2, no lo está; anótalo»). Si A2 muestra otra unidad, dímelo antes. Si cambiaron las tres vistas en B3, agrega o quita una línea `rt`.

| Pantalla | Respuestas (n) | Mediana | p95 | Máximo |
| :------- | -------------: | ------: | --: | -----: |
| Panel `/` | | | | |
| Listado de pedidos | | | | |
| Trabajo semanal | | | | |
| Estadísticas de pagos | | | | |
| Detalle de pedido | | | | |
| Detalle de pago | | | | |
| Formulario de pago | | | | |
| Admin, lista de pedidos | | | | |

### C5. Respuestas de más de 2 s (con hora y ruta)

Es el criterio de tiempos de la 03-05 (decisión del 2026-11-06), con el patrón que ya se usó (`evidencia-03-05.md:598`). Ahora para **todas** las rutas.

```bash
zcat -f $L/$D.access.log* | awk '{ if (match($0,/response-time=[0-9.]+/)) { rt=substr($0,RSTART+14,RLENGTH-14)+0; if (rt>2) { match($0,/\[[^ ]+/); t=substr($0,RSTART+1,RLENGTH-1); match($0,/"(GET|POST|HEAD) [^ ?]*/); q=substr($0,RSTART+1,RLENGTH-1); match($0,/" [0-9][0-9][0-9] /); c=substr($0,RSTART+2,3); printf "mayor_de_2s %s %s %s %s\n", t, q, c, rt } } }' | sed -E 's#/[0-9]+(/|$)#/N\1#g' | head -n 300
```

| Hora (UTC) | Método y ruta | Código | Segundos |
| :--------- | :------------ | :----- | -------: |
| *(una fila por respuesta; o «ninguna»)* | | | |

Yo separo después las que caen en los 60 s posteriores a un arranque (parte D) de las que no.

## Parte D · Arranques ya registrados (costo de una recarga)

**No recargues la aplicación.** Esta parte solo lee los arranques que ya están en `server.log`.

### D1. Arranques y clics de recarga (`server.log`, hora de Chile)

El patrón de `Starting uWSGI` está **probado** (`despliegue.md:255-262`, 2026-11-04). El de `received message 0 from emperor` consta en `despliegue.md:247` (marca el clic de **Reload**; va unos segundos antes del arranque) y su prefijo no está probado.

```bash
S=$L/$D.server.log
for f in "$S" "$S".*; do [ -f "$f" ] && zcat -f "$f"; done \
 | awk '/^20[0-9][0-9]-[0-9][0-9]-[0-9][0-9] [0-9:]+ \*\*\* Starting uWSGI/ { print substr($0,1,19), "arranque" } /^20[0-9][0-9]-[0-9][0-9]-[0-9][0-9] / && /received message 0 from emperor/ { print substr($0,1,19), "clic_de_recarga" }' \
 | sort
```

Solo imprime la fecha, la hora y una etiqueta fija; nunca la línea del registro.

| Fecha y hora (Chile) | Etiqueta |
| :------------------- | :------- |
| *(una fila por línea)* | |
| **Arranques en total** | |
| **…de ellos, precedidos por un `clic_de_recarga` (recarga o despliegue)** | |
| **…sin clic previo (hibernación u otro reinicio)** | |

La clasificación («precedido por un clic en los segundos anteriores») la hago yo al consolidar; no hace falta que la hagas tú.

### D2. Primeras respuestas tras cada arranque (`access.log`, UTC)

Para cada arranque de D1, imprime las **primeras 8 líneas** de `access.log` en los **5 minutos** siguientes: hora UTC, método y ruta con `N`, código y `response-time`. Sin IP ni cadena de consulta. Convierte la hora de Chile a UTC con la zona `America/Santiago` (maneja el horario de verano) y no depende de que recuerdes el desfase.

```bash
export LC_ALL=C
ARR=$(for f in "$S" "$S".*; do [ -f "$f" ] && zcat -f "$f"; done \
 | awk '/^20[0-9][0-9]-[0-9][0-9]-[0-9][0-9] [0-9:]+ \*\*\* Starting uWSGI/ { print substr($0,1,10), substr($0,12,8) }' | sort)
echo "$ARR" | while read -r fa ha; do
  t=$(TZ=America/Santiago date -d "$fa $ha" +%s)
  alt=$(for k in 0 1 2 3 4; do date -u -d "@$((t+60*k))" +'%d/%b/%Y:%H:%M'; done | paste -sd'|')
  echo "== arranque $fa $ha (Chile)"
  zcat -f $L/$D.access.log* | grep -E "\[($alt):" \
   | awk '{ h=""; q=""; c=""; r="-"; if (match($0,/\[[0-9][0-9]\/[A-Za-z][a-z][a-z]\/[0-9]+:[0-9:]+/)) h=substr($0,RSTART+1,RLENGTH-1); if (match($0,/"(GET|POST|HEAD) [^ ?]*/)) q=substr($0,RSTART+1,RLENGTH-1); if (match($0,/" [0-9][0-9][0-9] /)) c=substr($0,RSTART+2,3); if (match($0,/response-time=[0-9.]+/)) r=substr($0,RSTART+14,RLENGTH-14); print h, q, c, r }' \
   | sed -E 's#/[0-9]+(/|$)#/N\1#g' | head -n 8
done
```

No escribe ningún archivo: la lista de horas de arranque queda en la variable `ARR` de esa consola. Si un arranque no tiene líneas en los 5 minutos siguientes (nadie usó el sitio), sale solo la línea `== arranque …`.

| Arranque (Chile) | Primeras respuestas (hora UTC, método y ruta, código, `response-time`) |
| :--------------- | :--------------------------------------------------------------------- |
| *(un bloque por arranque)* | |

### D3. Respuestas 502 (`access.log`, UTC)

```bash
zcat -f $L/$D.access.log* | grep -E '" 502 ' \
 | awk '{ h=""; q=""; if (match($0,/\[[0-9][0-9]\/[A-Za-z][a-z][a-z]\/[0-9]+:[0-9:]+/)) h=substr($0,RSTART+1,RLENGTH-1); if (match($0,/"(GET|POST|HEAD) [^ ?]*/)) q=substr($0,RSTART+1,RLENGTH-1); print h, q }' \
 | sed -E 's#/[0-9]+(/|$)#/N\1#g' | head -n 300
```

| Hora (UTC) | Método y ruta |
| :--------- | :------------ |
| *(una fila por 502; o «ninguno»)* | |

## Parte E · Tu PC: consultas en la réplica

**Todavía no hay comando.** El script `scripts/diagnostico/consultas_por_pagina.py` lo escribe la ejecución de la 05-00 (paso 5); al terminarlo dejo aquí el comando exacto. Será de este estilo, **solo con la réplica** (el script se niega con otra base):

```powershell
$env:DB_NAME = "manzagrafica_replica"
python scripts/diagnostico/consultas_por_pagina.py --replica
Remove-Item Env:DB_NAME
```

*(La opción y el nombre exactos los fija el script; esto es una forma esperada, no un comando probado.)* Usa una cuenta activa de la réplica (con `force_login`; no pide ni imprime la contraseña) y un par de pedidos y pagos cualquiera, **sin imprimirlos**. Lo único que pega es la tabla de abajo.

| Pantalla | Volumen (filas de la página, deudores…) | Consultas, 1.ª llamada | Consultas, 2.ª llamada | `SELECT` / `INSERT` / `UPDATE` (2.ª) | Tiempo (mediana y máximo de 10, sin la primera) |
| :------- | :-------------------------------------- | ---------------------: | ---------------------: | :----------------------------------- | :---------------------------------------------- |
| Panel `/` | | | | | |
| Listado de pedidos | | | | | |
| Trabajo semanal | | | | | |
| Estadísticas de pagos (peor caso y mejor caso) | | | | | |
| Detalle de pedido | | | | | |
| Detalle de pago | | | | | |
| Formulario de pago | | | | | |
| Admin, lista de pedidos (solo si la cuenta es de superusuario) | | | | | |

Notas que se anotan, no se infieren: nº de deudores de la réplica; si el panel hizo su escritura del día en la 1.ª llamada; si el admin no se pudo medir y por qué.

## Parte F · CPU de las consolas

Como en la 00-01 (`linea-base-produccion.md:140`), en **[PA · Panel]**, Dashboard:

| Momento | CPU de las consolas (cuota 100 s) |
| :------ | :-------------------------------- |
| Antes de las partes A a D | |
| Después de las partes A a D | |

## Lo que no se pudo verificar (de partida)

- **El formato de las líneas de `access.log` y de `server.log`.** No consta en ningún documento; se pide en A2. Los patrones de B y de C se parten de los que ya funcionaron en la 03-05 y en `despliegue.md`, pero ninguno está probado contra el archivo real de **esta** ventana.
- **La cobertura de `response-time`** (A3) y su unidad.
- **Si la línea de `Broken pipe` trae la ruta** (A2).
- **La ventana de registros** que conserva PythonAnywhere (A1 y A4).
- **Las cifras de consultas de las ocho pantallas** son estimaciones del agente leyendo el código; se miden en el alcance D de la iteración.
- Que un arranque sea una recarga y no una hibernación: lo decide la presencia del `clic_de_recarga` (D1); si no alcanza, se informan juntos.

## Resultado

*(Se llena al responder; las partes no informadas se dejan como «No informado».)*
