# Archivo WSGI del servidor (PythonAnywhere)

Documenta el archivo que PythonAnywhere ejecuta para arrancar la aplicación y que **no está en el repositorio**. Creado el 2026-12-06.

> **Verificado contra el archivo real** el 2026-12-22 [captura, del desarrollador]: **coincide**. Solo cambia la forma: tiene dos líneas de `import`, y la ruta pasa por `expanduser` a una variable antes del `load_dotenv`. El agente no vio la captura ni el servidor.
>
> **Origen de los datos.** El contenido y lo que sigue sobre el servidor son **[dicho]** por el desarrollador, que lo vio en producción el 2026-12-06. ~~**El agente no lo verificó:**~~ El agente no puede ver el servidor (`AGENTS.md`, sección 6). Lo que sí comprobó en el repositorio va marcado **[código]**. Lo demás es **[inferido]**. Los comentarios en mayúsculas del archivo real no se reproducen palabra por palabra: dicen que el `.env` se carga antes de arrancar Django.

## 1. Qué es y dónde vive

- Es el **archivo WSGI de la web app**: lo que uWSGI ejecuta al arrancar (el tramo 3 de la tabla de tramos de [arranque-en-frio.md](arranque-en-frio.md)) y de donde sale la variable `application`.
- **Vive fuera del repositorio:** `/var/www/<dominio>_wsgi.py` [dicho]. Se edita desde la pestaña **Web** de PythonAnywhere, en «WSGI configuration file» [inferido: es la práctica de la plataforma].
- **No importa `PedidosApp/wsgi.py`** [dicho]. El del repositorio existe, pero **no se ejecuta en producción** [dicho].

## 2. Contenido (sin secretos)

```python
import os, sys
from dotenv import load_dotenv

path = '/home/<usuario>/ManzagraficaPedidosApp'
if path not in sys.path:
    sys.path.append(path)

load_dotenv(os.path.join(os.path.expanduser(path), '.env'))

os.environ['DJANGO_SETTINGS_MODULE'] = 'PedidosApp.settings'

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

(La ruta se escribe siempre como `/home/<usuario>/…`; el nombre real no se copia a la documentación.)

Qué hace, línea por línea:

| Paso | Qué hace |
| :--- | :------- |
| `sys.path.append(path)` | Agrega la carpeta del proyecto a las rutas de importación, para que `PedidosApp` y `pedidos` se encuentren |
| `load_dotenv(…/.env)` | Carga el `.env` de la raíz del proyecto en las variables de entorno **antes** de arrancar Django |
| `os.environ['DJANGO_SETTINGS_MODULE'] = 'PedidosApp.settings'` | **Fuerza** el módulo de ajustes (no usa `setdefault`) |
| `get_wsgi_application()` | Arranca Django y entrega `application` |

## 3. Por qué importa

- **`git checkout <etiqueta>` no lo toca.** Cada despliegue (`despliegue.md`, sección 3) cambia el código del proyecto, pero este archivo se queda como está. Un cambio en él es manual, desde el panel, y **no queda en Git ni en ninguna etiqueta**; no se deshace con un retroceso.
- **Si se recrea la web app** (por ejemplo, si expira y se vuelve a crear), PythonAnywhere genera uno propio con una plantilla [inferido]: **hay que reconstruirlo** con lo de la sección 2, o la aplicación no encontrará el proyecto, el `.env` ni los ajustes.
- **Si se renombra el módulo de ajustes** (`PedidosApp.settings`), hay que cambiarlo **también aquí**, porque este archivo lo fuerza.
- **Si cambia la ruta del proyecto** (`ManzagraficaPedidosApp`), también.

## 4. Qué NO hace

- **No define `SECRET_KEY`, `DATABASE_URL` ni ninguna otra variable** [dicho]. Todas vienen del `.env`, que carga `load_dotenv`. Por eso la clave que importa es la del `.env` y no hay otra que pueda ganarle (ver `despliegue.md`, sección 3.1).
- No define `DEBUG`, `ALLOWED_HOSTS` ni las variables de seguridad: salen del `.env` y de `settings.py`.
- No ejecuta nada más: no mide tiempos, no registra el arranque, no llama a la mantención.

## 5. `load_dotenv` está dos veces (inofensivo; no se toca)

`PedidosApp/settings.py` también llama a `load_dotenv(env_path)` en la **línea 25**, con la misma ruta (`BASE_DIR / '.env'`) [código]. Con el archivo del servidor el `.env` se carga **dos veces**. Es un duplicado **inofensivo** (la segunda llamada no cambia lo ya cargado, porque `load_dotenv` no sobrescribe variables existentes por defecto [inferido]) y **no se toca**: en local, `manage.py` no pasa por este archivo y la línea de `settings.py` es la que carga el `.env`.

## 6. Diferencias con `PedidosApp/wsgi.py` del repositorio [código]

| | Servidor | Repositorio |
| :-- | :------- | :---------- |
| Ruta del proyecto en `sys.path` | La agrega a mano | No la agrega |
| Carga del `.env` | `load_dotenv` antes de arrancar Django | No lo carga (lo hace `settings.py`) |
| `DJANGO_SETTINGS_MODULE` | **Forzado** con `=` | `setdefault`: respeta uno ya definido |

`settings.py` declara `WSGI_APPLICATION = "PedidosApp.wsgi.application"` (línea 156) [código]: es lo que usa el servidor de desarrollo local; el servidor de producción no lo consulta, porque uWSGI carga el archivo de PythonAnywhere [dicho].

Consecuencia para las mediciones: la de «archivo WSGI completo» de [arranque-en-frio.md](arranque-en-frio.md) (sección 3) se hizo con el `wsgi.py` del repositorio, no con este. La diferencia es pequeña (un `sys.path.append` y una lectura más del `.env`) [inferido, no medido].

## 7. Variables del `.env` de producción

[dicho, 2026-12-22] El agente no leyó ningún `.env`. Los nombres de usuario y dominio no se copian.

| Variable | Valor en producción | Para qué sirve ahí [código: `settings.py`] |
| :------- | :------------------ | :----------------------------------------- |
| `SECRET_KEY` | secreto | Firma las sesiones y los tokens. Sin ella, o si es débil, la aplicación no arranca. Cambiarla cierra las sesiones |
| `DATABASE_URL` | secreto | Conexión a la base del servidor. Al estar definida, reemplaza a las `DB_*` y agrega conexión persistente con revisión |
| `DEBUG` | `False` | Los errores muestran las páginas propias, sin detalles técnicos |
| `ALLOWED_HOSTS` | `<dominio>` | El único nombre con el que responde; otro recibe error 400 |
| `SEGURIDAD_PRODUCCION` | `True` | Enciende cookies seguras, redirección a HTTPS, HSTS y, desde la `v8.4`, los estáticos con huella (`collectstatic` obligatorio antes del Reload) |
| `CSRF_TRUSTED_ORIGINS` | `https://<dominio>` | Origen desde el que se aceptan formularios |
| `ACCESO_FALLOS_POR_DIRECCION` | `20` | Intentos fallidos desde una misma dirección antes de bloquear el acceso; `0` apaga solo ese contador |
| `ACCESO_PROXIES_CONFIABLES` | `1` | Cuántos intermediarios hay delante de la web app, para leer la dirección real de quien intenta entrar |

**No están definidas:**

- `CSP_MODO`: sin ella, la política de contenido **bloquea**. `observar` la deja solo anotando y `apagar` la quita (`politica-de-contenido.md`).
- `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST` y `DB_PORT`: no hacen falta, porque manda `DATABASE_URL`.

**Un comentario de ese `.env` dice HSTS de 3600 segundos; el código usa 604800** (una semana, `SECURE_HSTS_SECONDS` en `settings.py`). **Manda el código:** el valor no se lee del `.env`. El comentario quedó del primer escalón.

## 8. Pendiente

- **Evaluar que el archivo del servidor importe `PedidosApp.wsgi`** en lugar de armar la aplicación por su cuenta, para que haya un solo archivo versionado. **Sin decidir y sin cambiar nada ahora** (`PENDIENTE_DESARROLLADOR`; en `registro-pendientes.md`). Cualquier cambio sería en el servidor, lo hace el desarrollador, con respaldo del archivo actual y un solo Reload, y se verifica con `check --deploy` y con las pantallas.
- ~~**Verificar este documento contra el archivo real** la próxima vez que el desarrollador lo abra (sin pegar secretos): el agente solo tiene la transcripción dicha.~~ **Hecho el 2026-12-22** [captura]: coincide (ver el aviso del principio).
