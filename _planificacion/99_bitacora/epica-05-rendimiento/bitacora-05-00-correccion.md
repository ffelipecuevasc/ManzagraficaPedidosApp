# Bitácora 05-00 · Corrección de la evidencia de producción

- **Fecha:** 2026-11-30
- **Agente:** Claude Code (Sonnet 5.5)
- **Estado final:** En revisión (tramo documental). **La iteración 05-00 pasa a `En curso`** por indicación del desarrollador (2026-11-30): faltan el script, la medición de consultas y el cierre.
- **Corrige a:** [bitacora-05-00-produccion](bitacora-05-00-produccion.md) (entregada en el commit anterior; **no se edita**, `_planificacion/README.md`, 5.4). Donde esta bitácora y aquella difieran, **vale esta**.
- **Alcance:** **solo documentos.** Sin código, migraciones, pruebas, commit, etiqueta ni consultas a bases o servidor. Ninguna cifra la obtuvo el agente: las dio el desarrollador desde la consola de producción el 2026-11-30.
- **Rótulos:** **[consola]** cifra que el desarrollador sacó de los registros y pasó al agente (el agente no vio la salida cruda); **[dicho]** dato o decisión dicha por el desarrollador, sin salida; **[inferido]** cálculo o conclusión del agente, no comprobada; `PENDIENTE_DESARROLLADOR` no consta y no se inventó.
- **Privacidad:** solo conteos, tiempos y rutas normalizadas. Sin IP ni cadena de consulta (AUD-04-003; `AGENTS.md`, 7.4).

## Resumen

El desarrollador aclaró el 2026-11-30 los puntos que la bitácora anterior dejó como «salvedades» y corrigió varias cifras. Cambia esto:

- **Se resuelven las tres salvedades.** El detalle de pedido sí cumple «fuera de los arranques solos ninguna de las tres vistas superó 2 s». El atípico de 56,8 s **no** es uno de los 13 arranques solos: es un caso aparte. Los arranques del 2026-10-27 (AUD-05-035) siguen sin explicar frente a la ventana, ver «Lo que sigue abierto».
- **Las 16 desconexiones quedan atribuidas por completo:** 11 en las siete pantallas y 5 en cambio de estado (2), descarga de respaldo (2) y editar pedido (1). **Los 63 `SIGPIPE` no son parte de las 16.** Hay una tercera fuente: `error.log` tiene 16 `OSError: write error` desde el 2026-10-28.
- **AUD-05-032 se ajusta:** Django carga en ≈ 2 s; el resto de la espera de un arranque solo lo pone la plataforma al despertar [inferido]. Para la 05-01, optimizar la carga de Django recorta **como máximo ≈ 2 s**.
- **AUD-05-033 y AUD-05-034 ganan cifras** (PDF y acceso), calculadas sobre **todos los registros disponibles**, no solo la ventana.
- **La parte F deja de estar pendiente:** CPU del Dashboard 0 % antes y 5 % después, como **tope**.
- **AUD-05-032 con destino 05-01 es una excepción explícita a la RDA-022.**

## Qué reemplaza esta bitácora

| Tema | Decía [bitacora-05-00-produccion](bitacora-05-00-produccion.md) | Dice ahora |
| :--- | :-------------------------------------------------------------- | :--------- |
| Detalle de pedido y 2 s | Salvedad 1: el máximo de 2,2 s no cuadra con «ninguna vista superó 2 s» | **Cuadra.** Ver «Tiempo de respuesta» |
| Atípico de 56,8 s | Salvedad 3: quizá el decimocuarto de los arranques solos | **Caso aparte**, no es la primera petición de un arranque. Ver «Arranques» |
| Rango de 4,5 a 8,0 s | Primera petición de los 13 arranques solos | Idem, **con una limitación**: `access.log` ordena por hora de término |
| Desconexiones fuera de las siete | 5, «rutas no informadas»; `SIGPIPE` no informado | 5 atribuidas; 63 `SIGPIPE` aparte; `error.log` con 16 |
| AUD-05-032 | Arranque en frío de 4,5 a 8,0 s, con un atípico | Sin el atípico; con el reparto Django ≈ 2 s y plataforma |
| AUD-05-033 | Sin mediana, ruta ni ventana | n = 15, mediana 5,0 s, máximo 12,2 s |
| AUD-05-034 | De 1 a 2,7 s, sin n | Cifras por tipo de petición (abajo); el rango anterior queda superado |
| Parte F | Pendiente de dato (D11) | 0 % antes y 5 % después |
| Estado de la 05-00 | Pendiente | **En curso** |
| Destino de AUD-05-032 | «La RDA-022 mandaría una Media a la Épica 14: `PENDIENTE_DESARROLLADOR`» | **Excepción explícita a la RDA-022** |

## Tiempo de respuesta: el detalle de pedido y los 2 s

| Dato | Valor | Rótulo |
| :--- | :---- | :----- |
| Respuesta del detalle de pedido de **2,2 s** (2026-11-06) | En un **arranque solo** (sin clic de recarga). Fue **espera en cola tras la primera petición**, no costo del detalle | [consola] |
| Respuesta del detalle de pedido de **5,51 s** (2026-11-07) | También en un **arranque solo** | [consola] |
| «Fuera de los arranques solos, ninguna de las tres vistas superó 2 s» | **Confirmada para las tres** (detalle de pedido, listado y trabajo semanal) | [consola] |

**Un detalle que no cuadra y queda anotado:** la tabla de tiempos del detalle de pedido (solo respuestas 200) trae un máximo de **2,2 s**, y ahora consta una respuesta de **5,51 s** del 2026-11-07. Si esa respuesta fue un 200, el máximo del detalle sería 5,51 s y no 2,2 s. **No se informó el código de la de 5,51 s.** Hasta que se aclare, la tabla conserva 2,2 s (con la advertencia) y no se corrige la cifra: `PENDIENTE_DESARROLLADOR`.

Las 6 respuestas del listado de más de 2 s siguen coincidiendo con arranques solos [consola].

## Arranques: el atípico de 56,8 s es un caso aparte

| Dato | Valor | Rótulo |
| :--- | :---- | :----- |
| Qué fue | Un `GET` al **listado de pedidos** que respondió **302**, el 2026-11-23. **No fue la primera petición de un arranque** | [consola] |
| Cuándo llegó | ≈ 2 s **antes** del arranque (13:08:48 UTC) | [consola] |
| Cuándo se respondió | A las 13:09:43 (UTC) | [consola] |
| Otras peticiones | Se atendían desde las 13:09:09; la primera, en 0,09 s | [consola] |
| Reparto del tiempo | Entre el arranque (13:08:48) y las primeras respuestas hay ≈ 21 s, y esta petición se respondió ≈ 34 s después de que otras ya se atendían | [inferido] (resta de las horas anteriores) |
| Causa | **Sin explicar** | [consola] |

Es un **caso aparte de los 13 arranques solos**: no está incluido en su rango ni en su mediana, y reemplaza cualquier redacción que lo trate como uno de ellos (los «13 solos» y el «atípico» son dos cosas distintas). No se agrega como hallazgo propio: su causa es desconocida y es una sola petición.

**Limitación [dicho]:** `access.log` ordena las líneas por la **hora de término** de cada petición. El rango de **4,5 a 8,0 s** de los 13 arranques solos puede **no incluir a la petición que llegó primero**, que pudo esperar más. Por eso es un rango de «lo que se registró primero», no un tope.

### Reparto de la espera de un arranque solo (para AUD-05-032 y la 05-01)

- **Django carga en ≈ 2 s** y **el resto de la espera lo pone la plataforma al despertar** [inferido]. Con el rango de 4,5 a 8,0 s, eso deja de ≈ 2,5 a ≈ 6 s fuera del código de la aplicación [inferido: resta].
- **Para la 05-01:** optimizar la carga de Django (importaciones, arranque) recorta **como máximo ≈ 2 s** de la primera petición tras un arranque solo [inferido]. El resto es el despertar de la plataforma y no depende del código.

## Desconexiones: atribución completa

| Dato | Valor | Rótulo |
| :--- | :---- | :----- |
| Desconexiones (499 de `access.log`) | **16** | [consola] |
| …en las siete pantallas | 11 (detalle de pedido 1, listado 5, trabajo semanal 2, panel 2, formulario de pago 1) | [consola] |
| …en cambio de estado | 2 | [consola] |
| …en descarga de respaldo | 2 | [consola] |
| …en editar pedido | 1 | [consola] |
| Tercera fuente: `error.log` | **16** `OSError: write error` desde el 2026-10-28 | [consola] |
| `SIGPIPE` de `server.log` | **63**; **no son parte de las 16** (ventana no precisada) | [consola] |
| Por día | Unos 0,47 las 16 en 34 días; unos 1,85 los 63 `SIGPIPE` si se tomara la misma ventana | [inferido] |

Los 499, los `Broken pipe` y los `OSError: write error` siguen coincidiendo por día y por ruta [consola]. **Ya no hay desconexiones sin atribuir.** El umbral y la conclusión **no cambian:** 16 < 20, **no concluyente por ruta** (D9).

**Denominadores de las tres rutas nuevas:** **cambio de estado: 202 peticiones** [consola]; 2 de 202 = 0,99 % [inferido]. Son **más que el trabajo semanal (146), pero no una pantalla:** es una acción con redirección (`POST` desde un botón), y por eso **no entra entre las tres vistas** ni cambia la lista fijada (D8). De la descarga de respaldo y de editar pedido **no se informó el denominador**.

Cambio de estado y descarga de respaldo son rutas que ya tuvieron hallazgos (AUD-01-003, AUD-03-002; la 04-01 los corrigió y se desplegó el 2026-11-18). **La fecha de cada desconexión no se informó**, así que no se sabe si ocurrieron antes o después de ese despliegue y no se concluye nada.

## Hallazgos: cifras nuevas

### AUD-05-033 · PDF de cotización

n = **15** descargas; mediana **5,0 s**; máximo **12,2 s**; **12 de 15** sobre 2 s (80 %) [consola]. Cifras de **todos los registros disponibles**, no solo de la ventana del 2026-10-28 al 2026-11-30. La gravedad (Baja, propuesta) no cambia.

### AUD-05-034 · Acceso (login)

Cifras de **todos los registros disponibles** [consola]:

| Petición | n | Mediana | Máximo | Sobre 2 s |
| :------- | -: | ------: | -----: | --------: |
| `GET` de la página de acceso | 10 | 0,003 s | No informado | No informado |
| `POST` aceptado (302) | 10 | 1,84 s | 6,20 s | 3 |
| `POST` rechazado (200) | 26 | 1,18 s | 2,50 s | No informado |

- **Quedan superados** el rango «de 1 a 2,7 s» y la ausencia de n de la bitácora anterior.
- **26 de 36 `POST` fueron rechazados** (72 %) [consola; porcentaje: inferido].
- **Observación, no hallazgo:** con los registros sin IP **no se distingue la causa** de tantos rechazos (errores de tipeo, una cuenta que no recuerda la clave u otra). Se anota y no se investiga aquí.
- **Causa del tiempo, inferida:** el `GET` tarda 0,003 s y los `POST` de 1,2 a 1,8 s de mediana, así que el costo está en procesar el envío, y el aceptado y el rechazado cuestan parecido; encaja con el cálculo del hash de la contraseña, que Django hace en ambos casos [inferido, no comprobado]. Se confirma midiendo en la réplica.
- La gravedad (Baja, propuesta) no cambia.

### AUD-05-032 · Arranque en frío

Ajustado: sin el atípico de 56,8 s (caso aparte) y con el reparto de la espera de arriba. La **excepción a la RDA-022** consta en el hallazgo.

## Parte F · CPU del Dashboard

| Momento | CPU del Dashboard (cuota 100 s) | Rótulo |
| :------ | :------------------------------ | :----- |
| Antes de las partes A a D | **0 %** | [consola] (lectura del Dashboard) |
| Después de las partes A a D | **5 %** (≈ 5 s de la cuota) | [consola]; los segundos son [inferido] |

**Es un tope, no el costo exacto:** el Dashboard suma también la app web, así que el 5 % incluye lo que gastó el sitio mientras se corrían los comandos. La parte F queda **informada** (D11 se corrige) y no bloquea.

## Lo que sigue abierto

1. **Los arranques del 2026-10-27 (AUD-05-035)** frente a la ventana que empieza el 2026-10-28: el desarrollador no aclaró esto. Sigue sin constar si la lectura cubría ese día ni si el patrón del clic de recarga los habría encontrado.
2. **El código de la respuesta de 5,51 s del detalle de pedido** (arriba).
3. **El atípico de 56,8 s:** causa sin explicar.
4. **No informado, sin bloquear:** archivos y fechas de los registros (A1), muestras del formato (A2), cobertura de `response-time` (A3), días con líneas (A4), ranking de rutas (B1), 5xx por ruta, n por ruta del tiempo de respuesta, tiempo del detalle de pago, denominadores de la descarga de respaldo y de editar pedido, fecha de cada desconexión, mediana y máximo de las primeras respuestas de los 22 arranques con clic.
5. **Parte E** (consultas en la réplica): el script no existe.

## Verificación del error 500 de `/pagos/eliminar/N/` (pedido del desarrollador)

**Ya existe en `auditoria-tecnica.md`** como **AUD-02-002** (Alta; `pago_confirm_delete.html` inexistente): *Resuelto y verificado en producción (04-01, 2026-11-18)*. La auditoría lo sustenta con 14 errores medidos el 2026-10-20. Otras ocurrencias constan en bitácoras (2026-10-22 en `bitacora-01-02`, 2026-10-25 en `bitacora-01-06-medicion` y 2026-10-26 en `bitacora-04-05`), todas anteriores a la 04-01. **No se creó ningún hallazgo nuevo.**

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `_planificacion/99_bitacora/epica-05-rendimiento/bitacora-05-00-correccion.md` | Nuevo (este archivo) |
| `../../10_epicas/epica-05-rendimiento/evidencia-05-rendimiento/evidencia-05-00.md` | Partes B, C, D y F corregidas; salvedades resueltas |
| `_planificacion/10_epicas/epica-05-rendimiento/iteracion-05-00-medicion-inicial-del-servidor.md` | Estado `En curso`; D11; salvedades; atípico |
| `_planificacion/10_epicas/epica-05-rendimiento/definicion-epica-05.md` | Estado; D11; premisa con la atribución completa |
| `_planificacion/00_producto/linea-base-produccion.md` | Sección 10 corregida |
| `_planificacion/00_producto/auditoria-tecnica.md` | AUD-05-032, -033 y -034 corregidos (lo anterior tachado) y nota de corrección |
| `_planificacion/00_producto/registro-pendientes.md` | Iteración activa, próximo hito, pendientes e historial |

No se tocaron `AGENTS.md`, `DESIGN.md`, `README.md`, `_planificacion/README.md`, `pedidos/`, `scripts/`, `.claude/`, `.mcp.json` ni `.env`. **No se editó** `bitacora-05-00-produccion.md`.

## Verificación

- **Pruebas, `check` y `makemigrations --check`:** no se ejecutaron; este tramo no toca código.
- **Datos personales:** revisado que ninguna tabla traiga nombres, teléfonos, IP, cadenas de consulta ni montos.
- Las operaciones marcadas [inferido] se recalcularon a mano a partir de las cifras informadas (11 + 5 = 16; 10 + 26 = 36; 12 de 15; 13:09:09 − 13:08:48 ≈ 21 s; 13:09:43 − 13:09:09 ≈ 34 s).

## Criterios de aceptación de la 05-00 (cambios respecto de la bitácora anterior)

- [ ] 3. Tasa de 499 por ruta: **hecha**, sin desconexiones sin atribuir; faltan los denominadores de la descarga de respaldo y de editar pedido, y los `Broken pipe` y `SIGPIPE` por ruta (los 63 `SIGPIPE` constan solo como total).
- [ ] 4. `response-time` por ruta: sin cambios, salvo la advertencia sobre la respuesta de 5,51 s del detalle de pedido.
- Los demás criterios no cambian.

## Decisiones tomadas

- La corrección va en una bitácora nueva y no se edita la anterior (`_planificacion/README.md`, 5.4). Los documentos vivos (evidencia, iteración, definición, línea base, registro y auditoría) sí se corrigen en su sitio, **tachando** lo reemplazado cuando es un hallazgo.
- **Estado `En curso`:** el glosario de `_planificacion/README.md` (sección 3) lo incluye y no define un estado «parcial». Se usa porque el desarrollador lo indicó (2026-11-30).
- **No se creó** ningún hallazgo para el 500 de `/pagos/eliminar/N/`, que ya existe (AUD-02-002).
- **No se creó** ninguna RDA para la excepción a la RDA-022 de AUD-05-032: queda escrita en el hallazgo. Si el desarrollador la quiere como RDA, la redacta o la pide.

## Pendientes y riesgos

- Aclarar los tres puntos abiertos de arriba.
- **Siguiente paso de la 05-00:** `scripts/diagnostico/consultas_por_pagina.py` y la medición en fábrica, cuando el desarrollador lo indique.
- **Riesgo:** las cifras de la 05-06 se compararán con datos resumidos; conviene guardar los comandos exactos que se usaron.

## Commit sugerido

`Épica 5 - Iteración 05-00: corrige la evidencia de producción (atípico aparte, desconexiones atribuidas, PDF y acceso con cifras, CPU del Dashboard) y pasa la iteración a En curso; solo documentos`
