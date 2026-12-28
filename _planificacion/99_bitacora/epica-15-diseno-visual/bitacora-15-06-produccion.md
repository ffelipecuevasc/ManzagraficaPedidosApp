# Bitácora 15-06 · Trabajo Semanal: zona «Por Agendar» · Producción y cierre

- **Fecha:** 2026-12-28
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** Terminada, con salvedades
- **Commit base:** `5966bd3`, con `main` limpio.

## Resumen

La 15-06 se desplegó el 2026-12-28 como `v15.6-por-agendar` (commit `5966bd3`) y se verificó en producción, sin retroceso. Se cierra como `Terminada` con salvedades. La Épica 15 sigue `En curso`; la próxima es la 15-07, sin iniciar. Solo documentos.

Marcas: [consola] es una salida que pegó el desarrollador; [captura], lo que se ve en sus capturas; [dicho], lo que informó; [derivado], un cálculo sobre esas cifras. El agente no accedió a producción.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| Este archivo | Nuevo |
| `iteracion-15-06-zona-por-agendar.md` | Estado `Terminada`, evidencia de los criterios y salvedades |
| `definicion-epica-15.md` | Estado `En curso` y versión en producción |
| `auditoria-tecnica.md` | AUD-02-013: resuelta la parte de los pedidos sin fecha; sigue Abierto |
| `logica-de-negocio.md` | TAB-03 en producción y sección 12 |
| `docs/operacion/despliegue.md` | 3.40 (estado y resultado) y fila de la sección 5 |
| `registro-pendientes.md` | Cierre de la 15-06 |

## Verificación

### En el PC, antes de etiquetar (2026-12-28) [consola del desarrollador]

Huella `c93f430741ab` (95.199 B); suite de 1.453 pruebas `OK` (2 omitidas, 1.576 s; las líneas `ERROR` y el `WARNING` de CSRF los provocan las pruebas); `check` sin problemas; `No changes detected`; árbol limpio; `check --deploy` solo con `W005` y `W021`. Etiqueta anotada `v15.6-por-agendar` sobre `5966bd3`, subida (referencia `ad55992d`); el `diff` de `requirements.txt`, migraciones y modelos sale vacío, con los siete archivos de aplicación que dice 3.40.

### Producción (2026-12-28, hora de Chile)

| # | Comprobación | Resultado |
| :- | :----------- | :-------- |
| P1 | Línea base, 11:05:16 | `v15.5-trabajo-semanal`, sin cambios locales; `nivel=ERROR` 1, `Missing staticfiles` 0, íconos sin leer 0 [consola] |
| P2 | Respaldo previo al checkout | `respaldo_28-12-2026_11-05-29.sql`, 1.718.031 bytes, 20 de 20 tablas, VÁLIDO, código 0; SHA-256 `01d1a76f3abc27caf5eac6f19fa03ac17c7f7fa5474159cb734c56a485b5d7b0`, igual en el servidor y en el PC [consola] |
| Antes | Pedidos activos | 32, de ellos 3 sin fecha [consola] |
| P3 | Checkout (cerca de 11:07:06), `collectstatic` y `check` | 3 estáticos copiados, 268 sin cambios, 114 post-procesados; `check` sin problemas [consola] |
| Reload | Arranque tras el checkout | `Starting uWSGI` 11:07:55, el único después del checkout [consola] |
| P4 | Título y bajada | Conforme [dicho] |
| P5 | Cifras antes y después | Iguales [captura]; detalle abajo |
| P6 | Zona Por Agendar | Antes de la Zona Crítica, con 3 [captura]; conforme [dicho] |
| P7 | Barra de presión y color del tramo | 84 % [captura]; conforme [dicho] |
| P8 | Orden | Conforme [dicho]; «hace» 158, 73 y 69 días, de arriba hacia abajo [captura] |
| P9 | «Asignar fecha», sin guardar | Abierta en dos filas, sin guardar; conforme [dicho] |
| P10 | Enlace de la leyenda | Conforme [dicho] |
| P11 | Las otras zonas | Conforme [dicho] |
| P12 | Celular real | Conforme, en un Samsung Galaxy A55 con Chrome [dicho] |
| P13 | Claro y oscuro | Conforme [dicho] |
| P14 | Aviso a quien usa el sistema | Dado [dicho] |
| P15 | Consola del navegador | Conforme [dicho] |
| P16 | `server.log`, tras las comprobaciones (11:35:15) | `aplicacion_lista` 0,74 s; 1, 0 y 0, iguales a P1 [consola] |

`Ctrl+F5` en los equipos: hecho [dicho]. No hubo retroceso.

### Cifras de P5 a P7

| Dato | Antes y después [captura] |
| :--- | :------------------------ |
| Atrasados | 12 |
| Esta semana | 15 |
| Futuros | 2 |
| «Sin fecha» (antes) y «Por agendar» (después) | 3 |
| Nivel de presión | 84 % |
| Día más exigente | Martes 29, con 5 |

La barra suma los activos: 12 + 15 + 2 + 3 = 32 [derivado], igual al conteo previo. Las ocho columnas, 1, 5, 3, 5, 0, 0, 0 y 1, suman 15, el total de la Zona Urgente [derivado]. Después [captura]: la zona muestra los 3 pedidos, con el botón «Asignar fecha».

### Un arranque anterior al despliegue

El log muestra además un `Starting uWSGI` a las 10:08:06, antes de la línea base y ajeno al despliegue [consola]. **Causa no determinada.**

### En el PC del agente

- `git rev-parse`: la etiqueta `v15.6-por-agendar` es el objeto `ad55992d` sobre `5966bd3`, igual que `main`.
- `git diff --name-status` entre `v15.5-trabajo-semanal` y `v15.6-por-agendar`: los siete archivos de aplicación, y nada en `requirements.txt`, migraciones ni modelos.
- Sin pruebas, servidor ni Playwright en este tramo: solo documentos. La verificación local está en la [bitácora de ejecución](bitacora-15-06.md).

## Migraciones

- Ninguna.

## Criterios de aceptación

Los cinco están marcados en la iteración, cada uno con su evidencia. El primero es del servidor de pruebas: **en producción no se guardó ninguna fecha**. El parecido con las referencias lo aprobó el desarrollador antes de que el tramo de la barra pasara al color `agendar`; en producción dio conforme el color del tramo (P7).

## Decisiones tomadas

- La iteración se cierra con salvedades y la Épica 15 sigue `En curso` (desarrollador, dicho).

## Pendientes y riesgos

- **No se provocó en producción:** la zona ausente, «hoy», «hace 1 día», otras zonas vacías, «Sin carga» ni el día sin pedidos activos. Los cubren las pruebas.
- **No se guardó ninguna fecha** desde la zona en producción.
- **Sin evidencia:** Safari, Firefox ni lector de pantalla (15-10).
- **Arranque:** `aplicacion_lista` 0,74 s es una sola muestra (0,47 s en la `v15.5`); sin atribuir.
- **AUD-02-013 sigue Abierto:** falta la fecha obligatoria (PED-02, Épica 14).
- **Anterior a la iteración, sin corregir:** a 360 px, al llegar por un ancla, la barra superior puede quedar fuera de la vista (registro, sección 4).
- **A la 15-07:** sigue, sin iniciar.

## Commit sugerido

`Épica 15 - Iteración 15-06: cierra la iteración con la evidencia de producción de v15.6-por-agendar; solo documentos.`
