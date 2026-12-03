# Bitácora 14-07 · Conciliación de abonos perdidos (solo lectura)

- **Fecha:** 2026-12-03
- **Agente:** Claude Code (Claude Opus 5.5)
- **Estado final:** En revisión (falta la corrida del desarrollador en la réplica)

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

Sin marcar: los cumple el desarrollador al correr el script en la réplica refrescada (fecha y hora del respaldo usado y conteos por marca, sin datos personales) y al entregar la lista al dueño.

## Pendientes y riesgos

- **Corrida en la réplica** (desarrollador), con el comando de la iteración y `--csv` fuera del repositorio.
- ~~**Pedidos activos con edición posterior al último pago:** sin decidir (`PENDIENTE_DESARROLLADOR`).~~ **Resuelto el 2026-12-03 con D5 = B** (sección siguiente).
- **AUD-05-038 (Baja, sin iteración):** el mensaje de rechazo dice «--replica» aunque este script no tiene esa opción.

## D5 · Pedidos activos (2026-12-03)

- **Decisión (dicha por el desarrollador):** D5 = B. Se incluyen los pedidos activos con edición posterior a su último pago, porque los candidatos #1066, #1098 y #1096 podrían estar activos.
- **Estados leídos en `Pedido.ESTADO_CHOICES`:** `PENDIENTE`, `EN_PROCESO`, `TERMINADO` y `ENTREGADO`. No hay estados cancelados ni anulados. **Activos:** `PENDIENTE` y `EN_PROCESO` (en el código: todo estado que no sea `TERMINADO` ni `ENTREGADO`).
- **Regla:** un activo entra solo si su saldo es mayor que 0 y tiene marca A (edición posterior al último pago, o edición y ningún pago). Los activos sin edición posterior no entran. Los terminados y entregados siguen igual (A y B). Función pura `entra(estado, saldo, marca)`.
- **Consulta:** ya no filtra por estado en SQL; sigue siendo una sola consulta con `annotate`, `Coalesce` y la subconsulta de la última edición, y el filtro fino se hace en Python. La tabla y el CSV suman la columna `estado`. Se mantienen la guarda de réplica, la transacción que se deshace, el rechazo del CSV dentro del repositorio y la salida sin datos personales.
- **Pruebas:** 10 en `test_script_abonos_perdidos.py` (antes 8), sin números R. El caso «pedido activo → fuera» pasó a «activo con edición y sin pagos → entra con A». Casos nuevos: activo con pago y luego edición (entra, A); activo con edición y luego pago (no entra); activo sin edición (no entra); activo pagado completo y editado (no entra); `estado` en la salida y en el CSV; función `entra`. La prueba de base idéntica cubre también los activos.
- **Suite completa:** `python manage.py test pedidos` (base de pruebas) → 567 pruebas, `OK (expected failures=2)`, 1259 s. `check` sin problemas; `makemigrations --check --dry-run` → `No changes detected`.
- **Marca B no es deuda confirmada:** antes del 2026-10-25 no hay eventos de edición, y la purga de 365 días irá borrando los más antiguos.
- **El pago inicial al crear un pedido no deja `pago_registrado`** (sección 4 del registro): no afecta al script, que lee la tabla de pagos y no los eventos de pago.
