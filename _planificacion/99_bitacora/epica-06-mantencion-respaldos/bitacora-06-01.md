# Bitácora · 06-01 Fechas locales y registro diario de métricas (implementación y despliegue)

- **Fecha:** 2026-12-03 (todas las horas son de Chile)
- **Estado al cerrar esta bitácora:** **Terminada (2026-12-03), por instrucción expresa del desarrollador** (excepción a `AGENTS.md`, sección 10, paso 8, que deja la iteración en `En revisión`). ~~En revisión · implementada en local; falta el despliegue. No se cierra ningún hallazgo.~~ Desplegada como `v6.1-fechas-locales` (commit `83b7988`; partida y retroceso `v14.5-abono-edicion`, `a9c2c93`). AUD-02-003, AUD-01-006 y AUD-02-007 corregidos (ver [auditoría](../../00_producto/auditoria-tecnica.md)).
- **Decisiones del desarrollador (2026-12-03, dichas por él):** D1, el panel conserva el registro diario de métricas (una fila por día de Chile; única excepción a la regla 5, RDA-009); D2 a D7 = A.
- **Evidencia del despliegue:** [evidencia-06-01](../../10_epicas/epica-06-mantencion-respaldos/evidencia-06-mantencion-respaldos/evidencia-06-01.md). Origen de los datos: **consola** = pegado por el desarrollador; **dicho** = lo afirma él.

## Pruebas

| Momento | Resultado [consola] |
| :------ | :------------------ |
| Línea base | 567 pruebas, `OK (expected failures=2)` (R8 y R9), 710 s |
| Pruebas nuevas antes del arreglo | `test_fechas_locales.py`: 24 pruebas, 13 fallos y 7 errores; pasaban las 4 que fijan lo que no debe cambiar (dos días separados por la medianoche de Chile, julio en el gráfico con `TruncMonth` y las dos de D6) |
| Después | **592 pruebas, `OK`, sin fallos esperados, 571,9 s** (R8 y R9 sin `@expectedFailure`) [consola]. ~~**Por correr** tras el ajuste de D1: se esperan 592.~~ La corrida anterior al ajuste de D1 dio 591 `OK` [consola] |

- Se ajustó `test_dinero.py`: `test_registra_metricas_diarias_una_vez` sigue esperando una fila al abrir el panel; el comentario ya no habla de «efecto aceptado», sino de la excepción a la regla 5 (D1).
- Cabecera de `test_regresiones.py` (línea 10) corregida: R15 perdió la marca en la 05-02; R8 y R9 en la 06-01.
- `python manage.py check`: sin problemas. `makemigrations --check --dry-run`: «No changes detected».

## Cambios de código

| Archivo | Cambio |
| :------ | :----- |
| `pedidos/utils.py` | `inicio_del_dia`, `limites_del_dia` y `limites_del_mes` (instantes de Chile con `make_aware`, sin sumar horas). `registrar_metricas_diarias` busca la fila del día con `__gte`/`__lt`, sin `__date` |
| `pedidos/views.py` | El panel conserva `registrar_metricas_diarias()` (D1), ahora con el día de Chile; F1 a F9 con `timezone.localdate()`/`localtime()` y rangos de mes; gráfico anual con 12 `Count` filtrados en un `aggregate` (D3), sin `TruncMonth` (import retirado); ingresos del mes con `__gte`/`__lt` |
| `pedidos/models.py:242` | `esta_vencida` con `timezone.localdate()` (F10, D5). Sin migración |
| `pedidos/management/commands/mantencion_diaria.py` | Nueva (D2): herramienta manual, un paso, métricas; inicio, fin y CPU en el registro |
| `pedidos/management/commands/limpiar_historial_bd.py` | Nueva (D4): ensayo por defecto; `--ejecutar` borra en `transaction.atomic()` y verifica una fila por día antes de confirmar |
| `pedidos/tests/test_fechas_locales.py` | Nueva: 25 pruebas. El panel queda fuera de la prueba de cero escrituras (D1) y tiene las suyas: una fila por día de Chile y la segunda visita no escribe |
| `pedidos/tests/test_regresiones.py`, `test_dinero.py` | Ver «Pruebas» |

Consultas: el gráfico anual pasó de una consulta agrupada con `TruncMonth` a una sola con 12 `Count` filtrados (sigue siendo 1). El panel sigue ejecutando las consultas de `registrar_metricas_diarias`: un `exists` en cada visita y, solo en la primera del día de Chile, el peso de la base, cuatro `count` y un `INSERT` [código; no medido con el script de consultas].

## Despliegue y resultado (2026-12-03)

Lo hizo el desarrollador; el agente no ejecutó nada en producción. Detalle y origen de cada dato en [evidencia-06-01](../../10_epicas/epica-06-mantencion-respaldos/evidencia-06-mantencion-respaldos/evidencia-06-01.md).

| Paso | Resultado | Origen |
| :--- | :-------- | :----- |
| Réplica: re-medición (ensayo) | 229 filas, 144 días de Chile, 85 sobrantes | consola |
| Réplica: respaldo previo | `replica_antes_06-01.sql`, 1.631.600 B, `5c3919a7bbfc…`, `VÁLIDO` 20 de 20, `CUMPLE D2` | consola |
| Réplica: limpieza real | Borradas 85, quedan 144; reconteo con sobrantes 0 | consola |
| Réplica: `mantencion_diaria` | Dos veces «ya existía la fila del día»; la rama «fila creada» no se ensayó ahí (la cubren las pruebas) | consola |
| Respaldo de producción (con `v14.5` activo) | `respaldo_03-12-2026_20-44-38.sql`, 1.635.979 B, `1e7eefdaf058…`, `VÁLIDO` 20 de 20, `CUMPLE D2`, código 0; rotación a las 20:44:39 en `server.log`; checkout hacia las 20:53 | consola |
| Servidor, antes del Reload | Diff de `requirements.txt`, migraciones y estáticos vacío; `migrate --plan` sin operaciones; `check --deploy` solo W005 y W021; sin `collectstatic` | consola |
| Reload | Un solo `Starting uWSGI`, a las **20:55:03** | consola |
| Diff de la etiqueta | 12 archivos, +937 −49: el código de la iteración más el hook de `.env`, `AGENTS.md` y dos archivos de la 14-07 (`75113ce`, `10f7717`), sin efecto en el servidor | consola |
| Producción: limpieza (ensayo) | 229 filas, 144 días, 85 sobrantes: igual a la réplica | consola |
| Producción: limpieza (real) | Borradas 85, quedan 144; reconteo 144 filas, 144 días, 0 sobrantes (~21:01) | consola |
| CPU de la consola | 0,53 s y 0,63 s (user+sys); `mantencion_diaria` 0,01 s | consola |
| Día 0 | Panel (2 veces), trabajo semanal, estadísticas de pedidos (gráfico con datos) y de pagos sin errores; «Nueva cotización» a las 21:06 mostró la fecha de hoy | **dicho** |
| Registro de errores (21:03:52) | 5 `nivel=ERROR` (`OSError: write error`, `root`), todos anteriores al Reload (el último, 15:01:02). La hora de `server.log` (21:03:52, Chile) coincidió con la de la consola de PythonAnywhere en UTC (00:03): Chile está en UTC−3 | consola |
| **Chequeo posterior (~21:34 de Chile; 00:34 UTC en la consola)** | `limpiar_historial_bd` (ensayo): **144 filas, 144 días de Chile, 0 sobrantes**; `grep -c nivel=ERROR`: **5**, igual que antes. Es posterior a todo el uso del navegador (el último, a las 21:06) | consola (agregado el mismo día) |

**Resultado:** correcto, sin retroceso. La limpieza dejó una fila por día de Chile y la regla de retroceso (5xx o conteo distinto del esperado) no se activó.

## Lo que no se hizo

- **Revisión de pantallas con Playwright:** no se hizo; no cambió ninguna plantilla ni estático, solo las cifras que calcula la vista. Las pantallas las revisó el desarrollador el día 0 (dicho).
- ~~**Re-medición en la réplica (paso 1):** no se corrió.~~ Hecha por el desarrollador antes del despliegue (tabla de arriba).
- Nada en producción por parte del agente.

## Avisos

1. **Inicio y fin de la orden van al registro, no a la tabla de eventos.** El encargo pedía «evento de inicio y fin», pero `RegistroEvento.TIPO_CHOICES` es un inventario cerrado y sumar un tipo es una migración de Clase 1 (comentario en `models.py`, RDA-008). Se dejó en `logging` (`pedidos.mantencion`) para no crear migración. **Por decidir (`PENDIENTE_DESARROLLADOR`):** si la 06-02 suma tipos de evento (migración) o se queda con el registro.
2. «Ingresos del mes» ahora tiene límite superior (`fecha__lt` fin de mes). Antes contaba también pagos con fecha futura [inferido: efecto en datos reales no medido].
3. **`sed` en `views.py`.** Usé `sed` para siete reemplazos de una línea, contra la regla 3 de «Scripts y comandos largos» de `AGENTS.md` (usar la herramienta de edición). Revisé el diff: solo cambian esas líneas. Queda como desviación de proceso, sin efecto en el resultado.
4. `estadisticas_bd` (`views.py:1436`) sigue escribiendo con GET hasta la 06-02; la prueba de cero escrituras la excluye a propósito, igual que al panel (D1). Con el chequeo corregido escribe como mucho una fila por día de Chile, igual que el panel.
5. **La hora de las visitas al panel frente al conteo.** El día 0 pedía contar las filas antes y después de abrir el panel dos veces. **Sigue sin constar la hora de las dos visitas al panel** [dicho, sin hora]; el conteo de hacia las 21:01 (144, tras la limpieza) es anterior o simultáneo a ellas, y no se sabe cuál. ~~No se puede afirmar con evidencia que la segunda visita no escribió.~~ **(Corregido el mismo día)** El chequeo de las ~21:34, posterior a todo el uso del navegador, dio 144 filas, 144 días y 0 sobrantes [consola]: tras las visitas del día 0 no hay filas duplicadas ni sobrantes en la tabla. Eso muestra que la tabla quedó con una fila por día de Chile, pero no distingue si la fila de hoy ya la dejó la limpieza o la escribió la primera visita [inferido]. Que la segunda visita no escriba lo respalda además la prueba automatizada del panel. El conteo del día siguiente (F3) sigue `PENDIENTE_DESARROLLADOR`.
6. **Registro de errores posterior al uso.** ~~El chequeo de las 21:03:52 es anterior al formulario de las 21:06 y a las pantallas del día 0; no consta un chequeo posterior.~~ **(Corregido el mismo día)** A las ~21:34 el `grep -c nivel=ERROR` dio **5**, igual que a las 21:03:52 [consola]: ningún `ERROR` nuevo después del uso del navegador, el último a las 21:06. La hora de `server.log` (21:03:52, Chile) coincidió con la consola de PythonAnywhere en UTC (00:03), por lo que Chile está en UTC−3 [consola].
7. **`despliegue.md`, sección 5, no tenía la fila de `v14.5-abono-edicion`** (el despliegue de la 14-06). ~~No se rellenó esa fila: no es de esta iteración y no hay datos a mano.~~ **(Corregido el mismo día)** Se agregó con lo que constan [evidencia-14-06](../../10_epicas/epica-14-mantenimiento/evidencia-14-mantenimiento/evidencia-14-06.md) y [bitacora-14-06-cierre](../epica-14-mantenimiento/bitacora-14-06-cierre.md) [documento]; lo que no consta figura como «No informado», y se quitó la nota que la reemplazaba en la fila de la 06-01.

## Pendiente

- `PENDIENTE_DESARROLLADOR`: **F3**, abrir el panel el **2026-12-04** y contar `HistorialBD`: se esperan **145 filas** [inferido: 144 más la del nuevo día de Chile; el chequeo de las ~21:34 confirmó las 144]. No bloquea el cierre.
- `PENDIENTE_DESARROLLADOR`: la hora de las dos visitas al panel del día 0 (no consta; no bloquea).
- `PENDIENTE_DESARROLLADOR`: fecha vigente de «Run until» de la web app en PythonAnywhere (2027-01-03 [dicho] frente a 2027-01-01 en `evidencia-05-06.md:23`; no consta cuál rige ni si se renovó).
- La 06-02 sigue pendiente (retira la escritura de `estadisticas_bd` y amplía `mantencion_diaria`). La Épica 06 **no se cierra**.

## Hallazgos de la auditoría

AUD-02-003 (incluye F10), AUD-01-006 y AUD-02-007 quedan **corregidos** el 2026-12-03, con la evidencia que cada uno tiene (ver la [auditoría](../../00_producto/auditoria-tecnica.md)).

- **Líneas movidas de AUD-02-003** [código; documento]: `fecha_hoy` estaba en `:932` y `:997` y la fecha sugerida en `:1093` (auditoría del 2026-11-28); en la redacción de esta iteración eran `:946`, `:1011` y `:1107`; en `v6.1-fechas-locales` están en `:947`, `:1012` y `:1108` (la fecha inicial de `CotizacionForm`, en `:941`). Los números `:942`, `:1007`, `:1103` y `:936` que la nota de la auditoría dio a mitad de la implementación quedaron obsoletos.
- **Qué se verificó en producción y qué no.** En producción se verificó la limpieza (una fila por día de Chile: 144 días, 0 sobrantes) [consola] y que «Nueva cotización» a las 21:06 mostró la fecha de hoy [dicho]. Chile estaba en UTC−3 ese día [consola: `server.log` 21:03:52 frente a 00:03 en la consola, en UTC], así que a las 21:06 ya era el día siguiente en UTC y esa comprobación cae en la franja en que el defecto aparecía (F6). El resto de F1 a F10 y el panel a esa hora se apoyan en las pruebas con hora fijada (592 `OK`); no hay otra medición en producción en esa franja. **Agregado el mismo día:** a las ~21:34 la tabla seguía en 144 filas, 144 días y 0 sobrantes, y el registro seguía con 5 `ERROR` [consola]; es posterior a todo el uso del navegador.
