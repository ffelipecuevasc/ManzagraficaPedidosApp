# Bitácora 08-04 · Plantillas en carpetas semánticas (cierre)

- **Fecha:** 2026-12-22
- **Agente:** Claude Code (Sonnet 5.6)
- **Iteración:** [08-04 · Plantillas en carpetas semánticas](../../10_epicas/epica-08-frontend/iteracion-08-04-plantillas-en-carpetas-semanticas.md) · [redacción](bitacora-08-04-redaccion.md) · [ejecución](bitacora-08-04-ejecucion.md) · [evidencia 08-04](../../10_epicas/epica-08-frontend/evidencia-08-frontend/evidencia-08-04.md)
- **Estado final:** **Terminada** (2026-12-22), tras el día 0 de `v8.3-plantillas-carpetas`. Cierre solo de documentos.
- **Marcas:** [consola] salida pegada por el desarrollador; [dicho] lo afirmó él; [verificado] lo comprobé yo en local, con `git` y búsquedas de solo lectura; [derivado] cálculo sobre lo anterior; [inferido] deducción. **El agente no vio producción.**

## Resumen

El desarrollador desplegó la 08-04 como `v8.3-plantillas-carpetas` (etiqueta anotada con objeto `71e814f` sobre `b0f4d1f`, partida `v8.2-parciales-plantilla`), sin migraciones y sin `collectstatic`. Las 40 plantillas cargaron antes del Reload, hubo un solo `Starting uWSGI` (16:07:45, hora de Chile) 1 min 9 s después del checkout, con `aplicacion_lista` 0,41 s y `ready_in` 2 s, y los registros no muestran errores nuevos. P1 a P5 quedan conformes y la iteración pasa a `Terminada`. Este cierre no toca código, pruebas, plantillas, documentos protegidos ni configuración.

## P1 a P5 frente a los criterios

| Pregunta | Resultado | Criterio del día 0 |
| :------- | :-------- | :----------------- |
| P1 · antes del Reload | Etiqueta, árbol limpio, sin estáticos, `40 plantillas OK`, ninguna suelta, diez carpetas, sin migraciones, `check --deploy` solo `W005` y `W021` [consola] | Conforme |
| P2 · arranque y ventana | Un solo `Starting uWSGI`; 1 min 9 s entre checkout y Reload [consola, derivado] | Conforme: misma ventana |
| P3 · una pantalla por carpeta | Todo sin problemas [dicho] | Conforme |
| P4 · las que casi nadie abre | Tres de base de datos, convertir y reabrir, sin enviar y sin 500 [dicho] | Conforme |
| P5 · registros | 0 `TemplateDoesNotExist`; `nivel=ERROR` 9 y 9 [consola] | Conforme |

P4 pedía la pantalla de **duplicar** un pedido y la respuesta habla de «Reabrir Pedido»: es la misma (ruta `pedido/duplicar/<id>/`, plantilla `pedido_duplicar.html`) [verificado en el código]. Nada contradice la evidencia.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `_planificacion/10_epicas/epica-08-frontend/iteracion-08-04-plantillas-en-carpetas-semanticas.md` | `Terminada`; criterios marcados, con notas; «Resultado del día 0 en producción» |
| `docs/operacion/despliegue.md` | 3.27: estado, corrección en A.3 y apartado D; fila nueva en la sección 5 |
| `_planificacion/00_producto/registro-pendientes.md` | Sección 0, fila de la 08-04, nota en la fila de `aplicacion_lista`, línea en «Diciembre 2026» y corrección de la frase de la 08-03 |
| `_planificacion/00_producto/auditoria-tecnica.md` | Seguimiento de AUD-04-004; notas de AUD-05-004 y AUD-06-001 corregidas |
| `_planificacion/99_bitacora/epica-08-frontend/bitacora-08-03-cierre.md` | Frase de los «cinco textos» tachada y corregida |
| `_planificacion/10_epicas/epica-08-frontend/iteracion-08-03-parciales-de-plantilla.md` | Misma corrección |
| `_planificacion/99_bitacora/epica-08-frontend/bitacora-08-04-cierre.md` | Nuevo (esta bitácora) |

## Verificación

- **Comprobado por mí, solo lectura [verificado]:** `git cat-file -t` → `tag`; `git rev-parse` → objeto `71e814f…` y commit `b0f4d1f…`; 5 commits desde `v8.2-parciales-plantilla`; fuera de `_planificacion/` y `docs/`, 50 archivos (+197 −68); `b0f4d1f` solo toca `AGENTS.md` y `README.md`; los diffs de `static`, `pedidos/static`, `templates`, `pedidos/migrations`, `pedidos/models`, `PedidosApp`, `pedidos/urls.py` y `requirements.txt` salen vacíos; `AGENTS.md:145` sigue sin `templates/` ni `static/`.
- **Del desarrollador en su PC [dicho]:** 1.230 pruebas `OK`, 2 omitidas, y `check --deploy` de producción solo con `W005` y `W021` (lo que el agente no pudo verificar en la ejecución).
- **Del servidor:** en la evidencia 08-04 y en `despliegue.md`, 3.27 D, con su marca.
- **Pruebas:** no se corrieron en este cierre (solo documentos).
- **Revisión de pantallas:** la de la ejecución con Playwright MCP; en producción la hizo el desarrollador (P3 y P4), sin capturas.

## Migraciones

Ninguna.

## Criterios de aceptación

- [x] Los de local, con las dos notas de la iteración (patrón de `git grep` y 28 huellas idénticas más 1 explicada).
- [x] **Del desarrollador, tras el despliegue (día 0):** P1 a P5 conformes.
- [x] Estado `Terminada`; despliegue y día 0 registrados en la iteración, `despliegue.md` y el registro.

## Decisiones tomadas

- El desarrollador **no aplica** el texto de `AGENTS.md`, línea 145, y mantiene la consulta previa para mover archivos [dicho]. No hace falta una RDA.

## Pendientes y riesgos

- **`nivel=ERROR` partió en 9 y no en 7:** dos `OSError: write error` anteriores al despliegue (AUD-04-004), sin causa atribuida.
- **`aplicacion_lista`:** 0,41 s; la fila abierta podría cerrarse según su propio criterio, y lo decide el desarrollador.
- **Siguen abiertos:** AUD-04-004, AUD-05-004 y AUD-06-001; las propuestas de la sección 4; «Run until» **2027-01-15**.
- **Sin observar:** el costo del primer dibujo en frío, cuál pantalla de estadísticas se abrió y las pantallas que P3 y P4 no nombran (por ejemplo, los formularios de clientes, productos y pagos).
- **`docs/operacion/arranque-en-frio.md`** no tiene los arranques de la 08-02, la 08-03 ni la 08-04; no estaba en este cierre.
- Auxiliares en `.playwright-mcp/`.
- **Siguiente: la 08-05**, sin redactar; el barrido de clases de Tailwind debe incluir las subcarpetas (ver «Avisos para la 08-05» en la iteración).

## Commit sugerido

`Épica 8 - Iteración 08-04: cierra la 08-04 como Terminada tras el día 0 de v8.3-plantillas-carpetas (P1 a P5 conformes, arranque 0,41 s, sin errores nuevos); solo documentos.`
