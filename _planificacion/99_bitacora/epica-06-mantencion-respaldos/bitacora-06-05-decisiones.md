# Bitácora · 06-05 Decisiones D1 a D4 (2026-12-07)

- **Fecha:** 2026-12-07 (hora de Chile)
- **Agente:** Claude Code (Sonnet 5.5)
- **Estado final:** la 06-05 queda **`Pendiente, decisiones cerradas`**. **Sin ejecutar.**
- **Alcance:** solo documentos `.md`. Sin código, pruebas, migraciones, commit, push ni etiqueta. **No ejecuté nada**: ni `manage.py`, ni `docker`, ni `mysql`, ni `git` con escritura; no abrí `backups/` ni `.env` y no accedí a producción. **No edité `compose.yaml`, `settings.py` ni `AGENTS.md`**, ni los demás documentos protegidos.
- **Precondición:** `git log` muestra `fb77296` («Épica 6 - Iteración 06-05: redacta la medición del modo estricto…») y `git status` limpio al empezar la conversación [código: git, instantánea del inicio].
- **Origen de los datos:** [documento] (leído hoy: eso es lo «verificado en documentos»), [código], [dicho] (lo dijo el desarrollador en el chat; no hay otro registro de esa conversación) e [inferido]. Todo lo decidido es **[dicho]**, el 2026-12-07, **elegido en una ventana emergente**; el desarrollador **no dio motivos**.

## Lo decidido

| # | Decisión | Elegida | ¿Era la recomendada? |
| :- | :------- | :------ | :------------------- |
| D1 | Cómo se activa el modo estricto | **C** · el desarrollador edita `compose.yaml` (línea `--sql-mode=`) y recrea el contenedor | **No.** La recomendada era A (por conexión, módulo de ajustes fuera del repo) |
| D2 | Qué entra además de la suite | **B** · suite + flujos con Playwright en `http://127.0.0.1:8001`, base `manzagrafica_e2e`, datos ficticios. El flujo «respaldo» se declara «no medible en local» | Sí |
| D3 | Dependencias formales | **A** · solo la 06-04 `Terminada` (2026-12-06) | Sí |
| D4 | Qué se hace con lo que falle | **B** · todo a la bitácora y proponer en el registro, sección 4; el desarrollador decide si se abre un hallazgo | Sí |

## D1 = C: lo que implica

- **Lo dicho:** afecta a **todas las bases del contenedor**, incluida `manzagrafica_local`. Es consulta previa de `AGENTS.md`, sección 6 («el archivo compose del contenedor»); **el desarrollador la acepta con esta decisión**. **La edición la hace él, no el agente**, y es **temporal**.
- **Por qué se aparta de la recomendada:** **no lo dijo**. No le atribuyo un motivo. Lo que sí consta en un documento son las ventajas que la tabla de la redacción ya anotaba para C («el estado queda escrito y visible») y que C evita la duda del hook de Playwright con `--settings` (anotada como «no verificado»). Son ventajas de la opción, **no** su razón. La iteración lo dice así; si el desarrollador quiere dejar su motivo, lo agrega.
- **Riesgos que acepta** (detallados en la iteración, D1 y «Riesgos»): alcance global (la base local, la réplica y todo proceso que se conecte durante la medición); `compose.yaml` aparece modificado en `git status` y **no debe commitearse** (nada de `git add .` ni `git commit -a`); si se olvida revertir, todo mide distinto a producción sin avisar; `git checkout -- compose.yaml` descarta cualquier cambio sin commitear de ese archivo; recrear el contenedor corta las conexiones; el agente no puede ejecutar nada de esto y queda esperando a la persona.
- **Efecto en los pasos:** el servidor de pruebas arranca con el comando de `AGENTS.md`, sección 5, **tal cual, sin `--settings`**. Se quitó todo lo que dependía de un módulo de ajustes externo, de `PYTHONPATH` y de la duda del hook.

## Lo cambiado

| Archivo | Cambio |
| :------ | :----- |
| `10_epicas/epica-06-mantencion-respaldos/iteracion-06-05-modo-estricto-de-sql-mode.md` | Reescrita: estado `Pendiente, decisiones cerradas`; D1 a D4 «Decididas (2026-12-07, dicha por el desarrollador)» con la opción elegida y la recomendación de D1 **tachada, no borrada**; en D1, por qué se aparta y qué riesgos acepta; «Quién hace qué» y **pasos 0 a 7 reescritos** (el desarrollador edita el compose, recrea el contenedor y comprueba `SELECT @@sql_mode`; el agente corre suite, `check`, `paridad_replica.py` y Playwright **solo cuando él confirma que el modo está activo**); **paso 7 final obligatorio de reversión**; criterios de aceptación y riesgos nuevos (no commitear `compose.yaml`, no usar `git add .`, commit por archivo); «Cómo se sabe que producción no cambió» y avisos 6 a 8 ajustados |
| `10_epicas/epica-06-mantencion-respaldos/definicion-epica-06.md` | Estado, «última revisión», alcance 5, fila de la 06-05 en la tabla, «Para la redacción de 06-05», criterio de término y nota del 2026-12-07 puestos al día; las frases viejas, tachadas |
| `00_producto/registro-pendientes.md` | Filas D1 a D4 de la sección 3 marcadas como resueltas (título tachado, texto anterior conservado); fila de la 06-05 en la sección 1; cabecera y entrada del 2026-12-07; sección 4: (a) queda **pendiente aparte**, (d) con D4 = B; historial. **Conserva sus fines de línea CRLF** |
| `99_bitacora/epica-06-mantencion-respaldos/bitacora-06-05-decisiones.md` | Nueva (esta) |

## Verificado en documentos y dicho

**Verificado en documentos (leídos hoy):**

- `compose.yaml:23` dice `--sql-mode=NO_ENGINE_SUBSTITUTION`; su encabezado prohíbe `docker compose down -v` y `docker volume rm mysql_data`; el volumen `mysql_data` es **externo** [código].
- El comando para recrear el contenedor es el de `replica-local.md`, sección 3, paso 4 (`docker compose up -d`, y `docker compose logs -f db` hasta `ready for connections`); la comprobación de `@@sql_mode` sigue el patrón de `replica-local.md:109`; `docker compose stop` al terminar, `replica-local.md:217`.
- El flujo «respaldo» no se mide: no hay `mysqldump` en el PC (`replica-local.md:206`) y «Respaldar BD» y «Restaurar» están prohibidos en la réplica (`replica-local.md:204`).
- El servidor de pruebas, el hook y la entrada con `?next=` (nunca el panel): `pruebas.md`, secciones 11.5 y 11.9; `AGENTS.md`, sección 5.
- `AGENTS.md`, sección 6: editar el archivo compose es consulta previa; el agente no ejecuta `docker`, `mysql` ni `dbshell`.

**Dicho (y por eso no verificable):** D1 a D4, que la edición del compose la hace el desarrollador y es temporal, que afecta a `manzagrafica_local`, que el flujo «respaldo» se declara «no medible en local», que el servidor arranca sin `--settings`, y el paso de reversión con sus cinco comprobaciones.

## La base `manzagrafica_e2e`

- **Cómo se crea (documentado):** una sola vez, con `pruebas.md`, sección 11.3: crear la base (`CREATE DATABASE manzagrafica_e2e CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci`), aplicar las migraciones con `DATABASE_URL= DB_NAME=manzagrafica_e2e python manage.py migrate` (Git Bash), crear el usuario común `prueba_e2e`, cargar datos inventados a mano y dejar las credenciales en `../playwright-e2e/credenciales.txt` (el agente no las lee) [documento].
- **Si existe hoy: no consta.** Las iteraciones 14-05 y 14-06 la usaron y dejaron en ella un cliente, dos productos y pedidos ficticios (`bitacora-14-05-implementacion.md`, `bitacora-14-06.md`), pero nadie comprobó que siga ahí y el agente no ejecuta `docker`. `replica-local.md:27` no la lista porque es anterior a la RDA-025.
- **Qué quedó escrito:** el **paso 0 d)** de la iteración la deja como paso previo del desarrollador: comprobar con `SHOW DATABASES LIKE 'manzagrafica_e2e'` (patrón de `replica-local.md`, sección 4) y, si no aparece, crearla con 11.3. Después el agente verifica que esté migrada (`showmigrations`, lectura); aplicar una migración faltante es consulta previa y la hace él.

## Ajustes míos que conviene mirar

1. **El diff de `compose.yaml` cambió de significado.** La redacción decía que `compose.yaml` en el diff era señal de error; con D1 = C es esperado **durante** la medición y es error **solo al final**. Lo reescribí en «Cómo se sabe que producción no cambió» y en el aviso 6.
2. **Reversión como último paso.** La pusiste «al final»; hice que sea el **paso 7, el último**, y que el cierre documental (registro, definición, nota de AUD-02-020, estado `En revisión`, commit sugerido) ocurra **dentro** de él, después de comprobar la reversión. La bitácora de la medición se escribe en el paso 6 y su sección «Reversión» queda por completar. El paso 6 termina con un aviso explícito: «el modo sigue activo; pasa al paso 7».
3. **Recomendación de orden del commit (no es decisión):** haz primero el commit de estos documentos y **después** edita `compose.yaml`, para que durante la medición ese sea el único archivo modificado. El paso 0 c) exige `git diff --stat -- compose.yaml` sin salida antes de editar.
4. **`paridad_replica.py` sigue apuntando a la réplica** (`DB_NAME=manzagrafica_replica`), como en la redacción y en `replica-local.md`, sección 7: es de solo lectura y no muestra filas. Con D2 = B no hay otro acceso del agente a la réplica. Si prefieres que ni siquiera lea, se puede apuntar a `manzagrafica_e2e` (el modo SQL es del servidor), pero no verifiqué que el guion se comporte igual con esa base.
5. **Cifrado de D: y respaldo de la réplica no aplican** (D2 = B: no se restaura ni se escribe en datos reales). El refresco de la réplica (D3 = B) tampoco.
6. **«Recrear» el contenedor con `docker compose up -d` es [general]**: Compose lo recrea si cambia su configuración, pero no lo verifiqué en este repositorio. El `SELECT @@global.sql_mode` del paso 3 c) lo confirma; si el valor no cambia, no se sigue.
7. **La propuesta de auditar los datos que producción ya guardó** (sección 4 del registro, (a)) queda **pendiente aparte**: no la cubre la 06-05 ni la resuelve ninguna de D1 a D4.

## Qué no pude ver ni verificar

- Que `manzagrafica_e2e` exista y esté migrada hoy; que el MCP de Playwright esté conectado; que `docker compose up -d` recree el contenedor al cambiar el comando; el motivo de D1 = C.
- Que el `sql_mode` actual del contenedor sea `NO_ENGINE_SUBSTITUTION` (el `compose.yaml` lo dice, pero nadie lo midió hoy).
- No leí `.claude/hooks/` ni `.mcp.json`; lo que digo del hook sale de `pruebas.md`, sección 11.5.

## Qué falta (lo hace el desarrollador)

- Revisar y hacer el commit (abajo). **No hay etiqueta, despliegue ni respaldo previo:** no cambia producción.
- Cuando indique ejecutar la 06-05: el paso 0 (contenedor, `compose.yaml` limpio, `manzagrafica_e2e`, Playwright conectado, línea base del modo global), la edición temporal del compose, la recreación del contenedor y, **al final, la reversión**.

## Commit sugerido

`Épica 6 - Iteración 06-05: registra las decisiones D1 a D4 de la medición del modo estricto (D1 = editar compose.yaml de forma temporal, con reversión final); solo documentos.`

(175 caracteres, medidos; el máximo es 200.)

**Armar el commit por archivo** (sin `git add .` ni `git commit -a`), con estos cuatro:

1. `_planificacion/10_epicas/epica-06-mantencion-respaldos/iteracion-06-05-modo-estricto-de-sql-mode.md`
2. `_planificacion/10_epicas/epica-06-mantencion-respaldos/definicion-epica-06.md`
3. `_planificacion/00_producto/registro-pendientes.md`
4. `_planificacion/99_bitacora/epica-06-mantencion-respaldos/bitacora-06-05-decisiones.md`

**`compose.yaml` no está en la lista** y hoy no tiene cambios.
