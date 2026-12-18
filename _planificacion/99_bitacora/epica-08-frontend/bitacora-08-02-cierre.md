# Bitácora 08-02 · Estáticos y plantillas globales (cierre)

- **Fecha:** 2026-12-18
- **Agente:** Claude Code (Sonnet 5.5)
- **Iteración:** [08-02 · Estáticos y plantillas globales](../../10_epicas/epica-08-frontend/iteracion-08-02-estaticos-y-plantillas-globales.md) · [redacción](bitacora-08-02-redaccion.md) · [ejecución](bitacora-08-02-ejecucion.md) · [evidencia 08-02](../../10_epicas/epica-08-frontend/evidencia-08-frontend/evidencia-08-02.md)
- **Estado final:** **Terminada** (2026-12-18), tras el día 0 de `v8.1-estaticos-plantillas`. Cierre solo de documentos.
- **Marcas:** [consola] salida pegada por el desarrollador; [dicho] lo afirmó él; [captura] lo vio en una captura que él mostró; [verificado] lo comprobé yo en local, con `git` de solo lectura; [derivado] cálculo sobre lo anterior; [inferido] deducción mía. **El agente no vio producción.**

## Resumen

El desarrollador desplegó la 08-02 como `v8.1-estaticos-plantillas` (etiqueta anotada con objeto `04e3259` sobre `f03b5c8`, partida `v7.5-deuda-tecnica-menor`), sin respaldo previo porque no hubo migraciones. `collectstatic` copió exactamente **3 archivos** (130 sin cambios), las plantillas cargaron con los nombres nuevos antes del Reload, hubo un solo `Starting uWSGI` (11:54:14, hora de Chile) con `aplicacion_lista` 0,49 s y las tres direcciones nuevas respondieron 200. La 404 propia se vio con estilos y navegación, `server.log` no tuvo ningún error nuevo (`nivel=ERROR` 7 y 7) y, ya cerrado el día 0, el desarrollador borró la carpeta huérfana (`staticfiles/pedidos`, D6-B). P1 a P6 quedan conformes y la iteración pasa a `Terminada`. Este cierre solo escribe documentos: no toca código, pruebas, `AGENTS.md`, `DESIGN.md`, `README.md` ni `_planificacion/README.md`.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `_planificacion/10_epicas/epica-08-frontend/evidencia-08-frontend/evidencia-08-02.md` | P3 a P6 respondidas, conclusión con tres advertencias y «Lo que no se pudo verificar» actualizado. **P1 y P2, sin tocar** |
| `docs/operacion/despliegue.md` | 3.25: estado y etiqueta confirmados, apartado D completo, nota de D6-B en los pasos 9 y 10 y en el apartado C; fila nueva en la sección 5 (imita la de la `v7.5`) |
| `_planificacion/10_epicas/epica-08-frontend/iteracion-08-02-estaticos-y-plantillas-globales.md` | Estado `Terminada`; etiqueta, respaldo y retroceso con su resultado; criterio del día 0 marcado; «Resultado del día 0 en producción» y avisos para la 08-03 |
| `_planificacion/99_bitacora/epica-08-frontend/bitacora-08-02-cierre.md` | Nuevo (esta bitácora) |
| `_planificacion/00_producto/registro-pendientes.md` | Sección 0 reescrita (la entrada anterior pasa sin cambios al inicio de «Estados anteriores»), fila de la 08-02 en `Terminada` y línea en «Diciembre 2026». Finales de línea conservados (LF) |
| `_planificacion/00_producto/auditoria-tecnica.md` | AUD-02-016: nota de que D1 de la 04-05 quedó cumplida (estado «Resuelto» sin cambio) |

**No se tocaron:** código, pruebas, plantillas, `AGENTS.md`, `DESIGN.md`, `README.md`, `_planificacion/README.md`, `docs/operacion/arranque-en-frio.md` (ver «Pendientes»), `.env`, `.claude/`, `.mcp.json`, respaldos ni PythonAnywhere.

## Verificación

- **Lo que comprobé yo, en local y solo lectura [verificado]:** `git rev-parse v8.1-estaticos-plantillas` → objeto `04e3259…` y `…^{commit}` → `f03b5c8`; `git cat-file -t` → `tag` (anotada); `git log v7.5-deuda-tecnica-menor..v8.1-estaticos-plantillas` → **16 commits**; `git diff --shortstat` entre las dos etiquetas: 65 archivos (+5.203 −109) en total y, fuera de `_planificacion/` y `docs/`, **50 archivos (+1.878 −54)**; los diffs de `requirements.txt`, `pedidos/migrations` y `pedidos/models` salen **vacíos**. Los 50 son: siete renombres, 28 plantillas, `errores.py`, `settings.py`, `AGENTS.md`, `DESIGN.md`, `README.md`, cinco pruebas actualizadas, la guardia nueva y los cuatro archivos de la 08-01 (`scripts/diagnostico/` y sus dos pruebas), como decía 3.25, apartado A.
- **Lo que me dijo el desarrollador [consola, dicho, captura]:** todo lo demás (checkout, `collectstatic`, `plantillas OK`, `makemigrations`, `migrate --plan`, `check --deploy`, arranque, direcciones, pantallas, registros y D6-B). Está en la evidencia 08-02 (P3 a P6) y en `despliegue.md`, 3.25 D, con su marca.
- **Pruebas:** no se corrieron en este cierre (solo documentos). La última corrida es la de la ejecución: **1.184 pruebas `OK`, 2 omitidas** (933 s) [consola, 2026-12-18]. No se informó una corrida sobre la etiqueta.
- **Revisión de pantallas:** hecha en la ejecución con Playwright MCP en el 8001 (ver la [bitácora de ejecución](bitacora-08-02-ejecucion.md)); en producción la hizo el desarrollador (P5), sin medición.

## Migraciones

Ninguna. El despliegue no tuvo migraciones (`makemigrations --check --dry-run` → `No changes detected` y `migrate --plan` sin operaciones en el servidor [consola]).

## Criterios de aceptación

- [x] Todos los de local, ya marcados al entregar la ejecución.
- [x] **Del desarrollador, tras el despliegue (día 0):** P1 a P6 respondidas y conformes; un solo `Starting uWSGI` (11:54:14); cero `TemplateDoesNotExist`; ningún `nivel=ERROR` nuevo (7 y 7) [consola].
- [x] Estado `Terminada`; despliegue (etiqueta, respaldo y retroceso) y día 0 registrados en la iteración, `despliegue.md` (3.25, apartado D y sección 5) y el registro.

## Decisiones tomadas

- **D5 a D7 ya estaban resueltas** [dicho, 2026-12-18]; se aplicaron tal cual: etiqueta `v8.1-estaticos-plantillas`, D6-B ejecutada hacia las 12:16 y las cinco pantallas de la 08-01 revisadas en local.
- **Rotulado de la evidencia:** P1 [captura]; P2, P3 y P6 [consola]; P4 y P5 [dicho], con la 404 propia y la página de error de la dirección vieja como [captura]. Se conserva la distinción: ninguna cifra de producción figura como [verificado] por el agente.
- **No hace falta una RDA** (S5 de la iteración).

## Pendientes y riesgos

- **Sin bloquear, siguen abiertos** (todos del registro; no se tocaron): D3 (las cifras de la siembra) y D8 (el contraste con producción) de la 08-01 y decidir si la 08-09 mide el «antes» y el «después» el mismo día, el commit de la 08-01 (sus commits ya están en `main` y viajaron en la etiqueta [verificado con `git log`]; el registro lo seguía anotando como pendiente del desarrollador y no lo di por cerrado), `aplicacion_lista` (fila abierta: ahora **0,49 s**, una sola muestra), escrituras sin observar en producción, «Run until» **2027-01-15**, contador de CPU de las consolas, salvedad del `importtime` de la 07-01, base local con 6 de 12 migraciones y los archivos auxiliares de `.playwright-mcp/`.
- **`docs/operacion/arranque-en-frio.md` no se actualizó con el arranque de 0,49 s** (no estaba en la lista de este cierre; la 07-04 sí lo hizo con el suyo). Queda como propuesta: agregar una actualización de la 08-02 en el apartado de actualizaciones, con `aplicacion_lista` 0,49 s y `ready_in` 1 s [consola], sin concluir nada de una sola muestra.
- **La 500 propia** solo la cubren las pruebas; no se provoca en producción.
- **Retroceso:** a `v7.5-deuda-tecnica-menor` exige `collectstatic --noinput` antes del Reload (la huérfana ya no existe).
- **Avisos para la 08-03** (no se hacen aquí): ya no existe `extends 'pedidos/base.html'`; las guardias G2 y G4 lo vigilan, y ninguna cubre `{% include %}`, que la 08-03 introduce en `templates/partials/` (ampliar G1 y G2 con una línea).

## Propuesta para el desarrollador (no edité `README.md`)

**`README.md`, sección 3 («Cómo está construido»), línea 41.** El árbol de la sección 4 ya está al día (`6c53ab6`); esta frase no.

- **Texto actual:** `Es un **monolito** de Django con el patrón Modelo-Vista-Plantilla: una sola aplicación, `pedidos`, contiene los modelos, las vistas, los formularios, las plantillas y los archivos estáticos.`
- **Texto propuesto:** `Es un **monolito** de Django con el patrón Modelo-Vista-Plantilla: una sola aplicación, `pedidos`, contiene los modelos, las vistas, los formularios y las plantillas de cada pantalla; la plantilla base, las páginas de error, el acceso y los archivos estáticos propios viven en `templates/` y `static/`, en la raíz del proyecto.`
- **Por qué:** desde la `v8.1` los estáticos ya no están en `pedidos` y de las plantillas solo están allí las de cada pantalla. **Si no se cambia:** la sección 3 contradice el árbol de la sección 4 del mismo archivo. (La 08-04 volverá a tocar esta frase al ordenar las otras 28 plantillas por dominio.)

## Commit sugerido

`Épica 8 - Iteración 08-02: cierra la 08-02 como Terminada tras el día 0 de v8.1-estaticos-plantillas (collectstatic copió 3 archivos, P1 a P6 conformes, arranque 0,49 s); solo documentos` (190 caracteres)
