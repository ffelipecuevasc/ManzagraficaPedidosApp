# Bitácora 08-03 · Redacción

- **Fecha:** 2026-12-18
- **Iteración:** [08-03 · Parciales de plantilla](../../10_epicas/epica-08-frontend/iteracion-08-03-parciales-de-plantilla.md)
- **Tipo:** redacción, solo documentos. No se movió ni se editó ningún archivo de código, plantillas, estáticos, pruebas ni configuración. **No se ejecutó la suite, no se levantó ningún servidor y no se usó el navegador de Playwright.** No se midió nada en producción.
- **Base:** `main`, commit `5afb100`, árbol limpio al empezar (`git status --short` sin salida). `git` solo de lectura.
- **Marcas:** [verificado en documentos] lo leí en un archivo del repositorio, con ruta y línea; [consola] lo comprobé con un script de solo lectura, sin base de datos, guardado en mi carpeta temporal y no en el repositorio; [derivado] cálculo o deducción directa sobre algo verificado; [inferido] deducción mía no comprobada; [dicho] lo afirmó el desarrollador. «No verificado» se dice con esas palabras.

## Qué se leyó

- **Planificación:** `AGENTS.md` (llegó con el contexto); la definición de la Épica 08 completa; del registro, la sección 0, la tabla de la Épica 08 y la propuesta de la sección 4 sobre la paginación; de `auditoria-tecnica.md`, las filas de AUD-05-004, AUD-05-009, AUD-06-001, AUD-02-020 y las que nombran paginación; de `decisiones.md`, RDA-010, RDA-016 y RDA-032 (RDA-025 y RDA-031 solo por sus títulos); la iteración 08-02 y su bitácora de cierre (avisos para la 08-03); de la 04-01, el encabezado, la decisión (a), P1 y el inventario de las confirmaciones; de la 04-09, «Qué hay hoy», «Scripts en línea» y el insumo para la 08-08; `DESIGN.md` (secciones 4 a 10).
- **Código y plantillas:** `templates/base.html` (completa), `templates/registration/login.html` (completa), `templates/500.html`, `cliente_form.html`, `cotizacion_confirm_delete.html`, `pago_confirm_delete.html`, el pie de paginación de los cinco listados, los `{% empty %}` de los cinco listados, el formulario de las cinco páginas de eliminar, `restaurar_bd.html:104-134`, `pedido_confirm_delete.html:38-77`, `pedidos/templatetags/html_seguro.py`, `static/js/index.js` (tema, acordeones y su auto-apertura), `pedidos/views/pedidos.py:212-244`, las llamadas a `Paginator` de las vistas, `PedidosApp/settings.py` (`TEMPLATES`), `pedidos/tests/test_plantillas_y_estaticos.py` y las pruebas que nombran menú, paginación o mensajes.
- **No se leyó:** `.env` y variantes; `.claude/` y `.mcp.json`; los respaldos; el resto de las iteraciones y bitácoras; el interior de `cotizacion_form.html`, `pedido_form.html` y `cotizacion_pdf.html` (solo se contaron etiquetas y bloques: no se tocan).

## Qué se comprobó (comandos de solo lectura)

| Qué | Método | Resultado |
| :-- | :----- | :-------- |
| Base | `git status --short`, `git log` | `5afb100`, árbol limpio |
| Tamaño de las plantillas raíz | `wc -l` | `base.html` **332**; `login.html` **193**; `404.html` 27; `500.html` 33 |
| `{% include %}` hoy | `git grep` de `{% include`, `{% with` y `inclusion_tag` en `templates/` y `pedidos/templates/` | **0**; solo existe el filtro `html_seguro` |
| Quién no extiende la base | `git grep -L "extends 'base.html'"` | `cotizacion_pdf.html`, `base.html` y `login.html`; `404.html` y `500.html` sí extienden |
| Bloques que definen las pantallas | `Grep` de `{% block` | Solo `title` y `content`; `scripts` solo en `pedido_form.html:486` |
| Mensajes | `Grep` de `messages` en `pedidos/templates` | `restaurar_bd.html:116`; y `base.html:264` (leído) |
| Paginación | `Grep` de `page_obj`, `urlencode`, `is_paginated`, `page=` | Cinco listados con **cuatro** marcados; solo clientes usa `\|urlencode`; solo clientes tiene pruebas (`test_clientes_lista.py:134-144`) |
| Filtros que leen las vistas | `grep request.GET` en `pedidos/views` | pedidos: `orden`, `estado`, `busqueda`; cotizaciones: `estado`, `busqueda`; clientes y productos: `busqueda`; pagos: solo `page` |
| Paginación oculta en móvil | `git grep "hidden sm:flex-1"` | `pedido_list.html:235` y `cotizacion_list.html:160`: el único hijo de la barra es `hidden` bajo 640 px [derivado] |
| Estados vacíos | `Grep` de `{% empty %}` con contexto | Cinco listados, tres presentaciones; otros cinco no entran |
| Confirmaciones | `Grep` de `<form`, `data-bloquear-envio`, `Cancelar`, `<button` en `*_confirm_delete.html` | Cinco formularios casi iguales; `pedido_` trae `pagos_vistos` y «escribe ELIMINAR» (04-10) |
| Formularios | `git grep -c` de `custom-label` y del div de error | 34 etiquetas en cinco formularios, envolturas distintas |
| Config. de Tailwind | Lectura de `base.html:17-36` y `login.html:18-36`; `git grep -c border-dark` | No son idénticas: la base tiene `"border-dark"`; el acceso **no usa** `border-dark` (0), la base 5 |
| Menú | `git grep -c` de `resolver_match.url_name` y `class="btn-accordion` | **17** reglas de ruta y **6** acordeones en `base.html` |
| Contrato menú ↔ `index.js` | Lectura de `index.js:744-802` | La auto-apertura busca `.accordion-content a.text-primary` (`:782`) |
| Permisos de edición | `Grep` en `AGENTS.md` | `:145` «Permitido sin consulta» **no nombra `templates/` ni `static/`** |
| Siembra del 8001 | Lectura de `sembrar_base_e2e.py` y de la 08-01 | 872 clientes, 55 productos, 54 pedidos y 33 pagos; **0 cotizaciones** (las vacía y no las crea) |
| **`only` y el contexto** | **[consola]** script con plantillas en memoria (`Engine` con cargador `locmem`, procesador `request`), Django 6.0.1 | Con `only` **no llegan** `request` ni las variables del padre; solo las de `with` (tabla en el concepto 3) |
| **`{% csrf_token %}` en un parcial** | **[consola]** mismo método, `SECRET_KEY` de prueba, sin imprimir el token | Sin `only`: **con** campo; con `only` (con o sin `request`): **sin campo, sin error** |
| **Parcial inexistente** | **[consola]** mismo método | Compilar **no** falla; mostrar lanza `TemplateDoesNotExist` (no se silencia); un `include` con el nombre en una variable funciona |

**Un intento bloqueado por un hook:** un `grep -r` sin `--exclude` sobre la raíz (el hook protege `.env`). No lo reintenté por otro camino; usé `git grep`, `Grep` y `Read` dentro de las carpetas de código.

Los tres scripts de comprobación están en mi carpeta temporal (`prueba_include.py`, `prueba_include_csrf.py` y `prueba_include_falta.py`), **fuera del repositorio**, y no usan base de datos. Si el desarrollador quiere que alguna de esas comprobaciones quede como prueba automática, la guardia G6 y la prueba C7 de la iteración la cubren con la suite.

## Hechos que me pasaste: qué se confirmó y qué falla

| Hecho | Resultado |
| :---- | :-------- |
| `base.html` 332 líneas y `login.html` 193; repiten `<head>`, configuración de Tailwind y scripts; 404 y 500 extienden la base | **Confirmado**, con dos matices: el `<head>` y la configuración sí se repiten, pero **no son idénticos** (la configuración del acceso no tiene `border-dark`); los scripts repetidos son jQuery e `index.js` (el acceso no carga Select2, Summernote ni SweetAlert2) |
| Hoy ninguna plantilla usa `{% include %}` | **Confirmado** (0 coincidencias) |
| Mensajes de Django en `base.html:264` y `restaurar_bd.html:116` | **Confirmado**, pero **no son la misma pieza**: la base pinta solo los de error; `restaurar_bd` pinta cada éxito como una tarjeta de resultado (AUD-05-004) |
| Paginación en cinco listados; ¿conserva filtros? ¿`\|urlencode`? | **Confirmado** (cliente, cotizacion, pedido, producto y pago). **Solo clientes** codifica con `\|urlencode`; pedidos y cotizaciones conservan `busqueda` y `estado` pero **no `orden`** (pedidos); productos conserva `busqueda` sin codificar; pagos no tiene filtros. **Son cuatro marcados, no dos** como decía el registro |
| Confirmaciones y estados vacíos repetidos; `_confirmacion_post.html` no existe aunque la definición lo nombra | **Confirmado** (cinco y cinco); matices: la quinta confirmación (pedidos) lleva la doble confirmación de la 04-10 y **no puede entrar**, y la 04-01 **no introdujo** un parcial de confirmación (decisión (a): sin plantillas nuevas) |
| La 08-04 mueve las 28; la 08-05 saca la configuración de Tailwind; la 08-08 pide `nonce` | **Confirmado**; de ahí la contradicción de la definición (aviso 1 de la iteración) |
| G1 y G2 no cubren `{% include %}` | **Confirmado**, y la 08-02 se quedó corta al decir «una línea»: `MINIMO_STATIC` baja de 6 a 4 y hacen falta guardias nuevas (G5 a G11) |
| Refactorización pura | **Se mantiene**, con una excepción **declarada y sujeta a decisión**: D6 (codificar la búsqueda en los enlaces de página) |

**Ninguno de tus hechos falla.** Lo que cambia son los matices de arriba.

## Hallazgos de la redacción

1. **`{% csrf_token %}` sale vacío, sin error, dentro de un parcial incluido con `only`** [consola]. Es el riesgo más serio de la iteración: el cierre de sesión (un formulario `POST` dentro del menú) y las confirmaciones darían `403`. Regla escrita en el concepto 3, guardia G6, pruebas C6 y C7 y mutación M3.
2. **`_header.html` no tiene origen.** La base no tiene encabezado (D1).
3. **La paginación tiene cuatro marcados** y solo la de clientes tiene pruebas y codifica la búsqueda (E6).
4. **Dos defectos de paso, que la iteración **no** corrige** y propone al registro: (a) la paginación de pedidos y cotizaciones está **oculta bajo 640 px** (a 360 px no hay forma de cambiar de página) [derivado de las clases; sin probar en navegador]; (b) en pedidos, **los enlaces de página no conservan `orden`** [derivado].
5. **`templates/` no está en «Permitido sin consulta»** (`AGENTS.md:145`): editar `base.html` y `login.html` y crear `templates/partials/` exige consulta previa (paso 1). Se propone el texto.
6. **El contrato menú ↔ `index.js`:** la clase `text-primary` que escribe la plantilla es lo que `initSidebarAccordions` usa para abrir el acordeón (`index.js:782`). Cambiar cómo el menú marca la ruta sin cambiar `index.js` deja todos los acordeones cerrados, sin error. C1 lo fija.
7. **La definición se contradice entre la 08-03 y la 08-05** sobre quién quita la configuración de Tailwind del acceso (D3).
8. **El orden de los recursos del `<head>` importa** (Tailwind antes de su configuración; `index.css` al final); `_head.html` no incluye `charset`, `viewport` ni `<title>` para no alterar el orden (S5).
9. **`{% load %}` no se hereda** [inferido]: `_head.html` necesita su propio `{% load static %}`; G11 lo comprueba dibujando cada parcial.
10. **El costo de los 16 `{% include %}` del menú** (D2-B) no se conoce; se mide en los pasos 2 y 19 (criterio relativo, sin tope).
11. **La base inventada del 8001 no tiene cotizaciones**, así que el listado de cotizaciones no se puede paginar allí; lo cubren las pruebas (D5).

## Decisiones

**Ninguna tomada.** D1 a D7 abiertas (`PENDIENTE_DESARROLLADOR`), cada una con opciones, pros, contras y una recomendada:

- **D1** · qué parciales entran: recomendada **B**, los seis con origen verificado más el sub-parcial del menú (`_head`, `_nav` con `_nav_item`, `_mensajes`, `_paginacion`, `_estado_vacio` y `_confirmacion_post`); se difieren `_header`, `_footer` y `_campo_formulario`.
- **D2** · el menú: recomendada **B**, `_nav.html` más `_nav_item.html`, sin `only`; no se recomienda sacar el menú de datos en Python (C).
- **D3** · `_head.html`: recomendada **A**, todo lo común con la configuración de Tailwind **una sola vez**; la 08-05 la quita de ahí.
- **D4** · etiqueta y despliegue: recomendada **A**, `v8.2-parciales-plantilla`, sola y **sin `collectstatic`** (la iteración no toca `static/`).
- **D5** · pantallas con Playwright: recomendada **A**, las cinco de la 08-02 más cinco que ejercitan los parciales nuevos (40 revisiones antes y después).
- **D6** *(agregada por mí)* · qué hace la paginación con los filtros: recomendada **B**, un formato con `|urlencode` y `&amp;` (el de clientes), sin agregar `orden`.
- **D7** *(agregada por mí)* · `_mensajes.html` y AUD-05-004: recomendada **A**, no tocar `restaurar_bd.html` (el defecto sigue abierto).

**Supuestos S1 a S8** (míos, sin decisión; ver la iteración): carpeta plana `partials/`, `include` solo con nombre literal, sin código nuevo en Python, un commit por bloque, `_head` sin `charset`/`viewport`/`<title>`, huella del DOM solo si es estable, nombres de pruebas en castellano, solo conteos en documentos.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `_planificacion/10_epicas/epica-08-frontend/iteracion-08-03-parciales-de-plantilla.md` | Nuevo, `Pendiente`: objetivo, siete conceptos, evidencia E1 a E11, diseño de cada parcial, alcance, quién hace qué, decisiones D1 a D7, supuestos S1 a S8, 27 pasos en cinco bloques, cambios de `despliegue.md`, textos propuestos para `AGENTS.md`, `DESIGN.md` y `README.md`, despliegue, retroceso y evidencia (P1 a P6), guardias C1 a C7, G5 a G11 y R1 a R3, criterios, riesgos y 15 avisos |
| `_planificacion/99_bitacora/epica-08-frontend/bitacora-08-03-redaccion.md` | Nuevo (esta bitácora) |
| `_planificacion/00_producto/registro-pendientes.md` | Sección 0 (resumen: filas «Iteración activa» y «Decisiones que bloquean trabajo») y «Última actualización» (la anterior pasa sin cambios al inicio de «Estados anteriores», que sube de 233 a 234 entradas), fila de la 08-03 de la sección 1 y una línea al final de «Diciembre 2026». Finales de línea conservados (LF) |

**No se tocaron:** `AGENTS.md`, `DESIGN.md`, `README.md` de la raíz, `_planificacion/README.md`, `definicion-epica-08.md`, `decisiones.md`, `auditoria-tecnica.md`, `logica-de-negocio.md`, `despliegue.md`, `retroceso.md`, `pruebas.md`, ni código, pruebas, plantillas, estáticos, migraciones, `.env`, `.claude/`, `.mcp.json`. Las notas en AUD-05-004 y AUD-06-001, las propuestas de la sección 4 del registro, `despliegue.md` 3.26 y `evidencia-08-03.md` quedan para la ejecución (pasos 20 a 24). **No agregué filas de D1 a D7 a la sección 3 del registro** (pediste la sección 0, la fila de la 08-03 y el historial): quedan en la sección 0 y en la iteración.

## Lo que no se pudo verificar

- **Todo lo del navegador:** que la paginación de pedidos y cotizaciones esté oculta bajo 640 px, que paginar pierda `orden`, que el acordeón correcto se abra en cada pantalla y que unificar la configuración de Tailwind no cambie el acceso. Son deducciones del código; el paso 3 las mide.
- **Todo lo de PythonAnywhere:** que los parciales se carguen, que el cierre de sesión funcione con el parcial del menú y el costo de dibujar la primera página en frío.
- **El costo de los 16 `{% include %}`** del menú (D2-B): no medí nada en esta redacción.
- **Que `{% load %}` no se «pegue» en un parcial** (concepto 4): lo doy por [inferido] de la documentación; G11 lo confirma en la ejecución.
- **Cuántas pruebas nuevas serán:** estimo entre 25 y 40 [inferido] (7 de caracterización con varias subpruebas, 7 guardias y, si D6 lo pide, 3 regresiones).
- **La cuenta de pruebas actual:** 1.184 es la última que consta (08-02, 2026-12-18); no corrí la suite.
- **Si el menú debe seguir mostrando «Base de Datos» a quien no es superusuario:** no se cambia aquí; lo decide la 09-01.

## Pendientes y riesgos

- **Antes de ejecutar:** el desarrollador aprueba el inicio, da la consulta previa (editar `templates/`, crear `templates/partials/`), resuelve D1 a D7 y confirma o veta S1 a S8.
- **Del desarrollador al ejecutar:** editar `AGENTS.md`, `DESIGN.md` y `README.md` en el mismo commit (textos listos en la iteración, con líneas del commit `5afb100`); decidir si `templates/` y `static/` pasan a «Permitido sin consulta» (texto 3); responder la evidencia P1 a P6.
- **Riesgos principales** (detalle en la iteración): un `only` mal puesto que deje un formulario sin token **sin error**, un `{% load %}` que falte en un parcial (el `<head>` está en todas las pantallas), un nombre de parcial mal escrito (falla recién al dibujar) y que el menú deje de marcar la ruta y `index.js` deje de abrir el acordeón.
- **Propuestas fuera de alcance anotadas, no hechas** (para la sección 4 del registro al ejecutar): la paginación oculta bajo 640 px en pedidos y cotizaciones; el `orden` que se pierde al paginar; el `aria-label="Pagination"` en inglés; AUD-05-009 (propuesto a la 08-07); y, para el desarrollador, qué documento manda entre `DESIGN.md` («modal de confirmación») y el código (páginas de confirmación).

## Contadores

- **Registro, «Estados anteriores»:** **233 → 234**; la entrada anterior (cierre de la 08-02) pasa intacta al inicio.
- **Registro, sección 3:** sin cambios (no se agregaron filas; ver arriba).

## Commit sugerido

`Épica 8 - Iteración 08-03: redacta los parciales de plantilla (templates/partials/ con include, caracterización y guardias G5 a G11); D1 a D7 abiertas, sin ejecutar; solo documentos` (184 caracteres)
