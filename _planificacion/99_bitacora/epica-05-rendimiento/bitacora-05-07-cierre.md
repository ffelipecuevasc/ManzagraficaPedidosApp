# Bitácora 05-07 · Cierre: parte B de producción e iteración Terminada

- **Fecha:** 2026-12-01 (hora de Chile)
- **Agente:** Claude Code (Opus 5.5)
- **Estado final:** **la iteración 05-07 queda `Terminada`**, sin etiqueta ni despliegue. AUD-05-033 queda **acotado y documentado, no resuelto**.
- **Complementa a:** [bitacora-05-07](bitacora-05-07.md) (ejecución, entregada: **no se edita**) y [bitacora-05-07-analisis](bitacora-05-07-analisis.md). Donde difieran, **vale esta**.
- **Alcance:** solo documentos de `_planificacion/`. Sin código, pruebas, migraciones, RDA, commit, etiqueta ni despliegue. El agente no consultó producción ni la réplica.
- **Rótulos:** [consola] salida que el desarrollador vio en PythonAnywhere y entregó resumida; [local] medido por el agente; [cálculo] cuenta del agente con cifras [consola]; [inferido] conclusión no comprobada.
- **Privacidad:** solo tiempos y conteos; sin ids de cotización, IP ni cadenas de consulta.

## 1. Qué se leyó y qué no

Leído: la iteración 05-07, `evidencia-05-07.md`, `bitacora-05-07.md`, `bitacora-05-07-analisis.md`, AUD-05-033 y sus notas de la 05-07, y el encabezado de `bitacora-05-01-cierre.md` (modelo). **No visto:** la salida cruda de los registros; **las fechas UTC de las 15 descargas no se entregaron**, así que la tabla de la evidencia las marca «No informada».

## 2. Datos de producción [consola, 2026-12-01; registros desde el 2026-11-01]

- Una sola ruta, `/cotizaciones/N/pdf/`; mediana 5,03 s, máximo 12,21 s, 12 sobre 2 s (igual que AUD-05-033).
- Banner de uWSGI y `access.log` en UTC; prefijo de `server.log` en hora de Chile (banner − 3 h en noviembre).
- **0 de 15** fueron la primera petición tras un arranque.
- **9 de 15** fueron la primera descarga de PDF del proceso: mediana **6,30 s** (3,35 a 12,21 s), de 2 min a ≈ 57 h después del arranque.
- **6 de 15** en caliente: mediana **1,82 s** (0,95 a 2,51 s); 3 pasan 2 s por poco.
- Registros rotados `.6` y `.7` sin existir en la numeración; las 15 cuadran con el n de AUD-05-033 [inferido: no falta nada].

## 3. Lectura [inferido, no comprobado]

- La primera descarga de PDF de cada proceso cuesta **≈ 4,5 s más** que las siguientes [cálculo], compatible con la importación diferida de WeasyPrint (00-06); no se separa de la caché de fuentes ni de otros costos de primera vez.
- En caliente, ≈ 4 veces la réplica [cálculo], compatible con la CPU del plan gratuito.
- **No es arranque en frío** (0 de 15 tras un arranque) y **no es la vista** (consultas y render ≤ 3 % en la réplica [local]).
- n = 9 y 6: acota, no fija cifras.

## 4. Criterios de cierre

| # | Criterio | Resultado |
| :- | :------- | :-------- |
| 1 | Tabla por parte en la réplica | **Cumple** con 2 tamaños (5 y 1 ítems), como pidió el encargo de ejecución |
| 2 | Importación de WeasyPrint | **Cumple:** 709 ms [local] |
| 3 | Veredicto | **Cumple:** «costo de WeasyPrint, documentado»; ninguna otra parte llega al 20 %; la parte B agrega que el costo mayor es la **primera** generación de cada proceso |
| 4 | Verificación | **Cumple:** 547 pruebas, `OK (expected failures=2)` [local]; prueba del script agregada; sin cambios en el código de la aplicación |
| 5 | AUD-05-033, definición y registro | **Cumple** con esta bitácora |

**Todos cumplen → `Terminada` (2026-12-01).** Sin etiqueta ni despliegue (D6).

## 5. Candidato sin número (no redactado)

Una iteración aparte (D5) que cambie **cuándo o cómo** se carga o genera el PDF (por ejemplo, precargar WeasyPrint o generar el PDF de otra forma). Necesitaría su **RDA** y **medir su costo en el arranque** (05-01: cualquier precarga se paga en cada arranque, también cuando nadie descarga un PDF). No se abre aquí.

## 6. Avisos

1. **Fechas UTC no informadas:** el encargo pedía la tabla con fecha UTC, pero los datos no la traen. La tabla dice «No informada»; no se inventa.
2. **Prefijo de `server.log` en hora de Chile y banner en UTC:** confirma lo que la 05-01 dejó como sospecha (`arranque-en-frio.md`, 2.3, «corrido hacia el tramo 1»). Es una aclaración de método que conviene llevar a `docs/operacion/arranque-en-frio.md`; este encargo no permite tocar `docs/`, así que queda pendiente.
3. **La hipótesis del análisis mencionaba la «primera descarga tras un arranque»:** la parte B muestra que es la primera descarga **del proceso**, no la primera petición; ninguna coincidió con un arranque.
4. **Precargar WeasyPrint contradice la 00-06** (que lo difirió para abaratar el arranque, regla 8.9): el candidato del punto 5 tiene que pesar esa tensión con números.
5. **El aviso 5 de la 05-03 sigue abierto** para la 05-06 (listado y trabajo semanal sin cambios en la épica).
