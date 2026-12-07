# Bitácora · 06-05 Redacción (2026-12-07)

- **Fecha:** 2026-12-07 (hora de Chile)
- **Agente:** Claude Code (Sonnet 5.5)
- **Estado final:** iteración 06-05 redactada, `Pendiente`. Sin ejecutar.
- **Alcance:** solo documentos `.md`. Sin código, pruebas, migraciones, commit, push ni etiqueta. No ejecuté `manage.py`, `docker`, `mysql` ni ningún comando contra una base de datos, no abrí `backups/` ni `.env`, y no accedí a producción. No creé ninguna RDA. No edité `AGENTS.md`, `DESIGN.md`, `README.md`, `_planificacion/README.md`, `decisiones.md`, `plan-de-trabajo.md`, `compose.yaml`, `settings.py`, `docs/operacion/` ni el código.
- **Precondición:** la 06-04 está `Terminada` (2026-12-06) [documento: registro y definición de la épica].
- **Origen de los datos:** [código], [documento], [dicho], [inferido] y [general] (conocimiento general de MySQL o Django que **no verifiqué en este repositorio**), como en la [iteración](../../10_epicas/epica-06-mantencion-respaldos/iteracion-06-05-modo-estricto-de-sql-mode.md). **Yo no medí nada.**
- **Lo que dijo el desarrollador (dicho, en el encargo):** producción corre MySQL 8.0.46 con `NO_ENGINE_SUBSTITUTION` (verificado en producción el 2026-10-20); la réplica y las pruebas copian ese modo a propósito (00-03 y 02-01, opción A); `mysql.W002` sale en cada `migrate` y está documentada como conocida; el alcance del 2026-12-03 es solo medir en la réplica, sin cambiar producción. El dato de producción **también consta en un documento** (`linea-base-produccion.md:100`).

## Qué se hizo

| Archivo | Cambio |
| :------ | :----- |
| `10_epicas/epica-06-mantencion-respaldos/iteracion-06-05-modo-estricto-de-sql-mode.md` | Nuevo: iteración redactada, `Pendiente`, con evidencia (E1 a E6), alcance y fuera de alcance, «quién hace qué», **cuatro decisiones abiertas** (D1 a D4, cada una con opciones, ventajas, riesgos y una recomendada), fallos esperados, nueve pasos, cómo se clasifica un fallo, cómo se sabe que producción no cambió, criterios de aceptación, diez riesgos y «qué se aprende» |
| `10_epicas/epica-06-mantencion-respaldos/definicion-epica-06.md` | Estado y «última revisión»; alcance 5 con lo redactado; fila de la 06-05 en la tabla; sección «Para la redacción de 06-05» marcada como redactada y con las decisiones abiertas; precisión en el criterio de término; nota del 2026-12-07 |
| `00_producto/registro-pendientes.md` | Cabecera y entrada del 2026-12-07; fila de la 06-05 («Pendiente», redactada, con enlaces); cinco filas nuevas en la sección 3 (D1 a D4 y el destino de AUD-02-014); nota en la fila de `mysql.W002`; cuatro propuestas en la sección 4; fila en el historial. El archivo conserva sus fines de línea CRLF (comprobado: 879 CR en 879 líneas) |
| `00_producto/auditoria-tecnica.md` | Sección nueva «Notas del 2026-12-07 · redacción de la 06-05» con notas de AUD-02-020, AUD-02-014 y AUD-02-015. **Los hallazgos no se reescribieron** y no cambió ninguna gravedad ni estado |
| `99_bitacora/epica-06-mantencion-respaldos/bitacora-06-05-redaccion.md` | Nueva (esta) |

## Qué se verificó (lectura del 2026-12-07)

Todo es **[documento]** o **[código]** según se indica; los números de línea son de hoy (`main`).

- **Modo SQL en el código y los documentos:** `compose.yaml:23` (`--sql-mode=NO_ENGINE_SUBSTITUTION`); `test_entorno.py:28-30` (afirma que `@@session.sql_mode` es exactamente `NO_ENGINE_SUBSTITUTION`); `paridad_replica.py:34` (valor de producción), `:42-44` (solo el parche de Python se acepta), `:77` (mide `@@sql_mode`) y `:146` (código 1 si hay una diferencia no aceptada); `replica-local.md:26` y `:188` (paridad, opción A); `pruebas.md:40-42`; `linea-base-produccion.md:100`; `despliegue.md:718` (`mysql.W002` conocida).
- **Cómo se arma la conexión:** `settings.py:174-183` (local, sin `OPTIONS`), `:189-198` (producción vía `dj_database_url`, `conn_max_age=60`, sin `OPTIONS`) y `:209-213` (`TEST`). **No hay hoy ningún gancho para fijar el modo desde el entorno:** activarlo por la vía de Django exige editar `settings.py` o usar un módulo de ajustes externo.
- **Límites de campos** de `models.py` (tabla de E3 en la iteración).
- **Ninguna prueba lleva el comentario `# Depende del truncado silencioso (AUD-02-020)`** que `pruebas.md:42` pide: búsqueda de esa frase en `pedidos/`, sin resultados.
- **`float(...)` antes de un `DecimalField`** sigue en `views.py:251`, `:352`, `:923`, `:976` (y para mostrar, `:378` y `:996`).
- **Restricciones del entorno:** `replica-local.md:6` (los agentes no ejecutan `docker`, `mysql` ni `mysqldump`), `:204` (no usar «Respaldar BD» ni «Restaurar» en la réplica), `:206` (el equipo no tiene el cliente de MySQL y no se instala); `pruebas.md:177` (la suite no ejecuta `mysql` ni `mysqldump`).
- **Línea base de la suite:** 875 `OK` (2 omitidas) [documento: cierre local de la 06-04, registro]. **Verificado con `git`** (solo lectura, 2026-12-07): `git diff --stat 0a33eea HEAD -- pedidos PedidosApp requirements.txt compose.yaml scripts` no muestra cambios, es decir, desde el último commit de código de la 06-04 (`0a33eea`) no cambió ningún archivo de código, de dependencias, del compose ni de `scripts/`; así que el número de pruebas debería seguir igual. **La línea base se vuelve a medir en el paso 1** de todos modos. Al terminar esta redacción, `git status` muestra solo los cinco archivos de `_planificacion/` de la sección «Qué se hizo».
- **Última refrescada de la réplica:** 2026-12-03 12:24:22 [documento: `replica-local.md:240`].
- **AUD-02-014 y AUD-02-015, y la 07-02** (a pedido): ver «AUD-02-014 y AUD-02-015» abajo.
- **Documentos leídos para esta redacción:** `definicion-epica-06.md` (entera), `registro-pendientes.md` (cabecera, filas 06-01 a 06-05, secciones 3 y 4 en lo pertinente y el final del historial), `auditoria-tecnica.md` (AUD-02-014, 015 y 020 con todas sus notas, y las notas de la 06-03 y la 06-04), `iteracion-04-05` (D4 y la contradicción de AUD-02-020), `iteracion-02-01` (tarea 2, opciones A y B; el término «opción C» solo aparece en `replica-local.md:188` y en `registro`), `decisiones.md` (RDA-007, RDA-014 con su tabla y RDA-021), `replica-local.md` (entera), `pruebas.md` (secciones 1 a 4, 7, 9 y 11), `paridad_replica.py` (entero), `test_entorno.py`, `compose.yaml`, `settings.py` (la parte de la base), `_planificacion/README.md` (convenciones, ciclo y plantillas) y, como modelo de formato, `iteracion-06-04` (encabezado y secciones) y `bitacora-06-04-redaccion`.

## Qué no pude ver ni verificar

- **Producción.** El `sql_mode` actual de producción no lo medí ni nadie lo midió después del 2026-10-20 [documento]. La iteración no lo vuelve a medir. La versión de MySQL de producción y el resto de la línea base son del 2026-10-20.
- **El comportamiento de MySQL y de Django bajo modo estricto.** Lo que digo del servidor (el modo es global o de sesión, `SET GLOBAL` solo afecta a conexiones nuevas y no sobrevive a un reinicio, `init_command` se aplica a cada conexión de Django, qué banderas trae el modo por defecto de MySQL 8.0, si los formularios impiden que un valor largo llegue a la base) es **[general]**: no lo ensayé aquí. El primer paso de la ejecución comprueba que el modo quedó activo con tres señales antes de medir nada.
- **Si el módulo de ajustes externo de D1 = A funciona** con `manage.py test`, con `paridad_replica.py` y con el `runserver` de Playwright (el hook de `.claude/` podría objetar un `runserver` con `--settings`). Nunca se usó un mecanismo así en el proyecto. No leí `.claude/hooks/`.
- **Si un volcado de `mysqldump` fija su propio `sql_mode` al cargarse** (en cuyo caso restaurar bajo modo estricto no mediría nada): solo lo puede mirar el desarrollador; el agente no lee volcados.
- **El contenido de `plan-de-trabajo.md`, `producto.md`, `bitacora-02-01.md` y `bitacora-00-03.md`**: no los leí enteros. Lo que cito de ellos viene de la auditoría, la definición de la épica y el registro.
- **Cuánto tarda la suite** (no consta una cifra en los documentos que leí) y si la réplica del desarrollador está hoy encendida o en qué estado de migraciones: el estado documentado es el del 2026-12-03 (20 tablas, `0012_folio_unico`), y la 06-04 no agregó migraciones [documento].
- **Qué alternativas descartó el desarrollador** al decidir el alcance del 2026-12-03: no las conozco.

## Decisiones abiertas (`PENDIENTE_DESARROLLADOR`)

Detalle completo, con opciones, ventajas y riesgos, en la [iteración](../../10_epicas/epica-06-mantencion-respaldos/iteracion-06-05-modo-estricto-de-sql-mode.md) y en el registro (sección 3). **Las recomendaciones no están decididas.**

| # | Decisión | Opciones | Recomendada |
| :- | :------- | :------- | :---------- |
| D1 | Cómo se activa el modo | A conexión con módulo de ajustes fuera del repo · B `SET GLOBAL` · C editar `compose.yaml` · D contenedor aparte | **A**: no cambia el servidor, `compose.yaml` ni `settings.py`; no hay nada que revertir; la puede correr el agente. **B** solo si se quiere ensayar una restauración. Editar `settings.py` no se propone |
| D2 | Qué entra además de la suite | A solo suite · B suite + flujos contra la base inventada (`manzagrafica_e2e`) · C suite + flujos con datos reales de la réplica | **B**: mide formularios y vistas reales sin datos personales ni respaldo. **C es lo que pedía el enunciado original**; se la deja al desarrollador con sus costos (respaldo antes, refresco después) |
| D3 | Dependencias formales | A solo la 06-04 · B + réplica refrescada · C esperar a la 07-02 | **A**; el refresco, como paso opcional |
| D4 | Qué se hace con lo que falle | A solo anotar · B anotar y proponer · C abrir hallazgos | **B** |

## Cosas que no coinciden con el encargo (dichas, no resueltas)

1. **El flujo «respaldo» no se puede medir tal como lo pedías.** No hay `mysqldump` en el PC y `replica-local.md:204` prohíbe «Respaldar BD» en la réplica. La iteración lo declara «no medible en local, por qué» y lo único sensible al modo sería **cargar** un volcado (D2 = C con D1 = B). **Te lo pregunto en D2.**
2. **Recomiendo D2 = B (base inventada) y no C (réplica con datos reales)**, aunque el encargo hablaba de «correr la suite y los flujos principales» en la réplica y de «respaldo de la réplica». La razón: mide lo mismo (el modo es del servidor, y es el mismo contenedor) sin poner datos personales en juego. **Si prefieres C, los pasos 2 y 7 ya están escritos para eso.** No cambié el alcance: lo dejé como decisión.
3. **«Base aparte» no aísla el modo.** Lo planteabas como una de las vías de D1; `sql_mode` es del servidor o de la conexión, no de una base [general, no verificado aquí]. Una base aparte protege los datos, no aísla el modo. Lo escribí así en D1 (opción D = contenedor aparte).
4. **No pedí consulta para editar `settings.py`**, porque no lo propongo: el interruptor viajaría a producción en el próximo despliegue aunque quedara inerte, y esta iteración existe para que producción no cambie. Está dicho en D1, con la salvedad de que, si lo quieres igual, es consulta previa (`AGENTS.md`, sección 6).
5. **Agregué un criterio de aceptación sobre `docs/operacion/pruebas.md:42`**, que todavía dice «cuando 04-05 evalúe el modo estricto». No lo edité ahora (pediste solo los documentos de planificación); queda para la ejecución, y propuesto como (c) en la sección 4 del registro.

## AUD-02-014 y AUD-02-015: qué verifiqué

Notas fechadas en `auditoria-tecnica.md` (sección «Notas del 2026-12-07 · redacción de la 06-05»), sin reescribir los hallazgos.

- **Por qué decían «06-05»:** las columnas de acción de AUD-02-014 («corregir en 03-03 o 06-05») y de AUD-02-015 («Iteración 06-05») son anteriores a la RDA-014 (2026-10-27), que renumeró la antigua 06-05 como **07-02** [documento: `decisiones.md:216`]. La 06-05 de hoy es otra iteración. Ninguno de los dos hallazgos tenía nota que lo dijera.
- **AUD-02-015 sí consta en la 07-02, pero solo en la definición de la épica:** `definicion-epica-07.md` (alcance 2, línea 19) incluye en la 07-02 convertir las cantidades con `Decimal`; la 05-02 (2026-12-01, D3 = C) lo dejó explícitamente allí al sacar AUD-02-025 (`auditoria-tecnica.md`, fila de AUD-02-025; `bitacora-05-02.md:15`) [documento]. **No existe archivo de iteración de la 07-02** (el registro la tiene `Pendiente`, sin redactar) y el código **sigue con `float(...)`** (`views.py:251`, `:352`, `:923`, `:976`). Dicho con precisión: «cubierto en un documento de épica, no en una iteración ejecutable».
- **AUD-02-014 no tiene un destino único:** `definicion-epica-07.md:19` lo menciona en la 07-02 «según la respuesta del cliente»; el registro (sección 3, filas sobre AUD-02-014) lo manda a una iteración de cotizaciones de la Épica 14, con una RDA previa porque cambia una regla del negocio, y el cliente respondió el 2026-11-18 que el valor de venta queda neto con el IVA aparte, con la cobranza del IVA aún abierta [documento]. **Queda `PENDIENTE_DESARROLLADOR`** (fila nueva en la sección 3 del registro). No lo decidí.
- **Qué no revisé:** si la 03-03 dejó otra nota en el código sobre estas dos referencias (la nota del 2026-11-04 de AUD-02-014 ya dice que la 03-03 no lo tocó) y `plan-de-trabajo.md`.

## Qué falta (lo hace el desarrollador)

- Decidir D1 a D4 (al menos D1 a D3 antes de ejecutar).
- Revisar y hacer el commit (abajo). **No hay etiqueta, despliegue ni respaldo previo:** no cambia producción.
- Cuando se ejecute: la bitácora `bitacora-06-05.md` y el cierre de la Épica 06 con sus salvedades (primera mantención automática del 2026-12-15, recalibrar la base fija).

## Commit sugerido

`Épica 6 - Iteración 06-05: redacta la medición del modo estricto de sql_mode en la réplica (AUD-02-020) y anota AUD-02-014 y AUD-02-015 en la auditoría; solo documentos.`

(169 caracteres, medidos; el máximo es 200.)
