# Bitácora 08-03 · Parciales de plantilla (ejecución)

- **Fecha:** 2026-12-18
- **Agente:** Claude Code (Sonnet 5.5)
- **Iteración:** [08-03 · Parciales de plantilla](../../10_epicas/epica-08-frontend/iteracion-08-03-parciales-de-plantilla.md) · [redacción](bitacora-08-03-redaccion.md) · [evidencia 08-03](../../10_epicas/epica-08-frontend/evidencia-08-frontend/evidencia-08-03.md)
- **Estado final:** En revisión (ejecutada en local, pasos 0 a 25; sin commit, etiqueta ni despliegue)
- **Marcas:** [consola] salida de un comando que corrí; [captura] lo medido con Playwright MCP en el 8001; [derivado] cálculo sobre lo anterior; [inferido] deducción no comprobada; [dicho] lo afirmó el desarrollador; [verificado en documentos] lo leí en un archivo. Nada de producción figura como verificado.

## Resumen

Se crearon siete parciales en `templates/partials/` (`_head`, `_nav`, `_nav_item`, `_mensajes`, `_paginacion`, `_estado_vacio` y `_confirmacion_post`) y se reemplazó con `{% include %}` el código repetido de `base.html`, `login.html`, cinco listados y cuatro páginas de eliminar: **34 includes literales**, `base.html` de 332 a 75 líneas. Las pruebas se escribieron primero (40 nuevas: C1 a C7 verdes desde el principio, G5 a G11 y R1 a R3 en rojo por la razón correcta) y los parciales entraron de a uno con las pruebas en verde después de cada uno. Suite de 1.184 a **1.224 pruebas `OK`** (2 omitidas), sin migraciones y sin tocar `static/`, `settings.py`, vistas ni modelos. El HTML normalizado de 21 pantallas es **idéntico** en 20 (el acceso difiere solo por la configuración de Tailwind unificada, D3 = A), las consultas por pantalla son las mismas y las 40 revisiones con Playwright (diez pantallas × 2 anchos × 2 modos) coinciden antes y después. M1 a M7 en rojo y deshechas.

**Autorización recibida [dicho, 2026-12-18]:** inicio aprobado y consulta previa dada (editar `templates/base.html` y `templates/registration/login.html` y crear `templates/partials/`); S1 a S8 confirmados.

## Decisiones (registradas)

| Decisión | Elegida [dicho, 2026-12-18] | Cómo quedó |
| :------- | :-------------------------- | :--------- |
| **D1** | **B**: siete parciales (`_head`, `_nav`, `_nav_item`, `_mensajes`, `_paginacion`, `_estado_vacio`, `_confirmacion_post`) | Se difieren `_header` (sin origen), `_footer` y `_campo_formulario` |
| **D2** | **B**: `_nav.html` + `_nav_item.html`, sin `only` | 16 `{% include %}` de `_nav_item` y el panel de control escrito en `_nav.html` |
| **D3** | **A**: `_head.html` con la configuración de Tailwind una sola vez | Versión de la base (con `border-dark`); parámetro `con_librerias` solo en la base |
| **D4** | `v8.2-parciales-plantilla`, desplegada sola | Sin `collectstatic` (`static/` sin cambios); `despliegue.md` 3.26 |
| **D5** | **A**: diez pantallas | 40 revisiones antes y 40 después (ver más abajo) |
| **D6** | **B**: `\|urlencode`, sin `orden` | R1 a R3 escritas en rojo y en verde con `_paginacion.html` |
| **D7** | **A**: `restaurar_bd.html` no se toca | AUD-05-004 sigue abierto; `_mensajes.html` es solo el bloque de la base |

## Desvíos de lo redactado (los declaro)

1. **`_estado_vacio.html` usa `texto` para el título de la presentación «completa»** (la iteración decía `titulo`): `texto` es la frase principal en las tres presentaciones; `subtitulo`, `enlace_url` y `enlace_texto` solo en «completa».
2. **Hice las mutaciones M1 a M7** (la instrucción pedía M1 a M4; la iteración define las siete).
3. **La línea base del navegador (paso 3) se hizo mientras corría la suite de la línea base (paso 2)**, porque usan bases distintas; la medición de consultas y del HTML (paso 2) esperó a que terminara la suite (comparten `test_manzagrafica`). Ambas se completaron **antes de mover nada** (paso 6).
4. **Agregué una comparación que la iteración no pedía:** el HTML que entrega el servidor, normalizado (espacios, tokens y la hora de un registro), de 21 pantallas, antes y después. Es la prueba más fuerte de «se ve igual» y salió idéntica en 20.
5. **`base.html` y los parciales los escribí con la herramienta de escritura** (el `<aside>` de 217 líneas no cabía en un reemplazo seguro): el archivo de trabajo quedó con finales de línea LF; el índice de Git ya es LF, así que el diff no cambia por eso.

## Correcciones a lo que dije al redactar

- **Mi script de medición daba 0 consultas** en la primera corrida: el registro de consultas de Django (`queries_log`) tiene un tope y, lleno, deja de contar. Lo detecté (7 de 21 pantallas dando 0 no era creíble), lo corregí limpiando el registro antes de cada medición y repetí todo. Las cifras de este documento son las de las corridas corregidas.
- **La huella del DOM de «Nuevo pedido» no sirve** como comparación: el cuerpo lleva un campo oculto `token_envio` aleatorio que cambia en cada carga. Para esa pantalla valen el conteo de elementos, la altura, las hojas y el HTML del servidor normalizado (que ya excluye el token).
- **La huella de la lista de recursos sin ordenar es inestable** (la red entrega en distinto orden); desde la segunda combinación la ordeno. En el acceso comparé además el número de recursos (7) y las listas de red guardadas.
- **La «404» de mi script de medición es la página técnica de Django** (el `.env` local trae `DEBUG` activo): no representa la 404 propia. La 404 y la 500 propias las cubre la suite y no se ven en el 8001.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `templates/partials/_head.html`, `_nav.html`, `_nav_item.html`, `_mensajes.html`, `_paginacion.html`, `_estado_vacio.html`, `_confirmacion_post.html` | **Nuevos** (siete) |
| `templates/base.html` | De 332 a 75 líneas: incluye `_head` (con `con_librerias=True`), `_nav` y `_mensajes` |
| `templates/registration/login.html` | Incluye `_head`; conserva su `<title>`, su bloque `<style>` y su script del doble envío |
| `pedidos/templates/pedidos/pedido_list.html`, `cotizacion_list.html`, `cliente_list.html`, `producto_list.html`, `pago_list.html` | `_estado_vacio` y `_paginacion` en lugar del código repetido |
| `pedidos/templates/pedidos/cliente_confirm_delete.html`, `cotizacion_confirm_delete.html`, `pago_confirm_delete.html`, `producto_confirm_delete.html` | `_confirmacion_post` en lugar del formulario |
| `pedidos/tests/test_parciales.py` | **Nuevo:** C1 a C7 (27 pruebas) y R1 a R3 (3) |
| `pedidos/tests/test_plantillas_y_estaticos.py` | G5 a G11 (10 pruebas); `MINIMO_STATIC` de 6 a 4; el docstring ya no dice que no cubre `{% include %}` |
| `docs/operacion/despliegue.md` | Sección 3.26 nueva |
| `_planificacion/10_epicas/epica-08-frontend/evidencia-08-frontend/evidencia-08-03.md` | **Nuevo:** P1 a P6 |
| `_planificacion/10_epicas/epica-08-frontend/iteracion-08-03-…md`, `_planificacion/00_producto/registro-pendientes.md`, `auditoria-tecnica.md` | Estado, decisiones, resultado y notas |

**No se tocaron:** `static/`, `PedidosApp/settings.py`, vistas, modelos, migraciones, `requirements.txt`, `cotizacion_form.html`, `cotizacion_pdf.html`, `pedido_confirm_delete.html`, `restaurar_bd.html`, `AGENTS.md`, `DESIGN.md`, `README.md`, `_planificacion/README.md`, `.env`, `.claude/`, `.mcp.json`, respaldos ni PythonAnywhere. **Sin código nuevo en Python** (los únicos `.py` son pruebas).

## Verificación

### Línea base (antes de mover) [consola]

- `python manage.py test pedidos` → **1.184 pruebas, `OK`, 2 omitidas** (1.088 s).
- `check` sin problemas; `makemigrations --check --dry-run` → `No changes detected`; `check --deploy` (con `DEBUG=False`, `SEGURIDAD_PRODUCCION=True` y una clave generada que no se imprimió) solo `W005` y `W021`; `findstatic` de los tres estáticos en `static/`; `collectstatic --noinput --dry-run` → 133 archivos (130 del admin y 3 propios).
- **Consultas y tiempo** (21 pantallas con datos de las factorías; 15 rondas): de 0 (acceso) a 8 consultas (Trabajo Semanal); de 5 a 30 ms de mediana.

### Pruebas primero (pasos 4 a 6) [consola]

- **C1 a C7 pasaron antes de tocar nada** (30 pruebas con R1 a R3, que no son de caracterización). Para C2 la lista de recursos se copió de lo que dibuja el código de hoy.
- **En rojo por la razón correcta:** R1 a R3 (`Couldn't find '?page=2&amp;busqueda=Tom%20%26%20Jerry'`); G5 (0 includes, mínimo 34), G6 (mínimo 4 parciales sensibles), G7 (la carpeta no existía), G8 (la configuración de Tailwind aparecía en `base.html` y `login.html`), G9 (la base y el acceso repetían la cabeza), G10 (cinco listados con `next_page_number`) y G11 (`TemplateDoesNotExist` en cada parcial y el conjunto de contextos distinto del de la carpeta).

### Bloque C: un parcial a la vez [consola]

Después de cada parcial, C1 a C7 y las guardias correspondientes en verde:

| Paso | Parcial | Qué quedó en verde | Qué siguió en rojo (lo esperado) |
| :--- | :------ | :----------------- | :------------------------------- |
| 7 | `_head` | C2, G8, G9, G1 con `MINIMO_STATIC = 4` | el resto de parciales |
| 8 | `_nav` y `_nav_item` | C1, C7, el menú en G11 | `_mensajes`, `_paginacion`, `_estado_vacio` y `_confirmacion_post` |
| 9 | `_mensajes` | C3 y `test_contrato_error` | R1 a R3 |
| 10 | `_estado_vacio` | C5 | R1 a R3 |
| 11 | `_paginacion` | C4, R1 a R3, G10, `test_clientes_lista` (enlace exacto `?page=2&amp;busqueda=Alfa`) | G5, G6 y G7 por faltar `_confirmacion_post` |
| 12 | `_confirmacion_post` | C6, G5, G6, G7 y G11 | nada: 114 pruebas de los módulos vecinos `OK` |

- **Estructura (paso 13):** 34 `{% include %}` literales (20 en `templates/` y 14 en `pedidos/templates/`); ningún `tailwind.config` ni `next_page_number` en `pedidos/templates/`; `base.html` 75 líneas; siete archivos en `templates/partials/`.
- **Un tropiezo de sintaxis, corregido antes de probar:** un comentario `{# … #}` de varias líneas se imprimiría literal (Django solo admite `{# #}` en una línea); lo cambié a `{% comment %}`.

### Suite completa (paso 15) [consola]

`python manage.py test pedidos` → **1.224 pruebas, `OK`, 2 omitidas** (1.028 s) = 1.184 + 40 nuevas; **ninguna otra cambió de resultado.**

### HTML del servidor y consultas (pasos 2, 16 y 19) [consola]

- **HTML normalizado de 21 pantallas: 20 idénticas.** El acceso difiere solo en el bloque de la configuración de Tailwind (ahora la de la base: un comentario y el color `border-dark`, que el acceso no usa). **Todas las pantallas con menú, paginación, estado vacío o confirmación salen idénticas**, incluidos los enlaces de página de pedidos, productos y cotizaciones (sin búsqueda, el formato no cambia).
- **Consultas por pantalla: iguales en las 21** (0 el acceso; 2 a 8 las demás).
- **Tiempo de dibujo** (mediana de 15 rondas; una corrida «antes» y dos «después»): ruido. Ejemplos «antes» → «después 1» → «después 2» (ms): detalle de pedido 15,8 → 15,5 → 21,1; listado de pedidos 12,6 → 14,5 → 18,0; clientes 12,1 → 10,9 → 13,9; «Nuevo pedido» 30,3 → 26,0 → 32,6. Las dos corridas «después» difieren entre sí (hasta un 30 %) más que contra el «antes»: **no hay un costo medible de los 16 `{% include %}`** [derivado; equipo del desarrollador].
- **Peso del HTML:** +309 a +354 B en las pantallas con menú (+0,5 a +1,6 %, sin comprimir: espacios de los parciales) y +87 B en el acceso.

### Revisión de pantallas con Playwright MCP (pasos 3 y 16) [captura]

- **Quién y dónde:** el agente, contra `http://127.0.0.1:8001` y la base inventada `manzagrafica_e2e` (la siembra de la 08-01; no se volvió a sembrar), entrando por `/accounts/login/?next=/pedidos/lista/` con `E2E_USUARIO` y `E2E_CLAVE` (la clave no se leyó ni se pegó). No se envió ningún formulario de eliminar ni de restaurar; no se entró al panel, a «Respaldar BD» ni a «Restaurar BD». Capturas de lista de red solo dentro de `.playwright-mcp/`; no se copia nada de esa carpeta aquí.
- **Pantallas (D5 A):** acceso, detalle del pedido sembrado, listado de pedidos (página 2), Trabajo Semanal, «Nuevo pedido», clientes (página 2), productos (página 2), pagos (página 2), listado de pedidos sin resultados y la página de eliminar un cliente **solo con `GET`**; a 360 × 800 y 1280 × 800, claro y oscuro: **40 revisiones antes y 40 después**.
- **Qué se midió en cada una:** mayor `scrollHeight` entre todos los elementos, número de elementos y de hojas de estilo, recursos, clase `dark`, huella del `<body>`, el enlace con `text-primary` y el acordeón abierto, y los enlaces `page=` (total y visibles).
- **Resultado:** **coinciden las 40.** Mismas peticiones (7 el acceso y 12 las demás; una sola respuesta no 200 en cada lista, la redirección 302 de `cdn.tailwindcss.com`; las tres direcciones propias con 200 en las 20 listas de 1280 claro, 60 de 60), mismo mayor `scrollHeight`, mismos elementos y hojas, mismo enlace activo y mismo acordeón abierto, y misma huella del DOM (si fue estable) **salvo «Nuevo pedido»** (token aleatorio, ver arriba).

| Pantalla | Mayor `scrollHeight` 360 / 1280 | Elementos | Hojas | Enlace activo y acordeón | Enlaces de página (total/visibles) |
| :------- | :------------------------------ | :-------- | :---- | :----------------------- | :--------------------------------- |
| Acceso | 800 / 800 | 56 | 5 | — | — |
| Detalle de pedido | 3.006 / 1.209 | 285 | 7 | ninguno | — |
| Pedidos, página 2 | 2.144 / 1.349 | 392 | 7 | «Listado Pedidos» en `menu-pedidos` | 2/2 a 1280; **2/0 a 360** |
| Trabajo Semanal | 6.064 / 3.600 | 571 | 8 | «Trabajo Semanal» en `menu-pedidos` | — |
| Nuevo pedido | 1.120 / 800 | 1.513 | 7 | «Nuevo Pedido» en `menu-pedidos` | — |
| Clientes, página 2 | 3.009 / 1.393 | 379 | 7 | «Directorio Clientes» en `menu-clientes` | 2/2 |
| Productos, página 2 | 2.859 / 1.645 | 375 | 7 | «Listado Productos» en `menu-productos` | 2/2 |
| Pagos, página 2 | 1.946 / 1.276 | 382 | 7 | «Listado Pagos» en `menu-pagos` | 2/2 |
| Pedidos sin resultados | 1.550 / 800 | 204 | 7 | «Listado Pedidos» en `menu-pedidos` | — |
| Eliminar un cliente (`GET`) | 1.235 / 800 | 158 | 7 | ninguno | — |

(Idénticos antes y después, en claro y oscuro.)

- **El defecto de la paginación se conserva, y ahora está medido:** a 360 px, la paginación de pedidos tiene 2 enlaces y **0 visibles**; a 1280 px, 2 visibles. El pie de clientes, productos y pagos sí se ve a 360 px (2/2).
- **Consola:** 0 errores propios; solo el aviso de Tailwind CDN (y, en el acceso, el aviso de que no hay acordeones). La 404 y la 500 propias **no se ven en el 8001**: lo cubre la suite.
- **Servidor 8001 apagado** (`curl` → `000`) y **navegador cerrado**. El servidor se levantó dos veces.

### Mutaciones (paso 17) [consola]; cada una en rojo y deshecha con la herramienta de edición

| Mutación | Qué se vio en rojo |
| :------- | :----------------- |
| **M1** `'partials/_hed.html'` (nombre mal escrito) en `base.html` | G5: «`partials/_hed.html` no se puede cargar (`TemplateDoesNotExist`)»; también G6, G9 y la guardia de origen |
| **M2** sin `{% load static %}` en `_head.html` | G5 y G11: «Invalid block tag on line 7: 'static'» (confirma además que `{% load %}` no se hereda del padre) |
| **M3** `only` en el `{% include %}` del menú | **20 pruebas:** C1 (las 17 rutas), C7 (`el cierre de sesión funciona con la comprobación de CSRF activa`), la del menú y G6 |
| **M4** `ruta='trabajo_semanal'` en el enlace «Nuevo Pedido» | C1 (`crear_pedido` y `trabajo_semanal`) y la de los 17 enlaces |
| **M5** sin `\|urlencode` en el enlace «siguiente» del estilo de texto | R2 |
| **M6** una segunda configuración de Tailwind en `login.html` | G8 y C2 |
| **M7** un parcial que nadie incluye | G7 y la de contextos de G11 |

Al terminar: las 51 pruebas de los dos módulos nuevos en verde.

### Revisiones de Django (pasos 15 y 18) [consola]

`check` sin problemas; `check --deploy` solo `W005` y `W021`; `makemigrations --check --dry-run` → `No changes detected`; `findstatic` de los tres estáticos en `static/`; `collectstatic --noinput --dry-run` → 133 archivos con los **mismos tres propios** (la prueba de que `static/` no cambió); `git diff --stat` de `static/`, `PedidosApp/`, `pedidos/views`, `pedidos/models`, `pedidos/migrations` y `requirements.txt` → vacío.

## Migraciones

Ninguna. `makemigrations --check --dry-run` → `No changes detected` antes y después.

## Criterios de aceptación

- [x] Aprobación de inicio y consulta previa; D1 a D7 resueltas [dicho].
- [x] `templates/partials/` con los siete parciales; `base.html` y `login.html` los incluyen; `login.html` sin su configuración de Tailwind; `tailwind.config` una sola vez.
- [x] Los cinco listados usan `_paginacion.html` y `_estado_vacio.html`; las cuatro páginas de eliminar usan `_confirmacion_post.html`; `pedido_confirm_delete.html`, `cotizacion_form.html` y `restaurar_bd.html` sin tocar.
- [x] C1 a C7 escritas antes y vistas en verde; G5 a G11 y R1 a R3 vistas en rojo por la razón correcta y luego en verde; M1 a M7 en rojo y deshechas; suite de 1.224 pruebas `OK` (2 omitidas).
- [x] `check`, `check --deploy` (solo `W005` y `W021`) y `makemigrations --check --dry-run` sin cambios; ninguna migración; `static/`, `settings.py`, vistas y modelos sin cambios; `collectstatic --dry-run` con los mismos tres archivos propios.
- [x] Pantallas de D5 a 360 × 800 y 1280 × 800 en claro y oscuro (40 revisiones antes y después): mismas peticiones y 200, misma altura de contenido, mismos elementos y hojas, mismo acordeón abierto; el cierre de sesión con CSRF activo lo prueba C7 (**no** se hizo en el navegador); servidor apagado y navegador cerrado.
- [x] Consultas por pantalla sin cambio; tiempo de dibujo medido (ruido).
- [x] `despliegue.md` 3.26 escrita; los cinco textos propuestos entregados abajo **sin editar** `AGENTS.md`, `DESIGN.md` ni `README.md`; `.env`, `.claude/` y `.mcp.json` sin leer ni tocar.
- [x] `evidencia-08-03.md` creada con P1 a P6; bitácora y registro al día; estado `En revisión`; commit sugerido de una línea y 200 caracteres o menos.
- [ ] **Del desarrollador, tras el despliegue (día 0):** P1 a P6 respondidas y conformes; un solo `Starting uWSGI`; cero `TemplateDoesNotExist`; el cierre de sesión funciona. **Pendiente.**

## Textos propuestos para los documentos protegidos (no los edité)

Los edita el desarrollador, en el mismo commit que la ejecución. Líneas comprobadas hoy contra el árbol. **Siguen pendientes los textos del cierre de la 08-02** (`README.md`, línea 41).

### 1. `AGENTS.md`, sección 8, regla 17, línea 178

- **Texto actual:** `17. **Interfaz.** Las plantillas extienden `base.html` (en `templates/`) y siguen `DESIGN.md`. No se agregan recursos nuevos desde CDN. Texto y controles cumplen contraste WCAG 2.2 AA y tienen foco visible.`
- **Texto propuesto:** `17. **Interfaz.** Las plantillas extienden `base.html` (en `templates/`), arman las piezas repetidas con los parciales de `templates/partials/` (`{% include %}`; los que llevan formulario o usan `request` no se incluyen con `only`) y siguen `DESIGN.md`. No se agregan recursos nuevos desde CDN. Texto y controles cumplen contraste WCAG 2.2 AA y tienen foco visible.`
- **Por qué:** sin la regla escrita, una pantalla nueva volvería a copiar la paginación o el menú, y un `only` mal puesto dejaría un formulario sin token CSRF **sin ningún error** [consola]. **Si no se cambia:** la regla solo vive en la guardia G6 y en esta iteración.

### 2. `AGENTS.md`, sección 4, línea 47

- **Texto actual:** `- **Interfaz:** plantillas globales (la base, las páginas de error y el acceso) en `templates/` y las de cada pantalla en `pedidos/templates/pedidos/`; estáticos propios en `static/` (`static/css/index.css`, `static/js/index.js`); estilos con Tailwind CSS, jQuery, Select2, Summernote y SweetAlert2.`
- **Texto propuesto:** `- **Interfaz:** plantillas globales (la base, las páginas de error y el acceso) y sus parciales en `templates/` (los parciales, en `templates/partials/`) y las de cada pantalla en `pedidos/templates/pedidos/`; estáticos propios en `static/` (`static/css/index.css`, `static/js/index.js`); estilos con Tailwind CSS, jQuery, Select2, Summernote y SweetAlert2.`
- **Por qué:** `templates/partials/` es una carpeta nueva. **Si no se cambia:** un agente puede crear un parcial en `pedidos/templates/`.

### 3. `AGENTS.md`, sección 6, línea 145 («Permitido sin consulta»)

- **Texto actual:** `**Permitido sin consulta:** editar `pedidos/` (salvo `pedidos/migrations/`), `docs/`, `scripts/` y `_planificacion/` (salvo `_planificacion/README.md`); ejecutar los comandos de la sección 5; leer el repositorio.`
- **Texto propuesto:** `**Permitido sin consulta:** editar `pedidos/` (salvo `pedidos/migrations/`), `templates/`, `static/`, `docs/`, `scripts/` y `_planificacion/` (salvo `_planificacion/README.md`); ejecutar los comandos de la sección 5; leer el repositorio.`
- **Por qué:** desde la 08-02, `templates/` y `static/` no están en la lista: editarlos exige consulta por omisión y cada iteración de la Épica 08 la pediría (esta la pidió y se dio). **Si no se cambia:** se pide en cada iteración. *Decisión del desarrollador: puede preferir mantener la consulta.*

### 4. `DESIGN.md`, sección 5, tabla (líneas 95 a 102)

- **Texto actual:** la tabla describe barra lateral, inputs, selectores, editor, **modal de confirmación** y página de error; no define paginación, mensajes ni estado vacío.
- **Texto propuesto (filas nuevas, después de «Modal de confirmación», línea 101):**
  `| Paginación | Un pie de listado con «Página X de Y» y enlaces a la página anterior y siguiente, que conservan la búsqueda y el estado del listado (con la búsqueda codificada para la dirección). Hoy conviven cuatro presentaciones (íconos, texto, texto con conteo y texto corto); su unificación es de la Épica 15. |`
  `| Mensajes | Los errores de una acción se muestran en una caja roja con `role="alert"` arriba del contenido; los mensajes de éxito no se muestran (la excepción es el resultado de restaurar la base). |`
  `| Estado vacío | Cuando una lista no tiene filas, una fila con un ícono y una frase que dice qué hacer («Comienza agregando…»); en los listados con búsqueda, el texto apunta a cambiar la búsqueda. |`
- **Por qué:** son componentes que ya existen y ahora tienen un solo archivo; la Épica 15 los rediseña. **Si no se cambia:** la 15 parte de un documento que no los nombra. *Además:* la fila «Modal de confirmación» dice que toda acción irreversible se confirma «en un modal», pero las páginas de eliminar de clientes, cotizaciones, pagos, pedidos y productos son **páginas**; el desarrollador decide si el documento describe lo que hay o lo que se quiere.

### 5. `README.md`, sección 4, línea 58

- **Texto actual:** `├── templates/           Plantillas globales: la base, las páginas de error y el acceso`
- **Texto propuesto:** `├── templates/           Plantillas globales (la base, las páginas de error y el acceso) y sus parciales (`partials/`)`
- **Por qué:** la carpeta `templates/partials/` no aparece. **Si no se cambia:** el árbol queda corto. (La 08-04 volverá a tocar estas líneas.)

## Pendientes y riesgos

- **Del desarrollador:** editar los cinco textos (y el de la 08-02, `README.md` línea 41); commit, etiqueta `v8.2-parciales-plantilla`, despliegue (`despliegue.md`, 3.26) y la evidencia P1 a P6; decidir si `arranque-en-frio.md` recibe las actualizaciones de la 08-02 y de la 08-03.
- **No verificado:** todo lo de PythonAnywhere (que los parciales se carguen, que el cierre de sesión funcione con el menú dentro de un parcial en el navegador real, el costo del primer dibujo en frío); la 404 y la 500 propias en pantalla (el 8001 corre con `DEBUG` activo; las cubre la suite porque extienden la base); «Nuevo pedido» y el detalle con datos reales; **el cierre de sesión en el navegador de pruebas** (se cubre con C7, pero no lo hice en el 8001 para no cerrar la sesión de la revisión).
- **Avisos para la 08-04:** `test_mutaciones_post.py:21` y todos los `assertTemplateUsed('pedidos/…')` siguen nombrando las plantillas que se moverán; los parciales no cambian de nombre ni de lugar. La 08-04 debe ampliar G10 (que lista `pedidos/templates/pedidos/*.html`) a las carpetas por dominio.
- **Avisos para la 08-05:** `tailwind.config` vive en `templates/partials/_head.html` (una sola copia; G8 exige que sea la única) y el `<link>` a `index.css` y los CDN también; G9 impide que vuelvan a `base.html` o `login.html`. Al quitar la configuración, hay que cambiar G8 y C2 en el mismo commit.
- **Propuestas fuera de alcance anotadas en el registro (sección 4):** la paginación de pedidos y cotizaciones oculta bajo 640 px (**ahora medida a 360 px: 2 enlaces y 0 visibles**); `orden` que se pierde al paginar en pedidos; `aria-label="Pagination"` en inglés; AUD-05-009 (propuesto a la 08-07); `DESIGN.md` («modal») frente a las páginas de confirmación.

## Commit sugerido

`Épica 8 - Iteración 08-03: extrae head, menú, mensajes, paginación, estados vacíos y confirmación a templates/partials/ con include; 40 pruebas y guardias nuevas; sin cambios visibles` (189 caracteres)
