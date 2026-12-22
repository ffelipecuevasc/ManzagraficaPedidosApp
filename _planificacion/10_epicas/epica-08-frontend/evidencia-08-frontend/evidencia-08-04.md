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
- **Respuesta:**

### 2. P2 · El arranque y la ventana

- **Para qué:** que el Reload fue limpio y que entre el checkout y el Reload pasaron minutos.
- **Cómo obtenerlo:** la hora del checkout, la hora del único `Starting uWSGI` (hora de Chile), la diferencia entre ambas, `aplicacion_lista` y `ready_in` (`arranque-en-frio.md`, sección 5). Referencia: 0,62 s y 2 s en la `v8.2`; 0,49 s y 1 s en la `v8.1` (una sola muestra cada una; rango conocido 0,28 a 0,69 s).
- **Respuesta:**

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
- **Respuesta:**

### 4. P4 · Las pantallas que casi nadie abre

- **Para qué:** son las que fallarían si alguna vista pidiera el nombre anterior.
- **Cómo obtenerlo:** **solo mirar y nunca enviar.** Como superusuario: «Estadísticas BD», «Respaldar BD» y «Restaurar BD». Además, la pantalla de convertir una cotización y la de duplicar un pedido, sin confirmar.
- **Respuesta:**

### 5. P5 · Registros

- **Para qué:** que ninguna pantalla falló sin que se notara.
- **Cómo obtenerlo:** desde el último `Starting uWSGI`, el número de `TemplateDoesNotExist` (se espera **0**), de `Traceback` y de `nivel=ERROR`, antes y después, en `/var/log/<sitio>.server.log` (`despliegue.md`, 3.12 B, paso 6.3, o el conteo de 3.26). Referencia de la `v8.2`: `nivel=ERROR` 7 y 7.
- **Respuesta:**

## Lo que no se pudo verificar

- Que el servidor encuentre las plantillas y que cada vista pida el nombre correcto con datos reales.
- Cuánto cuesta dibujar la primera página en frío en PythonAnywhere.
