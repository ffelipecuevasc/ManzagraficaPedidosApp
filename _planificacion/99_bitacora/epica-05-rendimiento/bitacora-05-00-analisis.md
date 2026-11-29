# Bitácora 05-00 · Análisis previo (medición inicial del servidor)

- **Fecha:** 2026-11-28
- **Agente:** Claude Code (Sonnet 5.5)
- **Estado final:** En revisión (análisis documental; la iteración **no está redactada**)
- **Estado de la iteración 05-00:** en análisis. **Solo documentos:** sin código, migraciones, pruebas, commit, etiqueta ni consultas a bases o servidor. No se leyó ningún respaldo ni `.env`. No se ejecutó ningún comando contra la réplica ni contra producción.
- **Base:** `main` en `679e810` (confirmado con `git log`, árbol limpio al empezar) [doc].
- **Rótulos:** **[doc]** lo dice un documento; **[código]** leído en el repositorio; **[dicho]** lo informó el desarrollador el 2026-11-28; **[inferido]** conclusión mía, no comprobada; `PENDIENTE_DESARROLLADOR` no consta y no lo inventé.
- **Alcance de este archivo:** es el único archivo que creé. No actualicé `registro-pendientes.md`, `definicion-epica-05.md`, `auditoria-tecnica.md` ni `decisiones.md` (instrucción del desarrollador). Los textos corregidos de la sección 5 son propuestas.

## Decisiones de partida [dicho, 2026-11-28]

1. **Consultas sin dependencia nueva:** se cuentan con `assertNumQueries` y `CaptureQueriesContext` de Django; `requirements.txt` no se toca.
2. **La 05-06 se cierra con la medición del día 0 y la lectura a demanda** (RDA-021). Las «dos semanas de registro» quedan superadas y pasan a seguimiento opcional en la 13-03.
3. **Los tiempos reales se miden en la réplica (puerto 8000) o con `server.log`.** Playwright MCP solo cuenta consultas y revisa pantallas (RDA-025).

## Resumen

| # | Conclusión | Rótulo |
| :- | :--------- | :----- |
| 1 | La premisa «desconexiones concentradas en el listado de pedidos» **no tiene respaldo en ningún documento**. Nace en un párrafo del plan, sin cifras. Todo conteo medido es **por día o por archivo**, nunca por ruta. La única evidencia por ruta (3 casos) apunta a `GET /`, al cambio de estado y a la descarga del respaldo, **ninguno al listado** | [doc] |
| 2 | Sí hay método para medir desconexiones por ruta: `access.log` trae ruta, código (499 = el navegador cerró) y `response-time`; `server.log` trae `Broken pipe` y `SIGPIPE`. Se cruzan por el segundo. Nunca se hizo | [doc], [inferido] el cruce a escala |
| 3 | **Ningún documento nombra «las tres vistas más usadas»** y no hay conteo de accesos por ruta. Propongo una lista de trabajo y un conteo de solo lectura que la confirme | `PENDIENTE_DESARROLLADOR` |
| 4 | El listado de pedidos y el tablero semanal **no usan** las propiedades que consultan por fila. Los N+1 reales están en `estadisticas_pagos`, el detalle de pedido, el detalle y el formulario de pago, y el admin. `porcentaje_pagado` no se usa en ninguna plantilla ni vista | [código] |
| 5 | Método de consultas: `CaptureQueriesContext` con el cliente de pruebas, con **dos volúmenes** (como la 14-01) y, aparte, sobre la réplica. Tiempo: `response-time` de `access.log` en producción; réplica solo como comparación relativa. **No encontré cómo Playwright cuenta consultas sin tocar `settings.py` o agregar código** | [código], [inferido] |
| 6 | Costo de recarga: cifra de referencia de solo **2 recargas** del 2026-10-27, anterior a la 04-07 (`nh3`) y a la 04-09. Cada despliegue posterior dejó un arranque en el registro: se puede medir sin provocar recargas | [doc], [inferido] |
| 7 | Tres textos de la definición contradicen las decisiones del 2026-11-28 o los datos (herramienta de diagnóstico, «dos semanas», premisa). Texto corregido en la sección 5 | [doc] |
| 8 | **Ninguna regresión pasa a verde en la 05-00.** Las tres fallas esperadas (R8, R9 y R15) son de la 06-01 y la 06-05 | [código] |
| 9 | Siete decisiones para el desarrollador (sección 7), con la opción recomendada primero | — |

## A. La premisa «desconexiones concentradas en el listado de pedidos»

### A.1 De dónde sale

- **Origen:** un párrafo del plan, `plan-de-trabajo.md:440` («El registro muestra desconexiones concentradas de forma abrumadora en la ruta de listado de pedidos. Una parte corresponde a arranque en frío; el resto ocurre con el proceso ya caliente, lo que apunta a que la página tarda lo suficiente como para que el usuario recargue o navegue antes de recibirla») [doc]. No trae cifra, fecha, periodo ni fuente.
- **Copias:** `definicion-epica-05.md:5` (objetivo), `:11` (alcance 1), `:44` (criterio de término) y `plan-de-trabajo.md:497` («patrón dominante») [doc]. No hay otra mención en toda la planificación (búsqueda de «listado de pedidos» junto a «Broken pipe», «SIGPIPE» o «desconexión»: solo esos dos archivos) [doc].
- **Cronología [inferido]:** el plan es anterior a la línea base de producción (2026-10-20) y a la Auditoría 04 (2026-10-27). La frase parece una lectura del registro hecha antes de medir, no un resultado.

### A.2 Qué respaldo tiene

| Dato | Lo que consta | Rótulo |
| :--- | :------------ | :----- |
| Conteo de `Broken pipe` y `SIGPIPE` | **Por día** (7 días) y **por archivo** (89 días): 39 `Broken pipe`, 152 `SIGPIPE` o cerrado, 0 `write error` (2026-07-23 a 2026-10-20) | [doc] `linea-base-produccion.md:150-155` |
| Método con que se contó | `contar_logs` cuenta líneas por archivo con `awk`; el patrón no distingue ruta. El propio plan de 00-01 dice que el patrón «no está verificado contra producción» | [doc] `evidencia-00-01.md:118-139`, `bitacora-00-01.md:51` |
| Conteo por ruta | **No existe.** Ni en la línea base, ni en las evidencias 00-05, 00-06, 01-06, 01-09 y 03-05, ni en las bitácoras | [doc] |
| Tasa posterior | 0,69 `Broken pipe` por día y 2,1 `SIGPIPE` por día (2026-10-24 a 2026-11-18, 26 días): sobre la base de 0,44 por día, sin umbral y sin causa | [doc] `evidencia-00-06.md:291-306` |
| Casos con ruta conocida | 3 de las 8 líneas `OSError: write error`: `GET /` (2026-11-03 11:22:59), `GET /pedido/<id>/cambiar/<estado>/` (2026-11-03 18:58:48) y `GET /base_datos/respaldar_bd/accion/` (2026-11-04 00:12:39, con un 499). Las otras 5 sin ruta | [doc] `auditoria-tecnica.md:237` |
| Causas ya explicadas | La descarga del respaldo (`location.reload()` a los 2 s, AUD-03-002, corregida por la 04-01) y el cambio de estado por GET (AUD-02-006, parte GET, resuelta en la 04-01: hoy exige POST) | [doc] |

**Lectura [inferido]:**

- Con 39 `Broken pipe` en 89 días (unos 0,5 por día), «concentradas de forma abrumadora» no se puede sostener ni refutar con estos números. Son pocos eventos: el ruido es del mismo tamaño que cualquier diferencia que busque la 05-06.
- Los 3 casos con ruta **no son el listado**. Dos de ellos ya tienen corrección desplegada.
- La Auditoría 04 mide el tiempo de respuesta: de **0,03 a 1,13 s** fuera de las recargas (2026-10-27) [doc] `auditoria-tecnica.md:205`. Un listado que no pasa de ~1 s no encaja con «la página tarda lo suficiente como para que el usuario recargue».
- **«0 en 89 días» vale solo para `write error`** [doc]. Hubo 39 `Broken pipe` y 152 `SIGPIPE` en ese periodo; no se debe usar el 0 como señal de «sin desconexiones».
- Desde el 2026-10-23 aparece `write error` (AUD-04-004) [doc]: la línea base de ese patrón ya no sirve como cero.

### A.3 Método que sí podría medir desconexiones por ruta

Todo es de solo lectura sobre los registros de PythonAnywhere. **Lo ejecuta el desarrollador** (`AGENTS.md`, sección 6) con un comando que yo dejaría en `evidencia-05-00.md`.

1. **`access.log` (UTC):** cada línea trae método, ruta, código, bytes y `response-time=` [doc: `evidencia-03-05.md:598`, `definicion-epica-13.md:26`]. Un **499** es una desconexión del navegador contada por ruta; un 502 es un reinicio [doc]. Contar `499` por ruta normalizada (`/N/` en lugar del número, **sin cadena de consulta**, AUD-04-003) y dividir por las peticiones de esa ruta da una **tasa por ruta**, más honesta que el conteo absoluto.
2. **`server.log` (hora de Chile):** `Broken pipe` y `SIGPIPE` con el instante en segundos. Se cruza con el 499 del mismo segundo (UTC menos 3 horas; el método ya se usó en `auditoria-tecnica.md:237`) [doc]. Si la línea de uWSGI trae la ruta, se cuenta directamente; **la línea real de `Broken pipe` no está registrada en ningún documento** (solo su prefijo `uwsgi_response_write_headers_do()`) [doc], así que eso queda por ver.
3. **Denominador:** las peticiones por ruta de la misma ventana. Sin él, la ruta más usada siempre parece la más «desconectada».
4. **Excluir** los primeros 60 s tras cada `Starting uWSGI` (regla de `evidencia-03-05.md:606`, «lectura del agente») y contar aparte los 502.
5. **Ventana:** la que conserven los archivos rotados. La línea base llegó a 89 días; no consta cuánto queda hoy. `PENDIENTE_DESARROLLADOR`: ventana disponible.
6. **Costo de CPU:** la cuota de las consolas es de 100 s diarios; el panel marcó 3,13 s tras `linea_base.sh` y 5,11 s acumulados tras el guion SQL [doc] `linea-base-produccion.md:140`. Un recorrido de `zcat` por todos los archivos cuesta lo mismo que el de la 00-01: caben, pero conviene correrlo una sola vez y en un solo comando.

**Riesgo del método:** sin cadena de consulta no hay datos personales; con ella sí (AUD-04-003). El comando debe cortar en `?` antes de contar. Los resultados que se pegan son conteos y rutas con `N`, sin IP.

## B. Qué medir en la 05-00

### B.1 «Las tres vistas más usadas»

**No hay evidencia de uso por ruta** (no se contó nunca) `PENDIENTE_DESARROLLADOR`. Lo que sí consta:

| Evidencia | Dato | Rótulo |
| :-------- | :--- | :----- |
| Pantallas que se revisan en cada despliegue | Acceso, panel, listado de pedidos y detalle de un pedido (`despliegue.md`, 3.7; `evidencia-01-06.md:345`; `evidencia-01-09.md:176`). Es una lista de **verificación**, no de uso | [doc] |
| «Tablero más usado» | El plan y el producto dicen que Trabajo Semanal «demostró su valor» y es el «tablero más usado» (`plan-de-trabajo.md:688`). Es una afirmación del desarrollador, sin conteo | [doc] |
| Pantalla de entrada | `/` es la ruta tras el acceso (`urls.py:9`, `next` del login) | [código] |
| Épica 08 | Usa la misma frase («las tres vistas») para 08-01 y 08-09 (`definicion-epica-08.md:17` y `:87`) | [doc] |

**Propuesta de lista de trabajo (hasta que el conteo la confirme)**, `PENDIENTE_DESARROLLADOR`:

1. **Panel** `/` (`dashboard`).
2. **Listado de pedidos** `/pedidos/lista/` (`lista_pedidos`): la premisa de la épica y una de las pantallas verificadas.
3. **Trabajo semanal** `/pedidos/trabajo-semanal/` (`trabajo_semanal`): «el tablero más usado».

**Confirmación:** un conteo de solo lectura de `access.log` por ruta normalizada (excluir `/static/`, `/media/`, `/accounts/login/`, `/robots.txt`, `/favicon.ico`, y todo `POST`), con la tasa de 499 y el `response-time` mediano de cada una. Es el mismo recorrido de la sección A.3; no cuesta un pedido más. **La lista debe fijarse una sola vez**: la 08-01, la 05-06 y la 08-09 la reutilizan, y cambiarla entre 05-00 y 05-06 rompe la comparación.

### B.2 Cuántas consultas hace cada pantalla hoy (lectura del código, no medido)

Base por petición: sesión y usuario (`login_required`) = **2** consultas [inferido]. No leí `limite_acceso.py` ni `base.html`: si el middleware o la plantilla base suman consultas, todas las filas suben igual.

| Pantalla | Qué consulta | Estimación | Rótulo |
| :------- | :----------- | :--------- | :----- |
| Panel `/` (`views.py:75-183`) | `HistorialBD.objects.filter(fecha_registro__date=…).exists()` (`utils.py:322`); un `aggregate` de 6 conteos; `top_clientes` (1, queda en caché). **La primera visita del día además calcula el peso de la base, 4 conteos y un `INSERT`** (`utils.py:326-340`) | 5 en visitas normales; más y con escritura en la primera del día | [código] estructura; [inferido] el número |
| Listado de pedidos `/pedidos/lista/` (`:443-513`) | `aggregate` de 4 conteos, `count` del paginador, 10 filas con `select_related('cliente')`. **La plantilla recorre solo `pedido.cliente`** (`pedido_list.html:162`); no usa `saldo_pendiente`, `total_pagado_real` ni `porcentaje_pagado` | 5, **fijo respecto de las filas** | [código] |
| Trabajo semanal (`:775-834`) | `criticos`, `urgentes`, `activos` (con `len`), `peak_data`, y **`normales.count` (`trabajo_semanal.html:219`) antes de recorrer `normales` (`:238`)**: un `COUNT` más una consulta, porque ese queryset aún no se evaluó. `criticos.count` y `urgentes.count` usan la caché (ya pasaron por `len`) | 8, fijo | [código] estructura; [inferido] el número |
| Detalle de pedido `/<id>/` (`:420-423`) | `get_object_or_404`, `cliente`, `items.all`, `pagos.all`, y **3 propiedades** (`pedido_detail.html:273`, `:296`, `:302`: cada una abre un `aggregate`) | 9, fijo | [código] estructura; [inferido] el número |
| **Estadísticas de pagos** `/pagos/estadisticas/` (`:1701-1799`) | 4 consultas fijas (KPIs, activos, deudores, ingresos del mes) **más, por cada deudor, `pedido.saldo_pendiente` en `estadisticas_pagos.html:233` y otra vez en `:253` si el cliente tiene WhatsApp**: de N a 2N consultas. La anotación `saldo_db` ya viene en `deudores_list` y la plantilla no la usa | 6 + (N a 2N) | [código]; N = nº de deudores `PENDIENTE_DESARROLLADOR` (medir) |
| Detalle de pago (`pago_detail.html:149`, `:151`, `:154`) | 3 llamadas a `pago.pedido.saldo_pendiente`, cada una con su `aggregate` | 7 aprox., fijo | [código]; [inferido] el número |
| Formulario de pago (`pago_form.html:47`, `views.py:1594`) | `saldo_pendiente` 2 veces | fijo | [código] |
| `actualizar_estado_pago_pedido` (`views.py:194` y `:196`) | 2 `aggregate`; es una escritura, no una página | — | [código] |
| **Admin de pedidos** (`admin.py:17`) | `list_display` incluye `saldo_pendiente`; `list_per_page = 20` | 20 consultas por página más las fijas; solo superusuarios | [código]; [inferido] el efecto |

**Qué cambia respecto de la definición de la épica [código]:**

- `definicion-epica-05.md:13` lista como destino de 05-02 «listados, detalle de pedido, trabajo semanal, detalle de pago y panel financiero». **El listado de pedidos y el trabajo semanal no usan las propiedades**: no hay nada que anotar en ellos. Faltan en la lista el formulario de pago, `actualizar_estado_pago_pedido` y el admin.
- **`porcentaje_pagado` no aparece en ninguna plantilla ni vista** (solo en `models.py:90-94` y en la prueba R15). Anotarla no mejora ninguna pantalla hoy.
- `/pagos/ingresar/` y `/pagos/editar/<pk>/` ya se corrigieron en la 14-01 (de 9 a 36 consultas con 3 a 30 pedidos, y ahora fijas) [doc] `bitacora-14-01.md:39-44`. La réplica (994 pedidos entonces) no se midió.

**Qué propongo medir en la 05-00:** las tres vistas de la lista de trabajo **más**, como «complementarias con N+1 conocido», `estadisticas_pagos` y el detalle de pedido (los dos puntos donde la 05-02 prevé anotaciones). El script es el mismo; la regla 12 de `AGENTS.md` pide «antes y después» en cada optimización, y sin un «antes» tomado ahora la 05-02 tendría que improvisarlo. El detalle de pago, el formulario de pago y el admin los puede medir la propia 05-02 (alcance menor). Decisión 3 de la sección 7.

## C. Método de medición

### C.1 Consultas por página (`CaptureQueriesContext` y `assertNumQueries`)

**Precedentes en el repositorio [código]:** `CaptureQueriesContext` y `assertNumQueries` ya se usan en `test_admin_eventos.py:106` y `:114`, `test_duplicar_items.py:171`, `test_eliminar_pedido.py:201-212` y `test_eventos.py:19` y `:67`. La 14-01 midió con **3 y con 30 pedidos** para demostrar si la cuenta crece con las filas [doc] `bitacora-14-01.md:39`. No hay que instalar nada.

**Dos mediciones distintas, con dos propósitos:**

| # | Dónde | Datos | Para qué | Rótulo |
| :- | :---- | :---- | :------- | :----- |
| C1a | Prueba o script con el cliente de pruebas de Django, base de pruebas en MySQL | Datos de fábrica con **N y 3N filas** (por ejemplo 10 y 30 pedidos con pagos) | Demostrar **si la cuenta crece con las filas** y dejar el número exacto de consultas fijas. Es la cifra reproducible | [código] |
| C1b | Script contra la **réplica** (`manzagrafica_replica`, `DB_NAME` solo en la sesión), con una cuenta de la réplica y GET | Volumen real (unos mil pedidos) | Contar con los datos reales: nº de deudores, filas por página, caminos de «primera visita del día» | [inferido] |

**Reglas del método** (para que la 05-06 pueda repetirlo):

1. Cada vista se llama **dos veces** y se informa la segunda (la primera puede incluir el `INSERT` diario del panel, la apertura de la sesión o cachés de plantilla). La primera se anota aparte.
2. Se informa el número total y el de **consultas por tipo** (`SELECT`, `INSERT`, `UPDATE`) sin copiar el SQL con valores: solo el conteo y, a lo más, la forma de la consulta.
3. Se anota el **volumen** (filas del conjunto, página, nº de deudores) junto a cada cifra: sin él, la comparación 05-00 contra 05-06 no sirve cuando crezca la base.
4. Si el script se queda en el repositorio, va en `scripts/diagnostico/` (permitido sin consulta). Si son pruebas, en `pedidos/tests/` y corren contra MySQL.
5. **No fijar con `assertNumQueries` los números actuales de las vistas con N+1** en la 05-00: congelaría el defecto como «correcto». Los guardianes (la cuenta no crece con las filas) nacen **fallando** en la 05-02, como exige la regla 15. Decisión 4 de la sección 7.

**Playwright MCP y el conteo de consultas [inferido, a confirmar]:** el servidor de pruebas (`runserver` en 8001, base `manzagrafica_e2e`) responde HTML; el navegador **no ve el SQL**. Para contar consultas desde ahí haría falta un registro de `django.db.backends` (solo con `DEBUG=True` y el `LOGGING` actual quita los manejadores, `settings.py:345`), una cabecera de depuración o una barra de herramientas: todo cambia `settings.py` o agrega código o dependencias, y el hook de 8001 solo permite el arranque con la base inventada. **No encontré un camino sin consulta previa.** Propuesta: leer la decisión 3 como «Playwright revisa pantallas; las consultas las cuenta `CaptureQueriesContext`». Decisión 5.

### C.2 Tiempo de respuesta

| Fuente | Qué mide | Cómo | Límite | Rótulo |
| :----- | :------- | :--- | :----- | :----- |
| `access.log` de producción (`response-time=`) | Tiempo de respuesta real del servidor, por ruta y por código | Mediana, p95 y máximo por ruta normalizada, excluyendo los primeros 60 s tras cada `Starting uWSGI` y contando 502 aparte. Unidad: segundos (consta que las pruebas del día 0 de la 03-05 salieron de ahí: «de 2,7 a 8,0 s») | `evidencia-03-05.md:607` avisa que el formato «no está documentado ni se probó contra el archivo real» y que `con_response_time` no se informó: **la cobertura del campo es un dato por confirmar** | [doc] |
| Réplica (puerto 8000) con `perf_counter` y el cliente de pruebas | Tiempo de Python + MySQL en la máquina del desarrollador | 10 repeticiones por vista, se descarta la primera, se informa mediana y máximo. Sirve para la **diferencia antes/después**, no como valor de producción (hardware, Docker, un solo núcleo en PythonAnywhere) | No es producción | [inferido] |
| `server.log` (hora de Chile) | Arranques (`Starting uWSGI`) y errores | Conteo de arranques en la ventana, cruzado con `access.log` para el costo de recarga (sección D) | Dos husos horarios (UTC y Chile) | [doc] |

**Playwright no mide tiempo** (decisión 3) y no hay barra de tiempo en el navegador del agente. La métrica del navegador (primer contenido pintado, peso, peticiones) es de la 08-01 [doc].

### C.3 Qué cifras van a `linea-base-produccion.md` y cuáles no

El archivo guarda «cifras reales de producción» con fecha y fuente, sin datos personales (`linea-base-produccion.md:3`).

| Va a la línea base (sección nueva «10. Rendimiento del servidor», con la misma tabla Métrica · Valor · Fecha · Fuente) | No va a la línea base (queda en la bitácora de la 05-00) |
| :--- | :--- |
| `response-time` mediano, p95 y máximo por ruta de la lista de trabajo, con peticiones y ventana (de `access.log`) | Tiempos medidos en la réplica: son del equipo del desarrollador, no de producción |
| Tasa de 499 y de `Broken pipe` por ruta, con denominador y ventana | Consultas medidas con filas de fábrica (C1a): son del método, no de producción |
| Conteo de arranques (`Starting uWSGI`) y costo de recarga (sección D) | Consultas de la réplica (C1b): se pueden citar en la bitácora, **marcadas «réplica»**, con la fecha del volcado (2026-11-27, `replica-local.md:239`) |
| Nº de deudores y de pedidos de la página (conteos de producción, si el desarrollador los entrega) | Cualquier ruta con cadena de consulta, IP, nombre o monto de cliente (`AGENTS.md`, 7.4) |
| Peticiones por ruta de la ventana (el ranking de la sección B.1) | Métricas del navegador (08-01) |

Las consultas por página no son una cifra de producción: son una propiedad del código con un volumen dado. Propongo **tabla propia** en la bitácora de la 05-00 y una **referencia** en la línea base («consultas por página: ver bitácora 05-00»), para que la 05-06 compare contra ellas con el método de C.1. Decisión 4.

## D. Costo de una recarga (AUD-04-002 y AUD-04-005)

**Cifra de referencia [doc]** (no hallazgo abierto: AUD-04-002 se cerró por decisión del 2026-11-27, `auditoria-tecnica.md:319`):

| Medida | Valor | Fuente |
| :----- | :---- | :----- |
| Respuestas 502 por recarga | unos 10 s | `auditoria-tecnica.md:212` |
| Arranque | unos 8 s | `auditoria-tecnica.md:212` |
| Primera respuesta tras la recarga | de 5,6 a 9 s (14:35 y 14:42 del 2026-10-27) | `auditoria-tecnica.md:215` |
| Resto del día | de 0,03 a 1,13 s | `auditoria-tecnica.md:215` |

**Salvedades [doc, inferido]:**

- Son **2 recargas** de un solo día: no hay variación ni percentil.
- Son **posteriores** a la 00-06 (desplegada el 2026-10-23: `pedidos.urls` bajó de 1.029 ms a 26 ms en local, `evidencia-00-06.md:56`) y **anteriores** a la 04-05 (`CONN_HEALTH_CHECKS`), a la 04-07 (`nh3==0.3.8`), a la 04-09 (middleware de CSP) y a la 14-04. Sirven como «antes» de la 05-01, **no** como estado actual.
- AUD-04-005 sigue **Abierto** y su acción nombra la 05-00 («Documentar el costo de una recarga») [doc]. Tras la 05-00 queda abierta la mitad que no es del servidor (los «10 s» percibidos fuera de las recargas: 08-01).

**Cómo medirlo sin provocar recargas [inferido]:** cada despliegue deja un `Starting uWSGI` en `server.log` (el registro de pendientes anota la hora de cada Reload) [doc]. Para cada arranque de la ventana: (a) la hora (Chile; sumar 3 h para `access.log`); (b) cuántos `502` hay hasta la primera respuesta 200; (c) el `response-time` de las primeras 3 respuestas. Eso da una **muestra mayor que 2** (cuántos arranques conserva la ventana: `PENDIENTE_DESARROLLADOR`). Hay que separar los arranques por **recarga o despliegue** de los **posteriores a una hibernación** (AUD-01-016, punto 3), que también escriben `Starting uWSGI`: no consta cómo distinguirlos en la línea y es parte de lo que la evidencia debe resolver.

**No recomiendo** provocar una recarga para medirla: es una acción en producción, deja ~10 s de 502 y puede perder un POST en ese lapso (`auditoria-tecnica.md:212`). Decisión 6.

**Para la 05-01:** el costo de recarga actual (por mediana) es el «antes»; el «después» sale de los despliegues siguientes a la 05-01. Ningún cambio de la 05-00 lo altera.

## E. Contradicciones entre la definición y las decisiones

La definición se **conserva sin editar** (instrucción). Los textos corregidos son propuestas para cuando el desarrollador autorice editar `definicion-epica-05.md` (el archivo no es protegido; el cambio es del cierre del análisis).

| # | Dónde | Texto actual | Contradicción | Texto propuesto |
| :- | :---- | :----------- | :------------ | :-------------- |
| E1 | `definicion-epica-05.md:37` («Decisiones de la épica») y `:13` (alcance 3); `plan-de-trabajo.md:458` | «Instalar la herramienta de diagnóstico de consultas **solo como dependencia de desarrollo**, con consulta y sin que llegue a producción.» / «con una herramienta de diagnóstico de consultas en local» | Decisión 1 [dicho]: **sin dependencia nueva**. Además, hoy no existe una dependencia «solo de desarrollo»: `requirements.txt` es lo que instala producción (`AGENTS.md`, regla 16) y toda dependencia nueva exige consulta (sección 6) | «Contar consultas con `assertNumQueries` y `CaptureQueriesContext` de Django (2026-11-28, decisión del desarrollador). No se instala ninguna herramienta y `requirements.txt` no cambia.» En alcance 3: «…midiendo consultas antes y después con `CaptureQueriesContext`.» |
| E2 | `definicion-epica-05.md:16` (alcance 6) y `:44` (criterio de término) | «…más dos semanas del registro del servidor.» / «Dos semanas de registro del servidor con menos desconexiones en el listado de pedidos que la medición de 05-00.» | Decisión 2 [dicho] y RDA-021 (sin esperas): la 05-06 se cierra con el día 0 y la lectura a demanda. Además, 2 semanas a ~0,5 `Broken pipe` por día son **unos 7 eventos**: no distinguen una mejora del azar | Alcance 6: «Medición final (05-06): repetir la medición de 05-00 con el mismo método y comparar, con la lectura del registro del servidor del día 0 del despliegue y lecturas a demanda (RDA-021). El seguimiento de la tendencia pasa a la 13-03, opcional.» Criterio: «Reducción medida, comparada con 05-00, del número de consultas por página y del tiempo de respuesta (`response-time`) en las tres vistas, con la tasa de 499 por ruta no mayor que la de 05-00 en la lectura del día 0.» |
| E3 | `definicion-epica-05.md:5` (objetivo), `:11` (alcance 1) y `:44` (criterio) | «…desconexiones concentradas en el listado de pedidos. La desconexión es el síntoma, no la enfermedad.» / «…más el conteo de desconexiones del listado de pedidos en el registro de uWSGI.» | Premisa A: sin respaldo (sección A). Los 3 casos con ruta no son el listado y el tiempo del servidor fuera de las recargas es de 0,03 a 1,13 s | Objetivo: «reducir el tiempo de respuesta del servidor y el número de consultas por página en las vistas más usadas. Las desconexiones se miden por ruta para comprobar si se concentran en alguna; hoy no hay evidencia de que lo hagan en el listado de pedidos.» Alcance 1: «…más la tasa de 499 y de `Broken pipe` **por ruta** (`access.log` y `server.log`), con su denominador.» |
| E4 | `definicion-epica-05.md:15` (alcance 5) y `:30` | «Costo de una recarga (05-00, AUD-04-002 y AUD-04-005…)» | AUD-04-002 está cerrado desde el 2026-11-27 (sin acción nueva) | «Costo de una recarga (05-00, AUD-04-005): cifra de referencia; AUD-04-002 se cerró el 2026-11-27 y no se reabre.» |
| E5 | `definicion-epica-05.md:11` y `:43` | «las tres vistas más usadas» | Ningún documento las nombra; no hay conteo por ruta | «Las tres vistas se fijan en la 05-00 con el conteo de accesos por ruta de `access.log` y no cambian hasta la 05-06.» |
| E6 | `definicion-epica-05.md:13` (alcance 3) | «…listados, detalle de pedido, trabajo semanal, detalle de pago y panel financiero» | Los listados y el trabajo semanal no usan las propiedades; `porcentaje_pagado` no se usa; faltan el formulario de pago y el admin (sección B.2) | Se corrige al redactar la 05-02, con la auditoría de la sección B.2. No cambia la 05-00 |
| E7 | `definicion-epica-05.md:3` y `:7` | «Estado: Pendiente», «Última revisión: 2026-10-27» | La épica es posterior al cierre de la Épica 04 (2026-11-27) y a la 14-05; el registro dice que «la define el desarrollador» | Actualizar al iniciarla |

**Otras tensiones sin contradicción directa:**

- **13-03:** `definicion-epica-13.md:36-38` ya prevé la guía de lectura de `access.log` y de las desconexiones, pero **no** el «seguimiento opcional de las dos semanas» de la decisión 2. Anotarlo cuando se redacte la 13-03 [doc].
- **RDA-021, riesgo conocido:** un problema posterior solo se ve «si el usuario lo reporta o por lectura a demanda» [doc]. La 05-06 hereda ese límite: dice qué tasa tuvo el día 0, no qué pasará después.
- **Épica 08 (08-01):** las «tres vistas» y el «mismo método» deben coincidir con los de la 05-00 [doc]. Si la lista cambia, cambia en las dos.

## F. Riesgos, regresiones y decisiones

### F.1 Riesgos

| # | Riesgo | Mitigación propuesta | Rótulo |
| :- | :----- | :------------------- | :----- |
| R1 | La medición por ruta **puede refutar la premisa** y dejar la épica sin su causa declarada | Es un resultado válido: la 05-00 existe para saberlo. Se reformula el objetivo (E3) y la 05-02 y la 05-03 siguen justificadas por sus propias cifras | [inferido] |
| R2 | **Pocos eventos** (≈0,5 `Broken pipe` por día): cualquier tasa por ruta es ruido si la ruta tiene pocas peticiones | Informar siempre el denominador y no concluir con menos de un mínimo de eventos que fija la iteración | [inferido] |
| R3 | **La ventana de logs** puede ser corta o irregular (los archivos rotan sin regla fija, `linea-base-produccion.md:146`) | Pedir la lista de archivos con su fecha de modificación antes del recorrido | [doc] |
| R4 | **`response-time` sin verificar** en cobertura y formato (`evidencia-03-05.md:607`) | Un primer paso de la evidencia: `tail -n 1` recortado y conteo de líneas con y sin el campo | [doc] |
| R5 | **Datos personales**: la cadena de consulta de las búsquedas y la IP están en `access.log` (AUD-04-003) | Cortar en `?`, no copiar líneas crudas, pegar solo conteos | [doc] |
| R6 | **Cuota de CPU** de 100 s por día para las consolas | Un solo recorrido; ejecutar al día siguiente si el día va justo, como en la 00-06 | [doc] |
| R7 | El panel **escribe** en la primera visita del día (`INSERT` en `HistorialBD`, con `fecha_registro__date` en UTC, AUD-01-006 abierta) | Medir la primera y la segunda por separado; la réplica se modifica (una fila), el cambio es local. No usar el panel de producción para medir | [código] |
| R8 | El **volumen cambia** entre 05-00 y 05-06 (870 pedidos el 2026-10-20 y 1.051 el 2026-11-27) | Anotar el volumen junto a cada cifra y comparar la **forma** (fijo o creciente con las filas), no solo el total | [doc] |
| R9 | **Réplica antigua:** el volcado es del 2026-11-27 y la réplica trae las migraciones 0010 a 0012 del ensayo de la 14-04 | Aceptable: las pantallas medidas no dependen de esos cambios. Refrescar solo si el desarrollador lo pide | [doc] |
| R10 | **Un cambio de la 05-00 en el código de la aplicación** (por ejemplo, un middleware de medición) la convertiría en un despliegue y mezclaría propósitos (RDA-007) | La 05-00 no toca `pedidos/` salvo, a lo más, pruebas y `scripts/diagnostico/` | [inferido] |
| R11 | Medir con **datos de fábrica** subestima el costo real (por ejemplo, el nº de deudores) | C1a para la forma y C1b (réplica) para el valor | [inferido] |

### F.2 Regresiones que pasarían a verde

**Ninguna asignada a la 05-00.** No inventé ninguna. Las tres fallas esperadas de la suite (`OK (expected failures=3)`) son **R8** y **R9** (AUD-02-003, las corrige la 06-01) y **R15** (AUD-02-025, la corrige la 06-05) [código] `test_regresiones.py:262`, `:280` y `:390`. La 05-00 no debe quitarles la marca.

**Aviso para la 05-02, fuera de la 05-00 [inferido]:** si se convierte `porcentaje_pagado` en anotación, hay que reproducir el redondeo del `float` (el que R15 describe como defecto) o dejar R15 como está. Si el cálculo nuevo corrige el redondeo, R15 pasaría a «unexpected success» y la corrección de AUD-02-025 se haría fuera de la 06-05. Como la propiedad no se usa en ninguna pantalla, lo más simple es **no anotarla** en la 05-02. Se decide al redactar la 05-02.

### F.3 Qué pasaría con el despliegue y la etiqueta

La 05-00 es una medición. Si no toca el código de la aplicación **no hay despliegue ni etiqueta ni respaldo previo** [inferido]; los scripts y pruebas nuevos viajan con el siguiente despliegue. Si el desarrollador prefiere etiqueta para tener un punto de comparación para la 05-06, es una decisión suya (decisión 7). `v14.4-fecha-entrega` es la versión estable vigente [doc].

## 7. Decisiones para el desarrollador (opción recomendada primero)

| # | Decisión | Opciones | Recomendación |
| :- | :------- | :------- | :------------ |
| 1 | **Premisa de las desconexiones** (A y E3) | A: reformular el objetivo como en E3 (se miden por ruta; no se afirma el listado). B: mantener la premisa y medirla. C: retirarla | **A.** No hay cifra que la sostenga, y la medición por ruta la confirma o la refuta igual |
| 2 | **Las tres vistas** (B.1) | A: lista de trabajo panel, listado de pedidos y trabajo semanal, **confirmada** por el conteo de `access.log` antes de redactar. B: fijar ahora las tres sin conteo. C: las cuatro pantallas de verificación (panel, listado, detalle y trabajo semanal) | **A.** El conteo es el mismo recorrido de A.3 y evita fijar a ojo algo que reutilizarán la 08-01, la 05-06 y la 08-09 |
| 3 | **Vistas complementarias con N+1 conocido** (B.2) | A: medir también `estadisticas_pagos` y el detalle de pedido, rotuladas «complementarias». B: solo las tres. C: medir las siete de la tabla | **A.** Son los dos destinos principales de la 05-02, y la regla 12 pide el «antes» |
| 4 | **Dónde queda el método y qué se versiona** (C.1, C.3) | A: script en `scripts/diagnostico/` (C1a y C1b) + tabla en la bitácora + referencia en la línea base; sin pruebas nuevas. B: pruebas nuevas en `pedidos/tests/` que fijan los números actuales. C: solo script y bitácora, sin tocar la línea base | **A.** Fijar hoy números con N+1 congelaría el defecto; los guardianes nacen fallando en la 05-02 (regla 15) |
| 5 | **Qué hace Playwright con las consultas** (decisión 3 y C.1) | A: Playwright solo revisa pantallas; las consultas las cuenta `CaptureQueriesContext` desde un script o prueba. B: agregar un mecanismo de conteo en el servidor de 8001 (exige tocar `settings.py` o código) | **A.** B pide consulta previa y puede acabar en producción |
| 6 | **Costo de recarga** (D) | A: medirlo con los `Starting uWSGI` de los despliegues de la ventana (sin provocar nada). B: A y además una recarga controlada. C: dejar solo la cifra del 2026-10-27 | **A.** Muestra de tamaño real sin riesgo para el cliente |
| 7 | **Despliegue y etiqueta de la 05-00** (F.3) | A: sin etiqueta ni despliegue; los scripts viajan con el siguiente. B: etiqueta propia como punto de comparación | **A**, salvo que quieras un punto de retroceso o comparación específico |

**Efecto de la decisión 2 sobre `evidencia-05-00.md`:** el conteo por ruta y la tasa de 499 se piden **en el mismo recorrido** del registro, con un solo comando por archivo y sin cadena de consulta.

**Decidido por mí, sin consultar, como trabajo de implementación:** nombres de las pruebas, del script y de la tabla de la bitácora, y el orden de las columnas.

## Qué falta para redactar la iteración

1. Resolver las siete decisiones de la sección 7.
2. Que el desarrollador corra en PythonAnywhere el recorrido de solo lectura (A.3, B.1 y D) con el comando que dejaré en `evidencia-05-00.md`; hasta entonces no hay lista de vistas confirmada ni tasas por ruta. Eso queda para la iteración, no para este análisis.
3. Redactar `iteracion-05-00-medicion-inicial-del-servidor.md` (nombre propuesto) y `evidencia-05-00.md`, y, si el desarrollador lo autoriza, aplicar los textos de la sección 5 a `definicion-epica-05.md`.
4. Anotar en la 13-03 el «seguimiento opcional» de la decisión 2.

## Qué leí y qué no pude ver

**Leído completo o por la sección que importa:** `definicion-epica-05.md`; `linea-base-produccion.md`; `plan-de-trabajo.md` (425-494 y 684-695); `decisiones.md` (RDA-021, RDA-022 en parte y RDA-025); `registro-pendientes.md` (líneas 1-90 y búsquedas); `auditoria-tecnica.md` (AUD-01-006, -008, -016, AUD-04-001 a -005, notas de la Auditoría 04 y el cierre de la Épica 04); `producto.md` (indicadores); `definicion-epica-08.md` y `definicion-epica-13.md` (partes); `evidencia-00-01.md`, `evidencia-00-06.md` y `evidencia-03-05.md` (partes); `bitacora-00-01.md`, `bitacora-00-01-produccion.md` y `bitacora-14-01.md` (partes); `bitacora-14-05-analisis.md` (molde); `_planificacion/README.md` (5.4 y 5.5); `docs/operacion/replica-local.md` (sección 9) y `despliegue.md` (rutas de registros); `AGENTS.md`; el código de `views.py` (dashboard, lista_pedidos, detalle_pedido, trabajo_semanal, lista_pagos, detalle_pago, estadisticas_pagos), `models.py`, `admin.py`, `utils.py:312-340`, `urls.py`, `settings.py` (middleware y logging) y las plantillas `pedido_list`, `pedido_detail`, `trabajo_semanal`, `dashboard`, `pago_list` y `estadisticas_pagos` (por búsqueda y lectura puntual).

**No pude ver, y por eso es [inferido] o `PENDIENTE_DESARROLLADOR`:**

- Los registros reales (`access.log` y `server.log`): el formato de la línea de `Broken pipe`, la cobertura de `response-time`, la ventana conservada y el nº de arranques.
- Cuántas consultas hace cada pantalla **medidas**: todas las cifras de B.2 salen de leer el código, sin ejecutar nada.
- `limite_acceso.py`, `base.html` completo y `obtener_peso_real_bd`: pueden sumar consultas a todas las pantallas o a la primera del día.
- El nº de deudores de producción y el volumen de pedidos de hoy.
- Si los operadores usan el admin, que queda fuera de la lista de trabajo.
- Cómo se distingue una recarga de una hibernación en `server.log`.

## Archivos de este análisis

| Archivo | Cambio |
| :------ | :----- |
| `_planificacion/99_bitacora/epica-05-rendimiento/bitacora-05-00-analisis.md` | Nuevo |

Ningún otro archivo cambió: ni `registro-pendientes.md`, ni `definicion-epica-05.md`, ni `decisiones.md`, ni `auditoria-tecnica.md`, ni `linea-base-produccion.md` (instrucción del desarrollador). Cuando decidas, la actualización del registro (iteración activa: 05-00 en análisis; historial) y los textos de la sección 5 son trabajo de la redacción.

## Commit sugerido

`Épica 5 - Iteración 05-00: análisis previo de la medición inicial del servidor; la premisa de desconexiones en el listado no tiene respaldo; solo documentos` (156 caracteres)
