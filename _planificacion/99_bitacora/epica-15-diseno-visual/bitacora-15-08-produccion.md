# Bitácora 15-08 · Listados, detalles y estadísticas de negocio · Producción y cierre

- **Fecha:** 2026-12-29
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** Terminada, con salvedades
- **Commit base:** `71b4241`, con `main` limpio.

## Resumen

La 15-08 se desplegó el 2026-12-29 como `v15.8-listados-detalles` (commit `71b4241`) y se verificó en producción, sin retroceso, con el respaldo verificado hecho antes del checkout. Se cierra como `Terminada` con salvedades. La Épica 15 sigue `En curso`; la próxima es la 15-09, sin iniciar. Solo documentos.

Marcas: [consola] es una salida que pegó el desarrollador; [dicho], lo que informó; [derivado], un cálculo o una conclusión sobre esos datos. El agente no accedió a producción.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| Este archivo | Nuevo |
| `iteracion-15-08-listados-detalles-y-estadisticas.md` | Estado `Terminada`, evidencia en los criterios y salvedades |
| `definicion-epica-15.md` | Estado `En curso`, versión en producción y nota |
| `auditoria-tecnica.md` | AUD-05-001, AUD-05-028 y AUD-05-030 |
| `docs/operacion/despliegue.md` | 3.42 (estado y resultado) y fila de la sección 5 |
| `registro-pendientes.md` | Cierre de la 15-08 y una nota de seguimiento |

## Verificación

### En el PC, antes de etiquetar (2026-12-29) [consola del desarrollador]

Suite completa de 1.536 pruebas `OK` (2 omitidas, 1.306 s); CSS de 88.281 B con huella `3374a2d07f17`; `check` sin problemas; sin migraciones; `check --deploy` solo con `W005` y `W021`. Etiqueta `v15.8-listados-detalles` verificada en `origin`; 28 archivos de la aplicación (23 `M` y 5 `D`).

### Producción (2026-12-29, hora de Chile)

| # | Comprobación | Resultado |
| :- | :----------- | :-------- |
| P1 | Línea base, 13:04:35 | `v15.7-estadisticas-bd`, sin cambios locales; `nivel=ERROR` 1, `Missing staticfiles` 0, íconos sin leer 0 [consola] |
| P2 | Respaldo, antes del cambio | Conforme (ver «Respaldo») [consola] |
| P3 | Checkout (hacia las 13:08), `collectstatic`, `check` y Reload | 3 estáticos copiados, 268 sin cambios, 112 post-procesados; `check` sin problemas; un solo Reload, con inicio a las 13:09:06; `aplicacion_lista` 1,19 s [consola] |
| P4 | Estadísticas de pedidos, antes y después, y gráfico | Conforme [dicho] |
| P5 | Estadísticas de pagos, antes y después | Conforme [dicho] |
| P6 | Los seis listados, con «Acciones» a la vista | Conforme [dicho] |
| P7 | Las cuatro fichas | Conforme [dicho] |
| P8 | Saldo, «Pagado» y plazo | Conforme [dicho] |
| P9 | Paginación en el celular | Conforme [dicho] |
| P10 | Celular real | Conforme en un Samsung Galaxy A55 con Chrome [dicho] |
| P11 | Vista previa de impresión de pedido y pago | Conforme [dicho] |
| P12 | Los dos botones de WhatsApp | Conforme [dicho] |
| P13 | Claro y oscuro | Conforme [dicho] |
| P14 | Usuario común | Conforme [dicho] |
| P15 | Consola del navegador | Sin errores [dicho] |
| P16 | Trabajo semanal y pie de página | Conforme [dicho] |
| P17 | `server.log`, 13:14:37, después de las comprobaciones | Ningún otro inicio; `nivel=ERROR` 1, `Missing staticfiles` 0 e íconos sin leer 0, iguales a P1 [consola] |

`Ctrl+F5`: hecho [dicho]. Se avisó a quien usa el sistema [dicho]. No hubo retroceso.

Hubo una primera lectura del registro a las 13:10, anterior a terminar las comprobaciones: **vale la de las 13:14:37.**

## Respaldo

`respaldo_29-12-2026_13-04-46.sql`, 1.725.935 bytes, 20 de 20 tablas, código 0, SHA-256 `35ae7408d3cf56904ff587f61d65b8d263799ea3699744f84c81274626dcedd3`, igual en el servidor y en el PC [consola]. Es anterior al checkout (hacia las 13:08), como pide `despliegue.md`, 3.42.

**Agregado el 2026-12-29, durante la 15-09** (se había omitido): la puerta del respaldo (3.42, paso 4) respondió «HAY RESPALDO DE LA ULTIMA HORA», entre las 16:05 y las 16:08 UTC, y `git describe` después del checkout dio `v15.8-listados-detalles` [consola].

## En el PC del agente

- `git rev-parse`: la etiqueta `v15.8-listados-detalles` es el objeto `293af4e8` sobre `71b4241`, igual que `HEAD` y `origin/main`.
- `git diff --name-status` entre `v15.7-estadisticas-bd` y `v15.8-listados-detalles`, en las rutas de 3.42: 23 `M` y 5 `D`.
- Sin pruebas, servidor ni Playwright en este tramo: solo documentos. La verificación local está en las bitácoras de las etapas [A](bitacora-15-08-a.md), [B](bitacora-15-08-b.md) y [C](bitacora-15-08-c.md).

## Migraciones

- Ninguna.

## Criterios de aceptación

Los once están marcados en la iteración. **En producción la evidencia es [dicho]:** las mediciones de anchos, contraste, tamaños de texto y consultas son las hechas en local.

## Hallazgos de la auditoría

- **AUD-05-001:** resuelto. Causa anotada en la [etapa A](bitacora-15-08-a.md), medido en local a 1280, 1366 y 1440 px y conforme en producción (P6).
- **AUD-05-028:** resuelto. Comprobado con la vista previa de impresión (P11), no con una impresora.
- **AUD-05-030:** resuelto. Medido en local en la [etapa C](bitacora-15-08-c.md) y conforme en producción (P4).

## Decisiones tomadas

- Ninguna nueva.

## Pendientes y riesgos

- **No se provocó en producción** (3.42): un saldo negativo o un total en $0; listados sin registros y cobranza vacía; un cliente sin teléfono; estados de cotización que no existan; los cambios de estado, la conversión, la eliminación, la edición y el registro de pagos.
- **Sin evidencia:** Safari, Firefox, lector de pantalla ni impresora real (15-10).
- **No informado:** `ready_in` y el ancho de la ventana del computador. ~~La salida de la puerta del respaldo (3.42, paso 4) y `git describe` posterior al checkout.~~ **(Corregido el 2026-12-29, durante la 15-09:** el desarrollador sí pegó la puerta del respaldo y `git describe`; el agente omitió ambos en el encargo del cierre. Ver «Respaldo».)
- **Arranque:** `aplicacion_lista` 1,19 s es el valor más alto de los arranques anotados en la sección 5 de `despliegue.md` (el mayor anterior, 0,83 s, de la 15-04) [derivado]. Es una sola muestra, sin causa atribuida. Anotado en el registro.
- **Propuestas en el registro, sin corregir:** la impresión de las demás pantallas (15-10); la consulta por fila en cotizaciones; las dos «×» de los buscadores; el orden que se pierde al pasar de página; el texto de «Zona de Riesgo» de producto; los «,00» del detalle de pedido.
- **A la 15-09:** sigue, sin iniciar.

## Commit sugerido

`Épica 15 - Iteración 15-08: cierra la iteración con la evidencia de producción de v15.8-listados-detalles; solo documentos.`
