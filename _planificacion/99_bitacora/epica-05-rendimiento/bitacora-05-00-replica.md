# Bitácora 05-00 · Medición de consultas en la réplica (paso 7)

- **Fecha:** 2026-11-30
- **Agente:** Claude Code (Sonnet 5.5)
- **Estado final:** En revisión (tramo documental). **La iteración 05-00 sigue `En curso`: no se cierra aquí.**
- **Alcance:** **solo documentos.** Sin código, migraciones, pruebas, commit, etiqueta ni consultas a bases o servidor. El agente **no ejecutó** el modo réplica: lo corrió el desarrollador; el agente solo leyó `consultas-replica-05-00.txt` (que trae solo cifras) y el código.
- **Rótulos:** **[consola]** cifra que el desarrollador sacó de la corrida local y entregó (más el archivo de cifras); **[dicho]** dato dicho por el desarrollador; **[código]** leído en el repositorio o en Django instalado; **[inferido]** cálculo o conclusión del agente, no comprobada; `PENDIENTE_DESARROLLADOR` no consta y no se inventó. «No informado» = el desarrollador no lo pasó.
- **Privacidad:** solo conteos, tiempos y rutas con `N`. Ningún nombre, teléfono, RUT, IP ni cadena de consulta.

## Resumen

El desarrollador corrió el modo réplica de `scripts/diagnostico/consultas_por_pagina.py` el **2026-11-30 a las 21:56 hora de Chile** [consola local; dicho]. Salió con código 0 y **0 filas confirmadas** en historial y sesiones (la transacción se deshizo). Sobre **1.049 pedidos** reales:

- **Las cuentas de la réplica coinciden, una por una, con lo que predijo el modo fábrica.** Cinco pantallas son constantes; dos crecen con las filas.
- **Estadísticas de pagos: 104 consultas** con 49 deudores (≈ 2 por deudor, 98, más ≈ 6 fijas) y 146 ms. Es la pantalla más cara.
- **Detalle de pedido: 9 + 1 por ítem.** Con 4 ítems como máximo en la réplica cuesta 13 consultas; los pagos no lo hacen crecer.
- **Panel: 11 y con `INSERT` en las dos llamadas.** Es el defecto AUD-01-006 / AUD-02-003 por la hora de la corrida (21:56), no una cifra limpia. La cifra limpia (5) queda como corrida opcional antes de las 21:00 hora de Chile (con el horario de verano, UTC−3, a esa hora la fecha UTC ya cambia al día siguiente).
- **Formulario de pago, selector general:** 6 consultas, pero **110 ms** (máximo 242): carga **1.049** opciones. Es una observación de escala, no un N+1.
- **El `UPDATE` del formulario de pago es la sesión** (token de envío único) y las 2 consultas «otras» son control de transacción que Django registra. Detalle en «Revisión del código».
- **Hallazgos:** uno nuevo propuesto (detalle de pedido por ítem), sin crearlo; el resto ya tiene un AUD equivalente.

## La corrida

| Dato | Valor | Rótulo |
| :--- | :---- | :----- |
| Fecha y hora | 2026-11-30, 21:56 hora de Chile | [consola local]; [dicho] |
| Código de salida | 0 | [consola] |
| Filas confirmadas (historial, sesiones) | 0, 0 (todo se deshizo) | [consola] |
| Comando | El de la parte E de [evidencia-05-00](../../10_epicas/epica-05-rendimiento/evidencia-05-rendimiento/evidencia-05-00.md), con `--salida` a [consultas-replica-05-00.txt](consultas-replica-05-00.txt) | [dicho] |
| Python · Django · MySQL | 3.13.0 · 6.0.1 · 8.0.46 | [consola] (archivo de cifras) |
| Base | `manzagrafica_replica` | [consola] |
| Fecha de carga de la réplica | **No informado.** `replica-local.md` registra el volcado del 2026-11-27 (10:51 hora de Chile) como último documentado; que los 1.049 pedidos de hoy (frente a los 1.051 que consta en producción ese día) sean de ese volcado es **inferido**, no confirmado | [doc]; [inferido] |

**Volumen [consola]:** 1.049 pedidos (44 activos), 1.268 pagos, 49 deudores y los 49 con WhatsApp. El pedido con más pagos tiene 3 pagos y 1 ítem; el de más ítems, 4. Que los 49 deudores tengan WhatsApp hace que la corrida sea **exactamente el peor caso** de estadísticas de pagos [inferido].

## Cifras de la réplica [consola]

Consultas de la 1.ª y la 2.ª llamada; el tiempo es la mediana y el máximo de 10 repeticiones (sin la primera) **en el PC del desarrollador con Docker**.

| Pantalla | Caso | Ruta | Volumen | 1.ª | 2.ª | SELECT / INSERT / UPDATE / otras (2.ª) | Tiempo en ms (mediana / máx.) |
| :------- | :--- | :--- | :------ | --: | --: | :------------------------------------- | :---------------------------- |
| Panel | sin filtros | `/` | 1.049 pedidos | 11 | 11 | 10 / 1 / 0 / 0 | 20 / 25 |
| Listado de pedidos | página completa | `/pedidos/lista/` | 10 filas en la página | 5 | 5 | 5 / 0 / 0 / 0 | 12 / 13 |
| Trabajo semanal | sin filtros | `/pedidos/trabajo-semanal/` | 44 pedidos activos | 8 | 8 | 8 / 0 / 0 / 0 | 23 / 28 |
| Estadísticas de pagos | datos reales | `/pagos/estadisticas/` | 49 deudores | 104 | 104 | 104 / 0 / 0 / 0 | 146 / 154 |
| Formulario de pago | selector general | `/pagos/ingresar/` | 1.049 pedidos | 6 | 6 | 3 / 0 / 1 / 2 | 110 / 242 |
| Detalle de pedido | sin pagos | `/N/` | 0 pagos | 9 | 9 | 9 / 0 / 0 / 0 | 11 / 15 |
| Detalle de pedido | con más pagos | `/N/` | 3 pagos | 10 | 10 | 10 / 0 / 0 / 0 | 13 / 15 |
| Detalle de pedido | con más ítems | `/N/` | 4 ítems | 13 | 13 | 13 / 0 / 0 / 0 | 16 / 21 |
| Detalle de pago | del pedido con más pagos | `/pagos/detalle/N/` | 3 pagos del pedido | 8 | 8 | 8 / 0 / 0 / 0 | 10 / 11 |
| Formulario de pago | con pedido (el de más pagos) | `/pagos/ingresar/N/` | 3 pagos del pedido | 9 | 9 | 6 / 0 / 1 / 2 | 12 / 13 |

Las siete pantallas respondieron 200 (el script sale con código 0 solo en ese caso) [consola].

## Fábrica frente a réplica

El modo fábrica (2026-11-30, [bitacora-05-00-fabrica](bitacora-05-00-fabrica.md)) midió la **forma**; la réplica, el **valor**. Con la fórmula de fábrica se puede predecir la réplica, y coincide:

| Pantalla | Fábrica (2.ª llamada) | Predicción para la réplica [inferido] | Réplica | ¿Coincide? |
| :------- | :-------------------- | :------------------------------------ | :------ | :--------- |
| Panel | 5 de día; 11 de noche con `INSERT` en cada visita | 11 (se corrió a las 21:56) | 11, con `INSERT` en las dos llamadas | **Sí**, y confirma que el defecto no depende de la base |
| Listado de pedidos | 5, fijo | 5 | 5 | Sí |
| Trabajo semanal | 8, fijo | 8 | 8 | Sí |
| Estadísticas de pagos | 6 + 2 por deudor (peor caso) | 6 + 2 × 49 = 104 | 104 | **Sí, exacto** |
| Formulario de pago, selector general | 6, fijo | 6 | 6 | Sí |
| Formulario de pago, con pedido | 9, fijo | 9 | 9 | Sí |
| Detalle de pedido | 9 + 1 por ítem; los pagos no suman | 9 / 10 / 13 con 0 ítems / 1 ítem / 4 ítems | 9 / 10 / 13 | **Sí, exacto** (el de «más pagos» tiene 1 ítem; el de «más ítems», 4) |
| Detalle de pago | 8, fijo | 8 | 8 | Sí |

- **No hay ninguna diferencia entre las estimaciones del análisis y la medición, salvo la ya anotada en fábrica** (el detalle de pedido crece por ítem).
- **Datos reales frente a datos de fábrica:** la única cifra que depende del volumen real es la de estadísticas de pagos (49 deudores → 104). El resto es independiente del volumen [medido].
- **Con 4 ítems como máximo, el detalle de pedido cuesta 13 consultas en el peor pedido de la réplica y 16 ms**: el N+1 por ítem es real pero **pequeño** hoy [inferido: en la réplica ningún pedido pasa de 4 ítems].
- **Tiempos:** los de la réplica son de un PC con Docker y un solo usuario; **solo sirven para comparar pantallas entre sí** y para la diferencia antes y después en el mismo equipo (alcance C.3), no como valor de producción [dicho]. Orden de las pantallas, de la más lenta a la más rápida: estadísticas de pagos (146 ms), selector de pago (110), trabajo semanal (23), panel (20), detalle de pedido (11 a 16), listado (12), formulario con pedido (12), detalle de pago (10) [consola].

## Revisión del código: el `UPDATE` y las 2 «otras» del formulario de pago (solo lectura)

Pregunta: en un `GET` de `/pagos/ingresar/` y `/pagos/ingresar/N/`, ¿qué escribe el `UPDATE` y qué son las 2 consultas «otras»? Se leyó el código y el de Django instalado; **no se ejecutó ni cambió nada**.

| Qué | Respuesta | Fuente |
| :-- | :-------- | :----- |
| El `UPDATE` | **La sesión** (`UPDATE` de `django_session`), **no mensajes**. En cada `GET` la vista llama a `envio_unico.emitir(request, 'pago')` para el campo oculto del token (`views.py:1629`); `emitir` escribe `request.session['tokens_envio']` (`envio_unico.py:24-32`), lo que marca la sesión como modificada, y `SessionMiddleware` la guarda al responder (`django/contrib/sessions/backends/db.py:114-129`) | [código] |
| Por qué no son mensajes | `pago_form.html` no usa `messages`; `base.html:264` solo los **lee** (`{% if messages %}`) y no hay ningún `messages.*` en el `GET` de `ingresar_pago`; leer no escribe | [código] |
| Las 2 «otras» | **Control de transacción de ese guardado de la sesión.** `SessionStore.save` lo hace dentro de `transaction.atomic` (`db.py:126`). Django anota el `BEGIN` y el `COMMIT` en el registro de consultas cuando se están capturando (`debug_transaction`, `django/db/backends/utils.py:167` y `base/base.py:302` y `:486`). En la corrida de fábrica (sin transacción externa) son `BEGIN` y `COMMIT`; en la de la réplica, que corre dentro de la transacción que se deshace, serían `SAVEPOINT` y `RELEASE SAVEPOINT`. Ambos casos dan «2 otras» | [código]; el texto exacto de cada consulta **no se vio** (el script no guarda SQL), así que es **[inferido]** |
| Cuántas son por GET | 3 (1 `UPDATE` + 2 de control de transacción), en las dos pantallas del formulario de pago. Es el «+3 consultas por GET y por POST» que la 03-04 aceptó (`auditoria-tecnica.md`, AUD-04-001, nota del 2026-11-04) | [código], [doc] |

**Duda que queda, sin corregir:** ninguna de fondo. La única salvedad es que el texto exacto de las 2 «otras» no se imprimió; si se quiere confirmar, basta una corrida de diagnóstico sobre la base de pruebas con el SQL a la vista (con datos ficticios). No cambia nada de lo medido.

## Observación de escala: el selector general carga todos los pedidos

- **Dato [consola]:** `/pagos/ingresar/` (sin pedido) hace 6 consultas, **fijas**, pero tarda **110 ms de mediana (máximo 242)**, contra 12 ms de `/pagos/ingresar/N/`. El selector arma una opción por cada uno de los **1.049 pedidos** (`forms.py:158-160`: `Pedido.objects.select_related('cliente').order_by('-id')`) [código].
- **Lectura [inferido]:** no es un N+1 (la cuenta no crece: 6 con 10, 30 o 1.049 pedidos): el costo es **dibujar 1.049 opciones**, y debe crecer con el total de pedidos (unos 0,1 ms por opción en este PC). Solo se midió un tamaño, así que la forma de la curva no está medida.
- **Relación con AUD-05-011:** ese hallazgo (Alta, 14-01) es el N+1 de este mismo selector; su acción decía «cargar `cliente` con `select_related` **o limitar el selector**». La 14-01 hizo lo primero (las 6 consultas fijas lo confirman) y **no** limitó el selector. Esta observación es lo que quedó sin hacer, y no un hallazgo nuevo.
- **No se corrige aquí.** Si algún día molesta (el pedido más reciente suele ser el que se paga), las salidas posibles son limitar las opciones o buscarlas con la API: es decisión del desarrollador.

## Cruce con los hallazgos existentes

| Medición | Hallazgo existente | ¿Equivalente? | Qué hacer |
| :------- | :----------------- | :------------ | :-------- |
| Estadísticas de pagos: 2 consultas por deudor (104 con 49) | **AUD-01-008** (Alta, 05-02): propiedades que consultan por fila (`saldo_pendiente`, etc.) | **Sí**: es exactamente ese N+1 | Nada nuevo. La nota con estas cifras va al cerrar la 05-00 (sin cambiar el estado) |
| Panel: 11 consultas y `INSERT` en cada visita de noche | **AUD-01-006** (Alta) y **AUD-02-003** (06-01) | **Sí** | Nada nuevo. El script ya lo avisa |
| Formulario de pago, selector: N+1 | **AUD-05-011** (Alta, 14-01, corregido) | **Sí** para el N+1; la **escala** del selector es solo una observación | Nada nuevo (ver arriba) |
| `UPDATE` y control de transacción por `GET` del formulario | AUD-04-001, nota 03-04: «+3 consultas, costo aceptado» | **Sí**, ya aceptado | Nada |
| **Detalle de pedido: +1 consulta por ítem (`item.producto`)** | AUD-01-008 habla de las **propiedades de pagos**; **ninguno** menciona `item.producto` | **No hay uno equivalente** | **Propuesta (no creada):** hallazgo nuevo, abajo |

### Propuesta de hallazgo nuevo (no creado; decide el desarrollador)

| Campo | Propuesta |
| :---- | :-------- |
| Título | Detalle de pedido: una consulta por ítem (`item.producto`) |
| Área | Rendimiento |
| Gravedad propuesta (RDA-022) | **Baja** (propuesta): no pierde ni rechaza datos y hoy cuesta poco (13 consultas y 16 ms en el pedido con más ítems de la réplica, que tiene 4) |
| Hallazgo | `pedido_detail.html` lee `item.producto` dos veces por fila (`:166` y `:170`) sobre `pedido.items.all`, sin `select_related('producto')`: cada ítem agrega 1 consulta. Medido: 9 consultas sin ítems, 19 con 10 y 39 con 30 en fábrica; 13 con 4 ítems en la réplica. Los pagos no lo hacen crecer |
| Acción | `select_related('producto')` en la consulta de los ítems del detalle, con una prueba que falle antes (regla 15) |
| Destino | `PENDIENTE_DESARROLLADOR`: la **05-02** es la candidata natural (misma clase de problema, la mide la 05-00); la RDA-022 mandaría una Baja a la Épica 14, así que usarla sería **una excepción más** (como la de AUD-05-032) |
| Número | El siguiente libre sería **AUD-05-036** (el último usado es AUD-05-035) |

## Criterios de aceptación de la 05-00: dónde queda cada uno

La iteración **no se cierra**. Con la réplica:

| # | Criterio | Estado | Por qué |
| :- | :------- | :----- | :------ |
| 1 | Tres vistas fijadas con el conteo de `access.log` | **Cumplido** | Detalle de pedido, listado y trabajo semanal (2026-11-30) |
| 2 | Tabla de consultas de las siete pantallas (N = 10 y 3N = 30, dos llamadas, por tipo, volumen y veredicto) y tabla de la réplica | **Cumplido** | Fábrica ([bitacora-05-00-fabrica](bitacora-05-00-fabrica.md)) y réplica (este archivo). Salvedades: el panel de la réplica se midió de noche y trae el defecto de la hora (su cifra limpia es 5, medida de día en fábrica); la fecha de carga de la réplica no se informó |
| 3 | Tasa de 499 por ruta, ventana y respuesta a la premisa | **Pendiente (parcial)** | Falta el denominador de la descarga de respaldo y de editar pedido y los `Broken pipe` y `SIGPIPE` por ruta (no informados) |
| 4 | `response-time` por ruta (n, mediana, p95, máximo) con su cobertura | **Pendiente (parcial)** | Faltan el n por ruta, la cobertura del campo, el tiempo del detalle de pago y el código de la respuesta de 5,51 s del detalle de pedido |
| 5 | Costo de una recarga con la comparación | **Cumplido, con una salvedad** | Falta la mediana y el máximo de las primeras respuestas de los 22 arranques con clic |
| 6 | `linea-base-produccion.md`, sección 10 | **Cumplido** | Aviso: la fila de consultas remite a «`bitacora-05-00`», que **se crea al cerrar**; hoy las consultas están en `bitacora-05-00-fabrica` y esta |
| 7 | Sin cambios en `pedidos/` (salvo la prueba del script), 525 pruebas OK, `check` y `makemigrations` limpios | **Pendiente de la verificación final** | Verificado el 2026-11-30 antes de esta corrida (525 `OK (expected failures=3)`, `check` sin problemas, `makemigrations` sin cambios); se repite con `git diff --stat` al cierre |
| 8 | Sin etiqueta ni despliegue | **Pendiente de confirmar al cierre** | No hubo ninguno; `git describe --tags` en producción lo confirma el desarrollador si hace falta |
| 9 | `definicion-epica-05.md` y `registro-pendientes.md` alineados; notas en la auditoría sin cambiar estados | **Pendiente (parcial)** | Los dos documentos están alineados; faltan las **notas** de AUD-04-004, AUD-04-005 y AUD-01-008 (se escriben al cerrar, con la medición completa) |
| 10 | Parte G | **No aplica** | Retirada (D10) |

**Qué falta para cerrar la 05-00:** (a) lo «No informado» de producción que el desarrollador quiera pasar (criterios 3 y 4: denominadores, n, cobertura, código de la respuesta de 5,51 s y la aclaración de los arranques del 2026-10-27); (b) la `bitacora-05-00.md` de cierre; (c) las notas de la auditoría (criterio 9); (d) la verificación final (criterios 7 y 8); (e) opcional: la corrida limpia del panel antes de las 21:00.

## Limitaciones

- **Una sola corrida, a las 21:56:** el panel quedó con el defecto de la hora. La cifra limpia (5) no es de la réplica sino de fábrica de día; queda **opcional** repetir la réplica antes de las 21:00.
- **Fecha de carga de la réplica no informada.**
- **Un caso por pantalla** con filas reales (el de más pagos, el de más ítems, el sin pagos); no se midió la distribución.
- **Estadísticas de pagos en la réplica es el peor caso** (49 de 49 deudores con WhatsApp); el mejor caso solo se mide en fábrica.
- **Los tiempos** son de un PC con Docker: solo comparan pantallas entre sí. No se comparan con los de producción.
- **Las consultas son lo medido; no el tiempo en producción:** en producción las estadísticas de pagos tuvieron **1 sola petición** en 34 días (2026-10-28 a 2026-11-30) [consola, de la evidencia A a D], así que su costo real hoy es bajo aunque su forma sea mala.
- **No se vio el SQL** (el script no lo guarda): la clasificación de las «otras» es inferida.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `_planificacion/99_bitacora/epica-05-rendimiento/bitacora-05-00-replica.md` | Nuevo (este archivo) |
| `../../10_epicas/epica-05-rendimiento/evidencia-05-rendimiento/evidencia-05-00.md` | Parte E: tabla de la réplica, hora y limitaciones |
| `_planificacion/10_epicas/epica-05-rendimiento/iteracion-05-00-medicion-inicial-del-servidor.md` | Paso 7 hecho; estado de los criterios |
| `_planificacion/00_producto/registro-pendientes.md` | Iteración activa, próximo hito, pendientes e historial |

No se tocaron `scripts/`, `pedidos/`, `auditoria-tecnica.md` (ningún hallazgo se creó ni cambió de estado), `linea-base-produccion.md`, `AGENTS.md`, `DESIGN.md`, `README.md`, `_planificacion/README.md`, `.claude/`, `.mcp.json` ni `.env`. **No se editó** ninguna bitácora entregada.

## Verificación

- Ninguna cifra la midió el agente. Las predicciones de «Fábrica frente a réplica» se calcularon a mano con las fórmulas de la bitácora de fábrica (6 + 2 × 49 = 104; 9 + ítems).
- **Datos personales:** el archivo de cifras y esta bitácora no traen nombres, teléfonos, RUT, IP ni cadenas de consulta.
- Pruebas, `check` y `makemigrations`: no se ejecutaron en este tramo (no toca código).

## Decisiones tomadas

- **Bitácora nueva:** las entregadas no se editan (`_planificacion/README.md`, 5.4).
- **No se creó ningún hallazgo** y `auditoria-tecnica.md` no se tocó: solo se propone uno (detalle de pedido por ítem).
- **La iteración no se cierra:** quedan pendientes los criterios 3, 4, 7, 8 y 9.

## Pendientes y riesgos

- Decidir si se crea el hallazgo propuesto (AUD-05-036), con qué gravedad y destino.
- Corrida limpia opcional del panel antes de las 21:00.
- Informar la fecha de carga de la réplica, si se quiere dejar constancia.
- **Riesgo:** la comparación de la 05-06 usará esta réplica; si se refresca antes, cambiarán los volúmenes y habrá que repetir la corrida con la misma hora del día.

## Commit sugerido

`Épica 5 - Iteración 05-00: registra la medición de consultas en la réplica (7 pantallas, coincide con fábrica); estadísticas de pagos 104 consultas con 49 deudores; solo documentos`
