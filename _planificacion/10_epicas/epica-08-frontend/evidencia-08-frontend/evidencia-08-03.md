# Evidencia 08-03 · Parciales de plantilla

- **Fecha del pedido:** 2026-12-18
- **Pedido por:** Claude Code (Sonnet 5.5), al ejecutar la iteración 08-03
- **Criterios que dependen de esta evidencia:** el último de [los criterios de aceptación](../iteracion-08-03-parciales-de-plantilla.md) («Del desarrollador, tras el despliegue (día 0)»): sin P1 a P6 respondidas y conformes, la 08-03 **no pasa a `Terminada`**. P1 se pide **antes** del Reload y bloquea la decisión de recargar.

> Este archivo existe solo porque el agente no pudo obtener estos datos por su cuenta. Responde solo lo que se pide.
>
> **Reemplaza tu usuario por `<usuario>` y la carpeta del proyecto por `<proyecto>` en lo que pegues** (`/home/<usuario>/<proyecto>/…`). **No pegues datos de clientes ni nombres de usuarios de la aplicación.** Si una respuesta no es la esperada, **no despliegues** (o retrocede) y avisa.

## Qué intentó el agente

| Dato | Qué intentó en local | Por qué se necesita producción |
| :--- | :------------------- | :----------------------------- |
| Que cada plantilla y cada parcial se carguen en el servidor | Pruebas G5 a G11 (resuelven cada `{% include %}` y dibujan cada parcial) y `get_template` de todas en local | El checkout real en el servidor y el Reload; el agente no entra a PythonAnywhere (`AGENTS.md`, sección 6) |
| Que el paso 3.5 (estáticos) salga vacío | `git diff --stat v8.1-estaticos-plantillas HEAD -- static pedidos/static` en local: vacío; `collectstatic --noinput --dry-run`: los mismos tres archivos propios | Que `staticfiles/` del servidor siga igual que el día 0 de la `v8.1` |
| Que el cierre de sesión (un formulario `POST` dentro del parcial del menú) funcione con la protección CSRF activa | C7: `Client(enforce_csrf_checks=True)`, token leído del formulario, `POST` a `logout/` → no da 403 | El navegador real, con el servidor real y sus cookies |
| Que las pantallas se vean igual | 40 revisiones con Playwright en el 8001 (antes y después) y el HTML normalizado de 21 pantallas, idéntico salvo lo declarado | Producción: datos reales, caché y el servidor de PythonAnywhere |
| El arranque y el primer dibujo en frío | El tiempo de dibujo y las consultas en local (ver la bitácora) | `aplicacion_lista` y la primera petición del servidor; en local no se conoce cuánto cuesta |
| Registros del servidor tras el despliegue | No existen en local | `server.log` y `error.log` viven en el servidor |

## Qué necesito del desarrollador

### 1. P1 · Antes del Reload

- **Para qué:** comprobar que los siete parciales llegaron al servidor y que `collectstatic` no es necesario.
- **Cómo obtenerlo:** tras el checkout de la etiqueta (`despliegue.md`, 3.26, B, paso 2):
  1. `git diff --stat v8.1-estaticos-plantillas <etiqueta> -- static pedidos/static` → **no debe mostrar nada** (el paso 3.5 se salta).
  2. En la consola Bash de PythonAnywhere, en la raíz del proyecto y con el entorno virtual activo:

     ```bash
     python manage.py shell -c "from django.template.loader import get_template as g; [g(n) for n in ('base.html','404.html','500.html','registration/login.html','partials/_head.html','partials/_nav.html','partials/_nav_item.html','partials/_mensajes.html','partials/_paginacion.html','partials/_estado_vacio.html','partials/_confirmacion_post.html')]; print('plantillas OK')"
     ```

     → imprime `plantillas OK`.
  3. `ls "$PROYECTO/templates/partials"` → siete archivos: `_confirmacion_post.html`, `_estado_vacio.html`, `_head.html`, `_mensajes.html`, `_nav.html`, `_nav_item.html` y `_paginacion.html`.
  4. `makemigrations --check --dry-run` → `No changes detected`; `migrate --plan` → sin operaciones; `check --deploy` → solo `W005` y `W021`.
- **Respuesta:**

### 2. P2 · El arranque

- **Para qué:** que el Reload fue limpio y que los parciales no encarecen el arranque.
- **Cómo obtenerlo:** la hora del único `Starting uWSGI` (hora de Chile), `aplicacion_lista` y `ready_in` (`arranque-en-frio.md`, sección 5). Referencia: **0,49 s** y 1 s en la `v8.1` (una sola muestra); rango conocido 0,28 a 0,69 s. Las plantillas se leen al dibujar la primera página, no al arrancar [inferido].
- **Respuesta:**

### 3. P3 · Las pantallas, en una ventana privada y sin escribir nada

- **Para qué:** ver lo que las pruebas no ven: que el menú, la paginación y los demás parciales se muestran bien con datos reales.
- **Cómo obtenerlo:** anota cuáles viste y cuáles no:
  1. El acceso (`/accounts/login/`) con estilos y los dos modos.
  2. El listado de pedidos: menú a la izquierda, el grupo «Pedidos» abierto y «Listado Pedidos» marcado.
  3. La página 2 de un listado con datos (pedidos, clientes o productos), con y sin una búsqueda.
  4. La página de eliminar de un cliente o un producto **solo mirada; no la envíes**.
  5. Una dirección que no existe con la sesión iniciada: la 404 con su menú y estilos.
  6. **Al final:** «Cerrar Sesión» (debe llevar al acceso y **no** dar un error `403`) y volver a entrar.
- **Respuesta:**

### 4. P4 · Un listado vacío

- **Para qué:** el parcial de «no hay nada» con datos reales.
- **Cómo obtenerlo:** busca en el listado de pedidos un texto que no exista; debe verse el ícono y «No se encontraron pedidos. Intenta con otra búsqueda o crea uno nuevo.».
- **Respuesta:**

### 5. P5 · Registros

- **Para qué:** cero `TemplateDoesNotExist` y ningún error nuevo.
- **Cómo obtenerlo:** desde el último `Starting uWSGI` (`despliegue.md`, 3.12 B, paso 6.3, o el conteo de 3.25): número de `TemplateDoesNotExist` (**0** esperado), de `Traceback` y de `nivel=ERROR` antes y después. Referencia de la `v8.1`: 7 y 7 en `server.log`.
- **Respuesta:**

### 6. P6 · El celular (opcional)

- **Para qué:** confirmar con datos reales un defecto que esta iteración **conserva a propósito**: en el listado de pedidos y en el de cotizaciones, los controles de página **no se ven bajo 640 px** (medido en el servidor de pruebas a 360 px: 2 enlaces y 0 visibles).
- **Cómo obtenerlo:** abre el listado de pedidos en el celular (o a 360 px) y anota si ves los controles de página. No es un criterio de esta iteración.
- **Respuesta:**

## Lo que no se pudo verificar

- **Todo lo de PythonAnywhere:** que los parciales se carguen, que el cierre de sesión funcione con el parcial del menú, que las pantallas se vean bien con datos reales y el costo de dibujar la primera página en frío.
- **La 404 y la 500 propias en el servidor de pruebas del 8001:** con `DEBUG` activo Django muestra su página técnica (comprobado en la 08-02). Las cubre la suite (el menú y los mensajes se dibujan en la 404 y la 500 porque extienden la base) y, la 404, P3.
- **Que el desarrollador abra «Nuevo pedido» y el detalle de un pedido con datos reales:** no se pide, pero son las pantallas con más piezas; si las ves, anótalo.
