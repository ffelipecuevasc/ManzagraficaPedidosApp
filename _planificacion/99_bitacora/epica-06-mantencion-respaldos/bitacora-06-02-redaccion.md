# Bitácora · 06-02 Redacción (2026-12-03)

- **Fecha:** 2026-12-03 (hora de Chile)
- **Alcance:** solo documentos. Sin código, pruebas, migraciones, comandos de base de datos, commit ni etiqueta. Nada en producción. No se decidió ninguna de las decisiones D1 a D6. **(2026-12-03: las decidió el desarrollador, todas A; ver [bitacora-06-02-decisiones](bitacora-06-02-decisiones.md).)**
- **Precondición:** la 06-01 está `Terminada` y publicada (`a71e646`, sin `amend`); las correcciones de la parte 1 de esta entrega van en un commit aparte.
- **Origen de los datos:** [código], [documento], [consola], [dicho] e [inferido], como en la [iteración](../../10_epicas/epica-06-mantencion-respaldos/iteracion-06-02-orden-de-mantencion-diaria.md).

## Qué se hizo

| Archivo | Cambio |
| :------ | :----- |
| `10_epicas/epica-06-mantencion-respaldos/iteracion-06-02-orden-de-mantencion-diaria.md` | Nuevo: iteración redactada, `Pendiente`, con D1 a D6 abiertas |
| `10_epicas/epica-06-mantencion-respaldos/definicion-epica-06.md` | Reescritos los textos que decían tarea programada (ver abajo) |
| `00_producto/registro-pendientes.md` | Fila 06-02 («Pendiente (redactada 2026-12-03; D1 a D6 abiertas)»), historial, y las filas de la sección 3 sobre la hora de la tarea y el aviso |
| `99_bitacora/epica-06-mantencion-respaldos/bitacora-06-02-redaccion.md` | Nueva (esta) |

**No se tocaron** `plan-de-trabajo.md` ni `AGENTS.md` (documento protegido): sus textos se **proponen** abajo. Tampoco la 06-03, la 06-04, la 06-05 ni el cierre de la Épica 06.

## Qué se reescribió en `definicion-epica-06.md`

| Dónde | Decía | Ahora |
| :---- | :---- | :---- |
| Nombre de la 06-02 en el alcance y en la tabla de iteraciones | «Orden de mantención diaria y tarea programada» | «Orden de mantención diaria» |
| Alcance 2 (Tasks, hora en UTC, renovación cada cuatro semanas, nota de renovación) | Se creaba y renovaba la tarea en la pestaña Tasks | Tachado, con el disparo por la primera visita del día de Chile (RDA-009, 2026-12-03) |
| Alcance 4 (06-04) | «indica cuáles generó la tarea programada» | «indica cuáles generó la mantención automática» |
| Objetivo | «ocurra solo, una vez al día y fuera del ciclo de las peticiones» | «ocurra solo, una vez al día de Chile, con la primera visita al panel» |
| Decisiones de la épica | «Hora de la tarea en UTC…» y la parte de «la orden corre todos los días» | Tachadas, con la razón |
| Criterio de término (dos primeros puntos) | «ejecución programada de la tarea diaria» | La primera visita de un día 1 o 15 como evento por registrar, sin plazo |

## Qué se verificó (lectura del 2026-12-03)

- `dashboard` llama a `registrar_metricas_diarias()` en `pedidos/views.py:85` y `estadisticas_bd` en `:1441`; el respaldo web (`generar_respaldo_bd`) está en `:1300-1307` y deja `respaldo_generado` con el usuario [código].
- `mantencion_diaria.py` tiene un solo paso, escribe en el registrador `pedidos.mantencion` y mide la CPU con `time.process_time()` [código].
- `purgar_registros.py` usa `purgar_eventos` con `RETENCION_EVENTOS_DIAS = 365` [código].
- `generar_respaldo_mysql()` lanza `mysqldump` con `subprocess.run`, rota a 5 y usa `datetime.now()` para el nombre [código].
- `RegistroEvento.TIPO_CHOICES` incluye `respaldo_generado` y `usuario` admite nulo [código].
- Duraciones de petición de respaldo (0,861 s y 1,994 s) en `respaldo.md`, sección 6; restauración de 6,2 s en la bitácora de la 04-04 [documento].

## Qué no se pudo verificar

- **El tiempo del volcado de hoy** (no está medido [dicho]); D3 propone cómo medirlo.
- **Que `time.process_time()` excluya la CPU de los hijos**: es lo que documenta Python [inferido], no lo medí.
- **Que no haya ninguna fila purgable hoy** (hacia 2027-10-25 por la retención de 365 días): [inferido] del inicio de los eventos el 2026-10-25; no se contó en la base.
- **Que el worker gratuito no admita hilos**: [dicho].

## Contradicciones detectadas

1. **`definicion-epica-06.md`** (Tasks, UTC, renovación, «tarea programada», criterio de término) frente a la actualización de RDA-009 del 2026-12-03: **reescrita**.
2. **`plan-de-trabajo.md`** (D3, D8, 6.2 y criterio de salida de la Fase 6) sigue con la tarea programada: **propuesta abajo**.
3. **`AGENTS.md`**: línea 50 y línea 199 hablan de la tarea programada; y la **regla 5** (excepción solo para las métricas) y la **regla 8.10** («ninguna tarea periódica ni operación lenta corre en el ciclo de una petición») chocan con D1 = A: **propuesta abajo**, pendiente de D6.
4. **(Precisado el 2026-12-03: es una intención del desarrollador, no una decisión ni un plan documentado; se anota como idea no documentada en el registro.) «Épica 15 migrará todo a AWS» [dicho]** frente a **RDA-022** (AWS sale del plan; Épica 14 sin AWS) y a que no existe una Épica 15 en `_planificacion/` [documento]. No se cita como hecho; si el desarrollador la quiere nombrar, hace falta su definición.
5. **«El volcado no está medido» [dicho]** frente a las dos duraciones de petición de respaldo de `respaldo.md` (0,861 s y 1,994 s a 1,48 MB). No se contradicen del todo: son del camino web y de noviembre; se citan como referencia y no como medición (la iteración lo explica).
6. **AUD-01-007** (Alta) pide sacar la escritura de mantenimiento de las vistas de lectura; la decisión conserva la del panel. Cómo se cierra: `PENDIENTE_DESARROLLADOR` (D6).
7. **Criterio de CPU** del plan 6.2 («sí aplica a las tareas programadas») frente a «los 100 s no cuentan para la web app» [dicho]: el criterio pasa a ser el tiempo de la primera visita; el umbral numérico es `PENDIENTE_DESARROLLADOR` (D3).
8. **Nota de renovación de la tarea programada** que la definición de la épica asignaba a la 06-02 (decisión del 2026-12-03): superada el mismo día por el descarte de las Tasks.
9. **RDA-004** («tarea diaria heredada») y **RDA-009** (texto base: «registra su propia ejecución en la tabla de eventos») conservan textos anteriores. La actualización del 2026-12-03 de RDA-009 cubre el disparo; lo que no cubre es D4 (eventos). Se propone una nota en la RDA-004 (no se editó `decisiones.md`: no hay una decisión nueva que registrar hasta D6).

## Propuestas de texto (los documentos no se editaron; los edita el desarrollador)

### `plan-de-trabajo.md`

**1. Sección 1.2, fila D3.**

- Texto actual: `| D3 | Plan de hosting | Gratuito, con tarea diaria heredada | Define las restricciones de la tabla anterior |`
- Texto propuesto: `| D3 | Plan de hosting | Gratuito; la tarea diaria heredada no se usa (se detiene si no se renueva) | Define las restricciones de la tabla anterior; la mantención corre con la primera visita del día al panel (RDA-009) |`
- Por qué: la tarea gratuita se detiene cada cuatro semanas si no se renueva y se descartó el 2026-12-03. Si no se cambia: el plan promete una ranura que no se usa.

**2. Sección 1.2, fila D8.**

- Texto actual: `| D8 | Uso de la tarea programada | Script único de mantención diaria orquestando tres responsabilidades | La plataforma solo concede una ranura |`
- Texto propuesto: `| D8 | Disparo de la mantención diaria | Una sola orden de gestión de mantención, disparada por la primera visita del día de Chile al panel y ejecutable a mano; tres pasos independientes | Un solo punto de disparo es más fácil de reemplazar al migrar de plataforma y no depende de un servicio que se detiene si no se renueva |`
- Por qué: refleja RDA-009 (actualización del 2026-12-03). Si no se cambia: D8 contradice a RDA-009.

**3. Sección 6.2** (título y viñetas).

- Título actual: `### 6.2. Externalización a tarea programada`. Propuesto: `### 6.2. Orden de mantención diaria`.
- Viñeta «Diseñar un único guion de mantención diaria…» → `**Diseñar una única orden de mantención diaria**, conforme a la decisión D8, que orqueste tres responsabilidades (métricas, purga y respaldo de los días 1 y 15) y se dispare con la primera visita del día de Chile al panel; la misma orden se puede ejecutar a mano.`
- Viñeta «El guion debe registrar su propia ejecución en la tabla de eventos…» → `**La orden registra su propia ejecución** (inicio, resultado de cada paso y fin) ~~en el registro del servidor y, si se decide, en la tabla de eventos (D4 de la 06-02)~~ **(ajustado el 2026-12-03, D4 = A)** en el registro del servidor (`server.log`), y deja el evento `respaldo_generado`, sin usuario, para cada respaldo automático; sin tipos de evento nuevos.`
- Viñeta «Vigilar el consumo de tiempo de procesador…» → `**Vigilar el tiempo de la primera visita del día**, porque con un solo worker el volcado retiene la web, y la CPU de las ejecuciones manuales en consola (incluidos los procesos hijos). Los 100 segundos de CPU no cuentan para la web app.`
- Viñeta «Retirar la invocación desde las vistas…» → `**Retirar la invocación desde estadisticas_bd.** El panel la conserva como única excepción a la regla 5 (RDA-009, 2026-12-03).`
- Viñeta «Considerar el escenario de tarea no ejecutada» → `**Considerar el escenario de días sin visita.** Si nadie abre el panel, ese día no hay fila de métricas ni respaldo; el respaldo se pone al día en la visita siguiente (D2 = A, 2026-12-03) y el hueco se ve en la pantalla de la 06-04, sin aviso propio (D5 = A).`
- Por qué: el texto actual describe una tarea que no existirá. Si no se cambia: quien lea el plan implementa la tarea descartada.

**4. Criterio de salida de la Fase 6.**

- Texto actual: `**Criterio de salida de la Fase 6:** la tarea diaria se ejecuta de forma autónoma y verificable, las vistas ya no realizan escrituras de mantenimiento, y el consumo de disco está bajo vigilancia.`
- Texto propuesto: `**Criterio de salida de la Fase 6:** la mantención diaria se ejecuta sola con la primera visita del día de Chile y es verificable en el registro, ninguna vista de lectura escribe salvo el panel (una fila de métricas por día de Chile y los pasos de mantención, RDA-009 y, si se acepta, RDA-026), y el consumo de disco está bajo vigilancia.`
- Por qué: es el criterio contra el que se cierra la fase. Si no se cambia: no se puede cumplir como está escrito («las vistas ya no realizan escrituras»).

### `AGENTS.md` (documento protegido: propuesta según la sección 2)

**1. Línea 50 (sección 4, «Hosting»).**

- Texto actual: `… un solo worker uWSGI de un núcleo, una tarea programada diaria, 100 segundos de CPU diarios para consolas y tareas, …`
- Texto propuesto: `… un solo worker uWSGI de un núcleo (sin hilos ni Celery), una tarea programada diaria que no se usa porque se detiene si no se renueva, 100 segundos de CPU diarios para consolas y tareas (no cuentan para la web app), …`
- Por qué: es una restricción de diseño que ya no se aplica así. Si no se cambia: un agente podría proponer una tarea programada.

**2. Línea 199 (sección 11, última viñeta).**

- Texto actual: `- Un cambio aumentaría el tiempo de arranque en frío, el consumo de disco, el número de consultas por página o el consumo de CPU de la tarea programada.`
- Texto propuesto: `- Un cambio aumentaría el tiempo de arranque en frío, el consumo de disco, el número de consultas por página, el tiempo de la primera visita del día al panel (donde corre la mantención diaria) o el consumo de CPU de las consolas.`
- Por qué: la tarea programada ya no existe; el recurso que se cuida ahora es el único worker. Si no se cambia: el punto de detención apunta a algo que no hay.

**3. Regla 5 y regla 8.10 (sección 8; ~~«regla 10»~~ corregido el 2026-12-03; antes condicionadas a D6, que se decidió A: ver [bitacora-06-02-decisiones](bitacora-06-02-decisiones.md)).**

- Regla 5, texto actual (final): `**Única excepción:** el panel (dashboard) llama a registrar_metricas_diarias(), que escribe como mucho una fila de HistorialBD por día de Chile (RDA-009, actualización del 2026-12-03). No se agregan otras excepciones sin una decisión del desarrollador.`
- Propuesto (solo si D6 = A y D1 = A; **ambas se cumplieron el 2026-12-03**, el texto final con los límites de la RDA-026 está en la bitácora de decisiones): `**Única excepción:** el panel (dashboard) llama a la mantención diaria, que en la primera visita autenticada del día de Chile escribe como mucho una fila de HistorialBD y ejecuta la purga de eventos y, los días 1 y 15, el respaldo (RDA-009 y RDA-026). No se agregan otras excepciones sin una decisión del desarrollador.`
- Regla 8.10, texto actual (inicio): `Ninguna tarea periódica ni operación lenta corre en el ciclo de una petición: van a la orden de gestión de mantención diaria.`
- Propuesto: `Ninguna tarea periódica ni operación lenta corre en el ciclo de una petición, salvo la orden de gestión de mantención diaria, que se dispara con la primera visita del día de Chile al panel (RDA-026) y tiene su propio tope de tiempo.`
- Por qué: D1 = A pone un volcado dentro de una petición, que la regla 8.10 prohíbe. Si no se cambia: la 06-02 contradice una regla aceptada y la sección 11 manda detenerse.

### `decisiones.md` (solo si el desarrollador lo decide)

- **RDA-004**, nota: «La tarea programada diaria heredada no se usa desde el 2026-12-03 (RDA-009, actualización): se detiene si no se renueva».
- **RDA-026** (D6): contexto, decisión, alternativas y consecuencias de ampliar la excepción de la regla 5 y de la regla 8.10 a la mantención diaria. **No la redacté:** la decisión es de él.

## Pendiente

- `PENDIENTE_DESARROLLADOR`: D1 a D6 de la [06-02](../../10_epicas/epica-06-mantencion-respaldos/iteracion-06-02-orden-de-mantencion-diaria.md), el umbral numérico de la primera visita (D3) y los puntos de diseño que dependen de ellas.
- `PENDIENTE_DESARROLLADOR`: dónde queda la 06-05 frente a la 06-02 (la definición de la épica lo deja abierto).
- `PENDIENTE_DESARROLLADOR`: cómo se cierra AUD-01-007.
- La 06-03 y la 06-04 dependen de esta iteración y **no** se redactaron.
