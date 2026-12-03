# Evidencia 05-07 · Tiempo del PDF de cotización

- **Iteración:** [iteracion-05-07](../iteracion-05-07-tiempo-del-pdf-de-cotizacion.md) · **Hallazgo:** AUD-05-033
- **Estado:** parte A **hecha** (2026-12-01, agente, réplica local); parte B ~~opcional, pendiente~~ **hecha** (2026-12-01, desarrollador, producción).
- **Rótulos:** [local] salida del script corrido por el agente contra la réplica en Docker; [consola] cifra entregada por el desarrollador desde producción; [cálculo] división del agente; [inferido] conclusión del agente.

## Límite de esta medición

La réplica **no reproduce la CPU ni el arranque de PythonAnywhere** (producción: mediana 5,0 s, máximo 12,2 s, n = 15 [consola, AUD-05-033]). De aquí sirven **las proporciones** entre partes, no los milisegundos absolutos.

## Parte A · réplica [local]

Script `../../../../scripts/diagnostico/tiempo_pdf_cotizacion.py` (solo lectura, transacción que se deshace, se niega con otra base). Django 6.0.1, MySQL 8.0.46. 7 corridas por cotización; se descartan la 1 y la 2; mediana y máximo de la 3 a la 7. Las cotizaciones se identifican solo por id y número de ítems.

**Importación de WeasyPrint** (primera vez en el proceso): **709 ms** [local] (en una corrida anterior del mismo script, 880 ms [local]).

### Cotización id 3 · más ítems (5) · vista 10 consultas, partes 8 · PDF 29.377 bytes

| Parte | Mediana (ms) | Máximo (ms) | % de la vista (mediana) |
| :---- | -----------: | ----------: | ----------------------: |
| Consultas a la base | 9,0 | 11,0 | 2 % |
| Render de la plantilla | 5,8 | 9,1 | 1 % |
| Generación del PDF (`write_pdf`) | **421,2** | 593,5 | **83 %** |
| Suma de las partes | 433,3 | 613,6 | 85 % |
| Vista completa | 510,4 | 639,5 | 100 % |

Corridas descartadas (vista): 916 y 635 ms.

### Cotización id 4 · menos ítems (1) · vista 6 consultas, partes 4 · PDF 26.642 bytes

| Parte | Mediana (ms) | Máximo (ms) | % de la vista (mediana) |
| :---- | -----------: | ----------: | ----------------------: |
| Consultas a la base | 5,0 | 5,0 | 1 % |
| Render de la plantilla | 2,6 | 3,6 | 1 % |
| Generación del PDF (`write_pdf`) | **373,1** | 396,2 | **94 %** |
| Suma de las partes | 380,7 | 403,0 | 96 % |
| Vista completa | 395,7 | 460,7 | 100 % |

Corridas descartadas (vista): 394 y 389 ms.

## Lectura

- **La generación del PDF es casi todo el tiempo** (83 % y 94 %) [cálculo]. Consultas y render juntos no pasan del 3 % [cálculo]. **Ninguna parte distinta de `write_pdf()` llega al 20 %**: se cumple la hipótesis «costo de WeasyPrint» y **no hay causa corregible** en la vista.
- **«Vista − suma de partes»** (≈ 15 a 77 ms) es el cliente de pruebas, el middleware, la sesión y armar la respuesta [inferido]; las 2 consultas extra de la vista son de la sesión y el usuario [inferido].
- **Consultas por ítem:** 4 con 1 ítem y 8 con 5 ítems → **+1 por ítem** [cálculo], por `item.producto` en la plantilla (`cotizacion_pdf.html:294-299`, sin `select_related`) [código]. Es el mismo patrón que AUD-05-036 y cuesta ≈ 1 ms por ítem [cálculo]: **no justifica una iteración propia**. Se anota como observación.
- **Importación de WeasyPrint:** 709 ms en local, del mismo orden que una generación completa [local]. En producción la paga la primera descarga tras cada arranque (00-06 la difirió a propósito) [inferido].
- **Producción 10 veces más lenta** (5,0 s frente a 0,4–0,5 s) [cálculo]: con estos datos **no se sabe** cuánto es CPU más lenta, cuánto importación tras arranque y cuánto espera en cola del único worker [inferido]. Por eso la parte B.

## Parte B · producción (hecha el 2026-12-01, desarrollador; registros desde el 2026-11-01)

**Estado:** ~~Pendiente~~ **informada** [consola]. El agente no vio la salida cruda.

**Ruta:** las 15 descargas son una sola, `/cotizaciones/N/pdf/` [consola]. Recalculado: mediana **5,03 s**, máximo **12,21 s**, 12 sobre 2 s, igual que AUD-05-033 [consola].

**Método de agrupación [consola]:** la hora del banner de uWSGI y la de `access.log` están en UTC; el prefijo de `server.log` está en hora de Chile (banner − 3 h en noviembre). Con la hora UTC se ubicó cada descarga respecto del último `Starting uWSGI`:

- **Primera petición tras un arranque** (ninguna otra petición entre el arranque y la descarga): **0 de 15**.
- **Primera descarga de PDF del proceso** (puede haber otras peticiones antes): **9 de 15**, entre 2 min y ≈ 57 h después del arranque.
- **En caliente** (ya hubo un PDF en ese proceso): **6 de 15**.

| # | Fecha UTC | Tiempo (s) | Grupo |
| -: | :-------- | ---------: | :---- |
| 1 | No informada | 3,351 | Primera del proceso |
| 2 | No informada | 5,026 | Primera del proceso |
| 3 | No informada | 5,710 | Primera del proceso |
| 4 | No informada | 5,749 | Primera del proceso |
| 5 | No informada | 6,297 | Primera del proceso |
| 6 | No informada | 6,401 | Primera del proceso |
| 7 | No informada | 6,809 | Primera del proceso |
| 8 | No informada | 7,931 | Primera del proceso |
| 9 | No informada | 12,210 | Primera del proceso |
| 10 | No informada | 0,947 | En caliente |
| 11 | No informada | 1,051 | En caliente |
| 12 | No informada | 1,261 | En caliente |
| 13 | No informada | 2,376 | En caliente |
| 14 | No informada | 2,383 | En caliente |
| 15 | No informada | 2,506 | En caliente |

Ordenadas por tiempo dentro de cada grupo, no por fecha: **las fechas no se entregaron** y no se inventan.

| Grupo | n | Mediana | Rango | Sobre 2 s | Fuente |
| :---- | -: | ------: | :---- | --------: | :----- |
| Primera descarga del proceso | 9 | **6,30 s** | 3,35 a 12,21 s | 9 | [consola] |
| En caliente | 6 | **1,82 s** | 0,95 a 2,51 s | 3 (por poco) | [consola] |
| Diferencia de medianas | — | ≈ 4,5 s | — | — | [cálculo] |
| En caliente frente a la réplica (≈ 0,4 a 0,5 s) | — | ≈ 4 veces | — | — | [cálculo] |

**Lectura [inferido, no comprobado]:** la primera descarga de PDF de cada proceso cuesta ≈ 4,5 s más que las siguientes, compatible con la importación diferida de WeasyPrint (709 ms en local, que en el núcleo del plan gratuito puede valer varias veces eso) más otros costos de primera vez (caché de fuentes u otros) que esta medición **no separa**. Las descargas en caliente son ≈ 4 veces la réplica, compatible con una CPU más lenta. **No es el arranque en frío:** ninguna descarga fue la primera petición tras un arranque.

**Límites:** n = 9 y 6 sirven para acotar, no para fijar cifras. Los registros rotados `.6` y `.7` no existen en la numeración; como las 15 coinciden con el n de AUD-05-033, probablemente no falta ninguna [inferido]. Ventana desde el 2026-11-01.

### Qué se pidió (texto original)

Qué traer, solo conteos y tiempos (sin ids de cotización ni cadenas de consulta):

1. La **ruta exacta** de las 15 descargas (`/cotizaciones/N/pdf/`, normalizada).
2. De esas descargas, **cuántas fueron la primera petición tras un `Starting uWSGI`** (método de `../../../../docs/operacion/arranque-en-frio.md`) y la mediana de cada grupo (primera tras arranque / en caliente).

Si las descargas «en caliente» siguen sobre 2 s, el costo es CPU de WeasyPrint en el plan gratuito y solo se baja con una iteración aparte (D5) que cambie cómo se genera el PDF, con RDA.
