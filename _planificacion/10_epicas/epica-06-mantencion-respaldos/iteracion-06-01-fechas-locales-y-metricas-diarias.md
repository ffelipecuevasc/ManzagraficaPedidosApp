# Iteración 06-01 · Fechas locales y registro diario de métricas

- **Épica:** 06 · Mantención automatizada y respaldos
- **Estado:** Pendiente (redactada el 2026-12-03; D1 a D7 abiertas) ([bitacora-06-01-redaccion](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-01-redaccion.md)).
- **Subfase del plan:** 6.1 (`plan-de-trabajo.md`, «FASE 6»).
- **Depende de:** Épicas 01, 02 y 03; 14-07 cerrada (cumplido el 2026-12-03) [documento: registro, sección 1].
- **RDA relacionadas:** RDA-007 (un despliegue, un propósito; etiqueta), RDA-009 (una sola orden de mantención diaria), RDA-014 (numeración), RDA-021 (día 0 y retroceso, sin esperas), RDA-022 (gravedad).
- **Hallazgos que cierra:** AUD-02-003 (Alta), AUD-01-006 (Alta), AUD-02-007 (Baja, alcance vigente: `TruncMonth`). **Prepara** AUD-03-003 (Baja; lo cierra la 06-04) [documento: auditoría].
- **Cambio de esquema:** ninguno previsto. **Si la ejecución descubriera que hace falta una migración, se detiene y se consulta** (`AGENTS.md`, sección 11).
- **Respaldo previo al despliegue:** **obligatorio**, porque la iteración borra filas de `HistorialBD` en producción (operación destructiva sobre datos, decisión de la épica) [documento: definición de la 06].
- **Etiqueta:** `PENDIENTE_DESARROLLADOR` (D7). Retroceso: la versión estable vigente al desplegar (hoy `v14.5-abono-edicion` según el registro [documento], sin verificar en el servidor).
- **Archivos que tocará la ejecución (previsto):** `pedidos/views.py`, `pedidos/utils.py` (`registrar_metricas_diarias`), `pedidos/models.py` (solo la línea 242, sin migración), una orden nueva en `pedidos/management/commands/`, `pedidos/tests/` y `docs/operacion/`. No toca configuración, dependencias ni estáticos.

## Objetivo

Que «hoy» y «este mes» signifiquen siempre el día y el mes **de Chile**, que el registro diario de métricas deje **una sola fila por día de Chile**, que ninguna vista de lectura escriba en la base, y que las filas duplicadas históricas de `HistorialBD` se limpien de forma segura.

## Cómo se lee este documento

Cada dato lleva su origen: **[código]** (verificado con grep el 2026-12-03), **[documento]** (otro archivo de `_planificacion/` o `docs/`), **[dicho]** (lo dijo el desarrollador) o **[inferido]** (deducción mía, por confirmar). Los ejemplos de «Qué se aprende» **no son código del proyecto**.

## Qué pasa hoy (evidencia)

### 1. «Hoy» y «mes» calculados en UTC

`USE_TZ` está activo y la base guarda UTC. `timezone.now()` entrega un instante en UTC; `.date()` o `.replace(day=1, …)` sobre ese instante entregan el día o el mes **de UTC**, que entre las 21:00 y las 24:00 de Chile (horario de verano: 21:00; invierno: 20:00) ya es el día siguiente (`AGENTS.md`, regla 6) [documento].

| # | Ubicación | Qué hace | Efecto |
| :- | :-------- | :------- | :----- |
| F1 | `pedidos/views.py:85-86` (`dashboard`) | `ahora = timezone.now()`; `hoy = ahora.date()` | Críticos y urgentes (`:113`, `:116`) usan el día UTC; R8 lo demuestra [código] |
| F2 | `pedidos/views.py:108` (`dashboard`) | `inicio_mes_actual = ahora.replace(day=1, hour=0, …)` | Conteos del mes y dona (`:119-128`) parten a las 00:00 UTC del mes UTC [código] |
| F3 | `pedidos/views.py:576` y `:581-584` (`estadisticas_pedidos`) | `hoy = timezone.now()`; inicio y fin de mes, corte anual | KPI del mes, crecimiento y eficiencia en mes UTC [código] |
| F4 | `pedidos/views.py:615` y `:624` | `hoy.year` en UTC | El 31 de diciembre de noche ya es el año siguiente [inferido] |
| F5 | `pedidos/views.py:792` (`trabajo_semanal`) | `hoy = timezone.now().date()` | Críticos y urgentes de la semana (`:803-804`) [código] |
| F6 | `pedidos/views.py:940` (`crear_cotizacion`) | `initial={'fecha_emision': timezone.now().date()}` | «Fecha Emisión» con el día siguiente de noche [código; documento: AUD-02-003, nota del 2026-11-28] |
| F7 | `pedidos/views.py:946` y `:1011` | `'fecha_hoy': timezone.now().strftime('%Y-%m-%d')` | Igual que F6, en crear y editar cotización [código]. La auditoría las citaba como `:932` y `:997`: se movieron [documento] |
| F8 | `pedidos/views.py:1107` (`convertir_a_pedido`) | `timezone.now().date() + timedelta(days=7)` | Fecha sugerida corrida un día [código]. La auditoría la citaba como `:1093` |
| F9 | `pedidos/views.py:1787` y `:1792-1794` (`estadisticas_pagos`) | `hoy = timezone.now().date()`; `inicio_mes` en UTC | «Ingresos del mes» en mes UTC; R9 lo demuestra [código] |
| F10 | `pedidos/models.py:242` (`Cotizacion`, vencimiento) | `self.fecha_vencimiento < timezone.now().date()` | Una cotización puede figurar vencida unas horas antes [código; efecto inferido]. **No estaba en AUD-02-003**: hallazgo nuevo de esta redacción, mismo patrón |
| F11 | `registrar_metricas_diarias` (`pedidos/utils.py`) | Chequeo del día con `timezone.now().date()` y `fecha_registro__date` | Ver punto 2 [documento: AUD-02-003, AUD-01-006]. **No lo verifiqué en código:** el hook de lectura de secretos bloqueó la lectura de `utils.py` el 2026-12-03 (el archivo lee variables de entorno). Se verifica al ejecutar |

Ya correctos, como referencia: `pedidos/forms.py:219` usa `timezone.localdate()` [código]. Los `default=timezone.now` de `models.py:57`, `:111` y `:345` guardan un instante y están bien [código]. `models.py:226` (`DateField` con `default=timezone.now`): Django convierte el instante a la zona local antes de tomar la fecha [inferido; se confirma con una prueba en la ejecución, D6].

### 2. El chequeo diario de `HistorialBD` (AUD-01-006)

El chequeo calcula el día en UTC y compara con `fecha_registro__date`, que Django convierte a día de Chile. En las últimas horas del día de Chile no encuentra la fila e **inserta una por visita** [documento: AUD-01-006, causa más consistente, 2026-10-27; R8 deja 2 filas en la base de pruebas]. Además `__date` es una de las funciones que la regla 6 prohíbe [documento].

### 3. `TruncMonth` (AUD-02-007)

`pedidos/views.py:625` agrupa con `TruncMonth('fecha_solicitud')` (import en `:8`) [código]. El filtro `fecha_solicitud__year` de `:624` no convierte zona horaria; `TruncMonth` sí, columna por columna, contra la regla 6. Producción tiene las tablas de zona horaria cargadas, así que hoy el gráfico tiene datos; el problema vigente es la regla y la frontera de mes [documento: reconciliación del 2026-12-03].

### 4. Filas duplicadas de `HistorialBD`

El 2026-10-20 producción tenía **187 filas en 121 días** (UTC), 66 sobrantes; en hora de Chile, 119 días y 68 sobrantes; cobertura del 47 % [documento: auditoría, mediciones de 00-01]. **Ese dato tiene más de 6 semanas** y la tabla siguió creciendo con cada visita: **antes de diseñar la limpieza se re-mide en la réplica** (paso 1), con conteos solamente.

### 5. Quién escribe métricas hoy

- `dashboard`, `pedidos/views.py:83`: `registrar_metricas_diarias()` en cada GET del panel [código]. **Es la escritura que esta iteración retira** (P2 de la 04-01, resuelto el 2026-11-17: queda en la 06-01) [documento: registro, sección 3].
- `estadisticas_bd`, `pedidos/views.py:1440`: la misma llamada en GET [código]. **La retira la 06-02** [documento: definición de la 06].

### 6. Hechos de producción (capturas del 2026-12-03, 18:08 UTC) [dicho]

- Pestaña **Tasks**: «You have no tasks yet»; el formulario de tarea diaria está habilitado. Igual que en 00-01: no hay tarea creada.
- CPU de consolas y tareas: 3,54 s de 100 s.
- Pestaña **Web**: la web app se deshabilita el **2027-01-03** («Run until 1 month from today»). Ver «Avisos».
- Documentación oficial de PythonAnywhere (consultada por el desarrollador el 2026-12-03): la cuenta, anterior al 2026-01-15, conserva 1 tarea diaria; los 100 s de CPU cubren consolas y tareas, no la web app.

## Riesgo de orden: ¿quién registra las métricas entre la 06-01 y la 06-02?

Si la 06-01 retira la llamada del panel y la tarea programada recién nace en la 06-02, **entre ambos despliegues las métricas solo se registran cuando alguien abre `estadisticas_bd`** [inferido]. Hoy el panel es la pantalla de inicio (lo visita el dueño a diario) [inferido], así que la cobertura bajaría respecto del 47 % medido. No se pierde información de negocio: `HistorialBD` es una tabla técnica de tamaño y conteos [código: `models.py:303-315`]. Opciones (D1):

- **A (recomendada) · Crear la tarea programada en la 06-01 con una orden mínima.** La 06-01 entrega una orden `registrar_metricas` (o el primer paso de `mantencion_diaria`, D2) y el desarrollador crea la tarea diaria el día 0. La 06-02 amplía la misma orden con purga y respaldo. Pro: no hay hueco; la tarea está libre (Tasks vacía [dicho]) y su CPU es mínima (3,54 de 100 s [dicho]). Contra: adelanta parte de la 06-02 y obliga a decidir la hora UTC ahora (registro, sección 3) y a renovar la tarea cada cuatro semanas desde ya.
- **B · Retirar la escritura del panel en la 06-01 y aceptar el hueco.** Las métricas siguen llegando por `estadisticas_bd` hasta la 06-02. Pro: respeta el reparto actual de la definición. Contra: menos filas en el periodo; la 06-04 hereda un hueco.
- **C · Dejar la escritura del panel hasta la 06-02**, ya corregida a día de Chile y sin duplicados. Pro: sin hueco ni adelanto. Contra: el panel sigue escribiendo con GET (regla 5) y contradice P2 de la 04-01 y el criterio «ninguna vista de lectura escribe»; exigiría que el desarrollador reabra esa decisión.

## Alcance

1. **Re-medición en la réplica** (paso 1): filas totales, días distintos en hora de Chile, máximo por día y sobrantes. Solo conteos.
2. **Fechas locales:** F1 a F10 pasan a `timezone.localdate()` y `timezone.localtime()`; los límites de mes se construyen como instantes de Chile y se filtran con `__gte`/`__lt` (regla 6). F10 entra si el desarrollador lo acepta (D5).
3. **Gráfico anual sin `TruncMonth`:** agrupar por mes de Chile sin funciones de la base; por ejemplo, 12 rangos de instantes o la lista de fechas del año agrupada en Python (D3).
4. **Chequeo diario:** `registrar_metricas_diarias` busca la fila del día de Chile con un rango de instantes `[00:00 de Chile, 00:00 del día siguiente)` y no con `__date`.
5. **Retiro de la escritura del panel** (`views.py:83`), con la opción que elija D1.
6. **Limpieza de duplicados** con una orden de gestión revisada: modo de ensayo que solo cuenta, modo real dentro de un `transaction.atomic()`, conserva **una fila representativa por día de Chile** (cuál, D4) y registra conteos con el servicio de registro.
7. **Documentación:** paso a paso de la limpieza en una evidencia de la iteración y, si D1 = A, el comando de la tarea en `docs/operacion/`.

## Fuera de alcance

- Purga de registros, respaldo de los días 1 y 15 y retiro de la escritura de `estadisticas_bd`: 06-02.
- Rotación de volcados y umbral de disco: 06-03. Rediseño de la pantalla de la base: 06-04. Modo estricto: 06-05.
- Cualquier cambio de esquema. Si aparece, se detiene.

## Decisiones abiertas (`PENDIENTE_DESARROLLADOR`)

| # | Pregunta | Opciones (recomendada primero) |
| :- | :------- | :----------------------------- |
| D1 | Riesgo de orden (sección anterior) | **A**, tarea mínima en la 06-01 · B, aceptar el hueco · C, dejar el panel hasta la 06-02 |
| D2 | Nombre de la orden | **A**, `mantencion_diaria` con un solo paso (métricas), que la 06-02 amplía (RDA-009: una sola orden) · B, `registrar_metricas` aparte, que la 06-02 absorbe |
| D3 | Cómo agrupar el gráfico anual | **A**, 12 rangos de instantes con `Count` filtrado en una sola consulta (`aggregate`) · B, traer las fechas del año y agrupar en Python |
| D4 | Qué fila se conserva por día de Chile | **A**, la primera del día (la más cercana al comportamiento esperado) · B, la última (dato más fresco) |
| D5 | ¿Entra F10 (`models.py:242`, vencimiento de cotización)? | **A**, sí, misma familia, sin migración · B, no, se anota en la auditoría para la Épica 14 |
| D6 | Prueba de `models.py:226` | **A**, agregar una prueba con hora fijada que confirme el día de Chile · B, no probarlo |
| D7 | Etiqueta | **A**, `v6.1-fechas-locales` (propuesta) · B, otra que fije el desarrollador |

Si D1 = A, además: hora de la tarea en UTC (hoy pendiente en el registro, sección 3, para la 06-02) pasa a decidirse aquí.

## Pruebas esperadas (regla 15: se escriben antes y fallan con el código actual)

- **R8 y R9** (`pedidos/tests/test_regresiones.py:264-265` y `:282-283`) pierden `@expectedFailure` y pasan a verde [código]. Ojo: R8 hoy hace `GET /` y espera una sola fila de `HistorialBD`; si el panel deja de escribir, la aserción sigue siendo válida, pero ya no prueba el chequeo diario por el panel: se agrega una prueba directa del chequeo (abajo).
- **Chequeo diario:** dos llamadas el mismo día de Chile, una a las 10:00 y otra a las 22:00, dejan una fila; una a las 23:59 y otra a las 00:01 del día siguiente dejan dos.
- **Bordes por vista** con hora fijada a las 22:00 de Chile: `trabajo_semanal` (F5), `estadisticas_pedidos` del mes (F3) y del gráfico anual el 31 de diciembre (F4), `fecha_hoy` y `fecha_emision` de cotizaciones (F6, F7), fecha sugerida (F8) y, si D5 = A, el vencimiento (F10).
- **Gráfico sin `TruncMonth`:** un pedido creado el 31 de julio a las 22:00 de Chile cuenta en julio.
- **Cero escrituras en vistas de lectura:** con `CaptureQueriesContext`, un GET al panel, a `trabajo_semanal`, a `estadisticas_pedidos` y a `estadisticas_pagos` no ejecuta `INSERT`, `UPDATE` ni `DELETE`. `estadisticas_bd` queda excluida hasta la 06-02 (se anota en la prueba).
- **Orden de limpieza:** en modo ensayo no borra nada; en modo real deja una fila por día de Chile, conserva la fila de D4 y no toca días sin duplicados; si falla a mitad, no borra nada (atomicidad, regla 3).
- Línea base de pruebas: se registra el número antes y después; los fallos esperados bajan de 3 (R8, R9, R15) a 1 (R15) [código: `test_regresiones.py:10`].

## Pasos

1. **Re-medir en la réplica** (lo ejecuta el desarrollador o el agente con la réplica levantada, con `manage.py shell` o un script de solo lectura en `scripts/diagnostico/`): conteos del punto 4. Se anotan en la bitácora; sin datos de clientes.
2. Escribir las pruebas (fallan).
3. Corregir F1 a F10 (según D5), el gráfico (D3) y el chequeo diario.
4. Retirar la llamada de `views.py:83` según D1; si D1 = A, escribir la orden (D2).
5. Escribir la orden de limpieza con modo ensayo.
6. Verificación local: `test`, `check`, `makemigrations --check --dry-run` (sin cambios), revisión de pantallas del panel, trabajo semanal, estadísticas de pedidos y de pagos, y crear cotización, a 360 y 1280 px, claro y oscuro (Playwright contra `manzagrafica_e2e`, si está disponible).
7. **Ensayo de la limpieza en la réplica** (desarrollador): respaldo de la réplica, modo ensayo, modo real, conteo después. Debe dar los sobrantes medidos en el paso 1.
8. Evidencia con los comandos exactos del despliegue y la limpieza; bitácora; registro.

## Despliegue y día 0 (RDA-021; lo hace el desarrollador)

| Paso | Quién | Qué |
| :--- | :---- | :-- |
| 1 | Desarrollador | Respaldo de producción descargado y verificado con `scripts/verificar_respaldo.py` (`docs/operacion/respaldo.md`, secciones 2 y 3) |
| 2 | Desarrollador | Etiqueta anotada (D7) y despliegue (`docs/operacion/despliegue.md`, sección 3) |
| 3 | Desarrollador | En la consola de PythonAnywhere: la orden de limpieza en **modo ensayo**; compara con lo medido en la réplica |
| 4 | Desarrollador | La orden en **modo real**; vuelve a contar: una fila por día de Chile. Anota la CPU usada (de los 100 s) |
| 5 | Desarrollador | Si D1 = A: crea la tarea diaria en **Tasks** con el comando de la evidencia y la ejecuta a mano una vez |
| 6 | Desarrollador | Día 0: abrir el panel, trabajo semanal, estadísticas de pedidos y de pagos; confirmar que abrir el panel ya no agrega filas a `HistorialBD` (conteo antes y después) |
| — | Agente | Prepara los comandos exactos en la evidencia; **no ejecuta nada en producción** (`AGENTS.md`, sección 6) |

## Plan de retroceso

- **Falla el código** (errores 5xx, números incoherentes): caso 1 de `docs/operacion/retroceso.md` (volver a la etiqueta anterior). No hay migración.
- **La limpieza borró de más:** caso 3 de `retroceso.md`, restaurar el respaldo del paso 1. Como `HistorialBD` es una tabla técnica, el desarrollador puede decidir no restaurar toda la base si el negocio siguió operando entre medio [inferido]; esa decisión se toma en el momento, con los conteos a la vista.
- Regla de retroceso: cualquier 5xx en las pantallas tocadas o un conteo de `HistorialBD` distinto del esperado.

## Criterios de término

1. R8 y R9 en verde; fallos esperados = 1 (R15).
2. Ninguna de las ubicaciones F1 a F9 (y F10 si D5 = A) usa el día o el mes de UTC; sin `TruncMonth` ni `__date` en `views.py` y `utils.py`.
3. Prueba de cero escrituras en vistas de lectura en verde (salvo `estadisticas_bd`, que la cierra la 06-02).
4. Limpieza ensayada en la réplica y ejecutada en producción con respaldo previo verificado; una fila por día de Chile.
5. Despliegue con día 0 registrado en la evidencia; si D1 = A, tarea creada y una ejecución manual con su resultado.
6. AUD-02-003, AUD-01-006 y AUD-02-007 corregidos en la auditoría con su evidencia.

## Por qué va en este orden

La 06-02 (orden diaria), la 06-03 (disco) y la 06-04 (pantalla de la base) leen `HistorialBD`: si las filas siguen duplicándose y los días se cortan en UTC, todo lo que construyan encima mostraría datos mal fechados [inferido]. Corregir primero qué es «hoy» y limpiar la tabla deja una base confiable. Va después de la 14-07 por decisión del desarrollador [documento: registro].

## Qué se aprende

- **Instante frente a fecha.** Un `DateTimeField` guarda un instante (UTC). «Hoy» depende de dónde estás. *Ejemplo, no es código del proyecto:*

  ```python
  from django.utils import timezone
  hoy_chile = timezone.localdate()          # bien
  hoy_utc = timezone.now().date()           # mal de noche en Chile
  ```

- **Rangos en vez de funciones de fecha.** La base usa índices con rangos. *Ejemplo, no es código del proyecto:*

  ```python
  inicio = timezone.localtime().replace(hour=0, minute=0, second=0, microsecond=0)
  fin = inicio + timedelta(days=1)
  Modelo.objects.filter(momento__gte=inicio, momento__lt=fin)
  ```

  Cuidado: sumar `timedelta(days=1)` a medianoche cerca de un cambio de horario puede dar 23:00 o 01:00; lo seguro es construir la fecha siguiente y volverla instante con `timezone.make_aware` [inferido].
- **Congelar la hora en las pruebas** para reproducir errores que solo ocurren de noche (`ayudas.congelar_hora` en las pruebas del proyecto).
- **Operación destructiva segura:** respaldo, ensayo que solo cuenta, transacción y conteo después.

## Avisos

1. **Fecha de vencimiento de la web app:** la captura del 2026-12-03 dice **2027-01-03** [dicho]; `evidencia-05-06.md:23` dice **2027-01-01** [documento]. No se corrigió. La diferencia de dos días puede ser porque se renovó de nuevo o un error de transcripción [inferido]; si el despliegue de la 06-01 cae cerca de esas fechas, renovar antes.
2. **`utils.py` no leído:** el hook bloqueó su lectura; F11 y el diseño del chequeo se apoyan en la auditoría. La ejecución lo verifica primero.
3. **Números de línea de la auditoría desactualizados:** `fecha_hoy` (`:932`, `:997` → `:946`, `:1011`) y fecha sugerida (`:1093` → `:1107`) [código]. Propuesta: anotarlo en AUD-02-003 al cerrar.
4. **F10 es nuevo** (no estaba en AUD-02-003): se propone sumarlo a ese hallazgo, no abrir uno aparte (D5).
5. **Las 187 filas son del 2026-10-20**: no se usan para fijar el número esperado de la limpieza; manda la re-medición.
6. Si D1 = A, la renovación de la tarea cada cuatro semanas empieza con la 06-01, no con la 06-02: la nota de `docs/operacion/` se adelanta.
