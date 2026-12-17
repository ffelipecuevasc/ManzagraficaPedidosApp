# Bitácora 08-01 · Redacción

- **Fecha:** 2026-12-17
- **Iteración:** [08-01 · Medición inicial del navegador](../../10_epicas/epica-08-frontend/iteracion-08-01-medicion-inicial-del-navegador.md)
- **Tipo:** redacción, solo documentos. No se tocó código, pruebas, plantillas, estilos, configuración ni migraciones. **No se ejecutó la suite, no se levantó ningún servidor y no se usó el navegador de Playwright** (solo se leyeron los esquemas de sus herramientas). No se midió nada.
- **Base:** `main`, commit `5514eb2`, árbol limpio al empezar y al terminar (`git status --short` sin salida). `git` solo de lectura.
- **Marcas:** [verificado en documentos] lo leí en un archivo del repositorio, con ruta y línea; [derivado] cálculo o deducción directa sobre algo verificado; [inferido] deducción mía no comprobada. «No verificado» se dice con esas palabras. No vi producción: lo de producción es de otros documentos y lleva su marca original.

## Qué se leyó

- **Planificación:** `AGENTS.md` (llegó con el contexto); `definicion-epica-08.md` completa; del registro, la cabecera, la sección 0 (resumen y «Última actualización»), la tabla de la Épica 08, el final de la tabla de la sección 3, el encabezado de «Cerradas» y las últimas filas del historial; de `decisiones.md`, RDA-010, 016, 025 y 032; de `linea-base-produccion.md`, completa (secciones 1 a 10); de `auditoria-tecnica.md`, las filas y las notas de AUD-01-010, AUD-03-005 y AUD-04-005; de la 05-00, los pasos que fijan las tres vistas (D2, D3 y D8); de la 07-04, el encabezado y las secciones hasta «Pasos», «Despliegue», «Criterios», «Riesgos» y «Contradicciones» (el molde de estructura), y su bitácora de redacción (el molde de esta bitácora); `docs/operacion/pruebas.md`, sección 11 completa.
- **Código y plantillas:** `pedidos/templates/pedidos/base.html` y `registration/login.html` completas; de `pedidos/static/pedidos/js/index.js`, las líneas 1 a 107 (`DOMContentLoaded`, `initThemeToggle`, `initPlugins`); `pedidos/urls.py`; `PedidosApp/settings.py` (middleware, `DEBUG`, estáticos, seguridad y política de contenido en observación); `pedidos/forms.py` (el widget de `cliente`); `pedidos/views/pedidos.py` (el contexto de `crear_pedido` y la paginación del listado); `scripts/diagnostico/consultas_por_pagina.py` (el encabezado, como precedente de un script que usa las factorías); la lista de funciones de `pedidos/tests/factorias.py`; y, con `grep`, qué plantillas de las cuatro vistas usan Select2, Summernote o SweetAlert2.
- **Herramientas de Playwright MCP:** solo los esquemas de `browser_network_requests`, `browser_evaluate`, `browser_navigate`, `browser_close`, `browser_resize`, `browser_emulate_media` y `browser_wait_for`, para saber qué parámetros tienen y qué no pueden hacer. No se llamó a ninguna.
- **No se leyó:** `DESIGN.md` (la iteración no toca plantillas ni estilos); `.env` y sus variantes; `.claude/` y `.mcp.json` (un intento de `cat` fue denegado y no se reintentó: la configuración de Playwright se describe según `pruebas.md`); los respaldos; el resto de `index.js`; la 05-00 completa y su evidencia (solo los pasos que fijan las vistas); el resto de las iteraciones de la Épica 08, que no existen.

## Qué se comprobó (comandos de solo lectura)

| Qué | Comando o método | Resultado |
| :-- | :--------------- | :-------- |
| Base | `git log --oneline -1` y `git status --short` | `5514eb2`, árbol limpio |
| Puerto 8001 | `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8001/accounts/login/` | `000`: ningún servidor encendido (tampoco lo levanté) |
| Plantillas | `ls` de `pedidos/templates/pedidos/` y su subcarpeta `errors/` | 30 `.html` y 2 en `errors/` (la definición dice 28) |
| Librerías por plantilla | `grep` de `select2`, `summernote` y `Swal` en `pedido_form`, `pedido_list`, `pedido_detail` y `trabajo_semanal` | Solo `pedido_form.html` las usa (líneas 67, 145 y 354) |
| Tamaños | `wc -c` | `pedido_form.html` 37.977 B, `pedido_list.html` 18.673 B, `pedido_detail.html` 28.237 B, `trabajo_semanal.html` 18.234 B, `base.html` 23.412 B, `index.js` 39.043 B, `index.css` 9.578 B |
| Paginación del listado | Lectura de `views/pedidos.py` | `Paginator(pedidos, 10)` (línea 227) |
| Rutas del detalle | Lectura de `pedidos/urls.py` | `pedidos/<int:pk>/` (línea 17) y la redirección de `<int:pk>/` (línea 20) |
| Compresión y estáticos | Lectura de `settings.py` | Sin middleware de compresión (líneas 121-136); `STATIC_*` (252-253); `DEBUG` por variable de entorno (37) |
| Terminadores de línea | `grep -c` de CR y `od -c` del final de `registro-pendientes.md` | 0 CR (LF) y termina en salto de línea |

## Hallazgos de la redacción

1. **El detalle de pedido ya no está en `/<n>/`** (07-04): la 05-00 y la línea base cuentan `GET /N/`; la 08-01 debe medir `/pedidos/<n>/` para no sumar una redirección.
2. **«Nuevo pedido» pesa según los clientes de la base** (`forms.py:108`, `pedido_form.html:67`): con la base inventada casi vacía subestimaría justo la pantalla de AUD-04-005. Por eso la siembra (D3) no es un detalle.
3. **Todas las páginas descargan Select2, Summernote y SweetAlert2, aunque solo «Nuevo pedido» las use** (`base.html:37-38, 325-329`): al menos 16 peticiones y 12 externas por página, **expectativa** derivada del HTML, no medida.
4. **`<html class="dark">` está escrito en el HTML y `index.js` decide el modo después** (`base.html:3`, `index.js:43-54`): en modo claro el primer pintado puede ser oscuro [inferido]. El método informa los dos modos por separado.
5. **El peso de los recursos de otros dominios puede salir en cero** si el CDN no envía `Timing-Allow-Origin` [inferido; no verificado en ninguno de los cinco]. Sin resolverlo, la comparación con la 08-09 (todo del propio dominio) quedaría sesgada. Se agregó un sondeo previo y una salida condicionada (D1-C).
6. **El acceso ya guarda en caché lo compartido**, así que una «fría por vista» no es fría. El método reconstruye el peso y las peticiones en frío por URL única y solo mide tiempos fríos del acceso.
7. **El tercer puesto de las «tres vistas» es frágil** (146 contra 88 del formulario de pago, en una sola ventana de 34 días); los dos primeros son sólidos. «Nuevo pedido» no tiene conteo de uso.
8. **El panel es la primera pantalla tras ingresar y no se puede medir con el agente** (mantención diaria; hook).
9. **La «orden de siembra» tiene dos documentos que la dan por propuesta y ninguno la tiene:** `pruebas.md` (11.3, paso 4) y la fila cerrada de la 14-05 remiten a «la sección 4», donde no la encontré.
10. **La medición del navegador no puede explicar «unos 10 s»** de AUD-04-005 por sí sola: esa espera es del servidor tras una recarga o hibernación y de la red del cliente. La iteración avanza el hallazgo, no lo cierra.
11. **No hay herramienta para limitar la red ni el procesador** en el Playwright MCP instalado: las cifras valen en proporción (08-01 contra 08-09), no en absoluto.
12. **La 08-09 no tendrá el ruido de internet** (todo saldrá del propio servidor): parte de la mejora será quitar esa dependencia. Es un efecto real y un sesgo posible si no se lee con cuidado.
13. **`auditoria-tecnica.md:32` sigue remitiendo AUD-01-010 a la 05-04** (hoy 08-05). No lo edité.

## Decisiones

- **D1 a D8** (`PENDIENTE_DESARROLLADOR`, abiertas, cada una con opciones, pros, contras y una recomendada; ninguna resuelta): D1 herramienta (recomendada A, Playwright MCP, con salida condicionada a C); D2 vistas a medir (A: las tres más «Nuevo pedido», con el acceso como referencia fría); D3 siembra de `manzagrafica_e2e` (A: script nuevo en `scripts/diagnostico/`, que es **código nuevo**; B y C son las alternativas sin código); D4 estado de la caché (A: fría por el acceso y reconstruida por vista, y tibia); D5 ancho y modo (B: 1280 × 800, claro y oscuro); D6 repeticiones y estadístico (A: 5 tibias y 3 frías, mediana y rango); D7 qué es «listo para usar» y qué métricas (A); D8 contraste con producción por el desarrollador (A, una vez).
- **Supuestos S1 a S7** (míos, sin decisión): entorno de Docker y base migrada, nombres propuestos, dónde van las cifras, sin despliegue propio, nada de lo medido se toca, una sola versión de la aplicación y «las comprobaciones previas mandan».
- **Bloqueos:** D1 a D3 bloquean pasos; D4 a D7, la medición; D8 no bloquea.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `_planificacion/10_epicas/epica-08-frontend/iteracion-08-01-medicion-inicial-del-navegador.md` | Nuevo: la iteración (objetivo, conceptos, evidencia E1 a E8, vistas a medir con la justificación y sus límites, método repetible M1 a M11 con el script propuesto, tablas A a E vacías, hipótesis H1 a H6, límites, alcance, D1 a D8, supuestos S1 a S7, 17 pasos en cinco bloques, guardias, criterios, riesgos y contradicciones) |
| `_planificacion/99_bitacora/epica-08-frontend/bitacora-08-01-redaccion.md` | Nuevo: esta bitácora |
| `_planificacion/00_producto/registro-pendientes.md` | Sección 0 (resumen y «Última actualización»; la anterior pasa sin cambios a «Estados anteriores»), fila de la 08-01 de la sección 1, ocho filas nuevas al final de las abiertas de la sección 3 y una línea del historial de diciembre de 2026 |

**No se tocaron:** `AGENTS.md`, `DESIGN.md`, `README.md` de la raíz, `_planificacion/README.md`, `definicion-epica-08.md`, `decisiones.md`, `auditoria-tecnica.md`, `logica-de-negocio.md`, `pruebas.md`, `despliegue.md`, ni código, pruebas, plantillas, estáticos, migraciones, `.env`, `.claude/` ni `.mcp.json`. Las notas de estado de AUD-04-005, AUD-01-010 y AUD-03-005 y la sección 11.3 de `pruebas.md` quedan para la ejecución (pasos 14 y 15 de la iteración).

## Lo que no se pudo verificar

- **Que Playwright entregue FCP y LCP en Edge sin ventana**, que `browser_close` deje vacías la sesión y la caché, que el hook de `browser_evaluate` no pregunte por el script de lectura y que `browser_network_requests` coincida con la API de rendimiento: todo eso lo comprueba el paso 5 de la iteración, que **no se ejecutó**.
- **Si los cinco hosts externos envían `Timing-Allow-Origin`** (y, por tanto, informan su tamaño).
- **La configuración real de Playwright** (`.claude/mcp/playwright.config.json`, `.mcp.json`): no se pudo leer; se citó `pruebas.md`.
- **El valor de `DEBUG` del puerto 8001** (el `.env` no se lee).
- **Si PythonAnywhere comprime lo que sirve, con qué cabeceras de caché ni con qué protocolo**: no consta en ningún documento.
- **Los pesos reales** de Tailwind, de las fuentes y de las demás librerías, y si el «unos 400 KB» de la definición es comprimido o descomprimido.
- **Si el primer pintado en modo claro es oscuro** (E3).
- **Desde qué dispositivos entra el equipo del cliente**: el `access.log` lo diría y no se midió.
- **Cifras de hoy de clientes, productos y pedidos de la semana**: constan solo las del 2026-10-20 y el 2026-11-27.
- **La suite completa:** no se ejecutó (es una redacción).
- **Que no exista una propuesta de siembra en la sección 4 del registro**: busqué por «siembra» y variantes, no la leí entera.

## Pendientes y riesgos

- **Antes de ejecutar:** el desarrollador resuelve D1 a D8 y aprueba el inicio; enciende Docker y MySQL; y decide qué hacer si faltara `migrate` en `manzagrafica_e2e` (consulta).
- **No quitar orígenes de la lista blanca de Playwright antes de medir:** las 08-05 a 08-07 los proponen; la 08-01 los necesita abiertos.
- **Propuestas para la sección 4 del registro:** ninguna nueva. Lo que se vea al medir (por ejemplo, un recurso que falle) se anotará al ejecutar.
- **Riesgos principales** (detalle en la iteración): tamaño de los CDN sin informar, la red del día, el poco volumen de «Nuevo pedido», la caché fría que no lo es del todo, y la pérdida de un origen de la lista blanca antes de tiempo.

## Contadores

- **Registro, sección 3:** abiertas **125 → 133** (+8, D1 a D8); cerradas **155** (sin cambio). Se actualizó el encabezado `Abiertas o con algo pendiente (…)`.
- **Registro, «Estados anteriores»:** **220 → 221** entradas (la anterior pasa intacta al inicio).
