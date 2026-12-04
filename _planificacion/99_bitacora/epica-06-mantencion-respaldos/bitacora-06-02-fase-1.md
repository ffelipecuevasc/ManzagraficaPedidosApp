# Bitácora 06-02 · Orden de mantención diaria · Fase 1

- **Fecha:** 2026-12-04 (horas de Chile)
- **Agente:** Claude Code (Sonnet 5.5)
- **Estado final:** **En revisión (fase 1).** La iteración sigue `Pendiente` hasta la fase 2. Sin commit, sin etiqueta, sin migraciones y sin tocar producción. No se ejecutó ningún `mysqldump`.
- **Origen de los datos:** **[consola]** = salida de un comando que corrió el agente en el PC de desarrollo (MySQL local en Docker, que el desarrollador encendió); **[código]** = verificado leyendo el código; **[dicho]** = lo afirma el desarrollador.

## Resumen

Se implementó la orquestación **métricas → purga → respaldo** con pasos aislados (`pedidos/mantencion.py`), llamada por el panel en la primera visita del día de Chile y por la orden `mantencion_diaria` (con `--forzar-respaldo`). `estadisticas_bd` dejó de escribir. El corte de respaldo (días 1 y 15) usa el último corte pasado y una marca en `backups/`, con un solo intento por día. El tope del volcado existe como parámetro de `generar_respaldo_mysql` pero **sin valor** (`None`), igual que el umbral de la primera visita: `PENDIENTE_DESARROLLADOR` hasta medir. Se escribieron las pruebas 1 a 3 y 5 a 10 **antes** del código y fallaron; se creó el script de medición del volcado (no ejecutado) y la documentación operativa.

## Decisiones de los seis puntos (dichas por el desarrollador el 2026-12-03)

| # | Decisión | Cómo quedó |
| :- | :------- | :--------- |
| 1 | Un solo intento de respaldo por día de Chile; si el volcado se corta, el corte queda pendiente para el día siguiente | El respaldo corre solo en la primera visita del día (la que no encuentra fila de `HistorialBD`) |
| 2 | El corte cuenta como respaldado si hay en `backups/` un respaldo, manual o automático, con fecha en el nombre igual o posterior al día del corte; no depende de `registrar_evento` | `hay_respaldo_desde(corte)`. Verificado: la rotación conserva los 5 más recientes y el que marca el corte es el más reciente; no cuentan `emergencia_`, `medicion_` ni nombres que no calzan con `respaldo_dd-mm-aaaa_HH-MM-SS.sql` |
| 3 | El tope del volcado vale solo para la mantención | `generar_respaldo_mysql(prefijo, tope_segundos=None)`; el botón web no lo pasa |
| 4 | La orden manual tiene `--forzar-respaldo` | Respalda cualquier día; métricas y purga siguen sus reglas |
| 5 | `purgar_registros.py` no se toca | La mantención llama a `purgar_eventos` |
| 6 | La rotación (5) no se toca; se documenta R3 | `docs/operacion/mantencion-diaria.md`, sección 1 |

## Pruebas

| Momento | Resultado [consola] |
| :------ | :------------------ |
| Línea base (código anterior, con la prueba 7 ya escrita) | **593 pruebas, 592 verdes y 1 falla**: `test_estadisticas_de_la_base_no_escriben` (`estadisticas_bd` inserta una fila de `HistorialBD` con GET). 759 s. La línea base de la 06-01 eran 592 `OK` |
| Pruebas nuevas contra el código anterior (regla 15) | `test_mantencion.py` no se puede cargar (`ImportError: cannot import name 'mantencion'`: todas sus pruebas fallan por no existir el módulo) y falla la prueba 7. `test_script_medir_volcado.py` no se corrió contra el código anterior: prueba un script nuevo que no depende de él |
| Después | Ver «Resultado final» abajo |

Pruebas escritas (todas en `pedidos/tests/`):

- `test_mantencion.py` (47): **1** pasos independientes (purga, respaldo y métricas rotos por separado, el panel responde 200 sin texto técnico, error con traza y petición, y la orden manual también aísla); **2** día de respaldo en hora de Chile (12 casos, incluidos 21:30 del día 31 y 22:00 del día 14, que distinguen el día de UTC); **3** una vez por día; **5** purga (366 contra 364 días, cuántos elimina, atomicidad); **6** registro (inicio, un resultado por paso con su tiempo, fin con CPU, orden, ningún `print`, CPU con hijos y degradación sin `resource`, umbral y tope sin valor); **8** orden manual (resumen, mismas filas y eventos que la visita, forzar, fallo con `CommandError`); **9** eventos (sin usuario, solo el nombre del archivo, sin migración, evento perdido); **10** consultas del panel; marca del corte y rotación; tope como parámetro (3, sin ejecutar nada).
- `test_fechas_locales.py`: **7** `test_estadisticas_de_la_base_no_escriben` (superusuario).
- `test_script_medir_volcado.py` (10): negativa de la réplica, resumen, carpeta temporal, aviso de menos de 10 corridas.
- **No se escribieron la prueba 4 («ponerse al día») ni la 4 bis («tope del volcado»):** son de la fase 2. La prueba 2 sí ejercita la marca del corte y por eso se ajustó: cada caso deja el respaldo del corte anterior (ver la iteración).
- `test_eventos_negocio.py`: la prueba «las lecturas no crean eventos» ahora admite el evento `respaldo_generado` sin usuario que deja el panel (RDA-026) y sigue exigiendo que ninguna otra lectura cree eventos.
- Red de seguridad (`pedidos/tests/__init__.py`): desde ahora **el panel puede ejecutar el respaldo**, y varios archivos de pruebas visitan `/` (directamente o siguiendo redirecciones). El paquete de pruebas reemplaza `pedidos.mantencion.generar_respaldo_mysql` por una función que no escribe nada: ninguna prueba ejecuta `mysqldump`, ni borra respaldos reales por rotación. Las pruebas que miran el respaldo lo reemplazan con su propio `mock.patch.object`.

## Consultas del panel (regla 12) [consola]

Método: cliente de pruebas, superusuario ya iniciado, un pedido, a mediodía de Chile; se cuentan todas las consultas de la petición.

| Visita | Antes | Después |
| :----- | ----: | ------: |
| Primera del día | 11 | **15** |
| Segunda y siguientes | 5 | **5** |

La primera visita suma 4: la comprobación de «primera visita» (`exists`), la purga (en `TestCase` el `atomic` es un savepoint y se cuenta; con `DELETE` real el resto) y el paso de respaldo, que no consulta la base. La segunda visita cuesta **lo mismo que antes**: el chequeo de «primera visita» reemplazó al de `registrar_metricas_diarias`. Las dos están fijadas en `ConsultasDelPanelTests`. El tiempo real de la primera visita (con volcado) es el dato de la fase 2.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `pedidos/mantencion.py` | **Nuevo.** Orquestación: `mantencion_si_corresponde` (panel), `ejecutar_mantencion` (orden manual), pasos aislados con `logger.exception`, corte de respaldo y su marca en `backups/`, tiempo de pared y CPU con hijos (degrada sin `resource`), constantes `TOPE_VOLCADO_SEGUNDOS` y `UMBRAL_PRIMERA_VISITA_SEGUNDOS` en `None` |
| `pedidos/management/commands/mantencion_diaria.py` | Delega en la orquestación; `--forzar-respaldo`; resumen por paso; `CommandError` (sin texto técnico) si falla algún paso |
| `pedidos/utils.py` | `generar_respaldo_mysql(prefijo, tope_segundos=None)` con `subprocess.run(timeout=…)`; `RespaldoExcedioTope` y borrado del `.sql` parcial |
| `pedidos/views.py` | El panel llama a `mantencion_si_corresponde(request)`; `estadisticas_bd` ya no llama a `registrar_metricas_diarias`; el import sobrante se retiró |
| `pedidos/tests/__init__.py` | Red de seguridad: ninguna prueba ejecuta `mysqldump` |
| `pedidos/tests/test_mantencion.py`, `test_script_medir_volcado.py` | **Nuevos** |
| `pedidos/tests/test_fechas_locales.py`, `test_eventos_negocio.py` | Prueba 7; ajuste por el evento de la mantención; comentarios |
| `scripts/diagnostico/medir_volcado.py` | **Nuevo** (solo réplica; no se ejecutó) |
| `scripts/diagnostico/consultas_por_pagina.py` | Reemplaza el volcado mientras mide: el panel ahora lo ejecutaría sobre la réplica, fuera de la transacción que se deshace |
| `docs/operacion/mantencion-diaria.md` | **Nuevo**: cómo se dispara, cómo se ejecuta a mano, qué mirar si falla |
| `docs/operacion/pruebas.md` | Nota en 11.5 sobre el panel y `mysqldump` |
| Planificación | Iteración (estado, decisiones, R3, R8 a R11, criterio 7, contradicciones 2, 3 y 9), registro y esta bitácora |

## Migraciones

- **Ninguna.** `python manage.py makemigrations --check --dry-run`: «No changes detected» [consola]. `python manage.py check`: sin problemas [consola]. Sin tipos de evento nuevos (D4 = A).

## Revisión de pantallas

- **No se hizo.** No cambió ninguna plantilla ni estático. Además **no se abrió el panel en el servidor de pruebas (8001)**: con «ponerse al día» el panel ejecuta `mysqldump` cualquier día sin respaldo posterior al último corte, y no hay forma de saberlo sin mirar `backups/`, que el agente no puede leer. Las pantallas las revisa el desarrollador.

## Criterios de aceptación (fase 1)

- [x] Pruebas 1 a 3 y 5 a 10 escritas antes y fallando con el código anterior (corrida anterior arriba).
- [x] Cada paso aislado; un fallo no rompe el panel ni impide los otros (probado).
- [x] `estadisticas_bd` sin escrituras con GET; el panel es la única excepción (probado).
- [x] Día de respaldo en hora de Chile (probado con hora fijada).
- [x] Registro de la ejecución en `pedidos.mantencion`, con tiempo de pared y CPU con hijos.
- [x] Sin migración; ningún `mysqldump` ejecutado.
- [ ] Prueba 4 y 4 bis, medición del volcado (≥ 10 corridas), tope y umbral fijados, día 0 en producción: **fase 2**.

## Pendientes y riesgos

- **Fase 2 (`PENDIENTE_DESARROLLADOR`):** correr `scripts/diagnostico/medir_volcado.py` en la réplica (≥ 10 corridas) y fijar `TOPE_VOLCADO_SEGUNDOS` y `UMBRAL_PRIMERA_VISITA_SEGUNDOS`.
- **Mientras el tope valga `None`, el volcado no tiene límite:** si se desplegara así, un `mysqldump` lento deja al único worker ocupado sin tope. No desplegar la fase 1 sola.
- **El panel ejecuta `mysqldump` cualquier día** en que `backups/` no tenga un respaldo con fecha igual o posterior al último corte, no solo el 1 y el 15 (consecuencia directa de D2 = A y de la marca de la decisión 2). En un entorno nuevo (réplica, servidor de pruebas), la primera visita respalda. Está en `docs/operacion/pruebas.md` (11.5) y en la documentación operativa.
- **Residual del «un solo intento»:** si el paso de métricas falla y no deja fila de `HistorialBD`, el chequeo de primera visita sigue abierto y la purga y el respaldo se reintentan en cada visita de ese día. Es una falla de la base, que rompe el panel igual.
- **Día del despliegue:** si una visita anterior ya dejó la fila de ese día, la mantención no corre sola ese día; el día 0 se ejecuta a mano (`mantencion_diaria --forzar-respaldo`).
- **R3 aceptado:** cada respaldo automático empuja fuera uno de los 5, incluido uno manual reciente, hasta la 06-03.
- **Marca por fecha del nombre:** el nombre usa `datetime.now()` (hora local del proceso). En PythonAnywhere el proceso corre con la zona de Chile porque Django la fija al arrancar, y los nombres del 2026-12-03 coincidieron con la hora de Chile [consola de la 06-01]; en Windows depende del reloj del sistema. No se cambió `generar_respaldo_mysql` para usar la hora de Chile (queda fuera del alcance acordado).
- **Propuesta de texto para `AGENTS.md`** (protegido; lo edita el desarrollador), en la sección 5, «Revisión de pantallas con Playwright MCP», paso 1: *«No abras el panel (`/`) en el servidor de pruebas: ejecuta la mantención diaria y, si `backups/` no tiene un respaldo posterior al último corte (día 1 o 15), corre `mysqldump` contra la base inventada, cualquier día.»* Por qué: la regla actual de la iteración habla solo de los días 1 y 15, y con «ponerse al día» el riesgo es diario. Sin el cambio, un agente futuro podría abrir el panel en el 8001 sin saberlo.

## Cómo se disparan, se ejecutan y se miran

Ver [docs/operacion/mantencion-diaria.md](../../../docs/operacion/mantencion-diaria.md).

## Resultado final

`python manage.py test pedidos` → **650 pruebas, `OK`, 1.129 s** [consola]. Una corrida anterior (650 pruebas, 1.153 s) tuvo 1 falla, `test_listados_detalles_y_estadisticas_no_crean_eventos`, porque el panel ahora puede dejar el evento `respaldo_generado`; se ajustó la prueba (ver «Pruebas») y la corrida final quedó verde. 650 = 593 de la línea base + 47 de `test_mantencion.py` + 10 de `test_script_medir_volcado.py`.

## Commit sugerido

`Épica 6 - Iteración 06-02: orquesta la mantención diaria (métricas, purga y respaldo) en la primera visita del panel; orden manual y medición del volcado (fase 1)`
