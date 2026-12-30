# Bitácora 15-10 · Revisión final, limpieza y medición · Etapa A: medir e inventariar

- **Fecha:** 2026-12-29
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** etapa A entregada para revisión; la iteración queda `En curso`
- **Commit base:** `8d8e513`, con `main` limpio al empezar y antes de escribir los documentos.

## Resumen

Solo se midió y se inventarió: no cambió código, plantillas, estilos, pruebas ni `DESIGN.md`, no se borró nada y no se compiló el CSS. En las 24 pantallas quedan **3 textos bajo el contraste mínimo por modo** (todos en «Convertir» con abono 0), **ninguno bajo 12 px** y **ningún control de ícono sin nombre**. Las propuestas para la etapa B están al final; ninguna está hecha.

Marcas: **[medido]** salió de una ejecución o de una búsqueda de este tramo; **[inferido]** es una conclusión, un cálculo o una lectura de capturas; **[dicho]** lo informó el desarrollador.

Decisiones del desarrollador para este tramo [dicho]: hacer la 15-10 **antes** de la iteración del descuadre de montos, que sigue pendiente; autorizar el método de `pruebas.md` 11.9 (superusuario temporal y respaldo ficticio, sin respaldar ni restaurar).

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| Este archivo | Nuevo |
| `iteracion-15-10-revision-final.md` | `En curso`, en tres etapas |
| `definicion-epica-15.md` | Estado de la 15-10 y nota |
| `registro-pendientes.md` | Resumen, historial y orden decidido |

## Paso 0: «Qué hay hoy» contra el código actual

| Afirmación de la iteración (leída en `e20300c`) | Hoy (`8d8e513`) |
| :--- | :--- |
| Conviven tokens antiguos y nuevos | Se confirma [medido]: `primary`, `background-light`, `background-dark`, `card-dark` y `border-dark` siguen en uso |
| Puede haber clases, parciales, íconos o reglas sin uso | Hay clases y reglas sin uso; parciales e íconos, no (ver «Inventario») |
| Línea base: 1.388 textos; 234 y 179 bajo contraste; 147 bajo 12 px; 169 botones | Coincide con la Auditoría 06 [medido] |
| Tarea 11: causa del recorte «probable, sin probar»; sobre 16:10 | Probada [medido]. El límite está cerca de **4:3**, no de 16:10 [inferido] |

## Método

- Servidor `runserver` en `127.0.0.1:8001` con `manzagrafica_e2e` (datos inventados), navegador Edge de Playwright MCP, usuario de pruebas y un superusuario temporal. Los ajustes temporales, fuera del repositorio, solo cambian `BASE_DIR` para mostrar un respaldo ficticio en las pantallas de la base de datos.
- Datos: siembra normal (`scripts/diagnostico/sembrar_base_e2e.py`: 872 clientes, 55 productos, 58 pedidos, 35 pagos, 4 sin fecha) más 5 cotizaciones inventadas, una por estado. Para comparar el Trabajo Semanal con la 08-09 se sembró además con `SIN_FECHA=0` (54 pedidos, 33 pagos).
- Contraste, tamaños y nombres: 24 pantallas a 1440 × 900, en claro y oscuro (48 cargas). Acceso sin sesión; el resto, con el superusuario.
- **No es idéntico al método de la línea base**, cuyo script no quedó guardado. Se reconstruyó y es más estricto: compone la opacidad de cada antecesor y mide además los valores de los campos y los textos de ejemplo. Umbral 4,5:1 (3:1 desde 24 px, o desde 18,66 px en negrita).
- 360 px: 360 × 800, en claro. Desborde = `scrollWidth` mayor que `clientWidth`, más búsqueda de contenedores con desplazamiento propio.
- Peso: el de la 08-09 (1 KB = 1.000 bytes), **una sola carga por vista**.

## 1 y 2 · Contraste, 12 px y nombres accesibles

### Antes y hoy, por modo [medido]

| Medida (24 pantallas) | 06 oscuro | 06 claro | Hoy oscuro | Hoy claro |
| :--- | ---: | ---: | ---: | ---: |
| Textos medidos | 1.388 | 1.388 | 1.683 | 1.683 |
| Bajo el contraste mínimo | 179 | 234 | **3** | **3** |
| Bajo 12 px | 147 | 147 | **0** | **0** |
| Controles de solo ícono sin nombre propio | 169 | 169 | **0** | **0** |
| Controles de menos de 24 px | 64 | 64 | 27 | 27 |

Los 3 textos son 0,18 % del total (antes, 12,9 % y 16,9 %) [inferido]. «Textos medidos» incluye los valores de los campos, así que el total no es comparable uno a uno.

### Los 3 textos que fallan: «Convertir», abono 0 [medido]

Causa: `cotizacion_convertir.html:84` atenúa todo el bloque con `opacity-50`.

| Texto | Tamaño | Claro | Oscuro |
| :--- | ---: | ---: | ---: |
| Etiqueta «Método de Pago» | 14 px | 2,29:1 | 3,91:1 |
| Ayuda «Se habilita al ingresar un monto.» | 12 px | 2,29:1 | 2,69:1 |
| Valor de la lista (deshabilitada) | 14 px | 1,84:1 | 3,14:1 |

La norma exime a los controles inactivos [inferido], pero el criterio de la iteración nombra este caso. Con abono 1000 el bloque queda sin atenuar y pasa (medido en oscuro; en claro, inferido).

### Un caso fuera de las 24: «Crear pedido» con cliente elegido [medido]

Mismo patrón (`pedido_form.html:434`). En claro, la etiqueta «Método de Pago» da **3,41:1** y la lista deshabilitada 2,15:1; en oscuro solo falla la lista (3,14:1). El formulario vacío, que es lo que cuenta en las 24, no lo muestra.

### Formularios de la 15-09 [medido, claro y oscuro]

| Formulario y estado | Textos | Bajo contraste | Bajo 12 px |
| :--- | ---: | :--- | ---: |
| Editar pedido; pago; cliente (editar); producto (editar); cotización (editar); «Restaurar BD» | en la tabla por pantalla | 0 | 0 |
| Reabrir | 29 | 0 | 0 |
| Cliente, nuevo | 31 y 4 de ejemplo | 0 | 0 |
| Producto, nuevo | 39 y 2 de ejemplo | 0 | 0 |
| Cotización, nueva sin cliente | 33 | 0 | 0 |
| Cotización, nueva con cliente | 65 y 2 de ejemplo | 0 | 0 |
| Pedido, con el alta rápida de cliente | 44 y 4 de ejemplo | 0 | 0 |
| Pedido, con cliente y alta rápida de producto | 78 y 4 de ejemplo | claro 2, oscuro 1 (arriba) | 0 |
| Convertir, abono 0 | 40 | 3 por modo (arriba) | 0 |

### Detalle por pantalla [medido; cifras de claro]

Contraste bajo: 0 en todas salvo Convertir (3). Bajo 12 px y botones sin nombre: 0 en todas. Desborde a 360 px: ninguno.

| Pantalla | Textos | Botones de ícono con nombre | Controles < 24 px |
| :--- | ---: | ---: | ---: |
| Acceso | 9 | 0 | 0 |
| Panel | 54 | 1 | 1 |
| Trabajo Semanal | 328 | 35 | 1 |
| Estadísticas BD | 84 | 1 | 1 |
| Respaldar BD | 56 | 1 | 1 |
| Restaurar BD | 38 | 1 | 1 |
| Pedidos, listado | 87 | 33 | 1 |
| Pedido, detalle | 85 | 5 | 1 |
| Pedido, crear | 38 | 1 | 1 |
| Pedido, editar | 89 | 8 | 3 |
| Pedido, eliminar | 32 | 1 | 1 |
| Estadísticas de pedidos | 31 | 1 | 1 |
| Estadísticas de pagos | 62 | 1 | 1 |
| Pagos, listado | 110 | 31 | 1 |
| Pago, detalle | 47 | 1 | 1 |
| Pago, formulario | 40 | 1 | 1 |
| Clientes, listado | 95 | 22 | 1 |
| Cliente, formulario | 34 | 1 | 1 |
| Productos, listado | 101 | 32 | 1 |
| Producto, formulario | 41 | 6 | 1 |
| Cotizaciones, listado | 57 | 14 | 1 |
| Cotización, detalle | 47 | 1 | 1 |
| Cotización, editar | 78 | 8 | 3 |
| Cotización, convertir | 40 | 1 | 1 |
| **Total** | **1.683** | **207** | **27** |

- **Controles bajo 24 px:** el enlace «FELIPE CUEVAS» del pie (107 × 15, enlace dentro de una línea, que la norma exceptúa [inferido]) y, en Editar pedido y Editar cotización, la «×» de Select2 (11 × 26) y la casilla `#casilla-editar-precio` (20 × 20).
- **Nombre repetido:** «Quitar ítem» aparece dos veces en Editar pedido y en Editar cotización, una por ítem (resto de AUD-06-004).

## 3 · Desplazamiento horizontal a 360 px [medido]

Ninguno en las 24 pantallas, ni en Reabrir ni en el detalle de producto. La línea base tenía desborde en las 5 que revisó. Acceso: `scrollWidth` 360.

## 4 · Peso y peticiones [medido, una carga por vista]

| Vista | 08-09 | Hoy | Diferencia [inferido] |
| :--- | ---: | ---: | ---: |
| Acceso | 222,3 KB · 8 | 432,5 KB · 9 | +94,6 % |
| V1 · detalle de pedido | 292,2 KB · 7 | 285,1 KB · 7 | −2,4 % |
| V2 · listado de pedidos | 318,2 KB · 7 | 316,9 KB · 7 | −0,4 % |
| V3 · Trabajo Semanal, siembra normal | 346,3 KB · 7 | 394,1 KB · 7 | **+13,8 %** |
| V3 · Trabajo Semanal, mismo volumen (`SIN_FECHA=0`) | 346,3 KB · 7 | 378,2 KB · 7 | +9,2 % |

- **V3:** la siembra de hoy trae 4 pedidos sin fecha que la comparación de la 08-09 no tenía. Con el mismo volumen queda dentro del 10 %, con poco margen. El HTML pasó de 133.817 a 163.623 bytes; lleva 84 íconos SVG en línea (48.242 bytes).
- **Acceso:** `acceso-marca.svg` (208.407 bytes transferidos) llegó en la 15-03. Sin la imagen serían 224,1 KB (+0,8 %) [inferido]. El criterio de peso nombra las tres vistas, no el acceso. En producción la imagen llega comprimida: la 15-03 midió 34,6 kB transferidos de 208 kB ([producción de la 15-03](bitacora-15-03-produccion.md)); hoy no se midió producción.
- Recursos (bytes): `tailwind.css` 81.296; `index.js` 54.901; `inter` 48.368; `index.css` 14.182; `bebas` 13.768; `acceso.js` 1.279; `favicon.svg` 259; `acceso-marca.svg` 208.107. Todas las peticiones fueron a `127.0.0.1:8001`.
- **Cifras provisionales:** el resumidor no se pudo ejecutar (ver «Lo que no se pudo medir»).

## 5 · Teclado, zoom y movimiento

### Orden bajo 768 px

Análisis por posición a 360 px (orden del DOM contra posición en pantalla), en los formularios y el panel [medido]. Sin `tabindex` positivos; un solo `h1` y `<main>` presente.

| Pantalla | Salto hacia arriba |
| :--- | :--- |
| Editar cliente, pago, convertir | «Cancelar» → botón principal (−56 a −64 px) |
| Reabrir | «Cancelar» → «Sí, Reabrir» (−60 px) |
| Editar pedido | precio → «Quitar ítem» (−107 px, dos veces); «Cancelar» → «Guardar» (−56 px) |
| Editar cotización | igual que Editar pedido, con «Actualizar» |
| Panel | «Estadísticas de Pagos» → «Trabajo Semanal» (−56 px; `dashboard.html:13`) |

- Causa: `flex-col-reverse` bajo 768 px, en 13 lugares: `restaurar_bd.html:60`, `cliente_form.html:37`, `cotizacion_convertir.html:104`, `cotizacion_form.html:103`, `:226` y `:349`, `pago_form.html:109`, `dashboard.html:13`, `pedido_duplicar.html:54`, `pedido_form.html:110`, `:236` y `:452`, `producto_form.html:83`. Dos pruebas exigen esas clases (`test_formulario_pedido_diseno.py:155`, `test_formularios_diseno.py:192`).
- Comprobación con la tecla Tab en Editar cliente: la sexta pulsación enfoca «Cancelar» (abajo) antes que «Guardar»; el contorno de foco se ve (2 px, `rgb(15,23,42)`) [medido].
- A 1280 px, el listado de pedidos tiene 13 puntos de tabulación antes de `<main>`, de 55; no hay enlace para saltar el menú, y sí regiones `nav` y `main` [medido].
- Ningún `outline-none` deja un control sin foco: la regla global `:focus-visible` de `frontend/entrada.css:139-142` lo dibuja con `!important` [inferido del CSS].

### Zoom 200 % a 1280 px [inferido: se emuló con una ventana de 640 × 400]

Panel, Trabajo Semanal, listado, detalle, editar pedido, estadísticas de pagos, listado de pagos, editar cotización, Estadísticas BD y listado de productos: `scrollWidth` 640, sin contenido recortado. Sin barras fijas en las tres primeras.

### `prefers-reduced-motion: reduce` [medido]

«Restaurar BD» (246 elementos) y «Editar pedido» (1.513): ninguna transición ni animación de más de 0,02 ms y `scroll-behavior: auto`. Lo hace la regla global de `frontend/entrada.css:149-159`.

## 6 · Coherencia [medido por búsqueda en plantillas, `static/js` y `forms.py`]

**No aparecen:** tonos `rose` ni `amber`; `animate-pulse`, `animate-bounce` ni `animate-ping`; familia antigua de íconos; «Sin Agendar»; «Completado» como texto visible (solo variables `completados`); manejadores `on…=`. `style=` y `<style>` solo en el PDF (la coincidencia de `_head.html:11` es un comentario).

| Hallazgo | Archivo y línea |
| :--- | :--- |
| Verde retirado | `cotizacion_form.html:233` y `pedido_form.html:243` (`bg-green-700`, guardar del alta rápida); `respaldar_bd.html:41`; `static/js/index.js:699-700` (`bg-green-50`) |
| Otros tonos fuera de los tokens | `respaldar_bd.html:51` (morado) y `:61` (naranjo); `pedido_duplicar.html:11-59` (azul); `yellow-50/100/700/900` en `cotizacion_convertir.html:16`, `cotizacion_form.html:71,129,161`, `pedido_form.html:78,139,171`, `restaurar_bd.html:114`, `pedido_detail.html:239-240` |
| Grises `slate` y `neutral` | 82 coincidencias en 14 archivos; los mayores, `cotizacion_convertir.html` (18), `respaldar_bd.html` (12) y `restaurar_bd.html` (9) |
| «Respaldar BD», contadores sin rediseñar | `respaldar_bd.html:26-66` (mayúsculas, `font-black`, `card-dark`, colores sueltos). La 15-08 le cambió la tabla |
| Tamaños fijos | `estadisticas_bd.html:27` (`text-[40px]`, un ícono); `_nav.html:134` (`text-[13px]`); `_zona_pedidos.html:32` (`text-[0.9375rem]`). Ninguno bajo 12 px |
| Aviso del navegador `alert()` | `static/js/index.js:939`, `:994` (muestra el JSON del error) y `:999` |
| Etiquetas de pago | «Pagado» (`pedido_detail.html:166-168`), «Pagado Totalmente» (`pago_detail.html:98`), «% Pagados Totalmente» (`estadisticas_pagos.html:116`), «Pagado Total» en el modelo (`models/pedidos.py:36`) |
| Saldo pendiente | urgente, o crítico si es negativo (`pedido_detail.html:176`); urgente (`pago_detail.html:96`); crítico (`pedido_form.html:394`) |
| Mayúsculas de título | `producto_detail.html:66` («Zona de Riesgo»); `producto_confirm_delete.html:33` («Acción Denegada»); `pedido_detail.html:246` («Confirmar Acción») |
| Título de pestaña | `producto_detail.html:4` sin «- Manza Gráfica»; `login.html:7` dice «Login» |
| Montos con espacio («$6 000») en el detalle de producto | ya registrado como AUD-05-015 |

El RUT repetido (CLI-01) no es de coherencia visual: `logica-de-negocio.md` lo asigna a la Épica 10 (RDA-023).

## 7 · Inventario de lo sin uso (no se borró nada)

### Sin uso [medido por búsqueda]

| Qué | Dónde | Búsqueda que lo prueba |
| :--- | :--- | :--- |
| `modal-confirmacion` y `initDetailModals` | `pedido_detail.html:229-270`; `index.js:63-65` y `450-495` | `data-confirm` en `templates/` y `pedidos/templates/`: 0 resultados. El script solo abre la ventana desde `[data-confirm="true"]`. `pedidos/tests`: 0 referencias |
| `animate-fade-in-up` y `animate-fade-in` | `restaurar_bd.html:108`, `estadisticas_pagos.html:7`, `estadisticas_pedidos.html:7` y `:79` | `animate-fade` en `static/css/`: 0 resultados (ni `index.css` ni `tailwind.css`); `tailwind.config.js` no define animaciones |
| Reglas `.card` (impresión) | `index.css:321-331` | ningún `class="card"` en plantillas ni scripts |
| `.no-print`, `.print\:border-black`, `.print\:text-black`, `.print\:bg-white` | `index.css:332-343` | `no-print` y `print:(border\|text\|bg)`: 0 usos. `.print\:hidden`, en la misma regla, **sí** se usa |
| `.chart-grid` | `index.css:414-425` | `chart-grid` en plantillas y scripts: 0 resultados |
| `#id_valor_total` | `index.css:164` | `cotizacion_form.html:305-307` dibuja ese campo con `id="id_valor_venta"` |
| `.rotate-180` | `index.css:402-404` | redundante: `tailwind.css` la define y se carga después [inferido] |

### En uso: no se puede retirar todavía

- **Tokens antiguos.** `card-dark`: `respaldar_bd.html:27,37,47,57`, `cotizacion_convertir.html:10`, `pedido_duplicar.html:11`. `background-light` y `background-dark`: `base.html:12,17`. `border-dark`: `base.html:24`. `primary`: en muchas plantillas. Las pruebas exigen los cuatro primeros en la configuración (`test_parciales.py:159`, `test_plantillas_y_estaticos.py:535-547`).
- **Parciales:** los 18 se usan; `_encabezado_pagina.html`, por la etiqueta `{% encabezado_pagina %}` y no por `include`.
- **Íconos:** los 112 SVG de `static/icons/` tienen mención en plantillas, scripts o Python (`grep` de los nombres en `templates`, `pedidos` sin `tests` ni `migrations`, y `static/js`). De los dudosos se revisó además la línea donde se usan.

## 8 · Acceso: título e imagen

### Título

«Login - Manza Gráfica» (`templates/registration/login.html:7`). Propuesta: **«Iniciar sesión - Manza Gráfica»**. `pedidos/tests/test_parciales.py:168` exige el actual y cambia primero.

### Recorte de la imagen [medido]

| Ventana | Zona de la imagen | Ajuste | Recorte del ancho |
| :--- | :--- | :--- | ---: |
| 1961 × 1608 | 1177 × 1608 | `cover`, centrado | 24 % (12 % por lado) |
| 1024 × 768 | 614 × 768 | `cover`, centrado | 17 % |
| 360 × 800 | 360 × 304 | banda superior | sin desborde de página |

- A 1961 × 1608 se cortan la «M», la última «A» de «MANZA» y la de «GRÁFICA»; a 1024 × 768 las letras tocan el borde y la última «A» de «MANZA» queda apenas cortada [inferido de las capturas].
- Causa: la imagen es 864 × 900 (0,96) y, desde 1.024 px, ocupa el 60 % del ancho con todo el alto. Cuando la zona es más angosta que la imagen, `object-cover` recorta los lados. Las letras ocupan cerca del 83 % del ancho del dibujo, así que caben completas desde una ventana de proporción 4:3 aproximadamente [inferido].

| Opción (sin tocar el SVG) | Efecto | Riesgo |
| :--- | :--- | :--- |
| A. `object-contain` sobre `bg-marca` | Nunca recorta; en ventanas altas quedan franjas amarillas arriba y abajo (191 px cada una a 1961 × 1608 [inferido]) | La unión entre la franja y el dibujo podría notarse |
| **B. `object-contain` solo cuando la ventana es más alta que 7:5** (recomendada) | Igual que hoy en pantallas apaisadas; franjas solo donde hoy se corta | El de A, acotado |
| C. Ensanchar la columna de la imagen según el alto | Sin franjas, pero el formulario se angosta y en ventanas muy altas vuelve a cortar | Medio |
| D. Aceptar el recorte por escrito | Sin cambios | El criterio lo permite |

## Comandos

```bash
git status --short
DATABASE_URL= DB_NAME=manzagrafica_e2e python scripts/diagnostico/sembrar_base_e2e.py   # y una vez con SIN_FECHA=0
DATABASE_URL= DB_NAME=manzagrafica_e2e python manage.py runserver 127.0.0.1:8001 --noreload   # con los ajustes temporales
curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8001/accounts/login/            # al final: 000
```

Además, fuera del repositorio: un guion que crea las 5 cotizaciones, crea el superusuario temporal y lo borra junto con las filas de `HistorialBD` del día, con guarda que exige `manzagrafica_e2e`.

**Cierre [medido]:** servidor detenido (`000`), superusuario borrado (quedan 0) y base inventada vuelta a sembrar (0 cotizaciones). Las cargas crudas y dos capturas quedan en `.playwright-mcp/15-10/`, ignorada por git.

### Script de contraste, tamaños y nombres

Se ejecutó con `browser_evaluate`, solo lectura. Esta es la versión de las primeras cinco cargas; las demás usaron una abreviada, con las mismas reglas, que decide la visibilidad por la caja del elemento y no por la del texto.

```js
()=>{
const P=c=>{const m=c&&c.match(/rgba?\(([^)]+)\)/);if(!m)return null;const p=m[1].split(/[ ,\/]+/).filter(Boolean).map(Number);return [p[0],p[1],p[2],p.length>3?p[3]:1]},
S=(t,b)=>{const a=t[3]+b[3]*(1-t[3]);return a?[0,1,2].map(i=>(t[i]*t[3]+b[i]*b[3]*(1-t[3]))/a).concat(a):[0,0,0,0]},
L=c=>{const f=v=>(v/=255)<=0.04045?v/12.92:((v+0.055)/1.055)**2.4;return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2])},
R=(a,b)=>{const x=L(a),y=L(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)},
H=c=>'#'+c.slice(0,3).map(v=>Math.round(v).toString(16).padStart(2,'0')).join(''),
W=[255,255,255,1],
F=e=>e.tagName.toLowerCase()+(e.id?'#'+e.id:'')+'.'+String(e.getAttribute('class')||'').split(/\s+/).filter(Boolean).slice(0,5).join('.'),
CS=getComputedStyle,
V=e=>e.checkVisibility({checkOpacity:true,checkVisibilityCSS:true}),
B=(e,r)=>{let a=r.left,b=r.top,c=r.right,d=r.bottom;for(let n=e;n&&n!==document.body&&n!==document.documentElement;n=n.parentElement){const s=CS(n);if(/hidden|clip/.test(s.overflow+s.overflowX+s.overflowY)){const q=n.getBoundingClientRect();a=Math.max(a,q.left);b=Math.max(b,q.top);c=Math.min(c,q.right);d=Math.min(d,q.bottom)}}return c-a>=2&&d-b>=2&&c+scrollX>0&&d+scrollY>0},
A=(m,k,d)=>{const g=m.get(k);g?g.n++:m.set(k,{...d,n:1})},
T=(m,x)=>[...m.values()].sort((a,b)=>b.n-a.n).slice(0,x),
N=()=>({n:0,bajo:0,bajoOpaco:0,m:new Map()});
const M=(e,col,px,peso,txt,C)=>{const fg=P(col);if(!fg)return;let t=fg.slice(),b=[0,0,0,0],solo=null;
for(let n=e;n;n=n.parentElement){const s=CS(n),bg=P(s.backgroundColor)||[0,0,0,0];if(!solo&&bg[3]===1)solo=bg;t=S(t,bg);b=S(b,bg);t[3]*=+s.opacity;b[3]*=+s.opacity}
t=S(t,W);b=S(b,W);solo=solo||W;const min=px>=24||(px>=18.66&&peso>=700)?3:4.5,r=R(t,b);C.n++;if(R(S(fg,solo),solo)<min)C.bajoOpaco++;
if(r<min){C.bajo++;A(C.m,F(e)+H(t)+H(b),{el:F(e),fg:H(t),bg:H(b),r:+r.toFixed(2),px,inact:!!e.closest(':disabled,[aria-disabled=true]'),ej:txt.slice(0,25)})}};
const tx=N(),ph=N(),cam=N(),g12=new Map();let p12=0,ph12=0;
const w=document.createTreeWalker(document.body,4);
for(let o;(o=w.nextNode());){const t=o.textContent.trim(),e=o.parentElement;if(!t||e.closest('script,style,noscript,option,svg,template')||!V(e))continue;const g=document.createRange();g.selectNodeContents(o);const r=g.getBoundingClientRect();if(!r.width||!r.height||!B(e,r))continue;const s=CS(e),px=parseFloat(s.fontSize);M(e,s.color,px,+s.fontWeight,t,tx);if(px<12){p12++;A(g12,F(e)+px,{el:F(e),px,ej:t.slice(0,25)})}}
document.querySelectorAll('input:not([type=hidden],[type=checkbox],[type=radio],[type=file],[type=submit]),textarea,select').forEach(e=>{const r=e.getBoundingClientRect();if(!V(e)||!r.width||!B(e,r))return;const s=CS(e),px=parseFloat(s.fontSize);
if(e.placeholder&&!e.value){const q=CS(e,'::placeholder'),c=P(q.color);if(c){c[3]*=+q.opacity;const x=parseFloat(q.fontSize)||px;M(e,'rgba('+c+')',x,+s.fontWeight,e.placeholder,ph);if(x<12)ph12++}}
else{const v=e.tagName==='SELECT'?(e.selectedOptions[0]||{}).text:e.value;if(v){M(e,s.color,px,+s.fontWeight,e.name||'campo',cam);if(px<12)ph12++}}});
const I=/^([a-z]+(_[a-z0-9]+)+|visibility|edit|delete|add|close|menu|search|print|check|download|upload|backup|home|call|logout|login|info|warning|error|refresh|save|payments|person|description|inventory|lock|chat|mail|remove|more_vert)$/;
let solo=0,ico=0,sin=0,ch=0;const sinL=[],icoL=[],nom=new Map(),gch=new Map();
const ctr=[...document.querySelectorAll('a[href],button,input:not([type=hidden]),select,textarea,[role=button],summary')].filter(e=>{const r=e.getBoundingClientRect();return V(e)&&r.width&&r.height&&B(e,r)});
ctr.forEach(e=>{const r=e.getBoundingClientRect();if(r.width<24||r.height<24){ch++;A(gch,F(e),{el:F(e),wh:Math.round(r.width)+'x'+Math.round(r.height),ej:(e.textContent.trim()||e.getAttribute('aria-label')||e.name||'').slice(0,20)})}
if(!e.matches('a,button,[role=button],summary'))return;const c=e.cloneNode(true);c.querySelectorAll('[aria-hidden=true]').forEach(x=>x.remove());
const lb=(e.getAttribute('aria-labelledby')||'').split(' ').map(i=>(document.getElementById(i)||{}).textContent||'').join(' ').trim();
const nm=(e.getAttribute('aria-label')||lb||c.textContent.trim()||e.title||(e.querySelector('img')||{}).alt||'').replace(/\s+/g,' ').trim();
c.querySelectorAll('svg,.sr-only').forEach(x=>x.remove());if(I.test(nm)){ico++;icoL.push(nm)}if(!nm){sin++;sinL.push(F(e))}
if(!c.textContent.trim()&&e.querySelector('svg,i')){solo++;nm&&nom.set(nm,(nom.get(nm)||0)+1)}});
const out=(C,x)=>({n:C.n,bajo:C.bajo,bajoOpaco:C.bajoOpaco,g:T(C.m,x)});
return JSON.stringify({t:document.title,w:innerWidth,o:document.documentElement.classList.contains('dark'),tx:out(tx,10),p12,g12:T(g12,5),ph:out(ph,5),cam:out(cam,5),ph12,ctl:{n:ctr.length,solo,ico,icoL:icoL.slice(0,5),sin,sinL:sinL.slice(0,5),rep:[...nom].filter(x=>x[1]>1),ch,gch:T(gch,4)},sw:document.documentElement.scrollWidth,cw:document.documentElement.clientWidth})}
```

## Lo que no se pudo medir

- **Resumidor de la medición:** `python scripts/diagnostico/resumir_medicion_navegador.py .playwright-mcp/15-10` fue **denegado** por las reglas de permisos (el comando nombra la carpeta de Playwright). No se intentó por otro camino. Lo puede ejecutar el desarrollador; hasta entonces, el peso es provisional.
- Estados al pasar el puntero, fondos con imagen y texto dentro de SVG.
- Contraste de: 404 y 500; confirmaciones de cliente, producto, pago y cotización (se midieron en la 15-09, etapa C); detalle de producto; ventanas abiertas, listas desplegadas y errores de validación.
- Recorrido completo con Tab por las 24 pantallas: hubo análisis por posición y una prueba real en Editar cliente. El contorno de foco en oscuro.
- Zoom real del navegador: se emuló.
- Lector de pantalla, Safari, Firefox y teléfono real: son del desarrollador (tareas 3 y 9).
- Suite de pruebas y `check`: no se ejecutaron, porque solo cambiaron documentos.

**Bloqueos de los hooks durante el tramo**, todos respetados: abrir el acceso sin `?next=`; dos búsquedas con un filtro que también abría `.env`; y el guion de inventario, rechazado como lector de `.env` o secretos (no lo abría). El inventario se hizo con las herramientas de búsqueda, limitadas a carpetas de código.

## Migraciones

- Ninguna.

## Criterios de aceptación: cómo están hoy

No se marca ninguno: se marcan al medirlos después de la etapa B.

| Criterio | Hoy |
| :--- | :--- |
| Contraste y 12 px en las 24 | 12 px cumple; contraste, 3 por modo |
| Formularios de la 15-09 | No cumple: «Convertir», y «Crear pedido» con cliente elegido |
| Botones con nombre de ícono | Cumple |
| Sin desplazamiento a 360 px | Cumple |
| Peso de las tres vistas | Cumple con el mismo volumen (+9,2 % en V3); con la siembra normal, +13,8 % |
| AUD-06 | 001, 003 y 004 ya resueltos; 005 sin casos en local; 002 abierto |
| Título del acceso; imagen | No cumplen |
| Recorridos del desarrollador, navegadores, teléfono y lector de pantalla | Pendientes |

## Correcciones propuestas para la etapa B

Ninguna está hecha. Todo cambio de plantillas o de `static/js` exige compilar el CSS, que lo hace el desarrollador.

### Ajustes menores

| # | Hallazgo | Pantalla | Cambio | Archivos | Riesgo | Recomendación |
| :- | :--- | :--- | :--- | :--- | :--- | :--- |
| M1 | Contraste con abono 0 | Convertir, Crear pedido | Quitar la atenuación `opacity-50`; la lista sigue deshabilitada, con su ayuda | `cotizacion_convertir.html:84`, `pedido_form.html:434`, `index.js` (líneas 432, 437, 1124 y 1131) | Bajo; medir después la lista deshabilitada | Hacer |
| M2 | Título en inglés | Acceso | «Iniciar sesión - Manza Gráfica» | `login.html:7`, `test_parciales.py:168` | Bajo | Hacer |
| M3 | Imagen recortada | Acceso | Opción B | `login.html:17` o `frontend/entrada.css` | Bajo; franjas amarillas | Hacer |
| M4 | Orden de teclado | Formularios y panel, bajo 768 px | Quitar la inversión: en el teléfono el botón principal pasa abajo | 13 lugares; 2 pruebas | Bajo; cambia lo que se ve en el teléfono | Decide el desarrollador; se sugiere hacerlo |
| M5 | Etiquetas de pago | Detalle de pedido y de pago, editar pedido, estadísticas | «Pagado» y «Saldo pendiente», con el mismo color. No tocar las opciones del modelo (sería migración) | `pago_detail.html`, `pedido_form.html`, `estadisticas_pagos.html` | Bajo | Hacer |
| M6 | Verde retirado | Alta rápida, Respaldar BD, destello de precio | Pasar a los tokens | `cotizacion_form.html:233`, `pedido_form.html:243`, `respaldar_bd.html:41`, `index.js:699-700` | Bajo | Hacer: lo exige la tarea 5 |
| M7 | Clases sin efecto (propuesta de la 15-09) | Restaurar BD y estadísticas | Quitar `animate-fade-in*` | 4 lugares | Ninguno visible | Hacer |
| M8 | **15-09 (1):** títulos de confirmaciones y aviso | Confirmaciones, Reabrir, Convertir, aviso | Bebas y tipo oración | `*_confirm_delete.html`, `pedido_duplicar.html:20`, `cotizacion_convertir.html:19`, `base.html:48` | Bajo; puede haber pruebas con el texto | Hacer |
| M9 | **15-09 (2):** «Entendido» en color de peligro | Aviso del sistema | Botón sin rojo | `base.html:63` | Bajo | Hacer |
| M10 | **15-09 (3):** alta rápida con `alert()` del navegador | Crear y editar pedido y cotización | Usar el aviso del sistema, sin mostrar el JSON | `index.js:939,994,999` | Medio (JavaScript) | Hacer |
| M11 | **15-09 (4):** `modal-confirmacion` sin uso | Detalle de pedido | Quitar HTML y script | `pedido_detail.html:229-270`, `index.js:63-65,450-495` | Bajo | Hacer |
| M12 | Reglas sin uso | — | Quitar las del inventario, conservando `.print\:hidden` | `index.css` | Bajo; revisar la impresión de los dos detalles | Hacer |
| M13 | Detalles de texto | Detalle de producto, confirmación de producto | Título de pestaña con «- Manza Gráfica»; «Zona de riesgo», «Acción denegada» | `producto_detail.html:4,66`, `producto_confirm_delete.html:33` | Bajo | Hacer |
| M14 | Controles pequeños | Editar pedido y cotización | «×» de Select2 y casilla de 24 px | `index.css` | Bajo | Hacer |
| M15 | «Quitar ítem» repetido y fuera de orden | Editar pedido y cotización | Numerar el nombre y subir el botón en el DOM | `pedido_form.html`, `cotizacion_form.html`, `index.js` | Medio (filas que se clonan) | Hacer si M4 se acepta |
| M16 | Que no vuelva | — | Prueba de coherencia que pide la iteración | `pedidos/tests/` | Bajo | Hacer |

### Cambios mayores

| # | Hallazgo | Pantalla | Cambio | Archivos | Riesgo | Recomendación |
| :- | :--- | :--- | :--- | :--- | :--- | :--- |
| G1 | Contadores sin rediseñar | Respaldar BD | Tarjetas con tokens, sin rediseñar la disposición | `respaldar_bd.html:26-66` | Medio; se revisa con superusuario | Hacer: sin esto no sale `card-dark` |
| G2 | Tokens antiguos | Todas (vía `base.html`) | Migrar sus usos y retirarlos de la configuración | `base.html`, `respaldar_bd.html`, `cotizacion_convertir.html`, `pedido_duplicar.html`, `tailwind.config.js` (requiere consulta), 2 pruebas | Medio | Hacer después de G1; `primary` se queda |
| G3 | Grises, azules y amarillos sueltos | Reabrir, Convertir, Restaurar BD y otras | Pasar a tokens | Unas 14 plantillas y scripts | Medio; cambia el aspecto | Anotar como propuesta: ningún criterio lo exige |
| G4 | Peso | Trabajo Semanal y acceso | Ninguno. Aceptar V3 con el mismo volumen; el acceso queda documentado | — | Poco margen en V3 | No cambiar |
| G5 | La imagen queda en disco al eliminar un pedido | Eliminar pedido | Borrar el archivo al confirmar la transacción | `views/pedidos.py:179` | Alto: es irreversible y el respaldo SQL no incluye archivos [inferido] | Sacar de la 15-10; iteración en la Épica 14 |
| G6 | RUT repetido (CLI-01) | Cliente | Aviso | — | Regla de negocio | Mover a la Épica 10 (RDA-023) |
| G7 | Sin enlace para saltar el menú | Todas | Agregarlo | `base.html` | Bajo | Opcional; las regiones ya lo permiten [inferido] |

**`DESIGN.md`** (lo edita el desarrollador; la propuesta completa va en la etapa C): la línea 41 aún dice que dos pantallas usan `amber`; la 79 conserva los nombres antiguos «hasta la 15-10»; la 157 dice que hay cuatro paginaciones y hoy los cinco listados usan `_paginacion.html`; la 198 tiene un `PENDIENTE_DESARROLLADOR` (formatos de imagen).

## Decisiones tomadas

- Ninguna de diseño ni de código. Orden de las iteraciones: ver «Resumen» [dicho].
- Reparto en etapas: A, medir e inventariar (esta); B, correcciones aprobadas; C, medición final, documentos, despliegue y pruebas del desarrollador. El contenido de B y C lo confirma el desarrollador.

## Pendientes y riesgos

- El desarrollador elige qué filas de las dos tablas entran en la etapa B, y decide M3, M4, G1 y G2.
- Peso provisional hasta pasar el resumidor.
- El descuadre de montos sigue pendiente, sin redactar.

## Commit sugerido

`Épica 15 - Iteración 15-10: etapa A, mide contraste, 360 px, peso y teclado, inventaria lo sin uso y propone correcciones; solo documentos.`
