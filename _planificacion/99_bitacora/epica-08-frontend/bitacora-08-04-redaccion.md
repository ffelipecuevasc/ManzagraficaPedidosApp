# Bitácora 08-04 · Redacción

- **Fecha:** 2026-12-19
- **Iteración:** [08-04 · Plantillas en carpetas semánticas](../../10_epicas/epica-08-frontend/iteracion-08-04-plantillas-en-carpetas-semanticas.md)
- **Tipo:** redacción, solo documentos. No se movió ni se editó ningún archivo de código, plantillas, estáticos, pruebas ni configuración. **No se ejecutó la suite, no se levantó ningún servidor y no se usó el navegador de Playwright.** No se midió nada en producción.
- **Base:** `main`, commit `d93b7b4`, árbol limpio al empezar (`git status --short` sin salida). `git` solo de lectura.
- **Marcas:** [verificado en documentos] lo leí en un archivo del repositorio, con ruta y línea; [consola] lo comprobé con un script de solo lectura guardado en mi carpeta temporal y no en el repositorio; [derivado] cálculo o deducción directa sobre algo verificado; [inferido] deducción mía no comprobada; [dicho] lo afirmó el desarrollador. «No verificado» se dice con esas palabras.

## Qué se leyó

- **Planificación:** `AGENTS.md` (llegó con el contexto); la definición de la Épica 08 completa; del registro, la sección 0 completa, la tabla de la Épica 08 (fila de la 08-04) y el final del historial; la iteración 08-03 completa (con sus «Avisos para la 08-04»); de la 08-02, sus avisos (`:467`); la bitácora de redacción de la 08-03 (como molde) y los avisos de las bitácoras de cierre de la 08-02 y la 08-03; la evidencia 08-03 (como molde de P1 a P5); `despliegue.md`, 3.26 completa (y los títulos de 3.25 y de la sección 5); de `decisiones.md`, los títulos de las RDA y RDA-032 completa; `README.md` (secciones 3 y 4).
- **Código y pruebas:** `pedidos/urls.py`; las 34 llamadas de las vistas (por `Grep` y por `ast`); `views/panel.py` (cabecera) y `views/cotizaciones.py:196-240`; `pedidos/tests/test_plantillas_y_estaticos.py` (completo), `test_mutaciones_post.py` (cabecera), `test_script_tiempo_pdf.py:96-125`; las líneas de las pruebas que nombran plantillas; `scripts/diagnostico/tiempo_pdf_cotizacion.py` (menciones); `templates/partials/_nav.html` (las líneas de «Base de Datos» y los `include`); las 28 plantillas de pantalla, solo por `Grep` de `extends` e `include`.
- **Solo por búsqueda de palabras clave** (sin leerlos): `auditoria-tecnica.md` (dos filas que citan nombres de plantilla, AUD-05-009 y AUD-05-013, ambas históricas; **ningún hallazgo se cierra aquí**), `decisiones.md` y `plan-de-trabajo.md`.
- **No se leyó:** `.env` y variantes; `.claude/` y `.mcp.json`; los respaldos; el interior de las 29 plantillas (solo se contaron líneas y etiquetas: no se tocan); `cotizacion_form.html` y las filas de ítems de `pedido_form.html` (cotizador, ITM-05); `logica-de-negocio.md` y `producto.md` (la iteración no toca dinero, precios, fechas, estados, permisos ni cotizaciones como regla de negocio, y no cambia el alcance); las demás iteraciones y bitácoras.

## Qué se comprobó (comandos y scripts de solo lectura)

| Qué | Método | Resultado |
| :-- | :----- | :-------- |
| Base | `git status --short`, `git log` | `d93b7b4`, árbol limpio |
| Plantillas en disco | `Glob`, `wc -l`, `git ls-files` | **29** en `pedidos/templates/pedidos/` (5.120 líneas); **11** en `templates/` |
| Quién extiende | `Grep` de `extends` (conteo) | **28** con `{% extends 'base.html' %}`; `cotizacion_pdf.html` no extiende |
| Llamadas a plantilla en las vistas | `Grep` y script con `ast` (`verificar_mapa.py`, carpeta temporal) | **36** (todas con texto literal): 34 `pedidos/<archivo>.html` y 2 globales (404 y 500). **29 nombres distintos**; 5 se piden dos veces |
| Mapa propuesto contra el disco | Mismo script | 29 filas = 29 archivos; 29 nombres nuevos distintos; ninguna vista pide una plantilla fuera del mapa ni queda una del mapa sin vista; los 21 textos de las pruebas y el del script caen dentro del mapa |
| Pruebas que nombran plantillas | `Grep` de `pedidos/<archivo>.html` y script | **21** en 8 archivos; solo **9 de las 29** plantillas aparecen nombradas |
| Pruebas que leen por carpeta | `Grep` de `templates` y de `_plantilla(` | `test_mutaciones_post.py:21`, `:24-25` y `:125` |
| Guardias que miran carpetas | Lectura completa de `test_plantillas_y_estaticos.py` | G1, G2 y G5 usan `rglob`; **G10 usa `glob('*.html')`** (`:277`); G4 lista las rutas viejas de la 08-02 |
| Referencias entre plantillas | `Grep` de `extends` e `include` con nombres | Ninguna plantilla de pantalla nombra a otra de `pedidos/`; 14 `include` a `partials/` |
| Vistas basadas en clases | `Grep` de `TemplateView`, `ListView`…, `template_name` en `pedidos/` | 0 |
| Script que nombra el PDF | `Grep` en `scripts/` y lectura de `test_script_tiempo_pdf.py` | `tiempo_pdf_cotizacion.py:9` (docstring) y `:115`; la prueba lo ejecuta de punta a punta |
| Documentos que citan la ruta | `Grep` en `AGENTS.md`, `README.md`, `DESIGN.md`, `docs/operacion/` y `_planificacion/README.md` | `AGENTS.md:47` y `README.md:57`; `despliegue.md:1242` y `:1310` (históricos); el resto, sin citas |
| Citas de nombres en la planificación | `Grep` (conteo de líneas) en `_planificacion/10_epicas/` | **261 líneas** en **46** archivos; entre las que aún no se ejecutan, 10-02, 10-03, 15-04 y 15-09 |
| WeasyPrint y la ruta de la plantilla | Lectura de `views/cotizaciones.py:213-240` | No depende: `base_url=request.build_absolute_uri()` |
| **Renombrado con `git mv`** | **[consola]** script en un repositorio descartable (carpeta temporal, fuera del proyecto) con tres plantillas reales | `git diff --cached -M --summary` → tres `rename … (100%)`; `git log --follow` encuentra los dos commits. Mover y reescribir mucho una plantilla chica: 75 % (aún detectada) |
| **Ventana checkout–Reload** | **[consola]** script con `django.template.Engine` (`debug=False`), Django 6.0.1, en una carpeta temporal | Con el proceso arrancado y una pantalla ya cargada, al mover los archivos sin reiniciar: la cargada se sirve desde la memoria y la otra da `TemplateDoesNotExist` |
| Estado de `AGENTS.md:145` | `Grep` | **No** incluye `templates/` ni `static/` (el texto 3 de la 08-03 no está aplicado) |
| Estado de los otros textos de la 08-03 | `Grep` en `AGENTS.md`, `DESIGN.md` y `README.md` | `AGENTS.md:47` y `:178`, `DESIGN.md:102-104` y `README.md:58`: aplicados |

**Dos intentos denegados por el entorno:** un `git grep` encadenado a `python -c` y otro `git grep` sobre `_planificacion/README.md`, `DESIGN.md` y tres documentos de `docs/operacion/` (el permiso de la consola lo negó). No los reintenté por otro camino; usé `Grep` dentro de esas rutas. **Dos búsquedas bloqueadas por un hook** (`bloquear_lectura_env.py`): filtros de carpeta (`!_planificacion/**` y uno con llaves sobre las épicas) que también abrían `.env`; las repetí limitando la ruta a una carpeta de código o de planificación y con `git grep`.

Los tres scripts de comprobación están en mi carpeta temporal (`verificar_mapa.py`, `probar_renombrado_git.py` y `prueba_cargador_cache.py`), **fuera del repositorio**. El primero solo lee; el segundo crea y borra un repositorio descartable en la carpeta temporal; el tercero crea y borra una carpeta temporal. Ninguno usa base de datos ni toca el proyecto.

## Hechos que me pasaste: qué se confirmó y qué falla

| Hecho | Resultado |
| :---- | :-------- |
| `pedidos/templates/pedidos/` tiene 29 plantillas (la definición dice 28): 28 con `{% extends 'base.html' %}` y `cotizacion_pdf.html`, que no extiende | **Confirmado** (29 y 28 + 1) |
| Hay unas 35 referencias a nombres `'pedidos/….html'` en las vistas, más `scripts/diagnostico/tiempo_pdf_cotizacion.py` y varios tests | **Falla en la cifra:** son **34** en las vistas (36 llamadas, menos la 404 y la 500 globales). El script y las pruebas sí: 2 menciones en el script y **21** textos en 8 archivos de pruebas |
| `test_mutaciones_post.py:21` fija la carpeta; `assertTemplateUsed` con los nombres actuales; G10 lista `pedidos/templates/pedidos/*.html`; G2 y G5 detectan un nombre roto | **Confirmado**, con tres matices: (a) G2 y G5 detectan nombres rotos **dentro de las plantillas** (`extends` e `include`), **no** los que piden las vistas; (b) G10 con `glob` **pasaría en vacío** tras mover (no estaba en los avisos anteriores); (c) la lectura por carpeta se usa en `:125`, además de `:21` |
| Un nombre mal escrito en una vista solo falla al dibujar esa pantalla (`TemplateDoesNotExist` en producción) | **Confirmado** (concepto 3; comprobado en la 08-03 con Django 6.0.1). Y hay un riesgo nuevo de la misma familia: la ventana entre el checkout y el Reload (abajo) |
| Ambiguas: `dashboard.html`, `estadisticas_bd.html`, `pedido_duplicar.html`, `cotizacion_convertir.html`, `respaldar_bd.html`, `restaurar_bd.html`; y la carpeta `pedidos/pedidos/` | **Confirmado**, con la evidencia de ruta, vista y menú de cada una (E4). `respaldar_bd` y `restaurar_bd` **no** son ambiguas en la práctica (la ruta, la vista y el menú dicen «base de datos»): la ambigüedad real es `dashboard`, `estadisticas_bd` y la carpeta doble |
| `AGENTS.md` (línea 47) y `README.md` (árbol) citan la ruta vieja | **Confirmado:** `AGENTS.md:47` y `README.md:57`. La línea 41 del `README.md` no cita ruta y sigue siendo cierta |

## Hallazgos de la redacción

1. **La carpeta tiene 29 plantillas y las vistas piden 29 nombres distintos con 34 llamadas** (cinco formularios se piden dos veces, «nuevo» y «editar»). Ninguna plantilla queda sin vista ni hay una vista con un nombre inexistente [consola].
2. **Nada nombra a una plantilla de pantalla desde otra plantilla:** `extends 'base.html'` e `include 'partials/…'` son nombres contados desde una raíz, no relativos al archivo. Por eso mover **no obliga a editar ninguna plantilla** y la regla S1 («cero líneas de contenido») es alcanzable.
3. **G10 pasaría en vacío tras el movimiento** (`glob` solo mira el primer nivel). Se corrige con `rglob` y un mínimo de cinco listados; M5 lo prueba.
4. **G2 y G5 no ven las vistas:** el nombre que una vista pasa a `render` no lo revisa ninguna guardia y solo 9 de las 29 plantillas aparecen nombradas por una prueba. De ahí G13 (D6).
5. **Riesgo nuevo: la ventana entre el checkout y el Reload.** Con el cargador con caché, un proceso arrancado sigue sirviendo las pantallas que ya dibujó y **falla en las que no**, si sus archivos cambiaron de carpeta [consola, con un proceso de prueba; no verificado en PythonAnywhere]. La 08-03 tuvo 13 horas de desfase sin errores **porque no cambió ningún nombre**. El despliegue pide checkout y Reload **seguidos**, y la evidencia anota las dos horas.
6. **El comando `plantillas OK` del día 0 no detecta un nombre mal escrito en una vista:** solo prueba que los archivos existen y compilan. Se reescribe para recorrer las carpetas (`40 plantillas OK`) y se avisa en el texto; lo demás lo cubren G13 y P3 y P4 (las pantallas «que casi nadie abre»).
7. **Conservar los nombres de archivo (D2 = A) mantiene válidas 261 líneas de la planificación** y los comentarios del código; renombrarlos no.
8. **`AGENTS.md:145` sigue sin `templates/` ni `static/`**, aunque el registro dice que los «cinco textos» de la 08-03 estaban aplicados (cuatro lo están). No bloquea (mover archivos exige consulta de todos modos) y no lo corregí: anotado en la iteración (aviso 6).
9. **Tres nombres para «base de datos»** (`base_de_datos/` en la definición, `base_datos` en la ruta y el módulo, `respaldos.py` en las vistas): se deja `base_de_datos/` como supuesto S3.
10. **La carpeta `panel/` no está en la definición**: la recomendación de D1 la agrega para que el criterio «organizado por dominio» no deje un archivo suelto.

## Decisiones

**Ninguna tomada.** D1 a D6 abiertas (`PENDIENTE_DESARROLLADOR`), cada una con opciones, pros, contras y una recomendada:

- **D1** · a qué carpeta va cada plantilla ambigua: recomendada **A**, donde vive su vista, su ruta y su grupo del menú (`dashboard` → `panel/`; `estadisticas_bd`, `respaldar_bd` y `restaurar_bd` → `base_de_datos/`; `pedido_duplicar` → `pedidos/`; `cotizacion_convertir` → `cotizaciones/`). B es «por lo que muestra»; C, «por el prefijo del archivo» (deja `dashboard` suelto).
- **D2** · conservar o renombrar los archivos: recomendada **A**, conservar (solo cambia la carpeta). Mantiene válidas las citas de la planificación y cumple la regla 18 de `AGENTS.md` (no se renombra código existente solo por el idioma).
- **D3** · la carpeta de dominio de pedidos: recomendada **A**, `pedidos/templates/pedidos/pedidos/` (una sola regla; precedente `views/pedidos.py`). B deja las cinco en la raíz de la aplicación; C usa `pedido/` en singular.
- **D4** · etiqueta y modo de despliegue (confirma el supuesto [derivado] «se despliega sola, sin migraciones ni `collectstatic`»): recomendada **A**, `v8.3-plantillas-carpetas`, sola, con checkout y Reload seguidos y sin respaldo previo. C la junta con la 08-05 (no recomendada).
- **D5** · pantallas con Playwright: recomendada **A**, una por carpeta alcanzable (nueve; 36 revisiones antes y 36 después), más la comparación del HTML del servidor de las 29 pantallas (fuera del repositorio). El panel, «Base de Datos», el PDF y todo lo que parta de una cotización **no se pueden abrir** con Playwright (hook, superusuario y 0 cotizaciones en la base inventada).
- **D6** · guardias: recomendada **A**, G12 (nada suelto y carpetas declaradas), G13 (cada nombre de las vistas existe, con `ast`), G14 (sin huérfanas) y G10 corregida. B suma una prueba de humo que dibuja las 29; C no agrega nada.

**Supuestos S1 a S8** (míos, sin decisión; ver la iteración): cero líneas de contenido, un solo commit de código, carpeta `base_de_datos/`, carpetas de un solo archivo aceptadas, sin código nuevo de aplicación, sin renombrar rutas ni vistas, nombres de pruebas en castellano y carpetas locales vacías a cargo del desarrollador.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `_planificacion/10_epicas/epica-08-frontend/iteracion-08-04-plantillas-en-carpetas-semanticas.md` | Nuevo, `Pendiente`: objetivo, siete conceptos, evidencia E1 a E7, mapa antiguo → nuevo de las 29 plantillas, alcance, decisiones D1 a D6, supuestos S1 a S8, 29 pasos en cinco bloques, cambios de `despliegue.md` (3.27), textos propuestos para `AGENTS.md` y `README.md`, despliegue, retroceso y evidencia (P1 a P5), guardias G12 a G14 y G10, criterios, riesgos y avisos |
| `_planificacion/99_bitacora/epica-08-frontend/bitacora-08-04-redaccion.md` | Nuevo (esta bitácora) |
| `_planificacion/00_producto/registro-pendientes.md` | Sección 0 (resumen: filas «Iteración activa», «Pendientes sin bloquear» y «Decisiones que bloquean trabajo») y «Última actualización» (la anterior pasa sin cambios al inicio de «Estados anteriores», que sube de 236 a 237 entradas), fila de la 08-04 de la sección 1 (ya existía, `Pendiente`: se completa con su estado y sus enlaces) y una línea al final de «Diciembre 2026». Finales de línea conservados (LF) |

**No se tocaron:** `AGENTS.md`, `DESIGN.md`, `README.md` de la raíz, `_planificacion/README.md`, `definicion-epica-08.md`, `decisiones.md`, `auditoria-tecnica.md`, `logica-de-negocio.md`, `despliegue.md`, `retroceso.md`, `pruebas.md`, ni código, pruebas, plantillas, estáticos, migraciones, scripts del repositorio, `.env`, `.claude/`, `.mcp.json`. La sección 3.27 de `despliegue.md`, `evidencia-08-04.md` y las propuestas de la sección 4 del registro quedan para la ejecución (pasos 23, 25 y 27). **No agregué filas de D1 a D6 a la sección 3 del registro** (pediste la sección 0, la fila de la 08-04 y el historial): quedan en la sección 0 y en la iteración, como en la 08-03.

## Lo que no se pudo verificar

- **Todo lo del navegador:** que las 29 pantallas se vean igual tras mover es una consecuencia de que el contenido no cambia [derivado]; la comparación de HTML (paso 3 y paso 20) y las 36 revisiones de D5 la miden en la ejecución.
- **Todo lo de PythonAnywhere:** que el servidor encuentre las 29 plantillas en su carpeta nueva, que cada vista pida el nombre correcto con datos reales y cómo se comporta la ventana entre el checkout y el Reload en uWSGI (solo la comprobé con un proceso de prueba y el cargador de Django, no con el servidor real ni con su configuración).
- **Qué pantallas dibuja hoy la suite:** no lo medí. Solo consta que 9 de las 29 plantillas aparecen **nombradas** por una prueba.
- **Cuántas pruebas serán:** estimo unas 7 nuevas (G12 en tres, G13 en dos, G14 en una y G10 modificada) [inferido]; la suite pasaría de 1.224 a unas 1.231. **No corrí la suite:** 1.224 es la última cuenta que consta (08-03, 2026-12-19).
- **Si el servidor tiene carpetas vacías `errors/` y `registration/`:** no lo sé; la evidencia P1 lo anota.
- **Si el texto 3 de la 08-03 (`AGENTS.md:145`) sigue vigente:** es decisión del desarrollador.

## Pendientes y riesgos

- **Antes de ejecutar:** el desarrollador aprueba el inicio, da la consulta previa («Eliminar o mover archivos») y resuelve D1 a D6 y S1 a S8.
- **Del desarrollador al ejecutar:** editar `AGENTS.md` y `README.md` en el mismo commit (textos listos en la iteración, con las líneas del commit `d93b7b4`); decidir si el texto 3 de la 08-03 sigue vigente; hacer el despliegue con checkout y Reload seguidos y responder la evidencia P1 a P5.
- **Riesgos principales** (detalle en la iteración): un nombre mal escrito en una de las 34 llamadas (falla solo al abrir esa pantalla), la ventana entre el checkout y el Reload, G10 pasando en vacío, una plantilla editada al moverla (baja del 100 % de similitud) y, para la 08-05, un barrido de clases que no entre en las subcarpetas.
- **Propuestas fuera de alcance anotadas, no hechas:** una prueba de humo que dibuje las 29 pantallas (D6-B, para la 15) y las propuestas abiertas de la 08-03 (sección 4 del registro), sin cambio.

## Contadores

- **Registro, «Estados anteriores»:** **236 → 237**; la entrada anterior (cierre de la 08-03) pasa intacta al inicio.
- **Registro, sección 3:** sin cambios (no se agregaron filas; ver arriba).

## Commit sugerido

`Épica 8 - Iteración 08-04: redacta las plantillas en carpetas semánticas (29 plantillas a 10 carpetas con git mv, mapa y guardias G12 a G14); D1 a D6 abiertas, sin ejecutar; solo documentos` (192 caracteres)
