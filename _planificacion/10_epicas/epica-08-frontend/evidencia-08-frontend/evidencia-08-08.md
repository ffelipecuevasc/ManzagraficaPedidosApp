# Evidencia 08-08 · Política de seguridad de contenido estricta

- **Fecha:** 2026-12-24
- **Pedido por:** Claude Code (Claude Sonnet 5.6), al ejecutar la iteración 08-08
- **Criterios que dependen de esta evidencia:** F6, `check --deploy` y el día 0 en dos etapas de [la iteración](../iteracion-08-08-politica-de-contenido-estricta.md)
- **Procedimiento:** `docs/operacion/despliegue.md`, 3.33. Las horas son de Chile.
- **Marcas:** [consola PC] y [consola servidor] salida pegada o transcrita por el desarrollador; [captura] lo vio en una captura de su navegador; [dicho] lo afirmó él; [verificado] comprobación del agente en el repositorio local, de solo lectura; [derivado] cálculo sobre lo anterior; [inferido] deducción. **El agente no vio producción ni las capturas.**

> Este archivo existe solo porque el agente no pudo obtener estos datos por su cuenta. No lleva valores de cookies, nombres de usuarios, montos ni datos de clientes.

## Qué intentó el agente

| Dato | Qué hizo en local | Por qué se necesitaba al desarrollador |
| :--- | :---------------- | :------------------------------------- |
| F6 (superusuario y administrador) | Cabecera en el administrador, en la suite | Son pantallas de superusuario |
| `check --deploy` de producción | No se ejecutó: un hook bloqueó el comando que generaba la clave temporal | Lo corre en su equipo |
| Cabecera en producción | Medida contra el 8001 | El proxy de PythonAnywhere no está en local (S3) |
| `collectstatic` con huella | Guardias en verde | El del servidor es el que se publica |

## Antes del despliegue

| Dato | Resultado | Marca |
| :--- | :-------- | :---- |
| `python manage.py test pedidos` | 1317 pruebas, `OK`, 2 omitidas | [consola PC] |
| `check --deploy` de producción | Solo `W005` y `W021` | [consola PC] |
| Etiqueta | `v8.9-politica-estricta`, sobre `4d951b1` | [consola PC] |
| `4d951b1` respecto del bloque B (`fef9d3e`) | Solo `AGENTS.md` y `.env.example` | [verificado] `git show --stat` |
| `requirements.txt` y `pedidos/migrations` respecto de la `v8.8` | Sin cambios | [verificado] `git diff --stat 11fe18f 4d951b1` |

## Preguntas y respuestas

### P1 · Revisión local, bloqueando (incluye F6)

- **Respuesta** [dicho]: cabecera correcta; F6 con el `.sql` que la aplicación rechaza; «Respaldar BD», estadísticas de la base y administrador; un PDF y el botón «Ingresando…». Todo bien.
- No se informó el navegador, el modo ni el ancho.

### P2 · Línea base antes del checkout

- **Respuesta** [consola servidor]:
  - `v8.8-librerias-locales` y `git status` vacío.
  - `CSP_MODO=observar` presente en el `.env` (conteo: 1).
  - 1 línea `nivel=ERROR` en `server.log`.
  - `staticfiles/` 7,2M.

### P3 · Checkout, `collectstatic` y primer Reload

- **Respuesta** [consola servidor]:
  - Checkout: **11:32:37**. `Starting uWSGI` **11:35:06** (2 min 29 s después [derivado]).
  - `collectstatic`: 5 archivos copiados, 263 sin cambios y 112 post-procesados. Los 5 cuadran con lo que cambia en `static/` desde la `v8.8`: `acceso.js`, `pedido_envio.js`, `producto_bruto.js`, `index.js` y `tailwind.css` [verificado, `git diff --stat`].
  - `aplicacion_lista` **0,60 s**.
  - Huellas presentes: `acceso.e454bbb17237.js`, `index.d0a59fb24ccb.js`, `pedido_envio.3443a88e6c84.js`, `producto_bruto.6535d59c4e22.js` y `tailwind.49d88f0b4733.css`. Las cinco coinciden con los archivos de `4d951b1` [verificado, md5].
  - Después: `nivel=ERROR` 1, 0 `Missing staticfiles` y `staticfiles/` 7,3M.

### P4 · Cabeceras en las dos etapas

- **Respuesta** [captura], panel, escritorio y modo oscuro:

| Etapa | Hora | Cabecera que llega |
| :---- | :--- | :----------------- |
| 1 · Observando | 11:39:43 (14:39:43 GMT) | `Content-Security-Policy-Report-Only` |
| 2 · Bloqueando | 11:44:45 (14:44:45 GMT) | `Content-Security-Policy`, sin `…-Report-Only` |

- **Directivas** [captura]: las nueve de antes más `frame-ancestors 'none'`. Son las diez de `settings.py` [derivado]:

```text
default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self';
connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'
```

  (Lista tomada del código de la etiqueta [verificado]; no es una transcripción de la captura.)
- En las dos etapas: las mismas cifras, gráfico y barras; 6 solicitudes y 103 kB.

### P5 · Recorrido en las dos etapas

- **Respuesta** [dicho]: hizo todo el paso a paso de ambas etapas (recorridos, claro, oscuro y teléfono) y todo salió bien.
- `CSP_MODO=observar` se agregó antes del checkout y se quitó para la etapa 2.
- «Restaurar BD» en producción: solo mirada la pantalla. Sin un archivo elegido el diálogo no se abre.
- **No se informó** el conteo de infracciones por pantalla.

### P6 · Después de la etapa 2

- **Respuesta** [consola servidor]:

| Comando | Resultado |
| :------ | :-------- |
| `grep -c '^CSP_MODO=' .env` | 0 (sin definir: bloquea) |
| Último `Starting uWSGI` | 11:44:23 (14:44:20 en la hora interna, UTC) |
| `grep -c "nivel=ERROR"` | 1, igual que antes |
| `grep -c "Missing staticfiles"` | 0 |

- La hora que muestra cada línea de la consola es UTC y marca cuándo apareció el aviso de la consola, no cuándo se escribió el comando [inferido].

## Lo que no se pudo verificar

- Safari, Firefox y un lector de pantalla real.
- Las páginas 404 y 500 reales en producción. En local, la 500 se miró con una muestra y **la 404 no se abrió en un navegador**: la cubren la suite (cabecera) y las guardias (sin código en línea).
- El diálogo de «Restaurar BD» en producción.
- El botón «Guardando…» del pedido durante el envío (lo fija G48).
- `aplicacion_lista` y `ready in` del segundo Reload, y que cada Reload haya dado un solo `Starting uWSGI` (se mostró solo el último).
- Cuántas filas guardadas en producción traen HTML ejecutable (E5): no se contó. La limpieza al pintar las cubre.
- Retroceso: no se usó [inferido].
