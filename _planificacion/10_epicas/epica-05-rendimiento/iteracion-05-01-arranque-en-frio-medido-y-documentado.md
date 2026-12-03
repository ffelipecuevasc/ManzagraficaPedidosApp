# Iteración 05-01 · Arranque en frío: medido y documentado

- **Épica:** 05 · Rendimiento del servidor
- **Estado:** ~~**Pendiente (redactada el 2026-11-30; decisiones D1 a D4 resueltas por el desarrollador).**~~ ~~**En revisión (2026-12-01): ejecutada en local (criterios 1 a 4, 6 y 7 cumplidos; 8 con notas); falta el día 0 en producción (criterio 5, [evidencia-05-01](evidencia-05-rendimiento/evidencia-05-01.md)).**~~ **Terminada (2026-12-01) · verificada en producción:** `v5.1-arranque-medido` (`c16bc90`), un solo `Starting uWSGI` a las 10:12:48, `aplicacion_lista=0.33s` con `ready_in=2s`, 0 errores nuevos [consola] (criterio 5); notas y registros alineados (criterio 8). Siguen **sin explicar** la diferencia del registro de despliegues del 2026-11-19 y el caso de 56,8 s del 2026-11-23. Cierre: [bitacora-05-01-cierre](../../99_bitacora/epica-05-rendimiento/bitacora-05-01-cierre.md); [evidencia-05-01](evidencia-05-rendimiento/evidencia-05-01.md). Análisis previo: [bitacora-05-01-analisis](../../99_bitacora/epica-05-rendimiento/bitacora-05-01-analisis.md). Ejecución: [bitacora-05-01](../../99_bitacora/epica-05-rendimiento/bitacora-05-01.md).
- **Origen:** subfase 5.1 del plan (`plan-de-trabajo.md:442-446`) y AUD-05-032 (Media, propuesta), que llega aquí **por excepción explícita a la RDA-022** (decisión del 2026-11-30) [doc].
- **Tipo:** **medición e instrumentación con un cambio mínimo de código.** No promete acelerar el arranque solo: lo mide y documenta su límite.
- **Depende de:** 05-00 Terminada [doc]. Versión estable vigente: `v14.4-fecha-entrega` [doc].
- **RDA relacionadas:** RDA-004 (plan gratuito, un worker, hibernación: **no cambia**), RDA-007 (un despliegue, un propósito), RDA-014 (05-04 y 05-05 no se reasignan; una iteración nueva sería la 05-07), RDA-021 (sin esperas), RDA-022 (excepción de AUD-05-032).
- **Hallazgos que toca:** AUD-05-032 (pasa a «acotado y documentado», no a resuelto), AUD-01-011 (cierre posible de la parte 05-01: inventario de importaciones), AUD-04-005 (nota; sigue Abierto por la parte del navegador, 08-01). **AUD-04-002 no se reabre.** AUD-05-035 solo se tiene presente.
- **Cambio de esquema:** ninguno.
- **Respaldo previo, etiqueta y despliegue:** **sí, un despliegue pequeño** (por el paso 4). ~~Etiqueta propuesta `v5.1-arranque-medido`: `PENDIENTE_DESARROLLADOR` (la elige el desarrollador).~~ **Etiqueta `v5.1-arranque-medido` sobre `c16bc90`, desplegada el 2026-12-01 con respaldo previo `VÁLIDO` 20 de 20 [consola].** Retroceso a `v14.4-fecha-entrega`. Respaldo previo: según `despliegue.md` (no hay migración; lo decide el desarrollador, como en las iteraciones sin esquema).
- **Archivos que tocó la ejecución (2026-12-01):** `pedidos/__init__.py` (inicio de la cuenta), `pedidos/apps.py`, `pedidos/tests/test_arranque.py`, `docs/operacion/arranque-en-frio.md` y `_planificacion/`. ~~**Archivos que tocará la ejecución:** `pedidos/apps.py` (y quizá `pedidos/__init__.py`), una prueba nueva en `pedidos/tests/`, `docs/operacion/arranque-en-frio.md` (nuevo), `_planificacion/`.~~ **Sin** `settings.py`, `wsgi.py`, `requirements.txt`, modelos, migraciones, plantillas ni `index.js`.

## Objetivo

Separar, con datos, cuánto de la espera de un arranque solo (mediana 5,66 s) es de la aplicación y cuánto de la plataforma; dejar confirmado en local que ya no hay importaciones pesadas al arrancar; y documentar el límite que impone la hibernación del plan gratuito para no perseguirlo indefinidamente.

## Problema, con la evidencia de la 05-00 [consola, 2026-10-28 a 2026-11-30]

- 35 arranques: **22 con clic de recarga** (primera respuesta mediana 0,50 s, n = 16) y **13 solos**, ≈ 1 cada 2,6 días [inferido].
- De los 13 solos, **9 con espera visible de 5,00 a 7,97 s (mediana 5,66 s)**; 5 de esos 9 fueron 499, así que son **mínimos**. **6 de 13 fallaron al primer intento** (5 × 499 y 1 × 502).
- 3 arranques solos sin espera visible por el orden de término de `access.log` [dicho].
- Caso aparte de 56,8 s (2026-11-23), sin explicar: **no entra** en estas cifras.
- ~~**«Django carga en ≈ 2 s; el resto es la plataforma» es inferido** (AUD-05-032): nadie lo midió en el servidor. Hoy `server.log` dice cuándo empieza uWSGI, pero no cuándo termina de cargar Django.~~ **Premisa falsa, corregida el 2026-12-01 (sección siguiente):** uWSGI ya escribe en `server.log`, en cada arranque, cuánto tardó en cargar la aplicación.
- Inventario de hoy [código]: WeasyPrint y `nh3` ya se importan dentro de su función; el resto de `pedidos/` importa solo Django y la biblioteca estándar. **No hay una importación pesada evidente que diferir.**

## Corrección de la premisa (2026-12-01, desarrollador)

uWSGI escribe en `server.log`, en cada arranque, la línea `WSGI app 0 (mountpoint='') ready in N seconds …`, con resolución de 1 s. Es el tiempo que tardó en ejecutar el archivo WSGI, es decir, en cargar Django y la aplicación. **La carga de Django sí estaba registrada; nadie la había leído.** Indicio previo en el repositorio [doc]: el registro de despliegues anota que el 2026-11-19 uWSGI «reinicia a las 11:23:50 y queda listo a las 11:24:07, según `server.log`» (`docs/operacion/despliegue.md`, sección 5).

**Cifras [consola, 2026-12-01; `server.log` del 2026-01-13 al 2026-11-30, leídas por el desarrollador]:**

| `ready in` | 0 s | 1 s | 2 s | 3 s | 4 s | 5 s | 6 s | 8 s | 13 s | 53 s | Total |
| :--------- | --: | --: | --: | --: | --: | --: | --: | --: | ---: | ---: | ----: |
| Arranques | 3 | 87 | 58 | 14 | 6 | 2 | 1 | 1 | 1 | 1 | **174** |

- **Mediana 1 s; 148 de 174 (85 %) ≤ 2 s** [consola; el porcentaje lo calculó el agente].
- **Desde el 2026-10-28 (ventana de la 05-00): 33 de 35 arranques ≤ 2 s**; los otros 2, de 3 s (2026-11-06 y 2026-11-19) [consola].
- **La cola de ≥ 3 s (26 casos) está repartida de enero a noviembre**, no solo antes de la 00-06 [consola].
- **2026-10-27: una carga de 8 s**, el día de los arranques sin clic de AUD-05-035 [consola]. [inferido: podría explicar la espera que se atribuyó a recargas del cliente.]
- **Reparto de la espera de un arranque solo [inferido, casos del 2026-11-06 y del 2026-11-30]:** la petición llega ≈ 3 a 4 s **antes** de `Starting uWSGI`; la carga toma ≈ 1 a 2 s; la vista, casi nada. La parte de la plataforma (despertar antes de que uWSGI empiece) es la mayor.

**Qué cambia para la 05-01:** la cifra de Django en el servidor ya existe (mediana 1 s, no «≈ 2 s»). La línea nueva `aplicacion_lista` (paso 5) **se mantiene**, pero su valor es otro: **resolución de décimas** (se escribe con dos decimales; uWSGI da segundos enteros) y **que la cifra sale de la propia aplicación**. Nace cuando Django ya empezó a cargar (`pedidos/__init__.py` se importa después de `PedidosApp/settings.py`), así que **siempre dará un valor ≤ al `ready in` de uWSGI**. En producción se leen las dos líneas juntas (paso 7).

## Conceptos clave

**Arranque en frío.** El primer proceso que atiende después de estar apagado. Antes de responder tiene que: (1) la plataforma lo despierta y arranca uWSGI; (2) Python importa Django y la aplicación; (3) se atiende la primera petición. Con clic de recarga, (1) y (2) pasan **antes** de que llegue el usuario; en un arranque solo, el usuario espera las tres.

**Por qué medir antes de optimizar.** Si la parte de Django fuera 0,5 s, recortarla a la mitad ahorra 0,25 s de 5,66: el usuario no lo nota. La cifra decide si vale la pena seguir.

**`python -X importtime`.** Opción de Python que imprime cuánto tarda cada importación. Sirve en local para ver qué módulo pesa.

```text
# Ejemplo (no es código del proyecto): cómo se lee una línea
import time: self [us] | cumulative | imported package
import time:      1520 |      48210 | django.contrib.admin
```

**`AppConfig.ready()`.** Django llama a este método una sola vez, cuando terminó de cargar todas las aplicaciones. Es un punto seguro para dejar una línea de registro «la aplicación está lista», sin depender del archivo WSGI del servidor (D4).

```python
# Ejemplo (no es código del proyecto): idea general
import logging, time
INICIO = time.monotonic()          # se toma lo más temprano posible

class MiConfig(AppConfig):
    def ready(self):
        logging.getLogger(__name__).info("aplicacion_lista segundos=%.2f", time.monotonic() - INICIO)
```

**Cómo se separan las partes en producción.** `server.log` tendrá ~~dos~~ **tres** líneas con hora: `Starting uWSGI`, **`WSGI app 0 … ready in N seconds` (ya existía; corrección del 2026-12-01)** y `aplicacion_lista`. La diferencia es arranque de uWSGI + carga de Django. La espera total que vio el usuario sale de `access.log`. Lo que sobra es plataforma y primera petición [método; se valida en el paso 7].

## Decisiones resueltas (desarrollador, 2026-11-30)

| # | Tema | Decisión |
| :- | :--- | :------- |
| D1 | Alcance | **Medir + documentar:** medición local (P1), línea de registro de carga en cada arranque real (P2) y documento del límite (P5). Sin precarga (P3) ni recorte de `INSTALLED_APPS` (P4) |
| D2 | Verificación | **Local + día 0; el resto a demanda.** Se cierra con la cifra local y con la línea visible tras el Reload del día 0. Los arranques solos se leen a demanda o en la 05-06; **no bloquean** (RDA-021) |
| D3 | Plataforma | **Fuera; solo se documentan** «mantener despierta» y plan de pago, con costo y riesgo. RDA-004 no cambia |
| D4 | Dónde mide | **`pedidos/apps.py`, `ready()`.** No es archivo de configuración y funciona use o no el servidor `PedidosApp/wsgi.py` |

## Pasos de ejecución (en orden)

1. **Leer** registro, esta iteración, RDA citadas y `DESIGN.md` no aplica (sin pantallas). *Por qué:* `AGENTS.md`, sección 3.
2. **Medición local «antes»** con la base de pruebas en Docker: `python -X importtime manage.py check` (filtrado a los 20 módulos de mayor tiempo acumulado) y el tiempo de `django.setup()` + importar `PedidosApp.urls`, 10 repeticiones, mediana y máximo. Script en la carpeta temporal del agente, no en el repositorio. *Por qué:* confirma el efecto de 00-06 con el mismo método (importar `pedidos.urls`: 1.029,0 → 26,3 ms el 2026-10-25, AUD-01-011) y da la cifra local de Django.
3. **Inventario escrito** de importaciones a nivel de módulo (`pedidos/` y `settings.py`) con su costo de `importtime`. Si una pesa > 50 ms y la usa una sola vista, se difiere (regla 8.9); si no, se deja constancia. *Por qué:* plan 5.1, segundo punto.
4. **Prueba primero:** una prueba que exige que, al ejecutarse `ready()`, se emita **una** línea `INFO` del registrador `pedidos` con `aplicacion_lista` y `segundos=` numérico, sin datos personales. Falla hoy. *Por qué:* regla 8.15.
5. **Implementar la línea en `ready()`**, tomando el inicio en `pedidos/__init__.py` o en el módulo de `apps.py` (lo que se importe primero; se documenta cuál y qué queda fuera de la cuenta). Debe usar `logging`, nunca `print` (regla 8.8), y no puede hacer fallar el arranque: si el cálculo falla, se registra y sigue (regla 8.4). *Por qué:* da la cifra de Django en cada arranque real sin esperar días.
6. **Medición local «después»:** repetir el paso 2. La línea nueva no puede sumar más de 5 ms [criterio]. *Por qué:* la instrumentación no debe empeorar lo que mide.
7. **Documento** `docs/operacion/arranque-en-frio.md`: qué es la hibernación, las cifras de la 05-00, el reparto medido (local) y el método para leerlo en producción (comando de solo lectura que imprime pares `Starting uWSGI` / `aplicacion_lista` con su diferencia, sin la línea cruda), qué **no** se corrige con código, y las dos salidas de plataforma (D3) con su costo y riesgo, como decisión del desarrollador. *Por qué:* plan 5.1, «aceptar el límite».
8. **Verificación** (`AGENTS.md`, sección 10, paso 5): suite, `check`, `makemigrations --check --dry-run`. Sin revisión de pantallas (no cambian).
9. **Evidencia de producción** (`evidencia-05-rendimiento/evidencia-05-01.md`): pasos para el desarrollador: respaldo si lo decide, etiqueta, checkout, **un** Reload, comando de reinicios (`despliegue.md`, 3.6) y comando del documento del paso 7. *Por qué:* el agente no accede a PythonAnywhere.
10. **Bitácora, registro y auditoría.** Notas en AUD-05-032, AUD-01-011 y AUD-04-005.

## Qué se aprende

- A medir antes de optimizar y a separar el costo propio del ajeno.
- A leer `importtime` y a decidir qué diferir con una cifra, no con una intuición.
- A instrumentar con una línea de registro barata y segura, en vez de esperar días a que ocurra el evento.
- A aceptar un límite de la plataforma y dejarlo escrito para no volver a perseguirlo.

## Criterios de cierre (medibles)

| # | Criterio |
| :- | :------- |
| 1 | Tabla local antes/después: mediana y máximo de 10 repeticiones de `django.setup()` + importar `PedidosApp.urls`, y los 20 módulos de mayor `importtime`; el «después» no supera al «antes» en más de 5 ms |
| 2 | Inventario de importaciones a nivel de módulo escrito en la bitácora, con decisión por cada una de más de 50 ms |
| 3 | La prueba del paso 4 falla antes y pasa después; `python manage.py test pedidos` en verde salvo R8, R9 y R15 (fallas esperadas) |
| 4 | `check` sin errores y `makemigrations --check --dry-run` sin cambios |
| 5 | Día 0 [consola]: tras **un** Reload, `server.log` muestra **un** `Starting uWSGI` y **una** `aplicacion_lista` con su cifra; `server.log` y `error.log` sin errores nuevos desde el arranque |
| 6 | `docs/operacion/arranque-en-frio.md` existe con las cifras de la 05-00 (con su fuente), el método de lectura y el límite |
| 7 | Sin cambios en `settings.py`, `wsgi.py`, `requirements.txt`, modelos, migraciones ni plantillas (`git diff --stat`) |
| 8 | Notas en AUD-05-032 (acotado y documentado), AUD-01-011 y AUD-04-005; registro y definición alineados |

**No es criterio:** ver un arranque solo después del despliegue (D2, RDA-021). Si ocurre antes del cierre, se anota; si no, lo lee la 05-06 o una lectura a demanda.

## Regresiones

- Ninguna regresión nueva de `pedidos/tests/` pasa a verde. La prueba del paso 4 es de la iteración.
- Vigilar: que `ready()` no consulte la base (Django lo desaconseja y fallaría en un arranque con la base caída); que la línea no se repita en cada petición; que no salga en la consola de `manage.py` como ruido en las pruebas (nivel `INFO` del registrador `pedidos`, ya configurado así en `settings.py:373`).

## Riesgos

- **El inicio de la cuenta no incluye todo:** lo que Python y uWSGI hacen antes de importar `pedidos` queda fuera. Por eso se lee junto con la hora de `Starting uWSGI` (resolución de 1 s) **y con el `ready in` de uWSGI (corrección del 2026-12-01)**.
- ~~**El reparto puede salir distinto del ≈ 2 s inferido.** Es el propósito: se corrige AUD-05-032 con la cifra.~~ **Salió distinto (2026-12-01):** el `ready in` de uWSGI da mediana 1 s en 174 arranques [consola]; AUD-05-032 se corrige con esa cifra.
- **Una línea más por arranque en `server.log`:** ≈ 35 por mes [inferido]; despreciable para el disco.
- **Pocos arranques solos:** la cifra de producción llegará de a poco; la 05-06 la recoge.

## Reversión

Retroceso a `v14.4-fecha-entrega` y un Reload (`retroceso.md`, caso 1). Sin migraciones ni datos que revertir. La línea de registro es solo lectura del reloj.

## Qué NO incluye

- Precargar URL o plantillas (P3) ni recortar `INSTALLED_APPS` o `MIDDLEWARE` (P4) (D1).
- «Mantener despierta» la aplicación con peticiones periódicas o pasar a un plan de pago (D3): se documentan como decisiones del desarrollador; RDA-004 no cambia.
- El caso de 56,8 s, AUD-05-035, AUD-05-033 (PDF) y AUD-05-034 (acceso).
- Métricas del navegador (08-01), consultas por fila (05-02) e índices (05-03).
- Cualquier cambio de la Épica 14.
