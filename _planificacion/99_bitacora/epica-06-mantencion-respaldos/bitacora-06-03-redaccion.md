# Bitácora · 06-03 Redacción (2026-12-05)

- **Fecha:** 2026-12-05 (hora de Chile)
- **Agente:** Claude Code (Sonnet 5.5)
- **Estado final:** iteración 06-03 redactada, `Pendiente`. Sin ejecutar.
- **Alcance:** solo documentos. Sin código, pruebas, migraciones, comandos de base de datos, commit ni etiqueta. Nada en producción. No se creó ninguna RDA. No se editaron documentos protegidos (`AGENTS.md`, `DESIGN.md`, `README.md`, `_planificacion/README.md`) ni `plan-de-trabajo.md`: sus textos se **proponen** abajo.
- **Precondición:** la 06-02 está `Terminada` (2026-12-05).
- **Origen de los datos:** [código], [documento], [consola], [dicho] e [inferido], como en la [iteración](../../10_epicas/epica-06-mantencion-respaldos/iteracion-06-03-gestion-del-disco.md).
- **Decisiones D1 a D7:** las dijo el desarrollador en el chat el 2026-12-05 y se transcriben tal cual. Los 90 días y los ~11 archivos de D1 y los umbrales de D2 los propuso el agente y se aceptaron.

## Qué se hizo

| Archivo | Cambio |
| :------ | :----- |
| `10_epicas/epica-06-mantencion-respaldos/iteracion-06-03-gestion-del-disco.md` | Nuevo: iteración redactada, `Pendiente`, con D1 a D7, la regla de la rotación con sus bordes, 12 puntos de diseño con propuesta, 19 pruebas esperadas, despliegue y verificación del día 0 sin logs |
| `10_epicas/epica-06-mantencion-respaldos/definicion-epica-06.md` | Enlace a la 06-03 en el alcance 3 y en la tabla de iteraciones; los textos «reducir/retener más», «umbral con evento» y «umbral vigilado por la orden de mantención» quedan tachados con la decisión del 2026-12-05; D6 anotada |
| `00_producto/registro-pendientes.md` | Fila 06-03 («Pendiente (redactada)»); cabecera y última actualización; fila de la sección 3 con lo que decide el desarrollador; D6 en la propuesta de la restauración (sección 4); historial |
| `99_bitacora/epica-06-mantencion-respaldos/bitacora-06-03-redaccion.md` | Nueva (esta) |

**No se tocaron** `plan-de-trabajo.md`, `AGENTS.md`, `decisiones.md` (no se creó la RDA-027), `auditoria-tecnica.md`, `definicion-epica-14.md`, `docs/operacion/` ni la 06-04 y la 06-05.

## Qué se verificó (lectura del 2026-12-05)

- `limpiar_backups_antiguos`: toma todo `*.sql` salvo `emergencia_*`, ordena por fecha de modificación y deja 5; la llama `generar_respaldo_mysql` con cualquier prefijo (`pedidos/utils.py:137-245`) [código].
- `hay_respaldo_desde`, `corte_vigente`, `_fecha_del_respaldo` y su comentario sobre la rotación (`pedidos/mantencion.py:63-126`) [código].
- Los tres respaldos del 2026-12-01 y cómo se perdieron (`evidencia-05-01`, `evidencia-05-02`, `evidencia-14-06`, `evidencia-06-02`, secciones 1 y 4) [documento].
- No hay archivos de registro propios: `settings.py:340-345`, «Sin archivos de registro propios» [código].
- El tamaño de la base se calcula a diario con `obtener_peso_real_bd()` y queda en `HistorialBD.tamano_mb` (`utils.py:298-324`, `models.py:303-318`) [código].
- Tope de 5 MiB por imagen subida: `limite_acceso.py:36` [código].
- Cifras de disco del 2026-10-20 en `linea-base-produccion.md` (panel 180,8 MB; `du` 181 MB; base 2,20 MB referencial) [documento].
- Línea base de pruebas: 671 `OK` (`bitacora-06-02-fase-2`) [documento].

## Qué no pude ver ni verificar

- **`backups/` del servidor y de la réplica:** prohibido (`AGENTS.md`, sección 6). La secuencia del 01 al 04-12 sale de las evidencias, no de un listado.
- **Qué rutas cuenta PythonAnywhere contra la cuota** y cada cuánto actualiza la cifra del panel. Nada en el repositorio lo dice.
- **Dónde están los archivos de registro de la web app** ni cuánto pesan; si cuentan contra la cuota.
- **Cuánto pesa hoy `media/`** ni cuánto crece: la última cifra es del 2026-10-20 (11 archivos, unos 3 MB). La réplica no trae `media/`.
- **Cuánto tarda recorrer `backups/` y `media/`:** no hay medición; por eso el tope queda `PENDIENTE_DESARROLLADOR` (P7).
- **El estado de `plan-de-trabajo.md` fuera de las líneas 27, 105, 125 y 500 a 570** (solo leí esas partes).
- **Si los tres respaldos del 01-12 están descargados** en el equipo del desarrollador: lo infiero de que se verificaron con el script.
- **Las alternativas que el desarrollador descartó** en D1 a D7: no las conozco, por eso la iteración no lleva opciones tachadas.

## Contradicciones y avisos

1. **Los umbrales de D2 sobre un piso muy lejano del total (el aviso más importante; pide decisión).** D2 mide `backups/` y `media/`. El 2026-10-20 eso eran ≈ 9 MB (6,19 MB de volcados y unos 3 MB de `media/`), es decir ≈ 1,8 % de 512, mientras el panel marcaba 180,8 MB (35 %) y `du` 181 MB (proyecto 150, `.cache` 31) [documento: linea-base-produccion.md]. La parte que la orden no recorre, ≈ 172 MB, es casi fija. Si el disco se llena cuando lo medido llega a ≈ 340 MB, eso es ≈ 66 % de la cuota: **el amarillo (70 %) y el rojo (85 %) aplicados solo a lo medido no se encenderían antes de quedarse sin espacio** [cálculo mío, con cifras de hace seis semanas y MB y MiB mezclados en las fuentes]. D2 ya dice «es un piso», pero no que el piso sea tan bajo. **Propuesta (P12, recomendada B):** calcular el porcentaje sobre lo medido más una «base fija» que se fija el día 0 con la diferencia entre el panel y lo que mide la orden; la salida muestra ambas cifras. Alternativas: A (D2 al pie de la letra) y C (medir todo `BASE_DIR`). No cambié D2: lo dejé como punto de diseño para que decida el desarrollador.
2. **«Reducir» frente a «retener más» frente a D1.** `plan-de-trabajo.md` 0.2 («Con extracción local establecida, dos o tres bastan»), el 6.3 («Reducir la retención de volcados en servidor») y AUD-01-014 («retención de dos o tres en servidor») piden **menos**; la definición de la épica («conviene que retenga más copias y rote por antigüedad») pide **más**; D1 conserva hasta 12. Se sigue D1: es del desarrollador y es posterior. La decisión del 2026-10-20 (5 volcados, «provisoria, a confirmar con el peso medido») **no es una RDA**: consta en el registro (historial) y en `respaldo.md`, sección 5.
3. **«Registro de evento cuando se cruce un umbral» (plan 6.3) frente a RDA-008 y D2.** RDA-008 cierra el inventario de eventos («cambiarlo requiere estimar de nuevo el crecimiento»); D2 dice «sin evento nuevo». Se sigue D2: el plan debe corregirse (texto propuesto abajo). Consecuencia: **la medición no deja ningún rastro**; solo se ve cuando alguien corre la orden o, desde la 06-04, abre la pantalla.
4. **«Umbral vigilado por la orden de mantención» frente a D5.** El criterio de término de la épica y la 06-02 («la rotación y el umbral de disco corren dentro de esta orden») suponen que la mantención diaria vigila el disco. D5 entrega una función y una orden aparte, y D2 no deja dónde registrar el resultado: un cuarto paso de la mantención no tendría efecto. **Propuesta:** reformular el criterio a «el uso del disco tiene umbrales (70 % y 85 %) calculados por una función de solo lectura, consultable con `medir_disco` y mostrada por la 06-04». En la definición lo taché y lo reformulé, **a confirmar**. La rotación sí corre dentro de la mantención (en el paso de respaldo).
5. **Regla 8.10 y regla 5.** La rotación borra archivos dentro de la primera visita del día, pero ya lo hacía y la RDA-026 la menciona entre sus consecuencias: **no hay excepción nueva** y no hace falta tocar `AGENTS.md`. La **medición** no corre en ninguna petición en la 06-03. Cuando la 06-04 la use en una pantalla, será una lectura dentro de una petición con un solo worker y fuera de la excepción de la RDA-026: la 06-04 debe medirla (el tope de P7 existe por eso) y justificarla.
6. **«Registros» (D2).** La aplicación no tiene archivos de registro propios (todo va a `stderr`). Los de PythonAnywhere están fuera del proyecto y no sé si cuentan. **Medí solo `backups/` y `media/`** y dejé «registros: no medido (V2)» (P10). Es una desviación de D2 que el desarrollador puede revertir si indica una ruta.
7. **«Sin logs» (D2).** Lo interpreto como «la medición no escribe líneas de registro en el camino normal» (P6). Un fallo inesperado sí deja `logger.exception`: la regla 8.4 lo exige.
8. **La base MySQL y la cuota (V1).** `AGENTS.md` (sección 4: «512 MiB de disco compartidos entre archivos y MySQL») y el plan (línea 27) lo afirman; el encargo pide no afirmarlo. **No lo afirmé.** Hay un indicio del 2026-10-20 (panel 180,8 y `du` 181 con la base en 2,20), no una prueba. Cómo medirlo: la verificación V1 de la iteración (panel, `du`, `medir_disco` y `obtener_peso_real_bd()` en el mismo momento). **Texto propuesto para `AGENTS.md` solo después de V1:** «512 MiB de disco; `PENDIENTE_DESARROLLADOR`: si el almacenamiento de MySQL cuenta dentro de la cuota (iteración 06-03, V1)». Mientras tanto, el documento sigue como está.
9. **AUD-02-019 no se cierra del todo.** El hallazgo pide que «las restauraciones y los clics repetidos no desplacen copias sanas» y «no depender de copias en el mismo disco». D1 + D3 resuelven la restauración (el de emergencia queda aparte) y protegen el primer respaldo de cada corte, pero **los clics repetidos siguen empujando el cajón 1** (por diseño); y la copia fuera del servidor es de la Épica 14. Propongo cerrarlo «Resuelto en 06-03» **con esa salvedad escrita**; lo decide el desarrollador al cerrar la iteración. **AUD-01-014** sigue abierto: su acción («retención de dos o tres en servidor») queda contradicha por D1.
10. **«Rotación por antigüedad y no por cantidad, que nunca borre un respaldo del día 1 o del 15 reciente»** (definición, alcance 3) frente a D1: el cajón 1 sigue siendo por cantidad, y lo que se protege es **el primer respaldo con fecha igual o posterior al corte**, no «todo respaldo fechado el 1 o el 15». Un respaldo manual del día 1 posterior al primero puede borrarse. Es lo que D1 dice; lo anoto para que nadie lea más de lo decidido.
11. **P2 cambia `respaldo.md`.** La opción B, paso 3 («un volcado hecho a mano dentro de `backups/` también cuenta en la rotación») deja de ser cierta con nombres que no sean `respaldo_dd-mm-aaaa_HH-MM-SS.sql`: ni cuentan ni se borran. Se corrige en la ejecución (alcance, punto 4).
12. **Fecha del encargo.** «Tres respaldos borrados el 2026-12-01»: los archivos son del 2026-12-01 y se borraron el 2026-12-04 (los tres, por tres rotaciones). Lo escribí así en la iteración.
13. **Restauración dentro de la petición (D6).** El registro (sección 4) la dejaba para «la 06-03 o la Épica 14». Decidido: Épica 14. La RDA-026 (punto 3) ya dice que la excepción «no cubre» la restauración.
14. **Retención de registros (plan 6.3, primera viñeta).** Cubierta: purga de `RegistroEvento` en la 06-02 y D7 para `HistorialBD`. Sin tablas nuevas, la regla 8.11 no se activa. No hay cifra del tamaño por fila de `HistorialBD`.
15. **El crecimiento mensual del disco (06-04).** La definición lo pide en la pantalla; solo la base tiene historial (`HistorialBD.tamano_mb`). `backups/` y `media/` no, y D2 prohíbe una tabla o un evento. La 06-04 tendrá que decidirlo.
16. **`medir_volcado.py`** (`scripts/diagnostico/`) usa una carpeta temporal y «la rotación no toca los respaldos»; al ejecutar hay que comprobar que no dependa de la rotación vieja [por verificar, no lo leí].

## Propuestas de texto (los documentos no se editaron; los edita el desarrollador)

### `plan-de-trabajo.md`

**1. Sección 0.2, viñeta «Reducir la retención en servidor».**

- Texto actual: `**Reducir la retención en servidor.** Cinco volcados completos en un disco de 512 MiB compartido con la base de datos es una temeridad. Con extracción local establecida, dos o tres bastan.`
- Texto propuesto: «~~**Reducir la retención en servidor.** …~~ **(2026-12-05, decisión del desarrollador, 06-03)** La retención en servidor no se reduce: rota en dos cajones (los 5 más recientes y, por cada corte de los días 1 y 15 de los últimos 90 días, el primer respaldo con fecha igual o posterior). Ocupa unos 11 o 12 volcados, cerca del 3,5 % de 512 MiB, y se vigila con la medición de la 06-03.»
- Por qué: la 06-03 y el plan se contradicen. Si no se cambia: un agente que lea 0.2 propondrá bajar a «dos o tres» y deshacer D1.

**2. Sección 6.3.**

- Viñeta «Definir y aplicar la política de retención de las tablas de registro…» → «**Política de retención de las tablas de registro:** ya cubierta. `RegistroEvento` se purga a los 365 días (06-02) y `HistorialBD` no se purga, porque el gráfico anual usa todo el historial (D7 de la 06-03).»
- Viñeta «Reducir la retención de volcados en servidor conforme a lo establecido en 0.2» → «**Rotar los volcados en servidor por antigüedad y no solo por cantidad** (dos cajones, D1 de la 06-03; AUD-02-019).»
- Viñeta «Añadir vigilancia del espacio disponible al guion de mantención, con registro de evento cuando se cruce un umbral…» → «**Medir el uso del disco con una función de solo lectura y una orden (`medir_disco`)**, con umbrales de 70 % (amarillo) y 85 % (rojo) de 512 MiB, sin evento nuevo (RDA-008) y sin que corra en la mantención diaria (D2 y D5 de la 06-03). La pantalla es de la 06-04. **Sobre qué base se calculan los porcentajes: P12, pendiente.**»
- Viñeta «Revisar el crecimiento del directorio de imágenes de referencia…» → «**Medir el crecimiento de `media/referencias/`** sin borrar, comprimir ni limitar nada (D4 de la 06-03); el tope de 5 MiB por imagen ya existe.»
- Por qué: el texto actual pide un evento que RDA-008 y D2 descartan y una retención «reducida» que D1 contradice. Si no se cambia: quien implemente desde el plan crea un tipo de evento nuevo.

**3. Criterio de salida de la Fase 6** (línea 568).

- Texto actual: `… y el consumo de disco está bajo vigilancia.`
- Texto propuesto: «… y el consumo de disco tiene umbrales fijados y se mide con una orden de solo lectura y, desde la 06-04, en la pantalla de la base.»
- Por qué: «bajo vigilancia» sugiere un proceso que avisa solo; lo decidido es una medición que se consulta.

### `AGENTS.md` (documento protegido: propuesta según la sección 2)

**No propongo cambios ahora.** La rotación ya estaba cubierta por la RDA-026 y la medición no corre en una petición. **Solo después de V1** (sección 4, «Hosting»), el texto de la nota 8 de arriba. Si el desarrollador quiere listar la orden nueva en la sección 5, sería `python manage.py medir_disco` con la descripción «Mide `backups/` y `media/` (solo lectura) y muestra el nivel del disco» (hoy la sección 5 tampoco lista `mantencion_diaria`).

### `auditoria-tecnica.md` y `definicion-epica-14.md`

- **AUD-01-014, acción recomendada.** Actual: `Extracción y verificación local; retención de dos o tres en servidor. Iteraciones 00-02 y 06-03.` Propuesto: `Extracción y verificación local; rotación en dos cajones en servidor (06-03, D1); la copia fuera del servidor es de la Épica 14.`
- **Épica 14, tabla «Propuestas de destino».** Fila nueva: `Restauración | Restaurar fuera de la petición (hoy corre en el ciclo de la petición con un solo worker; regla 8.10); evaluar restaurar desde consola y dejar la pantalla para volcados pequeños | Decisión D6 de la 06-03 (2026-12-05) | PENDIENTE_DESARROLLADOR`.

## RDA propuesta (no creada)

**Conviene una RDA-027** (siguiente número libre: la RDA-026 es la última del índice) porque D1 revierte lo que dice el plan 0.2 y la decisión provisoria del 2026-10-20, y fija una política que los agentes deben respetar. No bloquea la ejecución. Borrador, con la plantilla de la sección 6.4:

> ## RDA-027 · Respaldos en servidor: rotación en dos cajones y medición del disco de solo lectura
>
> - **Fecha:** 2026-12-05
> - **Estado:** Propuesta
>
> **Contexto:** la rotación por cantidad (5, por fecha de modificación) borró en dos días los tres respaldos del 2026-12-01, incluido el primero del corte; el plan pedía reducir la retención y la cuota es de 512 MiB.
> **Decisión:** (1) rotan los respaldos `respaldo_dd-mm-aaaa_HH-MM-SS.sql` en dos cajones: los 5 más recientes y, por cada corte (día 1 y 15) de los últimos 90 días, el primer respaldo con fecha igual o posterior; el segundo se borra solo por antigüedad. (2) Lo que no calza con ese nombre no se cuenta ni se borra; `emergencia_` queda aparte y solo se conserva el último. (3) El uso del disco se mide con una función de solo lectura y la orden `medir_disco`, con umbrales de 70 % y 85 % de 512 MiB, sin evento nuevo ni migración. (4) `media/referencias/` solo se mide. (5) `HistorialBD` no se purga.
> **Alternativas consideradas:** reducir a dos o tres volcados (plan 0.2; descartada por D1); conservar los 5 (no protege un corte); un evento al cruzar el umbral (descartado: RDA-008 cierra el inventario).
> **Consecuencias:** hasta ~12 volcados, cerca del 3,5 % de la cuota, que crece con el volcado; el porcentaje es un piso (P12); un volcado hecho a mano con otro nombre no se rota.

## Pendiente

- `PENDIENTE_DESARROLLADOR`: **P12** (base del porcentaje), antes de ejecutar.
- `PENDIENTE_DESARROLLADOR`: confirmar P1 a P11 o corregirlos; en particular **P2** (los nombres no reconocidos no se rotan) y **P10** (los registros no se miden).
- `PENDIENTE_DESARROLLADOR`: el tope de tiempo de la medición (P7), tras medir.
- `PENDIENTE_DESARROLLADOR`: **V1** (¿cuenta la base?) y **V2** (registros), el día 0.
- `PENDIENTE_DESARROLLADOR`: si se crea la RDA-027 y quién edita los textos propuestos arriba.
- `PENDIENTE_DESARROLLADOR`: confirmar el aviso 4 (reformular el criterio de término de la épica).
- Nada de esto se ejecutó. La 06-04 y la 06-05 siguen sin redactar.

## Commit sugerido

`Épica 6 - Iteración 06-03: redacta la gestión del disco (rotación en dos cajones, medir_disco, umbrales 70/85 %), anota D6 para la Épica 14 y deja avisos y propuestas; solo documentos` (188 caracteres)
