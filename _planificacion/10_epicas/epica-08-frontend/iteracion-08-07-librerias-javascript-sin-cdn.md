# Iteración 08-07 · Librerías JavaScript sin CDN

- **Épica:** [08 · Frontend](definicion-epica-08.md)
- **Estado:** **Terminada (2026-12-23)**: desplegada como `v8.8-librerias-locales` sobre `11fe18f` y día 0 conforme ([evidencia](evidencia-08-frontend/evidencia-08-07.md), [bitácora](../../99_bitacora/epica-08-frontend/bitacora-08-07-ejecucion.md)). Sin verificar: teléfono y modo claro en producción, Safari, Firefox y lector de pantalla. ~~En revisión, sin desplegar.~~ Inicio y consulta previa aprobados; D1 = B y D2 a D15 = lo recomendado [dicho]
- **Subfase del plan:** 5.5 (antes 05-05, parte de librerías)
- **Depende de:** 08-05 y 04-07 (`Terminadas`). Se redacta sobre la 08-06 ya desplegada (`v8.7-iconos-svg`).
- **RDA relacionadas:** RDA-016 (librerías y consulta previa), RDA-020 (sanitización del HTML del editor), RDA-010 (pnpm con versiones exactas), RDA-025 (lista de orígenes de Playwright). Lo decidido en D2, D3, D5, D6, D7 y D15 quedó en la **RDA-033**.
- **Hallazgos que cierra:** AUD-03-005 y AUD-05-009; el resto de AUD-04-001 (según D12); AUD-05-018 (según D9). Aporta a AUD-04-005, que mide y cierra la 08-09.
- **Cambio de esquema:** ninguno.
- **Respaldo previo:** no.
- **La esperan:** 08-08, 08-09 y 15-09.
- **Etiqueta:** `v8.8-librerias-locales`, un solo despliegue (D1 = B); retroceso `v8.7-iconos-svg`. ~~`v8.9-carga-por-pagina`~~ no se usa.
- **Base de las lecturas:** `main`, commit `cdd2d67`.

## Objetivo

Que ninguna página pida un archivo a otro dominio, que cada página cargue solo las librerías que usa y que quede menos JavaScript en línea antes de la política estricta de la 08-08. **Los formularios de pedido, cotización, pago y producto se ven y se comportan igual**, salvo lo que una decisión cambie a propósito.

## Cómo se lee este documento

- **[verificado]:** lo leí en el código o en los documentos de `main`.
- **[consola]:** salida de un comando que corrí para esta redacción. Incluye metadatos públicos del registro de npm, de la API de datos de jsDelivr y de OSV (avisos de seguridad). **No se descargó ninguna librería.**
- **[derivado]:** cuenta hecha a partir de lo anterior.
- **[inferido]:** deducción sin probar.
- **[dicho]:** lo dijo el desarrollador.
- **No verificado:** no lo pude comprobar.

## Qué pasa hoy

### E1. Cuatro librerías desde dos dominios, en todas las páginas [verificado]

| Archivo | Qué carga |
| :------ | :-------- |
| `templates/base.html:76-80` | jQuery 3.7.1 (`code.jquery.com`), Select2 4.1.0-rc.0, Summernote 0.8.18 lite y `sweetalert2@11` (`cdn.jsdelivr.net`), y después `index.js`. `{% block scripts %}` va al final |
| `templates/partials/_head.html` | Con `con_librerias`, las hojas de Select2 y de Summernote, antes de `index.css` y `tailwind.css` |
| `templates/registration/login.html:113-114` | jQuery e `index.js`, más un script en línea |

- Ninguna etiqueta lleva `integrity` (AUD-03-005).
- **`sweetalert2@11` no fija versión.** Hoy resuelve a la **11.26.28**, publicada el 2026-12-14 [consola]. Sus 79.003 B son el quinto archivo de jsDelivr que midió la 08-01: los cinco suman 362.074 B, que son los 362,1 KB de la tabla [derivado].
- El bloque de contenido va **antes** de las librerías (`base.html:17-18` y `76-80`): ningún script escrito dentro del contenido puede usar jQuery.

### E2. Qué pantalla usa cada librería [verificado]

| Pantalla | Select2 | Summernote | SweetAlert2 | jQuery |
| :------- | :------ | :--------- | :---------- | :----- |
| Nuevo y editar pedido | cliente y producto del ítem | detalles técnicos | no | sí |
| Nueva y editar cotización | cliente y producto del ítem | detalles | no | sí |
| Nuevo y editar producto | unidad (**3 opciones**) | descripción | no | sí |
| Pago: ingresar desde el menú y editar | pedido | no | no | sí |
| Pago de un pedido ya elegido | no (campo fijo y oculto) | no | no | no |
| Restaurar base de datos (superusuario) | no | no | **único uso** | sí (solo por `index.js`) |
| Todas las demás que extienden `base.html` (panel, listados, detalles, estadísticas, Trabajo semanal, confirmaciones, 404 y 500) | no | no | no | no |
| Acceso | no | no | no | **la carga y no la usa** |

**Todas las filas de abajo descargan librerías que no usan.** El acceso carga jQuery solo porque `index.js` llama a `$` sin comprobar que exista.

### E3. Versiones, licencias y peso [consola]

| Librería | Hoy | Última publicada | Licencia | Archivos que se necesitan (bytes, sin comprimir) | Avisos en OSV para la versión de hoy |
| :------- | :-- | :--------------- | :------- | :----------------------------------------------- | :----------------------------------- |
| jQuery | 3.7.1 | 4.1.0 (rama 3: 3.8.0) | MIT | `jquery.min.js` 87.533 | ninguno |
| Select2 | 4.1.0-rc.0 (candidata, de 2021) | 4.2.0 (2026-11-23) | MIT | `select2.min.js` 73.163; `select2.min.css` 16.264 | ninguno |
| Summernote | 0.8.18 | 0.9.1 (2024-10-09) | MIT | `summernote-lite.min.js` 163.197; `.css` 30.447; `font/` eot 12.072, ttf 11.896, woff 7.428, woff2 6.156 | CVE-2024-29504 (hasta 0.8.18) y CVE-2024-37629 (hasta 0.8.20), ambos en la **vista de código** |
| SweetAlert2 | sin fijar (11.26.28) | 11.26.28 | MIT | `sweetalert2.all.min.js` 79.003 | ninguno |

- **Archivos secundarios:** Summernote pide su propia fuente a jsDelivr [dicho por el desarrollador y visto en la evidencia 08-06]; al autoalojarlo, `font/` viaja con él. Ninguna pide imágenes [inferido].
- **Mapa de origen:** el paquete trae `summernote-lite.min.js.map` (456.334 B). **No verificado** si el `.js` lo referencia; si lo hace, `collectstatic` con `ManifestStaticFilesStorage` falla sin el mapa (`storage.py`, patrón `sourceMappingURL`) [verificado en Django 6.0.1]. jQuery también trae `jquery.min.map` (134.755 B); Select2 y SweetAlert2 no traen mapas.
- **Idioma:** Select2 no carga archivo de idioma; `index.js` traduce solo «No se encontraron resultados». Summernote no recibe la opción `lang`: sus ayudas de la barra salen en inglés [inferido]. Existe `lang/summernote-es-ES.min.js` (5.348 B).
- **No verificado:** el texto de cada licencia (se toma la que declara npm) y las rutas exactas que la hoja de Summernote pide.

### E4. Orden de carga y `index.js` [verificado]

- `index.js` usa jQuery solo en cuatro funciones: `initThemeToggle` (líneas 80-83), `initPlugins` (91-148), `initPedidoForm` y `initProductManager`. Las dos últimas corren solo si existe `#pedidoForm`. **Con dos comprobaciones, `index.js` funciona sin jQuery** en el resto de las páginas [derivado].
- Al cambiar de tema, destruye el editor y vuelve a ejecutar `initPlugins`: el texto del editor tiene que sobrevivir (se prueba).
- `static/css/index.css` sobrescribe estilos de Select2 y Summernote para el modo oscuro: las hojas de las librerías deben seguir **antes**.

### E5. El error de «Registrar pago» (AUD-05-009) [verificado]

`pago_form.html:145-156` llama a `$(document).ready` dentro del contenido, antes de que exista jQuery: falla con «$ is not defined» y **no se ejecuta nunca**. El selector igual funciona porque `index.js` inicializa todo `.select2`. Por lo tanto, **borrar el script no cambia nada visible** [derivado]. Moverlo después de jQuery haría que empezara a correr: reinicializaría el selector con «Buscar pedido...» y perdería el texto en español de «sin resultados» [inferido].

### E6. Bloqueo de doble envío, indicador y confirmación (AUD-04-001) [verificado]

- **Todos los formularios que escriben ya tienen bloqueo con indicador:** `data-bloquear-envio` (cliente, producto, cotización, conversión, pago, cambios de estado, eliminar, reabrir, confirmaciones y respaldar) y el script propio de la 00-07 en `pedido_form.html`. La creación rápida de cliente y de producto deshabilita su botón y muestra «Guardando...».
- **El texto del hallazgo está superado:** dice que `index.js` solo maneja `btn-submit-pedido`, y ese identificador ya no existe en ninguna plantilla.
- **Hueco en «Restaurar BD»:** el aviso de SweetAlert2 cuelga del `click` de un botón `type="button"` (`restaurar_bd.html:61-96`). El formulario tiene un solo campo de texto y ningún botón de envío, así que **pulsar Enter en ese campo probablemente envía sin mostrar el aviso ni el indicador** [inferido del estándar HTML; **no probado**]. El servidor sigue exigiendo la palabra `RESTAURAR` (04-04).
- **Confirmaciones:** eliminar y reabrir son páginas de confirmación; «Restaurar BD» es el único diálogo. Los mensajes de éxito no se muestran (`DESIGN.md`).

### E7. Lo que la política estricta de la 08-08 va a encontrar [verificado]

| Qué | Dónde | ¿Se arregla con `nonce`? |
| :-- | :---- | :----------------------- |
| `<script>` en línea | `login.html`, `restaurar_bd.html`, `pago_form.html`, `pedido_form.html`, `producto_form.html` | sí |
| `onchange`, `onclick`, `onkeydown` que **`index.js` genera** en la tabla de ítems (`renderTable`, líneas 617-625) | pedido y cotización | **no**: hay que cambiarlos |
| `onclick="window.print()"` y `location.reload()` | `pago_detail.html:24`, `pedido_detail.html:18`, `500.html:24` | **no** |
| `<style>` que inyecta SweetAlert2 (archivo `all`) | «Restaurar BD» | no sin configuración [inferido] |
| Atributos `style` que Summernote y Select2 puedan escribir como texto | formularios | **No verificado**: la 08-08 los prueba con la política aplicada |

### E8. El contenido del editor y su limpieza [verificado]

- La barra ofrece negrita, cursiva, borrar formato, viñetas y números. No tiene vista de código, imágenes ni enlaces; arrastrar está apagado y al pegar solo entra texto plano.
- `pedidos/sanitizar.py` deja `p`, `br`, `b`, `strong`, `i`, `em`, `ul`, `ol` y `li`, sin atributos (RDA-020). Se aplica al guardar (`forms.py`: detalles de pedido y cotización, descripción de producto) y al mostrar (`|html_seguro`). El PDF y el listado de productos usan `striptags`.
- **Consecuencia:** mientras el editor produzca esas etiquetas, nada cambia en la base ni en el PDF. La vista de código de los dos CVE no está disponible y el servidor limpia igual: la exposición es baja [inferido].

### E9. Pruebas que afirman las direcciones o el comportamiento de hoy [verificado]

| Archivo | Qué fija |
| :------ | :------- |
| `pedidos/tests/test_parciales.py` | `HEAD_BASE`, `SCRIPTS_BASE` y `SCRIPTS_ACCESO` con las URL de CDN exactas; `CabezaTests` |
| `pedidos/tests/test_bloqueo_envio.py` | `data-bloquear-envio` por ruta; el script de la 00-07; `bloquearBoton(document.getElementById('btn-alerta-restaurar')` en el HTML de «Restaurar BD»; las funciones de `index.js` |
| `pedidos/tests/test_plantillas_y_estaticos.py` | G1 a G32: cada `{% static %}` existe, `collectstatic` con manifiesto y direcciones con huella (G22), huella de `tailwind.css` (G17) |
| `pedidos/tests/test_csp.py` | Lista de servidores externos; no necesita cambios |
| `pedidos/tests/test_sanitizacion_html.py` | La limpieza; no cambia si el editor no cambia |

No hay pruebas de navegador: el comportamiento de JavaScript se revisa con Playwright.

### E10. Cómo se sirven los estáticos [verificado]

- `ManifestStaticFilesStorage` solo con `SEGURIDAD_PRODUCCION=True`. Una referencia rota dentro de un CSS o JS hace fallar `collectstatic`.
- En producción, `/static/` responde con `Last-Modified` y **sin `Cache-Control` ni `ETag`**; el navegador revalida y recibe 304 (≈155 ms, una muestra) [evidencia 08-06, P5 y P6].
- `.gitattributes` solo fija el fin de línea de `requirements.txt` y `tailwind.css`: un archivo de terceros puede cambiar de bytes al pasar por Windows y romper una comparación de huellas [inferido].

## Alcance

Una sola entrega (D1 = B), trabajada en dos bloques con la suite entre ambos.

### Bloque A · Sin CDN

1. jQuery, Select2 y Summernote (con su fuente) en `static/vendor/`, con **las mismas versiones y los mismos bytes** (D2, D4).
2. SweetAlert2 se retira y «Restaurar BD» confirma con un diálogo propio que **también detiene el Enter** (D7).
3. `base.html`, `_head.html` y `login.html` usan `{% static %}`. El orden y las páginas que cargan cada cosa no cambian en este bloque.

### Bloque B · Cada página carga lo suyo

4. Bloques en `base.html` para que cada formulario pida sus librerías (D8); el acceso deja de cargar jQuery.
5. `index.js` comprueba jQuery antes de usarlo (D9).
6. AUD-05-009 (D11) y los manejadores en línea de la tabla de ítems (D10).
7. Selector de unidad nativo (D5) y ayudas del editor en español (D14).

### Costo, riesgo y esfuerzo por librería

| Librería | Recomendado | Costo en el repositorio | Riesgo | Esfuerzo |
| :------- | :---------- | :---------------------- | :----- | :------- |
| jQuery | Mantener, autoalojada | 87.533 B | Bajo: mismos bytes | Bajo |
| Select2 | Mantener (quitarla solo de «unidad») | 89.427 B | Bajo | Bajo |
| Summernote | Mantener, autoalojada | 231.196 B (más 456.334 B si exige el mapa) | Medio: fuente y mapa | Bajo a medio |
| SweetAlert2 | **Retirar** | 0 (hoy: 79.003 B por página) | Bajo: una pantalla de superusuario | Bajo |

Con lo recomendado son **408.156 B** nuevos en el repositorio (864.490 B con el mapa) [derivado]; en `staticfiles/`, cerca del doble porque se guardan la copia original y la con huella [inferido]: menos del 0,5 % de los 512 MiB.

### HTMX, Alpine.js y Chart.js

RDA-016 pide evaluarlas aquí. **No encontré un problema concreto del proyecto que las pida** (D15): la creación rápida ya se resuelve con `fetch`, los gráficos son SVG generados en el servidor y las interacciones pequeñas ya están en `index.js`. Alpine.js, en su versión normal, además chocaría con la política estricta [inferido].

## Fuera de alcance

- Cambiar de versión de una librería (salvo que D4 o D6 lo decidan).
- Aplicar la política estricta y poner `nonce` (08-08).
- Cambios visuales (Épica 15; 15-09 aplica los estilos a lo que se decida aquí).
- El candado de precio y AUD-05-005 (D13); AUD-05-004, 05-014, 05-019, 05-028, 05-029 y 05-030.
- El resto del código muerto de `index.js` (modal de confirmación del detalle y bloqueo de `btn-submit-pedido`).
- Reglas de negocio, modelos, formularios de Django y vistas (salvo lo que pida D8).

## Quién hace qué

| Desarrollador | Agente |
| :------------ | :----- |
| Aprobar el inicio, resolver D1 a D15 y dar la consulta previa | Pruebas en rojo, código, documentos y bitácora |
| `pnpm add` de las librerías (si D2 = A) y `python scripts/compilar_css.py` | Script de copia y guardias |
| Revisión contra la réplica, commit, etiqueta, despliegue y día 0 | Revisión con Playwright en el 8001 |
| `.claude/mcp/playwright.config.json` y los documentos protegidos | Proponer sus textos |

## Consulta previa

| Qué | De dónde | Licencia | Peso | Comprobación |
| :-- | :------- | :------- | :--- | :----------- |
| `jquery@3.7.1` (dependencia de desarrollo, D2) | npm | MIT | 1,25 MB desempaquetado | `sha512-m4avr8yL8kmFN8psrbFFFmB/If14iN5o9nw/NgnnM+kybDJpRsAynV2BsfpTYrTRysYUdADVD7CkUUizgkpLfg==` |
| `select2@4.1.0-rc.0` | npm | MIT | 0,85 MB | `sha512-Hr9TdhyHCZUtwznEH2CBf7967mEM0idtJ5nMtjvk3Up5tPukOLXbHUNmh10oRfeNIhj+3GD3niu+g6sVK+gK0A==` |
| `summernote@0.8.18` | npm | MIT | 8,15 MB | `sha512-VlwBaNm9vSYMYXvO2f3UCUmY0Gm8jxLcBn+D08aX3pKs4x2vAoyQ4DcDQ6D+PchQiLrf86AGQVfVu56F4aP3ug==` |
| `package.json` y `pnpm-lock.yaml` | — | — | — | Archivos de configuración |
| `.gitattributes`: `static/vendor/** -text` | — | — | — | Archivo de configuración; evita que Git cambie los bytes |
| Archivos nuevos en `static/vendor/`, `static/js/` y `templates/partials/` | — | — | — | — |

Las librerías solo ocupan `node_modules/` del PC (≈10,2 MB [derivado]); el servidor no usa Node. No suman importaciones de Python ni arranque en frío.

**Sin D2 = A**, el desarrollador descarga a mano los archivos de la tabla E3 y anota su SHA-256.

## Decisiones

**Resueltas el 2026-12-23 [dicho]: D1 = B (no era la recomendada) y D2 a D15 = A.** Con D1 = B se acepta que un retroceso deshace todo junto. Con D3 = A, el «SRI» del alcance 10 de la definición queda reemplazado. Con D11 = A, AUD-05-009 se resuelve borrando el script y no moviéndolo.

### D1 · ¿Una parte o dos?

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** dos partes con su despliegue: A sin CDN, B carga por página | Si algo falla se sabe cuál cambio fue; A no toca cómo arrancan los formularios que crean pedidos y pagos | Dos días 0 |
| B: una sola | Un despliegue | Mezcla origen de archivos, orden de carga y manejadores; retroceso de todo |
| C: tres (la confirmación de restaurar aparte) | Aún más aislado | Un despliegue por una pantalla que casi no se usa |

### D2 · ¿Cómo se obtienen y se versionan los archivos?

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** `pnpm add -DE` con versión exacta y un `scripts/copiar_librerias.py` que copia los archivos a `static/vendor/`, versionados en Git | El archivo de bloqueo verifica cada paquete; actualizar se repite igual; sigue RDA-010 | Cambia `package.json`; más peso en `node_modules/` |
| B: descarga a mano desde jsDelivr y SHA-256 anotado | Sin tocar `package.json` | La integridad depende de hacerlo bien a mano |
| C: descarga a mano desde las publicaciones de GitHub | Ídem B, desde el origen del autor | Ídem B; las rutas cambian entre proyectos |

En las tres, una guardia compara el SHA-256 de cada archivo de `static/vendor/` con un manifiesto versionado.

### D3 · ¿Atributo `integrity` (SRI)?

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** sin `integrity`; la integridad la dan el archivo de bloqueo, la guardia de huellas y la huella en el nombre | Nada que mantener a mano; el SRI protege de un tercero que altera el archivo, y ya no hay tercero | La definición (alcance 10) dice «librerías locales con SRI» |
| B: `integrity` calculado por una etiqueta propia sobre el archivo recolectado | Cumple al pie de la letra | Código nuevo; `collectstatic` puede reescribir CSS y romper una huella escrita a mano |

### D4 · ¿Qué versiones?

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** las de hoy (3.7.1, 4.1.0-rc.0 y 0.8.18) | Mismos bytes: cualquier diferencia es del alojamiento | Se quedan una versión candidata y dos CVE de baja exposición (E8) |
| B: subir a lo último (jQuery 3.8.0, Select2 4.2.0, Summernote 0.9.1) | Sin avisos conocidos | Cambia el comportamiento en la misma iteración; jQuery 4 queda fuera: no está probado con estas librerías |

Si interesa subir, mejor en una iteración aparte, con las pruebas de flujo de esta.

### D5 · Select2

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** mantener en cliente, pedido y producto del ítem; «unidad» pasa a selector nativo | Una pantalla menos con la librería; 3 opciones no necesitan buscador | Cambia el aspecto de un campo |
| B: mantener en todas | Sin cambios | Carga 89 KB por 3 opciones |
| C: reemplazar por selector nativo en todas | Se va una librería | Se pierde la búsqueda entre 872 clientes (dato del 2026-11-27) |

### D6 · Summernote

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** mantener, autoalojada | Mismo HTML, misma limpieza, sin dependencia nueva | 194 KB y jQuery |
| B: editor propio con `contenteditable` | Sin librería | Código nuevo sobre `execCommand`, obsoleto; riesgo en el texto de los pedidos |
| C: área de texto simple | Lo más liviano | Se pierden negrita y listas; lo guardado mostraría etiquetas al editar |
| D: otra librería | — | Dependencia nueva sin un problema que la pida; no se propone |

### D7 · SweetAlert2 y la confirmación de restaurar

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** retirarla; `<dialog>` nativo, con «Cancelar» enfocado, que cierra con Escape e intercepta el `submit` (también el Enter) | Sin 79 KB ni dependencia; cumple «modal» de `DESIGN.md` | Unas decenas de líneas propias |
| B: `window.confirm()` | Casi sin código | Sin estilo; el navegador permite silenciarlo |
| C: quitar el diálogo y dejar la palabra escrita y el aviso en la página | Lo más simple | `DESIGN.md` pide confirmar en un modal |
| D: autoalojar SweetAlert2 11.26.28 | Se ve igual | 79 KB para una pantalla; su `<style>` complica la 08-08 |

### D8 · ¿Cómo declara cada página sus librerías?

Un `{% block %}` escrito dentro de un parcial incluido **no se puede redefinir** desde la plantilla hija, así que las hojas salen de `_head.html`.

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** bloques en `base.html` (`estilos_librerias` antes del `_head` y `librerias` antes de `index.js`) y un parcial por librería | Se ve en la plantilla; sin tocar vistas | Cada formulario repite dos o tres líneas |
| B: variables de contexto puestas por las vistas | Un solo lugar en `base.html` | Toca vistas; un olvido rompe el editor sin error |
| C: que `index.js` cargue las librerías cuando las necesita | Sin tocar plantillas | Complica el orden y la política estricta |

### D9 · ¿Cómo se ordena `index.js`?

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** sigue siendo un archivo, con comprobación de jQuery; lo nuevo de una pantalla va en archivo propio; se quita la rama `CLONAR` (AUD-05-018) | Cambio mínimo sobre la lógica de pedidos | Todas las páginas descargan código que no usan (es poco y queda en caché) |
| B: dividir en base, ítems y editor | Cada página descarga menos | Mueve unas 900 líneas sin pruebas de navegador automáticas |

### D10 · Scripts y manejadores en línea

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** ahora, solo lo que esta iteración toca: los manejadores de `renderTable` pasan a `addEventListener` (y el nombre y la unidad del ítem se escriben como texto, no como HTML), «Restaurar BD» a un archivo y `pago_form` según D11; el resto en la 08-08 | Deja fuera de la 08-08 lo que no se arregla con `nonce` en la tabla de ítems | La 08-08 aún cambia `window.print()` y `location.reload()` |
| B: todo ahora | La 08-08 solo aplica la política | Toca el acceso y el pedido sin necesitarlo |
| C: todo en la 08-08 | Parte B más corta | La 08-08 mezcla política y lógica de ítems |

### D11 · AUD-05-009

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** borrar el script | Sin cambio visible (E5); quita un script en línea | Se aparta de la propuesta anotada el 2026-12-23 |
| B: llevarlo a un archivo después de jQuery (la propuesta anotada) | Respeta lo anotado | Empieza a correr: cambia el texto del selector y puede perder «No se encontraron resultados» |

### D12 · ¿Qué falta para cerrar AUD-04-001?

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** «indicador» = el de hoy en cada escritura; «confirmación visible» = que el diálogo de restaurar no se pueda saltar | Cierra lo que de verdad falta (E6) | Si «confirmación» quería decir mensaje de éxito, no queda cubierto |
| B: además, mensaje de éxito después de guardar | El usuario ve que se guardó | Contradice `DESIGN.md`; toca vistas y AUD-05-004 |
| C: cerrarlo con lo que hay | Nada que hacer | Deja el hueco del Enter |

### D13 · AUD-05-005 (precio que parte en 0)

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** fuera; en las pruebas de flujo se reproduce con un producto inventado en $0 y se anota | No mezcla comportamiento del precio con el cambio de librerías | La épica no tiene iteración para él ni para el candado |
| B: dentro, como parte C | Se cierra | Se rehace con el candado (necesita RDA) |

### D14 · Ayudas en inglés del editor

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** en la parte B, `lang/summernote-es-ES.min.js` y `lang: 'es-ES'` | Cumple el español de `AGENTS.md`; también lo lee un lector de pantalla | 5.348 B y un archivo más en los formularios |
| B: dejarlo | Sin cambios | Quedan textos en inglés |

### D15 · HTMX, Alpine.js y Chart.js

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** ninguna; se anota en la RDA-033 | Sin dependencias | — |
| B: evaluar una para un caso que tú indiques | Responde a una necesidad real | Requiere consulta y su propia RDA |

## Supuestos

- **S1.** Los archivos `dist/` del paquete de npm son los mismos que sirve jsDelivr. Se comprueba comparando el tamaño con la tabla E3.
- **S2.** El mapeo de `/static/` de PythonAnywhere sirve `.eot`, `.ttf`, `.woff` y `.woff2`.
- **S3.** El servidor de pruebas permite revisar «Restaurar BD» con el superusuario de `pruebas.md`, 11.9.

## Pasos

### Bloque A

1. Línea base: suite en verde y, con Playwright, conteo de peticiones de acceso, listado y «Nuevo pedido» (antes).
2. Pruebas en rojo G33 a G36.
3. `pnpm add -DE` (desarrollador), `scripts/copiar_librerias.py`, `static/vendor/` y su manifiesto; `.gitattributes`.
4. `_head.html`, `base.html` y `login.html` con `{% static %}`; actualizar `test_parciales.py`.
5. Diálogo de «Restaurar BD» y su archivo; actualizar `test_bloqueo_envio.py`.
6. Suite completa entre los dos bloques.

### Bloque B

7. Pruebas de caracterización (qué carga cada ruta) y G37 a G39 en rojo.
8. Bloques y parciales de librerías; quitar `con_librerias`; acceso sin jQuery.
9. Comprobaciones en `index.js`, `renderTable` con delegación y rama `CLONAR` fuera.
10. D11, D5 y D14.
11. Suite del bloque B.
12. `python scripts/compilar_css.py`, lista de Playwright y `/mcp` (desarrollador).
13. Suite, `check`, `makemigrations --check --dry-run`, flujos F1 a F7 en claro y oscuro, a 360 y 1280, medición, mutaciones y bitácora.

## Pruebas en rojo

| Guardia | Comprueba | Hoy |
| :------ | :-------- | :-- |
| **G33** | Ninguna plantilla HTML (salvo la del PDF) tiene `<script src>` ni hoja de estilos de otro dominio | falla |
| **G34** | Cada archivo de `static/vendor/` coincide con el SHA-256 del manifiesto y la versión con `package.json` | falla |
| **G35** | Ninguna plantilla ni script propio usa `Swal` | falla |
| **G36** | «Restaurar BD» tiene el diálogo y su script intercepta el `submit` | falla |
| **G37** | Por ruta: qué librerías pide cada página (la tabla E2) | falla |
| **G38** | `index.js` no genera atributos `on…=` | falla |
| **G39** | `pago_form.html` no usa `$` en línea | falla |

Además, G22 ya cubre que `collectstatic` con manifiesto funcione: si la hoja o el script de Summernote referencian un archivo que falta, falla en tu PC y no en el servidor.

**Cambian a propósito:** `test_parciales.py` (direcciones y `CabezaTests`) y `test_bloqueo_envio.py` (la línea de «Restaurar BD»).

### Pruebas de flujo (Playwright en el 8001, datos inventados)

| Flujo | Qué se hace |
| :---- | :---------- |
| F1 | Nuevo pedido: buscar cliente, creación rápida de cliente y de producto, agregar, editar y quitar ítems, editor con negrita, lista y pegado, cambio de tema con texto escrito, abono inicial y guardar. Se revisa que lo guardado tenga solo las etiquetas permitidas |
| F2 | Editar ese pedido (los ítems se cargan) |
| F3 | Nueva cotización, editarla y convertirla |
| F4 | Producto nuevo con descripción y editarlo |
| F5 | Pago desde el detalle, desde el menú (con selector) y editarlo |
| F6 | «Restaurar BD»: Cancelar, Escape y Enter. **No se restaura nada** |
| F7 | Acceso, panel y listados: sin errores en consola y ninguna petición fuera de `127.0.0.1` |

El agente no puede subir archivos con Playwright, así que F6 con archivo elegido lo hace el desarrollador en local, con un `.sql` de prueba que la aplicación rechace. También le toca confirmar **en la versión de hoy** si el Enter se salta el aviso (E6).

## Criterios de aceptación

### Sin CDN (bloque A)

- [x] Ninguna página pide archivos a `cdn.jsdelivr.net` ni a `code.jquery.com` (en local).
- [x] Los archivos de `static/vendor/` tienen versión, licencia y SHA-256 anotados, y la guardia los verifica.
- [x] El editor, sus íconos y los buscadores se ven y funcionan como antes, en claro y oscuro (a 1280).
- [x] «Restaurar BD» muestra la confirmación también al pulsar Enter, y «Cancelar» no envía nada. (F6 en local, desarrollador; [evidencia](evidencia-08-frontend/evidencia-08-07.md), P1. En producción el diálogo no se abrió.)
- [x] Suite en verde, `check` sin errores y sin migraciones.
- [x] F1 a F7 hechos y anotados. (**Salvedades:** a 360 px solo se comprobó la carga, porque el menú fijo impide completar los flujos —anterior, AUD-06-001—; de F6 no se informó el modo ni el ancho.)

### Carga por página (bloque B)

- [x] Cada página carga solo lo de la tabla E2 (con D5); el acceso y los listados no cargan jQuery.
- [x] Cero errores en consola al cargar las pantallas revisadas, incluido «Ingresar pago».
- [x] La tabla de ítems funciona sin atributos `on…`: editar precio, Enter y quitar.
- [x] Suite en verde y F1 a F7 repetidos. (Con las mismas salvedades; suite 1.296 `OK`, 2 omitidas.)

## Medición contra la 08-01

| Medida | 08-01 (claro) | Hoy (08-06 B, local) | Con el bloque A | Con todo (lo que se despliega) |
| :----- | :------------ | :------------------- | :-------------- | :-------------- |
| «Nuevo pedido»: peticiones | 17 | 13 | 12 [inferido] | 12 más el idioma, si D14 = A |
| «Nuevo pedido»: KB transferidos / descomprimidos | 658,4 / 1.374,8 | sin medir | se mide | se mide |
| Listado: peticiones | 17 (603,4 / 1.319,8 KB) | 13 | 12 [inferido] | 7 [derivado] |
| Listado: librerías de otros dominios (KB transf. / descompr.) | 107,4 / 449,6 | las mismas [inferido] | 0 | 0, y **ninguna librería** |
| Acceso: peticiones | 12 (jQuery: 30,7 / 87,5 KB) | 8 | 8, con jQuery local | 7, sin jQuery |

- **En producción (2026-12-23, sin caché, modo oscuro) [captura]:** listado 6 solicitudes y 104 / 304 kB (en la `v8.7`, 13 y 211 kB transferidos); «Nuevo pedido» 14 (2 `data:`) y 223 / 720 kB. Con caché, compresión y `Cache-Control`: no informados ([evidencia](evidencia-08-frontend/evidencia-08-07.md), P6 y P7). El riesgo 4 sigue sin medir.
- El conteo sale de `browser_network_requests`: la API de rendimiento no ve todo (08-01). La 08-01 no muestra la fuente de Summernote entre sus 5 archivos de jsDelivr; hay que contarla.
- **Ojo con la caché:** jsDelivr deja guardar una versión fija por mucho tiempo; PythonAnywhere no manda `Cache-Control`, así que cada librería autoalojada puede sumar una revalidación por página [inferido]. En el día 0 se miden la carga de «Nuevo pedido» sin caché y con caché, y si vienen comprimidos. La 08-09 compara con el método congelado.

## Cambios en la documentación operativa

- `docs/operacion/despliegue.md`: sección **3.32**, un solo despliegue.
- `docs/operacion/pruebas.md`, sección 11: retirar los dos orígenes que quedan y anotar F1 a F7.
- `docs/operacion/`: cómo actualizar una librería (versión, script, manifiesto y flujos).
- `_planificacion/00_producto/decisiones.md`: RDA-033.
- `auditoria-tecnica.md`: estados de AUD-03-005, 05-009, 04-001 y 05-018.

## Textos propuestos para documentos protegidos

Los edita el desarrollador. **Aplicados en `11fe18f` (2026-12-23).**

| Archivo y sección | Hoy | Propuesto | Por qué; si no se hace |
| :---------------- | :-- | :-------- | :--------------------- |
| `AGENTS.md`, 4, «Interfaz» | «estilos con Tailwind CSS v3 compilado, jQuery, Select2, Summernote y SweetAlert2.» | «estilos con Tailwind CSS v3 compilado; jQuery, Select2 y Summernote, autoalojados en `static/vendor/` y cargados solo en las páginas que los usan.» | Un agente creería que se usa SweetAlert2 y el CDN |
| `AGENTS.md`, 4, «Herramientas de Node» (si D2 = A) | «`package.json` tiene cuatro dependencias de desarrollo: …» | «… tiene siete: las cuatro anteriores y `jquery`, `select2` y `summernote`, que `scripts/copiar_librerias.py` copia a `static/vendor/`.» | La cuenta queda mal y las librerías se editarían a mano |
| `AGENTS.md`, 5, comandos (si D2 = A) | — | `# Copiar las librerías a static/vendor/ (tras cambiar su versión)` y `python scripts/copiar_librerias.py` | Nadie sabría cómo actualizarlas |
| `AGENTS.md`, 8, regla 17 | «No se agregan recursos nuevos desde CDN.» | «Ningún recurso se carga desde un CDN ni desde otro dominio.» | El texto permite dejar los que había |
| `README.md`, línea 35 | «**JavaScript, jQuery, Select2, Summernote y SweetAlert2:** … y avisos modales.» | «**JavaScript, jQuery, Select2 y Summernote, servidos por la propia aplicación:** … y avisos y confirmaciones propios.» | Describe una librería que ya no está (si D7 ≠ D) |
| `DESIGN.md`, 5, «Selectores con búsqueda» (si D5 = A) | «Select2 para clientes, pedidos y productos.» | «Select2 para buscar clientes, pedidos y productos; las listas cortas usan el selector nativo.» | Alguien lo pondría en listas de tres opciones |

## Despliegue, día 0, retroceso y evidencia

**Antes (en tu PC):** `compilar_css.py`, suite, `check`, `check --deploy` de producción, `makemigrations --check --dry-run`, `git status --short` vacío, etiqueta anotada y `git push`. `git diff --stat` contra la etiqueta anterior sale vacío en `requirements.txt` y `pedidos/migrations`.

**En el servidor, seguidos y sin pausa:**

```bash
git fetch origin --tags
git checkout v8.8-librerias-locales
git describe --tags
python manage.py collectstatic --noinput
```

y un solo **Reload**. Si `collectstatic` falla, **no recargues**: retrocede. Entre el checkout y el Reload, una plantilla nueva puede pedir un archivo que el manifiesto en memoria no conoce y responder 500 [inferido].

**Día 0, sin escribir datos de prueba:**

- «Nuevo pedido» (buscar, agregar y quitar un ítem, escribir en el editor, **sin guardar**), «Ingresar pago» (abrir el selector), producto (abrir), «Restaurar BD» (abrir el diálogo y **cancelar**), claro, oscuro y teléfono.
- Un listado y el acceso: sin librerías en la pestaña Red y sin errores en la consola.
- `server.log`: un solo `Starting uWSGI`, sin `Missing staticfiles` y el mismo conteo de `nivel=ERROR`.

**Evidencia** (`evidencia-08-frontend/evidencia-08-07.md`, sin nombres ni montos): líneas de `collectstatic`, `du -sh staticfiles` antes y después, peticiones y KB de «Nuevo pedido» con y sin caché, `Content-Encoding` y `Cache-Control` de un `.js` de `vendor/`, `aplicacion_lista` y `nivel=ERROR`.

**Retroceso:** `v8.7-iconos-svg`. Siempre `git checkout`, `collectstatic --noinput` (**obligatorio**), `check` y Reload. No hay datos que deshacer. Volver a la `v8.7` vuelve a pedir archivos a los CDN.

**Playwright (lo edita el desarrollador), antes de los flujos finales:** quitar `https://cdn.jsdelivr.net` y `https://code.jquery.com` de `.claude/mcp/playwright.config.json` y reconectar con `/mcp`. La lista queda solo con el servidor local. Para probar la versión anterior hay que volver a agregarlos. No leí ese archivo: la lista sale de `pruebas.md`.

## Riesgos

| # | Riesgo | Qué lo contiene |
| :- | :----- | :-------------- |
| 1 | Un formulario de pedido queda sin editor o sin buscador y **no muestra error** | G37, F1 a F5 y el día 0 |
| 2 | `collectstatic` falla en el servidor por una fuente o un mapa | G22; no recargar si falla |
| 3 | Los íconos del editor no se ven (ruta de su fuente) | Revisión en pantalla y pestaña Red |
| 4 | Cargas repetidas más lentas por falta de `Cache-Control` | Medir en el día 0; si empeora, retroceder o proponer el ajuste |
| 5 | Git cambia los bytes de un archivo de terceros | `.gitattributes` y G34 |
| 6 | La delegación de la tabla de ítems cambia un precio o una cantidad | F1 a F3, revisando el total guardado |

## Contradicciones y avisos

1. La definición (alcance 7) cita `pedidos/static/pedidos/js/index.js`; desde la 08-02 es `static/js/index.js`.
2. AUD-04-001 dice que `index.js` solo maneja `btn-submit-pedido`: ese botón ya no existe.
3. La definición (alcance 10) pide «librerías locales con SRI»; D3 recomienda no usarlo.
4. La propuesta anotada para AUD-05-009 (moverlo) activaría un script que hoy nunca corre (E5, D11).
5. La definición deja en la Épica 08 AUD-05-005 y el candado de precio (ITM-03), y **ninguna iteración de la épica los cubre**. Hay que asignarlos o moverlos antes de cerrarla.
6. «Restaurar BD»: el aviso probablemente se salta con Enter (E6). Vale hoy, en producción.
7. Fuera de alcance, sin probar: en «Nuevo pedido», los campos de creación rápida están dentro del formulario principal; pulsar Enter en ellos podría guardar el pedido antes de tiempo. Queda anotado en el registro, sección 4.
8. `renderTable` escribe el nombre del producto como HTML: un nombre con etiquetas se interpretaría. Se corrige con D10 = A.

## Datos requeridos del cliente

Ninguno.

## Avisos para las siguientes

- **08-08:** quedan los scripts en línea del acceso, pedido y producto (`nonce` o archivo), los `onclick` de imprimir y recargar, los `style` del panel, estadísticas y Trabajo semanal, y probar Summernote y Select2 con la política aplicada.
- **08-09:** contar la fuente del editor y anotar el estado de la caché.
- **15-09:** `index.css` mantiene los ajustes de Select2 y Summernote; si D7 = A, el diálogo nuevo recibe sus estilos ahí.
