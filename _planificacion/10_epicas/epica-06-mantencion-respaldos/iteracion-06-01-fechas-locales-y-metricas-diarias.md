# Iteración 06-01 · Fechas locales y registro diario de métricas

- **Épica:** 06 · Mantención automatizada y respaldos
- **Estado:** **Terminada (2026-12-03), por instrucción expresa del desarrollador** (excepción a `AGENTS.md`, sección 10, paso 8, que deja la iteración en `En revisión`). Desplegada como `v6.1-fechas-locales` (commit `83b7988`; partida y retroceso `v14.5-abono-edicion`, `a9c2c93`), un solo `Starting uWSGI` a las 20:55:03; limpieza en producción: borradas 85, quedan 144 filas en 144 días de Chile, 0 sobrantes; 592 pruebas `OK` ([bitacora-06-01](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-01.md), [evidencia-06-01](evidencia-06-mantencion-respaldos/evidencia-06-01.md)). Pendiente sin bloquear el cierre (`PENDIENTE_DESARROLLADOR`): el conteo del día siguiente (F3, 145 filas esperadas el 2026-12-04) y la fecha vigente de «Run until». **Decisiones del desarrollador (2026-12-03, dichas por él): D1, el panel conserva el registro diario de métricas (una fila por día de Chile); D2 a D7 = A.**
- ~~**Estado:** En revisión (2026-12-03): implementada en local; falta el despliegue. Pendiente también la re-medición en la réplica (paso 1).~~
- ~~**Estado:** Pendiente (redactada el 2026-12-03; D1 a D7 abiertas)~~ ([bitacora-06-01-redaccion](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-01-redaccion.md)).
- **Subfase del plan:** 6.1 (`plan-de-trabajo.md`, «FASE 6»).
- **Depende de:** Épicas 01, 02 y 03; 14-07 cerrada (cumplido el 2026-12-03) [documento: registro, sección 1].
- **RDA relacionadas:** RDA-007 (un despliegue, un propósito; etiqueta), RDA-009 (una sola orden de mantención diaria), RDA-014 (numeración), RDA-021 (día 0 y retroceso, sin esperas), RDA-022 (gravedad).
- **Hallazgos que cierra:** AUD-02-003 (Alta), AUD-01-006 (Alta), AUD-02-007 (Baja, alcance vigente: `TruncMonth`). **Prepara** AUD-03-003 (Baja; lo cierra la 06-04) [documento: auditoría].
- **Cambio de esquema:** ninguno previsto. **Si la ejecución descubriera que hace falta una migración, se detiene y se consulta** (`AGENTS.md`, sección 11).
- **Respaldo previo al despliegue:** **obligatorio**, porque la iteración borra filas de `HistorialBD` en producción (operación destructiva sobre datos, decisión de la épica) [documento: definición de la 06].
- **Etiqueta:** `v6.1-fechas-locales` (D7 = A), commit `83b7988`. Retroceso: `v14.5-abono-edicion` (`a9c2c93`) [dicho; documento: bitacora-14-06-cierre]. ~~`PENDIENTE_DESARROLLADOR` (D7). Retroceso: la versión estable vigente al desplegar (hoy `v14.5-abono-edicion` según el registro [documento], sin verificar en el servidor).~~ **Desde aquí, el destino de retroceso del despliegue siguiente es `v6.1-fechas-locales`.**
- **Archivos que tocará la ejecución (previsto):** `pedidos/views.py`, `pedidos/utils.py` (`registrar_metricas_diarias`), `pedidos/models.py` (solo la línea 242, sin migración), dos órdenes nuevas en `pedidos/management/commands/` y `pedidos/tests/`. No toca configuración, dependencias ni estáticos.

## Objetivo

Que «hoy» y «este mes» signifiquen siempre el día y el mes **de Chile**, que el registro diario de métricas deje **una sola fila por día de Chile**, que ninguna vista de lectura escriba en la base salvo el panel, que registra esa fila del día, y que las filas duplicadas históricas de `HistorialBD` se limpien de forma segura.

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

- `dashboard`, `pedidos/views.py:83`: `registrar_metricas_diarias()` en cada GET del panel [código]. **Esta iteración la conserva** como disparador del registro diario, con el chequeo corregido a día de Chile (D1).
- `estadisticas_bd`, `pedidos/views.py:1440`: la misma llamada en GET [código]. **La retira la 06-02** [documento: definición de la 06].

### 6. Hechos de producción (capturas del 2026-12-03, 18:08 UTC) [dicho]

- Pestaña **Web**: la web app se deshabilita el **2027-01-03** («Run until 1 month from today»). Ver «Avisos».

## Quién registra las métricas (D1)

El registro diario sigue en manos del **panel**: la primera visita del día de Chile escribe la fila de `HistorialBD` y las siguientes no escriben (el chequeo corregido encuentra la fila del día). Es la **única excepción a la regla 5** de `AGENTS.md` y queda escrita en ella y en RDA-009 (actualización del 2026-12-03). Motivo (decisión del desarrollador, dicha por él el 2026-12-03): la aplicación la usan una o dos personas que abren el panel a diario; un solo punto de disparo es más fácil de reemplazar cuando el sistema pase a la nube, y no depende de un servicio de la plataforma que se detiene si no se renueva. `HistorialBD` es una tabla técnica de tamaño y conteos [código: `models.py:303-315`]: un día sin visitas es un día sin fila, sin pérdida de información de negocio.

## Alcance

1. **Re-medición en la réplica** (paso 1): filas totales, días distintos en hora de Chile, máximo por día y sobrantes. Solo conteos.
2. **Fechas locales:** F1 a F10 pasan a `timezone.localdate()` y `timezone.localtime()`; los límites de mes se construyen como instantes de Chile y se filtran con `__gte`/`__lt` (regla 6). F10 entra si el desarrollador lo acepta (D5).
3. **Gráfico anual sin `TruncMonth`:** agrupar por mes de Chile sin funciones de la base; por ejemplo, 12 rangos de instantes o la lista de fechas del año agrupada en Python (D3).
4. **Chequeo diario:** `registrar_metricas_diarias` busca la fila del día de Chile con un rango de instantes `[00:00 de Chile, 00:00 del día siguiente)` y no con `__date`.
5. **El panel conserva la escritura de métricas** (`views.py:83`, D1): la primera visita del día de Chile deja la fila; las siguientes no escriben.
6. **Limpieza de duplicados** con una orden de gestión revisada: modo de ensayo que solo cuenta, modo real dentro de un `transaction.atomic()`, conserva **una fila representativa por día de Chile** (cuál, D4) y registra conteos con el servicio de registro.
7. **Orden `mantencion_diaria`** (D2): herramienta manual que hace lo mismo que el panel, para correrla desde una consola sin esperar una visita.
8. **Documentación:** paso a paso de la limpieza en una evidencia de la iteración.

## Fuera de alcance

- Purga de registros, respaldo de los días 1 y 15 y retiro de la escritura de `estadisticas_bd`: 06-02.
- Rotación de volcados y umbral de disco: 06-03. Rediseño de la pantalla de la base: 06-04. Modo estricto: 06-05.
- Cualquier cambio de esquema. Si aparece, se detiene.

## Decisiones abiertas (`PENDIENTE_DESARROLLADOR`)

| # | Pregunta | Opciones (recomendada primero) |
| :- | :------- | :----------------------------- |
| D1 | Quién registra las métricas | **Resuelta:** el panel, una fila por día de Chile (sección «Quién registra las métricas») |
| D2 | Nombre de la orden manual | **A**, `mantencion_diaria` con un solo paso (métricas), que la 06-02 amplía (RDA-009: una sola orden) · B, `registrar_metricas` aparte, que la 06-02 absorbe |
| D3 | Cómo agrupar el gráfico anual | **A**, 12 rangos de instantes con `Count` filtrado en una sola consulta (`aggregate`) · B, traer las fechas del año y agrupar en Python |
| D4 | Qué fila se conserva por día de Chile | **A**, la primera del día (la más cercana al comportamiento esperado) · B, la última (dato más fresco) |
| D5 | ¿Entra F10 (`models.py:242`, vencimiento de cotización)? | **A**, sí, misma familia, sin migración · B, no, se anota en la auditoría para la Épica 14 |
| D6 | Prueba de `models.py:226` | **A**, agregar una prueba con hora fijada que confirme el día de Chile · B, no probarlo |
| D7 | Etiqueta | **A**, `v6.1-fechas-locales` (propuesta) · B, otra que fije el desarrollador |


## Pruebas esperadas (regla 15: se escriben antes y fallan con el código actual)

- **R8 y R9** (`pedidos/tests/test_regresiones.py:264-265` y `:282-283`) pierden `@expectedFailure` y pasan a verde [código]. R8 hace `GET /` y espera una sola fila de `HistorialBD`: sigue probando el chequeo diario a través del panel. Además se agrega una prueba directa del chequeo (abajo).
- **Chequeo diario:** dos llamadas el mismo día de Chile, una a las 10:00 y otra a las 22:00, dejan una fila; una a las 23:59 y otra a las 00:01 del día siguiente dejan dos.
- **Bordes por vista** con hora fijada a las 22:00 de Chile: `trabajo_semanal` (F5), `estadisticas_pedidos` del mes (F3) y del gráfico anual el 31 de diciembre (F4), `fecha_hoy` y `fecha_emision` de cotizaciones (F6, F7), fecha sugerida (F8) y, si D5 = A, el vencimiento (F10).
- **Gráfico sin `TruncMonth`:** un pedido creado el 31 de julio a las 22:00 de Chile cuenta en julio.
- **Cero escrituras en vistas de lectura:** con `CaptureQueriesContext`, un GET a `trabajo_semanal`, a `estadisticas_pedidos` y a `estadisticas_pagos` no ejecuta `INSERT`, `UPDATE` ni `DELETE`. El panel queda fuera (D1) y tiene su propia prueba: varias visitas el mismo día de Chile, de mañana y de noche, dejan una fila, y la segunda visita no escribe. `estadisticas_bd` queda excluida hasta la 06-02 (se anota en la prueba).
- **Orden de limpieza:** en modo ensayo no borra nada; en modo real deja una fila por día de Chile, conserva la fila de D4 y no toca días sin duplicados; si falla a mitad, no borra nada (atomicidad, regla 3).
- Línea base de pruebas: se registra el número antes y después; los fallos esperados bajan de ~~3 (R8, R9, R15) a 1 (R15) [código: `test_regresiones.py:10`]~~ **2 (R8 y R9) a 0** (corregido el 2026-12-03: R15 ya no lleva la marca desde la 05-02; la línea base dio `OK (expected failures=2)` [consola]; dicho por el desarrollador).

## Pasos

1. **Re-medir en la réplica** (lo ejecuta el desarrollador o el agente con la réplica levantada, con `manage.py shell` o un script de solo lectura en `scripts/diagnostico/`): conteos del punto 4. Se anotan en la bitácora; sin datos de clientes.
2. Escribir las pruebas (fallan).
3. Corregir F1 a F10 (según D5), el gráfico (D3) y el chequeo diario.
4. Mantener la llamada de `views.py:83` (D1) y escribir la orden manual (D2).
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
| 4 | Desarrollador | La orden en **modo real**; vuelve a contar: una fila por día de Chile. Anota la CPU usada (de los 100 s de la consola) |
| 5 | Desarrollador | Día 0: abrir el panel varias veces, trabajo semanal, estadísticas de pedidos y de pagos; confirmar que `HistorialBD` queda con una sola fila del día de hoy (conteo antes y después) |
| — | Agente | Prepara los comandos exactos en la evidencia; **no ejecuta nada en producción** (`AGENTS.md`, sección 6) |

## Plan de retroceso

- **Falla el código** (errores 5xx, números incoherentes): caso 1 de `docs/operacion/retroceso.md` (volver a la etiqueta anterior). No hay migración.
- **La limpieza borró de más:** caso 3 de `retroceso.md`, restaurar el respaldo del paso 1. Como `HistorialBD` es una tabla técnica, el desarrollador puede decidir no restaurar toda la base si el negocio siguió operando entre medio [inferido]; esa decisión se toma en el momento, con los conteos a la vista.
- Regla de retroceso: cualquier 5xx en las pantallas tocadas o un conteo de `HistorialBD` distinto del esperado.

## Criterios de término

1. R8 y R9 en verde; fallos esperados = ~~1 (R15)~~ **0** (corregido el 2026-12-03).
2. Ninguna de las ubicaciones F1 a F9 (y F10 si D5 = A) usa el día o el mes de UTC; sin `TruncMonth` ni `__date` en `views.py` y `utils.py`.
3. Prueba de cero escrituras en vistas de lectura en verde (salvo el panel, D1, y `estadisticas_bd`, que la cierra la 06-02); prueba del panel con una fila por día en verde.
4. Limpieza ensayada en la réplica y ejecutada en producción con respaldo previo verificado; una fila por día de Chile.
5. Despliegue con día 0 registrado en la evidencia.
6. AUD-02-003, AUD-01-006 y AUD-02-007 corregidos en la auditoría con su evidencia.

**Resultado de los criterios (2026-12-03, cierre por instrucción expresa del desarrollador):**

| # | Resultado | Origen |
| :- | :-------- | :----- |
| 1 | Cumplido: 592 pruebas `OK`, sin fallos esperados (R8 y R9 sin la marca), 571,9 s | consola |
| 2 | Cumplido: `views.py` ya no tiene `TruncMonth`, `__date` ni `timezone.now().date()` (el único `TruncMonth` que queda es un comentario, `views.py:623`) | código, grep del 2026-12-03; `utils.py` no se volvió a revisar en el cierre documental (la bitácora de la ejecución local lo declara corregido) |
| 3 | Cumplido en las pruebas (cero escrituras en trabajo semanal y estadísticas de pedidos y de pagos; el panel con su propia prueba de una fila por día) | consola (592 `OK`) |
| 4 | Cumplido: respaldo previo `VÁLIDO` 20 de 20 y `CUMPLE D2`; ensayo en la réplica y en producción con 229/144/85; real: borradas 85, quedan 144, 0 sobrantes | consola |
| 5 | Cumplido: día 0 en [evidencia-06-01](evidencia-06-mantencion-respaldos/evidencia-06-01.md). **Salvedad:** no consta la hora de las dos visitas al panel. ~~Tampoco el conteo posterior ni un chequeo del registro de errores posterior a las pantallas~~ constan: a las ~21:34 (después del último uso, 21:06) 144 filas, 144 días, 0 sobrantes y 5 `ERROR`, igual que antes | dicho; consola |
| 6 | Cumplido: [auditoría](../../00_producto/auditoria-tecnica.md) actualizada. La verificación en producción cubre la limpieza, la fecha del formulario de cotización a las 21:06 (00:06 UTC: Chile en UTC−3 [consola]) y el chequeo de las ~21:34; el resto se apoya en las pruebas | — |

El conteo del día siguiente (F3: 145 filas el 2026-12-04) queda `PENDIENTE_DESARROLLADOR` y no bloquea el cierre (evidencia, paso 6).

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
