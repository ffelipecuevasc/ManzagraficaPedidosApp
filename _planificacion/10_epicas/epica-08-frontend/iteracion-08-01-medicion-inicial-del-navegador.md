# Iteración 08-01 · Medición inicial del navegador

- **Estado:** **Terminada (2026-12-18, por instrucción expresa del desarrollador; sin despliegue ni etiqueta).** Es la misma fórmula de la 06-05 y la 07-01: una excepción a `AGENTS.md`, sección 10, paso 8, que dejaría la iteración en `En revisión`. AUD-04-005, AUD-01-010 y AUD-03-005 **siguen Abiertos**. Quedan del desarrollador, sin bloquear: el contraste con producción (D8), borrar los archivos auxiliares de `.playwright-mcp/`, decidir si la 08-09 mide el «antes» y el «después» el mismo día y las cifras de hoy de D3. Siguiente: la 08-02, por redactar. ~~**En revisión (pasada 2E hecha el 2026-12-18: cierre documental, pasos 13 a 18; las tablas A a E están llenas en la [bitácora de ejecución](../../99_bitacora/epica-08-frontend/bitacora-08-01-ejecucion.md), «Pasada 2E», con las dos series declaradas y sin elegir una oficial; H1 a H6 con su veredicto; notas de estado en AUD-04-005, AUD-01-010 y AUD-03-005, sin cerrar ninguno; faltan el commit, que hace el desarrollador, y el contraste con producción (D8), que también hace él y no bloquea).**~~ ~~**En ejecución (pasadas 1, 2A, 2B-0, 2B y 2C hechas el 2026-12-17: método congelado (paso 7), cargas recolectadas (pasos 8 a 12) y tanda 2 de las tres celdas con ruido (paso 10): 78 archivos `m-*.json` (60 de la tanda 1 y 18 de la tanda 2) y 13 `p-*.txt` (10 y 3); faltan el resumen por código, M13, la caché real y el cierre, pasos 13 a 18).**~~ ~~**En ejecución (pasadas 1, 2A, 2B-0 y 2B hechas el 2026-12-17: método congelado (paso 7) y cargas recolectadas (pasos 8 a 12): 60 archivos `m-*.json` y 10 `p-*.txt`; faltan el resumen por código, M13, la caché real y el cierre, pasos 13 a 18).**~~ ~~**En ejecución (pasadas 1, 2A y 2B-0 hechas el 2026-12-17: pasos 0 a 6 y el método ajustado con los resultados del sondeo; el paso 7 (congelar) espera la aprobación del desarrollador; faltan la medición y el cierre).**~~ En la 2B-0 el desarrollador decidió cinco ajustes (formato con `JSON.stringify`, una sola serie sin caché, conteo desde la lista de Playwright, el resumidor lo corre él y los `page-*.yml` los borra él); ver «Ajustes tras el sondeo». ~~**En ejecución (pasadas 1 y 2A hechas el 2026-12-17: pasos 0 a 6; el método (paso 7) NO está congelado; faltan la medición y el cierre).**~~ El sondeo del paso 6 encontró problemas que decide el desarrollador antes de medir (el archivo de `browser_evaluate` no es JSON, la caché «tibia» no existe, Playwright y la API de rendimiento no cuentan lo mismo y tres hosts no informan tamaño); ver «Resultado de la ejecución, Pasada 2A» y la [bitácora](../../99_bitacora/epica-08-frontend/bitacora-08-01-ejecucion.md). ~~**En ejecución (pasada 1 hecha el 2026-12-17: pasos 0 a 5; faltan el sondeo, la medición y el cierre).**~~ El desarrollador aprobó el inicio y resolvió S8 el 2026-12-17; sin cifras nuevas de D3 se sembró lo acordado. Las guardias G1 a G3 se escribieron primero y se vieron fallar; los dos scripts existen, `manzagrafica_e2e` está sembrada (el selector clasifica 5, 27 y 2) y la suite está en verde (1.154 pruebas, 2 omitidas) ([bitácora de ejecución](../../99_bitacora/epica-08-frontend/bitacora-08-01-ejecucion.md)). **Todavía no se midió nada en el navegador ni se levantó ningún servidor.** ~~**Pendiente (redactada el 2026-12-17 y corregida el mismo día; solo documentos, sin ejecutar).**~~ Las decisiones **D1 a D8 están resueltas** (dichas por el desarrollador el 2026-12-17; ver «Decisiones»). ~~La iteración sigue `Pendiente` hasta que el desarrollador apruebe el inicio. No se midió nada en el navegador, no se sembró ninguna base, no se tocó código, pruebas ni configuración, y no se levantó ningún servidor.~~ (Superado por la pasada 1: inicio aprobado, base sembrada y código nuevo solo en `scripts/diagnostico/` y en las pruebas; sigue sin medirse nada ni levantarse servidor.) Lo que queda abierto no es una decisión sino **cifras que faltan** (`PENDIENTE_DESARROLLADOR`, ver D3) y **comprobaciones previas** que solo se pueden hacer ejecutando (paso 6).
- **Épica:** 08 · Frontend ([definición](definicion-epica-08.md)). Es la **primera** iteración de la épica y fija la línea base con la que la 08-09 se compara.
- **Fase del plan:** 5, subfase 5.6 (métricas del navegador; RDA-014, antes parte de la 05-06).
- **Hallazgos que avanza, sin cerrar:** AUD-04-005 (la parte del navegador de «se demora unos 10 s en cargar»), AUD-01-010 (el compilador de Tailwind en el navegador) y AUD-03-005 (librerías sin `integrity`): esta iteración solo les pone **número de partida**; las cierran la 08-05 y la 08-07.
- **Clase de migración:** ninguna. No se crea, edita ni aplica una migración.
- **Requiere respaldo previo al despliegue:** no. **No hay despliegue propio** (S4): la iteración no cambia el comportamiento de la aplicación. Los dos scripts nuevos (la siembra, D3, y el resumidor, S8) quedan en `scripts/diagnostico/` y viajan con el siguiente despliegue sin efecto en producción [inferido].
- **Depende de:** Épica 07 `Terminada` (2026-12-17). La precondición de la definición pide además la 04-09 desplegada; esta iteración **no la necesita** para medir y esa verificación sigue aparte.
- **La esperan:** la 08-09 (repite el método de este documento, tal cual) y, como punto de comparación, las 08-05 a 08-08.
- **Redactada:** 2026-12-17 ([bitácora de redacción](../../99_bitacora/epica-08-frontend/bitacora-08-01-redaccion.md)). **Base de las lecturas:** `main`, commit `5514eb2`, árbol limpio.

## Correcciones del 2026-12-17 (segunda pasada, tras las decisiones del desarrollador)

La primera versión tenía cuatro errores que el desarrollador pidió corregir. Se comprobó cada uno en el código antes de tocar el texto. Se listan aquí para que quien compare con la versión anterior sepa qué cambió y por qué.

| # | Lo que decía la primera versión | Lo que hay [verificado en documentos] | Qué se corrigió |
| :- | :------------------------------ | :------------------------------------ | :-------------- |
| 1 | «Trabajo semanal» pesa según los pedidos «con entrega en la semana en curso»; la siembra ponía 20 pedidos en la semana | `pedidos/selectors/trabajo_semanal.py:33-38`: el tablero toma **todos los pedidos que no están `TERMINADO`** y los reparte en tres zonas por `fecha_entrega`: **críticos** (antes de hoy), **urgentes** (de hoy a hoy + 7 días, ambos inclusive) y **futuros** (`normales` en el código; más de 7 días). Un pedido **sin fecha** no cae en ninguna zona y hoy no se ve (lo traerá la 15-06) | «Las vistas a medir» (V3), E9, D3 (la siembra reproduce las tres zonas con 5, 27 y 2 pedidos), riesgos y pasos |
| 2 | «Listo» = 2 s sin peticiones nuevas, pero el script esperaba **2 s fijos** con un `setTimeout` | Un `setTimeout` de 2.000 ms no detecta quietud: espera lo mismo si la página sigue pidiendo archivos o si ya terminó | M8 (el script vigila de verdad la quietud, con un tope de 15 s), D7, M9 (qué se anota si se alcanza el tope) y la tabla A |
| 3 | «La orden de siembra no está en la sección 4» (E8, aviso 3) | **Sí está**: sección 4, «Propuestas, notas y riesgos registrados», fila «Orden de gestión que siembre la base `manzagrafica_e2e`…» (2026-11-28; «candidata: Épica 14 o la 08-01»). Mi búsqueda falló porque la fila dice «orden de **gestión**» y no «siembra» seguida de «orden» | E8, el aviso 3 (que ahora explica script frente a orden de gestión) y D3 enlazada con esa fila |
| 4 | Las salidas crudas iban a la bitácora | El esquema de `browser_evaluate` tiene `filename` («Relative file names are resolved against the workspace root»); `AGENTS.md`, sección 5, paso 6, y la RDA-025 limitan lo que escribe Playwright a `.playwright-mcp/` | M8 y M10: cada carga se guarda como un archivo en `.playwright-mcp/`; a la bitácora pasan **cifras**, y las medianas las calcula un script (S8). Que el hook deje guardar el resultado de `browser_evaluate` ahí **no se verificó**: es parte del sondeo del paso 6 |

## Ajustes tras el sondeo (2026-12-17, pasada 2B-0)

El sondeo de la pasada 2A ([bitácora de ejecución](../../99_bitacora/epica-08-frontend/bitacora-08-01-ejecucion.md), «Pasada 2A») mostró que partes del método descansaban en supuestos que Playwright MCP no cumple. El desarrollador decidió los ajustes el 2026-12-17. **El resto de este documento ya está corregido**; lo anterior queda tachado donde convenía conservarlo y marcado «ajustado tras el sondeo». M1 a M5, D1 a D3, D5, D7 y D8 no cambian.

| # | Lo que decía | Lo que mostró el sondeo [verificado en el navegador, 2026-12-17] | Cómo queda |
| :- | :----------- | :------------------------------------------------------------- | :--------- |
| 1 | M8 devolvía el objeto y el resumidor leería un archivo JSON | `browser_evaluate` guarda el objeto como **literal de JavaScript**, no como JSON. Una sonda con `JSON.stringify` mostró que un texto se guarda como el **JSON de una cadena** (doble codificación) y el M8 nuevo, corrido en el acceso y en «Nuevo pedido», dejó archivos completos | **M8 devuelve `JSON.stringify(objeto)`: es el único cambio de M8.** El lector del resumidor ya decodificaba dos veces y **no cambió**; G3 agrega casos con el formato exacto |
| 2 | Caché fría y tibia por separado (D4); 3 sesiones frías y 5 + 1 tibias (D6); peso en frío reconstruido por URL única (M6) | Una segunda navegación **vuelve a descargar todo**: no hay caché [inferido: Playwright MCP la desactiva; no verificado] | **Una sola serie por pantalla y modo** (R y V1 a V4): 1 carga de calentamiento (no cuenta) y 5 medidas, **sin cerrar el navegador entre cargas**. Sin reconstrucción: el peso y las peticiones salen de cada carga. D4, D6, M6 y M7 quedan «ajustadas tras el sondeo». **La caché real la mide el desarrollador con F12** (límite 14) |
| 3 | El conteo de peticiones era `recursos.length + 1` | Playwright ve 12 peticiones en el acceso y la API de rendimiento 8: faltan 3 fuentes de `fonts.gstatic.com` y la redirección 302 de Tailwind cuenta como una sola | **El conteo sale de `browser_network_requests` con `static: true`, una vez por pantalla y modo**, guardado con `filename` como `p-<vista>-<modo>.txt` (texto plano, una línea por petición: `N. [GET] URL => [estado] motivo`). **Los tiempos y los tamaños siguen saliendo de M8.** El resumidor lee los dos archivos |
| 4 | El agente corría el resumidor sobre `.playwright-mcp/` | El desarrollador rechazó comandos que leían o listaban esa carpeta | **El desarrollador corre el resumidor en su consola** y pega las tablas; el agente no lo ejecuta sobre `.playwright-mcp/` ni cambia el arnés |
| 5 | Archivos `m-<vista>-<modo>-<estado>-<n>.json` y tablas A a F | — | `m-<vista>-<modo>-<n>.json` (n = 0 es el calentamiento). Tablas: **A** tiempos, **B** peso y peticiones por pantalla y modo, **C** reparto por host, **D** hoja de la sesión y **E** recursos medidos a mano (antes A a F) |

**Observación del desarrollador, sin cambio de definición:** «listo» coincide casi con «carga» (en el sondeo, entre 20 y 60 ms después) porque el favicon llega después de `load`. **La definición de «listo» no cambia** (D7).

## Objetivo

Dejar escrita, y después ejecutada, **una medición del navegador que se pueda repetir idéntica en la 08-09**: cuánto tarda en pintarse el primer contenido, cuánto pesa lo que se descarga y cuántas peticiones se hacen en las tres vistas más usadas de la aplicación y en «Nuevo pedido», con la aplicación tal como está hoy (Tailwind compilado en el navegador y cinco hosts de CDN para librerías y fuentes).

Para quien llega sin contexto: hasta hoy se midió el **servidor** (cuánto tarda Django en responder; Épica 05) pero nunca el **navegador**. Un usuario no percibe «el servidor respondió en 0,1 s»: percibe cuánto pasa hasta que puede leer y usar la página, y eso incluye descargar y ejecutar cientos de kilobytes de JavaScript de terceros. Sin una cifra de partida, la Épica 08 no podría demostrar que mejoró nada. Esta iteración **mide y no corrige**: ninguna plantilla, estilo ni script de la aplicación cambia.

También deja una respuesta honesta a una pregunta de AUD-04-005: el cliente percibe «unos 10 s» en «Nuevo pedido» y el servidor solo lo explica justo después de las recargas. Aquí se mide lo que **sí** es del navegador; lo que dependa de PythonAnywhere (arranque en frío, red real del cliente) queda declarado como límite.

## Cómo se lee este documento

- **[verificado en documentos]:** lo leí en un archivo del repositorio (documento o código) el 2026-12-17, en `main`, commit `5514eb2`; se cita la ruta y la línea. Las cifras de producción que cito llevan la marca que tenían en su documento de origen ([consola], [dicho]).
- **[dicho]:** lo afirmó el desarrollador al resolver las decisiones, el 2026-12-17.
- **[derivado]:** cálculo o deducción directa sobre algo verificado.
- **[inferido]:** deducción mía, razonada pero **no comprobada**. La 08-01 existe, en parte, para comprobarlas.
- **No verificado:** lo digo con esas palabras. Todo lo de esta iteración que habla de tiempos o de pesos es una **expectativa**, no un resultado: aún no se midió nada.
- Los nombres de archivos, scripts y herramientas nuevos son **propuestas**: se fijan al ejecutar y quedan en la bitácora. Lo que no se negocia es el método (sección «Método») una vez aprobado el inicio.

## Conceptos que necesitas

Cinco ideas bastan para leer todo lo demás.

1. **Primer contenido pintado (FCP, *First Contentful Paint*).** El instante, medido desde que empieza la navegación, en que el navegador dibuja por primera vez algo de la página (texto, un ícono, una imagen). Es lo primero que el usuario *ve*. No dice si la página ya sirve: una página puede pintar texto sin estilos y recién después ordenarse. El navegador lo entrega en `performance.getEntriesByType('paint')`.
2. **Contenido principal pintado (LCP, *Largest Contentful Paint*).** El instante en que se dibuja el elemento más grande visible (en esta aplicación, probablemente una tarjeta, una tabla o un título). Se acerca más a «ya puedo leer lo importante» que el FCP. Se lee con un `PerformanceObserver`.
3. **Peso transferido, peso descomprimido y peticiones.**
   - *Peso transferido* (`transferSize`): los bytes que **viajaron por la red** (ya comprimidos y con las cabeceras). Es lo que cuesta en una conexión lenta.
   - *Peso descomprimido* (`decodedBodySize`): lo que el navegador debe **leer y ejecutar** después de descomprimir. Es lo que cuesta en el procesador. La definición de la épica dice «unos 400 KB de JavaScript» para Tailwind; no aclara si es uno o el otro [inferido: es el descomprimido, porque comprimido pesa bastante menos]. Se miden **los dos** para no discutirlo.
   - *Peticiones*: cuántos archivos pide la página (el HTML, cada hoja de estilos, cada script, cada fuente, cada ícono). Cada petición a un dominio nuevo suma una resolución de nombre y una conexión; por eso cinco dominios externos pesan más que el mismo contenido en uno solo.
4. **Caché.** El navegador guarda los archivos que ya bajó. **Fría:** navegador recién abierto, no guarda nada; es la primera visita del día. **Tibia:** ya visitó la página y reutiliza lo guardado; es lo que vive el equipo el resto de la jornada. Las dos importan y no se pueden mezclar en un promedio. ~~Esta medición iba a tomar las dos por separado (D4).~~ **Ajustado tras el sondeo: con Playwright MCP no existe ninguna de las dos**, porque cada carga vuelve a descargar todo. Por eso esta medición es **una sola serie «sin caché»** y no dice nada sobre lo que vive el equipo con la caché tibia. **La caché real la mide el desarrollador con F12** (límite 14).
5. **Mediana y rango.** Cada medición varía (la red, el procesador, lo que esté haciendo el equipo). Se repite varias veces, se informa la **mediana** (el valor del medio: no se deja arrastrar por una corrida rara, como pasa con el promedio) y el **rango** (mínimo y máximo) para que se vea cuánto ruido hay. Con pocas repeticiones no se calcula el p95: es la misma regla que fijó la 05-06 (D4). **Las medianas no se calculan a ojo ni a mano: las calcula un script** (S8), para que la 08-09 haga exactamente la misma cuenta.

**«Listo para usar»** es el término de AUD-04-005 («tiempo total hasta que la página es usable»). Aquí tiene una definición operativa (D7): el mayor entre el fin del evento `load` y el fin de la última respuesta de cualquier recurso, **una vez que el script detectó de verdad 2 s sin recursos nuevos** (con un tope de 15 s: M8 y M9).

## Qué pasa hoy (evidencia)

### E1. `base.html` carga cinco hosts externos y los bloquea todos [verificado en documentos]

Archivo `pedidos/templates/pedidos/base.html` (333 líneas); lo heredan todas las pantallas salvo el acceso:

- **Línea 3:** `<html lang="es" class="dark">`: la clase `dark` viene escrita en el HTML.
- **Líneas 9 a 14:** `preconnect` a Google Fonts, la hoja de estilos de **Bebas Neue e Inter** (cinco pesos de Inter, línea 11) y la de **Material Icons Round** (línea 14). Son hojas que **bloquean el pintado**: hasta que llegan, el navegador no dibuja [inferido, comportamiento estándar de `<link rel="stylesheet">` en el `<head>`].
- **Línea 16:** `<script src="https://cdn.tailwindcss.com?plugins=forms,typography">`, **sin `async` ni `defer`**: detiene el análisis del HTML hasta que baja y se ejecuta. Es el compilador de Tailwind que corre en el navegador (AUD-01-010). Las **líneas 17 a 36** configuran el tema en un `<script>` en línea.
- **Líneas 37 y 38:** las hojas de **Select2** y **Summernote** desde `cdn.jsdelivr.net`. **Línea 40:** `index.css` local.
- **Líneas 325 a 329**, al final del `<body>`: **jQuery** (`code.jquery.com`), **Select2**, **Summernote** y **SweetAlert2** (jsDelivr; la última con la etiqueta flotante `sweetalert2@11`, que no fija versión) y `index.js` local. **Ninguna lleva `integrity`** (AUD-03-005).
- **Efecto [derivado de las líneas 9 a 40 y 325 a 329]:** **todas las páginas de la aplicación piden Select2, Summernote y SweetAlert2, las use o no.** Solo `pedido_form.html` usa Select2 (líneas 67 y 145) y Summernote (línea 354) [verificado: `grep` de `select2`, `summernote` y `Swal` en las cuatro plantillas de las vistas a medir; solo aparecen en `pedido_form.html`].
- **Expectativa de peticiones por página [derivado, no medido]:** 4 locales (el documento, `favicon.svg`, `index.css`, `index.js`) y al menos 12 externas: 1 de Tailwind, 2 de `fonts.googleapis.com`, 5 de jsDelivr, 1 de jQuery y **por lo menos 3** archivos de fuente de `fonts.gstatic.com` (Inter, Bebas Neue y Material Icons; el número exacto depende de los `unicode-range`). **Al menos 16 peticiones y 6 hosts (los cinco externos más el propio).** La hoja de Summernote puede pedir además sus propios archivos de fuente cuando hay un editor en la página [inferido]: afectaría solo a «Nuevo pedido».

### E2. `login.html` es una segunda copia del `<head>` [verificado en documentos]

`pedidos/templates/registration/login.html` (194 líneas) repite las líneas de Google Fonts (10 a 15), el script de Tailwind (17) y su configuración (18 a 36, con el color `card-dark` pero **sin** `border-dark`: la copia ya difiere de `base.html`), carga `index.css` (37), y al final jQuery (158) e `index.js` (159). **No carga Select2, Summernote ni SweetAlert2.** Expectativa: al menos 11 peticiones, ninguna a jsDelivr [derivado]. Es la **entrada** de todo usuario y, para el método, la pantalla que da la referencia fría (D2, D4).

### E3. `index.js` decide el modo y arranca todo en `DOMContentLoaded` [verificado en documentos]

`pedidos/static/pedidos/js/index.js` (39.043 bytes en disco; el `index.css` pesa 9.578 bytes):

- **Líneas 4 a 33:** todo se inicializa en `DOMContentLoaded`: modo oscuro, plugins (Select2 y Summernote), bloqueo de envíos, formularios, orden de tablas, modales y acordeones del menú.
- **Líneas 43 a 54:** el modo se decide **después de pintar**: si no hay `color-theme` en `localStorage`, manda `prefers-color-scheme`. Como el HTML ya trae `class="dark"` (E1), con el sistema en **modo claro** la página puede pintarse **oscura primero y claro después** [inferido; no comprobado]. Consecuencia para la medición: el FCP en modo claro puede ser el de un **destello oscuro**, y no se compara con el del modo oscuro. Se informan por separado (D5).
- Toda la inicialización es **síncrona dentro de `DOMContentLoaded`**: el fin de ese evento marca cuándo los plugins ya están listos [inferido].

### E4. «Nuevo pedido» pesa según cuántos clientes y productos existan [verificado en documentos y derivado]

- `pedidos/forms.py:108`: `'cliente': forms.Select(attrs={'class': 'form-select select2'})`, sobre un campo de modelo sin `queryset` restringido en `PedidoForm`; la plantilla lo pinta en `pedido_form.html:67`. **Cada cliente de la base sale como una `<option>` en el HTML** [derivado]. Los productos disponibles también se recorren en la plantilla (`pedido_form.html:148`).
- `pedido_form.html` pesa 37.977 bytes **sin datos**; el HTML real **crece con cada cliente**. Con la base de pruebas casi vacía (`manzagrafica_e2e` hoy tiene «un cliente y 2 productos ficticios» y dos pedidos creados a mano el 2026-11-28 [verificado en documentos: fila cerrada de la 14-05 en el registro]), «Nuevo pedido» pesaría mucho menos que en producción y la medición **subestimaría** justo la pantalla que más preocupa a AUD-04-005.
- **Volumen de producción documentado:** 872 clientes [consola, 2026-11-27: `evidencia-14-04.md`, citado en la 07-04], 55 productos y 870 pedidos [consola, 2026-10-20: `linea-base-produccion.md`, sección 4]. No son cifras de hoy; son las últimas que constan. De ahí D3.
- **Consecuencia:** la siembra de datos **no es un detalle**: cambia el resultado. Por eso D3 pide el mismo volumen en la 08-01 y en la 08-09.

### E5. El servidor local no es el de producción [verificado en documentos]

- **Sin compresión:** `MIDDLEWARE` (`PedidosApp/settings.py:121-136`) no incluye `GZipMiddleware` ni equivalente. El servidor de desarrollo (`runserver`) entrega el HTML y los estáticos **sin comprimir** [inferido: no hay otra capa configurada en el repositorio]. Si PythonAnywhere comprime lo que sirve, el peso transferido de los archivos propios sería **menor** allá que aquí; no está comprobado.
- **Estáticos:** `STATIC_URL`/`STATIC_ROOT` (`settings.py:252-253`). En local los sirve Django solo si `DEBUG` es `True` (`settings.py:37`, valor tomado del `.env`, que no se lee): **No verificado** el valor en el puerto 8001; el paso 6 lo comprueba pidiendo `index.css` y `index.js` y esperando 200. En producción, PythonAnywhere los sirve con su propio mapeo (`/static/` → `staticfiles`; `linea-base-produccion.md`, sección 7), con cabeceras que **no se conocen**.
- **Seguridad y HTTPS:** `SEGURIDAD_PRODUCCION` (`settings.py:54`) está apagada en local: no hay HTTPS ni HSTS. En producción, «Force HTTPS» está activado [`linea-base-produccion.md`, sección 7]. La diferencia de protocolo (HTTP/1.1 local; el de producción **no se conoce**) cambia cuántas peticiones paralelas hace el navegador al mismo dominio.
- **Política de contenido en observación:** `settings.py:326-337` (04-09). Solo escribe avisos en la consola del navegador; **no** hace peticiones (no hay punto de reportes) ni bloquea. No altera la medición, pero llena la consola de avisos [verificado en documentos: el propio comentario del archivo, líneas 316-325].
- **Datos:** la base inventada tiene decenas de filas; producción, cientos o miles. Eso afecta al servidor (que no es lo que se mide aquí) y, vía E4 y E9, al HTML de «Nuevo pedido» y de Trabajo Semanal.

### E6. Lo que ya existe para medir [verificado en documentos]

- **Playwright MCP** (RDA-025; `docs/operacion/pruebas.md`, sección 11): Microsoft Edge instalado en Windows, sin ventana, perfil en memoria, ventana de partida de 360 × 800, `es-CL` y hora de Santiago, service workers bloqueados, lista blanca con el puerto 8001 y los **cinco CDN** que cargan las plantillas (sección 11.6). Solo contra `http://127.0.0.1:8001` y la base `manzagrafica_e2e`. **No pude leer `.claude/` ni `.mcp.json` (lectura denegada) y no lo reintenté**; lo anterior es lo que dice `pruebas.md`, no el archivo.
- **Herramientas disponibles** (esquemas leídos, nada ejecutado): `browser_navigate`, `browser_evaluate` (con un parámetro **`filename`**: «File name to save the result to; relative file names are resolved against the workspace root»), `browser_network_requests` (el parámetro `static` es obligatorio: con `false` **no** lista los scripts, hojas, fuentes ni imágenes que salieron bien; también acepta `filename`), `browser_network_request` (detalle de una petición), `browser_resize`, `browser_emulate_media`, `browser_wait_for` y `browser_close`. **No hay herramienta para limitar la red ni el procesador.** `browser_run_code_unsafe` está prohibida.
- **Dónde puede escribir Playwright:** solo en `.playwright-mcp/` (`AGENTS.md`, sección 5, paso 6; RDA-025, actualización del 2026-12-15: «límite de `filename` a `.playwright-mcp/`»), carpeta excluida de Git. Que el hook acepte un `filename` en `browser_evaluate` (y no solo en las capturas) **no está comprobado**: lo comprueba el paso 6.
- **Reglas del hook de `browser_evaluate`:** no pregunta mientras solo **leas** la página; pregunta si el código la cambia (`AGENTS.md`, sección 5, paso 4 de la revisión). Una lectura de la API de rendimiento no cambia nada [inferido; el paso 6 lo comprueba].
- **Modo oscuro:** `browser_emulate_media` con `colorScheme` **más recargar**; el perfil en memoria no guarda `color-theme` (`pruebas.md`, 11.8).
- **Entrada:** siempre por `http://127.0.0.1:8001/accounts/login/?next=/pedidos/lista/` (o la vista que corresponda), con `E2E_USUARIO` y `E2E_CLAVE`; **sin `next` el acceso termina en el panel**, que corre la mantención diaria y el hook pregunta (`AGENTS.md`, sección 5).

### E7. Qué vistas se usan más [verificado en documentos]

Conteo de `access.log` del 2026-10-28 al 2026-11-30, **sin estáticos**, 3.518 peticiones [consola] (`linea-base-produccion.md`, sección 10; 05-00, D8):

| Pantalla | Peticiones `GET` | En las tres vistas de la 05-00 |
| :------- | ---------------: | :----------------------------- |
| Detalle de pedido (`/N/`) | 971 | Sí |
| Listado de pedidos (`/pedidos/lista/`) | 893 | Sí |
| Trabajo Semanal (`/pedidos/trabajo-semanal/`) | 146 | Sí |
| Formulario de pago (`/pagos/ingresar/` y `/pagos/ingresar/N/`) | 88 | No (complementaria) |
| Panel (`/`) | 81 | No (complementaria) |
| Detalle de pago, estadísticas de pagos | 3 y 1 | No |
| Cambio de estado del pedido (acción, no pantalla) | 202 | No es una pantalla |
| **«Nuevo pedido» (`/pedidos/nuevo/`)** | **sin conteo en los documentos** | **No; entra por AUD-04-005, no por su uso** |

### E8. La «orden de siembra» ya figura en el registro, sin dueño [verificado en documentos]

- **Sección 4 del registro** («Propuestas, notas y riesgos registrados»), fila fechada el **2026-11-28** (RDA-025): «Orden de gestión que siembre la base `manzagrafica_e2e` con datos inventados (clientes, productos, pedidos con pagos y cotizaciones) a partir de las factorías de `pedidos/tests/`, para que la revisión con Playwright sea repetible. Sin destino: `PENDIENTE_DESARROLLADOR` (candidata: Épica 14 o la 08-01)».
- `pruebas.md` (11.3, paso 4) la llama «la orden de siembra que propone el registro», y la fila cerrada de la 14-05 dice que «sigue sin destino (sección 4)»: los tres documentos hablan de la misma cosa y coinciden.
- **Esta iteración le da destino** (D3): un script, no una orden de gestión. La diferencia y el porqué están en D3 y en el aviso 3.
- **Un método de medición del navegador escrito** tampoco existía: la definición lo difería a esta iteración (nota del 2026-11-28).
- **Datos del navegador de producción:** nunca se midieron.
- **Lo que hoy tiene `manzagrafica_e2e`:** «un cliente y 2 productos ficticios» y dos pedidos creados a mano (E4).

### E9. Trabajo Semanal muestra todos los pedidos activos, en tres zonas [verificado en documentos]

- **`pedidos/selectors/trabajo_semanal.py:27-39`:** `activos = Pedido.objects.select_related('cliente').exclude(estado='TERMINADO')`; sobre esos:
  - **críticos** (`fecha_entrega__lt=hoy`): entrega vencida;
  - **urgentes** (`fecha_entrega__range=[hoy, hoy + 7 días]`): de hoy a siete días, **ambos extremos incluidos**;
  - **futuros** (`normales` en el código, `fecha_entrega__gt=hoy + 7 días`): más de siete días.
  La plantilla los rotula «críticos», «urgentes» y «Total Futuros» (`trabajo_semanal.html:103, 168, 217, 238`).
- **La vista** (`pedidos/views/trabajo_semanal.py:25-34`) usa `len()` sobre las tres zonas y `activos` para el porcentaje de presión. **No hay filtro por semana**: el nombre de la pantalla engaña. Un pedido en `PENDIENTE` con entrega dentro de tres meses aparece, en «futuros».
- **Los pedidos sin fecha de entrega no aparecen en ninguna zona** (una comparación con `NULL` no es verdadera) pero **sí cuentan en `activos`**, o sea en el denominador del porcentaje de presión. Hoy no se ven; la zona «Por Agendar» los mostrará en la **15-06** (RDA-032).
- **Consecuencia para la medición:** el peso y el tiempo de V3 dependen de cuántos pedidos activos hay **en cada zona**, no de «la semana». Producción hoy [dicho, 2026-12-17]: **5 críticos, 27 urgentes y 2 futuros**. La siembra debe reproducir las tres zonas (D3).
- **Filtrar Trabajo Semanal** (mostrar solo la semana) **es de una épica futura** [dicho]; **no se hace aquí** y la 08-09 mide la pantalla tal como esté. Si esa épica llegara antes de la 08-09, la medición dejaría de ser comparable y habría que avisarlo.

### E10. Lo que mostró el sondeo de la pasada 2A [verificado en el navegador, 2026-12-17]

- **Sin caché:** una segunda navegación a la misma dirección descarga todo otra vez (el CSS local pesa 9.878 B de red, sus 9.578 B más cabeceras; sin 304; igual en las librerías externas). Tras `browser_close` pasa lo mismo, y la ventana vuelve a 360 × 800 y al esquema claro.
- **La API de rendimiento no ve todo:** Playwright ve 12 peticiones en el acceso y la API 8; faltan 3 fuentes de `fonts.gstatic.com` y el 302 de Tailwind aparece como una sola entrada.
- **Hosts que no informan tamaño:** `cdn.tailwindcss.com` (2 peticiones: 302 y 200), `code.jquery.com` (1) y `fonts.gstatic.com` (3 archivos, que la API ni registra). **Sí informan:** `fonts.googleapis.com` y `cdn.jsdelivr.net`.
- **Formato de las salidas:** `browser_evaluate` con `filename` guarda un texto como el JSON de una cadena; `browser_network_requests` con `filename` guarda texto plano, una línea por petición.
- **Hooks:** el script de M8 corre sin pedir permiso; el hook del navegador rechaza una función que contenga `http://127.0.0.1` sin el puerto o que use `location`.
- **Quietud:** el script la da por cumplida en unos 100 ms porque corre varios segundos después de `load`; el tope de 15 s no se ejerció.
- **Archivos extra:** cada navegación deja un `page-*.yml` y un `console-*.log` en `.playwright-mcp/`; el desarrollador los borra al final.

## Las vistas a medir

Las **tres vistas más usadas** son las que la 05-00 fijó el 2026-11-30 con el conteo de la sección E7, más «Nuevo pedido» (alcance 10 de la definición). La referencia es el acceso (D2, resuelta; ~~«referencia fría»~~: tras el sondeo no hay caché fría, es la pantalla sin datos).

| Clave | Vista | Dirección (con `next` al entrar) | Por qué | Lo que influye en su peso |
| :---- | :---- | :------------------------------- | :------ | :------------------------ |
| V1 | Detalle de pedido | `/pedidos/<n>/` (**no** `/<n>/`, que redirige desde la 07-04) | 971 peticiones, la más usada | Ítems y pagos del pedido elegido |
| V2 | Listado de pedidos | `/pedidos/lista/` | 893 peticiones | Diez filas por página (paginado de a 10, `views/pedidos.py:227`) |
| V3 | Trabajo Semanal | `/pedidos/trabajo-semanal/` | 146 peticiones | **Todos** los pedidos no terminados, en tres zonas: 5 críticos, 27 urgentes y 2 futuros en producción [dicho] (E9) |
| V4 | Nuevo pedido | `/pedidos/nuevo/` | AUD-04-005; sin conteo de uso | Clientes y productos de la base; Select2 y Summernote |
| R | Acceso (referencia) | `/accounts/login/` | Entrada de todo usuario; la referencia sin datos | Nada (sin datos) |

**¿Alcanzan los datos para decir «estas son las tres»?** Parcialmente, y conviene decirlo con claridad [derivado]:

- Los dos primeros puestos son sólidos: 971 y 893 contra 146 (más de seis veces).
- **El tercero es más frágil:** 146 contra 88 del formulario de pago. La diferencia es de 58 peticiones en una sola ventana de 34 días; otra ventana podría invertirlo. No es una razón para cambiarlo (la 05-00 lo fijó una sola vez y la 08-09 compara con la misma lista), pero no es una certeza.
- **El conteo es de `GET`, no de tiempo de uso ni de usuarios distintos**, y es de antes de que el detalle se moviera a `pedidos/<n>/` (07-04): el ranking no cambia, pero las rutas del conteo son las antiguas.
- **«Nuevo pedido» no tiene conteo** en los documentos. Entra por la decisión de la definición, no porque se sepa que se use mucho.
- **El panel (81) es la primera pantalla que ve un usuario al ingresar** (`LOGIN_REDIRECT_URL = '/'`, `settings.py`) y **no se puede medir con el agente** (corre la mantención diaria; el hook pregunta). Queda fuera.
- La ventana más larga disponible es la misma: el `access.log` más antiguo es del 2026-11-01 (`linea-base-produccion.md`, sección 10).

## Método (se repite tal cual en la 08-09)

> Escrito con las decisiones resueltas el 2026-12-17 (D1 a D8). **Lo que cambie entre la 08-01 y la 08-09 se anota; si cambia la herramienta, las cifras no se comparan** (definición, nota del 2026-11-28). Hecho el sondeo del paso 6 y **ajustado el método con sus resultados (M6 a M10, M12 y M13; ver «Ajustes tras el sondeo»)**, el método **se congela** (paso 7) cuando el desarrollador lo apruebe.

**M1. Herramienta (D1).** Playwright MCP, Edge sin ventana, perfil en memoria. **Solo para los recursos que Playwright no pueda medir** (los de otro dominio que no informen su tamaño, Límite 4), el desarrollador los mide **a mano** con las herramientas del navegador (M13). Se anotan en la hoja de la sesión: versión de `@playwright/mcp` (hoy `0.0.86`, `pruebas.md` 11.2), versión de Edge (`navigator.userAgent`) y la fecha. Edge se actualiza solo: si cambia de versión mayor entre la 08-01 y la 08-09, se anota.

**M2. Datos (D3).** Base `manzagrafica_e2e`, sembrada **el mismo día de la medición** con el script `scripts/diagnostico/sembrar_base_e2e.py` (nombre propuesto) y el mismo volumen en la 08-01 y en la 08-09, **incluidas las tres zonas de Trabajo Semanal** (E9, D3). Se anota el recuento de filas por tabla, por zona y la fecha base. Un usuario común (no superusuario), con las credenciales de `E2E_USUARIO` y `E2E_CLAVE`.

**M3. Servidor.** `DATABASE_URL= DB_NAME=manzagrafica_e2e python manage.py runserver 127.0.0.1:8001`, el comando de `AGENTS.md`, sección 5. Antes de medir se comprueba que `index.css` e `index.js` respondan 200 (E5). Sin otro programa pesado abierto; el desarrollador deja la red habitual de su casa u oficina, que se anota (no hay manera de fijarla: es un límite).

**M4. Ancho (D5).** `browser_resize` a **1280 × 800**.

**M5. Modo (D5).** **Claro y oscuro, por separado y sin mezclarlos.** `browser_emulate_media` con `colorScheme` y **volver a cargar la pantalla** antes de medir (`pruebas.md`, 11.8). El FCP del modo claro se lee con la cautela de E3. Tras `browser_close` la ventana vuelve a 360 × 800 y al esquema claro: como M6 pide no cerrar el navegador entre cargas, esto solo importa al abrir la sesión (se repiten `browser_resize` y `browser_emulate_media`).

**M6. Una sola serie, sin caché (D4 ajustada tras el sondeo).** ~~Caché fría y tibia por separado, con reconstrucción en frío por URL única.~~ Con Playwright MCP **no hay caché** (E10): cada carga vuelve a descargar todo, así que no existe la diferencia entre fría y tibia. Para cada pantalla (R, V1, V2, V3 y V4) y cada modo:

1. Se entra por el acceso (`?next=`) con `E2E_USUARIO` y `E2E_CLAVE` **una sola vez por sesión** y **no se cierra el navegador entre cargas**. El acceso (R) se mide **antes** de ingresar.
2. Se navega a la pantalla (`browser_navigate`, una navegación normal, nunca recarga forzada) y se corre M8 **sin contar**: es la carga de **calentamiento** (n = 0). Sirve para que arranque lo que arranca la primera vez (conexiones, compilación de Tailwind) y se guarda con su archivo, pero no entra a ninguna mediana.
3. Se miden **5 cargas** (n = 1 a 5), cada una con su propia navegación a la misma dirección, y M8 después de cada una.
4. **Una sola vez por pantalla y modo**, justo después de la última carga, se llama a `browser_network_requests` con `static: true` y `filename` (`p-<vista>-<modo>.txt`). De esa lista sale el **conteo de peticiones** (M9, M12).
5. El **peso y las peticiones se toman de cada carga**: no se reconstruye nada por URL única. La caché real no se mide aquí.

**M7. Repeticiones y estadístico (D6 ajustada tras el sondeo).** ~~5 cargas tibias (más 1 de calentamiento) y 3 frías.~~ **Por pantalla y modo: 1 carga de calentamiento (no cuenta) y 5 cargas medidas**, sin sesiones frías. Se informa **mediana y rango (mín–máx)**, calculados por script (M12). **Criterio de ruido:** si en una celda `(máx − mín) / mediana > 0,5` en FCP, LCP, carga o «listo» (el resumidor lo avisa), se repite la celda **una vez** (tanda 2, sufijo `-r2` en los nombres); se informan las dos tandas y no se promedian.

**M8. Qué se toma en cada carga (D7) y dónde se guarda.** Un solo `browser_evaluate` de solo lectura, **después** de cargar, con `filename` apuntando a `.playwright-mcp/` (por ejemplo `.playwright-mcp/m-V1-oscuro-3.json`: vista, modo y número de carga; `0` es el calentamiento). **Cada carga es un archivo**; la salida cruda **no** pasa por la conversación ni por la bitácora. El script **detecta la quietud de verdad**: vigila cada 100 ms cuántos recursos tiene la página y si el documento y las fuentes ya terminaron; considera «quieta» la página cuando pasan **2.000 ms** sin recursos nuevos, con `readyState` en `complete` y `document.fonts.status` en `loaded`; y **se rinde a los 15.000 ms** (el tope). **Script** (se copia a la bitácora tal cual lo corrió el agente al congelar el método; la 08-09 usa el mismo). **Único cambio tras el sondeo: devuelve `JSON.stringify(objeto)`** (últimas líneas del script), porque así `browser_evaluate` guarda un JSON que el resumidor lee (el objeto sin convertir se guarda como literal de JavaScript, que no es JSON). Probado el 2026-12-17 en el acceso y en «Nuevo pedido»: los dos archivos terminan bien, sin cortes:

```javascript
async () => {
  const QUIETUD_MS = 2000, TOPE_MS = 15000, PASO_MS = 100;
  const r1 = (n) => Math.round(n * 10) / 10;
  const nav = performance.getEntriesByType('navigation')[0];
  const fin = (r) => r.responseEnd;
  const finales = () => performance.getEntriesByType('resource').map(fin);
  // Desde cuándo está quieta la página: lo último que ocurrió (fin de `load` o último recurso).
  let ultimoCambio = Math.max(nav.loadEventEnd, ...finales(), 0);
  let cantidad = performance.getEntriesByType('resource').length;
  const inicio = performance.now();
  const espera = await new Promise((resolver) => {
    const reloj = setInterval(() => {
      const ahora = performance.now();
      const n = performance.getEntriesByType('resource').length;
      if (n !== cantidad) { cantidad = n; ultimoCambio = ahora; }
      if (document.readyState !== 'complete' || document.fonts.status !== 'loaded') { ultimoCambio = ahora; }
      if (ahora - ultimoCambio >= QUIETUD_MS) { clearInterval(reloj); resolver({ quietud: true, esperaMs: ahora - inicio }); }
      else if (ahora - inicio >= TOPE_MS) { clearInterval(reloj); resolver({ quietud: false, esperaMs: ahora - inicio }); }
    }, PASO_MS);
  });
  // LCP y CLS no se pueden leer con getEntriesByType: se piden con un observador «buffered» y se espera un instante.
  const medidas = await new Promise((resolver) => {
    let lcp = null; let cls = 0;
    const obsLcp = new PerformanceObserver((l) => { const e = l.getEntries(); lcp = e[e.length - 1]; });
    const obsCls = new PerformanceObserver((l) => { l.getEntries().forEach((e) => { if (!e.hadRecentInput) cls += e.value; }); });
    obsLcp.observe({ type: 'largest-contentful-paint', buffered: true });
    obsCls.observe({ type: 'layout-shift', buffered: true });
    setTimeout(() => { obsLcp.disconnect(); obsCls.disconnect(); resolver({ lcp, cls }); }, 150);
  });
  const pintura = {};
  performance.getEntriesByType('paint').forEach((p) => { pintura[p.name] = r1(p.startTime); });
  const recursos = performance.getEntriesByType('resource').map((r) => ({
    host: new URL(r.name).host, ruta: new URL(r.name).pathname, tipo: r.initiatorType,
    estado: r.responseStatus, red: r.transferSize, comprimido: r.encodedBodySize,
    descomprimido: r.decodedBodySize, fin: r1(r.responseEnd),
  }));
  const carga = r1(nav.loadEventEnd);
  const ultimo = recursos.reduce((m, r) => Math.max(m, r.fin), 0);
  return JSON.stringify({
    agente: navigator.userAgent, ancho: innerWidth,
    esquema: matchMedia('(prefers-color-scheme: dark)').matches ? 'oscuro' : 'claro',
    claseDark: document.documentElement.classList.contains('dark'),
    conexion: navigator.connection ? { tipo: navigator.connection.effectiveType, rtt: navigator.connection.rtt, bajada: navigator.connection.downlink } : null,
    quietud: espera.quietud, esperaMs: r1(espera.esperaMs), topeMs: TOPE_MS,
    navegacion: { estado: nav.responseStatus, ttfb: r1(nav.responseStart), dcl: r1(nav.domContentLoadedEventEnd), carga,
                  red: nav.transferSize, comprimido: nav.encodedBodySize, descomprimido: nav.decodedBodySize },
    pintura, lcp: medidas.lcp ? r1(medidas.lcp.startTime) : null, cls: Math.round(medidas.cls * 1000) / 1000,
    listo: Math.max(carga, ultimo), ultimoRecurso: recursos.reduce((a, r) => (r.fin >= (a ? a.fin : 0) ? r : a), null),
    recursos,
  });
}
```

- **Tiempos** (todos en ms desde el inicio de la navegación): TTFB (`ttfb`, cuánto tardó el servidor: **no es del navegador**, sirve para separarlo), FCP (`pintura['first-contentful-paint']`), LCP, `dcl` (fin de `DOMContentLoaded`: aquí terminan de arrancar los plugins, E3), `carga` (fin de `load`) y `listo` («listo para usar», D7).
- **«Listo para usar»:** `listo` = el mayor entre `carga` y el `fin` del último recurso, **solo si `quietud` es `true`**.
- **Qué se anota si se alcanza el tope** (`quietud: false`, `esperaMs` ≥ 15.000): la carga **no se descarta** (una página que nunca se calma es un hallazgo), pero **no entra en la mediana de «listo»**; se anotan su `ultimoRecurso` (host y ruta de lo que seguía llegando) y `esperaMs`; el valor de `listo` de esa carga se informa solo como «al menos». La celda muestra **«n con quietud / n total»**; si más de una de las cinco cargas de una celda alcanzó el tope, la celda se marca **«no estable»** y se consulta antes de seguir. Los demás tiempos (FCP, LCP, `dcl`, `carga`) **sí** entran en sus medianas.
- **Límite de la quietud** [inferido]: la API de rendimiento solo registra un recurso **cuando termina**. Una petición que sigue en curso al cumplirse los 2 s no la ve; por eso se exige además `readyState` completo y fuentes cargadas, y se contrasta con `browser_network_requests` (M9). Una petición lanzada por JavaScript mucho después (un `fetch` posterior) queda fuera por definición: «listo» es el de la **carga**, no el de una interacción.
- **Peso:** de `recursos` (más el documento) **de cada carga**: bytes `red`, `comprimido` y `descomprimido` por host y en total. **El conteo de peticiones ya no sale de aquí** (ajustado tras el sondeo): la API de rendimiento no registra las fuentes de `fonts.gstatic.com` y cuenta como una sola la redirección de Tailwind; el conteo sale de la lista de Playwright (M6, M9). El de la API se informa al lado, como «Peticiones (API)».
- **`T_tailwind`** [derivado]: `fin` del recurso de `cdn.tailwindcss.com`; es una **cota inferior** de cuándo pueden existir los estilos, porque el script debe además ejecutarse. Se informa para contrastar con el FCP (si el FCP es menor, la página se pintó sin los estilos de Tailwind; contradice o confirma «aparece sin estilos» de la definición). **En la 08-09 no existirá y se informa «no aplica».**
- **CLS** (desplazamiento acumulado del diseño): informativo, sin criterio de aceptación.

**M9. Validez de una carga.** Se descarta y se repite si: el documento no responde 200; algún recurso responde ≥ 400 o aparece bloqueado por la lista blanca; una petición externa falla por red (los CDN dependen de internet, ver «Límites»); o el desarrollador toca el equipo durante la medición. **Nunca se descarta una carga solo porque salió lenta ni porque alcanzó el tope de quietud** (M8). ~~Tras la primera carga de cada celda se compara `browser_network_requests` con `recursos.length + 1`.~~ **Ajustado tras el sondeo:** esas dos cuentas **no coinciden** (12 contra 8 en el acceso), así que no se usan para validar una carga: **manda la lista de Playwright** (una vez por pantalla y modo, M6) y la de la API se informa al lado. Una lista con una petición que responde ≥ 400 o con un host fuera de la lista blanca descarta la celda. Las descartadas se cuentan y se informan.

**M10. Qué se guarda y dónde.** Las **salidas crudas** son archivos en `.playwright-mcp/` (uno por carga, `m-<vista>-<modo>-<n>.json`, y uno por pantalla y modo con la lista de peticiones, `p-<vista>-<modo>.txt`; la carpeta no entra a Git). Cada navegación deja además un `page-*.yml` y un `console-*.log`: **no se borran, los borra el desarrollador al final**. **A la bitácora pasan cifras, no archivos**: las tablas que imprime el resumidor (M12), con la fila por carga (para poder rehacer cualquier mediana). Sin capturas, sin contenido de pantallas y sin números de pedido: solo hosts y rutas de librerías (`AGENTS.md`, sección 7.4). Como `.playwright-mcp/` no se versiona, **la bitácora es el registro durable**: lo que no esté ahí se pierde al limpiar la carpeta.

**M11. Hoja de la sesión** (una por tanda, se llena al medir): fecha y hora; commit de `main`; versión de `@playwright/mcp` y de Edge; valor de `navigator.connection` (tipo, `rtt`, `bajada`); **fecha base de la siembra** (debe ser la de la medición) y volumen sembrado por tabla y por zona de Trabajo Semanal; si el `.env` activó `CSP_OBSERVACION` (por defecto sí); y los avisos que hubo.

**M12. Cómo se calculan las medianas.** Un script **de solo lectura** (`scripts/diagnostico/resumir_medicion_navegador.py`; S8) lee los `m-*.json` y los `p-*.txt` de `.playwright-mcp/` de la tanda y **calcula**: mediana y rango por celda, el conteo «n con quietud / n total», y el peso y las peticiones por pantalla, por modo y por host (el peso, de cada carga; las peticiones, de la lista de Playwright, con la de la API al lado). ~~La reconstrucción en frío por URL única.~~ Imprime las tablas A a C ya armadas, las celdas con ruido, las cargas con tope o descartadas, las pantallas sin lista de peticiones y la fila por carga. Sin dependencias (biblioteca estándar). **Lo corre el desarrollador en su consola** (`python scripts/diagnostico/resumir_medicion_navegador.py [--a-mano recursos.json]`) y pega las tablas al agente, que las copia a la bitácora; **el agente no lo ejecuta sobre `.playwright-mcp/`** (decisión del 2026-12-17). **La 08-09 usa el mismo script, sin cambios**: si hubiera que cambiarlo, se anota y se vuelve a calcular la 08-01 con la versión nueva.

**M13. Recursos sin tamaño, a mano (D1).** El sondeo mostró **tres hosts** que no informan tamaño: `cdn.tailwindcss.com` (2 peticiones: la redirección 302 y la 200), `code.jquery.com` (1) y `fonts.gstatic.com` (3 archivos, que además la API de rendimiento no registra). El desarrollador los mide **una sola vez** con las herramientas del navegador, contra `http://127.0.0.1:8001`: pestaña **Red**, «Deshabilitar caché» activado, cargar «Nuevo pedido» (carga todas las librerías) con la sesión iniciada, y anotar por cada petición **sin tamaño** su host, su ruta, su estado, **Transferido** y **Tamaño** (descomprimido). Los pasos exactos están en la bitácora de ejecución. Entrega solo esa tabla, en un archivo `recursos.json` o pegada en el chat (el agente la escribe como `{"host", "ruta", "transferido_kb", "tamano_kb"}`). Los valores **completan los recursos que la API vio en cero y agregan los que la lista de Playwright ve y la API no registró**, siempre que la pantalla haya pedido esa URL; entran a las tablas B y C marcados «a mano» y a la tabla E. **La 08-09 repite este paso para cualquier recurso que siga sin tamaño** (se espera que ninguno, porque todo será del propio dominio).

### Tablas de resultados (formato para repetir en la 08-09; las de la 08-01 están **llenas en la [bitácora de ejecución](../../99_bitacora/epica-08-frontend/bitacora-08-01-ejecucion.md), «Pasada 2E»**, copiadas de la salida del resumidor, con las tres tandas; las de abajo quedan vacías como plantilla)

*(Letras de las tablas cambiadas tras el sondeo: antes A a F, ahora A a E. Con Playwright MCP no hay caché: una sola serie «sin caché».)*

**Tabla A · Tiempos, sin caché, 1280 × 800** (ms; mediana y, entre paréntesis, mín–máx de 5 cargas; «Q» = cargas con quietud / cargas totales)

| Vista | Modo | TTFB | FCP | LCP | DCL | Carga | Listo | Q | T_tailwind | CLS |
| :---- | :--- | :--: | :-: | :-: | :-: | :---: | :---: | :-: | :--------: | :-: |
| R Acceso | claro | | | | | | | | | |
| R Acceso | oscuro | | | | | | | | | |
| V1 Detalle de pedido | claro | | | | | | | | | |
| V1 Detalle de pedido | oscuro | | | | | | | | | |
| V2 Listado de pedidos | claro | | | | | | | | | |
| V2 Listado de pedidos | oscuro | | | | | | | | | |
| V3 Trabajo Semanal | claro | | | | | | | | | |
| V3 Trabajo Semanal | oscuro | | | | | | | | | |
| V4 Nuevo pedido | claro | | | | | | | | | |
| V4 Nuevo pedido | oscuro | | | | | | | | | |

~~**Tabla B · Tiempos, caché fría** y **Tabla C · Peso y peticiones en frío, reconstruidos por vista**~~ (eliminadas tras el sondeo: no hay caché fría ni reconstrucción).

**Tabla B · Peso y peticiones por pantalla y modo, sin caché** (mediana de las 5 cargas; el peso sale de cada carga y el conteo, de la lista de Playwright; «Peticiones (API)» es lo que ve la API de rendimiento, al lado para comparar)

| Vista | Modo | Peticiones (lista de Playwright) | Peticiones (API) | Externas | Hosts externos | Transferido (KB) | Comprimido (KB) | Descomprimido (KB) | Recursos sin tamaño (n) | De ellos, medidos a mano |
| :---- | :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| R Acceso | claro | | | | | | | | | |
| R Acceso | oscuro | | | | | | | | | |
| V1 Detalle de pedido | claro | | | | | | | | | |
| V1 Detalle de pedido | oscuro | | | | | | | | | |
| V2 Listado de pedidos | claro | | | | | | | | | |
| V2 Listado de pedidos | oscuro | | | | | | | | | |
| V3 Trabajo Semanal | claro | | | | | | | | | |
| V3 Trabajo Semanal | oscuro | | | | | | | | | |
| V4 Nuevo pedido | claro | | | | | | | | | |
| V4 Nuevo pedido | oscuro | | | | | | | | | |

**Tabla C · Reparto por host** (una fila por pantalla, modo y host; las peticiones, de la lista de Playwright; los bytes, de M8 más lo medido a mano)

| Vista | Modo | Host | Peticiones | Transferido (KB) | Descomprimido (KB) |
| :---- | :--- | :--- | :--------: | :--------------: | :----------------: |
| | | | | | |

**Tabla D · Hoja de la sesión** (M11)

| Dato | Valor |
| :--- | :---- |
| Fecha y hora | |
| Commit de `main` | |
| `@playwright/mcp` · Edge | |
| `navigator.connection` (tipo · rtt · bajada) | |
| Fecha base de la siembra (= fecha de la medición) | |
| Volumen sembrado (clientes · productos · pedidos totales · críticos · urgentes · futuros · terminados · sin fecha) | |
| Ítems y pagos del pedido de detalle | |
| Cargas descartadas (n y motivo) · cargas que alcanzaron el tope de quietud (n y qué recurso seguía llegando) | |

**Tabla E · Recursos medidos a mano** (M13; hasta ahora `cdn.tailwindcss.com` ×2, `code.jquery.com` ×1 y `fonts.gstatic.com` ×3; antes «tabla F»; lleva también el estado de cada petición)

| Host | Ruta | Transferido (KB) | Tamaño (KB) |
| :--- | :--- | :--------------: | :---------: |
| | | | |

### Lo que espero ver (hipótesis [inferido], no resultados)

Se escriben antes de medir para que la medición pueda **contradecirlas**. Una hipótesis que la medición no confirme se dice en la bitácora.

- **H1.** El script de Tailwind es el recurso más pesado una vez descomprimido y mayor que cualquier otro por un margen grande (la definición dice «unos 400 KB»).
- **H2.** Todas las vistas hacen al menos 16 peticiones, de ellas al menos 12 a cinco hosts externos (E1).
- **H3.** «Nuevo pedido» es la más pesada y la que más peticiones hace (E4), y su HTML crece con los clientes sembrados.
- **H4.** El FCP no ocurre antes del fin de la respuesta del script de Tailwind y de las hojas de Google Fonts, porque ambos bloquean el pintado (E1).
- **H5.** En modo claro, el FCP es el de un destello oscuro (E3).
- **H6.** Las tres vistas que no usan Select2 ni Summernote descargan igual esas librerías (E1).

**Veredictos (pasada 2E, 2026-12-18):** H1 confirmada en descomprimido y contradicha en transferido; H2 confirmada en V1 a V4 (el acceso, como E2); H3 confirmada la mitad (más pesada, sí; en peticiones empata; lo del HTML no se midió); H4 confirmada; H5 no se responde; H6 confirmada. Cifras y salvedades en «Resultado de la ejecución, Pasada 2E».

## Límites

Lo que esta medición **no** puede decir, y que se repite en la bitácora y en la tabla de resultados:

1. **Medir en local no es medir producción.** El servidor de desarrollo no comprime, sirve los estáticos de otra forma, usa HTTP/1.1 sin HTTPS, y corre con una base diminuta frente a una de cientos o miles de filas (E5). Las cifras son **comparables entre sí** (08-01 contra 08-09) y **no** son las que ve el cliente.
2. **No reproduce el «unos 10 s» de AUD-04-005.** Esa espera se explica en el servidor tras una recarga o una hibernación (arranque en frío de 5,00 a 7,97 s, mediana 5,66 s [consola], `auditoria-tecnica.md`, AUD-05-032) y en la red real del equipo del cliente. Ninguna de las dos aparece aquí. La 08-01 **avanza** AUD-04-005 con la parte del navegador; **no la cierra**. El contraste de D8 ayuda a acercarse, no a cerrarlo.
3. **Los CDN dependen de internet.** Las cifras de Tailwind, Google Fonts, jsDelivr y jQuery incluyen la red del desarrollador el día de la medición, que cambia entre el 2026-12 y la fecha de la 08-09. Se anota `navigator.connection` y se repite; no hay manera de fijarla. **La 08-09 no tendrá este ruido** (todo sale del propio servidor): una parte de la mejora medida será, precisamente, haber quitado la dependencia de internet. Es un efecto real y también un sesgo a favor de la 08-09 si no se lee con cuidado.
4. **Los CDN pueden no informar su tamaño.** Para un recurso de otro dominio, el navegador entrega `transferSize`, `encodedBodySize` y `decodedBodySize` en **cero** si el servidor no envía `Timing-Allow-Origin` [inferido de la especificación de *Resource Timing*]. **Verificado en el sondeo del 2026-12-17:** `cdn.tailwindcss.com` y `code.jquery.com` entregan los tres tamaños en cero; `fonts.googleapis.com` y `cdn.jsdelivr.net` sí informan; `fonts.gstatic.com` ni siquiera aparece en la API (límite 15). Si pasa, los bytes de ese host **no se pueden medir con Playwright**: se miden **a mano** (M13, D1). Sin ese paso, la suma quedaría como «al menos» y sesgaría la comparación contra la 08-09, donde todo es del propio dominio y sí se mide.
5. **Sin limitación de red ni de procesador.** Playwright MCP no expone esa herramienta: se mide en un PC con buena conexión. Lo que en un celular o con red lenta tarda varias veces más (descargar y ejecutar 400 KB de JavaScript) **no se ve**. Los cambios en proporción (08-01 contra 08-09) son más confiables que los valores absolutos.
6. ~~**Caché fría reconstruida, no medida de verdad por vista** (M6): el acceso deja en caché lo compartido.~~ **Ajustado tras el sondeo:** ya no hay caché fría ni reconstrucción (ver el límite 14); todas las cargas son «sin caché» y el peso y las peticiones salen de cada carga.
7. **Una sola máquina, un solo navegador, una sola jornada.** Edge sin ventana, 1280 × 800 (D5), un solo equipo. No se sabe desde qué dispositivos entra el equipo del cliente: el `access.log` lo diría (agente de usuario) y **no se midió**. A 360 px no se mide (D5).
8. **No se mide el panel** (primera pantalla tras ingresar) ni las pantallas de `/base_datos/`.
9. ~~**Estáticos locales con peticiones condicionales:** `runserver` entrega `Last-Modified` pero no `Cache-Control`; en caché tibia el navegador puede revalidar (304).~~ **Ajustado tras el sondeo:** con Playwright MCP no hay 304 ni caché (los estáticos locales se descargan completos en cada carga, E10). En producción las cabeceras pueden ser otras y la caché sí funciona: eso lo mide el desarrollador con F12 (límite 14).
10. **La API de rendimiento no ve lo que Playwright bloquea, ni una petición que sigue en curso** (solo registra un recurso al terminar), ni el trabajo de Tailwind después de `load` (regenera CSS cuando el DOM cambia, por ejemplo cuando Select2 inserta nodos). Por eso la quietud se exige además con `readyState` y fuentes, y el conteo de peticiones sale de `browser_network_requests` (M6, M9; límite 15).
11. **Las filas de «Nuevo pedido» y de Trabajo Semanal dependen de D3:** con pocos clientes el HTML de V4 pesa menos que en producción (E4), y con otras zonas V3 cambia (E9). Las cifras de producción de las zonas son del 2026-12-17 [dicho] y **envejecen**: si al ejecutar son otras, se anota la diferencia, pero **se siembra lo acordado** para que la 08-09 sea comparable.
12. **Trabajo Semanal muestra hoy todos los pedidos activos** (E9). Si una épica futura lo filtra, la 08-09 no será comparable en V3 y se avisa.
13. **El detector de quietud solo ve recursos ya terminados** (agregado el 2026-12-17, pasada 1, por indicación del desarrollador). Se apoya en la API de rendimiento (*Resource Timing*), que registra un recurso **cuando termina**: una petición que todavía está en vuelo no figura en `performance.getEntriesByType('resource')`, así que el script de M8 no la ve. Por eso puede dar por quieta una página que aún espera una petición lenta, y esa petición queda fuera de «listo» y del peso. El script de M8 **no se cambia por esto** (decisión del desarrollador; su único cambio es el `JSON.stringify` del final, ver «Ajustes tras el sondeo»); la defensa es la que describe M8: exigir además `readyState` completo y fuentes cargadas, y tener el conteo de la lista de Playwright al lado. La 08-09 repite el mismo script, así que el sesgo, si existe, es el mismo en las dos mediciones [inferido: no se midió]. Es el mismo hecho que la segunda mitad del límite 10, dicho aquí con su consecuencia para «listo».
14. **La caché real no se mide aquí** (agregado el 2026-12-17, tras el sondeo, por decisión del desarrollador). Playwright MCP no usa la caché del navegador [inferido: la desactiva; **no verificado**]: cada carga vuelve a descargar todo, así que esta medición es una **sola serie «sin caché»**. No dice cuánto tarda una visita repetida ni cuánto ahorra la caché de Tailwind, de las librerías o de las fuentes: **eso lo mide el desarrollador con F12** (pestaña Red, con y sin «Deshabilitar caché»). Es la parte de la ganancia de la Épica 08 que más se parecería a lo que vive el equipo con la caché tibia, y queda fuera de esta cifra.
15. **La API de rendimiento no ve todas las peticiones** (agregado el 2026-12-17, tras el sondeo). En el acceso, Playwright ve 12 peticiones y la API 8: faltan las tres fuentes de `fonts.gstatic.com` [causa no verificada] y la redirección 302 de Tailwind cuenta como una sola entrada. Por eso **el conteo de peticiones sale de la lista de Playwright** y los bytes de lo que la API no registra (las fuentes) y de lo que registra en cero (Tailwind, jQuery) salen de la medición a mano (M13). Si esa medición a mano falta, el peso de la tabla B queda como «al menos». La 08-09, con todo propio, no tendrá este hueco; debe usar la misma fuente del conteo.
16. **Cientos de archivos auxiliares en `.playwright-mcp/`** (agregado el 2026-12-17). Cada navegación deja un `page-*.yml` y un `console-*.log` (texto de la pantalla y mensajes de la consola, con datos inventados); no se pueden apagar sin tocar la configuración de Playwright, que edita el desarrollador, y **los borra él al final**.
17. **El estado de la máquina cambia los tiempos** (agregado el 2026-12-18, pasada 2E). Se midieron dos series el mismo día: una **con uso del equipo** (tandas 1 y 2) y otra **con el equipo quieto** (tanda 3, servidor con `--noreload`). La quieta salió **más lenta**, no más rápida: FCP y carga difieren **1,46 a 2,28 veces** según la celda (mediana de las razones: 1,67 en el FCP y 1,82 en la carga); el TTFB casi no cambia (1,13). Causa no determinada [inferido: quizá el ahorro de energía en reposo; `--noreload`, improbable]. **Pesos, peticiones y hosts son idénticos** y son los firmes; **los tiempos son indicativos** y valen para comparar celdas dentro de una misma serie. Las dos series se declaran y no se promedian ni se elige una oficial [dicho]. La 08-09 debe anotar su régimen y no comparar entre regímenes distintos.
18. **Google Fonts no sirve lo mismo a todos los clientes** (agregado el 2026-12-18, pasada 2E). Playwright pide 3 archivos a `fonts.gstatic.com` y ~~Edge, 4 (la `/l/font` de 47,7 KB, de más)~~ Edge también 3 **(corregido el 2026-12-18 [dicho])**, pero con otros pesos (Bebas 8,596 KB frente a 13,768 e Inter 48,26 KB frente a 48,368); además una de las 23 listas de Playwright recibió `/l/font` en lugar de la fuente de Inter (−0,7 KB en R claro, tanda 1), y Edge nunca la pidió. ~~Los 654 kB que midió Edge en «Nuevo pedido» no se concilian con los 658,4 KB de Playwright: con la fuente extra deberían ser más, no menos [no verificado].~~ **Los 654 kB de Edge sí concilian con los 658,4 KB de Playwright** [derivado]: 658,4 − 5,3 = 653,1 KB. La solicitud 18 de Edge es la fila `data:`, que la lista de Playwright no trae.

## Alcance

1. **Decisiones D1 a D8** resueltas (hecho el 2026-12-17) y el método (sección anterior) escrito con ellas.
2. **Siembra reproducible de `manzagrafica_e2e`** (D3): el script, con las tres zonas de Trabajo Semanal, y su guardia.
3. **Sondeos previos** de herramienta, de archivos de salida y de datos (paso 6, hecho en la pasada 2A): lo que decide si el método sirve.
4. **Resumidor** (S8): el script que calcula medianas y rangos de una sola serie, el peso de cada carga y el conteo de peticiones de la lista de Playwright (~~y la reconstrucción en frío~~).
5. **Medición** de las vistas de D2 en una sola serie «sin caché» por pantalla y modo, al ancho de D5, con las repeticiones de D6 ajustada.
6. **Medición a mano** de los recursos que no informen su tamaño (D1, M13): `cdn.tailwindcss.com`, `code.jquery.com` y `fonts.gstatic.com`.
7. **Tablas A a E llenas** (~~A a F~~) y una lectura honesta de las hipótesis H1 a H6.
8. **Notas de estado** (sin cerrar) en AUD-04-005, AUD-01-010 y AUD-03-005 de `auditoria-tecnica.md`.
9. **Entrega** de los pasos exactos al desarrollador para el contraste de producción (D8).
10. **Documentos vivos:** bitácora de ejecución, registro y la sección 11.3 de `pruebas.md`.

## Fuera de alcance

- Cambiar plantillas, estilos, `index.js`, `index.css` o la configuración de Playwright. **Quitar orígenes de la lista blanca** (lo proponen las 08-05 a 08-07, y `.claude/` lo edita el desarrollador): la 08-01 los necesita **abiertos**.
- **Filtrar Trabajo Semanal por semana** (épica futura [dicho]) y mostrar los pedidos sin fecha (15-06).
- Medir el servidor (Épica 05), el arranque en frío, el PDF o las consultas.
- Medir el panel, `/base_datos/`, el formulario de pago o cualquier pantalla fuera de D2.
- Corregir lo que la medición muestre. Si algo salta a la vista (por ejemplo, un recurso que falla), se anota como propuesta en el registro.
- La 08-02 en adelante: sus pasos, su orden y sus decisiones no se inventan aquí.
- Todo lo del cotizador (RDA-031) y ITM-05, y las demás épicas.
- Agregar dependencias (Lighthouse, `playwright` por separado u otra): requeriría consulta y no hace falta.

## Quién hace qué

| Parte | Agente | Desarrollador |
| :---- | :----: | :-----------: |
| Aprobar el inicio | No | Sí |
| Dar las cifras que faltan (D3) | No | Sí |
| Docker y MySQL local encendidos, `manzagrafica_e2e` migrada | No | Sí (el agente no ejecuta `docker`, `mysql` ni `mysqldump`) |
| Escribir y correr el script de siembra en la base `manzagrafica_e2e` | Sí | Revisa el script |
| Escribir el resumidor (S8) | Sí | Revisa |
| **Correr el resumidor sobre `.playwright-mcp/`** (decisión del 2026-12-17) | **No** (no lo ejecuta ni cambia el arnés) | **Sí**, en su consola; pega las tablas al agente |
| Borrar los `page-*.yml` y `console-*.log` de `.playwright-mcp/` | **No** | Sí, al final |
| Medir la **caché real** con F12 (límite 14) | No | Sí |
| Servidor 8001 y medición con Playwright MCP | Sí, si el MCP está conectado | Si no, se consulta antes de cambiar de herramienta (S7) |
| Medir **a mano** los recursos sin tamaño (M13) | **No** (usa las herramientas del navegador del desarrollador) | Sí, una vez |
| Aplicar `migrate` en la base inventada si hiciera falta | **No sin consulta** (`AGENTS.md`, sección 6) | Aprueba o lo hace él |
| Tablas llenas, bitácora y registro | Sí | Revisa |
| Contraste de producción, solo «Nuevo pedido» (D8) | **No** (nunca producción) | Sí; el agente entrega los pasos |
| Commit, etiqueta y despliegue | No | Sí |
| Retirar orígenes de la lista blanca de Playwright (`.claude/`) | Propone, en las 08-05 a 08-07 | Edita |

## Decisiones (D1 a D8, resueltas por el desarrollador el 2026-12-17)

Ninguna contradice una RDA aceptada: D1 aplica la RDA-025 (Playwright MCP solo en `127.0.0.1:8001` y `manzagrafica_e2e`) y la nota del 2026-11-28 de la definición; D3 agrega código nuevo bajo `scripts/diagnostico/` (permitido sin consulta por `AGENTS.md`, sección 6, y con precedente: `scripts/diagnostico/consultas_por_pagina.py`) y **no agrega dependencias**. Abajo, para cada una: **lo que decidió el desarrollador** y, como registro, las opciones que se consideraron.

### D1. Herramienta de medición del navegador · **Resuelta: A, con las herramientas del navegador a mano solo para recursos sin tamaño**

**Dicho:** Playwright MCP; herramientas del navegador, a mano, solo para recursos que no informen tamaño. Es la opción A con la salida condicionada que antes se llamaba C, y se concreta en M13. La 08-09 repite el mismo método (si cambia la herramienta, las cifras no se comparan).

- **A (elegida): Playwright MCP.**
  - *Pros:* el mismo navegador y la misma configuración cada vez, escritos en `pruebas.md`; el agente repite el método sin depender de la memoria de nadie; la API de rendimiento da tiempos y tamaños por recurso en un formato que se puede guardar y comparar; trabaja solo con datos inventados; sin consulta (`browser_evaluate` en `allow` desde el 2026-12-15).
  - *Contras:* sin limitación de red ni de procesador (Límite 5); los recursos de dominios externos pueden venir sin tamaño (Límite 4); Edge se actualiza solo; la caché fría exige cerrar el navegador y volver a ingresar (M6); no verifiqué que `browser_close` deje la caché y la sesión vacías: el paso 6 lo comprueba.
- **B: herramientas del navegador, medidas por el desarrollador.** *Pros:* la pestaña **Red** muestra el tamaño real de todos los dominios y permite «Desactivar caché», limitar la red y el procesador. *Contras:* manual, depende de la mano; el agente no puede repetirlo ni verificarlo; más lento.
- **C (queda como el complemento de A):** herramientas del navegador solo para los bytes que falten. *Pro:* cubre el hueco de A sin renunciar a ella. *Contra:* la 08-09 debe repetir ese paso si algún recurso sigue sin tamaño.

### D2. Vistas a medir · **Resuelta: A**

**Dicho:** detalle de pedido, listado de pedidos, Trabajo Semanal y «Nuevo pedido», más el acceso como referencia.

- **A (elegida): V1, V2, V3 y V4, más el acceso (R) como referencia fría.** *Pros:* son las tres de la 05-00 más «Nuevo pedido» (AUD-04-005); el acceso da la fría pura. *Contras:* el tercer puesto es frágil (146 contra 88); el panel queda fuera.
- **B:** A más el formulario de pago. *Contra:* +25 % de mediciones; el criterio de término habla de «las tres vistas».
- **C:** solo V1 a V4, sin acceso. *Contra:* no hay una referencia fría pura, y el acceso cambia en la 08-03 (deja de tener su propio `<head>`).

### D3. Siembra reproducible de `manzagrafica_e2e` · **Resuelta: A (script en `scripts/diagnostico/`, solo para `manzagrafica_e2e`)**

**Dicho:** script de siembra en `scripts/diagnostico/`, solo para `manzagrafica_e2e`. **Es el destino de la fila «Orden de gestión que siembre la base `manzagrafica_e2e`…»** de la sección 4 del registro (2026-11-28, «candidata: Épica 14 o la 08-01»), que quedaba sin dueño (E8). **El desarrollador eligió un script y no una orden de gestión.**

**Script frente a orden de gestión** (para quien llega): una *orden de gestión* es un comando que se ejecuta con `python manage.py <nombre>` y vive en `pedidos/management/commands/` (como `mantencion_diaria` o `medir_disco`); un *script* es un archivo suelto que se ejecuta con `python scripts/...` y vive fuera de la aplicación.

| | Script en `scripts/diagnostico/` (elegido) | Orden de gestión en `pedidos/management/commands/` (la fila de la sección 4) |
| :-- | :----------------------------------------- | :--------------------------------------------------------------------------- |
| Dónde queda | Fuera del paquete `pedidos`, junto a `consultas_por_pagina.py`, que ya usa las factorías | Dentro de la aplicación |
| Importa código de pruebas | Sí, y es normal en `scripts/` (ya ocurre) | Sería código de la aplicación importando `pedidos.tests.factorias`: mezcla producción con pruebas |
| Descubrimiento | Hay que saber que existe (se documenta en `pruebas.md`) | Aparece en `python manage.py help` |
| Riesgo de correrla donde no debe | Hay que escribir la ruta; no está a un `manage.py` de distancia | Está al alcance en cualquier servidor donde viaje la aplicación; la guardia es lo único que la frena |
| Prueba | Como `test_script_consultas.py` (importa el script) | `call_command` |
| Costo de arranque | Ninguno | Ninguno (Django las busca solo al ejecutarlas) |
| En producción | El repositorio entero se despliega: el archivo **también** llega al servidor, pero fuera de la aplicación y sin comando | Ídem, dentro de la aplicación |

Si más adelante se prefiere la orden de gestión, mover el script es un cambio pequeño: la lógica es la misma.

**Qué hace (propuesta):**
- Se **niega a correr** si `DB_NAME` no es `manzagrafica_e2e` o si el servidor de la base no es local (como `consultas_por_pagina.py` con la réplica) y sale sin tocar ninguna fila.
- **Vacía las tablas de negocio y las vuelve a llenar**; **sin azar** (nombres con contador, `Cliente de Prueba N`, teléfonos `+56 9 0000 NNNN`).
- **Fechas relativas a hoy en hora de Chile** (`timezone.localdate()`), para que las zonas de Trabajo Semanal sean siempre las mismas. Imprime la **fecha base** y los recuentos.
- **Se siembra el mismo día de la medición:** si la siembra y la medición quedan a uno y otro lado de la medianoche de Chile, las zonas se corren un día (un urgente de hoy + 0 pasa a crítico) y hay que volver a sembrar.

**Volumen (propuesta; lo elegido por el redactor está marcado, el resto es [dicho] o documentado):**

| Tabla o zona | Cantidad | Origen |
| :----------- | :------- | :----- |
| Clientes | 872 | [consola, 2026-11-27]: última cifra documentada, **no de hoy** (E4) |
| Productos | 55 | [consola, 2026-10-20]: última cifra documentada, **no de hoy** |
| Pedidos **críticos** (no terminados, entrega antes de hoy) | **5** | [dicho, 2026-12-17]: producción |
| Pedidos **urgentes** (no terminados, entrega de hoy a hoy + 7) | **27** | [dicho, 2026-12-17]: producción |
| Pedidos **futuros** (no terminados, entrega a más de 7 días) | **2** | [dicho, 2026-12-17]: producción |
| Pedidos `TERMINADO` | 20, uno de ellos el de detalle (4 ítems y 2 pagos) | Elegido por el redactor; solo asegura varias páginas en el listado; **no aparece en Trabajo Semanal** |
| Pedidos sin fecha de entrega | `PENDIENTE_DESARROLLADOR` (**no se siembran hasta que se dé la cifra**) | No aparecen en ninguna zona (E9); solo moverían el porcentaje de presión |

- **Reparto determinista de las zonas (propuesta):** 5 críticos en cinco días distintos (de hoy − 5 a hoy − 1); 27 urgentes repartidos por turno en los ocho días de hoy a hoy + 7 (~~cuatro días con 4 pedidos y cuatro con 3~~ **tres días con 4 pedidos y cinco con 3**: 27 = 3 × 4 + 5 × 3; la cuenta anterior sumaba 28 y se corrigió en la pasada 1, el 2026-12-17; los tres primeros días —hoy, hoy + 1 y hoy + 2— empatan en 4 y `dia_peak` desempata por la fecha más cercana, o sea hoy; los extremos del rango quedan cubiertos); 2 futuros, a hoy + 8 y a hoy + 15. Estados alternados entre `PENDIENTE` y `EN_PROCESO`; ninguno `TERMINADO`.
- **Las zonas se comprueban con el propio selector** (`tablero_semanal(hoy)`): la guardia G2 exige que clasifique exactamente 5, 27 y 2.
- **`PENDIENTE_DESARROLLADOR`:** cifras **de hoy** de clientes y productos (las de arriba son anteriores) y de pedidos sin fecha. Las tres zonas **sí** constan (5, 27 y 2) y no se inventan otras.

**Opciones consideradas:** *A (elegida)*, el script, con los pros y contras de la tabla. *B:* carga manual por la interfaz (no es realista con 872 clientes; subestima «Nuevo pedido»; no es idéntica en la 08-09). *C:* medir el desarrollador en la réplica con las herramientas del navegador (el agente no puede abrirla, RDA-025; la réplica no es producción).

### D4. Estado de la caché · **Resuelta: A (fría y tibia, por separado) · ajustada tras el sondeo (2026-12-17): una sola serie «sin caché»**

**Ajustado tras el sondeo [dicho, 2026-12-17]:** Playwright MCP no usa la caché del navegador [inferido, no verificado]: cada carga vuelve a descargar todo (E10). Por eso **se elimina la distinción fría/tibia**: una sola serie por pantalla y modo, todas «sin caché», sin reconstrucción por URL única (M6). **La caché real la mide el desarrollador con F12** (límite 14). ~~**Dicho:** caché fría y tibia, por separado. Son dos estados que no se mezclan ni se promedian (M6).~~ Lo que sigue es el registro de lo que se decidió antes del sondeo:

**Dicho (antes del sondeo):** caché fría y tibia, por separado. Son dos estados que **no se mezclan** ni se promedian (M6). *Opciones consideradas:* B solo tibia (oculta el mayor costo de Tailwind, que se descarga solo la primera vez); C fría en cada repetición (el acceso ya guardó lo compartido: no es fría por vista).

### D5. Ancho y modo · **Resuelta: B (1280 × 800, claro y oscuro)**

**Dicho:** 1280 × 800, claro y oscuro. *Opciones consideradas:* A también 360 × 800 (duplica el trabajo y a 360 px el menú lateral no se oculta, defecto registrado el 2026-11-28); C solo oscuro (no mide el modo claro). No se sabe si el equipo usa escritorio o celular: queda como límite 7.

### D6. Repeticiones y estadístico · **Resuelta: A · ajustada tras el sondeo (2026-12-17)**

**Ajustado tras el sondeo [dicho]:** por pantalla (R y V1 a V4) y modo, **1 carga de calentamiento (no cuenta) y 5 medidas**, sin sesiones frías y sin cerrar el navegador entre cargas; mediana y rango, criterio de ruido de M7. *Costo estimado* [derivado]: 10 celdas × (6 cargas × 2 llamadas, navegar y medir, más 1 lista de peticiones) = 130 llamadas, más el ingreso. **Dicho (antes del sondeo):** 5 cargas tibias (más 1 de calentamiento) y 3 frías; mediana y rango. Con el criterio de ruido de M7 y sin p95 (regla de la 05-06). *Costo estimado* [derivado]: 8 celdas tibias × 6 cargas × 2 llamadas (navegar y medir) ≈ 96; 6 sesiones frías × 5 cargas × 2 llamadas ≈ 60, más el ingreso de cada sesión. Del orden de 180 llamadas. *Opciones consideradas:* B 3 y 3 (medianas frágiles); C 10 y 5 (el doble de llamadas).

### D7. Qué es «listo para usar» y qué métricas se toman · **Resuelta: A, con «listo» corregido**

**Dicho:** métricas propuestas, con «listo» corregido. Se toman FCP, LCP, `DOMContentLoaded`, `load`, CLS y `T_tailwind`; **«listo» = el mayor entre el fin de `load` y el fin de la última respuesta de un recurso, solo si el script detectó de verdad 2 s sin recursos nuevos, con tope de 15 s** (M8). La primera versión esperaba 2 s fijos: eso **no** era detectar quietud. *Opciones consideradas:* B además Lighthouse del desarrollador (otra herramienta; el puntaje cambia con la versión); C solo `load` (no responde a AUD-04-005).

### D8. Contraste con producción · **Resuelta: A, solo «Nuevo pedido», medido por el desarrollador**

**Dicho:** una vez en producción, solo «Nuevo pedido», medido por el desarrollador. **El agente nunca toca producción.** Pasos que entrega el agente en la bitácora (`_planificacion/README.md`, «Evidencia de producción»): con las herramientas del navegador, **3 cargas con la caché desactivada y 3 con ella**, sin limitar la red y desde su conexión habitual; **entrega solo cifras** (tiempos, peso, peticiones), nunca capturas ni datos. Se repite igual en la 08-09. *Pros:* ata las cifras locales con lo que vive el cliente; muestra si producción comprime y si los CDN informan su tamaño; en producción «Nuevo pedido» ya trae los clientes reales. *Contras:* tiempo suyo; mide su red; una primera carga tras hibernación incluye el arranque del servidor, y conviene anotarlo. No bloquea ningún paso. *Opciones consideradas:* B ninguno; C lo mismo en la réplica local.

## Supuestos del redactor (sin decisión; el desarrollador puede vetarlos al aprobar el inicio)

- **S1 · Entorno:** Docker y MySQL local están encendidos, `manzagrafica_e2e` existe y está migrada. Si faltara `migrate`, **se consulta** (regla de `AGENTS.md`, sección 6); el agente no lo aplica por su cuenta.
- **S2 · Nombres:** `sembrar_base_e2e.py` y `resumir_medicion_navegador.py` (en `scripts/diagnostico/`) y la bitácora `bitacora-08-01-ejecucion.md` son propuestas.
- **S3 · Dónde van las cifras:** las tablas A a E (ajustado tras el sondeo; antes A a F) se llenan en la sección «Resultado de la ejecución» de este archivo y las cifras por carga en la bitácora de ejecución; las salidas crudas viven solo en `.playwright-mcp/` (M10).
- **S4 · Sin despliegue propio:** la iteración no cambia el comportamiento de la aplicación; los scripts viajan con el siguiente despliegue sin efecto. No hay etiqueta propuesta.
- **S5 · No se toca nada de lo medido:** ni plantillas ni `index.js`. Si el agente ve algo roto, lo anota como propuesta.
- **S6 · Una sola versión de la aplicación:** se mide `main` en el commit que haya al iniciar (se anota); si cambia a mitad de la medición, se vuelve a empezar la tanda.
- **S7 · Las comprobaciones previas mandan:** si el sondeo del paso 6 muestra que el método no sirve (por ejemplo, `browser_close` no vacía la caché, o el hook no deja guardar la salida de `browser_evaluate` en `.playwright-mcp/`), se detiene y se consulta; **no se improvisa otro método**.
- **S8 · El resumidor es un script del repositorio, no un cálculo suelto.** El desarrollador pidió que las medianas se calculen por código (punto 4 de las correcciones); no dijo dónde vive. Propongo `scripts/diagnostico/resumir_medicion_navegador.py` porque **la 08-09 debe repetir exactamente la misma cuenta**, y un script en la carpeta temporal del agente se pierde. Es código nuevo, de solo lectura y sin dependencias. **Alternativa si no lo quieres en el repositorio:** vive en la carpeta temporal y su texto completo se copia a la bitácora (es repetible, pero más frágil). Se resuelve al aprobar el inicio. **Resuelto el 2026-12-17 [dicho]:** el resumidor vive en `scripts/diagnostico/resumir_medicion_navegador.py`.

## Pasos

Cada paso se anota en la bitácora de ejecución. **Qué bloquea qué:** las decisiones están resueltas; lo que falta para empezar es **la aprobación de inicio** y **las cifras de hoy** de D3 (clientes, productos y pedidos sin fecha), que **no bloquean** el script: si no llegan, se siembra lo acordado y se anota. El paso 6 decide si el método sirve.

**Por qué este orden:** (1) se comprueba que nada cambió desde la redacción; (2) se siembran los datos **antes** de medir, porque cambian el resultado (E4, E9); (3) se hace un **sondeo** de lo que no pude verificar (tamaños de otros dominios, caché al cerrar, hook de `browser_evaluate` y de su `filename`, quietud) antes de gastar las ~180 llamadas de la medición; (4) se escribe el resumidor y se prueba con datos de ejemplo **antes** de medir, para que el cálculo no dependa de la medición; (5) se mide primero lo más barato (el acceso, antes de ingresar); (6) se llena la tabla con lo que salió, sin interpretar de más; (7) se apaga todo y se escribe.

### Bloque A · Antes de tocar nada

0. **Deriva.** `git log --oneline 5514eb2..HEAD -- pedidos/templates pedidos/static pedidos/urls.py pedidos/forms.py pedidos/selectors PedidosApp/settings.py` y `git status --short`. Si cambiaron `base.html`, `login.html`, `index.js`, `index.css`, `forms.py`, `selectors/trabajo_semanal.py`, `settings.py` o las rutas, **se vuelven a leer E1 a E5 y E9 y se avisa**: los números de este documento valen para `5514eb2`.
1. **Aprobación.** El desarrollador aprueba el inicio, da (si las tiene) las cifras de hoy de D3 y resuelve S8. El agente deja las filas de D1 a D8 en «Cerradas» (ya están) y abre la bitácora de ejecución.
2. **Entorno.** `/mcp` muestra `playwright` conectado; Docker y MySQL, encendidos (los enciende el desarrollador); `python manage.py check` y `python manage.py makemigrations --check --dry-run` sin cambios; `showmigrations` de `manzagrafica_e2e` al día (S1).

### Bloque B · Datos y herramientas de cálculo

3. **Siembra (D3).** Escribir primero las guardias que fallan (G1 y G2) y luego `scripts/diagnostico/sembrar_base_e2e.py`, con el volumen y el reparto de zonas de D3. Se corre **solo** con `DATABASE_URL= DB_NAME=manzagrafica_e2e`, el mismo día de la medición. No se ejecuta contra la réplica ni contra ninguna otra base.
4. **Recuento y datos de cada vista.** Anotar clientes, productos, pedidos totales, **críticos, urgentes y futuros según `tablero_semanal`**, terminados, la fecha base y los ítems y pagos del pedido de detalle. Anotar **qué pedido** es el del detalle sin dejar su número en un documento («el pedido sembrado de detalle»).
5. **Resumidor (S8).** Escribir primero la guardia G3 (mediana, rango, conteo de quietud ~~y reconstrucción en frío~~, peso por carga y conteo desde la lista de Playwright, sobre archivos de ejemplo escritos por la prueba) y luego `resumir_medicion_navegador.py`. Sin dependencias. **Adaptado tras el sondeo (pasada 2B-0)** con las pruebas primero, en rojo.

### Bloque C · Sondeos (no son mediciones)

6. **Sondeo del método. Hecho en la pasada 2A (2026-12-17):** Sí en (a), (b), (h), (i) y (j); No en (c), (d), (e), (f) y (g), que originaron los ajustes (ver «Ajustes tras el sondeo» y «Resultado de la ejecución»). El texto siguiente es lo que se comprobó. Levantar el servidor 8001 en segundo plano; entrar por `…/accounts/login/?next=/pedidos/lista/` con `E2E_USUARIO` y `E2E_CLAVE`; y comprobar, sin anotar cifras como resultado:
   - (a) `index.css` e `index.js` responden 200 (E5);
   - (b) el script de M8 corre sin pedir permiso y devuelve todos los campos (incluido `responseStatus`, `transferSize`, `navigator.connection` y la pintura): si Edge sin ventana no entrega FCP o LCP, se anota y se consulta;
   - (c) **`filename` en `browser_evaluate`:** guardar el resultado en `.playwright-mcp/` funciona (el hook lo deja pasar), el archivo es **JSON válido** y el resumidor lo lee. Si el hook lo bloquea o el formato no sirve, **se detiene y se consulta** (S7): la alternativa (que el agente reciba el resultado y lo escriba él en `.playwright-mcp/`) pasa las salidas crudas por la conversación y no está aprobada;
   - (d) **tamaño de los recursos de otros dominios:** contar los recursos de `cdn.tailwindcss.com`, `fonts.googleapis.com`, `fonts.gstatic.com`, `cdn.jsdelivr.net` y `code.jquery.com` con `transferSize`, `encodedBodySize` y `decodedBodySize` **todos en cero**. **Si hay alguno, se pide el paso a mano de M13** al desarrollador;
   - (e) `browser_close` y volver a entrar: la sesión y la caché quedan vacías (el acceso pide credenciales y los recursos externos vuelven a transferirse);
   - (f) la cuenta de `browser_network_requests` (`static: true`) coincide con `recursos.length + 1`;
   - (g) un `browser_navigate` a la misma dirección **no** recarga a la fuerza: los estáticos aparecen en caché o con 304;
   - (h) el valor del mismo script en modo claro (`esquema`, `claseDark`) tras `browser_emulate_media` y recarga (E3);
   - (i) **la quietud:** en el acceso y en «Nuevo pedido», `quietud` sale `true` y `esperaMs` es un valor razonable (el primer cálculo ya parte de lo que pasó antes de ejecutar el script, así que puede ser menor que 2.000); si sale `false` en una página normal, se consulta antes de seguir (el tope no se debe alcanzar en una carga sana);
   - (j) el resultado de **Trabajo Semanal** muestra las tres zonas con 5, 27 y 2 pedidos (se cuenta en la página con un `browser_evaluate` de solo lectura).
7. **Congelar el método.** ~~Si el sondeo pasó,~~ **Con el método ya ajustado (pasada 2B-0)** y cuando el desarrollador lo apruebe, copiar a la bitácora el script exacto (con el `JSON.stringify`), la secuencia de pasos de M6 y la hoja de la sesión (M11). **Desde aquí no se cambia nada del método** (S7).

### Bloque D · Medición

8. **Hoja de la sesión** (tabla D).
9. **Una serie por pantalla y modo (M6).** Sembrar de nuevo si cambió el día de Chile. El acceso (R) se mide **antes** de ingresar; después se ingresa una vez y se recorren V1, V2, V3 y V4. Para cada pantalla y cada modo (`browser_emulate_media` y recarga entre un modo y otro): una navegación y M8 de **calentamiento** (n = 0, no cuenta) y **5 navegaciones con M8** (n = 1 a 5), cada carga en un archivo `m-<vista>-<modo>-<n>.json`; sin cerrar el navegador entre cargas. Después de la última carga, **una** llamada a `browser_network_requests` (`static: true`) guardada en `p-<vista>-<modo>.txt`. Entrada para las tablas A, B y C.
10. **Ruido.** Si el desarrollador, al correr el resumidor, ve una celda con ruido (M7), se repite **una vez** esa celda (tanda 2, sufijo `-r2`) y se informan las dos.
11. **Cargas descartadas y topes** (M9): contarlas y anotar el motivo y, en los topes, el recurso que seguía llegando.
12. **Apagar.** Detener el servidor y comprobar que quedó apagado: `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8001/accounts/login/` debe responder `000`. Cerrar el navegador.
13. **Recursos sin tamaño a mano** (M13): el agente ya entregó los pasos exactos (bitácora de ejecución, «Pasada 2A»); el desarrollador mide `cdn.tailwindcss.com`, `code.jquery.com` y `fonts.gstatic.com` y entrega la tabla E, que el agente guarda como `recursos.json` fuera de `.playwright-mcp/` o que el desarrollador pasa directamente al resumidor con `--a-mano`.

### Bloque E · Cierre

14. **Resumen por código.** **El desarrollador corre el resumidor** sobre `.playwright-mcp/` (con `--a-mano` si hay tabla E) y pega la salida; el agente copia a la bitácora **las tablas A a C y la fila por carga**. Ninguna cifra se calcula a mano y el agente no ejecuta el resumidor sobre esa carpeta.
15. **Lectura de resultados.** Para cada hipótesis H1 a H6: confirmada, contradicha o no concluyente, con la cifra al lado. Sin causas inventadas: lo que solo se pueda inferir, se marca [inferido].
16. **Notas de estado, sin cerrar:** AUD-04-005 (la parte del navegador tiene línea base; sigue abierta), AUD-01-010 y AUD-03-005 en `auditoria-tecnica.md`. Actualizar `pruebas.md`, 11.3, paso 4 (la orden de siembra deja de estar «sin destino») y mover la fila de la sección 4 del registro a «Resuelto».
17. **Entrega al desarrollador:** resumen, archivos modificados, los pasos del contraste de producción (D8) y el mensaje de commit sugerido (`AGENTS.md`, sección 10, paso 8). Estado `En revisión`.
18. **La 08-09 repite este documento:** al cerrar, se deja un aviso en el registro de que la 08-09 usa el método congelado, la misma siembra, el mismo resumidor y el mismo orden.

## Pruebas y guardias nuevas

| Prueba o guardia | Qué fija |
| :--------------- | :------- |
| **G1** (nueva, en rojo primero) | El script de siembra **se niega** a correr si `DB_NAME` no es `manzagrafica_e2e`, si el servidor de la base no es local o si falta el nombre. Sale con código distinto de cero **sin tocar ninguna fila** |
| **G2** | Con la base de pruebas de Django (efímera, MySQL), el script crea el volumen declarado, es repetible (dos corridas dejan los mismos recuentos) y **`tablero_semanal(hoy)` clasifica exactamente 5 críticos, 27 urgentes y 2 futuros**, sin ningún `TERMINADO` en ellos |
| **G3** (ajustada tras el sondeo) | El resumidor, con archivos de ejemplo escritos por la prueba: calcula bien la mediana y el rango (cinco valores, y también con un número par), cuenta «n con quietud / n total», deja fuera del «listo» las cargas con tope, ~~y reconstruye el peso en frío contando cada URL una vez~~ **toma el peso de cada carga (sin deduplicar), el conteo de peticiones de la lista de Playwright (con el de la API al lado), completa y agrega lo medido a mano y lee los archivos en el formato exacto que guarda Playwright (JSON de una cadena y lista de texto plano)**; no hay series fría ni tibia |

No se agregan pruebas de comportamiento de la aplicación: la iteración no la cambia. La suite completa no es criterio (no se toca `pedidos/` salvo las pruebas nuevas), pero se corre antes de entregar (`python manage.py test pedidos`) para comprobar que los scripts nuevos no la rompen.

## Cómo se demuestra cada cosa

1. **Que el método es repetible:** la hoja de la sesión, el script exacto, el orden y el resumidor quedan en la bitácora; la 08-09 los reutiliza sin cambios. **Prueba de repetibilidad:** la celda más ruidosa se corre dos veces (M7); si el rango es mayor que el 50 % de la mediana, se informa.
2. **Que la tabla refleja lo medido:** cada cifra de las tablas A a C sale del resumidor (que corre el desarrollador) sobre los archivos crudos; la bitácora conserva la fila por carga.
3. **Que los datos son los mismos en la 08-09:** el recuento sembrado (tabla D), por zona y con la fecha base, coincide.
4. **Que la quietud es real:** el sondeo 6(i) y los topes contados.
5. **Que no se tocó la aplicación:** `git diff --stat` solo muestra documentos y los scripts nuevos con sus pruebas; `makemigrations --check --dry-run` sin cambios.

## Criterios de aceptación

- [x] Aprobación de inicio del desarrollador y S8 resuelta; D1 a D8 resueltas (hecho el 2026-12-17) y «Método» sin cambios respecto de lo aprobado (aprobación y S8 dichas el 2026-12-17; el script de M8 y los pasos M1 a M13 no se tocaron en la pasada 1).
- [x] La siembra existe y `manzagrafica_e2e` tiene el volumen declarado; **Trabajo Semanal muestra 5 críticos, 27 urgentes y 2 futuros**; el recuento queda en la bitácora; G1 se vio en rojo antes de escribir el script. *(Pasadas 1 y 2A; zonas 5, 27 y 2 verificadas con el selector antes y después de cada serie.)*
- [x] El resumidor existe, G3 pasa y las medianas de la bitácora salen de él (**lo corre el desarrollador** y pega las tablas; el agente no lo ejecuta sobre `.playwright-mcp/`). *Existe y G3 pasa (53 pruebas, adaptado tras el sondeo en la pasada 2B-0); las medianas de la bitácora son las de su salida, copiadas tal cual (pasada 2E).*
- [x] El sondeo del paso 6 hecho (a a j) y sus resultados anotados; el `filename` guarda pero no en JSON y cinco apartados fallaron: se consultó (S7), el desarrollador decidió los ajustes el 2026-12-17 y se pidió M13 (pasada 2A y 2B-0).
- [x] Método congelado en la bitácora: script exacto (con `JSON.stringify`), secuencia de M6, orden de las vistas y hoja de la sesión. *Aprobado por el desarrollador y congelado el 2026-12-17 (pasada 2B); la hoja de la sesión quedó completada con lo visto al recolectar. Ver la bitácora, «Pasada 2B».*
- [x] Tablas A a E (~~A a F~~) llenas para las vistas de D2, con mediana y rango, con la columna Q y con las cargas descartadas y los topes contados; ninguna casilla inventada: lo que no se pudo medir dice «no medible» y por qué. *(En la bitácora de ejecución, «Pasada 2E»: 0 descartadas y 0 topes; lo que no se sabe, como `CSP_OBSERVACION`, la versión de `@playwright/mcp` y el `navigator.connection` de la tanda 3, está dicho.)*
- [x] Las seis hipótesis H1 a H6 tienen su veredicto. *(H5 «no se responde», con su razón.)*
- [x] Los límites 1 a 16 aparecen en la bitácora de ejecución, con los que hayan cambiado. *(Más los límites 17 y 18, nuevos.)*
- [x] El servidor 8001 quedó apagado (`000`), el navegador cerrado y `.playwright-mcp/` sin capturas de pantallas (solo salidas de cifras). *(`000` comprobado el 2026-12-18; ninguna captura es de la 08-01: las que hay en `.playwright-mcp/` son de revisiones anteriores, del 2026-11-28 al 2026-12-06, y las borra el desarrollador junto con los `page-*.yml` y `console-*.log`.)*
- [x] Notas de estado en AUD-04-005, AUD-01-010 y AUD-03-005, **sin cerrar ninguno**; la fila de siembra de la sección 4 marcada resuelta.
- [x] Los pasos del contraste de producción entregados. *(En la bitácora; los ejecuta el desarrollador y no bloquean nada.)*
- [x] `AGENTS.md`, `DESIGN.md`, `README.md` y `_planificacion/README.md` sin editar; sin migraciones; sin dependencias nuevas; `.env`, `.claude/` y `.mcp.json` sin leer ni editar.
- [x] Bitácora de ejecución y registro al día; ~~estado `En revisión`~~ estado `Terminada` por instrucción expresa del desarrollador (pasada 2F); commit sugerido de una línea y de 200 caracteres o menos.

## Riesgos

| Riesgo | Efecto | Mitigación |
| :----- | :----- | :--------- |
| **Los CDN no informan su tamaño** (Límite 4) | El peso de la 08-01 queda subestimado y la mejora de la 08-09 parece mayor de lo que fue | Sondeo 6(d) (hecho: Tailwind, jQuery y las fuentes de `fonts.gstatic.com`); medición a mano de esos recursos (M13, D1); columnas «sin tamaño» y «a mano» en la tabla B |
| **La red del día** cambia las cifras de los CDN | Una medición mala del «antes» exagera o esconde la mejora | `navigator.connection` en la hoja; 5 repeticiones; criterio de ruido; descarte de cargas con fallos de red; repetir una tanda si cambió la conexión |
| **Poco volumen en «Nuevo pedido»** | Se subestima la pantalla que más preocupa | D3 con 872 clientes; las cifras de hoy `PENDIENTE_DESARROLLADOR` quedan anotadas |
| **Las zonas de Trabajo Semanal no son las de producción** o cambian de día | V3 mide otra pantalla | Reparto determinista por fecha relativa; guardia G2 con el selector real; sembrar el mismo día; fecha base en la hoja |
| **La siembra y la medición cruzan la medianoche de Chile** | Un urgente pasa a crítico y las zonas se corren | Se siembra el mismo día; si se cruza, se vuelve a sembrar y se repite la tanda |
| **Las cifras de zonas envejecen** (5, 27 y 2 son del 2026-12-17) | La 08-09 compara contra una pantalla que ya no se parece a producción | Se siembra lo acordado en ambas; se anota la diferencia con producción |
| **Una épica futura filtra Trabajo Semanal** antes de la 08-09 | V3 deja de ser comparable | Aviso en el registro (paso 18); la 08-09 lo declara |
| ~~**La caché fría no es fría por vista** (Límite 6)~~ ~~**`browser_close` no vacía la caché**~~ | ~~Se creen tiempos fríos que no lo son~~ | **Superados por el sondeo:** no hay caché con Playwright MCP; una sola serie «sin caché» |
| **Se crea que la medición dice algo sobre la caché real** (Límite 14) | Se atribuye a la Épica 08 una ganancia de caché que no se midió | Se dice «sin caché» en cada tabla; la caché real la mide el desarrollador con F12 |
| **La API de rendimiento no ve todas las peticiones** (Límite 15) | Peticiones y peso quedan subestimados, y distintos en la 08-09 | El conteo sale de la lista de Playwright, con el de la API al lado; lo que la API no ve se mide a mano (M13); la 08-09 usa la misma fuente |
| ~~**El hook bloquea el `filename` de `browser_evaluate`** o el archivo no es JSON limpio~~ | No se pueden guardar las salidas crudas fuera de la conversación | **Resuelto en el sondeo:** el hook deja pasar, y con `JSON.stringify` en M8 el archivo es el JSON de una cadena que el lector ya decodifica (se comprobó con Read que termina bien, sin cortes) |
| **El hook rechaza una función de `browser_evaluate`** que contenga `http://127.0.0.1` o use `location` | Se interrumpe la medición | M8 no usa ninguna de las dos cosas; cualquier función de apoyo debe evitarlas |
| **El hook de `browser_evaluate` pregunta o bloquea el script** | Se interrumpe la medición | Sondeo 6(b) antes de gastar las llamadas; el script es de solo lectura; si el hook lo bloquea, se consulta y se ajusta el script **antes** de congelarlo |
| **La página nunca alcanza la quietud** (el tope de 15 s) | «Listo» sin valor | La carga no se descarta; se anota el recurso que seguía llegando; la celda se marca «no estable» si pasa más de una vez |
| **Una petición en curso que la API no ve** | «Listo» demasiado optimista | `readyState`, fuentes cargadas y contraste con `browser_network_requests` (Límite 10) |
| **Un error del resumidor** | Medianas mal calculadas, iguales en la 08-01 y la 08-09 | G3; la bitácora conserva la fila por carga para rehacer cualquier mediana a mano |
| **`.playwright-mcp/` se limpia** | Se pierden las salidas crudas | Las cifras y la fila por carga están en la bitácora (M10) |
| **Edge entrega otra versión en la 08-09** | Las cifras se desplazan sin que cambie la aplicación | Se anota la versión; si cambió la mayor, se avisa; las comparaciones se leen en proporción |
| **La lista blanca pierde un CDN antes de tiempo** (alguien aplica la propuesta de la 08-05 a 08-07) | La 08-01 no se puede volver a correr, ni validar una cifra | Los orígenes se retiran **después** de medir; esta iteración va primero |
| **Un cambio de otra iteración toca `base.html` antes de medir** (Épica 14, por ejemplo) | El «antes» deja de ser el actual | Paso 0; se anota el commit en la hoja |
| **El destello oscuro del modo claro** (E3) | El FCP claro y el oscuro no se parecen | Se informan por separado y no se promedian |
| **`sweetalert2@11` es una etiqueta flotante** | El contenido del CDN puede cambiar entre la 08-01 y la 08-09 | Se anota la ruta resuelta de cada recurso; la 08-09 ya no lo pide |
| **La mantención diaria corre si se abre el panel** | Un respaldo real fuera de lugar | Entrar siempre con `next`; no abrir `/` (E6) |
| **El agente mide contra la base equivocada** | Datos reales hacia el modelo | `DATABASE_URL=` vacía y `DB_NAME=manzagrafica_e2e` (el hook lo exige); la guardia G1 del script |
| **Esperar demasiado de la medición** | Se la usa para afirmar algo sobre producción | Límites 1 y 2; el informe final los repite |
| **Unas 130 llamadas al navegador** (antes ~180) | Sesión larga y errores | Un solo `browser_evaluate` por carga con salida a archivo y una sola lista de peticiones por pantalla y modo; D6 acotada |
| **Cientos de `page-*.yml` y `console-*.log` en `.playwright-mcp/`** (Límite 16) | Ruido y texto de pantallas en la carpeta | No se borran: los borra el desarrollador al final |
| **El resumidor no lo corre el agente** | La medición espera al desarrollador para pasar de las cargas a las tablas | Los archivos quedan en `.playwright-mcp/` y el desarrollador pega la salida; la bitácora conserva la fila por carga |

## Contradicciones y avisos

1. **El detalle de pedido cambió de ruta.** La 05-00 y `linea-base-produccion.md` hablan de `GET /N/`; desde la 07-04 el detalle vive en `pedidos/<n>/` y `/<n>/` redirige de forma permanente (`pedidos/urls.py:17` y `:20`). La 08-01 mide **`/pedidos/<n>/`**, sin pasar por la redirección. Las cifras de uso (971) son de la ruta antigua; el ranking no cambia [inferido].
2. **Las tres vistas son de una ventana anterior a la 07-04** y el tercer puesto es frágil (146 contra 88): ver «Las vistas a medir».
3. **La «orden de siembra» sí está en el registro, y esta iteración la convierte en un script** (corregido el 2026-12-17; la primera versión decía que no estaba). La fila vive en la sección 4 («Propuestas, notas y riesgos registrados», 2026-11-28) con el texto «Orden de gestión que siembre la base `manzagrafica_e2e`…» y «candidata: Épica 14 o la 08-01». `pruebas.md` (11.3, paso 4) y la fila cerrada de la 14-05 la citan igual. **La diferencia con la propuesta original** es que D3 elige un **script en `scripts/diagnostico/`** y no una **orden de gestión** de `pedidos/management/commands/`: queda fuera del paquete de la aplicación (que no importa código de pruebas) y sigue el precedente de `consultas_por_pagina.py`. El nombre de la fila («orden de gestión») ya no describe lo que se hace; al ejecutar, la fila se marca resuelta y se explica el cambio. **Mi búsqueda anterior falló porque rastreé «siembra» y «orden de siembra» y la fila dice «orden de gestión que siembre».**
4. **`auditoria-tecnica.md:32` remite AUD-01-010 a la «Iteración 05-04»**; la compilación de Tailwind es hoy la **08-05** (RDA-014; `definicion-epica-08.md` y su nota del 2026-10-27). **No edité la fila**; lo anoto para que se corrija con la nota de estado del paso 16.
5. **«Unos 400 KB» y «la página aparece sin estilos» son estimaciones de la definición** (alcance y «Por qué esta épica»), no mediciones [inferido]. La 08-01 las comprueba (H1, H4 y `T_tailwind`). Si la medición no las confirma, se dice sin suavizarlo.
6. **La definición pide «tiempo hasta el primer contenido pintado»; AUD-04-005 pide «tiempo total hasta que la página es usable».** No son lo mismo. D7 reúne los dos (FCP y «listo»).
7. **La parte del navegador de AUD-04-005 no explica por sí sola «unos 10 s»** (Límite 2): la iteración no puede cerrarla; solo avanza. La definición la menciona como medición de la 08-01 (alcance 10).
8. **No pude leer `.claude/mcp/playwright.config.json` ni `.mcp.json`** (lectura denegada; no lo reintenté, `AGENTS.md`, sección 6). El ancho de partida, la lista blanca y la hora de Santiago son lo que dice `pruebas.md`, 11.6, no lo que dice el archivo. Si el archivo discrepa, manda el archivo; el paso 6 comprueba lo observable.
9. **El panel es la primera pantalla de todo usuario** (`LOGIN_REDIRECT_URL = '/'`) y **no se mide**: está fuera de las tres vistas, corre la mantención diaria y el hook pregunta (`AGENTS.md`, sección 5, paso 5).
10. **La definición de la épica dice «28 plantillas» en `pedidos/templates/pedidos/`**; hoy hay 30 `.html` en esa carpeta, 2 más en `errors/` y la de acceso en `registration/` [derivado de un `ls` de solo lectura]. No afecta a la 08-01; es un dato para quien redacte la 08-02 y **no lo edité**.
11. **Documentos protegidos.** `AGENTS.md`, `DESIGN.md`, `README.md` y `_planificacion/README.md`: **no los edité**. `DESIGN.md` no lo leí (la iteración no toca plantillas ni estilos). No tengo propuestas de cambio para ellos.
12. **El valor de `DEBUG` del 8001 no se conoce** (el `.env` no se lee): si fuera `False`, `runserver` no serviría los estáticos y la página saldría sin `index.css` ni `index.js`. El paso 6(a) lo detecta.
13. **«Trabajo semanal» no es semanal** (E9): el nombre sugiere un filtro por semana y el código muestra todos los pedidos no terminados. Un pedido `ENTREGADO` también cuenta como activo (solo `TERMINADO` queda fuera), aunque la regla de TAB-02 diga que el dueño no usa `ENTREGADO` [verificado en el selector; la regla, en la 07-04, E9]. La siembra no usa `ENTREGADO`.
14. **El código y la pantalla llaman distinto a la tercera zona** (`normales` en `selectors/trabajo_semanal.py:24`, «futuros» en `trabajo_semanal.html:212-219`). Aquí se dice «futuros», como el desarrollador.
15. **Marcas de producción.** Las cifras de producción de este documento (971, 893, 146, 88, 81 peticiones; arranque de 5,00 a 7,97 s; 872 clientes; 55 productos; 870 pedidos) vienen de otros documentos del repositorio y llevan su marca original; **las zonas de Trabajo Semanal (5, 27 y 2) las dijo el desarrollador el 2026-12-17**. Esta redacción no vio producción ni midió nada.

## Resultado de la ejecución

*(Se escribe al ejecutar. Las tablas A a F de «Método» se llenan aquí con la salida del resumidor y las cifras por carga van a la bitácora de ejecución.)*

### Pasada 1 (2026-12-17): pasos 0 a 5

Detalle en la [bitácora de ejecución](../../99_bitacora/epica-08-frontend/bitacora-08-01-ejecucion.md). **Tablas A a F: vacías, no se midió nada.**

- **Deriva (paso 0):** ninguna; las rutas relevantes no cambiaron desde `5514eb2`.
- **Entorno (paso 2):** `check` y `makemigrations --check --dry-run` limpios; `manzagrafica_e2e` con las 12 migraciones aplicadas y ninguna pendiente.
- **Guardias:** G1 y G2 (23 pruebas) y G3 (34), vistas en rojo antes de escribir los scripts y comprobadas con mutaciones. Suite completa: 1.154 pruebas, 2 omitidas.
- **Siembra (pasos 3 y 4), fecha base 2026-12-17** (tabla E, parcial): 872 clientes, 55 productos, 54 pedidos (5 críticos, 27 urgentes, 2 futuros y 20 terminados), 69 ítems, 33 pagos, 0 sin fecha; el pedido de detalle tiene 4 ítems y 2 pagos. Cifras de clientes y productos **no son de hoy** (D3); sin pedidos sin fecha por falta de cifra.
- **Resumidor (paso 5):** escrito y probado con archivos de ejemplo; el formato real de los archivos de `browser_evaluate` con `filename` se confirma en el sondeo 6(c).
- **Corrección a D3:** el reparto de los 27 urgentes es 3 días con 4 y 5 con 3 (no 4 y 4).

### Pasada 2A (2026-12-17): sondeo del paso 6 y paso 7

Detalle y cifras en la [bitácora de ejecución](../../99_bitacora/epica-08-frontend/bitacora-08-01-ejecucion.md), «Pasada 2A». **Tablas A a F: vacías, no se midió nada. El script de M8 no se cambió.** Servidor 8001 apagado (`000`) y navegador cerrado al terminar.

| Apartado | Resultado |
| :------- | :-------- |
| 6(a) estáticos 200 | **Sí** |
| 6(b) M8 corre sin permiso y entrega todos los campos | **Sí** (incluye `responseStatus`, FCP, LCP y `navigator.connection`) |
| 6(c) `filename` guarda en `.playwright-mcp/`, JSON válido, el resumidor lo lee | **No (parcial):** guarda, pero **no es JSON** (literal de JavaScript); el resumidor no lo lee (predicción, no se ejecutó) |
| 6(d) hosts sin tamaño | **Hay:** `cdn.tailwindcss.com`, `code.jquery.com` y `fonts.gstatic.com` (este ni aparece en la API) |
| 6(e) `browser_close` vacía sesión y caché | **Parcial:** sesión Sí; la caché no se puede comprobar porque nunca se usa |
| 6(f) conteo de Playwright = `recursos.length + 1` | **No:** 12 contra 8 en el acceso (faltan 3 fuentes y el 302 de Tailwind) |
| 6(g) misma dirección: estáticos en caché o 304 | **No:** se descarga todo otra vez |
| 6(h) claro y oscuro | **Sí** |
| 6(i) quietud | **Sí** (con la salvedad de que el tope de 15 s no se ejerció) |
| 6(j) Trabajo Semanal | **Sí:** 5, 27 y 2 en pantalla |

**Pasada 2B-0 (2026-12-17): el método se ajustó con esos resultados** (ver «Ajustes tras el sondeo»): M8 con `JSON.stringify` (probado en el acceso y en «Nuevo pedido»: los archivos terminan bien), una sola serie sin caché, conteo de peticiones desde `browser_network_requests` (guarda texto plano con `filename`), resumidor adaptado con las pruebas primero (G3: 53 pruebas; 40 fallaron antes) y suite de 1.173 pruebas `OK`. **El paso 7 espera la aprobación del desarrollador.** Tablas A a E siguen vacías.

**Paso 7 (congelar el método), pasada 2A: no se hizo.** Por S7 se detiene la iteración hasta que el desarrollador decida: formato del archivo, caché «tibia» (afecta D4, M6 y D6), fuente del conteo de peticiones y permiso para correr el resumidor sobre `.playwright-mcp/`; la medición a mano de M13 la hace el desarrollador (pasos en la bitácora).

### Pasada 2B (2026-12-17): método congelado y recolección de las cargas

Detalle y lista de archivos en la [bitácora de ejecución](../../99_bitacora/epica-08-frontend/bitacora-08-01-ejecucion.md), «Pasada 2B». **Solo recolección: no se corrió el resumidor, las tablas A a E siguen vacías y la iteración no se cerró.**

- **Método congelado** con la aprobación del desarrollador (criterio de ruido vigente: FCP, LCP, carga y «listo»): M8 exacto (con `JSON.stringify`), secuencia y hoja de la sesión copiados a la bitácora.
- **Recolección:** modo claro y después oscuro; R (pestaña aislada, sin sesión), V1 (pedido sembrado de detalle), V2, V3 y V4; por pantalla y modo, carga 0 (calentamiento) y cargas 1 a 5, y una lista de peticiones. **60 archivos `m-<vista>-<modo>-<n>.json` y 10 `p-<vista>-<modo>.txt`.**
- **Descartadas (M9): ninguna; nada se repitió.** 0 errores en consola, todas las listas de peticiones con respuestas 200 (más la redirección 302 de Tailwind). Los topes de quietud los confirma el resumidor sobre las 60 cargas (se leyeron cuatro como muestra: sin tope).
- **Hallazgo:** en `p-R-claro.txt` la fuente Inter viene de `fonts.gstatic.com/l/font?kit=…` y en las otras nueve listas de `/s/inter/v21/…` (puede no calzar con la tabla E medida a mano).
- Servidor 8001 apagado (`000`) y navegador cerrado. **Falta:** que el desarrollador corra el resumidor sobre `.playwright-mcp/`, M13 y la caché real, y los pasos de cierre 14 a 18.

### Pasada 2C (2026-12-17): tanda 2 de las celdas con ruido (M7, paso 10)

Detalle en la [bitácora de ejecución](../../99_bitacora/epica-08-frontend/bitacora-08-01-ejecucion.md), «Pasada 2C». **Solo recolección: no se corrió el resumidor, las tablas A a E siguen vacías y la iteración no se cerró.**

- **Celdas repetidas, una sola vez y solo ellas** (el resumidor marcó ruido; criterio de M7): **V4 claro, V3 oscuro y V4 oscuro**. Método congelado, sin cambios: mismo M8, misma secuencia, mismo orden (claro y después oscuro).
- **Archivos:** **18 `m-<vista>-<modo>-<n>-r2.json`** (carga 0 y cargas 1 a 5 de cada celda) y **3 `p-<vista>-<modo>-r2.txt`**; la tanda 1 quedó intacta. Las dos tandas se informan aparte, sin promediar.
- **Descartadas (M9): ninguna.** 0 errores de consola; las tres listas, solo con 200 (más la redirección 302 de Tailwind); cinco cargas leídas como muestra, todas con `quietud` verdadera. Hora de Chile: 21:51 a 21:55 del 2026-12-17, el mismo día de la siembra (zonas 5, 27 y 2 antes y después).
- Servidor 8001 apagado (`000`) y navegador cerrado.

### Pasada 2D (2026-12-17): serie con equipo quieto (sufijo `-r3`)

Detalle en la [bitácora de ejecución](../../99_bitacora/epica-08-frontend/bitacora-08-01-ejecucion.md), «Pasada 2D». **Solo recolección: no se corrió el resumidor ni se llenó ninguna tabla.** No es una tanda M7 ni cambia el método (S7).

- **Motivo [dicho]:** el desarrollador usó el equipo en las pasadas 2B y 2C y M9 lo trata como motivo de descarte. Esas series **no se borraron** y quedan como «serie con uso del equipo»; la nueva es la «serie con equipo quieto».
- **Recolección:** las 10 celdas (R y V1 a V4, claro y oscuro) con el método congelado sin cambios: **60 archivos `m-*-r3.json` y 10 `p-*-r3.txt`**, de las 22:32 a las 22:41 (Chile) del 2026-12-17, el mismo día de la siembra (zonas 5, 27 y 2). Diferencia anotada: el servidor se levantó con `--noreload`.
- **Descartadas (M9): ninguna.** 0 errores de consola; `quietud` verdadera y estado 200 en las 60 cargas; las diez listas, solo con 200 y la redirección 302 de Tailwind.

### Pasada 2E (2026-12-18): cierre documental, pasos 13 a 18

Detalle y tablas completas en la [bitácora de ejecución](../../99_bitacora/epica-08-frontend/bitacora-08-01-ejecucion.md), «Pasada 2E». **Solo documentos: no se midió nada, no se levantó ningún servidor, no se corrió el resumidor y no se tocó código.** Estado: ~~**`En revisión`**~~ **`Terminada`** el 2026-12-18 (pasada 2F).

- **Entradas [dicho]:** el desarrollador corrió el resumidor (`resumen-2D.txt`: 138 cargas, 23 listas de peticiones, tres tandas, 0 descartadas, 0 con tope de quietud), midió a mano la tabla E (M13) y la caché real con F12, y decidió cómo cerrar.
- **Decisión [dicho]: se cierra declarando las dos series, sin elegir una oficial y sin promediar.** Tanda 1 (2B) y tanda 2 (2C) = **serie con uso del equipo**; tanda 3 (2D) = **serie con equipo quieto**, servidor con `--noreload`. Son dos regímenes de la misma máquina. **Firmes:** pesos, peticiones y hosts (idénticos en las tres tandas, salvo R claro tanda 1: −0,7 KB por una fuente que sirvió Google Fonts). **Indicativos:** todos los tiempos. En la 2B y la 2C el desarrollador usó el equipo (M9 lo descarta; se informa igual); en la 2D cerró todo salvo Docker con MySQL y PyCharm y no lo tocó; qué tenía abierto en la 2B, no informado.
- **Tablas A a E llenas** (en la bitácora): A tiempos (23 filas: 10 celdas en la tanda 1, 10 en la 3 y 3 repetidas en la 2), B peso y peticiones, C reparto por host, D hoja de la sesión (las tres series) y E recursos medidos a mano. La fila por carga (138 filas) también está en la bitácora.
- **Resultado [derivado, verificado contra la tabla A]: la serie con equipo quieto salió más lenta, no más rápida.** Razón de medianas tanda 3 ÷ tanda 1, por celda: **FCP 1,67** (1,46 a 1,92), **carga 1,82** (1,47 a 2,28), **TTFB 1,13** (0,88 a 1,48) y **`T_tailwind` 1,13** (0,96 a 1,28). Sin ruido M7 en la tanda 3. Causa no determinada [inferido: quizá el ahorro de energía en reposo; `--noreload`, improbable porque el TTFB casi no cambió]. Dos diferencias de redondeo con lo dicho (1,67 y 1,13 en lugar de 1,68 y 1,12).
- **Cifras de partida, «Nuevo pedido» (la pantalla de AUD-04-005), mediana de la celda en modo claro:** carga 0,60 s (serie con uso del equipo) y 1,17 s (serie con equipo quieto); primer contenido pintado 0,48 y 0,71 s; 17 peticiones, 658,4 KB transferidos y 1.374,8 KB descomprimidos. Caché real [dicho, F12 en Edge]: 16 solicitudes, 118 kB, DCL de 450 a 480 ms y carga de 471 a 510 ms.
- **Veredicto de las hipótesis:**

| Hipótesis | Veredicto | Cifra que lo sostiene |
| :-------- | :-------- | :-------------------- |
| H1 · Tailwind, el recurso más pesado | **Sí en descomprimido; no en transferido** | 510,0 KB descomprimidos y 146,5 transferidos; la fuente de iconos transfiere 173,6 KB. «Unos 400 KB» de la definición no calza con ninguna de las dos cifras |
| H2 · al menos 16 peticiones, 12 externas, 5 hosts | **Sí en V1 a V4; el acceso, como esperaba E2** | V1 a V4: 17, 13 externas y 5 hosts; acceso: 12, 8 y 4 |
| H3 · «Nuevo pedido», la más pesada y con más peticiones | **Más pesada, sí; en peticiones empata; «su HTML crece con los clientes» no se midió** | 658,4 KB frente a 625,5 (V3); 17 peticiones en las cuatro; el exceso de V4 sobre V3 está en el host propio (+32,8 KB) |
| H4 · el FCP llega después de Tailwind | **Sí** | FCP menos `T_tailwind`: 153 a 289 ms en las tandas 1 y 2; 336 a 495 ms en la 3 (medianas de celda) |
| H5 · destello oscuro en modo claro | **No se responde** | El método no mira el color del primer pintado |
| H6 · las librerías se descargan aunque no se usen | **Sí** | jsDelivr: 5 archivos, 76,7 KB transferidos y 362,1 descomprimidos, también en V1 a V3 |

- **Hallazgos:** Google Fonts sirve a Playwright archivos distintos que a Edge [verificado] (~~3 y 4 fuentes~~ las mismas 3 fuentes, con otros pesos en Bebas e Inter, y la `/l/font` solo en Playwright; corregido el 2026-12-18); seis cargas con ~2 KB más descomprimido: **tres de la tanda 1 (solo en claro) y otras tres de la tanda 3 (dos en oscuro)**, lo que corrige la lectura de que fueran solo de la tanda 1; el LCP es idéntico al FCP en las 23 filas; CLS: R 0,026, V1 de 0,35 a 0,38, V2 0,08, V3 de 0,10 a 0,24 y V4 0,04 (sin comparar claro con oscuro: el claro va antes). Límites 17 y 18 agregados.
- **Notas de estado:** AUD-04-005, AUD-01-010 y AUD-03-005 en `auditoria-tecnica.md`, **ninguno cerrado**. `pruebas.md` 11.3, paso 4, ahora remite a la siembra; la fila de la orden de siembra de la sección 4 del registro queda «Resuelto».
- **Entrega:** pasos del contraste de producción (D8) y aviso para la 08-09 en la bitácora. **Aviso:** los dos regímenes difieren entre 1,46 y 2,28 veces en FCP y carga, del mismo orden que la mejora que se espera mostrar, así que comparar la 08-09 con un régimen distinto podría confundirse con la mejora; propuesta sin decidir: medir el «antes» y el «después» el mismo día y en el mismo régimen.

### Pasada 2F (2026-12-18): corrección documental y cierre

Detalle en la [bitácora de ejecución](../../99_bitacora/epica-08-frontend/bitacora-08-01-ejecucion.md), «Pasada 2F». **Solo documentos: no se midió nada, no se levantó ningún servidor, no se corrió el resumidor y no se tocó código.**

- **Corrección [dicho]:** Edge pidió **tres** archivos a `fonts.gstatic.com` (Bebas Neue, Inter y Material Icons Round), no cuatro; la `/l/font` fue solo de Playwright (`p-R-claro.txt`, tanda 1). La solicitud 18 de Edge es la fila `data:`. **Los pesos sí concilian** [derivado]: Edge recibió Bebas de 8,596 KB e Inter de 48,26 KB (Playwright: 13,768 y 48,368), 5,3 KB menos, y 658,4 − 5,3 = 653,1 KB, que cuadra con los 654 kB de Edge. El «cuatro» de la 2E fue una suposición que se rotuló [verificado] sin comprobarla; está tachado y corregido donde aparecía. Sigue siendo verdad que Google Fonts sirve a Playwright archivos distintos que a Edge.
- **Cierre:** la iteración queda **`Terminada` (2026-12-18, por instrucción expresa del desarrollador; sin despliegue ni etiqueta)**, la misma fórmula de la 06-05 y la 07-01 (excepción a `AGENTS.md`, sección 10, paso 8). AUD-04-005, AUD-01-010 y AUD-03-005 **siguen Abiertos**. Los scripts de `scripts/diagnostico/` viajan con el siguiente despliegue sin efecto en producción [inferido]. Del desarrollador, sin bloquear: contraste con producción (D8), borrar los archivos auxiliares de `.playwright-mcp/`, decidir si la 08-09 mide el «antes» y el «después» el mismo día, y las cifras de hoy de D3. Siguiente: la 08-02, por redactar (no se redactó).
