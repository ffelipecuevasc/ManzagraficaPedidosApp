# Bitácora 15-07 · Estadísticas de la base de datos: etapa A (lógica y pruebas)

- **Fecha:** 2026-12-28
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** En curso (etapa A de dos). Sin commit, etiqueta ni despliegue. La suite queda con una falla esperada hasta compilar los estilos.

## Resumen

`pedidos/base_datos.py` calcula el veredicto de la tabla de la iteración y lo suma al contexto como `veredicto`. La plantilla no cambió: la pantalla y la tarjeta del panel se ven igual. La etapa B hará el diseño; un solo despliegue (`v15.7-estadisticas-bd`).

## Decisiones del desarrollador (2026-12-28)

- **D1:** rige la tabla del veredicto de la iteración, sin cambios.
- Dos etapas y un solo despliegue (`v15.7-estadisticas-bd`).
- Etapa B: revisión en navegador con superusuario temporal (`pruebas.md` 11.9), solo en la 15-07.

## Paso 0

`main` limpio; commit base `6afb083`. Sin contradicciones que cambien el alcance. Diferencias con «Qué hay hoy» (leído en `e20300c`):

- La plantilla está en `pedidos/templates/pedidos/base_de_datos/estadisticas_bd.html` (08-04).
- El encabezado sale del parcial común (15-02) y los íconos son SVG propios (08-06).
- La vista sigue en `pedidos/views/respaldos.py`; son 49 pruebas en `test_pantalla_bd.py` y una consulta propia.
- `test_componentes.py` fija el título y la bajada de esta pantalla; la iteración no lo mencionaba.

## Lista de textos y cifras de la pantalla actual

Se leyó de `estadisticas_bd.html` y de `base_datos.py`. El menú y el pie con los créditos salen de `base.html` y no cambian. **⚠** marca lo que no calza con la referencia: el destino es una propuesta por aprobar antes de la etapa B.

Destinos: **P1**, **P2** y **P3** son las tres preguntas (disco, respaldo y mantención); **Base** es «Cuánto ocupa la base de datos»; **Tablas**, «Qué hay guardado»; **D1** a **D4** son los bloques de «Detalles y explicaciones» (uso del disco, tamaño mes a mes, fechas, y lo que no se comprueba).

### Encabezado

| # | Texto o cifra | Cuándo | Destino |
| -: | :------------ | :----- | :------ |
| 1 | `<title>` «Estadísticas de la base de datos - Manza Gráfica» | Siempre | Igual |
| 2 | Título «Estadísticas de la base de datos» | Siempre | Encabezado |
| 3 | «Cuánto disco queda, cuál es el último respaldo, si la mantención diaria está corriendo y cuánto crece la base.» | Siempre | Encabezado. **⚠** La referencia trae otra bajada. Propuesta: conservar la actual (la exige `test_componentes.py`) |

### Disco

| # | Texto o cifra | Cuándo | Destino |
| -: | :------------ | :----- | :------ |
| 4 | Título «Uso del disco» (también nombre accesible de la sección) | Siempre | **⚠** La pregunta lo reemplaza. Propuesta: subtítulo del desglose en D1 |
| 5 | Insignia «Normal», «Atención» o «Crítico», con su ícono | Con nivel | P1. **⚠** La referencia no la muestra; se conserva (`test_a11`, `test_a13`) |
| 6 | Porcentaje («40,2 %») | Con base fija | P1, cifra grande (la referencia agrega «usado») |
| 7 | «{usado} de {cuota}» | Con base fija | P1, tal cual. **⚠** «de los 512,0 MiB disponibles», de la referencia, haría fallar `test_a11` |
| 8 | «Al menos » antes de la cifra anterior | Medición incompleta | P1 |
| 9 | «Sin estimación del porcentaje» | Sin base fija | P1, en el lugar de la cifra grande |
| 10 | «Medido: {total} ({porcentaje} de {cuota})» | Sin base fija | P1 |
| 11 | Título accesible de la barra: «Uso estimado del disco: {porcentaje} de {cuota}» | Con base fija | P1 |
| 12 | Título accesible de la barra: «Uso del disco: sin estimación (falta la base fija)» | Sin base fija | P1 |
| 13 | «Las marcas verticales son los umbrales: amarillo desde 70 % y rojo desde 85 %.» | Siempre | D1, completo. **⚠** La referencia quita la primera parte |
| 14 | «Medición incompleta: se cortó por el tope de tiempo o no se pudo leer una carpeta. Las cifras son un piso y no se declara nivel.» | Medición incompleta | P1 |
| 15 | «Sin base fija: no se calcula el nivel.» | Sin base fija | P1 |
| 16 | «Respaldos» y su cifra | Siempre | D1 |
| 17 | «Imágenes» y su cifra | Siempre | D1 |
| 18 | «De ellas, referencias» y su cifra | Siempre | D1 |
| 19 | «Total medido» y su cifra | Siempre | D1 |
| 20 | «Base fija (código, entorno y caché)» y su cifra | Con base fija | D1 |
| 21 | «Medido en {segundos} s.» | Siempre | D1 |
| 22 | «La base fija es la de producción: fuera de producción el porcentaje y el nivel no describen ningún disco real.» | Siempre | D1. **⚠** La referencia no la trae |
| 23 | «Estás en un entorno de desarrollo (DEBUG activo): este porcentaje no describe ningún disco real.» | Con `DEBUG` | Aviso propio arriba, antes del veredicto |

### Último respaldo

| # | Texto o cifra | Cuándo | Destino |
| -: | :------------ | :----- | :------ |
| 24 | Título «Último respaldo» | Siempre | **⚠** La pregunta lo reemplaza. Propuesta: subtítulo en D3 |
| 25 | Fecha y hora «dd-mm-aaaa HH:MM» | Con respaldos | P2. **⚠** La referencia la muestra sin hora; `test_a1` exige la hora |
| 26 | «Hoy», «Ayer» o «Hace N días» | Con respaldos | P2, cifra grande (la referencia le agrega la hora) |
| 27 | «Último respaldo reconocido, por la fecha de su nombre.» | Con respaldos | P2, bajo la fecha. **⚠** La referencia no la trae |
| 28 | «Sin respaldos reconocidos» | Sin respaldos | P2 |
| 29 | «Pasaron más de 16 días sin respaldo.» (aviso, `role="status"`) | Más de 16 días | P2 |
| 30 | «No hay ningún respaldo reconocido en el servidor.» (aviso, `role="status"`) | Sin respaldos | P2 |
| 31 | «Corte vigente: {fecha} · con respaldo» | Corte cubierto | D3 |
| 32 | «Corte vigente: {fecha} · sin respaldo (se pone al día en la próxima visita al panel)» | Corte sin cubrir | D3 |
| 33 | Enlace «Ver los respaldos del servidor» | Siempre | **⚠** La tarea 1 pide «Ver los respaldos» en el veredicto. Propuesta: ese enlace en el veredicto y el texto completo en D3 |

### Última mantención

| # | Texto o cifra | Cuándo | Destino |
| -: | :------------ | :----- | :------ |
| 34 | Título «Última mantención» | Siempre | **⚠** La pregunta lo reemplaza. Propuesta: subtítulo en D3 |
| 35 | Fecha y hora «dd-mm-aaaa HH:MM» | Con registros | P3 (`test_a5`) |
| 36 | «Hoy», «Ayer» o «Hace N días» | Con registros | P3, cifra grande (la referencia le agrega la hora) |
| 37 | «Días sin fila en los últimos 30 días (sin contar hoy): **N** de M.» | Con registros | D3. **⚠** La referencia lo resume en P3 con otra frase |
| 38 | «Un día sin fila significa que nadie abrió el panel ese día; no es un fallo.» | Con registros | D3 |
| 39 | «La fila se crea al empezar la mantención: prueba que empezó, no que la purga y el respaldo terminaron bien.» | Con registros | D3 |
| 40 | «Todavía no hay registros de mantención.» | Sin registros | P3 |

### Tamaño de la base

| # | Texto o cifra | Cuándo | Destino |
| -: | :------------ | :----- | :------ |
| 41 | Título «Tamaño de la base» | Siempre | **⚠** La tarjeta cambia de título. Propuesta: rótulo de la cifra grande |
| 42 | «{tamaño} MiB» | Con registros | Base, cifra grande |
| 43 | «Datos más índices, según la última mantención.» | Con registros | Base, bajo la cifra. **⚠** La referencia no la trae |
| 44 | «Crecimiento del mes» | Con registros | Base (`test_a8_bis`). **⚠** La referencia dice solo «este mes» |
| 45 | «{diferencia} MiB ({porcentaje} %)» | Con mes anterior | Base |
| 46 | «Frente al último registro del mes anterior.» | Con mes anterior | Base. **⚠** La referencia no la trae |
| 47 | «Sin datos para comparar» | Sin mes anterior o en 0 | Base |
| 48 | «Falta el mes anterior o su tamaño es 0.» | Sin mes anterior o en 0 | Base |
| 49 | «Todavía no hay registros.» | Sin registros | Base |

### Filas por tabla

| # | Texto o cifra | Cuándo | Destino |
| -: | :------------ | :----- | :------ |
| 50 | Título «Filas por tabla» | Siempre | **⚠** El título pasa a «Qué hay guardado». Propuesta: conservarlo como subtítulo |
| 51 | «Cifras del {fecha} (la última mantención): no se cuentan en vivo.» | Con registros | Tablas, en el lugar de «Registros al {fecha}» |
| 52 | Encabezados «Tabla», «Filas» y «Cambio en el mes» | Con registros | Tablas, tal cual. **⚠** La referencia dice «Registros» y «En el mes» |
| 53 | «Pedidos», «Clientes», «Cotizaciones» y «Productos», con su cantidad y su cambio | Con registros | Tablas |
| 54 | «Sin datos» (columna de cambio) | Sin mes anterior | Tablas |
| 55 | «Todavía no hay registros.» | Sin registros | Tablas |

### Gráfico mensual

| # | Texto o cifra | Cuándo | Destino |
| -: | :------------ | :----- | :------ |
| 56 | Título «Tamaño de la base por mes (MiB)» | Siempre | **⚠** D2 se llama distinto. Propuesta: subtítulo dentro de D2 |
| 57 | «El último registro de cada mes de Chile, hasta 12 meses. El mes en curso es parcial.» | Siempre | D2 |
| 58 | Título accesible del gráfico: «Tamaño de la base por mes, en MiB: de {mes} a {mes}; el último es {tamaño} MiB.» | Con registros | Base |
| 59 | Tres cifras de la escala del eje | Con registros | **⚠** La referencia no tiene eje. Propuesta: retirarlas, porque son escala y no datos, y cada barra mostrará su valor |
| 60 | Título de cada barra: «{mes año}: {tamaño} MiB», con « (parcial)» en el mes en curso | Con registros | Base |
| 61 | Rótulos «ene» a «dic» | Con registros | Base |
| 62 | Año en dos cifras, en la primera barra y en cada enero | Con registros | Base. **⚠** La referencia no lo muestra |
| 63 | Título accesible de la tabla: «Los mismos valores del gráfico, mes a mes» | Con registros | D2 |
| 64 | Encabezados «Mes», «Tamaño (MiB)» y «Cambio (MiB)» | Con registros | D2 |
| 65 | Filas: mes (con « (parcial)»), tamaño y cambio («—» en la primera) | Con registros | D2 |
| 66 | «Todavía no hay registros.» | Sin registros | Base |

### Pie

| # | Texto o cifra | Cuándo | Destino |
| -: | :------------ | :----- | :------ |
| 67 | Nombre accesible «Qué mide esta pantalla y qué no» | Siempre | Nombre accesible de «Detalles y explicaciones» |
| 68 | «El uso del disco es estimado: suma lo que miden los respaldos y las imágenes más una base fija (código, entorno y caché). La base de datos MySQL no cuenta contra la cuota.» | Siempre | D1 |
| 69 | «El nivel solo vale en producción. Las cifras de tamaño y de filas son las de la última mantención del día indicado.» | Siempre | Primera frase en D1 y segunda en D4 |
| 70 | «El último respaldo se toma de la fecha de su nombre. Esta pantalla no comprueba que el archivo sirva: eso lo hace el procedimiento de verificación de respaldos.» | Siempre | D4, las dos frases juntas. **⚠** La referencia las separa y cambia «el archivo» por «el archivo de respaldo» |

## Para la etapa B

- **Secciones:** el recuadro de las tres preguntas y la tarjeta de la base van como `div`, con las secciones `disco`, `respaldo`, `mantencion`, `tamano` y `grafico` adentro, sin anidar. Propuesta: «Detalles y explicaciones» es la sección `pie`, con los cuatro `<details>` adentro, así `test_a9_bis` no cambia.
- **Pruebas que cambian de identificador** si se aprueban los destinos: `test_a4` y `test_a4_bis`, `test_a6` a `test_a6_quater`, `test_a10` (la tabla), `test_a11` y `test_a11_quater`, y `test_a12` y `test_a12_bis`. `test_a10`, `test_a11` y `test_a12` pasan a buscar en dos lugares.
- **Marcas de la barra:** los rótulos «Atención 70 %» y «Crítico» solo pueden salir cuando hay nivel. Si salen siempre, fallan `test_a11_ter` y `test_a14`.
- **Faltan en el contexto** (los textos nuevos de la referencia): la hora para «Hoy, 10:12», el nombre completo del mes en curso y la frase de días sin visitas (con sus casos 0, 1 y menos de 30 días).
- **Textos nuevos de la referencia:** las tres preguntas, los títulos y las frases de apoyo de las tarjetas y de los bloques, los rótulos de la barra y «Para revisar con calma. Nada de esto requiere una acción tuya.».

## La función

`datos_del_veredicto(respaldo, uso_del_disco, mantencion)` devuelve `{'nivel', 'titulo', 'frase'}`, con `nivel` igual a `rojo`, `amarillo` o `normal`. Usa lo que ya calculan `datos_del_respaldo` (que aplica `DIAS_ALERTA_RESPALDO`), `datos_del_disco` y `datos_de_mantencion`, y `antiguedad()` para «hoy», «ayer» y «hace N días».

Dos consecuencias de la tabla, que no se cambia:

- La frase «la mantención diaria está corriendo» sale con cualquier registro de los últimos 400 días, aunque sea antiguo.
- Con la medición incompleta no hay nivel: se ve «Falta información» aunque lo medido ya pase el 85 %.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `pedidos/base_datos.py` | `datos_del_veredicto` y la clave `veredicto` del contexto |
| `pedidos/tests/test_veredicto_bd.py` | Nuevo: 13 pruebas |
| `_planificacion/` | Iteración, definición de la épica, registro y esta bitácora |

## Verificación

- **Pruebas primero:** las 13 nuevas fallaron antes de implementar (no existía `veredicto`).
- `test_veredicto_bd`, `test_pantalla_bd` y `test_panel_de_control`: 78 pruebas, todas en verde. Las 49 de la pantalla no cambiaron; `test_a15` (no escribe) y `test_a16` (3 consultas, 1 propia) pasan.
- `test_plantillas_y_estaticos`, `test_capas` y `test_sistema_de_diseno`: 114 pruebas, **1 falla**, `test_la_huella_coincide_con_las_fuentes`, porque cambió `base_datos.py` y falta compilar los estilos.
- La suite completa no se corrió.
- `python manage.py check`: sin problemas. `makemigrations --check --dry-run`: sin cambios.
- **Revisión de pantallas:** no corresponde en esta etapa, porque la plantilla no cambió.

## Migraciones

- Ninguna.

## Criterios de aceptación

- [ ] La lista de textos no tiene ninguno sin destino: todos tienen uno; faltan por aprobar los marcados con ⚠.
- [ ] Veredicto correcto en sus tres niveles en el servidor de pruebas: etapa B.
- [ ] Los `<details>` se abren con el teclado: etapa B.
- [ ] Coincide con las referencias: etapa B.
- [ ] Una persona que no programa la entiende: la hace el desarrollador.
- [x] Una consulta propia, medida.

## Pendientes y riesgos

- **Desarrollador:** `python scripts/compilar_css.py` antes del commit y volver a correr la suite; decidir los destinos marcados con ⚠.

## Commit sugerido

`Épica 15 - Iteración 15-07: etapa A, veredicto de las estadísticas de la base de datos y sus pruebas.`
