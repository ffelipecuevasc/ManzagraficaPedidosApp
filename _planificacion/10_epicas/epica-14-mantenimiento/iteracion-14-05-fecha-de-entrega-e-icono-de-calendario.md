# Iteración 14-05 · Fecha de entrega e ícono de calendario

- **Épica:** 14 · Mantenimiento
- **Estado:** **Terminada (2026-11-28) · verificada en producción.** `v14.4-fecha-entrega` (`5e174a7`), un solo Reload a las 22:00:26 (hora de Chile), sin retroceso; los nueve criterios de aceptación tienen evidencia; los criterios 5, 7 y 8 llevan una salvedad o un punto sin evidencia, dichos en «Resultado del cierre» ([bitacora-14-05-cierre](../../99_bitacora/epica-14-mantenimiento/bitacora-14-05-cierre.md)). ~~**En revisión (2026-11-28): implementada en local, pendiente de revisión en la réplica y de despliegue.**~~ Detalle y salidas de la implementación en [bitacora-14-05-implementacion](../../99_bitacora/epica-14-mantenimiento/bitacora-14-05-implementacion.md). ~~**Pendiente (redactada el 2026-11-28; análisis hecho).** Sin código, sin migración y sin pruebas escritas todavía. No empieza sin indicación del desarrollador.~~ Decisiones D1 a D7 resueltas por el desarrollador el 2026-11-28 (sección «Decisiones resueltas»). Evidencia de producción: [evidencia-14-05](evidencia-14-mantenimiento/evidencia-14-05.md).
- **Origen:** dos fallas que comparten el campo «Fecha de Entrega» y se vieron en la revisión manual de la 04-09 (2026-11-27, dicho por el desarrollador):
  - **AUD-05-026** (Media): al editar un pedido el campo aparece vacío y, si se guarda sin volver a elegir la fecha, `fecha_entrega` queda en `None` sin aviso. **Comprobado el 2026-11-27** con una prueba efímera y el navegador emulado ([bitacora-14-04-analisis](../../99_bitacora/epica-14-mantenimiento/bitacora-14-04-analisis.md), sección 1).
  - **AUD-05-025** (Baja): en modo oscuro, el ícono del calendario de los campos de fecha sale oscuro sobre fondo `#262626` y casi no se ve.
- **Tipo:** corrección de fallas Media y Baja del mismo tema (RDA-022). **No** es una mejora puntual (RDA-024).
- **Numeración:** 14-05. El 14-03 sigue sin reasignarse.
- **Depende de:** la 14-04, Terminada (`v14.3-rut-y-folio`, `d8be534`). Va **antes** de la Épica 05 (decisión del desarrollador, 2026-11-28, dicha).
- **RDA relacionadas:** RDA-007 (un despliegue, un propósito), RDA-021 (sin esperas: día 0 y retroceso), RDA-022 (gravedad y destino) y RDA-025 (revisión de pantallas con Playwright MCP).
- **Hallazgos que cierra:** AUD-05-026 y AUD-05-025. Pasan a «Resuelto» solo después del día 0 en producción.
- **Cambio de esquema:** **ninguno.** Sin `models.py` ni migraciones. No hay `sqlmigrate` que copiar.
- **Respaldo previo al despliegue:** **de rutina, descargado y verificado con el script vigente (20 tablas)** (D5). No hay respaldo posterior: no cambia el esquema ni se migran datos.
- **Etiqueta y retroceso:** etiqueta **`v14.4-fecha-entrega`** (D6; formato de `despliegue.md`, sección 1: fase 14, correlativo siguiente a `v14.3-rut-y-folio`). Destino de retroceso: **`v14.3-rut-y-folio`**.
- **Archivos que tocará la ejecución:** `pedidos/forms.py` (widgets de `fecha_entrega` y `fecha_emision`); `pedidos/static/pedidos/css/index.css` (una regla); `pedidos/tests/test_fechas.py` (nuevo) y `pedidos/tests/ayudas.py`; `docs/operacion/despliegue.md` (sección 3.18 nueva) y `docs/operacion/pruebas.md` (la fila de `test_fechas.py` en la tabla de archivos); `_planificacion/` (bitácora, evidencia, registro y estado de AUD-05-025 y AUD-05-026 en `auditoria-tecnica.md`). **Sin** `models.py`, migraciones, `views.py`, plantillas, `index.js`, `settings.py`, `requirements.txt` ni `pnpm` [inferido de los pasos; se confirma con `git diff --stat`].

## Objetivo

Que el campo «Fecha de Entrega» se **vea** y se **conserve**: que al editar un pedido aparezca con su fecha, que guardar sin tocarla no la borre, y que el ícono del calendario se distinga en modo oscuro.

## Cómo se lee este documento

- **[código]:** leído en el repositorio el 2026-11-28 sobre `main` (`v14.3-rut-y-folio`, `d8be534`), con archivo y línea.
- **[doc]:** lo dice un documento del proyecto.
- **[consola]:** salida informada por el desarrollador, sin que el agente la vea.
- **[dicho]:** lo informó el desarrollador, sin salida. No comprobado por el agente.
- **[inferido]:** conclusión del agente que no se comprobó; se dice cómo se confirma.

## Qué hay hoy (verificado)

Detalle y razonamiento en [bitacora-14-05-analisis](../../99_bitacora/epica-14-mantenimiento/bitacora-14-05-analisis.md).

| Campo | Dónde | Estado hoy [código] |
| :---- | :---- | :------------------ |
| `PedidoForm.fecha_entrega` | `forms.py:97`: `DateInput(attrs={'type': 'date', 'class': 'form-control'})` **sin `format`**; la plantilla lo pinta con `{% render_field form.fecha_entrega class="form-control" %}` (`pedido_form.html:373`) | **Defecto real.** Al editar (`PedidoForm(instance=pedido)`, `views.py:360`) pinta `dd/mm/aaaa` (primer formato de entrada de `es-cl`, tomado del módulo `es`); el navegador descarta el valor y envía `''`; el campo es opcional y se guarda `None` |
| `CotizacionForm.fecha_emision` | `forms.py:69`: `DateInput(attrs={'type': 'date'})` sin `format` | **Defecto latente.** La plantilla lo esquiva: escribe un `<input type="text" readonly>` a mano con `\|date:'Y-m-d'` (`cotizacion_form.html:333-339`). No pierde nada hoy |
| `ReabrirPedidoForm.fecha_entrega` | `forms.py:200-203`: `format='%Y-%m-%d'` | Correcto; además abre vacío (14-02, D4) |
| `ConversionCotizacionForm.fecha_entrega` | `forms.py:153`; la plantilla escribe `<input type="date">` a mano con ISO (`cotizacion_convertir.html:50-53`) | Correcto |

- **Cuándo se pinta mal:** solo cuando el valor viene de un objeto (`date`): el GET de la edición de un pedido. Un formulario enlazado (un POST con error) repinta la cadena que envió el navegador, que ya es ISO, y conserva la fecha.
- **El servidor ya acepta ISO al leer:** `get_format` agrega los formatos ISO a la lista de entrada del idioma. Por eso la corrección es solo de **salida**.
- **Detalle, listado, tablero, estadísticas y PDF** usan `\|date:"…"` con formato explícito: el formato del widget no los alcanza.
- **Modo oscuro:** `<html class="dark">` (`base.html:3`); `initThemeToggle` (`index.js:43-70`) agrega o quita la clase según `localStorage['color-theme']` o `prefers-color-scheme`; Tailwind por CDN con `darkMode: "class"` hasta la 08-05; `index.css:61-75` ya define `.dark form input[type="date"]` con fondo `#262626`, borde y texto blanco con `!important`. **Ningún archivo declara `color-scheme`**: el ícono del calendario (`::-webkit-calendar-picker-indicator`) sale oscuro [inferido: no lo alcanza la propiedad `color`; se comprueba en la revisión].
- **Pantallas con ícono de calendario (tres):** `pedido_form.html` (por el widget), `pedido_duplicar.html` (reabrir) y `cotizacion_convertir.html`, las dos últimas con el `<input type="date">` escrito a mano. `cotizacion_form.html` no tiene ícono (texto de solo lectura). Las tres están dentro de un `<form>`.
- **Estáticos:** `STATIC_ROOT = BASE_DIR / "staticfiles"`, almacenamiento por defecto, sin nombre con huella: un cambio en `index.css` exige `collectstatic` y `Ctrl+F5` [código].
- **Las pruebas actuales nunca editan un pedido con fecha:** `EditarPedidoTests.datos()` (`test_pedidos.py:250`) no envía `fecha_entrega`. Por eso la suite no vio el defecto [código].
- **Un pedido sin fecha no aparece en el tablero semanal** (`views.py:789-791`: `__lt`, `__range` y `__gt` excluyen el nulo) **ni en los conteos «críticos» y «urgentes»** del panel (`views.py:110-113`) [código].

### Lo medido en producción (2026-11-28, consultas de solo lectura) [consola]

| Dato | Valor |
| :--- | :---- |
| Pedidos sin fecha de entrega | **22**: 4 `EN_PROCESO` y 18 `TERMINADO` |
| De ellos, con una edición registrada (`pedido_modificado`) | **1** |
| Pedidos activos (no `TERMINADO`) sin fecha | **4** (los mismos 4 `EN_PROCESO`: hoy no salen en el tablero semanal) |
| Ediciones de pedido en el registro de eventos | **13**, la primera el 2026-10-31 18:09 UTC |

**Cómo se lee.** Son una **cota**, **no una prueba de pérdida**:

- El campo es opcional, así que un pedido pudo nacer sin fecha.
- El registro de eventos guarda solo identificadores; no dice qué campo cambió ni su valor.
- Las ediciones anteriores a la primera registrada (2026-10-31) no dejan rastro.
- El mínimo posible de fechas perdidas es 0 y el máximo, 22. **1** de los 22 tiene una edición registrada.

La cifra del 2026-11-27 (22 sin fecha y 1 con edición registrada) coincide con la de hoy [consola].

## Alcance

### A. Formato de la fecha al editar (AUD-05-026)

1. `PedidoForm.fecha_entrega` y `CotizacionForm.fecha_emision` pintan su valor como `aaaa-mm-dd` (`format='%Y-%m-%d'` en el widget). La ejecución decide si lo hace con un widget compartido de `forms.py` (que `ReabrirPedidoForm` puede reutilizar) o con el `format` repetido en cada widget; lo justifica en la bitácora.
2. **No cambia** la lectura del servidor, el campo del modelo, las plantillas, las vistas ni `index.js`.
3. **No cambia** que `fecha_entrega` sea opcional al crear y al editar, ni que vaciarla a propósito sea válido.

### B. Ícono del calendario en modo oscuro (AUD-05-025)

1. En `index.css`, dentro del bloque «MODO OSCURO (FORMULARIOS)», una regla `.dark input[type="date"] { color-scheme: dark; }` (D3). **Sin `form` delante**, para no depender de que el campo esté dentro de un formulario.
2. Es CSS estático servido desde `'self'`: sin estilos en línea, sin clases arbitrarias de Tailwind y sin CDN nuevos (`AGENTS.md` 8.17; no suma trabajo a la 08-08).
3. Despliegue con `collectstatic` y `Ctrl+F5` en cada equipo.
4. Plan B si `color-scheme` no basta en algún navegador: `filter: invert(1)` sobre `::-webkit-calendar-picker-indicator`. Solo se usa si la revisión lo muestra; se anota en la bitácora.

### C. Pruebas y documentación

1. Las 14 pruebas de la sección «Pruebas», escritas **antes** del arreglo (`AGENTS.md` 8.15).
2. `docs/operacion/despliegue.md`, sección 3.18 (despliegue de la 14-05) y la fila de `test_fechas.py` en `docs/operacion/pruebas.md`.
3. `evidencia-14-mantenimiento/evidencia-14-05.md` con los pasos de producción (el agente no accede a PythonAnywhere; `_planificacion/README.md`, 5.5).

## Fuera de alcance

- **Restituir fechas ya perdidas con un paso único.** No se escribe ningún dato de producción (D2). El desarrollador revisa aparte el pedido con edición registrada y avisa al dueño si hace falta.
- **Los 4 pedidos activos sin fecha:** no se tocan. Informativo: no se ven en el tablero semanal. Si el dueño debe completarlos es `PENDIENTE_CLIENTE`.
- La regla «desde mañana» al crear, editar o convertir, y volver obligatoria la fecha al crear o editar: Épica 10 (`FechaDesdeMananaValidator`, `forms.py:182-187`) y `PENDIENTE_CLIENTE`.
- **La fecha en UTC** (`fecha_hoy`, la fecha inicial de `CotizacionForm`, `fecha_sugerida`): AUD-02-003, 06-01 (D4).
- Usar `{{ form.fecha_emision }}` en `cotizacion_form.html` (hoy la plantilla escribe el campo a mano, de solo lectura).
- `color-scheme` en toda la página (`.dark` o `<html>`), que afectaría barras de desplazamiento y controles nativos de toda la aplicación.
- La orden que siembra la base `manzagrafica_e2e` (propuesta del registro, sección 4): no se implementa aquí.
- Tailwind compilado, retirar el CDN y los estilos en línea (Épica 08), y el admin de Django.

## Decisiones resueltas (desarrollador, 2026-11-28, dichas por él)

- **D1 · Una sola iteración** para AUD-05-026 (Media) y AUD-05-025 (Baja): mismo campo y mismo despliegue (RDA-022). Va antes de la Épica 05.
- **D2 · Fechas ya perdidas:** no se restituyen con un paso único. El desarrollador revisa aparte el pedido con edición registrada y avisa al dueño si hace falta. ~~A: correr 4.1 a 4.4 y, si 4.2 o 4.3 dan más de 0, comparar con el respaldo más antiguo (4.5)~~ **Reemplazada el 2026-11-28:** las consultas ya se corrieron (sección «Lo medido»); la comparación con respaldos no es parte de la iteración y ningún criterio depende de ella.
- **D3 · Ícono:** `color-scheme: dark` solo en el campo de fecha, en `index.css`, con `collectstatic` y `Ctrl+F5`.
- **D4 · La fecha en UTC no se toca** (AUD-02-003, 06-01; nota en la auditoría).
- **D5 · Respaldo previo de rutina**, verificado con el script vigente: 20 tablas.
- **D6 · Etiqueta `v14.4-fecha-entrega`** (opción recomendada, elegida el 2026-11-28).
- **D7 · Regla de retroceso (opción A, recomendada, elegida el 2026-11-28):** se retrocede a `v14.3-rut-y-folio` si **(a)** editar un pedido con fecha **la deja vacía al guardar**; **(b)** `/pedido/editar/<id>/` responde `5xx`; o **(c)** algún formulario queda **roto o ilegible en modo oscuro**. Un `5xx` en otra ruta se investiga y no obliga a retroceder por sí solo.

**Decide la ejecución, sin consultar:** widget compartido o `format` en cada widget (alcance A.1) y los nombres internos de las pruebas.

## Pruebas

Archivo nuevo `pedidos/tests/test_fechas.py`. Ayuda nueva en `pedidos/tests/ayudas.py`: `valor_que_envia_un_input_date(valor)`, que aplica la regla del estándar HTML para `<input type="date">`: un valor que no es `aaaa-mm-dd` se envía como cadena vacía. Hora y fechas fijas de partida: `2026-12-15`.

| # | Prueba (nombre propuesto) | Qué comprueba | Antes del arreglo |
| :- | :------------------------ | :------------ | :---------------- |
| 0 | `AyudaNavegadorTests.test_valor_que_envia_un_input_date` | La ayuda deja pasar `2026-12-15` y vacía `15/12/2026`, `2026-1-5` y `''` | pasa |
| 1 | `FechaDeEntregaAlEditarTests.test_editar_pinta_la_fecha_de_entrega_en_iso` | `GET /pedido/editar/<id>/` trae `value="2026-12-15"` | 🔴 **FALLA** (`15/12/2026`) |
| 2 | `FechaDeEntregaAlEditarTests.test_editar_y_guardar_sin_tocar_la_fecha_la_conserva` | **Emula el navegador:** toma el `value` pintado, le aplica la ayuda, envía el formulario completo y comprueba `fecha_entrega == 2026-12-15` | 🔴 **FALLA** (`None`) |
| 3 | `FechaDeEntregaAlEditarTests.test_dia_y_mes_de_un_digito_se_pintan_con_cero` | `2026-03-05` se pinta `2026-03-05`, no `5/3/2026` | 🔴 **FALLA** |
| 4 | `FechaDeEntregaAlEditarTests.test_editar_cambiando_la_fecha_la_guarda` | Control: cambiar la fecha a `2026-12-20` la guarda | pasa |
| 5 | `FechaDeEntregaAlEditarTests.test_vaciar_la_fecha_a_proposito_la_deja_vacia` | Control: enviar `''` a propósito sigue permitido | pasa |
| 6 | `FechaDeEntregaAlEditarTests.test_pedido_sin_fecha_pinta_campo_vacio_y_no_inventa_una` | Un pedido sin fecha pinta `value` vacío y, guardado sin tocar, sigue sin fecha | pasa |
| 7 | `FechaDeEntregaAlEditarTests.test_error_de_validacion_conserva_la_fecha_enviada` | Un POST con error repinta la fecha enviada (camino enlazado) | pasa |
| 8 | `FechaDeEmisionTests.test_formulario_de_cotizacion_pinta_la_fecha_en_iso` | `CotizacionForm(instance=…)['fecha_emision']` pinta `2026-12-15` aunque la plantilla no use el widget | 🔴 **FALLA** |
| 9 | `FechaDeEmisionTests.test_editar_cotizacion_conserva_la_fecha_de_emision` | Control por el camino real (plantilla a mano): la fecha se conserva | pasa |
| 10 | `GuardiaDeFormatoTests.test_todo_campo_type_date_pinta_iso` | **Guardia:** recorre `PedidoForm`, `CotizacionForm`, `ReabrirPedidoForm` y `ConversionCotizacionForm`; todo `DateField` con widget `type="date"` pinta ISO con una fecha de partida | 🔴 **FALLA** (por `PedidoForm` y `CotizacionForm`) |
| 11 | `ReabrirPedidoTests.test_reabrir_sigue_pintando_iso` | Control del formulario que ya estaba bien | pasa |
| 12 | `ModoOscuroFechaTests.test_css_declara_color_scheme_dark_en_el_campo_de_fecha` | `index.css` trae una regla con `.dark` e `input[type="date"]` con `color-scheme: dark` | 🔴 **FALLA** |
| 13 | `ModoOscuroFechaTests.test_campos_de_fecha_sin_estilos_en_linea` | Control para la 08-08: los `<input type="date">` de `pedido_form`, `pedido_duplicar` y `cotizacion_convertir` no traen `style=` | pasa |

**Deben fallar antes del arreglo (6 rojas): 1, 2, 3, 8, 10 y 12.** Las otras 8 (0, 4, 5, 6, 7, 9, 11 y 13) pasan antes y después y fijan lo que no debe cambiar.

- **Suite esperada:** 500 + 14 = **514** pruebas, `OK (expected failures=3)`. Las tres fallas esperadas siguen siendo R8 y R9 (AUD-02-003) y R15 (AUD-02-025); ninguna se toca [doc, `test_regresiones.py`]. La cuenta final se confirma al ejecutar.
- **La prueba 12 es débil:** lee texto del CSS. La comprobación real del ícono es la **visual** (sección «Revisión de pantallas»).
- **Consultas:** `GET /pedido/editar/<id>/` no debe cambiar de número de consultas; se mide antes y después con `CaptureQueriesContext` y se anota en la bitácora (no es una prueba permanente).

## Pasos de ejecución

1. **Línea base.** `git status` limpio sobre `main`; `python manage.py test pedidos` → 500, `OK (expected failures=3)` [doc, 14-04]. Anotar las consultas de `GET /pedido/editar/<id>/` con un pedido de prueba.
2. **Pruebas primero.** Escribir la ayuda y las 14 pruebas. Ejecutar `python manage.py test pedidos.tests.test_fechas`: deben fallar **exactamente** las 6 rojas y pasar las otras 8. Pegar la salida en la bitácora. Si falla otra, o pasa una roja, se detiene y se corrige la prueba antes de tocar el código.
3. **Reproducción previa en navegador real (recomendada).** Con el código aún sin cambiar, en el servidor de pruebas (sección «Revisión de pantallas»): abrir la edición de un pedido de prueba con fecha, ver el campo vacío y el aviso de consola `The specified value … does not conform to the required format, "yyyy-MM-dd"`, guardar sin tocar y ver la fecha perdida en el detalle; en modo oscuro, ver el ícono oscuro. Cierra con un navegador real lo que la 14-04 solo emuló (evidencia 14-04, A0.1). Solo en `manzagrafica_e2e`.
4. **El arreglo.** `forms.py` (widgets, alcance A.1) e `index.css` (alcance B.1). Nada más.
5. **Verde.** `test_fechas` completo en verde; `python manage.py test pedidos` → 514, `OK (expected failures=3)`; `python manage.py check`; `python manage.py makemigrations --check --dry-run` → `No changes detected`. Consultas de `GET /pedido/editar/<id>/` iguales a las del paso 1.
6. **Alcance de los archivos.** `git diff --stat` solo con `forms.py`, `index.css`, las pruebas y documentos. Sin `requirements.txt`, `pedidos/migrations/`, `models.py`, `settings.py`, plantillas ni `index.js`.
7. **Revisión de pantallas con Playwright MCP** (sección siguiente), después del arreglo.
8. **Documentos:** `despliegue.md` 3.18, `pruebas.md`, `evidencia-14-mantenimiento/evidencia-14-05.md` y bitácora de implementación (con la salida de las rojas, el paso 3 y la revisión). Estado `En revisión`.
9. Registro y `auditoria-tecnica.md` (AUD-05-025 y AUD-05-026 siguen abiertos hasta el día 0; corregir la cita de `models.py:45`, hoy `models.py:58`).
10. Resumen al desarrollador: archivos, que **requiere respaldo previo de rutina**, y commit sugerido `Épica 14 - Iteración 14-05: …` en una sola línea de hasta 200 caracteres.

## Revisión de pantallas con Playwright MCP (para la implementación)

Rige `AGENTS.md` (sección 5, «Revisión de pantallas con Playwright MCP», y sección 10, paso 5) y `docs/operacion/pruebas.md`, sección 11 (RDA-025). **No se usa en la redacción.** Si el servidor `playwright` no aparece conectado en `/mcp`, la revisión es manual del desarrollador contra la réplica.

**Reglas fijas**

- Solo `http://127.0.0.1:8001` y solo la base `manzagrafica_e2e`. Servidor de pruebas, en segundo plano y con el comando exacto: `DATABASE_URL= DB_NAME=manzagrafica_e2e python manage.py runserver 127.0.0.1:8001`. Entrada escribiendo `E2E_USUARIO` y `E2E_CLAVE` en el formulario; el agente no lee las credenciales.
- Anchos **360 × 800** (el de partida) y **1280 × 800**.
- Modo claro y modo oscuro con el botón **«Modo Oscuro»** de la interfaz. `browser_emulate_media` no sirve: la aplicación no sigue `prefers-color-scheme`. La sesión parte en claro (perfil en memoria); al terminar se vuelve a claro.
- Prohibidos: `browser_run_code_unsafe`, `browser_file_upload` y `browser_drop`. `browser_evaluate` solo con consulta del desarrollador.
- Al terminar: cerrar el navegador, detener el servidor y comprobar `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8001/accounts/login/` → `000`. Si responde 200, avisar.
- En la bitácora: pantallas, ancho, modo y resultado. **Sin capturas** y sin copiar contenido de `.playwright-mcp/`.

**Pantallas**

| Pantalla | Ruta | Qué mirar (claro y oscuro, 360 y 1280) |
| :------- | :--- | :------------------------------------- |
| Editar pedido | `/pedido/editar/<id>/` | La fecha aparece **llena**; guardar sin tocarla la conserva en el detalle; el ícono se distingue en oscuro; consola **sin** el aviso «does not conform to the required format» |
| Crear pedido | `/pedidos/nuevo/` | Sin cambios de comportamiento: el campo abre vacío; ícono visible en oscuro |
| Reabrir | `/pedido/duplicar/<id>/` | Abre vacío con mínimo «mañana»; ícono visible en oscuro |
| Convertir cotización | `/cotizaciones/convertir/<id>/` | Fecha sugerida (hoy + 7); ícono visible en oscuro |
| Editar cotización | `/cotizaciones/editar/<id>/` | Sin cambios: «Fecha Emisión» de solo lectura |

**Contraste del ícono:** debe quedar visible sobre `#262626` (componente de interfaz, contraste mínimo de 3:1, WCAG 2.2 1.4.11; `DESIGN.md`). Se anota a ojo, sin capturas. ~~**Foco visible:** el campo de fecha conserva su anillo amarillo al enfocarlo con teclado.~~ **Foco visible:** el campo de fecha se ve enfocado. **Corrección del 2026-11-28 (revisión de la ejecución):** el borde y el anillo son **azules**, no amarillos, y un campo de texto se ve igual: es general y anterior a la 14-05; `DESIGN.md` deja el estilo de foco como `PENDIENTE_DESARROLLADOR`. No se corrige aquí ([bitacora-14-05-implementacion](../../99_bitacora/epica-14-mantenimiento/bitacora-14-05-implementacion.md), paso 7). La advertencia de consola de `index.js:738` es un hallazgo ya registrado (2026-11-28) y no cuenta para esta iteración.

**Datos en la base `manzagrafica_e2e`.** La orden que siembra la base **sigue pendiente** (registro, sección 4; sin destino). Se necesita al menos: un cliente y un producto ficticios, **un pedido con fecha de entrega**, un pedido sin fecha, un pedido para reabrir y una cotización convertible. Propuesta, **sin implementarla** (decide el desarrollador):

| Opción | Cómo | Ventajas y límites |
| :----- | :--- | :----------------- |
| **A (recomendada, sin código)** | El desarrollador deja en `manzagrafica_e2e` un cliente y un producto ficticios (`pruebas.md`, 11.3 paso 4). El **agente crea por la interfaz**, con Playwright, un pedido «de prueba 14-05» con fecha (elegida con el selector de fecha) y otro sin fecha, y las cotizaciones que necesite. Si el formulario no se puede completar con las herramientas permitidas, el desarrollador crea esos pedidos a mano en 11.3 paso 4 | Ejercita además el camino de creación. Cero código. Datos inventados, nunca copiados de la réplica |
| B | **Orden de gestión de siembra** (propuesta del registro, sección 4): se niega si `DB_NAME` no es `manzagrafica_e2e`, crea datos ficticios idempotentes (con y sin fecha) a partir de las factorías de `pedidos/tests/` | Revisión repetible. Es trabajo nuevo con pruebas y destino propio (Épica 14 u 08-01): **no entra en la 14-05** |
| C | El desarrollador crea el pedido con `manage.py shell` contra `manzagrafica_e2e` | Rápido, pero no ejercita el formulario, y el agente no ejecuta `mysql` ni `dbshell` sin consulta previa (`AGENTS.md`, sección 6) |

Si la base no tiene el pedido con fecha al empezar, el agente lo crea por la opción A o se detiene a preguntar. **No escribe datos por otra vía.**

**Lo que revisa el desarrollador, no el agente:** la réplica (puerto 8000, datos reales) y producción. En la réplica: abrir un pedido real con fecha y ver que aparece llena, y abrir (sin guardar) uno de los pedidos sin fecha. Playwright **nunca** va a la réplica ni a PythonAnywhere (RDA-025).

## Despliegue (lo hace el desarrollador)

Sin migraciones, sin `pip`, **con `collectstatic`**. Sin ventana entre `migrate` y el Reload: no hay `migrate`, así que no hace falta pedir al dueño que no cree clientes ni cotizaciones. Detalle en `despliegue.md`, sección 3.18 (la escribe la ejecución).

1. **Respaldo de producción ANTES del checkout**, con `v14.3-rut-y-folio` activo: `VÁLIDO` con **20 de 20** (script vigente), `RESULTADO: CUMPLE D2` y código `0`. Anotar nombre, tamaño, SHA-256 y la hora de la rotación en `error.log` (UTC), anterior al checkout (D5).
2. **Etiqueta** anotada `v14.4-fecha-entrega` y `git push` de la etiqueta. Antes, en el PC: `git diff --stat v14.3-rut-y-folio HEAD` solo con `forms.py`, `index.css`, `pedidos/tests/` y documentos; **no** `requirements.txt`, `pedidos/migrations/`, `models.py`, `settings.py`, plantillas ni `index.js`.
3. **Checkout** (3.2): `git fetch origin --tags` y `git checkout v14.4-fecha-entrega`; nunca `git pull`. `git describe` → `v14.4-fecha-entrega`.
4. `python manage.py collectstatic --noinput` → se espera `1 static file copied` [inferido].
5. **Revisión antes del Reload:** `python manage.py migrate --plan` → `No planned migration operations.`; `python manage.py check --deploy` → solo W005 y W021. Si sale otra cosa, no recargues: `git checkout v14.3-rut-y-folio`.
6. **UN solo Reload**, con `DESDE_CL` calculado y validado en la misma consola (3.14 B, paso 6) y **una** línea `Starting uWSGI` (3.6). Anotar su hora. Después, `Ctrl+F5` en cada equipo.
7. **Día 0 (RDA-021)**, en ventana privada:
   1. Con un **cliente de prueba** creado antes (RUT sintético `11.111.111-1`; lección 1 de la 14-04, [bitacora-14-04-cierre](../../99_bitacora/epica-14-mantenimiento/bitacora-14-04-cierre.md)), crear un **pedido de prueba con fecha**.
   2. Abrir su edición: la fecha aparece **llena**. Guardar **sin tocarla**: el detalle muestra la misma fecha.
   3. Abrir **sin guardar** la edición de un pedido real con fecha: aparece llena (solo lectura; nada se anota del pedido).
   4. Modo oscuro (botón «Modo Oscuro»): el ícono del calendario se distingue en nuevo pedido, edición y reabrir. La pantalla de conversión de cotización se abre **sin enviar**.
   5. Reabrir el pedido de prueba (crea otro) y **borrar los dos pedidos de prueba** (con el aviso de confirmación) y **después** el cliente de prueba (`PROTECT` impide el orden inverso).
   6. **No se crea ninguna cotización de prueba**: consumiría un folio que no se reutiliza (14-04, aviso 2).
   7. Consola del navegador (`F12`) sin el aviso `does not conform to the required format`.
   8. Registros desde el último `Starting uWSGI`, contados **después** de usar las pantallas (3.12 B, paso 6.3): `coincidencias desde el arranque: 0`; anotar la hora del conteo (Chile).

## Plan de retroceso

- **Destino:** `v14.3-rut-y-folio`. **Regla (D7):** se retrocede si editar un pedido con fecha la deja vacía al guardar, si `/pedido/editar/<id>/` responde `5xx`, o si algún formulario queda roto o ilegible en modo oscuro.
- **Pasos:** `retroceso.md`, **caso 1** (sin migraciones): `git checkout v14.3-rut-y-folio`, **`python manage.py collectstatic --noinput`** (cambió un estático: paso 3 del caso 1), `python manage.py check` y un Reload; después, las tres pantallas y el registro de errores. `Ctrl+F5` en cada equipo.
- **No hay datos que deshacer ni respaldo que restaurar.** Las fechas guardadas con el arreglo son datos válidos y se conservan. Al retroceder, el defecto de AUD-05-026 vuelve (el campo vuelve a pintarse vacío al editar), pero no se corrompe nada.
- El respaldo previo (D5) es solo seguridad; no forma parte del retroceso.

## Cambio de esquema y clasificación

**Ninguno.** Ni una columna, ni un índice, ni una opción de campo cambian: solo el formato con que un widget escribe un valor y una regla de CSS. `python manage.py makemigrations --check --dry-run` debe responder `No changes detected`; si genera una migración, se detiene y se pregunta (`AGENTS.md`, sección 11). No hay `sqlmigrate` que clasificar ni que copiar a la bitácora.

## Criterios de aceptación

1. Las 6 pruebas rojas (1, 2, 3, 8, 10 y 12) fallan antes del arreglo y pasan después; las otras 8 pasan antes y después. **Fuente:** salida de la ejecución en la bitácora.
2. Suite completa: 514 o más, `OK (expected failures=3)`; `check` sin problemas; `makemigrations --check --dry-run` → `No changes detected`; `check --deploy` solo con W005 y W021.
3. Editar un pedido con fecha la pinta `aaaa-mm-dd` y guardar sin tocarla la conserva, en un **navegador real** (revisión con Playwright, paso 3 antes y paso 7 después) y en producción (día 0, 7.2).
4. Todo campo `type="date"` de los formularios pinta ISO (prueba guardia 10); la lectura del servidor no cambia.
5. El ícono del calendario se distingue en modo oscuro en editar y crear pedido, reabrir y convertir cotización, a 360 y a 1280 px, en la revisión con Playwright (`manzagrafica_e2e`) y en producción (día 0, 7.4). Sin estilos en línea ni CDN nuevos (prueba 13).
6. Sin migración y sin cambios en `requirements.txt`, `models.py`, `settings.py`, plantillas ni `index.js` (`git diff --stat`). `GET /pedido/editar/<id>/` con las mismas consultas que antes.
7. Detalle, listado, tablero, estadísticas y PDF no cambian (suite en verde, sin cambios en los fallos esperados; vista de pantallas).
8. Despliegue con respaldo previo `VÁLIDO` 20 de 20, `collectstatic`, un solo Reload y 0 coincidencias de error desde el arranque, contadas después del uso. Los pedidos de prueba y el cliente de prueba quedan borrados.
9. AUD-05-025 y AUD-05-026 pasan a «Resuelto» en la auditoría solo después del día 0.

**No son criterios:** restituir fechas perdidas (D2), los 4 pedidos activos sin fecha ni la hora del día en UTC (D4).

## Resultado del cierre (2026-11-28)

Secciones y filas de [evidencia-14-05](evidencia-14-mantenimiento/evidencia-14-05.md) salvo que se indique otra fuente. Rótulos: [prueba] salida de las pruebas en la base `test_…`; [navegador] Playwright MCP contra `manzagrafica_e2e`; [consola] salida informada por el desarrollador; [dicho] dicho por el desarrollador, sin salida; [doc] documento; [inferido] conclusión del agente.

| # | Criterio | ¿Se cumple? | Evidencia |
| :- | :------- | :---------- | :-------- |
| 1 | Las 6 rojas fallan antes del arreglo y pasan después; las otras 8 pasan antes y después | Sí | A1.2: `FAILED (failures=7)`, exactamente la 1, 2, 3, 8, 10 y 12 (la 10 con dos subcasos), y las otras 8 `ok`; A1.3: `OK` [prueba, agente] (bitácora de implementación, pasos 2 y 5) |
| 2 | Suite completa 514 o más, `OK (expected failures=3)`; `check`; `makemigrations --check`; `check --deploy` solo con W005 y W021 | Sí | A1.4: 514, `OK (expected failures=3)` [prueba, agente] y [consola, desarrollador, 2026-11-28]; A1.5: `check` sin problemas [prueba, agente] y `makemigrations --check` sin cambios [consola, desarrollador]; B4.2: `check --deploy` solo W005 y W021 [consola] |
| 3 | Editar un pedido con fecha la pinta `aaaa-mm-dd` y guardar sin tocarla la conserva, en navegador real y en producción | Sí | Navegador real: fecha vacía, aviso y fecha perdida **antes**; fecha llena y conservada **después** [navegador] (bitácora, pasos 3 y 7). Réplica: A2.1 [dicho]. Producción: C.3 (fecha llena, sin aviso) y C.4 (guardar sin tocar conserva la fecha) [dicho], y C.9 (sin aviso en consola) [dicho]. El aviso de consola en la réplica no se informó |
| 4 | Todo campo `type="date"` pinta ISO; la lectura del servidor no cambia | Sí | A1.3: prueba guardia 10 en verde [prueba]; suite sin cambios en los fallos esperados (A1.4) |
| 5 | El ícono se distingue en modo oscuro en editar y crear pedido, reabrir y convertir cotización, a 360 y a 1280 px, con Playwright y en producción; sin estilos en línea | **Sí, con salvedades dichas** | 1280 px: editar, crear, reabrir y convertir [navegador] (bitácora, paso 7). Producción: C.6 (nuevo pedido, edición y reabrir) y C.7 (conversión, sin enviar) [dicho]. Réplica: A2.3, ícono visible en oscuro **también a 360 px**, visto por el desarrollador [dicho]. Sin estilos en línea: prueba 13 [prueba]. **Salvedades:** con Playwright a 360 px el ícono **no es evaluable** (el menú lateral deja el campo en unos 35 px; A2.3 y «Hallazgos nuevos»); a 360 px **no hay evidencia de producción**. Ambas cosas constan; no se afirma la causa de que el desarrollador lo viera bien a 360 px |
| 6 | Sin migración y sin cambios en `requirements.txt`, `models.py`, `settings.py`, plantillas ni `index.js`; `GET /pedido/editar/<id>/` con las mismas consultas | Sí | B1.3: 33 archivos (+2750 −117) sin esos archivos [consola], **con el equipamiento de Playwright MCP, que la fila no preveía** (desviación 1); A1.6: 9 consultas antes y 9 después [prueba]; B4.1: `migrate --plan` sin operaciones [consola] |
| 7 | Detalle, listado, tablero, estadísticas y PDF no cambian | **Sí, con salvedad** | Suite en verde sin cambios en los fallos esperados (A1.4) [prueba y consola]; el detalle muestra la fecha tras guardar sin tocar (C.4) [dicho]. **Salvedad:** listado, tablero, estadísticas y PDF no se miraron en producción; que no cambian es [inferido] (usan `\|date:"…"` con formato propio) |
| 8 | Despliegue con respaldo previo `VÁLIDO` 20 de 20, `collectstatic`, un solo Reload y 0 errores desde el arranque contados después del uso; pedidos y cliente de prueba borrados | **Sí, con un punto sin evidencia** | A3: `respaldo_28-11-2026_21-51-05.sql`, `VÁLIDO` 20 de 20, `CUMPLE D2`, código 0, anterior al checkout; B3.4: `1 static file copied, 132 unmodified`; B5.2: un solo `Starting uWSGI` a las 22:00:26; C.10 y C.11: 0 coincidencias a las 22:09:38; C.8: pedidos y cliente de prueba borrados en orden [consola y dicho]. **Abierto, dicho:** que el conteo fuera **después del último uso** de las pantallas: la hora de ese uso no se informó |
| 9 | AUD-05-025 y AUD-05-026 pasan a «Resuelto» solo después del día 0 | Sí | Día 0 correcto: C.3, C.4, C.6 y C.7 [dicho]; sin retroceso (parte D) [consola]. Auditoría actualizada el 2026-11-28 sin cambiar la gravedad (AUD-05-026 Media, AUD-05-025 Baja) |

**Resumen de resultados:** `FechaInput` en `forms.py` (`PedidoForm`, `CotizacionForm` y `ReabrirPedidoForm`) y `.dark input[type="date"] { color-scheme: dark; }` en `index.css`; 14 pruebas (6 rojas antes del arreglo); 514, `OK (expected failures=3)`; sin migración; `v14.4-fecha-entrega` desplegada el 2026-11-28 con respaldo previo `VÁLIDO` 20 de 20, `collectstatic` y un solo Reload; día 0 correcto [dicho]; 0 errores a las 22:09:38 [consola]. **No restituye fechas ya perdidas** (D2): 22 pedidos sin fecha, 1 con edición registrada, 4 activos sin fecha (cota, no prueba de pérdida). Desviaciones, hallazgos y pendientes: [bitacora-14-05-cierre](../../99_bitacora/epica-14-mantenimiento/bitacora-14-05-cierre.md).

## Evidencia que pedirá al desarrollador

Se crea `evidencia-14-mantenimiento/evidencia-14-05.md` al implementar, con la plantilla de `_planificacion/README.md`, sección 6.3: por qué el agente no puede obtenerla (no accede a PythonAnywhere, a la réplica ni a respaldos) y estas partes. **Sin datos de clientes: solo conteos, horas, códigos y tipos de error; RUT solo sintéticos.**

| Parte | Qué se pide |
| :---- | :---------- |
| **A · Tu PC** | `python manage.py test pedidos` (514 o más, `OK (expected failures=3)`); revisión de la **réplica** (puerto 8000): un pedido real con fecha aparece lleno al editar, sin guardar, y el ícono se distingue en oscuro; respaldo previo de producción: nombre, tamaño, SHA-256, `verificar_respaldo.py` (20 de 20), `revisar_volcado_d2.py` (`CUMPLE D2`), código `0`, hora (UTC) |
| **B · Servidor** | `git diff --stat v14.3-rut-y-folio HEAD`; etiqueta y `git push`; `git describe` antes y después del checkout; `collectstatic` (líneas copiadas); `migrate --plan`; `check --deploy`; `DESDE_CL`; hora del único `Starting uWSGI` |
| **C · Día 0** | Los pasos 7.1 a 7.8 del despliegue, uno por uno, con el resultado; conteo de errores y su hora |
| **D · Retroceso** | Solo si se cumple la regla D7: caso aplicado, hora, `git describe` posterior y resultado |
| **E · Para `despliegue.md`, sección 5** | Fecha y hora del Reload, etiqueta, commit, iteración, respaldo previo, resultado y destino de retroceso del despliegue siguiente (`v14.4-fecha-entrega`) |
| **Aparte (D2)** | Si el desarrollador **revisó** el pedido con edición registrada y si **avisó** al dueño: sí o no. Sin nombres ni montos |

## Riesgos

- **No devuelve fechas ya perdidas.** Solo evita las pérdidas nuevas. Entre 0 y 22 pedidos sin fecha (cota, sin prueba de pérdida) y 4 activos que no salen en el tablero semanal; quién los completa es del dueño (`PENDIENTE_CLIENTE`) y queda fuera de la iteración (D2).
- **El efecto de `color-scheme` sobre el ícono es [inferido]** y depende del navegador. Se comprueba en Edge/Chromium con Playwright y en el navegador del desarrollador. En otros motores, plan B (alcance B.4).
- **`index.css` en caché:** sin `Ctrl+F5`, un equipo puede seguir con el CSS anterior (ícono oscuro) aunque el servidor ya sirva el nuevo. Es solo visual.
- **Quien se acostumbró a «volver a elegir la fecha»** no verá diferencia al guardar; quien dejaba el campo vacío a propósito sigue pudiendo hacerlo (prueba 5).
- **Prueba débil (12):** lee texto del CSS; no prueba que el ícono se vea. La cubren la revisión visual y el día 0.
- **Datos de la base `manzagrafica_e2e`:** sin la orden de siembra, la revisión depende de que existan o se creen por la interfaz; si no se puede, la revisión de pantallas queda al desarrollador.
- **Día 0 con datos reales:** los pedidos y el cliente de prueba se borran; no se crea cotización de prueba (folio). La edición de un pedido real solo se abre, no se guarda.
- **Un despliegue, un propósito (RDA-007):** el propósito es «el campo de fecha de entrega se ve y se guarda bien». No se mezcla la fecha UTC de la cotización (D4), la regla «desde mañana» ni ningún otro arreglo.
