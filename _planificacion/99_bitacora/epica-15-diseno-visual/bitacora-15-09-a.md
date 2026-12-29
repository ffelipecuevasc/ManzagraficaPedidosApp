# Bitácora 15-09 · Formularios, confirmaciones y páginas de error: etapa A (crear y editar pedido)

- **Fecha:** 2026-12-29
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** En curso (etapa A de tres). Sin commit, etiqueta ni despliegue.

## Resumen

Crear y editar pedido usan el sistema de diseño: pasos con número y sin franja, campos con error junto a ellos, ítems en bloques bajo 768 px y botones finales abajo. El campo de precio muestra un número de siete cifras. Los campos que se envían, las validaciones, los cálculos y las consultas no cambiaron. B (demás formularios) y C (confirmaciones, 404 y 500) no se empezaron.

## Decisiones del desarrollador (2026-12-29)

- Tres etapas y un solo despliegue: A, crear y editar pedido; B, demás formularios; C, confirmaciones, 404 y 500.
- «Restaurar BD» se revisa en B con un superusuario temporal.
- Un paso pendiente muestra su número, su título y «Completa el paso anterior»; el contenido aparece al elegir el cliente, como antes.
- «Cancelar» solo abajo; el botón principal aparece al elegir el cliente.
- Los botones dejan las mayúsculas forzadas, sin cambiar sus palabras.
- `crear_pedido` aprobado antes de seguir con `editar_pedido`.

## Paso 0

Sobre `504e9a8`. Existe todo lo que la iteración da por existente. Las dos pantallas comparten `pedidos/templates/pedidos/pedidos/pedido_form.html`, con `static/js/index.js` y `static/js/pedido_envio.js`.

**Lo que usan los guiones** (y se conservó):

- Identificadores: `pedidoForm`, `section-buscar-cliente`, `section-crear-cliente`, `section-productos`, `section-detalles-pedido`, `section-pago-pedido`, `id_cliente`, `btn-toggle-crear`, `btn-cancelar-crear`, `btn-guardar-cliente-api`, `cliente-api-error`, `new_client_nombre`, `new_client_rut`, `new_client_telefono`, `new_client_email`, `select-producto`, `btn-toggle-crear-producto`, `form-crear-producto-rapido`, `new_prod_nombre`, `new_prod_unidad`, `new_prod_precio`, `btn-cancelar-prod`, `btn-guardar-prod-api`, `bloque-detalle-item`, `input-cantidad`, `input-precio`, `mensajes-precio`, `btn-agregar-item`, `casilla-editar-precio`, `titulo-tabla-items`, `tabla-items`, `row-empty`, `cell-total-pedido`, `input-items-json`, `region-aviso-precio`, `id_valor_venta`, `id_valor_abonado`, `metodo_pago`, `container-metodo`, `btn-confirmar-pedido`, `csrfmiddlewaretoken`.
- Clases: `select2`, `summernote-editor`.
- Atributos: `data-umbral-descuento`, `data-url`, `data-precio`, `data-unidad`, `data-codigo-unidad`, `data-texto-normal`, `data-texto-procesando`, `data-icono-normal`, `data-icono-procesando`, `data-bloquear-envio`.

**`name` que envía cada formulario** (antes y después, iguales):

- Crear (11): `abono_inicial`, `cliente`, `csrfmiddlewaretoken`, `detalles_pedido`, `fecha_entrega`, `imagen_referencia`, `items_json`, `metodo_pago`, `resumen_pedido`, `token_envio`, `valor_venta`.
- Editar (8): `cliente`, `csrfmiddlewaretoken`, `detalles_pedido`, `fecha_entrega`, `imagen_referencia`, `items_json`, `resumen_pedido`, `valor_venta`; con imagen actual, además `imagen_referencia-clear`.

**Contradicciones encontradas:**

1. La iteración dice que los pasos siguientes «se ven apagados»; en el código (también en `e20300c`) estaban ocultos del todo.
2. Los pasos 3 y 4 se abren al elegir el cliente, no al completar el paso 2. No se cambió; la frase es la que pide la iteración.
3. El bloque de pagos de Editar muestra los montos con espacio («$1 550 575») y la tabla con punto; `AGENTS.md` pide punto. Ya estaba registrado (AUD-05-013 y AUD-05-015).

## Totales y consultas

Pedido inventado con cantidades 2,5 y 1,75, un precio de siete cifras, abono y dos ítems 50 % bajo el catálogo (precio de catálogo subido después de crearlo).

| Dato | Antes | Después |
| :--- | :---- | :------ |
| Ítems | $29.750, $1.500.000 y $20.825 | Iguales |
| Total y valor de venta | $1.550.575 | $1.550.575 (al crear, al editar y al guardar la edición) |
| Abonado y pendiente | $500 000 y $1 050 575 | Iguales |
| Aviso de descuento | En los dos ítems de la lona | Igual |
| Consultas al crear | 7 | 7 |
| Consultas al editar (un ítem) | 8 | 8 |
| Campo de precio al agregar, 360 px (`1500000`) | 26 px visibles de 78 | 202 de 202 |

Campo de precio al agregar después: 244 de 244 a 768 px y 332 de 332 a 1280 px. Precio en la fila de la tabla: 126 de 126 a 360 px y 94 de 94 a 768 y 1280 px.

## Qué cambió

- **Pasos:** número en círculo amarillo, sin franja; los pendientes se leen. `index.js` abre y cierra el cuerpo del paso (`data-paso-cuerpo`); cotización, sin esa marca, sigue como antes.
- **Campos:** `_campo_formulario.html` (etiqueta, «(obligatorio)», ayuda y error con ícono y `aria-describedby`). El buscador y el editor reciben la descripción del error y el editor, su nombre.
- **Ítems:** con `data-en-bloques`, cada fila es un bloque bajo 768 px; cantidades y montos a la derecha.
- **Botones:** principal a la derecha y «Cancelar» secundario; en el celular, a todo el ancho y el principal arriba.
- **Editar:** bajada «Modifica los datos del pedido y guarda los cambios.»; pagos e imagen actual con los tokens.
- **Editor:** las listas muestran viñetas y números.
- **Aviso emergente:** tokens, y el foco pasa a «Entendido» y vuelve al cerrar.

**Cambios visibles que no pedía una tarea:**

- «Guardar» del producto rápido en un verde más oscuro, por contraste.
- «Monto a Abonar» deja de ser amarillo; «$», quitar ítem y fila vacía, más oscuros.
- El aviso de abono mayor que el total no parpadea.
- La unidad de la tabla deja la letra monoespaciada y la columna del precio es más ancha.
- «Ingresar Pago» y «Eliminar» (imagen) sin mayúsculas forzadas.

## Pantallas afectadas por lo compartido

| Archivo | Afecta | Comprobado en el navegador |
| :------ | :----- | :------------------------- |
| `static/js/index.js` | Pedido y cotización (pasos, filas, buscador, editor); avisos emergentes en todo el sistema | Cotización: crear, editar y convertir; ingresar y editar un pago |
| `static/css/index.css` | Todo formulario con buscador, editor o texto de ejemplo | Las anteriores y editar producto |
| `templates/base.html` (aviso emergente) | Todas las pantallas que lo abren | Crear cotización, en oscuro |
| `_campo_formulario.html` | Solo el pedido | |

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `pedidos/templates/pedidos/pedidos/pedido_form.html` | Las dos pantallas |
| `templates/partials/_campo_formulario.html` | Reescrito; no lo usaba ninguna pantalla |
| `pedidos/templatetags/componentes.py` | Filtro `id_del_error` |
| `static/js/index.js` | Pasos, filas, abono, buscador, editor y aviso |
| `static/css/index.css` | Buscador, editor, textos de ejemplo y listas |
| `templates/base.html` | Aviso emergente |
| `static/css/tailwind.css` | Compilado por el desarrollador |
| `pedidos/tests/test_formulario_pedido_diseno.py` | 23 pruebas nuevas |
| `pedidos/tests/test_componentes.py` y `test_plantillas_y_estaticos.py` | Ajustes (abajo) |
| `_planificacion/` | Esta bitácora, la iteración, el registro, la auditoría y la bitácora de producción de la 15-08 |

## Verificación

- **Pruebas primero:** las de diseño se corrieron antes de implementar y fallaron; las de `name` y consultas pasaban antes y después. La de `relative` se escribió tras ver el defecto y no alcanzó a verse fallar.
- **Suite:** `python manage.py test pedidos` → 1.558 pruebas, 2 omitidas y 1 falla: la huella del CSS, porque la plantilla cambió después de la última compilación. Después se corrigió una prueba nueva mal escrita (contaba clases como `bg-tarjeta`) y el desarrollador compiló (88.513 bytes, huella `bb561745e385`): las guardias de plantillas, las de componentes y las nuevas, 111 `OK`. La suite completa no se volvió a correr.
- `python manage.py check`: sin problemas. `makemigrations --check --dry-run`: sin cambios.
- **Pruebas existentes ajustadas:**
  - `PARCIALES_PARA_DESPUES`: sale `_campo_formulario.html`, que ya se usa.
  - `BarrasDeTarjetaTests`: el mínimo de franjas baja de 7 a 3; las 4 del pedido ya no existen.
  - `EncabezadosDeSiempreTests`: la bajada esperada de `editar_pedido` (tarea 5).

### Revisión de pantallas

La hizo el agente con Playwright MCP contra `manzagrafica_e2e` en el puerto 8001, con datos inventados.

| Ancho | Modo | Crear | Editar |
| :---- | :--- | :---- | :----- |
| 360 | Claro | Vacío y lleno | Completa |
| 360 | Oscuro | Buscador | Ítems y pagos |
| 768 | Claro | No | Ítems |
| 768 | Oscuro | Lleno | Pagos |
| 1280 | Claro | No | Ítems y pagos |
| 1280 | Oscuro | Lleno | No |

- Sin desplazamiento horizontal en las medidas tomadas.
- **Teclado:** orden lógico y foco visible; el editor no atrapa el Tab. En el celular «Crear Pedido» se ve arriba y el Tab llega primero a «Cancelar».
- **Error del servidor:** con un abono mayor que el total se conservan los ítems y lo escrito, con un solo mensaje.
- **Consola:** sin errores en el pedido. En crear cotización, el error del defecto anterior (abajo).

**Defectos propios hallados en la revisión y corregidos:** el precio de la fila se cortaba desde 768 px; dos mensajes de abono a la vez; «Unidad» en otra letra en el celular; y, al quitar las franjas, las tarjetas perdieron `relative` y los textos para lector de pantalla alargaban la página 163 px.

## Migraciones

- Ninguna.

## Criterios de aceptación

Son de las tres etapas; la A aporta en pedido los totales con decimales, el campo de precio, las listas del editor y el desplazamiento a 360 px. Ninguno se marca todavía.

## Hallazgos de la auditoría

- **AUD-06-003:** resuelto. Comprobado en el código: los estados de pedido y de cotización se ven con el mismo nombre y color en todas las pantallas. El estado de pago se muestra distinto y queda como propuesta.
- **AUD-05-008, AUD-06-002 y AUD-06-005:** siguen Abiertos.

## Pendientes y riesgos

- **Sin verificar:** la casilla «Editar el precio» en el navegador (el superusuario temporal no se creó: el hook de `.env` detuvo el guion y no se insistió); el bloque de imagen actual en el navegador (solo por prueba); subir una imagen; «Reabrir Pedido»; lector de pantalla, teléfono real, Safari y Firefox.
- Para la etapa B: mayúsculas en encabezados de tabla y altas rápidas; color de los campos en oscuro (`#262626` contra `#1F1F1F` de la referencia).
- En el registro: el nombre del cliente insertado como HTML en el título de la tabla; la cotización sin «Detalles» que no se envía ni avisa; el pago mostrado distinto; Enter en las altas rápidas.
- El superusuario tiene ahora en Editar los pasos, la tabla y los botones nuevos; revisarlo en la réplica con datos reales.

## Entorno de revisión

Los datos inventados (un cliente, dos productos, dos pedidos y una cotización) se crearon y borraron por la interfaz en `manzagrafica_e2e`. Los folios avanzaron. No se abrió el panel ni se creó ningún superusuario. Servidor apagado al terminar.

## Commit sugerido

`Épica 15 - Iteración 15-09: etapa A, crear y editar pedido con el sistema de diseño, ítems en bloques en el celular y el precio completo a la vista.`
