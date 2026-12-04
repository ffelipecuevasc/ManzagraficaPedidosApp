# Bitácora · 06-02 Decisiones D1 a D6 (2026-12-03)

- **Fecha:** 2026-12-03 (hora de Chile)
- **Alcance:** solo documentos. Sin código, pruebas, migraciones, comandos de base de datos, commit ni etiqueta. Nada en producción. La iteración 06-02 **sigue `Pendiente`**.
- **Precondición:** `git log` muestra `f11eeca` («Épica 6 - Iteración 06-02: redacta la orden de mantención diaria…»), con la iteración en `Pendiente` y D1 a D6 abiertas; árbol limpio al empezar [código: git].
- **Origen de los datos:** [código], [documento], [consola], [dicho] e [inferido]. Todo lo decidido es **[dicho]** por el desarrollador en el chat el 2026-12-03; no hay otro registro de esa conversación.

## Lo decidido (todas las opciones A)

| # | Decisión | Qué queda abierto |
| :- | :------- | :---------------- |
| D1 | La mantención corre en la primera visita del día de Chile al panel (purga y respaldo en la misma visita que las métricas) | — |
| D2 | El respaldo de los días 1 y 15 se pone al día en la visita siguiente si nadie abrió el panel | Cuántos intentos por día de Chile; cómo se marca «este corte ya se respaldó» (`PENDIENTE_DESARROLLADOR`) |
| D3 | Medir (al menos 10 corridas del volcado en la réplica y un dato en producción el día 0), fijar un umbral y poner un tope de tiempo al volcado | **Valor del umbral y del tope: `PENDIENTE_DESARROLLADOR` hasta medir**; si el tope vale también para el botón web |
| D4 | `server.log` más el evento `respaldo_generado` sin usuario; sin tipos nuevos y sin migración | — |
| D5 | Sin aviso en la 06-02 (se ve en la 06-04; el correo, en la Épica 11) | — |
| D6 | Redactar la RDA-026 (amplía la excepción de la regla 5 y de la 8.10 a la mantención diaria) | La edición de `AGENTS.md`, que la hace el desarrollador |
| AUD-01-007 | **Aceptada con excepción** (RDA-009 y RDA-026) | La escritura de `estadisticas_bd` se retira en la 06-02 (no implementada) |
| «Épica 15 → AWS» | **Intención del desarrollador, no se cita como hecho** | Si se concreta, una RDA que reemplace en parte a la RDA-022 |

Las opciones descartadas quedaron **tachadas, con su razón y fecha**, en la [iteración](../../10_epicas/epica-06-mantencion-respaldos/iteracion-06-02-orden-de-mantencion-diaria.md). Las razones son **mías, deducidas de los costos y riesgos que ya estaban escritos** [inferido]: el desarrollador dijo la opción, no sus motivos; si alguna razón no es la suya, hay que corregirla.

## Lo cambiado

| Archivo | Cambio |
| :------ | :----- |
| `10_epicas/epica-06-mantencion-respaldos/iteracion-06-02-orden-de-mantencion-diaria.md` | D1 a D6 a «Decidida (2026-12-03, dicho por el desarrollador)», con las descartadas tachadas; alcance (tope del volcado, ponerse al día, medición, registro sin tipos nuevos); puntos de diseño abiertos; pruebas (tope, cambio de mes, marca sin evento); pasos, despliegue, retroceso y criterios (sin migración, medición, RDA-026); riesgos R8 a R11; contradicciones nuevas; «regla 10» corregida a «regla 8.10»; «Épica 15» reencuadrada. Estado: sigue `Pendiente` |
| `00_producto/decisiones.md` | **RDA-026** nueva (Aceptada) con su fila en el índice; nota de actualización en la RDA-004; en la RDA-009, estado «reemplazada en parte por RDA-026» y una línea que remite a ella (`_planificacion/README.md`, 5.2) |
| `00_producto/auditoria-tecnica.md` | AUD-01-007: «Aceptada con excepción (2026-12-03)», con el texto anterior conservado y lo pendiente tachado |
| `00_producto/registro-pendientes.md` | Fila de la 06-02, filas de la sección 3 (resueltas tachadas; abiertas nuevas), idea «Épica 15 → AWS» en la sección 4, historial y cabecera |
| `10_epicas/epica-06-mantencion-respaldos/definicion-epica-06.md` | Seis frases que decían «`PENDIENTE_DESARROLLADOR`» para D1 a D6 (fuera de lo pedido: habrían quedado desactualizadas) |
| `99_bitacora/epica-06-mantencion-respaldos/bitacora-06-02-redaccion.md` | «Regla 10» corregida a «regla 8.10», notas de fecha, y dos propuestas del plan 6.2 ajustadas a D2 y D4 |
| `99_bitacora/epica-06-mantencion-respaldos/bitacora-06-02-decisiones.md` | Nueva (esta) |

## Lo que no se tocó

- `AGENTS.md`, `plan-de-trabajo.md`, `README.md`, `DESIGN.md` y `_planificacion/README.md` (protegidos o fuera de alcance).
- Código, pruebas, migraciones, `pedidos/`, `docs/operacion/`, la 06-03, la 06-04, la 06-05 y el cierre de la Épica 06.
- Los medidores: no se midió nada; el umbral y el tope no se inventaron.

## Confirmaciones

- **RDA-026 libre:** el índice de `decisiones.md` terminaba en la RDA-025 y no había ninguna mención de la RDA-026 antes de redactarla [documento: grep y lectura del 2026-12-03].
- **Reglas leídas:** regla 5 y regla 8.10 de `AGENTS.md`, tal como están en la versión cargada en la sesión [documento]. Los números de línea 50 y 199 son los de la bitácora de redacción, no se volvieron a contar.

## Textos propuestos para `AGENTS.md` (documento protegido: los edita el desarrollador)

Ajustados a lo decidido; sustituyen a los de la bitácora de redacción para las reglas 5 y 8.10 (las líneas 50 y 199 no cambian respecto de ella).

**1. Regla 5 (sección 8), final.**

- Texto actual: `**Única excepción:** el panel (dashboard) llama a registrar_metricas_diarias(), que escribe como mucho una fila de HistorialBD por día de Chile (RDA-009, actualización del 2026-12-03). No se agregan otras excepciones sin una decisión del desarrollador.`
- Texto propuesto: `**Única excepción:** el panel (dashboard) llama a la mantención diaria, que en la primera visita autenticada del día de Chile escribe como mucho una fila de HistorialBD, borra los eventos anteriores a la retención y, los días 1 y 15, genera un respaldo (RDA-009 y RDA-026). No se agregan otras excepciones sin una decisión del desarrollador.`
- Por qué: sin el cambio, la regla dice que el panel solo escribe métricas, y la RDA-026 amplía eso. Si no se hace: `AGENTS.md` contradice una RDA aceptada.

**2. Regla 8.10 (sección 8).**

- Texto actual: `Ninguna tarea periódica ni operación lenta corre en el ciclo de una petición: van a la orden de gestión de mantención diaria.`
- Texto propuesto: `Ninguna tarea periódica ni operación lenta corre en el ciclo de una petición: van a la orden de gestión de mantención diaria. **Única excepción:** esa misma orden, cuando la dispara la primera visita del día de Chile al panel, con un tope de tiempo para el volcado (RDA-026).`
- Por qué: la RDA-026 pone un volcado dentro de una petición. Si no se hace: la regla 8.10 lo prohíbe y la sección 11 manda detenerse.

**3. Línea 50 (sección 4, «Hosting») y línea 199 (sección 11).** Mismos textos que en [bitacora-06-02-redaccion](bitacora-06-02-redaccion.md): la tarea diaria como característica que no se usa, y «el tiempo de la primera visita del día al panel» en lugar de «el consumo de CPU de la tarea programada».

**Plan de trabajo.** Los textos propuestos para D3, D8, 6.2 y el criterio de salida de la Fase 6 siguen en la [bitácora de redacción](bitacora-06-02-redaccion.md), con dos ajustes ya hechos allí: el registro de la ejecución va a `server.log` y al evento `respaldo_generado` (D4 = A), y el respaldo se pone al día en la visita siguiente (D2 = A).

## Contradicciones nuevas (se reportan, no se resuelven)

1. **`AGENTS.md` frente a la RDA-026.** Hasta que se editen las reglas 5 y 8.10 y las líneas 50 y 199, el documento protegido contradice una RDA aceptada. La iteración lo registra: la ejecución no debe empezar con esa contradicción abierta [inferido de `AGENTS.md`, sección 11].
2. **RDA-009 frente a D4 = A.** La RDA-009 dice «tabla de eventos»; D4 = A usa `server.log`. Resuelto en la forma que pide `_planificacion/README.md` (5.2): la RDA-026 la reemplaza en parte y la RDA-009 remite a ella. Queda el plan de trabajo, 6.2, con el mismo texto (propuesta ajustada).
3. **D2 = A con D3 = A.** Si el volcado siempre pasa el tope, cada visita posterior reintenta y retiene al único worker (R10). Falta decidir cuántos intentos por día.
4. **Marca de D2 y `registrar_evento`.** La marca es el evento `respaldo_generado`, y `registrar_evento` absorbe sus errores y se escribe con `on_commit` [código: `eventos.py:28-57`]; un evento que no se escribe deja al corte sin marca aunque el archivo exista (R9).
5. **El tope de D3 y el botón web.** `generar_respaldo_mysql()` lo comparten la mantención y `generar_respaldo_bd`; un tope pensado para la primera visita podría cortar un respaldo manual (R11).
6. **AUD-01-007 y el vocabulario de `_planificacion/README.md`, 5.3.** La escala de estados de hallazgos es «Abierto», «Resuelto en…» o «Riesgo aceptado» (solo si el desarrollador lo aceptó y consta dónde). «Aceptada con excepción» no está en la lista: se escribió como lo pidió el desarrollador y se aclaró que equivale a «riesgo aceptado», con la constancia en la RDA-026. Si se quiere, hay que ajustar el README (protegido) o el estado.
7. **«Épica 15 → AWS» frente a la RDA-022 (AWS salió del plan).** No hay contradicción mientras sea una intención sin documentar; si se concreta, la habrá. Está anotada en el registro, sección 4.
8. **`AGENTS.md`, sección 10, paso 8 y esta entrega.** No aplica a esta entrega (no hay iteración en `En revisión`); se anota para que no se confunda con la excepción de la 06-01.

## Qué no se pudo verificar

- **Que las decisiones sean las que el desarrollador dijo:** vienen del enunciado de esta tarea [dicho]; no hay otra fuente en el repositorio.
- **Las razones de descarte:** son deducciones mías (ver arriba).
- **Los números de línea 50 y 199 de `AGENTS.md`:** los de la bitácora de redacción; no se recontaron.
- **El comportamiento de `time.process_time()` frente a los hijos y la ausencia de hilos del plan gratuito:** siguen como [inferido] y [dicho], igual que en la redacción.

## Pendiente

- `PENDIENTE_DESARROLLADOR`: umbral numérico de la primera visita y valor del tope del volcado (tras medir).
- `PENDIENTE_DESARROLLADOR`: puntos de diseño de la 06-02 (intentos por día, marca del corte, alcance del tope, opción para forzar el respaldo, destino de `purgar_registros.py`).
- `PENDIENTE_DESARROLLADOR`: editar `AGENTS.md` y, si quiere, el plan de trabajo, con los textos de arriba y de la bitácora de redacción.
- `PENDIENTE_DESARROLLADOR`: dónde queda la 06-05 frente a la 06-02.
- La 06-02 sigue `Pendiente`: sin código, sin pruebas, sin etiqueta. La 06-03 y la 06-04 no se redactaron.
