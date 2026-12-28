# Bitácora 15-05 · Trabajo Semanal · Producción y cierre

- **Fecha:** 2026-12-28
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** Terminada, con salvedades
- **Commit base:** `8f8f047`, con `main` limpio.

## Resumen

La 15-05 se desplegó el 2026-12-28 como `v15.5-trabajo-semanal` (commit `8f8f047`, etapas A y B) y se verificó en producción, sin retroceso. Se cierra como `Terminada` con salvedades. La próxima es la 15-06, sin iniciar. Solo documentos.

Marcas: [consola] es una salida que pegó el desarrollador; [captura], lo que se ve en sus capturas; [dicho], lo que informó; [derivado], un cálculo sobre esas cifras. El agente no accedió a producción.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| Este archivo | Nuevo |
| `iteracion-15-05-trabajo-semanal-diseno.md` | Estado `Terminada`, salvedades y evidencia de producción |
| `definicion-epica-15.md` | Estado de la épica y versión en producción |
| `auditoria-tecnica.md` | Aportes de la 15-05 a AUD-05-008, AUD-06-002 y AUD-06-003, que siguen Abiertos |
| `docs/operacion/despliegue.md` | 3.39 (estado, corrección del paso 2 y resultado) y fila de la sección 5 |
| `registro-pendientes.md` | Cierre de la 15-05 |

## Verificación

### En el PC, antes de etiquetar (2026-12-27) [consola del desarrollador]

Huella `b6ff805423fc` (94.753 B); suite de 1.440 pruebas `OK` (2 omitidas, 1.297 s; las líneas `ERROR` y el `WARNING` de CSRF los provocan las pruebas); `check` sin problemas; sin cambios de migraciones ni en `requirements.txt`; árbol limpio; `check --deploy` solo con `W005` y `W021`. Etiqueta anotada `v15.5-trabajo-semanal` sobre `8f8f047`, subida (referencia `e88ee838`), con los siete archivos de aplicación que dice 3.39.

### Producción (2026-12-28, hora de Chile)

| # | Comprobación | Resultado |
| :- | :----------- | :-------- |
| P1 | Línea base, 00:04:47 | `v15.4-panel`, sin cambios locales; `nivel=ERROR` 1, `Missing staticfiles` 0, íconos sin leer 0 [consola] |
| P2 | Respaldo previo al checkout | `respaldo_28-12-2026_00-05-25.sql`, 1.717.751 bytes, 20 de 20 tablas, VÁLIDO, código 0; SHA-256 `a6a3dfabd5b66316d446d38e43068c65c4bc07f54fd5738bc44ff3237e293b89`, igual en el servidor y en el PC [consola] |
| Antes | Pedidos activos | 32, de ellos 3 sin fecha [consola] |
| P3 | Checkout (cerca de 00:07:59), `collectstatic` y `check` | 1 estático copiado, 268 sin cambios, 112 post-procesados; `check` sin problemas [consola] |
| Reload | Un arranque nuevo | `Starting uWSGI` 00:08:30; `aplicacion_lista` 0,47 s, leída a las 00:10 [consola] |
| P4 | Título y bajada | Conforme [dicho] |
| P5 | Cifras antes y después | Iguales [captura]; detalle abajo |
| P6 | Barra de presión | Conforme [dicho]; «Sin fecha» 3 [captura] |
| P7 | Ocho columnas | Conforme [dicho] |
| P8 | Plazos frente a las fechas | Conforme [dicho] |
| P9 | «Pendiente» en las tres zonas | Conforme [dicho] |
| P10 | Ver pedido | Conforme [dicho] |
| P11 | Enlaces de la leyenda y anclas desde el panel | Conforme [dicho] |
| P12 | Celular real | Conforme, en un Samsung Galaxy A55 con Chrome [dicho] |
| P13 | Claro y oscuro | Conforme [dicho] |
| P14 | Parciales compartidos (menú y listados) | Conforme [dicho] |
| P15 | Consola del navegador | Conforme [dicho] |
| P16 | `server.log`, tras las comprobaciones (00:19:24) | 1, 0 y 0, iguales a P1; un solo arranque nuevo [consola] |

Los conteos tomados a las 00:10 fueron prematuros (antes de terminar las comprobaciones) y se repitieron a las 00:19:24. Se dio el aviso a quien usa el sistema [dicho]. **`Ctrl+F5` en los equipos: no informado.** No hubo retroceso.

### Cifras de P5 a P7

| Dato | Antes y después [captura] |
| :--- | :------------------------ |
| Zona Crítica | 12 |
| Zona Urgente | 14 |
| Zona Normal (futuros) | 3 |
| Nivel de presión | 81 % |
| Día más exigente | Martes 29, con 5 |

Después [captura]: «Sin fecha» 3. La barra suma los activos: 12 + 14 + 3 + 3 = 32 [derivado], igual al conteo previo. Las ocho columnas, 1, 5, 3, 4, 0, 0, 0 y 1, suman 14, el total de la Zona Urgente [derivado].

### Fecha de la etiqueta

El mensaje de la etiqueta dice «desplegada el 2026-12-27» y el despliegue fue el 2026-12-28: la etiqueta se creó el 27 a las 23:54 (hora de Chile, según el objeto de la etiqueta) y el despliegue empezó después de la medianoche. Una etiqueta publicada no se mueve (`despliegue.md`, sección 1), así que queda así; la fecha del despliegue es la de la sección 5.

### En el PC del agente

- `git cat-file` y `git rev-parse`: la etiqueta `v15.5-trabajo-semanal` es el objeto `e88ee838` sobre `8f8f047`, igual que `main`.
- Sin pruebas, servidor ni Playwright en este tramo: solo documentos. La verificación local está en las bitácoras de las etapas [A](bitacora-15-05-a.md) y [B](bitacora-15-05-b.md).

## Migraciones

- Ninguna.

## Criterios de aceptación

Los cinco quedaron marcados en la iteración. El parecido con las referencias y las cifras en la réplica los confirmó el desarrollador el 2026-12-27; en producción, las cifras tampoco cambiaron.

## Decisiones tomadas

- Ninguna nueva.

## Pendientes y riesgos

- **No se provocó en producción:** una zona vacía, «Sin carga», el día sin pedidos activos, el singular «1 entrega programada» ni «Sin fecha» en 0. Los cubren las pruebas.
- **Sin evidencia:** Safari, Firefox ni lector de pantalla (15-10).
- **A la 15-06:** la zona «Por Agendar»; los pedidos sin fecha se ven solo en la barra.
- **A la 15-08:** el estado todavía se ve distinto en el listado y en el detalle del pedido (AUD-06-003).
- **A la 15-09:** `producto_confirm_delete.html` conserva `animate-pulse` y `text-red-500` (AUD-05-008).

## Commit sugerido

`Épica 15 - Iteración 15-05: cierra la iteración con la evidencia de producción de v15.5-trabajo-semanal; solo documentos.`
