# Iteración 06-05 · Modo estricto de `sql_mode` (medición en la réplica)

- **Épica:** 06 · Mantención automatizada y respaldos
- **Estado:** **Pendiente (redactada el 2026-12-07).** Solo documentos: no se escribió código, pruebas ni migraciones, no se ejecutó la suite ni ningún comando contra una base de datos, y no se abrió `backups/`. Se ejecuta cuando el desarrollador lo indique. Hasta que decida D1 a D3 (más abajo), **no se puede empezar**; D4 puede esperar a ver los resultados.
- **Subfase del plan:** ninguna. El origen es AUD-02-020 y la D4 de la 04-05 (2026-11-17); entró a la Épica 06 en la alineación del 2026-12-03 ([bitácora](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-00-alineacion.md)). No leí `plan-de-trabajo.md` para esta redacción.
- **Depende de:** 06-04 `Terminada` (2026-12-06) [documento: registro y definición de la épica]. Va **después** de la 06-04 por la D4 de la 06-04 [documento]. Las demás dependencias formales: `PENDIENTE_DESARROLLADOR` (**D3**).
- **Es dependencia de:** nada. Es lo último que le falta a la Épica 06 (la épica no se cierra hasta ejecutarla).
- **RDA relacionadas:** RDA-007 (un despliegue, un propósito, etiqueta antes de desplegar: **aquí no hay despliegue ni etiqueta**), RDA-014 (numeración: este «06-05» **no** es la antigua 06-05, que hoy es la 07-02; ver «Contradicciones y avisos»), RDA-021 (día 0: **no aplica**, no hay despliegue), RDA-002 (la réplica trae datos personales reales) y RDA-025 (el navegador del agente solo va al puerto 8001 con la base inventada). **No crea RDA.** Si algún día se propone el modo estricto para producción, eso sí ameritaría una (propuesta, no escrita).
- **Hallazgo que trata:** **AUD-02-020** (Media, Datos). **Lo avanza, no lo cierra:** la medición dice qué pasaría; el hallazgo se cierra, si corresponde, cuando el desarrollador decida qué hacer con producción (otra decisión, otra iteración).
- **Cambio de esquema:** ninguno. Sin migraciones: el modo SQL no es parte del esquema.
- **Respaldo previo al despliegue:** no aplica (sin despliegue). **Respaldo de la réplica:** paso 2, obligatorio solo si D2 incluye flujos que escriben en la réplica.
- **Etiqueta, despliegue y Reload:** ninguno.
- **Archivos que tocará la ejecución (previsto) [inferido]:** solo documentos: la bitácora de la ejecución, `registro-pendientes.md`, `definicion-epica-06.md`, la nota de AUD-02-020 y, si el desarrollador lo pide, el texto viejo de `docs/operacion/pruebas.md` (sección 4). **No toca** `pedidos/`, `PedidosApp/`, `requirements.txt`, `scripts/` ni las pruebas. Si D1 elige editar `settings.py` o `compose.yaml`, es **consulta previa** (`AGENTS.md`, sección 6) y la iteración lo declara.

## Objetivo

Saber, con mediciones y no con suposiciones, **qué pasaría con la aplicación si MySQL rechazara en lugar de recortar**: correr la suite de pruebas y los flujos principales contra la réplica local con `STRICT_TRANS_TABLES`, anotar qué falla y qué no, volver la réplica a la paridad con producción y **no cambiar nada en producción**.

## Cómo se lee este documento

Cada dato lleva su origen: **[código]** (leído el 2026-12-07), **[documento]** (otro archivo de `_planificacion/` o `docs/`), **[dicho]** (lo afirma el desarrollador en el chat o en un documento como «dicho»), **[inferido]** (deducción mía, por confirmar) y **[general]** (conocimiento general de MySQL o Django que **no verifiqué en este repositorio**: el primer paso de la ejecución es comprobarlo). Yo no medí nada: no ejecuté `manage.py`, ni `docker`, ni `mysql`. Lo que **propongo** y no está decidido lo digo así.

## Qué pasa hoy (evidencia)

### E1. Producción corre sin modo estricto

- Producción usa MySQL 8.0.46 con `sql_mode = NO_ENGINE_SUBSTITUTION`, sin `STRICT_TRANS_TABLES`: un valor demasiado largo o fuera de rango se recorta o se ajusta con una advertencia en lugar de rechazarse [documento: `auditoria-tecnica.md`, fila AUD-02-020; `linea-base-produccion.md:100`, «medido el 2026-10-20, guion SQL (4)»; **dicho** y verificado por el desarrollador en producción el 2026-10-20].
- **Ese dato tiene siete semanas.** Nadie lo midió de nuevo [documento: no consta otra medición]. No es motivo para dudar, pero la iteración **no** lo vuelve a medir en producción (el agente no accede a PythonAnywhere).

### E2. La réplica y las pruebas copian ese modo a propósito

- `compose.yaml:23` fija `--sql-mode=NO_ENGINE_SUBSTITUTION` [código]. La tabla de paridad de `replica-local.md:188` lo declara «Sí, coincide», por decisión del desarrollador del 2026-10-21 (00-03, opción A, paridad) [documento].
- `test_entorno.py:28-30` afirma que `@@session.sql_mode` es exactamente `NO_ENGINE_SUBSTITUTION` (decisión de la 02-01, opción A) [código; documento].
- `paridad_replica.py:34` guarda el valor de producción y `:77` mide `@@sql_mode` de la conexión; `:42-44` solo acepta como diferencia el parche de Python [código].
- Consecuencia visible: `mysql.W002` («modo estricto sin activar») aparece en cada `migrate` y en la suite, y está documentada como conocida, no silenciada: silenciarla la ocultaría también en `check --deploy` [documento: `pruebas.md:40`, `despliegue.md:718`, registro (fila de la sección 3 sobre `mysql.W002`)].

### E3. Nadie ha medido qué pasa en modo estricto

- `pruebas.md:42` pide que una prueba que dependa del truncado lo declare con el comentario `# Depende del truncado silencioso (AUD-02-020)`. **No hay ninguna** [código: búsqueda de esa frase en `pedidos/`, 2026-12-07, sin resultados]. Eso puede significar que ninguna prueba depende del truncado, o que nadie lo revisó: **no se sabe**, y por eso se mide.
- Los límites que el modelo declara y que un texto o un número puede superar [código: `models.py`]:

| Campo | Límite | Línea |
| :---- | :----- | :---- |
| `Cliente.nombre`, `Cliente.email` | 100 caracteres | 11, 18 |
| `Cliente.rut` / `Cliente.telefono` | 12 / 20 caracteres | 15, 17 |
| `Pedido.resumen_pedido` | 150 caracteres | 53 |
| `Cotizacion.resumen` | 100 caracteres | 221 |
| `Producto.nombre` | 200 caracteres | 136 |
| `RegistroEvento.resumen` | 255 caracteres | 353 |
| `ItemPedido.cantidad`, `ItemCotizacion.cantidad` | `DecimalField(10, 2)` | 276, 291 |
| `Pedido.valor_venta`, `Pago.monto` | `PositiveIntegerField` | 60, 110 |
| `Pedido.prioridad`, `Cotizacion.valor_total` y otros | `IntegerField` | 70, 225 |

- **Dónde mirar primero (hipótesis, no conclusión) [inferido]:** los formularios de Django validan largo y rango **antes** de llegar a la base, así que por la interfaz es probable que el modo estricto no cambie nada. Lo que sí puede cambiar es lo que se escribe **sin pasar por un formulario**: textos armados por el código (por ejemplo el `resumen` de un evento, que no tiene formulario), valores calculados, y los datos que construyen las propias pruebas con las factorías. Medir sirve justamente para distinguir esos casos.
- `AUD-02-015` sigue vivo en el código: las cantidades pasan por `float(...)` antes de guardarse en un `DecimalField` (`views.py:251`, `:352`, `:923`, `:976`) [código]. Es un candidato a mirar, no una predicción: no sé si un `float` con muchos decimales llega a la base o Django lo redondea antes.

### E4. Lo que fallará a propósito

Al activar el modo estricto, dos cosas dejan de coincidir **por diseño** (ver «Fallos esperados»): la prueba `test_modo_sql_igual_a_produccion` y el guion `paridad_replica.py`. No son regresiones: son la señal de que el modo quedó activo.

### E5. El modo SQL no pertenece a una base de datos

- `sql_mode` es una variable **del servidor** (global) o **de la conexión** (sesión); no se fija por base [general]. Dentro del contenedor `manzagrafica-mysql` viven `manzagrafica_local`, `manzagrafica_replica`, `manzagrafica_e2e` (si existe) y, mientras corre la suite, `test_manzagrafica` [documento: `replica-local.md:27`, `pruebas.md:31`, `pruebas.md` sección 11.3].
- Por eso «una base aparte» **aísla los datos, no el modo**: sirve si lo que quieres proteger son los datos reales; no sirve para activar el modo «solo ahí» (D1).
- Otra consecuencia [general]: cambiar el modo **global** solo afecta a las conexiones **nuevas**; las conexiones abiertas siguen con el valor que tenían. Un `runserver` que ya esté corriendo no lo nota hasta que reconecte (la aplicación reutiliza conexiones hasta 60 s en producción; en local no hay `conn_max_age`, `settings.py:174-183`) [código].

### E6. Lo que el entorno no permite medir

- **El PC no tiene `mysql` ni `mysqldump`** y no se instalan [documento: `replica-local.md:206`]. La acción web «Respaldar BD» ejecuta `mysqldump`, así que **no funciona en el PC**, y además `replica-local.md:204` prohíbe usarla en la réplica. **El flujo «respaldo» no se puede medir tal como está pedido.** Ver D2.
- La suite **no ejecuta `mysql` ni `mysqldump`** [documento: `pruebas.md:177`]: no cubre el respaldo ni la restauración reales.
- Un volcado de **lectura** (`mysqldump`) no debería depender del modo; **cargar** un volcado (restaurar) sí podría, si el volcado trae valores que el modo estricto rechaza [general]. Tampoco sé si el volcado fija su propio `sql_mode` al cargarse (en cuyo caso restaurar no mediría nada) [general, no verificado]; solo el desarrollador puede mirar las primeras líneas de un volcado, porque el agente no lee volcados.
- **El agente no ejecuta `docker`, `mysql`, `mysqldump` ni `dbshell`** [documento: `AGENTS.md`, sección 6; `replica-local.md:6`]. Todo lo que cambie el servidor lo hace el desarrollador.
- **Límite del método:** la medición dice qué fallaría **de aquí en adelante**, con el código de hoy. **No audita los datos que producción ya guardó:** un texto que ya se recortó en el pasado no aparece. Eso sería otra consulta, de solo lectura (propuesta en el registro, sección 4).

## Alcance

**Dentro** (decisión del desarrollador, 2026-12-03 [dicho; documento: definición de la épica, alcance 5]):

1. Línea base de la suite y del entorno **en modo de paridad**.
2. Activar el modo estricto en la réplica **de forma reversible** (D1).
3. Correr la suite completa y, según D2, los flujos principales.
4. **Anotar** qué falla y qué no, y clasificar cada fallo.
5. Volver a la paridad y comprobarla.
6. Dejar todo en la bitácora de la ejecución.

**Qué modo se mide.** Solo `STRICT_TRANS_TABLES` sobre lo que ya hay: el valor de la medición es `STRICT_TRANS_TABLES,NO_ENGINE_SUBSTITUTION`. El modo por defecto de MySQL 8.0 trae además otras banderas (`ONLY_FULL_GROUP_BY`, `NO_ZERO_IN_DATE`, `NO_ZERO_DATE`, `ERROR_FOR_DIVISION_BY_ZERO`) [general]; **no se miden aquí**. Si el desarrollador algún día quisiera alinear producción con el modo por defecto, esa medición no la cubre (propuesta en el registro, sección 4).

## Fuera de alcance

- **Activar el modo estricto en producción**, o proponerlo con una RDA: otra decisión y otra iteración (decisión del 2026-12-03). Esta iteración solo entrega información para esa decisión.
- **Corregir lo que falle** (código o pruebas): se anota; no se arregla aquí (`AGENTS.md`, sección 10, paso 3). Lo que corresponda irá a otra iteración, previa decisión (D4).
- **Cambiar de forma permanente** `compose.yaml`, `settings.py`, `test_entorno.py` o `DIFERENCIAS_ACEPTADAS` de `paridad_replica.py`. Aceptar la diferencia en el guion convertiría el modo estricto en «normal»: es lo contrario de lo que se mide.
- Silenciar `mysql.W002`.
- Los demás modos de MySQL (ver «Qué modo se mide»).
- Auditar los datos que producción ya tiene.
- **AUD-02-014 y AUD-02-015**: solo se anotan (ver «Contradicciones y avisos»).

## Quién hace qué

| Quién | Qué | Por qué |
| :---- | :-- | :------ |
| **Agente** | Ejecutar `python manage.py test pedidos`, `check` y `paridad_replica.py` (de solo lectura, contra la base local en Docker); revisar pantallas con Playwright **solo** en `http://127.0.0.1:8001` con la base inventada, si D2 lo incluye; clasificar los fallos; escribir la bitácora | Permitido por `AGENTS.md` (secciones 5 y 6; RDA-025) |
| **Desarrollador** | Todo lo que toque Docker o `mysql` (activar y revertir el modo global, respaldo y refresco de la réplica); los flujos con datos reales de la réplica; confirmar las decisiones; el commit | Prohibido para el agente (`AGENTS.md`, sección 6; `replica-local.md:6`) |

## Decisiones abiertas (`PENDIENTE_DESARROLLADOR`)

Registradas en `registro-pendientes.md`, sección 3. **Mi recomendación va primero, pero no está decidida.**

### D1. Cómo se activa el modo estricto

| Opción | Qué es | Ventajas | Riesgos |
| :----- | :----- | :------- | :------ |
| **A (recomendada) · Por conexión, con un módulo de ajustes fuera del repositorio** | Un archivo propio, **fuera del repo** (por ejemplo `<carpeta de trabajo>\ajustes_estricto.py`), que importa los ajustes del proyecto y agrega `OPTIONS['init_command'] = "SET sql_mode='STRICT_TRANS_TABLES,NO_ENGINE_SUBSTITUTION'"`. Se usa con `--settings` y `PYTHONPATH`, solo en esa terminal | **No cambia el servidor, ni `compose.yaml`, ni `settings.py`**; no hay nada que olvidar revertir (basta con no pasar `--settings`); no afecta a `manzagrafica_local`, ni a otros procesos; no necesita `docker` ni `mysql`, así que **la puede correr el agente**; la suite y `paridad_replica.py` lo respetan | No cubre lo que usa su propia conexión (el cliente `mysql` al restaurar): **no sirve para medir restauración**; el `init_command` se aplica a cada conexión de Django, incluida la que crea la base de pruebas [general]. **Nunca ensayé este mecanismo** en el proyecto [inferido]; el paso 3 lo comprueba con el valor literal de `@@session.sql_mode`. El hook de Playwright podría objetar un `runserver` con `--settings` [no verificado] |
| **B · Global, con `SET GLOBAL` desde el contenedor** | El desarrollador ejecuta, con el comando del estilo de `replica-local.md:109`, `SET GLOBAL sql_mode='STRICT_TRANS_TABLES,NO_ENGINE_SUBSTITUTION'` y al final lo revierte | Cubre **todo** lo que se conecte (la web, la suite, el cliente `mysql`): **sirve para medir una restauración**; no toca archivos del repo; al reiniciar el contenedor vuelve al valor de `compose.yaml` [general] | Afecta a **todas las bases** del contenedor, incluida `manzagrafica_local` (tus datos de desarrollo), y a cualquier proceso que reconecte; si se te olvida revertir, la réplica queda fuera de paridad; no lo puede ejecutar el agente |
| **C · Editar `compose.yaml` y reiniciar el contenedor** | Cambia la línea `--sql-mode=` del compose | El estado queda escrito y visible | **Consulta previa** (`AGENTS.md`, sección 6); es un cambio de archivo versionado que hay que acordarse de **revertir y no commitear**; exige reinicio; mismo alcance global que B, con más riesgo de olvido |
| **D · Contenedor o base aparte** | Un segundo MySQL, con su propio volumen y puerto, ya en modo estricto, donde se restaura un volcado verificado | Aísla **datos y modo**; la réplica de paridad no se toca nunca | Más trabajo y más disco; `mysql_data` es externo y hay que crear otro volumen (sin tocar el existente); la restauración vuelve a ser trabajo del desarrollador. Una **base** aparte dentro del mismo contenedor **no** aísla el modo (E5) |

- **Editar `settings.py`** para leer un interruptor desde el entorno **no se propone**: es un cambio de código que viaja a producción en el próximo despliegue aunque quede inerte, y esta iteración existe para que producción no cambie. Si el desarrollador igual lo quiere, es **consulta previa** (sección 6) y se declara.
- **Recomendada: A** para la suite y los flujos de la aplicación. **B** solo si D2 incluye restaurar un volcado.

### D2. Qué entra además de la suite

| Opción | Qué es | Ventajas | Riesgos |
| :----- | :----- | :------- | :------ |
| **A · Solo la suite** | `python manage.py test pedidos` en modo estricto, más el control de la vuelta a paridad | Sin datos reales; no necesita respaldo de la réplica; la hace el agente; rápida | La suite no ejecuta `mysql`, no mira `media/` y las factorías crean datos «bien portados»: puede pasar en verde y aun así dejar sin medir lo que hace la interfaz |
| **B (recomendada) · Suite + flujos de la aplicación contra la base inventada** | Además, el agente recorre con Playwright (solo `http://127.0.0.1:8001`, base `manzagrafica_e2e`, datos ficticios) los flujos del paso 5, con el modo estricto activo | Mide los formularios y las vistas reales **sin tocar datos reales**: no necesita respaldo ni refresco de la réplica; la hace el agente; encaja con RDA-025 | No son datos reales: no ve filas viejas de producción; el servidor de pruebas debe arrancar con el mismo modo: con D1 = A necesita `--settings` y el hook de Playwright podría objetarlo [no verificado]; con D1 = B no hay ese problema |
| **C · Suite + flujos con datos reales de la réplica (y, si se quiere, restaurar un volcado)** | El desarrollador recorre los flujos en la réplica (puerto 8000). Es lo que pedía el enunciado original | Mide con los datos reales, incluido **editar** filas que ya existían | Escribe en la réplica: **respaldo antes y refresco después** (pasos 2 y 7); la réplica tiene datos personales (RDA-002); el agente no puede mirar las pantallas con datos reales; el flujo «respaldo» **no es medible** en el PC (E6); restaurar un volcado exige D1 = B y puede dejar la réplica a medias |

- **El flujo «respaldo»**, sea cual sea la opción: el botón web no funciona en el PC (no hay `mysqldump`) y `replica-local.md:204` lo prohíbe en la réplica. Propongo declararlo **«no medible en local, por qué»** y anotar que lo único sensible al modo sería **cargar** un volcado (C, con D1 = B). **Pregunta para el desarrollador:** ¿aceptas esa salida?

### D3. Dependencias formales

| Opción | Qué es | Ventajas | Riesgos |
| :----- | :----- | :------- | :------ |
| **A (recomendada) · Solo la 06-04 `Terminada`** | Ya cumplida el 2026-12-06 [documento] | Se puede ejecutar cuando quieras | Mide el código de hoy; la Épica 07 lo va a mover (el resultado vale «a la fecha del commit», y la bitácora lo dice) |
| **B · A, más réplica refrescada antes de medir** | Refresco con un respaldo reciente verificado (`replica-local.md`, sección 9). El último refresco fue el 2026-12-03 [documento: `replica-local.md:240`] | Datos más cercanos a producción (solo importa si D2 = C) | Es un paso más del desarrollador y exige repetir la comprobación de cifrado. **Mejor como paso opcional del paso 0 que como dependencia** |
| **C · Esperar a la 07-02 (conversión de cotización con `Decimal`)** | Medir después de que AUD-02-015 se corrija | Quita un candidato conocido de la lista de fallos | Retrasa el cierre de la Épica 06 sin necesidad; la medición «antes de corregir» también sirve: dice si el `float` hoy importa |

### D4. Qué se hace con lo que falle

| Opción | Qué es | Ventajas | Riesgos |
| :----- | :----- | :------- | :------ |
| **A · Solo anotar** | Todo queda en la bitácora de la ejecución | Cumple la decisión del 2026-12-03 al pie de la letra; no infla la auditoría | Los hallazgos de clase A (ver «Cómo se clasifica un fallo») quedarían sin dueño ni número |
| **B (recomendada) · Anotar y proponer** | La bitácora lo anota todo; los de clase A pasan como **propuesta** a la sección 4 del registro y el desarrollador decide con la bitácora en la mano si se abre un hallazgo | Nada se pierde y nadie abre hallazgos sin confirmar | Un paso de revisión más |
| **C · Abrir hallazgos directamente** | El agente agrega `AUD-0N-…` por cada fallo de clase A | Más rápido | Un fallo no es un defecto (ver riesgo 3); cada hallazgo abierto es un compromiso; los IDs no se reutilizan |

- En todas las opciones: **nada se corrige** dentro de esta iteración.

## Fallos esperados (no son regresiones)

Al activar el modo estricto, y **solo por eso**, esto falla o cambia. Se declara aquí para que el resumen de la suite no se lea como una regresión (`AGENTS.md`, sección 10, paso 5: «salvo las pruebas de regresión que la iteración declara como fallidas a propósito»):

| # | Qué | Qué se ve | Por qué es esperado |
| :- | :-- | :-------- | :------------------ |
| 1 | `pedidos.tests.test_entorno.EntornoBaseDePruebasTests.test_modo_sql_igual_a_produccion` (`test_entorno.py:28-30`) | `AssertionError`: el modo medido no es `NO_ENGINE_SUBSTITUTION` | Compara con el modo de producción; en modo estricto ya no coincide. **Es el sensor:** si esta prueba **no** falla, el modo no quedó activo |
| 2 | `python scripts\diagnostico\paridad_replica.py` | Fila `sql_mode … No`, «Diferencias no aceptadas: 1», `Resultado: HAY DIFERENCIAS NO ACEPTADAS`, código **1** | Mismo motivo. **No se edita `DIFERENCIAS_ACEPTADAS`** |
| 3 | `python manage.py check` | **Desaparece** `mysql.W002` | No es un fallo: es la otra señal de que el modo está activo |

- **Cuenta esperada [inferido]:** la suite termina con `FAILED (failures=1)` como mínimo, por la fila 1. **Cualquier fallo adicional es parte de la medición**, no un esperado: se clasifica.
- **No se marcan con `@expectedFailure` ni se editan** (no hay código en esta iteración; el mecanismo es de la 02-04 y se usa para defectos, no para entornos).
- Al volver a la paridad, las tres filas **vuelven a lo normal**; si no, no volviste (paso 7).

## Pasos

Los pasos 3 a 5 dependen de D1 y D2. Cada paso termina con lo que se copia en la bitácora.

0. **Antes de empezar.** Decisiones D1 a D4 anotadas. Contenedor encendido (`docker compose up -d`). **Si D2 = C:** comprobación de cifrado (`replica-local.md`, sección 2) y, si D3 = B, refresco de la réplica (sección 9). No se continúa sin las dos confirmaciones. El agente no lee `.env`.
1. **Línea base en modo de paridad.** Con `DB_NAME` en la réplica (sección 6 de `replica-local.md`) o en la base que corresponda a D2:
   - `python manage.py test pedidos`: hoy **875 pruebas `OK` (2 omitidas)** [documento: cierre de la 06-04; los commits posteriores son solo documentos]. Si el número cambió, se anota y esa es la línea base.
   - `python manage.py check`: debe mostrar `mysql.W002`.
   - `python scripts\diagnostico\paridad_replica.py` y `$LASTEXITCODE`: **0** («PARIDAD con diferencias aceptadas»).
   - Copiar `SELECT @@global.sql_mode` y `@@session.sql_mode` **literales** en la bitácora.
2. **Respaldo de la réplica** (obligatorio solo si D2 = C). El desarrollador genera un volcado nativo de `manzagrafica_replica` fuera del repo, con el patrón de `replica-local.md:73` (cambiando la base), y lo guarda en la carpeta cifrada; comprueba que pese más de 0 bytes. El agente **no lo abre**. Con D2 = A o B la suite usa `test_manzagrafica` y la base inventada: **no hay datos reales en juego** y este paso se omite, diciéndolo.
3. **Activar el modo estricto** (según D1) y **comprobar que quedó activo**, con tres señales, copiadas en la bitácora: `@@session.sql_mode` literal (contiene `STRICT_TRANS_TABLES`; el orden exacto se anota como sale, no lo supongo), `check` **sin** `mysql.W002` y `paridad_replica.py` con código **1**. Si alguna no se cumple, **se detiene**: no se mide con un modo que no se sabe si está activo.
4. **Suite en modo estricto.** `python manage.py test pedidos --noinput` (con `-v 2` si hace falta ver la base), **dos veces** como mínimo, para separar un fallo estable de uno intermitente. Guardar la salida completa **fuera del repo** (la suite usa datos ficticios, pero se revisa antes de citar nada). Esperado: 1 fallo (la fila 1 de «Fallos esperados»). Todo lo demás se clasifica (paso 6).
5. **Flujos principales** (solo si D2 = B o C), con datos inventados o con los de la réplica, según D2. Para cada flujo se anota «pasa», «falla» o «no medible», con el motivo:
   - Crear y editar un pedido, con ítems y con abono.
   - Crear una cotización y convertirla en pedido (con abono).
   - Ingresar y editar un pago.
   - Duplicar un pedido.
   - Creación rápida de cliente y de producto (las rutas internas `api/…/nuevo/`, `AGENTS.md`, sección 9).
   - **Respaldo:** «no medible en el PC» (E6), salvo que D2 = C con D1 = B y el desarrollador decida restaurar un volcado (con la salvedad de que el volcado puede fijar su propio modo).
   - **Valores de borde (propuesta, para provocar el recorte si existe):** un texto del largo exacto del límite y otro un carácter más largo en los campos de la tabla de E3; una cantidad con tres decimales; un monto mayor que el tope del campo. Por la interfaz lo normal es que el formulario los rechace antes: **eso también es un resultado** («la interfaz lo detiene antes de la base»).
6. **Clasificar cada fallo** (sección siguiente) y llenar la tabla de la bitácora. Sin datos personales: solo conteos, nombres de prueba, límites y mensajes cortos (`AGENTS.md`, regla 7.4).
7. **Volver a la paridad** (según D1: no pasar `--settings`; o `SET GLOBAL sql_mode='NO_ENGINE_SUBSTITUTION'`, o revertir `compose.yaml` y reiniciar) y **comprobarla**, con las mismas tres señales, ahora al revés: `@@global.sql_mode` y `@@session.sql_mode` **iguales a la línea base**; `check` **con** `mysql.W002`; `paridad_replica.py` con código **0**; la suite otra vez en **875 `OK` (2 omitidas)** (o la línea base del paso 1). **Si D2 = C:** devolver la réplica a un estado conocido (restaurar el respaldo del paso 2 o refrescarla, `replica-local.md`, sección 9), porque los flujos dejaron datos de prueba. Detener `runserver` y los servidores de prueba; `docker compose stop` al terminar (`replica-local.md:217`).
8. **Bitácora y cierre.** `bitacora-06-05.md` con la plantilla de `_planificacion/README.md` (6.2) y la tabla de medición; actualizar el registro y la definición de la épica; nota en AUD-02-020 (sigue `Abierto`); estado `En revisión`; mensaje de commit sugerido (una línea, hasta 200 caracteres, contada). **No hay etiqueta ni despliegue.**

## Cómo se clasifica un fallo

Un fallo en modo estricto **no es todavía un defecto de la aplicación**. Cada uno se clasifica con una pregunta: **¿puede un usuario real llegar a ese valor por la interfaz, y la aplicación lo guardaría?**

| Clase | Significa | Cómo se reconoce | Qué se hace |
| :---- | :-------- | :--------------- | :---------- |
| **A · Dato que se truncaba** | La aplicación guarda, hoy y en producción, un valor que MySQL recorta o ajusta en silencio | El valor llega a la base por una vista real (el formulario no lo detiene) y la base **lo recortaba** | Se anota con la vista y el campo, **sin datos de clientes**; pasa a D4 |
| **B · Prueba que dependía del truncado** | El valor que no cabe lo puso la propia prueba o su factoría | Ningún usuario real podría producirlo; la prueba nunca supo que el dato se recortaba | Se anota con la prueba y el valor; **no** se corrige aquí |
| **C · Otro** | Efecto del modo sin relación con recortes: el sensor de entorno, un mensaje de error distinto, un fallo intermitente o del entorno | No encaja en A ni en B | Se anota; los intermitentes se repiten (paso 4) y se descartan si no son estables |

Plantilla de la tabla de medición (para la bitácora de la ejecución):

| # | Dónde (prueba o flujo) | Mensaje, primera línea (sin datos) | Valor que no cabe y su límite | Clase | ¿Llega por la interfaz? | Evidencia |
| :- | :--------------------- | :--------------------------------- | :---------------------------- | :---- | :---------------------- | :-------- |
| — | — | — | — | — | — | — |

Los casos dudosos se anotan como dudosos: **no se fuerza una clase**.

## Cómo se sabe que producción no cambió

Esta iteración **no despliega**, y el único modo de que producción cambie es un despliegue. Comprobaciones, todas baratas:

1. **No hay etiqueta nueva:** `git tag --list` no suma ninguna respecto de `v6.4-modulo-bd` (la última de la Épica 06) [documento]. El desarrollador la revisa al hacer el commit.
2. **El diff solo toca documentos:** `git diff --stat` antes del commit muestra únicamente archivos de `_planificacion/` (y, si el desarrollador lo pide, `docs/operacion/pruebas.md`). **Cualquier archivo de `pedidos/`, `PedidosApp/`, `requirements.txt` o `compose.yaml` en ese diff es una señal de que algo salió del alcance.**
3. **Nadie tocó PythonAnywhere:** el agente no accede; el desarrollador no hace Reload. Si quiere una confirmación explícita, en la consola del servidor `git describe --tags --exact-match` debe responder `v6.4-modulo-bd` (el comando que ya usa el registro en la 05-00) [documento]. **Es opcional:** no es evidencia que la iteración necesite.
4. **El `sql_mode` de producción** sigue siendo el del 2026-10-20 (`NO_ENGINE_SUBSTITUTION`): la iteración no lo vuelve a medir. Si el desarrollador quisiera la lectura, es una consulta de solo lectura que hace él (`SELECT @@sql_mode`).

## Criterios de aceptación

- [ ] D1 a D4 decididas y registradas en el registro y en la bitácora de la ejecución.
- [ ] **Línea base** en modo de paridad copiada: suite (875 `OK` y 2 omitidas, o el valor real), `check` con `mysql.W002`, `paridad_replica.py` con código 0, `@@global.sql_mode` y `@@session.sql_mode` literales.
- [ ] **Modo estricto comprobado activo** con las tres señales (valor literal de `@@session.sql_mode`, `check` sin `mysql.W002`, `paridad_replica.py` con código 1).
- [ ] **Suite completa en modo estricto**, al menos dos corridas, con el número de pruebas, los fallos y su clasificación A, B o C. Los dos fallos esperados declarados como tales (no como regresiones).
- [ ] **Flujos** según D2: resultado por flujo («pasa», «falla» o «no medible», con motivo). El flujo «respaldo» queda **declarado como no medible** o medido con la salvedad escrita.
- [ ] **Vuelta a la paridad comprobada:** `@@global.sql_mode` y `@@session.sql_mode` como en la línea base, `check` con `mysql.W002`, `paridad_replica.py` con código 0, suite otra vez en la línea base. Ningún servidor de desarrollo quedó corriendo.
- [ ] Si hubo flujos en la réplica (D2 = C): réplica devuelta a un estado conocido.
- [ ] **Producción no cambió:** sin etiqueta ni despliegue; el diff solo toca documentos (más lo que D1 haya declarado).
- [ ] **Sin datos personales** en la bitácora: solo conteos, nombres de prueba, límites y mensajes cortos.
- [ ] `bitacora-06-05.md` escrita; registro y definición de la épica al día; AUD-02-020 con su nota (**sigue `Abierto`**).
- [ ] `docs/operacion/pruebas.md:42` (que dice «cuando 04-05 evalúe el modo estricto») corregido o anotado como pendiente.
- [ ] La Épica 06 lista para cerrar **con las salvedades que sigan** (primera mantención automática del 2026-12-15, recalibrar la base fija): el cierre lo decide el desarrollador.

## Riesgos

1. **La réplica tiene datos reales de producción.** Si algún flujo escribe en ella, **respaldo antes y refresco después** (pasos 2 y 7); la unidad debe estar cifrada (`replica-local.md`, sección 2); nada de capturas con datos de clientes; el agente no abre volcados. Con D2 = A o B no hay datos reales en juego.
2. **No dejar la réplica en modo estricto.** Un servidor que se queda en estricto hace que la suite, `paridad_replica.py` y cualquier `runserver` midan distinto a producción **sin que nadie lo note**. Por eso el paso 7 existe y es un criterio de aceptación, y por eso D1 = A es la recomendada: no hay nada global que olvidar. Con B o C, **no cerrar la terminal sin revertir**.
3. **No concluir que un fallo es un error de la aplicación.** Un fallo puede ser de la prueba (clase B), del entorno (C) o un dato que de verdad se recortaba (A). Decide la pregunta de la clasificación, no el color del resultado.
4. **Medir con un modo que no está activo.** Una prueba que «pasa» en modo estricto no significa nada si el modo no estaba activo. Por eso el paso 3 pide tres señales **antes** de medir.
5. **`SET GLOBAL` afecta a todo el contenedor** (D1, opciones B y C): `manzagrafica_local` incluida, y cualquier `runserver` que reconecte.
6. **El resultado caduca.** Vale para el código de hoy y para escrituras futuras; la Épica 07 y la 14 cambian el código, y la medición **no audita lo que producción ya guardó** (E6).
7. **Restaurar bajo modo estricto puede dejar la réplica a medias** (`DROP DATABASE` y recarga): solo con el respaldo del paso 2 hecho y con D1 = B.
8. **Dependencia del desarrollador.** El agente no ejecuta Docker ni `mysql`: los pasos 2, 3 y 7 (con B o C) y los flujos de D2 = C esperan a una persona.
9. **Texto viejo que confunde.** Tres documentos cerrados dicen «el modo estricto se prueba en 04-05» y la sección 4 de `pruebas.md` sigue diciéndolo (ver «Contradicciones y avisos»).
10. **Lo que la suite deja sin mirar.** No ejecuta `mysql`/`mysqldump` ni escribe en `media/` [documento: `pruebas.md:177`]; un verde de la suite no cubre respaldo ni restauración.

## Por qué va en este orden

La 06-04 deja la pantalla de la base de datos y la descarga de respaldos funcionando, y D4 de la 06-04 la puso antes. Esta va al final porque **no cambia nada** y porque medir el modo estricto sobre un código que todavía se está moviendo (06-01 a 06-04) habría dado un resultado que caduca antes de leerlo.

## Qué se aprende

- **`sql_mode` decide si MySQL rechaza o recorta.** Con `STRICT_TRANS_TABLES`, un valor que no cabe es un **error**; sin él, es un **aviso** y el dato queda cambiado. *Ejemplo, no es código del proyecto:*

  ```sql
  -- Columna de 5 caracteres. Sin modo estricto: guarda 'abcde' y avisa. Con modo estricto: error.
  INSERT INTO ejemplo (texto) VALUES ('abcdefghij');
  SHOW WARNINGS;   -- el aviso del recorte
  ```

- **El modo vive en el servidor o en la conexión, no en la base de datos.** Cambiarlo «para una sola base» no existe. Por eso se piensa primero **dónde** se activa y **cómo** se revierte.
- **Una prueba que falla a propósito es un sensor.** `test_entorno` está escrita para fallar si el modo cambia: aquí su fallo prueba que el modo quedó activo. Y la prueba que **no** falla cuando debería es la que hay que sospechar.
- **Medir antes de proponer.** Esta iteración no dice «activemos el modo estricto»: dice qué pasaría. Qué hacer con eso es otra decisión.
- **Un fallo no es un defecto.** Se pregunta si un usuario real podría producirlo.
- **La interfaz protege más que la base.** Los formularios validan largo y rango antes de llegar a MySQL; el modo estricto es la segunda barrera, y lo que más interesa medir es lo que se escribe **sin** formulario.

## Contradicciones y avisos

1. **Este «06-05» no es la antigua 06-05.** Tras la RDA-014, la antigua 06-05 (capa de servicios) es la **07-02** [documento: `decisiones.md:216`]. Los documentos anteriores al 2026-10-27 que dicen «06-05» hablan de aquella. Esto afecta a **AUD-02-014** y **AUD-02-015** en `auditoria-tecnica.md` (notas del 2026-12-07 agregadas sin reescribir los hallazgos). **Lo que verifiqué:**
   - **AUD-02-015** (cantidades con `float`): la definición de la Épica 07 incluye en la 07-02 convertir las cantidades con `Decimal` [documento: `definicion-epica-07.md:19`; confirmado el 2026-12-01 por la 05-02, que dejó a AUD-02-015 en la 07-02]. **Pero la 07-02 no está redactada** (no hay archivo de iteración; el registro la tiene `Pendiente`) y el código sigue con `float(...)` [código: `views.py:251`, `:352`, `:923`, `:976`]. Está cubierto **en la definición**, no en una iteración.
   - **AUD-02-014** (valor neto o total en la conversión): **no consta un destino único.** `definicion-epica-07.md:19` lo menciona en la 07-02 «según la respuesta del cliente», mientras el registro (sección 3, filas sobre AUD-02-014) lo manda a una iteración de cotizaciones de la **Épica 14**, con una RDA previa. `PENDIENTE_DESARROLLADOR`.
2. **Textos que dicen «el modo estricto se prueba en 04-05»**: `iteracion-02-01.md:39` y `:71`, `definicion-epica-02.md:158` y las notas de AUD-02-020 de 00-03 y 02-01 [documento]. Son documentos cerrados o notas históricas y **no se reescriben**: la 04-05 ya lo dejó resuelto (D4). **El que sí está vivo** es `docs/operacion/pruebas.md:42` («cuando 04-05 evalúe el modo estricto»); se corrige al ejecutar esta iteración, sin consulta (`docs/` es editable) [criterio de aceptación].
3. **La tabla de paridad dice «el modo estricto solo para la base de pruebas (opción C) se evalúa en 02-01»** (`replica-local.md:188`): la 02-01 lo resolvió con la opción A (paridad). Texto viejo de una tabla que registra la decisión del 2026-10-21; no se toca.
4. **`mysql.W002` ya figura como pendiente para la 06-05** en el registro [documento]: la 06-04 no informó si apareció en su `migrate --plan`. La iteración no la resuelve (no se silencia): la mide.
5. **No leí** `plan-de-trabajo.md`, `producto.md`, `bitacora-02-01.md` entera ni los volcados; lo que cito de ellos viene de la auditoría, la definición de la épica y el registro.
