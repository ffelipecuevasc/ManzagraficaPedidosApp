# Bitácora 14-08 · Descuadre entre la cantidad de los ítems y el total · etapa D

- **Fecha:** 2026-12-31
- **Iteración:** [14-08](../../10_epicas/epica-14-mantenimiento/iteracion-14-08-descuadre-cantidad-y-total.md)
- **Estado final:** En curso: etapa D completa. **No es desplegable hasta cerrar la etapa E** (medio peso).

## Resumen

«Agregar» avisa y no agrega una cantidad con más de dos decimales (D1), en pedidos y cotizaciones, nuevos y al editar. No cambiaron servicios, vistas, modelos, pruebas ni el script.

## Archivos

| Archivo | Cambio | Por qué |
| :------ | :----- | :------ |
| `static/js/index.js` | Revisión en `btnAgregar`, después de «Unitario» y antes de `items.push` | Es el único camino para sumar un ítem; Enter usa el mismo botón |
| `static/css/tailwind.css` | Compilado por el desarrollador (solo cambia la huella) | `static/js/` es una de sus fuentes |

- `Number(cantidad.toFixed(2)) !== cantidad` compara el valor: `1.50` y `1.000` pasan; `1.005` no.
- El `return` sale antes de `ocultarBloqueDetalle`, así que producto, precio y cantidad quedan escritos.
- El aviso usa el modal que ya existía, con un texto fijo.

## Verificación

| Comprobación | Resultado (2026-12-31) |
| :----------- | :--------------------- |
| `python scripts/compilar_css.py` (desarrollador) | 79.985 bytes, huella `7f9cb1fb0dad` |
| `python manage.py test pedidos` | 1.656 pruebas, **OK**, 2 omitidas, 2.069 s. R26 pasa |
| `python manage.py check` | Sin problemas |
| `makemigrations --check --dry-run` | Sin cambios |

## En el navegador (Edge, puerto 8001, `manzagrafica_e2e`, datos inventados, 1280 × 800, modo claro)

Producto por m² de $17.850.

| Pantalla | `1.005` con el botón | `1.005` con Enter | `1.5` |
| :------- | :------------------- | :---------------- | :---- |
| Nuevo pedido | Avisa; total $0; todo sigue escrito | Igual | Agrega (con Enter): $26.775 |
| Editar pedido | Avisa; total $17.850; 1 fila | Igual | Agrega (con el botón): $44.625 |
| Nueva cotización | Avisa; total $0 | Igual | Agrega (con Enter): $26.775 |
| Editar cotización | Avisa; total $17.850 | Igual | Agrega (con el botón): $44.625 |

- En «Editar pedido» se agregó además `1.000` y se guardó: quedaron 1.00, 1.50 y 1.00, total $62.475.
- El modal se revisó también a 360 px en «Nuevo pedido»: se lee completo. El foco queda en «Entendido».
- Consola sin errores ni advertencias.

Los datos y su evento se borraron y el servidor quedó apagado (`curl`: `000`). Las capturas quedan en `.playwright-mcp/`.

## No verificado

- Modo oscuro y el recorrido completo a 360 px: etapa E.
- Un teclado de celular real (coma decimal).

## Migraciones

- Ninguna.

## Pendientes y riesgos

- **No es desplegable hasta la etapa E:** al editar, una línea de medio peso precargada sigue proponiendo $1 distinto (R27).
- **Pendiente, sin arreglar** (decisión del desarrollador, 2026-12-31): al fallar un ítem editando un pedido, «Pagos del Pedido» muestra un «Valor Total» que no se guardó. Visto en el código, no reproducido.
- El registro de la categoría 5 sigue descuadrado por decisión: guardar una edición suya le cambiaría el total.
