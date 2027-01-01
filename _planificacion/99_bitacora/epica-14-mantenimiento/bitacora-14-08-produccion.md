# Bitácora 14-08 · Despliegue a producción

- **Fecha:** 2026-12-31 (hora de Chile)
- **Iteración:** [14-08](../../10_epicas/epica-14-mantenimiento/iteracion-14-08-descuadre-cantidad-y-total.md)
- **Hallazgo:** AUD-05-039 (Crítica)
- **Etiqueta:** `v14.7-cantidad-dos-decimales` (objeto `43bc315`) sobre `9ff6ebe`, igual a `main`
- **Resultado:** desplegada, sin vuelta atrás. La iteración queda **Terminada**.
- **Procedimiento:** [`despliegue.md`](../../../docs/operacion/despliegue.md), sección 3.46. Trabajo previo: [bitacora-14-08-e](bitacora-14-08-e.md).

Marcas: **[consola]** es una salida que pegó el desarrollador; **[dicho]**, lo que informó.

## PC, antes de etiquetar [consola]

| Comprobación | Resultado |
| :----------- | :-------- |
| Compilación de estilos | 79.985 bytes, huella `1af25a9def04` |
| Suite | 1.656 pruebas `OK`, 2 omitidas, 1.446 s |
| `check` | Sin problemas |
| Migraciones | Sin cambios |
| `check --deploy` | Solo `W005` y `W021` (quedaba sin verificar en la bitácora e) |
| Árbol | Limpio |

La etiqueta, su objeto y su commit se comprobaron además con Git en local.

## Servidor [consola]

| Hora | Qué |
| :--- | :-- |
| 21:26:40 | Línea base en `v14.6-edicion-sin-items`, árbol limpio. `ERROR` 1, `Missing staticfiles` 0, íconos sin leer 0 |
| 21:27 | Respaldo `respaldo_31-12-2026_21-27-26.sql`, SHA-256 `4358da8a0cb50f1d40ee44c6329bf88ecf1c593f962d3f96c392d18dce4b4b91`, igual en el PC y en el servidor; verificador con código `0`. La puerta quedó abierta antes del checkout |
| Hacia las 21:29 | Checkout; `collectstatic` 2 copiados, 269 sin cambios, 112 posprocesados; `check` sin problemas |

## Reload y día 0 [dicho]

El Reload se hizo; su hora no se informó.

| Comprobación | Resultado |
| :----------- | :-------- |
| Cantidad `1.005`, «Agregar» | Avisa y no agrega |
| Cantidad `1.5` en un producto por m² | Agrega |
| En un celular, con coma | Bien |
| «Editar» en un pedido reciente | Lista y total como siempre |
| Guardado | No se guardó nada |
| `server.log` después (hora no informada) | `ERROR` 1, `Missing staticfiles` 0, íconos 0, iguales a la línea base |
| Aviso a quienes operan | Enviado |

## No verificado en producción

- **El rechazo del servidor:** la pantalla no deja agregar más de dos decimales. Solo lo cubren las pruebas (R24 y R25).
- **Una edición guardada con el código nuevo:** el día 0 fue sin guardar.
- **Medio peso al editar (R27):** no se informó una prueba con un caso de medio peso; se comprobó en local.
- **No informados:** las pantallas de cotización, las horas del Reload y de la lectura final de `server.log`, el teléfono y el navegador usados, el tamaño del respaldo y `git describe --tags` del servidor.

## Anotaciones del mismo día [dicho]

- **ITM-07** pasa a «Confirmado · cliente»: el máximo de dos decimales lo respondió el dueño.
- **Hallazgo nuevo, sin corregir:** el campo de precio lee «15.000» como $15 y «1.5» como $1. Quedó como pendiente de la Épica 14, no urgente ([registro](../../00_producto/registro-pendientes.md), sección 3).

## Pendiente

- Los registros ya descuadrados siguen cambiando de total si se guarda su edición; no se corrige ningún dato (P2).
- El «Valor Total» de «Pagos del Pedido» cuando falla un ítem ([bitacora-14-08-d](bitacora-14-08-d.md)).
- El destino de vuelta atrás del despliegue siguiente es `v14.7-cantidad-dos-decimales`.
