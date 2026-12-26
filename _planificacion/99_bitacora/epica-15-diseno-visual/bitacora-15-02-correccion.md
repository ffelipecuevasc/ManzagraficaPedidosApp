# Bitácora 15-02 · Corrección del cierre

- **Fecha:** 2026-12-25
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** no cambia: la 15-02 sigue `Terminada`, con salvedades.

## Resumen

Corrige dos puntos de la [bitácora de producción](bitacora-15-02-produccion.md), que no se edita (`_planificacion/README.md`, 5.4). Anotada al iniciar la 15-03, con lo que informó el desarrollador. Solo documentos.

Marcas: [consola] es una salida del desarrollador; [dicho] es lo que informó.

## Correcciones

| Dónde | Decía | Lo correcto |
| :---- | :---- | :---------- |
| «Pendientes y riesgos» | No se informó `check --deploy` ni la suite antes de etiquetar, `Ctrl+F5` ni el aviso a quien usa el sistema | **Sí se informó.** Antes de etiquetar: suite de 1.384 pruebas `OK` (2 omitidas), `check` sin problemas, `No changes detected` y `check --deploy` solo con `W005` y `W021` [consola, PC, 2026-12-25]. Se hizo `Ctrl+F5` en los equipos y se avisó a quien usa el sistema [dicho] |
| «Pendientes y riesgos» | La hora del detalle de pago (`H:i A`), vista sin decidir | Se arregla en la **15-08**, junto con la fecha [dicho] |

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| Este archivo | Nuevo |
| `docs/operacion/despliegue.md` | 3.36, apartado D: resultado de lo hecho antes de etiquetar |
| `iteracion-15-08-listados-detalles-y-estadisticas.md` | Tarea 7 del bloque B y su criterio (hora) |
| `registro-pendientes.md` | Fila de salvedades de la 15-02 |
