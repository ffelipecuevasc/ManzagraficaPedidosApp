# Iteración 06-03 · Gestión del disco

- **Épica:** 06 · Mantención automatizada y respaldos
- **Estado:** **Terminada (2026-12-05, `v6.3-gestion-disco`).** Desplegada sobre `25bfdee` (reinicio efectivo a las 18:57:14, hora de Chile), día 0 hecho, sin retroceso, por la evidencia del desarrollador ([evidencia-06-03](evidencia-06-mantencion-respaldos/evidencia-06-03.md), [bitacora-06-03-cierre](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-03-cierre.md)). **Salvedad:** el primer corte **automático** (2026-12-15 [inferido por calendario]) y el tiempo de la primera visita de ese día quedan como **pendientes no bloqueantes**; falta el SHA-256 del respaldo previo y su `CUMPLE D2`. ~~**En revisión · fase 2 en local (2026-12-05).**~~ Fase 1 publicada en `211ed26` (rotación en dos cajones, `medir_disco`, documentación; sin migración). **Fase 2 hecha en local, sin commit ni despliegue:** `TOPE_MEDICION_SEGUNDOS = 2,0` y `BASE_FIJA_BYTES = 205.172.438` fijadas con las mediciones del desarrollador (ver «Fase 2: mediciones y constantes»); V1 y V2 resueltas; prueba 15 completa; texto de «Unidades» corregido ([bitacora-06-03-fase-2](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-03-fase-2.md), [evidencia-06-03](evidencia-06-mantencion-respaldos/evidencia-06-03.md)). **Pendiente:** el despliegue `v6.3-gestion-disco` y el día 0 (los hace el desarrollador). ~~Falta la fase 1 en local; falta la fase 2: las dos constantes valen `None`; hasta que tengan valor no se despliega.~~ ~~Pendiente (redactada el 2026-12-05). D1 a D7 resueltas; P1 a P12 por confirmar.~~ **(2026-12-05, dicho por el desarrollador)** D1 a D7 resueltas; P1, P3 a P9 y P11 aceptadas como estaban propuestas; **P12 = B**; P2 y P10 confirmadas; RDA-027 redactada y aceptada. Historia: [bitacora-06-03-redaccion](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-03-redaccion.md).
- **Subfase del plan:** 6.3 (`plan-de-trabajo.md`, «FASE 6»). Su texto pide «reducir» la retención de volcados y un «registro de evento» al cruzar un umbral; ninguna de las dos cosas es lo decidido (ver «Contradicciones y avisos»).
- **Depende de:** 06-02 `Terminada` (2026-12-05, `v6.2-mantencion-diaria`) [documento: registro].
- **Es dependencia de:** 06-04 (la pantalla de la base lee la medición del disco que deja esta iteración) [documento: definición de la épica, alcance 4; D5].
- **RDA relacionadas:** RDA-026 (la rotación corre dentro del paso de respaldo de la primera visita del día; sin excepción nueva), RDA-008 (inventario cerrado de eventos: **no cambia**), RDA-007 (un despliegue, un propósito; etiqueta), RDA-021 (día 0 y retroceso), RDA-004 (plan gratuito), RDA-002 (los volcados traen datos personales). **RDA-027** (rotación en dos cajones y medición del disco de solo lectura): **Aceptada el 2026-12-05** ([decisiones.md](../../00_producto/decisiones.md)).
- **Hallazgos que trata:** **AUD-02-019** (Media, rotación por cantidad): lo cierra la rotación en dos cajones. **AUD-01-014** (Media, respaldos en el mismo disco): **no lo cierra** (la copia fuera del servidor es de la Épica 14) y su acción recomendada («retención de dos o tres en servidor») queda contradicha por D1: ver avisos. **AUD-02-023** (las imágenes de `media/` no están en el respaldo): solo se **mide** (D4); la copia es de la Épica 14.
- **Cambio de esquema:** **ninguno.** Sin tablas nuevas (regla 8.11), sin tipos de evento nuevos (RDA-008), sin migración. Si la ejecución descubriera que hace falta una, se detiene y se consulta (`AGENTS.md`, sección 11).
- **Respaldo previo al despliegue:** **obligatorio**, y por una razón concreta: esta iteración cambia el código que **borra** respaldos. Ver «Despliegue», paso 1: el respaldo previo se genera con la rotación vieja y empuja fuera el más antiguo de los 5 actuales.
- **Etiqueta:** `v6.3-gestion-disco` (**propuesta**; la crea el desarrollador). Retroceso: `v6.2-mantencion-diaria` (`652f096`) [documento: despliegue.md, sección 5].
- **Archivos que tocará la ejecución (previsto) [inferido]:**
  - `pedidos/utils.py` (rotación: clasificación y borrado; el análisis del nombre y de los cortes que hoy vive en `mantencion.py`; docstrings de `generar_respaldo_mysql` y `limpiar_backups_antiguos`).
  - `pedidos/mantencion.py` (importa lo movido; **actualiza el comentario de `hay_respaldo_desde`**, líneas 117 a 120).
  - Un módulo nuevo para la medición, p. ej. `pedidos/disco.py` (nombre `PENDIENTE_DESARROLLADOR`) y la orden `pedidos/management/commands/medir_disco.py`.
  - `pedidos/tests/` (dos archivos nuevos y el ajuste de `test_mantencion.py`, `MarcaDelCorteTests`, y de `test_errores.py:112`).
  - `docs/operacion/respaldo.md` (secciones 1, 2 y 5), `docs/operacion/mantencion-diaria.md` (sección 1, R3), `docs/operacion/despliegue.md` (fila de la etiqueta) y `docs/operacion/pruebas.md`.
  - **No toca** `models.py`, migraciones, estáticos, `settings.py`, `requirements.txt` ni `PedidosApp/`. **Hecho en la fase 1 (real):** `pedidos/utils.py`, `pedidos/mantencion.py`, `pedidos/disco.py` (nuevo), `pedidos/management/commands/medir_disco.py` (nuevo), `pedidos/tests/test_rotacion_respaldos.py` y `test_disco.py` (nuevos), ajustes a `test_mantencion.py`, `test_errores.py` y `test_restauracion_endurecida.py`, el tooltip de `respaldar_bd.html` («rotación de 5» pasó a «rotación de respaldos»; es un texto, no un estilo), el comentario de `scripts/diagnostico/medir_volcado.py`, y `docs/operacion/` (`respaldo.md`, `mantencion-diaria.md`, `retroceso.md`).

## Objetivo

Que los respaldos del servidor dejen de desaparecer por el simple paso de los clics (la rotación por cantidad) y se conserven por antigüedad, y que el uso del disco se pueda **medir con una orden de solo lectura, con umbrales fijados**, sin tocar `media/referencias/` ni agregar tablas, eventos o migraciones.

## Cómo se lee este documento

Cada dato lleva su origen: **[código]** (leído el 2026-12-05), **[documento]** (otro archivo de `_planificacion/` o `docs/`), **[consola]** (pegado por el desarrollador en un documento), **[dicho]** (lo afirma el desarrollador en el chat) o **[inferido]** (deducción mía, por confirmar). Lo que **propongo** y no está decidido lo digo así. Los ejemplos de «Qué se aprende» **no son código del proyecto**. Nada de lo que aquí aparece como cifra de producción es una estimación: salen de documentos con su origen.

## Qué pasa hoy (evidencia)

### 1. Tres respaldos del 2026-12-01 se perdieron el 2026-12-04 por la rotación por cantidad

El 2026-12-01 el desarrollador generó tres respaldos manuales, uno antes de cada despliegue del día. El 2026-12-04, tres respaldos nuevos empujaron fuera a los tres, uno por uno, porque la rotación conserva solo los 5 más recientes sin importar su fecha.

| Respaldo (hora de Chile) | Motivo | Cómo desapareció |
| :----------------------- | :----- | :--------------- |
| 01-12 10:08:08 | Previo al despliegue de la 05-01 [documento: evidencia-05-01, A3] | El 04-12 12:21: la corrida de medición del volcado en producción lo empujó fuera [documento: evidencia-06-02, sección 1; iteración 06-02, R3] |
| 01-12 14:05:14 | Previo al despliegue de la 05-02 [documento: evidencia-05-02] | El 04-12 con el respaldo del botón de las 15:12:24 [inferido por el orden de rotación: el más antiguo sale primero] |
| 01-12 20:08:25 | Previo al despliegue de la 14-06 [documento: evidencia-14-06] | El 04-12 con el respaldo forzado de las 15:30:22 (día 0 de la 06-02) [documento: evidencia-06-02, sección 4: «se perdieron los dos del 01-12»] |

- Después del día 0 quedaron 5 respaldos: dos del 03-12 y tres del 04-12 [consola: evidencia-06-02, 4.2]. El 2026-12-05 seguían «los mismos 5» [documento: registro, 2026-12-05].
- **Matiz que cambia la gravedad:** cada uno de los tres se verificó con `scripts/verificar_respaldo.py` (`VÁLIDO`, 20 de 20) [documento: respaldo.md y las evidencias citadas], lo que exige tenerlo descargado en el equipo del desarrollador [inferido]. Lo que se perdió es la **copia del servidor**, no la única copia. El defecto de diseño es el mismo igual: ninguno de los tres era un «corte» automático, pero el primero del 01-12 era justamente «el primer respaldo con fecha igual o posterior al corte del 01-12», el que D1 manda proteger.
- **Corrección de fecha respecto del encargo:** el encargo dice «tres respaldos borrados el 2026-12-01». Los archivos son **del** 2026-12-01; se borraron el 2026-12-04. Lo dejo así escrito porque es lo que dicen las evidencias; si el desarrollador se refería a otra cosa, que lo corrija.

### 2. Cómo rota el código hoy [código: `pedidos/utils.py:137-245`]

- `generar_respaldo_mysql(prefijo, tope_segundos)` termina llamando `limpiar_backups_antiguos(backup_dir, mantener=5)`, **con cualquier prefijo** (también con `emergencia`).
- `limpiar_backups_antiguos` toma **todo `*.sql`** del directorio salvo los que empiezan con `emergencia_`, los ordena por **fecha de modificación** y borra los más antiguos hasta dejar 5. No mira la fecha del nombre, no distingue un respaldo de un archivo suelto y no conoce los cortes del día 1 y 15.
- El respaldo de emergencia (04-04, D5) queda fuera de la cuenta y de la rotación, y de él se conserva solo el último (`generar_respaldo_mysql`, líneas 209 a 217) [código].
- Un error al borrar un archivo (`OSError`) se registra con `logger.warning` y la rotación sigue con los demás [código].

### 3. Lo que la mantención ya sabe de los cortes [código: `pedidos/mantencion.py:63-126`]

- `corte_vigente(hoy)` entrega el día 1 o 15 más reciente.
- `_fecha_del_respaldo(nombre)` entrega la fecha de Chile del nombre `respaldo_dd-mm-aaaa_HH-MM-SS.sql`, o `None` si el nombre no es de un respaldo (patrón `_NOMBRE_DE_RESPALDO`, fecha imposible incluida).
- `hay_respaldo_desde(corte)` dice si hay un respaldo con fecha igual o posterior al corte. Es **la lógica de la marca** que D1 reutiliza para el cajón 2.
- **El comentario de `hay_respaldo_desde` dice** (líneas 117 a 120): «La rotación por cantidad conserva los 5 más recientes, así que el más reciente, que es el que marca el corte, nunca se la lleva». Con la rotación en dos cajones la frase sigue siendo cierta, pero deja de describir la rotación completa: hay que reescribirla (ver «Alcance», punto 4).

### 4. El disco: qué se sabe y qué no

| Dato | Valor | Origen |
| :--- | :---- | :----- |
| Cuota del plan | 512 MiB | [documento: `AGENTS.md`, sección 4] |
| Uso medido el 2026-10-20 | **Panel de PythonAnywhere: 180,8 MB de 512 (35 %).** `du` de los archivos de la cuenta: 181 MB (proyecto 150; `.cache` 31; `.virtualenvs`, `.local` e `.ipython` 1 cada una) | [documento: linea-base-produccion.md, filas «Uso de disco»] |
| Peso de la base ese día | 2,20 MB (datos más índices; «referencial»: las estadísticas de `information_schema` pueden tener hasta 24 h) | [documento: linea-base-produccion.md] |
| **Lo que medirá esta iteración ese mismo día** (`backups/` más `media/`) | **≈ 9 MB**: 6,19 MB de cinco volcados [documento: respaldo.md] más unos 3 MB de `media/` [documento: respaldo.md, sección 7]. Es **≈ 1,8 % de 512**, frente al 35 % que usaba la cuenta | [cálculo mío] |
| Volcado de producción | 1.438.471 B (2026-10-20) y 1.635.979 B (2026-12-03): **+13,7 % en 6 semanas** | [documento: respaldo.md, sección 6; cálculo mío] |
| `media/` el 2026-10-20 | 11 archivos, unos 3 MB | [documento: respaldo.md, sección 7] |
| Tope por imagen subida | 5 MiB (`TOPE_IMAGEN_BYTES`) | [código: `limite_acceso.py:36`] |
| Imágenes de referencia | `ImageField(upload_to='referencias/')`; no tienen política alguna | [código: `models.py:55`; plan 6.3] |
| Tamaño de la base | Se calcula a diario con `obtener_peso_real_bd()` (`information_schema`, datos más índices) y queda en `HistorialBD.tamano_mb` | [código: `utils.py:298-324`, `models.py:303-318`] |
| Archivos de registro propios de la app | **Ninguno:** todo va a `stderr`; `server.log`, `error.log` y `access.log` los produce PythonAnywhere | [código: `settings.py:340-345`] |
| ¿La base MySQL cuenta contra los 512 MiB? | **Resuelto el 2026-12-05 [consola]: NO cuenta** (ver «Fase 2»). Lo que sigue es la situación de la redacción, **superada**: **No estaba verificado.** `AGENTS.md` y el plan lo dan por dicho; **esta iteración no lo afirma ni lo descarta**. **Indicio, no prueba:** el 2026-10-20 el panel marcó 180,8 MB y `du` 181 MB; si la base (2,20 MB, referencial) contara, el panel marcaría ≈ 183. Los redondeos, los momentos distintos de cada cifra y el desfase del panel impiden concluir | Punto por verificar V1 |

### 5. Retención de registros: lo que ya está cubierto

- `RegistroEvento`: la mantención purga los eventos con más de 365 días (`RETENCION_EVENTOS_DIAS`) desde la 06-02 [código: `mantencion.py`, paso `purga`].
- `HistorialBD`: **no se purga (D7).** El gráfico anual usa todo el historial, y una fila por día de Chile son unas 365 filas por año [inferido de la RDA-009]. El tamaño por fila no está medido; no hay cifra.
- Esta iteración **no crea tablas**, así que la regla 8.11 («toda tabla nueva nace con su política de retención») no se activa.

## Alcance

1. **Rotación de respaldos en dos cajones (D1, AUD-02-019).** `limpiar_backups_antiguos` pasa a decidir con una **función pura** (recibe nombres, tamaños y «hoy»; devuelve qué conservar y qué borrar) y a ejecutar el borrado aparte. La regla completa, con sus bordes, está en la sección siguiente.
2. **Medición del disco (D2, D4, D5).** Una función de solo lectura que mide `backups/`, `media/` y `media/referencias/`, calcula el porcentaje de la cuota de 512 MiB y devuelve un nivel (**amarillo desde el 70 %, rojo desde el 85 %**), con un **tope de tiempo**. La orden `python manage.py medir_disco` la imprime. No escribe archivos, base ni logs, no deja evento y no migra.
3. **Dejar `media/referencias/` solo medido (D4):** ningún código lo borra, comprime ni limita.
4. **Actualizar los textos que describen la rotación**: el comentario de `hay_respaldo_desde`, las docstrings de `generar_respaldo_mysql` («mantiene solo los 5 más recientes») y `limpiar_backups_antiguos`, el comentario «la 06-03 hereda» sobre la excepción de emergencia, y `respaldo.md` (sección 1: «conserva solo los 5 más recientes»; sección 2, opción B, paso 3: «también cuenta en la rotación»; sección 5, tabla de retención). Se comprueba con una búsqueda de texto (criterio de aceptación).
5. **La orden de medición también sirve para verificar la rotación sin logs** (propuesta P9): muestra cómo repartiría `backups/` en cajones y qué borraría, **sin borrar nada**.
6. **Verificar la cuota (V1, V2):** pasos para el día 0, hechos por el desarrollador (ver «Verificación del día 0»).
7. Documentación operativa, bitácora y registro.

## La regla de la rotación (D1) en detalle

**Entradas:** los archivos regulares de `backups/` (no directorios ni enlaces) y «hoy» (`timezone.localdate()`, día de Chile; regla 8.6).

1. **Reconocidos:** los nombres que calzan con `respaldo_dd-mm-aaaa_HH-MM-SS.sql` con fecha real (la misma regex y comprobación que usa la marca del corte). El `emergencia_` tiene su regla aparte (D3). **Todo lo demás se ignora: no cuenta, no se protege y no se borra** (P2).
2. **Orden:** por fecha y hora **del nombre**, del más reciente al más antiguo (P1). Hoy se ordena por fecha de modificación; copiar o tocar un archivo la cambia, el nombre no.
3. **Cajón 1:** los **5 más recientes**. Igual que hoy.
4. **Cajón 2:** para cada **corte** (día 1 y 15) con `hoy − 90 días ≤ corte ≤ hoy` (extremos incluidos, P5), se protege **el primer respaldo reconocido, no vacío (P3), con fecha del nombre igual o posterior al corte**. Es un conjunto: un mismo archivo puede proteger a más de un corte.
5. **Se borran** los reconocidos que no están en ningún cajón. El cajón 2 solo pierde un archivo **por antigüedad**: cuando su corte sale de la ventana de 90 días, o cuando ya no es el primero ≥ corte. Un respaldo nuevo nunca desplaza a un archivo del cajón 2.

**Propiedades que las pruebas fijan:** nunca borra el más reciente; con 5 o menos respaldos no borra nada; ejecutarla dos veces seguidas no borra más; el cajón 2 tiene como mucho 7 archivos (la ventana de 90 días contiene entre 5 y 7 cortes: **probado con el calendario de 2026 y 2027**; la redacción decía «6 o 7» y se corrigió) y el total no pasa de 12.

**Tamaño del conjunto.** D1 propuso ~11 archivos (5 + 6 cortes) y ≈3,3 % de 512 MiB [dicho]; con el volcado del 2026-12-03 (1.635.979 B), 11 archivos son ≈17,2 MiB (≈3,4 %) y 12 son ≈18,7 MiB (≈3,7 %) [cálculo mío]. El volcado crece (+13,7 % en 6 semanas): la vigilancia de D2 está para eso.

### Bordes (cada fila es una prueba)

| Caso | Qué debe pasar |
| :--- | :------------- |
| **Reproduce el 01 al 04-12** (tres del 01-12, dos del 03-12, tres del 04-12; hoy = 04-12) | Cajón 1: los 5 más recientes. Cortes en la ventana: 15-09, 01-10, 15-10, 01-11, 15-11 y 01-12; el primer respaldo ≥ cada uno es el **01-12 10:08:08**. Se conserva (6 archivos) y se borran solo los dos del 01-12 de 14:05 y 20:08. **Falla con el código actual** (borra los tres) |
| **Cambio de mes** | Un respaldo del 14 no cubre al corte del 15 (lo cubre el 15 o uno posterior); uno del 30 o 31 no cubre al corte del 1 siguiente |
| **Cambio de año** (hoy = 2027-01-10, ventana desde 2026-10-12) | Cortes: 15-10, 01-11, 15-11, 01-12, 15-12 y 2027-01-01 (6). Cruza el año sin confundir el mes 12 con el 1 |
| **Día 31** (hoy = 2026-12-31, ventana desde 2026-10-02) | Cortes: 15-10, 01-11, 15-11, 01-12 y 15-12 (5): el corte del 01-01-2027 **todavía no existe**. Un respaldo del 31 es del cajón 1 y no inventa un corte |
| **Cortes exactamente 1 y 15** | Un respaldo fechado el 15 cubre al corte del 15; el fechado el 14 no |
| **Un corte sin respaldo** | Si ningún respaldo es ≥ ese corte, no se protege nada por él y no hay error (el de hoy, si es 1 o 15, se pone al día en la visita siguiente, 06-02). Si el primero ≥ corte es de semanas después, ese es el protegido |
| **Un archivo para dos cortes** | Se protege una sola vez; el total no se duplica |
| **Borde de los 90 días** | Un corte justo en `hoy − 90 días` entra; el del día anterior no (P5). Cuando sale, su archivo deja de estar protegido y, si no es de los 5 más recientes, se borra |
| **Nombres que no son de respaldo** | `notas.txt`, `respaldo_final.sql`, `respaldo_31-02-2026_08-00-00.sql` (fecha imposible), `respaldo_15-10-2026.sql` (sin hora), `.gitkeep`, `….sql.parcial`, `medicion_…sql`: **ni cuentan ni se borran** (P2) |
| **El directorio `tmp`** | `backups/tmp/` (la subida de «Restaurar») es un directorio: se ignora y su contenido no se toca. Incluye el caso de **un directorio llamado como un respaldo** (`respaldo_01-10-2026_10-00-00.sql/`): no se trata como archivo (ni `os.remove` ni `getsize` sobre él) |
| **Respaldo vacío (0 bytes)** | No protege a ningún corte (P3). Puede salir en el cajón 1 como hoy, pero no desplaza a uno sano del cajón 2 |
| **`emergencia_`** | Fuera de ambos cajones y de la cuenta de los 5; se conserva solo el último (pruebas de la 04-04 siguen verdes) |
| **Hora de Chile** | A las 22:00 de Chile del día 31 (01:00 UTC del día 1) «hoy» es el 31, no el 1; la ventana usa `localdate()` con la hora congelada en la prueba |
| **La marca del corte** | Después de rotar, `hay_respaldo_desde(corte_vigente)` sigue siendo verdadero |
| **Error al borrar** | Un `OSError` (p. ej. el archivo ya no está) se registra y la rotación sigue con los demás, como hoy |
| **Ante la duda, no borrar** | Si un nombre no se puede interpretar, queda fuera: la función nunca borra lo que no reconoce |

## Fuera de alcance

- **Restauración dentro de la petición (D6):** fuera de la 06-03; anotada para la **Épica 14** [registro, sección 4: antes decía «evaluar en la 06-03 o en la Épica 14»].
- **Purgar `HistorialBD` (D7).** Ni borrar, comprimir o limitar `media/referencias/` (D4).
- **La pantalla** con el uso del disco y la antigüedad del último respaldo: 06-04 (D5). La función y la orden quedan listas para que ella las lea.
- **Un cuarto paso en la mantención diaria que mida el disco:** D2 y D5 piden función y orden; D2 descarta logs, eventos y migración, así que no habría dónde dejar el resultado. Se anota como aviso (ver bitácora, aviso 3), no se hace.
- **Copia de los respaldos y de `media/` fuera del servidor:** Épica 14 (AUD-01-014, AUD-02-023, AUD-02-024).
- **Una tabla o un evento nuevos** para guardar el historial del disco: no se hace (RDA-008, D2). El crecimiento de la base ya se ve en `HistorialBD.tamano_mb`; el de `backups/` y `media/` no tiene historial (aviso para la 06-04).
- Modo estricto de `sql_mode` (06-05), aviso por correo (Épica 11).
- Editar `AGENTS.md`, `plan-de-trabajo.md` o cualquier documento protegido: solo se proponen textos.

## Decisiones (D1 a D7, dichas por el desarrollador el 2026-12-05)

No hay opciones tachadas: el desarrollador las decidió en el chat y yo no tengo las alternativas que descartó, así que no las invento. Lo que propuso el agente y se aceptó va señalado.

| # | Decisión | Qué deja abierto |
| :- | :------- | :--------------- |
| D1 | **Rotación en dos cajones:** (1) los 5 más recientes, como hoy; (2) por cada corte (día 1 y 15) de los últimos 90 días se protege el primer respaldo con fecha igual o posterior (la lógica de la marca de la mantención); el cajón 2 se borra solo por antigüedad. **Los 90 días y los ~11 archivos (≈3,3 % de 512 MiB) los propuso el agente y se aceptaron** | Los puntos P1 a P5 de abajo |
| D2 | **Vigilancia del disco:** medición de solo lectura (`backups/`, `media/` y registros), con tope de tiempo, sin logs, sin evento nuevo y sin migración (RDA-008 no cambia). **Umbrales aceptados:** amarillo desde 70 % y rojo desde 85 % de 512 MiB; es **un piso** de lo que PythonAnywhere cuenta | El valor del tope de tiempo (P7); qué son «registros» (P10); «sin logs» (P6); **sobre qué base se calculan los umbrales (P12)** |
| D3 | El respaldo `emergencia_` mantiene su excepción: fuera de la rotación, solo el último | Nada |
| D4 | `media/referencias/`: solo medir y mostrar; no se borra, no se comprime y no se limita | Nada |
| D5 | **Entrega:** función de medición con sus umbrales y la orden `python manage.py medir_disco`; la pantalla es de la 06-04 | Si la mantención diaria la llama (aviso 3) |
| D6 | La restauración dentro de la petición queda fuera de la 06-03; anotada para la Épica 14 | Nada |
| D7 | `HistorialBD` no se purga (el gráfico anual usa todo el historial); la retención de registros ya la cubre la purga de eventos (06-02) | Nada |

### Puntos de diseño: propuesta del agente, **confirmados el 2026-12-05** (dicho por el desarrollador)

Ninguno cambia lo decidido; cada uno es un hueco que la regla necesita llenar. **P1, P3 a P9 y P11: aceptadas como están. P2 y P10: confirmadas. P12 = B** (la fila de abajo conserva las tres opciones; la elegida es la B). En la fase 1, la base fija y el tope valen `None` (P12 y P7).

| # | Punto | Propuesta | Por qué |
| :- | :---- | :-------- | :------ |
| P1 | Con qué se ordena y se compara | La **fecha y hora del nombre**, no la de modificación | Es lo que ya usa la marca del corte; la fecha de modificación cambia al copiar o tocar un archivo. Hay una hora al año repetida por el cambio de horario (el nombre usa hora local); el efecto es despreciable [inferido] |
| P2 | Qué pasa con los archivos que no son `respaldo_…` | **No se cuentan ni se borran** | «Lo que no reconoces, no lo borras.» **Cambia** lo de hoy y lo que dice `respaldo.md` (opción B, paso 3: un volcado a mano «también cuenta en la rotación»): un volcado hecho a mano con otro nombre ya no se rota y habría que borrarlo a mano. Lo cuenta `medir_disco` en `backups/` |
| P3 | Respaldos de 0 bytes | No protegen a un corte | Un `.sql` vacío hecho a mano no debe quedarse con la protección y dejar que se borre uno sano (hermano de AUD-02-019, 04-04). No se valida el contenido: leer 12 volcados en cada rotación sería caro |
| P4 | Dónde vive el código | La clasificación y el análisis del nombre en `utils.py` (ya tiene `PREFIJO_EMERGENCIA` y la rotación); `mantencion.py` los importa; la medición, en un módulo propio | `utils.py` no puede importar de `mantencion.py` (ya importa de `utils`): evita un ciclo |
| P5 | La ventana de 90 días y «hoy» | `corte >= hoy − 90 días` (inclusive), con `hoy = timezone.localdate()` inyectable en la función | Hace probables los bordes sin congelar el reloj en todas las pruebas |
| P6 | «Sin logs» | La medición no escribe líneas de registro en el camino normal; **un fallo inesperado sí** deja `logger.exception` (regla 8.4) | Con los logs no confiables (RDA-026, actualización del 2026-12-05) el resultado se lee de la salida de la orden, no del registro |
| P7 | Tope de tiempo de la medición | **Fijado el 2026-12-05: 2,0 s** (ver «Fase 2»). Antes: constante con valor **`PENDIENTE_DESARROLLADOR`**, fijada **después de medir** (≥ 10 corridas de `medir_disco` en la réplica y 3 en producción el día 0), con margen amplio, como en la 06-02 (D3). Mientras tanto vale `None` y no corta. Al cortarse, el resultado dice «incompleta» y es un piso | No invento una cifra. **La réplica no trae `media/`** (respaldo.md, sección 7): el tiempo de recorrer `media/` solo se mide en producción |
| P8 | Tamaño de la base | La orden lo muestra como **dato informativo aparte** (`obtener_peso_real_bd()`, ya existe), **sin sumarlo al porcentaje** hasta resolver V1 | Es una línea y no agrega consultas peligrosas; ayuda a resolver V1. Si el desarrollador no lo quiere, se quita |
| P9 | Vista previa de la rotación | `medir_disco` muestra cuántos respaldos hay en cada cajón y cuáles se borrarían, **sin borrar** | Es la forma de verificar la rotación en producción sin depender de logs (día 0) |
| P10 | «Registros» (D2) | **No medidos por ahora:** la app no tiene archivos de registro propios [código] y los de PythonAnywhere están fuera del proyecto. La orden dice «registros: no medido (V2)» | No puedo medir lo que no sé dónde está ni si cuenta contra la cuota. Si el desarrollador sabe la ruta, se agrega. **Aparta parte de D2:** ver aviso 6 |
| P11 | Un fallo de la rotación | Solo se captura `OSError` por archivo, como hoy; la clasificación es pura y no debe fallar | Un respaldo ya creado no puede perderse por un error de la rotación |
| **P12** | **Sobre qué base se calcula el porcentaje** (**pide decisión: cambia el sentido de D2**) | **A (D2 al pie de la letra): sobre lo medido** (`backups/` + `media/`). **B (recomendada): sobre lo medido más una «base fija»** (código, entorno, caché: todo lo que la orden no recorre), constante que se fija el día 0 con la diferencia entre lo que informa el panel de PythonAnywhere y lo que mide `medir_disco`; la salida muestra ambas cifras. C: medir todo el proyecto (`BASE_DIR`, 150 MB el 2026-10-20), que sigue sin incluir `.cache` ni el entorno virtual | Con los datos del 2026-10-20, lo medido es ≈ 1,8 % de 512 y el resto fijo ≈ 172 MB; **el disco se llenaría cuando lo medido llegara a ≈ 340 MB, o sea ≈ 66 % de la cuota: el amarillo del 70 % y el rojo del 85 % nunca se encenderían antes de quedarse sin espacio** [cálculo mío con cifras de hace 6 semanas, en MB y MiB mezclados; hay que rehacerlo con la medición del día 0]. Con B los umbrales sirven; su costo es una constante que hay que revisar cuando cambien las dependencias. `PENDIENTE_DESARROLLADOR` |

## Pruebas esperadas (regla 15: se escriben antes y fallan con el código actual)

Ninguna ejecuta `mysqldump` (se reemplaza `generar_respaldo_mysql`, como en la 06-02). Los archivos de prueba son nombres con contenido de 1 byte en una carpeta temporal; la hora se congela con `ayudas.congelar_hora` o se pasa `hoy`. Línea base: **671 pruebas, `OK`** al cierre de la fase 2 de la 06-02 [documento: bitacora-06-02-fase-2]; se confirma al empezar.

**Rotación (`test_rotacion_respaldos.py`, nuevo):**

1. Cajón 1: los 5 más recientes por nombre; con 5 o menos, no borra.
2. **La secuencia del 01 al 04-12** conserva el 01-12 10:08:08 y borra solo dos (falla hoy: borra los tres).
3. Cajón 2 en los bordes de la tabla: cambio de mes, cambio de año, día 31, cortes 1 y 15, corte sin respaldo, un archivo para dos cortes, borde de 90 días (entra el día 90, no el 91).
4. El cajón 2 pierde un archivo solo cuando su corte sale de la ventana (se mueve «hoy» 1 día y se comprueba).
5. Nombres que no son de respaldo y el directorio `tmp` (y un directorio con nombre de respaldo): intactos y sin error.
6. Respaldo vacío: no protege.
7. `emergencia_`: fuera de la cuenta y de ambos cajones (se reutilizan las pruebas de la 04-04, que siguen verdes).
8. Idempotencia y «nunca borra el más reciente» (con una familia de casos generados).
9. Un `OSError` al borrar un archivo: se registra y sigue.
10. `generar_respaldo_mysql` (con el volcado reemplazado) aplica la rotación nueva.
11. **Ajustes:** de `MarcaDelCorteTests` (`test_la_rotacion_por_cantidad_nunca_borra_la_marca` y `test_la_rotacion_no_toca_el_de_emergencia_ni_lo_cuenta`, que hoy ordenan con `os.utime`) y de la llamada de `test_errores.py:112` (`mantener=1`).

**Medición (`test_disco.py`, nuevo; fallan porque el módulo no existe):**

12. Suma bytes y archivos de `backups/` (incluye `tmp/`), `media/` y `media/referencias/` (esta última **dentro** de `media/`: no se cuenta dos veces en el total); carpetas inexistentes valen 0 sin error.
13. **Umbrales con enteros** (`usado × 100 ≥ cuota × 70`, con el `usado` que fije P12): justo bajo el 70 % es normal; **exactamente 70 %** es amarillo; justo bajo el 85 % es amarillo; **exactamente 85 %** es rojo. El 100 % y más no revienta.
14. **Solo lectura:** la carpeta queda igual (nombres, tamaños y fechas), cero escrituras en la base, ningún `registrar_evento`, y `makemigrations --check --dry-run` sin cambios.
15. **Tope de tiempo:** con el reloj reemplazado, el recorrido se corta, el resultado dice `completa=False` y la orden lo avisa; sin tope, no corta. **Fase 2:** con el valor decidido (2,0 s) y un reloj que avanza medio segundo por lectura, corta tras dos archivos; con un reloj quieto, no corta; y **un recorrido cortado (o una carpeta ilegible) queda sin nivel**.
15 bis. **Fase 2, con las cifras de producción del 2026-12-05:** los mismos bytes (`backups/` 8.170.235, `media/` 2.741.807, `referencias` 728.847) más la base fija dan 216.084.480 bytes = **40,2 %, nivel «normal»**; el panel cuenta en MiB (211.020 KiB = 206,1); las constantes valen lo decidido; la orden muestra la base fija y el nivel, y su texto de unidades ya no dice «no se sabe».
16. No sigue enlaces simbólicos; un archivo que desaparece a mitad del recorrido se ignora.
17. `call_command('medir_disco')`: imprime totales con unidades, porcentaje con coma decimal, nivel y la vista previa de la rotación (P9); **no imprime nombres de imágenes ni rutas**; sin `print`.
18. `media/referencias/` no se modifica (prueba de que la orden no borra nada, junto con la 14).
19. Consultas: la medición no consulta la base (salvo P8, una lectura); número de consultas de `dashboard` sin cambio (esta iteración no lo toca).

## Pasos

1. **[Agente]** Escribir las pruebas de rotación 1 a 11 (fallan: 2 y 10 al menos).
2. **[Agente]** Implementar la clasificación pura y la rotación; mover el análisis del nombre; actualizar comentarios y docstrings (alcance, punto 4); ajustar las pruebas del punto 11.
3. **[Agente]** Escribir las pruebas de medición 12 a 19 (fallan).
4. **[Agente]** Implementar la función de medición, los umbrales y la orden `medir_disco`. El tope de tiempo queda como constante sin valor (P7).
5. **[Agente]** Verificación local: `python manage.py test pedidos`, `check`, `makemigrations --check --dry-run` (sin cambios), búsqueda de los textos viejos de la rotación. **No hay pantallas tocadas** (ninguna plantilla ni estático); la pantalla «Respaldar BD» solo lista más archivos y no se modifica.
6. **[Desarrollador]** Correr `medir_disco` en la réplica (≥ 10 corridas) y anotar los tiempos; con eso fija el tope (P7). El agente completa la prueba 15 con ese valor y deja la evidencia. **La orden solo lee tamaños; el agente no abre `backups/` ni sus archivos** (`AGENTS.md`, sección 6). **Hecho el 2026-12-05** (11 corridas en la réplica y cifras de producción; ver «Fase 2»).
7. **[Agente]** Documentación operativa, evidencia del despliegue con comandos exactos, bitácora y registro.
8. **[Agente]** Dejar la iteración en `En revisión` con el resumen, el respaldo previo y el mensaje de commit.

## Fase 2: mediciones y constantes (2026-12-05)

Salidas de consola pegadas por el desarrollador **[consola]**; lo que deduzco lo marco **[inferido]**. El agente no ejecutó nada en producción ni abrió `backups/`.

| Dato | Valor | Origen |
| :--- | ----: | :----- |
| `medir_disco` en la réplica, 11 corridas | 0,155 s la primera (en frío); 0,012 a 0,014 s las otras diez | [consola] La réplica no trae `media/` |
| Producción con `v6.2` (`find`/`du`, 20:24 UTC): `backups/` | 8.170.235 B | [consola] 6 archivos: 5 respaldos y un `.gitkeep` de 0 B |
| Ídem `media/` | 2.741.807 B | [consola] 10 archivos; incluye `media/referencias/` (728.847 B en 2) |
| **Total medido** | **10.912.042 B** | suma de las dos filas anteriores |
| `du -sk ~` | 211.020 KiB = 216.084.480 B | [consola] bloques de disco |
| Panel de PythonAnywhere, a la misma hora | 206,1 «MB» de 512,0 (40 %) | [consola] |
| Panel en MiB | 216.084.480 / 1.048.576 = 206,07 | [inferido] el panel rotula «MB» pero cuenta en MiB: en MB serían 216,1 |
| **Base fija** | **205.172.438 B** (195,7 MiB) | 216.084.480 − 10.912.042 |
| Base MySQL | 2,48 MB | [consola] **no entra en la cuota (V1)**: el panel coincide con `du` del directorio personal más `/tmp` (8 KiB), sin sumarla |
| `/var/log` | 800 KiB | [consola] fuera del directorio personal: **V2** resuelta, no cuentan |
| `du` frente a bytes aparentes | 211.020 KiB frente a 185.940 KiB aparentes del directorio personal | [consola] |
| `~/.cache` | 32 MiB | [consola] parte de la base fija |

**Constantes fijadas** (`pedidos/disco.py`):

- **`TOPE_MEDICION_SEGUNDOS = 2,0`** (P7), dicho por el desarrollador. Es más de diez veces la corrida en frío de la réplica. **Limitación:** el tiempo de `medir_disco` en producción **no se cronometró** (solo `find` y `du`) y la réplica no recorre `media/`; el día 0 debe cronometrar la orden allí. Si el tope se quedara corto en producción, la orden lo dice («INCOMPLETA») y no declara nivel.
- **`BASE_FIJA_BYTES = 205.172.438`** (P12 = B). Con ella, la producción del 2026-12-05 da 216.084.480 B = **40,2 %: «normal»** (el panel dice 40 %).

**Reglas que quedan:**

1. **Recalibrar en cada despliegue.** Si el uso del panel y *(base fija + medido)* difieren en más de 2 MiB, se calcula una base nueva (panel en bytes − total medido) y se cambia la constante. Un despliegue cambia el código y las dependencias, que son parte de la base fija.
2. **Bytes aparentes frente a bloques.** El panel y `du` cuentan bloques; la orden suma bytes aparentes, así que **subestima unos 2 KiB por cada archivo chico de `media/`** [inferido: bloques de 4 KiB]. La base fija absorbe la diferencia de hoy. **No se cambia el código ahora** (decisión del desarrollador); si `media/` crece mucho, la recalibración lo compensa.
3. **El nivel es solo referencial fuera de producción:** la base fija es la de producción, así que en la réplica el porcentaje no describe ningún disco real.
4. **Un recorrido incompleto no declara nivel** (cambio de la fase 2; antes calculaba el nivel con un piso cortado, que podía decir «normal» sin serlo).

## Despliegue y día 0 (RDA-021; lo hace el desarrollador)

| Paso | Qué |
| :--- | :-- |
| 1 | **Respaldo previo, con cuidado de transición.** Se genera con `v6.2`, que aún rota «5 más recientes»: empuja fuera el más antiguo de los 5 actuales. **Antes de generarlo, descarga y verifica ese más antiguo** si lo quieres conservar (R1). Después, descarga y verifica el nuevo (`respaldo.md`, secciones 2 y 3) |
| 2 | Etiqueta anotada (propuesta `v6.3-gestion-disco`) y despliegue (`despliegue.md`, sección 3); `migrate --plan` sin operaciones. Sin `collectstatic` [inferido: no se tocan estáticos] |
| 3 | **Medición:** en la consola, `python manage.py medir_disco`, dos veces; anotar la salida (totales, porcentaje, nivel, tiempo) y la vista previa de la rotación |
| 4 | **Rotación observada** (ver abajo): `ls -l backups/` antes, un respaldo con `python manage.py mantencion_diaria --forzar-respaldo`, `ls -l backups/` después |
| 5 | Verificar el respaldo nuevo con `scripts/verificar_respaldo.py` (protocolo) |
| 6 | **Primera rotación automática de un día 1 o 15** (el siguiente es el 2026-12-15 [inferido por calendario]): queda como evento por registrar, **sin plazo y sin bloquear el cierre** (como en la 06-02) |
| — | El agente prepara los comandos en la evidencia; **no ejecuta nada en producción** |

### Verificación del día 0 sin depender de los logs de PythonAnywhere

Los logs de PythonAnywhere no son una prueba fiable (RDA-026, actualización del 2026-12-05). Todo se comprueba con **la consola, los archivos y la base**:

1. **Rotación.** La vista previa de `medir_disco` **antes** del respaldo forzado debe decir qué borraría; después del respaldo forzado, `ls -l backups/` debe **coincidir con esa vista previa**. Lo esperado: el respaldo previo (generado con `v6.2`) ya dejó 5 archivos, y el forzado suma un sexto; el más antiguo es el primero ≥ cada corte de la ventana, así que lo protege el cajón 2 y **no se borra ninguno** (quedan 6) [inferido: por la regla y con los nombres de la evidencia; se recalcula con los nombres reales antes de ejecutar].
2. **Qué hizo la mantención.** El respaldo forzado deja el evento `respaldo_generado` sin usuario («Origen: mantencion_diaria»): se ve en la tabla de eventos (base), no en los logs.
3. **Sin escrituras de más.** El conteo de `HistorialBD` no cambia por la medición (la orden no escribe) y es una fila por día de Chile.
4. **El disco.** La salida de `medir_disco` en producción, **con su tiempo** (el primer dato real de producción para el tope de 2,0 s) y la **recalibración de la base fija**: anota el uso del panel (con fecha y hora) y compáralo con *base fija + total medido*; si difieren en más de 2 MiB, hay base nueva (regla 1 de «Fase 2»).
   - **V1 y V2: resueltas el 2026-12-05** (ver «Fase 2»): la base MySQL y los registros de `/var/log` no cuentan contra la cuota. ~~Anotar (a) el panel, (b) `du -sk ~`, (c) el total medido y (d) el tamaño de la base, y comparar; `du -ch` de `/var/log/`.~~ El día 0 solo las confirma si el panel y `du` vuelven a coincidir sin la base.
5. **Sin IP ni datos de clientes** en lo que se pegue: solo tamaños, conteos y nombres de respaldo (que son fechas).

### Resultado del día 0 (2026-12-05)

Detalle y origen de cada dato en la [evidencia-06-03](evidencia-06-mantencion-respaldos/evidencia-06-03.md), puntos A a F [consola del desarrollador].

- **Despliegue:** `v6.3-gestion-disco` sobre `25bfdee`; el servidor pasó de `652f096`; sin cambios de `requirements.txt` ni de estáticos; `migrate --plan` sin operaciones; `check --deploy` solo W005 y W021; reinicio efectivo 18:57:14. 751 pruebas `OK` en el PC. Pantallas OK; el tooltip dice «rotación de respaldos».
- **R1 materializado y cubierto:** el respaldo previo (`respaldo_05-12-2026_18-55-11.sql`, `VÁLIDO`) se generó con `v6.2` y empujó fuera el más antiguo de los 5 [inferido: `03-12_12-24-22`], que el desarrollador había resguardado y verificado.
- **Medición:** 11 corridas de 0,047 a 0,363 s, todas completas; el tope de 2,0 s queda validado. Nivel normal: 40,2 % y 40,6 %. Panel y estimado difieren en 1,4 y 1,5 MiB (menos de 2): no se recalibra, pero la base fija efectiva subió 1,4 MiB en horas.
- **Rotación 1** (`--forzar-respaldo`, 19:08:33): 6 respaldos, ninguno borrado; el `03-12_20-44-38` lo protege el cajón 2. **Rotación 2** (botón, 19:09:23): borró el `04-12_12-21-17` y conservó el del cajón 2; con `v6.2` habría borrado el `03-12`.
- **Mantención forzada:** 5,14 s (volcado 4,88 s), con `WARNING` por pasar el umbral de 5 s; tope de 15 s holgado. CPU del día: 13,19 s de 100. **Nueva duda:** el 2026-12-04 la misma orden tardó 2,86 s; no se sabe por qué subió.
- **Sin retroceso.**

## Plan de retroceso

- **La rotación borra de más o falla:** caso 1 de `docs/operacion/retroceso.md` (volver a `v6.2-mantencion-diaria`). No hay migración.
- **Cuidado al retroceder (R2):** la rotación vieja conserva solo 5 por fecha de modificación y, en su primer respaldo, **borrará los archivos del cajón 2**. Antes de retroceder, descarga y verifica los que quieras conservar.
- **Un borrado de más no se revierte con el retroceso del código** (como R3 de la 06-02): lo que borró la rotación nueva solo vuelve desde la copia local descargada.
- Regla de retroceso: cualquier respaldo que desaparezca y no esté en la vista previa, o un 5xx en las pantallas de la base.

## Criterios de aceptación

- [x] Las pruebas 1 a 19 en verde; las de rotación (2 y 10 al menos) fallaron antes de la corrección (regla 15); suite completa en verde, con el número antes y después en la bitácora. **Evidencia:** 689 → 743 (fase 1) → **751 `OK`** (fase 2; 1 omitida: enlaces simbólicos en Windows), y **751 `OK` otra vez en el PC el día 0** [consola]. Reservas de la fase 1 en [bitacora-06-03-fase-1](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-03-fase-1.md): la prueba 10 comprueba el cableado, no el comportamiento; tres pruebas de carpeta ya pasaban con el código viejo.
- [x] La secuencia del 01 al 04-12 conserva el primer respaldo del 01-12 (prueba 2). **Y en producción el día 0:** con el mismo patrón, el `03-12_20-44-38` quedó protegido por el cajón 2 (corte del 01-12) y la segunda rotación borró otro, no ese.
- [x] Los bordes de la tabla están probados: cambio de mes y de año, día 31, cortes 1 y 15, corte sin respaldo, borde de los 90 días, nombres que no son de respaldo, `tmp` y un directorio con nombre de respaldo, respaldo vacío (fase 1).
- [x] `emergencia_` sigue fuera de la rotación y se conserva solo el último (pruebas de la 04-04 en verde). **No se ejercitó en producción el día 0.**
- [x] `hay_respaldo_desde` sigue verdadero tras rotar; **su comentario, las docstrings y `respaldo.md` ya no dicen que la rotación conserva «solo los 5 más recientes»** (búsqueda de texto en `pedidos/` y `docs/operacion/`, resultado en la bitácora de la fase 1).
- [x] **P12 decidido** (B) y la «base fija» fijada (205.172.438 B, 2026-12-05) con las cifras de producción; se recalibra en cada despliegue.
- [x] La medición: totales de `backups/`, `media/` y `media/referencias/`, porcentaje y nivel con los umbrales 70 % y 85 % probados en sus bordes exactos (pruebas 12 y 13). **En producción:** 11 corridas, nivel normal, 40,2 % y 40,6 %.
- [x] La medición es de solo lectura (probado) y no deja evento ni migración; `makemigrations --check --dry-run` sin cambios. **Día 0:** `HistorialBD` 146 filas antes y después [consola].
- [x] `media/referencias/` solo se mide: ningún código lo borra, comprime ni limita (búsqueda en el código y prueba 18).
- [x] El tope de tiempo de la medición (2,0 s) lo fijó el desarrollador con las corridas de la réplica, y está probado (prueba 15). **Salvedad:** no consta el tiempo de la orden en producción; se cronometra el día 0.
- [x] `check` sin errores; `sqlmigrate` no aplica (sin migración). **Día 0:** `migrate --plan` sin operaciones; `check --deploy` solo W005 y W021.
- [x] Día 0 registrado en la evidencia: salida de `medir_disco` en producción, rotación observada y V1 y V2 informados. **Con salvedades:** de las rotaciones se informó el resultado (6 respaldos, ninguno borrado; el segundo borró uno y conservó el del cajón 2), **no** las listas de `ls -l backups/` ni si coincidieron palabra por palabra con la vista previa; V1 confirmada por segunda vez; V2 se resolvió en la fase 2.
- [x] Documentación: `respaldo.md` (secciones 1, 2 y 5), `mantencion-diaria.md` (secciones 1 y 8) y `despliegue.md` (sección 5, fila de `v6.3-gestion-disco`). **No se actualizó `pruebas.md`:** no encontré en ese archivo un total de pruebas vigente que corregir (solo explica `expected failures`; hay dos líneas largas que no leí enteras). Queda como revisión menor.
- [x] Bitácora de la iteración, evidencia, historial y estado en el registro.
- **No bloquea el cierre:** la primera rotación automática de un día 1 o 15. ~~V1 y V2 si el desarrollador no alcanza a medirlos~~ (resueltas el 2026-12-05).

## Riesgos

| # | Riesgo | Mitigación |
| :- | :----- | :--------- |
| R1 | **Transición:** el respaldo previo al despliegue lo genera `v6.2` y empuja fuera el más antiguo de los 5 | Descargar y verificar ese archivo antes (despliegue, paso 1) |
| R2 | **Retroceso:** la rotación vieja borrará los archivos del cajón 2 | Descargar antes de retroceder; documentado arriba y en `respaldo.md` |
| R3 | **El cambio sustituye código que borra archivos:** un error aquí pierde respaldos | Función pura con pruebas de bordes; «ante la duda no borrar»; vista previa en producción antes de la primera rotación real |
| R4 | **El primer respaldo ≥ corte puede ser malo** (truncado o armado a mano) y quedar protegido mientras se borra uno sano | P3 (los vacíos no protegen) y el protocolo de verificar cada respaldo; la rotación no valida contenido |
| R5 | **El disco crece**: el volcado sube (+13,7 % en 6 semanas) y `media/` no tiene tope total | D2: umbrales y la orden; `medir_disco` cada tanto |
| R6 | **La medición es un piso, y muy lejano del total:** omite el código, el entorno, la caché y lo que PythonAnywhere cuente además (la base, los registros). Con los datos del 2026-10-20 mide ≈ 1,8 % y la cuenta usaba 35 %: **sin P12 los umbrales no avisarían a tiempo**. Un «normal» no garantiza que haya espacio | **Decidir P12 antes de ejecutar**; decirlo en la salida de la orden y en la documentación; V1 y V2 |
| R7 | **Recorrer `media/` en una petición** (cuando la 06-04 la use en una pantalla) podría ser lento con un solo worker | El tope de tiempo; la 06-04 debe medir y decidir (aviso 4) |
| R8 | Una consola y una visita al panel rotan a la vez: un archivo ya no está al borrarlo | Se trata como ya borrado (el borrado es idempotente); no es un error del usuario |
| R9 | ~~Los umbrales de 70 % y 85 % están sobre una cuota cuyo conteo exacto no consta~~ **Reducido (2026-12-05):** V1 y V2 resueltas y el panel cuenta en MiB; sigue siendo una estimación por la base fija y por bytes aparentes frente a bloques | Recalibrar la base fija en cada despliegue (diferencia mayor a 2 MiB) |
| R10 | **La base fija envejece:** código, dependencias y caché cambian; `media/` crece y la orden subestima unos 2 KiB por archivo chico | Regla 1 de «Fase 2»; el panel de PythonAnywhere sigue siendo la referencia |
| R11 | **El tope de 2,0 s no se cronometró en producción** (solo la réplica, sin `media/`) | El día 0 cronometra la orden; un corte se ve como «INCOMPLETA» y sin nivel, no como un «normal» falso |

## Por qué va en este orden

La 06-04 lee lo que esta iteración deja (la medición y la antigüedad del último respaldo), y la rotación nueva solo es segura si la marca del corte de la 06-02 ya existe y está probada: D1 reutiliza esa lógica [inferido].

## Qué se aprende

- **Una función que decide y otra que actúa.** La rotación se prueba bien si «qué borrar» es una función pura (nombres y fecha entran, listas salen) y el borrado es un paso aparte. *Ejemplo, no es código del proyecto:*

  ```python
  def decidir(nombres, hoy):
      conservar = set(mas_recientes(nombres, 5)) | protegidos_por_cortes(nombres, hoy)
      return [n for n in nombres if n not in conservar]
  ```

- **Lo que no reconoces, no lo borras.** Un nombre que no calza con el patrón se ignora. Es más seguro dejar un archivo de más que borrar uno que no es tuyo.
- **Compara con enteros.** Para «70 % o más» escribe `usado * 100 >= cuota * 70`, no `usado / cuota >= 0.7`: con decimales, el borde exacto puede caer al lado equivocado, y el borde es justo lo que importa.
- **Una medición incompleta es un piso, y un piso lejano no sirve para umbrales.** Si omite algo (la base, los registros) o se cortó por tiempo, un «rojo» es seguro y un «verde» no lo es. Pero si lo omitido es el 98 % del total, el «rojo» llega después de quedarse sin espacio. Antes de fijar un umbral, compara lo que mides con lo que realmente se llena (P12).
- **Los bordes de fechas se prueban uno por uno:** cambio de mes, de año, día 31, extremos incluidos de una ventana. Un `>=` que debía ser `>` pasa todas las pruebas «del medio».

## Contradicciones y avisos

Detalle, con los textos propuestos, en [bitacora-06-03-redaccion](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-03-redaccion.md).

1. **«Reducir» frente a «retener más» frente a D1.** El plan (0.2 y 6.3) y AUD-01-014 piden reducir la retención a «dos o tres»; la definición de la épica pide retener más; D1 conserva hasta ~12 por una razón de antigüedad. Se sigue D1.
2. **«Registro de evento al cruzar el umbral» (plan 6.3)** frente a **RDA-008** (inventario cerrado) y a D2 (sin evento). Se sigue D2.
3. **«Umbral vigilado por la orden de mantención»** (criterio de término de la épica y dependencia que escribió la 06-02) frente a **D5**: la medición no corre en la mantención. Se propone reformular el criterio; **pide confirmación**.
4. **Regla 8.10 (nada lento en la petición):** la rotación corre dentro del paso de respaldo, que ya está bajo la excepción de la RDA-026 (no hay excepción nueva). La **medición no corre en ninguna petición** en esta iteración; la 06-04 tendrá que decidirlo para su pantalla.
5. **`AGENTS.md` y el plan dicen que la cuota se comparte con MySQL;** la redacción no lo daba por verificado (V1). **Resuelto el 2026-12-05 [consola]: la base MySQL no entra en la cuota** (el panel coincide con `du` del directorio personal más `/tmp`). Texto propuesto para `AGENTS.md`, sección 4, en [bitacora-06-03-fase-2](../../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-03-fase-2.md); lo aplica el desarrollador.
6. **«Registros» (D2)** no se pueden medir desde la aplicación (P10).
7. **Fecha del encargo:** los archivos son del 01-12; se borraron el 04-12.
8. **RDA:** propongo una RDA-027; no la creé.
9. **Los umbrales sobre un piso muy lejano del total (P12):** es el aviso más importante de esta redacción. Con las cifras del 2026-10-20 los umbrales de D2, aplicados solo a lo medido, no se encenderían antes de quedarse sin espacio. **Pide decisión del desarrollador antes de ejecutar.**
