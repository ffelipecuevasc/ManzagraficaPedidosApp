# Evidencia 05-02 · Consultas por fila en plantillas (pasos de producción)

- **Para:** el desarrollador. El agente no accede a PythonAnywhere (`../../../../AGENTS.md`, sección 6).
- **Qué se despliega:** `../../../../pedidos/consultas.py` (nuevo), `views.py`, cuatro plantillas y `porcentaje_pagado` en `models.py`. **Sin migración.** Dos propósitos por excepción a RDA-007 (D3 = C): retroceso **todo-o-nada**.
- **Etiqueta propuesta:** `v5.2-consultas-por-fila` (`PENDIENTE_DESARROLLADOR`). **Retroceso:** `v5.1-arranque-medido`.
- **Privacidad:** informa solo «sí/no», horas y conteos; ningún monto, nombre ni teléfono.

## Antes (en local)

1. Commit y etiqueta anotada (`../../../../docs/operacion/despliegue.md`).
2. **Anota, antes de desplegar**, en la aplicación en producción: el número de deudores que muestra estadísticas de pagos y si el saldo de **un** pedido (el que elijas) coincide entre su detalle, el detalle de uno de sus pagos y «Ingresar pago». No copies la cifra aquí: solo compárala después.

## Día 0 en PythonAnywhere

3. Respaldo previo, si lo decides (sin migración; mismo criterio que la 05-01).
4. `git fetch --tags` y `git checkout v5.2-consultas-por-fila`; `git describe --tags --exact-match` debe responder esa etiqueta.
5. `python manage.py migrate --plan` → «No planned migration operations».
6. **Un** Reload. En `server.log`: un `Starting uWSGI`, su `ready in` y una `aplicacion_lista`.
7. Abre, con tu usuario: estadísticas de pagos, el detalle del pedido del paso 2, el detalle de uno de sus pagos e «Ingresar pago» de ese pedido. Confirma: sin error 500, **mismo número de deudores y mismos saldos que en el paso 2**.
8. `error.log` y `server.log` sin errores nuevos desde el Reload.

## Qué informar al agente

| Dato | Formato |
| :--- | :------ |
| Etiqueta y commit | `v5.2-…` (`hash`) |
| Respaldo previo | Nombre y `VÁLIDO` N de N, o «sin respaldo» |
| Hora del Reload, `ready in`, `aplicacion_lista` | Hora de Chile y cifras |
| Pantallas del paso 7 | Sí/no por pantalla; «mismas cifras: sí/no» |
| Errores nuevos | 0 o el texto del error sin datos personales |

## Respuesta del desarrollador (2026-12-01; hora de Chile salvo UTC)

| Dato | Valor | Fuente |
| :--- | :---- | :----- |
| Etiqueta y commit | `v5.2-consultas-por-fila` (`815a250`), publicada | [consola] |
| Suite local sobre la etiqueta | 538 pruebas, `OK (expected failures=2)` (R8 y R9); `check` y `makemigrations` sin cambios | [consola] |
| Diff `v5.1…v5.2` | Sin `../../../../requirements.txt`, migraciones, estáticos, `settings.py` ni `admin.py` | [consola] |
| Respaldo previo | `respaldo_01-12-2026_14-05-14.sql`, 1.615.359 bytes, SHA-256 `15AE45C8CA26…ECAB0`, `VÁLIDO` 20 de 20, código 0; a las 14:05 con `v5.1` activo, antes del checkout de las 14:08. `CUMPLE D2`: **no consta** (no se corrió `revisar_volcado_d2.py`) | [consola] |
| `git describe` | Antes `v5.1-arranque-medido`, después `v5.2-consultas-por-fila`; árbol limpio | [consola] |
| `migrate --plan` / `check --deploy` | Sin operaciones (más `mysql.W002`) / solo W005 y W021 | [consola] |
| Reload | Un `Starting uWSGI` a las 14:11:37 (`DESDE_CL` 14:10:23) | [consola] |
| Arranque | `aplicacion_lista=0.60s`, `ready_in=2s`, una de cada una. Frente a 0,33 s de la 05-01: ruido de arranque; con dos datos no hay tendencia | [consola]; lectura [inferido] |
| Pantallas | Estadísticas de pagos, detalle de pedido, detalle de pago e «Ingresar pago»: sin 500 y mismas cifras que antes del Reload. «Editar pago»: **no consta** | [dicho] |
| Errores | Conteos a las 17:13:41 y 17:26:37 UTC: 0 y 0; `error.log` sin entradas después de las 17:11:37 UTC (la última, 17:05:16 UTC, rotación de un respaldo antiguo, antes del Reload) | [consola]; el segundo conteo, ≈ 15 min después de usar las pantallas [inferido] |
| Réplica (1.049 pedidos, 49 deudores) | Ver la tabla de [bitacora-05-02-cierre](../../../99_bitacora/epica-05-rendimiento/bitacora-05-02-cierre.md) | [consola] |
| Revisión visual en la réplica | Cuatro pantallas, escritorio y 360 px: sin error y sin cambio visual | [dicho] |

**Resultado: correcto, sin retroceso.** Retroceso siguiente: `v5.2-consultas-por-fila`.

## Si algo falla

`git checkout v5.1-arranque-medido` y **un** Reload (`retroceso.md`, caso 1). Deshace los dos propósitos (saldos anotados y `porcentaje_pagado`). Sin datos que revertir.
