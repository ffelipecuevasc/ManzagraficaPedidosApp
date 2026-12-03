# Iteración 05-00 · Medición inicial del servidor

- **Épica:** 05 · Rendimiento del servidor
- **Estado:** **Pendiente (redactada el 2026-11-28; decisiones D1 a D7 resueltas por el desarrollador).** **Actualización 2026-11-30:** el desarrollador informó la evidencia de producción de las partes A a D (pasos 2 a 4) y decidió D8 a D11; **siguen faltando** el script, la medición de consultas en fábrica y en la réplica y el cierre, ~~así que la iteración sigue Pendiente; pasarla a «En curso» lo indica el desarrollador.~~ **Corrección del 2026-11-30: la iteración pasa a `En curso`** por indicación del desarrollador (el glosario de `_planificacion/README.md`, sección 3, lo permite y no define un estado «parcial»). Corrección de la evidencia en [bitacora-05-00-correccion](../../99_bitacora/epica-05-rendimiento/bitacora-05-00-correccion.md). **Cierre documental (2026-11-30): ~~`En curso`~~ pasa a `En revisión`**, con todo medido; ~~no se marca `Terminada` porque falta la confirmación en producción del criterio 8 (`git describe --tags` en PythonAnywhere o «sin despliegue»)~~. **TERMINADA el 2026-11-30 (noche):** el desarrollador confirmó el criterio 8 en producción (`git describe --tags --exact-match` → `v14.4-fecha-entrega`; no hubo despliegue) y los diez criterios quedan cumplidos, tres de ellos con límites declarados ([bitacora-05-00-cierre](../../99_bitacora/epica-05-rendimiento/bitacora-05-00-cierre.md)). Consolidación: [bitacora-05-00](../../99_bitacora/epica-05-rendimiento/bitacora-05-00.md). Sin código ni scripts todavía. Análisis previo: [bitacora-05-00-analisis](../../99_bitacora/epica-05-rendimiento/bitacora-05-00-analisis.md). Evidencia de producción: [evidencia-05-00](evidencia-05-rendimiento/evidencia-05-00.md); consolidación: [bitacora-05-00-produccion](../../99_bitacora/epica-05-rendimiento/bitacora-05-00-produccion.md).
- **Origen:** primera mitad de la subfase 5.6 del plan (`plan-de-trabajo.md`, «5.6. Medición») y los puntos «costo de una recarga» (AUD-04-002 y AUD-04-005) agregados el 2026-10-27 [doc].
- **Tipo:** **medición.** No corrige nada: deja las cifras «antes» con las que la 05-01, la 05-02 y la 05-03 demuestran que una optimización funcionó, y las compara la 05-06.
- **Depende de:** Épica 02 y Épica 04, Terminadas [doc]. La 14-05 está Terminada (`v14.4-fecha-entrega`, versión estable vigente) [doc].
- **RDA relacionadas:** RDA-007 (un despliegue, un propósito: esta iteración **no despliega**), RDA-014 (numeración: 05-04 y 05-05 no se usan), RDA-021 (sin esperas: día 0 y lectura a demanda) y RDA-025 (Playwright MCP solo en desarrollo, solo en `127.0.0.1:8001`).
- **Hallazgos que toca:** AUD-04-005 (cifra del costo de una recarga; sigue Abierto por la parte del navegador, que es de la 08-01); AUD-04-004 (primera tasa de desconexiones **por ruta**; sigue Abierto, solo documental); AUD-01-008 (la línea base «antes» de la 05-02; no lo cierra). **AUD-04-002 está cerrado por decisión del 2026-11-27 y no se reabre:** sus cifras entran solo como referencia [doc] `auditoria-tecnica.md:319`. **Hallazgos nuevos de la evidencia (2026-11-30, propuestos, RDA-022):** AUD-05-032 (arranque en frío, Media, enlaza AUD-04-005), AUD-05-033 (PDF de cotización, Baja), AUD-05-034 (acceso, Baja) y AUD-05-035 (atribución de AUD-04-002, Baja, documental); no entran en el alcance de la 05-00.
- **Cambio de esquema:** **ninguno.** Sin `models.py` ni migraciones. No hay `sqlmigrate` que copiar.
- **Respaldo previo, etiqueta y despliegue:** **ninguno** (D7). No cambia el código de la aplicación. Versión estable vigente en producción: `v14.4-fecha-entrega` [doc].
- **Archivos que tocará la ejecución:** `scripts/diagnostico/consultas_por_pagina.py` (nuevo); `_planificacion/` (`bitacora-05-00.md`; `bitacora-05-00-produccion.md` y la sección 10 de `linea-base-produccion.md` **ya creadas el 2026-11-30**; `registro-pendientes.md`, notas y hallazgos en `auditoria-tecnica.md` y la respuesta del desarrollador en `evidencia-05-rendimiento/evidencia-05-00.md`). **Sin** `pedidos/`, `settings.py`, `requirements.txt`, `models.py`, migraciones, `compose.yaml`, `.claude/`, `.mcp.json`, plantillas ni `index.js` [inferido de los pasos; se confirma con `git diff --stat`, criterio 7].

## Objetivo

Que el equipo sepa, con cifras y con un método que se pueda repetir, **cuánto tarda el servidor, cuántas consultas hace cada pantalla importante y dónde se concentran las desconexiones**, antes de tocar nada. Sin esas cifras no se puede demostrar que la 05-01, la 05-02 o la 05-03 mejoraron algo, ni saber en qué rutas se concentran las desconexiones, si es que lo hacen (la premisa original, «en el listado de pedidos», no tenía respaldo; resultado del 2026-11-30: **no concluyente por ruta**, 16 desconexiones bajo el umbral de 20).

## Cómo se lee este documento

- **[doc]:** lo dice un documento del proyecto, con archivo y línea.
- **[código]:** leído en el repositorio el 2026-11-28 sobre `main` (`581434b`), con archivo y línea.
- **[dicho]:** lo informó el desarrollador el 2026-11-28 o el 2026-11-30; no lo comprobó el agente.
- **[consola]:** cifra que el desarrollador sacó de los registros de producción y pasó al agente el 2026-11-30 (el agente no vio la salida cruda).
- **[inferido]:** conclusión del agente que no se comprobó; se dice cómo se confirma.
- `PENDIENTE_DESARROLLADOR`: dato o decisión que no consta y no se inventó.

## Qué hay hoy (verificado)

Detalle y razonamiento en [bitacora-05-00-analisis](../../99_bitacora/epica-05-rendimiento/bitacora-05-00-analisis.md); aquí solo lo que condiciona la ejecución.

**La premisa.** «Desconexiones concentradas en el listado de pedidos» nace en un párrafo del plan sin cifras (`plan-de-trabajo.md:440`) y no tiene respaldo: todos los conteos son por día o por archivo, nunca por ruta (`linea-base-produccion.md:150-155`); los 3 casos con ruta conocida son `GET /`, el cambio de estado y la descarga del respaldo, ninguno el listado (`auditoria-tecnica.md:237`) [doc]. Con unos 0,5 `Broken pipe` por día (39 en 89 días; 0,69 por día del 2026-10-24 al 2026-11-18) hay pocos eventos [doc]. **«0 en 89 días» vale solo para `write error`;** hubo 39 `Broken pipe` y 152 `SIGPIPE` en ese periodo [doc]. **Medido el 2026-11-30 [consola]:** 16 desconexiones (499 = `Broken pipe` = `OSError: write error`) en 3.518 peticiones del 2026-10-28 al 2026-11-30 (0,45 %); con el umbral de 20, la premisa queda **no concluyente por ruta** (D9). **Corrección del 2026-11-30 [consola]:** las 16 quedan atribuidas (11 en las siete pantallas; 5 en cambio de estado, 2; descarga de respaldo, 2; y editar pedido, 1); `error.log` tiene otros 16 `OSError: write error` desde el 2026-10-28; los **63 `SIGPIPE` no son parte de las 16**; y hubo **202 peticiones de cambio de estado** (más que el trabajo semanal, 146), que son una acción con redirección y **no una pantalla**.

**Registros** [doc]:

| Archivo | Huso | Qué trae | Qué falta saber |
| :------ | :--- | :------- | :-------------- |
| `access.log` | UTC | Método, ruta, código (499 = el navegador cerró antes de la respuesta; 502 = reinicio) y `response-time` | Formato exacto de la línea (se pide una muestra recortada, evidencia A2) y cobertura de `response-time` (`evidencia-03-05.md:607`: no se informó) |
| `server.log` | Chile | `Starting uWSGI` (reinicio efectivo; patrón probado el 2026-11-04, `despliegue.md:255-262`), `Broken pipe`, `SIGPIPE`, errores | Si la línea de `Broken pipe` trae la ruta (la línea real no consta en ningún documento) |
| `error.log` | UTC | Los mismos errores en el formato de PythonAnywhere | No se usa en esta iteración |

Los archivos rotan de forma irregular y se cuentan **por fecha de cada línea**, no por archivo (`linea-base-produccion.md:146`). La ventana medida es del 2026-10-28 al 2026-11-30 [consola]; qué archivos la componen no se informó (evidencia A1). Tráfico: unas 96 peticiones por día en el panel de PythonAnywhere el 2026-10-20 [doc], así que recorrer los archivos cuesta poca CPU (la cuota de las consolas es de 100 s diarios; la 00-01 gastó 3 a 5 s).

**Las siete pantallas medidas** (fijadas el 2026-11-30; lectura del código; **ninguna cifra de consultas está medida**: todas las estimaciones son [inferido] y se confirman con `CaptureQueriesContext`). La fila 8 (admin) se conserva solo como registro: queda fuera. Base por petición: sesión y usuario (`login_required`) = 2 consultas [inferido]. No se leyó `limite_acceso.py` ni `base.html`: si suman consultas, suben todas por igual.

| # | Pantalla | Ruta | Papel | Qué consulta [código] | Estimación [inferido] |
| :- | :------- | :--- | :---- | :-------------------- | :-------------------- |
| 1 | Panel | `/` | Complementaria (81 peticiones; era propuesta de vista) | `exists()` de `HistorialBD` con `fecha_registro__date` (`utils.py:322`); un `aggregate` de 6 conteos; `top_clientes`. **La primera visita del día calcula el peso de la base, 4 conteos y un `INSERT`** (`utils.py:326-340`) | 5; más y con escritura en la primera del día |
| 2 | Listado de pedidos | `/pedidos/lista/` | **Vista (893 peticiones)** | `aggregate` de 4 conteos, `count` del paginador y 10 filas con `select_related('cliente')`. **La plantilla no usa** `saldo_pendiente`, `total_pagado_real` ni `porcentaje_pagado` (`pedido_list.html:162`) | 5, **fijo** respecto de las filas |
| 3 | Trabajo semanal | `/pedidos/trabajo-semanal/` | **Vista (146 peticiones)** | `criticos`, `urgentes`, `activos`, `peak_data` y **`normales.count` antes de recorrer `normales`** (`trabajo_semanal.html:219` y `:238`): un `COUNT` más una consulta | 8, fijo |
| 4 | Estadísticas de pagos | `/pagos/estadisticas/` | Complementaria (1 petición) | 4 consultas fijas y, **por cada deudor, `pedido.saldo_pendiente` en `estadisticas_pagos.html:233` y otra vez en `:253`** si el cliente tiene WhatsApp. `saldo_db` ya viene anotado y no se usa | 6 + (de N a 2N) |
| 5 | Detalle de pedido | `/<id>/` | **Vista (971 peticiones)** | `get_object_or_404`, `cliente`, `items.all`, `pagos.all` y 3 propiedades que abren un `aggregate` cada una (`pedido_detail.html:273`, `:296`, `:302`) | 9, fijo |
| 6 | Detalle de pago | `/pagos/detalle/<id>/` | Complementaria (3 peticiones) | 3 llamadas a `pago.pedido.saldo_pendiente` (`pago_detail.html:149`, `:151`, `:154`) | 7 aprox., fijo |
| 7 | Formulario de pago | `/pagos/ingresar/<pedido_id>/` | Complementaria (88 peticiones) | `saldo_pendiente` en `pago_form.html:47` y en `views.py:1594` | fijo |
| ~~8~~ | ~~Admin de pedidos~~ | lista de `Pedido` en el admin | **Fuera de la medición (0 peticiones, «sin uso»; D8)** | `list_display` con `saldo_pendiente` (`admin.py:17`), `list_per_page = 20` | 20 más las fijas; solo superusuarios |

**Son siete pantallas (3 + 4), decisión del 2026-11-30 [dicho].** Al redactar, la lista tenía ocho (las tres vistas propuestas y cinco complementarias, incluido el admin) porque la cuenta de «siete» del análisis no coincidía con los nombres. El conteo de `access.log` fijó las **tres vistas: detalle de pedido (971 peticiones), listado de pedidos (893) y trabajo semanal (146)** [consola]. Las **cuatro complementarias** son el panel (81), las estadísticas de pagos (1), el detalle de pago (3) y el formulario de pago (88). **El admin de pedidos queda fuera:** 0 peticiones, anotado «sin uso». La 05-06 repite estas mismas siete.

**Precedentes de método** [código, doc]: `CaptureQueriesContext` y `assertNumQueries` ya se usan en `test_admin_eventos.py:106` y `:114`, `test_duplicar_items.py:171`, `test_eliminar_pedido.py:201-212` y `test_eventos.py:19` y `:67`. La 14-01 midió con **3 y con 30 pedidos** para ver si la cuenta crece con las filas (`bitacora-14-01.md:39-44`); la réplica no se midió. Las factorías están en `pedidos/tests/factorias.py` (`crear_usuario`, `crear_cliente`, `crear_producto`, `crear_pedido`, `crear_pago`) [código].

**Réplica:** volcado del 2026-11-27 (10:51 hora de Chile), 19 de 19 tablas, con las migraciones `0010` a `0012` aplicadas en el ensayo de la 14-04 [doc] `replica-local.md:239`.

**Costo de una recarga (cifra de referencia)** [doc] `auditoria-tecnica.md:212` y `:215`:

| Medida | Valor | Salvedad |
| :----- | :---- | :------- |
| Respuestas 502 por recarga | unos 10 s | **2 recargas** del mismo día (2026-10-27, 14:35 y 14:42); sin variación ni percentil |
| Arranque | unos 8 s | Posterior a la 00-06 (2026-10-23) y **anterior** a la 04-05, 04-07 (`nh3==0.3.8`), 04-09 y 14-04 [doc]: es un «antes» de la 05-01, no el estado actual |
| Primera respuesta tras la recarga | de 5,6 a 9 s | Ídem |
| Resto del día | de 0,03 a 1,13 s | Un solo día |

**Medido el 2026-11-30 [consola]** (2026-10-28 a 2026-11-30, sin provocar recargas): 35 arranques. **22 con clic de recarga:** ~~primera respuesta de 0,15 a 1,1 s~~ **(cierre) 16 con petición en 5 minutos, primera respuesta mediana 0,50 s y rango de 0,10 a 1,08 s; los otros 6 sin peticiones.** **13 sin clic:** ~~primera petición de 4,5 a 8,0 s (mediana ≈ 5,5 s)~~ **(cierre) 9 con espera visible de 5,00 a 7,97 s, mediana 5,66 s; 4 sin espera en la primera línea (0,84; 1,72; 0,10; un 502 de 0,00 s); 6 de los 13 fallaron al primer intento (5 × 499 y 1 × 502). El 4,5 s anterior no se pudo reconciliar y la mediana de los 13 mezclados (5,29 s) no se usa**, ~~más un atípico de 56,8 s el 2026-11-23, sin explicar~~ (rango con una **limitación**: `access.log` ordena por hora de término y puede no incluir a la petición que llegó primero). **Caso aparte (no es uno de los 13), corrección del 2026-11-30:** el 2026-11-23 un `GET` al listado con 302 respondió en 56,8 s; no fue la primera petición de un arranque, llegó ≈ 2 s antes de este y su causa está sin explicar. **Reparto de la espera de un arranque solo [inferido]:** Django carga en ≈ 2 s; el resto lo pone la plataforma al despertar. Un solo 502. Los arranques sin clic se parecen a la cifra de referencia (de 5,6 a 9 s); los con clic, no. Detalle y salvedades en [bitacora-05-00-produccion](../../99_bitacora/epica-05-rendimiento/bitacora-05-00-produccion.md).

## Alcance

### A. Conteo de accesos por ruta y las tres vistas (primer paso)

1. **El primer paso de la iteración es un conteo de solo lectura de `access.log`**, que lo ejecuta el desarrollador (evidencia, partes A y B): archivos y ventana disponibles, muestra recortada del formato, cobertura de `response-time` y **peticiones por ruta normalizada** (`/N/` en lugar del número, **sin cadena de consulta, sin IP**, AUD-04-003).
2. Con ese conteo se **fijan las tres vistas una sola vez** (D2). ~~Propuesta de partida: panel `/`, listado de pedidos `/pedidos/lista/` y trabajo semanal `/pedidos/trabajo-semanal/`.~~ **Fijadas el 2026-11-30 [dicho]: detalle de pedido `/<id>/` (971 peticiones), listado de pedidos `/pedidos/lista/` (893) y trabajo semanal `/pedidos/trabajo-semanal/` (146)** [consola]; el panel tuvo 81. La decisión y el conteo quedan en la bitácora y en `definicion-epica-05.md` (D8).
3. **La lista no cambia entre la 05-00 y la 05-06**, y la 08-01 y la 08-09 la reutilizan (`definicion-epica-08.md:17` y `:87`). Cambiarla rompe la comparación.
4. Las cuatro **complementarias** (panel, estadísticas de pagos, detalle de pago y formulario de pago) se miden aunque no estén entre las más usadas: son los destinos de las anotaciones de la 05-02 y la regla 12 de `AGENTS.md` pide el «antes». **El admin de pedidos queda fuera:** 0 peticiones en la ventana, anotado «sin uso» (D8).

### B. Desconexiones por ruta (premisa reformulada, D1)

1. **Tasa de 499 por ruta** (`access.log`) y **`Broken pipe` y `SIGPIPE`** (`server.log`), **cada una con su denominador** (peticiones de esa ruta en la misma ventana) y la fecha de la primera y de la última línea de la ventana.
2. Si la línea de `Broken pipe` de `server.log` trae la ruta (evidencia A2), se cuenta por ruta directamente. Si no, se **cruza por el segundo** con los 499 de `access.log` (UTC menos 3 horas en horario de verano; el método ya se usó, `auditoria-tecnica.md:237`) y se dice cuántas desconexiones **no** se pudieron atribuir.
3. Se excluyen los primeros 60 s tras cada arranque y los 502 se cuentan aparte (regla de `evidencia-03-05.md:606`, «lectura del agente»).
4. **No se afirma que el listado de pedidos concentre desconexiones.** La bitácora dice qué rutas tienen la tasa más alta y si el número de eventos alcanza para concluir algo (umbral decidido el 2026-11-30 [dicho]: **no se concluye con menos de 20 desconexiones en toda la ventana**, D9). **Resultado [consola]: 16 < 20; la premisa queda «no concluyente por ruta».**

### C. Tiempo de respuesta del servidor

1. **Producción:** `response-time` de `access.log` por ruta de las siete pantallas: número de respuestas, mediana, p95 y máximo; respuestas de más de 2 s con su hora UTC y el código. Unidad esperada: segundos (consta que las pruebas del día 0 de la 03-05 salieron de ahí, `evidencia-03-05.md:614`); si **todas** salen mayores de 2 s, no lo está, y se anota.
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
2. Se entrega una **muestra mayor que 2** (**35 arranques en la ventana del 2026-10-28 al 2026-11-30** [consola]), con mediana y máximo de la primera respuesta, y se compara con la cifra de referencia del 2026-10-27, **diciendo que esa cifra es anterior** a la 04-05, 04-07, 04-09 y 14-04.
3. **No se recarga la aplicación para medir.** Una recarga deja unos 10 s de 502 y puede perder un POST en ese lapso (`auditoria-tecnica.md:212`).
4. Para la 05-01: la mediana actual es el «antes»; el «después» sale de los despliegues siguientes.

### F. Documentación

1. `bitacora-05-00.md` con las tablas completas (consultas, tiempos, tasas, arranques) y `bitacora-05-00-produccion.md` con la consolidación de lo que responda el desarrollador (`_planificacion/README.md`, 5.5, paso 5).
2. **`linea-base-produccion.md`**, sección nueva «10. Rendimiento del servidor (05-00)» (**creada el 2026-11-30 con las cifras de las partes A a D**), con el mismo formato (Métrica · Valor · Fecha de medición · Fuente) y **solo cifras de producción**: peticiones por ruta, `response-time` por ruta, tasa de 499 y de `Broken pipe` por ruta con denominador y ventana, y arranques medidos. **Las consultas por pantalla no son una cifra de producción:** van en la bitácora, con una **sola referencia** en la línea base («consultas por pantalla: ver `bitacora-05-00`») (D4).
3. Notas en `auditoria-tecnica.md` (AUD-04-005, AUD-04-004 y AUD-01-008): qué se midió y qué falta. Sin cambiar estados antes del cierre.
4. Alineación de `definicion-epica-05.md` (hecha al redactar esta iteración, el 2026-11-28).

### G. ~~Parte aparte y opcional: contar consultas en el servidor del puerto 8001 (D5)~~ · **RETIRADA el 2026-11-30 (D10)**

**La parte G queda fuera de la 05-00 por decisión del desarrollador (2026-11-30, dicha).** No se elige mecanismo, no hay consulta previa pendiente por esto y **no se ejecuta nada en el puerto 8001 para medir consultas**. La tabla siguiente se conserva solo como registro de las alternativas que se evaluaron; **ninguna se hace**. Qué se quería: contar las consultas de una pantalla que un navegador (Playwright MCP) acaba de abrir en `http://127.0.0.1:8001` con la base `manzagrafica_e2e`, para cubrir caminos que el cliente de pruebas no recorre (formularios, `POST`, JavaScript). El navegador **no ve el SQL**: hace falta algo en el servidor. Alternativas, de la que menos toca a la que más:

| # | Alternativa | ¿Toca código o configuración desplegados? | ¿Exige consulta (`AGENTS.md`)? | ¿Puede llegar a producción? |
| :- | :---------- | :---------------------------------------- | :----------------------------- | :-------------------------- |
| G1 | **Registro de consultas del propio MySQL local** (`general_log` mientras Playwright navega, base `manzagrafica_e2e`). Cuenta sentencias del servidor, no por pantalla: se filtra por base y por intervalo | No | **Sí**: usa `mysql` o `docker compose exec` (sección 6, «Ejecutar `mysql`…, incluso en local») y lo ejecuta el desarrollador | No: es el contenedor local |
| G2 | **Lanzador propio** en `scripts/diagnostico/` que sirve la aplicación en `127.0.0.1:8001` con un middleware de conteo definido **dentro del script** (no en `pedidos/` ni en `settings.py`) y deja el conteo en un archivo o una cabecera de la respuesta | No | **Sí**: `AGENTS.md`, sección 5, manda levantar 8001 «con el comando de arriba, tal cual», y el hook `limitar_playwright_a_local.py` (protegido) podría bloquearlo [inferido, no comprobado]; si lo bloquea, se detiene y se consulta | No, mientras ningún `wsgi.py` ni `settings.py` lo importe. El archivo viaja al servidor con el repositorio pero queda inerte |
| G3 | Middleware o cabecera de depuración dentro de `pedidos/`, activada por variable de entorno | **Sí** (`pedidos/` y `settings.py`) | **Sí** (configuración, sección 6) | **Sí, si alguien activa la variable**: es código desplegado. Además convertiría la 05-00 en un despliegue (RDA-007) |
| G4 | `LOGGING` de `django.db.backends` en `DEBUG` por variable | **Sí** (`settings.py`); hoy el registro quita los manejadores por defecto (`settings.py`, `LOGGING`) | **Sí** | Sí, ídem |
| G5 | Una barra de diagnóstico de terceros | **Sí** (`requirements.txt`, `settings.py`) | **Sí** (dependencia; la decisión 1 del 2026-11-28 la descarta) | Sí, ídem |

**Lectura (histórica):** G1 y G2 no tocan el código desplegado; ambas exigen consulta. G3 a G5 no se hacen en esta iteración. **La parte G quedó fuera (D10):** el alcance D (cliente de pruebas y réplica) cubre las siete pantallas y Playwright sigue haciendo solo la revisión de pantallas (RDA-025). Si más adelante hace falta contar consultas con un navegador, es trabajo de otra iteración y exige consulta previa.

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
- **D2 · Tres vistas:** panel, listado de pedidos y trabajo semanal como **propuesta**. El primer paso es el conteo de `access.log` (lo ejecuta el desarrollador), que las fija **una sola vez**. **Superada por D8 (2026-11-30).**
- **D3 · Pantallas medidas:** las tres vistas y, como «complementarias», estadísticas de pagos, detalle de pedido, detalle de pago, formulario de pago y admin (ocho en total; ver «Qué hay hoy»). **Superada por D8 (2026-11-30): siete pantallas.**
- **D4 · Método:** script en `scripts/diagnostico/` con datos de fábrica (N y 3N filas) y réplica; tabla en la bitácora y **solo una referencia** en la línea base; **sin pruebas** que fijen los números actuales.
- **D5 · Conteo de consultas en 8001 (Playwright):** parte aparte y **opcional**; el mecanismo es `PENDIENTE_DESARROLLADOR` (alcance G). **Superada por D10 (2026-11-30): retirada.**
- **D6 · Recarga:** se mide con los `Starting uWSGI` ya registrados; no se provocan recargas.
- **D7 · Sin etiqueta ni despliegue.**

**Decisiones del 2026-11-30 (desarrollador, dichas por él, tras la evidencia de producción A a D):**

- **D8 · Tres vistas y siete pantallas.** Vistas: **detalle de pedido, listado de pedidos y trabajo semanal.** Complementarias: **panel, estadísticas de pagos, detalle de pago y formulario de pago.** El admin de pedidos queda fuera, anotado «sin uso». La lista no cambia hasta la 05-06.
- **D9 · Umbral 20.** No se concluye con menos de 20 desconexiones en la ventana. Hubo 16 (< 20): la premisa «desconexiones concentradas en el listado de pedidos» queda **«no concluyente por ruta»**.
- **D10 · Parte G fuera.** El conteo de consultas en el servidor 8001 con Playwright no se hace en la 05-00.
- **D11 · Parte F.** ~~Pendiente de dato: el CPU del Dashboard no se informó; no se inventan cifras.~~ **Corregida el 2026-11-30: informada, 0 % antes y 5 % después de las partes A a D [consola]**, como **tope** (el Dashboard suma también la app web), no como costo exacto. No bloquea el cierre.

**Decide la ejecución, sin consultar:** el nombre y la estructura interna del script, el formato de su tabla de salida, el orden de las columnas, los nombres de las tablas de la bitácora y cómo se agrupan las pantallas en la salida.

**Quedan por resolver, sin bloquear:** (b) quién ejecuta el modo réplica (alcance D), propuesta: el desarrollador. ~~(a) el umbral de desconexiones: resuelto, D9;~~ ~~(c) el mecanismo de la parte G: retirado, D10;~~ ~~(d) la ventana de registros: informada, del 2026-10-28 al 2026-11-30 (qué archivos la componen, no informado).~~ Además, ~~dos salvedades de los datos que el desarrollador debe aclarar (detalle de pedido de 2,2 s y arranques del 2026-10-27 frente a la ventana:~~ **de las tres salvedades de los datos, dos se resolvieron el 2026-11-30 (el detalle de pedido y el atípico de 56,8 s) y quedan dos puntos abiertos: los arranques del 2026-10-27 frente a la ventana y el código de la respuesta de 5,51 s del detalle** ([bitacora-05-00-correccion](../../99_bitacora/epica-05-rendimiento/bitacora-05-00-correccion.md), «Lo que sigue abierto»).

## Pasos de ejecución

1. **Línea base del repositorio (agente).** `git status` limpio sobre `main`; anotar el commit. No se ejecuta la suite completa aquí: la 05-00 no toca `pedidos/` y se corre al final (paso 10).
2. **Evidencia de producción, partes A y B (desarrollador).** **Hecho el 2026-11-30 (resumen; la muestra del formato, la cobertura y el ranking completo no se pegaron).** Archivos y ventana, muestra recortada del formato, cobertura de `response-time` y conteo de peticiones por ruta ([evidencia-05-00](evidencia-05-rendimiento/evidencia-05-00.md)). Un solo recorrido de los registros; si el día va justo de CPU, se hace al día siguiente. **El agente no avanza a los pasos 4 y 5 hasta tener este resultado**, porque la muestra del formato corrige los comandos de las partes C y D.
3. **Fijar las tres vistas (desarrollador y agente).** **Hecho el 2026-11-30 (D8):** detalle de pedido, listado de pedidos y trabajo semanal; queda escrito en la bitácora y en `definicion-epica-05.md` (nota con fecha). Desde aquí la lista no cambia.
4. **Evidencia de producción, partes C y D (desarrollador).** **Hecho el 2026-11-30 (resumen).** Desconexiones por ruta, `response-time` por ruta, arranques y primeras respuestas. (Los comandos no se ajustaron a una muestra del formato: A2 no se pegó.)
5. **El script (agente).** **Hecho el 2026-11-30:** `scripts/diagnostico/consultas_por_pagina.py` con los dos modos (alcance D), sin tocar `pedidos/` ni `settings.py`; encabezado con uso y código de salida; prueba de la negativa de `--replica` en `pedidos/tests/test_script_consultas.py`. Ensayado en modo fábrica; el modo réplica **no** lo ejecutó el agente.
6. **Medición en fábrica (agente).** N = 10 y 3N = 30 en las siete pantallas; dos llamadas por pantalla; tabla en la bitácora con el volumen de cada fila y la conclusión «fijo» o «crece con las filas» por pantalla. Contrastar con las estimaciones de «Qué hay hoy»: si alguna difiere, se anota cuál y por qué (probablemente `limite_acceso.py` o `base.html`). **Hecho el 2026-11-30** ([bitacora-05-00-fabrica](../../99_bitacora/epica-05-rendimiento/bitacora-05-00-fabrica.md)): `limite_acceso.py` y `base.html` **no** suman consultas; difiere solo el detalle de pedido, que **crece 1 consulta por ítem** (`item.producto`), no es «fijo».
7. **Medición en la réplica (desarrollador).** **Hecho el 2026-11-30 a las 21:56** (código de salida 0, 0 filas confirmadas; [bitacora-05-00-replica](../../99_bitacora/epica-05-rendimiento/bitacora-05-00-replica.md)). Comando que se usó, en la parte E de [evidencia-05-00](evidencia-05-rendimiento/evidencia-05-00.md): `$env:DB_NAME = "manzagrafica_replica"` y `python scripts/diagnostico/consultas_por_pagina.py --replica --salida …` (opción confirmada). Pega la tabla en la evidencia, parte E. Sin datos de clientes en lo pegado.
8. **Consolidación (agente).** `bitacora-05-00.md` y `bitacora-05-00-produccion.md`; sección 10 de `linea-base-produccion.md` con las cifras de producción y la referencia a las consultas; notas en la auditoría; **conclusión sobre la premisa** (¿se concentran las desconexiones? ¿en qué ruta?, ¿alcanzan los eventos para concluir?). Si la medición refuta la premisa, se dice sin suavizarla.
9. ~~**Parte G (opcional).**~~ **Retirada (D10, 2026-11-30): no se hace.** El paso conserva su número para no mover los siguientes.
10. **Verificación.** `python manage.py test pedidos` → 514, `OK (expected failures=3)` [doc, 14-05]; `python manage.py check`; `python manage.py makemigrations --check --dry-run` → `No changes detected`; `git diff --stat` solo con `scripts/diagnostico/consultas_por_pagina.py` y documentos (criterio 7); revisar que ninguna tabla pegada tenga nombres, teléfonos, IP, cadenas de consulta ni montos.
11. **Registro y estado.** Iteración en `En revisión`; `registro-pendientes.md` (historial de una línea con enlace), `auditoria-tecnica.md` y `decisiones.md` si corresponde (no hay RDA nueva prevista).
12. **Resumen al desarrollador:** archivos, que **no hay despliegue ni respaldo previo**, y commit sugerido `Épica 5 - Iteración 05-00: …` en una sola línea de hasta 200 caracteres.

## Revisión de pantallas

**No aplica a la 05-00:** no cambia ninguna plantilla ni estilo, y la parte G (única que habría usado Playwright) se retiró (D10). Si en otra iteración se usa Playwright, rige `AGENTS.md` (sección 5) y `docs/operacion/pruebas.md`, sección 11 (RDA-025): solo `http://127.0.0.1:8001` y la base `manzagrafica_e2e`; la réplica (puerto 8000) y producción las ve siempre el desarrollador.

## Plan de retroceso

**No aplica: no hay despliegue.** No se cambia el código de la aplicación ni se escribe ningún dato en producción: las mediciones son lecturas de registros. El script es un archivo nuevo que ninguna parte de la aplicación importa; si no sirve, el desarrollador lo quita del repositorio. La réplica solo recibe sesiones y, a lo más, una fila de `HistorialBD`; se refresca cuando haga falta (`replica-local.md`, sección 9). Versión estable vigente de producción: `v14.4-fecha-entrega`.

## Cambio de esquema y clasificación

**Ninguno.** `python manage.py makemigrations --check --dry-run` debe responder `No changes detected`; si genera una migración, se detiene y se pregunta (`AGENTS.md`, sección 11). No hay `sqlmigrate` que clasificar.

## Regresiones que pasan a verde

**Ninguna.** Ninguna regresión de `test_regresiones.py` está asignada a la 05-00 y no se inventó ninguna. Las tres fallas esperadas de la suite (`OK (expected failures=3)`) son **R8** y **R9** (AUD-02-003, las corrige la 06-01) y **R15** (AUD-02-025, la corrige la 06-05) [código] `test_regresiones.py:262`, `:280` y `:390`: la 05-00 no les quita la marca.

**Aviso para la 05-02, no para esta iteración [inferido]:** `porcentaje_pagado` no se usa en ninguna plantilla ni vista (solo en `models.py:90-94` y en R15). Si la 05-02 lo convierte en anotación, debe reproducir el redondeo con `float` que R15 llama defecto, o dejar R15 como está; si lo corrige, R15 pasaría a «unexpected success» fuera de la 06-05. Lo más simple es no anotarlo. Se decide al redactar la 05-02.

## Criterios de aceptación

1. **Las tres vistas están fijadas** con el conteo de peticiones por ruta de `access.log` (tabla B de la evidencia), y la decisión consta en la bitácora y en `definicion-epica-05.md`. **Fuente:** evidencia partes A y B.
2. **Tabla de consultas de las siete pantallas** con N = 10 y 3N = 30, dos llamadas por pantalla, por tipo, con volumen y la conclusión «fijo» o «crece con las filas» de cada una; y la tabla de la réplica si el desarrollador la corrió (si no, «no medida» con la razón). **Fuente:** salida del script en la bitácora.
3. **Tasa de 499 y de `Broken pipe` y `SIGPIPE` por ruta**, con denominador, ventana (primera y última fecha) y desconexiones no atribuidas, o la declaración de que no se pudo medir y por qué. **La bitácora responde a la premisa** («se concentran en la ruta X» o «no hay evidencia de concentración») y dice si el número de eventos alcanza el umbral acordado (20, D9). **Fuente:** evidencia partes C. *(Respuesta del 2026-11-30: 16 < 20, no concluyente por ruta.)*
4. **`response-time` por ruta** de las siete pantallas (n, mediana, p95, máximo) con la cobertura del campo, o la declaración de que el campo no sirve. **Fuente:** evidencia parte C.
5. **Costo de una recarga:** número de arranques medidos (recarga o despliegue y arranque tras hibernación por separado, si se pudo distinguir), 502 y primeras respuestas, y la comparación con la cifra del 2026-10-27, con su salvedad de antigüedad. **Sin haber provocado ninguna recarga.** **Fuente:** evidencia parte D.
6. **`linea-base-produccion.md`, sección 10,** con las cifras de producción de 1, 3, 4 y 5 (fecha y fuente en cada fila) y la referencia a las consultas; sin datos personales (revisión del paso 10).
7. **Sin cambios** en `pedidos/`, `settings.py`, `requirements.txt`, `models.py`, migraciones ni `.claude/` (`git diff --stat`) **salvo `pedidos/tests/test_script_consultas.py`** (la prueba del script, pedida por el desarrollador el 2026-11-30; no toca código de la aplicación); suite ~~514~~ **525** (514 + las 11 pruebas del script), `OK (expected failures=3)`; `check` sin problemas; `makemigrations --check --dry-run` → `No changes detected`.
8. **Sin etiqueta ni despliegue.** `git describe --tags` en producción sigue en `v14.4-fecha-entrega` (lo confirma el desarrollador si hace falta).
9. `definicion-epica-05.md` y `registro-pendientes.md` alineados con lo medido; las notas en la auditoría sin cambiar estados.
10. ~~**La parte G, si se hace,** tiene su mecanismo elegido por el desarrollador, con consulta previa y sin tocar código desplegado; si no se hace, consta «no hecha» y no impide cerrar.~~ **No aplica: la parte G se retiró (D10, 2026-11-30).**

**Estado de los criterios al 2026-11-30, tras la réplica** (detalle y razones en [bitacora-05-00-replica](../../99_bitacora/epica-05-rendimiento/bitacora-05-00-replica.md)): **cumplidos** 1, 2 (fábrica y réplica; el panel de la réplica trae el defecto de la hora), 5 (falta la mediana de los arranques con clic) y 6; **parciales o pendientes** 3 (denominadores de la descarga de respaldo y de editar pedido; `Broken pipe` y `SIGPIPE` por ruta), 4 (n por ruta, cobertura de `response-time`, tiempo del detalle de pago, código de la respuesta de 5,51 s), 7 y 8 (verificación final con `git diff --stat`), 9 (faltan las notas de AUD-04-004, AUD-04-005 y AUD-01-008); **no aplica** 10. **La iteración sigue `En curso`.**

**Estado final de los criterios (noche del 2026-11-30), con el criterio 8 confirmado** ([bitacora-05-00-cierre](../../99_bitacora/epica-05-rendimiento/bitacora-05-00-cierre.md)): **1, 2, 6, 7, 8 y 9 cumplidos; 3, 4 y 5 cumplidos con límites declarados; 10 no aplica. La iteración está `Terminada`.** Límites: (3) `SIGPIPE` sin medir por ruta (63 aparte, no son parte de las 16) y la descarga de respaldo con 5 peticiones; (4) los tiempos del detalle de pago (3 respuestas) no se informaron y estadísticas de pagos (1) no tiene valor; el n de respuestas 200 **ya consta** (969, 884, 144, 62, 87, 3 y 1); (5) orden de término de `access.log`, mínimos en los 499, 6 arranques con clic sin peticiones y el caso de 56,8 s sin explicar. El «formulario de pago `GET` 7 y 1» **se resolvió**: 88 = 81 con pedido + 7 sin pedido, y la desconexión es de los 7. ~~Estado al cierre documental:~~ **Estado anterior (cierre documental, 2026-11-30)** ([bitacora-05-00](../../99_bitacora/epica-05-rendimiento/bitacora-05-00.md), «Criterios de aceptación»): **cumplidos** 1, 2, 6 y 9; **cumplidos con límites declarados** 3 (`SIGPIPE` sin medir por ruta; el «7 y 1» del formulario de pago no cuadra con las 88 y 1; la descarga de respaldo tiene 5 peticiones), 4 (cobertura 100 %; falta el n de respuestas 200 por ruta; estadísticas de pagos y detalle de pago sin valor) y 5 (35 arranques: 22 con clic, mediana 0,50 s; 13 solos, mediana 5,66 s de los 9 con espera visible, 6 de 13 fallaron al primer intento; orden de término de `access.log`); **7** según la verificación de la bitácora; **8 pendiente de la confirmación en producción**; **10 no aplica**. ~~Estado de la réplica: pendientes 3, 4, 5, 7, 8 y 9~~ La iteración queda `En revisión`.

**No son criterios:** reducir ninguna cifra (eso es de la 05-01 a 05-03), medir el navegador (08-01) ni cerrar AUD-04-005 completo.

## Evidencia que pedirá al desarrollador

Resumen; los comandos están en [evidencia-05-00](evidencia-05-rendimiento/evidencia-05-00.md). **Sin datos de clientes: solo conteos, horas, códigos y rutas con `<id>` en lugar del número; sin cadena de consulta y sin IP** (AUD-04-003).

| Parte | Qué se pide |
| :---- | :---------- |
| **A · Registros disponibles** | Archivos y fechas (A1); una muestra recortada de `access.log` y de `server.log` para fijar el formato (A2); cobertura de `response-time` (A3); líneas por día (A4). **Informada el 2026-11-30 solo en parte:** ventana 2026-10-28 a 2026-11-30; el resto, «No informado» |
| **B · Peticiones por ruta** | Ranking de rutas normalizadas (B1) y, por ruta, total, 499 y 5xx (B2): **fija las tres vistas**. **Informada el 2026-11-30** (totales y 499 de las siete pantallas; ranking y 5xx, no) |
| **C · Desconexiones y tiempo** | 499 con hora y ruta (C1); `Broken pipe` y `SIGPIPE` por día (C2) y, si la línea trae la ruta, por ruta (C3); `response-time` por ruta (C4); respuestas de más de 2 s (C5). **Informada el 2026-11-30 en resumen** |
| **D · Arranques** | `Starting uWSGI` y clics de recarga (D1); primeras respuestas y 502 en los 5 minutos siguientes (D2). **Informada el 2026-11-30 en resumen** (35 arranques) |
| **E · Réplica** | La tabla del script, modo réplica. **Pendiente** (el script no existe) |
| **F · CPU de las consolas** | El uso de CPU del Dashboard antes y después, como en la 00-01. ~~**Pendiente de dato (D11)**~~ **Informada el 2026-11-30 (corrección): 0 % antes y 5 % después, como tope (D11)** |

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
- **Un cambio en `pedidos/`** (por ejemplo, un middleware de medición) convertiría la 05-00 en un despliegue y mezclaría propósitos (RDA-007). La parte G, que habría sido la única en acercarse a esto, se retiró (D10).
- **El cliente de pruebas** usa el host `testserver`; si el modo réplica recibe un rechazo por `ALLOWED_HOSTS` o una redirección a HTTPS, se resuelve dentro del script (por ejemplo, con `setup_test_environment()`), sin tocar `settings.py` [inferido; se comprueba con una petición de prueba al ensayar].
- ~~**Playwright y la base `manzagrafica_e2e`** (parte G)~~ Retirado con la parte G (D10, 2026-11-30).
- **Cifras de producción resumidas:** el desarrollador entregó la evidencia A a D en resumen, sin las tablas crudas, y dos puntos no cuadraban entre sí. ~~(detalle de pedido de 2,2 s frente a «ninguna vista superó 2 s fuera de arranques sin clic»; arranques del 2026-10-27 frente a la ventana que empieza el 2026-10-28)~~ **El del detalle de pedido se resolvió el 2026-11-30**; sigue abierto el de los arranques del 2026-10-27 frente a la ventana que empieza el 2026-10-28. La 05-06 repite el método con datos pegados completos (`bitacora-05-00-produccion`, «Salvedades»).

## Archivos de la redacción

| Archivo | Cambio |
| :------ | :----- |
| `_planificacion/10_epicas/epica-05-rendimiento/iteracion-05-00-medicion-inicial-del-servidor.md` | Nuevo |
| `evidencia-05-rendimiento/evidencia-05-00.md` | Nuevo |
| `_planificacion/10_epicas/epica-05-rendimiento/definicion-epica-05.md` | Alineada (textos E1 a E5 y E7 del análisis; E6 como nota) |
| `_planificacion/00_producto/registro-pendientes.md` | 05-00 redactada, Pendiente; próximo hito; decisiones por tomar; historial |

## Archivos de la actualización del 2026-11-30 (evidencia A a D)

| Archivo | Cambio |
| :------ | :----- |
| `_planificacion/99_bitacora/epica-05-rendimiento/bitacora-05-00-produccion.md` | Nuevo: consolidación de las partes A a D, premisa, comparación con la referencia y salvedades |
| `evidencia-05-rendimiento/evidencia-05-00.md` | Partes A a D completadas; ~~parte F «pendiente de dato»~~ parte F informada (corrección del mismo día); siete pantallas |
| `_planificacion/00_producto/linea-base-produccion.md` | Sección 10 nueva (solo cifras de producción) |
| `_planificacion/10_epicas/epica-05-rendimiento/definicion-epica-05.md` | Tres vistas, siete pantallas, umbral, premisa y parte G retirada (E6 sin tocar) |
| Esta iteración | D8 a D11; siete pantallas; parte G retirada; pasos 2 a 4 hechos |
| `_planificacion/00_producto/auditoria-tecnica.md` | AUD-05-032 a AUD-05-035 y nota de origen; ningún estado existente cambia |
| `_planificacion/00_producto/registro-pendientes.md` | Iteración activa, próximo hito, pendientes, historial |
| `_planificacion/99_bitacora/epica-05-rendimiento/bitacora-05-00-correccion.md` | **Nuevo (corrección del mismo día):** corrige la evidencia A a D; estado `En curso` |

## Archivos del cierre (2026-11-30, noche)

| Archivo | Cambio |
| :------ | :----- |
| `_planificacion/99_bitacora/epica-05-rendimiento/bitacora-05-00-cierre.md` | **Nuevo:** cierre y paso a `Terminada`; criterio 8, re-corrida de B1, formulario de pago, n de respuestas 200 y nota de 3.568 y 3.518. `bitacora-05-00.md` no se edita |
| `evidencia-05-rendimiento/evidencia-05-00.md`, `linea-base-produccion.md`, `auditoria-tecnica.md`, `definicion-epica-05.md`, `registro-pendientes.md` y esta iteración | Estado y cifras corregidas |

## Archivos del paso 7 (2026-11-30, réplica)

| Archivo | Cambio |
| :------ | :----- |
| `_planificacion/99_bitacora/epica-05-rendimiento/consultas-replica-05-00.txt` | Nuevo, del desarrollador: salida cruda del modo réplica, solo cifras |
| `_planificacion/99_bitacora/epica-05-rendimiento/bitacora-05-00-replica.md` | Nuevo: análisis de la réplica, comparación con fábrica, revisión del código del formulario de pago, cruce con la auditoría y estado de los criterios |
| `evidencia-05-rendimiento/evidencia-05-00.md` | Parte E informada |
| Esta iteración y `registro-pendientes.md` | Paso 7 hecho; estado de los criterios |

## Archivos de los pasos 5 y 6 (2026-11-30, script y modo fábrica)

| Archivo | Cambio |
| :------ | :----- |
| `scripts/diagnostico/consultas_por_pagina.py` | **Nuevo:** modo fábrica y modo `--replica`; solo `argparse`, `django.test.Client` y `CaptureQueriesContext` |
| `pedidos/tests/test_script_consultas.py` | **Nuevo:** negativa de `--replica`, funciones puras y aviso del panel (11 pruebas). Es el único cambio bajo `pedidos/` y no toca código de la aplicación |
| `_planificacion/99_bitacora/epica-05-rendimiento/bitacora-05-00-fabrica.md` | **Nuevo:** cifras del modo fábrica, comparación con las estimaciones y notas para la 05-02 |
| `_planificacion/99_bitacora/epica-05-rendimiento/consultas-fabrica-05-00.txt` | **Nuevo:** salida cruda del script (`--salida`), solo cifras |
| `evidencia-05-rendimiento/evidencia-05-00.md` | Parte E: comando de la réplica y cifras de fábrica |
| `_planificacion/00_producto/registro-pendientes.md` | Iteración activa, próximo hito, pendientes e historial |
