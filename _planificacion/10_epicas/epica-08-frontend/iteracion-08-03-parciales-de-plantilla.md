# Iteración 08-03 · Parciales de plantilla

- **Estado:** **Terminada** (2026-12-19), tras el día 0 de `v8.2-parciales-plantilla`: P1 a P5 conformes, P6 (opcional) sin hacer, un solo `Starting uWSGI` (08:41:09), cero `TemplateDoesNotExist` y el cierre de sesión sin 403 ([resultado del día 0](#resultado-del-día-0-en-producción-2026-12-19), [bitácora de cierre](../../99_bitacora/epica-08-frontend/bitacora-08-03-cierre.md)). ~~**En revisión** (ejecutada en local el 2026-12-18, pasos 0 a 25; sin commit, etiqueta ni despliegue).~~ ~~**Pendiente** (redactada el 2026-12-18; solo documentos, sin ejecutar). Las decisiones D1 a D7 están abiertas (`PENDIENTE_DESARROLLADOR`; ninguna está tomada). No empieza hasta que el desarrollador apruebe el inicio y dé la consulta previa de `AGENTS.md`, sección 6.~~ **D1 a D7 resueltas [dicho, 2026-12-18]:** D1 B, D2 B, D3 A, D4 `v8.2-parciales-plantilla` desplegada sola, D5 A (diez pantallas), D6 B (`|urlencode`, sin `orden`) y D7 A (`restaurar_bd.html` no se toca); el desarrollador aprobó el inicio, dio la consulta previa (editar `templates/base.html` y `templates/registration/login.html` y crear `templates/partials/`) y confirmó S1 a S8. Resultado en «Resultado de la ejecución» y en la [bitácora de ejecución](../../99_bitacora/epica-08-frontend/bitacora-08-03-ejecucion.md). ~~**No pasa a `Terminada` sin el despliegue y la evidencia P1 a P6**~~ (cumplido el 2026-12-19; [evidencia-08-03](evidencia-08-frontend/evidencia-08-03.md)).
- **Épica:** 08 · Frontend ([definición](definicion-epica-08.md), alcance 3). Es la **tercera** iteración de la épica; la 08-01 y la 08-02 ya están `Terminadas`.
- **Fase del plan:** nueva en la reorganización del 2026-10-27 (RDA-014): no viene de una subfase del plan original.
- **Hallazgos que cierra:** ninguno. **Avanza, sin cerrar:** AUD-05-004 (la tarjeta de «Base de datos restaurada» que puede pintarse por error; depende de D7). **Absorbe** una propuesta del registro (sección 4, 2026-12-17): unificar el marcado de la paginación y codificar la búsqueda con `|urlencode` (depende de D6).
- **Clase de migración:** ninguna. No se crea, edita ni aplica una migración.
- **Requiere respaldo previo al despliegue:** **no** (ver «Respaldo previo»). No cambia el esquema ni los datos. **Resultado (2026-12-19): no se hizo respaldo previo** [dicho], como correspondía.
- **Depende de:** 08-02 (`Terminada`, desplegada como `v8.1-estaticos-plantillas`: es la que crea `templates/` y deja `DIRS` apuntando a ella).
- **La esperan:** 08-04 (mueve las 28 plantillas de `pedidos/` a carpetas por dominio; los parciales no cambian de nombre ni de lugar), 08-05 (saca la configuración de Tailwind del `<head>`), 08-06 (íconos: tocará `_nav.html` y `_head.html`), 08-07 (scripts), 08-08 (`nonce` en los scripts en línea que queden), la Épica 15 (15-02 hace el menú móvil sobre `_nav.html`) y las Épicas 09 a 12 (sus pantallas nuevas usan los parciales) [verificado en documentos: `definicion-epica-08.md`, alcances 3 a 8 y «Fuera de alcance»; AUD-06-001].
- **Etiqueta:** `v8.2-parciales-plantilla` (D4, resuelta [dicho]) ~~(se confirma al etiquetar)~~ **(confirmada: etiqueta anotada con objeto `cbd968c` sobre `cc6d246` [verificado con `git rev-parse` y `git cat-file -t`, solo lectura])**. Partida y retroceso: `v8.1-estaticos-plantillas`; el retroceso **no se usó**.
- **Redactada:** 2026-12-18 ([bitácora de redacción](../../99_bitacora/epica-08-frontend/bitacora-08-03-redaccion.md)). **Base de las lecturas:** `main`, commit `5afb100`, árbol limpio.

## Objetivo

Que las piezas de interfaz que hoy se **repiten** (el `<head>`, el menú lateral, los mensajes de error, la paginación, los estados vacíos y el formulario de confirmación de las páginas de eliminar) vivan **una sola vez** en `templates/partials/` y se pidan con `{% include %}`, **sin que ninguna pantalla cambie su aspecto ni su comportamiento**. Es refactorización pura: se mueve código de un archivo a otro, se agregan pruebas que fijan cómo se ve hoy cada pieza (antes de tocar nada) y guardias que impiden que una referencia rota llegue a producción sin que nadie lo note.

Para quien llega sin contexto: hoy `templates/base.html` tiene 332 líneas, de las cuales unas 174 son el menú lateral, y `templates/registration/login.html` repite su propio `<head>` con una copia de la configuración de Tailwind. Las páginas de listado repiten, cada una, su paginación y su mensaje de «no hay nada»; las de eliminar repiten su formulario. Esto funciona, pero cada cambio visual (la Épica 15), cada librería que se retire (08-05 a 08-07) y cada pantalla nueva (Épicas 09 a 12) obligaría a editar varios archivos que deberían ser uno. **No** mueve las 28 plantillas de `pedidos/` (eso es la 08-04), **no** compila Tailwind, **no** cambia íconos ni librerías y **no** toca el cotizador.

## Cómo se lee este documento

- **[verificado en documentos]:** lo leí en un archivo del repositorio (código, prueba o documento) el 2026-12-18, en `main`, commit `5afb100`; cito ruta y línea.
- **[consola]:** lo comprobé hoy ejecutando un script **de solo lectura**, sin base de datos, guardado en mi carpeta temporal y no en el repositorio. Cito qué hice y qué salió.
- **[derivado]:** cálculo o deducción directa sobre algo verificado.
- **[inferido]:** deducción mía, razonada pero **no comprobada**. Digo cómo se comprueba.
- **[dicho]:** lo afirmó el desarrollador.
- **No verificado:** lo digo con esas palabras. No vi producción ni abrí el navegador: nada de esta redacción se midió en pantalla.
- Los nombres de pruebas, de parciales y de la etiqueta son **propuestas**: se fijan al ejecutar. Los nombres de los parciales son los de la definición de la épica, salvo donde D1 los reduce.

## Conceptos que necesitas

Siete ideas bastan para entender todo lo demás. Si ya conoces las plantillas de Django, salta a «Qué pasa hoy».

1. **Herencia (`extends`) y parcial (`include`) son dos herramientas distintas.** Con `{% extends 'base.html' %}` una pantalla rellena **huecos** (`{% block content %}`) de un molde. Con `{% include 'partials/_head.html' %}` se **pega aquí** el contenido de otro archivo, como un sello. Regla práctica de este proyecto: el molde (`base.html`) sigue siendo el molde, y los **parciales** son las piezas repetidas que el molde o las pantallas pegan. Un parcial **no puede tener huecos que la pantalla rellene**: un `{% block %}` dentro de un archivo incluido no lo ve la pantalla que extiende (por eso `<title>` y `{% block scripts %}` se quedan en `base.html`).
2. **Cómo encuentra Django un parcial.** Por su **nombre**, contado desde la raíz de una carpeta de búsqueda. `{% include 'partials/_head.html' %}` se busca primero en `TEMPLATES['DIRS']` (aquí, `templates/`, que dejó la 08-02) y después en la carpeta `templates/` de cada aplicación: queda en `templates/partials/_head.html`. El guion bajo de `_head.html` es solo una **costumbre** que dice «esto no es una pantalla»; Django no lo exige. `partials/` es una carpeta como cualquier otra.
3. **Contexto: qué ve el parcial.** El «contexto» son las variables disponibles al dibujar la página (`user`, `request`, `messages`, `form`, lo que mande la vista). Un `{% include %}` común **comparte todo el contexto del padre**; `with a=1 b=2` **agrega** variables; `only` **aísla** y deja solo lo que pasas con `with`. Lo comprobé [consola, Django 6.0.1, plantillas de prueba en memoria, 2026-12-18]:

   | Forma | `request` | variable de la pantalla (`x`) | variable pasada con `with` (`y`) |
   | :---- | :-------- | :---------------------------- | :------------------------------- |
   | `{% include 'p.html' %}` | llega | llega | no existe |
   | `{% include 'p.html' with y='…' %}` | llega | llega | llega |
   | `{% include 'p.html' with y='…' only %}` | **no llega** | **no llega** | llega |
   | `{% include 'p.html' only %}` | **no llega** | **no llega** | no existe |

   **La trampa grave** [consola]: con `only`, **`{% csrf_token %}` sale vacío**, aunque le pases `request`, porque el token viaja en una variable del contexto (`csrf_token`) que `only` borra, y **no avisa con ningún error**. En un formulario `POST` eso significa un `403` al enviar. Lo mismo vale para `request`, `user` y `messages`. **Regla de esta iteración:** los parciales que tengan un formulario o usen `request`, `user` o `messages` se incluyen **sin `only`**; los de pura presentación (`_paginacion`, `_estado_vacio`) se incluyen **con `only`** y se les pasa todo con `with`, porque así su entrada queda a la vista.
4. **`{% load %}` no se hereda ni se «pega».** Cada archivo que usa `{% static %}`, `humanize` o `widget_tweaks` necesita su propio `{% load … %}`. Un parcial que use `{% static %}` y no cargue la biblioteca **falla al dibujarse** [inferido de la documentación de Django; la guardia G11 lo comprueba dibujando cada parcial].
5. **Un parcial recibe valores, no contenido.** `with texto='Eliminando…'` pasa un texto; no existe una forma cómoda de pasarle un trozo de HTML con etiquetas o con variables dentro. Por eso `_confirmacion_post.html` cubre **solo el formulario** y el mensaje de cada pantalla de eliminar se queda en ella.
6. **Un nombre mal escrito no falla al compilar, falla al mostrar.** `{% include 'no_existe.html' %}` se compila sin error y recién **al dibujar la pantalla** lanza `TemplateDoesNotExist` (un 500 en producción); **no** se silencia [consola: compilar, no falla; mostrar con `DEBUG` apagado, falla]. Es el mismo problema de `{% extends %}` que cubrió la 08-02: una suite que no abre las 33 pantallas no lo vería. De ahí la guardia G5.
7. **`{% include %}` con el nombre en una variable** (`{% include nombre %}`) funciona [consola], pero **ninguna guardia que lea el archivo como texto puede resolverlo**. Esta iteración usa solo nombres literales y una guardia que falla si aparece un nombre en variable.

## Qué pasa hoy (evidencia)

### E1. `templates/base.html` (332 líneas): qué hay y qué se puede sacar [verificado en documentos]

| Líneas | Qué es | ¿Se repite? |
| :----- | :----- | :---------- |
| `4-41` | `<head>`: `charset`, `viewport`, `<title>` (con `{% block title %}`), ícono, `preconnect`, Google Fonts, Material Icons, Tailwind desde CDN, su configuración en línea (`17-36`), hojas de Select2 y Summernote (`37-38`) y `index.css` (`40`) | **Sí**: `login.html` tiene otra copia (E2) |
| `44-260` | `<aside>`: marca (`45-52`), menú (`54-227`, 6 acordeones y 17 enlaces con la regla `request.resolver_match.url_name == '…'` escrita 17 veces), usuario y cierre de sesión (`229-250`, un formulario `POST` con `{% csrf_token %}`) y botón de tema (`252-258`) | No: una sola copia, pero es el 65 % del archivo |
| `262-273` | `<main>` y el recorrido de mensajes (solo pinta los de nivel `error`; `264` es el `{% if messages %}`) | Parcial (E5) |
| `275-276` | `{% block content %}` | — |
| `278-283` | Pie de página (créditos) | No: una copia de 6 líneas |
| `286-323` | Modal de alerta global (`#modal-alerta-global`) | No: una copia (no está en la definición) |
| `325-331` | Scripts: jQuery, Select2, Summernote, SweetAlert2 desde CDN, `index.js` propio y `{% block scripts %}` | **Sí**: `login.html` repite jQuery e `index.js` (E2) |

- La única otra plantilla que define el bloque `scripts` es `pedido_form.html:486` [verificado en documentos]. Todas las demás definen solo `title` y `content`.
- `index.js` **depende de lo que el menú escribe**: `initSidebarAccordions()` abre el acordeón que contiene un enlace con la clase `text-primary` (`index.js:782`, `document.querySelector('.accordion-content a.text-primary')`), y esa clase la pone la plantilla cuando la ruta coincide. **Es un contrato entre `base.html` e `index.js`**: cambiar cómo el menú marca la ruta activa sin cambiar `index.js` deja todos los acordeones cerrados, sin ningún error. También imprime un aviso en la consola cuando no hay `.btn-accordion` (el acceso, que no tiene menú; el aviso ya salía en la medición de la 08-02) [verificado en documentos: `index.js:744-752` y `:782-801`].
- `request` está disponible en las plantillas porque `settings.py` carga el procesador de contexto `django.template.context_processors.request` (junto con `auth` y `messages`) [verificado en documentos: `PedidosApp/settings.py`, `TEMPLATES`].

### E2. `templates/registration/login.html` (193 líneas): su propio `<head>` [verificado en documentos]

- **No extiende la base:** es un documento completo. Repite **las mismas líneas** de `base.html` para `charset`, `viewport`, ícono, `preconnect`, Google Fonts y Material Icons (`login.html:5-15`), el Tailwind del CDN y **su propia copia de la configuración** (`:17-36`), `index.css` (`:37`), jQuery e `index.js` (`:158-159`).
- **Las dos copias de la configuración de Tailwind no son idénticas:** la de `base.html` tiene un color más (`"border-dark": "#262626"`, `base.html:27`) y comentarios que la del acceso no tiene. El acceso **no usa** ninguna clase `border-dark` (0 coincidencias en `login.html`; 5 en `base.html`), así que unificar a la versión más completa **no cambia ningún estilo del acceso** [derivado; lo confirman las 20 revisiones del paso 16, porque Tailwind solo genera las clases que se usan].
- **Lo que solo tiene el acceso:** su `<title>` fijo (`:7`), un bloque `<style>` con la regla de `.material-icons-round` (`:39-54`, que duplica lo que ya entrega la hoja de Google Fonts) y el script en línea que evita el doble envío (`:160-191`). Esos tres **no** pasan a ningún parcial: son del acceso.
- **Lo que solo tiene la base:** las hojas de Select2 y Summernote (`base.html:37-38`) y los scripts de Select2, Summernote y SweetAlert2 (`:326-328`). El acceso no los carga. Por eso `_head.html` necesita **un parámetro** (D3).
- `404.html` y `500.html` **extienden la base**, así que reciben su menú y sus mensajes [verificado en documentos: `templates/404.html:1`, `templates/500.html:1`]. `cotizacion_pdf.html` **no** extiende nada y no se toca: lo convierte WeasyPrint en el servidor.

### E3. Hoy ninguna plantilla usa `{% include %}` [verificado en documentos]

`git grep` de `{% include`, `{% with` y `inclusion_tag` sobre `templates/` y `pedidos/templates/`: **0 coincidencias**. El único módulo de etiquetas propias es `pedidos/templatetags/html_seguro.py`, con un filtro. Con 0 `{% include %}`, las guardias G1 y G2 de la 08-02 **no pueden** detectar un parcial roto: no los ven.

### E4. G1 y G2 de la 08-02 y qué cambia con los parciales [verificado en documentos: `pedidos/tests/test_plantillas_y_estaticos.py`]

- `_plantillas()` recorre `templates/` **y** `pedidos/templates/` con `rglob('*.html')`, así que `templates/partials/` **ya queda cubierta** por G1 (`{% static %}` literales) y por G2 (`{% extends %}` literales) sin tocar nada.
- Pero la 08-02 dijo que ampliar las guardias era «una línea» (`bitacora-08-02-cierre.md`, avisos para la 08-03) y **no lo es**: (1) `MINIMO_STATIC = 6` (`:38`) **baja a 4** cuando los `{% static %}` pasan a `_head.html` (el ícono y `index.css` salen de las dos plantillas raíz; quedan los dos `index.js`) [derivado]; (2) hace falta una guardia **nueva** para `{% include %}` (G5), otra para la regla de `only` (G6), otra para los parciales huérfanos (G7) y otras de estructura (G8 a G11). Ver «Pruebas y guardias nuevas».

### E5. Mensajes de Django: dos recorridos, que no son lo mismo [verificado en documentos]

- `base.html:263-273`: `{% if messages %}` (`:264`) y un `{% for message in messages %}` que **pinta solo los de nivel `error`** (una caja roja con `role="alert"`) y recorre, y descarta, los demás. Viene de la 03-04 (decisiones 1 y 2).
- `restaurar_bd.html:116-…`: otro `{% if messages %}` (`:116`) que pinta cada mensaje `success` como la tarjeta grande de «¡Base de Datos Restaurada Exitosamente!» (`:118-131`). **Es una pieza distinta**: no es la lista de mensajes de la base, es una pantalla de resultado.
- **AUD-05-004** (`auditoria-tecnica.md`): como esa tarjeta pinta *cualquier* `success`, un mensaje de éxito de otra acción puede aparecer ahí si el usuario llega a `restaurar_bd` antes de ver su pantalla de destino. Asignado a «Épica 08, iteración por definir»; **sin corregir por decisión del desarrollador** (2026-11-06). Es D7.
- Prueba existente: `test_contrato_error.MensajesDeErrorSeVenTests` (`:30`) y varias que buscan `role="alert"` [verificado en documentos].

### E6. Paginación: cinco listados y **cuatro** marcados distintos [verificado en documentos]

El registro (sección 4, 2026-12-17) habla de «dos marcados». Son cuatro:

| Listado | Líneas | Marcado | Filtros que conserva al cambiar de página | `\|urlencode` | ¿Se ve en un celular? |
| :------ | :----- | :------ | :---------------------------------------- | :------------ | :-------------------- |
| `pedido_list.html` | `233-262` | **Íconos** (`chevron_left`/`chevron_right`) y «Página X de Y» | `busqueda` (tomada de `request.GET`) y `estado`; **no** `orden` | **No** | **No** (ver abajo) |
| `cotizacion_list.html` | `158-…` | Igual que pedidos | `busqueda` y `estado` (la vista no lee `orden`) | **No** | **No** |
| `cliente_list.html` | `142-164` | **Texto** «Anterior»/«Siguiente», más «N a M de T clientes» y, sin paginar, «Mostrando todos los registros» | `busqueda` | **Sí** (`busqueda\|urlencode`, con `&amp;`) | Sí |
| `producto_list.html` | `129-144` | Texto «Anterior»/«Siguiente» | `busqueda` | **No** (`&busqueda={{ busqueda }}`) | Sí |
| `pago_list.html` | `130-146` | Texto corto **«Ant»/«Sig»**, con `has_other_pages` | ninguno (la vista solo lee `page`: no hay filtros) | — | Sí |

- **Lo que dice «conserva los filtros»:** `lista_pedidos` lee `orden`, `estado` y `busqueda` (`pedidos/views/pedidos.py:221-223`) y los encabezados de la tabla ordenan por `orden` (`pedido_list.html:119-151`), pero los enlaces de página **no llevan `orden`**: al pasar de página, el listado vuelve al orden por defecto [derivado de los enlaces `:244` y `:254`; **no probado en el navegador**: se comprueba en el paso 3].
- **Lo que dice `|urlencode`:** en pedidos, cotizaciones y productos, un texto de búsqueda con `&`, `#` o `+` pierde parte de la búsqueda al pasar de página [inferido del marcado, como ya decía el registro; la prueba R1 lo comprueba]. La lista de clientes sí lo codifica y lo cubre `test_clientes_lista.py:134-144` (`?page=2&amp;busqueda=Alfa` y `…Tom%20%26%20Jerry`), que **fija el formato exacto** que el parcial debe reproducir.
- **Hallazgo nuevo (no estaba en el registro): en pedidos y cotizaciones la paginación no se ve bajo 640 px.** El único hijo de la barra es `<div class="hidden sm:flex-1 sm:flex …">` (`pedido_list.html:235`; `cotizacion_list.html` igual): `hidden` sin una alternativa para pantallas pequeñas deja una barra vacía y **no hay forma de cambiar de página a 360 px** [derivado de las clases de Tailwind; **no probado**: se comprueba a 360 × 800 en el paso 3]. Esta iteración **no** lo corrige (cambiaría lo que se ve): se anota como propuesta (ver «Contradicciones y avisos», 9).
- `aria-label="Pagination"` está en inglés en los dos listados de íconos (`pedido_list.html:242`). Tampoco se corrige aquí.
- **Cobertura actual:** solo la lista de clientes tiene pruebas de sus enlaces de página. Pedidos, cotizaciones, productos y pagos **no tienen ninguna** [verificado en documentos: `Grep` de `page=` y `Página` en `pedidos/tests`].
- **En la base inventada del 8001** (`manzagrafica_e2e`, sembrada por la 08-01): 872 clientes, 55 productos, 54 pedidos y 33 pagos, así que esos cuatro listados **sí tienen más de una página**; **0 cotizaciones** (la siembra las vacía y no las crea), así que el listado de cotizaciones **no** se puede paginar allí y se cubre solo con pruebas [verificado en documentos: `scripts/diagnostico/sembrar_base_e2e.py` (vacía `Cotizacion` y no la vuelve a llenar) y las cifras de la siembra en `iteracion-08-01-medicion-inicial-del-navegador.md`].

### E7. Estados vacíos: cinco listados, tres presentaciones [verificado en documentos]

| Listado | Línea | Presentación | Texto | Enlace |
| :------ | :---- | :----------- | :---- | :----- |
| `pedido_list.html` | `221` | Ícono `inbox` de 4xl dentro del `<td>` | «No se encontraron pedidos. Intenta con otra búsqueda o crea uno nuevo.» | No |
| `cotizacion_list.html` | `146` | Igual (ícono `request_quote`) | «No hay cotizaciones registradas con estos criterios.» | No |
| `cliente_list.html` | `126` | Ícono `people_outline` de 5xl con opacidad, título, subtítulo y enlace | «No hay clientes registrados» / «Comienza agregando tu primer cliente al sistema.» | «Crear Cliente Ahora» |
| `producto_list.html` | `113` | Igual (ícono `inventory_2`) | «No hay productos registrados» / «Comienza armando tu catálogo.» | «Crear Primer Producto» |
| `pago_list.html` | `116` | Ícono `savings_off` de 5xl y un párrafo | «No se han registrado pagos aún.» | No |

Hay otros estados vacíos que **no** entran (`pedido_detail.html:183` y `:358`, `respaldar_bd.html:149`, `dashboard.html:194`, `estadisticas_pagos.html:264`): son de tablas internas, con otro formato, y la Épica 15 los rediseña por separado.

### E8. Confirmaciones: cinco páginas de eliminar y un formulario casi idéntico [verificado en documentos]

- `cliente_`, `cotizacion_`, `pago_`, `pedido_` y `producto_confirm_delete.html` tienen el mismo `<form method="post" data-bloquear-envio="Eliminando…" class="flex flex-col sm:flex-row gap-3 justify-center">` con `{% csrf_token %}`, un enlace «Cancelar» y un botón rojo (`cliente:43`, `cotizacion:33`, `pago:36`, `pedido:53`, `producto:52`). Cambian **tres cosas**: la URL de «Cancelar», el ícono (`delete` en cotización; `delete_forever` en las otras) y el texto del botón («Confirmar Eliminación» en cotización; «Sí, Eliminar» en las otras).
- **`pedido_confirm_delete.html` es distinto:** su formulario trae el campo oculto `pagos_vistos` y, si el pedido tiene pagos, el campo «escribe ELIMINAR» (`:55-63`), más `sm:flex-wrap` en la clase. Es la **doble confirmación de la 04-10**: lógica de seguridad y de negocio que esta iteración **no toca**. Entran cuatro de las cinco.
- **`_confirmacion_post.html` no existe**, aunque la definición lo nombra (`definicion-epica-08.md`, alcance 3). Y su descripción («el formulario con confirmación que introduce la 04-01») **no coincide con lo que hizo la 04-01**: la decisión (a) de la 04-01 fue reutilizar el modal `data-confirm` ya existente, **sin plantillas de confirmación nuevas**, con una sola excepción: crear `pago_confirm_delete.html` (P1) copiando a `pedido_confirm_delete.html` [verificado en documentos: `iteracion-04-01-mutaciones-solo-por-post.md`, decisión (a) y P1].
- `DESIGN.md`, sección 5, dice «Toda acción irreversible (…) se confirma en un **modal**». Las cinco páginas de eliminar son **páginas**, no modales; el modal (`#modal-confirmacion`) existe solo en `pedido_detail.html` y la restauración usa SweetAlert2. Es una diferencia entre el documento y el código que esta iteración no resuelve (ver «Contradicciones y avisos», 5).

### E9. Formularios (`_campo_formulario.html`): demasiado heterogéneos para extraerlos ahora [verificado en documentos]

- Hay 34 etiquetas `class="custom-label"` repartidas en cinco formularios (`cliente_form` 1, `producto_form` 4, `pago_form` 4, `pedido_form` 13, `cotizacion_form` 12), con envolturas distintas: `cliente_form.html` recorre `{% for field in form %}` de forma genérica; `producto_form.html` y `pago_form.html` escriben cada campo a mano, con prefijos como el «$», identificadores propios (`input-neto`) y avisos intercalados.
- **`cotizacion_form.html` y las filas de ítems de `pedido_form.html` pertenecen al cotizador** (RDA-031, COT-08 a COT-12, A-10 a A-12, 10-03) y a la regla ITM-05: **esta iteración no los toca** [verificado en documentos: instrucción de esta redacción].
- Quedaría `cliente_form`, `producto_form` y `pago_form`: un solo uso genérico y dos a medida. Ver D1.

### E10. Qué dicen `DESIGN.md`, la 04-09 y la definición sobre estas piezas [verificado en documentos]

- `DESIGN.md`, sección 5: la barra lateral es «navegación fija a la izquierda, con secciones en acordeón (…). El ítem activo se marca según la ruta actual»; no define componentes de paginación, mensajes, estado vacío ni campo de formulario. Sección 9: «Ninguna plantilla define su propia configuración de Tailwind ni carga el compilador en el navegador»: eso lo cumple la 08-05; tras la 08-03 habrá **una** configuración (en `_head.html`), no ninguna.
- 04-09 (`iteracion-04-09…`, «Scripts en línea»): la configuración de Tailwind está en línea en `base.html:17-36` y `login.html:18-36`, y los `nonce` se aplican «una sola vez, ahí» (en la 08-08, **después** de los parciales). Si `_head.html` se incluyera con `only`, la variable del `nonce` no le llegaría. Por eso `_head.html` se incluye **sin `only`**.
- La definición pide, para el criterio de término, que «ninguna plantilla de página repita el `<head>`, la navegación o el pie: todas los incluyen desde `templates/partials/`». Las pantallas no incluyen nada: **extienden `base.html`**, que es la que incluye. El criterio se cumple por la base y por el acceso.

### E11. Lo que no se toca [verificado en documentos]

`static/js/index.js`, `static/css/index.css`, `PedidosApp/settings.py`, las vistas, los modelos, las migraciones, `requirements.txt`, `pedidos/templatetags/`, `cotizacion_pdf.html`, `cotizacion_form.html`, las filas de ítems de `pedido_form.html`, `pedido_confirm_delete.html` y el bloque de mensajes de `restaurar_bd.html` (salvo lo que decida D7).

## Cómo queda (con las opciones recomendadas)

Esta es la imagen de **la recomendación de cada decisión**; si el desarrollador elige otra opción, cambian las filas que la decisión nombra.

### Qué parciales hay y cómo se incluyen

| Parcial | Qué contiene | De dónde sale | Parámetros (`with`) | `only` | Quién lo incluye |
| :------ | :----------- | :------------ | :------------------ | :----- | :--------------- |
| `partials/_head.html` | Desde el ícono hasta `index.css`, con la configuración de Tailwind **una sola vez** | `base.html:8-40`, `login.html:9-37` | `con_librerias` (verdadero en la base: suma las hojas de Select2 y Summernote) | **No** (nonce de la 08-08; ver E10) | `base.html`, `login.html` |
| `partials/_nav.html` | El `<aside>` completo: marca, menú, usuario con cierre de sesión y botón de tema | `base.html:44-260` | ninguno | **No** (usa `request`, `user` y `csrf_token`) | `base.html` |
| `partials/_nav_item.html` | Un enlace del menú con su regla de ruta activa | `base.html`, 16 bloques casi iguales | `ruta`, `icono`, `texto` | **No** (usa `request`) | `_nav.html` (16 veces) |
| `partials/_mensajes.html` | El recorrido de mensajes que pinta solo los de error | `base.html:263-273` | ninguno | **No** (usa `messages`) | `base.html` |
| `partials/_paginacion.html` | El pie de paginación con sus enlaces | Los cinco listados (E6) | `pagina`, `estilo`, `busqueda`, `estado`, `anterior`, `siguiente` | Sí | cinco listados |
| `partials/_estado_vacio.html` | La fila «no hay nada» | Los cinco listados (E7) | `columnas`, `presentacion`, `icono`, `titulo`, `texto`, `enlace_url`, `enlace_texto` | Sí | cinco listados |
| `partials/_confirmacion_post.html` | El formulario de confirmación (`POST`, `csrf`, «Cancelar» y botón rojo) | Cuatro `*_confirm_delete.html` (E8) | `url_cancelar`, `icono`, `texto` | **No** (usa `csrf_token`) | cuatro páginas de eliminar |

**Se difieren** (D1): `_header.html` (no tiene origen: `base.html` no tiene encabezado), `_footer.html` (una copia de 6 líneas) y `_campo_formulario.html` (E9). **Siete archivos nuevos** y **34 `{% include %}` literales** [derivado: 3 en la base, 16 en el menú, 1 en el acceso, 10 en los listados y 4 en las páginas de eliminar].

### `base.html` después

De 332 líneas a unas 75 [derivado: se retiran 32 del `<head>`, 216 del `<aside>` y 10 de los mensajes, y se agregan tres `{% include %}`]: queda `<html>`, `<head>` con `charset`, `viewport` y `<title>`, y un `{% include %}` al `_head`; `<body>` con el `{% include %}` al menú, `<main>` con el de mensajes, `{% block content %}`, el pie, el modal de alerta global, los scripts y `{% block scripts %}`. El orden de **todo lo que pide un recurso** (ícono, fuentes, Tailwind, su configuración, hojas de Select2 y Summernote, `index.css`) **no cambia**: eso lo fija la prueba C2 y lo confirman las listas de peticiones del paso 16.

### Cómo se marca la ruta activa (menú)

Hoy: `{% if request.resolver_match.url_name == 'lista_pedidos' %}text-primary font-bold{% else %}…{% endif %}`, escrito 17 veces. Con `_nav_item.html`: la misma comparación, escrita **una vez**, con `ruta` en lugar del nombre fijo, y el enlace con `{% url ruta %}`. La clase que escribe sigue siendo `text-primary` (el contrato con `index.js`, E1) y el «Panel de Control», que no está dentro de un acordeón, se queda escrito en `_nav.html`.

## Alcance

1. Crear `templates/partials/` con los siete archivos de la tabla (con la recomendación de D1; si D1 elige otra, cambia la lista).
2. Reemplazar en `base.html`, `login.html`, cinco listados y cuatro páginas de eliminar el código repetido por el `{% include %}` correspondiente, **sin cambiar el HTML que llega al navegador** (salvo lo que D6 y D7 digan, que se declara y se prueba aparte).
3. Escribir **primero** las pruebas que fijan cómo se ve hoy cada pieza (verdes antes y después) y las guardias de estructura (rojas hasta que se mueva el código).
4. Ampliar las guardias G1 y G2 de la 08-02 con `{% include %}` (G5) y agregar las de la regla `only`, parciales huérfanos y estructura (G6 a G11).
5. `despliegue.md`: sección 3.26 nueva. Entregar al desarrollador los textos propuestos para `AGENTS.md`, `DESIGN.md` y `README.md` (sin editar esos archivos).
6. Pedir y registrar la evidencia de producción (sección «Evidencia de producción»).
7. Revisar las pantallas de D5 con Playwright MCP antes y después de mover.

## Fuera de alcance

- Mover las 28 plantillas de `pedidos/` (08-04), compilar Tailwind y sacar la configuración del `<head>` (08-05), autoalojar fuentes e íconos (08-06), las librerías de JavaScript y sus `<script>` (08-07) y la política de seguridad de contenido con `nonce` (08-08). `_head.html` conserva **todos** los CDN de hoy, en el mismo orden.
- **El cotizador** (RDA-031; COT-08 a COT-12; A-10 a A-12; 10-03) y la regla ITM-05: `cotizacion_form.html` y las filas de ítems de `pedido_form.html` no se tocan. Tampoco `cotizacion_pdf.html`.
- Cambiar el aspecto o el comportamiento de una pantalla, **incluida** la paginación que no se ve en el celular (E6) y el `aria-label` en inglés.
- La doble confirmación del pedido (04-10, `pedido_confirm_delete.html`).
- Cambiar el contrato entre el menú y `index.js` (`a.text-primary`).
- Funciones nuevas de menú por rol (hoy el grupo «Base de Datos» se muestra a todos los usuarios aunque sus pantallas son solo para superusuario): lo decide la 09-01.
- Código nuevo en Python (etiquetas de plantilla, procesadores de contexto): la 08-03 es solo plantillas.

## Quién hace qué

| Parte | Agente | Desarrollador |
| :---- | :----: | :-----------: |
| Aprobar el inicio y dar la consulta previa (editar `templates/`) | No | Sí |
| Resolver D1 a D7 | No | Sí |
| Pruebas primero, parciales, edición de plantillas, guardias, revisión de pantallas en el 8001 | Sí | Revisa |
| Servidor 8001 (levantarlo y apagarlo) | Sí (Bash, `manzagrafica_e2e`) | Comprueba si pide aviso |
| Editar `AGENTS.md`, `DESIGN.md` y `README.md` | **No** (propone el texto) | Sí, en el mismo commit |
| Commit (uno por bloque, si lo prefieres), etiqueta, push y despliegue | No | Sí |
| Evidencia de producción y día 0 | **No** (nunca producción) | Sí; el agente entrega los pasos |

## Decisiones

**Ninguna está tomada.** Cada una lleva opciones, pros, contras y una **recomendada** (marcada, no decidida). D1 a D5 son las que pediste; **D6 y D7 las agrego yo** porque el trabajo las exige (la paginación decide si se corrige algo de paso y la tarjeta de restaurar es un defecto asignado a esta épica). Ninguna contradice una RDA aceptada: D1 respeta RDA-016 (interfaz con plantillas de Django, parciales), D3 respeta RDA-010 (la configuración de Tailwind sale en la 08-05, no antes) y ninguna toca el cotizador (RDA-031).

### D1 · Qué parciales entran ahora y cuáles se difieren · **Resuelta: B** [dicho, 2026-12-18] ~~Abierta (`PENDIENTE_DESARROLLADOR`; bloquea el paso 4)~~

La definición nombra nueve. La evidencia dice cuáles tienen hoy un origen real.

| Parcial de la definición | Origen hoy (E1 a E9) | Copias |
| :----------------------- | :------------------- | :----- |
| `_head.html` | `base.html` y `login.html` | **2** |
| `_nav.html` | `base.html:44-260` | 1 (65 % del archivo) |
| `_header.html` | **No existe** un encabezado | **0** |
| `_footer.html` | `base.html:278-283` (el acceso tiene otro, distinto) | 1 |
| `_mensajes.html` | `base.html:263-273` (el de `restaurar_bd` es otra pieza) | 1 |
| `_paginacion.html` | Cinco listados | **5** (4 marcados) |
| `_confirmacion_post.html` | Cuatro (de cinco) páginas de eliminar | **4** |
| `_campo_formulario.html` | Cinco formularios, heterogéneos y dos del cotizador | 3 posibles |
| `_estado_vacio.html` | Cinco listados | **5** (3 presentaciones) |

- **A: los nueve de la definición.** *Pros:* cumple la letra de la definición. *Contras:* hay que **inventar** `_header.html` (no existe); `_footer.html` y `_mensajes.html` serían de un solo uso; `_campo_formulario.html` obliga a reescribir formularios, dos de ellos del cotizador (prohibido), con riesgo alto y poco beneficio hoy.
- **B (recomendada): los seis con origen verificado, más el sub-parcial del menú:** `_head`, `_nav` (con `_nav_item`), `_mensajes` (solo el bloque de la base), `_paginacion`, `_estado_vacio` y `_confirmacion_post` (solo el formulario, en cuatro páginas). **Se difieren** `_header` (sin origen), `_footer` (una copia de 6 líneas) y `_campo_formulario`, que **nace con un uso real** cuando la 09 escriba su primer formulario nuevo. *Pros:* cada parcial reemplaza código que ya existe; el menú, la pieza más grande, queda en un solo archivo para la 15-02 y la 09; no toca el cotizador. *Contras:* la definición queda cumplida a medias: hay que anotarlo en la definición (la edita el desarrollador) y la 09 tendrá que crear `_campo_formulario`.
- **C: solo los que hoy se copian entre archivos:** `_head`, `_paginacion`, `_estado_vacio` y `_confirmacion_post`. El menú y los mensajes se quedan en `base.html`. *Pros:* el cambio más chico y de menor riesgo. *Contras:* `base.html` sigue de 300 líneas; la 15-02 (menú móvil) editaría la base; los mensajes y el menú no quedan reutilizables.

### D2 · Dónde vive el menú lateral y cómo marca la ruta activa · **Resuelta: B** [dicho, 2026-12-18] ~~Abierta (`PENDIENTE_DESARROLLADOR`; bloquea el paso 8)~~

- **A: `_nav.html` es el `<aside>` actual, movido tal cual** (con las 17 comparaciones de ruta repetidas). *Pros:* el HTML que sale es **idéntico** al de hoy; cero riesgo en la ruta activa y en `index.js`. *Contras:* el mismo bloque de seis líneas sigue escrito 16 veces; la 15-02 y la 09 editarían 16 lugares.
- **B (recomendada): `_nav.html` más `_nav_item.html`.** El menú queda escrito una vez por grupo y cada enlace es un `{% include 'partials/_nav_item.html' with ruta='lista_pedidos' icono='toc' texto='Listado Pedidos' %}`; la regla de ruta activa se escribe **una sola vez**. Se incluye **sin `only`** (necesita `request`). *Pros:* unas 80 líneas menos; una sola regla de «activo», que es justo el contrato con `index.js`; la 15-02 y la 09 editan un lugar. *Contras:* 16 `{% include %}` más por página (costo de dibujo mínimo, pero se **mide**: ver los pasos 2 y 19); un nombre de ruta mal escrito falla recién al dibujar (la guardia G5 y la prueba C1 lo cubren); el HTML cambia en espacios en blanco (no en estructura: se compara normalizado).
- **C: el menú sale de datos en Python** (una lista de grupos y enlaces, entregada por un procesador de contexto o una etiqueta de plantilla). *Pros:* la 09 podría filtrar por rol sin tocar plantillas. *Contras:* es **código nuevo en Python** con pruebas propias y toca `settings.py` (consulta previa y un procesador de contexto más en cada petición); no es «solo plantillas»; adelanta una necesidad de la 09 sin que esté decidida. No la recomiendo aquí.

*Compatible con cualquiera:* el enlace activo sigue llevando `text-primary` y vive dentro de `.accordion-content`, para que `index.js` siga abriendo el acordeón (E1).

### D3 · Qué hace `_head.html` con los CDN y la configuración de Tailwind mientras existan · **Resuelta: A** [dicho, 2026-12-18] ~~Abierta (`PENDIENTE_DESARROLLADOR`; bloquea el paso 7)~~

Contradicción de fondo (aviso 1): la definición dice que en la 08-03 el acceso «deja de tener su propia copia del `<head>` y de la configuración de Tailwind», y que la 08-05 «extrae la configuración de `base.html` y `login.html`». Las dos cosas no pueden ser verdad a la vez.

- **A (recomendada): `_head.html` contiene todo lo común de hoy, con los mismos CDN en el mismo orden y la configuración de Tailwind **una sola vez** (la versión más completa, la de la base).** El parámetro `con_librerias` agrega las hojas de Select2 y Summernote solo en la base. `<title>`, `charset` y `viewport` se quedan en cada archivo (así el orden del `<head>` no cambia). *Pros:* cumple la definición (el acceso pierde su copia); la 08-05 borra el bloque de **un** lugar; es el sitio natural para el `nonce` de la 08-08. *Contras:* el acceso pasa a usar la configuración con un color más (`border-dark`), que **no usa**: el cambio es invisible, pero hay que probarlo (paso 16).
- **B: igual que A, pero la configuración en un parcial propio** (`_tailwind_config.html`). *Pros:* la 08-05 borra un **archivo** y deja `_head.html` solo con recursos. *Contras:* un parcial más para algo que dura una iteración.
- **C: `_head.html` solo con lo que ya es idéntico; cada archivo conserva su configuración y sus librerías hasta la 08-05.** *Pros:* **cero** cambios de contenido en la configuración. *Contras:* contradice la definición; la duplicación (y la diferencia de `border-dark`) sigue hasta la 08-05, que tendría que extraer dos copias.

*En cualquier opción:* no se agrega ni se quita ningún CDN (`AGENTS.md`, regla 17); `_head.html` lleva su propio `{% load static %}` (concepto 4) y no se incluye con `only`.

### D4 · Nombre de la etiqueta y si se despliega sola · **Resuelta: `v8.2-parciales-plantilla`, desplegada sola, sin `collectstatic`** [dicho, 2026-12-18] ~~Abierta (`PENDIENTE_DESARROLLADOR`; bloquea solo el paso 26 y el despliegue)~~

El formato es `v<fase>.<correlativo>-<propósito>` (`despliegue.md`, sección 1). La fase es la 8 y la última etiqueta de la fase es `v8.1-estaticos-plantillas`, así que el correlativo es `.2` [verificado en documentos: `despliegue.md`, 3.25 y sección 5].

- **A (recomendada): `v8.2-parciales-plantilla`, desplegada sola.** *Pros:* sigue el patrón de `v8.1-estaticos-plantillas`; un despliegue, un propósito (`AGENTS.md`, sección 10, paso 3); si algo falla, la causa es esta iteración. **Sin `collectstatic`:** la iteración no toca `static/` (el paso 3.5 lo confirma: `git diff --stat v8.1-estaticos-plantillas v8.2-parciales-plantilla -- static pedidos/static` sale vacío) [derivado]. *Contras:* un Reload más.
- **B: `v8.2-parciales`, desplegada sola.** *Pros:* más corta. *Contras:* no dice qué parciales.
- **C: desplegarla junto con la 08-04** (las dos tocan plantillas; un solo Reload y un solo juego de pantallas). *Pros:* ahorra un despliegue. *Contras:* la 08-04 cambia los nombres de 28 plantillas en las vistas; si algo falla, no se sabe si fue un parcial o un nombre; contradice «un despliegue, un propósito». No la recomiendo.

**Respaldo previo:** no corresponde en ninguna opción (sin migraciones ni cambios de datos; `despliegue.md`, sección 2, punto 5).

### D5 · Pantallas a revisar con Playwright MCP · **Resuelta: A, diez pantallas** [dicho, 2026-12-18] ~~Abierta (`PENDIENTE_DESARROLLADOR`; bloquea los pasos 3 y 16)~~

`AGENTS.md`, sección 10, paso 5, pide revisar las pantallas tocadas a 360 × 800 y 1280 × 800, en claro y oscuro, solo contra `http://127.0.0.1:8001` y la base `manzagrafica_e2e`. Esta iteración toca **todas** las pantallas (a través de la base y del menú), así que la elección es cuántas se miran.

- **A (recomendada): las cinco de la 08-02 más las que ejercitan cada parcial nuevo.** Acceso (`_head`), detalle de pedido, listado de pedidos página 2 (`_paginacion` de íconos, **y a 360 px**, para ver el defecto de E6), Trabajo Semanal, «Nuevo pedido», listado de clientes página 2 (`_paginacion` con conteos), listado de productos página 2 (`_paginacion` de texto), listado de pagos página 2 (`_paginacion` corta), un listado **sin resultados** (por ejemplo, pedidos con una búsqueda que no existe; `_estado_vacio`) y la página de **eliminar** de un pedido o un cliente **solo con `GET`** (`_confirmacion_post`; **sin confirmar**): **10 pantallas × 2 anchos × 2 modos = 40 revisiones** antes y 40 después. *Pros:* cada parcial se ve al menos una vez; reutiliza el método de la 08-02 (peticiones, mayor `scrollHeight`, elementos, hojas, huella del DOM). *Contras:* el doble que la 08-02; las cotizaciones **no se pueden paginar** en esa base (E6): las cubren las pruebas.
- **B: las cinco de la 08-02** (20 revisiones). *Pros:* comparable con la 08-02; rápido. *Contras:* no ve la paginación, el estado vacío ni la confirmación.
- **C: A más un listado de cotizaciones**, sembrando antes algunas cotizaciones en `manzagrafica_e2e` (cambia la siembra de la 08-01: se anota). *Pros:* cubre el único listado que A no ve. *Contras:* toca la base inventada y el script de siembra; no se justifica para un listado que las pruebas ya cubren.

*Restricciones en cualquier opción:* nada de producción ni de la réplica; las páginas de eliminar y de restaurar **no se envían**; el panel (`/`) y «Respaldar BD» y «Restaurar BD» quedan fuera (`AGENTS.md`, sección 5). La 404 y la 500 propias **no se ven en el 8001** (corre con `DEBUG` activo: comprobado el 2026-12-18 en la 08-02): las cubre la suite.

### D6 · Qué hace `_paginacion.html` con los filtros y con los cuatro marcados · **Resuelta: B** (`\|urlencode`, sin `orden`; escribir R1 a R3) [dicho, 2026-12-18] ~~Abierta (`PENDIENTE_DESARROLLADOR`; bloquea el paso 11)~~

*(Decisión agregada por mí.)* Unificar la paginación obliga a elegir **qué conserva** el enlace de página, y hoy cada listado hace una cosa (E6). El **aspecto** no se unifica en ninguna opción: el parcial reproduce los cuatro que hay (`estilo='iconos'`, `'texto'`, `'texto_con_conteo'` y `'texto_corto'`), porque cambiar cómo se ven es de la Épica 15 (15-08).

- **A: reproducir cada listado tal cual** (sin `|urlencode`, sin `orden`, con `&` o `&amp;` según el listado). *Pros:* **cero** cambio de comportamiento; la iteración queda pura. *Contras:* el parcial perpetúa el defecto del registro (búsqueda con `&`, `#` o `+`) y lo deja escrito en un solo sitio; la corrección sería otra iteración.
- **B (recomendada): un solo formato para todos, con `|urlencode` en `busqueda` y `estado`, y `&amp;`** (el que ya usa la lista de clientes y fija `test_clientes_lista.py:134-144`). **No** agrega `orden`. *Pros:* la propuesta del registro se cumple justo donde corresponde (se unifica el marcado); el cambio solo se nota cuando la búsqueda lleva `&`, `#` o `+` (los espacios ya los envía el navegador como `%20`, así que el servidor recibe lo mismo) [inferido; R1 a R3 lo comprueban]; se escribe **antes** una prueba en rojo por listado (R1 a R3). *Contras:* es una corrección de comportamiento dentro de una refactorización (se declara y se prueba aparte); si se prefiere pureza estricta, es A.
- **C: B más conservar `orden`** en pedidos. *Pros:* corrige también que paginar pierde el orden elegido. *Contras:* agrega un parámetro nuevo a los enlaces; el orden por defecto aparecería siempre en la URL (`&orden=-fecha_solicitud`) a menos que se compare con el valor por defecto, lo que complica el parcial; mezcla un defecto más. Mejor como propuesta aparte.

*Pase lo que pase,* la paginación oculta bajo 640 px en pedidos y cotizaciones (E6) **se conserva** en esta iteración y queda anotada como propuesta.

### D7 · Mensajes y AUD-05-004 · **Resuelta: A** (`restaurar_bd.html` no se toca; AUD-05-004 sigue abierto) [dicho, 2026-12-18] ~~Abierta (`PENDIENTE_DESARROLLADOR`; bloquea el paso 9)~~

*(Decisión agregada por mí.)* `_mensajes.html` toma solo el recorrido de la base (E5). La tarjeta de `restaurar_bd.html` es otra pieza, y AUD-05-004 (que el desarrollador dejó «sin corregir» el 2026-11-06 y asignó a la Épica 08) se decide aquí:

- **A (recomendada): no tocar `restaurar_bd.html`.** El bloque de mensajes de `restaurar_bd` se queda como está; `_mensajes.html` es solo el de la base. AUD-05-004 **sigue abierto** y se reasigna (por ejemplo, a la 15). *Pros:* refactorización pura; la tarjeta de éxito de la restauración sigue viéndose igual. *Contras:* el defecto sigue.
- **B: eliminar el recorrido propio de `restaurar_bd` y mostrar el resultado de otra forma.** *Pros:* cierra AUD-05-004. *Contras:* cambia lo que se ve **justo después de restaurar la base** (la tarjeta «¡Base de Datos Restaurada Exitosamente!» desaparecería o se rediseñaría) y esa pantalla es solo de superusuario y solo se ve con `11.9` de `pruebas.md`; no es refactorización.
- **C: que la tarjeta exija un texto propio de la restauración** (la otra salida que ya anotaba la auditoría). *Pros:* corrige sin quitar la tarjeta. *Contras:* toca la vista que escribe el mensaje y su prueba; es una corrección, no un parcial.

## Supuestos del redactor (sin decisión; el desarrollador puede vetarlos al aprobar el inicio)

- **S1 · `templates/partials/` es una carpeta plana** y los nombres de los parciales son los de la definición (con guion bajo). Un parcial nuevo en el futuro se agrega ahí.
- **S2 · Todos los `{% include %}` llevan el nombre literal** (no en una variable): una guardia lo exige.
- **S3 · Sin código nuevo en Python.** No se agregan etiquetas de plantilla, procesadores de contexto ni cambios en las vistas (por eso D2-C no se recomienda).
- **S4 · Un commit por bloque** (cabeza, menú, mensajes, vacíos, paginación y confirmación; ver los pasos) y un solo despliegue. Permite revertir un parcial sin deshacer los otros; el desarrollador puede juntarlos.
- **S5 · `_head.html` no incluye `charset`, `viewport` ni `<title>`** (D3), para no cambiar el orden del `<head>`.
- **S6 · La huella del DOM (paso 3) se usa solo si es estable:** dos cargas seguidas de la misma pantalla, antes de mover, deben dar la misma huella; si no, se usa el conteo de elementos y las peticiones, como en la 08-02.
- **S7 · Los nombres de las pruebas** van en castellano (`AGENTS.md`, regla 18): `test_el_menu_marca_la_ruta_activa`, etc.
- **S8 · Las bitácoras y el registro** llevan conteos y rutas, nunca capturas ni datos de clientes (`AGENTS.md`, sección 7, regla 4).

## Pasos

Cada paso se anota en la bitácora de ejecución. **Qué bloquea qué:** D1 bloquea el paso 4; D2, el 8; D3, el 7; D5, los pasos 3 y 16; D6, el 11; D7, el 9; D4, el 26. **Por qué este orden:** (1) se mide el «antes» con la estructura vieja, porque después ya no se puede; (2) las pruebas se escriben **primero** y las de estructura se ven fallar por la razón correcta (`AGENTS.md`, regla 15); (3) los parciales se hacen **de a uno**, del que más pantallas toca al que menos, con las pruebas y la suite entre uno y otro; (4) al final se mide de nuevo y se compara; (5) los documentos se escriben con lo que de verdad pasó.

### Bloque A · Antes de tocar nada

0. **Deriva.** `git status --short` y `git log --oneline 5afb100..HEAD -- templates pedidos/templates pedidos/tests static docs/operacion/despliegue.md`. Si algo cambió (por ejemplo, una iteración de la Épica 14 que toque un listado), se vuelven a leer E1 a E9 y se avisa: los números de este documento valen para `5afb100`.
1. **Aprobación y consulta previa** (`AGENTS.md`, sección 6). `templates/` no figura en «Permitido sin consulta» (`AGENTS.md:145` nombra `pedidos/`, `docs/`, `scripts/` y `_planificacion/`), y esta iteración **edita `templates/base.html` y `templates/registration/login.html` y crea `templates/partials/`**. El desarrollador aprueba el inicio, resuelve D1 a D7 y confirma S1 a S8. Texto propuesto para que no haga falta pedirlo cada vez: «Textos para `AGENTS.md`, `DESIGN.md` y `README.md`», punto 3.
2. **Línea base del código.** `python manage.py test pedidos` (1.184 pruebas y 2 omitidas el 2026-12-18; se vuelve a contar), `check`, `check --deploy` con `DEBUG=False`, `SEGURIDAD_PRODUCCION=True` y una clave generada (`despliegue.md`, sección 2), `makemigrations --check --dry-run` y `findstatic` de los tres estáticos. **Además**, el número de consultas y el tiempo de dibujo de seis pantallas (acceso, detalle, listado de pedidos, listado de clientes, «Nuevo pedido» y Trabajo Semanal) en local, con la base de pruebas: es la referencia contra la que el paso 21 comprueba que los `{% include %}` no suben las consultas. Todo a la bitácora.
3. **Línea base del navegador (D5).** Levantar el 8001 como manda `AGENTS.md`, sección 5, y entrar por `…/accounts/login/?next=/pedidos/lista/`. Por cada pantalla de D5, ancho y modo: la lista de peticiones (`browser_network_requests` con `static: true`), el **mayor `scrollHeight` entre todos los elementos**, el número de elementos y de hojas de estilo, la clase `dark` y, **solo si es estable** (S6), una **huella del DOM** (un `browser_evaluate` de solo lectura que reduce `document.body.innerHTML` a una cadena sin espacios sobrantes ni valores de `csrfmiddlewaretoken` y calcula un número de control). **Para el menú:** el texto del enlace con la clase `text-primary` y el `id` del acordeón abierto, por pantalla. **Para la paginación a 360 px:** si el pie de pedidos muestra o no algún control (el defecto de E6), con un `browser_evaluate` de solo lectura que cuenta los enlaces visibles del pie. Sin capturas de imagen: la comparación es numérica, como en la 08-02. Apagar el servidor y comprobar `000`.

### Bloque B · Primero las pruebas

4. **Pruebas de caracterización (verdes hoy y deben seguir verdes), en `pedidos/tests/test_parciales.py`** (propuesta; ver «Pruebas y guardias nuevas»): C1 a C7. Se escriben **contra el código de hoy** y se ven pasar. Si una no pasa hoy, está mal escrita: se corrige **antes** de tocar nada. Para C2 (el `<head>`), la lista de recursos esperada se **copia de la salida de hoy**, no se deduce.
5. **Guardias de estructura (rojas hasta mover el código):** G5 a G11, en `pedidos/tests/test_plantillas_y_estaticos.py` (o en el archivo de parciales). Se ven fallar **por la razón correcta**: G8 (la configuración de Tailwind aparece 2 veces en `templates/`, debe ser 1), G9 (`base.html` y `login.html` no incluyen `_head.html`), G10 (la paginación se repite en cinco listados), G5 (0 `{% include %}`, el mínimo es 34), G11 (`partials/` no existe). G6 y G7 pasan en vacío hoy: llevan un mínimo para no hacerlo (ver su tabla).
6. **Regresiones en rojo (solo si D6 = B o C):** R1 a R3: una búsqueda con `&` (`Tom & Jerry`) en pedidos, productos y cotizaciones debe aparecer codificada en los enlaces de página. Se ven fallar hoy (el marcado no codifica) y pasan al llegar el paso 11. Si D6 = A, no se escriben.

### Bloque C · Un parcial a la vez (un commit por bloque, S4)

Un comando por llamada y cortos (los comandos largos fallan en esta consola; `AGENTS.md`, sección 5). Después de **cada** parcial: C1 a C7 y las guardias que correspondan en verde, y las pruebas del módulo afectado; la suite completa va al final (paso 15). Si cae una prueba que no es de las listadas, **se detiene y se consulta**.

7. **`_head.html` (D3).** Crear `templates/partials/_head.html` con `{% load static %}` propio, con los recursos de hoy en el **mismo orden** (ícono, `preconnect`, Google Fonts, Material Icons, Tailwind, configuración, `{% if con_librerias %}` Select2 y Summernote `{% endif %}`, `index.css`). En `base.html` y `login.html`, reemplazar esas líneas por `{% include 'partials/_head.html' %}` (la base con `with con_librerias=True`) y dejar `charset`, `viewport` y `<title>` donde están. Subir `MINIMO_STATIC` de 6 a 4 (los `{% static %}` ya no están repetidos). **Comprobar:** C2 (misma lista de recursos, mismo orden), G8 (una sola configuración de Tailwind) y G9, más las pantallas de acceso y «Nuevo pedido» en el 8001.
8. **`_nav.html` y `_nav_item.html` (D2).** Mover el `<aside>` a `partials/_nav.html`; con D2 = B, escribir `_nav_item.html` y reemplazar los 16 enlaces por sus `{% include %}`. **Sin `only`**. `base.html` incluye `_nav.html`. **Comprobar:** C1 (los 17 nombres de ruta marcan su enlace y su acordeón), C7 (el cierre de sesión lleva su `csrfmiddlewaretoken`), G6 (ningún parcial con formulario o `request` se incluye con `only`) y, en el 8001, que el acordeón correcto se abre en dos pantallas por grupo.
9. **`_mensajes.html` (D7).** Mover el recorrido de mensajes de la base. `restaurar_bd.html` **no** se toca con D7 = A. **Comprobar:** C3 y `test_contrato_error` en verde.
10. **`_estado_vacio.html`.** Escribir el parcial con las tres presentaciones de E7 y reemplazar el `{% empty %}` de los cinco listados (`with … only`, con `{% url … as … %}` para los enlaces). **Comprobar:** C5 (el texto de cada listado vacío) y, en el 8001, un listado de pedidos sin resultados.
11. **`_paginacion.html` (D6).** Escribir el parcial con los cuatro estilos de E6 y reemplazar el pie de los cinco listados (`with … only`). **Comprobar:** C4 (los enlaces de página de cada listado, con el formato exacto de `test_clientes_lista.py:134-144`), R1 a R3 en verde (si D6 lo pide) y, en el 8001, la página 2 de cuatro listados.
12. **`_confirmacion_post.html`.** Escribir el parcial con el formulario de E8 y reemplazarlo en `cliente_`, `cotizacion_`, `pago_` y `producto_confirm_delete.html`. **Sin `only`** (usa `csrf_token`). **`pedido_confirm_delete.html` no se toca.** **Comprobar:** C6 (el formulario, el token, `data-bloquear-envio="Eliminando…"` y la URL de «Cancelar» de cada una) y, en el 8001, la página de eliminar **solo con `GET`**.
13. **Revisión de estructura.** `git grep` confirma: ninguna plantilla de `pedidos/` contiene `page_obj.next_page_number` ni `tailwind.config`; `base.html` tiene unas 75 líneas (con D1 = B y D2 = B); los siete archivos están en `templates/partials/`; y G5 a G11 pasan.

### Bloque D · Comprobar en local

14. **Comprobar el resultado en Git y en disco.** `git status --short`: los archivos nuevos de `templates/partials/` y las modificaciones esperadas; **ningún** archivo de `static/`, `settings.py`, vistas, modelos o migraciones.
15. **Suite completa.** `python manage.py test pedidos`: 1.184 + las nuevas, `OK`, 2 omitidas; **ninguna prueba existente cambia de resultado** salvo `MINIMO_STATIC` (paso 7).
16. **Pantallas (D5).** Repetir el paso 3 sobre la estructura nueva y comparar: **mismo número de peticiones** en el mismo orden, todas con 200 salvo la redirección de Tailwind, **mismo mayor `scrollHeight`**, mismos elementos y hojas, **misma huella del DOM** (si fue estable), mismo enlace activo y mismo acordeón abierto, y el mismo comportamiento de la paginación a 360 px (si hoy no se ve, sigue sin verse: es lo que se conserva). Consola sin errores propios. Servidor apagado (`000`) y navegador cerrado.
17. **Mutaciones** (cada una vista en rojo y deshecha con la herramienta de edición, no con Git): **M1** un nombre mal escrito en un `{% include %}` (`'partials/_hed.html'`) → G5 falla; **M2** quitar `{% load static %}` de `_head.html` → la prueba que dibuja los parciales (G11) falla; **M3** agregar `only` al `{% include %}` de `_nav.html` → C7 y C1 fallan; **M4** cambiar el nombre de una ruta en un `_nav_item` → C1 falla; **M5** quitar `|urlencode` del parcial de paginación → R1 a R3 fallan (si D6 lo pide); **M6** agregar una segunda configuración de Tailwind a `login.html` → G8 falla; **M7** crear un parcial que nadie incluye → G7 falla. Si una mutación **no** pone en rojo su guardia, la guardia no vale y se rehace.
18. **Revisiones de Django.** `check`, `check --deploy` (solo `W005` y `W021`), `makemigrations --check --dry-run` → `No changes detected`, `findstatic` de los tres estáticos (siguen en `static/`) y `collectstatic --noinput --dry-run` (los mismos tres archivos propios y ninguno nuevo: la prueba de que no se tocó `static/`).
19. **Consultas y tiempo.** Repetir la medición del paso 2: el número de consultas **no cambia** (es plantillas, no consultas); el tiempo de dibujo se anota (criterio relativo, sin tope: se avisa, no bloquea; con D2 = B se espera un aumento pequeño por los 16 `{% include %}`).

### Bloque E · Documentos y entrega

20. **`despliegue.md`:** escribir la sección 3.26 con el texto de «Cambios de `despliegue.md`» (la fila de la sección 5 se agrega al desplegar, no antes).
21. **Textos para los documentos protegidos:** se entregan al desarrollador tal como están en «Textos para `AGENTS.md`, `DESIGN.md` y `README.md`», sin editar esos archivos.
22. **Archivo de evidencia:** crear `evidencia-08-frontend/evidencia-08-03.md` con la plantilla 6.3 de `_planificacion/README.md` y las preguntas de «Evidencia de producción».
23. **Bitácora de ejecución** (`bitacora-08-03-ejecucion.md`) con la plantilla 6.2: pruebas antes y después, rojos y mutaciones, pantallas revisadas, consultas y tiempos, y lo no verificado.
24. **Registro y auditoría:** fila de la 08-03 y sección 0 del registro; en `auditoria-tecnica.md`, una **nota** en AUD-05-004 (según D7) y en AUD-06-001 («el menú vive en `partials/_nav.html`»); las propuestas de E6 (paginación oculta bajo 640 px y `orden` que se pierde) en la sección 4 del registro. `decisiones.md`: solo si el desarrollador pide una RDA.
25. **Entrega.** Estado **`En revisión`** (`AGENTS.md`, sección 10, paso 8). Resumen, archivos modificados, «no requiere respaldo previo» y un mensaje de commit de una línea y **200 caracteres o menos**, por ejemplo: `Épica 8 - Iteración 08-03: extrae head, menú, mensajes, paginación, estados vacíos y confirmación a templates/partials/ con include, con pruebas de caracterización y guardias`. La etiqueta y el despliegue son del desarrollador.
26. *(Del desarrollador)* etiqueta (D4), commit, push, despliegue y día 0 según «Despliegue, evidencia y retroceso».

## Cambios de `despliegue.md`

Se escriben en el paso 20. No se editan antes porque describirían archivos que aún no existen.

### 3.5 Archivos estáticos: sin cambio

El comando de 3.5 (`git diff --stat <anterior> <etiqueta> -- static pedidos/static`) **sale vacío** en esta iteración y el paso se salta. No hace falta tocar el texto.

### 3.26 Despliegue de la 08-03 (`v8.2-parciales-plantilla`): parciales de plantilla (estructura del texto)

Se redacta al desplegar, con las cifras reales. Estructura:

- **Encabezado:** qué cambia (siete parciales; **sin migraciones, sin `pip` y sin `collectstatic`**), etiqueta (D4), partida y retroceso `v8.1-estaticos-plantillas`, y el aviso de que **las plantillas se leen al arrancar la primera petición, así que el Reload es obligatorio** y que **ninguna pantalla cambia** [según D6, con la salvedad de los enlaces de página].
- **A. Antes (en tu PC):** suite en verde; `makemigrations --check --dry-run` sin cambios; `git diff --stat v8.1-estaticos-plantillas HEAD -- . ":(exclude)_planificacion" ":(exclude)docs"` debe mostrar **solo**: `templates/base.html` y `templates/registration/login.html`; los siete parciales nuevos; los listados y páginas de eliminar que cambian; las pruebas nuevas y la guardia de la 08-02 con su mínimo corregido; y los textos de `AGENTS.md`, `DESIGN.md` y `README.md` si el desarrollador los edita en el mismo commit. Los diffs de `static/`, `settings.py`, `requirements.txt`, `pedidos/migrations`, `pedidos/models` y `pedidos/views` salen **vacíos**.
- **B. Orden:** el de «Despliegue, evidencia y retroceso», abajo.
- **C. Retroceso** y **D. Resultado del día 0** (se llena después).

## Textos para `AGENTS.md`, `DESIGN.md` y `README.md`

Los edita el desarrollador **en el mismo commit que la ejecución** (no antes: describirían una estructura que aún no existe). Cada propuesta lleva lo que pide `AGENTS.md`, sección 2. **Los números de línea valen para el commit `5afb100`.**

### 1. `AGENTS.md`, sección 8, regla 17, línea 178

- **Texto actual:** `17. **Interfaz.** Las plantillas extienden `base.html` (en `templates/`) y siguen `DESIGN.md`. No se agregan recursos nuevos desde CDN. Texto y controles cumplen contraste WCAG 2.2 AA y tienen foco visible.`
- **Texto propuesto:** `17. **Interfaz.** Las plantillas extienden `base.html` (en `templates/`), arman las piezas repetidas con los parciales de `templates/partials/` (`{% include %}`; los que llevan formulario o usan `request` no se incluyen con `only`) y siguen `DESIGN.md`. No se agregan recursos nuevos desde CDN. Texto y controles cumplen contraste WCAG 2.2 AA y tienen foco visible.`
- **Por qué:** sin la regla escrita, una pantalla nueva volvería a copiar la paginación o el menú, y un `only` mal puesto dejaría un formulario sin token CSRF **sin ningún error**. **Si no se cambia:** la regla de `only` solo vive en la guardia G6 y en esta iteración.

### 2. `AGENTS.md`, sección 4, línea 47

- **Texto actual:** `- **Interfaz:** plantillas globales (la base, las páginas de error y el acceso) en `templates/` y las de cada pantalla en `pedidos/templates/pedidos/`; estáticos propios en `static/` (`static/css/index.css`, `static/js/index.js`); estilos con Tailwind CSS, jQuery, Select2, Summernote y SweetAlert2.`
- **Texto propuesto:** `- **Interfaz:** plantillas globales (la base, las páginas de error y el acceso) y sus parciales en `templates/` (los parciales, en `templates/partials/`) y las de cada pantalla en `pedidos/templates/pedidos/`; estáticos propios en `static/` (`static/css/index.css`, `static/js/index.js`); estilos con Tailwind CSS, jQuery, Select2, Summernote y SweetAlert2.`
- **Por qué:** `templates/partials/` es una carpeta nueva que un agente debe conocer. **Si no se cambia:** el agente puede crear un parcial en `pedidos/templates/`.

### 3. `AGENTS.md`, sección 6, línea 145 («Permitido sin consulta»)

- **Texto actual:** `**Permitido sin consulta:** editar `pedidos/` (salvo `pedidos/migrations/`), `docs/`, `scripts/` y `_planificacion/` (salvo `_planificacion/README.md`); ejecutar los comandos de la sección 5; leer el repositorio.`
- **Texto propuesto:** `**Permitido sin consulta:** editar `pedidos/` (salvo `pedidos/migrations/`), `templates/`, `static/`, `docs/`, `scripts/` y `_planificacion/` (salvo `_planificacion/README.md`); ejecutar los comandos de la sección 5; leer el repositorio.`
- **Por qué:** desde la 08-02 las plantillas globales y los estáticos viven en `templates/` y `static/`, que la lista no nombra: **editarlos exige consulta previa por omisión**, y cada iteración de la Épica 08 tendría que pedirla. **Si no se cambia:** cada iteración pide la consulta (como esta, en el paso 1). *El desarrollador puede preferir mantener la consulta: es una decisión suya, y la propuesta no es parte de D1 a D7.*

### 4. `DESIGN.md`, sección 5 («Componentes»), tabla de las líneas 95 a 102

- **Texto actual:** la tabla describe barra lateral, inputs, selectores con búsqueda, editor, **modal de confirmación** y página de error. No define paginación, mensajes ni estado vacío.
- **Texto propuesto (filas nuevas, después de «Modal de confirmación»):**
  `| Paginación | Un pie de listado con «Página X de Y» y enlaces a la página anterior y siguiente, que conservan la búsqueda y el estado del listado (con la búsqueda codificada para la dirección). Hoy conviven cuatro presentaciones (íconos, texto, texto con conteo y texto corto); su unificación es de la Épica 15. |`
  `| Mensajes | Los errores de una acción se muestran en una caja roja con `role="alert"` arriba del contenido; los mensajes de éxito no se muestran (la excepción es el resultado de restaurar la base). |`
  `| Estado vacío | Cuando una lista no tiene filas, una fila con un ícono y una frase que dice qué hacer («Comienza agregando…»); en los listados con búsqueda, el texto apunta a cambiar la búsqueda. |`
- **Por qué:** son componentes que ya existen y que ahora tienen un solo archivo; `DESIGN.md` es la fuente de verdad del diseño y la Épica 15 los rediseña. **Si no se cambia:** la Épica 15 parte de un documento que no los nombra. *Además:* la fila «Modal de confirmación» dice que toda acción irreversible se confirma «en un modal», pero las páginas de eliminar de clientes, cotizaciones, pagos, pedidos y productos son **páginas** (E8); conviene que el desarrollador decida si el documento describe lo que hay o lo que se quiere.

### 5. `README.md`, sección 4 («Organización del repositorio»), línea 58

- **Texto actual:** `├── templates/           Plantillas globales: la base, las páginas de error y el acceso`
- **Texto propuesto:** `├── templates/           Plantillas globales (la base, las páginas de error y el acceso) y sus parciales (`partials/`)`
- **Por qué:** la carpeta nueva `templates/partials/` no aparece. **Si no se cambia:** el árbol del `README` queda corto. (La 08-04 volverá a tocar estas líneas.)

## Despliegue, evidencia y retroceso

### Respaldo previo

**No corresponde.** `despliegue.md`, sección 2, punto 5, exige respaldo verificado «si el despliegue toca datos o esquema»: éste no cambia ninguna tabla ni dato (sin migraciones). El respaldo automático de los días 1 y 15 sigue su curso. **Resultado (2026-12-19): sin respaldo previo** [dicho], como correspondía.

### Orden del despliegue (lo hace el desarrollador; texto base de 3.26 B)

Desde la consola Bash de PythonAnywhere, en la raíz del proyecto y con el entorno virtual activo (variables `PROYECTO` y `VENV` de `despliegue.md`, sección 0).

1. Etiqueta anotada y `git push` (sección 1); en el PC, el diff de A.
2. **Checkout** (3.2): `git fetch origin --tags` y `git checkout <etiqueta>` (nunca `git pull`); `git describe --tags` → la etiqueta; `git status --short` **vacío**.
3. **Sin `collectstatic`.** Comprobar que el paso 3.5 sale vacío: `git diff --stat v8.1-estaticos-plantillas <etiqueta> -- static pedidos/static` no debe mostrar nada. **Si muestra algo, no es esta iteración: detente y avisa.**
4. **Antes del Reload, comprobar que cada plantilla se carga** (P1 de abajo): 

   ```bash
   python manage.py shell -c "from django.template.loader import get_template as g; [g(n) for n in ('base.html','404.html','500.html','registration/login.html','partials/_head.html','partials/_nav.html','partials/_nav_item.html','partials/_mensajes.html','partials/_paginacion.html','partials/_estado_vacio.html','partials/_confirmacion_post.html')]; print('plantillas OK')"
   ```

   imprime `plantillas OK`. **Por qué antes del Reload:** si el nombre de una plantilla estuviera mal, es mejor enterarse con la aplicación vieja aún sirviendo. *(Compilar una plantilla no resuelve los `{% include %}` de adentro: eso lo cubre la guardia G5 en tu PC; esta línea solo comprueba que los archivos existen en el servidor.)*
5. `python manage.py makemigrations --check --dry-run` → `No changes detected`; `migrate --plan` → `No planned migration operations.`; `check --deploy` → solo `W005` y `W021`. Si sale otra cosa, **no recargues**: `git checkout v8.1-estaticos-plantillas`.
6. **Un solo Reload** (3.6), con una sola línea `Starting uWSGI`; anota su hora y el `aplicacion_lista` de `arranque-en-frio.md`. **Las plantillas no suben el arranque en frío** (se leen al dibujar la primera página) [inferido; el día 0 lo mide].
7. **Día 0** (P2 a P4 de abajo), **sin escribir datos de prueba**: acceso con estilos, listado de pedidos con su menú y el acordeón correcto abierto, página 2 de un listado, la página de eliminar **solo para mirarla, sin confirmar**, una dirección que no existe (la 404 con su menú) y, **al final**, «Cerrar Sesión» y volver a entrar (ver P3). `server.log` desde el último `Starting uWSGI`: **cero** `TemplateDoesNotExist` y **ningún** `nivel=ERROR` nuevo.

### Retroceso

- `retroceso.md`, **caso 1** (sin migraciones): `git checkout v8.1-estaticos-plantillas`, `python manage.py check` y un Reload. **No hace falta `collectstatic`**: esta iteración no cambia `static/`, así que `staticfiles/` es la misma que la de la `v8.1` [derivado]. (**Ojo:** un retroceso aún más atrás, a `v7.5-deuda-tecnica-menor`, **sí** lo exige, porque `staticfiles/pedidos/` se borró el 2026-12-18.)
- **Se retrocede** ante una aplicación que no levanta, un `TemplateDoesNotExist` en cualquier pantalla, el acceso o el listado de pedidos sin estilos, el menú ausente o con el acordeón equivocado, un **`403` al cerrar sesión o al enviar un formulario** (señal de un `csrf_token` perdido por un `only`), o `makemigrations --check` distinto de `No changes detected`.
- **No hay datos que deshacer.** Con el checkout de vuelta, Git borra `templates/partials/` del servidor.
- **Resultado (2026-12-19): el retroceso no se usó** [inferido: no se informó ninguno y la iteración se cierra `Terminada`]. Ninguna de las señales de retroceso apareció.

### Evidencia de producción (la responde el desarrollador, en `evidencia-08-03.md`)

Por qué se pide: el agente no puede mirar PythonAnywhere. **Reemplaza tu usuario por `<usuario>` y la carpeta del proyecto por `<proyecto>` en lo que pegues** (`/home/<usuario>/<proyecto>/…`). **No pegues datos de clientes ni nombres de usuarios de la aplicación.** Si una respuesta no es la esperada, **no despliegues** y avisa.

- **P1 · Antes del Reload.** La salida del comando del paso 4 (`plantillas OK`) y que `git diff --stat v8.1-estaticos-plantillas <etiqueta> -- static pedidos/static` no muestra nada.
- **P2 · El arranque.** La hora del único `Starting uWSGI`, `aplicacion_lista` y `ready_in`. Referencia: 0,49 s y 1 s en la `v8.1` (una sola muestra).
- **P3 · Las pantallas, en una ventana privada.** Sin escribir nada: el acceso con estilos; el listado de pedidos con el menú a la izquierda, el grupo «Pedidos» abierto y «Listado Pedidos» marcado; la página 2 de un listado (con y sin una búsqueda); la página de eliminar de un pedido o un cliente **solo mirada**; una dirección que no existe con sesión iniciada (la 404 con su menú y estilos); y, **al final**, «Cerrar Sesión» (que debe llevar al acceso, no a un `403`) y volver a entrar. Anota cuáles viste y cuáles no. **Sin datos de clientes.**
- **P4 · Un listado vacío.** Si existe uno (por ejemplo, una búsqueda sin resultados en pedidos), que muestre su mensaje con ícono.
- **P5 · Registros.** Desde el último `Starting uWSGI`: número de `TemplateDoesNotExist` (**0** esperado), de `Traceback` y de `nivel=ERROR` antes y después.
- **P6 · El celular (opcional).** Si abres el listado de pedidos en el celular o a 360 px, anota si ves los controles de página. **Hoy no se ven** [derivado, E6]: sirve para confirmar el defecto con datos reales; no es un criterio de esta iteración.

*No se verifica desde aquí* (y la iteración no pasa a `Terminada` sin ello): que los parciales se carguen en el servidor, que el cierre de sesión funcione con el parcial del menú y que el servidor dibuje las pantallas. Cuánto cuesta dibujar la primera página en frío en PythonAnywhere **no se conoce**.

## Pruebas y guardias nuevas

Archivos: `pedidos/tests/test_parciales.py` (nuevo: caracterización y regresiones) y `pedidos/tests/test_plantillas_y_estaticos.py` (ampliado: guardias de estructura). Las pruebas de caracterización usan el cliente de pruebas de Django con un usuario de las factorías y **MySQL** (`AGENTS.md`, regla 15); las guardias de estructura leen las plantillas **como texto** y no necesitan base de datos.

### Caracterización (verdes hoy y después)

| Prueba | Qué fija | Hoy |
| :----- | :------- | :-- |
| **C1** menú | Para cada uno de los 17 nombres de ruta (`dashboard`, `estadisticas_pedidos`, `lista_pedidos`, `crear_pedido`, `trabajo_semanal`, `estadisticas_pagos`, `lista_pagos`, `ingresar_pago_general`, `lista_cotizaciones`, `crear_cotizacion`, `lista_productos`, `crear_producto`, `lista_clientes`, `crear_cliente`, `estadisticas_bd`, `respaldar_bd`, `restaurar_bd`): la pantalla correspondiente (con un superusuario para las de base de datos) marca **un solo** enlace con `text-primary`, el suyo, y —salvo el panel— dentro del acordeón correcto; además, el menú tiene los seis acordeones y los 17 enlaces. Una pantalla que no está en el menú (el detalle de un pedido) **no marca ninguno** | Verde |
| **C2** `<head>` | La lista **ordenada** de recursos (`href` y `src`) del `<head>` de `base.html` y de `login.html`, y la cantidad de configuraciones de Tailwind en cada una, copiadas de la salida de hoy | Verde |
| **C3** mensajes | Un `messages.error` se pinta con `role="alert"`; un `messages.success` **no** se pinta en la base | Verde |
| **C4** paginación | Para cada listado: con más de una página, los enlaces «anterior»/«siguiente» existen y llevan `page` y los filtros que hoy llevan, con el formato exacto de hoy (en clientes, `?page=2&amp;busqueda=Alfa`, ya fijado por `test_clientes_lista.py`) | Verde |
| **C5** estados vacíos | Cada listado sin filas muestra su texto de E7 | Verde |
| **C6** confirmación | Cada página de eliminar (las cuatro que entran y la de pedido) tiene `method="post"`, `csrfmiddlewaretoken`, `data-bloquear-envio="Eliminando…"` y «Cancelar» con la URL correcta | Verde |
| **C7** cierre de sesión | El formulario de cierre de sesión de la base lleva `csrfmiddlewaretoken` y, con el cliente en modo `enforce_csrf_checks`, un `POST` a `logout/` con ese token **no** da `403` | Verde |

### Guardias de estructura

| Guardia | Qué fija | Hoy |
| :------ | :------- | :-- |
| **G5** includes | Cada `{% include '<nombre>' %}` literal de `templates/` y `pedidos/templates/` se resuelve con `engines['django'].get_template(nombre)`; exige **al menos 34**; y falla si aparece un `{% include %}` con el nombre en una variable (concepto 7) | **Rojo** (0 hoy) |
| **G6** regla de `only` | Un parcial que contiene `{% csrf_token %}`, `request.`, `user.` o `messages` **no se incluye con `only`**; cuenta los parciales revisados (mínimo 4: `_nav`, `_nav_item`, `_mensajes` y `_confirmacion_post`) | **Rojo** (mínimo 4 sin cumplir) |
| **G7** huérfanos | Cada `templates/partials/_*.html` aparece en al menos un `{% include %}` | **Rojo** (no existe la carpeta; mínimo 7) |
| **G8** una configuración | `tailwind.config` aparece **una sola vez** en `templates/` y `pedidos/templates/` (hoy, en `_head.html`) | **Rojo** (2 hoy) |
| **G9** una cabeza | `base.html` y `registration/login.html` incluyen `partials/_head.html` y no repiten sus `<link>` ni `<script src>` de recursos | **Rojo** |
| **G10** una paginación | Ningún listado de `pedidos/templates/pedidos/` contiene `next_page_number` ni `previous_page_number` (solo `_paginacion.html`) | **Rojo** (5 hoy) |
| **G11** parciales dibujables | Cada parcial se dibuja con un contexto mínimo sin lanzar `TemplateDoesNotExist` ni `TemplateSyntaxError` (esto detecta, por ejemplo, un `{% load %}` que falta) | **Rojo** (no existen) |
| **G1 ajustada** | `MINIMO_STATIC` de 6 a **4** (ver E4) | Se ajusta al mover el `<head>` (paso 7) |

### Regresiones en rojo (solo si D6 = B o C)

| Prueba | Qué fija | Hoy |
| :----- | :------- | :-- |
| **R1** pedidos | Con la búsqueda `Tom & Jerry` y más de una página, el enlace «siguiente» lleva `busqueda=Tom%20%26%20Jerry` | **Rojo** |
| **R2** productos | Igual | **Rojo** |
| **R3** cotizaciones | Igual (con cotizaciones creadas por la factoría: la base del 8001 no tiene) | **Rojo** |

- **Boceto de G5, para ajustar al escribirla (no es código del repositorio):**

```python
PATRON_INCLUDE = re.compile(r"""\{%\s*include\s+(['"])(?P<nombre>[^'"]+)\1""")
PATRON_INCLUDE_VARIABLE = re.compile(r"""\{%\s*include\s+(?!['"])""")
# Reutiliza _referencias(PATRON_INCLUDE, 'nombre') de la 08-02; con subTest por cada una:
#   motor.get_template(nombre)  -> TemplateDoesNotExist / TemplateSyntaxError = defecto
# y exige len(referencias) >= MINIMO_INCLUDE (34, fijar al escribirla).
```

- **Cómo se amplían G1 y G2 sin repetir código:** `_plantillas()` y `_referencias()` de `test_plantillas_y_estaticos.py` ya recorren `templates/` (incluida `partials/`) y `pedidos/templates/`; G5 los **reutiliza**. G2 (los `{% extends %}`) no cambia. Lo único que cambia en lo existente es `MINIMO_STATIC` (6 → 4).
- **Lo que no cubren:** un `{% url ruta %}` con una ruta mal escrita **dentro** de `_nav_item.html` (C1 lo cubre al dibujar cada pantalla), un parcial que depende de una variable que la pantalla olvidó pasar (se dibuja vacío, sin error: C4 y C5 lo cubren por listado) y el aspecto (lo cubren las revisiones de pantalla, no la suite).
- **No hay prueba automática** de que el servidor de PythonAnywhere dibuje las pantallas: es producción.

## Cómo se demuestra cada cosa

1. **Que no cambió ninguna pantalla:** C1 a C7 verdes antes y después; mismas peticiones, mismos 200, mismo mayor `scrollHeight`, mismos elementos y hojas, misma huella del DOM (si fue estable) y mismo acordeón abierto en las pantallas de D5, antes y después (pasos 3 y 16); la suite en verde sin más cambios que `MINIMO_STATIC`.
2. **Que una referencia rota no pasa desapercibida:** G5 a G11 en rojo antes de mover y en verde después; mutaciones M1 a M7 en rojo y deshechas.
3. **Que `only` no dejó un formulario sin token:** C7 (cierre de sesión con `enforce_csrf_checks`), C6 (las cuatro confirmaciones) y la mutación M3.
4. **Que el menú sigue abriendo su acordeón:** C1 y, en el 8001, el acordeón abierto según la pantalla (contrato con `index.js`).
5. **Que no se tocó nada más:** `git diff --stat` solo muestra `templates/`, los listados y las páginas de eliminar, pruebas y documentos; **ningún** archivo de `static/`, `settings.py`, vistas, modelos, migraciones ni `requirements.txt`; `makemigrations --check` sin cambios; `collectstatic --dry-run` lista los mismos tres archivos propios.
6. **Que el arranque no subió y que las consultas no cambiaron:** consultas por pantalla iguales (paso 19); `aplicacion_lista` del día 0 junto al de la `v8.1`.
7. **Que producción sirve lo nuevo:** solo la evidencia P1 a P6.

## Criterios de aceptación

- [x] Aprobación de inicio y consulta previa del desarrollador; D1 a D7 resueltas [dicho, 2026-12-18].
- [x] `templates/partials/` con siete archivos; `base.html` y `login.html` los incluyen; `login.html` ya no tiene su configuración de Tailwind; `tailwind.config` aparece **una** vez (en `_head.html`).
- [x] Los cinco listados usan `_paginacion.html` y `_estado_vacio.html`; las cuatro páginas de eliminar usan `_confirmacion_post.html`; `pedido_confirm_delete.html`, `cotizacion_form.html` y `restaurar_bd.html` **sin tocar**.
- [x] C1 a C7 escritas **antes** de mover y vistas en verde; G5 a G11 y R1 a R3 vistas en rojo por la razón correcta y luego en verde; M1 a M7 en rojo y deshechas; suite de **1.224** pruebas `OK` (2 omitidas).
- [x] `check`, `check --deploy` (solo `W005` y `W021`) y `makemigrations --check --dry-run` sin cambios; ninguna migración; `static/`, `settings.py`, vistas y modelos sin cambios; `collectstatic --dry-run` con los mismos tres archivos propios.
- [x] Pantallas de D5 a 360 × 800 y 1280 × 800, en claro y oscuro (40 revisiones antes y después): mismas peticiones y 200, misma altura de contenido, mismos elementos y hojas, mismo acordeón abierto; servidor apagado (`000`) y navegador cerrado. *(El cierre de sesión lo cubre C7 con la protección CSRF activa; no se probó en el navegador de pruebas.)*
- [x] Consultas por pantalla sin cambio; tiempo de dibujo anotado (ruido).
- [x] `despliegue.md` 3.26 escrita; los cinco textos para `AGENTS.md`, `DESIGN.md` y `README.md` entregados **sin editar** esos archivos; `.env`, `.claude/` y `.mcp.json` sin leer ni tocar.
- [x] `evidencia-08-03.md` creada con P1 a P6; bitácora de ejecución y registro al día; estado `En revisión`; commit sugerido de una línea y 200 caracteres o menos.
- [x] **Del desarrollador, tras el despliegue (día 0):** P1 a P5 respondidas y conformes (P6 era opcional y no se hizo); un solo `Starting uWSGI` (08:41:09); cero `TemplateDoesNotExist` (0 y 0); el cierre de sesión funciona (sin 403) [consola, dicho]. Con eso pasa a `Terminada` (2026-12-19).

## Riesgos

| Riesgo | Efecto | Mitigación |
| :----- | :----- | :--------- |
| **`only` en un parcial con formulario** | `{% csrf_token %}` sale vacío **sin error** y el cierre de sesión (o una confirmación) da `403` | Regla escrita (concepto 3); G6; C7 y C6; mutación M3; el retroceso lista el `403` como motivo |
| **Falta `{% load static %}` en un parcial** | El parcial falla al dibujarse (500 en cada pantalla, porque el `<head>` está en todas) | Concepto 4; G11 dibuja cada parcial; mutación M2; el comando del paso 4 de despliegue |
| **Nombre de parcial mal escrito** | `TemplateDoesNotExist` solo al dibujar esa pantalla | G5 (resuelve cada nombre) y M1; el comando de despliegue comprueba que los archivos existen |
| **El menú deja de marcar la ruta o `index.js` ya no abre el acordeón** | Los seis acordeones aparecen cerrados; sin error | C1 verifica el enlace y el acordeón de las 17 rutas; el contrato `a.text-primary` queda escrito (E1); no se toca `index.js`; paso 16 compara el acordeón abierto |
| **Cambia el orden de los recursos del `<head>`** | Un script de configuración se ejecuta antes de que exista Tailwind; la página sale sin estilos o con otros | `_head.html` conserva el orden; C2 fija la lista ordenada; paso 16 compara la lista de peticiones |
| **Unificar la configuración de Tailwind cambia el acceso** | Un estilo del acceso cambia | El acceso no usa `border-dark` (E2); paso 16 revisa el acceso en 4 combinaciones |
| **`_head.html` o `_nav.html` rotos rompen también la 500** | La página de error propia deja de dibujarse (la 500 extiende la base) | Es el mismo riesgo de hoy con el menú dentro de `base.html`; G11 y C1 lo cubren antes de desplegar; la 500 propia solo la ven las pruebas (el 8001 corre con `DEBUG` activo) |
| **Una iteración de la Épica 14 edita un listado antes de etiquetar** | Despliegue con dos propósitos (RDA-007) o conflicto en el mismo archivo | Paso 0 y `git log` de 3.26 A |
| **El cotizador** (10-03) **edita `cotizacion_form.html`** después | Ninguno aquí: la 08-03 no lo toca | Fuera de alcance explícito; sin parcial de campos (D1-B) |
| **La paginación unificada cambia lo que se ve** | Un listado deja de verse igual | `estilo` reproduce los cuatro aspectos; C4 y el paso 16 comparan; **el defecto del celular se conserva a propósito** |
| **D6 = B corrige el enlace y alguien lo nota** | La URL de la página siguiente se ve distinta (`%20` en vez de `+` o espacio) | Declarado y probado (R1 a R3); es el mismo comportamiento del servidor [inferido] |
| **Los 16 `{% include %}` del menú alargan el dibujo de cada página** | Un tiempo de respuesta algo mayor en un servidor de un solo worker | Se mide antes y después (pasos 2 y 19); si sube de forma apreciable, se vuelve a D2 = A |
| **`MINIMO_STATIC` mal ajustado** | La guardia G1 pasa en vacío o falla sin razón | El nuevo valor (4) sale de contar los `{% static %}` que quedan; el paso 7 lo hace junto con el cambio |
| **La 08-04 renombra 28 plantillas** | Cambian los nombres que usan las vistas | Los parciales no se mueven; las guardias G2 y G5 detectan un nombre roto |
| **El hook bloquea comandos largos** | Intento perdido | Un comando por llamada (`AGENTS.md`, sección 5) |

## Contradicciones y avisos

1. **La definición se contradice entre la 08-03 y la 08-05.** El alcance 3 dice que el acceso «deja de tener su propia copia del `<head>` y de la configuración de Tailwind» (08-03); el alcance 5 dice que la 08-05 extrae la configuración «de `base.html` y `login.html`». Las dos copias no pueden desaparecer en las dos iteraciones. Esta redacción lo resuelve en D3 (la 08-03 deja **una** copia en `_head.html`; la 08-05 la quita). **No edité la definición.**
2. **`_header.html` no tiene origen.** `base.html` no tiene encabezado (hay un `<aside>` y un `<main>`); la marca del menú (`base.html:45-52`) y la del acceso (`login.html:61-68`) tienen tamaños y estilos distintos. D1 lo difiere.
3. **`_confirmacion_post.html` no existe** y la 04-01 **no** introdujo un parcial (E8). Su alcance real son cuatro de las cinco páginas de eliminar, y solo el formulario; la quinta (pedidos) lleva la doble confirmación de la 04-10.
4. **La paginación tiene cuatro marcados, no dos** (E6). El registro (sección 4, 2026-12-17) pide unificar «los dos marcados»; faltaban clientes y pagos.
5. **`DESIGN.md` y el código se contradicen en la confirmación.** La sección 5 dice que toda acción irreversible se confirma «en un modal»; clientes, cotizaciones, pagos, pedidos y productos usan una **página** de confirmación. Se propone en el texto 4 que el desarrollador decida cuál de los dos manda.
6. **«Ninguna plantilla de página repite el `<head>`…» (criterio de término de la épica) ya se cumple casi por definición para el menú:** las pantallas **extienden** la base; no la repiten. Lo que se repetía de verdad era el `<head>` del acceso.
7. **La 08-02 dijo que ampliar G1 y G2 era «una línea».** No lo es (E4): `MINIMO_STATIC` cambia de 6 a 4 y hacen falta guardias nuevas.
8. **`templates/` no está en «Permitido sin consulta»** (`AGENTS.md:145`). La 08-02 ya pidió la consulta por mover; esta pide por editar. Texto propuesto en «Textos…», punto 3.
9. **Dos defectos de la paginación aparecen de paso y esta iteración no los corrige** (D6 y «Fuera de alcance»): (a) en pedidos y cotizaciones, el pie de paginación está oculto bajo 640 px, así que a 360 px no hay cómo cambiar de página; (b) en pedidos, los enlaces de página no conservan `orden`. **Ninguno está en la auditoría ni en el registro: se proponen para la sección 4 del registro** (paso 24; destino sugerido, la Épica 14 o la 15-08). Ambos son [derivados del marcado, no probados en navegador]; el paso 3 los confirma.
10. **El menú muestra el grupo «Base de Datos» a todos los usuarios** aunque sus pantallas son solo para superusuario (`base.html:199-226` no tiene condición). No se cambia aquí; lo decide la 09-01 (D2-C lo habría adelantado).
11. **`index.js` imprime un aviso en la consola en el acceso** («No se encontraron botones de acordeón»), porque el acceso no tiene menú. No es un error de esta iteración y ya salía en la medición de la 08-02; la 08-07 ordena `index.js` por página.
12. **AUD-05-009** (`pago_form.html` llama a `$(document).ready` antes de que se cargue jQuery) está asignado a «Épica 08, iteración por definir». **No es de esta iteración** (no es un parcial ni se mueve): se propone a la 08-07 (scripts por página).
13. **`aria-label="Pagination"` está en inglés** (`pedido_list.html:242` y `cotizacion_list.html`), contra `DESIGN.md`, sección 10. Se deja como está (pantallas iguales) y se anota.
14. **La 404 y la 500 propias no se ven en el servidor de pruebas del 8001** (`DEBUG` activo, comprobado en la 08-02): las cubre la suite y, la 404, la evidencia de producción.
15. **Marcas de producción.** Todo lo de PythonAnywhere (que los parciales se carguen, que el cierre de sesión funcione, el costo del dibujo en frío) es **no verificado**.

## Resultado de la ejecución

**Ejecutada en local el 2026-12-18 (pasos 0 a 25), `En revisión`.** Sin commit, etiqueta ni despliegue; sin migraciones; sin tocar PythonAnywhere, respaldos, `.env`, `.claude/` ni `.mcp.json`; sin código nuevo en Python. Detalle en la [bitácora de ejecución](../../99_bitacora/epica-08-frontend/bitacora-08-03-ejecucion.md). Marcas: [consola] salida de un comando que corrí; [captura] lo medido con Playwright MCP en el 8001; [derivado] cálculo sobre lo anterior. Nada de producción figura como verificado.

- **Paso 0 (deriva):** árbol limpio; el único commit nuevo desde `5afb100` es el de la redacción (solo documentos) [consola].
- **Paso 2 (línea base del código):** 1.184 pruebas `OK`, 2 omitidas (1.088 s); `check`, `check --deploy` (solo `W005` y `W021`) y `makemigrations --check --dry-run` sin cambios; `collectstatic --dry-run` → 133 archivos (3 propios). **Consultas y tiempo** de 21 pantallas: 0 a 8 consultas y 5 a 30 ms [consola].
- **Paso 3 (línea base del navegador):** 40 revisiones (diez pantallas × 2 anchos × 2 modos), con el mayor `scrollHeight`, elementos, hojas, recursos, enlace activo, acordeón abierto, enlaces de página (total y visibles) y la huella del `<body>`. La huella era estable en todas **salvo «Nuevo pedido»**, que lleva un `token_envio` aleatorio en el cuerpo; para esa pantalla se usan los demás indicadores y el HTML del servidor. **Confirmado: a 360 px la paginación de pedidos tiene 2 enlaces y 0 visibles** [captura].
- **Pasos 4 a 6 (pruebas primero):** C1 a C7 pasaron antes de tocar nada; G5 a G11 y R1 a R3 en rojo por la razón correcta [consola].
- **Pasos 7 a 12 (un parcial a la vez):** `_head`, `_nav` y `_nav_item`, `_mensajes`, `_estado_vacio`, `_paginacion` y `_confirmacion_post`, con C1 a C7 y las guardias en verde después de cada uno. **Desvío:** `_estado_vacio.html` usa `texto` para el título de la presentación «completa» (la iteración decía `titulo`) [consola].
- **Paso 13 (estructura):** 34 `{% include %}` literales; `base.html` de 332 a 75 líneas; una sola configuración de Tailwind; ninguna paginación fuera del parcial [consola].
- **Paso 15 (suite):** **1.224 pruebas `OK`, 2 omitidas** (1.028 s) = 1.184 + 40; ninguna otra cambió de resultado. `MINIMO_STATIC` pasó de 6 a 4 [consola].
- **Paso 16 (pantallas, después):** **coinciden las 40 revisiones** y las listas de red de 1280 claro (17 líneas las pantallas con menú y 12 el acceso; una sola respuesta no 200, la redirección 302 de Tailwind; 60 de 60 respuestas 200 de los tres estáticos propios) [captura]. **HTML del servidor, normalizado: 20 de 21 idénticas;** el acceso difiere solo por la configuración de Tailwind unificada [consola].
- **Paso 17 (mutaciones):** **M1 a M7** en rojo y deshechas (M1 en G5, M2 en G5 y G11, M3 en 20 pruebas entre C1, C7 y G6, M4 en C1, M5 en R2, M6 en G8 y C2, M7 en G7) [consola].
- **Pasos 18 y 19:** `check`, `check --deploy` (solo `W005` y `W021`), `makemigrations --check --dry-run` → `No changes detected`; `collectstatic --dry-run` con los mismos tres archivos propios. **Consultas iguales en las 21 pantallas**; tiempos dentro del ruido; HTML +309 a +354 B (+0,5 a +1,6 %) [consola].
- **Pasos 20 a 24:** `despliegue.md` 3.26; los cinco textos propuestos (en la bitácora de ejecución); [evidencia-08-03](evidencia-08-frontend/evidencia-08-03.md); registro; notas en AUD-05-004 y AUD-06-001; las propuestas de la paginación en la sección 4 del registro.
- **Lo que no se verificó:** todo lo de PythonAnywhere; el cierre de sesión en el navegador (lo cubre C7); la 404 y la 500 propias en pantalla (el 8001 corre con `DEBUG` activo); «Nuevo pedido» y el detalle con datos reales.

### Criterios de aceptación: estado al entregar

Todos los de local, cumplidos; el último, del desarrollador tras el despliegue, ~~**pendiente**~~ **cumplido el 2026-12-19** (ver más abajo).

## Resultado del día 0 en producción (2026-12-19)

**`Terminada` (2026-12-19).** Desplegada como `v8.2-parciales-plantilla` (etiqueta anotada con objeto `cbd968c` sobre `cc6d246`; partida y retroceso `v8.1-estaticos-plantillas`, **no usado**; sin migraciones, `pip`, `collectstatic` ni respaldo previo). Marcas: [consola] salida pegada por el desarrollador; [dicho] lo afirmó él; [verificado] lo comprobé en local, con `git` de solo lectura. **El agente no vio producción.** Detalle en [`despliegue.md`, 3.26 D y sección 5](../../../docs/operacion/despliegue.md), la [evidencia 08-03](evidencia-08-frontend/evidencia-08-03.md) y la [bitácora de cierre](../../99_bitacora/epica-08-frontend/bitacora-08-03-cierre.md).

- **Antes del Reload (P1) [consola]:** `git describe --tags` → `v8.2-parciales-plantilla`; `git status --short` vacío; el diff de `static` y `pedidos/static` contra la `v8.1` sin salida (sin `collectstatic`); `plantillas OK` (11 plantillas); `makemigrations --check --dry-run` → `No changes detected`; `migrate --plan` sin operaciones; `check --deploy` solo con `W005` y `W021`.
- **Arranque (P2) [consola]:** un solo `Starting uWSGI` el 2026-12-19 a las 08:41:09 (Chile); `aplicacion_lista` **0,62 s** y `ready_in` 2 s (rango 0,28 a 0,69 s; `v8.1`: 0,49 s y 1 s). **Una sola muestra**, no atribuida al cambio.
- **Pantallas (P3 y P4) [dicho]:** los seis puntos de P3 conformes, **sin 403 al cerrar sesión** y sin errores 500; P4: la búsqueda «xxxxxx» en pedidos mostró el ícono y el texto de «no hay nada». P6 **no se hizo**.
- **Registros (P5) [consola]:** `TemplateDoesNotExist` 0 y 0; 0 coincidencias desde el Reload; `nivel=ERROR` 7 y 7; `error.log` sin entradas nuevas.
- **Suite sobre el código de la etiqueta [consola, en el PC]:** 1.224 `OK`, 2 omitidas, 2.127 s.
- ~~**Los cinco textos de `AGENTS.md`, `DESIGN.md` y `README.md`** (y la línea 41 del `README.md`, de la 08-02) **ya estaban aplicados** en `cc6d246`~~ [verificado con `git log`]~~: resueltos~~. **Corrección (2026-12-22):** la frase era inexacta. Se aplicaron los otros cuatro textos y la línea 41, pero **no** el de `AGENTS.md`, línea 145 (agregar `templates/` y `static/` a «Permitido sin consulta»): el desarrollador decidió no aplicarlo y mantiene la consulta previa [dicho].

**Tres advertencias, sin bloquear:** (1) **desfase** de unas 13 horas entre el checkout (2026-12-18, tarde) y el Reload (2026-12-19, 08:41:09); (2) el arranque es una sola muestra y las pantallas de P3 y P4 son lo que **dijo** el desarrollador, sin capturas; (3) **la 500 propia, «Nuevo pedido», el detalle de un pedido y el celular (P6) quedan sin ver con datos reales.**

### Avisos para la 08-04 (no se hacen aquí)

- **`pedidos/tests/test_mutaciones_post.py:21`** fija la carpeta `pedidos/templates/pedidos/` (`PLANTILLAS`) y lee cada plantilla por su nombre con `_plantilla(nombre)` [verificado]: al mover las 28 plantillas a carpetas por dominio, esa ruta y esos nombres dejan de encontrarlas (hay que cambiarlos en el mismo commit).
- **Los `assertTemplateUsed('pedidos/…')`** de las pruebas siguen nombrando las plantillas que se moverán: cambian con ellas. Los parciales no cambian de nombre ni de lugar.
- **G10** (que lista `pedidos/templates/pedidos/*.html` para exigir que ningún listado use `next_page_number`) debe ampliarse a las carpetas por dominio; G2 y G5 detectan un nombre roto.
- **Propuestas abiertas del registro, sección 4 (sin cambio):** la paginación de pedidos y cotizaciones oculta bajo 640 px, el `orden` que se pierde al paginar, el `aria-label="Pagination"` en inglés y «modal» en `DESIGN.md` frente a las páginas de confirmación.
