# Bitácora 14-08 · Descuadre entre la cantidad de los ítems y el total · etapa E

- **Fecha:** 2026-12-31
- **Iteración:** [14-08](../../10_epicas/epica-14-mantenimiento/iteracion-14-08-descuadre-cantidad-y-total.md)
- **Estado final:** En revisión. Sin desplegar; el despliegue (etapa F) es del desarrollador.

## Resumen

Corregida la segunda causa (medio peso al editar), recorridas las cuatro pantallas, actualizados los documentos y preparada la sección 3.46 de [despliegue.md](../../../docs/operacion/despliegue.md). No cambiaron servicios, vistas, modelos ni el script.

## Archivos

| Archivo | Cambio | Por qué |
| :------ | :----- | :------ |
| `static/js/index.js` | Al cargar para editar, recalcula cada subtotal con `Math.round(cantidad × precio_unitario)` | P1 = A: el servidor redondea el medio al par y la pantalla hacia arriba |
| `static/css/tailwind.css` | Compilado por el desarrollador (huella `1af25a9def04`) | `static/js/` es una de sus fuentes |
| `logica-de-negocio.md` | ITM-07, nota en ITM-05, índice y nota v1.7 | La regla de dos decimales no estaba escrita |
| `auditoria-tecnica.md`, `despliegue.md`, iteración, épica y registro | Cierre | |

La condición de lista vacía de la 14-09 no cambió.

## R27, antes y después (navegador, 0,25 × $17.850 guardado en $4.463)

| «Editar» propone | Pedido | Cotización |
| :--------------- | :----- | :--------- |
| Antes del cambio | $4.462 | $4.462 |
| Después | $4.463 | $4.463 |

## Recorrido (Edge, puerto 8001, `manzagrafica_e2e`, datos inventados)

Claro y oscuro, 360 × 800 y 1280 × 800.

| Pantalla | Aviso de decimales | Medio peso al editar | Aviso sin ítems (14-09) |
| :------- | :----------------- | :------------------- | :---------------------- |
| Nuevo pedido | Bien | No aplica | No aplica |
| Editar pedido | Bien | $4.463 | Bien |
| Nueva cotización | Bien | No aplica | No aplica |
| Editar cotización | Bien | $4.463 | Bien |

- Sin desborde horizontal en ninguna combinación y los avisos caben en la pantalla.
- En oscuro, contraste del aviso: título 16,36:1, texto 6,99:1 y botón 12,58:1.
- Consola sin errores ni advertencias. No se guardó nada; los datos se borraron y el servidor quedó apagado (`curl`: `000`). Capturas en `.playwright-mcp/`.

## Verificación

| Comprobación | Resultado (2026-12-31) |
| :----------- | :--------------------- |
| `python scripts/compilar_css.py` (desarrollador) | 79.985 bytes, huella `1af25a9def04` |
| `python manage.py test pedidos` | 1.656 pruebas, **OK**, 2 omitidas, 1.691 s |
| `python manage.py check` | Sin problemas |
| `makemigrations --check --dry-run` | Sin cambios |
| `check --deploy` con `DEBUG=False` y la variable de producción apagada | `W004`, `W008`, `W009`, `W012` y `W016`: las cinco esperadas en local (`despliegue.md`, sección 2) |

## No verificado

- Un celular real y la escritura con coma: queda como paso del día 0.
- `check --deploy` con `SEGURIDAD_PRODUCCION=True` (solo `W005` y `W021`): un hook del agente bloqueó la línea que generaba la clave temporal. Lo corre el desarrollador antes de etiquetar.

## Migraciones

- Ninguna.

## Pendientes y riesgos

- **Registros ya descuadrados:** siguen cambiando de total si se guarda su edición.
- **Medio peso ya guardado con el redondeo del servidor:** al editarlo, la pantalla propone $1 distinto por línea (previsto en el diseño; el conteo no los separa).
- **Observado, sin cambiar:** si después del aviso queda `1.005` escrito en «Cant.» y se pulsa guardar, el navegador detiene el envío con su propio globo sobre ese campo (`step="0.01"`) antes que cualquier otro aviso, incluido el de «sin ítems». Se sale corrigiendo la cantidad o quitando el producto elegido.
- **Pendiente, sin arreglar** (decisión del desarrollador): el «Valor Total» de «Pagos del Pedido» cuando falla un ítem.
