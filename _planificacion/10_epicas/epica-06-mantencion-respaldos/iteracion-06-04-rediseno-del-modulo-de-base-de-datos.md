# Iteración 06-04 · Rediseño del módulo de base de datos

- **Épica:** 06 · Mantención automatizada y respaldos
- **Estado:** **Terminada (2026-12-06, `v6.4-modulo-bd`)**, desplegada por el desarrollador (commit `21de5e8`, objeto de la etiqueta `c5fcd08`; partida `v6.3-gestion-disco`, `25bfdee`; sin migraciones, `pip` ni `collectstatic`; Reload hacia las 21:49). **Con salvedades** (ver «Resultado del día 0»): ~~la **primera mantención automática del 2026-12-15** queda pendiente sin bloquear~~ **(2026-12-15) la primera mantención automática ocurrió y se observó en producción; el tiempo de la petición del panel no se midió** ([evidencia, paso 11](evidencia-06-mantencion-respaldos/evidencia-06-04.md)); los **pasos 5 y 6** de la evidencia no se informaron; el **tiempo de una descarga no se midió**; el umbral de tiempo quedó fijado en **1,0 s** y ninguna apertura lo pasó. Los datos del día 0 son **[dicho]** por el desarrollador, salvo lo que el agente comprobó en local. Cierre: [bitacora-06-04-despliegue](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-04-despliegue.md). ~~**En revisión (cierre local hecho, 2026-12-06).** Los tres bloques están hechos y commiteados por el desarrollador (`bd278b4` B, `a4cbfa3` A, `0a33eea` C); suite **875 `OK` (2 omitidas)**; la documentación operativa y la [evidencia del día 0](evidencia-06-mantencion-respaldos/evidencia-06-04.md) están escritas. **Falta** el despliegue como `v6.4-modulo-bd` (propuesta; lo hace el desarrollador), el umbral de tiempo de la medición (día 0) y las respuestas de la evidencia; resumen en «Cierre local» y en [bitacora-06-04-cierre](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-04-cierre.md).~~ ~~**Pendiente · tandas 1, 2 y 3 hechas en local** (sin commit ni despliegue).~~ **Tanda 3, bloque C (2026-12-06):** lista de respaldos con fecha del nombre, origen y rotación, y descarga de `respaldo_` y `emergencia_` con doble guarda; `_NOMBRE_DE_RESPALDO` endurecido; 53 pruebas escritas antes (suite 822 → 875 `OK`); `respaldar_bd` de 4 a 5 consultas propias ([bitacora-06-04-tanda-3-bloque-c](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-04-tanda-3-bloque-c.md)). **Falta el cierre** (documentación operativa, evidencia, commits de los tres bloques y despliegue), el ensayo de B en la réplica, la revisión con datos reales y el umbral del día 0. **Tanda 1, bloque B (2026-12-05):** `pedidos/duplicados.py`, la orden `contar_duplicados` y 21 pruebas ([bitacora-06-04-tanda-1-bloque-b](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-04-tanda-1-bloque-b.md)). **Tanda 2, bloque A (2026-12-06):** `pedidos/base_datos.py`, la pantalla `estadisticas_bd` y la tarjeta del panel, con 50 pruebas; consultas propias de la pantalla 5 → 1, panel sin cambio ([bitacora-06-04-tanda-2-bloque-a](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-04-tanda-2-bloque-a.md)). **Faltan la tanda 3 (bloque C), el ensayo de B en la réplica, la revisión de la pantalla con datos reales, el umbral de tiempo de la medición (día 0) y el despliegue.** ~~Pendiente (redactada el 2026-12-05). Solo documentos: no se escribió código, pruebas ni migraciones, no se ejecutó nada y no se abrió `backups/`.~~ La redacción y la alineación fueron solo documentos. D1 a D7 dichas por el desarrollador el 2026-12-05 (**D5: la descarga también sirve `emergencia_`; D6: RDA-028 escrita como Aceptada; D7: ejecución en tres tandas, orden B, A, C, un commit por bloque, un solo despliegue y una sola etiqueta**). **Decisiones cerradas salvo una: el umbral de tiempo de la medición del disco dentro de la petición, que se fija el día 0** (propuesta 1,0 s, tras cinco aperturas con la pestaña Red). P1 a P16 son propuesta del agente; P11 quedó decidido por D5. Historia: [bitacora-06-04-redaccion](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-04-redaccion.md), con su sección «Alineación (2026-12-05)».
- **Subfase del plan:** ninguna. `plan-de-trabajo.md` no tiene un apartado para el rediseño del módulo; entró a la Épica 06 en la reorganización del 2026-10-27 (AUD-03-003). Texto propuesto para el plan en la bitácora de redacción.
- **Depende de:** 06-02 y 06-03 `Terminadas` (2026-12-05) [documento: registro]; 04-01 `Terminada` (`v4.1-mutaciones-post`, 2026-11-18) [documento: registro e iteración 04-01; en el código `generar_respaldo_bd` ya lleva `@require_POST`, `views.py:1301`, y la plantilla ya no recarga, `test_mutaciones_post.py:124-130`]. **No pude ver producción**, así que el estado real de la 04-01 allí es el que dicen los documentos.
- **Es dependencia de:** nada. **D4:** va **antes** de la 06-05 (la definición de la épica decía «orden `PENDIENTE_DESARROLLADOR`»: queda decidido).
- **RDA relacionadas:** RDA-007 (un despliegue, un propósito: **D1 declara aquí una excepción**, ver «Excepción a la RDA-007»), RDA-002 (los volcados traen datos personales), RDA-008 (inventario cerrado de eventos: **no cambia**), RDA-009 y RDA-026 (la «última mantención» sale de `HistorialBD`, no de los logs), RDA-027 (rotación y medición del disco), RDA-021 (día 0 y retroceso), RDA-004 (plan gratuito). **RDA-028** (excepción a la RDA-007, lectura del disco en la petición y descarga de respaldos por GET): **Aceptada el 2026-12-05** (D6; [decisiones.md](../../00_producto/decisiones.md)). RDA-027: la rotación **no cambia** (el respaldo `emergencia_` sigue fuera de los cajones y se conserva solo el último).
- **Hallazgos que trata:** **AUD-03-003** (Baja; pantalla con 6 filas, «30 registros atrás»): lo cierra el bloque A. **AUD-04-001** (Alta): entrega la **consulta de duplicados históricos** que el hallazgo pide; **no lo cierra** (siguen el indicador de carga de la 08-07 y la decisión sobre lo que se encuentre). **AUD-02-024** (Media; el respaldo de emergencia no tiene enlace de descarga): la 06-04 **agrega el enlace de descarga del `emergencia_…sql`** (D5) y **no lo cierra**: el respaldo sigue en el mismo disco que la base y la copia fuera del servidor es de la Épica 14 (nota en la auditoría, 2026-12-05). **AUD-03-002** ya lo cerró la 04-01 (no se toca). **AUD-02-019** quedó **Resuelto en 06-03** (`v6.3-gestion-disco`, 2026-12-05) en la auditoría.
- **Cambio de esquema:** **ninguno.** Sin tablas ni columnas nuevas, sin tipos de evento nuevos (RDA-008), sin migración. Si la ejecución descubriera que hace falta una, se detiene y se consulta (`AGENTS.md`, sección 11).
- **Respaldo previo al despliegue:** el de rutina del protocolo (`despliegue.md`). Ningún bloque escribe en la base ni borra archivos; el respaldo no es por riesgo de datos. Recuerda que cada respaldo nuevo empuja el cajón 1 (06-03).
- **Etiqueta:** `v6.4-modulo-bd` (~~**propuesta**; la crea el desarrollador~~ **creada y desplegada el 2026-12-06**: etiqueta anotada, objeto `c5fcd08`, sobre el commit `21de5e8` [dicho; verificado por el agente en local]). Retroceso: `v6.3-gestion-disco` (`25bfdee`) [documento: registro; despliegue.md, sección 5].
- **Archivos que tocará la ejecución (previsto) [inferido]:**
  - Nuevos: `pedidos/base_datos.py` (datos de la pantalla: último respaldo, mantención, mes a mes; nombre `PENDIENTE_DESARROLLADOR`), `pedidos/duplicados.py` y `pedidos/management/commands/contar_duplicados.py`.
  - Modificados: `pedidos/views.py` (`estadisticas_bd`, `respaldar_bd`, la tarjeta del `dashboard` y la vista nueva de descarga), `pedidos/urls.py`, `pedidos/utils.py` (endurecer `_NOMBRE_DE_RESPALDO` y agregar el patrón de descarga con `respaldo` y `emergencia`, P10; la rotación sigue sin reconocer `emergencia_`), `pedidos/templates/pedidos/estadisticas_bd.html`, `respaldar_bd.html` y, por P2, la tarjeta de `dashboard.html`.
  - Pruebas nuevas en `pedidos/tests/` (tres archivos, uno por bloque) y el ajuste de `test_acceso.py`.
  - Documentación: `docs/operacion/respaldo.md` (descarga desde la pantalla), `mantencion-diaria.md` (cómo leer la «última mantención») y `despliegue.md` (fila de la etiqueta).
  - **No toca** `models.py`, migraciones, `settings.py`, `requirements.txt`, estáticos ni `PedidosApp/`. Si hiciera falta uno de ellos, se detiene y se consulta.

## Objetivo

Que la pantalla de la base de datos **diga la verdad con datos que ya son confiables**: cuánto disco queda, cuál es de verdad el último respaldo y si la mantención está corriendo, cuánto crece la base mes a mes; que el desarrollador pueda **ver cuántos pedidos duplicados hubo en el pasado** sin tocar ninguno; y que pueda **descargar un respaldo que ya existe** sin generar otro (cada clic que genera uno empuja la rotación).

## Cómo se lee este documento

Cada dato lleva su origen: **[código]** (leído el 2026-12-05), **[documento]** (otro archivo de `_planificacion/` o `docs/`), **[consola]** (medido y pegado por el desarrollador en un documento: es lo único «medido» que hay; yo no medí nada), **[dicho]** (lo afirma el desarrollador en el chat), **[inferido]** (deducción mía, por confirmar) o **[cálculo mío]**. Lo que **propongo** y no está decidido lo digo así. Los ejemplos de «Qué se aprende» **no son código del proyecto**.

## Qué pasa hoy (evidencia)

### E1. «Último respaldo» se calcula por fecha de modificación, en tres lugares, y miente de cuatro maneras

| Lugar | Qué hace [código] |
| :---- | :---------------- |
| `dashboard`, `views.py:95-106` (tarjeta «Seguridad MySQL BD») | Toma todo `*.sql` de `backups/` (`f.endswith('.sql')`), elige `max(..., key=os.path.getmtime)` y muestra `datetime.fromtimestamp(mtime)` |
| `estadisticas_bd`, `views.py:1448-1463` | Lo mismo, y además **fija el texto «Copia de seguridad exitosa»** si existe cualquier `.sql` (`views.py:1463`) |
| `respaldar_bd`, `views.py:1275-1292` | Lista todo `*.sql` con `entry.stat().st_mtime`, ordena por esa fecha y pone en «Estado» un «Disponible» fijo (`respaldar_bd.html:113-118`) |

Frente a lo que ya decidió y desplegó la 06-03 (P1: la fecha y hora **del nombre**; P2: lo que no reconoce ni cuenta ni borra; P3: los vacíos no cuentan), las pantallas hacen lo contrario [código]:

1. **Un archivo copiado o tocado cambia su fecha de modificación** (por ejemplo, al subirlo desde la pestaña Files de PythonAnywhere): el «último respaldo» pasa a ser ese, no el más reciente [inferido por lectura; la prueba A1 lo confirma al fallar].
2. **`emergencia_…sql` cuenta como último respaldo**, aunque la marca del corte (`hay_respaldo_desde`) y la rotación ya lo ignoran [código: `mantencion.py:95-110`, `utils.py:283-314`].
3. **Un `.sql` de 0 bytes cuenta como «Copia de seguridad exitosa»**: el servidor no mira el tamaño (`views.py:1454-1463`). `generar_respaldo_mysql` borra los vacíos que él mismo crea, pero uno hecho a mano o copiado a medias no.
4. **La zona horaria depende del proceso:** `fromtimestamp` usa la del proceso. En el servidor es la de Chile [inferido: Django fija `TZ` con `TIME_ZONE = 'America/Santiago'`, `settings.py:243`]; en el PC del desarrollador es la del PC.

**No hay evidencia de que alguno de los cuatro haya ocurrido en producción** [no medido; no pude ver `backups/`]. Son defectos de diseño, no incidentes.

### E2. El crecimiento «30 registros atrás» está desfasado y rotulado como «30 días»

- `views.py:1475-1491`: `historial[count - 30]`. Con el último registro en el índice `count - 1`, el índice `count - 30` está **29 registros atrás**, no 30 [código; la cuenta es mía y la prueba A8 la fija].
- La plantilla lo rotula «Crecimiento (30 días)» (`estadisticas_bd.html:53`). Solo equivale a días si hay **una fila por día**, y no siempre la hay: un día sin visita al panel no deja fila (RDA-026), y antes de la 06-01 había 187 filas en 121 días y una cobertura del 47 % [documento: AUD-03-003]. Hoy hay 146 filas en 146 días de Chile [consola: 2026-12-05], pero ese conteo no dice si los días son consecutivos.
- Con 30 filas o menos compara contra la primera y **sigue rotulando «30 días»**; con `peso_anterior == 0` devuelve un **100 % inventado** (`views.py:1480-1483`).

### E3. El gráfico dibuja 6 filas, no meses

- `views.py:1500-1558`: `historial.order_by('-fecha_registro')[:6][::-1]`, etiquetas `%d %b`; la plantilla lo dice: «Últimos 6 registros» (`estadisticas_bd.html:88-89`). El alcance de la épica pide **crecimiento mensual**.
- El eje parte de 0 con techo `max × 1,2` (`views.py:1513`): con una base de ≈ 2,2 a 2,5 unidades y variaciones de centésimas, la línea sale casi plana [inferido; AUD-03-003 ya lo describe con datos de antes del 2026-12].
- El SVG no tiene texto alternativo ni tabla equivalente; el `preserveAspectRatio="none"` deforma los círculos (`estadisticas_bd.html:100`) [código]. `AGENTS.md`, regla 8.17, exige contraste y foco; **no medí el contraste de lo que hay**.
- **La unidad miente un poco:** `tamano_mb` se calcula dividiendo por `1024 * 1024` (`utils.py:433`), o sea **MiB**, y la pantalla lo rotula «MB» (`estadisticas_bd.html:44`). La 06-03 ya aprendió que el panel de PythonAnywhere rotula «MB» y cuenta MiB; aquí es la propia aplicación.

### E4. Textos que la 06-03 dejó viejos o que no son verdad

- **`respaldar_bd.html:131`: «Se conservan automáticamente los últimos 5 archivos.»** Es falso desde `v6.3-gestion-disco` (rotación en dos cajones: hasta ≈ 12). La búsqueda de texto que exigía el criterio de la 06-03 buscaba «solo los 5 más recientes» y no encontró esta frase [código; la búsqueda de hoy en `pedidos/` la ubica en esa línea].
- `estadisticas_bd.html:12` («Database Monitoring Dashboard») está en inglés (`AGENTS.md`, regla 7.1). `estadisticas_bd.html:26` («Servidor Online», con un punto verde que parpadea) y `:28` («MySQL 8.0») son **texto fijo**: nada comprueba que el servidor esté en línea [código].

### E5. Lo que el desarrollador necesita y la pantalla no entrega

- **El disco:** `medir_disco()` existe desde la 06-03 y nada en pantalla la consume. La orden solo corre desde una consola [código: `disco.py`, `medir_disco.py`].
- **La mantención:** no hay forma de ver desde la aplicación que corrió. La prueba que fijó la RDA-026 es la fila de `HistorialBD` del día [documento: RDA-026, actualización del 2026-12-05] y hoy solo se ve con un conteo en consola [documento: `mantencion-diaria.md`, línea 107: «El hueco entre respaldos se verá en la pantalla de la 06-04»].
- **Descargar un respaldo que ya existe:** `generar_respaldo_bd` solo genera uno **nuevo** y lo entrega (`views.py:1302-1314`). Para bajar uno existente hay que usar la pestaña Files de PythonAnywhere [documento: `respaldo.md`, sección 2, opción B]. **Caso real:** el día 0 de la 06-03 el desarrollador «quiso descargar y generó otro» (botón web, 19:09:23), y esa rotación borró el `04-12_12-21-17` [consola: evidencia-06-03, D].
- **El origen del respaldo:** `respaldar_bd` no distingue el de la mantención del manual. El dato existe: el evento `respaldo_generado` con `usuario` nulo y «Origen: mantencion_diaria» en el resumen (`mantencion.py:147-148`), o con usuario si lo hizo el botón (`views.py:1308`) [código; confirmado en producción el día 0 de la 06-03: el forzado con usuario `None`, el del botón con usuario 1, [consola]].

### E6. Duplicados: qué dato hay y qué no

- `Pedido` **no tiene** campo de fecha de creación. `fecha_solicitud = DateTimeField(default=timezone.now)` (`models.py:57`) **no está en `PedidoForm`** (`forms.py:102`: `exclude = ['fecha_solicitud', ...]`): se fija al crear por los tres caminos (`crear_pedido`, `duplicar_pedido`, `convertir_a_pedido`) y la edición no la cambia. **Solo el admin podría editarla**: `PedidoAdmin` (`admin.py:15-21`) no la declara de solo lectura [código]. El admin de pedidos tuvo 0 peticiones en la medición de la 05-00 [documento: registro]. Por eso la propongo como el instante de creación (P13).
- **El caso que originó el hallazgo:** el 2026-10-27, dos `POST /pedidos/nuevo/` con menos de 0,3 s entre ambos crearon los pedidos 916 y 917, y **el cliente borró el 917** [documento: AUD-04-001]. Un duplicado ya borrado no deja rastro en `Pedido`: **el conteo que entregue la consulta es un piso**, no la cifra del problema. El cliente dice que le pasa «2 o 3 veces» [documento: AUD-04-001].
- **Lo ya medido hacia adelante:** la 00-07 midió `segundos_repetidos=0` en 12 de 13 días después del 2026-11-04 (el 2026-11-08 salió sin registro) y la lectura anticipada de la 03-05 reportó `grupos_repetidos=0` [documento: evidencia-00-07; registro, entrada del 2026-11-18; no vi las salidas, solo lo que resumen esos documentos]. **Lo que falta** es la mirada hacia atrás: «¿hubo duplicados en días anteriores?» [documento: registro, sección 3].
- **Falsos positivos posibles, por código:** `duplicar_pedido` (14-02) crea un pedido con el **mismo cliente y los mismos ítems** que el original (`views.py:552-566`): no cae en la ventana de 60 s salvo que el usuario duplique dos veces seguidas o duplique un pedido recién creado, y en ambos casos **sí** sería un duplicado. `convertir_a_pedido` no puede duplicar: bloquea la cotización y una aceptada vuelve a su detalle (`views.py:1044-1048`).

### E7. Cómo se ve el módulo a hoy [documento: 05-00, 06-03]

- `estadisticas_bd` hace 5 consultas propias (`exists`, `last`, `count`, `historial[count-30]` o `first`, y las 6 filas) [código; **el total medido de la página no consta**: la 05-00 midió siete pantallas y esta no estaba entre ellas].
- `respaldar_bd` hace 4 `COUNT` (`views.py:1264-1269`) [código].

## Alcance

Tres bloques, **un solo despliegue** (D1). Cada bloque tiene sus pruebas y su retroceso.

### Bloque A · La pantalla «Estadísticas»

1. **Disco** (P7): la función de `pedidos/disco.py`, sin recalcular nada: uso estimado frente a 512 MiB, nivel (normal, amarillo desde 70 %, rojo desde 85 %), desglose (`backups/`, `media/` y `referencias`, base fija) y el aviso de que **el nivel solo vale en producción**.
2. **Último respaldo** (P1, P3) por la fecha del nombre, con **alerta si pasan más de 16 días**, y el corte vigente.
3. **Última mantención** (P4) desde `HistorialBD`, con los días sin fila.
4. **Filas por tabla** (P5) y **crecimiento mensual de la base** con un gráfico mes a mes (P6), en MiB.
5. La tarjeta del panel usa el mismo «último respaldo» (P2).
6. Textos en español, sin afirmaciones falsas (P14).

### Bloque B · Duplicados históricos (solo lectura)

La orden `python manage.py contar_duplicados` (P12, P13): cuenta, no borra. Se ensaya primero en la réplica y después la corre el desarrollador en producción.

### Bloque C · Lista de respaldos con descarga

La pantalla de respaldos lista cada `.sql` con fecha del nombre, tamaño, **origen** (P9), **lugar en la rotación** (P8) y, para los `respaldo_…` y los `emergencia_…`, un enlace de **descarga** (P10, D5). Corrige el pie «últimos 5 archivos».

## Excepción a la RDA-007

La RDA-007 manda «un despliegue, un propósito». **D1** (dicha por el desarrollador el 2026-12-05) junta tres bloques en un solo despliegue. Se declara aquí como excepción consciente. Lo que la hace tolerable:

- Los tres bloques son **de solo lectura** (ninguno escribe en la base ni borra un archivo) y comparten el mismo propósito: «ver y bajar lo que hay en el módulo de la base».
- Cada bloque llega en **su propio commit** (P15), de modo que un retroceso parcial es un `git revert` de ese commit más un despliegue nuevo, y no un retroceso de todo.
- El bloque más delicado, la descarga (C), es el último en escribirse y el que tiene más pruebas de borde.
- **Costo:** si algo falla en el día 0, el retroceso total (`v6.3-gestion-disco`) quita también lo que sí funciona. Es la contrapartida que D1 acepta.

La excepción quedó escrita en la **RDA-028** (Aceptada el 2026-12-05, D6). Por D7 la ejecución se hace en tres tandas (B, A, C), un commit por bloque, y un solo despliegue con una sola etiqueta.

## Decisiones (D1 a D7 dichas por el desarrollador el 2026-12-05; D8 a D10, el 2026-12-06)

No hay opciones tachadas: las dijo en el chat y yo no tengo las alternativas que descartó.

| # | Decisión | Qué deja abierto |
| :- | :------- | :--------------- |
| D1 | **Una sola iteración con tres bloques:** A) pantalla (disco, última mantención, respaldos, tablas, crecimiento); B) consulta de duplicados históricos de solo lectura; C) lista de respaldos con descarga. Un despliegue. Cada bloque con sus pruebas y su retroceso; el despliegue es uno solo (RDA-007) y **declara la excepción** | Cómo se parte en commits (P15) |
| D2 | **Duplicado = mismo cliente + mismos ítems (producto y cantidad) + creados con hasta 60 s de diferencia.** Solo cuenta; nunca borra. La evidencia lleva conteos, nunca datos de clientes. **Borrar es con confirmación del cliente, caso por caso, y queda fuera** | Qué instante usar, cómo encadenar, qué hacer con los vacíos (P13) |
| D3 | **Descarga:** solo superusuario, nombre validado contra el patrón `respaldo_dd-mm-aaaa_HH-MM-SS.sql`, sin rutas, GET que no escribe | Cómo se valida (P10). ~~Si el de emergencia entra al patrón (P11)~~ **Cerrado por D5** |
| D4 | La 06-04 va **antes** que la 06-05 | Nada |
| **D5** | **P11 = ampliar.** La descarga **también sirve `emergencia_dd-mm-aaaa_HH-MM-SS.sql`**: patrón ASCII estricto `(respaldo\|emergencia)_…` con `fullmatch`, fecha y hora reales y **las mismas dos guardas**. La segunda guarda (el nombre debe estar en el listado real) **incluye** los `emergencia_`. **La rotación no cambia:** `emergencia_` sigue fuera de los cajones y se conserva solo el último (D3 de la 06-03). Cambia la lectura literal de D3 (D3 decía solo `respaldo_…`) | Nada |
| **D6** | **La RDA-028 se escribe como Aceptada (2026-12-05):** excepción a la RDA-007 (una iteración, tres bloques, un despliegue), con retroceso por bloque; con el texto propuesto en la bitácora, ajustado a D5 y al texto de la regla 8.10 propuesto | Que el desarrollador aplique el texto de la regla 8.10 en `AGENTS.md` (no lo edito yo) |
| **D7** | **La ejecución va en tres tandas (prompts), en el orden B, A, C; un commit por bloque; un solo despliegue y una sola etiqueta.** El umbral de tiempo de la medición dentro de la petición queda **abierto hasta el día 0** (propuesta 1,0 s, tras cinco aperturas con la pestaña Red) | El valor del umbral (`PENDIENTE_DESARROLLADOR`) |
| **D8** (2026-12-06) | **`pruebas.md` 11.9 queda confirmada** como práctica oficial de revisión de las pantallas de `/base_datos/`: superusuario temporal solo en `manzagrafica_e2e`, `BASE_DIR` temporal, entrada con `next=` y nunca el panel | Nada (11.5 y 11.8 llevan una nota que remite a 11.9) |
| **D9** (2026-12-06) | **Se agrega una frase a la regla 8.5 de `AGENTS.md`** sobre las vistas que solo entregan un archivo ya existente. Dicha, **no aplicada** | Que el desarrollador la aplique (texto en [bitacora-06-04-cierre](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-04-cierre.md)) |
| **D10** (2026-12-06) | **Paso 7 del día 0:** se **reutiliza el respaldo previo del paso 1** como origen «Manual»; no se genera uno extra con el botón, para no provocar otra rotación | Depende de que ese respaldo haya salido del botón web (la evidencia dice qué hacer si no) |

## Puntos de diseño (propuesta del agente)

Ninguno cambia lo decidido salvo donde lo digo. **P11 ya está decidido (D5); ningún punto pide decisión.** Los demás se aceptan o se corrigen al confirmar la iteración.

| # | Punto | Propuesta | Por qué | ¿Decide el desarrollador? |
| :- | :---- | :-------- | :------ | :------------------------ |
| P1 | Qué es «el último respaldo» | **Una sola función** (`ultimo_respaldo`) que usa `listar_respaldos` y `momento_del_respaldo` de la 06-03: el reconocido (`respaldo_dd-mm-aaaa_HH-MM-SS.sql`) **no vacío** de mayor fecha y hora **del nombre**. `emergencia_` y los nombres no reconocidos no cuentan. La pantalla muestra esa fecha y hora, nunca la de modificación. **Se retira «Copia de seguridad exitosa»**: la aplicación no valida el contenido (eso lo hace `verificar_respaldo.py`, del protocolo); el texto dice «Último respaldo reconocido» y, si no hay, «Sin respaldos reconocidos» | Es la misma regla que ya usan la marca del corte y la rotación (P1 a P3 de la 06-03): dos respuestas distintas a «¿cuál es el último?» son peor que una. Resuelve E1 | No |
| P2 | La tarjeta del panel | `dashboard` (`views.py:95-106`) usa la misma función. Sin consultas nuevas: reemplaza un `listdir` y un `getmtime` por `listar_respaldos`. Si prefieres no tocar el panel, se quita este punto | Si solo cambia `estadisticas_bd`, la app mostraría dos «últimos respaldos» distintos. Cuesta tres líneas y una prueba. **Toca una pantalla que D1 no nombra** | No |
| P3 | La alerta de 16 días | `(hoy − fecha del nombre).days > 16`, con `hoy = timezone.localdate()`. Constante `DIAS_ALERTA_RESPALDO = 16`. Sin respaldos reconocidos: alerta también. **Además, una línea fija:** «Corte vigente: dd-mm-aaaa, con respaldo / sin respaldo (se pone al día en la próxima visita al panel)», con la misma lógica de `hay_respaldo_desde` | Pedido por el desarrollador. **Aviso de cálculo:** entre el 15 y el 1 siguiente hay 17 días en los meses de 31 días (enero, marzo, mayo, julio, agosto, octubre y diciembre) [cálculo mío], así que la **mañana del día 1, antes de la primera visita al panel**, la alerta saldría encendida sin que nada haya fallado. La línea del corte lo explica. El umbral queda como se pidió | No |
| P4 | Última mantención | La fila más reciente de `HistorialBD`, en hora de Chile (`timezone.localtime`), con «hace N días» (por día de Chile). **Días sin fila:** de los últimos 30 días de Chile, sin contar hoy y sin contar los anteriores a la primera fila, cuántos no tienen fila. Una consulta con rango explícito de instantes (regla 8.6), conteo en Python. El texto dice: «Un día sin fila significa que nadie abrió el panel ese día; no es un fallo». **Sin color de alerta**: la 06-02 (D5 = A) decidió no avisar y dejar el hueco visible aquí | La prueba de que la mantención corre es la fila (RDA-026). La hora de la fila es la del **inicio** de la mantención (el paso `metricas` es el primero), no su duración. **Límite honesto:** la fila prueba que la mantención empezó, no que la purga y el respaldo terminaron bien; el respaldo se vigila con P3, la purga **no tiene señal** (propuesta en la bitácora) | No |
| P5 | Filas por tabla | Los cuatro totales de la **última fila de `HistorialBD`** (pedidos, clientes, cotizaciones, productos) y «de qué día son». **Cero consultas** extra: salen de la misma fila de P4. Pagos, ítems y eventos no entran: cada uno exigiría un `COUNT` más o una columna nueva (migración) | La orden diaria ya dejó esos datos; recalcularlos con `COUNT` en vivo es el defecto que AUD-03-003 describe al revés. Cada tabla extra cuesta una consulta por visita | No |
| P6 | Crecimiento mensual y gráfico | Una consulta (`fecha_registro >= inicio del día de hace 400 días`, ≤ ≈ 400 filas) y agrupación **en Python por mes de Chile** (nada de `TruncMonth`: regla 8.6). El tamaño de cada mes es **el último registro del mes**. KPI: «Crecimiento del mes» = tamaño actual menos el último registro del mes anterior (MiB y %); sin mes anterior o con base 0: «sin datos para comparar» (hoy muestra 0 % o un 100 % inventado). Gráfico: **barras por mes, hasta 12**, SVG del servidor sin librerías, con `role="img"`, `<title>` y **una tabla con los mismos valores**; el mes en curso, marcado «parcial». **Unidad MiB**: la cifra ya es MiB (`utils.py:433`); no se cambia el modelo (el `help_text` de `HistorialBD.tamano_mb` dice «Megabytes»: corregirlo es una migración Clase 1, fuera de alcance) | Cierra E2 y E3 y es lo que pide el alcance de la épica. **El disco** (`backups/`, `media/`) **no tiene historial** y D2 de la 06-03 prohíbe tabla o evento para crearlo: el «crecimiento mensual» del disco **no se puede mostrar**; lo más cercano es el tamaño de cada respaldo en la lista (P8), que sigue al de la base | No |
| P7 | El disco en la pantalla | La vista llama `disco.medir_disco(incluir_base=False)` (**no recalcula nada**; evita la lectura de `information_schema`, porque el tamaño de la base ya sale de P5/P6). Muestra: barra con el porcentaje, el nivel **con texto e ícono** (no solo color), MiB usados de 512, desglose y `segundos`. Si `nivel` es `None`: «Medición incompleta, sin nivel»; si `base_fija` es `None`: «sin base fija». **Aviso siempre visible:** «La base fija es la de producción: fuera de producción el porcentaje y el nivel no describen ningún disco real»; con `settings.DEBUG` verdadero, un aviso reforzado. **No recorre nada a mano y no captura excepciones inesperadas** (un error de programa da 500 con traza, como manda la regla 8.4: la medición ya absorbe sus fallos esperados y vuelve «incompleta») | D5 de la 06-03: la pantalla es de esta iteración. Costo en la petición y qué hacer si falla: ver «El costo del disco en la petición» | No |
| P8 | Lista de respaldos | Orden por **fecha del nombre** (de más a menos reciente); los no reconocidos y `emergencia_` al final. Columnas: archivo, fecha del respaldo (la del nombre), tamaño en MiB, **origen** (P9), **«Rotación»** (reemplaza al «Disponible» fijo: «Cajón 1», «Protegido por el corte del dd-mm-aaaa», «Se borraría en la próxima rotación», «Fuera de la rotación»; para `emergencia_`: «Fuera de los cajones: se conserva solo el último», sin cambiar la rotación) y descarga. Usa `clasificar_respaldos`, la función pura de la 06-03. **Se corrige el pie «últimos 5 archivos»** | Mostrar qué se borrará es lo que hace útil la descarga: si un archivo «se borraría», conviene bajarlo. Es la vista previa que ya imprime `medir_disco` (P9 de la 06-03), no lógica nueva. **Si no quieres la columna «Rotación», se deja el «Disponible» y se corrige solo el pie** | No |
| P9 | Origen del respaldo | Una consulta a `RegistroEvento` (`tipo='respaldo_generado'`, `momento >= hace 400 días`; `values_list('resumen', 'usuario_id')`) y se busca el nombre del archivo en cada `resumen`. **Usuario nulo → «Mantención diaria»** (como dijo el desarrollador); con usuario → «Manual»; sin evento → «Sin registro de origen». **`emergencia_…` → «Previo a una restauración»**, deducido del nombre: ese respaldo no deja evento `respaldo_generado` (la restauración llama a `generar_respaldo_mysql(prefijo='emergencia')` sin registrarlo, `views.py:1375`; lo que sí deja es `restauracion_ejecutada`). Sin consultas por fila | El inventario de eventos no cambia (RDA-008). **Tres límites que la pantalla debe decir o las pruebas fijar:** (a) «Mantención diaria» incluye también la orden manual `mantencion_diaria` y `--forzar-respaldo`: el evento no los distingue; (b) `usuario` es `SET_NULL` (`models.py:348`): un respaldo hecho por un usuario que se borró después se leería «Mantención diaria»; (c) un evento perdido (`registrar_evento` absorbe sus errores) o purgado (365 días) deja «Sin registro de origen». No se agrega una marca de texto al resumen para evitar (b): acoplaría la pantalla a una frase | No |
| P10 | La descarga | Ruta `GET base_datos/respaldar_bd/descargar/<nombre>/` (nombre `descargar_respaldo_bd`), `@login_required`, `@user_passes_test(es_superusuario)` y solo GET y HEAD. **Doble guarda, en este orden:** (1) el nombre pasa `re.fullmatch` con el patrón **ASCII estricto** `(respaldo\|emergencia)_dd-mm-aaaa_HH-MM-SS.sql` (D5) y una fecha y hora reales (el sello se interpreta con la misma comprobación de `momento_del_respaldo`, para cualquiera de los dos prefijos); (2) **ese nombre debe estar entre los archivos regulares que devuelve `listar_respaldos`**, **incluidos los `emergencia_`**, y la ruta se arma con el nombre **del listado**, no con el texto recibido. Todo fallo, incluido un archivo que desaparece entre el listado y la apertura (`FileNotFoundError`), responde **el mismo 404**. `FileResponse(..., as_attachment=True)` (streaming), `Cache-Control: no-store` y una línea `INFO` con el nombre y `extra={'request': request}` (método, ruta y usuario). **Sin evento y sin escribir nada** (D3). **Se endurece `_NOMBRE_DE_RESPALDO`** (el de la rotación, que sigue reconociendo **solo** `respaldo`) con `re.ASCII` y `fullmatch`, con su prueba primero, y **se agrega un patrón aparte para la descarga** (`respaldo` o `emergencia`): la rotación **no** pasa a reconocer `emergencia_` (D5, D3 de la 06-03) | **Corrección de una premisa:** `listar_respaldos` **ya entrega** los `emergencia_` (devuelve todos los archivos regulares de `backups/`, `utils.py:317-332`) [código]; los que los dejan fuera son los cajones de `clasificar_respaldos`, que los pone en `ignorados`. La segunda guarda, por tanto, funciona sin tocar `listar_respaldos`, y una prueba lo fija (C14, C18) para que un cambio futuro no la rompa. El patrón de la 06-03 usa `\d` y `$`: en cadenas de texto `\d` acepta dígitos de otros alfabetos y `$` acepta un salto de línea final [inferido de Python; la prueba C6 lo confirma al fallar]. Para rotar es inocuo; para entregar un archivo **no basta**. La doble guarda hace que, aunque el patrón tuviera un hueco, nunca se abra un nombre que no esté ya en `backups/` | No |
| **P11** | **El respaldo de emergencia y la descarga** | **DECIDIDO (D5 = ampliar, 2026-12-05).** El patrón de descarga es `(respaldo\|emergencia)_dd-mm-aaaa_HH-MM-SS.sql`, con `fullmatch`, fecha y hora reales y las mismas dos guardas. **La rotación no cambia:** `emergencia_` sigue fuera de los cajones y se conserva solo el último. En la lista lleva su marca «Emergencia», su origen «Previo a una restauración» y su enlace. ~~Si no se amplía (D3 literal), `emergencia_…` no tiene enlace y AUD-02-024 sigue abierto~~ | El de emergencia es la copia previa a una restauración [documento: 04-04, D5]: justo el que más importa bajar antes de que el siguiente lo reemplace (se conserva solo el último). Tiene los mismos datos personales que cualquier otro volcado (RDA-002), así que el riesgo de la descarga no sube. **AUD-02-024 no se cierra:** sigue en el mismo disco que la base y la copia fuera del servidor es de la Épica 14 | ~~Sí~~ **Decidido** |
| P12 | Dónde corre la consulta de duplicados | **Una orden de gestión de solo lectura, no la pantalla** (`contar_duplicados`, lógica en `pedidos/duplicados.py`). Imprime conteos con punto de miles y coma decimal, sin `print` (usa `self.stdout`). **Sin nombres, resúmenes ni montos.** Con `--ids` agrega, para el desarrollador, los **números de pedido** de cada grupo y su fecha, para buscarlos en la app | Es un conteo histórico que se corre una vez y a veces: dentro de una petición con un solo worker sería una operación que crece con la tabla (regla 8.10) sin beneficio. D2 pide que la evidencia lleve conteos; los números de pedido no son datos de clientes, pero **se quedan en la consola del desarrollador**. Si lo quieres también en pantalla, el costo cambia y se rediseña | No |
| P13 | Qué es exactamente «duplicado» (afina D2, no la cambia) | **Instante:** `fecha_solicitud` (E6). **Firma:** cliente más el **multiconjunto** de `(producto, cantidad)` de sus ítems (se ignoran el orden y el precio unitario; las cantidades se comparan como `Decimal`, regla 8.13). **Grupo:** pedidos de la misma firma, ordenados por fecha, donde la diferencia entre **consecutivos** es ≤ 60 s (**inclusive**: «hasta 60 s»); una cadena de tres a 40 s cada uno es un grupo de 3. **Cuenta:** grupos, pedidos en grupos y **sobrantes** (pedidos menos grupos). **Desglose informativo, sin cambiar el conteo:** grupos de 2 y de 3 o más; diferencia máxima ≤ 5 s y ≤ 60 s; **sin ítems** (la firma vacía es débil: dos pedidos sin ítems del mismo cliente en 60 s igualan trivialmente); con el mismo `resumen_pedido`; con el mismo `valor_venta`; por **mes de Chile** del primer pedido del grupo | La definición de D2 deja huecos: ¿entre consecutivos o desde el primero?, ¿qué pasa con la firma vacía?, ¿qué instante? El desglose deja que el desarrollador y el cliente vean cuántos son claramente un doble envío (mismo resumen, pocos segundos) y cuántos son dudosos, **sin que yo decida por ellos qué es un duplicado**. **Límites:** (a) los duplicados ya borrados no aparecen (E6); (b) un pedido cuyos ítems se editaron después tiene otra firma; (c) la fecha se podría haber editado desde el admin | No |
| P14 | Textos de la pantalla | Título «Estadísticas de la base de datos»; se **retira «Servidor Online»** y el punto que parpadea (nada lo comprueba); «MySQL 8.0» se puede dejar como dato de la versión; todo en MiB; trato de tú, frases cortas y botones que dicen lo que hacen (`DESIGN.md`, sección 10). Un pie fijo dice qué mide la pantalla y qué no: el disco es estimado, la base MySQL no cuenta contra la cuota (V1), el nivel solo vale en producción y las cifras del día son las de la última mantención | Cierra E4. Afirmar algo que nadie comprueba es peor que no decir nada | No |
| P15 | Orden de trabajo y commits | **B, luego A, luego C**, un commit por bloque (el desarrollador los hace; propongo un mensaje por bloque en la bitácora). **Un solo despliegue y una sola etiqueta.** B va primero porque es independiente y permite correr la réplica pronto; C va último porque es lo más delicado | Hace real el «retroceso por bloque» de D1 y deja la descarga con la revisión más fresca | No |
| P16 | Cómo se mide el costo de las dos pantallas | Prueba con `CaptureQueriesContext` **escrita antes** y registrada en la bitácora (antes y después, regla 8.12). Meta de consultas propias: `estadisticas_bd` de **5 a 1** (toda `HistorialBD` sale de una sola consulta); `respaldar_bd` de **4 a 5** (las 4 de conteo más la de eventos); `dashboard` **sin cambio**. El tiempo de la petición no se mide en pruebas (frágil): se lee el día 0 | Regla 8.12. Menos consultas en la pantalla que más se mira de las dos; una más en la de respaldos, por el origen | No |

## El costo del disco en la petición (regla 8.10)

La regla 8.10 prohíbe operaciones lentas dentro de una petición. La medición del disco recorre `backups/` y `media/`, así que corresponde **medirla y justificarla**, no suponerla.

| Dato | Valor | Origen |
| :--- | :---- | :----- |
| `medir_disco` en producción, 11 corridas (consola, **no dentro de una petición**) | **0,047 a 0,363 s**, todas completas | [consola: evidencia-06-03, C] |
| `medir_disco` en la réplica, 11 corridas (sin `media/`) | 0,155 s en frío; 0,012 a 0,014 s en caliente | [consola: iteración 06-03, «Fase 2»] |
| Tope de la medición | **2,0 s**; la peor corrida de producción es 5,5 veces menor | [código: `disco.py:65`; derivado: 2,0 / 0,363] |
| Archivos recorridos el 2026-12-05 | `backups/`: 5 respaldos y un `.gitkeep`; `media/`: 10 archivos | [consola: iteración 06-03] |
| Crecimiento del trabajo | `backups/` hasta ≈ 12 archivos de ≈ 1,6 MB; `media/` **sin tope total** (5 MiB por imagen, `limite_acceso.py:36`) | [documento: RDA-027, 06-03] |
| Costo de la **petición completa** (consultas, plantilla, medición) | **No consta.** Nunca se midió una petición de esta pantalla | [no medido] |

**Por qué se acepta medir en la pantalla** (propuesta): la ve solo un superusuario, una o pocas veces al día; no es el panel (que corre la mantención); la medición tiene tope y, si lo pasa, **no declara nivel** y la página sigue cargando; y el peor tiempo medido está lejos del tope. **Lo que no tengo** es el tiempo dentro de la petición.

**Cómo se mide el día 0 sin logs:** la pantalla muestra `segundos` de la medición (ya existe en `MedicionDisco`) y el desarrollador lee el tiempo total de la petición en la pestaña Red del navegador, cinco aperturas.

**Umbral:** lo fija el desarrollador tras esas cinco aperturas (`PENDIENTE_DESARROLLADOR`, como el tope y el umbral de la 06-02 y la 06-03). **Propuesta:** la medición, hasta 1,0 s (la mitad del tope y casi tres veces la peor corrida de consola).

**Qué hacer si falla** (escalera; cada peldaño es un cambio nuevo y exige su propio despliegue, fuera de esta iteración salvo que falle el día 0):

1. **La medición sale «incompleta» una vez:** la pantalla ya lo dice y no declara nivel. Se repite; no se retrocede.
2. **Pasa el umbral o sale incompleta de forma repetida:** guardar la **última medición completa** en la caché `default` (`LocMemCache`, ya configurada en `settings.py:283-286`, sin tocar la configuración) durante unos minutos y mostrar «medido hace N min». La caché se vacía con cada recarga o hibernación de la web app (`settings.py:280-282`).
3. **Sigue lenta:** la pantalla deja de medir al cargar y ofrece un botón «Medir ahora» por POST (lectura, sin escribir).
4. **Peor caso:** se quita el bloque del disco de la pantalla y `medir_disco` queda solo en consola, como hoy (retroceso del bloque A en esa parte).

El resto de los bloques no depende de la medición.

## La consulta de duplicados en detalle (bloque B)

- **Lectura:** dos consultas, sin consulta por fila (regla 8.12). (1) `Pedido.objects.order_by('cliente_id', 'fecha_solicitud').values_list('id', 'cliente_id', 'fecha_solicitud', 'resumen_pedido', 'valor_venta')`; con ≈ 1.100 pedidos [documento: 1.049 el 2026-11-30; el pedido #1104 el 2026-12-01] son unos miles de filas. (2) Los ítems **solo de los pedidos candidatos** (los que tienen otro del mismo cliente a ≤ 60 s): `ItemPedido.objects.filter(pedido_id__in=…).values_list('pedido_id', 'producto_id', 'cantidad')`. La agrupación y los desgloses se hacen en Python.
- **Fechas:** el mes del desglose se saca con `timezone.localtime` en Python, sin `TruncMonth` ni `__month` (regla 8.6).
- **Salida de ejemplo (formato, no datos):**

  ```
  Duplicados históricos (solo lectura; no se borra nada)
  Pedidos revisados: N
  Grupos de duplicados: G · pedidos en grupos: P · sobrantes: S
    de 2 pedidos: …   de 3 o más: …
    diferencia máxima ≤ 5 s: …   ≤ 60 s: …
    sin ítems (firma vacía): …
    con el mismo resumen: …   con el mismo valor de venta: …
  Por mes de Chile: AAAA-MM: n grupos …
  Es un piso: los duplicados que ya se borraron no aparecen.
  ```

- **Costo y CPU:** se cronometra en la réplica (≥ 10 corridas) y en producción con `time`; la consola cuenta contra los 100 s de CPU diarios [documento: `AGENTS.md`, sección 4]. **No hay cifra: no la invento.**
- **No borra:** la orden no importa `delete`, no abre transacción de escritura y una prueba cuenta las filas de todas las tablas antes y después.
- **Qué se hace con lo encontrado:** **nada en esta iteración** (D2). El desarrollador lleva los números al cliente y el cliente confirma caso por caso; borrar un pedido con pagos exige la confirmación reforzada de la 04-10 y es otro trabajo.

## La descarga en detalle (bloque C)

Pruebas de borde obligatorias (ver C6 a C9 y C14 a C18; **valen igual para `emergencia_`**, con los casos extra `Emergencia_…`, `EMERGENCIA_…`, `emergencia_respaldo_…` y prefijos ajenos como `medicion_` o `copia_`): `../`, `..%2F`, `%2e%2e`, ruta absoluta, nombre con `%00`, con salto de línea final, con dígitos de otro alfabeto, en mayúsculas, con doble extensión (`.sql.parcial`, `.sql.gz`), con fecha imposible (`31-02`), sin hora, con espacios, muy largo, `.gitkeep`, `tmp`, un directorio con nombre de respaldo y un enlace simbólico con nombre válido (omitida en Windows, como en la 06-03).

**Riesgos propios de entregar volcados** (RDA-002: traen nombres, teléfonos y montos de clientes reales):

1. **Quien tenga una sesión de superusuario puede bajar todos los volcados**, no solo uno nuevo. Hoy ya puede generar y bajar uno (`generar_respaldo_bd`), así que el riesgo **nuevo** es el acceso a los **antiguos**, que pueden contener datos que después se borraron. [inferido]
2. **No quedará rastro de quién descargó.** D3 pide «GET que no escribe» y RDA-008 cierra el inventario de eventos; un evento nuevo exige migración Clase 1 y estimar de nuevo el crecimiento. La línea `INFO` es **complementaria**: los logs de PythonAnywhere no son prueba fiable (RDA-026, actualización). Quien pregunte «¿quién bajó este volcado?» no tendrá respuesta. **Se anota como aviso, no se corrige aquí.**
3. **El archivo cae en `Descargas`.** El protocolo de `respaldo.md` (sección 2) dice dónde guardarlo y que no se deje ahí; la documentación de la descarga repite esa regla.
4. **No sé cuántos superusuarios hay** [no consta]. El día 0 el desarrollador confirma el conteo (un número, sin nombres).
5. **Un solo worker:** una descarga lenta (conexión lenta) lo retiene mientras dura. El volcado es de ≈ 1,6 MB [documento: respaldo.md] y la plataforma probablemente lo almacena antes de entregarlo [inferido, no verificado]. El día 0 se mide el tiempo de una descarga.
6. **Cabeceras:** `Cache-Control: no-store` evita copias en cachés intermedias. No verifiqué las cabeceras que hoy emite producción (`SECURE_CONTENT_TYPE_NOSNIFF`, HSTS): el registro dice que **no constaban** HSTS ni `X-Frame-Options` el 2026-11-27 [documento].

## Pruebas esperadas (regla 15: se escriben antes y fallan con el código actual)

Ninguna ejecuta `mysqldump`. Los archivos de prueba son nombres con contenido corto en una carpeta temporal; la hora se congela con `ayudas.congelar_hora` o se pasa `hoy`; las filas salen de las factorías de `pedidos/tests/factorias.py`. Línea base: **751 pruebas, `OK`** (1 omitida) [consola: evidencia-06-03, A]; se confirma al empezar. Marco **[falla hoy]** donde la prueba falla con el código actual, y **[nueva]** donde el módulo no existe todavía.

**Bloque B, `test_duplicados.py` [nueva todas: el módulo y la orden no existen]:**

1. B1. Mismo cliente, mismos ítems, 10 s de diferencia: 1 grupo, 2 pedidos, 1 sobrante.
2. B2. **Borde de 60 s:** exactamente 60,000 s entra; 60,000001 s no.
3. B3. No cuentan: otro cliente, otro producto, otra cantidad (`2` y `2,00` son iguales; `2` y `3` no). Sí cuentan: ítems en otro orden y otro precio unitario.
4. B4. **Cadena:** tres pedidos a 40 s y 40 s son un grupo de 3 (2 sobrantes); a 40 s y 70 s, un grupo de 2 y un pedido suelto.
5. B5. **Sin ítems:** dos pedidos sin ítems del mismo cliente a 20 s entran en el conteo pero también en «sin ítems (firma vacía)».
6. B6. Desgloses: mismo resumen, mismo valor, ≤ 5 s y ≤ 60 s, grupos de 2 y de 3 o más.
7. B7. **Mes de Chile:** un grupo con su primer pedido el 2026-12-01 02:30 UTC (= 30-11 23:30 de Chile) cuenta en **noviembre**.
8. B8. El orden usa `fecha_solicitud`, no el `id` (ids crecientes con fechas desordenadas).
9. B9. **Solo lectura:** el conteo de filas de `Pedido`, `ItemPedido`, `Pago`, `Cliente`, `RegistroEvento` y `HistorialBD` es igual antes y después; no se llama a `registrar_evento`; `makemigrations --check --dry-run` sin cambios.
10. B10. **Consultas constantes:** el número de consultas es el mismo con 10 y con 200 pedidos (regla 8.12).
11. B11. Salida: puntos de miles, sin `print`; **no contiene** nombres de clientes, resúmenes ni montos; sin `--ids` no imprime números de pedido; con `--ids` imprime números y fechas, sin nombres.
12. B12. Sin pedidos y con un solo pedido: ceros, sin error.

**Bloque A, `test_pantalla_bd.py`:**

13. A1. **[falla hoy]** `respaldo_01-12-2026_…` con fecha de modificación **posterior** a `respaldo_04-12-2026_…`: la pantalla y la tarjeta del panel muestran el del 04-12.
14. A2. **[falla hoy]** `emergencia_…` más nuevo, un `.sql` vacío y `medicion_…sql` no cuentan; sin respaldos reconocidos dice «Sin respaldos reconocidos» y no «Copia de seguridad exitosa».
15. A3. **Alerta:** hoy = fecha + 16 días no alerta; + 17 sí. Cambio de mes y de año. A las 22:00 de Chile del día 31 (01:00 UTC del 1) usa el día de Chile.
16. A4. Línea del corte vigente: con y sin respaldo igual o posterior al corte, igual que `hay_respaldo_desde`.
17. A5. **Última mantención:** una fila creada a las 23:30 de Chile (02:30 UTC del día siguiente) se muestra con el día de Chile; sin filas, «todavía no hay registros».
18. A6. **Días sin fila:** ventana de 30 días sin contar hoy; no cuenta días anteriores a la primera fila; el borde de medianoche.
19. A7. **Filas por tabla** salen de la última fila: crear pedidos después de esa fila no cambia lo que se muestra, y se muestra el día de la fila (cero `COUNT` en vivo).
20. A8. **[falla hoy]** Crecimiento mensual: el último registro de cada mes de Chile (un registro del 31-10 a las 23:30 de Chile cuenta en octubre); el KPI compara contra el mes anterior; sin mes anterior o con base 0, «sin datos» (hoy, 0 % y 100 %). Fija además el desfase de E2 (29 atrás).
21. A9. **[falla hoy]** Ya no existen «Crecimiento (30 días)», «Últimos 6 registros», «Database Monitoring Dashboard» ni «Servidor Online»; la unidad es MiB.
22. A10. Gráfico: hasta 12 meses; con un solo mes no divide por cero; trae `role="img"`, `<title>` y la tabla con los mismos valores.
23. A11. **El disco no se recalcula:** se reemplaza `disco.medir_disco` y la vista la llama una vez con `incluir_base=False`; muestra porcentaje, nivel, base fija y segundos. `nivel=None`: «Medición incompleta» y sin nivel; `base_fija=None`: «sin base fija».
24. A12. El aviso «solo vale en producción» siempre está; con `DEBUG` verdadero, el reforzado.
25. A13. Los tres niveles se ven con **texto e ícono**, no solo color.
26. A14. **Una medición incompleta no rompe la página** (200).
27. A15. **Cero escrituras con GET:** `HistorialBD`, `RegistroEvento` y la carpeta quedan iguales; la vista **no** llama a la mantención (la prueba de la 06-02 sigue en verde).
28. A16. **[falla hoy]** Consultas propias de `estadisticas_bd`: 5 antes, **1 después** (se registran las dos cifras).
29. A17. El panel: la tarjeta usa el último respaldo por nombre y el número de consultas del panel no cambia.
30. A18. Acceso: un usuario común es redirigido al acceso y no recibe nada (ampliar `test_acceso.py`).

**Bloque C, `test_respaldos_descarga.py`:**

31. C1. **[falla hoy]** La lista ordena por la fecha del nombre aunque la de modificación esté invertida; muestra la fecha del nombre; ya no dice «últimos 5 archivos».
32. C2. **Origen:** evento con usuario nulo → «Mantención diaria»; con usuario → «Manual»; sin evento → «Sin registro de origen»; `emergencia_…` → «Previo a una restauración» (por el nombre, sin evento); un evento con otro nombre no contamina. **Fija el límite (b):** usuario eliminado se lee «Mantención diaria». **Una sola consulta de eventos** para toda la lista.
33. C3. **«Rotación» coincide con `clasificar_respaldos`:** reproduce la secuencia del 01 al 04-12 de la 06-03.
34. C4. **Descarga correcta:** el superusuario recibe 200 con `Content-Disposition: attachment; filename="…sql"`, **el mismo contenido** (bytes), `Cache-Control` con `no-store`, respuesta en streaming; HEAD funciona; **cero escrituras** (carpeta con los mismos nombres, tamaños y fechas; sin evento nuevo; sin fila nueva).
35. C5. **Acceso:** anónimo → 302 al acceso; usuario común → 302 y no recibe el archivo; POST → 405 para el superusuario.
36. C6. **[falla hoy en el patrón]** Los nombres inválidos de la lista de arriba dan **404**, sin abrir nada fuera de `backups/`. Incluye `…sql\n` y dígitos de otro alfabeto, que el patrón actual aceptaría.
37. C7. Un nombre válido que no existe da el **mismo** 404 que uno inválido (con prefijo `respaldo` y con prefijo `emergencia`).
38. C8. Un directorio con nombre de respaldo y un enlace simbólico con nombre válido dan 404.
39. C9. Un archivo que desaparece entre el listado y la apertura da 404, no 500.
40. C10. Una línea `INFO` con el nombre, el método, la ruta y el usuario; sin datos de negocio.
41. C11. **D5 (P11):** un `emergencia_dd-mm-aaaa_HH-MM-SS.sql` real, presente en `backups/`, **se descarga** (200, `attachment`, mismo contenido) con las mismas guardas; un archivo de otro prefijo con nombre válido en forma (`medicion_…sql`) da 404. Reemplaza al texto anterior «según lo que se decida».
42. C12. La plantilla: el enlace de descarga es un `<a href>` de lectura; generar un respaldo **sigue siendo un formulario POST con CSRF** (la prueba de `test_mutaciones_post.py` sigue verde).
43. C13. **Consultas** de `respaldar_bd`: 4 antes, 5 después (se registran).
44. C14. **Descarga válida de `emergencia_`:** el superusuario recibe 200 con `Content-Disposition: attachment; filename="emergencia_….sql"`, **los mismos bytes**, `Cache-Control` con `no-store` y respuesta en streaming; HEAD funciona; **cero escrituras** (carpeta con los mismos nombres, tamaños y fechas; sin evento; sin fila nueva). Fija que la segunda guarda **incluye** los `emergencia_` del listado real.
45. C15. **Nombres inválidos con prefijo `emergencia`:** fecha imposible (`31-02`), sin hora, con espacios, `Emergencia_…` y `EMERGENCIA_…`, `…sql\n`, dígitos de otro alfabeto, doble extensión (`.sql.parcial`, `.sql.gz`), `emergencia_respaldo_…`, `..%2F` y `%2e%2e` antepuestos y prefijos ajenos (`medicion_`, `copia_`): todos dan el **mismo 404** y no se abre nada fuera de `backups/`.
46. C16. **Un `emergencia_` que desaparece entre el listado y la apertura** (se simula con `FileNotFoundError` al abrir) da 404, no 500.
47. C17. **Usuario no superusuario:** un usuario común y un anónimo que piden un `emergencia_` **existente** son redirigidos al acceso (302) y **no reciben el archivo**; un POST del superusuario da 405.
48. C18. **La rotación no cambia (D5):** con un `emergencia_` y varios `respaldo_` en `backups/`, `clasificar_respaldos` lo deja en `ignorados` (ni en los cajones ni en `a_borrar`); `generar_respaldo_mysql(prefijo='emergencia')` sigue conservando solo el último; descargarlo no lo borra ni lo mueve. Reutiliza las pruebas de la 04-04 y la 06-03, que siguen en verde. Fija también que `listar_respaldos` entrega los `emergencia_`.

**Total: 48 pruebas** (B1 a B12, A1 a A18, C1 a C18), 5 más que las 43 de la primera redacción; no se quitó ninguna (C11 y C7 se precisaron, no se eliminaron). **(2026-12-06) Resultado: 124 pruebas nuevas** (21 + 50 + 53); la diferencia con las 48 se explica en «Cierre local».

## Pasos

1. **[Agente]** Confirmar la línea base (751 `OK`). Escribir las pruebas B1 a B12 (fallan: el módulo no existe).
2. **[Agente]** Implementar `pedidos/duplicados.py` y la orden. Verificar.
3. **[Desarrollador]** Correr la orden en la **réplica** (≥ 10 corridas con su tiempo) y pegar solo conteos (ensayo previo a producción; la fecha de carga de la réplica es «No informado» [documento: 05-00]).
4. **[Agente]** Escribir las pruebas A1 a A18 (fallan: A1, A2, A8, A9 y A16 al menos). Implementar el bloque A. Revisar con Playwright MCP a 360 y 1280 px, en claro y oscuro (`AGENTS.md`, sección 5), y **calcular y anotar el contraste** de las combinaciones nuevas (WCAG 2.2 AA).
5. **[Agente]** Escribir las pruebas C1 a C18 (fallan: C1, C6, C11 y C14 a C17 al menos; C18 fija lo que no cambia). Endurecer `_NOMBRE_DE_RESPALDO` con su prueba primero y agregar el patrón de descarga con `emergencia`. Implementar el bloque C.

**Ejecución en tres tandas (D7):** la tanda 1 hace el bloque B (pasos 1 a 3), la tanda 2 el bloque A (paso 4) y la tanda 3 el bloque C (paso 5) y el cierre (pasos 6 y 7). Un commit por bloque; un solo despliegue y una sola etiqueta.
6. **[Agente]** Verificación local: `python manage.py test pedidos`, `check`, `makemigrations --check --dry-run` (sin cambios), búsqueda de los textos viejos («últimos 5», «Copia de seguridad exitosa», «30 días», «Servidor Online»), consultas antes y después.
7. **[Agente]** Documentación operativa, evidencia del despliegue con comandos exactos, bitácora y registro. Dejar la iteración en `En revisión` con el resumen, los tres mensajes de commit y la etiqueta propuesta.

## Cierre local (2026-12-06)

Origen: [medido] por el agente en las tandas (bitácoras de cada una), [consola] del desarrollador, [dicho] por el desarrollador, [inferido]. Detalle y avisos en [bitacora-06-04-cierre](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-04-cierre.md).

| Bloque | Commit | Pruebas nuevas | Suite después | Bitácora |
| :----- | :----- | -------------: | :------------ | :------- |
| B · duplicados históricos | `bd278b4` | 21 | 772 `OK` (1 omitida) | [tanda 1](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-04-tanda-1-bloque-b.md) |
| A · pantalla «Estadísticas» | `a4cbfa3` | 50 | 822 `OK` (1 omitida) | [tanda 2](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-04-tanda-2-bloque-a.md) |
| C · lista y descarga | `0a33eea` | 53 | **875 `OK` (2 omitidas)** | [tanda 3](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-04-tanda-3-bloque-c.md) |

- **Línea base:** 751 `OK` (1 omitida). **Total nuevas: 124** (21 + 50 + 53; 751 + 124 = 875). Las 2 omitidas son la de siempre (enlaces simbólicos en Windows, 06-03) y la **C8** (enlace simbólico con nombre válido, por la misma razón): **en esta máquina el caso del enlace simbólico no se ejecutó.**
- **Por qué 124 y no 48.** Las 48 eran etiquetas del plan (B1 a B12, A1 a A18, C1 a C18), no un conteo de pruebas. El conteo real son métodos `test_…`: cada etiqueta se partió en variantes (por ejemplo A8 en cinco; C3 en siete; C2, en cinco con los límites del origen) y se sumaron las de apoyo: puras de B (9), la función única y las constantes de A, los patrones de nombre y el acceso de C. **No se quitó ninguna** etiqueta. Quien cuente etiquetas verá 48; quien cuente métodos, 124. Es una diferencia de medida, no de alcance.
- **Consultas (regla 8.12):** `estadisticas_bd` **5 → 1** propias (7 → 3 con sesión y usuario); `respaldar_bd` **4 → 5** propias (6 → 7); `dashboard` **sin cambio** (3 propias, 5 en total); la descarga hace 0 propias. Lo fijan A16, A17 y C13.
- **Migraciones:** ninguna. `check` sin problemas y `makemigrations --check --dry-run` sin cambios en cada tanda [medido]. `migrate --plan` sin operaciones: **día 0**.
- **Réplica** [consola del desarrollador, 2026-12-06]: `contar_duplicados` revisó **1.080** pedidos y encontró **1 grupo de 2** (diferencia máxima de hasta 5 s, mismo resumen y mismo valor, mes 2026-10); consulta de **0,106 s**; **10 corridas completas de 0,845 a 1,022 s** (mediana ≈ 0,91 s). **No consta** si el grupo es el 916 y el 917 de AUD-04-001 (la fecha de carga de la réplica es «No informado»). Es un piso: los duplicados ya borrados no aparecen.
- **Revisión visual con los datos de la réplica** (146 filas de `HistorialBD`), de las pantallas de A y C: **«sin observaciones»** [dicho por el desarrollador]. El agente las revisó antes con Playwright (360 y 1280 px, claro y oscuro) sobre la base inventada y una carpeta temporal.
- **Contraste:** **nominal, no renderizado** (colores de la paleta y colores computados leídos del navegador). Todas las combinaciones nuevas cumplen WCAG 2.2 AA; **la más justa es la cabecera de la lista en modo claro, 4,55:1** (mínimo 4,5). **A 360 px** el menú lateral no se oculta: es un defecto preexistente (registrado el 2026-11-28), por lo que ese ancho se evaluó con el menú oculto solo en el navegador.
- **Pendientes nuevos** (en `registro-pendientes.md`): **(a)** el bucle de redirecciones de un usuario autenticado que no es superusuario ante una vista exclusiva de superusuario (hoy no afecta: producción tiene un solo usuario, superusuario); **(b)** la lógica de la lista de respaldos vive en `views.py` (`filas_de_respaldos`) y conviene ordenarla en la Épica 07; **(c)** `HistorialBD` quedó importada sin uso en `views.py` (limpieza de imports: Épica 07); **(d)** séptimo riesgo de la descarga: `open` sigue enlaces simbólicos y alguien con escritura en `backups/` podría reemplazar un archivo entre el listado y la apertura (riesgo **bajo**: `listar_respaldos` descarta los enlaces simbólicos y quien puede escribir ahí ya puede leer los volcados); **(e)** el umbral de tiempo de la medición, que se fija el día 0; **(f)** AUD-02-024 **sigue abierta** (el respaldo está en el mismo disco que la base; la copia fuera del servidor es de la Épica 14).

## Despliegue y día 0 (RDA-021; lo hace el desarrollador)

**Los pasos con los comandos exactos, un bloque por paso y con las respuestas del desarrollador (2026-12-06; los huecos dicen «No informado»), están en [evidencia-06-04](evidencia-06-mantencion-respaldos/evidencia-06-04.md)** (la numeración es la de la tabla de abajo; el paso 11 es del 2026-12-15 y no bloquea el cierre). El resultado resumido está en «Resultado del día 0», más abajo. Documentación operativa: `docs/operacion/respaldo.md` (descarga desde la pantalla), `mantencion-diaria.md` (leer la mantención en la pantalla) y `despliegue.md`, sección 5 (fila de `v6.4-modulo-bd`).

Los logs de PythonAnywhere no son una prueba fiable (RDA-026, actualización). **Todo se comprueba con la pantalla, la consola, los archivos y la base.**

| Paso | Qué |
| :--- | :-- |
| 1 | Respaldo previo de rutina, descargado y verificado (`respaldo.md`, secciones 2 y 3). Si quieres conservar el más antiguo del cajón 1, bájalo antes (cada respaldo nuevo empuja el cajón 1) |
| 2 | Etiqueta anotada (propuesta `v6.4-modulo-bd`) y despliegue. `migrate --plan` sin operaciones. **Sin `collectstatic`** (no se tocan estáticos) [inferido] |
| 3 | **Disco:** abrir «Estadísticas» **cinco veces** y anotar, por apertura, el tiempo de la petición (pestaña Red) y los «segundos» que muestra la pantalla; compararlo con el umbral (`PENDIENTE_DESARROLLADOR`). Correr `python manage.py medir_disco` y comparar porcentaje, nivel y bytes con la pantalla: **tienen que coincidir** |
| 4 | **Recalibrar la base fija** (regla de la 06-03): anota el uso del panel de PythonAnywhere (con fecha y hora) y compáralo con la base fija más el total medido. Si difieren en **más de 2 MiB**, hay base nueva. La 06-03 dejó anotado que la base fija efectiva había subido 1,4 MiB en horas |
| 5 | **Último respaldo:** la pantalla debe coincidir con la fecha del nombre del más reciente de `ls -l backups/` (la del nombre, no la de modificación). Anota los días de antigüedad que muestra |
| 6 | **Última mantención:** la fecha y la hora deben coincidir con la fila más reciente de `HistorialBD` (conteo y última fila, con el mismo procedimiento de la 06-02). Anota los «días sin fila» |
| 7 | **Origen:** generar un respaldo con `python manage.py mantencion_diaria --forzar-respaldo` y ~~otro con el botón de la pantalla~~ **(D10, 2026-12-06) reutilizar el respaldo previo del paso 1 como «Manual», sin generar otro con el botón**: aparecen como «Mantención diaria» y «Manual». Los de la 06-03 (forzado con usuario `None`, botón con usuario 1) ya lo deberían mostrar [consola: evidencia-06-03, D] |
| 8 | **Descarga:** bajar desde la pantalla el respaldo más antiguo del cajón 2; calcular su SHA-256 en el servidor y en el PC: **tienen que ser iguales**; verificarlo con `scripts/verificar_respaldo.py`. Comprobar que `ls -l backups/` y el conteo de `RegistroEvento` **no cambiaron** con la descarga. Probar un nombre inválido en la barra de direcciones: 404. Anota el **tiempo de la descarga**. **Si existe un `emergencia_…sql`** (solo existe si alguien restauró), bájalo también y compara su SHA-256 igual que el otro; **no generes uno a propósito**: exige restaurar la base |
| 9 | **Superusuarios:** anotar cuántas cuentas lo son (un número, sin nombres) |
| 10 | **Duplicados:** correr `contar_duplicados` en producción (**solo lectura**) con `time`; anotar conteos y el tiempo y la CPU. Los números de pedido (`--ids`) se quedan en la consola |
| 11 | **Primera mantención automática de un día 1 o 15** (la siguiente, 2026-12-15 [inferido por calendario]): si ya está desplegada la 06-04, **la pantalla la muestra sin logs** (hora de la fila de `HistorialBD`, respaldo con origen «Mantención diaria»). Es el pendiente no bloqueante de la 06-03 y de la 06-02 |
| — | El agente prepara los comandos en la evidencia; **no ejecuta nada en producción** |

**Evidencia:** conteos, tamaños, tiempos y nombres de respaldo (que son fechas). Sin IP, sin nombres, teléfonos ni montos de clientes (`AGENTS.md`, regla 7.4).

## Resultado del día 0 (2026-12-06)

**Origen:** **[dicho]** por el desarrollador (un resumen en el chat, no las salidas completas); **[medido por el agente]** solo lo de `git` en local; **[derivado]** cuentas del agente. «No informado» = no venía en el resumen, no que no se haya hecho. Detalle por paso en [evidencia-06-04](evidencia-06-mantencion-respaldos/evidencia-06-04.md); cierre en [bitacora-06-04-despliegue](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-04-despliegue.md).

| Paso | Resultado | Origen |
| :--- | :-------- | :----- |
| 1 · Respaldo previo | `respaldo_06-12-2026_21-02-20.sql`, 1.636.192 B, SHA-256 `1f517c36…`, `VÁLIDO`; `backups/` quedó con 6 respaldos. Reparto de la rotación y código/`CUMPLE D2`: no informados | [dicho] |
| 2 · Despliegue | De `v6.3-gestion-disco` (`25bfdee`) a `v6.4-modulo-bd` (commit `21de5e8`, objeto `c5fcd08`); `requirements.txt`, estáticos y migraciones sin cambios; `check --deploy` del servidor: solo `W005` y `W021` (en el PC: `W004`, `W008`, `W009`, `W012`, `W016`); Reload hacia las 21:49, **sin línea `Starting uWSGI`** (el log no registra el Reload), probado con la pantalla nueva | [dicho]; etiqueta y diffs [medido por el agente] |
| 3 · Disco | Cinco aperturas: **656, 686, 665, 344 y 287 ms**; «Medido en» **0,004 a 0,013 s**; **umbral fijado en 1,0 s: ninguna apertura lo pasa** [derivado]. **40,6 % estimado (207,6 MiB)**. Coincidencia pantalla–orden: no informada por separado | [dicho] |
| 4 · Base fija | Panel 210,3 MB (41 %); `du -sk ~` 215.328 KiB; **diferencia +2,66 MiB, pasa de 2**: base nueva **207.939.351 B**, **sin aplicar** (pendiente b) | [dicho] |
| 5 · Último respaldo, 6 · Última mantención | **No informados** | — |
| 7 · Origen | «El Origen en pantalla coincide con los eventos `respaldo_generado`»; valores concretos y si se corrió el forzado: no informados | [dicho] |
| 8 · Descarga | `respaldo_03-12-2026_20-44-38.sql`, **1.635.979 B, SHA-256 `1e7eefda…` igual en servidor y PC**, `VÁLIDO` (coincide con lo registrado el 2026-12-03 [derivado]); **tres URL inválidas: 404**; sin sesión: redirige al acceso; **tiempo de descarga: NO MEDIDO**; huella de `ls -l`, eventos y `emergencia_`: no informados | [dicho] |
| 9 · Superusuarios | **1** | [dicho] |
| 10 · Duplicados | **1.090** pedidos, **1 grupo de 2** (≤ 5 s), consulta de **0,082 s**; `real`, `user` y `sys`: no informados. Después, con la autorización del cliente, el desarrollador borró un pedido del grupo (**1.089**; un conteo nuevo da 0 grupos). **Es un piso.** Sin números de pedido | [dicho] |
| Chequeo final | `nivel=ERROR`: **5 antes y 5 después** (`OSError: write error`, 30-11 a 03-12); CPU del día **13,64 s de 100**; `limpiar_historial_bd`: no informado | [dicho] |
| 11 · Primera mantención automática | ~~**Pendiente 2026-12-15**, sin bloquear~~ **(2026-12-15) Hecho, con un hueco:** mantención de **3,45 s** (bajo el umbral de 5 s), sin `WARNING`; respaldo `respaldo_15-12-2026_10-12-56.sql` con origen «Mantención diaria»; evento con `usuario_id` `None`. **Tiempo de la petición del panel: no medido** (olvido) | ~~[inferido por calendario]~~ [dicho]; [evidencia, paso 11](evidencia-06-mantencion-respaldos/evidencia-06-04.md) |

**Pendientes que deja** (en `registro-pendientes.md`): **(a)** ~~15-12: primera mantención automática y su tiempo~~ **(2026-12-15) la mantención ocurrió (3,45 s, sin `WARNING`); sigue abierto el tiempo de la petición del panel, que no se midió**; **(b)** recalibrar la base fija a 207.939.351 B con `du` en el próximo cambio de `disco.py`; **(c)** 06-05 y `mysql.W002`; **(d)** los 5 `OSError: write error` (ya registrados: AUD-04-004); **(e)** el log no registra el Reload ni la línea `INFO` de la descarga; **(f)** `respaldar_bd` tardó 1,00 s en una sola medición; **(g)** el tiempo de descarga no se midió; **(h)** dos casos de doble envío (13-10 y 27-10): AUD-04-001 sigue abierta y AUD-02-024 no se cierra; **AUD-03-003 la cierra el bloque A** (~~la nota en `auditoria-tecnica.md` no se escribió en esta entrega~~ **nota escrita el 2026-12-06** en `auditoria-tecnica.md`: AUD-03-003 «Resuelto en 06-04»; AUD-04-001 y AUD-02-024 siguen Abiertas).

## Plan de retroceso

- **Total:** caso 1 de `docs/operacion/retroceso.md` (volver a `v6.3-gestion-disco`). No hay migración. Se pierde la descarga, la nueva pantalla y la orden de duplicados; no se pierde ningún dato ni ningún respaldo (nada de esto escribe).
- **Por bloque (D1):** un `git revert` del commit del bloque y un despliegue nuevo con otra etiqueta. Un retroceso parcial **no** es instantáneo: es otro despliegue.
- **Cuándo se retrocede:** un 5xx en `estadisticas_bd`, `respaldar_bd` o el panel; **cualquier 200 con un nombre que no esté en la lista de `backups/`** (se retrocede de inmediato el bloque C); una medición que no se recupera con la escalera de «El costo del disco en la petición».
- **Cuidado:** retroceder no deshace una descarga ya hecha: el volcado ya está en el PC del desarrollador y se rige por el protocolo de `respaldo.md`.

## Criterios de aceptación

**Estado al 2026-12-06 (día 0 hecho; iteración `Terminada`).** `[x]` = cumplido, con su origen: medido en local o en la réplica, o **[dicho]** por el desarrollador para producción; `[ ]` = no se cumplió o no se informó (y se dice cuál). «Una casilla de criterio se marca solo si se midió»: lo de producción es lo que el desarrollador informó, no lo midió el agente.

- [x] ~~Las **48 pruebas**~~ **124 pruebas nuevas** (B: 21; A: 50; C: 53; las 48 eran etiquetas del plan, ver «Cierre local») en verde; **fallaron antes de la corrección** (regla 15): B por `ImportError` (el módulo no existía); de A, A1, A2, A8, A9 y A16, entre otras (52 fallos y 3 errores de 64; A9 y A16 contra el comportamiento viejo, el resto porque la sección nueva no existía); de C, C1, C6 (el patrón viejo aceptaba `\n` y dígitos de otro alfabeto), C13 (`6 != 7`) y C4, C5, C7 a C12 y C14 a C17 (la ruta no existía: fallan por eso, no por un comportamiento viejo equivocado; la prueba muerde: sin la guarda del patrón fallan 76 y sin la del listado, 3). Suite: **751 → 772 → 822 → 875 `OK`** (2 omitidas) [medido en cada tanda].
- [x] «Último respaldo» sale de **una sola función** (`base_datos.ultimo_respaldo`) por la fecha del nombre, **en la pantalla y en la tarjeta del panel**; `emergencia_`, los vacíos y los nombres no reconocidos no cuentan; ya no dice «Copia de seguridad exitosa» [A1, A1 bis, A2, A17]. **Precisión:** la lista de respaldos (bloque C) no llama a esa función (no muestra un «último»): comparte las funciones de base (`listar_respaldos`, `momento_del_respaldo`, `clasificar_respaldos`) y ordena por la fecha del nombre [C1].
- [x] La alerta de 16 días está probada en sus bordes (16 no alerta, 17 sí; cambio de mes y de año; día de Chile) y la línea del corte vigente coincide con `hay_respaldo_desde` [A3, A4].
- [x] La «última mantención» y los días sin fila salen de `HistorialBD`, no de los logs, con la fecha de Chile [A5, A6]. La coincidencia con el servidor: día 0, paso 6 (**no informada**; no se marca como cumplida en producción).
- [x] El disco usa `disco.medir_disco` (no recalcula), muestra nivel con texto e ícono, el aviso de «solo vale en producción» y no declara nivel con la medición incompleta [A11 a A14; revisión con Playwright].
- [x] **Costo del disco en la petición medido el día 0** (cinco aperturas) y comparado con el umbral que fijó el desarrollador. **Cinco aperturas: 656, 686, 665, 344 y 287 ms; «Medido en» de 0,004 a 0,013 s; umbral fijado en 1,0 s: ninguna lo pasa, no hace falta la escalera** [dicho; día 0, paso 3]. **Salvedad:** no se informó por separado si la pantalla y `medir_disco` coinciden (solo una cifra: 40,6 %, 207,6 MiB). ~~En local la medición duró de 0,000 a 0,001 s sobre una carpeta ficticia: no dice nada de producción.~~
- [x] Crecimiento mensual y gráfico mes a mes en MiB, con tabla equivalente, sin librerías nuevas ni recursos de CDN nuevos (regla 8.17) [A8, A10; SVG del servidor].
- [x] La consulta de duplicados cuenta con la definición de P13, es de solo lectura (probado), hace un número constante de consultas y **no imprime datos de clientes** [B1 a B12: probado en local]. **Ensayada en la réplica** [consola del desarrollador: 1.080 pedidos, 1 grupo de 2, 0,106 s; 10 corridas de 0,845 a 1,022 s]. **Corrida en producción, solo en conteos** [dicho; día 0, paso 10]: **1.090 pedidos, 1 grupo de 2 (≤ 5 s), consulta de 0,082 s**. **Salvedad:** `real`, `user` y `sys` no se informaron. El conteo es un piso; después, con la autorización del cliente, el desarrollador borró un pedido del grupo y un conteo nuevo da 0 grupos.
- [x] La lista de respaldos muestra fecha del nombre, tamaño, origen y rotación; el pie ya no dice «últimos 5 archivos» [C1 a C3; la búsqueda de «últimos 5» en `pedidos/` solo encuentra las pruebas que fijan su ausencia]. La coincidencia de «Rotación» con `medir_disco` y la del «último respaldo» con los nombres de `backups/` en producción (día 0, paso 5): **no informadas**. **Origen:** «el Origen en pantalla coincide con los eventos `respaldo_generado`» [dicho; paso 7].
- [ ] La descarga cumple D3 y D5: solo superusuario, nombre validado contra `(respaldo|emergencia)_dd-mm-aaaa_HH-MM-SS.sql`, sin rutas, GET sin escrituras; los bordes de la sección «La descarga en detalle» dan 404 con los dos prefijos [**cumplido en local**: C4 a C17; en el navegador contra el servidor de pruebas: 200 con `attachment`, `no-store` y los mismos bytes, 404 para lo inválido]; **el SHA-256 del archivo descargado coincide con el del servidor** (`respaldo_03-12-2026_20-44-38.sql`, 1.635.979 B, `1e7eefda…`, `VÁLIDO`), **tres URL inválidas dan 404 y sin sesión redirige al acceso** [dicho; día 0, paso 8]. **Salvedades:** el **tiempo de la descarga no se midió**; la huella de `ls -l` y el conteo de eventos antes y después (la prueba en producción de «no escribe») y la existencia de un `emergencia_` no se informaron; la línea `INFO` de la descarga no consta en el log (pendiente e). El caso del enlace simbólico (C8) no se ejecutó en Windows ni en producción.
- [x] **D5 en pruebas:** C11 y C14 a C18 en verde; la rotación no cambió (C18).
- [x] AUD-02-024 **no se marca resuelto**: solo consta que la 06-04 agregó el enlace del `emergencia_` (en la auditoría sigue `Abierto`; no se tocó en el cierre).
- [x] `_NOMBRE_DE_RESPALDO` endurecido con su prueba primero y las pruebas de la 06-03 siguen en verde [tanda 3].
- [x] Consultas antes y después registradas en la bitácora: `estadisticas_bd` 5 → 1, `respaldar_bd` 4 → 5, `dashboard` sin cambio [A16, A17, C13].
- [x] Sin migración: `makemigrations --check --dry-run` sin cambios y `check` sin errores [medido en cada tanda]; **el diff de `pedidos/migrations` entre `v6.3-gestion-disco` y `v6.4-modulo-bd` es vacío** [dicho; medido por el agente en local]; `check --deploy` del servidor: solo `W005` y `W021` [dicho]. **Salvedad:** la salida literal de `migrate --plan` (paso 2) no se informó.
- [x] Pantallas revisadas a 360 y 1280 px, en claro y oscuro, con el contraste calculado y anotado (nominal, no renderizado; el más justo, 4,55:1) [Playwright en las tandas 2 y 3] y con los datos de la réplica: «sin observaciones» [dicho por el desarrollador]. A 360 px, con el menú lateral oculto solo en el navegador (defecto preexistente).
- [x] Documentación: `respaldo.md`, `mantencion-diaria.md` y `despliegue.md` (fila de `v6.4-modulo-bd` **completada el 2026-12-06**) y `pruebas.md` (11.9, **confirmada por D8 el 2026-12-06**; D8 a D10 registradas); bitácoras de las tandas, [de cierre](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-04-cierre.md) y [de despliegue](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-04-despliegue.md); [evidencia](evidencia-06-mantencion-respaldos/evidencia-06-04.md) **respondida el 2026-12-06, con huecos** (pasos 5 y 6 sin informar; ~~paso 11 pendiente~~ **paso 11 respondido el 2026-12-15, con un hueco**); historial y estado en el registro.
- **No bloquea el cierre (salvedad):** ~~la **primera mantención automática de un día 1 o 15, el 2026-12-15** (paso 11), y su tiempo~~ **(2026-12-15) la primera mantención automática ocurrió (paso 11); falta solo el tiempo de la petición del panel, que no se midió**; la recalibración de la base fija (la diferencia **pasó** de 2 MiB, +2,66: la base nueva, 207.939.351 B, se aplica en el próximo cambio de `disco.py`).

## Riesgos

| # | Riesgo | Mitigación |
| :- | :----- | :--------- |
| R1 | **Entregar volcados con datos personales** (RDA-002) a cualquier sesión de superusuario | Solo superusuario; guarda doble; protocolo de dónde guardar el archivo; contar los superusuarios el día 0 |
| R2 | **Una descarga que entregue un archivo que no es un respaldo** (recorrido de rutas) | Patrón ASCII estricto **y** pertenencia a `listar_respaldos` con la ruta armada desde el listado; más de una docena de casos de borde; un 200 fuera de la lista es motivo de retroceso inmediato |
| R3 | **Sin rastro de quién descargó** (D3, RDA-008) | Línea `INFO` complementaria; **aviso**: un evento nuevo es otra decisión (migración Clase 1) |
| R4 | **El worker queda retenido** durante la medición y la descarga | Tope de 2,0 s; volcado chico; se mide el día 0; escalera del disco |
| R5 | **La pantalla da una falsa sensación de seguridad**: «último respaldo hace 3 días» no dice que el archivo sirva | Se retira «exitosa»; el texto remite a `verificar_respaldo.py`; el pie dice que la app no valida el contenido |
| R6 | **«Días sin fila» se lea como falla** | El texto lo explica (nadie abrió el panel); sin color de alerta |
| R7 | **La purga no tiene señal en pantalla**: si falla, nadie lo ve | Aviso y propuesta en la bitácora; no se hace aquí |
| R8 | **El conteo de duplicados es un piso** y se lea como la cifra completa | La salida lo dice; la evidencia lo repite |
| R9 | **La alerta de 16 días enciende la mañana del día 1** en meses de 31 días | La línea del corte vigente; documentado |
| R10 | **Tres bloques en un despliegue** (excepción a la RDA-007): un fallo en uno obliga a retroceder todo | Commits por bloque; B y A de solo lectura; C con más pruebas; retroceso por bloque como un despliegue nuevo |
| R11 | **La base fija envejece**: este despliegue cambia código | Recalibrar el día 0 (paso 4); la 06-03 ya anotó +1,4 MiB |
| R12 | **Tocar `_NOMBRE_DE_RESPALDO`** (código ya desplegado de la 06-03) | Prueba primero; las pruebas de la 06-03 son la red; cambio mínimo (`re.ASCII`, `fullmatch`) |
| R13 | **`fecha_solicitud` no es un campo «de creación»** (admin) | Se dice en la salida y en el aviso; el admin de pedidos tuvo 0 peticiones |

## Fuera de alcance

- **Borrar duplicados** (D2): confirmación del cliente, caso por caso; es otro trabajo.
- **Un indicador de carga** para el doble envío: 08-07 (AUD-04-001 sigue abierto por eso).
- **Restauración dentro de la petición:** Épica 14 (D6 de la 06-03).
- **Copia de respaldos y de `media/` fuera del servidor:** Épica 14 (AUD-01-014, AUD-02-023, AUD-02-024).
- **Aviso por correo** si la mantención no corrió o el respaldo es viejo: Épica 11.
- **Una señal de que la purga corrió**, **el historial del uso del disco** (exigiría tabla o evento, RDA-008) y **otras tablas en «filas por tabla»** (pagos, ítems, eventos): propuestas en el registro, sin hacer.
- **Un evento de «respaldo descargado»:** exige migración Clase 1 (RDA-008).
- **Migrar el gráfico a una librería:** Épica 08, si la adopta.
- **Modo estricto de `sql_mode`:** 06-05.
- **Editar `AGENTS.md`, `plan-de-trabajo.md`, `DESIGN.md`** o cualquier documento protegido: solo se proponen textos.

## Por qué va en este orden

La 06-04 lee lo que dejaron las tres anteriores: la fila diaria de `HistorialBD` (06-01 y 06-02), la rotación y la medición del disco (06-03) y los eventos de respaldo (06-02). Va antes de la 06-05 por D4. Dentro de la iteración, B va primero por independiente, A después por ser lo que se ve, y C al final por ser lo delicado.

## Qué se aprende

- **Una pantalla que dice «exitosa» sin comprobar nada es una promesa vacía.** Muestra lo que la aplicación sabe (un archivo con esta fecha y este tamaño) y deja la verificación a quien puede hacerla (`verificar_respaldo.py`).
- **Si tienes que entregar un archivo, no uses el texto del usuario para armar la ruta.** Valida con un patrón estricto y, además, **busca el nombre en el listado real**: aunque el patrón tuviera un hueco, solo sale lo que ya estaba. *Ejemplo, no es código del proyecto:*

  ```python
  existentes = {nombre for nombre, _ in listar_respaldos(carpeta)}
  if not PATRON.fullmatch(recibido) or recibido not in existentes:
      raise Http404
  ruta = os.path.join(carpeta, recibido)   # el nombre ya está en el listado
  ```

- **`\d` y `$` no son lo que parecen:** en textos, `\d` acepta dígitos de otros alfabetos y `$` acepta un salto de línea al final. Para validar un nombre usa `fullmatch` y `re.ASCII`.
- **Un conteo de «lo que hay» no cuenta lo que ya se borró.** Dilo en la salida: la cifra es un piso.
- **Agrupar por mes se hace con rangos o en Python, no con funciones de la base:** con la zona horaria activa, la base convierte columna por columna (regla 8.6).
- **Medir antes de justificar:** «0,05 a 0,36 s» es una medición en consola; dentro de una petición no se midió. Hasta que se mida, no se afirma.

## Contradicciones y avisos

Detalle, con los textos propuestos, en [bitacora-06-04-redaccion](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-04-redaccion.md).

1. **La 06-03 dejó un texto falso:** «últimos 5 archivos» en `respaldar_bd.html:131`. Se corrige aquí (E4).
2. **D3 y AUD-02-024: decidido (D5).** El patrón literal de D3 dejaba fuera `emergencia_`, que es la copia que el hallazgo pedía poder bajar; D5 lo amplía. AUD-02-024 **sigue abierto** (copia fuera del servidor: Épica 14). ~~Pide decisión (P11).~~
3. **Regla 8.10:** la medición del disco dentro de una petición es una lectura acotada con tope, pero la regla no dice «lecturas acotadas»; texto propuesto para `AGENTS.md`.
4. **RDA-007:** D1 es una excepción; **RDA-028 Aceptada el 2026-12-05 (D6)**. Falta que el desarrollador aplique el texto de la regla 8.10 en `AGENTS.md` (propuesto en la bitácora; yo no lo edito).
5. **El estado de la 04-01 en producción no lo pude ver:** solo el registro y el código.
6. **Descarga sin rastro** (D3 frente a la utilidad de saber quién bajó qué).
7. **`AGENTS.md`, sección 4, sigue diciendo que el disco se comparte con MySQL** (V1 resuelta el 2026-12-05); la propuesta de texto de la 06-03 no consta aplicada.
8. **El crecimiento mensual del disco** que pide la definición de la épica no se puede mostrar sin historial (aviso 15 de la 06-03).
