# Bitácora 05-07 · Tiempo del PDF de cotización (ejecución)

- **Fecha:** 2026-12-01 (hora de Chile)
- **Agente:** Claude Code (Opus 5.5)
- **Estado final:** **05-07 En revisión.** Medida en la réplica; sin código de la aplicación, migración, etiqueta ni despliegue.
- **Decisiones:** D1 = A, D2 = B, D3 = A (excepción explícita a la RDA-022), D4 = A, D5 = A y D6 sin despliegue [dicho].
- **Antes:** [análisis](bitacora-05-07-analisis.md) (escrito como 05-04 y renombrado). Cifras: [evidencia-05-07](../../10_epicas/epica-05-rendimiento/evidencia-05-rendimiento/evidencia-05-07.md).

## 1. Qué se leyó y qué no

**Leído:** la iteración, el análisis, AUD-05-033, `views.py:1099-1124` (`exportar_cotizacion_pdf`), las etiquetas de plantilla de `cotizacion_pdf.html` y la estructura de `scripts/diagnostico/consultas_por_pagina.py` (sus negativas, la medición en la réplica y `main`). **No leído:** el CSS completo de la plantilla del PDF; `pedidos/tests/test_script_consultas.py` (el hook de lectura de `.env` bloqueó un `grep` que lo incluía). **No visto:** nada de producción.

## 2. Qué se hizo

1. Se renombraron `iteracion-05-04-…` y `bitacora-05-04-analisis.md` a 05-07 (autorizado) y se corrigieron los enlaces en la definición, el registro y la iteración. La 05-04 sigue sin uso en la definición (vuelve a ser solo la nota de RDA-014). `decisiones.md` y AUD-01-010, AUD-02-017 y AUD-02-018 no se tocaron.
2. Script nuevo `scripts/diagnostico/tiempo_pdf_cotizacion.py`: reutiliza las negativas de `consultas_por_pagina.py` (sin `DATABASE_URL`, host local, base `manzagrafica_replica`), corre dentro de una transacción que se deshace y solo imprime ids, conteos, ms y bytes. Sin dependencias nuevas.
3. Ejecutado dos veces contra la réplica (código 0). La primera salida tenía la tabla mal impresa (lista de Python): se corrigió la impresión y la evidencia usa **la segunda corrida**. Las cifras de la primera fueron del mismo orden (PDF 86 % y 93 %; importación 880 ms).
4. Evidencia, nota en AUD-05-033 (destino Épica 05 por la excepción; gravedad sin cambio), definición y registro.

## 3. Verificación

- `python manage.py test pedidos`: **538 pruebas, `OK (expected failures=2)`** [local].
- `git diff --stat`: sin cambios en `pedidos/`, `settings.py` ni `requirements.txt` (solo `_planificacion/` y el script nuevo).
- No se aplica: `makemigrations`, `sqlmigrate` ni revisión de pantallas (no cambió ninguna).

## 4. Resultado

Generar el PDF es el **83 % y el 94 %** de la vista; consultas y render ≤ 3 %; importar WeasyPrint, 709 ms. **Sin causa corregible en el código**: el costo es de WeasyPrint. Observación menor: +1 consulta por ítem (`item.producto`), ≈ 1 ms cada una; mismo patrón que AUD-05-036; no se propone una iteración propia. **Propuesta de iteración aparte (D5): ninguna** con estos datos; si la parte B muestra descargas en caliente sobre 2 s, solo bajaría cambiando cómo se genera el PDF (otra biblioteca, caché o generación fuera de la petición), con RDA y fuera de esta épica.

## 5. Avisos

1. ~~**Script sin prueba:** `AGENTS.md`, regla 15, y el precedente de la 05-00 piden su prueba en `pedidos/tests/`, pero este encargo prohibió tocar `pedidos/`. Queda como pendiente si el desarrollador lo quiere.~~ **Resuelto el 2026-12-01** con `pedidos/tests/test_script_tiempo_pdf.py` (9 pruebas; decisión del desarrollador, sin excepción). **Cubre:** (a) negativa con la base de pruebas, `manzagrafica_local`, `manzagrafica`, `manzagrafica_e2e` y un servidor no local, sin consultar (`SimpleTestCase`); (b) `CORRIDAS = 7`, `DESCARTE = 2` y `resumen()` ignora las corridas 1 y 2 aunque sean las más lentas; (c) `ejecutar()` sobre la base de pruebas, con un cliente de nombre, RUT y precio marcados, no imprime ninguno; (d) sesiones, cotizaciones e ítems quedan igual tras `ejecutar()`. **No cubre:** la generación real del PDF (`weasyprint.HTML` es un doble), los tiempos medidos, `medir_importacion()` (WeasyPrint ya está cargado en la suite), el filtro de `DatabaseError` de `main()` ni la corrida contra la réplica; (d) se prueba dentro de la transacción de `TestCase`, o sea, como punto de guardado. Sin cambios en el script. Suite completa tras agregarla: **547 pruebas, `OK (expected failures=2)`** [local].
2. **Dos tamaños, no tres:** la iteración pedía mínima, mediana y máxima; el encargo de ejecución pidió dos (más y menos ítems). La réplica tiene como máximo 5 ítems por cotización [local].
3. **Las cifras son locales:** sirven las proporciones. La diferencia ×10 con producción no se explica aquí (parte B).
4. **La importación de WeasyPrint se midió dentro del mismo proceso que ya cargó Django**, no en un proceso limpio con `-X importtime`; es una cota del orden, no la cifra del servidor.
5. **El historial del registro conserva enlaces corregidos al archivo renombrado**; la fila del 2026-12-01 del análisis dice «05-04» porque así se llamaba.
