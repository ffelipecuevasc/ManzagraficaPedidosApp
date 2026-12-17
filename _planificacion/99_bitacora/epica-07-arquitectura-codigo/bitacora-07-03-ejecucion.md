# Bitácora 07-03 · Modelos por dominio (ejecución en local)

- **Fecha:** 2026-12-16
- **Iteración:** [07-03 · Modelos por dominio](../../10_epicas/epica-07-arquitectura-codigo/iteracion-07-03-modelos-por-dominio.md)
- **Agente:** Claude Code (Sonnet 5.5)
- **Alcance:** pasos 0 a 11, bloques A a D, en una sola pasada.
- **Base:** `main`, `8a803e3` (solo documentos sobre `f568d33`), árbol limpio al empezar [verificado con `git status --short`].
- **Estado final:** **`Terminada` (2026-12-17)**, tras el despliegue del 2026-12-16 como `v7.4-modelos-dominio` y su día 0 (apartado «Día 0 en producción», al final; **con dos advertencias**: el arranque en el borde alto, y ninguna operación real del negocio). ~~**En revisión.** Sin commit, etiqueta ni despliegue; la iteración **no** está `Terminada` (falta el despliegue y su día 0).~~ El cuerpo de esta bitácora, hasta «Commit sugerido», es de la ejecución en local del 2026-12-16 y no se reescribió.
- **Marcas:** [verificado] lo medí o ejecuté; [dicho] lo afirmó el desarrollador; [derivado] cálculo mío sobre datos verificados; [inferido] deducción no comprobada.
- **Dónde quedaron los temporales:** carpeta temporal del agente (`scratchpad/`, fuera del repositorio): scripts de volcado, medición y comprobación, las salidas de la línea base y las copias de referencia para las mutaciones.

## Resumen

`pedidos/models.py` (364 líneas, diez modelos) pasó a un paquete `pedidos/models/` con seis módulos por dominio (`clientes`, `productos`, `pedidos`, `pagos`, `cotizaciones`, `registros`) y un `__init__.py` que reexporta los diez modelos con `__all__` (excepción declarada a «`__init__` sin reexportar», D2). Cada modelo se copió tal cual. No hay migraciones y ninguna importación cambió. Se agregaron ocho guardias en `test_capas.py`, se reapuntaron las citas de `logica-de-negocio.md` y tres comentarios de código, y se escribieron la sección 3.23 de `despliegue.md` y el apartado 2.7 de `arranque-en-frio.md`.

## Decisiones nuevas (dichas por el desarrollador el 2026-12-16, al pedir la ejecución)

| # | Decisión | Dónde quedó |
| :- | :------- | :---------- |
| P1 | Medir `import_models` además de `importtime`: en local con un script temporal fuera del repositorio; en el servidor, un comando corto en `despliegue.md`, 3.23, sin archivo nuevo | 3.23, B.1 y B.4; `arranque-en-frio.md`, 2.7 |
| P2 | Quedan las guardias 5, 7 y 8 | `test_capas.py` |
| P3 | El día 0 incluye `makemigrations --check --dry-run` y `showmigrations pedidos` en el servidor, antes del Reload | 3.23, B.5 |
| — | La etiqueta `v7.4-modelos-dominio` sigue como propuesta | 3.23 y registro |

Registradas como resueltas en la iteración, esta bitácora y el registro; la fila abierta «Complemento de la medición de arranque» se cierra.

## Qué se leyó

La iteración 07-03 completa y su bitácora de redacción, `definicion-epica-07.md`, `registro-pendientes.md` (la sección 0, las filas de la 07-03 y la fila abierta, por recortes de línea), `AGENTS.md`, `pedidos/models.py` completo, `pedidos/tests/test_capas.py` completo, `despliegue.md` (3.21 a 3.22 y la sección 5), `arranque-en-frio.md` (2.5 a 8), la plantilla de bitácora de `_planificacion/README.md`, `docs/operacion/pruebas.md` (11.3 a 11.9) y las 30 líneas de `logica-de-negocio.md` que nombran `models.py`.

## Paso 0 · Deriva [verificado]

| Comando | Resultado |
| :------ | :-------- |
| `git log --oneline f568d33..HEAD -- pedidos/ PedidosApp/` | vacío |
| `git status --short` | vacío |
| `wc -l pedidos/models.py` y `ls pedidos/migrations` | 364 y 12 migraciones (0001 a 0012): los números de la iteración valen |

## Paso 1 · Línea base [verificado]

Todo con la base de pruebas y datos inventados; nada contra la réplica ni producción.

| Qué | Resultado |
| :-- | :-------- |
| Suite | **1.055 pruebas, `OK`, 2 omitidas**, 1.579,9 s (con el equipo en uso paralelo) |
| `check` / `makemigrations --check --dry-run` | sin problemas / `No changes detected` |
| `showmigrations pedidos` | **6 de 12 aplicadas** en la base local (0001 a 0006; la 0007 a la 0012, sin aplicar). Ver el hallazgo 3 |
| Volcado «antes» | dos corridas idénticas, 40.706 bytes: 10 modelos, 77 campos y relaciones, 61 elementos propios; globales sin definir: vacío |
| `importtime` (`python -X importtime manage.py check`, 3 corridas, máquina libre) | `pedidos.views` acumulado 49,3 · 30,8 · 32,0 ms (mediana **32,0**); `pedidos.forms` 14,2 · 7,7 · 9,5 ms (mediana 9,5); ninguna línea `pedidos.models` |
| `import_models` (7 corridas, un proceso por corrida) | 11,35 · 6,06 · 11,53 · 6,01 · 7,23 · 11,24 · 7,41 ms; mediana **7,41**, rango 6,01 a 11,53 |
| `wc -l pedidos/models.py` | 364 |

## Paso 2 · Guardias en rojo [verificado]

Se agregaron a `test_capas.py` (y a su docstring, que declara la excepción de D2): `PaqueteDeModelosTests` (guardias 1, 2 y 6), `DependenciasDeModelosTests` (3, 4, 5 y 8) y `NadieImportaUnSubmoduloDeLosModelosTests` (7). Una ayuda, `modulos_de_modelos`, exige que la carpeta exista y que los módulos sean exactamente los seis de D1: sin ella, un `glob` sobre una carpeta inexistente da una lista vacía y las guardias pasarían sin mirar. **Resultado antes de la mudanza:** 31 pruebas, **8 fallan** (7 por «`pedidos/models/` no existe» y 1 porque `models.py` todavía existe) y las 23 anteriores pasan: fallan por lo que corresponde, no por sintaxis.

## Pasos 3 a 5 · La mudanza [verificado]

- Los seis módulos y el `__init__.py` se escribieron **con la herramienta de edición de archivos**; para no depender de mi tipeo, un script de solo lectura (fuera del repositorio) cortó por rangos de líneas los bloques del `models.py` original y los dejó en un borrador, y cada archivo escrito se comparó con `cmp` contra su borrador: los seis, idénticos. Después `models.py` se eliminó (D3).
- **Reparto de importaciones:** cada módulo importa solo lo que usa (tabla E2): `clientes` (`models`, `..validadores`), `productos` (`models`), `pedidos` (`User`, `models`, `Sum`, `timezone`, `.clientes`, `.productos`), `pagos` (`User`, `models`, `timezone`, `.pedidos`), `cotizaciones` (`timedelta`, `models`, `transaction`, `Max`, `timezone`, `.clientes`, `.productos`), `registros` (`User`, `models`, `timezone`). Cada módulo lleva un docstring con su dominio. El `__init__.py` explica por qué reexporta, importa en el orden de D1 y define `__all__`.
- **Verificación inmediata:** `check` sin problemas; `makemigrations --check --dry-run` → `No changes detected`; `showmigrations pedidos` igual (6 de 12); **volcado «después»: `modelos identicos: True`**; globales sin definir vacíos en los siete módulos; las 31 pruebas de `test_capas` en verde. Cambian solo lo informativo: `__module__`, los siete módulos cargados y el orden de registro (`Cliente, Producto, Pedido, ItemPedido, Pago, SecuenciaFolio, Cotizacion, ItemCotizacion, HistorialBD, RegistroEvento`, el previsto en D1).
- **Comprobación de «tal cual»:** un script de solo lectura confirma que cada una de las 10 clases (con el comentario que la precede) aparece idéntica en exactamente un módulo y que el multiconjunto de líneas no vacías del original es el de los módulos nuevos, salvo las cabeceras: `IDENTICO`. **El `git diff -M -C --color-moved` de la iteración no se pudo usar**: los archivos nuevos no están en el índice y `git add` no lo ejecuto yo.
- **Pruebas dirigidas** (`test_rut_folio`, `test_cotizaciones`, `test_dinero`, `test_pedidos`, `test_eventos`, `test_historial_clientes`, `test_selectores`, `test_servicios_*` y `test_capas`): **293 pruebas, `OK`**, 247,9 s. En la salida de las pruebas aparece `mysql.W002` (modo estricto de MySQL), que también estaba en la línea base.
- **Cierre del bloque B (paso 5):** **1.063 pruebas, `OK`, 2 omitidas**, 1.044,1 s: las 1.055 de antes más las 8 guardias.

## Paso 5 bis · Arranque «después» (local, máquina libre) [verificado]

| Qué | Antes | Después |
| :-- | :---- | :------ |
| `import_models`, 7 corridas | 6,01 · 6,06 · 7,23 · 7,41 · 11,24 · 11,35 · 11,53 ms; mediana **7,41** | 8,83 · 8,88 · 10,22 · 11,84 · 12,66 · 12,69 · 17,24 ms; mediana **11,84** |
| `importtime`, `pedidos.views`, 3 corridas | 49,3 · 30,8 · 32,0 ms; mediana 32,0 | 29,2 · 36,6 · 28,2 ms; mediana 29,2 |
| `importtime`, `pedidos.forms`, 3 corridas | 14,2 · 7,7 · 9,5 ms; mediana 9,5 | 10,0 · 7,7 · 13,8 ms; mediana 10,0 |
| Submódulos de `pedidos.models` en `importtime` | 0 | 6 (suma de tiempo propio 8,2 · 14,6 · 15,1 ms) |

**Aumento de `import_models`: +4,43 ms (+60 %)** [derivado], dentro de lo esperado en la iteración (de unos 3 a unos 13 ms [inferido]) y del tamaño de la dispersión (± 5 ms: los rangos se solapan). **Se avisa; no bloquea** (D6). `pedidos.views` y `pedidos.forms` no se mueven de forma atribuible (cambian dentro del ruido y en sentidos distintos). La referencia del 2026-12-16 de la redacción (7,1 ms, mediana de 7) coincide con el «antes» de hoy (7,4 ms).

## Bloque C · Citas y comentarios (D4) [verificado]

- **Tres comentarios de código** (`services/pedidos.py`: `models/registros.py::RegistroEvento`; `test_fechas_locales.py`: `models/cotizaciones.py::Cotizacion.fecha_emision`; `scripts/diagnostico/linea_base.sql`: «los modulos de pedidos/models/», sin tildes, como el resto de ese archivo). Pruebas dirigidas de esos archivos y de `test_capas`: **130 `OK`**. `test_fechas_locales.py` conserva sus finales de línea CRLF.
- **`logica-de-negocio.md`** (con permiso del desarrollador, pedido por la herramienta): las 28 líneas con `models.py:NNN` reapuntadas a `models/<módulo>.py::<Clase>.<campo o método>`, **sin números de línea**. Lo que las listas de números dejaban implícito (por ejemplo `:110, :143, :147…`) ahora se nombra. La línea 3 (aviso del encabezado) lleva una frase nueva: las citas históricas de otros documentos se refieren al archivo único anterior a la `v7.4`, y el `models.py` de la lista de archivos con citas vigentes queda tachado; la línea 571 (historia del documento) conserva el texto y suma una nota fechada. **30 líneas cambiadas**, finales de línea LF. Las citas de `forms.py`, `utils.py`, `mantencion.py`, `admin.py` y las plantillas no se tocaron.
- **Comprobación:** un script de solo lectura extrae cada `models/<módulo>.py::<Clase>[.<nombre>]` del documento y comprueba con `ast` que el módulo, la clase y el nombre existen: **50 citas, 0 sin resolver, 0 `models.py:NNN` restantes**. (En la lista de nombres que cita el documento, `Producto.iva` se agregó a la línea 45: la frase la nombraba y la cita antigua no.)

## Paso 8 · Mutaciones [verificado]

Antes se tomó una copia de los siete módulos y de `test_capas.py`. Cada mutación se hizo, se corrió lo que debía verse en rojo, se deshizo a mano y se confirmó con `cmp` contra la copia (los rastreados, además, con `git diff`: `admin.py` sin cambios). Resultado en la tabla de «Resultado de la ejecución» de la iteración. **Las nueve se vieron en rojo.** Tres precisiones sobre lo que proponía la tabla:

1. **M1:** `makemigrations --check` **no** se pone en rojo (la tabla lo esperaba): `SecuenciaFolio` se define en `cotizaciones.py`, que se importa por `Cotizacion`; Django la registra aunque el `__init__.py` no la nombre. Solo la guardia 2 lo ve.
2. **M2:** con el modelo en un módulo ya importado, `makemigrations` propone crearlo (`0013_modelodemutacion`, con `--dry-run`: no se creó); con el modelo en un **séptimo módulo que nadie importa** (M2b, extra), Django no lo registra y `makemigrations` dice `No changes detected`: las guardias son la única defensa.
3. **M3 y M8:** con la importación «dentro del módulo», arriba, la aplicación **ni arranca** (`ImportError` circular) y nada llega a correr; para ver hablar a las guardias 3 y 8, M3 se repitió con la importación al final del módulo y M8, dentro de una función.

## Paso 9 · Verificación final [verificado]

- **Suite completa final:** **1.063 pruebas, `OK`, 2 omitidas**, 1.081,5 s (las mismas 1.055 más las 8 guardias; no se editó, borró ni saltó ninguna prueba existente). Las pruebas que cuentan consultas (`test_consultas_por_fila`, `test_eliminar_pedido`, `test_duplicar_items`, `test_abono_edicion`) forman parte de ella y pasaron sin editarse: **mismo número de consultas por pantalla**.
- **`check`:** `System check identified no issues`. **`makemigrations --check --dry-run`:** `No changes detected`. **`showmigrations pedidos`:** igual que antes (6 de 12 en la base local). **Volcado final:** `modelos identicos: True`.
- **`wc -l`:** `__init__.py` 34, `clientes.py` 37, `productos.py` 45, `pedidos.py` 90, `pagos.py` 32, `cotizaciones.py` 126, `registros.py` 71 (435 en total). Ninguno pasa de 450.
- **`git diff --stat f568d33 -- pedidos/`:** `models.py` eliminado (−365), `services/pedidos.py` (1 línea), `tests/test_capas.py` (+215) y `tests/test_fechas_locales.py` (1 línea); `pedidos/models/` nuevo (sin seguimiento). Los diffs de `requirements.txt`, `pedidos/migrations`, `pedidos/static` y `pedidos/templates` contra `f568d33`: **vacíos**. **Ninguna importación cambió.**
- **Playwright MCP, solo `http://127.0.0.1:8001` con la base `manzagrafica_e2e`:** entré por `/accounts/login/?next=/pedidos/lista/`, nunca por el panel; no abrí `/`, «Respaldar BD», «Restaurar BD» ni «Estadísticas BD».
  - *Lecturas, 360 × 800, claro:* **con medición de desborde horizontal (ninguno):** lista de pedidos, estadísticas de pagos, lista de cotizaciones, lista de productos, lista de clientes y los formularios de pedido, cotización y pago. **Solo carga, sin medir el desborde:** detalle del pedido #11, estadísticas de pedidos, trabajo semanal, lista de pagos y el formulario de cliente. Cero errores de consola en todas salvo `pagos/ingresar/` (hallazgo 4).
  - *1280 × 800 y 360 × 800, oscuro* (con `browser_emulate_media` y recarga): lista y detalle de pedido y lista de cotizaciones a 1280; lista y detalle de pedido, detalle de cotización, lista de pagos, productos y clientes a 360: sin desborde.
  - *Flujos de escritura* (con datos inventados): crear un cliente desde su formulario y otro desde el modal rápido del formulario de pedido; crear un producto desde su formulario (neto 10.000 → bruto 11.900) y otro desde el modal de la cotización (5.000 → 5.950); **crear un pedido con abono** (detalle: total $23.800, pagado $5.000, pendiente $18.800); **ingresar un pago** ($3.000) y **eliminarlo**; **crear una cotización** (folio correlativo, `#4`) y **convertirla** en pedido con abono ($1.000).
  - **Servidor detenido:** `curl` a `http://127.0.0.1:8001/accounts/login/` responde `000`.
  - A 360 px la barra lateral fija impide pulsar los botones del formulario (hallazgo 5); los flujos de escritura se hicieron a 1280.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `pedidos/models/__init__.py`, `clientes.py`, `productos.py`, `pedidos.py`, `pagos.py`, `cotizaciones.py`, `registros.py` | Nuevos: el paquete de modelos (435 líneas en total) |
| `pedidos/models.py` | Eliminado (D3) |
| `pedidos/tests/test_capas.py` | Docstring ampliado, constantes y ayudas, y 4 clases con 8 guardias (+215) |
| `pedidos/services/pedidos.py` | Un comentario reapuntado (`models/registros.py::RegistroEvento`) |
| `pedidos/tests/test_fechas_locales.py` | Un comentario reapuntado (`models/cotizaciones.py::Cotizacion.fecha_emision`) |
| `scripts/diagnostico/linea_base.sql` | Un comentario reapuntado |
| `_planificacion/00_producto/logica-de-negocio.md` | 30 líneas: citas `models.py:NNN` reapuntadas a modelo y clase, nota del encabezado y nota de la línea de historia |
| `docs/operacion/despliegue.md` | Sección 3.23 y una fila en la sección 5 (finales de línea CRLF conservados) |
| `docs/operacion/arranque-en-frio.md` | Apartado 2.7 y una actualización en la sección 3 |
| `_planificacion/10_epicas/epica-07-arquitectura-codigo/iteracion-07-03-modelos-por-dominio.md` | Estado, decisiones P1 a P3, criterios y «Resultado de la ejecución» |
| `_planificacion/10_epicas/epica-07-arquitectura-codigo/definicion-epica-07.md` | Estado, «Última revisión» y una nota fechada |
| `_planificacion/00_producto/registro-pendientes.md` | Sección 0, fila de la 07-03, fila abierta cerrada, filas nuevas y una línea de «Diciembre 2026» |
| Esta bitácora | Nueva |

**No se tocó:** `AGENTS.md`, `DESIGN.md`, el `README.md` de la raíz, `_planificacion/README.md`, ninguna migración, plantilla, formulario, vista, servicio (salvo el comentario), selector, `requirements.txt`, estático ni `settings.py`; nada del cotizador (RDA-031, COT-08 a COT-12, A-10 a A-12, 10-03); `ITM-05` no se amplió.

## Migraciones

Ninguna. `makemigrations --check --dry-run`: `No changes detected`, antes y después de la mudanza y al terminar las mutaciones. No se creó ni se editó ningún archivo de `pedidos/migrations/` (las dos propuestas de migración de M2 y M5 salieron de `--dry-run` y no escribieron nada).

## Hallazgos

1. **La expectativa de M1 y de M2 sobre `makemigrations` era inexacta.** Un modelo cuyo módulo importa otro módulo del paquete queda registrado aunque el `__init__.py` no lo nombre; y uno en un módulo que nadie importa no se registra y `makemigrations` no avisa. Las guardias 2 y la de «exactamente los seis módulos» son la defensa. Mejora la redacción de E4: el riesgo real es un **módulo** sin importar, no una clase.
2. **Un ciclo o una importación de capa superior tumba el arranque** (M3 y M8 arriba): se ve antes de cualquier prueba, y es la razón de que el día 0 retroceda de inmediato si no sale `ready in`.
3. **Base local con 6 de 12 migraciones aplicadas.** `showmigrations pedidos` marca aplicadas 0001 a 0006. No se tocó. Ni la suite ni los puertos 8000 u 8001 dependen de ella por esta iteración, pero conviene que el desarrollador lo sepa si esa es su réplica: la 3.23 pide `showmigrations` en el servidor, donde deben ser 12.
4. **`ReferenceError: $ is not defined` en `/pagos/ingresar/`:** un script en línea de la plantilla usa jQuery antes de cargarlo. Anterior a la 07-03 y **ya registrado** como propuesta (sección 4); no impide ingresar el pago (se ingresó). Sin tocar.
5. **A 360 px la barra lateral fija tapa el contenido del formulario** y el navegador del agente no puede pulsar sus botones. Anterior a la 07-03; asunto de la Épica 08.
6. **`__pycache__` residual:** `pedidos/__pycache__/models.cpython-313.pyc` queda del archivo eliminado; no se importa (E8, caso B) y no se versiona.

## Qué no pude verificar

- El efecto en el servidor: `importtime`, `import_models`, `aplicacion_lista`, `ready in`. Las cifras son locales (Windows, Python 3.13.0, ± 5 ms de dispersión); el aumento en el servidor es [inferido].
- Que el comando de `import_models` de 3.23 imprima en PythonAnywhere (en local sí, con un proceso nuevo).
- `makemigrations --check` y `showmigrations pedidos` contra la base de producción (es la comprobación central del día 0).
- «Estadísticas BD» y el resto de `/base_datos/` (solo superusuario; no se creó ninguno).
- Nada con la réplica ni con datos reales; no se abrió ningún respaldo.
- El retroceso con carpetas residuales en el servidor (E8, solo comprobado en local).

## Criterios de aceptación

Ver la iteración: ~~todos marcados salvo el de `importtime` en el servidor y el día 0, que son del desarrollador~~ **todos marcados (2026-12-17)**; los dos que faltaban se cerraron con el día 0 (apartado final), el segundo con la salvedad de que no hubo operación real del negocio.

## Pendientes y riesgos

- **Del desarrollador:** revisar el diff, hacer el commit, la etiqueta (`v7.4-modelos-dominio`, propuesta) y el despliegue con 3.23; el día 0 (medidas antes y después, `makemigrations --check` y `showmigrations` antes del Reload, un solo `Starting uWSGI`, lecturas, `nivel=ERROR` y la primera operación real anotada); decidir qué hacer con la base local de 6 migraciones (hallazgo 3); «Run until» 2027-01-15.
- **Propuesta anotada** (registro, sección 4): la barra lateral a 360 px (hallazgo 5); el `ReferenceError` de `pagos/ingresar/` (hallazgo 4) **ya estaba registrado** como propuesta y solo se anotó que se vio de nuevo.
- **Riesgo:** un `ImportError` en un modelo tumba el arranque entero; mitigado con `check`, `makemigrations`, las 8 guardias y el retroceso inmediato de 3.23.

## Día 0 en producción (2026-12-16 y 17) [consola, dicho]

Cierre documental del 2026-12-17, solo documentos (sin código, commit, etiqueta, push ni despliegue de este agente; `git` solo de lectura). Lo de producción lo pegó o lo dijo el desarrollador; ningún dato personal ni número de pedido entra a esta bitácora. Horas de Chile. «Qué no pude verificar» y «Pendientes y riesgos» de más arriba son del 2026-12-16: lo que resuelven estas medidas se indica aquí.

### Despliegue y comprobaciones

| Qué | Resultado |
| :-- | :-------- |
| Etiqueta | `v7.4-modelos-dominio`, anotada, objeto `e3a6f9c` sobre `55f49f7`; partida y retroceso `v7.3-cantidades-decimal` (`50493a9`). Sin migraciones, `pip`, `collectstatic` ni respaldo previo [consola; objeto y commit comprobados con `git`, solo lectura] |
| PC | 1.063 pruebas, `OK`, 2 omitidas, 866 s; `makemigrations --check --dry-run` sin cambios; `check --deploy` local con `W004`, `W008`, `W009`, `W012` y `W016`; 14 archivos fuera de `docs/` y `_planificacion/` (+657 −370); diffs de `requirements.txt`, `pedidos/migrations` y `pedidos/static` vacíos [consola]. Los 14: 11 de `pedidos/` (+652 −367), `scripts/diagnostico/linea_base.sql` y dos de `.claude/` (`README.md` y `settings.json`) [verificado con `git diff` entre las dos etiquetas] |
| Servidor | Checkout limpio; `pedidos/` con 11 archivos (+652 −367), igual que en el PC; `makemigrations --check --dry-run` sin cambios; `showmigrations pedidos` con las 12 en `[X]` (el hallazgo 3 de arriba era de la base **local**, no del servidor); `check --deploy` solo con `W005` y `W021` [consola] |

### Medidas antes → después en el servidor [consola]

| Medida | Antes (`v7.3`) | Después (`v7.4`) | Cambio |
| :----- | :------------- | :--------------- | :----- |
| `import_models`, mediana de 7 corridas | 7,37 ms | 9,86 ms | **+2,5 ms (+34 %)**; local +4,4 ms (+60 %) |
| `importtime`, `pedidos.views`, mediana de 3 | 29,9 ms | 30,8 ms | +0,9 ms (ruido) |
| `importtime`, `pedidos.forms` (control), mediana de 3 | 10,7 ms | 7,4 ms | −3,3 ms (ruido) |
| Submódulos de `pedidos.models` en `importtime` | 0 | 6 | Primera corrida ≈ 97 ms en total (compilar los `.pyc` nuevos [inferido]); después ≈ 10 a 15 ms |

- **Solo advertencia (D6, `AGENTS.md`, sección 11): no bloquea.** El comando de `import_models` de 3.23 corrió bien en el servidor (era lo que no se había podido comprobar en local).
- **No se cumplió la expectativa de +10 a +13 ms en el servidor [inferido, del 2026-12-16]:** fue +2,5 ms, menos que en local. La relación servidor/local no es estable (ya había dado ≈ 0,6 ms por módulo en local y ≈ 1,8 ms en el servidor con la 07-02; aquí, ≈ 0,6 ms por archivo en local y ≈ 0,4 ms en el servidor, con siete archivos [derivado de 4,4 y 2,5 ms]).
- Las medianas de `pedidos.views` y de `pedidos.forms` cambian en sentidos distintos y dentro de lo que se ve de una corrida a otra: no se atribuyen a la 07-03.

### Arranque

- Un solo `Starting uWSGI` a las 23:58:58 del 2026-12-16.
- `aplicacion_lista` **0,68 s** y `ready_in` **2 s**. Referencia: 0,28 a 0,69 s en siete arranques; la `v7.3` dio 0,48 s y 1 s. **Borde alto del rango, una sola muestra, sin causa atribuida.**
- **Lectura:** el aumento medido en los modelos en el servidor es de 2,5 ms; la distancia con los 0,48 s de la `v7.3` es de 0,20 s, unas 80 veces mayor [derivado]. Por tamaño, el cambio de los modelos no la explica; qué la explica no se sabe (caché fría o hibernación son hipótesis [inferido]). **Se vuelve a mirar en el siguiente arranque en frío** (fila abierta del registro); no es un criterio de la iteración y no bloquea.

### Lecturas y registros

- **Pantallas de lectura del paso B.8 sin errores** [dicho].
- **`server.log`:** `nivel=ERROR` 27 antes y 27 después, **0 desde el Reload**; ninguna línea con `pedidos.models` (revisado el 2026-12-17 a las 08:10:47, **después** de la prueba del desarrollador, así que la cubre) [consola].
- **Mantención diaria del 2026-12-17, 00:01:43:** métricas y purga «hecho», respaldo «no corresponde hoy» (no era día 1 ni 15); 0,60 s y CPU 0,01 s [consola]. Fue la primera visita autenticada tras el Reload; que ejercitara los modelos de registro (`HistorialBD` y `RegistroEvento`) es [inferido].

### La prueba del desarrollador (advertencia 2)

- A las 08:06:08, 08:07:11 y 08:07:28 del 2026-12-17 constan `pedido_creado`, `pedido_modificado` y `pedido_eliminado`, de un cliente de prueba [consola, dicho]. **Es una prueba, no una operación real del negocio**, y hasta ese momento **no hubo ninguna operación real**. Gastó un número de pedido visible: D7 pedía «sin crear datos». Eliminar no devuelve el número [inferido: columna autoincremental].
- **Qué ejercitó:** `Pedido`, `ItemPedido` y `RegistroEvento` (crear, modificar y eliminar) sin `nivel=ERROR`. No se informó si llevó abono (`Pago`). `Cotizacion` y `SecuenciaFolio` no se ejercitaron.
- **Sin observar en producción con la `v7.4`** (solo las cubren las pruebas): duplicar un pedido, convertir una cotización, editar una cotización, registrar un pago y una cotización con decimales. Editar un pedido se vio una vez, en esta prueba. D7 solo exigía anotarlo, y queda anotado: el primer uso real de cada una debe acompañarse de una lectura de `server.log` buscando un `nivel=ERROR` nuevo.

### Qué cambia respecto de «Qué no pude verificar»

Resueltos por el día 0: el efecto en el servidor (`importtime`, `import_models`, `aplicacion_lista`, `ready in`); que el comando de `import_models` imprima en PythonAnywhere; `makemigrations --check` y `showmigrations pedidos` contra el esquema de producción. **Siguen sin verificarse:** «Estadísticas BD» con los ojos del agente (el desarrollador las vio sin error [dicho]), la réplica, el retroceso con carpetas residuales en el servidor (no se necesitó) y todas las escrituras de arriba.

### Qué no verifiqué en este cierre

Todo lo de producción es lo que el desarrollador pegó o dijo: no tengo acceso a PythonAnywhere ni lo usé. Con `git` de lectura en local comprobé solo: el objeto de la etiqueta y su commit, las dos cifras de archivos y líneas (14 archivos, +657 −370 fuera de `docs/` y `_planificacion/`; 11 archivos, +652 −367 en `pedidos/`), la lista de los 14 y que los diffs de `requirements.txt`, `pedidos/migrations` y `pedidos/static` entre `v7.3-cantidades-decimal` y `v7.4-modelos-dominio` salen vacíos. Nada de lo que ocurrió en el servidor lo comprobé.

## Commit sugerido

`Épica 7 - Iteración 07-03: parte models.py en pedidos/models/ (seis módulos, __init__ que reexporta), sin migraciones; volcado idéntico, 8 guardias y 1.063 pruebas OK; En revisión, sin desplegar`
