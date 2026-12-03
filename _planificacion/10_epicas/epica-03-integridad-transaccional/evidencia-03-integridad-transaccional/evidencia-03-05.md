# Evidencia 03-05 · Validación y despliegue de la integridad

- **Fecha del pedido:** 2026-11-06
- **Pedido por:** Claude Code (Sonnet 5.5)
- **Iteración:** [03-05](../iteracion-03-05-validacion-y-despliegue-de-la-integridad.md). Etiqueta `v3.1-integridad`; partida y destino de retroceso `v0.3-doble-envio`. Decisiones del desarrollador del 2026-11-06 registradas en la iteración.
- **Criterios que dependen de esta evidencia:** todos los de la 03-05 salvo «Las decisiones 1 a 8 están registradas antes de ejecutar».
- **Estado (2026-11-18):** **Terminada** (decisión del desarrollador, dicha por él). Se canceló la lectura del día 7 (RDA-021, [decisiones](../../../00_producto/decisiones.md)): la parte D se hizo como **lectura anticipada** de `R` (2026-11-17 02:48:12 UTC) hasta el 2026-11-18 17:22 UTC, 38 h 34 min (D2 a D5, abajo), y la parte F quedó hecha el 2026-11-18 (F1 a F4). La parte E no se aplicó: sin retroceso. Datos dichos por el desarrollador; el agente no vio ninguna salida. Detalle en [bitacora-03-05-produccion-2](../../../99_bitacora/epica-03-integridad-transaccional/bitacora-03-05-produccion-2.md).
- **Estado anterior (2026-11-17, superado el 2026-11-18; se conserva como registro):** **Partes A, B y C hechas el lunes 2026-11-16 (día 0); en vigilancia hasta la lectura del día 7 (parte D).** `R` = **2026-11-16 23:48:12** (hora de Chile; 2026-11-17 02:48:12 UTC). Los datos de A a C son dichos por el desarrollador, de sus consolas; el agente no vio ninguna salida. Desviaciones en «Desviaciones de la ejecución del día 0». Siguen pendientes la parte D (día 7), la E (solo si se cumple su regla) y la F (limpieza de la réplica). Detalle en [bitacora-03-05-produccion](../../../99_bitacora/epica-03-integridad-transaccional/bitacora-03-05-produccion.md).
- **Estado anterior (2026-11-06, reprogramado el 2026-11-16; superado el 2026-11-17 por la ejecución del día 0; se conserva como registro):** **Pendiente. No se ejecutó nada.** Ni pruebas, ni respaldo, ni etiqueta, ni despliegue. Este archivo solo deja los pasos listos. Nada se ejecuta antes de la medición de la 00-07 (~~2026-11-11, hacia las 01:32~~ no se hizo ese día: se mide antes del despliegue del 2026-11-17). **Bloqueada hasta anotarla.** Decisiones finales del 2026-11-06 aplicadas (aviso aprobado, ~~jueves 2026-11-12~~ martes 2026-11-17 desde el 2026-11-16, tiempos y números del retroceso); solo falta elegir la fuente del respaldo para la réplica (F1). **Reprogramación del 2026-11-16:** nueva ventana el martes 2026-11-17 y día 7 el martes 2026-11-24 (decisión del desarrollador); ver el calendario y [bitacora-03-05-reprogramacion](../../../99_bitacora/epica-03-integridad-transaccional/bitacora-03-05-reprogramacion.md).

> Este archivo existe porque el agente no puede tocar producción, crear etiquetas ni abrir respaldos. Responde solo lo que se pide, sin datos de clientes: conteos, horas, tipos de error y códigos. Nunca pegues el texto completo de una línea del registro (`despliegue.md`, 3.9).
>
> **Orden:** parte A (tu PC: comprobaciones, respaldo y etiqueta) → parte B (servidor: despliegue) → parte C (día 0: la misma noche) → parte D (día 7 y cierre) → parte E (retroceso: **solo si** se cumple su regla) → parte F (limpieza de la réplica, último paso).
>
> **Terminales** (`../../../../docs/operacion/despliegue.md`, sección 0): **[PC · PowerShell 7]** en la raíz del repositorio con `.venv` activo; **[PA · Bash]** consola Bash de PythonAnywhere; **[PA · Panel]** panel web; **[Navegador]**.
>
> **Horas:** `access.log` y `error.log` están en **UTC**; `server.log` está en **hora de Chile**. En noviembre, Chile continental es UTC-3. La ventana elegida (20:00 a 23:00, hora de Chile) cae entre las 23:00 y las 02:00 UTC: **desde las 21:00 de Chile la fecha UTC ya es la del día siguiente**. Por eso la parte C y la D filtran por instantes y no por día.

## Decisiones que fijan estos pasos (2026-11-06)

| Tema | Decisión | Dónde se aplica |
| :--- | :------- | :-------------- |
| Qué viaja | 03-01 a 03-04 en una sola etiqueta, sin migraciones | A3, B3 |
| Respaldo | Nuevo el día del despliegue, verificado antes de recargar | A2 |
| Ventana | `v3.1-integridad`, ~~**jueves 2026-11-12**~~ ~~martes 2026-11-17~~ **lunes 2026-11-16** (ejecutado ese día; `R` 23:48:12, fuera de la ventana de 20:00 a 23:00 por decisión del desarrollador); día 7: ~~jueves 2026-11-19~~ ~~martes 2026-11-24 por la noche~~ desde el lunes 2026-11-23 a las 23:48:12, o el martes 2026-11-24 | A0, B, D |
| Aviso | Breve antes y Ctrl+F5 después, con el texto **aprobado** el 2026-11-06 (el propuesto más una frase sobre la imagen de referencia) | A4, C3 |
| Vigilancia | Lecturas solo los días 0 (~~jueves 2026-11-12~~ ~~martes 2026-11-17~~ lunes 2026-11-16, hecho) y 7 (~~jueves 2026-11-19~~ ~~martes 2026-11-24~~ desde el lunes 2026-11-23 a las 23:48:12, o el martes 2026-11-24). Tiempos: ninguna respuesta de `GET` o `POST` de crear pedido, crear cotización e ingresar pago pasa de 2 s, sin contar la recarga; si `access.log` no trae `response-time=`, se anota y el criterio queda en los `5xx` | C, D (D1 a D5 reemplazadas el 2026-11-18 por una lectura anticipada, RDA-021) |
| Retroceso | Datos incorrectos: sí. `5xx` repetido (2 o más en 24 h en la misma ruta, sin contar la recarga ni lo ya clasificado): sí. `5xx` suelto: no, se investiga. `ERROR` de ítem fallido: 3 o más en 24 h sin causa explicada se reproducen en la réplica antes de decidir; los de causa explicada no cuentan | E |
| Réplica y AUD-05-002 | Último paso, después de la vigilancia | F |
| Pruebas | Una ejecución con `OK (expected failures=9)` y 267 pruebas, más `check --deploy` y `makemigrations` | A1 |

## Desviaciones de la ejecución del día 0 (2026-11-16)

Datos dichos por el desarrollador el 2026-11-17, de sus consolas; horas de Chile.

| # | Estaba previsto | Pasó | Efecto |
| :- | :-------------- | :--- | :----- |
| 1 | Despliegue el martes 2026-11-17 (reprogramación del 2026-11-16) | Se desplegó el **lunes 2026-11-16** por la noche | El día 7 se adelanta un día: desde el lunes 2026-11-23 a las 23:48:12 (02:48:12 UTC del 11-24), o el martes 2026-11-24. Ver «Calendario vigente» |
| 2 | `R` entre las 20:00 y las 23:00 (decisión 3) | `R` = **23:48:12**, 48 min después del cierre de la ventana | Decisión del desarrollador. En UTC, `R` cae el 2026-11-17 a las 02:48:12 |
| 3 | Aviso con la hora real de la actualización (A4) | El aviso decía **22:30**; `R` fue 23:48:12, **1 h 18 min 12 s** después. Canal, día y hora del envío: no informados (`PENDIENTE_DESARROLLADOR`) | El texto aprobado dice «Hoy a las HH:MM»: la hora no coincidió. El cliente fue avisado antes de `R` (dicho) |
| 4 | `git diff --stat $hash..main …` de A3 sin salida | Falló en PowerShell y se repitió con comillas. No se informó el mensaje de error, la forma exacta ni el resultado de la repetición; la causa no se investigó | La etiqueta se creó y publicó igual (A3). Los comandos de A3 quedan como estaban; si se reutilizan, escribir el rango entre comillas |
| 5 | Prueba del botón con recarga normal (F5), para ver también el caché (C2) | Se hizo en **ventana privada**, que no prueba el caché del navegador de uso normal | `bloqueado=true` y «Guardando…» prueban el bloqueo, no el caché. El cliente hará Ctrl+F5 el 2026-11-17 de día (dicho) |
| 6 | Salidas de A1 (filas 1, 2, 6 y 8), B2 (migraciones y `check --deploy` antes), B3, B4 (`migrate --plan` y `bloquearBoton`), B5 (`check --deploy` después) y B6 (clic de Reload y reinicios) | No informadas | Quedan como «No informado» en las tablas; no se completan por inferencia |

Hallazgo nuevo del día 0, ajeno a la Fase 3: [AUD-05-009](../../../00_producto/auditoria-tecnica.md) (`pago_form.html` usa `$(document).ready` antes de que `base.html` cargue jQuery y la consola dice «$ is not defined»). El desarrollador verificó que en `v0.3-doble-envio` es idéntico: **no es una regresión**. Baja, Épica 08.

## Calendario vigente (2026-11-18, RDA-021)

Sin esperas (RDA-021). **Cancelada** la lectura del día 7 (~~desde el lunes 2026-11-23 a las 23:48:12, o el martes 2026-11-24~~). La parte D se hizo el 2026-11-18 como lectura anticipada (de `R` a las 17:22 UTC, 38 h 34 min) y la parte F, ese mismo día. El informe C2 de la 00-06 también se hizo el 2026-11-18, antes del 2026-11-20 y de forma parcial (26 días; [evidencia-00-06](../../epica-00-blindaje/evidencia-00-blindaje/evidencia-00-06.md), parte C2). Todo el calendario de abajo (día 7, informe C2 del viernes 2026-11-20, «después del cierre») queda **superado, sin borrar**. La web app sigue renovada hasta el 2026-12-13 (fecha de la renovación y de la próxima: `PENDIENTE_DESARROLLADOR`).

## Calendario del 2026-11-17 (superado el 2026-11-18; se conserva como registro)

Horas de Chile (UTC-3). `R` = lunes 2026-11-16 23:48:12 = martes 2026-11-17 02:48:12 UTC; `R` + 7 días = **lunes 2026-11-23 23:48:12** = martes 2026-11-24 02:48:12 UTC. Corrige el calendario del 2026-11-16 (el siguiente), que ponía el despliegue el martes 2026-11-17.

| Día | Qué | Parte |
| :-- | :-- | :---- |
| Lunes 2026-11-16, por la noche (**hecho**) | Medición de la 00-07 (hacia las 23:13); pruebas y comprobaciones; respaldo (23:34:18); etiqueta; servidor antes (23:43:18); `R` (23:48:12); día 0 (C1 a C6, hasta pasadas las 23:58) | A, B, C |
| Martes 2026-11-17, de día | El cliente hace Ctrl+F5 (dicho por el desarrollador) y empieza el uso real con el `index.js` nuevo. Lectura a demanda como sugerencia, sin decidir (C5 y C6): la tarde del 11-17 o ante un reporte | C7 |
| Del miércoles 2026-11-18 al jueves 2026-11-19 | Sin lecturas programadas (decisión 5) | — |
| Viernes 2026-11-20 | Informe C2 de la 00-06 (desconexiones a 28 días), **a mitad de la vigilancia**. **La recarga de `R` (2026-11-16 23:48:12 Chile = 2026-11-17 02:48:12 UTC) figura en sus conteos: sepárala usando `R`** (excluye o marca aparte esa recarga y sus unos 10 s de 502, AUD-04-002). El `OSError: write error` de las 23:55:10 del día 0 (AUD-04-004) también cae en el periodo. Sugerencia, sin decidir: aprovechar esa lectura para una lectura a demanda de la 03-05 | B6, C5, C6 |
| Del sábado 2026-11-21 al lunes 2026-11-23 (antes de las 23:48:12) | Sin lecturas programadas | — |
| **Lunes 2026-11-23 desde las 23:48:12** (02:48:12 UTC del 11-24), o **martes 2026-11-24** en adelante | Lectura del día 7 y criterio de cierre (D1 exige que hayan pasado 7 días completos desde `R`) | D |
| Después de la lectura del día 7 | Respuesta del desarrollador en esta evidencia; el agente deja la bitácora de cierre, notas fechadas y los cambios de estado | D |
| Después del cierre | Parte F (réplica y AUD-05-002) | F |
| Domingo 2026-12-13 | La web app queda renovada hasta esa fecha (dicho por el desarrollador el 2026-11-17; el 2026-11-16 había dicho que vencía ese día). Fecha de la renovación y fecha para volver a renovar: `PENDIENTE_DESARROLLADOR` | — |

El respaldo semanal de hacia el 2026-11-10 u 11: no consta si se hizo (`PENDIENTE_DESARROLLADOR`). El de A2 (2026-11-16) es el del despliegue; no lo registré como semanal.

### Calendario del 2026-11-16 al 2026-11-25 (reprogramación del 2026-11-16; superado el 2026-11-17 por la ejecución del día 0; se conserva como registro)

Horas de Chile (UTC-3). Los pasos A a F son los de esta evidencia. Las horas de la tarde del martes 17 son una **sugerencia** de orden (la decisión fija solo la ventana de 20:00 a 23:00 y el día). Las consolas de la noche del 17 comparten los 100 s diarios de CPU con el respaldo del mismo día (inferido; no medido): conviene no repetir comandos pesados sin necesidad. La medición de la 00-07 se hace **antes de A1** (nada de la 03-05 se ejecuta antes de anotarla); lo sugerido es hoy por la noche o la mañana del martes 17, para llegar a la tarde con el resultado ya anotado.

| Día | Qué | Parte |
| :-- | :-- | :---- |
| Lunes 2026-11-16 (hoy) | Confirmar en el servidor que producción sigue en `v0.3-doble-envio`: B1 (`git status --short`, `git describe --tags --always`, `git rev-parse --short HEAD`) y la última línea `Starting uWSGI` de `server.log` (esperada: 2026-11-04 01:32:51, u otra que se explique). Solo lectura | A0, B1 |
| Lunes 2026-11-16 por la noche, o martes 2026-11-17 durante el día y antes de A1 | Medición de la 00-07 (parte D de [evidencia-00-07](../../epica-00-blindaje/evidencia-00-blindaje/evidencia-00-07.md), con el guion ajustado el 2026-11-16: D0, D1 y, si hace falta, D2); anotar el resultado y cerrar la 00-07. **Hasta anotarla, la 03-05 sigue bloqueada.** El resto del día, sin pasos de la 03-05 | A0 |
| Martes 2026-11-17, por la tarde | Pruebas, `check --deploy` y `makemigrations` (decisión: el día del despliegue); etiqueta `v3.1-integridad`; aviso al cliente con la hora real (sugerido: antes de las 20:00; el texto dice «Hoy») | A1, A3, A4 |
| Martes 2026-11-17, poco antes de las 20:00 | Respaldo nuevo, verificado (lo más cerca posible de `R`) | A2 |
| Martes 2026-11-17, de 20:00 a 23:00 | Despliegue y anotar `R` (en UTC, entre las 23:00 del 11-17 y las 02:00 del 11-18); lectura del día 0 | B, C |
| Del miércoles 2026-11-18 al lunes 2026-11-23 | Sin lecturas programadas. Lectura a demanda solo como sugerencia (primera mañana, miércoles 11-18, o ante un reporte del cliente) | C7 |
| Viernes 2026-11-20 | Informe C2 de la 00-06 (desconexiones a 28 días), **a mitad de la vigilancia**. **La recarga del 11-17 figura en sus conteos: sepárala usando `R`** (la hora oficial que anotas en B6; excluye o marca aparte esa recarga y sus unos 10 s de 502). Sugerencia, sin decidir: aprovechar esa lectura de registros para una lectura a demanda de la 03-05 | B6, C5, C6 |
| Martes 2026-11-24, por la noche (de `R` + 7 días en adelante, de 20:00 a 23:00; de 23:00 UTC del 11-24 a 02:00 UTC del 11-25) | Lectura del día 7 y criterio de cierre | D |
| Martes 2026-11-24 por la noche o miércoles 2026-11-25 | Respuesta del desarrollador en esta evidencia; el agente deja la bitácora de producción, la fila de `despliegue.md`, sección 5, y las notas fechadas | D |
| Después del cierre | Parte F (réplica y AUD-05-002) | F |
| Domingo 2026-12-13 | Vence la web app (dicho por el desarrollador el 2026-11-16; los documentos decían el 2026-11-20). Fecha para renovarla: `PENDIENTE_DESARROLLADOR` | — |

El respaldo semanal de hacia el 2026-11-10 u 11: no consta si se hizo (`PENDIENTE_DESARROLLADOR`). Es distinto del de A2; si no se hizo, el de A2 puede contar también como el semanal (decisión 2-A).

### Calendario anterior (2026-11-06, superado el 2026-11-16; se conserva como registro)

Horas de Chile (UTC-3). Los pasos A a F son los de esta evidencia. Las horas de la tarde del jueves 12 son una **sugerencia** de orden (la decisión fija solo la ventana de 20:00 a 23:00 y el día). Las consolas de la noche del 12 comparten los 100 s diarios de CPU con el respaldo del mismo día (inferido; no medido): conviene no repetir comandos pesados sin necesidad.

| Día | Qué | Parte |
| :-- | :-- | :---- |
| Martes 2026-11-10 | Renovar la web app (vence el 2026-11-20). Respaldo semanal de rutina (el 10 u 11; es distinto del respaldo del despliegue) | A0 |
| Miércoles 2026-11-11, hacia las 01:32 (04:32 UTC) | Medición de la 00-07 (parte D de [evidencia-00-07](../../epica-00-blindaje/evidencia-00-blindaje/evidencia-00-07.md)); anotar el resultado y cerrar la 00-07. **Hasta anotarla, la 03-05 sigue bloqueada.** El resto del día, sin pasos de la 03-05 | A0 |
| Jueves 2026-11-12, por la tarde | Pruebas, `check --deploy` y `makemigrations` (decisión: el día del despliegue); etiqueta `v3.1-integridad`; aviso al cliente con la hora real (sugerido: antes de las 20:00) | A1, A3, A4 |
| Jueves 2026-11-12, poco antes de las 20:00 | Respaldo nuevo, verificado (lo más cerca posible de `R`) | A2 |
| Jueves 2026-11-12, de 20:00 a 23:00 | Despliegue y anotar `R` (en UTC, entre las 23:00 del 11-12 y las 02:00 del 11-13); lectura del día 0 | B, C |
| Viernes 2026-11-13 al miércoles 2026-11-18 | Sin lecturas programadas. Lectura a demanda solo como sugerencia (primera mañana, viernes 11-13, o ante un reporte del cliente) | C7 |
| Jueves 2026-11-19, por la noche (de `R` + 7 días en adelante, de 20:00 a 23:00; de 23:00 UTC del 11-19 a 02:00 UTC del 11-20) | Lectura del día 7 y criterio de cierre | D |
| Jueves 2026-11-19 por la noche o viernes 2026-11-20 | Respuesta del desarrollador en esta evidencia; el agente deja la bitácora de producción, la fila de `despliegue.md`, sección 5, y las notas fechadas. El 11-20 vencen la web app (renovada el 11-10) y el informe C2 de la 00-06: anota la hora de `R` para separar ese reinicio de sus conteos | D |
| Después del cierre | Parte F (réplica y AUD-05-002) | F |

## Particularidades ya conocidas (aplicadas en los comandos)

- `python manage.py shell -c` imprime una línea extra («N objects imported automatically»): se toma solo la última con `| Select-Object -Last 1` (PowerShell) o `| tail -n 1` (Bash).
- Las variables con fecha y hora (`DESDE_CL`, `DESDE`) se escriben **sin** `<`, `>` ni texto, y se validan con el `grep` que sigue a cada una. En la 01-06, un valor con la plantilla puesta dejó los filtros sin resultado.
- El mensaje de la etiqueta se calcula con la fecha del día al crearla; no se escribe a mano (incidente de la 00-06).
- «Generar Nuevo Respaldo BD» es un enlace GET: cada visita crea un volcado y desplaza al más antiguo. **Un solo clic.** Si la descarga se corta (AUD-03-002), bájalo desde Files (`respaldo.md`, sección 2).
- En el servidor solo se ejecutan `git fetch origin --tags` y `git checkout <etiqueta>`. El prompt debe decir `(HEAD detached at <etiqueta>)` (`despliegue.md`, 3.2; incidente del 2026-11-03).
- El `index.js` no tiene nombre con hash: el navegador puede conservar el anterior. Solo lo usan los formularios con `data-bloquear-envio` (cotización, pago, cliente, producto, conversión y las confirmaciones de eliminar). **`pedido_form.html` no lo usa**: conserva su propio script de la 00-07 (decisión 8-C de la 03-04).

---

## Parte A · En tu PC, antes de tocar el servidor

### A0. Precondiciones

- [x] La medición de la 00-07 está hecha y su resultado anotado en la parte D de [evidencia-00-07](../../epica-00-blindaje/evidencia-00-blindaje/evidencia-00-07.md) (~~2026-11-11, hacia las 01:32~~ reprogramada el 2026-11-16: antes de A1 del 2026-11-17, con el guion ajustado: D0, D1 y, si hace falta, D2).
- [x] ~~La web app está renovada (2026-11-10, vence el 2026-11-20).~~ La web app vence el 2026-12-13 (dicho por el desarrollador el 2026-11-16; el 2026-11-17 dijo «renovada hasta 2026-12-13»; no lo vi en el panel). Fecha para volver a renovarla: `PENDIENTE_DESARROLLADOR`.
- [x] Producción confirmada en `v0.3-doble-envio` (B1: `git describe --tags --always` y `git rev-parse --short HEAD` = `5dc82a8`), antes de tocar nada. Confirmado el 2026-11-16: commit `5dc82a8` (B2, 23:43:18); la salida de `describe` no se informó.
- [x] Día del despliegue fijado: ~~**jueves 2026-11-12**~~ ~~**martes 2026-11-17**~~ **lunes 2026-11-16** (hecho ese día; `R` 23:48:12, fuera de la ventana por decisión del desarrollador; ver «Desviaciones de la ejecución del día 0»), previsto de 20:00 a 23:00 (hora de Chile) (decisión del 2026-11-06; día movido por el desarrollador el 2026-11-16). ~~Si algo lo atrasa un día, `R` el 11-13 deja la lectura final el 11-20 (el día del vencimiento); más tarde pasa de esa fecha.~~ Ese tope ya no rige: la web app vence el 2026-12-13.
- [ ] `git status --short` vacío y `main` igual a `origin/main` (A1). Resultado no informado.

**Cuenta de días.** ~~`R` el jueves 2026-11-12 entre las 20:00 y las 23:00 → día 7 el jueves 2026-11-19, a la misma hora o más tarde (un día antes del vencimiento de la web app y del informe C2, 2026-11-20).~~ ~~`R` el martes 2026-11-17 entre las 20:00 y las 23:00 → día 7 el martes 2026-11-24, a la misma hora o más tarde (el informe C2 del 2026-11-20 cae en medio de la semana; la web app vence el 2026-12-13).~~ **Corrección del 2026-11-17:** `R` fue el lunes 2026-11-16 a las 23:48:12 (Chile) = 2026-11-17 02:48:12 UTC → día 7 desde el lunes 2026-11-23 a las 23:48:12 (Chile) = 2026-11-24 02:48:12 UTC, o el martes 2026-11-24 en adelante. El informe C2 del 2026-11-20 cae en medio de la semana; la web app está renovada hasta el 2026-12-13. La lectura del día 7 exige que hayan pasado siete días completos desde `R` (D1 lo comprueba).

| Dato | Valor |
| :--- | :---- |
| Hora planeada para `R` (hora de Chile) | No se fijó una hora; `R` real: 2026-11-16 23:48:12, fuera de las 20:00 a 23:00 (decisión del desarrollador) |
| Vencimiento de la web app (dicho: 2026-12-13) y fecha para renovarla | Renovada hasta el 2026-12-13 (dicho por el desarrollador, 2026-11-17). Fecha de la renovación y fecha para volver a renovar: no informadas (`PENDIENTE_DESARROLLADOR`) |
| Resultado de la 00-07 (`segundos_repetidos`, por día) | Medida el 2026-11-16 hacia las 23:13: **12 días con registro** (2026-11-04 a 2026-11-16), todos con `segundos_repetidos=0`; 2026-11-08 y 2026-11-17 (UTC) con `lineas=0`: sin medir. **Cumple.** Salida de D0 (rotación): no informada. Detalle en la parte D de [evidencia-00-07](../../epica-00-blindaje/evidencia-00-blindaje/evidencia-00-07.md) |
| Producción en `v0.3-doble-envio` (confirmada por el desarrollador: fecha y hora) | Commit `5dc82a8` el 2026-11-16 a las 23:43:18 (B2). La salida de `describe` y la última línea `Starting uWSGI` previa: no informadas |

### A1. Lista de comprobación **[PC · PowerShell 7]**

Con `docker compose up -d` encendido. El código no debe haber cambiado desde `7e14398` (último commit de código; después solo documentos).

```powershell
git fetch origin --tags
git status --short
git status -sb | Select-Object -First 1
git rev-parse HEAD origin/main
git diff --stat 7e14398..main -- . ":(exclude)_planificacion" ":(exclude)docs"
$env:DB_NAME = 'manzagrafica_replica'
python manage.py test pedidos
$env:DEBUG = 'False'; python manage.py check --deploy; Remove-Item Env:DEBUG
python manage.py makemigrations --check --dry-run
python manage.py showmigrations pedidos | Select-Object -Last 3
git diff --stat 5dc82a8..main -- pedidos/migrations requirements.txt PedidosApp/settings.py
git diff --stat 5dc82a8..main -- pedidos/static
```

**Esperado:**

- `git status --short` vacío; `## main...origin/main` **sin** `[ahead N]` ni `[behind N]`; los dos hashes de `rev-parse` iguales.
- El primer `git diff --stat` **sin salida** (si lista algo, hay código nuevo después de `7e14398`: detente y no etiquetes ese hash).
- `Ran 267 tests` y **`OK (expected failures=9)`**. Cualquier otro número de pruebas, `failures`, `errors` o `unexpected successes` **detiene el despliegue** (`despliegue.md`, punto 1). Las nueve son R6a, R6b, R6c, R7, R8, R9, R14, R15 y R19 (`pruebas.md`, sección 7.1). Puede salir la advertencia `mysql.W002`, esperada.
- `check --deploy`: solo `W004`, `W008`, `W009`, `W012` y `W016`. Una advertencia nueva o un `ERRORS:` detiene el despliegue.
- `makemigrations`: `No changes detected`.
- `showmigrations`: la última línea es `[X] 0007_registroevento`; ninguna migración nueva.
- Los dos últimos `git diff --stat` (`5dc82a8` es el commit de `v0.3-doble-envio`): el de migraciones, `../../../../requirements.txt` y `settings.py` **sin salida**; el de `pedidos/static` lista solo `pedidos/static/pedidos/js/index.js` (por eso hay `collectstatic`).

| # | Comprobación | Resultado |
| :- | :----------- | :-------- |
| 1 | `git status` vacío y `main` = `origin/main` | No informado |
| 2 | `git diff --stat 7e14398..main` (sin documentos) sin salida | No informado (la etiqueta se creó sobre `7e14398`; ver la desviación 4) |
| 3 | Pruebas: `Ran N tests` y cierre | 267 pruebas, `OK (expected failures=9)` (igual a lo esperado) |
| 4 | `check --deploy` (códigos) | `W004 W008 W009 W012 W016` (igual a lo esperado) |
| 5 | `makemigrations --check --dry-run` | Sin cambios (igual a lo esperado) |
| 6 | `showmigrations pedidos`: última migración | No informado |
| 7 | `diff` de migraciones, `../../../../requirements.txt` y `settings.py` desde `5dc82a8` | Sin diferencias (igual a lo esperado) |
| 8 | `diff` de `../../../../pedidos/static` desde `5dc82a8` | No informado |
| 9 | Estilos compilados | No aplica (se compila Tailwind desde la 08-05) |

### A2. Respaldo previo **[Navegador]** y **[PC · PowerShell 7]**

El día del despliegue y lo más cerca posible de `R`: en un retroceso del caso 3, se pierde todo lo registrado después del respaldo (`retroceso.md`, sección 4). El semanal es el de hacia el 2026-11-10 u 11 (no consta si se hizo), distinto de este (se hizo el ~~2026-11-12~~ ~~2026-11-17~~ 2026-11-16): no los confundas en `respaldo.md`, sección 6. Si el semanal no se hizo, este puede contar también como el de la semana (decisión 2-A); anótalo en esa fila.

1. En producción, como superusuario: «Respaldar BD» → **un solo clic** en «Generar Nuevo Respaldo BD». Guarda la descarga directo en la carpeta cifrada.
2. Verifica:

```powershell
python scripts\verificar_respaldo.py "<ruta del volcado en la carpeta cifrada>"
$LASTEXITCODE
```

**Esperado:** `Tablas esperadas encontradas: 19 de 19`, `Tablas adicionales …: ninguna` y `Resultado: VÁLIDO`, código `0`. Referencia: el del 2026-11-04 00:12:37 (1.481.788 bytes; mínimo exigido, 500.000).

| Dato | Valor |
| :--- | :---- |
| Nombre del archivo (hora de Chile del nombre) | `respaldo_16-11-2026_23-34-18.sql` (2026-11-16 23:34:18; 13 min 54 s antes de `R`, calculado) |
| Tamaño (bytes) | 1.525.277 |
| SHA-256 | `74e6e2a352d6b74eac5306edc34def597947bad01c45243abdac08cdeb0c3e1c` |
| Tablas | 19 de 19 esperadas, `VÁLIDO` (faltantes y adicionales: no informados por separado) |
| Código | 0 |

Agrega la fila en `../../../../docs/operacion/respaldo.md`, sección 6 (motivo: «Previo al despliegue `v3.1-integridad` (iteración 03-05)»). _(Hecho el 2026-11-17 por el agente, con los datos del desarrollador.)_

### A3. Etiqueta **[PC · PowerShell 7]**

Se crea el **día del despliegue**, solo con todo subido a `main`, sobre el último commit de código (`despliegue.md`, sección 1, «Etiquetar un commit anterior a la punta»). El mensaje toma la fecha del día.

```powershell
$hash = '7e14398'
git cat-file -t $hash
git log -1 --format='%h %s' $hash | Select-Object -First 1
git ls-remote --tags origin v3.1-integridad
git ls-remote --tags origin v0.3-doble-envio
git diff --stat $hash..main -- . ":(exclude)_planificacion" ":(exclude)docs"
$fecha = Get-Date -Format 'yyyy-MM-dd'
git tag -a v3.1-integridad $hash -m "Iteraciones 03-01 a 03-04 · desplegada el $fecha"
git tag -n v3.1-integridad
git push origin v3.1-integridad
git ls-remote --tags origin v3.1-integridad
```

**Esperado:**

- `git cat-file -t` responde `commit`.
- El primer `ls-remote` (`v3.1-integridad`) **no devuelve nada**: la etiqueta está libre. Si devuelve una línea, no la fuerces: usa el correlativo siguiente (`despliegue.md`, sección 1).
- El segundo `ls-remote` (`v0.3-doble-envio`) **devuelve una línea**: el destino de retroceso existe en GitHub.
- El `diff --stat` sin salida.
- `git tag -n` muestra el mensaje con la fecha real de hoy (revísalo **antes** del `push`; si está mal, `git tag -d v3.1-integridad` y créala de nuevo, porque todavía no está publicada).
- El último `ls-remote` devuelve una línea.

| Dato | Valor |
| :--- | :---- |
| Mensaje de la etiqueta | No informado (el guion lo arma con la fecha del día: «Iteraciones 03-01 a 03-04 · desplegada el 2026-11-16»; no se vio la salida de `git tag -n`) |
| Commit de la etiqueta | `7e14398` |
| Objeto de la etiqueta en el remoto (`ls-remote`) | `c05a16b8fde34cd5f9438055f9f950e826009e96` |
| Destino de retroceso en el remoto (`v0.3-doble-envio`) | `e68f87212245679d68ba8340db46cd9c3218419d` (objeto de la etiqueta) |

**Desviación (2026-11-16):** el `git diff --stat $hash..main …` de este paso falló en PowerShell y se repitió con comillas (dicho por el desarrollador; no se informó el error ni el resultado de la repetición, y la causa no se investigó). Los comandos del bloque quedan como estaban; al reutilizarlos, escribir el rango entre comillas.

### A4. Aviso al cliente

Texto **aprobado por el desarrollador el 2026-11-06** (el propuesto en [la iteración, decisión 4](../iteracion-03-05-validacion-y-despliegue-de-la-integridad.md) más una frase sobre la imagen de referencia). Cópialo tal cual y reemplaza `HH:MM` por la hora real (sugerido: envíalo el ~~jueves 2026-11-12~~ ~~martes 2026-11-17~~ lunes 2026-11-16 (día real del despliegue) antes de las 20:00, el mismo día de la actualización: el texto dice «Hoy»; si lo envías otro día, cambia «Hoy» por el día y anótalo abajo. No consta si el cliente recibió un aviso para el 11-12: si lo recibió, dile que cambió):

```text
Hoy a las HH:MM vamos a actualizar el sistema. Puede dejar de responder unos segundos mientras se reinicia. Si tenías un pedido, una cotización o un pago abierto antes de eso, la primera vez que lo guardes va a salir el aviso «Este formulario venció y no se guardó»: no perdiste lo que escribiste, revisa los datos y vuelve a guardar. Si habías elegido una imagen de referencia, vuelve a elegirla: el navegador no la conserva. Después de la actualización, cierra la pestaña y abre la aplicación de nuevo (o pulsa Ctrl+F5). Notarás que los botones de guardar dicen «Guardando…» y se bloquean un momento: es para que un doble clic no cree el pedido dos veces. Si algo no funciona, cuéntanos en qué pantalla estabas y a qué hora.
```

- [x] Lo mandaste antes de `R` (dicho por el desarrollador: el cliente «fue avisado antes»).
- [ ] Reemplazaste `HH:MM` por la hora real: **no coincide**. El aviso decía 22:30 y `R` fue 23:48:12 (1 h 18 min 12 s después). Ver la desviación 3.
- [ ] Si lo cambiaste, anota abajo el texto final.

| Dato | Valor |
| :--- | :---- |
| Texto enviado (el aprobado / con cambios) | El aprobado, con la hora 22:30 (dicho por el desarrollador; si cambió algo más, no se informó) |
| Canal y hora del envío (hora de Chile) | No informados (`PENDIENTE_DESARROLLADOR`). El texto dice «Hoy»: sirve solo si se envió el 2026-11-16 |

---

## Parte B · Despliegue en PythonAnywhere

Los pasos son los de `despliegue.md`, 3.1 a 3.6, con las salidas que hay que anotar. Esta etiqueta **no** cambia dependencias ni migraciones y **sí** cambia estáticos (`index.js`).

### B1. Ubicarse **[PA · Bash]**

```bash
PROYECTO="/home/manzagrafica/ManzagraficaPedidosApp"
VENV="/home/manzagrafica/ManzagraficaPedidosApp/venv"
test -f "$PROYECTO/manage.py" && test -x "$VENV/bin/python" && echo "PROYECTO y VENV correctos"
cd "$PROYECTO"; source "$VENV/bin/activate"
git status --short
git rev-parse --short HEAD
git describe --tags --always
```

**Esperado:** `PROYECTO y VENV correctos`; `git status` vacío (o solo `?? media/…` y `?? staticfiles/`); `git rev-parse` = `5dc82a8`; `git describe` = `v0.3-doble-envio`. Si dice otra cosa, **detente**.

### B2. Estado previo, sin cambiar nada **[PA · Bash]**

```bash
python manage.py showmigrations pedidos | tail -n 2
python manage.py migrate --plan
python manage.py check --deploy 2>&1 | grep -oE '[a-z_]+\.[EW][0-9]{3}' | sort -u | tr '\n' ' '; echo
python manage.py shell -c "from django.contrib.sessions.models import Session; print('sesiones:', Session.objects.count())" | tail -n 1
date -u "+%F %T (UTC)"; TZ=America/Santiago date "+%F %T (hora de Chile)"
```

**Esperado:** última migración `[X] 0007_registroevento`; `No planned migration operations.`; la lista de códigos de producción antes del cambio (hasta ahora `security.W004 security.W008 security.W012 security.W016`; anótala para B5); el número de sesiones (opcional: es la línea base del riesgo «el token suma entradas a la sesión», todavía no medido); la hora.

| Dato | Valor |
| :--- | :---- |
| Commit y etiqueta antes | Commit `5dc82a8`; la etiqueta (`describe`) no se informó |
| Últimas migraciones y `migrate --plan` | No informado |
| `check --deploy` antes (códigos) | No informado (sin esta lista no se puede comparar con B5) |
| Filas de `django_session` antes (opcional) | 106 (línea base del riesgo «el token suma entradas a la sesión») |
| Hora antes de recargar (UTC / Chile) | 2026-11-17 02:43:18 UTC (calculada: Chile + 3 h) / 2026-11-16 23:43:18 |

### B3. Traer la etiqueta **[PA · Bash]**

```bash
git fetch origin --tags
git checkout v3.1-integridad
git describe --tags
git rev-parse --short HEAD
git diff --stat v0.3-doble-envio v3.1-integridad -- requirements.txt pedidos/migrations PedidosApp/settings.py
git diff --stat v0.3-doble-envio v3.1-integridad -- pedidos/static
```

**Esperado:**

- `git describe --tags` responde exactamente `v3.1-integridad` (en `detached HEAD`, como siempre) y `git rev-parse` da el mismo commit que anotaste en A3.
- El primer `diff` **sin salida**: sin dependencias nuevas (3.3), sin migraciones (3.4) y sin cambios de configuración.
- El segundo `diff` lista **solo** `../../../../pedidos/static/pedidos/js/index.js`: hay `collectstatic` (3.5).

| Dato | Valor |
| :--- | :---- |
| `git describe --tags` y commit | No informados. El código nuevo corre: los tres formularios traen `token_envio` (C1) |
| `diff` de `../../../../requirements.txt`, migraciones y `settings.py` | No informado (A1, fila 7, midió lo mismo en el PC: sin diferencias) |
| `diff` de `../../../../pedidos/static` | No informado (`collectstatic` copió 1 archivo, coherente con solo `index.js`; inferido) |

### B4. Migraciones y estáticos **[PA · Bash]**

```bash
python manage.py migrate --plan
python manage.py showmigrations pedidos | tail -n 2
python manage.py collectstatic --noinput | tail -n 2
grep -c 'bloquearBoton' "$PROYECTO/staticfiles/pedidos/js/index.js"
```

**Esperado:** `No planned migration operations.` (si lista algo, **detente**: no debería haber migraciones); la última migración sigue en `[X] 0007_registroevento`; `collectstatic` termina con `N static files copied` (con `N` mayor que 0, y el resto `unmodified`); el último `grep` da `3` o más (la función aparece definida y usada en `index.js`; si da `0`, la copia no llegó).

| Dato | Valor |
| :--- | :---- |
| `migrate --plan` | No informado |
| `collectstatic` (última línea) | 1 archivo copiado (dicho por el desarrollador; la línea literal no se informó) |
| Conteo de `bloquearBoton` en `staticfiles/…/index.js` | No informado (el bloqueo funciona en C2) |

### B5. Revisión de configuración **[PA · Bash]**

```bash
python manage.py check
python manage.py check --deploy 2>&1 | grep -oE '[a-z_]+\.[EW][0-9]{3}' | sort -u | tr '\n' ' '; echo
python manage.py check --deploy 2>&1 | grep -c 'ERRORS'
```

**Esperado:** `System check identified no issues (0 silenced).`; la lista de códigos **igual** a la de B2; `ERRORS` en `0`.

| Dato | Valor |
| :--- | :---- |
| `check` | Limpio (dicho por el desarrollador) |
| `check --deploy` después (códigos) y `ERRORS` | No informado |

### B6. Recargar **[PA · Panel]** y anotar `R` **[PA · Bash]**

1. Anota la hora de tu reloj y pestaña **Web** → **Reload manzagrafica.pythonanywhere.com**. Espera a que el botón vuelva a su estado normal.
2. **La hora oficial `R` es la del reinicio efectivo** (línea `Starting uWSGI` de `server.log`, en hora de Chile), no la de tu reloj ni la del clic (`despliegue.md`, 3.6). Escribe aquí la hora **de tu reloj menos unos minutos**, sin `<` ni `>`:

```bash
S=/var/log/manzagrafica.pythonanywhere.com.server.log
DESDE_CL="AAAA-MM-DD HH:MM:SS"
echo "$DESDE_CL" | grep -qE '^[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}$' && echo "DESDE_CL válido"
for f in "$S" "$S".*; do [ -f "$f" ] && zcat -f "$f"; done \
  | awk -v d="$DESDE_CL" '/^20[0-9][0-9]-[0-9][0-9]-[0-9][0-9] [0-9:]+ \*\*\* Starting uWSGI/ && substr($0,1,19) >= d { print substr($0,1,19), "Starting uWSGI" }' \
  | sort
```

**Esperado:** `DESDE_CL válido` y **una** línea con la hora del reinicio. Esa es `R`. Con `R` en la mano, fija las dos variables definitivas (la hora de Chile y su equivalente en UTC, que es Chile + 3 horas en noviembre):

```bash
DESDE_CL="AAAA-MM-DD HH:MM:SS"
echo "$DESDE_CL" | grep -qE '^[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}$' && echo "DESDE_CL válido"
DESDE=$(date -u -d "$DESDE_CL UTC +3 hours" "+%F %T"); echo "R: $DESDE_CL (Chile) = $DESDE (UTC)"
```

Revisa que el segundo valor sea el primero más 3 horas (por ejemplo, 21:34:10 de Chile = 00:34:10 UTC **del día siguiente**). Si cierras la consola, vuelve a definir `S`, `DESDE_CL` y `DESDE`.

| Dato | Valor |
| :--- | :---- |
| Hora del clic de Reload (tu reloj, Chile) | No informada |
| **`R` oficial** (`Starting uWSGI`, Chile) | **2026-11-16 23:48:12** |
| `R` en UTC | **2026-11-17 02:48:12** |
| Reinicios desde `DESDE_CL` (cuántas líneas) | No informado (esperado 1) |

---

## Parte C · Día 0: la misma noche

Todo lo de esta parte se hace **después de `R`**, el mismo día. Es solo lectura, salvo la prueba de C4, que **no debe crear nada**. Si cualquier pantalla responde 500 o un formulario no guarda, **no sigas**: pasa a la parte E.

### C0. Preparación de la consola **[PA · Bash]**

Se usa también en la parte D. Si cierras la consola, vuelve a pegarlo.

```bash
PROYECTO="/home/manzagrafica/ManzagraficaPedidosApp"; VENV="$PROYECTO/venv"
cd "$PROYECTO"; source "$VENV/bin/activate"
S=/var/log/manzagrafica.pythonanywhere.com.server.log
D=manzagrafica.pythonanywhere.com
desde() { awk -v d="$2" '/^20[0-9][0-9]-[0-9][0-9]-[0-9][0-9] / && substr($0,1,19) >= d {f=1} f' "$1"; }
ventana() { (cd /var/log && zcat -f $D.access.log*) | awk -v a="$1" -v b="$2" 'BEGIN{split("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec",M," ");for(i=1;i<=12;i++)m[M[i]]=sprintf("%02d",i)} match($0,/\[[0-9]+\/[A-Za-z]+\/[0-9]+:[0-9:]+ /){t=substr($0,RSTART+1,RLENGTH-2);split(t,p,/[\/:]/);k=p[3] m[p[2]] p[1] p[4] p[5] p[6]; if(k>=a&&k<b)print}'; }
DESDE_CL="AAAA-MM-DD HH:MM:SS"; DESDE="AAAA-MM-DD HH:MM:SS"
echo "$DESDE_CL" | grep -qE '^[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}$' && echo "DESDE_CL válido"
echo "$DESDE" | grep -qE '^[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}$' && echo "DESDE válido"
```

Antes de pegarlo, reemplaza **solo** los dos valores de la penúltima línea por los de B6 (Chile y UTC). **Esperado:** `DESDE_CL válido` y `DESDE válido`. La función `desde` corta `server.log` en la primera línea con fecha ≥ la indicada (la de la 01-06); `ventana A B` imprime las líneas de `access.log` (también las rotadas) cuyo instante UTC cae entre `A` y `B`, con `A` y `B` como `AAAAMMDDHHMMSS`. Esa función **no se probó contra el archivo real**: se probó solo con líneas sintéticas en el formato `[12/Nov/2026:23:41:05 +0000]`. Si en C5 no sale nada, pega `tail -n 1` del `access.log` con la IP recortada y el agente ajusta el filtro.

### C1. Verificación inmediata **[Navegador]**

En ventana privada (`despliegue.md`, 3.7). No uses «Estadísticas» (AUD-01-006). **No envíes ningún formulario.**

1. Inicia sesión; abre el panel, el listado de pedidos y el detalle de un pedido.
2. Abre `/pedidos/nuevo/`, `/cotizaciones/nueva/` y `/pagos/ingresar/`: cargan, sin 500.
3. En cada una, ver código fuente (Ctrl+U) y busca `token_envio`: debe aparecer `<input type="hidden" name="token_envio" value="…">` (no copies el valor).

| Revisión | Resultado |
| :------- | :-------- |
| Acceso, panel, listado y detalle de pedido | Sin 500 (dicho por el desarrollador) |
| `/pedidos/nuevo/` carga y trae `token_envio` | Sí, sin 500 |
| `/cotizaciones/nueva/` carga y trae `token_envio` | Sí, sin 500 |
| `/pagos/ingresar/` carga y trae `token_envio` | Sí, sin 500 |

### C2. Estáticos: Ctrl+F5 y prueba del botón **[Navegador]**

Prueba sin enviar nada al servidor, en `/pagos/ingresar/` (usa `index.js`). Muestra a la vez si el navegador conservó el `index.js` anterior y si el bloqueo funciona.

1. Abre `/pagos/ingresar/` con una recarga **normal** (F5, no Ctrl+F5).
2. En la consola del navegador (F12) pega:

```js
const f = document.querySelector('form[data-bloquear-envio]'); f.noValidate = true;
f.addEventListener('submit', e => { e.preventDefault(); const b = f.querySelector('button[type="submit"]'); console.log('bloqueado=', b.disabled, '| texto=', b.textContent.trim()); });
```

3. Pulsa **una vez** el botón de guardar. `preventDefault` evita el envío: **no sale ninguna petición al servidor**.
4. **Esperado con el `index.js` nuevo:** `bloqueado= true | texto= Guardando…`. Si sale `bloqueado= false`, el navegador tiene el `index.js` anterior en caché: haz **Ctrl+F5** y repite desde el paso 2; ahora debe salir `true`. Anota cuál fue tu caso (es la prueba de lo que hoy es «inferido, no probado»).

| Dato | Valor |
| :--- | :---- |
| Recarga normal (F5): `bloqueado` y texto | `bloqueado=true` y «Guardando…» (en ventana privada) |
| Tras Ctrl+F5 (solo si hizo falta): `bloqueado` y texto | No aplica: ya salió `true` |
| ¿Se vio el `index.js` anterior en caché? | **No se probó.** La ventana privada no conserva el caché del navegador de uso normal (dicho por el desarrollador). Queda para el Ctrl+F5 del cliente del 2026-11-17 y la lectura a demanda |

### C3. Aviso a quien usa la aplicación

- [x] Pediste cerrar la pestaña y abrir la aplicación de nuevo (o Ctrl+F5), como dice el texto aprobado en A4. El cliente fue avisado antes y hará Ctrl+F5 el 2026-11-17 de día (dicho por el desarrollador); hasta entonces su navegador puede conservar el `index.js` anterior (inferido).

### C4. La línea `INFO` del rechazo **[Navegador]**

Verificación deliberada de la decisión 5b de la iteración. Debe terminar **sin crear nada**: el servidor revisa el token antes de validar el formulario (`views.py`, `ingresar_pago`), y además dejas el formulario vacío.

1. Anota la hora de tu reloj. Abre `/pagos/ingresar/` (carga nueva).
2. En la consola (F12) pega:

```js
document.querySelector('[name="token_envio"]').value = '';
document.querySelector('form[data-bloquear-envio]').noValidate = true;
```

3. Pulsa **una vez** el botón de guardar, con el formulario **vacío** (no elijas pedido ni escribas monto).
4. **Esperado:** vuelve el formulario con el aviso rojo «Este formulario venció y no se guardó. Revisa los datos y vuelve a guardar.» y **ningún pago nuevo**.

| Dato | Valor |
| :--- | :---- |
| Hora del envío (tu reloj, Chile) | 23:58:23 (hora dicha por el desarrollador para C4) |
| Aviso en pantalla (texto) | No informado por separado; la línea `INFO` del servidor confirma el rechazo (C5) |
| ¿Se creó algún pago? (revisa el listado de pagos) | No: ningún pago creado |

### C5. Lectura de `server.log` **[PA · Bash]**

```bash
desde $S "$DESDE_CL" | grep -o 'nivel=[A-Z]*' | sort | uniq -c
desde $S "$DESDE_CL" | grep 'nivel=ERROR' | grep -oE 'registrador=[^ ]+( metodo=[A-Z]+ ruta=[^ ]+)?' | sort | uniq -c
desde $S "$DESDE_CL" | grep 'nivel=INFO' | grep -c 'Envío sin token válido'
desde $S "$DESDE_CL" | grep 'nivel=INFO' | grep 'Envío sin token válido' | cut -c1-200
```

**Esperado:**

- Por nivel: **ningún `ERROR` nuevo** (salvo `registrador=root` con `OSError: write error`, ya clasificado en AUD-04-004), y los `INFO`.
- La línea `INFO` de C4: **al menos una**, con `metodo=POST ruta=/pagos/ingresar/ usuario=<tu id>` y `mensaje="Envío sin token válido; no se guardó nada"`. Si alguien tenía un formulario abierto al reiniciar, puede haber más: no son errores (`despliegue.md`, 3.9).
- Pega solo las líneas pedidas (cabecera y `INFO`), nunca el texto de una traza.

| Dato | Valor |
| :--- | :---- |
| Conteo por nivel desde `R` | `ERROR`: 1; `INFO`: 1 |
| `ERROR` por registrador (y ruta) | `root` ×1: `OSError: write error` a las 23:55:10 (ruido ya clasificado, AUD-04-004) |
| Líneas `INFO` «Envío sin token válido» (cuántas) y su cabecera | 1 (la de C4); la cabecera no se copió aquí |
| ¿La de C4 aparece (método, ruta, usuario)? | Sí: verificada por el desarrollador (método, ruta y usuario no se copian a este documento) |

Si C4 no deja la línea `INFO`, no es un error: anótalo y, al cerrar, el agente deja la fila de `despliegue.md`, 3.9, como «sin verificar» o la retira (decisión 5b, opción C).

### C6. Duplicados, línea base del día 0 **[PA · Bash]**

Compara los `POST /pedidos/nuevo/` que respondieron 302 en `access.log` con los pedidos nuevos de la base, en la misma ventana (desde `R` hasta ahora). Con el token, un envío repetido también responde 302 y termina en el pedido ya creado, así que `access.log` solo no distingue un duplicado de un repetido rechazado.

```bash
HASTA=$(date -u "+%F %T"); echo "ventana UTC: $DESDE -> $HASTA"
A=$(echo "$DESDE" | tr -d ' :-'); B=$(echo "$HASTA" | tr -d ' :-')
ventana "$A" "$B" | grep '"POST /pedidos/nuevo/ ' | grep -oE '" [0-9]{3} ' | sort | uniq -c
export DESDE HASTA
python manage.py shell <<'PY' | tail -n 1
import os
from datetime import datetime, timezone as tz
from django.db.models import Count
from pedidos.models import Pedido, RegistroEvento

fmt = '%Y-%m-%d %H:%M:%S'
a = datetime.strptime(os.environ['DESDE'], fmt).replace(tzinfo=tz.utc)
b = datetime.strptime(os.environ['HASTA'], fmt).replace(tzinfo=tz.utc)
eventos = RegistroEvento.objects.filter(momento__gte=a, momento__lt=b)
creado = eventos.filter(tipo='pedido_creado').count()
duplicado = eventos.filter(tipo='pedido_duplicado').count()
convertida = eventos.filter(tipo='cotizacion_convertida').count()
pedidos = Pedido.objects.filter(fecha_solicitud__gte=a, fecha_solicitud__lt=b)
grupos = (pedidos.values('cliente_id', 'resumen_pedido', 'valor_venta')
          .annotate(n=Count('id')).filter(n__gt=1).count())
print('pedidos_nuevos=%d eventos_creado=%d eventos_duplicado=%d eventos_convertida=%d grupos_repetidos=%d'
      % (pedidos.count(), creado, duplicado, convertida, grupos))
PY
```

Solo imprime conteos: ninguna IP, nombre ni monto. Es de **solo lectura** (`filter` y `count`); no escribe en la base.

**Cómo se lee:**

- El primer bloque da los `POST /pedidos/nuevo/` por código en la ventana: los `302` son los pedidos creados **más** los envíos repetidos redirigidos; los `200` son formularios devueltos con aviso (validación, ítem fallido o token vencido, como el de C4); un `500` es motivo de la parte E.
- `eventos_creado` (`crear_pedido`) cuadra con los `302` cuando no hubo repetidos. `302 − eventos_creado` = envíos repetidos que el token redirigió (informativo, no es un defecto).
- `pedidos_nuevos` debe ser igual a `eventos_creado + eventos_duplicado + eventos_convertida` (las tres vías que crean un pedido). Si no coincide, anota los números y no concluyas.
- **`grupos_repetidos=0` es el criterio de «sin duplicados»:** grupos de pedidos con el mismo cliente, el mismo resumen y el mismo valor de venta creados dentro de la ventana. Es un criterio **provisorio** de esta evidencia, no el de la consulta histórica de la 06-04 (`PENDIENTE_DESARROLLADOR`). Dos pedidos legítimos iguales también cuentan: si sale mayor que 0, mira cuándo se crearon con la hora de `fecha_solicitud` antes de concluir.
- El guion queda probado solo en sintaxis y con líneas sintéticas: no se ejecutó contra la base.

| Dato | Valor |
| :--- | :---- |
| `POST /pedidos/nuevo/` por código (200 / 302 / otros) | Ninguno: no hubo ningún `POST /pedidos/nuevo/` desde `R` |
| `pedidos_nuevos`, `eventos_creado`, `eventos_duplicado`, `eventos_convertida` | 0, 0, 0, 0 |
| `grupos_repetidos` | 0 |

**Límite:** sin tráfico real en `/pedidos/nuevo/` (la lectura es de noche, antes del primer uso real del negocio), la línea base queda vacía y **no pone a prueba el criterio (iii)**. Lo ponen a prueba la lectura del día 7 (D4) y, si se hace, una lectura a demanda tras el primer uso real.

### C7. Cierre del día 0

- [x] Sin 500 en las pantallas; los tres formularios traen `token_envio` (C1).
- [x] `server.log` desde `R` sin `ERROR` nuevo (C5), o clasificados con la tabla de `despliegue.md`, 3.9. Un solo `ERROR`: `OSError: write error`, ya clasificado (AUD-04-004).
- [x] La línea `INFO` verificada o su estado explicado (C4 y C5). Verificada; `despliegue.md`, 3.9, actualizado el 2026-11-17.
- [x] Botón de `index.js` probado (C2: `bloqueado=true`, «Guardando…»).
- [ ] Caché de `index.js` probado: **sin probar** (ventana privada); queda para el Ctrl+F5 del cliente del 2026-11-17.
- [x] Sin pedidos duplicados en la línea base (C6): 0, pero sin tráfico en `/pedidos/nuevo/` (ver el límite en C6).

**Día 0 cerrado el 2026-11-16 (dicho por el desarrollador).** La iteración queda **«En curso» (subestado: en vigilancia, día 0 hecho)** (decisión del desarrollador del 2026-11-17: subestado de «En curso», no un estado nuevo): faltan la lectura del día 7 (parte D) y la limpieza de la réplica (parte F). La Épica 03 no se marca Terminada y ningún hallazgo pasa a «Resuelto» antes del día 7.

**Riesgo anotado (decisión 5 del 2026-11-06).** Con lecturas solo los días 0 y 7, **un problema de los días 1 a 6 solo se vería si el cliente lo reporta**. Además, la lectura del día 0 ocurre de noche, antes del primer uso real del negocio (inferido: es la hora de menor uso). **Sugerencia, sin decidir:** una lectura extra **a demanda** (con los mismos comandos de C5 y C6), por ejemplo el primer día de uso real tras `R` (~~viernes 2026-11-13~~ ~~miércoles 2026-11-18~~ martes 2026-11-17, después del Ctrl+F5 del cliente) o apenas el cliente avise de un «no se guardó» o de un botón que no responde. Cada lectura es corta, pero consume parte de los 100 s diarios de CPU de la consola.

---

## Parte D · Día 7 y criterio de cierre **[PA · Bash]**

> **Cambio del 2026-11-18 (RDA-021):** se canceló la lectura del día 7. D2 y D3 se reemplazaron por una **lectura anticipada** (dicha por el desarrollador) con ventana desde `R` (2026-11-17 02:48:12 UTC) hasta el 2026-11-18 17:22 UTC: 38 h 34 min (calculado). D1 («ya pasaron 7 días») no se cumplió y queda superado, sin borrar. D4 y D5 se llenaron con la misma ventana. Los guiones de abajo se conservan como estaban; las celdas con datos no informados lo dicen.

Se hace ~~el **jueves 2026-11-19 por la noche**~~ ~~el **martes 2026-11-24 por la noche**~~ **desde el lunes 2026-11-23 a las 23:48:12 (hora de Chile; 02:48:12 UTC del 11-24), o el martes 2026-11-24 en adelante**, siete días después de `R` o más tarde (corrección del 2026-11-17: `R` fue el lunes 2026-11-16 a las 23:48:12; el filtro de D1 compara con `R` + 7 días, no con la hora del día). **Es la única lectura de la semana además de la del día 0.** Cubre toda la semana: de `R` a ahora.

### D1. Preparación

```bash
LIMITE=$(date -u -d "$DESDE UTC +7 days" "+%F %T"); HASTA=$(date -u "+%F %T")
echo "R: $DESDE UTC | límite de 7 días: $LIMITE | ahora: $HASTA"
[[ "$HASTA" > "$LIMITE" || "$HASTA" == "$LIMITE" ]] && echo "ya pasaron 7 días" || echo "AÚN NO pasan 7 días: espera"
A=$(echo "$DESDE" | tr -d ' :-'); B=$(echo "$HASTA" | tr -d ' :-'); export DESDE HASTA
```

Usa la preparación de C0 (con `S`, `D`, `desde`, `ventana`, `DESDE_CL` y `DESDE` de B6). **Esperado:** `ya pasaron 7 días`.

### D2. `server.log` de la semana

```bash
desde $S "$DESDE_CL" | grep -o 'nivel=[A-Z]*' | sort | uniq -c
desde $S "$DESDE_CL" | grep 'nivel=ERROR' | grep -oE 'registrador=[^ ]+( metodo=[A-Z]+ ruta=[^ ]+)?' | sort | uniq -c
desde $S "$DESDE_CL" | grep 'nivel=ERROR' | grep -oE '^[0-9-]+ [0-9:]+' | sort | uniq -c
desde $S "$DESDE_CL" | grep 'nivel=INFO' | grep -c 'Envío sin token válido'
desde $S "$DESDE_CL" | grep 'nivel=ERROR' | grep -E 'Un ítem (del pedido|de la cotización)' | grep -oE '^[0-9-]+ [0-9:]+|ruta=[^ ]+' | paste -d' ' - -
for f in "$S" "$S".*; do [ -f "$f" ] && zcat -f "$f"; done | awk -v d="$DESDE_CL" '/^20[0-9][0-9]-[0-9][0-9]-[0-9][0-9] [0-9:]+ \*\*\* Starting uWSGI/ && substr($0,1,19) >= d { print substr($0,1,19), "Starting uWSGI" }' | sort
```

**Esperado:** ningún `ERROR` nuevo de `django.request` ni de `pedidos.views` en las rutas modificadas, descontando lo ya clasificado (`registrador=root` con `OSError: write error`, AUD-04-004) y los `ERROR` de ítem fallido que se expliquen (aviso en pantalla, respuesta 200; ver E). El tercer comando da la **hora** de cada `ERROR` para cruzarla con lo que reporte el cliente. El último lista los reinicios de la semana: debe estar el de `R` y ningún otro inesperado (anótalos aparte; el informe C2 de la 00-06 del 2026-11-20 los contará; cada reinicio extra también deja fuera de la regla de tiempos y de 5xx sus primeros 60 s). El comando nuevo lista la **hora (Chile) y la ruta** de cada `ERROR` de ítem fallido: los de causa explicada no cuentan; **3 o más en 24 h sin causa explicada** se reproducen en la réplica antes de decidir (E1).

Para cada `ERROR` nuevo, clasifica con la tabla de `despliegue.md`, 3.9, y **anota solo el tipo y la hora**: nunca el texto de la traza. Si hace falta la traza: `grep "^AAAA-MM-DD HH:" $S | grep "ruta=/la/ruta/" | sed 's/#012/\n/g'` en la consola, sin copiarla.

| Dato | Valor |
| :--- | :---- |
| Conteo por nivel (semana) | No informado |
| `ERROR` por registrador y ruta | Ningún `ERROR` nuevo, salvo el `OSError` ya clasificado (AUD-04-004); cantidad, registrador y rutas: no informados |
| Horas de los `ERROR` | No informadas |
| `INFO` «Envío sin token válido» (cuántas) | No informado |
| Reinicios de uWSGI desde `R` | No informado |
| Clasificación de cada `ERROR` (tipo y hora) | `OSError: write error` (AUD-04-004, sin acción); ningún otro. Horas: no informadas |
| `ERROR` de ítem fallido: hora y ruta, y cuáles tienen causa explicada | Ninguno (deducido de «sin `ERROR` nuevo salvo el `OSError`») |

### D3. `access.log` de la semana

```bash
ventana "$A" "$B" | grep -E '"(GET|POST) /(pedidos/nuevo|pedido/editar|cotizaciones/nueva|cotizaciones/editar|cotizaciones/convertir|pagos/ingresar)/' | sed -E 's/.*"(GET|POST) ([^ ?]*)[^"]*" ([0-9]{3}) .*/\1 \2 \3/; s#/[0-9]+/#/N/#' | sort | uniq -c
ventana "$A" "$B" | grep -oE '" 5[0-9]{2} ' | sort | uniq -c
ventana "$A" "$B" | grep -E '"(GET|POST) /(pedidos/nuevo|cotizaciones/nueva|pagos/ingresar(/[0-9]+)?)/[ ?]' | awk '{ if (match($0,/response-time=[0-9.]+/)) { rt=substr($0,RSTART+14,RLENGTH-14)+0; n++; if (rt>max) max=rt; if (rt>2) { match($0,/\[[^ ]+/); t=substr($0,RSTART+1,RLENGTH-1); match($0,/"(GET|POST) [^ ?]*/); q=substr($0,RSTART+1,RLENGTH-1); match($0,/" [0-9][0-9][0-9] /); c=substr($0,RSTART+2,3); printf "mayor_de_2s %s %s %s %s\n", t, q, c, rt } } else faltan++ } END { printf "con_response_time=%d sin_response_time=%d max=%s\n", n+0, faltan+0, max+0 }'
ventana "$A" "$B" | grep -E '" 5[0-9]{2} ' | sed -E 's/.*\[([0-9]+\/[A-Za-z]+\/[0-9]+:[0-9:]+) [^]]*\] "(GET|POST) ([^ ?]*)[^"]*" ([0-9]{3}) .*/\1 \2 \3 \4/; s#/[0-9]+/#/N/#' | sort -k3,3 -k1,1
```

**Esperado:**

- El primer bloque: método, ruta (con `N` en lugar del número) y código, con su conteo. **Ningún `500`** en las rutas de creación y edición.
- El segundo: todos los `5xx` de la semana, por código. En la recarga de `R` pueden salir `502` (unos 10 s, AUD-04-002); anótalos aparte.
- El tercero (**criterio de tiempos, decisión del 2026-11-06**): lista las respuestas de `GET` y `POST` de crear pedido, crear cotización e ingresar pago que **pasaron de 2 s**, con su hora **UTC** (`dd/Mon/aaaa:hh:mm:ss`), método, ruta (con `N` por el número), código y segundos; la última línea da cuántas respuestas traían `response-time=`, cuántas no, y el máximo. **No cuentan** las de la recarga: las de los primeros 60 s después de `R` o de otro reinicio de D2 (el arranque en frío midió de 5,6 a 9 s, AUD-04-005; la regla de 60 s es la lectura del agente). Se supone el campo en segundos: si **todas** salen mayores de 2, no lo está; anótalo. Un `POST` de crear pedido con imagen puede tardar más sin ser un defecto: mira su causa antes de concluir.
- **Si `con_response_time=0`** (el campo no está en `access.log`): se anota, y el criterio (iv) queda en los `5xx` (decisión del 2026-11-06). El campo `response-time=` consta solo como nombre en `definicion-epica-13.md` y por las mediciones de AUD-04-005; su formato **no está documentado ni se probó contra el archivo real**: si falta o sale raro, pega `tail -n 1` del `access.log` con la IP recortada.
- El cuarto: cada `5xx` de la semana con su hora UTC, método, ruta y código, ordenado por ruta y hora, para ver si hay dos o más de la misma ruta en menos de 24 h (E1). Convierte la hora a Chile restando 3 horas.

| Dato | Valor |
| :--- | :---- |
| Rutas de creación y edición por método y código | No informado por separado; sin `5xx` en ninguna ruta (dicho) |
| `5xx` de la semana por código (y cuántos son de la recarga) | Ninguno (dicho) |
| Respuestas de las tres rutas de más de 2 s (hora, ruta, código y segundos), sin contar la recarga; `con_response_time`, `sin_response_time` y máximo | `/pagos/ingresar/`: de **2,7 a 8,0 s** el 2026-11-17 entre las 02:55 y las 02:58 UTC (las pruebas del día 0; entre unos 7 y 11 minutos después de `R`, calculado: fuera de los 60 s de la recarga). Cuántas respuestas, cuántas traían `response-time=`, el máximo global y si hubo otras de más de 2 s: no informados |
| `5xx` con hora y ruta (para la regla de 24 h) | Ninguno |

### D4. Duplicados de la semana (302 contra pedidos nuevos)

```bash
ventana "$A" "$B" | grep '"POST /pedidos/nuevo/ ' | grep -oE '" [0-9]{3} ' | sort | uniq -c
python manage.py shell <<'PY' | tail -n 1
import os
from datetime import datetime, timezone as tz
from django.db.models import Count
from pedidos.models import Pedido, RegistroEvento

fmt = '%Y-%m-%d %H:%M:%S'
a = datetime.strptime(os.environ['DESDE'], fmt).replace(tzinfo=tz.utc)
b = datetime.strptime(os.environ['HASTA'], fmt).replace(tzinfo=tz.utc)
eventos = RegistroEvento.objects.filter(momento__gte=a, momento__lt=b)
creado = eventos.filter(tipo='pedido_creado').count()
duplicado = eventos.filter(tipo='pedido_duplicado').count()
convertida = eventos.filter(tipo='cotizacion_convertida').count()
pedidos = Pedido.objects.filter(fecha_solicitud__gte=a, fecha_solicitud__lt=b)
grupos = (pedidos.values('cliente_id', 'resumen_pedido', 'valor_venta')
          .annotate(n=Count('id')).filter(n__gt=1).count())
print('pedidos_nuevos=%d eventos_creado=%d eventos_duplicado=%d eventos_convertida=%d grupos_repetidos=%d'
      % (pedidos.count(), creado, duplicado, convertida, grupos))
PY
python manage.py shell -c "from django.contrib.sessions.models import Session; print('sesiones:', Session.objects.count())" | tail -n 1
```

Es el mismo guion de C6, ahora con la semana completa (se lee igual). El último comando es opcional: compara las filas de `django_session` con la línea base de B2.

| Dato | Valor |
| :--- | :---- |
| `POST /pedidos/nuevo/` por código (semana) | No informado |
| `pedidos_nuevos`, `eventos_creado`, `eventos_duplicado`, `eventos_convertida` | **11, 10, 1, 0** (11 = 10 + 1 + 0: cuadra). El `pedido_duplicado` es el pedido #1015 (AUD-02-006, dicho por el desarrollador) |
| `grupos_repetidos` | **0** |
| Filas de `django_session` ahora (opcional) | No informado |

### D5. Criterio de cierre

La iteración se cierra cuando **todas** estas casillas están marcadas, o cada excepción queda explicada por escrito. Cada una remite a la lectura que la prueba.

- [x] **(i)** Siete días desde `R` sin `ERROR` nuevo de `django.request` ni de `pedidos.views` en las rutas modificadas, descontando lo ya clasificado y los `ERROR` de ítem fallido de causa explicada; **3 o más en 24 h sin causa explicada** no se cierran hasta reproducirlos en la réplica (D2).
- [x] **(ii)** Ningún `5xx` en las rutas de creación y edición (D3). Un `5xx` suelto es aislado: se investiga y, si queda explicado, cuenta como excepción explicada (no obliga a retroceder).
- [x] **(iii)** Ningún pedido, cotización ni pago duplicado en la ventana: `grupos_repetidos=0` y las cuentas de D4 cuadran (D4). `access.log` solo **no** decide este punto.
- [ ] **(iv)** **Ninguna respuesta de `GET` o `POST` de crear pedido, crear cotización e ingresar pago pasa de 2 s, sin contar la recarga** (D3; umbral del desarrollador, 2026-11-06). Si `access.log` no trae `response-time=`, se anota y este criterio queda en los `5xx` de (ii).
- [x] **(v)** La línea `INFO` verificada (C4 y C5) o su estado explicado.
- [ ] Nadie reportó un doble envío, un «no se guardó» ni un botón que no responde durante la semana (dicho por el desarrollador).

| Criterio | Resultado | Excepción explicada |
| :------- | :-------- | :------------------ |
| (i) `ERROR` nuevos | Cumple: ninguno nuevo; solo el `OSError` ya clasificado (AUD-04-004) | Se aplicó a la lectura anticipada de 38 h 34 min, no a siete días (RDA-021) |
| (ii) `5xx` en creación y edición | Cumple: ningún `5xx` | Igual que (i) |
| (iii) duplicados | Cumple: `grupos_repetidos=0` y 11 = 10 + 1 + 0 | El `pedido_duplicado` (#1015) es del evento de duplicar un pedido, no un envío repetido (AUD-02-006, dicho). El conteo de `POST /pedidos/nuevo/` con 302 de `access.log` no se informó |
| (iv) tiempos | **No cumple:** `/pagos/ingresar/` tardó de 2,7 a 8,0 s el 2026-11-17 de 02:55 a 02:58 UTC (pruebas del día 0) | **Excepción por decisión del desarrollador.** Causa inferida: N+1 al armar el selector de pedidos; igual en `v0.3-doble-envio` (dicho): no es una regresión de la Fase 3 → AUD-05-011. Lectura de código del agente, sin ejecutar: `PagoForm` usa `Pedido.objects.all()` sin `select_related('cliente')` y `Pedido.__str__` lee `cliente.nombre` (`forms.py:89`, `models.py:61`) |
| (v) línea `INFO` | Cumple: verificada el día 0 (C4 y C5) | — |
| Reportes del cliente | El cliente reportó que un pago «no se guardó» (día y hora: no informados) | Defecto anterior, igual en `v0.3-doble-envio` (dicho) → AUD-05-010. Regla E: **sin retroceso**; «formulario que no guarda» se exceptúa por decisión del desarrollador, porque no es una regresión de esta etiqueta |

Con (iv) y el reporte del cliente como excepciones explicadas, el desarrollador dio la iteración por cerrada el 2026-11-18 (RDA-021).

Con esto se cierra la parte de servidor de AUD-04-001 (`auditoria-tecnica.md`) y el criterio de término de la Épica 03. El agente deja después la bitácora de producción, la fila de `despliegue.md`, sección 5, y las notas fechadas.

---

## Parte E · Retroceso (solo si se cumple la regla)

### E1. Regla (decisión 6 y ronda final, 2026-11-06)

> **Resultado (2026-11-18):** regla E aplicada a la lectura anticipada: **sin retroceso** (dicho por el desarrollador). Un «formulario que no guarda» se exceptuó por decisión suya, porque el defecto es anterior a `v3.1-integridad` (AUD-05-010, igual en `v0.3-doble-envio`). Las partes E2 y E3 no se ejecutaron.

| Qué aparece | ¿Retroceder? | Qué hacer |
| :---------- | :----------- | :-------- |
| **Datos incorrectos o perdidos** (montos, pedidos, pagos) | **Sí**: detén, avisa y evalúa el caso 3 (restaurar) | Parte E3 |
| **5xx repetido**: 2 o más en 24 h en la misma ruta (de una vista modificada), sin contar la recarga de unos 10 s ni las líneas ya clasificadas (`OSError`). También un formulario que no guarda | **Sí**: caso 1 | Parte E2 |
| **Un 5xx suelto** (uno solo en 24 h en esa ruta) | **No**: es aislado | Se investiga: hora y ruta con el listado de D3; traza en `server.log` (`despliegue.md`, 3.9); se anota el tipo y la hora |
| **`ERROR` de ítem fallido**, con el aviso en pantalla y respuesta 200: menos de 3 en 24 h, o de causa explicada | **No** (los de causa explicada no cuentan) | Saca la traza (`despliegue.md`, 3.9) y anota solo el tipo y la hora |
| **3 o más `ERROR` de ítem fallido en 24 h sin causa explicada** | **Se reproduce en la réplica antes de decidir** (no es retroceso automático) | Reprodúcelo; si es un defecto real que guarda mal los datos, es el caso «datos incorrectos» de la primera fila |
| Líneas `INFO` de rechazo («Envío sin token válido») | No: sin acción | — |

Todo `ERROR` nuevo se clasifica con la tabla de `despliegue.md`, 3.9, **antes** de decidir. Los números son decisión del desarrollador del 2026-11-06 (ya no hay `PENDIENTE_DESARROLLADOR`). **Cómo se cuenta:** las ventanas de 24 h se miran con el listado de `5xx` de D3 (hora UTC; resta 3 horas para Chile) y con el de `ERROR` de ítem fallido de D2 (hora de Chile). Con lecturas solo los días 0 y 7, la regla se evalúa **al leer**: un problema del día 3 se resolvería el día 7 o cuando el cliente lo reporte (riesgo aceptado, decisión 5); en cualquier lectura a demanda se aplica igual. La recarga de `R` no cuenta (los `502` de unos 10 s; los primeros 60 s). Dos consecuencias a confirmar por el desarrollador: la regla se aplica a las rutas de las vistas modificadas, y un `OSError` no aparece como `5xx` en `access.log` (se vio como 499 o `SIGPIPE`), así que ya queda fuera.

**Para contar en cualquier momento** **[PA · Bash]** (usa la preparación de C0, con `S`, `D`, `desde`, `ventana`, `DESDE_CL` y `DESDE`):

```bash
HASTA=$(date -u "+%F %T"); A=$(echo "$DESDE" | tr -d ' :-'); B=$(echo "$HASTA" | tr -d ' :-')
ventana "$A" "$B" | grep -E '" 5[0-9]{2} ' | sed -E 's/.*\[([0-9]+\/[A-Za-z]+\/[0-9]+:[0-9:]+) [^]]*\] "(GET|POST) ([^ ?]*)[^"]*" ([0-9]{3}) .*/\1 \2 \3 \4/; s#/[0-9]+/#/N/#' | sort -k3,3 -k1,1
desde $S "$DESDE_CL" | grep 'nivel=ERROR' | grep -E 'Un ítem (del pedido|de la cotización)' | grep -oE '^[0-9-]+ [0-9:]+|ruta=[^ ]+' | paste -d' ' - -
```

### E2. Caso 1 · Volver el código **[PA · Bash]** y **[PA · Panel]**

Sin migraciones que deshacer. Anota la hora de inicio (Chile): la meta es menos de 15 minutos (`retroceso.md`).

```bash
cd "$PROYECTO"; source "$VENV/bin/activate"
git describe --tags
git checkout v0.3-doble-envio
git describe --tags
python manage.py collectstatic --noinput | tail -n 2
python manage.py check
```

Después, **[PA · Panel]**: pestaña **Web** → **Reload**. Y de nuevo **[PA · Bash]**:

```bash
grep -c 'bloquearBoton' "$PROYECTO/staticfiles/pedidos/js/index.js"
```

**Esperado:** el primer `describe` dice `v3.1-integridad`; el segundo, exactamente `v0.3-doble-envio`; `collectstatic` termina con `N static files copied`; `check` sin problemas; el `grep` final da `0` (el `index.js` anterior no tiene `bloquearBoton`). Verifica las tres pantallas y el registro de errores (`despliegue.md`, 3.7) y anota la `R` del retroceso con la misma regla (`Starting uWSGI`).

Una sesión con la clave `tokens_envio` no debería molestar al código anterior, que no la lee (**inferido, no ensayado**): anota si pasó algo raro con las sesiones abiertas.

| Dato | Valor |
| :--- | :---- |
| Motivo (regla E1) y hora de inicio (Chile) | … |
| `describe` antes / después | … |
| `collectstatic` y conteo de `bloquearBoton` | … |
| `R` del retroceso y resultado de las tres pantallas | … |
| Minutos totales | … |

Agrega la fila en `../../../../docs/operacion/retroceso.md`, sección 6, y deja la etiqueta publicada sin moverla ni borrarla (`despliegue.md`, sección 1).

### E3. Caso 3 · Datos dañados

**Se pierde todo lo registrado después del respaldo de A2** (pedidos, pagos, cambios de estado). Úsalo solo si el caso 1 no basta. Sigue `retroceso.md`, sección 4, con el volcado de A2 (nombre y SHA-256 de la tabla de A2) y avisa al equipo de qué debe volver a ingresar.

| Dato | Valor |
| :--- | :---- |
| Motivo (datos incorrectos: cuáles, sin cifras de clientes) | … |
| Volcado usado (nombre y SHA-256) | … |
| Resultado y qué debió volver a ingresarse | … |

---

## Parte F · Limpieza de la réplica y AUD-05-002 (último paso)

> **Hecha el 2026-11-18** (dicho por el desarrollador), sin esperar el día 7 (RDA-021). F1: se usó un respaldo nuevo, hecho para la réplica.

**Solo después de cerrar la parte D** (decisión 7): la réplica sigue disponible durante la semana para reproducir cualquier error. Con este paso se cierra la Épica 03.

### F1. Qué respaldo usar

**Es la única decisión que falta** (`PENDIENTE_DESARROLLADOR`, sin decidir): el texto de AUD-05-002 y del registro dice «con el respaldo del 2026-11-04 00:12:37, sin respaldo nuevo». Con la decisión 2 habrá uno del día del despliegue, y al llegar aquí habrá además un semanal más reciente. Opciones: (a) el del despliegue; (b) el semanal verificado más reciente (más cercano al estado real de producción); (c) el del 2026-11-04, como dice hoy el texto. Anota cuál usas y por qué.

| Dato | Valor |
| :--- | :---- |
| Respaldo elegido (nombre, SHA-256, tamaño) | `respaldo_18-11-2026_14-26-45.sql` (2026-11-18 14:26:45), 1.535.086 bytes, SHA-256 `774bda86774fa54b516d3cf4e92e2246827a9e8cc8b49a6aeef5e83a36625b35`; 19 de 19, `VÁLIDO` |
| Motivo | Motivo informado: «réplica». Es un respaldo nuevo: no es ninguna de las opciones (a), (b) ni (c) de arriba, y reemplaza el «sin respaldo nuevo» del texto de AUD-05-002 |

### F2. Trasladar el disco de Docker a D: (o cifrar C:) **[PC · PowerShell 7]**

1. Con Docker Desktop: *Settings → Resources → Advanced → Disk image location*, apúntalo a una carpeta de **D:** (la ruta exacta y el nombre del archivo dependen de tu versión de Docker Desktop: **no se pudo verificar**) y aplica el cambio. **No uses `docker compose down -v` ni borres `mysql_data`** (`../../../../AGENTS.md`, sección 5).
2. Comprueba el cifrado y la ubicación (`replica-local.md`, sección 2):

```powershell
manage-bde -status D:
Get-ChildItem "<ruta de Disk image location>" -Recurse -Filter *.vhdx | Select-Object FullName, Length
Get-ChildItem "$env:LOCALAPPDATA\Docker" -Recurse -Filter *.vhdx -ErrorAction SilentlyContinue | Select-Object FullName, Length
```

**Esperado:** `Protección activada` y `Porcentaje cifrado: 100,0 %` en D:; un `.vhdx` con ruta en D:; y el **último comando sin ningún `.vhdx` con datos en C:** (la ruta del último comando es la habitual de Docker Desktop, pero no se verificó en tu equipo: si no existe, revisa la carpeta que indique Docker).

| Dato | Valor |
| :--- | :---- |
| `manage-bde -status D:` (protección y porcentaje) | «Cifrado completo», 100,0 %, «Protección activada» |
| Ruta del `.vhdx` ahora (solo unidad y carpeta) | `D:\Docker\datos_nuevos_nov_2026\DockerDesktopWSL` |
| ¿Queda un `.vhdx` con datos en C:? | **No** (sin `.vhdx` en C:). Queda una copia vieja de 40,3 GB en `D:\Docker\datos`, también en D: y cifrada; borrarla: `PENDIENTE_DESARROLLADOR` |

### F3. Refrescar la réplica **[PC · PowerShell 7]**

Sigue `replica-local.md`, sección 9. **Revisa dos veces el nombre de la base: solo `manzagrafica_replica`.** Este refresco también borra los datos de prueba de las revisiones de la 03-03 y la 03-04.

```powershell
docker compose exec db sh -c 'exec mysql -uroot -p"$MYSQL_ROOT_PASSWORD" -e "DROP DATABASE manzagrafica_replica; CREATE DATABASE manzagrafica_replica CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"'
$t = Measure-Command { cmd /c "docker compose exec -T db sh -c ""exec mysql -uroot -p`$MYSQL_ROOT_PASSWORD manzagrafica_replica"" < ""<ruta del volcado de F1>""" }
"Código: $LASTEXITCODE · Segundos: $([math]::Round($t.TotalSeconds, 1))"
$env:DB_NAME = 'manzagrafica_replica'
python manage.py showmigrations pedidos | Select-Object -Last 2
docker compose exec db sh -c 'exec mysql -uroot -p"$MYSQL_ROOT_PASSWORD" -e "SELECT COUNT(*) AS tablas FROM information_schema.tables WHERE table_schema = ''manzagrafica_replica'';"'
```

**Esperado:** código `0`; la última migración aplicada es `[X] 0007_registroevento`; `tablas = 19` (las 19 de `verificar_respaldo.py`). Anota la fila en la tabla de `replica-local.md`, sección 9 (fecha del refresco, volcado en hora de Chile, segundos y paridad).

### F4. Repetir el conteo de pedidos sin ítems **[PC · PowerShell 7]**

Repite las consultas 1 a 3 de la «Evidencia P3» de la [iteración 03-02](../iteracion-03-02-erradicacion-supresion-silenciosa.md) sobre la réplica refrescada (solo `SELECT` y solo agregados; sin nombres, teléfonos ni montos). La primera ejecución fue el 2026-11-04 (888 pedidos, 126 sin ítems, 38 sin ítems posteriores al primero con ítems; 27 cotizaciones, 0 sin ítems) sobre un volcado del 2026-10-25; ahora el volcado es más reciente.

| Dato | Valor |
| :--- | :---- |
| Pedidos, sin ítems, sin ítems posteriores al primero con ítems | **994, 127, 39** (2026-11: 1). Antes (2026-11-04, volcado del 2026-10-25): 888, 126, 38. Indicio, sin concluir |
| Cotizaciones y sin ítems | **33 y 0**. Antes: 27 y 0 |

| Cierre de la parte F | Valor |
| :------------------- | :---- |
| Refresco (código y segundos) y tablas | Código **0**, **4,4 s**, **19 tablas**; última migración `0007` |
| AUD-05-002: disco en D: y sin `.vhdx` en C: | **Cumple:** disco en `D:\Docker\datos_nuevos_nov_2026\DockerDesktopWSL`, sin `.vhdx` en C:, D: cifrada al 100,0 %. **Cierra AUD-05-002** |
| Conteo de F4 repetido | Hecho (ver F4) |

---

## Lo que no se pudo verificar

- **Producción:** qué etiqueta corre hoy, el contenido de `server.log` y `access.log` y el formato exacto de las líneas de `access.log`. **`response-time=`:** consta solo como nombre de campo en `definicion-epica-13.md` y por las mediciones de AUD-04-005; no hay formato ni línea de ejemplo documentados. Nada de esta evidencia se ejecutó.
- **Los guiones de las partes C y D:** `ventana` se probó solo con líneas sintéticas (GNU awk); el `sed` de rutas, el listado de `5xx`, el listado de `ERROR` de ítem fallido y el filtro de tiempos de más de 2 s, también solo con líneas sintéticas (con GNU awk 5.0; en el primer intento una variable llamada `sin` chocaba con la función `sin` de awk y se renombró); el script de Python se revisó solo en sintaxis (Python 3.13) y no se ejecutó contra ninguna base. Sus nombres de campo (`fecha_solicitud`, `momento`, `tipo`, `cliente_id`, `resumen_pedido`, `valor_venta`) salen de `models.py`.
- **El filtro de zona horaria:** la conversión Chile → UTC es una suma de 3 horas (UTC-3 en noviembre), no una consulta a la base de zonas horarias.
- **La prueba del botón (C2) y la línea `INFO` (C4):** el orden de los controladores de `submit` y de la revisión del token sale de leer `index.js` y `views.py`, no de verlos en producción.
- **El criterio de «duplicado»** (`grupos_repetidos`) es provisorio; la consulta histórica y su criterio exacto son de la 06-04.
- **Las rutas del disco de Docker** (parte F): dependen de tu versión de Docker Desktop.
- **`git tag`:** no se pudo comprobar que `v3.1-integridad` esté libre (el agente no ejecuta `git tag`); lo comprueba A3.
- **Horas de uso del cliente entre semana:** sigue sin medirse; la ventana de 20:00 a 23:00 es decisión del desarrollador.
- **Al reprogramar (2026-11-16):** dichos por el desarrollador y no verificados: producción en `v0.3-doble-envio`, medición de la 00-07 no hecha y web app con vencimiento el 2026-12-13. No sé si se hizo el semanal de hacia el 11-10 u 11 ni si el cliente recibió un aviso para el 11-12. El guion ajustado de la parte D de la 00-07 se probó solo con registros sintéticos.
- **Día 0 (2026-11-17):** todo lo de las partes A a C es dicho por el desarrollador, de sus consolas; el agente no vio ninguna salida. Quedaron sin informar las filas listadas en la desviación 6. Tampoco sé el contenido de `server.log` ni de `access.log` fuera de lo que el desarrollador resumió, ni el día, el canal y la hora del aviso, ni si el semanal de hacia el 2026-11-10 u 11 se hizo. El hallazgo AUD-05-009 sale de la lectura del código del agente (sin ejecutar) y de lo dicho por el desarrollador (idéntico en `v0.3-doble-envio`).
- **Lectura anticipada y parte F (2026-11-18):** todo lo de D2 a D5 y F es dicho por el desarrollador, de sus consolas; el agente no vio ninguna salida. No se informaron: el conteo por nivel, las horas y las rutas de los `ERROR`; los reinicios de uWSGI; los `POST /pedidos/nuevo/` por código y los 302 de `access.log`; las respuestas de más de 2 s fuera de `/pagos/ingresar/`, cuántas traían `response-time=` y el máximo global; las sesiones; el código de salida de la verificación del respaldo del 2026-11-18; la comprobación de paridad del refresco; y el día y la hora del «no se guardó» del cliente. La causa de AUD-05-010 y de AUD-05-011 sale de lectura de código, no de una ejecución ni de una medición. Que el defecto sea igual en `v0.3-doble-envio` es dicho por el desarrollador, no verificado.

## Respuesta del desarrollador

Partes A a C respondidas el 2026-11-17 (datos dichos por el desarrollador, hora de Chile) y consolidadas en las tablas de arriba. Puntos propios del día 0:

- **00-07:** medida el 2026-11-16 hacia las 23:13; 12 días con registro (2026-11-04 a 2026-11-16), todos con `segundos_repetidos=0`; 2026-11-08 y 2026-11-17 (UTC) con `lineas=0`: sin medir. Cumple.
- **Pruebas:** 267, `OK (expected failures=9)`; `check --deploy` con `W004 W008 W009 W012 W016`; `makemigrations` sin cambios; sin diferencias en migraciones, `../../../../requirements.txt` ni `settings.py`.
- **Respaldo:** `respaldo_16-11-2026_23-34-18.sql`, 1.525.277 bytes, 19 de 19, `VÁLIDO`, código 0.
- **Etiqueta:** `v3.1-integridad` sobre `7e14398` (objeto `c05a16b8fde34cd5f9438055f9f950e826009e96`); retroceso `v0.3-doble-envio` (`e68f87212245679d68ba8340db46cd9c3218419d`).
- **Servidor:** antes, `5dc82a8`, 106 sesiones, 23:43:18; después, `collectstatic` 1 archivo y `check` limpio. **`R` = 2026-11-16 23:48:12.**
- **Día 0:** C1 sin 500 y `token_envio` en las tres pantallas; C2 `bloqueado=true` y «Guardando…» (ventana privada); C4 a las 23:58:23, línea `INFO` verificada y ningún pago creado; C5 1 `ERROR` (`root`, `OSError: write error`, 23:55:10) y 1 `INFO`; C6 sin `POST /pedidos/nuevo/` y todos los conteos en 0.
- **Hallazgo nuevo:** AUD-05-009 (Baja, Épica 08), idéntico en `v0.3-doble-envio`: no es una regresión.
- **Pendientes de esta evidencia:** parte D (día 7), parte E (solo si se cumple su regla) y parte F (limpieza de la réplica).

**Respuesta del 2026-11-18** (dicha por el desarrollador, hora de Chile; el agente no vio ninguna salida):

- **Decisión:** se eliminan las esperas de 3, 5 y 7 días (RDA-021). Se cancela la lectura del día 7 y la 03-05 y la Épica 03 pasan a Terminada.
- **Parte D (lectura anticipada, de `R` al 2026-11-18 17:22 UTC):** D2 y D3, sin `ERROR` nuevo salvo el `OSError` ya clasificado (AUD-04-004) y sin `5xx`. D4, pedidos nuevos 11, `creado` 10, `duplicado` 1 (#1015, AUD-02-006), `convertida` 0 y `grupos_repetidos` 0. D5: (i), (ii), (iii) y (v) cumplen; **(iv) no cumple** (`/pagos/ingresar/` tardó de 2,7 a 8,0 s el 2026-11-17 de 02:55 a 02:58 UTC, pruebas del día 0; causa inferida N+1, igual en `v0.3-doble-envio`: excepción, AUD-05-011). El «no se guardó» de un pago que reportó el cliente es AUD-05-010, igual en `v0.3-doble-envio`.
- **Regla E:** sin retroceso; «formulario que no guarda» se exceptúa por decisión del desarrollador.
- **Parte F:** respaldo nuevo `respaldo_18-11-2026_14-26-45.sql` (1.535.086 bytes, 19 de 19, `VÁLIDO`; SHA-256 en F1); refresco en 4,4 s, código 0, 19 tablas, migración `0007`; F4: 994 pedidos, 127 sin ítems, 39 sin ítems posteriores al primero con ítems (2026-11: 1), 33 cotizaciones, 0 sin ítems (antes 888, 126, 38: indicio, sin concluir); disco de Docker en `D:\Docker\datos_nuevos_nov_2026\DockerDesktopWSL`, sin `.vhdx` en C:, D: cifrada al 100,0 % y con protección activada; queda una copia vieja de 40,3 GB en `D:\Docker\datos`, también cifrada. **AUD-05-002 cerrado.**
- **Pendientes de esta evidencia (2026-11-18):** ninguno. Fuera de ella quedan AUD-05-010 (destino: 04-01), AUD-05-011 (sin iteración) y el borrado de la copia vieja de `D:\Docker\datos`.
