# Evidencia 05-03 · Índices de base de datos (medición en la réplica)

- **Para:** el desarrollador. El agente no ejecuta `mysql` ni entra a la réplica (`../../../../AGENTS.md`, sección 6).
- **Qué se despliega:** **nada.** Cierre «cero índices, documentado» (D1 = A). Sin migración, sin etiqueta, sin Reload.
- **Retroceso:** no aplica (producción sigue en `v5.2-consultas-por-fila`).
- **Privacidad:** solo planes, conteos, tamaños y tiempos; ningún dato de clientes.

## Pasos (hechos por el desarrollador el 2026-12-01)

1. Guardar el SQL de la sección 6 de [bitacora-05-03-analisis](../../../99_bitacora/epica-05-rendimiento/bitacora-05-03-analisis.md) fuera del repositorio y correrlo contra `manzagrafica_replica`.
2. Repetir los `EXPLAIN ANALYZE` de los candidatos 7 veces, para separar el efecto del caché frío.
3. Entregar planes, filas, tiempos y tamaños.

## Lo informado [consola, réplica, MySQL 8.0.46, 1.049 pedidos]

| Dato | Valor |
| :--- | :---- |
| Índices de `pedidos_pedido` | `PRIMARY`, FK `cliente_id`, FK `creado_por_id`; nada sobre `fecha_solicitud`, `estado` ni `fecha_entrega` |
| Tamaño de `pedidos_pedido` | 1.552 KB de datos · 96 KB de índices |
| Plan de todos los candidatos | `Table scan` de 1.049 filas con `Filter` y `Sort` |
| 1.ª medición (ms) | C1 30 · C2 3,4 · C5a 6,7 · C5b 4,3 · C5c 5,3 · control C6 1,9 · control C9 0,5 |
| Repetición: mediana de las corridas 3 a 7 de 7 (ms) | C1 1,34 · C2 1,62 · C5a 1,57 · C5b 1,90 · C5c 1,58 |
| Máximo de cualquier corrida repetida | 2,16 ms |
| C1, corrida 1 de la repetición (caché frío) | 6,14 ms |
| Páginas en la réplica (05-02) | listado 12 ms · trabajo semanal 23 ms |

**Salvedad [inferido, no probado]:** la 1.ª medición se infló por caché frío y por el costo de cronometrar cada fila que agrega `EXPLAIN ANALYZE`. Se usa la mediana de la repetición.

**No informado:** tamaños de las demás tablas, conteos de cotizaciones, productos e historial, y el plan exacto de C9 (si muestra `convert_tz`). No cambian el veredicto.
