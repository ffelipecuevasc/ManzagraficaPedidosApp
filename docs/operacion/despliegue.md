# Procedimiento de despliegue

Cómo etiquetar una versión, comprobar que está lista y publicarla en PythonAnywhere. Si algo sale mal durante o después del despliegue, sigue `docs/operacion/retroceso.md`.

- **Creado en:** iteración 00-05 (2026-10-21).
- **Lo ejecuta:** el desarrollador. Los agentes no crean etiquetas, no hacen `push` y no tocan PythonAnywhere.
- **Un despliegue, un propósito:** cada despliegue publica una sola iteración (o una fase cerrada), nunca una mezcla.

## 0. Dónde se ejecuta cada comando

Cada bloque de comandos dice arriba en qué terminal va:

| Marca | Terminal | Cómo abrirla |
| :---- | :------- | :----------- |
| **[PC · PowerShell 7]** | PowerShell 7 (`pwsh`) en tu computador, en la raíz del repositorio, con el `.venv` activo | Terminal de PyCharm o `pwsh`; activa con `.venv\Scripts\Activate.ps1` |
| **[PA · Bash]** | Consola Bash de PythonAnywhere | Pestaña **Consoles** → **Bash** (o una consola Bash que ya tengas abierta) |
| **[PA · Panel]** | Panel web de PythonAnywhere, sin terminal | Pestañas **Web**, **Files** o **Databases** |

**Variables `PROYECTO` y `VENV`.** Los comandos del servidor usan `"$PROYECTO"` (la carpeta del proyecto, la que tiene `manage.py`) y `"$VENV"` (la carpeta del entorno virtual). Son **los mismos valores que usaste como `PROYECTO` y `VENV` con `scripts/diagnostico/linea_base.sh`** en la 00-01; si no los tienes a mano, salen de la pestaña **Web**, sección *Code* (*Source code* y *Virtualenv*). Al abrir cada consola Bash, defínelos primero:

**[PA · Bash]**

```bash
PROYECTO="/home/manzagrafica/ManzagraficaPedidosApp"
VENV="/home/manzagrafica/ManzagraficaPedidosApp/venv"
test -f "$PROYECTO/manage.py" && test -x "$VENV/bin/python" && echo "PROYECTO y VENV correctos"
```

Esperado: `PROYECTO y VENV correctos`. Si no aparece, revisa los dos valores antes de seguir. Las variables se pierden al cerrar la consola.

**Registros:** pestaña **Web**, sección *Log files*. Desde `v1.1-observabilidad` (2026-10-25) cada error queda en dos archivos:

| Archivo | Hora | Qué tiene |
| :------ | :--- | :-------- |
| `/var/log/manzagrafica.pythonanywhere.com.server.log` | **Chile** | **El archivo de diagnóstico.** Nuestra línea con emoji y `clave=valor` (nivel, registrador, método, ruta, usuario, excepción y mensaje), con la traza en la misma línea y los saltos escritos como `#012`. Emojis desde `v1.2` (01-07 reabierta): 🔴 ERROR, 🟡 WARNING, 🔵 INFO, 🔴🔴 CRITICAL, 🟢 DEBUG; en `v1.1-observabilidad` eran ❌ ⚠️ ❕ ❗❌❗ 🛠️. |
| `/var/log/manzagrafica.pythonanywhere.com.error.log` | **UTC** | Los mismos errores en el formato de PythonAnywhere (`fecha,ms: mensaje` y la traza debajo), sin método, ruta ni usuario. Se deja como está. |

**Registrador de los errores de vista (03-01, RDA-019):** desde el despliegue que lleve la 03-01 (viaja con la 03-05), un error en cualquier vista deja **una sola** línea con `registrador=django.request`, con método, ruta, usuario y traza; el nombre de la vista se lee en la traza. Las líneas con `registrador=pedidos.decorators` son de versiones anteriores, que dejaban dos líneas por error en las 17 vistas con `@transaccion_segura`.

Para leer la traza de `server.log`, recupera los saltos de línea con `sed 's/#012/\n/g'`. En `error.log`, las líneas de la traza no llevan fecha: para cortar por hora, empieza en la primera línea con fecha ≥ la buscada y deja pasar las siguientes, porque comparar texto con `substr($0,1,19)` deja pasar como «nuevas» las líneas antiguas que empiezan con letra.

La consola Bash consume tus 100 segundos diarios de CPU. Los comandos de este documento son cortos; no dejes procesos corriendo.

## 1. Convención de etiquetas

Decidida por el desarrollador el 2026-10-21 (reemplaza el formato `fase<N>-<propósito>-AAAA-MM-DD` anotado el 2026-10-20).

**Formato:** `v<fase>.<correlativo>-<propósito>`

- `<fase>`: número de la fase del plan (igual al de la épica), sin ceros a la izquierda: `0`, `1`… `7`.
- `<correlativo>`: número del despliegue dentro de esa fase. **Cada fase parte en `1`** (aprobado por el desarrollador el 2026-10-22) y sigue sin saltos: `v0.1`, `v0.2`…, `v1.1`. El `.0` queda reservado para `v0.0-inicial`.
- `<propósito>`: una o dos palabras en minúsculas, ASCII y con guiones: `higiene`, `correcciones`, `observabilidad`.
- La etiqueta es **anotada** (`git tag -a`). Su mensaje dice la iteración y la fecha del despliegue (hora de Chile): `Iteración 00-04 · desplegada el 2026-10-22`. Es la única fecha que lleva.
- Una etiqueta publicada no se mueve ni se borra. Si un despliegue se repite con cambios, lleva el correlativo siguiente.
- `v0.0-inicial`: etiqueta especial que marca el código que estaba en producción antes del primer despliegue con este procedimiento (se crea en el paso 3.1, antes de traer la versión nueva; sección 4, punto 1). Sirve como destino de retroceso.
- **Etiquetas de ensayo** (por ejemplo `ensayo-retroceso`): solo locales, empiezan con `ensayo-`, nunca se publican con `push` y se borran al terminar el ensayo.

Ejemplos: `v0.1-higiene` (00-04), `v0.2-correcciones` (00-06), `v1.1-observabilidad`.

**[PC · PowerShell 7]** Crear y publicar la etiqueta (después de hacer commit y `git push` de `main`):

```powershell
git status --short
git tag -a v0.1-higiene -m "Iteración 00-04 · desplegada el 2026-10-22"
git push origin v0.1-higiene
git tag -n
```

- `git status --short` no debe mostrar nada. Si muestra archivos, haz commit o déjalos fuera antes de etiquetar: la etiqueta marca un commit, no lo que tienes sin guardar.
- `git tag -n` debe listar la etiqueta con su mensaje.
- Si `push` responde `rejected` o `already exists`, la etiqueta ya existe en GitHub: no la fuerces. Usa el correlativo siguiente.

**Etiquetar un commit anterior a la punta.** Cuando `main` ya tiene el trabajo del despliegue siguiente (por ejemplo, la 00-07 sobre `v1.2-capturas`), la etiqueta se crea sobre el hash del último commit que pertenece a este despliegue, no sobre la punta:

```powershell
git log --oneline -n 15
git diff --stat <hash>..main -- . ":(exclude)_planificacion" ":(exclude)docs"
$hoy = Get-Date -Format "yyyy-MM-dd"
git tag -a <etiqueta> <hash> -m "Iteración XX-YY · desplegada el $hoy"
git tag -n <etiqueta>
git push origin <etiqueta>
```

- El `diff` debe listar solo los archivos ejecutables del despliegue siguiente; cualquier otro archivo significa que el hash elegido deja fuera algo de este despliegue o mete algo del siguiente: detente.
- El resto de las reglas no cambia: `git status --short` vacío y `main` igual a `origin/main` antes de etiquetar.
- El destino de retroceso del despliegue siguiente es esta etiqueta, aunque su número de fase sea mayor (por ejemplo, `v0.3-doble-envio` vuelve a `v1.2-capturas`). El destino es la etiqueta desplegada antes, no la anterior en el orden de `git tag -n`.

## 2. Lista de comprobación previa

Se completa **antes** de tocar el servidor. Cópiala en la evidencia del despliegue con el resultado de cada punto. Si un punto falla, no despliegues.

| # | Comprobación | Terminal | Resultado esperado |
| :- | :----------- | :------- | :----------------- |
| 1 | Pruebas en verde | PC | Con el contenedor encendido, `python manage.py test pedidos` termina en `OK`, o en `OK (expected failures=N)` solo si N coincide con las regresiones declaradas (etiqueta `regresion`). Cualquier `failures`, `errors` o `unexpected successes` detiene el despliegue. Procedimiento en `pruebas.md`. |
| 2 | Revisión de producción | PC | `check --deploy` con `DEBUG=False` (abajo). Cada advertencia anotada con su iteración. |
| 3 | Sin cambios de modelo sin migración | PC | `makemigrations --check --dry-run` → `No changes detected`. |
| 4 | Migraciones nuevas clasificadas | PC | Cada migración nueva con su clase según `sqlmigrate`. Ninguna de Clase 3. |
| 5 | Respaldo verificado | PC | Si el despliegue toca datos o esquema (o es el primer despliegue de una fase): volcado descargado y `verificar_respaldo.py` con código `0` (`docs/operacion/respaldo.md`). |
| 6 | Estilos compilados | PC | `python scripts/compilar_css.py` (necesita `pnpm install` una vez); luego `python manage.py test pedidos` en verde (falla si el CSS quedó desactualizado) y `git status --short` sin `static/css/tailwind.css` pendiente. |
| 7 | Etiqueta anotada creada y publicada | PC | Sección 1. `git ls-remote --tags origin <etiqueta>` devuelve una línea. |
| 8 | Pasos propios del despliegue | PA | Los que indique la evidencia de la iteración (por ejemplo, la sección 4 para la 00-04). |

**[PC · PowerShell 7]** Puntos 2 a 4:

```powershell
$env:DEBUG = "False"
python manage.py check --deploy
Remove-Item Env:DEBUG
python manage.py makemigrations --check --dry-run
python manage.py showmigrations pedidos
```

- `check --deploy` usa tu `.env` local, así que la advertencia `security.W009` (clave secreta) describe tu clave local, no la de producción.
- Advertencias medidas el 2026-10-21 (00-05): `W004` (HSTS), `W008` (redirección a HTTPS), `W009` (clave secreta), `W012` (cookie de sesión segura) y `W016` (cookie CSRF segura). Se corrigen en 04-02 y 04-03. **Desde la 04-02 (2026-11-19):** con `DEBUG=False` y `SEGURIDAD_PRODUCCION=True`, lo esperado en local es `W005` (HSTS sin `includeSubDomains`), `W021` (HSTS sin `preload`) y `W009` (hasta la 04-03); en producción, solo `W005` y `W021`. **Desde la 04-03 (`v4.5-credenciales`):** con `SEGURIDAD_PRODUCCION=True`, una clave local que no cumpla la regla de W009 ya no da la advertencia sino `ImproperlyConfigured` (medido el 2026-11-19 con el `.env` local: falla). Para revisar en local, pasa una clave generada solo a ese comando (`$env:SECRET_KEY = python -c "from django.core.management.utils import get_random_secret_key as g; print(g())"`, y después `Remove-Item Env:SECRET_KEY`): lo esperado es solo `W005` y `W021`. Las dos de HSTS son **esperadas y no se silencian**: el dominio es de PythonAnywhere (04-02, D1, decisión del 2026-11-17). Con la variable apagada, en local siguen saliendo las cinco de arriba. Si aparece una advertencia que no está en esta lista o un error (`ERRORS:`), detente y revísala antes de desplegar.
- `showmigrations`: anota las migraciones que aparecen. Para saber cuáles son nuevas, compáralas con la lista que da el servidor en el paso 5.3. Para cada migración nueva:

  ```powershell
  python manage.py sqlmigrate pedidos <numero>
  ```

  Clasifícala con la regla 1 de la sección 8 de `AGENTS.md`. Si ves `DROP COLUMN`, `RENAME`, `MODIFY` o `NOT NULL` sobre una columna existente, es Clase 3: no despliegues.

## 3. Pasos del despliegue en PythonAnywhere

Antes de empezar, ten a mano el nombre de la etiqueta que se despliega y la de destino de retroceso (la anterior).

### 3.1 Abrir la consola y ubicarse

**[PA · Bash]**

```bash
cd "$PROYECTO"
source "$VENV/bin/activate"
git status --short
git rev-parse --short HEAD
git describe --tags --always
```

- `git status --short` **no debe mostrar nada**. Si muestra archivos modificados (` M`), alguien editó código directamente en el servidor: detente, no hagas `fetch` ni `checkout`, y anota la lista. Esos cambios se pierden o bloquean el despliegue.
  - Aparecer `?? media/...` o `?? staticfiles/` es normal hasta que el servidor tenga el `.gitignore` de la 00-04.
- `git rev-parse --short HEAD`: el commit que está hoy en producción. **Anótalo**.
- `git describe`: muestra la etiqueta actual si la hay.
- **Si producción no tiene etiqueta** (solo en el primer despliegue con este procedimiento), crea ahora `v0.0-inicial` sobre ese commit, **antes de seguir con el paso 3.2**. Así el caso 1 de `retroceso.md` ya tiene a dónde volver si el despliegue falla. **[PC · PowerShell 7]**:

  ```powershell
  git tag -a v0.0-inicial <commit anotado> -m "Estado de producción antes del primer despliegue con el protocolo 00-05"
  git push origin v0.0-inicial
  git ls-remote --tags origin v0.0-inicial
  ```

  Esperado: `ls-remote` devuelve una línea. Si `git tag` responde `Not a valid object name`, ese commit no está en tu repositorio local (se hizo directo en el servidor o no se publicó): no sigas con el despliegue y revísalo.

### 3.1 bis Variables del `.env` del servidor (desde la 04-02)

**Orden obligatorio: primero `.env`, luego código, luego Reload.** Desde `v4.3-configuracion-produccion`, si el `.env` del servidor tiene `ALLOWED_HOSTS=manzagrafica.pythonanywhere.com` y **no** tiene `SEGURIDAD_PRODUCCION=True`, Django no arranca (`ImproperlyConfigured`) y el sitio cae hasta corregirlo.

**[PA · Panel o Bash]** Abre el `.env` del proyecto con el editor de PythonAnywhere (pestaña **Files**) y agrega, si faltan, estas dos líneas sin tocar las demás:

```text
SEGURIDAD_PRODUCCION=True
CSRF_TRUSTED_ORIGINS=https://manzagrafica.pythonanywhere.com
```

- `True` con mayúscula inicial; cualquier otro texto deja la variable apagada.
- El código anterior a la 04-02 ignora las dos variables: agregarlas antes del checkout no cambia nada hasta el Reload.
- Comprueba sin mostrar el resto del archivo: `grep -cE "^(SEGURIDAD_PRODUCCION=True|CSRF_TRUSTED_ORIGINS=https://manzagrafica.pythonanywhere.com)$" .env` → `2`.

**Clave secreta (desde la 04-03, condición previa del Reload).** Desde `v4.5-credenciales`, sin `SECRET_KEY`, o con `SEGURIDAD_PRODUCCION=True` y una clave de menos de 50 caracteres, de menos de 5 distintos o que empiece con `django-insecure-`, Django no arranca. Antes del checkout, con el entorno virtual activo y en la carpeta del proyecto, mide la clave **sin mostrarla**:

```bash
python -c "from dotenv import dotenv_values as d; k = d('.env').get('SECRET_KEY') or ''; print('largo', len(k), '| distintos', len(set(k)), '| django-insecure', k.startswith('django-insecure-'))"
```

- Debe dar `largo` 50 o más, `distintos` 5 o más y `django-insecure False`. Si no, **no sigas**: genera una clave nueva con `python -c "from django.core.management.utils import get_random_secret_key as g; print(g())"`, reemplázala en el `.env` y vuelve a medir. Cambiar la clave cierra las sesiones abiertas.
- El mismo comando sirve en tu equipo, en PowerShell, sobre tu `.env` local. En local solo se exige que la clave exista; la medición dice si podrías revisar `check --deploy` con la variable activa sin pasar otra clave.
- Mide el `.env`, que es de donde la lee `settings.py`. ~~Si el archivo WSGI del servidor definiera `SECRET_KEY` por su cuenta, ganaría esa: por eso, después del checkout y **antes** del Reload, corre `check --deploy` (paso 3.7)~~ **(Resuelto el 2026-12-06, dicho por el desarrollador, que vio el archivo en producción; el agente no lo verificó):** el archivo WSGI del servidor **no define `SECRET_KEY`** (ni `DATABASE_URL`: solo carga el `.env`; ver [archivo-wsgi-servidor.md](archivo-wsgi-servidor.md)), así que la clave que cuenta es la del `.env`. **El paso se mantiene igual:** después del checkout y **antes** del Reload, corre `check --deploy` (paso 3.7): si sale `ImproperlyConfigured`, el worker sigue con el código anterior y vuelves a la etiqueta previa sin caída.

### 3.2 Traer la versión etiquetada

**[PA · Bash]**

```bash
git fetch origin --tags
git checkout <etiqueta>
git describe --tags
```

- El despliegue se hace **sobre la etiqueta, no sobre la punta de `main`**: `main` puede tener trabajo sin desplegar (RDA-007).
- `git checkout <etiqueta>` dice `You are in 'detached HEAD' state`. Es lo esperado: producción queda fija en esa etiqueta.
- `git describe --tags` debe responder exactamente `<etiqueta>`.
- Si responde `error: Your local changes ... would be overwritten`, detente: hay cambios locales (paso 3.1). No uses `--force`.
- Si `fetch` falla por red, vuelve a intentarlo una vez; GitHub está en la lista blanca de PythonAnywhere.

> **Advertencia (incidente del 2026-11-03).** En la consola del servidor solo se ejecutan `git fetch origin --tags` y `git checkout <etiqueta>`. **Nunca** el checkout de una rama (`main` u otra), `git pull`, `merge`, `rebase` ni `reset`. Los comandos de la lista de comprobación (`git checkout main`, pruebas, `check --deploy`) son del PC.
>
> - **El prompt de la consola debe decir `(HEAD detached at <etiqueta>)`** antes de cada comando de Git. Si dice `main` u otra rama, detente.
> - **La rama `main` local del servidor está atrasada** (con ella, `git describe` da `v0.0-inicial`; el 2026-11-03 Git indicó 32 commits de atraso). Un `git checkout main` ahí deja en disco código viejo. Es probable que la web app siga sirviendo el que ya tiene cargado hasta el siguiente reinicio, pero eso es una inferencia, no está comprobado.
> - Si te equivocas, no hagas `git pull`: vuelve con `git checkout <etiqueta anterior>`, comprueba `git describe --tags`, `git rev-parse --short HEAD` y que `git status --short` quede vacío, y revisa en el registro de uWSGI que no hubo reinicios entre el error y la restauración (comando de 3.6).
> - Opcional: `git branch --show-current` no imprime nada con `HEAD` suelto (si la versión de Git del servidor lo admite). En el servidor solo debería haber `HEAD` suelto sobre una etiqueta; si responde el nombre de una rama, es una alarma.

### 3.3 Dependencias (solo si cambió `requirements.txt`)

**[PA · Bash]**

```bash
git diff --stat <etiqueta o commit anterior> <etiqueta> -- requirements.txt
```

- Si no muestra nada, salta este paso.
- Si muestra cambios: `pip install -r requirements.txt` y después `pip freeze | wc -l`, que debe dar el mismo número de líneas que `requirements.txt` (hoy, 21). Revisa que el disco no se acerque a la cuota (pestaña **Files**, barra de uso).

### 3.4 Migraciones

**[PA · Bash]**

```bash
python manage.py showmigrations pedidos
python manage.py migrate --plan
```

- Si `migrate --plan` responde `No planned migration operations.`, no hay migraciones: salta al paso 3.5.
- Si lista migraciones, cada una debe estar en la lista de comprobación (punto 4) con su clase y el respaldo del punto 5 debe estar verificado. Entonces:

  ```bash
  python manage.py migrate
  python manage.py showmigrations pedidos
  ```

  Todas deben quedar con `[X]`. Si `migrate` falla a medio camino, detente y sigue el caso 2 de `retroceso.md`.

### 3.5 Archivos estáticos (solo si cambiaron)

**[PA · Bash]**

```bash
git diff --stat <etiqueta o commit anterior> <etiqueta> -- static pedidos/static
```

Si muestra cambios: `python manage.py collectstatic --noinput`. Debe terminar con `N static files copied`. Si no muestra nada, salta el paso.

**Desde la `v8.4` (08-05) el orden es obligatorio: checkout, `collectstatic` y recién Reload**, siempre que cambie cualquier estático, y también la primera vez. Con `SEGURIDAD_PRODUCCION=True`, `{% static %}` busca cada archivo en el manifiesto `staticfiles/staticfiles.json` y le pone la huella de su contenido en el nombre. **Sin `collectstatic`, todas las páginas dan error 500**, incluidos el acceso y las de error. La salida debe terminar con `… static files copied …, N post-processed` y sin `Traceback`. Si corriste `collectstatic` después del Reload, haz otro Reload: el proceso ya había leído el manifiesto.

**Dónde están los estáticos (desde la 08-02, `v8.1-estaticos-plantillas`).** Los archivos fuente viven en `static/` (raíz del proyecto, en Git). `staticfiles/` es el **destino** que llena `collectstatic`, no está en Git y es la carpeta que sirve la pestaña **Web** (`/static/` → `staticfiles`). Son carpetas distintas: no copies a mano de una a otra. `pedidos/static` ya no existe, pero se deja en el comando para comparar bien contra etiquetas anteriores a la `v8.1`. Si solo cambia `static/`, este paso **no se puede saltar**: sin él, el servidor sigue sirviendo la copia vieja. Y si una plantilla cambia la ruta de un `{% static %}`, el archivo nuevo debe estar en `staticfiles/` **antes** del Reload (3.6).

### 3.6 Recargar la web app

**[PA · Panel]** Pestaña **Web** → botón verde **Reload manzagrafica.pythonanywhere.com**. Espera a que el botón vuelva a su estado normal.

Anota la hora de la recarga (hora de Chile): sirve para filtrar el registro de errores.

**Qué hora se anota (regla vigente desde el 2026-11-04).** La hora oficial de una recarga es la del **reinicio efectivo**: la línea `Starting uWSGI` de `server.log`, cuyo prefijo está en hora de Chile. No es la del reloj del desarrollador ni la de la consola de PythonAnywhere (que marca UTC: Chile + 3 h en horario de verano y + 4 h en invierno). La línea `received message 0 from emperor` marca el clic de **Reload** (orden recibida) y va unos segundos antes del reinicio: en la 00-07, 01:32:45 y 01:32:51. Con la hora del clic no se filtra el registro; se usa la del reinicio.

**Detectar reinicios de uWSGI (solo lectura, con filtro por fecha).** **[PA · Bash]**

```bash
S=/var/log/manzagrafica.pythonanywhere.com.server.log
DESDE_CL="2026-11-03 23:30:00"
echo "$DESDE_CL" | grep -qE '^[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}$' && echo "DESDE_CL válido"
for f in "$S" "$S".*; do [ -f "$f" ] && zcat -f "$f"; done \
  | awk -v d="$DESDE_CL" '/^20[0-9][0-9]-[0-9][0-9]-[0-9][0-9] [0-9:]+ \*\*\* Starting uWSGI/ && substr($0,1,19) >= d { print substr($0,1,19), "Starting uWSGI" }' \
  | sort
```

- `DESDE_CL` va en hora de Chile, sin `<` ni `>`. Cada línea impresa es un reinicio efectivo; sin líneas, no hubo reinicios desde esa hora. Solo imprime la fecha y una etiqueta fija, nunca la línea del registro.
- **No uses `zcat -f $S*` sin filtro de fecha:** el glob recorre también los archivos rotados y devuelve líneas antiguas. El filtro exige que la línea empiece con fecha, sea de arranque y sea posterior a `DESDE_CL`.
- **Probado el 2026-11-04** (consulta de solo lectura, sin modificar el servidor): con `DESDE_CL="2026-11-03 23:30:00"` imprimió solo la línea de las 00:11:49.

### 3.7 Verificar después

En el navegador, en una ventana privada:

1. `https://manzagrafica.pythonanywhere.com/` → pantalla de inicio de sesión (o el panel, si ya tienes sesión). Inicia sesión.
2. **Panel** (`/`) → carga con sus tarjetas y cifras.
3. **Listado de pedidos** (`/pedidos/lista/`) → carga la tabla.
4. **Detalle de un pedido** (abre cualquiera desde el listado) → carga los ítems y pagos.

~~No uses «Estadísticas» para verificar: cada visita agrega una fila a `pedidos_historialbd` (AUD-01-006).~~ **(Corregido el 2026-12-03, 06-01, `v6.1-fechas-locales`):** ya no hay una fila por visita, sino **una por día de Chile**. El panel y «Estadísticas» de la base escriben en `pedidos_historialbd` solo en la primera visita del día de Chile; las siguientes no escriben (RDA-009, excepción a la regla 5 de `AGENTS.md`). Si cuentas filas antes y después de verificar, cuéntalas antes de abrir el panel o «Estadísticas» y espera, como mucho, una fila más. En un servidor con una versión anterior a `v6.1-fechas-locales` rige lo antiguo (una fila por visita en las últimas horas del día).

Si cualquiera responde **400 Bad Request**, revisa `ALLOWED_HOSTS` en el `.env` del servidor (sección 4, paso 4.3). Si responde **500** o *Something went wrong*, revisa el registro de errores y sigue `retroceso.md`.

**[PA · Bash]** Registro de errores después de la recarga:

```bash
L=/var/log/manzagrafica.pythonanywhere.com.server.log
TZ=America/Santiago date "+%F %T (hora de Chile)"
grep -c "^$(TZ=America/Santiago date +%F)" $L
grep "nivel=" $L | tail -n 20 | cut -c1-200
# Traza completa de una línea: grep "ruta=/la/ruta/" $L | sed 's/#012/\n/g'
```

- `L` apunta a `server.log`, el archivo de diagnóstico (opción A del 2026-10-25), que escribe la hora de **Chile**. Si quieres mirar `error.log`, recuerda que está en **UTC** (Chile está 3 horas atrás en horario de verano).
- Filtra por `nivel=ERROR` (o `nivel=`), nunca por el emoji: «🔴🔴 nivel=CRITICAL» contiene «🔴 nivel=».
- Revisa solo las líneas con hora posterior a la recarga. Lo esperado es ninguna línea `Error`, `Traceback` ni `DisallowedHost` después de la recarga.
- Si hay errores, copia en la evidencia **solo el tipo de error y la hora**, no el texto completo: puede traer datos de clientes.

**Imágenes de referencia sin pedido (`media/referencias/`).** Desde la 03-03 (decisión del 2026-11-04), si crear o editar un pedido falla después de guardar la imagen del formulario, la base se revierte pero el archivo ya escrito en disco queda sin pedido: el sistema de archivos no participa en la transacción. Se acepta y no se borra de forma automática. Si un `nivel=ERROR` de `crear_pedido` o `editar_pedido` coincide con un formulario que traía imagen, anótalo. **No borres archivos de `media/` sin comprobar antes que ningún pedido los usa**: `duplicar_pedido` copia la ruta de la imagen, así que dos pedidos pueden compartir el mismo archivo, y `media/` no tiene copia (AUD-02-023).

### 3.8 Cierre

- Anota en la evidencia de la iteración: etiqueta desplegada, commit, lista de comprobación, resultado de las pantallas y del registro.
- Vuelve a la terminal de tu PC y deja el `.venv` y Docker como estaban.
- Desde el 2026-11-18 no hay un periodo de vigilancia ni una lectura de «día 7» después del despliegue (RDA-021): el despliegue se valida con la lectura del día 0 y se respalda con el plan de retroceso (`retroceso.md`).

### 3.9 Cuando un usuario reporta un error (desde la 03-04)

No hay código de error ni identificador (RDA-013). La página 500 y los avisos le piden al usuario **en qué pantalla estaba y a qué hora**. Con eso se busca la traza en `server.log`, que escribe la hora de **Chile**.

| Qué ve el usuario | Qué queda en `server.log` |
| :---------------- | :------------------------ |
| Página «Algo salió mal» (500) | Una línea `django.request` con método, ruta, usuario y traza |
| Aviso «No pudimos guardar el detalle de productos…» (pedido o cotización, devuelve el formulario) | Una línea `nivel=ERROR` de `pedidos.views` con la traza («Un ítem del pedido…» o «Un ítem de la cotización… no se pudo guardar»). La respuesta es 200: **no aparece como 500 en `access.log`** |
| Aviso «Este formulario venció y no se guardó…» | ~~**Por verificar en producción (03-05):** se espera una línea `nivel=INFO` «Envío sin token válido…» con método, ruta y usuario; en la réplica local sí sale, en producción aún no se ha comprobado.~~ **Verificada en producción el 2026-11-16 (03-05, partes C4 y C5):** sale una línea `nivel=INFO` «Envío sin token válido…» con método, ruta y usuario (dicho por el desarrollador; la línea no se copió a la evidencia). No es un error del sistema: el formulario venció, se abrió en otra sesión o ya había más de 20 formularios abiertos |
| Aviso de respaldo o restauración | Una línea `nivel=ERROR` de `pedidos.views` con la traza |

**[PA · Bash]** Buscar por día, hora y pantalla (reemplaza la fecha, la hora y la ruta por lo que informó el usuario):

```bash
L=/var/log/manzagrafica.pythonanywhere.com.server.log
# Errores de esa hora (hora de Chile)
grep "^2026-11-05 15:" $L | grep "nivel=ERROR" | cut -c1-200
# Solo una pantalla
grep "nivel=ERROR" $L | grep "ruta=/pedidos/nuevo/" | cut -c1-200
# Traza completa de la línea elegida
grep "^2026-11-05 15:" $L | grep "ruta=/pedidos/nuevo/" | sed 's/#012/\n/g'
```

- Rutas más frecuentes: crear pedido `/pedidos/nuevo/`, editar pedido `/pedido/editar/<n.º>/`, crear cotización `/cotizaciones/nueva/`, editar cotización `/cotizaciones/editar/<n.º>/`, convertir `/cotizaciones/convertir/<n.º>/`, registrar pago `/pagos/ingresar/`.
- Si la pantalla era un formulario con un aviso de ítem, el usuario **no perdió lo escrito**: sigue en pantalla y puede guardar de nuevo.
- Nunca copies a la evidencia el texto completo de una línea: puede traer datos de clientes. Anota el tipo de error y la hora.

### 3.10 Despliegue de la 04-03 (`v4.5-credenciales`): ensayo y orden

**Estado (2026-11-19): ~~implementada, pendiente de ensayo y despliegue~~ desplegada y verificada (`v4.5-credenciales`, sección 5). El ensayo se realizó con `CUMPLE`.** La sección se conserva como registro; el script ya no se necesita. El script puente vive fuera del repo: `C:\Users\ffeli\AppData\Local\Temp\claude\ffeca7695322248c\4b08cb32-a4fd-45ef-92e8-7e874083185f\scratchpad\ensayo-04-03\puente_ensayo_04_03.py`. Detalle en `bitacora-04-03.md`; excepción en `replica-local.md`, sección 8.

#### Orden de despliegue

1. Medir la clave de producción (3.1 bis): largo ≥ 50, distintos ≥ 5, `django-insecure False`. Si no, cambiarla en el `.env` del servidor y volver a medir.
2. Pegar el texto propuesto en `.env.example` (lo edita el desarrollador; está en `bitacora-04-03.md`) y hacer el commit **antes** de crear la etiqueta.
3. Respaldo previo en producción `VÁLIDO` (`respaldo.md`).
4. Ensayo en la réplica con `RESULTADO: CUMPLE` (pasos siguientes).
5. Etiqueta anotada `v4.5-credenciales` y `git push` de la etiqueta.
6. En el servidor: checkout de la etiqueta (3.2) y `git describe` → `v4.5-credenciales`.
7. `check --deploy` **antes** del Reload: solo W005 y W021. Si sale `ImproperlyConfigured`, no recargues: corrige la clave o vuelve al checkout de `v4.4-hsts-semana` (el worker sigue con el código anterior).
8. Reload y verificaciones del mismo día: la aplicación arranca, un respaldo desde la web se descarga completo y sale `VÁLIDO`, `server.log` sin errores de `mysqldump`, `ls /tmp/mysql_opciones_* 2>/dev/null | wc -l` → `0`.
9. Retroceso: `retroceso.md`, caso 1, a `v4.4-hsts-semana` (sin migraciones). Si solo falla el arranque por la clave, se corrige el `.env` y se recarga.

#### Ensayo en la réplica, paso a paso (PowerShell 7, en tu equipo)

Todo en **una sola ventana** de PowerShell 7. Si cierras la ventana a la mitad, vuelve a empezar desde el paso 1.

**Paso 1. Ubícate en el proyecto y activa el entorno virtual.**

```powershell
cd "D:\Trabajo\Proyectos PYTHON\Proyectos Personales\Pedidos Manzagrafica\PedidosApp"
.\.venv\Scripts\Activate.ps1
```

Debe verse `(.venv)` al inicio de la línea. Si no aparece, no sigas: revisa que exista la carpeta `.venv`.

**Paso 2. Comprueba que el contenedor está arriba.**

```powershell
docker compose up -d
docker inspect -f "{{.State.Running}}" manzagrafica-mysql
```

Debe responder `true`. Si dice `false` o da error: abre Docker Desktop, espera a que diga «Engine running» y repite. Si sigue sin subir, mira `docker compose logs db --tail 30` y detente. **Nunca** uses `docker compose down -v` ni `docker volume rm`: borran la base.

**Paso 3. Apunta la sesión a la réplica y comprueba la paridad.**

```powershell
$env:DB_NAME = "manzagrafica_replica"
python scripts\diagnostico\paridad_replica.py
$LASTEXITCODE
```

`$LASTEXITCODE` debe ser `0` (paridad, con o sin diferencias aceptadas). Si es `1`, no sigas: anota la fila que sale «No».

**Paso 4. Elige la carpeta de volcados, fuera del repositorio.**

```powershell
$carpeta = "<tu carpeta de respaldos descargados, fuera del repo>"
Test-Path $carpeta
```

Debe responder `True`. Si dice `False`, créala con `New-Item -ItemType Directory $carpeta` o corrige la ruta.

**Paso 5. Ejecuta el ensayo.**

```powershell
python "C:\Users\ffeli\AppData\Local\Temp\claude\ffeca7695322248c\4b08cb32-a4fd-45ef-92e8-7e874083185f\scratchpad\ensayo-04-03\puente_ensayo_04_03.py" --carpeta $carpeta
$LASTEXITCODE
```

Tarda lo que tarde un respaldo y una restauración de la réplica (minutos). No cierres la ventana mientras corre.

**Paso 6. Lee los conteos.**

| Línea | Qué debe decir |
| :---- | :------------- |
| `Carpeta del ensayo: …` | Una ruta dentro de tu carpeta, **anótala** (la usas en el paso 8). |
| `[1] Antes: N tablas, F filas` | Cualquier número. |
| `[2] Respaldo de la app: … línea de cierre: sí` | `sí`. |
| `[3] Volcado de seguridad nativo: … línea de cierre: sí` | `sí`. |
| `[4] Restauración del mismo volcado: terminó sin error` | Esa frase. |
| `[5] Después: N tablas, F filas; tablas con conteo distinto: 0` | Mismos N y F que en `[1]`, y `0`. |
| `[6] … procesos del ensayo vistos: X` | X de 1 o más (si es 0, fue tan rápido que no probó nada: repite el paso 5). |
| `con contraseña en argumentos: equipo 0, contenedor 0` | `0` y `0`. |
| `[7] Archivos de opciones residuales: equipo 0, contenedor 0` | `0` y `0`. |
| `RESULTADO: CUMPLE` y `$LASTEXITCODE` = `0` | **Éxito.** |

**Paso 7. Si falla.**

- `NO SE EJECUTA: …` (código 2): no tocó nada. Corrige lo que dice (casi siempre falta el paso 2 o el 3) y repite el paso 5.
- `[2]` con `NO`, o se corta antes de `[4]`: la base **no** se restauró. Guarda la salida.
- Error **durante** `[4]` (traza de Python después de `[3]`): la réplica puede haber quedado a medias. Restaura el volcado nativo con `replica-local.md`, sección 5, usando como ruta `<Carpeta del ensayo>\seguridad_nativo.sql`, y repite el paso 3.
- `[5]` con conteos distintos, o `[6]` o `[7]` con algo distinto de 0: el ensayo **no cumple**; no despliegues.
- Residuales en `[7]`: bórralos con `docker exec manzagrafica-mysql sh -c "rm -f /tmp/mysql_opciones_*"` (contenedor) o `Remove-Item "$env:TEMP\mysql_opciones_*"` (equipo).

**Paso 8. Limpieza (siempre, cumpla o no).**

```powershell
Remove-Item Env:DB_NAME
Remove-Item -Recurse -Force "<Carpeta del ensayo que anotaste en el paso 6>"
Remove-Item -Recurse -Force "C:\Users\ffeli\AppData\Local\Temp\claude\ffeca7695322248c\4b08cb32-a4fd-45ef-92e8-7e874083185f\scratchpad\ensayo-04-03"
docker compose stop
```

- Borra la carpeta del ensayo **solo si salió `CUMPLE`**: tiene volcados con datos reales. Si falló, consérvala hasta resolverlo.
- Comprueba que no quedó la variable: `$env:DB_NAME` no debe mostrar nada.

### 3.11 Despliegue de la 04-04 (`v4.6-restauracion`): ensayo y orden

**Estado (2026-11-19): implementada, pendiente de ensayo y despliegue. El ensayo y la revisión del formato D2 están pendientes de ejecutar por el desarrollador.** Sin fecha fija: se despliega el día en que quede ensayada, con verificación el mismo día (RDA-021). Retroceso: `v4.5-credenciales`. Scripts fuera del repo, en `C:\Users\ffeli\AppData\Local\Temp\claude\ffeca7695322248c\4b08cb32-a4fd-45ef-92e8-7e874083185f\scratchpad\ensayo-04-04\`: `revisar_volcado_d2.py` (formato D2) y `puente_ensayo_04_04.py` (ensayo). Excepción en `replica-local.md`, sección 8.

#### Orden de despliegue

1. **Formato D2 con un respaldo real de producción** (paso 6 de abajo): `RESULTADO: CUMPLE D2`. Si una regla da `False`, **no despliegues**: la aplicación rechazaría sus propios respaldos.
2. **Ensayo en la réplica** con `RESULTADO: CUMPLE` (pasos de abajo, con el respaldo del paso 0).
3. **Respaldo previo en producción** `VÁLIDO` (`respaldo.md`) y, sobre ese mismo archivo, `revisar_volcado_d2.py` → `CUMPLE D2`.
4. Etiqueta anotada `v4.6-restauracion` y `git push` de la etiqueta.
5. En el servidor: checkout de la etiqueta (3.2) y `git describe` → `v4.6-restauracion`. Sin migraciones, `pip` ni `collectstatic` (comprueba con `git diff --stat v4.5-credenciales v4.6-restauracion`: código en `utils.py`, `views.py`, `restaurar_bd.html` y `respaldar_bd.html`).
6. `check --deploy` **antes** del Reload: solo W005 y W021.
7. Reload y verificaciones del mismo día:
   - «Restaurar» carga y muestra el campo «Para confirmar, escribe RESTAURAR».
   - Sube un `.sql` vacío creado en tu equipo (`New-Item vacio.sql`), escribe `RESTAURAR` y confirma: debe salir «El archivo no es un respaldo válido de esta aplicación (o supera los 20 MB). No se tocó la base.» y **no** debe aparecer un `emergencia_` nuevo en «Respaldar BD» ni en `ls "$PROYECTO"/backups/`.
   - Un respaldo desde la web («Generar Nuevo Respaldo BD») se descarga completo y sale `VÁLIDO`.
   - `server.log` y `error.log` sin errores nuevos desde el Reload.
   - **No se ejecuta una restauración real en producción:** la cubre el ensayo.
8. Retroceso: `retroceso.md`, caso 1, a `v4.5-credenciales` (sin migraciones). Un `emergencia_` que haya quedado no estorba al código anterior: lo rota como cualquier `.sql`.

#### Ensayo en la réplica y formato D2, paso a paso (PowerShell 7, en tu equipo)

Todo en **una sola ventana** de PowerShell 7. Si la cierras a la mitad, vuelve a empezar desde el paso 1. **Nunca** uses `docker compose down -v` ni `docker volume rm`: borran la base.

**Paso 1. Ubícate en el proyecto y activa el entorno virtual.**

```powershell
cd "D:\Trabajo\Proyectos PYTHON\Proyectos Personales\Pedidos Manzagrafica\PedidosApp"
.\.venv\Scripts\Activate.ps1
```

Debe verse `(.venv)` al inicio de la línea. Si no, no sigas.

**Paso 2. Comprueba que el contenedor está arriba.**

```powershell
docker compose up -d
docker inspect -f "{{.State.Running}}" manzagrafica-mysql
```

Debe responder `true`. Si no: abre Docker Desktop, espera «Engine running» y repite; si sigue sin subir, mira `docker compose logs db --tail 30` y detente.

**Paso 3. Apunta la sesión a la réplica y comprueba la paridad.**

```powershell
$env:DB_NAME = "manzagrafica_replica"
python scripts\diagnostico\paridad_replica.py
$LASTEXITCODE
```

Debe dar `0`. Si da `1`, no sigas: anota la fila que sale «No».

**Paso 4. Elige la carpeta de volcados, fuera del repositorio.**

```powershell
$carpeta = "<tu carpeta de respaldos descargados, fuera del repo>"
Test-Path $carpeta
```

Debe dar `True`. Si da `False`, créala con `New-Item -ItemType Directory $carpeta` o corrige la ruta.

**Paso 5 (paso 0 de la iteración). Guarda un respaldo de la réplica y verifícalo.** Se genera dentro del contenedor (la contraseña va por `MYSQL_PWD`, no en los argumentos) y se copia a tu carpeta:

```powershell
docker exec manzagrafica-mysql sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysqldump -uroot --no-tablespaces --set-gtid-purged=OFF manzagrafica_replica > /tmp/replica_paso0.sql'
docker cp manzagrafica-mysql:/tmp/replica_paso0.sql "$carpeta\replica_paso0_04-04.sql"
docker exec manzagrafica-mysql rm -f /tmp/replica_paso0.sql
python scripts\verificar_respaldo.py "$carpeta\replica_paso0_04-04.sql"
```

El último comando debe terminar en `VÁLIDO` (19 de 19). Si dice `NO VÁLIDO` o un comando da error, no sigas.

**Paso 6. Formato D2 sobre respaldos reales.** Primero el de la réplica del paso 5 y después un respaldo real de producción que ya tengas descargado y verificado (por ejemplo, el del despliegue de la 04-03):

```powershell
$d2 = "C:\Users\ffeli\AppData\Local\Temp\claude\ffeca7695322248c\4b08cb32-a4fd-45ef-92e8-7e874083185f\scratchpad\ensayo-04-04\revisar_volcado_d2.py"
python $d2 "$carpeta\replica_paso0_04-04.sql"
$LASTEXITCODE
python $d2 "<ruta de un respaldo de producción, por ejemplo respaldo_19-11-2026_14-13-28.sql>"
$LASTEXITCODE
```

Cada uno imprime ocho reglas con `True` o `False`, termina en `RESULTADO: CUMPLE D2` y `$LASTEXITCODE` = `0`. **Si alguna regla da `False`, detente y pégame las ocho líneas** (no traen datos): la validación habría que ajustarla antes de desplegar.

**Paso 7. Ejecuta el ensayo.**

```powershell
python "C:\Users\ffeli\AppData\Local\Temp\claude\ffeca7695322248c\4b08cb32-a4fd-45ef-92e8-7e874083185f\scratchpad\ensayo-04-04\puente_ensayo_04_04.py" --carpeta $carpeta --respaldo-paso0 "$carpeta\replica_paso0_04-04.sql"
$LASTEXITCODE
```

Tarda lo que tardan dos respaldos y una restauración de la réplica (minutos). No cierres la ventana.

**Paso 8. Lee los conteos.**

| Línea | Qué debe decir |
| :---- | :------------- |
| `[0] Respaldo del paso 0: existe y cumple D2` | Esa frase. |
| `Carpeta del ensayo: …` | **Anótala** (la usas en el paso 10). |
| `[1] Antes: N tablas, F filas` | Cualquier número. |
| `[2] Volcado A: … cumple D2: sí` | `sí`. |
| `[3] Volcado de seguridad nativo: … cumple D2: sí` | `sí`. |
| `[4] Volcado inválido rechazado sin respaldo ni restauración: sí` | `sí`. |
| `[5] Sin RESTAURAR, rechazado sin tocar nada: sí` | `sí`. |
| `[6] Restauración con RESTAURAR: correcta sí, X s` | `sí`; anota los segundos. |
| `Respaldo emergencia_: 1 archivo(s), cumple D2: sí; mensaje lo nombra: sí` | `1`, `sí`, `sí`. |
| `Subida borrada de backups/tmp: sí` | `sí`. |
| `[7] … «Restauración iniciada» 1, «resultado=correcta» 1` | `1` y `1`. |
| `[8] Después: … tablas con conteo distinto: 1 (esperado 1: eventos +1, esperado +1)` | `1` y `+1` (solo el evento de la restauración). |
| `[9] … procesos del ensayo vistos: X; con contraseña en argumentos: equipo 0, contenedor 0` | X de 1 o más; `0` y `0`. |
| `Archivos de opciones residuales: equipo 0, contenedor 0` | `0` y `0`. |
| `RESULTADO: CUMPLE` y `$LASTEXITCODE` = `0` | **Éxito.** Pégame las líneas (son solo conteos). |

**Paso 9. Si falla.**

- `NO SE EJECUTA: …` (código 2): no tocó nada. Corrige lo que dice y repite el paso 7.
- Se corta en `[2]` o `[3]`: la base **no** se restauró. Pégame la salida.
- `[4]` o `[5]` con `NO`: la validación no funciona como se espera; no despliegues. Pégame la salida.
- Error o `NO` en `[6]` (traza de Python después de `[5]`): la réplica puede haber quedado a medias. Restaura `<Carpeta del ensayo>\seguridad_nativo.sql` con `replica-local.md`, sección 5, y repite el paso 3. Si eso también falla, usa `replica_paso0_04-04.sql`.
- `[8]` con otro conteo distinto, o `[9]` con algo distinto de 0: el ensayo **no cumple**; no despliegues.
- Residuales: `docker exec manzagrafica-mysql sh -c "rm -f /tmp/mysql_opciones_*"` (contenedor) o `Remove-Item "$env:TEMP\mysql_opciones_*"` (equipo).

**Paso 10. Limpieza (siempre, cumpla o no).**

```powershell
Remove-Item Env:DB_NAME
Remove-Item -Recurse -Force "<Carpeta del ensayo que anotaste en el paso 8>"
Remove-Item -Force "$carpeta\replica_paso0_04-04.sql"
Remove-Item -Recurse -Force "C:\Users\ffeli\AppData\Local\Temp\claude\ffeca7695322248c\4b08cb32-a4fd-45ef-92e8-7e874083185f\scratchpad\ensayo-04-04"
docker compose stop
```

- Borra la carpeta del ensayo y el respaldo del paso 0 **solo si salió `CUMPLE`**: tienen datos reales. Si falló, consérvalos hasta resolverlo.
- Si todavía existe la carpeta del ensayo de la 04-03 (no se informó su borrado), bórrala también.
- `$env:DB_NAME` no debe mostrar nada.

### 3.12 Despliegue de la 04-05 (`v4.7-correcciones-config`): revisión manual y orden

La 04-05 no cambia datos ni pantallas: cambia cómo se lee la configuración (`django.conf.settings`), agrega `conn_health_checks=True` (solo con `DATABASE_URL`, es decir, en producción), deja `TEMPLATES['DIRS']` vacío y limpia importaciones. Sin migraciones, `pip` ni `collectstatic`. Retroceso: `v4.6-restauracion`.

#### A. Revisión manual en la réplica (PowerShell 7, en tu PC, antes de etiquetar)

Todo en **una sola ventana**. **Nunca** `docker compose down -v` ni `docker volume rm`.

**Paso 1. Proyecto y entorno virtual.**

```powershell
cd "D:\Trabajo\Proyectos PYTHON\Proyectos Personales\Pedidos Manzagrafica\PedidosApp"
.\.venv\Scripts\Activate.ps1
git status --short
```

Debe verse `(.venv)` al inicio de la línea. `git status` muestra los archivos de la 04-05 sin confirmar (o nada, si ya hiciste el commit). Si no ves `(.venv)`, no sigas.

**Paso 2. Contenedor arriba.**

```powershell
docker compose up -d
docker inspect -f "{{.State.Running}}" manzagrafica-mysql
```

Debe responder `true`. Si no: abre Docker Desktop, espera «Engine running» y repite; si sigue, `docker compose logs db --tail 30` y detente.

**Paso 3. Réplica y paridad.**

```powershell
$env:DB_NAME = "manzagrafica_replica"
python scripts\diagnostico\paridad_replica.py
$LASTEXITCODE
```

Debe dar `0`. Si da `1`, no sigas (`replica-local.md`, sección 7).

**Paso 4. Arrancar la aplicación.**

```powershell
python manage.py runserver
```

Debe terminar en `Starting development server at http://127.0.0.1:8000/`. Si sale un error (`ImproperlyConfigured`, `OperationalError` o `TemplateDoesNotExist`), pégalo y detente: es justo lo que esta revisión busca.

**Paso 5. Pantallas, en el navegador (escritorio).** Inicia sesión en `http://127.0.0.1:8000/` con un superusuario de la réplica y abre, una por una:

| Pantalla | Dirección | Qué debe verse |
| :------- | :-------- | :------------- |
| Panel | `/` | Igual que antes: tarjetas, tablas y la fecha del último respaldo de tu `backups/` local. |
| Lista | `/pedidos/lista/` | La tabla de pedidos con su paginación. |
| Detalle | Clic en un pedido de la lista (`/<número>/`) | Datos, ítems y pagos del pedido. |
| Respaldos | `/base_datos/respaldar_bd/` | La lista de respaldos (nombre, fecha y tamaño). **No pulses «Generar respaldo».** |
| Restaurar | `/base_datos/restaurar_bd/` | El formulario con el campo `RESTAURAR`. **Solo carga: no subas ningún archivo.** |
| PDF de cotización | `/cotizaciones/lista/` → una cotización → botón del PDF (`/cotizaciones/<número>/pdf/`) | El PDF se abre o se descarga con el formato de siempre. |

Ninguna debe dar error 500 ni «TemplateDoesNotExist». En la ventana de `runserver` cada pantalla debe dar `200` (o `302` al iniciar sesión).

**Paso 6. Las mismas pantallas a 360 px.** En el navegador, `F12` → icono de dispositivo (`Ctrl+Shift+M`) → ancho `360`. Recorre las cinco primeras: sin barra horizontal de la página y con los botones visibles. El PDF no se revisa a 360 px.

**Paso 7. Si algo falla.**

- Error 500 o `TemplateDoesNotExist`: copia las últimas 30 líneas de la ventana de `runserver` (sin datos de clientes) y detente. **No despliegues.**
- Una pantalla se ve distinta de `v4.6-restauracion`: para comparar, detén `runserver` (`Ctrl+C`), `git stash`, vuelve a arrancar y mira la misma pantalla; después `Ctrl+C` y `git stash pop`. Si la diferencia es de la 04-05, no despliegues.
- El PDF falla: anota el mensaje; WeasyPrint no cambia en esta iteración, así que avisa antes de seguir.

**Paso 8. Limpieza (siempre).**

```powershell
# Ctrl+C en la ventana de runserver
Remove-Item Env:DB_NAME
$env:DB_NAME
docker compose stop
```

`$env:DB_NAME` no debe mostrar nada.

#### B. Orden del despliegue (en este orden, sin saltar pasos)

1. **Respaldo de producción ANTES del checkout** (lección de la 04-04: el respaldo `17-40-30` se tomó con el código nuevo ya activo). Genera y descarga el respaldo desde la web con `v4.6-restauracion` todavía activo (`respaldo.md`, sección 2). En tu PC:

   ```powershell
   python scripts\verificar_respaldo.py "<ruta del respaldo descargado>"
   python "C:\Users\ffeli\AppData\Local\Temp\claude\ffeca7695322248c\f2f9a3a5-9ccf-4bf1-97a7-8cd78d581188\scratchpad\despliegue-04-05\revisar_volcado_d2.py" "<ruta del respaldo descargado>"
   $LASTEXITCODE
   Get-FileHash "<ruta del respaldo descargado>" -Algorithm SHA256
   ```

   Debe dar `VÁLIDO` (19 de 19), `RESULTADO: CUMPLE D2` y `0`. Anota nombre, tamaño y SHA-256. Si algo no cumple, no sigas. (Si la carpeta temporal del agente ya no existe, pídele de nuevo `revisar_volcado_d2.py`.)
2. **Etiqueta** anotada `v4.7-correcciones-config` sobre el commit de la 04-05 y `git push` de la etiqueta (sección 1). Antes, en el PC: `git diff --stat v4.6-restauracion v4.7-correcciones-config` debe mostrar solo `PedidosApp/settings.py`, `pedidos/views.py`, `pedidos/urls.py`, pruebas y documentos; **sin** `requirements.txt`, `pedidos/migrations/` ni `pedidos/static/`.
3. **Checkout** en el servidor (3.2): `git fetch origin --tags`, `git checkout v4.7-correcciones-config` y `git describe` → `v4.7-correcciones-config`. Sin migraciones, `pip` ni `collectstatic`.
4. **`check --deploy` antes del Reload** (3.7): solo `W005` y `W021`. Si sale `ImproperlyConfigured` u otra advertencia, **no recargues**: vuelve al checkout de `v4.6-restauracion` (el worker sigue con el código anterior).
5. **UN solo Reload.** Pulsa Reload **una vez** y confirma el reinicio con el comando «Detectar reinicios de uWSGI» (3.6), con `DESDE_CL` igual a la hora de Chile de un minuto antes del clic. Debe imprimir **una** línea `Starting uWSGI`; anota su hora. **No repitas el Reload** aunque la pantalla tarde: si no aparece la línea tras dos minutos, vuelve a correr el comando, no el Reload. Si después de cinco minutos sigue sin aparecer, detente y avisa.
6. **Verificaciones del mismo día (RDA-021):**
   1. El respaldo del paso 1 quedó como respaldo previo (ya verificado).
   2. Acceso, panel, una lista y el PDF de una cotización responden como antes, sin 500.
   3. `server.log` y `error.log` sin `Traceback`, `OperationalError`, `IntegrityError` (agregado el 2026-11-27), «MySQL server has gone away» ni `TemplateDoesNotExist` **desde el último `Starting uWSGI`, sin filtrar por fecha**. Lección de la 04-05: un `grep` por la fecha al inicio de la línea no ve las líneas de traza de `error.log` (no empiezan con fecha) y `DESDE_CL` quedó sin definir en esa consola. **[PA · Bash]**:

      ```bash
      S=/var/log/manzagrafica.pythonanywhere.com.server.log
      E=/var/log/manzagrafica.pythonanywhere.com.error.log
      awk 'FNR==NR { if (/\*\*\* Starting uWSGI/) n=FNR; next } FNR==n { print substr($0,1,19), "último Starting uWSGI" } FNR>n && /Traceback|OperationalError|IntegrityError|gone away|TemplateDoesNotExist/ { c++ } END { print "coincidencias desde el arranque:", c+0 }' "$S" "$S"
      tail -n 80 "$E"
      ```

      `awk` lee `server.log` dos veces: la primera ubica la última línea `Starting uWSGI`; la segunda cuenta desde ella (en `server.log` la traza va en la misma línea, con `#012`). Solo imprime la hora del arranque y un conteo, nunca la línea. Debe mostrar la hora de tu Reload y `coincidencias desde el arranque: 0`. `tail` muestra el final de `error.log` (UTC) con las trazas completas: lee desde la hora UTC del arranque hacia abajo; lo anterior es histórico. Ese archivo puede no estar en orden cronológico en algún tramo (visto en la 04-05, sin causa conocida): no cortes por la primera fecha que veas. No pegues líneas con datos de clientes. **`IntegrityError` (agregado el 2026-11-27, desde la 14-04):** es el error que lanza Django cuando MySQL rechaza un dato por una restricción, por ejemplo un folio repetido contra un índice único; los despliegues que agregan una restricción nueva lo necesitan en el conteo. Casi siempre ya sale junto a un `Traceback`, pero así también se cuenta si el error se registra como un mensaje corto. Los despliegues anteriores (3.13 a 3.16) usaron el comando sin esta palabra; sus resultados de la sección 5 no se reescriben.
7. **Observación posterior (no bloquea el cierre, decisión del 2026-11-19):** después de una hibernación, la primera petición responde sin 500 y `server.log` no muestra `OperationalError` ni «gone away». AUD-01-016 queda «corregido en código, pendiente de verificar en producción» hasta esa observación.
8. **Retroceso:** `retroceso.md`, caso 1, a `v4.6-restauracion` (sin migraciones; no hay datos que deshacer).

### 3.13 Despliegue de la 04-06 (`v4.8-historial-clientes`): réplica, migración y orden

La 04-06 cambia `Pedido.cliente` y `Cotizacion.cliente` de `CASCADE` a `PROTECT`: un cliente con pedidos o cotizaciones ya no se puede borrar (ni desde la aplicación ni desde el admin) y la pantalla dice por qué. **Trae la migración `0008_proteger_historial_cliente`, Clase 1:** `sqlmigrate` da solo `(no-op)` (2026-11-20, bitácora 04-06), es decir, MySQL no cambia ninguna tabla. Sin `pip` ni `collectstatic`. Retroceso: `v4.7-correcciones-config`.

Desde la 04-06 el script del formato D2 está versionado: `scripts\diagnostico\revisar_volcado_d2.py` (ya no se usa la copia de la carpeta temporal del agente).

#### A. Réplica: respaldo, migración y revisión manual (PowerShell 7, en tu PC, antes de etiquetar)

Todo en **una sola ventana**. **Nunca** `docker compose down -v` ni `docker volume rm`.

**Paso 1. Proyecto, entorno y contenedor.** Igual que 3.12 A, pasos 1 a 3: `cd` al proyecto, `.\.venv\Scripts\Activate.ps1`, `docker compose up -d`, `$env:DB_NAME = "manzagrafica_replica"` y `python scripts\diagnostico\paridad_replica.py` → `0`. Si algo no da lo esperado, no sigas.

**Paso 2. Respaldo de la réplica (obligatorio antes de `migrate`).**

```powershell
$carpeta = "<tu carpeta de respaldos descargados, fuera del repo>"
docker exec manzagrafica-mysql sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysqldump -uroot --no-tablespaces --set-gtid-purged=OFF manzagrafica_replica > /tmp/replica_04-06.sql'
docker cp manzagrafica-mysql:/tmp/replica_04-06.sql "$carpeta\replica_antes_04-06.sql"
docker exec manzagrafica-mysql rm -f /tmp/replica_04-06.sql
python scripts\verificar_respaldo.py "$carpeta\replica_antes_04-06.sql"
python scripts\diagnostico\revisar_volcado_d2.py "$carpeta\replica_antes_04-06.sql"
```

Debe dar `VÁLIDO` (19 de 19) y `RESULTADO: CUMPLE D2`. Si no, no sigas.

**Paso 3. Estructura de las tablas ANTES.** Guarda la salida en tu carpeta (no en el repo):

```powershell
docker exec manzagrafica-mysql sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot manzagrafica_replica -e "SHOW CREATE TABLE pedidos_pedido\G SHOW CREATE TABLE pedidos_cotizacion\G"' > "$carpeta\estructura_antes_04-06.txt"
(Get-FileHash "$carpeta\estructura_antes_04-06.txt").Hash
```

Anota el hash.

**Paso 4. Plan y migración.**

```powershell
python manage.py migrate pedidos --plan
python manage.py sqlmigrate pedidos 0008
python manage.py migrate pedidos
python manage.py showmigrations pedidos
```

- `--plan` debe listar **solo** `pedidos.0008_proteger_historial_cliente` con dos `Alter field cliente`.
- `sqlmigrate` debe mostrar solo `-- (no-op)` dos veces. **Si aparece `ALTER`, `DROP` o `ADD CONSTRAINT`, no ejecutes `migrate`** y avisa.
- `showmigrations` debe dejar `[X] 0008_proteger_historial_cliente`. (La advertencia `mysql.W002` de modo estricto es conocida, AUD-02-020; no bloquea.)

**Paso 5. Estructura DESPUÉS y conteos.** Repite el paso 3 cambiando `antes` por `despues` y compara:

```powershell
(Get-FileHash "$carpeta\estructura_despues_04-06.txt").Hash
```

Debe ser **igual** al hash del paso 3. Si cambia, avisa: la migración no fue Clase 1. Cuenta las filas de cada tabla con `SELECT COUNT(*)` (solo números; ejecútalo también **antes** de migrar, junto al paso 3, y guarda ambas salidas):

```powershell
docker exec manzagrafica-mysql sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot manzagrafica_replica -e "SELECT COUNT(*) AS clientes FROM pedidos_cliente; SELECT COUNT(*) AS pedidos FROM pedidos_pedido; SELECT COUNT(*) AS items_pedido FROM pedidos_itempedido; SELECT COUNT(*) AS pagos FROM pedidos_pago; SELECT COUNT(*) AS cotizaciones FROM pedidos_cotizacion; SELECT COUNT(*) AS items_cotizacion FROM pedidos_itemcotizacion;"'
```

Los seis números deben ser iguales antes y después de migrar. (Antes existía aquí una referencia a un «script de conteos» que no está en el repositorio; corregido el 2026-11-20. Los conteos de la bitácora 04-06, 825 clientes, son anteriores a un borrado accidental en la réplica: hoy son 824.)

**Paso 6. Arrancar la aplicación.** `python manage.py runserver` → `Starting development server at http://127.0.0.1:8000/`. Inicia sesión con un superusuario de la réplica.

**Paso 7. Las tres pruebas en el navegador (escritorio).**

| Prueba | Cómo | Qué debe verse |
| :----- | :--- | :------------- |
| Cliente con historial | `/clientes/lista/` → un cliente que tenga pedidos → «Eliminar». En la confirmación, pulsa «Sí, Eliminar». | Antes de pulsar: la advertencia «Solo se puede eliminar un cliente sin pedidos ni cotizaciones» y el botón visible. Después: la misma pantalla con el recuadro «No se eliminó: No se puede eliminar este cliente porque tiene pedidos o cotizaciones registrados. Para conservar su historial, no está permitido borrarlo.» El cliente sigue en la lista y sus pedidos siguen en `/pedidos/lista/`. En `runserver`, `200`, no `500`. |
| Cliente de prueba sin historial | Crea un cliente `Prueba 04-06` en `/clientes/nuevo/` y elimínalo. | Vuelves a la lista y el cliente ya no está. |
| Admin | `/acceso-manzagrafica-admin/` → Clientes → el mismo cliente con historial → «Eliminar». | El admin dice que no se puede borrar porque hay objetos protegidos (pedidos o cotizaciones) y **no ofrece confirmar**. No borres nada más desde el admin. |

**Paso 8. A 360 px.** `F12` → `Ctrl+Shift+M` → ancho `360`. Repite la confirmación y el rechazo del cliente con historial: el recuadro de error y los botones se ven completos, sin barra horizontal de la página.

**Paso 9. Si algo falla.**

- Error 500 al rechazar: copia las últimas 30 líneas de `runserver` (sin datos de clientes) y detente. **No despliegues.**
- El cliente con historial se borró: detente de inmediato y restaura la réplica desde `replica_antes_04-06.sql` (`replica-local.md`); avisa al agente.
- El admin ofrece borrar en cascada: la migración no está aplicada; vuelve al paso 4.

**Paso 10. Limpieza (siempre).** `Ctrl+C` en `runserver`, `Remove-Item Env:DB_NAME`, `$env:DB_NAME` (vacío) y `docker compose stop`. La réplica queda con `0008` aplicada; para volverla atrás: `python manage.py migrate pedidos 0007` con `DB_NAME` de la réplica.

#### B. Orden del despliegue (en este orden, sin saltar pasos)

1. **Respaldo de producción ANTES del checkout**, con `v4.7-correcciones-config` todavía activo (`respaldo.md`, sección 2). En tu PC:

   ```powershell
   python scripts\verificar_respaldo.py "<ruta del respaldo descargado>"
   python scripts\diagnostico\revisar_volcado_d2.py "<ruta del respaldo descargado>"
   $LASTEXITCODE
   Get-FileHash "<ruta del respaldo descargado>" -Algorithm SHA256
   ```

   Debe dar `VÁLIDO` (19 de 19), `RESULTADO: CUMPLE D2` y `0`. Anota nombre, tamaño y SHA-256. **Con migración, este respaldo es obligatorio:** si algo no cumple, no sigas.
2. **Etiqueta** anotada `v4.8-historial-clientes` sobre el commit de la 04-06 y `git push` de la etiqueta (sección 1). Antes, en el PC: `git diff --stat v4.7-correcciones-config v4.8-historial-clientes` debe mostrar `pedidos/models.py`, `pedidos/views.py`, `pedidos/migrations/0008_proteger_historial_cliente.py`, `cliente_confirm_delete.html`, `scripts/diagnostico/revisar_volcado_d2.py`, pruebas y documentos; **sin** `requirements.txt`, `settings.py` ni `pedidos/static/`.
3. **Checkout** en el servidor (3.2): `git fetch origin --tags`, `git checkout v4.8-historial-clientes` y `git describe` → `v4.8-historial-clientes`.
4. **Plan y revisión, antes de migrar** (3.4 y 3.7):

   ```bash
   python manage.py migrate --plan
   python manage.py check --deploy
   ```

   `--plan` debe listar **solo** `pedidos.0008_proteger_historial_cliente`. `check --deploy`: solo W005 y W021. Si sale otra migración, otra advertencia o un error, **no migres ni recargues**: vuelve al checkout de `v4.7-correcciones-config`.
5. **Migración, después del checkout y antes del Reload** (3.4):

   ```bash
   python manage.py migrate
   python manage.py showmigrations pedidos
   ```

   Debe terminar en `Applying pedidos.0008_proteger_historial_cliente... OK` y dejar `[X] 0008_proteger_historial_cliente`. Si falla, detente y sigue el paso 8.
6. **UN solo Reload**, confirmado con el comando «Detectar reinicios de uWSGI» (3.6) con `DESDE_CL` definido en esa misma consola (hora de Chile de un minuto antes del clic): **una** línea `Starting uWSGI`; anota su hora. No repitas el Reload. **`DESDE_CL` lleva la fecha y hora reales de hoy** (no la del ejemplo de 3.6) y el comando de validación debe imprimir `DESDE_CL válido`; **sin esa línea, la consulta no sirve** (no filtra o no imprime nada): corrige `DESDE_CL` y repítela antes de seguir.
7. **Verificaciones del mismo día (RDA-021):**
   1. Acceso, panel y `/clientes/lista/` sin 500.
   2. Abre la confirmación de eliminar de un cliente **con historial** y comprueba que dice «Solo se puede eliminar un cliente sin pedidos ni cotizaciones». **No pulses «Sí, Eliminar»:** el rechazo ya se probó en la réplica.
   3. Registros **desde el último `Starting uWSGI`, sin filtro por fecha**: el `awk` sobre `server.log` y el `tail -n 80` de `error.log` de 3.12 B, paso 6.3. Debe dar la hora de tu Reload y `coincidencias desde el arranque: 0`, y `error.log` sin entradas nuevas tras la hora UTC del arranque.
8. **Retroceso** (decisión del desarrollador, 2026-11-19): `retroceso.md`, caso 1, a `v4.7-correcciones-config` y Reload. **No hace falta revertir la `0008`:** es Clase 1 y MySQL no cambió; el código anterior la ignora. `python manage.py migrate pedidos 0007` es **opcional**, solo si estorba (caso 2, que rige también para Clase 1), y siempre **antes** de volver el código. Si los datos se dañaran, caso 3 con el respaldo del paso 1.

### 3.14 Despliegue de la 04-07 (`v4.9-sanitizacion-html`): dependencia `nh3` y orden

La 04-07 limpia el HTML del editor con `nh3`, en dos momentos: al guardar y al mostrar (RDA-020). **Trae una dependencia nueva, `nh3==0.3.8`, en `requirements.txt`.** No trae migraciones ni `collectstatic`. Retroceso: `v4.8-historial-clientes`.

`nh3` ya está instalado en el venv de la web app: lo instalaste en el paso 0 del 2026-11-20, con 837 kB, 1,17 s de CPU y el venv de 135 M a 137 M. El código lo importa recién al sanitizar, no al arrancar. Por eso, **si el Reload va antes de que `nh3` esté instalado, el arranque no falla, pero los detalles y los formularios responden 500.** Revisa que esté instalado antes de recargar.

#### A. Antes (en tu PC)

1. Réplica: la revisión manual del paso 6 de la iteración, en escritorio y a 360 px. Si sale un 500 o se pierde formato que no esperabas, no sigas.
2. `python manage.py test pedidos` → `Ran 411 tests`, `OK (expected failures=3)`.

#### B. Orden del despliegue

1. **Respaldo de producción ANTES del checkout**, con `v4.8-historial-clientes` todavía activo, igual que en 3.13 B, paso 1. Tiene que salir `VÁLIDO` (19 de 19), `RESULTADO: CUMPLE D2` y `0`. Anota el nombre, el tamaño y el SHA-256. Es el respaldo de rutina: no hay migración ni limpieza de datos.
2. **Etiqueta** anotada `v4.9-sanitizacion-html` sobre el commit de la 04-07, y `git push` de la etiqueta (sección 1). Antes, en el PC, `git diff --stat v4.8-historial-clientes v4.9-sanitizacion-html` debe mostrar `requirements.txt` (+1), `pedidos/forms.py`, `pedidos/sanitizar.py`, `pedidos/templatetags/` y las tres plantillas de detalle, además de pruebas y documentos. **No** debe mostrar `pedidos/migrations/`, `settings.py`, `views.py` ni `pedidos/static/`.
3. **Checkout** en el servidor (3.2): `git fetch origin --tags`, luego `git checkout v4.9-sanitizacion-html`, y `git describe` debe dar `v4.9-sanitizacion-html`.
4. **Dependencia, antes del Reload** (3.3), en la consola, con el venv de la web app:

   ```bash
   "$VENV/bin/pip" install -r requirements.txt
   "$VENV/bin/pip" show nh3 | grep -E '^(Name|Version):'
   "$VENV/bin/python" -c "import nh3; print(nh3.clean('<p>a</p><script>b</script>', tags={'p'}))"
   ```

   - `pip show` debe mostrar `Version: 0.3.8`. **Corregido el 2026-11-20:** antes decía `| head -2`, que corta la tubería cuando `pip` todavía escribe y deja un `BrokenPipeError` inofensivo pero confuso; `grep` lee toda la salida y no lo provoca.
   - La última línea debe imprimir `<p>a</p>`.
   - `pip install` no debería descargar nada nuevo (todo `Requirement already satisfied`).
   - Si la versión no es `0.3.8` o la importación falla, **no recargues**: vuelve con `git checkout v4.8-historial-clientes`.
   - `pip freeze | wc -l` debe dar lo mismo que `wc -l < requirements.txt` (22 desde la 04-07).
5. **Revisión, antes del Reload:** `python manage.py migrate --plan` debe decir que no hay migraciones (`No planned migration operations.`). `python manage.py check --deploy` solo puede mostrar W005 y W021. Si sale otra cosa, no recargues.
6. **UN solo Reload**, confirmado con «Detectar reinicios de uWSGI» (3.6), con `DESDE_CL` válido definido en esa misma consola. Tiene que aparecer **una** línea `Starting uWSGI`: anota su hora y no repitas el Reload. Justo **antes** de pulsar Reload, calcula `DESDE_CL`, muéstralo y valídalo en la misma consola:

   ```bash
   DESDE_CL="$(TZ=America/Santiago date -d '1 minute ago' '+%Y-%m-%d %H:%M:%S')"
   echo "DESDE_CL=$DESDE_CL"
   echo "$DESDE_CL" | grep -qE '^[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}$' && echo "DESDE_CL válido"
   ```

   Tienen que salir la hora de Chile de un minuto antes y `DESDE_CL válido`. Si falta alguna de las dos líneas, no sigas con el comando de 3.6. (Agregado el 2026-11-20: en el despliegue de la 04-07 se omitió mostrarlo y validarlo; el filtro funcionó igual.)
7. **Verificaciones del mismo día (RDA-021):**
   1. Abre el detalle de un pedido, una cotización y un producto que tengan negrita, cursiva o listas. Se tienen que ver igual que antes y sin 500.
   2. Abre el formulario de edición de uno de ellos y **guárdalo sin cambios**. El detalle debe seguir igual. ~~**No uses los pedidos 46 ni 56:** si se guardan, se borra su imagen incrustada.~~ **(2026-11-20) No guardes ninguno de los 15 pedidos con HTML fuera de la lista blanca:** 46, 56, 37, 54, 909, 209, 907, 67, 222, 131, 438, 933, 47, 953 y 541. Al guardarlos, `nh3` borra lo que está fuera de la lista (en el 46 y el 56, su imagen incrustada). La lista sale de la réplica del 2026-11-18; **producción puede tener más**, así que para esta prueba usa un producto o un pedido creado después de ese día, o uno que sepas que solo tiene negrita, cursiva o listas.
   3. Abre el PDF de una cotización y revisa que salga.
   4. Revisa los registros desde el último `Starting uWSGI`, sin filtro por fecha: el `awk` sobre `server.log` y el `tail -n 80` de `error.log` (3.12 B, paso 6.3). Debe dar `coincidencias desde el arranque: 0`. Cuéntalo **después** de usar las pantallas.
8. **Retroceso:** `retroceso.md`, caso 1 (sin migraciones). Vuelve a `v4.8-historial-clientes` y haz Reload. **`nh3` puede quedarse instalado**, porque el código anterior no lo usa. Si el único problema es que falta `nh3` (500 en detalles y formularios), basta con instalarlo (paso 4) y recargar; no hace falta retroceder.

### 3.15 Despliegue de la 04-08 (`v4.10-acceso-limites`): migración, variables y medición de la dirección

La 04-08 limita los intentos de acceso (5 por usuario y 20 por conexión en 15 minutos, bloqueo de 15) en `accounts/login/` y en el admin, deja un evento `acceso_bloqueado` por bloqueo, redirige al panel si ya hay sesión, limita la imagen de referencia a 5 MB y rechaza sin leerlo un POST demasiado grande a crear o editar pedidos y a restaurar. **Trae la migración `0009_acceso_bloqueado`, Clase 1:** `sqlmigrate` da solo `-- (no-op)` (agente, 2026-11-21, contra la réplica). Toca `settings.py` (caché, límites de subida, un middleware nuevo y dos variables) y `urls.py`. Sin `pip` ni `collectstatic`. Retroceso: `v4.9-sanitizacion-html`.

**El riesgo principal:** si la aplicación ve a todos con la misma dirección (la del proxy de PythonAnywhere), 20 errores de cualquiera bloquean a todos. Por eso el despliegue entra con el contador por conexión **en modo medición** y la dirección se mide (C) antes de dejar los valores finales. Esa medición necesita **un segundo Reload, de ajuste**: el despliegue tiene un solo Reload (B.6) y el ajuste otro (C.4), cada uno confirmado con `DESDE_CL`.

Las dos variables nuevas del `.env` (ninguna es obligatoria; un valor que no sea un entero ≥ 0 detiene el arranque con `ImproperlyConfigured`):

| Variable | Sin definir | Para qué |
| :------- | :---------- | :------- |
| `ACCESO_PROXIES_CONFIABLES` | `0`: usa `REMOTE_ADDR` | Cuántos proxies propios hay delante. Con `1`, toma el último valor de `X-Forwarded-For`. **Se mide (C), no se supone.** |
| `ACCESO_FALLOS_POR_DIRECCION` | `20` | Fallos por conexión antes del bloqueo. `0` apaga solo ese contador: es el interruptor de emergencia ([desbloqueo-de-acceso](desbloqueo-de-acceso.md)). |

#### A. Antes (en tu PC)

1. Réplica (la del refresco del 2026-11-18, con la `0009` ya aplicada por el agente el 2026-11-21 después del respaldo `replica_antes_04-08.sql`). Igual que 3.13 A, pasos 1 y 6: entorno, `docker compose up -d`, `$env:DB_NAME = "manzagrafica_replica"`, paridad `0`, `runserver`. Revisión manual del paso 6 de la iteración, en escritorio y a 360 px:
   1. `/accounts/login/` con un usuario de la réplica y contraseña equivocada **5 veces**: la quinta todavía dice «Credenciales incorrectas»; la sexta, con la contraseña **correcta**, dice «Acceso bloqueado por 15 minutos» y no entra.
   2. Detén `runserver` (`Ctrl+C`) y vuelve a arrancarlo: equivale a recargar y desbloquea. Entra con la contraseña correcta.
   3. Con sesión iniciada, abre `/accounts/login/`: te lleva al panel.
   4. Cierra sesión y repite el punto 1 en `/acceso-manzagrafica-admin/`: el mensaje de bloqueo aparece arriba del formulario del admin.
   5. Admin → Registro de eventos, filtro por tipo «Acceso bloqueado»: un evento por bloqueo, sin dirección ni nombre escrito.
   6. Crear pedido con una imagen de referencia de menos de 5 MB: se guarda. ~~Con una de más de 5 MB~~ **Corregido el 2026-11-22:** con una **imagen real de 5 a 7 MB** (un archivo que no es imagen da otro error, y sobre 7,5 MB el chequeo temprano del cuerpo la rechaza antes, con el mensaje de tamaño): el formulario dice «La imagen de referencia supera los 5 MB…» y no guarda.
   7. Restaurar (`/base_datos/restaurar_bd/`) con un archivo `.sql` de más de 21 MB (~~puedes crear uno con `fsutil file createnew "$carpeta\grande.sql" 23000000`~~ **corregido el 2026-11-22:** `fsutil` pide administrador; créalo con `$f = [IO.File]::Create("$carpeta\grande.sql"); $f.SetLength(23000000); $f.Dispose()`): vuelve al formulario con «El archivo supera el tamaño permitido y no se recibió. No se guardó nada.» **No** uses un respaldo real. Borra el archivo al terminar.
   8. A 360 px (`F12`, `Ctrl+Shift+M`, ancho `360`): el recuadro del bloqueo se lee completo, sin barra horizontal.
   9. Limpieza: `Ctrl+C`, `Remove-Item Env:DB_NAME`, `docker compose stop`. Para volver la réplica atrás: `python manage.py migrate pedidos 0008` con `DB_NAME` de la réplica.
2. `python manage.py test pedidos` → `Ran 446 tests`, `OK (expected failures=3)`.
3. `.env.example`: pega el texto de la bitácora 04-08 (el agente no pudo leer ni editar ese archivo) y haz el commit **antes** de la etiqueta.

#### B. Orden del despliegue

1. **Respaldo de producción ANTES del checkout**, con `v4.9-sanitizacion-html` todavía activo, igual que en 3.13 B, paso 1: `VÁLIDO` (19 de 19), `RESULTADO: CUMPLE D2` y `0`. Anota el nombre, el tamaño y el SHA-256. **Con migración, es obligatorio:** si algo no cumple, no sigas.
2. **Etiqueta** anotada `v4.10-acceso-limites` sobre el commit de la 04-08 y `git push` de la etiqueta (sección 1). Antes, en el PC, `git diff --stat v4.9-sanitizacion-html v4.10-acceso-limites` debe mostrar `PedidosApp/settings.py`, `PedidosApp/urls.py`, `.env.example`, `pedidos/limite_acceso.py`, `pedidos/forms.py`, `pedidos/senales.py`, `pedidos/admin.py`, `pedidos/models.py`, `pedidos/migrations/0009_acceso_bloqueado.py`, `registration/login.html`, pruebas y documentos. **No** debe mostrar `requirements.txt`, `pedidos/views.py` ni `pedidos/static/`.
3. **`.env` del servidor, antes del checkout** (3.1 bis, pestaña **Files**): agrega **solo** esta línea, de medición:

   ```
   ACCESO_FALLOS_POR_DIRECCION=3
   ```

   No agregues `ACCESO_PROXIES_CONFIABLES` todavía. El código anterior ignora la variable. Comprueba: `grep -c '^ACCESO_FALLOS_POR_DIRECCION=3$' .env` → `1`.
4. **Checkout** (3.2): `git fetch origin --tags`, `git checkout v4.10-acceso-limites` y `git describe` → `v4.10-acceso-limites`.
5. **Plan, revisión y migración, antes del Reload** (3.4 y 3.7). **Agregado el 2026-11-22:** en una consola nueva, activa primero el entorno virtual (`source "$VENV/bin/activate"`, 3.1) y solo después corre `manage.py`. El 2026-11-21 a las 23:12, un checkout en una consola sin el entorno dio `ModuleNotFoundError` y hubo que volver a `v4.9-sanitizacion-html` sin migrar.

   ```bash
   python manage.py migrate --plan
   python manage.py check --deploy
   python manage.py migrate
   python manage.py showmigrations pedidos
   ```

   - `--plan` debe listar **solo** `pedidos.0009_acceso_bloqueado` con `Alter field tipo on registroevento`. Si lista otra cosa, **no migres**: vuelve al checkout de `v4.9-sanitizacion-html`.
   - `check --deploy`: solo W005 y W021. Si sale `ImproperlyConfigured` (por ejemplo, una variable `ACCESO_` mal escrita), corrige el `.env` y repite; **no recargues** mientras tanto.
   - `migrate` debe terminar en `Applying pedidos.0009_acceso_bloqueado... OK` y `showmigrations`, en `[X] 0009_acceso_bloqueado`.
6. **UN solo Reload**, con `DESDE_CL` calculado, mostrado y validado en la misma consola justo antes (igual que 3.14 B, paso 6) y confirmado con «Detectar reinicios de uWSGI» (3.6): **una** línea `Starting uWSGI`. Anota su hora.
7. **Verificaciones del mismo día (RDA-021):**
   1. Entra con tu contraseña correcta: panel sin 500. Con la sesión abierta, `/accounts/login/` te lleva al panel.
   2. Sube una imagen de referencia de menos de 5 MB a un pedido de prueba y otra de más de 5 MB: la primera se guarda; la segunda muestra el mensaje y no se guarda. **No** intentes restaurar archivos en producción.
   3. Registros desde el último `Starting uWSGI`, sin filtro por fecha (3.12 B, paso 6.3): `coincidencias desde el arranque: 0`. Cuéntalo **después** de C.

#### C. Medición de la dirección real (obligatoria, el mismo día, justo después de B; hazla cuando nadie más esté usando la aplicación)

Con `ACCESO_PROXIES_CONFIABLES` sin definir, la aplicación usa `REMOTE_ADDR`. Esta prueba dice si `REMOTE_ADDR` es tu conexión o la del proxy. Usa **un nombre de usuario que no exista** (por ejemplo `medicion-0408`), nunca tu cuenta real.

1. **Desde tu red (computador):** en `/accounts/login/`, `medicion-0408` con cualquier contraseña, **3 veces**. Al cuarto intento debe salir «Acceso bloqueado por 15 minutos». Si no sale, detente: el contador por conexión no está funcionando; avisa sin cambiar nada.
2. **Desde otra red (teléfono con datos móviles, wifi apagado):** entra a `/accounts/login/` con tu usuario y contraseña correctos.
   - **Entra:** `REMOTE_ADDR` es la dirección real de cada persona. Valor final: `ACCESO_PROXIES_CONFIABLES` sin definir (o `0`).
   - **Dice «Acceso bloqueado»:** `REMOTE_ADDR` es la del proxy, la misma para todos. Valor final: `ACCESO_PROXIES_CONFIABLES=1`.
   - Anota cuál de los dos pasó (es la evidencia que cierra la verificación 3 de la iteración).
3. **Valores finales en el `.env`:** cambia `ACCESO_FALLOS_POR_DIRECCION=3` por `ACCESO_FALLOS_POR_DIRECCION=20` y, solo si en C.2 saliste bloqueado, agrega `ACCESO_PROXIES_CONFIABLES=1`. Comprueba con `grep -E '^ACCESO_' .env`. **Resultado del 2026-11-21 (dicho):** en C.2 salió bloqueado, así que el `.env` final de producción lleva **ambas** variables: `ACCESO_FALLOS_POR_DIRECCION=20` y `ACCESO_PROXIES_CONFIABLES=1`. Consérvalas en los despliegues siguientes.
4. **Reload de ajuste** (uno, con `DESDE_CL` y 3.6; una línea `Starting uWSGI`). Borra además todos los contadores de la prueba.
5. **Comprobación** (solo si pusiste `ACCESO_PROXIES_CONFIABLES=1`): ~~repite C.1 con `medicion-0408` **20 veces** desde tu red (bloquea al intento 21) y luego C.2 desde el teléfono: **debe entrar**.~~ **Corregido el 2026-11-22:** desde tu red, 20 intentos, **cada uno con un nombre inexistente distinto** (`medicion-0408-01` a `medicion-0408-20`) y cualquier contraseña. El 20.º todavía dice «Credenciales incorrectas»; el 21.º, con otro nombre inexistente (`medicion-0408-21`), dice «Acceso bloqueado por 15 minutos». Luego C.2 desde el teléfono: **debe entrar**. Los nombres son distintos porque con un mismo nombre el bloqueo por usuario corta al 5.º fallo, antes de `authenticate()`, y los intentos bloqueados ya no suman al contador por dirección: nunca se llegaría a 20. (C.1 no tiene ese problema: 3 fallos con un nombre no alcanzan el límite de 5 por usuario.) Si sale bloqueado, `X-Forwarded-For` no trae lo esperado: pon `ACCESO_FALLOS_POR_DIRECCION=0`, Reload y avisa al agente. Tu red queda bloqueada 15 minutos: espera (sin otro Reload).
6. **Falsificación de la cabecera:** la prueba automatizada `FalsificacionTests` comprueba que cambiar lo que el cliente escribe a la izquierda de `X-Forwarded-For` no evita el bloqueo. **No se repite en producción** (enviar cabeceras propias exige un cliente HTTP con token CSRF); queda como diferencia anotada respecto de la verificación 3 (c) de la iteración.
7. Admin → Registro de eventos: hay eventos «Acceso bloqueado» de la medición (uno por bloqueo). Se quedan; se purgan con la retención de 365 días.

#### D. Retroceso

- **Si el bloqueo afecta a todos:** `ACCESO_FALLOS_POR_DIRECCION=0` en el `.env` y Reload. No hace falta volver el código ([desbloqueo-de-acceso](desbloqueo-de-acceso.md), punto 3).
- **Si hay que volver el código:** `retroceso.md`, caso 2 (rige también para Clase 1), a `v4.9-sanitizacion-html`. La `0009` es Clase 1 y MySQL no cambió: revertirla es **opcional**. Si lo haces, **antes** de volver el código: `python manage.py migrate pedidos 0008` (debe decir `Unapplying pedidos.0009_acceso_bloqueado... OK`). Después, checkout de `v4.9-sanitizacion-html` y Reload. Las variables `ACCESO_` pueden quedarse: el código anterior las ignora.
- Los eventos `acceso_bloqueado` ya escritos quedan en la tabla y el admin los muestra sin nombre legible del tipo. No dañan nada.
- **Si los datos se dañaran** (no se espera: la iteración no escribe datos de negocio): caso 3 con el respaldo de B.1.

### 3.16 Despliegue de la 04-09 (`v4.11-csp-observacion`): cabecera de observación

La 04-09 agrega `Content-Security-Policy-Report-Only` a todas las respuestas, **solo para observar**: no bloquea nada ([politica-de-contenido](politica-de-contenido.md)). Toca `settings.py` (un middleware, `CSP_OBSERVACION` y `SECURE_CSP_REPORT_ONLY`) y `.env.example`. **Sin migraciones, sin `pip` y sin `collectstatic`.** Va **antes** que la 14-04 (decisión del desarrollador, 2026-11-22). Retroceso: `v4.10-acceso-limites`.

#### A. Antes (en tu PC)

1. Revisión manual en la réplica: hecha (2026-11-27, dicha; iteración 04-09, «Ejecución y revisión manual»).
2. `python manage.py test pedidos` → `Ran 461 tests`, `OK (expected failures=3)`.

#### B. Orden del despliegue

1. **Respaldo de producción ANTES del checkout**, con `v4.10-acceso-limites` todavía activo, igual que en 3.13 B, paso 1: `VÁLIDO` (19 de 19), `RESULTADO: CUMPLE D2` y `0`. Anota el nombre, el tamaño y el SHA-256. Es el respaldo de rutina: no hay migración ni datos.
2. **Etiqueta** anotada `v4.11-csp-observacion` sobre el commit de la 04-09 y `git push` de la etiqueta (sección 1). Antes, en el PC, `git diff --stat v4.10-acceso-limites v4.11-csp-observacion` debe mostrar `PedidosApp/settings.py`, `.env.example`, `pedidos/tests/test_csp.py` y documentos. **No** debe mostrar `requirements.txt`, `pedidos/migrations/`, plantillas, `pedidos/static/` ni `views.py`.
3. **`.env` del servidor:** no hace falta agregar nada (`CSP_OBSERVACION` sin definir = activa). **Conserva** `ACCESO_PROXIES_CONFIABLES=1` y `ACCESO_FALLOS_POR_DIRECCION=20` (3.15 C.3); compruébalo con `grep -E '^ACCESO_' .env` → las dos líneas. Si falta `ACCESO_PROXIES_CONFIABLES=1`, 20 fallos de cualquiera bloquean a todos: agrégala antes del Reload. Comprueba también que no haya un `CSP_OBSERVACION=False` olvidado: `grep -c '^CSP_OBSERVACION' .env` → `0`.
4. **Checkout** (3.2), en una consola con el entorno virtual activo (3.15 B.5): `git fetch origin --tags`, `git checkout v4.11-csp-observacion` y `git describe` → `v4.11-csp-observacion`.
5. **Revisión, antes del Reload:** `python manage.py migrate --plan` → `No planned migration operations.`; `python manage.py check --deploy` → solo W005 y W021 (la política no agrega advertencias). Si sale otra cosa, no recargues.
6. **UN solo Reload**, con `DESDE_CL` calculado, mostrado y validado en la misma consola justo antes (3.14 B, paso 6) y confirmado con «Detectar reinicios de uWSGI» (3.6): **una** línea `Starting uWSGI`. Anota su hora.
7. **Verificaciones del mismo día (RDA-021):**
   1. Abre `/accounts/login/` con `F12`, pestaña **Red**: la respuesta del documento trae `Content-Security-Policy-Report-Only` (confirma que el proxy de PythonAnywhere no la quita) y **no** trae `Content-Security-Policy`. Anota si trae también `Strict-Transport-Security` y `X-Frame-Options: DENY`.
   2. Entra y abre el panel: en la consola aparecen mensajes `[Report Only]`; el sitio se ve y funciona igual (estilos, editor, selectores).
   3. Registros desde el último `Starting uWSGI`, sin filtro por fecha (3.12 B, paso 6.3): `coincidencias desde el arranque: 0`. Cuéntalo **después** de usar las pantallas y anota la hora del conteo.

#### C. Retroceso

- **Por variable (sin tocar el código):** `CSP_OBSERVACION=False` en el `.env` y **un** Reload; confirma en la pestaña Red que la cabecera desapareció ([politica-de-contenido](politica-de-contenido.md)). No deja memoria en el navegador: rige desde la siguiente carga.
- **Por etiqueta:** `retroceso.md`, caso 1 (sin migraciones): checkout de `v4.10-acceso-limites` y Reload. Las variables `ACCESO_` se quedan.
- No hay datos que deshacer.

### 3.17 Despliegue de la 14-04 (`v14.3-rut-y-folio`): migraciones, estáticos y paso único del folio

La 14-04 agrega `Cliente.rut` (obligatorio, los existentes reciben `00.000.000-0`) y el folio de cotización (tabla `pedidos_secuenciafolio` y columna `folio`), con las migraciones `0010_rut_y_folio` (Clase 2), `0011_folio_igual_id` (datos) y `0012_folio_unico` (solo el índice único, Clase 2). Cambia `index.js`: lleva `collectstatic`. Sin `pip`. El paso a paso con las tablas que se anotan está en [evidencia-14-04](../../_planificacion/10_epicas/epica-14-mantenimiento/evidencia-14-mantenimiento/evidencia-14-04.md).

**Estado (2026-11-28): desplegada** (`v14.3-rut-y-folio`, `d8be534`, sección 5), sin retroceso. La sección se conserva como registro.

#### A. Antes (en tu PC)

1. Ensayo en la réplica (evidencia, parte A2): respaldo de la réplica, `migrate`, conteos, reversa de la `0011` y paso único ensayado.
2. `python manage.py test pedidos` → `OK (expected failures=3)` con la cuenta de la evidencia (dato 3).
3. Avisos: el dueño, avisado de no crear clientes ni cotizaciones durante la actualización; hora de poco uso (aviso 1, opción A).

#### B. Orden del despliegue

1. **Respaldo de producción ANTES del checkout**, con `v4.11-csp-observacion` activo. Es de **19 tablas**: con el script de 20 da `NO VÁLIDO` por `pedidos_secuenciafolio`, así que se verifica con la versión de `v4.11` (`respaldo.md`, nota «Desde la 14-04»): `VÁLIDO` (19 de 19), `RESULTADO: CUMPLE D2` y `0`. **Obligatorio.**
2. **Etiqueta** `v14.3-rut-y-folio` y `git push` (sección 1).
3. **Checkout** (3.2): `git fetch origin --tags` y `git checkout v14.3-rut-y-folio`; nunca `git pull`.
4. **`python manage.py collectstatic --noinput`** (cambia `index.js`).
5. **Revisión:** `migrate --plan` → solo `0010`, `0011` y `0012`; `check --deploy` → solo W005 y W021. Si sale otra cosa, no migres: `git checkout v4.11-csp-observacion`.
6. **`python manage.py migrate`** y `showmigrations pedidos` con `[X]` en las tres. La ventana con el código viejo cargado va de aquí al Reload: hazla corta.
7. **Paso único del folio**, antes de crear cualquier cotización, en `python manage.py shell`:

   ```python
   from pedidos.paso_unico_folio import fijar_inicio_folio
   ok, texto = fijar_inicio_folio(1000)
   print(texto)
   ```

   Debe decir `HECHO: contador de folios de cotización, antes: <mayor folio>; después: 999. …`. Si dice `NEGADO`, no sigas: alguna cotización ya tiene folio ≥ 1000; decide el desarrollador. El número 1000 solo se escribe aquí (D4).
8. **UN solo Reload**, con `DESDE_CL` (3.14 B, paso 6) y una sola línea `Starting uWSGI` (3.6). Después, `Ctrl+F5` en el navegador.
9. **Respaldo posterior**: `VÁLIDO` con **20 de 20** con el script actual.
10. **Verificaciones del mismo día (RDA-021):** evidencia, parte C. La cotización de prueba se borra **antes** que su cliente de prueba (`PROTECT`) y el paso 7 se vuelve a correr (antes `1000`, después `999`; aviso 2, opción C). Registros desde el último `Starting uWSGI` con el conteo de 3.12 B, paso 6.3, que incluye `IntegrityError`.

#### C. Retroceso

- `retroceso.md`, **con restauración del respaldo previo** (hay migraciones con datos y una tabla nueva), y checkout de `v4.11-csp-observacion`. La alternativa `migrate pedidos 0009` deshace las tres (la `0011` tiene reversa) pero **borra los RUT y folios escritos después del despliegue**: decide el desarrollador (evidencia, parte D).

### 3.18 Despliegue de la 14-05 (`v14.4-fecha-entrega`): formato de la fecha y estáticos

La 14-05 corrige AUD-05-026 (al editar un pedido, el campo «Fecha de Entrega» se pintaba `dd/mm/aaaa`, el navegador lo descartaba y guardar sin tocarlo dejaba la fecha en `None`) y AUD-05-025 (ícono del calendario casi invisible en modo oscuro). Cambia `pedidos/forms.py` y `pedidos/static/pedidos/css/index.css`: **sin migraciones y sin `pip`, con `collectstatic`**. Sin ventana entre `migrate` y el Reload: no hay `migrate`, así que no hace falta pedir al dueño que no cree datos. El paso a paso con las tablas que se anotan está en [evidencia-14-05](../../_planificacion/10_epicas/epica-14-mantenimiento/evidencia-14-mantenimiento/evidencia-14-05.md). Retroceso: `v14.3-rut-y-folio`.

**Estado (2026-11-28): desplegada** (`v14.4-fecha-entrega`, `5e174a7`, un solo «Starting uWSGI» a las 22:00:26, hora de Chile), sin retroceso; día 0 correcto (dicho); iteración **Terminada · verificada en producción** el 2026-11-28 (~~pendiente de cierre~~). Sección 5. La sección se conserva como registro. **Nota:** el diff del paso B.2 trajo además el equipamiento de Playwright MCP (RDA-025); ver «Avisos» de la evidencia.

#### A. Antes (en tu PC)

1. `python manage.py test pedidos` → la cuenta de la evidencia (A1), `OK (expected failures=3)`; `makemigrations --check --dry-run` → `No changes detected`.
2. Revisión de la réplica (puerto 8000, datos reales; no la hace el agente): un pedido real con fecha aparece **lleno** al editar (sin guardar) y el ícono del calendario se distingue en modo oscuro.

#### B. Orden del despliegue

1. **Respaldo de producción ANTES del checkout**, con `v14.3-rut-y-folio` activo, como en 3.16 B paso 1 (respaldo de rutina): `VÁLIDO` con **20 de 20** (script vigente), `RESULTADO: CUMPLE D2` y `0`. Anota nombre, tamaño, SHA-256 y la hora de la rotación en `error.log` (UTC), anterior al checkout. **No hay respaldo posterior:** no cambia el esquema ni se migran datos.
2. **Etiqueta** anotada `v14.4-fecha-entrega` y `git push` (sección 1). Antes, en el PC, `git diff --stat v14.3-rut-y-folio HEAD` debe mostrar `pedidos/forms.py`, `pedidos/static/pedidos/css/index.css`, `pedidos/tests/ayudas.py`, `pedidos/tests/test_fechas.py` y documentos. **No** debe mostrar `requirements.txt`, `pedidos/migrations/`, `pedidos/models.py`, `PedidosApp/settings.py`, plantillas ni `index.js`.
3. **Checkout** (3.2): `git fetch origin --tags` y `git checkout v14.4-fecha-entrega`; nunca `git pull`. `git describe` → `v14.4-fecha-entrega`.
4. **`python manage.py collectstatic --noinput`** (cambia `index.css`): se espera `1 static file copied`.
5. **Revisión, antes del Reload:** `python manage.py migrate --plan` → `No planned migration operations.`; `python manage.py check --deploy` → solo W005 y W021. Si sale otra cosa, no recargues: `git checkout v14.3-rut-y-folio`.
6. **UN solo Reload**, con `DESDE_CL` calculado, mostrado y validado en la misma consola justo antes (3.14 B, paso 6) y confirmado con «Detectar reinicios de uWSGI» (3.6): **una** línea `Starting uWSGI`. Anota su hora. Después, `Ctrl+F5` en cada equipo (el CSS queda en la memoria del navegador).
7. **Verificaciones del mismo día (RDA-021):** evidencia, parte C. Con un **cliente de prueba** creado antes (RUT sintético `11.111.111-1`): un pedido de prueba con fecha, su edición con la fecha **llena**, guardar sin tocarla y ver la misma fecha en el detalle; el ícono del calendario visible en modo oscuro; reabrir el pedido de prueba; borrar los dos pedidos y **después** el cliente de prueba (`PROTECT`). **No se crea una cotización de prueba:** consumiría un folio. Registros desde el último `Starting uWSGI` con el conteo de 3.12 B, paso 6.3, contado **después** de usar las pantallas.

#### C. Retroceso

- `retroceso.md`, **caso 1** (sin migraciones): `git checkout v14.3-rut-y-folio`, **`python manage.py collectstatic --noinput`** (cambió un estático), `python manage.py check` y un Reload. Regla (D7 de la iteración): se retrocede si editar un pedido con fecha **la deja vacía al guardar**, si `/pedido/editar/<id>/` responde `5xx` o si algún formulario queda roto o ilegible en modo oscuro.
- No hay datos que deshacer ni respaldo que restaurar. Las fechas guardadas con el arreglo son datos válidos. Al retroceder vuelve el defecto de AUD-05-026: el campo se pinta vacío al editar.

### 3.19 Despliegue de la 06-01 (`v6.1-fechas-locales`): fechas de Chile, métricas diarias y limpieza de `HistorialBD`

La 06-01 corrige AUD-02-003 (el día y el mes de «hoy» se calculaban en UTC), AUD-01-006 (el registro de métricas insertaba una fila por visita en las últimas horas del día) y AUD-02-007 (`TruncMonth` en el gráfico anual). Cambia `pedidos/views.py`, `pedidos/utils.py` y `pedidos/models.py:242` (sin migración), agrega dos órdenes de gestión (`mantencion_diaria`, manual, y `limpiar_historial_bd`) y **borra filas de `HistorialBD`**: por eso el respaldo previo es obligatorio. **Sin migraciones, sin `pip` y sin `collectstatic`.** El paso a paso con las tablas que se anotan está en [evidencia-06-01](../../_planificacion/10_epicas/epica-06-mantencion-respaldos/evidencia-06-mantencion-respaldos/evidencia-06-01.md). Retroceso: `v14.5-abono-edicion` (`a9c2c93`).

**Estado (2026-12-03): desplegada** (`v6.1-fechas-locales`, `83b7988`, un solo «Starting uWSGI» a las 20:55:03, hora de Chile), sin retroceso; iteración **Terminada** el 2026-12-03 por instrucción expresa del desarrollador (excepción a `AGENTS.md`, sección 10, paso 8). Sección 5. La sección se conserva como registro.

#### A. Antes

1. En tu PC: `python manage.py test pedidos` → 592 pruebas, `OK`, sin fallos esperados; `makemigrations --check --dry-run` → `No changes detected`.
2. En la réplica (puerto 8000, `manzagrafica_replica`): respaldo de la réplica con `scripts/verificar_respaldo.py`; `python manage.py limpiar_historial_bd` (ensayo, solo cuenta); luego `--ejecutar` y el ensayo de nuevo (`sobrantes: 0`). Resultado del 2026-12-03: 229 filas, 144 días de Chile, 85 sobrantes; borradas 85, quedan 144.

#### B. Orden del despliegue

1. **Respaldo de producción ANTES del checkout**, con `v14.5-abono-edicion` activo, como en 3.18 B paso 1: `VÁLIDO` con **20 de 20**, `RESULTADO: CUMPLE D2` y código `0`. Anota nombre, tamaño, SHA-256 y la hora de la rotación en `server.log`, anterior al checkout.
2. Checkout de la etiqueta como en 3.2. Antes del Reload, el diff de `requirements.txt`, migraciones y estáticos debe salir **vacío**; `migrate --plan` sin operaciones; `check --deploy` solo W005 y W021.
3. **Un solo Reload** y una sola línea `Starting uWSGI` (3.6). No hay `migrate`, así que no hace falta pedir al dueño que no cree datos.
4. **Limpieza en la consola de PythonAnywhere** (con `venv` activo, en `/home/manzagrafica/ManzagraficaPedidosApp`): `python manage.py limpiar_historial_bd` (ensayo; debe parecerse a la réplica); si es razonable, `python manage.py limpiar_historial_bd --ejecutar` y de nuevo el ensayo (`sobrantes: 0`). Si el modo real informa «Resultado inesperado», no borró nada (transacción): detente. Anota la CPU usada (de los 100 s diarios de la consola).
5. **Día 0:** panel dos veces (como mucho una fila más, la del día de Chile), trabajo semanal, estadísticas de pedidos (gráfico con datos) y de pagos sin errores, y el formulario de «Nueva cotización» con la fecha de hoy (sin guardar). Cuenta los errores del registro **después** de usar las pantallas.
6. **Chequeo final, al terminar todo el uso del navegador** (consola de PythonAnywhere): `python manage.py limpiar_historial_bd` (ensayo, solo cuenta) debe seguir sin sobrantes, y `grep -c nivel=ERROR` sobre `server.log` no debe subir respecto del conteo previo. Resultado del 2026-12-03, ~21:34 de Chile (00:34 UTC en la consola; el último uso del navegador fue a las 21:06): **144 filas, 144 días de Chile, 0 sobrantes**, y **5** `ERROR`, igual que antes del uso. La hora de `server.log` (21:03:52) coincidió con la consola en UTC (00:03): Chile estaba en UTC−3. No consta la hora de las dos visitas al panel del día 0.

#### C. Retroceso

- `retroceso.md`, **caso 1** (sin migraciones, sin estáticos): `git checkout v14.5-abono-edicion` y un Reload. Se retrocede ante un 5xx en las pantallas tocadas o cifras incoherentes.
- La limpieza borró de más: **caso 3** (restaurar el respaldo del paso 1), decisión del desarrollador con los conteos a la vista; `HistorialBD` es una tabla técnica y quizá no convenga restaurar toda la base si el negocio siguió operando.
- Al retroceder vuelve el defecto de las fechas en UTC, pero las filas ya limpiadas no se recuperan sin el respaldo.

### 3.20 Despliegue de la 07-01 (`v7.1-vistas-modulos`): vistas en un paquete por dominio

La 07-01 convierte `pedidos/views.py` en el paquete `pedidos/views/` (un módulo por dominio más `comun.py`), **sin cambiar el comportamiento**: mismas rutas, mismos nombres, mismas respuestas y la misma línea de registro (`registrador=pedidos.views`). No cambia modelos, plantillas, estáticos ni dependencias. **Sin migraciones, sin `pip`, sin `collectstatic` y sin respaldo previo obligatorio** (el de los días 1 y 15 sigue su curso). Se despliega **después del 2026-12-15** (D4 de la iteración). Detalle en [iteración 07-01](../../_planificacion/10_epicas/epica-07-arquitectura-codigo/iteracion-07-01-modularizacion-de-las-vistas.md). Retroceso: `v6.4-modulo-bd`.

~~**Estado (2026-12-07): ejecutada en local, sin desplegar.**~~ **Estado (2026-12-15): desplegada como `v7.1-vistas-modulos` y `Terminada`, con una salvedad:** `importtime` de `pedidos.views` en el servidor dio 56,1 ms acumulados (una corrida), sobre los 50 ms de las medidas locales. Resultado en la sección 5 y en [bitacora-07-01-despliegue](../../_planificacion/99_bitacora/epica-07-arquitectura-codigo/bitacora-07-01-despliegue.md).

#### A. Antes (en tu PC)

1. `python manage.py test pedidos` en verde; `makemigrations --check --dry-run` → `No changes detected`.
2. `git log --oneline v6.4-modulo-bd..main`: revisa todo lo que viaja con la etiqueta (D4: si un arreglo de la Épica 14 entró a `main`, viaja junto).

#### B. Orden del despliegue

1. Checkout de la etiqueta como en 3.2. El diff de `requirements.txt`, migraciones y estáticos contra `v6.4-modulo-bd` debe salir **vacío**.
2. En la consola, desde `/home/<usuario>/<carpeta del proyecto>` con el entorno activo: `git describe --tags` → `v7.1-vistas-modulos` y `git status --short` **vacío**.
3. Que Python ve el paquete: `python -c "import django, os; os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'PedidosApp.settings'); django.setup(); import pedidos.views as v; print(v.__file__)"` debe terminar en `pedidos/views/__init__.py`.
4. `python -X importtime manage.py check 2>&1 | grep -E 'pedidos\.views'`: ~~la línea `pedidos.views` (acumulado, segunda columna, en microsegundos) bajo 50.000. Referencia local: 19,9 ms.~~ **(2026-12-15, alineado con la iteración 07-01)** ningún módulo de `pedidos.views` pasa de 50 ms acumulados (segunda columna, en microsegundos: 50.000). Referencia local de la suma del paquete: 19,9 ms. **Nota del día 0:** en el servidor, la línea `pedidos.views` (la suma del paquete) dio **56.065 µs** en una corrida, con `panel` en 36.559 µs: ningún módulo pasa de 50 ms, pero la suma sí. El umbral de 50 ms viene de las medidas **locales**; no se había medido en producción y por eso la suma del paquete no es comparable con él [inferido]. Cuenta para los 100 s diarios de CPU de la consola.
5. **Un solo Reload** y una sola línea `Starting uWSGI` (3.6).
6. **Día 0:** con el comando de `arranque-en-frio.md`, sección 5, un `Starting uWSGI` con una `aplicacion_lista` y su `ready_in`. `aplicacion_lista` **no** mide la carga de las vistas, así que no debería moverse frente a la referencia (~~0,33 s del 2026-12-01~~ **(2026-12-15)** esa era una sola muestra y quedó vieja: los arranques sin despliegue del 12-09, 12-13 y 12-14 dieron 0,49, 0,60 y 0,69 s, y el día 0 de la 07-01 dio 0,56 s; ver [arranque-en-frio.md](arranque-en-frio.md), 2.5). Abre el panel, un pedido, una cotización, pagos, estadísticas y la pantalla de la base de datos. En `server.log`, las líneas de la aplicación siguen diciendo `registrador=pedidos.views`, nunca `pedidos.views.<módulo>`. Cuenta los `nivel=ERROR` antes y después del uso.
7. Cierra el día 0 antes de la fecha de «Run until» de la web app (~~2027-01-01 o 2027-01-03, sin verificar: toma la más temprana~~ **2027-01-15** [dicho por el desarrollador, 2026-12-15: renovada ese día; antes marcaba el 7 ENE 2027]; **aclaración [inferido]:** 2027-01-01 y 2027-01-03 no eran fechas equivocadas: el botón fija «1 month from today», así que 2027-01-01 y 2027-01-03 eran, con alta probabilidad, el resultado de las renovaciones del 12-01 y del 12-03; de una del 12-07 no hay recuerdo y no se afirma) o renueva antes.

#### C. Retroceso

- `retroceso.md`, **caso 1** (sin migraciones, sin estáticos): `git checkout v6.4-modulo-bd` y un Reload. Se retrocede ante un 5xx en cualquier pantalla o una línea `registrador=` distinta de `pedidos.views`.
- Después del checkout, `git status --short` debe quedar vacío. Si queda una carpeta `pedidos/views/` con solo `__pycache__/`, no rompe nada (Python prefiere `views.py` a una carpeta sin `__init__.py`), pero puedes borrarla para no confundirte [inferido].
- Si un arreglo urgente viajó junto (D4), el retroceso también lo quita: vuelve a aplicarlo después.

### 3.21 Despliegue de la 07-02 (`v7.2-servicios-selectores`): servicios y selectores

La 07-02 (bloques A a E) saca la lógica de negocio de las vistas a `pedidos/services/` (lo que escribe, con las transacciones) y `pedidos/selectors/` (lo que lee), **sin cambiar el comportamiento**: mismas rutas, mismas respuestas, mismas consultas por pantalla, mismos eventos y las mismas fronteras transaccionales. Elimina `pedidos/consultas.py` (`con_saldos` pasó a `selectors/pedidos.py`). No cambia modelos, estáticos ni dependencias; la plantilla `respaldar_bd.html` solo cambia un comentario. **Sin migraciones, sin `pip`, sin `collectstatic` y sin respaldo previo obligatorio** (el de los días 1 y 15 sigue su curso). El **bloque F** (AUD-02-015, cantidades con `Decimal`) es **otro despliegue**, `v7.3-cantidades-decimal` (D6 de la iteración), con su propia sección. Detalle en [iteración 07-02](../../_planificacion/10_epicas/epica-07-arquitectura-codigo/iteracion-07-02-capa-de-servicios-y-selectores.md). Retroceso: `v7.1-vistas-modulos`.

**Estado (2026-12-16, tarde): la 07-02 está `Terminada`: los bloques A a E (esta sección, `v7.2-servicios-selectores`) y el bloque F (3.22, `v7.3-cantidades-decimal`) están desplegados y verificados en producción.** ~~**Estado (2026-12-16, tras la primera escritura real): En curso: bloques A a E Terminados y verificados en producción (v7.2, 2026-12-16); falta el bloque F (`v7.3-cantidades-decimal`).** La 07-02 incluye el bloque F, así que **NO pasa a `Terminada`**.~~ La primera escritura real ocurrió: la consulta de las 12:01 [consola] da 2 eventos `pedido_creado` desde el Reload (11:41:02 y 11:59:25, hora de Chile), 2 pedidos con `fecha_solicitud` desde el Reload, 1 pago (probablemente el abono de una de las creaciones [inferido]; no hubo evento de pago aparte) y 0 cotizaciones, con **0 `nivel=ERROR` desde el Reload**. El desarrollador dijo haber visto 3 pedidos nuevos [dicho]: solo 2 constan y no se concilia. **Observado en producción:** `crear_pedido` (dos veces, con su evento). ~~**No observado:** editar, eliminar, duplicar, cambiar estado, conversión de cotización y pagos sueltos; solo los cubren las pruebas.~~ **(Actualizado el 2026-12-16, tarde, con el día 0 de la `v7.3` [consola])** el servidor, ya con la `v7.2` y luego con la `v7.3`, registró en el día 12 `pedido_creado`, **15 `pedido_estado_cambiado`** (cambiar estado), **1 `pedido_eliminado`** (a las 16:45:29: la primera observación de `eliminar_pedido`) y **1 `pago_registrado`** (un pago suelto), todo sin un `nivel=ERROR` nuevo; esos servicios no cambian entre las dos etiquetas [derivado del diff]. **Sigue sin observar:** editar un pedido o una cotización, duplicar, convertir una cotización y una cotización con decimales; solo los cubren las pruebas. ~~**Estado (2026-12-16, mañana): desplegada como `v7.2-servicios-selectores`; día 0 hecho en lecturas; falta la primera escritura real** (la hace el dueño del negocio, [dicho]); **hasta entonces la 07-02 NO pasa a `Terminada`**~~ Resultado en la sección 5 y en [bitacora-07-02-despliegue](../../_planificacion/99_bitacora/epica-07-arquitectura-codigo/bitacora-07-02-despliegue.md). ~~**Estado (2026-12-15): ejecutada en local, sin desplegar** (bloques A a E; `En revisión`).~~ **Aviso sobre `check --deploy` en el PC (2026-12-16):** con `DEBUG=False` en local sale con `W004`, `W008`, `W009`, `W012` y `W016` [dicho]. **No cuentan:** el `check --deploy` que cuenta es el del servidor (así se registró en el despliegue de la 06-04, con las mismas cinco advertencias locales). ~~Esta vez **no se informó** la salida de `check --deploy` del servidor: no queda constancia de que sea solo `W005` y `W021`, como en la 07-01.~~ **(Corregido el 2026-12-16, 12:01 [consola])** el `check --deploy` del servidor dio solo `W005` y `W021`, como en la 07-01. Los criterios de B (pasos 1 a 8) siguen como estaban.

#### A. Antes (en tu PC)

1. `python manage.py test pedidos` en verde (1.039 pruebas y 2 omitidas medidas el 2026-12-15; vuelve a contarlas); `makemigrations --check --dry-run` → `No changes detected`; `check` sin problemas.
2. `git log --oneline v7.1-vistas-modulos..main`: revisa todo lo que viaja con la etiqueta. Si una iteración de la Épica 14 entró a `main`, viaja junto.
3. Los diffs de `requirements.txt`, `pedidos/migrations` y `pedidos/static` contra `v7.1-vistas-modulos` deben salir **vacíos**.

#### B. Orden del despliegue (con el día 0 sin escrituras, D9 de la iteración)

1. **`importtime` ANTES, en la consola del servidor, con `v7.1-vistas-modulos` todavía desplegada:** tres corridas de `python -X importtime manage.py check 2>&1 | grep -E 'pedidos\.(views|services|selectors|forms)'`. Anota, de cada corrida, el acumulado (segunda columna, en microsegundos) de `pedidos.views` y de `pedidos.forms` (referencia que no cambia), y saca la mediana. Cada corrida cuenta para los 100 segundos diarios de CPU de la consola.
2. Checkout de la etiqueta como en 3.2. Los diffs de requisitos, migraciones y estáticos contra `v7.1-vistas-modulos` salen **vacíos**.
3. `git describe --tags` → `v7.2-servicios-selectores` y `git status --short` **vacío**.
4. **`importtime` DESPUÉS, en la misma consola y el mismo día:** las mismas tres corridas, con la misma línea. **Criterio relativo (D10 de la iteración):** no hay un tope absoluto; se comparan las medianas de `pedidos.views` antes y después con `pedidos.forms` al lado, y se registran en la bitácora de despliegue. **Referencia local** (A/B, 9 corridas por árbol, [arranque-en-frio.md](arranque-en-frio.md), sección 3): 23,4 ms (v7.1) y 29,9 ms (07-02), **+6,5 ms (+28 %)**. ~~En el servidor, la 07-01 midió ≈ 2,8 veces lo local (56,1 ms contra 19,9 ms), así que un aumento de ≈ 18 ms allá no sería sorpresa [inferido].~~ **(Corregido el 2026-12-16: ese «≈ 18 ms esperado» no tenía base.** El factor 2,8 salió de una sola corrida fría de la 07-01 y la mediana de `v7.1` en el servidor hoy es 14,5 ms, menor que la local, 23,4 ms. Lo medido en el día 0 fue **+20,0 ms**, que equivale a ≈ 1,8 ms por módulo nuevo (11) contra ≈ 0,6 ms en local [inferido].) No bloquea (D10); se avisa (`AGENTS.md`, sección 11). **La 07-03 sumará módulos: habrá que medirlo en su día 0.**
5. **Un solo Reload** y una sola línea `Starting uWSGI` (3.6).
6. **Día 0, sin escribir:** con el comando de `arranque-en-frio.md`, sección 5, un `Starting uWSGI` con una `aplicacion_lista` y su `ready_in` (no se espera que `aplicacion_lista` cambie: las vistas, los servicios y los selectores se cargan en la primera petición). Abre el panel, la lista y el detalle de un pedido, la lista y el detalle de una cotización, la lista y el detalle de un pago, las estadísticas de pedidos y de pagos, el trabajo semanal, «Respaldar BD» y «Estadísticas BD». **No crees ni borres nada en producción** (un pedido de prueba gastaría un número visible y una cotización de prueba, un folio correlativo). En `server.log`, ~~toda línea de la aplicación sigue diciendo `registrador=pedidos.views`;~~ **ninguna** línea dice `pedidos.services` ni `pedidos.selectors`. **(Corregido el 2026-12-16)** esperar líneas `pedidos.views` era un error de la redacción: las vistas solo registran rechazos y errores, y las dos creaciones exitosas del día 0 no dejaron línea [inferido]; esa mitad del criterio solo se vería en un rechazo. Cuenta los `nivel=ERROR` antes y después del uso (referencia de la 07-01: 6 y 6; vuelve a contarlos).
7. **La primera escritura real del negocio** (crear un pedido, ingresar un pago, convertir una cotización…): observa que no aparezca un `nivel=ERROR` nuevo en `server.log` y que el resultado sea el de siempre. Si algo falla, retrocede.
8. Cierra el día 0 antes de la fecha de «Run until» de la web app (**2027-01-15** [dicho por el desarrollador, 2026-12-15]) o renueva antes.

#### C. Retroceso

- `retroceso.md`, **caso 1** (sin migraciones, sin estáticos): `git checkout v7.1-vistas-modulos` y un Reload. Se retrocede ante un 5xx en cualquier pantalla, una línea `registrador=` distinta de `pedidos.views` o un `nivel=ERROR` nuevo tras la primera escritura.
- Después del checkout, `git status --short` debe quedar vacío. Las carpetas `pedidos/services/` y `pedidos/selectors/` solo con `__pycache__/` no rompen nada (no tienen `__init__.py` en el árbol anterior y nadie las importa) pero puedes borrarlas para no confundirte [inferido].
- Si `v7.3-cantidades-decimal` ya está desplegada, su retroceso va a `v7.2-servicios-selectores`, no a `v7.1-vistas-modulos`.

### 3.22 Despliegue del bloque F de la 07-02 (`v7.3-cantidades-decimal`): cantidades con `Decimal`

El bloque F de la 07-02 (AUD-02-015) cambia **una sola función**: la cantidad de un ítem de pedido o de cotización se convierte con `a_decimal` (`pedidos/services/items.py`), con `Decimal`, y ya no con `float(...)`. Alcanza a las cuatro puertas que crean ítems: crear y editar pedido, crear y editar cotización. **Sin migraciones, sin `pip`, sin `collectstatic` y sin respaldo previo obligatorio** (el de los días 1 y 15 sigue su curso): no cambia modelos, vistas, plantillas, `index.js`, `forms.py` ni dependencias; `DecimalField(10, 2)` guarda lo mismo. Detalle en la [iteración 07-02](../../_planificacion/10_epicas/epica-07-arquitectura-codigo/iteracion-07-02-capa-de-servicios-y-selectores.md) (bloque F, pasos 22 a 25) y en la [bitácora de ejecución](../../_planificacion/99_bitacora/epica-07-arquitectura-codigo/bitacora-07-02-ejecucion.md) (pasada 5). Partida y retroceso: `v7.2-servicios-selectores`.

~~**Estado (2026-12-16): hecho en local; sin commit, etiqueta ni despliegue.**~~ **Estado (2026-12-16, tarde): desplegada como `v7.3-cantidades-decimal` y verificada en producción; el día 0 cerró con la primera escritura real con decimales.** Con esto la 07-02 pasa a `Terminada` (2026-12-16). El resultado va abajo, en la sección 5 y en la [bitácora de despliegue](../../_planificacion/99_bitacora/epica-07-arquitectura-codigo/bitacora-07-02-despliegue.md).

**Resultado del despliegue (2026-12-16, hora de Chile).** Origen: [consola] es lo que dio la consola o el `server.log` del servidor, que recibió el desarrollador y no el agente; [dicho] es lo que dijo el desarrollador.

- **Etiqueta y diff:** etiqueta anotada con objeto `e2ba7da` sobre el commit `50493a9`; partida `v7.2-servicios-selectores`. Sin migraciones, `pip` ni `collectstatic`: los diffs de `requirements.txt`, `pedidos/static` y `pedidos/migrations` salen vacíos. El diff de código dentro de `pedidos/` son 4 archivos (+269 −6), el mismo en el PC y en el servidor [dicho; el agente lo midió en local con `git`, solo lectura, y coincide]. La etiqueta trae 3 commits desde `v7.2-servicios-selectores`, todos de la 07-02 [medido por el agente].
- **Pruebas y `check --deploy`:** en el PC, 1.055 pruebas `OK`, 2 omitidas, 905 s [dicho]; `check --deploy` local con `W004`, `W008`, `W009`, `W012` y `W016` (no cuentan); **en el servidor, solo `W005` y `W021`** [consola].
- **Reload y arranque:** Reload a las 16:36:30 [consola]; un solo `Starting uWSGI`; `aplicacion_lista` **0,48 s** (`v7.2`: 0,28 s) y `ready_in=1s` (`v7.2`: 2 s); las consolas dieron de 0,17 a 0,35 s. Las diferencias caen dentro del rango de los arranques anteriores (0,28 a 0,69 s) y se leen como ruido [inferido]; no se esperaba que el cambio moviera el arranque.
- **Errores:** `nivel=ERROR` **27 antes y 27 después, 0 desde el Reload**; desde el Reload el único registrador es `pedidos.apps` [consola]: ninguna línea de `pedidos.views`, `django.request`, `pedidos.services` ni `pedidos.selectors`.
- **Pantallas, sin errores** [dicho]: panel, lista y detalle de pedido, lista y detalle de cotización y trabajo semanal.
- **Primera escritura con decimales (B.5):** `pedido_creado` a las 16:40:48 y la cantidad `1,125` quedó en **`1,13`** [consola], como siempre. El traspaso decía «1.3»: lo leo como un tipeo de `1,13` [inferido]; vale la consola.
- **Primera observación de `eliminar_pedido` en producción:** `pedido_eliminado` a las 16:45:29 [consola]; el dueño borró el pedido de prueba [dicho]. Sin errores.
- **Eventos del día (`v7.2` y `v7.3` juntas)** [consola]: 12 `pedido_creado`, 15 `pedido_estado_cambiado` y 1 `pago_registrado`.
- **CPU de la consola:** 4,73 s antes y 12,66 s después de las consolas [dicho]. Los 4,73 s son la misma cifra que el «después» de la mañana [derivado]; el contador sigue sin identificarse (pendiente de la 07-01).
- **Diferencia con 11 o más cifras significativas: aceptada por el desarrollador el 2026-12-16** [dicho]; queda la opción A, la hecha.
- **Sin observar en producción** (solo los cubren las pruebas): editar un pedido o una cotización, duplicar un pedido, convertir una cotización y una cotización con decimales. El encargo de cierre del 2026-12-16 pasa la 07-02 a `Terminada` con estas escrituras sin observar [dicho]: quedan como pendiente no bloqueante. Si alguna falla cuando ocurra, el retroceso es a `v7.2-servicios-selectores` (sección C).

**Qué cambia y qué no, medido en local [verificado]:**

- **Lo que se guarda es lo mismo, para todo valor de hasta 10 cifras significativas:** las 37 entradas de `test_cantidades_items.py` (sin editar) dan lo mismo por las cuatro puertas, y 241.600 entradas aleatorias comparadas contra la conversión anterior dan **0 diferencias** hasta 10 cifras. Las 24 filas nuevas de esa tabla se midieron también con `float` y pasan igual.
- **Lo único que cambia son los valores con 11 cifras significativas o más** (por ejemplo `1234567.8949`, o `3.1624659048e6`): con `float`, el campo redondeaba a 10 cifras y MySQL volvía a redondear a 2 decimales (un doble redondeo: `1234567.8949` se guardaba como `1234567.90`); ahora MySQL redondea una vez (`1234567.89`). Medido con MySQL real en las dos versiones. Ninguna cantidad real llega a tantas cifras; igualarlo exigiría reintroducir el `float`. Hay una prueba que lo fija (`CantidadConMasDeDiezCifrasTests`). **Diferencia aceptada por el desarrollador el 2026-12-16 [dicho].**
- **Un texto con un exponente de más de 18 cifras** (`"1e9999999999999999999999"`) pasa de la página 500 al aviso del formulario. Nadie lo manda (el navegador manda un número).
- **Lo que `float` hacía con los extremos se conserva:** `NaN`, `Infinity` y un número que un `float` no representa (`1e400`) siguen dando la página 500; un texto que no es número, el aviso del formulario.

#### A. Antes (en tu PC)

1. `python manage.py test pedidos` en verde (1.055 pruebas y 2 omitidas medidas el 2026-12-16; vuelve a contarlas); `makemigrations --check --dry-run` → `No changes detected`; `check` sin problemas.
2. `git log --oneline v7.2-servicios-selectores..main`: lo que viaja con la etiqueta. Debe ser solo el commit de código y pruebas del bloque F y los de documentos; si una iteración de la Épica 14 entró a `main`, viaja junto.
3. `git diff --stat v7.2-servicios-selectores -- pedidos/` debe mostrar **solo** `services/items.py` y las pruebas `test_capas.py`, `test_cantidades_items.py` y `test_servicios_items.py`. Los diffs de `requirements.txt`, `pedidos/migrations` y `pedidos/static` contra `v7.2-servicios-selectores` deben salir **vacíos**.

#### B. Orden del despliegue

1. Checkout de la etiqueta como en 3.2. `git describe --tags` → `v7.3-cantidades-decimal`, `git status --short` **vacío** y los tres diffs vacíos.
2. **Un solo Reload** y una sola línea `Starting uWSGI` (3.6). No se espera que `aplicacion_lista` cambie.
3. **`importtime` (opcional, criterio relativo):** el cambio agrega `decimal` y `re`, que Django ya carga; no se espera diferencia. Si quieres comprobarlo, tres corridas antes y tres después de `python -X importtime manage.py check 2>&1 | grep -E 'pedidos\.(views|services)'`, en la misma consola; cada corrida cuenta para los 100 segundos diarios de CPU. **La medida que importa de este despliegue es la de la 07-03**, que sí suma módulos (3.21, B.4).
4. **Día 0, sin escribir:** abre una lista y un detalle de pedido y de cotización. Esta vez **no hace falta crear datos de prueba**: el día 0 se cierra con la primera escritura real.
5. **La primera escritura real que lleve una cantidad con decimales** (crear o **editar** un pedido o una cotización; un producto por metro con `2,5`, por ejemplo): se mira que
   - la cantidad que queda en el detalle sea la que se escribió, con dos decimales (`2,5` → `2,50`; un tercer decimal se redondea hacia arriba: `1,125` → `1,13`, como siempre);
   - `server.log` **no tenga un `nivel=ERROR` nuevo** (referencia: 27 en total al 2026-12-16 a las 12:01, 0 desde el Reload de la `v7.2`; vuelve a contarlos) y **ninguna** línea con `pedidos.services` ni `pedidos.selectors`;
   - quede el evento de siempre (`pedido_creado` o `pedido_modificado`; las cotizaciones no dejan evento).

   **Qué más cubre esta escritura:** editar un pedido o una cotización es una de las escrituras de la `v7.2` que **todavía no se observó en producción** (solo se vio `crear_pedido`); aprovecha para mirarlas, sin crear nada solo para eso.
6. Cierra el día 0 antes de la fecha de «Run until» de la web app (**2027-01-15** [dicho por el desarrollador, 2026-12-15]) o renueva antes.

#### C. Retroceso

- `retroceso.md`, **caso 1** (sin migraciones, sin estáticos): `git checkout v7.2-servicios-selectores` y un Reload. Se retrocede ante un 5xx al crear o editar un pedido o una cotización con una cantidad con decimales, un `nivel=ERROR` nuevo tras la primera escritura, o una cantidad guardada distinta de la escrita (más allá de redondear a dos decimales).
- **No hay datos que deshacer:** `ItemPedido.cantidad` e `ItemCotizacion.cantidad` siguen siendo `DecimalField(10, 2)`; los ítems creados con la `v7.3` se leen igual con la `v7.2`.
- Después del checkout, `git status --short` debe quedar vacío.

### 3.23 Despliegue de la 07-03 (`v7.4-modelos-dominio`): modelos por dominio

La 07-03 parte `pedidos/models.py` (364 líneas, diez modelos) en el paquete `pedidos/models/`, con un módulo por dominio (`clientes`, `productos`, `pedidos`, `pagos`, `cotizaciones` y `registros`) y un `__init__.py` que **reexporta** los diez modelos con `__all__`, **sin cambiar nada de lo que hacen**: mismas tablas, columnas, métodos y nombres de importación (los 63 archivos que importan modelos no cambiaron). **Sin migraciones, sin `pip`, sin `collectstatic` y sin respaldo previo obligatorio** (el de los días 1 y 15 sigue su curso): no cambia el esquema ni los datos. Detalle en la [iteración 07-03](../../_planificacion/10_epicas/epica-07-arquitectura-codigo/iteracion-07-03-modelos-por-dominio.md) y en la [bitácora de ejecución](../../_planificacion/99_bitacora/epica-07-arquitectura-codigo/bitacora-07-03-ejecucion.md). **Etiqueta** `v7.4-modelos-dominio` ~~(propuesta; la confirmas tú al etiquetar)~~ (confirmada al etiquetar, 2026-12-16). Partida y retroceso: `v7.3-cantidades-decimal`.

**Estado (2026-12-17): desplegada el 2026-12-16 como `v7.4-modelos-dominio` y `Terminada`; día 0 hecho** (resultado en el apartado D, abajo, y en la sección 5; **con dos advertencias:** el arranque en el borde alto y ninguna operación real del negocio). ~~**Estado (2026-12-16): hecho en local, `En revisión`; sin commit, etiqueta ni despliegue.**~~

**A diferencia de la 07-01 y la 07-02, aquí sí cuenta el arranque:** las vistas, los servicios y los selectores se importan en la primera petición; **los modelos se importan en `django.setup()`**, así que su costo cae dentro de `aplicacion_lista` y de `ready in`. Además, `python -X importtime` **no ve `pedidos.models`** (Django lo importa con `importlib.import_module`): por eso el día 0 mide también `import_models` (decisión P1 del 2026-12-16).

**Medido en local antes de entregar** [verificado; equipo del desarrollador, no el servidor]:

| Qué | Antes | Después |
| :-- | :---- | :------ |
| Suite (`python manage.py test pedidos`) | 1.055 pruebas, `OK`, 2 omitidas | 1.063 pruebas (las mismas más 8 guardias), `OK`, 2 omitidas |
| Volcado del estado de los modelos | 40.706 bytes | idéntico (10 modelos, 77 campos y relaciones, 61 elementos propios), salvo `__module__`, módulos cargados y orden de registro |
| `makemigrations --check --dry-run` | `No changes detected` | `No changes detected` |
| `importtime` de `pedidos.views` (acumulado, 3 corridas) | 49,3 · 30,8 · 32,0 ms (mediana **32,0**) | 29,2 · 36,6 · 28,2 ms (mediana **29,2**) |
| `importtime` de `pedidos.forms` (control) | 14,2 · 7,7 · 9,5 ms (mediana 9,5) | 10,0 · 7,7 · 13,8 ms (mediana 10,0) |
| `import_models` de `pedidos` (7 corridas) | 6,0 · 6,1 · 7,2 · 7,4 · 11,2 · 11,4 · 11,5 ms (mediana **7,4**) | 8,8 · 8,9 · 10,2 · 11,8 · 12,7 · 12,7 · 17,2 ms (mediana **11,8**) |
| Módulos de `pedidos.models` que ve `importtime` | 0 | 6 (≈ 8 a 15 ms propios en total) |

**Aviso (`AGENTS.md`, sección 11):** `import_models` sube **+4,4 ms** en la mediana (+60 %), dentro de lo esperado (de unos 3 a unos 13 ms [inferido]) y dentro de la dispersión local (± 5 ms; los rangos se solapan). Criterio relativo, sin tope: **no bloquea; se avisa.** ~~El efecto en el servidor no se conoce: lo mide el día 0.~~ **(2026-12-17) El día 0 lo midió: `import_models` +2,5 ms (+34 %) en el servidor; apartado D.**

#### A. Antes (en tu PC)

1. `python manage.py test pedidos` en verde (1.063 pruebas y 2 omitidas medidas el 2026-12-16; vuelve a contarlas); `makemigrations --check --dry-run` → `No changes detected`; `check` sin problemas.
2. `git log --oneline v7.3-cantidades-decimal..main`: lo que viaja con la etiqueta. Si una iteración de la Épica 14 entró a `main`, viaja junta y se decide antes.
3. Los diffs de `requirements.txt`, `pedidos/migrations` y `pedidos/static` contra `v7.3-cantidades-decimal` deben salir **vacíos**. `git diff --stat v7.3-cantidades-decimal -- pedidos/` debe mostrar `pedidos/models.py` eliminado, `pedidos/models/` nuevo (siete archivos), `pedidos/tests/test_capas.py` y **un comentario** en `pedidos/services/pedidos.py` y en `pedidos/tests/test_fechas_locales.py` (más un comentario en `scripts/diagnostico/linea_base.sql`). **Ningún otro archivo de `pedidos/` cambia**: ninguna importación se tocó.

#### B. Orden del despliegue (día 0, sin escribir datos de prueba)

Desde la consola de PythonAnywhere (Bash), parado en la raíz del proyecto y con el entorno virtual activo. Cada corrida de los pasos 1 y 4 cuenta para los 100 segundos diarios de CPU de las consolas (la 07-02 usó seis corridas de `importtime` y el contador marcó 4,73 s).

1. **Medidas ANTES, con `v7.3-cantidades-decimal` todavía desplegada.**
   - `importtime`, tres corridas: `python -X importtime manage.py check 2>&1 | grep -E 'pedidos\.(views|services|selectors|forms|models|validadores)'`. Anota el acumulado (segunda columna, en microsegundos) de `pedidos.views` y de `pedidos.forms` (control) y saca la mediana.
   - `import_models`, siete corridas (un comando corto, sin archivo nuevo; imprime los milisegundos que tarda Django en importar `pedidos.models`). Si el contador de CPU te preocupa, hazlas tres:

     ```bash
     for i in 1 2 3 4 5 6 7; do DJANGO_SETTINGS_MODULE=PedidosApp.settings python -c "import time;from django.apps.config import AppConfig as A;o=A.import_models;t=[];A.import_models=lambda s:(t.append(time.perf_counter()),o(s),t.append(time.perf_counter()))[1] if s.name=='pedidos' else o(s);import django;django.setup();print(round((t[1]-t[0])*1000,2),'ms')" 2>&1 | grep -E '^[0-9.]+ ms$'; done
     ```

     Anota las siete cifras, su mediana y el rango. [verificado en local: el comando imprime una cifra por corrida; ~~**en el servidor no se ha probado.**~~ **(2026-12-17) en el servidor corrió bien.** Si no imprime nada, avisa.]
2. Checkout de la etiqueta como en 3.2. Los diffs de requisitos, migraciones y estáticos contra `v7.3-cantidades-decimal` salen **vacíos**.
3. `git describe --tags` → `v7.4-modelos-dominio` y `git status --short` **vacío**.
4. **Medidas DESPUÉS, en la misma consola y el mismo día:** las mismas tres corridas de `importtime` y las mismas siete de `import_models`. Ahora `importtime` muestra los seis submódulos (`pedidos.models.clientes`, etc.): anótalos, pero **no tienen «antes»**. **Criterio relativo (D6):** no hay tope; se comparan las medianas y se registran en la bitácora de despliegue. Referencia local en la tabla de arriba; el aumento esperado es de unos 3 a unos 13 ms [inferido] y en el servidor la 07-02 midió ≈ 1,8 ms por módulo nuevo.
5. **Antes del Reload, comprobación de solo lectura (decisión P3):** `python manage.py makemigrations --check --dry-run` → **`No changes detected`**, y `python manage.py showmigrations pedidos` → las 12 migraciones con `[X]`. Confirma que el código nuevo ve el mismo esquema que la base de producción. **Es la comprobación central de la iteración.** Si dice otra cosa, **no recargues** y retrocede (sección C).
6. **Un solo Reload** y una sola línea `Starting uWSGI` (3.6). Con el comando de `arranque-en-frio.md`, sección 5: `aplicacion_lista` con cifra y `ready_in`. **Aquí sí cuenta:** referencia, 0,28 a 0,69 s en siete arranques y 0,48 s la `v7.3`; un valor dentro de ese rango no es evidencia de nada, y uno fuera se anota y se mira.
7. **Si la aplicación no levanta** (no sale `ready in`, o la web muestra el error de uWSGI), **retroceso inmediato**: un `ImportError` en un modelo tumba el arranque entero, no una pantalla.
8. **Lecturas, sin escribir (D7):** panel, lista y detalle de un pedido (cliente, saldo y porcentaje pagado), lista y detalle de una cotización (el folio), lista de pagos, clientes (RUT y teléfono), productos (IVA y valor bruto), estadísticas de pedidos y de pagos, trabajo semanal, «Estadísticas BD» y «Respaldar BD». **No crees ni borres nada.**
9. `server.log`: cuenta los `nivel=ERROR` antes y después (referencia: 27 al 2026-12-16; vuelve a contarlos) y comprueba que **ninguna línea** diga `pedidos.models`.
10. **La primera operación real del negocio (D7):** anota **cuál fue** (crear un pedido ejercita `Pedido`, `ItemPedido`, `Pago` y `RegistroEvento`; crear una cotización, además, `SecuenciaFolio` y el folio) y que no apareció un `nivel=ERROR` nuevo. **No se exige** ver editar, duplicar ni convertir: lo que no se observó se anota (~~siguen sin observarse en producción editar un pedido o una cotización, duplicar, convertir y una cotización con decimales~~ **día 0 de la `v7.4`, 2026-12-17: no hubo operación real; solo una prueba del desarrollador (crear, modificar y eliminar un pedido) y siguen sin observarse duplicar, convertir, editar una cotización, registrar un pago y una cotización con decimales**).
11. Cierra el día 0 antes de la fecha de «Run until» de la web app (**2027-01-15** [dicho por el desarrollador, 2026-12-15]) o renueva antes.

#### C. Retroceso

- `retroceso.md`, **caso 1** (sin migraciones, sin estáticos): `git checkout v7.3-cantidades-decimal` y un Reload. Se retrocede ante una aplicación que no levanta, un 5xx en cualquier pantalla, un `nivel=ERROR` nuevo o un `makemigrations --check` distinto de `No changes detected`.
- **No hay datos que deshacer:** el esquema y los datos no cambian.
- Después del checkout, `git status --short` debe quedar vacío. Una carpeta `pedidos/models/` que queda solo con `__pycache__/` no rompe nada: sin `__init__.py`, Python importa `pedidos/models.py` (comprobado en local con Python 3.13.0; en PythonAnywhere [inferido]).

#### D. Resultado del día 0 (2026-12-16 y 17) [consola, dicho]

El detalle está en la fila de la sección 5 y en la [bitácora de ejecución de la 07-03](../../_planificacion/99_bitacora/epica-07-arquitectura-codigo/bitacora-07-03-ejecucion.md). Lo que difirió de lo escrito arriba:

- **Las medidas del servidor** (paso 4): `import_models` 7,37 → 9,86 ms (**+2,5 ms**, no los +10 a +13 ms que se esperaban [inferido]); `pedidos.views` 29,9 → 30,8 ms y `pedidos.forms` 10,7 → 7,4 ms (ruido). Solo advertencia.
- **El arranque** (paso 6): `aplicacion_lista` 0,68 s y `ready_in` 2 s, en el borde alto del rango de 0,28 a 0,69 s. Una muestra, sin causa atribuida; **se vuelve a mirar en el siguiente arranque en frío.** El aumento de los modelos (2,5 ms) no alcanza para explicar la diferencia con los 0,48 s de la `v7.3` [derivado].
- **La prueba central** (paso 5): `makemigrations --check --dry-run` sin cambios y las 12 migraciones en `[X]`.
- **La primera operación real** (paso 10): **no hubo.** Solo una prueba del desarrollador (crear, modificar y eliminar un pedido de un cliente de prueba, el 2026-12-17 entre las 08:06 y las 08:07), que gastó un número de pedido visible. Para la próxima vez: si el paso pide «sin crear datos», la prueba con escritura es una decisión aparte y se anota como tal.
- **`nivel=ERROR`** (paso 9): 27 y 27, 0 desde el Reload, 0 líneas con `pedidos.models`.
- **Retroceso:** no se usó.

### 3.24 Despliegue de la 07-04 (`v7.5-deuda-tecnica-menor`): deuda técnica menor

La 07-04 cierra la Épica 07 con la deuda técnica menor, **en un solo despliegue** (D1): la lista de clientes paginada de a 10; el detalle del pedido en `pedidos/<n>/` con una redirección permanente desde `/<n>/`; el admin sin atajos (`PedidoAdmin` sin `list_editable` ni saldo por fila, y cinco modelos en solo lectura y solo superusuario); `PedidoForm` con `fields`; una prueba de `estado_pago`; y limpieza menor (docstring, regla de los `@dataclass`, scripts y pruebas con la ruta nueva). **A diferencia de la 07-01 a la 07-03, no es una refactorización pura: tres cambios se ven** (clientes, dirección del detalle y admin). **Sin migraciones, sin `pip`, sin `collectstatic` y sin respaldo previo obligatorio** (el de los días 1 y 15 sigue su curso): no cambia el esquema ni los datos. Detalle en la [iteración 07-04](../../_planificacion/10_epicas/epica-07-arquitectura-codigo/iteracion-07-04-deuda-tecnica-menor.md) y en la [bitácora de ejecución](../../_planificacion/99_bitacora/epica-07-arquitectura-codigo/bitacora-07-04-ejecucion.md). **Etiqueta** `v7.5-deuda-tecnica-menor` ~~(propuesta; la confirmas tú al etiquetar)~~ (confirmada al etiquetar, 2026-12-17: etiqueta anotada con objeto `d3b5e3f` sobre `472e5ee`). Partida y retroceso: `v7.4-modelos-dominio` (`55f49f7`).

**Estado (2026-12-17): desplegada como `v7.5-deuda-tecnica-menor` y `Terminada`; día 0 hecho y Épica 07 cerrada** (resultado en el apartado D, abajo, y en la sección 5; **con dos advertencias:** el arranque en el borde alto y ninguna operación real del negocio observada; el cierre lo decidió el desarrollador). ~~**Estado (2026-12-17): hecho en local, `En revisión`; sin commit, etiqueta ni despliegue.** El día 0 y el cierre de la Épica 07 quedan para después del despliegue.~~

**Riesgo anotado (D1):** el despliegue mezcla cambios visibles e invisibles; si algo falla, la causa es menos inequívoca que en la `v7.1` a la `v7.4`. Por eso el día 0 revisa cada cambio visible por separado (paso 8).

**Medido en local antes de entregar** [verificado; equipo del desarrollador, base de pruebas y datos inventados, no el servidor]:

| Qué | Antes | Después |
| :-- | :---- | :------ |
| Suite (`python manage.py test pedidos`) | 1.063 pruebas, `OK`, 2 omitidas (963 s) | 1.097 pruebas (las mismas más 34 nuevas), `OK`, 2 omitidas, 979 s |
| `makemigrations --check --dry-run` | `No changes detected` | `No changes detected` |
| Lista de clientes, 872 clientes (cifra de producción) | 5 consultas, 2.507.655 bytes, ≈ 159 ms, 872 filas | 6 consultas, **54.226 bytes**, ≈ 17 ms, 10 filas |
| Lista de clientes, 722 y 25 clientes | 5 consultas; 2.080.455 y 96.374 bytes | 6 consultas; 54.216 y 54.172 bytes |
| Listado de pedidos del admin (25 pedidos, 20 filas) | 25 consultas | 5 consultas |
| Campos de `PedidoForm` y de `PedidoEdicionForm` | 7 y 6 campos | idénticos |
| `importtime` de `pedidos.views` (acumulado, 3 corridas) | 33,0 · 32,7 · 32,0 ms (mediana **32,7**) | 30,8 · 27,2 · 27,6 ms (mediana **27,6**) |
| `importtime` de `pedidos.forms` (control) | 7,8 · 9,8 · 7,9 ms (mediana 7,9) | 7,5 · 7,0 · 7,2 ms (mediana 7,2) |
| `pedidos.selectors.clientes` (módulo nuevo) | no existe | ≈ 1,2 ms acumulado (incluye la primera importación de `pedidos.selectors`) |

**Aviso (`AGENTS.md`, sección 11):** la lista de clientes pasa de 5 a 6 consultas (la cuenta del paginador) y el listado del admin baja de 25 a 5. El arranque no sube en local (S1: criterio relativo, sin tope; se avisa y no bloquea). El tamaño de la respuesta de clientes baja un 98 %.

#### A. Antes (en tu PC)

1. `python manage.py test pedidos` en verde (1.097 pruebas y 2 omitidas medidas el 2026-12-17; vuelve a contarlas); `makemigrations --check --dry-run` → `No changes detected`; `check` sin problemas.
2. `git log --oneline v7.4-modelos-dominio..main`: lo que viaja con la etiqueta. Si una iteración de la Épica 14 entró a `main`, viaja junta y se decide antes.
3. Los diffs de `requirements.txt`, `pedidos/migrations`, `pedidos/models` y `pedidos/static` contra `v7.4-modelos-dominio` deben salir **vacíos**. `git diff --stat v7.4-modelos-dominio -- pedidos/` debe mostrar solo: `urls.py`, `admin.py`, `forms.py`, `views/clientes.py`, `selectors/clientes.py` (nuevo), `selectors/trabajo_semanal.py` (un docstring), `templates/pedidos/cliente_list.html` y pruebas (`pedidos/tests/`). Más `scripts/diagnostico/consultas_por_pagina.py` (la ruta del detalle).

#### B. Orden del despliegue (día 0, sin escribir datos de prueba)

Desde la consola de PythonAnywhere (Bash), parado en la raíz del proyecto y con el entorno virtual activo. Cada corrida de los pasos 1 y 4 cuenta para los 100 segundos diarios de CPU de las consolas.

1. **Medidas ANTES, con `v7.4-modelos-dominio` todavía desplegada:** `python -X importtime manage.py check 2>&1 | grep -E 'pedidos\.(views|selectors|forms)'`, **tres corridas**; anota el acumulado de `pedidos.views` y de `pedidos.forms` (control) y saca la mediana.
2. Checkout de la etiqueta como en 3.2. Los diffs de requisitos, migraciones, modelos y estáticos contra `v7.4-modelos-dominio` salen **vacíos**.
3. `git describe --tags` → `v7.5-deuda-tecnica-menor` y `git status --short` **vacío**.
4. **Medidas DESPUÉS, en la misma consola y el mismo día:** las mismas tres corridas. Ahora aparece `pedidos.selectors.clientes` (sin «antes»). Criterio relativo, sin tope: se comparan las medianas y se registran.
5. **Antes del Reload, comprobación de solo lectura:** `python manage.py makemigrations --check --dry-run` → **`No changes detected`**, y `python manage.py showmigrations pedidos` → las 12 migraciones con `[X]`.
6. **Un solo Reload** y una sola línea `Starting uWSGI` (3.6). Con el comando de `arranque-en-frio.md`, sección 5: `aplicacion_lista` con cifra y `ready_in`. Referencia: 0,28 a 0,69 s en los arranques anteriores; **0,68 s en la `v7.4`**, sin explicación (fila abierta del registro): se vuelve a mirar. Un valor dentro del rango no es evidencia de nada, y uno fuera se anota.
7. **Si la aplicación no levanta** (no sale `ready in`, o la web muestra el error de uWSGI), **retroceso inmediato**.
8. **Lecturas, sin escribir (cada cambio visible por separado):**
   - **La lista de clientes** (`/clientes/lista/`): página 1 (10 filas y «Página 1 de N», con N = 88 si los clientes siguen siendo 872 [consola, 2026-11-27]), página 2 y una búsqueda de una palabra; comprueba que las tarjetas de total, activos y principal **no cambian** al pasar de página, y que el total de la búsqueda cuenta todos los clientes que coinciden y no solo los de la página.
   - **El enlace antiguo:** abre `/<n>/` con el número de un pedido que ya exista (no lo anotes en ningún documento): debe terminar en `/pedidos/<n>/` mostrando el detalle. Abre también el detalle desde la lista de pedidos, desde un pago y desde el trabajo semanal (los enlaces usan el nombre de la ruta).
   - **El admin** (`/acceso-manzagrafica-admin/`): el listado de Pedidos **sin** el selector de estado ni la columna de saldo; Pagos, Ítems de pedido, Cotizaciones, Ítems de cotización e Historial de BD, **en solo lectura** y sin botones «Añadir», «Guardar» ni «Eliminar».
   - Las pantallas de siempre: panel, pedidos, cotizaciones, pagos, productos, trabajo semanal, estadísticas, «Estadísticas BD» y «Respaldar BD». **No crees ni borres nada.**
9. `server.log`: cuenta los `nivel=ERROR` antes y después (referencia: 27 al 2026-12-17 [consola]; vuelve a contarlos) y comprueba que **ninguna línea de error** diga `pedidos.views.clientes`, `pedidos.selectors.clientes` ni `pedidos.admin`.
10. **La primera operación real del negocio:** a diferencia de la `v7.4`, vale la pena **esperarla** (esta iteración cambia el detalle del pedido y el admin, y fija `estado_pago` solo con una prueba): anota cuál fue y que no apareció un `nivel=ERROR` nuevo. **No se exige** ver duplicar, convertir, editar una cotización, registrar un pago ni una cotización con decimales (siguen sin observarse en producción); lo que no se observó se anota. **(Día 0 de la `v7.5`, 2026-12-17: no se esperó la primera operación real ni se creó un pedido de prueba; el cierre lo decidió el desarrollador. Sin observar: duplicar, convertir, editar un pedido, editar una cotización, registrar un pago y una cotización con decimales.)**
11. Cierra el día 0 antes de la fecha de «Run until» de la web app (**2027-01-15** [dicho por el desarrollador, 2026-12-15]) o renueva antes. **Con el día 0 hecho, la Épica 07 pasa a `Terminada`** (traspaso a la Épica 08). **(Hecho el 2026-12-17.)**

#### C. Retroceso

- `retroceso.md`, **caso 1** (sin migraciones, sin estáticos): `git checkout v7.4-modelos-dominio` y un Reload. Se retrocede ante una aplicación que no levanta, un 5xx en cualquier pantalla, un `nivel=ERROR` nuevo, una lista de clientes que no carga, un detalle de pedido que no abre desde la lista o un `makemigrations --check` distinto de `No changes detected`.
- **No hay datos que deshacer:** el esquema y los datos no cambian, y el admin queda en solo lectura (no escribe).
- **Dos efectos del retroceso** [inferido]: (1) un navegador que **guardó la redirección permanente** `/<n>/` → `/pedidos/<n>/` mientras la `v7.5` estuvo arriba iría a `/pedidos/<n>/` y recibiría un 404 con la `v7.4`, hasta borrar su caché; solo pasa si alguien escribió o guardó la dirección antigua a mano, porque los enlaces de la aplicación usan el nombre de la ruta; (2) un enlace `/pedidos/<n>/` guardado durante la `v7.5` tampoco abre con la `v7.4`.

#### D. Resultado del día 0 (2026-12-17) [consola, dicho]

El detalle está en la fila de la sección 5 y en la [bitácora de ejecución de la 07-04](../../_planificacion/99_bitacora/epica-07-arquitectura-codigo/bitacora-07-04-ejecucion.md). Lo que difirió de lo escrito arriba o quedó sin hacer:

- **Antes del despliegue** (apartado A): en el PC, 1.097 pruebas `OK` y 2 omitidas (977,8 s), `makemigrations --check --dry-run` sin cambios, `pedidos/` con 25 archivos (+744 −69) y los diffs de requisitos, migraciones, modelos y estáticos vacíos. En el servidor, 39 archivos (+1.703 −127): es el diff completo de la etiqueta, no solo `pedidos/` [verificado en local con `git diff --shortstat v7.4-modelos-dominio 472e5ee`, con y sin `-- pedidos/`: coinciden las dos cifras].
- **Las medidas del servidor** (paso 4, mediana de tres corridas): `pedidos.views` 29,0 → 31,8 ms (**+2,8 ms**), `pedidos.forms` (control) 10,8 → 11,2 ms y `pedidos.selectors.clientes` ≈ 1,5 ms (sin «antes»). Solo advertencia (S1).
- **La prueba central** (paso 5): `makemigrations --check --dry-run` sin cambios, las 12 migraciones en `[X]` y `check --deploy` solo con `W005` y `W021`.
- **El arranque** (paso 6): un solo `Starting uWSGI` a las 12:26:39 (hora de Chile), `aplicacion_lista` **0,67 s** y `ready_in` 2 s. La `v7.4` marcó 0,68 s: **dos muestras seguidas en el borde alto del rango de 0,28 a 0,69 s, sin causa atribuida**. Esta iteración no cambia modelos ni `settings.py`; sí cambia `pedidos/admin.py`, que Django importa al arrancar, y su costo no se midió (`aplicacion_lista` no subió respecto de la `v7.4`; detalle en `arranque-en-frio.md`, 2.8). Qué explica el borde alto no se sabe. Sigue la fila abierta del registro.
- **`nivel=ERROR`** (paso 9): 7 antes y 7 después en el archivo actual; **27** con los rotados (12:53:18), igual a la referencia; 0 líneas con `pedidos.views.clientes`, `pedidos.selectors.clientes` ni `pedidos.admin`.
- **Las lecturas** (paso 8): la lista de clientes, el enlace antiguo `/<n>/`, el admin de solo lectura y las pantallas de siempre, **sin 400 ni 500** [dicho]. ~~No se informó qué se vio punto por punto (páginas de la lista, tarjetas, botones del admin).~~ **(2026-12-17, corrección)** Revisión visual hecha por el desarrollador [dicho]: «revisé el detalle de la lista de clientes, el enlace antiguo y el admin en producción» y «todo se mostró perfectamente». Sin detalle punto por punto (no dio número de páginas, tarjetas al paginar ni botones del admin).
- **La primera operación real** (paso 10): **no se esperó.** No se buscó una operación real ni se creó un pedido de prueba; el cierre lo decidió el desarrollador. **Sin observar en producción:** duplicar, convertir una cotización, editar un pedido, editar una cotización, registrar un pago y una cotización con decimales. **Crear y editar un pedido usan `PedidoForm` con `fields`, que esta iteración cambió: solo las cubren las pruebas** [derivado].
- **Retroceso:** no se usó.
- **No informados:** `git describe --tags` del servidor, el contador de CPU de las consolas y el respaldo más reciente (no se exigía).

### 3.25 Despliegue de la 08-02 (`v8.1-estaticos-plantillas`): estáticos y plantillas globales

La 08-02 mueve los tres estáticos propios a `static/` y las cuatro plantillas globales (la base, la 404, la 500 y el acceso) a `templates/`, ambas en la raíz del proyecto, y corrige las referencias. **Es una refactorización pura: ninguna pantalla cambia su aspecto ni su comportamiento.** **Sin migraciones, sin `pip` y sin respaldo previo obligatorio** (el de los días 1 y 15 sigue su curso): no cambia el esquema ni los datos. **Con `collectstatic`, y es el único tipo de despliegue en que el orden importa:** los estáticos deben estar en `staticfiles/` **antes** del Reload (3.5 antes de 3.6). **Las direcciones públicas de los estáticos cambian:** `/static/pedidos/css/index.css` pasa a `/static/css/index.css` (y lo mismo con `js/index.js` y `img/favicon.svg`). Detalle en la [iteración 08-02](../../_planificacion/10_epicas/epica-08-frontend/iteracion-08-02-estaticos-y-plantillas-globales.md), la [bitácora de ejecución](../../_planificacion/99_bitacora/epica-08-frontend/bitacora-08-02-ejecucion.md) y la [evidencia 08-02](../../_planificacion/10_epicas/epica-08-frontend/evidencia-08-frontend/evidencia-08-02.md) (P1 a P6). **Etiqueta** `v8.1-estaticos-plantillas` (D5, elegida por el desarrollador el 2026-12-18) ~~(se confirma al etiquetar)~~ (confirmada al etiquetar, 2026-12-18: etiqueta anotada con objeto `04e3259` sobre `f03b5c8` [verificado con `git rev-parse`, en local y solo lectura]). Partida y retroceso: `v7.5-deuda-tecnica-menor`.

**Estado (2026-12-18): desplegada como `v8.1-estaticos-plantillas` y `Terminada`; día 0 hecho** (resultado en el apartado D, abajo, y en la sección 5; la evidencia P1 a P6 está en [evidencia-08-02](../../_planificacion/10_epicas/epica-08-frontend/evidencia-08-frontend/evidencia-08-02.md); una sola advertencia, sin bloquear). ~~**Estado (2026-12-18): hecho en local, `En revisión`; sin commit, etiqueta ni despliegue.** El día 0 queda para después del despliegue (apartado D).~~

**Medido en local antes de entregar** [verificado; equipo del desarrollador, base de pruebas y datos inventados, no el servidor]:

| Qué | Antes | Después |
| :-- | :---- | :------ |
| Suite (`python manage.py test pedidos`) | 1.173 pruebas, `OK`, 2 omitidas (967 s) | 1.184 pruebas (las mismas más 11 guardias nuevas), `OK`, 2 omitidas, 933 s |
| `makemigrations --check --dry-run` | `No changes detected` | `No changes detected` |
| `check` | sin problemas | sin problemas |
| `check --deploy` (`DEBUG=False`, `SEGURIDAD_PRODUCCION=True`, clave generada) | solo `W005` y `W021` | solo `W005` y `W021` |
| `findstatic` | `pedidos/css/index.css` y los otros dos, en `pedidos/static/pedidos/` | `css/index.css`, `js/index.js` e `img/favicon.svg`, en `static/`; `pedidos/css/index.css` ya no se encuentra |
| `collectstatic --noinput --dry-run` | (no medido) | 133 archivos: los 130 del admin y los 3 propios, ninguno de `pedidos/static/` |
| Renombres (`git diff -M HEAD --summary`) | — | 7: tres estáticos 100 %, `base.html` 99 %, `404.html`, `500.html` y `login.html` 97 % |
| Cinco pantallas (acceso, detalle, listado, Trabajo Semanal y «Nuevo pedido»), 20 revisiones | 12 peticiones el acceso y 17 las demás | las mismas peticiones, ninguna a `/static/pedidos/`, las tres direcciones nuevas con 200, la misma altura de contenido, los mismos elementos y las mismas hojas de estilo |

**Aviso (`AGENTS.md`, sección 11):** nada aumenta el arranque en frío, el disco ni el número de consultas por página. Los tres estáticos pesan 47.613 B en Git [`git cat-file -s`: 9.231 + 38.127 + 255]; los 48.880 B de la copia de trabajo de Windows cuentan los fines de línea CRLF. **La 404 y la 500 propias no se ven en el servidor de pruebas del 8001** (con `DEBUG` activo, Django muestra su página técnica, comprobado el 2026-12-18): las cubre la suite y, la 404, la comprobación P5.

#### A. Antes (en tu PC)

1. `python manage.py test pedidos` en verde (1.184 pruebas y 2 omitidas medidas el 2026-12-18; vuelve a contarlas); `makemigrations --check --dry-run` → `No changes detected`; `check` sin problemas; `check --deploy` (con `DEBUG=False`, `SEGURIDAD_PRODUCCION=True` y una clave generada, punto 2 de la lista de comprobación) solo con `W005` y `W021`.
2. `git log --oneline v7.5-deuda-tecnica-menor..main`: lo que viaja con la etiqueta. Si una iteración de la Épica 14 entró a `main`, viaja junta y se decide antes (RDA-007).
3. `git diff --stat v7.5-deuda-tecnica-menor HEAD -- . ":(exclude)_planificacion" ":(exclude)docs"` debe mostrar **solo**: los siete renombres; las 32 plantillas que cambian una línea (28 con su `extends`, más `404.html`, `500.html`, `base.html` y `login.html`); `pedidos/views/errores.py`; `PedidosApp/settings.py` (dos líneas); las cinco pruebas actualizadas (`test_errores.py`, `test_fronteras_transaccionales.py`, `test_configuracion.py`, `test_bloqueo_envio.py` y `test_fechas.py`) y `test_plantillas_y_estaticos.py` (nuevo); `AGENTS.md`, `DESIGN.md` y `README.md` (los edita el desarrollador en el mismo commit); y **los cuatro archivos de la 08-01** (`scripts/diagnostico/sembrar_base_e2e.py`, `scripts/diagnostico/resumir_medicion_navegador.py` y sus dos pruebas), que viajan con este despliegue sin efecto en producción. Los diffs de `requirements.txt`, `pedidos/migrations` y `pedidos/models` deben salir **vacíos**.
4. Carpetas vacías: en tu copia local pueden quedar `pedidos/static/pedidos/` y `pedidos/templates/pedidos/errors/` vacías. Git no las versiona, así que no viajan; bórralas a mano.

#### B. Orden del despliegue (día 0, sin escribir datos de prueba)

Desde la consola de PythonAnywhere (Bash), parado en la raíz del proyecto y con el entorno virtual activo (variables `PROYECTO` y `VENV` de la sección 0).

1. **Evidencia «antes»**, con `v7.5-deuda-tecnica-menor` todavía desplegada: P1 y P2 de la [evidencia 08-02](../../_planificacion/10_epicas/epica-08-frontend/evidencia-08-frontend/evidencia-08-02.md). Si `/static/` no apunta a `staticfiles`, **no despliegues**.
2. Etiqueta anotada y `git push` (sección 1); en el PC, el diff de A.
3. **Checkout** (3.2): `git fetch origin --tags` y `git checkout v8.1-estaticos-plantillas` (nunca `git pull`); `git describe --tags` → `v8.1-estaticos-plantillas`; `git status --short` **vacío** (los `??` de `media/` y `staticfiles/` no aparecen: están en `.gitignore`).
4. **`python manage.py collectstatic --noinput`** (3.5; el diff mostrará `static/`). **Esperado:** `3 static files copied` [inferido: los tres archivos nuevos faltan en el destino y los del admin ya estaban, así que figuran como «unmodified»]. Cualquier otra cifra se anota y se explica antes de seguir.
5. **Antes del Reload, comprobar los archivos y las plantillas** (P3): los tres archivos nuevos existen en `staticfiles/`, los viejos siguen (D6) y

   ```bash
   python manage.py shell -c "from django.template.loader import get_template as g; [g(n) for n in ('base.html','404.html','500.html','registration/login.html')]; print('plantillas OK')"
   ```

   imprime `plantillas OK`. **Por qué antes del Reload:** si el nombre de una plantilla estuviera mal, es mejor enterarse con la aplicación vieja aún sirviendo que después.
6. `python manage.py makemigrations --check --dry-run` → `No changes detected`; `python manage.py migrate --plan` → `No planned migration operations.`; `check --deploy` → solo `W005` y `W021`. Si sale otra cosa, **no recargues**: `git checkout v7.5-deuda-tecnica-menor`.
7. **Un solo Reload** (3.6) con una sola línea `Starting uWSGI`; anota su hora y el `aplicacion_lista` de `arranque-en-frio.md`.
8. **Día 0** (P4 y P5): el acceso con estilos, las tres direcciones nuevas con 200, el admin con estilos, una pantalla de la aplicación completa (listado y «Nuevo pedido») y la 404 (`/ruta-que-no-existe/` con sesión iniciada: la página 404 de la aplicación, con su navegación). `server.log` desde el último `Starting uWSGI` (P6): **cero** `TemplateDoesNotExist` y **ningún** `nivel=ERROR` nuevo. No hace falta `Ctrl+F5`: las direcciones son nuevas, así que el navegador no tiene copia vieja que reutilizar.
9. **D6 (carpeta huérfana):** `collectstatic` no borra, así que `staticfiles/pedidos/` (los tres archivos viejos) sigue ahí y el mapeo de la pestaña **Web** la sigue sirviendo. Con la decisión **B** del desarrollador (2026-12-18), se borra **después** de cerrar el día 0 y **solo esa carpeta**: `rm -r "$PROYECTO/staticfiles/pedidos"`; **nunca `staticfiles/` entera**. La borra el desarrollador; el agente no toca el servidor. Desde ahí, retroceder a `v7.5` **exige** `collectstatic` (ya lo manda `retroceso.md`). **(Hecho el 2026-12-18, hacia las 12:16 [consola]: `rm -r "$PROYECTO/staticfiles/pedidos"`, sin error.)**
10. Cierra el día 0 antes de la fecha de «Run until» de la web app (**2027-01-15** [dicho por el desarrollador, 2026-12-15]) o renueva antes. **(Hecho el 2026-12-18.)**

#### C. Retroceso

- `retroceso.md`, **caso 1** (sin migraciones; con estáticos): `git checkout v7.5-deuda-tecnica-menor`, `python manage.py collectstatic --noinput` (**obligatorio si ya borraste la carpeta huérfana; inofensivo si no**; **la huérfana se borró el 2026-12-18, así que hoy es obligatorio**), `python manage.py check` y un Reload.
- **Se retrocede** ante una aplicación que no levanta, un `TemplateDoesNotExist` en cualquier pantalla, la pantalla de acceso o la lista de pedidos sin estilos, un `/static/css/index.css` o `/static/js/index.js` que no responde 200 tras el Reload, o `makemigrations --check` distinto de `No changes detected`.
- **No hay datos que deshacer.** Con el checkout de vuelta, Git borra `static/` y `templates/` del servidor; los archivos de `staticfiles/css|js|img` quedan sin uso y sin daño.

#### D. Resultado del día 0 (2026-12-18) [consola, dicho, captura]

El detalle está en la fila de la sección 5, en la [evidencia 08-02](../../_planificacion/10_epicas/epica-08-frontend/evidencia-08-frontend/evidencia-08-02.md) (P1 a P6, conformes) y en la [bitácora de cierre](../../_planificacion/99_bitacora/epica-08-frontend/bitacora-08-02-cierre.md). Lo que difirió de lo escrito arriba o quedó sin hacer:

- **Etiqueta y respaldo:** etiqueta anotada con objeto `04e3259` sobre `f03b5c8`, publicada [dicho; objeto y commit [verificado] con `git rev-parse`, solo lectura]. **Sin respaldo previo**, como decía la sección «Respaldo previo» de la iteración (sin migraciones; punto 5 de la sección 2 [dicho]).
- **Antes del despliegue** (apartado A): la etiqueta trae **16 commits** desde `v7.5-deuda-tecnica-menor` [verificado con `git log`] y, fuera de `_planificacion/` y `docs/`, **50 archivos (+1.878 −54)** [verificado con `git diff --shortstat`]: los siete renombres, las 28 plantillas con su `extends`, `errores.py`, `settings.py`, `AGENTS.md`, `DESIGN.md` y `README.md`, las cinco pruebas actualizadas más la guardia nueva y los cuatro archivos de la 08-01. Los diffs de `requirements.txt`, `pedidos/migrations` y `pedidos/models` salen **vacíos** [verificado]. En el PC, la suite dio 1.184 pruebas `OK` (2 omitidas) al ejecutar la iteración; **no se informó una corrida nueva sobre la etiqueta**.
- **Evidencia «antes» (P1 y P2)** [captura, consola]: `/static/` → `staticfiles` y `/media/` → `media`, sin más filas; `staticfiles/` con `admin` y `pedidos` (`css img js`), 1,9 M.
- **Checkout y `collectstatic`** (pasos 3 y 4) [consola]: checkout hacia las 11:49; **`3 static files copied`, 130 unmodified** (la cifra esperada); en `staticfiles/` están `css/index.css`, `js/index.js` e `img/favicon.svg`; la huérfana seguía (`huerfano-presente`).
- **La prueba central** (pasos 5 y 6) [consola]: `plantillas OK`; `makemigrations --check --dry-run` → `No changes detected`; `migrate --plan` sin operaciones (solo la advertencia `mysql.W002`, ya conocida: AUD-02-020); `check --deploy` solo con `W005` y `W021`.
- **El arranque** (paso 7) [consola]: un solo `Starting uWSGI` a las **11:54:14** (hora de Chile), `aplicacion_lista` **0,49 s** y `ready_in` 1 s. Dentro del rango de 0,28 a 0,69 s y por debajo de los 0,68 s y 0,67 s de la `v7.4` y la `v7.5`; **una sola muestra**, no explica el borde alto anterior ni lo descarta (la fila del registro sigue abierta).
- **Las pantallas y las direcciones** (paso 8) [dicho; la 404 y la página de error, [captura]]: las tres direcciones nuevas y `/static/admin/css/base.css` dieron **200**; la dirección vieja `/static/pedidos/css/index.css` dio **200** mientras existía la huérfana y **404** después de borrarla; la **404 propia** se vio con estilos y navegación; el acceso, el listado de pedidos, «Nuevo pedido» y el admin, con estilos. Sin detalle punto por punto.
- **Registros** (P6) [consola]: desde el último `Starting uWSGI`, **0** coincidencias de `TemplateDoesNotExist`, `Traceback`, `OperationalError`, `IntegrityError` y «gone away»; `nivel=ERROR` en `server.log`, **7 antes y 7 después**; `error.log` sin líneas nuevas tras el Reload.
- **D6-B:** hecha hacia las 12:16, ya cerrado el día 0: `rm -r "$PROYECTO/staticfiles/pedidos"` [consola, sin error]. **Desde ahora, retroceder a `v7.5-deuda-tecnica-menor` exige `python manage.py collectstatic --noinput` antes del Reload** (apartado C).
- **Retroceso:** no se usó.
- **Sin observar o no informado:** la 500 propia (no se provoca en producción; solo la cubren las pruebas), `git describe --tags` y el diff de la etiqueta en el servidor, y el contador de CPU de las consolas.

### 3.26 Despliegue de la 08-03 (`v8.2-parciales-plantilla`): parciales de plantilla

La 08-03 saca de `base.html`, de `login.html` y de los listados las piezas que se repetían y las deja en `templates/partials/`, incluidas con `{% include %}`: la cabeza (`_head.html`), el menú (`_nav.html` y `_nav_item.html`), los mensajes de error (`_mensajes.html`), la paginación (`_paginacion.html`), el «no hay nada» (`_estado_vacio.html`) y el formulario de confirmación de las páginas de eliminar (`_confirmacion_post.html`). **Es una refactorización pura: ninguna pantalla cambia su aspecto ni su comportamiento**, con **una salvedad declarada (D6 = B):** los enlaces de página de pedidos, productos y cotizaciones codifican la búsqueda (`Tom & Jerry` ya no pierde la mitad al pasar de página). **Sin migraciones, sin `pip`, sin `collectstatic` y sin respaldo previo obligatorio** (el de los días 1 y 15 sigue su curso): no cambia el esquema ni los datos y **no toca `static/`**. **Las plantillas se leen al dibujar, así que el Reload es obligatorio.** Detalle en la [iteración 08-03](../../_planificacion/10_epicas/epica-08-frontend/iteracion-08-03-parciales-de-plantilla.md), la [bitácora de ejecución](../../_planificacion/99_bitacora/epica-08-frontend/bitacora-08-03-ejecucion.md) y la [evidencia 08-03](../../_planificacion/10_epicas/epica-08-frontend/evidencia-08-frontend/evidencia-08-03.md) (P1 a P6). **Etiqueta** `v8.2-parciales-plantilla` (D4, resuelta por el desarrollador el 2026-12-18) ~~(se confirma al etiquetar)~~ (confirmada al etiquetar: etiqueta anotada con objeto `cbd968c` sobre `cc6d246` [verificado con `git rev-parse` y `git cat-file -t`, en local y solo lectura]). Partida y retroceso: `v8.1-estaticos-plantillas`.

**Estado (2026-12-19): desplegada como `v8.2-parciales-plantilla` y `Terminada`; día 0 hecho** (resultado en el apartado D, abajo, y en la sección 5; la evidencia P1 a P5 está en [evidencia-08-03](../../_planificacion/10_epicas/epica-08-frontend/evidencia-08-frontend/evidencia-08-03.md), conformes, y P6, opcional, no se hizo; tres advertencias, sin bloquear). ~~**Estado (2026-12-18): hecho en local, `En revisión`; sin commit, etiqueta ni despliegue.** El día 0 queda para después del despliegue (apartado D).~~

**Medido en local antes de entregar** [verificado; equipo del desarrollador, base de pruebas y datos inventados, no el servidor]:

| Qué | Antes | Después |
| :-- | :---- | :------ |
| Suite (`python manage.py test pedidos`) | 1.184 pruebas, `OK`, 2 omitidas (1.088 s) | 1.224 pruebas (las mismas más 40 nuevas), `OK`, 2 omitidas, 1.028 s |
| `makemigrations --check --dry-run` | `No changes detected` | `No changes detected` |
| `check` | sin problemas | sin problemas |
| `check --deploy` (`DEBUG=False`, `SEGURIDAD_PRODUCCION=True`, clave generada) | solo `W005` y `W021` | solo `W005` y `W021` |
| `collectstatic --noinput --dry-run` | 133 archivos (130 del admin y los 3 propios) | los mismos 133 y los mismos 3 propios (`static/` sin cambios) |
| `base.html` | 332 líneas | 75 líneas, más siete parciales en `templates/partials/` |
| `{% include %}` literales | 0 | 34 (3 en la base, 16 en el menú, 1 en el acceso, 10 en los listados y 4 en las páginas de eliminar) |
| HTML de 21 pantallas (normalizado: espacios, tokens y la hora de un registro) | — | **20 idénticas**; el acceso difiere solo por la configuración de Tailwind unificada (D3 = A: gana el comentario y el color `border-dark`, que el acceso no usa) |
| Consultas por pantalla (21 pantallas) | 0 a 8 | **las mismas** en las 21 |
| Tiempo de dibujo por pantalla (mediana de 15, equipo del desarrollador) | 5 a 30 ms | dentro del ruido: dos corridas «después» difieren entre sí más (hasta un 30 %) que contra el «antes»; sin costo medible de los 16 `{% include %}` del menú |
| Peso del HTML por pantalla (sin comprimir) | — | +309 a +354 B en las pantallas con menú (+0,5 a +1,6 %) y +87 B en el acceso: espacios en blanco de los parciales |
| Diez pantallas × 2 anchos × 2 modos (40 revisiones, Playwright en el 8001) | — | las mismas peticiones (7 el acceso y 12 las demás), el mismo mayor `scrollHeight`, elementos, hojas y enlace activo con su acordeón; la huella del DOM idéntica salvo «Nuevo pedido» (lleva un token aleatorio) |

**Aviso (`AGENTS.md`, sección 11):** nada aumenta el arranque en frío, el disco ni las consultas por página. **La 404 y la 500 propias no se ven en el servidor de pruebas del 8001** (`DEBUG` activo); las cubre la suite, porque extienden la base, y la 404, la comprobación P3. **Un defecto que se conserva a propósito:** en pedidos y cotizaciones los controles de página no se ven bajo 640 px (medido a 360 px: 2 enlaces, 0 visibles); se propone en el registro, sección 4.

#### A. Antes (en tu PC)

1. `python manage.py test pedidos` en verde (1.224 pruebas y 2 omitidas medidas el 2026-12-18; vuelve a contarlas); `makemigrations --check --dry-run` → `No changes detected`; `check` sin problemas; `check --deploy` (con `DEBUG=False`, `SEGURIDAD_PRODUCCION=True` y una clave generada) solo con `W005` y `W021`.
2. `git log --oneline v8.1-estaticos-plantillas..main`: lo que viaja con la etiqueta. Si una iteración de la Épica 14 entró a `main`, viaja junta y se decide antes (RDA-007).
3. `git diff --stat v8.1-estaticos-plantillas HEAD -- . ":(exclude)_planificacion" ":(exclude)docs"` debe mostrar **solo**: `templates/base.html` y `templates/registration/login.html`; los siete archivos nuevos de `templates/partials/`; los cinco listados (`cliente_list.html`, `cotizacion_list.html`, `pago_list.html`, `pedido_list.html` y `producto_list.html`) y cuatro páginas de eliminar (`cliente_`, `cotizacion_`, `pago_` y `producto_confirm_delete.html`); `pedidos/tests/test_parciales.py` (nuevo) y `test_plantillas_y_estaticos.py` (G5 a G11 y `MINIMO_STATIC` de 6 a 4); y los textos de `AGENTS.md`, `DESIGN.md` y `README.md` si el desarrollador los edita en el mismo commit. **Los diffs de `static/`, `PedidosApp/settings.py`, `requirements.txt`, `pedidos/migrations`, `pedidos/models` y `pedidos/views` salen vacíos.** `pedido_confirm_delete.html`, `cotizacion_form.html`, `cotizacion_pdf.html` y `restaurar_bd.html` **no** aparecen.

#### B. Orden del despliegue (día 0, sin escribir datos de prueba)

Desde la consola de PythonAnywhere (Bash), parado en la raíz del proyecto y con el entorno virtual activo (variables `PROYECTO` y `VENV` de la sección 0).

1. Etiqueta anotada y `git push` (sección 1); en el PC, el diff de A.
2. **Checkout** (3.2): `git fetch origin --tags` y `git checkout v8.2-parciales-plantilla` (nunca `git pull`); `git describe --tags` → `v8.2-parciales-plantilla`; `git status --short` **vacío**.
3. **Sin `collectstatic`.** El paso 3.5 debe salir vacío: `git diff --stat v8.1-estaticos-plantillas v8.2-parciales-plantilla -- static pedidos/static` no muestra nada. **Si muestra algo, no es esta iteración: detente y avisa.**
4. **Antes del Reload, comprobar que cada plantilla se carga** (P1 de la evidencia):

   ```bash
   python manage.py shell -c "from django.template.loader import get_template as g; [g(n) for n in ('base.html','404.html','500.html','registration/login.html','partials/_head.html','partials/_nav.html','partials/_nav_item.html','partials/_mensajes.html','partials/_paginacion.html','partials/_estado_vacio.html','partials/_confirmacion_post.html')]; print('plantillas OK')"
   ```

   imprime `plantillas OK`. *(Compilar una plantilla no resuelve los `{% include %}` de adentro: eso lo cubre la guardia G5 en tu PC; esta línea solo comprueba que los archivos existen en el servidor.)*
5. `python manage.py makemigrations --check --dry-run` → `No changes detected`; `migrate --plan` → `No planned migration operations.`; `check --deploy` → solo `W005` y `W021`. Si sale otra cosa, **no recargues**: `git checkout v8.1-estaticos-plantillas`.
6. **Un solo Reload** (3.6) con una sola línea `Starting uWSGI`; anota su hora y el `aplicacion_lista` de `arranque-en-frio.md` (referencia de la `v8.1`: 0,49 s y `ready_in` 1 s, una sola muestra).
7. **Día 0** (P2 a P5), **sin escribir datos de prueba**: el acceso con estilos; el listado de pedidos con el menú a la izquierda, «Pedidos» abierto y «Listado Pedidos» marcado; la página 2 de un listado (con y sin una búsqueda); la página de eliminar **solo para mirarla, sin enviarla**; una dirección que no existe (la 404 con su menú); y, **al final**, «Cerrar Sesión» y volver a entrar (si el token CSRF se hubiera perdido en el parcial del menú, aquí aparecería un `403`). `server.log` desde el último `Starting uWSGI`: **cero** `TemplateDoesNotExist` y **ningún** `nivel=ERROR` nuevo.
8. Cierra el día 0 antes de la fecha de «Run until» de la web app (**2027-01-15** [dicho por el desarrollador, 2026-12-15]) o renueva antes.

#### C. Retroceso

- `retroceso.md`, **caso 1** (sin migraciones): `git checkout v8.1-estaticos-plantillas`, `python manage.py check` y un Reload. **No hace falta `collectstatic`**: esta iteración no cambia `static/`, así que `staticfiles/` es la misma que la de la `v8.1` [derivado]. (**Ojo:** un retroceso aún más atrás, a `v7.5-deuda-tecnica-menor`, **sí** lo exige, porque `staticfiles/pedidos/` se borró el 2026-12-18.)
- **Se retrocede** ante una aplicación que no levanta, un `TemplateDoesNotExist` en cualquier pantalla, el acceso o el listado de pedidos sin estilos, el menú ausente o con el acordeón equivocado, un **`403` al cerrar sesión o al enviar un formulario** (señal de un `csrf_token` perdido por un `only`), o `makemigrations --check` distinto de `No changes detected`.
- **No hay datos que deshacer.** Con el checkout de vuelta, Git borra `templates/partials/` del servidor.

#### D. Resultado del día 0 (checkout 2026-12-18, Reload 2026-12-19) [consola, dicho]

El detalle está en la fila de la sección 5, en la [evidencia 08-03](../../_planificacion/10_epicas/epica-08-frontend/evidencia-08-frontend/evidencia-08-03.md) (P1 a P5 conformes; P6, opcional, no se hizo) y en la [bitácora de cierre](../../_planificacion/99_bitacora/epica-08-frontend/bitacora-08-03-cierre.md). Lo que difirió de lo escrito arriba o quedó sin hacer:

- **Etiqueta y respaldo:** etiqueta anotada con objeto `cbd968c` sobre `cc6d246` [verificado con `git rev-parse` y `git cat-file -t`, solo lectura]. `cc6d246` incluye los textos de `AGENTS.md`, `DESIGN.md` y `README.md`; la evidencia (`476a99b`) es posterior y **no viaja** con la etiqueta [verificado con `git log`]. **Sin respaldo previo**, como decía la iteración (sin migraciones; punto 5 de la sección 2).
- **Antes del despliegue** (apartado A): la etiqueta trae **4 commits** desde `v8.1-estaticos-plantillas` y, fuera de `_planificacion/` y `docs/`, **23 archivos (+966 −483)**: `base.html` y `login.html`, los siete parciales, los cinco listados, cuatro páginas de eliminar, las dos pruebas (`test_parciales.py` nueva y `test_plantillas_y_estaticos.py`) y `AGENTS.md`, `DESIGN.md` y `README.md` [verificado con `git diff --shortstat`]. Los diffs de `static`, `pedidos/static`, `pedidos/migrations`, `pedidos/models`, `pedidos/views`, `settings.py` y `requirements.txt` salen **vacíos** [verificado]. En el PC, la suite sobre el código de la etiqueta dio **1.224 pruebas `OK`, 2 omitidas, 2.127 s** [consola]; es la corrida del desarrollador, el agente no la repitió.
- **Checkout** (paso 2) [consola]: el 2026-12-18, por la tarde; `git describe --tags` → `v8.2-parciales-plantilla` y `git status --short` vacío. **`git diff --stat v8.1-estaticos-plantillas v8.2-parciales-plantilla -- static pedidos/static` sin salida**: el paso 3 se saltó y no hubo `collectstatic`.
- **La prueba central** (pasos 4 y 5) [consola]: `get_template` de las 11 plantillas → `plantillas OK`; `makemigrations --check --dry-run` → `No changes detected`; `migrate --plan` sin operaciones (solo el aviso `mysql.W002`, ya conocido); `check --deploy` solo con `W005` y `W021`. El `ls` de `templates/partials` **no se ejecutó**: lo cubre cada carga por nombre [derivado].
- **El Reload (desfase declarado):** el checkout y el Reload no fueron el mismo día: el Reload se hizo el **2026-12-19, a las 08:41:09** (hora de Chile), unas **13 horas** después. Entre ambos la aplicación siguió con el código ya cargado en memoria y los registros no muestran errores en ese tramo. **Un solo `Starting uWSGI`**, `aplicacion_lista` **0,62 s** y `ready_in` 2 s [consola]: dentro del rango conocido (0,28 a 0,69 s), en su parte alta, frente a los 0,49 s y 1 s de la `v8.1`; **una sola muestra**, no se atribuye al cambio (las plantillas se leen al dibujar la primera página [inferido]); la fila abierta del registro sigue abierta.
- **Las pantallas** (paso 7) [dicho]: los seis puntos de P3 conformes (acceso; listado de pedidos con el menú y «Listado Pedidos» marcado; página 2 con y sin búsqueda; página de eliminar solo mirada; 404 propia con su menú; «Cerrar Sesión» y volver a entrar), **sin 403 y sin errores 500**. P4 (2026-12-19): la búsqueda «xxxxxx» en el listado de pedidos mostró el ícono y «No se encontraron pedidos. Intenta con otra búsqueda o crea uno nuevo.». Sin capturas ni detalle de qué listado se usó en el punto 3 ni de si se vieron los dos modos del punto 1.
- **Registros** (P5) [consola]: `TemplateDoesNotExist` **0 antes y 0 después**; desde el último `Starting uWSGI`, **0** coincidencias de `Traceback`, `OperationalError`, `IntegrityError`, «gone away» y `TemplateDoesNotExist`; `nivel=ERROR` en `server.log` **7 antes y 7 después** (igual que la `v8.1`); `error.log` sin entradas nuevas desde el Reload. Los dos primeros `grep -c` de la línea base fallaron porque el comando entregado omitía la ruta de `server.log` (error del comando, ya corregido; no es del código).
- **Retroceso:** no se usó.
- **Sin observar o no informado:** la 500 propia (no se provoca en producción; solo la cubren las pruebas), «Nuevo pedido» y el detalle de un pedido con datos reales, el celular (P6: el defecto de los controles de página bajo 640 px sigue medido solo a 360 px en el servidor de pruebas), el costo de dibujar la primera página en frío y el contador de CPU de las consolas.

### 3.27 Despliegue de la 08-04 (`v8.3-plantillas-carpetas`): plantillas en carpetas por dominio

La 08-04 pasa las 29 plantillas de pantalla de `pedidos/templates/pedidos/` a diez carpetas de dominio (`pedidos/`, `clientes/`, `cotizaciones/`, `productos/`, `pagos/`, `base_de_datos/`, `estadisticas/`, `trabajo_semanal/`, `panel/` y `pdf/`), **sin cambiar ni una línea de su contenido**. Cambian los nombres con que las vistas las piden (por ejemplo, `pedidos/cliente_list.html` pasa a `pedidos/clientes/cliente_list.html`). **Ninguna pantalla cambia. Sin migraciones, sin `pip`, sin `collectstatic` y sin respaldo previo obligatorio** (no toca datos, esquema ni `static/`; el respaldo de los días 1 y 15 sigue su curso). Detalle en la [iteración 08-04](../../_planificacion/10_epicas/epica-08-frontend/iteracion-08-04-plantillas-en-carpetas-semanticas.md), la [bitácora de ejecución](../../_planificacion/99_bitacora/epica-08-frontend/bitacora-08-04-ejecucion.md) y la [evidencia 08-04](../../_planificacion/10_epicas/epica-08-frontend/evidencia-08-frontend/evidencia-08-04.md) (P1 a P5). **Etiqueta** `v8.3-plantillas-carpetas` (D4). Partida y retroceso: `v8.2-parciales-plantilla`.

**El Reload es obligatorio y va justo después del checkout.** El proceso que sigue corriendo tiene en memoria el código viejo y pide las plantillas en su lugar anterior: entre el checkout y el Reload, falla toda pantalla que todavía no haya dibujado desde que arrancó (`TemplateDoesNotExist`).

**Estado (2026-12-22): desplegada como `v8.3-plantillas-carpetas` y `Terminada`; día 0 hecho** (resultado en el apartado D, abajo, y en la sección 5; P1 a P5 en la [evidencia 08-04](../../_planificacion/10_epicas/epica-08-frontend/evidencia-08-frontend/evidencia-08-04.md), conformes). ~~**Estado (2026-12-22): hecho en local, `En revisión`; sin commit, etiqueta ni despliegue.** El día 0 queda para después del despliegue (apartado D).~~

#### A. Antes (en tu PC)

1. `python manage.py test pedidos` en verde; `makemigrations --check --dry-run` → `No changes detected`; `check` sin problemas; `check --deploy` (con `DEBUG=False`, `SEGURIDAD_PRODUCCION=True` y una clave generada) solo con `W005` y `W021`. **El agente no corrió esta última variante** (un hook le impide armar la clave): córrela tú.
2. `git log --oneline v8.2-parciales-plantilla..main`: lo que viaja con la etiqueta. Si una iteración de la Épica 14 entró a `main`, viaja junta y se decide antes (RDA-007).
3. `git diff -M --stat v8.2-parciales-plantilla HEAD -- . ":(exclude)_planificacion" ":(exclude)docs"` debe mostrar **solo**: 29 renombrados sin cambios de contenido en `pedidos/templates/pedidos/`; los nueve módulos de `pedidos/views/`; `scripts/diagnostico/tiempo_pdf_cotizacion.py`; nueve archivos de `pedidos/tests/`; y `AGENTS.md` y `README.md` ~~si el desarrollador los edita en el mismo commit~~ (el desarrollador los editó en un commit aparte, `b0f4d1f`, que viaja con la etiqueta). Los diffs de `static/`, `templates/`, `PedidosApp/`, `requirements.txt`, `pedidos/migrations`, `pedidos/models` y `pedidos/urls.py` salen **vacíos**.

#### B. Orden del despliegue (día 0, sin escribir datos de prueba)

Desde la consola de PythonAnywhere (Bash), parado en la raíz del proyecto y con el entorno virtual activo (variables `PROYECTO` y `VENV` de la sección 0). **Los pasos 2 a 5 se hacen seguidos, en pocos minutos. Anota la hora del checkout y la del Reload.**

1. Etiqueta anotada y `git push` (sección 1); en el PC, el diff de A.
2. **Checkout** (3.2): `git fetch origin --tags` y `git checkout v8.3-plantillas-carpetas` (nunca `git pull`); `git describe --tags` → `v8.3-plantillas-carpetas`; `git status --short` **vacío**.
3. **Sin `collectstatic`.** `git diff --stat v8.2-parciales-plantilla v8.3-plantillas-carpetas -- static pedidos/static` no muestra nada. **Si muestra algo, no es esta iteración: detente y avisa.**
4. **Antes del Reload, comprobar que cada plantilla se carga** desde su carpeta:

   ```bash
   python manage.py shell -c "from pathlib import Path; from django.template.loader import get_template as g; n=[p.relative_to(b).as_posix() for b in (Path('templates'), Path('pedidos/templates')) for p in sorted(b.rglob('*.html'))]; [g(x) for x in n]; print(len(n), 'plantillas OK')"
   ```

   imprime `40 plantillas OK` (11 globales y parciales más 29 de pantalla; medido así en local). Además, `find pedidos/templates -maxdepth 2 -name '*.html' | wc -l` → `0` (ninguna suelta). *(Comprueba que los archivos existen y compilan; no que cada vista pida el nombre correcto: eso lo cubre la guardia G13 en tu PC y el día 0 en pantalla.)* **Si algo falla, no recargues:** `git checkout v8.2-parciales-plantilla`.
5. `python manage.py makemigrations --check --dry-run` → `No changes detected`; `migrate --plan` → `No planned migration operations.`; `check --deploy` → solo `W005` y `W021`. Luego, **de inmediato, un solo Reload** (3.6), con una sola línea `Starting uWSGI`; anota su hora y el `aplicacion_lista` de `arranque-en-frio.md` (referencia de la `v8.2`: 0,62 s y `ready_in` 2 s, una sola muestra).
6. **Día 0** (P2 a P5 de la evidencia), **sin escribir datos de prueba**: una pantalla por carpeta y, además, las que casi nadie abre («Estadísticas BD», «Respaldar BD», «Restaurar BD», convertir una cotización y duplicar un pedido), **solo para mirarlas, sin enviar nada**. El panel (`/`) corre la mantención diaria del día: es lo normal. `server.log` desde el último `Starting uWSGI`: **cero** `TemplateDoesNotExist` y **ningún** `nivel=ERROR` nuevo.
7. Cierra el día 0 antes de la fecha de «Run until» de la web app (**2027-01-15** [dicho por el desarrollador, 2026-12-15]) o renueva antes.

#### C. Retroceso

- `retroceso.md`, **caso 1** (sin migraciones): `git checkout v8.2-parciales-plantilla`, `python manage.py check` y un Reload. **No hace falta `collectstatic`**: esta iteración no cambia `static/`. Git devuelve las 29 plantillas a su lugar anterior.
- **Se retrocede** ante una aplicación que no levanta, un `TemplateDoesNotExist` en **cualquier** pantalla (incluida una que se usa poco, como «Restaurar BD» o «Convertir») o `makemigrations --check` distinto de `No changes detected`.
- **Si se hizo el checkout y no el Reload:** basta `git checkout v8.2-parciales-plantilla`; el proceso que sigue corriendo vuelve a encontrar sus plantillas.
- **No hay datos que deshacer.**

#### D. Resultado del día 0 (2026-12-22, hora de Chile) [consola, dicho]

El detalle está en la fila de la sección 5, en la [evidencia 08-04](../../_planificacion/10_epicas/epica-08-frontend/evidencia-08-frontend/evidencia-08-04.md) (P1 a P5 conformes) y en la [bitácora de cierre](../../_planificacion/99_bitacora/epica-08-frontend/bitacora-08-04-cierre.md).

- **Etiqueta** `v8.3-plantillas-carpetas`: anotada, con objeto `71e814f` sobre `b0f4d1f` [verificado con `git rev-parse` y `git cat-file -t`, en local y solo lectura]. Trae **5 commits** desde `v8.2-parciales-plantilla` y, fuera de `_planificacion/` y `docs/`, **50 archivos (+197 −68)**, incluidos `AGENTS.md` y `README.md`; los diffs de `static`, `pedidos/static`, `templates`, `pedidos/migrations`, `pedidos/models`, `PedidosApp`, `pedidos/urls.py` y `requirements.txt` salen **vacíos** [verificado]. El commit de la evidencia (`05dac29`) es posterior y **no viaja** con la etiqueta.
- **En el PC, antes** [dicho]: 1.230 pruebas `OK`, 2 omitidas; `check --deploy` con la configuración de producción solo con `W005` y `W021`.
- **Línea base del servidor** (16:03:51) [consola]: `v8.2-parciales-plantilla`, árbol limpio, `TemplateDoesNotExist` 0 y `nivel=ERROR` **9** (la referencia de la `v8.2` era 7; los dos de más son `OSError: write error` anteriores al despliegue, AUD-04-004).
- **Respaldo previo (no obligatorio):** el desarrollador descargó uno nuevo antes de desplegar [dicho]. A las 15:53:27, `error.log` registra la rotación que eliminó el respaldo del 05-12 [consola], atribuida a ese respaldo nuevo [inferido].
- **Checkout** (16:06:36) [consola]: `git describe --tags` → la etiqueta; `git status --short` vacío; diff de `static` y `pedidos/static` sin salida (sin `collectstatic`).
- **Antes del Reload** [consola]: `40 plantillas OK`; ninguna suelta; las diez carpetas, sin otras; `makemigrations --check --dry-run` → `No changes detected`; `migrate --plan` sin operaciones (solo `mysql.W002`, conocido); `check --deploy` solo con `W005` y `W021`.
- **Reload** [consola]: un solo `Starting uWSGI` a las **16:07:45**, 1 min 9 s después del checkout [derivado]; `aplicacion_lista` **0,41 s** y `ready_in` 2 s (dentro del rango de 0,28 a 0,69 s; una sola muestra, no atribuida al cambio).
- **Pantallas** [dicho]: las de P3 (una por carpeta, el panel y el cierre de sesión) y las de P4 (las tres de base de datos, «Convertir en Pedido» y «Reabrir Pedido», que es la pantalla de duplicar), sin problemas ni errores 500 y sin enviar nada. No se anotó cuál de las dos pantallas de estadísticas se abrió. Sin capturas.
- **Registros** [consola]: 0 coincidencias de `Traceback`, `OperationalError`, `IntegrityError`, «gone away» y `TemplateDoesNotExist` desde el arranque; `nivel=ERROR` **9 antes y 9 después**; `TemplateDoesNotExist` 0 y 0 (repetidos cerca de las 16:17, tras abrir convertir y reabrir: 9 y 0); `error.log` sin entradas nuevas desde antes del Reload.
- **Retroceso:** no se usó [inferido].
- **Sin observar:** cuánto cuesta dibujar la primera página en frío en el servidor.

### 3.28 Despliegue de la 08-05, parte A (`v8.4-tailwind-local`): estilos compilados

Los estilos dejan de generarse en el navegador desde `cdn.tailwindcss.com`: viajan compilados en `static/css/tailwind.css`, versionado en Git. **El servidor no necesita Node.** En producción los estáticos propios pasan a pedirse con huella (`STORAGES` con manifiesto, solo con `SEGURIDAD_PRODUCCION=True`). Las pantallas se ven igual. Sin migraciones, sin `pip` y sin respaldo previo obligatorio; **con `collectstatic`**. Detalle en la [iteración 08-05](../../_planificacion/10_epicas/epica-08-frontend/iteracion-08-05-compilacion-local-de-tailwind-con-pnpm.md) y su [bitácora](../../_planificacion/99_bitacora/epica-08-frontend/bitacora-08-05-ejecucion.md). **Etiqueta** `v8.4-tailwind-local`; retroceso: `v8.3-plantillas-carpetas`.

> **Orden: checkout, `collectstatic` y recién Reload.** Sin `collectstatic`, **todo el sitio da error 500** (`Missing staticfiles manifest entry`).
>
> **La etiqueta va sobre `000af1e` o un commit posterior. Nunca sobre `82493f1`:** trae el código sin `tailwind.css` y daría error 500 en todas las páginas.

**Estado (2026-12-22): desplegada como `v8.4-tailwind-local` sobre `f612214`; día 0 hecho** (resultado en el apartado D, abajo, y en la sección 5; P1 a P7 en la [evidencia 08-05](../../_planificacion/10_epicas/epica-08-frontend/evidencia-08-frontend/evidencia-08-05.md)). ~~La parte B (`v8.5`) no ha empezado.~~ La parte B está en 3.29.

#### A. Antes (en tu PC)

1. `python manage.py test pedidos` en verde; `makemigrations --check --dry-run` → `No changes detected`; `check` sin problemas.
2. `check --deploy` con `DEBUG=False`, `SEGURIDAD_PRODUCCION=True` y una clave generada (sección 2): solo `W005` y `W021`.
3. `git status --short` vacío; etiqueta anotada y `git push` (sección 1).
4. `git diff --stat v8.3-plantillas-carpetas v8.4-tailwind-local -- static` muestra **solo** `static/css/tailwind.css`; el mismo comando con `-- requirements.txt pedidos/migrations` sale vacío.

#### B. Orden del despliegue (día 0, sin escribir datos de prueba)

Consola Bash de PythonAnywhere, en la raíz del proyecto y con el entorno virtual activo (sección 0).

1. **Línea base:** `git describe --tags` → `v8.3-plantillas-carpetas`; `git status --short` vacío; `du -sh staticfiles`; conteo de `nivel=ERROR` (3.7).
2. `grep -c "^SEGURIDAD_PRODUCCION=True$" .env` → `1`. Si da otra cosa, detente.

**Los pasos 3 a 6 van seguidos, en pocos minutos. Anota la hora del checkout y la del Reload.**

3. **Checkout** (3.2):

   ```bash
   git fetch origin --tags
   git checkout v8.4-tailwind-local
   git describe --tags
   ```

4. **`collectstatic`**, antes del Reload:

   ```bash
   python manage.py collectstatic --noinput
   ```

   Lee la salida: termina con `… static files copied …, N post-processed` y sin `Traceback`. Se espera 1 archivo copiado (`tailwind.css`) y los otros 133 sin cambios [inferido, no medido]; anota la línea real. **Si falla, no recargues:** vuelve a la `v8.3` (apartado C).

5. **Comprobar la huella, antes del Reload:**

   ```bash
   test -f staticfiles/staticfiles.json && echo "manifiesto presente"
   python manage.py shell -c "from django.templatetags.static import static; print(static('css/tailwind.css'))"
   ```

   Debe imprimir `/static/css/tailwind.1e1745f07f60.css`: el nombre lleva 12 caracteres sacados del contenido (valor calculado desde el archivo de `000af1e`; si vuelves a compilar, cambia). Si sale **sin** huella, la configuración de producción no está activa; si sale `ValueError`, falta `collectstatic`. En los dos casos, **no recargues**.

6. **Un solo Reload** (3.6), con una sola línea `Starting uWSGI`.
7. **Comprobar desde tu PC** (PowerShell 7), sin iniciar sesión:

   ```powershell
   curl.exe -s https://<dominio>/accounts/login/ | Select-String 'tailwind'
   curl.exe -sI https://<dominio>/static/css/tailwind.1e1745f07f60.css
   ```

   La primera muestra `tailwind.<huella>.css` y ninguna línea con `cdn.tailwindcss.com`; la segunda responde `200`.

8. **Día 0:**
   - Acceso, listado, «Nuevo pedido», un detalle, Estadísticas y «Base de Datos» se ven como antes, en claro y oscuro.
   - En las herramientas del navegador, pestaña Red: `tailwind.<huella>.css` responde 200 y no hay ninguna petición a `cdn.tailwindcss.com`.
   - `server.log`: un solo `Starting uWSGI`, sin `TemplateDoesNotExist` ni `TemplateSyntaxError`, y el conteo de `nivel=ERROR` igual antes y después.
9. `du -sh staticfiles` otra vez y responde las preguntas P1 a P7 de la iteración («Preguntas de evidencia»).

#### C. Retroceso

```bash
git checkout v8.3-plantillas-carpetas
git describe --tags
python manage.py collectstatic --noinput
python manage.py check
```

y **Reload**. La `v8.3` no define `STORAGES`: vuelve a pedir los nombres sin huella, que siguen en `staticfiles/`, y vuelve a pedir el CDN. El manifiesto y las copias con huella quedan sin uso (1,42 MiB medidos en local) y no molestan. No hay datos que deshacer.

**Se retrocede** si la aplicación no levanta, si cualquier pantalla responde 500, se ve sin estilos o queda distinta al punto de impedir el trabajo.

#### D. Resultado del día 0 (2026-12-22, hora de Chile) [consola, dicho, captura]

El detalle está en la fila de la sección 5, en la [evidencia 08-05](../../_planificacion/10_epicas/epica-08-frontend/evidencia-08-frontend/evidencia-08-05.md) y en la [bitácora de cierre](../../_planificacion/99_bitacora/epica-08-frontend/bitacora-08-05-cierre.md).

- **Etiqueta** `v8.4-tailwind-local`: anotada, con objeto `70c76ab` sobre `f612214` [verificado con `git rev-parse` y `git cat-file -t`, en local y solo lectura]. Trae **10 commits** desde `v8.3-plantillas-carpetas` y, fuera de `_planificacion/` y `docs/`, **19 archivos (+1491 −43)**; en `static/` solo `tailwind.css`, y los diffs de `requirements.txt` y `pedidos/migrations` salen vacíos [verificado].
- **Línea base** [consola]: `git status --short` vacío, `v8.3-plantillas-carpetas`, `SEGURIDAD_PRODUCCION=True`. Inicio 22:49:59.
- **`collectstatic`** [consola]: `1 static file copied, 133 unmodified, 134 post-processed` (la cifra esperada en B.4, que estaba inferida); `staticfiles.json` presente. `du -sh staticfiles`: 1,9M antes y 3,9M después, más que los 1,42 MiB estimados en local (evidencia, P2).
- **Huella** [consola]: `tailwind.1e1745f07f60.css`, el nombre calculado en B.5; responde 200 con `Content-Encoding: gzip`, `Vary` y `Last-Modified`, sin `Cache-Control`, `Expires` ni `ETag`.
- **Reload** [consola]: un solo `Starting uWSGI` a las **22:50:47**; `aplicacion_lista` **0,52 s** (anterior 0,41); `ready_in` no se leyó. La primera consulta mostró la línea de las 16:07:45; repetida a las 02:02 UTC, la nueva (causa no investigada).
- **Pantallas** [dicho]: las de B.8, en claro y oscuro, también en el teléfono, sin diferencias ni errores.
- **Red en «Nuevo pedido»** [captura, una muestra]: 16 peticiones de red, 390 kB transferidos; `tailwind.css` 14,0 kB transferidos (85,7 kB); ninguna petición al CDN de Tailwind.
- **Registros** [consola]: `nivel=ERROR` **9 antes y 9 después**; 0 `Traceback`, errores de plantilla o de manifiesto.
- **Cookies** [captura]: solo `csrftoken` y `sessionid`; ninguna `_ga`.
- **Retroceso:** no se usó [inferido].

### 3.29 Despliegue de la 08-05, parte B (`v8.5-contraste-amarillo`): contraste del amarillo

En modo claro, el texto `primary` pasa de `#FBBF24` a `#854D0E`; en modo oscuro y en los fondos amarillos no cambia nada. Seis enlaces oscurecen al pasar el puntero en modo claro y `index.css` cambia `cursive` por `sans-serif`. Sin migraciones, sin `pip`, sin Node en el servidor y sin respaldo previo obligatorio; **con `collectstatic`**. Detalle en la [iteración 08-05](../../_planificacion/10_epicas/epica-08-frontend/iteracion-08-05-compilacion-local-de-tailwind-con-pnpm.md). **Etiqueta** `v8.5-contraste-amarillo`; retroceso: `v8.4-tailwind-local`.

> **Orden: checkout, `collectstatic` y recién Reload.** Igual que en 3.28: con el manifiesto, una huella que falte da error 500.

**Estado (2026-12-23): desplegada como `v8.5-contraste-amarillo` sobre `28b7e8e`; día 0 hecho** (apartado D y sección 5). ~~Sin desplegar.~~

#### A. Antes (en tu PC)

1. `python manage.py test pedidos` en verde; `makemigrations --check --dry-run` → `No changes detected`; `check` sin problemas.
2. `check --deploy` con `DEBUG=False`, `SEGURIDAD_PRODUCCION=True` y una clave generada (sección 2): solo `W005` y `W021`.
3. `git status --short` vacío; etiqueta anotada sobre el último commit de la parte B y `git push` (sección 1).
4. `git diff --stat v8.4-tailwind-local v8.5-contraste-amarillo -- static` muestra **solo** `static/css/index.css` y `static/css/tailwind.css`; el mismo comando con `-- requirements.txt pedidos/migrations` sale vacío.

#### B. Orden del despliegue (día 0, sin escribir datos de prueba)

Consola Bash de PythonAnywhere, en la raíz del proyecto y con el entorno virtual activo (sección 0).

1. **Línea base:** `git describe --tags` → `v8.4-tailwind-local`; `git status --short` vacío; `du -sh staticfiles`; conteo de `nivel=ERROR` (3.7).

**Los pasos 2 a 5 van seguidos. Anota la hora del checkout y la del Reload.**

2. **Checkout** (3.2):

   ```bash
   git fetch origin --tags
   git checkout v8.5-contraste-amarillo
   git describe --tags
   ```

3. **`collectstatic`**, antes del Reload:

   ```bash
   python manage.py collectstatic --noinput
   ```

   Termina con `… static files copied …, N post-processed` y sin `Traceback`. Se esperan 2 archivos copiados (`index.css` y `tailwind.css`) [inferido]; anota la línea real. **Si falla, no recargues:** vuelve a la `v8.4` (apartado C).

4. **Comprobar las huellas, antes del Reload:**

   ```bash
   python manage.py shell -c "from django.templatetags.static import static; print(static('css/tailwind.css'), static('css/index.css'))"
   ```

   Se esperan `/static/css/tailwind.7c90b0111c9d.css` y `/static/css/index.52950b4ef766.css` (calculados desde los archivos; si vuelves a compilar o editas `index.css`, cambian). Si salen sin huella o con `ValueError`, **no recargues**.

5. **Un solo Reload** (3.6), con una sola línea `Starting uWSGI`.
6. **Día 0:**
   - Listado, «Nuevo pedido», un detalle, Trabajo semanal y Estadísticas, en modo claro: los textos que eran amarillos se ven café oscuro y se leen bien; los botones y fondos amarillos, igual.
   - En modo oscuro, todo se ve igual que antes.
   - En «Historial de pagos», al pasar el puntero por un enlace amarillo, se oscurece en claro y sigue amarillo en oscuro.
   - En las herramientas del navegador, pestaña Red: `tailwind.<huella>.css` e `index.<huella>.css` responden 200.
   - `server.log`: un solo `Starting uWSGI`, sin `TemplateSyntaxError`, y el conteo de `nivel=ERROR` igual antes y después.
7. `du -sh staticfiles` otra vez y anota: horas, línea de `collectstatic`, disco, las dos huellas, `aplicacion_lista`, conteo de errores y si alguna pantalla se ve mal.

No hace falta Ctrl+F5: el nombre de los archivos cambia con su contenido.

#### C. Retroceso

```bash
git checkout v8.4-tailwind-local
git describe --tags
python manage.py collectstatic --noinput
python manage.py check
```

y **Reload**. El `collectstatic` es **obligatorio** y va antes del Reload: regenera el manifiesto. No hay datos que deshacer.

#### D. Resultado del día 0 (2026-12-23, hora de Chile) [consola, dicho]

El detalle, y lo que no se verificó, está en la [evidencia 08-05](../../_planificacion/10_epicas/epica-08-frontend/evidencia-08-frontend/evidencia-08-05.md), parte B.

- **Antes, en el PC** [consola]: `check --deploy` solo con `W005` y `W021`; etiqueta anotada `v8.5-contraste-amarillo` publicada (objeto `eef5845`, commit `28b7e8e`).
- **Línea base** [consola]: árbol limpio, `v8.4-tailwind-local`, `staticfiles/` 3,9M, 9 líneas `nivel=ERROR`. Inicio 00:33:58.
- **`collectstatic`** [consola]: 2 copiados, 132 sin cambios, 102 post-procesados.
- **Huellas** [consola]: `tailwind.7c90b0111c9d.css` e `index.52950b4ef766.css`, iguales a las esperadas en B.4.
- **Reload** [consola]: uno, con un solo `Starting uWSGI` a las **00:34:27**; `aplicacion_lista` **0,48 s**.
- **Registros y disco** [consola]: `nivel=ERROR` 9 antes y después; 0 `Traceback`, `TemplateSyntaxError` o `Missing staticfiles`; `staticfiles/` 3,9M.
- **Pantallas** [dicho], sin guardar datos: listado, «Nuevo pedido», detalle, Trabajo semanal y Estadísticas con texto café y fondos amarillos; oscuro sin cambios; puntero correcto en «Historial de pagos»; los dos CSS responden 200. Teléfono, Safari, Firefox y PDF realizados.
- **Retroceso:** no se usó [inferido]. Desde aquí, el destino de retroceso del despliegue siguiente es `v8.5-contraste-amarillo`.

### 3.30 Despliegue de la 08-06, parte A (`v8.6-fuentes-locales`): tipografías propias y `favicon.ico`

Inter y Bebas Neue se sirven desde `static/fonts/` en vez de pedirse a Google, y `/favicon.ico` redirige al ícono SVG en vez de responder 404. **La fuente de íconos sigue viniendo de Google** hasta la parte B. Sin migraciones, sin `pip`, sin Node en el servidor y sin respaldo previo obligatorio; **con `collectstatic`**. Detalle en la [iteración 08-06](../../_planificacion/10_epicas/epica-08-frontend/iteracion-08-06-tipografias-e-iconos-autoalojados.md). **Etiqueta** `v8.6-fuentes-locales`; retroceso: `v8.5-contraste-amarillo`.

> **Orden: checkout, `collectstatic` y recién Reload.** `index.css` apunta a los dos `woff2`: si falta uno, `collectstatic` falla.

**Estado (2026-12-23): desplegada como `v8.6-fuentes-locales` sobre `373f13b`; día 0 hecho** (apartado D y sección 5). ~~Sin desplegar.~~

#### A. Antes (en tu PC)

1. `python manage.py test pedidos` en verde; `makemigrations --check --dry-run` → `No changes detected`; `check` sin problemas.
2. `check --deploy` con `DEBUG=False`, `SEGURIDAD_PRODUCCION=True` y una clave generada (sección 2): solo `W005` y `W021`.
3. `git status --short` vacío; etiqueta anotada sobre el commit de la parte A y `git push` (sección 1).
4. `git diff --stat v8.5-contraste-amarillo v8.6-fuentes-locales -- static` muestra **solo** `css/index.css`, `css/tailwind.css` (cambia su línea de huella) y los cuatro archivos de `fonts/`; los dos `woff2` salen como `Bin`. El mismo comando con `-- requirements.txt pedidos/migrations` sale vacío.

#### B. Orden del despliegue (día 0, sin escribir datos de prueba)

Consola Bash de PythonAnywhere, en la raíz del proyecto y con el entorno virtual activo (sección 0).

1. **Línea base:** `git describe --tags` → `v8.5-contraste-amarillo`; `git status --short` vacío; `du -sh staticfiles`; conteo de `nivel=ERROR` (3.7).

**Los pasos 2 a 5 van seguidos. Anota la hora del checkout y la del Reload.**

2. **Checkout** (3.2):

   ```bash
   git fetch origin --tags
   git checkout v8.6-fuentes-locales
   git describe --tags
   ```

3. **`collectstatic`**, antes del Reload:

   ```bash
   python manage.py collectstatic --noinput
   ```

   Termina con `… static files copied …, N post-processed` y sin `Traceback`. Se esperan 6 archivos copiados (`index.css`, `tailwind.css`, los dos `woff2` y las dos licencias) [inferido]; anota la línea real. **Si falla, no recargues:** vuelve a la `v8.5` (apartado C).

4. **Comprobar las huellas, antes del Reload:**

   ```bash
   python manage.py shell -c "from django.templatetags.static import static as s; print(s('css/index.css'), s('css/tailwind.css'), s('fonts/inter-latin-variable.woff2'), s('fonts/bebas-neue.woff2'))"
   ```

   Se esperan estas cuatro (calculadas desde los archivos; si vuelves a compilar o editas `index.css`, cambian las dos primeras):

   - `/static/css/index.fce476aa96c7.css`
   - `/static/css/tailwind.1fd78a40735a.css`
   - `/static/fonts/inter-latin-variable.773c6eebe6f6.woff2`
   - `/static/fonts/bebas-neue.5853435d21b1.woff2`

   Si salen sin huella o con `ValueError`, **no recargues**.

5. **Un solo Reload** (3.6), con una sola línea `Starting uWSGI`. Entre el checkout y el Reload, una pantalla podría dibujarse con la letra del sistema [inferido]; por eso los pasos van seguidos.
6. **Día 0:**
   - Acceso, listado, «Nuevo pedido», un detalle, Trabajo semanal, Estadísticas y «Base de Datos», en claro y oscuro y en el teléfono: la letra y los títulos se ven igual que antes.
   - El PDF de una cotización se genera igual.
   - En las herramientas del navegador, pestaña Red: `inter-latin-variable.<huella>.woff2` y `bebas-neue.<huella>.woff2` responden 200; a Google solo van la hoja y la fuente de **íconos**, ninguna `css2`.
   - `server.log`: un solo `Starting uWSGI`, sin `TemplateSyntaxError` ni `Missing staticfiles`, y el conteo de `nivel=ERROR` igual antes y después.
7. **Desde tu PC** (PowerShell), con la huella del `woff2` de Inter:

   ```powershell
   curl.exe -sI https://manzagrafica.pythonanywhere.com/static/fonts/inter-latin-variable.773c6eebe6f6.woff2
   curl.exe -sI https://manzagrafica.pythonanywhere.com/favicon.ico
   ```

   El primero: `200` y sus cabeceras de caché. El segundo: `302` con `location: /static/img/favicon.f0b0b950c4eb.svg`.
8. `du -sh staticfiles` otra vez y anota la evidencia, sin nombres ni montos:
   - **P1.** `git status --short` antes; horas del checkout y del Reload.
   - **P2.** Línea final de `collectstatic`; `du -sh staticfiles` antes y después; las cuatro huellas.
   - **P3.** ¿Algo se ve distinto? Pantalla, modo y ancho.
   - **P4.** Red en «Nuevo pedido» sin caché: solicitudes, KB transferidos, tamaño del documento y si viene comprimido (`Content-Encoding`). ¿Alguna petición a Google aparte de los íconos?
   - **P5.** Estado y cabeceras de caché del `woff2`.
   - **P6.** Al pasar a otra pantalla con la caché activada, ¿las fuentes salen de la caché o se vuelven a pedir?
   - **P7.** `aplicacion_lista`, `Starting uWSGI` y `nivel=ERROR`; respuesta de `/favicon.ico`.

#### C. Retroceso

```bash
git checkout v8.5-contraste-amarillo
git describe --tags
python manage.py collectstatic --noinput
python manage.py check
```

y **Reload**. El `collectstatic` es **obligatorio** y va antes del Reload: regenera el manifiesto. No hay datos que deshacer. Vuelven las tres peticiones de fuentes a Google y `/favicon.ico` vuelve a responder 404.

#### D. Resultado del día 0 (2026-12-23, hora de Chile)

El detalle, y lo que no se verificó, está en la [evidencia 08-06](../../_planificacion/10_epicas/epica-08-frontend/evidencia-08-frontend/evidencia-08-06.md).

- **Antes, en el PC** [consola]: `check --deploy` solo con `W005` y `W021`; etiqueta `v8.6-fuentes-locales` publicada sobre `373f13b`. Comparador: 0 capturas sobre 1 px (máximo 0,1 px). Pantallas, PDF y `favicon.ico` en local sin errores [dicho].
- **Línea base** [consola]: árbol limpio, `v8.5-contraste-amarillo`, `staticfiles/` 3,9M, 0 líneas `nivel=ERROR` (el registro rotó; las 9 anteriores están en `server.log.1`). Inicio 09:11:12.
- **`collectstatic`** [consola]: 6 copiados, 132 sin cambios, 106 post-procesados.
- **Huellas** [consola]: `index.fce476aa96c7.css`, `tailwind.1fd78a40735a.css`, `inter-latin-variable.773c6eebe6f6.woff2` y `bebas-neue.5853435d21b1.woff2`, iguales a las esperadas en B.4.
- **Reload** [consola]: un solo `Starting uWSGI` a las **09:12:00**; `aplicacion_lista` **0,45 s**.
- **Registros y disco** [consola]: 0 errores; 0 coincidencias de `Traceback`, `TemplateSyntaxError` o `Missing staticfiles`; `staticfiles/` 4,2M.
- **Desde el PC** [consola]: el `woff2` de Inter responde 200, `font/woff2`, 48.368 bytes, solo con `Last-Modified` (sin `Cache-Control` ni `ETag`); `/favicon.ico` responde 302 a `/static/img/favicon.f0b0b950c4eb.svg`.
- **Pantallas** [dicho]: producción sin errores, en claro y oscuro, en el teléfono (acceso, listado y menú) y el PDF.
- **Red en «Nuevo pedido»** [captura]: 15 peticiones de red (antes, 16), 394 kB transferidos, sin `css2`; con caché, los estáticos propios responden 304.
- **Sin verificar:** Safari y Firefox.
- **Retroceso:** no se usó [inferido]. Desde aquí, el destino de retroceso del despliegue siguiente es `v8.6-fuentes-locales`.

### 3.31 Despliegue de la 08-06, parte B (`v8.7-iconos-svg`): íconos SVG propios

Los íconos dejan de ser una fuente de Google: cada uno se dibuja dentro de la página desde `static/icons/` con la etiqueta `{% icono %}` (`pedidos/templatetags/iconos.py`). Con esto no queda ninguna petición a Google. Sin migraciones, sin `pip`, sin Node en el servidor y sin respaldo previo obligatorio; **con `collectstatic`**. Detalle en la [iteración 08-06](../../_planificacion/10_epicas/epica-08-frontend/iteracion-08-06-tipografias-e-iconos-autoalojados.md). **Etiqueta** `v8.7-iconos-svg`; retroceso: `v8.6-fuentes-locales`.

> **Orden: checkout, `collectstatic` y recién Reload.** La etiqueta lee los SVG desde `static/icons/` del código, así que los íconos se dibujan aunque `collectstatic` no haya corrido; lo que sí necesita es el `index.css` nuevo, que les da el tamaño.

**Estado: desplegado y verificado (2026-12-23), sin retroceso.** Resultado en el apartado D.

#### A. Antes (en tu PC)

1. `python scripts/compilar_css.py`; `python manage.py test pedidos` en verde; `makemigrations --check --dry-run` → `No changes detected`; `check` sin problemas.
2. `check --deploy` con `DEBUG=False`, `SEGURIDAD_PRODUCCION=True` y una clave generada (sección 2): solo `W005` y `W021`.
3. `git status --short` vacío; etiqueta anotada sobre el commit de la parte B y `git push` (sección 1).
4. `git diff --stat v8.6-fuentes-locales v8.7-iconos-svg -- requirements.txt pedidos/migrations` sale vacío.

#### B. Orden del despliegue (día 0, sin escribir datos de prueba)

Consola Bash de PythonAnywhere, en la raíz del proyecto y con el entorno virtual activo (sección 0).

1. **Línea base:** `git describe --tags` → `v8.6-fuentes-locales`; `git status --short` vacío; `du -sh staticfiles`; conteo de `nivel=ERROR` (3.7).

**Los pasos 2 a 4 van seguidos. Anota la hora del checkout y la del Reload.** Entre ambos, el código que sigue en memoria puede leer plantillas nuevas que piden una etiqueta que todavía no conoce, y una pantalla respondería con error 500 [inferido].

2. **Checkout** (3.2):

   ```bash
   git fetch origin --tags
   git checkout v8.7-iconos-svg
   git describe --tags
   ```

3. **`collectstatic`**, antes del Reload:

   ```bash
   python manage.py collectstatic --noinput
   ```

   Termina con `… static files copied …, N post-processed` y sin `Traceback`; anota la línea real. Se esperan copiados los archivos de `icons/` (los SVG y su licencia), `index.css`, `tailwind.css` e `index.js` [inferido]. **Si falla, no recargues:** vuelve a la `v8.6` (apartado C).

4. **Un solo Reload** (3.6), con una sola línea `Starting uWSGI`.
5. **Día 0:**
   - Acceso, listado (con el menú abierto), «Nuevo pedido» (agrega y quita un ítem, **sin guardar**), un detalle, Trabajo semanal, Estadísticas y «Base de Datos», en claro y oscuro y en el teléfono: cada ícono se ve y nada se corre de lugar.
   - Las flechas de paginación, las de ordenar del listado y las de los acordeones del menú responden como antes.
   - En las herramientas del navegador, pestaña Red: **ninguna petición a `fonts.googleapis.com` ni a `fonts.gstatic.com`**.
   - `server.log`: un solo `Starting uWSGI`, sin `TemplateSyntaxError`, sin `Missing staticfiles` y sin líneas de `pedidos.templatetags.iconos` (avisaría que falta un SVG); el conteo de `nivel=ERROR` igual antes y después.
6. `du -sh staticfiles` otra vez y anota la evidencia, sin nombres ni montos:
   - **P1.** `git status --short` antes; horas del checkout y del Reload.
   - **P2.** Línea final de `collectstatic`; `du -sh staticfiles` antes y después.
   - **P3.** ¿Algo se ve distinto? Pantalla, modo y ancho.
   - **P4.** Red en «Nuevo pedido» sin caché: solicitudes, KB transferidos, tamaño del documento y si viene comprimido (`Content-Encoding`). ¿Alguna petición a Google?
   - **P5.** `aplicacion_lista`, `Starting uWSGI` y `nivel=ERROR`.

#### C. Retroceso

```bash
git checkout v8.6-fuentes-locales
git describe --tags
python manage.py collectstatic --noinput
python manage.py check
```

y **Reload**. El `collectstatic` es **obligatorio** y va antes del Reload: regenera el manifiesto. No hay datos que deshacer. Vuelve la fuente de íconos de Google, con sus dos peticiones.

#### D. Resultado del día 0 (2026-12-23, hora de Chile)

- **Antes [consola PC]:** `check --deploy` solo con `W005` y `W021`; `v8.7-iconos-svg` publicada sobre `7a8c45d`. Datos reales, controles y teléfono sin errores [dicho].
- **Línea base [consola]:** árbol limpio, `v8.6-fuentes-locales`, `staticfiles/` 4,2M y 1 línea `nivel=ERROR` (AUD-04-004, de las 14:31:29).
- **Despliegue [consola]:** inicio 17:45:13; `collectstatic` con 114 copiados, 135 sin cambios y 213 post-procesados; huellas `index.e19bb4e1148c.css`, `tailwind.f3f8fee9ad3a.css` e `index.c372f5a2d3af.js`, iguales a las esperadas; un solo `Starting uWSGI` a las 17:45:42.
- **Después [consola]:** `aplicacion_lista` 0,35 s; `nivel=ERROR` 1, igual; 0 `Traceback`, `TemplateSyntaxError`, `Missing staticfiles` o `templatetags.iconos`; `staticfiles/` 5,3M.
- **Pantallas:** producción sin errores, en el navegador y el teléfono, claro y oscuro [dicho]. Listado sin caché: 13 solicitudes, 211 kB, ninguna a Google, y el documento llega con `Content-Encoding: gzip` [captura].
- **Sin verificar:** Safari, Firefox y lector de pantalla real. [Evidencia](../../_planificacion/10_epicas/epica-08-frontend/evidencia-08-frontend/evidencia-08-06.md), parte B.

### 3.32 Despliegue de la 08-07 (`v8.8-librerias-locales`): librerías JavaScript sin CDN

jQuery, Select2 y Summernote se sirven desde `static/vendor/` y solo en las pantallas que las usan; SweetAlert2 se retira y el aviso de «Restaurar BD» pasa a ser un diálogo propio. Con esto ninguna pantalla pide nada fuera del sitio. **Un solo despliegue** (D1 = B). Sin migraciones, sin `pip`, sin Node en el servidor y sin respaldo previo obligatorio; **con `collectstatic`**. Detalle en la [iteración 08-07](../../_planificacion/10_epicas/epica-08-frontend/iteracion-08-07-librerias-javascript-sin-cdn.md). **Etiqueta** `v8.8-librerias-locales`; retroceso: `v8.7-iconos-svg`.

> **Orden: checkout, `collectstatic` y recién Reload.** Con estáticos con huella, una plantilla nueva que pide un archivo de `static/vendor/` responde con error 500 si `collectstatic` no corrió antes.

**Estado: desplegado y verificado (2026-12-23), sin retroceso.** Resultado en el apartado D.

#### A. Antes (en tu PC)

1. `python scripts/compilar_css.py`; `python manage.py test pedidos` en verde; `makemigrations --check --dry-run` → `No changes detected`; `check` sin problemas.
2. `check --deploy` con `DEBUG=False`, `SEGURIDAD_PRODUCCION=True` y una clave generada (sección 2): solo `W005` y `W021`.
3. **«Restaurar BD» en local**, con el `.sql` de prueba que la aplicación rechaza (pasos en la bitácora de la 08-07): Cancelar, Escape y Enter.
4. `git status --short` vacío; etiqueta anotada sobre el commit de la 08-07 y `git push` (sección 1).
5. `git diff --stat v8.7-iconos-svg v8.8-librerias-locales -- requirements.txt pedidos/migrations` sale vacío.

#### B. Orden del despliegue (día 0, sin escribir datos de prueba)

Consola Bash de PythonAnywhere, en la raíz del proyecto y con el entorno virtual activo (sección 0).

1. **Línea base:** `git describe --tags` → `v8.7-iconos-svg`; `git status --short` vacío; `du -sh staticfiles`; conteo de `nivel=ERROR` (3.7).

**Los pasos 2 a 4 van seguidos. Anota la hora del checkout y la del Reload.** Con `DEBUG=False` las plantillas quedan en memoria, pero una que todavía no se haya usado se lee del disco: entre el checkout y el `collectstatic` podría pedir un archivo sin huella y responder con error 500 [inferido].

2. **Checkout** (3.2):

   ```bash
   git fetch origin --tags
   git checkout v8.8-librerias-locales
   git describe --tags
   ```

3. **`collectstatic`**, antes del Reload:

   ```bash
   python manage.py collectstatic --noinput
   ```

   Termina con `… static files copied …, N post-processed` y sin `Traceback`; anota la línea real. Se esperan copiados los archivos de `vendor/`, `index.js`, `restaurar_bd.js` y `tailwind.css` [inferido]. **Si falla, no recargues:** vuelve a la `v8.7` (apartado C).

4. **Un solo Reload** (3.6), con una sola línea `Starting uWSGI`.
5. **Día 0**, con la consola del navegador abierta y la pestaña Red filtrada por terceros:
   - Acceso, panel, listados: sin errores y **ninguna petición a `cdn.jsdelivr.net` ni a `code.jquery.com`**; tampoco cargan jQuery.
   - «Nuevo pedido» y «Nueva cotización» (**sin guardar**): buscador de clientes y de productos, editor con las ayudas en español, agregar un ítem, cambiarle el precio y quitarlo, y cambiar de tema con texto escrito.
   - «Nuevo producto»: la unidad es una lista normal y el editor aparece.
   - «Registrar pago» desde el menú: el buscador de pedidos funciona y la consola **no** dice «$ is not defined» (AUD-05-009).
   - «Restaurar BD»: **solo mirar la pantalla. No elijas un archivo ni aprietes el botón.**
   - Repite en el teléfono, en claro y oscuro.
   - `server.log`: un solo `Starting uWSGI`, sin `Missing staticfiles`; el conteo de `nivel=ERROR` igual antes y después.
6. `du -sh staticfiles` otra vez y anota la evidencia, sin nombres ni montos:
   - **P1.** `git status --short` antes; horas del checkout y del Reload.
   - **P2.** Línea final de `collectstatic`; `du -sh staticfiles` antes y después.
   - **P3.** ¿Algo se ve o se comporta distinto? Pantalla, modo y ancho.
   - **P4.** Red sin caché en el listado y en «Nuevo pedido»: solicitudes y KB transferidos. ¿Alguna petición fuera del sitio?
   - **P5.** `aplicacion_lista`, `Starting uWSGI` y `nivel=ERROR`.

#### C. Retroceso

```bash
git checkout v8.7-iconos-svg
git describe --tags
python manage.py collectstatic --noinput
python manage.py check
```

y **Reload**. El `collectstatic` es **obligatorio** y va antes del Reload: regenera el manifiesto. No hay datos que deshacer. Vuelven los CDN y SweetAlert2.

#### D. Resultado del día 0 (2026-12-23, hora de Chile)

- **Antes [consola PC]:** `check --deploy` solo con `W005` y `W021`; `v8.8-librerias-locales` sobre `11fe18f`. En local, «Restaurar BD» abre el aviso con Enter, Escape y «Cancelar» no envían, y al confirmar rechaza el archivo de prueba; pedido, cotización, pago y producto con datos reales, correctos [dicho].
- **Línea base [consola]:** árbol limpio, `v8.7-iconos-svg`, `staticfiles/` 5,3M y 1 línea `nivel=ERROR`.
- **Despliegue [consola]:** checkout 20:50:49; `collectstatic` con 18 copiados, 247 sin cambios y 118 post-procesados; huellas `index.c86c0ef218de.js`, `restaurar_bd.25d899e97cfc.js`, `tailwind.198025814a50.css`, `jquery.min.2c872dbe60f4.js` y `select2.min.7c98b05dd4f3.js`, iguales a las del repositorio; un solo Reload, con `Starting uWSGI` a las 20:51:20.
- **Después [consola]:** `aplicacion_lista` 0,33 s; `nivel=ERROR` 1, igual; 0 `Missing staticfiles`; `staticfiles/` 7,2M.
- **Pantallas [dicho]:** consola sin errores y ninguna petición a otro dominio; buscadores y editor en «Nuevo pedido» sin guardar; «Registrar pago» sin «$ is not defined»; nada se ve distinto. «Restaurar BD» solo se miró: el diálogo no se abrió en producción.
- **Red, sin caché, escritorio y modo oscuro [captura]:** listado, 6 solicitudes y 104 kB, sin jQuery (en la `v8.7`, 13 y 211 kB); «Nuevo pedido», 14 (2 `data:`) y 223 kB; «Registrar pago», 10 (1 `data:`) y 173 kB.
- **Sin verificar:** teléfono, modo claro, Safari, Firefox, lector de pantalla, la carga con caché y las cabeceras de `vendor/`. [Evidencia](../../_planificacion/10_epicas/epica-08-frontend/evidencia-08-frontend/evidencia-08-07.md).

### 3.33 Despliegue de la 08-08 (`v8.9-politica-estricta`): la política de contenido pasa a bloquear

El navegador empieza a **bloquear** todo lo que no salga del sitio y todo lo escrito dentro de las páginas. **Un solo despliegue, en dos etapas** (D6 y D7 de la RDA-034): primero observando, después bloqueando. Sin migraciones, sin `pip` y sin respaldo previo obligatorio; **con `collectstatic`** (tres archivos nuevos en `static/js/`). Detalle en la [iteración 08-08](../../_planificacion/10_epicas/epica-08-frontend/iteracion-08-08-politica-de-contenido-estricta.md) y en [politica-de-contenido.md](politica-de-contenido.md). **Etiqueta** `v8.9-politica-estricta`; retroceso: `v8.8-librerias-locales`.

> **La línea `CSP_MODO=observar` va en el `.env` ANTES del checkout.** Sin ella, la `v8.9` arranca bloqueando.

**Estado: desplegado y verificado (2026-12-24), sin retroceso.** Resultado en el apartado E.

#### A. Antes (en tu PC)

1. `python scripts/compilar_css.py`; `python manage.py test pedidos` en verde; `makemigrations --check --dry-run` → `No changes detected`; `check` sin problemas.
2. `check --deploy` con la configuración de producción: solo `W005` y `W021`. En PowerShell:

   ```powershell
   $env:DEBUG = "False"; $env:SEGURIDAD_PRODUCCION = "True"
   $env:SECRET_KEY = python -c "import secrets; print(secrets.token_urlsafe(60))"
   python manage.py check --deploy
   Remove-Item Env:DEBUG, Env:SEGURIDAD_PRODUCCION, Env:SECRET_KEY
   ```

3. En la réplica local, bloqueando: el flujo F6 (superusuario y administrador) y un PDF.
4. `git status --short` vacío; etiqueta anotada sobre el commit de la 08-08 y `git push` (sección 1).
5. `git diff --stat v8.8-librerias-locales v8.9-politica-estricta -- requirements.txt pedidos/migrations` sale vacío.

#### B. Etapa 1 · Observando (día 0, sin escribir datos de prueba)

Consola Bash de PythonAnywhere, en la raíz del proyecto y con el entorno virtual activo (sección 0).

1. En el `.env` del servidor (pestaña **Files**) agrega `CSP_MODO=observar`. La `v8.8` ignora la línea.
2. **Línea base:** `git describe --tags` → `v8.8-librerias-locales`; `git status --short` vacío; conteo de `nivel=ERROR` (3.7); y

   ```bash
   grep -c '^CSP_MODO=observar$' .env
   ```

   Debe responder `1`. **Si responde `0`, no sigas.**
3. **Seguidos y sin pausa** (anota la hora del checkout y la del Reload):

   ```bash
   git fetch origin --tags
   git checkout v8.9-politica-estricta
   git describe --tags
   python manage.py collectstatic --noinput
   ```

   y **un** Reload (3.6). Si `collectstatic` falla, **no recargues:** retrocede (apartado D).
4. Recorre las pantallas **sin guardar**, con la consola filtrada por `Content Security Policy`: la respuesta trae `Content-Security-Policy-Report-Only` y **no aparece ninguna infracción**. No busques `[Report Only]`: el navegador puede no escribirlo. Si aparece una, anota directiva y pantalla y **no pases a la etapa 2**.

#### C. Etapa 2 · Bloqueando (el mismo día o después, con poco uso)

5. Borra la línea `CSP_MODO=observar` del `.env` y haz un Reload.
6. Pestaña **Red**: llega `Content-Security-Policy` y no `…-Report-Only`.
7. **Sin guardar:** panel (gráfico circular y barras), Finanzas, Trabajo semanal (anillo), «Nuevo pedido» (agregar y quitar un ítem, escribir, cambiar de tema), «Nuevo producto» (el valor bruto se calcula solo), «Imprimir», un PDF, ~~«Restaurar BD» (abrir el diálogo y **cancelar**)~~ «Restaurar BD» (**solo mirar la pantalla**) y el administrador; en claro, oscuro y en el teléfono. (**Corregido el 2026-12-24:** sin un archivo elegido el diálogo no se abre, porque el campo es obligatorio, y en producción no se elige ninguno. El diálogo se prueba en local, apartado A.) La consola, sin infracciones ni errores.
8. `server.log`: un solo `Starting uWSGI` por Reload, sin `Missing staticfiles`; `nivel=ERROR` igual antes y después.
9. Los días siguientes, pregunta a quien usa el sistema si algo dejó de responder.

**Evidencia** (`evidencia-08-frontend/evidencia-08-08.md`, sin nombres ni montos): horas de checkout y Reload, nombre y directivas de la cabecera en las dos etapas, conteo de infracciones por pantalla, `nivel=ERROR` antes y después y `aplicacion_lista`.

#### D. Retroceso

| Nivel | Cuándo | Qué |
| :---- | :----- | :-- |
| 1 | Algo dejó de funcionar o de verse | `CSP_MODO=observar` en el `.env` y Reload. Sin código |
| 2 | La falla sigue observando (es del código movido o de los gráficos) | Los comandos de abajo y Reload |

```bash
git checkout v8.8-librerias-locales
git describe --tags
python manage.py collectstatic --noinput
python manage.py check
```

El `collectstatic` va antes del Reload. No hay datos que deshacer. Con el nivel 2 vuelve la política en observación y el contenido guardado vuelve a llegar sin limpiar a los formularios de edición.

#### E. Resultado del día 0 (2026-12-24, hora de Chile)

- **Antes [consola PC]:** suite 1317 `OK` (2 omitidas); `check --deploy` solo con `W005` y `W021`; `v8.9-politica-estricta` sobre `4d951b1`. En local, bloqueando: cabecera correcta, F6, «Respaldar BD», estadísticas de la base, administrador, PDF e «Ingresando…», todo bien [dicho].
- **Línea base [consola]:** árbol limpio, `v8.8-librerias-locales`, `CSP_MODO=observar` en el `.env`, `staticfiles/` 7,2M y 1 línea `nivel=ERROR`.
- **Etapa 1 [consola]:** checkout 11:32:37; `collectstatic` con 5 copiados, 263 sin cambios y 112 post-procesados; huellas `acceso.e454bbb17237.js`, `index.d0a59fb24ccb.js`, `pedido_envio.3443a88e6c84.js`, `producto_bruto.6535d59c4e22.js` y `tailwind.49d88f0b4733.css`, iguales a las del repositorio; `Starting uWSGI` 11:35:06; `aplicacion_lista` 0,60 s. A las 11:39:43 llega `Content-Security-Policy-Report-Only` [captura].
- **Etapa 2 [consola y captura]:** sin `CSP_MODO` en el `.env`; `Starting uWSGI` 11:44:23; a las 11:44:45 llega `Content-Security-Policy`, sin `…-Report-Only`, con `frame-ancestors 'none'`.
- **Después [consola]:** `nivel=ERROR` 1, igual; 0 `Missing staticfiles`; `staticfiles/` 7,3M.
- **Pantallas [dicho]:** el recorrido de las dos etapas, en claro, oscuro y teléfono, salió bien; el conteo por pantalla no se informó. Panel con las mismas cifras, gráfico y barras en ambas, 6 solicitudes y 103 kB [captura]. «Restaurar BD», solo mirada.
- **Sin verificar:** Safari, Firefox, lector de pantalla, 404 y 500 reales, y el segundo arranque (`aplicacion_lista` y `ready in`). [Evidencia](../../_planificacion/10_epicas/epica-08-frontend/evidencia-08-frontend/evidencia-08-08.md).

### 3.34 Despliegue de la 08-10 (`v8.10-candado-de-precio`): candado de precio y aviso de descuento

El precio de cada ítem viene cerrado con el valor del catálogo, una casilla lo abre y en los pedidos se avisa cuando queda más de 15 % bajo el catálogo (RDA-035). Sin migraciones, sin `pip` y sin respaldo previo obligatorio; **con `collectstatic`** (cambian `index.js` y `tailwind.css`). Detalle en la [iteración 08-10](../../_planificacion/10_epicas/epica-08-frontend/iteracion-08-10-candado-de-precio-y-aviso-de-descuento.md). **Etiqueta** `v8.10-candado-de-precio`; retroceso: `v8.9-politica-estricta`.

> **Avisa a quien usa el sistema antes de desplegar:** «Desde hoy el precio viene cerrado con el valor de la lista. Para cambiarlo, marca "Editar el precio". Si queda muy por debajo de la lista, verás un aviso: puedes guardar igual.»

**Estado: desplegado y verificado (2026-12-24), sin retroceso.** Resultado en el apartado D.

#### A. Antes (en tu PC)

1. `python scripts/compilar_css.py`; `python manage.py test pedidos` en verde; `makemigrations --check --dry-run` → `No changes detected`; `check` sin problemas.
2. `check --deploy` con la configuración de producción (3.33, apartado A): solo `W005` y `W021`.
3. En la réplica local, con tu usuario: «Nuevo pedido» y «Editar» de un pedido antiguo (**sin guardar**).
4. `git status --short` vacío; etiqueta anotada sobre el commit de la 08-10 y `git push` (sección 1).
5. `git diff --stat v8.9-politica-estricta v8.10-candado-de-precio -- requirements.txt pedidos/migrations` sale vacío.

#### B. Orden del despliegue (día 0, sin escribir datos de prueba)

1. **Línea base:** `git describe --tags` → `v8.9-politica-estricta`; `git status --short` vacío; conteo de `nivel=ERROR` (3.7).
2. **Seguidos y sin pausa** (anota la hora del checkout y la del Reload):

   ```bash
   git fetch origin --tags
   git checkout v8.10-candado-de-precio
   git describe --tags
   python manage.py collectstatic --noinput
   python manage.py check
   ```

   y **un** Reload (3.6). Si `collectstatic` falla, **no recargues:** retrocede (apartado C).
3. **Día 0, sin guardar nada**, con la consola del navegador abierta:
   - «Nuevo pedido»: elige cliente y producto. El precio sale cerrado; marca «Editar el precio», bájalo y mira el aviso; desmarca y vuelve el del catálogo. Cancela.
   - «Editar» un pedido existente: los precios guardados se ven igual que antes. **No guardes.**
   - «Nueva cotización»: precio cerrado, casilla y **sin** aviso.
   - Claro, oscuro y teléfono. La consola, sin errores ni infracciones de la política.
4. `server.log`: un solo `Starting uWSGI`, sin `Missing staticfiles`; `nivel=ERROR` igual antes y después.

**Evidencia** (`evidencia-08-frontend/evidencia-08-10.md`, sin nombres ni montos): horas de checkout y Reload, resultado de cada pantalla, infracciones en la consola, `nivel=ERROR` antes y después y `aplicacion_lista`.

#### C. Retroceso

```bash
git checkout v8.9-politica-estricta
git describe --tags
python manage.py collectstatic --noinput
python manage.py check
```

y **Reload**. No hay datos que deshacer. Vuelven el precio siempre abierto y AUD-05-005.

#### D. Resultado del día 0 (2026-12-24, hora de Chile)

- **Antes [consola PC]:** suite 1327 `OK` (2 omitidas); `makemigrations` sin cambios; `check --deploy` solo con `W005` y `W021`; `v8.10-candado-de-precio` sobre `8f498f5`, publicada; sin cambios en `requirements.txt` ni `pedidos/migrations`. Revisión local sin errores [dicho].
- **Línea base:** `v8.9-politica-estricta` [consola]. **No se registraron el conteo de `nivel=ERROR` ni `git status --short` previos.** Como referencia, no como línea base: la 08-08 dejó 1 línea.
- **Despliegue [consola]:** hora previa al checkout 16:19:56; `git describe` posterior `v8.10-candado-de-precio`; `collectstatic` con 2 copiados, 266 sin cambios y 112 post-procesados; `check` sin problemas; `Starting uWSGI` 16:20:47; `aplicacion_lista` 0,22 s.
- **Después, 16:25:30 [consola]:** `nivel=ERROR` 1, fechada el 2026-12-23, anterior al despliegue [derivado]; 0 `Missing staticfiles`.
- **Pantallas [dicho]:** sin guardar y con la consola del navegador: pedido nuevo (cerrado, aviso al bajar más de 15 % y precio de lista al desmarcar), editar (precios iguales), cotización (cerrado, con casilla, sin aviso), claro y oscuro, sin errores. Sin teléfono.
- **Sin verificar:** lector de pantalla, Safari, Firefox, teléfono real y guardar un pedido con la versión nueva. [Evidencia](../../_planificacion/10_epicas/epica-08-frontend/evidencia-08-frontend/evidencia-08-10.md).

### 3.35 Despliegue de la 15-01 (`v15.1-sistema-visual`): sistema de diseño y tokens

Cambian los estilos: foco visible con el teclado, borde de los campos más marcado, menos movimiento cuando el equipo lo pide y el aviso de descuento en el color urgente. Ninguna pantalla se rediseña. Sin migraciones y sin dependencias nuevas: entre `v8.10-candado-de-precio` y `9d1dfaf` no cambian `pedidos/migrations/` ni `requirements.txt`. **Con `collectstatic`** (cambian `index.css`, `tailwind.css` e `index.js`) y con el respaldo de rutina. Detalle en la [iteración 15-01](../../_planificacion/10_epicas/epica-15-diseno-visual/iteracion-15-01-sistema-de-diseno.md) y su [bitácora](../../_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-01.md). **Etiqueta** `v15.1-sistema-visual`; retroceso: `v8.10-candado-de-precio`.

> **Aviso a quien usa el sistema:** «Los campos se ven con un borde más marcado y, al moverte con el teclado, aparece un contorno. Todo se usa igual.»

**Estado: desplegado y verificado (2026-12-25), sin retroceso.** Resultado en el apartado D.

#### A. Antes (en tu PC)

1. `python manage.py test pedidos` en verde; `makemigrations --check --dry-run` → `No changes detected`; `check` sin problemas.
2. `check --deploy` con la configuración de producción (3.33, apartado A): solo `W005` y `W021`.
3. Commit, `git push` y `git status --short` vacío. Después, la etiqueta:

   ```powershell
   git tag -a v15.1-sistema-visual -m "15-01: sistema de diseño y tokens"
   git push origin v15.1-sistema-visual
   ```

4. `git ls-remote --tags origin v15.1-sistema-visual` devuelve una línea.
5. `git diff --stat v8.10-candado-de-precio v15.1-sistema-visual -- requirements.txt pedidos/migrations` sale vacío.

#### B. Orden del despliegue (día 0, sin escribir datos de prueba)

La consola de PythonAnywhere marca **UTC**: anota las horas en hora de Chile. El proyecto y el entorno virtual están en `/home/<usuario>/…` (variables `PROYECTO` y `VENV`, sección 0).

1. **Línea base**, antes de tocar nada:

   ```bash
   cd "$PROYECTO"
   source "$VENV/bin/activate"
   git status --short
   git describe --tags
   L=/var/log/manzagrafica.pythonanywhere.com.server.log
   TZ=America/Santiago date "+%F %T"
   grep -c "nivel=ERROR" $L
   ```

   Esperado: `git status --short` vacío y `v8.10-candado-de-precio`.
2. **Respaldo de rutina:** genera, descarga y verifica (`respaldo.md`, secciones 2 y 3). `verificar_respaldo.py` debe dar código `0`.
3. **Seguidos y sin pausa.** Nunca `git pull` ni `git checkout main` (3.2):

   ```bash
   git fetch origin --tags
   git checkout v15.1-sistema-visual
   git describe --tags
   python manage.py collectstatic --noinput
   python manage.py check
   ```

   Esperado: `v15.1-sistema-visual`; `3 static files copied …, N post-processed`, sin `Traceback`; `check` sin problemas. Si `collectstatic` falla, **no recargues:** retrocede (apartado C).
4. **Un solo Reload** (3.6).
5. **`Ctrl+F5` en cada equipo** que use el sistema.
6. **Comprobaciones**, con la consola del navegador abierta (F12) y **sin guardar nada** (P4 a P8, abajo).
7. **`server.log`** (hora de Chile):

   ```bash
   grep "Starting uWSGI" $L | tail -n 2 | cut -c1-19
   grep "aplicacion_lista" $L | tail -n 1 | grep -o "segundos=[0-9.]*"
   grep -c "nivel=ERROR" $L
   grep -c "Missing staticfiles" $L
   ```

**Qué comprobar y qué evidencia pegar.** Sin nombres, números de pedido, montos ni datos de clientes; no hacen falta capturas.

| # | Comprobación | Resultado esperado | Qué pegar |
| :- | :----------- | :----------------- | :-------- |
| P1 | Línea base (paso 1) | Sin cambios locales, `v8.10-candado-de-precio` | Salida y hora de Chile |
| P2 | Respaldo (paso 2) | `verificar_respaldo.py` termina en `0` | Nombre del archivo y código |
| P3 | Checkout, `collectstatic`, `check` y Reload | Lo del paso 3 y un solo Reload | Salida, hora del checkout y del Reload |
| P4 | Acceso: la pantalla de ingreso y entrar | Se ve con sus estilos y entra | Sí o no |
| P5 | Foco con `Tab` en un botón, un enlace y un campo, en claro y en oscuro | Contorno de 2 px separado: casi negro en claro, amarillo en oscuro; ningún campo con anillo azul | Resultado por modo |
| P6 | Borde de los campos (ingreso, «Nuevo pedido», la casilla «Editar el precio») | Gris claramente visible en ambos modos | Resultado por modo |
| P7 | Aviso de descuento: «Nuevo pedido», elegir cliente y producto, «Editar el precio», bajarlo más de 15 %. **Cancela sin guardar** | «Más de 15 % bajo catálogo» en café dorado (claro) o amarillo (oscuro) | Resultado por modo |
| P8 | Panel y las tres pantallas de la base (respaldar, restaurar, estadísticas). No generes otro respaldo ni restaures | Cargan y se ven como antes | Resultado por pantalla |
| P9 | Consola del navegador durante P4 a P8 | Sin errores ni bloqueos de la política de contenido. La advertencia «No se encontraron botones de acordeón» en el ingreso ya existía | Cualquier error o bloqueo, o «ninguno» |
| P10 | `server.log` (paso 7) | Un solo `Starting uWSGI` nuevo; `nivel=ERROR` igual que en P1; `Missing staticfiles` en 0 | La salida de los cuatro comandos |

**No es una falla:** el día, mes o año elegido en un campo de fecha sigue con el azul del navegador (aceptado el 2026-12-25 [dicho]).

Pega las respuestas en la conversación con el agente, que las consolida en [`bitacora-15-01-produccion.md`](../../_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-01-produccion.md).

#### C. Retroceso

```bash
git checkout v8.10-candado-de-precio
git describe --tags
python manage.py collectstatic --noinput
python manage.py check
```

y **un** Reload, con `Ctrl+F5` en cada equipo. No hay datos que deshacer. Vuelven el borde claro de los campos, el foco anterior y el aviso de descuento en su color de antes.

#### D. Resultado del día 0 (2026-12-25, hora de Chile)

- **Línea base, 10:02:07 [consola]:** sin cambios locales, `v8.10-candado-de-precio`, `nivel=ERROR` 1.
- **Respaldo previo [consola]:** `respaldo_25-12-2026_10-02-23.sql`, 1.714.850 bytes, 20 de 20 tablas, `VÁLIDO`, código 0, SHA-256 `93d9d28b32f30802f428269cb80596472a78ee0704c8917bf9abcba94683cc36`.
- **Despliegue [consola], 10:04:40:** `v15.1-sistema-visual` (`2e21099`); `collectstatic` con 3 copiados, 265 sin cambios y 112 post-procesados; `check` sin problemas. Un arranque nuevo, `Starting uWSGI` 10:04:56 (el desarrollador anotó el Reload a las 10:05 [dicho]).
- **Después [consola]:** `aplicacion_lista` 0,31 s; `nivel=ERROR` 1, igual que en la línea base (anterior al despliegue, no investigado); `Missing staticfiles` 0.
- **Pantallas [dicho]:** ingreso; foco en claro y oscuro, sin azul; borde de los campos; aviso de descuento, sin guardar; panel y pantallas de la base; consola sin errores ni bloqueos (la advertencia del acordeón ya existía); página 404.
- **Salvedades:** el día, mes o año elegido en el campo de fecha sigue con el azul del navegador (aceptado); la página 500 no se revisó.
- **Sin verificar:** Safari, Firefox, teléfono y lector de pantalla reales. [Bitácora](../../_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-01-produccion.md).

### 3.36 Despliegue de la 15-02 (`v15.2-navegacion`): navegación adaptable y piezas comunes

Cambia la navegación y el encabezado de las pantallas (etapas A y B juntas, **un solo despliegue**): bajo 1.024 px el menú se abre con un botón, cada pantalla tiene un solo título con el mismo diseño, el menú se abre en su sección también en detalles, ediciones y confirmaciones, el aviso de error queda alineado y cerrar sesión es un botón de ícono. Sin migraciones y sin dependencias nuevas: entre `v15.1-sistema-visual` y `f4a6917` no cambian `pedidos/migrations/` ni `requirements.txt`. **Con `collectstatic`** (cambian `index.js` y `tailwind.css`, y se agregan `menu.svg` y `logout.svg`) y con el respaldo de rutina. Detalle en la [iteración 15-02](../../_planificacion/10_epicas/epica-15-diseno-visual/iteracion-15-02-componentes-y-navegacion.md) y en las bitácoras de la [etapa A](../../_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-02-a.md) y la [etapa B](../../_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-02-b.md). **Etiqueta** `v15.2-navegacion`; retroceso: `v15.1-sistema-visual`.

> **Aviso a quien usa el sistema:** «En el celular, el menú se abre con el botón de arriba a la derecha. Los títulos de las pantallas cambian de letra y cerrar sesión es un ícono junto a tu nombre. Todo se usa igual.»

**Estado: desplegado y verificado (2026-12-25), sin retroceso.** Resultado en el apartado D.

#### A. Antes (en tu PC)

1. `main` limpio y sincronizado:

   ```powershell
   git fetch origin
   git status --short --branch
   ```

   Esperado: solo la línea `## main...origin/main`.
2. Estilos, pruebas y revisiones (con el contenedor MySQL encendido):

   ```powershell
   python scripts/compilar_css.py
   python manage.py test pedidos
   python manage.py check
   python manage.py makemigrations --check --dry-run
   git status --short
   ```

   Esperado: suite `OK` (al preparar este despliegue, 1.384 pruebas y 2 omitidas), `check` sin problemas, `No changes detected` y `git status --short` vacío (el CSS compilado no cambia).
3. `check --deploy` con la configuración de producción (3.33, apartado A): solo `W005` y `W021`.

   ```powershell
   $env:DEBUG = "False"; $env:SEGURIDAD_PRODUCCION = "True"
   $env:SECRET_KEY = python -c "import secrets; print(secrets.token_urlsafe(60))"
   python manage.py check --deploy
   Remove-Item Env:DEBUG, Env:SEGURIDAD_PRODUCCION, Env:SECRET_KEY
   ```

4. Commit, `git push` y `git status --short` vacío. Después, **el día del despliegue**, la etiqueta anotada (sección 1):

   ```powershell
   git status --short
   $hoy = Get-Date -Format "yyyy-MM-dd"
   git tag -a v15.2-navegacion -m "Iteración 15-02 · desplegada el $hoy"
   git push origin v15.2-navegacion
   git tag -n v15.2-navegacion
   ```

5. `git ls-remote --tags origin v15.2-navegacion` devuelve una línea.
6. `git diff --stat v15.1-sistema-visual v15.2-navegacion -- requirements.txt pedidos/migrations` sale vacío.

#### B. Orden del despliegue (día 0, sin escribir datos de prueba)

La consola de PythonAnywhere marca **UTC**: anota las horas en hora de Chile. El proyecto y el entorno virtual están en `/home/<usuario>/…` (variables `PROYECTO` y `VENV`, sección 0). **Sin `pip` y sin `migrate`.** Hazlo con poco uso.

1. **Revisión previa (línea base)**, antes de tocar nada:

   ```bash
   cd "$PROYECTO"
   source "$VENV/bin/activate"
   git status --short
   git describe --tags
   L=/var/log/manzagrafica.pythonanywhere.com.server.log
   TZ=America/Santiago date "+%F %T"
   grep -c "nivel=ERROR" $L
   grep -c "Missing staticfiles" $L
   ```

   Esperado: `git status --short` vacío y `v15.1-sistema-visual`. Anota los dos conteos.
2. **Respaldo, antes de tocar el código:** genera, descarga y verifica (`respaldo.md`, secciones 2 y 3). `verificar_respaldo.py` debe dar código `0`. **Si no, no sigas.**
3. **Seguidos y sin pausa** (anota la hora del checkout). Nunca `git pull` ni `git checkout main` (3.2):

   ```bash
   git fetch origin --tags
   git checkout v15.2-navegacion
   git describe --tags
   python manage.py collectstatic --noinput
   python manage.py check
   ```

   Esperado: `v15.2-navegacion`; `4 static files copied …, N post-processed`, sin `Traceback`; `check` sin problemas. Si `collectstatic` falla, **no recargues:** retrocede (apartado C).

   > **No te detengas entre el checkout y el Reload.** El proceso que sigue en marcha no conoce la biblioteca de plantillas nueva (`componentes`): una pantalla que todavía no tenga en memoria puede dar error 500 en ese intervalo [derivado].
4. **Un solo Reload** (3.6). Anota la hora.
5. **`Ctrl+F5` en cada equipo** que use el sistema. En el celular, recarga la página.
6. **Comprobaciones** (P4 a P11, abajo), con la consola del navegador abierta (F12) en el computador y **sin guardar nada**: en las ediciones y altas, mira y vuelve con «Cancelar».
7. **`server.log`** (hora de Chile):

   ```bash
   grep "Starting uWSGI" $L | tail -n 2 | cut -c1-19
   grep "aplicacion_lista" $L | tail -n 1 | grep -o "segundos=[0-9.]*"
   grep -c "nivel=ERROR" $L
   grep -c "Missing staticfiles" $L
   ```

**Qué comprobar y qué evidencia pegar.** Sin nombres, números de pedido, montos ni datos de clientes; no hacen falta capturas.

| # | Comprobación | Resultado esperado | Qué pegar |
| :- | :----------- | :----------------- | :-------- |
| P1 | Revisión previa (paso 1) | Sin cambios locales, `v15.1-sistema-visual` | Salida, hora de Chile y los dos conteos |
| P2 | Respaldo (paso 2) | `verificar_respaldo.py` termina en `0` | Nombre del archivo, código y SHA-256 |
| P3 | Checkout, `collectstatic`, `check` y Reload | Lo del paso 3 y un solo Reload | Salida, hora del checkout y del Reload |
| P4 | Acceso: cerrar sesión con el ícono junto al usuario, mirar la pantalla de ingreso y entrar | Vuelve al ingreso, con un título («Bienvenido») y sus estilos, y entra | Sí o no |
| P5 | **Menú en un celular real:** abrir con el botón, cerrar con su botón, volver a abrir y cerrar tocando el fondo; abrir y elegir un enlace | Se abre encima del contenido con el fondo oscurecido; la página de atrás no se mueve; las tres formas lo cierran | Resultado y modelo de navegador |
| P6 | **Sección abierta** en un detalle y en una edición (por ejemplo, un pedido: abrir su detalle y luego «Editar»; y el detalle de un pago). No guardes | El menú muestra abierta su sección («Pedidos», «Pagos»), sin ningún enlace marcado | Resultado por pantalla |
| P7 | **En el celular, sin desplazamiento horizontal:** panel, listado de pedidos, detalle, edición, Trabajo semanal, las estadísticas de pedidos y de pagos y las tres de la base | La página no se mueve hacia los lados (una tabla ancha puede desplazarse dentro de su recuadro); en el pedido, la barra amarilla de «Productos del Pedido» queda dentro de la tarjeta | Las pantallas que fallen, o «ninguna» |
| P8 | **Un título por pantalla** en el computador, en las mismas pantallas. En la consola: `document.querySelectorAll("h1").length` | `1` en cada una; las acciones del encabezado siguen siendo las de antes | Resultado por pantalla |
| P9 | **Las tres pantallas de la base de datos** (estadísticas, respaldar, restaurar). **Solo mirar:** no generes otro respaldo, no elijas ningún archivo y no restaures | Cargan con su título y «Base de Datos» abierta en el menú. «Estadísticas BD» escribe como mucho una fila al día (3.7): es normal | Resultado por pantalla |
| P10 | Claro y oscuro (botón del menú), en el computador y en el celular | Menú, títulos y enlace activo se leen en ambos | Resultado por modo |
| P11 | Consola del navegador durante P4 a P10 | Sin errores ni bloqueos de la política de contenido | Cualquier error o bloqueo, o «ninguno» |
| P12 | `server.log` (paso 7) | Un solo `Starting uWSGI` nuevo; `nivel=ERROR` y `Missing staticfiles` iguales que en P1 | La salida de los cuatro comandos |

**El aviso de error no se provoca en producción** (AUD-05-006 y 007): quedó comprobado en el servidor de pruebas (bitácora de la etapa B).

**No es una falla** (es anterior o queda para otra iteración): «Imprimir» de un pedido o de un pago sale en blanco (15-08); la fecha del detalle de un pago se lee como «23 23-03 diciembre»; el medidor «Nivel de presión» de Trabajo semanal se ve ovalado en el celular; los errores dentro de los formularios de pedido y cotización tienen el estilo anterior.

Pega las respuestas en la conversación con el agente, que las consolida en `_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-02-produccion.md`.

#### C. Retroceso

A `v15.1-sistema-visual`, con los mismos cuidados del paso 3:

```bash
git status --short
git checkout v15.1-sistema-visual
git describe --tags
python manage.py collectstatic --noinput
python manage.py check
```

y **un** Reload, con `Ctrl+F5` en cada equipo. No hay datos que deshacer. Vuelven el menú fijo sin versión para celular, los encabezados anteriores, el aviso de error sin alinear y las secciones cerradas en detalles y ediciones. `menu.svg` y `logout.svg` quedan en `staticfiles/` sin uso.

#### D. Resultado del día 0 (2026-12-25, hora de Chile)

- **Antes de etiquetar, en el PC (apartado A; anotado el 2026-12-25 en la 15-03):** suite de 1.384 pruebas `OK` (2 omitidas), `check` sin problemas, `No changes detected` y `check --deploy` solo con `W005` y `W021` [consola]. Después del Reload, `Ctrl+F5` en los equipos y aviso a quien usa el sistema [dicho].
- **Línea base, 16:48:30 [consola]:** sin cambios locales, `v15.1-sistema-visual`, `nivel=ERROR` 1, `Missing staticfiles` 0.
- **Respaldo previo [consola]:** `respaldo_25-12-2026_16-48-59.sql`, 1.715.006 bytes, 20 de 20 tablas, `VÁLIDO`, código 0, SHA-256 `407f98edf5308e3e5ff3ef807850a6af5cfba7df282749a4493f121abd1c9869`.
- **Despliegue [consola]:** checkout a `v15.2-navegacion` (`67e2b91`); `collectstatic` con 4 copiados, 266 sin cambios y 114 post-procesados; `check` sin problemas (16:49:46). Un solo `Starting uWSGI` nuevo, 16:49:58 (el desarrollador anotó el Reload a las 16:50 [dicho]).
- **Después [consola]:** `aplicacion_lista` 0,49 s; `nivel=ERROR` 1, igual que en la línea base; `Missing staticfiles` 0.
- **Pantallas [dicho], sin problemas ni errores:** acceso y cierre de sesión con el ícono; menú en un celular real (abrir, cerrar con el botón y tocando el fondo, elegir un enlace); sección abierta en el detalle y la edición de un pedido y en el detalle de un pago; sin desplazamiento horizontal en el celular en panel, listado, detalle, edición, Trabajo semanal, estadísticas, las tres de la base y una página 404; un título por pantalla y sus botones en el computador; las tres pantallas de la base; claro y oscuro; consola sin errores.
- **Siguen como antes [dicho]:** «Imprimir» sale en blanco y la fecha del detalle de un pago se lee mal (las dos, en la 15-08).
- **Sin verificar:** modelo del celular y navegador; el conteo de `<h1>` por consola (P8); la barra amarilla de «Productos del Pedido» (P7); Safari, Firefox, lector de pantalla, impresora y página 500. El aviso de error no se provocó en producción (comprobado en local). [Bitácora](../../_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-02-produccion.md).

### 3.37 Despliegue de la 15-03 (`v15.3-acceso`): inicio de sesión

Cambia **solo la pantalla de ingreso**: imagen de marca y formulario (60/40 desde 1.024 px; bajo eso, la imagen arriba), avisos sin parpadeo y campos que el gestor de contraseñas reconoce. La vista, el límite de intentos, los mensajes y las rutas no cambian. Sin migraciones y sin dependencias nuevas: entre `v15.2-navegacion` y `465b756` no cambian `pedidos/migrations/` ni `requirements.txt`. **Con `collectstatic`** (cambia `tailwind.css` y se agrega `acceso-marca.svg`) y con el respaldo de rutina. Detalle en la [iteración 15-03](../../_planificacion/10_epicas/epica-15-diseno-visual/iteracion-15-03-inicio-de-sesion.md) y en su [bitácora](../../_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-03.md). **Etiqueta** `v15.3-acceso`; retroceso: `v15.2-navegacion`.

> **Aviso a quien usa el sistema:** «La pantalla de ingreso cambia: ahora muestra la imagen de Manza Gráfica junto al formulario. Se entra igual, con el mismo usuario y contraseña. Si ya tienes la sesión abierta, la verás cuando la cierres.»

**Estado: desplegado y verificado (2026-12-26), sin retroceso.** Resultado en el apartado D.

#### A. Antes (en tu PC)

1. `main` limpio y sincronizado:

   ```powershell
   git fetch origin
   git status --short --branch
   ```

   Esperado: solo la línea `## main...origin/main`.
2. Estilos, pruebas y revisiones (con el contenedor MySQL encendido):

   ```powershell
   python scripts/compilar_css.py
   python manage.py test pedidos
   python manage.py check
   python manage.py makemigrations --check --dry-run
   git status --short
   ```

   Esperado: huella `a64037c48294`; suite `OK` (la 15-03 la dejó en 1.393 pruebas y 2 omitidas), `check` sin problemas, `No changes detected` y `git status --short` vacío (el CSS compilado no cambia).
3. `check --deploy` con la configuración de producción (3.33, apartado A): solo `W005` y `W021`.

   ```powershell
   $env:DEBUG = "False"; $env:SEGURIDAD_PRODUCCION = "True"
   $env:SECRET_KEY = python -c "import secrets; print(secrets.token_urlsafe(60))"
   python manage.py check --deploy
   Remove-Item Env:DEBUG, Env:SEGURIDAD_PRODUCCION, Env:SECRET_KEY
   ```

4. Commit, `git push` y `git status --short` vacío. Después, **el día del despliegue**, la etiqueta anotada (sección 1):

   ```powershell
   git status --short
   $hoy = Get-Date -Format "yyyy-MM-dd"
   git tag -a v15.3-acceso -m "Iteración 15-03 · desplegada el $hoy"
   git push origin v15.3-acceso
   git tag -n v15.3-acceso
   ```

5. `git ls-remote --tags origin v15.3-acceso` devuelve una línea.
6. `git diff --stat v15.2-navegacion v15.3-acceso -- requirements.txt pedidos/migrations` sale vacío.
7. `git diff --stat v15.2-navegacion v15.3-acceso -- static pedidos/static templates` lista tres archivos: `static/css/tailwind.css`, `static/img/acceso-marca.svg` y `templates/registration/login.html`.

#### B. Orden del despliegue (día 0, sin escribir datos de prueba)

La consola de PythonAnywhere marca **UTC**: anota las horas en hora de Chile. El proyecto y el entorno virtual están en `/home/<usuario>/…` (variables `PROYECTO` y `VENV`, sección 0). **Sin `pip` y sin `migrate`.** Hazlo con poco uso.

1. **Revisión previa (línea base)**, antes de tocar nada:

   ```bash
   cd "$PROYECTO"
   source "$VENV/bin/activate"
   git status --short
   git describe --tags
   L=/var/log/manzagrafica.pythonanywhere.com.server.log
   TZ=America/Santiago date "+%F %T"
   grep -c "nivel=ERROR" $L
   grep -c "Missing staticfiles" $L
   ```

   Esperado: `git status --short` vacío y `v15.2-navegacion`. Anota los dos conteos.
2. **Respaldo, antes de tocar el código:** genera, descarga y verifica (`respaldo.md`, secciones 2 y 3). `verificar_respaldo.py` debe dar código `0`. **Si no, no sigas.**
3. **Seguidos y sin pausa** (anota la hora del checkout). Nunca `git pull` ni `git checkout main` (3.2):

   ```bash
   git fetch origin --tags
   git checkout v15.3-acceso
   git describe --tags
   python manage.py collectstatic --noinput
   python manage.py check
   ```

   Esperado: `v15.3-acceso`; `2 static files copied …, N post-processed`, sin `Traceback`; `check` sin problemas. Si `collectstatic` falla, **no recargues:** retrocede (apartado C).

   > **No te detengas entre el checkout y el Reload.** El proceso que sigue en marcha no conoce `acceso-marca.svg`: en ese intervalo, la pantalla de ingreso puede dar error 500 [derivado].
4. **Un solo Reload** (3.6). Anota la hora.
5. **`Ctrl+F5` en cada equipo** que use el sistema. En el celular, recarga la página.
6. **Comprobaciones** (P4 a P12, abajo), con la consola del navegador abierta (F12) en el computador.
7. **`server.log`, solo cuando hayas terminado todas las comprobaciones** (hora de Chile):

   ```bash
   grep "Starting uWSGI" $L | tail -n 2 | cut -c1-19
   grep "aplicacion_lista" $L | tail -n 1 | grep -o "segundos=[0-9.]*"
   grep -c "nivel=ERROR" $L
   grep -c "Missing staticfiles" $L
   ```

**Qué comprobar y qué evidencia pegar.** Sin nombres de usuario, claves ni datos de clientes; no hacen falta capturas. Para ver la pantalla de ingreso, cierra la sesión o usa una ventana privada: con la sesión abierta, `/accounts/login/` lleva al panel.

| # | Comprobación | Resultado esperado | Qué pegar |
| :- | :----------- | :----------------- | :-------- |
| P1 | Revisión previa (paso 1) | Sin cambios locales, `v15.2-navegacion` | Salida, hora de Chile y los dos conteos |
| P2 | Respaldo (paso 2) | `verificar_respaldo.py` termina en `0` | Nombre del archivo, código y SHA-256 |
| P3 | Checkout, `collectstatic`, `check` y Reload | Lo del paso 3 y un solo Reload | Salida, hora del checkout y del Reload |
| P4 | **Computador:** cerrar sesión y mirar el ingreso | Imagen a la izquierda y formulario a la derecha, con el logotipo y «Bienvenido». La imagen se ve con el nombre, no un bloque amarillo vacío ni su texto alternativo | Sí o no |
| P5 | **Celular vertical** | Imagen arriba y formulario debajo, sin repetir el logotipo; el botón se ve sin desplazar; la página no se mueve hacia los lados | Resultado y modelo de navegador |
| P6 | **Celular apaisado** | Queda una franja de la imagen y el botón se ve | Resultado |
| P7 | **Claro y oscuro** (botón al pie), en el computador y en el celular | Textos, campos, botón e imagen se leen en ambos | Resultado por modo |
| P8 | **Aviso de credenciales:** un usuario y una clave inventados, **un solo intento** | «Credenciales incorrectas» sobre el formulario, sin parpadeo. Si el navegador ofrece guardar esa clave, dile que no | Sí o no |
| P9 | **Ingreso solo con el teclado:** `Tab` para recorrer y `Enter` para entrar | Orden usuario, contraseña, «Ingresar al sistema» y cambio de tema, con el foco visible; el botón dice «Ingresando…» y entra al panel | Sí o no |
| P10 | **Gestor de contraseñas**, en la ventana normal | Ofrece la clave guardada, llena los dos campos y entra | Sí o no, y qué gestor |
| P11 | Consola del navegador durante P4 a P10 | Sin errores ni bloqueos de la política de contenido | Cualquier error o bloqueo, o «ninguno» |
| P12 | **Peso de la imagen:** en la pantalla de ingreso, F12 → **Red**, marca «Deshabilitar caché», recarga y abre la fila `acceso-marca.<huella>.svg` | Ver abajo | El valor de `content-encoding` (o «no aparece») y, de la columna «Tamaño», lo transferido y el tamaño del recurso |
| P13 | `server.log` (paso 7) | Un solo `Starting uWSGI` nuevo; `nivel=ERROR` y `Missing staticfiles` iguales que en P1 | La salida de los cuatro comandos |

**Cómo leer P12.** El recurso pesa 208.107 bytes (unos 208 kB). Con `content-encoding: gzip` o `br`, lo transferido debería ser de unas pocas decenas de kB [derivado: 31.956 bytes con gzip -9 en el PC]. Sin esa cabecera se transfieren los 208 kB: **no es motivo de retroceso**, pero se anota, porque la iteración pide en ese caso ofrecer una versión más liviana, en un cambio aparte.

**Límite de intentos y sesiones abiertas.**

- El límite no cambia: 5 fallos por usuario y 20 por dirección en 15 minutos, con bloqueo de 15 minutos.
- Los contadores viven en la memoria del proceso: **el Reload los borra**, así que quien estuviera bloqueado puede volver a intentar.
- El intento de P8 suma 1 al usuario inventado y 1 a tu dirección (entrar bien después no borra el de la dirección), y deja una fila de acceso fallido como «usuario desconocido». **No uses un usuario real:** sumaría a su contador y quedaría registrado con su nombre.
- **El bloqueo no se provoca en producción:** quedó comprobado en el servidor de pruebas (bitácora de la 15-03).
- **El Reload no cierra las sesiones abiertas** (se guardan en la base) [derivado]. Quien la tenga sigue trabajando y verá la pantalla nueva cuando cierre sesión o cuando venza (dos semanas, el valor por defecto de Django).

**No es una falla** (ya se vio en local): la pestaña dice «Login - Manza Gráfica» (se corrige en la 15-10); en un celular apaisado el nombre de la imagen no se lee; a 1.024 × 768 la imagen recorta unos píxeles de las letras de los extremos.

Pega las respuestas en la conversación con el agente, que las consolida en `_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-03-produccion.md`.

#### C. Retroceso

Si la pantalla de ingreso da error o no se puede entrar. A `v15.2-navegacion`, con los mismos cuidados del paso 3:

```bash
git status --short
git checkout v15.2-navegacion
git describe --tags
python manage.py collectstatic --noinput
python manage.py check
```

y **un** Reload, con `Ctrl+F5` en cada equipo. No hay datos que deshacer. Vuelve la pantalla de ingreso anterior (una tarjeta centrada). `acceso-marca.svg` queda en `staticfiles/` sin uso.

#### D. Resultado del día 0 (2026-12-26, hora de Chile)

- **Antes de etiquetar, en el PC (apartado A) [consola]:** huella `a64037c48294`; suite de 1.393 pruebas `OK` (2 omitidas); `check` sin problemas; `No changes detected`; `check --deploy` solo con `W005` y `W021`; sin cambios en `requirements.txt` ni en las migraciones.
- **Línea base, 00:54:13 [consola]:** sin cambios locales, `v15.2-navegacion`, `nivel=ERROR` 1, `Missing staticfiles` 0.
- **Respaldo, previo al checkout [consola]:** `respaldo_26-12-2026_00-54-32.sql`, 1.715.195 bytes, 20 de 20 tablas, `VÁLIDO`, código 0, SHA-256 `f9f42e63fa0d44aa4bdf1d86920d02bde002df4c8617e2f8341617ff43f408e8`.
- **Despliegue [consola]:** checkout a `v15.3-acceso` (`7ca99f9`); `collectstatic` con 2 copiados, 269 sin cambios y 113 post-procesados; `check` sin problemas (00:55:17). Un solo `Starting uWSGI` nuevo, 00:55:28.
- **Después [consola]:** `aplicacion_lista` 0,29 s. Repetido tras las comprobaciones: `nivel=ERROR` 1, igual que en la línea base, y `Missing staticfiles` 0.
- **Compresión y peso [captura]:** `acceso-marca.svg` con `content-encoding: gzip`, 34,6 kB transferidos de 208 kB. La página de ingreso: 9 solicitudes, 136 kB transferidos y 435 kB de recursos.
- **Pantallas [dicho], bien:** computador; celular vertical y apaisado (Samsung Galaxy A55, Chrome); claro y oscuro en ambos; aviso de credenciales con datos inventados, un intento; ingreso con teclado; gestor de contraseñas; consola sin errores. `Ctrl+F5` en los equipos y aviso a quien usa el sistema.
- **Visto [captura]:** en una ventana emulada de 1961 × 1608, el nombre de la imagen se corta a los lados (la «M» y la «A»). El desarrollador decide verlo en la 15-10.
- **Sin verificar:** Safari, Firefox, lector de pantalla y el bloqueo por intentos en producción (probado en local). [Bitácora](../../_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-03-produccion.md).

### 3.38 Despliegue de la 15-04 (`v15.4-panel`): panel de control

Cambia **el panel de control**: las zonas Crítica y Urgente van primero y enlazan a su zona de Trabajo semanal, el respaldo dice «Hoy», «Ayer» o la fecha y se marca si es antiguo o no existe, los gráficos son nuevos y en el celular las tarjetas van de dos en dos. En Trabajo semanal solo se agregan las dos anclas. Los cálculos, la mantención diaria y las consultas no cambian. Sin migraciones y sin dependencias nuevas: entre `v15.3-acceso` y `47c61a2` no cambian `pedidos/migrations/` ni `requirements.txt`. **Con `collectstatic`** (cambia `tailwind.css`) y con el respaldo de rutina. **Se borran dos íconos**, `pie-chart-outline.svg` y `stars-outline.svg`, que ya nadie usa. Detalle en la [iteración 15-04](../../_planificacion/10_epicas/epica-15-diseno-visual/iteracion-15-04-panel-de-control.md) y en su [bitácora](../../_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-04.md). **Etiqueta** `v15.4-panel`; retroceso: `v15.3-acceso`.

El desarrollador ya revisó en local que el panel se parece a las tres referencias y que las cifras de las tarjetas, la leyenda y el Top 5 no cambiaron en su réplica [dicho, 2026-12-26].

> **Aviso a quien usa el sistema:** «El panel cambia: primero aparecen la Zona Crítica y la Zona Urgente, y al tocarlas llegas a esa zona de Trabajo semanal. El botón de Estadísticas de Pagos ya no parpadea. Las cifras se calculan igual que antes.»

**Estado: desplegado y verificado (2026-12-27), sin retroceso.** Resultado en el apartado D.

#### A. Antes (en tu PC)

1. `main` limpio y sincronizado:

   ```powershell
   git fetch origin
   git status --short --branch
   ```

   Esperado: solo la línea `## main...origin/main`.
2. Estilos, pruebas y revisiones (con el contenedor MySQL encendido):

   ```powershell
   python scripts/compilar_css.py
   python manage.py test pedidos
   python manage.py check
   python manage.py makemigrations --check --dry-run
   git status --short
   ```

   Esperado: huella `171908f58e78`; suite `OK` (la 15-04 la dejó en 1.409 pruebas y 2 omitidas), `check` sin problemas, `No changes detected` y `git status --short` vacío (el CSS compilado no cambia).
3. `check --deploy` con la configuración de producción (3.33, apartado A): solo `W005` y `W021`.

   ```powershell
   $env:DEBUG = "False"; $env:SEGURIDAD_PRODUCCION = "True"
   $env:SECRET_KEY = python -c "import secrets; print(secrets.token_urlsafe(60))"
   python manage.py check --deploy
   Remove-Item Env:DEBUG, Env:SEGURIDAD_PRODUCCION, Env:SECRET_KEY
   ```

4. Commit, `git push` y `git status --short` vacío. Después, **el día del despliegue**, la etiqueta anotada (sección 1):

   ```powershell
   git status --short
   $hoy = Get-Date -Format "yyyy-MM-dd"
   git tag -a v15.4-panel -m "Iteración 15-04 · desplegada el $hoy"
   git push origin v15.4-panel
   git tag -n v15.4-panel
   ```

5. `git ls-remote --tags origin v15.4-panel` devuelve una línea.
6. `git diff --stat v15.3-acceso v15.4-panel -- requirements.txt pedidos/migrations` sale vacío.
7. `git diff --name-status v15.3-acceso v15.4-panel -- pedidos/views pedidos/templates templates static` lista seis archivos: `M` en `dashboard.html`, `trabajo_semanal.html`, `views/panel.py` y `static/css/tailwind.css`; `D` en los dos íconos.

#### B. Orden del despliegue (día 0, sin escribir datos de prueba)

La consola de PythonAnywhere marca **UTC**: anota las horas en hora de Chile. El proyecto y el entorno virtual están en `/home/<usuario>/…` (variables `PROYECTO` y `VENV`, sección 0). **Sin `pip` y sin `migrate`.** Hazlo con poco uso y **sin cruzar la medianoche de Chile**: las cifras del panel dependen del día.

**La primera visita del día al panel ejecuta la mantención diaria** (RDA-009 y RDA-026; `mantencion-diaria.md`). Guarda la fila del día en `HistorialBD`, purga los eventos vencidos y, solo si el último corte (día 1 o 15) no tiene respaldo, genera uno. Para este despliegue:

- **Línea base:** se toma en la consola, que no dispara la mantención. Anótala **antes** de abrir la aplicación ese día, si puedes.
- **Entrar a la aplicación lleva al panel.** Para el respaldo, abre directamente `/base_datos/respaldar_bd/`: así la mantención recién corre en el paso 3, cuando el respaldo manual ya cubre el corte, y no genera otro volcado.
- **Registros:** la mantención escribe líneas `pedidos.mantencion` en `server.log` (o ninguna: los registros de PythonAnywhere no son completos). Si `nivel=ERROR` sube respecto de la línea base, mira primero si es un paso de la mantención antes de culpar al despliegue.

1. **Revisión previa (línea base)**, antes de tocar nada:

   ```bash
   cd "$PROYECTO"
   source "$VENV/bin/activate"
   git status --short
   git describe --tags
   L=/var/log/manzagrafica.pythonanywhere.com.server.log
   TZ=America/Santiago date "+%F %T"
   grep -c "nivel=ERROR" $L
   grep -c "Missing staticfiles" $L
   grep -c "No se pudo leer el ícono" $L
   ```

   Esperado: `git status --short` vacío y `v15.3-acceso`. Anota los tres conteos.
2. **Respaldo, antes de tocar el código:** genera, descarga y verifica (`respaldo.md`, secciones 2 y 3). `verificar_respaldo.py` debe dar código `0`. **Si no, no sigas.** Anota la hora del nombre del archivo.
3. **Cifras con el código anterior:** abre el panel y anota las cuatro tarjetas, la leyenda del gráfico (las tres cantidades, sus porcentajes y el total) y **solo las cantidades** del Top 5, sin nombres.
4. **Seguidos y sin pausa** (anota la hora del checkout). Nunca `git pull` ni `git checkout main` (3.2):

   ```bash
   git fetch origin --tags
   git checkout v15.4-panel
   git describe --tags
   python manage.py collectstatic --noinput
   python manage.py check
   ```

   Esperado: `v15.4-panel`; `1 static file copied …, N post-processed` [derivado], sin `Traceback`; `check` sin problemas. Si `collectstatic` falla, **no recargues:** retrocede (apartado C). Los dos íconos borrados pueden seguir en `staticfiles/`: es normal y no se usan.

   > **No te detengas entre el checkout y el Reload, y no abras el panel.** El proceso que sigue en marcha tiene la vista anterior: podría mostrar la plantilla nueva a medias (sin estilos nuevos o con la fecha del respaldo en vez de «Hoy»). No se espera un error 500 [derivado].
5. **Un solo Reload** (3.6). Anota la hora.
6. **`Ctrl+F5` en cada equipo** que use el sistema. En el celular, recarga la página.
7. **Comprobaciones** (P4 a P11, abajo), con la consola del navegador abierta (F12) en el computador.
8. **`server.log`, solo cuando hayas terminado todas las comprobaciones** (hora de Chile):

   ```bash
   grep "Starting uWSGI" $L | tail -n 2 | cut -c1-19
   grep "aplicacion_lista" $L | tail -n 1 | grep -o "segundos=[0-9.]*"
   grep -c "nivel=ERROR" $L
   grep -c "Missing staticfiles" $L
   grep -c "No se pudo leer el ícono" $L
   grep "mantencion_diaria" $L | tail -n 6 | grep -o "mensaje=.*"
   ```

**Qué comprobar y qué evidencia pegar.** Sin nombres de clientes ni de usuarios, claves ni montos; no hacen falta capturas.

| # | Comprobación | Resultado esperado | Qué pegar |
| :- | :----------- | :----------------- | :-------- |
| P1 | Revisión previa (paso 1) | Sin cambios locales, `v15.3-acceso` | Salida, hora de Chile y los tres conteos |
| P2 | Respaldo (paso 2) | `verificar_respaldo.py` termina en `0` | Nombre del archivo, código y SHA-256 |
| P3 | Checkout, `collectstatic`, `check` y Reload | Lo del paso 4 y un solo Reload | Salida, hora del checkout y del Reload |
| P4 | **Orden de las tarjetas y botones** | Zona Crítica, Zona Urgente, Pedidos al Mes, Respaldo BD. Las dos primeras, más anchas y con color (neutras y con «Todo al día» si están en 0). «Trabajo Semanal» amarillo, «Estadísticas de Pagos» secundario, nada parpadea en el panel | Sí o no |
| P5 | **Cifras:** compara con las del paso 3. Luego abre Trabajo semanal y compara Zona Crítica con «Total Atrasados» y Zona Urgente con «Total Semanal» | Todo igual. Si alguien editó pedidos entremedio, recarga las dos pantallas y compáralas en el mismo momento | Las cifras de antes y después |
| P6 | **Enlaces con ancla:** clic en cada zona. Después, solo con el teclado: `Tab` hasta cada tarjeta y `Enter` | Llega a Trabajo semanal con esa zona arriba; la tarjeta enfocada muestra contorno | Resultado por zona, con clic y con teclado |
| P7 | **Texto del respaldo** | «Hoy HH:MM», con la hora del archivo del paso 2, y «Último respaldo guardado», en una tarjeta neutra | El texto de la tarjeta |
| P8 | **Gráfico y Top 5** | Anillo de tres colores con separaciones y el total al centro; leyenda con estado, porcentaje y cantidad; cinco barras amarillas, «Pedidos históricos de cada cliente» y «1 pedido» en singular | Sí o no |
| P9 | **Celular real, sin desplazamiento horizontal** (en vertical y, si quieres, apaisado): toca además una zona | «Trabajo Semanal» arriba y los botones a todo el ancho; tarjetas de dos en dos; la página no se mueve hacia los lados y nada queda cortado; el toque llega a la zona | Resultado y modelo de navegador |
| P10 | **Claro y oscuro**, en el computador y en el celular | Cifras, textos, gráfico y barras se leen en ambos | Resultado por modo |
| P11 | Consola del navegador durante P4 a P10 | Sin errores ni bloqueos de la política de contenido | Cualquier error o bloqueo, o «ninguno» |
| P12 | `server.log` (paso 8) | Un solo `Starting uWSGI` nuevo; los tres conteos iguales que en P1. Las líneas de la mantención pueden no aparecer | La salida de los seis comandos |

**No se provoca en producción:** las zonas en 0, un mes sin pedidos ni un respaldo antiguo o ausente (cubiertos por pruebas y, los de respaldo, vistos en el servidor de pruebas; bitácora de la 15-04).

**No es una falla** (ya se vio en local o queda para otra iteración): Trabajo semanal se ve como antes y sus totales parpadean (15-05); en un celular angosto «Pedidos al Mes» ocupa dos líneas; con empate en pedidos, el orden de los clientes del Top 5 puede cambiar, porque la consulta no desempata [derivado].

Pega las respuestas en la conversación con el agente, que las consolida en `_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-04-produccion.md`.

#### C. Retroceso

Si el panel da error, muestra cifras distintas o no se puede usar. A `v15.3-acceso`, con los mismos cuidados del paso 4:

```bash
git status --short
git checkout v15.3-acceso
git describe --tags
ls static/icons/pie-chart-outline.svg static/icons/stars-outline.svg
python manage.py collectstatic --noinput
python manage.py check
```

y **un** Reload, con `Ctrl+F5` en cada equipo. No hay datos que deshacer.

- El `checkout` **devuelve los dos íconos borrados**: el panel anterior los usa y la aplicación los lee de `static/icons/`. `ls` debe listar los dos; si falta alguno, no recargues.
- `collectstatic` debería copiar 3 archivos (`tailwind.css` y los dos íconos) [derivado].
- Vuelve el panel anterior, con el botón de Estadísticas de Pagos parpadeando.
- Después, `grep -c "No se pudo leer el ícono" $L` debe seguir igual que en la línea base.

#### D. Resultado del día 0 (2026-12-27, hora de Chile)

- **Antes de etiquetar, en el PC (apartado A) [consola]:** huella `171908f58e78` (93.876 B); suite de 1.409 pruebas `OK` (2 omitidas); `check` sin problemas; sin migraciones; `check --deploy` solo con `W005` y `W021`; sin cambios en `requirements.txt` ni en las migraciones.
- **Línea base, 14:39:33 [consola]:** sin cambios locales, `v15.3-acceso`, `nivel=ERROR` 1, `Missing staticfiles` 0, íconos sin leer 0.
- **Respaldo, previo al checkout [consola]:** `respaldo_27-12-2026_14-40-02.sql`, 1.717.624 bytes, 20 de 20 tablas, código 0, SHA-256 `1eb948f6e1e017b13b5d052c487d8cb1e9d8d3b86a000e79b55de50aab1c5eae`.
- **Despliegue [consola]:** checkout a `v15.4-panel` (`19cc9a5`) a las 14:41:30; `collectstatic` con 1 copiado, 268 sin cambios y 112 post-procesados; `check` sin problemas. Un Reload; `Starting uWSGI` 14:41:57.
- **Después, 14:51:04 [consola]:** `aplicacion_lista` 0,83 s; `nivel=ERROR` 1, `Missing staticfiles` 0 e íconos sin leer 0, iguales que en la línea base; un solo arranque nuevo. La mantención corrió y no generó respaldo (el corte del 15-12 ya estaba cubierto).
- **Cifras, antes y después [captura]:** Zona Crítica 12, Zona Urgente 13, Pedidos al Mes 139; leyenda 12 (9 %), 15 (11 %) y 112 (81 %); Top 5 con 10, 10, 9, 7 y 6. Iguales. La tarjeta del respaldo dice «HOY 14:40».
- **Pantallas [dicho], bien:** orden de las tarjetas y botones; Crítica y Urgente coinciden con Trabajo semanal; enlaces con ancla; gráfico y Top 5; celular (Samsung Galaxy A55, Chrome); claro y oscuro; consola sin errores ni bloqueos. `Ctrl+F5` en los equipos y aviso a quien usa el sistema.
- **Sin verificar:** las zonas en 0, un mes sin pedidos y un respaldo antiguo o ausente (no se provocaron en producción); Safari, Firefox y lector de pantalla. [Bitácora](../../_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-04-produccion.md).

### 3.39 Despliegue de la 15-05 (`v15.5-trabajo-semanal`): Trabajo semanal

Cambia **la pantalla de Trabajo semanal** (etapas A y B en un solo despliegue): se llama «Trabajo Semanal», la presión se ve en una barra con sus tramos, «Día Más Exigente» muestra ocho días, las tres zonas van en recuadros con el plazo en palabras y en el celular cada pedido es un elemento de lista. Los pedidos se cargan una sola vez (8 a 3 consultas) y la fórmula de presión no cambia. Sin migraciones y sin dependencias nuevas: entre `v15.4-panel` y `6fac636` no cambian `pedidos/migrations/` ni `requirements.txt`. **Con `collectstatic`** (cambia `tailwind.css`) y con el respaldo de rutina. **Hay un parcial nuevo**, `templates/partials/_zona_pedidos.html`, y cambian dos que usan otras pantallas: `_boton_icono.html` (menú y cerrar sesión) y `_estado_vacio.html` (listados vacíos). Detalle en la [iteración 15-05](../../_planificacion/10_epicas/epica-15-diseno-visual/iteracion-15-05-trabajo-semanal-diseno.md) y en sus bitácoras ([A](../../_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-05-a.md) y [B](../../_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-05-b.md)). **Etiqueta** `v15.5-trabajo-semanal`; retroceso: `v15.4-panel`.

El desarrollador ya revisó en local que la pantalla se parece a las referencias y que las cifras de su réplica coinciden con las de producción el mismo día [dicho, 2026-12-27].

> **Aviso a quien usa el sistema:** «Trabajo Semanal cambia de aspecto. Los pedidos siguen en las zonas Crítica, Urgente y Normal, ahora con los días de atraso o los que faltan. En el celular se toca el pedido para abrirlo. Las cifras se calculan igual que antes.»

**Estado: desplegado y verificado (2026-12-28), sin retroceso.** Resultado en el apartado D. Texto anterior: preparado, sin desplegar.

#### A. Antes (en tu PC)

1. `main` limpio y sincronizado:

   ```powershell
   git fetch origin
   git status --short --branch
   ```

   Esperado: solo la línea `## main...origin/main`.
2. Estilos, pruebas y revisiones (con el contenedor MySQL encendido):

   ```powershell
   python scripts/compilar_css.py
   python manage.py test pedidos
   python manage.py check
   python manage.py makemigrations --check --dry-run
   git status --short
   ```

   Esperado: huella `b6ff805423fc` (94.753 B); suite `OK` (la 15-05 la dejó en 1.440 pruebas y 2 omitidas), `check` sin problemas, `No changes detected` y `git status --short` vacío (el CSS compilado no cambia).
3. `check --deploy` con la configuración de producción (3.33, apartado A): solo `W005` y `W021`.

   ```powershell
   $env:DEBUG = "False"; $env:SEGURIDAD_PRODUCCION = "True"
   $env:SECRET_KEY = python -c "import secrets; print(secrets.token_urlsafe(60))"
   python manage.py check --deploy
   Remove-Item Env:DEBUG, Env:SEGURIDAD_PRODUCCION, Env:SECRET_KEY
   ```

4. Commit, `git push` y `git status --short` vacío. Después, **el día del despliegue**, la etiqueta anotada (sección 1):

   ```powershell
   git status --short
   $hoy = Get-Date -Format "yyyy-MM-dd"
   git tag -a v15.5-trabajo-semanal -m "Iteración 15-05 · desplegada el $hoy"
   git push origin v15.5-trabajo-semanal
   git tag -n v15.5-trabajo-semanal
   ```

5. `git ls-remote --tags origin v15.5-trabajo-semanal` devuelve una línea.
6. `git diff --stat v15.4-panel v15.5-trabajo-semanal -- requirements.txt pedidos/migrations` sale vacío.
7. `git diff --name-status v15.4-panel v15.5-trabajo-semanal -- pedidos/selectors pedidos/views pedidos/templates templates static` lista siete archivos: `M` en `selectors/trabajo_semanal.py`, `views/trabajo_semanal.py`, `trabajo_semanal.html`, `_boton_icono.html`, `_estado_vacio.html` y `static/css/tailwind.css`; `A` en `_zona_pedidos.html`.

#### B. Orden del despliegue (día 0, sin escribir datos de prueba)

La consola de PythonAnywhere marca **UTC**: anota las horas en hora de Chile. **Sin `pip` y sin `migrate`.** Hazlo con poco uso y **sin cruzar la medianoche de Chile**: las zonas y los plazos dependen del día.

**La primera visita del día al panel ejecuta la mantención diaria** (`mantencion-diaria.md`). Para el respaldo, abre directamente `/base_datos/respaldar_bd/`: así la mantención recién corre cuando el respaldo manual ya cubre el corte.

1. **Línea base**, antes de tocar nada. En cada consola nueva se definen primero las variables:

   ```bash
   PROYECTO="$HOME/ManzagraficaPedidosApp"
   VENV="$PROYECTO/venv"
   L=/var/log/manzagrafica.pythonanywhere.com.server.log
   cd "$PROYECTO"
   source "$VENV/bin/activate"
   git status --short
   git describe --tags
   TZ=America/Santiago date "+%F %T"
   grep -c "nivel=ERROR" $L
   grep -c "Missing staticfiles" $L
   grep -c "No se pudo leer el ícono" $L
   ```

   Esperado: `git status --short` vacío y `v15.4-panel`. Anota los tres conteos.
2. **Respaldo verificado, antes de tocar el código.** Genera y descarga (`respaldo.md`, sección 2). Después, en el servidor:

   ```bash
   sha256sum "$(ls -t backups/respaldo_*.sql | head -n 1)"
   ```

   y en tu PC, en la raíz del repositorio (`respaldo.md`, sección 3):

   ```powershell
   python scripts\verificar_respaldo.py "<ruta del volcado>"
   $LASTEXITCODE
   ```

   El código debe ser `0` y el SHA-256 igual en los dos lados. **Si no, no sigas.**

   > **Nota (2026-12-28, decisión del desarrollador):** la ruta de la carpeta de respaldos no se escribe en la documentación. Este paso la nombraba y buscaba ahí el archivo más reciente; ahora usa `<ruta del volcado>`, como `respaldo.md`.

   > **Corrección (2026-12-28):** el texto anterior decía «con la descarga en la carpeta Descargas» y buscaba en `$HOME\Downloads\respaldo_*.sql`. Era un error: el respaldo no se guarda en Descargas (`respaldo.md`, sección 2).
3. **Cifras con el código anterior.** Abre `/pedidos/trabajo-semanal/` y anota «Total Atrasados», «Total Semanal», «Total Futuros», el porcentaje, el día más exigente y su cantidad. Sin nombres de clientes. Anota además los activos:

   ```bash
   python manage.py shell -c "from pedidos.models import Pedido; a = Pedido.objects.exclude(estado='TERMINADO'); print('activos', a.count(), '- sin fecha', a.filter(fecha_entrega=None).count())"
   ```

   Solo lee y entrega dos conteos.
4. **Seguidos y sin pausa** (anota la hora del checkout). Nunca `git pull` ni `git checkout main` (3.2):

   ```bash
   git fetch origin --tags
   git checkout v15.5-trabajo-semanal
   git describe --tags
   python manage.py collectstatic --noinput
   python manage.py check
   ```

   Esperado: `v15.5-trabajo-semanal`; `1 static file copied …, N post-processed` [derivado], sin `Traceback`; `check` sin problemas. Si `collectstatic` falla, **no recargues:** retrocede (apartado C).

   > **No te detengas entre el checkout y el Reload, y no abras Trabajo semanal.** El proceso que sigue en marcha tiene la vista anterior. Si todavía no había dibujado esa pantalla, lee del disco la plantilla y el parcial nuevos y los combina con los datos viejos: **no da error 500, pero la barra, la leyenda, las ocho columnas y los plazos salen vacíos** [consola, simulado en local con los datos que entrega la vista anterior]. Además conserva en memoria el nombre del CSS anterior, así que se vería sin parte de los estilos [derivado]. Si ya la había dibujado, sigue mostrando la pantalla anterior completa. Se arregla solo con el Reload.
5. **Un solo Reload** (3.6). Anota la hora.
6. **`Ctrl+F5` en cada equipo** que use el sistema. En el celular, recarga la página.
7. **Comprobaciones** (P4 a P15, abajo), con la consola del navegador abierta (F12) en el computador.
8. **`server.log`, solo cuando hayas terminado todas las comprobaciones:**

   ```bash
   grep "Starting uWSGI" $L | tail -n 2 | cut -c1-19
   grep "aplicacion_lista" $L | tail -n 1 | grep -o "segundos=[0-9.]*"
   grep -c "nivel=ERROR" $L
   grep -c "Missing staticfiles" $L
   grep -c "No se pudo leer el ícono" $L
   ```

**Qué comprobar y qué evidencia pegar.** Sin nombres de clientes ni de usuarios, claves ni montos; no hacen falta capturas. Nada de esto crea ni cambia datos.

| # | Comprobación | Resultado esperado | Qué pegar |
| :- | :----------- | :----------------- | :-------- |
| P1 | Línea base (paso 1) | Sin cambios locales, `v15.4-panel` | Salida, hora de Chile y los tres conteos |
| P2 | Respaldo (paso 2) | Código `0` y el mismo SHA-256 | Nombre del archivo, código y SHA-256 |
| P3 | Checkout, `collectstatic`, `check` y Reload | Lo del paso 4 y un solo Reload | Salida, hora del checkout y del Reload |
| P4 | **Título** | «Trabajo Semanal» y «Pedidos activos ordenados por su fecha de entrega.» | Sí o no |
| P5 | **Cifras, antes y después** | Total de Zona Crítica = «Total Atrasados»; Urgente = «Total Semanal»; Normal = «Total Futuros»; mismo porcentaje, día y cantidad. Si alguien editó pedidos entremedio, repite el conteo del paso 3 y compara con eso | Las cifras de antes y después |
| P6 | **Barra de presión** | Atrasados + Esta semana + Futuros + Sin fecha de la leyenda = activos del paso 3; «Sin fecha» = su conteo. El tamaño de cada tramo guarda relación con su cifra y uno en 0 no se dibuja | Las cuatro cifras |
| P7 | **Ocho columnas** | La primera dice «Hoy» y siguen siete días; sus cifras suman el total de Zona Urgente; la amarilla es el día del título y, en un empate, la más próxima | Sí o no |
| P8 | **Plazos frente a las fechas** | En el computador, en algunas filas de cada zona: «N días de atraso», «Hoy» en rojo, «Mañana» o «En N días» coincide con la fecha de abajo; la Crítica va del más atrasado al más reciente | Sí o no, por zona |
| P9 | **«Pendiente»** | El mismo punto rojo y el mismo fondo en las tres zonas (también «En proceso»). Si una zona no tiene alguno, anótalo | Sí, no o no hay |
| P10 | **Ver pedido** | El ojo de una fila de cada zona abre el pedido con ese número | Resultado por zona |
| P11 | **Enlaces** | «Atrasados», «Esta semana» y «Futuros» de la leyenda bajan a su zona. En el panel, las tarjetas Zona Crítica y Zona Urgente llegan a la suya | Resultado por enlace |
| P12 | **Celular real** | Sin desplazamiento horizontal; cada zona es una lista; tocar cualquier parte de una fila abre su pedido; la leyenda baja a la zona | Resultado y modelo de navegador |
| P13 | **Claro y oscuro**, en el computador y en el celular | Cifras, barra, columnas, zonas y estados se leen | Resultado por modo |
| P14 | **Parciales compartidos** | En el celular, el menú abre y cierra y el botón de cerrar sesión está; una búsqueda sin resultados en Pedidos o Clientes muestra su mensaje como antes | Sí o no |
| P15 | Consola del navegador durante P4 a P14 | Sin errores ni bloqueos de la política de contenido | Cualquier error o bloqueo, o «ninguno» |
| P16 | `server.log` (paso 8) | Un solo `Starting uWSGI` nuevo; los tres conteos iguales que en P1 | La salida de los cinco comandos |

**No se provoca en producción:** una zona vacía, «Sin carga», el día sin pedidos activos, el singular «1 entrega programada» y el tramo «Sin fecha» en 0 o distinto de 0, según lo que haya ese día. Los cubren las pruebas; no se crean ni se editan pedidos para verlos.

**No es una falla:** las dos tarjetas de arriba llevan ícono (las referencias no); no está la zona «Por Agendar» y «Sin fecha» no es un enlace (15-06); los números de cuatro cifras se ven «1 234», igual que en el listado.

Pega las respuestas en la conversación con el agente, que las consolida en `_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-05-produccion.md`.

#### C. Retroceso

Si Trabajo semanal da error, muestra cifras distintas o no se puede usar, o fallan el menú o los listados. A `v15.4-panel`, con los mismos cuidados del paso 4:

```bash
git status --short
git checkout v15.4-panel
git describe --tags
python manage.py collectstatic --noinput
python manage.py check
```

y **un** Reload, con `Ctrl+F5` en cada equipo. No hay datos que deshacer.

- El `checkout` quita `_zona_pedidos.html`, que la versión anterior no usa. No hay archivos que recuperar a mano.
- `collectstatic` debería copiar 1 archivo (`tailwind.css`) [derivado].
- Vuelve la pantalla anterior, con sus totales parpadeando.
- Entre el checkout y el Reload, el proceso en marcha podría dibujar la plantilla anterior con los datos nuevos y dejar los tres totales en blanco [consola, etapa A]. Se arregla con el Reload.
- Después, `grep -c "nivel=ERROR" $L` no debe seguir subiendo.

#### D. Resultado del día 0 (2026-12-28, hora de Chile)

- **Antes de etiquetar, en el PC (apartado A, 2026-12-27) [consola]:** huella `b6ff805423fc` (94.753 B); suite de 1.440 pruebas `OK` (2 omitidas, 1.297 s; las líneas `ERROR` y el `WARNING` de CSRF los provocan las pruebas); `check` sin problemas; sin cambios de migraciones ni en `requirements.txt`; árbol limpio; `check --deploy` solo con `W005` y `W021`. Etiqueta sobre `8f8f047`, subida (referencia `e88ee838`), con los siete archivos esperados.
- **Línea base, 00:04:47 [consola]:** sin cambios locales, `v15.4-panel`, `nivel=ERROR` 1, `Missing staticfiles` 0, íconos sin leer 0.
- **Respaldo, previo al checkout [consola]:** `respaldo_28-12-2026_00-05-25.sql`, 1.717.751 bytes, 20 de 20 tablas, VÁLIDO, código 0, SHA-256 `a6a3dfabd5b66316d446d38e43068c65c4bc07f54fd5738bc44ff3237e293b89`, igual en el servidor y en el PC.
- **Activos antes [consola]:** 32, de ellos 3 sin fecha.
- **Despliegue [consola]:** checkout a `v15.5-trabajo-semanal` cerca de las 00:07:59; `collectstatic` con 1 copiado, 268 sin cambios y 112 post-procesados; `check` sin problemas. Un solo arranque, a las 00:08:30.
- **Después, 00:19:24 [consola]:** `aplicacion_lista` 0,47 s (leída a las 00:10); `nivel=ERROR` 1, `Missing staticfiles` 0 e íconos sin leer 0, iguales que en la línea base. Los conteos de las 00:10 fueron prematuros y se repitieron.
- **Cifras, antes y después [captura]:** Zona Crítica 12, Zona Urgente 14, futuros 3, presión 81 %, martes 29 con 5. Después: «Sin fecha» 3; 12 + 14 + 3 + 3 = 32; las columnas 1, 5, 3, 4, 0, 0, 0 y 1 suman 14 [derivado].
- **P4 a P15 [dicho]:** conformes. Celular: Samsung Galaxy A55 con Chrome. Aviso dado a quien usa el sistema. **`Ctrl+F5`: no informado.**
- **Fecha de la etiqueta:** su mensaje dice «desplegada el 2026-12-27» (se creó el 27 a las 23:54) y el despliegue fue el 28. No se mueve (sección 1).
- **Sin verificar:** zonas vacías, «Sin carga», el día sin pedidos activos, el singular «1 entrega programada» y «Sin fecha» en 0 (no se provocaron en producción); Safari, Firefox y lector de pantalla. [Bitácora](../../_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-05-produccion.md).

### 3.40 Despliegue de la 15-06 (`v15.6-por-agendar`): Zona Por Agendar

Trabajo semanal suma la **Zona Por Agendar**, antes de la Crítica: los pedidos activos sin fecha de entrega, del más antiguo al más reciente, con el botón «Asignar fecha», que abre la edición del pedido. En la barra de presión, «Sin fecha» pasa a «Por agendar», en violeta, y enlaza a la zona. Las cifras no cambian. Sin migraciones y sin dependencias nuevas: entre `v15.5-trabajo-semanal` (`8f8f047`) y `d59bf18` no cambian `requirements.txt`, `pedidos/migrations/` ni los modelos. **Con `collectstatic`** (cambia `tailwind.css` y hay dos íconos nuevos) y con el respaldo de rutina. Cambia el parcial `templates/partials/_zona_pedidos.html`, que solo usa esta pantalla. Detalle en la [iteración 15-06](../../_planificacion/10_epicas/epica-15-diseno-visual/iteracion-15-06-zona-por-agendar.md) y en su [bitácora](../../_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-06.md). **Etiqueta** `v15.6-por-agendar`; retroceso: `v15.5-trabajo-semanal`.

El desarrollador comprobó en su réplica que la pantalla se parece a las referencias y que la cantidad de la zona coincide [dicho, 2026-12-28], **antes** de que el tramo de la barra pasara de `violet-500` al color `agendar`.

> **Aviso a quien usa el sistema:** «Trabajo Semanal suma la Zona Por Agendar, arriba de todo: son los pedidos sin fecha de entrega. Con “Asignar fecha” se abre el pedido para ponerle una. Lo que antes decía “Sin fecha” ahora dice “Por agendar”. Las cifras se calculan igual que antes.»

**Estado: desplegado y verificado (2026-12-28), sin retroceso.** Resultado en el apartado D. Texto anterior: preparado, sin desplegar (2026-12-28).

#### A. Antes (en tu PC)

1. `main` limpio y sincronizado:

   ```powershell
   git fetch origin
   git status --short --branch
   ```

   Esperado: solo la línea `## main...origin/main`.
2. Estilos, pruebas y revisiones (con el contenedor MySQL encendido):

   ```powershell
   python scripts/compilar_css.py
   python manage.py test pedidos
   python manage.py check
   python manage.py makemigrations --check --dry-run
   git status --short
   ```

   Esperado: huella `c93f430741ab` (95.199 B); suite `OK`, `check` sin problemas, `No changes detected` y `git status --short` vacío (el CSS compilado no cambia). **La suite completa se repite aquí:** la última (1.453 pruebas `OK`, 2 omitidas) es de `6e1053c`; después de `d59bf18` solo se corrieron las 108 de Trabajo semanal y de plantillas y estáticos.
3. `check --deploy` con la configuración de producción (3.33, apartado A): solo `W005` y `W021`.

   ```powershell
   $env:DEBUG = "False"; $env:SEGURIDAD_PRODUCCION = "True"
   $env:SECRET_KEY = python -c "import secrets; print(secrets.token_urlsafe(60))"
   python manage.py check --deploy
   Remove-Item Env:DEBUG, Env:SEGURIDAD_PRODUCCION, Env:SECRET_KEY
   ```

4. Commit, `git push` y `git status --short` vacío. Después, **el día del despliegue**, la etiqueta anotada (sección 1):

   ```powershell
   git status --short
   $hoy = Get-Date -Format "yyyy-MM-dd"
   git tag -a v15.6-por-agendar -m "Iteración 15-06 · desplegada el $hoy"
   git push origin v15.6-por-agendar
   git tag -n v15.6-por-agendar
   ```

5. `git ls-remote --tags origin v15.6-por-agendar` devuelve una línea.
6. `git diff --stat v15.5-trabajo-semanal v15.6-por-agendar -- requirements.txt pedidos/migrations pedidos/models` sale vacío.
7. `git diff --name-status v15.5-trabajo-semanal v15.6-por-agendar -- pedidos/selectors pedidos/views pedidos/templates templates static` lista siete archivos: `M` en `selectors/trabajo_semanal.py`, `views/trabajo_semanal.py`, `trabajo_semanal.html`, `_zona_pedidos.html` y `static/css/tailwind.css`; `A` en `static/icons/edit-calendar-outline.svg` y `static/icons/event-busy-outline.svg`. Fuera de esas carpetas solo cambian pruebas, `scripts/diagnostico/sembrar_base_e2e.py` (no se corre en el servidor) y documentos.

#### B. Orden del despliegue (día 0, sin crear ni editar pedidos)

La consola de PythonAnywhere marca **UTC**: anota las horas en hora de Chile. **Sin `pip` y sin `migrate`.** Hazlo con poco uso y **sin cruzar la medianoche de Chile**: las zonas, los plazos y los «hace N días» dependen del día.

**La primera visita del día al panel ejecuta la mantención diaria** (`mantencion-diaria.md`). Para el respaldo, abre directamente `/base_datos/respaldar_bd/`: así la mantención recién corre cuando el respaldo manual ya cubre el corte.

1. **Línea base**, antes de tocar nada. En cada consola nueva se definen primero las variables:

   ```bash
   PROYECTO="$HOME/ManzagraficaPedidosApp"
   VENV="$PROYECTO/venv"
   L=/var/log/manzagrafica.pythonanywhere.com.server.log
   cd "$PROYECTO"
   source "$VENV/bin/activate"
   git status --short
   git describe --tags
   TZ=America/Santiago date "+%F %T"
   grep -c "nivel=ERROR" $L
   grep -c "Missing staticfiles" $L
   grep -c "No se pudo leer el ícono" $L
   ```

   Esperado: `git status --short` vacío y `v15.5-trabajo-semanal`. Anota los tres conteos.
2. **Respaldo verificado, antes de tocar el código.** Genera y descarga (`respaldo.md`, sección 2). Después, en el servidor:

   ```bash
   sha256sum "$(ls -t backups/respaldo_*.sql | head -n 1)"
   ```

   y en tu PC, en la raíz del repositorio (`respaldo.md`, sección 3):

   ```powershell
   python scripts\verificar_respaldo.py "<ruta del volcado>"
   $LASTEXITCODE
   ```

   El código debe ser `0` y el SHA-256 igual en los dos lados. **Si no, no sigas.**
3. **Cifras con el código anterior.** Abre `/pedidos/trabajo-semanal/` y anota los cuatro números de la leyenda («Atrasados», «Esta semana», «Futuros», «Sin fecha»), el porcentaje, el día más exigente, su cantidad y el total de cada zona. Sin nombres de clientes. Anota además los activos:

   ```bash
   python manage.py shell -c "from pedidos.models import Pedido; a = Pedido.objects.exclude(estado='TERMINADO'); print('activos', a.count(), '- sin fecha', a.filter(fecha_entrega=None).count())"
   ```

   Solo lee y entrega dos conteos.
4. **Seguidos y sin pausa** (anota la hora del checkout). Nunca `git pull` ni `git checkout main` (3.2):

   ```bash
   git fetch origin --tags
   git checkout v15.6-por-agendar
   git describe --tags
   python manage.py collectstatic --noinput
   python manage.py check
   ```

   Esperado: `v15.6-por-agendar`; `3 static files copied …, N post-processed` [derivado], sin `Traceback`; `check` sin problemas. Si `collectstatic` falla, **no recargues:** retrocede (apartado C).

   > **No te detengas entre el checkout y el Reload, y no abras Trabajo semanal.** El proceso que sigue en marcha tiene la vista y el selector de `v15.5`. Si todavía no había dibujado esa pantalla, lee del disco la plantilla nueva y la combina con los datos anteriores [derivado de leer el código; no se simuló]: no debería dar error 500 y las tres zonas se verían igual, pero **la Zona Por Agendar no sale** (la vista anterior no entrega su lista) y **la leyenda ya dice «Por agendar» y, si hay pedidos sin fecha, enlaza a una zona que no existe**. Además conserva el nombre del CSS anterior, que no trae `bg-agendar` ni `fill-agendar` [consola]: el punto de la leyenda queda sin color y el tramo de la barra se pinta negro, el relleno por defecto del SVG [derivado]. Si ya la había dibujado, sigue mostrando la pantalla anterior completa. Se arregla con el Reload.
5. **Un solo Reload** (3.6). Anota la hora.
6. **`Ctrl+F5` en cada equipo** que use el sistema. En el celular, recarga la página.
7. **Comprobaciones** (P4 a P15, abajo), con la consola del navegador abierta (F12) en el computador.
8. **`server.log`, solo cuando hayas terminado todas las comprobaciones:**

   ```bash
   grep "Starting uWSGI" $L | tail -n 2 | cut -c1-19
   grep "aplicacion_lista" $L | tail -n 1 | grep -o "segundos=[0-9.]*"
   grep -c "nivel=ERROR" $L
   grep -c "Missing staticfiles" $L
   grep -c "No se pudo leer el ícono" $L
   ```

**Qué comprobar y qué evidencia pegar.** Sin nombres de clientes ni de usuarios, números de pedido, claves ni montos; no hacen falta capturas. **Nada de esto crea ni cambia datos:** no se crean ni se editan pedidos para probar.

| # | Comprobación | Resultado esperado | Qué pegar |
| :- | :----------- | :----------------- | :-------- |
| P1 | Línea base (paso 1) | Sin cambios locales, `v15.5-trabajo-semanal` | Salida, hora de Chile y los tres conteos |
| P2 | Respaldo (paso 2) | Código `0` y el mismo SHA-256 | Nombre del archivo, código y SHA-256 |
| P3 | Checkout, `collectstatic`, `check` y Reload | Lo del paso 4 y un solo Reload | Salida, hora del checkout y del Reload |
| P4 | **Título** | «Trabajo Semanal» y «Pedidos activos ordenados por su fecha de entrega.» | Sí o no |
| P5 | **Cifras, antes y después** | «Atrasados», «Esta semana», «Futuros», porcentaje de presión, día, su cantidad y los totales de las tres zonas, iguales que en el paso 3. Si alguien editó pedidos entremedio, repite el conteo | Las cifras de antes y después |
| P6 | **Zona Por Agendar** | Está antes de la Zona Crítica. Su total = activos sin fecha del paso 3 = «Por agendar» de la leyenda = el «Sin fecha» de antes; los cuatro números de la leyenda suman los activos | Las cuatro cifras |
| P7 | **Barra de presión** | El porcentaje es el del paso 3. El tramo «Por agendar» y su punto son del mismo violeta que la zona | Sí o no |
| P8 | **Orden** | En «Solicitado», de arriba hacia abajo las fechas van de la más antigua a la más reciente y los «hace N días» no aumentan | Sí o no |
| P9 | **«Asignar fecha», sin guardar** | En la primera y en otra fila, abre «Editar Pedido» con **el mismo número** de la fila y la fecha de entrega vacía. **No pulses Guardar** ni pongas fecha; vuelve con Atrás del navegador (no con «Cancelar», que lleva al panel) | Sí o no |
| P10 | **Enlace de la leyenda** | «Por agendar» baja a la zona nueva | Sí o no |
| P11 | **Las otras zonas, como antes** | Columna «Entrega», plazos en palabras y el ojo abre el pedido de la fila; «Atrasados», «Esta semana» y «Futuros» bajan a su zona; en el panel, las tarjetas Zona Crítica y Zona Urgente llegan a la suya | Resultado |
| P12 | **Celular real** | Sin desplazamiento horizontal; la zona es una lista; tocar cualquier parte de una fila abre la edición de ese pedido (sin guardar) | Resultado y modelo de navegador |
| P13 | **Claro y oscuro**, en el computador y en el celular | Zona, barra, leyenda, botón y «hace N días» se leen | Resultado por modo |
| P14 | **Aviso** | Se avisó a quien usa el sistema (texto de arriba) | Sí o no |
| P15 | Consola del navegador durante P4 a P13 | Sin errores ni bloqueos de la política de contenido | Cualquier error o bloqueo, o «ninguno» |
| P16 | `server.log` (paso 8) | Un solo `Starting uWSGI` nuevo; los tres conteos iguales que en P1 | La salida de los cinco comandos |

**Si ese día no hay activos sin fecha** (paso 3 en 0): la zona no aparece y la leyenda dice «0 Por agendar» sin enlace. Es lo correcto; P6, P8, P9, P10 y la parte de la zona de P12 quedan sin verificar. No se crea un pedido para verlos.

**No se provoca en producción:** la zona ausente, «hoy», «hace 1 día», las otras zonas vacías, «Sin carga» ni el día sin pedidos activos. Los cubren las pruebas.

**No es una falla:** la zona va ordenada por antigüedad de la solicitud, no por número de pedido; el violeta del tramo no es el mismo de las referencias (manda `DESIGN.md`); y en el celular, al llegar a una zona por un enlace, la barra superior puede quedar fuera de la vista (defecto anterior, anotado en el registro).

Pega las respuestas en la conversación con el agente, que las consolida en `_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-06-produccion.md`.

#### C. Retroceso

Si Trabajo semanal da error o no se puede usar, muestra cifras distintas, «Asignar fecha» abre un pedido que no es el de la fila, o cambian las otras zonas. A `v15.5-trabajo-semanal`, con los mismos cuidados del paso 4:

```bash
git status --short
git checkout v15.5-trabajo-semanal
git describe --tags
python manage.py collectstatic --noinput
python manage.py check
```

y **un** Reload, con `Ctrl+F5` en cada equipo. No hay datos que deshacer: una fecha asignada desde la zona es un dato válido para las dos versiones.

- El `checkout` quita los dos íconos nuevos de `static/icons/`; sus copias pueden seguir en `staticfiles/`: es normal y no se usan.
- `collectstatic` debería copiar 1 archivo (`tailwind.css`) [derivado].
- Vuelve la pantalla anterior, sin la zona y con «Sin fecha» en la barra.
- Entre el checkout y el Reload, el proceso en marcha podría dibujar la plantilla anterior con el CSS nuevo, que no trae `bg-control` ni `stroke-apoyo` [consola]: el punto «Sin fecha» quedaría sin color y su tramo sin borde [derivado]. Se arregla con el Reload.
- Después, `grep -c "nivel=ERROR" $L` no debe seguir subiendo.

#### D. Resultado del día 0 (2026-12-28, hora de Chile)

Texto anterior de este apartado: **Pendiente.**

- **Antes de etiquetar, en el PC (apartado A) [consola]:** huella `c93f430741ab` (95.199 B); suite de 1.453 pruebas `OK` (2 omitidas, 1.576 s; las líneas `ERROR` y el `WARNING` de CSRF los provocan las pruebas); `check` sin problemas; `No changes detected`; árbol limpio; `check --deploy` solo con `W005` y `W021`. Etiqueta sobre `5966bd3`, subida (referencia `ad55992d`), con los siete archivos esperados y sin cambios en `requirements.txt`, migraciones ni modelos.
- **Línea base, 11:05:16 [consola]:** sin cambios locales, `v15.5-trabajo-semanal`, `nivel=ERROR` 1, `Missing staticfiles` 0, íconos sin leer 0.
- **Respaldo, previo al checkout [consola]:** `respaldo_28-12-2026_11-05-29.sql`, 1.718.031 bytes, 20 de 20 tablas, VÁLIDO, código 0, SHA-256 `01d1a76f3abc27caf5eac6f19fa03ac17c7f7fa5474159cb734c56a485b5d7b0`, igual en el servidor y en el PC.
- **Activos antes [consola]:** 32, de ellos 3 sin fecha.
- **Despliegue [consola]:** checkout a `v15.6-por-agendar` cerca de las 11:07:06; `collectstatic` con 3 copiados, 268 sin cambios y 114 post-procesados; `check` sin problemas. Arranque a las 11:07:55, el único después del checkout.
- **Después, 11:35:15, tras las comprobaciones [consola]:** `aplicacion_lista` 0,74 s; `nivel=ERROR` 1, `Missing staticfiles` 0 e íconos sin leer 0, iguales que en la línea base. El log muestra además un arranque a las 10:08:06, anterior a la línea base y ajeno al despliegue; causa no determinada.
- **Cifras, antes y después [captura]:** atrasados 12, esta semana 15, futuros 2, sin fecha o por agendar 3, presión 84 %, martes 29 con 5. 12 + 15 + 2 + 3 = 32; las columnas 1, 5, 3, 5, 0, 0, 0 y 1 suman 15 [derivado]. Después: la zona antes de la Crítica, con 3 pedidos de 158, 73 y 69 días y el botón «Asignar fecha».
- **P4 a P15 [dicho]:** conformes; «Asignar fecha» se abrió en dos filas sin guardar. Celular: Samsung Galaxy A55 con Chrome. `Ctrl+F5` hecho y aviso dado a quien usa el sistema.
- **Sin verificar:** la zona ausente, «hoy», «hace 1 día», otras zonas vacías, «Sin carga» y el día sin pedidos activos (no se provocaron en producción); no se guardó ninguna fecha; Safari, Firefox y lector de pantalla. [Bitácora](../../_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-06-produccion.md).

### 3.41 Despliegue de la 15-07 (`v15.7-estadisticas-bd`): Estadísticas de la base de datos

La pantalla «Estadísticas de la base de datos», solo para superusuario, cambia de diseño: un veredicto arriba («Todo en orden», «Conviene revisar el espacio», «Hay que respaldar»…), tres preguntas (disco, respaldo y mantención), el tamaño con su gráfico, «Qué hay guardado» y cuatro desplegables con todo el detalle. Los cálculos, los umbrales y la única consulta no cambian. Van juntas las dos etapas. Sin migraciones y sin dependencias nuevas: entre `v15.6-por-agendar` (`5966bd3`) y `612902e` no cambian `requirements.txt`, `pedidos/migrations/` ni los modelos. **Con `collectstatic`** (cambia `tailwind.css` y hay cinco íconos nuevos) y con el respaldo de rutina. Detalle en la [iteración 15-07](../../_planificacion/10_epicas/epica-15-diseno-visual/iteracion-15-07-estadisticas-base-de-datos.md) y en sus bitácoras ([etapa A](../../_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-07-a.md) y [etapa B](../../_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-07-b.md)). **Etiqueta** `v15.7-estadisticas-bd`; retroceso: `v15.6-por-agendar`.

El desarrollador comprobó en su réplica que la pantalla se parece a las referencias (se quedan las cifras en 36 px y el título del veredicto en 28 px), una persona que no programa la leyó y explicó bien qué hacer, y las frases nuevas quedan [dicho, 2026-12-28].

> **Aviso:** la pantalla es solo para superusuario; no hay que avisar a quienes operan el sistema. Si otra persona entra como superusuario: «“Estadísticas BD” ahora dice arriba si hay algo que hacer. El detalle de siempre está más abajo, en “Detalles y explicaciones”.»

**Estado: desplegado y verificado (2026-12-28), sin retroceso, con una desviación: el respaldo se hizo después del Reload.** Resultado en el apartado D. Texto anterior: preparado, sin desplegar (2026-12-28).

#### A. Antes (en tu PC)

1. `main` limpio y sincronizado, con los documentos de esta preparación ya en `main`:

   ```powershell
   git fetch origin
   git status --short --branch
   ```

   Esperado: solo la línea `## main...origin/main`.
2. Estilos, pruebas y revisiones (con el contenedor MySQL encendido):

   ```powershell
   python scripts/compilar_css.py
   python manage.py test pedidos
   python manage.py check
   python manage.py makemigrations --check --dry-run
   git status --short
   ```

   Esperado: huella `e16fdb06229b` (96.637 B); suite de 1.481 pruebas `OK` (2 omitidas), `check` sin problemas, `No changes detected` y `git status --short` vacío (el CSS compilado no cambia). **La suite completa se repite aquí:** la última dio 1 falla (un testigo de los estilos), se corrigió y solo se repitió su módulo. **Si no queda `OK`, no etiquetes.**
3. `check --deploy` con la configuración de producción (3.33, apartado A): solo `W005` y `W021`.

   ```powershell
   $env:DEBUG = "False"; $env:SEGURIDAD_PRODUCCION = "True"
   $env:SECRET_KEY = python -c "import secrets; print(secrets.token_urlsafe(60))"
   python manage.py check --deploy
   Remove-Item Env:DEBUG, Env:SEGURIDAD_PRODUCCION, Env:SECRET_KEY
   ```

4. **El día del despliegue**, la etiqueta anotada (sección 1):

   ```powershell
   git status --short
   $hoy = Get-Date -Format "yyyy-MM-dd"
   git tag -a v15.7-estadisticas-bd -m "Iteración 15-07 · desplegada el $hoy"
   git push origin v15.7-estadisticas-bd
   git tag -n v15.7-estadisticas-bd
   ```

5. `git ls-remote --tags origin v15.7-estadisticas-bd` devuelve una línea.
6. `git diff --stat v15.6-por-agendar v15.7-estadisticas-bd -- requirements.txt pedidos/migrations pedidos/models` sale vacío.
7. `git diff --name-status v15.6-por-agendar v15.7-estadisticas-bd -- pedidos/base_datos.py pedidos/selectors pedidos/views pedidos/urls.py PedidosApp pedidos/templates templates static` lista ocho archivos: `M` en `pedidos/base_datos.py`, `estadisticas_bd.html` y `static/css/tailwind.css`; `A` en `static/icons/` con `bar-chart.svg`, `check-circle.svg`, `error.svg`, `hard-drive-outline.svg` y `warning.svg`. Fuera de esas rutas solo cambian pruebas y documentos.

#### B. Orden del despliegue (día 0, sin crear, subir ni restaurar nada a mano salvo el respaldo del paso 2)

La consola de PythonAnywhere marca **UTC**: anota las horas en hora de Chile. **Sin `pip` y sin `migrate`.** Hazlo con poco uso, **todo el mismo día de Chile y sin cruzar la medianoche**.

**El orden importa.** El respaldo del paso 2 cambia el último respaldo, el porcentaje de disco y el veredicto; la primera visita del día al panel ejecuta la mantención diaria (`mantencion-diaria.md`), que cambia la mantención, el tamaño, las filas por tabla y el gráfico. Por eso **las cifras de «antes» se anotan después de los dos** (paso 3).

1. **Línea base**, antes de tocar nada. En cada consola nueva se definen primero las variables:

   ```bash
   PROYECTO="$HOME/ManzagraficaPedidosApp"
   VENV="$PROYECTO/venv"
   L=/var/log/manzagrafica.pythonanywhere.com.server.log
   cd "$PROYECTO"
   source "$VENV/bin/activate"
   git status --short
   git describe --tags
   TZ=America/Santiago date "+%F %T"
   grep -c "nivel=ERROR" $L
   grep -c "Missing staticfiles" $L
   grep -c "No se pudo leer el ícono" $L
   ```

   Esperado: `git status --short` vacío y `v15.6-por-agendar`. Anota los tres conteos.
2. **Respaldo verificado, antes de tocar el código.** Entra **directo** a `/base_datos/respaldar_bd/` (no por el panel), genera y descarga (`respaldo.md`, sección 2). Después, en el servidor:

   ```bash
   sha256sum "$(ls -t backups/respaldo_*.sql | head -n 1)"
   ```

   y en tu PC, en la raíz del repositorio (`respaldo.md`, sección 3):

   ```powershell
   python scripts\verificar_respaldo.py "<ruta del volcado>"
   $LASTEXITCODE
   ```

   El código debe ser `0` y el SHA-256 igual en los dos lados. **Si no, no sigas.**
3. **Cifras con el código anterior**, en este orden:
   1. Abre el panel **una vez**: corre la mantención del día, si no había corrido. No genera otro respaldo, porque el del paso 2 ya cubre el corte [derivado].
   2. Anota la tarjeta «Respaldo BD» del panel.
   3. Abre `/base_datos/estadisticas_bd/` y anota: porcentaje y «X de Y» del disco; el desglose (respaldos, imágenes, referencias, total medido y base fija); fecha y hora del último respaldo y de la última mantención; «Días sin fila» (N de M); tamaño de la base y crecimiento del mes; filas y cambio de cada tabla, y la tabla mes a mes del gráfico. En la pantalla anterior todo está a la vista.

   **Desde aquí hasta comparar:** no generes otro respaldo. Si alguien sube imágenes entremedio, cambian el porcentaje y el desglose, y es correcto.
4. **Seguidos y sin pausa** (anota la hora del checkout). Nunca `git pull` ni `git checkout main` (3.2):

   ```bash
   git fetch origin --tags
   git checkout v15.7-estadisticas-bd
   git describe --tags
   python manage.py collectstatic --noinput
   python manage.py check
   ```

   Esperado: `v15.7-estadisticas-bd`; `6 static files copied …, 270 unmodified, N post-processed` [derivado], sin `Traceback`; `check` sin problemas. Si `collectstatic` falla, **no recargues:** retrocede (apartado C).

   > **No te detengas entre el checkout y el Reload, y no abras las estadísticas de la base.** Si el proceso en marcha ya había dibujado esa pantalla (por el paso 3, es lo normal), sigue mostrando la anterior completa. Si no la había dibujado desde su último arranque (por ejemplo, porque se reinició después del paso 3 y atendió otras páginas), lee del disco la plantilla nueva y la combina con los datos y el CSS anteriores [derivado de simular la página en el PC con datos inventados; no se vio en un navegador]: no da error 500, pero sale **un recuadro verde de veredicto con su visto bueno, sin título ni frase** (no evaluó nada: no le creas), las cifras grandes de respaldo y mantención vacías, las barras del gráfico fuera de su lugar o de la vista y sin valores, y parte del diseño sin estilos. Se arregla con el Reload. Las demás pantallas no cambian.
5. **Un solo Reload** (3.6). Anota la hora.
6. **`Ctrl+F5`** en el computador. En el celular, recarga la página.
7. **Comprobaciones** (P4 a P15, abajo), solo con superusuario y con la consola del navegador abierta (F12) en el computador.
8. **`server.log`, solo cuando hayas terminado todas las comprobaciones:**

   ```bash
   grep "Starting uWSGI" $L | tail -n 2 | cut -c1-19
   grep "aplicacion_lista" $L | tail -n 1 | grep -o "segundos=[0-9.]*"
   grep -c "nivel=ERROR" $L
   grep -c "Missing staticfiles" $L
   grep -c "No se pudo leer el ícono" $L
   ```

**Qué comprobar y qué evidencia pegar.** Sin nombres de clientes ni de usuarios, números de pedido, claves ni montos; no hacen falta capturas. **Nada de esto crea ni cambia datos:** no se crean, suben ni restauran respaldos para probar.

| # | Comprobación | Resultado esperado | Qué pegar |
| :- | :----------- | :----------------- | :-------- |
| P1 | Línea base (paso 1) | Sin cambios locales, `v15.6-por-agendar` | Salida, hora de Chile y los tres conteos |
| P2 | Respaldo (paso 2) | Código `0` y el mismo SHA-256 | Nombre del archivo, código y SHA-256 |
| P3 | Checkout, `collectstatic`, `check` y Reload | Lo del paso 4 y un solo Reload | Salida, hora del checkout y del Reload |
| P4 | **Veredicto coherente con las cifras** | Con disco bajo 70 %, respaldo de hoy, medición completa y mantención registrada: verde, «Todo en orden», «…el último respaldo es de hoy y la mantención diaria está corriendo», con ícono. Si las cifras dicen otra cosa, rige la tabla de la iteración. **No** sale el aviso de entorno de desarrollo | El título y la frase |
| P5 | **Cifras, antes y después** | Iguales a las del paso 3: porcentaje, «X de Y» y desglose; último respaldo y última mantención (fecha y hora); tamaño y crecimiento; filas y cambio por tabla. El desglose está en «Cómo se calcula el uso del disco» y «Días sin fila», en «Qué significan las fechas…» | Sí o no; si no, las dos cifras |
| P6 | **Gráfico** | Una barra por mes con su valor encima, el mes en curso en amarillo y «Diciembre va en curso», sin eje; los valores son los de «Tamaño de la base, mes a mes» y los de antes | Sí o no, y cuántos meses hay |
| P7 | **Los cuatro desplegables, con mouse** | El del disco viene abierto y los otros tres cerrados; cada uno abre y cierra, y la flecha gira | Sí o no |
| P8 | **Los cuatro desplegables, con teclado** | Con Tab se llega a cada título, con foco visible; Enter o Espacio abre y cierra | Sí o no |
| P9 | **«Ver los respaldos»** | El botón del veredicto y el enlace «Ver los respaldos del servidor» abren «Respaldar BD». **Solo mira y vuelve:** no generes, subas, descargues ni restaures | Sí o no |
| P10 | **Panel** | La tarjeta «Respaldo BD» muestra lo mismo que en el paso 3 y se ve igual | Sí o no |
| P11 | **Usuario común sin acceso** (sin abrir `/base_datos/` con él) | El comando de abajo entrega `codigo 302` | La última línea |
| P12 | **Celular real** | Sin desplazamiento horizontal de la página; las tres preguntas, una bajo otra; el botón del veredicto a lo ancho; los desplegables abren al tocar. Con más de nueve meses, el gráfico se desplaza y parte en el mes en curso | Resultado y modelo de navegador |
| P13 | **Claro y oscuro**, en el computador y en el celular | Veredicto, insignia, barra, gráfico, tabla y desplegables se leen | Resultado por modo |
| P14 | Consola del navegador durante P4 a P13 | Sin errores ni bloqueos de la política de contenido | Cualquier error o bloqueo, o «ninguno» |
| P15 | `server.log` (paso 8) | Un solo `Starting uWSGI` nuevo; los tres conteos iguales que en P1 | La salida de los cinco comandos |

Para P11, en la consola del servidor. Llama a la pantalla con un usuario sin superusuario que no existe en la base y no se guarda: solo lee y no inicia sesión.

```bash
python manage.py shell -c "from django.conf import settings; from django.test import RequestFactory; from django.contrib.auth.models import User; from pedidos import views; r = RequestFactory().get('/', HTTP_HOST=settings.ALLOWED_HOSTS[0]); r.user = User(username='x'); print('codigo', views.estadisticas_bd(r).status_code)"
```

`302` es la redirección al acceso. **Si entrega `200`, retrocede.**

**No se provoca en producción:** los niveles amarillo y rojo del disco; los veredictos «Hay que respaldar», «Queda poco espacio», «Conviene revisar el espacio» y «Falta información»; sin respaldos o con más de 16 días; medición incompleta, sin base fija, sin registros y un solo mes. Los cubren las pruebas, y los niveles se revisaron en el navegador con archivos ficticios.

**No es una falla:** la cifra grande dice «Hoy, HH:MM» y la fecha completa va debajo; el gráfico ya no tiene eje; las cifras miden algo menos que en las referencias; y el menú «Base de Datos» sigue visible para un usuario común, que no puede entrar (defecto anterior, anotado en el registro).

Pega las respuestas en la conversación con el agente, que las consolida en `_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-07-produccion.md`.

#### C. Retroceso

Si las estadísticas dan error o no se pueden usar, muestran cifras distintas sin explicación, el veredicto contradice las cifras, P11 entrega `200` o cambia la tarjeta del panel. A `v15.6-por-agendar`, con los mismos cuidados del paso 4:

```bash
git status --short
git checkout v15.6-por-agendar
git describe --tags
python manage.py collectstatic --noinput
python manage.py check
```

y **un** Reload, con `Ctrl+F5`. No hay datos que deshacer.

- El `checkout` quita los cinco íconos nuevos de `static/icons/`; sus copias pueden seguir en `staticfiles/`: es normal y no se usan.
- `collectstatic` debería copiar 1 archivo (`tailwind.css`) [derivado].
- Entre el checkout y el Reload, si el proceso en marcha no había dibujado las estadísticas, podría combinar la plantilla anterior con los datos nuevos: el gráfico queda con las barras amontonadas a la izquierda [derivado de la misma simulación]. Se arregla con el Reload.
- Después, `grep -c "nivel=ERROR" $L` no debe seguir subiendo.

#### D. Resultado del día 0 (2026-12-28, hora de Chile)

Texto anterior de este apartado: **Pendiente.**

- **Antes de etiquetar, en el PC (apartado A) [consola]:** suite de 1.481 pruebas `OK` (2 omitidas, 1.191 s); CSS de 96.637 B, huella `e16fdb06229b`; `check` sin problemas; sin migraciones; `check --deploy` solo con `W005` y `W021`. Etiqueta sobre `daf917c`, verificada en `origin`.
- **Línea base, 14:26 [consola]:** `v15.6-por-agendar`, sin cambios locales, `nivel=ERROR` 1, `Missing staticfiles` 0, íconos sin leer 0.
- **Despliegue [consola]:** checkout a `v15.7-estadisticas-bd` a las 14:31; `collectstatic` con 6 copiados, 270 sin cambios y 117 post-procesados; `check` sin problemas. Un solo Reload, a las 14:31:52; `aplicacion_lista` 0,70 s.
- **Desviación del paso B2 (respaldo) [consola]:** el respaldo verificado de este despliegue se generó **después** del Reload, no antes: `respaldo_28-12-2026_14-36-59.sql`, 1.720.602 bytes, 20 de 20 tablas, código 0, SHA-256 `5f40466da644107492d8c9e58f1c861d32e1837e92afc942141dae7e85c95b05`, igual en el servidor y en el PC. **No es un respaldo previo.** Antes del cambio regía `respaldo_28-12-2026_11-05-29.sql`, verificado en el despliegue de la 15-06 (3.40). La versión no cambia datos ni esquema.
- **Usuario común (P11) [consola]:** `codigo 302`.
- **Cifras, antes y después [captura]:** disco 41,0 % (209,8 de 512,0 MiB), último respaldo 11:05, mantención 00:08, tamaño 2,48 MiB, y las filas por tabla y los 11 meses del gráfico, iguales.
- **Después, tras las comprobaciones [consola]:** ningún otro inicio; `nivel=ERROR` 1, `Missing staticfiles` 0 e íconos sin leer 0, iguales que en la línea base.
- **P4 a P10 y P12 a P14 [dicho]:** conformes. Celular: Samsung Galaxy A55 con Chrome; el gráfico se desplaza y parte en diciembre. `Ctrl+F5` hecho.
- **Sin verificar:** los niveles amarillo y rojo del disco; los veredictos «Hay que respaldar», «Queda poco espacio», «Conviene revisar el espacio» y «Falta información»; sin respaldos o con más de 16 días; medición incompleta, sin base fija, sin registros y un solo mes (no se provocaron en producción); Safari, Firefox y lector de pantalla. [Bitácora](../../_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-07-produccion.md).

### 3.42 Despliegue de la 15-08 (`v15.8-listados-detalles`): listados, detalles y estadísticas de negocio

Doce pantallas de uso diario cambian de diseño: seis listados (pedidos, cotizaciones, pagos, clientes, productos y «Respaldar BD»), cuatro fichas (pedido, cotización, pago y producto) y las dos estadísticas. Las acciones, los enlaces y las cuentas son los de antes. Se suma que «Imprimir» de pedido y de pago ya no sale en blanco, que la fecha y la hora del pago se leen bien, que la paginación se ve en el celular y que WhatsApp va en verde. Van juntas las tres etapas. Sin migraciones y sin dependencias nuevas: entre `v15.7-estadisticas-bd` (`daf917c`) y `e2e80e1` no cambian `requirements.txt`, `pedidos/migrations/`, los modelos ni las rutas. **Con `collectstatic`** (cambian `index.css`, `index.js` y `tailwind.css`; se quitan cinco íconos) y con el respaldo de rutina. Detalle en la [iteración 15-08](../../_planificacion/10_epicas/epica-15-diseno-visual/iteracion-15-08-listados-detalles-y-estadisticas.md) y en sus bitácoras ([A](../../_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-08-a.md), [B](../../_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-08-b.md) y [C](../../_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-08-c.md)). **Etiqueta** `v15.8-listados-detalles`; retroceso: `v15.7-estadisticas-bd`.

El desarrollador revisó en su réplica las tres etapas y quedó conforme, incluida la impresión de pedido y de pago [dicho, 2026-12-29].

> **Aviso: sí, hay que avisar a quienes operan el sistema.** Cambian las pantallas que usan a diario.
>
> Antes: «Hoy a las HH:MM actualizo el sistema. No lo usen hasta que les avise; serán unos minutos.»
>
> Después: «Listo. Recarguen la página. Los listados, las fichas de pedido, cotización, pago y producto y las estadísticas se ven distintos, pero se usan igual. El filtro “Completado” ahora se llama “Terminado”. En el celular los listados se ven uno bajo otro. En la ficha del pedido el saldo pendiente sale en grande, y “Imprimir” del pedido y del pago ya no sale en blanco. Si algo se ve raro o un número no cuadra, avísenme.»

**Estado: desplegado y verificado (2026-12-29), sin retroceso.** Resultado en el apartado D. Texto anterior: preparado, sin desplegar (2026-12-29).

#### A. Antes (en tu PC)

1. `main` limpio y sincronizado, con los documentos de esta preparación ya en `main`:

   ```powershell
   git fetch origin
   git status --short --branch
   ```

   Esperado: solo la línea `## main...origin/main`.
2. Estilos, pruebas y revisiones (con el contenedor MySQL encendido):

   ```powershell
   python scripts/compilar_css.py
   python manage.py test pedidos
   python manage.py check
   python manage.py makemigrations --check --dry-run
   git status --short
   ```

   Esperado: huella `3374a2d07f17` (88.281 B); suite de 1.536 pruebas `OK` (2 omitidas), `check` sin problemas, `No changes detected` y `git status --short` vacío (el CSS compilado no cambia). **La suite completa se repite aquí, antes de etiquetar.** Tarda unos 23 minutos. **Si no queda `OK`, no etiquetes.**
3. `check --deploy` con la configuración de producción (3.33, apartado A): solo `W005` y `W021`.

   ```powershell
   $env:DEBUG = "False"; $env:SEGURIDAD_PRODUCCION = "True"
   $env:SECRET_KEY = python -c "import secrets; print(secrets.token_urlsafe(60))"
   python manage.py check --deploy
   Remove-Item Env:DEBUG, Env:SEGURIDAD_PRODUCCION, Env:SECRET_KEY
   ```

4. **El día del despliegue**, la etiqueta anotada (sección 1):

   ```powershell
   git status --short
   $hoy = Get-Date -Format "yyyy-MM-dd"
   git tag -a v15.8-listados-detalles -m "Iteración 15-08 · desplegada el $hoy"
   git push origin v15.8-listados-detalles
   git tag -n v15.8-listados-detalles
   ```

5. `git ls-remote --tags origin v15.8-listados-detalles` devuelve una línea.
6. `git diff --stat v15.7-estadisticas-bd v15.8-listados-detalles -- requirements.txt pedidos/migrations pedidos/models pedidos/urls.py PedidosApp` sale vacío.
7. Los archivos de la aplicación que cambian son 28:

   ```powershell
   git diff --name-status v15.7-estadisticas-bd v15.8-listados-detalles -- pedidos/views pedidos/selectors pedidos/services pedidos/templatetags pedidos/forms.py pedidos/base_datos.py pedidos/templates templates static
   ```

   | Estado | Archivos |
   | :----- | :------- |
   | `M` (2) | `pedidos/views/`: `estadisticas.py`, `pedidos.py` |
   | `M` (12) | `pedidos/templates/pedidos/`: `base_de_datos/respaldar_bd.html`, `clientes/cliente_list.html`, `cotizaciones/cotizacion_detail.html`, `cotizaciones/cotizacion_list.html`, `estadisticas/estadisticas_pagos.html`, `estadisticas/estadisticas_pedidos.html`, `pagos/pago_detail.html`, `pagos/pago_list.html`, `pedidos/pedido_detail.html`, `pedidos/pedido_list.html`, `productos/producto_detail.html`, `productos/producto_list.html` |
   | `M` (6) | `templates/`: `base.html`, `partials/_boton.html`, `partials/_boton_icono.html`, `partials/_estado.html`, `partials/_estado_vacio.html`, `partials/_paginacion.html` |
   | `M` (3) | `static/`: `css/index.css`, `css/tailwind.css`, `js/index.js` |
   | `D` (5) | `static/icons/`: `cached-outline.svg`, `edit-note-outline.svg`, `pending-actions-outline.svg`, `send-outline.svg`, `trending-down-outline.svg` |

   Fuera de esas rutas solo cambian pruebas y documentos.

#### Entre el checkout y el Reload

El proceso en marcha conserva el código anterior y, en memoria, las plantillas que ya dibujó y los nombres de los estáticos anteriores. Las plantillas y piezas comunes que no haya dibujado desde su último arranque **las lee del disco, ya nuevas**, y las combina con el código, el CSS y el JavaScript anteriores. No se espera un error 500: las plantillas nuevas no usan etiquetas, filtros, rutas ni estáticos que el código anterior no tenga, y las vistas solo agregan datos [derivado de leer el código; no se probó].

| Si se abre en ese momento | Qué podría verse |
| :------------------------ | :--------------- |
| Estadísticas de pedidos | Todos los números y puntos del gráfico amontonados arriba a la izquierda y los meses uno sobre otro |
| Ficha de un pedido | La barra de pago vacía aunque haya abonos, sin el plazo y sin el rojo del atraso |
| Ficha de pedido o de pago | «Imprimir» sigue en blanco o no hace nada |
| Listado de pedidos | Los encabezados no ordenan |
| Cualquiera de las doce con plantilla nueva | Parte del diseño sin estilos. Los botones de WhatsApp quedan sin el verde, con texto negro que en modo oscuro casi no se lee |
| Cotizaciones | Puede aparecer el estado en mayúsculas y sin su color, o «Eliminar» en amarillo |

Una pantalla que ya estaba en memoria se ve como antes, completa; como mucho le falta un ícono eliminado que no había dibujado, y eso deja una línea `nivel=ERROR` con «No se pudo leer el ícono».

**No abras ni recargues ninguna de las doce pantallas entre el checkout y el Reload**, y pide que nadie use el sistema en esos minutos. Todo se arregla con el Reload.

#### B. Orden del despliegue (día 0, sin crear, editar, eliminar, cambiar estados ni registrar pagos)

La consola de PythonAnywhere marca **UTC**: anota las horas en hora de Chile. **Sin `pip` y sin `migrate`.** Hazlo con poco uso, **todo el mismo día de Chile y sin cruzar la medianoche**: los plazos y las cifras del mes dependen de la fecha.

1. **Línea base**, antes de tocar nada. En cada consola nueva se definen primero las variables:

   ```bash
   PROYECTO="$HOME/ManzagraficaPedidosApp"
   VENV="$PROYECTO/venv"
   L=/var/log/manzagrafica.pythonanywhere.com.server.log
   cd "$PROYECTO"
   source "$VENV/bin/activate"
   git status --short
   git describe --tags
   TZ=America/Santiago date "+%F %T"
   grep -c "nivel=ERROR" $L
   grep -c "Missing staticfiles" $L
   grep -c "No se pudo leer el ícono" $L
   ```

   Esperado: `git status --short` vacío y `v15.7-estadisticas-bd`. Anota los tres conteos.
2. **ALTO. Respaldo verificado, antes de tocar el código.** Sin este paso completo no hay despliegue. Entra **directo** a `/base_datos/respaldar_bd/` (no por el panel), genera y descarga (`respaldo.md`, sección 2). Después, en el servidor:

   ```bash
   sha256sum "$(ls -t backups/respaldo_*.sql | head -n 1)"
   ```

   y en tu PC, en la raíz del repositorio (`respaldo.md`, sección 3):

   ```powershell
   python scripts\verificar_respaldo.py "<ruta del volcado>"
   $LASTEXITCODE
   ```

   El código debe ser `0` y el SHA-256 igual en los dos lados. **Anota el nombre del archivo, el código y el SHA-256. Si falta alguno o no coincide, detente aquí.**
3. **Cifras y datos con el código anterior.** Guárdalos para ti: **no pegues en la conversación capturas, montos, nombres ni números de pedido.**
   1. `/pedidos/estadisticas/`: pedidos del mes, crecimiento, eficiencia y los 12 valores del gráfico.
   2. `/pagos/estadisticas/`: ingresos del mes; terminados sin pagar (monto y cantidad); riesgo (cantidad y valor); proyección; los tres porcentajes con su cantidad, y cuántas filas tiene la cobranza.
   3. Elige tres pedidos ya existentes: uno con saldo, uno pagado del todo y uno pendiente o en proceso con la entrega vencida. Anota su total, su saldo y su fecha de entrega.

   **Desde aquí hasta comparar, nadie ingresa pedidos ni pagos;** si alguien lo hace, las cifras cambian y es correcto.
4. **Puerta antes del checkout.** Este comando solo mira si hay un archivo de respaldo de la última hora:

   ```bash
   find backups -maxdepth 1 -name 'respaldo_*.sql' -mmin -60 | grep -q . && echo "HAY RESPALDO DE LA ULTIMA HORA" || echo "SIN RESPALDO RECIENTE: NO SIGAS"
   ```

   Sigue **solo** si responde que hay respaldo **y** tienes anotados el código `0` y el SHA-256 del paso 2. El comando no reemplaza la verificación. En la 15-07 el respaldo quedó hecho después del Reload y ya no servía como respaldo previo.
5. **Seguidos y sin pausa** (anota la hora del checkout). Nunca `git pull` ni `git checkout main` (3.2):

   ```bash
   git fetch origin --tags
   git checkout v15.8-listados-detalles
   git describe --tags
   python manage.py collectstatic --noinput
   python manage.py check
   ```

   Esperado: `v15.8-listados-detalles`; `3 static files copied …, 268 unmodified, N post-processed` [derivado], sin `Traceback`; `check` sin problemas. Si `collectstatic` falla, **no recargues:** retrocede (apartado C).
6. **Un solo Reload** (3.6). Anota la hora.
7. **`Ctrl+F5`** en el computador. En el celular, recarga la página.
8. **Comprobaciones** (P4 a P16, abajo), con la consola del navegador abierta (F12) en el computador.
9. **`server.log`, solo cuando hayas terminado todas las comprobaciones:**

   ```bash
   grep "Starting uWSGI" $L | tail -n 2 | cut -c1-19
   grep "aplicacion_lista" $L | tail -n 1 | grep -o "segundos=[0-9.]*"
   grep -c "nivel=ERROR" $L
   grep -c "Missing staticfiles" $L
   grep -c "No se pudo leer el ícono" $L
   ```

**Qué comprobar y qué evidencia pegar.** Sin nombres de clientes ni de usuarios, números de pedido, claves ni montos; no hacen falta capturas. **Todo es de solo lectura, con pedidos, cotizaciones y pagos que ya existen.** No pulses «Iniciar pedido», «Terminar pedido», «Reabrir», «Convertir a pedido», «Ingresar pago», «Editar», «Eliminar», «Subir» ni «Restaurar»; «Generar respaldo», solo en el paso 2.

| # | Comprobación | Resultado esperado | Qué pegar |
| :- | :----------- | :----------------- | :-------- |
| P1 | Línea base (paso 1) | Sin cambios locales, `v15.7-estadisticas-bd` | Salida, hora de Chile y los tres conteos |
| P2 | Respaldo (pasos 2 y 4) | Código `0`, el mismo SHA-256 y hecho antes del checkout | Nombre del archivo, código y SHA-256 |
| P3 | Checkout, `collectstatic`, `check` y Reload | Lo del paso 5 y un solo Reload | Salida, hora del checkout y del Reload |
| P4 | **Estadísticas de pedidos, antes y después** | Las mismas cifras del paso 3; el gráfico con un punto por mes sobre su mes, la línea llega hasta diciembre | Iguales: sí o no |
| P5 | **Estadísticas de pagos, antes y después** | Las mismas cifras del paso 3, las tres barras y las mismas filas en la cobranza | Iguales: sí o no |
| P6 | **Los seis listados**, en el computador («Respaldar BD», solo mirar) | Abren con sus datos; **«Acciones» a la vista** sin desplazar la tabla. En pedidos: el filtro dice «Terminado», un encabezado ordena y el buscador encuentra | Sí o no, y el ancho de la ventana o el equipo |
| P7 | **Las cuatro fichas** | Pedido, cotización, pago y producto abren con sus datos. En el pago, la fecha como «23 de diciembre, 2026» y la hora como «14:05» | Sí o no |
| P8 | **Saldo, «Pagado» y plazo** en los tres pedidos | Saldo = total − pagado, igual al de antes. Con saldo, en amarillo y barra a medias; pagado, «$0» en verde, «Pagado» y barra llena; el vencido muestra «N días de atraso» en rojo. En un terminado, solo la fecha | Sí o no, por pedido (sin número) |
| P9 | **Paginación en el celular**, en pedidos y cotizaciones | Se ve «Página X de Y»; se pasa a la siguiente y se vuelve. Con una sola página no hay controles | Sí o no; si no hay dos páginas, dilo |
| P10 | **Celular real**, las doce pantallas | Sin desplazamiento horizontal de la página; los listados y la cobranza, como lista; botones que se pueden tocar | Resultado y modelo de navegador |
| P11 | **Vista previa de impresión** de un pedido y de un pago (cierra con «Cancelar») | Salen los datos del registro en negro sobre blanco, sin menú ni botones, también con la aplicación en oscuro | Sí o no |
| P12 | **Los dos botones verdes** («Enviar WhatsApp» del pedido y «Cobrar (WhatsApp)» de la cobranza), en el computador | Verde con texto e ícono negros; abre WhatsApp con el número y el mensaje de siempre. **Cierra sin enviar nada** | Sí o no; si la cobranza está vacía, dilo |
| P13 | **Claro y oscuro**, en el computador y en el celular | Listados, fichas, gráfico, barras y botones se leen | Resultado por modo |
| P14 | **Usuario común:** un listado, una ficha de pedido y las dos estadísticas (no abras «Respaldar BD» con él) | Se ven igual que con superusuario | Sí o no |
| P15 | Consola del navegador durante P4 a P14 | Sin errores ni bloqueos de la política de contenido | Cualquier error o bloqueo, o «ninguno» |
| P16 | **Otras pantallas que usan las piezas cambiadas:** Trabajo semanal (solo mirar) y el pie de página | Se ven como antes; el pie se lee mejor en oscuro | Sí o no |
| P17 | `server.log` (paso 9) | Un solo `Starting uWSGI` nuevo; los tres conteos iguales que en P1 | La salida de los cinco comandos |

**No se provoca en producción:** un saldo negativo o un total en $0 (míralos solo si ya existen); listados sin registros y cobranza vacía; un cliente sin teléfono; estados de cotización que no existan; los cambios de estado, la conversión, la eliminación, la edición y el registro de pagos. Los cubren las pruebas y la revisión en la réplica.

**No es una falla:** las demás pantallas siguen imprimiendo en blanco (anotado para la 15-10); en el pedido, la cantidad y el subtotal salen con «,00»; al cambiar de página se pierde el orden elegido; los buscadores muestran dos «×»; en el celular el gráfico rotula un mes por medio. Todo esto está anotado en el registro.

Pega las respuestas en la conversación con el agente, que las consolida en `_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-08-produccion.md`.

#### C. Retroceso

Si una pantalla da error o no se puede usar; un saldo, «Pagado» o plazo no cuadra; las cifras de las estadísticas cambian sin explicación; WhatsApp abre otro número u otro mensaje; o «Acciones» queda fuera de la vista. A `v15.7-estadisticas-bd`, con los mismos cuidados del paso 5:

```bash
git status --short
git checkout v15.7-estadisticas-bd
git describe --tags
python manage.py collectstatic --noinput
python manage.py check
```

y **un** Reload, con `Ctrl+F5` en cada equipo. No hay datos que deshacer.

- El `checkout` devuelve los cinco íconos a `static/icons/`.
- Entre el checkout y el Reload pasa lo mismo al revés: una plantilla anterior que el proceso no tenga en memoria se combina con el CSS y el JavaScript de la `v15.8`, con parte del diseño sin estilos y sin ordenar por columna [derivado]. Se arregla con el Reload.
- Después del retroceso, la impresión de pedido y de pago vuelve a salir en blanco.
- Después, `grep -c "nivel=ERROR" $L` no debe seguir subiendo.

#### D. Resultado del día 0 (2026-12-29, hora de Chile)

Texto anterior de este apartado: **Pendiente.**

- **Antes de etiquetar, en el PC (apartado A) [consola]:** suite de 1.536 pruebas `OK` (2 omitidas, 1.306 s); CSS de 88.281 B, huella `3374a2d07f17`; `check` sin problemas; sin migraciones; `check --deploy` solo con `W005` y `W021`. Etiqueta verificada en `origin`; 28 archivos de la aplicación (23 `M` y 5 `D`).
- **Línea base, 13:04:35 [consola]:** `v15.7-estadisticas-bd`, sin cambios locales, `nivel=ERROR` 1, `Missing staticfiles` 0, íconos sin leer 0.
- **Respaldo, antes del cambio [consola]:** `respaldo_29-12-2026_13-04-46.sql`, 1.725.935 bytes, 20 de 20 tablas, código 0, SHA-256 `35ae7408d3cf56904ff587f61d65b8d263799ea3699744f84c81274626dcedd3`, igual en el servidor y en el PC.
- **Despliegue [consola]:** checkout a `v15.8-listados-detalles` hacia las 13:08; `collectstatic` con 3 copiados, 268 sin cambios y 112 post-procesados; `check` sin problemas. Un solo Reload, con inicio a las 13:09:06; `aplicacion_lista` 1,19 s.
- **Después, a las 13:14:37, tras las comprobaciones [consola]:** ningún otro inicio; `nivel=ERROR` 1, `Missing staticfiles` 0 e íconos sin leer 0, iguales que en la línea base. Una primera lectura, a las 13:10, fue anterior a terminar las comprobaciones: vale la de las 13:14.
- **P4 a P16 [dicho]:** conformes y sin errores. Celular: Samsung Galaxy A55 con Chrome. `Ctrl+F5` hecho. Aviso dado a quien usa el sistema.
- **Sin verificar:** no se provocaron en producción un saldo negativo o un total en $0, listados sin registros y cobranza vacía, un cliente sin teléfono, estados de cotización que no existan, ni los cambios de estado, la conversión, la eliminación, la edición y el registro de pagos; sin Safari, Firefox, lector de pantalla ni impresora real (la impresión se vio en la vista previa). [Bitácora](../../_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-08-produccion.md).

### 3.43 Despliegue de la 15-09 (`v15.9-formularios`): formularios, confirmaciones y páginas de error

Cambian de diseño los formularios (pedido, cotización, convertir, reabrir, pago, cliente, producto y «Restaurar BD»), las cinco confirmaciones de eliminar, el aviso emergente y las páginas 404 y 500. Lo que se guarda, los cálculos, los permisos y las consultas son los de antes. Van juntas las tres etapas. **Sin migraciones y sin dependencias nuevas:** entre `v15.8-listados-detalles` (`71b4241`) y `1fdbc70` no cambian `requirements.txt`, `pedidos/migrations/`, los modelos, las rutas ni `PedidosApp/` [verificado con `git diff`]. **Con `collectstatic`** (cambian `index.css`, `index.js` y `tailwind.css`) y con el respaldo de rutina. Entran los commits `504e9a8` (solo documentos), `fd54eeb` (etapa A), `bce88c0` (etapa B) y `1fdbc70` (etapa C), más el de esta preparación. Detalle en la [iteración 15-09](../../_planificacion/10_epicas/epica-15-diseno-visual/iteracion-15-09-formularios-y-confirmaciones.md) y sus bitácoras ([A](../../_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-09-a.md), [B](../../_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-09-b.md) y [C](../../_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-09-c.md)). **Etiqueta** `v15.9-formularios`; retroceso: `v15.8-listados-detalles`.

El desarrollador probó en su réplica las confirmaciones de eliminar, Editar cliente, Editar producto y un pedido solo con teclado, y todo estuvo bien [dicho, 2026-12-29].

> **Aviso: sí, hay que avisar a quienes operan el sistema.** Cambian las pantallas donde ingresan los datos.
>
> Antes: «Voy a actualizar el sistema ahora. No lo usen hasta que les avise; serán unos minutos. Si tienen algo a medio escribir, guárdenlo antes.»
>
> Después: «Listo. Recarguen la página. Las pantallas para crear y editar pedidos, cotizaciones, pagos, clientes y productos, y las de eliminar, se ven distintas pero se usan igual. “Cancelar” queda abajo. Los botones de eliminar dicen qué eliminan. Si algo se ve raro o un número no cuadra, avísenme.»

**Estado: desplegado y verificado el 2026-12-29, sin retroceso (apartado G).** Texto anterior: preparado, sin desplegar.

#### A. Antes (en tu PC)

1. `main` limpio y sincronizado, con los documentos de esta preparación ya en `main`, y el contenedor MySQL encendido:

   **[PC · PowerShell 7]**

   ```powershell
   docker compose up -d
   git fetch origin
   git status --short --branch
   ```

   Esperado: solo la línea `## main...origin/main`.
2. Estilos, pruebas y revisiones:

   ```powershell
   python scripts/compilar_css.py
   python manage.py test pedidos
   python manage.py check
   python manage.py makemigrations --check --dry-run
   git status --short
   ```

   Esperado: huella `e79d0014d631` (81.296 bytes); 1.602 pruebas `OK` (2 omitidas), `check` sin problemas, `No changes detected` y `git status --short` vacío. La suite tarda unos 26 minutos. **Si no queda `OK`, no etiquetes.**
3. `check --deploy` con la configuración de producción: solo `W005` y `W021`.

   ```powershell
   $env:DEBUG = "False"; $env:SEGURIDAD_PRODUCCION = "True"
   $env:SECRET_KEY = python -c "import secrets; print(secrets.token_urlsafe(60))"
   python manage.py check --deploy
   Remove-Item Env:DEBUG, Env:SEGURIDAD_PRODUCCION, Env:SECRET_KEY
   ```

4. Qué entra en el despliegue:

   ```powershell
   git diff --stat v15.8-listados-detalles HEAD -- requirements.txt pedidos/migrations pedidos/models pedidos/urls.py PedidosApp
   git diff --stat 1fdbc70 HEAD -- . ":(exclude)_planificacion" ":(exclude)docs"
   git diff --name-status v15.8-listados-detalles HEAD -- pedidos/views pedidos/selectors pedidos/services pedidos/templatetags pedidos/forms.py pedidos/base_datos.py pedidos/templates templates static
   ```

   Esperado: los dos primeros, vacíos; el tercero, 25 archivos, todos `M`:

   | Carpeta | Archivos |
   | :------ | :------- |
   | `pedidos/` (3) | `forms.py`, `templatetags/componentes.py`, `views/errores.py` |
   | `pedidos/templates/pedidos/` (13) | `base_de_datos/restaurar_bd.html`, `clientes/cliente_confirm_delete.html`, `clientes/cliente_form.html`, `cotizaciones/cotizacion_confirm_delete.html`, `cotizaciones/cotizacion_convertir.html`, `cotizaciones/cotizacion_form.html`, `pagos/pago_confirm_delete.html`, `pagos/pago_form.html`, `pedidos/pedido_confirm_delete.html`, `pedidos/pedido_duplicar.html`, `pedidos/pedido_form.html`, `productos/producto_confirm_delete.html`, `productos/producto_form.html` |
   | `templates/` (6) | `404.html`, `500.html`, `base.html`, `partials/_campo_formulario.html`, `partials/_confirmacion_post.html`, `partials/_nav.html` |
   | `static/` (3) | `css/index.css`, `css/tailwind.css`, `js/index.js` |

5. **El día del despliegue**, la etiqueta anotada (sección 1). Lo único que se edita es la fecha:

   ```powershell
   $fecha = "AAAA-MM-DD"
   git status --short
   if ($fecha -match '^\d{4}-\d{2}-\d{2}$') { git tag -a v15.9-formularios -m "Iteración 15-09 · desplegada el $fecha" } else { "FALTA LA FECHA: no se creó la etiqueta" }
   git push origin v15.9-formularios
   git tag -n v15.9-formularios
   ```

6. Verificación de la etiqueta:

   ```powershell
   git ls-remote --tags origin v15.9-formularios
   git rev-parse "v15.9-formularios^{commit}"
   git rev-parse HEAD
   ```

   Esperado: una línea en `ls-remote` y el mismo hash en los dos `rev-parse`.

#### Entre el checkout y el Reload

**En este despliegue una pantalla puede dar error 500 en ese intervalo.** El proceso en marcha conserva el código anterior y, en memoria, las plantillas que ya dibujó. Los formularios nuevos incluyen `_campo_formulario.html`, que ninguna pantalla de producción usaba y que pide el filtro `id_del_error`, agregado en la 15-09 a `componentes.py`. Si el proceso lee del disco un formulario nuevo, no conoce ese filtro y la plantilla no se puede dibujar [derivado de leer el código; no se probó].

| Pantallas | Qué podría pasar |
| :-------- | :--------------- |
| Nuevo y editar de **pedido, cotización, cliente y producto**; **ingresar y editar pago** | **Error 500**, si el proceso no la había dibujado desde su último arranque |
| Confirmaciones de eliminar, «Convertir», «Reabrir», «Restaurar BD» y la 404 | Diseño nuevo con los estilos anteriores: partes sin estilo. No se espera error |
| Las demás | Se ven como antes |

**No abras ni recargues esas pantallas entre el checkout y el Reload**, pide que nadie use el sistema en esos minutos y pega el paso 5 entero, seguido del Reload. Todo se arregla con el Reload. Un error de este intervalo deja en `server.log` una línea `nivel=ERROR` con `TemplateSyntaxError` y la hora de esos minutos.

#### B. Orden del despliegue (día 0, sin guardar, convertir, reabrir, eliminar ni restaurar nada)

La consola de PythonAnywhere marca **UTC**: anota las horas en hora de Chile. **Sin `pip` y sin `migrate`.** Hazlo con poco uso, el mismo día de Chile y sin cruzar la medianoche. Si la web app está cerca de vencer (2027-01-15 [dicho]), renuévala antes.

1. **Línea base**, antes de tocar nada:

   **[PA · Bash]**

   ```bash
   PROYECTO="$HOME/ManzagraficaPedidosApp"
   VENV="$PROYECTO/venv"
   L="/var/log/$USER.pythonanywhere.com.server.log"
   cd "$PROYECTO"
   source "$VENV/bin/activate"
   test -f "$L" && echo "REGISTRO OK"
   git status --short
   git describe --tags
   TZ=America/Santiago date "+%F %T"
   grep -c "nivel=ERROR" "$L"
   grep -c "Missing staticfiles" "$L"
   grep -c "No se pudo leer el ícono" "$L"
   ```

   Esperado: `REGISTRO OK`, `git status --short` vacío y `v15.8-listados-detalles`. Anota los tres conteos.
2. **ALTO. Respaldo verificado, antes de tocar el código.** Sin este paso completo no hay despliegue. Entra **directo** a `/base_datos/respaldar_bd/` (no por el panel), genera y descarga (`respaldo.md`, sección 2). Después, en el servidor:

   ```bash
   sha256sum "$(ls -t backups/respaldo_*.sql | head -n 1)"
   ```

   y en tu PC, en la raíz del repositorio (`respaldo.md`, sección 3):

   **[PC · PowerShell 7]**

   ```powershell
   python scripts\verificar_respaldo.py "<ruta del volcado>"
   $LASTEXITCODE
   ```

   El código debe ser `0` y el SHA-256 que imprime el guion, igual al del servidor. **Anota el nombre del archivo, el código y el SHA-256. Si falta alguno o no coincide, detente aquí.**
3. **Cifras «antes», con el código anterior.** Guárdalas para ti: **no pegues en la conversación capturas, montos, nombres ni números de pedido.**
   1. Un pedido con pagos y saldo: en la ficha, total, saldo y cantidad de ítems; abre «Editar», anota el total que muestra y **sal sin guardar**. Si la ficha y «Editar» ya difieren, es el descuadre conocido: después deben diferir igual.
   2. Una cotización sin aceptar: el total en la ficha y el de «Editar» (**sin guardar**).
   3. `/pedidos/estadisticas/`: pedidos del mes. `/pagos/estadisticas/`: ingresos del mes.
   4. Deja elegidos también: un pedido terminado (para «Reabrir»), un pago, **un cliente con pedidos** y **un producto ya usado** (así, si se pulsa eliminar por error, el sistema lo rechaza).
4. **Puerta antes del checkout.** Este comando solo mira si hay un archivo de respaldo de la última hora:

   **[PA · Bash]**

   ```bash
   find backups -maxdepth 1 -name 'respaldo_*.sql' -mmin -60 | grep -q . && echo "HAY RESPALDO DE LA ULTIMA HORA" || echo "SIN RESPALDO RECIENTE: NO SIGAS"
   ```

   Sigue **solo** si responde que hay respaldo **y** tienes anotados el código `0` y el SHA-256 del paso 2.
5. **Seguidos y sin pausa** (anota la hora). Nunca `git pull` ni `git checkout main` (3.2). El bloque se detiene en el primer comando que falle:

   ```bash
   git fetch origin --tags && git checkout v15.9-formularios && git describe --tags && python manage.py collectstatic --noinput && python manage.py check
   ```

   Esperado: `v15.9-formularios`; `3 static files copied …, 268 unmodified, N post-processed` [derivado], sin `Traceback`, y `check` sin problemas. Si `collectstatic` o `check` fallan, **no recargues:** retrocede (apartado C).
6. **Un solo Reload** (3.6). Anota la hora.
7. **`Ctrl+F5`** en el computador; en el celular, recarga la página. Mira de inmediato que las cifras del mes sean las del paso 3 (P4).
8. **Aviso** «Listo» a quienes operan el sistema.
9. **Comprobaciones** (apartado D), con la consola del navegador abierta (F12) en el computador.
10. **`server.log`** (apartado E), solo cuando hayas terminado las comprobaciones.

#### C. Retroceso

Si una pantalla da error o no se puede usar; un formulario no deja guardar; un total o un saldo difiere del de antes sin explicación (el descuadre conocido no es motivo); o falta el botón de una confirmación. A `v15.8-listados-detalles`:

1. Pide que nadie use el sistema.
2. En una consola con las variables del paso 1 de B:

   **[PA · Bash]**

   ```bash
   git status --short
   git checkout v15.8-listados-detalles && git describe --tags && python manage.py collectstatic --noinput && python manage.py check
   ```

   Esperado: `git status --short` vacío, `v15.8-listados-detalles`, 3 archivos copiados y `check` sin problemas.
3. **Un** Reload y `Ctrl+F5` en cada equipo.
4. Comprueba que abren «Nuevo pedido» y la ficha de un pedido, **sin guardar**.
5. `grep -c "nivel=ERROR" "$L"` no debe seguir subiendo.
6. Avisa que el sistema volvió a como estaba.

No hay datos que deshacer: lo guardado con las pantallas nuevas tiene el mismo formato. Entre el checkout y el Reload del retroceso no se espera error 500, porque las plantillas anteriores no piden nada que el código nuevo no tenga; puede verse parte del diseño sin estilos [derivado].

#### D. Comprobaciones

**Reglas, antes de empezar:**

- **No guardes nada.** No pulses «Guardar», «Crear», «Registrar», «Convertir», «Sí, Reabrir», «Eliminar …» (dentro de una confirmación) ni «Restaurar».
- **No uses las altas rápidas** (cliente o producto nuevo dentro de un formulario): su «Guardar» escribe al instante.
- **No pulses Enter** en ningún campo: puede enviar el formulario.
- ⚠ **En «Editar pedido» y «Editar cotización» no pulses Guardar:** el descuadre de montos (cantidades guardadas con 2 decimales) podría cambiar un total real sin aviso.
- **No abras el panel.** Para entrar, usa `/accounts/login/?next=/pedidos/lista/`. En la 404 y en «Restaurar BD», mira el enlace al panel sin pulsarlo.
- Sal de cada pantalla con «Cancelar» o con el menú.
- Sin nombres, números de pedido, montos ni claves en lo que pegues; no hacen falta capturas.

**Evidencia del servidor:**

| # | Comprobación | Resultado esperado | Qué pegar |
| :- | :----------- | :----------------- | :-------- |
| P1 | Línea base (B, paso 1) | Sin cambios locales, `v15.8-listados-detalles` | Salida, hora de Chile y los tres conteos |
| P2 | Respaldo (B, pasos 2 y 4) | Código `0`, el mismo SHA-256 y hecho antes del checkout | Nombre del archivo, código y SHA-256 |
| P3 | Checkout, `collectstatic`, `check` y Reload | Lo del paso 5 y un solo Reload | Salida, hora del checkout y del Reload |
| P4 | Cifras del mes, antes y después | Las mismas del paso 3 | Iguales: sí o no |

**Pantallas** (marca computador y celular por separado):

| # | Pantalla | Qué hacer y qué debe verse | PC | Celular |
| :- | :------- | :------------------------- | :- | :------ |
| P5 | **Nuevo pedido** | Antes de elegir cliente, los pasos dicen «Completa el paso anterior». Elige un cliente existente y agrega un ítem: el total cambia y el precio se ve completo. Con un producto por unidad, pon 1.5 y pulsa «Agregar»: sale el aviso con el nombre del producto y «Entendido». En el editor, una lista muestra sus viñetas. «Cancelar» está abajo. **Sal sin guardar** | ☐ | ☐ |
| P6 | **Editar pedido** (el del paso 3) | Dice «Modifica los datos del pedido y guarda los cambios.»; salen sus ítems y pagos, y el total es el que anotaste de «Editar». **No guardes** | ☐ | ☐ |
| P7 | **Nueva cotización** | Pasos, ítems y total como en el pedido. **Sal sin guardar** | ☐ | ☐ |
| P8 | **Editar cotización** (la del paso 3) | Sus ítems y el total que anotaste. **No guardes** | ☐ | ☐ |
| P9 | **Convertir** (desde la ficha de esa cotización) | Abre con el total de la cotización, la fecha de entrega y el abono. **No conviertas** | ☐ | ☐ |
| P10 | **Reabrir** (desde la ficha del pedido terminado) | Pide la fecha de entrega. **No pulses «Sí, Reabrir»** | ☐ | ☐ |
| P11 | **Ingresar pago** (`/pagos/ingresar/` y desde la ficha del pedido con saldo) | Abre, y desde el pedido muestra su saldo. **No registres** | ☐ | ☐ |
| P12 | **Editar pago** | Sale con su monto y su método. **No guardes** | ☐ | ☐ |
| P13 | **Cliente**, nuevo y editar | Dice «Teléfono» con tilde; los obligatorios dicen «(obligatorio)»; editar trae los datos. **No guardes** | ☐ | ☐ |
| P14 | **Producto**, nuevo y editar | Dice «Descripción» con tilde; al escribir el neto en «nuevo», aparece el precio con IVA. **No guardes** | ☐ | ☐ |
| P15 | **Restaurar BD** (superusuario) | Dice «Procede con extrema precaución.» y tiene «Cancelar». **No elijas archivo ni restaures** | ☐ | ☐ |
| P16 | **Confirmación de pedido** (el que tiene pagos) | Dice cuántos pagos se borrarían, pide escribir la palabra y el botón dice «Eliminar pedido». **No escribas nada; pulsa «Cancelar»** | ☐ | ☐ |
| P17 | **Confirmaciones de cotización y de pago** | Dicen qué se elimina; botones «Eliminar cotización» y «Eliminar pago». ⚠ Estas dos **no tienen segunda barrera:** pulsa solo «Cancelar» (en el celular está arriba del botón rojo) | ☐ | ☐ |
| P18 | **Confirmaciones de cliente y de producto** (los elegidos, con historial) | Botones «Eliminar cliente» y «Eliminar producto»; la nota del producto dice que no se puede deshacer. **Pulsa «Cancelar»** | ☐ | ☐ |
| P19 | **404** (`/no-existe/`) | «404 ERROR», con estilos, y el botón «Volver al Panel de Control» (no lo pulses) | ☐ | ☐ |
| P20 | **Claro y oscuro** | P5, una confirmación y la 404 se leen en los dos modos, sin desplazar la página hacia los lados | ☐ | ☐ |
| P21 | **Usuario común** | «Nuevo pedido» abre, sin la casilla «Editar el precio»; una confirmación abre y se cancela | ☐ | ☐ |
| P22 | Consola del navegador durante P5 a P21 | Sin errores ni bloqueos de la política de contenido; en P19, solo el aviso del 404 | ☐ | — |

**No se provoca en producción:** un error 500, un rechazo de «Eliminar», un error de validación, ni ningún guardado.

**No es una falla:** algunos montos salen con espacio («$21 420»); en «Convertir», con abono 0, el método de pago se ve atenuado; bajo 768 px el Tab llega primero a «Cancelar»; el total guardado puede no coincidir con la suma de los ítems (descuadre conocido). Todo está anotado en el registro.

#### E. `server.log`, solo después de las comprobaciones

**[PA · Bash]**

```bash
grep "Starting uWSGI" "$L" | tail -n 2 | cut -c1-19
grep "aplicacion_lista" "$L" | tail -n 1 | grep -o "segundos=[0-9.]*"
grep -c "nivel=ERROR" "$L"
grep -c "Missing staticfiles" "$L"
grep -c "No se pudo leer el ícono" "$L"
```

**P23:** un solo `Starting uWSGI` nuevo y los tres conteos iguales a los de P1. Pega la salida de los cinco comandos. Si `nivel=ERROR` subió, mira la hora de las líneas nuevas: `grep "nivel=ERROR" "$L" | tail -n 3 | cut -c1-200` (no las pegues sin revisar que no traigan datos).

#### F. Qué queda sin comprobar y el primer pedido real

**Sin comprobar en producción:** guardar cualquier formulario (crear o editar), convertir, reabrir, registrar un pago, eliminar y restaurar; los errores de validación junto a su campo, incluido el de «Detalles» en la cotización; las altas rápidas; el rechazo al eliminar un producto usado; la página 500; Safari, Firefox y lector de pantalla. Los cubren las pruebas y la revisión en la réplica, salvo Safari, Firefox y lector de pantalla.

**Primer pedido real después del despliegue** (solo mirando):

1. Pide a quien lo ingrese que te avise, y pregúntale si el total que vio al guardar es el que quería.
2. Abre su **ficha** (no «Editar»): el total contra la suma de los subtotales, y el saldo igual a total menos pagado. Una diferencia por cantidades con 3 decimales, o de hasta $1 por medias unidades, es el descuadre conocido y no es motivo de retroceso.
3. En el servidor, los últimos envíos de formularios y los errores:

   **[PA · Bash]**

   ```bash
   L="/var/log/$USER.pythonanywhere.com.server.log"
   A="/var/log/$USER.pythonanywhere.com.access.log"
   grep -c "nivel=ERROR" "$L"
   grep -E '"POST /(pedidos/nuevo|pedido/editar|cotizaciones/|pagos/(ingresar|editar)|clientes/(nuevo|editar)|productos/(nuevo|editar))' "$A" | tail -n 10 | awk '{print $4, $7, $9}' | sed -E 's#/[0-9]+/#/N/#g'
   ```

   La hora de `access.log` es UTC. Al final de cada línea: `302`, se guardó; `200`, el formulario volvió con un error para corregir (si se repite, pregunta qué mensaje vio); `500`, falló: apartado C. Si las columnas no calzan con esto, avisa [derivado del formato habitual del registro].

#### G. Resultado del día 0

**Desplegado el 2026-12-29, sin retroceso** (hora de Chile). Antes de etiquetar: suite de 1.602 `OK` (2 omitidas), huella `e79d0014d631` y `check --deploy` solo con `W005` y `W021`; etiqueta sobre `59eab9a`.

- Línea base 20:18:19, en `v15.8-listados-detalles`. Respaldo `respaldo_29-12-2026_20-18-28.sql`, código 0, SHA-256 `e392d0e5c74c…`, igual en el servidor y en el PC, y puerta a las 23:19 UTC.
- Checkout a las 23:19 UTC; `collectstatic` 3 / 268 / 112; `check` sin problemas; un arranque nuevo a las 20:19:58 (`aplicacion_lista` 0,50 s).
- P4 y P5 a P22 sin errores [dicho]. `server.log` a las 20:26:58: `nivel=ERROR` 1, `Missing staticfiles` 0 e íconos 0, iguales a la línea base.
- **Desviación:** el SHA-256 del servidor se leyó a las 20:26:58, después del checkout; el paso 2 pide compararlo antes. La verificación en el PC sí fue antes [dicho].

Detalle en la [bitácora de producción](../../_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-09-produccion.md).

### 3.44 Despliegue de la 15-10 (`v15.10-cierre-visual`): cierre visual de la Épica 15

Corrige el contraste de «Convertir» y «Crear pedido» con abono 0, cambia el orden de los botones en el celular, ajusta etiquetas y títulos, y retira clases y código sin uso. **Sin migraciones y sin dependencias nuevas:** entre `v15.9-formularios` (`59eab9a`) y `197acb3` no cambian `requirements.txt`, `package.json`, `pnpm-lock.yaml`, `pedidos/migrations/`, los modelos, las vistas, los formularios, las rutas ni `PedidosApp/` [verificado con `git diff`]. **No cambia código Python de la aplicación:** solo plantillas, estáticos, pruebas y documentos. **Con `collectstatic`** (`index.css`, `index.js` y `tailwind.css`) y con el respaldo de rutina. Entran los commits `415770a`, `8d8e513` y `b63246b` (documentos), `655b762` (etapa B), `9c75ebc` (etapa C), `197acb3` (`DESIGN.md`) y el de esta preparación. Detalle en la [iteración 15-10](../../_planificacion/10_epicas/epica-15-diseno-visual/iteracion-15-10-revision-final.md) y sus bitácoras ([B](../../_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-10-b.md) y [C](../../_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-10-c.md)). **Etiqueta** `v15.10-cierre-visual`; retroceso: `v15.9-formularios`.

El desarrollador probó todo en su réplica, incluido el celular [dicho, 2026-12-30]; el detalle y lo que quedó sin probar está en la sección 9 de la bitácora C.

> **Aviso: sí, hay que avisar a quienes operan el sistema.** En el celular cambia de lugar el botón que guarda.
>
> Antes: «Voy a actualizar el sistema ahora. No lo usen hasta que les avise; serán unos minutos. Si tienen algo a medio escribir, guárdenlo antes.»
>
> Después: «Listo. Recarguen la página. Ojo en el celular: en los formularios, “Cancelar” ahora queda arriba y el botón que guarda o confirma, **abajo**, donde antes estaba “Cancelar”. Miren antes de tocar. En el panel del celular, “Trabajo Semanal” queda debajo de “Estadísticas de Pagos”. Si algo se ve raro o un número no cuadra, avísenme.»

**Estado: desplegado y verificado el 2026-12-30, sin retroceso (apartado G).** Texto anterior: preparado, sin desplegar.

#### Qué cambia desde `v15.9-formularios`

Fuera de `_planificacion/` y `docs/` son 37 archivos [`git diff --name-status`]. El servidor usa 25: 22 plantillas y 3 estáticos.

| Archivo | Qué cambia |
| :------ | :--------- |
| `templates/base.html` | Fondo y línea del pie con los tokens vigentes; título del aviso emergente en la letra de los títulos y «Entendido» en amarillo |
| `templates/registration/login.html` | La pestaña dice «Iniciar sesión»; en ventanas altas la imagen se ve entera, sobre franjas amarillas |
| `pedidos/templates/pedidos/base_de_datos/respaldar_bd.html` | Los cuatro contadores usan las tarjetas de las estadísticas |
| `pedidos/templates/pedidos/base_de_datos/restaurar_bd.html` | En el celular, «Cancelar» arriba; sin animación |
| `pedidos/templates/pedidos/clientes/cliente_confirm_delete.html` | Título |
| `pedidos/templates/pedidos/clientes/cliente_form.html` | Orden de botones en el celular |
| `pedidos/templates/pedidos/cotizaciones/cotizacion_confirm_delete.html` | Título «¿Eliminar cotización?» |
| `pedidos/templates/pedidos/cotizaciones/cotizacion_convertir.html` | El método de pago se lee con abono 0; orden de botones; título «Convertir en pedido» |
| `pedidos/templates/pedidos/cotizaciones/cotizacion_form.html` | Orden de botones; casilla «Editar el precio» de 24 px; «Guardar» del alta rápida sin verde |
| `pedidos/templates/pedidos/estadisticas/estadisticas_pagos.html` | «% Pagados»; sin animación |
| `pedidos/templates/pedidos/estadisticas/estadisticas_pedidos.html` | Sin animaciones |
| `pedidos/templates/pedidos/pagos/pago_confirm_delete.html` | Título |
| `pedidos/templates/pedidos/pagos/pago_detail.html` | «Pagado» y «Saldo pendiente» |
| `pedidos/templates/pedidos/pagos/pago_form.html` | Orden de botones en el celular |
| `pedidos/templates/pedidos/panel/dashboard.html` | En el celular, «Trabajo Semanal» abajo |
| `pedidos/templates/pedidos/pedidos/pedido_confirm_delete.html` | Título «¿Eliminar pedido #…?» |
| `pedidos/templates/pedidos/pedidos/pedido_detail.html` | Se quita una ventana de confirmación que no se usaba |
| `pedidos/templates/pedidos/pedidos/pedido_duplicar.html` | Título y orden de botones |
| `pedidos/templates/pedidos/pedidos/pedido_form.html` | El método de pago se lee con abono 0; «Saldo pendiente» con su color; orden de botones; casilla de 24 px; «Guardar» del alta rápida sin verde |
| `pedidos/templates/pedidos/productos/producto_confirm_delete.html` | Título y «Acción denegada» |
| `pedidos/templates/pedidos/productos/producto_detail.html` | La pestaña termina en «- Manza Gráfica»; «Zona de riesgo» |
| `pedidos/templates/pedidos/productos/producto_form.html` | Orden de botones en el celular |
| `static/js/index.js` | En el celular la papelera de cada ítem va bajo su total; «Quitar ítem 1, 2…»; el método de pago no se atenúa; el alta rápida de producto avisa con la ventana de la aplicación; se quita el código de la ventana sin uso |
| `static/css/index.css` | Cruz del selector de 24 px; se quitan reglas sin uso, incluidas algunas de impresión |
| `static/css/tailwind.css` | Compilado de nuevo (79.985 bytes) |
| `tailwind.config.js`, `frontend/entrada.css` | Se quitan los cuatro tokens antiguos y se corrige un comentario; no se usan en el servidor |
| `DESIGN.md` | Documento |
| `pedidos/tests/` (9 archivos) | `test_cierre_visual.py`, nuevo, y ocho ajustados; no se ejecutan en el servidor |

#### A. Fase A: en tu PC

1. `main` limpio y sincronizado, con los documentos de esta preparación ya en `main`, y el contenedor MySQL encendido:

   **[PC · PowerShell 7]**

   ```powershell
   docker compose up -d
   git fetch origin
   git status --short --branch
   ```

   Esperado: solo la línea `## main...origin/main`.
2. Estilos, pruebas y revisiones:

   ```powershell
   python scripts/compilar_css.py
   python manage.py test pedidos
   python manage.py check
   python manage.py makemigrations --check --dry-run
   git status --short
   ```

   Esperado: `79985 bytes, huella f789b2ae2b44`; 1.622 pruebas `OK` (2 omitidas), `check` sin problemas, `No changes detected` y `git status --short` vacío. La suite tarda unos 35 minutos. **Si la huella es otra, `tailwind.css` cambió o la suite no queda `OK`, no etiquetes.**
3. `check --deploy` con la configuración de producción: solo `W005` y `W021`.

   ```powershell
   $env:DEBUG = "False"; $env:SEGURIDAD_PRODUCCION = "True"
   $env:SECRET_KEY = python -c "import secrets; print(secrets.token_urlsafe(60))"
   python manage.py check --deploy
   Remove-Item Env:DEBUG, Env:SEGURIDAD_PRODUCCION, Env:SECRET_KEY
   ```

4. Qué entra en el despliegue:

   ```powershell
   git diff --stat v15.9-formularios HEAD -- requirements.txt package.json pnpm-lock.yaml pedidos/migrations pedidos/models pedidos/views pedidos/urls.py pedidos/forms.py PedidosApp
   git diff --stat 655b762 HEAD -- pedidos templates static tailwind.config.js frontend
   git diff --name-status v15.9-formularios HEAD -- pedidos/templates templates static
   ```

   Esperado: los dos primeros, vacíos; el tercero, los 25 archivos de la tabla, todos `M`.
5. **El día del despliegue**, la etiqueta anotada (sección 1). Lo único que se edita es la fecha:

   ```powershell
   $fecha = "AAAA-MM-DD"
   git status --short
   if ($fecha -match '^\d{4}-\d{2}-\d{2}$') { git tag -a v15.10-cierre-visual -m "Iteración 15-10 · desplegada el $fecha" } else { "FALTA LA FECHA: no se creó la etiqueta" }
   git push origin v15.10-cierre-visual
   git tag -n v15.10-cierre-visual
   ```

6. Verificación de la etiqueta contra `HEAD`:

   ```powershell
   git ls-remote --tags origin v15.10-cierre-visual
   git rev-parse "v15.10-cierre-visual^{commit}"
   git rev-parse HEAD
   ```

   Esperado: una línea en `ls-remote` y el mismo hash en los dos `rev-parse`.

#### Entre el checkout y el Reload

**No se espera un error 500** [derivado de leer los cambios; no se probó]: no cambia el código Python, no hay plantillas, parciales ni filtros nuevos, y los tres estáticos ya existían. Lo que sí puede pasar es una mezcla: el proceso en marcha conserva en memoria las plantillas que ya dibujó y los nombres de los estáticos anteriores. Una pantalla que lea del disco en ese rato muestra el HTML nuevo con los estilos y el script anteriores; por ejemplo, el método de pago todavía atenuado con abono 0 o la imagen del acceso recortada como antes. Todo se arregla con el Reload.

| Qué puede fallar | Qué hacer |
| :--------------- | :-------- |
| `git checkout` se niega por cambios locales | No sigas. No uses `-f` ni `git pull`: revisa `git status --short` |
| `collectstatic` falla (por ejemplo, sin espacio en disco) | **No recargues.** Retrocede (apartado C) |
| `check` falla | **No recargues.** Retrocede |
| Se corta la consola a medias | Vuelve a entrar, define las variables y revisa `git describe --tags` antes de repetir el paso 4 |

Pide que nadie use el sistema en esos minutos y pega el paso 4 entero, seguido del Reload.

#### B. Fase B: en PythonAnywhere (sin guardar, convertir, reabrir, eliminar ni restaurar nada)

La consola marca **UTC**: anota las horas en hora de Chile. **Sin `pip` y sin `migrate`.** Hazlo con poco uso, el mismo día de Chile y sin cruzar la medianoche. Si la web app está cerca de vencer (2027-01-15 [dicho]), renuévala antes.

1. **Línea base**, antes de tocar nada. Reemplaza `<usuario>` por el tuyo en las dos líneas en que aparece:

   **[PA · Bash]**

   ```bash
   PROYECTO="/home/<usuario>/ManzagraficaPedidosApp"
   L="/var/log/<usuario>.pythonanywhere.com.server.log"
   VENV="$PROYECTO/venv"
   cd "$PROYECTO"
   source "$VENV/bin/activate"
   test -f "$L" && echo "REGISTRO OK"
   git status --short
   git describe --tags
   TZ=America/Santiago date "+%F %T"
   grep -c "nivel=ERROR" "$L"
   grep -c "Missing staticfiles" "$L"
   grep -c "No se pudo leer el ícono" "$L"
   ```

   Esperado: `REGISTRO OK`, `git status --short` vacío y `v15.9-formularios`. Anota los tres conteos.
2. **Cifras «antes», con el código anterior.** Entra por `/accounts/login/?next=/pedidos/lista/`, sin pasar por el panel. Guárdalas para ti: **no pegues en ninguna conversación capturas, montos, nombres ni números de pedido.**
   1. `/base_datos/respaldar_bd/` (superusuario): los cuatro contadores.
   2. `/pedidos/estadisticas/`: pedidos del mes. `/pagos/estadisticas/`: ingresos del mes.
   3. Un pedido con pagos y saldo: total, saldo y cantidad de ítems en la ficha; abre «Editar», anota su total y **sal sin guardar**.
   4. Un pago: lo que dice su detalle sobre el saldo.
   5. Deja elegidos: una cotización sin aceptar, un pedido terminado (para «Reabrir»), un cliente con pedidos y un producto ya usado.
3. **ALTO. Respaldo descargado y verificado, antes de tocar el código.** Sin este paso completo no hay despliegue. En `/base_datos/respaldar_bd/`, genera y descarga (`respaldo.md`, sección 2). Después, **en tu PC**, en la raíz del repositorio (`respaldo.md`, sección 3):

   **[PC · PowerShell 7]**

   ```powershell
   $ruta = "<ruta del volcado descargado>"
   python scripts\verificar_respaldo.py $ruta
   "CODIGO=$LASTEXITCODE"
   (Get-FileHash -Algorithm SHA256 $ruta).Hash.ToLower()
   ```

   El código debe ser `0`. **Puerta, en el servidor:** pega el código y el SHA-256 de tu PC en las dos primeras líneas y ejecuta el bloque entero. Compara los dos SHA-256 y solo mira respaldos de la última hora:

   **[PA · Bash]**

   ```bash
   CODIGO_PC="PEGA_EL_CODIGO"
   SHA_PC="PEGA_EL_SHA256_DEL_PC"
   ULTIMO=$(find backups -maxdepth 1 -name 'respaldo_*.sql' -mmin -60 -printf '%T@ %p\n' | sort -n | tail -n 1 | cut -d' ' -f2-)
   SHA_PA=$([ -n "$ULTIMO" ] && sha256sum "$ULTIMO" | cut -d' ' -f1)
   echo "archivo:  $ULTIMO"
   echo "servidor: $SHA_PA"
   echo "PC:       $SHA_PC"
   if [ "$CODIGO_PC" = "0" ] && [ -n "$SHA_PA" ] && [ "${SHA_PC,,}" = "$SHA_PA" ]; then echo "PUERTA ABIERTA: sigue con el paso 4"; else echo "PUERTA CERRADA: NO SIGAS"; fi
   ```

   Sigue **solo** con «PUERTA ABIERTA». Anota el nombre del archivo y el SHA-256.
4. **Seguidos y sin pausa** (anota la hora). Nunca `git pull` ni `git checkout main` (3.2). El bloque se detiene en el primer comando que falle:

   **[PA · Bash]**

   ```bash
   git fetch origin --tags && git checkout v15.10-cierre-visual && git describe --tags && python manage.py collectstatic --noinput && python manage.py check
   ```

   Esperado: `v15.10-cierre-visual`; `3 static files copied …, 268 unmodified, N post-processed` [derivado], sin `Traceback`, y `check` sin problemas. Si algo falla, **no recargues** (apartado C).
5. **Un solo Reload** (3.6). Anota la hora.
6. **`Ctrl+F5`** en el computador; en el celular, recarga la página. Mira de inmediato que las cifras del mes sean las del paso 2 (P4).
7. **Aviso** «Listo» a quienes operan el sistema.
8. **Comprobaciones** (apartado D), con la consola del navegador abierta (F12) en el computador.
9. **`server.log`** (apartado E), solo cuando hayas terminado las comprobaciones.

#### C. Retroceso

Si una pantalla da error o no se puede usar; un formulario no deja guardar; un total o un saldo difiere del de antes sin explicación (el descuadre conocido no es motivo); falta un botón; o la pantalla sigue sin estilos después de `Ctrl+F5`. A `v15.9-formularios`:

1. Pide que nadie use el sistema.
2. En una consola con las variables del paso 1 de B:

   **[PA · Bash]**

   ```bash
   git status --short
   git checkout v15.9-formularios && git describe --tags && python manage.py collectstatic --noinput && python manage.py check
   ```

   Esperado: `git status --short` vacío, `v15.9-formularios`, 3 archivos copiados y `check` sin problemas.
3. **Un** Reload y `Ctrl+F5` en cada equipo; en los celulares, recargar.
4. Comprueba que abren «Nuevo pedido» y la ficha de un pedido, **sin guardar**.
5. `grep -c "nivel=ERROR" "$L"` no debe seguir subiendo.
6. Avisa que el sistema volvió a como estaba y que en el celular el botón que guarda está otra vez arriba.

No hay datos que deshacer: esta versión no cambia lo que se guarda.

#### D. Comprobaciones

**Reglas, antes de empezar:**

- **No guardes ni borres nada.** No pulses «Guardar», «Crear», «Registrar», «Confirmar» (en «Convertir»), «Sí, Reabrir», «Eliminar …» (dentro de una confirmación) ni «Iniciar Restauración».
- **No uses las altas rápidas** (cliente o producto nuevo dentro de un formulario): su «Guardar» escribe al instante.
- **No pulses Enter ni la barra espaciadora** sobre un formulario: pueden enviarlo.
- ⚠ **En «Editar pedido» y «Editar cotización» no pulses Guardar:** el descuadre de montos podría cambiar un total real sin aviso.
- **No abras el panel:** la primera visita del día corre la mantención, que escribe y borra eventos antiguos.
- ⚠ **En el celular el botón que antes cancelaba ahora guarda o confirma.** Para salir, «Cancelar» está arriba.
- Sin nombres, números de pedido, montos ni claves en lo que pegues; no hacen falta capturas.

**Evidencia del servidor:**

| # | Comprobación | Resultado esperado | Qué pegar |
| :- | :----------- | :----------------- | :-------- |
| P1 | Línea base (B, paso 1) | Sin cambios locales, `v15.9-formularios` | Salida, hora de Chile y los tres conteos |
| P2 | Respaldo y puerta (B, paso 3) | Código `0` y «PUERTA ABIERTA», antes del checkout | Las cuatro líneas de la puerta |
| P3 | Checkout, `collectstatic`, `check` y Reload | Lo del paso 4 y un solo Reload | Salida, hora del checkout y del Reload |
| P4 | Cifras del paso 2, antes y después | Las mismas | Iguales: sí o no |

**Pantallas** (marca computador y celular por separado):

| # | Pantalla | Qué hacer y qué debe verse | PC | Celular |
| :- | :------- | :------------------------- | :- | :------ |
| P5 | **Acceso** | Cierra la sesión y abre `/accounts/login/?next=/pedidos/lista/`. La pestaña dice «Iniciar sesión - Manza Gráfica». En el computador, con la ventana de al menos 1.024 px de ancho y bastante alta (por ejemplo, 1.100 × 900), el nombre «Manza Gráfica» se ve completo, con franjas amarillas arriba y abajo. Entra de nuevo | ☐ | ☐ |
| P6 | **Convertir**, con abono 0 (la cotización elegida) | «Método de Pago», su lista y «Se habilita al ingresar un monto.» se leen; la lista no se puede abrir. Al escribir un abono se habilita; vuelve a 0. **No pulses «Confirmar»**; sal con «Cancelar» | ☐ | ☐ |
| P7 | **Nuevo pedido** | Elige un cliente existente y agrega un ítem. Con abono 0, el método de pago se lee. Quita el ítem con la papelera (en el celular, bajo el total). **Sal sin guardar** | ☐ | ☐ |
| P8 | **Editar pedido** (el del paso 2) | Dice «Saldo pendiente» con color; el total es el que anotaste. **No guardes** | ☐ | ☐ |
| P9 | **Respaldar BD** (superusuario) | Cuatro tarjetas como las de las estadísticas, con los mismos números del paso 2. **No vuelvas a respaldar** | ☐ | ☐ |
| P10 | **Orden de botones** | En el celular, en Nuevo pedido, Editar cliente, Ingresar pago, Reabrir, Convertir y Restaurar BD: «Cancelar» arriba y el principal abajo. **Solo mira**; sal con «Cancelar» | — | ☐ |
| P11 | **Foco** | En el computador, en «Editar cliente», avanza con Tab: se ve el contorno y «Cancelar» llega antes que «Guardar Cambios». En el celular, toca un campo: se marca el borde y la pantalla no se acerca. **No guardes** | ☐ | ☐ |
| P12 | **Listados** de pedidos, clientes, cotizaciones, productos y pagos | Abren, pasan de página y no se desplazan hacia los lados. En el menú, las secciones abren y la flecha gira | ☐ | ☐ |
| P13 | **Detalles** de pedido, cotización, pago y producto | El de pago dice «Pagado» o «Saldo pendiente»; la pestaña del producto termina en «- Manza Gráfica»; no aparece ninguna ventana sola | ☐ | ☐ |
| P14 | **Impresión** | «Imprimir Orden» en un pedido e «Imprimir» en un pago: la vista previa muestra la ficha en negro sobre blanco, no una hoja vacía. Cancela | ☐ | — |
| P15 | **Confirmaciones de eliminar** (pedido, cotización, pago, cliente con pedidos, producto usado) | Título en la letra de los títulos. ⚠ **Solo «Cancelar»:** las de cotización y pago no tienen segunda barrera | ☐ | ☐ |
| P16 | **Estadísticas** de pedidos y de pagos | Abren sin animación de entrada; dice «% Pagados» | ☐ | ☐ |
| P17 | **Claro y oscuro** | P5, P6, P9, un listado y un detalle se leen en los dos modos | ☐ | ☐ |
| P18 | **Consola del navegador** durante P5 a P17 | Sin errores ni bloqueos de la política de contenido | ☐ | — |

**El panel** (su único cambio es el orden de dos botones en el celular) se mira en el primer uso normal del día siguiente al despliegue o cuando alguien lo abra: «Estadísticas de Pagos» arriba y «Trabajo Semanal» abajo.

**No se provoca en producción:** un error 500, un rechazo de «Eliminar», un error de validación ni ningún guardado.

**No es una falla:** algunos montos salen con espacio («$21 420»); quedan grises y azules sueltos en «Reabrir», «Convertir» y «Restaurar BD»; los mensajes de error de Django tratan de «usted»; el total guardado puede no coincidir con la suma de los ítems (descuadre conocido). Todo está anotado en el registro.

#### E. `server.log`, solo después de las comprobaciones

**[PA · Bash]**

```bash
grep "Starting uWSGI" "$L" | tail -n 2 | cut -c1-19
grep "aplicacion_lista" "$L" | tail -n 1 | grep -o "segundos=[0-9.]*"
grep -c "nivel=ERROR" "$L"
grep -c "Missing staticfiles" "$L"
grep -c "No se pudo leer el ícono" "$L"
```

**P19:** un solo `Starting uWSGI` nuevo y los tres conteos iguales a los de P1. Pega la salida de los cinco comandos. Si `nivel=ERROR` subió, mira la hora de las líneas nuevas: `grep "nivel=ERROR" "$L" | tail -n 3 | cut -c1-200` (no las pegues sin revisar que no traigan datos).

#### F. Qué queda sin comprobar

**En producción no se comprueba:** guardar cualquier formulario, convertir, reabrir, registrar un pago, eliminar y restaurar; las altas rápidas y su aviso nuevo; los errores de validación; la página 500; el orden del panel hasta que alguien lo abra; la impresora real; Safari, y Trabajo Semanal con el Narrador.

Para el primer pedido real, mira lo mismo que en 3.43 F.

#### G. Resultado del día 0

**Desplegado el 2026-12-30, sin retroceso** (hora de Chile). Antes de etiquetar: suite de 1.622 `OK` (2 omitidas, 1.430 s), huella `f789b2ae2b44`, sin migraciones y `check --deploy` solo con `W005` y `W021`; etiqueta sobre `f8dd1c7`.

- Línea base 19:58:16, en `v15.9-formularios`. Respaldo `respaldo_30-12-2026_19-59-53.sql`, 20 de 20 tablas, código 0, SHA-256 `1a1effa99735…`, igual en el PC y en el servidor. La puerta salió cerrada una vez (faltaban los datos del PC) y abierta a las 20:05, antes del checkout.
- Checkout entre las 20:05 y las 20:06; `collectstatic` 3 / 268 / 112; `check` limpio; un arranque nuevo a las 20:07:24 (`aplicacion_lista` 0,91 s).
- P4: cifras iguales. P5 a P18 como se esperaba [dicho]. `server.log` a las 20:19:29: `nivel=ERROR` 1, `Missing staticfiles` 0 e íconos 0, iguales a la línea base (la lectura de las 20:11 fue temprana y no vale).
- Aviso «Listo» enviado. Narrador en Trabajo Semanal, probado sin problemas; el apartado F lo daba por pendiente. No se informó si se hizo `Ctrl+F5`.

Detalle en la [bitácora de producción](../../_planificacion/99_bitacora/epica-15-diseno-visual/bitacora-15-10-produccion.md).

### 3.45 Despliegue de la 14-09 (`v14.6-edicion-sin-items`): editar un registro sin ítems

**Estado: desplegada el 2026-12-31, sin vuelta atrás** (resultado en E).

Arreglo urgente de AUD-05-040 ([iteración](../../_planificacion/10_epicas/epica-14-mantenimiento/iteracion-14-09-edicion-sin-items.md)). Sin migraciones ni dependencias. **Con `collectstatic`** (cambian `index.js` y la huella de `tailwind.css`). Retroceso: `v15.10-cierre-visual`.

**A. Antes de etiquetar** (**[PC · PowerShell 7]**, con el entorno virtual activo):

1. `python scripts\compilar_css.py`
2. `python manage.py test pedidos` en `OK`, `python manage.py check` y `python manage.py makemigrations --check --dry-run` sin cambios.
3. Commit, `git push` y etiqueta: `git tag -a v14.6-edicion-sin-items -m "14-09: editar exige al menos un ítem"`; `git push origin v14.6-edicion-sin-items`.

**B. En PythonAnywhere:**

1. Respaldo de rutina desde la web, descargado y verificado con `python scripts\verificar_respaldo.py <ruta del .sql>` (código `0`).
2. Pasos 3.1 y 3.2 con `v14.6-edicion-sin-items`. Los pasos 3.3 y 3.4 no aplican.
3. `python manage.py collectstatic --noinput`, `python manage.py check` y **un** Reload (3.6). Primero `collectstatic`, después Reload.

**C. Día 0, sin guardar nada.** Desde el Reload, lo que llegue vacío se rechaza, aunque venga de una pestaña abierta antes.

1. Abre «Editar» en un pedido sin productos. «Valor Total» tiene que mostrar el monto del pedido. ⚠ **Si muestra 0, no pulses el botón de guardar:** el arreglo no está activo; revisa `collectstatic` y el Reload.
2. Solo si muestra el monto, pulsa «Editar Pedido»: sale «Falta al menos un producto» y la pantalla no cambia. Cierra el aviso y **sal con «Cancelar»**.
3. Abre «Editar» en un pedido con productos: la lista y el total se ven como siempre. **Sal sin guardar.**
4. Revisa `server.log` (sección E de 3.44): sin `ERROR` nuevos y sin `Missing staticfiles`.
5. Avisa a quienes operan: «Para guardar la edición de un pedido tiene que haber al menos un producto en la lista. En los pedidos antiguos sin productos, el total pasa a ser la suma de lo que agregues.»

**D. Vuelta atrás:** `git checkout v15.10-cierre-visual`, `collectstatic --noinput` y Reload. No hay esquema ni datos que revertir. El defecto queda vivo de nuevo: avisa que no abran y guarden «Editar» en pedidos sin productos.

#### E. Resultado del día 0

**Desplegado el 2026-12-31, sin vuelta atrás** (hora de Chile). Antes de etiquetar: 1.648 pruebas `OK` (2 omitidas), huella `5ca867b9da68`, sin migraciones y `check --deploy` solo con `W005` y `W021`; etiqueta sobre `2a37cbd` [consola].

- Línea base 15:43:21, en `v15.10-cierre-visual`. Respaldo `respaldo_31-12-2026_15-45-08.sql`, 20 de 20 tablas, `VÁLIDO`, SHA-256 `1183390b8171…`, igual en el PC y en el servidor; puerta abierta antes del checkout.
- Checkout hacia las 15:50; `collectstatic` 2 / 269 / 112; `check` sin problemas. La hora del Reload no se informó.
- `server.log` a las 16:07:42: `ERROR` 1, `Missing staticfiles` 0 e íconos 0, iguales a la línea base.
- C1 a C3 como se esperaba, sin guardar nada; además, una cotización sin aceptar se vio normal [dicho]. Aviso enviado a quienes operan.
- **No probado en producción:** el rechazo del servidor, porque la pantalla impide enviar la lista vacía.

Detalle en la [bitácora de producción](../../_planificacion/99_bitacora/epica-14-mantenimiento/bitacora-14-09-produccion.md).

### 3.46 Despliegue de la 14-08 (`v14.7-cantidad-dos-decimales`): cantidades de hasta dos decimales

**Estado: desplegada el 2026-12-31, sin vuelta atrás** (resultado en E).

Arreglo de AUD-05-039 ([iteración](../../_planificacion/10_epicas/epica-14-mantenimiento/iteracion-14-08-descuadre-cantidad-y-total.md)). Sin migraciones ni dependencias. **Con `collectstatic`** (cambian `index.js` y la huella de `tailwind.css`). Retroceso: `v14.6-edicion-sin-items`.

⚠ **El arreglo no corrige registros.** Un registro que ya está descuadrado **sigue cambiando de total si se abre «Editar» y se guarda**. No uses ninguno para probar.

**A. Antes de etiquetar** (**[PC · PowerShell 7]**, con el entorno virtual activo):

1. `python scripts\compilar_css.py`
2. `python manage.py test pedidos` en `OK`, `python manage.py check` y `python manage.py makemigrations --check --dry-run` sin cambios.
3. `check --deploy` como indica la sección 2, con `SEGURIDAD_PRODUCCION=True` y una clave generada: solo `W005` y `W021`.
4. Commit, `git push` y etiqueta: `git tag -a v14.7-cantidad-dos-decimales -m "14-08: cantidades de hasta dos decimales"`; `git push origin v14.7-cantidad-dos-decimales`.

**B. En PythonAnywhere:**

1. Anota la línea base de `server.log`: cuántas líneas con `ERROR` y con `Missing staticfiles` (sección E de 3.44).
2. Respaldo de rutina desde la web, descargado y verificado con `python scripts\verificar_respaldo.py <ruta del .sql>` (código `0`). **Sin ese `0`, no hagas el checkout.**
3. Pasos 3.1 y 3.2 con `v14.7-cantidad-dos-decimales`. Los pasos 3.3 y 3.4 no aplican.
4. `python manage.py collectstatic --noinput`, `python manage.py check` y **un** Reload (3.6). Primero `collectstatic`, después Reload.

**C. Día 0, sin guardar nada.** Abre las pantallas de nuevo (no uses una pestaña de antes).

1. «Nuevo pedido»: elige un cliente y un producto por m², escribe `1.005` y pulsa «Agregar». Sale «Demasiados decimales» y el producto **no** se agrega. ⚠ **Si se agrega sin aviso, no guardes:** la pantalla nueva no está; revisa `collectstatic` y el Reload.
2. Cierra el aviso, cambia la cantidad a `1.5` y pulsa «Agregar»: se agrega. **Sal con «Cancelar».**
3. En un celular, repite con **coma**: `1,5` debe agregar una vez y media, y `1,005` debe avisar. Si el celular no deja escribir la coma o suma otra cantidad, **no guardes**, anota el teléfono y el navegador y avísalo antes de seguir. **Sal sin guardar.**
4. Abre «Editar» en un pedido reciente con productos: la lista y el total se ven como siempre. **Sal sin guardar.** Si el total difiere del guardado en $1 por línea de medio peso, es esperado; anota si la diferencia es mayor.
5. Revisa `server.log`: sin `ERROR` nuevos sobre la línea base y sin `Missing staticfiles`.
6. Avisa a quienes operan: «La cantidad ahora acepta hasta dos decimales. Si escribes tres, el producto no se agrega y la pantalla te avisa. Al editar un pedido o una cotización antiguos, revisa el total antes de guardar: si no es el que corresponde, sal con “Cancelar” y avisa.»

Desde el Reload, una pestaña abierta antes que envíe tres decimales es rechazada por el servidor, con su propio aviso y sin guardar.

**D. Vuelta atrás:** `git checkout v14.6-edicion-sin-items`, `collectstatic --noinput` y Reload. No hay esquema ni datos que revertir: lo rechazado nunca se guardó. El defecto queda vivo de nuevo: avisa que escriban la cantidad con dos decimales como máximo.

#### E. Resultado del día 0

**Desplegado el 2026-12-31, sin vuelta atrás** (hora de Chile). Antes de etiquetar: 1.656 pruebas `OK` (2 omitidas), huella `1af25a9def04`, sin migraciones y `check --deploy` solo con `W005` y `W021`; etiqueta sobre `9ff6ebe` [consola].

- Línea base 21:26:40, en `v14.6-edicion-sin-items`. Respaldo `respaldo_31-12-2026_21-27-26.sql`, verificador con código `0`, SHA-256 `4358da8a0cb5…`, igual en el PC y en el servidor; puerta abierta antes del checkout.
- Checkout hacia las 21:29; `collectstatic` 2 / 269 / 112; `check` sin problemas [consola]. Reload hecho, hora no informada [dicho].
- C1 a C4 como se esperaba, sin guardar nada: `1.005` avisa, `1.5` agrega, la coma en un celular anda bien y editar un pedido reciente se ve como siempre [dicho].
- `server.log` después: `ERROR` 1, `Missing staticfiles` 0 e íconos 0, iguales a la línea base [dicho]. Aviso enviado a quienes operan.
- **No probado en producción:** el rechazo del servidor y una edición guardada con el código nuevo.

Detalle en la [bitácora de producción](../../_planificacion/99_bitacora/epica-14-mantenimiento/bitacora-14-08-produccion.md).

### 3.47 Despliegue 1 de la 09-01 (`v9.1-acceso-por-rol`): acceso por rol

**Estado: preparado el 2027-01-01, sin desplegar.**

Etapa A de la [iteración](../../_planificacion/10_epicas/epica-09-usuarios-roles/iteracion-09-01-control-de-acceso-por-rol.md). Sin migraciones, dependencias ni cambios en `.env`. **Con `collectstatic`** (cambia la huella de `tailwind.css`). Retroceso: `v14.7-cantidad-dos-decimales`.

Qué cambia: un usuario que no es superusuario deja de crear, editar y eliminar productos; deja de eliminar pedidos, cotizaciones, pagos y clientes; y no entra a «Base de Datos» (recibe 403, ya no la pantalla de acceso). El superusuario no nota cambios. Hay dos páginas nuevas: «sin acceso» y «formulario vencido».

⚠ **Este despliegue todavía no controla precios:** un operador puede guardar cualquier precio hasta el despliegue 2. **No entregues cuentas reales** antes de ese despliegue (D9).

**A. Antes de etiquetar** (**[PC · PowerShell 7]**, con el entorno virtual activo):

1. `python scripts\compilar_css.py`
2. `python manage.py test pedidos` en `OK`, `python manage.py check` y `python manage.py makemigrations --check --dry-run` sin cambios.
3. `check --deploy` como indica la sección 2, con `SEGURIDAD_PRODUCCION=True` y una clave generada: solo `W005` y `W021`.
4. Commit, `git push` y etiqueta: `git tag -a v9.1-acceso-por-rol -m "09-01: acceso por rol"`; `git push origin v9.1-acceso-por-rol`.

**B. En PythonAnywhere:**

1. Anota la línea base de `server.log`: cuántas líneas con `ERROR` y con `Missing staticfiles` (sección E de 3.44).
2. En el admin de producción, cuenta los usuarios **activos que no son superusuario**. Anota solo el número. Si hay alguno, desde el Reload pierde lo descrito arriba: decide antes si debe seguir así.
3. Respaldo de rutina desde la web, descargado y verificado con `python scripts\verificar_respaldo.py <ruta del .sql>` (código `0`). **Sin ese `0`, no hagas el checkout.**
4. Pasos 3.1 y 3.2 con `v9.1-acceso-por-rol`. Los pasos 3.3 y 3.4 no aplican.
5. `python manage.py collectstatic --noinput`, `python manage.py check` y **un** Reload (3.6). Primero `collectstatic`, después Reload.

**C. Día 0, sin guardar ni eliminar nada.**

1. Con tu cuenta de superusuario: el menú tiene «Nuevo Producto» y «Base de Datos»; en un listado siguen los botones de eliminar; «Nuevo pedido» ofrece «Crear Nuevo Producto». **No confirmes ninguna eliminación.**
2. Crea en el admin la **cuenta de operador de pruebas** (D9): activa, **sin** «Es staff» ni «Es superusuario», con una clave propia. Crea también el cliente de pruebas, que se usará en el despliegue 2. No anotes nombres ni claves en la documentación.
3. En una ventana privada, entra con la cuenta de pruebas: el menú no tiene «Nuevo Producto» ni «Base de Datos»; los listados y detalles no ofrecen eliminar; «Nuevo pedido» y «Nueva cotización» no ofrecen «Crear Nuevo Producto» y **sí** «Crear Nuevo Cliente».
4. Con la misma cuenta, escribe en la barra `/productos/nuevo/` y `/base_datos/estadisticas_bd/`: las dos muestran «No tienes acceso a esta página.»
5. Formulario vencido, sin que se guarde nada: cierra la sesión de pruebas y abre la pantalla de acceso en **dos** pestañas. En la segunda, entra. En la primera, envía el acceso: sale «Este formulario venció y no se guardó.» (Cerrar la sesión no basta para vencer un formulario: el token cambia al **iniciar** sesión.)
6. Revisa `server.log`: sin `ERROR` nuevos sobre la línea base y sin `Missing staticfiles`. Las líneas `WARNING … Forbidden` de los pasos 4 y 5 son esperadas.

**D. Vuelta atrás:** `git checkout v14.7-cantidad-dos-decimales`, `collectstatic --noinput` y Reload. No hay esquema ni datos que revertir.

⚠ **Además, desactiva la cuenta de pruebas** (en el admin, quita «Activo») y cualquier otra cuenta que no sea de superusuario creada desde este despliegue: con el código anterior pueden hacer todo salvo entrar a la base de datos.

## 4. Primer uso: despliegue de la 00-04 (`v0.1-higiene`)

El paso a paso exacto, con las salidas que hay que anotar, está en `../../_planificacion/10_epicas/epica-00-blindaje/evidencia-00-blindaje/evidencia-00-05.md`, parte B. Resume lo propio de este despliegue (punto 8 de la lista):

1. **[PC · PowerShell 7]** Crear y publicar `v0.0-inicial` sobre el commit que está en producción (anotado en el paso 3.1), **antes de tocar nada más en el servidor**, para que el retroceso ya tenga destino.
2. **[PA · Bash]** Contar los archivos de `media/` y `media/pedidos/`, y comprobar que existe la captura.
3. **[PA · Bash]** Con un conteo, comprobar que ningún pedido referencia `pedidos/Captura_de_pantalla_2026-01-20_152121.jpg`. El commit `965227d` saca esa imagen del índice y el `checkout` la borra del disco del servidor. Si el conteo es mayor que 0, copia la imagen fuera del repositorio antes del `checkout`.
4. **[PA · Bash o Files]** Confirmar que el `.env` del servidor tiene `DATABASE_URL` y agregar `ALLOWED_HOSTS=manzagrafica.pythonanywhere.com` **antes** de recargar. Sin esa variable el sitio responde 400.

## 5. Registro de despliegues

| Fecha (hora de Chile) | Etiqueta | Commit | Iteración | Respaldo previo (SHA-256, 12 primeros) | Resultado |
| :-------------------- | :------- | :----- | :-------- | :------------------------------------- | :-------- |
| 2026-10-23 00:26 | `v0.1-higiene` | `64655f8` | 00-04 (primer uso del protocolo; partida `v0.0-inicial`, `2442f3b`) | `90765c548e5c` | Correcto, sin retroceso: panel, listado y detalle de pedido; sin errores después de la recarga |
| 2026-10-23 18:35 | `v0.2-correcciones` | `7944943` | 00-06 (partida `v0.1-higiene`, `64655f8`) | No aplica (sin cambios de datos ni de esquema; evidencia-00-06) | Correcto, sin retroceso: una sola línea nueva en el registro, `Not Found: /favicon.ico` (hallazgo menor registrado) |
| 2026-10-25 21:26 | `v1.1-observabilidad` | `d6768d0` | 01-01 a 01-05, 01-07 y el bloque de pruebas de 02-01 (partida `v0.2-correcciones`); migración 0007, Clase 2, en 2,659 s | `f3163addfce2` | Correcto, sin retroceso: acceso, panel, listado y detalle; error controlado diagnosticado en unos 2 minutos en `server.log`. Hallazgo: cada error queda en `server.log` y en `error.log` (opción A). Parte D pendiente (2026-11-01) |
| 2026-11-04 00:11 (recarga a las 00:11:49, hora oficial: la de `Starting uWSGI` en el registro; el desarrollador la había informado a las 00:14:00, 2 min 11 s posterior) | `v1.2-capturas` | `81005df` | 01-09, 01-08 y 01-07 reabierta (partida `v1.1-observabilidad`, `d6768d0`); sin migraciones, `pip` ni `collectstatic` | `600993c55d75…` (`respaldo_03-11-2026_22-34-09.sql`, 19 de 19) | Correcto, sin retroceso. E1: acceso, panel, listado y detalle sin problemas. E2: respaldo por el camino normal a las 00:12:37 (nombre; `INFO` en `server.log` a las 00:12:39, posterior al reinicio), 19 de 19, `VÁLIDO`, descargado. E3 desde 00:11:49: 1 `ERROR` (`root`, `OSError: write error`, ruido conocido, AUD-04-004) y 1 `INFO`, con los emojis 🔴 y 🔵 de `v1.2`. Incidente previo, a las 23:41 del 2026-11-03: `git checkout main` por error en el servidor, restaurado hacia las 00:09 sin `git pull` ni reinicios de uWSGI (evidencia-01-09, parte D) |
| 2026-11-04 01:32 (reinicio efectivo a las 01:32:51; orden de Reload recibida a las 01:32:45) | `v0.3-doble-envio` | `5dc82a8` | 00-07 (partida `v1.2-capturas`); sin migraciones, `pip` ni `collectstatic` | No aplica: no toca datos ni esquema; el último verificado es `respaldo_04-11-2026_00-12-37.sql` (`348f44c3eb91…`, 19 de 19) | Correcto, sin retroceso. Acceso, panel, listado, detalle, «Nuevo pedido» y «Editar pedido» abren y muestran el cambio (sin enviar formularios); 0 líneas con `nivel=` desde el reinicio. Pruebas y `check --deploy` no se repitieron: el código es idéntico al de `bd07f21`, donde corrieron el mismo día. Falta la medición de `access.log` del 2026-11-11 (evidencia-00-07, parte D). **Nota 2026-11-17:** no se hizo ese día; se midió el 2026-11-16 y cumple (evidencia-00-07, parte D) |
| 2026-11-16 23:48 (reinicio efectivo a las 23:48:12, hora de Chile; 2026-11-17 02:48:12 UTC) | `v3.1-integridad` | `7e14398` | 03-01 a 03-05 (las cuatro iteraciones de la Fase 3 en una etiqueta; partida y retroceso `v0.3-doble-envio`, `5dc82a8`); sin migraciones ni `pip`, con `collectstatic` (1 archivo, `index.js`) | `74e6e2a352d6…` (`respaldo_16-11-2026_23-34-18.sql`, 19 de 19) | Día 0 correcto, sin retroceso; ~~la vigilancia sigue hasta el día 7 (desde el 2026-11-23 a las 23:48:12)~~ (superado el 2026-11-18, ver la nota al final de la fila). Pruebas previas: 267, `OK (expected failures=9)`. C1: sin 500 y `token_envio` en las tres pantallas. C2: botón bloqueado con «Guardando…» en ventana privada (el caché no se probó). C4 a las 23:58:23: línea `INFO` «Envío sin token válido» verificada y ningún pago creado. Desde `R`: 1 `ERROR` (`root`, `OSError: write error`, 23:55:10, AUD-04-004) y 1 `INFO`; ningún `POST /pedidos/nuevo/`. Desviaciones: despliegue un día antes de lo reprogramado, `R` fuera de las 20:00 a 23:00 (decisión del desarrollador) y aviso con las 22:30. Hallazgo nuevo: AUD-05-009 (idéntico en `v0.3-doble-envio`: no es regresión). Datos dichos por el desarrollador (evidencia-03-05, partes A a C). **Nota 2026-11-18 (RDA-021):** se canceló la lectura del día 7; lectura anticipada hasta el 2026-11-18 17:22 UTC (38 h 34 min): sin `ERROR` nuevo salvo el `OSError` ya clasificado y sin `5xx`; no cumple el tiempo de `/pagos/ingresar/` (de 2,7 a 8,0 s en las pruebas del día 0; AUD-05-011) ni «nadie reporta un “no se guardó”» (AUD-05-010); ambos son defectos anteriores, iguales en `v0.3-doble-envio` (dicho por el desarrollador); sin retroceso. 03-05 y Épica 03 Terminadas el 2026-11-18 (evidencia-03-05, partes D y F) |
| 2026-11-18 ~19:30 (hora del Reload dicha por el desarrollador; la de `Starting uWSGI` no se informó) | `v14.1-pagos` | no informado | 14-01 (arreglo urgente de pagos, AUD-05-010 y AUD-05-011; partida y retroceso `v3.1-integridad`, `7e14398`); sin migraciones, `pip` ni `collectstatic` | No aplica (no toca datos ni esquema); el último verificado es `respaldo_18-11-2026_14-26-45.sql` (19 de 19, dicho) | Día 0 correcto, sin retroceso (dicho por el desarrollador): pedido de prueba, pago de $1.000 guardado y pedido borrado (opción A); la edición del pedido funcionó y el selector de «Ingresar pago» carga muy rápido; después, el cliente registró pagos sin problemas. **No verificado:** `error.log` y `server.log` desde el Reload y tiempos medidos de `/pagos/ingresar/`. Pruebas previas: 273, `OK (expected failures=9)` (en local). Desde aquí, el destino de retroceso del despliegue siguiente es `v14.1-pagos` |
| 2026-11-18 ~22:16 (Reload a las 22:16:26 y uWSGI arriba a las 22:16:31, según `server.log`; 2026-11-19 01:16 UTC) | `v4.1-mutaciones-post` | no informado (el commit de la 04-01 en `main` es `39a9bb8`; no se verificó que sea el de la etiqueta) | 04-01 (mutaciones solo por POST; partida y retroceso `v14.1-pagos`); sin migraciones ni `pip`, **con `collectstatic`** (`index.js`) y Ctrl+F5 del cliente | No aplica (no toca datos ni esquema) | Día 0 correcto, sin retroceso (dicho por el desarrollador): con pedidos de prueba, borrados después, funcionaron cambiar estado, «Reabrir Pedido», eliminar pago con confirmación y el respaldo desde la web (descarga completa y sin recarga). Registros pegados: `server.log` sin errores desde el Reload, con solo un `INFO` «Respaldo antiguo eliminado» a las 22:25; `error.log` sin errores desde las 01:16 UTC. Dos `OSError: write error` anteriores al despliegue (AUD-04-004). Pruebas previas: 282, `OK (expected failures=4)` (en local). Hallazgos nuevos: AUD-05-012 a AUD-05-014. **Desde aquí, el destino de retroceso del despliegue siguiente es `v4.1-mutaciones-post`**, con `collectstatic` si el cambio incluye estáticos |
| 2026-11-19 ~00:18 (uWSGI arriba a las 00:17:15; 03:17 UTC) | `v4.2-confirmar-eliminar-pedido` | `3442a5e` | 04-10 (confirmación reforzada al eliminar un pedido con pagos; partida y retroceso `v4.1-mutaciones-post`); sin migraciones, `pip` ni `collectstatic` (`git diff --stat` de `requirements.txt`, migraciones, `settings.py` y estáticos vacío); checkout confirmado con `git describe` | `225c3b30…1747` (`respaldo_19-11-2026_00-09-05.sql`, `VÁLIDO`, 19 de 19) | Correcto, sin retroceso. Día 0 (dicho por el desarrollador): aviso con cifras en un pedido real con pagos, sin enviar; dos pedidos de prueba borrados, con y sin pagos, con eventos correctos. `error.log` pegado sin errores desde el Reload (último `OSError`, anterior: 2026-11-18 18:40:18 UTC). Pruebas previas: 298, `OK (expected failures=4)` (en local). Hallazgos nuevos: AUD-05-015 y AUD-05-016. **Desde aquí, el destino de retroceso del despliegue siguiente es `v4.2-confirmar-eliminar-pedido`** |
| 2026-11-19 01:32 (Reload a las 01:32:05, uWSGI arriba a las 01:32:12 y listo a las 01:32:39, según `server.log`; el desarrollador no informó la hora) | `v14.2-duplicar-items` | `068be10` | 14-02 (Reabrir Pedido copia los ítems y pide la fecha de entrega, AUD-05-012; partida y retroceso `v4.2-confirmar-eliminar-pedido`); sin migraciones, `pip` ni `collectstatic` (`git diff --stat` de `requirements.txt`, migraciones, `settings.py` y estáticos vacío); checkout confirmado con `git describe` | `e13a10a0…022bd` (`respaldo_19-11-2026_01-29-31.sql`, `VÁLIDO`, 19 de 19) | Correcto, sin retroceso. Día 0 (dicho por el desarrollador, pedidos de prueba ya borrados): fecha vacía al abrir, la de hoy rechazada, con fecha desde mañana el nuevo trae los dos ítems con sus precios, el mismo total, sin pagos y el autor correcto. Un solo evento «Pedido duplicado» solo con identificadores (captura). `error.log` y `server.log` pegados sin errores nuevos desde el Reload. Pruebas previas: 316, `OK (expected failures=4)` (en local). Hallazgos nuevos: AUD-05-017 a AUD-05-019. **Desde aquí, el destino de retroceso del despliegue siguiente es `v14.2-duplicar-items`** |
| 2026-11-19 11:24 (uWSGI reinicia a las 11:23:50 y queda listo a las 11:24:07, según `server.log`; se había dicho 11:25, vale el registro) | `v4.3-configuracion-produccion` | `c62a92e` | 04-02, escalón 1 (HSTS 3600, cookies seguras, `SECURE_SSL_REDIRECT`, `CSRF_TRUSTED_ORIGINS`, arranque que falla; partida y retroceso `v14.2-duplicar-items`); sin migraciones, `pip` ni `collectstatic` (`git diff` solo con `settings.py`, +38); `.env` editado antes del código (`SEGURIDAD_PRODUCCION=True`, `CSRF_TRUSTED_ORIGINS`) | `d239d9dd…898a` (`respaldo_19-11-2026_11-13-02.sql`, `VÁLIDO`, 19 de 19) | Correcto, sin retroceso. `check --deploy` con el código nuevo antes del Reload: solo W005 y W021 (no se repitió después). «Force HTTPS» activo (dicho). `curl.exe` a las 11:26: HTTP 302 a `https://` (del proxy), HTTPS 200 sin bucle con `max-age=3600` y `csrftoken` `Secure`. Ventana privada sin 403 en pedido, pago, respaldo y «Reabrir Pedido» (dicho); sin «csrf» ni «forbidden» en `server.log` ni `error.log`. **No verificado:** `sessionid` `Secure` en el navegador. Pruebas previas: 327, `OK (expected failures=4)` (en local). **Desde aquí, el destino de retroceso del despliegue siguiente (`v4.4-hsts-semana`) es `v4.3-configuracion-produccion`** |
| 2026-11-19 12:10 («Starting» a las 12:10:01 y listo a las 12:10:08, según `server.log`; se citó 11:25, que es la hora del escalón 1: vale el registro) | `v4.4-hsts-semana` | `854cd74` | 04-02, escalón 2 (HSTS 604800; partida y retroceso `v4.3-configuracion-produccion`); sin migraciones, `pip` ni `collectstatic` (`git diff` de `v4.3` a `v4.4`: `settings.py`, la prueba y documentos); `.env` sin cambios; `git describe` en el servidor da `v4.4-hsts-semana` | `b7d320f6…ba11c` (`respaldo_19-11-2026_12-07-14.sql`, `VÁLIDO`, 19 de 19, 1.542.750 bytes) | Correcto, sin retroceso. `check --deploy` después del Reload: solo W005 y W021 (esperadas, sin silenciar). `curl.exe` (15:13 UTC): HTTPS 200 con `max-age=604800` y `csrftoken` `Secure`; HTTP 302 a HTTPS y luego 200, sin bucle. DevTools (captura): `sessionid` HttpOnly, Secure, Lax; `csrftoken` Secure, Lax. Ventana privada sin 403 (dicho); sin «csrf» ni «forbidden» en los registros. Hallazgo nuevo: AUD-05-020 (cookies `_ga` de un dominio de Tailwind). **HSTS de una semana ya emitido: un retroceso no lo borra de los navegadores hasta 7 días.** Pruebas previas: 327, `OK (expected failures=4)` (en local). **Desde aquí, el destino de retroceso del despliegue siguiente es `v4.4-hsts-semana`** |
| 2026-11-19 14:11 («Starting uWSGI» a las 14:11:27, hora de Chile; 17:11:24 UTC, según `server.log`; se dijo 14:12, vale el registro) | `v4.5-credenciales` | `81e0ebf` | 04-03 (contraseña de MySQL en un archivo temporal de opciones y `SECRET_KEY` obligatoria; partida y retroceso `v4.4-hsts-semana`); sin migraciones, `pip` ni `collectstatic` (diff `v4.4…v4.5`: código solo `utils.py` y `settings.py`); `.env.example` editado por el desarrollador en `81e0ebf` | `0d93d4eb…9740` (`respaldo_19-11-2026_14-06-52.sql`, `VÁLIDO`, 19 de 19, 1.545.575 bytes) | Correcto, sin retroceso. **Antes:** clave de producción con largo 61, 25 distintos y sin `django-insecure-`; ensayo en la réplica `CUMPLE` (4999 filas antes y después, 0 procesos con contraseña, 0 residuales); `git describe` = `v4.5-credenciales`; `check --deploy` a las 14:10, solo W005 y W021. **Después:** `check --deploy` solo W005 y W021; respaldo desde la web a las 14:13 (`respaldo_19-11-2026_14-13-28.sql`, `VÁLIDO`, 19 de 19, 1.545.818 bytes, `6a5af0bb…df87`; descarga dicha); `server.log` y `error.log` sin `mysqldump`, `mysql_opciones`, `Traceback` ni `OSError` del 2026-11-19; `ls /tmp/mysql_opciones_*` en la consola → 0 (no mide el `/tmp` del worker). **No verificado:** permisos del archivo temporal. Restauración en producción no probada por diseño (la cubre el ensayo). Pruebas previas: 342, `OK (expected failures=4)` (en local). **Desde aquí, el destino de retroceso del despliegue siguiente es `v4.5-credenciales`** |
| 2026-11-19 17:22 (checkout a las 20:21 UTC; arranques de uWSGI a las 17:22:49, 17:29:34 y 17:41:57, hora de Chile, según `server.log`: los tres son Reloads pulsados por el desarrollador, que repitió el Reload creyendo que los anteriores no se habían ejecutado (dicho); ninguno de origen desconocido) | `v4.6-restauracion` | `58d7c3d` | 04-04 (restauración endurecida: tope de 20 MB, estructura D2, `RESTAURAR`, constancia en `server.log`, `emergencia_` fuera de la rotación, sin `.sql` vacío ni subida huérfana; partida y retroceso `v4.5-credenciales`); sin migraciones, `pip` ni `collectstatic` (diff `v4.5…v4.6`: código solo `utils.py`, `views.py`, `restaurar_bd.html` y `respaldar_bd.html`; sin `requirements.txt`, migraciones ni estáticos) | **Último respaldo con `v4.5`:** `respaldo_19-11-2026_14-13-28.sql` (`6a5af0bb…df87`, `VÁLIDO`, `CUMPLE D2`). **Salvedad:** `respaldo_19-11-2026_17-40-30.sql` (`457a9e8a…998b`, `VÁLIDO`, `CUMPLE D2`, 1.547.705 bytes) se generó con `v4.6` ya activo (después del Reload de las 17:22:49): **no es un respaldo previo con el código anterior** | Correcto, sin retroceso. **Antes:** D2 `CUMPLE` sobre la réplica y sobre `respaldo_19-11-2026_14-13-28.sql`; ensayo en la réplica `CUMPLE` (restauración 6,2 s; inválido y sin `RESTAURAR` rechazados; 1 `emergencia_` con D2; subida borrada; 4999 → 5000 filas, solo eventos +1; 0 contraseñas en argumentos; 0 residuales); pantalla en escritorio y a 360 px revisada (dicho); `git describe` = `v4.6-restauracion`; `check --deploy` solo W005 y W021; `emergencia_` en `backups/`: 0. **Después:** `check --deploy` solo W005 y W021; `vacio.sql` (0 bytes) con `RESTAURAR` rechazado con el mensaje fijo (dicho), `emergencia_` sigue en 0 y sin «Restauración» en `server.log`; respaldo desde la web `respaldo_19-11-2026_17-48-17.sql` (`b804277d…b622`, `VÁLIDO`, 19 de 19, `CUMPLE D2`, 1.547.831 bytes); registros del día sin `Traceback`, `OSError`, `mysqldump` ni `mysql_opciones`; `/tmp/mysql_opciones_*` → 0 (consola, no el `/tmp` del worker). Sin restauración real en producción, por diseño. Pruebas previas: 375, `OK (expected failures=4)` (en local). **Desde aquí, el destino de retroceso del despliegue siguiente (`v4.7-correcciones-config`) es `v4.6-restauracion`** |
| 2026-11-19 23:06 (checkout a las 02:06 UTC del 2026-11-20; un solo arranque de uWSGI a las 23:06:46, hora de Chile, 02:06:44 UTC, según `server.log`: Reload del desarrollador (dicho); el arranque anterior fue el de las 17:41:57) | `v4.7-correcciones-config` | `7187d03` | 04-05 (correcciones de configuración: `django.conf.settings` en `views.py`, `conn_health_checks=True` con `conn_max_age=60`, `BASE_DIR` una vez, `DIRS` vacío, importaciones; partida y retroceso `v4.6-restauracion`); sin migraciones, `pip` ni `collectstatic` (diff `v4.6…v4.7`: código solo `settings.py`, `views.py` y `urls.py`; sin `requirements.txt`, migraciones ni estáticos) | `607db45f…9b8a` (`respaldo_19-11-2026_23-00-20.sql`, `VÁLIDO`, 19 de 19, `CUMPLE D2`, 1.549.306 bytes; tomado con `v4.6` activo, **antes del checkout**) | Correcto, sin retroceso. **Antes:** réplica con 379 pruebas, `OK (expected failures=4)`; `backups/` real con 1 archivo antes y después; paridad sin diferencias no aceptadas; pantallas en escritorio y a 360 px (dicho); `check --deploy` tras el checkout, solo W005 y W021. **Después:** `check --deploy` (02:15 UTC) solo W005 y W021; panel, listas, detalle y PDF sin 500 (dicho); `error.log` sin errores nuevos tras el Reload (3 coincidencias históricas de `TemplateDoesNotExist`, del 2026-10-26, anteriores a la 04-01; último `OSError` el 2026-11-18 18:40:18, ninguno el 2026-11-19). **Lección:** el `grep` por fecha no detecta trazas y `DESDE_CL` quedó sin definir; 3.12 B, paso 6.3, corregido. Hibernación: observación posterior (AUD-01-016). Pruebas previas: 379, `OK (expected failures=4)` (en local). **Desde aquí, el destino de retroceso del despliegue siguiente (`v4.8-historial-clientes`) es `v4.7-correcciones-config`** |
| 2026-11-20 10:22 (un solo arranque de uWSGI a las 10:22:07, hora de Chile, único hasta las 10:54 según `server.log`; Reload del desarrollador) | `v4.8-historial-clientes` | `8f4e396` | 04-06 (protección del historial: `Pedido.cliente` y `Cotizacion.cliente` a `PROTECT`, rechazo con mensaje en `eliminar_cliente`, advertencia en la confirmación; script D2 versionado como excepción a «un despliegue, un propósito»; partida y retroceso `v4.7-correcciones-config`); **con migración `0008`, Clase 1** (`sqlmigrate`: `(no-op)`), sin `pip` ni `collectstatic` | `524c32fc27ef…09fe` (`respaldo_20-11-2026_10-16-37.sql`, 1.549.877 bytes, 19 de 19, `CUMPLE D2`; tomado con `v4.7` activo, **antes del checkout**: rotación en `error.log` a las 10:16:41, `git describe --tags` = `v4.7-correcciones-config` a las 10:20, checkout a las 10:21, visto en consola) | Correcto, sin retroceso. **Antes:** `migrate --plan` solo `0008`; `check --deploy` solo W005 y W021. `migrate` OK, `[X] 0008`. **Después:** conteo de `Traceback`, `OperationalError`, «gone away» y `TemplateDoesNotExist` desde el arranque: 0 (a las 10:27, **antes** del uso en navegador). **Réplica (3.13 A, consola):** `SHOW CREATE TABLE` con el mismo SHA-256 antes y después (`0830026E…7E3F`, 2324 bytes), conteos 824, 992, 999, 1198, 33 y 65 (clientes 825 → 824 por un borrado accidental); pruebas A a D en escritorio y 360 px, dichas. Producción: panel y `/clientes/lista/` sin 500 y confirmación de un cliente con pedidos con la advertencia, sin pulsar eliminar (dicho por el desarrollador); **sin conteo de errores posterior al uso**. Pruebas previas: 388, `OK (expected failures=3)` (en local). **Desde aquí, el destino de retroceso del despliegue siguiente es `v4.8-historial-clientes`** (previo `v4.7-correcciones-config`; `migrate pedidos 0007` opcional, caso 2) |
| 2026-11-20 17:27 (un solo arranque de uWSGI, «Starting uWSGI» a las 17:27:05, hora de Chile; seguía siendo el último a las 17:31; checkout a las 20:23 UTC, 17:23 hora de Chile) | `v4.9-sanitizacion-html` | `6b79f63` | 04-07 (sanitización del HTML enriquecido con `nh3` al guardar y al mostrar, RDA-020, AUD-03-001, y guardia de SQL; partida y retroceso `v4.8-historial-clientes`); **con `pip`** (`nh3==0.3.8`, ya instalado), sin migraciones ni `collectstatic` (diff `v4.8…v4.9` sin migraciones, `settings.py`, `views.py` ni estáticos). Procedimiento: 3.14 | `D217AAE663C8…ED10F` (`respaldo_20-11-2026_17-19-15.sql`, 1.553.051 bytes, 19 de 19, `CUMPLE D2`, código 0; tomado con `v4.8` activo, **antes del checkout**: rotación en `error.log` a las 20:19:17 UTC, checkout a las 20:23 UTC) | Correcto, sin retroceso. **Consola, antes del Reload:** checkout limpio desde `v4.8`; `pip install -r`: 22 líneas `Requirement already satisfied`; `nh3` 0.3.8; `nh3.clean` → `<p>a</p>`; `pip freeze` = `requirements.txt` = 22; `migrate --plan` sin operaciones; `check --deploy` solo W005 y W021. **Consola, después:** conteo de `Traceback`, `OperationalError`, «gone away» y `TemplateDoesNotExist` desde el arranque, **después del uso**: 0; `error.log` sin entradas posteriores al arranque. **Dicho por el desarrollador:** detalle de pedido, cotización y producto con formato, guardado sin cambios de un producto o pedido fuera de los 15, y PDF de cotización, sin 500. **No consta:** copia de las imágenes de los pedidos 46 y 56; `DESDE_CL` no se mostró ni validó (el filtro funcionó; paso 6 corregido). **Observación sin causa conocida:** en el `tail` de `error.log` apareció repetida una línea antigua (2026-10-24 15:36:18,282) dentro del bloque del 2026-10-23; no se interpreta. Pruebas previas: 411, `OK (expected failures=3)` (en local). **Desde aquí, el destino de retroceso del despliegue siguiente es `v4.9-sanitizacion-html`** (previo `v4.8-historial-clientes`) |
| 2026-11-21 23:18 (Reload de despliegue: un solo «Starting uWSGI» a las 23:18:55; Reload de ajuste: uno solo a las 23:36:31; hora de Chile) | `v4.10-acceso-limites` | `c995647` | 04-08 (protección del acceso y límites de entrada, AUD-03-004; partida y retroceso `v4.9-sanitizacion-html`); **con migración `0009_acceso_bloqueado`, Clase 1** (`-- (no-op)`), sin `pip` ni `collectstatic` (diff sin `requirements.txt`, `views.py` ni estáticos); `.env` con `ACCESO_FALLOS_POR_DIRECCION=3` para medir y luego valores finales (3.15 C) | `0543243735D7…35B5` (`respaldo_21-11-2026_22-54-42.sql`, 1.557.435 bytes, 19 de 19, `CUMPLE D2`, código 0; tomado con `v4.9` activo, **antes del checkout**) | Correcto, sin retroceso. **Consola:** `migrate --plan` solo `0009`; `check --deploy` solo W005 y W021; `migrate` OK, `[X] 0009`; errores desde las 23:18: 0, contados a las 23:53 (02:53 UTC), antes del acceso de las 00:00:58; `error.log` sin entradas nuevas. **Incidente sin efecto:** a las 23:12, checkout en una consola sin el entorno virtual → `ModuleNotFoundError`; se volvió a `v4.9` sin migrar ni recargar (3.15 B.5 corregido); el segundo checkout (02:17 UTC) se hizo con el entorno activo: prompt «(venv)», `which python` al entorno virtual y «modulos OK» (consola). **Pantalla:** 2 «Acceso bloqueado» por dirección (23:30:03 y 23:40:29), 23 «Acceso fallido» de usuario desconocido (3 + 20), accesos exitosos a las 23:41:13 y 00:00:58. **Dicho:** C.2 bloqueado desde el teléfono → `REMOTE_ADDR` es la del proxy; valores finales `ACCESO_FALLOS_POR_DIRECCION=20` y `ACCESO_PROXIES_CONFIABLES=1`; en C.5 el 21.º intento bloqueado y el teléfono entró durante ese bloqueo; imagen de más de 5 MB rechazada; redirección sin 500. **No consta:** falsificar `X-Forwarded-For` en producción (solo la prueba automatizada) ni si PythonAnywhere corta la conexión con un cuerpo grande sin leer. Pruebas previas: 446, `OK (expected failures=3)` (en local). **Desde aquí, el destino de retroceso del despliegue siguiente es `v4.10-acceso-limites`** (previo `v4.9-sanitizacion-html`; `migrate pedidos 0008` opcional, caso 2) |
| 2026-11-27 10:54 (un solo «Starting uWSGI» a las 10:54:00, hora de Chile; checkout a las 13:52 UTC, 10:52 hora de Chile) | `v4.11-csp-observacion` | `37527b9` | 04-09 (política de contenido en observación: `Content-Security-Policy-Report-Only` con 9 directivas, interruptor `CSP_OBSERVACION`; partida y retroceso `v4.10-acceso-limites`); sin migraciones, `pip` ni `collectstatic`. Procedimiento: 3.16 | Respaldo de rutina con `v4.10` activo: ~~nombre, tamaño y SHA-256 **no constan**~~ **(precisado el 2026-11-27)** `respaldo_27-11-2026_10-51-07.sql`, 1.585.017 bytes, SHA-256 `2126d253bace` (consola, al refrescar la réplica; que sea el de este despliegue es inferido: el nombre coincide con la rotación de las 10:51:08 y precede al checkout de las 10:52); `VÁLIDO`, 19 de 19, `CUMPLE D2`, código 0 (dicho). Rotación en `error.log` a las 13:51:08 UTC (10:51:08), checkout a las 13:52 UTC (consola): que el respaldo fue anterior al checkout es inferido | Correcto, sin retroceso. **Consola, antes:** `HEAD` en `v4.10-acceso-limites` (`c995647`), árbol limpio; `.env` con `ACCESO_FALLOS_POR_DIRECCION=20`, `ACCESO_PROXIES_CONFIABLES=1` y 0 líneas `CSP_OBSERVACION`; checkout de `v4.11-csp-observacion` = `37527b9`, árbol limpio; `migrate --plan` sin operaciones; `check --deploy` solo W005 y W021; `DESDE_CL` válido. **Consola, después:** conteo de errores a las 11:01:36: 0 coincidencias; `error.log` sin entradas posteriores al arranque. **Pantalla (captura):** `/accounts/login/` 200 con `Content-Security-Policy-Report-Only` y las 9 directivas (`Date` 13:59:41 GMT); `Content-Security-Policy` ausente (inferido por el orden alfabético de Chrome). **Dicho:** sitio igual y mensajes `[Report Only]` en la consola. **No consta:** `Strict-Transport-Security` y `X-Frame-Options` en producción; si el conteo fue después de usar las pantallas. Pruebas previas: 461, `OK (expected failures=3)` (en local). **Desde aquí, el destino de retroceso del despliegue siguiente (14-04) es `v4.11-csp-observacion`** (previo `v4.10-acceso-limites`) |
| 2026-11-28 01:19 (un solo «Starting uWSGI» a las 01:19:44, hora de Chile; checkout y `migrate` a las 04:18 UTC, 01:18 hora de Chile; ventana `migrate`–Reload de unos 1,5 min, inferida) | `v14.3-rut-y-folio` | `d8be534` | 14-04 (RUT obligatorio del cliente y folio de cotización con contador propio, RDA-024; partida y retroceso `v4.11-csp-observacion`); **con migraciones `0010_rut_y_folio` (Clase 2), `0011_folio_igual_id` (datos) y `0012_folio_unico` (solo índice único, sin `MODIFY`)**, sin `pip`, **con `collectstatic`** (`1 static file copied, 132 unmodified`) y `Ctrl+F5`; diff de 37 archivos sin `requirements.txt`, `settings.py` ni `admin.py`. Procedimiento: 3.17 | `d21658e58801…4b97` (`respaldo_28-11-2026_01-11-50.sql`, 1.587.120 bytes, `VÁLIDO` 19 de 19 con el verificador de `v4.11`, `CUMPLE D2`, código 0; tomado con `v4.11` activo, **antes del checkout**: rotación en `error.log` a las 04:11:52 UTC, checkout a las 04:18 UTC) | Correcto, sin retroceso. **Consola, antes:** `HEAD` = `origin/main` = `d8be534`, árbol limpio, etiqueta anotada y `[new tag]`; en el servidor `(venv)`, árbol limpio, `v4.11-csp-observacion`, `ACCESO_` 20 y 1, `CSP_OBSERVACION` 0; `migrate --plan` solo `0010` a `0012`; `check --deploy` solo W005 y W021. **Consola, migración:** `migrate` OK, `[X]` en las tres; paso único antes 34, después 999; `DESDE_CL` 01:18:14 válido. **Consola, después:** respaldo posterior `respaldo_28-11-2026_01-20-33.sql` (1.602.092 bytes, `475b6b052004…2dbe`, `VÁLIDO` 20 de 20, `CUMPLE D2`); integridad: 0 RUT vacíos, 0 folios en cero, 0 repetidos, 872 de 872 con `00.000.000-0`; nueva corrida del paso único antes 1000, después 999 (contador 999); conteo de errores a las 01:35:30, **después del uso**: 0; `error.log` sin entradas posteriores al arranque salvo dos `INFO` «Respaldo antiguo eliminado» (04:11:52 y 04:20:34 UTC). **Pantalla:** PDF con folio 1000 sin separador y RUT visible. **Dicho:** sin 500; cliente existente con `00.000.000-0` rechazado al guardar; cliente de prueba `12.345.678-5` creado y borrado; cotización con folio 1000, buscada por folio y borrada; modal sin RUT rechazado; sin `[Report Only]` nuevos. **Desviación:** la cotización de prueba usó un cliente real, que se conservó sin cambios (dicho). **No consta:** avisos al dueño y hora elegida (evidencia, A0), nombre del archivo PDF, RUT en el detalle. Pruebas previas: 500, `OK (expected failures=3)` (en la réplica, sobre `e82c9cf`). **Desde aquí, el destino de retroceso del despliegue siguiente es `v14.3-rut-y-folio`** (previo `v4.11-csp-observacion`; restauración del respaldo previo o `migrate pedidos 0009`, casos 2 y 3) |
| 2026-11-28 22:00 (un solo «Starting uWSGI» a las 22:00:26, hora de Chile; 01:00:26 UTC; checkout hacia las 00:58 UTC, 21:58 en Chile; `DESDE_CL` 2026-11-28 21:58:51) | `v14.4-fecha-entrega` | `5e174a7` | 14-05 (fecha de entrega al editar un pedido, AUD-05-026, e ícono del calendario en modo oscuro, AUD-05-025; partida y retroceso `v14.3-rut-y-folio`); **sin migraciones ni `pip`, con `collectstatic`** (`1 static file copied, 132 unmodified`; `index.css` [inferido]) y `Ctrl+F5`; diff de 33 archivos (+2750 −117) sin `requirements.txt`, migraciones, `models.py`, `settings.py`, plantillas ni `index.js`, **pero con el equipamiento de Playwright MCP (RDA-025: `.mcp.json`, `.claude/`, `package.json`, `pnpm-lock.yaml`, `.gitignore`)**, que la evidencia no preveía. Procedimiento: 3.18 | `488c1376…a391` (`respaldo_28-11-2026_21-51-05.sql`, 1.604.648 bytes, `VÁLIDO` 20 de 20, `CUMPLE D2`, código 0; tomado con `v14.3` activo, **antes del checkout**: rotación en `error.log` a las 00:51:09 UTC, checkout hacia las 00:58 UTC) | Correcto, sin retroceso (la regla D7 no se cumplió). **Consola, antes:** `HEAD` = `origin/main` = `5e174a7`, árbol limpio, etiqueta anotada y `[new tag]`; en el servidor `(venv)`, árbol limpio, `v14.3-rut-y-folio`; `migrate --plan` sin operaciones (y `mysql.W002`, AUD-02-020); `check --deploy` solo W005 y W021. **Consola, después:** un solo `Starting uWSGI`; conteo de errores a las 22:09:38 (01:09:38 UTC): 0 coincidencias; `error.log` sin entradas posteriores al arranque (la última, 00:51:09 UTC, es la rotación del respaldo); último `OSError`: 2026-11-18 18:40:18 UTC; PythonAnywhere seguía en `v14.4-fecha-entrega` a las 01:09 UTC. **Dicho (día 0, casos 1 a 9 correctos):** fecha llena al editar y sin aviso `does not conform`; guardar sin tocar la fecha la conserva; ícono visible en modo oscuro; pedidos y cliente de prueba borrados en ese orden. **No consta:** ventana privada, `Ctrl+F5`, hora del último uso, valor de la fecha sugerida; el `rev-parse` previo al checkout (`d8be534` consta en el mensaje del checkout); ~~el texto literal de `git describe` posterior~~ (informado tras el cierre: `v14.4-fecha-entrega`); ~~revisión de la réplica~~ (informada, dicho: fecha llena y vacía según el pedido; ícono visible en oscuro, también a 360 px; hizo falta `Ctrl+F5`; con Playwright a 360 px no fue evaluable); la revisión aparte del pedido con edición registrada (D2) sigue «No informado». **Observación sin interpretar:** en el `tail` de `error.log` apareció repetida una línea antigua (2026-11-19 04:29:34,131) dentro del bloque del 2026-10-23, como en la 04-07. Pruebas previas: 514, `OK (expected failures=3)` (en local, sobre el árbol anterior al commit; no se repitieron sobre la etiqueta). **Desde aquí, el destino de retroceso del despliegue siguiente es `v14.4-fecha-entrega`** (previo `v14.3-rut-y-folio`; con `collectstatic` si el cambio incluye estáticos) |
| 2026-12-01 10:12 (un solo «Starting uWSGI» a las 10:12:48, hora de Chile; 13:12:48 UTC; checkout a las 10:11; `DESDE_CL` 2026-12-01 10:11:21, tomado después del checkout y antes del Reload) | `v5.1-arranque-medido` | `c16bc90` | 05-01 (línea `aplicacion_lista` en `PedidosConfig.ready()` para medir la carga en cada arranque; primer despliegue de la fase 5; partida y retroceso `v14.4-fecha-entrega`, `5e174a7`); **sin migraciones, `pip` ni `collectstatic`**; diff `v14.4…v5.1` con `pedidos/__init__.py`, `pedidos/apps.py`, `pedidos/tests/test_arranque.py`, más `scripts/diagnostico/consultas_por_pagina.py` y `pedidos/tests/test_script_consultas.py` (de la 05-00, sin etiqueta propia); nada prohibido [consola]. Procedimiento: [evidencia-05-01](../../_planificacion/10_epicas/epica-05-rendimiento/evidencia-05-rendimiento/evidencia-05-01.md) | `79104DB702CF…C185` (`respaldo_01-12-2026_10-08-08.sql`, 1.611.988 bytes, `VÁLIDO` 20 de 20, código 0; tomado a las 10:08 con `v14.4` activo, **antes del checkout** de las 10:11; rotación en `error.log` a las 13:08:17 UTC) [consola]. **No consta `CUMPLE D2`:** no se corrió `revisar_volcado_d2.py` | Correcto, sin retroceso. **Consola, antes del Reload:** `git describe` `v14.4-fecha-entrega` → `v5.1-arranque-medido`; diff de `requirements.txt`, migraciones y estáticos vacío; `migrate --plan` sin operaciones (más `mysql.W002`, conocida: AUD-02-020); `check --deploy` solo W005 y W021; `aplicacion_lista` en la consola, 1,08 y 0,20 s (del proceso de la consola, no del worker). **Consola, después:** lectura del arranque: `Starting uWSGI`, **`aplicacion_lista=0.33s`** y **`ready_in=2s`**, una de cada una, también después de abrir las pantallas; las tres con el mismo prefijo de hora. El comando de `arranque-en-frio.md`, sección 5, salió **vacío** (causa desconocida); funcionó uno simplificado del desarrollador y la sección se reemplazó el mismo día. Conteo de errores a las 13:34:03 UTC, después de usar las pantallas: 0 coincidencias; `error.log` sin entradas posteriores a las 13:12:48 UTC (la última, 13:08:17 UTC, es la rotación del respaldo); los 16 `OSError: write error` desde el 2026-10-28 no cambiaron (AUD-04-004). **Dicho:** inicio de sesión, panel, listado y detalle de pedido sin 500. **No consta:** suite sobre la etiqueta (no la corrió el desarrollador; 529, `OK (expected failures=3)` es del agente en local), `CUMPLE D2` del respaldo. **Desde aquí, el destino de retroceso del despliegue siguiente es `v5.1-arranque-medido`** (previo `v14.4-fecha-entrega`; sin estáticos que deshacer) |
| 2026-12-01 14:11 (un solo «Starting uWSGI» a las 14:11:37, hora de Chile; 17:11:37 UTC; checkout a las 14:08; `DESDE_CL` 2026-12-01 14:10:23, antes del Reload) | `v5.2-consultas-por-fila` | `815a250` | 05-02 (saldos con la anotación `con_saldos` en estadísticas de pagos, detalle de pedido, detalle de pago y formulario de pago; `porcentaje_pagado` con enteros, AUD-02-025, **excepción explícita a RDA-007: dos propósitos, retroceso todo-o-nada**; partida y retroceso `v5.1-arranque-medido`, `c16bc90`); **sin migraciones, `pip` ni `collectstatic`**; diff `v5.1…v5.2` sin `requirements.txt`, migraciones, estáticos, `settings.py` ni `admin.py` [consola]. Procedimiento: [evidencia-05-02](../../_planificacion/10_epicas/epica-05-rendimiento/evidencia-05-rendimiento/evidencia-05-02.md) | `15AE45C8CA26…ECAB0` (`respaldo_01-12-2026_14-05-14.sql`, 1.615.359 bytes, `VÁLIDO` 20 de 20, código 0; tomado a las 14:05 con `v5.1` activo, **antes del checkout** de las 14:08) [consola]. **No consta `CUMPLE D2`:** no se corrió `revisar_volcado_d2.py` | Correcto, sin retroceso. **Consola, antes del Reload:** `git describe` `v5.1-arranque-medido` → `v5.2-consultas-por-fila`; árbol limpio; diff de `requirements.txt`, migraciones y estáticos vacío; `migrate --plan` sin operaciones (más `mysql.W002`, conocida: AUD-02-020); `check --deploy` solo W005 y W021. **Consola, después:** `aplicacion_lista=0.60s` y `ready_in=2s`, una de cada una (0,33 s en la 05-01 con el mismo `ready_in`: ruido de arranque [inferido]). Conteos de errores a las 17:13:41 y 17:26:37 UTC: 0 y 0 coincidencias; `error.log` sin entradas posteriores a las 17:11:37 UTC (la última, 17:05:16 UTC, es la rotación de un respaldo antiguo). **Dicho:** estadísticas de pagos, detalle de pedido, detalle de pago e «Ingresar pago» sin 500 y con las mismas cifras anotadas antes del Reload. **No consta:** «Editar pago» en producción; `CUMPLE D2` del respaldo. Suite local del desarrollador: 538, `OK (expected failures=2)` [consola]. **Desde aquí, el destino de retroceso del despliegue siguiente es `v5.2-consultas-por-fila`** (previo `v5.1-arranque-medido`; sin estáticos que deshacer) |
| 2026-12-01 20:14 (un solo «Starting uWSGI» a las 20:14:07, hora de Chile; 23:14:07 UTC; checkout a las 20:12) | `v14.5-abono-edicion` | `a9c2c93` (etiqueta anotada, objeto `40ad407e60c0…`) | 14-06 (abono al editar un pedido, AUD-05-037; partida y retroceso `v5.2-consultas-por-fila`, `815a250`); **sin migraciones ni `pip`, con `collectstatic`** (`1 static file copied, 132 unmodified`; en `pedidos/static` solo `index.js`, +12); diff de `requirements.txt`, migraciones, `models.py` y `settings.py` vacío; la etiqueta trae también la 05-07 (`scripts/diagnostico/tiempo_pdf_cotizacion.py` y su prueba), sin efecto en producción [PA]. Procedimiento: [evidencia-14-06](../../_planificacion/10_epicas/epica-14-mantenimiento/evidencia-14-mantenimiento/evidencia-14-06.md) | `42a4efedf560…9776` (`respaldo_01-12-2026_20-08-25.sql`, 1.617.946 bytes, `VÁLIDO` 20 de 20, código 0; 5 min 42 s antes del reinicio; rotación en `error.log` a las 23:08:26 UTC, 20:08:26 en Chile) [local, PA]. **No informado:** `CUMPLE D2` | Correcto, sin retroceso. **Consola, antes:** `describe` `v5.2-consultas-por-fila` (la 14-06 decía `v5.1-arranque-medido`: dato desactualizado, corregido); `git fetch` `815a250..a9c2c93`; `git status --short` vacío; `migrate --plan` sin operaciones (más `mysql.W002`); `check --deploy` solo W005 y W021 [PA]. **Consola, después:** un solo `Starting uWSGI` (20:14:07), `ready in 1 seconds`; 0 coincidencias de error a las 20:28 y a las 20:38; ningún `nivel=ERROR` ni `WARNING` desde el arranque [PA]; dos equipos bajaron el `index.js` nuevo (20:15:55 y 20:20:10, `200` y luego `304`) [PA]. **Uso real:** pedido #1104 con abono inicial, 20:16:46 [PA]; rondas de prueba con residuos ninguno [PA]. **Dicho:** pantallas del día 0 (creación con abono, «Ingresar Pago», edición sin «Monto a Abonar»); aviso al dueño a las 20:30, posterior al reinicio (desviación frente a RDA-007). **No consta:** otros equipos del dueño, Ctrl+F5 del dueño, una edición real con el código nuevo, la revisión previa en la réplica. Pruebas previas: 557, `OK (expected failures=2)` (1.069 s, local) [local]. Detalle en [bitacora-14-06-cierre](../../_planificacion/99_bitacora/epica-14-mantenimiento/bitacora-14-06-cierre.md). **Desde aquí, el destino de retroceso del despliegue siguiente es `v14.5-abono-edicion`** (previo `v5.2-consultas-por-fila`) |
| 2026-12-03 20:55 (un solo «Starting uWSGI» a las 20:55:03, hora de Chile; checkout hacia las 20:53) | `v6.1-fechas-locales` | `83b7988` | 06-01 (fechas de Chile en lugar de UTC, una fila de métricas por día de Chile en el panel, gráfico anual sin `TruncMonth`, órdenes `mantencion_diaria` y `limpiar_historial_bd`; AUD-02-003, AUD-01-006 y AUD-02-007; partida y retroceso `v14.5-abono-edicion`, `a9c2c93`); **sin migraciones, `pip` ni `collectstatic`**; diff de la etiqueta de 12 archivos (+937 −49), con el hook de `.env`, `AGENTS.md` y dos archivos de la 14-07 (`75113ce`, `10f7717`) sin efecto en el servidor. Procedimiento: 3.19 | `1e7eefdaf058…5677` (`respaldo_03-12-2026_20-44-38.sql`, 1.635.979 bytes, `VÁLIDO` 20 de 20, `CUMPLE D2`, código 0; tomado con `v14.5` activo, **antes del checkout**: rotación en `server.log` a las 20:44:39) [consola] | Correcto, sin retroceso. **Consola, antes del Reload:** diff de `requirements.txt`, migraciones y estáticos vacío; `migrate --plan` sin operaciones; `check --deploy` solo W005 y W021. **Consola, limpieza:** ensayo 229 filas, 144 días de Chile, 85 sobrantes (igual a la réplica); real: borradas 85, quedan 144; reconteo 144/144/0 (~21:01); CPU 0,53 s y 0,63 s (user+sys), `mantencion_diaria` 0,01 s. **Dicho (día 0):** panel (2 veces), trabajo semanal, estadísticas de pedidos (gráfico con datos) y de pagos sin errores; «Nueva cotización» a las 21:06 con la fecha de hoy. **Consola, registro:** 5 `ERROR` (`OSError: write error`), todos anteriores al Reload (el último, 15:01:02), contados a las 21:03:52 (la hora de `server.log` coincidió con la consola en UTC, 00:03: Chile en UTC−3). **Chequeo posterior, ~21:34 de Chile** (00:34 UTC en la consola; después del último uso del navegador, a las 21:06): `limpiar_historial_bd` 144 filas, 144 días, 0 sobrantes, y 5 `ERROR`, igual que antes. **No consta:** la hora de las dos visitas al panel y el `git describe` posterior al checkout. **Pendiente (`PENDIENTE_DESARROLLADOR`):** el conteo del 2026-12-04 (145 filas esperadas). Pruebas previas: 592, `OK`, sin fallos esperados, 571,9 s (en local). **Desde aquí, el destino de retroceso del despliegue siguiente es `v6.1-fechas-locales`** (previo `v14.5-abono-edicion`; sin estáticos que deshacer) |
| 2026-12-04 15:24 (un solo «Starting uWSGI» a las 15:24:54, hora de Chile; checkout a las 15:22; el desarrollador anotó el Reload a las 15:25, hora aproximada del clic) | `v6.2-mantencion-diaria` | `652f096` (etiqueta anotada, objeto `9e3d960`) | 06-02 (orden de mantención diaria: orquestación métricas → purga → respaldo en la primera visita del día al panel, RDA-026; `mantencion_diaria` con `--forzar-respaldo`; `estadisticas_bd` sin escritura; tope del volcado de 15 s y umbral de la primera visita de 5 s; partida y retroceso `v6.1-fechas-locales`, `83b7988`); **sin migraciones, `pip` ni `collectstatic`**; diff `v6.1…v6.2` de 12 archivos de código (+1.494 −43), sin cambios en `requirements.txt`, migraciones ni estáticos [consola]. Procedimiento: [evidencia-06-02](../../_planificacion/10_epicas/epica-06-mantencion-respaldos/evidencia-06-mantencion-respaldos/evidencia-06-02.md) | `respaldo_04-12-2026_15-12-24.sql` (botón de la aplicación; 1.634.826 bytes, `VÁLIDO` 20 de 20; tomado a las 15:12 con `v6.1` activo, **antes del checkout** de las 15:22) [consola]. **No consta:** su SHA-256, `CUMPLE D2` y el código de salida | Correcto, sin retroceso. **Consola, antes del Reload:** `showmigrations pedidos` `0001` a `0012` todas `[X]`; `migrate --plan` sin operaciones (más `mysql.W002`, conocida: AUD-02-020, anterior a esta versión); `check --deploy` solo W005 y W021. **Consola, después:** un solo `Starting uWSGI` (15:24:54), sin trazas; `nivel=ERROR` en `server.log`: 5 antes y 5 después. **Día 0, consola:** `limpiar_historial_bd` (ensayo) 145 filas, 145 días de Chile, 0 sobrantes (cierra F3 de la 06-01); `mantencion_diaria --forzar-respaldo` a las 15:30: `metricas` «no corresponde hoy», `purga` 0 eventos en 0,13 s, `respaldo` `respaldo_04-12-2026_15-30-22.sql` en 2,49 s (tope 15 s), total 2,86 s, CPU 0,07 s; verificado: `VÁLIDO` 20 de 20, código 0, 1.634.952 bytes, SHA-256 `8fad0e7e39c0…d269` (**no consta** `CUMPLE D2`). **Rotación:** quedaron 5 respaldos (03-12 ×2, 04-12 ×3) y el directorio `tmp`; se perdieron los dos del 01-12 (**riesgo R3 materializado**, aceptado hasta la 06-03). **Dicho:** «Estadísticas» sin escribir; panel dos veces sin fila ni respaldo nuevos (la fila de hoy ya existía, así que la mantención no corre sola el día del despliegue); pedidos, cotizaciones y clientes abren bien; conteo tras el uso del navegador: 145 filas, 5 respaldos y 5 errores. Pruebas previas: 671, `OK` (en local); `makemigrations`: sin cambios. **Hallazgos (registro de pendientes):** la orden manual no escribe en `server.log` (la consola es otro proceso); `fin; tiempo 2.86 s` salió dos veces en la corrida forzada; `tmp` de `backups/` es del 19-11 [inferido por la fecha]. **No consta:** la hora de las visitas al panel y la salida completa de la consola. **Pendiente (`[consola pendiente]`, 2026-12-05):** la primera visita automática real (146 filas, 5 respaldos y 5 `ERROR` esperados): la 06-02 sigue `En revisión` hasta verla. **Desde aquí, el destino de retroceso del despliegue siguiente es `v6.2-mantencion-diaria`** (previo `v6.1-fechas-locales`; sin estáticos que deshacer) |
| 2026-12-05 18:57 (reinicio efectivo a las 18:57:14, `Starting uWSGI`, hora de Chile) | `v6.3-gestion-disco` | `25bfdee` | 06-03 (rotación de respaldos en dos cajones y orden `medir_disco` de solo lectura, RDA-027; AUD-02-019; partida y retroceso `v6.2-mantencion-diaria`, `652f096`); **sin migraciones, `pip` ni `collectstatic`** (cambia el texto de un tooltip de una plantilla); sin cambios de `requirements.txt` ni de estáticos [consola]. Procedimiento: [evidencia-06-03](../../_planificacion/10_epicas/epica-06-mantencion-respaldos/evidencia-06-mantencion-respaldos/evidencia-06-03.md) | `respaldo_05-12-2026_18-55-11.sql` (`VÁLIDO`; generado con `v6.2`, **antes del checkout**). **No constan** su SHA-256, su tamaño ni `CUMPLE D2`. **Resguardo de R1:** `respaldo_03-12-2026_12-24-22.sql` (el más antiguo de los 5, que la rotación vieja empujó fuera), descargado y `VÁLIDO`, código 0 [consola] | Correcto, sin retroceso. **PC:** 751 pruebas `OK` (1 omitida); `makemigrations --check --dry-run` sin cambios. **Consola, antes:** `migrate --plan` sin operaciones (más `mysql.W002`: conocida, AUD-02-020, anterior a esta versión); `check --deploy` solo W005 y W021. **Después:** pantallas OK y el tooltip de «Emergencia» dice «rotación de respaldos»; `medir_disco` 11 corridas, de 0,047 a 0,363 s, todas completas (tope de 2,0 s validado), nivel normal (40,2 % y 40,6 %); panel = `du -sk ~` = 212.484 KiB (207,5 MiB) y estimado de la orden 206,1 → diferencia 1,4 MiB (1,5 tras los respaldos): menos de 2 MiB, **sin recalibrar la base fija**, que efectivamente subió 1,4 MiB en horas (causa no informada). **Rotación 1** (`mantencion_diaria --forzar-respaldo`, 19:08:33): 6 respaldos, ninguno borrado; el `03-12_20-44-38` lo protege el cajón 2 (corte del 01-12). **Rotación 2** (botón, 19:09:23, usuario 1): borró el `04-12_12-21-17` y conservó el `03-12` del cajón 2; con `v6.2` se habría borrado el `03-12`; `VÁLIDO`. Evento `respaldo_generado` del forzado con usuario `None` y «Origen: mantencion_diaria»; `HistorialBD` 146 filas antes y después. **Mantención forzada:** 5,14 s (volcado 4,88 s) con `WARNING` por pasar el umbral de 5 s; tope de 15 s holgado; CPU del día 13,19 s de 100. **No consta:** las listas de `ls -l backups/` antes y después ni si coincidieron con la vista previa; el SHA-256 de los respaldos; el ancho y el modo de las pantallas. **Pendientes no bloqueantes:** ~~primera rotación automática y tiempo de la primera visita del 2026-12-15 (riesgo de pasar 5 s)~~ **(2026-12-15, [dicho]; [evidencia-06-04](../../_planificacion/10_epicas/epica-06-mantencion-respaldos/evidencia-06-mantencion-respaldos/evidencia-06-04.md), paso 11) la mantención de ese día duró 3,45 s, bajo el umbral de 5 s y sin `WARNING`; no se midió el tiempo de la petición del panel y no consta qué dejó la rotación (no se pegó el `ls -l backups/`)**; `mysql.W002`; recalibrar la base fija en el próximo despliegue si la diferencia pasa de 2 MiB. **Retroceso a `v6.2-mantencion-diaria` (aviso R2):** la rotación vieja conserva solo los 5 más recientes por fecha de modificación y, **en su primer respaldo, borrará los archivos del cajón 2** (el `03-12_20-44-38` y cualquier otro protegido por un corte): descarga y verifica antes los que quieras conservar. Un borrado ya hecho no se revierte con el código. Pruebas previas: 751, `OK` (1 omitida; local). **Desde aquí, el destino de retroceso del despliegue siguiente es `v6.3-gestion-disco`** (previo `v6.2-mantencion-diaria`; sin estáticos que deshacer) |
| 2026-12-06 ~21:49 (Reload hacia las 21:49, hora de Chile, **aproximada** [dicho]; **sin línea `Starting uWSGI` que lo confirme**: el log no registra el Reload; se probó con la pantalla nueva) | `v6.4-modulo-bd` (etiqueta anotada) | `21de5e8` (objeto de la etiqueta `c5fcd08`; commits de código: `bd278b4` B, `a4cbfa3` A, `0a33eea` C) | 06-04 (rediseño del módulo de base de datos: pantalla «Estadísticas BD» con disco, último respaldo por la fecha del nombre, última mantención y crecimiento mensual; orden `contar_duplicados` de solo lectura; lista de respaldos con origen y rotación y **descarga de `respaldo_` y `emergencia_` por GET solo para superusuario**; RDA-028; partida y retroceso `v6.3-gestion-disco`, `25bfdee`); **sin migraciones, `pip` ni `collectstatic`** (**comprobado:** los tres `diff --stat` entre `v6.3-gestion-disco` y `v6.4-modulo-bd` sobre `requirements.txt`, `pedidos/static` y `pedidos/migrations` salen vacíos [dicho; medido por el agente en local]; el commit de la etiqueta agrega además `AGENTS.md`, 4 inserciones y 2 eliminaciones, un documento sin efecto en el servidor [medido por el agente]). Procedimiento, con los comandos exactos del día 0: [evidencia-06-04](../../_planificacion/10_epicas/epica-06-mantencion-respaldos/evidencia-06-mantencion-respaldos/evidencia-06-04.md) | `respaldo_06-12-2026_21-02-20.sql` (1.636.192 bytes, SHA-256 `1f517c36…`, `VÁLIDO`) [dicho]; por la hora (21:02) es anterior al Reload de las 21:49 [inferido]. **No informados:** código, tablas y `CUMPLE D2`. `backups/` quedó con 6 respaldos | Correcto, sin retroceso [inferido: no se informó ningún retroceso y la 06-04 se cierra `Terminada`]. **PC:** `check --deploy` con `W004`, `W008`, `W009`, `W012` y `W016` (no cuentan: el que cuenta es el del servidor); suite y `makemigrations`: no informados. **Servidor, antes del Reload:** diff de `requirements.txt`, estáticos y migraciones vacío; `check --deploy` solo `W005` y `W021`; `nivel=ERROR` 5 (`OSError: write error`, del 30-11 al 03-12); `migrate --plan`: salida literal no informada. **Después:** `nivel=ERROR` 5, igual que antes; CPU del día 13,64 s de 100 [dicho]. **Día 0:** cinco aperturas de «Estadísticas BD» de 287 a 686 ms, «Medido en» de 0,004 a 0,013 s, **umbral fijado en 1,0 s** (ninguna apertura lo pasa), 40,6 % estimado (207,6 MiB); panel 210,3 MB (41 %), `du -sk ~` 215.328 KiB, **+2,66 MiB: pasa de 2 y la base fija nueva, 207.939.351 B, queda sin aplicar** hasta el próximo cambio de `disco.py`; descarga de `respaldo_03-12-2026_20-44-38.sql` con el **mismo SHA-256 en servidor y PC** (`1e7eefda…`, 1.635.979 bytes, `VÁLIDO`), tres URL inválidas con 404 y sin sesión redirige al acceso; 1 superusuario; `contar_duplicados`: 1.090 pedidos, 1 grupo de 2, consulta de 0,082 s (después, con la autorización del cliente, el desarrollador borró un pedido del grupo: 1.089, un conteo nuevo da 0 grupos). **No informados:** los pasos 5 y 6 de la evidencia (último respaldo y última mantención), el reparto de la rotación, la huella de `ls -l` y de eventos de la descarga, `emergencia_` y `real/user/sys` de `contar_duplicados`. **No medido:** el tiempo de una descarga. **Pendientes no bloqueantes:** ~~la primera mantención automática de un día 1 o 15 y su tiempo (2026-12-15)~~ **(2026-12-15, [dicho]; [evidencia-06-04](../../_planificacion/10_epicas/epica-06-mantencion-respaldos/evidencia-06-mantencion-respaldos/evidencia-06-04.md), paso 11) la mantención automática ocurrió (3,45 s, sin `WARNING`, respaldo con origen «Mantención diaria»); el tiempo de la petición del panel no se midió**, `mysql.W002` (06-05) y un `respaldar_bd` de 1,00 s en una sola medición. Pruebas previas: 875 `OK` (2 omitidas; local). **Retroceso a `v6.3-gestion-disco` (`25bfdee`), `retroceso.md`, caso 1** (sin migraciones ni estáticos; **no hay datos que deshacer**: la iteración no escribe). Se retrocede ante un 5xx en `estadisticas_bd`, `respaldar_bd` o el panel, ante una medición que no se recupera con la escalera de la iteración y, **de inmediato**, ante **cualquier 200 de la descarga con un nombre que no esté en `backups/`**. Retroceso **parcial** (un bloque): `git revert` del commit del bloque y un despliegue nuevo con otra etiqueta; no es instantáneo. Al volver a `v6.3` se pierden la descarga, la pantalla nueva y `contar_duplicados`, y **vuelve el texto falso «últimos 5 archivos»** de «Respaldar BD»; no se pierde ningún dato ni respaldo, y la rotación (la de `v6.3`) no cambia. Retroceder no deshace una descarga ya hecha: el volcado ya está en el PC y se rige por `respaldo.md`. **Desde aquí, el destino de retroceso del despliegue siguiente es `v6.4-modulo-bd`** (previo `v6.3-gestion-disco`; sin estáticos que deshacer) |
| 2026-12-15 ~11:44 (un solo «Starting uWSGI» a las 11:44:14, hora de Chile; checkout hacia las 11:39) [dicho] | `v7.1-vistas-modulos` (etiqueta anotada) | `4daabd0` (objeto de la etiqueta `5d6d268`; es el `HEAD` local) [dicho; etiqueta, objeto y commit medidos por el agente en local] | 07-01 (modularización de las vistas: `pedidos/views.py` pasa al paquete `pedidos/views/`, un módulo por dominio más `comun.py`; refactorización pura, RDA-015; partida y retroceso `v6.4-modulo-bd`, `21de5e8`); **sin migraciones, `pip` ni `collectstatic`** (**comprobado:** los diffs de `requirements.txt`, `pedidos/static` y `pedidos/migrations` entre `v6.4-modulo-bd` y `v7.1-vistas-modulos` salen vacíos [dicho; medido por el agente en local]); la etiqueta trae 16 commits desde `v6.4-modulo-bd`, ninguno de la Épica 14 (D4 no se materializó), y fuera de las vistas y las pruebas solo cambian `AGENTS.md` y dos comentarios (la plantilla `respaldar_bd.html` y el encabezado de `tiempo_pdf_cotizacion.py`) [medido por el agente]. Procedimiento: 3.20 | No aplica (la iteración no cambia esquema ni datos y no lo exigía). El respaldo más reciente que consta es `respaldo_15-12-2026_10-12-56.sql` (mantención del día 15, 10:12:56; anterior al checkout [derivado]); su verificación **no se informó** | Correcto, sin retroceso [inferido: no se informó ningún retroceso y la 07-01 se cierra `Terminada`]. **Servidor, antes del Reload:** diffs de `requirements.txt`, estáticos y migraciones vacíos; `migrate --plan` sin operaciones; `check --deploy` solo `W005` y `W021`; `pedidos.views` carga desde `pedidos/views/__init__.py`; ~~`git describe --tags` y `git status --short`: **no informados**~~ **(corregido el 2026-12-15, [consola])** `git status --short` vacío antes y después del checkout; `git describe --tags` = `v6.4-modulo-bd` antes y `v7.1-vistas-modulos` después. **`importtime`** (una corrida): `pedidos.views` **56.065 µs acumulados (56,1 ms)**, con `panel` en 36.559 µs y el resto en ≈ 19 ms; local, 14,7 ms antes y 19,9 ms después. **Ningún módulo pasa de 50 ms (cumple la iteración); la suma del paquete sí (no cumple la lectura de 3.20 B.4 del 2026-12-07, ya alineada): salvedad.** El umbral viene de medidas locales; no consta una medición de producción anterior. **Arranque:** un solo `Starting uWSGI`, `ready_in=2s`, `aplicacion_lista=0,56 s`; arranques previos sin despliegue: 0,49 s (12-09), 0,60 s (12-13) y 0,69 s (12-14); la referencia de 0,33 s del 12-01 era una sola muestra y quedó vieja (ver `arranque-en-frio.md`, 2.5). **Después:** sin errores en acceso, panel, listado y detalle de un pedido, una cotización, pagos, estadísticas, «Estadísticas BD», «Respaldar BD», una dirección inexistente (404) y `robots.txt` [dicho; ~~no se informó cuáles pantallas~~ lista corregida el 2026-12-15]; **0** líneas con un submódulo en `registrador=`; `nivel=ERROR` **6 antes y 6 después** (el sexto es del 2026-12-14 13:32:23, `OSError: write error`, el mismo tipo, anterior al despliegue; los cinco anteriores son los del 12-06); CPU de la consola **0,00 s «antes»** (no cuadra con las consolas previas) y **8,49 s «después»**, sin explicar. **Rotación del 15-12:** el log dice `Respaldo antiguo eliminado: …backups/respaldo_04-1…` (línea cortada, archivo sin identificar): evidencia parcial de la salvedad de la 06-03, que **no se cierra**. **«Run until»:** renovada el 2026-12-15, quedó 2027-01-15 [dicho]. Pruebas previas: 883, `OK` (2 omitidas; local). **Pendientes no bloqueantes:** salvedad del `importtime`, rotación sin identificar, contador de CPU y base fija (`BASE_FIJA_BYTES`, sin aplicar: la 07-01 no toca `disco.py`). Retroceso a `v6.4-modulo-bd`, `retroceso.md`, caso 1 (sin migraciones ni estáticos; no hay datos que deshacer). **Desde aquí, el destino de retroceso del despliegue siguiente es `v7.1-vistas-modulos`** (previo `v6.4-modulo-bd`; sin estáticos que deshacer) |
| 2026-12-16 08:58 (un solo «Starting uWSGI» a las 08:58:57, hora de Chile, según `server.log` [consola]; se dijo ~08:50, vale el registro; checkout a las 08:57 [dicho]) | `v7.2-servicios-selectores` (etiqueta anotada) | `87b7369` (objeto de la etiqueta `17a94ec`; es el `HEAD` local) [dicho; etiqueta, objeto y commit medidos por el agente en local] | 07-02, bloques A a E (capa de servicios y selectores: lo que escribe pasa a `pedidos/services/` y lo que lee, a `pedidos/selectors/`; `pedidos/consultas.py` eliminado; refactorización pura, RDA-015; partida y retroceso `v7.1-vistas-modulos`, `4daabd0`); **sin migraciones, `pip` ni `collectstatic`** (**comprobado:** los diffs de `requirements.txt`, `pedidos/static` y `pedidos/migrations` entre `v7.1-vistas-modulos` y `v7.2-servicios-selectores` salen vacíos [dicho; medido por el agente en local]); la etiqueta trae 11 commits desde `v7.1-vistas-modulos`, ninguno de una iteración de la Épica 14 (el único cuyo mensaje nombra esa épica es el que registra las decisiones de la 07-02) y, fuera de `pedidos/`, `docs/` y `_planificacion/`, solo cambian `.claude/*`, `AGENTS.md` y `DESIGN.md`, sin efecto en el servidor [medido por el agente]; el bloque F (AUD-02-015) **no viaja**. Procedimiento: 3.21 | No exigido (no cambia esquema ni datos). El más reciente que consta es el de la mantención del día 15, `respaldo_15-12-2026_10-12-56.sql`, anterior al checkout [derivado de la fila de la 07-01]; su verificación **no se informó** | ~~**En curso: bloques A a E Terminados y verificados en producción (v7.2, 2026-12-16); falta el bloque F (`v7.3-cantidades-decimal`).** La 07-02 incluye el bloque F: **NO pasa a `Terminada`.**~~ **(2026-12-16, tarde) Superado: el bloque F se desplegó como `v7.3-cantidades-decimal` (fila siguiente) y la 07-02 pasó a `Terminada`.** ~~**Desplegada; día 0 hecho en lecturas; falta la primera escritura real, y hasta entonces la 07-02 NO pasa a `Terminada`.**~~ Sin retroceso [inferido: no se informó ninguno]. **PC [dicho]:** 1.039 pruebas `OK` y 2 omitidas (1.248,7 s); `makemigrations --check --dry-run` sin cambios; `check --deploy` con `DEBUG=False`: `W004`, `W008`, `W009`, `W012` y `W016` (no cuentan: el que cuenta es el del servidor). **Servidor, antes del Reload:** `git status --short` y los tres diffs vacíos [dicho]; ~~**no informados:** `git describe --tags`, `migrate --plan`, `check --deploy` del servidor y `ready_in`.~~ **(Corregido el 2026-12-16, 12:01 [consola])** `git describe --tags` = `v7.2-servicios-selectores`, `git status --short` vacío y `HEAD` `87b7369`; `check --deploy` del servidor solo `W005` y `W021`; `ready_in=2s` del Reload. **Sigue no informado:** `migrate --plan`. **`importtime`** (tres corridas antes y tres después, misma consola y mismo día, D10 [consola]; acumulado de `pedidos.views`): **antes** 42.223 / 14.452 / 13.747 µs (mediana 14.452); **después** 356.592 / 34.407 / 31.138 µs (mediana 34.407); `pedidos.forms`, mediana 7.861 antes y 7.176 después (sin cambio). **Aumento de +20,0 ms** (14,5 → 34,4 ms), frente a +6,5 ms en local; ~~que por el factor ≈ 2,8 de la 07-01 daba ≈ 18 ms [derivado]: del mismo orden que lo esperado~~ **(corregido el 2026-12-16: el «≈ 18 ms esperado» no tenía base:** el factor 2,8 salió de una sola corrida fría de la 07-01 y la mediana de `v7.1` en el servidor hoy es 14,5 ms, menor que la local, 23,4 ms; el +20,0 ms equivale a ≈ 1,8 ms por módulo nuevo (11) contra ≈ 0,6 ms en local [inferido]; **la 07-03 sumará módulos y habrá que medirlo**), **no bloquea (D10) y se avisa** (`AGENTS.md`, sección 11); que la primera corrida de «después» (356,6 ms) compile los `.pyc` nuevos es [inferido]. **Salvedad de la 07-01 sin cerrar:** la serie «antes» de hoy, con la misma versión que midió 56,1 ms en una corrida, da una mediana de 14,5 ms (su primera corrida, 42,2 ms): los 56,1 ms no se reprodujeron; que fueran una primera corrida fría es [inferido]. **Arranque:** un solo `Starting uWSGI` a las 08:58:57; `aplicacion_lista` **0,28 s**, la cifra más baja de las siete medidas (rango anterior 0,33 a 0,69 s; caché tibia [inferido]; no se atribuye a la 07-02). **Pantallas, sin error y sin crear ni borrar** [dicho]: panel, lista y detalle de pedido, de cotización y de pago, estadísticas de pedidos y de pagos, trabajo semanal y las dos de la base de datos; en la réplica, el panel y las tres de la base de datos, sin error [dicho]. **`registrador=`** desde las 08:58:38: 1 `pedidos.apps` y 5 `pedidos.mantencion` (la mantención diaria [inferido]); **ninguna** de `pedidos.views`, `django.request`, `pedidos.services` ni `pedidos.selectors` (se cumple que ninguna diga `services` ni `selectors`; ~~que las líneas de la aplicación sigan diciendo `pedidos.views` no se ejercitó: ninguna vista registró~~ **(corregido, 12:01 [consola]: sigue 0 desde el Reload, también tras la primera escritura real; las dos creaciones exitosas no dejaron línea [inferido: las vistas solo registran rechazos y errores]. La expectativa de ver `pedidos.views` era errónea; esa mitad del criterio solo se vería en un rechazo)**). **`nivel=ERROR`: 27 antes y 27 después** (25-10 al 15-12): 25 con `registrador=root`, 1 `django.request` y 1 `pedidos.decorators` (`TemplateDoesNotExist`), estos dos del 25-10; **no es comparable con el «6 y 6» de la 07-01**, que contó solo el archivo vigente (30-11 al 14-12): hoy se sumaron los rotados (20, del 25-10 al 18-11) y 1 del 15-12 posterior a aquel conteo [inferido]; ~~tipo de los `root`: no visto~~ **(12:01 [consola]) los errores del 14-12 (13:32:23) y del 15-12 (17:04:08) son `OSError: write error`, `registrador=root`, anteriores al Reload (AUD-04-004); los otros 23 `root` no se vieron**; **tras la primera escritura real, 27 en total y 0 desde el Reload**. CPU de la consola: 0,00 s al inicio y 4,73 s (4 %) tras las consolas [dicho]. **Primera escritura real (12:01 [consola]):** 2 eventos `pedido_creado` desde el Reload (11:41:02 y 11:59:25, hora de Chile), 2 pedidos con `fecha_solicitud` desde el Reload, 1 pago (probablemente el abono de una de las creaciones [inferido]; sin evento de pago aparte) y 0 cotizaciones; `nivel=ERROR` 27 en total y **0 desde el Reload**; un solo `Starting uWSGI`. El desarrollador dijo haber visto 3 pedidos nuevos [dicho]: solo 2 constan y no se concilia. **Observado en producción:** `crear_pedido`, dos veces, con su evento. ~~**No observado:** editar, eliminar, duplicar, cambiar estado, conversión de cotización y pagos sueltos (los cubren solo las pruebas).~~ **(2026-12-16, tarde [consola])** después se observaron también cambiar estado (15 `pedido_estado_cambiado` en el día), eliminar un pedido (1, a las 16:45:29) y un pago suelto (1 `pago_registrado`); **sigue sin observar:** editar, duplicar, convertir una cotización y una cotización con decimales. **Pendientes no bloqueantes del despliegue:** ~~la primera escritura real; el tipo del error `root` del 15-12~~ **(cerrados el 2026-12-16: la escritura ocurrió sin error; el del 15-12 es un `OSError: write error`)**; el tipo de los otros 23 `root`, no visto; «Run until» **2027-01-15**: el día 0 cierra antes o se renueva. Pruebas previas: 1.039, `OK` (2 omitidas; local). **Retroceso a `v7.1-vistas-modulos` (`4daabd0`), `retroceso.md`, caso 1** (sin migraciones ni estáticos; no hay datos que deshacer; `pedidos/services/` y `pedidos/selectors/` con solo `__pycache__/` no rompen nada). Se retrocede ante un 5xx en una pantalla, una línea `registrador=` con `services` o `selectors`, o un `nivel=ERROR` nuevo tras la primera escritura. **Desde aquí, el destino de retroceso del despliegue siguiente es `v7.2-servicios-selectores`** (previo `v7.1-vistas-modulos`; sin estáticos que deshacer) |
| 2026-12-16 16:36 (Reload a las 16:36:30, hora de Chile, según `server.log` [consola]; un solo «Starting uWSGI») | `v7.3-cantidades-decimal` (etiqueta anotada) | `50493a9` (objeto de la etiqueta `e2ba7da`) [dicho; etiqueta, objeto y commit medidos por el agente en local] | 07-02, bloque F (AUD-02-015: la cantidad de un ítem de pedido o de cotización se convierte con `a_decimal`, con `Decimal` y sin `float`, en `pedidos/services/items.py`; partida y retroceso `v7.2-servicios-selectores`, `87b7369`); **sin migraciones, `pip` ni `collectstatic`** (**comprobado:** los diffs de `requirements.txt`, `pedidos/static` y `pedidos/migrations` entre `v7.2-servicios-selectores` y `v7.3-cantidades-decimal` salen vacíos [medido por el agente en local]); el diff de código dentro de `pedidos/` son 4 archivos (+269 −6), igual en el PC y en el servidor [dicho; coincide con lo medido]; la etiqueta trae 3 commits desde `v7.2-servicios-selectores` y, fuera de `pedidos/`, solo cambian documentos de `docs/` y `_planificacion/` [medido por el agente]. Procedimiento: 3.22 | No exigido (no cambia esquema ni datos). No se informó el respaldo más reciente | **Correcto, sin retroceso** [inferido: no se informó ninguno]. **La 07-02 pasa a `Terminada` (2026-12-16).** **PC [dicho]:** 1.055 pruebas `OK`, 2 omitidas, 905 s; `check --deploy` con `W004`, `W008`, `W009`, `W012` y `W016` (no cuentan). **Servidor:** `check --deploy` solo `W005` y `W021` [consola]. **Arranque:** un solo `Starting uWSGI` a las 16:36:30; `aplicacion_lista` **0,48 s** (`v7.2`: 0,28 s) y `ready_in=1s` (`v7.2`: 2 s); consolas de 0,17 a 0,35 s; dentro del rango de los arranques anteriores, ruido [inferido]. **Errores:** `nivel=ERROR` 27 antes y 27 después, **0 desde el Reload**; el único registrador desde el Reload es `pedidos.apps` [consola]. **Pantallas sin errores** [dicho]: panel, lista y detalle de pedido y de cotización, trabajo semanal. **Primera escritura con decimales:** `pedido_creado` a las 16:40:48 y `1,125` quedó en `1,13` [consola]; el traspaso decía «1.3», que se lee como un tipeo [inferido]. **Primera observación de `eliminar_pedido`:** `pedido_eliminado` a las 16:45:29, el dueño borró el pedido de prueba [consola; dicho], sin errores. **Eventos del día (`v7.2` y `v7.3`):** 12 `pedido_creado`, 15 `pedido_estado_cambiado` y 1 `pago_registrado` [consola]. **CPU de la consola:** 4,73 s antes y 12,66 s después [dicho]; contador sin identificar. **Diferencia con 11 o más cifras significativas: aceptada por el desarrollador** [dicho]. **Sin observar en producción:** editar un pedido o una cotización, duplicar, convertir una cotización y una cotización con decimales; solo los cubren las pruebas. **No informados:** `git describe --tags` y `migrate --plan` del servidor, y el respaldo previo. Pruebas previas: 1.055, `OK` (2 omitidas; local). **Retroceso a `v7.2-servicios-selectores` (`87b7369`), `retroceso.md`, caso 1** (sin migraciones ni estáticos; no hay datos que deshacer: los ítems creados con la `v7.3` se leen igual con la `v7.2`). Se retrocede ante un 5xx al crear o editar un pedido o una cotización con una cantidad con decimales, un `nivel=ERROR` nuevo o una cantidad guardada distinta de la escrita (más allá de redondear a dos decimales). **Desde aquí, el destino de retroceso del despliegue siguiente es `v7.3-cantidades-decimal`** (previo `v7.2-servicios-selectores`; sin estáticos que deshacer) |
| 2026-12-16 23:58 (un solo «Starting uWSGI» a las 23:58:58, hora de Chile, según `server.log` [consola]) | `v7.4-modelos-dominio` (etiqueta anotada) | `55f49f7` (objeto de la etiqueta `e3a6f9c`) [dicho; etiqueta, objeto y commit medidos por el agente en local] | 07-03 (modelos por dominio: `pedidos/models.py` pasa al paquete `pedidos/models/`, seis módulos y un `__init__.py` que reexporta; refactorización pura, RDA-015; partida y retroceso `v7.3-cantidades-decimal`, `50493a9`); **sin migraciones, `pip` ni `collectstatic`**. Procedimiento: 3.23 | No aplica (no cambia el esquema ni los datos) | **Correcto, sin retroceso** [inferido: no se informó ninguno]. **La 07-03 pasa a `Terminada` (2026-12-17).** **PC [consola]:** 1.063 pruebas `OK`, 2 omitidas, 866 s; `makemigrations --check --dry-run` sin cambios; `check --deploy` con `W004`, `W008`, `W009`, `W012` y `W016` (no cuentan); 14 archivos fuera de `docs/` y `_planificacion/` (+657 −370: los 11 de `pedidos/`, `scripts/diagnostico/linea_base.sql` y dos de `.claude/`, sin efecto en el servidor) [verificado con `git diff` en local]; diffs de `requirements.txt`, `pedidos/migrations` y `pedidos/static` contra `v7.3-cantidades-decimal` vacíos [consola; verificado también con `git diff`]. **Servidor [consola]:** checkout limpio; `pedidos/` con 11 archivos (+652 −367), igual que en el PC; `makemigrations --check --dry-run` sin cambios y `showmigrations pedidos` con las 12 en `[X]`; `check --deploy` solo `W005` y `W021`. **Arranque:** un solo `Starting uWSGI` a las 23:58:58; `aplicacion_lista` **0,68 s** y `ready_in=2s` (referencia 0,28 a 0,69 s; `v7.3`: 0,48 s y 1 s): **borde alto, una sola muestra, sin causa atribuida** [consola]. **Medidas antes → después** (misma consola; medianas): `import_models` (7 corridas) 7,37 → 9,86 ms (**+2,5 ms, +34 %**; local +4,4 ms); `importtime` de `pedidos.views` (3 corridas) 29,9 → 30,8 ms y de `pedidos.forms` (control) 10,7 → 7,4 ms, dentro del ruido; los seis submódulos de modelos aparecen, con ≈ 97 ms en la primera corrida (compilar los `.pyc` [inferido]) y ≈ 10 a 15 ms después; el comando de `import_models` de 3.23 imprimió en el servidor. **Se avisa y no bloquea** (D6, `AGENTS.md`, sección 11). **Pantallas de lectura** del paso B.8 sin errores [dicho]. **`nivel=ERROR`:** 27 antes y 27 después, **0 desde el Reload** y 0 líneas con `pedidos.models` (revisado el 2026-12-17 a las 08:10:47, después de la prueba) [consola]. **Mantención del 2026-12-17, 00:01:43:** métricas y purga «hecho», respaldo «no corresponde hoy», 0,60 s y CPU 0,01 s [consola]. **Escrituras: ninguna operación real del negocio.** Solo una prueba del desarrollador (`pedido_creado` 08:06:08, `pedido_modificado` 08:07:11 y `pedido_eliminado` 08:07:28, de un cliente de prueba), que gastó un número de pedido visible [consola, dicho]. **Sin observar en producción con la `v7.4`:** duplicar, convertir una cotización, editar una cotización, registrar un pago y una cotización con decimales; solo los cubren las pruebas. **No informados:** `git describe --tags` del servidor, el contador de CPU de las consolas y el respaldo más reciente (no se exigía). Pruebas previas: 1.063, `OK` (2 omitidas; PC). **Retroceso a `v7.3-cantidades-decimal` (`50493a9`), `retroceso.md`, caso 1** (sin migraciones ni estáticos; no hay datos que deshacer; `pedidos/models/` con solo `__pycache__/` no rompe nada). Se retrocede ante una aplicación que no levanta, un 5xx, un `nivel=ERROR` nuevo o un `makemigrations --check` distinto de `No changes detected`. **Desde aquí, el destino de retroceso del despliegue siguiente es `v7.4-modelos-dominio`** (previo `v7.3-cantidades-decimal`; sin estáticos que deshacer) |
| 2026-12-17 12:26 (un solo «Starting uWSGI» a las 12:26:39, hora de Chile, según `server.log` [consola]) | `v7.5-deuda-tecnica-menor` (etiqueta anotada) | `472e5ee` (objeto de la etiqueta `d3b5e3f`) [consola; [verificado] con `git rev-parse` en local, solo lectura] | 07-04 (deuda técnica menor, última de la Épica 07: lista de clientes paginada, detalle del pedido en `pedidos/<n>/` con redirección permanente, admin en solo lectura, `PedidoForm` con `fields`, prueba de `estado_pago`; partida y retroceso `v7.4-modelos-dominio`); **sin migraciones, `pip` ni `collectstatic`** | No aplica (no cambia el esquema ni los datos) | **Correcto, sin retroceso** [inferido: no se usó ninguno]. **La 07-04 pasa a `Terminada` y la Épica 07 se cierra (2026-12-17); el cierre lo decidió el desarrollador** [dicho]. **PC [consola]:** 1.097 pruebas `OK`, 2 omitidas, 977,8 s; `makemigrations --check --dry-run` sin cambios; `check --deploy` con `W004`, `W008`, `W009`, `W012` y `W016` (no cuentan); `pedidos/` con 25 archivos (+744 −69) [verificado con `git diff --shortstat`]; diffs de `requirements.txt`, `pedidos/migrations`, `pedidos/models` y `pedidos/static` contra `v7.4-modelos-dominio` vacíos [consola; verificado con `git diff --stat`]. **Servidor [consola]:** checkout limpio; 39 archivos (+1.703 −127) [verificado: el diff completo de la etiqueta]; `makemigrations --check --dry-run` sin cambios y las 12 migraciones en `[X]`; `check --deploy` solo con `W005` y `W021`. **Medidas antes → después** (misma consola; mediana de 3): `pedidos.views` 29,0 → 31,8 ms (**+2,8 ms**), `pedidos.forms` (control) 10,8 → 11,2 ms y `pedidos.selectors.clientes` ≈ 1,5 ms; solo advertencia (S1, `AGENTS.md`, sección 11). **Arranque:** un solo `Starting uWSGI` a las 12:26:39; `aplicacion_lista` **0,67 s** y `ready_in=2s`: la `v7.4` marcó 0,68 s, **dos muestras en el borde alto del rango (0,28 a 0,69 s), sin causa atribuida** (fila del registro abierta). **`nivel=ERROR`:** 7 y 7 en el archivo actual; 27 con los rotados (12:53:18); 0 líneas con `pedidos.views.clientes`, `pedidos.selectors.clientes` ni `pedidos.admin`. **Lecturas** (lista de clientes, enlace `/<n>/`, admin de solo lectura y pantallas de siempre): **sin 400 ni 500** [dicho]; ~~no se informó el detalle de lo visto~~ **(2026-12-17, corrección)** el desarrollador revisó con los ojos la lista de clientes, el enlace antiguo y el admin: «todo se mostró perfectamente» [dicho], sin detalle punto por punto. **Escrituras: ninguna operación real del negocio observada;** no se buscó una ni se creó un pedido de prueba. **Sin observar en producción con la `v7.5`:** duplicar, convertir una cotización, editar un pedido, editar una cotización, registrar un pago y una cotización con decimales; crear y editar un pedido usan `PedidoForm` con `fields` y solo las cubren las pruebas [derivado]. **No informados:** `git describe --tags` del servidor, el contador de CPU de las consolas y el respaldo más reciente. Pruebas previas: 1.097, `OK` (2 omitidas; PC). **Retroceso a `v7.4-modelos-dominio` (`55f49f7`), `retroceso.md`, caso 1** (sin migraciones ni estáticos; no hay datos que deshacer; un navegador que guardó la redirección `/<n>/` recibiría un 404 con la `v7.4`, ver 3.24, C). Se retrocede ante una aplicación que no levanta, un 5xx, un `nivel=ERROR` nuevo, una lista de clientes que no carga, un detalle de pedido que no abre desde la lista o un `makemigrations --check` distinto de `No changes detected`. **Desde aquí, el destino de retroceso del despliegue siguiente es `v7.5-deuda-tecnica-menor`** (previo `v7.4-modelos-dominio`; sin estáticos que deshacer) |
| 2026-12-18 11:54 (un solo «Starting uWSGI» a las 11:54:14, hora de Chile, según `server.log` [consola]; checkout hacia las 11:49 [consola]) | `v8.1-estaticos-plantillas` (etiqueta anotada) | `f03b5c8` (objeto de la etiqueta `04e3259`) [dicho; [verificado] con `git rev-parse` en local, solo lectura] | 08-02 (estáticos y plantillas globales: los tres estáticos propios pasan a `static/` y la base, la 404, la 500 y el acceso a `templates/`, con `git mv`; 30 `{% extends %}`, seis `{% static %}`, `errores.py` y `DIRS` y `STATICFILES_DIRS` de `settings.py`; guardias G1 a G4; refactorización pura, **las direcciones públicas de los estáticos cambian** (`/static/pedidos/css/index.css` → `/static/css/index.css`); partida y retroceso `v7.5-deuda-tecnica-menor`); **sin migraciones ni `pip`; con `collectstatic`** | **Sin respaldo previo** (no cambia el esquema ni los datos; `despliegue.md`, sección 2, punto 5) [dicho] | **Correcto, sin retroceso** [inferido: no se usó ninguno]. **La 08-02 pasa a `Terminada` (2026-12-18).** **PC [consola, al ejecutar la iteración]:** 1.184 pruebas `OK`, 2 omitidas, 933 s; `makemigrations --check --dry-run` sin cambios; `check --deploy` solo con `W005` y `W021` (con `SEGURIDAD_PRODUCCION=True`); la etiqueta trae 16 commits desde la `v7.5` y 50 archivos fuera de `_planificacion/` y `docs/` (+1.878 −54), incluidos los cuatro de la 08-01; diffs de `requirements.txt`, `pedidos/migrations` y `pedidos/models` vacíos [verificado con `git diff`]. **Antes [captura, consola]:** `/static/` → `staticfiles` y `/media/` → `media`; `staticfiles/` con `admin` y `pedidos`, 1,9 M. **Servidor [consola]:** `collectstatic` → **`3 static files copied`, 130 unmodified**; los tres archivos nuevos en `staticfiles/`; `huerfano-presente`; `plantillas OK`; `makemigrations --check --dry-run` → `No changes detected`; `migrate --plan` sin operaciones (solo `mysql.W002`, conocida: AUD-02-020); `check --deploy` solo con `W005` y `W021`. **Arranque:** un solo `Starting uWSGI` a las 11:54:14; `aplicacion_lista` **0,49 s** y `ready_in=1s` (dentro del rango de 0,28 a 0,69 s, **una sola muestra**; la fila abierta del registro sigue abierta). **Direcciones y pantallas** [dicho; la 404, [captura]]: las tres nuevas y `/static/admin/css/base.css` **200**; `/static/pedidos/css/index.css` **200** con la huérfana y **404** sin ella; la 404 propia con estilos y navegación; acceso, listado, «Nuevo pedido» y admin con estilos. **Registros [consola]:** 0 coincidencias de `TemplateDoesNotExist`, `Traceback`, `OperationalError`, `IntegrityError` y «gone away» desde el último `Starting uWSGI`; `nivel=ERROR` 7 y 7 en `server.log`; `error.log` sin líneas nuevas. **D6-B hecha** hacia las 12:16 [consola]: `rm -r "$PROYECTO/staticfiles/pedidos"`. **Sin observar o no informado:** la 500 propia (solo las pruebas), `git describe --tags` y el diff de la etiqueta en el servidor, y el contador de CPU de las consolas. **Retroceso a `v7.5-deuda-tecnica-menor` (`472e5ee`), `retroceso.md`, caso 1, y ahora con `python manage.py collectstatic --noinput` obligatorio antes del Reload** (la huérfana ya no está); se retrocede ante una aplicación que no levanta, un `TemplateDoesNotExist`, el acceso o el listado sin estilos, un `/static/css/index.css` o `/static/js/index.js` que no responde 200 o un `makemigrations --check` distinto de `No changes detected` (3.25, C). **Desde aquí, el destino de retroceso del despliegue siguiente es `v8.1-estaticos-plantillas`** (previo `v7.5-deuda-tecnica-menor`; si ese despliegue cambia archivos de `static/`, su retroceso incluye `collectstatic`) |
| 2026-12-19 08:41 (un solo «Starting uWSGI» a las 08:41:09, hora de Chile, según `server.log` [consola]; **checkout el 2026-12-18 por la tarde, unas 13 horas antes del Reload**) | `v8.2-parciales-plantilla` (etiqueta anotada) | `cc6d246` (objeto de la etiqueta `cbd968c`) [verificado con `git rev-parse` en local, solo lectura] | 08-03 (parciales de plantilla: siete archivos nuevos en `templates/partials/` —`_head`, `_nav` con `_nav_item`, `_mensajes`, `_paginacion`, `_estado_vacio` y `_confirmacion_post`— y 34 `{% include %}` en `base.html`, el acceso, cinco listados y cuatro páginas de eliminar; `base.html` de 332 a 75 líneas; guardias G5 a G11; refactorización pura, con la salvedad declarada de que los enlaces de página de pedidos, productos y cotizaciones codifican la búsqueda (D6 = B); partida y retroceso `v8.1-estaticos-plantillas`); **sin migraciones, `pip` ni `collectstatic`** (**comprobado:** el diff de `static` y `pedidos/static` entre `v8.1-estaticos-plantillas` y `v8.2-parciales-plantilla` sale vacío [consola; verificado también en local]). Procedimiento: 3.26 | No aplica (no cambia el esquema ni los datos; punto 5 de la sección 2) | **Correcto, sin retroceso** [inferido: no se usó ninguno]. **La 08-03 pasa a `Terminada` (2026-12-19).** **PC [consola]:** 1.224 pruebas `OK`, 2 omitidas, 2.127 s, sobre el código de la etiqueta; la etiqueta trae 4 commits desde la `v8.1` y 23 archivos fuera de `_planificacion/` y `docs/` (+966 −483), incluidos los textos de `AGENTS.md`, `DESIGN.md` y `README.md`; los diffs de `static`, `pedidos/static`, `pedidos/migrations`, `pedidos/models`, `pedidos/views`, `settings.py` y `requirements.txt` salen vacíos [verificado con `git diff`]. **Servidor, antes del Reload [consola]:** `git describe --tags` = `v8.2-parciales-plantilla`, `git status --short` vacío; diff de estáticos sin salida; `plantillas OK` (11 plantillas); `makemigrations --check --dry-run` → `No changes detected`; `migrate --plan` sin operaciones (solo `mysql.W002`, conocida); `check --deploy` solo con `W005` y `W021`. **Arranque:** un solo `Starting uWSGI` a las 08:41:09; `aplicacion_lista` **0,62 s** y `ready_in=2s` (dentro del rango de 0,28 a 0,69 s, en su parte alta; la `v8.1`: 0,49 s y 1 s; **una sola muestra**, no atribuida al cambio; la fila abierta del registro sigue abierta). **Pantallas** [dicho]: los seis puntos de P3 conformes (acceso, listado de pedidos con su menú, página 2 con y sin búsqueda, página de eliminar solo mirada, 404 propia con su menú, cierre de sesión y nuevo ingreso) **sin 403 ni 500**; P4: la búsqueda «xxxxxx» en pedidos mostró el ícono y el texto de «no hay nada»; sin capturas. **Registros [consola]:** `TemplateDoesNotExist` 0 y 0; 0 coincidencias de `Traceback`, `OperationalError`, `IntegrityError` y «gone away» desde el Reload; `nivel=ERROR` **7 antes y 7 después**; `error.log` sin entradas nuevas. **Sin observar o no informado:** la 500 propia (solo las pruebas), «Nuevo pedido» y el detalle de un pedido con datos reales, el celular (P6, opcional), el costo del primer dibujo en frío y el contador de CPU de las consolas. Pruebas previas: 1.224, `OK` (2 omitidas; PC). **Retroceso a `v8.1-estaticos-plantillas` (`f03b5c8`), `retroceso.md`, caso 1** (sin migraciones; **sin `collectstatic`**: `static/` es el mismo; un retroceso aún más atrás, a `v7.5`, sí lo exige); se retrocede ante una aplicación que no levanta, un `TemplateDoesNotExist`, el acceso o el listado sin estilos, el menú ausente o con el acordeón equivocado, un 403 al cerrar sesión o al enviar un formulario, o un `makemigrations --check` distinto de `No changes detected` (3.26, C). **Desde aquí, el destino de retroceso del despliegue siguiente es `v8.2-parciales-plantilla`** (previo `v8.1-estaticos-plantillas`; si ese despliegue cambia archivos de `static/`, su retroceso incluye `collectstatic`) |
| 2026-12-22 16:07 (un solo «Starting uWSGI» a las 16:07:45, hora de Chile [consola]; checkout a las 16:06:36) | `v8.3-plantillas-carpetas` (etiqueta anotada) | `b0f4d1f` (objeto de la etiqueta `71e814f`) [verificado con `git rev-parse` en local, solo lectura] | 08-04 (29 plantillas de pantalla a diez carpetas por dominio, sin cambiar su contenido; partida y retroceso `v8.2-parciales-plantilla`); sin migraciones, `pip` ni `collectstatic`. Procedimiento: 3.27 | No era obligatorio; el desarrollador descargó un respaldo nuevo [dicho]; SHA-256 no informado | **Correcto, sin retroceso** [inferido: no se usó ninguno]. **La 08-04 pasa a `Terminada` (2026-12-22).** `40 plantillas OK`, `check --deploy` solo con `W005` y `W021`, `aplicacion_lista` 0,41 s y `ready_in` 2 s, 0 `TemplateDoesNotExist`, `nivel=ERROR` 9 y 9 [consola]; pantallas conformes [dicho]. Detalle en 3.27 D. **Desde aquí, el destino de retroceso del despliegue siguiente es `v8.3-plantillas-carpetas`** (previo `v8.2-parciales-plantilla`) |
| 2026-12-22 22:50 (un solo «Starting uWSGI» a las 22:50:47, hora de Chile [consola]; inicio del despliegue 22:49:59) | `v8.4-tailwind-local` (etiqueta anotada) | `f612214` (objeto de la etiqueta `70c76ab`) [verificado con `git rev-parse` en local, solo lectura] | 08-05, parte A (Tailwind compilado y versionado, sin CDN; estáticos con huella en producción; partida y retroceso `v8.3-plantillas-carpetas`); sin migraciones ni `pip`; **con `collectstatic`**. Procedimiento: 3.28 | No era obligatorio; no se informó ninguno | **Correcto, sin retroceso** [inferido: no se usó ninguno]. `1 static file copied, 133 unmodified, 134 post-processed`, `aplicacion_lista` 0,52 s, `nivel=ERROR` 9 y 9 [consola]; pantallas conformes, también en teléfono [dicho]. Detalle en 3.28 D. La parte A queda verificada; la parte B sigue pendiente. **Desde aquí, el destino de retroceso del despliegue siguiente es `v8.4-tailwind-local`** |
| 2026-12-23 00:34 (inicio 00:33:58; un solo `Starting uWSGI` a las 00:34:27) | `v8.5-contraste-amarillo` | `28b7e8e` | 08-05, parte B (contraste del texto amarillo y respaldo de Bebas Neue; partida y retroceso `v8.4-tailwind-local`); sin migraciones ni `pip`, **con `collectstatic`** (2 copiados, 132 sin cambios, 102 post-procesados) | No aplica (no toca datos ni esquema) | Correcto, sin retroceso [inferido]. `check --deploy` solo `W005` y `W021`; huellas iguales a las esperadas; `aplicacion_lista` 0,48 s; `nivel=ERROR` 9 y 9 [consola]; pantallas conformes, también en teléfono, Safari, Firefox y PDF [dicho]. Detalle en 3.29 D. **Desde aquí, el destino de retroceso del despliegue siguiente es `v8.5-contraste-amarillo`** |
| 2026-12-23 09:12 (inicio 09:11:12; un solo `Starting uWSGI` a las 09:12:00) | `v8.6-fuentes-locales` | `373f13b` | 08-06, parte A (Inter y Bebas Neue propias y `favicon.ico`; partida y retroceso `v8.5-contraste-amarillo`); sin migraciones ni `pip`, **con `collectstatic`** (6 copiados, 132 sin cambios, 106 post-procesados) | No aplica (no toca datos ni esquema) | Correcto, sin retroceso [inferido]. `check --deploy` solo `W005` y `W021`; cuatro huellas iguales a las esperadas; `aplicacion_lista` 0,45 s; 0 errores; `staticfiles/` 3,9M → 4,2M; `/favicon.ico` 302 [consola]; pantallas sin errores, también en teléfono y PDF [dicho]; Safari y Firefox sin verificar. Detalle en 3.30 D. **Desde aquí, el destino de retroceso del despliegue siguiente es `v8.6-fuentes-locales`** |
| 2026-12-23 17:45 (inicio 17:45:13; un solo `Starting uWSGI` a las 17:45:42) | `v8.7-iconos-svg` | `7a8c45d` | 08-06, parte B (íconos SVG propios, sin peticiones a Google; partida y retroceso `v8.6-fuentes-locales`); sin migraciones ni `pip`, **con `collectstatic`** (114 copiados, 135 sin cambios, 213 post-procesados) | No aplica (no toca datos ni esquema) | Correcto, sin retroceso [inferido]. `check --deploy` solo `W005` y `W021`; tres huellas iguales a las esperadas; `aplicacion_lista` 0,35 s; `nivel=ERROR` 1 y 1; `staticfiles/` 4,2M → 5,3M [consola]; pantallas sin errores, también en teléfono [dicho]; listado con 13 solicitudes y HTML con gzip [captura]; Safari y Firefox sin verificar. Detalle en 3.31 D. **Desde aquí, el destino de retroceso del despliegue siguiente es `v8.7-iconos-svg`** |
| 2026-12-23 20:50 (checkout 20:50:49; un solo Reload, `Starting uWSGI` a las 20:51:20) | `v8.8-librerias-locales` | `11fe18f` | 08-07 (jQuery, Select2 y Summernote propios y cargados solo donde se usan; SweetAlert2 retirada; partida y retroceso `v8.7-iconos-svg`); sin migraciones ni `pip`, **con `collectstatic`** (18 copiados, 247 sin cambios, 118 post-procesados) | No aplica (no toca datos ni esquema) | Correcto, sin retroceso [inferido]. `check --deploy` solo `W005` y `W021`; cinco huellas iguales a las del repositorio; `aplicacion_lista` 0,33 s; `nivel=ERROR` 1 y 1; `staticfiles/` 5,3M → 7,2M [consola]; consola sin errores y ninguna petición a otro dominio [dicho]; listado con 6 solicitudes [captura]; teléfono, modo claro, Safari y Firefox sin verificar. Detalle en 3.32 D. **Desde aquí, el destino de retroceso del despliegue siguiente es `v8.8-librerias-locales`** |
| 2026-12-24 11:32 (checkout 11:32:37; `Starting uWSGI` a las 11:35:06 para observar y a las 11:44:23 para bloquear) | `v8.9-politica-estricta` | `4d951b1` | 08-08 (la política de contenido pasa a bloquear, sin código en línea; `CSP_MODO` para observar o apagar; partida y retroceso `v8.8-librerias-locales`); sin migraciones ni `pip`, **con `collectstatic`** (5 copiados, 263 sin cambios, 112 post-procesados) | No aplica (no toca datos ni esquema) | Correcto, sin retroceso [inferido]. `check --deploy` solo `W005` y `W021`; cinco huellas iguales a las del repositorio; `aplicacion_lista` 0,60 s; `nivel=ERROR` 1 y 1; `staticfiles/` 7,2M → 7,3M [consola]; cabecera que bloquea, sin `CSP_MODO` en el servidor [consola, captura]; pantallas bien en claro, oscuro y teléfono [dicho]; Safari, Firefox y lector de pantalla sin verificar. Detalle en 3.33 E. **Desde aquí, el destino de retroceso del despliegue siguiente es `v8.9-politica-estricta`** |
| 2026-12-24 16:20 (hora previa al checkout 16:19:56; `Starting uWSGI` a las 16:20:47) | `v8.10-candado-de-precio` | `8f498f5` | 08-10 (precio cerrado con casilla de superusuario, aviso de descuento en pedidos y precio sin catálogo vacío; partida y retroceso `v8.9-politica-estricta`); sin migraciones ni `pip`, **con `collectstatic`** (2 copiados, 266 sin cambios, 112 post-procesados) | No aplica (no toca datos ni esquema) | Correcto, sin retroceso [inferido]. `check --deploy` solo `W005` y `W021`; `aplicacion_lista` 0,22 s; `nivel=ERROR` 1 después, anterior al despliegue (sin línea base); 0 `Missing staticfiles` [consola]; pedido nuevo, edición y cotización bien, en claro y oscuro [dicho]; teléfono, Safari, Firefox, lector de pantalla y guardado sin verificar. Detalle en 3.34 D. **Desde aquí, el destino de retroceso de esta versión es `v8.9-politica-estricta`, y el del despliegue siguiente, `v8.10-candado-de-precio`** |
| 2026-12-25 10:04 (línea base 10:02:07; `Starting uWSGI` a las 10:04:56) | `v15.1-sistema-visual` | `2e21099` | 15-01 (tokens del sistema de diseño, foco visible, borde de campos, movimiento reducido y aviso de descuento en color urgente; partida y retroceso `v8.10-candado-de-precio`); sin migraciones ni `pip`, **con `collectstatic`** (3 copiados, 265 sin cambios, 112 post-procesados) | `93d9d28b32f3` | Correcto, sin retroceso. `aplicacion_lista` 0,31 s; `nivel=ERROR` 1 y 1; 0 `Missing staticfiles` [consola]; pantallas y 404 bien [dicho]; página 500 sin revisar; azul del navegador en el campo de fecha aceptado. Detalle en 3.35 D. **Desde aquí, el destino de retroceso de esta versión es `v8.10-candado-de-precio`, y el del despliegue siguiente, `v15.1-sistema-visual`** |
| 2026-12-25 16:49 (línea base 16:48:30; `Starting uWSGI` a las 16:49:58) | `v15.2-navegacion` | `67e2b91` | 15-02, etapas A y B (menú para celular, encabezado único por pantalla, aviso de error y sección del menú abierta; partida y retroceso `v15.1-sistema-visual`); sin migraciones ni `pip`, **con `collectstatic`** (4 copiados, 266 sin cambios, 114 post-procesados) | `407f98edf530` | Correcto, sin retroceso. `aplicacion_lista` 0,49 s; `nivel=ERROR` 1 y 1; 0 `Missing staticfiles` [consola]; menú en celular real, sin desplazamiento horizontal, pantallas de la base, 404, claro, oscuro y consola bien [dicho]; página 500, Safari, Firefox, lector de pantalla e impresora sin verificar. Detalle en 3.36 D. **Desde aquí, el destino de retroceso de esta versión es `v15.1-sistema-visual`, y el del despliegue siguiente, `v15.2-navegacion`** |
| 2026-12-26 00:55 (línea base 00:54:13; `Starting uWSGI` a las 00:55:28) | `v15.3-acceso` | `7ca99f9` | 15-03 (inicio de sesión con imagen de marca, avisos sin parpadeo y campos con autocompletado; partida y retroceso `v15.2-navegacion`); sin migraciones ni `pip`, **con `collectstatic`** (2 copiados, 269 sin cambios, 113 post-procesados) | `f9f42e63fa0d` | Correcto, sin retroceso. `aplicacion_lista` 0,29 s; `nivel=ERROR` 1 y 1; 0 `Missing staticfiles` [consola]; SVG con gzip, 34,6 kB de 208 kB [captura]; computador, celular (Galaxy A55), claro, oscuro, aviso de credenciales, teclado, gestor y consola bien [dicho]; Safari, Firefox, lector de pantalla y bloqueo en producción sin verificar. Detalle en 3.37 D. **Desde aquí, el destino de retroceso de esta versión es `v15.2-navegacion`, y el del despliegue siguiente, `v15.3-acceso`** |
| 2026-12-27 14:41 (línea base 14:39:33; `Starting uWSGI` a las 14:41:57) | `v15.4-panel` | `19cc9a5` | 15-04 (panel de control: zonas primero y con enlace, respaldo con alerta, gráficos nuevos y vista para celular; partida y retroceso `v15.3-acceso`); sin migraciones ni `pip`, **con `collectstatic`** (1 copiado, 268 sin cambios, 112 post-procesados) | `1eb948f6e1e0` | Correcto, sin retroceso. `aplicacion_lista` 0,83 s; `nivel=ERROR` 1 y 1; 0 `Missing staticfiles` y 0 íconos sin leer [consola]; cifras iguales antes y después, «HOY 14:40» [captura]; zonas contra Trabajo semanal, anclas, gráfico, celular (Galaxy A55), claro, oscuro y consola bien [dicho]; zonas en 0, mes sin pedidos, respaldo antiguo o ausente, Safari, Firefox y lector de pantalla sin verificar. Detalle en 3.38 D. **Desde aquí, el destino de retroceso de esta versión es `v15.3-acceso`, y el del despliegue siguiente, `v15.4-panel`** |
| 2026-12-28 00:08 (línea base 00:04:47; `Starting uWSGI` a las 00:08:30) | `v15.5-trabajo-semanal` | `8f8f047` | 15-05, etapas A y B (Trabajo semanal con zonas, barra de presión, ocho días y lista para celular; partida y retroceso `v15.4-panel`); sin migraciones ni `pip`, **con `collectstatic`** (1 copiado, 268 sin cambios, 112 post-procesados) | `a6a3dfabd5b6` | Correcto, sin retroceso. `aplicacion_lista` 0,47 s; `nivel=ERROR` 1 y 1; 0 `Missing staticfiles` y 0 íconos sin leer [consola]; cifras iguales antes y después [captura]; P4 a P15 conformes, celular (Galaxy A55) [dicho]; `Ctrl+F5` no informado; zonas vacías, «Sin carga», sin pedidos activos, singular, «Sin fecha» en 0, Safari, Firefox y lector de pantalla sin verificar. Detalle en 3.39 D. Texto anterior: preparado, sin desplegar. **Desde aquí, el destino de retroceso de esta versión es `v15.4-panel`, y el del despliegue siguiente, `v15.5-trabajo-semanal`** |
| 2026-12-28 11:07 (línea base 11:05:16; `Starting uWSGI` a las 11:07:55) | `v15.6-por-agendar` | `5966bd3` | 15-06 (Zona Por Agendar en Trabajo semanal y «Por agendar» en la barra; partida y retroceso `v15.5-trabajo-semanal`); sin migraciones ni `pip`, **con `collectstatic`** (3 copiados, 268 sin cambios, 114 post-procesados) | `01d1a76f3abc` | Correcto, sin retroceso. `aplicacion_lista` 0,74 s; `nivel=ERROR` 1 y 1; 0 `Missing staticfiles` y 0 íconos sin leer [consola]; cifras iguales antes y después [captura]; P4 a P15 conformes, celular (Galaxy A55) y `Ctrl+F5` hecho [dicho]; no se guardó ninguna fecha; zona ausente, «hoy», «hace 1 día», zonas vacías, «Sin carga», sin pedidos activos, Safari, Firefox y lector de pantalla sin verificar. Detalle en 3.40 D. Texto anterior: fecha, commit y respaldo «Pendiente», «3 copiados [derivado]» y «Preparado, sin desplegar». **Desde aquí, el destino de retroceso de esta versión es `v15.5-trabajo-semanal`, y el del despliegue siguiente, `v15.6-por-agendar`** |
| 2026-12-28 14:31 (línea base 14:26; Reload a las 14:31:52) | `v15.7-estadisticas-bd` | `daf917c` | 15-07, etapas A y B (Estadísticas de la base de datos con veredicto, tres preguntas, gráfico y desplegables; partida y retroceso `v15.6-por-agendar`); sin migraciones ni `pip`, **con `collectstatic`** (6 copiados, 270 sin cambios, 117 post-procesados) | `01d1a76f3abc` (el de las 11:05:29, de la 15-06; el de esta versión, `5f40466da644`, es posterior al Reload) | Correcto, sin retroceso, con el respaldo hecho después del Reload. `aplicacion_lista` 0,70 s; `nivel=ERROR` 1 y 1; 0 `Missing staticfiles` y 0 íconos sin leer [consola]; cifras iguales antes y después [captura]; P4 a P10 y P12 a P14 conformes, celular (Galaxy A55) y `Ctrl+F5` hecho [dicho]; P11 `302` [consola]; niveles de atención y críticos, casos sin datos, Safari, Firefox y lector de pantalla sin verificar. Detalle en 3.41 D. Texto anterior: fecha, commit y respaldo «Pendiente», «6 copiados [derivado]» y «Preparado, sin desplegar». **Desde aquí, el destino de retroceso de esta versión es `v15.6-por-agendar`, y el del despliegue siguiente, `v15.7-estadisticas-bd`** |
| 2026-12-29 13:09 (línea base 13:04:35; checkout hacia las 13:08; inicio a las 13:09:06) | `v15.8-listados-detalles` | `71b4241` | 15-08, etapas A, B y C (listados, fichas y estadísticas de negocio con el sistema de diseño; partida y retroceso `v15.7-estadisticas-bd`); sin migraciones ni `pip`, **con `collectstatic`** (3 copiados, 268 sin cambios, 112 post-procesados) | `35ae7408d3cf` | Correcto, sin retroceso. `aplicacion_lista` 1,19 s; `nivel=ERROR` 1 y 1; 0 `Missing staticfiles` y 0 íconos sin leer [consola]; P4 a P16 conformes y sin errores, celular (Galaxy A55) y `Ctrl+F5` hecho [dicho]; casos no provocados, Safari, Firefox, lector de pantalla e impresora real sin verificar. Detalle en 3.42 D. Texto anterior: fecha, commit y respaldo «Pendiente» y «Preparado, sin desplegar». **Desde aquí, el destino de retroceso de esta versión es `v15.7-estadisticas-bd`, y el del despliegue siguiente, `v15.8-listados-detalles`** |
| 2026-12-29 20:19 (línea base 20:18:19; checkout a las 23:19 UTC; inicio a las 20:19:58) | `v15.9-formularios` | `59eab9a` | 15-09, etapas A, B y C (formularios, confirmaciones, aviso emergente, 404 y 500 con el sistema de diseño; partida y retroceso `v15.8-listados-detalles`); sin migraciones ni `pip`, **con `collectstatic`** (3 copiados, 268 sin cambios, 112 post-procesados) | `e392d0e5c74c` | Correcto, sin retroceso. `aplicacion_lista` 0,50 s; `nivel=ERROR` 1 y 1; 0 `Missing staticfiles` y 0 íconos sin leer [consola]; P4 y P5 a P22 sin errores, celular (Galaxy A55) y `Ctrl+F5` hecho [dicho]. El SHA-256 del servidor se leyó después del checkout. Guardar, convertir, reabrir, pagar, eliminar, restaurar, validaciones, 500, Safari, Firefox y lector de pantalla sin comprobar. Detalle en 3.43 G. **El destino de retroceso de esta versión es `v15.8-listados-detalles`, y el del despliegue siguiente, `v15.9-formularios`** |
| 2026-12-30 20:07 (línea base 19:58:16; checkout 20:05 a 20:06; inicio a las 20:07:24) | `v15.10-cierre-visual` | `f8dd1c7` | 15-10, etapas A, B y C (contraste, orden de botones en el celular, etiquetas y títulos, limpieza; cierra la Épica 15; partida y retroceso `v15.9-formularios`); sin migraciones ni `pip`, **con `collectstatic`** (3 copiados, 268 sin cambios, 112 post-procesados) | `1a1effa99735` | Correcto, sin retroceso. `aplicacion_lista` 0,91 s; `nivel=ERROR` 1 y 1; 0 `Missing staticfiles` y 0 íconos sin leer [consola]; SHA-256 comparado antes del checkout; P4 a P18 como se esperaba [dicho]. Guardar, convertir, reabrir, pagar, eliminar, restaurar, validaciones, 500, orden del panel en celular, impresora real y Safari sin comprobar. Detalle en 3.44 G. **El destino de retroceso de esta versión es `v15.9-formularios`, y el del despliegue siguiente, `v15.10-cierre-visual`** |
| 2026-12-31 (línea base 15:43:21; checkout hacia las 15:50; hora del Reload no informada) | `v14.6-edicion-sin-items` | `2a37cbd` | 14-09 (arreglo urgente de AUD-05-040: editar exige al menos un ítem y la carga no pisa el total; partida y retroceso `v15.10-cierre-visual`); sin migraciones ni `pip`, **con `collectstatic`** (2 copiados, 269 sin cambios, 112 post-procesados) | `1183390b8171` | Correcto, sin retroceso. `ERROR` 1 y 1; 0 `Missing staticfiles` y 0 íconos sin leer [consola]; pedido sin y con productos y cotización sin aceptar como se esperaba, sin guardar [dicho]. El rechazo del servidor no se probó en producción. Detalle en 3.45 E. **El destino de retroceso de esta versión es `v15.10-cierre-visual`, y el del despliegue siguiente, `v14.6-edicion-sin-items`** |
| 2026-12-31 (línea base 21:26:40; checkout hacia las 21:29; hora del Reload no informada) | `v14.7-cantidad-dos-decimales` | `9ff6ebe` | 14-08 (AUD-05-039: cantidades de hasta dos decimales en la pantalla y en el servidor, y medio peso al editar; partida y retroceso `v14.6-edicion-sin-items`); sin migraciones ni `pip`, **con `collectstatic`** (2 copiados, 269 sin cambios, 112 post-procesados) | `4358da8a0cb5` | Correcto, sin retroceso. `ERROR` 1 y 1, 0 `Missing staticfiles` y 0 íconos sin leer; `1.005` avisa, `1.5` agrega, coma en celular y edición de un pedido bien, sin guardar [dicho]. No se probaron el rechazo del servidor ni una edición guardada. Detalle en 3.46 E. **El destino de retroceso del despliegue siguiente es `v14.7-cantidad-dos-decimales`** |
