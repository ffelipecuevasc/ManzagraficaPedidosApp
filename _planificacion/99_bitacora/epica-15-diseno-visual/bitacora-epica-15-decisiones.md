# Bitácora · Épica 15 · Decisiones (2026-12-24)

- **Fecha:** 2026-12-24 (hora de Chile)
- **Agente:** Claude Code (Sonnet 5.6)
- **Estado final:** En revisión (la documentación). Las iteraciones 15-01 a 15-10 siguen `Pendientes`, sin ejecutar.
- **Alcance:** solo documentos. Sin código, plantillas, estáticos, pruebas, configuración, commit ni etiqueta. Nada en producción.
- **Commit base:** `dc5d435`, en `main`, sin cambios pendientes al empezar.
- **Marcas de origen:** [dicho] y [verificado en el código].

## Resumen

Se registran tres decisiones del desarrollador: el color de advertencia, el destino de los pendientes sin iteración y el cierre de AUD-05-003. No se creó una RDA, por decisión del desarrollador.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `10_epicas/epica-15-diseno-visual/definicion-epica-15.md` | Tres «Decisiones de la épica» y una nota nueva |
| `…/iteracion-15-01-sistema-de-diseno.md` | Tareas 10 y 11, excepción en «Qué no cambia», un criterio ampliado y dos nuevos |
| `…/iteracion-15-04-panel-de-control.md` | Tareas 8 y 9, dos criterios |
| `…/iteracion-15-08-listados-detalles-y-estadisticas.md` | Bloque D, precisión en «Qué no cambia», tres criterios |
| `…/iteracion-15-09-formularios-y-confirmaciones.md` | Tareas 10 a 12, cuatro criterios |
| `…/iteracion-15-10-revision-final.md` | Tarea 9, un criterio |
| `00_producto/auditoria-tecnica.md` | Estado de AUD-05-003 y nota fechada |
| `00_producto/registro-pendientes.md` | Sección 0, enlaces en la tabla de la Épica 15, una fila de seguimiento (sección 4) y el historial |
| `99_bitacora/epica-15-diseno-visual/bitacora-epica-15-decisiones.md` | Esta bitácora |

## Decisiones tomadas [dicho]

1. **Color de advertencia.** En la 15-01 solo el aviso de descuento (`static/js/index.js`) pasa de `amber` al token `urgente`, como excepción escrita a «las pantallas se ven igual». El panel cambia en la 15-04, el detalle de pago en la 15-08 y la confirmación de eliminar pedido en la 15-09. La fila «Advertencia» de `DESIGN.md` se ajusta cuando el desarrollador aplique la propuesta.
2. **Destino de los pendientes.** 15-01: foco azul en modo oscuro. 15-04: panel a 360 px. 15-08: paginación bajo 640 px y etiqueta «Pagination». 15-09: formularios y campo de precio a 360 px, y listas del editor. 15-10: Safari, Firefox, teléfono real y lector de pantalla.
3. **AUD-05-003 resuelto** por las fuentes propias de la 08-06.

## Verificación

- `git grep -n "assets/fonts" -- . ":(exclude)_planificacion" ":(exclude).env*"`: sin resultados.
- `git log --all -S"assets/fonts"` fuera de `_planificacion/`: sin resultados. La cadena no ha estado en el código versionado, así que la búsqueda no explica de dónde salían las peticiones del 2026-11-04.
- **No se probó en local con `DEBUG=False`** ni se revisó en producción.
- Los `amber` de las plantillas y scripts están en `static/js/index.js`, `pedidos/templates/pedidos/panel/dashboard.html`, `pedidos/templates/pedidos/pagos/pago_detail.html` y `pedidos/templates/pedidos/pedidos/pedido_confirm_delete.html` [verificado en el código].
- Pruebas: no se ejecutaron (solo cambian documentos).
- Revisión de pantallas: no corresponde.

## Migraciones

- Ninguna.

## Criterios de aceptación

No se cumple ninguno: no se ejecutó ninguna iteración. Los criterios nuevos quedan sin marcar.

## Pendientes y riesgos

- `propuesta-design.md` no trae texto para la fila «Advertencia» de `DESIGN.md`. La tarea 10 de la 15-01 pide incluirlo al entregar la propuesta; el archivo no se cambió ahora.
- Precisiones que puso el agente para que los criterios se puedan medir, sujetas a revisión del desarrollador: un precio de siete cifras como caso de prueba (15-09) y las pantallas mínimas de la prueba en otros navegadores (15-10).

## Commit sugerido

`Épica 15 - Iteración 15-01: registra las decisiones de color de advertencia, destino de pendientes y cierre de AUD-05-003; solo documentos.`
