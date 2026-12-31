# Bitácora 14-08 · Descuadre entre la cantidad de los ítems y el total · etapa C

- **Fecha:** 2026-12-31
- **Iteración:** [14-08](../../10_epicas/epica-14-mantenimiento/iteracion-14-08-descuadre-cantidad-y-total.md)
- **Estado final:** En curso: etapa C completa; `main` sigue en rojo (R26) y **no es desplegable**. Falta la etapa D.

## Resumen

El servidor rechaza una cantidad con más de dos decimales en las cuatro puertas (D2). No cambiaron estáticos, plantillas, modelos ni el script.

## Archivos

| Archivo | Cambio | Por qué |
| :------ | :----- | :------ |
| `pedidos/services/items.py` | `DemasiadosDecimales`, `tiene_mas_de_dos_decimales`, comprobación en `_lineas` y docstring | `_lineas` es el paso común de las cuatro puertas; el docstring decía que la tabla estaba «sin editar» |
| `pedidos/views/comun.py` | `TEXTO_DEMASIADOS_DECIMALES` y `_avisar_demasiados_decimales` | Un solo lugar para el texto y el registro |
| `pedidos/views/pedidos.py` y `cotizaciones.py` | Un `except` en cada una de las cuatro vistas, antes de `ERRORES_DE_ITEM` | Es subclase de `ValueError`: después no se alcanzaría y saldría el aviso genérico |
| `pedidos/tests/ayudas.py` | Espacio que faltaba en `TEXTO_FORMULARIO_VENCIDO =` | Estilo |

## Decisiones de implementación

- **El valor, no el texto.** `tiene_mas_de_dos_decimales` mira los dígitos con `as_tuple`: sin `float` (que no representa 1,005) ni `quantize` (que con valores enormes lanza una excepción fuera de `ERRORES_DE_ITEM`). Los no finitos quedan fuera: ITM-05 no cambia.
- **El nombre del producto no va en el mensaje de la excepción**, solo en un atributo, para que no llegue a los registros.
- **`pedido.refresh_from_db()` al editar pedido.** «Pagos del Pedido» lee `valor_venta` del objeto en memoria, que ya tenía el monto rechazado. Los campos del formulario siguen con lo que escribió la persona. No está en el diseño ni lo cubre una prueba: se comprobó en el navegador.

## Verificación

| Comprobación | Resultado (2026-12-31) |
| :----------- | :--------------------- |
| `python manage.py test pedidos` | 1.656 pruebas, **1 falla esperada** (R26), 0 errores, 2 omitidas, 1.959 s |
| `python manage.py check` | Sin problemas |
| `makemigrations --check --dry-run` | Sin cambios |

Regresiones: en la etapa B fallaban 64; ahora pasan 63 (R24 y R25) y queda R26. Los resguardos, R28 a R31 y `test_servicios_items` pasan sin cambios.

## En el navegador (Edge, puerto 8001, `manzagrafica_e2e`, datos inventados, modo claro)

La pantalla todavía deja agregar `1.005` (etapa D), así que el rechazo del servidor se provocó desde la interfaz.

| Qué se hizo | Resultado |
| :---------- | :-------- |
| «Nuevo pedido» con `1.005`, 1280 px | Aviso con el producto; cliente, resumen, fecha y lista siguen en pantalla |
| El mismo aviso a 360 px | Se lee completo; sin desborde horizontal (360 de 360) |
| Quitar la línea, agregar `0,25` y crear | Se guarda |
| «Editar» y agregar `1.005`, 1280 px | Aviso; las dos líneas siguen; «Valor Total» de los pagos muestra lo guardado ($4.463) y no lo rechazado |
| Registro del servidor | Dos líneas `INFO`, sin nombres ni contenido |

Consola sin errores ni advertencias. La base conservó la línea de 0,25 y $4.463. Los datos y su evento se borraron y el servidor quedó apagado (`curl`: `000`). Las capturas quedan en `.playwright-mcp/`.

## No verificado

- El aviso en las dos pantallas de cotización, en el navegador: las cubren las pruebas R24 y R25.
- Modo oscuro: corresponde a la etapa E.

## Migraciones

- Ninguna.

## Pendientes y riesgos

- **`main` no es desplegable:** falta el aviso de la pantalla (R26).
- **Propuesta, sin hacer:** al editar un pedido, si falla un ítem (`ERRORES_DE_ITEM`), «Pagos del Pedido» muestra el «Valor Total» que no se guardó. Es anterior a esta iteración; se leyó en el código, no se reprodujo.
- El registro de la categoría 5 sigue descuadrado por decisión: guardar una edición suya le cambiaría el total.
