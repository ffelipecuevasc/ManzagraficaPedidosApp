# Bitácora 08-09 · Redacción

- **Fecha:** 2026-12-24
- **Iteración:** [08-09 · Medición final del navegador](../../10_epicas/epica-08-frontend/iteracion-08-09-medicion-final-del-navegador.md)
- **Tipo:** redacción, solo documentos. No se tocó código, pruebas, estáticos, configuración ni documentos protegidos. No se ejecutó la suite, no se levantó ningún servidor, no se sembró ninguna base, no se usó el navegador y no se midió nada.
- **Base:** `main`, commit `49bfcda`, árbol limpio al empezar. `git` solo de lectura.
- **Marcas:** [verificado en documentos], [verificado en el código], [derivado], [inferido], [consola], [captura], [dicho] y «No verificado», como en la iteración.

## Qué se leyó

- **Planificación:** `definicion-epica-08.md` completa; la iteración 08-01 y sus bitácoras de redacción y ejecución; de las iteraciones 08-02 a 08-08 y 08-10, sus avisos, pendientes, contradicciones y alcance relacionado (no completas); las evidencias 08-02 (parte), 08-03, 08-04, 08-05, 08-06, 08-07, 08-08 y 08-10; del registro, las filas de la sección 0, la tabla de la Épica 08 y las filas de las secciones 3 y 4 ligadas a la épica; de `auditoria-tecnica.md`, las filas y notas de la Épica 08.
- **Operación:** `docs/operacion/pruebas.md`, sección 11; de `despliegue.md`, las líneas sobre compilar estilos.
- **Código, solo lectura:** `scripts/diagnostico/sembrar_base_e2e.py` y `resumir_medicion_navegador.py`; `.claude/mcp/playwright.config.json` (con la herramienta de lectura); `templates/base.html` y búsquedas en `templates/` y `pedidos/templates/`; `package.json`; de `settings.py`, estáticos y política de contenido.
- **No se leyó:** `.env` ni sus variantes, respaldos, `../playwright-e2e/` ni el contenido de `.playwright-mcp/`.

## Qué se comprobó

| Qué | Cómo | Resultado |
| :-- | :--- | :-------- |
| Base | `git log --oneline` y `git status --short` | `49bfcda`, árbol limpio |
| Qué cambió desde la 08-01 | `git diff --stat fce1dd2 HEAD` sobre dependencias, migraciones, modelos, servicios, selectores y los dos scripts de medición | De lo consultado solo cambió `pedidos/urls.py`; formularios y vistas sí cambiaron |
| La aplicación entre las tres tandas de la 08-01 | `git diff --stat fce1dd2 6f53413` sobre `pedidos`, `static`, `PedidosApp` y `requirements.txt` | Sin diferencias |
| Tamaños de los estáticos | `wc -c` | En la tabla «Lo que ya no es igual» |
| Recursos externos en plantillas y estáticos propios | Búsqueda de `http(s)://` en `templates/`, `pedidos/templates/`, `static/css` y `static/js` | Solo enlaces a otros sitios y textos dentro del CSS compilado |
| Cifras copiadas de la 08-01 | Script de solo lectura en la carpeta temporal, contra la bitácora | Tabla A: 23 filas; tabla B: 5 vistas; tabla C: 29 celdas; **0 diferencias** |

**Versión en producción:** se toma de la evidencia 08-10 y del registro [verificado en documentos]. No se consultó la etiqueta en Git (la consulta de etiquetas está denegada al agente) ni producción.

## Consultas denegadas por el arnés

Cuatro, todas de lectura y ninguna rodeada: un listado que incluía una ruta de `.claude/`; una consulta de etiquetas de Git; una búsqueda con un patrón que nombraba la herramienta del navegador; y dos búsquedas cuyo filtro alcanzaba `.env`. Se rehicieron con la herramienta de lectura o limitadas a carpetas de código. No se leyó ningún archivo prohibido.

## Hallazgos de la redacción

1. **El peso local de «Nuevo pedido» ya es mayor que en la 08-01** (724,4 KB contra 658,4, medición de la 08-07): el servidor de desarrollo no comprime y las CDN sí. Se declara antes de medir (D4).
2. **«Las tres vistas» son V1, V2 y V3;** «Nuevo pedido» es una cuarta vista, por AUD-04-005.
3. **Volver a medir el «antes» es viable:** ni migraciones ni `requirements.txt` cambiaron (D1).
4. **Los dos scripts sirven sin cambios.** Los archivos nuevos usarían los mismos nombres que los de la 08-01: van en una subcarpeta.
5. **El pie no está en `partials/`** sino una vez en `base.html`, contra la letra del criterio 3 (D7).
6. **La auditoría quedó atrás** en AUD-05-001, 006 y 007 (todavía dicen Épica 08).
7. **Pendientes ya resueltos** que seguían como propuesta: la búsqueda sin codificar (08-03) y el botón de guardar frente a un `index.js` viejo (08-05).

## Decisiones

Ninguna tomada. D1 a D7 quedan abiertas en la iteración, con opciones, recomendación y costo, sin filas en la sección 3 del registro (como en las redacciones anteriores de la épica).

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `_planificacion/10_epicas/epica-08-frontend/iteracion-08-09-medicion-final-del-navegador.md` | Nuevo |
| `_planificacion/99_bitacora/epica-08-frontend/bitacora-08-09-redaccion.md` | Nuevo |
| `_planificacion/10_epicas/epica-08-frontend/definicion-epica-08.md` | Enlace en la tabla y «Última revisión» |
| `_planificacion/00_producto/registro-pendientes.md` | Sección 0, fila de la 08-09, pregunta para el dueño e historial |

## Lo que no se pudo verificar

- El contenido actual de la guardia de página del navegador frente al que tenía en la 08-01.
- La versión de `@playwright/mcp` que se usó en la 08-01.
- Si Playwright crea la subcarpeta al guardar (se prueba en el sondeo).
- Cómo se comporta el código de `fce1dd2` en el entorno de hoy (no se levantó).

## Pendientes y riesgos

Los de la iteración: D1 a D7, la pregunta al dueño y los riesgos 1 a 7.
