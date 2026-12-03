# Bitácora · 06-01 Redacción (2026-12-03)

- **Fecha:** 2026-12-03
- **Alcance:** solo documentos de `_planificacion/`. Sin código, pruebas, migraciones, commit ni etiqueta. No se implementó nada.
- **Precondición:** `git log` muestra `7a13d4a` («Épica 6 - Iteración 06-00…»), que agrega la 06-05 a la definición de la Épica 06 [código: git].

## Qué se hizo

| Archivo | Cambio |
| :------ | :----- |
| `10_epicas/epica-06-mantencion-respaldos/iteracion-06-01-fechas-locales-y-metricas-diarias.md` | Nuevo: iteración redactada con D1 a D7 abiertas |
| `00_producto/registro-pendientes.md` | Fila 06-01 («Pendiente (redactada 2026-12-03; D1 a D7 abiertas)», estado anterior tachado) e historial |
| `99_bitacora/epica-06-mantencion-respaldos/bitacora-06-01-redaccion.md` | Nueva |

## Qué se verificó (grep del 2026-12-03)

- Día o mes en UTC en `pedidos/views.py`: `:85-86`, `:108`, `:576`, `:581-584`, `:615`, `:624`, `:792`, `:940`, `:946`, `:1011`, `:1107`, `:1787`, `:1792-1794` [código].
- `pedidos/models.py:242` usa `timezone.now().date()` (vencimiento de cotización): **no figuraba en AUD-02-003** [código].
- `TruncMonth` en `views.py:625`, import en `:8` [código].
- `registrar_metricas_diarias()` en GET: `views.py:83` (panel, la retira la 06-01) y `:1440` (`estadisticas_bd`, la retira la 06-02) [código; documento: P2 de la 04-01].
- R8 y R9 con `@expectedFailure` en `pedidos/tests/test_regresiones.py:264` y `:282`; fallos esperados vigentes R8, R9 y R15 (`:10`) [código].
- `HistorialBD`: `models.py:303-315`, `fecha_registro` con `auto_now_add` [código].
- `forms.py:219` ya usa `timezone.localdate()` [código].
- Solo existe la orden `purgar_registros` en `pedidos/management/commands/` [código].

## Qué no se pudo verificar

- **`pedidos/utils.py`:** el hook `bloquear_lectura_env.py` bloqueó su lectura (el archivo lee variables de entorno). No se intentó por otro camino. El comportamiento de `registrar_metricas_diarias` se tomó de AUD-01-006 y AUD-02-003 [documento].
- Versión en producción `v14.5-abono-edicion`: del registro, no verificada en el servidor.
- Las 187 filas en 121 días son del 2026-10-20: la iteración pide re-medir en la réplica.

## Hechos de producción recibidos [dicho, capturas del 2026-12-03, 18:08 UTC]

Tasks vacía y habilitada; CPU 3,54 s de 100 s; web app hasta el 2027-01-03; 1 tarea diaria por ser cuenta anterior al 2026-01-15; los 100 s no cubren la web app.

## Avisos

1. Web app: 2027-01-03 [dicho] frente a 2027-01-01 en `evidencia-05-06.md:23` [documento]. Registrado, no corregido.
2. Números de línea de AUD-02-003 desactualizados (`:932`, `:997`, `:1093` → `:946`, `:1011`, `:1107`).
3. El riesgo de orden (hueco de métricas entre la 06-01 y la 06-02) queda como D1; la recomendada (tarea mínima en la 06-01) adelanta la decisión de la hora UTC de la tarea, hoy pendiente para la 06-02.

## Pendiente

- D1 a D7 (`PENDIENTE_DESARROLLADOR`).
- No se propone RDA nueva: D1 = A encaja en RDA-009 (una sola orden). Si se eligiera D2 = B (dos órdenes), conviene revisar si contradice la RDA-009.
