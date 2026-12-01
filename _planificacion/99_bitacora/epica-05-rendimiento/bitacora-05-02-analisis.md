# Bitácora 05-02 · Análisis previo: consultas por fila en plantillas

- **Fecha:** 2026-12-01 (hora de Chile)
- **Agente:** Claude Code (Opus 5.5)
- **Estado:** análisis y redacción, **solo documentos**. Sin código, pruebas, migraciones, commit, etiqueta ni despliegue. No se consultó producción ni la réplica; no se leyó ningún respaldo ni `.env`.
- **Rótulos:** **[doc]** escrito en un documento del repositorio; **[consola]** cifra que el desarrollador o el script de la 05-00 entregaron (el agente no la volvió a medir); **[código]** leído hoy por el agente; **[inferido]** conclusión del agente, no comprobada.
- **Privacidad:** solo conteos y tiempos; sin datos de clientes.
- **Resultado:** [iteracion-05-02](../../10_epicas/epica-05-rendimiento/iteracion-05-02-consultas-por-fila-en-plantillas.md) redactada, **Pendiente**, con D1 a D6 abiertas.

## 1. Qué se leyó y qué no

**Leído:** `AGENTS.md` (reglas 8.12, 8.15, 16; sección 6); `definicion-epica-05.md` completa (alcance 3 y nota del 2026-11-28); `iteracion-05-01` (formato); `bitacora-05-00-replica.md` y `bitacora-05-00-fabrica.md` (tablas de consultas, por búsqueda de filas); `linea-base-produccion.md`, sección 10 (peticiones por ruta); `auditoria-tecnica.md`: filas AUD-01-008, AUD-05-011, AUD-05-036, AUD-02-025, AUD-02-003 y la nota de la 05-00 sobre AUD-01-008; `registro-pendientes.md` (iteración activa, próximo hito, secciones 1, 3 y 5 por búsqueda); `decisiones.md`: RDA-007 completa, RDA-022 completa, RDA-014 y RDA-021 por su título y por la tabla de renumeración (`06-05 → 07-02`, línea 205); `definicion-epica-07.md` (alcance 2, 07-02). Código: `pedidos/models.py:60-94`, `views.py` (`actualizar_estado_pago_pedido`, `detalle_pedido`, `ingresar_pago`, `detalle_pago`, `estadisticas_pagos`), las cuatro plantillas, `admin.py:17`, `test_regresiones.py` (R8, R9, R15) y `test_dinero.py:93-125`.

**No leído o no visto:**

- `iteracion-05-00` y `evidencia-05-00` completas: se usaron a través de las bitácoras de fábrica y réplica y de la nota de AUD-01-008, que las resumen.
- El texto completo de RDA-014 y RDA-021 (solo título y referencias).
- `scripts/diagnostico/consultas_por_pagina.py`: no se abrió; la iteración lo reutiliza tal cual se describe en la 05-00.
- `DESIGN.md`: no aplica al análisis (sin cambio visual); la ejecución lo lee.
- No se ejecutó ninguna prueba ni medición: todas las cifras son de la 05-00.

## 2. Verificación en el código [código, 2026-12-01]

Búsqueda de `total_pagado_real`, `saldo_pendiente` y `porcentaje_pagado` fuera de `tests/` y `migrations/`:

| Archivo | Líneas | Uso |
| :------ | :----- | :-- |
| `models.py` | 79, 85, 91 | Definición; cada lectura es un `aggregate` |
| `views.py` | 194, 196 | `actualizar_estado_pago_pedido` (escritura, en `atomic`) |
| `views.py` | 1594 | Monto sugerido del formulario de pago |
| `estadisticas_pagos.html` | 233, 253 | Saldo por deudor (253 solo con WhatsApp) |
| `pedido_detail.html` | 273, 296, 302 | Saldo × 2, pagado × 1 |
| `pago_detail.html` | 149, 151, 154 | Saldo del pedido del pago |
| `pago_form.html` | 47 | Saldo del pedido preseleccionado |
| `admin.py` | 17 | `list_display` |

`porcentaje_pagado`: **sin uso** fuera de pruebas.

Hallazgo adicional: `estadisticas_pagos` **ya anota** `pagado_db` y `saldo_db` (`views.py:1711-1715`) y filtra a los deudores con ellos (`:1765-1768`); la plantilla no los usa y vuelve a consultar. [código]

## 3. Hipótesis del encargo

| Hipótesis | Resultado | Fuente |
| :-------- | :-------- | :----- |
| N+1 real en estadísticas de pagos, ≈ 2 por deudor (104 con 49, 146 ms) | **Confirmada**; en fábrica +2 con WhatsApp y +1 sin él | [consola] réplica y fábrica 05-00; [código] |
| Detalle de pedido: 3 fijas por propiedades; crece 1 por ítem (AUD-05-036) | **Confirmada** (9 sin ítems; «N pagos y 0 ítems» constante) | [consola] fábrica; [código] |
| `porcentaje_pagado` no se usa en ninguna pantalla | **Confirmada** | [código] |

**Dato que cambia el peso del problema [doc]:** estadísticas de pagos tuvo **1 petición** en la ventana de la 05-00 (2026-10-28 a 2026-11-30); el detalle de pedido, **971**. El N+1 está en la pantalla menos usada; la ganancia que se nota en producción está en el detalle (3 → 1 consulta de pagos) [inferido].

## 4. Avisos (contradicciones detectadas)

1. **Alcance 3 frente al código.** El alcance dice «pasar `total_pagado_real`, `saldo_pendiente` y `porcentaje_pagado` a anotaciones donde se usen». `porcentaje_pagado` no se usa en ninguna parte; el listado y el trabajo semanal (dos de las tres vistas del criterio de término) no usan ninguna. La nota del 2026-11-28 ya lo advertía y pedía corregir el alcance «al redactar la 05-02». **Propuesta de texto** (se aplica cuando el desarrollador resuelva D1 y D3): «Consultas por fila (05-02): leer el saldo y el total pagado con una anotación reutilizable en estadísticas de pagos [y el detalle de pedido, según D1]…; `porcentaje_pagado` no entra (sin uso; su redondeo es AUD-02-025, 07-02)». Hoy solo se deja una nota en la definición.
2. **AUD-05-036 frente al detalle de pedido.** Si D1 = B, la 05-02 cambia la consulta del pedido en `detalle_pedido` y su plantilla, pero deja el +1 por ítem a la Épica 14 («sin excepción», 2026-11-30). No es un error, pero son dos despliegues sobre la misma vista. Recomendación: respetar la decisión (D2 = A) y probar sin ítems.
3. **La nota de la épica ata el redondeo de `porcentaje_pagado` a la «06-05».** Tras RDA-014, la antigua 06-05 es la **07-02** (`decisiones.md:205`; `definicion-epica-07.md`, alcance 2; `registro-pendientes.md:368`). Siguen diciendo «06-05»: la nota del 2026-11-28 de `definicion-epica-05.md`, la fila AUD-02-025 de `auditoria-tecnica.md` (columna de acción) y el comentario de R15 en `pedidos/tests/test_regresiones.py:390`. Los documentos se corrigen con tachado en esta entrega (solo la épica 05); **el comentario de R15 es código de pruebas**: se corrige en la 07-02, que quita las marcas de R15, o en la 05-02 si el desarrollador lo pide (fuera de «solo documentos»).
4. **R15 sigue siendo fallo esperado.** La 05-02 no la pone en verde (D3 = A). Si se eligiera D3 = C, R15 pasaría a verde aquí y habría que quitar `@expectedFailure`, lo que mezcla el propósito (RDA-007).
5. **AUD-05-011 y su destino.** La fila de la auditoría tacha «la 05-02 es candidata» y queda **resuelto en la 14-01** (2026-11-18). No entra en la 05-02. La escala del selector (1.049 opciones, 110 ms) es solo una observación de la 05-00. Sin contradicción vigente; se cita para que nadie lo reabra aquí.
6. **RDA-022.** AUD-01-008 es **Alta**: por RDA-022 va en la siguiente iteración que se ejecute, y la 05-02 lo es. AUD-05-036 es **Baja**: va a la Épica 14. Sumar AUD-05-036 aquí exige una excepción explícita, como la de AUD-05-032 en la 05-01. Además: `estadisticas_pagos` calcula `hoy = timezone.now().date()` (`views.py:1770`), contra la regla 8.6; AUD-02-003 (Alta, 06-01) cubre «hoy» en el panel y el trabajo semanal y el «inicio de mes» de las estadísticas, pero **no nombra esta línea** [código/doc]. Se propone agregarla como nota a AUD-02-003 (sección 4 del registro); no entra en la 05-02.
7. **R8 y R9 dicen «06-01»** (`test_regresiones.py:262` y `:280`): la 06-01 sigue existiendo en la Épica 06 con ese tema [doc]; sin contradicción.

## 5. Decisiones abiertas (resumen; detalle en la iteración)

| # | Tema | Recomendada |
| :- | :--- | :---------- |
| D1 | Alcance | B: estadísticas + detalle de pedido |
| D2 | AUD-05-036 | A: sigue en la Épica 14 |
| D3 | `porcentaje_pagado` | A: no se toca |
| D4 | Dónde vive la anotación | A: función `con_saldos` en un módulo nuevo; nombres `pagado_db` y `saldo_db` |
| D5 | Admin | A: fuera |
| D6 | Etiqueta | `v5.2-consultas-por-fila` (`PENDIENTE_DESARROLLADOR`) |

## 6. Comando que se pedirá al desarrollador (en la ejecución, no ahora)

El modo réplica del script de la 05-00, igual que el 2026-11-30, antes y después del cambio, contra la réplica en Docker (puerto 8000 no se usa; el script usa el cliente de pruebas). El agente no lo corre: la réplica tiene datos reales.

## 7. Archivos tocados en este análisis

- `_planificacion/10_epicas/epica-05-rendimiento/iteracion-05-02-consultas-por-fila-en-plantillas.md` (nuevo).
- `_planificacion/99_bitacora/epica-05-rendimiento/bitacora-05-02-analisis.md` (nuevo).
- `_planificacion/10_epicas/epica-05-rendimiento/definicion-epica-05.md` (nota y tabla).
- `_planificacion/00_producto/registro-pendientes.md` (iteración, próximo hito, decisiones D1 a D6, propuesta del aviso 6, historial).
- `_planificacion/00_producto/auditoria-tecnica.md` (nota en AUD-01-008).
