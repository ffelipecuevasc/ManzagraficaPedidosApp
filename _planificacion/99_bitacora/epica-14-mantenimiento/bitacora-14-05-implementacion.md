# Bitácora 14-05 · Implementación (fecha de entrega e ícono de calendario)

- **Fecha:** 2026-11-28
- **Agente:** Claude Code (Sonnet 5.5)
- **Estado final:** En revisión (implementada en local; pendiente de revisión en la réplica y de despliegue)
- **Estado de la iteración 14-05:** **En revisión.** Sin commit, etiqueta ni despliegue (los hace el desarrollador).
- **Base:** `main` en `53e8467` (solo documentos desde `v14.3-rut-y-folio`, `d8be534`); árbol limpio al empezar.
- **Rótulos:** **[código]** leído o escrito en el repositorio; **[prueba]** salida de las pruebas en la base `test_…`; **[navegador]** Playwright MCP contra `manzagrafica_e2e`; **[doc]** documento; **[inferido]** conclusión mía, no comprobada.
- **Bitácoras anteriores:** [bitacora-14-05-analisis](bitacora-14-05-analisis.md) y [bitacora-14-05](bitacora-14-05.md) (redacción).
- **Iteración:** [iteracion-14-05-fecha-de-entrega-e-icono-de-calendario](../../10_epicas/epica-14-mantenimiento/iteracion-14-05-fecha-de-entrega-e-icono-de-calendario.md).

## Resumen

Se corrigieron AUD-05-026 y AUD-05-025 siguiendo los pasos de la iteración, en su orden: línea base (500 pruebas), 14 pruebas nuevas escritas primero (fallaron exactamente las 6 rojas), reproducción del defecto en un navegador real, el arreglo (un widget `FechaInput` en `forms.py` y una regla en `index.css`), pruebas en verde, `check` y `makemigrations --check` sin cambios, y la revisión con Playwright MCP. Sin migración, sin `models.py`, plantillas, `index.js`, `settings.py` ni `requirements.txt`.

## Paso 1 · Línea base

- `git status --short` limpio; `python manage.py check` sin problemas [código].
- `python manage.py test pedidos`: **`Ran 500 tests in 1076.442s`, `OK (expected failures=3)`**, con la advertencia `mysql.W002` esperada (`pruebas.md`, sección 4) [prueba].
- **Consultas de `GET /pedido/editar/<id>/`** (pedido con 3 ítems, fecha de entrega, usuario autenticado; medición temporal fuera del repositorio con `CaptureQueriesContext`): **9** [prueba].

## Paso 2 · Pruebas primero

Se escribieron `pedidos/tests/test_fechas.py` (14 pruebas) y, en `pedidos/tests/ayudas.py`, `valor_que_envia_un_input_date` (la regla del estándar HTML: un valor que no es `aaaa-mm-dd` válido se envía vacío), `campos_input` y `valor_pintado`.

Ejecución **antes del arreglo** (`python manage.py test pedidos.tests.test_fechas`, con la medición de consultas): `Ran 15 tests`, `FAILED (failures=7)`. Las 6 rojas, con la 10 contando dos subcasos [prueba]:

| # | Prueba | Antes | Mensaje |
| :- | :----- | :---- | :------ |
| 1 | `FechaDeEntregaAlEditarTests.test_editar_pinta_la_fecha_de_entrega_en_iso` | 🔴 FAIL | `AssertionError: '15/12/2026' != '2026-12-15'` |
| 2 | `FechaDeEntregaAlEditarTests.test_editar_y_guardar_sin_tocar_la_fecha_la_conserva` | 🔴 FAIL | `AssertionError: None != datetime.date(2026, 12, 15)` |
| 3 | `FechaDeEntregaAlEditarTests.test_dia_y_mes_de_un_digito_se_pintan_con_cero` | 🔴 FAIL | `AssertionError: '05/03/2026' != '2026-03-05'` |
| 8 | `FechaDeEmisionTests.test_formulario_de_cotizacion_pinta_la_fecha_en_iso` | 🔴 FAIL | `AssertionError: '15/12/2026' != '2026-12-15'` |
| 10 | `GuardiaDeFormatoTests.test_todo_campo_type_date_pinta_iso` | 🔴 FAIL (2 subcasos: `PedidoForm.fecha_entrega` y `CotizacionForm.fecha_emision`) | `AssertionError: '15/12/2026' != '2026-12-15'` |
| 12 | `ModoOscuroFechaTests.test_css_declara_color_scheme_dark_en_el_campo_de_fecha` | 🔴 FAIL | `Falta .dark input[type="date"] { color-scheme: dark; } en index.css` |

Pasaron las otras 8: 0, 4, 5, 6, 7, 9, 11 y 13 [prueba]. **Calza con lo previsto: se siguió con el arreglo.**

Nota de la prueba 3: con `%d/%m/%Y` el valor sale `05/03/2026` (con cero), no `5/3/2026`; la prueba falla igual y lo que fija es el orden `aaaa-mm-dd` con ceros que exige el navegador.

## Paso 3 · Reproducción previa en navegador real (código sin cambiar) [navegador]

Servidor de pruebas `DATABASE_URL= DB_NAME=manzagrafica_e2e python manage.py runserver 127.0.0.1:8001`, en segundo plano; entrada escribiendo `E2E_USUARIO` y `E2E_CLAVE`. La base ya tenía un cliente y 2 productos ficticios.

1. A 360 × 800 el menú lateral fijo tapó el botón «Crear Pedido» (`subtree intercepts pointer events`); se creó el pedido a 1280 × 800. **Pedido #2**, con fecha 2026-12-15, creado por la interfaz.
2. Editar el pedido #2: **campo «Fecha de Entrega» vacío** y aviso de consola **`The specified value "15/12/2026" does not conform to the required format, "yyyy-MM-dd".`**
3. Guardar sin tocar la fecha: el detalle muestra solo «Solicitado el 28 Nov, 2026» y **ya no «Entrega»**: **la fecha se perdió.** El pedido #2 quedó así, **sin fecha**, y sirvió como pedido sin fecha.
4. En modo oscuro: el ícono del calendario sale **gris tenue**, casi invisible sobre `#262626`.

Cierra con un navegador real lo que la 14-04 solo emuló (evidencia 14-04, A0.1).

## Paso 4 · El arreglo

**`pedidos/forms.py`:** clase nueva `FechaInput(forms.DateInput)` con `input_type = 'date'` y `format='%Y-%m-%d'`. La usan `PedidoForm.fecha_entrega` (con `attrs={'class': 'form-control'}`), `CotizacionForm.fecha_emision` y `ReabrirPedidoForm.fecha_entrega` (que antes repetía `DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')`).

**Widget compartido, no `format` repetido.** El error ya estaba en dos lugares y el tercero lo tenía bien por haberlo escrito con `format`: nada obligaba a repetirlo y un cuarto campo de fecha lo volvería a olvidar. Con una sola clase el formato vive en un lugar y la prueba guardia (10) recorre todo campo con calendario. Cambia además `ReabrirPedidoForm` (que ya estaba bien) para que use la misma clase: es la forma que cubre la guardia, y sus pruebas (11 y las de la 14-02) siguen en verde. No cambian la lectura del servidor, el modelo, las plantillas ni las vistas.

**`pedidos/static/pedidos/css/index.css`**, en el bloque «MODO OSCURO (FORMULARIOS)»:

```css
.dark input[type="date"] {
    color-scheme: dark;
}
```

Sin `form` delante, sin estilos en línea, sin clases arbitrarias de Tailwind y sin CDN nuevos. No se usó el plan B (`filter: invert(1)`): `color-scheme` bastó en Edge/Chromium (ver paso 7).

## Paso 5 · Verde

- `python manage.py test pedidos.tests.test_fechas` (con la medición): **`Ran 15 tests`, `OK`** [prueba].
- Suite completa (`python manage.py test pedidos`): **`Ran 514 tests in 750.781s`, `OK (expected failures=3)`** (500 + 14; las tres fallas esperadas, R8, R9 y R15, sin cambios) [prueba].
- `python manage.py check`: `System check identified no issues (0 silenced).` [código]
- `python manage.py makemigrations --check --dry-run`: `No changes detected` [código].
- **Consultas de `GET /pedido/editar/<id>/`: 9 antes y 9 después** (iguales a la línea base) [prueba].

## Paso 6 · Alcance de los archivos

`git diff --stat` (más `test_fechas.py`, nuevo y sin seguimiento):

```
 docs/operacion/despliegue.md         | 24 ++++++++++++++++++
 docs/operacion/pruebas.md            |  3 ++-
 pedidos/forms.py                     | 25 +++++++++++++++----
 pedidos/static/pedidos/css/index.css |  6 +++++
 pedidos/tests/ayudas.py              | 47 ++++++++++++++++++++++++++++++++++++
```

Sin migraciones, `models.py`, `settings.py`, `requirements.txt`, plantillas ni `index.js`, como pedía la iteración. Los documentos de `_planificacion/` (evidencia, bitácoras, registro, auditoría y definición de la épica) se suman en este mismo paso.

## Paso 7 · Revisión con Playwright MCP [navegador]

**El servidor `playwright` respondió** (navegó y entró con `E2E_USUARIO` y `E2E_CLAVE`). Solo `http://127.0.0.1:8001` y la base `manzagrafica_e2e`. Sin `browser_run_code_unsafe`, `browser_file_upload` ni `browser_drop`; sin `browser_evaluate`. Modo oscuro con el botón «Modo Oscuro» (no `browser_emulate_media`). Datos por la opción A, por la interfaz: **pedido #2** (sin fecha tras el paso 3) y **pedido #3** (con fecha 2026-12-15); la cotización #1 ya existía. Sin capturas copiadas al repositorio ni contenido de `.playwright-mcp/`.

| Pantalla | Ancho | Modo | Resultado |
| :------- | :---- | :--- | :-------- |
| Editar pedido #3 (`/pedido/editar/3/`) | 1280 | oscuro | **Fecha llena (`2026-12-15`)**; **sin** aviso `does not conform` en la consola; ícono **claro y nítido**; al guardar sin tocar, el detalle dice «Entrega: 15 Dic, 2026» |
| Editar pedido #3 | 1280 | claro | Fecha llena; ícono normal (oscuro sobre blanco): la regla `.dark` no afecta al modo claro |
| Crear pedido (`/pedidos/nuevo/`) | 1280 | oscuro | Campo vacío al abrir (`dd-mm-aaaa`); ícono visible |
| Reabrir (`/pedido/duplicar/3/`) | 1280 | oscuro y claro | Abre vacío con la ayuda «Obligatoria. Desde mañana en adelante.»; ícono visible en oscuro y normal en claro |
| Convertir cotización (`/cotizaciones/convertir/1/`) | 1280 | oscuro y claro | Fecha sugerida y su ícono; ícono visible en oscuro y normal en claro |
| Editar cotización (`/cotizaciones/editar/1/`) | 1280 | oscuro | Sin cambios: «Fecha Emisión» de solo lectura (`2026-11-28`), sin ícono |
| Editar pedido #3, convertir cotización | 360 | claro y oscuro | **No evaluable el ícono:** el menú lateral fijo de 256 px deja al campo de fecha en unos 35 px (hallazgo ya registrado); la pantalla carga sin errores de consola (solo la advertencia del CDN de Tailwind) y el valor `2026-12-15` está presente en el campo |

**Foco (hallazgo, sin corregir).** El campo de fecha tiene foco **visible**, pero el borde y el anillo son **azules**, no amarillos, y un campo de texto (`Resumen del Pedido`) se ve igual: es general y anterior a la 14-05. `index.css` pide borde y sombra amarillos, pero la regla `.dark form input[type="date"] { border-color: #404040 !important }` es más específica y el anillo del plugin de formularios de Tailwind parece ganar a la sombra de `index.css` [inferido]. `DESIGN.md` deja «estilo de foco» como `PENDIENTE_DESARROLLADOR`. **No se tocó:** está fuera del alcance (un despliegue, un propósito). La iteración decía «foco amarillo»; la corrección va en el registro y en la evidencia. Propuesta en el registro, sección 4.

**Contraste del ícono:** a ojo, blanco sobre `#262626`, por encima del mínimo de 3:1; sin medición instrumental.

**Hallazgo adyacente confirmado (AUD-02-003, sin tocar):** la pantalla de conversión sugirió 2026-12-06 (hoy + 7) cuando en Chile era 2026-11-28 por la noche (UTC: 2026-11-29): usa el día UTC. Coincide con la nota de la 14-05.

**Cierre:** modo claro restaurado con el botón «Modo Claro»; navegador cerrado; servidor detenido; `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8001/accounts/login/` → **`000`** (sin conexión).

## Despliegue en producción (2026-11-28)

**Registro documental** de lo que informó el desarrollador; el agente no tocó producción. Detalle, tablas y «Qué no consta» en [evidencia-14-05](../../10_epicas/epica-14-mantenimiento/evidencia-14-mantenimiento/evidencia-14-05.md). Rótulos: **[consola]** salida informada; **[dicho]** sin salida; **[inferido]** del agente. Chile = UTC−3.

**Estado:** desplegada, día 0 correcto, **pendiente de cierre**. La iteración sigue **En revisión** y AUD-05-025 y AUD-05-026 siguen abiertos; este registro no los cierra.

| Dato | Resultado |
| :--- | :-------- |
| Etiqueta y commit | `v14.4-fecha-entrega`, `5e174a7`; etiqueta anotada «desplegada el 2026-11-28», `[new tag]` [consola] |
| Respaldo previo (A3) | `respaldo_28-11-2026_21-51-05.sql`, 1.604.648 bytes, SHA-256 `488c1376…a391`, `VÁLIDO` 20 de 20, `CUMPLE D2`, código 0; rotación en `error.log` a las 00:51:09 UTC, anterior al checkout (~00:58 UTC) [consola] |
| Antes (PC) | Árbol limpio; `HEAD` = `origin/main` = `5e174a7`; `git diff --stat` de 33 archivos (+2750 −117) [consola] |
| Antes (servidor) | `(venv)`, árbol limpio, `v14.3-rut-y-folio`; sin `rev-parse` (`d8be534` consta en el mensaje del checkout) [consola] |
| Checkout y estáticos | `fetch` de `d8be534..5e174a7` y la etiqueta; checkout; `describe` y `HEAD` informados como `5e174a7`; árbol limpio; `collectstatic`: `1 static file copied, 132 unmodified` (`index.css` [inferido]) [consola] |
| Revisión antes del Reload | `migrate --plan` sin operaciones (y `mysql.W002`, AUD-02-020); `check --deploy` solo W005 y W021 [consola] |
| Reload | `DESDE_CL=2026-11-28 21:58:51` válido; **un solo** `Starting uWSGI` a las **22:00:26** (01:00:26 UTC) [consola] |
| Día 0 (casos 1 a 9) | Correctos [dicho]: fecha llena al editar y sin aviso `does not conform`; guardar sin tocar la fecha la conserva; ícono visible en oscuro; pedidos y cliente de prueba borrados en orden. **No informado:** ventana privada, `Ctrl+F5`, hora del último uso, valor de la fecha sugerida. El nombre del cliente de prueba (ficticio) no se anota |
| Errores | Conteo a las 22:09:38 (01:09:38 UTC): **0** coincidencias; `error.log` sin entradas posteriores al arranque (la última, 00:51:09 UTC, es la rotación); último `OSError`: 2026-11-18 18:40:18 UTC [consola]. Línea antigua repetida en el `tail` (2026-11-19 04:29:34,131, dentro del bloque del 2026-10-23), como en la 04-07; sin interpretar |
| Retroceso | No: la regla D7 no se cumplió. PythonAnywhere seguía en `v14.4-fecha-entrega` a las 01:09 UTC [consola] |
| Aparte (D2) | Revisión del pedido con edición registrada y aviso al dueño: **No informado** |

**Desviaciones.**

1. **El diff trajo el equipamiento de Playwright MCP** (RDA-025: `.mcp.json`, `.claude/`, `package.json`, `pnpm-lock.yaml`, `.gitignore`), que el paso 6 y la fila B1.3 de la evidencia no preveían. Sin efecto en el código que corre: no hay `requirements.txt`, migraciones, `models.py`, `settings.py`, plantillas ni `index.js`.
2. Sin `rev-parse` antes del checkout; sin efecto.
3. No se informaron ventana privada, `Ctrl+F5`, hora del último uso ni el valor de la fecha sugerida.

**Aviso, sin decidir.** La RDA-025, punto 1, dice que el MCP «nunca se instala, configura ni usa en PythonAnywhere». Los archivos del equipamiento llegaron al árbol del servidor con el checkout. Son solo archivos: no consta que se haya instalado nada; no hay `pnpm` ni Node en el servidor [inferido]. Queda registrado como `PENDIENTE_DESARROLLADOR`.

**Pruebas previas:** 514, `OK (expected failures=3)`, en local sobre el árbol anterior al commit; no se repitieron sobre `5e174a7` (la equivalencia es [inferido]). **Desde aquí, el destino de retroceso del despliegue siguiente es `v14.4-fecha-entrega`** (previo `v14.3-rut-y-folio`, con `collectstatic`).

## Migraciones

Ninguna. `makemigrations --check --dry-run` → `No changes detected`; no hay `sqlmigrate` que clasificar.

## Criterios de aceptación

Estado según la iteración; los que dependen de producción esperan la evidencia.

1. [x] Las 6 rojas fallan antes y pasan después; las otras 8 pasan antes y después. **Fuente:** pasos 2 y 5 [prueba].
2. [x] Suite completa: 514, `OK (expected failures=3)`; `check` sin problemas; `makemigrations --check` → `No changes detected`. **Falta** `check --deploy` en el servidor (evidencia, B4).
3. [ ] Editar un pedido con fecha la pinta `aaaa-mm-dd` y guardar sin tocarla la conserva: **hecho en navegador real** (paso 7) y en las pruebas; **falta producción** (evidencia, C.3 y C.4).
4. [x] Todo campo `type="date"` pinta ISO (prueba guardia 10); la lectura del servidor no cambia.
5. [ ] El ícono se distingue en modo oscuro: **hecho a 1280 px** en editar y crear pedido, reabrir y convertir cotización [navegador]; **a 360 px no es evaluable** por el menú lateral; **falta producción** (evidencia, C.6 y C.7). Sin estilos en línea (prueba 13).
6. [x] Sin migración ni cambios en `requirements.txt`, `models.py`, `settings.py`, plantillas ni `index.js` (`git diff --stat`); `GET /pedido/editar/<id>/` con 9 consultas, igual que antes.
7. [x] Detalle, listado, tablero, estadísticas y PDF sin cambios: suite en verde sin cambios en los fallos esperados.
8. [ ] Despliegue con respaldo previo, `collectstatic`, un solo Reload y 0 errores: **espera al desarrollador** (evidencia, partes A3 a C).
9. [ ] AUD-05-025 y AUD-05-026 «Resuelto» solo después del día 0 en producción.

## Decisiones tomadas

- **Widget compartido `FechaInput`** en lugar de repetir `format` (paso 4). Sin RDA: es una decisión de implementación.
- **El foco azul no se corrige aquí** (paso 7): registrado como hallazgo, sin número AUD.
- **Reproducción previa en navegador real:** hecha (paso 3), como recomendaba la iteración.

## Pendientes y riesgos

- **Requiere respaldo previo de rutina** (D5): `VÁLIDO` con 20 de 20, antes del checkout; sin respaldo posterior.
- **Con `collectstatic` y `Ctrl+F5`:** cambia `index.css`.
- **Revisión de la réplica** (puerto 8000, datos reales): la hace el desarrollador (evidencia, A2).
- **A 360 px** el ícono no se pudo revisar por el menú lateral (hallazgo ya registrado); el comportamiento del campo es el mismo en todos los anchos porque la regla CSS no depende del ancho [inferido].
- **Fechas ya perdidas:** la iteración no las restituye (D2). Cota: 22 pedidos sin fecha, 1 con edición registrada, 4 activos sin fecha.
- **Los pedidos #2 y #3 quedan en `manzagrafica_e2e`** (base inventada, sin datos reales).
- Hallazgos nuevos sin número AUD: foco azul en los formularios (Baja) y el menú lateral a 360 px (ya registrado).

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `pedidos/forms.py` | Clase `FechaInput`; la usan `PedidoForm`, `CotizacionForm` y `ReabrirPedidoForm` |
| `pedidos/static/pedidos/css/index.css` | Regla `.dark input[type="date"] { color-scheme: dark; }` |
| `pedidos/tests/test_fechas.py` | Nuevo: 14 pruebas |
| `pedidos/tests/ayudas.py` | `valor_que_envia_un_input_date`, `campos_input` y `valor_pintado` |
| `docs/operacion/despliegue.md` | Sección 3.18 nueva |
| `docs/operacion/pruebas.md` | Filas de `test_fechas.py` y de `ayudas.py` |
| `../../10_epicas/epica-14-mantenimiento/evidencia-14-mantenimiento/evidencia-14-05.md` | Nuevo |
| `_planificacion/10_epicas/epica-14-mantenimiento/iteracion-14-05-fecha-de-entrega-e-icono-de-calendario.md` | Estado y revisión |
| `_planificacion/10_epicas/epica-14-mantenimiento/definicion-epica-14.md` | Fila de la 14-05 y próximo hito |
| `_planificacion/00_producto/registro-pendientes.md` | Iteración activa, próximo hito, secciones 3 y 4 e historial |
| `_planificacion/00_producto/auditoria-tecnica.md` | AUD-05-025 y AUD-05-026 (corregidos en código, abiertos hasta el día 0); cita `models.py:45` → `:58` |
| Esta bitácora (nueva) | |

## Commit sugerido

`Épica 14 - Iteración 14-05: corrige la fecha de entrega al editar un pedido (AUD-05-026) y el ícono del calendario en modo oscuro (AUD-05-025); 14 pruebas` (157 caracteres)
