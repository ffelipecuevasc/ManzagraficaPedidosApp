# Bitácora 15-07 · Estadísticas de la base de datos · Producción y cierre

- **Fecha:** 2026-12-28
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** Terminada, con salvedades
- **Commit base:** `daf917c`, con `main` limpio.

## Resumen

La 15-07 se desplegó el 2026-12-28 como `v15.7-estadisticas-bd` (commit `daf917c`) y se verificó en producción, sin retroceso. El respaldo verificado de este despliegue se generó **después** del Reload y no antes, como pide `despliegue.md`, 3.41. Se cierra como `Terminada` con salvedades. La Épica 15 sigue `En curso`; la próxima es la 15-08, sin iniciar. Solo documentos.

Marcas: [consola] es una salida que pegó el desarrollador; [captura], lo que se ve en sus capturas; [dicho], lo que informó; [derivado], un cálculo o una conclusión sobre esos datos. El agente no accedió a producción.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| Este archivo | Nuevo |
| `iteracion-15-07-estadisticas-base-de-datos.md` | Estado `Terminada`, evidencia de los criterios y salvedades |
| `definicion-epica-15.md` | Estado `En curso` y versión en producción |
| `docs/operacion/despliegue.md` | 3.41 (estado y resultado) y fila de la sección 5 |
| `registro-pendientes.md` | Cierre de la 15-07 y una propuesta |

## Verificación

### En el PC, antes de etiquetar (2026-12-28) [consola del desarrollador]

Suite completa de 1.481 pruebas `OK` (2 omitidas, 1.191 s); CSS de 96.637 B con huella `e16fdb06229b`; `check` sin problemas; sin migraciones; `check --deploy` solo con `W005` y `W021`. Etiqueta `v15.7-estadisticas-bd` verificada en `origin`.

### Producción (2026-12-28, hora de Chile)

| # | Comprobación | Resultado |
| :- | :----------- | :-------- |
| P1 | Línea base, 14:26 | `v15.6-por-agendar`, sin cambios locales; `nivel=ERROR` 1, `Missing staticfiles` 0, íconos sin leer 0 [consola] |
| P2 | Respaldo | **Hecho después del Reload** (ver «Desviación») [consola] |
| P3 | Checkout (14:31), `collectstatic`, `check` y Reload | 6 estáticos copiados, 270 sin cambios, 117 post-procesados; `check` sin problemas; un solo Reload a las 14:31:52; `aplicacion_lista` 0,70 s [consola] |
| P4 | Veredicto coherente con las cifras | Conforme [dicho] |
| P5 | Cifras antes y después | Iguales [captura]; detalle abajo |
| P6 | Gráfico | Conforme [dicho]; 11 meses, iguales antes y después [captura] |
| P7 | Los cuatro desplegables, con mouse | Conforme [dicho] |
| P8 | Los cuatro desplegables, con teclado | Conforme [dicho] |
| P9 | «Ver los respaldos» | Conforme [dicho] |
| P10 | Tarjeta «Respaldo BD» del panel | Conforme [dicho] |
| P11 | Usuario común sin acceso | `codigo 302` [consola] |
| P12 | Celular real | Conforme en un Samsung Galaxy A55 con Chrome; el gráfico se desplaza y parte en diciembre [dicho] |
| P13 | Claro y oscuro | Conforme [dicho] |
| P14 | Consola del navegador | Conforme [dicho] |
| P15 | `server.log`, tras las comprobaciones | Ningún otro inicio; `nivel=ERROR` 1, `Missing staticfiles` 0 e íconos sin leer 0, iguales a P1 [consola] |

`Ctrl+F5`: hecho [dicho]. No hubo retroceso.

### Cifras de P5 y P6

| Dato | Antes y después [captura] |
| :--- | :------------------------ |
| Disco | 41,0 % (209,8 de 512,0 MiB) |
| Último respaldo | 11:05 |
| Última mantención | 00:08 |
| Tamaño de la base | 2,48 MiB |
| Filas por tabla | Iguales; no se registran |
| Gráfico | 11 meses, iguales |

El «después» muestra todavía el respaldo de las 11:05, así que se leyó antes del respaldo de las 14:36 [derivado].

## Desviación: el respaldo se hizo después del Reload

- **Qué pide 3.41:** un respaldo verificado antes de tocar el código (paso B2).
- **Qué pasó:** el de este despliegue se generó después del Reload: `respaldo_28-12-2026_14-36-59.sql`, 1.720.602 bytes, 20 de 20 tablas, código 0, SHA-256 `5f40466da644107492d8c9e58f1c861d32e1837e92afc942141dae7e85c95b05`, igual en el servidor y en el PC [consola]. **No es un respaldo previo.**
- **Qué cubría el cambio:** el respaldo verificado vigente antes del despliegue era `respaldo_28-12-2026_11-05-29.sql`, del despliegue de la 15-06 (3.40).
- **Alcance:** la versión no cambia datos ni esquema. Lo escrito entre las 11:05:29 y el Reload no tenía una copia verificada anterior al cambio [derivado].

## En el PC del agente

- `git rev-parse`: la etiqueta `v15.7-estadisticas-bd` es el objeto `7f49bc06` sobre `daf917c`, igual que `main` y `origin/main`.
- `git diff --name-status` entre `v15.6-por-agendar` y `v15.7-estadisticas-bd`: los ocho archivos de aplicación de 3.41, y nada en `requirements.txt`, migraciones ni modelos.
- `test_plantillas_y_estaticos` (65 pruebas, `OK`), solo para comprobar la propuesta sobre íconos: registra una vez cada uno de «toc», «inbox» y «delete» como ícono que no se pudo leer.
- Sin servidor ni Playwright en este tramo: solo documentos. La verificación local está en las bitácoras de la [etapa A](bitacora-15-07-a.md) y la [etapa B](bitacora-15-07-b.md).

## Migraciones

- Ninguna.

## Criterios de aceptación

Los seis están marcados en la iteración, cada uno con su evidencia. **En producción solo se vio el veredicto que correspondía a las cifras de ese día**; los demás niveles se revisaron en el servidor de pruebas.

## Decisiones tomadas

- Ninguna nueva.

## Pendientes y riesgos

- **Respaldo:** en este despliegue no hubo uno previo propio (ver «Desviación»).
- **No se provocó en producción:** los niveles amarillo y rojo del disco; los veredictos «Hay que respaldar», «Queda poco espacio», «Conviene revisar el espacio» y «Falta información»; sin respaldos o con más de 16 días; medición incompleta, sin base fija, sin registros y un solo mes.
- **Sin evidencia:** Safari, Firefox ni lector de pantalla (15-10).
- **Arranque:** `aplicacion_lista` 0,70 s es una sola muestra; sin atribuir.
- **Propuestas en el registro, sin corregir:** íconos inexistentes en una prueba; el veredicto verde sin nivel; el contraste del pie en modo oscuro; los pasos antiguos de `pruebas.md` 11.9.
- **A la 15-08:** sigue, sin iniciar.

## Commit sugerido

`Épica 15 - Iteración 15-07: cierra la iteración con la evidencia de producción de v15.7-estadisticas-bd; solo documentos.`
