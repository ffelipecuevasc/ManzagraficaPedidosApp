# Bitácora · 06-04 Rediseño del módulo de base de datos · Despliegue y día 0 (2026-12-06)

- **Fecha:** 2026-12-06 (hora de Chile)
- **Agente:** Claude Code (Sonnet 5.5)
- **Estado final:** 06-04 **`Terminada`**, desplegada como `v6.4-modulo-bd` (commit `21de5e8`, objeto de la etiqueta `c5fcd08`; partida `v6.3-gestion-disco`, `25bfdee`), **con salvedades** (abajo). **La Épica 06 sigue abierta: falta la 06-05.** **Solo documentos:** no se tocó código, pruebas ni `AGENTS.md`; no se ejecutó docker, `mysql` ni `mysqldump`; no se abrió `backups/`; no se hizo commit, etiqueta ni push (los hace el desarrollador); no se tocó producción.
- **Origen de los datos:** **[dicho]** por el desarrollador: un resumen en el chat, **no** las salidas completas de la consola. **[medido por el agente]**: solo comandos de solo lectura de `git` en local (etiquetas, objetos y diferencias). **[derivado]**: cuentas mías sobre esos datos. **[inferido]**: deducción mía. **«No informado»** = no venía en el resumen; **no** quiere decir que no se haya hecho. Sin IP, sin datos de clientes y **sin números de pedido**.
- **Antecedentes:** [iteración](../../10_epicas/epica-06-mantencion-respaldos/iteracion-06-04-rediseno-del-modulo-de-base-de-datos.md), [cierre local](bitacora-06-04-cierre.md), [evidencia](../../10_epicas/epica-06-mantencion-respaldos/evidencia-06-mantencion-respaldos/evidencia-06-04.md), [despliegue.md](../../../docs/operacion/despliegue.md), sección 5.

## Qué se hizo

| Archivo | Cambio |
| :------ | :----- |
| `10_epicas/…/evidencia-06-mantencion-respaldos/evidencia-06-04.md` | Respuestas de los pasos 1 a 4 y 7 a 10 y del chequeo final (con «No informado» donde no vino el dato); paso 11 «pendiente 2026-12-15»; estado «respondida, con huecos»; **corregido** lo que decía de `check --deploy` en local y del último `diff`; tabla de criterios con su resultado; «Lo que no se pudo verificar» al día |
| `10_epicas/…/iteracion-06-04-…md` | Estado «Terminada (2026-12-06, `v6.4-modulo-bd`)»; sección nueva «Resultado del día 0»; criterios marcados con su evidencia y sus salvedades; etiqueta, paso 7 (D10) y enlaces al día |
| `docs/operacion/despliegue.md` | Sección 5: fila de `v6.4-modulo-bd` completa (fecha, commit, objeto, respaldo previo, resultado) y destino de retroceso del despliegue siguiente |
| `00_producto/registro-pendientes.md` | Estado, entrada del día 0, fila de la 06-04, umbral resuelto, textos de `AGENTS.md` cerrados, pendientes nuevos y cruces (15-12, base fija, `mysql.W002`), historial |
| `10_epicas/…/definicion-epica-06.md` | Estado, última revisión, fila de la 06-04, criterio de la pantalla y nota con los pendientes; **la épica no se marca cerrada** |
| `docs/operacion/respaldo.md` y `mantencion-diaria.md` | Textos que seguían diciendo «pendiente de desplegar», «propuesta» o «el umbral lo fija el día 0» (archivos **que no estaban en tu lista**; ver aviso 9) |
| Esta bitácora | Nueva |

## Qué leí y qué no pude ver

- **Leí enteros:** `evidencia-06-04.md`, la iteración 06-04 y `definicion-epica-06.md`; de `despliegue.md` la sección 5 (la fila de `v6.4` y las anteriores); de `registro-pendientes.md` las líneas que edité y su contexto (no el archivo entero); de la bitácora de cierre, el encabezado y el formato; de la 06-03, el formato de su bitácora de cierre.
- **Comprobé en local (solo lectura):** `git rev-parse`, `git cat-file -t` y `git diff --stat` entre etiquetas. No ejecuté suite, `check` ni `makemigrations`: no hubo cambios de código.
- **No pude ver:** producción, `backups/`, las salidas completas de la consola del desarrollador, el log de PythonAnywhere, el panel de PythonAnywhere ni `.env`. **Todo dato de producción de esta bitácora es [dicho].**

## Verificado por el agente (local) frente a dicho por el desarrollador

| Dato | Dicho por el desarrollador | Verificado por el agente en local |
| :--- | :------------------------- | :-------------------------------- |
| Etiqueta y commit | `v6.4-modulo-bd`, commit `21de5e8`, objeto `c5fcd08` | **Coincide:** la etiqueta es anotada (`c5fcd08`) y apunta a `21de5e8`, que es `HEAD`; `v6.3-gestion-disco` apunta a `25bfdee` |
| Sin cambios en requirements, estáticos ni migraciones | Los tres `diff --stat` vacíos | **Coincide:** `git diff --stat v6.3-gestion-disco v6.4-modulo-bd` sobre `requirements.txt`, `pedidos/static` y `pedidos/migrations`, salida vacía |
| Qué más trae la etiqueta | — | Entre `0a33eea` y `v6.4-modulo-bd`, sin `_planificacion` ni `docs`, cambia **solo `AGENTS.md`** (4 inserciones, 2 eliminaciones) |
| Textos de `AGENTS.md` aplicados | — | Por lectura de `AGENTS.md`: la frase de la regla 8.5 (D9), la línea de `contar_duplicados` sin «(se agrega en la 06-04)» y la línea de la sección 5 que remite a `pruebas.md` 11.9 (D8) **ya están** |
| Todo lo demás (disco, respaldos, descarga, superusuarios, duplicados, errores, CPU, Reload) | Ver la tabla siguiente | **Nada:** no se puede ver desde local |

## Resultado del día 0 (todo [dicho], salvo lo marcado)

| Paso | Resultado |
| :--- | :-------- |
| 1 · Respaldo previo | `respaldo_06-12-2026_21-02-20.sql`, 1.636.192 B, SHA-256 `1f517c36…`, `VÁLIDO`; `backups/` quedó con 6 respaldos |
| 2 · Despliegue | `check --deploy` del servidor: solo `W005` y `W021`; en el PC: `W004`, `W008`, `W009`, `W012`, `W016`; Reload hacia las 21:49, probado con la pantalla nueva (el log no lo registra) |
| 3 · Disco | Cinco aperturas **656, 686, 665, 344, 287 ms**; «Medido en» **0,004 a 0,013 s**; **umbral 1,0 s, ninguna apertura lo pasa** [derivado]; 40,6 % (207,6 MiB) |
| 4 · Base fija | Panel 210,3 MB (41 %); `du` 215.328 KiB; **+2,66 MiB, pasa de 2**; base nueva **207.939.351 B**, sin aplicar |
| 5 y 6 | **No informados** |
| 7 · Origen | «El Origen en pantalla coincide con los eventos `respaldo_generado`» |
| 8 · Descarga | `respaldo_03-12-2026_20-44-38.sql`, 1.635.979 B, SHA-256 `1e7eefda…` **igual en servidor y PC**, `VÁLIDO`; tres URL inválidas con 404; sin sesión redirige al acceso; **tiempo: NO MEDIDO** |
| 9 · Superusuarios | 1 |
| 10 · Duplicados | 1.090 pedidos, 1 grupo de 2 (≤ 5 s), consulta de 0,082 s; después se borró un pedido del grupo (1.089; un conteo nuevo da 0 grupos) |
| Chequeo final | `nivel=ERROR` 5 antes y 5 después (`OSError: write error`, 30-11 a 03-12); CPU del día 13,64 s de 100 |
| 11 | ~~Pendiente 2026-12-15, sin bloquear~~ **(2026-12-15) Respondido, con un hueco:** mantención de 3,45 s, sin `WARNING`, respaldo `respaldo_15-12-2026_10-12-56.sql` con origen «Mantención diaria»; el tiempo de la petición del panel **no se midió** [dicho; [evidencia-06-04](../../10_epicas/epica-06-mantencion-respaldos/evidencia-06-mantencion-respaldos/evidencia-06-04.md), paso 11] |

## Avisos

1. **Dos cosas de la evidencia que el día 0 desmintió, ya corregidas:** (a) decía que `check --deploy` en el PC daba solo `W005` y `W021`: en el PC salen `W004`, `W008`, `W009`, `W012` y `W016`, y **el que cuenta es el del servidor**; la causa no se informó y yo no leo `.env`; (b) decía que el último `diff` del paso 2 debía salir vacío: sale con `AGENTS.md`, porque el desarrollador lo actualizó en el commit de la etiqueta [medido por el agente]. No afecta al despliegue: es un documento.
2. **Pasos 5 y 6 sin informar.** No consta el «último respaldo», la «última mantención» ni los días sin fila contra el servidor, ni la coincidencia entre la pantalla y `medir_disco` por separado. Cerré la iteración como `Terminada` por tu instrucción y **dejé esos criterios sin marcar como cumplidos en producción** (la iteración lo dice). Si los hiciste, pega los datos y los completo.
3. **El Reload no se confirmó por el log.** El desarrollador informa que el log no registra el Reload ni la línea `INFO` de la descarga. Es coherente con RDA-026, pero el procedimiento de `despliegue.md` usa `Starting uWSGI` como hora oficial: propuesta registrada (decide el desarrollador). La hora «~21:49» es aproximada.
4. **Se borró un pedido en producción, fuera de la aplicación.** Con la autorización del cliente, el desarrollador borró un pedido del grupo que encontró el conteo [dicho]. Es lo que D2 prevé (caso por caso, con confirmación), pero **ya no se puede volver a ver ese grupo**: un conteo nuevo da 0. El conteo de 1.090 pedidos y 1 grupo quedó como único registro. No se anotan números de pedido.
5. **Los dos casos de doble envío (13-10 y 27-10)** [dicho; el año no se dijo]: no consta cómo se relacionan con el grupo encontrado. **AUD-04-001 sigue `Abierto`** y AUD-02-024 no se cierra. **AUD-03-003 la cierra el bloque A**, pero **no escribí la nota en `auditoria-tecnica.md`**: tu tarea no la incluía (queda anotada en el registro como pendiente).
6. **Base fija sin aplicar.** La diferencia fue +2,66 MiB (mi cuenta con los números dichos da 2,64: cabe en el redondeo del panel). Hasta que se cambie `BASE_FIJA_BYTES` (próximo cambio de `disco.py`), la pantalla subestima el uso en ≈ 2,6 MiB [derivado]. Con 40,6 % del 512 MiB no cambia el nivel «normal» [inferido].
7. **Contraste útil:** el nombre, el tamaño y el comienzo del SHA-256 del respaldo que se descargó (`1e7eefda…`, 1.635.979 B) coinciden con los que `despliegue.md` registra para ese archivo el 2026-12-03 (`v6.1`) [derivado]: el archivo no cambió en tres días.
8. **`respaldar_bd` 1,00 s en una sola medición** [dicho]: no hay contexto ni más corridas. El umbral de 1,0 s era para la medición del disco de «Estadísticas» [inferido: esta pantalla no mide el disco]. Registrado para repetir la medición.
9. **Toqué dos archivos que no estaban en tu lista** (`respaldo.md` y `mantencion-diaria.md`) para sacar «pendiente de desplegar», «propuesta» y «el umbral lo fija el día 0»: quedaban falsos con `v6.4` desplegada. Si prefieres no tocarlos, se revierten con `git checkout` de esos dos archivos.
10. **D10:** no se informó si el respaldo previo salió del botón web ni qué origen mostró cada fila. «El Origen coincide con los eventos» es lo único que consta; no consta que la pantalla leyera «Manual».

## Pendientes (en el registro, sección 3)

- **(a)** ~~2026-12-15: primera mantención automática y su tiempo (paso 11; la pantalla lo muestra sin logs).~~ **(2026-12-15) La mantención automática ocurrió y la pantalla la mostró sin logs** (3,45 s, sin `WARNING`) [dicho; [evidencia-06-04](../../10_epicas/epica-06-mantencion-respaldos/evidencia-06-mantencion-respaldos/evidencia-06-04.md), paso 11]. **Sigue abierto:** el tiempo de la petición del panel **no se midió**.
- **(b)** Recalibrar la base fija a **207.939.351 B** con `du` en el próximo cambio de `pedidos/disco.py`.
- **(c)** 06-05 y `mysql.W002` (AUD-02-020).
- **(d)** Los 5 `OSError: write error` (30-11 a 03-12): ya registrados (AUD-04-004); solo se anota que siguen igual.
- **(e)** El log no registra el Reload ni la línea `INFO` de la descarga.
- **(f)** `respaldar_bd` 1,00 s en una sola medición.
- **(g)** Tiempo de descarga no medido.
- **(h)** Dos casos de doble envío (13-10 y 27-10): AUD-04-001 abierta, AUD-02-024 no se cierra, AUD-03-003 la cierra el bloque A.
- **Más:** pasos 5 y 6 sin informar (aviso 2) y notas de la auditoría sin escribir (aviso 5).

## Textos que sigue aplicando el desarrollador

**Ninguno de la 06-04.** Los tres cambios de `AGENTS.md` (regla 8.5, línea de `contar_duplicados`, línea de la sección 5 hacia `pruebas.md` 11.9) ya están en el commit `21de5e8` [verificado por lectura]. Del plan de trabajo, la 06-04 no deja nada.

## Archivo WSGI del servidor y auditoría (2026-12-06, tarea aparte)

- **Auditoría:** ~~no escribí la nota en `auditoria-tecnica.md` (aviso 5)~~ **escrita el 2026-12-06:** AUD-03-003 «Resuelto en 06-04»; AUD-04-001 y AUD-02-024 siguen Abiertas; sin números de pedido. El pendiente del registro quedó cerrado.
- **WSGI:** nuevo [archivo-wsgi-servidor.md](../../../docs/operacion/archivo-wsgi-servidor.md). **Dicho** por el desarrollador, visto en producción el 2026-12-06; **no verificado por el agente**. Verificado en el repositorio [código]: `settings.py` llama a `load_dotenv` en la línea 25 y declara `WSGI_APPLICATION` en la 156; `PedidosApp/wsgi.py` usa `setdefault` y no carga el `.env`.
- **Propuesta para `AGENTS.md` (no aplicada: el permiso denegó la edición; la aplica el desarrollador).** Sección 6, «Requiere consulta previa», línea de los archivos de configuración. Texto actual: «… el archivo compose del contenedor y la configuración de Tailwind o de `pnpm`.» Texto propuesto: agregar al final «`PedidosApp/wsgi.py` no se ejecuta en producción: PythonAnywhere usa su propio archivo WSGI, fuera del repositorio, documentado en `docs/operacion/archivo-wsgi-servidor.md`.» Por qué: quien lea esa línea creería que editar `wsgi.py` cambia el arranque en producción; si no se hace, nada se rompe, pero el error de lectura persiste.

## Verificación

- `git status`: solo archivos `.md` modificados o nuevos (ver el resumen de la entrega); ningún archivo de código, pruebas, `AGENTS.md`, `plan-de-trabajo.md`, `.claude/`, `.mcp.json` ni `.git/`.
- Los enlaces nuevos apuntan a archivos que existen: esta bitácora, `evidencia-06-04.md`, `despliegue.md`, la iteración y `bitacora-06-04-cierre.md`.
- No se ejecutaron pruebas, `check` ni `makemigrations`: sin cambios de código (la última verificación es la del cierre local: 875 `OK`, 2 omitidas).

## Commit sugerido

`Épica 6 - Iteración 06-04: cierra como Terminada con el día 0 de v6.4-modulo-bd (umbral 1,0 s, SHA-256 igual, base fija por aplicar); la Épica 06 sigue abierta por la 06-05; solo documentos` (189 caracteres, contados)
