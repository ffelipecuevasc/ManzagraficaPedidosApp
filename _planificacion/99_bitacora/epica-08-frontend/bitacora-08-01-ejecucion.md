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
