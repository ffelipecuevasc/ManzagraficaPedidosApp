# Épica 08 · Frontend: estáticos, plantillas y estilos

- **Estado:** Terminada (2026-12-24, por decisión del desarrollador, con las salvedades de «Cierre de la épica»)
- **Fase del plan:** subfases 5.4 y 5.5 (`plan-de-trabajo.md`, «FASE 5») más trabajo nuevo; anexo del plan del 2026-10-27 (RDA-014)
- **Objetivo:** que el navegador reciba una página liviana, sin compiladores ni librerías desde CDN, y que las plantillas tengan una estructura ordenada y reutilizable con el lenguaje de plantillas de Django (DTL).
- **Precondición:** Épica 07 completa (las vistas ya están por dominio, así que mover plantillas toca módulos pequeños) y 04-09 desplegada (la política de seguridad de contenido en observación muestra qué recursos externos quedan).
- **Última revisión:** 2026-12-24 (08-09 y épica `Terminadas`). Antes, 2026-12-24 (08-09 `En revisión`: medición final hecha; la épica sigue `En curso` hasta que el desarrollador la cierre). Antes, 2026-12-24 (redacción de la 08-09, la última de la épica; enlace en la tabla). Antes, 2026-12-24 (08-10 `Terminada`; la 08-09 queda sin bloqueo). Antes, 2026-12-24 (08-10 `En revisión`). Antes, 2026-12-24 (redacción de la 08-10, que va antes de la 08-09). Antes, 2026-12-24 (08-08 `Terminada`). Antes, 2026-12-24 (redacción de la 08-08; enlace en la tabla). Antes, 2026-12-23 (08-07 `Terminada`). Antes, 2026-12-23 (08-07 `En revisión`); 2026-12-23 (inicio de la 08-07: D1 = B, D2 a D15 como se recomendaban, RDA-033). Antes, 2026-12-23 (redacción de la 08-07; la épica pasa a `En curso`). Antes, 2026-12-23 (08-06 `Terminada`); 2026-12-23 (parte A de la 08-06 desplegada); 2026-12-23 (redacción de la 08-06); 2026-12-15 (nota sobre la Épica 15, RDA-032); 2026-11-28 (nota sobre la revisión y la medición con Playwright, RDA-025). Creada el 2026-10-27 a pedido del desarrollador.

## Por qué esta épica (contexto para quien llega)

Hoy `base.html` carga el compilador de Tailwind desde un CDN: unos 400 KB de JavaScript que en cada página recorren el documento, generan el CSS y lo inyectan. Mientras tanto la página aparece sin estilos. A eso se suman tipografías e íconos de Google Fonts, Select2, Summernote y SweetAlert2 desde jsDelivr, sin atributo `integrity` (AUD-03-005). Las 28 plantillas de `pedidos/templates/pedidos/` están en una sola carpeta, y el `<head>`, la navegación y el pie se repiten en vez de compartirse.

Node.js y pnpm se usan **solo en la máquina del desarrollador** para compilar el CSS. El archivo compilado se versiona y PythonAnywhere lo sirve como cualquier estático: el servidor nunca necesita Node (RDA-010).

## Alcance

1. **Medición inicial del navegador (08-01):** tiempo hasta el primer contenido pintado, peso transferido y número de peticiones en las tres vistas más usadas, con el mismo método que se repetirá en 08-09.
2. **Estáticos y plantillas globales (08-02):**
   - `static/` en la raíz del proyecto (`STATICFILES_DIRS`), con `css/`, `js/`, `img/`, `icons/` (SVG) y `fonts/`. Lo que hoy está en `pedidos/static/pedidos/` se traslada allí.
   - `templates/` global en la raíz (`TEMPLATES['DIRS']`, partiendo de lo que deje la 04-05) con `base.html`, `404.html`, `500.html` y `registration/login.html`.
   - Se verifica la configuración de estáticos del servidor (`collectstatic` y el mapeo de la pestaña **Web** de PythonAnywhere) en un archivo de evidencia.
3. **Parciales de plantilla (08-03):** `templates/partials/` con `_head.html`, `_nav.html` (navegación lateral o superior), `_header.html`, `_footer.html`, `_mensajes.html` (mensajes de Django), `_paginacion.html`, `_confirmacion_post.html` (el formulario con confirmación que introduce la 04-01), `_campo_formulario.html` y `_estado_vacio.html`, incluidos con `{% include %}`. La plantilla de acceso deja de tener su propia copia del `<head>` y de la configuración de Tailwind.
4. **Carpetas semánticas (08-04):** las plantillas de `pedidos/templates/pedidos/` se ordenan por dominio (`pedidos/`, `clientes/`, `cotizaciones/`, `productos/`, `pagos/`, `base_de_datos/`, `estadisticas/`, `trabajo_semanal/`, `pdf/`), con los nombres de plantilla actualizados en las vistas. Refactorización pura: las pantallas se ven igual.
5. **Tailwind compilado en local (08-05)** (RDA-010): Tailwind CSS v3 con pnpm, versiones exactas y `pnpm-lock.yaml` versionado; configuración de tema extraída de `base.html` y `login.html`; barrido de clases que cubre todas las plantillas y los parciales; CSS compilado versionado; `node_modules/` fuera del repositorio. En la misma iteración se resuelven el texto amarillo en modo claro (AUD-02-017) y el respaldo `cursive` de Bebas Neue (AUD-02-018). Compilar pasa a ser un paso de la lista de comprobación previa al despliegue. **Terminada (2026-12-23):** desplegada en dos partes, `v8.4-tailwind-local` y `v8.5-contraste-amarillo`. Sigue la 08-06.
6. **Tipografías e íconos autoalojados (08-06):** Inter y Bebas Neue en `static/fonts/` (solo los pesos usados, en `woff2`), y los íconos de Material Icons Round reemplazados por SVG en `static/icons/` con un parcial o una etiqueta de plantilla que los inserte (AUD-01-010). **Contradicción resuelta (2026-12-22, decisión del desarrollador):** AUD-01-010 (compilador de Tailwind desde el CDN) no es de este alcance; quedó **resuelto en la 08-05** y verificado en producción con `v8.4-tailwind-local`. Se mide el espacio que ocupan frente a los 512 MiB. Incluye el `favicon.ico` que ~~hoy responde~~ respondía 404 (propuesta de la sección 4 del registro). **Parte A desplegada y verificada (2026-12-23):** fuentes propias y `favicon.ico`, `v8.6-fuentes-locales`; ~~la parte B (íconos) está pendiente~~ parte B (íconos) como `v8.7-iconos-svg`.
7. **Librerías JavaScript (08-07):** ninguna librería desde CDN; cada una autoalojada y cargada solo en las páginas que la usan. Se decide qué hacer con cada una (RDA-016):
   - **Summernote** (editor enriquecido, necesita jQuery): mantenerla autoalojada o reemplazarla por un editor más liviano. El HTML que produzca sigue pasando por la sanitización de la 04-07.
   - **Select2** (necesita jQuery) y **SweetAlert2**: mantener, reemplazar o retirar.
   - **Interactividad y gráficos:** evaluar HTMX (actualizar partes de una página sin recargarla), Alpine.js (interacciones pequeñas) y Chart.js (gráficos) como alternativas livianas a una aplicación de una sola página.
   - `pedidos/static/pedidos/js/index.js` se revisa y se ordena por página.
   - **Terminada (2026-12-23):** desplegada como `v8.8-librerias-locales`. Summernote y Select2 quedan autoalojadas, SweetAlert2 se retiró y no se agrega ninguna librería (RDA-033). Sigue la 08-08.
8. **Política de seguridad de contenido estricta (08-08):** sin CDN, `SECURE_CSP` reemplaza al modo observación de la 04-09, ~~con `nonce` para los scripts en línea que queden~~ sin `nonce`, porque no quedó ningún script en línea (D1 y D2).
   - **Terminada (2026-12-24):** desplegada como `v8.9-politica-estricta`; la política bloquea en producción, con `CSP_MODO` sin definir (RDA-034). Excepción conocida: la página de falla de CSRF se ve sin formato (D12, la reemplaza la 09-01). Sigue la 08-09.
9. **Medición final del navegador (08-09):** repetir 08-01 y comparar.
10. **Hallazgos de producción del 2026-10-27:** medir «Nuevo pedido» en el navegador (peso, librerías externas, tiempo total) en la 08-01 (AUD-04-005); indicador de carga y confirmación visible en todos los envíos en la 08-07 (AUD-04-001); ~~librerías locales con SRI mientras existan~~ librerías locales, en la 08-07 (AUD-03-005, que también explica parte de P1). **(2026-12-23, D3 de la 08-07, RDA-033)** El `integrity` no se usa: un archivo servido desde el mismo sitio no lo necesita. Lo reemplaza un manifiesto con versión, licencia y SHA-256 de cada archivo, que una prueba compara.
11. **Candado de precio y aviso de descuento (08-10)** (2026-12-24, decisión del desarrollador): el precio del ítem viene cerrado y una casilla lo abre (ITM-03); en pedidos se avisa cuando queda más de 15 % bajo el catálogo (C-07, A-12); el campo deja de partir en 0 (AUD-05-005). Solo de pantalla: la validación del servidor es de la Épica 09. Necesita la RDA-035. **Se ejecuta antes de la 08-09.**
   - **Terminada (2026-12-24):** desplegada como `v8.10-candado-de-precio` (RDA-035). Sigue la 08-09.

## Para la redacción de 08-01

- Sumar «Nuevo pedido» a las vistas medidas: peso transferido, librerías externas cargadas y tiempo total hasta que la página es usable (AUD-04-005, P1). El cliente percibe «unos 10 s» y el servidor solo lo explica tras las recargas.

## Para la redacción de 08-07

- **Indicador de carga y confirmación visible** en todos los envíos de formularios (AUD-04-001), coherente con el bloqueo de la 00-07 y de la 03-04.
- **Fuente de Summernote** (2026-12-23, visto en producción en el día 0 de la `v8.6`): Summernote pide su propia fuente a jsDelivr. Al autoalojar el editor, la fuente va con él; hoy es una de las causas de las violaciones de `font-src` de la política en observación. (Con la `v8.7` desaparece la otra causa, la fuente de íconos [inferido].)
- **AUD-05-009** (2026-12-23, decisión del desarrollador: se corrige en la 08-07): en «Registrar pago», el script de `pago_form.html` usa jQuery antes de que se cargue («$ is not defined»). Propuesta, heredada de AUD-05-027 (su duplicado): llevar el script a un archivo estático cargado después de jQuery; sirve además para la política estricta de la 08-08. **(2026-12-23, D11)** Se resuelve borrando el script: `index.js` ya prepara el selector.

## Para la redacción (iteración por definir) · nota del 2026-11-04

- **Columna ACCIONES del listado de cotizaciones (AUD-05-001):** a pantalla completa queda fuera de vista y exige desplazamiento horizontal. Revisar el listado de cotizaciones y, con la medición de la 08-01, los demás listados. Iteración que lo corrige: ~~`PENDIENTE_DESARROLLADOR`~~ **15-08** (2026-12-15, RDA-032). La nota no cambia el alcance ni las iteraciones de la épica.

## Revisión y medición con Playwright · nota del 2026-11-28 (RDA-025)

La nota no cambia el alcance ni las iteraciones de la épica; fija con qué herramienta y contra qué datos se revisa y se mide, si Playwright MCP ya está en marcha (`docs/operacion/pruebas.md`, sección 11).

- **Dónde:** solo `http://127.0.0.1:8001`, con la base inventada `manzagrafica_e2e`. Nunca la réplica (datos reales) ni producción. Lo que solo se ve en producción (por ejemplo, el mapeo de estáticos de la pestaña **Web** en la 08-02) sigue yendo en un archivo de evidencia que responde el desarrollador.
- **Revisión de pantallas:** en cada iteración que toque plantillas, el agente recorre las pantallas tocadas a 360 × 800 (el tamaño de partida) y a 1280 × 800 (`browser_resize`), en modo claro y oscuro (`browser_emulate_media`: el perfil en memoria no guarda `color-theme` en `localStorage`, así que manda `prefers-color-scheme`, como dice `DESIGN.md`), y registra en la bitácora qué revisó y el resultado, sin capturas ni contenido de pantallas.
- **08-01 y 08-09:** la redacción de la 08-01 decide si la medición del navegador (tiempo hasta el primer contenido pintado, peso transferido, número de peticiones) se toma con Playwright (`browser_network_requests` y `browser_evaluate` sobre la API de rendimiento del navegador, sin consulta desde el 2026-12-15) o con las herramientas de desarrollo del navegador del desarrollador. **La 08-09 repite el mismo método que haya usado la 08-01**: si cambia la herramienta, las cifras no se comparan. `PENDIENTE_DESARROLLADOR`, se decide al redactar la 08-01.
- **Lista blanca de orígenes:** `.claude/mcp/playwright.config.json` permite hoy los cinco CDN que cargan las plantillas (`cdn.tailwindcss.com`, `cdn.jsdelivr.net`, `code.jquery.com`, `fonts.googleapis.com`, `fonts.gstatic.com`), para que las pantallas se vean con estilos. Cada iteración que retira un CDN (08-05, 08-06, 08-07) propone al desarrollador quitar su origen de la lista (`.claude/` no la editan los agentes). Al terminar la épica, la lista queda solo con el servidor local, lo que además sirve de comprobación: si algo sigue pidiendo un CDN, el navegador lo bloquea.
- **08-05:** `package.json` y `pnpm-lock.yaml` ya existen (los creó el desarrollador para `@playwright/mcp`, RDA-025). La 08-05 agrega Tailwind al mismo archivo, con versión exacta, y no lo crea de nuevo.

## Lo que la Épica 15 necesita de esta · nota del 2026-12-15 (RDA-032)

La Épica 15 «Diseño visual» se ejecuta después de esta y antes de la 09. **No cambia las iteraciones ni el criterio de término.** Precisa cuatro puntos para no hacer dos veces el mismo trabajo:

- **08-06 · Íconos:** los SVG se instalan directamente en la familia **Material Symbols Rounded**. Los archivos y la equivalencia de cada nombre actual ya están listos en [mapa-de-iconos.md](../epica-15-diseno-visual/mapa-de-iconos.md). No se necesita ninguna dependencia. El dibujo de algunos íconos cambia un poco: es esperable. **Cada control de solo ícono necesita `aria-label` desde esta iteración**, porque deja de tener texto (AUD-06-004).
- **08-05 · Barrido de clases:** además de las plantillas, debe cubrir `index.js` **y los archivos `.py`**. `pedidos/base_datos.py` contiene clases de Tailwind para los niveles del disco; si el barrido no lo incluye, esos colores desaparecen del CSS compilado.
- **08-05 · Amarillo en modo claro (AUD-02-017):** se recomienda `#854D0E`, el valor aprobado en las referencias. **Aplicado y registrado en `DESIGN.md` (2026-12-23, `28b7e8e`):** el pendiente queda cerrado.
- **08-08 · Política estricta:** los anchos y ángulos que hoy van en `style` (`dashboard.html`, `estadisticas_pagos.html`, `trabajo_semanal.html`) se resuelven ahí. La solución recomendada son los atributos SVG, como en la 06-04, porque es la que usa la Épica 15.

**Pasan a la Épica 15:** AUD-05-001 (15-08), AUD-05-006 y AUD-05-007 (15-02) y la parte visual de AUD-05-008 (15-04, 15-05 y 15-09). **Se quedan aquí:** AUD-02-017, AUD-02-018, AUD-05-005, AUD-05-009, el resto de AUD-05-008 y el candado de precio.

## Iteraciones

| Iteración | Nombre | Origen |
| :-------- | :----- | :----- |
| 08-01 | Medición inicial del navegador | 5.6 (métricas del navegador) |
| 08-02 | Estáticos y plantillas globales | Nueva |
| 08-03 | Parciales de plantilla | Nueva |
| 08-04 | Plantillas en carpetas semánticas | Nueva |
| 08-05 | Compilación local de Tailwind con pnpm | 5.4 (antes 05-04) |
| 08-06 | [Tipografías e íconos autoalojados](iteracion-08-06-tipografias-e-iconos-autoalojados.md) (`Terminada` el 2026-12-23: parte A como `v8.6-fuentes-locales` y parte B como `v8.7-iconos-svg`; D1 a D12 = A) | 5.5 (antes 05-05, parte de recursos) |
| 08-07 | [Librerías JavaScript sin CDN](iteracion-08-07-librerias-javascript-sin-cdn.md) (`Terminada` el 2026-12-23: `v8.8-librerias-locales`, en una sola parte; RDA-033) | 5.5 (antes 05-05, parte de librerías) |
| 08-08 | [Política de seguridad de contenido estricta](iteracion-08-08-politica-de-contenido-estricta.md) (`Terminada` el 2026-12-24: `v8.9-politica-estricta`, en dos etapas; D1 a D12 = A, RDA-034) | Nueva (continúa la 04-09) |
| 08-10 | [Candado de precio y aviso de descuento](iteracion-08-10-candado-de-precio-y-aviso-de-descuento.md) (`Terminada` el 2026-12-24: `v8.10-candado-de-precio`; D1 a D11 = A; RDA-035) | Nueva (ITM-03 y AUD-05-005) |
| 08-09 | [Medición final del navegador](iteracion-08-09-medicion-final-del-navegador.md) (`Terminada` el 2026-12-24: sin despliegue ni etiqueta; D1 a D7 = A; `b8d2c2a`) | 5.6 (métricas del navegador) |

**Orden (2026-12-24, decisión del desarrollador):** **08-10 → 08-09.** El número no indica el orden: la 08-09 mide la épica ya completa y conserva su número. ~~**Sin decidir (2026-12-24):** una posible 08-10 con AUD-05-005 (el precio parte en 0) y el candado de precio (ITM-03), que iría antes de la 08-09. No está redactada ni en la tabla; la propuesta está en la [iteración 08-08](iteracion-08-08-politica-de-contenido-estricta.md), «Pendientes de la Épica 08 sin iteración».~~

## Decisiones de la épica

- **2026-10-27 · Sin migración a React (RDA-016).** La aplicación sigue renderizada en el servidor con DTL. Una aplicación de una sola página exigiría una API, duplicar la autenticación y el CSRF, y un segundo proyecto con su propio proceso de compilación, y sumaría JavaScript justo en la épica que busca quitarlo. La generación de PDF (WeasyPrint) ocurre en el servidor y no cambia con ninguna librería del navegador.
- Cada librería que se agregue (HTMX, Alpine.js, Chart.js u otra) es una dependencia nueva: requiere consulta y queda en una RDA. ~~`PENDIENTE_DESARROLLADOR`, se decide en 08-07.~~ **Decidido (2026-12-23, D15, RDA-033): no se agrega ninguna.**
- Tailwind v3, según RDA-010. Pasar a v4 requeriría una RDA nueva que la reemplace.
- 08-02 y 08-04 mueven archivos sin cambiar su contenido; se hacen con `git mv` para conservar el historial de cada plantilla.

## Fuera de alcance

- Rediseño visual de las pantallas: **Épica 15**, que se ejecuta a continuación (RDA-032). Esta épica cambia cómo se construyen y se sirven, no cómo se ven (salvo AUD-02-017 y AUD-02-018). **(2026-12-24)** Se suma la 08-10, que cambia cómo se comportan y se ven los formularios de ítems.
- Pantallas nuevas: Épicas 09 a 12, que ya usan los parciales.
- Cambiar la generación de PDF.

## Criterio de término

- Ninguna página carga recursos desde un dominio externo (verificado con la pestaña de red del navegador y con la política estricta sin violaciones).
- Reducción medida del tiempo hasta el primer contenido pintado, del peso transferido y del número de peticiones en las tres vistas, comparada con 08-01.
- Ninguna plantilla de página repite el `<head>`, la navegación o el pie: todas los incluyen desde `templates/partials/`.
- `pedidos/templates/pedidos/` organizado por dominio, y la suite de pruebas en verde.
- El paso «compilar estilos» figura en `docs/operacion/despliegue.md`.

## Cierre de la épica (2026-12-24)

Cerrada por decisión del desarrollador [dicho], que aceptó los destinos de sus pendientes. Detalle en la [iteración 08-09](iteracion-08-09-medicion-final-del-navegador.md) y su [bitácora de cierre](../../99_bitacora/epica-08-frontend/bitacora-08-09-cierre.md). Versión estable en producción al cerrar: `v8.10-candado-de-precio`.

### Qué se cumplió

| # | Criterio de término | Resultado |
| :- | :------------------ | :-------- |
| 1 | Sin recursos de otro dominio; política estricta sin violaciones | **Cumplido en lo revisado.** Quedan pantallas sin recorrer (salvedades 1 y 2) |
| 2 | Menos tiempo, peso y peticiones en las tres vistas | **Cumplido** en detalle, listado y Trabajo Semanal, en claro y oscuro |
| 3 | Cabeza, navegación y pie sin repetir, desde `templates/partials/` | **Cumplido con una diferencia aceptada** (D7 de la 08-09): el pie está una sola vez, en `base.html`, y no en `partials/` |
| 4 | Plantillas por dominio y suite en verde | **Cumplido:** 1.327 pruebas `OK`, 2 omitidas [consola, 2026-12-24] |
| 5 | «Compilar estilos» en `despliegue.md` | **Cumplido** [verificado en documentos] |

Entregado, además de la medición: `static/` y `templates/` en la raíz, parciales, plantillas en carpetas por dominio, Tailwind compilado en local, tipografías e íconos propios, librerías autoalojadas, política de contenido que bloquea y el candado de precio con aviso de descuento (`v8.1` a `v8.10`).

No se hizo tal como decía el alcance: `_header.html`, `_footer.html` y `_campo_formulario.html` se difirieron en la 08-03 (D1), y SweetAlert2 se retiró sin agregar librerías (RDA-033).

### Cifras principales

Primer contenido pintado en ms, claro · oscuro, con el «antes» medido el mismo día. Peso y peticiones contra la 08-01. Local, datos inventados [consola]; iguales en los dos modos.

| Vista | Primer contenido pintado | Peso transferido (KB) | Peticiones |
| :---- | :----------------------- | :-------------------- | :--------- |
| Detalle de pedido | 336 → 108 · 324 → 108 | 589,3 → 292,2 | 17 → 7 |
| Listado de pedidos | 348 → 116 · 332 → 108 | 603,4 → 318,2 | 17 → 7 |
| Trabajo Semanal | 332 → 140 · 328 → 120 | 625,5 → 346,3 | 17 → 7 |
| Nuevo pedido (fuera del criterio) | 540 → 280 · 380 → 192 | 658,4 → 735,4 (**no baja**) | 17 → 14 |

Las tres vistas pasan de 5 sitios externos a 0. «Nuevo pedido» transfiere más en local porque el servidor de desarrollo no comprime; descomprimido baja de 1.374,8 a 731,2 KB.

### Salvedades

1. **Sin recorrer en la medición:** el panel, y el detalle, la edición, el borrado, la conversión y el PDF de cotización.
2. **Pantallas de la base de datos en producción:** «sin sitios externos» es **[inferido]** por los nombres de archivo y la política; la columna «Dominio» no se veía.
3. **Una diferencia sin explicar:** en una carga de producción, el resumen de Red (`DOMContentLoaded` 1,44 s) no calza con el script (3,12 s).
4. **El primer pedido real con el candado aún no se guarda** [dicho].
5. **Sin probar:** Safari, Firefox, teléfono y lector de pantalla reales.

Excepción aceptada: la página de falla de CSRF se ve sin formato hasta la 09-01.

### Destino de cada pendiente

| Destino | Pendientes |
| :------ | :--------- |
| 09-01 | Página de falla de CSRF; el menú «Base de Datos» se muestra a todos |
| Épica 09 | Validar precio y total en el servidor (RDA-035) |
| Épica 14 | AUD-05-004, AUD-05-014, AUD-05-032 (espera tras hibernar), número de pedido con separador de miles, orden que se pierde al cambiar de página, aviso de consola de los acordeones, Enter en la creación rápida, cotización sin «Detalles» que no avisa |
| Épica 15 | AUD-05-001 (15-08), AUD-05-006 y 007 (15-02), AUD-05-008 parte 1 (15-04, 15-05 y 15-09); a 360 px: menú (15-02), campo de precio, formularios y panel; foco azul en oscuro, viñetas del editor, paginación invisible bajo 640 px y su rótulo en inglés; Safari, Firefox, teléfono y lector de pantalla |
| Seguimiento en el registro | El primer pedido real con el candado |
| Sin destino (`PENDIENTE_DESARROLLADOR`) | AUD-05-003 (404 de Inter en local), que no estaba en la tabla de la 08-09 |
| Cerrados | Contraste con producción, comparación con la 08-01, AUD-04-005, aviso del candado, búsqueda sin codificar en la paginación, botón de guardar con `index.js` viejo |
| Descartados | Cifras de hoy para la siembra de la medición; filas antiguas con aviso de descuento y muestras únicas de errores y arranque; 404, 500 y «Restaurar BD» en producción; HTML antiguo en la base |

## Notas

- **2026-10-27 (reorganización, RDA-014):** creada a pedido del desarrollador. Absorbe la compilación de estilos (antes 05-04), los recursos externos (antes 05-05) y las métricas del navegador de la antigua 05-06. `docs/operacion/despliegue.md` menciona la 05-04: se lee como 08-05.
- **2026-10-27 (Auditoría 04):** se suman «Nuevo pedido» a la 08-01 (AUD-04-005) y el indicador de carga a la 08-07 (AUD-04-001). La medición del navegador se trajo aquí desde la propuesta para la 05-00, porque la Épica 05 deja esas métricas a esta épica.
