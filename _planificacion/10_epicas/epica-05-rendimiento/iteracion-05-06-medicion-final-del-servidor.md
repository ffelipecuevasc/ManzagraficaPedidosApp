# Iteración 05-06 · Medición final del servidor

- **Épica:** 05 · Rendimiento del servidor
- **Estado:** **Terminada (2026-12-03), sin despliegue** (D2 = A). Parte B leída ≈ 10:10 UTC del 2026-12-03 [inferido]; cierre en [bitacora-05-06-cierre](../../99_bitacora/epica-05-rendimiento/bitacora-05-06-cierre.md). Lo que sigue es el estado anterior, que se conserva: ~~**Pendiente (redactada el 2026-12-01; decisiones D1 a D7 abiertas, `PENDIENTE_DESARROLLADOR`).**~~ **En curso (2026-12-01, noche).** D1 a D7 resueltas por el desarrollador (sección «Decisiones resueltas»). Hecho en local: filtro de fecha UTC y comandos de producción probados con registros inventados ([evidencia-05-06](evidencia-05-rendimiento/evidencia-05-06.md)), corrección de `arranque-en-frio.md`. ~~**Falta:** la réplica de día (parte A, no se corrió: era de noche) y la lectura~~ **Parte A informada (2026-12-01, 22:29, corrida de noche; [bitácora](../../99_bitacora/epica-05-rendimiento/bitacora-05-06-parte-a.md)); el panel no es comparable y su repetición de día es opcional. Falta** la lectura de producción (parte B, una sola vez ~~entre el 2026-12-08 y el 2026-12-13~~ el **2026-12-02 al cierre del día laboral**, hora de Chile; cambio del 2026-12-01 [dicho]). Bitácoras: [análisis](../../99_bitacora/epica-05-rendimiento/bitacora-05-06-analisis.md), [ejecución local](../../99_bitacora/epica-05-rendimiento/bitacora-05-06.md).
- **Origen:** segunda mitad de la subfase 5.6 del plan; alcance 6 y criterio de término de la épica [doc].
- **Tipo:** medición y documentación. **Sin código de la aplicación, sin migración** [inferido de D2 = A; ver D2].
- **Depende de:** 05-00, 05-01, 05-02, 05-03 y 05-07 `Terminadas` [doc]. **Orden con la 14-07:** ~~ver D7~~ la 05-06 va antes (D7, decisión del desarrollador).
- **Versión en producción:** **`v14.5-abono-edicion`** (`a9c2c93`, un `Starting uWSGI` a las 20:14:07 del 2026-12-01) según el registro [doc, `registro-pendientes.md:6`]. **No** `v5.2-consultas-por-fila`, como dice el encargo (aviso 1 del análisis). Se confirma con `git describe --tags --exact-match` en el paso 1.
- **RDA relacionadas:** RDA-004 (CPU de consola: 100 s diarios), RDA-007 (un despliegue, un propósito), RDA-014 (05-04 y 05-05 sin uso), RDA-021 (día 0, sin esperas), RDA-022 (gravedad; la 14-07 deriva de un hallazgo Crítico).
- **Hallazgos que toca:** AUD-04-004 (desconexiones por ruta, nota final) y AUD-01-008 (ya Resuelto; solo cifra final). AUD-05-035: ver D6.
- **Cambio de esquema:** ninguno.
- **Respaldo, etiqueta y despliegue:** **si D2 = A:** sin respaldo, sin etiqueta y sin despliegue (como la 05-00). Retroceso: no aplica.
- **Archivos que tocará la ejecución:** `_planificacion/` (iteración, evidencia nueva `evidencia-05-rendimiento/evidencia-05-06.md`, bitácora, definición de la épica, registro, `linea-base-produccion.md` sección 10, `auditoria-tecnica.md` nota de AUD-04-004) y, si D6 lo incluye, `docs/operacion/arranque-en-frio.md`. **Sin** `pedidos/`, `scripts/`, `settings.py` ni `requirements.txt`.

## Objetivo

Repetir la medición de la 05-00 con el mismo método, las mismas tres vistas y las mismas cuatro complementarias, y dejar escrita la comparación «antes» (05-00) y «después» (código de la épica en producción). Con eso se decide si la Épica 05 se cierra y con qué lectura del criterio de término (D1).

## Qué se compara [doc salvo donde se indique]

**Vistas fijas (2026-11-30):** detalle de pedido `GET /N/`, listado `GET /pedidos/lista/`, trabajo semanal `GET /pedidos/trabajo-semanal/`. **Complementarias:** panel `GET /`, estadísticas de pagos, detalle de pago, formulario de pago (con y sin pedido). Admin de pedidos fuera.

| Medida | «Antes» (05-00) | «Después» que ya existe | Falta |
| :----- | :-------------- | :---------------------- | :---- |
| Consultas, réplica (1.049 pedidos, 49 deudores) | `consultas-replica-05-00.txt`: detalle 9 / 10 / 13; listado 5; semanal 8; estadísticas 104; detalle de pago 8; formulario 9 y 6; panel 5 de día | `consultas-replica-05-02.txt` (código `v5.2`): detalle 6 / 7 / 10; listado 5; semanal 8; estadísticas 6; detalle de pago 6; formulario 7 y 6 | Repetir con el código que corre hoy (`v14.5`), misma réplica (D5) |
| Tiempo de la réplica (ms, mediana) | detalle 11 / 13 / 16; listado 12; semanal 23 | detalle 10 / 11 / 14; listado 12; semanal 23 | Ídem |
| `response-time` en producción (solo 200; mediana · p95 · máx) | detalle 0,114 · 0,392 · 2,2 (n 969); listado 0,105 · 0,827 · 5,659 (n 884); semanal 0,145 · 0,739 · 1,906 (n 144) | **Ninguno** | Toda la parte B de producción |
| 499 por ruta | 16 en 3.518 (listado 5/893, detalle 1/971, semanal 2/146, panel 2/81, formulario 1/88) | **Ninguno** | Ídem |
| Arranques | 35 en la ventana (22 con clic, 13 solos) | Día 0 de la 05-01 (`aplicacion_lista=0.33s`) y de la 05-02 (`0.60s`), un dato cada uno | Arranques desde el 2026-12-01 (D3) |

**Ventana «antes»:** 2026-10-28 a 2026-11-30, `v14.4-fecha-entrega`. **Ventana «después»:** desde el `Starting uWSGI` de la 05-02 (2026-12-01 14:11:37, hora de Chile; 17:11:37 UTC) hasta la hora de la lectura (D3). Incluye el despliegue de la 14-06 a las 20:14:07, que no toca las tres vistas por diseño [inferido; se comprueba con `git diff --stat v5.2-consultas-por-fila v14.5-abono-edicion` en el paso 2].

## Cuánto dato habrá (declarado antes de medir) [cálculo con cifras de la 05-00]

- Ritmo de la 05-00: 3.518 peticiones en 34 días ≈ 103 por día; detalle ≈ 29, listado ≈ 26, semanal ≈ 4 por día.
- Desconexiones: 16 en 34 días ≈ 0,47 por día. **Para llegar al umbral de 20 harían falta ≈ 43 días**; en las tres vistas, 8 en 34 días ≈ 0,24 por día.
- Con una lectura a 1 a 7 días del despliegue se esperan **de 0 a 3 desconexiones** en total: **no concluyente por ruta**, como dice el criterio de término. La tasa del día 0 vale solo como referencia.
- Tiempos: con 7 días, n ≈ 200 en detalle y listado (comparable) y **n ≈ 28 en trabajo semanal** (la mediana sirve; el p95 depende de 1 o 2 respuestas). Con 1 día, el trabajo semanal tendría n ≈ 4 y no se compara (D4).
- **Límite declarado para la lectura del 2026-12-02 (cambio del 2026-12-01) [inferido]:** peticiones por día ≈ 29 detalle de pedido, 26 listado, 4 trabajo semanal, 2,4 panel, 2,6 formulario de pago. Con un día hábil **solo el detalle de pedido y el listado llegan a n ≥ 20**; el trabajo semanal necesitaría ≈ 5 días y el panel y los formularios ≈ 8. Las demás quedan con mediana y `no_comparable` en p95 y máximo (D4). No se promete otra lectura.

## Decisiones pendientes del desarrollador (`PENDIENTE_DESARROLLADOR`)

| # | Tema | Opciones | Recomendada |
| :- | :--- | :------- | :---------- |
| D1 | **Aviso 5: cómo se lee «reducción en las tres vistas»**, si el listado y el trabajo semanal no recibieron cambios (05-02 no los tocó; 05-03 cerró con cero índices; páginas de 12 y 23 ms en la réplica) | **A. Literal:** sin reducción en las tres, la épica no cumple su criterio; queda abierta o se cierra «incumplida». **B. Por vista intervenida:** reducción medida donde hubo cambio (detalle de pedido; y las complementarias estadísticas, detalle de pago y formulario); en las vistas sin cambio, **«sin empeoramiento» con el mismo método** más la medición que justificó no intervenir (05-02 sin N+1, 05-03 bajo 5 ms). Se precisa el texto del criterio en la definición, tachando el anterior. **C. Cierre con salvedad:** se mide todo, se declara «cumple en 1 de 3» y lo que falte pasa al disparador de la 13-03, sin cambiar el texto del criterio | **B.** El plan pide «no indexar por reflejo» y la 05-03 dejó escrito que no había nada que ganar; exigir una reducción donde no hay causa obligaría a un cambio sin propósito (RDA-007). A deja la épica sin salida; C deja un criterio que nadie va a cumplir. **No contradice ninguna RDA** (el criterio es de la definición, no de una RDA) [doc] |
| D2 | ¿Hay despliegue? | **A. Solo medición y documentación**, sin etiqueta; «día 0 del despliegue» se lee como «lectura del registro desde el último despliegue con código de la épica» (`v5.2`, 2026-12-01 14:11:37). **B. Un despliegue propio** (no hay nada que desplegar: no existe un cambio pendiente de la épica) | **A.** Ningún cambio de la épica está sin desplegar [doc]; un Reload sin propósito agregaría un arranque a la muestra. Lo dispararía solo un cambio nuevo (otro propósito → otra iteración, RDA-007) |
| D3 | Ventana «después» | **A.** Desde el `Starting uWSGI` de la 05-02 hasta la lectura, en **una** lectura (RDA-021), el día que el desarrollador elija. **B.** Solo desde la 14-06 (20:14:07). **C.** Esperar a juntar n parecido a la 05-00 (≈ 34 días) | **A**, leyendo **no antes del 2026-12-08** si se quiere n ≈ 28 en trabajo semanal, y **antes del 2026-12-13** (renovar la web app el mismo día de la lectura). C contradice RDA-021 (sin esperas); B tira 6 horas de datos del código de la épica |
| D4 | Qué se compara con n chico | **A.** Mediana siempre; p95 y máximo solo con n ≥ 20; con n < 20 se informa «no comparable». **B.** Las tres cifras siempre, con su n | **A.** Evita conclusiones con 1 o 2 respuestas (p95 del trabajo semanal) |
| D5 | Consultas «después» | **A.** Correr de nuevo `scripts/diagnostico/consultas_por_pagina.py` en modo réplica con el código vigente (`v14.5`), **misma réplica** (volcado del 2026-11-27, 1.049 pedidos) y **de día** (el panel cambia de noche, AUD-02-003). **B.** Usar `consultas-replica-05-02.txt` como «después» | **A.** La 14-06 cambió código después de esa corrida; con la misma réplica se cumple «mismo volumen declarado». Si la réplica se refrescó, se declara el volumen nuevo y la comparación vale solo como referencia |
| D6 | Pendientes que arrastra la épica | **A.** Entra aquí la **lectura** banner UTC frente a prefijo de `server.log` (`arranque-en-frio.md` 2.3 lo dejó «para la 05-06») y la **corrección** de `docs/operacion/arranque-en-frio.md` (aviso 2 de la 05-07). Queda **fuera**: el candidato sin número del PDF (necesita RDA y otro propósito) y AUD-05-035 (se anota si los registros aún cubren el 2026-10-27; si no, se propone dejarlo «no verificable»). **B.** Todo fuera; la 05-06 solo compara | **A.** Es documentación y una lectura que se hace con la misma consola; no despliega nada (RDA-007 no aplica). Los registros de la 05-07 empezaban el 2026-11-01 [doc]: el 2026-10-27 probablemente ya rotó [inferido] |
| D7 | Orden frente a la 14-07 | **A.** La 14-07 primero (sigue de un hallazgo Crítico, RDA-022); la 05-06 después, con la lectura de D3. **B.** La 05-06 primero | **A.** El registro ya fija la 14-07 como siguiente [doc]; la 05-06 no compite con ella por la consola si se hacen en días distintos (RDA-004) |

## Decisiones resueltas (2026-12-01, hora de Chile) [dicho]

| # | Decisión | Efecto |
| :- | :------- | :----- |
| D1 | **B**, por vista intervenida | Reducción medida donde hubo cambio; ~~«sin empeoramiento» en listado y trabajo semanal~~ **(2026-12-03, D8) comparación con el mismo método en listado y trabajo semanal**, con la medición de la 05-02 y la 05-03. **D8:** el listado da una diferencia observada, no concluyente; D1 = B se cierra con salvedad para el listado |
| D2 | **A**, solo medición | Sin respaldo, etiqueta ni despliegue |
| D3 | La ventana parte del **último despliegue que toque las siete pantallas** | Es la 05-02: 14:11:37 Chile = 17:11:37 UTC del 2026-12-01. La 14-06 no las toca [código, `git diff --stat`]. Una sola lectura ~~entre el 2026-12-08 y el 2026-12-13~~ el **2026-12-02 al cierre del día laboral** (cambio del 2026-12-01 [dicho]; ninguna regla fija la fecha: RDA-021 admite la lectura a demanda y «no concluyente» con pocos datos) |
| D4 | Mediana siempre; p95 y máximo solo con n ≥ 20 | Implementado en el comando `pantalla` de la evidencia |
| D5 | Repetir el script en la misma réplica, de día, con el código actual | Parte A de la evidencia |
| D6 | Entran la corrección de `arranque-en-frio.md` y la comparación UTC; el PDF va aparte; AUD-05-035 se **propone** «no verificable», sin cerrarlo | Corrección hecha; comparación en B0; registro más antiguo en B4 |
| D7 | **La 05-06 va antes que la 14-07** (contra la recomendación A del agente) | Si la 14-07 despliega antes de la lectura y toca alguna de las siete pantallas, **parte la ventana**: la lectura empieza en su `Starting uWSGI`. Si no las toca, su Reload es un arranque más. **Condición previa a la lectura:** comprobarlo antes de B0 |

## Tablas «después» (2026-12-03: partes A y B informadas [consola])

| Pantalla | Consultas réplica antes (05-00) → después | `response-time` antes (mediana · p95 · máx, n) → después | 499 antes → después |
| :------- | :---------------------------------------- | :------------------------------------------------------- | :------------------ |
| Detalle de pedido | 9 / 10 / 13 → **6 / 7 / 10** | 0,114 · 0,392 · 2,2 (969) → **0,111 · 0,295 · 0,464 (136)** | 1 de 971 → **0 de 136** |
| Listado | 5 → **5** | 0,105 · 0,827 · 5,659 (884) → **0,154 · 0,735 · 6,905 (105)**; diferencia de mediana observada, no concluyente | 5 de 893 → **1 de 106** |
| Trabajo semanal | 8 → **8** | 0,145 · 0,739 · 1,906 (144) → **0,120 · 0,312 · 0,658 (21)** | 2 de 146 → **0 de 21** |
| Panel | 11 (noche; 5 de día) → **no comparable (corrida de noche)** | 0,442 · 1,792 · 5,288 (62) → **0,213 · no comparable · no comparable (9)** | 2 de 81 → **0 de 9** |
| Estadísticas de pagos | 104 → **6** | sin valor (1) → **sin datos (0)** | 0 de 1 → **0 de 0** |
| Detalle de pago | 8 → **6** | no informado (3) → **sin datos (0)** | 0 de 3 → **0 de 0** |
| Formulario de pago (con / sin pedido) | 9 / 6 → **7 / 6** | 0,120 · 1,114 · 6,643 (87, suma) → **con pedido 0,140 · no comparable · no comparable (13); sin pedido sin datos (0)** | 0 de 81 / 1 de 7 → **0 de 13 / 0 de 0** |

Total de la ventana: 3 × 499 en 457 peticiones (2 en `GET /pedidos/nuevo/`, fuera de las siete pantallas). **3 < 20: no concluyente por ruta.** Veredicto por vista en la [bitácora de cierre](../../99_bitacora/epica-05-rendimiento/bitacora-05-06-cierre.md).

Consultas «después» [consola, 2026-12-01 22:29, parte A de la [evidencia](evidencia-05-rendimiento/evidencia-05-06.md)]: iguales al cierre de la 05-02 en todas las filas comparables. Los ms de la réplica son indicativos y no entran en el veredicto.

**Límite del panel (2026-12-01) [inferido]:** la bitácora de la 05-00 dejó pendiente «la corrida limpia del panel antes de las 21:00»: el «antes» (11) salió de una corrida nocturna y el 5 «de día» venía de fábrica. **11 → 5 no se presenta como reducción.** Ninguna de las tres vistas depende del panel.

## Pasos de ejecución (suponen D1 = B, D2 = A, D3 = A, D4 = A, D5 = A, D6 = A, D7 = A)

**Parte A · réplica (la ejecuta el desarrollador; solo lectura).**

1. **El desarrollador corre** el script de consultas en modo réplica, de día, sobre `main` con `v14.5` (D5), y entrega el archivo `consultas-replica-05-06.txt` (mismo formato). *Por qué:* «mismo método»; la réplica tiene datos reales y la corre el desarrollador (`AGENTS.md`, sección 10).

**Parte B · producción (la ejecuta el desarrollador; solo lectura; [PA · Bash]).** Con los comandos de [evidencia-05-06](evidencia-05-rendimiento/evidencia-05-06.md), que el agente crea al ejecutar copiando los de `evidencia-05-rendimiento/evidencia-05-00.md` (A, B1, B2, C1, C2, C4, C5, D1, D2) con un solo cambio: un filtro de fecha (`DESDE_UTC` para `access.log`, `DESDE_CL` para `server.log`). El agente prueba el filtro en local con líneas inventadas antes de entregarlo.

2. `git describe --tags --exact-match` (confirma la versión; D2: no hay checkout) y, **en local**, `git diff --stat v5.2-consultas-por-fila v14.5-abono-edicion` para saber si la 14-06 tocó alguna de las siete pantallas.
3. Ventana y archivos (A1), con la fecha del registro más antiguo que queda (para AUD-05-035, D6).
4. Peticiones y 499 por ruta desde `DESDE_UTC` (B1, B2 y C1): `TOTAL`, las siete pantallas y las rutas con desconexión.
5. `Broken pipe`, `SIGPIPE` y `write error` desde `DESDE_CL` (C2).
6. `response-time` por ruta (C4) con n, mediana, p95 y máximo; respuestas de más de 2 s y si caen en un arranque (C5).
7. Arranques desde `DESDE_CL` (`arranque-en-frio.md`, sección 5): con o sin clic, `aplicacion_lista`, `ready_in`, primera respuesta; y, para **un** arranque, la hora UTC del banner frente a su prefijo (D6).
8. CPU del Dashboard antes y después (parte F de la 05-00).

**Parte C · cierre documental (agente).**

9. Tabla antes/después por pantalla (consultas, tiempo de réplica, `response-time`, 499 con denominador), con n y la regla de D4. Veredicto por vista según D1.
10. Si D6 = A: corregir `docs/operacion/arranque-en-frio.md` (2.3 y 2.4: prefijo de `server.log` en hora de Chile, banner en UTC, con la cifra medida en el paso 7).
11. `linea-base-produccion.md` (sección 10, columna «05-06»), nota de AUD-04-004, definición de la épica (criterio y estado), registro.

## Comandos que se guardan y repiten (sin IP ni cadena de consulta)

- Los de `evidencia-05-rendimiento/evidencia-05-00.md`, partes A, B1, C1, C2, C4 y C5, **tal cual**, más el filtro de fecha. Siguen recortando `?…` y cambiando números por `N`; ninguno imprime IP.
- El de arranques de `arranque-en-frio.md`, sección 5, con `DESDE_CL` (es el que se usó en el día 0 de la 05-01 y la 05-02).
- `git describe --tags --exact-match`.
- Se guardan en `evidencia-05-rendimiento/evidencia-05-06.md` con su fecha, para que la 13-03 los repita sin rediseñarlos.

## Criterios de cierre (medibles)

| # | Criterio |
| :- | :------- |
| 1 | Tabla de consultas antes/después en la réplica para las siete pantallas, con el volumen declarado (D5) |
| 2 | Tabla de `response-time` antes/después de las siete pantallas, con n de respuestas 200, aplicando D4; respuestas de más de 2 s clasificadas (arranque o no) |
| 3 | 499 por ruta con denominador en la ventana «después»; declarado **no concluyente** si hay menos de 20 en la ventana |
| 4 | Arranques de la ventana «después» con o sin clic y su primera respuesta; cifra del desfase banner/prefijo (si D6 = A) |
| 5 | Veredicto por vista según D1, con el texto del criterio de término alineado en la definición (tachando el anterior) |
| 6 | `git describe` en producción informado; `git diff --stat` de la iteración solo con `_planificacion/` (y `docs/operacion/arranque-en-frio.md` si D6 = A) |
| 7 | Cuota de CPU del Dashboard informada (antes y después) |
| 8 | Definición de la épica, registro, `linea-base-produccion.md` y AUD-04-004 alineados; si todo cumple, la Épica 05 pasa a `Terminada` |

## Día 0

**No aplica si D2 = A**: no hay despliegue. Si el desarrollador elige B, esta sección se redacta antes de ejecutar (respaldo, etiqueta, un Reload, `error.log`), y el retroceso sería la versión que esté en producción ese día.

## Regresiones

- **Ninguna pasa a verde.** R8 y R9 (AUD-02-003) siguen en fallo esperado; se corrigen en la 06-01. Valor vigente: `expected failures=2` [doc, `pruebas.md`]. Esta iteración no corre la suite (no toca código).

## Riesgos

- **Ventana corta:** pocas peticiones en trabajo semanal y casi ninguna desconexión; lo cubre D4 y la regla del umbral.
- **Comparar códigos distintos:** la ventana «después» mezcla `v5.2` y `v14.5`. Si la 14-06 tocó una de las siete pantallas (paso 2), esa pantalla se compara solo desde la 14-06 o se marca.
- **Arranques dentro de la ventana:** los tiempos de más de 2 s de un arranque solo suben el p95 sin relación con la épica; se separan (C5), como en la 05-00.
- **CPU de la consola:** los comandos son livianos (5 % del Dashboard en la 05-00); hacerlos en un día distinto de la 14-07.
- ~~**Expiración de la web app (2026-12-13):** si la lectura cae cerca, renovar antes de leer.~~ (2026-12-01) Renovada hasta el 2027-01-01 [dicho]: ya no condiciona la lectura.

## Qué NO incluye

- Cambios de código, índices, el PDF de cotización (candidato sin número, con RDA propia) ni AUD-05-036 (Épica 14).
- Métricas del navegador (Épica 08).
- Seguimiento posterior de la tendencia (13-03, opcional).
