# Bitácora 05-06 · Cierre (parte B, producción)

- **Fecha:** 2026-12-03 (hora de Chile)
- **Agente:** Claude Code (Opus 5.5)
- **Estado al terminar:** **05-06 `Terminada`**, sin despliegue, sin etiqueta y sin respaldo (D2 = A). **La Épica 05 no se cierra aquí** y no se hace el traspaso: lo decide el desarrollador.
- **Complementa a:** [bitacora-05-06-analisis](bitacora-05-06-analisis.md), [bitacora-05-06](bitacora-05-06.md) y [bitacora-05-06-parte-a](bitacora-05-06-parte-a.md), que ya se entregaron y **no se editan** (`_planificacion/README.md`, 5.4). Donde difieran, vale esta.
- **Alcance:** solo documentos de `_planificacion/`. Sin código, pruebas, suite, migraciones, commit ni etiqueta.
- **Rótulos:** [consola] salida que el desarrollador leyó en PythonAnywhere y entregó resumida (el agente no vio las líneas); [dicho] dato del desarrollador sin salida; [cálculo] aritmética del agente sobre cifras [consola]; [inferido] conclusión del agente.

## 1. Datos de la lectura [consola salvo donde se indique]

- **Versión:** `v14.5-abono-edicion`. La 14-07 no desplegó antes de la lectura (D7 no parte la ventana).
- **Hora de la lectura:** ≈ 10:10 UTC del 2026-12-03 (≈ 07:10 de Chile) [inferido]. Fue al día siguiente de lo previsto (2026-12-02, cierre del día laboral).
- **Ventana:** desde 17:11:35 UTC del 2026-12-01 (banner del arranque de la 05-02, D3) hasta la lectura: **≈ 1,71 días** [cálculo].
- **Arranques (prefijo Chile / banner UTC):** 12-01 14:11:37 / 17:11:35 (05-02) · 12-01 20:14:07 / 23:14:06 (14-06) · **12-02 10:22:15 / 13:22:13 (suelto, sin despliegue)**. El prefijo de `server.log` va 3 h detrás del banner y 1 a 2 s después [cálculo]: confirma la zona de cada uno (D6). `aplicacion_lista`, `ready_in` y clic de recarga: **no informado**.
- **Peticiones:** 457, con 3 respuestas 499 (2 × `GET /pedidos/nuevo/`, 1 × `GET /pedidos/lista/`).
- **Mayores de 2 s:** `POST /accounts/login/` 302 de 2,036 s (12-01 23:16:02 UTC, AUD-05-034); `GET /pedidos/lista/` 499 de 8,276 s (12-02 13:22:15 UTC) y 200 de 6,905 s (13:22:16 UTC). Los dos del listado caen 2 a 3 s después del banner del arranque suelto [cálculo].
- **`server.log`, 2026-12-02:** `broken_pipe=3`, `sigpipe=3`, `write_error=3`. n < 20: no concluyente.
- **Registros más antiguos:** `server.log` 2026-01-14 02:35:55 (Chile); `access.log` 2026-11-01 18:24:22 UTC.
- **CPU del Dashboard:** 0 % (0 s) antes; 3 % (3,41 s) después.
- **PDF:** sin descargas en la ventana.

## 2. Antes (05-00) y después (05-06)

| Pantalla | Consultas réplica | `response-time` 200: mediana · p95 · máx (n) | 499 |
| :------- | :---------------- | :------------------------------------------- | :-- |
| Detalle de pedido | 9 / 10 / 13 → 6 / 7 / 10 | 0,114 · 0,392 · 2,2 (969) → 0,111 · 0,295 · 0,464 (136) | 1 de 971 → 0 de 136 |
| Listado | 5 → 5 | 0,105 · 0,827 · 5,659 (884) → 0,154 · 0,735 · 6,905 (105) | 5 de 893 → 1 de 106 |
| Trabajo semanal | 8 → 8 | 0,145 · 0,739 · 1,906 (144) → 0,120 · 0,312 · 0,658 (21) | 2 de 146 → 0 de 21 |
| Panel | no comparable (corridas de noche) | 0,442 · 1,792 · 5,288 (62) → 0,213 · no comparable · no comparable (9) | 2 de 81 → 0 de 9 |
| Estadísticas de pagos | 104 → 6 | sin valor (1) → sin datos (0) | 0 de 1 → 0 de 0 |
| Detalle de pago | 8 → 6 | no informado (3) → sin datos (0) | 0 de 3 → 0 de 0 |
| Formulario de pago con / sin pedido | 9 / 6 → 7 / 6 | 0,120 · 1,114 · 6,643 (87, suma) → con pedido 0,140 (13), p95 y máx no comparables; sin pedido sin datos (0) | 0 de 81 / 1 de 7 → 0 de 13 / 0 de 0 |

Regla D4: mediana siempre; p95 y máximo solo con n ≥ 20. Las consultas «después» son las de la parte A (réplica del 2026-11-27, 1.049 pedidos), iguales al cierre de la 05-02.

## 3. Veredicto por vista (D1 = B)

- **Detalle de pedido (intervenida en la 05-02):** reducción de consultas medida en la réplica (−3 en los tres casos). `response-time`: mediana 0,114 → 0,111 s con n 136; la diferencia es pequeña y la ventana corta, así que no se presenta como mejora del tiempo [inferido]. **Cumple** en consultas.
- **Trabajo semanal (sin cambio de código):** mismas consultas (8); mediana 0,120 s frente a 0,145 s con n 21 (justo sobre el umbral de D4). Comparada con el mismo método; **sin conclusión de mejora** porque no hubo cambio que la explique [inferido].
- **Listado (sin cambio de código), D8:** mismas consultas (5); **mediana 0,154 s frente a 0,105 s de la línea base** (nota de cierre de la 05-00). Se reporta como **diferencia observada, no concluyente**. Causas posibles, **todas [inferido]**: (a) la primera petición tras una inactividad (1,112 s) pesa más en una muestra de 105 que en una de 884; (b) el reintento tras el arranque suelto (6,905 s) entra en la muestra; (c) las comprobaciones del desarrollador en el día 0 de la 05-02 y la 14-06 cambian la mezcla de peticiones; (d) la carga de la plataforma compartida en esas horas. Ninguna se midió por separado. **D1 = B se cierra con salvedad para el listado.**
- **Complementarias:** estadísticas de pagos (104 → 6), detalle de pago (8 → 6) y formulario con pedido (9 → 7) reducen consultas en la réplica; **solo constan en la réplica**: en producción las estadísticas, el detalle de pago y el formulario sin pedido tuvieron 0 peticiones y el formulario con pedido 13 (n < 20).
- **499:** 3 en la ventana, 1 en las tres vistas (listado, dentro del arranque suelto). **3 < 20: no concluyente por ruta** (criterio de término y RDA-021). No se espera más dato (RDA-021, sin esperas).

## 4. Límites declarados

1. **Ventana corta:** ≈ 1,71 días con ≈ 268 peticiones por día [cálculo], frente a ≈ 103 de la línea base. La diferencia probablemente incluye comprobaciones del desarrollador en los días 0 de la 05-02 y la 14-06 [inferido].
2. **Tres pantallas sin peticiones** (estadísticas de pagos, detalle de pago, formulario sin pedido): la reducción 104 → 6 de la 05-02 **solo consta en la réplica**.
3. **La ventana de la 05-00 ya no se puede releer completa:** `access.log` empieza el 2026-11-01 y la ventana «antes» partía el 2026-10-28. Las cifras «antes» quedan como las dejó el cierre de la 05-00.
4. **Panel no comparable** en consultas (las corridas de la 05-00 y de la 05-06 fueron de noche) y en p95 y máximo (n 9).
5. **Consultas de la parte A iguales al cierre de la 05-02:** confirman que la 14-06 no tocó las siete pantallas, pero no agregan una medición nueva de la épica.
6. **No informado:** `aplicacion_lista` y `ready_in` de los tres arranques, si el arranque suelto tuvo clic de recarga, la muestra de B1 («se ve como el ejemplo») y la hora exacta de la lectura.

## 5. Hallazgos

- **AUD-05-035:** propuesto **«no verificable»**, **sin cerrarlo**. `server.log` sí llega al 2026-10-27, pero el `access.log` más antiguo es del 2026-11-01: sin las peticiones de ese día no se puede ver si hubo recargas del cliente. Lo cierra el desarrollador.
- **AUD-05-036:** sigue Abierto, **destino Épica 14** por tema (RDA-022, decisión del 2026-11-30). La 05-06 no lo toca.
- **AUD-04-004:** nota sin cambio de estado (3 desconexiones en la ventana, no concluyente).
- **AUD-05-034:** un caso más de acceso sobre 2 s (2,036 s, dos minutos después del arranque de la 14-06). Sin cambio de estado.
- Ningún hallazgo nuevo.

## 6. Criterios de cierre de la iteración

| # | Resultado |
| :- | :-------- |
| 1 | Cumple: tabla de consultas de las siete pantallas con volumen declarado (parte A; panel no comparable) |
| 2 | Cumple con límites: `response-time` con n y D4; las tres respuestas sobre 2 s clasificadas (una de acceso tras un despliegue, dos dentro del arranque suelto) |
| 3 | Cumple: 3 × 499 por ruta con denominador; no concluyente |
| 4 | Cumple en parte: arranques y desfase banner/prefijo medidos; clic y primera respuesta del arranque suelto **no informados** |
| 5 | Cumple: veredicto por vista (D1 = B, con salvedad para el listado) y criterio de término precisado con tachado en la definición |
| 6 | Cumple: `git describe` = `v14.5-abono-edicion`; `git diff --stat` de esta entrega solo con `_planificacion/` [inferido: el agente no corrió `git status`] |
| 7 | Cumple: CPU 0 % y 3 % |
| 8 | Cumple en documentos: definición, registro, línea base y AUD-04-004 alineados. **El paso de la Épica 05 a `Terminada` queda para el desarrollador** |

## 7. Archivos tocados

- ~~`10_epicas/epica-05-rendimiento/evidencia-05-06.md`~~ `10_epicas/epica-05-rendimiento/evidencia-05-rendimiento/evidencia-05-06.md` (movido el 2026-12-03, commit `75113ce`) (B0 a B5 y tabla final).
- `10_epicas/epica-05-rendimiento/iteracion-05-06-medicion-final-del-servidor.md` (estado, tabla «después», D1 con tachado).
- `10_epicas/epica-05-rendimiento/definicion-epica-05.md` (estado, criterio de término con tachado, nota).
- `00_producto/auditoria-tecnica.md` (notas de AUD-05-035, AUD-05-036, AUD-04-004 y AUD-05-034).
- `00_producto/linea-base-produccion.md` (sección 10, columna «después»).
- `00_producto/registro-pendientes.md` (iteración activa, tabla y historial).
- Esta bitácora.

## 8. Qué sigue (desarrollador)

- Commit y push de estos documentos y de `consultas-replica-05-06.txt` si aún no está.
- Decidir el cierre de la Épica 05 y el traspaso; la siguiente iteración según el registro es la 14-07.
- Decidir AUD-05-035 («no verificable»).
