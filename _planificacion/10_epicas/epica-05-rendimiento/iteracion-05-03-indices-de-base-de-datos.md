# Iteración 05-03 · Índices de base de datos

- **Épica:** 05 · Rendimiento del servidor
- **Estado:** ~~**Pendiente (redactada el 2026-12-01; decisiones D1 a D7 abiertas, `PENDIENTE_DESARROLLADOR`).** No se ejecuta hasta que el desarrollador resuelva las decisiones, entregue las cifras de la parte A de la réplica y lo indique.~~ **Terminada (2026-12-01) · «cero índices, documentado» (D1 = A).** Ningún candidato llega a 5 ms en la réplica (mediana de 1,34 a 1,90 ms) [consola]. Sin código, migración, etiqueta ni despliegue; retroceso no aplica. Cierre: [bitacora-05-03-cierre](../../99_bitacora/epica-05-rendimiento/bitacora-05-03-cierre.md); [evidencia-05-03](evidencia-05-rendimiento/evidencia-05-03.md). Análisis: [bitacora-05-03-analisis](../../99_bitacora/epica-05-rendimiento/bitacora-05-03-analisis.md).
- **Origen:** subfase 5.3 del plan («No indexar por reflejo», `plan-de-trabajo.md:461-468`) y alcance 4 de la épica [doc]. **Ningún hallazgo AUD** pide un índice [doc, búsqueda de «índice» en `auditoria-tecnica.md`].
- **Tipo:** medición primero; cambio de esquema **solo si** un candidato cumple el criterio medible (Clase 2, aditiva). **Cero cambios en lo que ve el usuario.**
- **Depende de:** 05-02 Terminada (2026-12-01, `v5.2-consultas-por-fila`) [doc]. **La 05-06 depende de esta.**
- **Versión estable vigente y destino de retroceso:** `v5.2-consultas-por-fila` [doc].
- **RDA relacionadas:** RDA-004 (disco escaso, 512 MiB compartidos con MySQL), RDA-007 (un despliegue, un propósito), RDA-014 (05-04 y 05-05 no se reasignan; algo separado de aquí sería la 05-07), RDA-021 (día 0 y retroceso, sin esperas), RDA-022 (gravedad: no hay hallazgo que corregir aquí).
- **Hallazgos que toca:** ninguno. **No toca** AUD-01-006 ni AUD-02-003 ni AUD-02-007 (filtros de fecha con zona horaria; 06-01), aunque bloquean dos candidatos (ver la tabla).
- **Cambio de esquema:** **depende de D1.** Si ningún candidato cumple: ninguno («cero índices, documentado»). Si alguno cumple: una migración `0013_…` con `AddIndex`, **Clase 2**, con `sqlmigrate` copiado en la bitácora (`AGENTS.md`, regla 8.1), **respaldo previo obligatorio** y ensayo en la réplica con la duración medida.
- **Respaldo, etiqueta y despliegue:** **si cero índices:** sin código, sin etiqueta y sin despliegue (como la 05-00). **Si hay índice:** respaldo previo `VÁLIDO` obligatorio (`respaldo.md`), etiqueta propuesta `v5.3-indices` (`PENDIENTE_DESARROLLADOR`, D6), un Reload, día 0. **Retroceso:** `v5.2-consultas-por-fila` (`retroceso.md`, caso 2: basta con volver el código; revertir el índice con `migrate pedidos 0012` es opcional y va **antes** del checkout).
- **Archivos que tocará la ejecución:** **si cero índices:** solo `_planificacion/`. **Si hay índice:** `pedidos/models.py` (solo `Meta.indexes` del modelo afectado), `pedidos/migrations/0013_….py` (nuevo, **con consulta previa**, `AGENTS.md` sección 6), una prueba nueva en `pedidos/tests/` y `_planificacion/`. **Sin** `views.py`, plantillas, `settings.py` ni `requirements.txt`.

## Objetivo

Decidir con números, consulta por consulta, si alguna consulta frecuente de la aplicación gana algo con un índice. El resultado puede ser **ningún índice**: es un cierre válido si queda documentado con la medición que lo sostiene (D1).

## Hipótesis a probar (no se da por hecha)

Con ≈ 1.049 pedidos y 1.268 pagos [consola, réplica 05-00], las pantallas responden en la réplica entre **9 y 43 ms** (el selector general de pago, 109 ms, es dibujo de 1.049 opciones, no base de datos) [consola, `consultas-replica-05-02.txt`]. Una tabla de ≈ 1.000 filas cabe entera en memoria y MySQL la recorre en muy poco tiempo [inferido]. **Hipótesis:** ninguna consulta de la aplicación pasa una fracción relevante del tiempo de su página buscando filas, así que **ningún índice se justifica hoy**.

**Cómo se refuta:** si `EXPLAIN ANALYZE` en la réplica muestra que una consulta candidata recorre la tabla completa (`Table scan`) u ordena en memoria (`Sort`) **y** su tiempo real supera el umbral de D2. Si se refuta para un candidato, ese candidato pasa al ensayo con índice; si no, queda descartado con su cifra.

## Conceptos clave

**Qué es un índice.** Una copia ordenada de una o más columnas con un puntero a la fila. Si la consulta filtra u ordena por esas columnas, MySQL salta directo a las filas que sirven en vez de leer la tabla completa. **Costo:** cada `INSERT` o `UPDATE` de esa columna también actualiza el índice, y el índice ocupa disco (en InnoDB, mínimo una página de 16 KB) [inferido; el tamaño real se mide en la parte A].

**Por qué «no indexar por reflejo».** Con 1.000 filas, leer la tabla entera puede costar menos de un milisegundo; MySQL incluso puede **ignorar** el índice si estima que recorrer la tabla es más barato. Un índice que nadie usa solo cuesta disco y escrituras.

**Índices que ya existen sin escribirlos.** Toda clave primaria (`id`), toda clave foránea (`cliente_id`, `pedido_id`…) y todo campo `unique=True` tiene índice en MySQL. Por eso `get_object_or_404(..., pk=pk)` o `pedido.pagos.all()` ya están cubiertos.

**`EXPLAIN` y `EXPLAIN ANALYZE`.** `EXPLAIN` muestra el plan sin ejecutar: `type: ALL` = tabla completa; `Using filesort` = ordena en memoria; `key` = el índice que usa. `EXPLAIN ANALYZE` (MySQL 8) **ejecuta** la consulta y da filas y tiempo reales. Ninguno muestra datos de clientes: solo el plan.

```sql
-- Ejemplo (no es código del proyecto): el plan dice si ordena toda la tabla
EXPLAIN ANALYZE SELECT * FROM pedidos_pedido ORDER BY fecha_solicitud DESC LIMIT 10;
-- -> Limit: 10 row(s)  (actual time=0.9..0.9 rows=10)
--     -> Sort: fecha_solicitud DESC, limit input to 10 row(s)  (rows=1049)
--         -> Table scan on pedidos_pedido  (actual time=0.05..0.6 rows=1049)
```

**Por qué `__date` impide el índice.** Con `USE_TZ`, `fecha_registro__date=hoy` se traduce a `DATE(CONVERT_TZ(fecha_registro, 'UTC', 'America/Santiago')) = …`: MySQL tiene que convertir **cada fila** antes de comparar, y un índice sobre `fecha_registro` no sirve. Un rango de instantes (`__gte` y `__lt`, regla 8.6) sí lo usa. Corregirlo es la 06-01 (AUD-01-006), no esta iteración.

**Índice en `Meta.indexes` con nombre.** Como `RegistroEvento` (`models.py:359-362`): `models.Index(fields=['-fecha_solicitud'], name='pedido_fsolicitud_idx')`. El nombre fijo hace que la migración y el retroceso sean predecibles (D4).

## Tabla de candidatos [código salvo donde se indique]

Peticiones: ventana 2026-10-28 a 2026-11-30 [doc, `linea-base-produccion.md`, sección 10]. «Uso del índice»: lo que se espera del plan [inferido]; **se confirma con la parte A**.

| # | Consulta concreta (Django) | Pantalla | Peticiones (05-00) | Índice que ya existe | ¿La consulta lo usa hoy? | Veredicto previo |
| :- | :------------------------- | :------- | :----------------- | :------------------- | :----------------------- | :--------------- |
| C1 | `Pedido.objects.select_related('cliente').order_by('-fecha_solicitud')[:10]` (`views.py:466-482`, orden por defecto) | Listado de pedidos | **893** (la segunda vista más usada) | Ninguno en `fecha_solicitud` | No: tabla completa + ordenar ≈ 1.049 filas [inferido] | **Candidato principal** (índice en `fecha_solicitud`) |
| C2 | Igual a C1 con `.filter(estado=…)` (`views.py:485-487`) | Listado filtrado | No medido: la línea base **no guarda la cadena de consulta** | Ninguno en `estado` | No | Candidato débil: uso desconocido (aviso 7). Compuesto `(estado, fecha_solicitud)` |
| C3 | `cliente__nombre__icontains` / `cliente__telefono__icontains` (`views.py:490-495`) | Búsqueda del listado | No medido | — | No, y **ningún índice B-tree sirve** para `LIKE '%x%'` | **Descartado** por diseño |
| C4 | `Pedido.objects.aggregate(Count… filter=Q(estado=…))` (`views.py:450-455`) | Listado (tarjetas) | 893 | — | Cuenta la tabla completa | **Descartado**: un conteo de toda la tabla la recorre siempre [inferido] |
| C5 | `activos.filter(fecha_entrega__lt / __range / __gt …).order_by('fecha_entrega')`, `activos = exclude(estado='TERMINADO')` (`views.py:788-817`) | Trabajo semanal | **146** | Ninguno en `fecha_entrega` ni `estado` | No [inferido]: `estado <> …` no es un filtro de igualdad | Candidato secundario (`fecha_entrega` o `(estado, fecha_entrega)`); 44 activos de 1.049 |
| C6 | `Pedido.objects.aggregate(criticos=…, urgentes=…, mes_actual=…)` (`views.py:109-127`) | Panel | 81 | — | Tabla completa (un `aggregate` con varios filtros condicionales) | **Descartado** [inferido]: un índice no evita leer todo para seis conteos distintos |
| C7 | `Pedido.objects.filter(fecha_solicitud__gte=inicio_mes)` y `__range` del mes anterior (`views.py:579-585`); `fecha_solicitud__year` (`:612`, Django lo traduce a rango: usa índice) + `TruncMonth` (convierte por fila en el `SELECT`, AUD-02-007) | Estadísticas de pedidos | **No informado** (no es una de las siete pantallas) | Ninguno | No | Se beneficia de C1 si se crea; **no justifica uno propio** sin uso medido |
| C8 | `Pago.objects.filter(fecha__gte=inicio_mes).aggregate(Sum('monto'))` (`views.py:1782`) | Estadísticas de pagos | **1** | `pedido_id` (FK), no `fecha` | No | **Descartado** por uso (1 petición) |
| C9 | `HistorialBD.objects.filter(fecha_registro__date=hoy).exists()` (`utils.py:322`, en **cada** visita al panel) | Panel | 81 | Ninguno | **No puede**: `__date` con zona horaria (AUD-01-006, 06-01) | **Bloqueado**: un índice no se usaría hasta la 06-01; tabla ≈ 187 filas (2026-10-20) [doc] |
| C10 | `HistorialBD.objects.order_by('fecha_registro')` (`views.py:1454`, `:1486`) | Estadísticas de BD | No informado | Ninguno | No | **Descartado**: tabla de ≈ 200 filas [doc] |
| C11 | `Cotizacion.objects.order_by('-created_at')`, `Producto.objects.order_by('-fecha_ingreso')` (`views.py:845`, `:1135`) | Listados de cotizaciones y productos | No informado | Ninguno | No | Sin datos de uso ni de volumen: **se mide el volumen en la parte A**; sin uso medido no se justifica |
| C12 | `pedido.pagos.all()` con `ordering = ['-fecha']` (`models.py:118`) | Detalle de pedido y de pago | 971 + 3 | `pedido_id` (FK) | **Sí**: busca por `pedido_id`; ordena ≤ 3 filas [consola, máximo de pagos por pedido] | Cubierto |
| C13 | `get_object_or_404(…, pk=pk)` (todas las vistas de detalle y edición) | Detalle de pedido y otras | 971 y más | PK | Sí | Cubierto |
| C14 | `Pago…order_by('-id')` (`views.py:1572`), selector `order_by('-id')` (`forms.py:160`) | Listado de pagos, formulario de pago | 88 (formulario) | PK | Sí (recorre la PK al revés) [inferido] | Cubierto |
| C15 | `RegistroEvento.objects.filter(momento__lt=limite).delete()` (`eventos.py:74`) | Purga | — | `evento_momento_idx` y `evento_tipo_momento_idx` (0007) | Sí [inferido] | Cubierto (la «Fase 1» del plan ya está indexada) |
| C16 | `User.objects.filter(username=…)` (`senales.py:25`, `:45`); `Cotizacion.folio`, `SecuenciaFolio.nombre` | Acceso, cotizaciones | — | `unique` de Django y de 0010/0012 | Sí | Cubierto |
| C17 | `Cliente.objects.annotate(Count('pedido'))` (`views.py:156-158`, `:688-705`) | Panel, listado de clientes | 81 | `cliente_id` (FK) | Sí (agrupa por la FK) [inferido] | Cubierto |

**Script `scripts/diagnostico/consultas_por_pagina.py` [código]:** sus filtros (`estado='TERMINADO'`, `valor_venta__gt=F('pagado')`, `exclude(estado='TERMINADO')`, `order_by('-n_pagos')`, `:243-511`) solo eligen pedidos de muestra para medir; corren en local y no son tráfico de producción. **No justifican índices.**

**Qué queda para medir:** C1 (principal), C2 y C5 (secundarios) y, como control, C6 y C9 (para dejar escrito por qué no). El resto se descarta con la tabla.

## Decisiones pendientes del desarrollador (`PENDIENTE_DESARROLLADOR`)

| # | Tema | Opciones | Recomendada |
| :- | :--- | :------- | :---------- |
| D1 | Cierre válido | **A.** «Cero índices, documentado» es un cierre válido si ningún candidato cumple D2; se crean solo los que cumplan. **B.** Se crea al menos C1 aunque no cumpla, «por crecimiento». **C.** C1 + C2 + C5 juntos | **A.** Es lo que pide el plan («se justifica cada uno con una consulta concreta»); B y C indexan por reflejo y gastan disco (RDA-004). El alcance 4 se precisa con esta decisión (aviso 3) |
| D2 | Umbral que justifica un índice (en la réplica, `EXPLAIN ANALYZE`) | **A.** Tiempo real de la consulta ≥ **5 ms** **y** filas examinadas ≥ 10 veces las devueltas. **B.** Tiempo de la consulta ≥ **20 %** del tiempo de su página (tabla de la réplica de la 05-02). **C.** Cualquier `Table scan` + `Sort` en una pantalla de las tres vistas | **A + B** (las dos): A evita indexar consultas que ya son instantáneas; B evita indexar algo que no se notaría en la página. C es «por reflejo» |
| D3 | Dónde se mide | **A.** Solo la réplica (MySQL 8.0 igual, 1.049 pedidos frente a 1.051 en producción el 2026-11-27 [doc]). **B.** Réplica y, si un candidato queda al borde, `EXPLAIN` (sin `ANALYZE`) en producción | **A**, y B solo si D2 queda a menos de un 20 % del umbral. La consola de PythonAnywhere gasta CPU de la cuota (RDA-004) |
| D4 | Forma del índice, si hay | **A.** `Meta.indexes` con nombre explícito, como `RegistroEvento`. **B.** `db_index=True` en el campo | **A.** Nombre fijo, visible en `models.py` y en `SHOW INDEX`; permite compuestos |
| D5 | Crecimiento futuro | **A.** No se indexa por proyección; se deja escrito el disparador para revisar ~~(por ejemplo, 10.000 pedidos o p95 del listado > 1 s fuera de arranques)~~ **(corrección del cierre, 2026-12-01: esas cifras eran inventadas; el disparador es repetir el SQL del análisis y aplicar los umbrales de D2)** en la 13-03. **B.** Se mide en fábrica con 10.000 pedidos y se decide con eso | **A.** Con ≈ 1.000 pedidos y su ritmo actual, 10.000 está lejos [inferido; el ritmo no se ha medido]. B agrega trabajo sin decisión que tomar hoy |
| D6 | Etiqueta y despliegue | Si cero índices: sin etiqueta ni despliegue (como la 05-00). Si hay índice: `v5.3-indices` u otra | La que elija el desarrollador |
| D7 | C9 (`HistorialBD`, `__date`) | **A.** Fuera: va con la 06-01 (AUD-01-006). **B.** Se corrige aquí el filtro y se indexa | **A.** Corregir el filtro es otro propósito (RDA-007) y la tabla tiene ≈ 200 filas |

## Pasos de ejecución (en orden; suponen D1 = A, D2 = A + B, D3 = A, D4 = A, D5 = A, D7 = A)

**Parte A · medición en la réplica (la ejecuta el desarrollador; solo lectura).**

1. **El desarrollador corre** los comandos de la sección 6 de [bitacora-05-03-analisis](../../99_bitacora/epica-05-rendimiento/bitacora-05-03-analisis.md): tamaño de tablas e índices, `SHOW INDEX` de las tablas de `pedidos` y `EXPLAIN ANALYZE` de C1, C2, C5, C6 y C9, y entrega **solo** el plan, filas y tiempos. *Por qué:* el agente no ejecuta `mysql` sin consulta (`AGENTS.md`, sección 6) y el encargo es solo lectura.
2. **El agente compara** cada tiempo con D2 (umbral absoluto y fracción de la página de la tabla de la réplica de la 05-02) y escribe el veredicto por candidato en la bitácora de ejecución. *Por qué:* criterio medible, no opinión.
3. **Si ningún candidato cumple:** se cierra con «cero índices, documentado» (criterios 1, 2 y 7); se salta a la parte C. **Fin de la iteración, sin despliegue.**

**Parte B · solo si un candidato cumple (con consulta previa para la migración).**

4. **Prueba primero** (`pedidos/tests/test_indices.py`, nueva): comprueba que el índice existe con el nombre de D4 (por ejemplo, con `connection.introspection.get_constraints(cursor, 'pedidos_pedido')`). **Falla hoy** (no existe) y pasa después. Además, `assertNumQueries` del listado sigue en **5** antes y después: un índice no cambia el número de consultas (regla 8.12). *Por qué:* regla 8.15; protege que nadie borre el índice sin querer.
5. **Modelo:** `Meta.indexes` en el modelo afectado. **Consultar al desarrollador** y luego `makemigrations pedidos` → `0013_…`. `sqlmigrate pedidos 0013` debe mostrar **solo** `CREATE INDEX …`; si aparece `ALTER TABLE … MODIFY` u otra cosa, **detenerse** (regla 8.1). El SQL se copia en la bitácora.
6. **Ensayo en la réplica (lo corre el desarrollador):** respaldo de la réplica, `migrate pedidos 0013` medido con `Measure-Command`, repetir el `EXPLAIN ANALYZE` del candidato («después»), `SHOW INDEX` y tamaño del índice; luego `migrate pedidos 0012` (prueba del retroceso) y de nuevo `0013`. *Por qué:* `plan-de-trabajo.md`, 5.3, «ensayar cada creación contra la réplica midiendo la duración».
7. **Verificación** (`AGENTS.md`, sección 10, paso 5): `test pedidos` en verde salvo R8 y R9; `check`; `makemigrations --check --dry-run` sin cambios; sin revisión visual (no cambia ninguna pantalla).
8. **Evidencia de producción** (`evidencia-05-rendimiento/evidencia-05-03.md`, se crea solo en este caso): respaldo previo `VÁLIDO`, etiqueta, checkout, `migrate --plan` con **solo** la 0013, `migrate`, un Reload, `error.log` sin errores nuevos, el listado abre. Opcional (D3): `SHOW INDEX FROM pedidos_pedido` en producción.

**Parte C · cierre documental.**

9. Bitácora de ejecución, notas en la épica (alcance 4) y en el registro. Si hubo índice: `linea-base-produccion.md` con el tamaño del índice.

## Qué se aprende

- A leer un plan de MySQL (`Table scan`, `Sort`, `Index scan`) y a medir antes de crear.
- Que un índice puede no servir: con tablas chicas, o con filtros que transforman la columna (`__date`, `LIKE '%x%'`).
- Que «no hacer nada, con la medición escrita» es una decisión técnica tan válida como crear un índice.

## Criterios de cierre (medibles)

| # | Criterio |
| :- | :------- |
| 1 | Tabla de candidatos con, por cada uno medido (C1, C2, C5, C6, C9): plan (`Table scan`/`Index scan`/`Sort`), filas examinadas, filas devueltas y tiempo real de `EXPLAIN ANALYZE` en la réplica, y veredicto contra D2 |
| 2 | Tamaño de las tablas e índices de `pedidos` en la réplica, antes (y después si hay índice), en KB [consola] |
| 3 | **Si hay índice:** `sqlmigrate` copiado, solo `CREATE INDEX`, **Clase 2**; duración de la creación en la réplica (`Measure-Command`); `EXPLAIN ANALYZE` después con el índice en `key` y menos filas examinadas; retroceso `0013 → 0012 → 0013` ensayado |
| 4 | **Si hay índice:** prueba nueva falla antes y pasa después; el número de consultas del listado no cambia (5) |
| 5 | `test pedidos` en verde salvo R8 y R9 (2 fallas esperadas); `check` sin errores; `makemigrations --check --dry-run` sin cambios; `git diff --stat` sin `settings.py`, `requirements.txt`, vistas ni plantillas |
| 6 | **Si hay índice:** día 0 con respaldo previo `VÁLIDO`, `migrate --plan` solo con la 0013, un `Starting uWSGI`, 0 errores nuevos [consola] |
| 7 | **Si cero índices:** la bitácora deja la medición que lo sostiene y el disparador de revisión (D5); sin cambios en `pedidos/` (`git diff --stat`) |
| 8 | Alcance 4 de la épica y registro alineados con D1 |

## Resultado del cierre (2026-12-01)

Decisiones aplicadas: D1 = A y D2 = A + B [dicho]; D3 = A (solo réplica), D4 y D6 sin efecto (no hay índice), D5 = A y D7 = A.

| # | Resultado |
| :- | :-------- |
| 1 | **Cumple.** C1, C2 y C5a/b/c: `Table scan` de 1.049 filas con `Filter` y `Sort`; mediana de 1,34 a 1,90 ms (máximo 2,16) [consola]; veredicto: ninguno llega a 5 ms. C6 (1,9 ms) y C9 (0,5 ms) medidos como control, una vez |
| 2 | **Cumple en parte.** `pedidos_pedido`: 1.552 KB de datos y 96 KB de índices [consola]; las demás tablas no se informaron y no cambian el veredicto. «Después» no aplica |
| 3 | **No aplica:** sin índice, sin migración |
| 4 | **No aplica:** sin índice, sin prueba nueva |
| 5 | **Cumple:** ningún archivo de `pedidos/`, `settings.py` ni `requirements.txt` cambió; sin cambios que verificar con `test`, `check` ni `makemigrations` (la iteración solo tocó `_planificacion/`) |
| 6 | **No aplica:** sin despliegue |
| 7 | **Cumple:** medición en [bitacora-05-03-cierre](../../99_bitacora/epica-05-rendimiento/bitacora-05-03-cierre.md) y disparador de revisión (D5) anotado para la 13-03 |
| 8 | **Cumple:** alcance 4 de la épica y registro alineados con D1 |

## Regresiones

- Ninguna regresión de `test_regresiones.py` cambia: R8 y R9 (AUD-02-003, fechas) siguen en fallo esperado; los índices no tocan las fechas.
- Vigilar: que `makemigrations --check` no detecte cambios fuera del índice; que el orden del listado siga igual (un índice no cambia el resultado, solo el camino).

## Riesgos

- **Indexar sin ganancia:** el índice ocupa disco y frena un poco cada `INSERT`/`UPDATE` de pedidos sin acelerar nada visible. Lo evita D2.
- **MySQL ignora el índice:** con tablas chicas el optimizador puede preferir la tabla completa; por eso el criterio 3 exige ver el índice en `key` **después**.
- **Bloqueo durante la creación:** en MySQL 8 `CREATE INDEX` sobre InnoDB es en línea (sin bloquear lecturas ni escrituras) y con ≈ 1.000 filas debería tardar menos de un segundo [inferido]; el ensayo lo mide.
- **Fechas en UTC (AUD-02-003):** los límites «hoy» e «inicio de mes» de C5, C6 y C7 se calculan mal entre las 21:00 y las 24:00 de Chile; el índice no lo arregla ni lo empeora (06-01).

## Reversión

- **Cero índices:** nada que revertir.
- **Con índice:** `retroceso.md`, **caso 2** (Clase 2): basta con volver a `v5.2-consultas-por-fila` y un Reload; el código anterior ignora el índice. Si estorba (disco), **primero** `python manage.py migrate pedidos 0012` con el código nuevo todavía en su lugar, **después** el checkout de `v5.2-consultas-por-fila` y el Reload.

## Qué NO incluye

- Corregir `__date`, `__year`, `TruncMonth` ni «hoy» en UTC (AUD-01-006, AUD-02-003, AUD-02-007; 06-01).
- AUD-05-036 (`item.producto`, Épica 14) y la escala del selector general de pago (observación de la 05-00).
- La medición final (05-06) y cualquier cambio de vistas o plantillas.
