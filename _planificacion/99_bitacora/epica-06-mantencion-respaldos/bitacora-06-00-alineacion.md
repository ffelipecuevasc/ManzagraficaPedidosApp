# Bitácora · 06-00 Alineación de la Épica 06 (2026-12-03)

- **Fecha:** 2026-12-03
- **Alcance:** solo documentos de `_planificacion/`. Sin código, pruebas, migraciones, commit ni etiqueta. No se empezó ninguna iteración de la Épica 06.
- **Origen:** decisiones del desarrollador del 2026-12-03 [dicho por el desarrollador].

## Qué cambió

| # | Cambio | Archivo | Origen |
| :- | :----- | :------ | :----- |
| 1 | 06-05 «Modo estricto de `sql_mode` (AUD-02-020)» agregada al alcance, a la tabla de iteraciones y a su sección de redacción (antes «por asignar», tachado); solo medición en la réplica con `STRICT_TRANS_TABLES`, sin cambiar producción (D4 de la 04-05). Orden y dependencias: `PENDIENTE_DESARROLLADOR` | `definicion-epica-06.md` | [dicho por el desarrollador] |
| 2 | «Última revisión» actualizada (la anterior, tachada); «Fuera de alcance» suma activar el modo estricto en producción; «Criterio de término» suma la medición registrada de la 06-05 | `definicion-epica-06.md` | [inferido] de la decisión 1 |
| 3 | Fila 06-05 en la sección 1 del registro, con «Depende de» `PENDIENTE_DESARROLLADOR` | `registro-pendientes.md` | [inferido]: el registro prevalece y no debía quedar sin la iteración |
| 4 | AUD-02-007 reconciliado: nota nueva y precisión en la columna de estado; alcance 1 de la definición precisado | `auditoria-tecnica.md`, `definicion-epica-06.md` | ver «Qué verifiqué» |
| 5 | Ubicación de `TruncMonth` en la sección 4 del registro: `:561`/`:7` tachado, ahora `:625`/`:8` | `registro-pendientes.md` | [verificado en código] |
| 6 | Entrada de cabecera del 2026-12-03 (05-06 `Terminada`): tachado «Épica 05 sigue `En curso`… siguiente iteración… 14-07»; reemplazo: la siguiente es la Épica 06, con la 06-01 | `registro-pendientes.md` | [verificado en documento]: cabecera del registro (Épica 05 `Terminada`; 14-07 `Terminada`, con salvedad) |
| 7 | Fila del historial (sección 5) | `registro-pendientes.md` | — |

## Qué verifiqué

- `pedidos/views.py:8` importa `TruncMonth`; `:624` filtra con `fecha_solicitud__year=hoy.year` y `:625` agrupa con `TruncMonth('fecha_solicitud')` [verificado en código, grep del 2026-12-03].
- AUD-02-007: producción tiene cargadas las tablas de zona horaria, 870 pedidos de 2026 y 0 con conversión nula (00-01, 2026-10-20); `__year` con valor exacto se traduce a rango de instantes y solo `TruncMonth` convierte en la base; severidad Baja por el desfase de un pedido entre julio y agosto [verificado en documento: `auditoria-tecnica.md`, mediciones del 2026-10-20; `AGENTS.md` 8.6].
- **Por qué la 06-01 lo conserva:** «no confirmado» se refería al riesgo de gráfico vacío; lo vigente es que `TruncMonth` contradice la regla 8.6 y agrupa por mes en UTC, lo que mueve pedidos entre meses [inferido de lo anterior]. Severidad y estado no se tocaron.
- Los archivos editados usan LF y UTF-8 sin BOM; se conservaron (0 retornos de carro antes y después).

## Restos revisados («sigue `En curso`», «siguiente iteración»)

- Corregido: línea 57 del registro (inequívoco).
- **Dudoso, sin tocar:** línea 56 del registro, entrada «(2026-12-01, 22:29) 05-06 sigue `En curso`», sin tachar ni marca de superada, aunque la 05-06 está `Terminada` desde el 2026-12-03 (línea 57). Es una entrada fechada, no un estado actual.
- Sin cambio: líneas 17 y 18 (ya marcadas «superada»), 759 y 760 (historial) y 704 (regla de la RDA-022).

## Qué quedó pendiente

- Orden de la 06-05 frente a la 06-01 a 06-04 y sus dependencias: `PENDIENTE_DESARROLLADOR`.
- Confirmar si la línea 56 del registro se marca como superada.
- Confirmar el criterio de término agregado para la 06-05 (redacción mía a partir de la decisión).
- No se ve necesidad de una RDA-026: la 06-05 solo mide y no cambia producción. Si después se decide activar el modo estricto en producción, eso sí ameritaría una RDA (propuesta, no escrita).
