# Iteración 15-08 · Listados, detalles y estadísticas de negocio

- **Épica:** 15 · Diseño visual
- **Estado:** Terminada, con salvedades (2026-12-29). En producción como `v15.8-listados-detalles` (commit `71b4241`); retroceso `v15.7-estadisticas-bd`, no usado ([producción](../../99_bitacora/epica-15-diseno-visual/bitacora-15-08-produccion.md)). Texto anterior: En revisión (2026-12-29): código en `e2e80e1`; las tres etapas revisadas por el desarrollador en la réplica; `v15.8-listados-detalles` preparado y sin desplegar ([`despliegue.md`, 3.42](../../../docs/operacion/despliegue.md)); [bitácora de la etapa C](../../99_bitacora/epica-15-diseno-visual/bitacora-15-08-c.md). Antes: detalles, [bitácora de la etapa B](../../99_bitacora/epica-15-diseno-visual/bitacora-15-08-b.md); listados y paginación, [bitácora de la etapa A](../../99_bitacora/epica-15-diseno-visual/bitacora-15-08-a.md). Texto anterior: Pendiente
- **Subfase del plan:** ninguna (anexo 5.4 del plan; RDA-032)
- **Depende de:** 15-02
- **RDA relacionadas:** RDA-032
- **Hallazgos que cierra:** AUD-05-001 y AUD-05-028 (desde el 2026-12-25); aporta a AUD-06-002, AUD-06-003, AUD-06-004 y AUD-06-005
- **Cambio de esquema:** Ninguno
- **Respaldo previo al despliegue:** Sí, el de rutina
- **Etiqueta propuesta:** `v15.8-listados-detalles`
- **Referencia visual:** Listado: [oscuro](referencias/capturas/listado-pedidos-oscuro.webp) · [claro](referencias/capturas/listado-pedidos-claro.webp) · HTML en `referencias/html/listado-pedidos-*.html`. Detalle: [oscuro](referencias/capturas/detalle-pedido-oscuro.webp) · [claro](referencias/capturas/detalle-pedido-claro.webp) · HTML en `referencias/html/detalle-pedido-*.html`
- **Reglas comunes:** [definición de la épica](definicion-epica-15.md#reglas-comunes-a-todas-las-iteraciones)

## Objetivo

Que las pantallas de consulta, entre ellas las dos más visitadas (detalle y listado de pedidos), compartan una misma tabla, una misma ficha y los mismos estados.

## Qué hay hoy

Leído en `main` = `e20300c` (2026-12-15). Verificar de nuevo en el paso 0.

- **Listados:** `lista_pedidos`, `lista_cotizaciones`, `lista_pagos`, `lista_clientes`, `lista_productos` y `respaldar_bd`.
- **Detalles:** `detalle_pedido`, `detalle_cotizacion`, `detalle_pago` y `detalle_producto`.
- **Estadísticas:** `estadisticas_pedidos` y `estadisticas_pagos`.
- El listado de pedidos llama «Completado» al estado que el resto llama «Terminado».
- En cotizaciones, la columna «Acciones» puede quedar fuera de la vista a pantalla completa (AUD-05-001; su causa no se investigó).
- `estadisticas_pagos` es la pantalla con más textos de bajo contraste en modo claro (55) y más texto diminuto (48).
- El saldo en $0 se muestra en rojo, como si fuera un problema.

## Tareas

Un commit por bloque y un solo despliegue: el propósito es uno, aplicar el sistema a las pantallas de consulta.

**(2026-12-28, decidido [dicho]) Tres etapas y un solo despliegue:** A, listados y paginación (bloque A y puntos D1 y D2); B, detalles (bloque B y punto D3); C, estadísticas (bloque C). Los enlaces de página **no cambian**: codificar la búsqueda queda anotado, y el orden que se pierde al pasar de página se anota como propuesta (2026-12-29 [dicho]).

**A · Listados**

1. Filtros de pedidos en una fila compacta con su cantidad; el activo con borde amarillo y `aria-current`. Se mantienen los parámetros de búsqueda, filtro, orden y página en los enlaces.
2. Búsqueda dentro del recuadro de la tabla, con etiqueta accesible.
3. Tabla común: encabezados de 12 px sin mayúsculas, filas de 56 px, el nombre del cliente como encabezado de fila y números alineados a la derecha con cifras de ancho fijo.
4. **Acciones siempre visibles a 1280 y a 1366 px.** En AUD-05-001, primero reproducir y anotar la causa; después corregirla.
5. Los encabezados que ordenan pasan a ser botones con `aria-sort` en su celda, conservando `data-sort` (`initTableSorting`).
6. Estados del pedido con `_estado.html`. Las cotizaciones usan la misma pieza con sus propios estados.
7. Bajo 768 px, cada fila se muestra como lista.

**B · Detalles**

1. `detalle_pedido` según la referencia: estado, resumen, entrega con su plazo y acciones arriba; detalle e imagen; ítems; y abajo cliente y finanzas.
2. **Finanzas:** el saldo es la cifra principal. En amarillo si falta, en verde con «Pagado» si es 0. Barra SVG de avance y lo pagado sobre el total.
3. Las acciones según el estado siguen siendo las de hoy, con los mismos formularios POST y confirmaciones.
4. El detalle de cotización, pago y producto usa la misma ficha.
5. ~~«Imprimir Orden» se revisa en la vista previa del navegador: **debe salir igual que antes**.~~ **(2026-12-25)** «Imprimir» del detalle de pedido y del detalle de pago sale en blanco: **se arregla aquí** (AUD-05-028 [dicho]). Causa vista en la 15-02: el bloque `@media print` de `static/css/index.css` oculta todo salvo `.card`, y ninguna plantilla tiene esa clase desde `c038776`. Se revisa en la vista previa del navegador.

**C · Estadísticas de pedidos y de pagos**

1. Sistema, contraste y texto mínimo de 12 px, sin cambiar métricas ni gráficos de fondo.
2. Las barras usan atributos SVG. «Cobrar (WhatsApp)» como ~~botón secundario~~ de al menos 24 px de alto y separado del siguiente. **(2026-12-29 [dicho])** WhatsApp va relleno en `#25D366` con texto e ícono negros, aquí y en el detalle de pedido.

**Recibido el 2026-12-25 (bloque B)**

6. **Fecha del detalle de pago.** La fila «Fecha y Hora» se lee como «23 23-03 diciembre»: debe leerse «23 de diciembre, 2026» (decisión del 2026-12-25 [dicho]). **Causa (leída en la plantilla, sin ejecutar):** `pago_detail.html:100` usa `date:"d de F, Y"`, y en el filtro `date` las letras sin escapar son códigos de formato: la «d» de «de» repite el día y la «e» escribe la zona horaria (`-03`). El texto literal se escapa (`d \d\e F, Y`), como ya hace `cotizacion_detail.html:33`.
7. **(2026-12-25, decidido al iniciar la 15-03) Hora del detalle de pago.** La misma fila muestra la hora con `H:i A`: 24 horas seguido de AM/PM. Se arregla junto con la fecha [dicho]. Se escribe en un solo formato (propuesta: `H:i`, como el pie de la misma pantalla).

**D · Recibido el 2026-12-24**

1. **Paginación bajo 640 px.** En `lista_pedidos` y `lista_cotizaciones` los controles hoy no se ven (`templates/partials/_paginacion.html`, estilo `iconos`, con `hidden` bajo 640 px). Deben verse y poder usarse.
2. **Etiqueta en inglés.** El `aria-label="Pagination"` de ese parcial pasa a «Paginación».
3. **Color de advertencia.** Los tonos `amber` del detalle de pago pasan a los tokens del sistema.

## Qué no cambia

- Las consultas, la paginación (tamaño de página y enlaces; lo que se ve se corrige en el bloque D), el orden y los filtros.
- Los textos de WhatsApp y sus enlaces.
- El HTML enriquecido se sigue mostrando con `html_seguro` (04-07).

## Pruebas

- Ninguna pantalla muestra «Completado».
- Cada botón de ícono tiene `aria-label` con el número o nombre del registro.
- Los enlaces de página conservan búsqueda, filtro y orden.
- Saldo 0 no usa el color crítico.
- Los oráculos de dinero y las pruebas de consultas por pantalla siguen en verde sin cambiar sus cifras.

## Criterios de aceptación

- [x] `listado-pedidos` y `detalle-pedido` coinciden con sus referencias, a juicio del desarrollador. _(2026-12-29: revisó las tres etapas en su réplica y quedó conforme [dicho].)_
- [x] **(2026-12-25)** El detalle de pago muestra la fecha como «día de mes, año» (por ejemplo, «23 de diciembre, 2026»), sin números repetidos ni zona horaria, con una prueba que lo compruebe. _(Prueba de la etapa B; suite `OK`.)_
- [x] **(2026-12-25)** La hora del detalle de pago no mezcla el formato de 24 horas con AM/PM, con una prueba que lo compruebe. _(Prueba de la etapa B; suite `OK`.)_
- [x] AUD-05-001: causa anotada y «Acciones» visible a 1280, 1366 y 1440 px en los seis listados. _(Causa en la bitácora A; medido en la etapa C.)_
- [x] A 360 px, las doce pantallas sin desplazamiento horizontal de página. _(Medido en la etapa C, en claro y en oscuro.)_
- [x] Ningún texto bajo el contraste mínimo ni bajo 12 px en las doce. _(Medido en los textos, en la etapa C; no cubre íconos ni estados al pasar el puntero.)_
- [x] ~~La orden impresa sale igual que antes.~~ **(2026-12-25)** La vista previa de impresión del detalle de pedido y del detalle de pago muestra los datos del registro, sin el menú ni los botones, con la aplicación en claro y en oscuro. _(Emulada en la etapa B; el desarrollador la revisó en su réplica [dicho].)_
- [x] Mismas consultas que antes en las doce (medido). _(Seis listados en la A, cuatro fichas en la B y dos estadísticas en la C.)_
- [x] A 360 × 800, con más de una página, `lista_pedidos` y `lista_cotizaciones` muestran los controles de paginación, y desde ellos se llega a la página siguiente y se vuelve. _(Etapa A.)_
- [x] Ninguna plantilla contiene «Pagination» (búsqueda) y la navegación de páginas se anuncia como «Paginación». _(Búsqueda y pruebas, etapas A y C.)_
- [x] La plantilla del detalle de pago no tiene ningún tono `amber` (búsqueda). _(Etapas B y C.)_

Los criterios se comprobaron en local. ~~En producción falta el despliegue y sus comprobaciones.~~ **(2026-12-29)** Desplegada y comprobada: ver «Cierre».

## Cierre (2026-12-29)

Desplegada como `v15.8-listados-detalles` y verificada en producción, sin retroceso: el respaldo verificado se hizo antes del checkout, las comprobaciones P4 a P16 de [`despliegue.md`, 3.42](../../../docs/operacion/despliegue.md) quedaron conformes y sin errores [dicho] y el registro del servidor no sumó errores [consola]. En producción: AUD-05-001 (P6), AUD-05-028 (P11) y AUD-05-030 (P4). Las mediciones de anchos, contraste, tamaños de texto y consultas son las de local.

**Salvedades:**

- No se provocaron en producción: un saldo negativo o un total en $0; listados sin registros y cobranza vacía; un cliente sin teléfono; estados de cotización que no existan; los cambios de estado, la conversión, la eliminación, la edición y el registro de pagos.
- Sin evidencia en Safari, Firefox, lector de pantalla ni impresora real (15-10).

## Fuera de alcance

- Filtros y exportación de clientes, contar cotizaciones y etiquetas de «activos» (AUD-05-021 a AUD-05-024): Épicas 10 y 14.
- ~~La impresión en blanco del detalle de pago (AUD-05-028) y la alineación del gráfico de pedidos (AUD-05-030): Épica 14.~~ **(2026-12-25)** AUD-05-028 pasó a esta iteración (bloque B, tarea 5). La alineación del gráfico de pedidos (AUD-05-030) sigue en la Épica 14. Si ya está resuelta, se conserva. **(2026-12-29 [dicho])** La etapa C la resolvió en local al hacer legible el gráfico.

## Datos requeridos del cliente

- Ninguno.
