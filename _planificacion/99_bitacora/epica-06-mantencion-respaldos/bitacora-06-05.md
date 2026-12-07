# Bitácora 06-05 · Modo estricto de `sql_mode` (medición en la réplica)

- **Fecha:** 2026-12-07
- **Agente:** Claude Code (Opus 5.5)
- **Estado final:** **Terminada (2026-12-07, por instrucción expresa del desarrollador; sin despliegue ni etiqueta).** ~~En revisión.~~ Pasos 0 a 7 hechos; reversión comprobada (el contenedor volvió a `NO_ENGINE_SUBSTITUTION` y `compose.yaml` no tiene cambios).
- **Origen de los datos:** **[verificado]** = salida de un comando o de Playwright que corrió el agente; **[dicho]** = salida de consola que pegó el desarrollador (el agente no ejecuta `docker` ni `mysql`); **[documento]** = leído en el repositorio.

## Resumen

Se tomó la línea base en paridad y se activó el modo estricto (`STRICT_TRANS_TABLES,NO_ENGINE_SUBSTITUTION`) editando `compose.yaml`. Se comprobó con tres señales y se corrió la suite dos veces y diez flujos medibles en la base inventada (el respaldo, no medible). **Resultado: en modo estricto solo falla el sensor esperado (`test_modo_sql_igual_a_produccion`), en las dos corridas, y ningún flujo falla.** Los valores fuera de límite los detienen el navegador (`maxlength`) o los formularios de Django antes de llegar a MySQL. **No hay fallos de clase A ni de clase B**: no hay nada que proponer en el registro (D4 = B). Después se revirtió y se comprobó la paridad: suite otra vez en 875 `OK` (2 omitidas). **Producción no cambió.** AUD-02-020 sigue `Abierto`: decidir qué hacer con producción es otra decisión.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `99_bitacora/epica-06-mantencion-respaldos/bitacora-06-05.md` | Nueva (esta) |
| `compose.yaml` | Modificado por el desarrollador de forma temporal (línea 23) y **revertido** con `git checkout -- compose.yaml`; sin cambios al cierre y **no se commitea** |
| `10_epicas/epica-06-mantencion-respaldos/iteracion-06-05-modo-estricto-de-sql-mode.md` | Estado `En revisión`; `check` corregido a `check --database default` en los pasos 1, 3e y 7c, en «Fallos esperados» y en los criterios |
| `10_epicas/epica-06-mantencion-respaldos/definicion-epica-06.md` | Estado, tabla de iteraciones, criterio de término y nota del resultado |
| `00_producto/registro-pendientes.md` | Cabecera, entrada del 2026-12-07, fila de la 06-05, fila de `mysql.W002` e historial |
| `00_producto/auditoria-tecnica.md` | Nota de AUD-02-020 con el resultado (**sigue `Abierto`**) |
| `docs/operacion/pruebas.md` | Sección 4: texto viejo «cuando 04-05 evalúe» reemplazado por el resultado de la 06-05 y la señal `check --database default` |

## Verificación

### Paso 0 y precondiciones

- [verificado] `git diff --stat -- compose.yaml` sin salida y `git status --short` limpio antes de la edición; `curl` al 8000 y al 8001: `000`.
- [dicho] `SHOW DATABASES LIKE 'manzagrafica_e2e'` devuelve la base: **existe**.
- [dicho] Paso 0 g), modo global **antes** del cambio: `@@global.sql_mode` = `NO_ENGINE_SUBSTITUTION`, `@@session.sql_mode` = `NO_ENGINE_SUBSTITUTION`.
- [verificado] El MCP de Playwright estuvo disponible (lo usó el agente).

### Paso 1 · Línea base en modo de paridad [verificado]

| Medición | Resultado |
| :------- | :-------- |
| `python manage.py test pedidos --noinput` | **875 pruebas, `OK (skipped=2)`**, 810,0 s; `mysql.W002` aparece 1 vez |
| `python manage.py check` | «no issues»: **no muestra `mysql.W002`** |
| `python manage.py check --database default` | `mysql.W002`, 1 advertencia |
| `paridad_replica.py` (`DB_NAME=manzagrafica_replica`) | Código **0**, «PARIDAD con diferencias aceptadas», 20 tablas; 0 no aceptadas, 1 aceptada (Python) |
| `@@session.sql_mode` (fila del guion) | `NO_ENGINE_SUBSTITUTION` |

`pip freeze` y `requirements.txt`: 22 y 22, sin diferencias (la tabla de paridad registraba 21 y 21).

### Paso 2 · Respaldo de la réplica

Omitido (D2 = B): no hay datos reales en juego.

### Paso 3 · Activación y tres señales

- [dicho] El desarrollador cambió la línea 23 de `compose.yaml` a `--sql-mode=STRICT_TRANS_TABLES,NO_ENGINE_SUBSTITUTION`. Un primer `docker compose up -d` respondió «Running» antes de la edición y un segundo `docker compose up -d` dijo «Started» (2,3 s). El registro muestra `ready for connections` (MySQL 8.0.46) y un aviso del servidor: `'NO_ZERO_DATE', 'NO_ZERO_IN_DATE' and 'ERROR_FOR_DIVISION_BY_ZERO' sql modes should be used with strict mode` (MY-010915; es un aviso general de MySQL, no un error).
- [dicho] `SELECT @@global.sql_mode, @@session.sql_mode;` → **`STRICT_TRANS_TABLES,NO_ENGINE_SUBSTITUTION`** en las dos columnas.
- [verificado] **Las tres señales se cumplen:**
  1. `paridad_replica.py`: fila `sql_mode  NO_ENGINE_SUBSTITUTION  STRICT_TRANS_TABLES,NO_ENGINE_SUBSTITUTION  No`.
  2. `check --database default`: «no issues»: **`mysql.W002` desapareció**.
  3. `paridad_replica.py`: «Diferencias no aceptadas: 1», «HAY DIFERENCIAS NO ACEPTADAS», código **1**.

### Paso 4 · Suite en modo estricto [verificado]

| Corrida | Resultado | Tiempo | Fallos |
| :------ | :-------- | :----- | :----- |
| 1 | 875 pruebas, `FAILED (failures=1, skipped=2)` | 944,4 s | `test_modo_sql_igual_a_produccion` |
| 2 | 875 pruebas, `FAILED (failures=1, skipped=2)` | 815,2 s | `test_modo_sql_igual_a_produccion` |

- El fallo es el mismo en las dos: `AssertionError: 'STRICT_TRANS_TABLES,NO_ENGINE_SUBSTITUTION' != 'NO_ENGINE_SUBSTITUTION'`. Es el **sensor** de «Fallos esperados» (fila 1).
- `mysql.W002` no aparece en ninguna de las dos (0 veces; en la línea base, 1).
- **Ningún otro fallo ni error.** Las salidas completas quedaron fuera del repositorio, en la carpeta temporal del agente.

### Paso 5 · Flujos con Playwright [verificado]

Servidor `DATABASE_URL= DB_NAME=manzagrafica_e2e python manage.py runserver 127.0.0.1:8001`, levantado **después** del paso 3. Entrada con `?next=/clientes/nuevo/`, escribiendo `E2E_USUARIO` y `E2E_CLAVE`; **no se abrió el panel (`/`)**. Ventana de 1280 × 800 (a la medida inicial, más angosta, el menú lateral tapaba el botón de guardar). Solo datos inventados. El servidor se detuvo al terminar y `curl` al 8001 respondió `000`.

| Flujo | Resultado | Detalle (sin datos de clientes) |
| :---- | :-------- | :------------------------------ |
| Crear cliente (formulario completo) | **pasa** | Nombre de 101 caracteres: el navegador lo recorta a 100 (`maxlength`); se guarda con 100 |
| Creación rápida de cliente (`api/cliente/nuevo/`) | **pasa** | Sin `maxlength`: 101 caracteres llegan al servidor y el formulario de Django responde «menos de 100 caracteres (tiene 101)»; con 100, se guarda |
| Creación rápida de producto (`api/producto/nuevo/`) | **pasa** | 201 caracteres: rechazado por el formulario («tiene 201»); 200: se guarda |
| Crear pedido con ítem y abono | **pasa** | Resumen de 151: el navegador lo recorta a 150 y se guarda; cantidad 1,125 en producto «unitario»: la interfaz la rechaza («Cantidad Inválida»); con 2 unidades y abono, se crea |
| Editar pedido | **pasa** | Monto sobre el tope (`PositiveIntegerField`): el formulario marca «Valor Total» inválido y no guarda; edición normal del resumen: guarda |
| Cambiar estado (iniciar y terminar) | **pasa** | — |
| Duplicar (reabrir) pedido | **pasa** | Crea un pedido nuevo con fecha de entrega |
| Ingresar y editar un pago | **pasa** | — |
| Crear cotización y convertirla en pedido con abono | **pasa** | Resumen de 101: el navegador lo recorta a 100; cantidad 1,125 en producto por metro: se guarda como **1,13** sin error; abono mayor que el total: el servidor lo rechaza con mensaje; abono válido: crea el pedido |
| Registro de eventos | **pasa** | El `resumen` se recorta en el código (`pedidos/eventos.py:41`); la salida del servidor no tiene ningún «No se pudo escribir el evento» |
| Respaldo | **no medible en local** | Sin `mysqldump` en el PC y `replica-local.md:204` lo prohíbe en la réplica (D2 = B) |

### Tabla de medición (paso 6)

| # | Dónde (prueba o flujo) | Mensaje, primera línea (sin datos) | Valor que no cabe y su límite | Clase | ¿Llega por la interfaz? | Evidencia |
| :- | :--------------------- | :--------------------------------- | :---------------------------- | :---- | :---------------------- | :-------- |
| 1 | `test_entorno.test_modo_sql_igual_a_produccion` | `AssertionError: 'STRICT_TRANS_TABLES,NO_ENGINE_SUBSTITUTION' != 'NO_ENGINE_SUBSTITUTION'` | No aplica (compara el modo) | **C** (sensor de entorno, esperado) | No aplica | Corridas 1 y 2 |
| 2 | `paridad_replica.py` | «HAY DIFERENCIAS NO ACEPTADAS», código 1 | No aplica | **C** (esperado) | No aplica | Paso 3 |

**Clase A: ninguno. Clase B: ninguno.** Por D4 = B no hay propuestas que agregar a la sección 4 del registro.

**Observaciones que no son fallos del modo (se anotan, no se clasifican como A):**

- **Cantidad con tres decimales en la cotización:** 1,125 se guarda como 1,13 sin aviso al usuario. El redondeo ocurre **antes** de MySQL (Django ajusta el valor a 2 decimales al prepararlo), así que el modo estricto no lo cambia: pasa igual en producción [inferido de la ausencia de error en estricto]. Toca AUD-02-015 (cantidades con `float`, 07-02).
- **`ReferenceError: $ is not defined`** en la consola de las pantallas de pago, y un aviso del navegador por el campo `detalles` obligatorio y oculto por el editor al crear una cotización: son JavaScript de la interfaz, sin relación con el modo SQL.
- **El formulario rápido de cliente no tiene `maxlength`** y el completo sí: el resultado es el mismo (lo detiene Django), pero el usuario recibe el error recién al guardar.

### Reversión (paso 7)

- [dicho] `git checkout -- compose.yaml`; `docker compose up -d` («Started», 1,8 s); registro con `ready for connections` y **sin** el aviso MY-010915 del modo estricto.
- [dicho] `SELECT @@global.sql_mode, @@session.sql_mode;` → **`NO_ENGINE_SUBSTITUTION`** en las dos columnas, igual que el paso 0 g).
- [dicho] `git status`: solo `bitacora-06-05.md` sin seguimiento; **`compose.yaml` no aparece**.
- [verificado] `git status --short` y `git diff --stat -- compose.yaml`: sin `compose.yaml`.
- [verificado] `check --database default`: **vuelve `mysql.W002`** (1 advertencia).
- [verificado] `paridad_replica.py`: `sql_mode` coincide, 0 no aceptadas, 1 aceptada, «PARIDAD con diferencias aceptadas», código **0**.
- [verificado] Suite: **875 pruebas, `OK (skipped=2)`**, 844,1 s; `mysql.W002` 1 vez. **Igual que la línea base.**
- [verificado] Ningún servidor de desarrollo encendido (el 8001 se detuvo en el paso 5, `000`). El `docker compose stop` final lo decide el desarrollador (`replica-local.md:217`).

## Migraciones

- Ninguna.

## Criterios de aceptación

- [x] D1 a D4 decididas el 2026-12-07 ([bitácora de decisiones](bitacora-06-05-decisiones.md)): D1 = C, D2 = B, D3 = A, D4 = B.
- [x] Paso 0: contenedor encendido, `compose.yaml` limpio, `manzagrafica_e2e` existe [dicho], Playwright disponible, modo global de partida pegado [dicho].
- [x] Línea base: 875 `OK` (2 omitidas), `mysql.W002` con `check --database default`, `paridad_replica.py` código 0, modo `NO_ENGINE_SUBSTITUTION` global [dicho] y de sesión [verificado].
- [x] Modo estricto activo: `SELECT` del desarrollador [dicho] y tres señales [verificado], antes de medir.
- [x] Suite en estricto, dos corridas: 875 pruebas, 1 fallo esperado en cada una, ningún otro.
- [x] Flujos (D2 = B): resultado por flujo; «respaldo» declarado «no medible en local».
- [x] Reversión comprobada (paso 7): modo `NO_ENGINE_SUBSTITUTION` [dicho], `git status` sin `compose.yaml` [dicho y verificado], `mysql.W002` de vuelta, `paridad_replica.py` código 0 y suite en 875 `OK` (2 omitidas) [verificado].
- [ ] `compose.yaml` sin commitear; commit armado por archivo (lo hace el desarrollador; la lista va abajo).
- [x] Sin escrituras del agente en la réplica ni en `manzagrafica_local`: los flujos solo tocaron `manzagrafica_e2e`; el guion de paridad es de solo lectura.
- [x] Sin datos personales: solo conteos, nombres de prueba, límites y mensajes cortos; los datos de los flujos son inventados.
- [x] Clase A propuestos en el registro: no hay ninguno.
- [x] Registro, definición de la épica, nota de AUD-02-020 (sigue `Abierto`) y `pruebas.md:42` al día (paso 7f).
- [ ] Producción no cambió: sin etiqueta ni despliegue (el desarrollador lo confirma al hacer el commit).
- [x] La Épica 06, lista para cerrar con sus salvedades: **cerrada el 2026-12-07** por decisión del desarrollador ([bitácora de cierre](bitacora-06-cierre-epica.md)).

## Decisiones tomadas

- D1 = C, D2 = B, D3 = A y D4 = B (desarrollador, 2026-12-07).

## Pendientes y riesgos

- **Corrección del documento:** la señal es `check --database default`, no `check` (pasos 1, 3e y 7c y la fila 3 de «Fallos esperados»). Se corrige en el paso 7f.
- ~~El modo estricto sigue activo en todo el contenedor hasta que el desarrollador revierta.~~ Revertido y comprobado.
- **AUD-02-020 sigue `Abierto`.** La medición dice que, con el código de hoy, activar `STRICT_TRANS_TABLES` no rompería la suite ni los flujos medidos. **No audita los datos que producción ya guardó** (propuesta (a) del registro, pendiente aparte) ni el respaldo y la restauración (no medibles en local). Qué hacer con producción es otra decisión.
- La redondeada silenciosa de 1,125 a 1,13 en la cotización: ver AUD-02-015 (07-02).
- Los pedidos, la cotización, los clientes y los productos de prueba quedan en `manzagrafica_e2e` (base inventada).

## Commit sugerido

`Épica 6 - Iteración 06-05: mide el modo estricto de sql_mode en local (solo falla el sensor esperado, sin fallos de clase A ni B) y vuelve a la paridad; solo documentos.`

(169 caracteres, medidos; el máximo es 200.) Commit armado **por archivo**, sin `compose.yaml`.
