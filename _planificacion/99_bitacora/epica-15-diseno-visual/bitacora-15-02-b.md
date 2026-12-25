# Bitácora 15-02 (etapa B) · Piezas comunes y encabezado único

- **Fecha:** 2026-12-25
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** `En revisión`. En `f4a6917`; sin etiqueta ni despliegue. Texto anterior: Sin commit, etiqueta ni despliegue.

## Resumen

Parciales comunes con los tokens de la 15-01, encabezado igual en cada pantalla con un solo `<h1>`, aviso de error alineado y con título en el ítem fallido, y menú abierto en su sección en detalles, ediciones y confirmaciones. Un solo despliegue para las etapas A y B (`v15.2-navegacion`).

## Paso 0

- `main` limpio; commit base `41c3a0a`.
- **Suite antes:** 1.362 pruebas, `OK` (2 omitidas).
- **Peso antes:** `tailwind.css` 90.751 B, `index.css` 12.528 B, `index.js` 50.699 B.
- **Capturas antes** (no versionadas): listado, detalle, confirmación y aviso.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `templates/partials/_encabezado_pagina.html`, `_boton.html`, `_boton_icono.html`, `_estado.html`, `_campo_formulario.html` | Nuevos |
| `pedidos/templatetags/componentes.py` | Nuevo: etiqueta `{% encabezado_pagina %}`, sección del menú según la ruta y filtros de primera frase |
| `templates/partials/_mensajes.html` | Ícono alineado con la primera línea; título y detalle para el ítem fallido |
| `templates/partials/_nav.html` | Sección abierta por ruta; botones de ícono con `_boton_icono.html` |
| `static/js/index.js` | Si no hay enlace activo, abre la sección marcada |
| 21 plantillas de panel, listados, formularios, detalles, estadísticas y base de datos | Encabezado con la etiqueta común; mismos textos, acciones y formularios |
| 6 confirmaciones y duplicado, y `templates/registration/login.html` | `<h2>` pasa a `<h1>`, con las mismas clases |
| `pedido_form.html`, `cotizacion_form.html` | `relative` en la tarjeta de detalle (ver Decisiones) |
| `pedidos/views/pedidos.py`, `cotizaciones.py` | El aviso de ítem fallido lleva `extra_tags='con_titulo'` |
| `frontend/entrada.css` | Clase `.tarjeta` |
| `static/css/tailwind.css` | Compilado por el desarrollador (huella `049240611050`) |
| `pedidos/tests/test_componentes.py` | Pruebas nuevas |
| `pedidos/tests/` (`ayudas.py`, `test_pedidos.py`, `test_contrato_error.py`, `test_fronteras_transaccionales.py`, `test_cantidades_items.py`, `test_plantillas_y_estaticos.py`) | Ajustes (ver Desvíos) |
| `_planificacion/` | Iteraciones 15-02 y 15-08, definición de la épica, auditoría, registro y esta bitácora |

## Verificación

- **Pruebas primero:** `test_componentes` antes de implementar: 22 pruebas, 59 fallos y 12 errores. `EncabezadosDeSiempreTests` (textos y acciones) pasaba antes del cambio y sigue pasando.
- Pruebas: `python manage.py test pedidos` → 1.384 pruebas, `OK` (2 omitidas); 22 más que antes.
- `check`: sin problemas. `makemigrations --check --dry-run`: `No changes detected`.
- **Pesos:** `tailwind.css` 90.751 → 91.554 B (+803); `index.js` 50.699 → 50.905 B (+206); `index.css` sin cambios.
- **Consultas:** no se midieron aparte. Las plantillas tocadas no leen nada nuevo de la base.

### Pantallas (el agente, Playwright MCP contra `manzagrafica_e2e`, sin capturas versionadas)

| Qué | Resultado |
| :-- | :-------- |
| 360 px, 31 direcciones (panel, listados, altas, detalles, ediciones, confirmaciones, conversión, estadísticas de pedidos y pagos, trabajo semanal) | Sin desplazamiento horizontal de página, un solo `<h1>` y sección del menú abierta (el panel no tiene) |
| 768 y 1280 px, claro, por muestra | Sin desplazamiento horizontal (detalles, trabajo semanal, estadísticas de pagos, panel y listado) |
| `aria-current` | Solo en las pantallas que tienen enlace en el menú |
| Oscuro a 360 px | Recorrido de las 31 direcciones; aviso de error y menú abierto revisados a la vista |
| Teclado | `Enter` abre el menú con el foco en «Cerrar el menú»; `Escape` lo cierra y el foco vuelve a «Abrir el menú»; contorno de 2 px; después sigue la acción del encabezado |
| Aviso de error (error de servidor provocado con datos inventados) | Centro del ícono a 0,5 px del centro de la primera línea; primera frase en negrita y el resto debajo, con las mismas palabras |
| Acceso y cierre de sesión | Un solo `<h1>`, sin desplazamiento; el botón de ícono cierra la sesión |
| Consola | 0 errores y 0 avisos en las cargas revisadas al final. El registro acumulado del navegador trae un aviso de acordeones cuyo texto ya no existe en `index.js` |

**Defecto corregido al revisar:** a 360 px, en el alta y la edición de pedidos, la barra amarilla de la tarjeta de detalle se iba al borde de la pantalla. Se veía desde la etapa A (la tarjeta no tenía `relative`).

## Migraciones

Ninguna.

## Criterios de aceptación

Ver la iteración: evidencia y salvedades por criterio.

## Decisiones y desvíos

- **Guardia G7 (parciales sin uso):** ahora admite una lista de parciales que todavía no usa ninguna pantalla (`_boton`, `_estado`, `_campo_formulario`), con la iteración que los usará, y falla si alguno se usa y sigue en la lista. También cuenta como uso la etiqueta `{% encabezado_pagina %}`. **Cambia lo que comprueba la guardia**, no solo dónde busca.
- En las pruebas del ítem fallido, `assertContains` pasa a `assertAviso`: busca el mismo texto completo dentro de la caja `role="alert"`, porque ahora va en dos párrafos.
- El encabezado se usa con una etiqueta propia y no con `{% include %}`: la bajada y las acciones llevan marcado y formularios.
- Las confirmaciones, el duplicado y el acceso no usan `_encabezado_pagina.html`: su título está dentro de la tarjeta y moverlo sería rediseñar la pantalla (15-03 y 15-09).
- `.tarjeta` es una clase nueva (no `.card`, que usa el CSS de impresión); ninguna pantalla la usa todavía.
- En «Restaurar BD» la bajada deja de ir centrada en el celular, y todos los encabezados quedan con el mismo margen inferior.

## Pendientes y riesgos

- **No visto:** las tres pantallas de la base de datos (solo superusuario; el hook bloqueó el script del superusuario temporal de `pruebas.md` 11.9 y no se reintentó), las páginas 404 y 500 (no se ven con `DEBUG`), teléfono real, Safari, Firefox, lector de pantalla, PDF, impresora y datos reales. A 768 y 1280 px solo hubo muestra.
- En la base inventada quedan datos de la revisión, entre ellos un pedido sin ítems del primer intento de provocar el error.
- Encontrado y no corregido (fuera de alcance): el detalle de un pago muestra la fecha como «23 23-03 diciembre» (`d de F` sin escapar «de»). Propuesta en el registro para la 15-08.
- Los errores de formulario dentro de pedidos y cotizaciones conservan su estilo anterior: AUD-05-006 es solo el aviso común. Propuesta para la 15-09.

## Commit sugerido

`Épica 15 - Iteración 15-02: piezas comunes, encabezado único por pantalla, aviso de error alineado y sección del menú abierta (etapa B).`

## Anotación del 2026-12-25 · Preparación del despliegue

- La etapa B quedó en `f4a6917`, igual a `origin/main` al preparar [consola].
- Preparado, solo en documentos, el despliegue `v15.2-navegacion` (etapas A y B): [`despliegue.md`, 3.36](../../../docs/operacion/despliegue.md), y su fila pendiente en la sección 5. Retroceso: `v15.1-sistema-visual`.
- **Requisitos [consola]:** entre `v15.1-sistema-visual` y `f4a6917` no cambian `requirements.txt` ni `pedidos/migrations/`; en `static/` cambian `index.js`, `tailwind.css`, `menu.svg` y `logout.svg` (con `collectstatic`).
- No se ejecutó la suite de nuevo, no se creó ninguna etiqueta ni se desplegó. La iteración sigue `En revisión`.
