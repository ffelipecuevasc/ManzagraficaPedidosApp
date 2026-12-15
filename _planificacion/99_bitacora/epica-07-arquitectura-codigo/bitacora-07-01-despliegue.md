# Bitácora · 07-01 Modularización de las vistas · Despliegue y día 0 (2026-12-15)

- **Fecha:** 2026-12-15 (hora de Chile)
- **Agente:** Claude Code (Sonnet 5.5)
- **Estado final:** 07-01 **`Terminada`**, por instrucción expresa del desarrollador (excepción a `AGENTS.md`, sección 10, paso 8), desplegada como `v7.1-vistas-modulos` (commit `4daabd0`, objeto de la etiqueta `5d6d268`; partida y retroceso `v6.4-modulo-bd`, `21de5e8`), **con una salvedad:** `importtime` de `pedidos.views` en producción (56,1 ms la suma del paquete, una corrida). **La Épica 07 sigue en curso.** **Solo documentos:** no se tocó código, pruebas ni `AGENTS.md`; no se ejecutó docker, `mysql` ni `mysqldump`; no se abrió `backups/`; no se hizo commit, etiqueta ni push (los hace el desarrollador); no se tocó producción.
- **Origen de los datos:** **[dicho]** por el desarrollador; **[consola]** salidas completas de la consola del servidor, que recibió el desarrollador-chat y **no este agente** (~~«un resumen en el chat, no las salidas completas»~~ **corregido el 2026-12-15**: el agente conoce lo que se le traspasó, no las salidas). **[medido por el agente]**: solo comandos de solo lectura de `git` en local (objetos, diferencias, lista de commits). **[verificado en documentos]**: lo que ya estaba escrito en otro documento del repositorio. **[derivado]**: cuentas mías sobre esos datos. **[inferido]**: deducción mía. **«No informado»** = no venía en lo que se le traspasó al agente; **no** quiere decir que no se haya hecho. Sin IP, sin datos de clientes y **sin números de pedido**.
- **Antecedentes:** [iteración](../../10_epicas/epica-07-arquitectura-codigo/iteracion-07-01-modularizacion-de-las-vistas.md), [bitácora de ejecución](bitacora-07-01.md), [bitácora de redacción](bitacora-07-01-redaccion.md), [despliegue.md](../../../docs/operacion/despliegue.md), sección 3.20 y sección 5, y [arranque-en-frio.md](../../../docs/operacion/arranque-en-frio.md), sección 2.5.

## Qué se hizo

| Archivo | Cambio |
| :------ | :----- |
| `10_epicas/epica-07-arquitectura-codigo/iteracion-07-01-modularizacion-de-las-vistas.md` | Estado «Terminada (2026-12-15)» con la salvedad; despliegue hecho el mismo 15; paso 6 del día 0 con la frase de «Run until» corregida; sección nueva «Resultado del día 0»; criterios de aceptación marcados con su evidencia; aviso 8 |
| `10_epicas/epica-07-arquitectura-codigo/definicion-epica-07.md` | Estado «En curso: 07-01 `Terminada`», última revisión, criterio de término de las 450 líneas cumplido y una nota del día 0. **La épica no se marca cerrada** |
| `docs/operacion/despliegue.md` | 3.20: estado; B.4 alineado con la iteración (texto anterior tachado) con la nota de que 56,1 ms es de producción y el umbral viene de local; B.6 con la referencia vieja tachada; B.7 con la aclaración de «Run until». Sección 5: fila de `v7.1-vistas-modulos` |
| `docs/operacion/arranque-en-frio.md` | Sección 2.5 nueva (0,56 s y 56,1 ms, arranques previos, aviso de la sección 11 de `AGENTS.md`); actualización en la sección 3; referencia de la sección 8 |
| `00_producto/registro-pendientes.md` | Resumen y «Última actualización» reescritos (la anterior pasa a «Estados anteriores»); fila de la 07-01 y título de la Épica 07; tres filas nuevas en la sección 3 y una nota en la fila de la base fija; frase de «Run until» corregida; línea en «Diciembre 2026» |
| Esta bitácora | Nueva |

## Qué leí y qué no pude ver

- **Leí enteros:** la iteración 07-01, `bitacora-07-01.md`, `bitacora-06-04-despliegue.md` (modelo) y `arranque-en-frio.md`; de `despliegue.md`, la sección 3.20 y la sección 5 (las filas de `v6.4-modulo-bd` y `v6.3-gestion-disco`, y los encabezados de las demás); del registro, el recuadro «Cómo leer este archivo», la sección 0, la tabla de la Épica 07, las filas que edité con su contexto y el final de «Diciembre 2026» (no el archivo entero, que es muy largo); de la definición de la Épica 07, el encabezado, el alcance, el criterio de término y las notas. `AGENTS.md` ya venía cargado (sección 10, paso 7, y sección 11).
- **Comprobé en local (solo lectura de `git`):** `git rev-parse`, `git cat-file -t`, `git diff --stat` y `--name-only` entre `v6.4-modulo-bd` y `v7.1-vistas-modulos`, `git log --oneline` entre las dos etiquetas y el contenido del diff de la plantilla `respaldar_bd.html` y de `tiempo_pdf_cotizacion.py`. No ejecuté suite, `check` ni `makemigrations`: no hubo cambios de código.
- **No pude ver:** producción, `backups/`, las salidas completas de la consola del desarrollador, el log de PythonAnywhere, el panel de PythonAnywhere ni `.env`. **Todo dato de producción de esta bitácora es [dicho] o [consola]** (salidas que recibió el desarrollador-chat; este agente no las vio).

## Verificado por el agente (local) frente a dicho por el desarrollador

| Dato | Dicho por el desarrollador | Verificado por el agente en local |
| :--- | :------------------------- | :-------------------------------- |
| Etiqueta y commit | `v7.1-vistas-modulos`, commit `4daabd0`, objeto `5d6d268`; partida `v6.4-modulo-bd` (`21de5e8`) | **Coincide:** la etiqueta es anotada (`git cat-file -t` → `tag`), su objeto es `5d6d268` y apunta a `4daabd0`, que es el `HEAD` local; `v6.4-modulo-bd` apunta a `21de5e8` |
| Sin cambios en requirements, estáticos ni migraciones | Los diffs salen vacíos | **Coincide:** `git diff --stat v6.4-modulo-bd v7.1-vistas-modulos` sobre `requirements.txt`, `pedidos/static` y `pedidos/migrations`, salida vacía |
| Qué más trae la etiqueta | — | 16 commits entre las dos etiquetas (`git log --oneline v6.4-modulo-bd..v7.1-vistas-modulos`), ninguno con «Épica 14» en el mensaje: **D4 no se materializó**. 64 archivos cambian (+5.176 −2.144), con documentos y pruebas. Fuera de `_planificacion/`, `docs/` y `pedidos/tests/` cambian: `AGENTS.md`, `pedidos/views.py` (eliminado), los 12 archivos de `pedidos/views/`, `pedidos/templates/pedidos/respaldar_bd.html` (solo el texto de un comentario `{# #}`, que no se muestra) y `scripts/diagnostico/tiempo_pdf_cotizacion.py` (solo el texto del encabezado). `pedidos/urls.py` y `PedidosApp/urls.py` **no** cambian |
| Todo lo demás (`importtime`, arranque, errores, CPU, rotación, pantallas, «Run until») | Ver la tabla siguiente | **Nada:** no se puede ver desde local |

## Resultado del día 0 (todo [dicho] o [consola], salvo lo marcado)

| Paso | Resultado |
| :--- | :-------- |
| 1 · Despliegue | Checkout hacia las 11:39 (hora de Chile); diffs de `requirements.txt`, estáticos y migraciones vacíos; `migrate --plan` sin operaciones; `check --deploy` solo `W005` y `W021`; `pedidos.views` carga desde `pedidos/views/__init__.py`. ~~**No informados:** `git describe --tags` y `git status --short` del servidor~~ **(corregido el 2026-12-15, [consola])** `git status --short` vacío antes y después del checkout; `git describe --tags` = `v6.4-modulo-bd` antes y `v7.1-vistas-modulos` después |
| 2 · `importtime` | Una corrida: `pedidos.views` **56.065 µs acumulados**; `panel` **36.559 µs**; el resto ≈ 19 ms. Local: 14,7 ms antes y 19,9 ms después [verificado en documentos] |
| 3 · Reload y arranque | Un solo `Starting uWSGI`, a las **11:44:14**; `ready_in=2s`; `aplicacion_lista=0,56 s`. Arranques previos sin despliegue: 0,49 s (12-09), 0,60 s (12-13), 0,69 s (12-14) |
| 4 · Pantallas | Todas sin errores: acceso, panel, listado y detalle de un pedido, una cotización, pagos, estadísticas, «Estadísticas BD», «Respaldar BD», una dirección inexistente (404) y `robots.txt`. ~~**No informado:** cuáles pantallas~~ **(corregido el 2026-12-15)** |
| 5 · Registrador | **0** líneas con un submódulo en `registrador=` (D2) |
| 6 · Errores | `nivel=ERROR` **6 antes y 6 después**; el sexto es del 2026-12-14 13:32:23 (`OSError: write error`, mismo tipo, anterior al despliegue); los cinco anteriores son los contados el 2026-12-06 |
| 7 · CPU de la consola | **0,00 s «antes»** (no cuadra con las consolas previas) y **8,49 s «después»** |
| 8 · Rotación del 15-12 | `Respaldo antiguo eliminado: …backups/respaldo_04-1…`: línea cortada, archivo sin identificar |
| 9 · «Run until» | Hoy temprano marcaba 7 ENE 2027; renovada hoy, quedó **2027-01-15** |
| Respaldo previo | No exigido (no cambia esquema ni datos). El más reciente que consta es el de la mantención del día 15, `respaldo_15-12-2026_10-12-56.sql`, anterior al checkout [derivado]; su verificación no se informó |

## Avisos

1. **Dos formas de medir el `importtime`, y el resultado cae entre las dos.** La iteración (paso 3 del día 0) dice «ningún módulo de `pedidos.views` pasa de 50 ms acumulados»: **cumple** (`panel`, 36,6 ms). `despliegue.md` 3.20, B.4, escrita el 2026-12-07, pedía la línea `pedidos.views` acumulada bajo 50.000 µs: **no cumple** (56.065). Por instrucción del desarrollador, B.4 se alineó con la iteración: el texto anterior queda tachado, no borrado, y la nota dice que 56,1 ms es de producción y que el umbral viene de medidas locales. **Ojo:** se ajustó la redacción de un criterio después de ver el resultado. Por eso la diferencia queda como **salvedad abierta** (registro, sección 3) y no como cumplimiento limpio: cuál es el umbral correcto en producción lo decide el desarrollador, con más de una corrida.
2. **Es una sola corrida.** No consta un `importtime` de producción previo con que comparar ni se informaron corridas repetidas. Los 56,1 ms no se pueden leer como «subió tanto»: solo como orden de magnitud. Cuenta para los 100 s diarios de CPU de la consola.
3. **`aplicacion_lista` 0,56 s no se atribuye a la 07-01.** Está dentro del rango de arranques sin despliegue (0,49 a 0,69 s) y no mide la carga de las vistas (E7 de la iteración) [inferido]. La referencia de 0,33 s del 2026-12-01 era una muestra única: el despliegue de la 05-02, el mismo día, ya dio 0,60 s [verificado en documentos]. `AGENTS.md`, sección 11, obliga a avisar de todo aumento del arranque en frío: queda dicho aquí, en `arranque-en-frio.md` (2.5) y en la entrega.
4. **Contador de CPU sin explicar.** El «0,00 s antes» no cuadra con las consolas previas. El resumen no dice qué contador era (el del panel o el de la consola), así que **no interpreté** el «8,49 s después». Abierto en el registro.
5. **Rotación del 15-12 sin identificar.** La línea cortada deja ver que empieza con `respaldo_04-1`, pero no cuál era. Es evidencia **parcial** de la salvedad de la 06-03 (qué dejó la rotación): **no la cierro**. Queda abierto con lo que falta (el `ls -l backups/` antes y después de la rotación).
6. **Se desplegó el mismo 2026-12-15.** La iteración decía «solo después del 2026-12-15». El despliegue fue a las 11:44, después de la mantención de las 10:12:55 [dicho]. ~~El texto no precisaba si incluía ese día [inferido: se leyó como «tras la mantención del día»]; no consta por qué se fijaba esa fecha (aviso 6 de la iteración).~~ **(corregido el 2026-12-15, [dicho])** El despliegue se difirió para no mezclarlo con la observación de la primera mantención del día 15 [dicho, traspaso del 2026-12-07]. Esa observación terminó a las 10:12; el despliegue fue a las 11:44 del mismo día, por decisión del desarrollador [dicho, 2026-12-15]. Ningún documento traía otra razón.
7. **«Run until»: se corrige una frase.** Los documentos decían «ni 2027-01-01 ni 2027-01-03 eran correctas». El botón de renovar dice «1 month from today» (iteración 06-01, línea 65), así que cada renovación fija hoy + 1 mes: 2027-01-01 y 2027-01-03 eran, con alta probabilidad, las renovaciones del 12-01 y del 12-03 **[inferido]**. De una renovación del 12-07 (que explicaría el 7 ENE) no hay recuerdo [dicho]: **no lo afirmo**. Corregida solo en documentos vivos (tabla de abajo).
8. **Lo que no se informó:** ~~`git describe --tags` y `git status --short` del servidor, qué pantallas se abrieron,~~ **(los dos primeros, corregidos el 2026-12-15: sí constan, ver arriba)** la verificación del respaldo del día 15 con `verificar_respaldo.py` (la 3.20 no la exigía) y el `ls -l backups/` de la rotación.
9. **La etiqueta trae más que la 07-01:** 16 commits (ver la tabla de verificación), entre ellos cambios de `AGENTS.md` y el comentario de la plantilla de respaldos. Sin efecto en el servidor.

### Frase de «Run until»: dónde estaba y qué se hizo

| Documento | Dónde | Qué se hizo |
| :-------- | :---- | :---------- |
| `registro-pendientes.md` | «Última actualización» (la entrada que pasa a «Estados anteriores»), fila «Renovar la web app» (sección 3), fila cerrada de «Run until» (sección 3, «Cerradas») e historial de 2026-12-15 | Frase tachada y reemplazada por la aclaración, en cada lugar |
| `iteracion-07-01-…md` | Paso 6 del día 0 | Igual |
| `despliegue.md` 3.20, B.7 | No contenía la frase «ni… ni…»; tenía la fecha vieja tachada | Se agregó la aclaración, sin tachar nada que no estuviera |
| **Históricos, sin tocar** | `definicion-epica-06.md`, fila f de la tabla de salvedades; `bitacora-06-cierre-epica.md`, fila f; `bitacora-06-04-despliegue.md` no contiene la frase | Siguen diciendo «ni 2027-01-01 ni 2027-01-03 eran correctas». Si quieres corregirlas también, es un cambio de una línea en cada una |

## Pendientes (en el registro, sección 3)

- **(a)** Salvedad del `importtime`: 56,1 ms la suma del paquete, una corrida; decidir el umbral de producción y repetir la medición.
- **(b)** Rotación del 15-12 sin identificar (evidencia parcial de la salvedad de la 06-03).
- **(c)** Contador de CPU de la consola: «0,00 s antes» no cuadra.
- **(d)** Base fija (`BASE_FIJA_BYTES`, 207.939.351 B): sigue sin aplicarse; la 07-01 no toca `pedidos/disco.py`.
- **Siguen igual:** el tiempo de la petición del panel el 15-12 (no medido), `mysql.W002`, los `OSError: write error` (AUD-04-004; uno más, del 14-12).

## Textos que sigue aplicando el desarrollador

**Ninguno.** No propongo cambios a `AGENTS.md`, `DESIGN.md`, `README.md` ni `_planificacion/README.md`.

## Verificación

- `git status`: solo archivos `.md` modificados o nuevos; ningún archivo de código, pruebas, `AGENTS.md`, `DESIGN.md`, `README.md` de la raíz, `_planificacion/README.md`, `.claude/`, `.mcp.json` ni `.git/`, ni nada del cotizador.
- Los enlaces nuevos apuntan a archivos que existen: esta bitácora, la iteración, `bitacora-07-01.md`, `bitacora-07-01-redaccion.md`, `despliegue.md` y `arranque-en-frio.md`.
- No se ejecutaron pruebas, `check` ni `makemigrations`: sin cambios de código (la última verificación es la de la ejecución local: 883 `OK`, 2 omitidas).

## Commit sugerido

`Épica 7 - Iteración 07-01: cierra como Terminada con el día 0 de v7.1-vistas-modulos (importtime de 56,1 ms en producción como salvedad); la Épica 07 sigue en curso; solo documentos` (181 caracteres, contados)
