# Bitácora · 07-02 Capa de servicios y selectores · Despliegue y día 0 (2026-12-16)

- **Fecha:** 2026-12-16 (hora de Chile)
- **Agente:** Claude Code (Sonnet 5.5)
- **Estado final:** 07-02 **desplegada como `v7.2-servicios-selectores`** (commit `87b7369`, objeto de la etiqueta `17a94ec`; partida y retroceso `v7.1-vistas-modulos`, `4daabd0`); **día 0 hecho en lecturas; falta la primera escritura real.** **Hasta que esa escritura ocurra y el registro quede sin un `nivel=ERROR` nuevo, la 07-02 NO pasa a `Terminada`.** Esta vez no hay una instrucción expresa del desarrollador para cerrarla antes (a diferencia de la 07-01). **El bloque F (AUD-02-015) no se hizo ni viajó:** es otro despliegue, `v7.3-cantidades-decimal`. **La Épica 07 sigue en curso.** **Solo documentos:** no se tocó código, pruebas, plantillas, `AGENTS.md`, `DESIGN.md` ni los `README.md`; no se ejecutó docker, `mysql` ni `mysqldump`; no se abrió `backups/`; no se hizo commit, etiqueta ni push (los hace el desarrollador); no se tocó producción.
- **Origen de los datos:** **[dicho]** por el desarrollador; **[consola]** salidas de la consola o del `server.log` del servidor, que recibió el desarrollador y **no este agente** (el agente conoce lo que se le traspasó, no las salidas completas; qué dato es [dicho] y cuál [consola] lo asigné yo por cómo venía en el traspaso: una cifra de `importtime`, de errores o del registro, [consola]; una hora, una pantalla o la CPU, [dicho]). **[medido por el agente]**: solo comandos de solo lectura de `git` en local (`rev-parse`, `cat-file`, `diff`, `rev-list`, `log`). **[derivado]**: cuentas mías sobre esos datos. **[inferido]**: deducción mía, no comprobada. **«No informado»** = no venía en lo que se le traspasó al agente; **no** quiere decir que no se haya hecho. Sin IP, sin datos de clientes y **sin números de pedido**.
- **Antecedentes:** [iteración](../../10_epicas/epica-07-arquitectura-codigo/iteracion-07-02-capa-de-servicios-y-selectores.md), [bitácora de ejecución](bitacora-07-02-ejecucion.md), [bitácora de redacción](bitacora-07-02-redaccion.md), [bitácora de despliegue de la 07-01](bitacora-07-01-despliegue.md) (el molde), [despliegue.md](../../../docs/operacion/despliegue.md), sección 3.21 y sección 5, y [arranque-en-frio.md](../../../docs/operacion/arranque-en-frio.md), sección 2.6.

## Qué se hizo

| Archivo | Cambio |
| :------ | :----- |
| `10_epicas/epica-07-arquitectura-codigo/iteracion-07-02-capa-de-servicios-y-selectores.md` | Estado «Desplegada (2026-12-16); día 0 hecho en lecturas; falta la primera escritura real», con el estado anterior tachado y enlace a esta bitácora. **No** se marcaron los criterios de aceptación (la 07-02 no está `Terminada` y el bloque F sigue pendiente) |
| `10_epicas/epica-07-arquitectura-codigo/definicion-epica-07.md` | Estado y «Última revisión» al día, con lo anterior tachado, y una nota fechada del despliegue. **La épica no se marca cerrada** |
| `docs/operacion/despliegue.md` (CRLF, conservado) | 3.21: estado nuevo (el anterior, tachado) y aviso de las advertencias de `check --deploy` en el PC. Sección 5: fila de `v7.2-servicios-selectores` al final |
| `docs/operacion/arranque-en-frio.md` | Sección 2.6 nueva (0,28 s, `importtime` antes y después, aumento de +20,0 ms, matiz de la salvedad de la 07-01, aviso de la sección 11 de `AGENTS.md`); actualización en la sección 3 y en la sección 8 |
| `00_producto/registro-pendientes.md` | Resumen y «Última actualización» reescritos (la anterior pasa sin cambios a «Estados anteriores»); título de la Épica 07 y fila de la 07-02; tres filas nuevas en la sección 3 y notas en las filas de la salvedad del `importtime`, del contador de CPU y de «Renovar la web app»; línea en «Diciembre 2026» |
| Esta bitácora | Nueva |

## Qué leí y qué no pude ver

- **Leí enteros:** la iteración 07-02 (en dos lecturas, de la 1 a la 524), `bitacora-07-01-despliegue.md` (el molde) y `definicion-epica-07.md`; de `despliegue.md`, las secciones 3.20 y 3.21 y la sección 5 (la última fila de `v6.4-modulo-bd`, la de `v7.1-vistas-modulos` y la tabla de las anteriores en recorte); de `arranque-en-frio.md`, las secciones 2.5, 3, 5 y 8 y los encabezados; del registro, el recuadro «Cómo leer este archivo», la sección 0, la tabla de la Épica 07, las filas de la sección 3 que edité (550, 631 a 633 y 640 a 645, sin leer las demás) y el final de «Diciembre 2026» (no el archivo entero, que es muy largo). `AGENTS.md` ya venía cargado.
- **No leí:** `bitacora-07-02-ejecucion.md` ni `bitacora-07-02-redaccion.md` (me bastó la iteración y los resúmenes del registro), `decisiones.md`, `logica-de-negocio.md` y `auditoria-tecnica.md` (no se toca dinero, precios, fechas, estados, permisos ni reglas de negocio), las secciones 1 a 2.4 y 4 de `arranque-en-frio.md` (solo sus encabezados y lo que cita la 2.5) y `retroceso.md`.
- **Comprobé en local (solo lectura de `git`):** `git rev-parse`, `git cat-file -t`, `git diff --stat` y `--name-only` entre `v7.1-vistas-modulos` y `v7.2-servicios-selectores`, `git rev-list --count` (con y sin `--grep`) y `git log --oneline` entre las dos etiquetas. **No ejecuté** la suite, `check` ni `makemigrations`: no hubo cambios de código; las cifras de la suite y de las advertencias son [dicho]. Se me negó el permiso para `git tag` (ni siquiera para listar) y para un primer comando que encadenaba varias lecturas: no lo repetí y usé `rev-parse` y las demás por separado.
- **No pude ver:** producción, `backups/`, las salidas completas de la consola, `server.log`, el panel de PythonAnywhere ni `.env`. **Todo dato de producción de esta bitácora es [dicho] o [consola]** (salidas que recibió el desarrollador; este agente no las vio).

## Verificado por el agente (local) frente a dicho por el desarrollador

| Dato | Dicho por el desarrollador | Verificado por el agente en local |
| :--- | :------------------------- | :-------------------------------- |
| Etiqueta y commit | `v7.2-servicios-selectores`, objeto `17a94ec`, sobre `87b7369`; partida `v7.1-vistas-modulos` (`4daabd0`) | **Coincide:** `git cat-file -t` → `tag` (anotada); `git rev-parse` da `17a94ec3614d…` para la etiqueta y `87b73697b32e…` para su commit, que es el `HEAD` local; `v7.1-vistas-modulos` apunta a `4daabd06a429…` |
| Sin cambios en requirements, estáticos ni migraciones | Los diffs salen vacíos | **Coincide:** `git diff --stat v7.1-vistas-modulos v7.2-servicios-selectores -- requirements.txt pedidos/static pedidos/migrations`, salida vacía |
| Qué más trae la etiqueta | Fuera de `pedidos/` viajan solo `.claude/*`, `AGENTS.md` y `DESIGN.md` | **Coincide, con una precisión:** además de esos, cambian archivos de `docs/` (`arranque-en-frio.md`, `despliegue.md`, `pruebas.md`) y de `_planificacion/` (entre ellos `_planificacion/README.md`, un documento protegido, y las referencias de la Épica 15), todos sin efecto en el servidor. Dentro de `pedidos/` cambian código (`services/`, `selectors/`, `views/`), `pedidos/consultas.py` (eliminado), pruebas y un comentario de la plantilla `respaldar_bd.html` |
| Commits que viajan | — | **11** (`git rev-list --count v7.1-vistas-modulos..v7.2-servicios-selectores`), ninguno de una iteración de la Épica 14. El único cuyo mensaje contiene «Épica 14» es `d684333`, que registra las decisiones D1 a D10 de la 07-02 («AUD-02-014 a la Épica 14»): D4 de la 07-01 no se materializó |
| Suite, `makemigrations`, `check --deploy` local | 1.039 `OK` y 2 omitidas (1.248,7 s); sin cambios; `W004`, `W008`, `W009`, `W012`, `W016` | **Nada:** no ejecuté nada. La cifra de 1.039 coincide con la de la bitácora de ejecución [verificado en documentos] |
| Todo lo demás (`importtime`, arranque, errores, registrador, CPU, pantallas, «Run until») | Ver la tabla siguiente | **Nada:** no se puede ver desde local |

## Resultado del día 0 (todo [dicho] o [consola], salvo lo marcado)

| Paso | Resultado |
| :--- | :-------- |
| 0 · Antes (en el PC) | 1.039 pruebas `OK` y 2 omitidas (1.248,7 s) [dicho]; `makemigrations` sin cambios [dicho]; `check --deploy` con `DEBUG=False`: `W004`, `W008`, `W009`, `W012` y `W016` [dicho] (**no cuentan**; el que cuenta es el del servidor). Los tres diffs contra `v7.1-vistas-modulos` vacíos [dicho; medido por el agente] |
| 1 · `importtime` antes (`v7.1-vistas-modulos` desplegada) | `pedidos.views` acumulado, tres corridas: **42.223 · 14.452 · 13.747 µs**; mediana **14.452** (14,5 ms). `pedidos.forms`, mediana **7.861** |
| 2 · Checkout y comprobaciones | Checkout a las **08:57** (hora de Chile); `git status --short` y los diffs de `requirements.txt`, estáticos y migraciones vacíos. **No informados:** `git describe --tags`, `migrate --plan` y `check --deploy` del servidor |
| 3 · `importtime` después (misma consola, mismo día) | `pedidos.views`: **356.592 · 34.407 · 31.138 µs**; mediana **34.407** (34,4 ms). `pedidos.forms`, mediana **7.176** (sin cambio). La primera corrida compila los `.pyc` nuevos [inferido] |
| 4 · Reload y arranque | Un solo `Starting uWSGI`, a las **08:58:57** (se dijo ~08:50; vale el log: el checkout fue a las 08:57, así que las 08:50 no pueden ser el Reload). `aplicacion_lista` **0,28 s**. `ready_in`: **no informado** |
| 5 · Pantallas, sin crear ni borrar (D9 = A) | Todas sin error [dicho]: panel, lista y detalle de pedido, de cotización y de pago, estadísticas de pedidos y de pagos, trabajo semanal, y las dos de la base de datos. **En la réplica** [dicho]: el panel y las tres pantallas de la base de datos, sin error |
| 6 · Registrador | Desde las 08:58:38: **1** línea `pedidos.apps` y **5** `pedidos.mantencion` (la mantención diaria, que dispara la primera visita al panel del día [inferido]); **0** de `pedidos.views`, `django.request`, `pedidos.services` y `pedidos.selectors` |
| 7 · Errores | `nivel=ERROR` **27 antes y 27 después** (25-10 al 15-12): 25 con `registrador=root`, 1 `django.request` y 1 `pedidos.decorators` (`TemplateDoesNotExist`), estos dos del 25-10. Tipo de los `root`: **no visto** |
| 8 · CPU de la consola | **0,00 s al inicio** y **4,73 s (4 %)** tras las consolas [dicho] |
| 9 · Primera escritura real | **Pendiente:** la hará el dueño del negocio hoy [dicho]. Falta ver `server.log` sin un `nivel=ERROR` nuevo y el resultado como siempre |
| 10 · «Run until» | No se informó un cambio: sigue el **2027-01-15** (renovada el 2026-12-15 [dicho]). El día 0 debe cerrar antes o se renueva |
| Respaldo previo | No exigido (no cambia esquema ni datos). El más reciente que consta es el de la mantención del día 15, `respaldo_15-12-2026_10-12-56.sql` [derivado de la bitácora de la 07-01]; su verificación no se informó |

### El `importtime`, con las cuentas a la vista

| Serie | Corridas (µs) | Mediana (µs) |
| :---- | :------------ | -----------: |
| `pedidos.views` antes | 42.223 · 14.452 · 13.747 | 14.452 |
| `pedidos.views` después | 356.592 · 34.407 · 31.138 | 34.407 |
| `pedidos.forms` antes | — | 7.861 |
| `pedidos.forms` después | — | 7.176 |

- **Aumento:** 34.407 − 14.452 = **19.955 µs ≈ +20,0 ms** (+138 %) [derivado]. Local: +6,5 ms (23,4 → 29,9 ms); con el factor ≈ 2,8 de la 07-01, ≈ 18 ms [derivado]. **Del mismo orden que lo esperado** (`despliegue.md`, 3.21, B.4: «un aumento de ≈ 18 ms allá no sería sorpresa»).
- **`pedidos.forms` sin cambio** (7,9 y 7,2 ms): sirve de testigo de que la consola no estaba más lenta en la segunda serie [inferido].
- **Lo que se informó es el acumulado de `pedidos.views`**, no las líneas de `pedidos.services` y `pedidos.selectors` por separado. La D10 hablaba de la suma de los tres paquetes; como `pedidos.views` es quien los importa por primera vez, su acumulado los incluye [inferido; es también cómo se midió el A/B local, 23,4 → 29,9 ms].

## Avisos

1. **El arranque en frío sube: +20,0 ms en la primera petición** (`AGENTS.md`, sección 11, obliga a avisar). **No bloquea** (D10: criterio relativo, sin tope absoluto); **el desarrollador juzga con la medición delante.** Avisado aquí, en `arranque-en-frio.md` (2.6) y en la entrega. Son tres corridas por serie: la mediana ordena la magnitud, no es una cifra fija. Cuenta para los 100 s diarios de CPU de la consola (seis corridas).
2. **La salvedad de la 07-01 se matiza, no se cierra.** La 07-01 midió 56,1 ms en una sola corrida. La serie «antes» de hoy, con **la misma versión**, da una mediana de 14,5 ms (primera corrida, 42,2 ms): los 56,1 ms no se reprodujeron. Que aquella fuera una primera corrida fría o con `.pyc` por compilar es **[inferido]**: no tengo la salida de aquel día. Si el desarrollador quiere un umbral de producción, la mediana de tres corridas es un dato mejor que el de una sola.
3. **`nivel=ERROR` 27 y 27: no es comparable con el «6 y 6» de la 07-01.** El resumen explica el cambio: los 6 del 15-12 calzan con el archivo vigente (30-11 al 14-12); hoy se contaron también los rotados (20, del 25-10 al 18-11) y 1 del 15-12 posterior a aquel conteo, y 6 + 20 + 1 = 27 [derivado de lo dicho; la explicación es [inferido]]. **No es un aumento brusco ni de la 07-02**: el contador no cambió entre antes y después del despliegue. **Falta saber de qué tipo es el error `root` del 15-12** (y, de paso, el de los 25 `root` en general): pendiente nuevo.
4. **Del registrador, se cumple una mitad.** «Ninguna línea dice `pedidos.services` ni `pedidos.selectors`»: **se cumple** (0). «Las líneas de la aplicación siguen diciendo `pedidos.views`»: **no se ejercitó**, porque ninguna vista registró nada en la ventana (las 6 líneas son de `pedidos.apps` y `pedidos.mantencion`). Se vuelve a ver con la primera escritura real.
5. **La ventana empieza a las 08:58:38, antes del `Starting uWSGI` de las 08:58:57.** Lo leo como el inicio de la ventana de búsqueda (una marca de corte tomada antes del Reload), no como una línea del log [inferido].
6. **`aplicacion_lista` 0,28 s es la más baja de siete arranques** (rango anterior 0,33 a 0,69 s) y **no se atribuye a la 07-02**: no se espera que el cambio la mueva (las vistas, los servicios y los selectores se cargan en la primera petición). Se explica por una caché tibia [inferido]. `ready_in` no vino en el traspaso.
7. **Hora del despliegue:** se dijo ~08:50; el log dice 08:58:57 y vale el log. El checkout fue a las 08:57, de modo que las 08:50 no podían ser el Reload.
8. **Contador de CPU:** esta vez la lectura es coherente (0,00 s → 4,73 s, 4 %), pero **no se sabe qué contador era** y el «0,00 s al inicio» se repite como en la 07-01. **No cierro** el pendiente (c) de la 07-01: lo dejo con la lectura nueva anotada.
9. **Día 0 sin escrituras (D9 = A):** es una limitación consciente. Lo que más cambió (las escrituras) lo cubrieron la suite, las pruebas directas y Playwright en local; en producción solo lo cubre la primera escritura real. Si falla, retroceso inmediato a `v7.1-vistas-modulos` (`retroceso.md`, caso 1).
10. **Plazo: «Run until» 2027-01-15.** El día 0 de la 07-02 y el de la `v7.3` (cuando llegue) cierran antes de esa fecha, o se renueva antes.
11. **El bloque F no viaja.** `v7.3-cantidades-decimal` se despliega aparte; su partida y retroceso será `v7.2-servicios-selectores` (la fila de la sección 5 lo deja dicho).

## Pendientes (en el registro, sección 3)

- **(a)** **Primera escritura real** (crear un pedido, ingresar un pago, convertir una cotización…): `server.log` sin `ERROR` nuevo y el resultado como siempre. **Mientras no ocurra, la 07-02 no pasa a `Terminada`.**
- **(b)** **Tipo del error `root` del 15-12** (posterior al conteo de la 07-01) y de los 25 `root` en general.
- **(c)** **«Run until» 2027-01-15:** cerrar el día 0 antes o renovar.
- **Con nota nueva:** la salvedad del `importtime` de la 07-01 (matizada), el contador de CPU (lectura nueva, contador sin identificar) y la fila de «Renovar la web app».
- **Siguen igual:** rotación del 15-12 sin identificar (hoy no se informó nada de la rotación), base fija (`BASE_FIJA_BYTES`, sin aplicar: la 07-02 no toca `pedidos/disco.py`), el tiempo de la petición del panel el 15-12 (no medido), `mysql.W002`, los `OSError: write error` (AUD-04-004), el **bloque F** (pasos 22 a 25) y las propuestas de la bitácora de ejecución que decide el desarrollador (la frase de `pruebas.md`, sección 4, el docstring de `ConversionCotizacionForm`, mover las filas D1 a D10 de la sección 3 a «Cerradas» y evaluar los tres `@dataclass`).

## Textos que sigue aplicando el desarrollador

**Ninguno.** No propongo cambios a `AGENTS.md`, `DESIGN.md`, `README.md` ni `_planificacion/README.md`. **Una constancia:** `_planificacion/README.md` aparece entre los archivos que cambian entre las dos etiquetas (`git diff --name-only`); no lo toqué yo y su cambio viaja sin efecto en el servidor.

## Verificación

- `git status`: solo archivos `.md` modificados o nuevos (ver la entrega); ningún archivo de código, pruebas, plantillas, `AGENTS.md`, `DESIGN.md`, `README.md` de la raíz, `_planificacion/README.md`, `.claude/`, `.mcp.json` ni `.git/`.
- Los enlaces nuevos apuntan a archivos que existen: esta bitácora, la iteración, `bitacora-07-02-ejecucion.md`, `bitacora-07-02-redaccion.md`, `bitacora-07-01-despliegue.md`, `despliegue.md` y `arranque-en-frio.md`.
- Los finales de línea se conservaron: `despliegue.md` sigue en CRLF sin líneas LF sueltas (comprobado con un script de solo lectura); los demás archivos, en LF.
- No se ejecutaron pruebas, `check` ni `makemigrations`: sin cambios de código (la última verificación es la de la ejecución local: 1.039 `OK`, 2 omitidas).

## Commit sugerido

`Épica 7 - Iteración 07-02: registra el despliegue de v7.2-servicios-selectores y su día 0 en lecturas (importtime +20 ms); falta la primera escritura real; solo documentos.` (172 caracteres, contados; `wc -m` en esta consola cuenta bytes y da 175, también bajo 200)
