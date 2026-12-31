# Bitácora 14-09 · Editar un pedido sin ítems deja el total en $0

- **Fecha:** 2026-12-31
- **Iteración:** [14-09](../../10_epicas/epica-14-mantenimiento/iteracion-14-09-edicion-sin-items.md)
- **Hallazgo:** AUD-05-040 (Crítica)
- **Estado:** ~~En revisión: corregido y probado en local; faltan el commit y el despliegue.~~ **Terminada (2026-12-31):** desplegada como `v14.6-edicion-sin-items` ([producción](bitacora-14-09-produccion.md)).

## Qué se hizo

1. Reproducción en `manzagrafica_e2e` (puerto 8001) con un pedido y una cotización inventados, sin ítems: el pedido quedó en $0 y PAGADO sin pagos; la cotización, en $0.
2. Regresiones R28 a R31 antes de tocar el código.
3. Arreglo en los dos servicios de edición, las dos vistas, los dos formularios e `index.js`. Sin migraciones ni dependencias.
4. Sección 3.45 de `despliegue.md`.

## Archivos

| Archivo | Cambio |
| :------ | :----- |
| `pedidos/services/items.py` | Excepción `SinItems`; las dos funciones de creación devuelven cuántos ítems crearon |
| `pedidos/services/pedidos.py`, `pedidos/services/cotizaciones.py` | Editar falla si el registro queda sin ítems |
| `pedidos/views/comun.py`, `pedidos.py`, `cotizaciones.py` | Texto del rechazo, captura y total guardado al repintar |
| `static/js/index.js` | No pinta una lista vacía al cargar; detiene el envío al editar sin ítems |
| `pedido_form.html`, `cotizacion_form.html` | `data-exige-items` solo al editar |
| `pedidos/tests/test_edicion_sin_items.py` | R28 a R31 y tres pruebas de resguardo |

## Regresiones antes del arreglo

`python manage.py test pedidos.tests.test_edicion_sin_items`: 7 pruebas, **19 fallas** (contando subpruebas) y los 3 resguardos en verde.

| Regresión | Fallas | Motivo |
| :-------- | :----- | :----- |
| R28 (pedido, lista vacía) | 6 | `302 != 200`: se guardaba |
| R29 (cotización, lista vacía) | 6 | `302 != 200` |
| R30 (sin `items_json` ni ítems) | 4 | `302 != 200` |
| R31 (pantalla) | 3 | Faltaba `data-exige-items` en las dos ediciones y el cambio en `index.js` |

Después de la primera corrida se cambiaron dos cosas en las pruebas: en R31, el texto buscado en `index.js` (la llamada tiene que ir dentro de una función, porque `renderTable` se define más abajo); y en R28 y R29 se agregó la comprobación del total repintado.

## Recorrido en el navegador (Edge, puerto 8001, usuario común)

| Ancho y modo | Pantalla | Resultado |
| :----------- | :------- | :-------- |
| 360, claro | Editar pedido sin ítems | Total guardado a la vista; guardar muestra el aviso; botón disponible; sin desborde. Con un ítem guarda la suma; al quitar el último vuelve a bloquear |
| 360, oscuro | Editar cotización sin ítems | Igual |
| 1280, claro | Editar cotización | Bloquea sin ítems; el foco vuelve al botón; con un ítem guarda |
| 1280, oscuro | Editar pedido con ítems | La lista carga como antes; al quitar el ítem, bloquea |
| 1280, oscuro | Nuevo pedido | Sin `data-exige-items` |

Consola sin errores ni advertencias. Los datos inventados se borraron y el servidor quedó apagado (`curl`: `000`).

**No se vio en el navegador** el texto del rechazo del servidor: la pantalla actualizada no deja enviar una lista vacía. Lo cubren R28 a R30.

## Verificación

| Comprobación | Resultado (2026-12-31) |
| :----------- | :--------------------- |
| Pruebas nuevas | 7, `OK` |
| Módulos que crean o editan pedidos y cotizaciones | 463 pruebas, **8 fallas** en pruebas existentes (detalle abajo) |
| `python manage.py check` | Sin problemas |
| `makemigrations --check --dry-run` | Sin cambios |
| Compilación de estilos | La hizo el desarrollador; la huella coincide |
| Módulos ajustados, tras agregar el ítem | 157, `OK` |
| `python manage.py test pedidos` | **1.648 pruebas, `OK` (2 omitidas), 2.315 s** |

La suite completa se corrió con un envoltorio temporal, equivalente al comando, que además anotó qué pruebas disparan el rechazo nuevo: solo R28, R29 y R30. Ninguna prueba anterior pasa porque su edición haya dejado de guardarse por esta regla.

### Pruebas existentes que chocan (explicadas antes de cambiarlas)

Las 8 preparan un pedido **sin ítems**, lo editan sin `items_json` y esperan que se guarde. Con la regla nueva se rechaza. No apuntan a un defecto del arreglo: lo que cada una comprueba no tiene que ver con los ítems.

| Prueba | Qué comprueba |
| :----- | :------------ |
| `test_estado_pago` · ciclo completo | El estado financiero sigue a los pagos |
| `test_eventos_negocio` · `test_pedido_modificado` | Editar deja un evento |
| `test_fechas` (4 pruebas de `FechaDeEntregaAlEditarTests`) | La fecha de entrega al editar |
| `test_fronteras_transaccionales` · bajar el valor de venta | El estado financiero al editar |
| `test_regresiones` · R11 | Lo mismo |

**Cambio aprobado por el desarrollador (2026-12-31) y aplicado:** un ítem en el pedido de cada prueba (en `test_estado_pago`, en el envío que lo crea). Las comprobaciones no se tocaron.

## Pendiente y riesgos

- ~~Desplegar (3.45). Es urgente: hasta entonces, guardar «Editar» en un pedido sin ítems lo deja en $0.~~ Desplegada el 2026-12-31 ([producción](bitacora-14-09-produccion.md)).
- Los 127 pedidos sin ítems de la réplica ya no se podrán editar sin agregar al menos uno, y el total pasará a ser la suma (P3).
- No se sabe cuántos ya quedaron en $0 (P2).
- La regla nueva no está anotada en `logica-de-negocio.md`: se puede sumar al redactar la regla de ítems de la 14-08.
