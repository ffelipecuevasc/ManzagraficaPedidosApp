# Bitácora 14-06 · Cierre (abono al editar un pedido)

- **Fecha:** 2026-12-01 (hora de Chile)
- **Agente:** Claude Code (Claude Opus 5.5)
- **Estado de la iteración:** **Terminada · verificada en producción (2026-12-01).**
- **Versión estable vigente y destino de retroceso del próximo despliegue:** `v14.5-abono-edicion` (`a9c2c93`); previo `v5.2-consultas-por-fila` (`815a250`).
- **Alcance de este cierre:** solo documentos. Sin código, commit, push, etiqueta, servidor, bases ni navegador. No se empezó la 14-07.
- **Rótulos:** [local], [PA], [dicho], [captura], [inferido], como en [evidencia-14-06](../../10_epicas/epica-14-mantenimiento/evidencia-14-mantenimiento/evidencia-14-06.md).
- **Bitácoras anteriores:** [bitacora-14-06-redaccion](bitacora-14-06-redaccion.md) y [bitacora-14-06](bitacora-14-06.md) (ejecución local).
- **Nombres de archivo:** se sigue el patrón de la 14-05 (`evidencia-XX-YY.md` en la épica y `bitacora-XX-YY-cierre.md`). No se usa `-produccion` porque no hubo un pedido de evidencia previo que responder: los datos llegaron verificados en un solo paso.

## Qué se hizo

| Hora (Chile) | Paso | Resultado |
| :----------- | :--- | :-------- |
| antes | Local: 557, `OK (expected failures=2)`; `check --deploy` con las advertencias conocidas; `No changes detected` | [local] |
| antes | Etiqueta `v14.5-abono-edicion` sobre `a9c2c93`, publicada y confirmada en el servidor | [local], [PA] |
| 20:08 | Respaldo previo `VÁLIDO` 20 de 20, SHA-256 `42a4efed…9776` | [local] |
| 20:12 | Checkout desde `v5.2-consultas-por-fila`; diff prohibido vacío; solo `index.js` en estáticos; `collectstatic` 1 copiado; `migrate --plan` sin operaciones; `check --deploy` W005 y W021 | [PA] |
| 20:14:07 | Un solo `Starting uWSGI` (23:14:07 UTC); `ready in 1 seconds` | [PA] |
| 20:15:55 / 20:20:10 | Dos equipos bajan el `index.js` nuevo (9.899 bytes enviados) | [PA] |
| 20:16:46 | El dueño crea el pedido #1104 con abono inicial: primer uso real del arreglo | [PA], [captura], dueño [inferido por equipo] |
| 20:24–20:27 | Pruebas del desarrollador con la cuenta del dueño y un cliente real; pedidos #1105 y #1106 borrados | [PA], [captura] |
| 20:28 / 20:38 | 0 coincidencias de error; ningún `nivel=ERROR` ni `WARNING` | [PA] |
| 20:30 | Aviso al dueño por WhatsApp (Ctrl+F5) | [dicho] |
| 21:00–21:05 | Dos rondas con clientes de prueba: crear, «Ingresar Pago», **editar con guardado** (`pedido_modificado` #1108 a las 21:03:39), borrar pedido y cliente | [PA] |
| después | Residuos: ninguno | [PA] |

## Criterios de aceptación

| Criterio | Estado | Evidencia |
| :------- | :----- | :-------- |
| T1, T2 y T4 fallan antes y pasan después | Cumplido | [bitacora-14-06](bitacora-14-06.md) |
| Suite en verde, sin migraciones | Cumplido | [local], [PA] (`migrate --plan`) |
| Consultas medidas antes y después | Cumplido (7 → 8, constantes) | [bitacora-14-06](bitacora-14-06.md) |
| Pantallas a 360 px y escritorio | **Escritorio sí; 360 px no conforme** por el menú lateral fijo, anterior a la iteración | [bitacora-14-06](bitacora-14-06.md) |
| Día 0: la edición no ofrece el abono e «Ingresar Pago» guarda, sin `ERROR` | Cumplido | Evidencia F y C [PA]; pantallas [dicho] |
| AUD-05-037 resuelto solo en el código | Cumplido | Auditoría |

## Lo que no quedó verificado

- Otros equipos o celulares del dueño.
- **El dueño aún no ha hecho una edición real** con el código nuevo; la única edición posterior al reinicio es la de prueba (#1108).
- Si el dueño hizo Ctrl+F5 (su equipo bajó el JS antes del aviso [inferido]).
- Que el aviso de las 20:30 incluyera la regla de abonar solo desde «Ingresar Pago».
- Por qué no se pudo borrar el cliente real de la ronda de las 20:24 [dicho, sin `POST` en el registro].

## Desviaciones

1. **Retroceso:** la 14-06 decía `v5.1-arranque-medido`; el real era `v5.2-consultas-por-fila` [PA]. Corregido.
2. **Aviso al cliente:** posterior al reinicio, no previo (RDA-007) [dicho].
3. **Pruebas con la cuenta del dueño** (usuario 1) y, en la primera ronda, con un cliente real [captura]. Mezclan las pruebas con su historial en `RegistroEvento` y `creado_por`. Propuesta en el registro.

## Riesgos y propuestas (sin iteración, sin implementar)

| # | Qué | Destino propuesto |
| :- | :-- | :---------------- |
| a | El botón de guardar vive en el paso 4, oculto al cargar y mostrado por `index.js`. Con un JS viejo en caché no se vería [inferido, no probado]. La evidencia D lo reduce y no ocurrió en el equipo del dueño; se desconocen otros equipos. Propuesta: estáticos versionados (`ManifestStaticFilesStorage` o un parámetro de versión) o un botón que no dependa del JS | Épica 08, 08-02 |
| b | A 360 px el formulario mide unos 40 px por el menú lateral fijo (anterior a la iteración) | Épica 08 (ya registrada) |
| c | La edición no usa `envio_unico` | Ya registrada, sin iteración |
| d | El pago inicial al crear un pedido no registra `pago_registrado` (solo lo hace «Ingresar Pago») | Evaluar en la Épica 01 o en la 14-07 como mejora de trazabilidad |
| e | Pruebas en producción con la cuenta del dueño. Propuesta: una cuenta propia sin superusuario y un cliente de pruebas fijo y marcado | Épica 09 (Usuarios y roles), que crea el rol operador |
| f | 33 clientes sin pedidos ni cotizaciones, anteriores al despliegue | Dato para el dueño y la consulta de duplicados de la 06-04; no se propone borrar |
| g | El identificador del pedido sale con separador de miles («#1 104») [captura]. Por lectura de plantillas, sin `unlocalize` también en `pedido_detail.html` (título y encabezado), `pedido_list.html`, `pedido_confirm_delete.html`, `pedido_duplicar.html`, `trabajo_semanal.html` y `estadisticas_pagos.html` [inferido, no visto en pantalla] | Épica 08 |

## Auditoría y decisiones

- **AUD-05-037:** «Resuelto en 14-06 (solo el código)». Los abonos ya perdidos siguen abiertos en la 14-07.
- **Nota para la 14-07:** los pedidos #1066, #1098 y #1096 se editaron el 2026-12-01 con el código anterior. Si en alguno se intentó abonar, ese abono se perdió. No es un hallazgo confirmado; son candidatos a revisar.
- **`decisiones.md`:** sin cambios.
- **Pendiente de la 14-01 cerrado:** el protocolo de limpieza (cliente de pruebas nuevo, pedido y borrado en orden pedido → cliente) quedó verificado en las pruebas de las 21:00. Si se usa un cliente real, solo se borran los pedidos de prueba.

## Archivos de este cierre

- `../../10_epicas/epica-14-mantenimiento/evidencia-14-mantenimiento/evidencia-14-06.md` (nuevo).
- Esta bitácora (nueva).
- `iteracion-14-06-abono-al-editar-un-pedido.md`, `definicion-epica-14.md`, `auditoria-tecnica.md`, `registro-pendientes.md`.
- `docs/operacion/despliegue.md`: **no se editó**; la fila de la sección 5 se entrega al desarrollador.
