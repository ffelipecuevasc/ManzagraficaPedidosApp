# Evidencia 05-07 · Tiempo del PDF de cotización

- **Iteración:** [iteracion-05-07](iteracion-05-07-tiempo-del-pdf-de-cotizacion.md) · **Hallazgo:** AUD-05-033
- **Estado:** parte A **hecha** (2026-12-01, agente, réplica local); parte B **opcional, pendiente** (desarrollador, producción).
- **Rótulos:** [local] salida del script corrido por el agente contra la réplica en Docker; [consola] cifra entregada por el desarrollador desde producción; [cálculo] división del agente; [inferido] conclusión del agente.

## Límite de esta medición

La réplica **no reproduce la CPU ni el arranque de PythonAnywhere** (producción: mediana 5,0 s, máximo 12,2 s, n = 15 [consola, AUD-05-033]). De aquí sirven **las proporciones** entre partes, no los milisegundos absolutos.

## Parte A · réplica [local]

Script `scripts/diagnostico/tiempo_pdf_cotizacion.py` (solo lectura, transacción que se deshace, se niega con otra base). Django 6.0.1, MySQL 8.0.46. 7 corridas por cotización; se descartan la 1 y la 2; mediana y máximo de la 3 a la 7. Las cotizaciones se identifican solo por id y número de ítems.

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

## Parte B · producción (opcional, desarrollador, a demanda, RDA-021)

Pendiente. Qué traer, solo conteos y tiempos (sin ids de cotización ni cadenas de consulta):

1. La **ruta exacta** de las 15 descargas (`/cotizaciones/N/pdf/`, normalizada).
2. De esas descargas, **cuántas fueron la primera petición tras un `Starting uWSGI`** (método de `docs/operacion/arranque-en-frio.md`) y la mediana de cada grupo (primera tras arranque / en caliente).

Si las descargas «en caliente» siguen sobre 2 s, el costo es CPU de WeasyPrint en el plan gratuito y solo se baja con una iteración aparte (D5) que cambie cómo se genera el PDF, con RDA.
