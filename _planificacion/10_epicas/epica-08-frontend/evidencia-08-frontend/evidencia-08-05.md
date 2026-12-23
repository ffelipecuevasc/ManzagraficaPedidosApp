# Evidencia 08-05 · Compilación local de Tailwind (partes A y B)

- **Fecha del pedido:** 2026-12-22
- **Pedido por:** Claude Code (Sonnet 5.6), al redactar y ejecutar la iteración 08-05
- **Criterios que dependen de esta evidencia:** los tres de producción de la parte A en [los criterios de aceptación](../iteracion-08-05-compilacion-local-de-tailwind-con-pnpm.md): estáticos con huella (P5), disco sumado (P2) y día 0 conforme (P1 a P7).
- **Marcas:** [consola] salida pegada o transcrita por el desarrollador; [captura] lo vio en una captura de su navegador; [dicho] lo afirmó él; [derivado] cálculo sobre lo anterior; [inferido] deducción. **El agente no vio producción ni las capturas.**

> Este archivo existe solo porque el agente no pudo obtener estos datos por su cuenta. No lleva valores de cookies, nombres de usuarios ni datos de clientes.

## Qué intentó el agente

| Dato | Qué intentó en local | Por qué se necesita producción |
| :--- | :------------------- | :----------------------------- |
| Que `collectstatic` arme el manifiesto y que las pantallas pidan los estáticos con huella | Guardia G22 en verde; el nombre de `tailwind.css` calculado desde el archivo | El `collectstatic` del servidor, con su `staticfiles/` y su `.env` |
| Que las pantallas se vean igual | 96 capturas antes y después, comparadas con `comparar_estilos.py`, con datos inventados | Datos reales, el teléfono y el servidor |
| Peso y peticiones | Medidos en local contra el CDN antiguo (08-01) y con la hoja compilada | La compresión y las cabeceras de `/static/` son del servidor |
| Disco sumado | 1,42 MiB medidos en local para las copias con huella, sin `tailwind.css` | La cuota y el sistema de archivos son del servidor |
| Cookies `_ga` (AUD-05-020) | No existen en local | Se vieron sobre el dominio de producción |

## Preguntas y respuestas

Las preguntas son las de la iteración («Preguntas de evidencia»). El procedimiento es `despliegue.md`, 3.28.

### P1 · Antes del checkout y ventana del Reload

- **Respuesta** (2026-12-22, hora de Chile) [consola]:
  - `git status --short` vacío antes; `git describe --tags` → `v8.3-plantillas-carpetas`.
  - `SEGURIDAD_PRODUCCION=True`, confirmada con `grep`.
  - Inicio del despliegue: **22:49:59**. Un solo `Starting uWSGI`: **22:50:47** (48 s después [derivado]).

### P2 · `collectstatic` y disco

- **Respuesta** [consola]:
  - `1 static file copied, 133 unmodified, 134 post-processed`. `staticfiles/staticfiles.json` presente.
  - `du -sh staticfiles`: **1,9M antes y 3,9M después**, es decir, unos **2,0M** más [derivado de cifras redondeadas].
- **Contra lo estimado:** la iteración estimaba **1,42 MiB**, medidos en local **sin** `tailwind.css`. Sus dos copias (la original y la con huella) suman 171.398 bytes (0,16 MiB), así que el contenido esperado era cercano a 1,59 MiB [derivado]. La diferencia restante, cerca de 0,4 MiB, podría venir de los bloques de disco que cuenta `du` y de su redondeo [inferido, no medido]. Los 2,0M son el 0,4 % de la cuota de 512 MiB [derivado].

### P3 · ¿Alguna pantalla se ve distinta?

- **Respuesta** [dicho]: acceso, listado, «Nuevo pedido», un detalle, Estadísticas y «Base de Datos», en modo claro y oscuro, **también en el teléfono: sin diferencias ni errores**.

### P4 · Red del navegador en «Nuevo pedido», sin caché

- **Respuesta** (Edge) [captura], **una sola muestra**:

| Medida | Valor |
| :----- | :---- |
| Filas en la pestaña Red | 18, de las que 2 son `data:`: **16 de red** |
| Transferido / recursos | 390 kB / 945 kB |
| `DOMContentLoaded` / carga | 1,61 s / 1,66 s |
| `tailwind.css` | 14,0 kB transferidos; 85,7 kB |
| `index.css` e `index.js` | Con huella en el nombre |
| Peticiones al CDN de Tailwind | Ninguna |

- **Contra la línea base de la 08-01, que fue local** (tablas B y C de su [bitácora](../../../99_bitacora/epica-08-frontend/bitacora-08-01-ejecucion.md)): solo se comparan la cantidad de peticiones y la parte de Tailwind. **Los totales no se comparan.**

| | 08-01 (local, CDN) | `v8.4` (producción) |
| :-- | :--: | :--: |
| Peticiones en «Nuevo pedido» | 17 | 16 |
| Tailwind transferido | 146,5 kB (2 peticiones: la redirección y el compilador) | 14,0 kB |
| Tailwind sin comprimir | 510,0 kB | 85,7 kB |

### P5 · Huella y cabeceras de `tailwind.css`

- **Respuesta** [consola]: `tailwind.1e1745f07f60.css` responde **200**, con `Content-Encoding: gzip`, `Vary` y `Last-Modified`. **Sin `Cache-Control`, `Expires` ni `ETag`.**
- El nombre es el que se había calculado desde el archivo del repositorio [derivado].

### P6 · Registros

- **Respuesta** [consola]:
  - `aplicacion_lista` **0,52 s** (el anterior, 0,41 s).
  - `nivel=ERROR`: **9 antes y 9 después**.
  - **0** coincidencias de `Traceback`, errores de plantilla o de manifiesto desde el inicio.
  - `ready_in` **no se leyó**.
  - La primera consulta de `Starting uWSGI` mostró la línea de las **16:07:45** (la del despliegue anterior); repetida a las **02:02 UTC** (23:02 de Chile [derivado]) mostró la de las 22:50:47. **Causa no investigada.**

### P7 · Cookies (AUD-05-020)

- **Respuesta** [captura]: en «Aplicación» > «Cookies» solo aparecen `csrftoken` y `sessionid`. **Ninguna `_ga`.**
- No se informó si antes se borraron las cookies del sitio, como pedía la pregunta.

## Lo que no se pudo verificar

- Safari y Firefox.
- El tiempo de respuesta y de pintado en producción más allá de la única muestra de P4.
- `ready_in` de este arranque.
- El nombre con huella de `favicon.svg` en producción (P4 nombra `tailwind.css`, `index.css` e `index.js`).
- Cómo decide el navegador cuánto guardar en caché los estáticos sin `Cache-Control` [inferido: con su propia regla a partir de `Last-Modified`; con nombres con huella, un cambio de contenido cambia la dirección].

**Nota 2026-12-23:** Safari y Firefox se revisaron después, junto con la parte B (abajo) [dicho].

## Parte B · `v8.5-contraste-amarillo` (2026-12-23)

Contraste del texto amarillo en modo claro (AUD-02-017) y respaldo de Bebas Neue (AUD-02-018). El procedimiento es `despliegue.md`, 3.29. Además de las marcas de arriba: [verificado] es una comprobación del agente en el repositorio local, de solo lectura.

### Antes del despliegue

| Dato | Resultado | Marca |
| :--- | :-------- | :---- |
| Revisión local con datos propios, claro y oscuro, escritorio y 360 px | Sin errores | [dicho] |
| `DESIGN.md` | Actualizado y con commit del desarrollador (`28b7e8e`) | [dicho]; [verificado] que ese commit solo cambia `DESIGN.md` |
| `check --deploy` | Solo `W005` y `W021` | [consola PC] |
| Etiqueta | `v8.5-contraste-amarillo`, anotada y publicada: objeto `eef5845`, commit `28b7e8e` | [consola PC]; [verificado] el objeto y el commit |
| Estáticos, dependencias y migraciones desde `v8.4-tailwind-local` | Cambian solo `static/css/index.css` y `static/css/tailwind.css`; `requirements.txt` y `pedidos/migrations`, sin cambios | [verificado] |

### Despliegue en el servidor (hora de Chile)

| Dato | Resultado | Marca |
| :--- | :-------- | :---- |
| Línea base | Árbol limpio, `v8.4-tailwind-local`, `staticfiles/` 3,9M, 9 líneas `nivel=ERROR` | [consola] |
| Inicio y checkout | 00:33:58; checkout a `v8.5-contraste-amarillo` | [consola] |
| `collectstatic` | 2 copiados, 132 sin cambios, 102 post-procesados | [consola] |
| Huellas | `/static/css/tailwind.7c90b0111c9d.css` y `/static/css/index.52950b4ef766.css`, iguales a las esperadas | [consola] |
| Reload | Uno, con una sola línea `Starting uWSGI` a las 00:34:27 (29 s después del inicio [derivado]) | [consola] |
| Arranque | `aplicacion_lista` 0,48 s | [consola] |
| Registros | `nivel=ERROR` 9, igual que antes; 0 coincidencias de `Traceback`, `TemplateSyntaxError` o `Missing staticfiles` | [consola] |
| Disco | `staticfiles/` 3,9M | [consola] |

### Pantallas en producción, sin guardar datos

| Qué se miró | Resultado | Marca |
| :---------- | :-------- | :---- |
| Modo claro: listado, «Nuevo pedido», un detalle, Trabajo semanal y Estadísticas | Texto café; fondos amarillos igual | [dicho] |
| Modo oscuro | Sin cambios | [dicho] |
| Puntero en «Historial de pagos» | Correcto | [dicho] |
| Los dos CSS con huella | Responden 200 | [dicho] |
| Teléfono: listado y menú | Sin problemas | [dicho] |
| Teléfono: las demás pantallas | Realizado; no se informaron problemas | [dicho] |
| Safari, Firefox y el PDF | Realizado; no se informaron problemas | [dicho] |

De las dos últimas filas no se informó qué pantallas, qué versiones de navegador ni si fue en producción o en local.

### No verificado (parte B)

- El contraste en producción: se midió solo en local, con datos inventados ([bitácora de ejecución](../../../99_bitacora/epica-08-frontend/bitacora-08-05-ejecucion.md), quinto tramo).
- El puntero sobre los cuatro botones de creación rápida de los formularios de pedido y cotización, en particular.
- `ready_in` de este arranque y las cabeceras de `/static/`.
- Por qué `collectstatic` informó 102 post-procesados (en la `v8.4` fueron 134).
- Retroceso: no se usó [inferido].
