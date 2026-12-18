# Bitácora 08-02 · Redacción

- **Fecha:** 2026-12-18
- **Iteración:** [08-02 · Estáticos y plantillas globales](../../10_epicas/epica-08-frontend/iteracion-08-02-estaticos-y-plantillas-globales.md)
- **Tipo:** redacción, solo documentos. No se movió ningún archivo ni se tocó código, pruebas, plantillas, estáticos, configuración ni migraciones. **No se ejecutó la suite, no se levantó ningún servidor y no se usó el navegador de Playwright.** No se midió nada en producción.
- **Base:** `main`, commit `a56e5a2`, árbol limpio al empezar (`git status --short` sin salida). `git` solo de lectura (`log` y `diff --stat`).
- **Marcas:** [verificado en documentos] lo leí en un archivo del repositorio, con ruta y línea; [dicho] lo afirmó el desarrollador; [derivado] cálculo o deducción directa sobre algo verificado; [inferido] deducción mía no comprobada. «No verificado» se dice con esas palabras. No vi producción.

## Qué se leyó

- **Planificación:** `AGENTS.md` (llegó con el contexto); `definicion-epica-08.md` completa; del registro, la cabecera, la sección 0, la tabla de la Épica 08 y la cola del historial (por búsqueda de encabezados y lectura por tramos: el archivo pesa más de 700 KB); de `decisiones.md`, RDA-010, RDA-025 y RDA-032; de `auditoria-tecnica.md`, la fila de AUD-02-016; `iteracion-04-05-correcciones-de-configuracion.md` completa (D1); de la 08-01, el encabezado, los conceptos, E4 y E5, el alcance, «Quién hace qué», las decisiones, los pasos, las guardias, los criterios, los riesgos y las contradicciones (el molde), y su bitácora de redacción; `definicion-epica-09.md:48` (403); `_planificacion/README.md` (secciones 5.4, 5.5 y 6); `linea-base-produccion.md:134-145` (mapeo de la pestaña Web).
- **`docs/operacion/`:** `despliegue.md` (secciones 0 a 3.7, 3.18 y 3.24, y la lista de encabezados) y `retroceso.md:30-60`.
- **Código y plantillas:** `PedidosApp/settings.py` (`INSTALLED_APPS`, `TEMPLATES`, estáticos), `PedidosApp/urls.py`, `pedidos/views/errores.py`, los seis `{% static %}` y la lista de `{% extends %}`, los tamaños de `base.html`, `login.html`, `404.html` y `500.html`, `test_configuracion.py`, `test_errores.py` (tramo), `test_fronteras_transaccionales.py` (tramo) y las líneas citadas de `test_bloqueo_envio.py`, `test_fechas.py` y `test_mutaciones_post.py`.
- **Documentos protegidos (solo para citar):** `AGENTS.md` (líneas 47 y 178), `DESIGN.md` (línea 3) y `README.md` (líneas 50-68), `.gitignore` (líneas 32 y 34).
- **No se leyó:** `.env` y variantes; `.claude/` y `.mcp.json`; los respaldos; `index.js` ni `index.css` (solo su tamaño); el resto de las iteraciones y bitácoras.

## Qué se comprobó (comandos de solo lectura)

| Qué | Método | Resultado |
| :-- | :----- | :-------- |
| Base | `git log -1` y `git status --short` | `a56e5a2`, árbol limpio |
| Estáticos | `Glob` de `pedidos/static/**/*` y tamaño de cada archivo | 3 archivos: 9.578 + 39.043 + 259 = **48.880 B** (47,7 KiB) |
| Referencias a estáticos | `Grep` de `{% static` y `{% load static` en `pedidos/templates` | Solo `base.html` (`:8`, `:40`, `:329`) y `login.html` (`:9`, `:37`, `:159`); `cotizacion_pdf.html` ninguna |
| Plantillas | `Glob` de `pedidos/templates/**/*` | **33**: 30 en `pedidos/`, 2 en `errors/`, 1 en `registration/` |
| `extends` | `Grep` de `{% extends` | **30**, todas `'pedidos/base.html'` en la línea 1; no heredan `base.html`, `login.html` ni `cotizacion_pdf.html` |
| `include` | `Grep` de `{% include` | Ninguno |
| `settings.py` | Lectura y `Grep` de `STATIC`, `STORAGES`, `STATICFILES`, `DIRS` | `DIRS: []` (`:144`); `STATIC_URL`/`STATIC_ROOT` (`:252-253`); **sin** `STATICFILES_DIRS` ni `STORAGES` |
| Carpetas raíz | Listado de la raíz | `templates/` existe, **vacía** y sin versionar; `static/` no existe; ninguna ignorada por `.gitignore` (solo `staticfiles/`, `:32`) |
| Nombres de plantillas en Python | `Grep` de `template_name`, `.html` y `errors/` en `pedidos/` | Solo `errores.py:13` y `:17` nombran `errors/404.html` y `errors/500.html`; el acceso no pasa `template_name` (`urls.py:30-31`) |
| Estáticos en Python | `Grep` de `staticfiles`, `static(`, `STATIC`, `finders` en `pedidos/**/*.py` | Ninguna coincidencia |
| Pruebas que nombran lo movido | `Grep` de `static`, `templates`, `base.html`, `errors/` en `pedidos/tests` | `test_errores.py:58, 65, 81`; `test_fronteras_transaccionales.py:514`; `test_configuracion.py:60-63`; **`test_bloqueo_envio.py:63` y `test_fechas.py:31`** (rutas de archivo) |
| Documentos que citan rutas viejas | `Grep` en `AGENTS.md`, `DESIGN.md`, `README.md`, `_planificacion/README.md` | `AGENTS.md:47` y `:178`; `DESIGN.md:3`; **`README.md:57-58`**; `_planificacion/README.md` ninguna |
| Paso 3.5 de despliegue | Lectura de `despliegue.md:231-239` | Decide con `git diff --stat … -- pedidos/static` (no vería `static/`) |
| Parecido de los renombres | `wc -l -c` de las cuatro plantillas que se mueven | 332, 193, 27 y 33 líneas con 1 a 3 cambiadas: > 90 % [derivado] |
| Qué viaja con la etiqueta | `git log v7.5…HEAD` y `git diff --stat v7.5 HEAD -- . ":(exclude)_planificacion" ":(exclude)docs"` | 12 commits; fuera de documentos, **cuatro archivos** de la 08-01 (+1.651 líneas) |

**Un intento denegado:** `git tag --sort=-creatordate` fue rechazado por la configuración (`AGENTS.md` prohíbe `git tag`); no lo reintenté. Las etiquetas se leyeron con `git log --decorate`.

## Hechos que me pasaste: qué se confirmó y qué falla

| Hecho | Resultado |
| :---- | :-------- |
| 3 estáticos (47,6 KB), solo `base.html` y `login.html` los referencian | **Confirmado con una diferencia:** son 3 y solo esas dos los referencian; pesan **48.880 B** (47,7 KiB), no 47,6 KB (≈ 0,1 KiB de diferencia) |
| 33 plantillas: 30 + 2 + 1; 30 con `{% extends 'pedidos/base.html' %}` (la definición dice 28) | **Confirmado.** El 28 de la definición coincide con las que heredan dentro de `pedidos/` (30 − base − PDF) [derivado] |
| `DIRS = []` y sin `STATICFILES_DIRS` | **Confirmado** (`settings.py:144`; no hay `STATICFILES_DIRS`) |
| `errores.py` renderiza `404.html` y `500.html` de `pedidos/errors/`; los citan `test_errores.py` (×3) y fronteras (×1); `test_configuracion` exige `DIRS == []` | **Confirmado**, pero **incompleto:** dos pruebas más leen los estáticos por ruta (`test_bloqueo_envio.py:63`, `test_fechas.py:31`) |
| `despliegue.md` 3.5 solo mira `pedidos/static` | **Confirmado** (`:236`) |
| `AGENTS.md` (47 y 178) y `DESIGN.md` (3) citan las rutas viejas | **Confirmado**, y **`README.md:57-58` también** |
| `cotizacion_pdf.html` no usa `{% static %}` | **Confirmado** |

## Hallazgos de la redacción

1. **Siete pruebas, no cinco, se rompen al mover** (las dos que leen los estáticos por ruta). Sin ellas el paso 13 habría caído por sorpresa; por eso el paso 13 se detiene si cae otra que no esté en E5.
2. **`{% static %}` no comprueba que el archivo exista** (almacenamiento por defecto): un nombre mal escrito deja la página sin estilos y sin error. Y **`{% extends %}` solo se resuelve al mostrar la pantalla**: 33 pantallas que la suite no abre. De ahí la guardia (D3), que además lleva un **mínimo de coincidencias** para no pasar en vacío y comprueba el **origen** de cada plantilla global (que ninguna otra carpeta la tape por el orden de búsqueda).
3. **`collectstatic` no borra:** el despliegue deja una carpeta huérfana `staticfiles/pedidos/` (48.880 B). Tiene ventaja (el retroceso y las pestañas abiertas siguen funcionando) y trampa (una copia congelada de `index.css` e `index.js`); queda como D6 con una recomendada.
4. **El paso 3.5 del procedimiento de despliegue no vería este cambio** (E6): sin corregirlo, producción quedaría sin hoja de estilos. Es el riesgo principal de la iteración.
5. **La 404 y la 500 no se pueden mirar en el servidor de pruebas:** con `DEBUG` activo Django muestra su página técnica. Las cubre la suite y, la 404, el desarrollador en producción [inferido de Django; el paso 16 lo confirma].
6. **Las URL públicas de los estáticos cambian** (D1). Es una ventaja para el navegador (no hay copia vieja que reutilizar) y un aviso para la 08-09 (las direcciones de los archivos propios cambian; el número de peticiones no).
7. **El despliegue lleva además los cuatro archivos de la 08-01** (scripts de siembra y de resumen, con sus pruebas); sin efecto en producción, pero deben estar en la lista del diff esperado.
8. **`icons/` y `fonts/` no pueden crearse vacías** (Git no versiona carpetas vacías): nacen en la 08-06 (supuesto S1).
9. **La definición dice que la 08-02 «mueve sin cambiar contenido»:** hay que editar 32 plantillas, `errores.py` y `settings.py`. Se aclara en «Contradicciones y avisos».

## Decisiones

- **D1 a D4: resueltas** por el desarrollador el 2026-12-18 [dicho] (static plana con cambio de URL; se despliega sola, con etiqueta propia y `collectstatic`; pruebas actualizadas y guardia nueva de `{% static %}` y `{% extends %}`; la 403 queda con la 09-01).
- **D5 a D7: abiertas** (`PENDIENTE_DESARROLLADOR`), cada una con opciones, pros, contras y una recomendada: **D5** nombre de la etiqueta (recomendada `v8.1-estaticos-plantillas`; bloquea solo el despliegue); **D6** la carpeta huérfana de producción (recomendada B: borrarla a mano **después** del día 0; bloquea solo ese paso); **D7** pantallas a revisar con Playwright (recomendada A: las cinco de la 08-01, 20 revisiones; bloquea los pasos 3 y 16).
- **Supuestos S1 a S7** (míos, sin decisión): `icons/` y `fonts/` no se crean, `templates/` ya existe vacía, se mantiene el orden `collectstatic` → Reload, `pedidos/static/` no se vuelve a crear (guardia G4), no hace falta una RDA (si se quiere, la RDA-033), conteos y no capturas en los documentos, y nombres de pruebas en castellano.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `_planificacion/10_epicas/epica-08-frontend/iteracion-08-02-estaticos-y-plantillas-globales.md` | Nuevo, `Pendiente`: objetivo, conceptos, evidencia E1 a E9, tabla de lo que se mueve y de lo que cambia fuera, decisiones D1 a D7, supuestos S1 a S7, 22 pasos en cinco bloques, cambios de `despliegue.md`, textos exactos para `AGENTS.md`, `DESIGN.md` y `README.md`, despliegue, respaldo, retroceso y evidencia (P1 a P6), guardias G1 a G4, criterios, riesgos y avisos 1 a 13 |
| `_planificacion/99_bitacora/epica-08-frontend/bitacora-08-02-redaccion.md` | Nuevo (esta bitácora) |
| `_planificacion/00_producto/registro-pendientes.md` | Sección 0 (resumen: filas «Iteración activa» y «Decisiones que bloquean trabajo»), «Última actualización» (la anterior pasa sin cambios al inicio de «Estados anteriores», que sube de 230 a 231 entradas), fila de la 08-02 de la sección 1 y una línea al final de «Diciembre 2026». Finales de línea conservados (LF) |

**No se tocaron:** `AGENTS.md`, `DESIGN.md`, `README.md` de la raíz, `_planificacion/README.md`, `definicion-epica-08.md`, `decisiones.md`, `auditoria-tecnica.md`, `logica-de-negocio.md`, `pruebas.md`, `despliegue.md`, `retroceso.md`, ni código, pruebas, plantillas, estáticos, migraciones, `.env`, `.claude/`, `.mcp.json`. Las correcciones a `despliegue.md`, la nota en AUD-02-016 y el archivo `evidencia-08-02.md` quedan para la ejecución (pasos 17, 19 y 21). **No agregué filas de D5 a D7 a la sección 3 del registro** (pediste solo la sección 0, la fila de la 08-02 y el historial): quedan anotadas en la sección 0 y en la iteración.

## Lo que no se pudo verificar

- **Todo lo de PythonAnywhere:** el mapeo actual de `/static/` y `/media/` (lo último que consta es de 2026-10-20 y sin la ruta completa), qué hay dentro de `staticfiles/`, que `collectstatic` copie exactamente 3 archivos, y las cabeceras de caché del servidor. Se pide con P1 a P6.
- **Que Django no use la 404 y la 500 con `DEBUG` activo**, y que el 8001 corra con `DEBUG` activo: es conocimiento del marco y deducción de que sirvió estáticos en la 08-01; el paso 16 lo confirma al intentar verlas.
- **Que `StaticFilesStorage` no compruebe la existencia** del archivo: dato de la documentación de Django, no lo ejecuté.
- **Que ninguna aplicación instalada traiga plantillas raíz** con esos nombres: la guardia G2 lo comprueba por el origen.
- **La cuenta de pruebas actual:** 1.173 es la última que consta en el registro (2026-12-17); no corrí la suite.
- **Cuántas pruebas nuevas serán** (estimo entre 6 y 9).
- **El valor de `DEBUG` del 8001** (`.env` sin leer).

## Pendientes y riesgos

- **Antes de ejecutar:** el desarrollador aprueba el inicio, da la consulta previa (mover archivos y editar `settings.py`), resuelve D7 (y D5 y D6 antes de etiquetar y de cerrar el día 0) y confirma o veta S1 a S5.
- **Del desarrollador al ejecutar:** editar `AGENTS.md`, `DESIGN.md` y `README.md` en el mismo commit (textos listos en la iteración); responder la evidencia P1 a P6.
- **Riesgos principales** (detalle en la iteración): que el paso 3.5 no se active (CSS y JS viejos o ausentes en producción), un `{% static %}` o `{% extends %}` mal escrito sin que nadie lo vea, un mapeo de `/static/` distinto de `staticfiles`, y confundir `static/` con `staticfiles/`.
- **Propuestas fuera de alcance anotadas, no hechas:** ninguna nueva para la sección 4 del registro.

## Contadores

- **Registro, «Estados anteriores»:** **230 → 231**; la entrada anterior (pasada 2F de la 08-01) pasa intacta al inicio.
- **Registro, sección 3:** sin cambios (no se agregaron filas; ver arriba).

## Commit sugerido

`Épica 8 - Iteración 08-02: redacta estáticos y plantillas globales (static/ y templates/ en la raíz, git mv, guardia de static y extends); D1 a D4 resueltas, D5 a D7 abiertas, sin ejecutar.`
