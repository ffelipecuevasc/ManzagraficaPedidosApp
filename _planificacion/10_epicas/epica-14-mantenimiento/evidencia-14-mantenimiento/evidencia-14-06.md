# Evidencia 14-06 · Abono al editar un pedido

- **Fecha:** 2026-12-01 (hora de Chile, UTC−3). Los registros y la consola del servidor están en UTC: pasadas las 21:00 de Chile caen en el 2026-12-02 UTC; se anotan ambas horas.
- **Iteración:** [14-06](../iteracion-14-06-abono-al-editar-un-pedido.md). Etiqueta **`v14.5-abono-edicion`** (`a9c2c93`); partida y **destino de retroceso `v5.2-consultas-por-fila`** (`815a250`).
- **Estado:** **cerrada.** Se escribe ya cerrada: el desarrollador entregó los datos verificados en un solo paso, sin pedido de evidencia previo. Consolidada en [bitacora-14-06-cierre](../../../99_bitacora/epica-14-mantenimiento/bitacora-14-06-cierre.md).
- **Sin datos de clientes:** solo ids de pedidos, pagos, clientes y usuarios; sin nombres, teléfonos, IP ni montos de pedidos reales.

> **Rótulos:** **[local]** consola del PC del desarrollador; **[PA]** consola o base de PythonAnywhere, solo lectura; **[dicho]** lo informa el desarrollador; **[captura]** lo vio el chat de análisis en capturas (el agente no las vio); **[inferido]** deducido, no verificado.

## Qué intentó el agente

| Dato | Qué hizo en local | Por qué se necesita producción |
| :--- | :---------------- | :----------------------------- |
| La edición rechaza el abono y la creación lo guarda | 10 pruebas (R22, R23, T1b, T3, T4) y revisión con Playwright contra `manzagrafica_e2e` ([bitacora-14-06](../../../99_bitacora/epica-14-mantenimiento/bitacora-14-06.md)) | Comportamiento de la aplicación publicada, `collectstatic` y caché del `index.js` |
| Versión de retroceso real | No aplica en local | Solo el servidor dice qué etiqueta corre |
| Un solo arranque y registros sin errores | No aplica | Registros de PythonAnywhere |

## A · Local y etiqueta

| Dato | Resultado | Origen |
| :--- | :-------- | :----- |
| Pruebas | 557, `OK (expected failures=2)` (1.069 s) | [local] |
| `check --deploy` | W004 W008 W009 W012 W016 (las conocidas en local) | [local] |
| `makemigrations --check --dry-run` | `No changes detected` | [local] |
| Commit y etiqueta | `a9c2c93`; etiqueta anotada `v14.5-abono-edicion` (objeto `40ad407e60c021972983875d09da9f4fe7ff8850`), publicada el 2026-12-01 | [local]; confirmada en el servidor [PA] |
| Respaldo previo | `respaldo_01-12-2026_20-08-25.sql`, 1.617.946 bytes, `VÁLIDO` 20 de 20, código 0, SHA-256 `42a4efedf560187892251782f2865bd3c5808670e2bd88f83b2bc2f9e1069776`; 5 min 42 s antes del reinicio; su rotación figura en `error.log` a las 23:08:26 UTC (20:08:26 Chile) | [local], [PA] |

La etiqueta incluye también la 05-07 (`../../../../scripts/diagnostico/tiempo_pdf_cotizacion.py` y su prueba), sin efecto en producción: no la importa ninguna vista.

## B · Servidor

| Dato | Resultado | Origen |
| :--- | :-------- | :----- |
| `describe` antes | `v5.2-consultas-por-fila` (la 14-06 decía `v5.1-arranque-medido`: dato desactualizado, corregido) | [PA] |
| `git fetch` | `815a250..a9c2c93`; checkout a las 20:12 | [PA] |
| Diff de `../../../../requirements.txt`, `pedidos/migrations`, `pedidos/models.py`, `PedidosApp/settings.py` | Vacío | [PA] |
| Diff de `../../../../pedidos/static` | Solo `index.js` (+12) | [PA] |
| `collectstatic` | `1 static file copied, 132 unmodified` | [PA] |
| `migrate --plan` | `No planned migration operations.` (más `mysql.W002`, conocida) | [PA] |
| `check --deploy` | Solo W005 y W021 | [PA] |
| Estado tras el checkout | `git status --short` vacío; `describe --exact-match` = `v14.5-abono-edicion`; HEAD `a9c2c93` | [PA] |

## C · Reinicio y registros (leídos a las 20:38)

| Dato | Resultado | Origen |
| :--- | :-------- | :----- |
| `Starting uWSGI` | Uno solo, **20:14:07** (23:14:07 UTC) | [PA] |
| Línea INFO de `pedidos.apps` | Una, a las 20:14:07; que sea `aplicacion_lista` es [inferido] | [PA] |
| Carga | `WSGI app 0 ... ready in 1 seconds` | [PA] |
| `nivel=ERROR` / `nivel=WARNING` desde el arranque | Ninguno | [PA] |
| Línea «Edición de pedido con abono» (rechazo de D1) | Ninguna | [PA] |
| Conteo `Traceback\|OperationalError\|IntegrityError\|gone away\|TemplateDoesNotExist` a las 20:28 | 0 | [PA] |
| `error.log` | Sin entradas después de las 20:08:26 (23:08:26 UTC). La anterior de interés: `OSError: write error` del 2026-11-30 10:04 Chile, ya conocido | [PA] |

## D · `index.js` en los equipos

| Dato | Resultado | Origen |
| :--- | :-------- | :----- |
| Equipos que bajaron el JS nuevo tras el reinicio | Dos (dos IP distintas, no se anotan): 20:15:55 y 20:20:10, ambos `200` con **9.899 bytes enviados**; después solo `304` | [PA] |
| Bytes enviados antes | 9.793 (28 al 30 de noviembre) y 9.541 (hasta el 27 de noviembre) | [PA] |
| Nota de método | `access.log` registra bytes enviados comprimidos (el archivo en disco mide 38.127 bytes): solo comparables entre entradas del registro | [PA] |
| Equipo de las 20:20:10 | El del desarrollador: todos los `POST` de las 21:00 salieron de esa IP | [PA] |
| Pruebas de las 20:24 a las 20:27 | Del desarrollador | [inferido] por coincidencia horaria |
| Equipo de las 20:15:55 | Probablemente el del dueño: desde ahí se creó el pedido #1104, que el dueño confirma como suyo | [inferido] |
| ¿El dueño hizo Ctrl+F5? | No consta. Bajó el JS nuevo a las 20:15:55, 14 minutos antes del aviso de las 20:30. Los `304` sugieren que el navegador revalida en cada carga | [inferido] |
| Otros equipos o celulares del dueño | Se desconocen | — |

## E · Actividad real tras el reinicio (`POST` de `access.log`, 20:14 a 20:27)

20:14:32 `/api/cliente/nuevo/` 200 · 20:15:53 cierre de sesión 302 · 20:16:02 inicio de sesión 302 · 20:16:46 `/pedidos/nuevo/` 302 · 20:16:49 cambio de estado a `EN_PROCESO` 302 · 20:24:36 crear pedido 302 · 20:25:04 `/pagos/ingresar/N/` 302 · 20:26:15 eliminar pedido 302 · 20:27:00 crear pedido 302 · 20:27:16 eliminar pedido 302 [PA].

Eventos de negocio en la base, solo lectura [PA]:

| Hora | Evento | Objeto | Origen |
| :--- | :----- | :----- | :----- |
| 20:16:46 | `pedido_creado` «creado con abono inicial» | #1104 | [PA] |
| 20:16:49 | `pedido_estado_cambiado` | #1104 | [PA] |
| 20:24–20:27 | `pedido_creado` «con abono inicial» #1105; `pago_registrado` pago #1318; `pedido_eliminado` #1105; `pedido_creado` «creado» #1106; `pedido_eliminado` #1106 | — | [PA] |

Los tres `pedido_creado` los hizo el usuario id 1 (superusuario). **Crear con abono inicial funciona en producción** [PA].

- **#1104 es real y del dueño: no se toca** [dicho]. Estado `EN_PROCESO`, un ítem, una transacción por transferencia con la nota «Abono inicial al crear pedido», totales que cuadran [captura]. Es el **primer uso real del arreglo** (crear con abono y cambiar estado).
- En #1105 y #1106 el desarrollador usó un cliente **real** (el propio dueño registrado como cliente, con otros pedidos reales). Ese cliente no es residuo y no se puede borrar por la protección de pedidos; se borraron solo los pedidos [dicho]. El desarrollador dice que intentó borrarlo y no pudo, pero `access.log` no muestra un `POST` de borrado de cliente en esa ronda: queda como [dicho], sin explicación verificada.
- Las pruebas de las 20:24 a las 20:27 se hicieron con la cuenta del dueño (usuario 1) y con un cliente real [captura de su sesión].

## F · Pruebas de cierre (21:00 a 21:05; 00:00 a 00:05 UTC del 2026-12-02)

`access.log` y la base coinciden al segundo [PA]. Cuenta usada: usuario 1 en todos los eventos.

| Ronda | Secuencia | Origen |
| :---- | :-------- | :----- |
| 1 | `POST /clientes/nuevo/` (cliente de pruebas #896) · `pedido_creado` #1107 · `pago_registrado` pago #1319 vía «Ingresar Pago» · `pedido_eliminado` #1107 · `cliente_eliminado` #896 | [PA]; no estaba en el relato del desarrollador, el registro la muestra y quedó limpia |
| 2 | `POST /clientes/nuevo/` (cliente #897) · `pedido_creado` #1108 · **`POST /pedido/editar/N/` 302 a las 21:03:39 y `pedido_modificado` #1108 en el mismo segundo** · `pedido_eliminado` #1108 · `cliente_eliminado` #897 | [PA] |

En el código, `pedido_modificado` se escribe dentro de la transacción, solo tras un guardado completo, seguido de la redirección: **la edición guarda en producción.** Los `pedido_modificado` anteriores del día (#1066 a las 12:37, #1098 a las 12:59, #1096 a las 19:18) son previos al reinicio y no cuentan.

## G · Residuos de prueba: ninguno [PA]

- Existe un único pedido con id ≥ 1104 (#1104, real). #1105 a #1108 no existen. Los clientes #896 y #897 no existen; no hay clientes con id > 895 (los #891 a #895 tienen 1 pedido cada uno).
- Los pagos #1318 y #1319 se borraron en cascada con sus pedidos [inferido por el modelo].
- Quedan los eventos de prueba en `RegistroEvento` (esperado; retención de 365 días) y huecos de numeración (el próximo pedido será al menos el #1109). No son errores.
- **Observación:** 33 clientes sin pedidos ni cotizaciones, todos anteriores al despliegue (ids 7, 49, 57, 85, 86, 101, 142, 169, 170, 177, 195, 361, 371, 406, 425, 438, 479, 509, 529, 530, 546, 595, 621, 643, 665, 763, 783, 808, 820, 824, 825, 845, 877). Dato para revisar con el dueño y para la consulta de duplicados de la 06-04; **no se propone borrarlos.**

## H · Pantallas del día 0 [dicho]

Tras Ctrl+F5: «Crear Pedido» con el paso 4 visible; sesión, panel, listado y detalle sin 500 (sin «Estadísticas»); creación con abono de $1.000 por transferencia; «Ingresar Pago» de $1.000 (total pagado $2.000); la edición no muestra «Monto a Abonar» y sí «Pagos del Pedido» con valor, pagado, pendiente y lista; «Ingresar Pago» abre el pago con el pedido elegido; un pedido sin abono no crea pagos. Consistente con E y F. (Montos de prueba, no de clientes.)

[captura] El encabezado del detalle muestra «Pedido #1 104», con separador de miles en el identificador. La 14-06 no tocó esa pantalla [inferido por el alcance de sus archivos].

## I · Aviso al dueño [dicho]

WhatsApp el 2026-12-01 a las 20:30 pidiendo Ctrl+F5. **Fue posterior al reinicio (20:14), no previo.** No consta que incluyera la regla de abonar solo desde «Ingresar Pago».

## J · Retroceso

No se retrocedió: no se cumplió ningún disparador (500 al crear o editar, creación sin abono, edición sin guardar) [PA]. Destino vigente para el próximo despliegue: `v14.5-abono-edicion`, con `collectstatic` si el siguiente toca estáticos.

## Desviaciones

| # | Previsto | Pasó | Efecto |
| :- | :------- | :--- | :----- |
| 1 | Retroceso `v5.1-arranque-medido` | El servidor estaba en `v5.2-consultas-por-fila` [PA] | Corregido en la iteración y el registro |
| 2 | Aviso al dueño antes del despliegue (RDA-007) | Fue 16 minutos después del reinicio [dicho] | El equipo del dueño ya había bajado el JS nuevo [inferido] |
| 3 | Pruebas con datos de prueba aislados | Parte con la cuenta del dueño y un cliente real (20:24–20:27) [captura]; las de las 21:00, con clientes de prueba pero la cuenta del dueño [PA] | Se mezclan con su historial en `RegistroEvento` y `creado_por`; propuesta en el registro |

## Qué no consta

- Otros equipos o celulares del dueño y si recibieron el JS nuevo.
- Que el dueño haya hecho Ctrl+F5 o una **edición real** con el código nuevo.
- Que el aviso de las 20:30 incluyera la regla de «Ingresar Pago».
- Por qué no se pudo borrar el cliente real usado en #1105 y #1106 (no hay `POST` de borrado en el registro).
- La revisión con la réplica antes del despliegue (no informada en este cierre).
