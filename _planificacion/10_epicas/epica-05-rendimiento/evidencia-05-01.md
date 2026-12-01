# Evidencia 05-01 · Arranque en frío: medido y documentado

- **Fecha del pedido:** 2026-12-01
- **Pedido por:** Claude Code (Opus 5.5)
- **Criterios que dependen de esta evidencia:** 5 (día 0: un `Starting uWSGI` y una `aplicacion_lista` con su cifra, sin errores nuevos). El 8 se cierra con lo que respondas aquí.
- **Despliegue:** etiqueta propuesta `v5.1-arranque-medido` (`PENDIENTE_DESARROLLADOR`: la eliges tú). Partida y retroceso: `v14.4-fecha-entrega`. **Sin migraciones, sin `pip` y sin `collectstatic`.**

> Este archivo existe solo porque el agente no pudo obtener estos datos por su cuenta. Responde solo lo que se pide. **No pegues líneas completas del registro:** solo horas, cifras y conteos (AUD-04-003).

## Qué intentó el agente

| Dato | Qué intentó en local | Por qué se necesita producción |
| :--- | :------------------- | :----------------------------- |
| Que la línea `aplicacion_lista` aparezca una vez por arranque del worker | Prueba automatizada (`LineaAplicacionListaTests`) y medición en 10 procesos nuevos: una línea por proceso | Solo el `server.log` del servidor muestra el arranque real del worker de uWSGI |
| La cifra de carga en el servidor | Cifra local (bitácora 05-01) | El disco, la CPU y Python del servidor son otros; el agente no accede a PythonAnywhere |
| El comando de lectura sobre el `server.log` real | Se probó contra un `server.log` armado con el formato real que entregaste [consola]: banner `Starting uWSGI` con hora UTC entre corchetes, `ready in N seconds on interpreter … pid: …`, líneas de la aplicación con emoji, IP inventada, archivo rotado y comprimido. 6 arranques bien unidos y 0 fugas de IP o `pid` | El archivo real solo existe en el servidor |
| Errores nuevos tras el Reload | Suite, `check` y `makemigrations` en verde | Solo se ven en `server.log` y `error.log` |

## Qué necesito del desarrollador

### A. Antes, en tu PC **[PC · PowerShell 7]**

1. Con el contenedor encendido: `python manage.py test pedidos` → la cuenta de la bitácora 05-01, `OK (expected failures=3)`; `python manage.py makemigrations --check --dry-run` → `No changes detected`; `check --deploy` como en `despliegue.md`, sección 2 (solo las advertencias ya conocidas).
2. Después del commit, `git diff --stat v14.4-fecha-entrega HEAD -- . ":(exclude)_planificacion" ":(exclude)docs"` debe listar **solo** `pedidos/__init__.py`, `pedidos/apps.py` y `pedidos/tests/test_arranque.py`, **más `.claude/hooks/bloquear_lectura_env.py` si incluyes en este commit tu ajuste del hook** (lo editaste tú el 2026-12-01; no se ejecuta en el servidor, pero el checkout lo lleva). Si aparece `requirements.txt`, `PedidosApp/`, `pedidos/migrations/`, `pedidos/models.py`, plantillas o estáticos, detente.
3. **Respaldo previo:** `despliegue.md`, sección 2, punto 5, lo pide para **el primer despliegue de una fase**, y este es el primero de la fase 5. El cambio no toca datos ni esquema: la decisión es tuya. Si lo haces, con `v14.4-fecha-entrega` activo y **antes del checkout** (`respaldo.md`).
4. Etiqueta anotada y `git push` de la etiqueta (`despliegue.md`, sección 1).

### B. En PythonAnywhere **[PA · Bash]**, una sola consola

1. **Ubícate** (`despliegue.md`, 3.1): `(venv)` en el prompt, `git status --short` vacío, `git describe --tags` → `v14.4-fecha-entrega`.
2. **Hora de partida**, en la misma consola, antes del checkout:

   ```bash
   DESDE_CL="$(TZ=America/Santiago date '+%F %T')"
   echo "$DESDE_CL" | grep -qE '^[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}$' && echo "DESDE_CL válido: $DESDE_CL"
   ```

3. **Checkout** (3.2): `git fetch origin --tags`, `git checkout <etiqueta>`, `git describe --tags` → `<etiqueta>`. Nunca `git pull`.
4. **Nada más que instalar o migrar:**

   ```bash
   git diff --stat v14.4-fecha-entrega <etiqueta> -- requirements.txt pedidos/migrations pedidos/static
   python manage.py migrate --plan
   python manage.py check --deploy
   ```

   El `diff` no imprime nada; `migrate --plan` → `No planned migration operations.`; `check --deploy` → solo `W005` y `W021`. **Es esperado** que estos dos comandos impriman en la consola una línea `🔵 nivel=INFO registrador=pedidos.apps … mensaje="aplicacion_lista segundos=…"`: `ready()` corre en cada orden de `manage.py`. Esa línea es del proceso de la consola, no del worker, y no va a `server.log`. Si sale otra cosa, no recargues: `git checkout v14.4-fecha-entrega`.
5. **UN solo Reload** (pestaña **Web**). Confirma con «Detectar reinicios de uWSGI» (3.6) usando el mismo `DESDE_CL`: **una** línea `Starting uWSGI`. No repitas el Reload aunque la pantalla tarde.
6. **Lectura del arranque** (comando de `docs/operacion/arranque-en-frio.md`, sección 5), con el mismo `DESDE_CL`. Esperado: **una** fila con `ready_in=Ns`, `aplicacion_lista=X.XXs`, `lista_a=+Ks` y `ready_a=+Ks`, con `aplicacion_lista` menor que `ready_in + 1`. Una cifra local de referencia [local]: `aplicacion_lista` ≈ 0,15 s y archivo WSGI ≈ 0,53 s en el equipo del desarrollador; en el servidor se espera más.
7. **Errores desde el arranque** (`despliegue.md`, 3.12 B, paso 6.3), **después** de abrir las pantallas del paso 8: `coincidencias desde el arranque: 0` y `error.log` sin entradas posteriores al arranque.
8. **Pantallas** (3.7), en ventana privada: inicio de sesión, panel, listado de pedidos y detalle de un pedido, sin 500.

### C. Respuesta

Copia este bloque y complétalo:

```text
A1 suite: ___ pruebas, OK (expected failures=_)    A2 diff: solo los 3 archivos (sí/no)
A3 respaldo previo: sí (nombre, 12 primeros del SHA-256, VÁLIDO) / no (decisión)
Etiqueta: ________   commit: ________
B1 git describe antes: ________   B2 DESDE_CL: ____-__-__ __:__:__
B3 git describe después: ________
B4 diff vacío (sí/no) | migrate --plan: ________ | check --deploy: ________
B4 cifra de aplicacion_lista en la consola (opcional): ____ s
B5 Starting uWSGI (cuántas líneas y hora): __ a las __:__:__
B6 fila de lectura: inicio __:__:__ | ready_in=__s | aplicacion_lista=____s | lista_a=+__s | ready_a=+__s
B7 coincidencias desde el arranque: __ (hora del conteo __:__) | error.log sin entradas nuevas (sí/no)
B8 pantallas sin 500 (sí/no)
```

### D. Retroceso

`retroceso.md`, **caso 1**: `git checkout v14.4-fecha-entrega`, `python manage.py check` y **un** Reload. Sin migraciones ni estáticos que deshacer. Se retrocede si el sitio no arranca, si aparece un error nuevo atribuible a `pedidos/apps.py` o si la línea se repite en cada petición.

### E. A demanda, sin bloquear el cierre (D2, RDA-021)

Cuando quieras ver un arranque **solo** (sin clic), corre el mismo comando de lectura con un `DESDE_CL` anterior y compara la hora de `Starting uWSGI` con la de la primera petición de `access.log`. No hace falta esperarlo: lo recoge la 05-06.

## Lo que no se pudo verificar

- **El comando sobre el archivo real.** El formato se tomó de tu descripción [consola] (prefijo en hora de Chile en cada línea). Si la fila sale con `ready_in=-` pero `aplicacion_lista` con cifra, avísame con **solo** el texto desde «WSGI app 0» hasta «seconds» (sin la dirección del intérprete ni el `pid`).
- **Si el archivo WSGI del servidor usa `PedidosApp/wsgi.py`.** Con D4 no importa: `ready()` corre igual, siempre que el archivo llame a `get_wsgi_application()` (o a `django.setup()`).
- **La diferencia entre `ready in` y «listo» en el registro de despliegues del 2026-11-19** (de 7 a 27 s entre `Starting` y «listo», frente a `ready in` ≤ 3 s desde el 2026-10-28) [doc frente a consola]. La columna `ready_a` del paso B6 lo aclara.
