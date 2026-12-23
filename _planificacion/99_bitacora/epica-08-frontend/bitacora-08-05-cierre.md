# Bitácora 08-05 · Compilación local de Tailwind con pnpm (cierre de la parte A)

- **Fecha:** 2026-12-22
- **Agente:** Claude Code (Sonnet 5.6)
- **Iteración:** [08-05 · Compilación local de Tailwind con pnpm](../../10_epicas/epica-08-frontend/iteracion-08-05-compilacion-local-de-tailwind-con-pnpm.md) · [redacción](bitacora-08-05-redaccion.md) · [ejecución](bitacora-08-05-ejecucion.md) · [evidencia 08-05](../../10_epicas/epica-08-frontend/evidencia-08-frontend/evidencia-08-05.md)
- **Estado final:** **parte A verificada en producción; iteración `En curso`** porque la parte B está pendiente. Cierre solo de documentos.
- **Marcas:** [consola] salida pegada o transcrita por el desarrollador; [captura] lo vio en su navegador; [dicho] lo afirmó él; [verificado] lo comprobé yo en local, con `git` y búsquedas de solo lectura; [derivado] cálculo sobre lo anterior; [inferido] deducción. **El agente no vio producción ni las capturas.**

## Resumen

El desarrollador desplegó la parte A como `v8.4-tailwind-local` (etiqueta anotada con objeto `70c76ab` sobre `f612214`, partida `v8.3-plantillas-carpetas`), sin migraciones ni `pip` y con `collectstatic` antes del Reload. Hubo un solo `Starting uWSGI` (22:50:47, hora de Chile), `aplicacion_lista` 0,52 s, `nivel=ERROR` 9 antes y 9 después, las pantallas se ven como antes (también en el teléfono) y «Nuevo pedido» ya no pide el CDN de Tailwind. P1 a P7 quedan conformes. Este cierre no toca código, pruebas, plantillas, documentos protegidos ni configuración.

## P1 a P7 frente a los criterios

| Pregunta | Resultado | Criterio |
| :------- | :-------- | :------- |
| P1 · antes y ventana | Árbol limpio, `v8.3`, variable de producción activa; un solo `Starting uWSGI` [consola] | Conforme |
| P2 · `collectstatic` y disco | 1 copiado, 133 sin cambios, 134 procesados; `staticfiles/` de 1,9M a 3,9M [consola] | Conforme; disco sobre lo estimado |
| P3 · pantallas | Sin diferencias ni errores, en claro, oscuro y teléfono [dicho] | Conforme |
| P4 · red de «Nuevo pedido» | 16 peticiones de red, sin CDN de Tailwind, huella en `index.css` e `index.js` [captura] | Conforme |
| P5 · huella y cabeceras | `tailwind.1e1745f07f60.css` 200, con gzip; sin `Cache-Control`, `Expires` ni `ETag` [consola] | Conforme (la huella) |
| P6 · registros | `nivel=ERROR` 9 y 9; 0 `Traceback`, errores de plantilla o de manifiesto [consola] | Conforme; `ready_in` sin leer |
| P7 · cookies | Solo `csrftoken` y `sessionid` [captura] | Sin `_ga`; no se informó si se borraron antes |

## Comparación con la línea base de la 08-01

La línea base fue **local**: solo se comparan la cantidad de peticiones y la parte de Tailwind (cifras comprobadas en las tablas B y C de la [bitácora de la 08-01](bitacora-08-01-ejecucion.md) [verificado]; 1 kB = 1.000 bytes).

| «Nuevo pedido» | 08-01 (local) | `v8.4` (producción, una muestra) | Cambio [derivado] |
| :------------- | :--: | :--: | :--: |
| Peticiones | 17 | 16 | −1 (salen la redirección y el compilador; entra `tailwind.css`) |
| Tailwind transferido | 146,5 kB | 14,0 kB | −90 % |
| Tailwind sin comprimir | 510,0 kB | 85,7 kB | −83 % |

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `_planificacion/10_epicas/epica-08-frontend/evidencia-08-frontend/evidencia-08-05.md` | Nuevo: P1 a P7 |
| `_planificacion/99_bitacora/epica-08-frontend/bitacora-08-05-cierre.md` | Nuevo (esta bitácora) |
| `_planificacion/10_epicas/epica-08-frontend/iteracion-08-05-compilacion-local-de-tailwind-con-pnpm.md` | `En curso`; criterios de la parte A marcados; resultado del día 0 |
| `docs/operacion/despliegue.md` | 3.28: estado y apartado D; fila nueva en la sección 5 |
| `docs/operacion/arranque-en-frio.md` | 2.9: columna de la `v8.4` |
| `_planificacion/00_producto/registro-pendientes.md` | Sección 0, fila de la 08-05, nota en la fila de `aplicacion_lista` e historial |
| `_planificacion/00_producto/auditoria-tecnica.md` | Seguimiento de AUD-05-020, sin cerrarla |

## Verificación

- **Comprobado por mí, solo lectura [verificado]:** `git cat-file -t` → `tag`; `git rev-parse` → objeto `70c76ab…` y commit `f612214…`; 10 commits desde `v8.3-plantillas-carpetas`; fuera de `_planificacion/` y `docs/`, 19 archivos (+1491 −43); en `static/` solo `tailwind.css`; `requirements.txt` y `pedidos/migrations` sin diferencias; la etiqueta (22:33:27) es anterior al inicio del despliegue.
- **Pruebas:** no se corrieron en este cierre (solo documentos). La última suite, en el paso 21: 1.253 pruebas `OK`, 2 omitidas.
- **Revisión de pantallas:** la de producción la hizo el desarrollador (P3).

## Migraciones

Ninguna.

## Criterios de aceptación

- [x] Los diez de la parte A (con las notas puestas en la iteración).
- [ ] Parte B: los tres pendientes.

## Decisiones tomadas

- La iteración queda `En curso` (estado de `_planificacion/README.md`) hasta cerrar la parte B.
- AUD-05-020 **no se cierra**: se propone «resuelta en la 08-05» y lo decide el desarrollador.

## Contradicciones encontradas

1. **Disco:** se estimaban 1,42 MiB y `staticfiles/` creció cerca de 2,0M. La estimación no contaba las dos copias de `tailwind.css` (0,16 MiB); el resto no está explicado (evidencia, P2).
2. **`auditoria-tecnica.md`, AUD-01-010** (compilador de Tailwind desde el CDN) sigue `Abierto` y dice «Iteración 05-04», aunque `v8.4` quita ese compilador en producción. Además, la iteración, en «Contradicciones y avisos», lo asigna a la 08-06. No se cambió: propuesta, marcarlo resuelto en la 08-05 o aclarar qué parte queda para la 08-06.
3. **Registros:** la primera consulta de `Starting uWSGI` mostró el arranque anterior (16:07:45) y la repetida a las 02:02 UTC, el nuevo. Causa no investigada.

## Pendientes y riesgos

- **Parte B** (contraste del amarillo y `cursive`), con su propio despliegue `v8.5` y retroceso a `v8.4-tailwind-local`.
- **Decisiones del desarrollador:** estado de AUD-05-020 y de AUD-01-010; cierre de la fila de `aplicacion_lista`.
- **Sin observar:** Safari y Firefox; `ready_in`; el nombre con huella de `favicon.svg`.
- **`/static/` sin `Cache-Control`:** el navegador decide cuánto guardar cada archivo [inferido]; con nombres con huella, un cambio de contenido cambia la dirección.
- Cada despliegue que cambie un estático deja además la copia anterior con huella en `staticfiles/`: conviene seguir midiendo el disco.
- «Run until» **2027-01-15** [dicho, 2026-12-15].

## Commit sugerido (uno por archivo)

| Archivo | Mensaje |
| :------ | :------ |
| `evidencia-08-05.md` | `Épica 8 - Iteración 08-05: registra la evidencia de producción P1 a P7 del día 0 de v8.4-tailwind-local; solo documentos.` |
| `bitacora-08-05-cierre.md` | `Épica 8 - Iteración 08-05: escribe la bitácora de cierre de la parte A, con sus contradicciones y lo no verificado; solo documentos.` |
| Iteración 08-05 | `Épica 8 - Iteración 08-05: marca los criterios de la parte A y deja la iteración en curso, con la parte B pendiente; solo documentos.` |
| `despliegue.md` | `Épica 8 - Iteración 08-05: registra en despliegue.md el resultado del despliegue de v8.4 y su retroceso vigente; solo documentos.` |
| `arranque-en-frio.md` | `Épica 8 - Iteración 08-05: agrega el arranque del día 0 de v8.4 (aplicacion_lista 0,52 s) a arranque-en-frio.md; solo documentos.` |
| `auditoria-tecnica.md` | `Épica 8 - Iteración 08-05: anota en AUD-05-020 que ya no aparecen las cookies _ga y propone resolverla sin cerrarla; solo documentos.` |
| `registro-pendientes.md` | `Épica 8 - Iteración 08-05: actualiza el registro con la parte A verificada en producción y la parte B pendiente; solo documentos.` |
