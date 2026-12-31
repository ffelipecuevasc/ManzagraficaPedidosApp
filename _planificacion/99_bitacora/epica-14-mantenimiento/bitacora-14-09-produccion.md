# Bitácora 14-09 · Despliegue a producción

- **Fecha:** 2026-12-31 (hora de Chile)
- **Iteración:** [14-09](../../10_epicas/epica-14-mantenimiento/iteracion-14-09-edicion-sin-items.md)
- **Hallazgo:** AUD-05-040 (Crítica)
- **Etiqueta:** `v14.6-edicion-sin-items` (objeto `b2c0e748`) sobre `2a37cbd`, igual a `main`
- **Resultado:** desplegada, sin vuelta atrás. La iteración queda **Terminada**.
- **Procedimiento:** [`despliegue.md`](../../../docs/operacion/despliegue.md), sección 3.45. Trabajo previo: [bitacora-14-09](bitacora-14-09.md).

Marcas: **[consola]** es una salida que pegó el desarrollador; **[dicho]**, lo que informó.

## PC, antes de etiquetar [consola]

| Comprobación | Resultado |
| :----------- | :-------- |
| Compilación de estilos | 79.985 bytes, huella `5ca867b9da68` |
| Suite | 1.648 pruebas `OK`, 2 omitidas |
| `check` | Sin problemas |
| Migraciones | Sin cambios |
| `check --deploy` | Solo `W005` y `W021` |
| Dependencias, migraciones, modelos y `PedidosApp/` | Sin cambios |
| Árbol | Limpio |

La etiqueta, su objeto y su commit se comprobaron además con Git en local.

## Servidor [consola]

| Hora | Qué |
| :--- | :-- |
| 15:43:21 | Línea base en `v15.10-cierre-visual`, árbol limpio. `ERROR` 1, `Missing staticfiles` 0, íconos sin leer 0 |
| 15:45 | Respaldo `respaldo_31-12-2026_15-45-08.sql`: 1.735.209 bytes, 20 de 20 tablas, `VÁLIDO`, SHA-256 `1183390b8171f657544b4fd00f85cc1b276c4fa593be1ab70657f910c5bb5106`, igual en el PC y en el servidor. La puerta quedó abierta antes del checkout |
| Hacia las 15:50 | Checkout; `collectstatic` 2 copiados, 269 sin cambios, 112 posprocesados; `check` sin problemas |
| No informada | Reload |
| 16:07:42 | Después de las comprobaciones: `ERROR` 1, `Missing staticfiles` 0, íconos 0, iguales a la línea base |

## Día 0 [dicho]

| Comprobación | Resultado |
| :----------- | :-------- |
| Pedido sin productos: abrir «Editar» | Mostró su monto |
| El mismo: pulsar «Editar Pedido» | «Falta al menos un producto»; salió con «Cancelar» |
| Pedido con productos | Lista y total como antes |
| Cotización sin aceptar | Se vio normal |
| Guardado | No se guardó nada |
| Aviso a quienes operan | Enviado |

## No verificado en producción

- **El rechazo del servidor:** la pantalla impide enviar la lista vacía. Solo lo cubren las pruebas (R28 a R30).
- **Una edición guardada con el código nuevo:** el día 0 fue sin guardar.
- **Una cotización sin ítems:** en la réplica no hay ninguna (conteo del 2026-12-31).
- **No informados:** la hora del Reload, `git describe --tags` del servidor, el ancho, el modo y el navegador usados, y el código de salida del verificador del respaldo.

## Pendiente

- P1 a P3 de la [iteración](../../10_epicas/epica-14-mantenimiento/iteracion-14-09-edicion-sin-items.md) siguen abiertas.
- Los totales que ya hubieran quedado en $0 antes del despliegue no se recuperan con este cambio (P2).
- El destino de vuelta atrás del despliegue siguiente es `v14.6-edicion-sin-items`.
