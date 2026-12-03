# Bitácora 05-00 · Evidencia de producción (partes A a D)

- **Fecha:** 2026-11-30
- **Agente:** Claude Code (Sonnet 5.5)
- **Estado final:** En revisión (tramo documental). **La iteración 05-00 sigue Pendiente:** faltan el script, la medición en fábrica y en la réplica (parte E) y la bitácora de cierre; no hay etiqueta ni despliegue.
- **Base:** `main` en `b4e020a`, árbol limpio al empezar.
- **Alcance de este tramo:** **solo documentos.** Sin código, migraciones, pruebas, commit, etiqueta ni consultas a bases o servidor. No se leyó ningún respaldo ni `.env`. Ninguna cifra de este archivo la obtuvo el agente: las dio el desarrollador desde la consola de PythonAnywhere (`AGENTS.md`, sección 6).
- **Rótulos:** **[consola]** cifra que el desarrollador sacó de los registros de producción y pasó al agente (2026-11-30); **[dicho]** decisión o dato dicho por el desarrollador, sin salida; **[inferido]** cálculo o conclusión del agente, no comprobada en el servidor; `PENDIENTE_DESARROLLADOR` no consta y no se inventó. «No informado» = el desarrollador no lo pasó.
- **Privacidad:** solo conteos, tiempos y rutas normalizadas (`N` en lugar del número). Sin IP, sin cadena de consulta, sin nombres, teléfonos ni montos (AUD-04-003; `AGENTS.md`, 7.4).

## Resumen

El desarrollador entregó el resultado de las partes A a D de [evidencia-05-00](../../10_epicas/epica-05-rendimiento/evidencia-05-rendimiento/evidencia-05-00.md) **como cifras ya resumidas** (no pegó las tablas crudas de cada comando). Con ellas, y con cuatro decisiones del mismo día, quedan fijadas las tres vistas, el umbral para concluir sobre las desconexiones y el resultado sobre la premisa de la épica:

- **Las tres vistas son detalle de pedido, listado de pedidos y trabajo semanal** (971, 893 y 146 peticiones). El panel pasa a complementaria. Son **siete** pantallas en total; el admin de pedidos queda fuera (0 peticiones, «sin uso»).
- **Desconexiones: 16 en 3.518 peticiones (0,45 %)** del 2026-10-28 al 2026-11-30. Con el umbral de 20, **la premisa «desconexiones concentradas en el listado de pedidos» queda «no concluyente por ruta»**: no hay evidencia de que el listado las concentre, pero tampoco hay eventos suficientes para descartarlo ni para señalar otra ruta.
- **Tiempo de respuesta:** las tres vistas responden con mediana de 0,10 a 0,15 s. Las 6 respuestas del listado de más de 2 s coinciden con arranques sin clic de recarga.
- **Arranques:** 35 en la ventana; 22 tras un clic de recarga (primera respuesta de 0,15 a 1,1 s) y 13 solos (primera petición de 4,5 a 8,0 s, mediana ≈ 5,5 s; un atípico de 56,8 s el 2026-11-23, sin explicar). Un solo 502.
- **Cuatro hallazgos nuevos:** AUD-05-032 a AUD-05-035 (arranque en frío, PDF de cotización, acceso y atribución de AUD-04-002).
- **Dos puntos de los datos no cuadran entre sí** y se dejan marcados, no resueltos (sección «Salvedades»).

## Decisiones del desarrollador [dicho, 2026-11-30]

| # | Decisión | Dónde queda |
| :- | :------- | :---------- |
| 1 | **Tres vistas:** detalle de pedido, listado de pedidos y trabajo semanal. **Complementarias:** panel, estadísticas de pagos, detalle de pago y formulario de pago (siete pantallas). El admin de pedidos queda fuera, anotado «sin uso» | [iteracion-05-00](../../10_epicas/epica-05-rendimiento/iteracion-05-00-medicion-inicial-del-servidor.md) (D8), [definicion-epica-05](../../10_epicas/epica-05-rendimiento/definicion-epica-05.md) |
| 2 | **Umbral 20:** no se concluye con menos de 20 desconexiones en la ventana. 16 < 20, así que la premisa queda «no concluyente por ruta» | Ídem (D9) |
| 3 | **Parte G (conteo de consultas en el servidor 8001 con Playwright) fuera** de la 05-00 | Ídem (D10) |
| 4 | **Parte F (CPU del Dashboard):** «pendiente de dato»; no se inventan cifras | [evidencia-05-00](../../10_epicas/epica-05-rendimiento/evidencia-05-rendimiento/evidencia-05-00.md), parte F (D11) |

## Ventana y volumen

| Dato | Valor | Rótulo |
| :--- | :---- | :----- |
| Ventana de los registros | 2026-10-28 a 2026-11-30 (34 días) | [consola] la fecha de inicio y término; el número de días es [inferido] |
| Peticiones, sin estáticos | 3.518 | [consola] |
| Desconexiones (499 de `access.log`) | 16 | [consola] |
| Equivalencia | Los 499 son los `Broken pipe` y los `OSError: write error`, y coinciden por día y por ruta | [consola] (según el desarrollador) |
| Desconexiones por día | unas 0,47 (16 en 34 días) | [inferido]; la línea base era 0,44 por día (39 en 89 días) y 0,69 del 2026-10-24 al 2026-11-18 (`linea-base-produccion.md`, sección 8) |
| Tasa global de 499 | 0,45 % | [consola] |
| Archivos de registro, formato de las líneas, cobertura de `response-time`, días con líneas (A1 a A4) | No informado | — |

## Peticiones y desconexiones por ruta

Ventana 2026-10-28 a 2026-11-30. Peticiones y desconexiones: [consola]. Tasa: [inferido] (desconexiones ÷ peticiones).

| Pantalla | Ruta normalizada | Papel | Peticiones | Desconexiones | Tasa |
| :------- | :--------------- | :---- | ---------: | ------------: | ---: |
| Detalle de pedido | `GET /N/` | **Vista (1.ª)** | 971 | 1 | 0,10 % |
| Listado de pedidos | `GET /pedidos/lista/` | **Vista (2.ª)** | 893 | 5 | 0,56 % |
| Trabajo semanal | `GET /pedidos/trabajo-semanal/` | **Vista (3.ª)** | 146 | 2 | 1,37 % |
| Formulario de pago | `GET /pagos/ingresar/` y `/pagos/ingresar/N/` | Complementaria | 88 | 1 | 1,14 % |
| Panel | `GET /` | Complementaria | 81 | 2 | 2,47 % |
| Detalle de pago | `GET /pagos/detalle/N/` | Complementaria | 3 | 0 | sin significado (n = 3) |
| Estadísticas de pagos | `GET /pagos/estadisticas/` | Complementaria | 1 | 0 | sin significado (n = 1) |
| Admin, lista de pedidos | `GET …/pedidos/pedido/` | Fuera (sin uso) | 0 | 0 | — |
| **Subtotal de las siete** | | | **2.183** | **11** | **0,50 %** |
| Otras rutas (no informadas) | | | 1.335 | 5 | 0,37 % |
| **Total** | | | **3.518** | **16** | **0,45 %** |

**Lectura [inferido]:**

- Las tres vistas se fijan por volumen: entre las siete pantallas de la lista, detalle (971), listado (893) y trabajo semanal (146) son las tres más pedidas; el formulario de pago (88) y el panel (81) quedan debajo. La propuesta de partida (panel, listado y trabajo semanal) se cambió por esto.
- **Cinco de las 16 desconexiones ocurrieron en rutas que no están entre las siete** y no se informó cuáles. El subtotal y «otras rutas» salen por resta (3.518 − 2.183 y 16 − 11).
- Las tasas más altas (panel 2,47 %, trabajo semanal 1,37 %, formulario de pago 1,14 %) salen de 1 a 2 eventos: **son ruido**, no una concentración.
- **No se informó** cuántas de las 16 son `SIGPIPE`, ni cómo se atribuyó cada desconexión a una ruta (si la línea de `Broken pipe` de `server.log` trae la ruta o se cruzó por el segundo con `access.log`, evidencia A2 y C3). El desarrollador dice que coinciden por día y por ruta.

## Conclusión sobre la premisa

| Pregunta (iteración, alcance B.4 y criterio 3) | Respuesta |
| :--------------------------------------------- | :-------- |
| ¿Alcanzan los eventos para concluir? | **No.** 16 desconexiones < 20 (umbral decidido el 2026-11-30) |
| ¿Se concentran las desconexiones en el listado de pedidos? | **No hay evidencia de que lo hagan** (5 de 16, con 893 de 3.518 peticiones), **pero con 16 eventos no se concluye**: queda **«no concluyente por ruta»** |
| ¿Se concentran en otra ruta? | **No se puede decir** por la misma razón: 1 a 2 eventos por ruta |
| ¿Qué respalda la frase del plan («página que tarda lo suficiente como para que el usuario recargue»)? | El listado respondió con mediana de 0,105 s y p95 de 0,827 s. Sus 6 respuestas de más de 2 s coinciden con arranques sin clic de recarga [consola]. Con esos números, el tiempo del listado ya cargado **no** explica las desconexiones [inferido] |

La épica no depende de la premisa: la 05-01, la 05-02 y la 05-03 siguen justificadas por sus propias cifras. La 05-06 compara la tasa por ruta del día 0 contra esta; con tan pocos eventos, **solo vale como referencia** (RDA-021, criterio de término de la épica).

## Tiempo de respuesta (`response-time`, solo respuestas 200)

Fuente: [consola]. Unidad: segundos (los valores, de 0,1 a 6,6, son coherentes con segundos) [inferido]. El número de respuestas con tiempo por ruta (n) y la cobertura del campo (A3) **no se informaron**.

| Pantalla | Mediana | p95 | Máximo | Observación |
| :------- | ------: | --: | -----: | :---------- |
| Detalle de pedido | 0,114 | 0,392 | 2,2 | |
| Listado de pedidos | 0,105 | 0,827 | 5,659 | 6 respuestas de más de 2 s, todas en arranques sin clic de recarga |
| Trabajo semanal | 0,145 | 0,739 | 1,906 | |
| Panel | 0,442 | 1,792 | 5,288 | |
| Formulario de pago | 0,120 | 1,114 | 6,643 | El máximo es **anterior a la 14-01** (AUD-05-011, selector de pedidos) |
| Estadísticas de pagos | — | — | — | n = 1: sin valor |
| Detalle de pago | No informado | — | — | 3 peticiones |
| Admin, lista de pedidos | — | — | — | Sin peticiones |

- **Afirmación informada [consola]:** fuera de los arranques sin clic de recarga, ninguna de las tres vistas superó 2 s. **Ver la salvedad 1:** el máximo del detalle de pedido es 2,2 s.
- El panel es la pantalla con la mediana más alta (0,442 s) [inferido: comparación de las cifras de la tabla]. La causa no se conoce; el conteo de consultas de la 05-00 (fábrica y réplica) la acotará.

## Arranques y costo de una recarga (alcance E)

Fuente: [consola], salvo lo marcado. **Sin haber provocado ninguna recarga.**

| Medida | Valor | Rótulo |
| :----- | :---- | :----- |
| Arranques (`Starting uWSGI`) en la ventana | 35 | [consola] |
| …precedidos de un clic de recarga | 22 (63 %) | [consola]; el porcentaje es [inferido] |
| …primera respuesta tras el arranque con clic | 0,15 a 1,1 s (mediana y máximo por separado: No informado) | [consola] |
| …sin clic (hibernación u otro reinicio) | 13 (37 %) | [consola]; el porcentaje es [inferido] |
| …primera petición tras el arranque solo | 4,5 a 8,0 s, mediana ≈ 5,5 s | [consola] |
| …atípico | 56,8 s el 2026-11-23, **sin explicar** (no consta si es uno de los 13: salvedad 3) | [consola] |
| Respuestas 502 en la ventana | 1 (no consta si coincide con un arranque) | [consola] |

**Comparación con la cifra de referencia del 2026-10-27** ([auditoria-tecnica](../../00_producto/auditoria-tecnica.md), AUD-04-002 y AUD-04-005: 2 recargas, unos 10 s de 502, primera respuesta de 5,6 a 9 s, anteriores a la 04-05, 04-07, 04-09 y 14-04):

- **Los arranques con clic de recarga de hoy no se parecen a esa referencia:** primera respuesta de 0,15 a 1,1 s, y un solo 502 en toda la ventana, frente a «unos 10 s de 502 por recarga» [consola, doc].
- **Los arranques solos sí se parecen:** 4,5 a 8,0 s frente a 5,6 a 9 s [consola, doc]. Junto con el hallazgo AUD-05-035 (los dos arranques del 2026-10-27 no tuvieron clic de recarga), esto sugiere que la «lentitud de una recarga» de la Auditoría 04 fue en realidad el costo de un **arranque en frío** [inferido]. No se confirma sin ver D1 y D2 de esos dos arranques (salvedad 2).
- **Para la 05-01:** el «antes» es la mediana de los arranques solos (≈ 5,5 s, de 4,5 a 8,0 s). La mediana de los arranques con clic no se informó.

## Hallazgos nuevos (propuestos, RDA-022)

Detalle y gravedad en [auditoria-tecnica](../../00_producto/auditoria-tecnica.md), Auditoría 05, AUD-05-032 a AUD-05-035. **Gravedad propuesta por el agente; la decide el desarrollador.**

| ID | Gravedad | Hallazgo | Fuente |
| :- | :------- | :------- | :----- |
| AUD-05-032 | Media (propuesta) | Arranque en frío de 4,5 a 8,0 s en 13 arranques solos (un atípico de 56,8 s). Enlaza AUD-04-005 | [consola] |
| AUD-05-033 | Baja (propuesta) | Descarga del PDF de cotización: 12 de 15 respuestas de más de 2 s, máximo 12,2 s | [consola] (según el pedido del desarrollador) |
| AUD-05-034 | Baja (propuesta) | Acceso (login) de 1 a 2,7 s; causa probable el cálculo del hash de la contraseña | [consola] (ídem); causa [inferido] |
| AUD-05-035 | Baja (propuesta), documental | Los arranques del 2026-10-27 (14:35:47 y 14:42:44) no tuvieron clic de recarga: la atribución de AUD-04-002 a recargas del cliente no está respaldada | [consola] (ídem) |

AUD-04-002 **no se reabre** (cerrado por decisión del 2026-11-27); AUD-05-035 solo deja constancia.

## Salvedades y puntos por confirmar (`PENDIENTE_DESARROLLADOR`)

1. **Detalle de pedido: máximo de 2,2 s frente a «ninguna vista superó 2 s fuera de arranques solos».** O ese 2,2 s también cae en un arranque sin clic, o la frase no vale para el detalle. Dímelo y lo corrijo; mientras tanto, ambas cifras constan tal como llegaron.
2. **Ventana frente a AUD-05-035.** La ventana informada empieza el 2026-10-28 y los dos arranques de AUD-05-035 son del 2026-10-27. No consta si la lectura de `server.log` (D1) cubría el 2026-10-27 ni si esos dos arranques están entre los 35. Como la afirmación se sostiene en que **no hubo** `received message 0 from emperor` antes de ellos (patrón cuyo prefijo «no está probado», evidencia D1), conviene confirmar también que el patrón sí encuentra los clics de los otros 22.
3. **Atípico de 56,8 s.** El rango «4,5 a 8,0 s» de los 13 arranques solos lo excluye; no consta si es el decimocuarto de ese grupo (no cuadra con 13) o si pertenece a los 13 y el rango es de los demás. Se informa aparte, «sin explicar».
4. **No informado** (no se inventó): archivos y fechas de los registros (A1); muestras recortadas del formato (A2); cobertura de `response-time` (A3); días con líneas (A4); ranking de rutas (B1; **no consta si hay una ruta fuera de las siete más pedida que el trabajo semanal**, pregunta 3 de B3); n por ruta del tiempo de respuesta; tiempo del detalle de pago (3 peticiones); cuáles son las rutas de las 5 desconexiones restantes; cuántas son `SIGPIPE`; cómo se atribuyó cada desconexión a una ruta; mediana y máximo de las primeras respuestas de los arranques con clic; si el único 502 coincide con un arranque; lista de los 35 arranques con su hora; ventana, ruta y denominadores de AUD-05-033 y AUD-05-034; **CPU del Dashboard (parte F)**.
5. **Parte E** (consultas en la réplica): sin comando todavía; el script no existe.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `_planificacion/99_bitacora/epica-05-rendimiento/bitacora-05-00-produccion.md` | Nuevo (este archivo) |
| `../../10_epicas/epica-05-rendimiento/evidencia-05-rendimiento/evidencia-05-00.md` | Partes A a D completadas con lo informado, separando [consola], [dicho] e [inferido]; parte F «pendiente de dato»; ocho pantallas pasan a siete |
| `_planificacion/00_producto/linea-base-produccion.md` | Sección 10 nueva: solo cifras de producción y referencia a la evidencia |
| `_planificacion/10_epicas/epica-05-rendimiento/definicion-epica-05.md` | Tres vistas, siete pantallas, umbral, premisa y parte G retirada |
| `_planificacion/10_epicas/epica-05-rendimiento/iteracion-05-00-medicion-inicial-del-servidor.md` | Decisiones D8 a D11; siete pantallas; sin parte G; pasos 2 a 4 hechos |
| `_planificacion/00_producto/auditoria-tecnica.md` | AUD-05-032 a AUD-05-035 y su nota de origen. **Ningún estado existente cambia** |
| `_planificacion/00_producto/registro-pendientes.md` | Iteración activa, próximo hito, pendientes, propuestas del hallazgo e historial |

No se tocaron `AGENTS.md`, `DESIGN.md`, `README.md`, `_planificacion/README.md`, `pedidos/`, `scripts/`, `.claude/`, `.mcp.json` ni `.env`.

## Verificación

- **Pruebas, `check` y `makemigrations --check`:** no se ejecutaron. Este tramo no toca código; se corren al cierre de la iteración (paso 10 de la 05-00).
- **Cifras:** ninguna la midió el agente; los porcentajes y subtotales marcados [inferido] se recalcularon a mano a partir de las cifras informadas (3.518; 16; 2.183 = 893 + 971 + 146 + 81 + 88 + 3 + 1; 11 = 5 + 1 + 2 + 2 + 1; 22 + 13 = 35).
- **Datos personales:** revisado que ninguna tabla traiga nombres, teléfonos, IP, cadenas de consulta ni montos.

## Criterios de aceptación (de la 05-00; solo los que toca este tramo)

- [x] **1. Tres vistas fijadas** (detalle, listado, trabajo semanal) con el conteo de peticiones por ruta; la decisión consta aquí y en `definicion-epica-05.md`. Sin el ranking B1 completo (salvedad 4).
- [ ] 2. Tabla de consultas de las siete pantallas: **no hecha** (falta el script).
- [ ] 3. Tasa de 499 por ruta con denominador, ventana y declaración sobre la premisa: **hecha**, salvo las desconexiones no atribuidas y los `Broken pipe` y `SIGPIPE` por separado (no informados).
- [ ] 4. `response-time` por ruta: **hecho** para cinco de las siete pantallas (las tres vistas, el panel y el formulario de pago); estadísticas de pagos tiene n = 1 y el detalle de pago no se informó; faltan n por ruta y la cobertura del campo.
- [x] **5. Costo de una recarga**, sin provocar ninguna, con la comparación y su salvedad de antigüedad. Falta la mediana de los arranques con clic.
- [x] **6. `linea-base-produccion.md`, sección 10**, con las cifras de producción y la referencia a las consultas.
- [ ] 7 y 8: se verifican al cierre.
- [ ] 9. `definicion-epica-05.md` y `registro-pendientes.md` alineados: **hecho en este tramo**; las notas en la auditoría sobre AUD-04-004, AUD-04-005 y AUD-01-008 quedan para el cierre.
- [x] 10. **Parte G fuera** (D10): no aplica y no impide cerrar.

## Decisiones tomadas

- Las cuatro decisiones del desarrollador del 2026-11-30 (arriba) se registran como **D8 a D11** en la iteración, sin tocar D1 a D7.
- **Los hallazgos nuevos se numeran en la Auditoría 05** (AUD-05-032 a AUD-05-035), el correlativo siguiente al último usado (AUD-05-031), como se hizo con los hallazgos posteriores que no pertenecen a la revisión de la 03-01 (`_planificacion/README.md`, 5.3).
- AUD-05-032 se deja con destino la **05-01** (que ya trata el arranque en frío) en vez de la Épica 14 que fija la RDA-022 para las Media: el desarrollador decide.

## Pendientes y riesgos

- Aclarar las tres salvedades de los datos (arriba).
- Pasar los datos que faltan si se quieren (A1 a A4, B1, n por ruta, CPU del Dashboard).
- **Siguiente paso de la iteración:** escribir `scripts/diagnostico/consultas_por_pagina.py` y medir en fábrica (pasos 5 y 6), cuando el desarrollador lo indique.
- **Riesgo:** las comparaciones de la 05-06 (tasa por ruta, tiempos) parten de **muy pocos eventos** y de cifras resumidas, sin las tablas crudas. Si se quiere repetir el método, conviene guardar el comando exacto que se usó.

## Commit sugerido

`Épica 5 - Iteración 05-00: registra la evidencia de producción (A a D), fija tres vistas y umbral, retira la parte G y abre AUD-05-032 a AUD-05-035; solo documentos` (167 caracteres)
