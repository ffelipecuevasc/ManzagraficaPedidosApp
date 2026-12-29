# Bitácora 15-09 · Formularios, confirmaciones y páginas de error: etapa B (demás formularios)

- **Fecha:** 2026-12-29
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** En curso (etapa B de tres). Sin commit, etiqueta ni despliegue.

## Resumen

Crear y editar cotización, convertir, reabrir, ingresar y editar pago, clientes, productos y «Restaurar BD» usan el sistema de diseño. Se corrigieron dos defectos: la cotización sin «Detalles» ahora muestra su error y el nombre del cliente se escribe como texto en el título de la tabla. Los campos que se envían, las validaciones, los cálculos, los montos y las consultas no cambiaron. C (confirmaciones, 404 y 500) no se empezó.

## Decisiones del desarrollador (2026-12-29)

- Etapa A conforme, con sus cambios visibles.
- Encabezados de tablas y títulos de las altas rápidas en tipo oración, también en pedido.
- Campos en oscuro en `#1F1F1F`, en toda la aplicación.
- Se quitan los cuatro enlaces del encabezado; «Cancelar» queda solo abajo.
- En pago, convertir y restaurar, los colores pasan a los tokens con el mismo tono.
- La tarjeta de convertir y de reabrir queda como está.
- «Valor Neto (Sin IVA)» una sola vez; etiqueta «Archivo de respaldo (.sql) (obligatorio)».
- «Restaurar BD» gana un «Cancelar» secundario que vuelve al panel.
- RUT repetido y orden de teclado bajo 768 px: anotados sin corregir, destino propuesto 15-10.

## Paso 0

Sobre `fd54eeb`. Existe todo lo que la iteración da por existente.

**Lo que usan los guiones** (se conservó):

- Cotización (`index.js`): los mismos identificadores de pasos, altas rápidas, ítems y totales que el pedido, más `id_valor_venta`; clases `select2` y `summernote-editor`; atributos `data-url`, `data-precio`, `data-unidad`, `data-codigo-unidad` y `data-bloquear-envio`.
- Convertir (`index.js`): `valor_abonado`, `metodo_pago` y `container-metodo`; además `fecha_entrega` y `container-abono`.
- Producto (`producto_bruto.js`): `input-neto` e `input-bruto-visual`.
- Restaurar (`restaurar_bd.js`): `form-restaurar`, `btn-alerta-restaurar`, `dialogo-restaurar`, `btn-confirmar-restaurar` y `btn-cancelar-restaurar`.

**`name` que envía cada formulario** (antes y después, iguales):

| Formulario | `name` |
| :--------- | :----- |
| Cotización | `cliente`, `csrfmiddlewaretoken`, `detalles`, `fecha_emision`, `items_json`, `resumen`, `validez`, `valor_total`; al crear, además `token_envio` |
| Convertir | `csrfmiddlewaretoken`, `fecha_entrega`, `metodo_pago`, `valor_abonado` |
| Reabrir | `csrfmiddlewaretoken`, `fecha_entrega` |
| Pago | `csrfmiddlewaretoken`, `metodo`, `monto`, `nota`, `pedido`; al ingresar, además `token_envio` |
| Cliente | `csrfmiddlewaretoken`, `email`, `nombre`, `rut`, `telefono` |
| Producto | `csrfmiddlewaretoken`, `descripcion`, `nombre`, `unidad`, `valor_neto` |
| Restaurar | `archivo_sql`, `confirmacion`, `csrfmiddlewaretoken` |

## Montos y consultas

Datos inventados: cantidades 2,5 y 1,75, un precio de siete cifras y abono.

| Dato | Antes | Después |
| :--- | :---- | :------ |
| Ítems de la cotización | $29.750, $1.500.000 y $20.825 | Iguales |
| Total de la cotización | $1.550.575 | $1.550.575 (al crear y al abrir en Editar) |
| Saldo tras convertir con abono de $500.000 | $1 050 575 | $1 050 575 |
| Saldo tras un pago de $100.000 | $950 575 | $950 575 |
| Campo de precio al agregar, 360 px (`1500000`) | 26 px visibles de 78 | 202 de 202 |

| Pantalla | Consultas antes y después |
| :------- | :------------------------ |
| Crear y editar cotización | 7 y 7 |
| Convertir · Reabrir | 4 · 3 |
| Ingresar pago (general y desde el pedido) · Editar pago | 6 y 7 · 6 |
| Crear y editar cliente | 2 y 3 |
| Crear y editar producto | 2 y 3 |
| Restaurar BD | 2 |

## Cambios visibles

**Pedidos por la iteración o decididos:** pasos con número y «Completa el paso anterior», ítems en bloques bajo 768 px, «(obligatorio)», error junto al campo con ícono, botones finales abajo sin mayúsculas ni sombra, textos de 10 px a 12 px, grises más oscuros y lo de la lista de decisiones.

**No consultados antes de hacerlos** (se informan para que el desarrollador decida si se revierten):

- Las tarjetas de cliente, producto y pago y sus títulos usan la tarjeta y el título del sistema: cambio leve de radio, borde, sombra y peso.
- En el celular, el relleno lateral de cliente, producto, pago y restaurar baja de 32 px a 16 px.
- «Guardar» del producto rápido de cotización queda en el mismo verde oscuro que en pedido.
- La tabla de ítems de cotización toma los detalles de la de pedido (unidad sin letra monoespaciada, columna del precio más ancha, quitar ítem más oscuro).

## Pantallas afectadas por lo compartido

| Archivo | Afecta | Comprobado |
| :------ | :----- | :--------- |
| `_campo_formulario.html` (parámetro `sin_ayuda`) | Pedido, cotización, pago, cliente y producto | Navegador y pruebas |
| `static/js/index.js` | Pedido y cotización (pasos, filas, título, editor) | Navegador: los dos |
| `static/css/index.css` (campos en oscuro) | Todo formulario de la aplicación, también el acceso y los filtros | Navegador: los formularios de la etapa; **acceso y filtros, no** |
| `pedidos/forms.py` (`AreaDeEditor` sin `required` en el HTML) | Los tres editores; solo el de cotización es obligatorio | Navegador y pruebas |

El guion del pedido y de la cotización perdió la rama de filas que ya no usa ninguna pantalla.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `pedidos/templates/pedidos/` (cotización, convertir, reabrir, pago, cliente, producto, restaurar y pedido) | Diseño |
| `templates/partials/_campo_formulario.html` | `sin_ayuda` |
| `pedidos/forms.py` | El editor no lleva `required` en el HTML |
| `static/js/index.js`, `static/css/index.css` | Defecto del título, campos en oscuro |
| `static/css/tailwind.css` | Compilado por el desarrollador (84.338 bytes, huella `cbb9e0b7332a`) |
| `pedidos/tests/test_formularios_diseno.py` | Nuevo: 28 pruebas |
| `pedidos/tests/test_componentes.py` | Ajuste (abajo) |
| `_planificacion/` | Esta bitácora, la iteración, el registro y la auditoría |

## Verificación

- **Pruebas primero:** las de diseño y las de los dos defectos se corrieron antes de implementar y fallaron; las de `name` y consultas pasaban antes y después.
- **Suite:** `python manage.py test pedidos` sobre el código final, después de compilar: 1.587 pruebas, `OK` (2 omitidas), en 1.442 s.
- `python manage.py check`: sin problemas. `makemigrations --check --dry-run`: sin cambios.
- **Prueba existente ajustada:** `BarrasDeTarjetaTests` exigía encontrar al menos 3 franjas; ya no queda ninguna en la aplicación. Sigue revisando lo mismo y comprueba su patrón con una muestra.
- **Regresión propia:** al pasar al parcial, cotización perdió las clases del buscador de clientes; se vio en el navegador, se corrigió y quedó con prueba.

### Revisión de pantallas

La hizo el agente con Playwright MCP contra `manzagrafica_e2e` en el puerto 8001, con datos inventados.

| Pantalla | 360 | 768 | 1280 |
| :------- | :-- | :-- | :--- |
| Crear cotización | Claro | No | No |
| Editar cotización | Oscuro | Claro | Oscuro |
| Convertir | Claro | No | Oscuro |
| Reabrir | Oscuro | Claro | No |
| Ingresar pago | Claro (desde el pedido) | No | Oscuro (general) |
| Editar pago | Oscuro | No | Oscuro |
| Cliente (crear) | Claro | No | No |
| Producto (crear) | Oscuro | No | Claro |
| Restaurar BD | Claro | Claro | Oscuro |
| Pedido (crear) | Claro | No | No |

- Sin desplazamiento horizontal en las medidas tomadas.
- **Consola:** sin errores ni avisos en las pantallas donde se revisó.
- **Teclado:** foco visible en reabrir y restaurar. Bajo 768 px el principal se ve arriba y el Tab llega primero a «Cancelar».
- **«Editar el precio»** (también lo pendiente de la etapa A): con superusuario, abre el precio en cotización y en pedido; con $10.000 el total quedó en $10.000. No se guardó.
- **Restaurar BD:** solo se miró. No se subió ningún archivo ni se inició la restauración. El enlace «Cancelar» apunta a `/` y no se abrió.

## Migraciones

- Ninguna.

## Criterios de aceptación

Son de las tres etapas; ninguno se marca todavía.

## Hallazgos de la auditoría

- **AUD-05-008, AUD-06-002 y AUD-06-005:** siguen Abiertos; la etapa B aporta estos formularios.

## Contradicciones encontradas

- «Restaurar BD» dice «Proceda con extrema precaución», de usted; la regla es el tuteo. La iteración manda conservar las advertencias: sin cambiar.
- El aviso de éxito de restaurar usa `animate-bounce` y `DESIGN.md` no admite rebotes. Ya estaba registrado; sin cambiar.
- Las etiquetas «Telefono» y «Descripcion» van sin tilde. Ya era así.
- `CLI-01` asigna el aviso de cliente repetido a la Épica 10; el destino propuesto para lo anotado es la 15-10.
- La tarea 4 pide «Cancelar» y «Restaurar BD» no tenía: se agregó por decisión.

## Pendientes y riesgos

- **Sin verificar en el navegador:** editar cliente y editar producto (comparten plantilla con crear); el error del servidor en convertir, reabrir, pago y producto (por prueba); acceso y filtros con el nuevo fondo oscuro; lector de pantalla, teléfono real, Safari y Firefox.
- En «Convertir», con abono 0 el bloque de método de pago se ve atenuado y con poco contraste (ya era así).
- Siguen como estaban: convertir acepta una fecha pasada (COT-05, Épica 14) y un pago puede superar el saldo (PAG-05, Épica 14).
- Al guardar el aviso «se vende por unidades», el nombre del producto se inserta como HTML (`index.js`). Anotado como propuesta.
- El superusuario tiene ahora en Editar cotización los pasos, la tabla y los botones nuevos; revisarlo en la réplica con datos reales.

## Entorno de revisión

- Los datos inventados de la etapa se crearon en `manzagrafica_e2e` y se borraron al terminar, parte con guiones de la carpeta temporal. Los folios avanzaron.
- **Superusuario temporal** según `pruebas.md` 11.9, con `BASE_DIR` en una carpeta temporal con respaldos ficticios. Borrado al terminar (quedaron 0).
- El primer arranque de ese servidor lo bloqueó el hook (el comando tenía las variables de la base separadas por un `;`). El reintento, autorizado, funcionó.
- El hook de `.env` bloqueó una vez un `python -c` que el agente antepuso sin necesidad; se quitó y se ejecutó el guion que ya había corrido antes.
- No se abrió el panel. Servidor apagado al terminar.

## Commit sugerido

`Épica 15 - Iteración 15-09: etapa B, cotización, pagos, clientes, productos, convertir, reabrir y restaurar con el sistema de diseño; dos defectos corregidos.`
