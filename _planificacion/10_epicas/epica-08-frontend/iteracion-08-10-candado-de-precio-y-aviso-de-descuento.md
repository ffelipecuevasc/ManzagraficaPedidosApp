# Iteración 08-10 · Candado de precio y aviso de descuento

- **Épica:** [08 · Frontend](definicion-epica-08.md)
- **Estado:** **`Terminada` (2026-12-24):** desplegada como `v8.10-candado-de-precio` sobre `8f498f5` y día 0 conforme ([evidencia](evidencia-08-frontend/evidencia-08-10.md)). Antes: ~~`En revisión` (2026-12-24): implementada en local, sin commit ni despliegue.~~ ~~`Pendiente`, redactada el 2026-12-24 (solo documentos). Para iniciarla faltan: resolver D1 a D11, aceptar la RDA-035, aprobar el inicio y dar la consulta previa.~~ Resultado en [«Resultado de la ejecución»](#resultado-de-la-ejecución) y en la [bitácora](../../99_bitacora/epica-08-frontend/bitacora-08-10-ejecucion.md).
- **Aprobación (2026-12-24, del desarrollador) [dicho]:** D1 a D11 con la recomendada, la RDA-035, el inicio y la consulta previa (`index.js`, `base.html`, `tailwind.css` y un superusuario temporal en `manzagrafica_e2e`).
- **Respuestas del dueño (2026-12-24, por medio del desarrollador) [dicho]:** (1) hay ítems gratis, anotados con $0; (2) con un catálogo que subió también quiere el aviso; (3) no lo necesita en cotizaciones; (4) el candado queda abierto mientras arma el pedido; (5) avisa desde $8.499 sobre $10.000, con $8.500 justos no. Coinciden con D6, D5, D3 y D11.
- **Decidido (2026-12-24, del desarrollador) [dicho]:** la 08-10 se hace en la Épica 08 y **antes de la 08-09**; incluye AUD-05-005 y el candado de precio (ITM-03); en los pedidos **se mantiene el aviso** cuando el precio queda más de 15 % bajo el catálogo, y lo del cotizador es aparte (cierra A-12).
- **Subfase del plan:** nueva.
- **Depende de:** 08-08 (`Terminada`). Se redacta sobre `v8.9-politica-estricta`.
- **La espera:** 08-09, que pasa a depender de esta.
- **RDA relacionadas:** RDA-030 (el precio es del superusuario; la validación del servidor es de la Épica 09), RDA-031 (cotizador), RDA-029 (neto y bruto), RDA-034 (política de contenido), RDA-007, RDA-025. Lo que se decida aquí queda en la **RDA-035** ([borrador](#borrador-de-la-rda-035)).
- **Reglas de negocio:** ITM-01 a ITM-06, PED-03, PED-06, PRC-01, C-07, A-01, A-12.
- **Hallazgos:** AUD-05-005.
- **Cambio de esquema:** ninguno.
- **Respaldo previo:** no.
- **Etiqueta propuesta:** `v8.10-candado-de-precio`; retroceso `v8.9-politica-estricta`.
- **Base de las lecturas:** `main`, commit `93d7a3e`, árbol limpio.

## Objetivo

Que el precio de un ítem venga **cerrado** con el valor del catálogo y solo se cambie a propósito; que la pantalla de pedidos **avise** cuando el precio queda más de 15 % bajo el catálogo; y que el campo **no parta en 0**. Es una ayuda contra errores, **no un control de seguridad**: el servidor sigue guardando el precio que llega hasta la Épica 09.

## Cómo se lee este documento

- **[verificado]:** lo leí en el código o en los documentos de `main`.
- **[derivado]:** cuenta hecha a partir de lo anterior.
- **[inferido]:** deducción sin probar.
- **[dicho]:** lo dijo el desarrollador.
- **No verificado:** no lo pude comprobar.

En esta redacción **no se usó el navegador** ni se corrió la suite.

## Qué pasa hoy

### E1. El precio se edita en dos lugares [verificado]

| Lugar | Dónde | Qué pasa |
| :---- | :---- | :------- |
| Campo para agregar (`#input-precio`) | `pedido_form.html:191-192`; `cotizacion_form.html:187-188` | Editable. Sin `name`, sin valor inicial, `placeholder="0"`, y su `<label>` no tiene `for` |
| Precio de **cada fila** de la tabla | `static/js/index.js:639-641`; escucha en `:674-680` | Editable. Sin `name` ni nombre accesible |

Un candado que solo cubra el campo de agregar no sirve: basta corregir el precio en la fila.

### E2. Qué se envía y qué guarda el servidor [verificado]

- **Ninguno de los dos campos se envía.** `renderTable` escribe todo en el campo oculto `items_json` (`index.js:659`; `pedido_form.html:286`).
- El servidor toma `precio_unitario` de ese JSON y lo guarda tal cual (`services/items.py:85-89`), sin compararlo con el catálogo ni validar el total. Lo fija a propósito `test_pedidos.py:126` (`test_el_precio_lo_envia_el_navegador`).

### E3. De dónde sale el precio que se propone [verificado]

- Cada opción del selector de productos lleva `data-precio` con el **precio bruto** del catálogo, en pedidos **y en cotizaciones** (`pedido_form.html:160`; `cotizacion_form.html:156`). El neto en cotizaciones está decidido y pendiente (ITM-04, Épica 14).
- Al elegir un producto, `index.js:520-547` copia ese valor al campo.
- La creación rápida de producto devuelve el bruto (`views/productos.py:111-119`) y el script lo pone en la opción nueva (`index.js:750-761`).
- Todos los productos están en el selector: desde ahí se puede saber el precio de catálogo de **cualquier fila**, sin consultas ni cambios en las vistas [derivado].

### E4. AUD-05-005: por qué parte en 0

- **Reproducido** en la 08-07 con un producto inventado de $0: el campo parte en «0» y se puede agregar así [verificado en [la bitácora](../../99_bitacora/epica-08-frontend/bitacora-08-07-ejecucion.md)].
- `index.js:527` lee `data-precio` como **texto**: `"0"` cuenta como verdadero y `:536` escribe 0 en el campo. Además, el foco salta a la cantidad (`:544`) [verificado].
- **Un producto de $0 se crea sin querer:** la creación rápida envía `precio || 0` (`index.js:742`) y `ProductoForm` no exige un mínimo (`forms.py:261-278`) [verificado]. PRC-01 lo corrige en la Épica 14.
- Al agregar, un campo vacío vale 0 y entra un ítem de $0 sin aviso (`index.js:578`; solo se valida la cantidad, `:580-597`) [verificado].
- Lo que se escribe tras el 0 se lee bien (`"015000"` es 15000): es molestia visual, no dato erróneo [derivado].

### E5. Editar, reabrir y convertir [verificado]

| Acción | Qué hace con el precio |
| :----- | :--------------------- |
| Editar pedido | Carga el precio **guardado** de cada ítem (`views/pedidos.py:150-164`), no el del catálogo |
| Editar cotización | Ídem (`views/cotizaciones.py:140-154`) |
| Reabrir pedido | El servidor copia el precio guardado (`services/pedidos.py:159-163`); la pantalla no muestra precios. Usar el catálogo actual está decidido (PED-06, Épica 14) |
| Convertir cotización | El servidor copia el precio de cada ítem (`services/cotizaciones.py:109-115`); la pantalla no lo deja editar |

### E6. Restricciones técnicas de la pantalla [verificado]

- **Los dos formularios comparten `initProductManager()`** y los mismos `id`. Lo que se cambie en el script llega a las cotizaciones, salvo que la plantilla diga lo contrario.
- **La política de contenido bloquea** scripts, estilos y `on…=` en línea (RDA-034).
- `index.js:214-217` **reescribe entero** el título de la tabla (`#titulo-tabla-items`): una casilla puesta ahí desaparecería al elegir cliente.
- `index.css:63-82` pinta de blanco los campos numéricos con más peso que una clase de Tailwind como `bg-slate-100`; en oscuro usa `!important` (`:108-122`). El aspecto de «cerrado» no sale solo con esa clase [derivado].
- `iconoHtml()` solo encuentra los íconos de `<template id="iconos-js">` (`templates/base.html:70-76`), y hoy no está `warning-outline`. Lo vigila `test_plantillas_y_estaticos.py:974`.

## Explicación para principiante: un campo bloqueado no es seguridad

Lo que ves en el navegador **es tuyo**: llegó a tu computador y puedes cambiarlo. El servidor no ve la pantalla; solo recibe texto.

```html
<!-- Ejemplo: no es código del proyecto. -->
<input type="number" value="10000" readonly>
```

Con las herramientas del navegador (F12) se borra la palabra `readonly` y el campo se deja escribir. Ni siquiera hace falta la pantalla:

```bash
# Ejemplo: no es código del proyecto. La misma petición que haría el formulario, escrita a mano.
curl -X POST https://ejemplo.invalid/pedidos/nuevo \
  -b "sesion=..." -d "token=..." \
  -d 'items=[{"producto": 1, "cantidad": 1, "precio": 1}]'
```

Quien tenga una sesión puede mandar el precio que quiera. La seguridad está donde el usuario no puede editar: **en el servidor**.

```python
# Ejemplo: no es código del proyecto. Así protege un servidor.
def revisar_precio(usuario, precio_recibido, precio_catalogo):
    if not usuario.es_administrador and precio_recibido != precio_catalogo:
        raise ValueError('El precio no corresponde al catálogo.')
```

| | Candado en pantalla (esta iteración) | Validación en el servidor (Épica 09) |
| :-- | :-- | :-- |
| Evita | Cambiar un precio **sin querer** | Cambiarlo **sin permiso** |
| Se puede saltar | Sí, en segundos | No desde el navegador |
| Hoy | Hay un solo usuario, superusuario (USR-01): no hay a quién impedir | Hace falta cuando exista el operador |

**`readonly` y `disabled` no son lo mismo:**

| Atributo | Se ve y se lee | Recibe el foco del teclado | Se envía con el formulario (si tiene `name`) |
| :------- | :------------- | :------------------------- | :------------------------------------------- |
| `readonly` | Sí | **Sí** | Sí |
| `disabled` | Atenuado | No | **No** |

## Alcance

1. **Campo de precio que no parte en 0** (AUD-05-005, D8) y sin agregar un ítem con el precio vacío (D7).
2. **Candado de precio:** campo de agregar y filas cerrados por defecto, con una casilla que los abre (D1 a D4).
3. **Aviso de más de 15 % bajo el catálogo** en pedidos (D9 a D11).
4. **Nombre accesible** para el campo de precio y para el de cada fila, porque ahora deben anunciar su estado.
5. Pruebas, `docs/operacion/pruebas.md` (secciones 9 y 11), `despliegue.md` y bitácora.

## Fuera de alcance

- **El cotizador** (RDA-031, COT-08 a COT-12, A-10, A-11, 10-03): ni medidas, ni descuento global, ni el dato «% bajo el precio base».
- **ITM-05** (decimales en productos unitarios) y **el precio neto en cotizaciones** (ITM-04, Épica 14).
- **Validar el precio en el servidor** (ITM-02, Épica 09), incluido el precio $0 o negativo (A-01).
- Exigir un precio de catálogo mayor que cero (PRC-01, Épica 14) y reabrir con el precio actual (PED-06, Épica 14).
- Registrar quién dio un descuento, o mostrarlo en el detalle, el PDF o las estadísticas.
- Rediseñar los formularios (Épica 15).
- Cambios en `views/`, `services/`, `forms.py`, modelos o migraciones.

## Quién hace qué

| Desarrollador | Agente |
| :------------ | :----- |
| Resolver D1 a D11, aceptar la RDA-035, aprobar el inicio y dar la consulta previa | Pruebas en rojo, código, documentos y bitácora |
| `python scripts/compilar_css.py` | Revisión con Playwright en el 8001 |
| Flujos de superusuario, si no autoriza el usuario temporal; datos reales y teléfono | Entregar los pasos |
| Preguntar al dueño (sección «Preguntas para el dueño») y avisarle antes de desplegar | Redactar el aviso |
| Commit, etiqueta, despliegue y día 0 | Proponer el mensaje |

## Consulta previa

| Qué | Por qué se consulta |
| :-- | :------------------ |
| Editar `static/js/index.js` | Fuera de «Permitido sin consulta» |
| Editar `templates/base.html` (sumar el ícono) | Ídem |
| `static/css/tailwind.css` recompilado | Lo genera el desarrollador |
| Un **superusuario temporal** en `manzagrafica_e2e` | El usuario de Playwright es común y no vería la casilla (D1). `pruebas.md`, 11.9, lo autoriza hoy solo para «Base de Datos» |

Las plantillas de `pedidos/templates/` y las pruebas están permitidas. Sin dependencias, migraciones, configuración ni consultas nuevas: `request.user` ya está cargado [inferido].

## Decisiones

**Abiertas** (`PENDIENTE_DESARROLLADOR`). En cada una, la recomendada es A.

### D1 · ¿Quién ve la casilla?

| Opción | Pros | Costo |
| :----- | :--- | :---- |
| **A (recomendada):** solo el superusuario; los demás ven el campo cerrado y «Solo un administrador puede cambiar el precio» | Ya cumple ITM-02 en la pantalla; hoy nada cambia para nadie | Parece un permiso y no lo es hasta la 09 (contradicción 2) |
| B: todos, hasta la Épica 09 | No simula un permiso | Contradice ITM-03 («solo para superusuarios») y se rehace en la 09 |
| C: solo el superusuario, y a él sin candado | Menos clics | No hay candado: no evita el error de quien hoy usa el sistema |

### D2 · ¿Cuántas casillas y qué abren?

| Opción | Pros | Costo |
| :----- | :--- | :---- |
| **A (recomendada):** una por formulario, arriba a la derecha de «Productos», con el texto «Editar el precio»; abre el campo de agregar **y** las filas | Un solo control, como pedía la propuesta original | Abierta, permite tocar cualquier fila |
| B: una por fila y otra en el campo de agregar | Más precisa | Más clics, una columna más y poco espacio a 360 px |
| C: la casilla abre solo el campo de agregar; las filas, siempre cerradas | La más estricta | Para corregir un precio hay que quitar el ítem y agregarlo de nuevo |

La casilla va junto al encabezado de la sección, **no** dentro de `#titulo-tabla-items` (E6).

### D3 · ¿Cuánto queda abierto?

| Opción | Pros | Costo |
| :----- | :--- | :---- |
| **A (recomendada):** como la dejes mientras estés en la pantalla; **siempre parte cerrada** al cargar, al volver con un error y con «atrás» | Predecible; sirve para un pedido con varios descuentos | Se puede olvidar abierta durante ese pedido |
| B: se cierra sola después de agregar cada producto | Más resguardo | Con filas incluidas (D2 A) se cierra «sola» mientras corriges otra |

Con A, al desmarcarla el campo de agregar vuelve al precio de catálogo y **las filas conservan el suyo**. La casilla lleva `autocomplete="off"` para que el navegador no la restaure marcada [inferido; probar].

### D4 · ¿Con qué se cierra, y qué se envía?

En las dos primeras opciones **no cambia lo que se envía**: estos campos no tienen `name` y el precio viaja en `items_json` (E2). La diferencia es de uso y de accesibilidad.

| Opción | Pros | Costo |
| :----- | :--- | :---- |
| **A (recomendada):** `readonly` | Se puede enfocar, leer y copiar; el lector de pantalla anuncia «solo lectura»; Enter sigue agregando el ítem | Hay que darle aspecto de cerrado (E6) |
| B: `disabled` | Se ve atenuado sin trabajo | El teclado se lo salta, Enter deja de agregar, el foco automático de `index.js:545` falla y el contraste atenuado suele ser bajo |
| C: ocultar el campo y mostrar el precio como texto | Muy claro | Rehacer filas y alineación; dos versiones de cada precio |

El campo sale **cerrado desde el HTML**, no desde el script. Aspecto propuesto en claro: `read-only:bg-slate-100 read-only:text-slate-700` (9,45:1 [derivado]); el `slate-500` que usa «Valor Total» daría 4,34:1 y no alcanza AA.

### D5 · ¿Qué pasa en las cotizaciones?

| Opción | Pros | Costo |
| :----- | :--- | :---- |
| **A (recomendada):** candado y arreglo del 0 en pedidos **y** cotizaciones; **aviso solo en pedidos** | Un precio no se cuela sin candado por la conversión; el aviso de cotizaciones queda para el cotizador («aparte») | Hasta la 10-03, la cotización no avisa |
| B: todo en las dos pantallas | Mismo comportamiento | La 10-03 reemplaza ese aviso por su dato; se hace dos veces |
| C: todo solo en pedidos | No se toca la pantalla de cotización | AUD-05-005 queda a medias y, al convertir, el pedido hereda precios sin candado |

La plantilla decide con un atributo en el formulario; el script no adivina en qué pantalla está:

```html
<!-- Ejemplo: no es código del proyecto. Solo el formulario de pedido lo lleva. -->
<form id="pedidoForm" data-umbral-descuento="15">
```

### D6 · Editar un pedido cuyo precio ya difiere del catálogo, o cuyo catálogo cambió

En las tres opciones **el precio guardado no se toca** (ITM-01): la fila parte cerrada con su valor.

| Opción | Pros | Costo |
| :----- | :--- | :---- |
| **A (recomendada):** avisar en todas las filas, comparando con el catálogo **de hoy** y diciéndolo: «bajo el precio **actual** del catálogo» | Es la respuesta del dueño (el precio original es el del catálogo, 2026-11-18); sin columnas nuevas | Tras un alza, un pedido antiguo muestra aviso sin que haya habido descuento |
| B: avisar solo en lo agregado o cambiado en esta visita | Sin avisos «viejos» | Un descuento grande guardado deja de verse |
| C: guardar el precio de catálogo al vender | Aviso exacto | Columna nueva (Clase 2), contra BD-01; pediría otra excepción |

### D7 · Producto sin precio o creado al vuelo

El producto creado al vuelo **con** precio llega cerrado, como cualquiera. La decisión es para el que vale $0.

| Opción | Pros | Costo |
| :----- | :--- | :---- |
| **A (recomendada):** el campo queda **vacío y abierto solo para ese producto** (superusuario), con «Sin precio en el catálogo: escríbelo»; agregar con el campo vacío muestra «Escribe el precio»; un **0 escrito a mano se acepta**; sin aviso de descuento | No estorba; ningún ítem entra en $0 por descuido; no decide A-01 | Una excepción al candado que hay que probar |
| B: hay que marcar la casilla igual | Candado sin excepciones | Un paso extra sin nada que proteger |
| C: no se puede agregar hasta que tenga precio | Fuerza a arreglar el catálogo | Adelanta PRC-01 y puede frenar una venta |

Un operador (desde la Épica 09) no podría agregar un producto sin precio: se anota para la 09.

### D8 · Cómo se corrige AUD-05-005

| Opción | Pros | Costo |
| :----- | :--- | :---- |
| **A (recomendada):** campo vacío cuando el catálogo es $0, sin el `placeholder="0"`, **y** seleccionar el contenido al enfocar un campo abierto (agregar y filas) | Cubre el 0 del catálogo y el 0 ya guardado en una fila | Dos cambios chicos |
| B: solo dejarlo vacío | Mínimo | En una fila con 0 se sigue escribiendo al lado |
| C: solo seleccionar al enfocar | No cambia lo que se ve | El campo sigue partiendo en 0 |

### D9 · Reabrir y convertir

| Opción | Pros | Costo |
| :----- | :--- | :---- |
| **A (recomendada):** no se tocan; no muestran precios editables. El aviso aparece al editar el pedido que resulte | Cambio acotado | Al reabrir o convertir no se avisa en ese momento |
| B: avisar también en esas dos pantallas | Se ve antes | Cálculo repetido en el servidor y dos pantallas más |
| C: adelantar «reabrir con el precio actual» (PED-06) | Menos diferencias | Es de la Épica 14 y cambia datos que se guardan |

### D10 · ¿Cómo y dónde se muestra el aviso?

| Opción | Pros | Costo |
| :----- | :--- | :---- |
| **A (recomendada):** texto con ícono **bajo el campo de agregar y bajo el precio de cada fila**; no bloquea guardar | Se ve donde está el problema | La columna es angosta: en la fila va un texto corto en dos líneas |
| B: una ventana al agregar o cambiar | Imposible de ignorar | Interrumpe, y no queda a la vista al editar |
| C: un solo resumen junto al total | Menos ruido | No dice qué línea es |

Con A:

- **Textos:** bajo el campo, «Más de 15 % bajo el precio actual del catálogo ($11.900)»; en la fila, «Más de 15 % bajo catálogo» y «Catálogo: $11.900».
- **No depende del color:** ícono `warning-outline` decorativo más la frase completa.
- **Color:** `amber-800` en claro (7,09:1 sobre blanco) y `amber-300` en oscuro (12,43:1 sobre `card-dark`) [derivado]. No rojo (se lee como error que bloquea) ni `yellow-800`, que es el color del texto de acento.
- **Lector de pantalla:** cada campo enlaza su aviso con `aria-describedby`; una **sola** región `aria-live="polite"` fuera de la tabla anuncia los cambios, porque las filas se rehacen enteras.
- **Sin código en línea:** se muestra y oculta con clases; el texto se escribe con `textContent`.

### D11 · El límite exacto y el redondeo

| Opción | Pros | Costo |
| :----- | :--- | :---- |
| **A (recomendada):** avisa si `precio × 100 < catálogo × 85`, con enteros y en la base que muestra la pantalla (bruto); **no muestra un porcentaje** | Sin decimales ni tolerancias; «más de 15 %» es estricto | No dice cuánto es el descuento |
| B: igual, mostrando el porcentaje truncado | Informa más | A $10.114 sobre $11.900 diría «15 %» en un aviso de «más de 15 %» |
| C: comparar en neto (precio ÷ 1,19) | Misma base que el catálogo guardado | Aparece el redondeo de $1 y el límite se vuelve borroso |

Con catálogo $11.900 [derivado]:

| Precio | ¿Avisa? |
| -----: | :------ |
| 10.116 | No |
| 10.115 | No: es exactamente 15 % |
| 10.114 | **Sí** |

Con catálogo $0 no hay con qué comparar: no avisa. Un precio 0 con catálogo mayor que 0 sí avisa.

## Borrador de la RDA-035

> **RDA-035 · Candado de precio en la pantalla y aviso de descuento sobre el 15 % en pedidos**
>
> - **Fecha:** 2026-12-24
> - **Estado:** **Borrador** (se acepta al resolver D1 a D11 y se copia a `decisiones.md`)
> - **Relacionadas:** RDA-030 (aplica en la interfaz su punto 3; la validación del servidor sigue en la 09-01), RDA-031 (cierra lo que dejó abierto: su dato del cotizador **no** reemplaza el aviso en pedidos), RDA-029 (no cambia), RDA-034
> - **Reglas:** ITM-03, ITM-01, ITM-02, C-07, A-12
> - **Épica:** 08 (iteración 08-10)
>
> **Contexto:** el precio de cada ítem se puede escribir en el campo de agregar y en cada fila, y cambia sin que nada lo señale. El dueño pidió un candado y un aviso (2026-11-18 y 2026-12-07). El cotizador (2026-12-13) trae un dato informativo propio y quedó abierto si reemplazaba el aviso (A-12).
>
> **Decisión** (con las opciones recomendadas):
>
> 1. El precio viene cerrado (`readonly`) con el valor del catálogo, en el campo de agregar y en las filas; una casilla por formulario, visible solo para un superusuario, lo abre y parte siempre desmarcada.
> 2. En pedidos, un aviso no bloqueante cuando `precio × 100 < catálogo × 85`, comparado con el catálogo vigente en precio bruto, con texto e ícono.
> 3. En cotizaciones rigen el candado y el arreglo del campo en 0; el aviso no.
> 4. Un producto sin precio deja el campo vacío y abierto; no se agrega un ítem con el precio vacío.
> 5. El precio guardado de un ítem nunca se reemplaza por el del catálogo al editar.
> 6. **No es un control de seguridad.** El servidor no cambia: la garantía es la validación para el operador (ITM-02, 09-01).
>
> **Alternativas consideradas:** las de la sección «Decisiones» de la iteración, con su costo. Además, llevarlo a la Épica 09: descartada por el desarrollador, porque la Épica 15 rediseña esos formularios entremedio.
>
> **Consecuencias:** se gana evitar cambios de precio sin querer y ver los descuentos grandes al escribirlos. Se pierde un clic para cambiar un precio. A vigilar: la 10-03 y la 15-09 reescriben estos formularios y deben conservar candado y aviso; un precio con descuento de cotización (hasta 20 %) mostrará el aviso al editar el pedido; la 09-01 debe validar en el servidor con la misma base de precio.

## Supuestos

- **S1.** El porcentaje de «15» no se hace configurable: va en la plantilla del pedido.
- **S2.** Todos los productos siguen estando en el selector (E3). Si alguna vez se filtran, el aviso de las filas necesita otra fuente.
- **S3.** Un campo numérico con `readonly` no cambia con las flechas ni con la rueda del mouse [inferido; se prueba].

## Pasos

0. Decisiones, RDA-035 copiada a `decisiones.md`, aprobación y consulta previa.
1. Línea base: suite en verde y `check`. Reproducir AUD-05-005 en `manzagrafica_e2e` creando al vuelo un producto sin precio.
2. Guardias G49 a G55 y pruebas C1 y C2 escritas; las guardias, vistas en rojo.
3. Campo que no parte en 0 (D7, D8).
4. Candado: plantillas, casilla y filas (D1 a D6).
5. Aviso en pedidos (D10, D11) e ícono en `base.html`.
6. `python scripts/compilar_css.py` (desarrollador), suite, `check` y `makemigrations --check --dry-run`.
7. Flujos F1 a F8 con la consola abierta, en claro y oscuro, a 360 × 800 y 1280 × 800.
8. Mutaciones (quitar el `readonly`, cambiar el 85 y ver las guardias en rojo), documentos y bitácora.

## Pruebas en rojo

Archivo nuevo: `pedidos/tests/test_candado_de_precio.py`.

| Guardia | Comprueba | Hoy |
| :------ | :-------- | :-- |
| **G49** | Pedido y cotización, al crear y editar, traen para un superusuario la casilla con etiqueta, sin `checked` y con `autocomplete="off"` | falla |
| **G50** | Para un usuario común no hay casilla y sí el texto explicativo | falla |
| **G51** | `#input-precio` llega con `readonly`, sin `placeholder="0"` y con un `<label for="input-precio">` | falla |
| **G52** | El formulario de pedido declara `data-umbral-descuento="15"` y trae la región del aviso; el de cotización no | falla |
| **G53** | `index.js` pone `readOnly` y nombre accesible a los precios de las filas | falla |
| **G54** | `index.js` compara con enteros (`* 100` contra `100 - umbral`), sin decimales | falla |
| **G55** | `index.js` no escribe el precio cuando el catálogo es 0 y tiene el texto «Escribe el precio» | falla |

| Caracterización | Comprueba | Hoy |
| :-------------- | :-------- | :-- |
| **C1** | Editar un pedido reenviando los ítems precargados conserva su precio, aunque el catálogo haya cambiado | **pasa** y debe seguir pasando |
| **C2** | El servidor sigue aceptando un precio distinto del catálogo de un usuario común (el hueco que cierra la 09-01) | **pasa**; la 09-01 la cambiará |

Siguen sin tocarse `test_pedidos.py:117` y `:126` y `test_fronteras_transaccionales.py:366`. G43 (sin código en línea) y la guardia de íconos cubren lo nuevo.

**Límite:** las guardias G53 a G55 solo leen el código. **No prueban lo que hace el navegador**, y el proyecto no corre pruebas de JavaScript: eso lo prueban los flujos.

### Flujos (datos inventados, consola abierta: cero errores y cero infracciones de la política)

| Flujo | Usuario | Qué se hace |
| :---- | :------ | :---------- |
| F1 | común | Pedido nuevo: sin casilla; elegir producto, el campo no se deja escribir (teclado, flechas y rueda); agregar; la fila tampoco |
| F2 | superusuario | Marcar la casilla; bajar el precio en el campo y en una fila: 10.115 no avisa y 10.114 sí (catálogo $11.900); desmarcar y ver que el campo vuelve al catálogo y la fila no cambia |
| F3 | superusuario | Producto al vuelo **con** precio (llega cerrado) y **sin** precio (vacío y abierto); agregar vacío muestra el texto; un 0 escrito entra |
| F4 | superusuario | Editar un pedido con precio distinto del catálogo: se conserva, avisa, y guardar sin tocar no lo cambia |
| F5 | superusuario | Cotización nueva y editada: candado y 0 sí, **aviso no** |
| F6 | superusuario | Volver con un error del servidor y con «atrás»: casilla desmarcada, ítems y precios intactos |
| F7 | superusuario | Solo teclado: llegar a la casilla, marcarla con la barra espaciadora, Enter en el precio agrega o confirma **sin enviar** el formulario |
| F8 | común | Reabrir un pedido y convertir una cotización: igual que antes |

A 360 px el menú lateral ocupa 256 px (defecto preexistente): se revisa como en `pruebas.md`, 11.9, punto 6, y se anota.

## Criterios de aceptación

Marcados al cierre (2026-12-24); las salvedades van en cada uno. **El paso 7 no se cumplió completo:** el agente recorrió F1 a F8 solo a 1280 en claro; el oscuro y los 360 px, por estados ([bitácora](../../99_bitacora/epica-08-frontend/bitacora-08-10-ejecucion.md)).

- [x] El campo de precio y el de cada fila vienen cerrados; solo la casilla de un superusuario los abre. *(La rueda del ratón y Enter en una fila, que el agente no probó, las revisó el desarrollador en local sin errores [dicho].)*
- [x] La casilla parte desmarcada siempre, también al volver con un error y con «atrás».
- [x] Con un producto sin precio, el campo parte vacío y no se agrega sin precio (AUD-05-005).
- [x] En pedidos, el aviso aparece con 10.114 y no con 10.115 (catálogo $11.900), en el campo y en las filas, con texto e ícono, y no impide guardar.
- [x] En cotizaciones no hay aviso.
- [x] Editar sin tocar precios conserva los guardados.
- [x] El aviso se anuncia una vez y cada campo cerrado tiene nombre accesible. **Con un lector de pantalla real: lo prueba el desarrollador o queda como no verificado.** *(Nombres y texto de la región vistos en el navegador. **Con un lector real: no verificado**, como lo admite el criterio.)*
- [x] Contraste AA del aviso y del campo cerrado en los dos modos, medido.
- [x] Sin scripts, estilos ni manejadores en línea; consola sin infracciones.
- [x] Suite en verde, `check` sin errores, sin migraciones y sin consultas nuevas en los formularios. *(Las consultas, por lectura del código: las plantillas solo leen `user.is_superuser`; no se contaron.)*
- [x] Día 0 en producción, con evidencia. *([Evidencia](evidencia-08-frontend/evidencia-08-10.md). Salvedades: sin línea base de `nivel=ERROR` ni de `git status`; sin teléfono; sin guardar.)*

## Despliegue, día 0, retroceso y evidencia

**Antes (en tu PC):** `compilar_css.py`, suite, `check`, `check --deploy` de producción, `makemigrations --check --dry-run`, `git status --short` vacío, etiqueta anotada `v8.10-candado-de-precio` y `git push`. `git diff --stat v8.9-politica-estricta v8.10-candado-de-precio -- requirements.txt pedidos/migrations` sale vacío.

**Aviso a quien usa el sistema, antes de desplegar** (texto propuesto): «Desde hoy el precio viene cerrado con el valor de la lista. Para cambiarlo, marca "Editar el precio". Si queda muy por debajo de la lista, verás un aviso: puedes guardar igual.»

**Despliegue** (en un momento de poco uso)

1. Línea base: `git describe --tags`, `git status --short` y conteo de `nivel=ERROR`.
2. `git fetch origin --tags`, `git checkout v8.10-candado-de-precio`, `python manage.py collectstatic --noinput`, `check` y **un** Reload. Si `collectstatic` falla, no recargues: retrocede.

**Día 0, sin guardar nada:** «Nuevo pedido» (elegir cliente y producto: precio cerrado; marcar la casilla; bajar el precio y ver el aviso; cancelar), «Editar» un pedido existente, «Nueva cotización», claro, oscuro y teléfono, con la consola abierta.

**Retroceso:** `git checkout v8.9-politica-estricta`, `python manage.py collectstatic --noinput`, `check` y Reload. No hay datos que deshacer. Vuelve AUD-05-005.

**Evidencia** (`evidencia-08-frontend/evidencia-08-10.md`, sin nombres ni montos): horas de checkout y Reload, resultado de cada pantalla, infracciones en la consola, `nivel=ERROR` antes y después y `aplicacion_lista`.

## Riesgos

| # | Riesgo | Qué lo contiene |
| :- | :----- | :-------------- |
| 1 | Se cree que el candado impide cambiar precios | Esta iteración y la RDA-035 lo dicen; C2 lo fija; 09-01 |
| 2 | Al editar, el script reemplaza un precio guardado por el del catálogo: **dato comercial alterado** | D6, C1 y F4 |
| 3 | El candado queda en el campo de agregar y no en las filas | G53, F1 y F2 |
| 4 | El dueño cree que el sistema falla porque no puede escribir el precio | Texto junto a la casilla y aviso previo |
| 5 | Tras un alza del catálogo, avisos en pedidos antiguos | D6 A lo dice en el texto («precio actual») |
| 6 | El campo cerrado no se distingue (E6), sobre todo en oscuro | Texto junto a la casilla, además del color; contraste medido |
| 7 | El aviso no cabe en la columna a 360 px | Texto corto en dos líneas; la tabla ya desplaza en horizontal |
| 8 | La 10-03 o la 15-09 borran el candado al rehacer el formulario | G49 a G55 y «Avisos para las siguientes» |
| 9 | Se omite `collectstatic` | Orden del despliegue |

## Contradicciones y avisos

1. **ITM-03 compara «neto en cotizaciones», y hoy la cotización carga bruto** (`cotizacion_form.html:156`); el neto es de la Épica 14 (ITM-04). Con D5 A no hay aviso ahí, y no se toca.
2. **El índice de `logica-de-negocio.md` (sección 15) prohíbe «restringir solo en la interfaz»** en permisos; ITM-03 pide un candado que es solo de interfaz hasta la 09. No es un permiso: hoy hay un solo usuario.
3. **La definición de la Épica 08 no listaba esta iteración en su alcance** y dice que la épica cambia cómo se construyen las pantallas, no cómo se ven (salvo dos casos). La definición se actualizó con la excepción.
4. **`AGENTS.md`, sección 1:** una función de negocio nueva necesita una RDA aprobada. No se implementa sin la RDA-035 aceptada.
5. **RDA-031 y la 10-03 dicen que A-12 sigue abierto.** Quedó cerrado el 2026-12-24; no se reescriben, lo recoge la RDA-035.
6. **`pruebas.md`, sección 9** (2026-10-27), dice que «el precio lo fija el vendedor»; ITM-02 (2026-12-07) lo dejó solo al superusuario. Se actualiza al ejecutar.
7. **AUD-05-005 y la propuesta original hablan de un campo «deshabilitado».** Con D4 A es `readonly`.
8. **El usuario de pruebas es común:** sin un superusuario temporal, los flujos F2 a F7 los hace el desarrollador (consulta previa).
9. **`auditoria-tecnica.md` todavía dice «sin decidir»** sobre la 08-10. No se editó en la redacción; se anota al ejecutar.

## Preguntas para el dueño

`PENDIENTE_CLIENTE`. No bloquean: si no hay respuesta, rige la recomendación.

1. ¿Alguna vez incluyes algo **gratis** dentro de un pedido, anotado con precio $0? (D7)
2. Si subes un precio de la lista y después abres un pedido anotado antes, ¿quieres que igual te avise que ese precio está por debajo de la lista de hoy? (D6)
3. Hasta que llegue la nueva pantalla para cotizar, ¿quieres el aviso también en las cotizaciones, o solo en los pedidos? (D5)
4. Cuando abras el candado, ¿prefieres que quede abierto mientras armas ese pedido, o que se cierre después de cada producto? (D3)
5. Si algo vale $10.000 en la lista y lo cobras a $8.500 justos, ¿quieres el aviso? La propuesta es avisar desde $8.499 hacia abajo. (D11)

## Textos propuestos para documentos protegidos

Los edita el desarrollador, al ejecutar. **Aplicado en `8f498f5` (2026-12-24).**

| Archivo y sección | Hoy | Propuesto | Por qué; si no se hace |
| :---------------- | :-- | :-------- | :--------------------- |
| `DESIGN.md`, 2.2 | No hay color de advertencia | Fila nueva: «Advertencia \| `amber-800` `#92400E` (claro); `amber-300` `#FCD34D` (oscuro) \| Avisos que informan y no bloquean, siempre con ícono y texto» | Cada pantalla elegiría su amarillo |
| `DESIGN.md`, 2.3 | Sin esas combinaciones | «`#92400E` sobre blanco \| 7,09:1 \| AA» y «`#FCD34D` sobre `card-dark` \| 12,43:1 \| AAA» | El contraste queda sin registrar |
| `DESIGN.md`, 5 | Sin campo cerrado | Fila nueva: «Precio con candado \| Solo lectura, con una casilla "Editar el precio" que lo abre; el estado se explica con texto, no solo con color» | La Épica 15 podría quitarlo sin saber |

## Resultado de la ejecución

**2026-12-24.** Detalle y cifras en la [bitácora](../../99_bitacora/epica-08-frontend/bitacora-08-10-ejecucion.md).

**Contradicciones, resueltas como indicó el desarrollador [dicho]:** (1) en cotizaciones no hay aviso, y el candado y el arreglo del 0 sí; (2) restringir solo en la interfaz queda como excepción temporal en la RDA-035, con su pendiente en la [Épica 09](../epica-09-usuarios-roles/definicion-epica-09.md); (5) A-12 lo registra la RDA-035, sin reescribir la RDA-031 ni la 10-03; (6) y (9) se anotaron en `pruebas.md` y en la auditoría; (7) es `readonly`. **A-01:** el ítem de $0 es legítimo; sigue abierto el precio negativo. La 1 de «Contradicciones» (neto en cotizaciones) sigue igual: es de la Épica 14.

**Agregado al implementar, fuera de D1 a D11** (~~para que lo revises~~ **(2026-12-24, desarrollador, dicho)** aceptados los tres de comportamiento: la fila vaciada, el borde segmentado y el texto del usuario común):

| Qué | Por qué |
| :-- | :------ |
| Vaciar el precio de una fila la devuelve a su precio; antes quedaba en $0 | Si no, entraba un ítem gratis sin que nadie escribiera el 0 |
| El campo cerrado lleva además **borde segmentado** | Una señal que no depende del color, sobre todo en oscuro |
| El usuario común que intenta agregar un producto sin precio lee «Solo un administrador puede agregarlo» | «Escribe el precio» no le sirve: no puede |
| El aviso de la fila no se parte: la columna se ensancha | En el navegador salía en cinco líneas |
| G53 exige el candado en la fila | La primera versión no se enteraba si se quitaba |

## Datos requeridos del cliente

~~Las cinco preguntas anteriores.~~ Respondidas el 2026-12-24.

## Avisos para las siguientes

- **08-09:** `index.js` crece un poco; el número de peticiones no cambia.
- **09-01:** validar precio y total del operador en el servidor, con la misma base de precio de la pantalla; cambiar C2; decidir qué pasa si el operador elige un producto sin precio.
- **10-03:** comparte `initProductManager()`: conservar el candado en las dos pantallas y el aviso en pedidos; su descuento global puede hacer aparecer el aviso al editar el pedido convertido.
- **Épica 14:** cuando las cotizaciones carguen neto (ITM-04), el candado sigue la base de la opción; «reabrir» con precio actual hará que el pedido nuevo nazca sin avisos.
- **15-09:** conservar la casilla, el campo cerrado y el aviso.
