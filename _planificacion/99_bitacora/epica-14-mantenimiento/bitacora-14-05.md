# Bitácora 14-05 · Redacción (fecha de entrega e ícono de calendario)

- **Fecha:** 2026-11-28
- **Agente:** Claude Code (Sonnet 5.5)
- **Estado final:** En revisión (redacción documental; la iteración queda **Pendiente**, sin implementar)
- **Alcance:** solo documentos. Sin código, migraciones ni pruebas; sin commit, etiqueta, servidor ni navegador (Playwright MCP no se usó); nada contra bases. Sin datos reales de clientes.
- **Rótulos:** **[código]** leído en el repositorio; **[doc]** lo dice un documento; **[consola]** salida informada por el desarrollador; **[dicho]** dicho por el desarrollador, sin salida; **[inferido]** conclusión mía, no comprobada.
- **Bitácora anterior:** [bitacora-14-05-analisis](bitacora-14-05-analisis.md).
- **Iteración redactada:** [iteracion-14-05-fecha-de-entrega-e-icono-de-calendario](../../10_epicas/epica-14-mantenimiento/iteracion-14-05-fecha-de-entrega-e-icono-de-calendario.md).

## Resumen

Se redactó la 14-05 con el formato de la 14-02 y la 14-04: estado, origen, alcance, fuera de alcance, decisiones, las 14 pruebas nombradas (6 rojas marcadas), pasos, revisión con Playwright MCP para la implementación, despliegue, retroceso, clase de cambio (ninguna), criterios, evidencia y riesgos. Se registraron las consultas de producción del 2026-11-28 y las decisiones D1 a D7.

## Consultas de producción del 2026-11-28 [consola]

Consultas de solo lectura que corrió el desarrollador (las 4.1 a 4.4 del análisis). **Solo conteos.**

| Dato | Valor |
| :--- | :---- |
| Pedidos sin fecha de entrega | **22** (4 `EN_PROCESO` y 18 `TERMINADO`) |
| Sin fecha y con edición registrada (`pedido_modificado`) | **1** |
| Activos (no `TERMINADO`) sin fecha | **4** |
| Ediciones de pedido en el registro de eventos | **13**; la primera, el 2026-10-31 18:09 UTC |

**Cómo se leen: como cota, no como prueba de pérdida.**

- El campo es opcional, así que un pedido pudo nacer sin fecha. Entre 0 y 22 pudieron perderla.
- El registro de eventos guarda identificadores, no valores ni el campo editado: **1** pedido sin fecha tiene una edición registrada, y no se sabe si la fecha se perdió en esa edición.
- Lo anterior a la primera edición registrada (2026-10-31) no deja rastro.
- Los 4 activos sin fecha no salen en el tablero semanal ni en los conteos «críticos» y «urgentes» [código, `views.py:789-791` y `:110-113`].
- Coincide con la medición del 2026-11-27 (22 sin fecha; 1 con edición registrada) [doc, bitacora-14-04-analisis].
- **No se restituye nada** (D2). El desarrollador revisa aparte el pedido con edición registrada y avisa al dueño si hace falta. Esa revisión no tiene criterio de aceptación.

## Decisiones [dicho, 2026-11-28]

| # | Decisión | Dónde queda |
| :- | :------- | :---------- |
| D1 | AUD-05-026 (Media) y AUD-05-025 (Baja) en una sola iteración, antes de la Épica 05 | Iteración, «Decisiones resueltas» |
| D2 | Las fechas ya perdidas no se restituyen con un paso único; el desarrollador revisa aparte el pedido con edición registrada y avisa al dueño si hace falta. **Reemplaza** la decisión 1 A del análisis (comparar con el respaldo más antiguo, consulta 4.5, si 4.2 o 4.3 daban más de 0) | Iteración, «Fuera de alcance» |
| D3 | Ícono: `color-scheme: dark` solo en el campo de fecha, en `index.css`, con `collectstatic` y `Ctrl+F5` | Alcance B |
| D4 | La fecha en UTC no se toca (AUD-02-003, 06-01) | Fuera de alcance |
| D5 | Respaldo previo de rutina, verificado con 20 tablas | Despliegue, paso 1 |
| D6 | Etiqueta `v14.4-fecha-entrega` (opción recomendada; elegida con AskUserQuestion) | Cabecera |
| D7 | Retroceso a `v14.3-rut-y-folio` si la fecha queda vacía al guardar, si `/pedido/editar/<id>/` responde `5xx` o si un formulario queda roto en modo oscuro (opción A, recomendada; elegida con AskUserQuestion) | Plan de retroceso |

## Lo que se decidió al redactar

- **Respaldo posterior: no se pide.** No hay cambio de esquema ni migración de datos [inferido de D5 y de la 04-09].
- **Sin ventana entre `migrate` y el Reload:** no hay `migrate`; no hace falta pedir al dueño que no cree datos.
- **Día 0 sin cotización de prueba:** consumiría un folio que no se reutiliza (14-04, aviso 2). La conversión se mira sin enviar. El cliente de prueba se crea **antes** y con RUT sintético (lección 1 de la 14-04).
- **Datos de la base `manzagrafica_e2e` para la revisión con Playwright:** opción A (recomendada): el agente crea el pedido de prueba por la interfaz; B: orden de siembra del registro (no entra en la 14-05); C: `manage.py shell` del desarrollador. La orden que siembra la base **sigue pendiente**.
- **Reproducción previa en navegador real** (paso 3): se recomienda, para cerrar con un navegador real lo que la 14-04 solo emuló (evidencia 14-04, A0.1).
- **`auditoria-tecnica.md`:** AUD-05-025 y AUD-05-026 siguen abiertos hasta el día 0. Al cerrar se corrige la cita `models.py:45` (hoy `:58`).

## Archivos de esta redacción

| Archivo | Cambio |
| :------ | :----- |
| `_planificacion/10_epicas/epica-14-mantenimiento/iteracion-14-05-fecha-de-entrega-e-icono-de-calendario.md` | Nuevo |
| `_planificacion/99_bitacora/epica-14-mantenimiento/bitacora-14-05.md` | Nuevo (esta bitácora) |
| `_planificacion/99_bitacora/epica-14-mantenimiento/bitacora-14-05-analisis.md` | Lo reemplazado, tachado: decisión 1 A y las consultas 4.1 a 4.4 |
| `_planificacion/10_epicas/epica-14-mantenimiento/definicion-epica-14.md` | Fila de la 14-05 y próximo hito |
| `_planificacion/00_producto/registro-pendientes.md` | Iteración activa, próximo hito, sección 3 e historial |

`decisiones.md`, `auditoria-tecnica.md` y los documentos protegidos: sin cambios. No hay RDA nueva (corrección acotada) ni hallazgo nuevo.

## Pendientes

- Quien implemente: la iteración trae los pasos; **no empieza sin indicación del desarrollador**.
- Desarrollador, aparte de la iteración: revisar el pedido con edición registrada y avisar al dueño si hace falta (D2); decidir si los 4 pedidos activos sin fecha se completan (`PENDIENTE_CLIENTE`).
- Datos para la revisión con Playwright en `manzagrafica_e2e` (opción A de arriba) y, a largo plazo, la orden de siembra (`PENDIENTE_DESARROLLADOR`).

## Commit sugerido

`Épica 14 - Iteración 14-05: redacta la iteración de fecha de entrega e ícono de calendario; registra consultas del 2026-11-28 y decisiones D1 a D7` (150 caracteres)
