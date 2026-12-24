# Evidencia 08-07 · Librerías JavaScript sin CDN

- **Fecha:** 2026-12-23
- **Pedido por:** Claude Code (Claude Opus 5.6), al ejecutar la iteración 08-07
- **Criterios que dependen de esta evidencia:** F6 y el día 0 de [la iteración](../iteracion-08-07-librerias-javascript-sin-cdn.md)
- **Procedimiento:** `docs/operacion/despliegue.md`, 3.32. Las horas son de Chile.
- **Marcas:** [consola PC] y [consola servidor] salida pegada o transcrita por el desarrollador; [captura] lo vio en una captura de su navegador; [dicho] lo afirmó él; [verificado] comprobación del agente en el repositorio local, de solo lectura; [derivado] cálculo sobre lo anterior; [inferido] deducción. **El agente no vio producción ni las capturas.**

> Este archivo existe solo porque el agente no pudo obtener estos datos por su cuenta. No lleva valores de cookies, nombres de usuarios ni datos de clientes.

## Qué intentó el agente

| Dato | Qué hizo en local | Por qué se necesitaba al desarrollador |
| :--- | :---------------- | :------------------------------------- |
| «Restaurar BD» | Guardia G36 sobre el código | No puede elegir archivos en el navegador |
| Peso transferido | Medido sin compresión | La compresión y la caché son del servidor |
| `collectstatic` con huella | Guardia G22 en verde | El del servidor es el que se publica |

## Antes del despliegue

| Dato | Resultado | Marca |
| :--- | :-------- | :---- |
| F6, «Restaurar BD» con un `.sql` que la aplicación rechaza | Ver P1 | [dicho] |
| Pedido, cotización, pago y producto con datos reales | Correctos | [dicho] |
| Documentos protegidos | Actualizados (`11fe18f`) | [verificado] que ese commit solo cambia `AGENTS.md`, `DESIGN.md` y `README.md` |
| `check --deploy` | Solo `W005` y `W021` | [consola PC] |
| Etiqueta | `v8.8-librerias-locales`, sobre `11fe18f` | [consola PC] |
| `requirements.txt` y `pedidos/migrations` respecto de la `v8.7` | Sin cambios | [verificado] `git diff --stat 7a8c45d 11fe18f` |

## Preguntas y respuestas

### P1 · F6 en local

- **Respuesta** [dicho]: Enter abre el aviso; Escape y «Cancelar» no envían (sin `POST`); al confirmar muestra «Restaurando…» y rechaza el archivo.
- No se informó el modo (claro u oscuro), el ancho ni si «Cancelar» queda enfocado. En el teléfono no consta.

### P2 · F6 en la versión `v8.7`: ¿Enter se saltaba el aviso?

- **No informado.** El diálogo que lo corrige ya está en producción.

### P3 · Antes del checkout

- **Respuesta** [consola servidor]:
  - `v8.7-iconos-svg`, `git status` vacío, `staticfiles/` 5,3M.
  - 1 línea `nivel=ERROR` en `server.log`.

### P4 · `collectstatic` y disco

- **Respuesta** [consola servidor]:
  - 18 archivos copiados, 247 sin cambios y 118 post-procesados. Los 18 cuadran con los 15 de `static/vendor/` (14 y el manifiesto), `index.js`, `restaurar_bd.js` y `tailwind.css` [derivado].
  - `staticfiles/`: **5,3M antes y 7,2M después**, unos 1,9M más [derivado de cifras redondeadas].

### P5 · Horas y huellas

- **Respuesta** [consola servidor]:
  - Checkout: **20:50:49**. Un Reload, `Starting uWSGI` **20:51:20** (31 s después [derivado]).
  - `aplicacion_lista` **0,33 s**.
  - Huellas presentes: `index.c86c0ef218de.js`, `restaurar_bd.25d899e97cfc.js`, `tailwind.198025814a50.css`, `jquery.min.2c872dbe60f4.js` y `select2.min.7c98b05dd4f3.js`. Las cinco coinciden con los archivos de `HEAD` [verificado, md5].

### P6 · Red del navegador, sin caché

- **Respuesta** [captura], una sola muestra por pantalla, escritorio y modo oscuro:

| Pantalla | Solicitudes | Transferido | Recursos | `DOMContentLoaded` | Carga | Librerías |
| :------- | :---------- | ----------: | -------: | -----------------: | ----: | :-------- |
| Listado de pedidos | 6 | 104 kB | 304 kB | 1,20 s | 1,55 s | Sin jQuery |
| «Nuevo pedido» | 14, de ellas 2 `data:` (12 de red) | 223 kB | 720 kB | 2,08 s | 2,23 s | jQuery, Select2 y Summernote |
| «Registrar pago» | 10, de ellas 1 `data:` (9 de red) | 173 kB | 498 kB | 1,86 s | 2,08 s | jQuery y Select2, sin Summernote |

- El listado en la `v8.7` daba 13 solicitudes y 211 kB ([evidencia 08-06](evidencia-08-06.md), parte B, P4).
- Cada pantalla pide las librerías de la tabla E2 de la iteración [derivado].
- **Con caché: no informado.**

### P7 · Cabeceras de un `.js` de `vendor/`

- **No informado:** ni `Content-Encoding` ni `Cache-Control`.

### P8 · Peticiones a otros dominios y consola

- **Respuesta** [dicho]:
  - Consola sin errores y ninguna petición a otro dominio.
  - Buscadores y editor en «Nuevo pedido», sin guardar.
  - «Registrar pago» sin «$ is not defined».
  - «Restaurar BD»: solo mirada la pantalla, como pide `despliegue.md`, 3.32. **El diálogo no se abrió en producción.**
  - Nada se ve distinto.

### P9 · Registros después

- **Respuesta** [consola servidor]: `nivel=ERROR` 1, igual que antes; 0 `Missing staticfiles`.

## Lo que no se pudo verificar

- Teléfono y modo claro en producción.
- Safari, Firefox y un lector de pantalla real.
- El diálogo de «Restaurar BD» en producción.
- La carga con caché, la compresión y las cabeceras de los archivos de `vendor/`.
- En producción, «Nuevo producto», «Nueva cotización» y «Editar pago», por separado.
- `ready_in` de este arranque.
- Retroceso: no se usó [inferido].
