# Bitácora · 06-03 Gestión del disco · Fase 2 (2026-12-05)

- **Fecha:** 2026-12-05 (hora de Chile)
- **Agente:** Claude Code (Sonnet 5.5)
- **Estado final:** En revisión · fase 2 en local. Sin commit, sin etiqueta, sin migración, sin tocar producción. **Pendiente: el despliegue `v6.3-gestion-disco` (propuesta) y el día 0**, que hace el desarrollador.
- **Alcance:** fijar `TOPE_MEDICION_SEGUNDOS` (P7) y `BASE_FIJA_BYTES` (P12 = B) con las mediciones que pegó el desarrollador, corregir el texto de unidades de `medir_disco`, completar la prueba 15 y documentar. Partida: commit `211ed26` (fase 1). Ver la [iteración, «Fase 2»](../../10_epicas/epica-06-mantencion-respaldos/iteracion-06-03-gestion-del-disco.md) y la [evidencia](../../10_epicas/epica-06-mantencion-respaldos/evidencia-06-mantencion-respaldos/evidencia-06-03.md).
- **Origen de los datos:** salidas de consola pegadas por el desarrollador en el chat **[consola]**; el agente no ejecutó nada en producción, no abrió `backups/` y no ejecutó docker, mysql ni mysqldump. Lo que deduzco lo marco **[inferido]**.

## Resumen

Las dos constantes quedaron fijadas: **tope de 2,0 s** y **base fija de 205.172.438 bytes** (195,7 MiB). Con ellas, la producción del 2026-12-05 da 216.084.480 bytes = **40,2 % de 512 MiB, nivel «normal»** (el panel dice 40 %). Se resolvieron V1 y V2: **ni la base MySQL ni `/var/log` cuentan contra la cuota**, y el **panel rotula «MB» pero cuenta en MiB**. El texto de «Unidades» de la orden ya no dice «no se sabe». Un recorrido incompleto ahora **no declara nivel**.

## Medido, derivado e inferido

| Dato | Valor | Clase |
| :--- | ----: | :---- |
| Réplica: 11 corridas de `medir_disco` | 0,155 s (en frío); 0,012 a 0,014 s (tibias) | medido [consola] |
| Producción `v6.2` (20:24 UTC): `backups/` | 8.170.235 B (5 respaldos y un `.gitkeep` de 0 B) | medido [consola] |
| Ídem `media/` | 2.741.807 B (10 archivos; `referencias` 728.847 B en 2) | medido [consola] |
| `du -sk ~` | 211.020 KiB = 216.084.480 B | medido [consola] |
| Panel | 206,1 «MB» de 512,0 (40 %) | medido [consola] |
| Base MySQL; `/var/log`; `/tmp`; `~/.cache` | 2,48 MB; 800 KiB; 8 KiB; 32 MiB | medido [consola] |
| Total medido | 10.912.042 B | derivado (8.170.235 + 2.741.807) |
| Panel en MiB | 216.084.480 / 1.048.576 = 206,07 | derivado: el panel cuenta en MiB |
| **Base fija** | **205.172.438 B** | derivado (216.084.480 − 10.912.042) |
| Producción hoy | 216.084.480 B = 40,2 %: «normal» | derivado |
| V1 y V2 | no cuentan | derivado: 206,07 + 8 KiB = 206,08 (panel 206,1); con la base serían 208,5 y con `/var/log` 206,9 |
| Tope 2,0 s | — | **dicho** por el desarrollador |
| Subestimación de ~2 KiB por archivo chico de `media/` | — | **inferido** (bloques de 4 KiB); no medido |

Comprobé las sumas y las divisiones a mano con los datos pegados. **No consta** el tiempo de `medir_disco` en producción: solo se midió con `find` y `du`.

## Pruebas (regla 15)

| Etapa | Resultado |
| :---- | :-------- |
| Línea base (fase 1) | **743 pruebas, `OK`** (omitidas: 1) |
| Pruebas nuevas y ajustadas, **antes** de tocar el código | `test_disco`: 33 pruebas, **7 en rojo** (`FAILED (failures=7, skipped=1)`) |
| Después | `test_disco` + `test_rotacion_respaldos`: 62 pruebas, `OK` (1 omitida) |
| Suite completa después | **751 pruebas, `OK` (omitidas: 1)**, 658,2 s. 751 = 743 + 8 |

**Rojas antes de implementar (7):** `test_las_constantes_son_las_decididas` y `test_muestra_totales_unidades_y_que_es_un_piso` (ajustadas); y las nuevas `test_el_tope_decidido_corta_a_los_2_segundos_y_no_antes`, `test_con_la_base_decidida_la_produccion_del_2026_12_05_es_normal_y_da_40_2_por_ciento`, `test_con_la_base_decidida_muestra_su_valor_y_el_nivel_normal`, `test_las_unidades_dicen_que_el_panel_cuenta_en_mib` y `test_con_la_medicion_incompleta_no_muestra_nivel`.

**Honestidad sobre las otras tres nuevas:**

- `test_el_panel_cuenta_en_mib_aunque_diga_mb` es aritmética de las cifras pegadas: pasa siempre; documenta la conversión.
- `test_con_el_tope_vencido_la_medicion_queda_incompleta_y_sin_nivel` y `test_una_carpeta_ilegible_...` **pasaron antes de implementar solo porque la base fija valía `None`** (sin base no había nivel). No las vi rojas con el valor nuevo y el código viejo: protegen el cambio de `medir_disco` que impide el nivel con la medición incompleta, pero su «rojo previo» no está demostrado. La orden sí tiene su prueba roja (`test_con_la_medicion_incompleta_no_muestra_nivel`).
- Las pruebas que dependían de que la base fija valiera `None` (`test_sin_base_fija_no_hay_porcentaje_ni_nivel` y `test_sin_base_fija_lo_dice_y_no_calcula_el_nivel`) ahora la fijan a `None` explícitamente.

**Prueba 15 completa:** con el tope decidido (2,0 s) y un reloj que avanza 0,5 s por lectura, la medición corta tras dos archivos y queda `completa=False`; con un reloj quieto, no corta. **Prueba de producción:** con los mismos bytes (respaldos de 1.634.047 B ×5, ocho imágenes de 251.620 B y dos referencias de 364.423 y 364.424 B; los nombres son inventados) la medición da 10.912.042 B, usado 216.084.480 B, 40,2 % y «normal».

## Archivos modificados

| Archivo | Cambio |
| :------ | :----- |
| `pedidos/disco.py` | `TOPE_MEDICION_SEGUNDOS = 2.0` y `BASE_FIJA_BYTES = 205_172_438` con su origen y fecha; **cambio de código no pedido literalmente, necesario para la prueba pedida:** `nivel = None` si la medición quedó incompleta; docstring del módulo |
| `pedidos/management/commands/medir_disco.py` | Texto de «Unidades» (el panel cuenta en MiB), de registros (V2) y de «Es un piso» (V1); la base fija avisa que es la de producción; «Nivel: no se calcula…» si la medición es incompleta |
| `pedidos/tests/test_disco.py` | 8 pruebas nuevas, 4 ajustadas (ver arriba) |
| `docs/operacion/mantencion-diaria.md` | Sección 8: unidades, V1 y V2, cuadro de dónde salen las constantes, **recalibrar en cada despliegue**, bytes aparentes frente a bloques, nivel solo referencial fuera de producción |
| `docs/operacion/respaldo.md` | Una frase de estado («fases 1 y 2 en local, sin desplegar») |
| `_planificacion/10_epicas/.../iteracion-06-03-gestion-del-disco.md` | Estado, sección nueva «Fase 2», pruebas 15 y 15 bis, criterios, V1, R9, R10 y R11 |
| `_planificacion/10_epicas/.../evidencia-06-03.md` | Respuestas de los puntos 1 y 2, cálculo de V1 y V2, paso nuevo del día 0 (cronometrar la orden) |
| `_planificacion/10_epicas/.../definicion-epica-06.md` | Estado de la 06-03 |
| `_planificacion/00_producto/decisiones.md` | **Nota** de la fase 2 en la RDA-027 (la decisión no cambia) |
| `_planificacion/00_producto/registro-pendientes.md` | Estado, filas de la sección 3 (V1 y V2 resueltas; despliegue y día 0 nueva) e historial |
| `_planificacion/99_bitacora/.../bitacora-06-03-fase-2.md` (nuevo) | Esta |

**No se tocaron** `AGENTS.md`, `plan-de-trabajo.md`, `settings.py`, `requirements.txt`, modelos ni migraciones.

## Verificación

- `python manage.py check` → `System check identified no issues (0 silenced).`
- `python manage.py makemigrations --check --dry-run` → `No changes detected`. **Sin migración**; `sqlmigrate` no aplica.
- `python manage.py test pedidos` → **751 pruebas, `OK` (skipped=1)**, 658,2 s. La omitida es la de enlaces simbólicos (Windows).
- **Revisión de pantallas:** no aplica; no se tocó ninguna plantilla ni estático en la fase 2.

## Avisos

1. **El tope de 2,0 s no se probó en producción.** Salió de la réplica (0,155 s en frío, sin `media/`). En producción `media/` tiene 10 archivos: debería sobrar, pero **el tiempo de `medir_disco` allí no consta**. El día 0 lo cronometra. Si se cortara, la orden dice «INCOMPLETA» y no da nivel.
2. **Bytes aparentes frente a bloques.** El panel cuenta bloques (`du`: 211.020 KiB) y la orden bytes aparentes (185.940 KiB para todo el directorio personal). La base fija de hoy absorbe esa diferencia, pero **la orden subestima unos 2 KiB por cada archivo chico nuevo de `media/`** [inferido]. No se cambió el código, como se pidió. Medir bloques (`st_blocks`) sería el arreglo; queda como propuesta en el registro.
3. **`~/.cache` pesa 32 MiB y está dentro de la base fija.** Si se limpia, la base fija sobrestima en ~32 MiB y el nivel sale más alto que el real (error del lado seguro); la regla de recalibración (diferencia mayor a 2 MiB) lo cubre en los dos sentidos.
4. **La base fija envejece.** Cada despliegue cambia código, dependencias y caché. **Recalibrar en cada despliegue** si el panel y (base fija + medido) difieren en más de 2 MiB: panel en bytes − «Exacto» de `medir_disco`. Falta saber cada cuánto actualiza el panel su cifra [no consta]: toma el panel y `du` en el mismo minuto.
5. **El nivel es solo referencial fuera de producción.** La base fija es la de producción: en la réplica o en la máquina de desarrollo, «normal» no describe ningún disco real. La orden lo avisa en la línea de la base fija.
6. **Nivel con la medición incompleta.** En la fase 1 un recorrido cortado igual calculaba el nivel (podía decir «normal» con un piso cortado). Ahora no. Es un cambio de comportamiento no previsto en la iteración, pedido por la prueba que me diste; lo dejo anotado en la iteración y en la nota de la RDA-027.
7. **Contradicción con `AGENTS.md`, sección 4:** dice «512 MiB de disco compartidos entre archivos y MySQL»; lo medido dice que la base no cuenta. No es una contradicción con una RDA (la RDA-027 dejaba V1 sin afirmar); la RDA-004 repite la cuota, sin entrar en ese detalle [no la releí completa]. Propuesta abajo.
8. **Siguen igual** R1 (el respaldo previo se genera con la regla vieja y empuja fuera el más antiguo de los 5) y R2 (retroceder borra el cajón 2).
9. **Cifras con el redondeo del panel:** el panel da un decimal (206,1) y `du` es la referencia exacta; V1 y V2 se concluyen con una diferencia de 2,4 y 0,8 MiB, mayor que ese redondeo.

## Propuestas de texto (los aplica el desarrollador)

**`AGENTS.md`, sección 4, «Hosting»:**

- **Texto actual:** «…512 MiB de disco compartidos entre archivos y MySQL, un solo worker uWSGI…»
- **Propongo:** «…512 MiB de disco para los archivos de la cuenta (código, entorno, caché, `media/` y `backups/`; la base MySQL y los registros de `/var/log` no cuentan, medido el 2026-12-05; el panel rotula «MB» pero cuenta en MiB), un solo worker uWSGI…»
- **Por qué:** el texto actual es inexacto; si no cambia, un agente puede sumar la base al disco y fijar mal los umbrales. **Si no se hace:** la sección 4 y la RDA-027 se contradicen.

**`AGENTS.md`, sección 5 (opcional):** agregar `python manage.py medir_disco` con el comentario «Mide `backups/` y `media/` de solo lectura, muestra el porcentaje de la cuota y la vista previa de la rotación; no borra nada».

**`plan-de-trabajo.md` (0.2, 6.3 y criterio de salida de la Fase 6):** valen las propuestas de [bitacora-06-03-redaccion](bitacora-06-03-redaccion.md) y de la [fase 1](bitacora-06-03-fase-1.md), con una adición en la viñeta de vigilancia de 6.3: «El porcentaje se calcula sobre lo medido más una base fija de producción (205.172.438 bytes el 2026-12-05) que se recalibra en cada despliegue; la base MySQL y los registros de PythonAnywhere no cuentan contra la cuota; el panel cuenta en MiB. Un recorrido incompleto no declara nivel.»

## Pendientes

- **Desarrollador:** commit, etiqueta `v6.3-gestion-disco` (propuesta; retroceso `v6.2-mantencion-diaria`), respaldo previo (R1: descargar antes el más antiguo de los 5), despliegue y día 0 con el tiempo de `medir_disco` en producción y la recalibración de la base fija (evidencia, punto 3); aplicar los textos de arriba.
- **Opcional:** decidir si `medir_disco` pasa de bytes aparentes a bloques (aviso 2).
- **Otros documentos:** `docs/operacion/pruebas.md` y `despliegue.md` (fila de la etiqueta) no se tocaron; los actualiza el día del despliegue.

## Commit sugerido

`Épica 6 - Iteración 06-03: fija el tope (2,0 s) y la base fija (205.172.438 B) de medir_disco con las mediciones de producción; V1 y V2 resueltas; fase 2 en local, sin desplegar` (180 caracteres)
