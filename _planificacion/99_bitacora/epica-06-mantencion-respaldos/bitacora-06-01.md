# Bitácora · 06-01 Fechas locales y registro diario de métricas (implementación local)

- **Fecha:** 2026-12-03
- **Estado al cerrar esta bitácora:** En revisión · implementada en local; falta el despliegue. No se cierra ningún hallazgo.
- **Decisiones del desarrollador (2026-12-03, dichas por él):** D1, el panel conserva el registro diario de métricas (una fila por día de Chile; única excepción a la regla 5, RDA-009); D2 a D7 = A.

## Pruebas

| Momento | Resultado [consola] |
| :------ | :------------------ |
| Línea base | 567 pruebas, `OK (expected failures=2)` (R8 y R9), 710 s |
| Pruebas nuevas antes del arreglo | `test_fechas_locales.py`: 24 pruebas, 13 fallos y 7 errores; pasaban las 4 que fijan lo que no debe cambiar (dos días separados por la medianoche de Chile, julio en el gráfico con `TruncMonth` y las dos de D6) |
| Después | **Por correr** tras el ajuste de D1 (el panel conserva el registro): se esperan 592 pruebas, `OK`, sin fallos esperados (R8 y R9 sin `@expectedFailure`). La corrida anterior al ajuste dio 591 `OK` [consola] |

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

## Lo que no se hizo

- **Re-medición en la réplica (paso 1):** no se corrió. La orden `limpiar_historial_bd` sin `--ejecutar` es la medición (solo cuenta); queda en `evidencia-06-01.md`, paso 0, para el desarrollador.
- **Revisión de pantallas con Playwright:** no se hizo; no cambió ninguna plantilla ni estático, solo las cifras que calcula la vista. El día 0 de la evidencia revisa las pantallas.
- Nada en producción.

## Avisos

1. **Inicio y fin de la orden van al registro, no a la tabla de eventos.** El encargo pedía «evento de inicio y fin», pero `RegistroEvento.TIPO_CHOICES` es un inventario cerrado y sumar un tipo es una migración de Clase 1 (comentario en `models.py`, RDA-008). Se dejó en `logging` (`pedidos.mantencion`) para no crear migración. **Por decidir (`PENDIENTE_DESARROLLADOR`):** si la 06-02 suma tipos de evento (migración) o se queda con el registro.
2. «Ingresos del mes» ahora tiene límite superior (`fecha__lt` fin de mes). Antes contaba también pagos con fecha futura [inferido: efecto en datos reales no medido].
3. En `views.py` usé `sed` para siete reemplazos de una línea, contra la regla 3 de «Scripts y comandos largos» de `AGENTS.md` (usar la herramienta de edición). Revisé el diff: solo cambian esas líneas.
4. `estadisticas_bd` (`views.py:1436`) sigue escribiendo con GET hasta la 06-02; la prueba de cero escrituras la excluye a propósito, igual que al panel (D1).

## Pendiente

- Re-medición y ensayo de la limpieza en la réplica; despliegue y día 0 (evidencia).
- AUD-02-003, AUD-01-006 y AUD-02-007 se cierran al verificar en producción.
