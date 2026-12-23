# Iteración 08-06 · Tipografías e íconos autoalojados

- **Estado:** **Terminada (2026-12-23)**: la parte B se desplegó como `v8.7-iconos-svg` sobre `7a8c45d` y el día 0 fue conforme ([evidencia](evidencia-08-frontend/evidencia-08-06.md), [bitácora](../../99_bitacora/epica-08-frontend/bitacora-08-06b-ejecucion.md)). Sin verificar: Safari, Firefox y un lector de pantalla real. ~~En revisión (parte B): hecha en local; faltaban mirar con datos reales, el commit, el despliegue y su día 0.~~ ~~En curso (parte B).~~ **Parte B aprobada el 2026-12-23 [dicho]:** D4 a D10 y D12 = A, íconos de contorno (`-outline`) y consulta previa para crear `static/icons/` y `pedidos/templatetags/`. ~~En curso (parte A desplegada y verificada; parte B pendiente).~~ La parte A se desplegó el 2026-12-23 como `v8.6-fuentes-locales` sobre `373f13b` ([evidencia](evidencia-08-frontend/evidencia-08-06.md), [bitácora](../../99_bitacora/epica-08-frontend/bitacora-08-06-ejecucion.md)). ~~En revisión (parte A): hecha en local; faltaban el commit, el despliegue y su día 0.~~ ~~En curso (parte A).~~ Inicio aprobado el 2026-12-23 [dicho], con D1 a D12 = A, S1 a S4 confirmados y la consulta previa para crear `static/fonts/` con los `woff2` y sus licencias. La parte B no se ha empezado. ~~Pendiente (redactada el 2026-12-23; solo documentos, sin implementar, instalar ni descargar nada).~~
- **Épica:** 08 · Frontend ([definición](definicion-epica-08.md), alcance 6). Es la **sexta** iteración de la épica; la 08-01 a la 08-05 están `Terminadas`.
- **Fase del plan:** subfase 5.5 (antes 05-05, parte de recursos; `plan-de-trabajo.md`, «Consolidación de recursos externos»).
- **Depende de:** 08-05 (`Terminada`, desplegada como `v8.5-contraste-amarillo`).
- **RDA relacionadas:** RDA-016 (sin SPA), RDA-032 (íconos Material Symbols Rounded), RDA-010 (Tailwind compilado), RDA-025 (Playwright), RDA-007 (etiqueta antes de desplegar).
- **Hallazgos:** aporta a **AUD-06-004** (controles de solo ícono sin nombre). No toca AUD-03-005 (08-07 y 08-08). AUD-01-010 ya está resuelto en la 08-05. Cierra la propuesta del `favicon.ico` (sección 4 del registro).
- **Clase de migración:** ninguna.
- **Respaldo previo al despliegue:** no (no cambia el esquema ni los datos).
- **La esperan:** 08-07, 08-08, 08-09 y la Épica 15.
- **Etiquetas propuestas** (con D1 = A): `v8.6-fuentes-locales` (retroceso `v8.5-contraste-amarillo`) y `v8.7-iconos-svg` (retroceso `v8.6-fuentes-locales`).
- **Base de las lecturas:** `main`, commit `b828c52`, árbol limpio ([bitácora de redacción](../../99_bitacora/epica-08-frontend/bitacora-08-06-redaccion.md)).

## Objetivo

Que ninguna pantalla pida tipografías ni íconos a Google: Inter y Bebas Neue se sirven desde `static/fonts/` sin cambiar cómo se ve el texto (parte A), y los íconos de la fuente Material Icons Round pasan a SVG propios de Material Symbols Rounded, con nombre accesible en cada control de solo ícono (parte B).

## Cómo se lee este documento

- **[verificado]:** leído en el código de `b828c52` o en un documento del repositorio.
- **[consola]:** salida de un comando o de un script de solo lectura, ejecutado el 2026-12-23 desde la carpeta temporal.
- **[derivado]:** cálculo sobre lo anterior. **[inferido]:** deducción no comprobada. **[dicho]:** lo afirmó el desarrollador.
- **No verificado:** no se comprobó. No se levantó ningún servidor, no se usó el navegador, no se corrió la suite y no se vio producción.

## Qué pasa hoy

### E1. De dónde salen las fuentes [verificado]

- `templates/partials/_head.html:13-18`: dos `preconnect`, la hoja `css2` de Bebas Neue e Inter (300, 400, 500, 600 y 700) y la hoja de Material Icons Round. Todo lo incluyen `base.html` y el acceso.
- `templates/registration/login.html:10-25`: un `<style>` propio que repite las reglas de `.material-icons-round`.
- Las familias se nombran en `static/css/index.css:5` y `:9` y en `tailwind.config.js` (`display` y `sans`).
- La política de contenido en observación ya pide `font-src 'self'` y `style-src 'self'` (`PedidosApp/settings.py:340-342`): autoalojar quita esas violaciones **sin cambiar la configuración** [inferido].

### E2. Familias y pesos realmente usados [consola]

Apariciones de clases en `templates/`, `pedidos/templates/`, `static/js/`, `forms.py` y `base_datos.py`:

| Peso o estilo | Clase | Apariciones | Qué pasa hoy |
| :------------ | :---- | ----------: | :----------- |
| 300 | `font-light` | **0** | Se declara en la URL de Google y nadie lo usa |
| 400 | (base) | — | Inter y Bebas Neue |
| 500 | `font-medium` | 103 | Inter 500 |
| 600 | `font-semibold` | 22 | Inter 600 |
| 700 | `font-bold`, `th`, `strong` | 400 (`font-bold`) | Inter 700 |
| 900 | `font-black` | 55 | Inter 900 **no se carga**: se dibuja con el 700 [inferido] |
| Cursiva | `italic` | 15 | No se carga Inter cursiva: la inclina el navegador [inferido] |

- **Bebas Neue** (solo 400): `.display-font` en `_nav.html`, `login.html` y `trabajo_semanal.html`, y `font-display` en `404.html` y `500.html`. Junto a `font-bold` (404, 500 y Trabajo Semanal) el navegador la engrosa solo [inferido]; debe seguir igual.
- `font-mono` usa la fuente del sistema.
- **El PDF no depende de estas fuentes:** `pdf/cotizacion_pdf.html` usa Helvetica, Arial y Courier New [verificado].
- **El admin tampoco:** no hay plantillas de admin propias y la hoja de Django 6.0.1 usa fuentes del sistema [verificado].

### E3. Peso de las fuentes hoy (línea base 08-01, local) [verificado]

| Archivo en `fonts.gstatic.com` | Bytes (KB de 1.000) |
| :----------------------------- | ------------------: |
| Bebas Neue (`/s/bebasneue/v16/…`) | 13,768 |
| Inter, **un solo archivo** para todos los pesos (`/s/inter/v21/…`) | 48,368 |
| Material Icons Round (`/s/materialiconsround/v109/…`) | 173,620 |
| **Total** | **235,8** |

Más 2 peticiones a `fonts.googleapis.com` (1,8 KB transferidos, 13,8 descomprimidos). Edge recibió archivos algo distintos (Bebas 8,596 e Inter 48,26).

### E4. Los `.woff2` que ya están en el repositorio [consola]

En `epica-15-diseno-visual/referencias/recursos/fuentes/`, con licencia OFL según sus metadatos. **Cómo se obtuvieron no está documentado (No verificado).**

| Archivo | Bytes | Tipo |
| :------ | ----: | :--- |
| `bebas-neue.woff2` | 13.768 (mismo tamaño que el de Google; contenido no comparado) | estático 400 |
| `inter-400`, `500`, `600` y `700.woff2` | 23.664, 24.272, 24.452 y 24.356 | estáticos, Inter 4.001, 230 glifos |

A todos les faltan `→`, `←` y `✓`; las plantillas no los usan [consola: solo aparecen en comentarios y pruebas]. Un nombre con letras de fuera del alfabeto latino básico se dibujaría con la fuente del sistema [inferido].

### E5. Cada uso de Material Icons [consola]

| Origen | Cantidad |
| :----- | -------: |
| Elementos con `material-icons-round` en plantillas | 258 (252 con el nombre escrito y 6 con variable) |
| Inserciones en `static/js/index.js` (líneas 168, 244, 341, 612, 676 y 859) | 6 (`list_alt`, `refresh`, `cancel`, `delete`, `refresh`, `autorenew`) |
| Nombres que llegan por `icono='…'` en `include` | 25 (16 en el menú y 9 en estados vacíos y confirmaciones) |
| Nombres que llegan desde Python (`pedidos/base_datos.py:297-305`) | 3 (`check_circle`, `warning`, `error`) |
| **Nombres distintos en total** | **114** |

- **Elegidos por condición:** `estadisticas_pedidos.html:57` (`check_circle`, `remove_circle_outline`, `error`) y `pedido_list.html:119`, `128`, `141` y `150` (`arrow_drop_up`, `arrow_drop_down`, `unfold_more`).
- **Por variable:** `_nav_item.html`, `_confirmacion_post.html`, `_estado_vacio.html` (tres) y `estadisticas_bd.html:27`.
- **Librerías:** Select2, Summernote y SweetAlert2 no usan Material Icons en el código del proyecto [verificado]; ningún `<script>` en línea de las plantillas lo inserta.

**Contra el [mapa de íconos](../epica-15-diseno-visual/mapa-de-iconos.md):**

- Los **114 nombres son exactamente los mismos**: ninguno sobra ni falta.
- **No falta ningún SVG.** Los 114 nombres usan 110 archivos distintos (hay cuatro pares que comparten archivo); los 110 están, pesan 60.317 bytes, usan `viewBox="0 0 24 24"` y `currentColor`, y ninguno trae `script`, `style`, `href` ni eventos.
- La carpeta tiene 124: los 14 restantes son los que agrega la Épica 15 y **no se copian** en esta iteración.
- Los **conteos de «usos»** del mapa no se reproducen exactamente (su método no está escrito; por ejemplo, da 0 a los elegidos por condición). No cambia el trabajo.

### E6. Accesibilidad [consola]

- Solo **28 de 258** elementos tienen `aria-hidden="true"` propio (1 de 6 en `index.js`): un lector de pantalla lee el resto como palabras en inglés.
- **26 controles de solo ícono, ninguno con `aria-label`:** 25 en plantillas y el botón de quitar ítem de `index.js:611`. Diecinueve tienen `title`; **siete no tienen ningún nombre** fuera del ícono: las dos flechas de `_paginacion.html`, los botones de búsqueda de clientes y productos, los enlaces «limpiar búsqueda» de pedidos y cotizaciones y el botón de `index.js`.
- AUD-06-004 cuenta 169 porque mide controles **dibujados** en 24 pantallas; aquí se cuentan lugares del código [inferido].
- **Un ícono informa por sí solo:** `producto_detail.html:84` (`info` con `title="Impuesto al Valor Agregado"`).
- **El orden de la lista de pedidos** se lee hoy solo por el nombre del ícono (`arrow_drop_up`, etc.): al ocultarlo, se pierde si no se agrega `aria-sort`.

### E7. Qué depende de la clase o del texto del ícono [verificado]

| Dónde | De qué depende |
| :---- | :------------- |
| `login.html:11-24` | La única regla CSS propia sobre `.material-icons-round` |
| `index.js:759` y `:796`; `index.css:293-300` | Las clases `chevron-icon` y `rotate-180` (deben seguir en el elemento) |
| Scripts de `login.html` y `pedido_form.html` | Los atributos `data-icono-normal` y `data-icono-procesando` |
| `index.js` `bloquearBoton` | Guarda y repone `innerHTML`: funciona igual con SVG [inferido] |
| `test_parciales.py:54-55`, `:182`, `:251-264`, `:328`, `:354` | Las dos URL de Google, `.material-icons-round {` en el acceso y el nombre del ícono como texto |
| `test_plantillas_y_estaticos.py:324-335` (G11) | Nombres de ícono en los contextos de los parciales |
| `test_pantalla_bd.py:457-467` | `>check_circle<`, `>warning<`, `>error<` |

No cambian `test_csp.py` ni `test_script_resumir_medicion.py` (usan las URL como datos) ni `test_sanitizacion_html.py` (busca marcas, no etiquetas).

### E8. Geometría: el riesgo principal de la parte B [derivado]

Hoy cada ícono es una caja `inline-block` de **ancho igual al tamaño de letra** y **alto igual a la altura de línea** (con `text-lg`, 18 × 28 px). Un `<svg>` suelto mediría 18 × 18, y además `preflight` de Tailwind vuelve `display:block` a los SVG: los botones se encogerían y los íconos dentro de una frase saltarían de línea. Se resuelve con D5. Que la hoja de Google tenga las mismas reglas que copia `login.html` es [inferido].

### E9. Estáticos en producción [verificado en documentos]

- Desde la `v8.4` hay `ManifestStaticFilesStorage`: una `url()` de CSS o un `{% static %}` que apunte a un archivo inexistente **detiene `collectstatic` o da error 500**. La guardia G22 ya corre `collectstatic` con manifiesto, así que lo vería en la suite.
- PythonAnywhere sirve `/static/` **sin `Cache-Control`, `Expires` ni `ETag`**, con `Last-Modified` (medido en `tailwind.css`, P5 de la 08-05). Para `.woff2`: **No verificado**.
- `staticfiles/` pesa 3,9M.

## Alcance

**Parte A · Tipografías y `favicon.ico`** (un despliegue):

1. Poner en `static/fonts/` Inter (400 a 700) y Bebas Neue (400) en `woff2`, con sus textos de licencia OFL.
2. Declarar `@font-face` en `index.css` y quitar la hoja `css2` de `_head.html`.
3. Resolver `/favicon.ico` (D11).
4. Comprobar que el texto se ve igual.

**Parte B · Íconos SVG** (otro despliegue, después del día 0 de A):

5. Copiar a `static/icons/` los 110 SVG necesarios, con la licencia Apache 2.0.
6. Crear la inserción (D4 y D5) y reemplazar los 258 elementos, las 6 inserciones de `index.js` y los nombres de `base_datos.py`.
7. Poner `aria-label` en los 26 controles y ocultar los íconos decorativos (D10).
8. Quitar la hoja de Material Icons, los `preconnect` y el `<style>` del acceso.

## Fuera de alcance

- Rediseño, tamaños nuevos, variantes rellenas, parcial de estado y nombres por fila («Editar cliente X»): Épica 15.
- Librerías desde CDN (08-07) y política estricta (08-08).
- Cambiar las fuentes del PDF o del admin.

## Quién hace qué

| Tarea | Quién |
| :---- | :---- |
| Aprobar el inicio, resolver D1 a D12 y dar la consulta previa | Desarrollador |
| **Descargar** lo que pidan D2 y las licencias (ver «Consulta previa») | **Desarrollador** |
| Pruebas, `index.css`, plantillas, `index.js`, etiqueta de plantilla, copia de los SVG y de los `woff2` ya versionados, documentación y bitácoras | Agente |
| `python scripts/compilar_css.py` (cambian las plantillas: G17 queda en rojo hasta compilar) | **Desarrollador** |
| Quitar orígenes de `.claude/mcp/playwright.config.json` | Desarrollador |
| Editar `AGENTS.md`, `DESIGN.md` y `README.md` | Desarrollador |
| Commit, etiqueta, despliegue y evidencia | Desarrollador |

## Consulta previa

**Ninguna dependencia nueva** (ni de `pip` ni de `pnpm`). Con las opciones recomendadas, el desarrollador descarga:

| Qué | De dónde | Licencia | Peso | Comprobación |
| :-- | :------- | :------- | ---: | :----------- |
| Inter variable, alfabeto latino | El mismo archivo que hoy sirve Google, medido en la 08-01: `https://fonts.gstatic.com/s/inter/v21/UcC73FwrK3iLTeHuS_nVMrMxCp50SjIa1ZL7.woff2` (disponibilidad hoy: **No verificado**) | SIL OFL 1.1 | 48.368 B | Tamaño exacto; el agente confirma con `fontTools` (ya instalado por WeasyPrint) que es variable y cubre 400 a 700 (hoy es [inferido]) |
| `OFL.txt` de Inter y de Bebas Neue | Repositorios `rsms/inter` y `dharmatype/Bebas-Neue` (los nombran los metadatos) | — | pocos KB | La OFL exige que el texto acompañe a la fuente |
| `LICENSE` de Material Symbols | Repositorio `google/material-design-icons` | Apache 2.0 | unos 11 KB [inferido] | — |

Bebas Neue y los SVG **no se descargan**: ya están en las referencias de la Épica 15 (los SVG vienen de `@iconify-json/material-symbols` 1.2.103, según el mapa).

Además requieren tu visto bueno: agregar archivos en `static/fonts/` y `static/icons/` y, si la quieres, la línea `*.woff2 binary` en `.gitattributes` (archivo de configuración).

## Decisiones

**Resueltas el 2026-12-23 [dicho]: D1 a D12 = A** (la recomendada en todas). ~~Ninguna está tomada.~~ La opción **A** de cada una es la recomendada.

### D1 · ¿Una o dos partes?

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** dos partes, dos despliegues (fuentes y `favicon`; después íconos) | La parte A se puede exigir idéntica; cada una se retrocede sola; «un despliegue, un propósito» | Dos días 0 |
| B: un solo despliegue `v8.6-tipografias-iconos` | Menos pasos | Mezcla «no debe cambiar» con «cambia a propósito»; retroceder un ícono devuelve Google |

### D2 · Archivo de Inter

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** Inter variable latino de 48,4 KB (descarga) | El mismo archivo de hoy: el texto no debería cambiar; **una** petición; la mitad del peso de B | Requiere descargar; difiere de los archivos de las referencias de la Épica 15 |
| B: los cuatro estáticos ya versionados (96,7 KB) | Sin descargas; son los de las referencias aprobadas | Hasta 4 peticiones y el doble de peso; las peticiones de «Nuevo pedido» no bajarían; el dibujo puede variar levemente [inferido] |
| C: publicación oficial de Inter y recorte propio con `fontTools` | Origen de primera mano | Trabajo de recorte y una versión distinta que comparar |

Bebas Neue: se copia la de las referencias en cualquiera de las tres.

### D3 · `font-display`, precarga y dónde va `@font-face`

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** `font-display: swap`, **sin** precarga, en `index.css` | Igual que hoy (`display=swap`); `index.css` no depende de compilar y el manifiesto reescribe sus `url()` | Un instante con la fuente del sistema en la primera visita |
| B: A más `<link rel="preload">` de Inter con `{% static %}` y `crossorigin` | La fuente llega antes | Un nombre mal escrito da error 500; si no coincide, se descarga dos veces |
| C: `font-display: optional` | Sin salto de texto | En una conexión lenta la primera pantalla queda sin Inter |

Se pasa a B solo si el destello se nota en el día 0.

### D4 · Cómo se insertan los SVG

Medido en el PC, con Django aislado y 75 íconos [consola]:

| Opción | Render | HTML añadido (sin comprimir / gzip) | Pros | Contras |
| :----- | -----: | :---------------------------------- | :--- | :------ |
| **A (recomendada):** etiqueta `{% icono 'edit-outline' 'text-lg' %}` que lee `static/icons/` una vez por proceso (`lru_cache`) y escribe el SVG en la página | 0,22 ms | unos 46 KB / 6 KB | Simple; sin peticiones extra; acepta variables; sin destello | El HTML pesa más en **cada** página; no se guarda en caché |
| B: parcial `{% include %}` | 0,63 ms | similar | Sin Python | Un parcial no puede elegir el archivo por nombre sin poner las plantillas de SVG en el buscador de plantillas |
| C: un archivo *sprite* y `<use href>` | parecido a A [inferido] | unos 100 B por ícono [inferido] | El dibujo se guarda en caché | Hay que generar el sprite (script propio); una petición más; un paso que olvidar |

El render no decide: en ambos casos es menos de 1 ms en el PC (en el servidor, **No verificado**). Lo que se compara es el peso: hoy 173,6 KB de fuente, una vez y en caché; con A, unos 6 KB por página **si** PythonAnywhere comprime el HTML (**No verificado**) o 46 KB si no.

**Medido en producción (2026-12-23, tras la parte A) [captura]:** el documento de «Nuevo pedido» pesa 117 kB y transfiere 22,3 kB, así que el HTML llega comprimido [inferido; no se leyó `Content-Encoding`]. Si es así, con A la parte B sumaría unos 6 KB por página y no 46 [derivado de la medición del PC]. D4 = A no cambia; la parte B mide el peso antes y después.

**Verificado en producción (2026-12-23, día 0 de la `v8.7`) [captura]:** el documento del listado llega con `Content-Encoding: gzip`. **D4 = A se mantiene** y el *sprite* (C) no se reevalúa. En local, con 30 peticiones, el HTML del listado subió de 61.262 a 105.727 bytes (5.562 a 11.848 con gzip) y el de «Nuevo pedido», de 116.358 a 143.513 (14.392 a 20.610).

### D5 · Forma del HTML

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** `<span class="icono …" data-icono="…" aria-hidden="true"><svg…></span>`, con las **mismas clases de hoy** en el `span` | Conserva ancho, alto, fondo, relleno, posición, giro y `hidden`; cambio mecánico en las plantillas | Un elemento más por ícono |
| B: el `<svg>` con las clases | HTML más corto | Cambia la geometría (E8): habría que ajustar cada botón |

Las reglas de `.icono` (`display:inline-block; font-size:24px; line-height:1`) y de `.icono > svg` (`display:inline; width:1em; height:1em` y la alineación vertical, que se fija al comparar) van en `index.css`: así cualquier utilidad de Tailwind les gana, como hoy le gana a la hoja de Google, y le ganan a `preflight`.

**Cambio aprobado por el desarrollador (2026-12-23), al comparar:** `.icono` es `display:inline-flex` (con `flex-wrap:wrap`, `align-content:flex-start`, `align-items:center` y un `::after` de ancho cero que da el alto de línea), no `inline-block`. **Motivo:** con `inline-block`, la línea base de la caja quedaba 0,136 em más arriba que la de Material Icons; `vertical-align` lo compensa dentro de una frase, pero no cuando el ícono es hijo de un contenedor flex, y en el acceso el bloque del botón «Modo oscuro» perdía 2 px. Con `inline-flex`, la línea base es el borde de abajo del dibujo. Por lo mismo, las clases de ícono que decían `block` o `dark:block` pasan a `flex` o `dark:inline-flex`.

### D6 · Dónde viven los SVG

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** `static/icons/`, como dicen la definición y la propuesta de la Épica 15 | Sin contradecir documentos; sirve si después se usa un *sprite* | `collectstatic` publica 110 archivos y sus copias con huella que nadie pide: cerca de 0,9 MiB en disco (estimación con bloques de 4 KiB, **No verificado**) |
| B: fuera de `static/` (por ejemplo `pedidos/iconos/`) | No ocupa `staticfiles/` | Hay que corregir la definición |

### D7 · Nombres en las plantillas

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** los nombres de archivo del mapa (`'mail-outline'`, `'call-outline'`) | Sin tabla de equivalencias; lo que se lee es el archivo; alineado con la Épica 15 | Cambian también `base_datos.py` y pruebas |
| B: conservar los nombres de Material y traducirlos en Python | Cambio menor en plantillas | Una tabla de 114 entradas para siempre |

### D8 · Íconos que inserta `index.js`

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** un `<template id="iconos-js">` en `base.html`, escrito con la etiqueta, del que `index.js` copia los cinco | Una sola fuente del dibujo | Unos 3 KB por página [derivado] |
| B: los SVG como textos en `index.js` | Se guardan en caché | Dibujos duplicados |

### D9 · Tamaños

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** los de hoy (de 10 a 128 px, según las clases) | La épica no cambia cómo se ve | No aplica aún los 18, 20, 24 y 28 px del mapa |
| B: llevarlos a esos cuatro | Adelanta la Épica 15 | Es rediseño, fuera de alcance |

### D10 · Alcance de accesibilidad

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** `aria-label` en los 26 controles (el texto del `title` donde exista; «Página anterior», «Página siguiente», «Buscar», «Limpiar búsqueda», «Quitar ítem»); `aria-hidden` en todos los decorativos; `role="img"` y `aria-label` en el ícono de IVA; `aria-sort` en la columna ordenada de pedidos | No se pierde información al quitar el texto | Toca un poco más `pedido_list.html` |
| B: solo `aria-label` y `aria-hidden` | Menos cambios | El orden de la lista deja de anunciarse |

### D11 · `favicon.ico`

El 404 se vio en producción (00-06). Las pantallas ya declaran `favicon.svg`; qué situación pide hoy `/favicon.ico` **no está verificado**.

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** ruta `favicon.ico` en `pedidos/urls.py`, pública como `robots.txt`, que redirige a `static('img/favicon.svg')` | Sin binarios ni pasos en el servidor; con prueba; sin tocar `settings.py` | Una petición a Django cada vez que se pida; un navegador sin SVG sigue sin ícono |
| B: un `.ico` propio y un mapeo en la pestaña **Web** | Lo sirve el servidor de estáticos; sirve a navegadores antiguos | Hay que dibujar el `.ico` y configurar producción a mano |
| C: dejarlo | Nada que hacer | Siguen las líneas `Not Found` |

### D12 · Cómo se compara y se mide

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** en las mismas pantallas de la 08-05, a 360 y 1280, claro y oscuro, volcar la **caja de cada elemento** (`browser_evaluate`, solo lectura) antes y después y compararlas con un script propio en `scripts/diagnostico/`, más capturas para mirar; pesos y peticiones contra la 08-01 | Detecta un píxel de diferencia aunque el dibujo cambie | Hay que escribir el script (`comparar_estilos.py` compara estructura y aquí cambia) |
| B: capturas lado a lado | Sin código | El ojo no ve un botón 4 px más bajo |

## Supuestos

**Confirmados el 2026-12-23 [dicho]:** S1 (íconos de contorno, en la parte B) y S2 a S4 como están escritos.

- **S1.** La variante de trazo (`-outline`) es la aprobada, como dice el mapa. **Se notará:** Material Icons Round es en general rellena y la mayoría de los nuevos son de contorno [inferido; no los comparé en pantalla].
- **S2.** El indicador de envío sigue siendo `autorenew` (no `progress-activity`).
- **S3.** No se agrega `unicode-range`: fuera del alfabeto latino básico basta la fuente del sistema.
- **S4.** La etiqueta de plantilla se carga con `{% load iconos %}` en cada archivo que la use (sin `builtins` en `settings.py`).

## Pasos

### Parte A

1. (Desarrollador) Aprobar, resolver D1 a D3, D11 y D12, descargar lo de «Consulta previa» y dejarlo en una carpeta que indiques.
2. (Agente) Suite en verde y conteo anotado (último: 1.257 `OK`). Foto del «antes»: cajas, capturas, peticiones y pesos.
3. (Agente) Guardias G24 a G26 en rojo.
4. (Agente) `static/fonts/` (archivos y licencias), `@font-face` en `index.css`, `_head.html` sin la hoja `css2`, ruta del `favicon.ico`, pruebas de `HEAD_BASE` y `HEAD_ACCESO`. Los `preconnect` y la hoja de íconos **se quedan** hasta la parte B.
5. (Desarrollador) `python scripts/compilar_css.py`.
6. (Agente) Suite, `check`, `makemigrations --check --dry-run`, foto del «después», comparación, `despliegue.md` (3.30) y bitácora. `En revisión`.
7. (Desarrollador) Mirar con datos reales, commit, `v8.6-fuentes-locales`, despliegue y evidencia.

### Parte B (solo con el día 0 de A conforme)

8. (Agente) Foto del «antes» y guardias G27 a G32 en rojo.
9. (Agente) `static/icons/` (110 SVG y licencia) y `pedidos/templatetags/iconos.py`. La etiqueta acepta solo nombres `[a-z0-9-]`; si falta un archivo, registra la excepción con `logger.exception` y escribe la caja vacía, sin romper la página (ni la 500).
10. (Agente) Reemplazar en este orden, corriendo la suite entre tramos: parciales y base; acceso, 404 y 500; pantallas por dominio; `base_datos.py`; `index.js`. Con `aria-label` y `aria-hidden` en el mismo paso.
11. (Agente) Quitar la hoja de Material Icons, los `preconnect` y el `<style>` del acceso; actualizar las pruebas de E7.
12. (Desarrollador) `python scripts/compilar_css.py` y quitar los dos orígenes de Playwright (abajo).
13. (Agente) Comparar, medir el tiempo de respuesta del listado (30 peticiones antes y 30 después, misma sesión), `despliegue.md` (3.31), `pruebas.md` y bitácora.
14. (Desarrollador) Mirar con datos reales, commit, `v8.7-iconos-svg`, despliegue y evidencia.

## Pruebas en rojo antes de cambiar

En `pedidos/tests/test_plantillas_y_estaticos.py` (nombres propuestos):

| Guardia | Parte | Qué exige |
| :------ | :---: | :-------- |
| G24 | A | Ninguna plantilla pide `fonts.googleapis.com/css2` |
| G25 | A | `index.css` declara `@font-face` de Inter (400 a 700) y Bebas Neue (400) con `font-display`; cada `url()` de `static/css/*.css` existe; están los textos de licencia |
| G26 | A | `GET /favicon.ico` sin sesión redirige a `favicon.svg` (si D11 = A) |
| G27 | B | No queda `material-icons` en plantillas, `static/js/` ni `static/css/` |
| G28 | B | Cada nombre usado (etiqueta, `icono=`, `base_datos.py`, `index.js`) tiene su SVG y no sobra ningún SVG |
| G29 | B | Cada SVG tiene `viewBox="0 0 24 24"` y `currentColor`, sin `script`, `style`, `href` ni `on…` |
| G30 | B | La etiqueta escribe `aria-hidden` y `data-icono`, rechaza nombres raros y no falla si falta el archivo |
| G31 | B | Todo enlace o botón cuyo único contenido es un ícono tiene `aria-label` (en las plantillas y en las pantallas dibujadas) |
| G32 | B | Ninguna plantilla nombra `fonts.googleapis.com` ni `fonts.gstatic.com` |

**Mutaciones:** borrar un `woff2` (G25 y G22 en rojo); escribir mal un nombre de ícono (G28); quitar un `aria-label` (G31); agregar `<script>` a un SVG (G29).

## Criterios de aceptación

**Parte A**

- [x] Ninguna pantalla pide Inter ni Bebas Neue a Google (G24 y red del navegador). (En producción, «Nuevo pedido» sin caché ya no pide `css2`; [evidencia](evidencia-08-frontend/evidencia-08-06.md), P4.)
- [x] La comparación de cajas no muestra diferencias de más de 1 px sin explicación, en las pantallas de la lista, a 360 y 1280, en claro y oscuro. (Comparador: 43.120 cajas y textos, 0 capturas sobre 1 px, máximo 0,1 px; 1 de 8 imágenes difiere en un contador animado.)
- [x] `/favicon.ico` deja de responder 404 (si D11 no es C). (En producción, 302; P7.)
- [x] Peticiones y pesos anotados contra la 08-01 y contra la medición previa. ([Bitácora](../../99_bitacora/epica-08-frontend/bitacora-08-06-ejecucion.md) y P4.)
- [x] Suite en verde, `check` sin errores, sin migraciones; día 0 conforme. (Suite 1.263 `OK` en el PC; día 0 en P1 a P7. Safari y Firefox, sin verificar.)

**Parte B**

- [x] Ninguna pantalla pide nada a `fonts.googleapis.com` ni a `fonts.gstatic.com` (G32 y red del navegador). (En local: acceso 8, listado y «Nuevo pedido» 13 peticiones, ninguna a Google. En producción, el listado sin caché: 13 solicitudes, ninguna a Google; [evidencia](evidencia-08-frontend/evidencia-08-06.md), P4.)
- [x] Los 26 controles tienen `aria-label` y ningún ícono decorativo queda expuesto (G30 y G31). (Probado con la suite; sin lector de pantalla real.)
- [x] Cajas iguales (más o menos 1 px); las únicas diferencias visibles son el dibujo del ícono. (47.480 cajas y textos en 108 capturas: una sobre 1 px y dos imágenes distintas, por un tiempo medido y un bloque que parpadea, no por los íconos.)
- [x] El peso del HTML y el tiempo de respuesta del listado y de «Nuevo pedido» quedan anotados, antes y después. (Listado: 61.262 → 105.727 bytes y 11,6 → 13,9 ms; «Nuevo pedido»: 116.358 → 143.513 bytes y 69,9 → 69,9 ms; [bitácora](../../99_bitacora/epica-08-frontend/bitacora-08-06b-ejecucion.md).)
- [x] `du -sh staticfiles` antes y después anotado. (En el servidor, 4,2M → 5,3M; [evidencia](evidencia-08-frontend/evidencia-08-06.md), P2.)
- [x] Suite en verde, `check` sin errores; día 0 conforme. (Suite 1.279 `OK`, 2 omitidas, en el PC; día 0 en la evidencia. Safari y Firefox, sin verificar.)

## Medición contra la 08-01

- **Firme** (se puede comparar con la 08-01): peticiones, hosts y pesos por host en sus cinco pantallas.
- **Indicativo:** los tiempos; solo «antes» y «después» de la misma sesión (los regímenes de la 08-01 difieren entre 1,46 y 2,28 veces).

| «Nuevo pedido» | Hoy | Esperado al final [derivado] |
| :------------- | --: | ---------------------------: |
| Peticiones de red (P4 de la 08-05) | 16 | **13** con D2 = A (salen 5 de Google y entran 2); hasta 16 con D2 = B |
| Fuentes transferidas | 235,8 KB (08-01) | 62,1 KB (D2 = A) o hasta 110,5 KB (D2 = B) |
| HTML | — | unos 46 KB más sin comprimir [derivado de 75 íconos] |
| Disco | `staticfiles/` 3,9M | unos 1,2 a 1,5 MiB más, el 0,3 % de la cuota (**estimación**; se mide) |

## Cambios en la documentación operativa (al ejecutar)

- `despliegue.md`: secciones **3.30** (`v8.6`) y **3.31** (`v8.7`).
- `pruebas.md` (líneas 394 y 404): la lista blanca pasa de cuatro CDN a dos.
- **Orígenes que quita el desarrollador** de `allowedOrigins` en `.claude/mcp/playwright.config.json`, **recién en la parte B** (la parte A todavía necesita los dos para los íconos): `https://fonts.googleapis.com` y `https://fonts.gstatic.com`. Después, reconectar con `/mcp`.

## Textos propuestos para documentos protegidos (los editas tú)

**1. `DESIGN.md`, sección 3 (con la parte A). Aplicado por el desarrollador el 2026-12-23 (`373f13b`).**

- Fila «Texto»: pesos actuales «300, 400, 500, 600, 700» → «400, 500, 600, 700». Motivo: el 300 no se usa.
- Actual: «… Origen de las fuentes: PENDIENTE_DESARROLLADOR (autoalojadas o servicio externo, ver `registro-pendientes.md`).»
- Propuesto: «… Las dos se sirven desde `static/fonts/` en `woff2`, con licencia SIL OFL 1.1, y se declaran en `index.css` con `font-display: swap`. No se piden a servicios externos. `font-black` se dibuja con el peso 700.»
- Si no se cambia: el documento seguiría pidiendo una decisión ya tomada.

**2. `DESIGN.md`, sección 6 (con la parte B).**

- Actual: «Material Icons Round, por ligaduras (el nombre del ícono como texto dentro de `<span class="material-icons-round">`). Origen de la fuente de íconos: PENDIENTE_DESARROLLADOR (igual que las tipografías).»
- Propuesto: «Material Symbols Rounded (Google, licencia Apache 2.0), como SVG propios en `static/icons/`, insertados con `{% icono 'nombre' 'clases' %}` y `fill="currentColor"`. El tamaño lo da la clase de texto (`text-lg`, `text-xl`…). Se usa la variante de trazo; la rellena, solo para un estado. Un ícono de otra familia requiere autorización del desarrollador.»
- En la tabla, los nombres pasan a: `dashboard-outline`, `assignment-outline`, `analytics-outline`, `toc-outline`, `edit-outline`, `delete-outline`, `play-arrow-outline`, `done-all-outline`, `refresh-outline`.
- Actual (último párrafo): «… Como el ícono es texto, un lector de pantalla lee su nombre en inglés si no se oculta.»
- Propuesto: «… La etiqueta oculta el ícono al lector de pantalla; el nombre del control va siempre en `aria-label`.»

**3. `AGENTS.md`, sección 4, «Interfaz».**

- Actual: «… estáticos propios en `static/` (`static/css/index.css`, `static/css/tailwind.css`, que es compilado, y `static/js/index.js`); …»
- Propuesto: «… estáticos propios en `static/` (`static/css/index.css`, `static/css/tailwind.css`, que es compilado, `static/js/index.js`, las tipografías en `static/fonts/` y los íconos SVG en `static/icons/`, que se insertan con `{% icono %}`); …»
- Si no se cambia: un agente podría volver a usar la fuente de íconos o un CDN.

**4. `README.md`, sección 4, árbol.**

- Actual: «`static/` — Hojas de estilo (incluida la de Tailwind, compilada), JavaScript propio e ícono del sitio»
- Propuesto: «`static/` — Hojas de estilo (incluida la de Tailwind, compilada), JavaScript propio, tipografías, íconos SVG e ícono del sitio»

## Despliegue, día 0, retroceso y evidencia

Sin migraciones, `pip`, Node en el servidor ni respaldo previo. **Con `collectstatic`, antes del Reload y leyendo su salida**; los tres comandos seguidos.

```bash
git fetch origin --tags
git checkout v8.6-fuentes-locales    # parte B: v8.7-iconos-svg
python manage.py collectstatic --noinput
```

y **Reload**. Si `collectstatic` falla, **no recargues**: retrocede.

- **Ventana entre el checkout y el Reload (parte B):** el proceso viejo no conoce `{% load iconos %}`; una plantilla que aún no tenga en memoria fallaría con error 500 [inferido]. Comandos seguidos.

**Día 0:** acceso, listado, «Nuevo pedido», un detalle, Trabajo semanal, Estadísticas y «Base de Datos», en claro y oscuro y en el teléfono; el PDF de una cotización; en la pestaña Red, fuentes en 200 y ninguna petición a Google (en A, solo la de íconos); un solo `Starting uWSGI`, sin `TemplateSyntaxError` ni `Missing staticfiles`, y `nivel=ERROR` igual antes y después.

**Retroceso** (no hay datos que deshacer):

```bash
git checkout v8.5-contraste-amarillo    # desde la v8.7: v8.6-fuentes-locales
python manage.py collectstatic --noinput
```

y Reload. Volver a la `v8.5` devuelve las tres peticiones de fuentes a Google.

**Evidencia** (sin nombres ni montos):

- **P1.** `git status --short` antes; horas del checkout y del Reload.
- **P2.** Línea final de `collectstatic`; `du -sh staticfiles` antes y después.
- **P3.** ¿Algo se ve distinto (fuera del dibujo de los íconos)? Pantalla, modo y ancho.
- **P4.** Red en «Nuevo pedido» sin caché: solicitudes, KB transferidos, tamaño del documento y si viene comprimido (`Content-Encoding`). ¿Alguna petición a Google?
- **P5.** `curl.exe -sI` de la dirección con huella de un `woff2`: estado y cabeceras de caché.
- **P6.** Al navegar a otra pantalla con la caché activada, ¿las fuentes salen de la caché o se vuelven a pedir?
- **P7.** `aplicacion_lista`, `Starting uWSGI` y `nivel=ERROR`; respuesta de `/favicon.ico`.

## Riesgos

| # | Riesgo | Cómo se controla |
| :- | :----- | :--------------- |
| 1 | Botones o filas cambian de tamaño | D5 = A y comparación de cajas |
| 2 | Un nombre de ícono sin archivo | G28; la etiqueta no rompe la página y deja registro |
| 3 | `url()` o `{% static %}` roto: `collectstatic` falla o error 500 | G1, G22, G25 y leer la salida |
| 4 | Sin cabeceras de caché, el navegador revalida las fuentes; Google las servía con caché larga (**No verificado**). **Visto en producción (2026-12-23):** el `woff2` de Inter llega solo con `Last-Modified`, y con la caché activada el `woff2`, `index.css`, `tailwind.css` e `index.js` responden 304 (unos 155 ms) [captura]. No se informó si ocurre al navegar o solo al recargar | P5 y P6 hechos; si pesa, se propone aparte |
| 5 | El HTML pesa más en una conexión lenta | P4; si no hay compresión, se reevalúa el *sprite* (D4 = C). **Verificado (2026-12-23):** el HTML llega con `Content-Encoding: gzip` [captura]; el *sprite* no se reevalúa |
| 6 | Queda un ícono sin reemplazar y se ve su nombre en inglés o nada | G27 y G28 |
| 7 | El dibujo nuevo confunde al cliente | Es esperado (RDA-032 y el mapa); avisarle antes del despliegue B |
| 8 | Safari o Firefox alinean distinto | Las capturas solo prueban Edge: míralo en tu teléfono |

El arranque en frío casi no cambia: no se importa nada nuevo al arrancar y los SVG se leen al primer uso [inferido].

## Contradicciones y avisos

1. **«Sin rediseño» frente al cambio de íconos:** la definición dice que la épica no cambia cómo se ven las pantallas (salvo AUD-02-017 y 018), y su nota del 2026-12-15 admite que «el dibujo de algunos íconos cambia un poco». Pasar de rellenos a contorno es **más que un poco** (S1). Es consecuencia de RDA-032 y del mapa; no lo cambio.
2. **Criterio de término de la épica:** «ninguna página carga recursos externos» seguirá sin cumplirse tras la 08-06: faltan jQuery y jsDelivr (08-07).
3. ~~**`DESIGN.md`, sección 3,** declara el peso 300, que no se usa, y no dice que `font-black` se dibuja con 700.~~ Resuelto el 2026-12-23 (`373f13b`).
4. **AUD-06-004** (169) y esta iteración (26) miden cosas distintas (E6). Cerrarlo o no es tu decisión, después de la parte B.
5. **Los conteos de usos del mapa** no se reproducen (E5); los nombres y los archivos, sí.
6. **La definición (alcance 7)** todavía cita `pedidos/static/pedidos/js/index.js`; desde la 08-02 es `static/js/index.js`. Es de la 08-07.
7. Con D2 = A, las referencias de la Épica 15 usan archivos de Inter distintos a los de producción.

## Datos requeridos del cliente

Ninguno.

## Avisos para las siguientes

- **08-07:** las librerías no usan Material Icons; sus propias fuentes o íconos son de la 08-07. **Visto en producción (2026-12-23) [captura]:** Summernote pide su propia fuente a jsDelivr. Al autoalojarlo, esa fuente tiene que ir con él (o reemplazarse el editor); es una de las dos causas de las violaciones de `font-src` que quedan (la otra es Material Icons, parte B).
- **08-08:** los SVG en línea no necesitan `nonce` ni abren la política [inferido]; el `<style>` del acceso desaparece.
- **08-09:** contar las fuentes propias en el host propio.
- **Épica 15:** agrega sus 14 SVG a `static/icons/` con la misma etiqueta.
