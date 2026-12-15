# Bitácora · Cierre de la Épica 06 (2026-12-07)

- **Fecha:** 2026-12-07
- **Agente:** Claude Code (Opus 5.5)
- **Estado final:** **06-05 `Terminada`** y **Épica 06 `Terminada con salvedades`**, por **instrucción expresa del desarrollador** (dicha el 2026-12-07), como excepción a `AGENTS.md`, sección 10, paso 8 (igual que en la 06-01 y la 06-02).
- **Alcance:** solo documentos `.md`. No ejecuté nada en esta entrega: ni `manage.py`, ni `docker`, ni `git` con escritura. No toqué código, `compose.yaml`, `settings.py`, `AGENTS.md` ni los documentos de la Épica 07.
- **Origen de los datos:** **[verificado]** = leído hoy en el código o en una salida que obtuvo el agente; **[dicho]** = lo informó el desarrollador, con o sin salida de consola pegada; **[documento]** = está escrito en una evidencia o bitácora, cuya fuente se indica.

## Resumen

Se auditaron los ocho criterios de término de `definicion-epica-06.md` (sección «Criterio de término»). **Todos tienen evidencia**: algunos verificados por el agente y otros solo por lo que dijo el desarrollador sobre producción. Se corrigieron dos marcas obsoletas, tachando sin borrar: «criterio abierto» sobre las vistas de lectura y «`PENDIENTE_DESARROLLADOR` hasta medir» sobre el umbral y el tope de la 06-02. La épica se cierra con nueve salvedades, cada una con dueño y fecha. Ninguna bloquea.

## Auditoría de los criterios de término

| # | Criterio (resumen) | ¿Cumplido? | Evidencia | Origen |
| :- | :----------------- | :--------- | :-------- | :----- |
| 1 | Orden de mantención a mano el día 0; la primera visita al panel la ejecuta y la segunda no; la primera ejecución automática de un día 1 o 15, sin bloquear | **Sí**, con salvedad (a) | `evidencia-06-02.md:156` (`--forzar-respaldo`), `:240` («Segunda visita: no creó otra fila»); primera visita real del 2026-12-05 con la fila de `HistorialBD` (registro, entrada del 2026-12-05) | [dicho, con consola] |
| 2 | Respaldo manual verificado el día 0 con `scripts/verificar_respaldo.py` | **Sí** | `evidencia-06-02.md:176` y `:214`: `VÁLIDO` 20 de 20, código 0, SHA-256 `8fad0e7e…`; no consta `CUMPLE D2` | [dicho, con consola] |
| 3 | Ninguna vista de lectura escribe, salvo el panel (una fila por día de Chile) | **Sí**. **La marca «criterio abierto» estaba obsoleta** | `pedidos/tests/test_fechas_locales.py:177` y `:190` (cero `INSERT`/`UPDATE`/`DELETE` en `estadisticas_bd`), `:214` (segunda visita), `pedidos/tests/test_mantencion.py:406`; suite 875 `OK` el 2026-12-07 | [verificado] |
| 4 | R8 y R9 de fallo esperado a verde | **Sí** | `definicion-epica-06.md`, criterio 4: 592 `OK` sin marcas (2026-12-03); hoy forman parte de las 875 `OK` | [dicho, consola] y [verificado] la suite de hoy |
| 5 | Umbrales de disco (70 % y 85 %) calculados por `medir_disco` y mostrados por la 06-04 | **Sí** | `pedidos/disco.py:65-66` (`TOPE_MEDICION_SEGUNDOS = 2.0`, `BASE_FIJA_BYTES = 205_172_438`); `evidencia-06-03.md` (11 corridas en producción de 0,047 a 0,363 s); RDA-027 | [verificado] el código; [dicho] producción |
| 6 | Tiempo de la primera visita con umbral fijado y medido en producción | **Sí**, con salvedad (a). **La marca «`PENDIENTE_DESARROLLADOR` hasta medir» estaba obsoleta** | `pedidos/mantencion.py:57` `TOPE_VOLCADO_SEGUNDOS = 15` y `:58` `UMBRAL_PRIMERA_VISITA_SEGUNDOS = 5`, fijados el 2026-12-04 con 15 corridas en la réplica (registro, entrada del 2026-12-04, tarde). En producción: la orden manual tardó 2,86 s (2026-12-04) y la forzada 5,14 s (2026-12-05, sobre el umbral, con `WARNING`). **No se midió el tiempo de una primera visita web real** | [verificado] el código; [dicho] los tiempos |
| 7 | Medición de `STRICT_TRANS_TABLES` registrada, con vuelta a la paridad | **Sí** | `bitacora-06-05.md`: línea base 875 `OK`, tres señales, dos corridas con solo el fallo esperado, 10 flujos, reversión con 875 `OK` | [verificado]; el `SELECT` de MySQL y `git checkout` los informó el desarrollador [dicho] |
| 8 | Pantalla de la base: disco, último respaldo, filas por tabla; costo de la medición dentro de la petición | **Sí**, con salvedad (g) | `evidencia-06-04.md`; día 0 de `v6.4-modulo-bd`: cinco aperturas de 287 a 686 ms, «Medido en» ≤ 0,013 s, umbral 1,0 s; pasos 5 y 6 sin informar | [dicho] |

**Constantes de la 06-02, confirmadas (pedías verificarlo):** el tope de 15 s es `TOPE_VOLCADO_SEGUNDOS` y el umbral de 5 s es `UMBRAL_PRIMERA_VISITA_SEGUNDOS`, ambas en `pedidos/mantencion.py:57-58` [verificado]. No hay ningún `None` pendiente.

## Iteraciones y etiquetas

| Iteración | Estado | Etiqueta |
| :-------- | :----- | :------- |
| 06-01 Fechas locales y métricas diarias | Terminada (2026-12-03) | `v6.1-fechas-locales` |
| 06-02 Orden de mantención diaria | Terminada (2026-12-05) | `v6.2-mantencion-diaria` |
| 06-03 Gestión del disco | Terminada (2026-12-05) | `v6.3-gestion-disco` |
| 06-04 Rediseño del módulo de base de datos | Terminada (2026-12-06) | `v6.4-modulo-bd` |
| 06-05 Modo estricto de `sql_mode` | Terminada (2026-12-07) | Sin etiqueta ni despliegue (solo medición) |

## Salvedades

| # | Salvedad | Dueño | Fecha | Origen |
| :- | :------- | :---- | :---- | :----- |
| a | ~~Primera mantención automática con respaldo y el tiempo de esa primera visita~~ **(2026-12-15) La primera mantención automática ocurrió** (3,45 s, sin `WARNING`, respaldo con origen «Mantención diaria») [dicho; [evidencia-06-04](../../10_epicas/epica-06-mantencion-respaldos/evidencia-06-mantencion-respaldos/evidencia-06-04.md), paso 11]. **Sigue abierto:** el tiempo de la petición de esa visita **no se midió** | Desarrollador | ~~2026-12-15 (no bloquea)~~ Sin fecha: no se puede repetir con esa visita | [documento] registro, sección 3 |
| b | Recalibrar `BASE_FIJA_BYTES` a 207.939.351 B (hoy 205.172.438, `pedidos/disco.py:66`) | Agente, con el desarrollador | Próximo cambio de `pedidos/disco.py` | [verificado] la constante; [dicho] la cifra nueva (día 0 de la 06-04) |
| c | AUD-02-020 sigue `Abierto`; consulta de solo lectura sobre los datos históricos, aparte | Desarrollador | Sin fecha | [documento] |
| d | AUD-04-001 abierta (08-07; dos casos de doble envío de 0,3 s), AUD-02-024 (Épica 14), AUD-02-015 (07-02; 1,125 → 1,13) | Desarrollador | Con su iteración | [documento]; el caso 1,125 [verificado] en la 06-05; los 0,3 s [dicho] |
| e | Evaluar que el archivo WSGI del servidor importe `PedidosApp.wsgi` | Desarrollador | Sin fecha | [documento] `archivo-wsgi-servidor.md` |
| f | ~~«Run until»: 2027-01-03 dicha frente a 2027-01-01 en `evidencia-05-06.md:23`; sin verificar~~ **Resuelta el 2026-12-15 (dicho):** antes de renovar marcaba el 7 ENE 2027; la web app se renovó ese día y quedó en **2027-01-15**. Ni 2027-01-01 ni 2027-01-03 eran correctas | Desarrollador | ~~Antes del 2027-01-01~~ Cerrada | [dicho] y [documento] |
| g | El log no registra el Reload ni la línea `INFO` de la descarga; 5 `OSError: write error` (AUD-04-004); tiempo de una descarga no medido; pasos 5 y 6 de la evidencia de la 06-04 sin informar | Desarrollador | Sin fecha | [dicho] |
| h | Propuestas de interfaz en el registro, sección 4 (sin abrir hallazgos): `ReferenceError: $ is not defined` en las pantallas de pago; formulario rápido de cliente sin `maxlength` | Desarrollador decide | Sin fecha | [verificado] en la 06-05 |
| i | Línea de `AGENTS.md` sobre `PedidosApp/wsgi.py`: **ya existe** (`AGENTS.md:136`, sección 6) | — | Cerrada | [verificado] |

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `10_epicas/epica-06-mantencion-respaldos/definicion-epica-06.md` | Estado `Terminada con salvedades`; 06-05 `Terminada` en la tabla; dos marcas obsoletas tachadas y corregidas (criterios 3 y 6); criterio 7 cumplido; sección nueva «Salvedades del cierre» |
| `10_epicas/epica-06-mantencion-respaldos/iteracion-06-05-modo-estricto-de-sql-mode.md` | Estado `Terminada` (2026-12-07, instrucción expresa; sin despliegue ni etiqueta) |
| `99_bitacora/epica-06-mantencion-respaldos/bitacora-06-05.md` | Estado final y criterio de cierre de la épica |
| `00_producto/registro-pendientes.md` | Épicas terminadas 00 a 06, siguiente la 07; fila de la 06-05; cabecera; propuestas (e) a (g) en la sección 4; historial |
| `99_bitacora/epica-06-mantencion-respaldos/bitacora-06-cierre-epica.md` | Nueva (esta) |

## Pendientes y riesgos

- La Épica 07 es la siguiente; **no se editó** (su traspaso se prepara en otro chat).
- Los criterios 1, 2, 6 y 8 se apoyan en datos de producción **dichos** por el desarrollador: el agente no accede a PythonAnywhere.

## Commit sugerido

`Épica 6 - Cierre: 06-05 Terminada y Épica 06 Terminada con salvedades (criterios auditados, marcas obsoletas corregidas, nueve salvedades con dueño); solo documentos.`

(166 caracteres, medidos; el máximo es 200.)
