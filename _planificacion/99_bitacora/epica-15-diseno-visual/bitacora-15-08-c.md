# Bitácora 15-08 · Listados, detalles y estadísticas de negocio: etapa C (estadísticas)

- **Fecha:** 2026-12-29
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** En revisión. Confirmada en `e2e80e1`; sin etiqueta ni despliegue.

## Revisión del desarrollador y preparación del despliegue (2026-12-29)

- El desarrollador revisó en su réplica las tres etapas y quedó conforme, incluida la impresión de pedido y de pago [dicho]. No informó pantallas, anchos, equipos ni navegador.
- En `2c277f5` anotó en `DESIGN.md` el verde de WhatsApp (5.1) y la excepción en la sección 9: quedan resueltas las contradicciones 1 y 2 y la propuesta de más abajo.
- `v15.8-listados-detalles` quedó preparado en [`despliegue.md`, 3.42](../../../docs/operacion/despliegue.md), sin desplegar.
- Entre el checkout y el Reload, el proceso anterior puede dibujar las plantillas nuevas con datos, estilos y JavaScript anteriores (sin error 500, pero mal dibujadas). Se dedujo del código; no se probó.

## Resumen

Las estadísticas de pedidos y de pagos usan el sistema de diseño. El gráfico mensual se lee: números y puntos de tamaño real, alineados con su mes, y la línea llega completa. La cobranza se ve como lista en el celular. WhatsApp va relleno en verde con texto e ícono negros en los dos botones. No cambiaron métricas, cálculos, enlaces ni textos de WhatsApp. Sin migraciones, dependencias ni consultas nuevas.

## Decisiones del desarrollador (2026-12-29)

- La etapa B, revisada en la réplica: se aceptan sus cambios visibles, salvo WhatsApp. La impresión de pedido y pago, bien.
- WhatsApp va relleno en `#25D366` con texto e ícono negros en «Enviar WhatsApp» y «Cobrar (WhatsApp)». Reemplaza el «botón secundario» de la tarea C2.
- Las demás pantallas imprimen en blanco: queda anotado para la 15-10 y no se corrige.
- Gráfico: la misma curva, con los textos y puntos fuera del dibujo estirado. Resuelve también AUD-05-030.
- Línea amarilla cortada: se corrige.
- Tarjetas: como en el resto de la aplicación, neutras y sin íconos gigantes.
- Cobranza: lista en el celular.
- Borrar `trending-down-outline.svg`, que quedaba sin uso.

## Paso 0

`main` limpio en `5c11495`.

| Pantalla | Vista y plantilla | Métricas y gráficos | Enlaces |
| :------- | :---------------- | :------------------ | :------ |
| `estadisticas_pedidos` | `views/estadisticas.py`, `estadisticas/estadisticas_pedidos.html` | Pedidos del mes, crecimiento contra el mes anterior, eficiencia; gráfico de 12 meses en SVG | Ninguno |
| `estadisticas_pagos` | `views/estadisticas.py`, `estadisticas/estadisticas_pagos.html` | Ingresos del mes, terminados sin pagar (monto y cantidad), riesgo (cantidad y valor), proyección, tres barras de porcentaje, tabla de cobranza | «Ver Historial Completo» al listado de pagos; nombre del cliente al pedido; «Cobrar (WhatsApp)» |

- Las cuentas están en `selectors/estadisticas.py`, que no cambió. Ninguna de las dos pantallas tiene JavaScript propio.
- Consultas (usuario común, datos inventados): 6 y 6.
- Texto de WhatsApp de cobranza: «Hola {nombre}! Te escribimos de Manza Gráfica. Tu pedido #{id} ({resumen}) está TERMINADO y listo para retiro. El saldo pendiente es de ${saldo}.»
- Texto de WhatsApp del detalle de pedido: «Hola {nombre}! Te escribo de Manza Gráfica por el pedido #{id}: {resumen}.»

Medido antes del cambio en el gráfico: los números tenían 9 px de alto (2 px de ancho a 360 px), los puntos salían ovalados, los meses se juntaban a 360 px y la línea medía 1.227 unidades contra un trazo animado de 1.000, por eso se cortaba.

## Qué cambió

- **C1:** tarjetas, tipografía y colores del sistema en las dos pantallas; texto de 12 px como mínimo.
- **Gráfico:** la curva y el área siguen en el SVG estirado; los puntos, números, meses y eje van en capas sin estirar, con posiciones en porcentaje que entrega la vista. A 360 px se rotula un mes por medio. La línea usa `pathLength="1000"`.
- **C2:** las barras siguen en atributos SVG con `{% localize off %}`. «Cobrar (WhatsApp)» mide 44 px de alto.
- **Cobranza:** bajo 768 px cada deudor es una lista con su botón a la vista; desde 768 px sigue la tabla, con el estado «Terminado» (punto y nombre).
- **WhatsApp:** verde `#25D366` con negro en los dos botones; al pasar el puntero, brillo al 95 %.

### Cambios visibles menores

- En la lista del celular, el monto y la fecha llevan los rótulos «Deuda» y «Entrega», porque ya no hay encabezados de columna.
- El resumen del pedido en la cobranza ocupa hasta dos líneas (antes una) y completo al pasar el puntero.
- El eje vertical tiene su margen propio y cada número queda a la altura de su valor.
- Un deudor sin fecha de entrega muestra la celda vacía, como antes, y en el celular no muestra el rótulo.

## Archivos creados, modificados o eliminados

| Archivo | Cambio |
| :------ | :----- |
| `pedidos/templates/pedidos/estadisticas/estadisticas_pedidos.html` | Sistema de diseño y gráfico legible |
| `pedidos/templates/pedidos/estadisticas/estadisticas_pagos.html` | Sistema de diseño, lista en el celular y WhatsApp |
| `pedidos/templates/pedidos/pedidos/pedido_detail.html` | Verde de WhatsApp |
| `pedidos/views/estadisticas.py` | Posición de cada punto en porcentaje |
| `static/css/tailwind.css` | Compilado por el desarrollador (88.281 bytes; antes 90.252) |
| `static/icons/trending-down-outline.svg` | Eliminado |
| `pedidos/tests/test_estadisticas_diseno.py` | Pruebas nuevas |

## Verificación

- **Pruebas primero:** las nuevas se corrieron contra las plantillas anteriores y fallaron (18 fallos y 3 errores, contando subcasos); las de caracterización ya pasaban. El rótulo «Entrega» sin fecha se corrigió con una prueba escrita antes.
- **Pruebas existentes:** ninguna se ajustó.
- **Suite:** `python manage.py test pedidos`, 1.536 pruebas `OK` (2 omitidas), con los estilos ya compilados. Son 15 más que al cierre de la etapa B.
- `python manage.py check`: sin problemas. `python manage.py makemigrations --check --dry-run`: sin cambios.
- **Consultas** (antes → después): estadísticas de pedidos 6 → 6; estadísticas de pagos 6 → 6.

### Las doce pantallas

Revisadas por el agente con Playwright MCP (Edge sin ventana) contra `manzagrafica_e2e` en el puerto 8001, con datos inventados: los seis listados, los cuatro detalles y las dos estadísticas. «Respaldar BD» se revisó con un superusuario temporal y respaldos simulados.

| Criterio | Cómo se midió | Resultado |
| :------- | :------------ | :-------- |
| Sin desplazamiento de página a 360 px | A 360 × 800, ancho desplazable menos ancho visible de `main` y del documento | 0 en las doce, en claro y en oscuro |
| Contraste | Cada elemento con texto propio: color del texto (relleno en SVG) contra el primer fondo opaco que lo contiene; mínimo 4,5 y 3 en texto grande | Ningún caso en las doce a 360 px, en claro y en oscuro. En claro, también las dos estadísticas y los detalles a 1280 px |
| Texto de 12 px como mínimo | El menor tamaño de letra entre esos mismos elementos | 12 px en las mismas mediciones |
| «Acciones» visible en los seis listados | A 1280, 1366 y 1440 px, borde derecho de cada botón contra el contenedor de la tabla, y desborde de la tabla | Ningún botón fuera y desborde 0, en claro |
| Sin «Completado» | Búsqueda en `pedidos/templates` | Sin resultados |
| Sin «Pagination» | Búsqueda en `pedidos/templates` | Sin resultados |
| Sin `amber` en el detalle de pago | Búsqueda en las plantillas y en la pantalla dibujada | Ninguno. Queda `amber` en la confirmación para eliminar un pedido, fuera de esta iteración |

La medición no cubre íconos, texto sobre degradados ni estados al pasar el puntero.

- **WhatsApp:** fondo `rgb(37, 211, 102)` y texto negro en el detalle de pedido; contraste calculado 10,6:1 (con blanco sería 2,0:1).
- **Teclado:** en la cobranza, «Ver Historial Completo», los cuatro clientes y los tres «Cobrar» se recorren en orden, con contorno de 2 px.
- **Tamaño:** «Cobrar» y «Ver Historial Completo» miden 44 px de alto; los enlaces de cliente, 24 px como mínimo. La separación entre botones se vio en las capturas, sin medirla.
- **Gráfico:** revisado a 1280 px y 360 px, con y sin animación.
- **Consola:** sin errores.

## Migraciones

- Ninguna.

## Criterios de aceptación

- [x] `listado-pedidos` y `detalle-pedido` frente a sus referencias: aceptados por el desarrollador (etapa A conforme; etapa B, salvo WhatsApp, corregido aquí).
- [x] Fecha del pago como «23 de diciembre, 2026», con prueba (etapa B).
- [x] Hora `H:i`, con prueba (etapa B).
- [x] AUD-05-001: causa anotada (etapa A) y «Acciones» visible a 1280, 1366 y 1440 px.
- [x] A 360 px, las doce pantallas sin desplazamiento horizontal.
- [x] Sin texto bajo contraste ni bajo 12 px en lo medido.
- [x] La vista de impresión del pedido y del pago muestra el registro (etapa B; «bien», dicho).
- [x] Mismas consultas: medidas en la etapa que tocó cada pantalla.
- [x] Paginación a 360 px en pedidos y cotizaciones (etapa A).
- [x] Ninguna plantilla contiene «Pagination».
- [x] El detalle de pago no tiene tonos `amber`.

## Contradicciones

1. `DESIGN.md` 9 pide nombres de token y no hexadecimales; las dos plantillas escriben `#25D366` por la decisión del 2026-12-29. Ninguna guardia lo impidió y no se tocó ninguna.
2. `DESIGN.md` 5.1 no tiene una variante para WhatsApp.
3. La tarea C2 dice «botón secundario»: la reemplaza la decisión.
4. «Fuera de alcance» deja AUD-05-030 en la Épica 14: se resolvió aquí, con aprobación.
5. `DESIGN.md` 8 no admite entradas animadas; el gráfico ya se dibujaba solo al cargar y sigue así. Con movimiento reducido aparece completo.

## Propuesta para `DESIGN.md`

- **Sección:** 5.1 Botones.
- **Hoy:** la tabla tiene tres variantes (Principal, Secundario y Peligro).
- **Propuesto:** una fila más, `| WhatsApp | #25D366, solo en enlaces que abren WhatsApp; es el único color que se escribe con su valor (excepción a la sección 9) | Negro (texto e ícono) | El mismo verde al 95 % de brillo |`.
- **Por qué:** deja por escrito la decisión y su contraste.
- **Si no se hace:** una revisión posterior puede tomarlo como error y volverlo a un token o a secundario.
- **Alternativa:** un token `whatsapp` en `tailwind.config.js` y `frontend/entrada.css`; cambiar la configuración requiere tu aprobación.

## Entorno de revisión

- Los datos se sembraron y borraron en `manzagrafica_e2e`; quedó en sus conteos de partida (872 clientes, 55 productos, 58 pedidos, 35 pagos, 0 cotizaciones) y sin superusuarios. La imagen de prueba se borró y el servidor quedó apagado.
- El hook de Playwright bloqueó una medición que nombraba la dirección de WhatsApp. No se insistió con ella; los tamaños se leyeron al recorrer los controles con teclado.

## Pendientes y riesgos

- ~~Revisar las dos estadísticas y el botón del detalle con los datos reales de la réplica (puerto 8000).~~ Hecho (2026-12-29, [dicho]).
- Con muchos pedidos en un mes, dos números vecinos del gráfico podrían acercarse a 360 px; se probó con 40 y 24.
- No se probó con lector de pantalla, en un teléfono real ni en otro navegador.
- AUD-05-001 y AUD-05-028 se cierran en la auditoría con el despliegue; AUD-05-030, también. AUD-05-029 no se revisó.
- Las demás pantallas imprimen en blanco: propuesta para la 15-10, ya en el registro.

## Commit sugerido

`Épica 15 - Iteración 15-08: etapa C, estadísticas con el sistema de diseño, gráfico legible, cobranza en lista en el celular y WhatsApp en verde.`
