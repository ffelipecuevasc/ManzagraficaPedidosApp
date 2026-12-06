# Bitácora · 06-04 Rediseño del módulo de base de datos · Cierre local (2026-12-06)

- **Fecha:** 2026-12-06 (hora de Chile)
- **Agente:** Claude Code (Sonnet 5.5)
- **Estado final:** 06-04 **`En revisión (cierre local hecho)`**. Los tres bloques están hechos y commiteados por el desarrollador (`bd278b4` B, `a4cbfa3` A, `0a33eea` C). **Solo documentos:** no se tocó código ni pruebas, no se ejecutó docker, `mysql` ni `mysqldump`, no se abrió `backups/` y no se hizo commit, etiqueta ni despliegue (los hace el desarrollador). No se editó `AGENTS.md` ni `plan-de-trabajo.md`: abajo va la lista de lo que habría que cambiar.
- **Origen de los datos:** **[medido]** por el agente en las tandas (bitácoras 1 a 3) o en esta (solo los pocos comandos locales que se dicen); **[consola]** lo que el desarrollador midió y pegó (réplica); **[dicho]** lo que el desarrollador afirma en el chat; **[documento]**, **[código]** e **[inferido]** (deducción mía, por confirmar). Sin IP ni datos de clientes.
- **Antecedentes:** [iteración](../../10_epicas/epica-06-mantencion-respaldos/iteracion-06-04-rediseno-del-modulo-de-base-de-datos.md), [redacción](bitacora-06-04-redaccion.md), [tanda 1](bitacora-06-04-tanda-1-bloque-b.md), [tanda 2](bitacora-06-04-tanda-2-bloque-a.md), [tanda 3](bitacora-06-04-tanda-3-bloque-c.md), [evidencia](../../10_epicas/epica-06-mantencion-respaldos/evidencia-06-mantencion-respaldos/evidencia-06-04.md).

## Resumen

La 06-04 deja listo para desplegar un módulo de base de datos que **dice la verdad con datos confiables** y permite **bajar un respaldo que ya existe** sin generar otro:

- **Bloque B:** `python manage.py contar_duplicados` (solo lectura; nunca borra). Réplica [consola]: 1.080 pedidos revisados, **1 grupo de 2** (diferencia ≤ 5 s, mismo resumen y mismo valor, mes 2026-10), consulta de 0,106 s, 10 corridas completas de 0,845 a 1,022 s (mediana ≈ 0,91 s). **No consta** si ese grupo es el 916 y el 917 (la fecha de carga de la réplica es «No informado»). Es un piso: los duplicados ya borrados no aparecen.
- **Bloque A:** la pantalla «Estadísticas BD» (disco con `medir_disco`, último respaldo **por la fecha del nombre** con alerta sobre 16 días, última mantención y días sin fila desde `HistorialBD`, filas por tabla y crecimiento mensual con gráfico) y la tarjeta del panel con la misma función de «último respaldo».
- **Bloque C:** la lista de respaldos con fecha del nombre, tamaño, origen y rotación, y la **descarga** de `respaldo_…` y `emergencia_…` (solo superusuario, GET/HEAD, doble guarda, mismo 404 para todo fallo, sin escribir).

**Medido en local:** suite **875 `OK` (2 omitidas)** = 751 + **124 pruebas nuevas** (21 + 50 + 53); consultas `estadisticas_bd` 5 → 1, `respaldar_bd` 4 → 5, `dashboard` sin cambio; `check` y `makemigrations --check --dry-run` sin cambios en cada tanda; sin migración. **Revisión visual** con Playwright (360 y 1280 px, claro y oscuro) y, con los datos de la réplica (146 filas de `HistorialBD`), **«sin observaciones»** [dicho]. **Contraste nominal, no renderizado**; el más justo: la cabecera de la lista en claro, 4,55:1.

## Qué se hizo

| Archivo | Cambio |
| :------ | :----- |
| `10_epicas/…/evidencia-06-mantencion-respaldos/evidencia-06-04.md` | **Nuevo.** Los 11 pasos del día 0, **un bloque por paso**, con los comandos exactos para PythonAnywhere (Bash) y el PC (PowerShell 7) y tablas para anotar; despliegue como `v6.3` (`fetch --tags` + `checkout`, nunca `pull`; sin `collectstatic`; `migrate --plan`; `check --deploy`; un Reload) |
| `10_epicas/…/iteracion-06-04-…md` | Estado `En revisión (cierre local hecho)`; sección «Cierre local»; criterios marcados con su evidencia (`[x]` solo lo medido) y lo que queda para el día 0; enlace a la evidencia |
| `docs/operacion/respaldo.md` | «Descargar un respaldo que ya existe» (sección 2); estado y rotación actualizados |
| `docs/operacion/mantencion-diaria.md` | Sección 9: leer la mantención en la pantalla, sin logs; referencias adelantadas puestas al día |
| `docs/operacion/despliegue.md` | Sección 5: fila de `v6.4-modulo-bd` (pendiente de completar) y retroceso a `v6.3-gestion-disco` |
| `docs/operacion/pruebas.md` | 11.9: cómo se revisaron las pantallas de la base con un superusuario temporal (**archivo que no estaba en tu lista**; ver aviso 2) |
| `00_producto/registro-pendientes.md` | Estado, entrada del cierre, fila de la 06-04, umbral, textos de `AGENTS.md` y del plan (verificados), notas de la auditoría para después del día 0, tres propuestas nuevas (secciones 3 y 4) e historial |
| `10_epicas/…/definicion-epica-06.md` | Estado, última revisión, fila de la 06-04, criterio de la pantalla y nota con los pendientes |

## Qué leí y qué no pude ver

- **Leí enteros:** `AGENTS.md` (por el contexto y las líneas 50, 160 y 165 en el archivo), la iteración 06-04, las tres bitácoras de tandas (la de la tanda 1 desde la línea 36; de su cabecera, solo las primeras líneas), `definicion-epica-06.md`, `respaldo.md`, `mantencion-diaria.md`, `evidencia-06-03.md`, la RDA-027 y la RDA-028, y `bitacora-06-03-cierre.md` (como modelo).
- **Leí parcialmente:** `bitacora-06-04-redaccion.md` (líneas 41 a 207; no las 1 a 40); `despliegue.md` (secciones 0, 1, 2, 3.1 a 3.8, 3.19 y las filas finales de la 5; **no** 3.9 a 3.18 ni 4); `retroceso.md` (caso 1); `pruebas.md` (sección 11, 11.5 a 11.8); `plan-de-trabajo.md` (líneas 535 a 554 y las que contienen «6.3» o «FASE 6»); `registro-pendientes.md` (por búsqueda y por las líneas que edité; no entero); `auditoria-tecnica.md` (solo las líneas de AUD-02-024 y AUD-03-003); `_planificacion/README.md` (plantillas y 5.5).
- **No pude ver:** producción (nada se ha medido allí en esta iteración); `backups/`, la réplica y su salida literal (solo el resumen que pegó el desarrollador); los commits (no los abrí: asumí por el mensaje de cada uno qué contiene; `git log` solo mostró sus títulos); `.env`; si el hook de comandos bloquea alguno de los de la evidencia; las cabeceras de seguridad que emite producción.
- **Comandos de la evidencia que probé aquí** (solo con archivos ficticios en mi carpeta temporal, nunca en `backups/`): el `awk` que ordena los respaldos por la fecha del nombre (incluye un cambio de año, un vacío, un `emergencia_` y un `medicion_`), el `find … -size 0`, el `grep -c emergencia_` y la huella con `ls -l --time-style=full-iso | sha256sum`: **funcionan** en Git Bash [medido]. **No probé** los de PythonAnywhere (consola de producción), los `shell -c` de Django, `verificar_respaldo.py` ni `Get-FileHash`. La fórmula de recalibración en PowerShell **no se ejecutó** (el hook bloqueó el comando por el `*` de la multiplicación); la verifiqué a mano: con 207,5 MiB, 10.912.042 B medidos y la base fija vigente, da ≈ 1,43 MiB, del orden de lo que midió la 06-03.

## Cambios de criterio y precisiones

1. **«48 pruebas» pasa a 124.** Las 48 eran **etiquetas del plan** (B1 a B12, A1 a A18, C1 a C18), no métodos de prueba. Los métodos `test_…` escritos son 124 (21 + 50 + 53; 751 + 124 = 875): cada etiqueta se partió en variantes (A8 en cinco, C3 en siete, C2 en cinco con los límites del origen) y se sumaron pruebas de apoyo (nueve puras de B; la función única y las constantes de A; los patrones de nombre y el acceso de C). **No se quitó ninguna etiqueta.** Es una diferencia de medida, no de alcance. Quedó en la iteración («Pruebas esperadas» y «Cierre local») y en el registro.
2. **«Una sola función» para el último respaldo: precisión.** El criterio decía «en la pantalla, la tarjeta del panel y la lista». La función única (`base_datos.ultimo_respaldo`) la usan la pantalla y la tarjeta del panel; **la lista no la llama** (no muestra un «último»): comparte `listar_respaldos`, `momento_del_respaldo` y `clasificar_respaldos` y ordena por la fecha del nombre. Marqué la casilla con esa precisión en vez de afirmar lo que el código no hace.
3. **Casillas que siguen abiertas** (el día 0 las cierra): costo del disco en la petición y umbral (paso 3); duplicados corridos en producción (paso 10); SHA-256 de la descarga (paso 8); `migrate --plan` sin operaciones (paso 2). Las dos primeras de la lista y la de la descarga tienen su parte local ya cumplida y la dicen.
4. **Dos omitidas, no una.** La suite da `skipped=2`: la de siempre (enlaces simbólicos en Windows, 06-03) y la **C8** (enlace simbólico con nombre válido). **El caso del enlace simbólico no se ha ejecutado en ningún sistema** de los que consta [inferido: en producción (Linux) tampoco se corrió].

## Avisos

1. **Corregí textos viejos que no me pediste**, porque los verifiqué en los propios documentos y contradecían lo ya desplegado: en `respaldo.md`, «la rotación en dos cajones no está desplegada» (está, desde `v6.3`, 2026-12-05 18:57:14), «ese botón es un enlace GET» (es POST desde `v4.1-mutaciones-post`) y «`v4.6-restauracion` pendiente de despliegue» (se desplegó el 2026-11-19; fila de `despliegue.md`); en `mantencion-diaria.md`, «hasta que `v6.3` esté desplegada…» y «el tiempo de `medir_disco` no se cronometró» (11 corridas de 0,047 a 0,363 s el día 0 de la 06-03). Van **tachados** (`~~…~~`) con el texto vigente al lado, como el resto de los documentos. Si prefieres que esas correcciones vayan en un commit aparte, se separan.
2. **Toqué `pruebas.md` (11.9), que no estaba en tu lista.** Lo pedían los avisos de las tandas 2 y 3 («conviene dejar escrito cómo se revisan estas pantallas»). **Describe una variante que cambia el comando de `AGENTS.md`, sección 5 (el servidor de pruebas «tal cual») y la premisa de `pruebas.md` 11.8 («el usuario de pruebas es común»):** un superusuario temporal en `manzagrafica_e2e` y un módulo de ajustes **fuera del repositorio** que solo cambia `BASE_DIR` hacia una carpeta temporal con respaldos ficticios, para que la pantalla nunca lea el `backups/` real. Las tandas la informaron, pero **no consta que la hayas aprobado**: la dejé escrita como «a confirmar o descartar por el desarrollador». Si la descartas, se quita 11.9 y esas pantallas las revisas tú con la réplica.
3. **En este cierre, dos hooks y dos denegaciones de permiso frenaron comandos míos** que no leían `.env`: un `Grep` cuyo patrón incluía el texto «.env» (hook del plugin `arriendo-playbook`), el `PowerShell` de la fórmula de recalibración (el `*` de la multiplicación, hook `bloquear_lectura_env.py`) y dos `Bash` que combinaban `sed -n` con varias líneas sobre `AGENTS.md` y `_planificacion/README.md`. Reescribí los que pude con `Read` y `Grep` sin esos patrones; **la fórmula de PowerShell no se rehízo** (la verifiqué a mano). No rodeé ninguna regla. Si quieres afinar el hook, el `*` aritmético dentro de un comando de PowerShell parece activarlo por error.
4. **El paso 7 de la evidencia propone ahorrar un respaldo:** el del paso 1 se hace con el botón antes del checkout, así que ya es el origen «Manual» [inferido]. La iteración pedía generar uno con `--forzar-respaldo` y otro con el botón; lo dejé como opción, no como cambio. Cada respaldo nuevo empuja el cajón 1.
5. **La etiqueta va sobre el commit de este cierre**, no sobre `0a33eea`: el paso 2 incluye un `git diff --stat 0a33eea..HEAD` que **debe salir vacío fuera de `_planificacion/` y `docs/`** para demostrar que entre el último commit de código y la etiqueta solo hay documentos. Haz primero el commit del cierre y `git push origin main`.
6. **El número de superusuarios sigue sin constar** (paso 9). Cualquier sesión de superusuario baja todos los volcados, incluidos los antiguos (RDA-002); no queda rastro de quién descargó (RDA-008). Ya estaba dicho; lo repito porque es el riesgo más serio de lo que se despliega.
7. **El bucle de redirecciones** (usuario autenticado que no es superusuario) afecta también a la descarga (usa los mismos decoradores). Hoy no afecta: producción tiene un solo usuario, superusuario.
8. **El contraste es nominal.** La cabecera de la lista en modo claro da 4,55:1 (mínimo 4,5): cumple por poco; cualquier cambio de color la sacaría de la norma.
9. **La fila de `despliegue.md` queda a medias a propósito** (fecha, commit y resultado «por completar»): el registro es de despliegues hechos y esta fila se completa el día 0. No hice constar nada como ocurrido.
10. **Rastro de formatos:** el archivo de registro usa saltos de línea CRLF y mis ediciones agregaron algunas líneas con LF [inferido por `git`, que avisó del reemplazo en las tandas]; no cambia el contenido. Si tu editor lo marca, es solo eso.

## Decisiones D8 a D10 (dichas por el desarrollador el 2026-12-06, después de entregar este cierre)

Registradas en un segundo paso, solo `.md`, sin tocar código, pruebas, `AGENTS.md` ni el plan. Esta sección **no reescribe** lo de arriba: lo que dicen los avisos 2 y 4 queda superado así.

| # | Decisión [dicho] | Qué se cambió [medido: archivos editados] |
| :- | :--------------- | :----------------------------------------- |
| **D8** | `pruebas.md` 11.9 **confirmada** como práctica oficial de revisión de las pantallas de `/base_datos/` (superusuario temporal solo en `manzagrafica_e2e`, `BASE_DIR` temporal, entrada con `next=`, nunca el panel). Supera el aviso 2 | `pruebas.md`: 11.9 dice «confirmada por el desarrollador el 2026-12-06 (D8)»; 11.5 y 11.8 llevan una nota breve que remite a 11.9; el resto no se reescribió |
| **D9** | Se agrega una frase a la regla 8.5 de `AGENTS.md` (vistas que solo entregan un archivo ya existente). **Dicha, no aplicada: la aplica el desarrollador** | Solo se registró (iteración, registro, definición de la épica y esta bitácora) |
| **D10** | Paso 7 del día 0: se **reutiliza el respaldo previo del paso 1** como origen «Manual»; no se genera uno extra con el botón, para no provocar otra rotación. Supera el aviso 4 | `evidencia-06-04.md`, paso 7: quitada la opción de generar uno; dice que **depende de que el respaldo del paso 1 haya salido del botón web** y qué hacer si salió por otra vía |

- **Qué pasa si el respaldo del paso 1 no salió del botón** (evidencia, paso 7) [inferido de P9]: con `--forzar-respaldo` o la mantención se lee «Mantención diaria»; con `mysqldump` a mano o subido por **Files** (sin evento), «Sin registro de origen». D10 impide generar otro: se anota y no se repite; como alternativa sin generar nada, el respaldo del botón del día 0 de la 06-03 (usuario 1), si sigue en `backups/`.
- **El respaldo forzado del paso 7 se mantuvo** (es para «Mantención diaria»). Es una lectura mía de D10; si tu intención era que el paso 7 no genere **ningún** respaldo, se quita el forzado y «Mantención diaria» se comprueba con el paso 11 (2026-12-15) y con los de la 06-03.

## Cambios sugeridos en documentos protegidos (los aplica el desarrollador)

Verifiqué por lectura que **ya están aplicados** los textos que la redacción y la 06-03 proponían: la regla 8.10 (con la «lectura de solo lectura con tope de tiempo»), la sección 4 de `AGENTS.md` («512 MiB de disco para los archivos de la cuenta…», con la base y los registros fuera de la cuota) y los dos comandos de la sección 5; y en el plan, el 6.3 (sin «reducir» ni «evento al cruzar un umbral») y el 6.3 bis (con «incluido el de emergencia»). **Lo que queda:**

**`AGENTS.md`**

*Estado al 2026-12-06 (D8 a D10): los tres cambios están **confirmados por el desarrollador y siguen sin aplicar** (los aplica él): (1) quitar «(se agrega en la 06-04)»; (2) la frase de la 8.5 (**D9**); (3) la línea que remite a `pruebas.md` 11.9 (la condición «solo si confirmas la variante» quedó cumplida por **D8**).*

1. **Sección 5, «Comandos».** Texto actual: `# Pedidos duplicados históricos, de solo lectura (se agrega en la 06-04); --ids lista los números`. **Propuesta:** `# Pedidos duplicados históricos, de solo lectura; --ids lista los números`. **Por qué:** la orden ya existe (`bd278b4`); el paréntesis dice algo que dejó de ser cierto. **Si no se hace:** un agente leerá que la orden «se agregará» y podría buscarla en una iteración futura.
2. **Sección 8, regla 8.5 (D9: confirmada).** **Agregar al final:** «Una vista que solo **entrega un archivo ya existente** (la descarga de un respaldo o del respaldo de emergencia) lee y no escribe: responde GET y HEAD, es solo para superusuario, valida el nombre con un patrón estricto y contra el listado real, y responde el mismo 404 a cualquier fallo.» **Por qué:** la regla dice que las acciones que «ejecutan procesos» son POST y que no se agregan excepciones sin decisión; la descarga no ejecuta nada ni escribe, pero hoy solo la ampara la RDA-028. **Si no se hace:** cada revisión tendrá que argumentarlo contra la regla.
3. **Sección 5, «Revisión de pantallas con Playwright MCP» (confirmada: D8 confirmó la variante del aviso 2).** **Agregar una línea:** «Las pantallas de `/base_datos/` son solo de superusuario: ver `docs/operacion/pruebas.md`, 11.9.» **Por qué:** el usuario E2E es común y esas pantallas dan la redirección sin fin; hoy no está dicho en `AGENTS.md`. ~~Si descartas la variante, no se agrega nada.~~ (Superado: D8 la confirmó.)

**`plan-de-trabajo.md`:** **nada que cambiar por la 06-04.** El 6.3 bis ya dice lo implementado. Después del día 0, si quieres, puedes agregar al 6.3 bis la cifra medida (por ejemplo, el umbral de tiempo fijado).

**Otros (no protegidos, para después del día 0, no antes):** `decisiones.md` (una «Actualización» breve en la RDA-028 con el umbral de tiempo fijado, y si el retroceso por bloque se usó) y `auditoria-tecnica.md` (AUD-03-003 «Resuelto en 06-04»; nota en AUD-04-001 con el conteo de producción, **sigue Abierto**; AUD-02-024 **sigue Abierto**). Están en el registro, sección 3.

## Verificación

- **Solo cambiaron archivos `.md`** [medido con `git status --short` y `git diff --stat` al terminar; resultado en la entrega]. No se tocó `pedidos/`, `AGENTS.md`, `DESIGN.md`, `README.md`, `_planificacion/README.md` ni `plan-de-trabajo.md`.
- No se ejecutaron pruebas, `check` ni `makemigrations`: no hubo cambios de código. La última verificación es la de la tanda 3 (875 `OK`, 2 omitidas) y la del desarrollador.
- Enlaces nuevos revisados: `evidencia-06-04.md` y `bitacora-06-04-cierre.md` existen en las rutas enlazadas desde la iteración, el registro, la definición de la épica y `despliegue.md`.
- **Una cosa que no verifiqué:** que los enlaces relativos de `despliegue.md` (`../../_planificacion/…`) resuelvan desde `docs/operacion/` en tu visor; copié la forma de la fila de `v6.3`.

## Pendiente

- **Desarrollador:** commit del cierre y `git push origin main`; etiqueta `v6.4-modulo-bd`; despliegue y día 0 con la evidencia (pasos 1 a 10; el 11 el 2026-12-15); fijar el **umbral de tiempo** (paso 3); decidir sobre 11.9 y los textos de `AGENTS.md`; completar la fila de `despliegue.md`.
- **Agente (con las respuestas):** `bitacora-06-04-produccion.md`, criterios de la iteración y `Terminada` (por decisión del desarrollador, como en las anteriores), notas de la auditoría y de la RDA-028.

## Commit sugerido

`Épica 6 - Iteración 06-04: cierre local, queda En revisión; evidencia del día 0 con 11 pasos, docs de descarga y mantención, fila v6.4 y 124 pruebas explicadas; solo documentos.` (182 caracteres, contados)
