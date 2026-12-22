# Evidencia 08-04 · Plantillas en carpetas semánticas

- **Fecha del pedido:** 2026-12-22
- **Pedido por:** Claude Code (Sonnet 5.6), al ejecutar la iteración 08-04
- **Criterios que dependen de esta evidencia:** el último de [los criterios de aceptación](../iteracion-08-04-plantillas-en-carpetas-semanticas.md) («Del desarrollador, tras el despliegue (día 0)»): sin P1 a P5 respondidas y conformes, la 08-04 **no pasa a `Terminada`**. P1 se pide **antes** del Reload y bloquea la decisión de recargar.

> Este archivo existe solo porque el agente no pudo obtener estos datos por su cuenta. Responde solo lo que se pide.
>
> **Reemplaza tu usuario por `<usuario>` y la carpeta del proyecto por `<proyecto>` en lo que pegues** (`/home/<usuario>/<proyecto>/…`). **No pegues datos de clientes ni nombres de usuarios de la aplicación.** Si una respuesta no es la esperada, **no recargues** (o retrocede) y avisa.

## Qué intentó el agente

| Dato | Qué intentó en local | Por qué se necesita producción |
| :--- | :------------------- | :----------------------------- |
| Que el servidor encuentre las 29 plantillas en su carpeta nueva | `get_template` de las 40 plantillas → `40 plantillas OK`; guardias G12 a G14 | El checkout real en el servidor y el Reload; el agente no entra a PythonAnywhere (`AGENTS.md`, sección 6) |
| Que cada vista pida el nombre correcto | G13 resuelve las 36 llamadas; 29 huellas del HTML idénticas antes y después, con datos inventados | Datos reales, el panel y las pantallas de base de datos con el servidor real |
| Que las pantallas se vean igual | 36 revisiones con Playwright en el 8001, antes y después | Producción: datos reales, caché y el servidor de PythonAnywhere |
| La ventana entre el checkout y el Reload | Se comprobó con un proceso de prueba al redactar la iteración | Cómo se comporta el proceso de uWSGI del servidor |
| Registros del servidor tras el despliegue | No existen en local | `server.log` y `error.log` viven en el servidor |

## Qué necesito del desarrollador

### 1. P1 · Antes del Reload

- **Para qué:** comprobar que las plantillas llegaron a sus carpetas y que `collectstatic` no es necesario.
- **Cómo obtenerlo:** tras el checkout de la etiqueta (`despliegue.md`, 3.27, B), en la consola Bash de PythonAnywhere, en la raíz del proyecto y con el entorno virtual activo. **Sigue con el Reload de inmediato.**
  1. `git describe --tags` → `v8.3-plantillas-carpetas`; `git status --short` → vacío.
  2. `git diff --stat v8.2-parciales-plantilla v8.3-plantillas-carpetas -- static pedidos/static` → **no debe mostrar nada**.
  3. ```bash
     python manage.py shell -c "from pathlib import Path; from django.template.loader import get_template as g; n=[p.relative_to(b).as_posix() for b in (Path('templates'), Path('pedidos/templates')) for p in sorted(b.rglob('*.html'))]; [g(x) for x in n]; print(len(n), 'plantillas OK')"
     ```

     → `40 plantillas OK`.
  4. `find pedidos/templates -maxdepth 2 -name '*.html' | wc -l` → `0`.
  5. `ls pedidos/templates/pedidos` → las diez carpetas (pueden aparecer además `errors/` o `registration/`, vacías: no importan).
  6. `makemigrations --check --dry-run` → `No changes detected`; `migrate --plan` → sin operaciones; `check --deploy` → solo `W005` y `W021`.
- **Respuesta:** (2026-12-22, hora de Chile; consola Bash de PythonAnywhere, en `/home/<usuario>/<proyecto>`)
  - **Línea base, antes del checkout** (16:03:51): `git describe --tags` → `v8.2-parciales-plantilla`; `git status --short` → vacío; en `/var/log/<sitio>.server.log`, `nivel=ERROR` = **9** y `TemplateDoesNotExist` = **0** [consola]. La referencia de la `v8.2` era 7: los dos de más son `OSError: write error` del mismo día, 11:43:22 y 11:44:10, `registrador=root`, sin método, ruta ni usuario y sin líneas del código del proyecto [consola]. Es el ruido ya registrado en AUD-04-004, anterior a este despliegue.
  - **Respaldo previo (no obligatorio):** el desarrollador descargó un respaldo nuevo antes de desplegar [dicho]. `error.log` registra a las 15:53:27 la rotación que eliminó el respaldo del 05-12 [consola]; se atribuye a ese respaldo nuevo [inferido].
  - **Checkout** (16:06:36): `git describe --tags` → `v8.3-plantillas-carpetas`; `git status --short` → vacío; `git diff --stat v8.2-parciales-plantilla v8.3-plantillas-carpetas -- static pedidos/static` → **sin salida** [consola].
  - `get_template` de todas las plantillas → `40 plantillas OK`; sueltas en la raíz → `0`; `ls pedidos/templates/pedidos` → las diez carpetas, sin otras [consola].
  - `makemigrations --check --dry-run` → `No changes detected`; `migrate --plan` → `No planned migration operations` (solo el aviso `mysql.W002`, conocido); `check --deploy` → solo `W005` y `W021` [consola].

### 2. P2 · El arranque y la ventana

- **Para qué:** que el Reload fue limpio y que entre el checkout y el Reload pasaron minutos.
- **Cómo obtenerlo:** la hora del checkout, la hora del único `Starting uWSGI` (hora de Chile), la diferencia entre ambas, `aplicacion_lista` y `ready_in` (`arranque-en-frio.md`, sección 5). Referencia: 0,62 s y 2 s en la `v8.2`; 0,49 s y 1 s en la `v8.1` (una sola muestra cada una; rango conocido 0,28 a 0,69 s).
- **Respuesta:** (2026-12-22, hora de Chile)
  - Hora del checkout: **16:06:36**. Hora del único `Starting uWSGI` desde la línea base: **16:07:45** [consola].
  - Diferencia: **1 min 9 s** [derivado]. En la 08-03 fueron unas 13 horas.
  - `aplicacion_lista` = **0,41 s** y `ready_in` = **2 s** [consola]. Está dentro del rango conocido (0,28 a 0,69 s) [derivado]. Es una sola muestra y no se atribuye al cambio.

### 3. P3 · Una pantalla por carpeta, en una ventana privada y sin escribir nada

- **Para qué:** ver con datos reales que cada dominio encuentra su plantilla.
- **Cómo obtenerlo:** anota cuáles viste y cuáles no:
  1. Listado de pedidos con su menú, el detalle de un pedido y «Nuevo pedido» (solo mirarlo).
  2. Listado de clientes y la página de eliminar de uno (**sin enviarla**).
  3. Listado de productos y listado de pagos.
  4. Listado de cotizaciones, el detalle de una y su PDF.
  5. Estadísticas de pedidos o de pagos, y Trabajo Semanal.
  6. El panel `/` (corre la mantención diaria del día de Chile: es lo normal).
  7. **Al final:** «Cerrar Sesión» y volver a entrar.
- **Respuesta:** (2026-12-22) Lo dice el desarrollador [dicho]: **todo se vio bien, sin problemas ni errores**.
  1. Listado de pedidos con su menú, detalle de un pedido y «Nuevo pedido»: conforme.
  2. Listado de clientes y página de eliminar de uno, sin enviarla: conforme.
  3. Listado de productos y listado de pagos: conforme.
  4. Listado de cotizaciones, detalle de una y su PDF: conforme.
  5. Una pantalla de estadísticas y Trabajo Semanal: conforme.
  6. Panel `/`: conforme. La mantención del día ya había corrido a las 15:53, antes del despliegue [consola].
  7. «Cerrar Sesión» y volver a entrar: conforme.
  - No se anotó cuál de las dos pantallas de estadísticas se usó [dicho]. No hay capturas.

### 4. P4 · Las pantallas que casi nadie abre

- **Para qué:** son las que fallarían si alguna vista pidiera el nombre anterior.
- **Cómo obtenerlo:** **solo mirar y nunca enviar.** Como superusuario: «Estadísticas BD», «Respaldar BD» y «Restaurar BD». Además, la pantalla de convertir una cotización y la de duplicar un pedido, sin confirmar.
- **Respuesta:** (2026-12-22) [dicho]
  - «Estadísticas BD», «Respaldar BD» y «Restaurar BD», como superusuario y sin enviar nada: conformes.
  - «Convertir en Pedido» desde una cotización no aceptada y «Reabrir Pedido» desde un pedido terminado: se abrió el formulario y se volvió atrás sin confirmar; **sin errores 500**. Ambas páginas se abren con un enlace (GET), que no escribe [derivado del código].

### 5. P5 · Registros

- **Para qué:** que ninguna pantalla falló sin que se notara.
- **Cómo obtenerlo:** desde el último `Starting uWSGI`, el número de `TemplateDoesNotExist` (se espera **0**), de `Traceback` y de `nivel=ERROR`, antes y después, en `/var/log/<sitio>.server.log` (`despliegue.md`, 3.12 B, paso 6.3, o el conteo de 3.26). Referencia de la `v8.2`: `nivel=ERROR` 7 y 7.
- **Respuesta:** (2026-12-22, hora de Chile)
  - Último `Starting uWSGI`: **16:07:45**, el del Reload [consola].
  - Coincidencias de `Traceback`, `OperationalError`, `IntegrityError`, `gone away` o `TemplateDoesNotExist` desde el arranque: **0** [consola].
  - `nivel=ERROR`: **9 antes y 9 después**. `TemplateDoesNotExist`: **0 antes y 0 después** [consola].
  - Estos dos conteos se repitieron cerca de las 16:17, después de abrir las pantallas de convertir y de reabrir: 9 y 0 [consola]. El conteo de coincidencias desde el arranque no se repitió en esa segunda pasada.
  - `error.log` (en UTC): la última entrada es de las 18:53:27 UTC (15:53:27 de Chile), anterior al Reload; **sin entradas nuevas** desde entonces al momento de la consulta [consola].

## Lo que no se pudo verificar

- ~~Que el servidor encuentre las plantillas y que cada vista pida el nombre correcto con datos reales.~~ Verificado el 2026-12-22 con P1, P3 y P4 (las pantallas revisadas).
- Cuánto cuesta dibujar la primera página en frío en PythonAnywhere.