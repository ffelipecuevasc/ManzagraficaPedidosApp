# Bitácora 06-02 · Orden de mantención diaria · Fase 2

- **Fecha:** 2026-12-04 (horas de Chile)
- **Agente:** Claude Code (Sonnet 5.5)
- **Estado final:** **En revisión.** Fases 1 y 2 hechas en local; falta el despliegue y el día 0, que hace el desarrollador con [evidencia-06-02](../../10_epicas/epica-06-mantencion-respaldos/evidencia-06-mantencion-respaldos/evidencia-06-02.md). Sin commit, etiqueta, migraciones ni producción; ningún `mysqldump` ejecutado.
- **Partida:** fase 1 publicada en `c0767b8` ([bitacora-06-02-fase-1](bitacora-06-02-fase-1.md)).
- **Origen de los datos:** **[consola]** = salida de un comando que corrió el agente en el PC de desarrollo (MySQL local en Docker); **[dicho]** = lo afirma el desarrollador (las mediciones de abajo las hizo él); **[código]** = verificado leyendo el código.

## Resumen

El desarrollador fijó, con sus mediciones, el **tope del volcado en 15 s** y el **umbral de la primera visita en 5 s**. Antes de fijar los valores se escribieron las pruebas 4, 4 bis y del umbral; las que dependían de los valores o del registro del corte por tope fallaron (7 de 21). Después se fijaron las constantes en `pedidos/mantencion.py` y se agregó el manejo del corte por tope: una línea `WARNING` legible, sin traza ni texto técnico, que deja el corte pendiente para el día siguiente. La suite completa dio 671 pruebas `OK`. Se escribió la evidencia de despliegue y día 0 y se actualizaron la iteración, la documentación operativa y el registro.

## Datos y decisiones del desarrollador (2026-12-04, dichos por él)

| Dato | Valor | Origen |
| :--- | :---- | :----- |
| Tope del volcado (`TOPE_VOLCADO_SEGUNDOS`) | **15 s** | dicho |
| Umbral de la primera visita (`UMBRAL_PRIMERA_VISITA_SEGUNDOS`) | **5 s** | dicho |
| Réplica local: 15 corridas con `docker exec` | de 0,281 a 0,371 s; promedio 0,302 s; la primera, 0,371 s; volcado de 1.627.123 bytes. **Es un piso** (MySQL local) | dicho |
| Producción: una corrida con `v6.1`, `generar_respaldo_mysql()`, 12:21 | 2,359 s | dicho |
| Referencias de noviembre | 0,861 s y 1,994 s | documento (respaldo.md) |

- **Por qué el tope es amplio.** Con un solo dato de producción, 15 s son unas 6 veces la corrida medida: corta un volcado trabado, no uno lento. Un tope muy bajo dejaría de respaldar sin que nadie lo note (no hay aviso hasta la 06-04 y la 11-01); uno muy alto retiene al único worker. El umbral de 5 s es unas 2 veces la corrida de producción: avisa antes de llegar al tope. El umbral mide la **mantención** de la primera visita, no el resto de la página.
- **R3 se materializó:** esa corrida de producción empujó fuera `respaldo_01-12-2026_10-08-08.sql` [dicho]. Aceptado hasta la 06-03; la rotación no se tocó.
- **Hallazgo:** `scripts/diagnostico/medir_volcado.py` **no sirve en el PC del desarrollador**. Llama a `generar_respaldo_mysql()`, que ejecuta `mysqldump` desde el `PATH`, y ese equipo no lo tiene ni se instala (`replica-local.md`). Por eso la medición se hizo con `docker exec`. **No se modificó el script** (hay que consultarlo): queda como propuesta en el registro (¿aceptar que mida por `docker exec` o dejarlo solo para equipos con `mysqldump`?) y documentado en `docs/operacion/mantencion-diaria.md`, sección 6. Esto no afecta al código de la aplicación, que corre `mysqldump` en el servidor.

## Pruebas

| Momento | Resultado [consola] |
| :------ | :------------------ |
| Línea base de la fase 2 | 650 pruebas, `OK` (fase 1, 1.129 s) |
| Pruebas nuevas antes de fijar los valores (clases `PonerseAlDiaTests`, `TopeDelVolcadoTests`, `UmbralDeLaPrimeraVisitaTests` y `RegistroDeLaEjecucionTests`, 29 pruebas) | **8 fallos.** 7 reales: la mantención no le pasaba el tope al volcado (`None`), el umbral no avisaba, el corte por tope no dejaba un `WARNING` legible (iba como error con traza), el resultado del paso, la salida de la orden manual y las constantes. El octavo fue un **error de mi prueba** (`test_el_cambio_de_anio_…`: con la hora congelada en 2027 la sesión creada hoy ya estaba vencida y el panel redirigía al login); se corrigió iniciando sesión con el reloj fijado |
| Pruebas que **ya pasaban** antes de fijar los valores | 14 de las 21 nuevas: las de «ponerse al día» (7; la lógica del corte pendiente es de la fase 1 y la ejercitan las pruebas 2 y 3) y las que la fase 1 ya cubría de forma general (el panel responde 200 sin texto técnico, no queda archivo parcial ni evento, no se reintenta el mismo día, el corte queda pendiente para el día siguiente, una visita rápida no avisa). No fallan a propósito: documentan comportamiento que debe seguir igual |
| `test_mantencion.py` después | 68 pruebas, `OK` |
| **Suite completa después** | `python manage.py test pedidos` → **671 pruebas, `OK`, 716 s.** 671 = 650 + 21 |
| `python manage.py check` / `makemigrations --check --dry-run` | Sin problemas / «No changes detected» |
| `check --deploy` con `DEBUG=False` en local | 5 advertencias (las cinco de siempre con `SEGURIDAD_PRODUCCION` apagada: `despliegue.md`, sección 2); en el servidor deben ser solo W005 y W021 |

Pruebas escritas (todas en `pedidos/tests/test_mantencion.py`; ninguna ejecuta `mysqldump`: `generar_respaldo_mysql` está reemplazado):

- **4 · `PonerseAlDiaTests` (8):** sin respaldo del corte del 1, una visita el día 3 respalda y la segunda del mismo día no repite; con la marca puesta no repite; el respaldo tardío cubre el corte y se hace otro recién el 15; cambio de mes (el corte del 1 pendiente se respalda el 2; un respaldo del 15 no cubre el 1 del mes siguiente); el corte del 15 pendiente se respalda el 16; cambio de año.
- **4 bis · `TopeDelVolcadoTests` (9):** el volcado que excede el tope no rompe el panel ni muestra texto técnico; las métricas y la purga quedan hechas; no deja archivo parcial ni evento; **se registra de forma legible** (un solo `WARNING`, con el tope y el corte pendiente, sin traza ni nombres de clase); el resultado del paso lo dice; la mantención pasa 15 s al volcado; **no se reintenta el mismo día**; el corte queda pendiente para el día siguiente (y al siguiente éxito queda cubierto); la orden manual informa y termina con error sin texto técnico.
- **Umbral · `UmbralDeLaPrimeraVisitaTests` (4):** una visita que lo pasa deja un `WARNING` legible (reloj falso, sin esperar); una rápida no avisa; justo en el umbral no avisa; avisa aunque el volcado no haya corrido.
- **`RegistroDeLaEjecucionTests`:** la prueba de la fase 1 que fijaba `None` pasó a fijar 15 y 5.
- **El tope como mecanismo real** (matar `mysqldump`, borrar el parcial, lanzar `RespaldoExcedioTope`) sigue cubierto por `TopeComoParametroTests` de la fase 1, con `subprocess.run` reemplazado: ninguna prueba ejecuta un proceso real de volcado.

## Consultas del panel (regla 12) [consola]

Sin cambios respecto de la fase 1: **primera visita 15, segunda 5** (antes de la 06-02: 11 y 5). Siguen fijadas en `ConsultasDelPanelTests` y pasan. Las constantes no agregan consultas.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `pedidos/mantencion.py` | `TOPE_VOLCADO_SEGUNDOS = 15` y `UMBRAL_PRIMERA_VISITA_SEGUNDOS = 5` con sus mediciones en el comentario; el paso `respaldo` captura `RespaldoExcedioTope` (excepción concreta, no la amplia): `WARNING` legible sin traza, paso `fallido`, corte pendiente |
| `pedidos/tests/test_mantencion.py` | 21 pruebas nuevas (4, 4 bis y umbral) y el ajuste de una de la fase 1 |
| `docs/operacion/mantencion-diaria.md` | Estado, sección 4 (las dos líneas `WARNING`), sección 5 (qué hacer si el tope corta varios días), sección 6 reescrita con valores, mediciones y el hallazgo del script |
| `_planificacion/10_epicas/epica-06-mantencion-respaldos/iteracion-06-02-orden-de-mantencion-diaria.md` | Estado `En revisión`; D3 con valores y datos; criterio 6; R3 materializado; R9 a R11 con sus pruebas; pruebas 4 y 4 bis; etiqueta |
| `…/evidencia-06-mantencion-respaldos/evidencia-06-02.md` | **Nuevo:** despliegue y día 0 con los comandos exactos |
| `_planificacion/00_producto/registro-pendientes.md` | Estado, pendientes y la propuesta sobre `medir_volcado.py` |
| Esta bitácora | Nueva |

No se tocaron `pedidos/utils.py`, `purgar_registros.py`, la rotación, `settings.py`, `AGENTS.md` ni `medir_volcado.py`.

## Migraciones

- **Ninguna.** `makemigrations --check --dry-run`: «No changes detected» [consola].

## Revisión de pantallas

- **No se hizo.** No cambió ninguna plantilla ni estático, y el agente no abre el panel en el servidor de pruebas (ejecutaría `mysqldump`, riesgo documentado en la fase 1). Las revisa el desarrollador el día 0.

## Criterios de aceptación

- [x] Pruebas 4 y 4 bis y la del umbral escritas **antes de fijar los valores**, con 7 fallos reales (los demás ya pasaban, ver «Pruebas»).
- [x] El volcado que excede el tope no rompe el panel, no deja `.sql` parcial, deja el corte pendiente y no se reintenta el mismo día (probado).
- [x] La visita que pasa el umbral deja un `WARNING` (probado).
- [x] Un corte por tope queda registrado de forma legible en `pedidos.mantencion`, sin texto técnico para el usuario (probado en el panel y en la orden manual).
- [x] Suite completa en verde (671); `check` sin problemas; sin cambios de modelo.
- [x] Criterio 6 de la iteración en local: 15 corridas en la réplica, una en producción, tope y umbral fijados y probados.
- [ ] **Falta, el día 0 (desarrollador):** tiempo de pared y CPU (con hijos) de la orden en producción, respaldo manual verificado, panel dos veces, «Estadísticas» sin escritura y conteo de `HistorialBD` (evidencia-06-02).
- [ ] No bloquea: el primer respaldo automático de un día 1 o 15 (próximo, 2026-12-15).

## Decisiones tomadas

- **El corte por tope es `fallido` pero va como `WARNING` sin traza**, no como error con traza: es una condición esperada y la traza solo agregaría ruido en `server.log`. Un fallo distinto del respaldo (sin `mysqldump`, credenciales, disco) sigue yendo como `ERROR` con traza.
- **Se mantuvo el paso como `fallido`** (no un estado nuevo) para que la orden manual termine con error y el desarrollador lo vea el día 0.
- **No se reintenta el mismo día** (decisión 1 de la fase 1); el reintento es la primera visita del día siguiente.

## Pendientes y riesgos

- **El despliegue exige respaldo previo verificado** (la purga borra filas de `RegistroEvento` y cada respaldo rota los volcados). Va primero, con `v6.1-fechas-locales` activo (evidencia, sección 1).
- **R3:** cada respaldo del día 0 (el previo y el forzado) empuja fuera uno de los 5. Descarga y verifica cada uno antes de generar el siguiente.
- **Hoy la fila de `HistorialBD` del día 0 ya existe** (visitas anteriores al despliegue), así que el panel **no** ejecuta la mantención ese día; la primera visita real es la del día siguiente. Por eso el día 0 se ejecuta a mano con `--forzar-respaldo`.
- **El tope de 15 s sale de un solo dato de producción.** El dato del día 0 (la orden manual, con CPU) los afina. Si el tope corta varios días seguidos, el volcado creció o la red se volvió lenta (`mantencion-diaria.md`, sección 5).
- **El umbral mide la mantención**, no el tiempo total de la página; no avisa si el resto del panel es lento.
- **Propuesta (registro):** decidir si `medir_volcado.py` acepta medir por `docker exec`.
- **Propuesta de texto para `AGENTS.md`** (sección 5, Playwright, paso 1; protegido; ya propuesta en la fase 1): advertir que el panel puede ejecutar `mysqldump` cualquier día sin respaldo posterior al último corte.

## Commit sugerido

`Épica 6 - Iteración 06-02: fija el tope del volcado (15 s) y el umbral de la primera visita (5 s), completa las pruebas de ponerse al día y de tope, y deja la evidencia del despliegue`
