# Bitácora 08-03 · Parciales de plantilla (cierre)

- **Fecha:** 2026-12-19
- **Agente:** Claude Code (Sonnet 5.5)
- **Iteración:** [08-03 · Parciales de plantilla](../../10_epicas/epica-08-frontend/iteracion-08-03-parciales-de-plantilla.md) · [redacción](bitacora-08-03-redaccion.md) · [ejecución](bitacora-08-03-ejecucion.md) · [evidencia 08-03](../../10_epicas/epica-08-frontend/evidencia-08-frontend/evidencia-08-03.md)
- **Estado final:** **Terminada** (2026-12-19), tras el día 0 de `v8.2-parciales-plantilla`. Cierre solo de documentos.
- **Marcas:** [consola] salida pegada por el desarrollador; [dicho] lo afirmó él; [verificado] lo comprobé yo en local, con `git` de solo lectura; [derivado] cálculo sobre lo anterior; [inferido] deducción mía. **El agente no vio producción.**

## Resumen

El desarrollador desplegó la 08-03 como `v8.2-parciales-plantilla` (etiqueta anotada con objeto `cbd968c` sobre `cc6d246`, partida `v8.1-estaticos-plantillas`), sin respaldo previo, sin migraciones y sin `collectstatic` (el diff de `static` salió vacío). Las 11 plantillas cargaron antes del Reload, hubo un solo `Starting uWSGI` (2026-12-19, 08:41:09, hora de Chile) con `aplicacion_lista` 0,62 s y `ready_in` 2 s, y los registros no muestran errores nuevos (`TemplateDoesNotExist` 0 y 0, `nivel=ERROR` 7 y 7). El desarrollador comprobó en el navegador los seis puntos de P3 (sin 403 al cerrar sesión ni errores 500) y la búsqueda sin resultados de P4. P1 a P5 quedan conformes; P6 (el celular) era opcional y no se hizo. La iteración pasa a `Terminada`. Este cierre solo escribe documentos: no toca código, pruebas, plantillas, estáticos, `AGENTS.md`, `DESIGN.md`, `README.md` ni `_planificacion/README.md`.

**Desfase declarado:** el checkout se hizo el 2026-12-18 por la tarde y el Reload el 2026-12-19 por la mañana, unas 13 horas después. Entre ambos la aplicación siguió con el código ya cargado y los registros no muestran errores en ese tramo [consola].

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `_planificacion/10_epicas/epica-08-frontend/evidencia-08-frontend/evidencia-08-03.md` | P4 respondida (conforme, [dicho]), «Lo que no se pudo verificar» actualizado (lo resuelto, tachado; lo no visto, declarado) y una conclusión con tres advertencias. **P1, P2, P3, P5 y P6, sin tocar** |
| `docs/operacion/despliegue.md` | 3.26: estado y etiqueta confirmados, apartado D completo; fila nueva en la sección 5 (imita la de la `v8.1`) |
| `_planificacion/10_epicas/epica-08-frontend/iteracion-08-03-parciales-de-plantilla.md` | Estado `Terminada`; etiqueta, respaldo y retroceso con su resultado; último criterio marcado; «Resultado del día 0 en producción» y avisos para la 08-04 |
| `_planificacion/99_bitacora/epica-08-frontend/bitacora-08-03-cierre.md` | Nuevo (esta bitácora) |
| `_planificacion/00_producto/registro-pendientes.md` | Sección 0 reescrita (la entrada anterior de «Última actualización» pasa sin cambios al inicio de «Estados anteriores»), fila de la 08-03 en `Terminada`, nota nueva en la fila abierta de `aplicacion_lista` y línea en «Diciembre 2026». Finales de línea conservados (LF) |

**No se tocaron:** código, pruebas, plantillas, estáticos, `AGENTS.md`, `DESIGN.md`, `README.md`, `_planificacion/README.md`, `_planificacion/00_producto/auditoria-tecnica.md` (ver más abajo), `docs/operacion/arranque-en-frio.md` (ver «Pendientes»), `.env`, `.claude/`, `.mcp.json`, respaldos ni PythonAnywhere.

## Verificación

- **Lo que comprobé yo, en local y solo lectura [verificado]:** `git rev-parse v8.2-parciales-plantilla` → objeto `cbd968c…` y `…^{commit}` → `cc6d246…`; `git cat-file -t` → `tag` (anotada); la etiqueta trae **4 commits** desde `v8.1-estaticos-plantillas`; `git diff --shortstat` entre las dos etiquetas, fuera de `_planificacion/` y `docs/`: **23 archivos (+966 −483)** (`base.html` y `login.html`, siete parciales, cinco listados, cuatro páginas de eliminar, dos pruebas y los tres documentos protegidos); los diffs de `static`, `pedidos/static`, `pedidos/migrations`, `pedidos/models`, `pedidos/views`, `settings.py` y `requirements.txt` salen **vacíos**. El commit de la evidencia (`476a99b`) es posterior a la etiqueta y no viaja con ella.
- **Lo que me dijo el desarrollador [consola, dicho]:** todo lo demás (checkout, `plantillas OK`, `makemigrations`, `migrate --plan`, `check --deploy`, arranque, pantallas, búsqueda vacía y registros). Está en la evidencia 08-03 (P1 a P5) y en `despliegue.md`, 3.26 D, con su marca.
- **Pruebas:** no se corrieron en este cierre (solo documentos). La corrida sobre el código de la etiqueta la hizo el desarrollador en su PC: **1.224 pruebas `OK`, 2 omitidas, 2.127 s** [consola].
- **Revisión de pantallas:** la de la ejecución, con Playwright MCP en el 8001 (40 revisiones; ver la [bitácora de ejecución](bitacora-08-03-ejecucion.md)); en producción la hizo el desarrollador (P3 y P4), sin capturas.

## Migraciones

Ninguna. El despliegue no tuvo migraciones (`makemigrations --check --dry-run` → `No changes detected` y `migrate --plan` sin operaciones en el servidor [consola]).

## Criterios de aceptación

- [x] Todos los de local, ya marcados al entregar la ejecución.
- [x] **Del desarrollador, tras el despliegue (día 0):** P1 a P5 respondidas y conformes (P6, opcional, sin hacer); un solo `Starting uWSGI` (08:41:09); cero `TemplateDoesNotExist`; el cierre de sesión funciona sin 403 [consola, dicho].
- [x] Estado `Terminada`; despliegue (etiqueta, respaldo y retroceso) y día 0 registrados en la iteración, `despliegue.md` (3.26, apartado D y sección 5) y el registro.

## Decisiones tomadas

- **Rotulado de la evidencia:** P1, P2 y P5 [consola]; P3 y P4 [dicho]; P6 no se hizo. Se conserva la distinción: ninguna cifra de producción figura como [verificado] por el agente.
- ~~**Los cinco textos de `AGENTS.md`, `DESIGN.md` y `README.md`, y la línea 41 del `README.md` (de la 08-02), figuran como resueltos:** el desarrollador los aplicó en `cc6d246`~~ [verificado con `git show --stat`: `AGENTS.md`, `DESIGN.md` y `README.md`]. **Corrección (2026-12-22):** la frase era inexacta. Se aplicaron los otros cuatro textos y la línea 41, pero **no** el de `AGENTS.md`, línea 145 (agregar `templates/` y `static/` a «Permitido sin consulta»): el desarrollador decidió no aplicarlo y mantiene la consulta previa [dicho].
- **`auditoria-tecnica.md` no se tocó:** ningún hallazgo cambia de estado. AUD-05-004 (la tarjeta de restaurar) sigue abierto por D7 = A y AUD-06-001 (el menú en pantallas angostas) sigue abierto; sus notas de la 08-03 dicen «en revisión; sin desplegar», una etiqueta de estado que ya quedó vieja y que **no** se corrigió para no tocar el archivo sin un cambio de hallazgo.
- **No hace falta una RDA.**

## Pendientes y riesgos

- **Sin bloquear, siguen abiertos** (todos del registro; no se tocaron salvo lo indicado): D3 (las cifras de la siembra) y D8 (el contraste con producción) de la 08-01 y decidir si la 08-09 mide el «antes» y el «después» el mismo día; `aplicacion_lista` (fila abierta, **con nota nueva**: 0,62 s, una sola muestra, dentro del rango y en su parte alta); escrituras sin observar en producción; «Run until» **2027-01-15**; contador de CPU de las consolas; salvedad del `importtime` de la 07-01; base local con 6 de 12 migraciones y los archivos auxiliares de `.playwright-mcp/`.
- **Sin ver con datos reales:** la 500 propia (solo la cubren las pruebas), «Nuevo pedido» y el detalle de un pedido, el celular (P6: el defecto de los controles de página bajo 640 px sigue medido solo a 360 px en el servidor de pruebas) y el costo de dibujar la primera página en frío.
- **`docs/operacion/arranque-en-frio.md` no se actualizó** con los arranques de la 08-02 (0,49 s) ni de la 08-03 (0,62 s); no estaba en la lista de este cierre. Queda como propuesta: una actualización con las dos cifras y sin concluir nada de dos muestras.
- **Propuestas abiertas del registro, sección 4 (sin cambio):** la paginación de pedidos y cotizaciones oculta bajo 640 px, el `orden` que se pierde al paginar en pedidos, el `aria-label="Pagination"` en inglés y «modal» en `DESIGN.md` frente a las páginas de confirmación (y AUD-05-009, propuesto a la 08-07).
- **Retroceso:** a `v8.1-estaticos-plantillas` no exige `collectstatic` (`static/` es el mismo); un retroceso aún más atrás, a `v7.5-deuda-tecnica-menor`, sí.
- **Avisos para la 08-04** (no se hacen aquí): `pedidos/tests/test_mutaciones_post.py:21` fija la carpeta `pedidos/templates/pedidos/` y lee cada plantilla por su nombre; los `assertTemplateUsed('pedidos/…')` siguen nombrando las plantillas que se moverán; G10 debe ampliarse a las carpetas por dominio. Los parciales no cambian de nombre ni de lugar.
- **Aviso para la 08-05:** `tailwind.config` vive solo en `templates/partials/_head.html`; al quitarla hay que cambiar G8 y C2 en el mismo commit.

## Commit sugerido

`Épica 8 - Iteración 08-03: cierra la 08-03 como Terminada tras el día 0 de v8.2-parciales-plantilla (P1 a P5 conformes, cierre de sesión sin 403, arranque 0,62 s, sin errores nuevos); solo documentos`
