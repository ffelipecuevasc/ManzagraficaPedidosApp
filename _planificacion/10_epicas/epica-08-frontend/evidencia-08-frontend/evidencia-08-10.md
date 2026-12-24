# Evidencia 08-10 · Candado de precio y aviso de descuento

- **Fecha:** 2026-12-24
- **Pedido por:** Claude Code (Claude Sonnet 5.6), al cerrar la iteración 08-10
- **Criterios que dependen de esta evidencia:** el día 0 en producción de [la iteración](../iteracion-08-10-candado-de-precio-y-aviso-de-descuento.md) y la revisión local previa
- **Procedimiento:** `docs/operacion/despliegue.md`, 3.34. Las horas son de Chile, salvo que se diga otra cosa.
- **Marcas:** [consola PC] y [consola servidor] salida pegada o transcrita por el desarrollador; [dicho] lo afirmó él; [verificado] comprobación del agente en el repositorio local, de solo lectura; [derivado] cálculo sobre lo anterior; [inferido] deducción. **El agente no vio producción.**

> Este archivo existe solo porque el agente no pudo obtener estos datos por su cuenta. No lleva nombres de usuarios, montos ni datos de clientes.

## Antes del despliegue

| Dato | Resultado | Marca |
| :--- | :-------- | :---- |
| Revisión local | Sin errores, incluidas la rueda del ratón y Enter en una fila | [dicho] |
| Agregados fuera de D1 a D11 (vaciar una fila recupera su precio; borde segmentado; texto para el usuario común) | Aceptados | [dicho] |
| Cuentas del sistema | Una sola, de superusuario | [dicho] |
| Uso en teléfono | Nadie usa la aplicación en teléfono; el campo angosto a 360 px queda para la Épica 15 | [dicho] |
| `DESIGN.md` | Actualizado por el desarrollador en `8f498f5` (4 líneas) | [verificado] `git show --stat` |
| `compilar_css.py` y `git status` | Sin cambios pendientes | [consola PC] |
| `python manage.py test pedidos` | 1.327 pruebas `OK`, 2 omitidas, 1.346 s | [consola PC] |
| `makemigrations --check --dry-run` | Sin cambios | [consola PC] |
| `check --deploy` de producción | Solo `W005` y `W021` | [consola PC] |
| Etiqueta | `v8.10-candado-de-precio`, anotada, sobre `8f498f5`, publicada | [consola PC]; objeto `14c93c6` sobre `8f498f5` [verificado, `git rev-parse`] |
| `requirements.txt` y `pedidos/migrations` respecto de la `v8.9` | Sin cambios | [consola PC] y [verificado] |

## Despliegue

| Dato | Resultado | Marca |
| :--- | :-------- | :---- |
| `git describe --tags` antes | `v8.9-politica-estricta` | [consola servidor] |
| Hora pedida antes del checkout | 16:19:56 | [consola servidor] |
| `git describe --tags` después del checkout | `v8.10-candado-de-precio` | [consola servidor] |
| `collectstatic` | 2 copiados, 266 sin cambios, 112 post-procesados | [consola servidor] |
| Los 2 copiados | Cuadran con lo que cambia en `static/` desde la `v8.9`: `index.js` y `tailwind.css` | [derivado] de `git diff --stat` [verificado] |
| `check` | Sin problemas | [consola servidor] |
| `Starting uWSGI` | 16:20:47 (51 s después de la hora anotada antes del checkout [derivado]) | [consola servidor] |
| `aplicacion_lista` | **0,22 s** | [consola servidor] |

## Después (revisión de las 16:25:30)

| Comando | Resultado | Marca |
| :------ | :-------- | :---- |
| Conteo de `nivel=ERROR` en `server.log` | 1 | [consola servidor] |
| Conteo de `Missing staticfiles` | 0 | [consola servidor] |
| Fecha de la línea `nivel=ERROR` (salida pegada, consola de las 19:29, que es UTC [inferido]) | `2026-12-23 14:31:29` | [consola servidor] |

**La línea base no quedó registrada:** ni el conteo de `nivel=ERROR` ni `git status --short` antes del checkout. No se reconstruyen.

- **Referencia, no línea base:** el despliegue de la 08-08 registró 1 línea `nivel=ERROR` antes y después ([evidencia-08-08](evidencia-08-08.md), P2 y P6) [verificado en documentos].
- La única línea que hay hoy está fechada el día anterior a este despliegue, así que **desde el despliegue no se escribió ningún `nivel=ERROR`** en ese archivo [derivado].

## Día 0, sin guardar, con la consola del navegador

| Pantalla | Resultado | Marca |
| :------- | :-------- | :---- |
| Pedido nuevo | Precio cerrado; abierto y bajado más de 15 %, aparece el aviso; al desmarcar vuelve el precio de lista | [dicho] |
| Editar un pedido existente | Los precios guardados se ven iguales | [dicho] |
| Cotización nueva | Precio cerrado, con casilla y sin aviso | [dicho] |
| Modo claro y oscuro | Legibles | [dicho] |
| Consola del navegador | Sin errores | [dicho] |

- **El teléfono, previsto en el plan del día 0, no se revisó** [dicho]: nadie usa la aplicación en teléfono.
- No se informó el navegador ni el ancho.

## Lo que no se pudo verificar

- Lector de pantalla, Safari, Firefox y un teléfono real.
- **Guardar un pedido en producción con la versión nueva.** El día 0 fue sin guardar.
- Cuántas filas de pedidos antiguos muestran el aviso: no se informó.
- `staticfiles/`, `ready in`, las huellas publicadas y que haya sido un solo `Starting uWSGI` (se informó una hora).
- Si se avisó del cambio a quien usa el sistema (`despliegue.md`, 3.34).
- Retroceso: no se usó [inferido].
