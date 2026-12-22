# Bitácora 08-04 · Plantillas en carpetas semánticas (ejecución)

- **Fecha:** 2026-12-22
- **Agente:** Claude Code (Sonnet 5.6)
- **Estado final:** En revisión
- **Iteración:** [08-04](../../10_epicas/epica-08-frontend/iteracion-08-04-plantillas-en-carpetas-semanticas.md). **Base:** `main`, árbol limpio, sin cambios en plantillas, vistas, pruebas, scripts ni `despliegue.md` desde `d93b7b4`.
- **Autorización** [dicho]: inicio aprobado, consulta previa para mover archivos, S1 a S8 confirmados y D1 a D6 resueltas el 2026-12-19 con las recomendadas (todas A).
- **Marcas:** [consola] salida de un comando o de una herramienta que ejecuté; [derivado] deducción sobre algo verificado; [inferido] no comprobado.

## Resumen

Las 29 plantillas de `pedidos/templates/pedidos/` pasaron a diez carpetas de dominio con `git mv`, sin cambiar una línea de su contenido. Se actualizaron 34 llamadas de las vistas, 21 textos de pruebas, la lectura de plantilla de `test_mutaciones_post.py` y el script del PDF. Hay 6 pruebas nuevas (G12 a G14) y G10 corregida. Sin migraciones, sin cambios en `static/`, `templates/`, `settings.py`, rutas ni modelos. Sin commit, etiqueta ni despliegue.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `pedidos/templates/pedidos/**` (29) | `git mv` a `base_de_datos/` (3), `clientes/` (3), `cotizaciones/` (5), `estadisticas/` (2), `pagos/` (4), `panel/` (1), `pdf/` (1), `pedidos/` (5), `productos/` (4) y `trabajo_semanal/` (1) |
| `pedidos/views/` (9 módulos) | Solo las cadenas con el nombre de la plantilla |
| `pedidos/tests/test_plantillas_y_estaticos.py` | G12 (tres pruebas), G13 (dos), G14 (una) y G10 con `rglob` y mínimo de cinco listados |
| `pedidos/tests/test_mutaciones_post.py` | Lee la plantilla por nombre con el cargador de Django, sin fijar una carpeta |
| `pedidos/tests/` (otros 7) | Nombres nuevos |
| `scripts/diagnostico/tiempo_pdf_cotizacion.py` | Nombre nuevo en el docstring y en el código |
| `docs/operacion/despliegue.md` | Sección 3.27 nueva |
| `_planificacion/` | Evidencia 08-04, esta bitácora, registro y estado de la iteración |

Frente a `v8.2-parciales-plantilla`, sin `_planificacion/` ni `docs/`: 48 archivos, +194 −65 [consola].

## Verificación

### Antes y después

| Qué | Antes | Después |
| :-- | :---- | :------ |
| `python manage.py test pedidos` | 1.224 pruebas, `OK`, 2 omitidas (1.117 s) | **1.230 pruebas, `OK`, 2 omitidas** (1.218 s) |
| `check` | sin problemas | sin problemas |
| `check --deploy` (solo `DEBUG=False`) | `W004`, `W008`, `W009`, `W012` y `W016` (configuración local) | los mismos cinco |
| `makemigrations --check --dry-run` | `No changes detected` | `No changes detected` |
| `collectstatic --noinput --dry-run` | 133 archivos | 133, los mismos tres propios |

- **`check --deploy` con `SEGURIDAD_PRODUCCION=True` y clave generada (la variante que solo debe dar `W005` y `W021`): no verificada.** El hook `bloquear_lectura_env.py` bloqueó el comando que armaba la clave y no lo intenté de otra forma.
- Diffs contra `v8.2-parciales-plantilla` de `static/`, `pedidos/static`, `templates/`, `pedidos/migrations`, `pedidos/models`, `PedidosApp/`, `pedidos/urls.py` y `requirements.txt`: **vacíos** [consola].
- `git diff --cached -M --summary`: **29 `rename (100%)`**; en `pedidos/templates`, 0 inserciones y 0 eliminaciones. No queda ninguna plantilla suelta y hay exactamente diez carpetas con archivos [consola].
- El `git grep "pedidos/[a-z_]*\.html"` del paso 17 **no sale vacío** con D3 = A: coincide dentro de `pedidos/pedidos/x.html` (y con las rutas viejas que G4 lista a propósito). Con el patrón anclado a la comilla (`['"`]pedidos/[a-z_]+\.html`) no hay coincidencias [consola].

### Pruebas primero (rojos)

- G12: 31 fallos (sus 3 pruebas, con 29 subpruebas), porque había 29 plantillas sueltas y ninguna carpeta. G13, G14 y G10 corregida, en verde con la estructura vieja.
- Pruebas actualizadas al nombre nuevo: 178 ejecutadas, 44 fallos y 2 errores en 23 métodos, todos porque el nombre nuevo aún no existía.
- Después de mover cada dominio, las pruebas de su módulo, G13 y G14: sin fallos inesperados.

### Mutaciones (cada una en rojo y deshecha; al final, 27 pruebas del archivo en `OK`)

| Mutación | Guardia que falló |
| :------- | :---------------- |
| M1 · nombre mal escrito en una vista | G13 (`TemplateDoesNotExist`) y G14 |
| M2 · copia suelta de `dashboard.html` | G12 (dos pruebas) y G14 |
| M3 · plantilla que nadie pide | G14 |
| M4 · plantilla de otra carpeta | G13 y G14 |
| M5 · G10 con `glob` | G10 («solo se revisaron 0 listados») |
| M6 · nombre en una variable | G13 («no literal») y G14 |

M2 y M3 usaron un archivo temporal que creé y borré; las demás se deshicieron con la herramienta de edición.

### HTML del servidor, las 29 pantallas

Con el cliente de pruebas de Django, datos inventados, reloj fijo y la mantención del panel desactivada: estado 200 en las 29, 29 plantillas distintas y **las mismas consultas** en las 29. **28 huellas idénticas.** La del detalle de un pago difiere en **una línea**, `AM` por `PM`: `Pago.fecha` usa `default=timezone.now`, que queda fijado al definir el modelo y no obedece el reloj fijo del script, y el normalizador ocultaba la hora pero no el sufijo. La línea base corrió antes del mediodía y la segunda corrida después [derivado]. No depende de la carpeta.

### Revisión de pantallas (Playwright MCP, 8001, `manzagrafica_e2e`)

Listado de pedidos, «Nuevo pedido», detalle de un pedido, listado de clientes, de productos, de pagos y de cotizaciones (vacío), estadísticas de pedidos y Trabajo Semanal; 360 × 800 y 1280 × 800, en claro y oscuro: **36 revisiones antes y 36 después, iguales** en mayor `scrollHeight`, número de elementos, hojas, clase `dark`, enlace activo, acordeón abierto y huella del DOM. Cada una con 17 peticiones (16 con 200 y la 302 de Tailwind), sin fallos. Consola: 0 errores y el aviso conocido de Tailwind. Las peticiones se compararon **por cantidad y código, no URL por URL**. Servidor apagado (`000`) y navegador cerrado.

## Bloqueos de hooks y reglas

- `bloquear_lectura_env.py`: el comando que generaba la `SECRET_KEY`.
- `revisar_evaluate_playwright.py`: un `browser_evaluate` que usaba `location`; la quité.
- `limitar_playwright_a_local.py`: un `evaluate` con una expresión regular con forma de dirección externa; la quité (no accedía a nada externo).
- Regla del modo automático sobre comandos que nombran `playwright`: se negó el script que comparaba las listas de `.playwright-mcp/`. No lo ejecuté de otra forma; conté las líneas con la herramienta de búsqueda, que solo lee.

## Migraciones

Ninguna.

## Criterios de aceptación

- [x] Aprobación, consulta previa y D1 a D6.
- [x] Diez carpetas, ninguna plantilla suelta, `templates/` sin cambios.
- [x] Cero líneas de contenido (29 renombrados al 100 %).
- [x] Vistas, pruebas y script con el nombre nuevo (ver la nota sobre `git grep`).
- [x] G12 en rojo antes y verde después; G13, G14 y G10 en verde, con M1 a M6 en rojo; suite `OK`.
- [ ] `check`, `makemigrations` y `collectstatic` conformes; **`check --deploy` solo con `W005` y `W021` queda para el desarrollador**.
- [x] Huellas del HTML: 28 idénticas y 1 explicada (hora real); mismas consultas.
- [x] Pantallas de D5 iguales.
- [x] `despliegue.md` 3.27; textos para `AGENTS.md` y `README.md` entregados sin editarlos.
- [x] Evidencia, bitácora y registro; estado `En revisión`.
- [ ] Día 0 (del desarrollador): P1 a P5.

## Decisiones tomadas

Ninguna nueva; no hay RDA.

## Pendientes y riesgos

- **Del desarrollador:** correr `check --deploy` con la variante de producción; editar `AGENTS.md` (línea 47; la 178 es opcional) y `README.md` (línea 57) con los textos de la iteración; commit, etiqueta `v8.3-plantillas-carpetas`, despliegue (`despliegue.md`, 3.27) y [evidencia 08-04](../../10_epicas/epica-08-frontend/evidencia-08-frontend/evidencia-08-04.md).
- **El commit debe llevar juntos los renombrados y las vistas:** `git mv` ya dejó los 29 renombrados preparados y las ediciones están sin preparar; un commit sin las vistas deja la aplicación rota.
- **Checkout y Reload seguidos** en el servidor (riesgo 2 de la iteración).
- **No verificado:** producción. En el navegador no se abrieron el panel, las tres pantallas de base de datos, el PDF ni las de una cotización (las cubren la comparación del HTML y las pruebas).
- Quedan en `.playwright-mcp/` los archivos auxiliares de la revisión, y en local la carpeta vacía `errors/`, anterior a esta iteración.

## Commit sugerido

`Épica 8 - Iteración 08-04: mueve las 29 plantillas de pantalla a carpetas por dominio con git mv (sin cambiar su contenido) y actualiza vistas, pruebas y guardias` (162 caracteres).
