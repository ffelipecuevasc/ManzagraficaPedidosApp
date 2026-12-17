# Iteración 08-01 · Medición inicial del navegador

- **Estado:** **Pendiente (redactada el 2026-12-17; solo documentos, sin ejecutar).** Las decisiones **D1 a D8 están abiertas** (`PENDIENTE_DESARROLLADOR`, ver «Decisiones»): **D1 a D3 bloquean pasos**, D4 a D7 bloquean la medición y D8 no bloquea nada. No se midió nada en el navegador, no se tocó código, pruebas ni configuración, y no se levantó ningún servidor. Espera la aprobación de inicio del desarrollador.
- **Épica:** 08 · Frontend ([definición](definicion-epica-08.md)). Es la **primera** iteración de la épica y fija la línea base con la que la 08-09 se compara.
- **Fase del plan:** 5, subfase 5.6 (métricas del navegador; RDA-014, antes parte de la 05-06).
- **Hallazgos que avanza, sin cerrar:** AUD-04-005 (la parte del navegador de «se demora unos 10 s en cargar»), AUD-01-010 (el compilador de Tailwind en el navegador) y AUD-03-005 (librerías sin `integrity`): esta iteración solo les pone **número de partida**; las cierran la 08-05 y la 08-07.
- **Clase de migración:** ninguna. No se crea, edita ni aplica una migración.
- **Requiere respaldo previo al despliegue:** no. **No hay despliegue propio** (S4): la iteración no cambia el comportamiento de la aplicación. Si D3 = A, el script de siembra queda en `scripts/` y viaja con el siguiente despliegue sin efecto en producción [inferido].
- **Depende de:** Épica 07 `Terminada` (2026-12-17). La precondición de la definición pide además la 04-09 desplegada; esta iteración **no la necesita** para medir y esa verificación sigue aparte.
- **La esperan:** la 08-09 (repite el método de este documento, tal cual) y, como punto de comparación, las 08-05 a 08-08.
- **Redactada:** 2026-12-17 ([bitácora de redacción](../../99_bitacora/epica-08-frontend/bitacora-08-01-redaccion.md)). **Base de las lecturas:** `main`, commit `5514eb2`, árbol limpio.

## Objetivo

Dejar escrita, y después ejecutada, **una medición del navegador que se pueda repetir idéntica en la 08-09**: cuánto tarda en pintarse el primer contenido, cuánto pesa lo que se descarga y cuántas peticiones se hacen en las tres vistas más usadas de la aplicación y en «Nuevo pedido», con la aplicación tal como está hoy (Tailwind compilado en el navegador y cinco librerías o fuentes desde CDN).

Para quien llega sin contexto: hasta hoy se midió el **servidor** (cuánto tarda Django en responder; Épica 05) pero nunca el **navegador**. Un usuario no percibe «el servidor respondió en 0,1 s»: percibe cuánto pasa hasta que puede leer y usar la página, y eso incluye descargar y ejecutar cientos de kilobytes de JavaScript de terceros. Sin una cifra de partida, la Épica 08 no podría demostrar que mejoró nada. Esta iteración **mide y no corrige**: ninguna plantilla, estilo ni script cambia.

También deja una respuesta honesta a una pregunta de AUD-04-005: el cliente percibe «unos 10 s» en «Nuevo pedido» y el servidor solo lo explica justo después de las recargas. Aquí se mide lo que **sí** es del navegador; lo que dependa de PythonAnywhere (arranque en frío, red real del cliente) queda declarado como límite.

## Cómo se lee este documento

- **[verificado en documentos]:** lo leí en un archivo del repositorio (documento o código) el 2026-12-17, en `main`, commit `5514eb2`; se cita la ruta y la línea. Las cifras de producción que cito llevan la marca que tenían en su documento de origen ([consola], [dicho]).
- **[derivado]:** cálculo o deducción directa sobre algo verificado.
- **[inferido]:** deducción mía, razonada pero **no comprobada**. La 08-01 existe, en parte, para comprobarlas.
- **No verificado:** lo digo con esas palabras. Todo lo de esta iteración que habla de tiempos o de pesos es una **expectativa**, no un resultado: aún no se midió nada.
- Los nombres de archivos, scripts y herramientas nuevos son **propuestas**: se fijan al ejecutar y quedan en la bitácora. Lo que no se negocia es el método (sección «Método») una vez resueltas D1 a D8.

## Conceptos que necesitas

Cinco ideas bastan para leer todo lo demás.

1. **Primer contenido pintado (FCP, *First Contentful Paint*).** El instante, medido desde que empieza la navegación, en que el navegador dibuja por primera vez algo de la página (texto, un ícono, una imagen). Es lo primero que el usuario *ve*. No dice si la página ya sirve: una página puede pintar texto sin estilos y recién después ordenarse. El navegador lo entrega en `performance.getEntriesByType('paint')`.
2. **Contenido principal pintado (LCP, *Largest Contentful Paint*).** El instante en que se dibuja el elemento más grande visible (en esta aplicación, probablemente una tarjeta, una tabla o un título). Se acerca más a «ya puedo leer lo importante» que el FCP. Se lee con un `PerformanceObserver`.
3. **Peso transferido, peso descomprimido y peticiones.**
   - *Peso transferido* (`transferSize`): los bytes que **viajaron por la red** (ya comprimidos y con las cabeceras). Es lo que cuesta en una conexión lenta.
   - *Peso descomprimido* (`decodedBodySize`): lo que el navegador debe **leer y ejecutar** después de descomprimir. Es lo que cuesta en el procesador. La definición de la épica dice «unos 400 KB de JavaScript» para Tailwind; no aclara si es uno o el otro [inferido: es el descomprimido, porque comprimido pesa bastante menos]. Se miden **los dos** para no discutirlo.
   - *Peticiones*: cuántos archivos pide la página (el HTML, cada hoja de estilos, cada script, cada fuente, cada ícono). Cada petición a un dominio nuevo suma una resolución de nombre y una conexión; por eso cinco dominios externos pesan más que el mismo contenido en uno solo.
4. **Caché fría y caché tibia.** El navegador guarda los archivos que ya bajó. **Fría:** navegador recién abierto, no guarda nada; es la primera visita del día. **Tibia:** ya visitó la página y reutiliza lo guardado; es lo que vive el equipo el resto de la jornada. Las dos importan, pero **no se pueden mezclar en un promedio**: la fría muestra el costo de los archivos grandes (Tailwind, librerías) y la tibia muestra el costo de la página en sí.
5. **Mediana y rango.** Cada medición varía (la red, el procesador, lo que esté haciendo el equipo). Se repite varias veces, se informa la **mediana** (el valor del medio: no se deja arrastrar por una corrida rara, como pasa con el promedio) y el **rango** (mínimo y máximo) para que se vea cuánto ruido hay. Con pocas repeticiones no se calcula el p95: es la misma regla que fijó la 05-06 (D4).

**«Listo para usar»** es el término de AUD-04-005 («tiempo total hasta que la página es usable»). Aquí tiene una definición operativa, que se decide en D7 y que la recomendada fija así: el mayor entre el fin del evento `load` y el fin de la última respuesta de cualquier recurso, medido tras 2 s sin peticiones nuevas. Se explica en el método.

## Qué pasa hoy (evidencia)

### E1. `base.html` carga cinco dominios externos y los bloquea todos [verificado en documentos]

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
- **Estáticos:** `STATIC_URL`/`STATIC_ROOT` (`settings.py:252-253`). En local los sirve Django solo si `DEBUG` es `True` (`settings.py:37`, valor tomado del `.env`, que no se lee): **No verificado** el valor en el puerto 8001; el paso 5 lo comprueba pidiendo `index.css` y `index.js` y esperando 200. En producción, PythonAnywhere los sirve con su propio mapeo (`/static/` → `staticfiles`; `linea-base-produccion.md`, sección 7), con cabeceras que **no se conocen**.
- **Seguridad y HTTPS:** `SEGURIDAD_PRODUCCION` (`settings.py:54`) está apagada en local: no hay HTTPS ni HSTS. En producción, «Force HTTPS» está activado [`linea-base-produccion.md`, sección 7]. La diferencia de protocolo (HTTP/1.1 local; el de producción **no se conoce**) cambia cuántas peticiones paralelas hace el navegador al mismo dominio.
- **Política de contenido en observación:** `settings.py:326-337` (04-09). Solo escribe avisos en la consola del navegador; **no** hace peticiones (no hay punto de reportes) ni bloquea. No altera la medición, pero llena la consola de avisos [verificado en documentos: el propio comentario del archivo, líneas 316-325].
- **Datos:** la base inventada tiene decenas de filas; producción, cientos o miles. Eso afecta al servidor (que no es lo que se mide aquí) y, vía E4, al HTML de «Nuevo pedido».

### E6. Lo que ya existe para medir [verificado en documentos]

- **Playwright MCP** (RDA-025; `docs/operacion/pruebas.md`, sección 11): Microsoft Edge instalado en Windows, sin ventana, perfil en memoria, ventana de partida de 360 × 800, `es-CL` y hora de Santiago, service workers bloqueados, lista blanca con el puerto 8001 y los **cinco CDN** que cargan las plantillas (sección 11.6). Solo contra `http://127.0.0.1:8001` y la base `manzagrafica_e2e`. **No pude leer `.claude/` ni `.mcp.json` (lectura denegada) y no lo reintenté**; lo anterior es lo que dice `pruebas.md`, no el archivo.
- **Herramientas disponibles** (esquemas leídos, nada ejecutado): `browser_navigate`, `browser_evaluate`, `browser_network_requests` (el parámetro `static` es obligatorio: con `false` **no** lista los scripts, hojas, fuentes ni imágenes que salieron bien), `browser_network_request` (detalle de una petición), `browser_resize`, `browser_emulate_media`, `browser_wait_for` y `browser_close`. **No hay herramienta para limitar la red ni el procesador.** `browser_run_code_unsafe` está prohibida.
- **Reglas del hook de `browser_evaluate`:** no pregunta mientras solo **leas** la página; pregunta si el código la cambia (`AGENTS.md`, sección 5, paso 4 de la revisión). Una lectura de la API de rendimiento no cambia nada [inferido; el paso 5 lo comprueba].
- **Modo oscuro:** `browser_emulate_media` con `colorScheme` **más recargar**; el perfil en memoria no guarda `color-theme` (`pruebas.md`, 11.8).
- **Entrada:** siempre por `http://127.0.0.1:8001/accounts/login/?next=/pedidos/lista/` (o la vista que corresponda), con `E2E_USUARIO` y `E2E_CLAVE`; **sin `next` el acceso termina en el panel**, que corre la mantención diaria y el hook pregunta (`AGENTS.md`, sección 5).

### E7. Qué vistas se usan más [verificado en documentos]

Conteo de `access.log` del 2026-10-28 al 2026-11-30, **sin estáticos**, 3.518 peticiones [consola] (`linea-base-produccion.md`, sección 10; 05-00, D8):

| Pantalla | Peticiones `GET` | En las tres vistas de la 05-00 |
| :------- | ---------------: | :----------------------------- |
| Detalle de pedido (`/N/`) | 971 | Sí |
| Listado de pedidos (`/pedidos/lista/`) | 893 | Sí |
| Trabajo semanal (`/pedidos/trabajo-semanal/`) | 146 | Sí |
| Formulario de pago (`/pagos/ingresar/` y `/pagos/ingresar/N/`) | 88 | No (complementaria) |
| Panel (`/`) | 81 | No (complementaria) |
| Detalle de pago, estadísticas de pagos | 3 y 1 | No |
| Cambio de estado del pedido (acción, no pantalla) | 202 | No es una pantalla |
| **«Nuevo pedido» (`/pedidos/nuevo/`)** | **sin conteo en los documentos** | **No; entra por AUD-04-005, no por su uso** |

### E8. Lo que todavía no existe [verificado en documentos]

- **La «orden de siembra»** de datos para `manzagrafica_e2e`: `pruebas.md` (11.3, paso 4) la llama «la orden de siembra que propone el registro» y la fila cerrada de la 14-05 dice que «sigue sin destino (sección 4)». **No la encontré en la sección 4 del registro** (la búsqueda de «siembra» solo da esa fila cerrada). Ver D3 y «Contradicciones y avisos», punto 3.
- **Un método de medición del navegador escrito.** La definición lo difiere a esta iteración (`PENDIENTE_DESARROLLADOR`, nota del 2026-11-28).
- **Datos del navegador de producción:** nunca se midieron.

## Las vistas a medir

Las **tres vistas más usadas** son las que la 05-00 fijó el 2026-11-30 con el conteo de la sección E7, más «Nuevo pedido» (alcance 10 de la definición). La referencia fría es el acceso.

| Clave | Vista | Dirección (con `next` al entrar) | Por qué | Lo que influye en su peso |
| :---- | :---- | :------------------------------- | :------ | :------------------------ |
| V1 | Detalle de pedido | `/pedidos/<n>/` (**no** `/<n>/`, que redirige desde la 07-04) | 971 peticiones, la más usada | Ítems y pagos del pedido elegido |
| V2 | Listado de pedidos | `/pedidos/lista/` | 893 peticiones | Diez filas por página (paginado de a 10, `views/pedidos.py:227`) |
| V3 | Trabajo semanal | `/pedidos/trabajo-semanal/` | 146 peticiones | Pedidos con entrega en la semana en curso |
| V4 | Nuevo pedido | `/pedidos/nuevo/` | AUD-04-005; sin conteo de uso | Clientes y productos de la base; Select2 y Summernote |
| R | Acceso (referencia) | `/accounts/login/` | Entrada de todo usuario; da la fría pura | Nada (sin datos) |

**¿Alcanzan los datos para decir «estas son las tres»?** Parcialmente, y conviene decirlo con claridad [derivado]:

- Los dos primeros puestos son sólidos: 971 y 893 contra 146 (más de seis veces).
- **El tercero es más frágil:** 146 contra 88 del formulario de pago. La diferencia es de 58 peticiones en una sola ventana de 34 días; otra ventana podría invertirlo. No es una razón para cambiarlo (la 05-00 lo fijó una sola vez y la 08-09 compara con la misma lista), pero no es una certeza.
- **El conteo es de `GET`, no de tiempo de uso ni de usuarios distintos**, y es de antes de que el detalle se moviera a `pedidos/<n>/` (07-04): el ranking no cambia, pero las rutas del conteo son las antiguas.
- **«Nuevo pedido» no tiene conteo** en los documentos. Entra por la decisión de la definición, no porque se sepa que se use mucho.
- **El panel (81) es la primera pantalla que ve un usuario al ingresar** (`LOGIN_REDIRECT_URL = '/'`, `settings.py`) y **no se puede medir con el agente** (corre la mantención diaria; el hook pregunta). Queda fuera; D2 y D8 dicen cómo cubrirlo si importa.
- La ventana más larga disponible es la misma: el `access.log` más antiguo es del 2026-11-01 (`linea-base-produccion.md`, sección 10).

## Método (se repite tal cual en la 08-09)

> Todo lo que sigue depende de las decisiones D1 a D7. Se escribe aquí con las opciones **recomendadas**; si el desarrollador elige otra, se reescribe esta sección **antes** de medir y la 08-09 repite la versión final. **Lo que cambie entre la 08-01 y la 08-09 se anota; si cambia la herramienta, las cifras no se comparan** (definición, nota del 2026-11-28).

**M1. Herramienta (D1 = A).** Playwright MCP, Edge sin ventana, perfil en memoria. Se anotan en la hoja de la sesión: versión de `@playwright/mcp` (hoy `0.0.86`, `pruebas.md` 11.2), versión de Edge (`navigator.userAgent`) y la fecha. Edge se actualiza solo: si cambia de versión mayor entre la 08-01 y la 08-09, se anota.

**M2. Datos (D3 = A).** Base `manzagrafica_e2e`, sembrada con el mismo script y el mismo volumen en la 08-01 y en la 08-09; se anota el recuento de filas por tabla. Un usuario común (no superusuario), con las credenciales de `E2E_USUARIO` y `E2E_CLAVE`.

**M3. Servidor.** `DATABASE_URL= DB_NAME=manzagrafica_e2e python manage.py runserver 127.0.0.1:8001`, el comando de `AGENTS.md`, sección 5. Antes de medir se comprueba que `index.css` e `index.js` respondan 200 (E5). Sin otro programa pesado abierto; el desarrollador deja la red habitual de su casa u oficina, que se anota (no hay manera de fijarla: es un límite).

**M4. Ancho (D5 = B).** `browser_resize` a **1280 × 800**.

**M5. Modo (D5 = B).** **Claro y oscuro, por separado y sin mezclarlos.** `browser_emulate_media` con `colorScheme` y **volver a cargar la pantalla** antes de medir (`pruebas.md`, 11.8). El FCP del modo claro se lee con la cautela de E3.

**M6. Estados de la caché (D4 = A).**

- **Fría.** Se cierra el navegador (`browser_close`), se vuelve a abrir en la entrada y se mide el **acceso** (R) como primera carga. El peso y las peticiones de cada vista **en frío** se **reconstruyen**: suma de las URL únicas que la vista pide, con el tamaño que cada una tuvo la primera vez que viajó por la red en esa sesión. Así no importa que el acceso ya haya guardado en la caché lo compartido (Tailwind, fuentes, jQuery, `index.css` e `index.js`): cada archivo se cuenta una vez, como si la vista hubiera sido la primera. Se hace **una sesión fría por modo y por repetición**.
- **Tibia.** En la misma sesión, tras iniciar sesión, se visita la vista **una vez sin contarla** (calentamiento) y luego se miden las repeticiones, cada una con una navegación **normal** (`browser_navigate` a la misma dirección), nunca con recarga forzada.

**M7. Repeticiones y estadístico (D6 = A).** Tibia: **5 cargas** por vista y por modo (más 1 de calentamiento). Fría: **3 sesiones** por modo. Se informa **mediana y rango (mín–máx)**. **Criterio de ruido:** si en una celda `(máx − mín) / mediana > 0,5`, se repite la celda **una vez**; se informan las dos tandas y no se promedian.

**M8. Qué se toma en cada carga (D7 = A).** Un solo `browser_evaluate` de solo lectura, **después** de cargar y con 2 s de espera dentro del propio script (no hace falta `browser_wait_for`). **Propuesta de script** (se fija al ejecutar y se copia a la bitácora tal cual lo corrió el agente; la 08-09 usa el mismo):

```javascript
async () => {
  const r1 = (n) => Math.round(n * 10) / 10;
  const nav = performance.getEntriesByType('navigation')[0];
  const pintura = {};
  performance.getEntriesByType('paint').forEach((p) => { pintura[p.name] = r1(p.startTime); });
  const espera = await new Promise((resolver) => {
    let lcp = null; let cls = 0;
    const obsLcp = new PerformanceObserver((l) => { const e = l.getEntries(); lcp = e[e.length - 1]; });
    const obsCls = new PerformanceObserver((l) => { l.getEntries().forEach((e) => { if (!e.hadRecentInput) cls += e.value; }); });
    obsLcp.observe({ type: 'largest-contentful-paint', buffered: true });
    obsCls.observe({ type: 'layout-shift', buffered: true });
    setTimeout(() => { obsLcp.disconnect(); obsCls.disconnect(); resolver({ lcp, cls }); }, 2000);
  });
  const recursos = performance.getEntriesByType('resource').map((r) => ({
    host: new URL(r.name).host, ruta: new URL(r.name).pathname, tipo: r.initiatorType,
    estado: r.responseStatus, red: r.transferSize, comprimido: r.encodedBodySize,
    descomprimido: r.decodedBodySize, fin: r1(r.responseEnd),
  }));
  const carga = r1(nav.loadEventEnd);
  const ultimo = recursos.reduce((m, r) => Math.max(m, r.fin), 0);
  return {
    agente: navigator.userAgent, ancho: innerWidth, esquema: matchMedia('(prefers-color-scheme: dark)').matches ? 'oscuro' : 'claro',
    claseDark: document.documentElement.classList.contains('dark'),
    conexion: navigator.connection ? { tipo: navigator.connection.effectiveType, rtt: navigator.connection.rtt, bajada: navigator.connection.downlink } : null,
    navegacion: { estado: nav.responseStatus, ttfb: r1(nav.responseStart), dcl: r1(nav.domContentLoadedEventEnd), carga,
                  red: nav.transferSize, comprimido: nav.encodedBodySize, descomprimido: nav.decodedBodySize },
    pintura, lcp: espera.lcp ? r1(espera.lcp.startTime) : null, cls: Math.round(espera.cls * 1000) / 1000,
    listo: Math.max(carga, ultimo), recursos,
  };
}
```

- **Tiempos** (todos en ms desde el inicio de la navegación): TTFB (`ttfb`, cuánto tardó el servidor: **no es del navegador**, sirve para separarlo), FCP (`pintura['first-contentful-paint']`), LCP, `dcl` (fin de `DOMContentLoaded`: aquí terminan de arrancar los plugins, E3), `carga` (fin de `load`) y `listo` («listo para usar», D7).
- **Peso y peticiones:** de `recursos` (más el documento): total de peticiones, peticiones por host, bytes `red`, `comprimido` y `descomprimido` por host y en total.
- **`T_tailwind`** [derivado]: `fin` del recurso de `cdn.tailwindcss.com`; es una **cota inferior** de cuándo pueden existir los estilos, porque el script debe además ejecutarse. Se informa para contrastar con el FCP (si el FCP es menor, la página se pintó sin los estilos de Tailwind; contradice o confirma «aparece sin estilos» de la definición). **En la 08-09 no existirá y se informa «no aplica».**
- **CLS** (desplazamiento acumulado del diseño): informativo, sin criterio de aceptación.
- **Contraste de la cuenta de peticiones:** tras cada **primera** carga de cada celda se llama a `browser_network_requests` con `static: true` y se compara el total con `recursos.length + 1`; si difieren (por ejemplo, un recurso que Playwright bloqueó y la API de rendimiento no registra), se anota y manda el listado de Playwright.

**M9. Validez de una carga.** Se descarta y se repite si: el documento no responde 200; algún recurso responde ≥ 400 o aparece bloqueado por la lista blanca; una petición externa falla por red (los CDN dependen de internet, ver «Límites»); o el desarrollador toca el equipo durante la medición. **Nunca se descarta una carga solo porque salió lenta.** Las descartadas se cuentan y se informan.

**M10. Qué se guarda.** Solo cifras y nombres de archivos externos (hosts y rutas de librerías): **sin capturas, sin contenido de pantallas y sin números de pedido reales** (`AGENTS.md`, sección 7.4). Las salidas crudas del script van al archivo de la bitácora de ejecución; si el agente guarda algo, solo dentro de `.playwright-mcp/`.

**M11. Hoja de la sesión** (una por tanda, se llena al medir): fecha y hora; commit de `main`; versión de `@playwright/mcp` y de Edge; valor de `navigator.connection` (tipo, `rtt`, `bajada`); volumen sembrado; si el `.env` activó `CSP_OBSERVACION` (por defecto sí); y los avisos que hubo.

### Tabla de resultados (vacía; se llena en la ejecución y se repite igual en la 08-09)

**Tabla A · Tiempos, caché tibia, 1280 × 800** (ms; mediana y, entre paréntesis, mín–máx de 5 cargas)

| Vista | Modo | TTFB | FCP | LCP | DCL | Carga | Listo | T_tailwind | CLS |
| :---- | :--- | :--: | :-: | :-: | :-: | :---: | :---: | :--------: | :-: |
| V1 Detalle de pedido | claro | | | | | | | | |
| V1 Detalle de pedido | oscuro | | | | | | | | |
| V2 Listado de pedidos | claro | | | | | | | | |
| V2 Listado de pedidos | oscuro | | | | | | | | |
| V3 Trabajo semanal | claro | | | | | | | | |
| V3 Trabajo semanal | oscuro | | | | | | | | |
| V4 Nuevo pedido | claro | | | | | | | | |
| V4 Nuevo pedido | oscuro | | | | | | | | |

**Tabla B · Tiempos, caché fría, 1280 × 800** (ms; mediana y mín–máx de 3 sesiones; solo la pantalla de entrada, R)

| Vista | Modo | TTFB | FCP | LCP | DCL | Carga | Listo | T_tailwind | CLS |
| :---- | :--- | :--: | :-: | :-: | :-: | :---: | :---: | :--------: | :-: |
| R Acceso | claro | | | | | | | | |
| R Acceso | oscuro | | | | | | | | |

**Tabla C · Peso y peticiones en frío, reconstruidos por vista** (suma de URL únicas con el tamaño de su primera transferencia)

| Vista | Peticiones totales | Externas | Hosts externos | Transferido (KB) | Comprimido (KB) | Descomprimido (KB) | Recursos sin tamaño (n) |
| :---- | :----------------: | :------: | :------------: | :--------------: | :-------------: | :----------------: | :---------------------: |
| R Acceso | | | | | | | |
| V1 Detalle de pedido | | | | | | | |
| V2 Listado de pedidos | | | | | | | |
| V3 Trabajo semanal | | | | | | | |
| V4 Nuevo pedido | | | | | | | |

**Tabla D · Reparto por host** (una fila por vista y host; se llena desde `recursos`)

| Vista | Host | Peticiones | Transferido (KB) | Descomprimido (KB) |
| :---- | :--- | :--------: | :--------------: | :----------------: |
| | | | | |

**Tabla E · Hoja de la sesión** (M11)

| Dato | Valor |
| :--- | :---- |
| Fecha y hora | |
| Commit de `main` | |
| `@playwright/mcp` · Edge | |
| `navigator.connection` (tipo · rtt · bajada) | |
| Volumen sembrado (clientes · productos · pedidos · semana · ítems y pagos del detalle) | |
| Cargas descartadas (n y motivo) | |

### Lo que espero ver (hipótesis [inferido], no resultados)

Se escriben antes de medir para que la medición pueda **contradecirlas**. Una hipótesis que la medición no confirme se dice en la bitácora.

- **H1.** El script de Tailwind es el recurso más pesado una vez descomprimido y mayor que cualquier otro por un margen grande (la definición dice «unos 400 KB»).
- **H2.** Todas las vistas hacen al menos 16 peticiones, de ellas al menos 12 a cinco hosts externos (E1).
- **H3.** «Nuevo pedido» es la más pesada y la que más peticiones hace (E4), y su HTML crece con los clientes sembrados.
- **H4.** El FCP no ocurre antes del fin de la respuesta del script de Tailwind y de las hojas de Google Fonts, porque ambos bloquean el pintado (E1).
- **H5.** En modo claro, el FCP es el de un destello oscuro (E3).
- **H6.** Las tres vistas que no usan Select2 ni Summernote descargan igual esas librerías (E1).

## Límites

Lo que esta medición **no** puede decir, y que se repite en la bitácora y en la tabla de resultados:

1. **Medir en local no es medir producción.** El servidor de desarrollo no comprime, sirve los estáticos de otra forma, usa HTTP/1.1 sin HTTPS, y corre con una base diminuta frente a una de cientos o miles de filas (E5). Las cifras son **comparables entre sí** (08-01 contra 08-09) y **no** son las que ve el cliente.
2. **No reproduce el «unos 10 s» de AUD-04-005.** Esa espera se explica en el servidor tras una recarga o una hibernación (arranque en frío de 5,00 a 7,97 s, mediana 5,66 s [consola], `auditoria-tecnica.md`, AUD-05-032) y en la red real del equipo del cliente. Ninguna de las dos aparece aquí. La 08-01 **avanza** AUD-04-005 con la parte del navegador; **no la cierra**.
3. **Los CDN dependen de internet.** Las cifras de Tailwind, Google Fonts, jsDelivr y jQuery incluyen la red del desarrollador el día de la medición, que cambia entre el 2026-12 y la fecha de la 08-09. Se anota `navigator.connection` y se repite; no hay manera de fijarla. **La 08-09 no tendrá este ruido** (todo sale del propio servidor): una parte de la mejora medida será, precisamente, haber quitado la dependencia de internet. Es un efecto real y también un sesgo a favor de la 08-09 si no se lee con cuidado.
4. **Los CDN pueden no informar su tamaño.** Para un recurso de otro dominio, el navegador entrega `transferSize`, `encodedBodySize` y `decodedBodySize` en **cero** si el servidor no envía `Timing-Allow-Origin` [inferido de la especificación de *Resource Timing*; **no verificado** para ninguno de los cinco hosts]. Si pasa, los bytes de ese host **no se pueden medir con Playwright**: se informa el número de recursos sin tamaño (tabla C) y la suma queda como «**al menos**». Esto sesgaría la comparación contra la 08-09, donde todo es del propio dominio y sí se mide. Es la razón de la salida condicionada de D1 (opción C) y del sondeo del paso 5.
5. **Sin limitación de red ni de procesador.** Playwright MCP no expone esa herramienta: se mide en un PC con buena conexión. Lo que en un celular o con red lenta tarda varias veces más (descargar y ejecutar 400 KB de JavaScript) **no se ve**. Los cambios en proporción (08-01 contra 08-09) son más confiables que los valores absolutos.
6. **Caché fría reconstruida, no medida de verdad por vista** (M6): el acceso deja en caché lo compartido. La reconstrucción cuenta bytes y peticiones, **no tiempos** de cada vista en frío; los tiempos fríos solo existen para el acceso.
7. **Una sola máquina, un solo navegador, una sola jornada.** Edge sin ventana (D1), 1280 × 800 (D5), un solo equipo. No se sabe desde qué dispositivos entra el equipo del cliente: el `access.log` lo diría (agente de usuario) y **no se midió**.
8. **No se mide el panel** (primera pantalla tras ingresar) ni las pantallas de `/base_datos/`.
9. **Estáticos locales con peticiones condicionales:** `runserver` entrega `Last-Modified` pero no `Cache-Control`; en caché tibia el navegador puede revalidar (304) en vez de reutilizar sin preguntar, y eso cuenta como petición con muy poco peso [inferido]. En producción las cabeceras pueden ser otras.
10. **La API de rendimiento no ve lo que Playwright bloquea** ni lo que ocurre antes de `load` y no se registra: de ahí el contraste del método (M8). Y **no mide el trabajo de Tailwind después de `load`** (regenera CSS cuando el DOM cambia, por ejemplo cuando Select2 inserta nodos).
11. **Las dos filas de «Nuevo pedido» dependen de D3:** con pocos clientes, el HTML pesa menos que en producción (E4).

## Alcance

1. **Decisiones D1 a D8** resueltas por el desarrollador y el método (sección anterior) reescrito con ellas.
2. **Siembra reproducible de `manzagrafica_e2e`** (D3): el script o, si D3 elige otra cosa, el procedimiento alternativo.
3. **Sondeos previos** de herramienta y de datos (pasos 5 y 6): lo que decide si el método sirve.
4. **Medición** de las vistas de D2 en los estados, anchos y modos de D4 y D5, con las repeticiones de D6.
5. **Tablas A a E llenas** y una lectura honesta de las hipótesis H1 a H6.
6. **Notas de estado** (sin cerrar) en AUD-04-005, AUD-01-010 y AUD-03-005 de `auditoria-tecnica.md`.
7. **Entrega** de los pasos exactos al desarrollador para el contraste de producción (D8), si lo elige.
8. **Documentos vivos:** bitácora de ejecución, registro y, si D3 = A, la sección 11.3 de `pruebas.md`.

## Fuera de alcance

- Cambiar plantillas, estilos, `index.js`, `index.css` o la configuración de Playwright. **Quitar orígenes de la lista blanca** (lo proponen las 08-05 a 08-07, y `.claude/` lo edita el desarrollador): la 08-01 los necesita **abiertos**.
- Medir el servidor (Épica 05), el arranque en frío, el PDF o las consultas.
- Medir el panel, `/base_datos/` o cualquier pantalla fuera de D2.
- Corregir lo que la medición muestre. Si algo salta a la vista (por ejemplo, un recurso que falla), se anota como propuesta en el registro.
- La 08-02 en adelante: sus pasos, su orden y sus decisiones no se inventan aquí.
- Todo lo del cotizador (RDA-031) y ITM-05, y las demás épicas.
- Agregar dependencias (Lighthouse, `playwright` por separado u otra): requeriría consulta y no hace falta.

## Quién hace qué

| Parte | Agente | Desarrollador |
| :---- | :----: | :-----------: |
| Resolver D1 a D8 y aprobar el inicio | No | Sí |
| Docker y MySQL local encendidos, `manzagrafica_e2e` migrada | No | Sí (el agente no ejecuta `docker`, `mysql` ni `mysqldump`) |
| Escribir y correr el script de siembra (D3 = A) en la base `manzagrafica_e2e` | Sí | Revisa el script |
| Servidor 8001 y medición con Playwright MCP | Sí, si el MCP está conectado | Si no, él mide (D1 = B) |
| Aplicar `migrate` en la base inventada si hiciera falta | **No sin consulta** (`AGENTS.md`, sección 6) | Aprueba o lo hace él |
| Tablas llenas, bitácora y registro | Sí | Revisa |
| Contraste de producción con las herramientas del navegador (D8) | **No** (nunca producción) | Sí; el agente entrega los pasos |
| Commit, etiqueta y despliegue | No | Sí |
| Retirar orígenes de la lista blanca de Playwright (`.claude/`) | Propone, en las 08-05 a 08-07 | Edita |

## Decisiones

Ninguna contradice una RDA aceptada: D1 aplica la RDA-025 (Playwright MCP solo en `127.0.0.1:8001` y `manzagrafica_e2e`) y la nota del 2026-11-28 de la definición; D3 propone código nuevo bajo `scripts/` (permitido sin consulta por `AGENTS.md`, sección 6, y por precedente: `scripts/diagnostico/consultas_por_pagina.py`), y **no agrega dependencias**. **Todas están abiertas (`PENDIENTE_DESARROLLADOR`).** Cada una lleva una recomendada; ninguna está resuelta.

### D1. Herramienta de medición · bloquea los pasos 5 en adelante

La definición exige que la 08-09 repita **el mismo método**, así que la herramienta se fija ahora.

- **A (recomendada): Playwright MCP.**
  - *Pros:* el mismo navegador y la misma configuración cada vez, escritos en `pruebas.md`; el agente repite el método sin depender de la memoria de nadie; la API de rendimiento da tiempos y tamaños por recurso en un formato que se puede guardar y comparar; trabaja solo con datos inventados; sin consulta (`browser_evaluate` en `allow` desde el 2026-12-15).
  - *Contras:* sin limitación de red ni de procesador (Límite 5); los recursos de dominios externos pueden venir sin tamaño (Límite 4); Edge se actualiza solo; la caché fría exige cerrar el navegador y volver a ingresar (M6); no verifiqué que `browser_close` deje la caché y la sesión vacías: el paso 5 lo comprueba.
- **B: herramientas de desarrollo del navegador, medidas por el desarrollador.**
  - *Pros:* la pestaña **Red** muestra el tamaño transferido real de **todos** los dominios; «Desactivar caché» da una fría verdadera por vista sin pasar por el acceso; permite limitar la red y el procesador; Lighthouse da CLS y *Total Blocking Time*.
  - *Contras:* manual: depende de la mano y de los gestos de cada día; el agente no puede repetirlo ni verificarlo; lleva más tiempo; variaciones por extensiones del navegador; la 08-09 depende de que él repita exactamente lo mismo.
- **C: mixto, solo si hace falta.** Playwright para tiempos y conteos y herramientas del navegador del desarrollador **solo** para los bytes de los hosts que no informen tamaño (y, si se quiere, la fría verdadera por vista).
  - *Pros:* cubre el hueco de la opción A sin renunciar a ella.
  - *Contras:* dos herramientas: la 08-09 debe repetir las dos; más trabajo del desarrollador.
  - *Cuándo se activa:* **solo** si el sondeo del paso 5 muestra recursos externos sin tamaño. Por eso A es recomendada «con salida a C».

### D2. Vistas a medir · bloquea la medición

- **A (recomendada): V1, V2, V3 y V4 más el acceso como referencia fría** (tabla de «Las vistas a medir»).
  - *Pros:* son exactamente las tres de la 05-00 más «Nuevo pedido» (AUD-04-005); el acceso da la fría pura; es la lista del criterio de término de la épica.
  - *Contras:* el tercer puesto es frágil (146 contra 88); el panel queda fuera.
- **B: A más el formulario de pago** (88 peticiones; la cuarta pantalla más usada, con una escritura frecuente).
  - *Pros:* cubre la acción de registrar un pago.
  - *Contras:* +25 % de mediciones; el criterio de término habla de «las tres vistas»; la 08-09 debe medirla también.
- **C: solo V1 a V4, sin acceso.**
  - *Pros:* menos trabajo.
  - *Contras:* no hay una referencia fría pura (el acceso es la única pantalla que el navegador abre sin nada en caché) y el acceso cambia en la 08-03 (deja de tener su propio `<head>`): sin línea base, no se puede comparar su mejora.

### D3. Siembra reproducible de `manzagrafica_e2e` · bloquea los pasos 3 y 4

Para que «Nuevo pedido» pese como en producción (E4) y la 08-09 mida **lo mismo**, hace falta el mismo volumen. Hoy `manzagrafica_e2e` tiene lo que alguien cargó a mano.

- **A (recomendada): un script nuevo en `scripts/diagnostico/` (nombre propuesto `sembrar_base_e2e.py`) que usa las factorías de `pedidos/tests/factorias.py`.** *Esto es código nuevo.*
  - *Qué hace (propuesta):* se niega a correr si `DB_NAME` no es `manzagrafica_e2e` o si el servidor de la base no es local (como `consultas_por_pagina.py` con la réplica); vacía las tablas de negocio y las vuelve a llenar; **sin azar** (nombres con contador, `Cliente de Prueba N`, teléfonos `+56 9 0000 NNNN`); **fechas relativas a hoy en hora de Chile** (`timezone.localdate()`), para que «trabajo semanal» tenga siempre pedidos esta semana; imprime los recuentos.
  - *Volumen propuesto (elegido por el redactor; no medido):* **872 clientes** y **55 productos** (las últimas cifras documentadas, E4), **30 pedidos** (tres páginas en el listado), de ellos **20 con entrega en la semana en curso**, y **un pedido de detalle** con 4 ítems y 2 pagos. El tamaño de las filas de pedidos no cambia lo que mide el navegador; el de clientes y productos sí. **`PENDIENTE_DESARROLLADOR`:** dar cifras de hoy de clientes, productos y pedidos de la semana (no constan).
  - *Pros:* reproducible y **idéntica** en la 08-09; replica el peso real de «Nuevo pedido»; el agente lo corre sin intervención; deja la sección 11.3 de `pruebas.md` con un procedimiento de verdad.
  - *Contras:* código nuevo (unas 150 líneas estimadas [inferido]) con su propia guardia; hay que mantenerlo si el modelo cambia; las factorías son de pruebas y el script las importa (ya lo hace `consultas_por_pagina.py`).
- **B: sin código: cargar a mano por la interfaz** (`pruebas.md`, 11.3, paso 4).
  - *Pros:* no hay nada que mantener.
  - *Contras:* cargar 872 clientes a mano no es realista; con pocos clientes, «Nuevo pedido» queda **subestimado**; dos cargas manuales (08-01 y 08-09) nunca serán idénticas. Mitigación: medir el peso por cliente (HTML con N y con N + k clientes) y **extrapolar a 872** como cifra derivada, no medida.
- **C: sin código: que el desarrollador mida en la réplica local** (datos reales, puerto 8000) con las herramientas del navegador y entregue solo cifras.
  - *Pros:* volumen y datos reales; sin código.
  - *Contras:* el agente no puede abrir la réplica (RDA-025): es la herramienta B de D1, con sus contras; la réplica no es producción; las cifras de la 08-01 y la 08-09 dependen de que la réplica esté igual de actualizada.

### D4. Estado de la caché · bloquea la medición

- **A (recomendada): dos estados**: fría por el acceso y reconstruida por vista (M6); tibia por vista.
  - *Pros:* separa el costo del primer día (donde pesan los CDN) del de la jornada; la reconstrucción no depende de qué se visitó antes.
  - *Contras:* la «fría por vista» cuenta bytes y peticiones, no tiempos; la reconstrucción añade pasos de análisis.
- **B: solo tibia.**
  - *Pros:* lo más simple; es lo que ve el equipo casi siempre.
  - *Contras:* oculta el mayor costo de Tailwind (el script se descarga solo la primera vez) y subestima lo que la 08-09 mejorará.
- **C: fría en cada repetición de cada vista** (navegador nuevo, acceso y vista).
  - *Pros:* fácil de explicar.
  - *Contras:* el acceso ya guardó en caché lo compartido, así que la vista **no** es fría [derivado]; son unas 8 llamadas por repetición, mucho trabajo para un resultado engañoso.

### D5. Ancho y modo · bloquea la medición

- **A: 1280 × 800 y 360 × 800, en claro y oscuro** (cuatro combinaciones).
  - *Pros:* cubre escritorio y celular.
  - *Contras:* duplica el trabajo; a 360 px el menú lateral no se oculta (defecto registrado el 2026-11-28, `pruebas.md` 11.9, punto 6): mide una pantalla que no es la del celular real; los bytes y las peticiones no cambian con el ancho.
- **B (recomendada): 1280 × 800, claro y oscuro.**
  - *Pros:* menos mediciones; el ancho cambia poco el peso y casi nada los tiempos de red; los dos modos se informan por separado (E3).
  - *Contras:* no se sabe si el equipo usa escritorio o celular (no está medido); si usa celular, se queda corto.
- **C: 1280 × 800 solo en modo oscuro** (el que no tiene destello).
  - *Pros:* mínimo.
  - *Contras:* no mide el modo claro, que es el de la configuración de partida de Playwright y de quien no use el botón.

### D6. Repeticiones y estadístico · bloquea la medición

- **A (recomendada): tibia 5 cargas (más 1 de calentamiento); fría 3 sesiones; mediana y rango; sin p95; criterio de ruido `(máx − mín) / mediana > 0,5` → repetir la celda una vez.**
  - *Pros:* alcanza para ver el ruido sin pasar de unas 150 llamadas [derivado: 8 celdas tibias × 6 cargas × 2 llamadas ≈ 96; 6 sesiones frías ≈ 50]; coincide con la regla de la 05-06 (mediana siempre, p95 solo con n ≥ 20).
  - *Contras:* con 5 cargas la mediana todavía es sensible si hay dos corridas raras.
- **B: 3 y 3.**
  - *Pros:* más rápida.
  - *Contras:* medianas frágiles; el rango dice poco.
- **C: 10 tibias y 5 frías.**
  - *Pros:* más robusta.
  - *Contras:* el doble de llamadas, y el criterio de ruido sigue siendo el mismo.

### D7. Qué se entiende por «listo para usar» y qué métricas se toman · bloquea la medición

- **A (recomendada): FCP, LCP, `DOMContentLoaded`, `load`, CLS y `T_tailwind`; «listo» = el mayor entre el fin de `load` y el fin de la última respuesta de cualquier recurso, tras 2 s sin peticiones nuevas** (M8).
  - *Pros:* todo sale de la API de rendimiento, sin inyectar código antes de que la página cargue; reproducible; cubre el síntoma de la definición («aparece sin estilos») con `T_tailwind` contra el FCP.
  - *Contras:* «listo» no ve el trabajo de Tailwind después de `load` ni mide la percepción; `T_tailwind` es una cota inferior.
- **B: A más Lighthouse** (rendimiento) del desarrollador en las herramientas del navegador.
  - *Pros:* añade *Total Blocking Time* y una nota compuesta.
  - *Contras:* otra herramienta (D1 = C); el puntaje compuesto depende de la versión de Lighthouse y cambia solo.
- **C: solo `load`.**
  - *Pros:* el más simple.
  - *Contras:* `load` no dice cuándo se puede *leer* ni cuándo la página se *ordena*; no responde a AUD-04-005.

### D8. Contraste con producción · no bloquea nada

- **A (recomendada): una sola vez, el desarrollador, con las herramientas del navegador, en producción.** Una vista («Nuevo pedido», la de AUD-04-005), **3 cargas con la caché desactivada y 3 con ella**, sin limitar la red, desde su conexión habitual; **entrega solo cifras** (tiempos, peso, peticiones), nunca capturas. El agente entrega los pasos exactos en la bitácora (`_planificacion/README.md`, «Evidencia de producción»). Se repite igual en la 08-09.
  - *Pros:* ata las cifras locales con lo que vive el cliente; muestra si el servidor de producción comprime y si los CDN informan su tamaño; en producción «Nuevo pedido» ya trae los 872 clientes.
  - *Contras:* tiempo suyo; mide su red; una primera carga tras hibernación incluye el arranque del servidor, y conviene anotarlo; no es una base inventada: ve datos reales en su pantalla (no los pasa al agente).
- **B: ninguno.** Se acepta el límite 1.
- **C: lo mismo, pero en la réplica local** (puerto 8000).
  - *Pros:* volumen real sin tocar producción.
  - *Contras:* no dice nada de PythonAnywhere; la réplica no es producción.

## Supuestos del redactor (sin decisión; el desarrollador puede vetarlos al aprobar el inicio)

- **S1 · Entorno:** Docker y MySQL local están encendidos, `manzagrafica_e2e` existe y está migrada. Si faltara `migrate`, **se consulta** (regla de `AGENTS.md`, sección 6); el agente no lo aplica por su cuenta.
- **S2 · Nombres:** `sembrar_base_e2e.py` (en `scripts/diagnostico/`) y la bitácora `bitacora-08-01-ejecucion.md` son propuestas.
- **S3 · Dónde van las cifras:** las tablas A a E se llenan en la sección «Resultado de la ejecución» de este archivo y las salidas crudas en la bitácora de ejecución. Lo que aporte el desarrollador (D8) iría a un archivo de evidencia propio, **no se crea ahora**.
- **S4 · Sin despliegue propio:** la iteración no cambia el comportamiento de la aplicación; si D3 = A, el script viaja con el siguiente despliegue sin efecto. No hay etiqueta propuesta.
- **S5 · No se toca nada de lo medido:** ni plantillas ni `index.js`. Si el agente ve algo roto, lo anota como propuesta.
- **S6 · Una sola versión de la aplicación:** se mide `main` en el commit que haya al iniciar (se anota); si cambia a mitad de la medición, se vuelve a empezar la tanda.
- **S7 · Las comprobaciones previas mandan:** si el sondeo del paso 5 muestra que el método no sirve (por ejemplo, `browser_close` no vacía la caché), se detiene y se consulta; **no se improvisa otro método**.

## Pasos

Cada paso se anota en la bitácora de ejecución. **Qué decisión bloquea qué:** D1 → paso 5; D2 → pasos 8 a 12; D3 → pasos 3 y 4; D4 a D7 → pasos 8 a 12; D8 → ninguno. Sin D1 a D3 resueltas se hacen los pasos 0 a 2 y se detiene.

**Por qué este orden:** (1) se comprueba que nada cambió desde la redacción; (2) se resuelven las decisiones antes de escribir nada; (3) se siembran los datos **antes** de medir, porque cambian el resultado (E4); (4) se hacen **sondeos** de lo que no pude verificar (tamaños de otros dominios, caché al cerrar, hook de `browser_evaluate`) antes de gastar las 150 llamadas de la medición; (5) se mide primero lo más barato y lo más informativo (la fría del acceso), (6) se llena la tabla con lo que salió, sin interpretar de más; (7) se apaga todo y se escribe.

### Bloque A · Antes de tocar nada

0. **Deriva.** `git log --oneline 5514eb2..HEAD -- pedidos/templates pedidos/static pedidos/urls.py pedidos/forms.py PedidosApp/settings.py` y `git status --short`. Si cambiaron `base.html`, `login.html`, `index.js`, `index.css`, `forms.py`, `settings.py` o las rutas, **se vuelven a leer E1 a E5 y se avisa**: los números de este documento valen para `5514eb2`.
1. **Decisiones.** El desarrollador resuelve D1 a D8 y aprueba el inicio. El agente reescribe «Método» con lo elegido y deja D1 a D8 en «Cerradas» del registro.
2. **Entorno.** `/mcp` muestra `playwright` conectado; Docker y MySQL, encendidos (los enciende el desarrollador); `python manage.py check` y `python manage.py makemigrations --check --dry-run` sin cambios; `showmigrations` de `manzagrafica_e2e` al día (S1).

### Bloque B · Datos

3. **Siembra (D3).** Si D3 = A: escribir primero una **guardia** que falle (el script se niega con otra base o con un servidor que no sea local) y luego el script, con el volumen aprobado. Se corre **solo** con `DATABASE_URL= DB_NAME=manzagrafica_e2e`. No se ejecuta contra la réplica ni contra ninguna otra base. Si D3 = B o C, este paso se reemplaza por el procedimiento elegido.
4. **Recuento y datos de cada vista.** Anotar clientes, productos, pedidos, pedidos de la semana y los ítems y pagos del pedido del detalle. Elegir y anotar **qué pedido** es el del detalle (sin dejar su número en un documento: se escribe «el pedido sembrado de detalle»).

### Bloque C · Sondeos (no son mediciones)

5. **Sondeo del método** (D1). Levantar el servidor 8001 en segundo plano; entrar por `…/accounts/login/?next=/pedidos/lista/` con `E2E_USUARIO` y `E2E_CLAVE`; y comprobar, sin anotar cifras como resultado:
   - (a) `index.css` e `index.js` responden 200 (E5);
   - (b) el script de M8 corre sin pedir permiso y devuelve todos los campos (incluido `responseStatus`, `transferSize`, `navigator.connection` y la pintura): si Edge sin ventana no entrega FCP o LCP, se anota y se consulta;
   - (c) **tamaño de los recursos de otros dominios:** contar los recursos de `cdn.tailwindcss.com`, `fonts.googleapis.com`, `fonts.gstatic.com`, `cdn.jsdelivr.net` y `code.jquery.com` con `transferSize`, `encodedBodySize` y `decodedBodySize` **todos en cero**. **Si hay alguno, se activa D1-C** para esos hosts;
   - (d) `browser_close` y volver a entrar: la sesión y la caché quedan vacías (el acceso pide credenciales y los recursos externos vuelven a transferirse);
   - (e) la cuenta de `browser_network_requests` (`static: true`) coincide con `recursos.length + 1`;
   - (f) un `browser_navigate` a la misma dirección **no** recarga a la fuerza: los estáticos aparecen en caché o con 304;
   - (g) el valor del mismo script en modo claro (`esquema`, `claseDark`) tras `browser_emulate_media` y recarga (E3).
6. **Congelar el método.** Si el sondeo pasó, copiar a la bitácora el script exacto, la secuencia de pasos de M6 y la hoja de la sesión (M11). **Desde aquí no se cambia nada del método** (S7).

### Bloque D · Medición

7. **Hoja de la sesión** (tabla E).
8. **Fría, acceso.** Por cada modo (claro y oscuro): `browser_close` → navegar al acceso → script de M8; 3 sesiones. Tabla B y, en la tabla D, el reparto por host del acceso.
9. **Inventario en frío de cada vista.** En **una** sesión fría por modo: acceso, inicio de sesión y cada vista una vez, **en el mismo orden siempre** (V1, V2, V3, V4); el script de M8 en cada una; con eso se arma la tabla C (URL únicas, tamaño de la primera transferencia).
10. **Tibia, cada vista y cada modo.** En una sesión ya iniciada: 1 carga de calentamiento y 5 cargas medidas por celda (8 celdas); entre un modo y otro, `browser_emulate_media` y recarga. Tabla A. Si una celda supera el criterio de ruido, se repite una vez (M7).
11. **Cargas descartadas** (M9): contarlas y anotar el motivo.
12. **Apagar.** Detener el servidor y comprobar que quedó apagado: `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8001/accounts/login/` debe responder `000`. Cerrar el navegador.

### Bloque E · Cierre

13. **Lectura de resultados.** Para cada hipótesis H1 a H6: confirmada, contradicha o no concluyente, con la cifra al lado. Sin causas inventadas: lo que solo se pueda inferir, se marca [inferido].
14. **Notas de estado, sin cerrar:** AUD-04-005 (la parte del navegador tiene línea base; sigue abierta), AUD-01-010 y AUD-03-005 en `auditoria-tecnica.md`. Si D3 = A, actualizar `pruebas.md`, 11.3, paso 4 (la orden de siembra deja de estar «sin destino»).
15. **Entrega al desarrollador:** resumen, archivos modificados, los pasos del contraste de producción (D8, si lo eligió), y el mensaje de commit sugerido (`AGENTS.md`, sección 10, paso 8). Estado `En revisión`.
16. **La 08-09 repite este documento:** al cerrar, se deja un aviso en el registro de que la 08-09 usa el método congelado, la misma siembra y el mismo orden.

## Pruebas y guardias nuevas

Si D3 = A (único caso con código):

| Prueba o guardia | Qué fija |
| :--------------- | :------- |
| **G1** (nueva, en rojo primero) | El script **se niega** a correr si `DB_NAME` no es `manzagrafica_e2e`, si el servidor de la base no es local o si falta el nombre. Sale con código distinto de cero **sin tocar ninguna fila** |
| **G2** | Con la base de pruebas de Django (efímera, MySQL), el script crea el volumen declarado y es repetible: dos corridas dejan los mismos recuentos |

No se agregan pruebas de comportamiento de la aplicación: la iteración no la cambia. La suite completa no es criterio (no se toca `pedidos/`), pero se corre antes de entregar (`python manage.py test pedidos`) para comprobar que el script nuevo no la rompe.

## Cómo se demuestra cada cosa

1. **Que el método es repetible:** la hoja de la sesión, el script exacto y el orden quedan en la bitácora; la 08-09 los reutiliza sin cambios. **Prueba de repetibilidad:** la celda más ruidosa se corre dos veces (M7); si el rango es mayor que el 50 % de la mediana, se informa.
2. **Que la tabla refleja lo medido:** cada cifra de las tablas A a D sale de una salida cruda guardada en la bitácora de ejecución.
3. **Que los datos son los mismos en la 08-09:** el recuento sembrado (tabla E) coincide.
4. **Que no se tocó la aplicación:** `git diff --stat` solo muestra documentos y, si D3 = A, el script y su guardia; `makemigrations --check --dry-run` sin cambios.

## Criterios de aceptación

- [ ] D1 a D8 resueltas por el desarrollador y «Método» reescrito con lo elegido, antes de medir.
- [ ] La siembra de D3 existe y la base `manzagrafica_e2e` tiene el volumen declarado; el recuento queda en la bitácora; la guardia G1 se vio en rojo antes de escribir el script (si D3 = A).
- [ ] El sondeo del paso 5 hecho (a a g) y sus resultados anotados; si algún host externo no informa tamaño, D1-C activada y explicada.
- [ ] Método congelado en la bitácora: script exacto, secuencia, orden de las vistas y hoja de la sesión.
- [ ] Tablas A, B, C, D y E llenas para las vistas de D2, con mediana y rango y con las cargas descartadas contadas; ninguna casilla inventada: lo que no se pudo medir dice «no medible» y por qué.
- [ ] Las seis hipótesis H1 a H6 tienen su veredicto.
- [ ] Los límites 1 a 11 aparecen en la bitácora de ejecución, con los que hayan cambiado.
- [ ] El servidor 8001 quedó apagado (`000`), el navegador cerrado y `.playwright-mcp/` sin capturas de pantallas (solo salidas de cifras).
- [ ] Notas de estado en AUD-04-005, AUD-01-010 y AUD-03-005, **sin cerrar ninguno**.
- [ ] Los pasos del contraste con producción entregados, si D8 ≠ B.
- [ ] `AGENTS.md`, `DESIGN.md`, `README.md` y `_planificacion/README.md` sin editar; sin migraciones; sin dependencias nuevas; `.env`, `.claude/` y `.mcp.json` sin leer ni editar.
- [ ] Bitácora de ejecución y registro al día; estado `En revisión`; commit sugerido de una línea y de 200 caracteres o menos.

## Riesgos

| Riesgo | Efecto | Mitigación |
| :----- | :----- | :--------- |
| **Los CDN no informan su tamaño** (Límite 4) | El peso de la 08-01 queda subestimado y la mejora de la 08-09 parece mayor de lo que fue (o al revés, si se suman solo los propios) | Sondeo del paso 5(c); D1-C para esos hosts; «al menos» en la tabla; el contraste de D8 |
| **La red del día** cambia las cifras de los CDN | Una medición mala del «antes» exagera o esconde la mejora | `navigator.connection` en la hoja; 5 repeticiones; criterio de ruido; descarte de cargas con fallos de red; repetir una tanda si cambió la conexión |
| **Poco volumen en «Nuevo pedido»** | Se subestima la pantalla que más preocupa | D3 con 872 clientes; si no, extrapolación declarada como derivada |
| **La caché fría no es fría por vista** (Límite 6) | Se creen tiempos fríos que no lo son | Solo el acceso tiene tiempos fríos; las vistas, bytes y peticiones reconstruidos; se dice |
| **`browser_close` no vacía la caché** | La «fría» sería tibia | Sondeo 5(d); si falla, D1-B o C para la fría |
| **El hook de `browser_evaluate` pregunta o bloquea el script** | Se interrumpe la medición | Sondeo 5(b) antes de gastar las llamadas; el script es de solo lectura; si el hook lo bloquea, se consulta y se ajusta el script **antes** de congelarlo |
| **Edge entrega otra versión en la 08-09** | Las cifras se desplazan sin que cambie la aplicación | Se anota la versión; si cambió la mayor, se avisa; las comparaciones se leen en proporción |
| **La lista blanca pierde un CDN antes de tiempo** (alguien aplica la propuesta de la 08-05 a 08-07) | La 08-01 no se puede volver a correr, ni validar una cifra | Los orígenes se retiran **después** de medir; esta iteración va primero; la bitácora guarda las salidas crudas |
| **Un cambio de otra iteración toca `base.html` antes de medir** (Épica 14, por ejemplo) | El «antes» deja de ser el actual | Paso 0; se anota el commit en la hoja |
| **El destello oscuro del modo claro** (E3) | El FCP claro y el oscuro no se parecen | Se informan por separado y no se promedian |
| **`sweetalert2@11` es una etiqueta flotante** | El contenido del CDN puede cambiar entre la 08-01 y la 08-09 | Se anota la ruta resuelta de cada recurso; la 08-09 ya no lo pide |
| **La mantención diaria corre si se abre el panel** | Un respaldo real fuera de lugar | Entrar siempre con `next`; no abrir `/` (E6) |
| **El agente mide contra la base equivocada** | Datos reales hacia el modelo | `DATABASE_URL=` vacía y `DB_NAME=manzagrafica_e2e` (el hook lo exige); la guardia G1 del script |
| **Esperar demasiado de la medición** | Se la usa para afirmar algo sobre producción | Límites 1 y 2; el informe final los repite |
| **Más de 150 llamadas al navegador** | Sesión larga y errores | Un solo `browser_evaluate` por carga; 2 s de espera dentro del script; D6 con opciones más cortas |

## Contradicciones y avisos

1. **El detalle de pedido cambió de ruta.** La 05-00 y `linea-base-produccion.md` hablan de `GET /N/`; desde la 07-04 el detalle vive en `pedidos/<n>/` y `/<n>/` redirige de forma permanente (`pedidos/urls.py:17` y `:20`). La 08-01 mide **`/pedidos/<n>/`**, sin pasar por la redirección (que sumaría una petición que el usuario no ve en sus enlaces). Las cifras de uso (971) son de la ruta antigua; el ranking no cambia [inferido].
2. **Las tres vistas son de una ventana anterior a la 07-04** y el tercer puesto es frágil (146 contra 88): ver «Las vistas a medir».
3. **La «orden de siembra» tiene dos destinos y ninguno existe.** `pruebas.md` (11.3, paso 4) dice «mientras no exista la orden de siembra que propone el registro» y el registro (fila cerrada de la 14-05) que «sigue sin destino (sección 4)». **No la hallé en la sección 4**: la búsqueda de «siembra» solo encuentra la fila cerrada. D3 la convierte en una propuesta con dueño; no la inventé como si ya existiera.
4. **`auditoria-tecnica.md:32` remite AUD-01-010 a la «Iteración 05-04»**; la compilación de Tailwind es hoy la **08-05** (RDA-014; `definicion-epica-08.md` y su nota del 2026-10-27). **No edité la fila**; lo anoto para que se corrija con la nota de estado del paso 14.
5. **«Unos 400 KB» y «la página aparece sin estilos» son estimaciones de la definición** (alcance y «Por qué esta épica»), no mediciones [inferido]. La 08-01 las comprueba (H1, H4 y `T_tailwind`). Si la medición no las confirma, se dice sin suavizarlo.
6. **La definición pide «tiempo hasta el primer contenido pintado»; AUD-04-005 pide «tiempo total hasta que la página es usable».** No son lo mismo. D7 reúne los dos (FCP y «listo»).
7. **La parte del navegador de AUD-04-005 no explica por sí sola «unos 10 s»** (Límite 2): la iteración no puede cerrarla; solo avanza. La definición la menciona como medición de la 08-01 (alcance 10).
8. **No pude leer `.claude/mcp/playwright.config.json` ni `.mcp.json`** (lectura denegada; no lo reintenté, `AGENTS.md`, sección 6). El ancho de partida, la lista blanca y la hora de Santiago son lo que dice `pruebas.md`, 11.6, no lo que dice el archivo. Si el archivo discrepa, manda el archivo; el paso 5 comprueba lo observable.
9. **El panel es la primera pantalla de todo usuario** (`LOGIN_REDIRECT_URL = '/'`) y **no se mide**: está fuera de las tres vistas, corre la mantención diaria y el hook pregunta (`AGENTS.md`, sección 5, paso 5).
10. **La definición de la épica dice «28 plantillas» en `pedidos/templates/pedidos/`**; hoy hay 30 `.html` en esa carpeta, 2 más en `errors/` y la de acceso en `registration/` [derivado de un `ls` de solo lectura]. No afecta a la 08-01; es un dato para quien redacte la 08-02 y **no lo edité**.
11. **Documentos protegidos.** `AGENTS.md`, `DESIGN.md`, `README.md` y `_planificacion/README.md`: **no los edité**. `DESIGN.md` no lo leí (la iteración no toca plantillas ni estilos). No tengo propuestas de cambio para ellos.
12. **El valor de `DEBUG` del 8001 no se conoce** (el `.env` no se lee): si fuera `False`, `runserver` no serviría los estáticos y la página saldría sin `index.css` ni `index.js`. El paso 5(a) lo detecta.
13. **Marcas de producción.** Las cifras de producción de este documento (971, 893, 146, 88, 81 peticiones; arranque de 5,00 a 7,97 s; 872 clientes; 55 productos; 870 pedidos) vienen de otros documentos del repositorio y llevan su marca original; esta redacción no vio producción ni midió nada.

## Resultado de la ejecución

*(Se escribe al ejecutar. Las tablas A a E de «Método» se llenan aquí y las salidas crudas van a la bitácora de ejecución.)*
