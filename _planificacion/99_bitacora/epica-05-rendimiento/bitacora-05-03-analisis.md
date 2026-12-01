# Bitácora 05-03 · Análisis previo: índices de base de datos

- **Fecha:** 2026-12-01 (hora de Chile)
- **Agente:** Claude Code (Opus 5.5)
- **Estado:** análisis y redacción, **solo documentos**. Sin código, pruebas, migraciones (no se ejecutó `makemigrations` ni `migrate`), commit, etiqueta ni despliegue. No se consultó producción ni la réplica; no se leyó ningún respaldo ni `.env`.
- **Rótulos:** **[doc]** escrito en un documento del repositorio; **[consola]** cifra que el desarrollador o el script de la 05-00 o la 05-02 entregaron (el agente no la volvió a medir); **[código]** leído hoy por el agente; **[inferido]** conclusión del agente, no comprobada.
- **Privacidad:** solo conteos, tamaños y tiempos; sin datos de clientes.
- **Resultado:** [iteracion-05-03](../../10_epicas/epica-05-rendimiento/iteracion-05-03-indices-de-base-de-datos.md) redactada, **Pendiente**, con D1 a D7 abiertas y la parte A (medición en la réplica) para el desarrollador.

## 1. Qué se leyó y qué no

**Leído:** `AGENTS.md` (sección 6, sección 8 reglas 1, 6, 12, 15 y 16); `definicion-epica-05.md` completa (alcance 4); `plan-de-trabajo.md`, 5.3 (`:461-468`) y 5.6; `iteracion-05-02` completa (formato); `bitacora-05-02-cierre` (secciones 1 a 4) y el encabezado de `bitacora-05-02-analisis`; `bitacora-05-00-replica` y `bitacora-05-00-fabrica` (tablas, por búsqueda); `consultas-replica-05-02.txt` completo; `linea-base-produccion.md`, sección 10 (peticiones y tiempos por ruta); `decisiones.md`: RDA-004, RDA-007, RDA-021 y RDA-022 (decisión y tabla de gravedad), RDA-014 (contexto y decisión); `registro-pendientes.md` (iteración activa, próximo hito, fila 05-03); `auditoria-tecnica.md`: AUD-01-006, AUD-02-003, AUD-02-007 y búsqueda de «índice»; `retroceso.md` (secciones 1 a 3, casos 1 y 2); `despliegue.md` (lista de comprobación, puntos 3 a 5, y paso de `migrate --plan`, por búsqueda); `replica-local.md` (forma de los comandos `docker compose exec`, por búsqueda).

**Código:** `pedidos/models.py` (campos, `Meta`, `RegistroEvento.Meta.indexes`), todos los `filter`, `exclude`, `order_by` y búsquedas de fecha de `pedidos/views.py`; además `pedidos/consultas.py`, `utils.py:312-339`, `eventos.py:74`, `forms.py:160`, `senales.py:25` y `:45`; `pedidos/migrations/` (índices declarados: 0007 y `unique` de 0010 y 0012); filtros de `scripts/diagnostico/consultas_por_pagina.py`; `settings.py` solo `TIME_ZONE` y `USE_TZ` (líneas 243 y 247, con búsqueda).

**No leído o no visto:**

- `bitacora-05-00-fabrica` y `-replica` completas: solo sus tablas y conclusiones por búsqueda.
- `despliegue.md` y `retroceso.md` completos: solo las secciones citadas.
- RDA-014 completa (tabla de equivalencias no leída entera).
- `pedidos/limite_acceso.py`: la búsqueda recursiva quedó bloqueada por el hook de `.env` y no se repitió; según la 05-00 no suma consultas [doc, `bitacora-05-00-fabrica`, línea 96].
- **Las tablas de Django** (`auth_user`, `django_session`, `django_admin_log`): no se revisaron; sus índices vienen de Django [inferido].
- **Ningún plan de MySQL**: todos los «usa / no usa el índice» son **[inferido]** hasta la parte A.
- **Volumen** de cotizaciones, productos e historial en la réplica: **No informado** (el historial tenía 187 filas el 2026-10-20 en producción [doc]).
- **Peticiones** de estadísticas de pedidos, listados de cotizaciones, productos y clientes: **No informado** (la línea base cuenta solo las siete pantallas y algunas acciones).

## 2. Verificación en el código [código, 2026-12-01]

**Índices que existen hoy, según modelos y migraciones:** PK de cada tabla; FK `Pedido.cliente_id`, `Pedido.creado_por_id`, `Pago.pedido_id`, `Pago.registrado_por_id`, `ItemPedido.pedido_id` y `producto_id`, `ItemCotizacion.cotizacion_id` y `producto_id`, `Cotizacion.cliente_id`, `RegistroEvento.usuario_id`; `unique` en `Cotizacion.folio` (0012) y `SecuenciaFolio.nombre` (0010); `RegistroEvento`: `evento_momento_idx` (`momento`) y `evento_tipo_momento_idx` (`tipo`, `momento`) (0007). **Ninguno** en `Pedido.estado`, `fecha_solicitud`, `fecha_entrega`, `Pago.fecha`, `HistorialBD.fecha_registro`, `Cotizacion.created_at` ni `Producto.fecha_ingreso`. `Cliente.rut` no es único, a propósito (14-04, D1) [código, `models.py:12-16`].

**Filtros que impiden un índice [código]:**

| Lugar | Filtro | Por qué |
| :---- | :----- | :------ |
| `utils.py:322` (cada visita al panel) | `fecha_registro__date=hoy` | Convierte la zona horaria fila por fila (AUD-01-006, 06-01) |
| `views.py:612-614` | `fecha_solicitud__year` + `TruncMonth` | `__year` se traduce a rango (sí usa índice); `TruncMonth` convierte por fila, pero solo en el `SELECT`/`GROUP BY` (AUD-02-007) |
| `views.py:490-495` | `__icontains` | `LIKE '%x%'` no usa un B-tree |
| `views.py:84`, `:782`, `:1772`; `utils.py:319` | `timezone.now().date()` y `now().replace(day=1…)` | No impiden el índice, pero calculan el día en UTC (AUD-02-003, 06-01) |

La tabla completa candidato → consulta → pantalla → peticiones → índice existente → uso está en la iteración, sección «Tabla de candidatos». **Resumen:** de 17 consultas revisadas, 6 ya están cubiertas (PK, FK o `unique`), 7 se descartan sin medir (uso nulo o desconocido, conteo de toda la tabla, `LIKE`, tabla chica, bloqueo por `__date`) y **quedan 3 para medir** (C1 listado por fecha de solicitud, C2 listado por estado, C5 trabajo semanal por fecha de entrega), más 2 de control (C6, C9).

## 3. Hipótesis (no se da por hecha)

**Datos [consola]:** réplica con 1.049 pedidos (44 activos) y 1.268 pagos; tiempos por página tras la 05-02: listado 12 ms, trabajo semanal 23, estadísticas de pagos 43, panel 13 (2.ª llamada), detalle de pedido 10 a 14, detalle de pago 9, formulario con pedido 11; el selector general 109 ms por dibujar 1.049 opciones. Producción: medianas de 0,105 a 0,145 s en las tres vistas, y **ninguna** respuesta de más de 2 s fuera de arranques solos [doc, línea base, sección 10].

**Hipótesis [inferido]:** recorrer y ordenar ≈ 1.000 filas en memoria cuesta poco frente al tiempo de la página; **ningún índice se justifica hoy**, y «cero índices, documentado» sería el cierre. **No se afirma:** lo decide la parte A con D2.

**Correcciones al encargo:** «1.300 pagos» es **1.268** [consola, réplica 05-00]; «12 a 43 ms» es **9 a 43 ms** si se cuentan todas las pantallas salvo el selector general [consola, `consultas-replica-05-02.txt`].

## 4. Avisos (contradicciones o tensiones; no se resuelven aquí)

1. **Plan 5.3 pide indexar «fecha de registro del historial»** (`plan-de-trabajo.md:465`), pero la única consulta que filtra por ella usa `__date` (`utils.py:322`) y **no usaría el índice** hasta que la 06-01 la cambie a rango (AUD-01-006); la tabla tiene ≈ 200 filas. Ver D7.
2. **Plan 5.3 pide indexar «las fechas de los registros creados en la Fase 1»:** `RegistroEvento` ya tiene `momento` y `(tipo, momento)` desde la 0007. No hay nada que agregar.
3. **Alcance 4 de la épica** («índices justificados uno por uno… ensayados en la réplica») y el plan («cambio de Clase 2, autorizado») suponen que habrá al menos un índice. **«Cero índices» no está escrito como cierre válido.** D1 lo decide; si se elige A, el alcance 4 se precisa.
4. **«Clase 2, autorizado» (plan) frente a `AGENTS.md`, sección 6:** la clase está autorizada, pero `makemigrations` y `migrate` siguen pidiendo **consulta previa**. No es contradicción de fondo; la iteración pide la consulta en el paso 5.
5. **Criterio de término de la épica:** exige una reducción del `response-time` en las tres vistas frente a la 05-00. Si la 05-03 cierra sin índices, el listado y el trabajo semanal no reciben ninguna mejora en toda la épica (la 05-02 no los tocó) [doc, cierre 05-02, sección 1]; la 05-06 tendría que explicarlo o la épica precisar su criterio. **No es tarea de la 05-03 resolverlo**, pero conviene saberlo antes de la 05-06.
6. **Regla 8.12** pide «el número de consultas antes y después» en toda optimización. Un índice **no cambia** el número de consultas; la métrica útil es el plan y el tiempo de `EXPLAIN ANALYZE`. La iteración registra ambas (el número debe quedar igual: 5 en el listado).
7. **La línea base no guarda la cadena de consulta** (`linea-base-produccion.md:171`): no se sabe cuántas de las 893 visitas al listado usaron otro orden, un filtro de estado o búsqueda. C2 no se puede justificar por uso con los datos actuales.
8. **Fechas en UTC (AUD-02-003)** en C5, C6 y C7: el índice no las corrige. Mezclar la corrección rompería RDA-007; queda en la 06-01.
9. **Plan 5.3 dice que la creación «debería ser instantánea»:** coherente con el volumen, pero es [inferido]; el paso 6 lo mide.

## 5. Decisiones abiertas (resumen; detalle en la iteración)

| # | Tema | Recomendada |
| :- | :--- | :---------- |
| D1 | Cierre válido | **A.** «Cero índices, documentado» vale si ningún candidato cumple D2 |
| D2 | Umbral | **A + B:** consulta ≥ 5 ms **y** ≥ 10× filas examinadas/devueltas, **y** ≥ 20 % del tiempo de su página en la réplica |
| D3 | Dónde se mide | **A.** Solo réplica; producción solo si un candidato queda al borde |
| D4 | Forma del índice | **A.** `Meta.indexes` con nombre |
| D5 | Crecimiento | **A.** Sin índices por proyección; disparador de revisión en la 13-03 |
| D6 | Etiqueta | Sin etiqueta si cero índices; si hay índice, `v5.3-indices` (`PENDIENTE_DESARROLLADOR`) |
| D7 | `HistorialBD` y `__date` | **A.** Fuera, con la 06-01 |

## 6. Comandos para el desarrollador (solo lectura, réplica)

**No modifican nada:** `SELECT` sobre `information_schema` y `EXPLAIN ANALYZE` de `SELECT` (ejecuta la consulta pero **no imprime filas**, solo el plan). No se piden datos de clientes. Las fechas son las que calcula hoy el código (en UTC, AUD-02-003); se fijan para que antes y después sean comparables.

**Paso 1.** Guarda este texto como `indices-05-03.sql` **fuera del repositorio** (por ejemplo, en `$env:TEMP`):

```sql
-- 05-03 · solo lectura · réplica
SELECT DATABASE() AS base, @@version AS version;

-- A1. Tamaño de tablas e índices (KB)
SELECT table_name, table_rows,
       ROUND(data_length/1024) AS datos_kb, ROUND(index_length/1024) AS indices_kb
FROM information_schema.tables
WHERE table_schema = DATABASE()
ORDER BY data_length + index_length DESC;

-- A2. Índices actuales de las tablas de la aplicación
SELECT table_name, index_name, non_unique,
       GROUP_CONCAT(column_name ORDER BY seq_in_index) AS columnas
FROM information_schema.statistics
WHERE table_schema = DATABASE() AND table_name LIKE 'pedidos%'
GROUP BY table_name, index_name, non_unique
ORDER BY table_name, index_name;

-- A3. Conteos
SELECT (SELECT COUNT(*) FROM pedidos_pedido) AS pedidos,
       (SELECT COUNT(*) FROM pedidos_pago) AS pagos,
       (SELECT COUNT(*) FROM pedidos_historialbd) AS historial,
       (SELECT COUNT(*) FROM pedidos_cotizacion) AS cotizaciones,
       (SELECT COUNT(*) FROM pedidos_producto) AS productos;

-- C1. Listado, orden por defecto (893 peticiones)
EXPLAIN ANALYZE SELECT p.*, c.* FROM pedidos_pedido p
  INNER JOIN pedidos_cliente c ON c.id = p.cliente_id
  ORDER BY p.fecha_solicitud DESC LIMIT 10;

-- C2. Listado filtrado por estado
EXPLAIN ANALYZE SELECT p.*, c.* FROM pedidos_pedido p
  INNER JOIN pedidos_cliente c ON c.id = p.cliente_id
  WHERE p.estado = 'PENDIENTE'
  ORDER BY p.fecha_solicitud DESC LIMIT 10;

-- C5. Trabajo semanal (tres consultas)
EXPLAIN ANALYZE SELECT p.*, c.* FROM pedidos_pedido p
  INNER JOIN pedidos_cliente c ON c.id = p.cliente_id
  WHERE NOT (p.estado = 'TERMINADO') AND p.fecha_entrega < '2026-12-01'
  ORDER BY p.fecha_entrega;
EXPLAIN ANALYZE SELECT p.*, c.* FROM pedidos_pedido p
  INNER JOIN pedidos_cliente c ON c.id = p.cliente_id
  WHERE NOT (p.estado = 'TERMINADO') AND p.fecha_entrega BETWEEN '2026-12-01' AND '2026-12-08'
  ORDER BY p.fecha_entrega;
EXPLAIN ANALYZE SELECT p.*, c.* FROM pedidos_pedido p
  INNER JOIN pedidos_cliente c ON c.id = p.cliente_id
  WHERE NOT (p.estado = 'TERMINADO') AND p.fecha_entrega > '2026-12-08'
  ORDER BY p.fecha_entrega;

-- C6. Panel (control: se espera tabla completa)
EXPLAIN ANALYZE SELECT
  COUNT(CASE WHEN NOT (estado = 'TERMINADO') AND fecha_entrega < '2026-12-01' THEN id END),
  COUNT(CASE WHEN fecha_solicitud >= '2026-12-01 00:00:00' THEN id END)
FROM pedidos_pedido;

-- C9. Historial del panel (control: __date)
EXPLAIN ANALYZE SELECT 1 FROM pedidos_historialbd
  WHERE DATE(CONVERT_TZ(fecha_registro, 'UTC', 'America/Santiago')) = '2026-12-01' LIMIT 1;
```

**Paso 2.** En PowerShell, desde la raíz del proyecto, con el contenedor encendido:

```powershell
Get-Content -Raw "$env:TEMP\indices-05-03.sql" | docker compose exec -T db sh -c 'exec mysql -uroot -p"$MYSQL_ROOT_PASSWORD" -t manzagrafica_replica'
```

**Qué entregar:** la salida completa (solo trae planes, nombres de tablas e índices, conteos y tamaños). De cada `EXPLAIN ANALYZE`, lo que importa es: si dice `Table scan` o `Index scan`/`Index range scan`, si hay `Sort`, `rows=` y `actual time=` de la línea de arriba. Si `C9` devuelve un plan con `Filter: (cast(convert_tz…` sobre `Table scan`, se confirma el aviso 1.

**Si hace falta producción (D3 = B, solo si un candidato queda al borde):** lo mismo pero `EXPLAIN` **sin** `ANALYZE` (no ejecuta la consulta) y solo C1 y C5, en la consola MySQL de PythonAnywhere. **No lo corras sin que la parte A lo pida.**

## 7. Qué sigue

1. El desarrollador resuelve D1 a D7 y corre la sección 6.
2. Con las cifras, el agente escribe el veredicto por candidato y, si alguno cumple, pide consulta para la migración (iteración, parte B). Si ninguno cumple, la iteración se cierra sin despliegue.
3. Antes de la 05-06: decidir cómo se lee el criterio de término de la épica si el listado y el trabajo semanal no reciben cambios (aviso 5).
