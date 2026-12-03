# Iteración 14-07 · Conciliación de abonos perdidos (solo lectura)

- **Épica:** 14 · Mantenimiento
- **Estado:** ~~**Pendiente (redactada, decisiones abiertas).**~~ ~~**En revisión (2026-12-03):** script `scripts/diagnostico/abonos_perdidos.py` y pruebas listos; falta la corrida del desarrollador en la réplica~~ **Terminada (2026-12-03), con salvedad** (decisión del desarrollador): el script corrió en la réplica refrescada con el respaldo del 2026-12-03 12:24:22 (51 filas: A = 2, B = 49), pero la lista no se entregó al dueño, que no recuerda las operaciones pasadas: queda como evidencia histórica ([bitacora-14-07](../../99_bitacora/epica-14-mantenimiento/bitacora-14-07.md), sección «Cierre»). Redactada el 2026-12-01 ([bitacora-14-06-redaccion](../../99_bitacora/epica-14-mantenimiento/bitacora-14-06-redaccion.md)).
- **Subfase del plan:** ninguna (RDA-022).
- **Depende de:** la 14-06 (propuesta en D4: después). Va aparte de la 14-06 por RDA-007: un propósito por iteración. Esta iteración lee datos y no cambia código de la aplicación.
- **RDA relacionadas:** RDA-007, RDA-022.
- **Hallazgos que atiende:** AUD-05-037, solo la parte de los datos ya perdidos. ~~**No lo cierra:** la conciliación depende de los comprobantes del dueño.~~ **(2026-12-03, decisión del desarrollador):** AUD-05-037 se cierra por decisión: el código se corrigió en la 14-06 y los datos históricos no se pueden verificar. Se reabre si el dueño avisa una anomalía (ver `auditoria-tecnica.md`).
- **Cambio de esquema:** ninguno. **Escrituras en la base: cero.**
- **Despliegue:** ninguno. El script (si se versiona en `scripts/diagnostico/`) no se usa en el servidor.

## Objetivo

Detectar, con una consulta de **solo lectura sobre la réplica**, los pedidos cuyo saldo podría estar mal porque se ingresó un abono al editar y se perdió. Después, entregar al dueño una lista para que la contraste con sus comprobantes.

## Reglas duras

1. La consulta corre **solo en la réplica local** (`manzagrafica_replica`), nunca en producción. Se niega a correr con cualquier otra base antes de hacer la primera consulta, con el mismo patrón que `scripts/diagnostico/consultas_por_pagina.py` y `tiempo_pdf_cotizacion.py` (`motivo_rechazo_replica`).
2. **Cero escrituras:** ni `save`, ni `update`, ni `delete`, ni migraciones. Una prueba lo comprueba (mismo número de filas y mismo contenido antes y después en `manzagrafica_e2e` o en la base de pruebas), como la de la 05-07.
3. **Los pagos que falten se registran por la interfaz normal** («Ingresar Pago» en el detalle del pedido), con la **fecha real** del pago y la nota «Regularización de diciembre de 2026». **Nunca con un script que escriba en la base ni con el admin.** Lo hace el dueño o el desarrollador, no el agente.
4. **Documentación sin datos personales:** solo números de pedido, conteos y montos agregados. Nunca nombres, teléfonos ni correos de clientes.

## Criterios de la consulta (propuesta, se ajusta con D1)

- **Universo:** pedidos con estado `TERMINADO` o `ENTREGADO` cuyo **saldo es mayor que 0** (valor de venta menos la suma de sus pagos, calculado con `annotate` y `Coalesce`, sin leer `estado_pago`, que tiene 610 de 870 filas desincronizadas según AUD-02-004). **(Nota del 2026-12-03):** `ENTREGADO` está en el modelo, pero no se usa: en la réplica del 2026-12-03 hay 0 pedidos en ese estado [consola] y la interfaz no lo ofrece [código]. En la práctica, el universo de terminados es solo `TERMINADO` ([bitacora-14-07](../../99_bitacora/epica-14-mantenimiento/bitacora-14-07.md), «Estados en uso»).
- **Marca A, más sospechosa:** tiene un evento `pedido_modificado` **posterior a su último pago** (o sin pagos y con edición). Indica que alguien lo editó después de pagar, que es el patrón del pedido 1061.
- **Marca B, sin evidencia:** saldo mayor que 0 sin edición posterior registrada. Puede ser deuda real o un abono perdido antes de que existiera el evento.
- **Límite de cobertura:** `pedido_modificado` existe desde el **2026-10-25** (dato del encargo, no verificado por el agente) y su retención es de 365 días. Antes de esa fecha la marca A no se puede calcular y solo queda la B. Se anota tal cual en la salida.
- ~~**Opcional, por decidir:** incluir también pedidos activos (no terminados) con edición posterior a su último pago.~~ **(2026-12-03, D5 = B, decisión del desarrollador):** se incluyen los pedidos activos (`PENDIENTE` o `EN_PROCESO`; el modelo no tiene estados cancelados ni anulados) con saldo mayor que 0 y edición posterior a su último pago, o con edición y sin pagos, siempre con marca A. Un activo sin edición posterior no entra: es deuda normal en curso. La salida suma la columna `estado`.

## Salida

Una fila por pedido: **id del pedido, valor de venta, total pagado, saldo, fecha de solicitud, fecha del último pago, fecha de la última edición (si hay) y marca (A o B)**. Sin cliente, teléfono ni nota. Al final, conteos por marca y la suma de los saldos. El número del pedido basta para que el dueño lo ubique en la aplicación.

## Antes de correrla

1. El desarrollador descarga un respaldo actual de producción y refresca la réplica con `docs/operacion/replica-local.md`. El agente no lee respaldos (`AGENTS.md`, sección 6).
2. Se anota en la bitácora la fecha y la hora del respaldo usado: la lista vale para ese momento.
3. La corre el desarrollador (`$env:DB_NAME = "manzagrafica_replica"`). En la bitácora se registran solo los conteos.

## Qué se le entrega al dueño

La lista (formato según D2), ordenada con la marca A primero, y una instrucción breve: revisar cada pedido contra sus comprobantes; si un pago falta, registrarlo en «Ingresar Pago» con su fecha real y la nota de regularización; y no cobrar ningún saldo de la lista sin revisarlo antes.

## ~~Decisiones abiertas (las resuelve el desarrollador)~~ Decisiones (resueltas el 2026-12-03)

**Resueltas por el desarrollador el 2026-12-03 (dichas por él):**

- **D1 = A:** todos los pedidos con saldo; marca A donde exista el evento (desde el 2026-10-25), marca B para el resto. ~~El punto «Opcional» de los pedidos activos no se decidió: el script no los incluye (`PENDIENTE_DESARROLLADOR`).~~ Los pedidos activos se resuelven en D5.
- **D5 = B (2026-12-03):** incluir también los pedidos activos con edición posterior a su último pago, porque los candidatos #1066, #1098 y #1096 podrían estar activos.
- **D2 = A:** CSV para el desarrollador, fuera del repositorio (el script rechaza `--csv` dentro de él), y tabla imprimible sin nombres (la salida en pantalla).
- **D3 = A:** constancia solo en la nota del pago «Regularización de diciembre de 2026», sin campos nuevos.
- **D4 = A:** después de la 14-06, en producción desde el 2026-12-01.

Texto original de las opciones:

| # | Decisión | Opciones |
| :- | :------- | :------- |
| D1 | Ámbito de fechas | **A (Recomendada):** todos los pedidos con saldo, con la marca A donde exista el evento (desde el 2026-10-25) y la B para el resto. Así no se pierde ningún caso anterior. B: solo desde el 2026-10-25 (lista corta, pero deja fuera abonos perdidos más antiguos). C: un periodo que fije el dueño según la respuesta a la pregunta abierta. |
| D2 | Formato de entrega | **A (Recomendada):** CSV para el desarrollador y una versión impresa o PDF para el dueño, sin nombres (el dueño ubica el pedido por su número). B: solo en pantalla (salida del script). C: solo impreso. El CSV con datos reales **no se versiona** y vive fuera del repositorio, como los respaldos. |
| D3 | Nota de cierre por pedido revisado | **A (Recomendada):** sí, solo en la nota del pago de regularización («Regularización de diciembre de 2026»), sin campos nuevos. B: además, una tabla de seguimiento fuera de la aplicación (planilla del dueño). C: ninguna. |
| D4 | Cuándo se ejecuta respecto de la 14-06 | **A (Recomendada):** después de desplegar la 14-06, para que la lista no siga creciendo mientras se revisa. B: antes, para dimensionar el daño. Puede correrse de nuevo después, pero se duplica el trabajo del dueño. |

## Relación con la 06-04 (consulta de duplicados históricos, AUD-04-001)

**Propuesta: van separadas.** Responden preguntas distintas: saldo contra comprobantes en un caso y filas repetidas en el otro. Tienen criterios distintos (el de duplicado sigue `PENDIENTE_DESARROLLADOR`) y se entregan a acciones distintas (registrar pagos y borrar con confirmación). Sí pueden compartir la guarda de réplica y la forma de imprimir tablas de `scripts/diagnostico/` (`motivo_rechazo_replica`, `tabla_md`), sin un script común.

## Pruebas (si el script se versiona en `scripts/diagnostico/`)

En `pedidos/tests/` (por ejemplo `test_script_abonos_perdidos.py`), con el patrón de `test_script_tiempo_pdf.py`: se niega con otra base; clasifica bien en A y B con pedidos de fábrica (pago y después edición, edición y después pago, sin pagos, pagado completo); la salida no trae nombres ni teléfonos; y no cambia la base. No son regresiones (no corrigen un defecto): no consumen números R.

## Pregunta abierta al cliente (`PENDIENTE_CLIENTE`)

¿Cuántos pedidos recuerda haber «abonado» desde la edición del pedido, y desde cuándo lo hace así?

**(2026-12-03) Queda sin respuesta** [dicho por el desarrollador]: el dueño no recuerda las operaciones pasadas. Se cierra sin ella.

## Criterio de término

- [x] La consulta corre sobre la réplica refrescada, se niega con cualquier otra base y no escribe (prueba en verde). **(2026-12-03)** Corrida con código 0 [consola]; 10 pruebas en verde y suite en `OK`.
- [x] La bitácora registra la fecha del respaldo usado y los conteos por marca, sin datos personales. **(2026-12-03)** Respaldo `respaldo_03-12-2026_12-24-22.sql`; A = 2, B = 49.
- [x] ~~El dueño recibió la lista y la instrucción.~~ **(2026-12-03, reformulado por decisión del desarrollador):** el dueño recibió la instrucción por WhatsApp esa mañana: abonar solo desde «Ingresar Pago» [dicho por el desarrollador]. **La lista no se entrega**, porque el dueño no recuerda las operaciones pasadas: queda como evidencia histórica y se le da si la pide. El dueño se comprometió a avisar de inmediato cualquier anomalía.
- [x] Lo que regularice el dueño queda fuera del criterio: no depende del agente. Se anota como seguimiento en el registro. **(2026-12-03)** Seguimiento: reapertura de AUD-05-037 ante un aviso del dueño.

## Fuera de alcance

- Escribir pagos, cambiar `estado_pago` o reparar filas (decisión 6-A de la 03-03 sigue vigente).
- La consulta de duplicados de la 06-04.
- Cualquier cambio en la aplicación.
