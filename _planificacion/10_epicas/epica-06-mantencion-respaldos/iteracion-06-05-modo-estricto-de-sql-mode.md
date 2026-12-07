# Iteración 06-05 · Modo estricto de `sql_mode` (medición en la réplica)

- **Épica:** 06 · Mantención automatizada y respaldos
- **Estado:** **Terminada (2026-12-07, por instrucción expresa del desarrollador; sin despliegue ni etiqueta).** Excepción a `AGENTS.md`, sección 10, paso 8, como en las iteraciones anteriores. **AUD-02-020 sigue `Abierto`.** ~~**En revisión (2026-12-07)**~~ Ejecutada y revertida. Suite en estricto: 875 pruebas, solo el fallo esperado del sensor, en dos corridas; 10 flujos pasan y el respaldo queda «no medible en local»; **sin fallos de clase A ni B**; vuelta a la paridad comprobada (875 `OK`, 2 omitidas). Ver [bitacora-06-05](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-05.md). **Corrección:** la señal de `mysql.W002` es `check --database default` (con `check` sin opciones no aparece). ~~**Pendiente, decisiones cerradas (2026-12-07).**~~ ~~Pendiente (redactada el 2026-12-07); hasta que decida D1 a D3 no se puede empezar.~~ El desarrollador decidió D1 a D4 el mismo 2026-12-07 [dicho; ver [bitácora de decisiones](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-05-decisiones.md)]. **Sin ejecutar:** no se escribió código, pruebas ni migraciones, no se ejecutó la suite ni ningún comando contra una base de datos, no se usó `docker` y no se abrió `backups/`. Se ejecuta cuando el desarrollador lo indique, y **arranca con el paso 0, que es suyo**.
- **Subfase del plan:** ninguna. El origen es AUD-02-020 y la D4 de la 04-05 (2026-11-17); entró a la Épica 06 en la alineación del 2026-12-03 ([bitácora](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-00-alineacion.md)). No leí `plan-de-trabajo.md` para esta redacción.
- **Depende de:** 06-04 `Terminada` (2026-12-06) [documento: registro y definición de la épica]. Va **después** de la 06-04 por la D4 de la 06-04 [documento]. ~~Las demás dependencias formales: `PENDIENTE_DESARROLLADOR` (**D3**).~~ **D3 = A (2026-12-07):** no hay otras.
- **Es dependencia de:** nada. Es lo último que le falta a la Épica 06 (la épica no se cierra hasta ejecutarla).
- **RDA relacionadas:** RDA-007 (un despliegue, un propósito, etiqueta antes de desplegar: **aquí no hay despliegue ni etiqueta**), RDA-014 (numeración: este «06-05» **no** es la antigua 06-05, que hoy es la 07-02; ver «Contradicciones y avisos»), RDA-021 (día 0: **no aplica**, no hay despliegue), RDA-002 (la réplica trae datos personales reales) y RDA-025 (el navegador del agente solo va al puerto 8001 con la base inventada). **No crea RDA.** Si algún día se propone el modo estricto para producción, eso sí ameritaría una (propuesta, no escrita).
- **Hallazgo que trata:** **AUD-02-020** (Media, Datos). **Lo avanza, no lo cierra:** la medición dice qué pasaría; el hallazgo se cierra, si corresponde, cuando el desarrollador decida qué hacer con producción (otra decisión, otra iteración).
- **Cambio de esquema:** ninguno. Sin migraciones: el modo SQL no es parte del esquema.
- **Respaldo previo al despliegue:** no aplica (sin despliegue). **Respaldo de la réplica:** no aplica (D2 = B: no hay flujos con datos reales; paso 2 omitido, diciéndolo).
- **Etiqueta, despliegue y Reload:** ninguno.
- **Archivos que tocará la ejecución (previsto) [inferido]:** solo documentos: la bitácora de la ejecución, `registro-pendientes.md`, `definicion-epica-06.md`, la nota de AUD-02-020 y, si el desarrollador lo pide, el texto viejo de `docs/operacion/pruebas.md` (sección 4). **No toca** `pedidos/`, `PedidosApp/`, `requirements.txt`, `scripts/` ni las pruebas. **Excepción declarada (D1 = C):** `compose.yaml` (línea 23) **lo edita el desarrollador, solo de forma temporal**, durante la medición; el agente no lo edita y **no debe quedar en ningún commit** (paso 7).

## Objetivo

Saber, con mediciones y no con suposiciones, **qué pasaría con la aplicación si MySQL rechazara en lugar de recortar**: correr la suite de pruebas y los flujos principales con `STRICT_TRANS_TABLES` activo en el contenedor local, anotar qué falla y qué no, volver a la paridad con producción y **no cambiar nada en producción**.

## Cómo se lee este documento

Cada dato lleva su origen: **[código]** (leído el 2026-12-07), **[documento]** (otro archivo de `_planificacion/` o `docs/`, **leído** el 2026-12-07: eso es lo que significa «verificado en documentos»), **[dicho]** (lo afirma el desarrollador en el chat; no hay otro registro), **[inferido]** (deducción mía, por confirmar) y **[general]** (conocimiento general de MySQL, Docker o Django que **no verifiqué en este repositorio**: el primer paso de la ejecución es comprobarlo). Yo no medí nada: no ejecuté `manage.py`, ni `docker`, ni `mysql`. Lo que **propongo** y no está decidido lo digo así.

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

- `sql_mode` es una variable **del servidor** (global) o **de la conexión** (sesión); no se fija por base [general]. Dentro del contenedor `manzagrafica-mysql` viven `manzagrafica_local`, `manzagrafica_replica`, `manzagrafica_e2e` (si existe) y, mientras corre la suite, `test_manzagrafica` [documento: `replica-local.md:27` (que lista solo las dos primeras: es anterior a la RDA-025), `pruebas.md:31`, `pruebas.md` sección 11.3].
- Por eso «una base aparte» **aísla los datos, no el modo**: sirve si lo que quieres proteger son los datos reales; no sirve para activar el modo «solo ahí». **Con D1 = C el modo cambia para todo el contenedor**, y esa es la consecuencia que el desarrollador aceptó (ver D1).
- Otra consecuencia [general]: cambiar el modo **global** solo afecta a las conexiones **nuevas**; las conexiones abiertas siguen con el valor que tenían. Con D1 = C el contenedor **se recrea**, así que todas las conexiones se cierran y las nuevas nacen con el modo nuevo (en local no hay `conn_max_age`, `settings.py:174-183`) [código]. Aun así, el servidor de pruebas se levanta **después** del cambio.

### E6. Lo que el entorno no permite medir

- **El PC no tiene `mysql` ni `mysqldump`** y no se instalan [documento: `replica-local.md:206`]. La acción web «Respaldar BD» ejecuta `mysqldump`, así que **no funciona en el PC**, y además `replica-local.md:204` prohíbe usarla en la réplica. **El flujo «respaldo» no se puede medir.** D2 = B lo declara «no medible en local».
- La suite **no ejecuta `mysql` ni `mysqldump`** [documento: `pruebas.md:177`]: no cubre el respaldo ni la restauración reales.
- Un volcado de **lectura** (`mysqldump`) no debería depender del modo; **cargar** un volcado (restaurar) sí podría, si el volcado trae valores que el modo estricto rechaza [general]. Tampoco sé si el volcado fija su propio `sql_mode` al cargarse [general, no verificado]. **Con D2 = B no se restaura ningún volcado: eso queda sin medir.**
- **El agente no ejecuta `docker`, `mysql`, `mysqldump` ni `dbshell`** [documento: `AGENTS.md`, sección 6; `replica-local.md:6`]. Todo lo que cambie el servidor lo hace el desarrollador.
- **Límite del método:** la medición dice qué fallaría **de aquí en adelante**, con el código de hoy. **No audita los datos que producción ya guardó:** un texto que ya se recortó en el pasado no aparece. Eso sería otra consulta, de solo lectura (propuesta en el registro, sección 4: **pendiente aparte, no la cubre esta iteración**).

## Alcance

**Dentro** (decisión del desarrollador, 2026-12-03 [dicho; documento: definición de la épica, alcance 5]):

1. Línea base de la suite y del entorno **en modo de paridad**.
2. Activar el modo estricto en el contenedor local **de forma temporal y reversible** (D1 = C: el desarrollador edita `compose.yaml` y recrea el contenedor).
3. Correr la suite completa y los flujos principales con Playwright en `http://127.0.0.1:8001`, base `manzagrafica_e2e`, datos ficticios (D2 = B).
4. **Anotar** qué falla y qué no, y clasificar cada fallo.
5. **Revertir** (`git checkout -- compose.yaml`, recrear el contenedor) y comprobar la paridad.
6. Dejar todo en la bitácora de la ejecución.

**Qué modo se mide.** Solo `STRICT_TRANS_TABLES` sobre lo que ya hay: el valor de la medición es `STRICT_TRANS_TABLES,NO_ENGINE_SUBSTITUTION`. El modo por defecto de MySQL 8.0 trae además otras banderas (`ONLY_FULL_GROUP_BY`, `NO_ZERO_IN_DATE`, `NO_ZERO_DATE`, `ERROR_FOR_DIVISION_BY_ZERO`) [general]; **no se miden aquí**. Si el desarrollador algún día quisiera alinear producción con el modo por defecto, esa medición no la cubre (propuesta en el registro, sección 4).

## Fuera de alcance

- **Activar el modo estricto en producción**, o proponerlo con una RDA: otra decisión y otra iteración (decisión del 2026-12-03). Esta iteración solo entrega información para esa decisión.
- **Corregir lo que falle** (código o pruebas): se anota; no se arregla aquí (`AGENTS.md`, sección 10, paso 3). Lo que corresponda irá a otra iteración, previa decisión (D4 = B).
- **Cambiar de forma permanente** `compose.yaml`, `settings.py`, `test_entorno.py` o `DIFERENCIAS_ACEPTADAS` de `paridad_replica.py`. La edición de `compose.yaml` de D1 = C es **temporal** y se revierte en el paso 7. Aceptar la diferencia en el guion convertiría el modo estricto en «normal»: es lo contrario de lo que se mide.
- Editar `settings.py` (ni siquiera para leer un interruptor desde el entorno): sigue sin proponerse (ver D1).
- Silenciar `mysql.W002`.
- Los demás modos de MySQL (ver «Qué modo se mide»).
- Auditar los datos que producción ya tiene.
- Flujos con datos reales de la réplica y restaurar un volcado (D2 = B los deja fuera).
- **AUD-02-014 y AUD-02-015**: solo se anotan (ver «Contradicciones y avisos»).

## Quién hace qué

Con D1 = C, **el agente no corre nada que dependa del modo hasta que el desarrollador confirme, con el valor literal, que el modo está activo** (paso 3). La línea base (paso 1) la toma el agente **antes** de que el desarrollador toque el compose.

| Quién | Qué | Por qué |
| :---- | :-- | :------ |
| **Desarrollador** | Paso 0 (contenedor, `manzagrafica_e2e`, `compose.yaml` limpio, Playwright conectado). Pasos 3 y 7: **editar `compose.yaml`**, recrear el contenedor con `docker compose up -d`, correr `SELECT @@global.sql_mode, @@session.sql_mode;`, avisar al agente; al final, `git checkout -- compose.yaml`, recrear, volver a comprobar y mostrar `git status`. El commit, armado **por archivo** | Prohibido para el agente: `docker`, `mysql` y editar el compose (`AGENTS.md`, sección 6; `replica-local.md:6`). La edición del compose es consulta previa y D1 = C la acepta |
| **Agente** | Paso 1 (línea base). **Solo después del aviso del desarrollador:** las tres señales (paso 3), la suite en estricto (paso 4), los flujos con Playwright en el 8001 (paso 5), la clasificación y la bitácora (paso 6), las comprobaciones de la vuelta a la paridad y el cierre documental (paso 7). `git status` y `git diff --stat` solo para leer | Permitido por `AGENTS.md` (secciones 5 y 6; RDA-025). Lo que cambie el servidor no lo toca |

## Decisiones (D1 a D4, decididas el 2026-12-07)

**Dichas por el desarrollador el 2026-12-07, elegidas en una ventana emergente del chat [dicho].** No hay otro registro de esa conversación y **no dio motivos**: no le atribuyo ninguno. Las opciones, ventajas y riesgos de la redacción se conservan; lo ~~tachado~~ es la recomendación que no se siguió. Registro de la sesión: [bitácora de decisiones](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-05-decisiones.md).

### D1. Cómo se activa el modo estricto

**Decidida (2026-12-07, dicha por el desarrollador): C · editar `compose.yaml` (línea `--sql-mode=`) y reiniciar el contenedor.** ~~Recomendada: A (por conexión, con un módulo de ajustes fuera del repositorio).~~

| Opción | Qué es | Ventajas | Riesgos |
| :----- | :----- | :------- | :------ |
| ~~**A (recomendada)** · Por conexión, con un módulo de ajustes fuera del repositorio~~ | ~~Un archivo propio, **fuera del repo**, que importa los ajustes del proyecto y agrega `OPTIONS['init_command'] = "SET sql_mode='STRICT_TRANS_TABLES,NO_ENGINE_SUBSTITUTION'"`. Se usa con `--settings` y `PYTHONPATH`, solo en esa terminal~~ | ~~No cambia el servidor, ni `compose.yaml`, ni `settings.py`; no hay nada que revertir; no afecta a `manzagrafica_local`; no necesita `docker` ni `mysql`, así que la puede correr el agente~~ | ~~No sirve para medir restauración; nunca se ensayó este mecanismo en el proyecto; el hook de Playwright podría objetar un `runserver` con `--settings` [no verificado]~~ |
| **B · Global, con `SET GLOBAL` desde el contenedor** | El desarrollador ejecuta `SET GLOBAL sql_mode='STRICT_TRANS_TABLES,NO_ENGINE_SUBSTITUTION'` y al final lo revierte | Cubre todo lo que se conecte; no toca archivos del repo; al reiniciar el contenedor vuelve al valor de `compose.yaml` [general] | Afecta a todas las bases del contenedor, incluida `manzagrafica_local`; si se olvida revertir, la réplica queda fuera de paridad; no lo puede ejecutar el agente |
| **C · Editar `compose.yaml` y reiniciar el contenedor — ELEGIDA** | Cambia la línea `--sql-mode=` del compose y se recrea el contenedor | El estado queda escrito y visible; **el servidor de pruebas arranca con el comando de `AGENTS.md` tal cual, sin `--settings`** | **Consulta previa** (`AGENTS.md`, sección 6); es un cambio de archivo versionado que hay que **revertir y no commitear**; exige recrear el contenedor; alcance global (como B), con más riesgo de olvido |
| **D · Contenedor o base aparte** | Un segundo MySQL, con su propio volumen y puerto, ya en modo estricto | Aísla datos y modo | Más trabajo y más disco; `mysql_data` es externo y habría que crear otro volumen. Una **base** aparte dentro del mismo contenedor **no** aísla el modo (E5) |

**Qué se decidió, en concreto:**

- **Lo edita el desarrollador, no el agente**, y es **temporal**. El cambio es la línea 23 de `compose.yaml` [código: `--sql-mode=NO_ENGINE_SUBSTITUTION`], que pasa a `--sql-mode=STRICT_TRANS_TABLES,NO_ENGINE_SUBSTITUTION` (el valor de «Qué modo se mide»). Nada más del archivo.
- **Consulta previa:** `AGENTS.md`, sección 6, exige consulta previa para editar el archivo compose. **Esta decisión es esa consulta**: el desarrollador la aceptó. El agente sigue sin editar `compose.yaml`, ni ahora ni durante la ejecución.
- **Se recrea el contenedor con el comando que ya documenta `replica-local.md`** (sección 3, paso 4): `docker compose up -d`, y se espera `ready for connections` con `docker compose logs -f db`. Nunca `docker compose down -v` ni `docker volume rm mysql_data` (`replica-local.md`, advertencia inicial; encabezado de `compose.yaml`). El volumen `mysql_data` es externo: recrear el contenedor no lo toca [documento: `replica-local.md`, sección 1 y 3; **que `docker compose up -d` recree el contenedor al cambiar su configuración es [general]**: la comprobación del `SELECT @@sql_mode` lo confirma o lo desmiente].
- **Sin `--settings`.** Se quita todo lo que dependía de un módulo de ajustes externo: el servidor de pruebas arranca con el comando de `AGENTS.md`, sección 5, sin cambios.

**Por qué se aparta de la recomendada.** **El desarrollador no dijo el motivo** [dicho]. Lo único que puedo citar es lo que la tabla de la redacción ya anotaba a favor de C: «el estado queda escrito y visible» [documento], y que C quita la duda de si el hook de Playwright objetaría un `runserver` con `--settings` (la opción A) [documento: duda anotada como «no verificado»]. **Esas son ventajas de la opción, no la razón de la persona.** Si el desarrollador quiere dejar su motivo escrito, lo agrega aquí.

**Riesgos que el desarrollador acepta con C** (los de la redacción, más los que trae el compose):

1. **Alcance global.** El modo estricto vale para **todas las bases del contenedor**, incluida `manzagrafica_local` (los datos de desarrollo) y la réplica, y para cualquier proceso que se conecte mientras dure. Durante la medición no se usa la réplica en el puerto 8000, no se corre `migrate` ni se trabaja en la base local.
2. **Un archivo versionado queda modificado.** Mientras la medición dure, `git status` lista `compose.yaml`. **No se commitea** y no se usa `git add .` ni `git commit -a`: el commit se arma por archivo (paso 7).
3. **Si se olvida revertir**, la suite, `paridad_replica.py` y cualquier `runserver` miden distinto a producción sin que nadie lo note. Por eso el paso 7 existe y es obligatorio.
4. **La reversión con `git checkout -- compose.yaml` descarta cualquier cambio sin commitear de ese archivo**, no solo el de esta iteración. Por eso el paso 0 exige que `compose.yaml` esté limpio antes de editarlo.
5. **Recrear el contenedor corta las conexiones abiertas** (incluido cualquier `runserver` o la suite). Se hace con todo detenido.
6. **No sirve para medir una restauración con datos reales**: D2 = B la deja fuera de todos modos.
7. **Depende del desarrollador.** El agente no ejecuta `docker`: los pasos 0, 3 y 7 esperan a una persona.

**Editar `settings.py`** para leer un interruptor desde el entorno **no se propuso ni se decidió**: es un cambio de código que viaja a producción en el próximo despliegue aunque quede inerte, y esta iteración existe para que producción no cambie. Sigue fuera de alcance.

### D2. Qué entra además de la suite

**Decidida (2026-12-07, dicha por el desarrollador): B · suite + flujos con Playwright en `http://127.0.0.1:8001`, base `manzagrafica_e2e`, datos ficticios** (la que la redacción recomendaba).

| Opción | Qué es | Ventajas | Riesgos |
| :----- | :----- | :------- | :------ |
| **A · Solo la suite** | `python manage.py test pedidos` en modo estricto, más el control de la vuelta a paridad | Sin datos reales; rápida | La suite no ejecuta `mysql`, no mira `media/` y las factorías crean datos «bien portados»: puede pasar en verde y dejar sin medir lo que hace la interfaz |
| **B · Suite + flujos de la aplicación contra la base inventada — ELEGIDA** | Además, el agente recorre con Playwright (solo `http://127.0.0.1:8001`, base `manzagrafica_e2e`, datos ficticios) los flujos del paso 5, con el modo estricto activo | Mide los formularios y las vistas reales **sin tocar datos reales**: no necesita respaldo ni refresco de la réplica; la hace el agente; encaja con RDA-025. **Con D1 = C el servidor arranca sin `--settings`**: el riesgo que la redacción anotaba para D1 = A no aplica | No son datos reales: no ve filas viejas de producción. Depende de que `manzagrafica_e2e` exista y de que el MCP de Playwright esté conectado (paso 0) |
| **C · Suite + flujos con datos reales de la réplica (y, si se quiere, restaurar un volcado)** | El desarrollador recorre los flujos en la réplica (puerto 8000) | Mide con los datos reales | Escribe en la réplica: respaldo antes y refresco después; datos personales (RDA-002); el agente no puede mirar las pantallas con datos reales |

- **El flujo «respaldo» se declara «no medible en local» [dicho, D2]:** no hay `mysqldump` en el PC (`replica-local.md:206`) y `replica-local.md:204` prohíbe «Respaldar BD» y «Restaurar» en la réplica [documento]. Lo único sensible al modo sería **cargar** un volcado: queda sin medir. La pregunta que la redacción dejó abierta («¿aceptas esa salida?») queda respondida.
- **Sin datos reales en juego:** no hay respaldo de la réplica (paso 2 omitido), ni refresco, ni comprobación de cifrado (esta última es requisito para **restaurar** datos reales, `replica-local.md`, sección 2: no se restaura nada).
- **No es una revisión visual:** la iteración no toca plantillas ni estilos, así que no aplica la revisión a 360 px ni en modo oscuro de `AGENTS.md`, sección 10, paso 5. Basta un ancho (1280 × 800).

### D3. Dependencias formales

**Decidida (2026-12-07, dicha por el desarrollador): A · solo la 06-04 `Terminada` (2026-12-06)** (la que la redacción recomendaba).

| Opción | Qué es | Ventajas | Riesgos |
| :----- | :----- | :------- | :------ |
| **A · Solo la 06-04 `Terminada` — ELEGIDA** | Ya cumplida el 2026-12-06 [documento] | Se puede ejecutar cuando quieras | Mide el código de hoy; la Épica 07 lo va a mover (el resultado vale «a la fecha del commit», y la bitácora lo dice) |
| **B · A, más réplica refrescada antes de medir** | Refresco con un respaldo reciente verificado | Datos más cercanos a producción (solo importaba con D2 = C) | Un paso más del desarrollador |
| **C · Esperar a la 07-02** | Medir después de que AUD-02-015 se corrija | Quita un candidato conocido | Retrasa el cierre de la Épica 06 sin necesidad |

El refresco de la réplica **no aplica**: con D2 = B no se usan datos reales.

### D4. Qué se hace con lo que falle

**Decidida (2026-12-07, dicha por el desarrollador): B · anotar todo en la bitácora y proponer en el registro, sección 4; el desarrollador decide si se abre un hallazgo** (la que la redacción recomendaba).

| Opción | Qué es | Ventajas | Riesgos |
| :----- | :----- | :------- | :------ |
| **A · Solo anotar** | Todo queda en la bitácora de la ejecución | No infla la auditoría | Los hallazgos de clase A quedarían sin dueño ni número |
| **B · Anotar y proponer — ELEGIDA** | La bitácora lo anota todo; los de clase A pasan como **propuesta** a la sección 4 del registro y el desarrollador decide con la bitácora en la mano si se abre un hallazgo | Nada se pierde y nadie abre hallazgos sin confirmar | Un paso de revisión más |
| **C · Abrir hallazgos directamente** | El agente agrega `AUD-0N-…` por cada fallo de clase A | Más rápido | Un fallo no es un defecto (riesgo 3); cada hallazgo abierto es un compromiso; los IDs no se reutilizan |

- En todas las opciones: **nada se corrige** dentro de esta iteración. El agente **no abre hallazgos** en `auditoria-tecnica.md`.

## Fallos esperados (no son regresiones)

Al activar el modo estricto, y **solo por eso**, esto falla o cambia. Se declara aquí para que el resumen de la suite no se lea como una regresión (`AGENTS.md`, sección 10, paso 5: «salvo las pruebas de regresión que la iteración declara como fallidas a propósito»):

| # | Qué | Qué se ve | Por qué es esperado |
| :- | :-- | :-------- | :------------------ |
| 1 | `pedidos.tests.test_entorno.EntornoBaseDePruebasTests.test_modo_sql_igual_a_produccion` (`test_entorno.py:28-30`) | `AssertionError`: el modo medido no es `NO_ENGINE_SUBSTITUTION` | Compara con el modo de producción; en modo estricto ya no coincide. **Es el sensor:** si esta prueba **no** falla, el modo no quedó activo |
| 2 | `python scripts\diagnostico\paridad_replica.py` | Fila `sql_mode … No`, «Diferencias no aceptadas: 1», `Resultado: HAY DIFERENCIAS NO ACEPTADAS`, código **1** | Mismo motivo. **No se edita `DIFERENCIAS_ACEPTADAS`** |
| 3 | `python manage.py check --database default` (~~`check`~~: sin `--database` Django no corre los chequeos de base de datos y `mysql.W002` nunca aparece; corregido el 2026-12-07) | **Desaparece** `mysql.W002` | No es un fallo: es la otra señal de que el modo está activo |

- **Cuenta esperada [inferido]:** la suite termina con `FAILED (failures=1)` como mínimo, por la fila 1. **Cualquier fallo adicional es parte de la medición**, no un esperado: se clasifica.
- **No se marcan con `@expectedFailure` ni se editan** (no hay código en esta iteración; el mecanismo es de la 02-04 y se usa para defectos, no para entornos).
- Al volver a la paridad, las tres filas **vuelven a lo normal**; si no, no volviste (paso 7).

## Pasos

Cada paso termina con lo que se copia en la bitácora. Los comandos de Docker son de **PowerShell 7** (`replica-local.md`, encabezado); los del agente, de Git Bash (`AGENTS.md`, sección 5). **Con D1 = C no hay `--settings`, ni módulo de ajustes externo, ni `PYTHONPATH`.**

0. **Antes de empezar (desarrollador).** Nada se ejecuta sin las seis confirmaciones, escritas en el chat:
   - **a)** Decisiones D1 a D4 anotadas (hechas el 2026-12-07).
   - **b)** Contenedor encendido: `docker compose up -d` (`replica-local.md`, sección 3, paso 4).
   - **c)** **`compose.yaml` limpio:** `git diff --stat -- compose.yaml` sin salida. La reversión del paso 7 usa `git checkout -- compose.yaml` y descartaría cualquier cambio sin commitear. **Recomendación:** haz primero el commit de los documentos de esta iteración, para que durante la medición `compose.yaml` sea el único archivo modificado.
   - **d)** **La base `manzagrafica_e2e` existe.** *Lo que consta en documentos:* se crea una sola vez con los pasos de `pruebas.md`, sección 11.3 (crear la base con `utf8mb4` y `utf8mb4_unicode_ci`, `migrate` con `DATABASE_URL=` vacía, usuario común `prueba_e2e`, datos inventados y credenciales en `../playwright-e2e/`); las iteraciones 14-05 y 14-06 la usaron y dejaron en ella un cliente, dos productos y pedidos ficticios [documento: `bitacora-14-05-implementacion.md`, `bitacora-14-06.md`]; `replica-local.md:27` no la lista porque es anterior a la RDA-025. ***No consta que exista hoy:*** nadie lo comprobó y el agente no ejecuta `docker`. Comprobación (patrón de `replica-local.md`, sección 4):

     ```powershell
     docker compose exec db sh -c 'exec mysql -uroot -p"$MYSQL_ROOT_PASSWORD" -e "SHOW DATABASES LIKE ''manzagrafica_e2e'';"'
     ```

     Si no devuelve nada, créala **tú** con `pruebas.md`, sección 11.3 completa (pasos 1 a 5) antes de seguir. Si existe, el agente comprueba que esté migrada con `DATABASE_URL= DB_NAME=manzagrafica_e2e python manage.py showmigrations pedidos` (lectura); si falta alguna migración, aplicarla (`migrate`) es consulta previa y la haces tú.
   - **e)** **Playwright MCP conectado** (`/mcp` muestra `playwright`) y las credenciales en `../playwright-e2e/` (el agente no las lee). Si el MCP no está conectado, los flujos del paso 5 los recorres tú contra el 8001 y se anotan como tales (`AGENTS.md`, sección 10, paso 5).
   - **f)** No hay `runserver` corriendo en el 8000 ni en el 8001.
   - **g)** **Línea base del modo global**, antes de tocar nada: `docker compose exec db sh -c 'exec mysql -uroot -p"$MYSQL_ROOT_PASSWORD" -e "SELECT @@global.sql_mode, @@session.sql_mode;"'` (patrón de `replica-local.md:109`). Pega el valor literal: esperado `NO_ENGINE_SUBSTITUTION`.

   Cifrado de D: y respaldo de la réplica: **no aplican** (D2 = B, no se restaura ni se escribe en datos reales).
1. **Línea base en modo de paridad (agente, antes de la edición del compose).**
   - `python manage.py test pedidos --noinput`: hoy **875 pruebas `OK` (2 omitidas)** [documento: cierre de la 06-04; los commits posteriores son solo documentos]. Si el número cambió, se anota y esa es la línea base. La suite usa `test_manzagrafica` (`pruebas.md`, sección 3): no depende de `DB_NAME`.
   - `python manage.py check --database default`: debe mostrar `mysql.W002` (~~`check`~~ sin opciones no la muestra; corregido el 2026-12-07).
   - `DATABASE_URL= DB_NAME=manzagrafica_replica python scripts/diagnostico/paridad_replica.py` y su código de salida: **0** («PARIDAD con diferencias aceptadas»). El guion es de solo lectura y no muestra filas (`replica-local.md`, sección 7); el valor de `@@sql_mode` de la conexión sale en su fila.
   - En la bitácora: la salida resumida de las tres, el `@@session.sql_mode` literal que muestra el guion y el `@@global.sql_mode` que pegó el desarrollador en el paso 0 g).
2. **Respaldo de la réplica: omitido** (D2 = B). La suite usa `test_manzagrafica` y los flujos la base inventada: **no hay datos reales en juego**. Se dice en la bitácora.
3. **Activar el modo estricto y confirmarlo.**
   - **a) Desarrollador:** edita la línea 23 de `compose.yaml` a `--sql-mode=STRICT_TRANS_TABLES,NO_ENGINE_SUBSTITUTION`. Nada más.
   - **b) Desarrollador:** recrea el contenedor con `docker compose up -d`; espera `ready for connections` con `docker compose logs -f db` y sal con Ctrl+C. **Nunca** `docker compose down -v` ni `docker volume rm mysql_data`.
   - **c) Desarrollador:** repite el `SELECT @@global.sql_mode, @@session.sql_mode;` del paso 0 g) y pega el valor **literal** (debe contener `STRICT_TRANS_TABLES`; el orden exacto se anota como sale, no lo supongo). **Si no cambió**, el contenedor no se recreó: avisa y no sigas (otra forma de recrearlo, como `--force-recreate`, es [general] y se acuerda antes).
   - **d) Desarrollador:** avisa al agente: «el modo está activo». **El agente no corre los pasos 4 y 5 antes de ese aviso.**
   - **e) Agente, las tres señales**, copiadas en la bitácora: `@@session.sql_mode` literal de la fila del guion; `check --database default` **sin** `mysql.W002`; `paridad_replica.py` con código **1**. Si alguna no se cumple, **se detiene**: no se mide con un modo que no se sabe si está activo.
4. **Suite en modo estricto (agente).** `python manage.py test pedidos --noinput`, **dos veces** como mínimo, para separar un fallo estable de uno intermitente (`-v 2` si hace falta ver la base). Guardar la salida completa **fuera del repo**, en la carpeta temporal del agente (la suite usa datos ficticios, pero se revisa antes de citar nada). Esperado: 1 fallo (la fila 1 de «Fallos esperados»). Todo lo demás se clasifica (paso 6).
5. **Flujos principales con Playwright (agente, D2 = B).**
   - **Servidor** (Git Bash, en segundo plano, **después** del paso 3 y con el comando de `AGENTS.md`, sección 5, tal cual): `DATABASE_URL= DB_NAME=manzagrafica_e2e python manage.py runserver 127.0.0.1:8001`. El hook de Playwright exige ese `DB_NAME` y esa `DATABASE_URL` vacía (`pruebas.md`, sección 11.5).
   - **Entrada:** solo `http://127.0.0.1:8001/...`, escribiendo `E2E_USUARIO` y `E2E_CLAVE` en el formulario de acceso. **No se abre el panel (`/`)**: corre la mantención diaria y puede ejecutar `mysqldump` (`pruebas.md`, sección 11.5); se entra con `?next=` hacia la pantalla del flujo, como en `pruebas.md`, sección 11.9. El usuario de pruebas es común: las pantallas de `/base_datos/` no están a su alcance (y el respaldo es «no medible» de todos modos).
   - **Cada flujo** se anota «pasa», «falla» o «no medible», con el motivo:
     - Crear y editar un pedido, con ítems y con abono.
     - Crear una cotización y convertirla en pedido (con abono).
     - Ingresar y editar un pago.
     - Duplicar un pedido.
     - Creación rápida de cliente y de producto (las rutas internas `api/…/nuevo/`, `AGENTS.md`, sección 9).
     - **Respaldo:** «no medible en local»: no hay `mysqldump` en el PC y `replica-local.md:204` lo prohíbe en la réplica (D2 = B, dicho). Restaurar un volcado tampoco se mide.
   - **Valores de borde (propuesta, para provocar el recorte si existe):** un texto del largo exacto del límite y otro un carácter más largo en los campos de la tabla de E3; una cantidad con tres decimales; un monto mayor que el tope del campo. Por la interfaz lo normal es que el formulario los rechace antes: **eso también es un resultado** («la interfaz lo detiene antes de la base»).
   - Los datos que los flujos dejan quedan en `manzagrafica_e2e` (base inventada); no hay nada que limpiar. Sin capturas ni contenido de `.playwright-mcp/` en la bitácora (`AGENTS.md`, sección 5).
   - **Al terminar:** detener el servidor y comprobar `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8001/accounts/login/` → `000`. Si responde 200, avisar al desarrollador.
6. **Clasificar y escribir la bitácora de la medición (agente).** Cada fallo se clasifica (sección siguiente) y se llena la tabla en `bitacora-06-05.md`, con la plantilla de `_planificacion/README.md` (6.2). Sin datos personales: solo conteos, nombres de prueba, límites y mensajes cortos (`AGENTS.md`, regla 7.4). Los fallos de clase A pasan como **propuesta** a la sección 4 del registro (D4 = B); **no se abren hallazgos**. La sección «Reversión» de la bitácora queda **por completar**. **Cierra con un aviso explícito al desarrollador: «el modo sigue activo; pasa al paso 7 ahora».**
7. **Reversión y cierre (paso final, obligatorio).** La iteración **no se da por terminada** sin este paso.
   - **a) Agente:** confirma que no queda ningún `runserver` (8001 → `000`) y pide la reversión.
   - **b) Desarrollador:** `git checkout -- compose.yaml`; recrea el contenedor con `docker compose up -d` y espera `ready for connections`; vuelve a correr `SELECT @@global.sql_mode, @@session.sql_mode;` y comprueba que dice **exactamente `NO_ENGINE_SUBSTITUTION`** (igual a la línea base del paso 0 g)); corre `git status` y comprueba que **`compose.yaml` no aparece**. Pega las dos salidas y avisa al agente.
   - **c) Agente, solo tras ese aviso:** `check --database default` **con** `mysql.W002`; `paridad_replica.py` con código **0**; la suite de nuevo en la **línea base del paso 1** (875 `OK`, 2 omitidas, o el valor real de entonces); `git status --short` sin `compose.yaml` y `git diff --stat` solo con archivos de documentos.
   - **d)** Si algo no coincide, **no se cierra**: se anota y se repite la reversión.
   - **e) Desarrollador:** `docker compose stop` al terminar (`replica-local.md:217`).
   - **f) Agente, cierre documental:** completa en la bitácora la sección «Reversión»; actualiza `registro-pendientes.md` (historial de una línea con enlace) y `definicion-epica-06.md`; agrega la nota de AUD-02-020 (**sigue `Abierto`**); corrige o anota `docs/operacion/pruebas.md:42`; deja el estado en `En revisión`; entrega el mensaje de commit sugerido (una línea, hasta 200 caracteres, contada) y **la lista de archivos para un commit armado por archivo**, sin `compose.yaml`. **No hay etiqueta ni despliegue.**

## Cómo se clasifica un fallo

Un fallo en modo estricto **no es todavía un defecto de la aplicación**. Cada uno se clasifica con una pregunta: **¿puede un usuario real llegar a ese valor por la interfaz, y la aplicación lo guardaría?**

| Clase | Significa | Cómo se reconoce | Qué se hace |
| :---- | :-------- | :--------------- | :---------- |
| **A · Dato que se truncaba** | La aplicación guarda, hoy y en producción, un valor que MySQL recorta o ajusta en silencio | El valor llega a la base por una vista real (el formulario no lo detiene) y la base **lo recortaba** | Se anota con la vista y el campo, **sin datos de clientes**; pasa a la sección 4 del registro como propuesta (D4 = B) |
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
2. **El diff solo toca documentos:** `git diff --stat` antes del commit muestra únicamente archivos de `_planificacion/` (y, si el desarrollador lo pide, `docs/operacion/pruebas.md`). **Cualquier archivo de `pedidos/`, `PedidosApp/` o `requirements.txt` en ese diff es una señal de que algo salió del alcance. Con D1 = C, `compose.yaml` es la señal más probable: si aparece en `git status` o en el diff, no se revirtió o se coló en el commit.**
3. **Nadie tocó PythonAnywhere:** el agente no accede; el desarrollador no hace Reload. Si quiere una confirmación explícita, en la consola del servidor `git describe --tags --exact-match` debe responder `v6.4-modulo-bd` (el comando que ya usa el registro en la 05-00) [documento]. **Es opcional:** no es evidencia que la iteración necesite. (Y el compose edita solo el MySQL **local**: no existe en producción.)
4. **El `sql_mode` de producción** sigue siendo el del 2026-10-20 (`NO_ENGINE_SUBSTITUTION`): la iteración no lo vuelve a medir. Si el desarrollador quisiera la lectura, es una consulta de solo lectura que hace él (`SELECT @@sql_mode`).

## Criterios de aceptación

- [ ] D1 a D4 decididas el 2026-12-07 (registradas en el registro y en la [bitácora de decisiones](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-05-decisiones.md)) y citadas en la bitácora de la ejecución.
- [ ] **Paso 0 cumplido:** contenedor encendido, `compose.yaml` limpio, `manzagrafica_e2e` comprobada (o creada por el desarrollador), Playwright conectado, línea base del modo global pegada.
- [ ] **Línea base** en modo de paridad copiada: suite (875 `OK` y 2 omitidas, o el valor real), `check --database default` con `mysql.W002`, `paridad_replica.py` con código 0, `@@global.sql_mode` y `@@session.sql_mode` literales.
- [ ] **Modo estricto comprobado activo**, con el `SELECT` literal del desarrollador y las tres señales del agente (`@@session.sql_mode`, `check --database default` sin `mysql.W002`, `paridad_replica.py` con código 1), **antes** de medir.
- [ ] **Suite completa en modo estricto**, al menos dos corridas, con el número de pruebas, los fallos y su clasificación A, B o C. Los dos fallos esperados declarados como tales (no como regresiones).
- [ ] **Flujos** (D2 = B): resultado por flujo («pasa», «falla» o «no medible», con motivo), solo en `http://127.0.0.1:8001` y `manzagrafica_e2e`. El flujo «respaldo» **declarado «no medible en local»**, con su motivo.
- [ ] **Reversión comprobada (paso 7):** `git checkout -- compose.yaml` hecho; `@@global.sql_mode` y `@@session.sql_mode` **iguales a `NO_ENGINE_SUBSTITUTION`**; `git status` **sin `compose.yaml`**; `check --database default` con `mysql.W002`; `paridad_replica.py` con código 0; suite otra vez en la línea base. Ningún servidor de desarrollo quedó corriendo.
- [ ] **`compose.yaml` no se commiteó:** el commit se armó **por archivo**, sin `git add .` ni `git commit -a`, y el `git status` previo al commit no lista `compose.yaml`.
- [ ] Sin escrituras en la réplica ni en `manzagrafica_local` por parte del agente: los flujos solo tocaron `manzagrafica_e2e`.
- [ ] **Producción no cambió:** sin etiqueta ni despliegue; el diff solo toca documentos.
- [ ] **Sin datos personales** en la bitácora: solo conteos, nombres de prueba, límites y mensajes cortos.
- [ ] Hallazgos de clase A **propuestos** en la sección 4 del registro (D4 = B); ninguno abierto en la auditoría.
- [ ] `bitacora-06-05.md` escrita; registro y definición de la épica al día; AUD-02-020 con su nota (**sigue `Abierto`**).
- [ ] `docs/operacion/pruebas.md:42` (que dice «cuando 04-05 evalúe el modo estricto») corregido o anotado como pendiente.
- [ ] La Épica 06 lista para cerrar **con las salvedades que sigan** (primera mantención automática del 2026-12-15, recalibrar la base fija): el cierre lo decide el desarrollador.

## Riesgos

1. **La réplica tiene datos reales de producción** y vive en el mismo contenedor cuyo modo se cambia. Con D2 = B el agente no escribe en ella ni la lee (solo `paridad_replica.py`, de solo lectura y sin mostrar filas). No se usa la réplica en el 8000 durante la medición; nada de capturas con datos de clientes; el agente no abre volcados.
2. **No dejar el contenedor en modo estricto.** Un servidor que se queda en estricto hace que la suite, `paridad_replica.py` y cualquier `runserver` midan distinto a producción **sin que nadie lo note**. Con D1 = C el estado global lo mantiene un archivo editado: por eso el paso 7 existe, es el último y es un criterio de aceptación. **No cerrar la terminal ni terminar la sesión sin revertir.**
3. **No concluir que un fallo es un error de la aplicación.** Un fallo puede ser de la prueba (clase B), del entorno (C) o un dato que de verdad se recortaba (A). Decide la pregunta de la clasificación, no el color del resultado.
4. **Medir con un modo que no está activo.** Una prueba que «pasa» en modo estricto no significa nada si el modo no estaba activo. Por eso el agente espera el aviso del desarrollador y comprueba las tres señales **antes** de medir (paso 3).
5. **El modo cambia para todo el contenedor** (D1 = C): `manzagrafica_local` incluida y cualquier proceso que se conecte. Durante la medición no se trabaja en la base local, no se corre `migrate` y no se usa la réplica.
6. **El resultado caduca.** Vale para el código de hoy y para escrituras futuras; la Épica 07 y la 14 cambian el código, y la medición **no audita lo que producción ya guardó** (E6).
7. ~~**Restaurar bajo modo estricto puede dejar la réplica a medias.**~~ **No aplica (D2 = B):** no se restaura ningún volcado.
8. **Dependencia del desarrollador.** El agente no ejecuta Docker ni `mysql`: los pasos 0, 3 y 7 esperan a una persona. Si el desarrollador no avisa, el agente **no avanza**.
9. **Texto viejo que confunde.** Tres documentos cerrados dicen «el modo estricto se prueba en 04-05» y la sección 4 de `pruebas.md` sigue diciéndolo (ver «Contradicciones y avisos»).
10. **Lo que la suite deja sin mirar.** No ejecuta `mysql`/`mysqldump` ni escribe en `media/` [documento: `pruebas.md:177`]; un verde de la suite no cubre respaldo ni restauración, y D2 = B tampoco los mide.
11. **Commitear `compose.yaml` sin querer.** Durante la medición el archivo aparece modificado en `git status`; un `git add .` o un `git commit -a` lo incluiría y el modo estricto quedaría escrito en el repositorio. Medida: **el commit se arma archivo por archivo** y el criterio de aceptación lo exige.
12. **La reversión por Git descarta todo cambio sin commitear de `compose.yaml`**, no solo el de esta iteración. Medida: paso 0 c) (archivo limpio antes de editarlo).
13. **El contenedor puede no recrearse** si Docker no detecta el cambio [general]. Medida: el `SELECT` del paso 3 c) es la prueba; si el valor no cambió, no se sigue.
14. **El servidor de pruebas y el panel.** Abrir `/` en el 8001 corre la mantención diaria y puede ejecutar `mysqldump` (`pruebas.md`, sección 11.5). Medida: entrada con `?next=` y nunca el panel.
15. **Que `manzagrafica_e2e` no exista o esté sin migrar.** No consta hoy. Medida: paso 0 d).

## Por qué va en este orden

La 06-04 deja la pantalla de la base de datos y la descarga de respaldos funcionando, y D4 de la 06-04 la puso antes. Esta va al final porque **no cambia nada** y porque medir el modo estricto sobre un código que todavía se está moviendo (06-01 a 06-04) habría dado un resultado que caduca antes de leerlo.

## Qué se aprende

- **`sql_mode` decide si MySQL rechaza o recorta.** Con `STRICT_TRANS_TABLES`, un valor que no cabe es un **error**; sin él, es un **aviso** y el dato queda cambiado. *Ejemplo, no es código del proyecto:*

  ```sql
  -- Columna de 5 caracteres. Sin modo estricto: guarda 'abcde' y avisa. Con modo estricto: error.
  INSERT INTO ejemplo (texto) VALUES ('abcdefghij');
  SHOW WARNINGS;   -- el aviso del recorte
  ```

- **El modo vive en el servidor o en la conexión, no en la base de datos.** Cambiarlo «para una sola base» no existe. Por eso se piensa primero **dónde** se activa y **cómo** se revierte. Con D1 = C se activa en el servidor y se revierte con Git.
- **Un cambio temporal de configuración se mide con la misma disciplina con que se deshace.** Cambiar el compose es fácil; lo que protege es el paso final que lo devuelve y lo comprueba con el mismo `SELECT` de antes.
- **Una prueba que falla a propósito es un sensor.** `test_entorno` está escrita para fallar si el modo cambia: aquí su fallo prueba que el modo quedó activo. Y la prueba que **no** falla cuando debería es la que hay que sospechar.
- **Medir antes de proponer.** Esta iteración no dice «activemos el modo estricto»: dice qué pasaría. Qué hacer con eso es otra decisión.
- **Un fallo no es un defecto.** Se pregunta si un usuario real podría producirlo.
- **La interfaz protege más que la base.** Los formularios validan largo y rango antes de llegar a MySQL; el modo estricto es la segunda barrera, y lo que más interesa medir es lo que se escribe **sin** formulario.

## Contradicciones y avisos

1. **Este «06-05» no es la antigua 06-05.** Tras la RDA-014, la antigua 06-05 (capa de servicios) es la **07-02** [documento: `decisiones.md:216`]. Los documentos anteriores al 2026-10-27 que dicen «06-05» hablan de aquella. Esto afecta a **AUD-02-014** y **AUD-02-015** en `auditoria-tecnica.md` (notas del 2026-12-07 agregadas sin reescribir los hallazgos). **Lo que verifiqué:**
   - **AUD-02-015** (cantidades con `float`): la definición de la Épica 07 incluye en la 07-02 convertir las cantidades con `Decimal` [documento: `definicion-epica-07.md:19`; confirmado el 2026-12-01 por la 05-02, que dejó a AUD-02-015 en la 07-02]. **Pero la 07-02 no está redactada** (no hay archivo de iteración; el registro la tiene `Pendiente`) y el código sigue con `float(...)` [código: `views.py:251`, `:352`, `:923`, `:976`]. Está cubierto **en la definición**, no en una iteración.
   - **AUD-02-014** (valor neto o total en la conversión): **no consta un destino único.** `definicion-epica-07.md:19` lo menciona en la 07-02 «según la respuesta del cliente», mientras el registro (sección 3, filas sobre AUD-02-014) lo manda a una iteración de cotizaciones de la **Épica 14**, con una RDA previa. `PENDIENTE_DESARROLLADOR`.
2. **Textos que dicen «el modo estricto se prueba en 04-05»**: `iteracion-02-01.md:39` y `:71`, `definicion-epica-02.md:158` y las notas de AUD-02-020 de 00-03 y 02-01 [documento]. Son documentos cerrados o notas históricas y **no se reescriben**: la 04-05 ya lo dejó resuelto (D4). **El que sí está vivo** es `docs/operacion/pruebas.md:42` («cuando 04-05 evalúe el modo estricto»); se corrige al ejecutar esta iteración, sin consulta (`docs/` es editable) [criterio de aceptación].
3. **La tabla de paridad dice «el modo estricto solo para la base de pruebas (opción C) se evalúa en 02-01»** (`replica-local.md:188`): la 02-01 lo resolvió con la opción A (paridad). Texto viejo de una tabla que registra la decisión del 2026-10-21; no se toca. **Ojo: esa «opción C» no es la D1 = C de esta iteración.**
4. **`mysql.W002` ya figura como pendiente para la 06-05** en el registro [documento]: la 06-04 no informó si apareció en su `migrate --plan`. La iteración no la resuelve (no se silencia): la mide.
5. **No leí** `plan-de-trabajo.md`, `producto.md`, `bitacora-02-01.md` entera ni los volcados; lo que cito de ellos viene de la auditoría, la definición de la épica y el registro.
6. **Con D1 = C, el diff de `compose.yaml` deja de ser «fuera de alcance» y pasa a ser transitorio.** La redacción original decía que `compose.yaml` en el diff era señal de error; ahora lo es solo **al final** (paso 7). Durante la medición es esperado.
7. **Sin motivo registrado para D1 = C.** El desarrollador eligió la opción sin explicar por qué se apartó de la recomendada; la iteración no lo supone.
8. **No verifiqué** que `manzagrafica_e2e` exista hoy, que Playwright esté conectado, ni que `docker compose up -d` recree el contenedor al cambiar el comando: son parte del paso 0 y del paso 3.
