# Bitácora 14-06 · Arreglo urgente: abono al editar un pedido

- **Fecha:** 2026-12-01
- **Agente:** Claude Code (Claude Opus 5.5)
- **Estado final:** En revisión

## Resumen

La edición de un pedido ya no ofrece «Monto a Abonar» y usa un formulario sin `abono_inicial`. Si un envío trae igual un abono mayor que 0 (una página abierta antes del despliegue), el servidor lo rechaza con un aviso visible y no guarda nada. En su lugar, la edición muestra pagado, saldo y pagos en solo lectura, con el botón «Ingresar Pago». El pago inicial de la creación pasó a un paso 4 propio. Las pruebas R22 y R23 se escribieron antes del arreglo y fallaron con el código anterior. Sin migraciones.

## Decisiones tomadas (elegidas por el desarrollador, 2026-12-01)

- **D1 = A:** rechazar con aviso y no guardar nada. Texto literal: «Los pagos no se registran al editar. Usa "Ingresar Pago" en el detalle del pedido».
- **D2 = A:** `PedidoEdicionForm`, subclase de `PedidoForm` sin `abono_inicial`, con revisión explícita de `request.POST` en la vista.
- **D3 = A:** pagado, saldo y pagos en solo lectura, con un botón a `ingresar_pago`. Se mantiene el texto «Ingresar Pago».
- **D4:** se consultó durante la ejecución, porque D4-B no se cumplía. Los pasos 2 y 3 están ocultos al cargar y `index.js:139-196` los muestra por su id al elegir el cliente; además, el botón de guardar estaba al final del paso 3. **El desarrollador eligió tocar `index.js` en esta iteración.** Se agregaron 12 líneas que muestran y ocultan `section-pago-pedido` igual que los pasos 2 y 3. El botón de guardar se movió al paso 4.
- **D5:** etiqueta propuesta `v14.5-abono-edicion`. La fija el desarrollador.
- **R22 y R23:** van en `test_abono_edicion.py`, sin marcas `expectedFailure`. El encabezado de `test_regresiones.py` ganó una línea que ubica R21, R22 y R23.
- **Fuera de alcance, anotado como propuesta:** la edición no usa `envio_unico`.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `pedidos/forms.py` | `PedidoEdicionForm` (sin `abono_inicial`) |
| `pedidos/views.py` | `TEXTO_ABONO_AL_EDITAR`; `editar_pedido` usa `PedidoEdicionForm`, rechaza el abono mayor que 0 con `messages.error` y una línea INFO, carga el pedido con `con_saldos` y pasa `pedido_finanzas` y `pagos` |
| `pedidos/templates/pedidos/pedido_form.html` | `{% load humanize %}`; el bloque de pago sale del paso 3 y pasa a un paso 4 (`section-pago-pedido`): al crear, el pago inicial de siempre; al editar, los pagos en solo lectura. El botón de guardar pasa al paso 4 |
| `pedidos/static/pedidos/js/index.js` | Muestra y oculta el paso 4 junto con los pasos 2 y 3 (D4, decisión del desarrollador) |
| `pedidos/tests/test_abono_edicion.py` | Nuevo: 10 pruebas (T1/R22 ×2, T1b ×2, T2/R23, T3 ×3, T4 ×2) |
| `pedidos/tests/test_regresiones.py` | Solo el comentario del encabezado (ubicación de R21, R22 y R23) |
| `_planificacion/…/iteracion-14-06-abono-al-editar-un-pedido.md` | Estado «En revisión» y decisiones |
| `_planificacion/00_producto/registro-pendientes.md` | Iteración activa, fila 14-06, decisiones resueltas, dos propuestas nuevas |
| `_planificacion/00_producto/auditoria-tecnica.md` | Nota de la ejecución en AUD-05-037 (sigue Abierto) y observación de 360 px |

## Verificación

- **Línea base (antes de tocar el código):** `python manage.py test pedidos` → 547 pruebas, `OK (expected failures=2)` (626 s); `check` sin problemas; `makemigrations --check --dry-run` → `No changes detected`.
- **Pruebas primero:** con el código anterior, `test_abono_edicion` dio `FAILED (failures=4)`:
  - R22, abono menor que el valor: `302 != 200`, redirigía sin aviso. **La causa queda confirmada.**
  - R22, abono mayor que el valor: sin el aviso. Había otro error de formulario.
  - R23: `abono_inicial` estaba entre los campos de la página.
  - T4: no existía `pagos-del-pedido`.
  - T1b, T3 y la prueba de consultas de T4 pasaban. Esta última pasaba porque antes no se mostraban pagos.
- **Después del arreglo:** `test_abono_edicion` → 10 pruebas OK.
- **Suite completa después:**
  - **Primera corrida:** 557 pruebas, `FAILED (failures=1, expected failures=2)`. La falla era de T4: la plantilla escribía `data-pago` sin valor y la prueba busca `data-pago=`. Se corrigió la plantilla (`data-pago="{{ pago.pk|unlocalize }}"`), sin tocar la prueba.
  - **Segunda corrida:** **557 pruebas, `OK (expected failures=2)`** (1.130 s); `check` sin problemas; `makemigrations --check --dry-run` → `No changes detected`.
- **Consultas de `GET` a la edición** (regla 8.12, `CaptureQueriesContext` en pruebas, MySQL):

| Pagos del pedido | Antes | Después |
| :--------------- | ----: | ------: |
| 2 | 7 | 8 |
| 10 | 7 | 8 |

  La consulta extra es la lista de pagos, una sola para todos. Pagado y saldo vienen anotados en la consulta del pedido (`con_saldos`). No se midió en la réplica.
- **Revisión de pantallas con Playwright MCP** (`127.0.0.1:8001`, `manzagrafica_e2e`, usuario de pruebas; servidor detenido al terminar, `curl` → `000`):
  - **Crear pedido, 1280 × 800, claro y oscuro:** el paso 4 «Pago Inicial (Opcional)» aparece al elegir el cliente. Al escribir el monto se habilita el método. Un pedido de prueba con $5.000 por transferencia creó su `Pago` («Abono inicial al crear pedido») y el detalle mostró $5.000 pagados. Correcto.
  - **Editar pedido, 1280 × 800, claro y oscuro:** no aparece «Monto a Abonar» ni «Método de Pago». El paso 4 «Pagos del Pedido» muestra el aviso, el valor, lo pagado, lo pendiente, el pago y el botón «Ingresar Pago», que apunta a `/pagos/ingresar/<id>/`. Correcto.
  - **Página vieja, 1280 × 800, oscuro:** se agregó a mano un campo `abono_inicial=20000` y se cambió el resumen. Al guardar apareció el aviso con `role="alert"` y el texto aprobado. El resumen escrito y los ítems volvieron al formulario. En el detalle, el resumen no cambió y el pedido siguió con 1 pago. Correcto.
  - **360 × 800, claro:** el paso 4 aparece, pero **todo el formulario mide unos 40 px de ancho**, también los pasos 1 a 3. La causa es que `base.html` deja el menú lateral de 256 px y el `main` con `ml-64` en pantallas angostas. Es anterior a esta iteración y no se tocó; quedó anotado como propuesta para la Épica 08. **La revisión a 360 px no se puede dar por buena** hasta que eso se corrija.
  - **Consola:** 0 errores. Solo 2 advertencias ya conocidas (Tailwind por CDN).
  - Las capturas quedaron en `.playwright-mcp/`, que está en `.gitignore`. Playwright no permite guardarlas fuera del repositorio. No se copiaron a la documentación.
- **No revisado por el agente:** la réplica con datos reales (la revisa el desarrollador) y el modo oscuro a 360 px.

## Migraciones

- Ninguna. `makemigrations --check --dry-run` → `No changes detected`.

## Criterios de aceptación

- [x] T1, T2 y T4 fallaron antes del arreglo y pasan después; T3 y las pruebas existentes de creación siguen en verde.
- [x] Ninguna migración.
- [x] Consultas de la edición medidas antes y después: constantes con el número de pagos (7 → 8).
- [ ] Revisión de pantallas a 360 px: **no conforme por un problema general anterior** (ver arriba). El escritorio está revisado en claro y oscuro.
- [ ] Día 0 en producción: lo hace el desarrollador.
- [ ] AUD-05-037 «Resuelto en 14-06»: solo tras el día 0.

## Pendientes y riesgos

- **El despliegue necesita `collectstatic`**, porque cambió `index.js`. Si no se hace, el paso 4 queda oculto en producción. Hay que recargar sin caché (Ctrl+F5) en el navegador del dueño.
- **Separador de miles:** `intcomma` con `es-cl` dibuja «$25 000» con espacio duro, igual que el detalle del pedido. `AGENTS.md` pide «$25.000». No se cambió para no apartarse del resto de la aplicación.
- El pedido de prueba #4 de `manzagrafica_e2e` quedó creado con su pago, en la base inventada.
- Los abonos ya perdidos no vuelven con este arreglo: es la 14-07.
