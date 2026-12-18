# Iteración 08-02 · Estáticos y plantillas globales

- **Estado:** **Terminada (2026-12-18).** Desplegada como `v8.1-estaticos-plantillas` (etiqueta anotada con objeto `04e3259` sobre `f03b5c8`; partida y retroceso `v7.5-deuda-tecnica-menor`, **no usado**) y verificada en producción [consola, captura, dicho]: P1 a P6 conformes ([evidencia-08-02](evidencia-08-frontend/evidencia-08-02.md)), un solo `Starting uWSGI` (11:54:14), cero `TemplateDoesNotExist` y ningún `nivel=ERROR` nuevo. Resultado en «Resultado del día 0 en producción», al final, en [`despliegue.md`, 3.25 y sección 5](../../../docs/operacion/despliegue.md) y en la [bitácora de cierre](../../99_bitacora/epica-08-frontend/bitacora-08-02-cierre.md). ~~**En revisión** (ejecutada en local el 2026-12-18, pasos 0 a 22; sin commit, etiqueta ni despliegue).~~ ~~**Pendiente** (redactada el 2026-12-18; solo documentos, sin ejecutar). Las decisiones D1 a D4 están resueltas; D5 a D7 están abiertas. No empieza hasta que el desarrollador apruebe el inicio y dé la consulta previa de `AGENTS.md`, sección 6 (mover archivos y editar `settings.py`).~~ **D1 a D7 resueltas** (D1 a D4 y D5 a D7 [dicho, 2026-12-18]); el desarrollador aprobó el inicio y dio la consulta previa (mover los siete archivos con `git mv` y editar solo `DIRS` y `STATICFILES_DIRS` de `settings.py`) y confirmó S1 a S5. Resultado de la ejecución en local en «Resultado de la ejecución» y en la [bitácora de ejecución](../../99_bitacora/epica-08-frontend/bitacora-08-02-ejecucion.md). ~~**No pasa a `Terminada` sin el despliegue y la evidencia P1 a P6**~~ (cumplido el 2026-12-18).
- **Épica:** 08 · Frontend ([definición](definicion-epica-08.md), alcance 2). Es la **segunda** iteración de la épica; la primera (08-01) ya está `Terminada`.
- **Fase del plan:** nueva en la reorganización del 2026-10-27 (RDA-014): no viene de una subfase del plan original.
- **Hallazgos que cierra:** ninguno. **Completa** la decisión D1 de la 04-05: AUD-02-016 (`TEMPLATES['DIRS']`) quedó «resuelto» dejando `DIRS` vacío «hasta la 08-02»; aquí `DIRS` pasa a apuntar a una carpeta que existe de verdad.
- **Clase de migración:** ninguna. No se crea, edita ni aplica una migración.
- **Requiere respaldo previo al despliegue:** **no** (ver «Respaldo previo»). No cambia el esquema ni los datos. **(2026-12-18) No se hizo** [dicho].
- **Depende de:** 08-01 (`Terminada`) y 04-05 (D1, `DIRS` vacío hasta esta iteración).
- **La esperan:** las iteraciones 08-03, 08-05, 08-06 y 08-07 de la definición, que escriben en `templates/partials/`, `static/css/`, `static/icons/`, `static/fonts/` y `static/js/` [verificado en documentos: `definicion-epica-08.md`, alcances 3, 5, 6 y 7].
- **Etiqueta:** `v8.1-estaticos-plantillas` (D5, resuelta [dicho]; ~~propuesta~~ confirmada al etiquetar el 2026-12-18: etiqueta anotada con objeto `04e3259` sobre `f03b5c8` [verificado con `git rev-parse`, solo lectura]). Partida y retroceso: `v7.5-deuda-tecnica-menor`.
- **Redactada:** 2026-12-18 ([bitácora de redacción](../../99_bitacora/epica-08-frontend/bitacora-08-02-redaccion.md)). **Base de las lecturas:** `main`, commit `a56e5a2`, árbol limpio.

## Objetivo

Que los archivos estáticos y las plantillas que usa **toda** la aplicación vivan en dos carpetas de la raíz del proyecto, `static/` y `templates/`, y no escondidos dentro de la aplicación `pedidos`, **sin que ninguna pantalla cambie su aspecto ni su comportamiento**. Es refactorización pura: se mueven siete archivos con `git mv`, se corrigen las referencias que apuntaban a los lugares viejos y se agrega una prueba que impide que una referencia rota llegue a producción sin que nadie lo note.

Para quien llega sin contexto: hoy `base.html`, las páginas de error y la de acceso están dentro de `pedidos/templates/`, y la hoja de estilos, el JavaScript y el ícono dentro de `pedidos/static/pedidos/`. Funciona, pero las iteraciones siguientes de la épica (parciales, Tailwind compilado, íconos, fuentes y librerías autoalojadas) necesitan un sitio **del proyecto** donde dejar archivos que no pertenecen a una sola aplicación. Esta iteración prepara ese sitio y deja una red de seguridad. **No** compila nada, **no** crea parciales y **no** mueve las otras 28 plantillas (eso es la 08-04).

## Cómo se lee este documento

- **[verificado en documentos]:** lo leí en un archivo del repositorio (código, prueba o documento) el 2026-12-18, en `main`, commit `a56e5a2`; cito ruta y línea. Las cifras de producción llevan la marca que tenían en su documento de origen.
- **[dicho]:** lo afirmó el desarrollador el 2026-12-18.
- **[derivado]:** cálculo o deducción directa sobre algo verificado.
- **[inferido]:** deducción mía, razonada pero **no comprobada**. Digo cómo se comprueba.
- **No verificado:** lo digo con esas palabras. Nada de lo que depende de PythonAnywhere se vio desde aquí: el agente no entra a producción (`AGENTS.md`, sección 6).
- Los nombres de pruebas, de archivos nuevos y de la etiqueta son **propuestas**: se fijan al ejecutar.

## Conceptos que necesitas

Seis ideas bastan para entender todo lo demás.

1. **Archivo estático.** Un archivo que el servidor entrega tal cual, sin calcular nada: la hoja de estilos (`index.css`), el JavaScript (`index.js`), el ícono (`favicon.svg`). En una plantilla se nombra con `{% static 'css/index.css' %}`, que **solo escribe una dirección**: antepone `STATIC_URL` (`/static/`) al texto y listo. **No comprueba que el archivo exista** [inferido de la documentación de Django: solo `ManifestStaticFilesStorage` falla con un archivo inexistente, y este proyecto usa el almacenamiento por defecto, `settings.py:252-253` sin `STORAGES`]. Por eso un nombre mal escrito no da ningún error: la página carga igual, solo que sin estilos. De ahí la guardia G1.
2. **`STATICFILES_DIRS`, `STATIC_ROOT` y `collectstatic`.** Son tres cosas distintas que se confunden:
   - `STATICFILES_DIRS` es la **lista de carpetas fuente** donde tú guardas estáticos del proyecto, además de los que traen las aplicaciones (`pedidos/static/` y las de Django, como el admin). Hoy no existe en `settings.py`; la agrega esta iteración con `static/`.
   - `STATIC_ROOT` es la **carpeta destino**: una sola, generada, que **no se versiona** (`.gitignore:32`, `staticfiles/`). Hoy es `BASE_DIR / "staticfiles"` (`settings.py:253`). No se toca.
   - `collectstatic` es la orden que **copia** todo lo de las carpetas fuente al destino. Solo agrega y actualiza: **nunca borra** lo que ya estaba (salvo con `--clear`). Es el único modo de que un archivo estático nuevo exista en producción.
   - Ojo con los nombres: `static/` (fuente, versionada, nueva) y `staticfiles/` (destino, ignorada por Git, ya existente) se parecen y son carpetas **distintas**. Django lo vigila: `STATIC_ROOT` no puede estar dentro de `STATICFILES_DIRS` (revisión `staticfiles.E002`); aquí no lo está.
3. **Por qué en producción no basta con mover los archivos.** En el servidor de desarrollo (`runserver` con `DEBUG` activo) Django busca el estático donde esté. En PythonAnywhere **no**: la pestaña **Web** tiene una tabla «Static files» con pares *URL → carpeta*, y el servidor de PythonAnywhere responde esas direcciones **directamente desde esa carpeta, sin pasar por Django ni por el único worker**. Por eso (a) solo existe en producción lo que `collectstatic` copió a la carpeta mapeada y (b) un archivo borrado del repositorio sigue siendo servido mientras siga copiado allí.
4. **`DIRS` frente a `APP_DIRS` en `TEMPLATES`.** Dónde busca Django las plantillas. `APP_DIRS: True` hace que mire la carpeta `templates/` de **cada aplicación instalada**; `DIRS` es una lista de carpetas **del proyecto**. Django busca **primero** en `DIRS` y después en las aplicaciones, así que una plantilla de `DIRS` gana si el nombre coincide. El **nombre** de una plantilla se cuenta desde la raíz de su carpeta de búsqueda: por eso hoy se llama `pedidos/base.html` (el archivo está en `pedidos/templates/pedidos/base.html`, de ahí el «pedidos» doble) y, movido a `templates/base.html`, pasará a llamarse `base.html`. Cambiar el lugar **obliga a cambiar el nombre** en cada `{% extends %}`.
5. **`{% extends 'x' %}` solo se resuelve al mostrar la pantalla.** Si el nombre está mal, la página falla (500) **solo** cuando alguien entra a ella. Una suite que no abre las 33 pantallas no lo vería. De ahí la guardia G2, que resuelve cada nombre sin abrir ninguna pantalla.
6. **`git mv` y el historial.** Git no guarda «movimientos»: guarda archivos y, al comparar, **deduce** un renombre si el contenido se parece al menos un 50 %. Por eso conviene mover con `git mv` y tocar poco el contenido: así `git log --follow` sigue la historia del archivo. Las siete piezas que se mueven cambian entre 1 y 3 líneas de 27 a 332 (más del 90 % igual [derivado]).

## Qué pasa hoy (evidencia)

### E1. Tres estáticos, referenciados solo desde dos plantillas [verificado en documentos]

- `pedidos/static/pedidos/css/index.css` (9.578 B), `pedidos/static/pedidos/js/index.js` (39.043 B) y `pedidos/static/pedidos/img/favicon.svg` (259 B). **Total: 48.880 bytes** (≈ 47,7 KiB; ≈ 48,9 kB) [verificado con el tamaño de cada archivo]. Git versiona los tres.
- Solo `base.html` (`:8` ícono, `:40` hoja, `:329` script) y `registration/login.html` (`:9`, `:37`, `:159`) los nombran, con `{% static 'pedidos/…' %}`; las dos cargan `{% load static %}` en la línea 1. **Ninguna otra plantilla usa `{% static %}`**, y `cotizacion_pdf.html` tampoco: el PDF no depende de los estáticos.
- Ningún `.py` de `pedidos/` nombra los estáticos ni `STATICFILES`; ni `index.css` ni `index.js` tienen `url(...)` ni direcciones `/static/` a mano (`Grep` sobre `pedidos/`).
- **Lo leen por ruta de archivo, no por URL, dos pruebas:** `test_bloqueo_envio.py:63` (`BASE_DIR / 'pedidos' / 'static' / 'pedidos' / 'js' / 'index.js'`) y `test_fechas.py:31` (`…/ 'static' / 'pedidos' / 'css' / 'index.css'`). **No estaban en la lista que me diste**; se romperían al mover (ver «Contradicciones y avisos», 5).

### E2. 33 plantillas, 30 de ellas heredan de `base.html` [verificado en documentos]

- `pedidos/templates/pedidos/`: **30** `.html`; `pedidos/templates/pedidos/errors/`: 2 (`404.html`, `500.html`); `pedidos/templates/registration/`: 1 (`login.html`). **Total 33.**
- **30 llevan `{% extends 'pedidos/base.html' %}` en su línea 1:** 28 de `pedidos/templates/pedidos/` más `errors/404.html` y `errors/500.html`. No heredan: `base.html`, `registration/login.html` (tiene su propio `<head>`) y `cotizacion_pdf.html` (el PDF) [derivado de las 30 coincidencias].
- La definición de la épica dice «28 plantillas de `pedidos/templates/pedidos/`» (`definicion-epica-08.md:11`). **No coincide con la carpeta (30)**, pero sí con las que heredan de la base dentro de ella (30 − `base.html` − `cotizacion_pdf.html` = 28) [derivado]. El número de la definición cuenta otra cosa.
- **Ninguna plantilla usa `{% include %}`** hoy (`Grep` sobre `pedidos/templates`). Los parciales los trae la 08-03.

### E3. `settings.py`: sin `STATICFILES_DIRS` y con `DIRS` vacío [verificado en documentos]

- `PedidosApp/settings.py:140-154`: `TEMPLATES[0]` con `"DIRS": []` (línea 144, precedida por el comentario «Vacío hasta la 08-02 (04-05, D1)») y `"APP_DIRS": True` (145).
- `:115`: `django.contrib.staticfiles` está instalada, y `django.contrib.admin` (`:110`) trae sus propios estáticos, que `collectstatic` también copia a `staticfiles/`.
- `:252-253`: `STATIC_URL = "static/"` y `STATIC_ROOT = BASE_DIR / "staticfiles"`. **No hay `STATICFILES_DIRS`** ni `STORAGES`.
- La carpeta raíz `templates/` **existe vacía y sin versionar en esta copia** (0 elementos, no ignorada por Git) [verificado hoy; la 04-05 ya lo había anotado: `iteracion-04-05…:39`]. `static/` no existe. Ninguna de las dos está en `.gitignore` (solo `staticfiles/` y `node_modules/`, `:32` y `:34`).
- Ninguna aplicación instalada trae una plantilla raíz `base.html`, `404.html` ni `500.html` (el admin usa el prefijo `admin/`), y `registration/login.html` tampoco existe en el admin [inferido de la estructura de Django 6.0; la guardia G2 comprueba el **origen** de cada una, así que no depende de que yo tenga razón].

### E4. Las páginas de error y el acceso nombran sus plantillas por texto [verificado en documentos]

- `pedidos/views/errores.py:13` y `:17`: `render(request, 'pedidos/errors/404.html', status=404)` y `'pedidos/errors/500.html'`. Se enganchan en `PedidosApp/urls.py:39-40` (`handler404`, `handler500`).
- El acceso lo sirve `auth_views.LoginView` sin `template_name` (`PedidosApp/urls.py:30-31`), así que usa el nombre por defecto `registration/login.html`. **Ese nombre no cambia** al mover el archivo a `templates/registration/login.html`.
- **No existe una plantilla 403** ni un manejador 403 propio. La respuesta a un operador que entra donde no debe se decide en la 09-01 (`definicion-epica-09.md:48`): por eso D4.
- **Con `DEBUG` activo, Django no usa estas dos páginas:** muestra su página técnica de error. Solo se ven con `DEBUG=False`, que es como corren las pruebas y producción [inferido de Django; se comprueba en el paso 16]. Consecuencia: el servidor de pruebas del puerto 8001 (que sirve estáticos, así que corre con `DEBUG` activo [inferido de la 08-01]) **no sirve para ver la 404 ni la 500**.

### E5. Qué pruebas nombran lo que se mueve [verificado en documentos]

| Archivo y línea | Qué dice hoy | Qué pasa al mover |
| :-------------- | :----------- | :---------------- |
| `test_errores.py:58`, `:65`, `:81` | `assertTemplateUsed(…, 'pedidos/errors/404.html')` (una vez) y `…/500.html` (dos) | Fallan: la plantilla usada pasa a llamarse `404.html` y `500.html` |
| `test_fronteras_transaccionales.py:514` | `assertTemplateUsed(…, 'pedidos/errors/500.html')` | Falla por lo mismo |
| `test_configuracion.py:60-63` | `test_dirs_de_plantillas_vacio_hasta_la_08_02`: `DIRS == []` y `APP_DIRS` verdadero | Falla: `DIRS` ya no estará vacío (el nombre de la prueba ya anticipaba esta iteración) |
| `test_bloqueo_envio.py:63` | Lee `pedidos/static/pedidos/js/index.js` por ruta | Falla con `FileNotFoundError` |
| `test_fechas.py:31` | Lee `pedidos/static/pedidos/css/index.css` por ruta | Falla con `FileNotFoundError` |

- **No cambian:** `test_mutaciones_post.py:21` (lee `pedidos/templates/pedidos/respaldar_bd.html`, que no se mueve) ni `test_script_resumir_medicion.py`, que usa `/static/pedidos/css/index.css` solo como **dato de ejemplo** de una lista de peticiones (`:157`, `:341`, `:346`, `:408`).
- La suite tiene **1.173 pruebas `OK` y 2 omitidas** [verificado en documentos: registro, 08-01 pasada 2B-0; las pasadas 2C a 2F fueron solo de documentos].

### E6. El procedimiento de despliegue no vería este cambio [verificado en documentos]

- `docs/operacion/despliegue.md:231-239` (3.5): el paso de estáticos se decide con `git diff --stat <anterior> <etiqueta> -- pedidos/static`. **Si la carpeta fuente pasa a `static/`, ese comando no muestra nada y el paso se salta**: el CSS nuevo no llegaría a `staticfiles/` y producción quedaría sin hoja de estilos ni JavaScript propio.
- El orden vigente es **`collectstatic` (3.5) antes del Reload (3.6)**; la 14-05 es el precedente de un despliegue que cambia estáticos (`despliegue.md:998`, «se espera `1 static file copied`»; retroceso con `collectstatic` en `:1005` y en `retroceso.md:45`).

### E7. Los documentos protegidos citan las rutas viejas [verificado en documentos]

- `AGENTS.md:47` («plantillas en `pedidos/templates/`… JavaScript propio en `pedidos/static/pedidos/js/index.js`») y `AGENTS.md:178` (regla 17: «Las plantillas extienden `pedidos/base.html`»).
- `DESIGN.md:3` («de la hoja `pedidos/static/pedidos/css/index.css`»).
- **`README.md:57-58`** (el árbol del repositorio: `pedidos/templates/` y `pedidos/static/`). **No estaba en tu lista**; queda desactualizado igual (ver «Contradicciones y avisos», 6).
- `_planificacion/README.md` no cita ninguna ruta de estáticos ni de plantillas.

### E8. El mapeo de la pestaña Web: lo último que consta es de hace dos meses [verificado en documentos]

- `linea-base-produccion.md:141` (2026-10-20, panel Web): «estáticos `/static/` → `staticfiles`, `/media/` → `media`». **Solo dice el nombre final de la carpeta**, no la ruta completa, y no hay ninguna comprobación posterior. Por eso hay evidencia que pedir (sección «Evidencia de producción»).
- No hay ningún documento que muestre qué hay hoy dentro de `staticfiles/` en el servidor (si `pedidos/` convive con `admin/`, y con qué contenido). El `.gitignore` solo lo oculta de Git.

### E9. Qué viaja en el mismo despliegue además de esta iteración [verificado con `git`, solo lectura]

- Desde `v7.5-deuda-tecnica-menor` hay 12 commits; **fuera de `_planificacion/` y `docs/` solo cambian cuatro archivos**, todos de la 08-01: `scripts/diagnostico/sembrar_base_e2e.py`, `scripts/diagnostico/resumir_medicion_navegador.py` y sus dos pruebas (+1.651 líneas). La 08-01 declaró que viajan con el siguiente despliegue sin efecto en producción. **La lista de «qué debe mostrar el diff» del despliegue debe incluirlos** para no confundirlos con un cambio ajeno.

## Cómo queda

### Qué se mueve (`git mv`, sin cambiar el contenido salvo lo indicado)

| De | A | Cambio de contenido |
| :- | :- | :------------------ |
| `pedidos/static/pedidos/css/index.css` | `static/css/index.css` | ninguno |
| `pedidos/static/pedidos/js/index.js` | `static/js/index.js` | ninguno |
| `pedidos/static/pedidos/img/favicon.svg` | `static/img/favicon.svg` | ninguno |
| `pedidos/templates/pedidos/base.html` | `templates/base.html` | 3 líneas `{% static %}` (`:8`, `:40`, `:329`) |
| `pedidos/templates/pedidos/errors/404.html` | `templates/404.html` | su `{% extends %}` (`:1`) |
| `pedidos/templates/pedidos/errors/500.html` | `templates/500.html` | su `{% extends %}` (`:1`) |
| `pedidos/templates/registration/login.html` | `templates/registration/login.html` | 3 líneas `{% static %}` (`:9`, `:37`, `:159`) |

Las otras 28 plantillas **no se mueven** (lo hace la 08-04). Las carpetas `static/icons/` y `static/fonts/` de D1 **no se crean ahora**: Git no versiona carpetas vacías y nacen con su contenido en la 08-06 (supuesto S1).

### Qué cambia fuera de lo movido

| Dónde | Cambio | Por qué |
| :---- | :----- | :------ |
| 28 plantillas de `pedidos/templates/pedidos/` (línea 1) | `{% extends 'pedidos/base.html' %}` → `{% extends 'base.html' %}` | La base ya no se llama `pedidos/base.html` (concepto 4) |
| `base.html` y `login.html` (6 líneas) | `{% static 'pedidos/css/index.css' %}` → `{% static 'css/index.css' %}`; `'pedidos/js/index.js'` → `'js/index.js'`; `'pedidos/img/favicon.svg'` → `'img/favicon.svg'` | La dirección pública pasa de `/static/pedidos/css/index.css` a `/static/css/index.css` (D1) |
| `pedidos/views/errores.py:13` y `:17` | `'pedidos/errors/404.html'` → `'404.html'`; `'pedidos/errors/500.html'` → `'500.html'` | Renombre de la plantilla |
| `PedidosApp/settings.py` (**consulta previa**) | `"DIRS": [BASE_DIR / "templates"]` (y se quita el comentario «Vacío hasta la 08-02»); nueva línea `STATICFILES_DIRS = [BASE_DIR / "static"]` entre `STATIC_URL` y `STATIC_ROOT`. **`STATIC_ROOT` no cambia** | Concepto 2 y 4 |
| Pruebas (E5) | Cinco archivos actualizados y uno nuevo | D3 |
| `docs/operacion/despliegue.md` | 3.5 corregido y 3.25 nueva | E6 |

**Total de las plantillas que cambian de contenido:** 28 + 2 (404 y 500) de `extends`, más `base.html` y `login.html` por sus `{% static %}` = **32 archivos**; la 33.ª, `cotizacion_pdf.html`, no se toca.

## Alcance

1. Crear `static/` con `css/`, `js/` e `img/` y mover los tres estáticos (D1).
2. Mover `base.html`, `404.html`, `500.html` y `registration/login.html` a `templates/` y apuntar `TEMPLATES['DIRS']` a ella.
3. Corregir `{% static %}`, `{% extends %}`, `errores.py` y `settings.py` (tabla anterior).
4. Actualizar las pruebas que nombran lo movido y agregar la guardia nueva (D3).
5. Corregir `despliegue.md` 3.5 y escribir 3.25; entregar los textos exactos para `AGENTS.md`, `DESIGN.md` y `README.md` (que edita el desarrollador).
6. Pedir y registrar la evidencia del mapeo de la pestaña **Web** y de lo que hay en `staticfiles/` (sección «Evidencia de producción»).
7. Revisar las pantallas de D7 con Playwright MCP antes y después de mover.

## Fuera de alcance

- La página **403** (D4: queda con la 09-01) y cualquier página de error nueva.
- Mover las otras 28 plantillas (08-04), crear `templates/partials/` y `{% include %}` (08-03), compilar Tailwind (08-05), fuentes e íconos (08-06), librerías (08-07) y la política de seguridad de contenido (08-08).
- **Quitar orígenes de la lista blanca de Playwright** (`.claude/` no lo editan los agentes) ni editar `.claude/` o `.mcp.json`. Esta iteración no retira ningún CDN.
- Nombres con huella para los estáticos (`ManifestStaticFilesStorage`) o cualquier cambio de `STORAGES`: es configuración nueva y no se pidió.
- Tocar el cotizador (RDA-031), ITM-05 ni otra épica; la 08-03 en adelante no se inventa aquí.
- Cambiar el aspecto o el comportamiento de una pantalla.

## Quién hace qué

| Parte | Agente | Desarrollador |
| :---- | :----: | :-----------: |
| Aprobar el inicio y dar la consulta previa (mover archivos, `settings.py`) | No | Sí |
| Resolver D5 a D7 | No | Sí |
| Mover, editar, pruebas, guardia y revisión de pantallas en el 8001 | Sí | Revisa |
| Servidor 8001 (levantarlo y apagarlo) | Sí (Bash, `manzagrafica_e2e`) | Comprueba si pide aviso |
| Editar `AGENTS.md`, `DESIGN.md` y `README.md` | **No** (propone el texto) | Sí, en el mismo commit |
| Commit, etiqueta, push y despliegue | No | Sí |
| Evidencia del mapeo y día 0 en producción | **No** (nunca producción) | Sí; el agente entrega los pasos |
| Borrar la carpeta huérfana de producción (D6) | No | Sí |

## Decisiones

### D1 a D4 · resueltas por el desarrollador el 2026-12-18 [dicho]

Ninguna contradice una RDA aceptada: no hay RDA sobre la estructura de carpetas; la definición de la épica (alcance 2) ya la fija y D1 la concreta. D1 respeta RDA-010 (el CSS compilado «se sirve como estático») y D2 aplica la regla «un despliegue, un propósito» (`AGENTS.md`, sección 10, paso 3). Para cada una: lo que decidió y, como registro, la alternativa que se descartó.

- **D1 · Estructura: `static/` plana.** `static/` en la raíz con `css/`, `js/`, `img/`, `icons/` y `fonts/` (sin carpeta `pedidos/` intermedia), y `templates/` en la raíz. **Cambian las URL públicas** (`/static/pedidos/css/index.css` → `/static/css/index.css`) y todas las referencias.
  - *Alternativa descartada* [inferido]: dejar `pedidos/static/pedidos/` y agregar `static/` solo para lo nuevo. Evitaba cambiar URLs, pero dejaba los estáticos en dos sitios para siempre.
  - *Costo aceptado:* se pierde el prefijo `pedidos/` que Django recomienda para evitar choques entre aplicaciones. Con una sola aplicación propia no hay con quién chocar, y el buscador por defecto mira primero `STATICFILES_DIRS` (así el proyecto gana si algún día coincide un nombre) [inferido de la documentación de Django].
- **D2 · Se despliega sola.** Con etiqueta propia y `collectstatic`. Es el único tipo de despliegue en que **el orden importa** (los estáticos deben existir antes del Reload) y donde un error deja el sitio sin estilos para todos; mezclarla con la 08-03 haría imposible saber cuál de las dos causó un fallo.
  - *Alternativa descartada:* viajar junto con la 08-03 (parciales), porque ambas tocan `base.html`. Ahorra un despliegue y pierde la trazabilidad.
- **D3 · Pruebas.** Se actualizan las pruebas que nombran lo movido y se agrega **una guardia nueva**: cada `{% static %}` y cada `{% extends %}` de las plantillas se resuelve (G1 y G2 de «Pruebas y guardias nuevas»).
  - *Alternativa descartada:* solo actualizar las pruebas. No protege contra un nombre mal escrito en una de las 33 plantillas que ninguna prueba abre (concepto 5), ni contra un estático inexistente (concepto 1).
- **D4 · La página 403 queda con la 09-01.** No se crea `403.html` aquí; en `templates/` solo entran `base.html`, `404.html`, `500.html` y `registration/login.html`.

### D5 · Nombre de la etiqueta · **Resuelta: A, `v8.1-estaticos-plantillas`** [dicho, 2026-12-18] ~~Abierta (`PENDIENTE_DESARROLLADOR`; bloquea solo el paso 22 y el despliegue, no la ejecución local)~~

El formato es `v<fase>.<correlativo>-<propósito>` (`despliegue.md`, sección 1). La fase es la 8 y **la 08-01 no tuvo etiqueta**, así que el correlativo es `.1` [verificado en documentos: registro, 08-01 `Terminada` «sin despliegue ni etiqueta»]. Solo falta el propósito. Partida y retroceso: `v7.5-deuda-tecnica-menor` (la última etiqueta desplegada, `despliegue.md`, 3.24).

- **A (recomendada): `v8.1-estaticos-plantillas`.** *Pros:* dice las dos cosas que cambian y la que más riesgo tiene (los estáticos); sigue el patrón de `v7.4-modelos-dominio`. *Contras:* no dice «globales».
- **B: `v8.1-estaticos-globales`.** *Pros:* corta; destaca la parte de `collectstatic`. *Contras:* no menciona las plantillas.
- **C: `v8.1-estructura-global`.** *Pros:* la más corta. *Contras:* vaga; dentro de un año no se sabe qué cambió.

### D6 · La carpeta huérfana `staticfiles/pedidos/` en producción · **Resuelta: B** [dicho, 2026-12-18]: la borra el desarrollador a mano **después** de cerrar el día 0 (solo `staticfiles/pedidos`, nunca `staticfiles/` entera); el agente no toca el servidor ~~Abierta (`PENDIENTE_DESARROLLADOR`; bloquea solo el paso posterior al día 0)~~

`collectstatic` **no borra**: tras el despliegue, `staticfiles/` tendrá los archivos nuevos (`css/`, `js/`, `img/`) **y** los viejos (`pedidos/css/…`, `pedidos/js/…`, `pedidos/img/…`, 48.880 B [derivado]). El mapeo de la pestaña **Web** sigue sirviendo los viejos, así que `/static/pedidos/css/index.css` seguirá respondiendo 200 con el contenido de hoy. Esto es **a la vez una ventaja y una trampa**:

- *Ventaja:* durante la ventana entre el `collectstatic` y el Reload, y para cualquier pestaña que alguien tenga abierta con el HTML viejo, las direcciones viejas siguen funcionando. Y el retroceso a `v7.5` funciona **aunque no se vuelva a correr `collectstatic`**.
- *Trampa:* queda una copia vieja de `index.js` y `index.css` que ya nadie usa. En la 08-05 el CSS cambia; si alguien abre la dirección vieja para «comprobar» algo, verá el contenido congelado de hoy y sacará una conclusión equivocada. Pesa 0,009 % de los 512 MiB [derivado: 48.880 / 536.870.912], así que **no es un problema de disco**.
- **A: dejarla para siempre.** *Pros:* cero pasos; el retroceso siempre es seguro. *Contras:* la trampa de arriba, indefinidamente.
- **B (recomendada): borrarla a mano después de cerrar el día 0** (`rm -r "$PROYECTO/staticfiles/pedidos"`, solo esa carpeta, nunca `staticfiles/` entera). *Pros:* desaparece la trampa; es una orden corta y acotada; la carpeta no está en Git, así que no ensucia el repositorio. *Contras:* un paso manual en el servidor; desde ahí, retroceder a `v7.5` **exige** `collectstatic` (ya lo manda `retroceso.md`, paso 3).
- **C: `collectstatic --clear` durante el despliegue.** *Pros:* deja `staticfiles/` limpia en un solo paso. *Contras:* borra **todo** `staticfiles/` (también el admin) antes de volver a copiar; entre medio, el sitio en marcha pierde sus estilos; y deshace la ventaja del retroceso. No la recomiendo.

### D7 · Pantallas a revisar con Playwright MCP · **Resuelta: A, las cinco de la 08-01** [dicho, 2026-12-18] ~~Abierta (`PENDIENTE_DESARROLLADOR`; bloquea los pasos 3 y 16)~~

`AGENTS.md`, sección 10, paso 5, pide revisar las pantallas tocadas a 360 × 800 y 1280 × 800, en modo claro y oscuro, solo contra `http://127.0.0.1:8001` y la base `manzagrafica_e2e`. Técnicamente cambian 32 plantillas, pero solo cuatro mueven lo que ve el navegador (`base.html`, `login.html`, 404 y 500); las otras 28 solo cambian el nombre de su base, y eso lo cubre la guardia G2 (si el nombre está mal, la prueba falla; si está bien, la pantalla es la misma). **La 404 y la 500 no se pueden ver en el 8001** (E4): las cubre la suite (`assertTemplateUsed` y la guardia) y, la 404, el desarrollador en producción. El panel (`/`) y las pantallas de `/base_datos/` quedan fuera (`AGENTS.md`, sección 5).

- **A (recomendada): las cinco de la 08-01.** Acceso (con `?next=`), detalle de un pedido, listado de pedidos, Trabajo Semanal y «Nuevo pedido»: 5 × 2 anchos × 2 modos = **20 revisiones**, antes y después. *Pros:* ya están medidas (la 08-01 dejó su número de peticiones y su peso), la siembra existe y cubren los dos caminos distintos (`login.html` y `base.html`, esta última con todas las librerías); permiten la comprobación fuerte «mismas peticiones, solo cambia el nombre de los tres archivos propios». *Contras:* no abre una pantalla de cada familia (borrado, pagos, cotizaciones, productos).
- **B: A más una pantalla de cada familia** (un borrado, un formulario de pago, una cotización, un producto y un cliente: ≈ 10 pantallas, **40 revisiones**). *Pros:* confirma a ojo que la herencia funciona en cada familia. *Contras:* el doble de trabajo para un riesgo que la guardia G2 ya cubre; varias necesitan datos o confirmaciones.
- **C: solo acceso y listado de pedidos** (2 pantallas, **8 revisiones**). *Pros:* la más corta. *Contras:* «Nuevo pedido» es la que carga más cosas y la que más preocupa (AUD-04-005); no revisarla es arriesgarse justo ahí.

## Supuestos del redactor (sin decisión; el desarrollador puede vetarlos al aprobar el inicio)

- **S1 · `icons/` y `fonts/` no se crean ahora.** D1 los nombra, pero Git no guarda carpetas vacías y un `.gitkeep` sería un archivo sin función (`collectstatic` ya lo ignora por su nombre que empieza con punto). Nacen en la 08-06 con su contenido. Si prefieres verlas ya, se agregan con `.gitkeep`.
- **S2 · La carpeta raíz `templates/` ya existe vacía en tu copia local y no está versionada;** `git mv` la llena y desde ahí queda versionada. En el servidor la crea Git al hacer el checkout.
- **S3 · Se mantiene el orden `collectstatic` antes del Reload** y no se agrega ninguna orden nueva al procedimiento salvo la comprobación de plantillas del paso B.5 de «Despliegue».
- **S4 · `pedidos/static/` no se vuelve a crear:** una guardia (G4) falla si existe, porque con dos carpetas fuente Django copiaría el mismo nombre dos veces y avisaría de duplicados.
- **S5 · No hace falta una RDA nueva.** La estructura la fija la definición de la épica. Si prefieres dejar D1 por escrito como decisión estructural (porque cambia las URL públicas de los estáticos), propongo la RDA-033, que está libre.
- **S6 · Las bitácoras y el registro** llevan solo conteos y rutas, nunca capturas ni datos de clientes (`AGENTS.md`, sección 7, regla 4).
- **S7 · Los nombres de las pruebas** van en castellano (`AGENTS.md`, regla 18): `test_dirs_de_plantillas_apunta_a_la_carpeta_global`, etc.

## Pasos

Cada paso se anota en la bitácora de ejecución. **Qué bloquea qué:** D5 solo bloquea el paso 22 y el despliegue; D6, el paso posterior al día 0; D7, los pasos 3 y 16. **Por qué este orden:** (1) se mide el «antes» con la estructura vieja, porque después ya no se puede; (2) las pruebas se actualizan **primero** y se ven fallar por la razón correcta (regla 15); (3) se mueve y se corrige todo junto, porque a medias el sitio no arranca; (4) se vuelve a medir y se compara; (5) se escriben los documentos con lo que de verdad pasó.

### Bloque A · Antes de tocar nada

0. **Deriva.** `git status --short` y `git log --oneline a56e5a2..HEAD -- pedidos/templates pedidos/static pedidos/views/errores.py PedidosApp/settings.py pedidos/tests docs/operacion/despliegue.md`. Si algo cambió (por ejemplo, una iteración de la Épica 14), se vuelven a leer E1 a E6 y se avisa: los números de este documento valen para `a56e5a2`.
1. **Aprobación y consulta previa** (`AGENTS.md`, sección 6: «eliminar o mover archivos» y «editar `settings.py`»). El desarrollador aprueba el inicio, resuelve D7 y confirma S1 a S5. **Por qué:** las decisiones de la iteración no reemplazan la consulta previa (precedente: 04-05, paso 0).
2. **Línea base del código.** `python manage.py test pedidos` (cuenta de pruebas y omitidas), `python manage.py check`, `check --deploy` con `DEBUG=False` (con la clave generada que describe `despliegue.md`, sección 2), `makemigrations --check --dry-run` y `python manage.py findstatic pedidos/css/index.css pedidos/js/index.js pedidos/img/favicon.svg` (de solo lectura: muestra dónde los encuentra Django). Todo a la bitácora.
3. **Línea base del navegador (D7).** Levantar el 8001 como manda `AGENTS.md`, sección 5, y entrar por `…/accounts/login/?next=/pedidos/lista/`. Por cada pantalla de D7, ancho y modo (`browser_emulate_media` y recarga): la lista de peticiones (`browser_network_requests` con `static: true`), la **altura del documento** y el número de hojas de estilo con un `browser_evaluate` de solo lectura, y una captura **dentro de `.playwright-mcp/`** (no se copia a la bitácora). **Por qué la altura:** si el CSS no cargara, el documento cambiaría de tamaño de forma brusca; es una prueba barata de «se ve igual». Apagar el servidor y comprobar `000`.

### Bloque B · Primero las pruebas

4. **Actualizar las pruebas existentes** (E5) a los nombres nuevos: `test_errores.py` (3), `test_fronteras_transaccionales.py` (1), `test_configuracion.py` (la prueba de `DIRS`, con nombre nuevo y con `STATICFILES_DIRS`), `test_bloqueo_envio.py:63` y `test_fechas.py:31` (ruta nueva). **Verlas fallar**, cada una por su razón: plantilla usada distinta, `DIRS` distinto, `FileNotFoundError`. Anotar el motivo de cada rojo.
5. **Escribir las guardias G1 a G4** (tabla de «Pruebas y guardias nuevas», en un archivo nuevo del paquete de pruebas). G1 y G2 pasan hoy (la estructura vieja también se resuelve); G3 y G4 **fallan hoy** y deben verse fallar. Las mutaciones que prueban G1 y G2 se hacen después de mover (paso 14).

### Bloque C · Mover y corregir

Un comando por llamada y cortos (los comandos largos fallan en esta consola; `AGENTS.md`, sección 5).

6. **Crear las carpetas y mover los estáticos.** `mkdir -p static/css static/js static/img`, y luego:
   `git mv pedidos/static/pedidos/css/index.css static/css/index.css`
   `git mv pedidos/static/pedidos/js/index.js static/js/index.js`
   `git mv pedidos/static/pedidos/img/favicon.svg static/img/favicon.svg`
7. **Mover las plantillas globales.** `mkdir -p templates/registration` (`templates/` ya existe vacía) y:
   `git mv pedidos/templates/pedidos/base.html templates/base.html`
   `git mv pedidos/templates/pedidos/errors/404.html templates/404.html`
   `git mv pedidos/templates/pedidos/errors/500.html templates/500.html`
   `git mv pedidos/templates/registration/login.html templates/registration/login.html`
8. **Las seis líneas `{% static %}`:** `base.html:8`, `:40`, `:329` y `login.html:9`, `:37`, `:159`, de `'pedidos/img/favicon.svg'`, `'pedidos/css/index.css'` y `'pedidos/js/index.js'` a `'img/favicon.svg'`, `'css/index.css'` y `'js/index.js'`. Con la herramienta de edición, una línea cada vez.
9. **Los 30 `{% extends %}`:** en las 28 plantillas de `pedidos/templates/pedidos/` y en `templates/404.html` y `templates/500.html`, `{% extends 'pedidos/base.html' %}` → `{% extends 'base.html' %}`. Tras editar, `Grep` de `extends 'pedidos/base.html'` sobre `pedidos/` y `templates/` debe dar **0**, y de `extends 'base.html'`, **30**.
10. **`errores.py`:** líneas 13 y 17 (`'404.html'`, `'500.html'`).
11. **`settings.py` (con la consulta previa):** solo las dos líneas de «Qué cambia fuera de lo movido». Nada más del archivo.
12. **Comprobar el resultado en Git y en disco.** `git status --short` muestra **7 renombres** (`R`) y las modificaciones; `git diff --cached -M --summary` los lista como `rename … (9x %)`; `pedidos/static/` y `pedidos/templates/pedidos/errors/` **ya no existen** (si quedó una carpeta vacía, se pide borrarla: una `pedidos/static/` vacía confunde y G4 la cuenta como fallo). Anotar los porcentajes de similitud.

### Bloque D · Comprobar en local

13. **Suite completa.** `python manage.py test pedidos`: las pruebas de los pasos 4 y 5 pasan a verde; **ninguna otra cambia de resultado**. Cuenta nueva = 1.173 + las guardias (estimo entre 6 y 9 [inferido]). Si cae una que no está en E5, **se detiene y se consulta**: significa que algo más nombraba lo movido.
14. **Mutaciones** (cada una vista en rojo y deshecha con la herramienta de edición, no con Git): **M1** `{% static 'css/index.css' %}` → `'css/index.cs'` en `base.html` (G1 falla); **M2** `{% extends 'base.html' %}` → `'bse.html'` en una plantilla (G2 falla); **M3** quitar `STATICFILES_DIRS` de `settings.py` (G1 y G3 fallan); **M4** crear una `pedidos/static/` vacía (G4 falla). Si una mutación **no** pone en rojo su guardia, la guardia no vale y se rehace.
15. **Revisiones de Django.** `check`, `check --deploy` (solo `W005` y `W021` con la clave generada), `makemigrations --check --dry-run` → `No changes detected`, `findstatic css/index.css js/index.js img/favicon.svg` (ahora encuentra los tres en `static/`) y `findstatic pedidos/css/index.css` (ya **no** lo encuentra) y `collectstatic --noinput --dry-run` (no copia nada: lista lo que copiaría; esperado: los tres archivos nuevos entre lo que cambia).
16. **Pantallas (D7).** Repetir el paso 3 sobre la estructura nueva y comparar: **mismo número de peticiones** que la lista del paso 3, todas del propio 8001 con respuesta 200, **ninguna dirección con `/static/pedidos/`**, `/static/css/index.css`, `/static/js/index.js` y `/static/img/favicon.svg` con 200, **misma altura del documento**, mismo número de hojas de estilo y la consola sin errores propios (los avisos de la política de contenido en observación son esperados). Registrar en la bitácora qué pantallas, ancho, modo y resultado, sin capturas. La 404 y la 500 (E4) **no se miran aquí**: la suite las cubre. Apagar el servidor, comprobar `000` y cerrar el navegador.

### Bloque E · Documentos y entrega

17. **`despliegue.md`:** corregir 3.5 y escribir 3.25 con el texto de «Cambios de `despliegue.md`» (la fila de la sección 5 se agrega al desplegar, no antes).
18. **Textos para los documentos protegidos:** se entregan al desarrollador tal como están en «Textos para `AGENTS.md`, `DESIGN.md` y `README.md`», sin editar esos archivos.
19. **Archivo de evidencia:** crear `_planificacion/10_epicas/epica-08-frontend/evidencia-08-frontend/evidencia-08-02.md` con la plantilla 6.3 de `_planificacion/README.md` y las preguntas de «Evidencia de producción» (la carpeta se crea con esta primera evidencia de la épica).
20. **Bitácora de ejecución** (`bitacora-08-02-ejecucion.md`) con la plantilla 6.2: pruebas antes y después, rojos y mutaciones, los siete porcentajes de renombre, pantallas revisadas y lo no verificado.
21. **Registro y auditoría:** fila de la 08-02 y sección 0 del registro; en `auditoria-tecnica.md`, una **nota** en AUD-02-016 («`DIRS` apunta a `templates/` desde la 08-02», sin cambiar su estado «Resuelto»). `decisiones.md`: solo si el desarrollador pide la RDA-033 (S5).
22. **Entrega.** Estado **`En revisión`** (`AGENTS.md`, sección 10, paso 8). Resumen, archivos modificados, «no requiere respaldo previo» y un mensaje de commit de una línea y **200 caracteres o menos** (se cuentan antes de entregarlo), por ejemplo: `Épica 8 - Iteración 08-02: mueve los estáticos a static/ y las plantillas globales a templates/ con git mv, corrige extends y static, y agrega una guardia que las resuelve`. La etiqueta y el despliegue son del desarrollador.

## Cambios de `despliegue.md`

Se escriben en el paso 17. No se editan antes porque describirían una estructura que aún no existe.

### 3.5 Archivos estáticos (texto exacto que reemplaza al actual)

````text
### 3.5 Archivos estáticos (solo si cambiaron)

**[PA · Bash]**

```bash
git diff --stat <etiqueta o commit anterior> <etiqueta> -- static pedidos/static
```

Si muestra cambios: `python manage.py collectstatic --noinput`. Debe terminar con `N static files copied`. Si no muestra nada, salta el paso.

**Dónde están los estáticos (desde la 08-02, `v8.1-estaticos-plantillas`).** Los archivos fuente viven en `static/` (raíz del proyecto, en Git). `staticfiles/` es el **destino** que llena `collectstatic`, no está en Git y es la carpeta que sirve la pestaña **Web** (`/static/` → `staticfiles`). Son carpetas distintas: no copies a mano de una a otra. `pedidos/static` ya no existe, pero se deja en el comando para comparar bien contra etiquetas anteriores a la `v8.1`. Si solo cambia `static/`, este paso **no se puede saltar**: sin él, el servidor sigue sirviendo la copia vieja. Y si una plantilla cambia la ruta de un `{% static %}`, el archivo nuevo debe estar en `staticfiles/` **antes** del Reload (3.6).
````

### 3.25 Despliegue de la 08-02 (`v8.1-estaticos-plantillas`): estáticos y plantillas globales (estructura del texto)

Se redacta al desplegar, con las cifras reales. Estructura:

- **Encabezado:** qué cambia (sin migraciones ni `pip`; **con `collectstatic`**), etiqueta (D5), partida y retroceso `v7.5-deuda-tecnica-menor`, y el aviso de que **las direcciones públicas de los estáticos cambian** y de que **el diff trae también los cuatro archivos de la 08-01**.
- **A. Antes (en tu PC):** suite en verde; `makemigrations --check --dry-run` sin cambios; `git diff --stat v7.5-deuda-tecnica-menor HEAD -- . ":(exclude)_planificacion" ":(exclude)docs"` debe mostrar **solo**: los siete renombres, las 32 plantillas con su línea, `errores.py`, `settings.py`, las pruebas de E5 más la guardia nueva y los cuatro archivos de la 08-01 (E9); y los diffs de `requirements.txt`, `pedidos/migrations` y `pedidos/models` salen **vacíos**.
- **B. Orden:** el de «Despliegue, evidencia y retroceso», abajo.
- **C. Retroceso** y **D. Resultado del día 0** (se llena después).

## Textos para `AGENTS.md`, `DESIGN.md` y `README.md`

Los cuatro documentos protegidos **no los edito**. Los edita el desarrollador **en el mismo commit que la ejecución** (no antes: describirían una estructura que aún no existe, y mientras tanto el agente que ejecuta debe seguirlos tal como están). Cada propuesta lleva lo que pide `AGENTS.md`, sección 2.

### `AGENTS.md`, sección 4 («Stack y versiones»), línea 47

- **Texto actual:** `- **Interfaz:** plantillas en `pedidos/templates/`, estilos con Tailwind CSS, JavaScript propio en `pedidos/static/pedidos/js/index.js`, jQuery, Select2, Summernote y SweetAlert2.`
- **Texto propuesto:** `- **Interfaz:** plantillas globales (la base, las páginas de error y el acceso) en `templates/` y las de cada pantalla en `pedidos/templates/pedidos/`; estáticos propios en `static/` (`static/css/index.css`, `static/js/index.js`); estilos con Tailwind CSS, jQuery, Select2, Summernote y SweetAlert2.`
- **Por qué:** después de la 08-02 la ruta `pedidos/static/pedidos/js/index.js` no existe. **Si no se cambia:** un agente buscará `index.js` donde ya no está o creará un estático nuevo en la carpeta equivocada (G4 lo detectaría, pero tarde).

### `AGENTS.md`, sección 8 («Reglas técnicas»), regla 17, línea 178

- **Texto actual:** `17. **Interfaz.** Las plantillas extienden `pedidos/base.html` y siguen `DESIGN.md`. No se agregan recursos nuevos desde CDN. Texto y controles cumplen contraste WCAG 2.2 AA y tienen foco visible.`
- **Texto propuesto:** `17. **Interfaz.** Las plantillas extienden `base.html` (en `templates/`) y siguen `DESIGN.md`. No se agregan recursos nuevos desde CDN. Texto y controles cumplen contraste WCAG 2.2 AA y tienen foco visible.`
- **Por qué:** el nombre `pedidos/base.html` deja de existir. **Si no se cambia:** una plantilla nueva escrita con `{% extends 'pedidos/base.html' %}` daría `TemplateDoesNotExist` (la guardia G2 lo detecta en la suite, pero la regla escrita sigue mandando mal).

### `DESIGN.md`, línea 3 (párrafo inicial)

- **Texto actual:** `…sus valores salen de la configuración de Tailwind, de la hoja `pedidos/static/pedidos/css/index.css` y de las plantillas.…`
- **Texto propuesto:** `…sus valores salen de la configuración de Tailwind, de la hoja `static/css/index.css` y de las plantillas.…`
- **Por qué:** la ruta citada deja de existir. **Si no se cambia:** la «fuente de verdad del diseño» apunta a un archivo inexistente.

### `README.md`, sección 4 («Organización del repositorio»), líneas 55-58 (**no estaba en tu lista**)

- **Texto actual:**
  ```text
  ├── pedidos/             La aplicación: modelos, vistas, formularios, rutas, migraciones,
  │   │                    utilidades de respaldo y métricas
  │   ├── templates/       Plantillas HTML de cada pantalla, del PDF y de las páginas de error
  │   └── static/          Hoja de estilos, JavaScript propio e ícono del sitio
  ```
- **Texto propuesto:**
  ```text
  ├── pedidos/             La aplicación: modelos, vistas, formularios, rutas, migraciones,
  │   │                    utilidades de respaldo y métricas
  │   └── templates/       Plantillas HTML de cada pantalla y del PDF
  ├── templates/           Plantillas globales: la base, las páginas de error y el acceso
  ├── static/              Hoja de estilos, JavaScript propio e ícono del sitio
  ```
- **Por qué:** `pedidos/static/` desaparece y `pedidos/templates/` ya no tiene las páginas de error. **Si no se cambia:** el árbol del `README` describe un repositorio que ya no existe. (La 08-04 volverá a tocar esta línea cuando ordene las otras 28 plantillas por dominio.)

## Despliegue, evidencia y retroceso

### Respaldo previo

**No corresponde.** `despliegue.md`, sección 2, punto 5, exige respaldo verificado «si el despliegue toca datos o esquema»: éste no cambia ninguna tabla ni dato (sin migraciones). El respaldo automático de los días 1 y 15 sigue su curso. *Precedente distinto:* la 14-05 (que también cambió un estático) hizo uno «de rutina» por decisión suya (`despliegue.md`, 3.18 B, paso 1); si prefieres repetirlo aquí, no estorba.

**Resultado (2026-12-18): no se hizo respaldo previo** [dicho]. Es lo previsto: no hubo migraciones ni cambios de datos [derivado].

### Orden del despliegue (lo hace el desarrollador; texto base de 3.25 B)

Desde la consola Bash de PythonAnywhere, en la raíz del proyecto y con el entorno virtual activo (variables `PROYECTO` y `VENV` de `despliegue.md`, sección 0).

1. **Evidencia «antes»**, con `v7.5-deuda-tecnica-menor` todavía desplegada: las preguntas P1 y P2 de abajo.
2. Etiqueta anotada y `git push` (sección 1); en el PC, el diff de A.
3. **Checkout** (3.2): `git fetch origin --tags` y `git checkout v8.1-estaticos-plantillas` (nunca `git pull`); `git describe --tags` → `v8.1-estaticos-plantillas`; `git status --short` **vacío** (los `??` de `media/` y `staticfiles/` no aparecen: están en `.gitignore`).
4. **`python manage.py collectstatic --noinput`** (paso 3.5; el diff mostrará `static/`). **Esperado:** `3 static files copied` [inferido: los tres archivos nuevos faltan en el destino y los del admin ya estaban, así que figuran como «unmodified»]. Cualquier otra cifra se anota y se explica antes de seguir.
5. **Antes del Reload, comprobar los archivos y las plantillas** (P3 de abajo): los tres archivos nuevos existen en `staticfiles/`, los viejos siguen (D6), y `python manage.py shell -c "from django.template.loader import get_template as g; [g(n) for n in ('base.html','404.html','500.html','registration/login.html')]; print('plantillas OK')"` imprime `plantillas OK`. **Por qué antes del Reload:** si el nombre de una plantilla estuviera mal, es mejor enterarse con la aplicación vieja aún sirviendo que después.
6. `python manage.py makemigrations --check --dry-run` → `No changes detected`; `migrate --plan` → `No planned migration operations.`; `check --deploy` → solo `W005` y `W021`. Si sale otra cosa, **no recargues**: `git checkout v7.5-deuda-tecnica-menor`.
7. **Un solo Reload** (3.6) con una sola línea `Starting uWSGI`; anota su hora y el `aplicacion_lista` de `arranque-en-frio.md`.
8. **Día 0** (P4 y P5 de abajo): acceso con estilos, las tres direcciones nuevas con 200, el admin con estilos, una pantalla de la aplicación completa (listado y «Nuevo pedido») y la 404. `server.log` desde el último `Starting uWSGI`: **cero** `TemplateDoesNotExist` y **ningún** `nivel=ERROR` nuevo. No hace falta `Ctrl+F5`: las direcciones son nuevas, así que el navegador no tiene copia vieja que reutilizar.
9. **D6:** si eliges B, `rm -r "$PROYECTO/staticfiles/pedidos"` **solo después** de cerrar el día 0.

### Retroceso

- `retroceso.md`, **caso 1** (sin migraciones; con estáticos): `git checkout v7.5-deuda-tecnica-menor`, `python manage.py collectstatic --noinput` (**obligatorio si ya borraste la carpeta huérfana; inofensivo si no**), `python manage.py check` y un Reload.
- **Se retrocede** ante una aplicación que no levanta, un `TemplateDoesNotExist` en cualquier pantalla, la pantalla de acceso o la lista de pedidos sin estilos, un `/static/css/index.css` o `/static/js/index.js` que no responde 200 tras el Reload, o `makemigrations --check` distinto de `No changes detected`.
- **No hay datos que deshacer.** Con el checkout de vuelta, Git borra `static/` y `templates/` del servidor; los archivos de `staticfiles/css|js|img` quedan sin uso y sin daño.
- **Resultado (2026-12-18): el retroceso no se usó.** **Cambio por D6-B:** como la carpeta huérfana `staticfiles/pedidos/` se borró hacia las 12:16 [consola], retroceder a `v7.5-deuda-tecnica-menor` **exige `collectstatic --noinput` antes del Reload** (`despliegue.md`, 3.25, apartado C, y `retroceso.md`, caso 1).

### Evidencia de producción (la responde el desarrollador, en `evidencia-08-02.md`)

Por qué se pide: el agente no puede mirar la pestaña **Web** ni la consola de PythonAnywhere, y lo último que consta del mapeo es de hace dos meses y sin la ruta completa (E8). **Reemplaza tu usuario por `<usuario>` y la carpeta del proyecto por `<proyecto>` en lo que pegues.** Si una respuesta no es la esperada, **no despliegues** y avisa.

- **P1 · El mapeo hoy (pestaña Web, tabla «Static files»).** Copia las filas tal cual: la columna URL y la columna Directory. **Esperado:** `/static/` → `/home/<usuario>/<proyecto>/staticfiles` y `/media/` → `/home/<usuario>/<proyecto>/media`. **Si `/static/` apunta a otra carpeta** (por ejemplo a la fuente de un estático): detente. El destino debe ser siempre `staticfiles/`; apuntarlo a `static/` rompería el admin, que solo existe copiado en `staticfiles/admin/`.
- **P2 · Qué hay hoy en `staticfiles/`** (consola, antes del checkout):
  `ls "$PROYECTO/staticfiles"` y `ls "$PROYECTO/staticfiles/pedidos"` y `du -sh "$PROYECTO/staticfiles"`.
  **Esperado:** `admin` y `pedidos` (y, dentro de `pedidos`, `css img js`). Pega las tres salidas.
- **P3 · Después del `collectstatic` y antes del Reload.** La línea final de `collectstatic` (`N static files copied…`), y:
  `ls "$PROYECTO/staticfiles/css" "$PROYECTO/staticfiles/js" "$PROYECTO/staticfiles/img"` → `index.css`, `index.js` y `favicon.svg`; y `test -f "$PROYECTO/staticfiles/pedidos/css/index.css" && echo huerfano-presente` → `huerfano-presente`; y la línea `plantillas OK` del paso 5.
- **P4 · Después del Reload, en una ventana privada del navegador.** Abre estas direcciones y anota el código de respuesta de cada una (pestaña Red de F12 o el propio navegador): `https://manzagrafica.pythonanywhere.com/static/css/index.css`, `…/static/js/index.js`, `…/static/img/favicon.svg` → **200**; `…/static/admin/css/base.css` → **200** (confirma que el mapeo sirve todo `staticfiles/`); `…/static/pedidos/css/index.css` → **200** mientras exista la huérfana (**404** si ya la borraste: es lo esperado con D6-B).
- **P5 · Las pantallas.** El acceso (`/accounts/login/`) con estilos; el listado de pedidos y «Nuevo pedido» con estilos y botones que responden; el admin con estilos; y una dirección que no existe (`/ruta-que-no-existe/`) con sesión iniciada: debe mostrar la página 404 de la aplicación con su navegación. **Sin datos de clientes** en lo que pegues.
- **P6 · Registros.** Desde el último `Starting uWSGI` (3.12 B, paso 6.3, o el conteo de 3.24): número de `TemplateDoesNotExist` (**0** esperado) y de `nivel=ERROR` antes y después.

*No se verifica desde aquí* (y la iteración no pasa a `Terminada` sin ello): que el mapeo sea el esperado, que `staticfiles/` tenga lo descrito en P2, que `collectstatic` copie 3 archivos y que PythonAnywhere sirva las direcciones nuevas. Si el servidor responde una cabecera de caché larga a los estáticos, **tampoco** lo sé (no consta en ningún documento); no afecta a esta iteración porque las direcciones son nuevas.

## Pruebas y guardias nuevas

Archivo nuevo en el paquete de pruebas (propuesta: `pedidos/tests/test_plantillas_y_estaticos.py`). Las guardias leen las plantillas **como texto** con expresiones regulares, así que no abren ninguna pantalla ni necesitan datos.

| Guardia | Qué fija | Hoy |
| :------ | :------- | :-- |
| **G1** estáticos | Cada `{% static '<ruta>' %}` literal de las plantillas de `templates/` y de `pedidos/templates/` cumple `django.contrib.staticfiles.finders.find(ruta)` distinto de `None`. Cuenta lo encontrado y exige **al menos 6** (las seis de `base.html` y `login.html`): sin ese mínimo, una expresión regular rota pasaría en vacío | Verde |
| **G2** extends | Cada `{% extends '<nombre>' %}` literal se resuelve con `engines['django'].get_template(nombre)`; exige **al menos 30**; y `get_template('base.html')`, `'404.html'`, `'500.html'` y `'registration/login.html'` tienen su `origin.name` bajo `BASE_DIR / 'templates'` (así se detecta que otra carpeta o aplicación se las «robe» por el orden de búsqueda) | Verde |
| **G3** configuración | `TEMPLATES[0]['DIRS'] == [BASE_DIR / 'templates']`, `APP_DIRS` verdadero y `STATICFILES_DIRS == [BASE_DIR / 'static']`; `STATIC_ROOT` sigue siendo `BASE_DIR / 'staticfiles'` y no está dentro de `STATICFILES_DIRS` | **Rojo** |
| **G4** sin restos | `pedidos/static/` **no existe** y `pedidos/templates/pedidos/errors/` tampoco; las plantillas movidas existen en su lugar nuevo | **Rojo** |

- Las dos de G1 y G2 no cubren `{% static %}` ni `{% extends %}` con **variable** (`{% extends base %}`): hoy no hay ninguno [verificado en E1 y E2]. Si algún día aparece, la guardia lo cuenta aparte y avisa.
- **No cubre `{% include %}`** (hoy ninguna plantilla lo usa). Lo introduce la 08-03 y esa iteración extiende la guardia con una línea.
- Boceto de G1, para ajustar al escribirla (no es código del repositorio):

```python
PATRON_STATIC = re.compile(r"""\{%\s*static\s+(['"])(?P<ruta>[^'"]+)\1\s*%\}""")
# recorre templates/ y pedidos/templates/, junta (archivo, ruta) y, con subTest por cada una,
# self.assertIsNotNone(finders.find(ruta), f'{archivo}: {ruta} no existe en ninguna carpeta fuente')
```

- Las pruebas del paso 4 (E5) **no son nuevas**: se actualizan.
- No hay prueba automática del mapeo de PythonAnywhere ni de `collectstatic` real: son producción.

## Cómo se demuestra cada cosa

1. **Que no cambió ninguna pantalla:** mismas peticiones, mismos 200, misma altura del documento y mismas hojas de estilo en las cinco pantallas de D7, antes y después (pasos 3 y 16); y la suite en verde sin más cambios que los de E5.
2. **Que no se perdió historia:** `git diff --cached -M --summary` lista los siete archivos como `rename` con su porcentaje; después del commit, `git log --follow -- templates/base.html` muestra la historia anterior (lo comprueba el desarrollador).
3. **Que una referencia rota no pasa desapercibida:** las mutaciones M1 a M4 en rojo y deshechas.
4. **Que las plantillas se encuentran donde dice `settings.py`:** G2 con el origen de cada una.
5. **Que no se tocó nada más:** `git diff --stat` solo muestra renombres, las 32 líneas de plantillas, `errores.py`, `settings.py` (dos líneas), pruebas y documentos; sin migraciones ni `requirements.txt`; `makemigrations --check` sin cambios.
6. **Que producción sirve lo nuevo:** solo la evidencia P1 a P6.

## Criterios de aceptación

- [x] Aprobación de inicio y consulta previa del desarrollador; D5 a D7 resueltas [dicho, 2026-12-18].
- [x] `static/` con `css/index.css`, `js/index.js` e `img/favicon.svg`, movidos con `git mv` (renombre detectado); `pedidos/static/` ya no existe; ningún `{% static 'pedidos/…' %}` queda.
- [x] `templates/` con `base.html`, `404.html`, `500.html` y `registration/login.html`, movidos con `git mv`; `pedidos/templates/pedidos/errors/` ya no existe; `Grep` da **0** `extends 'pedidos/base.html'` y **30** `extends 'base.html'`.
- [x] `settings.py`: `DIRS` y `STATICFILES_DIRS` como en la tabla y **ninguna otra línea tocada**; `STATIC_ROOT` sin cambio.
- [x] `errores.py` renderiza `404.html` y `500.html`.
- [x] Las cinco pruebas de E5 (siete, ver aviso 5) vistas en rojo por la razón correcta y luego en verde; G3 y G4 vistas en rojo; M1 a M4 en rojo y deshechas; suite completa en verde (1.173 + las nuevas; 2 omitidas).
- [x] `check`, `check --deploy` (solo `W005` y `W021`) y `makemigrations --check --dry-run` sin cambios; ninguna migración.
- [x] Pantallas de D7 a 360 × 800 y 1280 × 800, en claro y oscuro: mismas peticiones y 200, ninguna a `/static/pedidos/`, misma altura, consola sin errores propios; servidor apagado (`000`) y navegador cerrado.
- [x] `despliegue.md` 3.5 corregido y 3.25 escrita; textos para `AGENTS.md`, `DESIGN.md` y `README.md` entregados **sin editar** esos archivos; `.env`, `.claude/` y `.mcp.json` sin leer ni tocar.
- [x] `evidencia-08-02.md` creada con P1 a P6; bitácora de ejecución y registro al día; estado `En revisión`; commit sugerido de una línea y 200 caracteres o menos.
- [x] **Del desarrollador, tras el despliegue (día 0):** P1 a P6 respondidas y conformes; un solo `Starting uWSGI` (11:54:14); cero `TemplateDoesNotExist` (y 0 `Traceback`, `OperationalError`, `IntegrityError` y «gone away»); `nivel=ERROR` 7 y 7 [consola]. Con eso pasa a `Terminada` (2026-12-18).

## Riesgos

| Riesgo | Efecto | Mitigación |
| :----- | :----- | :--------- |
| **El paso 3.5 no se activa** (E6) | Producción sin hoja de estilos ni JavaScript propio | Corregir 3.5 (`-- static pedidos/static`); el despliegue 3.25 lo nombra; evidencia P3 |
| **Reload antes de `collectstatic`** | Páginas sin CSS/JS hasta copiar | El orden 3.5 → 3.6 ya vigente; las direcciones viejas siguen sirviéndose (D6), así que la ventana no deja el sitio sin estilos mientras la carpeta huérfana exista |
| **Un `{% static %}` con nombre mal escrito** (concepto 1) | La página carga sin estilos y sin ningún error | G1 y M1 |
| **Un `{% extends %}` con nombre mal escrito** (concepto 5) | 500 solo en esa pantalla | G2, M2 y el paso B.5 (plantillas cargan antes del Reload) |
| **El mapeo de `/static/` no apunta a `staticfiles`** (E8) | Una de dos: hoy ya sirve algo distinto y esta iteración lo rompe, o el despliegue «no se nota» en lo que se mira | P1 antes de desplegar; si no es lo esperado, no se despliega |
| **Confundir `static/` con `staticfiles/`** | Copiar a mano al destino; apuntar el mapeo a la fuente; editar el destino (se pierde en el próximo `collectstatic`) | Concepto 2; texto de 3.5; P1 lo vigila |
| **Una plantilla de otra carpeta tapa a `base.html`** (orden de búsqueda) | Se muestra una base ajena | G2 comprueba el `origin` |
| **Rutas de archivo escritas a mano en pruebas** (E5) | `FileNotFoundError` al mover | Las dos pruebas se actualizan; la lista de E5 se revisa en el paso 0 y el paso 13 se detiene si cae otra |
| **El renombre no se detecta** (menos del 50 % de parecido) | Se pierde `git log --follow` de ese archivo | Cambios de 1 a 3 líneas sobre 27 a 332 (> 90 %, [derivado]); el paso 12 muestra el porcentaje de cada una |
| **Retroceso con la huérfana borrada** | Sin estilos tras volver a `v7.5` si se olvida `collectstatic` | `retroceso.md` ya lo manda; la sección «Retroceso» lo repite; D6-B se hace **después** del día 0 |
| **Copia vieja de `index.js` e `index.css` en producción** (D6) | Una conclusión equivocada al «comprobar» en la dirección vieja | D6-B |
| **404/500 invisibles en el 8001** (E4) | La revisión de pantallas no las ve | La suite las cubre; la 404 se mira en producción (P5); la 500 no se provoca en producción |
| **Mezcla con los cuatro archivos de la 08-01** (E9) | Confundirlos con un cambio ajeno al revisar el diff | Están en la lista esperada de 3.25 A |
| **Una iteración de la Épica 14 entra a `main` antes de etiquetar** | Despliegue con dos propósitos (RDA-007) | Paso 0 y `git log` de 3.25 A |
| **La 08-05 escribirá `static/css/` justo después** | Pisar archivos si esta iteración no está cerrada | Va después: 08-05 depende de la 08-03, que depende de ésta |
| **El hook bloquea comandos largos o con comillas** | Intento perdido | Un comando por llamada (`AGENTS.md`, sección 5) |

## Contradicciones y avisos

1. **«28 plantillas»** (`definicion-epica-08.md:11`) frente a **30** en `pedidos/templates/pedidos/`: la cifra de la definición coincide con las que heredan de la base dentro de esa carpeta, no con la carpeta [derivado]. **No edité la definición.**
2. **La definición dice que la 08-02 «mueve archivos sin cambiar su contenido»** (`definicion-epica-08.md:87`). **No es exacto:** hay que editar 32 plantillas (30 por su `extends` y 2, `base.html` y `login.html`, por sus seis `{% static %}`), `errores.py` y `settings.py`. El principio sigue vigente en lo que importa: se mueve con `git mv` y se cambia lo mínimo.
3. **El tamaño de los estáticos:** dijiste 47,6 KB; **medí 48.880 bytes** (47,7 KiB; 48,9 kB) sumando `index.css` (9.578), `index.js` (39.043) y `favicon.svg` (259). Es una diferencia de ≈ 0,1 KiB y no cambia nada; el dato firme es el de los bytes. **Corrección (2026-12-18, ejecución) [consola, `git cat-file -s`]:** en Git los estáticos pesan **9.231 + 38.127 + 255 = 47.613 B**; los 48.880 B son la copia de trabajo de Windows con fines de línea CRLF. El «47,6 KB» del desarrollador era el tamaño en Git.
4. **`icons/` y `fonts/` en D1** no pueden crearse vacías en Git (S1). Se crean en la 08-06 con contenido.
5. **Las pruebas que se rompen son siete, no cinco:** además de `test_errores.py` (×3), `test_fronteras_transaccionales.py` (×1) y `test_configuracion.py`, **`test_bloqueo_envio.py:63` y `test_fechas.py:31` leen los estáticos por ruta de archivo** y fallarían con `FileNotFoundError`. Están en E5 y en el paso 4.
6. **`README.md:57-58` también cita las rutas viejas** y no estaba en tu lista de documentos a editar. Va con texto propuesto arriba.
7. **Editar `settings.py` y mover archivos exigen consulta previa** (`AGENTS.md`, sección 6). La hoja de decisiones D1 a D4 no la reemplaza (paso 1).
8. **La 404 y la 500 no se pueden ver en el servidor de pruebas** (E4, `DEBUG` activo [inferido]). El criterio «revisión de pantallas» de `AGENTS.md`, sección 10, paso 5, se cumple para ellas con la suite; lo declaro para que nadie crea que se miraron.
9. **Las direcciones públicas de los estáticos cambian** (`/static/pedidos/css/index.css` → `/static/css/index.css`). Nada del repositorio las cita por dirección salvo `test_script_resumir_medicion.py`, que las usa como dato de ejemplo (E5). **Para la 08-09:** la medición compara el **número** de peticiones, el peso y los hosts, no las direcciones de los archivos propios; el resumidor agrupa por host [inferido de sus pruebas]. Se verifica en el paso 16 comparando con las listas de la 08-01.
10. **El despliegue viaja con los cuatro archivos de la 08-01** (E9): «un despliegue, un propósito» se cumple en lo que cambia la aplicación; esos cuatro no la tocan.
11. **Aviso para la 08-04** (no la redacto): `test_mutaciones_post.py:21` y todos los `assertTemplateUsed('pedidos/…')` seguirán nombrando las 28 plantillas de `pedidos/templates/pedidos/` con su nombre actual; la 08-04 los cambiará al moverlas.
12. **Documentos protegidos:** `AGENTS.md`, `DESIGN.md`, `README.md` y `_planificacion/README.md` **no los edité**. Propongo cambios a los tres primeros (arriba); `_planificacion/README.md` no necesita ninguno.
13. **Marcas de producción.** Todo lo de PythonAnywhere (mapeo, contenido de `staticfiles/`, que `collectstatic` copie 3 archivos) es **no verificado**: viene de `linea-base-produccion.md:141` (2026-10-20) o es una inferencia mía.

## Resultado de la ejecución

**Ejecutada en local el 2026-12-18 (pasos 0 a 22), `En revisión`.** Sin commit, etiqueta ni despliegue; sin migraciones; sin tocar PythonAnywhere, respaldos, `.env`, `.claude/` ni `.mcp.json`. Detalle en la [bitácora de ejecución](../../99_bitacora/epica-08-frontend/bitacora-08-02-ejecucion.md). Marcas: [consola] salida de un comando que corrí; [captura] lo medido con Playwright MCP en el 8001; [derivado] cálculo sobre lo anterior. Nada de producción figura como verificado.

- **Paso 0 (deriva):** árbol limpio y ningún commit nuevo sobre lo que se mueve desde `a56e5a2` [consola]. **Corrección 2:** `test_mutaciones_post.py:21` solo lee `respaldar_bd.html`, que no se mueve: **no cambia de conteo ni de resultado** [consola].
- **Paso 2 (línea base):** 1.173 pruebas `OK`, 2 omitidas (967 s); `check` limpio; `makemigrations --check --dry-run` sin cambios; `check --deploy` solo con `W005` y `W021` (necesita `SEGURIDAD_PRODUCCION=True` además de `DEBUG=False` y una clave generada); `findstatic` encontraba los tres archivos en `pedidos/static/pedidos/` [consola].
- **Paso 3 (línea base del navegador):** 20 revisiones (cinco pantallas × 2 anchos × 2 modos) en el 8001 con `manzagrafica_e2e` ya sembrada (detalle = pedido 122 de la base inventada). Medí por pantalla: lista de peticiones (`browser_network_requests`, `static: true`), `scrollHeight` del documento, **mayor `scrollHeight` entre todos los elementos**, número de elementos, hojas de estilo y recursos. El alto del documento (`scrollHeight`) **no sirve como prueba de «se ve igual»**: la aplicación scrollea dentro de un contenedor y el documento vale siempre el alto de la ventana (800); por eso agregué el mayor `scrollHeight` de los elementos y el conteo de elementos. Las cuatro del acceso se repitieron con esa métrica antes de mover. Sin capturas de imagen: la comparación es numérica [captura].
- **Paso 4 (pruebas primero):** las **siete** pruebas de E5 se vieron en rojo por la razón correcta: `test_errores.py` ×3, `test_fronteras_transaccionales.py` ×1 (plantilla usada `pedidos/errors/…` en vez de `404.html`/`500.html`), `test_configuracion.py` (`DIRS == []`) y `test_bloqueo_envio.py` y `test_fechas.py` (`FileNotFoundError`) [consola].
- **Paso 5 (guardias):** `pedidos/tests/test_plantillas_y_estaticos.py`, **11 pruebas**: G1 (2), G2 (3), G3 (2) y G4 (4). Hoy en rojo: G3 y G4, como se esperaba. **Dos desvíos de lo redactado:** (1) **G4** falla por **archivos** en `pedidos/static/` y en `pedidos/templates/pedidos/errors/`, no por una carpeta vacía (corrección 3: Git no versiona carpetas vacías); (2) la comprobación del **origen** de las cuatro plantillas globales no puede pasar «hoy» (`base.html`, `404.html` y `500.html` no existen en `templates/` antes de mover), así que va como prueba aparte de G2 (`test_las_plantillas_globales_salen_de_la_carpeta_global`) y se vio en rojo antes de mover. G1 y el resto de G2 pasaron antes de mover [consola]. Un ajuste posterior: el test de `STATIC_ROOT` de G3 exige que `STATICFILES_DIRS` no esté vacía, para no pasar en vacío.
- **Pasos 6 a 12 (mover y corregir):** siete `git mv`; seis `{% static %}`; 30 `{% extends %}` (con `git grep`: **0** `extends 'pedidos/base.html'` y **30** `extends 'base.html'`); `errores.py` (dos líneas); `settings.py` (`DIRS` y `STATICFILES_DIRS`, y se quitó el comentario «Vacío hasta la 08-02»; nada más). Renombres detectados [consola, `git diff -M HEAD --summary`]: `index.css`, `index.js` y `favicon.svg` **100 %**; `base.html` **99 %**; `404.html`, `500.html` y `login.html` **97 %**. Con solo los renombres en el índice, 100 % los siete: la similitud real incluye las ediciones y sale al hacer `git add` de cada archivo. **Quedan cuatro carpetas vacías que no borré** (`AGENTS.md`, sección 6: eliminar requiere consulta): `pedidos/static/pedidos/css`, `…/js`, `…/img` y `pedidos/templates/pedidos/errors`; G4 no las cuenta y Git no las versiona.
- **Paso 13 (suite):** **1.184 pruebas `OK`, 2 omitidas** (933 s) = 1.173 + 11 guardias; ninguna otra cambió de resultado [consola].
- **Paso 14 (mutaciones, cada una en rojo y deshecha con la herramienta de edición):** **M1** `css/index.cs` en `base.html` → G1 en rojo (1 subprueba: «`css/index.cs` no existe en ninguna carpeta fuente»); **M2** `'bse.html'` en `pago_list.html` → G2 en rojo (`TemplateDoesNotExist`); **M3** sin `STATICFILES_DIRS` → G1 (6 subpruebas), G3 (2) y `test_configuracion` en rojo; **M4** un **archivo** en `pedidos/static/` (no una carpeta vacía) → G4 en rojo [consola]. Al terminar, el módulo y `test_configuracion` en verde.
- **Paso 15:** `check` sin problemas; `check --deploy` solo `W005` y `W021`; `makemigrations --check --dry-run` → `No changes detected`; `findstatic css/index.css js/index.js img/favicon.svg` los encuentra en `static/` y `findstatic pedidos/css/index.css` ya no lo encuentra; `collectstatic --noinput --dry-run` lista 133 archivos (130 del admin y los 3 propios; ninguno de `pedidos/static/`; la carpeta `staticfiles/` no existe en esta copia) [consola].
- **Paso 16 (pantallas, después):** las 20 revisiones coinciden con el «antes» [captura]: el mismo número de peticiones (12 el acceso y 17 las demás, en las 40 listas), **ninguna a `/static/pedidos/`**, las tres direcciones nuevas con 200 en las 20 listas (60 de 60), una sola respuesta no 200 en cada lista (la redirección 302 de `cdn.tailwindcss.com`, igual que antes), el mismo mayor `scrollHeight` y número de elementos y las mismas hojas de estilo, claro y oscuro (la clase `dark` según el modo). Consola: 0 errores propios; los avisos por pantalla son los mismos de antes (el de Tailwind CDN y el de «No se encontraron botones de acordeón», ahora citando `/static/js/index.js:750`). **La 404 y la 500 propias no se ven en el 8001:** al abrir una dirección inexistente, el 8001 respondió la página técnica de Django («Page not found at …»), con `DEBUG` activo. Servidor apagado (`000`) y navegador cerrado.
- **Pasos 17 a 21:** `despliegue.md` 3.5 corregido y 3.25 escrita; textos propuestos para `AGENTS.md`, `DESIGN.md` y `README.md` en la bitácora de ejecución (sin editarlos); [evidencia-08-02](evidencia-08-frontend/evidencia-08-02.md) con P1 a P6; registro y nota en AUD-02-016.

### Criterios de aceptación: estado al entregar

~~Todos los de local, cumplidos; el último, del desarrollador tras el despliegue, **pendiente**.~~ Todos los de local, cumplidos al entregar; el último, del desarrollador tras el despliegue, **cumplido el 2026-12-18** (ver «Resultado del día 0 en producción»). Marca de cada uno: ver los pasos de arriba.

## Resultado del día 0 en producción (2026-12-18) [consola, dicho, captura; no lo vio el agente]

Todo lo de producción es [consola], [dicho] o [captura], pegado o dicho por el desarrollador; el agente no vio el servidor. Las cifras de `git` marcadas [verificado] las comprobó el agente en local, solo lectura. Detalle en [`despliegue.md`, 3.25 (apartado D) y sección 5](../../../docs/operacion/despliegue.md), la [evidencia 08-02](evidencia-08-frontend/evidencia-08-02.md) y la [bitácora de cierre](../../99_bitacora/epica-08-frontend/bitacora-08-02-cierre.md).

| Qué | Resultado |
| :-- | :-------- |
| **Tag (etiqueta)** | `v8.1-estaticos-plantillas`, **anotada, objeto `04e3259` sobre `f03b5c8`**, publicada [dicho; [verificado] con `git rev-parse`]. `f03b5c8` es el commit que agrega las respuestas P1 y P2 a la evidencia, después del commit de la ejecución (`19844e5`) y del que edita `AGENTS.md`, `DESIGN.md` y `README.md` (`6c53ab6`). Partida y retroceso `v7.5-deuda-tecnica-menor` (`472e5ee`), **no usado**. Sin migraciones ni `pip`; con `collectstatic` |
| **Respaldo** | **Sin respaldo previo** [dicho]: no cambia el esquema ni los datos (`despliegue.md`, sección 2, punto 5) |
| **Qué viajó** | 16 commits desde la `v7.5`; fuera de `_planificacion/` y `docs/`, **50 archivos (+1.878 −54)** [verificado con `git diff --shortstat`]: siete renombres, 28 plantillas, `errores.py`, `settings.py`, `AGENTS.md`, `DESIGN.md`, `README.md`, cinco pruebas actualizadas, la guardia nueva y los cuatro archivos de la 08-01. Diffs de `requirements.txt`, `pedidos/migrations` y `pedidos/models` **vacíos** [verificado] |
| **Antes del Reload** | `collectstatic` → **`3 static files copied`, 130 unmodified**; los tres archivos nuevos en `staticfiles/`; la huérfana presente; `plantillas OK`; `makemigrations --check --dry-run` → `No changes detected`; `migrate --plan` sin operaciones (solo `mysql.W002`, AUD-02-020); `check --deploy` solo con `W005` y `W021` [consola] |
| **Arranque** | Checkout hacia las 11:49; un solo `Starting uWSGI` a las **11:54:14** (hora de Chile); `aplicacion_lista` **0,49 s**; `ready_in` 1 s [consola]. Dentro del rango previo (0,28 a 0,69 s) y por debajo de la `v7.4` (0,68 s) y la `v7.5` (0,67 s); **una sola muestra** |
| **Direcciones** | Las tres nuevas y `/static/admin/css/base.css`: **200**. `/static/pedidos/css/index.css`: **200** con la huérfana y **404** sin ella (página de error en una captura; código dicho) [dicho, captura] |
| **Pantallas** | La 404 propia (`/ruta-que-no-existe/`) con estilos y navegación [captura]; acceso, listado de pedidos, «Nuevo pedido» y admin con estilos [dicho] |
| **Registros** | Desde el último `Starting uWSGI`: **0** coincidencias de `TemplateDoesNotExist`, `Traceback`, `OperationalError`, `IntegrityError` y «gone away»; `nivel=ERROR` **7 antes y 7 después** en `server.log`; `error.log` sin líneas nuevas [consola] |
| **D6-B** | Hecha hacia las 12:16: `rm -r "$PROYECTO/staticfiles/pedidos"`, sin error [consola] |
| **Retroceso** | **No se usó.** Desde D6-B, retroceder a `v7.5` **exige** `collectstatic --noinput` antes del Reload |

**Advertencias (ninguna bloquea):**

1. **El arranque es una sola muestra:** 0,49 s no explica el borde alto de la `v7.4` y la `v7.5` ni lo descarta; la fila abierta del registro sigue abierta.
2. **Las pantallas y las direcciones son del desarrollador, no del agente:** P4 y P5 son [dicho] (con una captura de la 404 propia y otra de la página de error de la dirección vieja); no se informó el detalle punto por punto (botones, selectores ni modo oscuro).
3. **La 500 propia no se provoca en producción:** solo la cubren las pruebas (`assertTemplateUsed('500.html')`).
4. **No se informaron** `git describe --tags` ni el diff de la etiqueta en el servidor, ni el contador de CPU de las consolas.

## Avisos para la 08-03 (no se hacen aquí)

- **Ya no existe `extends 'pedidos/base.html'`:** toda plantilla nueva extiende `'base.html'`. Las guardias G2 (`{% extends %}` literal resuelve) y G4 (`pedidos/static/` y `pedidos/templates/pedidos/errors/` sin archivos) lo vigilan en la suite; **ninguna cubre `{% include %}`**: la 08-03, que introduce los parciales en `templates/partials/`, debe ampliar G1 y G2 con una línea.
- **`README.md`, sección 3, aún dice que `pedidos` contiene plantillas y estáticos** (ver la propuesta de texto en la [bitácora de cierre](../../99_bitacora/epica-08-frontend/bitacora-08-02-cierre.md), «Propuesta para el desarrollador»). Los de la sección 4 (árbol del repositorio) ya los editó el desarrollador en `6c53ab6`.
