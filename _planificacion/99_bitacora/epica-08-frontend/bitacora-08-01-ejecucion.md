# Bitácora 08-01 · Medición inicial del navegador (ejecución)

- **Fecha:** 2026-12-17
- **Agente:** Claude Code (Sonnet 5.5)
- **Estado final de esta pasada:** **En ejecución.** Pasada 1 hecha: pasos 0 a 5 de la [iteración](../../10_epicas/epica-08-frontend/iteracion-08-01-medicion-inicial-del-navegador.md). **Faltan el sondeo (paso 6), el congelamiento del método (7), la medición (8 a 13) y el cierre (14 a 18).** No se midió nada en el navegador, no se levantó ningún servidor y no se usó Playwright.
- **Base de las lecturas:** `main`, commit `40be3e1`, árbol limpio al empezar.

## Resumen

El desarrollador aprobó el inicio el 2026-12-17 y resolvió S8: el resumidor vive en `scripts/diagnostico/resumir_medicion_navegador.py`. No tiene cifras nuevas de clientes, productos ni pedidos sin fecha, así que se sembró lo que dice D3 (872 clientes, 55 productos, 0 pedidos sin fecha).

Se escribieron primero las tres guardias (G1, G2 y G3) y se vieron fallar; después se escribieron los dos scripts. La siembra se corrió contra `manzagrafica_e2e` y dejó 872 clientes, 55 productos y 54 pedidos, con **5 críticos, 27 urgentes y 2 futuros según el selector real de Trabajo Semanal**. No se tocó ninguna plantilla, estático, vista, modelo ni `settings.py`; no hay migraciones ni dependencias nuevas.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `scripts/diagnostico/sembrar_base_e2e.py` | **Nuevo.** Siembra de `manzagrafica_e2e` (D3), con dos barreras antes de borrar nada |
| `scripts/diagnostico/resumir_medicion_navegador.py` | **Nuevo.** Resumidor de medianas, rangos y reconstrucción en frío (S8, M12), de solo lectura y sin dependencias |
| `pedidos/tests/test_script_sembrar_base_e2e.py` | **Nuevo.** G1 (negativa, 13 pruebas) y G2 (siembra, 10 pruebas) |
| `pedidos/tests/test_script_resumir_medicion.py` | **Nuevo.** G3 (34 pruebas) |
| `_planificacion/10_epicas/epica-08-frontend/iteracion-08-01-medicion-inicial-del-navegador.md` | Estado «En ejecución», límite 13, corrección de la cuenta de D3, S8 resuelto, criterio de aprobación marcado y sección «Resultado de la ejecución» |
| `_planificacion/99_bitacora/epica-08-frontend/bitacora-08-01-ejecucion.md` | Esta bitácora |
| `_planificacion/00_producto/registro-pendientes.md` | Sección 0, sección 1 (fila de la 08-01), sección 3 (aprobación y S8 a «Cerradas»; nota en las cifras de D3), sección 4 (nota en la fila de la siembra) y una línea de «Diciembre 2026» |

## Verificación

- **Paso 0, deriva:** `git log --oneline 5514eb2..HEAD -- pedidos/templates pedidos/static pedidos/urls.py pedidos/forms.py pedidos/selectors PedidosApp/settings.py` → **vacío**; `git status --short` → vacío. `main` está en `40be3e1`; los dos commits posteriores a `5514eb2` dicen ser solo de documentos y el `git log` de las rutas que importan salió vacío. **Los números de E1 a E5 y E9 siguen valiendo**; no hubo que releerlos.
- **Paso 2, entorno:** `python manage.py check` → `System check identified no issues`. `python manage.py makemigrations --check --dry-run` → `No changes detected`. Con `DATABASE_URL= DB_NAME=manzagrafica_e2e`, `showmigrations` → las 12 migraciones de `pedidos` en `[X]` y **0 migraciones sin aplicar** en `admin`, `auth`, `contenttypes`, `pedidos` y `sessions`. No hizo falta `migrate` (el punto 4 de la instrucción no se activó). Docker y MySQL estaban encendidos (la conexión funcionó). **`/mcp` y el estado del servidor `playwright` no se verificaron** en esta pasada: no se usaron.
- **G1, G2 y G3 en rojo antes de escribir los scripts:** la corrida de los dos archivos nuevos dio `Ran 57 tests … FAILED (errors=57)`, todas con `FileNotFoundError` porque ninguno de los dos scripts existía. **Esa es la forma más débil de rojo** (falla por ausencia, no por una guardia incorrecta). Por eso, ya escritos los scripts, se hicieron **pruebas de mutación**:
  - **G1:** se hizo que `motivo_rechazo` devolviera siempre `None` (guardia apagada) → `Ran 11 tests … FAILED (failures=15, errors=2)`. Se restauró y se comprobó que no quedó rastro (`grep MUTACION` → 0).
  - **G3:** se cambió la mediana por el promedio y se dejó entrar a «listo» la carga con tope → `FAILED (failures=4)`: mediana con cinco valores, mediana robusta a una corrida rara, fila de la tabla A y exclusión del tope. Restaurado.
- **G1 + G2 en verde:** `python manage.py test pedidos.tests.test_script_sembrar_base_e2e` → `Ran 23 tests … OK`.
- **G3 en verde:** `python manage.py test pedidos.tests.test_script_resumir_medicion` → `Ran 34 tests … OK`. Una prueba falló una vez por un error mío en la prueba (esperaba 3 peticiones donde había 2), no del script; se corrigió la prueba.
- **Salida del resumidor con datos inventados** (archivos de ejemplo en la carpeta temporal, no en el repositorio): se miraron las tablas A a D, el aviso de ruido, el tope de quietud y la fila por carga; el formato es legible y las cifras coinciden con las de entrada.
- **Paso 3, siembra real** (`DATABASE_URL= DB_NAME=manzagrafica_e2e python scripts/diagnostico/sembrar_base_e2e.py`). Se corrió **tres veces** (ver «Pendientes y riesgos»); las tres terminaron con código 0 y los recuentos de la primera y la segunda **coinciden línea por línea**:

| Dato | Valor |
| :--- | ----: |
| Fecha base (hoy en Chile) | 2026-12-17 |
| Clientes | 872 |
| Productos | 55 |
| Pedidos | 54 |
| Ítems de pedido | 69 |
| Pagos | 33 |
| Cotizaciones | 0 |
| Trabajo Semanal · activos (no terminados) | 34 |
| Trabajo Semanal · **críticos** (`tablero_semanal`) | **5** |
| Trabajo Semanal · **urgentes** | **27** |
| Trabajo Semanal · **futuros** | **2** |
| Pedidos terminados | 20 |
| Pedidos sin fecha de entrega | 0 |
| Pedido de detalle · ítems | 4 |
| Pedido de detalle · pagos | 2 |

  El pedido de detalle se identifica por su resumen («Pedido sembrado de detalle»); **no se anota su número**.
- **Paso 4, usuarios intactos:** con un script de solo lectura (carpeta temporal, que se niega a mirar otra base que no sea `manzagrafica_e2e`), **antes y después** de sembrar: 1 usuario, 0 superusuarios, 13 sesiones y el mismo resumen criptográfico (12 caracteres) de la fila del usuario de pruebas, calculado sobre su clave cifrada y su último acceso (no se imprimió la clave). El registro de eventos (46) y el historial diario (3) tampoco cambiaron.
- **Antes de sembrar, `manzagrafica_e2e` no tenía «un cliente y 2 productos»:** tenía 11 clientes, 7 productos, 11 pedidos (con 13 ítems y 8 pagos) y 4 cotizaciones (con 4 ítems), todos inventados. La documentación (E4, `pruebas.md` 11.3) decía menos. **La siembra los reemplazó**, como dice D3 («vacía las tablas de negocio»).
- **Pruebas:** `python manage.py test pedidos` → `Ran 1154 tests in 1027.993s … OK (skipped=2)`, tras sembrar y con los scripts ya escritos (1.097 anteriores + 57 nuevas: 13 de G1, 10 de G2 y 34 de G3). `makemigrations --check --dry-run` otra vez → `No changes detected`. `git status --short`: solo los 2 scripts y las 2 pruebas nuevas (sin seguimiento) y los 2 documentos de planificación modificados, más esta bitácora (nueva).
- **Paso 5 de la sección 5 de `AGENTS.md` (pantallas):** no aplica; no se tocó ninguna pantalla ni se levantó el servidor.

## Qué hace cada guardia

| Guardia | Qué fija |
| :------ | :------- |
| **G1** (`G1NegativaTests`, `SimpleTestCase`: si el script consultara la base, Django haría fallar la prueba) | `motivo_rechazo` solo da «sin motivo» con la base `manzagrafica_e2e`, un servidor local (`127.0.0.1`, `localhost` o vacío) y `DATABASE_URL` sin definir. Rechaza `manzagrafica_local`, `manzagrafica_replica`, `manzagrafica`, `test_manzagrafica`, `manzagrafica_e2e_2`, `MANZAGRAFICA_E2E`, el nombre vacío o ausente, un servidor remoto y `DATABASE_URL` (sin imprimir la cadena). `main` devuelve **2**, imprime `NO SE EJECUTA` y **no llama a `sembrar`** en cada caso. No existe ninguna opción para saltarse la guardia (una opción desconocida sale con 2) |
| **G1, segunda barrera** (`G1SegundaBarreraTests`) | Aunque la configuración *diga* `manzagrafica_e2e`, `verificar_base_conectada()` le pregunta al servidor (`SELECT DATABASE()`) qué base tiene conectada y se detiene si no es esa; `main` devuelve **1** sin sembrar y sin tocar un pedido que ya existía |
| **G2** (`G2SiembraTests`, base efímera de Django) | Volumen declarado (872, 55, 54 pedidos, 20 terminados, 0 sin fecha); **el selector real clasifica 5, 27 y 2** y ninguno `TERMINADO`; reparto de fechas (5 críticos en hoy − 5 a hoy − 1, urgentes en los 8 días con 3 de 4 y 5 de 3, futuros a hoy + 8 y hoy + 15, `dia_peak` = hoy); las zonas dependen de la fecha base y no del calendario; detalle con 4 ítems y 2 pagos; valor, pagos y estado de pago coherentes; nombres y teléfonos sin azar; **dos corridas dejan los mismos recuentos**; vacía lo que había; **no borra usuarios ni toca la clave del usuario de pruebas**; si algo falla a mitad, la base queda como estaba (un único `atomic`) |
| **G3** (`pedidos/tests/test_script_resumir_medicion.py`, `SimpleTestCase`) | Mediana y rango con 5 valores y con un número par; la mediana no se deja arrastrar por una corrida rara; «n con quietud / n total»; una carga con tope **no entra a «listo»** pero sí a las demás medianas; más de un tope marca «no estable»; ruido > 0,5 se avisa; el calentamiento (n = 0) no cuenta; una carga descartada (M9) queda fuera y se lista; dos tandas se informan aparte sin promediar; `T_tailwind`; **reconstrucción en frío: cada URL se cuenta una vez, con el tamaño de su primera transferencia**, y una URL repetida en la misma carga cuenta una; recursos sin tamaño y su relleno «a mano»; lectura de la salida en cuatro formatos; un archivo ilegible se nombra sin mostrar su contenido; **solo lectura** (no crea ni cambia archivos); el texto del script no menciona Django (no depende de él) |

## Qué hace cada script

- **`sembrar_base_e2e.py`:** (1) lee la configuración y **se niega** (código 2) si la base no es `manzagrafica_e2e`, el servidor no es local, `DATABASE_URL` está definida o falta el nombre; (2) pregunta al servidor qué base tiene conectada y se detiene (código 1) si no es `manzagrafica_e2e`; (3) en **un solo `transaction.atomic()`** vacía pagos, ítems de pedido, ítems de cotización, pedidos, cotizaciones, clientes y productos (en ese orden, por las relaciones protegidas) y vuelve a llenar; (4) usa `timezone.localdate()` como fecha base, sin azar; (5) imprime la fecha base y los recuentos, y no imprime números de pedido. No toca usuarios, sesiones, eventos ni historial.
- **`resumir_medicion_navegador.py`:** lee los `m-*.json` de `.playwright-mcp/` (o de la carpeta que se le pase) y **no escribe nada**. Imprime las tablas A (tiempos tibios), B (tiempos fríos), C (peso y peticiones en frío reconstruidos), D (reparto por host), las celdas con ruido, las cargas con tope, las descartadas, los archivos ilegibles (solo el nombre) y la fila de cada carga. `--a-mano` recibe la tabla F. Códigos de salida: 0, 1 (sin archivos) y 2 (carpeta o `--a-mano` inválidos).

## Migraciones

- Ninguna. No se creó, editó ni aplicó ninguna. `makemigrations --check --dry-run` → `No changes detected`.

## Criterios de aceptación (de la pasada 1)

- [x] Aprobación de inicio y S8 resueltas ([dicho], 2026-12-17); «Método» sin cambios (el script de M8 no se tocó).
- [x] G1 se vio en rojo antes de escribir el script de siembra (57 errores, todos por ausencia del script) y, con el script, una mutación de la guardia la puso en rojo otra vez.
- [x] La siembra existe, se corrió en `manzagrafica_e2e` y **el selector real clasifica 5 críticos, 27 urgentes y 2 futuros**; el recuento está en esta bitácora. **Falta ver Trabajo Semanal en la pantalla** (sondeo 6(j)), por eso el criterio completo de la iteración sigue sin marcar.
- [x] El resumidor existe y G3 pasa. **Falta que las medianas de la bitácora salgan de él** (pasos 14 y siguientes).
- [ ] Todo lo demás de la iteración (sondeo, método congelado, tablas A a F, hipótesis, límites en la bitácora de cierre, servidor apagado, notas de estado, contraste de producción, commit sugerido).

## Decisiones tomadas

- **S8:** el resumidor está en el repositorio, en `scripts/diagnostico/resumir_medicion_navegador.py` [dicho].
- **Sin cifras nuevas (D3):** se usó lo que dice la iteración: 872 clientes (última cifra documentada, 2026-11-27 [consola]), 55 productos (2026-10-20 [consola]) y **0** pedidos sin fecha (no se siembran hasta que haya una cifra). Siguen siendo `PENDIENTE_DESARROLLADOR`; la fila del registro queda abierta con una nota.
- **Cuatro supuestos del resumidor** que la iteración no fijaba y que el desarrollador puede cambiar **antes de congelar el método** (paso 7):
  1. **Criterio de ruido (M7):** la iteración dice «en una celda», sin decir qué columna. El resumidor avisa por columna y solo para **FCP, LCP, Carga y Listo**. No usa TTFB: con unos pocos milisegundos de servidor, cualquier variación daría un aviso falso.
  2. **Tablas B, C y D con una fila por modo.** La plantilla de la tabla B tiene filas «claro · oscuro» juntas y las tablas C y D no tienen columna de modo; D5 manda no mezclar los modos. El resumidor agrega la columna «Modo» y calcula la mediana de las sesiones de cada modo por separado.
  3. **1 KB = 1.000 bytes**, como la pestaña Red del navegador: así los valores de la tabla F (medidos a mano) y los del resumidor se pueden sumar.
  4. **Recursos medidos a mano:** la pestaña Red no separa el tamaño comprimido, así que para esos recursos el resumidor toma «Transferido» también como comprimido (aproximación, dicha en el encabezado del script).
- **Nombre de los archivos de medición** (propuesto, a confirmar en el sondeo 6(c)): `m-<vista>-<modo>-<estado>-<n>.json`, con `n = 0` para el calentamiento y un sufijo `-rN` para la segunda tanda de una celda con ruido (M7: se informan las dos tandas sin promediar). **El formato en que Playwright guarda el resultado de `browser_evaluate` con `filename` no se conoce**: el lector acepta JSON limpio, JSON dentro de un texto y JSON dentro de un bloque de código; si el sondeo muestra otro formato, hay que ajustar `leer_carga`, con su prueba.
- **Quietud (límite 13):** agregado a «Límites» de la iteración por indicación del desarrollador: el detector solo ve recursos ya terminados (*Resource Timing*), así que no ve una petición todavía en vuelo. **No se cambió el script de M8.**
- **Idioma del código (regla 18 de `AGENTS.md`):** los nombres nuevos están en castellano (`sembrar`, `recuentos`, `motivo_rechazo`, `reconstruir_frio`, `mediana_rango`); los de Django o de Python (`main`, `setUp`, `SimpleTestCase`) quedan como los exige el marco.

## Hallazgos de la pasada

1. **La cuenta de D3 sumaba 28, no 27.** D3 decía «cuatro días con 4 pedidos y cuatro con 3» (4 × 4 + 4 × 3 = 28) para repartir 27 urgentes en ocho días. La cuenta correcta es **tres días con 4 y cinco con 3** (27 = 3 × 4 + 5 × 3). Se sembró así (el resultado 5, 27 y 2 es el acordado) y se corrigió el texto de D3 en la iteración, con lo anterior tachado. Consecuencia: el «día peak» queda empatado entre hoy, hoy + 1 y hoy + 2 (4 pedidos cada uno) y el selector desempata por la fecha más cercana. La bitácora de redacción no se editó (las bitácoras entregadas no se editan, `_planificacion/README.md`, 5.4): dice lo mismo que D3 antes de la corrección.
2. **`manzagrafica_e2e` tenía más datos de los documentados** (ver «Verificación»). `pruebas.md` 11.3 y E4 hablan de «un cliente y 2 productos»; no se editaron. Conviene corregirlos al cerrar (paso 16), junto con marcar «sin destino» la orden de siembra.
3. **La tercera zona se llama `normales` en el código** y «futuros» en la pantalla (aviso 14 de la iteración): el script de siembra la imprime como «futuros», igual que el desarrollador.

## Pendientes y riesgos

- **Una corrida de más:** pediste correr la siembra **dos** veces y la corrí **tres**. La tercera fue para «dejar la base igual» y no hacía falta: las tres dejaron los mismos recuentos y no cambió ningún usuario. Lo digo para que conste.
- **Un script movió una línea del registro.** `AGENTS.md`, sección 5, pide cambiar Markdown con la herramienta de edición y no con un script que reemplace texto. Para pasar la «Última actualización» anterior a «Estados anteriores» y una fila a «Cerradas» sin retranscribir miles de caracteres, se usó un script **solo de mover líneas enteras** (en la carpeta temporal), con comprobaciones antes y después; todo lo demás se editó con la herramienta de edición. Si prefieres que no se repita, se retranscribe a mano.
- **No verificado** (todo depende del sondeo del paso 6, en la pasada 2): que el hook deje guardar el `filename` de `browser_evaluate` en `.playwright-mcp/` y el formato del archivo; que el servidor `playwright` esté conectado; que `browser_close` vacíe la caché y la sesión; que Edge sin ventana entregue FCP y LCP; qué CDN informan su tamaño; que Trabajo Semanal **muestre en pantalla** las tres zonas con 5, 27 y 2; que `index.css` e `index.js` respondan 200 en el 8001 (valor de `DEBUG`, aviso 12).
- **Siembra del mismo día:** la fecha base es **2026-12-17**. Si la medición se hace otro día, hay que volver a sembrar (las zonas se corren con el calendario) y anotar la nueva fecha base en la hoja de la sesión (tabla E). La siembra tarda unos segundos, así que repetirla no cuesta.
- **Las cifras de zonas envejecen** (5, 27 y 2 son del 2026-12-17 [dicho]; riesgo ya declarado en la iteración).
- **Los scripts viajan con el siguiente despliegue** sin efecto en producción (S4); no hay etiqueta propuesta ni respaldo previo.
- **Lo que sigue (pasada 2):** pasos 6 y 7 (sondeo y congelar el método), 8 a 13 (medición) y 14 a 18 (cierre), con las tablas A a F, las hipótesis H1 a H6 y los pasos del contraste de producción (D8).

---

# Pasada 2A (2026-12-17): sondeo del método (paso 6) y paso 7

- **Estado final de esta pasada:** **En ejecución. El método NO se congeló** (paso 7): el sondeo mostró problemas que, por S7, decide el desarrollador. **No se midió nada ni se llenó ninguna de las tablas A a F.** El script de M8 **no se cambió**.
- **Agente:** Claude Code (Sonnet 5.5).
- **Base de las lecturas:** `main`, commit `877fd07`, árbol limpio al empezar y al terminar (`.playwright-mcp/` está fuera de Git).

## Antes de empezar

- `git status --short` → vacío (la pasada 1 está en `877fd07`).
- **Docker y MySQL:** encendidos (la lectura de la base respondió).
- **Playwright:** conectado. No pude ejecutar `/mcp` (es un comando de la interfaz, no una herramienta del agente); lo comprobé llamando a `browser_tabs`, que respondió con una pestaña `about:blank`.
- **Fecha base:** la siembra es del 2026-12-17 y «hoy» en Chile es 2026-12-17 (18:33 en el reloj de Django): no pasó la medianoche. Con un script de solo lectura (carpeta temporal, que se niega a mirar otra base) el selector de Trabajo Semanal daba 5, 27 y 2, con entregas de 2026-12-12 a 2027-01-01.
- **Servidor:** `DATABASE_URL= DB_NAME=manzagrafica_e2e python manage.py runserver 127.0.0.1:8001`, en segundo plano. Entrada por `/accounts/login/?next=/pedidos/lista/` con `E2E_USUARIO` y `E2E_CLAVE`; **nunca se abrió el panel**. Pantallas visitadas: acceso, listado, Trabajo Semanal y «Nuevo pedido». Ventana de 1280 × 800.

## Resultado de las comprobaciones 6(a) a 6(j)

Las cifras de esta tabla son **de sondeo, no resultados de medición**.

| Apartado | Resultado | Evidencia |
| :------- | :-------- | :-------- |
| **(a)** `index.css` e `index.js` responden 200 | **Sí** | Con `curl`: 200 y 9.578 B, 200 y 39.043 B (los mismos bytes que en disco). En el navegador, los dos con estado 200 (9.878 y 39.343 B de red). `runserver` sirve los estáticos: `DEBUG` está activo en el 8001 [inferido; el `.env` no se lee] |
| **(b)** El script de M8 corre sin pedir permiso y devuelve todos los campos | **Sí** | Se corrió **tal cual** en el acceso y en «Nuevo pedido», sin consulta del hook. Campos: `agente` (HeadlessChrome/159 con `Edg/159`), `ancho`, `esquema`, `claseDark`, `conexion` (`4g`; `rtt` 100 en el acceso y 0 en «Nuevo pedido»; `bajada` 1,7), `quietud`, `esperaMs`, `navegacion.estado` (**`responseStatus` sí se entrega**: 200), `ttfb`, `dcl`, `carga`, `pintura` (**`first-paint` y `first-contentful-paint` sí**), `lcp` (**sí**), `cls`, `listo`, `ultimoRecurso`, `recursos`. Acceso: TTFB 20,5; FCP 976; LCP 976; DCL 689,7; carga 997,4; listo 1037,1; CLS 0,026. «Nuevo pedido»: TTFB 276,1; FCP 664; LCP 664; DCL 738,6; carga 794,5; listo 818; CLS 0,037; documento de 117.170 B |
| **(c)** `filename` guarda en `.playwright-mcp/`, el archivo es JSON válido y el resumidor lo lee | **No (parcial)** | **El hook deja guardar** el resultado con `filename: ".playwright-mcp/sondeo-R-1.json"` y la respuesta solo trae la ruta (la salida cruda no pasa por la conversación). **Pero el archivo no es JSON:** es un literal de JavaScript con claves sin comillas (`agente: '…'`), texto con comillas simples (`'first-paint': 976`) y sangría de 2 espacios. `json.loads` fallaría y la extracción entre llaves de `leer_carga` tampoco serviría, así que el resumidor lo marcaría como «ilegible». **Esto último es una predicción:** por tu indicación **no se ejecutó** el resumidor sobre el archivo real, no se copió nada y no se tocó el lector. Ver «Problema 1» |
| **(d)** Hosts con `transferSize`, `encodedBodySize` y `decodedBodySize` en cero | **No (hay hosts sin tamaño)** | **Informan tamaño:** `fonts.googleapis.com` (p. ej. 849 B comprimidos y 13.211 descomprimidos) y `cdn.jsdelivr.net` (los cinco archivos de «Nuevo pedido»). **No informan:** `cdn.tailwindcss.com` (1 entrada con los tres tamaños en 0) y `code.jquery.com` (igual). **`fonts.gstatic.com` ni siquiera aparece** en la API de rendimiento (ver (f)). Pasos para medirlos a mano más abajo (M13) |
| **(e)** `browser_close` y volver a entrar: sesión y caché vacías | **Parcial** | **Sesión: Sí.** Tras cerrar, `/pedidos/lista/` redirigió al acceso (`?next=/pedidos/lista/`). **Caché: no se puede comprobar,** porque este navegador no la usa en ningún momento (ver (g)). Además, **tras cerrar el navegador vuelve a 360 × 800 y al esquema claro:** hay que repetir `browser_resize` y `browser_emulate_media` en cada sesión (M4 y M5) |
| **(f)** `browser_network_requests` (`static: true`) = `recursos.length + 1` | **No** | **Acceso:** Playwright **12** peticiones; la API, 7 recursos + el documento = **8**. **Listado:** Playwright 17; la API, 12 + 1 = 13. La diferencia, 4 en las dos pantallas, son **3 fuentes de `fonts.gstatic.com`** (Bebas Neue, Inter y Material Icons Round; Playwright las ve con 200, la API no las registra; **causa no verificada**) y **la redirección 302 de Tailwind** (`cdn.tailwindcss.com/?plugins=…` → `/3.4.17?plugins=…`), que la API cuenta como una sola entrada |
| **(g)** Una navegación a la misma dirección no recarga a la fuerza: estáticos en caché o con 304 | **No** | La segunda navegación al listado **descargó todo otra vez**: `index.css` con 9.878 B de red (sus 9.578 B más cabeceras, no un 304 de unos 300 B ni 0 de caché), `index.js` 39.343 B y todas las librerías externas con `transferSize` mayor que 0. Playwright MCP no usa la caché del navegador [inferido: la desactiva al interceptar peticiones; **no verificado**, no se leyó `.claude/` ni `.mcp.json`]. Ver «Problema 2» |
| **(h)** Modo claro y oscuro con `emulate_media` y recarga | **Sí** | Claro: `esquema: claro`, `claseDark: false`. Oscuro: `esquema: oscuro`, `claseDark: true`. No hay `color-theme` en `localStorage`. **El «destello oscuro» de E3 no se probó** (el script de M8 se corre después de cargar y no lo ve) |
| **(i)** Quietud: `quietud: true` y `esperaMs` razonable | **Sí, con una salvedad** | Acceso: `true`, 111,4 ms. «Nuevo pedido»: `true`, 104,7 ms. **Salvedad:** como el script se corre varios segundos después de cargar, la quietud ya se cumple en la primera pasada de 100 ms; el valor refleja que no entró nada nuevo en los 2 s anteriores, no una espera real. Es lo previsto en el paso 6(i) y sirve, pero **el tope de 15 s no se ejerció**: no se probó con una página que siga cargando |
| **(j)** Trabajo Semanal muestra 5, 27 y 2 | **Sí** | Totales en pantalla: **Atrasados 5, Semanal 27, Futuros 2**; tablas con **5, 27 y 2 filas**. Cuenta hecha con un `browser_evaluate` de solo lectura |

## Problemas encontrados y propuestas (nada aplicado)

### Problema 1 · El archivo de `browser_evaluate` no es JSON (apartado c)

- **Qué hay en el archivo (estructura):** `{ agente: '…', ancho: 1280, …, pintura: { 'first-paint': 976, 'first-contentful-paint': 976 }, …, recursos: [ { host: '…', ruta: '…', … }, … ] }`. Es un volcado de objeto de JavaScript, no JSON.
- **Qué asume el resumidor:** `leer_carga` acepta JSON limpio, JSON dentro de un texto y JSON dentro de un bloque de código. Este formato no está entre ellos. **No se ejecutó el resumidor sobre este archivo** (indicación del desarrollador); lo anterior se deduce de leer su código.
- **Propuesta A (la que recomiendo): ajustar el lector, sin tocar M8.** Agregar a `leer_carga` un último intento que convierta ese literal en JSON con la biblioteca estándar, algo así (propuesta, **no aplicada**):

```python
def _literal_js_a_json(texto):
    """Convierte el literal de objeto de JavaScript que guarda Playwright en JSON (claves sin comillas, texto con comillas simples)."""
    def cadena(m):
        return json.dumps(m.group(1).replace("\\'", "'"), ensure_ascii=False)
    texto = re.sub(r"'((?:[^'\\\n]|\\.)*)'", cadena, texto)                    # 'texto' -> "texto" (también las claves como 'first-paint')
    texto = re.sub(r'(?m)^(\s*)([A-Za-z_$][\w$]*)(\s*):', r'\1"\2"\3:', texto)  # clave: -> "clave":
    return re.sub(r'\bundefined\b', 'null', texto)
```

  Se probaría en G3 con una muestra escrita **idéntica al formato real** (la que se ve en el archivo), más los casos con texto que lleve comillas. **Límites:** depende del formateador de la herramienta (que corta los arreglos de más de 100 elementos con `… more items`; M8 produce unos 12 a 25) y se rompería con un texto que mezcle comillas simples y dobles.
- **Propuesta B: cambiar M8 para que devuelva `JSON.stringify(...)`.** Mantendría el formato estable, pero **cambia el script de M8**, que pediste no tocar sin avisarte, y **no se sabe cómo guardaría la herramienta un texto** (podría quedar entre comillas simples y no ser JSON tampoco). Haría falta otro sondeo.
- **Decisión que necesito:** A o B. Si es A, la pasada 2B parte escribiendo la prueba y el ajuste.

### Problema 2 · La caché «tibia» no existe con Playwright MCP (apartados e y g)

- **Evidencia:** en una segunda navegación a la misma dirección, el CSS local pesa 9.878 B de red (el archivo completo más cabeceras) y todas las librerías externas vuelven a transferirse (p. ej. `select2.min.js`, 16.810 B; `summernote-lite.min.js`, 34.127 B). Tras cerrar el navegador pasa lo mismo.
- **Consecuencia:** con esta herramienta **no hay diferencia de bytes entre «fría» y «tibia»**, y la de tiempos es la de la red, no la de la caché. D4 (fría y tibia por separado), M6 (reconstrucción en frío por URL única), D6 (5 tibias más una de calentamiento y 3 frías) y las tablas A a C se apoyan en esa diferencia.
- **Opciones:** (A) medir igual y **declarar** que con esta herramienta no hay diferencia de caché (las tablas A y B pasan a ser una), y que el desarrollador mida a mano la caché real en «Nuevo pedido» con F12 (como D8); (B) cambiar de herramienta para el estado de caché (cambia D1 y las cifras dejarían de ser comparables con otras herramientas); (C) seguir con el plan escrito y declararlo como límite (la «tibia» sería otra serie con el mismo método, útil solo para ver el ruido). **Mi recomendación es A:** conserva D1 y es honesta con lo que mide la herramienta.

### Problema 3 · La API de rendimiento no ve todo lo que Playwright ve (apartado f)

- Faltan 3 fuentes (`fonts.gstatic.com`) y el 302 de Tailwind aparece como una sola entrada. Por eso **ni el conteo de peticiones ni el peso por host de M8 son completos** en esta versión de la aplicación (en la 08-09, con todo propio, no tendría este hueco, y la comparación debe usar la misma fuente en las dos mediciones).
- **Decisión que necesito:** que el conteo de la tabla C salga de `browser_network_requests` en cada carga (una llamada más por carga, **sin tamaños**; M9 ya dice que manda el listado de Playwright) o de la API. Los tamaños de lo que falte los pone la medición a mano (M13).

### Problema 4 · Hosts que no informan tamaño (apartado d)

| Host | Peticiones | ¿Informa tamaño? |
| :--- | :--------- | :--------------- |
| `fonts.googleapis.com` | 2 (`css2` y `icon`) | **Sí** |
| `cdn.jsdelivr.net` | 5 en «Nuevo pedido» | **Sí** |
| `cdn.tailwindcss.com` | 2 (302 y 200) | **No** (tres tamaños en 0) |
| `code.jquery.com` | 1 | **No** (tres tamaños en 0) |
| `fonts.gstatic.com` | 3 archivos `woff2` | **No aparece en la API** |

### Otros hallazgos

- **Archivos que escribe Playwright solo:** cada `browser_navigate` y cada clic dejan un `page-*.yml` (instantánea de accesibilidad con el texto de la pantalla) y un `console-*.log` en `.playwright-mcp/`. En esta pasada fueron unos 8 de cada uno. Con las ~180 llamadas de la medición serán cientos. No son capturas de imagen, pero el criterio de la iteración dice «`.playwright-mcp/` sin capturas de pantallas»; **borrarlos requiere consulta** (`AGENTS.md`, sección 6) y no lo hice. Tampoco hay forma de apagarlos sin tocar `.claude/`.
- **Dos hooks bloquearon mi primera versión de un `browser_evaluate` de apoyo** (no el de M8): uno porque el texto de la función contenía la dirección `http://127.0.0.1` sin el puerto, y otro porque usaba `location`. Los corregí en la función de apoyo; **M8 no usa ninguna de las dos cosas y pasó sin problema**. Hay que recordarlo si M8 se retoca.
- **Dos comandos de Bash rechazados:** uno que leía `.playwright-mcp/sondeo-R-1.json` con un script y otro que listaba esa carpeta. Resolví el primero con tu respuesta (lectura con `Read`, sin copiar nada). **El resumidor de la pasada 2B necesita leer esa carpeta**: hay que decidir si el agente puede correrlo o lo corres tú (fila nueva del registro).
- **Consola:** 0 errores y 2 avisos en toda la sesión: «cdn.tailwindcss.com should not be used in production» y «No se encontraron botones de acordeón (.btn-accordion)» (`index.js:750`). No apareció ningún aviso de política de contenido; **no se sabe si `CSP_OBSERVACION` está activa** (el `.env` no se lee).
- **Variabilidad del FCP:** «Nuevo pedido» dio 664, 508 y 440 ms en tres cargas seguidas (la primera en la sesión inicial; las otras en claro y oscuro). No es una medición, pero sugiere ruido alto: el criterio de M7 podría activarse a menudo.
- **`@playwright/mcp`:** la versión **no se verificó** (la iteración dice `0.0.86` según `pruebas.md`, 11.2). Edge: `HeadlessChrome/159.0.0.0` con `Edg/159.0.0.0`.

## Paso 7 · Método NO congelado

Se pedía congelar el método si el sondeo pasaba. **No pasó** (apartados c, e, f y g), y S7 manda detenerse y consultar: **no se improvisó otro método** y no se copió «el script exacto» como definitivo. El script de M8 que se usó en el sondeo es el de la iteración, sin cambios. La hoja de la sesión (M11) queda **parcial**:

| Dato | Valor |
| :--- | :---- |
| Fecha y hora | 2026-12-17, entre las 18:33 y las 18:42 (hora de Chile) |
| Commit de `main` | `877fd07` |
| `@playwright/mcp` · Edge | no verificado (`0.0.86` según `pruebas.md`) · `HeadlessChrome/159.0.0.0`, `Edg/159.0.0.0` |
| `navigator.connection` (tipo · rtt · bajada) | `4g` · 100 y 0 (cambió entre dos cargas) · 1,7 |
| Fecha base de la siembra | 2026-12-17 (= fecha del sondeo) |
| Volumen sembrado | 872 clientes · 55 productos · 54 pedidos · 5 críticos · 27 urgentes · 2 futuros · 20 terminados · 0 sin fecha (confirmados 5, 27 y 2 en pantalla) |
| Ítems y pagos del pedido de detalle | 4 y 2 (de la siembra; **la pantalla del detalle no se abrió**) |
| Cargas descartadas · topes de quietud | no aplica (no hubo medición) |
| Avisos | los dos de la consola descritos arriba |

## Pasos para que midas a mano (M13), sin tocar la tabla F

Mide **una sola vez**, con la caché desactivada, los tres hosts que no informan tamaño. Yo copio tu tabla a la F en la pasada 2B.

1. Levanta el servidor de pruebas con el comando de `AGENTS.md`: `DATABASE_URL= DB_NAME=manzagrafica_e2e python manage.py runserver 127.0.0.1:8001`.
2. En Edge, entra a `http://127.0.0.1:8001/accounts/login/?next=/pedidos/nuevo/` con el usuario de pruebas.
3. Abre las herramientas (**F12**) → pestaña **Red** (*Network*). Marca **Deshabilitar caché** (*Disable cache*). No filtres nada.
4. Recarga la pantalla con **Ctrl + R** y espera unos 3 segundos a que termine.
5. En la columna **Tamaño** (*Size*), Edge muestra dos valores por fila: arriba lo **transferido** y abajo lo **descomprimido** (si solo ves uno, clic derecho en el encabezado y activa «Tamaño» y «Contenido»/«Transferido»).
6. Anota, para **solo estas filas**: el **host**, la **ruta**, el **estado**, lo **transferido (KB)** y el **tamaño descomprimido (KB)**:
   - `cdn.tailwindcss.com`: **las dos** peticiones (la de `?plugins=forms,typography` con estado 302 y la de `/3.4.17?plugins=…` con 200).
   - `code.jquery.com`: `jquery-3.7.1.min.js`.
   - `fonts.gstatic.com`: **los tres** archivos `.woff2` (Bebas Neue, Inter y Material Icons Round).
7. Mira también, abajo de la pestaña, la línea resumen («N solicitudes, X kB transferidos, Y kB recursos») y anótala tal cual: sirve para contrastar el total de peticiones (Problema 3).
8. Entrégame esa tabla pegada en el chat (host, ruta, estado, transferido, descomprimido) **sin capturas ni datos de pantalla**. Apaga el servidor con **Ctrl + C**.

## Qué necesito que decidas

1. **Formato del archivo (Problema 1):** ¿A (ajustar el lector, recomendada) o B (cambiar M8)?
2. **Caché «tibia» (Problema 2):** ¿A (declarar que no hay diferencia y medir la caché real a mano), B o C?
3. **Fuente del conteo de peticiones (Problema 3):** `browser_network_requests` en cada carga o la API.
4. **Medición a mano (M13):** los pasos de arriba.
5. **Resumidor sobre `.playwright-mcp/`:** ¿puedo correrlo yo, o lo corres tú y pegas las tablas?
6. **Archivos `page-*.yml` y `console-*.log` de `.playwright-mcp/`:** ¿te sirven así, o los borras tú al terminar?

## Archivos tocados en esta pasada

- Creados por Playwright, fuera de Git: `.playwright-mcp/sondeo-R-1.json` y las instantáneas y registros de consola de la sesión.
- Modificados: esta bitácora, la iteración (estado y «Resultado de la ejecución») y `registro-pendientes.md` (sección 0, fila de la 08-01, cinco filas abiertas, «Estados anteriores» y «Diciembre 2026»).
- En la carpeta temporal del agente (fuera del repositorio): el script de solo lectura que cuenta zonas y fecha base. **Sin cambios** en código, pruebas, plantillas, estáticos, `settings.py`, migraciones, dependencias, `AGENTS.md`, `DESIGN.md` ni los README.

---

# Pasada 2B-0 (2026-12-17): corregir el método con lo que mostró el sondeo y adaptar el resumidor

- **Estado final de esta pasada:** **En ejecución.** Método ajustado y resumidor adaptado; **el paso 7 (congelar) espera la aprobación del desarrollador**. **No se midió nada ni se llenó ninguna tabla.**
- **Agente:** Claude Code (Sonnet 5.5).
- **Base de las lecturas:** `main`, commit `fd54462` (la pasada 2A), árbol limpio al empezar.

## Decisiones del desarrollador que se aplicaron (2026-12-17)

1. **Formato.** El desarrollador probó que `browser_evaluate` guarda un texto como el JSON de una cadena (doble codificación). **M8 devuelve `JSON.stringify(objeto)`: es el único cambio de M8.** El lector del resumidor ya decodificaba dos veces: **no se cambió**, y G3 agrega casos con el formato exacto (pasaron sin tocar el lector).
2. **Caché.** Playwright MCP no usa la caché [inferido, no verificado]. Se eliminó fría y tibia: **una sola serie por pantalla (R y V1 a V4) y modo, con 1 carga de calentamiento (n = 0, no cuenta) y 5 medidas, sin cerrar el navegador entre cargas**; sin reconstrucción por URL única; el peso y las peticiones salen de cada carga. Declarado en «Límites» (14): **la caché real la mide el desarrollador con F12**.
3. **Conteo de peticiones.** Sale de `browser_network_requests` (`static: true`), una vez por pantalla y modo; tiempos y tamaños, de M8.
4. **El resumidor lo corre el desarrollador** en su consola; el agente no lo ejecuta sobre `.playwright-mcp/` ni cambia el arnés. (Esta pasada no lo ejecutó sobre esa carpeta.)
5. **Los `page-*.yml` y `console-*.log` no se borran:** los borra el desarrollador al final.

## Lo que se comprobó en el navegador (parte c de la tarea)

Servidor 8001 con `manzagrafica_e2e`, ventana de 1280 × 800, ingreso por `?next=` (sin abrir el panel), fecha base de la siembra igual a hoy en Chile (2026-12-17) y zonas 5, 27 y 2. Servidor apagado y navegador cerrado al terminar.

| Prueba | Resultado |
| :----- | :-------- |
| **`browser_network_requests` acepta `filename`** y qué formato guarda | **Sí.** Guarda **texto plano**, una línea por petición: `N. [GET] URL => [estado] motivo` (por ejemplo `6. [GET] https://cdn.tailwindcss.com/?plugins=forms,typography => [302] `). 12 líneas en el acceso, igual a la cuenta de Playwright del sondeo. **Sirve para el resumidor**: se agregó un lector de ese formato (`leer_peticiones`) y no hizo falta el «archivo pequeño» que se propuso como alternativa |
| **M8 nuevo en el acceso**, guardado con `filename` | El archivo es el JSON de una cadena (empieza con `"{\"agente\":\"Mozilla…` y **termina con `…\"fin\":1083}]}"`**, comprobado con `Read`): **completo, sin cortes**, 7 recursos. `quietud` verdadera en 102,4 ms |
| **M8 nuevo en «Nuevo pedido»**, guardado con `filename` | Igual: termina en `…\"fin\":553.7}]}"`, completo, 12 recursos; `quietud` verdadera en 101 ms; documento de 117.170 B |
| **Observación sobre «listo»** | «Listo» supera a «carga» solo en 21 a 62 ms en estas pruebas (acceso: 1083 contra 1021,3; «Nuevo pedido»: 553,7 contra 532,8) porque el favicon llega después de `load`. **La definición de «listo» no cambió** |

Estas cifras son de comprobación del formato, no resultados. Los archivos de sondeo quedan en `.playwright-mcp/` con nombres que el resumidor ignora (`sonda-peticiones.txt`, `sonda-m8json-R.json`, `sonda-m8json-V4.json`; los dos de la prueba de formato del desarrollador, `sonda-formato.json` y `.txt`, y los del sondeo anterior no se tocaron).

## El resumidor, con las pruebas primero

- **G3 reescrita antes que el script:** 53 pruebas; con el script anterior, **40 fallaron (7 fallos y 33 errores)**. Las 13 que pasaron son las que no cambian, **entre ellas las dos del formato exacto de `JSON.stringify`**: el lector no necesitó tocarse.
- **Cambios del resumidor** (`scripts/diagnostico/resumir_medicion_navegador.py`):
  - Nombres: `m-<vista>-<modo>-<n>.json` (n = 0 es el calentamiento; sufijo `-rN` para la segunda tanda de una celda) y `p-<vista>-<modo>.txt` para la lista de peticiones. Los nombres con `tibia` o `fria` ya no son cargas.
  - **Tabla A:** una sola serie por pantalla y modo, con el acceso (R) incluido.
  - **Tabla B (nueva):** una fila por pantalla y modo, con el peso de **cada carga** (el documento y cada recurso suman, sin deduplicar), el conteo de la lista de Playwright **y el de la API al lado**, externas, hosts externos, y los recursos «sin tamaño» y «a mano».
  - **Tabla C:** reparto por host (peticiones de la lista; bytes de M8 más lo medido a mano).
  - **Lo medido a mano completa y agrega:** un recurso de otro dominio que la API vio con los tres tamaños en cero se completa con la tabla E; y lo que **la lista de Playwright ve y la API no registró** (las fuentes de `fonts.gstatic.com` y la segunda petición de Tailwind) se **agrega** si está en la tabla E. Lo que no está medido a mano cuenta como «sin tamaño» y no aporta bytes. Sin lista de Playwright, solo se completa lo que la API vio en cero.
  - **Avisos nuevos:** pantallas sin lista de peticiones (el conteo cae a la API) y listas ilegibles (solo el nombre).
  - Se eliminaron `reconstruir_frio`, las sesiones y las series fría y tibia.
- **Mutaciones:** mediana cambiada por promedio, lista de Playwright ignorada y no agregar lo medido a mano → **10 fallos y 3 errores**; restauradas sin rastro (`grep MUTACION` → 0).
- **Pruebas:** `python manage.py test pedidos` → `Ran 1173 tests in 1073.244s … OK (skipped=2)` (1.154 anteriores − 34 de la G3 vieja + 53 de la nueva). `makemigrations --check --dry-run` → `No changes detected`; `check` → sin problemas. `git status`: solo los 2 scripts/pruebas modificados y los 3 documentos.

## Decisiones tomadas por el agente (revisables)

- **La tabla E pasa a llevar el estado de cada petición** (302 y 200 de Tailwind). Para el resumidor basta con `host`, `ruta`, `transferido_kb` y `tamano_kb`.
- **Sin lista de Playwright, el conteo cae a la API y se avisa** (no se inventa). El conteo de la API se imprime siempre al lado.
- **Letras de las tablas:** A tiempos, B peso y peticiones, C reparto por host, D hoja de la sesión, E recursos a mano (antes A a F). Se actualizaron la iteración y el registro; **las bitácoras anteriores quedan con las letras de entonces** (no se editan).
- **Costo estimado de la medición:** unas 130 llamadas (10 celdas × (6 cargas × 2 llamadas + 1 lista)), contra las ~180 de antes.

## Pendientes y no verificado

- **Paso 7:** congelar el método cuando el desarrollador lo apruebe (script con `JSON.stringify`, secuencia de M6, hoja de la sesión).
- **M13:** el desarrollador mide a mano `cdn.tailwindcss.com` (302 y 200), `code.jquery.com` y `fonts.gstatic.com` (pasos en «Pasada 2A»); su tabla se pasa al resumidor con `--a-mano recursos.json`.
- **El resumidor sobre archivos reales no se probó:** solo con archivos que escribe la prueba, en el formato que se vio. **El desarrollador lo corre sobre `.playwright-mcp/` en su consola** y pega la salida. Si la salida real difiere, se ajusta con una prueba nueva.
- **No verificado:** que Playwright MCP desactive la caché (inferido); la versión de `@playwright/mcp`; si la lista de peticiones sigue siendo de 12 líneas en las demás pantallas; el criterio de ruido (solo FCP, LCP, carga y «listo») sigue siendo un supuesto del resumidor.
- **Archivos auxiliares:** las instantáneas y los registros de consola de esta pasada se suman a los anteriores; los borra el desarrollador al final.

## Archivos tocados en esta pasada

| Archivo | Cambio |
| :------ | :----- |
| `scripts/diagnostico/resumir_medicion_navegador.py` | Reescrito para una sola serie, peso por carga, conteo desde la lista de Playwright y tabla E |
| `pedidos/tests/test_script_resumir_medicion.py` | G3 reescrita (53 pruebas), con los casos del formato exacto de Playwright |
| `_planificacion/10_epicas/epica-08-frontend/iteracion-08-01-medicion-inicial-del-navegador.md` | «Ajustes tras el sondeo», M5 a M13, tablas A a E, pasos, G3, criterios, riesgos, D4, D6 y límites 14 a 16 |
| `_planificacion/99_bitacora/epica-08-frontend/bitacora-08-01-ejecucion.md` | Esta sección |
| `_planificacion/00_producto/registro-pendientes.md` | Sección 0, «Última actualización», filas abiertas y «Diciembre 2026» |

---

# Pasada 2B (2026-12-17): método congelado y recolección de las cargas

- **Estado de esta pasada:** **En ejecución.** Solo recolección: **no se corrió el resumidor, no se llenaron tablas y no se cerró la iteración.**
- **Agente:** Claude Code (Sonnet 5.5).
- **Aprobación del desarrollador (2026-12-17):** congelar el método tal como está, con el criterio de ruido vigente (FCP, LCP, carga y «listo»). **Congelar significa no corregir sobre la marcha:** si algo falla, se detiene y se consulta (S7); una rareza se anota como hallazgo, no se arregla.
- **Ya hecho por el desarrollador, no se repite aquí:** M13 (recursos medidos a mano) y la caché real (4 cargas con caché). Los dejó aparte; se copian a la bitácora en la pasada de cierre.

## Comprobaciones previas (todas pasaron)

| Comprobación | Resultado |
| :----------- | :-------- |
| `git status --short` | Vacío; `main` en `fce1dd2` |
| Puerto 8001 antes de empezar | `000` (apagado) |
| Docker y MySQL | Respondieron (la lectura de la base funcionó) |
| `playwright` conectado | Sí (`browser_tabs` respondió) |
| Fecha base de la siembra | 2026-12-17 = hoy en Chile (20:40 al empezar); el selector clasifica **5, 27 y 2** y hay 54 pedidos. **Si la recolección cruzara la medianoche de Chile, las zonas se correrían un día: habría que detenerse y volver a sembrar** |
| Archivos `m-*.json` o `p-*.txt` en `.playwright-mcp/` | Ninguno (se buscó con la herramienta de búsqueda, sin comandos sobre esa carpeta) |
| Pedido de detalle | Identificado por su resumen («Pedido sembrado de detalle»): terminado, 4 ítems y 2 pagos. **Su número no se anota** |

## Paso 7 · Método congelado

### Script de M8, exacto (el que se corre en cada carga)

Es el de la iteración con el único cambio ya aprobado (`return JSON.stringify({ … })`). No se modifica durante la recolección.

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

### Secuencia (M6 y M7)

1. Servidor 8001 con `DATABASE_URL= DB_NAME=manzagrafica_e2e`, ventana de 1280 × 800, **modo claro primero** y oscuro después (`browser_emulate_media`, confirmando `esquema` y `claseDark` en la primera carga de cada modo). **No se cierra el navegador entre cargas.**
2. **Pantallas, en este orden:** R (acceso, en una pestaña de contexto aislado y sin sesión), V1 (el pedido sembrado de detalle), V2 (`/pedidos/lista/`), V3 (`/pedidos/trabajo-semanal/`) y V4 (`/pedidos/nuevo/`). Entrada por `/accounts/login/?next=/pedidos/lista/`; **nunca se abre el panel**.
3. **Por cada pantalla y modo:** carga 0 (calentamiento, no cuenta) y cargas 1 a 5, cada una con un `browser_navigate` normal a la misma dirección y un `browser_evaluate` con M8 guardado en `.playwright-mcp/m-<vista>-<modo>-<n>.json`. **Una vez** por pantalla y modo, `browser_network_requests` (`static: true`) guardado en `.playwright-mcp/p-<vista>-<modo>.txt`.
4. **Descarte (M9), solo por:** error HTTP, red caída o tope de quietud, anotando el motivo; **nunca por salir lenta**.
5. Al terminar: servidor apagado (el puerto debe responder `000`) y navegador cerrado.

### Hoja de la sesión (tabla D), al congelar

| Dato | Valor |
| :--- | :---- |
| Fecha y hora | 2026-12-17, desde las 20:40 (hora de Chile) |
| Commit de `main` | `fce1dd2` |
| `@playwright/mcp` · Edge | `@playwright/mcp` no verificado (`0.0.86` según `pruebas.md`) · Edge `HeadlessChrome/159.0.0.0` con `Edg/159.0.0.0` (visto en el sondeo; se confirma en la primera carga) |
| `navigator.connection` (tipo · rtt · bajada) | se anota con la primera carga (cambió entre cargas en el sondeo: rtt 100, 50 y 0; bajada 1,7 y 1,55) |
| Fecha base de la siembra (= fecha de la medición) | 2026-12-17 |
| Volumen sembrado (clientes · productos · pedidos totales · críticos · urgentes · futuros · terminados · sin fecha) | 872 · 55 · 54 · 5 · 27 · 2 · 20 · 0 |
| Ítems y pagos del pedido de detalle | 4 y 2 |
| Cargas descartadas · cargas con tope de quietud | se anotan abajo, al terminar |
| Criterio de ruido (M7) | `(máx − mín) / mediana > 0,5` en FCP, LCP, carga y «listo» |

## Recolección (terminada)

**Resultado:** 10 celdas (5 pantallas × 2 modos), cada una con la carga 0 (calentamiento) y las cargas 1 a 5, y una lista de peticiones: **60 archivos `m-*.json` y 10 archivos `p-*.txt` en `.playwright-mcp/`**, todos con los nombres de la secuencia congelada. La recolección duró unos 12 minutos (de las 20:41 a las 20:52, hora de Chile), **antes de la medianoche**: las zonas de Trabajo Semanal no se corrieron. **No se corrió el resumidor y no se calculó ninguna cifra.**

### Archivos por pantalla y modo

| Pantalla | Modo | Cargas guardadas | Lista de peticiones |
| :------- | :--- | :--------------- | :------------------ |
| R Acceso | claro | `m-R-claro-0.json` a `m-R-claro-5.json` | `p-R-claro.txt` |
| V1 Detalle de pedido | claro | `m-V1-claro-0.json` a `m-V1-claro-5.json` | `p-V1-claro.txt` |
| V2 Listado de pedidos | claro | `m-V2-claro-0.json` a `m-V2-claro-5.json` | `p-V2-claro.txt` |
| V3 Trabajo Semanal | claro | `m-V3-claro-0.json` a `m-V3-claro-5.json` | `p-V3-claro.txt` |
| V4 Nuevo pedido | claro | `m-V4-claro-0.json` a `m-V4-claro-5.json` | `p-V4-claro.txt` |
| R Acceso | oscuro | `m-R-oscuro-0.json` a `m-R-oscuro-5.json` | `p-R-oscuro.txt` |
| V1 Detalle de pedido | oscuro | `m-V1-oscuro-0.json` a `m-V1-oscuro-5.json` | `p-V1-oscuro.txt` |
| V2 Listado de pedidos | oscuro | `m-V2-oscuro-0.json` a `m-V2-oscuro-5.json` | `p-V2-oscuro.txt` |
| V3 Trabajo Semanal | oscuro | `m-V3-oscuro-0.json` a `m-V3-oscuro-5.json` | `p-V3-oscuro.txt` |
| V4 Nuevo pedido | oscuro | `m-V4-oscuro-0.json` a `m-V4-oscuro-5.json` | `p-V4-oscuro.txt` |

(La confirmación de que existen los 70 archivos se hizo con la herramienta de búsqueda, sin comandos sobre `.playwright-mcp/`.)

### Cómo se hizo (lo que difiere de lo escrito, nada del método)

- Orden: **modo claro primero** (R, ingreso, V1, V2, V3, V4) y **modo oscuro después** (R, V1, V2, V3, V4), con `browser_resize` a 1280 × 800 y `browser_emulate_media` al empezar cada modo; ventana y modo se reaplicaron en cada pestaña nueva. El navegador no se cerró entre cargas.
- **R se midió en una pestaña de contexto aislado y sin sesión**, una distinta para cada modo (`acceso` y `acceso-oscuro`), que se cerró al terminar; las demás pantallas, en la pestaña principal, con la sesión iniciada por `?next=/pedidos/lista/` (nunca se abrió el panel). Como cada pestaña aislada es un contexto nuevo, **la carga 0 de R sigue siendo la que absorbe el arranque**, y R es la única pantalla medida en ese tipo de contexto: se dice por si el desarrollador lo quiere tener presente al leer R contra las demás.
- V1 es el pedido sembrado de detalle (identificado por su resumen, **sin anotar su número**).
- Cada carga: un `browser_navigate` normal a la misma dirección y un `browser_evaluate` con el M8 congelado, **sin cambios**, guardado con `filename`. La lista de peticiones, una vez por pantalla y modo, **justo después de la carga 5**.

### Confirmaciones del modo (primera carga de cada modo)

| Modo | Pantalla leída | `esquema` | `claseDark` | `quietud` | Estado del documento |
| :--- | :------------- | :-------- | :---------- | :-------- | :------------------- |
| claro | R, carga 0 | claro | falso | verdadera | 200 |
| oscuro | R, carga 0 | oscuro | verdadero | verdadera | 200 |

### Cargas descartadas (M9) y topes de quietud

- **Cargas descartadas: ninguna.** No hubo error HTTP (las diez listas de peticiones traen solo respuestas 200, más la redirección 302 de Tailwind, que es la esperada), ni red caída (ninguna navegación falló y todas las pantallas cargaron con su título), ni errores de consola (**0 errores** en cada carga). **Nada se repitió.**
- **Topes de quietud: ninguno observado, con un límite que hay que decir.** El resultado de `browser_evaluate` con `filename` no vuelve a la conversación, así que **no se leyó cada archivo**. Se leyeron, como muestra y sin copiar cifras, cuatro cargas: `m-R-claro-0`, `m-V4-claro-5`, `m-R-oscuro-0` y `m-V4-oscuro-5` (las dos últimas son la pantalla más pesada de cada modo); las cuatro tienen `quietud` verdadera y estado 200. **El resto lo verifica el resumidor** (marca los topes y las cargas descartadas): si marca alguna, esa celda se repite como tanda 2 (`-r2`).
- Se leyeron además las diez listas de peticiones, solo para comprobar los estados (ver arriba).

### Avisos de la consola

- **Acceso:** 2 avisos en cada carga; **demás pantallas:** 1 aviso; **0 errores en todas** (los conteos que informa `browser_navigate`). Son los mismos conteos del sondeo, donde los avisos eran el de «cdn.tailwindcss.com should not be used in production» y el de `index.js` por los botones de acordeón que no encuentra; **en esta pasada no se releyó el texto de los avisos**. Ningún error, y por lo tanto ningún aviso de política de contenido como error.

### Hallazgos (anotados, no corregidos)

1. **La fuente Inter del acceso en modo claro viene de otra dirección.** En `p-R-claro.txt` la tercera fuente de `fonts.gstatic.com` es `/l/font?kit=…` y en las otras nueve listas (incluida `p-R-oscuro.txt`) es `/s/inter/v21/UcC73…woff2`, la misma que vio el sondeo. Es probable que Google Fonts sirva otro archivo según el contexto (esa carga fue en la primera pestaña aislada) [inferido, no verificado]. **Consecuencia para el resumidor:** si el desarrollador midió a mano la ruta `/s/inter/v21/…`, esa petición de R-claro **no calza** con la tabla E (la llave es host y ruta) y quedará contada como «sin tamaño» sin completar. Conviene decidirlo al correr el resumidor (por ejemplo, agregar a mano la ruta `/l/font` con los mismos valores o anotarlo como límite de esa celda).
2. **Los archivos de la lista numeran las peticiones de toda la sesión** (la lista del acceso en claro empieza en 73 y la última de oscuro en 830): cada archivo cubre solo la última navegación; el resumidor cuenta las líneas y no usa el número.
3. **`navigator.connection` cambia entre cargas** (visto: `rtt` de 100 y de 50; `bajada` de 1,6). Es informativo; el resumidor no lo usa.
4. **Cientos de archivos auxiliares:** cada navegación dejó un `page-*.yml` y un `console-*.log` en `.playwright-mcp/` (unos 75 de cada uno en esta pasada, además de los de las pasadas anteriores); **los borra el desarrollador al final** (decisión del 2026-12-17).
5. **Dos hosts sin tamaño siguen igual que en el sondeo:** `cdn.tailwindcss.com` y `code.jquery.com` entregan los tres tamaños en cero en las cargas leídas; `fonts.gstatic.com` no aparece en la API (aparece en las listas). Es lo que la tabla E (medida a mano) viene a completar.

### Hoja de la sesión (tabla D) completada con lo visto

| Dato | Valor |
| :--- | :---- |
| Fecha y hora | 2026-12-17, de las 20:41 a las 20:52 (hora de Chile) |
| Commit de `main` | `fce1dd2` |
| `@playwright/mcp` · Edge | `@playwright/mcp` no verificado (`0.0.86` según `pruebas.md`) · `HeadlessChrome/159.0.0.0` con `Edg/159.0.0.0` (visto en las cargas leídas) |
| `navigator.connection` (tipo · rtt · bajada) | `4g` · 100 y 50 (cambió entre cargas) · 1,6 |
| Fecha base de la siembra (= fecha de la medición) | 2026-12-17 |
| Volumen sembrado | 872 · 55 · 54 · 5 · 27 · 2 · 20 · 0 |
| Ítems y pagos del pedido de detalle | 4 y 2 |
| Cargas descartadas · cargas con tope de quietud | 0 · 0 observadas (el resumidor lo confirma sobre las 60 cargas) |
| `CSP_OBSERVACION` | no se sabe (el `.env` no se lee); no apareció ningún aviso de política de contenido |

### Cierre de la recolección

- **Servidor 8001 apagado** (el puerto responde `000`) y **navegador cerrado**. `git status`: solo cambian los documentos de esta pasada; `.playwright-mcp/` no entra a Git.
- **Pendiente para la pasada de cierre:** el desarrollador corre el resumidor sobre `.playwright-mcp/` (con `--a-mano recursos.json`), pega las tablas A a C y la fila por carga, y entrega M13 y la caché real; el agente los copia a la bitácora, llena las tablas, da el veredicto de las hipótesis H1 a H6, escribe las notas de AUD-04-005, AUD-01-010 y AUD-03-005 y cierra la iteración (pasos 14 a 18). **Los `page-*.yml` y `console-*.log` los borra el desarrollador.**

---

# Pasada 2C (2026-12-17): tanda 2 de las tres celdas con ruido (M7, paso 10)

- **Estado de esta pasada:** **En ejecución.** Solo recolección: **no se corrió el resumidor, no se llenaron tablas y no se cerró la iteración.**
- **Agente:** Claude Code (Sonnet 5.5).
- **Pedido del desarrollador (2026-12-17):** el resumidor marcó ruido en tres celdas (FCP, LCP, carga o «listo» con `(máx − mín) / mediana > 0,5`, M7); se repiten **una sola vez** y **solo esas**: **V4 claro, V3 oscuro y V4 oscuro**. No se repitió ninguna otra celda.
- **Método congelado (S7):** el M8 exacto de la pasada 2B (sin cambios) y la secuencia de M6. Las cargas lentas no se descartan: solo por M9. Las dos tandas se informan aparte y **no se promedian** (M7).

## Comprobaciones previas (todas pasaron)

| Comprobación | Resultado |
| :----------- | :-------- |
| `git status --short` | Vacío; `main` en `e85a2fe` (la pasada 2B ya estaba confirmada) |
| Puerto 8001 antes de empezar | `000` |
| Docker y MySQL | Respondieron (la lectura de la base funcionó) |
| `playwright` conectado | Sí (`browser_tabs` respondió) |
| Hora de Chile y fecha base | Con la zona del proyecto en Django: **2026-12-17, 21:51** al empezar y **21:55** al terminar: es el mismo día de la siembra, así que **las zonas no se corrieron** |
| Zonas de Trabajo Semanal | **5 críticos, 27 urgentes y 2 futuros** (selector real), 54 pedidos |
| Archivos con sufijo `-r2` previos | Ninguno (búsqueda con la herramienta, sin comandos sobre `.playwright-mcp/`) |

## Recolección

Servidor 8001 con `DATABASE_URL= DB_NAME=manzagrafica_e2e`; ventana de 1280 × 800; ingreso por `/accounts/login/?next=/pedidos/lista/` (nunca el panel). **Modo claro primero** (V4) y **oscuro después** (V3 y V4), con `browser_resize` y `browser_emulate_media` al empezar cada modo. No se cerró el navegador entre cargas. Por celda: carga 0 (calentamiento) y cargas 1 a 5, cada una con un `browser_navigate` normal y M8 guardado con `filename`; y **una** lista de peticiones justo después de la carga 5. **No hizo falta pestaña aislada** (R no se repite).

| Celda | Cargas guardadas (tanda 2) | Lista de peticiones |
| :---- | :------------------------- | :------------------ |
| V4 Nuevo pedido · claro | `m-V4-claro-0-r2.json` a `m-V4-claro-5-r2.json` | `p-V4-claro-r2.txt` |
| V3 Trabajo Semanal · oscuro | `m-V3-oscuro-0-r2.json` a `m-V3-oscuro-5-r2.json` | `p-V3-oscuro-r2.txt` |
| V4 Nuevo pedido · oscuro | `m-V4-oscuro-0-r2.json` a `m-V4-oscuro-5-r2.json` | `p-V4-oscuro-r2.txt` |

**Total: 18 archivos `m-*-r2.json` y 3 `p-*-r2.txt`**, comprobados con la herramienta de búsqueda (los de la tanda 1 siguen intactos).

### Confirmaciones del modo (primera carga de cada modo)

| Modo | Carga leída | `esquema` | `claseDark` | `quietud` | Estado del documento |
| :--- | :---------- | :-------- | :---------- | :-------- | :------------------- |
| claro | `m-V4-claro-0-r2` | claro | falso | verdadera | 200 |
| oscuro | `m-V3-oscuro-0-r2` | oscuro | verdadero | verdadera | 200 |

### Cargas descartadas (M9) y topes de quietud

- **Cargas descartadas: ninguna; nada se repitió.** Sin error HTTP (las tres listas traen solo respuestas 200, más la redirección 302 de Tailwind), sin red caída (ninguna navegación falló y las pantallas cargaron con su título) y **0 errores de consola** en cada carga.
- **Topes de quietud: ninguno observado, con el mismo límite de la pasada 2B:** el resultado de `browser_evaluate` con `filename` no vuelve a la conversación, así que **no se leyó cada archivo**. Se leyeron, como muestra y sin copiar cifras, cinco cargas: `m-V4-claro-0-r2`, `m-V3-oscuro-0-r2` y la carga 5 de las tres celdas (`m-V4-claro-5-r2`, `m-V3-oscuro-5-r2` y `m-V4-oscuro-5-r2`); **las cinco tienen `quietud` verdadera y estado 200**. El resto lo confirma el resumidor.
- **No se descartó ninguna carga por salir lenta** (regla de M9).

### Avisos de la consola

- **1 aviso por carga y 0 errores** en las tres celdas (el conteo que informa `browser_navigate`; los mismos del sondeo; no se releyó el texto).

### Hallazgos (anotados, no corregidos)

1. **Las tres listas de peticiones usan la misma fuente Inter que casi todas las de la tanda 1** (`/s/inter/v21/…`), igual que las otras nueve; la rareza de `p-R-claro.txt` (`/l/font?kit=…`) no se repitió y como R no entra en esta tanda, no se pudo volver a mirar.
2. **El `navigator.connection` vuelve a variar** (visto `rtt` 100 y 50; `bajada` de 1,45): informativo.
3. **Los archivos auxiliares siguen acumulándose** (unos 18 `page-*.yml` y otros tantos `console-*.log` más); los borra el desarrollador al final.
4. **La carga 0 de V3 en oscuro mostró un CLS mayor que el de otras pantallas** en las cargas leídas (V3: 0,236 en la 0 y 0,177 en la 5; en las demás, alrededor de 0,03 a 0,06). Es solo una observación sobre dos archivos leídos como muestra [no concluyente]; el resumidor da la mediana de CLS de las celdas.

### Hoja de la sesión (tabla D): complemento de esta tanda

| Dato | Valor |
| :--- | :---- |
| Fecha y hora | 2026-12-17, de las 21:51 a las 21:55 (hora de Chile) |
| Commit de `main` | `e85a2fe` (la 2B estaba confirmada; el método no cambió entre `fce1dd2` y `e85a2fe`: solo documentos) |
| `@playwright/mcp` · Edge | igual que en la 2B (`@playwright/mcp` no verificado; `HeadlessChrome/159.0.0.0` con `Edg/159.0.0.0`) |
| `navigator.connection` (tipo · rtt · bajada) | `4g` · 100 y 50 · 1,45 (en las cargas leídas) |
| Fecha base de la siembra (= fecha de la medición) | 2026-12-17; zonas 5, 27 y 2 verificadas antes y después |
| Cargas descartadas · topes de quietud | 0 · 0 observadas (el resumidor lo confirma sobre las 18) |

### Cierre de la tanda 2

- **Servidor 8001 apagado** (el puerto responde `000`) y **navegador cerrado**. `git status`: sin cambios hasta esta bitácora; `.playwright-mcp/` no entra a Git.
- **Pendiente:** el desarrollador corre el resumidor sobre `.playwright-mcp/` (leerá las dos tandas por celda, `tanda 1` y `tanda 2`, sin promediarlas, y pegará las tablas); luego la pasada de cierre (M13, caché real, tablas A a E, hipótesis H1 a H6, notas de auditoría y pasos 14 a 18). **Los `page-*.yml` y `console-*.log` los borra el desarrollador.**

---

# Pasada 2D (2026-12-17): serie con equipo quieto (sufijo `-r3`)

- **Estado de esta pasada:** **En ejecución.** Solo recolección: **no se corrió el resumidor, no se llenaron tablas y no se cerró la iteración. El cierre pasa a ser la pasada 2E.**
- **Agente:** Claude Code (Sonnet 5.5).
- **Hora de Chile (UTC−3):** **inicio 22:32** y **término 22:41** del 2026-12-17.
- **Pedido del desarrollador (2026-12-17):** repetir las 10 celdas (R y V1 a V4, en claro y en oscuro) con el equipo quieto. Motivo [dicho]: el desarrollador usó el equipo en las pasadas 2B y 2C, y M9 lo trata como motivo de descarte. **Esas series no se borran:** quedan como **«serie con uso del equipo»** (archivos sin sufijo y `-r2`). La nueva es la **«serie con equipo quieto»** (sufijo `-r3`). No es una tanda M7 ni cambia el método (S7).
- **Declaración [dicho]:** el desarrollador no toca el equipo hasta el reporte final del agente. El agente no puede comprobarlo desde dentro de la sesión; se anota como declaración, no como observación.
- **Método congelado (S7):** el M8 exacto de la pasada 2B (el texto de arriba, sin cambios) y la secuencia de M6.

## Comprobaciones previas (todas pasaron)

| Comprobación | Resultado |
| :----------- | :-------- |
| `git status --short` | Vacío; `main` en `6f53413` (la pasada 2C ya estaba confirmada) |
| Puerto 8001 antes de empezar | `000` |
| Docker y MySQL | Respondieron (la lectura de la base funcionó) |
| `playwright` conectado | Sí (`browser_tabs` respondió) |
| Hora de Chile y fecha base | 22:32 del 2026-12-17: **el mismo día de la siembra** y antes de las 23:30; termina a las 22:41 |
| Siembra | **5 críticos, 27 urgentes y 2 futuros** (selector real); 872 clientes, 55 productos y 54 pedidos |
| Archivos `-r3` previos | Ninguno (búsqueda con la herramienta, sin comandos sobre `.playwright-mcp/`) |
| Pedido de detalle | Identificado por su resumen («Pedido sembrado de detalle»): uno solo, terminado. **Su número no se anota** |

## Recolección

Servidor 8001 con `DATABASE_URL= DB_NAME=manzagrafica_e2e`; ventana de 1280 × 800; ingreso por `/accounts/login/?next=/pedidos/lista/` (nunca el panel). **Modo claro primero** (R, ingreso, V1, V2, V3 y V4) y **oscuro después** (R, V1, V2, V3 y V4), con `browser_resize` y `browser_emulate_media` al empezar cada modo y en cada pestaña nueva. No se cerró el navegador entre cargas. R se midió en una pestaña de contexto aislado y sin sesión, una por modo (`acceso` y `acceso-oscuro`), como en la 2B. Por celda: carga 0 (calentamiento) y cargas 1 a 5, cada una con un `browser_navigate` normal y M8 guardado con `filename`; y **una** lista de peticiones justo después de la carga 5.

| Pantalla | Modo | Cargas guardadas | Lista de peticiones |
| :------- | :--- | :--------------- | :------------------ |
| R Acceso | claro | `m-R-claro-0-r3.json` a `m-R-claro-5-r3.json` | `p-R-claro-r3.txt` |
| V1 Detalle de pedido | claro | `m-V1-claro-0-r3.json` a `m-V1-claro-5-r3.json` | `p-V1-claro-r3.txt` |
| V2 Listado de pedidos | claro | `m-V2-claro-0-r3.json` a `m-V2-claro-5-r3.json` | `p-V2-claro-r3.txt` |
| V3 Trabajo Semanal | claro | `m-V3-claro-0-r3.json` a `m-V3-claro-5-r3.json` | `p-V3-claro-r3.txt` |
| V4 Nuevo pedido | claro | `m-V4-claro-0-r3.json` a `m-V4-claro-5-r3.json` | `p-V4-claro-r3.txt` |
| R Acceso | oscuro | `m-R-oscuro-0-r3.json` a `m-R-oscuro-5-r3.json` | `p-R-oscuro-r3.txt` |
| V1 Detalle de pedido | oscuro | `m-V1-oscuro-0-r3.json` a `m-V1-oscuro-5-r3.json` | `p-V1-oscuro-r3.txt` |
| V2 Listado de pedidos | oscuro | `m-V2-oscuro-0-r3.json` a `m-V2-oscuro-5-r3.json` | `p-V2-oscuro-r3.txt` |
| V3 Trabajo Semanal | oscuro | `m-V3-oscuro-0-r3.json` a `m-V3-oscuro-5-r3.json` | `p-V3-oscuro-r3.txt` |
| V4 Nuevo pedido | oscuro | `m-V4-oscuro-0-r3.json` a `m-V4-oscuro-5-r3.json` | `p-V4-oscuro-r3.txt` |

**Total: 60 archivos `m-*-r3.json` y 10 `p-*-r3.txt`**, comprobados con la herramienta de búsqueda (las series sin sufijo y `-r2` siguen intactas).

### Confirmaciones del modo (primera carga de cada modo)

| Modo | Carga leída | `esquema` | `claseDark` | `quietud` | Estado del documento |
| :--- | :---------- | :-------- | :---------- | :-------- | :------------------- |
| claro | `m-R-claro-0-r3` | claro | falso | verdadera | 200 |
| oscuro | `m-R-oscuro-0-r3` | oscuro | verdadero | verdadera | 200 |

### Cargas descartadas (M9) y topes de quietud

- **Cargas descartadas: ninguna; nada se repitió.** No hubo error HTTP, ni red caída (ninguna navegación falló y todas las pantallas cargaron con su título), ni errores de consola (**0 errores** en cada carga).
- **Topes de quietud: ninguno, y esta vez sobre las 60 cargas.** Con la herramienta de búsqueda (solo lectura, sin cifras copiadas) se contaron en los 60 archivos `m-*-r3.json`: `quietud` verdadera **60 de 60** y ninguna falsa; estado de la navegación 200 **60 de 60**; `esquema` y `claseDark` coherentes con el modo en las 30 cargas claras y en las 30 oscuras. En las 10 listas `p-*-r3.txt` **no hay ningún estado distinto de 200 y 302** (la redirección de Tailwind) ni fallos de red.
- **No se descartó ninguna carga por salir lenta** (regla de M9).

### Avisos de la consola

- **2 avisos por carga en el acceso y 1 en las demás pantallas; 0 errores en todas** (los conteos que informa `browser_navigate`). Son los mismos conteos de las pasadas anteriores; no se releyó el texto.

### Lo que difiere de lo escrito (anotado, no corregido)

1. **El servidor se levantó con `--noreload`.** El pedido era el comando de `AGENTS.md` tal cual (`DATABASE_URL= DB_NAME=manzagrafica_e2e python manage.py runserver 127.0.0.1:8001`); agregué `--noreload` por mi cuenta, para que no quedara vivo el proceso hijo del recargador al detenerlo, y **no lo consulté**. No cambia lo que sirve el servidor, pero es una diferencia con las series 2B y 2C (que no lo traían) y, si el desarrollador la considera relevante, hay que decirlo al leer las tres. Al terminar, el puerto responde `000`.
2. **Una lectura previa con un script de solo lectura** en la carpeta temporal de la sesión (fuera del repositorio; se niega a mirar otra base que no sea `manzagrafica_e2e`): dio las zonas, los recuentos y el identificador del pedido de detalle. No escribió nada.
3. **Cada pestaña aislada nueva hace una navegación de apertura** que no se guarda; después se mide la carga 0 como siempre. Es igual que en la 2B.

### Hallazgos (anotados, no corregidos)

1. **La rareza de la fuente Inter de `p-R-claro.txt` (2B) no se repitió:** las 10 listas `-r3` traen `/s/inter/v21/…` y ninguna `/l/font?kit=…`.
2. **Nombre de la serie en el resumidor:** el lector acepta el sufijo `-rN` como número de tanda (`-r3` = tanda 3), así que **leerá las tres series por celda** (sin sufijo = tanda 1, `-r2` = tanda 2, `-r3` = tanda 3) y las informará aparte, sin promediar. **No se corrió**; no se sabe cómo quedará la salida con tres tandas en V4 claro, V3 oscuro y V4 oscuro, ni si el resumidor distingue la «serie con equipo quieto» de la «serie con uso del equipo» (hoy solo las numera).
3. **Archivos auxiliares:** cada navegación dejó otro `page-*.yml` y su `console-*.log` en `.playwright-mcp/` (unos 70 de cada uno en esta pasada); los borra el desarrollador al final.

### Hoja de la sesión (tabla D): complemento de esta serie

| Dato | Valor |
| :--- | :---- |
| Fecha y hora | 2026-12-17, de las 22:32 a las 22:41 (hora de Chile) |
| Commit de `main` | `6f53413` (el método no cambió desde `fce1dd2`: solo documentos y recolecciones) |
| `@playwright/mcp` · Edge | igual que en la 2B (`@playwright/mcp` no verificado; `HeadlessChrome/159.0.0.0` con `Edg/159.0.0.0`, visto en las cargas leídas) |
| Equipo | quieto por declaración del desarrollador [dicho]; el agente no lo puede comprobar |
| Servidor | `runserver 127.0.0.1:8001 --noreload` (diferencia 1) |
| Fecha base de la siembra (= fecha de la medición) | 2026-12-17; zonas 5, 27 y 2 verificadas antes de medir |
| Cargas descartadas · topes de quietud | 0 · 0 (verificado sobre las 60 con la herramienta de búsqueda) |

### Cierre de la pasada 2D

- **Servidor 8001 apagado** (el puerto responde `000`) y **navegador cerrado**. `git status`: sin cambios hasta estos documentos; `.playwright-mcp/` no entra a Git.
- **Pendiente (pasada 2E, el cierre):** el desarrollador corre el resumidor sobre `.playwright-mcp/` (con `--a-mano recursos.json`) y decide qué serie vale como medición oficial (sin sufijo y `-r2`, «con uso del equipo»; `-r3`, «con equipo quieto»); luego M13, la caché real, las tablas A a E, las hipótesis H1 a H6, las notas de AUD-04-005, AUD-01-010 y AUD-03-005 y los pasos 14 a 18. **Los `page-*.yml` y `console-*.log` los borra el desarrollador.**
