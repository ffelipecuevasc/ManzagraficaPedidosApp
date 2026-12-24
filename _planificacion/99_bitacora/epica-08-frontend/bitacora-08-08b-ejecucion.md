# Bitácora 08-08 · Ejecución (bloque B)

- **Fecha:** 2026-12-24
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Iteración:** [08-08 · Política de seguridad de contenido estricta](../../10_epicas/epica-08-frontend/iteracion-08-08-politica-de-contenido-estricta.md)
- **Estado final:** En revisión.
- **Base:** `main`, commit `b391b2c` (bloque A), árbol limpio al empezar.
- **Antes:** [bitácora del bloque A](bitacora-08-08-ejecucion.md).

## Aprobaciones

- Pasos 8 a 11. Siguen D1 a D12 (RDA-034) y la consulta previa.
- **[dicho]** El desarrollador revisó el bloque A en la réplica (acceso, panel, Finanzas, Trabajo semanal, pedido nuevo y edición, cotización, producto, detalles de pedido y pago, un PDF, «Base de Datos» y administrador): todo bien y sin errores. Teléfono: no informado.

## Resumen

La política de contenido pasa a bloquear: `SECURE_CSP` con las diez directivas de D9. `CSP_MODO` reemplaza a `CSP_OBSERVACION`. El PDF no necesitó excepción. No se relajó la política.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `PedidosApp/settings.py` | `SECURE_CSP` y `SECURE_CSP_REPORT_ONLY` según `CSP_MODO`; `frame-ancestors 'none'` |
| `pedidos/tests/test_csp.py` | Reescrito: G44, cabecera en acceso, panel, 404, 500, administrador y PDF |
| `docs/operacion/` | `politica-de-contenido.md`, `despliegue.md` (3.33), `archivo-wsgi-servidor.md` y `pruebas.md` |
| `_planificacion/` | Estado, nota en AUD-03-001, registro y esta bitácora |

## Verificación

### Guardias

- **En rojo, antes de tocar `settings.py`:** 19 pruebas, 21 fallas y 1 error (llegaba la cabecera de observación y `CSP_MODO` no existía).
- **En verde después:** 19, `OK`.
- **Mutaciones:** con un `onclick` y un `style=` devueltos a `pedido_detail.html`, fallan G41, G42, G43 y G48. Revertido; las 17 de `test_sin_codigo_en_linea.py` vuelven a `OK`.

### Suite y comandos

- `python manage.py test pedidos`: **1317 pruebas, `OK`, 2 omitidas.**
- `check` sin problemas; `makemigrations --check --dry-run` sin cambios.
- **`check --deploy` con la configuración de producción: no ejecutado.** Un hook bloqueó el comando que generaba la clave temporal, y con la clave local la configuración rechaza arrancar (correcto). No se buscó otro camino. Queda para el desarrollador (`despliegue.md`, 3.33 A).

### Playwright bloqueando (8001, usuario común, datos inventados)

Cabecera medida en la respuesta del acceso: la política de D9 completa, sin la de observación.

| Flujo | Qué se hizo | Infracciones y errores |
| :---- | :---------- | :--------------------- |
| F1 | Creación rápida de cliente y producto, agregar y quitar ítems, cambiar precio con Enter, negrita, lista, borrar formato, copiar y pegar, cambio de tema con texto, abono y guardar | 0 |
| F2 | Editar ese pedido: cargan cliente, ítem y texto; guardar | 0 |
| F3 | Cotización nueva, editar, PDF y convertir | 0 |
| F4 | Producto nuevo con descripción (3.000 da 3.570) y editar | 0 |
| F5 | Pago desde el pedido, desde el menú con buscador y edición; «Imprimir» en pedido y pago | 0 |
| F7 | Acceso, panel, Trabajo semanal, las dos estadísticas, listados, detalles, eliminaciones, PDF y 500 («Recargar») | 0 |

- **Anchos y modos:** los flujos con interacción, a 1280 en claro. La carga de pantallas, además, a 360 en claro y oscuro y a 1280 en oscuro (no todas en cada combinación): 0.
- **500:** la plantilla `500.html` en una ruta de muestra temporal. Las páginas técnicas de `DEBUG=True` se ven con sus estilos (Django las exime).
- **404 real:** no en el navegador; la cabecera la cubre la suite.
- **PDF (D11):** se ve completo en el visor de Edge, sin excepción. En esa respuesta el navegador mostró solo `frame-ancestors 'none'`; la prueba confirma que el servidor envía las diez directivas (que el visor la recorte es inferido).
- **«Ingresando…»:** el acceso funcionó; el texto del botón no se llegó a observar.

### `CSP_MODO` en el navegador

| Valor | Cabecera | Muestra con la marca de E5 |
| :---- | :------- | :------------------------- |
| sin definir | bloquea | los tres editores no la ejecutan; el control sin limpieza queda bloqueado |
| `observar` | solo `…-Report-Only` | editores no la ejecutan; el control la ejecuta y la anota |
| `apagar` | ninguna (`X-Frame-Options` sigue) | editores no la ejecutan; el control la ejecuta |
| `Observar` | bloquea | — |

La muestra usa los formularios reales con registros **en memoria** y una marca inofensiva; no se guardó nada.

- Con la política que bloquea, los mensajes de observación de Edge **no empiezan con `[Report Only]`**: dicen `Content Security Policy` y `report-only`, en nivel informativo. La guía de despliegue lo advierte.

## Migraciones

- Ninguna.

## Criterios de aceptación

- [x] La respuesta trae `Content-Security-Policy` con D9 y no la de observación.
- [x] Ninguna plantilla del navegador tiene código en línea (G40 a G43).
- [ ] F1 a F7 sin infracciones ni errores: F1 a F5 y F7 sí; **falta F6** (desarrollador).
- [x] Barras y gráficos con los mismos porcentajes (bloque A; bloqueando se ven sin errores).
- [ ] Imprimir, recargar, doble envío y bruto: imprimir, recargar y bruto sin errores; el botón desactivado durante el envío lo fija G48, no se observó.
- [x] El contenido guardado con código no se ejecuta al editar, también con `apagar`.
- [x] `observar` y `apagar` hacen lo que dicen, en local.
- [x] Suite en verde, `check` sin errores, sin migraciones.
- [ ] Producción: día 0 en dos etapas (desarrollador).

## Pendientes y riesgos

- **Del desarrollador:** F6 (superusuario y administrador), `check --deploy` de producción, réplica con datos reales, teléfono y el despliegue.
- **No verificado:** Safari, Firefox, el visor de PDF fuera de Edge, pegar desde Word, la cabecera en producción a través del proxy (S3).
- **Ya existía:** a 360 px el menú lateral tapa el contenido.
- Los datos de prueba del bloque B (un cliente, dos productos, dos pedidos, tres pagos y una cotización) se borraron desde la aplicación. Quedan los del bloque A.

## Commit sugerido

`Épica 8 - Iteración 08-08: la política de contenido pasa a bloquear, con CSP_MODO para observar o apagar; documenta el despliegue en dos etapas.`
