# Bitácora 14-08 · Descuadre entre la cantidad de los ítems y el total · etapa B

- **Fecha:** 2026-12-31
- **Iteración:** [14-08](../../10_epicas/epica-14-mantenimiento/iteracion-14-08-descuadre-cantidad-y-total.md)
- **Estado final:** En curso: etapa B escrita; las regresiones fallan a propósito. Falta la etapa C.

## Resumen

Regresiones R24 a R26 escritas y fallando, y R27 reproducida en el navegador. No cambió el código de la aplicación, los estáticos ni el script del conteo. La corrida del conteo quedó en [bitacora-14-08](bitacora-14-08.md).

## Archivos

| Archivo | Cambio |
| :------ | :----- |
| `pedidos/tests/test_cantidades_items.py` | Resultado `RECHAZO`; 13 filas y los 3 casos de más de diez cifras pasan a rechazo (R24); caso `-1.005`; resguardo de `1.50`, `1.000` y `"2.50"` |
| `pedidos/tests/test_cantidades_decimales.py` | Nuevo: R25, R26 y el resguardo de editar ítems ya guardados |
| `pedidos/tests/ayudas.py` | `TEXTO_DEMASIADOS_DECIMALES` |
| `_planificacion/` | Conteo, estado de la 14-08, definición de la épica, registro y nota en la auditoría (AUD-05-039) |

## Cambio deliberado en `test_cantidades_items.py` (D2)

La tabla conserva sus 61 filas. Cada fila cambiada anota en un comentario lo que guardaba antes:

| Fila | Antes guardaba |
| :--- | :------------- |
| número 1.125, 2.675, 0.005, 0.004, 0.015 | 1.13, 2.68, 0.01, 0.00, 0.02 |
| número 0.285, 1.005, 1e-3, 12345678.904, 8.325 | 0.29, 1.01, 0.00, 12345678.90, 8.33 |
| texto "1.125", "2.675", "0.004" | 1.13, 2.68, 0.00 |

Los 3 casos de más de diez cifras guardaban 1234567.89, 1234567.89 y 3162465.90. Su prueba cambió de nombre, porque ya no comprueba un redondeo.

El docstring de `services/items.py` todavía dice que la tabla está «sin editar»: se corrige en la etapa C, que es la que toca ese archivo.

## Fallas esperadas

| Regresión | Prueba | Fallas | Causa |
| :-------- | :----- | -----: | :---- |
| R24 | `CantidadDeUnItemTests`, las cuatro puertas | 52 | `302 != 200`: guarda y redirige sin avisar (13 filas × 4) |
| R24 | `test_r24_mas_de_dos_decimales_..._diez_cifras` | 3 | `302 != 200` |
| R24 (P3) | `test_r24_un_negativo_con_tres_decimales_...` | 4 | `302 != 200`, una por puerta |
| R25 | `AvisoDelServidorTests`, crear y editar pedido y cotización | 4 | `302 != 200` |
| R26 | `test_r26_agregar_revisa_los_decimales_...` | 1 | `index.js` no tiene la revisión |
| **Total** | | **64** | |

Pasan, como deben: los resguardos, R28 a R31 (14-09) y `test_servicios_items` sin cambios.

## En el navegador (Edge, puerto 8001, `manzagrafica_e2e`, 1280 × 800, modo claro)

| Regresión | Qué se hizo | Resultado hoy |
| :-------- | :---------- | :------------ |
| R27, pedido | 0,25 × $17.850, «Agregar», guardar y abrir «Editar» | Se guarda en **$4.463**; «Editar» propone **$4.462** |
| R27, cotización | Lo mismo | Igual: $4.463 y $4.462 |
| R26, cotización | «Agregar» con `1.005` | Se agrega sin aviso, por $17.939 |

No se guardó ninguna edición. Consola sin errores ni advertencias. Los datos inventados y su evento se borraron y el servidor quedó apagado (`curl`: `000`). La captura queda en `.playwright-mcp/`, fuera del repositorio.

## Verificación

| Comprobación | Resultado (2026-12-31) |
| :----------- | :--------------------- |
| `python manage.py test pedidos` | 1.656 pruebas (1.648 más 8 nuevas), **64 fallas esperadas**, 0 errores, 2 omitidas, 1.438 s |
| `python manage.py check` | Sin problemas |
| `makemigrations --check --dry-run` | Sin cambios |

Las 64 fallas son las de la tabla de arriba: 63 por `302 != 200` y 1 por R26. No hay ninguna otra.

## No verificado

- El aviso de R25 en el navegador: todavía no existe.
- R26 en «Nuevo pedido» y en las dos ediciones: el manejador de «Agregar» es uno solo, pero solo se probó en «Nueva cotización».
- Celular (360 px) y modo oscuro: corresponden a la etapa E.

## Migraciones

- Ninguna.

## Pendientes y riesgos

- **La suite queda en rojo a propósito** hasta las etapas C y D. No conviene etiquetar ni desplegar desde este commit.
- El registro de la categoría 5 sigue descuadrado por decisión: guardar una edición suya le cambiaría el total.
