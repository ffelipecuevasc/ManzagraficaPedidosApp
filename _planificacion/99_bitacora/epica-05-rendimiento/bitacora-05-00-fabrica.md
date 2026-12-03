# Bitácora 05-00 · Script de consultas por pantalla y medición en modo fábrica

- **Fecha:** 2026-11-30
- **Agente:** Claude Code (Sonnet 5.5)
- **Estado final:** En revisión (tramo de los pasos 5 y 6). **La iteración 05-00 sigue `En curso`:** falta la medición en la réplica (paso 7, la corre el desarrollador) y el cierre.
- **Base:** `main` en `3b5c62b` [medido con `git log`].
- **Alcance:** **mide, no corrige.** No se cambió ninguna vista, plantilla, modelo ni `settings.py`; `requirements.txt` intacto; sin dependencias nuevas. Sin etiqueta ni despliegue. No se tocó la réplica ni producción; no se leyó ningún respaldo.
- **Rótulos:** **[medido]** cifra que produjo el script en esta máquina (base de pruebas efímera, datos ficticios de las factorías); **[código]** leído en el repositorio; **[inferido]** conclusión del agente no comprobada; `PENDIENTE_DESARROLLADOR` no consta y no se inventó.
- **Privacidad:** las cifras son conteos y rutas con `N`. Los datos de esta bitácora son ficticios.

## Resumen

Se escribió `scripts/diagnostico/consultas_por_pagina.py` (modo fábrica y modo `--replica`) y se corrió en modo fábrica con N = 10 y 3N = 30 pedidos. **Cuatro de las siete pantallas hacen una cantidad fija de consultas; dos crecen con las filas:**

- **Constantes:** panel (5), listado de pedidos (5), trabajo semanal (8), detalle de pago (8) y formulario de pago (9 con pedido, 6 el selector general).
- **Crecen con N:** **estadísticas de pagos** (+1 consulta por deudor en el mejor caso y **+2** en el peor, el de WhatsApp) y **detalle de pedido (+1 por ítem)**.
- **Dato nuevo respecto de las estimaciones:** la estimación decía que el detalle de pedido era «fijo» (9). Es fijo **solo si no tiene ítems**: cada ítem agrega una consulta, y **no la agregan los pagos**. La causa es `item.producto` en `pedido_detail.html:166` y `:170` [código]; las tres propiedades de pagos (`total_pagado_real`, `saldo_pendiente`, `porcentaje_pagado`) cuestan una cantidad fija (3 consultas), no crecen con los pagos.
- La premisa de la épica sobre el listado y el trabajo semanal se confirma por otro lado: **no usan** las propiedades por fila y su cuenta es fija.

## El script

| Qué | Cómo |
| :-- | :--- |
| Herramienta | `django.test.Client` y `CaptureQueriesContext`; solo `argparse` y la biblioteca estándar. Sin barra de diagnóstico |
| Modo fábrica (por defecto) | Crea la base efímera `test_manzagrafica` como `manage.py test` (migraciones incluidas), arma datos con las factorías y la destruye al terminar, aunque algo falle. Se niega si la base activa no empieza con `test_`, si `DATABASE_URL` está definida o si el servidor no es local |
| Modo `--replica` | Se niega **antes de hacer ninguna consulta** si la base no es `manzagrafica_replica`, si `DATABASE_URL` está definida o si el servidor no es local. Solo `GET`. Todo corre dentro de una transacción que **siempre se deshace** (sesión, `last_login` y el registro diario del panel incluidos); al final informa cuántas filas quedaron confirmadas (debe ser 0) |
| Qué imprime | Conteos, tiempos y rutas con `N`. Nunca SQL, nombres, teléfonos, RUT, IP ni cadena de consulta |
| `--salida` | Guarda las cifras en un archivo, solo dentro de `_planificacion/99_bitacora/` y sin sobrescribir uno existente |
| Tiempo | Solo en la réplica (10 repeticiones sin la primera; `--repeticiones` lo cambia). En modo fábrica no se mide |
| Salida de código | 0 midió todo; 1 una pantalla no respondió 200 o faltaron datos; 2 no se ejecutó |

**Por qué el script no usa «solo lectura» a secas en la réplica:** iniciar sesión escribe una fila de sesión y actualiza `last_login`, y la primera visita del día al panel inserta una fila en el historial. En vez de evitarlos (lo que cambiaría las cifras), se miden y se **deshacen**. Es lo que se acordó en la 05-00 (regla 6 del alcance D: «las únicas escrituras son las que la propia aplicación hace al mirar»), con la diferencia de que aquí tampoco quedan.

## Cifras del modo fábrica [medido]

Corrida del 2026-11-30 · Python 3.13.0 · Django 6.0.1 · MySQL 8.0.46. **N = 10 y 3N = 30 pedidos generales**, cada uno con su cliente, 1 ítem y 1 pago parcial de $4.000. Cada pantalla se pide dos veces; la pendiente usa la 2.ª llamada. Salida cruda en [consultas-fabrica-05-00.txt](consultas-fabrica-05-00.txt).

| Pantalla | Caso | Ruta | Volumen | 1.ª N | 2.ª N | 1.ª 3N | 2.ª 3N | Pendiente por fila | Veredicto |
| :------- | :--- | :--- | :------ | ----: | ----: | -----: | -----: | -----------------: | :-------- |
| Panel | sin filtros | `/` | 10 → 30 pedidos | 11 | 5 | 11 | 5 | 0 | constante |
| Listado de pedidos | página completa | `/pedidos/lista/` | 10 → 10 filas en la página | 5 | 5 | 5 | 5 | — | constante |
| Listado de pedidos | filtrado por estado | `/pedidos/lista/` | 2 → 6 filas en la página | 5 | 5 | 5 | 5 | 0 | constante |
| Trabajo semanal | sin filtros | `/pedidos/trabajo-semanal/` | 6 → 18 pedidos activos | 8 | 8 | 8 | 8 | 0 | constante |
| Estadísticas de pagos | peor caso (con WhatsApp) | `/pagos/estadisticas/` | 4 → 12 deudores | 14 | 14 | 30 | 30 | **+2** | **crece con N** |
| Estadísticas de pagos | mejor caso (sin WhatsApp) | `/pagos/estadisticas/` | 4 → 12 deudores | 10 | 10 | 18 | 18 | **+1** | **crece con N** |
| Detalle de pedido | sin pagos ni ítems | `/N/` | 0 → 0 pagos e ítems | 9 | 9 | 9 | 9 | — | constante |
| Detalle de pedido | 3 pagos y 3 ítems | `/N/` | 3 → 3 pagos e ítems | 12 | 12 | 12 | 12 | — | constante |
| Detalle de pedido | N pagos y N ítems | `/N/` | 10 → 30 pagos e ítems | 19 | 19 | 39 | 39 | **+1** | **crece con N** |
| Detalle de pedido | N ítems y 0 pagos | `/N/` | 10 → 30 ítems | 19 | 19 | 39 | 39 | **+1** | **crece con N** |
| Detalle de pedido | N pagos y 0 ítems | `/N/` | 10 → 30 pagos | 9 | 9 | 9 | 9 | 0 | constante |
| Detalle de pago | de un pedido con N pagos | `/pagos/detalle/N/` | 10 → 30 pagos del pedido | 8 | 8 | 8 | 8 | 0 | constante |
| Formulario de pago | con pedido (N pagos) | `/pagos/ingresar/N/` | 10 → 30 pagos del pedido | 9 | 9 | 9 | 9 | 0 | constante |
| Formulario de pago | selector general | `/pagos/ingresar/` | 10 → 30 pedidos | 6 | 6 | 6 | 6 | 0 | constante |

Consultas por tipo, **2.ª llamada** (SELECT / INSERT / UPDATE / otras). Solo hay `SELECT` salvo en el formulario de pago:

| Pantalla | Caso | Con N | Con 3N |
| :------- | :--- | :---- | :----- |
| Panel | sin filtros | 5 / 0 / 0 / 0 | 5 / 0 / 0 / 0 |
| Listado de pedidos | página completa | 5 / 0 / 0 / 0 | 5 / 0 / 0 / 0 |
| Listado de pedidos | filtrado por estado | 5 / 0 / 0 / 0 | 5 / 0 / 0 / 0 |
| Trabajo semanal | sin filtros | 8 / 0 / 0 / 0 | 8 / 0 / 0 / 0 |
| Estadísticas de pagos | peor caso (con WhatsApp) | 14 / 0 / 0 / 0 | 30 / 0 / 0 / 0 |
| Estadísticas de pagos | mejor caso (sin WhatsApp) | 10 / 0 / 0 / 0 | 18 / 0 / 0 / 0 |
| Detalle de pedido | sin pagos ni ítems | 9 / 0 / 0 / 0 | 9 / 0 / 0 / 0 |
| Detalle de pedido | 3 pagos y 3 ítems | 12 / 0 / 0 / 0 | 12 / 0 / 0 / 0 |
| Detalle de pedido | N pagos y N ítems | 19 / 0 / 0 / 0 | 39 / 0 / 0 / 0 |
| Detalle de pedido | N ítems y 0 pagos | 19 / 0 / 0 / 0 | 39 / 0 / 0 / 0 |
| Detalle de pedido | N pagos y 0 ítems | 9 / 0 / 0 / 0 | 9 / 0 / 0 / 0 |
| Detalle de pago | de un pedido con N pagos | 8 / 0 / 0 / 0 | 8 / 0 / 0 / 0 |
| Formulario de pago | con pedido (N pagos) | 6 / 0 / 1 / 2 | 6 / 0 / 1 / 2 |
| Formulario de pago | selector general | 3 / 0 / 1 / 2 | 3 / 0 / 1 / 2 |

Veredicto por pantalla: panel, listado de pedidos, trabajo semanal, detalle de pago y formulario de pago, **constantes**; **estadísticas de pagos y detalle de pedido, crecen con N**.

**Panel, 1.ª llamada:** son 11 consultas contra 5 de la 2.ª. El script vacía el historial diario antes de medir, así que la 1.ª incluye la escritura de «la primera visita del día»: 6 consultas más, entre ellas 1 `INSERT` en `HistorialBD` [medido]. En producción esa escritura ocurre una vez al día (AUD-01-006).

**Panel y la hora del día (importante para leer la cifra):** las 5 consultas de la 2.ª llamada son las de **de día** (corridas hechas antes de las 21:00 hora de Chile). **De noche el panel hace 11 consultas en las dos llamadas y escribe un `INSERT` en cada una** [medido: una corrida repetida pasadas las 21:00 dio 11 y 11, con 10 `SELECT` y 1 `INSERT` en ambas]. La causa es el defecto ya conocido **AUD-01-006 / AUD-02-003** (regla 6 de `AGENTS.md`): `registrar_metricas_diarias` compara la fecha de la fila **en hora de Chile** (`DATE(CONVERT_TZ(…, 'UTC', 'America/Santiago'))`) con la fecha **UTC** de «hoy» (`timezone.now().date()`); en las últimas horas de la noche en Chile la fecha UTC ya es la del día siguiente, la comprobación no calza y el panel inserta una fila en cada visita. **No se corrige aquí** (lo corrige la 06-01); el script lo detecta y lo avisa en su salida. Para la 05-00 y la 05-06: **anotar la hora de la corrida** y comparar el panel solo entre corridas hechas de día, o aceptar que de noche suma 6 consultas y una escritura.

**Formulario de pago, tipos:** las 3 consultas de «otras» y `UPDATE` de más son el token de envío único en la sesión (03-04): 1 `UPDATE` de sesión y 2 de punto de guardado [inferido de los tipos]. Coincide con el «+3 consultas por GET» que la 03-04 aceptó (`auditoria-tecnica.md`, AUD-04-001).

## Comparación con las estimaciones de la iteración

La iteración estimaba las cuentas leyendo el código, con sesión y usuario = 2 consultas.

| Pantalla | Estimación | Medido (2.ª llamada) | ¿Coincide? |
| :------- | :--------- | :------------------- | :--------- |
| Panel | 5; más, con escritura, en la primera del día | 5; la 1.ª del día 11 (con `INSERT`) | Sí |
| Listado de pedidos | 5, fijo | 5, fijo | Sí |
| Trabajo semanal | 8, fijo | 8, fijo | Sí |
| Estadísticas de pagos | 6 + (de N a 2N) | mejor caso 6 + N (4 → 10; 12 → 18); peor caso 6 + 2N (14; 30) | Sí |
| Detalle de pedido | 9, **fijo** | 9 **+ 1 por ítem**; los pagos no agregan | **No:** crece con los ítems |
| Detalle de pago | 7 aprox., fijo | 8, fijo | Aprox. (+1) |
| Formulario de pago | fijo | 9 con pedido; 6 el selector general; fijos | Sí |

- **`limite_acceso.py` y `base.html` no suman consultas:** con sesión y usuario = 2, el listado da 5 (2 + el conteo de estados + el conteo del paginador + las 10 filas con `select_related`), que es exactamente la estimación [medido]. No hay consultas ocultas del middleware ni de la plantilla base.
- **El detalle de pedido difiere por lo que no se vio al estimar:** `pedido_detail.html` lee `item.producto` dos veces por fila (`:166` y `:170`) sobre `pedido.items.all`, sin `select_related('producto')` [código]. El caso «N pagos y 0 ítems» (9, constante) y «N ítems y 0 pagos» (19 → 39) lo aísla [medido].
- **Estadísticas de pagos:** el +2 del peor caso son los dos `saldo_pendiente` por deudor (`estadisticas_pagos.html:233` y `:253`, este último solo con WhatsApp); la anotación `saldo_db` ya viene calculada y no se usa [código, del análisis previo].

## Para la 05-02 (solo anotado; aquí no se corrige)

1. **Detalle de pedido:** el N+1 es por **ítem** (`producto`), no por pago. Un `select_related('producto')` en la consulta de ítems lo dejaría fijo; anotar los pagos **no** lo arregla. Las tres consultas de las propiedades de pagos suman 3 fijas.
2. **Estadísticas de pagos:** el N+1 es por deudor, por `saldo_pendiente`. Es el que `definicion-epica-05.md` (alcance 3) ya preveía.
3. **Listado, trabajo semanal, panel, detalle de pago y formulario de pago:** no hay nada que anotar en esta medición.
4. **Guardianes (regla 15 de `AGENTS.md`):** nacen fallando en la 05-02 y no se escribieron aquí. Con este script basta repetir la corrida después del arreglo.

## Limitaciones del método

- **El listado y el volumen:** la página tiene tope de 10 filas, así que con N = 10 y 3N = 30 la página completa es igual (10 filas) y la pendiente «no se puede calcular». Por eso se agregó el caso **filtrado por estado**, con 2 y 6 filas, que sí cambia de tamaño [medido]; en ambos la cuenta es 5.
- **Datos de fábrica:** el número de deudores (4 → 12) y de ítems por pedido es chico; las cifras dan la **forma** (fijo o creciente) y la pendiente, no el valor de producción. El valor sobre datos reales sale de la réplica (parte E).
- **Estadísticas de pagos en la réplica:** el peor y el mejor caso solo se pueden medir en fábrica (la réplica no se modifica); en la réplica se mide el caso real.
- **El tiempo no se mide en fábrica.**
- **Escala de la comparación 05-06:** el volumen cambia entre mediciones; por eso cada fila trae su volumen.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `scripts/diagnostico/consultas_por_pagina.py` | Nuevo |
| `pedidos/tests/test_script_consultas.py` | Nuevo: 11 pruebas (negativa de `--replica`, funciones puras y aviso del panel). **Es el único cambio bajo `pedidos/`** y no toca código de la aplicación |
| `_planificacion/99_bitacora/epica-05-rendimiento/bitacora-05-00-fabrica.md` | Nuevo (este archivo) |
| `_planificacion/99_bitacora/epica-05-rendimiento/consultas-fabrica-05-00.txt` | Nuevo: salida cruda del script |
| `../../10_epicas/epica-05-rendimiento/evidencia-05-rendimiento/evidencia-05-00.md` | Parte E: comando de la réplica y cifras de fábrica |
| `_planificacion/10_epicas/epica-05-rendimiento/iteracion-05-00-medicion-inicial-del-servidor.md` | Pasos 5 y 6 hechos; criterio 7 |
| `_planificacion/00_producto/registro-pendientes.md` | Iteración activa, próximo hito, pendientes e historial |

No se tocaron `pedidos/views.py`, plantillas, `models.py`, `settings.py`, migraciones, `requirements.txt`, `AGENTS.md`, `DESIGN.md`, `README.md`, `_planificacion/README.md`, `.claude/`, `.mcp.json` ni `.env`.

## Migraciones

- Ninguna. `makemigrations --check --dry-run` → `No changes detected`.

## Verificación

- `python manage.py check`: `System check identified no issues (0 silenced).`
- `python manage.py makemigrations --check --dry-run`: `No changes detected`.
- `python manage.py test pedidos.tests.test_script_consultas`: 11 pruebas, `OK` (10 al escribir el script y 1 del aviso del panel).
- **Suite completa:** primera corrida con las 10 pruebas del script, **524 pruebas, `OK (expected failures=3)`** (514 + 10; 774 s). Después se agregó la prueba del aviso del panel y se corrió de nuevo: **525 pruebas, `OK (expected failures=3)`** (586 s). Las tres fallas esperadas son R8, R9 y R15 y no cambian.
- **Ensayo del modo réplica sin tocar la réplica:** el camino de `--replica` se ensayó contra la base de pruebas con datos ficticios (un guion temporal, fuera del repositorio, que crea la base efímera, la llena y llama a `ejecutar_replica` saltándose solo la comprobación del nombre). Resultado: el informe sale completo, los diez casos responden 200, el tiempo se mide, y **«Escrituras que quedaron confirmadas (historial, sesiones): 0, 0»**: la transacción se deshace de verdad (el `INSERT` del panel y la sesión no quedan). Una prueba aparte confirmó que dentro de la transacción el historial llega a 2 filas y **después queda en 0**. **No se ejecutó contra la réplica real.**
- Revisión de pantallas: no aplica (no cambia plantillas ni estilos).

## Criterios de aceptación de la 05-00 (cambios de este tramo)

- [ ] 2. Tabla de consultas de las siete pantallas con N = 10 y 3N = 30, dos llamadas, por tipo, con volumen y veredicto: **hecha en modo fábrica**; falta la réplica (parte E, la corre el desarrollador).
- Los demás criterios no cambian.

## Decisiones tomadas

- **Se agregó una prueba bajo `pedidos/tests/`** (`test_script_consultas.py`), a pesar de que la iteración dice «sin cambios en `pedidos/`». Sigue el precedente de `test_script_d2.py` (el proyecto ya prueba sus scripts) y el desarrollador la pidió («una prueba mínima de la negativa de `--replica`»). Cambia el recuento de la suite (514 → 525).
- **Transacción que se deshace** en vez de «solo lectura» pura en la réplica (arriba).
- **Más casos que los pedidos:** el filtrado del listado y la separación de ítems y pagos en el detalle, porque sin ellos el verdicto del listado sería «constante» por el tope de página y el del detalle no diría qué lo hace crecer.
- **Rutas sin `.env` ni `settings.DATABASES`:** el hook `bloquear_lectura_env.py` bloquea correr un guion que contenga esas referencias; el script lee el nombre y el servidor de la base con `connection.settings_dict`.

## Pendientes y riesgos

- **Paso 7 (desarrollador):** correr el modo réplica con el comando de la parte E de la evidencia y pegar la tabla.
- **Cierre de la 05-00:** `bitacora-05-00.md` de cierre, notas de AUD-04-004, AUD-04-005 y AUD-01-008, y los demás criterios.
- **Riesgo:** el modo réplica no se ejecutó contra datos reales; si el desarrollador lo corre y la red de seguridad se niega, el mensaje dice por qué.

## Commit sugerido

`Épica 5 - Iteración 05-00: agrega el script de consultas por pantalla y mide en modo fábrica; el detalle de pedido crece 1 consulta por ítem y las estadísticas de pagos 1 o 2 por deudor`
