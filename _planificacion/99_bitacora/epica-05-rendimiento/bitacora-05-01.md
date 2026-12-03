# Bitácora 05-01 · Arranque en frío: medido y documentado

- **Fecha:** 2026-12-01 (hora de Chile)
- **Agente:** Claude Code (Opus 5.5)
- **Estado final:** En revisión (falta el día 0 en producción, criterio 5: [evidencia-05-01](../../10_epicas/epica-05-rendimiento/evidencia-05-rendimiento/evidencia-05-01.md))
- **Rótulos:** **[consola]** cifra que el desarrollador sacó de producción y entregó; **[local]** medida por el agente en el equipo del desarrollador; **[doc]** escrita en el repositorio; **[inferido]** conclusión no comprobada.
- **Privacidad:** solo tiempos, conteos y nombres de módulos. Sin IP, cadena de consulta, `.env` ni datos de clientes (AUD-04-003). No se leyó `.env`, ningún respaldo ni producción.

## Resumen

Se corrigió la premisa (la carga de Django sí estaba medida en `server.log` por uWSGI), se midió el arranque en local antes y después, se inventariaron las importaciones (ninguna > 50 ms; nada que diferir), se agregó la línea `aplicacion_lista` en `PedidosConfig.ready()` con prueba primero, se documentó el límite en `docs/operacion/arranque-en-frio.md` con un comando de lectura probado contra el formato real del registro, y se dejaron los pasos del día 0 al desarrollador.

## 1. Corrección de la premisa (2026-12-01, desarrollador)

La redacción decía que «nadie midió la carga de Django» y que `server.log` no la registra. **Era falso:** uWSGI escribe en cada arranque `WSGI app 0 (mountpoint='') ready in N seconds …` (resolución de 1 s).

[Consola, 2026-12-01; `server.log` del 2026-01-13 al 2026-11-30]: **174 arranques**; 0 s: 3 · 1 s: 87 · 2 s: 58 · 3 s: 14 · 4 s: 6 · 5 s: 2 · 6 s: 1 · 8 s: 1 · 13 s: 1 · 53 s: 1. **Mediana 1 s; 148 de 174 (85 %) ≤ 2 s** (el porcentaje lo calculó el agente). Desde el 2026-10-28, 33 de 35 ≤ 2 s (3 s el 2026-11-06 y el 2026-11-19). La cola de ≥ 3 s (26 casos) está repartida de enero a noviembre. El 2026-10-27 hubo una carga de 8 s, el día de los arranques sin clic de AUD-05-035 [inferido: podría explicar la espera atribuida a recargas del cliente]. Reparto de un arranque solo [inferido, 2026-11-06 y 2026-11-30]: la petición llega ≈ 3 a 4 s antes de `Starting uWSGI`, la carga toma ≈ 1 a 2 s y la vista casi nada.

Se tachó sin borrar en: la iteración (sección nueva «Corrección de la premisa», «Cómo se separan las partes», «Riesgos»), `bitacora-05-01-analisis.md` (nota fechada y 6 tachados, como en las 22 bitácoras anteriores con correcciones, aunque `_planificacion/README.md`, 5.4, dice que no se editan: lo pidió el desarrollador), AUD-05-032, el historial del registro y la definición de la épica (que también decía que no había registros del servidor anteriores a la 00-06).

**Indicio que ya estaba en el repositorio [doc]:** el registro de despliegues (`despliegue.md`, sección 5) anota «Starting» y «listo» del 2026-11-19: 01:32:12 → 01:32:39, 11:23:50 → 11:24:07 y 12:10:01 → 12:10:08.

## 2. Medición local «antes» y «después» (pasos 2 y 6) [local]

**Método.** Script en la carpeta temporal del agente (no en el repositorio). Cada repetición es un proceso nuevo que importa `PedidosApp/wsgi.py` (como uWSGI: `django.setup()` + middleware) y después `PedidosApp.urls` (como la primera petición). 1 calentamiento que no cuenta + 10 repeticiones. Además, 3 corridas de `python -X importtime manage.py check` y la mediana por módulo. Equipo del desarrollador, Windows, Python 3.13.0. `django.setup()` no se conecta a la base.

**Bloqueo y cambio de método.** El hook `bloquear_lectura_env.py` bloqueó la primera versión (copiaba `os.environ` para el proceso hijo: acceso real, aunque no imprimía valores; se quitó) y la segunda (la palabra `dotenv` en la lista de módulos a informar: falso positivo). El desarrollador ajustó el hook (`LECTURA_EN_GUION` busca usos de `dotenv`, no la palabra) y la tercera corrida pasó. El agente no editó ni sorteó el hook.

| Medida (ms) | Antes: mediana / máximo / mínimo | Después: mediana / máximo / mínimo |
| :---------- | :------------------------------- | :--------------------------------- |
| `import django` | 18,9 / 26,0 / 11,7 | 12,3 / 21,5 / 11,2 |
| `django.setup()` | 189,1 / 210,3 / 147,8 | 165,1 / 233,2 / 140,6 |
| Middleware (`WSGIHandler()`) | 7,0 / 13,5 / 6,7 | 7,2 / 13,0 / 6,5 |
| Importar `PedidosApp.urls` | 11,8 / 18,3 / 10,3 | 11,0 / 13,7 / 10,1 |
| **`django.setup()` + `PedidosApp.urls` (criterio 1)** | **200,4 / 226,4 / 159,4** | **176,5 / 243,6 / 150,7** |
| Archivo WSGI completo (lo que cuenta `ready in`) | 556,1 / 636,5 / 513,9 | 524,9 / 678,3 / 465,6 |
| `aplicacion_lista` (s) | no existe | 0,15 / 0,21 / 0,13 (n = 10) |
| Líneas `aplicacion_lista` por proceso | 0 | 1 (las 10) |
| Vistas o URL cargadas al terminar el archivo WSGI | No (10 de 10) | No (10 de 10) |
| WeasyPrint cargado tras importar las URL | No (10 de 10) | No (10 de 10) |
| Inicio de la cuenta tras el inicio de `django.setup()` | — | 11,9 ms (máximo 20,1) |

**Costo directo de la línea:** 0,0275 ms por llamada (mediana de 10 bloques de 100 llamadas a `_registrar_carga()` con el registro real; máximo 0,0298 ms). Importar el paquete `pedidos`: 0,5 ms antes, 0,4 ms después (`importtime`).

**Criterio de ≤ 5 ms.** La mediana bajó 23,9 ms y el máximo subió 17,2 ms: entre corridas, el equipo varía ± 30 ms, así que la comparación de procesos completos es ruido. La cifra que decide es el costo directo: **0,03 ms + 0 ms de importación, muy por debajo de 5 ms**.

**20 módulos de mayor tiempo acumulado** (`importtime manage.py check`, mediana de 3 corridas, ms):

| # | Antes | Después |
| -: | :---- | :------ |
| 1 | 235,8 `django.core.management` | 210,7 `django.core.management` |
| 2 | 138,8 `django.urls` | 134,2 `django.urls` |
| 3 | 137,4 `django.urls.base` | 132,9 `django.urls.base` |
| 4 | 136,1 `django.core.management.base` | 129,7 `django.http` |
| 5 | 134,2 `django.http` | 121,2 `django.core.management.base` |
| 6 | 133,7 `django.core.checks` | 118,7 `django.core.checks` |
| 7 | 112,8 `django.core.checks.caches` | 99,8 `django.core.checks.caches` |
| 8 | 103,5 `django.http.response` | 98,1 `django.http.response` |
| 9 | 91,6 `django.core.cache` | 86,6 `django.core.cache` |
| 10 | 90,5 `django.core.serializers.json` | 86,2 `django.core.serializers.json` |
| 11 | 89,4 `django.core.serializers` | 85,3 `django.core.serializers` |
| 12 | 88,9 `django.core.serializers.base` | 84,4 `django.core.serializers.base` |
| 13 | 88,9 `django.core.signals` | 84,2 `django.core.signals` |
| 14 | 88,2 `django.dispatch` | 83,9 `django.dispatch` |
| 15 | 88,1 `django.db.models` | 83,4 `django.dispatch.dispatcher` |
| 16 | 87,4 `django.dispatch.dispatcher` | 83,4 `django.db.models` |
| 17 | 80,4 `asyncio` | 77,7 `asyncio` |
| 18 | 63,0 `django.db.models.aggregates` | 59,5 `django.db.models.aggregates` |
| 19 | 58,9 `asyncio.base_events` | 55,7 `asyncio.base_events` |
| 20 | 50,9 `django.db.models.expressions` | 49,0 `django.db.models.expressions` |

Los 20 son de Django o de la biblioteca estándar. `django.core.management` lo carga `manage.py`; uWSGI no lo importa.

**Comparación con la 00-06 (AUD-01-011).** La 00-06 midió importar `pedidos.urls`: de 1.029,0 a 26,3 ms (2026-10-25). Hoy, `PedidosApp.urls` (incluye `pedidos.urls` y las vistas) toma 11,8 ms de mediana: el efecto sigue vigente. **Por qué la 00-06 no se ve en `ready in` [local; inferido para el servidor]:** las URL y las vistas se importan en la primera petición, no al ejecutar el archivo WSGI (10 de 10). Antes de la 00-06, WeasyPrint se pagaba en la primera respuesta, no en `ready in`.

## 3. Inventario de importaciones a nivel de módulo (paso 3) [código, local]

`git grep` de `^(import|from)` en `pedidos/` (sin pruebas ni migraciones) y lectura de `settings.py`. Costo: `importtime`, mediana de 3 corridas «antes» (acumulado | propio, ms).

| Módulo | Importa a nivel de módulo (fuera de Django y del propio paquete) | Costo | Decisión |
| :----- | :--------------------------------------------------------------- | :---- | :------- |
| `PedidosApp/settings.py` | `pathlib`, `os`, `dotenv`, `dj_database_url`, `django.utils.csp` | `dj_database_url` 13,4 \| 1,7 (7,0 «después»); `dotenv` 6,3 \| 0,9; `django.utils.csp` 3,5 \| 1,1 | < 50 ms: se deja |
| `pedidos.forms` | `datetime` | 5,8 \| 3,3 | Se deja |
| `pedidos.views` | `datetime`, `json`, `logging`, `decimal`, `os`; WeasyPrint **dentro** de la función (`views.py:1111`) | 5,7 \| 4,0 | Se deja; WeasyPrint sigue diferido |
| `pedidos.limite_acceso` | `hashlib`, `ipaddress`, `logging` | 1,4 \| 0,6 | Se deja |
| `pedidos.senales` | — | 1,3 \| 0,7 | Se deja |
| `pedidos.utils` | `datetime`, `contextlib`, `codecs`, `glob`, `re`, `logging`, `subprocess`, `os`, `tempfile` | 0,8 \| 0,8 | Se deja |
| `pedidos.validadores` | `re` | 0,8 \| 0,8 | Se deja |
| `pedidos.registro` | `logging`, `sys` | 0,6 \| 0,6 | Se deja |
| `pedidos.eventos` | `logging`, `datetime` | 0,5 \| 0,5 | Se deja |
| `pedidos.envio_unico` | `uuid` | 0,5 \| 0,5 | Se deja |
| `pedidos.sanitizar` | `nh3` **dentro** de la función (`sanitizar.py:28`) | 0,4 \| 0,4 | Se deja; `nh3` sigue diferido |
| `pedidos` (paquete) | `time` (desde la 05-01) | 0,5 → 0,4 | — |
| `pedidos.apps`, `pedidos.models`, `pedidos.admin` | Solo Django y el propio paquete (`models.py`: `datetime`) | No aparecen en `importtime` | Se deja |

**Ninguna pasa de 50 ms: no se difiere nada** (regla 8.9 no aplica). **Por qué faltan `pedidos.apps`, `models` y `admin` en `importtime` [inferido]:** Django las carga con `importlib.import_module()`, que no pasa por el registro de `-X importtime`; su costo queda dentro de `django.setup()`.

## 4. Prueba primero y línea en `ready()` (pasos 4 y 5)

**Prueba** (`pedidos/tests/test_arranque.py`, clase `LineaAplicacionListaTests`, 4 casos):

1. `pedidos.INICIO_CARGA` existe y es `float`.
2. `ready()` emite **una** línea `INFO` de `pedidos.apps` que calza con `^aplicacion_lista segundos=(\d+\.\d{2})$` (solo texto fijo y un número), sin `request`, y **sin consultas a la base** (`assertNumQueries(0)`).
3. Con `INICIO_CARGA = None`, `ready()` no levanta excepción y deja una línea `WARNING` `aplicacion_lista sin_cifra error=TypeError`.
4. Dos `GET` a `/accounts/login/` no producen ninguna línea `aplicacion_lista`.

**Antes de implementar:** `Ran 5 tests … FAILED (failures=1, errors=2)` (1, 2 y 3 fallan; la 4 pasa porque la línea aún no existe: es una protección contra regresiones). **Después:** `Ran 5 tests … OK`.

**Implementación:**

- `pedidos/__init__.py`: `INICIO_CARGA = time.perf_counter()`. **Dónde empieza la cuenta:** es el primer código de `pedidos` que corre; Django lo importa al configurar el registro (`settings.LOGGING` apunta a `pedidos.registro`), dentro de `django.setup()` y antes de cargar las aplicaciones (medido: 11,9 ms después del inicio de `django.setup()`). **Qué queda fuera:** arranque de Python y uWSGI, importar Django, leer `settings.py`, el middleware y la primera petición (URL y vistas).
- `pedidos/apps.py`: `ready()` llama a `_registrar_carga()`, que escribe `logger.info('aplicacion_lista segundos=%.2f', …)` con `logging.getLogger(__name__)` (registrador `pedidos.apps`, gobernado por `pedidos` en `INFO`; `settings.py` sin cambios). Si `INICIO_CARGA` falta o no es número, `getattr(…, None)` lleva a un `TypeError` que se captura (excepción concreta, regla 8.4) y se registra como `WARNING`; el arranque sigue. Sin `print`, sin base, sin petición: sin datos personales.
- **`ready()` también corre en `manage.py`** (una vez por proceso: `check`, `migrate`, `test`, `runserver`). Se ve una línea al inicio de `manage.py test` y de `check`; con `runserver`, dos al arrancar (vigilante y proceso que atiende) y una por recarga automática. En la consola de PythonAnywhere sale al correr `check --deploy`, sin ir a `server.log`. Documentado en `arranque-en-frio.md`, sección 4, y en la evidencia (B4).

## 5. Documento y comando de lectura (paso 7)

`docs/operacion/arranque-en-frio.md`: tramos del arranque, cifras de la 05-00 y de uWSGI con su fuente, reparto local (sección 3), qué mide cada línea, **que `aplicacion_lista` da un valor ≤ al tiempo real del `ready in` de uWSGI y que su aporte es la resolución de décimas**, el comando de lectura, qué no se corrige con código y las dos salidas de plataforma (D3) con costo y riesgo (precio del plan de pago: `PENDIENTE_DESARROLLADOR`, sin cifra inventada).

**Comando de lectura** (solo lectura; imprime por arranque `inicio | ready_in | aplicacion_lista | lista_a | ready_a`, nunca la línea cruda). Probado contra un `server.log` armado con el **formato real** que entregó el desarrollador [consola]: prefijo en hora de Chile, banner `*** Starting uWSGI … on [<hora UTC>] ***`, `WSGI app 0 (mountpoint='') ready in N seconds on interpreter … pid: 1 (default app)`, líneas `🔵 nivel=INFO registrador=… mensaje="…"`, otras líneas de uWSGI (una con una IP inventada), un archivo rotado y uno comprimido. Resultado: 6 arranques bien unidos (uno de octubre sin `aplicacion_lista`, uno con `sin_cifra`, uno fallido sin `ready in`), cruce de medianoche correcto, filtro `DESDE_CL` correcto y **0 apariciones de IP, `pid` o dirección del intérprete** en la salida. No probado en el servidor. Se agregó la columna `ready_a` para aclarar la discrepancia de la sección 7.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `pedidos/__init__.py` | `INICIO_CARGA` con docstring de qué cuenta y qué no |
| `pedidos/apps.py` | Línea `aplicacion_lista` en `ready()` |
| `pedidos/tests/test_arranque.py` | Clase `LineaAplicacionListaTests` (4 pruebas) |
| `docs/operacion/arranque-en-frio.md` | Nuevo |
| `_planificacion/10_epicas/epica-05-rendimiento/iteracion-05-01-…md` | Corrección de la premisa; estado En revisión |
| `../../10_epicas/epica-05-rendimiento/evidencia-05-rendimiento/evidencia-05-01.md` | Nueva |
| `_planificacion/10_epicas/epica-05-rendimiento/definicion-epica-05.md` | Precisión corregida (tachado) y estado |
| `_planificacion/99_bitacora/epica-05-rendimiento/bitacora-05-01-analisis.md` | Corrección fechada (tachado) |
| `_planificacion/99_bitacora/epica-05-rendimiento/bitacora-05-01.md` | Esta bitácora |
| `_planificacion/00_producto/auditoria-tecnica.md` | AUD-05-032 (tachado y estado), AUD-01-011 (estado) y notas de la 05-01 |
| `_planificacion/00_producto/registro-pendientes.md` | Iteración activa, próximo hito, tabla e historial |
| `.claude/hooks/bloquear_lectura_env.py` | **Editado por el desarrollador**, no por el agente |

## Verificación

- `python manage.py test pedidos` → **529 pruebas, `OK (expected failures=3)`** (865 s; las 3 fallas esperadas son R8, R9 y R15). En toda la salida aparece **una** línea `aplicacion_lista` (la del arranque del proceso): no se repite por petición ni por prueba
- `python manage.py test pedidos` antes del cambio → 525 pruebas, `OK (expected failures=3)` (723 s)
- `python manage.py check` → `System check identified no issues (0 silenced).`
- `python manage.py makemigrations --check --dry-run` → `No changes detected` (código 0)
- `git diff --stat` → sin `settings.py`, `wsgi.py`, `requirements.txt`, modelos, migraciones, plantillas ni `index.js`
- Revisión de pantallas: no aplica (no cambian pantallas)

## Migraciones

- Ninguna.

## Criterios de aceptación

- [x] 1. Tabla antes/después de `django.setup()` + `PedidosApp.urls` (10 repeticiones) y los 20 módulos de `importtime`; la línea cuesta 0,03 ms (≤ 5 ms). La diferencia entre procesos completos es ruido (± 30 ms; sección 2)
- [x] 2. Inventario en la sección 3; ninguna importación > 50 ms
- [x] 3. La prueba falla antes (`failures=1, errors=2`) y pasa después; suite en verde (arriba)
- [x] 4. `check` sin errores; `makemigrations --check --dry-run` sin cambios
- [ ] 5. Día 0 en producción: pendiente del desarrollador ([evidencia-05-01](../../10_epicas/epica-05-rendimiento/evidencia-05-rendimiento/evidencia-05-01.md))
- [x] 6. `docs/operacion/arranque-en-frio.md` con cifras y fuentes, método de lectura y límite
- [x] 7. `git diff --stat` sin archivos prohibidos
- [x] 8. Notas en AUD-05-032 (acotado y documentado), AUD-01-011 (resuelto en 05-01) y AUD-04-005; registro y definición alineados

## Decisiones tomadas

- **Inicio en `pedidos/__init__.py`**, no en `apps.py`: se importa antes (al configurar el registro), así la cuenta cubre más de la carga.
- **Registrador `pedidos.apps`** (convención `getLogger(__name__)`), gobernado por `pedidos` en `INFO`: no hubo que tocar `settings.py`.
- **Dos decimales** en la línea: la resolución útil es de décimas; el segundo decimal no cuesta nada.
- **Captura solo de `TypeError`** gracias a `getattr(…, None)`: sin captura amplia.
- **El criterio de 5 ms se decide con el costo directo** de la línea, porque el ruido entre procesos es mayor que el efecto.

## Pendientes y riesgos

- **Día 0** (criterio 5): pasos en la evidencia. Respaldo previo: `despliegue.md`, sección 2, punto 5, lo pide para el primer despliegue de una fase (este es el primero de la fase 5); el cambio no toca datos: decide el desarrollador.
- **Discrepancia [doc frente a consola]:** el registro de despliegues del 2026-11-19 anota de 7 a 27 s entre «Starting» y «listo», mientras que desde el 2026-10-28 todos los `ready in` son ≤ 3 s. O «listo» era otra línea, o uWSGI tarda en empezar a cargar después de `Starting uWSGI` (tramo 2, no código). La columna `ready_a` del día 0 lo aclara.
- **Los 53 s y 13 s de `ready in`** son anteriores al 2026-10-28; no se explican aquí. **El caso de 56,8 s del 2026-11-23** no coincide con ninguna carga ≥ 3 s (desde el 28-oct solo hay dos de 3 s, el 06-nov y el 19-nov) [inferido]: no lo explica la carga de Django.
- **El hook no ve los procesos hijos:** solo revisa el script nombrado en el comando. Limitación de diseño informada al desarrollador.
- **En este repositorio actúa también un hook de otro proyecto** (`guardian.sh`, plugin `arriendo-playbook`): bloqueó una búsqueda que contenía «.env». Informado.

## Commit sugerido

`Épica 5 - Iteración 05-01: línea aplicacion_lista en ready() para medir el arranque en frío, corrige la premisa (ready in de uWSGI) y documenta el límite de la hibernación` (171 caracteres, contados con `len()`)
