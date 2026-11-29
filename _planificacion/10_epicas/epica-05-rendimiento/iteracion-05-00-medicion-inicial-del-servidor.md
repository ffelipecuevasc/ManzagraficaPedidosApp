# Iteración 05-00 · Medición inicial del servidor

- **Épica:** 05 · Rendimiento del servidor
- **Estado:** **Pendiente (redactada el 2026-11-28; decisiones D1 a D7 resueltas por el desarrollador).** Sin código, sin scripts y sin mediciones todavía. No empieza sin indicación del desarrollador. Análisis previo: [bitacora-05-00-analisis](../../99_bitacora/epica-05-rendimiento/bitacora-05-00-analisis.md). Evidencia de producción: [evidencia-05-00](evidencia-05-00.md).
- **Origen:** primera mitad de la subfase 5.6 del plan (`plan-de-trabajo.md`, «5.6. Medición») y los puntos «costo de una recarga» (AUD-04-002 y AUD-04-005) agregados el 2026-10-27 [doc].
- **Tipo:** **medición.** No corrige nada: deja las cifras «antes» con las que la 05-01, la 05-02 y la 05-03 demuestran que una optimización funcionó, y las compara la 05-06.
- **Depende de:** Épica 02 y Épica 04, Terminadas [doc]. La 14-05 está Terminada (`v14.4-fecha-entrega`, versión estable vigente) [doc].
- **RDA relacionadas:** RDA-007 (un despliegue, un propósito: esta iteración **no despliega**), RDA-014 (numeración: 05-04 y 05-05 no se usan), RDA-021 (sin esperas: día 0 y lectura a demanda) y RDA-025 (Playwright MCP solo en desarrollo, solo en `127.0.0.1:8001`).
- **Hallazgos que toca:** AUD-04-005 (cifra del costo de una recarga; sigue Abierto por la parte del navegador, que es de la 08-01); AUD-04-004 (primera tasa de desconexiones **por ruta**; sigue Abierto, solo documental); AUD-01-008 (la línea base «antes» de la 05-02; no lo cierra). **AUD-04-002 está cerrado por decisión del 2026-11-27 y no se reabre:** sus cifras entran solo como referencia [doc] `auditoria-tecnica.md:319`.
- **Cambio de esquema:** **ninguno.** Sin `models.py` ni migraciones. No hay `sqlmigrate` que copiar.
- **Respaldo previo, etiqueta y despliegue:** **ninguno** (D7). No cambia el código de la aplicación. Versión estable vigente en producción: `v14.4-fecha-entrega` [doc].
- **Archivos que tocará la ejecución:** `scripts/diagnostico/consultas_por_pagina.py` (nuevo); `_planificacion/` (`bitacora-05-00.md` y `bitacora-05-00-produccion.md`, `linea-base-produccion.md` con una sección nueva, `registro-pendientes.md`, notas en `auditoria-tecnica.md` y la respuesta del desarrollador en `evidencia-05-00.md`). **Sin** `pedidos/`, `settings.py`, `requirements.txt`, `models.py`, migraciones, `compose.yaml`, `.claude/`, `.mcp.json`, plantillas ni `index.js` [inferido de los pasos; se confirma con `git diff --stat`, criterio 7].

## Objetivo

Que el equipo sepa, con cifras y con un método que se pueda repetir, **cuánto tarda el servidor, cuántas consultas hace cada pantalla importante y dónde se concentran las desconexiones**, antes de tocar nada. Sin esas cifras no se puede demostrar que la 05-01, la 05-02 o la 05-03 mejoraron algo, ni saber si la premisa de la épica («las desconexiones se concentran en el listado de pedidos») es cierta.

## Cómo se lee este documento

- **[doc]:** lo dice un documento del proyecto, con archivo y línea.
- **[código]:** leído en el repositorio el 2026-11-28 sobre `main` (`581434b`), con archivo y línea.
- **[dicho]:** lo informó el desarrollador el 2026-11-28; no lo comprobó el agente.
- **[inferido]:** conclusión del agente que no se comprobó; se dice cómo se confirma.
- `PENDIENTE_DESARROLLADOR`: dato o decisión que no consta y no se inventó.

## Qué hay hoy (verificado)

Detalle y razonamiento en [bitacora-05-00-analisis](../../99_bitacora/epica-05-rendimiento/bitacora-05-00-analisis.md); aquí solo lo que condiciona la ejecución.

**La premisa.** «Desconexiones concentradas en el listado de pedidos» nace en un párrafo del plan sin cifras (`plan-de-trabajo.md:440`) y no tiene respaldo: todos los conteos son por día o por archivo, nunca por ruta (`linea-base-produccion.md:150-155`); los 3 casos con ruta conocida son `GET /`, el cambio de estado y la descarga del respaldo, ninguno el listado (`auditoria-tecnica.md:237`) [doc]. Con unos 0,5 `Broken pipe` por día (39 en 89 días; 0,69 por día del 2026-10-24 al 2026-11-18) hay pocos eventos [doc]. **«0 en 89 días» vale solo para `write error`;** hubo 39 `Broken pipe` y 152 `SIGPIPE` en ese periodo [doc].

**Registros** [doc]:

| Archivo | Huso | Qué trae | Qué falta saber |
| :------ | :--- | :------- | :-------------- |
| `access.log` | UTC | Método, ruta, código (499 = el navegador cerró antes de la respuesta; 502 = reinicio) y `response-time` | Formato exacto de la línea (se pide una muestra recortada, evidencia A2) y cobertura de `response-time` (`evidencia-03-05.md:607`: no se informó) |
| `server.log` | Chile | `Starting uWSGI` (reinicio efectivo; patrón probado el 2026-11-04, `despliegue.md:255-262`), `Broken pipe`, `SIGPIPE`, errores | Si la línea de `Broken pipe` trae la ruta (la línea real no consta en ningún documento) |
| `error.log` | UTC | Los mismos errores en el formato de PythonAnywhere | No se usa en esta iteración |

Los archivos rotan de forma irregular y se cuentan **por fecha de cada línea**, no por archivo (`linea-base-produccion.md:146`). La ventana disponible hoy es `PENDIENTE_DESARROLLADOR` (evidencia A1). Tráfico: unas 96 peticiones por día en el panel de PythonAnywhere el 2026-10-20 [doc], así que recorrer los archivos cuesta poca CPU (la cuota de las consolas es de 100 s diarios; la 00-01 gastó 3 a 5 s).

**Las siete pantallas** (lectura del código; **ninguna cifra está medida**: todas las estimaciones son [inferido] y se confirman con `CaptureQueriesContext`). Base por petición: sesión y usuario (`login_required`) = 2 consultas [inferido]. No se leyó `limite_acceso.py` ni `base.html`: si suman consultas, suben todas por igual.

| # | Pantalla | Ruta | Papel | Qué consulta [código] | Estimación [inferido] |
| :- | :------- | :--- | :---- | :-------------------- | :-------------------- |
| 1 | Panel | `/` | Vista principal (propuesta) | `exists()` de `HistorialBD` con `fecha_registro__date` (`utils.py:322`); un `aggregate` de 6 conteos; `top_clientes`. **La primera visita del día calcula el peso de la base, 4 conteos y un `INSERT`** (`utils.py:326-340`) | 5; más y con escritura en la primera del día |
| 2 | Listado de pedidos | `/pedidos/lista/` | Vista principal (propuesta) | `aggregate` de 4 conteos, `count` del paginador y 10 filas con `select_related('cliente')`. **La plantilla no usa** `saldo_pendiente`, `total_pagado_real` ni `porcentaje_pagado` (`pedido_list.html:162`) | 5, **fijo** respecto de las filas |
| 3 | Trabajo semanal | `/pedidos/trabajo-semanal/` | Vista principal (propuesta) | `criticos`, `urgentes`, `activos`, `peak_data` y **`normales.count` antes de recorrer `normales`** (`trabajo_semanal.html:219` y `:238`): un `COUNT` más una consulta | 8, fijo |
| 4 | Estadísticas de pagos | `/pagos/estadisticas/` | Complementaria | 4 consultas fijas y, **por cada deudor, `pedido.saldo_pendiente` en `estadisticas_pagos.html:233` y otra vez en `:253`** si el cliente tiene WhatsApp. `saldo_db` ya viene anotado y no se usa | 6 + (de N a 2N) |
| 5 | Detalle de pedido | `/<id>/` | Complementaria | `get_object_or_404`, `cliente`, `items.all`, `pagos.all` y 3 propiedades que abren un `aggregate` cada una (`pedido_detail.html:273`, `:296`, `:302`) | 9, fijo |
| 6 | Detalle de pago | `/pagos/detalle/<id>/` | Complementaria | 3 llamadas a `pago.pedido.saldo_pendiente` (`pago_detail.html:149`, `:151`, `:154`) | 7 aprox., fijo |
| 7 | Formulario de pago | `/pagos/ingresar/<pedido_id>/` | Complementaria | `saldo_pendiente` en `pago_form.html:47` y en `views.py:1594` | fijo |
| 8 | Admin de pedidos | lista de `Pedido` en el admin | Complementaria | `list_display` con `saldo_pendiente` (`admin.py:17`), `list_per_page = 20` | 20 más las fijas; solo superusuarios |

**Son ocho pantallas (3 + 5), no siete.** La decisión 3 y el análisis (decisión 3 de la sección 7) hablan de «siete pantallas», pero la lista que nombró el desarrollador (las tres vistas y, como complementarias, estadísticas de pagos, detalle de pedido, detalle de pago, formulario de pago y admin) suma tres y cinco [dicho]. Se mide **la lista completa de este cuadro** y se deja escrito para que la 05-06 repita las mismas ocho. Si el desarrollador quería una menos, lo dice al fijar las tres vistas (paso 3).

**Precedentes de método** [código, doc]: `CaptureQueriesContext` y `assertNumQueries` ya se usan en `test_admin_eventos.py:106` y `:114`, `test_duplicar_items.py:171`, `test_eliminar_pedido.py:201-212` y `test_eventos.py:19` y `:67`. La 14-01 midió con **3 y con 30 pedidos** para ver si la cuenta crece con las filas (`bitacora-14-01.md:39-44`); la réplica no se midió. Las factorías están en `pedidos/tests/factorias.py` (`crear_usuario`, `crear_cliente`, `crear_producto`, `crear_pedido`, `crear_pago`) [código].

**Réplica:** volcado del 2026-11-27 (10:51 hora de Chile), 19 de 19 tablas, con las migraciones `0010` a `0012` aplicadas en el ensayo de la 14-04 [doc] `replica-local.md:239`.

**Costo de una recarga (cifra de referencia)** [doc] `auditoria-tecnica.md:212` y `:215`:

| Medida | Valor | Salvedad |
| :----- | :---- | :------- |
| Respuestas 502 por recarga | unos 10 s | **2 recargas** del mismo día (2026-10-27, 14:35 y 14:42); sin variación ni percentil |
| Arranque | unos 8 s | Posterior a la 00-06 (2026-10-23) y **anterior** a la 04-05, 04-07 (`nh3==0.3.8`), 04-09 y 14-04 [doc]: es un «antes» de la 05-01, no el estado actual |
| Primera respuesta tras la recarga | de 5,6 a 9 s | Ídem |
| Resto del día | de 0,03 a 1,13 s | Un solo día |

## Alcance

### A. Conteo de accesos por ruta y las tres vistas (primer paso)

1. **El primer paso de la iteración es un conteo de solo lectura de `access.log`**, que lo ejecuta el desarrollador (evidencia, partes A y B): archivos y ventana disponibles, muestra recortada del formato, cobertura de `response-time` y **peticiones por ruta normalizada** (`/N/` en lugar del número, **sin cadena de consulta, sin IP**, AUD-04-003).
2. Con ese conteo se **fijan las tres vistas una sola vez** (D2). **Propuesta de partida: panel `/`, listado de pedidos `/pedidos/lista/` y trabajo semanal `/pedidos/trabajo-semanal/`** [dicho]. Si el conteo muestra otras tres, el desarrollador decide si se cambian; la decisión y el conteo quedan en la bitácora y en `definicion-epica-05.md`.
3. **La lista no cambia entre la 05-00 y la 05-06**, y la 08-01 y la 08-09 la reutilizan (`definicion-epica-08.md:17` y `:87`). Cambiarla rompe la comparación.
4. Las cinco **complementarias** (estadísticas de pagos, detalle de pedido, detalle de pago, formulario de pago y admin de pedidos) se miden aunque no estén entre las más usadas: son los destinos de las anotaciones de la 05-02 y la regla 12 de `AGENTS.md` pide el «antes».

### B. Desconexiones por ruta (premisa reformulada, D1)

1. **Tasa de 499 por ruta** (`access.log`) y **`Broken pipe` y `SIGPIPE`** (`server.log`), **cada una con su denominador** (peticiones de esa ruta en la misma ventana) y la fecha de la primera y de la última línea de la ventana.
2. Si la línea de `Broken pipe` de `server.log` trae la ruta (evidencia A2), se cuenta por ruta directamente. Si no, se **cruza por el segundo** con los 499 de `access.log` (UTC menos 3 horas en horario de verano; el método ya se usó, `auditoria-tecnica.md:237`) y se dice cuántas desconexiones **no** se pudieron atribuir.
3. Se excluyen los primeros 60 s tras cada arranque y los 502 se cuentan aparte (regla de `evidencia-03-05.md:606`, «lectura del agente»).
4. **No se afirma que el listado de pedidos concentre desconexiones.** La bitácora dice qué rutas tienen la tasa más alta y si el número de eventos alcanza para concluir algo (umbral propuesto: **no se concluye con menos de 20 desconexiones en toda la ventana**; es una propuesta de diseño, no un dato, `PENDIENTE_DESARROLLADOR` confirmarla al ver la ventana).

### C. Tiempo de respuesta del servidor

1. **Producción:** `response-time` de `access.log` por ruta de las ocho pantallas: número de respuestas, mediana, p95 y máximo; respuestas de más de 2 s con su hora UTC y el código. Unidad esperada: segundos (consta que las pruebas del día 0 de la 03-05 salieron de ahí, `evidencia-03-05.md:614`); si **todas** salen mayores de 2 s, no lo está, y se anota.
2. **Cobertura:** cuántas líneas traen `response-time=` y cuántas no. Si el campo no existe o cubre poco, se anota y esta medida queda como `PENDIENTE_DESARROLLADOR` (no se inventa otra fuente).
3. **Réplica (puerto 8000):** tiempo de Python y MySQL en la máquina del desarrollador con el cliente de pruebas y `perf_counter`: 10 repeticiones por pantalla, se descarta la primera y se informa mediana y máximo. **Sirve para la diferencia antes y después, no como valor de producción** (hardware, Docker, un solo núcleo en PythonAnywhere).
4. **Playwright no mide tiempo** (D3 del 2026-11-28). Las métricas del navegador (primer contenido pintado, peso transferido, peticiones) son de la 08-01.

### D. Consultas por pantalla (D4)

Un script en `scripts/diagnostico/` (permitido sin consulta, `AGENTS.md`, sección 6). Nombre propuesto: `consultas_por_pagina.py`. **Sin pruebas que fijen los números actuales:** congelarían un defecto como «correcto». Los guardianes («la cuenta no crece con las filas») nacen fallando en la 05-02 (regla 15).

| Modo | Dónde corre | Datos | Qué entrega |
| :--- | :---------- | :---- | :---------- |
| **Fábrica** | Base de pruebas `test_manzagrafica` (el script la crea y la destruye como lo hace `manage.py test`; nunca toca una base real) | Con las factorías de `pedidos/tests/factorias.py`: **N = 10 y 3N = 30** filas (pedidos en la página, deudores, ítems y pagos del detalle) | Número de consultas de cada pantalla con N y con 3N, y por tipo (`SELECT`, `INSERT`, `UPDATE`): demuestra si la cuenta **crece con las filas** |
| **Réplica** | `manzagrafica_replica`; el script **se niega** si `DB_NAME` no es esa base | Datos reales (unos mil pedidos) | Lo mismo con el volumen real: nº de deudores, filas de la página y, para la primera visita del día del panel, su consulta extra. Más el tiempo (alcance C.3) |

**Reglas del método** (para que la 05-06 lo repita):

1. Cada pantalla se pide **dos veces**; se informa la segunda y la primera aparte (la primera del panel puede incluir su `INSERT` diario y la apertura de la sesión).
2. Se informa el total y la cuenta **por tipo**. **Nunca** el texto SQL, filas, nombres de usuario ni datos de clientes: solo conteos, rutas con `<id>` y tiempos.
3. Junto a cada cifra va el **volumen** (filas del conjunto, de la página, deudores). Sin él la comparación 05-00 contra 05-06 no sirve cuando crezca la base.
4. `estadisticas_pagos` se informa en **peor caso** (todos los deudores con WhatsApp: hasta 2N) y **mejor caso** (ninguno: N).
5. La salida es una tabla de texto que se pega en la bitácora y en la evidencia.
6. El script **no escribe** nada en producción ni en `pedidos/`. En la réplica solo hace GET; las únicas escrituras son las que la propia aplicación hace al mirar (sesión y, la primera vez del día, la fila de `HistorialBD`), locales y sin importancia.

**Quién lo ejecuta:** el modo **fábrica**, el agente (local). El modo **réplica**, el desarrollador, como `paridad_replica.py` y los scripts puente de iteraciones anteriores: la salida son conteos y tiempos, pero usa una cuenta real de la réplica. Si el desarrollador prefiere que lo corra el agente, lo decide al ejecutar (`PENDIENTE_DESARROLLADOR`).

### E. Costo de una recarga (D6)

1. **Sin provocar recargas.** Se miden los `Starting uWSGI` ya registrados en `server.log` (evidencia, parte D): hora de cada arranque, la línea `received message 0 from emperor` (clic de **Reload**, `despliegue.md:247`) para separar **recarga o despliegue** de **arranque tras una hibernación**, los 502 y las primeras respuestas de `access.log` en los 5 minutos siguientes.
2. Se entrega una **muestra mayor que 2** (cuántos arranques conserva la ventana: `PENDIENTE_DESARROLLADOR`), con mediana y máximo de la primera respuesta, y se compara con la cifra de referencia del 2026-10-27, **diciendo que esa cifra es anterior** a la 04-05, 04-07, 04-09 y 14-04.
3. **No se recarga la aplicación para medir.** Una recarga deja unos 10 s de 502 y puede perder un POST en ese lapso (`auditoria-tecnica.md:212`).
4. Para la 05-01: la mediana actual es el «antes»; el «después» sale de los despliegues siguientes.

### F. Documentación

1. `bitacora-05-00.md` con las tablas completas (consultas, tiempos, tasas, arranques) y `bitacora-05-00-produccion.md` con la consolidación de lo que responda el desarrollador (`_planificacion/README.md`, 5.5, paso 5).
2. **`linea-base-produccion.md`**, sección nueva «10. Rendimiento del servidor (05-00)», con el mismo formato (Métrica · Valor · Fecha de medición · Fuente) y **solo cifras de producción**: peticiones por ruta, `response-time` por ruta, tasa de 499 y de `Broken pipe` por ruta con denominador y ventana, y arranques medidos. **Las consultas por pantalla no son una cifra de producción:** van en la bitácora, con una **sola referencia** en la línea base («consultas por pantalla: ver `bitacora-05-00`») (D4).
3. Notas en `auditoria-tecnica.md` (AUD-04-005, AUD-04-004 y AUD-01-008): qué se midió y qué falta. Sin cambiar estados antes del cierre.
4. Alineación de `definicion-epica-05.md` (hecha al redactar esta iteración, el 2026-11-28).

### G. Parte aparte y opcional: contar consultas en el servidor del puerto 8001 (D5)

**No bloquea el cierre** de la iteración. El mecanismo es `PENDIENTE_DESARROLLADOR`. Qué se quiere: contar las consultas de una pantalla que un navegador (Playwright MCP) acaba de abrir en `http://127.0.0.1:8001` con la base `manzagrafica_e2e`, para cubrir caminos que el cliente de pruebas no recorre (formularios, `POST`, JavaScript). El navegador **no ve el SQL**: hace falta algo en el servidor. Alternativas, de la que menos toca a la que más:

| # | Alternativa | ¿Toca código o configuración desplegados? | ¿Exige consulta (`AGENTS.md`)? | ¿Puede llegar a producción? |
| :- | :---------- | :---------------------------------------- | :----------------------------- | :-------------------------- |
| G1 | **Registro de consultas del propio MySQL local** (`general_log` mientras Playwright navega, base `manzagrafica_e2e`). Cuenta sentencias del servidor, no por pantalla: se filtra por base y por intervalo | No | **Sí**: usa `mysql` o `docker compose exec` (sección 6, «Ejecutar `mysql`…, incluso en local») y lo ejecuta el desarrollador | No: es el contenedor local |
| G2 | **Lanzador propio** en `scripts/diagnostico/` que sirve la aplicación en `127.0.0.1:8001` con un middleware de conteo definido **dentro del script** (no en `pedidos/` ni en `settings.py`) y deja el conteo en un archivo o una cabecera de la respuesta | No | **Sí**: `AGENTS.md`, sección 5, manda levantar 8001 «con el comando de arriba, tal cual», y el hook `limitar_playwright_a_local.py` (protegido) podría bloquearlo [inferido, no comprobado]; si lo bloquea, se detiene y se consulta | No, mientras ningún `wsgi.py` ni `settings.py` lo importe. El archivo viaja al servidor con el repositorio pero queda inerte |
| G3 | Middleware o cabecera de depuración dentro de `pedidos/`, activada por variable de entorno | **Sí** (`pedidos/` y `settings.py`) | **Sí** (configuración, sección 6) | **Sí, si alguien activa la variable**: es código desplegado. Además convertiría la 05-00 en un despliegue (RDA-007) |
| G4 | `LOGGING` de `django.db.backends` en `DEBUG` por variable | **Sí** (`settings.py`); hoy el registro quita los manejadores por defecto (`settings.py`, `LOGGING`) | **Sí** | Sí, ídem |
| G5 | Una barra de diagnóstico de terceros | **Sí** (`requirements.txt`, `settings.py`) | **Sí** (dependencia; la decisión 1 del 2026-11-28 la descarta) | Sí, ídem |

**Lectura:** G1 y G2 no tocan el código desplegado; ambas exigen consulta. G3 a G5 no se hacen en esta iteración. **Si el desarrollador no elige, la parte G queda fuera**: el alcance D (cliente de pruebas y réplica) ya cubre las ocho pantallas y Playwright sigue haciendo solo la revisión de pantallas (RDA-025). **Ninguna alternativa puede llegar a producción dentro de la 05-00:** no hay despliegue (D7).

## Fuera de alcance

- **Corregir cualquier consulta, índice o importación.** Es la 05-01, 05-02 y 05-03. Aquí no se cambia `pedidos/`.
- Las métricas del navegador (primer contenido pintado, peso, peticiones, «Nuevo pedido»): 08-01 (`definicion-epica-05.md`, «Decisiones de la épica»; AUD-04-005).
- **Provocar una recarga de la aplicación** para medirla (D6).
- La medición final y las dos semanas de registro: 05-06 y, opcional, 13-03 (D2 del 2026-11-28).
- Pruebas que fijen los números actuales de las pantallas con N+1 (D4).
- La **fecha UTC** del panel y de `estadisticas_pagos`, y el `fecha_registro__date` de `registrar_metricas_diarias` (AUD-02-003 y AUD-01-006: 06-01). Aquí solo se **anota** que el panel hace esa consulta y que su primera visita del día escribe.
- Reabrir AUD-04-002.
- Cualquier cosa de `AGENTS.md`, `DESIGN.md`, `README.md` o `_planificacion/README.md` (protegidos).

## Decisiones resueltas (desarrollador, 2026-11-28, dichas por él)

- **D1 · Premisa reformulada** (E3 del análisis): las desconexiones se miden **por ruta**; no se afirma que el listado de pedidos las concentre.
- **D2 · Tres vistas:** panel, listado de pedidos y trabajo semanal como **propuesta**. El primer paso es el conteo de `access.log` (lo ejecuta el desarrollador), que las fija **una sola vez**.
- **D3 · Pantallas medidas:** las tres vistas y, como «complementarias», estadísticas de pagos, detalle de pedido, detalle de pago, formulario de pago y admin (ocho en total; ver «Qué hay hoy»).
- **D4 · Método:** script en `scripts/diagnostico/` con datos de fábrica (N y 3N filas) y réplica; tabla en la bitácora y **solo una referencia** en la línea base; **sin pruebas** que fijen los números actuales.
- **D5 · Conteo de consultas en 8001 (Playwright):** parte aparte y **opcional**; el mecanismo es `PENDIENTE_DESARROLLADOR` (alcance G).
- **D6 · Recarga:** se mide con los `Starting uWSGI` ya registrados; no se provocan recargas.
- **D7 · Sin etiqueta ni despliegue.**

**Decide la ejecución, sin consultar:** el nombre y la estructura interna del script, el formato de su tabla de salida, el orden de las columnas, los nombres de las tablas de la bitácora y cómo se agrupan las pantallas en la salida.

**Quedan por resolver, sin bloquear la redacción:** (a) el umbral de desconexiones para concluir (alcance B.4: 20, propuesto), `PENDIENTE_DESARROLLADOR`; (b) quién ejecuta el modo réplica (alcance D), propuesta: el desarrollador; (c) el mecanismo de la parte G, `PENDIENTE_DESARROLLADOR`; (d) la ventana de registros disponible (evidencia A1).

## Pasos de ejecución

1. **Línea base del repositorio (agente).** `git status` limpio sobre `main`; anotar el commit. No se ejecuta la suite completa aquí: la 05-00 no toca `pedidos/` y se corre al final (paso 10).
2. **Evidencia de producción, partes A y B (desarrollador).** Archivos y ventana, muestra recortada del formato, cobertura de `response-time` y conteo de peticiones por ruta ([evidencia-05-00](evidencia-05-00.md)). Un solo recorrido de los registros; si el día va justo de CPU, se hace al día siguiente. **El agente no avanza a los pasos 4 y 5 hasta tener este resultado**, porque la muestra del formato corrige los comandos de las partes C y D.
3. **Fijar las tres vistas (desarrollador y agente).** Con la tabla B de la evidencia: se confirma o se cambia la propuesta (D2); queda escrito en la bitácora y en `definicion-epica-05.md` (nota con fecha). Desde aquí la lista no cambia.
4. **Evidencia de producción, partes C y D (desarrollador).** Desconexiones por ruta, `response-time` por ruta, arranques y primeras respuestas. El agente ajusta los comandos a la muestra del paso 2 antes de que se corran.
5. **El script (agente).** Escribir `scripts/diagnostico/consultas_por_pagina.py` con los dos modos (alcance D), sin tocar `pedidos/` ni `settings.py`. Encabezado con uso y código de salida, como `paridad_replica.py`. Ensayarlo en modo fábrica; el modo réplica **no** se ejecuta en esta etapa.
6. **Medición en fábrica (agente).** N = 10 y 3N = 30 en las ocho pantallas; dos llamadas por pantalla; tabla en la bitácora con el volumen de cada fila y la conclusión «fijo» o «crece con las filas» por pantalla. Contrastar con las estimaciones de «Qué hay hoy»: si alguna difiere, se anota cuál y por qué (probablemente `limite_acceso.py` o `base.html`).
7. **Medición en la réplica (desarrollador).** `DB_NAME=manzagrafica_replica`, `python scripts/diagnostico/consultas_por_pagina.py --replica` (el nombre exacto de la opción lo fija el script). Pega la tabla en la evidencia, parte E. Sin datos de clientes en lo pegado.
8. **Consolidación (agente).** `bitacora-05-00.md` y `bitacora-05-00-produccion.md`; sección 10 de `linea-base-produccion.md` con las cifras de producción y la referencia a las consultas; notas en la auditoría; **conclusión sobre la premisa** (¿se concentran las desconexiones? ¿en qué ruta?, ¿alcanzan los eventos para concluir?). Si la medición refuta la premisa, se dice sin suavizarla.
9. **Parte G (opcional).** Solo si el desarrollador eligió un mecanismo. Si G1 o G2: consulta previa, ejecución y registro en una bitácora aparte. Si no, se anota «no hecha» y no bloquea.
10. **Verificación.** `python manage.py test pedidos` → 514, `OK (expected failures=3)` [doc, 14-05]; `python manage.py check`; `python manage.py makemigrations --check --dry-run` → `No changes detected`; `git diff --stat` solo con `scripts/diagnostico/consultas_por_pagina.py` y documentos (criterio 7); revisar que ninguna tabla pegada tenga nombres, teléfonos, IP, cadenas de consulta ni montos.
11. **Registro y estado.** Iteración en `En revisión`; `registro-pendientes.md` (historial de una línea con enlace), `auditoria-tecnica.md` y `decisiones.md` si corresponde (no hay RDA nueva prevista).
12. **Resumen al desarrollador:** archivos, que **no hay despliegue ni respaldo previo**, y commit sugerido `Épica 5 - Iteración 05-00: …` en una sola línea de hasta 200 caracteres.

## Revisión de pantallas

**No aplica a la 05-00:** no cambia ninguna plantilla ni estilo. Si la parte G usa Playwright, rige `AGENTS.md` (sección 5) y `docs/operacion/pruebas.md`, sección 11 (RDA-025): solo `http://127.0.0.1:8001` y la base `manzagrafica_e2e`; la réplica (puerto 8000) y producción las ve siempre el desarrollador.

## Plan de retroceso

**No aplica: no hay despliegue.** No se cambia el código de la aplicación ni se escribe ningún dato en producción: las mediciones son lecturas de registros. El script es un archivo nuevo que ninguna parte de la aplicación importa; si no sirve, el desarrollador lo quita del repositorio. La réplica solo recibe sesiones y, a lo más, una fila de `HistorialBD`; se refresca cuando haga falta (`replica-local.md`, sección 9). Versión estable vigente de producción: `v14.4-fecha-entrega`.

## Cambio de esquema y clasificación

**Ninguno.** `python manage.py makemigrations --check --dry-run` debe responder `No changes detected`; si genera una migración, se detiene y se pregunta (`AGENTS.md`, sección 11). No hay `sqlmigrate` que clasificar.

## Regresiones que pasan a verde

**Ninguna.** Ninguna regresión de `test_regresiones.py` está asignada a la 05-00 y no se inventó ninguna. Las tres fallas esperadas de la suite (`OK (expected failures=3)`) son **R8** y **R9** (AUD-02-003, las corrige la 06-01) y **R15** (AUD-02-025, la corrige la 06-05) [código] `test_regresiones.py:262`, `:280` y `:390`: la 05-00 no les quita la marca.

**Aviso para la 05-02, no para esta iteración [inferido]:** `porcentaje_pagado` no se usa en ninguna plantilla ni vista (solo en `models.py:90-94` y en R15). Si la 05-02 lo convierte en anotación, debe reproducir el redondeo con `float` que R15 llama defecto, o dejar R15 como está; si lo corrige, R15 pasaría a «unexpected success» fuera de la 06-05. Lo más simple es no anotarlo. Se decide al redactar la 05-02.

## Criterios de aceptación

1. **Las tres vistas están fijadas** con el conteo de peticiones por ruta de `access.log` (tabla B de la evidencia), y la decisión consta en la bitácora y en `definicion-epica-05.md`. **Fuente:** evidencia partes A y B.
2. **Tabla de consultas de las ocho pantallas** con N = 10 y 3N = 30, dos llamadas por pantalla, por tipo, con volumen y la conclusión «fijo» o «crece con las filas» de cada una; y la tabla de la réplica si el desarrollador la corrió (si no, «no medida» con la razón). **Fuente:** salida del script en la bitácora.
3. **Tasa de 499 y de `Broken pipe` y `SIGPIPE` por ruta**, con denominador, ventana (primera y última fecha) y desconexiones no atribuidas, o la declaración de que no se pudo medir y por qué. **La bitácora responde a la premisa** («se concentran en la ruta X» o «no hay evidencia de concentración») y dice si el número de eventos alcanza el umbral acordado. **Fuente:** evidencia partes C.
4. **`response-time` por ruta** de las ocho pantallas (n, mediana, p95, máximo) con la cobertura del campo, o la declaración de que el campo no sirve. **Fuente:** evidencia parte C.
5. **Costo de una recarga:** número de arranques medidos (recarga o despliegue y arranque tras hibernación por separado, si se pudo distinguir), 502 y primeras respuestas, y la comparación con la cifra del 2026-10-27, con su salvedad de antigüedad. **Sin haber provocado ninguna recarga.** **Fuente:** evidencia parte D.
6. **`linea-base-produccion.md`, sección 10,** con las cifras de producción de 1, 3, 4 y 5 (fecha y fuente en cada fila) y la referencia a las consultas; sin datos personales (revisión del paso 10).
7. **Sin cambios** en `pedidos/`, `settings.py`, `requirements.txt`, `models.py`, migraciones ni `.claude/` (`git diff --stat`); suite 514, `OK (expected failures=3)`; `check` sin problemas; `makemigrations --check --dry-run` → `No changes detected`.
8. **Sin etiqueta ni despliegue.** `git describe --tags` en producción sigue en `v14.4-fecha-entrega` (lo confirma el desarrollador si hace falta).
9. `definicion-epica-05.md` y `registro-pendientes.md` alineados con lo medido; las notas en la auditoría sin cambiar estados.
10. **La parte G, si se hace,** tiene su mecanismo elegido por el desarrollador, con consulta previa y sin tocar código desplegado; si no se hace, consta «no hecha» y **no impide cerrar**.

**No son criterios:** reducir ninguna cifra (eso es de la 05-01 a 05-03), medir el navegador (08-01) ni cerrar AUD-04-005 completo.

## Evidencia que pedirá al desarrollador

Resumen; los comandos están en [evidencia-05-00](evidencia-05-00.md). **Sin datos de clientes: solo conteos, horas, códigos y rutas con `<id>` en lugar del número; sin cadena de consulta y sin IP** (AUD-04-003).

| Parte | Qué se pide |
| :---- | :---------- |
| **A · Registros disponibles** | Archivos y fechas (A1); una muestra recortada de `access.log` y de `server.log` para fijar el formato (A2); cobertura de `response-time` (A3); líneas por día (A4) |
| **B · Peticiones por ruta** | Ranking de rutas normalizadas (B1) y, por ruta, total, 499 y 5xx (B2): **fija las tres vistas** |
| **C · Desconexiones y tiempo** | 499 con hora y ruta (C1); `Broken pipe` y `SIGPIPE` por día (C2) y, si la línea trae la ruta, por ruta (C3); `response-time` por ruta (C4); respuestas de más de 2 s (C5) |
| **D · Arranques** | `Starting uWSGI` y clics de recarga (D1); primeras respuestas y 502 en los 5 minutos siguientes (D2) |
| **E · Réplica** | La tabla del script, modo réplica |
| **F · CPU de las consolas** | El uso de CPU del Dashboard antes y después, como en la 00-01 |

## Riesgos

- **La medición puede refutar la premisa** y dejar la épica sin su causa declarada. Es un resultado válido: se dice sin suavizarlo y la 05-02 y la 05-03 siguen justificadas por sus propias cifras.
- **Pocos eventos.** Con unos 0,5 `Broken pipe` por día, una tasa por ruta puede ser ruido. Se informa siempre el denominador y no se concluye bajo el umbral (alcance B.4).
- **La ventana de registros** puede ser corta o irregular (los archivos rotan sin regla fija). Se pide la lista de archivos antes de recorrer nada.
- **`response-time` sin verificar** en cobertura y formato. Se pide una muestra recortada antes de interpretarlo; si el campo falta, esa medida queda `PENDIENTE_DESARROLLADOR`.
- **Datos personales:** la cadena de consulta de las búsquedas y la IP están en `access.log` (AUD-04-003). Todo comando corta en `?` y descarta la IP; los `sed` solo imprimen si la línea coincide.
- **Cuota de CPU** de 100 s diarios en las consolas: un solo recorrido, y se anota el uso antes y después.
- **Una recarga y una hibernación escriben lo mismo** (`Starting uWSGI`): sin separarlas, el «costo de recarga» se mezcla con el arranque en frío tras una hibernación. Se usa la línea del clic de recarga para distinguirlas; si no basta, se informan juntas y se dice.
- **El panel escribe** en la primera visita del día (`INSERT` en `HistorialBD`, con `fecha_registro__date` en UTC, AUD-01-006). Se informa la primera y la segunda llamada por separado. No se usa el panel de producción para medir.
- **El volumen cambia** entre la 05-00 y la 05-06 (870 pedidos el 2026-10-20 [doc] y 1.051 el 2026-11-27 [doc]). Cada cifra lleva su volumen y se compara la **forma** (fijo o creciente), no solo el total.
- **Datos de fábrica** subestiman el costo real (por ejemplo, el número de deudores). El modo fábrica da la forma; la réplica, el valor.
- **El tiempo de la réplica no es producción.** Solo sirve para la diferencia antes y después.
- **Un cambio en `pedidos/`** (por ejemplo, un middleware de medición) convertiría la 05-00 en un despliegue y mezclaría propósitos (RDA-007). Por eso la parte G no incluye G3 a G5.
- **El cliente de pruebas** usa el host `testserver`; si el modo réplica recibe un rechazo por `ALLOWED_HOSTS` o una redirección a HTTPS, se resuelve dentro del script (por ejemplo, con `setup_test_environment()`), sin tocar `settings.py` [inferido; se comprueba con una petición de prueba al ensayar].
- **Playwright y la base `manzagrafica_e2e`** (parte G): sin la orden de siembra (sección 4 del registro) hay pocos datos; no cambia el alcance D.

## Archivos de la redacción

| Archivo | Cambio |
| :------ | :----- |
| `_planificacion/10_epicas/epica-05-rendimiento/iteracion-05-00-medicion-inicial-del-servidor.md` | Nuevo |
| `_planificacion/10_epicas/epica-05-rendimiento/evidencia-05-00.md` | Nuevo |
| `_planificacion/10_epicas/epica-05-rendimiento/definicion-epica-05.md` | Alineada (textos E1 a E5 y E7 del análisis; E6 como nota) |
| `_planificacion/00_producto/registro-pendientes.md` | 05-00 redactada, Pendiente; próximo hito; decisiones por tomar; historial |
