# Iteración 05-07 · Tiempo del PDF de cotización

- **Épica:** 05 · Rendimiento del servidor
- **Estado:** ~~Pendiente (redactada el 2026-12-01 como borrador 05-04; D1 a D6 abiertas)~~ ~~En revisión (2026-12-01).~~ **Terminada (2026-12-01)**, sin etiqueta ni despliegue: los cinco criterios cumplen y la parte B de producción está informada ([bitacora-05-07-cierre](../../99_bitacora/epica-05-rendimiento/bitacora-05-07-cierre.md)). Antes: En revisión. D1 a D6 resueltas por el desarrollador [dicho]; medida en la réplica; sin código de la aplicación, etiqueta ni despliegue. Resultado: [evidencia-05-07](evidencia-05-rendimiento/evidencia-05-07.md) y [bitacora-05-07](../../99_bitacora/epica-05-rendimiento/bitacora-05-07.md). **Número:** se redactó como 05-04 y se renombró a 05-07 por D2 = B (RDA-014 sin cambio; el renombre lo autorizó el desarrollador).
- **Origen:** pedido del desarrollador del 2026-12-01 [dicho]; tema: **AUD-05-033**, con destino **Épica 05 por excepción explícita a la RDA-022** (D3). Análisis: [bitacora-05-07-analisis](../../99_bitacora/epica-05-rendimiento/bitacora-05-07-analisis.md).
- **Tipo:** **medición primero**, como la 05-03. Cambio de código **solo si** la medición señala una causa corregible con un cambio pequeño, y entonces con decisión aparte (D5). **Cero cambios en lo que ve el usuario** en la parte de medición.
- **Depende de:** 05-03 Terminada (2026-12-01) [doc]. **No cambia las tres vistas ni las siete pantallas de la 05-06** (fijas desde la 05-00) [doc].
- **Versión estable vigente y destino de retroceso:** `v5.2-consultas-por-fila` [doc].
- **RDA relacionadas:** RDA-004 (disco y CPU escasos; un solo núcleo), RDA-007 (un despliegue, un propósito), **RDA-014 (los números 05-04 y 05-05 no se reasignan; el libre es la 05-07) → D2**, RDA-021 (día 0 y lecturas a demanda, sin esperas), **RDA-022 (las Baja van a la Épica 14 por tema) → D3**.
- **Hallazgos que toca:** AUD-05-033 (medición y, si D5 lo permite, corrección). **No toca** AUD-05-034 (acceso), AUD-05-035 (documental), AUD-05-036 (Épica 14, decidido sin excepción) ni AUD-01-010, AUD-02-017 y AUD-02-018 (Épica 08).
- **Cambio de esquema:** ninguno (la generación del PDF no lee columnas nuevas ni filtra por fecha) [inferido, código].
- **Respaldo, etiqueta y despliegue:** **si solo medición:** sin código de la aplicación, sin etiqueta y sin despliegue (como la 05-00 y la 05-03). **Si D5 lleva a un cambio:** despliegue pequeño sin migración; etiqueta `PENDIENTE_DESARROLLADOR` (D6); retroceso `v5.2-consultas-por-fila`.
- **Archivos que tocará la ejecución:** **si solo medición:** `_planificacion/` y, si D4 = A, un script nuevo en `scripts/diagnostico/` con su prueba en `pedidos/tests/` (como `consultas_por_pagina.py` en la 05-00). **Sin** `views.py`, plantillas, `settings.py` ni `requirements.txt`.

## Objetivo

Saber, con números de la réplica, **dónde se van los segundos** de la descarga del PDF de cotización (mediana 5,0 s, máximo 12,2 s, 12 de 15 descargas sobre 2 s en producción [consola, AUD-05-033]) y dejar escrito si hay algo corregible con un cambio pequeño o si es el costo de WeasyPrint en un núcleo.

## Lo que se sabe y lo que no

| Dato | Valor | Fuente |
| :--- | :---- | :----- |
| Descargas medidas | n = 15, todos los registros disponibles (no solo la ventana de la 05-00) | [consola, AUD-05-033] |
| Mediana / máximo | 5,0 s / 12,2 s | [consola] |
| Sobre 2 s | 12 de 15 | [consola] |
| Ruta | **No informada** | [doc] |
| Cuántas fueron la primera tras un arranque | **No medido** | — |
| Vista | `exportar_cotizacion_pdf` (`views.py:1099-1124`): `render_to_string`, `import weasyprint` diferido (00-06), `HTML(…).write_pdf()` | [código] |
| Recursos externos en la plantilla del PDF | **Ninguno** (sin `http`, `src`, `href` ni `{% static %}` en `cotizacion_pdf.html`), así que no espera red | [código] |
| Consultas | No medidas; la plantilla recibe solo `cotizacion` (los ítems se leen en la plantilla) | [código; inferido] |

**Hipótesis a probar (no se da por hecha):** el tiempo es casi todo `write_pdf()` (maquetado de WeasyPrint en CPU) más, en la primera descarga tras un arranque, la importación de WeasyPrint [inferido, como dice AUD-05-033]. Si es así, **no hay cambio pequeño** y el cierre válido es «medido y documentado» (como la 05-01).

**Cómo se refuta:** si la medición muestra que una parte distinta (consultas por ítem, `render_to_string`, fuentes o imágenes embebidas) pesa ≥ 20 % del total, esa parte es candidata a corrección (D5).

## Decisiones (resueltas el 2026-12-01 por el desarrollador [dicho])

**D1 = A** (medir AUD-05-033) · **D2 = B** (05-07; RDA-014 sin cambio) · **D3 = A** (Épica 05 por excepción explícita a la RDA-022) · **D4 = A** (script en `scripts/diagnostico/`, 7 corridas) · **D5 = A** (una causa corregible va a una iteración aparte) · **D6:** sin etiqueta ni despliegue. **Precisión de la ejecución:** ~~el encargo prohibió tocar `pedidos/`, así que el script **no tiene prueba** en `pedidos/tests/` (ver aviso 1 de la bitácora)~~ la prueba del script se agregó el 2026-12-01 (`pedidos/tests/test_script_tiempo_pdf.py`; aviso 1 resuelto).

Tabla original de opciones (se conserva):

| # | Tema | Opciones | Recomendada |
| :- | :--- | :------- | :---------- |
| D1 | Alcance | **A.** AUD-05-033: medir el PDF en la réplica (este borrador). **B.** AUD-05-034: medir el acceso (`POST` aceptado, mediana 1,84 s). **C.** Lecturas pendientes del arranque (hora UTC del banner, caso de 56,8 s, despliegues del 2026-11-19, AUD-05-035). **D.** No abrir la 05-04 | **A**, con medición primero. Es el único candidato con cifras de producción (n = 15) y tiempos sobre 2 s en la mayoría de los casos. B mide algo deliberado (el hash de la contraseña) que no se propone cambiar; C son lecturas de `server.log` que la 05-06 o una lectura a demanda ya cubren (RDA-021). Si el desarrollador no ve valor en medir un hallazgo Baja ahora, **D** es igual de válida (ver análisis, sección 3) |
| D2 | Numeración | **A.** Reasignar la 05-04 (pedido del desarrollador): exige cambiar RDA-014 (texto propuesto en el análisis, sección 5). **B.** Usar la **05-07**, el número libre según RDA-014 | **B.** `auditoria-tecnica.md` **todavía dice «Iteración 05-04»** en AUD-01-010, AUD-02-017 y AUD-02-018 (compilación de Tailwind, hoy 08-05) [doc]; reasignar el número haría que esas filas apunten a otra cosa, que es justo lo que RDA-014 evita. Si el desarrollador prefiere A, la RDA se edita primero |
| D3 | Destino de AUD-05-033 | **A.** Épica 05 (esta iteración), **por excepción explícita a RDA-022** (como AUD-05-032 → 05-01). **B.** Épica 14, tema Cotizaciones, sin excepción | **A** si D1 = A; si no, **B** |
| D4 | Cómo se mide | **A.** Script en `scripts/diagnostico/` que llama la vista con el cliente de pruebas sobre la réplica, separa con `time.perf_counter` las cuatro partes (consultas, `render_to_string`, importación, `write_pdf`) y cuenta consultas con `CaptureQueriesContext`, 7 corridas, mediana de la 3 a la 7 (método de la 05-03). **B.** Medición manual del desarrollador con el navegador sobre la réplica | **A.** Repetible y sin dependencia nueva; la importación se mide aparte en un proceso nuevo. La cifra local es referencia: el núcleo de PythonAnywhere es otro [inferido] |
| D5 | Qué pasa si aparece una causa corregible | **A.** Se cierra la medición y la corrección va a una iteración aparte (RDA-007). **B.** Se corrige aquí si es de pocas líneas y sin migración | **A.** Un propósito por iteración; la medición sola ya cierra el hallazgo como «acotado» |
| D6 | Etiqueta y despliegue | Si solo medición: sin etiqueta ni despliegue. Si hay cambio (D5 = B): la que elija el desarrollador | Sin despliegue |

## Pasos de ejecución (suponen D1 = A, D2 = B, D3 = A, D4 = A, D5 = A)

**Parte A · medición local (agente, réplica en Docker; sin datos personales en la salida).**

1. Elegir **3 cotizaciones de la réplica** por cantidad de ítems (mínima, mediana y máxima) con una consulta de conteo; la bitácora guarda solo el número de ítems, nunca nombres ni montos. *Por qué:* el tiempo de WeasyPrint puede crecer con el largo del documento [inferido].
2. Script de D4 con su prueba en `pedidos/tests/` (con datos de fábrica). *Por qué:* `AGENTS.md`, regla 8.15, y el precedente de la 05-00.
3. Correr el script: tiempo total y por parte, consultas, tamaño del PDF en bytes. Medir aparte la importación de WeasyPrint en un proceso nuevo (`-X importtime` o `perf_counter` alrededor del `import`).
4. Comparar cada parte con el total (umbral de la hipótesis: 20 %).

**Parte B · lectura en producción (desarrollador, opcional, a demanda, RDA-021).**

5. Contar, de las descargas del PDF en `access.log`, cuántas fueron la primera petición tras un `Starting uWSGI` (método de `arranque-en-frio.md`). Solo conteos y tiempos. *Por qué:* separa «primera descarga tras arranque» de «descarga en caliente».

**Parte C · cierre documental.**

6. Bitácora, nota en AUD-05-033 (acotado o con causa candidata), registro y definición de la épica.

## Criterios de cierre (medibles)

| # | Criterio |
| :- | :------- |
| 1 | Tabla con tiempo total y por parte (mediana de las corridas 3 a 7) para 3 tamaños de cotización, con consultas y tamaño del PDF [local] |
| 2 | Tiempo de importación de WeasyPrint en un proceso nuevo [local] |
| 3 | Veredicto: «costo de WeasyPrint, documentado» o «causa candidata» con la parte que pesa ≥ 20 % |
| 4 | Si hay script: su prueba pasa; `test pedidos` en verde salvo las fallas esperadas vigentes; `check` sin errores; `git diff --stat` sin `views.py`, plantillas, `settings.py` ni `requirements.txt` |
| 5 | AUD-05-033 con nota y destino decidido (D3); definición y registro alineados con D1 y D2 |

## Resultado de la ejecución (2026-12-01)

| # | Resultado |
| :- | :-------- |
| 1 | **Cumple (2 tamaños, no 3):** el encargo de ejecución pidió la cotización de más ítems (5) y la de menos (1). Generar el PDF: mediana 421 ms (83 %) y 373 ms (94 %); consultas 9 y 5 ms; render 6 y 3 ms [local] |
| 2 | **Cumple:** importación de WeasyPrint 709 ms (880 ms en la primera corrida del script) [local] |
| 3 | **«Costo de WeasyPrint, documentado».** Ninguna parte distinta de `write_pdf()` llega al 20 %. Sin causa corregible en código |
| 4 | **Cumple:** suite en verde (ver bitácora); sin cambios en el código de la aplicación. ~~**sin prueba del script** (prohibido tocar `pedidos/`)~~ **Prueba agregada el 2026-12-01: `pedidos/tests/test_script_tiempo_pdf.py`** (aviso 1 resuelto; cubre negativa, descarte y mediana, salida sin datos personales y transacción deshecha; no cubre el PDF real ni los tiempos; detalle en la bitácora, aviso 1) |
| 5 | **Cumple:** nota en AUD-05-033, definición y registro alineados con D1 y D2 |

~~Falta para `Terminada`: la decisión del desarrollador y, opcional, la parte B (producción).~~ **Cierre (2026-12-01):** parte B informada [consola]: 0 de 15 descargas fueron la primera petición tras un arranque; la primera descarga de PDF de cada proceso (9) tiene mediana 6,30 s y las en caliente (6), 1,82 s. Criterio 3 precisado: el costo mayor es la primera generación de cada proceso [inferido]. **Terminada**; detalle en [bitacora-05-07-cierre](../../99_bitacora/epica-05-rendimiento/bitacora-05-07-cierre.md).

## Regresiones y riesgos

- **Sin cambio de código de la aplicación:** sin riesgo de regresión en producción.
- **La cifra local no es la de producción:** otra CPU. Se dice así en la bitácora; la parte B es la única cifra del servidor.
- **CPU de la réplica:** generar PDF repetidas veces es carga local, no de PythonAnywhere.

## Qué NO incluye

- Cambiar WeasyPrint por otra biblioteca, generar el PDF fuera de la petición o guardarlo en caché (sería una iteración con RDA, regla 8.10 y disco, RDA-004).
- AUD-05-034, AUD-05-035, AUD-05-036 y cualquier cambio en las tres vistas.
- La medición final (05-06).
