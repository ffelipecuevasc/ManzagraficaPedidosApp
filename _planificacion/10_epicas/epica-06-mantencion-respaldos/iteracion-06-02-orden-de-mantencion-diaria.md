# Iteración 06-02 · Orden de mantención diaria

- **Épica:** 06 · Mantención automatizada y respaldos
- **Estado:** **Pendiente (redactada el 2026-12-03; D1 a D6 abiertas).** Solo documentos: no se escribió código, ni pruebas, ni migraciones, ni se tocó producción ([bitacora-06-02-redaccion](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-02-redaccion.md)).
- **Nombre:** antes «Orden de mantención diaria y tarea programada»; el 2026-12-03 se descartó la tarea programada (RDA-009, actualización de esa fecha) y se quitó del nombre.
- **Subfase del plan:** 6.2 (`plan-de-trabajo.md`, «FASE 6»; su texto sigue hablando de una tarea programada: propuesta de cambio en la bitácora de redacción).
- **Depende de:** 06-01 `Terminada` (2026-12-03, `v6.1-fechas-locales`) [documento: registro].
- **Es dependencia de:** 06-03 (gestión del disco: la rotación y el umbral de disco corren dentro de esta orden) y 06-04 (pantalla de la base: lee lo que esta orden deja) [documento: registro, sección 1]. También de la 11-01 (canal de correo) [documento: registro]. **El lugar de la 06-05 frente a esta iteración sigue `PENDIENTE_DESARROLLADOR`** (no depende de ella según la definición de la épica; no se decide aquí).
- **RDA relacionadas:** RDA-009 (una sola orden; actualización del 2026-12-03: el disparador es la primera visita del día al panel), RDA-008 (inventario cerrado de eventos), RDA-007 (un despliegue, un propósito; etiqueta), RDA-021 (día 0 y retroceso, sin esperas), RDA-004 (plan gratuito).
- **Hallazgos que cierra:** AUD-01-007 (Alta, «escritura de mantenimiento dentro del ciclo de petición de dos vistas de lectura») **solo en parte**: retira la de `estadisticas_bd`, y la del panel se conserva por decisión (RDA-009). Cómo se cierra el hallazgo (¿«Cerrado por decisión aceptada» con la RDA-026 de D6, o reformulado?): `PENDIENTE_DESARROLLADOR`. Ver «Contradicciones».
- **Cambio de esquema:** **ninguno previsto**, salvo que D4 = B (nuevo tipo de evento: migración de Clase 1, como la `0009`). Si la ejecución descubriera que hace falta otra, se detiene y se consulta (`AGENTS.md`, sección 11).
- **Respaldo previo al despliegue:** obligatorio, por el protocolo y porque la purga borra filas de `RegistroEvento` (aunque hoy se esperan 0, ver «Qué pasa hoy», punto 3).
- **Etiqueta:** `PENDIENTE_DESARROLLADOR` (propuesta: `v6.2-mantencion-diaria`). Retroceso: `v6.1-fechas-locales` (`83b7988`) [documento: despliegue.md, sección 5].
- **Archivos que tocará la ejecución (previsto) [inferido]:** `pedidos/views.py` (`dashboard` y `estadisticas_bd`), `pedidos/management/commands/mantencion_diaria.py`, `pedidos/utils.py` o un módulo nuevo de servicio para la orquestación, `pedidos/tests/`, y, si D4 = B, `pedidos/models.py` más una migración. `purgar_registros.py` queda por decidir (ver «Alcance», punto 3). No toca configuración, dependencias ni estáticos.

## Objetivo

Que la mantención diaria (métricas, purga y respaldo de los días 1 y 15) se ejecute **una sola vez por día de Chile, con la primera visita al panel**, con **cada paso independiente** (un fallo no impide los otros ni rompe el panel), que deje **registro de su ejecución, su tiempo y su CPU**, y que la orden manual `mantencion_diaria` haga exactamente lo mismo desde una consola. `estadisticas_bd` deja de escribir con GET.

## Cómo se lee este documento

Cada dato lleva su origen: **[código]** (verificado leyendo o con grep el 2026-12-03), **[documento]** (otro archivo de `_planificacion/` o `docs/`), **[consola]** (pegado por el desarrollador), **[dicho]** (lo afirma el desarrollador) o **[inferido]** (deducción mía, por confirmar). **No decido D1 a D6**: la opción recomendada va primero y es solo una propuesta. Los ejemplos de «Qué se aprende» **no son código del proyecto**.

## Qué pasa hoy (evidencia)

### 1. El panel y la orden manual solo hacen métricas

- `dashboard` (`pedidos/views.py:85`) llama a `registrar_metricas_diarias()` en cada GET [código]. La 06-01 la dejó con el día de Chile: una fila de `HistorialBD` por día; la segunda visita no escribe [documento: bitacora-06-01].
- `mantencion_diaria` tiene un solo paso (las métricas), escribe inicio y fin en el registrador `pedidos.mantencion` y mide la CPU con `time.process_time()` [código: `mantencion_diaria.py`]. No usa la tabla de eventos [código; documento: bitacora-06-01, aviso 1].

### 2. `estadisticas_bd` sigue escribiendo con GET

`estadisticas_bd` llama a `registrar_metricas_diarias()` en `pedidos/views.py:1441` [código]. Con el chequeo corregido escribe como mucho una fila por día de Chile, igual que el panel [documento: bitacora-06-01]. Es la segunda escritura en GET que la regla 5 de `AGENTS.md` no autoriza (la excepción nombra solo al panel).

### 3. Nadie ejecuta la purga

- `purgar_registros` es una orden aparte: elimina eventos más antiguos que `RETENCION_EVENTOS_DIAS = 365` con `purgar_eventos` [código: `purgar_registros.py`, `eventos.py`]. No hay tarea que la llame: la cuenta no tiene ninguna creada [documento: RDA-004, actualización del 2026-10-20] y las Tasks se descartaron [documento: RDA-009, actualización del 2026-12-03].
- Los eventos existen desde el despliegue del 2026-10-25 (`v1.1-observabilidad`) [documento: despliegue.md, sección 5]. Con 365 días de retención, **la primera fila purgable aparece hacia el 2027-10-25** [inferido]. Hoy el paso de purga eliminaría 0 filas; su valor es dejarlo funcionando antes de que importe, y no hay datos para probarlo salvo con eventos de prueba con fechas viejas.

### 4. Cómo se genera un respaldo hoy

- `generar_respaldo_mysql()` (`pedidos/utils.py`) lanza `mysqldump` con `subprocess.run` y escribe el `.sql` en `backups/`; el nombre usa `datetime.now()` (hora local del proceso); después aplica la rotación por cantidad, que **conserva los 5 más recientes** y los demás se borran (`limpiar_backups_antiguos`) [código]. Los nombres de archivo de los respaldos del 2026-12-03 coinciden con la hora de Chile [consola: `respaldo_03-12-2026_20-44-38.sql`].
- La única vía actual es el botón de la pantalla de la base (`generar_respaldo_bd`, POST, superusuario), que registra el evento `respaldo_generado` con el usuario que lo pulsó [código: `views.py:1300-1307`]. El tipo `respaldo_generado` ya existe en el inventario [código: `models.py`]; `usuario` admite nulo para los eventos del sistema [código: comentario de `RegistroEvento`].
- Como la rotación es por cantidad, **cada respaldo automático empuja fuera uno de los 5**, incluido uno manual reciente. La 06-03 rediseña la rotación por antigüedad (AUD-02-019) [documento: definición de la épica]; entre una y otra queda el riesgo R3.

### 5. Plataforma y decisión vigente

- Plan gratuito: **un solo worker**, sin hilos ni Celery; los **100 s de CPU diarios** son de consolas y tareas y **no cuentan para la web app** [dicho, 2026-12-03]. Por eso un volcado dentro de la petición no gasta esos 100 s, pero **retiene al único worker** durante todo el volcado.
- Las Tasks de PythonAnywhere se descartan porque la tarea gratuita se detiene si no se renueva [documento: RDA-009, 2026-10-27 y actualización del 2026-12-03]. El desarrollador agrega que una «Épica 15» migrará todo a AWS [dicho]; **esa épica no existe en los documentos y la RDA-022 dice que AWS salió del plan**. Esta iteración no depende de ella (ver «Contradicciones»).
- El disparador es la primera visita del día de Chile al panel, única excepción a la regla 5; las automatizaciones de la Épica 11 se disparan igual y su criterio de CPU pasa a ser el tiempo de esa visita, con umbral `PENDIENTE_DESARROLLADOR` [documento: RDA-009 y registro, 2026-12-03].

### 6. Lo medido que sirve de referencia

| Dato | Valor | Origen |
| :--- | :---- | :----- |
| Restauración en la réplica (04-04) | 6,2 s, una sola medición, respaldo de 1.547.831 bytes | [documento: bitacora-04-04] |
| Duración de la petición que generó un respaldo (2026-11-03 y 04) | 0,861 s y 1,994 s, con volcados de unos 1,48 MB | [documento: respaldo.md, sección 6, nota del 2026-11-04] |
| Tamaño del volcado de producción hoy | 1.635.979 bytes (20 de 20 tablas) | [consola: respaldo del 2026-12-03, 20:44:38] |
| CPU de la consola en la limpieza de la 06-01 | 0,53 s y 0,63 s; `mantencion_diaria` 0,01 s | [consola] |
| Arranque en frío del worker (`aplicacion_lista`, `ready_in`) | 0,33 a 0,60 s y 1 a 2 s | [documento: despliegue.md, filas de la 05-01 y 05-02] |

**El volcado de hoy no está medido por esta iteración** [dicho]; las dos duraciones de petición de arriba son del camino web de noviembre, con un volcado 10 % menor, y no se tomaron como medición. D3 propone cómo medirlo.

## Alcance

1. **Una función de orquestación** (nombre y módulo `PENDIENTE_DESARROLLADOR`) que ejecuta los pasos en orden **métricas → purga → respaldo** (lo más caro al final: si falla o se corta, lo barato ya quedó hecho [inferido]). La llaman el panel y la orden manual; no se reimplementa nada en dos sitios.
2. **Pasos independientes con manejo de error propio.** Cada paso corre aislado: si uno falla, se registra con `logger.exception` y los demás se ejecutan igual. La orquestación **nunca** hace fallar al panel (regla 8.4: la captura amplia se permite porque el código no puede fallar hacia el usuario sin protección, y siempre registra). Cada escritura de varias filas va en su propio `transaction.atomic()` con la captura **fuera** del bloque (regla 8.3).
3. **Purga:** absorbe `purgar_registros` (01-01): elimina los eventos anteriores a la retención de 365 días y registra cuántos. Qué pasa con el archivo `purgar_registros.py` (conservarlo como envoltorio delgado o eliminarlo): `PENDIENTE_DESARROLLADOR` (eliminar o mover archivos exige consulta, `AGENTS.md`, sección 6). La retención de **otras** tablas (por ejemplo `HistorialBD`) es de la 06-03.
4. **Respaldo los días 1 y 15 de cada mes, en hora de Chile** (`timezone.localdate()`, no `datetime.now()` ni el día de UTC): usa `generar_respaldo_mysql()` y deja el evento `respaldo_generado` sin usuario (de sistema). Si nadie abre el panel ese día, qué pasa: D2. La orden manual necesita una forma de pedir el respaldo cualquier día (por ejemplo una opción explícita), porque el día 0 exige generar un respaldo manual en producción (RDA-021, criterio de la épica); el nombre de la opción: `PENDIENTE_DESARROLLADOR`.
5. **Registro de la ejecución:** inicio, resultado de cada paso (hecho, no corresponde hoy, fallido, cuántas filas) y fin, con el tiempo de pared de cada paso y de la visita completa, y la **CPU del proceso más la de los procesos hijos** (el volcado corre en un hijo): el registro actual no la cuenta (ver «Riesgos», R4). Dónde queda (solo `server.log` o también la tabla de eventos): D4.
6. **Retirar la llamada de `estadisticas_bd`** (`views.py:1441`) y poner esa vista bajo la prueba de cero escrituras con GET. **El panel conserva** su llamada, que pasa a ser la de la orquestación (D1).
7. **Sin dependencia de `datetime.now()`** para decidir el día: un solo criterio de «día de Chile» para los tres pasos (`timezone.localdate()`), con la hora congelable en pruebas.
8. **Documentación operativa** en `docs/operacion/`: cómo se dispara, cómo se ejecuta a mano, qué mirar en el registro, qué hacer si un paso falla. **Reemplaza** la «nota de renovación de la tarea programada» que la definición de la épica pedía a esta iteración: ya no hay tarea que renovar (ver «Contradicciones»).

## Fuera de alcance

- Crear, renovar o vigilar tareas de PythonAnywhere (descartadas).
- Hilos, Celery o cualquier proceso en segundo plano: el plan gratuito no los permite [dicho].
- Rotación de volcados por antigüedad, umbral de espacio libre, crecimiento de `media/referencias/` y retención de `HistorialBD`: 06-03. Pantalla de la base: 06-04. Modo estricto: 06-05.
- Aviso por correo si la mantención no corre: Épica 11 (11-01 depende de esta iteración).
- Respaldo fuera del servidor: Épica 14 (destino `PENDIENTE_DESARROLLADOR`).
- Redactar las iteraciones 06-03 a 06-05 y cerrar la Épica 06.
- Editar `AGENTS.md`, `plan-de-trabajo.md` o cualquier documento protegido: solo se proponen los textos en la bitácora de redacción.

## Decisiones abiertas (`PENDIENTE_DESARROLLADOR`)

No se decide ninguna. La opción **recomendada va primero** y es solo una propuesta.

### D1 · Dónde se disparan la purga y el respaldo

- **A (recomendada) · En la misma primera visita del día, junto con las métricas.** Qué pasa: el panel ejecuta los tres pasos en orden y las visitas siguientes no hacen nada. Costo: ninguno nuevo en código ni interfaz; mantiene un solo punto de disparo, como decidió el desarrollador para las métricas. Riesgo: los días 1 y 15, la primera visita espera el volcado (ver D3) y el único worker queda ocupado; y la excepción a la regla 5 crece de «una fila de métricas» a «borrar filas y generar un archivo» (D6).
- **B · Aparte: el panel solo registra las métricas y dispara purga y respaldo con una segunda petición POST, hecha por JavaScript después de cargar el panel.** Qué pasa: la página aparece de inmediato y el respaldo corre en otra petición, con CSRF y sin GET que escriba (esa parte cumpliría la regla 5 sin ampliar la excepción). Costo: una ruta nueva (bajo `api/`, `AGENTS.md`, sección 9), JavaScript en `index.js` y su prueba. Riesgo: si el usuario cierra la pestaña antes, la petición puede cortarse a medias; el único worker igual queda ocupado mientras el volcado corre, y la siguiente petición del usuario espera igual.
- **C · Solo manual, sin disparo automático.** Qué pasa: el desarrollador corre `mantencion_diaria` cuando quiere. Costo: nada de código nuevo. Riesgo: depende de que alguien se acuerde; es lo que hoy deja la purga sin ejecutar y contradice el objetivo de la épica («que el mantenimiento ocurra solo»).

### D2 · «Ponerse al día»: si nadie abre el panel el 1 o el 15

- **A (recomendada) · Sí: se respalda en la primera visita posterior al corte pendiente.** Qué pasa: el paso mira cuál fue el último día 1 o 15 ya pasado y, si falta su respaldo automático, lo hace en la primera visita después. Costo: hace falta una marca de «ya se hizo este corte» (el evento `respaldo_generado` sin usuario, o un prefijo propio del archivo), con pruebas de bordes (cambio de mes, días 31, 1 y 15). Riesgo: dos respaldos si la marca falla; un respaldo con fecha tardía respecto del corte.
- **B · No: solo si la visita cae justo el día 1 o el 15.** Qué pasa: un respaldo perdido se pierde hasta el corte siguiente (hasta 14 o 16 días sin respaldo automático). Costo: mínimo, sin estado. Riesgo: ese hueco coincide con el umbral de alerta de 16 días que la 06-04 ya planea mostrar [documento: definición de la épica]: la alerta saltaría por diseño.
- **C · Respaldar cuando el último respaldo tenga más de N días, sin mirar el día del mes.** Qué pasa: se elimina el calendario fijo. Costo: lógica de antigüedad parecida a la de la 06-03. Riesgo: **cambia la decisión del desarrollador del 2026-10-27** (días 1 y 15), así que solo cabe si él la modifica.

### D3 · Tiempo aceptable de la primera visita con volcado

El volcado corre dentro de la petición y retiene al único worker. Hay referencias, no una medición: restauración de 6,2 s [documento: 04-04] y peticiones de respaldo de 0,861 s y 1,994 s con un volcado 10 % menor [documento: respaldo.md]. El valor numérico del umbral: `PENDIENTE_DESARROLLADOR`.

- **A (recomendada) · Medir primero, fijar un umbral y poner un tope de tiempo al volcado.** Qué pasa: con la medición en la réplica y en producción (ver abajo) el desarrollador fija cuánto está dispuesto a esperar; el volcado se corta si pasa ese tope, se registra y queda para la siguiente visita (se apoya en D2 = A). Costo: un `timeout` en la llamada a `mysqldump`, que comparte `generar_respaldo_mysql()` con el botón web; hay que borrar el `.sql` parcial. Riesgo: un tope muy bajo deja de respaldar sin que nadie lo note si no hay aviso (D5).
- **B · Solo medir y registrar el tiempo, sin tope.** Qué pasa: cada respaldo anota su duración en el registro y se decide con datos reales. Costo: el más bajo. Riesgo: un volcado que algún día tarde mucho deja la web sin respuesta para esa visita, sin límite.
- **C · No medir.** Qué pasa: se acepta que son unos pocos segundos por el tamaño actual. Costo: ninguno. Riesgo: el volcado crece con la base; el ruido de red hacia el servidor de MySQL de PythonAnywhere no se conoce.

**Cómo medirlo en la réplica (propuesta; lo ejecuta el desarrollador, no el agente: `mysqldump` está en la lista «requiere consulta previa», `AGENTS.md`, sección 6):**

1. Con la réplica fresca (`manzagrafica_replica`, `docs/operacion/replica-local.md`), invocar `generar_respaldo_mysql(prefijo='medicion')` **al menos 10 veces**, la primera por separado (caché fría) y las demás seguidas.
2. Anotar por corrida el tiempo de pared (`time.perf_counter()`) y el tamaño del archivo; informar mínimo, mediana y máximo. Borrar los archivos de medición y comprobar que la rotación por cantidad no se llevó respaldos reales de la réplica.
3. Anotar que **la réplica corre MySQL en Docker en la misma máquina**, sin la red hacia el servidor de base de datos de PythonAnywhere: el valor de la réplica es un **piso**, no la cifra de producción.
4. En producción, el día 0 de la iteración: ejecutar el respaldo manual con la orden y anotar su tiempo de pared y su CPU (consola, que sí consume los 100 s) como segundo dato.
5. Repetir con los volcados de tamaño distinto que tenga la réplica solo si hace falta ver cómo escala; sin datos de clientes en el informe.

Si la medición va en un script, es parte de la ejecución (`scripts/diagnostico/`, solo réplica, como `consultas_por_pagina.py` [documento: registro]), no de esta redacción.

### D4 · ¿Se suman tipos de evento o solo `server.log`?

- **A (recomendada) · Solo `server.log` (`pedidos.mantencion`) para inicio, fin, resultado por paso, tiempo y CPU; y el evento `respaldo_generado` ya existente, sin usuario, para cada respaldo automático.** Qué pasa: no hay migración. Que un día no se ejecutó se ve porque falta su fila de `HistorialBD`, que es la prueba diaria. Costo: nada que migrar; la 06-04 puede distinguir los respaldos automáticos por el evento sin usuario. Riesgo: `server.log` rota y no se consulta desde la pantalla: la ejecución de la purga no queda en un lugar durable.
- **B · Un tipo nuevo (por ejemplo `mantencion_ejecutada`) con un resumen por visita.** Qué pasa: queda una fila de evento por día de Chile, consultable en la pantalla de registros. Costo: migración de Clase 1 (como la `0009`, `sqlmigrate` debe mostrar `-- (no-op)`) con su `migrate` en producción; actualizar la estimación de crecimiento de RDA-008 (unas 365 filas por año). Riesgo: es una ventana de despliegue más; el inventario es cerrado a propósito.
- **C · Un tipo por paso (`mantencion_metricas`, `mantencion_purga`, …).** Qué pasa: detalle por paso en la tabla. Costo: más tipos y más filas por día. Riesgo: sube el crecimiento de la tabla de eventos para poco valor adicional.

### D5 · Aviso si no se ejecutó varios días (Épica 11)

Con el disparo por visita, «no se ejecutó» significa que nadie abrió el panel, o que un paso falla todos los días y solo queda en el registro.

- **A (recomendada) · Sin aviso en la 06-02: el hueco se ve en la 06-04 y el correo lo trae la Épica 11.** Qué pasa: los días sin fila de `HistorialBD` y la antigüedad del último respaldo se muestran en la pantalla que rediseña la 06-04 (alerta si pasa de 16 días [documento: definición de la épica]). Costo: ninguno ahora. Riesgo: un paso que falla cada día solo se nota si alguien mira `server.log`, hasta que existan la 06-04 y la 11-01.
- **B · Un aviso en el panel (una línea «el último respaldo automático fue hace N días» o «el paso X falló»).** Qué pasa: se ve en cuanto alguien entra. Costo: estado que guardar (requiere D4 = B o leer el último archivo), plantilla y cumplir `DESIGN.md`; es interfaz nueva y se solapa con la 06-04. Riesgo: alcance fuera de la iteración sin una decisión de producto.
- **C · Un correo ahora.** No viable: no hay canal de correo hasta la 11-01 y el acceso saliente está limitado a la lista blanca [documento: registro, 11-01; AGENTS.md, sección 4].

### D6 · ¿RDA-026 para ampliar la excepción de la regla 5?

Hoy la excepción cubre una sola cosa: `registrar_metricas_diarias()` escribe como mucho una fila de `HistorialBD` por día de Chile [documento: `AGENTS.md`, regla 5; RDA-009]. D1 = A suma una **purga que borra filas** y un **respaldo que escribe un archivo y un evento** dentro de un GET, y choca además con la regla 10 de `AGENTS.md` («ninguna tarea periódica ni operación lenta corre en el ciclo de una petición»). La RDA-025 es la última escrita; la numeración libre es la **RDA-026** [documento: decisiones.md].

- **A (recomendada) · Sí: redactar la RDA-026.** Qué pasa: queda decidido con su contexto, alternativas y consecuencias que la excepción cubre los tres pasos, con sus límites (primera visita autenticada del día de Chile, un paso a la vez con su propio error, tope de tiempo del volcado) y que **excepciona también la regla 8.10**. Costo: un texto; la edición de `AGENTS.md` la hace el desarrollador (propuesta en la bitácora). Riesgo: ninguno técnico; sin la RDA la tarea contradice una regla aceptada y `AGENTS.md`, sección 11, manda detenerse.
- **B · No: otra «Actualización» de la RDA-009, como la del 2026-12-03.** Qué pasa: sigue el precedente, sin número nuevo. Costo: un párrafo. Riesgo: una excepción a dos reglas de `AGENTS.md` queda enterrada dentro de la RDA de las métricas y es más difícil de encontrar.
- **C · Sin RDA si D1 = B** (el POST diferido cumple la regla 5). Qué pasa: solo queda la excepción de la regla 10 por operación lenta, más pequeña. Costo: depende de D1. Riesgo: sigue siendo una excepción a una regla aceptada, que conviene escribir igual.

### Puntos de diseño que dependen de D1 a D6 (a resolver al ejecutar)

| Punto | De qué depende |
| :---- | :------------- |
| Marca de «ya se ejecutó la purga y el respaldo hoy» (la de las métricas es su fila de `HistorialBD`) | D2 y D4 |
| Nombre de la opción de la orden manual para forzar el respaldo | Alcance, punto 4 |
| Qué pasa con `purgar_registros.py` | Alcance, punto 3 (eliminar o mover archivos exige consulta) |
| Umbral numérico del tiempo de la primera visita | D3 |
| Cómo se cierra AUD-01-007 | D6 |

## Pruebas esperadas (regla 15: se escriben antes y fallan con el código actual)

Ninguna ejecuta `mysqldump`: se reemplaza `generar_respaldo_mysql`, como hace R6c [documento: pruebas.md]. La hora se congela con `ayudas.congelar_hora`.

1. **Pasos independientes:** si el paso de purga lanza una excepción, las métricas y el respaldo igual se ejecutan; y si falla el respaldo, las métricas y la purga ya quedaron hechas. El panel responde 200 en todos los casos y cada fallo deja un `logger.exception` (`assertLogs('pedidos.mantencion')`), sin texto técnico en la respuesta.
2. **Día de respaldo en hora de Chile:** a las 22:00 de Chile del día 1 (01:00 UTC del día 2) **sí** respalda; a las 21:30 del día 31 (ya es día 1 en UTC) **no** respalda; el 15 sí, el 14 y el 16 no, y los días 28 a 31 no. Con `localdate()` y no con el día de UTC.
3. **Una vez por día:** la primera visita del día ejecuta los tres pasos y la segunda no ejecuta ninguno (no hay `INSERT`, `DELETE` ni llamada a `generar_respaldo_mysql`); la primera visita del día siguiente de Chile sí.
4. **Ponerse al día (si D2 = A):** sin respaldo del corte del día 1, una visita el día 3 respalda; una segunda visita el mismo día no repite. Sin respaldo del corte, pero con la marca puesta, no repite.
5. **Purga:** con eventos de 366 y de 364 días, elimina solo los primeros y registra cuántos; el borrado va en `transaction.atomic()` y, si falla, no deja nada a medias (regla 3).
6. **Registro:** inicio, un resultado por paso (con tiempo de pared) y fin en `pedidos.mantencion`; ningún `print` (regla 8.8).
7. **Cero escrituras con GET:** `estadisticas_bd` pasa a la prueba de cero escrituras de la 06-01, que hoy la excluye a propósito. `dashboard` conserva su prueba propia.
8. **Orden manual:** `call_command('mantencion_diaria')` imprime el resumen por paso y deja las mismas filas y eventos que la visita; con la opción de forzar, respalda cualquier día.
9. **Eventos (D4 = A):** un respaldo automático deja `respaldo_generado` con `usuario` nulo y sin datos de negocio; no hay tipo nuevo. Con D4 = B se suma la prueba del tipo y de su `sqlmigrate`.
10. **Consultas del panel (regla 12):** número de consultas de la **segunda** visita (sin pasos) y de la primera; antes y después en la bitácora.
11. Línea base: **592 pruebas, `OK`, sin fallos esperados** (06-01) [consola]; se registra el número antes y después.

## Pasos

1. **Medir el volcado** en la réplica según D3 (el desarrollador) y anotar tiempo mínimo, mediana y máximo, sin datos de clientes.
2. Escribir las pruebas (fallan).
3. Escribir la orquestación y moverla al panel; retirar la llamada de `estadisticas_bd`; extender la orden manual (alcance, puntos 1 a 7).
4. Verificación local: `test`, `check`, `makemigrations --check --dry-run` (sin cambios, salvo D4 = B, con `sqlmigrate` de la migración y su clase), revisión de pantallas del panel y de «Estadísticas» de la base a 360 y 1280 px, claro y oscuro, si Playwright está disponible. **No abrir el panel en el servidor de pruebas un día 1 o 15** sin reemplazar el volcado: ese día correría `mysqldump` contra la base inventada [inferido].
5. **Ensayo en la réplica** (desarrollador): respaldo de la réplica; `mantencion_diaria` y su opción de forzar el respaldo; verificar el archivo con `scripts/verificar_respaldo.py`.
6. Documentación operativa, evidencia con los comandos exactos, bitácora y registro.

## Despliegue y día 0 (RDA-021; lo hace el desarrollador)

| Paso | Quién | Qué |
| :--- | :---- | :-- |
| 1 | Desarrollador | Respaldo de producción descargado y verificado (`docs/operacion/respaldo.md`, secciones 2 y 3) |
| 2 | Desarrollador | Etiqueta anotada (propuesta `v6.2-mantencion-diaria`) y despliegue (`despliegue.md`, sección 3); `migrate --plan` sin operaciones (si D4 = A) |
| 3 | Desarrollador | En la consola de PythonAnywhere: `mantencion_diaria` a mano y anotar la salida, el tiempo de pared y la CPU (incluidos los hijos) |
| 4 | Desarrollador | **Respaldo manual** con la orden (opción de forzar): descargar y verificar con `scripts/verificar_respaldo.py` (criterio de la épica, RDA-021) |
| 5 | Desarrollador | Día 0: abrir el panel dos veces (la primera ejecuta; la segunda no); abrir «Estadísticas» de la base: sin escritura; contar `HistorialBD` antes y después (como mucho una fila más) y el registro de errores **después** del uso |
| 6 | Desarrollador | El **primer respaldo automático de un día 1 o 15** (el siguiente es el 2026-12-15 [inferido por calendario]) queda como evento por registrar, **sin plazo y sin bloquear el cierre** (criterio de la épica, RDA-021) |
| — | Agente | Prepara los comandos exactos en la evidencia; **no ejecuta nada en producción** (`AGENTS.md`, sección 6) |

## Plan de retroceso

- **Falla el código** (5xx en el panel o en «Estadísticas», cifras incoherentes, el panel tarda de más): caso 1 de `docs/operacion/retroceso.md` (volver a `v6.1-fechas-locales`). No hay migración si D4 = A; con D4 = B la migración es de Clase 1 y no se revierte (no-op).
- **Una purga borró de más:** caso 3, restaurar el respaldo del paso 1. Hoy se esperan 0 filas purgables ([inferido], punto 3 de «Qué pasa hoy»); el ensayo de la orden las cuenta antes.
- **Un respaldo automático dejó el disco corto o empujó fuera uno manual:** se descarga y verifica el que quede y se decide a mano (riesgo R3); el borrado de la rotación no se revierte.
- Regla de retroceso: cualquier 5xx en las pantallas tocadas, o un conteo de `HistorialBD` mayor que una fila por día.

## Criterios de término

1. Las pruebas de «Pruebas esperadas» en verde; todas fallaron antes de la corrección (regla 15).
2. Cada paso aislado: un fallo de purga o de respaldo no rompe el panel ni impide los otros (probado).
3. Ninguna vista de lectura escribe en la base salvo el panel; `estadisticas_bd` incluida en la prueba de cero escrituras.
4. El respaldo de los días 1 y 15 usa el día de Chile (probado con hora fijada).
5. Despliegue con día 0 registrado en la evidencia: orden manual, respaldo manual verificado con `scripts/verificar_respaldo.py`, primera y segunda visita del panel (RDA-021).
6. CPU (con hijos) y tiempo de pared de la orden medidos en producción y anotados; el umbral de la primera visita, fijado por el desarrollador (D3).
7. La decisión sobre la RDA-026 (D6) tomada y, si procede, escrita.
8. **No bloquea el cierre:** el primer respaldo automático de un día 1 o 15 como evento por registrar (RDA-021).

## Riesgos

| # | Riesgo | Mitigación propuesta |
| :- | :----- | :------------------- |
| R1 | La primera visita de un día 1 o 15 espera el volcado, sumado al arranque en frío del worker | D3: medir, tope de tiempo, y D2/D1 B si hiciera falta |
| R2 | Un volcado cortado a mitad deja un `.sql` parcial que la rotación cuenta entre los 5 | La limpieza de `_borrar_si_existe` ya borra el archivo ante un fallo [código]; el tope de D3 debe hacer lo mismo |
| R3 | La rotación por cantidad (5) borra un respaldo manual reciente con cada respaldo automático hasta que la 06-03 la rediseñe | `PENDIENTE_DESARROLLADOR`: aceptarlo hasta la 06-03 (cada respaldo manual ya se descarga y verifica en local, protocolo 00-02) o ajustar la rotación aquí |
| R4 | `mantencion_diaria` mide la CPU con `time.process_time()`, que **no incluye a los procesos hijos** [inferido de la documentación de Python]: la CPU de `mysqldump` quedaría fuera de la cifra | Sumar la CPU de los hijos (ver «Qué se aprende»); la prueba lo cubre |
| R5 | Una consola y una visita al panel corren a la vez y duplican el respaldo | Baja probabilidad con un solo worker; la marca de «ya se hizo» (D2/D4) lo reduce |
| R6 | La purga no se puede probar con datos reales hasta ~2027-10-25 | Prueba con eventos de fechas viejas fabricados |
| R7 | Un día sin visitas no deja fila ni respaldo | D2 = A para el respaldo; D5/06-04 para verlo |
| R8 | Excepción a las reglas 5 y 8.10 sin RDA | D6 |

## Por qué va en este orden

La 06-03 (rotación y disco) y la 06-04 (pantalla de la base) leen y completan lo que deja esta orden: hace falta primero un disparador con pasos aislados, medido y con su registro. Va después de la 06-01 porque el día de Chile y la fila diaria de métricas son la base de los tres pasos [inferido].

## Qué se aprende

- **Aislar cada paso.** Un paso no debe poder romper a los otros ni al usuario. *Ejemplo, no es código del proyecto:*

  ```python
  def ejecutar_paso(nombre, funcion):
      try:
          return funcion()
      except Exception:
          logger.exception('mantencion: falló el paso %s', nombre)
          return None
  ```

  Si el paso escribe varias filas, el `transaction.atomic()` va **dentro** de `funcion`, y la captura, **fuera** (regla 8.3).
- **Tiempo de pared frente a CPU.** Con un solo worker lo que cuenta para el usuario es cuánto espera (tiempo de pared); los 100 s son CPU de consolas y tareas. *Ejemplo, no es código del proyecto:*

  ```python
  import resource, time
  inicio = time.perf_counter()
  hijos_antes = resource.getrusage(resource.RUSAGE_CHILDREN)
  # ...paso que lanza un subproceso...
  espera = time.perf_counter() - inicio
  hijos = resource.getrusage(resource.RUSAGE_CHILDREN)
  cpu_hijos = (hijos.ru_utime + hijos.ru_stime) - (hijos_antes.ru_utime + hijos_antes.ru_stime)
  ```

  `time.process_time()` no suma a los hijos. `resource` existe en Linux (PythonAnywhere) y no en Windows: en el PC del desarrollador la función debe degradar sin romper [inferido].
- **«Una vez por día» necesita una marca.** Lo que repite un efecto (borrar, respaldar) debe poder preguntar «¿ya lo hice hoy?» a algo durable; el día se calcula siempre en Chile.
- **Un volcado no se prueba con el volcado:** se reemplaza la función que lanza `mysqldump` y se prueba la lógica de cuándo y cómo se llama.

## Contradicciones detectadas (documentos que aún dicen lo anterior)

1. **`definicion-epica-06.md`** hablaba de Tasks, hora en UTC, renovación cada cuatro semanas, «cuáles generó la tarea programada» y de un criterio de término atado a «la primera ejecución programada»: **reescrito en esta entrega**.
2. **`plan-de-trabajo.md`** (D3, D8, 6.2 y el criterio de salida de la Fase 6) sigue hablando de tarea programada y de «vistas que ya no realizan escrituras»: solo se **propone** el texto en la bitácora.
3. **`AGENTS.md`** (línea 50: la tarea diaria como característica del hosting; línea 199: «CPU de la tarea programada»; regla 5 y regla 8.10): solo se **proponen** los textos.
4. **«Épica 15 → AWS» [dicho]** frente a RDA-022 (AWS salió del plan) y a la ausencia de una Épica 15 en `_planificacion/`: no se cita como hecho.
5. **AUD-01-007** pide retirar la escritura de mantenimiento de las vistas de lectura; la decisión del 2026-12-03 conserva la del panel (D6).
6. **Criterio de CPU** (plan 6.2, «sí aplica a las tareas programadas»): con el disparo por visita los 100 s no cuentan para la web app [dicho]; el criterio vigente es el tiempo de la primera visita (D3).
7. **Nota de renovación de la tarea programada** que la definición asignaba a esta iteración (decisión del desarrollador del 2026-12-03): superada el mismo día por el descarte de las Tasks.
8. **Registro de pendientes:** las filas «Hora de la tarea programada (en UTC)» y «¿La orden de mantención avisa si no se ejecutó…?» se actualizaron (la primera, tachada; la segunda, D5).
