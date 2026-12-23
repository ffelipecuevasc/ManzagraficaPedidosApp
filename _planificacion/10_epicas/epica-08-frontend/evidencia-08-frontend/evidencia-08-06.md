# Evidencia 08-06 · Tipografías e íconos autoalojados (parte A)

- **Fecha:** 2026-12-23
- **Pedido por:** Claude Code (Sonnet 5.6), al ejecutar la parte A de la iteración 08-06
- **Criterios que dependen de esta evidencia:** los de la parte A en [los criterios de aceptación](../iteracion-08-06-tipografias-e-iconos-autoalojados.md). La parte B no se ha empezado.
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
