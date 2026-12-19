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
- **Respuesta:** (2026-12-18, consola de PythonAnywhere; checkout hecho con la consola del servidor en `/home/<usuario>/<proyecto>`)
  1. `git describe --tags` → `v8.2-parciales-plantilla`; `git status --short` → vacío; `git diff --stat v8.1-estaticos-plantillas v8.2-parciales-plantilla -- static pedidos/static` → **sin salida**: el paso 3.5 (estáticos) se salta [consola].
  2. `get_template` de las 11 plantillas (4 globales y los 7 parciales) → `plantillas OK` [consola].
  3. `ls "$PROYECTO/templates/partials"` **no se ejecutó**: los siete archivos quedan cubiertos por el punto 2, porque cada parcial se cargó por su nombre y no dio `TemplateDoesNotExist` [derivado].
  4. `makemigrations --check --dry-run` → `No changes detected`; `migrate --plan` → `No planned migration operations` (solo el aviso `mysql.W002`, conocido); `check --deploy` → solo `W005` y `W021` [consola].
  5. Antes del checkout, la línea base fue `nivel=ERROR` = 7 y `TemplateDoesNotExist` = 0 en `/var/log/<sitio>.server.log` [consola]. Los dos primeros `grep -c` sobre `server.log` sin ruta fallaron («No such file or directory») porque el archivo no está en la carpeta del proyecto: error del comando entregado, ya corregido con la ruta completa; no tiene relación con el código.

### 2. P2 · El arranque

- **Para qué:** que el Reload fue limpio y que los parciales no encarecen el arranque.
- **Cómo obtenerlo:** la hora del único `Starting uWSGI` (hora de Chile), `aplicacion_lista` y `ready_in` (`arranque-en-frio.md`, sección 5). Referencia: **0,49 s** y 1 s en la `v8.1` (una sola muestra); rango conocido 0,28 a 0,69 s. Las plantillas se leen al dibujar la primera página, no al arrancar [inferido].
- **Respuesta:** (2026-12-19, hora de Chile)
  - Un único `Starting uWSGI` desde la línea base: **2026-12-19 08:41:09** [consola].
  - `aplicacion_lista` = **0,62 s** y `ready_in` = **2 s** [consola]. Está dentro del rango conocido (0,28 a 0,69 s), en su parte alta, frente a la referencia de 0,49 s de la `v8.1` [derivado]. Es **una sola muestra** y no se atribuye al cambio: las plantillas se leen al dibujar la primera página, no al arrancar [inferido].
  - **Desfase declarado:** el checkout se hizo el 2026-12-18 por la tarde y el Reload el 2026-12-19 por la mañana, unas 13 horas después. Entre ambos la aplicación siguió sirviendo con el código ya cargado en memoria; los registros no muestran errores en ese tramo (P5) [consola].

### 3. P3 · Las pantallas, en una ventana privada y sin escribir nada

- **Para qué:** ver lo que las pruebas no ven: que el menú, la paginación y los demás parciales se muestran bien con datos reales.
- **Cómo obtenerlo:** anota cuáles viste y cuáles no:
  1. El acceso (`/accounts/login/`) con estilos y los dos modos.
  2. El listado de pedidos: menú a la izquierda, el grupo «Pedidos» abierto y «Listado Pedidos» marcado.
  3. La página 2 de un listado con datos (pedidos, clientes o productos), con y sin una búsqueda.
  4. La página de eliminar de un cliente o un producto **solo mirada; no la envíes**.
  5. Una dirección que no existe con la sesión iniciada: la 404 con su menú y estilos.
  6. **Al final:** «Cerrar Sesión» (debe llevar al acceso y **no** dar un error `403`) y volver a entrar.
- **Respuesta:** (2026-12-19) Lo dice el desarrollador [dicho]: hizo las seis comprobaciones y **todas salieron sin errores visuales ni errores 500**.
  1. Acceso (`/accounts/login/`) con estilos: conforme.
  2. Listado de pedidos con el menú a la izquierda, «Pedidos» abierto y «Listado Pedidos» marcado: conforme.
  3. Página 2 de un listado, con y sin búsqueda: conforme (conserva la búsqueda y el estado).
  4. Página de eliminar solo mirada, sin enviarla: conforme.
  5. Dirección inexistente con la sesión iniciada: 404 propia con su menú y estilos, conforme.
  6. «Cerrar Sesión» y volver a entrar: **sin 403**, conforme. Con esto el `{% csrf_token %}` del formulario de cierre de sesión dentro del parcial del menú funciona en producción.
  - No se anotó cuál listado se usó en el punto 3 ni si se miraron los dos modos en el punto 1 [dicho]. No hay capturas.

### 4. P4 · Un listado vacío

- **Para qué:** el parcial de «no hay nada» con datos reales.
- **Cómo obtenerlo:** busca en el listado de pedidos un texto que no exista; debe verse el ícono y «No se encontraron pedidos. Intenta con otra búsqueda o crea uno nuevo.».
- **Respuesta:** (2026-12-19) Lo dice el desarrollador [dicho]: buscó «xxxxxx» en el listado de pedidos y vio el ícono y el texto «No se encontraron pedidos. Intenta con otra búsqueda o crea uno nuevo.»: **conforme**, con datos reales. No hay captura. ~~**No se verificó en producción.** Esta búsqueda sin resultados no se hizo en el día 0. En local lo cubren la prueba del parcial de estado vacío y la revisión con Playwright (40 pares, sin diferencias) [consola, de la bitácora]. Queda como no verificado con datos reales.~~ *(Texto anterior, escrito al entregar la ejecución, cuando la búsqueda aún no se había hecho.)*

### 5. P5 · Registros

- **Para qué:** cero `TemplateDoesNotExist` y ningún error nuevo.
- **Cómo obtenerlo:** desde el último `Starting uWSGI` (`despliegue.md`, 3.12 B, paso 6.3, o el conteo de 3.25): número de `TemplateDoesNotExist` (**0** esperado), de `Traceback` y de `nivel=ERROR` antes y después. Referencia de la `v8.1`: 7 y 7 en `server.log`.
- **Respuesta:** (2026-12-19, tras usar las pantallas de P3; hora del único arranque: 08:41:09, Chile) [consola]
  - `TemplateDoesNotExist`: **0** antes y **0** después.
  - `Traceback`, `OperationalError`, `IntegrityError`, «gone away» y `TemplateDoesNotExist` desde el último `Starting uWSGI` (el `awk` de 3.12 B, paso 6.3): **0 coincidencias**.
  - `nivel=ERROR` en `server.log`: **7** antes y **7** después (igual que la `v8.1`).
  - `error.log` (UTC): sin entradas nuevas desde el Reload; lo último es la mantención diaria del 2026-12-18 y el `OSError: write error` del 2026-12-15, ya conocido.

### 6. P6 · El celular (opcional)

- **Para qué:** confirmar con datos reales un defecto que esta iteración **conserva a propósito**: en el listado de pedidos y en el de cotizaciones, los controles de página **no se ven bajo 640 px** (medido en el servidor de pruebas a 360 px: 2 enlaces y 0 visibles).
- **Cómo obtenerlo:** abre el listado de pedidos en el celular (o a 360 px) y anota si ves los controles de página. No es un criterio de esta iteración.
- **Respuesta:** **No se hizo** (es opcional y no es criterio de esta iteración). El defecto de los controles de página bajo 640 px sigue sin confirmarse con datos reales; queda como propuesta del registro.

## Lo que no se pudo verificar

- ~~**Todo lo de PythonAnywhere:** que los parciales se carguen, que el cierre de sesión funcione con el parcial del menú, que las pantallas se vean bien con datos reales y el costo de dibujar la primera página en frío.~~ **(Resuelto el 2026-12-19, salvo el último punto.)** Los parciales se cargaron (P1: `plantillas OK`) [consola]; el cierre de sesión no dio 403 (P3, punto 6) [dicho]; las pantallas del listado, la página 2, la de eliminar, la 404 y el listado vacío se vieron bien con datos reales (P3 y P4) [dicho]. **Sigue sin conocerse** el costo de dibujar la primera página en frío: solo hay `aplicacion_lista` (0,62 s, una muestra), que no mide el dibujo de una página.
- ~~**La 404 y la 500 propias en el servidor de pruebas del 8001:** con `DEBUG` activo Django muestra su página técnica (comprobado en la 08-02). Las cubre la suite (el menú y los mensajes se dibujan en la 404 y la 500 porque extienden la base) y, la 404, P3.~~ **(La 404, resuelta en producción por P3, punto 5 [dicho].)** **La 500 propia sigue sin verse en pantalla**: no se provoca en producción y el 8001 corre con `DEBUG` activo; solo la cubre la suite, porque extiende la base.
- **Que el desarrollador abra «Nuevo pedido» y el detalle de un pedido con datos reales:** **no se vieron** (no se anotó). Son las pantallas con más piezas (el menú, los mensajes y, en «Nuevo pedido», el cotizador, que no se tocó); quedan sin verificar con datos reales; en local las cubren las 40 revisiones con Playwright (diez pantallas, entre ellas «Nuevo pedido» y el detalle de un pedido) [consola, de la bitácora].
- **P6 (el celular):** no se hizo (era opcional). El defecto de los controles de página bajo 640 px sigue **medido solo en el servidor de pruebas** (2 enlaces y 0 visibles a 360 px) y sin confirmar con datos reales; queda como propuesta del registro.
- **Cuál listado se usó en P3, punto 3, y si se miraron los dos modos en el punto 1:** no se anotó. No hay capturas.

## Conclusión

**P1 a P5 respondidas y conformes; P6, opcional, sin hacer.** Los siete parciales llegaron al servidor, el único Reload (2026-12-19, 08:41:09, Chile) dio `aplicacion_lista` 0,62 s, dentro del rango conocido pero en su parte alta (una sola muestra, no atribuida al cambio), el cierre de sesión funcionó sin 403 y los registros no muestran errores nuevos (`TemplateDoesNotExist` 0 y 0, `nivel=ERROR` 7 y 7). El criterio del día 0 de la iteración queda cumplido y la 08-03 pasa a `Terminada`.

**Tres advertencias, sin bloquear:** (1) **desfase** de unas 13 horas entre el checkout (2026-12-18, tarde) y el Reload (2026-12-19, mañana): la aplicación siguió con el código viejo en memoria y los registros no muestran errores en ese tramo; (2) el arranque es **una sola muestra** y las pantallas de P3 y P4 son lo que **dijo el desarrollador**, sin capturas ni detalle punto por punto; (3) **la 500 propia, «Nuevo pedido», el detalle de un pedido y el celular quedan sin ver con datos reales.**

**La suite sobre el código de la etiqueta** (1.224 `OK`, 2 omitidas, 2.127 s) la corrió el desarrollador en su PC [consola]; el agente no la repitió en este cierre.