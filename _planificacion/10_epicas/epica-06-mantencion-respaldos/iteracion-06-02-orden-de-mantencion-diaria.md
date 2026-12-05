# Iteración 06-02 · Orden de mantención diaria

- **Épica:** 06 · Mantención automatizada y respaldos
- **Estado:** **Terminada (2026-12-05), por decisión expresa del desarrollador** (dicha por él en el chat; excepción a `AGENTS.md`, sección 10, paso 8, que deja la iteración en `En revisión`, como en la 06-01), **con una salvedad:** la evidencia principal es la **fila de `HistorialBD` del día** (146 filas; creada a las 13:17:24 de Chile del 2026-12-05, solo por la mantención), porque **los logs de PythonAnywhere no son confiables como prueba** (no muestran ninguna línea de `mantencion_diaria`, ni siquiera una petición que sí ocurrió). **No consta el tiempo ni la CPU de la primera visita web** (criterio no cumplido en esa parte, ver «Criterios de término», 6); solo se midió el de la orden manual (2,86 s). Desplegada el 2026-12-04 como `v6.2-mantencion-diaria` ([evidencia-06-02](evidencia-06-mantencion-respaldos/evidencia-06-02.md), secciones 4 y 5). ~~**En revisión · fases 1 y 2 hechas en local el 2026-12-04; falta el despliegue y el día 0**~~ (historia: [bitacora-06-02-fase-2](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-02-fase-2.md), [evidencia-06-02](evidencia-06-mantencion-respaldos/evidencia-06-02.md)). Fase 1 en `c0767b8`; en la fase 2 el desarrollador fijó el tope del volcado en **15 s** y el umbral de la primera visita en **5 s** (D3, con las mediciones de abajo) y el agente completó las pruebas 4 y 4 bis y la del umbral. ~~**Pendiente · fase 1 hecha en local el 2026-12-04, sin despliegue**~~ (historia de la fase 1: redactada el 2026-12-03; D1 a D6 decididas el 2026-12-03, dichas por el desarrollador en el chat). ~~Pendiente (redactada el 2026-12-03; D1 a D6 abiertas).~~ ~~No se ha escrito código, ni pruebas, ni migraciones, ni se ha tocado producción.~~ La fase 1 ([bitacora-06-02-fase-1](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-02-fase-1.md)) dejó la orquestación, la orden manual, el panel, `estadisticas_bd` sin escritura, las pruebas 1 a 3 y 5 a 10, el script de medición y la documentación operativa. **La fase 2** (el desarrollador mide el volcado y fija el tope y el umbral; después el agente completa la prueba 4 y la 4 bis, la evidencia y el despliegue) sigue abierta. Siguen `PENDIENTE_DESARROLLADOR`: el umbral numérico de la primera visita y el tope del volcado, hasta medir (D3); en el código son `None` (`pedidos/mantencion.py`) y no cortan ni avisan. Sin migraciones; no se tocó producción ([bitacora-06-02-redaccion](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-02-redaccion.md), [bitacora-06-02-decisiones](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-02-decisiones.md)).
- **Nombre:** antes «Orden de mantención diaria y tarea programada»; el 2026-12-03 se descartó la tarea programada (RDA-009, actualización de esa fecha) y se quitó del nombre.
- **Subfase del plan:** 6.2 (`plan-de-trabajo.md`, «FASE 6»; su texto sigue hablando de una tarea programada: propuesta de cambio en la bitácora de redacción).
- **Depende de:** 06-01 `Terminada` (2026-12-03, `v6.1-fechas-locales`) [documento: registro].
- **Es dependencia de:** 06-03 (gestión del disco: la rotación y el umbral de disco corren dentro de esta orden) y 06-04 (pantalla de la base: lee lo que esta orden deja) [documento: registro, sección 1]. También de la 11-01 (canal de correo) [documento: registro]. **El lugar de la 06-05 frente a esta iteración sigue `PENDIENTE_DESARROLLADOR`** (no depende de ella según la definición de la épica; no se decide aquí).
- **RDA relacionadas:** RDA-009 (una sola orden; actualización del 2026-12-03: el disparador es la primera visita del día al panel), **RDA-026** (2026-12-03: amplía la excepción de la regla 5 y de la regla 8.10 a la mantención diaria; [decisiones.md](../../00_producto/decisiones.md)), RDA-008 (inventario cerrado de eventos, sin tipos nuevos), RDA-007 (un despliegue, un propósito; etiqueta), RDA-021 (día 0 y retroceso, sin esperas), RDA-004 (plan gratuito).
- **Hallazgos que trata:** AUD-01-007 (Alta, «escritura de mantenimiento dentro del ciclo de petición de dos vistas de lectura»): **aceptada con excepción** el 2026-12-03 (RDA-009 y RDA-026) en lo que toca al panel, que conserva la escritura; la de `estadisticas_bd` la retira esta iteración. ~~Cómo se cierra el hallazgo: `PENDIENTE_DESARROLLADOR`.~~ Ver «Contradicciones».
- **Cambio de esquema:** **ninguno** (D4 = A: sin tipos de evento nuevos, sin migración). ~~Salvo que D4 = B (nuevo tipo de evento: migración de Clase 1, como la `0009`).~~ Si la ejecución descubriera que hace falta una, se detiene y se consulta (`AGENTS.md`, sección 11).
- **Respaldo previo al despliegue:** obligatorio, por el protocolo y porque la purga borra filas de `RegistroEvento` (aunque hoy se esperan 0, ver «Qué pasa hoy», punto 3).
- **Etiqueta:** `v6.2-mantencion-diaria` (anotada, objeto `9e3d960`, sobre `652f096`; desplegada el 2026-12-04 a las 15:24:54). ~~`PENDIENTE_DESARROLLADOR`~~ Retroceso: `v6.1-fechas-locales` (`83b7988`) [documento: despliegue.md, sección 5].
- **Archivos que tocará la ejecución (previsto) [inferido]:** `pedidos/views.py` (`dashboard` y `estadisticas_bd`), `pedidos/management/commands/mantencion_diaria.py`, `pedidos/utils.py` o un módulo nuevo de servicio para la orquestación, `pedidos/tests/`, y `generar_respaldo_mysql()` de `pedidos/utils.py` para el tope de tiempo (D3, ver «Puntos de diseño»). ~~Si D4 = B, `pedidos/models.py` más una migración.~~ `purgar_registros.py` queda por decidir (ver «Alcance», punto 3). No toca configuración, dependencias ni estáticos.

## Objetivo

Que la mantención diaria (métricas, purga y respaldo de los días 1 y 15) se ejecute **una sola vez por día de Chile, con la primera visita al panel**, con **cada paso independiente** (un fallo no impide los otros ni rompe el panel), que deje **registro de su ejecución, su tiempo y su CPU**, y que la orden manual `mantencion_diaria` haga exactamente lo mismo desde una consola. `estadisticas_bd` deja de escribir con GET.

## Cómo se lee este documento

Cada dato lleva su origen: **[código]** (verificado leyendo o con grep el 2026-12-03), **[documento]** (otro archivo de `_planificacion/` o `docs/`), **[consola]** (pegado por el desarrollador), **[dicho]** (lo afirma el desarrollador) o **[inferido]** (deducción mía, por confirmar). **D1 a D6 las decidió el desarrollador el 2026-12-03** [dicho en el chat]; en «Decisiones» cada opción descartada está tachada con su razón. Los ejemplos de «Qué se aprende» **no son código del proyecto**.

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
- Las Tasks de PythonAnywhere se descartan porque la tarea gratuita se detiene si no se renueva [documento: RDA-009, 2026-10-27 y actualización del 2026-12-03]. ~~El desarrollador agrega que una «Épica 15» migrará todo a AWS [dicho]; esa épica no existe en los documentos y la RDA-022 dice que AWS salió del plan.~~ **(2026-12-03)** Lo de «Épica 15 → AWS» es una **intención del desarrollador, no una decisión ni un plan documentado**: no se cita como hecho y esta iteración no depende de ella (ver «Contradicciones»).
- El disparador es la primera visita del día de Chile al panel, única excepción a la regla 5; las automatizaciones de la Épica 11 se disparan igual y su criterio de CPU pasa a ser el tiempo de esa visita, con umbral `PENDIENTE_DESARROLLADOR` [documento: RDA-009 y registro, 2026-12-03].

### 6. Lo medido que sirve de referencia

| Dato | Valor | Origen |
| :--- | :---- | :----- |
| Restauración en la réplica (04-04) | 6,2 s, una sola medición, respaldo de 1.547.831 bytes | [documento: bitacora-04-04] |
| Duración de la petición que generó un respaldo (2026-11-03 y 04) | 0,861 s y 1,994 s, con volcados de unos 1,48 MB | [documento: respaldo.md, sección 6, nota del 2026-11-04] |
| Tamaño del volcado de producción hoy | 1.635.979 bytes (20 de 20 tablas) | [consola: respaldo del 2026-12-03, 20:44:38] |
| CPU de la consola en la limpieza de la 06-01 | 0,53 s y 0,63 s; `mantencion_diaria` 0,01 s | [consola] |
| Arranque en frío del worker (`aplicacion_lista`, `ready_in`) | 0,33 a 0,60 s y 1 a 2 s | [documento: despliegue.md, filas de la 05-01 y 05-02] |

**El volcado de hoy no está medido por esta iteración** [dicho]; las dos duraciones de petición de arriba son del camino web de noviembre, con un volcado 10 % menor, y no se tomaron como medición. D3 (decidida) fija cómo medirlo.

### 7. Qué escribe `registrar_evento` y qué pasa si falla (cuenta para la marca de D2)

`registrar_evento` programa la escritura con `transaction.on_commit` y **absorbe cualquier error**: ante un fallo deja un `logger.exception` y sigue, sin avisar a quien la llamó [código: `eventos.py:28-57`]. Si el evento `respaldo_generado` sirve de marca de «este corte ya se respaldó» (D2 = A, D4 = A), un evento que no se escribió deja al corte sin marca aunque el archivo exista: ver R9.

## Alcance

1. **Una función de orquestación** (nombre y módulo `PENDIENTE_DESARROLLADOR`) que ejecuta los pasos en orden **métricas → purga → respaldo** (lo más caro al final: si falla o se corta, lo barato ya quedó hecho [inferido]). La llaman el panel y la orden manual; no se reimplementa nada en dos sitios.
2. **Pasos independientes con manejo de error propio.** Cada paso corre aislado: si uno falla, se registra con `logger.exception` y los demás se ejecutan igual. La orquestación **nunca** hace fallar al panel (regla 8.4: la captura amplia se permite porque el código no puede fallar hacia el usuario sin protección, y siempre registra). Cada escritura de varias filas va en su propio `transaction.atomic()` con la captura **fuera** del bloque (regla 8.3).
3. **Purga:** absorbe `purgar_registros` (01-01): elimina los eventos anteriores a la retención de 365 días y registra cuántos. Qué pasa con el archivo `purgar_registros.py` (conservarlo como envoltorio delgado o eliminarlo): `PENDIENTE_DESARROLLADOR` (eliminar o mover archivos exige consulta, `AGENTS.md`, sección 6). La retención de **otras** tablas (por ejemplo `HistorialBD`) es de la 06-03.
4. **Respaldo los días 1 y 15 de cada mes, en hora de Chile** (`timezone.localdate()`, no `datetime.now()` ni el día de UTC): usa `generar_respaldo_mysql()` y deja el evento `respaldo_generado` sin usuario (de sistema). **Si nadie abre el panel el 1 o el 15, el respaldo se pone al día en la visita siguiente** (D2 = A), con una marca de «este corte ya se respaldó» (punto de diseño). **Tope de tiempo del volcado** (D3 = A): el volcado se corta si pasa el tope, se borra el `.sql` parcial, se registra y el corte queda pendiente; el valor del tope: `PENDIENTE_DESARROLLADOR` hasta medir. La orden manual necesita una forma de pedir el respaldo cualquier día (por ejemplo una opción explícita), porque el día 0 exige generar un respaldo manual en producción (RDA-021, criterio de la épica); el nombre de la opción: `PENDIENTE_DESARROLLADOR`.
5. **Registro de la ejecución:** inicio, resultado de cada paso (hecho, no corresponde hoy, fallido, cuántas filas) y fin, con el tiempo de pared de cada paso y de la visita completa, y la **CPU del proceso más la de los procesos hijos** (el volcado corre en un hijo): el registro actual no la cuenta (ver «Riesgos», R4). **Dónde queda (D4 = A):** `server.log` (`pedidos.mantencion`) para inicio, fin, resultado por paso, tiempo y CPU, más el evento `respaldo_generado` sin usuario para cada respaldo automático; **sin tipos de evento nuevos y sin migración**.
6. **Medir antes de fijar el umbral** (D3 = A): al menos 10 corridas del volcado en la réplica y un dato en producción el día 0 (ver D3); con eso el desarrollador fija el umbral de la primera visita y el tope del volcado.
7. **Retirar la llamada de `estadisticas_bd`** (`views.py:1441`) y poner esa vista bajo la prueba de cero escrituras con GET. **El panel conserva** su llamada, que pasa a ser la de la orquestación (D1).
8. **Sin dependencia de `datetime.now()`** para decidir el día: un solo criterio de «día de Chile» para los tres pasos (`timezone.localdate()`), con la hora congelable en pruebas.
9. **Documentación operativa** en `docs/operacion/`: cómo se dispara, cómo se ejecuta a mano, qué mirar en el registro, qué hacer si un paso falla. **Reemplaza** la «nota de renovación de la tarea programada» que la definición de la épica pedía a esta iteración: ya no hay tarea que renovar (ver «Contradicciones»).

## Fuera de alcance

- Crear, renovar o vigilar tareas de PythonAnywhere (descartadas).
- Hilos, Celery o cualquier proceso en segundo plano: el plan gratuito no los permite [dicho].
- Rotación de volcados por antigüedad, umbral de espacio libre, crecimiento de `media/referencias/` y retención de `HistorialBD`: 06-03. Pantalla de la base: 06-04. Modo estricto: 06-05.
- Aviso por correo si la mantención no corre: Épica 11 (11-01 depende de esta iteración).
- Respaldo fuera del servidor: Épica 14 (destino `PENDIENTE_DESARROLLADOR`).
- Redactar las iteraciones 06-03 a 06-05 y cerrar la Épica 06.
- Editar `AGENTS.md`, `plan-de-trabajo.md` o cualquier documento protegido: solo se proponen los textos en la bitácora de redacción.

## Decisiones (D1 a D6 decididas el 2026-12-03, dichas por el desarrollador en el chat)

Todas las decisiones son la opción **A**. Las opciones descartadas quedan tachadas, con su razón y la fecha. El texto de cada opción es el de la redacción del 2026-12-03. Las razones de descarte son **mías, deducidas de los costos y riesgos ya escritos** [inferido]: el desarrollador dijo la opción elegida, no sus motivos. Lo que la decisión deja abierto va en «Puntos de diseño».

### D1 · Dónde se disparan la purga y el respaldo · **Decidida (2026-12-03, dicho por el desarrollador): A**

- **A · En la misma primera visita del día, junto con las métricas.** Qué pasa: el panel ejecuta los tres pasos en orden y las visitas siguientes no hacen nada. Costo: ninguno nuevo en código ni interfaz; mantiene un solo punto de disparo, como decidió el desarrollador para las métricas. Riesgo: los días 1 y 15, la primera visita espera el volcado (ver D3) y el único worker queda ocupado; y la excepción a la regla 5 crece de «una fila de métricas» a «borrar filas y generar un archivo» (D6, RDA-026).
- ~~**B · Aparte: el panel solo registra las métricas y dispara purga y respaldo con una segunda petición POST, hecha por JavaScript después de cargar el panel.** Qué pasa: la página aparece de inmediato y el respaldo corre en otra petición, con CSRF y sin GET que escriba (esa parte cumpliría la regla 5 sin ampliar la excepción). Costo: una ruta nueva (bajo `api/`, `AGENTS.md`, sección 9), JavaScript en `index.js` y su prueba. Riesgo: si el usuario cierra la pestaña antes, la petición puede cortarse a medias; el único worker igual queda ocupado mientras el volcado corre, y la siguiente petición del usuario espera igual.~~ **Descartada el 2026-12-03.** Razón [inferido]: agrega ruta, JavaScript y pruebas y no libera al único worker, así que el costo no compra una espera menor.
- ~~**C · Solo manual, sin disparo automático.** Qué pasa: el desarrollador corre `mantencion_diaria` cuando quiere. Costo: nada de código nuevo. Riesgo: depende de que alguien se acuerde; es lo que hoy deja la purga sin ejecutar y contradice el objetivo de la épica («que el mantenimiento ocurra solo»).~~ **Descartada el 2026-12-03.** Razón [inferido]: contradice el objetivo de la épica; la orden manual se conserva igual como herramienta (alcance, punto 1).

### D2 · «Ponerse al día»: si nadie abre el panel el 1 o el 15 · **Decidida (2026-12-03, dicho por el desarrollador): A**

- **A · Sí: se respalda en la primera visita posterior al corte pendiente.** Qué pasa: el paso mira cuál fue el último día 1 o 15 ya pasado y, si falta su respaldo automático, lo hace en la primera visita después. Costo: hace falta una marca de «ya se hizo este corte» (el evento `respaldo_generado` sin usuario, o un prefijo propio del archivo), con pruebas de bordes (cambio de mes, días 31, 1 y 15). Riesgo: dos respaldos si la marca falla; un respaldo con fecha tardía respecto del corte; y, junto con el tope de D3, un reintento en cada visita si el volcado siempre se corta (R9).
- ~~**B · No: solo si la visita cae justo el día 1 o el 15.** Qué pasa: un respaldo perdido se pierde hasta el corte siguiente (hasta 14 o 16 días sin respaldo automático). Costo: mínimo, sin estado. Riesgo: ese hueco coincide con el umbral de alerta de 16 días que la 06-04 ya planea mostrar [documento: definición de la épica]: la alerta saltaría por diseño.~~ **Descartada el 2026-12-03.** Razón [inferido]: deja huecos de hasta 14 o 16 días y hace saltar por diseño la alerta de la 06-04.
- ~~**C · Respaldar cuando el último respaldo tenga más de N días, sin mirar el día del mes.** Qué pasa: se elimina el calendario fijo. Costo: lógica de antigüedad parecida a la de la 06-03. Riesgo: **cambia la decisión del desarrollador del 2026-10-27** (días 1 y 15), así que solo cabe si él la modifica.~~ **Descartada el 2026-12-03.** Razón [inferido]: mantiene el calendario de días 1 y 15 decidido el 2026-10-27.

### D3 · Tiempo aceptable de la primera visita con volcado · **Decidida (2026-12-03, dicho por el desarrollador): A**

El volcado corre dentro de la petición y retiene al único worker. Hay referencias, no una medición: restauración de 6,2 s [documento: 04-04] y peticiones de respaldo de 0,861 s y 1,994 s con un volcado 10 % menor [documento: respaldo.md]. **El umbral numérico y el valor del tope siguen `PENDIENTE_DESARROLLADOR` hasta medir** (no se fijan aquí).

- **A · Medir primero (al menos 10 corridas en la réplica y un dato en producción el día 0), fijar un umbral y poner un tope de tiempo al volcado.** Qué pasa: con la medición en la réplica y en producción (ver abajo) el desarrollador fija cuánto está dispuesto a esperar; el volcado se corta si pasa ese tope, se registra y queda para la siguiente visita (se apoya en D2 = A). Costo: un `timeout` en la llamada a `mysqldump`, que comparte `generar_respaldo_mysql()` con el botón web; hay que borrar el `.sql` parcial. Riesgo: un tope muy bajo deja de respaldar sin que nadie lo note, porque D5 = A no avisa; y el tope compartido con el botón web podría cortar también los respaldos manuales (punto de diseño).
- ~~**B · Solo medir y registrar el tiempo, sin tope.** Qué pasa: cada respaldo anota su duración en el registro y se decide con datos reales. Costo: el más bajo. Riesgo: un volcado que algún día tarde mucho deja la web sin respuesta para esa visita, sin límite.~~ **Descartada el 2026-12-03.** Razón [inferido]: sin tope, un volcado lento deja al único worker ocupado sin límite.
- ~~**C · No medir.** Qué pasa: se acepta que son unos pocos segundos por el tamaño actual. Costo: ninguno. Riesgo: el volcado crece con la base; el ruido de red hacia el servidor de MySQL de PythonAnywhere no se conoce.~~ **Descartada el 2026-12-03.** Razón [inferido]: el tiempo del volcado de hoy no está medido y la red hacia la base de PythonAnywhere no se conoce.

**Cómo medirlo en la réplica (plan de medición de D3 = A, con «al menos 10 corridas» decidido el 2026-12-03; el detalle de abajo es propuesta mía; lo ejecuta el desarrollador, no el agente: `mysqldump` está en la lista «requiere consulta previa», `AGENTS.md`, sección 6):**

1. Con la réplica fresca (`manzagrafica_replica`, `docs/operacion/replica-local.md`), invocar `generar_respaldo_mysql(prefijo='medicion')` **al menos 10 veces**, la primera por separado (caché fría) y las demás seguidas.
2. Anotar por corrida el tiempo de pared (`time.perf_counter()`) y el tamaño del archivo; informar mínimo, mediana y máximo. Borrar los archivos de medición y comprobar que la rotación por cantidad no se llevó respaldos reales de la réplica.
3. Anotar que **la réplica corre MySQL en Docker en la misma máquina**, sin la red hacia el servidor de base de datos de PythonAnywhere: el valor de la réplica es un **piso**, no la cifra de producción.
4. En producción, el día 0 de la iteración: ejecutar el respaldo manual con la orden y anotar su tiempo de pared y su CPU (consola, que sí consume los 100 s) como segundo dato.
5. Repetir con los volcados de tamaño distinto que tenga la réplica solo si hace falta ver cómo escala; sin datos de clientes en el informe.

Si la medición va en un script, es parte de la ejecución (`scripts/diagnostico/`, solo réplica, como `consultas_por_pagina.py` [documento: registro]), no de esta redacción.

**Valores fijados y mediciones (2026-12-04, dichos por el desarrollador; fase 2).** Los valores viven en `pedidos/mantencion.py`:

| Constante | Valor | Qué hace |
| :-------- | ----: | :------- |
| `TOPE_VOLCADO_SEGUNDOS` | **15 s** | Se pasa a `generar_respaldo_mysql(tope_segundos=…)`: si `mysqldump` lo supera, se corta, se borra el `.sql` parcial, se registra un `WARNING` y el corte queda pendiente para el día siguiente. Solo la mantención lo usa (el botón web no) |
| `UMBRAL_PRIMERA_VISITA_SEGUNDOS` | **5 s** | Si la mantención de la primera visita del día dura más, deja un `WARNING` en `pedidos.mantencion`. No corta nada. Mide la mantención, no el resto de la página |

| Dato | Valor | Origen |
| :--- | :---- | :----- |
| Réplica local, 15 corridas con `docker exec` (el PC no tiene `mysqldump`) | de 0,281 a 0,371 s; promedio 0,302 s; la primera (caché fría), 0,371 s; volcado de 1.627.123 bytes. **Es un piso** (MySQL en la misma máquina, sin la red hacia PythonAnywhere) | [consola] |
| Producción, una corrida con `v6.1`, `generar_respaldo_mysql()`, 2026-12-04 12:21 (Chile) | 2,359 s | [consola] |
| Referencias de noviembre (camino web, volcado ~10 % menor) | 0,861 s y 1,994 s | [documento: respaldo.md] |

- **Por qué 15 s.** Con un solo dato de producción (2,359 s), el margen es amplio a propósito: unas 6 veces la corrida medida. Corta un volcado trabado, no uno lento. Un tope muy bajo dejaría de respaldar sin que nadie lo note (D5 = A); uno muy alto retiene al único worker. El umbral de 5 s es unas 2 veces la corrida de producción: avisa antes de llegar al tope.
- **Hallazgo:** `scripts/diagnostico/medir_volcado.py` **no sirve en el PC del desarrollador**, porque exige `mysqldump` en el `PATH` y ese equipo no lo tiene ni se instala (`replica-local.md`). La medición se hizo con `docker exec`. El script no se modificó (hay que consultarlo): queda como propuesta en el registro.
- **Riesgo R3 materializado:** la corrida de producción del 2026-12-04 empujó fuera `respaldo_01-12-2026_10-08-08.sql`. Aceptado hasta la 06-03 (la rotación no se toca).
- **Criterio 6 (≥ 10 corridas en la réplica y un dato en producción):** cumplido con las 15 corridas y la corrida de producción de arriba. El dato de producción **del día 0 de esta iteración** (orden con `--forzar-respaldo`, con tiempo de pared y CPU) sigue por registrar en la evidencia.

### D4 · ¿Se suman tipos de evento o solo `server.log`? · **Decidida (2026-12-03, dicho por el desarrollador): A**

- **A · Solo `server.log` (`pedidos.mantencion`) para inicio, fin, resultado por paso, tiempo y CPU; y el evento `respaldo_generado` ya existente, sin usuario, para cada respaldo automático.** Qué pasa: no hay migración. Que un día no se ejecutó se ve porque falta su fila de `HistorialBD`, que es la prueba diaria. Costo: nada que migrar; la 06-04 puede distinguir los respaldos automáticos por el evento sin usuario. Riesgo: `server.log` rota y no se consulta desde la pantalla: la ejecución de la purga no queda en un lugar durable.
- ~~**B · Un tipo nuevo (por ejemplo `mantencion_ejecutada`) con un resumen por visita.** Qué pasa: queda una fila de evento por día de Chile, consultable en la pantalla de registros. Costo: migración de Clase 1 (como la `0009`, `sqlmigrate` debe mostrar `-- (no-op)`) con su `migrate` en producción; actualizar la estimación de crecimiento de RDA-008 (unas 365 filas por año). Riesgo: es una ventana de despliegue más; el inventario es cerrado a propósito.~~ **Descartada el 2026-12-03.** Razón [inferido]: exige una migración y su ventana de despliegue, y el inventario de RDA-008 es cerrado a propósito.
- ~~**C · Un tipo por paso (`mantencion_metricas`, `mantencion_purga`, …).** Qué pasa: detalle por paso en la tabla. Costo: más tipos y más filas por día. Riesgo: sube el crecimiento de la tabla de eventos para poco valor adicional.~~ **Descartada el 2026-12-03.** Razón [inferido]: más migración y más filas por poco valor adicional.

### D5 · Aviso si no se ejecutó varios días (Épica 11) · **Decidida (2026-12-03, dicho por el desarrollador): A**

Con el disparo por visita, «no se ejecutó» significa que nadie abrió el panel, o que un paso falla todos los días y solo queda en el registro.

- **A · Sin aviso en la 06-02: el hueco se ve en la 06-04 y el correo lo trae la Épica 11.** Qué pasa: los días sin fila de `HistorialBD` y la antigüedad del último respaldo se muestran en la pantalla que rediseña la 06-04 (alerta si pasa de 16 días [documento: definición de la épica]). Costo: ninguno ahora. Riesgo: un paso que falla cada día solo se nota si alguien mira `server.log`, hasta que existan la 06-04 y la 11-01.
- ~~**B · Un aviso en el panel (una línea «el último respaldo automático fue hace N días» o «el paso X falló»).** Qué pasa: se ve en cuanto alguien entra. Costo: estado que guardar (requiere D4 = B o leer el último archivo), plantilla y cumplir `DESIGN.md`; es interfaz nueva y se solapa con la 06-04. Riesgo: alcance fuera de la iteración sin una decisión de producto.~~ **Descartada el 2026-12-03.** Razón [inferido]: es interfaz nueva fuera del alcance y se solapa con la 06-04.
- ~~**C · Un correo ahora.** No viable: no hay canal de correo hasta la 11-01 y el acceso saliente está limitado a la lista blanca [documento: registro, 11-01; AGENTS.md, sección 4].~~ **Descartada el 2026-12-03.** Razón: no viable hasta la 11-01 (canal de correo) y por la lista blanca de acceso saliente.

### D6 · ¿RDA-026 para ampliar la excepción de la regla 5? · **Decidida (2026-12-03, dicho por el desarrollador): A**

Hoy la excepción cubre una sola cosa: `registrar_metricas_diarias()` escribe como mucho una fila de `HistorialBD` por día de Chile [documento: `AGENTS.md`, regla 5; RDA-009]. D1 = A suma una **purga que borra filas** y un **respaldo que escribe un archivo y un evento** dentro de un GET, y choca además con la regla 8.10 de `AGENTS.md` («ninguna tarea periódica ni operación lenta corre en el ciclo de una petición»). La RDA-025 era la última escrita; el 2026-12-03 se confirmó que la **RDA-026** estaba libre [documento: decisiones.md] y quedó **redactada** ([decisiones.md](../../00_producto/decisiones.md)).

- **A · Sí: redactar la RDA-026.** Qué pasa: queda decidido con su contexto, alternativas y consecuencias que la excepción cubre los tres pasos, con sus límites (primera visita autenticada del día de Chile, un paso a la vez con su propio error, tope de tiempo del volcado) y que **excepciona también la regla 8.10**. Costo: un texto; la edición de `AGENTS.md` la hace el desarrollador (propuesta en la bitácora). Riesgo: ninguno técnico; sin la RDA la tarea contradice una regla aceptada y `AGENTS.md`, sección 11, manda detenerse.
- ~~**B · No: otra «Actualización» de la RDA-009, como la del 2026-12-03.** Qué pasa: sigue el precedente, sin número nuevo. Costo: un párrafo. Riesgo: una excepción a dos reglas de `AGENTS.md` queda enterrada dentro de la RDA de las métricas y es más difícil de encontrar.~~ **Descartada el 2026-12-03.** Razón [inferido]: una excepción a dos reglas de `AGENTS.md` merece su propia RDA y no quedar dentro de la de las métricas.
- ~~**C · Sin RDA si D1 = B** (el POST diferido cumple la regla 5). Qué pasa: solo queda la excepción de la regla 8.10 por operación lenta, más pequeña. Costo: depende de D1. Riesgo: sigue siendo una excepción a una regla aceptada, que conviene escribir igual.~~ **Descartada el 2026-12-03.** Razón: depende de D1 = B, que se descartó.

### Puntos de diseño que dejan abiertas las decisiones

**Resueltos el 2026-12-03 (dicho por el desarrollador, antes de la fase 1) y registrados el 2026-12-04:**

| # | Punto | Decisión | Cómo quedó en el código [código] |
| :- | :---- | :------- | :------------------------------- |
| 1 | Cuántos intentos de respaldo por día de Chile (R10) | **Uno.** Si el volcado se corta, el corte queda pendiente para el día siguiente | El respaldo corre solo en la primera visita del día (la que no encuentra fila de `HistorialBD`); no hay reintento en visitas posteriores del mismo día. Residual: si el paso de métricas falla y no deja fila, el chequeo sigue abierto ese día (ver bitácora, riesgos) |
| 2 | Marca de «este corte ya se respaldó» (R9) | **El corte cuenta como respaldado si hay en `backups/` un respaldo, manual o automático, con fecha en el nombre igual o posterior al día del corte.** No depende de `registrar_evento` | `hay_respaldo_desde(corte)` lee los nombres `respaldo_dd-mm-aaaa_HH-MM-SS.sql`; no cuentan `emergencia_` ni `medicion_`, ni nombres que no calzan. `limpiar_backups_antiguos` conserva los 5 más recientes por fecha de modificación, así que el más reciente (el que marca el corte) nunca se borra (probado) |
| 3 | Si el tope vale también para el botón web (R11) | **Solo para la mantención** | `generar_respaldo_mysql(prefijo, tope_segundos=None)`; `generar_respaldo_bd` no pasa tope. Al pasarlo: `subprocess.run(timeout=…)`, se borra el `.sql` parcial y se lanza `RespaldoExcedioTope` |
| 4 | Nombre de la opción para forzar el respaldo | **`--forzar-respaldo`** | Respalda cualquier día; las métricas y la purga siguen sus reglas |
| 5 | Qué pasa con `purgar_registros.py` | **No se toca** | La mantención llama a `purgar_eventos` directamente |
| 6 | Rotación por cantidad (5) y R3 | **No se toca;** se documenta el riesgo R3 | Cada respaldo automático empuja fuera uno de los 5, incluido uno manual reciente, hasta la 06-03 (`docs/operacion/mantencion-diaria.md`, sección 1) |

**Siguen abiertos (`PENDIENTE_DESARROLLADOR`):** el valor del tope del volcado (`TOPE_VOLCADO_SEGUNDOS`) y el umbral numérico de la primera visita (`UMBRAL_PRIMERA_VISITA_SEGUNDOS`), tras medir (D3). Valen `None`: no cortan ni avisan.

~~Cómo se cierra AUD-01-007~~ **Resuelto el 2026-12-03:** aceptada con excepción (RDA-009 y RDA-026); la escritura de `estadisticas_bd` se retiró en la fase 1.

## Pruebas esperadas (regla 15: se escriben antes y fallan con el código actual)

Ninguna ejecuta `mysqldump`: se reemplaza `generar_respaldo_mysql`, como hace R6c [documento: pruebas.md]. La hora se congela con `ayudas.congelar_hora`.

1. **Pasos independientes:** si el paso de purga lanza una excepción, las métricas y el respaldo igual se ejecutan; y si falla el respaldo, las métricas y la purga ya quedaron hechas. El panel responde 200 en todos los casos y cada fallo deja un `logger.exception` (`assertLogs('pedidos.mantencion')`), sin texto técnico en la respuesta.
2. **Día de respaldo en hora de Chile:** a las 22:00 de Chile del día 1 (01:00 UTC del día 2) **sí** respalda; a las 21:30 del día 31 (ya es día 1 en UTC) **no** respalda; el 15 sí, el 14 y el 16 no, y los días 28 a 31 no. Con `localdate()` y no con el día de UTC. **(Ajuste de la fase 1, 2026-12-04, por D2 = A y la marca del corte):** cada caso deja en `backups/` el respaldo del corte anterior, de modo que «no respalda» significa «el corte vigente ya está cubierto»; sin esa marca, el corte pendiente se respalda en cualquier día (prueba 4, fase 2).
3. **Una vez por día:** la primera visita del día ejecuta los tres pasos y la segunda no ejecuta ninguno (no hay `INSERT`, `DELETE` ni llamada a `generar_respaldo_mysql`); la primera visita del día siguiente de Chile sí.
4. **Ponerse al día (D2 = A):** sin respaldo del corte del día 1, una visita el día 3 respalda; una segunda visita el mismo día no repite. Sin respaldo del corte, pero con la marca puesta, no repite. Cambio de mes: el corte pendiente del día 15 de un mes se respalda el día 2 del siguiente sin confundirlo con el del día 1. **(Escrita en la fase 2: `PonerseAlDiaTests`, 8 pruebas.)**
4 bis. **Tope del volcado (D3 = A):** con `generar_respaldo_mysql` reemplazado por una función que excede el tope, el paso termina sin romper el panel, no deja un `.sql` parcial, registra el corte como pendiente y no vuelve a intentar más veces de las que fije el punto de diseño (R10). **(Escrita en la fase 2: `TopeDelVolcadoTests`, 9 pruebas; el punto de diseño fijó un intento por día.)** Más `UmbralDeLaPrimeraVisitaTests` (4 pruebas): una visita que pasa el umbral deja un `WARNING`.
5. **Purga:** con eventos de 366 y de 364 días, elimina solo los primeros y registra cuántos; el borrado va en `transaction.atomic()` y, si falla, no deja nada a medias (regla 3).
6. **Registro:** inicio, un resultado por paso (con tiempo de pared) y fin en `pedidos.mantencion`; ningún `print` (regla 8.8).
7. **Cero escrituras con GET:** `estadisticas_bd` pasa a la prueba de cero escrituras de la 06-01, que hoy la excluye a propósito. `dashboard` conserva su prueba propia.
8. **Orden manual:** `call_command('mantencion_diaria')` imprime el resumen por paso y deja las mismas filas y eventos que la visita; con la opción de forzar, respalda cualquier día.
9. **Eventos (D4 = A):** un respaldo automático deja `respaldo_generado` con `usuario` nulo y sin datos de negocio; no hay tipo nuevo ni migración (`makemigrations --check --dry-run` sin cambios). ~~Con D4 = B se suma la prueba del tipo y de su `sqlmigrate`.~~ Si el evento no se pudo escribir (se simula el fallo de `registrar_evento`), la marca no existe y la prueba fija qué pasa con el corte (R9).
10. **Consultas del panel (regla 12):** número de consultas de la **segunda** visita (sin pasos) y de la primera; antes y después en la bitácora.
11. Línea base: **592 pruebas, `OK`, sin fallos esperados** (06-01) [consola]; se registra el número antes y después.

## Pasos

1. **Medir el volcado** en la réplica según D3 (al menos 10 corridas; el desarrollador) y anotar tiempo mínimo, mediana y máximo, sin datos de clientes. Con eso el desarrollador fija el umbral y el tope (`PENDIENTE_DESARROLLADOR` hasta entonces); sin esos valores no se escribe el paso del respaldo.
2. Escribir las pruebas (fallan).
3. Escribir la orquestación y moverla al panel; retirar la llamada de `estadisticas_bd`; extender la orden manual (alcance, puntos 1 a 8).
4. Verificación local: `test`, `check`, `makemigrations --check --dry-run` (sin cambios: D4 = A no migra; si apareciera una migración, se detiene y se consulta), revisión de pantallas del panel y de «Estadísticas» de la base a 360 y 1280 px, claro y oscuro, si Playwright está disponible. **No abrir el panel en el servidor de pruebas** sin reemplazar el volcado: con «ponerse al día» (D2 = A) corre `mysqldump` contra la base inventada **cualquier día** en que `backups/` no tenga un respaldo posterior al último corte, no solo el 1 o el 15 [inferido; ajuste del 2026-12-04]. En la fase 1 no se abrió el panel con Playwright.
5. **Ensayo en la réplica** (desarrollador): respaldo de la réplica; `mantencion_diaria` y su opción de forzar el respaldo; verificar el archivo con `scripts/verificar_respaldo.py`.
6. Documentación operativa, evidencia con los comandos exactos, bitácora y registro.

## Despliegue y día 0 (RDA-021; lo hace el desarrollador)

| Paso | Quién | Qué |
| :--- | :---- | :-- |
| 1 | Desarrollador | Respaldo de producción descargado y verificado (`docs/operacion/respaldo.md`, secciones 2 y 3) |
| 2 | Desarrollador | Etiqueta anotada (propuesta `v6.2-mantencion-diaria`) y despliegue (`despliegue.md`, sección 3); `migrate --plan` sin operaciones (D4 = A) |
| 3 | Desarrollador | En la consola de PythonAnywhere: `mantencion_diaria` a mano y anotar la salida, el tiempo de pared y la CPU (incluidos los hijos); **el tiempo del volcado en producción es el dato de D3** |
| 4 | Desarrollador | **Respaldo manual** con la orden (opción de forzar): descargar y verificar con `scripts/verificar_respaldo.py` (criterio de la épica, RDA-021) |
| 5 | Desarrollador | Día 0: abrir el panel dos veces (la primera ejecuta; la segunda no); abrir «Estadísticas» de la base: sin escritura; contar `HistorialBD` antes y después (como mucho una fila más) y el registro de errores **después** del uso |
| 6 | Desarrollador | El **primer respaldo automático de un día 1 o 15** (el siguiente es el 2026-12-15 [inferido por calendario]) queda como evento por registrar, **sin plazo y sin bloquear el cierre** (criterio de la épica, RDA-021) |
| — | Agente | Prepara los comandos exactos en la evidencia; **no ejecuta nada en producción** (`AGENTS.md`, sección 6) |

## Plan de retroceso

- **Falla el código** (5xx en el panel o en «Estadísticas», cifras incoherentes, el panel tarda de más): caso 1 de `docs/operacion/retroceso.md` (volver a `v6.1-fechas-locales`). No hay migración (D4 = A).
- **Una purga borró de más:** caso 3, restaurar el respaldo del paso 1. Hoy se esperan 0 filas purgables ([inferido], punto 3 de «Qué pasa hoy»); el ensayo de la orden las cuenta antes.
- **Un respaldo automático dejó el disco corto o empujó fuera uno manual:** se descarga y verifica el que quede y se decide a mano (riesgo R3); el borrado de la rotación no se revierte.
- Regla de retroceso: cualquier 5xx en las pantallas tocadas, o un conteo de `HistorialBD` mayor que una fila por día.

## Criterios de término

1. Las pruebas de «Pruebas esperadas» en verde; todas fallaron antes de la corrección (regla 15).
2. Cada paso aislado: un fallo de purga o de respaldo no rompe el panel ni impide los otros (probado).
3. Ninguna vista de lectura escribe en la base salvo el panel; `estadisticas_bd` incluida en la prueba de cero escrituras.
4. El respaldo de los días 1 y 15 usa el día de Chile (probado con hora fijada).
5. Despliegue con día 0 registrado en la evidencia: orden manual, respaldo manual verificado con `scripts/verificar_respaldo.py`, primera y segunda visita del panel (RDA-021). **Cumplido (2026-12-04 y 2026-12-05):** orden manual con `--forzar-respaldo` y respaldo verificado (`VÁLIDO` 20 de 20, código 0) el día 0; primera visita automática real el 2026-12-05 con **146 filas** de `HistorialBD` (la fila se creó a las 13:17:24 de Chile) y la segunda visita sin crear otra ([evidencia-06-02](evidencia-06-mantencion-respaldos/evidencia-06-02.md), secciones 4 y 5). **Salvedad:** ningún log de PythonAnywhere muestra la mantención de esa visita; la prueba es la fila de la base.
6. Al menos 10 corridas del volcado en la réplica y un dato en producción anotados; CPU (con hijos) y tiempo de pared de la orden medidos en producción; **el umbral de la primera visita y el tope del volcado fijados por el desarrollador con esas cifras** y el tope probado. **(2026-12-04, fase 2)** Cumplido en local: 15 corridas en la réplica (0,281 a 0,371 s), una corrida en producción (2,359 s), tope de 15 s y umbral de 5 s fijados, y el tope y el umbral probados (4 bis y `UmbralDeLaPrimeraVisitaTests`). ~~Hoy `PENDIENTE_DESARROLLADOR`.~~ ~~**Falta, el día 0:** la orden manual en producción con tiempo de pared y CPU (con hijos), en la evidencia.~~ **(2026-12-04, día 0)** Hecho: la orden manual en producción midió 2,49 s el paso del respaldo, 2,86 s en total y 0,07 s de CPU. **(2026-12-05) Salvedad, criterio no cumplido en su parte web:** el tiempo y la CPU de la **primera visita web** no constan; ninguna línea de `mantencion_diaria` apareció en los logs de PythonAnywhere (server, error y access), que se mostraron poco fiables como prueba (un control con el respaldo del botón del 2026-12-04 lo confirma). La única medición del tiempo de la mantención es la de la orden manual.
7. ~~La decisión sobre la RDA-026 (D6) tomada y, si procede, escrita.~~ ~~La RDA-026 está redactada y aceptada; queda que el desarrollador edite `AGENTS.md` (reglas 5 y 8.10, líneas 50 y 199)…~~ **Cumplido (2026-12-04):** la RDA-026 está aceptada y `AGENTS.md` y el plan de trabajo ya la reflejan (commit `d22ae8c`); la fase 1 empezó sin contradicción abierta.
8. **No bloquea el cierre:** el primer respaldo automático de un día 1 o 15 como evento por registrar (RDA-021).

## Riesgos

| # | Riesgo | Mitigación propuesta |
| :- | :----- | :------------------- |
| R1 | La primera visita de un día 1 o 15 espera el volcado, sumado al arranque en frío del worker | D3 = A: medir, fijar umbral y poner un tope de tiempo |
| R2 | Un volcado cortado a mitad deja un `.sql` parcial que la rotación cuenta entre los 5 | La limpieza de `_borrar_si_existe` ya borra el archivo ante un fallo [código]; el tope de D3 debe hacer lo mismo |
| R3 | La rotación por cantidad (5) borra un respaldo manual reciente con cada respaldo automático hasta que la 06-03 la rediseñe | **Materializado el 2026-12-04 y aceptado:** la corrida de medición en producción (12:21) empujó fuera `respaldo_01-12-2026_10-08-08.sql` [dicho; consola]. **Aceptado y documentado (2026-12-04, punto de diseño 6):** la rotación no se toca; cada respaldo manual ya se descarga y verifica en local (protocolo 00-02). Documentado en `docs/operacion/mantencion-diaria.md`, sección 1 |
| R4 | `mantencion_diaria` mide la CPU con `time.process_time()`, que **no incluye a los procesos hijos** [inferido de la documentación de Python]: la CPU de `mysqldump` quedaría fuera de la cifra | Sumar la CPU de los hijos (ver «Qué se aprende»); la prueba lo cubre |
| R5 | Una consola y una visita al panel corren a la vez y duplican el respaldo | Baja probabilidad con un solo worker; la marca de «ya se hizo» (D2/D4) lo reduce |
| R6 | La purga no se puede probar con datos reales hasta ~2027-10-25 | Prueba con eventos de fechas viejas fabricados |
| R7 | Un día sin visitas no deja fila ni respaldo | D2 = A pone el respaldo al día; D5 = A: sin aviso, se ve en la 06-04 y el correo lo trae la Épica 11 |
| R8 | ~~Excepción a las reglas 5 y 8.10 sin RDA~~ ~~Con la RDA-026 aceptada, `AGENTS.md` (reglas 5 y 8.10, líneas 50 y 199) sigue sin reflejarla hasta que el desarrollador lo edite: contradicción vigente~~ **Resuelto (2026-12-04):** el desarrollador alineó `AGENTS.md` (reglas 5 y 8.10, hosting y sección 11) y el plan de trabajo con la RDA-026 (commit `d22ae8c`) | — |
| R9 | ~~La marca de D2/D4 es el evento `respaldo_generado`, y `registrar_evento` absorbe sus errores: si el evento no se escribe, el corte queda sin marca~~ **Resuelto (2026-12-04, punto de diseño 2):** la marca es el archivo en `backups/`, no el evento; un evento perdido no repite el respaldo | Probado: `EventosDelRespaldoTests.test_si_el_evento_no_se_escribe_el_corte_igual_queda_marcado` |
| R10 | ~~Reintento del volcado en cada visita~~ **Resuelto (2026-12-04, punto de diseño 1):** un solo intento por día de Chile. Residual: si el paso de métricas falla y no deja fila de `HistorialBD`, el chequeo de «primera visita» sigue abierto y la purga y el respaldo se reintentan en cada visita de ese día | Aceptado el residual: una falla persistente de las métricas es una falla de la base y rompe el panel igual; se ve en `server.log`. Fase 2: probado que un volcado cortado por el tope no se reintenta el mismo día (`TopeDelVolcadoTests.test_no_se_reintenta_el_mismo_dia`) y sí al siguiente |
| R11 | ~~El tope compartido con el botón web podría cortar respaldos manuales~~ **Resuelto (2026-12-04, punto de diseño 3):** el tope es un parámetro opcional que solo pasa la mantención | Probado: `TopeComoParametroTests` y `TopeDelVolcadoTests.test_la_mantencion_le_pasa_el_tope_al_volcado` (fase 2: la mantención pasa 15 s; el botón no pasa nada) |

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
2. ~~**`plan-de-trabajo.md`** (D3, D8, 6.2 y el criterio de salida de la Fase 6) sigue hablando de tarea programada y de «vistas que ya no realizan escrituras»: solo se **propone** el texto en la bitácora.~~ **Resuelta (2026-12-04):** el desarrollador alineó el plan con la RDA-026 (commit `d22ae8c`).
3. ~~**`AGENTS.md`** (línea 50: la tarea diaria como característica del hosting; línea 199: «CPU de la tarea programada»; regla 5 y regla 8.10): solo se **proponen** los textos.~~ **Resuelta (2026-12-04):** el desarrollador editó `AGENTS.md` (commit `d22ae8c`).
4. **«Épica 15 → AWS» [dicho]** frente a RDA-022 (AWS salió del plan) y a la ausencia de una Épica 15 en `_planificacion/`: **intención del desarrollador, no decisión ni plan documentado** (2026-12-03); no se cita como hecho. Si algún día se convierte en épica, necesitaría una RDA que reemplace en parte a la RDA-022.
5. ~~**AUD-01-007** pide retirar la escritura de mantenimiento de las vistas de lectura; la decisión del 2026-12-03 conserva la del panel (D6).~~ **Aceptada con excepción el 2026-12-03** (RDA-009 y RDA-026): el panel conserva la escritura; `estadisticas_bd` la pierde en esta iteración.6. **Criterio de CPU** (plan 6.2, «sí aplica a las tareas programadas»): con el disparo por visita los 100 s no cuentan para la web app [dicho]; el criterio vigente es el tiempo de la primera visita (D3).
7. **Nota de renovación de la tarea programada** que la definición asignaba a esta iteración (decisión del desarrollador del 2026-12-03): superada el mismo día por el descarte de las Tasks.
8. **Registro de pendientes:** las filas «Hora de la tarea programada (en UTC)» y «¿La orden de mantención avisa si no se ejecutó…?» se actualizaron (la primera, tachada; la segunda, D5).

**Nuevas desde las decisiones del 2026-12-03** (se reportan, no se resuelven):

9. ~~**`AGENTS.md` frente a la RDA-026.** La RDA-026 queda aceptada, pero las reglas 5 y 8.10 de `AGENTS.md` (protegido) y sus líneas 50 y 199 siguen con su texto anterior hasta que el desarrollador las edite. Mientras tanto, la iteración contradice el documento.~~ **Resuelta (2026-12-04):** `AGENTS.md` ya refleja la RDA-026.
10. **RDA-009 frente a D4 = A.** El texto base de la RDA-009 dice que la orden «registra su propia ejecución en la tabla de eventos»; D4 = A la registra en `server.log` y solo usa el evento `respaldo_generado` para los respaldos. La RDA-026 lo declara y la RDA-009 recibe una línea que remite a ella (`_planificacion/README.md`, 5.2).
11. **D2 = A con D3 = A** pueden reintentar un volcado cortado en cada visita (R10).
12. **Plan 6.2** dice que la orden registra su ejecución «en la tabla de eventos», lo que D4 = A contradice; el texto propuesto para el plan se ajustó en la bitácora de redacción.
13. **Criterio de la Épica 06** («segunda visita no ejecuta») y D2 = A («visita siguiente respalda un corte pendiente») no se contradicen, pero la prueba debe distinguir «ya ejecutó hoy» de «hay un corte pendiente».
