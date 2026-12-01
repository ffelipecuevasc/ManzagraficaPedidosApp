# Bitácora 05-02 · Cierre: día 0 y evidencia

- **Fecha:** 2026-12-01 (hora de Chile salvo UTC)
- **Agente:** Claude Code (Opus 5.5)
- **Estado final:** **05-02 Terminada · verificada en producción** (`v5.2-consultas-por-fila`, `815a250`).
- **Tipo:** solo documentos. Sin código, pruebas, configuración, commit ni etiqueta. El agente no vio producción ni la réplica: las cifras son del desarrollador.
- **Rótulos:** [consola] salida entregada por el desarrollador; [dicho] afirmación del desarrollador sin salida; [inferido] conclusión del agente.
- **Bitácoras anteriores, sin editar:** [análisis](bitacora-05-02-analisis.md) y [ejecución local](bitacora-05-02.md). Lo que esta reemplaza: el «`PENDIENTE`» de la réplica (sección 3 de la ejecución) y la revisión visual que quedó para el desarrollador (sección 4).

## 1. Consultas antes y después

| Pantalla | Fábrica antes → después [consola local, agente] | Réplica antes → después [consola] |
| :------- | :----------------------------------------------- | :-------------------------------- |
| Estadísticas de pagos | 14 → 30 (crecía) → **6 fijo** | **104 / 146 ms → 6 / 43 ms** (49 deudores) |
| Detalle de pedido (sin ítems / con ítems) | 9 → **6**; con N ítems 19 → 16 (sigue +1 por ítem) | **9 / 10 / 13 → 6 / 7 / 10** |
| Detalle de pago | 8 → **5** | **8 → 6** |
| Formulario de pago con pedido | 9 → **7** | **9 → 7** |
| Panel, listado, trabajo semanal, selector general | sin cambio | sin cambio |

Archivos: [fábrica antes](consultas-fabrica-05-02-antes.txt), [fábrica después](consultas-fabrica-05-02-despues.txt), [réplica](consultas-replica-05-02.txt) (lo versiona el desarrollador).

**Por qué el detalle de pedido baja exactamente 3 en la réplica y sigue creciendo:** las 3 lecturas de propiedades (`saldo_pendiente` dos veces y `total_pagado_real` una) ahora vienen en la consulta del pedido; lo que crece es el +1 por ítem de AUD-05-036, que no se tocó (D2 = A) [inferido, coherente con fábrica].

## 2. Discrepancia: detalle de pago 5 en fábrica y 6 en la réplica

Fábrica dio 5 y la réplica 6 [consola]. Causa no comprobada. Hipótesis [inferido]: en la réplica el pedido de muestra tiene un dato que hace que la plantilla lea otra relación (por ejemplo, quién registró el pago), que la fábrica deja vacía. No cambia el resultado: ambas son fijas y menores que 8. La prueba `assertNumQueries(5)` es de fábrica. Se anota, no se corrige.

## 3. Excepción explícita a RDA-007

El despliegue llevó **dos propósitos** por decisión del desarrollador (D3 = C, 2026-12-01): consultas por fila (AUD-01-008) y redondeo de `porcentaje_pagado` (AUD-02-025, R15, que estaba en la 07-02). **El retroceso es todo-o-nada:** volver a `v5.1-arranque-medido` deshace ambos. No fue necesario. Riesgo materializado: ninguno [consola: 0 errores].

## 4. Día 0 [consola salvo que se indique]

- Respaldo previo `VÁLIDO` 20 de 20 antes del checkout; `CUMPLE D2` **no consta**.
- `git describe` v5.1 → v5.2; árbol limpio; diff sin `requirements.txt`, migraciones ni estáticos; `migrate --plan` sin operaciones; `check --deploy` solo W005 y W021.
- Un `Starting uWSGI` a las 14:11:37; `aplicacion_lista=0.60s`, `ready_in=2s`. Frente a 0,33 s de la 05-01 con el mismo `ready_in`: ruido de arranque [inferido]; dos datos no hacen tendencia.
- Errores: 0 y 0 en los dos conteos; `error.log` sin entradas tras el Reload.
- Pantallas: las cuatro sin 500 y con las mismas cifras anotadas antes [dicho].

## 5. Criterios de la iteración

| # | Criterio | Evidencia | Cumple |
| :- | :------- | :-------- | :----- |
| 1 | Estadísticas constante; réplica a cifra fija | Prueba 1 vs 5 deudores; réplica 104 → 6 [consola] | Sí |
| 2 | Detalle de pedido, de pago y formulario fijos y menores | Fábrica 6 / 5 / 7; réplica 6 / 6 / 7 [consola] | Sí (nota de la sección 2) |
| 3 | Prueba primero; suite con 2 fallas esperadas | Fallas antes (bitácora de ejecución); 538 `OK (expected failures=2)` del desarrollador [consola] | Sí |
| 3b | `porcentaje_pagado` con enteros; R15 verde | R15 sin `@expectedFailure`; matriz con un solo caso cambiado [consola local] | Sí |
| 4 | Tabla antes/después fábrica y réplica | Sección 1 | Sí |
| 5 | `check`, `makemigrations`, sin `settings.py`, `requirements.txt` ni migraciones | [consola] local y diff de la etiqueta | Sí |
| 6 | Revisión de pantallas | Réplica, escritorio y 360 px, sin cambio visual [dicho] | Sí, con salvedad |
| 7 | Día 0 | Sección 4 | Sí |
| 8 | AUD-01-008 resuelto; alcance 3 y registro alineados | Este cierre | Sí |

## 6. Salvedades

- **«Editar pago» no consta** ni en producción ni en la réplica [dicho: no se informó]. Es la quinta vista tocada (aviso 5 de la ejecución); la cubre la suite (`OK`), no una revisión en pantalla.
- **D2 sin constancia en producción:** no hay una lectura que muestre que el +1 por ítem siga allí; se sabe por código y por la réplica (6 / 7 / 10). AUD-05-036 sigue Abierto, Épica 14.
- **`CUMPLE D2` del respaldo: no consta.**
- **Discrepancia del detalle de pago** (sección 2).

## 7. Estados que cambian

- 05-02 → **Terminada**. AUD-01-008 y AUD-02-025 → **Resuelto**. R15 verde (`pruebas.md`, `definicion-epica-02.md`). AUD-05-036 sin cambio.
- Retroceso siguiente: **`v5.2-consultas-por-fila`**. Próximo hito: 05-03 con análisis previo, solo cuando el desarrollador lo indique.
