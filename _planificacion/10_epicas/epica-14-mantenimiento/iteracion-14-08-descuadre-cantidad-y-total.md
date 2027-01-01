# Iteración 14-08 · Descuadre entre la cantidad de los ítems y el total

- **Épica:** 14 · Mantenimiento
- **Estado:** **Terminada (2026-12-31): desplegada como `v14.7-cantidad-dos-decimales` (`9ff6ebe`), sin vuelta atrás; AUD-05-039 cerrado** ([producción](../../99_bitacora/epica-14-mantenimiento/bitacora-14-08-produccion.md)). En producción no se probaron el rechazo del servidor ni una edición guardada. Texto anterior: **En revisión (2026-12-31): etapas A a E completas; falta la F (despliegue, del desarrollador).** Procedimiento: `despliegue.md` 3.46. AUD-05-039 sigue abierto hasta producción ([bitacora-14-08-e](../../99_bitacora/epica-14-mantenimiento/bitacora-14-08-e.md)). Texto anterior: **En curso (2026-12-31): etapas A a D completas; falta la E.** La pantalla avisa al agregar más de dos decimales; **no es desplegable hasta cerrar la etapa E** ([bitacora-14-08-d](../../99_bitacora/epica-14-mantenimiento/bitacora-14-08-d.md)). Texto anterior: **En curso (2026-12-31): etapas A, B y C completas; falta la D.** El servidor ya rechaza más de dos decimales en las cuatro puertas; **`main` sigue en rojo (R26) y no es desplegable** ([bitacora-14-08-c](../../99_bitacora/epica-14-mantenimiento/bitacora-14-08-c.md)). Texto anterior: **En curso (2026-12-31): etapas A y B completas; falta la C.** El conteo corrió en la réplica (abajo, «Resultado del conteo»). R24 a R26 fallan a propósito y R27 se reprodujo en el navegador: **la suite queda en rojo hasta las etapas C y D** ([bitacora-14-08-b](../../99_bitacora/epica-14-mantenimiento/bitacora-14-08-b.md)). Textos anteriores: ~~**(2026-12-31) Desbloqueada; etapa B pendiente.**~~ ~~**Pendiente (redactada el 2026-12-30; decisiones D1 a D3 resueltas, preguntas P1 a P6 abiertas).** Sin ejecutar~~ **En curso (2026-12-30):** etapa A escrita (script y pruebas); falta la corrida del desarrollador en la réplica. P1, P3 y P4 resueltas; P2 espera el conteo; P5 y P6 abiertas. El código de la aplicación no cambió ([bitacora-14-08-redaccion](../../99_bitacora/epica-14-mantenimiento/bitacora-14-08-redaccion.md), [bitacora-14-08](../../99_bitacora/epica-14-mantenimiento/bitacora-14-08.md)).
- **Subfase del plan:** ninguna (RDA-022).
- **Depende de:** nada. Por ser Crítica, va antes de cualquier otra iteración pendiente (definición de la Épica 14, «Cómo funciona»). **(2026-12-31, decisión del desarrollador)** La [14-09](iteracion-14-09-edicion-sin-items.md), también Crítica, se despliega antes que esta. **Cumplido el 2026-12-31:** la 14-09 está en producción y esta queda desbloqueada; ~~la **etapa B** está pendiente~~ la etapa B quedó escrita el mismo día.
- **RDA relacionadas:** RDA-007, RDA-019, RDA-021, RDA-022, RDA-029.
- **Hallazgos que atiende:** AUD-05-039 (Crítica). Se relaciona con AUD-02-015 y con la regla ITM-05.
- **Cambio de esquema:** **ninguno, sin migraciones.** La regla va en el servicio de ítems y en la pantalla; no se agregan validadores al modelo (generarían una migración) ni cambia `DecimalField(10, 2)`.
- **Despliegue:** propio. ~~Etiqueta propuesta `v14.6-cantidad-dos-decimales`; retroceso `v15.10-cierre-visual`.~~ **(2026-12-31)** Etiqueta propuesta `v14.7-cantidad-dos-decimales`; retroceso `v14.6-edicion-sin-items` (la de la 14-09).

## Objetivo

Que no se pueda guardar un pedido ni una cotización con un total que no corresponde a las cantidades que quedan guardadas: la pantalla avisa y no agrega el ítem, el servidor lo rechaza, y se cuenta (sin corregir) cuántos registros ya quedaron descuadrados.

## Reproducción (datos inventados)

Hecha el 2026-12-30 en Edge contra `manzagrafica_e2e` (puerto 8001), con usuario común. Los dos pedidos de prueba se eliminaron después.

**Caso principal: cantidad de tres decimales.**

| Paso | Resultado medido |
| :--- | :--------------- |
| Pedido nuevo: producto por m² de $7.140, cantidad `1.005`, «Agregar» | Se agrega sin aviso. Subtotal y total: **$7.176** |
| Guardar | Queda `valor_venta` = $7.176. El ítem queda en **1,01**, y el detalle muestra subtotal $7.211,40 junto a un total de $7.176 |
| Abrir «Editar», sin tocar nada | El total ya dice **$7.211**, sin aviso. Guardar lo deja así |

Del recorrido de la 15-09 ([bitácora](../../99_bitacora/epica-15-diseno-visual/bitacora-15-09-c.md)): 2,5 × $7.140 y 1,333 × $17.850 se guardó en $41.644; al editar pasa a $41.590 y, con $11.000 pagados, el saldo cambia solo.

**Segunda causa: medio peso (existe, medida).**

| Paso | Resultado medido |
| :--- | :--------------- |
| Pedido nuevo: producto por m² de $17.850, cantidad `0.25` (dos decimales, válida) | Total **$4.463** (4.462,5 hacia arriba) |
| Abrir «Editar», sin tocar nada | Total **$4.462** (4.462,5 al par), sin aviso |
| Guardar | Queda en $4.462 |

## Causa raíz

**Causa 1: el navegador calcula con todos los decimales y la base guarda dos.**

| Dónde | Qué hace |
| :---- | :------- |
| `static/js/index.js:686` | `parseFloat` de la cantidad, sin límite de decimales |
| `static/js/index.js:694-708` | La única revisión de decimales es para productos «Unitario» |
| `static/js/index.js:718-725` | Guarda la cantidad completa y `subtotal = Math.round(cantidad * precio)` |
| `static/js/index.js:813-815` | Escribe esa suma en «Valor Total» |
| `pedido_form.html:182-183`, `cotizacion_form.html:172-173` | `step="0.01"` no se hace cumplir: el botón «Agregar» es `type="button"` y no dispara la validación del navegador |
| `pedidos/services/items.py:39-75` y `:89` | `a_decimal` entrega el valor completo y se pasa al modelo |
| `pedidos/models/pedidos.py:81`, `pedidos/models/cotizaciones.py:117` | `DecimalField(10, 2)`: se guarda redondeado (1,005 → 1,01) |
| `pedidos/models/pedidos.py:30`, `pedidos/models/cotizaciones.py:71` | El total es el que envió el navegador; el servidor no lo compara (AUD-02-014) |
| `pedidos/views/pedidos.py:153-161`, `pedidos/views/cotizaciones.py:141-149` | Al editar, los ítems y subtotales se arman desde la cantidad **ya redondeada** |
| `static/js/index.js:599-608` y `:752-817` | Al cargar, la pantalla suma esos subtotales y **sobrescribe** el total |

**Causa 2: dos redondeos distintos para el medio peso.**

- Al agregar, el navegador usa `Math.round` (`index.js:724`, mitad hacia arriba).
- Al editar, el servidor usa `int(round(...))` de Python (`views/pedidos.py:160`, `views/cotizaciones.py:148`, mitad al par).

Medición sobre una grilla sintética (no son datos de producción): cantidades de 0,01 a 20,00 por precios de $1.000 a $30.000 de 7 en 7, 8.286.000 combinaciones. Difieren **107.577 (1,3 %)**, siempre en $1: 103.430 por la mitad al par y 4.147 por la coma flotante del navegador (0,29 × $3.450 es $1.000 en el navegador y $1.001 en decimal exacto). Por eso **no basta** con cambiar el servidor a `ROUND_HALF_UP`: quedarían los 4.147. Qué se hace con la causa 2 es la pregunta P1.

**Convertir y reabrir** no reciben cantidades del navegador: copian las ya guardadas y el total tal cual (`services/cotizaciones.py:98-115`, `services/pedidos.py:149-163`). No pueden crear un descuadre, pero **heredan** el que exista.

## Severidad: Crítica

Según la tabla de «Cómo funciona» de la [definición de la épica](definicion-epica-14.md): «rechazo o **pérdida silenciosa de datos comerciales** en producción».

- La cantidad que se escribió se cambia sin aviso.
- El total acordado se reemplaza con solo abrir y guardar una edición, sin aviso, y con él cambian el saldo y puede cambiar el estado financiero.
- El total viejo no queda en ninguna parte de la aplicación.

No está medido cuántas veces ha ocurrido en producción: eso lo responde el conteo. La causa 2 sola mueve $1; comparte la clasificación por ser el mismo efecto.

## Decisiones resueltas (desarrollador, 2026-12-30, dichas)

- **D1:** con una cantidad de más de dos decimales, la pantalla avisa y **no agrega** el ítem. No redondea.
- **D2:** el servidor la rechaza con un mensaje y no guarda nada, en las cuatro puertas (crear y editar pedido; crear y editar cotización).
- **D3:** los registros ya descuadrados se cuentan con una consulta de solo lectura que ejecuta el desarrollador. No se corrige ningún dato.

### Preguntas resueltas al ejecutar la etapa A (desarrollador, 2026-12-30, dichas)

- **P1 = A:** la causa 2 (medio peso) entra en la 14-08. La pantalla recalcula los subtotales al cargar con `Math.round`. R27 se verifica en el navegador. Se implementa en una etapa posterior.
- **P2:** qué hacer con los registros ya descuadrados se decide **después del conteo**. Sigue abierta.
- **P3:** se mantiene la propuesta: `-1.005` se rechaza y el texto `"1e-999999999"` sigue guardando 0.00.
- **P4:** el script puede mostrar en pantalla, **solo con `--ids`**, los números de la categoría 5. Nunca en documentos.
- **Categoría 3, ampliada** (vista al implementar el script): el total se arma eligiendo, línea por línea, uno de los dos redondeos.
- **Categoría 5, margen ajustado** (vista al implementar el script): una línea suma su valor exacto solo si es «Unitario» **y** su cantidad guardada es entera; si no, lleva margen.

~~P5 y P6 siguen abiertas.~~

### Preguntas resueltas tras el conteo (desarrollador, 2026-12-31, dichas)

- **P2, resuelta:** el único registro de la categoría 5 se revisó con el dueño, que confirmó el precio correcto. **No se edita ni se corrige dato alguno.** El arreglo no lo protege: guardar una edición de ese registro le cambiaría el total.
- **P6, respondida:** la cantidad lleva como máximo dos decimales. D1 y D2 se mantienen. **(2026-12-31, al cerrar)** La respuesta fue del dueño [dicho]; ITM-07 queda «Confirmado · cliente».
- El total en $0 al editar un registro sin ítems se resolvió aparte, en la [14-09](iteracion-14-09-edicion-sin-items.md).
- **P5** queda sin decisión aparte.

## Diseño

### Criterio: manda el valor, no el texto

`1.50`, `1.000`, `"2.50"`, `1E2` y `0.000` se aceptan. `1.005`, `1e-3` y `12345678.904` se rechazan.

- La comprobación va en `_lineas` (`services/items.py`), **después** de `a_decimal`, que sigue siendo un conversor puro. Así cubre las cuatro puertas con un solo cambio.
- Solo mira valores finitos. `NaN`, infinitos, cero, negativos con hasta dos decimales y fuera de rango se tratan igual que hoy (ITM-05 queda igual).
- Se calcula sobre los dígitos del `Decimal` (`as_tuple`), sin `float` ni `quantize`: `quantize` falla con valores enormes con una excepción que no está en `ERRORES_DE_ITEM`.
- Lanza una excepción propia (subclase de `ValueError`) con el nombre del producto. Las cuatro vistas la capturan **antes** que `ERRORES_DE_ITEM`, fuera del bloque atómico, y la registran en nivel `INFO`, sin nombres ni contenido: es un dato mal escrito, no una falla.
- Ningún valor ya guardado puede rechazarse al editar: la columna tiene dos decimales y la precarga (`float(item.cantidad)`) los conserva. Se fija con una prueba.

### En la pantalla (D1)

En `btnAgregar`, después de la revisión de «Unitario». Se compara el número con su versión de dos decimales (`Number(cantidad.toFixed(2)) !== cantidad`), con `return` antes de agregar.

- **Título:** «Demasiados decimales»
- **Texto:** «La cantidad puede tener como máximo dos decimales (por ejemplo, 1,25). No se agregó el producto: corrige la cantidad y agrégalo de nuevo.»

Como sale antes de `ocultarBloqueDetalle`, el producto elegido, el precio y la cantidad escrita siguen en pantalla (verificado en el código). Enter en la cantidad usa el mismo botón.

### Medio peso en la pantalla (P1 = A)

Al cargar un pedido o una cotización para editar, `index.js` recalcula cada subtotal precargado con `Math.round(cantidad × precio)`, la misma cuenta que usa al agregar y al cambiar un precio. Se implementa en la etapa E y se verifica en el navegador.

**Consecuencia que hay que tener presente:** los registros que ya se editaron y guardaron con el redondeo del servidor (categoría 2 del conteo, con total distinto del que calcula el navegador) pasarán a proponer $1 más o menos por línea de medio peso la próxima vez que se editen. El conteo no los separa.

### Qué ve la persona cuando rechaza el servidor (D2)

Solo ocurre si el envío no pasó por la revisión de la pantalla (una página abierta antes del despliegue o un envío armado a mano). Texto propuesto, con `con_titulo`:

> **No se guardó: hay una cantidad con más de dos decimales.**
> Revisa «{producto}»: quítalo de la lista, agrégalo de nuevo con dos decimales como máximo (por ejemplo, 1,25) y vuelve a guardar. Lo demás que escribiste sigue en pantalla.

El título no lleva el nombre porque `primera_frase` corta en el primer punto seguido de espacio.

**Qué conserva** (verificado en el código; es el camino que ya usa un ítem fallido y que cubre `test_contrato_error`):

| Dato | ¿Se conserva? |
| :--- | :------------ |
| Cliente, resumen, detalles, fecha, validez | Sí (el formulario vuelve con lo enviado) |
| Lista de ítems, incluida la cantidad rechazada y los precios escritos | Sí (`items_json` del envío) |
| Abono inicial y método de pago (crear pedido) | Sí |
| Token de envío único (crear) | Sí, sigue valiendo |
| Imagen de referencia recién elegida | **No**: el navegador no la rellena; ya se avisa aparte |
| Casilla «Editar el precio» | Vuelve cerrada; los precios de las filas no cambian |

La cantidad de una fila no se puede editar: hay que quitar el ítem y agregarlo de nuevo, y el texto lo dice. En las ediciones, la base conserva los ítems y el total anteriores.

### Impacto de D2 en `test_cantidades_items.py`

El archivo y `services/items.py:9-10` la declaran «sin editar». D2 la cambia a propósito. Medido el 2026-12-30 corriendo `a_decimal` sobre la `TABLA` (61 filas, 35 hoy `guardado`):

**Pasan de `guardado` a rechazo (13 filas, en las cuatro puertas):**

| Fila | Hoy guarda |
| :--- | :--------- |
| número 1.125 (mitad hacia arriba) | 1.13 |
| número 2.675 | 2.68 |
| número 0.005 | 0.01 |
| número 0.004 | 0.00 |
| número 0.015 | 0.02 |
| número 0.285 | 0.29 |
| número 1.005 | 1.01 |
| número 1e-3 | 0.00 |
| número 12345678.904 | 12345678.90 |
| texto "1.125" | 1.13 |
| texto "2.675" | 2.68 |
| texto "0.004" | 0.00 |
| número 8.325 | 8.33 |

**Además, `CantidadConMasDeDiezCifrasTests`** (fuera de la tabla): sus tres entradas (`1234567.8949`, `"1234567.8949"`, `3.1624659048e6`) tienen más de dos decimales y pasan a rechazo. El comportamiento de «un solo redondeo» sigue cubierto en `test_servicios_items.test_con_mas_de_diez_cifras_el_valor_es_el_exacto`, que prueba `a_decimal` y no cambia.

**Siguen en `guardado`:** las otras 22, entre ellas `true`, `false`, cero, `-1`, `99999999.99` y `100000000` (se recorta). `número 1e-400` sigue guardando 0.00 porque el JSON ya lo entrega como cero. `texto "1e-999999999"` también, con la comprobación donde se propone: es la pregunta P3.

**Cómo registrar el cambio deliberado** (propuesta):

1. Resultado nuevo `RECHAZO` en la tabla: 200, nada guardado, aviso propio y registro `INFO`.
2. Cada fila cambiada conserva en un comentario lo que guardaba antes. Ninguna fila se borra.
3. El docstring del archivo y el de `services/items.py` dicen: «sin editar durante la 07-02; cambiada a propósito el 2026-12-30 (14-08, D2): 13 filas y los 3 casos de más de diez cifras».
4. La bitácora de ejecución copia la tabla de arriba. La prueba y el código van en el mismo commit.

## Conteo de registros descuadrados (D3)

Script `scripts/diagnostico/descuadre_cantidades.py`, con la guarda de la 14-07 (`motivo_rechazo_replica` y `motivo_rechazo_servidor`): solo réplica, cero escrituras. Revisa pedidos (`valor_venta`) y cotizaciones (`valor_total`) por separado.

Para cada registro calcula, por línea y sumando: **S_nav** (cantidad guardada × precio, redondeado como `Math.round`) y **S_srv** (como `int(round(...))`). Cada registro cae en la **primera** categoría que cumpla:

| # | Categoría | Condición | Lectura |
| :- | :-------- | :-------- | :------ |
| 1 | Sin ítems | No tiene líneas | No se puede juzgar |
| 2 | Cuadra | total = S_srv | Sin descuadre visible |
| 3 | Medio peso | ~~total = S_nav ≠ S_srv~~ Total entre la suma del menor y la del mayor de los dos redondeos de cada línea | Redondeo por línea legítimo (ITM-06), solo o mezclado (causa 2) |
| 4 | Con IVA | total a no más de $2 de S_nav × 1,19 | Diferencia por IVA |
| 5 | Compatible con decimales perdidos | ~~Algún ítem que no es «Unitario», y~~ El total dentro del margen: la suma de `Math.round((c − 0,005) × p)` y la de `Math.round((c + 0,005) × p)`. Una línea «Unitario» con cantidad entera suma su valor exacto | **Este error puede explicarlo** |
| 6 | Sin explicar | Lo demás | Otra causa |

**Por qué cambiaron la 3 y la 5 (2026-12-30, al implementar el script, decisión del desarrollador):**

- Al editar, las líneas precargadas traen el redondeo del servidor y las agregadas o con precio cambiado, el del navegador. Dos líneas de 0,25 × $17.850, la segunda agregada al editar, suman $8.925: ni S_nav ($8.926) ni S_srv ($8.924). Con la condición anterior caía en la 5 sin haber perdido ningún decimal.
- El margen en una línea «Unitario» entera no tiene sentido, porque la pantalla no la deja agregar con decimales. 10 unidades de $10.000 más 1 m² de $7.140, con el total rebajado $80 a mano ($107.060), caía en la 5; ahora cae en la 6.
- La condición «algún ítem no es Unitario» sobra: si ninguna línea lleva margen, el margen es un solo valor que ya atrapa la categoría 2.

Salida: conteos por categoría; para la 5, cuántos tienen pagos, cuántos quedarían con saldo negativo al abrir y guardar, y las diferencias agrupadas por rango (hasta $2, hasta $100, más de $100). Como dato informativo, cuántos vienen de una conversión o de «Reabrir» (evento o nota del abono). En pantalla, sin nombres; la bitácora y este documento registran solo conteos.

**Sobre las diferencias legítimas:**

- **IVA al convertir (RDA-029, punto 4): hoy no existe.** `convertir_cotizacion` copia `valor_total` sin IVA (`services/cotizaciones.py:102`; pendiente en la Épica 14). La categoría 4 se deja para separarlo si algo así aparece o si la RDA-029 se implementa antes de contar; se espera 0.
- **Redondeo por línea (ITM-06):** queda en las categorías 2 y 3.

**Lo que el conteo no puede distinguir:**

- La categoría 5 es «compatible», no «causada»: la cantidad original no se guardó. Un total cambiado por otra vía que caiga dentro del margen se ve igual.
- Un registro descuadrado que **ya se editó y guardó** aparece como «Cuadra»: el total viejo se perdió. La categoría 5 no mide todo el daño.
- El margen usa la unidad actual del producto. **Si se cambió después de la venta**, la línea puede quedar mal clasificada: de «Unitario» a m² o ml, una cantidad entera recibe un margen que no le corresponde (la 5 se amplía); de m² o ml a «Unitario», una cantidad que quedó entera al redondear suma exacto y el registro puede caer en la 6.
- **Una pérdida de decimales cuyo total caiga dentro del intervalo de la categoría 3** (a lo más $1 por línea de medio peso) se cuenta como medio peso.
- La «diferencia» que agrupa la salida es la del total guardado contra el que **hoy** propone «Editar» (redondeo del servidor). El saldo negativo se calcula con ese mismo total.
- Los conteos de origen («conversión», «Reabrir») son un mínimo: el evento existe desde el 2026-10-25 y se purga a los 365 días.

Conviene correrlo **pronto y antes de desplegar**: cada edición guardada de un registro afectado borra su evidencia.

**Limitación del arreglo:** evita descuadres nuevos, pero **los que ya existen seguirán cambiando de total al editarlos**, sin aviso (P2).

### Resultado del conteo (2026-12-31, consola)

Volcado `respaldo_31-12-2026_00-40-54.sql`, restaurado en la réplica con paridad 0.

| Categoría | Pedidos | Cotizaciones |
| :-------- | ------: | -----------: |
| 1 · Sin ítems | 127 | 0 |
| 2 · Cuadra | 1.081 | 36 |
| 3 · Medio peso | 0 | 0 |
| 4 · Con IVA | 0 | 0 |
| 5 · Compatible con decimales perdidos | 1 | 0 |
| 6 · Sin explicar | 0 | 0 |
| **Total** | **1.209** | **36** |

El registro de la categoría 5 tiene pagos, una diferencia de más de $100 y ningún saldo negativo. Se revisó con el dueño (P2).

## Etapas

| Etapa | Qué | Quién |
| :---- | :-- | :---- |
| A | Script del conteo y sus pruebas. El desarrollador refresca la réplica y lo corre | Agente; corrida del desarrollador |
| B | Regresiones que fallan (sin tocar el código de la aplicación). Se anota cuáles fallan y cómo | Agente |
| C | Servidor: excepción, comprobación en `_lineas`, mensaje en las cuatro vistas, docstrings y tabla | Agente |
| D | Pantalla: aviso en `index.js`. `python scripts/compilar_css.py` (obligatorio al cambiar `static/js/`) | Agente; la compilación, el desarrollador |
| E | ~~Si P1 entra,~~ Causa 2 (P1 = A). Recorrido en el puerto 8001 a 360 y 1280 px, claro y oscuro. ITM-05 (y la regla nueva de dos decimales) en `logica-de-negocio.md`, auditoría y bitácora | Agente |
| F | Commit, etiqueta, despliegue y día 0. **Hecha el 2026-12-31** | Desarrollador |

## Regresiones (fallan antes del arreglo)

| N.º | Qué comprueba | Hoy |
| :-- | :------------ | :-- |
| R24 | Las 13 filas y los 3 casos de diez cifras se rechazan en las cuatro puertas y no guardan nada | 302 y se guardan |
| R25 | El rechazo muestra el texto propio con el nombre del producto, conserva `items_json` y, al editar, deja intactos ítems y total | Se guarda sin aviso |
| R26 | El manejador de «Agregar» de `index.js` tiene la revisión y su texto. Es una comprobación del texto del archivo: el comportamiento se verifica en el navegador, antes y después | No existe |
| R27 | ~~**Solo si P1 entra:**~~ Editar un pedido y una cotización de 0,25 × $17.850 propone $4.463. **Se verifica en el navegador (P1 = A)** | Propone $4.462 |

Pruebas de resguardo (pasan antes y después, sin número): `1.50`, `1.000` y `"2.50"` se aceptan; editar sin cambios ítems guardados con 0,29, 1,13 y 99999999,99 no se rechaza; las del script (se niega con otra base, clasifica cada categoría con datos de fábrica, no escribe y no imprime nombres).

## Criterios de aceptación

- [x] R24 a R26 (y R27 si aplica) fallaban antes del arreglo y pasan después; quedan anotadas las dos corridas (2026-12-31: bitácoras b y e).
- [x] En las cuatro puertas, una cantidad `1.005` enviada al servidor no crea ni cambia ninguna fila (2026-12-31, etapa C).
- [x] En «Nuevo pedido», «Editar pedido», «Nueva cotización» y «Editar cotización», «Agregar» con `1.005` muestra el aviso, no agrega, no cambia el total y conserva producto, precio y cantidad (2026-12-31, etapa D).
- [x] `1.50` y `1.000` se agregan y se guardan (2026-12-31).
- [x] La tabla conserva sus 61 filas; solo las 13 listadas cambian de resultado ~~(14 si P3 así lo decide)~~ (2026-12-31).
- [x] `test_servicios_items.py` pasa sin cambios (2026-12-31).
- [x] `python manage.py test pedidos` en `OK`, `check` sin errores y `makemigrations --check --dry-run` sin cambios (2026-12-31).
- [x] El script corre en la réplica y la bitácora registra la fecha del respaldo y los conteos por categoría, sin números de registro ni datos de clientes (2026-12-31).
- [x] Ningún dato existente se modificó (2026-12-31: sin migraciones ni correcciones; el script solo lee).

**Al cierre (2026-12-31):** los criterios se comprobaron en local. En producción, el día 0 fue sin guardar: el rechazo del servidor y una edición guardada con el código nuevo **no se probaron** ([producción](../../99_bitacora/epica-14-mantenimiento/bitacora-14-08-produccion.md)).

## Despliegue y vuelta atrás

Sin migraciones ni dependencias. **Con `collectstatic`** (cambia `index.js`; puede cambiar `tailwind.css`). El agente prepara la sección en `docs/operacion/despliegue.md`.

1. **PC:** lista de comprobación previa (`despliegue.md`, sección 2), incluidos los estilos compilados y la suite en verde.
2. **PC:** commit, `git push`, etiqueta anotada `v14.7-cantidad-dos-decimales` y `push` de la etiqueta.
3. **PythonAnywhere:** respaldo de rutina, descargado y verificado.
4. **PythonAnywhere:** `git fetch origin --tags`, `git checkout v14.7-cantidad-dos-decimales`, `python manage.py collectstatic --noinput` y Reload.
5. **Día 0, sin guardar nada:** en «Nuevo pedido», «Agregar» con `1.005` debe mostrar el aviso; con `1.5` en un producto por m² debe agregar; salir sin guardar. Revisar `server.log`.
6. **Aviso a quienes operan:** «La cantidad ahora acepta hasta dos decimales. Si escribes tres, el producto no se agrega y la pantalla te avisa.»

**Vuelta atrás:** `git checkout v14.6-edicion-sin-items` (2026-12-31; antes, `v15.10-cierre-visual`), `collectstatic` y Reload. No hay esquema ni datos que revertir: lo rechazado nunca se guardó. Al volver atrás, el defecto queda vivo de nuevo.

**Resultado (2026-12-31):** desplegada sin vuelta atrás. Con esta versión en producción, el destino de retroceso del próximo despliegue es `v14.7-cantidad-dos-decimales`.

## Fuera de alcance

- Cotizador por medidas (RDA-031, COT-08 a COT-12, A-10, A-11, 10-03).
- Comparar en el servidor el total (`valor_venta`, `valor_total`) con la suma de los ítems (Épica 09).
- Guardar tres decimales (cambiar el tipo de columna es Clase 3).
- Corregir registros ya descuadrados.
- IVA al convertir (RDA-029) y precio bruto o neto de la pantalla (ITM-04).

## Preguntas abiertas (`PENDIENTE_DESARROLLADOR`)

| # | Pregunta | Opciones |
| :- | :------- | :------- |
| P1 | **Resuelta: A (2026-12-30).** ¿La causa 2 (medio peso) entra en esta iteración? | **A:** sí, `index.js` recalcula los subtotales al cargar con `Math.round` (una línea; se verifica en el navegador). **B:** sí, las dos vistas de edición imitan `Math.round` (se prueba con Django). **C:** otra iteración |
| P2 | **Resuelta (2026-12-31): se revisó el único caso con el dueño; no se corrige ningún dato.** ~~Abierta: se decide después del conteo.~~ Los ya descuadrados seguirán cambiando de total al editarlos. ¿Qué se hace? | Nada; avisar en «Editar» cuando el total propuesto difiere del guardado (alcance nuevo); avisar al dueño qué no editar |
| P3 | **Resuelta: se mantiene la propuesta (2026-12-30).** `"1e-999999999"` (texto) hoy se guarda como 0.00 aunque su valor tiene más de dos decimales. Un negativo como `-1.005` se rechazaría | Mantener el 0.00 (propuesta del diseño) o rechazarlo; confirmar que `-1.005` se rechaza |
| P4 | **Resuelta: sí, solo en pantalla (2026-12-30).** ¿El script puede mostrar en pantalla los números de la categoría 5 (`--ids`, como `contar_duplicados`), sin anotarlos en documentos? | Sí o solo conteos |
| P5 | **Sin decisión aparte (2026-12-31).** ¿Se le pide ya al dueño, mientras no se despliegue, escribir cantidades con dos decimales como máximo? | Sí o no |
| P6 | **Respondida (2026-12-31): máximo dos decimales.** ~~(`PENDIENTE_CLIENTE`)~~ ¿Hay trabajos en que necesite una cantidad con tres decimales? ¿Cómo la obtiene hoy? | Solo informa: guardar tres decimales está fuera de alcance |
