# Bitácora 05-06 · Ejecución local (parte local y lectura preparada)

- **Fecha:** 2026-12-01, de 21:30 a 22:00 aprox. (hora de Chile)
- **Agente:** Claude Code (Opus 5.5)
- **Estado al terminar:** **05-06 `En curso`.** No se cierra: faltan la réplica de día y la lectura de producción.
- **Alcance:** documentos de `_planificacion/` y una sección de `docs/operacion/arranque-en-frio.md`. **Sin código de la aplicación, sin script nuevo en el repositorio, sin pruebas nuevas, sin migración, commit, etiqueta ni despliegue.**
- **Rótulos:** [local] medido o probado por el agente en su equipo; [código] leído en el repositorio; [doc] leído en un documento; [dicho] dicho por el desarrollador; [inferido] conclusión no comprobada.

## 1. Qué se leyó y qué no

Leído: la iteración 05-06, `bitacora-05-06-analisis.md`, la línea 6 del registro y, de `evidencia-14-06.md`, solo las líneas con hora, `Starting uWSGI` y `error.log` (encabezado, partes de día 0, E y F por búsqueda). **No leído:** el resto de `evidencia-14-06.md`, el cierre de la 14-06 y la iteración 14-07 completa.

## 2. Aviso 1: ¿la 14-06 toca alguna de las siete pantallas? [local, código]

`git diff --stat v5.2-consultas-por-fila v14.5-abono-edicion -- pedidos/ PedidosApp/ requirements.txt`:

```
 pedidos/forms.py                           |  13 ++
 pedidos/static/pedidos/js/index.js         |  12 ++
 pedidos/templates/pedidos/pedido_form.html |  63 ++++++++--
 pedidos/tests/test_abono_edicion.py        | 190 +++++++++++++++++++++++++++++
 pedidos/tests/test_regresiones.py          |   2 +
 pedidos/tests/test_script_tiempo_pdf.py    | 136 +++++++++++++++++++++
 pedidos/views.py                           |  24 +++-
 7 files changed, 425 insertions(+), 15 deletions(-)
```

En `views.py` cambian solo `crear_pedido` y `editar_pedido`; en `forms.py`, la clase nueva `PedidoEdicionForm`; la plantilla es `pedido_form.html` (crear y editar). **Ninguna de las siete pantallas cambia en el servidor.** `index.js` cambia, pero es un estático: no entra en `response-time` [inferido]. Con D3, la ventana «después» parte del despliegue de la 05-02: **14:11:37 Chile = 17:11:37 UTC**.

**Hora 20:14:07 de la 14-06:** `evidencia-14-06.md` la da en hora de Chile (23:14:07 UTC) [doc]. Como pidió el desarrollador, la zona queda **por confirmar** con el banner (evidencia, B0).

## 3. D5: réplica — no se corrió

A las 21:40 de Chile (00:40 UTC del 2026-12-02) [local, reloj del equipo] era de noche: D5 pide «de día», y de noche el panel escribe dos veces y cambia su cifra (AUD-02-003; lo mostró la corrida de la 05-00). **No se corrió y no se comprobó el volumen de la réplica.** El comando exacto queda en la parte A de la evidencia: si el volumen no es 1.049 pedidos, se detiene. Las tablas «después» quedan **Pendiente**.

## 4. Filtro de fecha UTC y comandos de producción [local]

Probados con GNU Awk 5.0.0 en Git Bash, con registros **inventados** (IP de documentación, nombre y teléfono falsos en la cadena de consulta, ids falsos) en la carpeta temporal del agente, no en el repositorio.

| Prueba | Resultado |
| :----- | :-------- |
| `access_desde`: activo + `.1` + `.2.gz`, orden por `ls -tr` | 7 de 7 líneas esperadas, en orden cronológico |
| Borde de la ventana (1 s antes y justo en `DESDE_UTC`) | Excluye la anterior, incluye la del borde |
| Cambio de mes y de año (`Dec` → `Jan`) | Correcto |
| Privacidad: IPv4, IPv6, `?q=…` con nombre y teléfono | **0 IP, 0 `?`, 0 texto de consulta** en la salida |
| Ids anidados (`/cotizaciones/12/34/pdf/`) | `/cotizaciones/N/N/pdf/` |
| Línea basura | Descartada |
| `pantalla` con 25 respuestas del listado | Mediana 0,130 y p95 0,240, iguales al cálculo a mano; con n < 20 imprime `no_comparable` (D4) |
| `TOTAL` | 31, sin estáticos (B1 de la 05-00) |
| Banner frente a prefijo en `server.log` (rotado y `.gz`, con IP y `pid` falsos) | 2 arranques; solo prefijo y `banner_utc`; 0 IP ni `pid` |

Una corrida falló al principio por la prueba, no por el filtro: el archivo rotado tenía una fecha de modificación posterior al activo (`touch` en hora local), y `ls -tr` lo puso al final. Corregida la fecha, salió en orden.

**Límite:** el formato real de la línea de `access.log` **no consta** en ningún documento (A2 de la 05-00 no se informó). El filtro usa los mismos patrones que los comandos de la 05-00 que funcionaron en el servidor; la evidencia pide mirar 3 líneas antes de seguir. No consta si el `awk` del servidor es el mismo; los comandos no usan extensiones de GNU.

**Por qué no hay script en `scripts/diagnostico/`:** la iteración no lo define; los comandos se ejecutan en la consola de PythonAnywhere y quedan en la evidencia, como en la 05-00. Sin código nuevo no se corrió la suite (sigue en 547 pruebas, `OK (expected failures=2)`, según la 05-07).

## 5. `docs/operacion/arranque-en-frio.md`

Se agregó solo un párrafo al final de la advertencia de la sección 2.3: prefijo en hora de Chile, banner y `access.log` en UTC, 3 horas de diferencia en noviembre y diciembre (05-07), y queda abierto si hay segundos de diferencia (B0). Nada más cambió.

## 6. AUD-05-035: propuesta «no verificable» (sin cerrar)

Los registros que vio la 05-07 empezaban el 2026-11-01 [doc]; si B4 confirma que el registro más antiguo es posterior al 2026-10-27, los dos arranques de ese día ya no se pueden leer. **Propuesta:** pasar AUD-05-035 a «no verificable», con la fecha de B4 como prueba. La decide el desarrollador; `auditoria-tecnica.md` no cambia.

## 7. Avisos

1. **Producción corre `v14.5-abono-edicion`**, no `v5.2` (registro, línea 6); la 14-06 no toca las siete pantallas (sección 2), así que la ventana no cambia.
2. **D7 contra la recomendación:** si la 14-07 despliega antes de la lectura y toca alguna de las siete pantallas, parte la ventana. La 14-07 se describe como conciliación «de solo lectura» [doc, registro]: puede que no despliegue nada.
3. **La réplica no se corrió** (noche). El encargo pedía hacerlo hoy; D5 pide de día. Gana D5.
4. **«Mismo volumen» sin comprobar** hasta que corra la parte A.
5. **Renovar la web app antes del 2026-12-13**; la lectura cae en ese mismo rango.

## 8. Qué falta

- **Desarrollador, de día:** parte A (réplica) de la evidencia.
- **Desarrollador, una vez entre el 2026-12-08 y el 2026-12-13:** parte B (B0 a B5) y renovar la web app.
- **Agente, con esas cifras:** tablas «después», veredicto por vista (D1 = B), criterio de término precisado en la definición, línea base, AUD-04-004, registro y cierre.
