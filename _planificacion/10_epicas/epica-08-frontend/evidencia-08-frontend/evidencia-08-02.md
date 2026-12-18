# Evidencia 08-02 · Estáticos y plantillas globales

- **Fecha del pedido:** 2026-12-18
- **Pedido por:** Claude Code (Sonnet 5.5), al ejecutar la iteración 08-02
- **Criterios que dependen de esta evidencia:** el último de [los criterios de aceptación](../iteracion-08-02-estaticos-y-plantillas-globales.md) («Del desarrollador, tras el despliegue (día 0)»): sin P1 a P6 respondidas y conformes, la 08-02 **no pasa a `Terminada`**. P1 y P2 se piden **antes** del despliegue y bloquean la decisión de desplegar.

> Este archivo existe solo porque el agente no pudo obtener estos datos por su cuenta. Responde solo lo que se pide.
>
> **Reemplaza tu usuario por `<usuario>` y la carpeta del proyecto por `<proyecto>` en lo que pegues.** No pegues datos de clientes. Si una respuesta no es la esperada, **no despliegues** y avisa.

## Qué intentó el agente

| Dato | Qué intentó en local | Por qué se necesita producción |
| :--- | :------------------- | :----------------------------- |
| Mapeo de `/static/` y `/media/` en la pestaña **Web** | Buscar en la documentación: lo último que consta es `linea-base-produccion.md:141` (2026-10-20), que solo dice «`/static/` → `staticfiles`», sin la ruta completa y sin comprobación posterior | El agente no entra a PythonAnywhere (`AGENTS.md`, sección 6). Si `/static/` no apunta a `staticfiles/`, esta iteración rompe o no se nota |
| Qué hay hoy dentro de `staticfiles/` del servidor | Nada que hacer en local: `staticfiles/` no existe en esta copia (`collectstatic --dry-run` listó 133 archivos: 130 del admin y los 3 propios) | El contenido real del servidor (carpeta `pedidos/`, `admin/`, tamaño) solo se ve desde su consola |
| Que `collectstatic` copie exactamente 3 archivos al desplegar | `collectstatic --noinput --dry-run` en local: lista los 3 archivos nuevos (`static/css/index.css`, `static/js/index.js`, `static/img/favicon.svg`) y ninguno de `pedidos/static/` | En el servidor ya existen los del admin; la cifra real solo la da la consola de PythonAnywhere |
| Que PythonAnywhere sirva las direcciones nuevas | Con `runserver` (que sirve estáticos con `DEBUG` activo) las tres direcciones nuevas responden 200 en las cinco pantallas revisadas (ver la bitácora) | En producción el servidor de PythonAnywhere responde `/static/` directo desde la carpeta mapeada, sin pasar por Django |
| Que las plantillas se carguen con los nombres nuevos en el servidor | Pruebas (`G2`) y `get_template` de las cuatro globales en local | El checkout real en el servidor y el Reload |
| Registros del servidor tras el despliegue | No existen en local | `server.log` vive en el servidor |

## Qué necesito del desarrollador

### 1. P1 · El mapeo hoy (pestaña Web, tabla «Static files»)

- **Para qué:** confirmar que `/static/` apunta a `staticfiles/` (y no a una carpeta fuente). Riesgo «el mapeo de `/static/` no apunta a `staticfiles`» de la iteración.
- **Cómo obtenerlo:** en PythonAnywhere, pestaña **Web**, sección «Static files». Copia las filas tal cual: la columna URL y la columna Directory (con `<usuario>` y `<proyecto>` en lugar de los reales).
- **Esperado:** `/static/` → `/home/<usuario>/<proyecto>/staticfiles` y `/media/` → `/home/<usuario>/<proyecto>/media`. **Si `/static/` apunta a otra carpeta** (por ejemplo a la fuente de un estático): detente. El destino debe ser siempre `staticfiles/`; apuntarlo a `static/` rompería el admin, que solo existe copiado en `staticfiles/admin/`.
- **Respuesta (2026-12-18) [captura]:** conforme con lo esperado. Tabla «Static files» de la pestaña Web, con `v7.5-deuda-tecnica-menor` desplegada:

  | URL | Directory |
  | :-- | :-------- |
  | `/static/` | `/home/<usuario>/<proyecto>/staticfiles` |
  | `/media/` | `/home/<usuario>/<proyecto>/media` |

  No hay más filas. `/static/` apunta a `staticfiles/` (el destino de `collectstatic`), no a una carpeta fuente.

### 2. P2 · Qué hay hoy en `staticfiles/` (consola, antes del checkout)

- **Para qué:** saber desde dónde parte el servidor y cuánto pesa la carpeta que `collectstatic` va a completar (decisión D6 sobre la carpeta huérfana `staticfiles/pedidos/`).
- **Cómo obtenerlo:** en la consola Bash de PythonAnywhere, en la raíz del proyecto, con `v7.5-deuda-tecnica-menor` todavía desplegada:

  ```bash
  ls "$PROYECTO/staticfiles"
  ls "$PROYECTO/staticfiles/pedidos"
  du -sh "$PROYECTO/staticfiles"
  ```

- **Esperado:** `admin` y `pedidos` (y, dentro de `pedidos`, `css img js`). Pega las tres salidas.
- **Respuesta (2026-12-18) [consola]:** conforme con lo esperado. El prompt mostraba `HEAD detached at v7.5-deuda-tecnica-menor` (la etiqueta de partida):

  ```text
  $ ls "$PROYECTO/staticfiles"
  admin  pedidos
  $ ls "$PROYECTO/staticfiles/pedidos"
  css  img  js
  $ du -sh "$PROYECTO/staticfiles"
  1.9M    /home/<usuario>/<proyecto>/staticfiles
  ```

  La carpeta huérfana `staticfiles/pedidos/` existe hoy (decisión D6-B: se borra a mano después de cerrar el día 0).

### 3. P3 · Después del `collectstatic` y antes del Reload

- **Para qué:** comprobar que los tres archivos nuevos llegaron al destino y que las plantillas cargan con los nombres nuevos **mientras la aplicación vieja sigue sirviendo**.
- **Cómo obtenerlo:** tras el checkout de la etiqueta y `python manage.py collectstatic --noinput` (paso 3.5 de `despliegue.md`):
  1. La línea final de `collectstatic` (`N static files copied…`). Esperado: `3 static files copied` [inferido: los del admin ya estaban y figuran como «unmodified»]; cualquier otra cifra se anota y se explica antes de seguir.
  2. `ls "$PROYECTO/staticfiles/css" "$PROYECTO/staticfiles/js" "$PROYECTO/staticfiles/img"` → `index.css`, `index.js` y `favicon.svg`.
  3. `test -f "$PROYECTO/staticfiles/pedidos/css/index.css" && echo huerfano-presente` → `huerfano-presente`.
  4. La línea `plantillas OK` del comando de 3.25, apartado B, paso 5.
- **Respuesta (2026-12-18) [consola]:** conforme con lo esperado. Checkout de `v8.1-estaticos-plantillas` hacia las 11:49 (hora de Chile) y, **antes del Reload**:

  1. `python manage.py collectstatic --noinput` terminó con **`3 static files copied`** y **130 unmodified** (los 3 propios nuevos y los 130 del admin que ya estaban: justo la cifra que se esperaba).
  2. En `staticfiles/` están `css/index.css`, `js/index.js` e `img/favicon.svg`.
  3. `test -f "$PROYECTO/staticfiles/pedidos/css/index.css" && echo huerfano-presente` → **`huerfano-presente`** (la carpeta huérfana seguía, como describía D6).
  4. El comando de `get_template` sobre `base.html`, `404.html`, `500.html` y `registration/login.html` imprimió **`plantillas OK`**.
  5. Las comprobaciones del paso 6 del orden de despliegue: `makemigrations --check --dry-run` → **`No changes detected`**; `migrate --plan` → **sin operaciones planificadas**, solo con la advertencia `mysql.W002`, que ya se conocía (modo estricto de MySQL, AUD-02-020 [dicho]); `check --deploy` → **solo `W005` y `W021`**.

### 4. P4 · Después del Reload, en una ventana privada del navegador

- **Para qué:** que PythonAnywhere sirva las direcciones nuevas y el mapeo sirva todo `staticfiles/`.
- **Cómo obtenerlo:** abre estas direcciones y anota el código de respuesta de cada una (pestaña Red de F12 o el propio navegador):
  - `https://manzagrafica.pythonanywhere.com/static/css/index.css`, `…/static/js/index.js` y `…/static/img/favicon.svg` → **200**.
  - `…/static/admin/css/base.css` → **200** (confirma que el mapeo sirve todo `staticfiles/`).
  - `…/static/pedidos/css/index.css` → **200** mientras exista la carpeta huérfana (**404** si ya la borraste: es lo esperado con D6-B).
- **Respuesta (2026-12-18) [dicho; la última, también [captura]]:** conforme con lo esperado. Un solo `Starting uWSGI` a las **11:54:14** (hora de Chile), con `aplicacion_lista` **0,49 s** y `ready_in` **1 s** [consola]. En una ventana privada:

  | Dirección | Código |
  | :-------- | :----- |
  | `https://manzagrafica.pythonanywhere.com/static/css/index.css` | **200** |
  | `…/static/js/index.js` | **200** |
  | `…/static/img/favicon.svg` | **200** |
  | `…/static/admin/css/base.css` | **200** (el mapeo sirve todo `staticfiles/`) |
  | `…/static/pedidos/css/index.css`, **con** la carpeta huérfana | **200** |
  | `…/static/pedidos/css/index.css`, **después de borrar** la huérfana (D6-B, ~12:16) | **404** (la página de error del servidor se vio en una captura; el código lo informó el desarrollador) |

  La comprobación de la dirección vieja confirma las dos cosas que decía D6: mientras la huérfana existió, el mapeo la siguió sirviendo; al borrarla, desapareció.

### 5. P5 · Las pantallas

- **Para qué:** ver con los ojos lo que el 8001 no puede mostrar (la 404 propia) y confirmar que nada perdió sus estilos.
- **Cómo obtenerlo:** el acceso (`/accounts/login/`) con estilos; el listado de pedidos y «Nuevo pedido» con estilos y botones que responden; el admin con estilos; y una dirección que no existe (`/ruta-que-no-existe/`) con sesión iniciada: debe mostrar la página 404 de la aplicación con su navegación. **Sin datos de clientes** en lo que pegues.
- **Respuesta (2026-12-18):** conforme con lo esperado.
  - **La 404 propia** (`/ruta-que-no-existe/`, con sesión iniciada): se mostró **con estilos y con la navegación de la aplicación** [captura]. Es lo que el servidor de pruebas (8001) no podía mostrar (con `DEBUG` activo, Django enseña su página técnica); queda así comprobado, por primera vez, que `404.html` se carga desde `templates/` en producción.
  - **El acceso, el listado de pedidos, «Nuevo pedido» y el admin:** con estilos [dicho]. No se informó el detalle punto por punto (botones, selectores ni modo oscuro): es una confirmación visual del desarrollador, sin medición.
  - Sin datos de clientes en lo informado.

### 6. P6 · Registros

- **Para qué:** cero `TemplateDoesNotExist` y ningún error nuevo.
- **Cómo obtenerlo:** desde el último `Starting uWSGI` (`despliegue.md`, 3.12 B, paso 6.3, o el conteo de 3.24): número de `TemplateDoesNotExist` (**0** esperado) y de `nivel=ERROR` antes y después.
- **Respuesta (2026-12-18) [consola]:** conforme con lo esperado. Desde el último `Starting uWSGI` (11:54:14):
  - **0 coincidencias** de `TemplateDoesNotExist`, `Traceback`, `OperationalError`, `IntegrityError` y «gone away».
  - **`nivel=ERROR` en `server.log`: 7 antes y 7 después** (la misma cifra del día 0 de la `v7.5`; ningún error nuevo).
  - **`error.log`:** sin líneas nuevas después del Reload.

**D6-B ejecutada [consola, sin error]:** hacia las 12:16 (hora de Chile), ya cerrado el día 0, el desarrollador corrió `rm -r "$PROYECTO/staticfiles/pedidos"` (solo esa carpeta). **Consecuencia que queda por escrito:** desde ahora, un retroceso a `v7.5-deuda-tecnica-menor` **exige** `python manage.py collectstatic --noinput` **antes** del Reload, porque `staticfiles/` ya no tiene la copia vieja (`despliegue.md`, 3.25, apartado C).

## Conclusión

**P1 a P6, conformes** (2026-12-18). Se cumplió lo que pedía el último criterio de la iteración: un solo `Starting uWSGI`, cero `TemplateDoesNotExist` y ningún `nivel=ERROR` nuevo. Lo que se dedujo en local queda ahora confirmado en producción: el mapeo apunta a `staticfiles/`, `collectstatic` copia exactamente 3 archivos, las tres direcciones nuevas responden 200 y la 404 propia se ve con estilos y navegación.

**Advertencias, sin bloquear:**

1. **Parte de la evidencia es del desarrollador y no la vio el agente:** P4 (los códigos) y P5 (acceso, listado, «Nuevo pedido» y admin) son [dicho]; P3 y P6, [consola]; P1, [captura]. El agente nunca tocó producción.
2. **El arranque (`aplicacion_lista` 0,49 s, `ready_in` 1 s) está dentro del rango conocido (0,28 a 0,69 s) y por debajo de los 0,68 s y 0,67 s de la `v7.4` y la `v7.5`.** Es **una sola muestra**: no explica el borde alto de las dos anteriores ni lo descarta; la fila abierta del registro sigue abierta. Esta iteración no cambia modelos, vistas ni dependencias [derivado].
3. **La 500 propia no se provoca en producción:** solo la cubren las pruebas.

## Lo que no se pudo verificar

- ~~**Todo lo de PythonAnywhere:** el mapeo actual (P1), el contenido de `staticfiles/` (P2), que `collectstatic` copie 3 archivos (P3), que el servidor responda las direcciones nuevas (P4) y las pantallas con sus estilos (P5).~~ **(2026-12-18)** Respondido con P1 a P6; los datos de producción son de la consola o de las capturas del desarrollador, no del agente.
- ~~**La página 404 y la 500 propias, en el servidor de pruebas del 8001:** con `DEBUG` activo Django muestra su página técnica (comprobado el 2026-12-18: título «Page not found at /ruta-que-no-existe/»). Las cubre la suite (`assertTemplateUsed` de `404.html` y `500.html`) y, la 404, P5. La 500 no se provoca en producción.~~ La 404 propia se vio en producción (P5); en el 8001 sigue sin verse (`DEBUG` activo, comprobado el 2026-12-18). **La 500 propia no se provoca en producción:** la cubren las pruebas (`assertTemplateUsed` de `500.html`).
- **Si el servidor responde una cabecera de caché larga a los estáticos:** no consta en ningún documento. No afecta a esta iteración porque las direcciones son nuevas.
- **No constan en lo entregado:** `git describe --tags` y el diff de la etiqueta en el servidor, ni el contador de CPU de las consolas.
