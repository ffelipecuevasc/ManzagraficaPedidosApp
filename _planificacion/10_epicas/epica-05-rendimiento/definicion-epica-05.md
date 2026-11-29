# Épica 05 · Rendimiento del servidor

- **Estado:** Pendiente. La 05-00 está **redactada** (2026-11-28, [iteracion-05-00](iteracion-05-00-medicion-inicial-del-servidor.md)); la épica no se ha iniciado y ninguna iteración empieza sin indicación del desarrollador.
- **Fase del plan:** 5 (`plan-de-trabajo.md`, «FASE 5»), reordenada el 2026-10-27 (anexo del plan, RDA-014)
- **Objetivo:** reducir el tiempo de respuesta del servidor y el número de consultas por página en las vistas más usadas. Las desconexiones se miden **por ruta** para comprobar si se concentran en alguna; hoy no hay evidencia de que lo hagan en el listado de pedidos (ver «Notas», 2026-11-28).
- **Precondición:** Épica 02 completa. Se ejecuta después de la Épica 04. Ambas están Terminadas; la 14-05 se desplegó antes (decisión del 2026-11-28).
- **Última revisión:** 2026-11-28. Se alinearon los textos con las decisiones del desarrollador del mismo día (premisa, herramienta de consultas, dos semanas de registro, tres vistas); los textos anteriores constan en [bitacora-05-00-analisis](../../99_bitacora/epica-05-rendimiento/bitacora-05-00-analisis.md), sección 5.

## Alcance

1. **Medición inicial antes de intervenir (05-00):** en las **tres vistas más usadas** (se fijan una sola vez con el conteo de peticiones por ruta de `access.log`; propuesta de partida: panel, listado de pedidos y trabajo semanal), el número de consultas por página y el tiempo de respuesta del servidor (`response-time` de `access.log`), más la tasa de 499 y de `Broken pipe` y `SIGPIPE` **por ruta**, con su denominador. Se miden además, como complementarias, estadísticas de pagos, detalle de pedido, detalle de pago, formulario de pago y admin de pedidos. Sin estas cifras no se puede demostrar que una optimización funcionó.
2. **Arranque en frío (05-01):** confirmar el efecto de 00-06, diferir otras importaciones pesadas y documentar el límite que impone la hibernación.
3. **Consultas por fila (05-02):** pasar `total_pagado_real`, `saldo_pendiente` y `porcentaje_pagado` a anotaciones donde se usen (ver la nota de la 05-02 en «Notas»), midiendo consultas antes y después con `CaptureQueriesContext` y `assertNumQueries` de Django. **No se instala ninguna herramienta de diagnóstico.**
4. **Índices (05-03):** justificados uno por uno con una consulta concreta (Clase 2), ensayados en la réplica.
5. **Costo de una recarga (05-00, AUD-04-005):** documentar el costo de recargar la aplicación, medido con los `Starting uWSGI` ya registrados (sin provocar recargas), como cifra de referencia de la medición inicial y del arranque en frío (05-01). La referencia previa son 2 recargas del 2026-10-27 (unos 10 s de 502 y un arranque de unos 8 s). **AUD-04-002 se cerró el 2026-11-27 y no se reabre.**
6. **Medición final (05-06):** repetir la medición de 05-00 con el mismo método (las mismas tres vistas y las mismas complementarias) y comparar, con la lectura del registro del servidor del día 0 del despliegue y lecturas a demanda (RDA-021). El seguimiento de la tendencia pasa a la 13-03, opcional.

## Iteraciones

| Iteración | Nombre | Origen | Orden |
| :-------- | :----- | :----- | :---- |
| 05-00 | Medición inicial del servidor (**redactada, Pendiente**) | Primera mitad de la subfase 5.6 | 1.º |
| 05-01 | Reducción del arranque en frío | 5.1 | 2.º |
| 05-02 | Consultas por fila en plantillas | 5.2 | 3.º |
| 05-03 | Índices de base de datos | 5.3 | 4.º |
| 05-06 | Medición final del servidor | Segunda mitad de la subfase 5.6 | 5.º |

## Sobre la 05-00 (redactada el 2026-11-28)

- **Qué hace:** mide, no corrige. Sin código de la aplicación, sin migración, **sin etiqueta ni despliegue** (decisión del 2026-11-28). Detalle en [iteracion-05-00](iteracion-05-00-medicion-inicial-del-servidor.md) y [evidencia-05-00](evidencia-05-00.md).
- **Primer paso:** el conteo de solo lectura de `access.log` (lo ejecuta el desarrollador) fija las tres vistas; la lista no cambia hasta la 05-06 y la reutilizan la 08-01 y la 08-09.
- **Costo de una recarga (AUD-04-005):** 502 durante unos 10 s y primera respuesta de 5,6 a 9 s tras las recargas del 2026-10-27 (14:35 y 14:42); el resto del día, de 0,03 a 1,13 s. Son 2 recargas, anteriores a la 04-05, 04-07, 04-09 y 14-04: es referencia, no estado actual. La 05-00 lo mide con los arranques ya registrados.
- La medición de «Nuevo pedido» en el navegador no va aquí: según la decisión del 2026-10-27 de esta épica, las métricas del navegador las mide la 08-01.
- **Parte opcional:** contar consultas en el servidor del puerto 8001 (Playwright MCP); el mecanismo es `PENDIENTE_DESARROLLADOR` y no bloquea el cierre (alcance G de la iteración).

Los números 05-04 y 05-05 no se usan: la compilación local de estilos (antes 05-04) y la consolidación de recursos externos (antes 05-05) pasaron a la Épica 08. Se dejan libres para que las referencias antiguas a 05-04 y 05-05 no apunten a otra cosa (RDA-014).

## Decisiones de la épica

- **2026-11-28 · Diagnóstico de consultas sin dependencia nueva (decisión del desarrollador).** Se cuentan con `assertNumQueries` y `CaptureQueriesContext` de Django; `requirements.txt` no cambia. Reemplaza la decisión anterior de instalar una herramienta de diagnóstico «solo como dependencia de desarrollo»: hoy no existe una dependencia que no llegue a producción, porque `requirements.txt` es lo que instala el servidor (`AGENTS.md`, regla 16 y sección 6).
- **2026-11-28 · Premisa reformulada (decisión del desarrollador).** Las desconexiones se miden por ruta; no se afirma que el listado de pedidos las concentre.
- **2026-11-28 · Las «dos semanas de registro» quedan superadas** (RDA-021, sin esperas): la 05-06 se cierra con la medición del día 0 y la lectura a demanda; el seguimiento pasa a la 13-03, opcional.
- **2026-11-28 · Las tres vistas se fijan con el conteo de `access.log`**, una sola vez, y no cambian hasta la 05-06.
- **2026-10-27 · Medición en dos tiempos (decisión del desarrollador).** La medición se divide en una iteración inicial (05-00) y una final (05-06), para que el orden de los números coincida con el orden de ejecución.
- **2026-10-27 · Métricas del navegador fuera de esta épica.** El tiempo hasta el primer contenido pintado, el peso transferido y el número de peticiones dependen sobre todo de los estilos y las librerías del navegador: los mide la Épica 08 (08-01 y 08-09) antes y después de sus cambios.

## Criterio de término

- Reducción medida y documentada del número de consultas por página y del tiempo de respuesta del servidor (`response-time`) en las tres vistas, comparada con 05-00, con el mismo método y el mismo volumen declarado.
- En la lectura del día 0 del despliegue de la 05-06, la tasa de 499 por ruta no es mayor que la de 05-00 en las tres vistas, o se explica por qué. Con menos eventos que el umbral acordado en la 05-00 no se concluye (RDA-021: sin dos semanas de registro).

## Notas

- **2026-10-27 (reorganización, RDA-014):** la épica pasa a llamarse «Rendimiento del servidor». La compilación de Tailwind (RDA-010, AUD-02-017, AUD-02-018) y los recursos externos (AUD-01-010) pasan a la Épica 08, que los atiende junto con la reorganización de estáticos y plantillas pedida por el desarrollador.
- **2026-10-27 (Auditoría 04):** se suma a la 05-00 el costo de una recarga (AUD-04-002, AUD-04-005). La medición de «Nuevo pedido» en el navegador (P1) se deriva a la 08-01 para no contradecir la decisión de la épica sobre las métricas del navegador.
- **2026-11-28 (premisa de las desconexiones):** el objetivo decía «desconexiones concentradas en el listado de pedidos». Esa frase viene del plan (`plan-de-trabajo.md:440`) sin cifras, y ningún conteo medido es por ruta; los 3 casos con ruta conocida no son el listado y el tiempo del servidor fuera de las recargas fue de 0,03 a 1,13 s ([bitacora-05-00-analisis](../../99_bitacora/epica-05-rendimiento/bitacora-05-00-analisis.md), sección A). `plan-de-trabajo.md` conserva el texto original y queda como registro histórico.
- **2026-11-28 (nota para la 05-02; se corrige al redactarla):** el alcance 3 nombra «listados, detalle de pedido, trabajo semanal, detalle de pago y panel financiero». Según la lectura del código, **el listado de pedidos y el trabajo semanal no usan** las propiedades que consultan por fila; las usan `estadisticas_pagos` (por cada deudor), el detalle de pedido, el detalle y el formulario de pago y el admin (`admin.py:17`). `porcentaje_pagado` no se usa en ninguna plantilla ni vista, y R15 (AUD-02-025, 06-05) depende de su redondeo. El alcance de la 05-02 se corrige con la auditoría de [bitacora-05-00-analisis](../../99_bitacora/epica-05-rendimiento/bitacora-05-00-analisis.md), sección B.2, y con las cifras medidas de la 05-00. Esta nota no cambia el alcance.
