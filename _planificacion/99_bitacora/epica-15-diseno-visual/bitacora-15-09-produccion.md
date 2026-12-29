# Bitácora 15-09 · Formularios, confirmaciones y páginas de error · Producción y cierre

- **Fecha:** 2026-12-29
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** Terminada, con salvedades
- **Commit base:** `59eab9a`, con `main` limpio.

## Resumen

La 15-09 se desplegó el 2026-12-29 como `v15.9-formularios` (commit `59eab9a`) y se verificó en producción, sin retroceso. El respaldo se generó y se verificó en el PC antes del checkout; el SHA-256 del servidor se leyó después (ver «Respaldo»). Se cierra como `Terminada` con salvedades: queda un criterio sin marcar, el de contraste y 12 px (al cerrar eran cuatro; ver «Ajuste posterior al cierre»). La Épica 15 sigue `En curso`; la próxima de la épica es la 15-10, sin iniciar, y antes está anunciada la iteración del descuadre de montos, sin redactar. Solo documentos.

Marcas: [consola] es una salida que pegó el desarrollador; [dicho], lo que informó; [derivado], un cálculo o una conclusión sobre esos datos. El agente no accedió a producción.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| Este archivo | Nuevo |
| `iteracion-15-09-formularios-y-confirmaciones.md` | Estado `Terminada`, evidencia en los criterios y salvedades |
| `definicion-epica-15.md` | Estado, versión en producción y nota |
| `auditoria-tecnica.md` | AUD-05-008 y nota del despliegue |
| `docs/operacion/despliegue.md` | 3.43 (estado y resultado) y fila de la sección 5 |
| `registro-pendientes.md` | Cierre de la 15-09, fechas y seguimientos |

## Verificación

### En el PC, antes de etiquetar (2026-12-29) [consola del desarrollador]

Suite completa de 1.602 pruebas `OK` (2 omitidas); CSS de 81.296 bytes con huella `e79d0014d631`; `check --deploy` solo con `W005` y `W021`; 25 archivos de la aplicación, todos `M`. Etiqueta `v15.9-formularios` sobre `59eab9a`.

### Producción (2026-12-29, hora de Chile; la consola marca UTC, 3 horas más)

| # | Comprobación | Resultado |
| :- | :----------- | :-------- |
| P1 | Línea base, 20:18:19 | `git status` limpio, `v15.8-listados-detalles`; `nivel=ERROR` 1, `Missing staticfiles` 0, íconos sin leer 0 [consola] |
| P2 | Respaldo y puerta | Conforme (ver «Respaldo»); puerta a las 23:19 UTC: «HAY RESPALDO DE LA ULTIMA HORA» [consola] |
| P3 | Checkout (23:19 UTC), `collectstatic`, `check` y Reload | `git describe` `v15.9-formularios`; 3 estáticos copiados, 268 sin cambios, 112 post-procesados; `check` sin problemas; un solo arranque nuevo, a las 20:19:58; `aplicacion_lista` 0,50 s [consola] |
| P4 | Cifras del mes, antes y después | Iguales [dicho] |
| P5 | Nuevo pedido | Sin errores [dicho] |
| P6 | Editar pedido | Sin errores [dicho] |
| P7 | Nueva cotización | Sin errores [dicho] |
| P8 | Editar cotización | Sin errores [dicho] |
| P9 | Convertir | Sin errores [dicho] |
| P10 | Reabrir | Sin errores [dicho] |
| P11 | Ingresar pago | Sin errores [dicho] |
| P12 | Editar pago | Sin errores [dicho] |
| P13 | Cliente, nuevo y editar | Sin errores [dicho] |
| P14 | Producto, nuevo y editar | Sin errores [dicho] |
| P15 | «Restaurar BD» | Sin errores [dicho] |
| P16 | Confirmación de pedido | Sin errores [dicho] |
| P17 | Confirmaciones de cotización y de pago | Sin errores [dicho] |
| P18 | Confirmaciones de cliente y de producto | Sin errores [dicho] |
| P19 | 404 | Sin errores [dicho] |
| P20 | Claro y oscuro | Sin errores [dicho] |
| P21 | Usuario común | Sin errores [dicho] |
| P22 | Consola del navegador, en el computador | Sin errores [dicho] |
| P23 | `server.log`, 20:26:58, después de las comprobaciones | Ningún otro arranque; `nivel=ERROR` 1, `Missing staticfiles` 0 e íconos sin leer 0, iguales a P1 [consola] |

`Ctrl+F5` antes de probar [dicho]. Celular: Samsung Galaxy A55 con Chrome [dicho]. Aviso dado [dicho]. No hubo retroceso [dicho].

Hubo una primera lectura del registro a las 20:21, anterior a terminar las comprobaciones: **vale la de las 20:26:58.**

**Sobre el riesgo de error 500 entre el checkout y el Reload** (3.43): `nivel=ERROR` no subió, así que no quedó registrado ningún error en ese intervalo [derivado]. No dice si alguien abrió un formulario en esos segundos.

## Respaldo

`respaldo_29-12-2026_20-18-28.sql`, 1.726.877 bytes, 20 de 20 tablas, código 0, SHA-256 `e392d0e5c74c8464e2cfe2bb19f224f83af374dcf9300a85aedbf2e0515d30f8`, igual en el servidor y en el PC [consola].

- La verificación en el PC y las cifras «antes» se hicieron antes del checkout [dicho].
- **El SHA-256 del servidor se leyó a las 20:26:58** [consola], después del checkout. La 3.43 (paso 2) pedía compararlo antes. El archivo es el de las 20:18:28, anterior al cambio, y los dos valores coinciden.
- Con las horas informadas, entre el respaldo (20:18:28) y el arranque nuevo (20:19:58) pasaron 90 segundos [derivado].

## En el PC del agente

- `git rev-parse`: `v15.9-formularios`, `HEAD` y `origin/main` apuntan a `59eab9a`.
- `git diff --stat` entre `v15.8-listados-detalles` y `59eab9a`, en las rutas de la aplicación: 25 archivos.
- `grep`: `dashboard.html`, `trabajo_semanal.html` y `producto_confirm_delete.html` sin `animate-pulse` ni `text-red-500`.
- Sin pruebas, servidor ni Playwright en este tramo: solo documentos. La verificación local está en las bitácoras de las etapas [A](bitacora-15-09-a.md), [B](bitacora-15-09-b.md) y [C](bitacora-15-09-c.md).

## Migraciones

- Ninguna.

## Criterios de aceptación

**Marcados al cerrar, seis:** recorrido completo, totales con decimales, campo de precio a 360 px, confirmación sin `amber` y página 500 (con la evidencia local de la etapa C y anteriores); y **consola sin errores**, que se marca en este cierre: P22 recorrió en producción los formularios y las confirmaciones, incluidos «Editar cliente» y «Editar producto», que faltaban [dicho]. Es en el computador y sin guardar; los envíos se recorrieron en local.

### Ajuste posterior al cierre (2026-12-29)

El desarrollador informó comprobaciones propias que no habían quedado registradas [dicho]. **Entorno y fecha de cada una no informados; el agente no registró mediciones ni las repitió.**

| Criterio | Lo informado | Estado |
| :------- | :----------- | :----- |
| Cada formulario se completa solo con el teclado | Completó sin mouse pedido, cotización, convertir, reabrir, pago, cliente, producto y «Restaurar BD» | **Marcado** |
| A 360 × 800 ningún formulario se desborda ni corta campos (medido) | Midió que ningún formulario se desborda hacia los lados, incluidos «Editar cliente» y «Editar producto» | **Marcado** |
| Listas del editor, con viñetas y numeradas, en claro y oscuro, en pedido y cotización | Vio viñetas y números mientras escribía, en las ocho combinaciones | **Marcado** |

**Sin marcar, uno:** contraste mínimo y 12 px, incluidos los textos de ejemplo. Se midió en confirmaciones, 404 y 500, no en todos los formularios, y en «Convertir», con abono 0, hay poco contraste. Es pendiente de la 15-10 (tarea 12). La 15-09 sigue `Terminada`, con salvedades; las desviaciones anotadas no cambian.

Con este ajuste cambian también la [iteración 15-10](../../10_epicas/epica-15-diseno-visual/iteracion-15-10-revision-final.md) (tarea y criterio nuevos), la iteración 15-09, la definición de la épica y el registro.

## Hallazgos de la auditoría

- **AUD-05-008:** resuelto. La parte 1 llega a producción con `producto_confirm_delete.html`; la 2 ya lo estaba. El rechazo al eliminar un producto usado no se provocó en producción.
- **AUD-06-002 y AUD-06-005:** siguen abiertos; la medición completa es de la 15-10.
- **AUD-05-016:** sigue abierto (Épica 14).

## Decisiones tomadas

- Ninguna nueva.

## Pendientes y riesgos

- **Sin comprobar en producción:** guardar, convertir, reabrir, pagar, eliminar, restaurar, los errores de validación, la página 500, las altas rápidas, el rechazo al eliminar un producto usado, Safari, Firefox y lector de pantalla.
- **Primer pedido real: por observar** (3.43, apartado F).
- **Siguen abiertos:** el descuadre de montos (iteración aparte, la próxima [dicho]); el contraste de «Convertir» y las cuatro propuestas de la etapa C (15-10); el RUT repetido y el orden de teclado bajo 768 px (destino propuesto, 15-10).
- **Fechas:** respaldo automático del 2027-01-01 (primera visita del día al panel); renovar la web app antes del 2027-01-15.
- **No informado:** `ready_in` y el ancho de la ventana del computador.
- **Arranque:** `aplicacion_lista` 0,50 s. El 1,19 s anotado al cerrar la 15-08 no se repitió en este arranque; es una sola muestra [derivado].

## Commit sugerido

`Épica 15 - Iteración 15-09: cierra la iteración con la evidencia de producción de v15.9-formularios; solo documentos.`
