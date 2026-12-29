# Bitácora 15-09 · Formularios, confirmaciones y páginas de error: etapa C (confirmaciones, 404 y 500)

- **Fecha:** 2026-12-29
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** En revisión (etapas A, B y C hechas). Sin commit, etiqueta ni despliegue.

## Resumen

Las cinco confirmaciones de eliminar, la 404 y la 500 usan el sistema de diseño. El botón de cada confirmación nombra la acción. La 500 se dibuja sin petición ni contexto, así que no depende de la base ni de la sesión. El aviso «se vende por unidades» escribe el nombre del producto como texto. No cambiaron métodos, rutas, permisos, campos, envío, consultas ni lo que se borra.

En el recorrido apareció un descuadre de montos anterior a la 15-09 (abajo). No se corrigió.

## Decisiones del desarrollador (2026-12-29)

- Aceptados los cambios visibles de A y B.
- El nombre del producto en el aviso «se vende por unidades» se escribe como texto; revisar y listar otros datos escritos por personas que se inserten igual.
- «Restaurar BD»: «Proceda» pasa a tuteo y su aviso de éxito deja de rebotar.
- «Teléfono» y «Descripción» con tilde, sin cambiar los `name`.
- El descuadre de montos se corrige en una iteración aparte, después de la 15-09, sin tocar ahora código ni pruebas. No se propone corregir datos ya guardados sin consultarlo.

## Paso 0

Sobre `bce88c0`. Existe todo lo que la iteración da por existente. Las advertencias de las confirmaciones coinciden con el código.

| Pantalla | Ruta | Permiso | Qué borra el POST | Consultas antes y después |
| :------- | :--- | :------ | :---------------- | :------------------------ |
| Pedido | `pedido/eliminar/<pk>/` | Sesión | El pedido, sus ítems y sus pagos (`CASCADE`); la imagen queda en `media/referencias` | 4 y 4 |
| Cotización | `cotizaciones/eliminar/<pk>/` | Sesión | La cotización y sus ítems | 4 y 4 |
| Pago | `pagos/eliminar/<pk>/` | Sesión | El pago; recalcula el estado del pedido en la misma transacción | 5 y 5 |
| Cliente | `clientes/eliminar/<pk>/` | Sesión | El cliente, solo sin pedidos ni cotizaciones (`PROTECT`) | 3 y 3 |
| Producto | `productos/eliminar/<pk>/` | Sesión | El producto, solo si no se usó en ningún ítem (`PROTECT`) | 3 y 3 |

- Las vistas están en `pedidos/views/`, con `@login_required`; el GET dibuja y el POST borra.
- `name` que envía cada confirmación, iguales antes y después: en todas `csrfmiddlewaretoken`; en pedido, además, `pagos_vistos` y, con pagos, `confirmacion`.
- El campo de la palabra conserva `id`, `name`, `required`, `autocomplete`, `autocapitalize`, `spellcheck` y `aria-describedby="aviso-pagos"`.
- **Lo que usan los guiones:** `data-bloquear-envio` en los formularios; `modal-alerta-global`, `modal-alerta-titulo`, `modal-alerta-mensaje` y `btn-cerrar-alerta` en el aviso emergente; `data-accion="recargar"` en la 500.
- El bloque `modal-confirmacion` del detalle de pedido no lo abre nada (no hay ningún `data-confirm="true"`).

## Otros datos escritos por personas que se insertan como HTML

Solo se encontró el nombre del producto en el aviso, ya corregido. Lo revisado:

- El editor carga HTML guardado, que se sanea antes de mostrarse.
- La tabla de ítems interpola cantidad, precio y subtotal, que son números; el nombre y la unidad se escriben como texto.
- El nombre del cliente en el título de la tabla se escribe como texto desde la etapa B.
- Los buscadores y las opciones nuevas escapan el texto; la ventana del navegador (`alert`) muestra texto plano.

## Cambios visibles

**Confirmaciones**

- Colores de los tokens; franja roja arriba. El aviso de pagos del pedido pasa de `amber` al tono urgente.
- Botones «Eliminar pedido», «Eliminar cotización», «Eliminar pago», «Eliminar cliente» y «Eliminar producto» (antes, el pedido, el pago y el producto decían «Sí, Eliminar»).
- «Cancelar» y el botón de peligro usan el botón del sistema, de 44 px.
- El campo «ELIMINAR» mide 44 px o más y usa los colores de los campos.
- La nota de producto agrega «Esta acción no se puede deshacer.».
- El rechazo al eliminar un producto usado ya no parpadea, se anuncia como alerta, y «Entendido, Volver» es un botón secundario sin efecto de agrandarse.
- Los nombres largos parten de línea.

**404 y 500**

- Colores, título y botones del sistema. Los textos no cambian.
- En la 500, el menú ya no muestra el bloque de usuario ni «Iniciar Sesión», porque se dibuja sin saber quién es.

**Textos**

- «Proceda» pasa a «Procede» en «Restaurar BD», y su ícono de éxito ya no rebota.
- «Teléfono» y «Descripción» con tilde en cliente y producto.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `templates/partials/_confirmacion_post.html` | Botones del sistema |
| `pedidos/templates/pedidos/` (las cinco `*_confirm_delete.html`) | Diseño y textos de los botones |
| `templates/404.html`, `templates/500.html` | Diseño |
| `pedidos/views/errores.py` | La 500 se dibuja sin petición |
| `templates/partials/_nav.html` | Sin usuario no ofrece iniciar sesión |
| `static/js/index.js` | El nombre del producto se escribe como texto |
| `pedidos/templates/pedidos/base_de_datos/restaurar_bd.html` | «Procede», sin rebote |
| `pedidos/forms.py` | Las dos etiquetas con tilde |
| `static/css/tailwind.css` | Compilado por el desarrollador (81.296 bytes, huella `e79d0014d631`) |
| `pedidos/tests/test_confirmaciones_diseno.py` | Nuevo |
| `pedidos/tests/` (componentes, historial de clientes, parciales y sin código en línea) | Ajustes (abajo) |
| `_planificacion/` | Esta bitácora, la iteración, el registro y la auditoría |

## Verificación

- **Pruebas primero:** las nuevas se corrieron antes de implementar, con 28 fallas esperadas; las de `name`, «GET no borra» y consultas pasaban antes y después.
- **Suite:** `python manage.py test pedidos` sobre el código final, después de compilar: 1.602 pruebas, `OK` (2 omitidas), en 1.567 s.
- `python manage.py check`: sin problemas. `makemigrations --check --dry-run`: sin cambios.
- **Pruebas existentes ajustadas** (dónde o qué texto buscan, por los cambios decididos): la bajada de «Restaurar BD» («Procede»), el texto del botón de cliente y de las confirmaciones, y la guardia de «Recargar», que ahora mira la 500 dibujada.

### Revisión de pantallas

La hizo el agente con Playwright MCP contra `manzagrafica_e2e` en el puerto 8001, con datos inventados.

- **Recorrido a 1280 y a 360 px:** crear cliente, crear pedido con dos ítems y abono, editarlo, ingresar un pago, crear y convertir una cotización, y eliminar pago, pedido, cotización, cliente y, a 1280, producto.
- **Claro y oscuro:** confirmaciones y la 500 (esta, a 360 y 1280 px). La 404, a 1280 px en oscuro y a 360 px en claro.
- **Confirmaciones:** contraste mínimo 4,83 (botón de peligro) y 5,91 (rechazo de producto); letra mínima 12 px; sin desplazamiento horizontal; foco visible; Enter en «ELIMINAR» envía; con otra palabra no borra y lo dice.
- **Aviso de unidades:** un nombre con `<b>` se lee tal cual y no crea elementos; el foco pasa a «Entendido».
- **404 y 500:** sin desplazamiento horizontal, letra mínima 12 px, botones de 44 px. Contraste mínimo medido: 6,56 en la 404 (claro, 360 px) y 7,72 en la 500 (oscuro, 360 px). «Recargar» vuelve a cargar.
- **Cómo se provocaron:** con ajustes temporales fuera del repositorio (`DEBUG=False`, misma base `manzagrafica_e2e`) y una ruta temporal que lanza un error. La 404, con una ruta que no existe.
- **Consola:** sin errores ni avisos en formularios y confirmaciones; en la 404 y la 500, solo el aviso de su propio código de estado.

## Descuadre de montos (anterior a la 15-09, sin corregir)

Visto a 360 px con datos inventados: un pedido con 2,5 × $7.140 y 1,333 m² × $17.850 se guardó con total **$41.644**. Sus ítems quedaron como 2,50 y 1,33, que suman $41.590,50. Al abrirlo en «Editar» la pantalla muestra $41.590 y, al guardar, el total cambia sin aviso (con $11.000 pagados, el saldo pasa a $30.590).

- **Causa:** el navegador calcula con la cantidad completa y la base guarda 2 decimales. El servidor toma el total del formulario.
- **Según el código, además:** al editar, el servidor redondea la media unidad al par (`round`, en `views/pedidos.py` y `views/cotizaciones.py`) y el navegador hacia arriba (`Math.round`). En el ejemplo, 23.740,5 es $23.741 al crear y $23.740 al editar. Deducido: con una cantidad de dos decimales, editar y guardar también puede mover el total en $1. No se reprodujo.
- **Cotizaciones:** también (mismo guion, mismo redondeo y 2 decimales). Deducido: el PDF puede mostrar subtotales que no suman su total.
- **Convertir:** el pedido nace con el descuadre, porque copia el total de la cotización y los ítems ya redondeados. «Reabrir Pedido» copia igual.
- Las líneas del cálculo en `index.js` son las mismas que en `504e9a8`.

## Migraciones

- Ninguna.

## Criterios de aceptación

Se marcaron en la [iteración](../../10_epicas/epica-15-diseno-visual/iteracion-15-09-formularios-y-confirmaciones.md) solo los que tienen evidencia. Quedan sin marcar:

- **Solo con teclado:** se comprobó el foco y el envío en parte de las pantallas; no se completó cada formulario solo con teclado.
- **Contraste y 12 px:** no se midieron todos los formularios ni los textos de ejemplo. En «Convertir», con abono 0, hay poco contraste (anotado en la etapa B).
- **Consola:** «Editar cliente» y «Editar producto» no se abrieron.
- **360 px sin desborde:** faltan medir «Editar cliente» y «Editar producto».
- **Listas del editor:** las viñetas se vieron en claro; la numerada se comprobó una sola vez, en claro; en oscuro no se comprobaron.

## Hallazgos de la auditoría

- **AUD-05-008, parte 1:** `producto_confirm_delete.html` ya no tiene `animate-pulse` ni `text-red-500`. Con el panel (15-04) y Trabajo semanal (15-05) quedan las tres plantillas; pasa a resuelto cuando se despliegue.
- **AUD-06-002 y AUD-06-005:** siguen Abiertos; la medición completa es de la 15-10.

## Bloqueos de hook

1. **`revisar_evaluate_playwright.py`:** rechazó una medición en el navegador porque usaba `location`. Se quitó y se siguió, como decía el mensaje; no se avisó en ese momento.
2. **`bloquear_lectura_env.py`:** no dejó ejecutar un guion de la carpeta temporal (`restos.py`) que solo contaba los datos inventados que quedaban. No se reintentó ni se buscó otra vía. **Los datos inventados de `manzagrafica_e2e` no se contaron.**
3. **`guardian.sh`** (hook de guarda ajeno al repositorio; en la preparación del despliegue): rechazó un `git diff --name-only` porque entre las rutas iba `.env.example`. Solo habría listado nombres de archivo; incluirlo fue un descuido del agente. No se reintentó, se avisó y no se tocó el hook.

**Denegación:** en la misma preparación, el modo automático denegó un comando que juntaba `git log` y `git rev-parse` con `git tag -l`, porque `git tag` está entre los comandos prohibidos. Los datos se confirmaron después con `git log` y `git rev-parse`, un comando por llamada.

## Preparación del despliegue (2026-12-29)

Sobre `1fdbc70`, solo documentos: [`despliegue.md`, 3.43](../../../docs/operacion/despliegue.md). Sin etiqueta ni despliegue.

- **Decidido [dicho]:** el contraste de «Convertir» con abono 0 y las cuatro propuestas van a la 15-10; el descuadre de montos, a una iteración aparte después de la 15-09.
- **Probado por el desarrollador en su réplica [dicho]:** confirmaciones de eliminar, «Editar cliente», «Editar producto» y un pedido solo con teclado; todo bien. No cubre consola, 360 px ni contraste, y es un pedido, no cada formulario: **no se marcó ningún criterio nuevo**.
- **Verificado con git:** `v15.8-listados-detalles` apunta a `71b4241`; entran `504e9a8`, `fd54eeb`, `bce88c0` y `1fdbc70` (43 archivos, 25 de la aplicación); sin cambios en `requirements.txt`, migraciones, modelos, rutas ni `PedidosApp/`.
- **Riesgo encontrado al preparar:** entre el checkout y el Reload, los formularios nuevos pueden dar error 500, porque el proceso en marcha no conoce el filtro `id_del_error` que usa `_campo_formulario.html`. Deducido del código, sin probar. Mitigación en la 3.43.

## Contradicciones encontradas

- La tarea pide «un enlace al panel» en 404 y 500: ya lo tenían; se conservaron sus textos.
- «Zona de Riesgo» del detalle de producto promete que los pedidos antiguos conservan su registro, pero un producto usado no se puede eliminar. Ya estaba en el registro; sin cambiar.
- Los montos se muestran con espacio («$7 000») en vez de punto (AUD-05-015), anterior a la iteración.

## Pendientes y riesgos

- **Sin verificar:** «Restaurar BD» en el navegador en esta etapa (sus cambios van solo por prueba); editar cliente y editar producto; los criterios de arriba; los datos reales de la réplica; lector de pantalla, teléfono real, Safari y Firefox.
- **Propuestas, sin hacer:** título en Bebas y tipo oración en las confirmaciones y el aviso; «Entendido» del aviso sin color de peligro; el alta rápida de producto con el aviso del sistema en vez de la ventana del navegador; quitar `modal-confirmacion`; qué hacer con la imagen que queda en disco al eliminar un pedido; quitar la clase sin efecto `animate-fade-in-up` de «Restaurar BD».

## Despliegue

Un solo despliegue para las tres etapas (`v15.9-formularios`), sin migraciones: respaldo de rutina, `collectstatic`, Reload y `Ctrl+F5`.

## Entorno de revisión

- Los datos inventados se crearon y se borraron por la interfaz en `manzagrafica_e2e`; no se contó lo que quedó. Los folios avanzaron.
- No se abrió el panel ni se creó ningún superusuario. Servidores apagados al terminar.

## Commit sugerido

`Épica 15 - Iteración 15-09: etapa C, confirmaciones de eliminar, 404 y 500 con el sistema de diseño y el nombre del producto como texto en el aviso.`
