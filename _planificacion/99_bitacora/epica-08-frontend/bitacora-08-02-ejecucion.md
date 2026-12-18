# Bitácora 08-02 · Estáticos y plantillas globales (ejecución)

- **Fecha:** 2026-12-18
- **Agente:** Claude Code (Sonnet 5.5)
- **Iteración:** [08-02 · Estáticos y plantillas globales](../../10_epicas/epica-08-frontend/iteracion-08-02-estaticos-y-plantillas-globales.md) · [redacción](bitacora-08-02-redaccion.md) · [evidencia 08-02](../../10_epicas/epica-08-frontend/evidencia-08-frontend/evidencia-08-02.md)
- **Estado final:** En revisión (ejecutada en local, pasos 0 a 22; sin commit, etiqueta ni despliegue)
- **Marcas:** [verificado en documentos], [consola] (salida de un comando que corrí), [captura] (medido con Playwright MCP en el 8001), [derivado], [inferido], [dicho]. Nada de producción figura como verificado.

## Resumen

Se movieron con `git mv` los tres estáticos propios a `static/` y las cuatro plantillas globales (la base, la 404, la 500 y el acceso) a `templates/`, ambas en la raíz. Se corrigieron seis `{% static %}`, 30 `{% extends %}`, `errores.py` (dos líneas) y `settings.py` (`DIRS` y `STATICFILES_DIRS`, nada más). Se actualizaron las siete pruebas que nombraban lo movido y se escribieron cuatro guardias (11 pruebas) que resuelven cada `{% static %}` y cada `{% extends %}`; M1 a M4 las pusieron en rojo y se deshicieron. Suite de 1.173 a **1.184 pruebas `OK`** (2 omitidas), sin migraciones. Las cinco pantallas de D7 salen idénticas antes y después, a 360 × 800 y 1280 × 800, en claro y oscuro.

**Autorización recibida [dicho, 2026-12-18]:** inicio aprobado, consulta previa dada (mover los siete archivos con `git mv` y editar solo `DIRS` y `STATICFILES_DIRS` de `settings.py`), D5 `v8.1-estaticos-plantillas`, D6 B (la carpeta huérfana de producción la borra el desarrollador tras el día 0), D7 A (las cinco pantallas de la 08-01), S1 a S5 confirmados.

## Correcciones a la iteración (las tres que se dieron)

1. **Aviso 3 (tamaño de los estáticos):** en Git pesan 9.231 + 38.127 + 255 = **47.613 B** [consola, `git cat-file -s HEAD:…`]; los 48.880 B de la iteración son la copia de trabajo de Windows con CRLF. Anotado en la iteración (aviso 3) y en `despliegue.md` 3.25.
2. **Paso 0:** `test_mutaciones_post.py:21` recorre `pedidos/templates/pedidos/`, pero solo lee `respaldar_bd.html`, que no se mueve: **no cambia de conteo ni de resultado** [consola]. Ninguna otra prueba cayó fuera de las siete de E5.
3. **G4:** falla por **archivos** en `pedidos/static/` (y en `pedidos/templates/pedidos/errors/`), no por una carpeta vacía; M4 se hizo con un archivo temporal.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `static/css/index.css`, `static/js/index.js`, `static/img/favicon.svg` | Movidos con `git mv` desde `pedidos/static/pedidos/…` (100 %) |
| `templates/base.html` | Movido desde `pedidos/templates/pedidos/` (99 %); tres `{% static %}` (`:8`, `:40`, `:329`) |
| `templates/404.html`, `templates/500.html` | Movidos desde `pedidos/templates/pedidos/errors/` (97 %); su `{% extends %}` |
| `templates/registration/login.html` | Movido desde `pedidos/templates/registration/` (97 %); tres `{% static %}` (`:9`, `:37`, `:159`) |
| 28 plantillas de `pedidos/templates/pedidos/` | Línea 1: `{% extends 'pedidos/base.html' %}` → `{% extends 'base.html' %}` |
| `pedidos/views/errores.py` | `'404.html'` y `'500.html'` (líneas 13 y 17) |
| `PedidosApp/settings.py` | `"DIRS": [BASE_DIR / "templates"]` (se quitó el comentario «Vacío hasta la 08-02»); `STATICFILES_DIRS = [BASE_DIR / "static"]` entre `STATIC_URL` y `STATIC_ROOT`. Nada más |
| `pedidos/tests/test_errores.py` (3), `test_fronteras_transaccionales.py` (1), `test_configuracion.py`, `test_bloqueo_envio.py`, `test_fechas.py` | Nombres y rutas nuevas; la prueba de `DIRS` pasa a `test_dirs_de_plantillas_apunta_a_la_carpeta_global` y comprueba también `STATICFILES_DIRS` |
| `pedidos/tests/test_plantillas_y_estaticos.py` | **Nuevo:** guardias G1 a G4 (11 pruebas) |
| `docs/operacion/despliegue.md` | 3.5 corregida (`-- static pedidos/static` y el aviso de dónde están los estáticos) y 3.25 nueva |
| `_planificacion/10_epicas/epica-08-frontend/evidencia-08-frontend/evidencia-08-02.md` | **Nuevo:** P1 a P6 |
| `_planificacion/10_epicas/epica-08-frontend/iteracion-08-02-…md` | Estado, D5 a D7 resueltas, aviso 3 corregido, criterios y «Resultado de la ejecución» |
| `_planificacion/00_producto/auditoria-tecnica.md` | Nota en AUD-02-016 (estado «Resuelto» sin cambio) |
| `_planificacion/00_producto/registro-pendientes.md` | Sección 0, fila de la 08-02 y línea del historial |

**No se tocaron:** `AGENTS.md`, `DESIGN.md`, `README.md`, `_planificacion/README.md`, `.env`, `.claude/`, `.mcp.json`, `pedidos/migrations/`, `requirements.txt`, respaldos, PythonAnywhere. Carpetas que quedan **vacías** y que no borré (eliminar exige consulta): `pedidos/static/pedidos/css`, `…/js`, `…/img` y `pedidos/templates/pedidos/errors`.

## Verificación

### Línea base (paso 2, estructura vieja) [consola]

- `python manage.py test pedidos` → **1.173 pruebas, `OK`, 2 omitidas** (967 s).
- `check` → sin problemas; `makemigrations --check --dry-run` → `No changes detected`.
- `check --deploy` con `DEBUG=False`, `SEGURIDAD_PRODUCCION=True` y una clave generada (la clave nunca se imprimió ni se guardó) → solo `W005` y `W021`. Sin `SEGURIDAD_PRODUCCION=True` salen además `W004`, `W008`, `W012` y `W016`: es lo esperado según `despliegue.md`, sección 2.
- `findstatic pedidos/css/index.css pedidos/js/index.js pedidos/img/favicon.svg` → los tres en `pedidos/static/pedidos/`.

### Pruebas primero (pasos 4 y 5) [consola]

Antes de mover nada, en rojo por la razón correcta: `test_errores.py` ×3 y `test_fronteras_transaccionales.py` ×1 (la plantilla usada era `pedidos/errors/…`, no `404.html`/`500.html`); `test_configuracion.py` (`DIRS` era `[]`); `test_bloqueo_envio.py` y `test_fechas.py` (`FileNotFoundError` en la ruta nueva). Guardias: G3 y G4 en rojo; G1 y G2 (extends) en verde; la prueba del **origen** de las plantillas globales (aparte de G2: no puede pasar antes de mover, porque `templates/` aún no tenía `base.html`, `404.html` ni `500.html`) en rojo. Un ajuste posterior: el test de `STATIC_ROOT` exige que `STATICFILES_DIRS` no esté vacía (pasaba en vacío con la lista vacía).

### Mover (pasos 6 a 12) [consola]

- `git grep` tras editar: **0** `extends 'pedidos/base.html'` y **30** `extends 'base.html'` (28 de `pedidos/templates/pedidos/` más `404.html` y `500.html`).
- `git status --short`: **7 renombres** (`R`; los cuatro de plantillas con `M` por la edición), más las modificaciones y el archivo nuevo de pruebas.
- Porcentajes de similitud (`git diff HEAD -M --summary`, que incluye las ediciones): `index.css` **100 %**, `index.js` **100 %**, `favicon.svg` **100 %**, `base.html` **99 %**, `404.html` **97 %**, `500.html` **97 %**, `login.html` **97 %**. `git diff --cached -M --summary` muestra 100 % los siete porque en el índice solo están los renombres; las ediciones quedan sin añadir (las añade el desarrollador, archivo por archivo).
- Aviso de Git: varias plantillas y pruebas dan «LF will be replaced by CRLF» (`core.autocrlf`); no cambié ningún fin de línea a propósito.

### Suite completa (paso 13) [consola]

`python manage.py test pedidos` → **1.184 pruebas, `OK`, 2 omitidas** (933 s). Son 1.173 + 11 guardias nuevas; **ninguna otra cambió de resultado**.

### Mutaciones (paso 14) [consola]; cada una en rojo y deshecha con la herramienta de edición

| Mutación | Qué se vio en rojo |
| :------- | :----------------- |
| M1 · `{% static 'css/index.css' %}` → `'css/index.cs'` en `base.html` | G1: «`css/index.cs` no existe en ninguna carpeta fuente de estáticos» |
| M2 · `{% extends 'bse.html' %}` en `pago_list.html` | G2: «`bse.html` no se puede cargar (`TemplateDoesNotExist`)» |
| M3 · sin `STATICFILES_DIRS` en `settings.py` | G1 (6 subpruebas, una por `{% static %}`), G3 (2 pruebas) y la de `test_configuracion` |
| M4 · un **archivo** `pedidos/static/prueba_m4.txt` (borrado después, era mío) | G4: «los estáticos viven en `static/` (raíz)» |

Al terminar: el módulo de guardias y `test_configuracion` en verde (15 pruebas).

### Revisiones de Django (paso 15) [consola]

`check` sin problemas; `check --deploy` (con las tres condiciones de arriba) solo `W005` y `W021`; `makemigrations --check --dry-run` → `No changes detected`; `findstatic css/index.css js/index.js img/favicon.svg` → los tres en `static/`; `findstatic pedidos/css/index.css` → «No matching file found»; `collectstatic --noinput --dry-run` → 133 archivos (130 del admin y los 3 propios, ninguno de `pedidos/static/`). La carpeta `staticfiles/` no existe en esta copia, así que la cifra de 133 no sirve para predecir lo que dirá el servidor (ahí se espera `3 static files copied`, [inferido]).

### Revisión de pantallas con Playwright MCP (pasos 3 y 16) [captura]

- **Quién y dónde:** el agente, con Playwright MCP contra `http://127.0.0.1:8001` y la base inventada `manzagrafica_e2e` (ya sembrada con la siembra de la 08-01; no se volvió a sembrar), entrando por `/accounts/login/?next=/pedidos/lista/` con `E2E_USUARIO` y `E2E_CLAVE` (la clave no se leyó ni se pegó). Capturas y listas solo dentro de `.playwright-mcp/`; no se copia nada de esa carpeta aquí.
- **Pantallas (D7 A):** acceso (sin sesión), detalle de un pedido, listado de pedidos, Trabajo Semanal y «Nuevo pedido»; a 360 × 800 y 1280 × 800, en claro y oscuro (emulación + recarga): **20 revisiones antes y 20 después**.
- **Qué se midió en cada una:** lista de peticiones (`browser_network_requests`, `static: true`, guardada en `.playwright-mcp/antes-*.txt` y `despues-*.txt`), `scrollHeight` del documento y el **mayor `scrollHeight` entre todos los elementos**, número de elementos, hojas de estilo, recursos y la clase `dark`. **Hallazgo de método:** el `scrollHeight` del documento vale siempre el alto de la ventana (800) porque la aplicación scrollea dentro de un contenedor, así que **no detecta un CSS caído**; por eso se agregaron las otras métricas. Las cuatro del acceso se repitieron con la métrica nueva antes de mover.
- **Resultado:** las 20 coinciden. Las 40 listas tienen el mismo número de líneas (12 el acceso y 17 las demás); **ninguna** dirección `/static/pedidos/` en las 20 de «después»; `/static/css/index.css`, `/static/js/index.js` y `/static/img/favicon.svg` con 200 en las 20 (60 de 60); en cada lista, una sola respuesta no 200 (la redirección 302 de `cdn.tailwindcss.com`, igual que antes). Mismo mayor `scrollHeight`, mismos elementos y mismas hojas de estilo; la clase `dark` según el modo.

| Pantalla | Mayor `scrollHeight` 360 / 1280 | Elementos | Hojas | Recursos |
| :------- | :------------------------------ | :-------- | :---- | :------- |
| Acceso | 800 / 800 | 56 | 5 | 7 |
| Detalle de pedido | 3.006 / 1.209 | 285 | 7 | 12 |
| Listado de pedidos | 2.144 / 1.349 | 390 | 7 | 12 |
| Trabajo Semanal | 6.064 / 3.600 | 571 | 8 | 12 |
| Nuevo pedido | 1.120 / 800 | 1.513 | 7 | 12 |

(Idénticos antes y después, en claro y oscuro.)

- **Consola:** 0 errores propios. Por pantalla, los avisos son los mismos que antes (el de Tailwind CDN y el de «No se encontraron botones de acordeón», que ahora cita `/static/js/index.js:750`). **Una diferencia que no expliqué:** `browser_console_messages` con `all` y nivel `warning` devolvió 7 avisos en la sesión «antes» (4 de acordeón y 3 de Tailwind, de solo cuatro cargas del acceso) y 3 en la de «después» (solo Tailwind, aunque esa sesión también cargó el acceso y las demás); informó 200 y 186 mensajes en total. Causa no determinada (podría ser un tope del búfer de la herramienta [inferido, no comprobado]). **Lo que sí se comprobó:** los registros por carga (`console-*.log`) del acceso (1280 claro) y de «Nuevo pedido» (1280) son iguales antes y después, salvo la URL de `index.js`; el resumen agregado no se usó como prueba.
- **La 404 y la 500 propias no se ven en el 8001:** al abrir `/ruta-que-no-existe/` con sesión, el 8001 respondió la página técnica de Django («Page not found at /ruta-que-no-existe/»), es decir, corre con `DEBUG` activo. Las cubre la suite (`assertTemplateUsed('404.html')` y `'500.html'`) y, la 404, P5 de la evidencia. **Esa carga dejó un error de consola (el propio 404 del recurso), ajeno a la aplicación.**
- **Sin capturas de imagen ni comparación visual a ojo:** la comparación es numérica. La revisión visual de los datos reales la hace el desarrollador.
- **Servidor 8001 apagado** (`curl` → `000`, comprobado después de la línea base y después de la revisión) y **navegador cerrado**. El servidor se levantó dos veces (antes y después de mover); la segunda coincidió con la suite en curso, que usa otra base.

## Migraciones

Ninguna. `makemigrations --check --dry-run` → `No changes detected` antes y después; no se creó, editó ni aplicó ninguna migración.

## Criterios de aceptación

- [x] Aprobación de inicio y consulta previa; D5 a D7 resueltas [dicho].
- [x] `static/` con los tres archivos (`git mv`, renombre detectado); `pedidos/static/` sin archivos; ningún `{% static 'pedidos/…' %}` (G1 y `git grep`).
- [x] `templates/` con las cuatro plantillas; `pedidos/templates/pedidos/errors/` sin archivos; 0 `extends 'pedidos/base.html'` y 30 `extends 'base.html'`.
- [x] `settings.py`: `DIRS` y `STATICFILES_DIRS`; `STATIC_ROOT` sin cambio.
- [x] `errores.py` renderiza `404.html` y `500.html`.
- [x] Las siete pruebas de E5 en rojo y luego en verde; G3 y G4 en rojo; M1 a M4 en rojo y deshechas; suite de 1.184 pruebas `OK` (2 omitidas).
- [x] `check`, `check --deploy` (solo `W005` y `W021`) y `makemigrations --check --dry-run` sin cambios; ninguna migración.
- [x] Pantallas de D7 a 360 × 800 y 1280 × 800 en claro y oscuro; servidor apagado y navegador cerrado.
- [x] `despliegue.md` 3.5 y 3.25; textos propuestos entregados abajo **sin editar** `AGENTS.md`, `DESIGN.md` ni `README.md`.
- [x] `evidencia-08-02.md` con P1 a P6; bitácora y registro al día; `En revisión`; commit de una línea de 200 caracteres o menos.
- [ ] **Del desarrollador, tras el despliegue (día 0):** P1 a P6 respondidas y conformes; un solo `Starting uWSGI`; cero `TemplateDoesNotExist`. **Pendiente.**

## Decisiones tomadas

- **D5 a D7** [dicho, 2026-12-18]: etiqueta `v8.1-estaticos-plantillas`; la carpeta huérfana se borra a mano tras el día 0; las cinco pantallas de la 08-01.
- **Dos desvíos de lo redactado, por mí:** (1) el origen de las plantillas globales va como prueba aparte de G2, porque no puede pasar antes de mover; (2) G1 y G2 fallan **en voz alta** (no en silencio) si aparece un `{% static %}` o un `{% extends %}` con variable, porque no podrían resolverlo.
- **No hace falta RDA** (S5); la estructura la fija la definición de la épica.
- No se agregó `.gitkeep` ni `icons/` ni `fonts/` (S1).

## Textos propuestos para los documentos protegidos (no los edité)

Los edita el desarrollador, en el mismo commit que la ejecución. Cada texto vale tal como está en la iteración; aquí van con su línea exacta, comprobada hoy contra el árbol.

### `AGENTS.md`, línea 47 (sección 4, «Stack y versiones»)

- **Texto actual:** `- **Interfaz:** plantillas en `pedidos/templates/`, estilos con Tailwind CSS, JavaScript propio en `pedidos/static/pedidos/js/index.js`, jQuery, Select2, Summernote y SweetAlert2.`
- **Texto propuesto:** `- **Interfaz:** plantillas globales (la base, las páginas de error y el acceso) en `templates/` y las de cada pantalla en `pedidos/templates/pedidos/`; estáticos propios en `static/` (`static/css/index.css`, `static/js/index.js`); estilos con Tailwind CSS, jQuery, Select2, Summernote y SweetAlert2.`
- **Por qué:** `pedidos/static/pedidos/js/index.js` ya no existe. **Si no se cambia:** un agente buscará `index.js` donde no está o creará un estático en la carpeta equivocada (G4 lo detecta, pero tarde).

### `AGENTS.md`, línea 178 (sección 8, regla 17)

- **Texto actual:** `17. **Interfaz.** Las plantillas extienden `pedidos/base.html` y siguen `DESIGN.md`. No se agregan recursos nuevos desde CDN. Texto y controles cumplen contraste WCAG 2.2 AA y tienen foco visible.`
- **Texto propuesto:** `17. **Interfaz.** Las plantillas extienden `base.html` (en `templates/`) y siguen `DESIGN.md`. No se agregan recursos nuevos desde CDN. Texto y controles cumplen contraste WCAG 2.2 AA y tienen foco visible.`
- **Por qué:** el nombre `pedidos/base.html` ya no existe. **Si no se cambia:** una plantilla nueva con `{% extends 'pedidos/base.html' %}` daría `TemplateDoesNotExist` (G2 lo detecta en la suite, pero la regla escrita seguiría mandando mal).

### `DESIGN.md`, línea 3

- **Texto actual:** `…sus valores salen de la configuración de Tailwind, de la hoja `pedidos/static/pedidos/css/index.css` y de las plantillas.…`
- **Texto propuesto:** `…sus valores salen de la configuración de Tailwind, de la hoja `static/css/index.css` y de las plantillas.…`
- **Por qué:** la ruta citada ya no existe. **Si no se cambia:** la «fuente de verdad del diseño» apunta a un archivo inexistente.

### `README.md`, líneas 55 a 58 (sección 4, «Organización del repositorio»)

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

- **Por qué:** `pedidos/static/` desaparece y `pedidos/templates/` ya no tiene las páginas de error. **Si no se cambia:** el árbol del `README` describe un repositorio que ya no existe. (La 08-04 volverá a tocar estas líneas al ordenar las otras 28 plantillas por dominio.)

`_planificacion/README.md` no necesita ningún cambio.

## Pendientes y riesgos

- **Del desarrollador:** editar `AGENTS.md`, `DESIGN.md` y `README.md` en el mismo commit; borrar a mano las cuatro carpetas vacías de la copia local (`pedidos/static/pedidos/css`, `…/js`, `…/img` y `pedidos/templates/pedidos/errors`; no viajan en Git); commit por archivo, etiqueta `v8.1-estaticos-plantillas`, despliegue con `despliegue.md` 3.25 y las respuestas P1 a P6 en la evidencia; borrar `staticfiles/pedidos` en el servidor **después** del día 0 (D6 B).
- **No verificado (producción):** el mapeo de la pestaña **Web**, el contenido de `staticfiles/`, que `collectstatic` copie 3 archivos y que PythonAnywhere sirva las direcciones nuevas. La 404 y la 500 propias, en pantalla, tampoco (solo la suite).
- **Aviso para la 08-09:** las direcciones de los archivos propios cambian (`/static/css/…` en vez de `/static/pedidos/css/…`); el número de peticiones no. `test_script_resumir_medicion.py` sigue usando la dirección vieja solo como dato de ejemplo.
- **Aviso para la 08-03:** la guardia de `{% include %}` no existe; esa iteración la agrega con una línea (G1 y G2 solo cubren `{% static %}` y `{% extends %}` literales).
- **Aviso para la 08-04:** `test_mutaciones_post.py:21` y todos los `assertTemplateUsed('pedidos/…')` nombran las 28 plantillas que no se movieron; esa iteración los cambia.
- **Propuestas fuera de alcance:** ninguna nueva.

## Commit sugerido

`Épica 8 - Iteración 08-02: mueve estáticos a static/ y plantillas globales a templates/ con git mv, corrige 30 extends y 6 static, y agrega guardias que los resuelven` (169 caracteres)
