# Bitácora 05-01 · Cierre: día 0 e iteración Terminada

- **Fecha:** 2026-12-01 (hora de Chile)
- **Agente:** Claude Code (Opus 5.5)
- **Estado final:** **la iteración 05-01 queda `Terminada` · verificada en producción.** Esta bitácora es el último tramo y es solo documental.
- **Complementa a:** [bitacora-05-01](bitacora-05-01.md) (ejecución local, entregada: **no se edita**) y [bitacora-05-01-analisis](bitacora-05-01-analisis.md). Donde difieran, **vale esta**.
- **Alcance:** **solo documentos.** Sin código, pruebas, `settings.py`, hook, migraciones, commit, etiqueta ni despliegue. No se consultó producción ni la réplica; no se leyó ningún respaldo ni `.env`. No se abre la 05-02 ni se mezcla la Épica 14.
- **Rótulos:** **[consola]** salida que el desarrollador vio en PythonAnywhere o en su PC y entregó resumida (el agente no vio la salida cruda); **[dicho]** afirmación del desarrollador sin salida; **[local]** medido por el agente en su equipo; **[doc]** escrito en otro documento; **[inferido]** conclusión no comprobada.
- **Privacidad:** solo horas, cifras y conteos; sin IP, cadena de consulta, `.env` ni datos de clientes (AUD-04-003).

## Resumen

- **Despliegue `v5.1-arranque-medido` (`c16bc90`)**, el primero de la fase 5. Tuvo respaldo previo `VÁLIDO`, 20 de 20, y **un solo** `Starting uWSGI`, a las 10:12:48 [consola].
- **Criterio 5 cumplido:** el arranque escribió **`aplicacion_lista=0.33s`** y **`ready_in=2s`**, una línea de cada una, también después de abrir las pantallas, y hubo 0 errores nuevos [consola].
- **El comando de lectura de `arranque-en-frio.md` salió vacío en el servidor** (causa desconocida). Se reemplazó por un equivalente del simplificado del desarrollador, probado en local [local]; **en el servidor no se ha probado tal cual**.
- **Se quitaron `lista_a` y `ready_a`:** las tres líneas del arranque llevan el mismo prefijo de hora pese a los 2 s [consola]. El prefijo no mide tiempos dentro de un arranque.
- **Siguen sin explicar:** la diferencia del registro de despliegues del 2026-11-19 y el caso de 56,8 s del 2026-11-23.

## Datos del día 0 [2026-12-01; hora de Chile salvo que diga UTC]

| Paso | Dato | Fuente |
| :--- | :--- | :----- |
| A1 | Suite: el desarrollador no la corrió. Los 529 `OK (expected failures=3)` son del agente en local, sobre el árbol anterior al commit | [dicho]; [local] |
| A2 | Diff `v14.4-fecha-entrega..v5.1-arranque-medido`: los 3 archivos de `pedidos/` más `scripts/diagnostico/consultas_por_pagina.py` y `pedidos/tests/test_script_consultas.py` (de la 05-00, que no tuvo etiqueta); nada prohibido | [consola] |
| A3 | Respaldo `respaldo_01-12-2026_10-08-08.sql`, 1.611.988 bytes, SHA-256 `79104DB702CF…C185`, `VÁLIDO`, 20 de 20, código 0. Lo tomó a las 10:08 con `v14.4` activo, antes del checkout de las 10:11. `revisar_volcado_d2.py` no se corrió: **`CUMPLE D2` no consta** | [consola] |
| Etiqueta | `v5.1-arranque-medido` sobre `c16bc90`, anotada y publicada. Retroceso: `v14.4-fecha-entrega` (`5e174a7`) | [consola] |
| B1 / B3 | `git describe`: `v14.4-fecha-entrega` antes y `v5.1-arranque-medido` después | [consola] |
| B2 | `DESDE_CL` 2026-12-01 10:11:21, tomado **después** del checkout | [consola] |
| B4 | Diff de `requirements.txt`, migraciones y estáticos vacío; `migrate --plan` sin operaciones (más `mysql.W002`, conocida: AUD-02-020); `check --deploy` solo W005 y W021 | [consola] |
| B4 | `aplicacion_lista` en la consola: 1,08 y 0,20 s, del proceso de la consola y no del worker | [consola] |
| B5 | Un `Starting uWSGI`, a las 10:12:48 | [consola] |
| B6 | 10:12:48: `ready_in=2s` y `aplicacion_lista=0.33s`, una de cada una, también después de abrir las pantallas | [consola] |
| B6 | Comando de la sección 5: **vacío**. El simplificado (lee `server.log` y los rotados, filtra las tres líneas e imprime hora y cifra por evento) funcionó | [consola] |
| B6 | Las tres líneas con el mismo prefijo de hora pese a `ready_in=2s`; el prefijo sería la hora en que se escribió el bloque | [consola]; la causa, [inferido] |
| B7 | Conteo a las 13:34:03 UTC, después de usar las pantallas: 0 coincidencias. `error.log` sin entradas posteriores a las 13:12:48 UTC (la última, a las 13:08:17 UTC, es la rotación del respaldo). Los 16 `OSError: write error` desde el 2026-10-28 no cambiaron | [consola] |
| B8 | Inicio de sesión, panel, listado y detalle de pedido sin 500 | [dicho] |

**Lectura:**

- La línea midió **0,33 s de los ≈ 2 s** de la carga que cuenta uWSGI. Es una fracción, como estaba previsto: su cuenta empieza al importar `pedidos` y termina en `ready()`. Quedan fuera importar Django, leer `settings.py` y cargar el middleware [inferido; en local fue 0,15 de 0,53 s].
- **La regla de lectura se cumple:** 0,33 < `ready_in` + 1 = 3.
- **La desviación de B2 no tuvo efecto** [inferido]: el checkout no reinicia uWSGI, y `DESDE_CL` (10:11:21) quedó antes del único arranque (10:12:48).

## Qué se cambió en los documentos

1. **Evidencia** ([evidencia-05-01](../../10_epicas/epica-05-rendimiento/evidencia-05-rendimiento/evidencia-05-01.md)): completé la parte C con su fuente en cada dato y agregué la lectura del agente. En el paso B6 y en «Lo que no se pudo verificar», lo reemplazado quedó tachado.
2. **`docs/operacion/arranque-en-frio.md`:**
   - **2.3:** advertencia de que el reparto del arranque solo usa el prefijo de `Starting uWSGI` y podría estar corrido.
   - **2.4 (nueva):** la tabla del día 0.
   - **Sección 4:** el prefijo de hora no mide tiempos dentro de un arranque.
   - **Sección 5:** comando nuevo, con la nota de que el original no sirvió, la salida del día 0 y la tabla de lectura sin `ready_a` (fila tachada).
   - **Sección 8:** referencia del día 0.
3. **`docs/operacion/despliegue.md`, sección 5:** fila del despliegue con el formato de las anteriores. **Retroceso siguiente: `v5.1-arranque-medido`.**
4. **Estado:** la iteración, `definicion-epica-05.md`, `registro-pendientes.md` (iteración activa, próximo hito, tabla e historial) y `auditoria-tecnica.md` (estados de AUD-05-032 y AUD-01-011, y la sección «Notas del cierre de la 05-01»).

### Comando de lectura nuevo: cómo se probó [local]

- **Equipo y datos:** equipo del agente, Git Bash con GNU Awk 5.0.0, contra un `server.log` armado con el formato real [consola].
- **Qué traía el archivo de prueba:**
  - el arranque del día 0: tres líneas con el mismo prefijo, 10:12:48;
  - un arranque anterior a la 05-01 que cruza la medianoche;
  - uno con `sin_cifra`;
  - un archivo rotado y uno comprimido;
  - una línea con una dirección IP inventada.
- **Con `DESDE_CL` 2026-12-01 10:11:21:** imprimió exactamente `Starting uWSGI`, `aplicacion_lista=0.33s` y `ready_in=2s`, todas a las 10:12:48.
- **Con un `DESDE_CL` anterior:** los 4 arranques, en orden.
- **Fugas:** 0 coincidencias de IP, `pid`, dirección del intérprete, `nivel=` o `mensaje=` en la salida.
- **No consta** si el `awk` del servidor es el mismo. El simplificado del desarrollador sí corrió allí. Si este sale vacío, vale el del desarrollador.

**Diferencias con el comando original**, cualquiera de las cuales pudo dejarlo vacío [inferido, no comprobado]:

- **El `grep` original exigía el prefijo exacto `^AAAA-MM-DD HH:MM:SS ` al inicio de la línea.** Si el prefijo real tiene otra forma (por ejemplo, milésimas), no pasa ninguna línea.
- **Unía las líneas en filas con funciones de `awk`.**

El nuevo filtra solo por el texto de cada evento y no une nada.

## Criterios de cierre: estado final

| # | Criterio | Estado |
| :- | :------- | :----- |
| 1 | Tabla local antes/después (≤ 5 ms) | Cumplido [local]; la línea cuesta 0,03 ms ([bitacora-05-01](bitacora-05-01.md)) |
| 2 | Inventario con decisión por cada importación de más de 50 ms | Cumplido: ninguna pasa de 50 ms [local] |
| 3 | La prueba falla antes y pasa después; suite en verde salvo R8, R9 y R15 | Cumplido en local: 529, `OK (expected failures=3)` [local]. El desarrollador no la repitió sobre la etiqueta |
| 4 | `check` y `makemigrations --check --dry-run` | Cumplido [local] |
| 5 | Día 0: un `Starting uWSGI`, una `aplicacion_lista` con cifra, sin errores nuevos | **Cumplido** [consola]: 10:12:48, `0.33s` con `ready_in=2s`, 0 errores |
| 6 | `arranque-en-frio.md` con cifras, método y límite | Cumplido. Método de lectura **corregido** el 2026-12-01: el primero no sirvió |
| 7 | Sin cambios en `settings.py`, `wsgi.py`, `requirements.txt`, modelos, migraciones ni plantillas | Cumplido [consola, A2] |
| 8 | Notas en AUD-05-032, AUD-01-011 y AUD-04-005; registro y definición alineados | **Cumplido** con este cierre |

**No era criterio** ver un arranque solo después del despliegue (D2, RDA-021), y no se vio ninguno.

## Discrepancias y lo que sigue sin explicar

- **El registro de despliegues del 2026-11-19** anota de 7 a 27 s entre «Starting» y «listo», frente a `ready in` ≤ 3 s desde el 2026-10-28 [doc frente a consola]. ~~La columna `ready_a` lo aclara~~ (bitácora 05-01): **no lo aclaró**, porque el prefijo no mide tiempos dentro de un arranque. **Sigue sin explicar.**
- **El caso de 56,8 s del 2026-11-23** (un `GET` al listado con 302): **sigue sin explicar**. La carga de Django no lo explica [inferido: desde el 2026-10-28 ninguna carga pasó de 3 s].
- **El reparto del arranque solo** (`arranque-en-frio.md`, 2.3: «la petición llega ≈ 3 a 4 s antes de `Starting uWSGI`») se midió con el prefijo de esa línea. Si el prefijo es la hora de escritura del bloque, el tramo 1 sería más corto [inferido]. Para comprobarlo hay que comparar con la hora UTC del banner (05-06 o a demanda).
- **El comando de la sección 5 se entregó como «probado»** en local con el formato descrito, pero salió vacío en el servidor. La prueba local no basta para un comando de producción. Por eso el reemplazo dice explícitamente que no se ha probado allí tal cual.

## Verificación

- **Solo documentos:** este tramo no tocó `pedidos/`, `settings.py`, el hook ni las pruebas. La suite no se volvió a correr porque el código no cambió desde la última corrida (529, `OK (expected failures=3)`, [bitacora-05-01](bitacora-05-01.md)).
- **No se pudo correr `git diff --stat`** en este tramo: el permiso se denegó. El diff de la etiqueta consta solo por A2 [consola].
- **Datos personales:** revisado que esta bitácora, la evidencia y los documentos tocados no traigan IP, cadenas de consulta, nombres ni montos. El nombre del respaldo lleva solo fecha y hora.

## Archivos creados o modificados en este tramo

| Archivo | Cambio |
| :------ | :----- |
| `_planificacion/99_bitacora/epica-05-rendimiento/bitacora-05-01-cierre.md` | Nuevo (esta bitácora) |
| `../../10_epicas/epica-05-rendimiento/evidencia-05-rendimiento/evidencia-05-01.md` | Parte C respondida; lectura; tachados en B6 y en «no se pudo verificar» |
| `_planificacion/10_epicas/epica-05-rendimiento/iteracion-05-01-arranque-en-frio-medido-y-documentado.md` | Estado `Terminada`; etiqueta |
| `_planificacion/10_epicas/epica-05-rendimiento/definicion-epica-05.md` | Fila de la 05-01 y estado de la épica |
| `_planificacion/00_producto/registro-pendientes.md` | Iteración activa, próximo hito, tabla e historial |
| `_planificacion/00_producto/auditoria-tecnica.md` | AUD-05-032 y AUD-01-011; notas del cierre |
| `docs/operacion/arranque-en-frio.md` | 2.3, 2.4, 4, 5 y 8 |
| `docs/operacion/despliegue.md` | Fila del 2026-12-01 en la sección 5 |

## Decisiones tomadas

- **`Terminada`:** se marca porque se cumplen los 8 criterios y el 5 está confirmado en producción. Los dos casos sin explicar no son criterio de la 05-01: quedan escritos.
- **Quitar `lista_a` y `ready_a` en vez de corregirlas:** sin una hora fiable por evento no hay forma de calcularlas con el registro actual.
- **Bitácora nueva:** `bitacora-05-01.md` está entregada y no se edita (`_planificacion/README.md`, 5.4).

## Pendientes y riesgos

- **Siguiente:** la 05-02, con análisis previo, **cuando el desarrollador lo indique**. No se abre aquí.
- **Sin bloquear:** comparar la hora UTC del banner `Starting uWSGI` con su prefijo (05-06 o a demanda, RDA-021). Probar en el servidor el comando nuevo de la sección 5 la próxima vez que se lea un arranque.
- **Respaldo:** el de este despliegue no tiene `CUMPLE D2` [consola: no se corrió]. No bloquea, porque no hubo cambios de datos ni de esquema. El próximo despliegue con esquema debe correrlo.

## Commit sugerido

`Épica 5 - Iteración 05-01: queda Terminada con el día 0 (aplicacion_lista 0,33 s, ready in 2 s); reemplaza el comando de lectura y registra el despliegue v5.1; solo documentos`
