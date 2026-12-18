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
- **Respuesta:**

### 4. P4 · Después del Reload, en una ventana privada del navegador

- **Para qué:** que PythonAnywhere sirva las direcciones nuevas y el mapeo sirva todo `staticfiles/`.
- **Cómo obtenerlo:** abre estas direcciones y anota el código de respuesta de cada una (pestaña Red de F12 o el propio navegador):
  - `https://manzagrafica.pythonanywhere.com/static/css/index.css`, `…/static/js/index.js` y `…/static/img/favicon.svg` → **200**.
  - `…/static/admin/css/base.css` → **200** (confirma que el mapeo sirve todo `staticfiles/`).
  - `…/static/pedidos/css/index.css` → **200** mientras exista la carpeta huérfana (**404** si ya la borraste: es lo esperado con D6-B).
- **Respuesta:**

### 5. P5 · Las pantallas

- **Para qué:** ver con los ojos lo que el 8001 no puede mostrar (la 404 propia) y confirmar que nada perdió sus estilos.
- **Cómo obtenerlo:** el acceso (`/accounts/login/`) con estilos; el listado de pedidos y «Nuevo pedido» con estilos y botones que responden; el admin con estilos; y una dirección que no existe (`/ruta-que-no-existe/`) con sesión iniciada: debe mostrar la página 404 de la aplicación con su navegación. **Sin datos de clientes** en lo que pegues.
- **Respuesta:**

### 6. P6 · Registros

- **Para qué:** cero `TemplateDoesNotExist` y ningún error nuevo.
- **Cómo obtenerlo:** desde el último `Starting uWSGI` (`despliegue.md`, 3.12 B, paso 6.3, o el conteo de 3.24): número de `TemplateDoesNotExist` (**0** esperado) y de `nivel=ERROR` antes y después.
- **Respuesta:**

## Lo que no se pudo verificar

- **Todo lo de PythonAnywhere:** el mapeo actual (P1), el contenido de `staticfiles/` (P2), que `collectstatic` copie 3 archivos (P3), que el servidor responda las direcciones nuevas (P4) y las pantallas con sus estilos (P5).
- **La página 404 y la 500 propias, en el servidor de pruebas del 8001:** con `DEBUG` activo Django muestra su página técnica (comprobado el 2026-12-18: título «Page not found at /ruta-que-no-existe/»). Las cubre la suite (`assertTemplateUsed` de `404.html` y `500.html`) y, la 404, P5. La 500 no se provoca en producción.
- **Si el servidor responde una cabecera de caché larga a los estáticos:** no consta en ningún documento. No afecta a esta iteración porque las direcciones son nuevas.
