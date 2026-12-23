# Evidencia 08-06 · Tipografías e íconos autoalojados (partes A y B)

- **Fecha:** 2026-12-23
- **Pedido por:** Claude Code (Sonnet 5.6), al ejecutar la iteración 08-06
- **Criterios que dependen de esta evidencia:** los de las partes A y B en [los criterios de aceptación](../iteracion-08-06-tipografias-e-iconos-autoalojados.md). Desde aquí hasta «Lo que no se pudo verificar» va la parte A; la parte B está al final.
- **Marcas:** [consola PC] y [consola servidor] salida pegada o transcrita por el desarrollador; [captura] lo vio en una captura de su navegador; [dicho] lo afirmó él; [verificado] comprobación del agente en el repositorio local, de solo lectura; [derivado] cálculo sobre lo anterior; [inferido] deducción. **El agente no vio producción ni las capturas.**

> Este archivo existe solo porque el agente no pudo obtener estos datos por su cuenta. No lleva valores de cookies, nombres de usuarios ni datos de clientes.

## Qué intentó el agente

| Dato | Qué intentó en local | Por qué se necesita producción |
| :--- | :------------------- | :----------------------------- |
| Que `collectstatic` publique las fuentes con huella | Guardias G22 y G25 en verde; las huellas calculadas en una carpeta temporal | El `collectstatic` del servidor |
| Que las pantallas se vean igual | 96 volcados de cajas antes y después, con datos inventados ([bitácora](../../../99_bitacora/epica-08-frontend/bitacora-08-06-ejecucion.md)) | Datos reales, el teléfono y el servidor |
| Peticiones y pesos | Medidos en el servidor de pruebas | La compresión y las cabeceras de `/static/` son del servidor |
| `/favicon.ico` | 302 comprobado con `curl` en el 8001 | La respuesta y el nombre con huella del servidor |

## Antes del despliegue

| Dato | Resultado | Marca |
| :--- | :-------- | :---- |
| Pantallas, PDF y `favicon.ico` en local, antes de etiquetar | Sin errores | [dicho] |
| `DESIGN.md` | Actualizado (`373f13b`) | [dicho]; [verificado] que ese commit solo cambia `DESIGN.md` |
| `check --deploy` | Solo `W005` y `W021` | [consola PC] |
| Etiqueta | `v8.6-fuentes-locales`, publicada sobre `373f13b` | [consola PC]; [verificado] el commit |
| Comparador de cajas | 43.120 cajas y textos; 0 capturas sobre 1 px; desplazamiento máximo 0,1 px | [consola PC] |
| Comparación de imágenes | 1 de 8 difiere, en un contador con `animate-pulse`; revisada ampliada: mismo texto y forma, otra intensidad | [consola PC] |

## Preguntas y respuestas

Las preguntas son las del apartado «Despliegue, día 0, retroceso y evidencia» de la iteración. El procedimiento es `despliegue.md`, 3.30. Las horas son de Chile.

### P1 · Antes del checkout y ventana del Reload

- **Respuesta** [consola servidor]:
  - Árbol limpio, `v8.5-contraste-amarillo`, `staticfiles/` 3,9M.
  - 0 líneas `nivel=ERROR` en `server.log`: el registro rotó y las 9 anteriores están en `server.log.1`.
  - Inicio del despliegue: **09:11:12**. Un solo `Starting uWSGI`: **09:12:00** (48 s después [derivado]).

### P2 · `collectstatic` y disco

- **Respuesta** [consola servidor]:
  - 6 archivos copiados, 132 sin cambios y 106 post-procesados.
  - `staticfiles/`: **3,9M antes y 4,2M después**, unos 0,3M más [derivado de cifras redondeadas].
  - Huellas, iguales a las esperadas: `index.fce476aa96c7.css`, `tailwind.1fd78a40735a.css`, `inter-latin-variable.773c6eebe6f6.woff2` y `bebas-neue.5853435d21b1.woff2`.

### P3 · ¿Alguna pantalla se ve distinta o falla?

- **Respuesta** [dicho]: producción sin errores. Pantallas en claro y oscuro, teléfono (acceso, listado y menú) y PDF.
- No se informó qué pantallas se miraron en el computador.

### P4 · Red del navegador en «Nuevo pedido», sin caché

- **Respuesta** [captura], una sola muestra:

| Medida | Valor |
| :----- | :---- |
| Solicitudes | 17, de las que 2 son `data:`: **15 de red** (antes, 16) |
| Transferido / recursos | 394 kB / 938 kB |
| Hoja `css2` de Google Fonts | Ninguna |
| Documento | 117 kB; 22,3 kB transferidos: comprimido [inferido; no se leyó `Content-Encoding`] |
| Summernote | Pide su propia fuente a jsDelivr |

### P5 · Cabeceras del `woff2`

- **Respuesta** [consola PC], sobre el `woff2` de Inter con huella: **200**, `font/woff2`, 48.368 bytes, solo `Last-Modified`. **Sin `Cache-Control` ni `ETag`.**

### P6 · Caché

- **Respuesta** [captura]: con la caché activada, el `woff2`, `index.css`, `tailwind.css` e `index.js` responden **304** (unos 155 ms). El navegador vuelve a preguntar al servidor y no descarga de nuevo el archivo.
- No se informó si fue al navegar a otra pantalla o al recargar.

### P7 · Registros y `favicon.ico`

- **Respuesta** [consola servidor]:
  - `aplicacion_lista` **0,45 s**.
  - Un solo `Starting uWSGI` (09:12:00).
  - 0 errores; 0 coincidencias de `Traceback`, `TemplateSyntaxError` o `Missing staticfiles`.
- `/favicon.ico` [consola PC]: **302** a `/static/img/favicon.f0b0b950c4eb.svg`.

## Vistos en la consola del navegador

- En `/pagos/ingresar/`: `ReferenceError: $ is not defined` [captura]. Es **AUD-05-009**, anterior a este cambio; sigue abierto.
- Las violaciones de `font-src` que quedan son de Material Icons y de Summernote [captura]. La política está en observación y no bloquea nada.

## Lo que no se pudo verificar

- Safari y Firefox.
- El `Content-Encoding` del documento.
- Las cabeceras del `woff2` de Bebas Neue (solo se miró el de Inter).
- Si la revalidación con 304 ocurre al navegar o solo al recargar.
- `ready_in` de este arranque.
- Retroceso: no se usó [inferido].

---

# Parte B · Íconos SVG (`v8.7-iconos-svg`)

Las preguntas son las mismas del apartado «Despliegue, día 0, retroceso y evidencia» de la iteración. El procedimiento es `despliegue.md`, 3.31. Las horas son de Chile.

## Antes del despliegue

| Dato | Resultado | Marca |
| :--- | :-------- | :---- |
| Datos reales, controles y teléfono, antes de etiquetar | Sin errores | [dicho] |
| Documentos protegidos | Actualizados (`7a8c45d`) | [dicho]; [verificado] que ese commit solo cambia `AGENTS.md`, `DESIGN.md` y `README.md` |
| `check --deploy` | Solo `W005` y `W021` | [consola PC] |
| Etiqueta | `v8.7-iconos-svg`, publicada sobre `7a8c45d` | [consola PC]; [verificado] el commit |

## P1 · Antes del checkout y ventana del Reload

- **Respuesta** [consola servidor]:
  - Árbol limpio, `v8.6-fuentes-locales`, `staticfiles/` 4,2M.
  - 1 línea `nivel=ERROR`, de las 14:31:29: `registrador=root`, «OSError: write error» (AUD-04-004). Es anterior al despliegue.
  - Inicio del despliegue: **17:45:13**. Un solo `Starting uWSGI`: **17:45:42** (29 s después [derivado]).

## P2 · `collectstatic` y disco

- **Respuesta** [consola servidor]:
  - 114 archivos copiados, 135 sin cambios y 213 post-procesados.
  - Huellas, iguales a las esperadas: `index.e19bb4e1148c.css`, `tailwind.f3f8fee9ad3a.css` e `index.c372f5a2d3af.js`.
  - `staticfiles/`: **4,2M antes y 5,3M después**, unos 1,1M más [derivado de cifras redondeadas].

## P3 · ¿Alguna pantalla se ve distinta o falla?

- **Respuesta** [dicho]: producción sin errores. Navegador y teléfono, claro y oscuro, agregar y quitar un ítem sin guardar, paginación, orden y menú.
- No se informó pantalla por pantalla.

## P4 · Red del navegador, sin caché

- **Respuesta** [captura], una sola muestra, **del listado** (la pregunta pedía «Nuevo pedido»):

| Medida | Valor |
| :----- | :---- |
| Solicitudes | **13** |
| Transferido | 211 kB |
| Peticiones a Google | Ninguna |
| Documento | `Content-Encoding: gzip` |

## P7 · Registros

- **Respuesta** [consola servidor]:
  - `aplicacion_lista` **0,35 s**.
  - Un solo `Starting uWSGI` (17:45:42).
  - `nivel=ERROR`: 1, igual que antes.
  - 0 coincidencias de `Traceback`, `TemplateSyntaxError`, `Missing staticfiles` o `templatetags.iconos`.

P5 y P6 (cabeceras y caché de las fuentes) son de la parte A y no se repitieron.

## Lo que no se pudo verificar en la parte B

- Safari y Firefox.
- Un lector de pantalla real.
- La red y el tamaño del documento en «Nuevo pedido».
- El detalle de un pedido, Trabajo semanal, Estadísticas, «Base de Datos» y el PDF, por separado.
- `ready_in` de este arranque.
- Retroceso: no se usó [inferido].
