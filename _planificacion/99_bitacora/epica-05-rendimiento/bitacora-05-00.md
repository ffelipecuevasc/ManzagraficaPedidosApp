# Bitácora 05-00 · Medición inicial del servidor (consolidada y cierre)

- **Fecha:** 2026-11-30
- **Agente:** Claude Code (Sonnet 5.5)
- **Estado final:** En revisión (cierre documental). Qué falta para `Terminada`: ver «Criterios de aceptación».
- **Alcance:** **solo documentos.** Sin código, migraciones, commit, etiqueta ni despliegue. No se consultó producción ni la réplica; no se leyó ningún respaldo ni `.env`. La 05-00 **mide, no corrige**: ninguna cifra de aquí se mejoró.
- **Rótulos:** **[consola]** cifra que el desarrollador sacó de los registros de producción o de su PC y entregó (el agente no vio la salida cruda, salvo los archivos de cifras); **[medido]** cifra que produjo el script en el PC del agente con datos ficticios; **[dicho]** decisión o dato dicho por el desarrollador; **[código]** leído en el repositorio; **[inferido]** cálculo o conclusión del agente, no comprobada; `PENDIENTE_DESARROLLADOR` no consta y no se inventó.
- **Privacidad:** solo conteos, tiempos y rutas con `N`. Sin IP, cadena de consulta, nombres, teléfonos, RUT ni montos (AUD-04-003).

## Índice de las bitácoras y archivos de la iteración

Las bitácoras entregadas **no se editan** (`_planificacion/README.md`, 5.4); esta las reúne y fija qué vale donde difieren.

| Archivo | Qué contiene | Estado |
| :------ | :----------- | :----- |
| [bitacora-05-00-analisis](bitacora-05-00-analisis.md) | Análisis previo (2026-11-28): premisa, método, riesgos | Entregada |
| [bitacora-05-00-produccion](bitacora-05-00-produccion.md) | Evidencia de producción A a D, primera consolidación | Entregada; **superada** en lo que dicen las dos siguientes |
| [bitacora-05-00-correccion](bitacora-05-00-correccion.md) | Corrección de esa evidencia (atípico aparte, desconexiones atribuidas, PDF, acceso, CPU) | Entregada; **superada** en las cifras de arranques por esta |
| [bitacora-05-00-fabrica](bitacora-05-00-fabrica.md) y [consultas-fabrica-05-00.txt](consultas-fabrica-05-00.txt) | Script y consultas por pantalla en modo fábrica | Entregada |
| [bitacora-05-00-replica](bitacora-05-00-replica.md) y [consultas-replica-05-00.txt](consultas-replica-05-00.txt) | Consultas por pantalla sobre la réplica (paso 7) | Entregada |
| [evidencia-05-00](../../10_epicas/epica-05-rendimiento/evidencia-05-rendimiento/evidencia-05-00.md) | Partes A a F con las respuestas del desarrollador | Documento vivo, corregido |
| [iteracion-05-00](../../10_epicas/epica-05-rendimiento/iteracion-05-00-medicion-inicial-del-servidor.md) | La iteración | Documento vivo |
| [linea-base-produccion](../../00_producto/linea-base-produccion.md), sección 10 | Cifras de producción | Documento vivo, corregido |

## Qué reemplaza esta bitácora (arranques de la evidencia)

El 2026-11-30 el desarrollador entregó las cifras completas de los arranques. **Valen estas, no las anteriores:**

| Tema | Decían las bitácoras anteriores | Dice ahora [consola] |
| :--- | :------------------------------ | :------------------- |
| 13 arranques solos | «Primera petición de 4,5 a 8,0 s, mediana ≈ 5,5 s» | **9 con espera visible: 5,00 · 5,21 · 5,29 · 5,51 · 5,66 · 6,12 · 6,25 · 6,97 · 7,97 s, mediana 5,66 s; 4 sin espera en la primera línea: 0,84 · 1,72 · 0,10 (2026-11-23) · un 502 de 0,00 s (2026-10-31).** El **4,5 s anterior no se pudo reconciliar** con esta medición y se descarta; la **mediana de los 13 mezclados (5,29 s) no se usa**, porque junta esperas con respuestas sin espera |
| Fallos de esos 13 | No constaban | **6 de los 13 fallaron al primer intento:** 5 fueron **499** (5,21; 6,25; 5,51; 6,97 y 6,12 s, **como mínimos**: el navegador cortó antes) y 1 fue **502** |
| 22 arranques con clic | «Primera respuesta de 0,15 a 1,1 s» | **16 con petición en los 5 minutos siguientes: mediana 0,50 s, rango de 0,10 a 1,08 s** (el 0,10 es un 302); los otros 6 no tuvieron peticiones |
| Respuesta de 5,51 s del detalle de pedido | Código no informado | **Fue un 499**: el máximo de 2,2 s de las respuestas 200 del detalle sigue siendo válido |
| Cobertura de `response-time` | No informada | **3.568 de 3.568 (100 %)** |
| Atípico de 56,8 s (2026-11-23) | Caso aparte, sin explicar | Igual: **caso aparte**, `GET` al listado con 302, no es la primera petición de un arranque, **sigue sin explicar** |

## Resultados consolidados

### 1. Ventana, volumen y desconexiones

| Dato | Valor | Rótulo |
| :--- | :---- | :----- |
| Ventana (arranques desde) | 2026-10-28 a 2026-11-30 (34 días) | [consola] |
| Peticiones sin estáticos | 3.518 | [consola] |
| Desconexiones (499 = `Broken pipe` = `OSError: write error`; coinciden por día y ruta) | **16 (0,45 %; ≈ 0,47 por día)**; `error.log` trae otros 16 `OSError` desde el 2026-10-28 | [consola] |
| `SIGPIPE` | 63; **no son parte de las 16**; no se midieron por ruta | [consola] |
| Umbral y conclusión | **16 < 20 → «no concluyente por ruta»** (D9). No hay evidencia de que el listado concentre desconexiones; tampoco de otra ruta | [dicho]; cálculo [inferido] |

Peticiones y desconexiones por ruta [consola]; tasa [inferido]:

| Ruta | Papel | Peticiones | Desconexiones | Tasa |
| :--- | :---- | ---------: | ------------: | ---: |
| Detalle de pedido | Vista | 971 | 1 | 0,10 % |
| Listado de pedidos | Vista | 893 | 5 | 0,56 % |
| Trabajo semanal | Vista | 146 | 2 | 1,37 % |
| Panel | Complementaria | 81 | 2 | 2,47 % |
| Formulario de pago | Complementaria | 88 | 1 | 1,14 % |
| Detalle de pago | Complementaria | 3 | 0 | — |
| Estadísticas de pagos | Complementaria | 1 | 0 | — |
| Cambio de estado (acción, no pantalla) | Fuera de la lista | 202 | 2 | 0,99 % |
| Editar pedido | Fuera de la lista | 18 | 1 | 5,6 % |
| Descarga de respaldo | Fuera de la lista | 5 | 2 | 40 % (con 5 peticiones no permite concluir) |

**Dudas sin resolver:** (a) el desarrollador informó «formulario de pago `GET`: 7 peticiones y 1 desconexión», que **no cuadra con las 88 y 1** de la fila del formulario de pago (que suma `/pagos/ingresar/` y `/pagos/ingresar/N/`): puede ser una de las dos rutas; se deja 88 (`PENDIENTE_DESARROLLADOR`); (b) cómo se atribuyó cada desconexión a una ruta.

### 2. Tiempo de respuesta (`response-time`, respuestas 200, segundos) [consola]

| Pantalla | Mediana | p95 | Máximo |
| :------- | ------: | --: | -----: |
| Detalle de pedido | 0,114 | 0,392 | 2,2 |
| Listado de pedidos | 0,105 | 0,827 | 5,659 |
| Trabajo semanal | 0,145 | 0,739 | 1,906 |
| Panel | 0,442 | 1,792 | 5,288 |
| Formulario de pago | 0,120 | 1,114 | 6,643 (anterior a la 14-01) |
| Estadísticas de pagos | n = 1, sin valor | | |
| Detalle de pago | No informado (3 peticiones) | | |

**Fuera de los arranques solos, ninguna de las tres vistas superó 2 s** (confirmado para las tres). Las 6 respuestas del listado de más de 2 s, y las respuestas de 2,2 s (2026-11-06) y 5,51 s (2026-11-07, 499) del detalle, cayeron en arranques solos. **Cobertura del campo: 100 %.**

### 3. Costo de un arranque (sin provocar recargas)

Ver la tabla de reemplazos. En resumen, **un arranque con clic de recarga es barato (mediana 0,50 s) y un arranque solo (hibernación u otro reinicio) cuesta de 5,00 a 7,97 s cuando hay espera visible, y 6 de 13 fallaron al primer intento.** La cifra de referencia de la Auditoría 04 (de 5,6 a 9 s, dos casos del 2026-10-27) **se parece a la de los arranques solos y no a la de los con clic** [inferido, por comparación de rangos]. Reparto de la espera de un arranque solo: Django carga en ≈ 2 s y el resto lo pone la plataforma al despertar [inferido]; **optimizar la carga de Django recorta como máximo ≈ 2 s** (05-01).

**Límites que quedan:** `access.log` ordena por hora de **término**, así que la primera línea puede no ser la petición que llegó primero; 5 de las 9 esperas visibles son 499, o sea mínimos; 6 de los 22 arranques con clic no tuvieron peticiones en 5 minutos; el caso de 56,8 s sigue sin explicar; y los **dos arranques del 2026-10-27 (AUD-05-035)** frente a la ventana (que empieza el 28) siguen sin aclarar. Nada de esto cambia la conclusión.

### 4. Consultas por pantalla (fábrica y réplica)

Consultas de la 2.ª llamada. Fábrica con N = 10 y 3N = 30 pedidos [medido]; réplica de 1.049 pedidos, 2026-11-30 a las 21:56 [consola]. La réplica coincide con lo que predijo la fábrica en todas las pantallas.

| Pantalla | Fábrica (N → 3N) | Réplica | Forma |
| :------- | :--------------- | :------ | :---- |
| Panel | 5 → 5 de día; 11 → 11 de noche (`INSERT` en cada visita) | 11 (de noche) | constante; **de noche escribe en cada visita** (AUD-01-006 / AUD-02-003) |
| Listado de pedidos | 5 → 5 | 5 | constante |
| Trabajo semanal | 8 → 8 | 8 | constante |
| Estadísticas de pagos | 10 → 18 (mejor caso); 14 → 30 (peor caso), con 4 → 12 deudores | **104** (49 deudores, 146 ms) | **crece: 2 por deudor** |
| Detalle de pedido | 9 sin ítems; 19 con 10; 39 con 30 | 9 / 10 / 13 (0, 1 y 4 ítems; 16 ms) | **crece: 1 por ítem** (no por pago) |
| Detalle de pago | 8 → 8 | 8 | constante |
| Formulario de pago | 9 → 9 (con pedido); 6 → 6 (selector) | 9 y 6 (el selector: 110 ms, 1.049 opciones) | constante; el selector es una observación de escala |

Las 3 consultas de más del formulario de pago son el token de envío único: 1 `UPDATE` de la sesión y el `BEGIN` y el `COMMIT` de ese guardado [código; el SQL no se vio]. Es el «+3 por GET» ya aceptado en AUD-04-001. **Los tiempos de la réplica son de un PC con Docker: solo comparan pantallas entre sí.**

### 5. CPU de las consolas

0 % antes y 5 % después de las partes A a D, como **tope** (el Dashboard incluye la app web) [consola].

## Hallazgos de la iteración

Todos con gravedad **propuesta** (RDA-022); la decide el desarrollador. Detalle en [auditoria-tecnica](../../00_producto/auditoria-tecnica.md), Auditoría 05.

| ID | Gravedad | Tema | Destino |
| :- | :------- | :--- | :------ |
| AUD-05-032 | Media | Arranque en frío; **6 de 13 arranques solos fallaron al primer intento** | 05-01, **excepción explícita a la RDA-022** (dicho) |
| AUD-05-033 | Baja | PDF de cotización: n = 15, mediana 5,0 s, máx. 12,2 s, 12 sobre 2 s | `PENDIENTE_DESARROLLADOR` (Épica 14 o 05-01) |
| AUD-05-034 | Baja | Acceso: `POST` aceptado mediana 1,84 s (máx. 6,20 s); rechazados 26 de 36 (observación) | `PENDIENTE_DESARROLLADOR` (Épica 14) |
| AUD-05-035 | Baja, documental | Los arranques del 2026-10-27 no tuvieron clic de recarga | Solo constancia; no reabre AUD-04-002 |
| **AUD-05-036** (**nuevo**) | **Baja** | **Detalle de pedido: una consulta más por ítem (`item.producto`)** | **Épica 14, por tema, sin excepción** (dicho) |

**Notas agregadas, sin cambiar estados** (`auditoria-tecnica.md`, «Notas del cierre de la 05-00»): **AUD-04-004** (16 desconexiones, no concluyente por ruta), **AUD-04-005** (costo de un arranque, con 6 de 13 solos fallidos) y **AUD-01-008** (línea base de consultas: el N+1 de las propiedades está en estadísticas de pagos; el detalle de pedido crece por ítem, no por pago).

## Qué hereda cada iteración siguiente

- **05-01 (arranque en frío):** el «antes» es la mediana de **5,66 s** de los 9 arranques solos con espera visible (de 5,00 a 7,97 s), con **6 de 13 fallidos**; el techo recortable por código es ≈ 2 s [inferido].
- **05-02 (consultas por fila):** el «antes» es la tabla de la sección 4; el N+1 real de las propiedades está en estadísticas de pagos (104 consultas con 49 deudores); el detalle de pedido va por ítem (AUD-05-036, Épica 14); listado, trabajo semanal, panel y detalle de pago no necesitan anotaciones; `porcentaje_pagado` no se usa.
- **05-06 (medición final):** repetir con el mismo método, las **mismas siete pantallas** y, para el panel, **anotando la hora de la corrida** (de noche cuesta 6 consultas más y una escritura).

## Criterios de aceptación

| # | Criterio | Estado | Con qué se cumple y qué límites quedan |
| :- | :------- | :----- | :------------------------------------- |
| 1 | Tres vistas fijadas con el conteo de peticiones por ruta | **Cumplido** | Detalle de pedido, listado y trabajo semanal. Sin el ranking completo de rutas (B1) |
| 2 | Tabla de consultas de las siete pantallas (N y 3N, dos llamadas, por tipo, volumen y veredicto) y de la réplica | **Cumplido** | Fábrica y réplica (sección 4). Límites: el panel de la réplica se midió de noche; la fecha de carga de la réplica no se informó |
| 3 | Tasa de 499 por ruta con denominador y ventana, respuesta a la premisa y declaración de lo no medido | **Cumplido, con límites** | Denominadores completos (sección 1) y premisa «no concluyente» (16 < 20). Límites: **`SIGPIPE` no se midió por ruta** (63 aparte, no son parte de las 16); `Broken pipe` por ruta = 499 por ruta (coinciden, dicho); el «7 y 1» del formulario de pago no cuadra con las 88 y 1; la descarga de respaldo tiene 5 peticiones y no concluye |
| 4 | `response-time` por ruta con su cobertura | **Cumplido, con límites** | Cobertura **100 %**; mediana, p95 y máximo de 5 de las 7 pantallas. Límites: **no se informó el n de respuestas 200 por ruta** (el de peticiones es su cota superior); estadísticas de pagos (1) y detalle de pago (3) sin valor; la respuesta de 5,51 s del detalle fue 499, por lo que el máximo de 2,2 s vale |
| 5 | Costo de una recarga, sin provocar ninguna, con comparación y salvedad de antigüedad | **Cumplido, con límites** | 35 arranques: 22 con clic (mediana 0,50 s) y 13 solos (mediana 5,66 s de los 9 con espera visible; 6 de 13 fallaron). Comparación con la referencia del 2026-10-27 (anterior a la 04-05, 04-07, 04-09 y 14-04). Límites: orden de término de `access.log`; mínimos en los 499; 6 arranques con clic sin peticiones; el caso de 56,8 s sin explicar |
| 6 | `linea-base-produccion.md`, sección 10, con las cifras y la referencia a las consultas | **Cumplido** | Referencia corregida a esta bitácora (existe desde hoy) |
| 7 | Sin cambios en `pedidos/`, `settings.py`, `requirements.txt`, `models.py`, migraciones ni `.claude/`; suite, `check` y `makemigrations` limpios | **Cumplido** | Verificado el 2026-11-30 (ver «Verificación»). Desde `v14.4-fecha-entrega` solo cambian, fuera de la planificación: `scripts/diagnostico/consultas_por_pagina.py`, `pedidos/tests/test_script_consultas.py` (la prueba del script, pedida por el desarrollador) y `docs/operacion/despliegue.md` (5 líneas del cierre de la 14-05, anterior a la 05-00) |
| 8 | Sin etiqueta ni despliegue | **Verificado solo en el repositorio; falta la confirmación en producción** | `git describe --tags --long` da `v14.4-fecha-entrega-8-gd23fd1d`: la etiqueta más cercana sigue siendo `v14.4-fecha-entrega`, sin ninguna más nueva en el historial. **No se informó** `git describe --tags` en PythonAnywhere ni «sin despliegue»: es lo único que impide marcar `Terminada` |
| 9 | `definicion-epica-05.md` y `registro-pendientes.md` alineados; notas en la auditoría sin cambiar estados | **Cumplido** | Notas de AUD-04-004, AUD-04-005 y AUD-01-008 agregadas; ningún estado cambió |
| 10 | Parte G | **No aplica** | Retirada (D10) |

## Verificación

- `python manage.py test pedidos`: **525 pruebas, `OK (expected failures=3)`** (654 s). Son las 514 de la 14-05 más las 11 de `test_script_consultas.py`; las tres fallas esperadas son R8, R9 y R15 y no cambian [medido].
- `python manage.py check`: `System check identified no issues (0 silenced).` [medido]
- `python manage.py makemigrations --check --dry-run`: `No changes detected` [medido]
- `git diff --stat v14.4-fecha-entrega` fuera de `_planificacion/`: `docs/operacion/despliegue.md` (+5 −1, del cierre de la 14-05), `pedidos/tests/test_script_consultas.py` (+119) y `scripts/diagnostico/consultas_por_pagina.py` (+701). **Ningún cambio** en `pedidos/` (aparte de esa prueba), `PedidosApp/`, `requirements.txt`, modelos, migraciones ni `.claude/` [medido]. El único hallazgo ajeno a la 05-00 es `despliegue.md`, de commits anteriores (`fcd84c2` y `679e810`).
- `git describe --tags --long`: `v14.4-fecha-entrega-8-gd23fd1d`, es decir, la etiqueta más cercana sigue siendo `v14.4-fecha-entrega` y no hay una más nueva en el historial [medido]. (No se listó el conjunto de etiquetas: `git tag` es de uso exclusivo del desarrollador, `AGENTS.md`, sección 6.)
- **Datos personales:** revisado que ninguna tabla de esta bitácora ni de los documentos tocados traiga nombres, teléfonos, RUT, IP ni cadenas de consulta.
- Revisión de pantallas: no aplica (no cambia plantillas ni estilos).

## Archivos creados o modificados en el cierre

| Archivo | Cambio |
| :------ | :----- |
| `_planificacion/99_bitacora/epica-05-rendimiento/bitacora-05-00.md` | Nuevo (este archivo) |
| `../../10_epicas/epica-05-rendimiento/evidencia-05-rendimiento/evidencia-05-00.md` | Cobertura, denominadores, arranques y el 499 de 5,51 s |
| `_planificacion/10_epicas/epica-05-rendimiento/iteracion-05-00-medicion-inicial-del-servidor.md` | Estado de los criterios y cifras de arranques |
| `_planificacion/10_epicas/epica-05-rendimiento/definicion-epica-05.md` | Cifras de arranques y estado |
| `_planificacion/00_producto/linea-base-produccion.md` | Sección 10: arranques, denominadores, cobertura y referencia |
| `_planificacion/00_producto/auditoria-tecnica.md` | AUD-05-036 (nuevo), AUD-05-032 corregido, notas del cierre en AUD-04-004, AUD-04-005 y AUD-01-008 |
| `_planificacion/00_producto/registro-pendientes.md` | Iteración activa, próximo hito, pendientes e historial |

No se tocó ninguna otra bitácora entregada, ni `pedidos/`, `scripts/`, `AGENTS.md`, `DESIGN.md`, `README.md`, `_planificacion/README.md`, `.claude/`, `.mcp.json` ni `.env`.

## Decisiones tomadas

- **No se marca `Terminada`:** falta la confirmación en producción del criterio 8 (una línea del desarrollador). Con ella, los diez criterios quedan cumplidos o sin objeto.
- **Criterios 3, 4 y 5 cerrados «con límites»:** el texto de cada criterio admite declarar lo que no se pudo medir; los límites constan arriba y en `evidencia-05-00.md`.
- **AUD-05-036 se crea** con gravedad Baja (propuesta) y destino Épica 14 por tema, sin excepción a la RDA-022 (dicho por el desarrollador, 2026-11-30).
- **Los hallazgos y los estados existentes** no cambian: AUD-04-004, AUD-04-005 y AUD-01-008 siguen Abiertos.

## Pendientes y riesgos

- **Para marcar `Terminada`:** confirmar con `git describe --tags` en PythonAnywhere (o decir «sin despliegue») y que `git diff --stat` de verificación sea el aceptado (ver arriba).
- **Sin bloquear:** qué son las «7 peticiones» del formulario de pago `GET`; los arranques del 2026-10-27 frente a la ventana (AUD-05-035); la fecha de carga de la réplica; la corrida limpia del panel antes de las 21:00; las gravedades y destinos de AUD-05-032 a AUD-05-035.
- **Riesgo para la 05-06:** pocos eventos (16 desconexiones, 13 arranques solos) y cifras entregadas resumidas; conviene guardar los comandos exactos de la medición de producción.

## Commit sugerido

`Épica 5 - Iteración 05-00: cierra la medición inicial (arranques corregidos, criterios 3 a 5), crea AUD-05-036 y notas de AUD-04-004, AUD-04-005 y AUD-01-008; En revisión; solo documentos`
