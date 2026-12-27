# Bitácora 15-04 · Panel de control · Producción y cierre

- **Fecha:** 2026-12-27
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** Terminada, con salvedades
- **Commit base:** `19cc9a5`, con `main` limpio.

## Resumen

La 15-04 se desplegó el 2026-12-27 como `v15.4-panel` (commit `19cc9a5`) y se verificó en producción, sin retroceso. Se cierra como `Terminada` con salvedades. La próxima es la 15-05, sin iniciar. Solo documentos.

Marcas: [consola] es una salida que pegó el desarrollador; [captura], lo que se ve en sus capturas; [dicho], lo que informó. El agente no accedió a producción.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| Este archivo | Nuevo |
| `iteracion-15-04-panel-de-control.md` | Estado `Terminada`, salvedades y evidencia de producción |
| `definicion-epica-15.md` | Estado de la épica y versión en producción |
| `auditoria-tecnica.md` | Aportes de la 15-04 a AUD-05-008, AUD-06-002 y AUD-06-005, que siguen Abiertos |
| `docs/operacion/despliegue.md` | 3.38 (estado y resultado) y fila de la sección 5 |
| `registro-pendientes.md` | Cierre de la 15-04 |

## Verificación

### En el PC, antes de etiquetar [consola del desarrollador]

Huella `171908f58e78` (93.876 B); suite de 1.409 pruebas `OK` (2 omitidas); `check` sin problemas; sin migraciones; `check --deploy` solo con `W005` y `W021`; sin cambios en `requirements.txt` ni en las migraciones.

### Producción (2026-12-27, hora de Chile)

| # | Comprobación | Resultado |
| :- | :----------- | :-------- |
| P1 | Línea base, 14:39:33 | Sin cambios locales, `v15.3-acceso`, `nivel=ERROR` 1, `Missing staticfiles` 0, íconos sin leer 0 [consola] |
| P2 | Respaldo previo al checkout | `respaldo_27-12-2026_14-40-02.sql`, 1.717.624 bytes, 20 de 20 tablas, código 0, SHA-256 `1eb948f6e1e017b13b5d052c487d8cb1e9d8d3b86a000e79b55de50aab1c5eae` [consola] |
| P3 | Checkout (14:41:30), `collectstatic` y `check` | 1 estático copiado, 268 sin cambios, 112 post-procesados; `check` sin problemas [consola] |
| Reload | Un arranque nuevo | `Starting uWSGI` 14:41:57; `aplicacion_lista` 0,83 s [consola] |
| P4 | Orden de las tarjetas y botones | Correcto [dicho] |
| P5 | Cifras antes y después | Iguales [captura]; detalle abajo |
| P5 | Zonas contra Trabajo semanal | Crítica y Urgente coinciden [dicho] |
| P6 | Enlaces con ancla, con clic y con teclado | Correcto [dicho] |
| P7 | Texto del respaldo | «HOY 14:40», la hora del respaldo de P2 [captura] |
| P8 | Gráfico y Top 5 | Correcto [dicho] |
| P9 | Celular real | Correcto, en un Samsung Galaxy A55 con Chrome [dicho] |
| P10 | Claro y oscuro | Correcto [dicho] |
| P11 | Consola del navegador | Sin errores ni bloqueos [dicho] |
| P12 | `server.log`, tras las comprobaciones (14:51:04) | 1, 0 y 0, iguales a P1; un solo arranque nuevo; la mantención corrió y no generó respaldo (el corte del 15-12 ya estaba cubierto) [consola] |

`Ctrl+F5` en los equipos y aviso a quien usa el sistema [dicho]. No hubo retroceso.

### Cifras de P5 [captura]

| Dato | Antes y después |
| :--- | :-------------- |
| Zona Crítica | 12 |
| Zona Urgente | 13 |
| Pedidos al Mes | 139 |
| Leyenda (pendientes, en proceso, terminados) | 12 (9 %), 15 (11 %) y 112 (81 %) |
| Top 5 (cantidades) | 10, 10, 9, 7 y 6 |

**Observación:** los tres porcentajes suman 101. Cada uno se redondea por separado [derivado], y la 15-04 no cambió ese cálculo: se veía igual antes del despliegue.

### En el PC del agente

- `git rev-parse`: `v15.4-panel` está sobre `19cc9a5`, igual que `main` y `origin/main`.
- Sin pruebas, servidor ni Playwright en este tramo: solo documentos. La verificación local está en la [bitácora de ejecución](bitacora-15-04.md).

## Migraciones

- Ninguna.

## Criterios de aceptación

Los siete quedaron marcados en la iteración. El parecido con las referencias y las cifras en la réplica los confirmó el desarrollador el 2026-12-26; en producción, las cifras tampoco cambiaron.

## Decisiones tomadas

- Ninguna nueva.

## Pendientes y riesgos

- **No se provocó en producción:** las zonas en 0, un mes sin pedidos ni un respaldo antiguo o ausente. Los cubren las pruebas; el respaldo antiguo y el ausente se vieron además en el servidor de pruebas.
- **Sin evidencia:** Safari, Firefox ni lector de pantalla (15-10).
- **A la 15-05:** Trabajo semanal se ve como antes y sus totales todavía parpadean (AUD-05-008).

## Commit sugerido

`Épica 15 - Iteración 15-04: cierra la iteración con la evidencia de producción de v15.4-panel; solo documentos.`
