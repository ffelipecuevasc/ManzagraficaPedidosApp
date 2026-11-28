# Bitácora 14-05 · Análisis previo (fecha de entrega: formato al editar e ícono en modo oscuro)

- **Fecha:** 2026-11-28
- **Agente:** Claude Code (Sonnet 5.5)
- **Estado final:** En revisión (análisis documental; la iteración **no está redactada**)
- **Estado de la iteración 14-05:** en análisis. **Solo documentos:** sin código, migraciones, pruebas, commit, etiqueta ni consultas a bases o servidor. No se leyó ningún respaldo ni `.env`.
- **Base:** `main` sin cambios de código desde `v14.3-rut-y-folio` (`d8be534`) [doc].
- **Rótulos:** **[código]** leído en el repositorio; **[doc]** lo dice un documento; **[dicho]** lo informó el desarrollador; **[inferido]** conclusión mía, no comprobada.
- **Leído:** `AGENTS.md`, `DESIGN.md`, `definicion-epica-14.md`, `registro-pendientes.md`, `auditoria-tecnica.md` (AUD-05-025 y AUD-05-026), `decisiones.md` (RDA-007, 021, 022 y 024), [bitacora-14-04-analisis](bitacora-14-04-analisis.md) (sección 1), `evidencia-14-04.md` (A0.1), `forms.py`, `models.py`, `views.py`, las plantillas con fechas, `index.css`, `index.js`, `base.html`, `docs/operacion/despliegue.md` (3.16 y 3.17) y `retroceso.md`.

## Decisiones de partida [dicho, 2026-11-28]

- La 14-05 reúne **AUD-05-026** (Media: la fecha de entrega de un pedido se pierde al editarlo sin retocarla) y **AUD-05-025** (Baja: el ícono del calendario casi no se ve en modo oscuro): mismo campo y mismo despliegue.
- Va **antes** de la Épica 05 (decisión del 2026-11-28, [bitacora-14-04-avisos](bitacora-14-04-avisos.md)).
- Retroceso: `v14.3-rut-y-folio`. Etiqueta propuesta: `v14.4-fecha-entrega`.

## Resumen

| # | Conclusión | Rótulo |
| :- | :--------- | :----- |
| 1 | El defecto está en **un solo camino real**: abrir `/pedido/editar/<id>/` (GET). `PedidoForm.fecha_entrega` pinta `dd/mm/aaaa` y el navegador descarta el valor. El mismo widget mal configurado existe en `CotizacionForm.fecha_emision`, pero **la plantilla lo esquiva** y no pierde nada | [código] |
| 2 | La corrección es `format='%Y-%m-%d'` en los dos widgets (o un widget compartido). Detalle, listado, PDF y tablero **no cambian**: usan `\|date:"…"` con formato explícito | [código] |
| 3 | AUD-05-025 se corrige con una regla en `index.css` (`color-scheme: dark` en `input[type="date"]` bajo `.dark`). Sin estilos en línea ni CDN. **Hace falta `collectstatic` y `Ctrl+F5`** | [código], [inferido] el efecto en cada navegador |
| 4 | Pérdida posible en producción: entre **0 y 22** pedidos sin fecha; cota con edición registrada: **1** (2026-11-27). `RegistroEvento` **no guarda valores**: no sirve para recuperar la fecha. Sí sirve un respaldo anterior | [doc], [código] |
| 5 | Las pruebas de edición de pedidos **nunca envían `fecha_entrega`**: por eso la suite no vio el defecto | [código] |
| 6 | Sin migración. Retroceso por etiqueta (`retroceso.md`, caso 1) con `collectstatic` | [código], [doc] |
| 7 | Sin contradicción con RDA vigentes; tensiones y avisos en la sección 8. Cuatro decisiones, **resueltas el 2026-11-28 [dicho]**: todas la opción recomendada | [dicho] |

## 1. Campos de fecha de formularios y plantillas

**Modelos con fecha** [código]: `Pedido.fecha_entrega` (`DateField`, nulo y vacío permitidos, `models.py:58`), `Cotizacion.fecha_emision` (`DateField`, `default=timezone.now`, `models.py:222`); el resto (`Pedido.fecha_solicitud`, `Pago.fecha`, `Producto.fecha_ingreso`, `created_at`, `updated_at`, `fecha_registro`, `RegistroEvento.momento`) son `DateTimeField` fuera de todo formulario (`PedidoForm` excluye `fecha_solicitud`; `PagoForm` no trae `fecha`). `Cotizacion.fecha_vencimiento` es una propiedad, no un campo. El admin usa los widgets de fecha propios de Django (`admin.py` no los reemplaza) [código]; no se probó [inferido: no se ve afectado].

| # | Campo | Dónde | Formato que pinta al editar | Quién escribe el `<input>` | ¿Mismo defecto? |
| :- | :---- | :---- | :-------------------------- | :------------------------- | :-------------- |
| 1 | `PedidoForm.fecha_entrega` | `forms.py:97`, `DateInput(attrs={'type': 'date', 'class': 'form-control'})` **sin `format`** | `15/12/2026` (con `es-cl`, primer formato de entrada: `%d/%m/%Y`) [código; dicho en la 04-09] | El widget, con `{% render_field form.fecha_entrega class="form-control" %}` (`pedido_form.html:373`) | **Sí, real**: se pierde la fecha al guardar sin retocarla |
| 2 | `CotizacionForm.fecha_emision` | `forms.py:69`, `DateInput(attrs={'type': 'date'})` **sin `format`** | `15/12/2026` si se pintara con el widget | **La plantilla, a mano:** `<input type="text" readonly value="{{ …\|date:'Y-m-d' }}">` (`cotizacion_form.html:333-339`), con `fecha_hoy` al crear | **Sí, latente**: la plantilla lo esquiva; no se pierde nada. Se rompería si alguien pasa a `{{ form.fecha_emision }}` |
| 3 | `ReabrirPedidoForm.fecha_entrega` | `forms.py:200-203`, `format='%Y-%m-%d'` | `2026-12-15` | La plantilla, a mano: `<input type="date" … {% if form.is_bound and form.fecha_entrega.value %}value="{{ form.fecha_entrega.value }}"{% endif %}>` (`pedido_duplicar.html:47-52`) | No. Es el control correcto. Además la página abre **vacía** (D4 de la 14-02), así que no pinta un valor guardado |
| 4 | `ConversionCotizacionForm.fecha_entrega` | `forms.py:153`, `DateField` con widget por defecto (texto) | — (no se pinta con el widget) | La plantilla, a mano: `<input type="date" … value="{{ fecha_sugerida\|date:'Y-m-d' }}">` o el valor enviado si el formulario falló (`cotizacion_convertir.html:50-53`) | No. Escribe ISO a mano |

**Cuándo se pinta mal.** El valor se formatea con el formato del widget **solo** cuando viene de un objeto (`date`): la edición de un pedido existente (`PedidoForm(instance=pedido)`, `views.py:360`). Cuando el formulario está enlazado (un POST que falla), `BoundField.value()` devuelve la cadena que envió el navegador, que ya es ISO: la fecha se conserva [código]. Por eso el defecto aparece solo en el GET de edición, no al crear un pedido ni al repintar un error.

**Plantillas con `<input type="date">`:** `pedido_form.html` (por el widget) y, a mano, `cotizacion_convertir.html` y `pedido_duplicar.html`: **tres** pantallas. `cotizacion_form.html` no tiene ícono de calendario (es texto de solo lectura) [código].

**Otras fechas que no son campos de formulario** (no entran): los `\|date:"…"` de detalle, listado, tablero, PDF y estadísticas usan formato explícito.

## 2. Cómo se pinta la fecha al editar y al reabrir

- **Editar un pedido** [código]: `editar_pedido` (GET) crea `PedidoForm(instance=pedido)`; `render_field` entrega el widget; `DateInput.format_value` aplica `self.format` o, si es `None`, `get_format('DATE_INPUT_FORMATS')[0]`. Para `es-cl` Django no trae módulo propio y cae en el de `es` [código: `conf/locale/es/formats.py`], cuyo primer formato es `%d/%m/%Y`. Resultado: `value="15/12/2026"`. El estándar HTML exige `aaaa-mm-dd` para `type="date"`; el navegador descarta el valor, el campo queda vacío y envía `''`. El campo es opcional (`blank=True`), así que el guardado procede y deja `fecha_entrega = None`, sin aviso [prueba efímera de la 14-04 y aviso de consola de la 04-09, dicho].
- **Reabrir un pedido** [código]: `duplicar_pedido` usa `ReabrirPedidoForm` **sin instancia**; no hay valor que pintar y el formulario nuevo es obligatorio. No se ve afectado.
- **Qué cambia al fijar `format='%Y-%m-%d'`:** `value="2026-12-15"`. El servidor sigue aceptando ambas formas al leer: `get_format` agrega los formatos ISO a la lista de entrada de cada idioma [código], y hoy ya se reciben `2026-12-15` en cotizaciones y reabrir. El formato de salida de los demás lugares **no** cambia.
- **¿Toca el detalle, el listado o el PDF?** **No.** `pedido_detail.html:58`, `pedido_list.html:204`, `trabajo_semanal.html`, `estadisticas_pagos.html` y `cotizacion_pdf.html` usan `\|date:"d M, Y"`, `"d M Y"` o `"d/m/Y"` con formato propio; el formato del widget no los alcanza [código].
- **Alternativas consideradas:** (a) `format` en cada widget: tres lugares (`:69`, `:97` y el existente `:203`); (b) una clase de widget compartida en `forms.py` (`DateInput` con ISO fijo y `type="date"`) que usen los tres: evita que el próximo campo repita el error; (c) rechazar en el servidor un POST vacío si el pedido ya tenía fecha: **descartada**, porque cambia una regla del negocio (vaciar la fecha a propósito hoy es válido) y no corrige la causa; (d) ajustar `DATE_INPUT_FORMATS` o el idioma: **descartada**, afecta a todo el sitio y no cambia el formato de salida que exige `type="date"`.

## 3. Modo oscuro hoy y cómo corregir el ícono

**Cómo funciona** [código]:

1. `base.html:3`: `<html lang="es" class="dark">`; el modo oscuro arranca puesto.
2. `index.js:43-70` (`initThemeToggle`): lee `localStorage['color-theme']` o, sin preferencia, `prefers-color-scheme`, y agrega o quita la clase `dark` en `<html>`; el botón «Modo Oscuro / Modo Claro» (`#theme-toggle`) la alterna y guarda la preferencia. Coincide con `DESIGN.md`, sección 9.
3. Tailwind por **CDN** (`base.html:16-36`, `darkMode: "class"`, variantes `dark:`) hasta la 08-05. `DESIGN.md` describe el estado final (Tailwind compilado en local); hoy no es así [doc].
4. CSS propio, `pedidos/static/pedidos/css/index.css` (cargado en `base.html:40`): reglas `.dark form input[type="date"]`, `.dark .form-control` y otras, con `background-color: #262626 !important`, `border-color: #404040 !important` y `color: #ffffff !important` (líneas 61-75).
5. **Ningún lugar declara `color-scheme`** (búsqueda en `pedidos/`): el navegador pinta el campo con el esquema claro, y el ícono del calendario (`::-webkit-calendar-picker-indicator`) sale oscuro sobre fondo `#262626`. La propiedad `color` no lo alcanza [inferido, coincide con lo visto por el desarrollador en la 04-09].

**Corrección propuesta (sin estilos en línea ni CDN):** en `index.css`, dentro del bloque «MODO OSCURO (FORMULARIOS)», una regla `.dark input[type="date"] { color-scheme: dark; }` (propuesta del propio desarrollador en AUD-05-025). Ventajas:

- Es CSS **estático** servido desde `'self'`: cumple la política en observación (`style-src 'self'`) y no suma trabajo a la 08-08 (`AGENTS.md` 8.17; `DESIGN.md`, sección 9: `index.css` es el lugar de los estilos de formularios que Tailwind no cubre).
- **No usar** `style="color-scheme:dark"` en las plantillas (sumaría una pieza en línea a la 08-08) ni la clase arbitraria de Tailwind `dark:[color-scheme:dark]` (la genera el CDN en el navegador, que la 08-05 elimina).
- Cubre las **tres** pantallas con calendario (`pedido_form`, `pedido_duplicar`, `cotizacion_convertir`): las tres están dentro de un `<form>`. Conviene el selector sin `form` delante para no depender de eso.
- Además oscurece la ventana desplegable del calendario [inferido; se comprueba en pantalla].
- **Alternativa:** `filter: invert(1)` sobre `::-webkit-calendar-picker-indicator`. Solo sirve en motores WebKit/Blink y depende del color de origen del ícono: peor que `color-scheme`. Queda como plan B si `color-scheme` no basta en algún navegador.
- **Alcance de `color-scheme`:** ponerlo en `.dark` (todo `<html>`) oscurecería también barras de desplazamiento y controles nativos de toda la aplicación: efecto más amplio que el pedido. Se propone **solo en el campo de fecha** (decisión 2).
- Foco y contraste: el ícono es un componente de interfaz; debe quedar con contraste de al menos 3:1 sobre `#262626` (WCAG 2.2, 1.4.11; `DESIGN.md`). Se mide en la revisión de pantallas [inferido: `color-scheme: dark` pinta un ícono claro].

**¿Hace falta `collectstatic`?** **Sí**, porque cambia `index.css`, un archivo estático (`STATIC_ROOT = BASE_DIR / "staticfiles"`, almacenamiento por defecto, sin nombre con huella) [código]. Y **`Ctrl+F5`** en cada equipo, porque el navegador conserva el CSS; igual que en la 14-04 (B3b) [doc]. La corrección de `forms.py` necesita el Reload; el CSS, no, pero viajan juntos.

## 4. Cuántos pedidos pudieron perder la fecha y cómo recuperarla

**Lo que consta** [doc, consola, 2026-11-27]: en producción hay **22 pedidos sin fecha de entrega** de 1.051, y **1** de ellos tiene una edición registrada (`pedido_modificado`). Esa cifra es una **cota superior** del conteo con evidencia de edición, **no** una prueba de pérdida: el campo es opcional y un pedido puede haberse creado sin fecha.

**Lo que no consta:**

- Cuántos de los 22 nacieron sin fecha. El mínimo posible es **0** y el máximo, **22**.
- Ediciones anteriores al 2026-10-25: `RegistroEvento` existe desde la migración `0007` (2026-10-25) [doc]. Un pedido editado antes de esa fecha no deja rastro.
- Desde cuándo existe el defecto: el widget sin formato y `es-cl` son anteriores a toda la auditoría [inferido; no se revisó el historial de `settings.py` porque el hook de lectura de `.env` bloqueó la consulta; no se reintentó].

**Recuperar desde `RegistroEvento`: no.** El modelo guarda solo identificadores: `resumen` es `Pedido #N modificado` y el comentario del campo dice «nada de nombres, teléfonos, montos ni copias de objetos» (`models.py:348`); `editar_pedido` no registra qué campo cambió [código]. El evento sirve para **saber qué pedidos se editaron**, no para recuperar el valor.

**Recuperar desde respaldos: sí, dentro de su antigüedad.** Cada volcado trae `pedidos_pedido.fecha_entrega`. Hay 5 en el servidor y, en la carpeta del desarrollador, los 4 semanales más recientes y los previos a cada despliegue [doc, `respaldo.md`, sección 5]. Los más antiguos que existan fijan hasta dónde se puede recuperar; lo anterior solo se recupera preguntando al dueño [`PENDIENTE_CLIENTE`]. Yo no abro respaldos (`AGENTS.md`, sección 6): describo el método y lo ejecuta el desarrollador.

**Efecto visible de una fecha perdida** [código]: `trabajo_semanal` clasifica con `fecha_entrega__lt`, `__range` y `__gt` sobre los pedidos no `TERMINADO` (`views.py:789-791`); una fecha nula **no entra en ninguna** de las tres listas, ni en los conteos «críticos» y «urgentes» del panel (`views.py:110-113`). Un pedido activo sin fecha desaparece del tablero semanal.

**Consultas de solo lectura propuestas para el desarrollador** (solo conteos; sin nombres, teléfonos, RUT ni montos; en la consola con `python manage.py dbshell` o la réplica, como las de la 14-04):

```sql
-- 4.1 Pedidos sin fecha de entrega, por estado (ya medido en conjunto: 22)
SELECT estado, COUNT(*) AS sin_fecha FROM pedidos_pedido WHERE fecha_entrega IS NULL GROUP BY estado;
-- 4.2 De ellos, cuántos tienen alguna edición registrada (cota; el registro existe desde 2026-10-25)
SELECT COUNT(DISTINCT p.id) AS sin_fecha_y_editados FROM pedidos_pedido p
  JOIN pedidos_registroevento e ON e.entidad = 'pedido' AND e.entidad_id = p.id AND e.tipo = 'pedido_modificado'
  WHERE p.fecha_entrega IS NULL;
-- 4.3 Cuántos pedidos activos (no TERMINADO) están sin fecha: los que hoy no aparecen en el tablero
SELECT COUNT(*) AS activos_sin_fecha FROM pedidos_pedido WHERE fecha_entrega IS NULL AND estado <> 'TERMINADO';
-- 4.4 Desde cuándo y cuántas ediciones hay en el registro (para dimensionar la ventana de 4.2)
SELECT COUNT(*) AS ediciones, MIN(momento) AS primera FROM pedidos_registroevento WHERE tipo = 'pedido_modificado';
```

**Comparación con un respaldo anterior** (si 4.2 o 4.3 lo justifican; **`PENDIENTE_DESARROLLADOR`**: nombre del esquema temporal y qué respaldo usar). Restaurar el respaldo más antiguo disponible en un esquema local **distinto de la réplica** (con `replica-local.md`; nunca `docker compose down -v` ni `docker volume rm`) y contar:

```sql
-- 4.5 Fechas que el respaldo tenía y hoy faltan (solo el conteo; no pegues filas)
SELECT COUNT(*) AS fechas_perdidas FROM <esquema_del_respaldo>.pedidos_pedido b
  JOIN pedidos_pedido p ON p.id = b.id
  WHERE b.fecha_entrega IS NOT NULL AND p.fecha_entrega IS NULL;
```

Con el resultado, la 14-05 decide si basta avisar al dueño (con la lista de números de pedido, que no es dato personal) o si hace falta un paso único manual que restituya las fechas. **Ese paso, si existiera, escribe datos en producción: no está en el alcance acordado y exigiría su propia decisión** (sección 8, decisión 1).

## 5. Pruebas que fallan antes

Archivo nuevo propuesto: `pedidos/tests/test_fechas.py`; ayuda nueva en `pedidos/tests/ayudas.py`. Las de la columna «Antes» con **falla** son las que `AGENTS.md` 8.15 exige escribir primero; las de **pasa** fijan lo que no debe cambiar.

| # | Prueba (nombre propuesto) | Qué comprueba | Antes |
| :- | :------------------------ | :------------ | :---- |
| 0 | `AyudaNavegadorTests.test_valor_que_envia_un_input_date` | La ayuda `valor_que_envia_un_input_date` aplica la regla del estándar: `2026-12-15` se envía igual; `15/12/2026`, `2026-1-5` y `''` se envían como `''` | pasa |
| 1 | `FechaDeEntregaAlEditarTests.test_editar_pinta_la_fecha_de_entrega_en_iso` | `GET /pedido/editar/<id>/` trae `value="2026-12-15"` | **falla** (`15/12/2026`) |
| 2 | `…test_editar_y_guardar_sin_tocar_la_fecha_la_conserva` | **Emula el navegador:** toma el `value` pintado, le aplica la regla de la ayuda (si no es `aaaa-mm-dd`, se envía vacío), envía el formulario completo y comprueba `fecha_entrega == 2026-12-15` | **falla** (`None`) |
| 3 | `…test_dia_y_mes_de_un_digito_se_pintan_con_cero` | `2026-03-05` se pinta `2026-03-05`, no `5/3/2026` | **falla** |
| 4 | `…test_editar_cambiando_la_fecha_la_guarda` | Control: cambiar la fecha a `2026-12-20` la guarda | pasa |
| 5 | `…test_vaciar_la_fecha_a_proposito_la_deja_vacia` | Control: enviar `''` a propósito sigue permitido (regla de negocio sin cambios) | pasa |
| 6 | `…test_pedido_sin_fecha_pinta_campo_vacio_y_no_inventa_una` | Un pedido sin fecha pinta `value` vacío y, guardado sin tocar, sigue sin fecha | pasa |
| 7 | `…test_error_de_validacion_conserva_la_fecha_enviada` | Un POST con error repinta la fecha enviada (camino enlazado) | pasa |
| 8 | `FechaDeEmisionTests.test_formulario_de_cotizacion_pinta_la_fecha_en_iso` | `CotizacionForm(instance=…)['fecha_emision']` pinta `2026-12-15` (el widget, aunque la plantilla no lo use) | **falla** |
| 9 | `…test_editar_cotizacion_conserva_la_fecha_de_emision` | Control por el camino real (plantilla escrita a mano): la fecha se conserva | pasa |
| 10 | `GuardiaDeFormatoTests.test_todo_campo_type_date_pinta_iso` | **Guardia:** recorre `PedidoForm`, `CotizacionForm`, `ReabrirPedidoForm` y `ConversionCotizacionForm`; todo `DateField` con widget `type="date"` pinta ISO con una fecha de partida. Evita que el próximo campo repita el error | **falla** (por `PedidoForm` y `CotizacionForm`) |
| 11 | `ReabrirPedidoTests.test_reabrir_sigue_pintando_iso` | Control del formulario que ya estaba bien | pasa |
| 12 | `ModoOscuroFechaTests.test_css_declara_color_scheme_dark_en_el_campo_de_fecha` | `index.css` trae una regla con `.dark` e `input[type="date"]` y `color-scheme: dark` | **falla** |
| 13 | `ModoOscuroFechaTests.test_campos_de_fecha_sin_estilos_en_linea` | Control para la 08-08: los `<input type="date">` de `pedido_form`, `pedido_duplicar` y `cotizacion_convertir` no traen `style=` | pasa |

**Resumen:** 6 pruebas fallan antes (1, 2, 3, 8, 10 y 12); 8 pasan antes y después. Suite esperada: 500 + 14 = unas 514, con `OK (expected failures=3)`; las tres fallas esperadas siguen siendo las de AUD-02-003 y AUD-02-025 y ninguna se toca [doc, `test_regresiones.py`]. La prueba 12 es débil (lee texto del CSS): la comprobación real es la **visual** (sección 6). Hallazgo sobre la suite: `EditarPedidoTests.datos()` (`test_pedidos.py:250`) **no envía `fecha_entrega`**, así que ninguna prueba existente edita un pedido con fecha [código]; por eso el defecto no se vio.

## 6. Clase de cambio, retroceso, revisión manual y etiqueta

**Clase de cambio:** **sin migración** (no se toca `models.py`). Cambian `pedidos/forms.py` y `pedidos/static/pedidos/css/index.css`. Se verifica con `makemigrations --check --dry-run` → `No changes detected`; no hay `sqlmigrate` que copiar [código]. Sin `pip` ni `settings.py`.

**Archivos previstos:** `pedidos/forms.py`; `pedidos/static/pedidos/css/index.css`; `pedidos/tests/test_fechas.py` (nuevo) y `pedidos/tests/ayudas.py`; `docs/operacion/despliegue.md` (sección 3.18); `_planificacion/` (iteración, evidencia, bitácoras, registro y `auditoria-tecnica.md`). No cambian las plantillas, `index.js`, `views.py` ni `models.py` [inferido].

**Etiqueta:** `v14.4-fecha-entrega` (formato `v<fase>.<correlativo>-<propósito>`, RDA-007; sigue a `v14.3-rut-y-folio`). `git diff --stat v14.3-rut-y-folio v14.4-fecha-entrega` debería mostrar `forms.py`, `index.css`, las pruebas y documentos; **no** `requirements.txt`, `pedidos/migrations/`, `models.py` ni `settings.py`.

**Despliegue previsto** (como `despliegue.md` 3.16 y 3.17): respaldo de rutina verificado con el script vigente, **20 tablas** (no hay cambio de esquema); etiqueta y checkout (sin `git pull`); **`collectstatic --noinput`** (se espera `1 static file copied` [inferido]); `migrate --plan` → `No planned migration operations.`; `check --deploy` solo W005 y W021; **un solo Reload**; `Ctrl+F5`; día 0 (RDA-021).

**Retroceso:** `v14.3-rut-y-folio`, `retroceso.md`, caso 1 (sin migraciones): checkout de la etiqueta, **`collectstatic --noinput`** (cambiaron estáticos; `retroceso.md`, paso 3) y un Reload. **No hay datos que deshacer** ni respaldo que restaurar. Al retroceder, el defecto de AUD-05-026 vuelve; no se corrompe nada. Regla propuesta (`PENDIENTE_DESARROLLADOR`, confirmar o ajustar antes del despliegue): se retrocede si editar un pedido con fecha **la deja vacía al guardar**, si `/pedido/editar/<id>/` responde `5xx`, o si algún formulario se ve roto en modo oscuro.

**Revisión de pantallas** (`AGENTS.md`, sección 10, paso 5; Playwright MCP contra `http://127.0.0.1:8001` y la base `manzagrafica_e2e`, a 360 × 800 y 1280 × 800, **claro y oscuro** con el botón «Modo Oscuro», no con `browser_emulate_media`):

| Pantalla | Ruta | Qué mirar |
| :------- | :--- | :-------- |
| Editar pedido | `/pedido/editar/<id>/` | La fecha aparece **llena**; guardar sin tocarla la conserva en el detalle; en modo oscuro el ícono se ve; consola sin el aviso «does not conform to the required format, "yyyy-MM-dd"» |
| Crear pedido | `/pedidos/nuevo/` | Ícono visible en modo oscuro; el campo sigue vacío al abrir |
| Reabrir | `/pedido/duplicar/<id>/` | Ícono visible en modo oscuro; abre vacío, mínimo «mañana» |
| Convertir cotización | `/cotizaciones/convertir/<id>/` | Ícono visible en modo oscuro; fecha sugerida (hoy + 7) |
| Editar cotización | `/cotizaciones/editar/<id>/` | Sin cambios: «Fecha Emisión» de solo lectura |

Esto reproduce con un **navegador real** lo que la 14-04 solo emuló (A0.1: «confirmación en la réplica con navegador: opcional»). Contraste del ícono: se mide a ojo y se anota; sin capturas copiadas al repositorio. **Los datos reales** (réplica, puerto 8000, y producción) los revisa el desarrollador: pedidos con y sin fecha, y los 22 sin fecha.

## 7. Contradicciones con lo vigente

Ninguna que impida la iteración [doc]:

- **RDA-022:** Media y Baja se agrupan **por tema**; AUD-05-026 y AUD-05-025 son un mismo tema (el campo «fecha de entrega» se ve y se guarda bien) [dicho]. Consistente.
- **RDA-007 (un despliegue, un propósito):** el propósito único es «el campo de fecha de entrega funciona y se ve». La parte CSS toca **todos** los `<input type="date">` (tres pantallas), todos de «fecha de entrega». Consistente. Si se sumaran otras correcciones de fecha (sección 8, decisión 3), dejaría de serlo.
- **RDA-021:** sin esperas; día 0 con plan de retroceso. Consistente.
- **RDA-024:** no es mejora puntual sino corrección; entra por RDA-022.
- **`FechaDesdeMananaValidator`** (`forms.py:182-187`) dice que aplicarlo al crear, editar o convertir es trabajo de la Épica 10: la 14-05 **no** exige «desde mañana» al editar ni al crear.
- **`AGENTS.md`, 8.15:** pruebas primero; 8.17: sin CDN nuevos, contraste y foco; 8.6: fechas en hora de Chile (ver el hallazgo adyacente de abajo).
- **Desfase de la auditoría:** AUD-05-026 cita `models.py:45` y hoy el campo está en `models.py:58`; `forms.py:69`, `:97` y `:203` siguen exactos [código]. La corrección de la nota es del cierre, no de este análisis.

## 8. Avisos y decisiones pendientes

**Avisos**

1. **Un pedido sin fecha desaparece del tablero semanal y de los conteos «críticos» y «urgentes»** (sección 4). Si hay pedidos activos que perdieron la fecha, hoy no se ven en esas listas [código].
2. **La corrección no devuelve fechas ya perdidas.** Solo evita las pérdidas nuevas. Recuperar lo perdido necesita un respaldo anterior o al dueño.
3. **Riesgo de la corrección:** guardar un pedido que hoy muestra el campo vacío, después de desplegar, dejará de borrar la fecha; quien ya se acostumbró a «volver a elegirla» no ve diferencia.
4. **Hallazgo adyacente, no entra:** `fecha_hoy` (`views.py:932` y `:997`), la fecha inicial de `CotizacionForm` (`:926`) y `fecha_sugerida` (`:1093`) usan `timezone.now()`, que es **UTC**: entre las 21:00 y las 24:00 de Chile la «Fecha Emisión» de una cotización nueva sale con el día siguiente, y la fecha sugerida de conversión también [código; el efecto en producción es [inferido], no medido]. Es la misma familia de **AUD-02-003** (abierta, corrige la 06-01; `AGENTS.md` 8.6), que lista el panel, el tablero y las métricas pero no estas líneas. Se propone anotarlas en AUD-02-003 y no tocarlas aquí.
5. **El campo sigue siendo opcional al crear y editar** y obligatorio al convertir y reabrir. Si el negocio quiere hacerlo obligatorio, es una regla nueva (`PENDIENTE_CLIENTE`, Épica 10); no entra.
6. **Navegador:** el efecto de `color-scheme` sobre el ícono se comprueba en Edge/Chromium con Playwright y por el desarrollador en su navegador. En otros motores es [inferido].

**Decisiones** (preguntas al desarrollador; recomendación en primer lugar). **Resueltas el 2026-11-28 [dicho]:** 1 → A; 2 → A; 3 → A; 4 → A (la opción recomendada en las cuatro).

| # | Decisión | Opciones | Recomendación |
| :- | :------- | :------- | :------------ |
| 1 | **Fechas ya perdidas** | A: correr 4.1 a 4.4 antes de redactar y, solo si 4.2 o 4.3 dan más de 0, comparar con el respaldo más antiguo (4.5) y avisar al dueño con los números de pedido. B: solo los conteos 4.1 a 4.4. C: nada más (cota de 1) | A. El paso único que restituya fechas **no** se decide aquí |
| 2 | **Alcance del ícono** (AUD-05-025) | A: `color-scheme: dark` solo en `.dark input[type="date"]`. B: en todo `.dark` (también barras y controles nativos). C: `filter: invert(1)` en el indicador | A |
| 3 | **Fecha UTC de la cotización** (aviso 4) | A: no se toca; se anota en AUD-02-003 (06-01). B: se corrige en la 14-05. C: iteración propia aparte | A, para no mezclar propósitos (RDA-007) |
| 4 | **Respaldo previo del despliegue** | A: de rutina, verificado (20 tablas), como la 04-09. B: ninguno (no hay migración ni escritura de datos nuevos) | A |

**Efecto de las decisiones:**

1. **Fechas perdidas (A):** ~~el desarrollador corre 4.1 a 4.4 y, solo si 4.2 o 4.3 dan más de 0, compara con el respaldo más antiguo (4.5) y avisa al dueño con los números de pedido.~~ **Reemplazado el 2026-11-28 (D2, [bitacora-14-05](bitacora-14-05.md)):** las consultas 4.1 a 4.4 ya se corrieron (22 sin fecha; 1 con edición registrada; 4 activos sin fecha; 13 ediciones); no se compara con respaldos dentro de la iteración: el desarrollador revisa aparte el pedido con edición registrada y avisa al dueño si hace falta. Un paso único que restituya fechas **no está en el alcance**.
2. **Ícono (A):** `.dark input[type="date"] { color-scheme: dark; }` en `index.css`, sin `form` delante.
3. **Fecha en UTC (A):** no se toca; se anotó en AUD-02-003 (`auditoria-tecnica.md`) y queda para la 06-01.
4. **Respaldo previo (A):** de rutina, verificado con el script vigente (20 tablas), antes del checkout.

Queda decidido por mí, sin consultar, como trabajo de implementación: widget compartido o `format` en cada widget (sección 2) y los nombres de las pruebas.

## Qué falta para redactar la iteración

- ~~Resolver las decisiones de arriba.~~ Resueltas el 2026-11-28 [dicho].
- ~~Que el desarrollador corra las consultas 4.1 a 4.4 y las deje en la evidencia (y la 4.5 solo si 4.2 o 4.3 dan más de 0), según la decisión 1.~~ Hecho el 2026-11-28 [consola]; la 4.5 no se corre dentro de la iteración (D2) ([bitacora-14-05](bitacora-14-05.md)).
- ~~Redactar `iteracion-14-05-…md`~~ Redactada el 2026-11-28: [iteracion-14-05-fecha-de-entrega-e-icono-de-calendario](../../10_epicas/epica-14-mantenimiento/iteracion-14-05-fecha-de-entrega-e-icono-de-calendario.md).
- Redactar `iteracion-14-05-…md` (nombre propuesto: `iteracion-14-05-fecha-de-entrega.md`) con alcance, criterios con medición, pruebas, despliegue y retroceso; y `evidencia-14-05.md` con los pasos de producción (el agente no accede a PythonAnywhere).

## Archivos de este análisis

| Archivo | Cambio |
| :------ | :----- |
| `_planificacion/99_bitacora/epica-14-mantenimiento/bitacora-14-05-analisis.md` | Nuevo |
| `_planificacion/00_producto/registro-pendientes.md` | Iteración activa: 14-05 en análisis; próximo hito; sección 3; historial |
| `_planificacion/00_producto/auditoria-tecnica.md` | Nota en AUD-02-003: las fechas UTC de la cotización (decisión 3) |
| `_planificacion/10_epicas/epica-14-mantenimiento/definicion-epica-14.md` | Fila de la 14-05: en análisis, con su alcance |

`decisiones.md`: sin cambios (ninguna decisión estructural). El estado de AUD-05-025 y AUD-05-026 cambia al cerrar la iteración.

## Commit sugerido

`Épica 14 - Iteración 14-05: análisis previo de la fecha de entrega (AUD-05-026 y AUD-05-025), con cuatro decisiones resueltas; solo documentos` (145 caracteres)
