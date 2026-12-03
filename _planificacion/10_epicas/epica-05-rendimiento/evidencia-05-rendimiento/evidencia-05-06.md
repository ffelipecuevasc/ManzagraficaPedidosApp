# Evidencia 05-06 · Medición final del servidor

- **Fecha del pedido:** 2026-12-01 (hora de Chile)
- **Pedido por:** Claude Code (Opus 5.5), para que el desarrollador la complete. El agente consolida la respuesta en la bitácora de cierre.
- **Iteración:** [05-06](../iteracion-05-06-medicion-final-del-servidor.md). **Sin despliegue ni etiqueta** (D2 = A). ~~**Estado: Pendiente de respuesta** (partes A y B).~~ ~~**Estado (2026-12-01, 22:29): parte A informada; parte B pendiente**~~ **Estado (2026-12-03): partes A y B informadas; iteración `Terminada`** (lectura ≈ 10:10 UTC del 2026-12-03 [inferido]). Antes decía: parte B pendiente (~~una lectura entre el 2026-12-08 y el 2026-12-13~~ **cambio del 2026-12-01:** una sola lectura el 2026-12-02 al cierre del día laboral, hora de Chile).
- **Para comparar con:** [evidencia-05-00](evidencia-05-00.md) y `linea-base-produccion.md`, sección 10.

> **Privacidad (AUD-04-003, `../../../../AGENTS.md` 7.4):** solo conteos, horas, códigos, tiempos y rutas con `N`. **Ninguna IP, ninguna cadena de consulta, ninguna línea cruda del registro.** Los comandos de abajo ya imprimen así; aun así, mira la salida antes de pegarla.
>
> **Terminales:** **[PA · Bash]** consola Bash de PythonAnywhere; **[PC · PowerShell 7]** raíz del repositorio con `.venv`; **[PA · Panel]** Dashboard.
>
> **Horas:** `access.log` y el banner `Starting uWSGI` están en **UTC**; el prefijo de las líneas de `server.log`, en **hora de Chile** (UTC−3 en diciembre). Cada comando dice cuál usa.

## Ventana «después» (D3)

| Dato | Valor | Origen |
| :--- | :---- | :----- |
| Último despliegue que toca alguna de las siete pantallas | `v5.2-consultas-por-fila`, `Starting uWSGI` **14:11:37 hora de Chile = 17:11:37 UTC** del 2026-12-01 | [doc] `evidencia-05-02.md` |
| ¿La 14-06 (`v14.5-abono-edicion`) toca alguna? | **No** [código]: `git diff --stat v5.2-consultas-por-fila v14.5-abono-edicion` cambia `forms.py` (`PedidoEdicionForm`), `views.py` (solo `crear_pedido` y `editar_pedido`), `pedido_form.html`, `index.js` y pruebas. `index.js` es estático: no entra en `response-time` del servidor [inferido] | [local, 2026-12-01] |
| Reinicio de la 14-06 dentro de la ventana | 20:14:07 según `evidencia-14-06.md`, que la da en hora de Chile (23:14:07 UTC). **Zona por confirmar** con el banner (paso B0) | [doc] |
| `DESDE_UTC` / `DESDE_CL` | `2026-12-01 17:11:37` / `2026-12-01 14:11:37` | [cálculo] |
| Cuándo se lee | ~~**Una sola vez, entre el 2026-12-08 y el 2026-12-13** (D3, RDA-021). Renueva la web app antes del 2026-12-13, idealmente el mismo día~~ **Cambio del 2026-12-01:** **una sola vez, el 2026-12-02 al cierre del día laboral** (hora de Chile; la hora exacta se anota al leer). Ninguna regla fija la fecha: RDA-021 admite la lectura a demanda y «no concluyente» con pocos datos. La ventana sigue partiendo en 17:11:37 UTC del 2026-12-01 | [dicho] |
| Web app | ~~Vence el 2026-12-13~~ Renovada hasta el **2027-01-01**: ya no condiciona la lectura | [dicho] |
| **Condición previa a leer:** si la 14-07 despliega antes de la lectura | Su Reload es un arranque más dentro de la ventana. **Si además toca alguna de las siete pantallas**, la ventana parte de nuevo desde su `Starting uWSGI` (D7): avisa antes de leer y no corras B1 a B3 con este `DESDE` | [dicho, D7] |

**Límite declarado (cuánto dato habrá con un día) [inferido, ritmo de la 05-00]:** peticiones por día ≈ 29 detalle de pedido, 26 listado, 4 trabajo semanal, 2,4 panel y 2,6 formulario de pago. Con ~1 día hábil, **solo el detalle de pedido y el listado llegan a n ≥ 20**; el trabajo semanal necesitaría ≈ 5 días y el panel y los formularios ≈ 8. Esas pantallas (y las estadísticas y el detalle de pago, casi sin uso) quedan con **mediana y `no_comparable` en p95 y máximo** (D4). Las desconexiones esperadas son 0 o 1: no concluyente. No se promete otra lectura.

## Parte A · Réplica: consultas por pantalla (D5) · [PC · PowerShell 7]

**De día** (entre las 09:00 y las 20:00 de Chile): de noche el panel escribe dos veces y cambia su cifra (AUD-02-003). Con la réplica del 2026-11-27 (1.049 pedidos, 44 activos, 1.268 pagos, 49 deudores). Si el script informa otro volumen, **no sigas**: avisa, porque la réplica cambió.

```powershell
docker compose up -d
$env:DB_NAME = "manzagrafica_replica"
python scripts/diagnostico/consultas_por_pagina.py --replica --salida _planificacion/99_bitacora/epica-05-rendimiento/consultas-replica-05-06.txt
Remove-Item Env:DB_NAME
```

Si tu `../../../../.env` define `DATABASE_URL`, esa variable manda sobre `DB_NAME`: corre el script con `DATABASE_URL` vacía solo en esa sesión (`$env:DATABASE_URL = ""` antes y `Remove-Item Env:DATABASE_URL` después), como hace el comando del servidor de pruebas de `AGENTS.md`, sección 5 [inferido: no consta cómo se corrió en la 05-00].

| Dato | Respuesta |
| :--- | :-------- |
| Hora de la corrida (Chile) y `git describe --tags` local | **2026-12-01 22:29:24** (de noche: fuera del rango de D5) · `v14.5-abono-edicion-3-g41f1327`; `DATABASE_URL` no definida, `DB_NAME=manzagrafica_replica` [consola] |
| Volumen que imprime el script | **1.049 pedidos (44 activos), 1.268 pagos, 49 deudores**: coincide con la 05-00 y la 05-02. Escrituras confirmadas: 0 y 0 [consola] |
| Archivo `consultas-replica-05-06.txt` creado | **Sí**, 3.680 bytes [dicho]; **sin commitear** al 2026-12-01 |

### A1. Consultas por pantalla: antes, cierre de la 05-02 y ahora (2.ª llamada)

Fuentes: `consultas-replica-05-00.txt` (antes), `consultas-replica-05-02.txt` (cierre de la 05-02) y `consultas-replica-05-06.txt` (ahora), en `99_bitacora/epica-05-rendimiento/`. Misma réplica y mismo volumen.

| Pantalla | Caso | Antes (05-00) | Cierre 05-02 | Ahora (05-06) | ¿Igual a la 05-02? | ms ahora, mediana / máx (**indicativo: hora de la corrida y carga de la máquina**) |
| :------- | :--- | ------------: | -----------: | ------------: | :----------------- | :------------------------------------------------------------------------------ |
| Detalle de pedido | sin pagos | 9 | 6 | 6 | Sí | 14 / 16 |
| Detalle de pedido | con más pagos | 10 | 7 | 7 | Sí | 17 / 23 |
| Detalle de pedido | con más ítems | 13 | 10 | 10 | Sí | 19 / 23 |
| Listado de pedidos | página completa | 5 | 5 | 5 | Sí | 32 / 39 |
| Trabajo semanal | sin filtros | 8 | 8 | 8 | Sí | 58 / 62 |
| Panel | sin filtros | 11 (noche) | 5 (de día) | 11 (noche) | **No comparable (corrida de noche)** | 61 / 70 |
| Estadísticas de pagos | 49 deudores | 104 | 6 | 6 | Sí | 56 / 105 |
| Detalle de pago | pedido con más pagos | 8 | 6 | 6 | Sí | 13 / 14 |
| Formulario de pago | con pedido | 9 | 7 | 7 | Sí | 17 / 18 |
| Formulario de pago | selector general | 6 | 6 | 6 | Sí | 156 / 338 |

- **Las consultas coinciden con el cierre de la 05-02 en las nueve filas comparables**, como se esperaba: la 14-06 no toca estas pantallas [inferido, coherente con el `git diff --stat` de la bitácora de ejecución]. En la 1.ª llamada también coinciden, salvo el panel (11 en las tres corridas).
- **Panel:** en la 05-00 y en esta corrida, que fueron de noche, escribió también en la 2.ª llamada (AUD-01-006, AUD-02-003); de día la 2.ª cuesta 5. **Opcional, sin darla por hecha:** repetir solo el panel de día (09:00 a 20:00 de Chile).
- **Límite del «antes» del panel (2026-12-01) [inferido]:** la bitácora de la 05-00 dejó pendiente «la corrida limpia del panel antes de las 21:00»; el 11 de la 05-00 salió de una corrida nocturna (21:56) y el 5 «de día» venía de fábrica, no de la réplica. **No se presenta 11 → 5 como reducción del panel.** No afecta el veredicto: ninguna de las tres vistas depende del panel.
- **Límite de los ms:** con las mismas consultas, esta corrida tardó más que la de la 05-02 (listado 32 frente a 12 ms, trabajo semanal 58 frente a 23, estadísticas 56 frente a 43) [consola]; la causa más probable es la carga de la máquina [inferido]. **Los ms de la réplica no sirven para concluir mejora ni empeoramiento:** las consultas son deterministas, y el tiempo de respuesta del criterio de término se compara con producción (parte B).

## Parte B · Producción (solo lectura) · [PA · Bash]

**Cuándo:** ~~entre el 2026-12-08 y el 2026-12-13~~ el **2026-12-02, al cierre del día laboral** (cambio del 2026-12-01). **Antes de B0**, confirma la condición previa de la ventana (14-07, D7). B0 a B5 en la misma sesión.

### B0. Versión y arranques desde la ventana (banner UTC frente al prefijo)

```bash
cd "$PROYECTO"
git describe --tags --exact-match
S=/var/log/manzagrafica.pythonanywhere.com.server.log
DESDE_CL="2026-12-01 14:11:37"
ls -tr "$S"* | while read -r f; do zcat -f "$f"; done | grep -a 'Starting uWSGI' | awk -v d="$DESDE_CL" 'substr($0, 1, 19) >= d { b = "sin_banner"; if (match($0, /on \[[^]]*\]/)) b = substr($0, RSTART + 4, RLENGTH - 5); print substr($0, 1, 19) " | banner_utc=" b }'
```

Imprime una línea por arranque: el **prefijo** (Chile) y la hora **UTC** del banner. Nada más (sin IP ni `pid`). **Probado [local]** con un `server.log` inventado, rotado y comprimido, con IP y `pid` falsos: 2 arranques, 0 IP. Luego, el comando de la sección 5 de `../../../../docs/operacion/arranque-en-frio.md` con el mismo `DESDE_CL` (`aplicacion_lista` y `ready_in` de cada arranque).

| Dato | Respuesta |
| :--- | :-------- |
| `git describe --tags --exact-match` | **`v14.5-abono-edicion`** [consola]. La 14-07 no desplegó antes de la lectura [inferido: no aparece ningún arranque con otra etiqueta y la versión es la misma] |
| Arranques: prefijo y `banner_utc` de cada uno | **3** [consola]: 2026-12-01 14:11:37 / 17:11:35 (05-02) · 2026-12-01 20:14:07 / 23:14:06 (14-06) · **2026-12-02 10:22:15 / 13:22:13 (suelto, sin despliegue)** |
| Diferencia prefijo − banner (esperada: −3 h exactas; anota si hay segundos de diferencia) | **−3 h, con el prefijo 1 a 2 s después del banner** (+2 s, +1 s, +2 s) [cálculo]. Confirma: prefijo de `server.log` en hora de Chile, banner en UTC. La ventana real parte en **17:11:35 UTC** (banner); el filtro usó 17:11:37: los 2 s de diferencia caen en el arranque [inferido] |
| `aplicacion_lista` y `ready_in` por arranque; ¿con clic de recarga? | **No informado** (ningún arranque). Por eso el arranque suelto no se clasifica como «con clic» o «solo» |

### B1. Función de lectura de `access.log` con filtro de fecha UTC

Copia el bloque completo una vez por sesión. Recorre `access.log` y sus rotados del más antiguo al más nuevo (`ls -tr`), comprimidos o no (`zcat -f`), deja solo las líneas con hora UTC ≥ `DESDE_UTC` e imprime cada una ya limpia: `fecha hora_UTC método /ruta/N/ código response-time`. **Sin IP, sin cadena de consulta, números de la ruta cambiados por `N`.**

```bash
D=manzagrafica.pythonanywhere.com; L=/var/log
DESDE_UTC="2026-12-01 17:11:37"
leer_access() { ls -tr "$L/$D".access.log* | while read -r f; do zcat -f "$f"; done; }
access_desde() {
  leer_access | awk -v d="$DESDE_UTC" '
    BEGIN { split("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec", m, " "); for (i = 1; i <= 12; i++) M[m[i]] = sprintf("%02d", i) }
    match($0, /\[[0-9][0-9]\/[A-Z][a-z][a-z]\/[0-9][0-9][0-9][0-9]:[0-9][0-9]:[0-9][0-9]:[0-9][0-9]/) {
      t = substr($0, RSTART + 1, 20)
      k = substr(t, 8, 4) "-" M[substr(t, 4, 3)] "-" substr(t, 1, 2) " " substr(t, 13, 8)
      if (k < d) next
      if (!match($0, /"(GET|POST|HEAD) [^ "?]*/)) next
      split(substr($0, RSTART + 1, RLENGTH - 1), q, " ")
      ruta = q[2]; while (gsub(/\/[0-9]+\//, "/N/", ruta)) {}; gsub(/\/[0-9]+$/, "/N", ruta)
      c = "-"; if (match($0, /" [0-9][0-9][0-9] /)) c = substr($0, RSTART + 2, 3)
      rt = "-"; if (match($0, /response-time=[0-9.]+/)) rt = substr($0, RSTART + 14, RLENGTH - 14)
      print k, q[1], ruta, c, rt
    }'
}
A="$(access_desde)"
echo "$A" | head -n 3
```

Mira las 3 líneas antes de seguir: deben verse como `2026-12-01 17:12:05 GET /pedidos/lista/ 200 0.105`. Si sale vacío o distinto, **detente y avísame** (el formato de la línea real no consta en ningún documento; el filtro usa el mismo patrón que los comandos de la 05-00, que sí funcionaron).

**Probado [local]** (2026-12-01, GNU Awk 5.0.0) con un `access.log` inventado: activo, rotado `.1` y rotado `.2.gz`; IPv4 e IPv6 falsas; cadenas de consulta con nombre y teléfono falsos; ids anidados (`/N/N/pdf/`); una línea 1 s antes del borde y otra justo en el borde; cambio de mes y de año; una línea basura. Resultado: 7 de 7 líneas esperadas, en orden, la del borde incluida y la anterior excluida; **0 IP, 0 `?`, 0 texto de consulta**. Mismo `awk` sin extensiones de GNU (sin `asort`); no consta si el del servidor es igual.

**Resultado B1 (2026-12-03):** la función corrió y las cifras de B2 salen de ella [consola]. La muestra de 3 líneas no se pegó (como pedía la privacidad); que «se vea como el ejemplo» queda **no informado** de forma explícita [inferido: B2 entrega cifras coherentes por ruta].

### B2. Resumen de las siete pantallas y desconexiones

Con `A` ya definida en la misma sesión:

```bash
total_y_499() { echo "$A" | awk '$4 !~ /^\/(static|media)\// && $4 !~ /favicon|robots\.txt/ {n++; if ($5 == 499) c++} END {printf "TOTAL peticiones=%d 499=%d\n", n, c + 0}'; }
pantalla() {
  local r="^($2)\$" t
  t=$(echo "$A" | awk -v r="$r" '$3 == "GET" && $4 ~ r {t++; if ($5 == 499) k++} END {print t + 0, k + 0}')
  echo "$A" | awk -v r="$r" '$3 == "GET" && $4 ~ r && $5 == 200 && $6 != "-" {print $6}' | sort -n \
   | awk -v nom="$1" -v t="$t" '{a[NR] = $1} END {
       split(t, x, " "); printf "%s peticiones=%d 499=%d n200=%d", nom, x[1], x[2], NR
       if (NR == 0) { print " mediana=sin_datos"; exit }
       printf " mediana=%s", a[int((NR + 1) / 2)]
       if (NR < 20) { print " p95=no_comparable max=no_comparable"; exit }
       i = int(NR * 0.95); if (i < NR * 0.95) i++; printf " p95=%s max=%s\n", a[i], a[NR] }'
}
total_y_499
pantalla detalle_pedido '/N/'
pantalla listado '/pedidos/lista/'
pantalla trabajo_semanal '/pedidos/trabajo-semanal/'
pantalla panel '/'
pantalla estadisticas_pagos '/pagos/estadisticas/'
pantalla detalle_pago '/pagos/detalle/N/'
pantalla formulario_pago_con_pedido '/pagos/ingresar/N/'
pantalla formulario_pago_sin_pedido '/pagos/ingresar/'
echo "--- 499 por ruta"; echo "$A" | awk '$5 == 499 {print $3, $4}' | sort | uniq -c | sort -rn
echo "--- mayores de 2 s (UTC)"; echo "$A" | awk '$6 != "-" && $6 + 0 > 2 {print $1, $2, $3, $4, $5, $6}'
```

- **Mismo método que la 05-00:** `TOTAL` sin estáticos, `favicon` ni `robots.txt` (B1); tiempos solo de respuestas 200; mediana y p95 con la fórmula de `rt()` (C4). **D4:** con n < 20 imprime `no_comparable` en p95 y máximo.
- **Probado [local]** sobre el mismo log inventado más 25 respuestas del listado: `TOTAL` 31, mediana 0,130 y p95 0,240 (cuadran con el cálculo a mano), el `POST` del formulario no cuenta como pantalla y las pantallas sin datos dicen `sin_datos`.

**Resultado B2 [consola; lectura ≈ 10:10 UTC del 2026-12-03, hora inferida]:** `TOTAL` **457 peticiones, 3 respuestas 499**.

| Pantalla | Peticiones | 499 | n200 | Mediana (s) | p95 (s) | Máx (s) |
| :------- | ---------: | --: | ---: | ----------: | ------: | ------: |
| Detalle de pedido | 136 | 0 | 136 | 0,111 | 0,295 | 0,464 |
| Listado | 106 | 1 | 105 | 0,154 | 0,735 | 6,905 |
| Trabajo semanal | 21 | 0 | 21 | 0,120 | 0,312 | 0,658 |
| Panel | 9 | 0 | 9 | 0,213 | no comparable | no comparable |
| Formulario de pago con pedido | 13 | 0 | 13 | 0,140 | no comparable | no comparable |
| Formulario de pago sin pedido | 0 | 0 | 0 | sin datos | — | — |
| Estadísticas de pagos | 0 | 0 | 0 | sin datos | — | — |
| Detalle de pago | 0 | 0 | 0 | sin datos | — | — |

- **499 por ruta:** 2 × `GET /pedidos/nuevo/` (fuera de las siete pantallas) y 1 × `GET /pedidos/lista/` [consola]. **3 < 20: no concluyente** (umbral de la 05-00).
- **Mayores de 2 s (UTC):** `POST /accounts/login/` 302, 2,036 s, 2026-12-01 23:16:02 (dos minutos después del arranque de la 14-06; patrón de AUD-05-034) · `GET /pedidos/lista/` **499, 8,276 s**, 2026-12-02 13:22:15 · `GET /pedidos/lista/` **200, 6,905 s**, 13:22:16 [consola]. Los dos del listado llegan 2 a 3 s después del banner del arranque suelto (13:22:13): **caen en un arranque** [cálculo]; que el 200 sea el reintento del 499 es [inferido].

### B3. Desconexiones en `server.log` desde la ventana (hora de Chile)

```bash
ls -tr "$S"* | while read -r f; do zcat -f "$f"; done | awk -v d="$DESDE_CL" '/^20[0-9][0-9]-[0-9][0-9]-[0-9][0-9] / && substr($0, 1, 19) >= d && /Broken pipe|SIGPIPE|write error/ { k = substr($0, 1, 10); x[k] = 1; if (/Broken pipe/) b[k]++; if (/SIGPIPE/) s[k]++; if (/write error/) w[k]++ } END { for (k in x) printf "%s broken_pipe=%d sigpipe=%d write_error=%d\n", k, b[k] + 0, s[k] + 0, w[k] + 0 }' | sort
```

Es el C2 de la 05-00 con el filtro `DESDE_CL`. Imprime solo fecha y conteos.

**Resultado B3 [consola]:** `2026-12-02 broken_pipe=3 sigpipe=3 write_error=3`; ninguna línea del 2026-12-01 desde la ventana. n < 20: **no concluyente**. Que las 3 correspondan a los 3 × 499 de B2 es [inferido] (mismo día, mismo número).

### B4. Registro más antiguo que queda (para AUD-05-035, D6)

```bash
f=$(ls -tr "$S"* | head -n 1); zcat -f "$f" | grep -aEm1 '^20[0-9]{2}-' | cut -c1-19
```

Si la fecha es posterior al 2026-10-27, los arranques de ese día ya no se pueden leer y AUD-05-035 queda propuesto como **«no verificable»**.

**Resultado B4 [consola]:** `server.log` más antiguo **2026-01-14 02:35:55** (hora de Chile); `access.log` más antiguo **2026-11-01 18:24:22 UTC**. `server.log` sí cubre el 2026-10-27, pero **`access.log` empieza después del 2026-10-27**: sin las peticiones de ese día no se puede ver si alguien recargó la página. AUD-05-035 se propone **«no verificable»**, sin cerrarlo. Además, **la ventana de la 05-00 (desde el 2026-10-28) ya no se puede releer completa** en `access.log` [cálculo].

### B5. CPU · [PA · Panel]

Porcentaje de la cuota de 100 s en el Dashboard **antes** de B0 y **después** de B4.

**Resultado B5 [consola]:** **0 % (0 s) antes · 3 % (3,41 s) después**. Es un tope (incluye la app web), menor que el 5 % de la 05-00.

## Qué informar al agente

| Dato | Formato | Respuesta |
| :--- | :------ | :-------- |
| Fecha y hora de la lectura (prevista: 2026-12-02, cierre del día laboral; ~~2026-12-08 a 2026-12-13~~) | Chile y UTC | **≈ 10:10 UTC del 2026-12-03 (≈ 07:10 de Chile)** [inferido, no se anotó la hora exacta]. Fue al día siguiente de lo previsto. Ventana ≈ 1,71 días [cálculo] |
| ¿La 14-07 desplegó antes de leer? ¿Toca alguna de las siete pantallas? | Sí/no y etiqueta | **No** desplegó: la versión sigue siendo `v14.5-abono-edicion` [consola] |
| Versión (B0) | Etiqueta | `v14.5-abono-edicion` [consola] |
| Arranques (B0) | Prefijo, `banner_utc`, `aplicacion_lista`, `ready_in`, con o sin clic | 3 arranques con prefijo y banner [consola]; `aplicacion_lista`, `ready_in` y clic: **no informado** |
| Muestra de `access_desde` (B1) | «Se ve como el ejemplo: sí/no» (no pegues las líneas) | **No informado** |
| `TOTAL` y las ocho líneas de `pantalla` (B2) | Tal cual salen | 457 y 3 × 499; tabla de B2 [consola] |
| 499 por ruta y mayores de 2 s (B2) | Tal cual salen | 2 nuevo pedido, 1 listado; 3 respuestas sobre 2 s (B2) [consola] |
| Desconexiones por día (B3) | Tal cual salen | 2026-12-02: 3 / 3 / 3 [consola] |
| Registro más antiguo (B4) | Fecha y hora | `server.log` 2026-01-14 02:35:55; `access.log` 2026-11-01 18:24:22 UTC [consola] |
| CPU (B5) | % antes y después | 0 % y 3 % (3,41 s) [consola] |
| Descargas de PDF en la ventana | — | Ninguna [consola] |

**Estado (2026-12-03): partes A y B informadas.** Cierre en [bitacora-05-06-cierre](../../../99_bitacora/epica-05-rendimiento/bitacora-05-06-cierre.md).
