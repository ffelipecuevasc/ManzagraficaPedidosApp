# Bitácora · 06-03 Gestión del disco · Fase 1 (2026-12-05)

- **Fecha:** 2026-12-05 (hora de Chile)
- **Agente:** Claude Code (Sonnet 5.5)
- **Estado final:** En revisión · fase 1 en local. Sin commit, sin etiqueta, sin migración, sin tocar producción.
- **Alcance:** pasos 1 a 5 y 7 parcial de la [iteración](../../10_epicas/epica-06-mantencion-respaldos/iteracion-06-03-gestion-del-disco.md). La **fase 2** (fijar `TOPE_MEDICION_SEGUNDOS` y `BASE_FIJA_BYTES`, completar la prueba 15 con el valor, despliegue y día 0) queda para después de que el desarrollador mida ([evidencia-06-03](../../10_epicas/epica-06-mantencion-respaldos/evidencia-06-mantencion-respaldos/evidencia-06-03.md)).
- **Decisiones vigentes (2026-12-05, dichas por el desarrollador):** D1 a D7; P1, P3 a P9 y P11 aceptadas; **P12 = B**; P2 y P10 confirmadas; aviso 3 (criterio de término reformulado); RDA-027 aceptada.

## Resumen

La rotación de respaldos pasó de «los 5 más recientes por fecha de modificación» a **dos cajones**: los 5 más recientes y, por cada corte (día 1 y 15) de los últimos 90 días, el primer respaldo no vacío con fecha igual o posterior. La decisión de qué borrar es una **función pura** (`clasificar_respaldos`) y el borrado es un paso aparte; solo rotan los `respaldo_dd-mm-aaaa_HH-MM-SS.sql`. Se agregó `pedidos/disco.py` y la orden `python manage.py medir_disco`: mide `backups/`, `media/` y `media/referencias/` de solo lectura, con vista previa de la rotación que no borra nada. Mientras la base fija valga `None`, la orden **no calcula el nivel** y lo dice. Se escribió la RDA-027 y se documentó.

## Pruebas primero (regla 15)

| Etapa | Resultado |
| :---- | :-------- |
| Línea base antes de tocar código | `python manage.py test pedidos` → **689 pruebas, `OK`** (998,7 s) |
| Pruebas escritas y ajustadas, **antes** de implementar | 29 pruebas de rotación + 25 de medición + 3 ajustes; ver abajo |
| Después de implementar | Los dos módulos nuevos: 54 pruebas, `OK` (1 omitida) |
| Suite completa después | **743 pruebas, `OK` (omitidas: 1)**, 678,2 s. 743 = 689 + 54 |

**Cuáles fallaban antes de implementar** (cinco módulos, 72 pruebas, `FAILED (failures=2, errors=28)`):

- `test_disco.py`: el módulo **no se podía importar** (`pedidos.disco` no existía): sus **25 pruebas** estaban rojas.
- `test_rotacion_respaldos.py`: **26 de 29** rojas. 2 con aserción real contra el código viejo: `test_la_secuencia_del_01_al_04_de_diciembre_en_disco` (la rotación vieja dejaba 5 y borraba el primero del 01-12) y `test_no_toca_lo_que_no_reconoce_y_deja_el_de_emergencia` (la vieja contaba y borraba los `.sql` con otro nombre); las otras 24 fallaban por funciones inexistentes (`clasificar_respaldos`, `cortes_de_la_ventana`, el parámetro `hoy`…).
- **Las 3 que ya pasaban con el código viejo** (se dejan como guardas de regresión, no demuestran la corrección): `test_ignora_directorios_aunque_se_llamen_como_un_respaldo`, `test_un_error_al_borrar_se_registra_y_sigue_con_los_demas` y `test_un_archivo_que_ya_no_esta_se_trata_como_borrado`. Lo mismo vale para la prueba 10 (`test_generar_respaldo_aplica_la_rotacion_con_los_cinco_recientes`), que en realidad falló solo porque faltaba `RESPALDOS_RECIENTES`: comprueba el cableado, no el comportamiento.
- Ajustes de pruebas existentes: `MarcaDelCorteTests` (2) y `PrintsDiagnosticoTests.test_borrado_de_respaldos_antiguos_se_registra` (1) estaban rojas con el código viejo.
- **Prueba 15 (tope):** el **mecanismo** (reloj falso y tope pasado como parámetro; la constante `TOPE_MEDICION_SEGUNDOS` leída con `0`) está probado. **El valor y su prueba quedan para la fase 2:** hoy la constante vale `None` y una prueba la protege (`test_las_constantes_son_las_decididas`: cuando el desarrollador las fije, esa prueba se cambia a propósito).

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `pedidos/utils.py` | Rotación en dos cajones: `momento_del_respaldo`, `fecha_del_respaldo`, `corte_vigente`, `cortes_de_la_ventana`, `ClasificacionRespaldos`, `clasificar_respaldos` (pura), `listar_respaldos` (solo nombres y tamaños) y `limpiar_backups_antiguos` reescrita (`hoy` y `dias_de_proteccion` inyectables); docstring y comentario de `generar_respaldo_mysql` |
| `pedidos/mantencion.py` | Importa de `utils` el análisis del nombre y `corte_vigente` (sin ciclo, P4); **comentario de `hay_respaldo_desde` reescrito** para los dos cajones; se quitó `import re` |
| `pedidos/disco.py` (nuevo) | `medir_disco`, `nivel_de` (enteros), constantes de cuota y umbrales, `TOPE_MEDICION_SEGUNDOS = None`, `BASE_FIJA_BYTES = None`, formateo a la chilena |
| `pedidos/management/commands/medir_disco.py` (nuevo) | Imprime medición, unidades y conversión, base fija (o su ausencia), tamaño de la base aparte, vista previa de la rotación y tiempo |
| `pedidos/tests/test_rotacion_respaldos.py` (nuevo) | 29 pruebas |
| `pedidos/tests/test_disco.py` (nuevo) | 25 pruebas |
| `pedidos/tests/test_mantencion.py`, `test_errores.py`, `test_restauracion_endurecida.py` | Ajustes por la rotación nueva (orden por nombre en vez de fecha de modificación; carpeta real en vez de `glob` falso; nombres con día válido) |
| `pedidos/templates/pedidos/respaldar_bd.html` | Un texto: el tooltip de «Emergencia» decía «no entra en la rotación de 5»; ahora «no entra en la rotación de respaldos». Sin estilo ni estructura; **la revisión de pantallas no se hizo** (ver abajo) |
| `scripts/diagnostico/medir_volcado.py` | Un comentario («rotación por cantidad» → «rotación») |
| `docs/operacion/respaldo.md` | Sección 1 (dos cajones, P2, estado «no desplegado»), sección 2 opción B paso 3, sección 5 tabla de retención |
| `docs/operacion/mantencion-diaria.md` | Sección 1 (R3 resuelto para los cortes) y sección nueva 8 (`medir_disco`) |
| `docs/operacion/retroceso.md` | Dos frases que decían «rotación de 5» del respaldo de emergencia (ya estaban desfasadas desde la 04-04) |
| `_planificacion/00_producto/decisiones.md` | **RDA-027** («Aceptada») y su fila del índice |
| `_planificacion/10_epicas/.../definicion-epica-06.md` | Criterio de término reformulado (aviso 3) como decidido |
| `_planificacion/10_epicas/.../iteracion-06-03-gestion-del-disco.md` | Estado «En revisión · fase 1 en local», decisiones confirmadas, archivos reales, «5 a 7 cortes» |
| `_planificacion/10_epicas/.../evidencia-06-03.md` (nuevo) | Comandos de la fase 2 y del día 0 |
| `_planificacion/00_producto/registro-pendientes.md` | Estado, filas de la sección 3 e historial |
| `_planificacion/99_bitacora/.../bitacora-06-03-fase-1.md` (nuevo) | Esta |

**No se tocaron** `AGENTS.md`, `plan-de-trabajo.md`, `settings.py`, `requirements.txt`, modelos ni migraciones.

## Verificación

- `python manage.py check` → `System check identified no issues (0 silenced).`
- `python manage.py makemigrations --check --dry-run` → `No changes detected`. **Sin migración**; `sqlmigrate` no aplica.
- `python manage.py test pedidos` → **743 pruebas, `OK` (skipped=1)**, 678,2 s. La omitida es la de enlaces simbólicos: Windows no permite crearlos sin privilegios.
- **Textos viejos** («5 más recientes», «mantener=5», «rotación por cantidad», «rotación de 5», «cuenta en la rotación»): quedan solo los que describen el cajón 1 («los 5 más recientes» como parte de la regla nueva), la nota de estado de `respaldo.md` que dice que **el servidor aún rota con la regla vieja hasta el despliegue**, y una llamada de prueba de la 04-04 (`mantener=5`, el parámetro sigue existiendo).
- **Ninguna escritura en la base ni línea de log en el camino normal de `medir_disco`:** probado (`test_es_de_solo_lectura`: foto de la carpeta antes y después, `registrar_evento` no llamado, cero consultas de escritura, `assertNoLogs('pedidos')`).
- **Revisión de pantallas:** no se hizo. El único cambio visible es un texto de tooltip en «Respaldar BD» (modo claro y oscuro intactos); no se levantó el servidor de pruebas y no se abrió el panel (con «ponerse al día» podría ejecutar `mysqldump`, ver `mantencion-diaria.md`, sección 7).
- **No se ejecutó `medir_disco` contra el `backups/` real**: la orden solo lee nombres y tamaños, pero el agente no abre esa carpeta (`AGENTS.md`, sección 6). Las pruebas usan carpetas temporales.

## Migraciones

Ninguna.

## Criterios de aceptación (de la iteración)

- [x] Pruebas de rotación (1 a 11) y de medición (12 a 19) escritas antes y rojas con el código anterior (ver arriba); suite completa en verde con el número antes (689) y después (743).
- [x] La secuencia del 01 al 04-12 conserva el primer respaldo del 01-12 (`test_la_secuencia_del_01_al_04_de_diciembre_*`, en clasificación y en carpeta).
- [x] Bordes probados: cambio de mes y de año, día 31, cortes 1 y 15, corte sin respaldo, borde de los 90 días, nombres que no son de respaldo, `tmp` y un directorio con nombre de respaldo, respaldo vacío, error al borrar, archivo que ya no está, carpeta inexistente.
- [x] `emergencia_` sigue fuera de la rotación (pruebas de la 04-04 en verde).
- [x] `hay_respaldo_desde` sigue verdadero tras rotar; comentario y docstrings actualizados.
- [x] Medición con umbrales 70 % y 85 % probados en sus bordes exactos (enteros) y solo lectura probada.
- [x] `media/referencias/` solo se mide (la prueba de solo lectura la incluye).
- [x] Sin migración, `check` sin errores.
- [ ] **P12 y P7: constantes fijadas** (fase 2).
- [ ] Prueba 15 con el valor del tope (fase 2).
- [ ] Día 0, V1 y V2 (despliegue).

## Decisiones tomadas

- **RDA-027** (aceptada): ver `decisiones.md`.
- **Orden por el nombre** (P1) y no por la fecha de modificación: `mantener` y `hoy` son parámetros; la rotación devuelve su clasificación.
- **`medir_disco` imprime los bytes exactos del total** (agregado por mí): hace falta para calcular la base fija sin perder precisión; no estaba en la iteración.
- **Sin nivel mientras la base fija sea `None`** (P12): `nivel` y `porcentaje` valen `None`; la orden muestra `porcentaje_medido` y lo llama piso.
- **El tamaño de la base va aparte** (P8) y un `DatabaseError` al leerlo deja `logger.exception` y sigue.
- **La mantención no mide el disco** (aviso 3): el criterio de término de la épica quedó reformulado en la definición.

## Pendientes y riesgos

- **Fase 2 (el desarrollador):** corridas y cifras de [evidencia-06-03](../../10_epicas/epica-06-mantencion-respaldos/evidencia-06-mantencion-respaldos/evidencia-06-03.md); después fijo `TOPE_MEDICION_SEGUNDOS` y `BASE_FIJA_BYTES`, cambio `test_las_constantes_son_las_decididas` y completo la prueba 15. **Sin esas dos constantes no se despliega.**
- **Conversión del panel (MB frente a MiB):** la diferencia entre 10^6 y 2^20 es de ≈ 4,6 % del valor (≈ 8 MB sobre 180 MB): relevante para la base fija. La evidencia pide `du -sk ~` para calibrar.
- **V1 y V2:** siguen por verificar el día 0.
- **Riesgos de la iteración:** R1 (transición: el respaldo previo se genera con la regla vieja y empuja fuera el más antiguo de los 5) y R2 (retroceso: la regla vieja borra el cajón 2) están en la iteración y en la evidencia.
- **Prueba de enlaces simbólicos omitida en Windows:** se ejecutaría en Linux; no hay CI en el proyecto, así que no se ejecuta en ningún lado hoy.
- **Cálculo de «hoy» y hora del nombre:** el nombre del respaldo usa `datetime.now()` (hora del proceso, Chile) y la rotación usa `timezone.localdate()`; coinciden mientras `TIME_ZONE` sea `America/Santiago`. No hay prueba de la hora de verano repetida (efecto despreciable [inferido]).

## Propuestas de texto (los documentos protegidos no se editaron)

`plan-de-trabajo.md`: valen las de [bitacora-06-03-redaccion](bitacora-06-03-redaccion.md); con una precisión: en la viñeta de vigilancia, reemplazar «**Sobre qué base se calculan los porcentajes: P12, pendiente.**» por «**El porcentaje se calcula sobre lo medido más una base fija (RDA-027); sin base fija la orden no calcula el nivel.**» En el criterio de salida de la Fase 6, «el consumo de disco tiene umbrales fijados y se mide con una orden de solo lectura y, desde la 06-04, en la pantalla de la base».

`AGENTS.md`: sin cambios por la rotación ni por la medición. Dos opcionales: (1) sección 5, línea nueva `python manage.py medir_disco` («Mide `backups/` y `media/` de solo lectura y muestra la vista previa de la rotación; no borra nada»); (2) sección 4 («512 MiB de disco compartidos entre archivos y MySQL») **solo después de V1**.

## Commit sugerido

`Épica 6 - Iteración 06-03: rotación de respaldos en dos cajones, orden medir_disco de solo lectura y RDA-027; fase 1 en local, faltan el tope y la base fija (fase 2)` (168 caracteres)
