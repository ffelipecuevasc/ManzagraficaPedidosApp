# Iteración 10-03 · Cotizador por medidas en el módulo de cotizaciones

- **Épica:** 10 · Mejoras para el negocio, **tema Cotizaciones** (ampliación de la RDA-031)
- **Estado:** **Pendiente (redactada el 2026-12-13; decisiones D1 a D7 resueltas el mismo día por el desarrollador).** Sin implementar. Espera sus precondiciones.
- **Tipo:** mejora de negocio, no hallazgo: **no lleva gravedad** (RDA-022 solo clasifica fallas) y **no consume números R**.
- **Origen:** el cotizador en HTML del dueño («Manza Gráfica · Cotizador») y sus respuestas del 2026-12-13, más las decisiones del desarrollador del mismo día, todo dicho por el desarrollador.
- **Número:** 10-03 es el correlativo libre de la épica (existen la 10-01 y la 10-02; RDA-014). La fila «10-03 en adelante» de la definición pasa a «10-04 en adelante», como hizo la 10-02.
- **RDA relacionadas:** **RDA-031** (esta mejora), RDA-029 (neto, IVA y bruto), RDA-030 (el descuento es del superusuario), RDA-003 (solo Clase 2), RDA-007 (un propósito), RDA-015 (servicios), RDA-024 (por qué no va en la Épica 14).
- **Reglas de negocio:** `logica-de-negocio.md`: COT-08 a COT-12, ITM-01, ITM-05, ITM-06, PED-03, PED-04, GEN-07, BD-01.
- **Cambio de esquema:** sí, **Clase 2**: siete columnas **nulas**, sin índice, en una migración (bloque A). Sin tabla nueva.
- **Inventario de eventos:** sin cambios.
- **Diseño:** una fila nueva en `DESIGN.md` (color «bajo el precio base», fucsia; D5), que el agente agrega en el bloque B.
- **Despliegue:** uno, con `migrate` y `collectstatic`; **respaldo previo obligatorio y verificado** (hay migración).

## Objetivo

Que el módulo de cotizaciones haga lo que hoy hace el HTML del dueño en el mesón, y más: calcular al momento cuánto cuesta un trabajo **sin elegir cliente**, con **ancho y alto en centímetros** para los productos por m², con un **descuento global** de 5 a 20 % y un dato que muestre **cuánto bajo el precio base** queda cada línea. Cuando el cliente acepta, la cotización se guarda con su cliente y su folio, se imprime en PDF y, al convertirla, **las medidas llegan al pedido** para que el taller sepa qué cortar.

## Precondiciones (todas, antes de ejecutar)

1. **Precondición de la Épica 10:** Épicas 07 y 08 completas. La lógica nueva nace en los servicios de la 07-02 (RDA-015) y el JavaScript sigue lo que deje la Épica 08 (librerías, `index.js`).
2. **Épica 14, iteración «Cotizaciones y conversión» desplegada:** ítems de cotización en **neto**, PDF con neto, IVA y total bruto, pedido convertido en **bruto**, y los puntos 8 y 9 de la RDA-029 resueltos. Esta iteración agrega el descuento **encima** de esas reglas; sin ellas no hay base sobre la que calcular.
3. **Épica 14, iteración «Productos» desplegada** (precio neto mayor que cero y ayuda «precio con IVA deseado», COT-12) **y precios ingresados por el dueño:** cero productos en $0 en producción, comprobado con una consulta de solo lectura el día del despliegue.
4. **Respaldo previo verificado** (`docs/operacion/respaldo.md`), porque hay migración.

## Punto de partida (a verificar al ejecutar)

Medido en `main` = `1af6e66` (2026-12-07) desde `logica-de-negocio.md` y el código sincronizado. **Las precondiciones 1 a 3 cambiarán casi todo esto**: el agente vuelve a leer cada punto antes de escribir y anota en la bitácora lo que difiera.

- **Modelos** (`pedidos/models.py`): `Cotizacion` tiene `folio`, `cliente` (`PROTECT`), `resumen`, `detalles`, `valor_total` (neto), `fecha_emision`, `validez` y `estado`. `ItemCotizacion` e `ItemPedido` tienen `producto` (`PROTECT`), `cantidad` (`DecimalField(10, 2)`) y `precio_unitario` (entero). No hay columnas de medidas ni de descuento.
- **Creación y edición:** las vistas (`crear_cotizacion`, `editar_cotizacion`; tras la 07-01, en `pedidos/views/`) leen `items_json`, borran y recrean los ítems dentro de un `transaction.atomic()` (GEN-04) y convierten la cantidad con `float()` (deuda de la 07-02).
- **Pantalla:** `cotizacion_form.html` comparte con `pedido_form.html` la función `initProductManager()` de `index.js` y los mismos ids (`#select-producto`, `#input-cantidad`, `#input-precio`, `#btn-agregar-item`). El JavaScript ya calcula los subtotales y el total **sin que haya cliente elegido**; el cliente solo se exige al enviar, porque es obligatorio en `CotizacionForm`.
- **Unidades:** `Producto.unidad` admite `UNITARIO`, `METRO_CUADRADO` y `METRO_LINEAL`; `index.js` ya rechaza decimales en `UNITARIO` (ITM-05, solo en el navegador).
- **PDF:** WeasyPrint importado dentro de la vista (`cotizacion_pdf.html`).
- **Conversión:** `convertir_a_pedido` copia cliente, resumen, detalles e ítems con su precio en una transacción y bloquea la cotización (`select_for_update`).
- **Edición de pedidos (PED-04):** `editar_pedido` borra y recrea todos los ítems con lo que llega en `items_json`. **Si el formulario de pedido no reenvía las medidas, se pierden al editar.** Ver el bloque D y la decisión D7.

## Decisiones

### Todas resueltas el 2026-12-13 (dichas por el desarrollador)

| # | Decisión | Resultado |
| :- | :------- | :-------- |
| D1 | Superficie con `cantidad` de dos decimales (A-10) | **Redondear a dos decimales** y mostrarla así. Sin columna extra. El método es el comercial (mitad hacia arriba), el mismo en el servidor y en `index.js` *[detalle propuesto por el asistente; se confirma al ejecutar]* |
| D2 | Redondeo del precio con descuento al convertir | **Hacia abajo:** el pedido nunca cobra más que lo cotizado en el PDF; puede quedar $1 o $2 bajo |
| D3 | ¿El «N % bajo el precio base» incluye el descuento global? | **Sí:** compara el precio final de la línea, con descuento, contra el neto del catálogo |
| D4 | ¿Los productos por metro lineal piden medidas? | **No:** solo los productos por m² piden ancho y alto; el metro lineal sigue con la cantidad en metros |
| D5 | Color del dato «N % bajo el precio base» | **Fucsia**, un color que la aplicación no usa en ningún otro lugar (ya están ocupados el amarillo de marca y el verde, azul, rojo, amarillo y violeta de los estados). Insignia: **claro** `fuchsia-800` (`#86198F`) sobre `fuchsia-50` (`#FDF4FF`), **7,67:1**; **oscuro** `fuchsia-300` (`#F0ABFC`) sobre `fuchsia-900` (`#701A75`) al 30 % encima de `card-dark`, **9,08:1** (cálculo nominal del asistente con la fórmula de WCAG 2.2; se vuelve a medir en la pantalla renderizada). Mismo patrón que las insignias de la 06-04. El color nunca va solo: el texto dice «N % bajo el precio base» |
| D6 | Orden de la pantalla para el mesón (COT-08) | **A:** los productos primero y el cliente al final, junto al botón «Guardar», con un texto que diga que se puede calcular sin elegir cliente |
| D7 | Formulario de **pedido** y medidas | **A:** el formulario de pedido usa el mismo componente: muestra, pide y **conserva** ancho y alto en los productos por m², **sin** descuento global. Editar un pedido convertido no pierde las medidas y un pedido hecho directo también las tiene |

## Alcance

El trabajo se organiza en cuatro bloques, con un commit por bloque y **un solo despliegue** (un propósito: el cotizador).

### Bloque A · Esquema y servicio de cálculo

1. **Migración Clase 2**, todas las columnas con `null=True, blank=True` y sin `choices`:
   - `Cotizacion.descuento_pct`: `PositiveSmallIntegerField`.
   - `ItemCotizacion` e `ItemPedido`: `ancho_cm` y `alto_cm` (`DecimalField(7, 1)`, admite 123,5 cm) y `unidades` (`PositiveIntegerField`, número de piezas).
   - `sqlmigrate` debe mostrar **solo** `ADD COLUMN … NULL`. Si aparece cualquier otra sentencia, se detiene (`AGENTS.md`, sección 11).
2. **Servicio de cálculo** en el módulo de servicios de cotizaciones (07-02), con `Decimal` y sin `float`:
   - `superficie_m2(ancho_cm, alto_cm, unidades)` → `ancho × alto × unidades / 10.000`, redondeada a dos decimales (D1).
   - `precio_con_descuento(precio_unitario, pct)` → `precio × (100 − pct) / 100`, **hacia abajo** (D2).
   - `totales(items, pct)` → subtotal neto (suma de líneas redondeadas, ITM-06); **neto final** = subtotal × (100 − pct) / 100 hacia abajo; descuento = subtotal − neto final; IVA = 19 % del neto final con la regla de GEN-02; total = neto final + IVA. *Que el neto final también se redondee hacia abajo sigue la lógica de D2 (el cliente nunca paga más de lo cotizado) [inferido; se confirma al ejecutar].*
   - `porcentaje_bajo_base(precio_final, precio_catalogo)` → entero **truncado**, como el porcentaje pagado (PAG-06); `None` si el precio final no es menor que el del catálogo.
   - `DESCUENTOS_PERMITIDOS = (0, 5, 10, 15, 20)`: una constante del servicio. Agregar 25 % o 30 % es cambiar esta línea y sus pruebas, sin migración (RDA-031, punto 5).

### Bloque B · Creación y edición de la cotización

1. **Medidas en la pantalla:** al elegir un producto `METRO_CUADRADO` aparecen **ancho (cm)**, **alto (cm)** y **piezas**. La superficie se calcula en vivo y llena la cantidad, que queda de solo lectura. Los demás productos funcionan como hoy (D4).
2. **`items_json`** lleva además `ancho_cm`, `alto_cm` y `unidades` en las líneas por m².
3. **Servidor (GEN-07 y `AGENTS.md`, sección 9):** en una línea por m² con medidas, la vista **recalcula la superficie** con el servicio y usa ese valor como `cantidad`, sin confiar en el navegador. Las medidas deben ser mayores que 0; si faltan o no son válidas, vuelve el formulario con lo escrito (GEN-06). Esto vale para cualquier usuario, porque la superficie no es un precio.
4. **Descuento global:** un selector con 0, 5, 10, 15 y 20 %. **Solo lo ve un superusuario.** El servidor lo comprueba: un valor fuera de la lista, o un valor mayor que 0 enviado por quien no es superusuario, devuelve el formulario con un error y no guarda nada. Se guarda en `descuento_pct`; 0 o vacío significa sin descuento.
5. **Totales en pantalla:** subtotal neto → descuento (si hay) → neto final → IVA → total, con el mismo cálculo que el servicio.
6. **Dato «N % bajo el precio base»** en cada línea cuyo precio final (con descuento, D3) quede bajo el neto del catálogo, como insignia **fucsia** (D5). No bloquea nada. **Antes de implementarlo**, el agente agrega a `DESIGN.md`, sección 2.2, la fila: «Bajo el precio base | `fuchsia-800` sobre `fuchsia-50` (claro); `fuchsia-300` sobre `fuchsia-900` al 30 % (oscuro) | Solo el dato «N % bajo el precio base» de la cotización (RDA-031); no se usa para nada más», y en la 2.3 sus dos contrastes.
7. **Cliente y orden de la pantalla (D6):** primero los productos y los totales; al final, el cliente junto al botón «Guardar», con el texto «Puedes calcular sin elegir cliente; lo necesitas para guardar o imprimir». El cliente sigue obligatorio para guardar y para el PDF (COT-08).
8. **Editar una cotización** precarga las medidas y el descuento.
9. **Pantalla de detalle:** muestra las medidas de cada línea y los totales con descuento.

### Bloque C · PDF

- Cada línea por m² muestra sus medidas: «100 × 50 cm × 3 piezas = 1,50 m²».
- El bloque de totales: subtotal neto → descuento «(10 %)» → neto final → IVA → total. Sin descuento, se ve como lo deje la iteración «Cotizaciones y conversión».
- El dato «% bajo el precio base» **no** va en el PDF: es información interna del negocio, no para el cliente final *[propuesta del asistente; el dueño la pidió para la pantalla]*.

### Bloque D · Conversión y pedidos

1. **Conversión:** cada ítem del pedido copia `ancho_cm`, `alto_cm` y `unidades`. Su precio es el **precio con descuento** (D2, hacia abajo), **antes** de pasar a bruto con la regla que fije el punto 8 de la RDA-029. El pedido es la suma de sus ítems (PED-03). Todo dentro de la transacción que ya existe.
2. **Pedido convertido:** el detalle del pedido muestra las medidas de cada línea.
3. **Formulario de pedido (D7):** usa el mismo componente de medidas que la cotización, **sin** el selector de descuento. En los productos por m² pide ancho, alto y piezas; `crear_pedido` y `editar_pedido` recalculan la superficie en el servidor igual que la cotización y guardan las medidas en `ItemPedido`. Editar un pedido precarga las medidas, así que guardarlo no las pierde (PED-04).

## Fuera de alcance

- La **escala de precios por volumen** del HTML (descartada, RDA-031).
- Medidas para **metro lineal** (D4) y para productos unitarios.
- Descuento global en **pedidos**: en pedidos el descuento se hace con el precio del ítem (C-05).
- Reglas del **operador** (Épica 09): mientras no exista, el único usuario es superusuario. La validación de precios del operador (ITM-02) tendrá que aceptar el precio con descuento que deja la conversión (aviso 4).
- El **aviso del 15 %** en pedidos (Épica 08, ITM-03).
- **Cotizaciones antiguas:** quedan sin medidas ni descuento y se ven como hoy.
- Guardar cotizaciones **sin cliente** o un cliente genérico «mostrador» (COT-08).

## Criterios de término

- [ ] `sqlmigrate` de la migración emite solo `ADD COLUMN … NULL` (siete columnas); `makemigrations --check` sin cambios después.
- [ ] Una línea por m² con 33 × 47 cm × 1 pieza guarda `cantidad = 0,16` y las tres medidas, aunque el navegador envíe otra cantidad.
- [ ] Con 10 % de descuento, el PDF y la pantalla muestran subtotal, descuento, neto final, IVA y total, y cuadran con el servicio.
- [ ] Un envío con `descuento_pct = 10` de un usuario que no es superusuario no guarda nada y devuelve el formulario con error; con 7 % (fuera de la lista), lo mismo para cualquier usuario.
- [ ] Al convertir una cotización con descuento, cada ítem del pedido tiene el precio con descuento hacia abajo, conserva sus medidas y el pedido es la suma de sus ítems.
- [ ] Editar el pedido convertido y guardarlo no borra las medidas; un pedido nuevo con un producto por m² guarda sus medidas (D7).
- [ ] El dato «N % bajo el precio base» aparece solo en las líneas bajo el catálogo, como insignia fucsia (D5), y `DESIGN.md` tiene su fila y sus contrastes.
- [ ] La pantalla de cotización muestra primero los productos y al final el cliente, con el texto de D6.
- [ ] El formulario de pedido no muestra el selector de descuento y sigue funcionando como antes en los productos que no son por m² (pruebas de `test_pedidos` en verde).
- [ ] Las pantallas de cotización (crear, editar, detalle) y el PDF no suman consultas por línea: se mide con `CaptureQueriesContext` antes y después (regla 8.12).
- [ ] Revisión de pantallas a 360 × 800 y 1280 × 800, modo claro y oscuro, foco visible y contraste AA (regla 8.17), con Playwright contra la base inventada (RDA-025) y, con datos reales, por el desarrollador en la réplica.
- [ ] Suite completa en verde y `check` sin errores.
- [ ] Día 0 en producción (RDA-021): una cotización de prueba por m² con descuento, su PDF, su conversión y la edición del pedido; después se borran el pedido y la cotización de prueba.

## Pruebas esperadas

Se escriben **antes** que el código (regla 8.15) y deben fallar al principio. Archivos nuevos sugeridos: `pedidos/tests/test_cotizador_calculo.py` (servicio) y `pedidos/tests/test_cotizador_flujos.py` (vistas), con las factorías.

**Servicio:**
1. Superficie: 100 × 100 × 1 = 1,00; 33 × 47 × 1 = 0,16 (0,1551); 50 × 50 × 3 = 0,75; un caso que termine en 5 en el tercer decimal, para fijar el redondeo de D1.
2. Precio con descuento hacia abajo: 13.865 con 10 % = 12.478 (12.478,5); con 0 % no cambia.
3. Totales con 0, 5, 10, 15 y 20 %: el neto final nunca supera el subtotal × (100 − pct) / 100; el total es neto final + IVA.
4. Porcentaje bajo el precio base: truncado (precio 12.478 frente a 13.865 = 10 %); `None` si el precio es igual o mayor.
5. `DESCUENTOS_PERMITIDOS` rechaza 7, 25 y −5.

**Vistas:**
6. Crear con medidas: la cantidad guardada es la del servidor aunque `items_json` traiga otra.
7. Medidas en 0, negativas o con texto: no guarda nada, vuelve el formulario con lo escrito y sin 500.
8. Descuento de un superusuario: se guarda. De un usuario común (con la factoría de usuario no superusuario): se rechaza.
9. Editar: precarga medidas y descuento; guardar sin cambios los conserva.
10. PDF: contiene las medidas y la línea del descuento; sin descuento, no aparece esa línea.
11. Conversión: precios con descuento hacia abajo, medidas copiadas, `valor_venta` = suma de ítems; la atomicidad sigue (si falla un ítem, no queda nada: el patrón de `test_fronteras_transaccionales`).
12. Editar el pedido convertido: las medidas siguen (D7).
12 b. Crear un pedido con un producto por m²: el servidor recalcula la superficie y guarda las medidas; el formulario de pedido no acepta `descuento_pct` (D7).
13. Cotización antigua sin medidas ni descuento: detalle, PDF y conversión funcionan como antes.
14. Consultas: el mismo número con 1 y con 10 líneas en la pantalla de detalle y en el PDF.

## Por qué va en este orden

1. **Esquema y servicio primero (bloque A):** el cálculo es la parte con más reglas (tres redondeos distintos) y se prueba sin HTTP. Si el servicio está bien, la pantalla, el PDF y la conversión solo lo usan.
2. **Cotización después (bloque B):** es donde nacen los datos. El servidor recalcula la superficie antes de que exista cualquier pantalla que la muestre.
3. **PDF (bloque C):** solo lee lo que ya se guarda.
4. **Conversión y pedidos al final (bloque D):** dependen de que las medidas y el descuento ya existan en la cotización, y tocan el formulario de pedido, que es la pantalla más usada: por eso va cuando todo lo demás está probado.
5. **Respecto de otras iteraciones:** después de las dos de la Épica 14 (precondiciones 2 y 3) y de las Épicas 07 y 08. Respecto de la 10-01 y la 10-02, ver aviso 2.

## Qué se aprende

- **Separar el cálculo de la vista.** Las funciones del servicio reciben números y devuelven números: se prueban en milisegundos y las usan por igual la vista, el PDF y la conversión. Es la razón de ser de la RDA-015.
- **`Decimal` y el redondeo explícito.** Con dinero y medidas no se usa `float`; cada redondeo se escribe a mano (`quantize` con `ROUND_HALF_UP` o `ROUND_FLOOR`) y queda fijado por una prueba.
- **El navegador muestra, el servidor decide.** La superficie y el permiso del descuento se recalculan y se comprueban en el servidor, aunque la pantalla ya los muestre bien.
- **Crecer el esquema sin riesgo.** Columnas nulas, sin valor obligatorio ni índice: los datos antiguos no se tocan y el retroceso de código no exige revertir la migración.
- **Validar en el formulario, no en la columna.** Los porcentajes permitidos viven en el código: cambiarlos no necesita migración.

## Riesgos y avisos

1. **Precondiciones largas.** Esta iteración espera a las Épicas 07 y 08 y a dos iteraciones de la Épica 14. Si el dueño necesita el cotizador antes, es una decisión nueva del desarrollador, que pide revisar la RDA-031.
2. **Orden con la 10-01 y la 10-02.** La definición dice que la 10-01 elige las mejoras del tablero; esta iteración no es del tablero sino del tema Cotizaciones (RDA-031), así que no depende de la 10-01. Su orden frente a la 10-02 lo fija el desarrollador.
3. **`index.js` compartido.** Con D7 = A, el componente de medidas vive en `initProductManager()` y lo usan los dos formularios; el selector de descuento solo existe en el de cotización. Las pruebas de vistas no cubren JavaScript: la revisión de pantallas incluye **crear y editar un pedido** con y sin productos por m².
4. **Operador (Épica 09).** Cuando exista la validación del operador (ITM-02), un pedido convertido tendrá precios con descuento distintos del catálogo. Esa validación debe aceptarlos o comparar contra la cotización: se anota para la 09-01.
5. **Retroceso.** Con columnas nulas, volver a la etiqueta anterior funciona sin revertir la migración (el código viejo las ignora). **No** se revierte la migración en producción, porque borraría las medidas y descuentos guardados; si hay que hacerlo, primero se restaura el respaldo previo (`docs/operacion/retroceso.md`, caso Clase 2).
6. **Disco y tiempo.** Siete columnas cortas: impacto despreciable en los 512 MiB. El PDF agrega unas líneas de texto; su tiempo se compara con la medición de la 05-07.
7. **Referencias de líneas.** Todo el «Punto de partida» se midió en `1af6e66`, antes de las Épicas 07 y 08: se vuelve a verificar al ejecutar.