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

---

# Pasada 2E (2026-12-18): cierre documental

- **Estado de esta pasada:** ~~**En revisión.**~~ **Terminada el 2026-12-18 (ver la pasada 2F, por instrucción expresa del desarrollador).** Cierre documental: **no se midió nada, no se levantó ningún servidor, no se corrió el resumidor y no se tocó código, pruebas, plantillas, estáticos, `settings.py`, migraciones ni dependencias.**
- **Agente:** Claude Code (Sonnet 5.5).
- **Fecha:** 2026-12-18. Las tres series se midieron el 2026-12-17 (pasadas 2B, 2C y 2D).
- **Entradas [dicho, 2026-12-18]:** el desarrollador corrió el resumidor y entregó `.playwright-mcp/resumen-2D.txt` (138 cargas, 23 listas de peticiones, tres tandas); midió a mano con F12 la tabla E (`recursos-a-mano.json`) y la caché real; y decidió cómo declarar las series (sección «Decisión»). De `.playwright-mcp/` solo se leyeron esos dos archivos, con la herramienta de lectura: no se listó, abrió ni borró nada más.
- **Base de las lecturas:** `main`, commit `aafdcda` (las pasadas 2A a 2D ya estaban confirmadas), árbol limpio al empezar.

## Cómo se rotulan las series

El resumidor numera las tandas por el sufijo del archivo (sin sufijo = tanda 1, `-r2` = tanda 2, `-r3` = tanda 3) y no sabe en qué condiciones se midió cada una. Los rótulos son de esta bitácora:

| Tanda | Pasada | Archivos | Rótulo | Condición [dicho] |
| :---- | :----- | :------- | :----- | :---------------- |
| 1 | 2B | sin sufijo; las 10 celdas | **serie con uso del equipo** | El desarrollador usó el equipo mientras se medía. M9 lo trata como motivo de descarte; se informa igual. Qué tenía abierto en la 2B: **no informado** |
| 2 | 2C | `-r2`; solo V4 claro, V3 oscuro y V4 oscuro (repetición por ruido, M7) | **serie con uso del equipo** | Igual que la tanda 1: usó el equipo |
| 3 | 2D | `-r3`; las 10 celdas | **serie con equipo quieto** | Cerró todo salvo Docker con MySQL y PyCharm y no tocó el equipo. El servidor se levantó con `--noreload` (la 2B y la 2C no lo traían). La quietud es declaración del desarrollador: el agente no la puede comprobar desde dentro de la sesión |

Ninguna carga se descartó (0 descartadas, 0 con tope de quietud, 0 archivos ilegibles y 0 pantallas sin lista de peticiones, según el resumidor). Las tres tandas se informan completas y con su rótulo.

## Decisión del desarrollador: cerrar y declarar las dos series [dicho, 2026-12-18]

- **Se cierra la iteración con las dos series declaradas.** No se elige una como oficial y **no se promedian**: son dos regímenes de la misma máquina (con uso del equipo y con el equipo quieto).
- **Son firmes:** los pesos, el número de peticiones y los hosts. Son idénticos en las tres tandas, con una sola excepción [verificado en las tablas B y C]: R claro, tanda 1, transfiere 472,6 KB frente a 473,3 KB de las otras tandas (−0,7 KB), porque Google Fonts le sirvió la fuente `/l/font` (47,7 KB) en lugar de la de Inter (48,4 KB). Las medianas de peso no cambian por las seis cargas con ~2 KB más descomprimido (hallazgo 2).
- **Son indicativos:** todos los tiempos (TTFB, FCP, LCP, DCL, carga, listo y `T_tailwind`). Sirven para comparar celdas dentro de una misma serie; entre series cambian con el estado de la máquina.
- Con esto queda **resuelta** la decisión «qué serie vale como medición oficial», que la pasada 2D dejó pendiente.

## Qué resultó: la serie con equipo quieto salió más lenta, no más rápida [derivado; verificado contra la tabla A]

Razón = mediana de la tanda 3 ÷ mediana de la tanda 1, por celda (10 celdas, a dos decimales). La calculé a mano con las cifras de la tabla A copiada más abajo: un intento de recalcularla con un script que leía `resumen-2D.txt` fue denegado y no lo repetí.

| Celda | FCP | Carga | TTFB | T_tailwind |
| :---- | --: | ----: | ---: | ---------: |
| R Acceso · claro | 1,82 | 1,75 | 0,89 | 1,11 |
| R Acceso · oscuro | 1,59 | 1,59 | 0,88 | 1,14 |
| V1 Detalle de pedido · claro | 1,46 | 1,47 | 0,99 | 0,96 |
| V1 Detalle de pedido · oscuro | 1,84 | 1,88 | 1,14 | 1,15 |
| V2 Listado de pedidos · claro | 1,76 | 1,76 | 1,18 | 1,12 |
| V2 Listado de pedidos · oscuro | 1,84 | 2,06 | 1,16 | 1,19 |
| V3 Trabajo Semanal · claro | 1,53 | 1,74 | 1,48 | 1,13 |
| V3 Trabajo Semanal · oscuro | 1,92 | 2,28 | 1,12 | 1,09 |
| V4 Nuevo pedido · claro | 1,50 | 1,94 | 1,13 | 1,06 |
| V4 Nuevo pedido · oscuro | 1,49 | 1,95 | 1,13 | 1,28 |
| **Mediana de las 10 razones** | **1,67** | **1,82** | **1,13** | **1,13** |
| Mínimo a máximo | 1,46 a 1,92 | 1,47 a 2,28 | 0,88 a 1,48 | 0,96 a 1,28 |

- **La tanda 3 es más lenta en FCP y en carga en las 10 celdas** (ninguna razón bajo 1,46). El TTFB casi no cambia (1,13 de mediana) y `T_tailwind` sube poco (1,13): lo que más crece es lo que pasa **después** de la descarga, no el servidor ni la red hacia el CDN [derivado]. Entre el fin de la descarga de Tailwind y el primer pintado pasan 153 a 289 ms en las tandas 1 y 2 y 336 a 495 ms en la 3 (H4).
- **Sin ruido M7 en la tanda 3:** ninguna celda `-r3` aparece en la lista de ruido; el ruido estuvo en las tandas 1 y 2 (lista abajo).
- **Causa no determinada.** Posible ahorro de energía del equipo en reposo [inferido, sin probar]. `--noreload` es improbable [inferido: el TTFB casi no cambió]. No se hizo nada para probar ninguna de las dos.
- **Diferencias con lo dicho:** las medianas de las razones me dan **1,67** para el FCP (lo dicho: 1,68) y **1,13** para `T_tailwind` (lo dicho: 1,12). Con 10 celdas la mediana es el promedio de las dos del medio: 1,672 y 1,128 sin redondear. Los demás valores y todos los rangos coinciden.

## Tablas A a C del resumidor (copiadas tal cual de `resumen-2D.txt`; ninguna cifra se calculó a mano)

Salida del resumidor (M12) que corrió el desarrollador: «Archivos de carga leídos: 138 (válidos 115); listas de peticiones: 23. Una sola serie por pantalla y modo (Playwright MCP no usa la caché). Cada celda muestra `mediana (mín–máx)`; los tiempos van en ms desde el inicio de la navegación; 1 KB = 1.000 bytes.» Las 138 cargas son 78 de las tandas 1 y 2 y 60 de la 3; las 23 que no son «válidas» son los calentamientos (n = 0). **Rótulos:** tanda 1 y tanda 2 = «serie con uso del equipo»; tanda 3 = «serie con equipo quieto», servidor con `--noreload`. **Sin caché** en todas (límite 14).

### Tabla A · Tiempos

| Vista | Modo | TTFB | FCP | LCP | DCL | Carga | Listo | Q | T_tailwind | CLS |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| R Acceso | claro · tanda 1 | 13,1 (7,9–14,8) | 292 (264–328) | 292 (264–328) | 276,8 (250,8–301) | 337,4 (327,2–372,6) | 358,3 (346,6–393,9) | 5/5 | 139,3 (126,9–159,7) | 0,026 (0,026–0,026) |
| R Acceso | claro · tanda 3 | 11,6 (11–20,5) | 532 (512–628) | 532 (512–628) | 517 (500–624,1) | 590,2 (561,1–726,4) | 644,2 (617,9–764,5) | 5/5 | 155,3 (142,5–186,8) | 0,026 (0,026–0,027) |
| R Acceso | oscuro · tanda 1 | 13,9 (10,3–29,2) | 312 (280–328) | 312 (280–328) | 283,8 (270–303,9) | 349,7 (334,9–375,6) | 364,1 (352,7–394) | 5/5 | 140,9 (138,9–157,7) | 0,026 (0,026–0,026) |
| R Acceso | oscuro · tanda 3 | 12,2 (9,9–15,8) | 496 (364–532) | 496 (364–532) | 475,5 (351,8–518,6) | 556,5 (406,6–607,1) | 578 (431,1–641,6) | 5/5 | 160,2 (137,2–167,6) | 0,026 (0,026–0,026) |
| V1 Detalle de pedido | claro · tanda 1 | 51,6 (36–72,5) | 476 (340–520) | 476 (340–520) | 483,7 (332,4–514,8) | 570,5 (394,8–605,1) | 644 (440,2–668,1) | 5/5 | 225,9 (170,3–267,3) | 0,348 (0,034–0,378) |
| V1 Detalle de pedido | claro · tanda 3 | 50,9 (48,5–52,5) | 696 (672–772) | 696 (672–772) | 770,4 (666,9–820) | 840 (756,3–927,5) | 926,9 (819–1031,7) | 5/5 | 217,1 (208,3–237,6) | 0,376 (0,348–0,378) |
| V1 Detalle de pedido | oscuro · tanda 1 | 37,9 (35,8–43,4) | 368 (360–404) | 368 (360–404) | 351,7 (347–398,9) | 416,7 (413,7–475,4) | 444,7 (440,2–510,1) | 5/5 | 177,7 (170,3–193,5) | 0,347 (0,347–0,347) |
| V1 Detalle de pedido | oscuro · tanda 3 | 43,3 (42–50,9) | 676 (596–716) | 676 (596–716) | 675,9 (612,9–729,1) | 783 (720,7–847,2) | 850,4 (818,3–934,6) | 5/5 | 204,3 (180,4–244,5) | 0,347 (0,034–0,377) |
| V2 Listado de pedidos | claro · tanda 1 | 34 (28,6–43,3) | 392 (360–460) | 392 (360–460) | 426,6 (371–492,6) | 476,4 (428,1–567,6) | 521,5 (479,2–643,4) | 5/5 | 180,9 (173–208,5) | 0,082 (0,067–0,119) |
| V2 Listado de pedidos | claro · tanda 3 | 40,2 (39,9–47,8) | 688 (604–724) | 688 (604–724) | 720,2 (663,4–790,2) | 837,6 (778,5–901,7) | 867,2 (824,6–935,1) | 5/5 | 203 (192,9–228,8) | 0,080 (0,080–0,082) |
| V2 Listado de pedidos | oscuro · tanda 1 | 33,1 (28,4–45,8) | 368 (356–380) | 368 (356–380) | 376,8 (362,7–411,1) | 422,2 (389,1–458,4) | 457,4 (440,5–495,7) | 5/5 | 182,5 (164,8–189,2) | 0,081 (0,067–0,144) |
| V2 Listado de pedidos | oscuro · tanda 3 | 38,4 (36,2–49,8) | 676 (664–724) | 676 (664–724) | 786,1 (705,6–865,1) | 871,1 (793,3–899,2) | 906,9 (817,1–924) | 5/5 | 217,1 (186,4–219,4) | 0,081 (0,058–0,095) |
| V3 Trabajo Semanal | claro · tanda 1 | 41,6 (40,5–44,1) | 372 (348–404) | 372 (348–404) | 375,6 (363,1–436) | 438,8 (426,2–532,5) | 484,4 (474,3–556) | 5/5 | 182,2 (165,5–189) | 0,236 (0,101–0,236) |
| V3 Trabajo Semanal | claro · tanda 3 | 61,5 (49,3–63,5) | 568 (512–716) | 568 (512–716) | 622,7 (546,1–938,5) | 765,3 (660,4–1017,6) | 812,1 (685,6–1051) | 5/5 | 206,6 (192–219,2) | 0,101 (0,101–0,161) |
| V3 Trabajo Semanal | oscuro · tanda 1 | 41,4 (35,7–42,5) | 352 (340–424) | 352 (340–424) | 361 (352,2–466,6) | 419 (415,3–749,6) | 458,1 (450,1–779,1) | 5/5 | 166,4 (158,5–173,2) | 0,177 (0,102–0,237) |
| V3 Trabajo Semanal | oscuro · tanda 2 | 56,7 (39,7–98,8) | 420 (360–812) | 420 (360–812) | 440,9 (381,8–835,1) | 540,6 (499,9–942,5) | 583 (531,9–985,4) | 5/5 | 217 (183,3–373,5) | 0,177 (0,177–0,179) |
| V3 Trabajo Semanal | oscuro · tanda 3 | 46,4 (46,2–51,6) | 676 (644–748) | 676 (644–748) | 804,1 (704,3–919) | 953,4 (846,7–1022,6) | 1020,9 (884,8–1056,8) | 5/5 | 181,5 (177,7–209,5) | 0,102 (0,102–0,170) |
| V4 Nuevo pedido | claro · tanda 1 | 102,2 (100,5–143,2) | 476 (436–648) | 476 (436–648) | 549 (473,2–739,3) | 602,2 (516–829,7) | 629 (533,8–858,5) | 5/5 | 260 (233,2–320,1) | 0,037 (0,037–0,044) |
| V4 Nuevo pedido | claro · tanda 2 | 101,4 (95,7–128,8) | 496 (416–548) | 496 (416–548) | 523,7 (444,8–761,9) | 591,1 (526,8–792,4) | 640,8 (574,8–820) | 5/5 | 273,7 (228,5–299,1) | 0,049 (0,037–0,054) |
| V4 Nuevo pedido | claro · tanda 3 | 115 (113,3–130,4) | 712 (676–764) | 712 (676–764) | 1125,3 (992–1183,4) | 1166,4 (1025,5–1229,8) | 1211,7 (1069,8–1275) | 5/5 | 275,6 (241,5–332,7) | 0,039 (0,039–0,039) |
| V4 Nuevo pedido | oscuro · tanda 1 | 98,7 (92,9–131,7) | 432 (396–552) | 432 (396–552) | 453,1 (435,1–701,9) | 497,8 (479,9–720,5) | 514,4 (496,5–753,9) | 5/5 | 232 (219,3–318,6) | 0,038 (0,038–0,043) |
| V4 Nuevo pedido | oscuro · tanda 2 | 152,8 (93,4–170,7) | 620 (428–800) | 620 (428–800) | 698,4 (444,6–894,3) | 765,2 (537,5–984,4) | 800,7 (565,1–1013) | 5/5 | 331,1 (236,4–378,1) | 0,055 (0,038–0,055) |
| V4 Nuevo pedido | oscuro · tanda 3 | 111,2 (106–186,7) | 644 (620–824) | 644 (620–824) | 929,7 (691,3–1084,3) | 971,4 (757–1103,9) | 1014 (783,2–1140,7) | 5/5 | 296,7 (247,1–433,5) | 0,039 (0,038–0,039) |

### Tabla B · Peso y peticiones por pantalla y modo (mediana de las cargas)

| Vista | Modo | Peticiones (lista de Playwright) | Peticiones (API) | Externas | Hosts externos | Transferido (KB) | Comprimido (KB) | Descomprimido (KB) | Recursos sin tamaño (n) | De ellos, medidos a mano |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| R Acceso | claro · tanda 1 | 12 | 8 | 8 | 4 | 472,6 | 470,8 | 903,7 | 6 | 6 |
| R Acceso | claro · tanda 3 | 12 | 8 | 8 | 4 | 473,3 | 471,5 | 904,3 | 6 | 6 |
| R Acceso | oscuro · tanda 1 | 12 | 8 | 8 | 4 | 473,3 | 471,5 | 904,3 | 6 | 6 |
| R Acceso | oscuro · tanda 3 | 12 | 8 | 8 | 4 | 473,3 | 471,5 | 904,3 | 6 | 6 |
| V1 Detalle de pedido | claro · tanda 1 | 17 | 13 | 13 | 5 | 589,3 | 586,0 | 1.305,8 | 6 | 6 |
| V1 Detalle de pedido | claro · tanda 3 | 17 | 13 | 13 | 5 | 589,3 | 586,0 | 1.305,8 | 6 | 6 |
| V1 Detalle de pedido | oscuro · tanda 1 | 17 | 13 | 13 | 5 | 589,3 | 586,0 | 1.305,8 | 6 | 6 |
| V1 Detalle de pedido | oscuro · tanda 3 | 17 | 13 | 13 | 5 | 589,3 | 586,0 | 1.305,8 | 6 | 6 |
| V2 Listado de pedidos | claro · tanda 1 | 17 | 13 | 13 | 5 | 603,4 | 600,1 | 1.319,8 | 6 | 6 |
| V2 Listado de pedidos | claro · tanda 3 | 17 | 13 | 13 | 5 | 603,4 | 600,1 | 1.319,8 | 6 | 6 |
| V2 Listado de pedidos | oscuro · tanda 1 | 17 | 13 | 13 | 5 | 603,4 | 600,1 | 1.319,8 | 6 | 6 |
| V2 Listado de pedidos | oscuro · tanda 3 | 17 | 13 | 13 | 5 | 603,4 | 600,1 | 1.319,8 | 6 | 6 |
| V3 Trabajo Semanal | claro · tanda 1 | 17 | 13 | 13 | 5 | 625,5 | 622,2 | 1.342,0 | 6 | 6 |
| V3 Trabajo Semanal | claro · tanda 3 | 17 | 13 | 13 | 5 | 625,5 | 622,2 | 1.342,0 | 6 | 6 |
| V3 Trabajo Semanal | oscuro · tanda 1 | 17 | 13 | 13 | 5 | 625,5 | 622,2 | 1.342,0 | 6 | 6 |
| V3 Trabajo Semanal | oscuro · tanda 2 | 17 | 13 | 13 | 5 | 625,5 | 622,2 | 1.342,0 | 6 | 6 |
| V3 Trabajo Semanal | oscuro · tanda 3 | 17 | 13 | 13 | 5 | 625,5 | 622,2 | 1.342,0 | 6 | 6 |
| V4 Nuevo pedido | claro · tanda 1 | 17 | 13 | 13 | 5 | 658,4 | 655,1 | 1.374,8 | 6 | 6 |
| V4 Nuevo pedido | claro · tanda 2 | 17 | 13 | 13 | 5 | 658,4 | 655,1 | 1.374,8 | 6 | 6 |
| V4 Nuevo pedido | claro · tanda 3 | 17 | 13 | 13 | 5 | 658,4 | 655,1 | 1.374,8 | 6 | 6 |
| V4 Nuevo pedido | oscuro · tanda 1 | 17 | 13 | 13 | 5 | 658,4 | 655,1 | 1.374,8 | 6 | 6 |
| V4 Nuevo pedido | oscuro · tanda 2 | 17 | 13 | 13 | 5 | 658,4 | 655,1 | 1.374,8 | 6 | 6 |
| V4 Nuevo pedido | oscuro · tanda 3 | 17 | 13 | 13 | 5 | 658,4 | 655,1 | 1.374,8 | 6 | 6 |

### Tabla C · Reparto por host (mediana de las cargas)

| Vista | Modo | Host | Peticiones | Transferido (KB) | Descomprimido (KB) |
| :-- | :-- | :-- | :-- | :-- | :-- |
| R Acceso | claro · tanda 1 | 127.0.0.1:8001 | 4 | 58,5 | 57,3 |
| R Acceso | claro · tanda 1 | cdn.tailwindcss.com | 2 | 146,5 | 510,0 |
| R Acceso | claro · tanda 1 | code.jquery.com | 1 | 30,7 | 87,5 |
| R Acceso | claro · tanda 1 | fonts.googleapis.com | 2 | 1,8 | 13,8 |
| R Acceso | claro · tanda 1 | fonts.gstatic.com | 3 | 235,1 | 235,1 |
| R Acceso | claro · tanda 3 | 127.0.0.1:8001 | 4 | 58,5 | 57,3 |
| R Acceso | claro · tanda 3 | cdn.tailwindcss.com | 2 | 146,5 | 510,0 |
| R Acceso | claro · tanda 3 | code.jquery.com | 1 | 30,7 | 87,5 |
| R Acceso | claro · tanda 3 | fonts.googleapis.com | 2 | 1,8 | 13,8 |
| R Acceso | claro · tanda 3 | fonts.gstatic.com | 3 | 235,8 | 235,8 |
| R Acceso | oscuro · tanda 1 | 127.0.0.1:8001 | 4 | 58,5 | 57,3 |
| R Acceso | oscuro · tanda 1 | cdn.tailwindcss.com | 2 | 146,5 | 510,0 |
| R Acceso | oscuro · tanda 1 | code.jquery.com | 1 | 30,7 | 87,5 |
| R Acceso | oscuro · tanda 1 | fonts.googleapis.com | 2 | 1,8 | 13,8 |
| R Acceso | oscuro · tanda 1 | fonts.gstatic.com | 3 | 235,8 | 235,8 |
| R Acceso | oscuro · tanda 3 | 127.0.0.1:8001 | 4 | 58,5 | 57,3 |
| R Acceso | oscuro · tanda 3 | cdn.tailwindcss.com | 2 | 146,5 | 510,0 |
| R Acceso | oscuro · tanda 3 | code.jquery.com | 1 | 30,7 | 87,5 |
| R Acceso | oscuro · tanda 3 | fonts.googleapis.com | 2 | 1,8 | 13,8 |
| R Acceso | oscuro · tanda 3 | fonts.gstatic.com | 3 | 235,8 | 235,8 |
| V1 Detalle de pedido | claro · tanda 1 | 127.0.0.1:8001 | 4 | 97,9 | 96,7 |
| V1 Detalle de pedido | claro · tanda 1 | cdn.jsdelivr.net | 5 | 76,7 | 362,1 |
| V1 Detalle de pedido | claro · tanda 1 | cdn.tailwindcss.com | 2 | 146,5 | 510,0 |
| V1 Detalle de pedido | claro · tanda 1 | code.jquery.com | 1 | 30,7 | 87,5 |
| V1 Detalle de pedido | claro · tanda 1 | fonts.googleapis.com | 2 | 1,8 | 13,8 |
| V1 Detalle de pedido | claro · tanda 1 | fonts.gstatic.com | 3 | 235,8 | 235,8 |
| V1 Detalle de pedido | claro · tanda 3 | 127.0.0.1:8001 | 4 | 97,9 | 96,7 |
| V1 Detalle de pedido | claro · tanda 3 | cdn.jsdelivr.net | 5 | 76,7 | 362,1 |
| V1 Detalle de pedido | claro · tanda 3 | cdn.tailwindcss.com | 2 | 146,5 | 510,0 |
| V1 Detalle de pedido | claro · tanda 3 | code.jquery.com | 1 | 30,7 | 87,5 |
| V1 Detalle de pedido | claro · tanda 3 | fonts.googleapis.com | 2 | 1,8 | 13,8 |
| V1 Detalle de pedido | claro · tanda 3 | fonts.gstatic.com | 3 | 235,8 | 235,8 |
| V1 Detalle de pedido | oscuro · tanda 1 | 127.0.0.1:8001 | 4 | 97,9 | 96,7 |
| V1 Detalle de pedido | oscuro · tanda 1 | cdn.jsdelivr.net | 5 | 76,7 | 362,1 |
| V1 Detalle de pedido | oscuro · tanda 1 | cdn.tailwindcss.com | 2 | 146,5 | 510,0 |
| V1 Detalle de pedido | oscuro · tanda 1 | code.jquery.com | 1 | 30,7 | 87,5 |
| V1 Detalle de pedido | oscuro · tanda 1 | fonts.googleapis.com | 2 | 1,8 | 13,8 |
| V1 Detalle de pedido | oscuro · tanda 1 | fonts.gstatic.com | 3 | 235,8 | 235,8 |
| V1 Detalle de pedido | oscuro · tanda 3 | 127.0.0.1:8001 | 4 | 97,9 | 96,7 |
| V1 Detalle de pedido | oscuro · tanda 3 | cdn.jsdelivr.net | 5 | 76,7 | 362,1 |
| V1 Detalle de pedido | oscuro · tanda 3 | cdn.tailwindcss.com | 2 | 146,5 | 510,0 |
| V1 Detalle de pedido | oscuro · tanda 3 | code.jquery.com | 1 | 30,7 | 87,5 |
| V1 Detalle de pedido | oscuro · tanda 3 | fonts.googleapis.com | 2 | 1,8 | 13,8 |
| V1 Detalle de pedido | oscuro · tanda 3 | fonts.gstatic.com | 3 | 235,8 | 235,8 |
| V2 Listado de pedidos | claro · tanda 1 | 127.0.0.1:8001 | 4 | 111,9 | 110,7 |
| V2 Listado de pedidos | claro · tanda 1 | cdn.jsdelivr.net | 5 | 76,7 | 362,1 |
| V2 Listado de pedidos | claro · tanda 1 | cdn.tailwindcss.com | 2 | 146,5 | 510,0 |
| V2 Listado de pedidos | claro · tanda 1 | code.jquery.com | 1 | 30,7 | 87,5 |
| V2 Listado de pedidos | claro · tanda 1 | fonts.googleapis.com | 2 | 1,8 | 13,8 |
| V2 Listado de pedidos | claro · tanda 1 | fonts.gstatic.com | 3 | 235,8 | 235,8 |
| V2 Listado de pedidos | claro · tanda 3 | 127.0.0.1:8001 | 4 | 111,9 | 110,7 |
| V2 Listado de pedidos | claro · tanda 3 | cdn.jsdelivr.net | 5 | 76,7 | 362,1 |
| V2 Listado de pedidos | claro · tanda 3 | cdn.tailwindcss.com | 2 | 146,5 | 510,0 |
| V2 Listado de pedidos | claro · tanda 3 | code.jquery.com | 1 | 30,7 | 87,5 |
| V2 Listado de pedidos | claro · tanda 3 | fonts.googleapis.com | 2 | 1,8 | 13,8 |
| V2 Listado de pedidos | claro · tanda 3 | fonts.gstatic.com | 3 | 235,8 | 235,8 |
| V2 Listado de pedidos | oscuro · tanda 1 | 127.0.0.1:8001 | 4 | 111,9 | 110,7 |
| V2 Listado de pedidos | oscuro · tanda 1 | cdn.jsdelivr.net | 5 | 76,7 | 362,1 |
| V2 Listado de pedidos | oscuro · tanda 1 | cdn.tailwindcss.com | 2 | 146,5 | 510,0 |
| V2 Listado de pedidos | oscuro · tanda 1 | code.jquery.com | 1 | 30,7 | 87,5 |
| V2 Listado de pedidos | oscuro · tanda 1 | fonts.googleapis.com | 2 | 1,8 | 13,8 |
| V2 Listado de pedidos | oscuro · tanda 1 | fonts.gstatic.com | 3 | 235,8 | 235,8 |
| V2 Listado de pedidos | oscuro · tanda 3 | 127.0.0.1:8001 | 4 | 111,9 | 110,7 |
| V2 Listado de pedidos | oscuro · tanda 3 | cdn.jsdelivr.net | 5 | 76,7 | 362,1 |
| V2 Listado de pedidos | oscuro · tanda 3 | cdn.tailwindcss.com | 2 | 146,5 | 510,0 |
| V2 Listado de pedidos | oscuro · tanda 3 | code.jquery.com | 1 | 30,7 | 87,5 |
| V2 Listado de pedidos | oscuro · tanda 3 | fonts.googleapis.com | 2 | 1,8 | 13,8 |
| V2 Listado de pedidos | oscuro · tanda 3 | fonts.gstatic.com | 3 | 235,8 | 235,8 |
| V3 Trabajo Semanal | claro · tanda 1 | 127.0.0.1:8001 | 4 | 134,1 | 132,9 |
| V3 Trabajo Semanal | claro · tanda 1 | cdn.jsdelivr.net | 5 | 76,7 | 362,1 |
| V3 Trabajo Semanal | claro · tanda 1 | cdn.tailwindcss.com | 2 | 146,5 | 510,0 |
| V3 Trabajo Semanal | claro · tanda 1 | code.jquery.com | 1 | 30,7 | 87,5 |
| V3 Trabajo Semanal | claro · tanda 1 | fonts.googleapis.com | 2 | 1,8 | 13,8 |
| V3 Trabajo Semanal | claro · tanda 1 | fonts.gstatic.com | 3 | 235,8 | 235,8 |
| V3 Trabajo Semanal | claro · tanda 3 | 127.0.0.1:8001 | 4 | 134,1 | 132,9 |
| V3 Trabajo Semanal | claro · tanda 3 | cdn.jsdelivr.net | 5 | 76,7 | 362,1 |
| V3 Trabajo Semanal | claro · tanda 3 | cdn.tailwindcss.com | 2 | 146,5 | 510,0 |
| V3 Trabajo Semanal | claro · tanda 3 | code.jquery.com | 1 | 30,7 | 87,5 |
| V3 Trabajo Semanal | claro · tanda 3 | fonts.googleapis.com | 2 | 1,8 | 13,8 |
| V3 Trabajo Semanal | claro · tanda 3 | fonts.gstatic.com | 3 | 235,8 | 235,8 |
| V3 Trabajo Semanal | oscuro · tanda 1 | 127.0.0.1:8001 | 4 | 134,1 | 132,9 |
| V3 Trabajo Semanal | oscuro · tanda 1 | cdn.jsdelivr.net | 5 | 76,7 | 362,1 |
| V3 Trabajo Semanal | oscuro · tanda 1 | cdn.tailwindcss.com | 2 | 146,5 | 510,0 |
| V3 Trabajo Semanal | oscuro · tanda 1 | code.jquery.com | 1 | 30,7 | 87,5 |
| V3 Trabajo Semanal | oscuro · tanda 1 | fonts.googleapis.com | 2 | 1,8 | 13,8 |
| V3 Trabajo Semanal | oscuro · tanda 1 | fonts.gstatic.com | 3 | 235,8 | 235,8 |
| V3 Trabajo Semanal | oscuro · tanda 2 | 127.0.0.1:8001 | 4 | 134,1 | 132,9 |
| V3 Trabajo Semanal | oscuro · tanda 2 | cdn.jsdelivr.net | 5 | 76,7 | 362,1 |
| V3 Trabajo Semanal | oscuro · tanda 2 | cdn.tailwindcss.com | 2 | 146,5 | 510,0 |
| V3 Trabajo Semanal | oscuro · tanda 2 | code.jquery.com | 1 | 30,7 | 87,5 |
| V3 Trabajo Semanal | oscuro · tanda 2 | fonts.googleapis.com | 2 | 1,8 | 13,8 |
| V3 Trabajo Semanal | oscuro · tanda 2 | fonts.gstatic.com | 3 | 235,8 | 235,8 |
| V3 Trabajo Semanal | oscuro · tanda 3 | 127.0.0.1:8001 | 4 | 134,1 | 132,9 |
| V3 Trabajo Semanal | oscuro · tanda 3 | cdn.jsdelivr.net | 5 | 76,7 | 362,1 |
| V3 Trabajo Semanal | oscuro · tanda 3 | cdn.tailwindcss.com | 2 | 146,5 | 510,0 |
| V3 Trabajo Semanal | oscuro · tanda 3 | code.jquery.com | 1 | 30,7 | 87,5 |
| V3 Trabajo Semanal | oscuro · tanda 3 | fonts.googleapis.com | 2 | 1,8 | 13,8 |
| V3 Trabajo Semanal | oscuro · tanda 3 | fonts.gstatic.com | 3 | 235,8 | 235,8 |
| V4 Nuevo pedido | claro · tanda 1 | 127.0.0.1:8001 | 4 | 166,9 | 165,8 |
| V4 Nuevo pedido | claro · tanda 1 | cdn.jsdelivr.net | 5 | 76,7 | 362,1 |
| V4 Nuevo pedido | claro · tanda 1 | cdn.tailwindcss.com | 2 | 146,5 | 510,0 |
| V4 Nuevo pedido | claro · tanda 1 | code.jquery.com | 1 | 30,7 | 87,5 |
| V4 Nuevo pedido | claro · tanda 1 | fonts.googleapis.com | 2 | 1,8 | 13,8 |
| V4 Nuevo pedido | claro · tanda 1 | fonts.gstatic.com | 3 | 235,8 | 235,8 |
| V4 Nuevo pedido | claro · tanda 2 | 127.0.0.1:8001 | 4 | 166,9 | 165,8 |
| V4 Nuevo pedido | claro · tanda 2 | cdn.jsdelivr.net | 5 | 76,7 | 362,1 |
| V4 Nuevo pedido | claro · tanda 2 | cdn.tailwindcss.com | 2 | 146,5 | 510,0 |
| V4 Nuevo pedido | claro · tanda 2 | code.jquery.com | 1 | 30,7 | 87,5 |
| V4 Nuevo pedido | claro · tanda 2 | fonts.googleapis.com | 2 | 1,8 | 13,8 |
| V4 Nuevo pedido | claro · tanda 2 | fonts.gstatic.com | 3 | 235,8 | 235,8 |
| V4 Nuevo pedido | claro · tanda 3 | 127.0.0.1:8001 | 4 | 166,9 | 165,8 |
| V4 Nuevo pedido | claro · tanda 3 | cdn.jsdelivr.net | 5 | 76,7 | 362,1 |
| V4 Nuevo pedido | claro · tanda 3 | cdn.tailwindcss.com | 2 | 146,5 | 510,0 |
| V4 Nuevo pedido | claro · tanda 3 | code.jquery.com | 1 | 30,7 | 87,5 |
| V4 Nuevo pedido | claro · tanda 3 | fonts.googleapis.com | 2 | 1,8 | 13,8 |
| V4 Nuevo pedido | claro · tanda 3 | fonts.gstatic.com | 3 | 235,8 | 235,8 |
| V4 Nuevo pedido | oscuro · tanda 1 | 127.0.0.1:8001 | 4 | 166,9 | 165,8 |
| V4 Nuevo pedido | oscuro · tanda 1 | cdn.jsdelivr.net | 5 | 76,7 | 362,1 |
| V4 Nuevo pedido | oscuro · tanda 1 | cdn.tailwindcss.com | 2 | 146,5 | 510,0 |
| V4 Nuevo pedido | oscuro · tanda 1 | code.jquery.com | 1 | 30,7 | 87,5 |
| V4 Nuevo pedido | oscuro · tanda 1 | fonts.googleapis.com | 2 | 1,8 | 13,8 |
| V4 Nuevo pedido | oscuro · tanda 1 | fonts.gstatic.com | 3 | 235,8 | 235,8 |
| V4 Nuevo pedido | oscuro · tanda 2 | 127.0.0.1:8001 | 4 | 166,9 | 165,8 |
| V4 Nuevo pedido | oscuro · tanda 2 | cdn.jsdelivr.net | 5 | 76,7 | 362,1 |
| V4 Nuevo pedido | oscuro · tanda 2 | cdn.tailwindcss.com | 2 | 146,5 | 510,0 |
| V4 Nuevo pedido | oscuro · tanda 2 | code.jquery.com | 1 | 30,7 | 87,5 |
| V4 Nuevo pedido | oscuro · tanda 2 | fonts.googleapis.com | 2 | 1,8 | 13,8 |
| V4 Nuevo pedido | oscuro · tanda 2 | fonts.gstatic.com | 3 | 235,8 | 235,8 |
| V4 Nuevo pedido | oscuro · tanda 3 | 127.0.0.1:8001 | 4 | 166,9 | 165,8 |
| V4 Nuevo pedido | oscuro · tanda 3 | cdn.jsdelivr.net | 5 | 76,7 | 362,1 |
| V4 Nuevo pedido | oscuro · tanda 3 | cdn.tailwindcss.com | 2 | 146,5 | 510,0 |
| V4 Nuevo pedido | oscuro · tanda 3 | code.jquery.com | 1 | 30,7 | 87,5 |
| V4 Nuevo pedido | oscuro · tanda 3 | fonts.googleapis.com | 2 | 1,8 | 13,8 |
| V4 Nuevo pedido | oscuro · tanda 3 | fonts.gstatic.com | 3 | 235,8 | 235,8 |

### Ruido, topes, descartadas y archivos ilegibles (misma salida)

**Ruido (M7: (máx − mín) / mediana > 0,5 en FCP, LCP, Carga o Listo):**

- V3 Trabajo Semanal · oscuro (tanda 1): Carga 419 (415,3–749,6)
- V3 Trabajo Semanal · oscuro (tanda 1): Listo 458,1 (450,1–779,1)
- V3 Trabajo Semanal · oscuro (tanda 2): FCP 420 (360–812)
- V3 Trabajo Semanal · oscuro (tanda 2): LCP 420 (360–812)
- V3 Trabajo Semanal · oscuro (tanda 2): Carga 540,6 (499,9–942,5)
- V3 Trabajo Semanal · oscuro (tanda 2): Listo 583 (531,9–985,4)
- V4 Nuevo pedido · claro (tanda 1): Carga 602,2 (516–829,7)
- V4 Nuevo pedido · claro (tanda 1): Listo 629 (533,8–858,5)
- V4 Nuevo pedido · oscuro (tanda 1): Listo 514,4 (496,5–753,9)
- V4 Nuevo pedido · oscuro (tanda 2): FCP 620 (428–800)
- V4 Nuevo pedido · oscuro (tanda 2): LCP 620 (428–800)
- V4 Nuevo pedido · oscuro (tanda 2): Carga 765,2 (537,5–984,4)
- V4 Nuevo pedido · oscuro (tanda 2): Listo 800,7 (565,1–1013)

Ninguna celda de la tanda 3 figura aquí. Cargas que alcanzaron el tope de quietud (entran a todas las medianas menos a «Listo»): **0**. Cargas descartadas (M9): **0**. Sin lista de peticiones de Playwright (el conteo salió de la API): **0**. Archivos ilegibles (no son una carga de M8 ni una lista de peticiones): **0**.

### Fila por carga (copiada tal cual; permite rehacer cualquier mediana)

Sufijo del archivo: sin sufijo = tanda 1 (serie con uso del equipo), `-r2` = tanda 2 (serie con uso del equipo), `-r3` = tanda 3 (serie con equipo quieto).

| Archivo | Situación | Quietud | Espera (ms) | TTFB | FCP | LCP | DCL | Carga | Listo | Peticiones (API) | Transferido (KB) | Descomprimido (KB) | CLS |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| m-R-claro-0-r3.json | calentamiento (no cuenta) | sí | 107,2 | 13 | 528 | 528 | 511,5 | 592,6 | 628,3 | 8 | 60,3 | 71,1 | 0,026 |
| m-R-claro-0.json | calentamiento (no cuenta) | sí | 107,6 | 14 | 276 | 276 | 272,4 | 348 | 367,3 | 8 | 60,3 | 71,1 | 0,026 |
| m-R-claro-1-r3.json | válida | sí | 100,2 | 11,3 | 548 | 548 | 536,5 | 633,7 | 671,2 | 8 | 60,3 | 71,1 | 0,026 |
| m-R-claro-1.json | válida | sí | 109,8 | 14,8 | 328 | 328 | 301 | 372,6 | 393,9 | 8 | 60,3 | 71,1 | 0,026 |
| m-R-claro-2-r3.json | válida | sí | 100,8 | 20,5 | 512 | 512 | 508,6 | 561,1 | 644,2 | 8 | 60,3 | 71,1 | 0,027 |
| m-R-claro-2.json | válida | sí | 109,3 | 13,1 | 292 | 292 | 286,9 | 352,6 | 369,4 | 8 | 60,3 | 71,1 | 0,026 |
| m-R-claro-3-r3.json | válida | sí | 111,6 | 14,1 | 628 | 628 | 624,1 | 726,4 | 764,5 | 8 | 60,3 | 71,1 | 0,026 |
| m-R-claro-3.json | válida | sí | 111,8 | 13,2 | 292 | 292 | 276,8 | 337,4 | 358,3 | 8 | 60,3 | 71,1 | 0,026 |
| m-R-claro-4-r3.json | válida | sí | 105,2 | 11 | 512 | 512 | 500 | 577,8 | 617,9 | 8 | 60,3 | 71,1 | 0,026 |
| m-R-claro-4.json | válida | sí | 109,1 | 7,9 | 264 | 264 | 250,8 | 327,2 | 346,6 | 8 | 60,3 | 71,1 | 0,026 |
| m-R-claro-5-r3.json | válida | sí | 104,7 | 11,6 | 532 | 532 | 517 | 590,2 | 621,7 | 8 | 60,3 | 71,1 | 0,026 |
| m-R-claro-5.json | válida | sí | 108,2 | 9,2 | 268 | 268 | 260,8 | 334,4 | 348,5 | 8 | 60,4 | 73,0 | 0,026 |
| m-R-oscuro-0-r3.json | calentamiento (no cuenta) | sí | 114,4 | 13,2 | 504 | 504 | 487,2 | 595,3 | 637,2 | 8 | 60,3 | 71,1 | 0,026 |
| m-R-oscuro-0.json | calentamiento (no cuenta) | sí | 101,7 | 12,4 | 344 | 344 | 322,8 | 388,1 | 407,1 | 8 | 60,3 | 71,1 | 0,026 |
| m-R-oscuro-1-r3.json | válida | sí | 106,4 | 10,5 | 532 | 532 | 518,6 | 607,1 | 641,6 | 8 | 60,3 | 71,1 | 0,026 |
| m-R-oscuro-1.json | válida | sí | 111,9 | 16,4 | 328 | 328 | 303,9 | 375,6 | 394 | 8 | 60,3 | 71,1 | 0,026 |
| m-R-oscuro-2-r3.json | válida | sí | 103,7 | 15,8 | 504 | 504 | 475,5 | 556,5 | 578 | 8 | 60,3 | 71,1 | 0,026 |
| m-R-oscuro-2.json | válida | sí | 101,9 | 29,2 | 316 | 316 | 288,4 | 352 | 364,1 | 8 | 60,3 | 71,1 | 0,026 |
| m-R-oscuro-3-r3.json | válida | sí | 109,3 | 14,1 | 424 | 424 | 416,5 | 500,4 | 533,9 | 8 | 60,3 | 71,1 | 0,026 |
| m-R-oscuro-3.json | válida | sí | 105,8 | 10,3 | 284 | 284 | 270 | 348,2 | 362,5 | 8 | 60,3 | 71,1 | 0,026 |
| m-R-oscuro-4-r3.json | válida | sí | 100,8 | 12,2 | 364 | 364 | 351,8 | 406,6 | 431,1 | 8 | 60,3 | 71,1 | 0,026 |
| m-R-oscuro-4.json | válida | sí | 112,5 | 13,9 | 280 | 280 | 272 | 334,9 | 352,7 | 8 | 60,3 | 71,1 | 0,026 |
| m-R-oscuro-5-r3.json | válida | sí | 112,7 | 9,9 | 496 | 496 | 480,6 | 566,1 | 593 | 8 | 60,3 | 71,1 | 0,026 |
| m-R-oscuro-5.json | válida | sí | 107,3 | 11,8 | 312 | 312 | 283,8 | 349,7 | 367,5 | 8 | 60,3 | 71,1 | 0,026 |
| m-V1-claro-0-r3.json | calentamiento (no cuenta) | sí | 104,8 | 93,3 | 896 | 896 | 857,5 | 984,1 | 1092,4 | 13 | 176,4 | 472,5 | 0,378 |
| m-V1-claro-0.json | calentamiento (no cuenta) | sí | 110,2 | 121,2 | 636 | 636 | 618,8 | 714,1 | 789,3 | 13 | 176,4 | 472,5 | 0,348 |
| m-V1-claro-1-r3.json | válida | sí | 100,7 | 52,5 | 772 | 772 | 770,4 | 888,8 | 989,3 | 13 | 176,4 | 472,5 | 0,348 |
| m-V1-claro-1.json | válida | sí | 115,7 | 51,6 | 476 | 476 | 483,7 | 576,1 | 644 | 13 | 176,4 | 472,5 | 0,348 |
| m-V1-claro-2-r3.json | válida | sí | 100,3 | 48,5 | 696 | 696 | 820 | 835,2 | 917,3 | 13 | 176,4 | 472,5 | 0,376 |
| m-V1-claro-2.json | válida | sí | 114,7 | 64 | 504 | 504 | 513,2 | 605,1 | 668,1 | 13 | 176,4 | 472,5 | 0,378 |
| m-V1-claro-3-r3.json | válida | sí | 111,4 | 48,8 | 672 | 672 | 666,9 | 756,3 | 819 | 13 | 176,4 | 472,5 | 0,378 |
| m-V1-claro-3.json | válida | sí | 113,2 | 40,7 | 364 | 364 | 356,4 | 440,8 | 491,5 | 13 | 176,4 | 472,5 | 0,348 |
| m-V1-claro-4-r3.json | válida | sí | 115,1 | 50,9 | 772 | 772 | 788,1 | 927,5 | 1031,7 | 13 | 176,4 | 472,5 | 0,378 |
| m-V1-claro-4.json | válida | sí | 112,8 | 72,5 | 520 | 520 | 514,8 | 570,5 | 654,4 | 13 | 176,4 | 472,5 | 0,034 |
| m-V1-claro-5-r3.json | válida | sí | 111,7 | 51 | 688 | 688 | 701,5 | 840 | 926,9 | 13 | 176,4 | 472,5 | 0,348 |
| m-V1-claro-5.json | válida | sí | 100,5 | 36 | 340 | 340 | 332,4 | 394,8 | 440,2 | 13 | 176,4 | 472,5 | 0,358 |
| m-V1-oscuro-0-r3.json | calentamiento (no cuenta) | sí | 104,3 | 53 | 752 | 752 | 825,6 | 826 | 876,2 | 13 | 176,4 | 472,5 | 0,377 |
| m-V1-oscuro-0.json | calentamiento (no cuenta) | sí | 109 | 43 | 396 | 396 | 380,5 | 451,2 | 482 | 13 | 176,4 | 472,5 | 0,347 |
| m-V1-oscuro-1-r3.json | válida | sí | 114,7 | 47,3 | 676 | 676 | 675,9 | 783 | 850,4 | 13 | 176,4 | 472,5 | 0,347 |
| m-V1-oscuro-1.json | válida | sí | 112,9 | 35,8 | 360 | 360 | 350,3 | 416,7 | 440,2 | 13 | 176,4 | 472,5 | 0,347 |
| m-V1-oscuro-2-r3.json | válida | sí | 100,7 | 43,3 | 664 | 664 | 673,5 | 790,3 | 851,1 | 13 | 176,4 | 472,5 | 0,377 |
| m-V1-oscuro-2.json | válida | sí | 111,6 | 37,3 | 368 | 368 | 351,7 | 414 | 444,7 | 13 | 176,4 | 472,5 | 0,347 |
| m-V1-oscuro-3-r3.json | válida | sí | 106,5 | 42,1 | 596 | 596 | 612,9 | 750 | 818,3 | 13 | 176,4 | 472,5 | 0,347 |
| m-V1-oscuro-3.json | válida | sí | 108,4 | 37,9 | 380 | 380 | 380,3 | 453,2 | 481,6 | 13 | 176,4 | 472,5 | 0,347 |
| m-V1-oscuro-4-r3.json | válida | sí | 100,9 | 42 | 716 | 716 | 729,1 | 847,2 | 934,6 | 13 | 176,4 | 472,5 | 0,347 |
| m-V1-oscuro-4.json | válida | sí | 112,4 | 43,4 | 404 | 404 | 398,9 | 475,4 | 510,1 | 13 | 176,4 | 472,5 | 0,347 |
| m-V1-oscuro-5-r3.json | válida | sí | 114,8 | 50,9 | 692 | 692 | 697,5 | 720,7 | 827,6 | 13 | 176,4 | 472,5 | 0,034 |
| m-V1-oscuro-5.json | válida | sí | 103,6 | 38,8 | 364 | 364 | 347 | 413,7 | 444,3 | 13 | 176,4 | 472,5 | 0,347 |
| m-V2-claro-0-r3.json | calentamiento (no cuenta) | sí | 102,7 | 44,5 | 664 | 664 | 756,1 | 875,3 | 904,3 | 13 | 190,4 | 486,5 | 0,082 |
| m-V2-claro-0.json | calentamiento (no cuenta) | sí | 114,7 | 46,4 | 416 | 416 | 422 | 466,9 | 510,2 | 13 | 190,4 | 486,5 | 0,078 |
| m-V2-claro-1-r3.json | válida | sí | 106,8 | 40,2 | 716 | 716 | 758,7 | 871,4 | 912,7 | 13 | 190,4 | 486,5 | 0,080 |
| m-V2-claro-1.json | válida | sí | 102,1 | 43,3 | 444 | 444 | 458,4 | 491,8 | 571,6 | 13 | 190,4 | 486,5 | 0,067 |
| m-V2-claro-2-r3.json | válida | sí | 109,6 | 40,1 | 724 | 724 | 790,2 | 901,7 | 935,1 | 13 | 190,4 | 486,5 | 0,082 |
| m-V2-claro-2.json | válida | sí | 110,9 | 28,6 | 380 | 380 | 384,8 | 450,9 | 511,8 | 13 | 190,5 | 488,5 | 0,078 |
| m-V2-claro-3-r3.json | válida | sí | 103,1 | 40,4 | 648 | 648 | 705,2 | 827,7 | 855,8 | 13 | 190,4 | 486,5 | 0,080 |
| m-V2-claro-3.json | válida | sí | 114 | 34,9 | 360 | 360 | 371 | 428,1 | 479,2 | 13 | 190,4 | 486,5 | 0,082 |
| m-V2-claro-4-r3.json | válida | sí | 106,7 | 47,8 | 604 | 604 | 663,4 | 778,5 | 824,6 | 13 | 190,4 | 486,5 | 0,080 |
| m-V2-claro-4.json | válida | sí | 112,8 | 34 | 460 | 460 | 492,6 | 567,6 | 643,4 | 13 | 190,4 | 486,5 | 0,119 |
| m-V2-claro-5-r3.json | válida | sí | 108,9 | 39,9 | 688 | 688 | 720,2 | 837,6 | 867,2 | 13 | 190,4 | 486,5 | 0,080 |
| m-V2-claro-5.json | válida | sí | 102 | 30,4 | 392 | 392 | 426,6 | 476,4 | 521,5 | 13 | 190,4 | 486,5 | 0,119 |
| m-V2-oscuro-0-r3.json | calentamiento (no cuenta) | sí | 106 | 36,6 | 628 | 628 | 664,3 | 754,8 | 787,1 | 13 | 190,4 | 486,5 | 0,081 |
| m-V2-oscuro-0.json | calentamiento (no cuenta) | sí | 100,2 | 30,6 | 384 | 384 | 395,5 | 443,5 | 477,2 | 13 | 190,4 | 486,5 | 0,078 |
| m-V2-oscuro-1-r3.json | válida | sí | 106,3 | 36,3 | 668 | 668 | 705,6 | 793,3 | 817,1 | 13 | 190,5 | 488,5 | 0,081 |
| m-V2-oscuro-1.json | válida | sí | 114 | 31,2 | 356 | 356 | 364,8 | 389,1 | 443,8 | 13 | 190,4 | 486,5 | 0,067 |
| m-V2-oscuro-2-r3.json | válida | sí | 114,7 | 36,2 | 676 | 676 | 748,7 | 842 | 887,6 | 13 | 190,4 | 486,5 | 0,081 |
| m-V2-oscuro-2.json | válida | sí | 112,1 | 33,1 | 376 | 376 | 376,8 | 422,2 | 457,4 | 13 | 190,4 | 486,5 | 0,082 |
| m-V2-oscuro-3-r3.json | válida | sí | 114 | 49,8 | 724 | 724 | 865,1 | 886,2 | 924 | 13 | 190,4 | 486,5 | 0,058 |
| m-V2-oscuro-3.json | válida | sí | 115,4 | 28,4 | 380 | 380 | 395,1 | 425,4 | 495,7 | 13 | 190,4 | 486,5 | 0,144 |
| m-V2-oscuro-4-r3.json | válida | sí | 110,8 | 39,7 | 684 | 684 | 786,1 | 899,2 | 921,7 | 13 | 190,4 | 486,5 | 0,082 |
| m-V2-oscuro-4.json | válida | sí | 110,9 | 33,5 | 368 | 368 | 411,1 | 458,4 | 479,6 | 13 | 190,4 | 486,5 | 0,081 |
| m-V2-oscuro-5-r3.json | válida | sí | 114 | 38,4 | 664 | 664 | 828,3 | 871,1 | 906,9 | 13 | 190,4 | 486,5 | 0,095 |
| m-V2-oscuro-5.json | válida | sí | 113,7 | 45,8 | 364 | 364 | 362,7 | 408 | 440,5 | 13 | 190,4 | 486,5 | 0,078 |
| m-V3-claro-0-r3.json | calentamiento (no cuenta) | sí | 105,7 | 54 | 1016 | 1016 | 896,5 | 925,8 | 1256,9 | 13 | 212,6 | 508,7 | 0,101 |
| m-V3-claro-0.json | calentamiento (no cuenta) | sí | 104 | 49,6 | 572 | 572 | 516,8 | 595 | 675,3 | 13 | 212,6 | 508,7 | 0,236 |
| m-V3-claro-1-r3.json | válida | sí | 102,1 | 63 | 692 | 692 | 918,4 | 978,8 | 1024,8 | 13 | 212,6 | 508,7 | 0,161 |
| m-V3-claro-1.json | válida | sí | 106,7 | 41,6 | 400 | 400 | 436 | 532,5 | 556 | 13 | 212,6 | 508,7 | 0,101 |
| m-V3-claro-2-r3.json | válida | sí | 102,6 | 51,1 | 512 | 512 | 546,1 | 660,4 | 685,6 | 13 | 212,6 | 508,7 | 0,101 |
| m-V3-claro-2.json | válida | sí | 101 | 40,5 | 404 | 404 | 421,8 | 493,3 | 547,5 | 13 | 212,6 | 508,7 | 0,236 |
| m-V3-claro-3-r3.json | válida | sí | 108,6 | 61,5 | 544 | 544 | 595,3 | 765,3 | 812,1 | 13 | 212,6 | 508,7 | 0,101 |
| m-V3-claro-3.json | válida | sí | 101,2 | 41,8 | 348 | 348 | 363,1 | 428,3 | 478,3 | 13 | 212,6 | 510,7 | 0,236 |
| m-V3-claro-4-r3.json | válida | sí | 107,2 | 49,3 | 716 | 716 | 938,5 | 1017,6 | 1051 | 13 | 212,6 | 510,7 | 0,161 |
| m-V3-claro-4.json | válida | sí | 114,5 | 40,6 | 372 | 372 | 375,6 | 438,8 | 484,4 | 13 | 212,6 | 508,7 | 0,236 |
| m-V3-claro-5-r3.json | válida | sí | 106,1 | 63,5 | 568 | 568 | 622,7 | 714,8 | 738,8 | 13 | 212,6 | 508,7 | 0,101 |
| m-V3-claro-5.json | válida | sí | 104,3 | 44,1 | 352 | 352 | 365,4 | 426,2 | 474,3 | 13 | 212,6 | 508,7 | 0,236 |
| m-V3-oscuro-0-r2.json | calentamiento (no cuenta) | sí | 102,4 | 53,4 | 516 | 516 | 454,5 | 554,2 | 597,4 | 13 | 212,6 | 508,7 | 0,236 |
| m-V3-oscuro-0-r3.json | calentamiento (no cuenta) | sí | 110,6 | 46,2 | 736 | 736 | 899 | 942,8 | 973,8 | 13 | 212,6 | 508,7 | 0,161 |
| m-V3-oscuro-0.json | calentamiento (no cuenta) | sí | 101,9 | 40,5 | 412 | 412 | 431,1 | 492,8 | 537,9 | 13 | 212,6 | 508,7 | 0,236 |
| m-V3-oscuro-1-r2.json | válida | sí | 112,2 | 39,7 | 360 | 360 | 381,8 | 499,9 | 531,9 | 13 | 212,6 | 508,7 | 0,179 |
| m-V3-oscuro-1-r3.json | válida | sí | 105,9 | 46,4 | 748 | 748 | 848,3 | 1022,6 | 1056,8 | 13 | 212,6 | 508,7 | 0,102 |
| m-V3-oscuro-1.json | válida | sí | 109,1 | 42,5 | 352 | 352 | 356,9 | 425,4 | 460,6 | 13 | 212,6 | 508,7 | 0,177 |
| m-V3-oscuro-2-r2.json | válida | sí | 108,6 | 66,1 | 420 | 420 | 440,9 | 540,6 | 583 | 13 | 212,6 | 508,7 | 0,177 |
| m-V3-oscuro-2-r3.json | válida | sí | 102,3 | 46,2 | 644 | 644 | 919 | 953,4 | 1020,9 | 13 | 212,6 | 508,7 | 0,170 |
| m-V3-oscuro-2.json | válida | sí | 103,1 | 41,4 | 360 | 360 | 361 | 419 | 458,1 | 13 | 212,6 | 508,7 | 0,177 |
| m-V3-oscuro-3-r2.json | válida | sí | 100,9 | 98,8 | 812 | 812 | 835,1 | 942,5 | 985,4 | 13 | 212,6 | 508,7 | 0,177 |
| m-V3-oscuro-3-r3.json | válida | sí | 102,5 | 46,2 | 652 | 652 | 704,3 | 846,7 | 884,8 | 13 | 212,6 | 510,7 | 0,102 |
| m-V3-oscuro-3.json | válida | sí | 110,9 | 39,8 | 424 | 424 | 466,6 | 749,6 | 779,1 | 13 | 212,6 | 508,7 | 0,102 |
| m-V3-oscuro-4-r2.json | válida | sí | 103,2 | 45,3 | 396 | 396 | 405,2 | 515,8 | 550,4 | 13 | 212,6 | 508,7 | 0,179 |
| m-V3-oscuro-4-r3.json | válida | sí | 102 | 50,2 | 724 | 724 | 804,1 | 980,4 | 1023,5 | 13 | 212,6 | 508,7 | 0,102 |
| m-V3-oscuro-4.json | válida | sí | 109 | 42,2 | 352 | 352 | 364,7 | 418,6 | 454,4 | 13 | 212,6 | 508,7 | 0,236 |
| m-V3-oscuro-5-r2.json | válida | sí | 103,4 | 56,7 | 508 | 508 | 524,3 | 636 | 687,9 | 13 | 212,6 | 508,7 | 0,177 |
| m-V3-oscuro-5-r3.json | válida | sí | 105,8 | 51,6 | 676 | 676 | 736,4 | 902,8 | 952,1 | 13 | 212,6 | 508,7 | 0,102 |
| m-V3-oscuro-5.json | válida | sí | 101,1 | 35,7 | 340 | 340 | 352,2 | 415,3 | 450,1 | 13 | 212,6 | 508,7 | 0,237 |
| m-V4-claro-0-r2.json | calentamiento (no cuenta) | sí | 113,5 | 128,6 | 576 | 576 | 635,1 | 677 | 701,6 | 13 | 245,5 | 541,6 | 0,055 |
| m-V4-claro-0-r3.json | calentamiento (no cuenta) | sí | 111,3 | 159,3 | 828 | 828 | 1324,9 | 1367,8 | 1423,1 | 13 | 245,5 | 541,6 | 0,043 |
| m-V4-claro-0.json | calentamiento (no cuenta) | sí | 101,1 | 105,9 | 476 | 476 | 540,3 | 590,6 | 611,3 | 13 | 245,5 | 541,6 | 0,037 |
| m-V4-claro-1-r2.json | válida | sí | 105,8 | 101,4 | 416 | 416 | 444,8 | 526,8 | 574,8 | 13 | 245,5 | 541,6 | 0,049 |
| m-V4-claro-1-r3.json | válida | sí | 104,1 | 119,9 | 676 | 676 | 1039,7 | 1083,4 | 1115,9 | 13 | 245,5 | 541,6 | 0,039 |
| m-V4-claro-1.json | válida | sí | 105,4 | 100,6 | 436 | 436 | 473,2 | 516 | 533,8 | 13 | 245,5 | 541,6 | 0,037 |
| m-V4-claro-2-r2.json | válida | sí | 104,6 | 95,7 | 496 | 496 | 523,7 | 591,1 | 640,8 | 13 | 245,5 | 541,6 | 0,051 |
| m-V4-claro-2-r3.json | válida | sí | 106,7 | 113,3 | 712 | 712 | 1125,3 | 1166,4 | 1211,7 | 13 | 245,5 | 541,6 | 0,039 |
| m-V4-claro-2.json | válida | sí | 110,5 | 102,2 | 472 | 472 | 549 | 602,2 | 629 | 13 | 245,5 | 541,6 | 0,037 |
| m-V4-claro-3-r2.json | válida | sí | 102,7 | 127 | 548 | 548 | 761,9 | 792,4 | 820 | 13 | 245,5 | 541,6 | 0,037 |
| m-V4-claro-3-r3.json | válida | sí | 112,2 | 130,4 | 756 | 756 | 1133,6 | 1173,1 | 1216,7 | 13 | 245,5 | 541,6 | 0,039 |
| m-V4-claro-3.json | válida | sí | 102,3 | 100,5 | 476 | 476 | 526,3 | 572,3 | 593,1 | 13 | 245,5 | 541,6 | 0,037 |
| m-V4-claro-4-r2.json | válida | sí | 106,3 | 128,8 | 528 | 528 | 574,1 | 659,5 | 713,8 | 13 | 245,5 | 541,6 | 0,049 |
| m-V4-claro-4-r3.json | válida | sí | 107,6 | 113,9 | 764 | 764 | 1183,4 | 1229,8 | 1275 | 13 | 245,5 | 541,6 | 0,039 |
| m-V4-claro-4.json | válida | sí | 108,9 | 143,2 | 648 | 648 | 739,3 | 829,7 | 858,5 | 13 | 245,5 | 541,6 | 0,037 |
| m-V4-claro-5-r2.json | válida | sí | 114,5 | 100,5 | 444 | 444 | 491,1 | 566,4 | 622 | 13 | 245,5 | 541,6 | 0,054 |
| m-V4-claro-5-r3.json | válida | sí | 109,4 | 115 | 684 | 684 | 992 | 1025,5 | 1069,8 | 13 | 245,5 | 541,6 | 0,039 |
| m-V4-claro-5.json | válida | sí | 114,6 | 141,6 | 524 | 524 | 634,3 | 649,8 | 677,4 | 13 | 245,5 | 541,6 | 0,044 |
| m-V4-oscuro-0-r2.json | calentamiento (no cuenta) | sí | 101,6 | 146,1 | 608 | 608 | 655,5 | 734,9 | 783,4 | 13 | 245,5 | 541,6 | 0,049 |
| m-V4-oscuro-0-r3.json | calentamiento (no cuenta) | sí | 115,2 | 122,3 | 736 | 736 | 1037,5 | 1069,8 | 1120,3 | 13 | 245,5 | 541,6 | 0,040 |
| m-V4-oscuro-0.json | calentamiento (no cuenta) | sí | 104,6 | 106,1 | 440 | 440 | 481,6 | 528,8 | 555,3 | 13 | 245,5 | 541,6 | 0,038 |
| m-V4-oscuro-1-r2.json | válida | sí | 102,3 | 170,7 | 800 | 800 | 894,3 | 984,4 | 1013 | 13 | 245,5 | 541,6 | 0,038 |
| m-V4-oscuro-1-r3.json | válida | sí | 113,9 | 186,7 | 632 | 632 | 691,3 | 757 | 783,2 | 13 | 245,5 | 541,6 | 0,038 |
| m-V4-oscuro-1.json | válida | sí | 100,2 | 95,7 | 396 | 396 | 435,1 | 479,9 | 496,5 | 13 | 245,5 | 541,6 | 0,038 |
| m-V4-oscuro-2-r2.json | válida | sí | 111,1 | 136,5 | 660 | 660 | 762,9 | 843,9 | 903,6 | 13 | 245,5 | 541,6 | 0,055 |
| m-V4-oscuro-2-r3.json | válida | sí | 101 | 114,6 | 824 | 824 | 1045,2 | 1077,3 | 1140,7 | 13 | 245,5 | 541,6 | 0,039 |
| m-V4-oscuro-2.json | válida | sí | 108,7 | 98,7 | 432 | 432 | 453,1 | 497,8 | 514,4 | 13 | 245,5 | 541,6 | 0,038 |
| m-V4-oscuro-3-r2.json | válida | sí | 113,4 | 152,8 | 568 | 568 | 649,6 | 721,7 | 766 | 13 | 245,5 | 541,6 | 0,055 |
| m-V4-oscuro-3-r3.json | válida | sí | 110,6 | 111,2 | 696 | 696 | 1084,3 | 1103,9 | 1134,5 | 13 | 245,5 | 541,6 | 0,039 |
| m-V4-oscuro-3.json | válida | sí | 108,9 | 116,2 | 528 | 528 | 603,1 | 661,5 | 683,4 | 13 | 245,5 | 541,6 | 0,038 |
| m-V4-oscuro-4-r2.json | válida | sí | 110,1 | 167,9 | 620 | 620 | 698,4 | 765,2 | 800,7 | 13 | 245,5 | 541,6 | 0,055 |
| m-V4-oscuro-4-r3.json | válida | sí | 100,8 | 110 | 620 | 620 | 911,1 | 956 | 1010,9 | 13 | 245,5 | 541,6 | 0,039 |
| m-V4-oscuro-4.json | válida | sí | 101,7 | 92,9 | 400 | 400 | 437,8 | 481,2 | 498,5 | 13 | 245,5 | 541,6 | 0,038 |
| m-V4-oscuro-5-r2.json | válida | sí | 109,9 | 93,4 | 428 | 428 | 444,6 | 537,5 | 565,1 | 13 | 245,5 | 541,6 | 0,049 |
| m-V4-oscuro-5-r3.json | válida | sí | 108,3 | 106 | 644 | 644 | 929,7 | 971,4 | 1014 | 13 | 245,5 | 541,6 | 0,039 |
| m-V4-oscuro-5.json | válida | sí | 105,4 | 131,7 | 552 | 552 | 701,9 | 720,5 | 753,9 | 13 | 245,5 | 541,6 | 0,043 |

## Tabla D · Hoja de la sesión (M11), con las tres series

| Dato | Tanda 1 · pasada 2B (serie con uso del equipo) | Tanda 2 · pasada 2C (serie con uso del equipo) | Tanda 3 · pasada 2D (serie con equipo quieto) |
| :--- | :--------------------------------------------- | :--------------------------------------------- | :-------------------------------------------- |
| Fecha y hora (Chile) | 2026-12-17, de las 20:41 a las 20:52 | 2026-12-17, de las 21:51 a las 21:55 | 2026-12-17, de las 22:32 a las 22:41 |
| Commit de `main` | `fce1dd2` | `e85a2fe` | `6f53413` |
| `@playwright/mcp` · Edge | `@playwright/mcp` no verificado (`0.0.86` según `pruebas.md`) · `HeadlessChrome/159.0.0.0` con `Edg/159.0.0.0` | igual | igual |
| `navigator.connection` (tipo · rtt · bajada) | `4g` · 100 y 50 (cambió entre cargas) · 1,6 | `4g` · 100 y 50 · 1,45 | no se anotó |
| Servidor | `runserver 127.0.0.1:8001` | igual | `runserver 127.0.0.1:8001 --noreload` |
| Equipo | con uso [dicho]; qué tenía abierto: no informado | con uso [dicho] | quieto [dicho]: solo Docker con MySQL y PyCharm abiertos, sin tocarlos |
| Alcance | las 10 celdas (R y V1 a V4, claro y oscuro) | V4 claro, V3 oscuro y V4 oscuro | las 10 celdas |
| Archivos | 60 `m-*.json` y 10 `p-*.txt` | 18 `m-*-r2.json` y 3 `p-*-r2.txt` | 60 `m-*-r3.json` y 10 `p-*-r3.txt` |
| Fecha base de la siembra (= fecha de la medición) | 2026-12-17 | 2026-12-17 | 2026-12-17 |
| Volumen sembrado (clientes · productos · pedidos totales · críticos · urgentes · futuros · terminados · sin fecha) | 872 · 55 · 54 · 5 · 27 · 2 · 20 · 0 | igual (zonas verificadas antes y después) | igual (zonas verificadas antes de medir) |
| Ítems y pagos del pedido de detalle | 4 y 2 | — (V1 no se repitió) | 4 y 2 |
| Cargas descartadas · cargas que alcanzaron el tope de quietud | 0 · 0 | 0 · 0 | 0 · 0 |
| `CSP_OBSERVACION` | no se sabe (el `.env` no se lee); ningún aviso de política de contenido | igual | igual |

Común a las tres: 1280 × 800, modo claro primero y oscuro después, una carga de calentamiento y cinco medidas por celda, sin cerrar el navegador entre cargas, R en pestaña aislada y sin sesión, nunca el panel. Las cifras de clientes y productos **no son de hoy** (D3, fila abierta). Que la caché no se usa es [inferido]: Playwright MCP la desactiva, no verificado.

## Tabla E · Recursos medidos a mano (M13), copiada tal cual de `recursos-a-mano.json`

Medidos por el desarrollador con F12 en Edge, **sin caché** [dicho]. Valores del archivo con coma decimal; el archivo no trae el estado de cada petición.

| Host | Ruta | Transferido (KB) | Tamaño (KB) |
| :--- | :--- | :--------------: | :---------: |
| cdn.tailwindcss.com | / | 0,5 | 0,0 |
| cdn.tailwindcss.com | /3.4.17 | 146 | 510 |
| code.jquery.com | /jquery-3.7.1.min.js | 30,7 | 87,5 |
| fonts.gstatic.com | /s/bebasneue/v16/JTUSjIg69CK48gW7PXoo9Wlhyw.woff2 | 13,768 | 13,768 |
| fonts.gstatic.com | /s/inter/v21/UcC73FwrK3iLTeHuS_nVMrMxCp50SjIa1ZL7.woff2 | 48,368 | 48,368 |
| fonts.gstatic.com | /s/materialiconsround/v109/LDItaoyNOAY6Uewc665JcIzCKsKc_M9flwmP.woff2 | 173,62 | 173,62 |
| fonts.gstatic.com | /l/font | 47,692 | 47,692 |

- **Cómo entró a las tablas B y C:** el resumidor completó con esta tabla los 6 recursos sin tamaño de cada celda (columna «De ellos, medidos a mano» = 6 en las 23 filas de la tabla B, también en R claro tanda 1, que recibió `/l/font`; **corregido el 2026-12-18 [dicho]:** la fila `/l/font` de la tabla E es la fuente que **solo Playwright** recibió en `p-R-claro.txt`, tanda 1; Edge no la pidió, y los valores de Bebas e Inter de la tabla E, 13,768 y 48,368 KB, son los que usó el resumidor para Playwright). Los dos de Tailwind suman 146,5 KB transferidos y 510,0 KB descomprimidos (la redirección, de 0,5 KB y cuerpo vacío [inferido], más el archivo).
- **Resumen de Edge sin caché, «Nuevo pedido» [dicho]:** 18 solicitudes (la lista de Playwright trae 17), 654 kB transferidos y 1,4 MB de recursos. ~~Edge pidió **cuatro** archivos a `fonts.gstatic.com` (los tres de Playwright más `/l/font`, 47,7 KB): de ahí la solicitud de más. Los 654 kB de Edge **no se concilian** con los 658,4 KB de V4 en Playwright: con la fuente extra (+47,7 KB) se esperaría un total mayor y es menor; no se investigó [no verificado].~~ **(corregido el 2026-12-18 [dicho])** Edge pidió **tres** archivos a `fonts.gstatic.com` (Bebas Neue, Inter y Material Icons Round), los mismos que Playwright; la `/l/font` fue solo de Playwright. La solicitud 18 de Edge es la fila `data:`, que la lista de Playwright no trae. **Los pesos sí concilian** [derivado]: Edge recibió Bebas de 8,596 KB (Playwright: 13,768) e Inter de 48,26 KB (Playwright: 48,368), o sea 5,3 KB menos en total, y 658,4 − 5,3 = 653,1 KB, que cuadra con los 654 kB de Edge. El «cuatro» de la 2E no venía de ningún dato: fue una suposición del desarrollador al armar las entradas, y la bitácora la rotuló [verificado] sin comprobarla.
- **Caché real [dicho]** (4 cargas con Enter, caché activada, F12 de Edge; pantalla no indicada, se asume «Nuevo pedido» como en M13 [inferido]): **16 solicitudes, 118 kB transferidos, DCL de 450 a 480 ms y carga de 471 a 510 ms.** Frente a los 654 kB sin caché de Edge, la caché evita cerca del 82 % de los bytes y 2 solicitudes [derivado]. **No se compara con la tabla A:** es otra herramienta (Edge con ventana, F12) y otro régimen de la máquina (límite 17). Esto cierra el límite 14 en lo que se pudo medir.

## Hallazgos (anotados, no corregidos)

1. **Google Fonts sirve archivos distintos a Playwright y a Edge** [verificado]. Playwright pidió 3 archivos a `fonts.gstatic.com` (Bebas Neue, Inter y Material Icons Round); ~~Edge pidió 4, con la `/l/font`.~~ **(corregido el 2026-12-18 [dicho])** Edge pidió los mismos 3, pero con otros pesos (Bebas 8,596 KB frente a 13,768 e Inter 48,26 KB frente a 48,368). Además, en `p-R-claro.txt` (tanda 1) Playwright recibió `/l/font` **en lugar de** la de Inter: de ahí los 235,1 KB de R claro tanda 1 frente a 235,8 KB (tabla C). Esa rareza **no se repitió** en las otras 22 listas (todas con `/s/inter/v21/…`). Queda así resuelta la duda de la 2B sobre cómo tratar esa ruta: está en la tabla E y el resumidor la completó. Para la 08-06 (tipografías autoalojadas) conviene saber que el conjunto de archivos de fuente que sirve Google cambia con el cliente [inferido].
2. **Seis cargas con ~2 KB más descomprimido** [verificado en la fila por carga]: tres de la tanda 1, todas en claro (`m-R-claro-5`: 73,0 KB frente a 71,1; `m-V2-claro-2`: 488,5 frente a 486,5; `m-V3-claro-3`: 510,7 frente a 508,7), y **otras tres de la tanda 3** (`m-V2-oscuro-1-r3` y `m-V3-oscuro-3-r3`, en oscuro, y `m-V3-claro-4-r3`, en claro). La tanda 2 no tiene ninguna. El transferido no cambia o sube 0,1 KB. **Lo dicho («tres cargas de la tanda 1, solo en claro») calza para la tanda 1 pero no es todo:** la tanda 3 tiene otras tres y dos son oscuras, así que no es un asunto del modo claro. Causa no determinada [inferido: una versión distinta de algún archivo externo o de la hoja de Google Fonts; no se comprobó]. Las medianas de las tablas B y C no se alteran.
3. **CLS** (informativo, sin criterio de aceptación) [verificado en la tabla A, medianas por celda]: R 0,026; V1 de 0,35 a 0,38; V2 0,08; V3 de 0,10 a 0,24; V4 0,04 (0,037 a 0,055 contando la tanda 2). Dos cargas de V1 dieron 0,034 en lugar de ~0,35 (`m-V1-claro-4` y `m-V1-oscuro-5-r3`). **No se compara el claro con el oscuro:** en cada pasada el claro se midió antes que el oscuro y el orden no se puede separar del modo [dicho].
4. **El LCP es idéntico al FCP en las 23 filas de la tabla A** (mediana y rango): el elemento más grande se pinta junto con el primer contenido, así que el LCP no agrega información en esta medición [verificado en la tabla].
5. **El resumidor leyó tres tandas sin problema**, pero no distingue la «serie con equipo quieto» de la «con uso del equipo»: solo las numera. El rótulo es de esta bitácora. No se cambió el resumidor.
6. **Archivos auxiliares:** cada navegación dejó un `page-*.yml` y un `console-*.log` en `.playwright-mcp/`; los borra el desarrollador. No se tocó nada de esa carpeta.

## Lectura de las hipótesis H1 a H6 (verificada contra las tablas A a C y E)

La lectura que dictó el desarrollador calzó con las tablas en los seis casos; abajo van las cifras y las salvedades que encontré al contrastarla. Lo que solo se puede inferir lleva [inferido].

| Hipótesis | Veredicto | Cifras (tablas) | Salvedades |
| :-------- | :-------- | :-------------- | :--------- |
| **H1.** El script de Tailwind es el recurso más pesado una vez descomprimido y mayor que cualquier otro por un margen grande («unos 400 KB» en la definición) | **Confirmada en descomprimido; contradicha en transferido** | Tailwind: **510,0 KB descomprimidos** y 146,5 KB transferidos (tabla C, en las 5 pantallas). El resto por host, descomprimido: jsDelivr 362,1 KB (cinco archivos juntos), `fonts.gstatic.com` 235,8 KB, jQuery 87,5 KB. Transferido: la fuente de iconos (Material Icons Round, **173,6 KB**, tabla E) supera al archivo de Tailwind (146 KB; 146,5 con la redirección) | El margen en descomprimido es contra el **host entero** de jsDelivr (510,0 contra 362,1 KB, 1,4 veces), que es una cota de cualquiera de sus archivos; contra su mayor archivo individual no se midió. Los «unos 400 KB» de la definición no calzan con ninguna de las dos cifras (510,0 descomprimido; 146,5 transferido) |
| **H2.** Todas las vistas hacen al menos 16 peticiones, al menos 12 a cinco hosts externos | **Confirmada en V1 a V4; el acceso, como lo esperaba E2** | V1 a V4: **17 peticiones, 13 externas, 5 hosts externos** (tabla B, en las tres tandas). Acceso: **12, 8 y 4 hosts**, sin jsDelivr | El acceso queda bajo las 16 de H2, pero E2 ya esperaba «al menos 11 peticiones, ninguna a jsDelivr» y se cumple. ~~Edge listó 18 en «Nuevo pedido» por una fuente más (tabla E)~~ **(corregido el 2026-12-18)** Edge listó 18 en «Nuevo pedido» porque cuenta la fila `data:`, que la lista de Playwright no trae |
| **H3.** «Nuevo pedido» es la más pesada y la que más peticiones hace, y su HTML crece con los clientes sembrados | **Confirmada la mitad: más pesada, sí; en peticiones empata; lo del HTML, no se midió** | V4: **658,4 KB transferidos y 1.374,8 KB descomprimidos** (V3: 625,5 y 1.342,0; V2: 603,4 y 1.319,8; V1: 589,3 y 1.305,8). Peticiones: 17 en las cuatro. El host propio de V4 pesa 166,9 KB frente a 134,1 KB de V3: **todo el exceso de V4 sobre V3 está en el host propio** (+32,8 de 32,9 KB) [derivado] | «Su HTML crece con los clientes» no se midió: no hubo una segunda medición con otro volumen de clientes |
| **H4.** El FCP no ocurre antes del fin de la respuesta de Tailwind y de las hojas de Google Fonts | **Confirmada** | FCP menos `T_tailwind`, con las medianas de cada celda: **153 a 289 ms** en las tandas 1 y 2 y **336 a 495 ms** en la 3 (tabla A) | `T_tailwind` es una cota inferior (el script debe además ejecutarse). Las hojas de Google Fonts no se midieron por separado. Con las tablas no se puede comparar carga por carga (la fila por carga no trae `T_tailwind`) y en V3 oscuro, tanda 2, los rangos se tocan (FCP mínimo 360 ms; `T_tailwind` máximo 373,5 ms). Sobre «la página aparece sin estilos» (definición): el primer pintado llega **después** de la descarga de Tailwind; **no se midió** si ese pintado ya traía los estilos |
| **H5.** En modo claro el FCP es el de un destello oscuro | **No se responde** | — | El método solo lee `esquema` y `claseDark` **después** de cargar (en claro, `claseDark` salió falso en la primera carga) y no mira de qué color fue el primer pintado. Claro y oscuro no se comparan (el claro va antes) |
| **H6.** Las tres vistas que no usan Select2 ni Summernote descargan igual esas librerías | **Confirmada** | V1, V2 y V3: **5 archivos de jsDelivr, 76,7 KB transferidos y 362,1 KB descomprimidos**, y jQuery (30,7 y 87,5 KB), igual que V4 (tabla C). El acceso no pide jsDelivr | Que solo «Nuevo pedido» usa Select2 y Summernote viene de E1 (revisión de las plantillas), no de esta medición |

## Límites 1 a 16 al cierre, con los que cambiaron

| Límite | Al cierre |
| :----- | :-------- |
| 1. Medir en local no es medir producción | Sin cambio. El contraste con producción (D8) queda en manos del desarrollador (pasos abajo) |
| 2. No reproduce el «unos 10 s» de AUD-04-005 | Sin cambio: AUD-04-005 **sigue abierto** |
| 3. Los CDN dependen de internet | Sin cambio. `navigator.connection` de las tandas 1 y 2: `4g`, rtt 100 y 50, bajada 1,45 a 1,6; la tanda 3 no lo anotó |
| 4. Los CDN pueden no informar su tamaño | **Confirmado:** 6 recursos sin tamaño por pantalla (Tailwind ×2, jQuery ×1, `fonts.gstatic.com` ×3); los 6 se completaron a mano (tabla E) |
| 5. Sin limitación de red ni de procesador | Sin cambio |
| 6. ~~Caché fría reconstruida~~ | Superado antes (una sola serie sin caché) |
| 7. Una sola máquina, un navegador, una jornada | Sin cambio en lo esencial: las tres series son del mismo día y la misma máquina, y **difieren entre sí** (límite 17) |
| 8. No se mide el panel ni `/base_datos/` | Sin cambio |
| 9. ~~Estáticos locales con peticiones condicionales~~ | Superado antes |
| 10. La API no ve lo que Playwright bloquea ni una petición en curso | Sin cambio. Las 138 cargas terminaron con quietud (0 topes) |
| 11. Las filas de V4 y V3 dependen de D3 | Sin cambio: clientes y productos **no son de hoy** (fila abierta); las zonas 5, 27 y 2 se verificaron antes y después |
| 12. Trabajo Semanal muestra todos los pedidos activos | Sin cambio |
| 13. El detector de quietud solo ve recursos terminados | Sin cambio; no se observó ningún caso |
| 14. La caché real no se mide aquí | **Cambió:** la midió el desarrollador con F12 (4 cargas con Enter: 16 solicitudes, 118 kB, DCL 450 a 480 ms, carga 471 a 510 ms). Sigue sin medirse con Playwright MCP |
| 15. La API de rendimiento no ve todas las peticiones | **Confirmado:** 17 en la lista de Playwright contra 13 en la API (4 de diferencia: 3 fuentes y la redirección de Tailwind) |
| 16. Cientos de archivos auxiliares en `.playwright-mcp/` | Sin cambio: los borra el desarrollador |
| **17. El estado de la máquina cambia los tiempos** (nuevo, 2E) | Con uso del equipo contra equipo quieto, FCP y carga difieren **1,46 a 2,28 veces** según la celda (en sentido contrario al esperado: la serie quieta es más lenta). Los pesos, las peticiones y los hosts no cambian. Los tiempos son indicativos |
| **18. Google Fonts no sirve lo mismo a todos los clientes** (nuevo, 2E) | Playwright y Edge reciben archivos de fuente distintos ~~(3 y 4)~~ **(corregido el 2026-12-18: los dos piden 3, pero Edge recibió Bebas de 8,596 KB e Inter de 48,26 KB y Playwright, 13,768 y 48,368)**, y una de las 23 listas de Playwright recibió `/l/font` en lugar de Inter (Edge nunca la pidió). ~~Los 654 kB de Edge no se concilian con los 658,4 KB de V4 en Playwright~~ **Los 654 kB de Edge sí concilian con los 658,4 KB de V4: 658,4 − 5,3 = 653,1 KB** [derivado] |

## Notas de estado de `auditoria-tecnica.md` (sin cerrar ningún hallazgo)

Agregadas en la sección «Notas del 2026-12-18 · cierre de la 08-01 (medición inicial del navegador)» del archivo (después de las de la 06-05). **Estado de los tres: sigue Abierto.**

- **AUD-04-005:** la parte del navegador de «se demora unos 10 s» ya tiene línea base (carga de 0,3 a 1,2 s en local, sin red real ni arranque en frío); eso **no explica** los 10 s. Queda abierto: contraste de producción (D8) y la 08-09.
- **AUD-01-010:** línea base del compilador de Tailwind en el navegador: 510,0 KB descomprimidos y 146,5 KB transferidos por página, y su descarga termina entre 139 y 331 ms (medianas de las celdas, según la pantalla y la serie) después del inicio de la navegación. La acción de la fila dice «Iteración 05-04»; hoy es la **08-05** (RDA-014). **No se editó la fila**, solo se anotó.
- **AUD-03-005:** línea base de las librerías sin `integrity`: 5 archivos de jsDelivr (76,7 KB transferidos) y jQuery (30,7 KB) en V1 a V4, y ninguno en el acceso. Sigue en la 08-07 y la 08-08.

## Pasos del contraste de producción (D8): los hace el desarrollador, el agente nunca toca producción

**Para qué:** ver si lo medido en local se parece a lo que vive el cliente en «Nuevo pedido»: si producción comprime, qué protocolo usa, si los CDN informan su tamaño y cuánto pesa el HTML con los clientes reales. **No bloquea ningún paso**, mide tu red y se repite igual en la 08-09. **No se compara celda a celda con la tabla A** (otro navegador, otro servidor y otro régimen de la máquina): sirve para el orden de magnitud y las diferencias de estructura.

1. **Prepara el equipo.** Edge con ventana normal; cierra lo que no uses. Anota si usaste o no el equipo durante la medición (límite 17).
2. **Entra sin abrir el panel:** `https://manzagrafica.pythonanywhere.com/accounts/login/?next=/pedidos/nuevo/`, con tu usuario. Así no corre la mantención diaria.
3. **Abre F12 → pestaña Red.** Activa la columna **Protocolo** (clic derecho en el encabezado) y deja visibles «Tamaño» y «Tiempo».
4. **Calentamiento (no cuenta).** Si la aplicación estaba hibernando, la primera carga incluye el arranque en frío (5,00 a 7,97 s [consola], AUD-05-032). Haz una carga y anota solo si fue lenta; no entra a las cifras.
5. **3 cargas sin caché.** Marca **Deshabilitar caché** y recarga con **Ctrl + R**, tres veces. Espera unos 3 segundos tras cada una.
6. **3 cargas con caché.** Desmarca **Deshabilitar caché**, haz una carga más de calentamiento (llena la caché) y después tres cargas con **Enter** en la barra de direcciones.
7. **En cada una de las 6 cargas, anota la línea resumen** al pie de la pestaña Red: solicitudes, kB transferidos, kB de recursos, Finalizar, DOMContentLoaded y Carga.
8. **En cada carga, corre el script de M8 en la pestaña Consola** (es el de la «Pasada 2B» de esta bitácora, copiado tal cual; si Edge pide escribir `allow pasting`, escríbelo). Pégalo entre el `=` y el `;` de la primera línea de este envoltorio, que imprime solo cifras:

   ```javascript
   var m8 = /* pega aquí la función completa: async () => { ... } */;
   var r = JSON.parse(await m8());
   console.log(JSON.stringify({ ttfb: r.navegacion.ttfb, fcp: r.pintura['first-contentful-paint'], lcp: r.lcp, dcl: r.navegacion.dcl, carga: r.navegacion.carga, listo: r.listo, quietud: r.quietud, cls: r.cls, doc_kB: Math.round(r.navegacion.red / 100) / 10, doc_desc_kB: Math.round(r.navegacion.descomprimido / 100) / 10 }));
   ```

9. **Una sola vez, en una carga sin caché:** en la fila del documento (`/pedidos/nuevo/`), anota el **Protocolo** (`http/1.1`, `h2`…) y, en los encabezados de respuesta, si trae `content-encoding` (responde «gzip», «br» o «no»). Y en la consola: `({tipo: navigator.connection.effectiveType, rtt: navigator.connection.rtt, bajada: navigator.connection.downlink})`.
10. **Qué me entregas:** una tabla de 6 filas (caché sí o no; número de carga) con TTFB, FCP, LCP, DCL, carga, listo, quietud, CLS, solicitudes, kB transferidos y kB de recursos; más protocolo, `content-encoding`, `navigator.connection`, la hora (Chile), si hubo arranque en frío y si usaste el equipo. **Solo cifras: sin capturas, sin copiar el HTML y sin nombres, teléfonos ni montos de clientes** (`AGENTS.md`, sección 7, regla 4). Pégala en el chat; el agente la consolida en una bitácora nueva, `bitacora-08-01-produccion.md` (`_planificacion/README.md`, 5.5).

## Aviso para la 08-09 (paso 18)

- **Qué repite la 08-09, tal cual:** el método congelado en la «Pasada 2B» (M8 exacto, la secuencia de M6, claro primero y oscuro después, a 1280 × 800, R en pestaña aislada), la misma siembra (`scripts/diagnostico/sembrar_base_e2e.py`, el mismo día de la medición), el mismo resumidor (`scripts/diagnostico/resumir_medicion_navegador.py`, que corre el desarrollador) y M13 para cualquier recurso que siga sin tamaño (se espera ninguno). Cambia lo que ya estaba previsto: `T_tailwind` no existirá («no aplica») y `fonts.gstatic.com` y los CDN desaparecen.
- **Anota el régimen en cada tanda** (equipo con uso o quieto, servidor con o sin `--noreload`) y declara las series por separado, como aquí.
- **Los regímenes de la 08-01 difieren 1,46 a 2,28 veces en FCP y carga** [derivado: razones de la tabla de arriba], del mismo orden que la mejora que se espera mostrar (la definición de la épica pide una «reducción medida» y no fija una cifra). Si la 08-09 se mide en un régimen y la 08-01 en el otro, **la diferencia de régimen se puede confundir con la mejora**. Pesos, peticiones y hosts no tienen ese problema.
- **Propuesta, sin decidir (es del desarrollador):** medir el «antes» y el «después» **el mismo día y en el mismo régimen** de la máquina, en vez de comparar solo contra las cifras de esta iteración. Haría falta poder volver a medir el «antes» en la 08-09 (otro commit sobre el mismo método); eso lo haría el desarrollador, porque el agente no cambia de rama.
- **Si Trabajo Semanal se filtra por semana** antes de la 08-09 (límite 12), V3 deja de ser comparable y se avisa.

## Archivos creados o modificados (pasada 2E)

| Archivo | Cambio |
| :------ | :----- |
| `_planificacion/99_bitacora/epica-08-frontend/bitacora-08-01-ejecucion.md` | Esta pasada: tablas A a E, fila por carga, razones entre series, hallazgos, veredicto de H1 a H6, límites al cierre, pasos del contraste de producción y aviso para la 08-09 |
| `_planificacion/10_epicas/epica-08-frontend/iteracion-08-01-medicion-inicial-del-navegador.md` | Estado `En revisión`; límites 17 y 18; veredictos bajo las hipótesis; encabezado de las tablas de plantilla (las llenas están en la bitácora); criterios de aceptación marcados; «Resultado de la ejecución» con las pasadas 2D y 2E |
| `_planificacion/00_producto/registro-pendientes.md` | Sección 0 (resumen y «Última actualización»; la anterior pasa sin cambios a «Estados anteriores», 229 entradas), sección 1 (filas de la 08-01 y de la 08-09), sección 3 (cinco filas de la 08-01 a «Cerradas» y dos filas nuevas; contadores 128 y 169), sección 4 (fila de la orden de siembra «Resuelto») y una línea de «Diciembre 2026» |
| `_planificacion/00_producto/auditoria-tecnica.md` | Sección «Notas del 2026-12-18 · cierre de la 08-01» con las notas de AUD-04-005, AUD-01-010 y AUD-03-005; ninguno cerrado |
| `docs/operacion/pruebas.md` | 11.3, paso 4: la siembra reemplaza la carga a mano |

Sin cambios: `AGENTS.md`, `DESIGN.md`, `README.md`, `_planificacion/README.md`, `scripts/`, `pedidos/`, `.env`, `.claude/` y `.mcp.json` (no se leyeron).

## Verificación

- `git status --short`: solo los cinco documentos de arriba (`M`), sin archivos nuevos. `git diff --shortstat`: unas 680 inserciones (la cifra exacta cambia al escribir esta misma línea) y 27 eliminaciones. Ningún cambio en código, pruebas, scripts, migraciones ni dependencias.
- Puerto 8001: `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8001/accounts/login/` → **`000`** (apagado). No se levantó ningún servidor ni se abrió el navegador en esta pasada.
- `python manage.py test pedidos`, `check` y `makemigrations --check --dry-run`: **no se corrieron** (la pasada no toca código). La última suite completa fue la de la pasada 2B-0: 1.173 pruebas `OK`.
- **Fidelidad de las tablas copiadas:** las tablas A a C, la lista de ruido y la fila por carga se copiaron de `resumen-2D.txt` sin cambiar cifras. Con la herramienta de búsqueda se comprobó que los conteos coinciden (138 filas por carga y 134 filas de la tabla C en ambos archivos) y que 10 filas elegidas de las tablas A y de la fila por carga son idénticas en los dos. **El resto no se comparó línea por línea:** un script que leía `.playwright-mcp/` fue denegado y no se repitió.
- **Razones entre series:** calculadas a mano con la tabla A (ver arriba); difieren en dos medianas de lo dicho (1,67 y 1,13).
- Finales de línea: los cinco archivos siguen con finales LF, como en `HEAD`. Git avisa de que los convertirá a CRLF la próxima vez que los toque (configuración que ya existía).
- Revisión de pantallas: no aplica (no se tocó ninguna plantilla ni estilo).

## Migraciones

- Ninguna.

## Criterios de aceptación de la iteración (estado al cierre de la pasada 2E)

- [x] Aprobación de inicio, S8 y D1 a D8 resueltas; método sin cambios respecto de lo aprobado.
- [x] La siembra existe y Trabajo Semanal muestra 5, 27 y 2 (pasadas 1 y 2A; verificado antes y después de cada serie).
- [x] El resumidor existe, G3 pasa y las medianas salen de su salida, que corrió el desarrollador.
- [x] Sondeo del paso 6 hecho y método congelado (pasadas 2A, 2B-0 y 2B).
- [x] Tablas A a E llenas, con la columna Q, 0 descartadas y 0 topes contados. Lo que no se sabe está dicho (`CSP_OBSERVACION`, versión de `@playwright/mcp`, `navigator.connection` de la tanda 3).
- [x] H1 a H6 con su veredicto (H5, «no se responde», con su razón).
- [x] Límites 1 a 16 al cierre, con los que cambiaron, más los límites 17 y 18.
- [x] Servidor apagado (`000`) y navegador cerrado; ninguna captura de esta iteración en `.playwright-mcp/` (las que hay son de revisiones anteriores).
- [x] Notas de estado en AUD-04-005, AUD-01-010 y AUD-03-005, sin cerrar ninguno; fila de la siembra «Resuelto».
- [x] Pasos del contraste de producción entregados.
- [x] Documentos protegidos sin editar; sin migraciones ni dependencias; `.env`, `.claude/` y `.mcp.json` sin leer.
- [x] Bitácora y registro al día; estado `En revisión`; commit sugerido de una línea y de 198 caracteres.

## Decisiones tomadas por el agente (revisables)

1. **Dónde van las tablas.** La iteración (S3) decía que las tablas A a E se llenan en su sección «Resultado de la ejecución». Las copié completas **solo en la bitácora** (el desarrollador pidió «a la bitácora») para no duplicar unas 330 líneas que podrían divergir, y dejé en la iteración el resumen, los veredictos y un puntero; las tablas de plantilla de la iteración quedan vacías para la 08-09.
2. **Fecha.** La pasada y las notas llevan 2026-12-18 (hoy); las mediciones, 2026-12-17.
3. **Registro.** Para pasar sin cambios la «Última actualización» anterior a «Estados anteriores» y mover cinco filas largas de «Abiertas» a «Cerradas» usé un script de apoyo en la carpeta temporal de la sesión (no está en el repositorio), con comprobaciones y con respaldo previo del archivo; el resto de los cambios de ese archivo, con la herramienta de edición. Resultado verificado: contadores 128 y 169, 229 entradas anteriores.
4. **Filas nuevas en la sección 3** (`PENDIENTE_DESARROLLADOR`): el contraste de producción (D8) y la comparabilidad de la 08-09 (propuesta sin decidir). Ninguna bloquea.
5. **Veredicto de H5:** «no se responde», porque M8 solo lee el modo después de la carga y no el color del primer pintado.
6. **Dos diferencias con lo dicho**, anotadas arriba: las medianas de las razones (1,67 y 1,13) y las seis cargas con ~2 KB más (no solo tres de la tanda 1).

## Pendientes y riesgos

- **Del desarrollador:** commit y etiqueta (la 08-01 no tiene despliegue propio); el contraste con producción (D8), que no bloquea; borrar los `page-*.yml`, los `console-*.log` y las capturas viejas de `.playwright-mcp/`; decidir si la 08-09 mide el «antes» y el «después» el mismo día y en el mismo régimen (fila nueva); cifras de hoy de clientes y productos (D3, fila abierta).
- **No verificado:** que el equipo estuviera quieto en la 2D; que Playwright MCP desactive la caché [inferido]; la versión de `@playwright/mcp`; `CSP_OBSERVACION`; la causa de que la serie quieta sea más lenta; ~~por qué los 654 kB de Edge no calzan con los 658,4 KB de Playwright~~ (conciliados, corregido el 2026-12-18); el margen de Tailwind contra el mayor archivo de jsDelivr (H1); si el primer pintado ya traía los estilos (H4 y H5); que el HTML de «Nuevo pedido» crezca con los clientes (H3).
- **Riesgo:** leer los tiempos de la 08-01 como si fueran de un solo régimen. Está dicho en los rótulos, en el límite 17 y en el aviso de la 08-09.
- **Sin cambio:** `aplicacion_lista` (fila abierta), escrituras sin observar en producción, «Run until» 2027-01-15 y las demás filas abiertas del registro.

## Commit sugerido

`Épica 8 - Iteración 08-01: pasada 2E, cierre documental con las dos series declaradas, tablas A a E, veredicto H1 a H6, notas de auditoría sin cerrar y pasos del contraste de producción; En revisión`

Archivos a agregar: los cinco de «Archivos creados o modificados (pasada 2E)».

---

# Pasada 2F (2026-12-18): corrección documental y cierre

- **Estado de esta pasada:** **Terminada (2026-12-18, por instrucción expresa del desarrollador; sin despliegue ni etiqueta).** Solo documentos: **no se midió nada, no se levantó ningún servidor, no se corrió el resumidor y no se tocó código, pruebas, scripts, plantillas, estáticos, `settings.py`, migraciones ni dependencias.** No se leyó ni se borró nada de `.playwright-mcp/`.
- **Agente:** Claude Code (Sonnet 5.5).
- **Base de las lecturas:** `main`, commit `226641f` (la pasada 2E ya estaba confirmada), árbol limpio al empezar.

## Corrección [dicho, 2026-12-18]: Edge pidió tres archivos a `fonts.gstatic.com`, no cuatro

- **Lo correcto:** Edge pidió **tres** (Bebas Neue, Inter y Material Icons Round), los mismos que Playwright. La `/l/font` fue solo de Playwright (`p-R-claro.txt`, tanda 1). La solicitud 18 de Edge es la fila `data:`, que la lista de Playwright no trae.
- **Los pesos sí concilian** [derivado de lo dicho]: Edge recibió Bebas de 8,596 KB (Playwright: 13,768) e Inter de 48,26 KB (Playwright: 48,368). Son 5,3 KB menos (5,172 + 0,108 = 5,28) y 658,4 − 5,3 = 653,1 KB, que cuadra con los 654 kB de Edge (queda un resto de unos 0,9 KB, dentro del redondeo de la lectura de Edge [inferido]).
- **Origen del error:** el «cuatro» de la 2E no venía de ningún dato; fue una suposición del desarrollador al armar las entradas de esa pasada y la bitácora la rotuló [verificado] sin comprobarla. Los valores 13,768 y 48,368 de la tabla E son los que usó el resumidor para Playwright; no son lo que recibió Edge.
- **Sigue siendo verdad** (y no se tocó): Google Fonts sirve a Playwright archivos distintos que a Edge (otro peso en Bebas e Inter), y la `/l/font` apareció **una sola vez** (R claro, tanda 1: 235,1 KB frente a 235,8 KB; −0,7 KB).
- **Cómo se corrigió:** con el texto anterior tachado y el correcto con «corregido el 2026-12-18». Los números de línea son los de hoy.

| Archivo | Línea | Mención corregida |
| :------ | ----: | :---------------- |
| Bitácora de ejecución (pasada 2E) | 658 | Estado de la 2E: «En revisión» tachado, «Terminada» |
| Bitácora de ejecución (pasada 2E) | 1105 | Nota sobre la fila `/l/font` de la tabla E (solo Playwright; valores de Bebas e Inter) |
| Bitácora de ejecución (pasada 2E) | 1106 | Resumen de Edge de la tabla E: «cuatro archivos», «fuente extra» y «no se concilian» tachados; los pesos concilian |
| Bitácora de ejecución (pasada 2E) | 1111 | Hallazgo 1: «Edge pidió 4, con la `/l/font`» tachado |
| Bitácora de ejecución (pasada 2E) | 1125 | Salvedad de H2: «por una fuente más» tachado; la solicitud de más es la fila `data:` |
| Bitácora de ejecución (pasada 2E) | 1152 | Límite 18: «(3 y 4)» y «no se concilian» tachados |
| Bitácora de ejecución (pasada 2E) | 1245 | Lista «No verificado»: los 654 kB pasan a «conciliados» |
| Iteración 08-01 | 380 | Límite 18: «Edge, 4», «fuente extra» y «no se concilian» tachados |
| Iteración 08-01 | 741 | Hallazgos de la 2E: «3 y 4 fuentes» tachado |
| Iteración 08-01 | 749 | Pasada 2F (nueva): la corrección completa |
| Registro de pendientes | 53 | Entrada de la 2E en «Estados anteriores», «No verificado»: «no calzan con los 658,4 KB» tachado |
| Registro de pendientes | 838 | Fila de M13 en «Cerradas»: «cuatro archivos… uno más que Playwright» tachado |
| Registro de pendientes | 43 | «Última actualización» de la 2F: explica la corrección |

`grep` final sobre `_planificacion/` y `docs/`: las expresiones «cuatro archivos», «pidió 4», «fuente extra», «fuente más», «no se concilian», «uno más que Playwright», «(3 y 4)» y «no calzan con los 658» solo quedan **dentro del texto tachado**. Las otras coincidencias de «cuatro archivos» (`bitacora-07-02-ejecucion.md`, `arranque-en-frio.md`, `retroceso.md`) no tienen relación con esto.

## Cierre de la 08-01 [dicho, 2026-12-18]

- **Estado:** `Terminada` (2026-12-18, por instrucción expresa del desarrollador; sin despliegue ni etiqueta), con la misma fórmula de la 06-05 y la 07-01: **excepción a `AGENTS.md`, sección 10, paso 8**, que dejaría la iteración en `En revisión`. Marcado en la iteración (línea 3, criterios y pasada 2F), en esta bitácora y en el registro (secciones 0 y 1, y el historial).
- **Siguen Abiertos:** AUD-04-005, AUD-01-010 y AUD-03-005. No se editó `auditoria-tecnica.md` en esta pasada: sus notas del 2026-12-18 no mencionan las fuentes de Edge y siguen valiendo.
- **Despliegue:** la 08-01 no tiene despliegue propio ni etiqueta. Los scripts de `scripts/diagnostico/` viajan con el siguiente despliegue sin efecto en producción [inferido].
- **Quedan del desarrollador, sin bloquear:** el commit; el contraste con producción (D8, pasos en la 2E); borrar los `page-*.yml`, los `console-*.log` y las capturas viejas de `.playwright-mcp/`; decidir si la 08-09 mide el «antes» y el «después» el mismo día (fila de la sección 3); y las cifras de hoy de D3 (fila abierta).
- **Siguiente:** la 08-02 «Estáticos y plantillas globales», **por redactar**. No se redactó ni se empezó.

## Verificación

- `git status --short` y `git diff --shortstat`: ver abajo; solo documentos.
- Puerto 8001 no se tocó en esta pasada (quedó en `000` en la 2E).
- Suite, `check` y `makemigrations --check --dry-run`: no se corrieron (no se tocó código).
- Registro: contadores de «Estados anteriores» en 230 entradas; la entrada de la 2E se movió con un script de apoyo de la carpeta temporal (con respaldo previo), después de tachar en ella la mención de los 654 kB.
- Finales de línea: los cinco archivos siguen con LF, como en `HEAD`.

## Archivos modificados en esta pasada

`_planificacion/99_bitacora/epica-08-frontend/bitacora-08-01-ejecucion.md`, `_planificacion/10_epicas/epica-08-frontend/iteracion-08-01-medicion-inicial-del-navegador.md` y `_planificacion/00_producto/registro-pendientes.md`. `auditoria-tecnica.md` y `docs/operacion/pruebas.md` no se tocaron en esta pasada. Son los tres del commit.

## Commit sugerido

`Épica 8 - Iteración 08-01: pasada 2F, corrige que Edge pidió tres fuentes (los 654 kB sí concilian) y deja la 08-01 Terminada por instrucción expresa, sin despliegue ni etiqueta`
