# Iteración 14-09 · Editar un pedido sin ítems deja el total en $0

- **Épica:** 14 · Mantenimiento
- **Estado:** ~~En revisión (2026-12-31): corregido y probado en local; faltan el commit y el despliegue.~~ **Terminada (2026-12-31):** desplegada y con día 0 hecho, sin vuelta atrás ([bitacora-14-09](../../99_bitacora/epica-14-mantenimiento/bitacora-14-09.md), [producción](../../99_bitacora/epica-14-mantenimiento/bitacora-14-09-produccion.md)). El rechazo del servidor no se probó en producción. P1 a P3 siguen abiertas.
- **Subfase del plan:** ninguna (RDA-022).
- **Depende de:** nada. Es Crítica y urgente: tiene despliegue propio y va **antes** que la 14-08 (decisión del desarrollador, 2026-12-31).
- **RDA relacionadas:** RDA-007, RDA-019, RDA-021, RDA-022.
- **Hallazgo que atiende:** AUD-05-040 (Crítica).
- **Cambio de esquema:** ninguno, sin migraciones ni dependencias.
- **Despliegue:** propio. Etiqueta ~~propuesta~~ `v14.6-edicion-sin-items` sobre `2a37cbd`, desplegada el 2026-12-31; retroceso `v15.10-cierre-visual`.

## Objetivo

Que abrir y guardar «Editar» nunca reemplace por $0 el total de un pedido ni de una cotización, y que ninguna edición pueda dejar un registro sin ítems.

## Reproducción (datos inventados)

Hecha el 2026-12-31 en Edge contra `manzagrafica_e2e` (puerto 8001), con usuario común, sobre un pedido de $50.000 y una cotización de $42.000, ambos sin ítems. Los datos de prueba se borran al terminar.

| Paso | Pedido | Cotización |
| :--- | :----- | :--------- |
| Abrir «Editar», sin tocar nada | El campo «Valor Total» dice **0** (la caja de «Pagos del Pedido» aún dice $50.000) | El total dice **0** |
| Guardar | Queda en **$0** y pasa a **PAGADO** sin ningún pago | Queda en **$0** |

En la réplica hay **127 pedidos sin ítems y 0 cotizaciones** (conteo del 2026-12-31, dicho por el desarrollador). El conteo no dice por qué no tienen ítems ni cuántos ya quedaron en $0.

## Causa raíz

| Dónde | Qué hace |
| :---- | :------- |
| `pedidos/views/pedidos.py`, `pedidos/views/cotizaciones.py` (precarga) | Sin ítems, `items_json` es `"[]"`, un texto no vacío |
| `static/js/index.js` (carga inicial) | Con cualquier texto no vacío llama a `renderTable`, que suma la lista y **escribe 0** en el total de solo lectura |
| `services/pedidos.py`, `services/cotizaciones.py` | `if items_json:` es verdadero con `"[]"`: borra los ítems, no crea ninguno y guarda el total que llegó |
| `services/pagos.py` | Con total $0 y sin pagos, el estado financiero queda en PAGADO |

El mismo camino deja en $0 un registro **con** ítems si se quitan todos y se guarda.

## Severidad: Crítica

Pérdida silenciosa de datos comerciales en producción (definición de la Épica 14): el total acordado se reemplaza por $0 con solo abrir y guardar, sin aviso, no queda copia en la aplicación y el pedido pasa a verse como pagado.

## Decisiones del desarrollador (2026-12-31, dichas)

- Editar un pedido o una cotización exige que quede al menos un ítem, **en pantalla y en el servidor**, con un mensaje claro.
- Si no llegan ítems (`items_json` vacío) y el registro ya tiene, se conservan, como hasta ahora.
- Una lista vacía se rechaza y no se guarda nada.
- Al cargar sin ítems, la pantalla no pisa el total guardado.
- Exigir ítems **al crear** queda como pregunta abierta; no se implementa.
- Nada de la regla de decimales: es de la 14-08.

## Diseño

### Servidor

- En `editar_pedido` y `editar_cotizacion`, dentro del `transaction.atomic()`: si el registro termina sin ítems, el servicio lanza `SinItems` y se revierte todo (datos, ítems, estado financiero y evento). Cubre la lista vacía (`[]`, `{}` o `""`) y el envío sin `items_json` sobre un registro sin ítems.
- La función que crea los ítems devuelve cuántos creó: en el camino normal no se agrega ninguna consulta.
- Las dos vistas de edición capturan `SinItems` fuera del bloque, registran en `INFO` (sin contenido) y vuelven al formulario. `SinItems` no está en `ERRORES_DE_ITEM`.
- Tras el rechazo, el campo «Valor Total» (y en el pedido, la caja de «Pagos del Pedido») muestran lo guardado y no lo enviado. El resto del formulario vuelve como lo dejó la persona.

Texto del rechazo:

> **No se guardó: falta al menos un producto.**
> Agrega al menos uno a la lista y vuelve a guardar. El total se calculará con los productos de la lista; lo que estaba guardado no cambió.

### Pantalla

- Al cargar con una lista vacía, `index.js` no llama a `renderTable`: el total queda como lo entregó el servidor.
- Los formularios de **edición** llevan `data-exige-items`. Al enviar con la lista vacía, `index.js` detiene el envío (antes que los bloqueos de doble envío, para que el botón no quede en «Guardando…») y muestra el aviso «Falta al menos un producto».
- Los formularios de creación no cambian.

## Consecuencias que hay que tener presentes

- **Los pedidos sin ítems ya no se pueden editar sin agregar al menos uno**, tampoco para cambiar solo la fecha o el resumen. Al agregarlo, el total pasa a ser la suma de los ítems: para conservar el monto acordado hay que escribir precios que sumen lo mismo, y los precios los cambia solo un superusuario.
- El cambio de estado y el registro de pagos no pasan por «Editar»: siguen funcionando igual.
- «Reabrir» un pedido sin ítems sigue creando otro sin ítems.
- El arreglo no recupera los totales que ya quedaron en $0.
- Si el servidor rechaza un envío que además traía una imagen nueva, el archivo puede quedar en `media/` sin referencia (ya pasa hoy con un ítem fallido). Con la pantalla actualizada el envío se detiene antes.

## Etapas

| Etapa | Qué | Quién |
| :---- | :-- | :---- |
| A | Reproducir en el puerto 8001 | Agente |
| B | Regresiones que fallan, sin tocar el código de la aplicación | Agente |
| C | Servidor y pantalla | Agente |
| D | Compilar los estilos (`python scripts/compilar_css.py`: cambian plantillas y `static/js/`) | Desarrollador |
| E | Suite, `check`, `makemigrations --check --dry-run` y recorrido a 360 y 1280 px, claro y oscuro | Agente |
| F | Commit, etiqueta, despliegue y día 0 | Desarrollador |

## Regresiones (fallan antes del arreglo)

R24 a R27 son de la 14-08. Están en `pedidos/tests/test_edicion_sin_items.py`.

| N.º | Qué comprueba | Antes del arreglo |
| :-- | :------------ | :---------------- |
| R28 | Editar un pedido con la lista vacía se rechaza con aviso y no cambia nada (ni total, ni estado, ni ítems, ni evento), tenga o no ítems | 302, se guarda |
| R29 | Lo mismo en la cotización | 302, se guarda |
| R30 | Editar sin `items_json` un registro que no tiene ítems se rechaza (pedido y cotización) | 302, se guarda |
| R31 | Los formularios de edición llevan `data-exige-items` y los de creación no; `index.js` no pinta una lista vacía al cargar y detiene el envío. Es una comprobación del HTML y del texto del archivo: el comportamiento se verifica en el navegador | No existe |

Pruebas de resguardo (pasan antes y después): sin `items_json` se conservan los ítems existentes; editar con ítems guarda; crear sin ítems sigue permitido.

## Criterios de aceptación

- [x] R28 a R31 fallaban antes del arreglo y pasan después; las dos corridas quedan anotadas.
- [x] Al abrir «Editar» un pedido o una cotización sin ítems, el total muestra el valor guardado.
- [x] Guardar sin ítems muestra el aviso, no envía el formulario y el botón sigue disponible.
- [x] Un envío armado a mano con lista vacía responde con el texto del rechazo y no cambia ninguna fila.
- [x] Con un ítem agregado, el registro se guarda con la suma de los ítems.
- [x] Crear un pedido o una cotización no cambia.
- [x] `python manage.py test pedidos` en `OK`, `check` sin errores y `makemigrations --check --dry-run` sin cambios.

## Despliegue y vuelta atrás

Sin migraciones ni dependencias. **Con `collectstatic`** (cambia `index.js`). Los pasos están en [`despliegue.md`](../../../docs/operacion/despliegue.md), sección 3.45.

1. **PC:** lista de comprobación previa, con los estilos compilados y la suite en verde.
2. **PC:** commit, `git push`, etiqueta anotada `v14.6-edicion-sin-items` y `push` de la etiqueta.
3. **PythonAnywhere:** respaldo de rutina, descargado y verificado.
4. **PythonAnywhere:** traer la etiqueta, `collectstatic` y Reload.
5. **Día 0, sin guardar nada:** abrir «Editar» en un pedido sin ítems (el total debe mostrar el monto, no 0) y pulsar el botón de guardar: debe salir el aviso y no guardar. **Salir sin guardar.** Revisar `server.log`.
6. **Aviso a quienes operan:** «Para guardar la edición de un pedido tiene que haber al menos un producto en la lista. En los pedidos antiguos sin productos, el total pasa a ser la suma de lo que agregues.»

**Vuelta atrás:** `git checkout v15.10-cierre-visual`, `collectstatic` y Reload. No hay esquema ni datos que revertir. Al volver atrás el defecto queda vivo de nuevo.

## Fuera de alcance

- La regla de dos decimales y el medio peso (14-08).
- Recuperar totales ya perdidos o corregir datos.
- Exigir ítems al crear.
- Comparar en el servidor el total con la suma de los ítems (Épica 09).

## Preguntas abiertas (`PENDIENTE_DESARROLLADOR`)

| # | Pregunta |
| :- | :------- |
| P1 | ¿Se exige al menos un ítem también al **crear** un pedido o una cotización? Hoy se puede crear sin ítems y con total $0 |
| P2 | ¿Cuántos de los 127 pedidos sin ítems ya están en $0 y qué se hace con ellos? Se puede contar con una consulta de solo lectura en la réplica; el monto anterior solo estaría en un respaldo |
| P3 | ¿Cómo edita el dueño un pedido antiguo sin ítems sin cambiarle el total acordado? Hoy, un superusuario agrega un ítem con el precio que corresponde |
