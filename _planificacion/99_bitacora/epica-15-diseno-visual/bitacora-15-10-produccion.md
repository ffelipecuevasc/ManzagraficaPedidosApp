# Bitácora 15-10 · Revisión final, limpieza y medición · Producción y cierre

- **Fecha:** 2026-12-30
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** la 15-10 y la Épica 15 quedan `Terminadas`, con salvedades.
- **Commit base:** `f8dd1c7`, con `main` limpio.

## Resumen

La 15-10 se desplegó el 2026-12-30 como `v15.10-cierre-visual` (commit `f8dd1c7`) y se verificó en producción, sin retroceso. El respaldo se generó, se verificó en el PC y se comparó con el del servidor antes del checkout. El desarrollador aprobó la Épica 15 [dicho]; los siete criterios de término de la épica se cumplen, con las salvedades de abajo. Solo documentos.

Marcas: [consola] es una salida que pegó el desarrollador; [dicho], lo que informó; [derivado], un cálculo o una conclusión sobre esos datos; [verificado], comprobado por el agente en el repositorio. El agente no accedió a producción.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| Este archivo | Nuevo |
| `iteracion-15-10-revision-final.md` | `Terminada`, los dos criterios que faltaban |
| `definicion-epica-15.md` | `Terminada`, versión en producción, comprobación de los criterios de término y nota |
| `bitacora-15-10-c.md` | Nota que remite a este archivo |
| `docs/operacion/despliegue.md` | 3.44 (estado y resultado) y fila de la sección 5 |
| `auditoria-tecnica.md` | Nota del despliegue |
| `registro-pendientes.md` | Cierre de la 15-10 y de la épica, pendientes e historial |

## Verificación

### En el PC, antes de etiquetar (2026-12-30) [consola del desarrollador]

- CSS de 79.985 bytes con huella `f789b2ae2b44`.
- Suite completa: 1.622 pruebas `OK` (2 omitidas, 1.430 s); `check` limpio; sin migraciones; `check --deploy` solo con `W005` y `W021`.
- 25 archivos de la aplicación, todos `M`.
- Etiqueta `v15.10-cierre-visual` (objeto `a9f4d773`) sobre el commit `f8dd1c7` [verificado con `git rev-parse`].

### Producción (2026-12-30, hora de Chile)

| # | Comprobación | Resultado |
| :- | :----------- | :-------- |
| P1 | Línea base, 19:58:16 | `git status` limpio, `v15.9-formularios`; `nivel=ERROR` 1, `Missing staticfiles` 0, íconos sin leer 0 [consola] |
| P2 | Respaldo y puerta | Ver «Respaldo». La puerta salió **cerrada** una vez, porque faltaba pegar los datos del PC, y **abierta** a las 20:05, antes del checkout [consola] |
| P3 | Checkout (20:05 a 20:06), `collectstatic`, `check` y Reload | `git describe` `v15.10-cierre-visual`; 3 estáticos copiados, 268 sin cambios, 112 post-procesados; `check` limpio; un solo arranque nuevo, a las 20:07:24; `aplicacion_lista` 0,91 s [consola] |
| P4 | Cifras, antes y después | Iguales [dicho] |
| P5 a P18 | Acceso, «Convertir», nuevo y editar pedido, «Respaldar BD», orden de botones, foco, listados, detalles, impresión, confirmaciones, estadísticas, claro y oscuro, y consola del navegador | Como se esperaba [dicho] |
| P19 | `server.log`, 20:19:29, después de las comprobaciones | `nivel=ERROR` 1, `Missing staticfiles` 0 e íconos sin leer 0, iguales a P1; ningún otro arranque [consola] |

Aviso «Listo» enviado [dicho]. No hubo retroceso [dicho]. Chrome 159.0.8154.113 en el PC y 159.0.8154.112 en el celular [dicho].

Hubo una primera lectura del registro a las 20:11, anterior a terminar las comprobaciones: **vale la de las 20:19:29.**

**Sobre la mezcla entre el checkout y el Reload** (3.44): `nivel=ERROR` no subió, así que no quedó registrado ningún error en ese intervalo [derivado].

## Respaldo

`respaldo_30-12-2026_19-59-53.sql`, 1.731.639 bytes, 20 de 20 tablas, código 0, «VÁLIDO», SHA-256 `1a1effa99735394429849b6b3953c9d9348f32061c0f1dbc51f666ef2ef48c2d`, igual en el PC y en el servidor [consola].

- La comparación de los dos SHA-256 y la verificación en el PC se hicieron antes del checkout, como pide el paso 3. Se corrige la desviación de la 15-09.
- Entre el respaldo (19:59:53) y el arranque nuevo (20:07:24) pasaron 7 minutos y 31 segundos [derivado].

## Pruebas del desarrollador, completadas [dicho, 2026-12-30]

Se suman a la sección 9 de la [bitácora C](bitacora-15-10-c.md):

- Chrome del celular: 159.0.8154.112. Faltaba la versión.
- Narrador en Trabajo Semanal: probado sin problemas. No se informó el equipo ni si fue en la réplica o en producción.
- Safari sigue sin probar: no hay equipo Apple.
- El desarrollador **aprueba la Épica 15**. El descuadre de montos queda fuera, en una iteración aparte.

## Criterios de aceptación

Se marcan los dos que faltaban:

| Criterio | Estado | Evidencia |
| :------- | :----- | :-------- |
| Recorrido en la réplica y aprobación de la épica | **Marcado** | Pruebas en la réplica, incluido el celular (bitácora C, sección 9); comprobaciones de producción P5 a P18; aprobación [dicho] |
| Safari, Firefox, teléfono real y lector | **Marcado** | Bitácora C, sección 9, y la versión y el Narrador de arriba. Safari queda como no probado, con su motivo |

Los siete **criterios de término de la épica** se comprueban uno por uno en la [definición](../../10_epicas/epica-15-diseno-visual/definicion-epica-15.md#comprobación-al-cierre-2026-12-30). Todos se cumplen; tres llevan una nota (referencias, texto de 12 px y peso).

El criterio de contraste y 12 px de la 15-09 sigue sin marcar en ese archivo: se trasladó a la 15-10 (tarea 12) y se cumplió allí.

## Salvedades del cierre

1. **Safari sin probar.**
2. **Recorrido con la tecla Tab solo en tres pantallas** (Editar cliente, Cliente nuevo y acceso); en las demás, el orden se comprobó por posición.
3. **Peso de Trabajo Semanal:** +8,2 % con el mismo volumen que la 08-09, +12,8 % con la siembra normal (local, sin comprimir).
4. **Orden de los botones del panel en el celular, sin verificar en producción.**

## Sin comprobar

- En producción: guardar cualquier formulario, convertir, reabrir, pagar, eliminar, restaurar, las altas rápidas y su aviso, los errores de validación, la página 500 y la impresora real. El peso en producción tampoco se midió.
- **No informado:** si se hizo `Ctrl+F5`.
- **Primer pedido real: por observar** (3.44, apartado F).

## Decisiones tomadas

- El desarrollador aprueba la Épica 15 [dicho].
- El descuadre de montos queda fuera de la épica, en una iteración aparte [dicho].

## Pendientes

- Descuadre de montos: propuesto como 14-08, sin redactar.
- Imagen que queda en disco al eliminar un pedido: Épica 14.
- RUT repetido: Épica 10.
- Grises, azules y amarillos sueltos fuera de los tokens: propuesta.
- El alta rápida de producto acepta un precio negativo: sin destino decidido.
- Respaldo automático del 2027-01-01: revisar que haya quedado.
- Renovar la web app antes del 2027-01-15.

## Migraciones

- Ninguna.

## Commit sugerido

`Épica 15 - Iteración 15-10: cierra la iteración y la Épica 15, con salvedades, con la evidencia de producción de v15.10-cierre-visual; solo documentos.`
