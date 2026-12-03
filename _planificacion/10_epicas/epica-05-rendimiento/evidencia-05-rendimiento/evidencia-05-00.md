# Evidencia 05-00 · Medición inicial del servidor

- **Fecha del pedido:** 2026-11-28
- **Pedido por:** Claude Code (Sonnet 5.5), para que el desarrollador la complete y el agente la consolide en [bitacora-05-00-produccion](../../../99_bitacora/epica-05-rendimiento/bitacora-05-00-produccion.md) (todavía no existe: se crea al responder).
- **Iteración:** [05-00](../iteracion-05-00-medicion-inicial-del-servidor.md). **No hay despliegue ni etiqueta.** Versión estable vigente en producción: `v14.4-fecha-entrega`.
- **Criterios que dependen de esta evidencia:** 1, 3, 4, 5 y 6 de la iteración (y el 2, en la parte E).
- **Estado (2026-11-30):** **Partes A a D informadas por el desarrollador el 2026-11-30, resumidas** (no pegó las tablas crudas de cada comando); lo no informado consta como «No informado». ~~**Parte E: pendiente** (el script no existe).~~ **Parte E: informada el 2026-11-30 a las 21:56** (script `consultas_por_pagina.py`, modo réplica). ~~**Parte F: «pendiente de dato»** (decisión del 2026-11-30).~~ **Parte F: informada el 2026-11-30 (corrección): 0 % antes y 5 % después.** La parte G de la iteración se retiró (no tiene sección aquí). **Corregida el 2026-11-30** con las aclaraciones del desarrollador: detalle de pedido y 2 s resuelto; atípico de 56,8 s aparte; desconexiones atribuidas. Antes (2026-11-28): Pendiente, sin cifras.
- **Consolidación:** [bitacora-05-00-produccion](../../../99_bitacora/epica-05-rendimiento/bitacora-05-00-produccion.md) (2026-11-30) y su corrección, [bitacora-05-00-correccion](../../../99_bitacora/epica-05-rendimiento/bitacora-05-00-correccion.md), que **prevalece** donde difieran.

> Este archivo existe porque el agente no puede acceder a PythonAnywhere ni a los registros del servidor, y porque no se puede reproducir en local lo que ahí ocurre (`../../../README.md`, 5.5). Responde solo lo que se pide.
>
> **Reglas de privacidad (AUD-04-003 y `../../../../AGENTS.md`, 7.4):** nada de nombres, teléfonos, correos, RUT ni montos; **ninguna IP; ninguna cadena de consulta** (lo que va después de `?` en una dirección: ahí quedan los nombres y teléfonos buscados). Solo conteos, horas, códigos, tiempos y rutas con `N` en lugar de cada número. **Nunca pegues una línea cruda del registro.** La única excepción son las muestras de A2, que salen ya recortadas por el filtro `limpiar` y que debes mirar antes de pegar.
>
> **Orden:** A → B (con esto se fijan las tres vistas) → C y D. La parte E es de tu PC. **Haz A y B antes de C y D:** la muestra de A2 puede obligar a corregir los comandos de C y D, y yo los ajusto antes de que los corras.
>
> **Terminales** (`../../../../docs/operacion/despliegue.md`, sección 0): **[PA · Bash]** consola Bash de PythonAnywhere; **[PC · PowerShell 7]** en la raíz del repositorio con `.venv` activo; **[PA · Panel]**.
>
> **Horas:** `access.log` está en **UTC**; `server.log`, en **hora de Chile** (en noviembre, Chile = UTC−3; en invierno, UTC−4). Convierte con cuidado al cruzar.
>
> **Rótulos:** **[consola]** cifra que el desarrollador sacó de los registros de producción y pasó al agente (el agente no vio la salida cruda); **[dicho]** decisión o dato dicho por el desarrollador, sin salida; **[inferido]** cálculo o conclusión del agente, no comprobada. Lo no informado queda como «No informado».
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
| Tres vistas | ~~Propuesta: panel, listado de pedidos y trabajo semanal; las fija el conteo de la parte B (D2)~~ **Fijadas el 2026-11-30 [dicho]: detalle de pedido, listado de pedidos y trabajo semanal** (D8) | B |
| Pantallas | ~~Las tres y cinco complementarias: ocho en total (D3)~~ **Las tres y cuatro complementarias (panel, estadísticas de pagos, detalle de pago y formulario de pago): siete.** El admin de pedidos queda fuera, «sin uso» (D8) | B, C, E |
| Umbral | No se concluye con menos de 20 desconexiones en la ventana (D9, 2026-11-30) | C |
| Playwright en 8001 | Parte G fuera de la 05-00 (D10, 2026-11-30) | — |
| CPU del Dashboard | ~~Parte F «pendiente de dato» (D11, 2026-11-30)~~ **Informada el 2026-11-30 (corrección): 0 % y 5 %, como tope** | F |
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
| *(una fila por archivo)* | No informado | No informado |

**Respuesta (2026-11-30):** la lista de archivos no se pegó. **[consola]** La ventana que cubren los registros leídos es del **2026-10-28 al 2026-11-30**.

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

**Respuesta (2026-11-30):** **No informado.** Las muestras no se pegaron; el formato de las líneas sigue sin constar en ningún documento. Por eso tampoco consta si la línea de `Broken pipe` trae la ruta (C3). Lo que se pudo medir muestra que `access.log` trae el código y `response-time` en segundos [inferido: los valores de la parte C4, de 0,1 a 6,6, son coherentes con segundos].

**Qué se decide con esta muestra:** (a) dónde queda el código y la ruta en la línea de `access.log`, (b) si `response-time` está al final y en qué unidad, (c) **si la línea de `Broken pipe` de `server.log` trae la ruta** (`GET /...`); si no la trae, C3 no sirve y se cruza por el segundo (C1 y C2), (d) con qué prefijo empiezan las líneas de `server.log`. Con eso corrijo los comandos de C y D antes de que los corras.

### A3. Cobertura de `response-time`

```bash
zcat -f $L/$D.access.log* | awk '/"(GET|POST|HEAD) /{n++} /response-time=/{r++} END{printf "peticiones=%d con_response_time=%d\n", n, r}'
```

| Peticiones | Con `response-time` |
| :--------- | :------------------ |
| **3.568** [consola, cierre de la 05-00; todos los registros disponibles] (3.518 sin estáticos en la parte B) | **3.568 (100 %)** [consola] |

**Respuesta (2026-11-30):** ~~la cobertura de `response-time` no se informó~~ **Cierre de la 05-00 [consola]: cobertura de `response-time` 3.568 de 3.568 (100 %).** El campo existe en todas las líneas. ~~La diferencia de 50 entre 3.568 y las 3.518 de la parte B sería la de las peticiones a estáticos que B1 descarta [inferido].~~ **Corrección (noche del 2026-11-30) [inferido]:** la diferencia **no es «de estáticos»**. El script de la cobertura excluye solo `/static` y `/media`; B1 excluye además `favicon` y `robots.txt`. Frente a la re-corrida de B1 (**3.547**), la diferencia de **21** (3.568 − 3.547) son las peticiones a `favicon` y `robots.txt`; y los otros **29** (3.547 − 3.518) son uso posterior a la primera corrida. Las 50 de la diferencia total (3.568 − 3.518) se explican con las dos cosas [inferido].

### A4. Días con registro

```bash
zcat -f $L/$D.access.log* | grep -oE '\[[0-9]{2}/[A-Za-z]{3}/[0-9]{4}' | sort | uniq -c
zcat -f $L/$D.server.log* | grep -oE '^20[0-9]{2}-[0-9]{2}-[0-9]{2}' | sort | uniq -c
```

Cada línea es «cantidad de líneas, día». No se pegan las líneas, solo el conteo.

| Registro | Primera fecha | Última fecha | Días con líneas | Líneas totales (suma) |
| :------- | :------------ | :----------- | :-------------- | :-------------------- |
| `access.log` | 2026-10-28 [consola] | 2026-11-30 [consola] | No informado | No informado |
| `server.log` | 2026-10-28 [consola] | 2026-11-30 [consola] | No informado | No informado |

La primera y la última fecha son la ventana informada; no consta que cada registro cubra la ventana completa.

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

El total de peticiones consideradas (`TOTAL`): **3.518** [consola], sin estáticos.

**Re-corrida de B1 como verificación (02:16, noche del 2026-11-30, hora de Chile) [consola]:** `TOTAL` **3.547**. **La línea base sigue siendo 3.518** (la corrida original, con la que se calcularon todas las cifras de las partes B y C); la re-corrida **no se mezcla con ella**. Los **29** de diferencia (3.547 − 3.518) son **uso posterior** a la primera corrida [dicho]. La re-corrida dio **las mismas 16 desconexiones** (11 en las siete pantallas y 5: cambio de estado 2, descarga de respaldo 2 y editar pedido 1) y desglosó los cambios de estado: **106 + 96 = 202**.

**Respuesta (2026-11-30):** el ranking de las 80 rutas **no se pegó** (No informado). Solo constan las cifras de las siete pantallas (B2). **No consta si hay una ruta fuera de las siete más pedida que el trabajo semanal** (146 peticiones): en las siete suman 2.183 de las 3.518 peticiones.

### B2. Las siete pantallas en ese conteo

Los 499 y 5xx por pantalla, con su total, son el denominador de la parte C. **Respuesta (2026-11-30):** peticiones y 499 son **[consola]**; los 5xx por ruta no se informaron (solo consta **un 502** en toda la ventana). El admin de pedidos tuvo 0 peticiones: queda fuera, «sin uso».

| Pantalla | Método y ruta normalizada | Total | 499 | 5xx |
| :------- | :------------------------ | ----: | --: | --: |
| **Detalle de pedido (vista 1.ª)** | `GET /N/` | 971 | 1 | No informado |
| **Listado de pedidos (vista 2.ª)** | `GET /pedidos/lista/` | 893 | 5 | No informado |
| **Trabajo semanal (vista 3.ª)** | `GET /pedidos/trabajo-semanal/` | 146 | 2 | No informado |
| Panel (complementaria; era la propuesta 1.ª) | `GET /` | 81 | 2 | No informado |
| Formulario de pago (complementaria) | `GET /pagos/ingresar/` y `GET /pagos/ingresar/N/` (suma) | 88 (= **81** con pedido + **7** sin pedido, el selector general) | 1 (**del `GET` sin pedido: 1 de 7**; con pedido, 0 de 81) | No informado |
| Detalle de pago (complementaria) | `GET /pagos/detalle/N/` | 3 | 0 | No informado |
| Estadísticas de pagos (complementaria) | `GET /pagos/estadisticas/` | 1 | 0 | No informado |
| ~~Admin, lista de pedidos~~ (fuera, sin uso; **0 peticiones confirmado** en la re-corrida) | `GET …/pedidos/pedido/` | 0 | 0 | — |
| **Suma de las siete** [inferido] | | **2.183** | **11** | |
| Otras rutas, por resta de 3.518 y 16 [inferido] | cambio de estado, descarga de respaldo, editar pedido y otras | 1.335 | 5 | |
| …de ellas, **cambio de estado** (acción con redirección, **no es una pantalla**) | ruta de cambio de estado del pedido | **202** [consola] | 2 [consola] | |
| …de ellas, descarga de respaldo | ruta de la descarga del respaldo | ~~No informado~~ **5** [consola, cierre] | 2 [consola] | |
| …de ellas, editar pedido | ruta de edición del pedido | ~~No informado~~ **18** [consola, cierre] | 1 [consola] | |

**Cierre de la 05-00 (2026-11-30) [consola; todos los registros disponibles]:** denominadores de las rutas fuera de las siete pantallas, peticiones y desconexiones: **editar pedido 18 y 1; descarga de respaldo 5 y 2; cambio de estado 202 y 2**. Tasas [inferido]: 5,6 %, 40 % y 0,99 %. Con 5 peticiones, la de la descarga de respaldo **no permite concluir**. ~~El desarrollador también informó «formulario de pago `GET`: 7 peticiones y 1 desconexión»; no cuadra con las 88 peticiones y 1 desconexión de la fila del formulario de pago: puede ser una de las dos rutas. Se deja 88 y `PENDIENTE_DESARROLLADOR` confirma qué son los 7.~~ **Resuelto (noche del 2026-11-30) [consola]:** las **88** son **81 `GET` con pedido** (`/pagos/ingresar/N/`) **+ 7 `GET` sin pedido** (`/pagos/ingresar/`, el selector general); **la única desconexión es del `GET` sin pedido (1 de 7)**; además hubo **85 `POST`** (84 + 1), que no entran en las 88. Los «7 y 1» eran, entonces, la fila del `GET` sin pedido. No queda ningún `PENDIENTE_DESARROLLADOR` por esto.

**Admin [consola, noche del 2026-11-30]:** el admin de **pedidos** tuvo **0 peticiones** (confirmado). El admin **sí tuvo uso** en otras pantallas: **3** en `registroevento` y **3** en la portada. Por eso «sin uso» vale solo para la lista de pedidos, que es la que se descartó.

**Corrección del 2026-11-30:** las 5 desconexiones «fuera de las siete» ya están atribuidas (2 + 2 + 1). Los **202** cambios de estado son más que el trabajo semanal (146), pero se trata de una acción y no de una pantalla: **no cambian las tres vistas fijadas**.

### B3. Decisión de las tres vistas (la llenan el desarrollador y el agente)

| Pregunta | Respuesta |
| :------- | :-------- |
| ¿Las tres rutas más pedidas **entre las pantallas de la lista** coinciden con la propuesta (panel, listado, trabajo semanal)? | **No.** Entre las siete, las tres más pedidas son detalle de pedido (971), listado (893) y trabajo semanal (146); el panel tuvo 81, menos que el formulario de pago (88) [consola, cálculo del agente] |
| Si no coinciden: ¿cuáles son las tres que se fijan? (D2: decide el desarrollador) | **Detalle de pedido, listado de pedidos y trabajo semanal** [dicho, 2026-11-30]. Complementarias: panel, estadísticas de pagos, detalle de pago y formulario de pago |
| ¿Hay una ruta mucho más pedida que no está en la lista? (se anota; **no** entra sin decisión) | **No informado** (el ranking B1 no se pegó). 1.335 peticiones fueron a rutas fuera de las siete |
| Fecha de la decisión | 2026-11-30 |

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
| *(una fila por 499; o «sin 499»)* | No informado (horas y rutas una por una) |

**Respuesta (2026-11-30):** **16 desconexiones (499)** en 3.518 peticiones, 0,45 % [consola]. Por ruta (desconexiones de peticiones): listado 5 de 893; detalle de pedido 1 de 971; trabajo semanal 2 de 146; panel 2 de 81; formulario de pago 1 de 88; detalle de pago 0 de 3; estadísticas 0 de 1; admin 0 de 0 [consola]. Suman 11: las otras 5 ocurrieron fuera de las siete pantallas [inferido: 16 − 11]; ~~las rutas no se informaron~~ **corrección del 2026-11-30 [consola]: cambio de estado 2, descarga de respaldo 2 y editar pedido 1.** Los 499, los `Broken pipe` y los `OSError: write error` **coinciden por día y por ruta** [consola].

### C2. `Broken pipe` y `SIGPIPE` por día (`server.log`, hora de Chile)

```bash
zcat -f $L/$D.server.log* | awk '/^20[0-9][0-9]-[0-9][0-9]-[0-9][0-9] / && /Broken pipe|SIGPIPE|write error/ { d=substr($0,1,10); k[d]=1; if (/Broken pipe/) b[d]++; if (/SIGPIPE/) s[d]++; if (/write error/) w[d]++ } END { for (d in k) printf "%s broken_pipe=%d sigpipe=%d write_error=%d\n", d, b[d]+0, s[d]+0, w[d]+0 }' | sort
```

Cuenta por **fecha de cada línea** (el método de la 00-06, `linea-base-produccion.md:146`), no por archivo.

| Día (Chile) | `Broken pipe` | `SIGPIPE` | `write error` |
| :---------- | ------------: | --------: | ------------: |
| *(una fila por día con líneas)* | No informado | No informado | No informado |
| **Total de la ventana** | 16 [consola], iguales a los 499 | 63 [consola], **aparte de las 16** (ventana no precisada) | 16 [consola], iguales a los 499; `error.log` tiene otros 16 `OSError: write error` desde el 2026-10-28 |

**Respuesta (2026-11-30):** el conteo por día no se pegó. Solo consta el total y que coincide con los 499 por día y por ruta. ~~**`SIGPIPE`: No informado.**~~ **Corrección del 2026-11-30 [consola]: 63 `SIGPIPE`, que NO son parte de las 16** (ventana no precisada); **tercera fuente:** `error.log` tiene **16** `OSError: write error` desde el 2026-10-28. [inferido] Unas 0,47 desconexiones por día en 34 días, frente a 0,44 de la línea base (39 en 89 días) y 0,69 del 2026-10-24 al 2026-11-18.

### C2b. Hora de cada desconexión (para cruzar con C1 por el segundo)

```bash
zcat -f $L/$D.server.log* | awk '/^20[0-9][0-9]-[0-9][0-9]-[0-9][0-9] / && /Broken pipe|SIGPIPE/ { print substr($0,1,19) }' | head -n 400
```

Imprime solo la fecha y la hora (Chile) de cada línea. Yo convierto a UTC (+3 h en horario de verano, +4 en invierno) y cruzo con C1.

| Hora (Chile) |
| :----------- |
| No informado |

**Respuesta (2026-11-30):** no se pegaron las horas. El desarrollador informa que los 499 y los `Broken pipe` coinciden por día y por ruta; **no consta cómo se hizo la atribución** (si la línea de `Broken pipe` trae la ruta o se cruzó por el segundo con `access.log`).

### C3. Desconexiones por ruta, **solo si la muestra A2 mostró la ruta** en la línea de `Broken pipe`

```bash
zcat -f $L/$D.server.log* | grep -E 'Broken pipe|SIGPIPE' | grep -oE '(GET|POST|HEAD) /[^ ?]*' | sed -E 's#/[0-9]+(/|$)#/N\1#g' | sort | uniq -c | sort -rn
```

Si A2 no mostró la ruta, **no lo corras**: anota «no aplica».

| Cantidad | Método y ruta |
| -------: | :------------ |
| No informado | No consta si se corrió: la cuenta por ruta de la respuesta de C1 puede venir de C1 y C2b |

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
| **Detalle de pedido (vista)** | ~~No informado~~ **969** | 0,114 | 0,392 | 2,2 |
| **Listado de pedidos (vista)** | ~~No informado~~ **884** | 0,105 | 0,827 | 5,659 |
| **Trabajo semanal (vista)** | ~~No informado~~ **144** | 0,145 | 0,739 | 1,906 |
| Panel `/` | ~~No informado~~ **62** | 0,442 | 1,792 | 5,288 |
| Formulario de pago | ~~No informado~~ **87** | 0,120 | 1,114 | 6,643 (anterior a la 14-01) |
| Estadísticas de pagos | 1 | sin valor | sin valor | sin valor |
| Detalle de pago | ~~No informado (3 peticiones)~~ **3** | No informado | No informado | No informado |
| ~~Admin, lista de pedidos~~ | 0 (sin uso) | — | — | — |

**Respuesta (2026-11-30):** cifras **[consola]**, **solo respuestas 200**, en segundos. ~~No se informó el número de respuestas por ruta ni la cobertura del campo.~~ **Cierre (noche del 2026-11-30) [consola]:** **n de respuestas 200** por ruta: detalle de pedido 969, listado 884, trabajo semanal 144, panel 62, formulario de pago 87, detalle de pago 3 y estadísticas de pagos 1; **cobertura del campo 100 %**. Son menos que las peticiones de la parte B porque el n cuenta solo respuestas 200 (el resto son redirecciones, 499 u otros códigos; el desglose no se informó). **Límite que queda:** los tiempos del detalle de pago (3 respuestas) no se informaron y los de estadísticas de pagos (1) no tienen valor. ~~**Salvedad:** el máximo del detalle de pedido (2,2 s) está por sobre los 2 s; ver la afirmación de C5.~~ **Resuelta el 2026-11-30 [consola]:** la respuesta de 2,2 s del detalle de pedido (2026-11-06) cayó en un arranque solo y fue espera en cola tras la primera petición, no costo del detalle. **Punto que quedó abierto y se cerró el 2026-11-30 [consola]:** consta otra respuesta del detalle de **5,51 s** (2026-11-07, también en un arranque solo); ~~no se informó su código~~ **fue un 499** (el navegador cortó antes), así que **no es un 200 y el máximo de 2,2 s de esta tabla (solo respuestas 200) sigue siendo válido**.

### C5. Respuestas de más de 2 s (con hora y ruta)

Es el criterio de tiempos de la 03-05 (decisión del 2026-11-06), con el patrón que ya se usó (`evidencia-03-05.md:598`). Ahora para **todas** las rutas.

```bash
zcat -f $L/$D.access.log* | awk '{ if (match($0,/response-time=[0-9.]+/)) { rt=substr($0,RSTART+14,RLENGTH-14)+0; if (rt>2) { match($0,/\[[^ ]+/); t=substr($0,RSTART+1,RLENGTH-1); match($0,/"(GET|POST|HEAD) [^ ?]*/); q=substr($0,RSTART+1,RLENGTH-1); match($0,/" [0-9][0-9][0-9] /); c=substr($0,RSTART+2,3); printf "mayor_de_2s %s %s %s %s\n", t, q, c, rt } } }' | sed -E 's#/[0-9]+(/|$)#/N\1#g' | head -n 300
```

| Hora (UTC) | Método y ruta | Código | Segundos |
| :--------- | :------------ | :----- | -------: |
| *(una fila por respuesta; o «ninguna»)* | No informado (una por una) | | | |

**Respuesta (2026-11-30):** **[consola]** Las **6 respuestas del listado de pedidos de más de 2 s coinciden con arranques sin clic de recarga**; fuera de esos arranques, **ninguna de las tres vistas superó 2 s**. ~~**Salvedad sin resolver:** el máximo del detalle de pedido es 2,2 s (C4); o esa respuesta también cae en un arranque sin clic, o la afirmación no vale para el detalle. `PENDIENTE_DESARROLLADOR`: confirmarlo.~~ **Resuelta el 2026-11-30 [consola]:** las respuestas del detalle de 2,2 s (2026-11-06) y de 5,51 s (2026-11-07) cayeron **ambas en arranques solos** (sin clic de recarga); el 2,2 s fue espera en cola tras la primera petición. **La afirmación «fuera de los arranques solos, ninguna de las tres vistas superó 2 s» queda confirmada para las tres.** De las pantallas complementarias (panel, máximo 5,288 s; formulario de pago, 6,643 s) no se informó si sus respuestas de más de 2 s coinciden con arranques.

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
| *(una fila por línea)* | No informado (la lista de las 35 horas no se pegó) |
| **Arranques en total** | **35** [consola] |
| **…de ellos, precedidos por un `clic_de_recarga` (recarga o despliegue)** | **22** [consola] |
| **…sin clic previo (hibernación u otro reinicio)** | **13** [consola] |

**Respuesta (2026-11-30):** la clasificación la hizo el desarrollador, no el agente. **Salvedad:** el patrón del clic de recarga (`received message 0 from emperor`) no tenía el prefijo probado (`despliegue.md:247`); que 22 arranques lo traigan indica que el patrón funciona [inferido]. **Aparte [consola, dicho por el desarrollador]:** los dos arranques del 2026-10-27 (14:35:47 y 14:42:44) **no tienen clic de recarga previo**; esa fecha es anterior a la ventana informada (2026-10-28), y no consta si estos dos arranques están entre los 35 (hallazgo AUD-05-035).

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
| *(un bloque por arranque)* | No informado (bloque por bloque). Resumen abajo |

**Respuesta (2026-11-30), resumen [consola]:**

| Grupo | Arranques | Primera respuesta o primera petición |
| :---- | --------: | :----------------------------------- |
| Con clic de recarga | 22 | ~~0,15 a 1,1 s (mediana y máximo por separado: No informado)~~ **Cierre de la 05-00 [consola]:** 16 con petición en los 5 minutos siguientes: primera respuesta **mediana 0,50 s, rango de 0,10 a 1,08 s** (el 0,10 s es un 302); los otros 6 no tuvieron peticiones en 5 minutos |
| Sin clic de recarga | 13 | ~~4,5 a 8,0 s, mediana ≈ 5,5 s~~ **Cierre de la 05-00 [consola]** (primera línea de cada arranque, **en orden de término**): **9 con espera visible: 5,00 · 5,21 · 5,29 · 5,51 · 5,66 · 6,12 · 6,25 · 6,97 · 7,97 s, mediana 5,66 s**; **4 sin espera en la primera línea:** 0,84 · 1,72 · 0,10 (2026-11-23) · un 502 de 0,00 s (2026-10-31). **6 de los 13 fallaron al primer intento:** 5 fueron 499 (5,21; 6,25; 5,51; 6,97 y 6,12 s, **como mínimos**: el navegador cortó antes) y 1 fue 502 |
| ~~Atípico~~ **Caso aparte (no es uno de los 13)** | 1 | ~~56,8 s el 2026-11-23, sin explicar (no consta si es uno de los 13; el rango de arriba lo excluye)~~ **Corrección del 2026-11-30 [consola]:** 56,8 s el 2026-11-23; fue un `GET` al listado con **302**, **no la primera petición** de un arranque. Llegó ≈ 2 s antes del arranque (13:08:48 UTC) y se respondió a las 13:09:43; otras peticiones se atendían desde las 13:09:09 (la primera, 0,09 s). **Causa sin explicar** |

**Limitación [dicho]:** `access.log` ordena por la hora de **término** de cada petición; la «primera línea» de los 13 arranques solos puede no ser la petición que llegó primero. ~~El rango de 4,5 a 8,0 s~~ **Aclaración del cierre:** el **4,5 s del rango anterior no se pudo reconciliar con esta medición** (el menor valor con espera visible es 5,00 s) y deja de usarse; **la mediana de los 13 mezclados (5,29 s) tampoco se usa**, porque junta esperas con respuestas sin espera: la cifra válida es la de los 9 con espera visible (5,66 s), y 5 de esos 9 son 499, o sea valores mínimos. **Reparto de la espera de un arranque solo [inferido]:** Django carga en ≈ 2 s y el resto lo pone la plataforma al despertar (AUD-05-032).

Las 6 respuestas del listado de más de 2 s coinciden con arranques sin clic (C5).

### D3. Respuestas 502 (`access.log`, UTC)

```bash
zcat -f $L/$D.access.log* | grep -E '" 502 ' \
 | awk '{ h=""; q=""; if (match($0,/\[[0-9][0-9]\/[A-Za-z][a-z][a-z]\/[0-9]+:[0-9:]+/)) h=substr($0,RSTART+1,RLENGTH-1); if (match($0,/"(GET|POST|HEAD) [^ ?]*/)) q=substr($0,RSTART+1,RLENGTH-1); print h, q }' \
 | sed -E 's#/[0-9]+(/|$)#/N\1#g' | head -n 300
```

| Hora (UTC) | Método y ruta |
| :--------- | :------------ |
| *(una fila por 502; o «ninguno»)* | **Un solo 502** en la ventana [consola]; hora y ruta: No informado |

**Respuesta (2026-11-30):** no consta si ese 502 coincide con un arranque. [inferido] Frente a la referencia de la Auditoría 04 (unos 10 s de 502 por recarga, 2 casos del 2026-10-27), con 22 arranques con clic y un solo 502 en la ventana, **ese costo ya no aparece**; el desarrollador debe confirmarlo mirando D1 y D3 juntos.

## Parte E · Tu PC: consultas en la réplica

**Comando (2026-11-30).** El script `../../../../scripts/diagnostico/consultas_por_pagina.py` existe (pasos 5 y 6 de la 05-00; modo fábrica ya medido, ver [bitacora-05-00-fabrica](../../../99_bitacora/epica-05-rendimiento/bitacora-05-00-fabrica.md)). Corre **solo con la réplica** y se niega con otra base. En **[PC · PowerShell 7]**, en la raíz del repositorio, con `.venv` activo y el contenedor MySQL encendido (`docker compose up -d`):

```powershell
$env:DB_NAME = "manzagrafica_replica"
python scripts/diagnostico/consultas_por_pagina.py --replica --salida _planificacion/99_bitacora/epica-05-rendimiento/consultas-replica-05-00.txt
Remove-Item Env:DB_NAME
```

- **Qué hace:** inicia sesión con un usuario activo existente (`force_login`; no pide ni imprime la contraseña ni el nombre) y pide las siete pantallas con filas reales (el pedido sin pagos, el de más pagos, el de más ítems y su pago), dos veces cada una, más 10 repeticiones para el tiempo (se descarta la primera). Solo hace `GET`.
- **No escribe nada:** todo ocurre dentro de una transacción que se deshace al final (sesión, `last_login` y el registro diario del panel incluidos). Al final imprime cuántas filas quedaron confirmadas en el historial y en las sesiones: debe ser `0, 0`.
- **Qué imprime:** solo conteos, tiempos y rutas con `N`; sin nombres, teléfonos, RUT, IP ni cadena de consulta. Revisa igual lo que pegues.
- **`--salida`** guarda las mismas cifras en un archivo (solo se permite dentro de `../../../99_bitacora` y no sobrescribe: si repites la corrida, cambia el nombre del archivo). Puedes omitirla y pegar desde la consola.
- **Si se niega** (código de salida 2), dice por qué: base distinta de `manzagrafica_replica`, `DATABASE_URL` definida o servidor que no es local. No hizo ninguna consulta. Si la base no responde (código 1), enciende el contenedor.
- **Tiempo:** es de tu PC (Docker, un solo equipo): sirve para la diferencia antes y después, no como valor de producción.

Pega la tabla de abajo. El panel puede traer su escritura del día en la 1.ª llamada (se deshace).

| Pantalla | Volumen (filas de la página, deudores…) | Consultas, 1.ª llamada | Consultas, 2.ª llamada | `SELECT` / `INSERT` / `UPDATE` (2.ª) | Tiempo (mediana y máximo de 10, sin la primera) |
| :------- | :-------------------------------------- | ---------------------: | ---------------------: | :----------------------------------- | :---------------------------------------------- |
| Panel `/` | 1.049 pedidos | 11 | 11 | 10 / 1 / 0 (+0 otras) | 20 / 25 ms |
| Listado de pedidos | 10 filas en la página | 5 | 5 | 5 / 0 / 0 | 12 / 13 ms |
| Trabajo semanal | 44 pedidos activos | 8 | 8 | 8 / 0 / 0 | 23 / 28 ms |
| Estadísticas de pagos (peor caso: 49 de 49 deudores con WhatsApp; el mejor caso no se puede medir en la réplica) | 49 deudores | 104 | 104 | 104 / 0 / 0 | 146 / 154 ms |
| Detalle de pedido, sin pagos | 0 pagos | 9 | 9 | 9 / 0 / 0 | 11 / 15 ms |
| Detalle de pedido, con más pagos | 3 pagos y 1 ítem | 10 | 10 | 10 / 0 / 0 | 13 / 15 ms |
| Detalle de pedido, con más ítems | 4 ítems | 13 | 13 | 13 / 0 / 0 | 16 / 21 ms |
| Detalle de pago | 3 pagos del pedido | 8 | 8 | 8 / 0 / 0 | 10 / 11 ms |
| Formulario de pago, con pedido | 3 pagos del pedido | 9 | 9 | 6 / 0 / 1 (+2 otras) | 12 / 13 ms |
| Formulario de pago, selector general | 1.049 pedidos | 6 | 6 | 3 / 0 / 1 (+2 otras) | 110 / 242 ms |
| ~~Admin, lista de pedidos~~ (fuera de la medición: 0 peticiones, «sin uso», D8) | — | — | — | — | — |

**Respuesta de la parte E (2026-11-30, 21:56 hora de Chile) [consola local; dicho]:** código de salida 0; **filas confirmadas 0, 0** (la transacción se deshizo). Réplica: 1.049 pedidos (44 activos), 1.268 pagos y 49 deudores, todos con WhatsApp; el pedido con más pagos tiene 3 pagos y 1 ítem; el de más ítems, 4. Fecha de carga de la réplica: **No informado** (el último volcado documentado es el del 2026-11-27, [doc] `replica-local.md`). Las cifras completas están en [consultas-replica-05-00.txt](../../../99_bitacora/epica-05-rendimiento/consultas-replica-05-00.txt) y el análisis en [bitacora-05-00-replica](../../../99_bitacora/epica-05-rendimiento/bitacora-05-00-replica.md).

**Limitaciones:**

- **Panel de noche:** se corrió a las 21:56, cuando la fecha UTC ya es la del día siguiente. El panel escribió en las **dos** llamadas (`INSERT` en cada una): es el defecto AUD-01-006 / AUD-02-003. La cifra limpia del panel (5) viene de fábrica de día; repetir la réplica **antes de las 21:00** es opcional.
- **Los tiempos son de tu PC con Docker:** solo comparan pantallas entre sí, no son de producción.
- **El `UPDATE` y las 2 «otras» del formulario de pago** son la sesión (token de envío único) y el control de su transacción [código]; ver la bitácora de la réplica.
- **Un caso por pantalla** con filas reales; no se midió la distribución de pedidos.

**Estado de la parte E (2026-11-30): informada.** Siguen siendo **siete** pantallas (las tres vistas y cuatro complementarias). La 05-00 **no se cierra** con esto (criterios 3, 4, 7, 8 y 9 pendientes).

**Lo ya medido en modo fábrica** (base de pruebas efímera, datos ficticios; no es la réplica). Consultas de la **2.ª llamada**, con N = 10 y 3N = 30 pedidos; volumen y cifras completas en [bitacora-05-00-fabrica](../../../99_bitacora/epica-05-rendimiento/bitacora-05-00-fabrica.md):

| Pantalla | Consultas con N → 3N | Pendiente por fila | Veredicto |
| :------- | :------------------- | -----------------: | :-------- |
| Panel `/` | 5 → 5 de día (la 1.ª llamada: 11, con la escritura del día). **De noche (después de las 21:00 en Chile): 11 → 11, con `INSERT` en cada visita** (AUD-01-006 / AUD-02-003); anota la hora de tu corrida | 0 | constante |
| Listado de pedidos | 5 → 5 (página completa y filtrada por estado) | 0 | constante |
| Trabajo semanal | 8 → 8 | 0 | constante |
| Estadísticas de pagos, peor caso (con WhatsApp) | 14 → 30 (4 → 12 deudores) | +2 por deudor | crece con N |
| Estadísticas de pagos, mejor caso (sin WhatsApp) | 10 → 18 (4 → 12 deudores) | +1 por deudor | crece con N |
| Detalle de pedido | 9 (sin ítems) → 19 → 39 (10 y 30 ítems) | +1 por **ítem** | crece con N |
| Detalle de pago | 8 → 8 | 0 | constante |
| Formulario de pago | 9 → 9 (con pedido) y 6 → 6 (selector general) | 0 | constante |

Notas que se anotan, no se infieren: nº de deudores de la réplica; si el panel hizo su escritura del día en la 1.ª llamada.

## Parte F · CPU de las consolas

Como en la 00-01 (`linea-base-produccion.md:140`), en **[PA · Panel]**, Dashboard:

| Momento | CPU de las consolas (cuota 100 s) |
| :------ | :-------------------------------- |
| Antes de las partes A a D | ~~Pendiente de dato~~ **0 %** [consola] (corrección del 2026-11-30) |
| Después de las partes A a D | ~~Pendiente de dato~~ **5 %** [consola] (≈ 5 s de la cuota de 100 s [inferido]) |

**Se registra como tope, no como costo exacto:** el Dashboard suma también la app web, así que el 5 % incluye lo que gastó el sitio durante los comandos. Esta parte no bloquea el cierre de la iteración.

## Lo que no se pudo verificar (de partida)

- **El formato de las líneas de `access.log` y de `server.log`.** No consta en ningún documento; se pide en A2. Los patrones de B y de C se parten de los que ya funcionaron en la 03-05 y en `despliegue.md`, pero ninguno está probado contra el archivo real de **esta** ventana.
- **La cobertura de `response-time`** (A3) y su unidad.
- **Si la línea de `Broken pipe` trae la ruta** (A2).
- **La ventana de registros** que conserva PythonAnywhere (A1 y A4).
- **Las cifras de consultas de las siete pantallas:** ~~son estimaciones del agente leyendo el código; se miden en el alcance D de la iteración~~ **medidas en modo fábrica el 2026-11-30** (datos ficticios; [bitacora-05-00-fabrica](../../../99_bitacora/epica-05-rendimiento/bitacora-05-00-fabrica.md)). **Con los datos reales de la réplica, medidas el 2026-11-30 a las 21:56** (parte E; el panel con el defecto de la hora).
- **Lo que quedó sin informar el 2026-11-30:** A1 a A4 (archivos, muestras, ~~cobertura~~ [la cobertura se informó en el cierre: 100 %], días); B1 (ranking; no consta si hay una ruta fuera de las siete más pedida que el trabajo semanal); los 5xx por ruta; ~~el número de respuestas por ruta~~ (informado en el cierre, noche del 2026-11-30); el tiempo del detalle de pago (3 respuestas; sigue sin informar); ~~las rutas de las 5 desconexiones restantes; `SIGPIPE`;~~ (corrección del 2026-11-30: ya informados) ~~los denominadores de la descarga de respaldo y de editar pedido~~ (informados en el cierre); cómo se atribuyó cada desconexión a una ruta; la fecha de cada desconexión; la lista de los 35 arranques; ~~la mediana y el máximo de las primeras respuestas con clic~~ (informados en el cierre: mediana 0,50 s, rango de 0,10 a 1,08 s); ~~el CPU del Dashboard (F)~~ (informado).
- **Puntos que no cuadraban** (`PENDIENTE_DESARROLLADOR`): (1) ~~el máximo del detalle de pedido (2,2 s) frente a «ninguna vista superó 2 s fuera de arranques sin clic»~~ **resuelto el 2026-11-30**; el resto (el código de la respuesta de 5,51 s del detalle) **también se resolvió en el cierre: fue 499**; (2) los arranques del 2026-10-27 (AUD-05-035) frente a la ventana que empieza el 2026-10-28: **sigue abierto**; (3) ~~si el atípico de 56,8 s es parte de los 13 arranques sin clic~~ **resuelto: es un caso aparte**.
- Que un arranque sea una recarga y no una hibernación: lo decide la presencia del `clic_de_recarga` (D1); si no alcanza, se informan juntos.

## Resultado

**2026-11-30 · Partes A a D informadas (resumen).** Ventana 2026-10-28 a 2026-11-30; 3.518 peticiones sin estáticos; 16 desconexiones (0,45 %), **no concluyente por ruta** (16 < 20); tres vistas fijadas (detalle de pedido, listado de pedidos y trabajo semanal); `response-time` de las cinco pantallas con datos; 35 arranques (22 con clic de recarga y 13 sin él; ~~de 4,5 a 8,0 s~~ cifras de los 13 corregidas al cierre: 9 con espera visible de 5,00 a 7,97 s, mediana 5,66 s); un solo 502. Consolidación, comparación con la referencia del 2026-10-27 y salvedades en [bitacora-05-00-produccion](../../../99_bitacora/epica-05-rendimiento/bitacora-05-00-produccion.md). ~~**Parte E pendiente; parte F pendiente de dato.**~~ ~~**Parte E pendiente.**~~ **Parte E informada el 2026-11-30 (réplica, 21:56).** Hallazgos nuevos que salen de estas cifras (el PDF de cotización y el acceso no tenían parte propia en este archivo): AUD-05-032 a AUD-05-035 en [auditoria-tecnica](../../../00_producto/auditoria-tecnica.md).

**2026-11-30 · Corrección** ([bitacora-05-00-correccion](../../../99_bitacora/epica-05-rendimiento/bitacora-05-00-correccion.md), que prevalece): el detalle de pedido cumple «ninguna vista superó 2 s fuera de arranques solos» (sus respuestas de 2,2 s y 5,51 s cayeron en arranques solos); el atípico de 56,8 s es un caso aparte, no uno de los 13; las 16 desconexiones quedan atribuidas (11 en las siete pantallas y 5 en cambio de estado, descarga de respaldo y editar pedido); los 63 `SIGPIPE` no son parte de las 16 y `error.log` tiene otros 16 `OSError: write error`; parte F informada (0 % y 5 %, tope).

**2026-11-30, noche · Cierre** ([bitacora-05-00-cierre](../../../99_bitacora/epica-05-rendimiento/bitacora-05-00-cierre.md)) [consola de producción]: `git describe --tags --exact-match` devolvió `v14.4-fecha-entrega` y **no hubo despliegue** (criterio 8); re-corrida de B1 (3.547, **línea base 3.518**, mismas 16 desconexiones); el formulario de pago (88 = 81 con pedido + 7 sin pedido; la desconexión es del `GET` sin pedido; 85 `POST` aparte) y el n de respuestas 200 por ruta quedan informados; la diferencia 3.568 − 3.518 se explica por `favicon` y `robots.txt` y por uso posterior, no por «estáticos». **No queda ningún punto `PENDIENTE_DESARROLLADOR` de esta evidencia** salvo lo no bloqueante: AUD-05-035 (arranques del 2026-10-27 frente a la ventana).
