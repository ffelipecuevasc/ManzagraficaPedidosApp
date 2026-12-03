# Bitácora · Cierre de la Épica 05 · Rendimiento del servidor

- **Fecha:** 2026-12-03 (hora de Chile)
- **Agente:** Claude Code (Opus 5.5)
- **Estado final:** **Terminada** (cierre documental, decisión D9 del desarrollador): **criterio de término cumplido en consultas, no demostrado en tiempos.**
- **Alcance:** solo archivos `.md` de `_planificacion/`. Sin código, pruebas, migraciones, commit, etiqueta ni despliegue. Sin traspaso a la épica siguiente.
- **Rótulos:** [consola] salida leída por el desarrollador (réplica o PythonAnywhere) y registrada en evidencias; [doc] verificado en documentos del repositorio; [cálculo] aritmética del agente; [inferido] conclusión del agente sin medición propia.

## Resumen

La Épica 05 se cierra con seis iteraciones Terminadas (05-00, 05-01, 05-02, 05-03, 05-07 y 05-06); los números 05-04 y 05-05 no se usan (RDA-014). Producción corre `v14.5-abono-edicion` [consola, 05-06]. La épica redujo el número de consultas en las pantallas que intervino, de forma medida y repetible. **No demostró una reducción del tiempo de respuesta del servidor** en las tres vistas del criterio, y la tasa de 499 queda no concluyente.

## Recorrido por iteración [doc]

| Iteración | Qué hizo | Resultado | Etiqueta |
| :-- | :-- | :-- | :-- |
| 05-00 · Medición inicial | Fijó las tres vistas (detalle de pedido, listado, trabajo semanal) y siete pantallas; script `consultas_por_pagina.py` (fábrica y réplica) | Línea base: 3.518 peticiones, 16 × 499 (0,45 %), 35 arranques (22 con clic, 13 solos); estadísticas de pagos 104 consultas | Sin despliegue |
| 05-01 · Arranque en frío | Línea `aplicacion_lista` en `ready()`; inventario de importaciones; `arranque-en-frio.md` | Día 0: `aplicacion_lista=0.33s`, `ready_in=2s` [consola]; AUD-05-032 acotado, no resuelto | `v5.1-arranque-medido` |
| 05-02 · Consultas por fila | `con_saldos` en cuatro pantallas; redondeo de `porcentaje_pagado` por excepción a RDA-007 | Réplica: estadísticas 104 → 6, detalle de pedido −3, detalle de pago 8 → 6, formulario 9 → 7 [consola] | `v5.2-consultas-por-fila` |
| 05-03 · Índices | Revisó 17 consultas, 3 candidatas | Cero índices (candidatos de 1,34 a 1,90 ms, bajo 5 ms) [consola] | Sin despliegue |
| 05-07 · PDF de cotización | Midió la generación en la réplica y en producción | Primera descarga del proceso 6,30 s frente a 1,82 s en caliente [consola]; AUD-05-033 acotado | Sin despliegue |
| 05-06 · Medición final | Repitió la medición (réplica y producción) | Ventana ≈ 1,71 días, 457 peticiones, 3 × 499; D8 (listado) y D9 (cierre) | Sin despliegue (D2 = A) |

## Resultados frente al criterio de término (D9)

**Cumplido y medido: consultas por vista** (deterministas) [consola]:

| Pantalla | 05-00 | 05-06 |
| :-- | --: | --: |
| Detalle de pedido (sin pagos / más pagos / más ítems) | 9 / 10 / 13 | 6 / 7 / 10 |
| Estadísticas de pagos (solo en la réplica) | 104 | 6 |
| Detalle de pago | 8 | 6 |
| Formulario de pago con pedido | 9 | 7 |
| Listado (sin intervenir) | 5 | 5 |
| Trabajo semanal (sin intervenir) | 8 | 8 |

**No demostrado: tiempo de respuesta del servidor en las tres vistas** (mediana de respuestas 200) [consola]:

- Detalle de pedido: 0,114 → 0,111 s (n 136). No se presenta como mejora.
- Listado: 0,105 → 0,154 s (n 105). **Diferencia observada, no concluyente** (D8). Causas posibles, todas [inferido]: la primera petición tras una inactividad (1,112 s), el reintento dentro del arranque suelto, las comprobaciones del desarrollador en los días 0, la carga de la plataforma.
- Trabajo semanal: 0,145 → 0,120 s (n 21). Sin código intervenido: sin mejora medida atribuible a la épica.

**Tasa de 499:** 3 de 457 (0,66 % [cálculo]) frente a 16 de 3.518 (0,45 %). Menos de 20 eventos: **no concluyente**. Que el 499 del listado venga del arranque suelto del 2026-12-02 es [inferido].

## Límites

1. La ventana de la 05-06 (≈ 1,71 días, ≈ 268 peticiones por día [cálculo]) no es equivalente a la línea base (34 días, ≈ 103 por día).
2. Estadísticas de pagos, detalle de pago y formulario sin pedido no tuvieron peticiones en la ventana: su reducción consta solo en la réplica.
3. Panel no comparable (corridas de consultas nocturnas; n 9 en producción).
4. La ventana de la 05-00 ya no se puede releer completa: `access.log` empieza el 2026-11-01.
5. No se agregan esperas ni lecturas nuevas (RDA-021); la tendencia pasa a la 13-03, opcional.

## Lecciones

- **Medir antes de intervenir funcionó:** la 05-00 desmintió la premisa «desconexiones concentradas en el listado» y movió el esfuerzo a donde estaba el N+1 (estadísticas de pagos), que casi no tiene tráfico.
- **Las consultas son la cifra confiable; el tiempo de producción no lo es con ventanas cortas.** Con un solo worker, hibernación y plataforma compartida, una mediana de un día y medio cambia más por arranques y mezcla de uso que por el código [inferido].
- **Un criterio que pide reducción donde no se interviene no se puede cumplir** (aviso 5 de la 05-03): conviene escribir criterios por vista intervenida desde la definición.
- **Anotar la hora exacta de cada lectura** y separar banner UTC de prefijo Chile evitó errores de ventana (D6).

## Pendientes y reparto

- **A la Épica 14 (RDA-022):** AUD-05-033, AUD-05-034 y AUD-05-036.
- **AUD-05-035:** sigue propuesto «no verificable», sin cerrar.
- **Candidato sin número del PDF:** idea sin iteración; necesita RDA propia.
- **Menores abiertos:** `revisar_volcado_d2.py` no se corrió sobre el respaldo de la 05-01 (`CUMPLE D2` no consta) [doc]; sin explicar: la diferencia del registro de despliegues del 2026-11-19 (7 a 27 s frente a `ready in` ≤ 3 s) y el `GET` al listado de 56,8 s del 2026-11-23 [doc].
- **AUD-05-032 (Media):** acotado y documentado en la 05-01, sigue Abierto; su destino tras el cierre no está decidido (ver avisos).

## Etiqueta de Git

La Épica 04 **no** creó una etiqueta propia de cierre: solo las de cada iteración desplegada [doc, `bitacora-04-cierre-epica.md`]. Este cierre tampoco propone una; si el desarrollador quiere una, lo decide él.

## Avisos (contradicciones detectadas, sin resolver)

1. **Criterio 8 de la 05-06** decía «si todo cumple, la Épica 05 pasa a `Terminada`». La épica se cierra con el criterio no demostrado en tiempos: es la decisión D9 del desarrollador, como el cierre de la Épica 04 con una casilla sin marcar.
2. **Nota del cierre de la 05-06** en la definición («D1 = B se cumple con salvedad para el listado») se lee más fuerte que D9 («no demostrado en tiempos»). Vale D9; la nota queda como registro.
3. **AUD-05-033** tenía destino Épica 05 por excepción a RDA-022 (05-07, D3). Con la épica cerrada, vuelve a la regla general (Épica 14). No contradice la RDA, pero cambia una decisión anterior.
4. **AUD-05-032 es Media** y RDA-022 manda las Media a la Épica 14; estaba en la 05-01 por excepción. No se movió aquí porque el encargo no lo nombra: `PENDIENTE_DESARROLLADOR`.
5. **Alcance 1 de la definición** (desconexiones «por ruta» con `Broken pipe` y `SIGPIPE` por ruta): `server.log` solo da conteos por día; la atribución por ruta salió de los 499 de `access.log`.

## Qué no se pudo verificar

- `aplicacion_lista`, `ready_in` y clic de los tres arranques de la ventana de la 05-06; la hora exacta de la lectura (≈ 10:10 UTC, inferida).
- Los commits de `v5.1-arranque-medido` y `v5.2-consultas-por-fila`: no se revisaron en este cierre.

## Archivos creados o modificados

| Archivo | Cambio |
| :-- | :-- |
| `10_epicas/epica-05-rendimiento/definicion-epica-05.md` | Estado «Terminada (2026-12-03)», fila de la 05-06, criterio de término marcado (D9), «Resumen de cierre y resultados» |
| `00_producto/registro-pendientes.md` | Épica 05 Terminada, reparto de pendientes, historial |
| `00_producto/auditoria-tecnica.md` | Destinos de AUD-05-033, 034 y 036; nota de cierre |
| Esta bitácora | Nueva |
