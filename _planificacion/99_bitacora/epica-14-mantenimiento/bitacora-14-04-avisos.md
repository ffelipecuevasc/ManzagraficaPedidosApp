# Bitácora 14-04 · Avisos y respuestas del cliente (RUT del cliente y folio de cotización)

- **Fecha:** 2026-11-28
- **Agente:** Claude Code (Sonnet 5.5)
- **Estado final:** En revisión (parte documental cerrada; el commit lo hace el desarrollador)
- **Estado de la iteración 14-04:** sin cambios: **Terminada (2026-11-28) · verificada en producción** ([bitacora-14-04-cierre](bitacora-14-04-cierre.md)).
- **Alcance:** solo documentos. Sin código, commit, etiqueta, consultas a bases ni despliegue. No se redactó la 14-05 ni se empezó la Épica 05.
- **Rótulos:** **[dicho]** dicho por el desarrollador, sin salida (no comprobado); **[consola]** salida informada por el desarrollador; **[doc]** documento.
- **Por qué una bitácora nueva:** las bitácoras entregadas no se editan sin necesidad (`_planificacion/README.md`, 5.4). La del cierre solo recibe las marcas de «reemplazado» en lo que este registro resuelve.

## Resumen

El desarrollador informó el 2026-11-28 los avisos al dueño y las respuestas del cliente que la evidencia dejó en «No informado» (A0, filas 3, 3b, 4 y 5). Quedan registrados como **dicho, no comprobado**. También decidió el orden pendiente: **14-05 primero y después la Épica 05**.

## Qué se registró

| Fila de A0 | Dato | Rótulo |
| :--------- | :--- | :----- |
| 3 | Aviso al dueño por WhatsApp el 2026-11-28, **con la 14-04 ya desplegada** (posterior al despliegue). La hora no se anota: decisión del desarrollador, la conversación sigue abierta. El dueño está consciente de todo | [dicho] |
| 3b | El dueño está consciente de no crear clientes ni cotizaciones durante una actualización. **No consta si ese aviso fue anterior al despliegue**; no se supone | [dicho] |
| 4 | Respuestas del cliente: (1) todo cliente debe tener RUT; (2) los clientes antiguos piden su RUT real al editarse y, mientras no se editen, conservan `00.000.000-0`; (3) prefiere completarlos al ir editando; (4) le acomoda que las cotizaciones antiguas (2 a 34) conserven su número y las nuevas partan en 1000 | [dicho] |
| 5 | La hora de poco uso la fijó el desarrollador con el cliente en una conversación de febrero de 2026 (día no informado). El Reload fue a las 01:19:44, hora de Chile | [dicho] la fijación; [consola] el Reload |

**Contenido del aviso al dueño (seis puntos; sin su texto completo ni datos de clientes) [dicho]:**

1. Los 872 clientes antiguos tienen el marcador `00.000.000-0`.
2. Sus cotizaciones y sus PDF lo muestran.
3. El RUT es obligatorio también en el modal de cliente rápido.
4. Folios: las antiguas conservan su número (2 a 34); las nuevas parten en 1000, sin reutilizar números.
5. `Ctrl+F5` en cada equipo.
6. No hay columna ni filtro de pendientes.

## Efectos sobre los documentos

- **Columna RUT y filtro «RUT por completar»** (propuesta del 2026-11-20, registro, sección 4): **no fue pedida por el cliente.** Prefiere completar los RUT al ir editando (respuesta 3). Queda **como propuesta, sin iteración**; no se borra. Se anotó la preferencia del cliente junto a la propuesta.
- **«Avisos y respuesta del cliente»** sale de los pendientes abiertos de la 14-04 y del registro (tachado, con enlace a esta bitácora).
- La desviación 2 de la evidencia y la 3 de la bitácora de cierre quedan con su efecto actualizado: ya no son «si los avisos se dieron, no consta», sino «constan como dichos»; el momento de la fila 3b y la fecha de las respuestas siguen sin constar.

## Decisión [dicho, 2026-11-28]

**El orden es la 14-05 primero y luego la Épica 05.** Cierra el `PENDIENTE_DESARROLLADOR` del orden (registro, sección 3). No se redactó la 14-05 (sigue «Sin redactar»; el número se fija al redactarla) ni se empezó nada de la Épica 05. Sin RDA: es un orden de ejecución, como el de la 14-04 sobre la Épica 05 (decisión del 2026-11-27).

## Qué sigue sin constar

- La hora del aviso al dueño (decisión del desarrollador).
- Si el aviso de no crear clientes ni cotizaciones fue anterior al despliegue.
- La fecha de las respuestas del cliente respecto del despliegue.
- El día exacto de la conversación de febrero de 2026.
- El texto de los avisos (no se pide: no se copia).

## Archivos de este registro

| Archivo | Cambio |
| :------ | :----- |
| `../../10_epicas/epica-14-mantenimiento/evidencia-14-mantenimiento/evidencia-14-04.md` | Estado; A0, filas 3, 3b, 4 y 5; contenido del aviso; desviación 2; «Qué no consta» |
| `_planificacion/99_bitacora/epica-14-mantenimiento/bitacora-14-04-cierre.md` | Pendientes abiertos y desviación 3: lo reemplazado, tachado |
| `_planificacion/10_epicas/epica-14-mantenimiento/iteracion-14-04-rut-del-cliente-y-folio-de-cotizacion.md` | Nota en «Resultado del cierre» |
| `_planificacion/10_epicas/epica-14-mantenimiento/definicion-epica-14.md` | Próximo hito y fila de la 14-05 |
| `_planificacion/00_producto/registro-pendientes.md` | Iteración activa, próximo hito, sección 3, sección 4 e historial |
| Esta bitácora (nueva) | |

`auditoria-tecnica.md` y `decisiones.md`: sin cambios. No hay hallazgo nuevo y la decisión del orden no cambia una regla del negocio ni la arquitectura.

## Commit sugerido

`Épica 14 - Iteración 14-04: registra avisos al dueño y respuestas del cliente (dicho) y fija el orden: primero la 14-05 y luego la Épica 05` (143 caracteres)
