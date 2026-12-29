# Bitácora 15-08 · Listados, detalles y estadísticas de negocio: etapa B (detalles)

- **Fecha:** 2026-12-29
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** En curso (etapa B de tres). Sin commit, etiqueta ni despliegue.

## Resumen

Los detalles de pedido, cotización, pago y producto usan la misma ficha. El pedido sigue la referencia: estado, resumen, entrega con su plazo y acciones arriba; detalles e imagen; ítems; y abajo cliente y finanzas, con el saldo como cifra principal y una barra de avance en SVG. «Imprimir» de pedido y de pago muestra el registro (AUD-05-028). La fecha y la hora del pago quedaron corregidas y el detalle de pago no tiene tonos `amber`. Sin migraciones, dependencias ni consultas nuevas. C (estadísticas) no se empezó.

## Decisiones del desarrollador (2026-12-29)

- Los listados de la etapa A, revisados en la réplica: conformes.
- El cambio de contraste del pie (`templates/base.html`) de la etapa A se queda, como **cambio extra aprobado**.
- El plazo se muestra solo en pedidos pendientes y en proceso con fecha; en terminados, solo la fecha.
- El título del detalle de pedido pasa a «Pedido #N».
- La impresión se corrige solo en los detalles de pedido y de pago; las demás pantallas quedan como están y se recomienda dónde resolverlas (ver «Pendientes y riesgos»).
- Editar y eliminar un pago quedan siempre a la vista.
- Borrar `pending-actions-outline`, `cached-outline`, `edit-note-outline` y `send-outline`, que quedaban sin uso.

## Paso 0

`main` limpio en `2bc5fc7`.

| Pantalla | Vista | Acciones (igual antes y después) |
| :------- | :---- | :------------------------------- |
| Pedido | `views/pedidos.py::detalle_pedido` | Pendiente: iniciar (POST). En proceso: terminar (POST). Terminado: reabrir (enlace). Siempre: editar, eliminar, ingresar pago si hay saldo, editar y eliminar cada pago, WhatsApp |
| Cotización | `views/cotizaciones.py::detalle_cotizacion` | PDF siempre; convertir, editar y eliminar si no está aceptada |
| Pago | `views/pagos.py::detalle_pago` | Volver, editar, imprimir, ver el pedido |
| Producto | `views/productos.py::detalle_producto` | Volver, editar, eliminar |

- Las acciones no cambian según el usuario: las cuatro vistas solo exigen sesión.
- Los únicos formularios POST son los dos cambios de estado, con `data-bloquear-envio`. Eliminar lleva a una página de confirmación.
- El modal `modal-confirmacion` del detalle de pedido no lo abre nadie (no hay ningún `data-confirm`). Se dejó como estaba.
- JavaScript: `data-accion="imprimir"` en `static/js/index.js`, que no cambió.

## Saldo negativo y total 0

| Caso | Antes | Ahora |
| :--- | :---- | :---- |
| Pagado de más | «Pagado» y «Pendiente» en rojo con `$-2 000`; en el pago, «Pagado Totalmente» | Lo mismo: «Pagado», saldo en rojo, barra al 100 % y «Pagado $12 000 de $10 000» |
| Total 0 | «Pagado» y «Pendiente $0» en rojo | `$0` en verde con «Pagado» y barra al 100 % (PAG-04) |

No se escribieron textos nuevos para estos casos.

## Contradicciones

1. La referencia titula «Pedido #357» y una prueba exigía «Detalles del Pedido»: lo decidió el desarrollador.
2. La referencia da a «Eliminar» un borde rojo; `DESIGN.md` 5.1 pide borde `control` y texto `critico`. Se siguió `DESIGN.md`.
3. La tabla de pagos de la referencia no tiene «Nota / Ref.» ni editar y eliminar. Se conservaron.
4. La tabla de ítems de la referencia se desplaza en horizontal y la iteración exige que no haya desplazamiento a 360 px: bajo 768 px cada ítem se muestra como lista.
5. «Zona de Riesgo» del producto dice que al eliminarlo los pedidos antiguos conservan su registro, pero un producto usado en un ítem no se puede eliminar (`PROTECT`). No se cambió el texto.

## Qué cambió

- **B1 y B3:** ficha del pedido según la referencia; mismos formularios, enlaces y texto de WhatsApp. El plazo usa `plazo_en_palabras` del trabajo semanal; con atraso va en rojo.
- **B2:** saldo en `urgente` si hay deuda, `normal` con «Pagado» si es 0 y `critico` si es negativo; barra SVG con `{% localize off %}`, calculada con el pagado ya anotado.
- **B4:** cotización, pago y producto con la misma ficha.
- **B5:** `index.css` suma reglas de impresión que dependen todas de `data-imprimible`: negro sobre blanco, sin menú, botones ni pie, también en modo oscuro. El bloque anterior no se tocó y las demás pantallas siguen en blanco, como hoy. El PDF de cotización no usa esta hoja.
- **B6 y B7:** «23 de diciembre, 2026» y hora `H:i`.
- **D3:** tokens del sistema en el detalle de pago.

### Cambios visibles que salen de la referencia o de la ficha

- Pedido: títulos «Cliente», «Detalles del trabajo», «Imagen de referencia», «Producto o servicio», «Precio unitario» y «Total del pedido»; botones «Terminar pedido» e «Ingresar pago»; fechas como «29 dic 2026»; las tres cajas de montos pasan a saldo, «Pagado X de Y» y barra; el método de pago va sin ícono; los rótulos «Nombre», «Teléfono», «Email», «Resumen del Pedido» e «Historial de Transacciones» ya no se ven (los tres primeros y el último se anuncian al lector de pantalla); «Enviar WhatsApp» deja de ser verde.
- Botones de encabezado en estilo secundario («Imprimir», «Editar» del producto y «Descargar PDF», que era rojo).

### Decisiones del agente en pantallas sin referencia

Se aplicaron sin consultar antes, entendiéndolas como parte de «la misma ficha». Se pueden deshacer:

- Cotización: el título pasa a ser el encabezado de la tarjeta (sin el rótulo «Título»), «Cliente» y «Condiciones» van abajo en dos tarjetas y «Editar» y «Eliminar» son botones arriba.
- Pago: el monto va primero (antes: ID, cliente, monto) y la etiqueta de estado ya no va en mayúsculas.
- Producto: unidad, número y fecha arriba; precio y «Zona de Riesgo» abajo.

## Archivos creados, modificados o eliminados

| Archivo | Cambio |
| :------ | :----- |
| `pedidos/templates/pedidos/pedidos/pedido_detail.html` | Ficha según la referencia e impresión |
| `pedidos/templates/pedidos/cotizaciones/cotizacion_detail.html` | Ficha común |
| `pedidos/templates/pedidos/pagos/pago_detail.html` | Ficha común, fecha, hora, tokens e impresión |
| `pedidos/templates/pedidos/productos/producto_detail.html` | Ficha común |
| `pedidos/views/pedidos.py` | Plazo, atraso y avance para la plantilla |
| `templates/partials/_boton.html` | Variante `eliminar` y parámetro `accion` |
| `static/css/index.css` | Reglas de impresión |
| `static/css/tailwind.css` | Compilado por el desarrollador (90.252 bytes; antes 93.588) |
| `static/icons/` | Eliminados `pending-actions-outline.svg`, `cached-outline.svg`, `edit-note-outline.svg` y `send-outline.svg` |
| `pedidos/tests/test_detalles_diseno.py` | Pruebas nuevas |
| `pedidos/tests/test_componentes.py` | El título esperado del detalle de pedido (ver abajo) |

## Verificación

- **Pruebas primero:** las nuevas se corrieron contra las plantillas anteriores y fallaron (11 fallos y 18 errores, contando subcasos). Las de acciones por estado ya pasaban: son de caracterización. La de fecha mostró el defecto: «23 23-03 diciembre, 2026 | 14:05 PM».
- **Prueba existente ajustada:** `EncabezadosDeSiempreTests`. El título esperado del detalle de pedido pasa de «Detalles del Pedido» a «Pedido #». Aquí cambia lo que comprueba, con autorización del desarrollador.
- **Suite:** `python manage.py test pedidos`, 1.521 pruebas `OK` (2 omitidas), con los estilos ya compilados. Son 18 más que al cierre de la etapa A.
- `python manage.py check`: sin problemas. `python manage.py makemigrations --check --dry-run`: sin cambios.
- **Consultas por pantalla** (usuario común, datos inventados, antes → después): pedido sin ítems 6 → 6; pedido con 2 ítems y 3 pagos 8 → 8; pago 6 → 6; cotización 4 → 4; producto 3 → 3. La consulta por ítem del pedido ya estaba registrada (AUD-05-036).

### Revisión de pantallas

La hizo el agente con Playwright MCP (Edge sin ventana) contra `manzagrafica_e2e` en el puerto 8001, con datos inventados.

| Pantalla | Anchos | Modos | Resultado |
| :------- | :----- | :---- | :-------- |
| Pedido (en proceso atrasado, pendiente, terminado con imagen, pagado de más) | 360, 768, 1280 y 1366 | Claro y oscuro | Sin desplazamiento horizontal |
| Cotización (vencida y aceptada) | 360, 768, 1280 y 1366 | Claro y oscuro | Sin desplazamiento horizontal |
| Pago (con saldo y pagado) | 360, 768, 1280 y 1366 | Claro a 768; oscuro en los cuatro | Sin desplazamiento horizontal |
| Producto | 360, 768, 1280 y 1366 | Claro y oscuro | Sin desplazamiento horizontal |

No se miraron todas las combinaciones de pantalla, ancho y modo.

- **Contraste y texto mínimo:** sin textos bajo el mínimo ni bajo 12 px en las mediciones, hechas en las cuatro pantallas, en claro y en oscuro. No se midió cada ancho ni cada estado.
- **Botones:** 44 px; los de cada pago, 40 px desde 768 px y 44 px bajo ese ancho.
- **Teclado:** en el detalle de pedido, las acciones se recorren en orden y el foco se ve.
- **Impresión:** emulada con `media: print` en pedido y pago, en claro y en oscuro: registro en negro sobre blanco, sin menú ni botones. A 794 px (ancho de A4) el pedido de prueba más largo usa dos hojas sin recortes. El listado de pedidos sigue en blanco. El punto de color del estado no se imprime; el nombre del estado, sí.
- **Consola:** sin errores de la aplicación.

## Migraciones

- Ninguna.

## Criterios de aceptación

- [ ] `detalle-pedido` coincide con la referencia: lo juzga el desarrollador.
- [x] Fecha del pago como «23 de diciembre, 2026», con prueba.
- [x] Hora `H:i`, con prueba.
- [x] A 360 px no hay desplazamiento horizontal en los cuatro detalles.
- [x] Sin texto bajo contraste ni bajo 12 px en lo medido.
- [x] La vista de impresión muestra los datos del registro, sin menú ni botones, en claro y en oscuro (emulada).
- [x] Mismas consultas por pantalla.
- [x] La plantilla del detalle de pago no tiene ningún tono `amber`.
- [x] Saldo 0 sin color crítico, con prueba.

## Entorno de revisión

- Los datos se sembraron y borraron dos veces en `manzagrafica_e2e`; quedó en sus conteos de partida (872 clientes, 55 productos, 58 pedidos, 35 pagos, 0 cotizaciones). El folio de cotización avanzó.
- El primer intento de sembrado quedó cortado y dejó un cliente y tres productos inventados; se detectó por los conteos y se borró.
- Se creó una imagen de prueba en `media/referencias/` y se borró.
- Bloqueos del entorno, sin efecto en el resultado: un comando que nombraba `DESIGN.md` (se leyó con la herramienta de lectura); los hooks de `.env`, por un comodín en un filtro y por un intento con código en línea; el de comandos frágiles, por un heredoc; y el de `browser_evaluate`, por usar `location`. Se rehicieron sin esas construcciones.

## Pendientes y riesgos

- Revisar los cuatro detalles con los datos reales de la réplica (puerto 8000).
- Imprimir de verdad desde el navegador que usa el negocio. La impresión usa `:has`, que no tienen navegadores antiguos (Firefox anterior a la versión 121); en ellos seguiría en blanco, como hoy.
- No se probó con lector de pantalla, en un teléfono real ni en otro navegador.
- **Las demás pantallas imprimen en blanco.** Recomendación: resolverlo en la 15-10 (revisión final y limpieza), que ya revisa las reglas sin uso de `index.css`; el bloque `.card` es una de ellas. Ahí se decide qué pantallas deben imprimirse.
- AUD-05-028 sigue abierto en `auditoria-tecnica.md` hasta el despliegue.
- Observado y no cambiado: en el pedido, la cantidad y el subtotal salen con decimales («2,00», «$979 422,00»).

## Commit sugerido

`Épica 15 - Iteración 15-08: etapa B, detalles con una ficha común, saldo y avance, impresión de pedido y pago, y fecha y hora del pago corregidas.`
