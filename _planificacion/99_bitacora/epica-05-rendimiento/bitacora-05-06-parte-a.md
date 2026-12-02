# Bitácora 05-06 · Parte A (réplica)

- **Fecha:** 2026-12-01 (hora de Chile)
- **Agente:** Claude Code (Opus 5.5)
- **Estado al terminar:** **05-06 `En curso`.** Parte A informada; parte B (producción) pendiente.
- **Complementa a:** [bitacora-05-06](bitacora-05-06.md), que ya se entregó y **no se edita** (`_planificacion/README.md`, 5.4). Donde difieran, vale esta.
- **Alcance:** solo documentos de `_planificacion/`. Sin código, pruebas, suite, migraciones, commit ni etiqueta.
- **Rótulos:** [consola] salida que corrió el desarrollador en su PC; [dicho] dato del desarrollador sin salida; [inferido] conclusión del agente.

## 1. Qué se leyó y qué no

Leído: `consultas-replica-05-06.txt` completo, la parte A de `evidencia-05-06.md` y, ya leídos en esta sesión, `consultas-replica-05-02.txt`, `consultas-replica-05-00.txt` y `bitacora-05-06.md`. **No se pudo ver:** el tamaño del archivo (3.680 bytes) ni que esté sin commitear: el permiso para `git status` se denegó; los dos datos son [dicho].

## 2. Datos [consola]

Corrida del 2026-12-01 a las 22:29:24, `v14.5-abono-edicion-3-g41f1327`, `DATABASE_URL` no definida, `DB_NAME=manzagrafica_replica`. Volumen: 1.049 pedidos (44 activos), 1.268 pagos, 49 deudores, **igual a la 05-00 y a la 05-02**. Escrituras confirmadas: 0 y 0. La tabla por pantalla está en `evidencia-05-06.md`, A1.

## 3. Lectura

- **Coincidencias:** las consultas de la 2.ª llamada son **iguales al cierre de la 05-02** en el detalle de pedido (6 / 7 / 10), el listado (5), el trabajo semanal (8), las estadísticas de pagos (6), el detalle de pago (6) y el formulario de pago (7 con pedido y 6 sin pedido). Es lo esperado, porque la 14-06 no toca esas pantallas [inferido].
- **Panel: no comparable (corrida de noche).** 11 en la 2.ª llamada, por la escritura duplicada de AUD-01-006 y AUD-02-003; de día cuesta 5. Repetirlo de día (09:00 a 20:00) es **opcional** y no se da por hecho.
- **Límite de los ms:** con las mismas consultas, los tiempos fueron mayores que en la 05-02 (listado 32 frente a 12 ms, trabajo semanal 58 frente a 23, estadísticas 56 frente a 43) [consola]; probablemente por la carga de la máquina [inferido]. No se concluye mejora ni empeoramiento con ellos; el tiempo del criterio se compara en producción (parte B).

## 4. Avisos

1. **La corrida fue de noche (22:29)**, contra D5 («de día»). Solo afecta al panel; las demás pantallas no dependen de la hora.
2. **El encabezado del archivo dice «iteración 05-00»:** es el título fijo que imprime el script, no un error de la corrida. Se anota para no confundir el archivo con el de la 05-00 (el nombre y la fecha sí son de la 05-06).
3. **Las consultas «después» ya coinciden con lo esperado** para D1 = B: el detalle de pedido baja (9 / 10 / 13 → 6 / 7 / 10) y el listado y el trabajo semanal se mantienen (5 y 8). El veredicto por vista queda para el cierre, con la parte B.

## 5. Qué falta

- **Desarrollador:** commitear `consultas-replica-05-06.txt`; parte B una sola vez entre el 2026-12-08 y el 2026-12-13; renovar la web app antes del 2026-12-13; si quiere, repetir el panel de día.
- **Agente, con la parte B:** tablas de tiempo y 499, veredicto por vista y cierre.
