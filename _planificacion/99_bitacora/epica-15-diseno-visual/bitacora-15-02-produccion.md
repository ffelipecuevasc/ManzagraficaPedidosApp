# Bitácora 15-02 · Componentes base y navegación · Producción y cierre

- **Fecha:** 2026-12-25
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** Terminada, con salvedades
- **Commit base:** `67e2b91`, con `main` limpio.

## Resumen

La 15-02 (etapas A y B) se desplegó el 2026-12-25 como `v15.2-navegacion` (commit `67e2b91`) y se verificó en producción, sin retroceso. Se cierra como `Terminada` con salvedades. Sigue la 15-03, sin iniciar. Solo documentos.

Marcas: [consola] es una salida que pegó el desarrollador; [dicho] es lo que informó; el agente no accedió a producción.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| Este archivo | Nuevo |
| `iteracion-15-02-componentes-y-navegacion.md` | Estado `Terminada` y evidencia de cada criterio |
| `iteracion-15-08-listados-detalles-y-estadisticas.md` | Tarea y criterio de la fecha del detalle de pago |
| `definicion-epica-15.md` | Estado de la épica y versión en producción |
| `auditoria-tecnica.md` | AUD-06-001, AUD-05-006 y AUD-05-007 resueltos; aportes a AUD-06-003 y 004 |
| `docs/operacion/despliegue.md` | 3.36 (estado y resultado) y fila de la sección 5 |
| `registro-pendientes.md` | Cierre de la 15-02 |

## Verificación

### Producción (2026-12-25, hora de Chile)

| # | Comprobación | Resultado |
| :- | :----------- | :-------- |
| P1 | Línea base, 16:48:30 | Sin cambios locales, `v15.1-sistema-visual`, `nivel=ERROR` 1, `Missing staticfiles` 0 [consola] |
| P2 | Respaldo previo | `respaldo_25-12-2026_16-48-59.sql`, 1.715.006 bytes, 20 de 20 tablas, `VÁLIDO`, código 0, SHA-256 `407f98edf5308e3e5ff3ef807850a6af5cfba7df282749a4493f121abd1c9869` [consola] |
| P3 | Checkout, `collectstatic` y `check` | `v15.2-navegacion`; 4 copiados, 266 sin cambios, 114 post-procesados; `check` sin problemas (16:49:46) [consola] |
| Reload | Un arranque nuevo | `Starting uWSGI` 16:49:58 [consola]; el desarrollador anotó 16:50 [dicho] |
| P4 | Acceso y cierre de sesión con el ícono | Bien [dicho] |
| P5 | Menú en un celular real: abrir, cerrar con botón y fondo, elegir enlace | Bien [dicho] |
| P6 | Sección abierta en detalle y edición de pedido y en detalle de pago | Bien [dicho] |
| P7 | Sin desplazamiento horizontal en el celular: panel, listado, detalle, edición, Trabajo semanal, estadísticas, las tres de la base y una 404 | Bien [dicho] |
| P8 | Un título por pantalla y sus botones, en el computador | Bien [dicho] |
| P9 | Las tres pantallas de la base | Bien [dicho] |
| P10 | Claro y oscuro | Bien [dicho] |
| P11 | Consola del navegador | Sin errores [dicho] |
| P12 | `server.log` | `aplicacion_lista` 0,49 s; `nivel=ERROR` 1, igual que en P1; `Missing staticfiles` 0 [consola] |

«Imprimir» sigue en blanco y la fecha del detalle de un pago sigue mal [dicho]. No hubo retroceso.

### En el PC del agente

- `git rev-parse`: `v15.2-navegacion` es una etiqueta anotada (objeto `7a0e7b9`) sobre `67e2b91`, igual que `main` y `origin/main`.
- `git diff --stat v15.1-sistema-visual v15.2-navegacion -- requirements.txt pedidos/migrations`: vacío.
- Sin pruebas, servidor ni Playwright en este tramo: solo documentos. La verificación local está en las bitácoras de la [etapa A](bitacora-15-02-a.md) y la [etapa B](bitacora-15-02-b.md) (suite de 1.384 pruebas `OK`, 2 omitidas).

## Migraciones

- Ninguna.

## Criterios de aceptación

Marcados en la iteración, cada uno con su evidencia. Todos cumplidos; el de las 24 pantallas, con salvedad.

## Decisiones tomadas

- La fecha «23 23-03 diciembre» del detalle de pago se arregla en la 15-08 (desarrollador, 2026-12-25 [dicho]).
- **Causa (leída en la plantilla, sin ejecutar):** `pago_detail.html:100` usa `date:"d de F, Y"`. En el filtro `date`, las letras sin escapar son códigos de formato: la «d» de «de» repite el día y la «e» escribe la zona horaria (`-03`). `cotizacion_detail.html:33` ya lo hace bien con `\d\e`.

## Pendientes y riesgos

- **Sin verificar:** modelo del celular y navegador; conteo de `<h1>` por consola; la barra amarilla de «Productos del Pedido»; Safari, Firefox, lector de pantalla, impresora y página 500 (15-09). El aviso de error no se provocó en producción.
- **No se informó:** `check --deploy` y la suite antes de etiquetar (3.36, A), `Ctrl+F5` en cada equipo y el aviso a quien usa el sistema.
- **Visto al revisar la plantilla, sin decidir:** la misma fila muestra la hora con `H:i A` (24 horas seguido de AM/PM). Anotado en el registro.
- La línea `nivel=ERROR` de la línea base sigue sin investigar.

## Commit sugerido

`Épica 15 - Iteración 15-02: cierra la iteración con la evidencia de producción de v15.2-navegacion; solo documentos.`
