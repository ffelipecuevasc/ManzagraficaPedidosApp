# Iteración 05-02 · Consultas por fila en plantillas

- **Épica:** 05 · Rendimiento del servidor
- **Estado:** ~~**Pendiente (redactada el 2026-12-01; decisiones D1 a D6 abiertas, `PENDIENTE_DESARROLLADOR`).** No se ejecuta hasta que el desarrollador resuelva las decisiones y lo indique.~~ ~~**En revisión (2026-12-01): ejecutada en local con D1 = C, D2 = A, D3 = C, D4 = A, D5 = A (dichas por el desarrollador); falta el día 0 ([evidencia-05-02](evidencia-05-rendimiento/evidencia-05-02.md)).**~~ **Terminada (2026-12-01) · verificada en producción:** `v5.2-consultas-por-fila` (`815a250`), Reload 14:11:37, 0 errores; réplica: estadísticas de pagos 104 → 6 consultas (146 → 43 ms) [consola]. Los 8 criterios cumplen, con salvedades («Editar pago» y D2 sin constancia en producción; detalle de pago 5 en fábrica y 6 en la réplica). Cierre: [bitacora-05-02-cierre](../../99_bitacora/epica-05-rendimiento/bitacora-05-02-cierre.md); [evidencia-05-02](evidencia-05-rendimiento/evidencia-05-02.md). Ejecución: [bitacora-05-02](../../99_bitacora/epica-05-rendimiento/bitacora-05-02.md). Análisis: [bitacora-05-02-analisis](../../99_bitacora/epica-05-rendimiento/bitacora-05-02-analisis.md).
- **Excepción explícita a RDA-007 (decisión del desarrollador, 2026-12-01):** este despliegue lleva **dos propósitos**: consultas por fila (AUD-01-008) y el redondeo de `porcentaje_pagado` (AUD-02-025, R15, que estaba asignado a la 07-02). **Retroceso todo-o-nada:** volver a `v5.1-arranque-medido` deshace los dos; no se puede revertir uno solo sin una iteración nueva.
- **Origen:** subfase 5.2 del plan y **AUD-01-008 (Alta)** [doc]. Por RDA-022, una Alta va en «la siguiente iteración que se ejecute»: la 05-02 lo es [doc].
- **Tipo:** corrección de rendimiento con prueba primero. **Cero cambios en las cifras que ve el usuario** ~~.~~ **en pantalla (saldos y pagado). Con D3 = C cambia una cifra que ninguna pantalla muestra: `porcentaje_pagado` da 1 punto más en los casos que el `float` truncaba mal (por ejemplo 29 en vez de 28).**
- **Depende de:** 05-00 Terminada (línea base de consultas) [doc]. Versión estable vigente: `v5.1-arranque-medido` [doc].
- **RDA relacionadas:** RDA-007 (un despliegue, un propósito), RDA-014 (05-04 y 05-05 no se reasignan; una iteración nueva sería la 05-07), RDA-021 (sin esperas: día 0 y retroceso), RDA-022 (gravedad: Alta aquí; Media y Baja a la Épica 14).
- **Hallazgos que toca:** AUD-01-008 (pasa a Resuelto si se cumplen los criterios) **y AUD-02-025 (D3 = C; sale de la 07-02)**. **No toca** AUD-05-036 (destino Épica 14; ver D2), ~~AUD-02-025 (07-02; ver D3),~~ AUD-05-011 (ya resuelto en la 14-01).
- **Cambio de esquema:** ninguno. Las anotaciones no crean columnas; `makemigrations --check --dry-run` lo confirma.
- **Respaldo previo, etiqueta y despliegue:** **sí, un despliegue pequeño** (cambia código de vistas y plantillas). ~~Etiqueta propuesta `v5.2-consultas-por-fila`: `PENDIENTE_DESARROLLADOR` (la elige el desarrollador).~~ **Etiqueta `v5.2-consultas-por-fila` sobre `815a250`, desplegada el 2026-12-01 con respaldo previo `VÁLIDO` 20 de 20 [consola].** **Retroceso a `v5.1-arranque-medido`.** Respaldo previo: según `despliegue.md` (no hay migración; lo decide el desarrollador).
- ~~**Archivos que tocará la ejecución (según D1 recomendada):** un módulo nuevo con la anotación reutilizable (D4), `pedidos/views.py` (`estadisticas_pagos` y `detalle_pedido`), `pedidos/templates/pedidos/estadisticas_pagos.html`, `pedidos/templates/pedidos/pedido_detail.html`, una prueba nueva en `pedidos/tests/` y `_planificacion/`. **Sin** `models.py` (las propiedades se quedan; ver «Conceptos»), `settings.py`, `requirements.txt`, migraciones, `index.js` ni `admin.py` (salvo D5).~~
- **Archivos que tocó la ejecución (2026-12-01):** `pedidos/consultas.py` (nuevo, `con_saldos`), `pedidos/views.py` (`detalle_pedido`, `ingresar_pago`, `editar_pago`, `detalle_pago`, `estadisticas_pagos`), las plantillas `estadisticas_pagos.html`, `pedido_detail.html`, `pago_detail.html` y `pago_form.html`, **`pedidos/models.py` solo en `porcentaje_pagado` (D3 = C)**, `pedidos/tests/test_consultas_por_fila.py` (nuevo), `test_dinero.py` (un caso), `test_regresiones.py` (R15) y `_planificacion/`. **Sin** `settings.py`, `requirements.txt`, migraciones, `index.js` ni `admin.py`.

## Objetivo

Que las pantallas que muestran saldos los lean de **una sola consulta** con anotaciones, en vez de una consulta por fila, y dejar esa anotación en un solo lugar para que la Épica 07 la mueva a `selectors` sin reescribirla.

## Problema, con la evidencia de la 05-00 y la lectura del código

**Qué hacen las propiedades [código, `pedidos/models.py:78-94`]:** `total_pagado_real` ejecuta un `aggregate(Sum('monto'))` **cada vez que se lee**; `saldo_pendiente` llama a `total_pagado_real` (una consulta); `porcentaje_pagado` también. Django no guarda el resultado: leer `saldo_pendiente` dos veces son dos consultas.

**Dónde se usan [código, búsqueda del 2026-12-01 fuera de `tests/` y `migrations/`]:**

| Lugar | Uso | Consultas que agrega | Crece con | Medido en la réplica (05-00) |
| :---- | :-- | :------------------- | :-------- | :--------------------------- |
| `estadisticas_pagos.html:233` y `:253` | `pedido.saldo_pendiente` dos veces por deudor | **2 por deudor** (1 si el cliente no tiene WhatsApp: `:253` está dentro de un `if`) | Deudores | **104 consultas con 49 deudores (6 + 2 × 49), 146 ms** [consola]. **Uso: 1 petición en la ventana de la 05-00** [doc, `linea-base-produccion.md`, sección 10] |
| `pedido_detail.html:273`, `:296`, `:302` | `saldo_pendiente` × 2 y `total_pagado_real` × 1 | 3 fijas | Nada (los pagos no la hacen crecer) | 9 sin ítems; +1 por ítem es AUD-05-036, no esto [consola] |
| `pago_detail.html:149`, `:151`, `:154` | `pago.pedido.saldo_pendiente` (`:149` y `:151` están en ramas `if`; se evalúan 2 veces) [inferido] | 2 fijas | Nada | 8 [consola] |
| `pago_form.html:47` y `views.py:1594` | `saldo_pendiente` del pedido preseleccionado | 1–2 fijas | Nada | 9 con pedido [consola] |
| `admin.py:17` | `list_display` con `saldo_pendiente` | 1 por fila del listado del admin | Filas | **Sin uso** (0 peticiones, 05-00) [doc] |
| `views.py:194` y `:196` | `actualizar_estado_pago_pedido` (escritura, dentro de `transaction.atomic`) | 1–2 por pago guardado | Nada | No medido; **no es lectura de plantilla** |
| `porcentaje_pagado` | **Ninguna pantalla ni vista**; solo `test_dinero.py` y R15 | 0 | — | — |

**Hipótesis del encargo, confirmadas [código + consola de la 05-00]:**

1. El N+1 real está en estadísticas de pagos (≈ 2 por deudor). **Confirmada.** Además, la vista **ya calcula** el saldo como anotación (`saldo_db`, `views.py:1711-1715`) y la usa para filtrar a los deudores; la plantilla la ignora y vuelve a preguntar por fila. La corrección es pequeña.
2. En el detalle de pedido las propiedades cuestan 3 consultas fijas y lo que crece es una por ítem (AUD-05-036). **Confirmada.**
3. `porcentaje_pagado` no se usa en ninguna pantalla. **Confirmada.**

## Conceptos clave

**Propiedad que consulta frente a anotación.** Una propiedad del modelo es Python: se ejecuta por cada objeto y, si dentro hace una consulta, son N consultas para N filas («N+1»). Una anotación es SQL: la base calcula el valor para todas las filas dentro de la misma consulta del listado.

```python
# Ejemplo (no es código del proyecto)
# N+1: una consulta por pedido al leer la propiedad en la plantilla
for p in Pedido.objects.all():
    p.saldo_pendiente

# 1 consulta: la base suma los pagos de cada pedido con GROUP BY
qs = Pedido.objects.annotate(
    pagado=Coalesce(Sum('pagos__monto'), Value(0), output_field=IntegerField()),
).annotate(saldo=F('valor_venta') - F('pagado'))
```

**Por qué `Coalesce`.** Un pedido sin pagos da `SUM = NULL` en SQL; `Coalesce(..., 0)` lo deja en 0, igual que la propiedad (`total if total is not None else 0`). Así la cifra en pantalla no cambia.

**La trampa de las dos sumas.** Si en la misma consulta se suma `pagos__monto` y además se une `items`, cada pago se repite una vez por ítem y la suma sale inflada. Por eso la anotación reutilizable **solo une pagos**; si alguien necesita ítems, usa `prefetch_related` o una subconsulta. Esto se deja escrito en el módulo para la Épica 07.

**Por qué las propiedades no se borran.** `actualizar_estado_pago_pedido` (`views.py:187-200`) las usa **para escribir**, dentro de `transaction.atomic`, justo después de guardar un pago: necesita leer la base en ese instante, no un valor anotado antes. Además, `test_dinero.py` y R15 las prueban. Se quedan como están.

**`assertNumQueries` y `CaptureQueriesContext`.** Son de Django (sin dependencias nuevas, regla 16). El primero falla si una vista no hace exactamente N consultas; el segundo las captura para contarlas o mostrarlas. Ya se usan en el proyecto (`test_eventos.py:67`, `test_admin_eventos.py:106`).

```python
# Ejemplo (no es código del proyecto): la prueba que demuestra que no crece
with CaptureQueriesContext(connection) as con_uno:
    self.client.get(url)               # 1 deudor
crear_deudores(4)
with self.assertNumQueries(len(con_uno)):
    self.client.get(url)               # 5 deudores: mismas consultas
```

## Decisiones resueltas (desarrollador, 2026-12-01, dichas)

| # | Decisión |
| :- | :------- |
| D1 | **C:** estadísticas de pagos, detalle de pedido, detalle de pago y formulario de pago (incluye `editar_pago`, que pinta el mismo `pago_form.html`) |
| D2 | **A:** AUD-05-036 sigue en la Épica 14; pruebas sin ítems |
| D3 | **C:** se corrige el redondeo de `porcentaje_pagado` con enteros (`pagado * 100 // valor`), **excepción explícita a RDA-007**, retroceso todo-o-nada; R15 pasa a verde |
| D4 | **A:** `con_saldos(queryset)` en `pedidos/consultas.py`, con `pagado_db` y `saldo_db` |
| D5 | **A:** admin fuera |
| D6 | Etiqueta propuesta `v5.2-consultas-por-fila` (`PENDIENTE_DESARROLLADOR`); retroceso `v5.1-arranque-medido` |

## ~~Decisiones pendientes del desarrollador (`PENDIENTE_DESARROLLADOR`)~~ (resueltas arriba; se conserva la tabla del análisis)

| # | Tema | Opciones | Recomendada |
| :- | :--- | :------- | :---------- |
| D1 | Alcance | **A.** Solo estadísticas de pagos. **B.** A + detalle de pedido (3 → 1 consulta de pagos; la vista más usada, 971 peticiones). **C.** B + detalle y formulario de pago | **B.** A cierra el N+1 real, pero en una pantalla con **1 petición** en la ventana de la 05-00; el detalle de pedido es una de las **tres vistas** del criterio de término de la épica y la única de las tres que esta iteración puede mejorar (el listado y el trabajo semanal no usan las propiedades). C agrega dos pantallas constantes y poco usadas (88 peticiones el formulario) por 1–2 consultas cada una |
| D2 | AUD-05-036 (`item.producto`, +1 por ítem) en el detalle de pedido | **A.** Se queda en la Épica 14 (decisión del 2026-11-30, «sin excepción»). **B.** Entra aquí por excepción explícita a RDA-022, como AUD-05-032 en la 05-01 | **A.** Fue decidido «sin excepción»; la prueba de la 05-02 se arma **sin ítems** para que su cifra no dependa de AUD-05-036. Se deja constancia de que tocan la misma vista |
| D3 | `porcentaje_pagado` | **A.** No se toca (sin uso; su redondeo es AUD-02-025, R15, en la 07-02). **B.** Se agrega a la anotación. **C.** Se corrige el redondeo aquí | **A.** Ninguna pantalla lo usa: anotarlo no ahorra consultas, y corregir el redondeo es otro propósito (RDA-007) asignado a la 07-02. El alcance 3 se corrige (aviso 1) |
| D4 | Dónde vive la anotación reutilizable | **A.** Función `con_saldos(queryset)` ~~en un módulo nuevo (por ejemplo `pedidos/consultas.py`)~~ en `pedidos/consultas.py` **(2026-12-07, limpieza documental: el módulo ya existe y define `con_saldos` con `pagado_db` y `saldo_db`; verificado en `df3fa5f`)**. **B.** Método de un `QuerySet` propio en `models.py` (`Pedido.objects.con_saldos()`). **C.** Se deja dentro de `estadisticas_pagos` | **A.** No cambia el gestor del modelo ni `models.py` (que la 07-03 dividirá); la 07-02 la mueve a `selectors` tal cual. Nombres: los que ya usa la vista, `pagado_db` y `saldo_db`, para no tocar los `aggregate` de los KPI |
| D5 | Admin (`admin.py:17`) | **A.** Fuera (sin uso medido). **B.** `get_queryset` con la anotación | **A.** 0 peticiones en la ventana de la 05-00; queda anotado |
| D6 | Etiqueta | `v5.2-consultas-por-fila` u otra | La que elija el desarrollador |

## Pasos de ejecución (en orden; suponen D1 = B, D2 = A, D3 = A, D4 = A, D5 = A)

1. **Leer** registro, esta iteración, RDA citadas, `DESIGN.md` (se tocan plantillas, aunque sin cambio visual) y las bitácoras de la 05-00. *Por qué:* `AGENTS.md`, sección 3.
2. **Medir «antes» en fábrica** con `scripts/diagnostico/consultas_por_pagina.py` (el mismo de la 05-00) y anotar las cifras de estadísticas de pagos (con 1 y con N deudores) y del detalle de pedido (0 ítems, 0 y N pagos). *Por qué:* regla 8.12, mismo método que la línea base.
3. **Prueba primero** (archivo nuevo, por ejemplo `pedidos/tests/test_consultas_por_fila.py`), que **falla hoy**:
   - Estadísticas: el número de consultas con 1 deudor es **igual** al de 5 deudores (hoy difiere en 8).
   - Detalle de pedido sin ítems: `assertNumQueries(N_despues)` con 0 y con 3 pagos (hoy 9; el número exacto se fija tras el paso 5 y se escribe en la bitácora).
   - **Misma cifra:** el saldo que muestra cada pantalla (texto `$15.000` con `intcomma`) es igual a `valor_venta − suma de pagos`, incluido un pedido sin pagos (0 por `Coalesce`) y uno con pago de más (saldo negativo). Esta parte pasa antes y después.
   *Por qué:* regla 8.15; la prueba de cifra protege que «los saldos no cambian».
4. **Anotación reutilizable** (`con_saldos`, D4) con `Coalesce(Sum('pagos__monto'), Value(0), output_field=IntegerField())` y `F('valor_venta') - F('pagado_db')`, con un comentario sobre la trampa de las dos sumas. `estadisticas_pagos` la usa en lugar de su «query maestra» (mismo SQL).
5. **Plantillas:** `estadisticas_pagos.html:233` y `:253` leen `pedido.saldo_db`; `detalle_pedido` obtiene el pedido con `get_object_or_404(con_saldos(Pedido.objects.all()), pk=pk)` y `pedido_detail.html:273`, `:296` y `:302` leen `pagado_db` y `saldo_db`. Ningún cambio visual.
6. **Medir «después»** con el mismo script y anotar la tabla antes/después. *Por qué:* regla 8.12.
7. **Verificación** (`AGENTS.md`, sección 10, paso 5): `python manage.py test pedidos`, `check`, `makemigrations --check --dry-run`; revisión de las dos pantallas con Playwright MCP en 8001 (360 × 800 y 1280 × 800, claro y oscuro) si está disponible; la cifra en datos reales la revisa el desarrollador en la réplica.
8. **Pedir al desarrollador el modo réplica** del script (comando exacto en la bitácora), para la cifra con 49 deudores «después».
9. **Evidencia de producción** (`evidencia-05-rendimiento/evidencia-05-02.md`): respaldo si lo decide, etiqueta, checkout, **un** Reload, `server.log` y `error.log` sin errores nuevos, y que estadísticas de pagos y un detalle de pedido abren con las mismas cifras que antes del despliegue (dicho por el desarrollador, sin copiar montos).
10. **Bitácora, registro y auditoría:** AUD-01-008 a Resuelto con la tabla; notas en la épica.

## Qué se aprende

- A reconocer un N+1 escondido en una propiedad que «parece un campo».
- A mover un cálculo a la base sin cambiar el resultado, y a probarlo con la cifra y con el número de consultas.
- A no unir dos relaciones con `Sum` en la misma consulta.
- A dejar la consulta en un lugar reutilizable antes de una refactorización (Épica 07).

## Criterios de cierre (medibles)

| # | Criterio |
| :- | :------- |
| 1 | Estadísticas de pagos: número de consultas **constante** respecto del número de deudores (prueba con 1 y 5); en la réplica, de 104 a una cifra fija ≈ 6 [inferido hasta medir] |
| 2 | Detalle de pedido sin ítems: de 9 a la cifra fija medida (~~esperado 7 [inferido]~~ **medido 6**), igual con 0 y 3 pagos ~~(si D1 = B)~~. **Con D1 = C, además:** detalle de pago de 8 a 5 y formulario con pedido de 9 a 7, fijos |
| 3 | Las pruebas del paso 3 de consultas fallan antes y pasan después; la de cifra pasa antes y después; `python manage.py test pedidos` en verde salvo R8, R9 ~~y R15~~ (fallas esperadas: **2**; **R15 pasa a verde por D3 = C**) |
| 3b | **(D3 = C)** `porcentaje_pagado` con enteros: R15 en verde sin `@expectedFailure`; en `test_matriz_de_saldos` cambia **solo** el caso «error de float al truncar» (28 → 29); valor 0 sigue en 100 y el pago de más en 120. `models.py` cambia **solo** en `porcentaje_pagado` |
| 4 | Tabla antes/después en la bitácora (fábrica y réplica), con el mismo script de la 05-00 |
| 5 | `check` sin errores; `makemigrations --check --dry-run` sin cambios; sin cambios en ~~`models.py`,~~ `settings.py`, `requirements.txt` ni migraciones (`git diff --stat`); **`models.py` solo en `porcentaje_pagado`** |
| 6 | Revisión de pantallas registrada (Playwright o manual del desarrollador): mismas cifras, sin cambio visual |
| 7 | Día 0 [consola]: un Reload, un `Starting uWSGI`, sin errores nuevos; las dos pantallas abren |
| 8 | AUD-01-008 Resuelto con nota; alcance 3 de la épica corregido; registro alineado |

## Regresiones

- ~~**Ninguna regresión de `test_regresiones.py` pasa a verde.** R15 (`porcentaje_pagado`) sigue en fallo esperado: la corrige la 07-02 (D3).~~ **R15 pasa a verde (D3 = C, 2026-12-01):** se quita `@expectedFailure` y su comentario «06-05» se corrige (es la 07-02, que ya no la recibe). Fallas esperadas: de 3 a 2 (R8 y R9).
- Vigilar: `test_dinero.py` (las propiedades no cambian); que los KPI de estadísticas den lo mismo (usan la misma anotación); que el orden de deudores (`fecha_entrega`) no cambie.

## Riesgos

- **Suma inflada** si alguien agrega una unión a `items` a la misma consulta (ver «Conceptos»).
- **El detalle de pedido sigue creciendo por ítem** hasta que la Épica 14 cierre AUD-05-036 (D2 = A). Con 4 ítems como máximo en la réplica, el costo es bajo [consola, 05-00].
- **`GROUP BY` en MySQL:** la anotación agrupa por todas las columnas del pedido y de `cliente` (`select_related`). La 05-00 ya la ejecutaba así en los KPI, sin error [consola].

## Reversión

Retroceso a `v5.1-arranque-medido` y un Reload (`retroceso.md`, caso 1). Sin migraciones ni datos que revertir: solo cambia cómo se lee. **Todo-o-nada (D3 = C):** el retroceso deshace también la corrección de `porcentaje_pagado`; como ninguna pantalla lo muestra, el usuario no nota esa parte.

## Qué NO incluye

- AUD-05-036 (`item.producto`; Épica 14, D2), el redondeo de `porcentaje_pagado` (AUD-02-025, 07-02, D3), la escala del selector de pago (observación de la 05-00).
- La fecha «hoy» de `estadisticas_pagos` (`views.py:1770`, `timezone.now().date()`, contra la regla 8.6): es tema de fechas (06-01, AUD-02-003); se anota, no se corrige (aviso 6).
- Índices (05-03), refactorización a `selectors` (07-02), cualquier cambio de la Épica 14.
