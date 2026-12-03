# Bitácora 14-07 · Conciliación de abonos perdidos (solo lectura)

- **Fecha:** 2026-12-03
- **Agente:** Claude Code (Claude Opus 5.5)
- **Estado final:** ~~En revisión (falta la corrida del desarrollador en la réplica)~~ **Terminada (2026-12-03), con salvedad:** la lista no se entregó al dueño (sección «Cierre»).

## Resumen

Se escribió el script de solo lectura que lista los pedidos TERMINADO o ENTREGADO con saldo mayor que 0, con marca A (editado después de su último pago, o editado sin pagos) y marca B (sin edición posterior registrada), y sus pruebas. No se cambió código de la aplicación, no hay migraciones ni despliegue. El agente no corrió el script contra la réplica ni contra producción.

## Decisiones tomadas (dichas por el desarrollador, 2026-12-03)

- **D1 = A:** todos los pedidos con saldo; marca A donde exista el evento (desde el 2026-10-25), B para el resto. Los pedidos activos (punto «Opcional») no se decidieron y no se incluyen (`PENDIENTE_DESARROLLADOR`).
- **D2 = A:** CSV para el desarrollador, fuera del repositorio, y tabla imprimible sin nombres.
- **D3 = A:** constancia solo en la nota del pago «Regularización de diciembre de 2026», sin campos nuevos.
- **D4 = A:** después de la 14-06 (en producción desde el 2026-12-01).
- **Épica 06, criterio del respaldo:** alineado con la RDA-021: respaldo manual verificado el día 0 con `scripts/verificar_respaldo.py`; el primer respaldo programado de un día 1 o 15 queda como evento, sin plazo. Redacción antigua tachada en `definicion-epica-06.md`.

## Diseño del script

- **Guarda:** antes de la primera consulta reutiliza `motivo_rechazo_servidor` y `motivo_rechazo_replica` de `consultas_por_pagina.py` (solo `manzagrafica_replica`, solo MySQL local, sin `DATABASE_URL`). `--csv` se valida antes incluso de iniciar Django.
- **Universo:** `Pedido` con `estado` en TERMINADO o ENTREGADO, `total_pagado = Coalesce(Sum('pagos__monto'), 0)`, `ultimo_pago = Max('pagos__fecha')` y `total_pagado < valor_venta`. El saldo se resta en Python para no restar sobre una columna sin signo en MySQL. No lee `estado_pago`.
- **Última edición:** subconsulta a `RegistroEvento` con `tipo='pedido_modificado'`, `entidad='pedido'` y `entidad_id` igual al pedido. Una sola consulta para todo el universo, más una para la fecha del primer evento.
- **Cero escrituras:** todo corre dentro de `transaction.atomic()` con `set_rollback(True)`.
- **Salida:** id, valor de venta, pagado, saldo, fecha de solicitud, último pago, última edición (fechas en hora de Chile) y marca; A primero. Al final, conteos y suma de saldos por marca. Imprime la cobertura: inicio del evento (2026-10-25, dato del encargo), fecha del primer `pedido_modificado` hallado y retención de 365 días (`RETENCION_EVENTOS_DIAS`).
- **CSV:** separador `;`, UTF-8 con BOM (para que Excel lo abra con tildes), mismas columnas que la tabla; se rechaza si la ruta queda dentro del repositorio.

## Archivos creados o modificados

- `scripts/diagnostico/abonos_perdidos.py` (nuevo).
- `pedidos/tests/test_script_abonos_perdidos.py` (nuevo, 8 pruebas; no consumen números R).
- `_planificacion/10_epicas/epica-14-mantenimiento/iteracion-14-07-conciliacion-de-abonos-perdidos.md` (estado y D1 a D4).
- `_planificacion/10_epicas/epica-06-mantencion-respaldos/definicion-epica-06.md` (criterio del respaldo).
- `_planificacion/00_producto/registro-pendientes.md` (cabecera, fila 14-07, sección 3, historial).
- Esta bitácora.

## Verificación

- **Pruebas nuevas:** `python manage.py test pedidos.tests.test_script_abonos_perdidos` → 8 pruebas, OK. Cubren: rechazo con otra base sin ninguna consulta; `--csv` dentro del repositorio rechazado y fuera aceptado; marcas A y B (pago y luego edición → A; edición y luego pago → B; sin pagos con edición → A; sin pagos sin edición → B; pagado completo → fuera; pedido activo → fuera; evento de otra entidad con el mismo id → no cuenta); salida y CSV sin nombre, teléfono, RUT ni nota; base idéntica antes y después y ninguna consulta `INSERT`, `UPDATE` ni `DELETE`.
- **Suite completa:** `python manage.py test pedidos` (base de pruebas `test_manzagrafica`) → 565 pruebas, `OK (expected failures=2)`, 1168 s. `python manage.py check` sin problemas; `makemigrations --check --dry-run` → `No changes detected`.
- **Nota de proceso:** el hook de lectura de secretos bloqueó leer `test_script_tiempo_pdf.py` con la consola; se siguió el patrón de carga con `importlib` de `test_script_d2.py`.

## Migraciones

Ninguna.

## Criterios de término

~~Sin marcar: los cumple el desarrollador al correr el script en la réplica refrescada (fecha y hora del respaldo usado y conteos por marca, sin datos personales) y al entregar la lista al dueño.~~ **(2026-12-03)** Cumplidos, el tercero reformulado. Ver la sección «Cierre».

## Cierre (2026-12-03)

Etiquetas: [consola] = cifra que el desarrollador sacó de la consola y le pasó al agente; [dicho] = lo dijo el desarrollador; [inferido] = conclusión del agente; «no informado» = el agente no lo vio.

### Respaldo y refresco de la réplica

- **Respaldo** [consola]: `respaldo_03-12-2026_12-24-22.sql` (hora de Chile), 1.630.806 bytes, SHA-256 `64f778c060e177e4ae5e2bb7fa61b4d88fc15ee04eccd3268b12db813f800d29`. `scripts/verificar_respaldo.py`: `VÁLIDO`, código 0, 20 de 20 tablas. **La lista vale para ese momento.**
- **Restauración** [consola]: código 0, 5,5 s, 20 tablas; última migración `0012_folio_unico`.
- **Paridad** [consola]: 0 diferencias no aceptadas y 1 aceptada (versión de Python).
- **Cifrado** [consola]: D: cifrado al 100 % y Docker en D:. ~~No se informó si se comprobó antes o después de restaurar.~~ **(2026-12-03, corrección):** se comprobó **antes** de restaurar, como pide `replica-local.md`, sección 9, paso 2 [dicho por el desarrollador].

### Corrida del script [consola]

- Código de salida 0, 51 filas. Suma de saldos: $1.518.740. Primer `pedido_modificado` hallado en la base: **2026-10-31**. La fecha del 2026-10-25 que daba el encargo sigue sin verificar.
- **Marca A: 2 pedidos**, los dos activos: #737 y #1098.
- **Marca B: 49 pedidos**, todos `TERMINADO`: 26, 27, 31, 32, 33, 37, 39, 40, 43, 44, 51, 53, 54, 61, 62, 68, 70, 71, 72, 73, 75, 77, 78, 81, 162, 221, 238, 242, 248, 253, 286, 288, 291, 323, 343, 350, 354, 427, 431, 456, 751, 753, 757, 766, 781, 901, 995, 1021, 1076.

### Revisión en pantalla [dicho]

- **#1098:** consistente con un anticipo del 50 %.
- **#737:** falso positivo. La edición es del 2026-12-02, posterior al arreglo de la 14-06, y el pedido tiene un pago registrado por la vía normal.
- **#1066 y #1096** (candidatos de la nota del cierre de la 14-06): están pagados completos, por eso no salen.
- No se ve ningún abono faltante. El dueño no puede confirmarlo.

### Observación sobre la marca B (sin AUD nuevo)

46 de los 49 pedidos B son anteriores al 2026-10-31 [dicho], cuando todavía no había eventos de edición. Los otros 3 (#995, #1021, #1076) son posteriores y no tienen ninguna edición [dicho]. **AUD-05-037 no los explica**: o es deuda real o es otra causa [inferido]. Queda como `PENDIENTE_DESARROLLADOR`: decidir si merece un hallazgo propio.

### Decisiones del cierre [dicho, 2026-12-03]

1. **Criterio 3, reformulado.** La regla de abonar solo desde «Ingresar Pago» se le comunicó al dueño por WhatsApp esa mañana. La lista no se entrega, porque el dueño no recuerda las operaciones pasadas: queda como evidencia histórica y se le da si la pide. La pregunta abierta al cliente queda sin respuesta. El dueño se comprometió a avisar de inmediato cualquier anomalía.
2. **AUD-05-037 cerrado por decisión.** El código se corrigió en la 14-06 y los datos históricos no se pueden verificar. Se reabre ante un aviso del dueño (procedimiento abajo).
3. **CSV.** El desarrollador lo elimina tras el cierre. **Al escribir esta bitácora aún no consta que lo haya hecho.** Su ruta no se registra.
4. **La Épica 14 sigue abierta.** La 06-01 ya no espera a la 14-07.

### Procedimiento si el dueño avisa una anomalía

1. Pedir el número del pedido.
2. Mirar sus pagos en el detalle del pedido.
3. Si hace falta, refrescar la réplica (`docs/operacion/replica-local.md`) y correr `scripts/diagnostico/abonos_perdidos.py`.
4. Si hubo pérdida, reabrir AUD-05-037 con gravedad **Crítica** (RDA-022).

**Después de la 14-06, la marca A no sirve como alarma.** Una edición posterior al último pago ya es normal: la edición no acepta abonos y los pagos van por «Ingresar Pago». El falso positivo del #737 lo muestra. Lo que vale como señal es el aviso del dueño, no la marca.

## Pendientes y riesgos

- ~~**Corrida en la réplica** (desarrollador), con el comando de la iteración y `--csv` fuera del repositorio.~~ **Hecha el 2026-12-03** (sección «Cierre»). Pendiente: que conste que se eliminó el CSV.
- ~~**Pedidos activos con edición posterior al último pago:** sin decidir (`PENDIENTE_DESARROLLADOR`).~~ **Resuelto el 2026-12-03 con D5 = B** (sección siguiente).
- **AUD-05-038 (Baja, sin iteración):** el mensaje de rechazo dice «--replica» aunque este script no tiene esa opción.

## D5 · Pedidos activos (2026-12-03)

- **Decisión (dicha por el desarrollador):** D5 = B. Se incluyen los pedidos activos con edición posterior a su último pago, porque los candidatos #1066, #1098 y #1096 podrían estar activos.
- **Estados leídos en `Pedido.ESTADO_CHOICES`:** `PENDIENTE`, `EN_PROCESO`, `TERMINADO` y `ENTREGADO`. No hay estados cancelados ni anulados. **Activos:** `PENDIENTE` y `EN_PROCESO` (en el código: todo estado que no sea `TERMINADO` ni `ENTREGADO`).
- **Estados en uso (corrección del 2026-12-03).** Lo anterior describe el modelo, no el uso real: `ENTREGADO` existe en el código, pero no se usa.
  - [consola, réplica del respaldo del 2026-12-03 12:24:22] Pedidos por estado: `TERMINADO` 1.052, `EN_PROCESO` 15, `PENDIENTE` 13 y `ENTREGADO` 0. Total: 1.080 [inferido, suma].
  - [código] `Pedido.ESTADO_CHOICES` define `ENTREGADO` (`pedidos/models.py:47`), pero ninguna plantilla lo menciona, y los conteos por estado de `views.py` (líneas 122 a 128) cuentan solo `PENDIENTE`, `EN_PROCESO` y `TERMINADO`. La única otra referencia en la aplicación es `views.py:1754`, que lo excluye de los activos de las estadísticas de pagos.
  - [dicho] La base solo guarda los tres estados en uso: Pendiente, En Proceso y Terminado.
  - El script incluye `ENTREGADO` porque está en el modelo. Con 0 filas en ese estado, ningún resultado cambia; el script no se toca.
  - Contexto: los 49 pedidos de la marca B son el 4,7 % de los 1.052 terminados [inferido, 49 / 1.052].
- **Regla:** un activo entra solo si su saldo es mayor que 0 y tiene marca A (edición posterior al último pago, o edición y ningún pago). Los activos sin edición posterior no entran. Los terminados y entregados siguen igual (A y B). Función pura `entra(estado, saldo, marca)`.
- **Consulta:** ya no filtra por estado en SQL; sigue siendo una sola consulta con `annotate`, `Coalesce` y la subconsulta de la última edición, y el filtro fino se hace en Python. La tabla y el CSV suman la columna `estado`. Se mantienen la guarda de réplica, la transacción que se deshace, el rechazo del CSV dentro del repositorio y la salida sin datos personales.
- **Pruebas:** 10 en `test_script_abonos_perdidos.py` (antes 8), sin números R. El caso «pedido activo → fuera» pasó a «activo con edición y sin pagos → entra con A». Casos nuevos: activo con pago y luego edición (entra, A); activo con edición y luego pago (no entra); activo sin edición (no entra); activo pagado completo y editado (no entra); `estado` en la salida y en el CSV; función `entra`. La prueba de base idéntica cubre también los activos.
- **Suite completa:** `python manage.py test pedidos` (base de pruebas) → 567 pruebas, `OK (expected failures=2)`, 1259 s. `check` sin problemas; `makemigrations --check --dry-run` → `No changes detected`.
- **Marca B no es deuda confirmada:** antes del 2026-10-25 no hay eventos de edición, y la purga de 365 días irá borrando los más antiguos.
- **El pago inicial al crear un pedido no deja `pago_registrado`** (sección 4 del registro): no afecta al script, que lee la tabla de pagos y no los eventos de pago.
