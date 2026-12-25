# Iteración 08-09 · Medición final del navegador

- **Estado:** `Terminada` (2026-12-24, aprobada por el desarrollador; D1 a D7 = A; sin despliegue ni etiqueta; [bitácora de ejecución](../../99_bitacora/epica-08-frontend/bitacora-08-09-ejecucion.md) y [de cierre](../../99_bitacora/epica-08-frontend/bitacora-08-09-cierre.md)).
- **Épica:** 08 · Frontend ([definición](definicion-epica-08.md)). Es la **última** iteración de la épica.
- **Fase del plan:** 5, subfase 5.6 (métricas del navegador).
- **Depende de:** 08-01 a 08-08 y 08-10, todas `Terminada`. Producción corre `v8.10-candado-de-precio` [verificado en documentos: [evidencia 08-10](evidencia-08-frontend/evidencia-08-10.md) y registro; el agente no mira producción]. Sin bloqueos.
- **Hallazgos:** puede cerrar AUD-04-005 (D6). No corrige código.
- **Clase de migración:** ninguna. **Despliegue, etiqueta y respaldo previo:** no hay; la iteración solo mide y escribe documentos.
- **Redactada:** 2026-12-24 ([bitácora de redacción](../../99_bitacora/epica-08-frontend/bitacora-08-09-redaccion.md)). Base de las lecturas: `main`, commit `49bfcda`, árbol limpio.
- **Marcas:** [verificado en documentos] está escrito en un archivo del repositorio; [verificado en el código] lo comprobé leyendo el código o con `git` de solo lectura; [derivado] cálculo sobre lo anterior; [inferido] deducción sin comprobar; [dicho], [consola] y [captura] vienen así de la fuente; «No verificado» se dice con esas palabras.

## Qué se quiere demostrar

La épica cambió cómo llegan las pantallas al navegador: sin compilador de estilos, sin librerías ni fuentes de otros sitios y con menos archivos. El [criterio de término](definicion-epica-08.md#criterio-de-término) pide **demostrarlo con cifras**: en las tres vistas más usadas, el primer contenido se pinta antes, se transfiere menos peso y se hacen menos peticiones que en la [08-01](iteracion-08-01-medicion-inicial-del-navegador.md).

«Las tres vistas» son **V1 (detalle de pedido), V2 (listado de pedidos) y V3 (Trabajo Semanal)**. V4 («Nuevo pedido») y R (acceso) se miden igual, pero V4 está por AUD-04-005 y R es la referencia sin datos [verificado en documentos: 08-01, «Las vistas a medir»].

## Cómo leer una medición (para quien parte)

### Comparar igual con igual

Una diferencia solo dice algo de la aplicación si **lo único que cambió es la aplicación**. Si además cambiaron los datos, el equipo o el navegador, no se sabe a qué atribuirla. Por eso se repite el método, y lo que no se pueda repetir se anota.

### Mediana y rango

Cada pantalla se carga cinco veces. La **mediana** es el valor del medio al ordenarlas y el **rango**, el menor y el mayor.

```python
# no es código del proyecto (números inventados)
cargas = [300, 310, 320, 330, 900]
mediana = 320            # una carga rara casi no la mueve
promedio = 432           # la carga rara lo arrastra
rango = (300, 900)       # dice cuánto se puede creer en la mediana
```

Dos medianas distintas no bastan: hay que mirar si los rangos se pisan.

```text
# no es código del proyecto (números inventados)
Antes 480 a 520   Después 300 a 340   -> no se tocan: bajó
Antes 360 a 520   Después 340 a 500   -> se pisan: no se puede asegurar
```

### Transferido y descomprimido

**Transferido** es lo que viaja por la red; **descomprimido**, lo que el navegador tiene que leer. Si el servidor comprime, el primero es mucho menor.

```text
# no es código del proyecto (números inventados)
Archivo descomprimido ............ 100 KB
Transferido, servidor que comprime  25 KB
Transferido, servidor que no ..... 100 KB
```

El servidor de desarrollo del puerto 8001 **no comprime** (no hay middleware de compresión) [verificado en el código]; las CDN de la 08-01 sí comprimían y PythonAnywhere también [verificado en documentos: bitácora de ejecución de la 08-07 y evidencias 08-05 y 08-06].

### Qué no dice una medición en local

- **No es lo que vive el cliente.** No hay distancia, red móvil ni servidor de PythonAnywhere.
- **No explica los «unos 10 s»** de AUD-04-005: el arranque después de una recarga o de la hibernación es del servidor (AUD-05-032).
- **No mide la caché** de una visita repetida: Playwright carga todo cada vez [inferido en la 08-01, no verificado].
- **No sirve para comparar entre equipos o días:** los tiempos de la 08-01 cambiaron entre 1,46 y 2,28 veces solo por el estado del equipo [derivado, 08-01].
- **Pesos, peticiones y sitios de origen sí son firmes:** fueron idénticos en las tres tandas de la 08-01, salvo 0,7 KB en una [verificado en documentos].

## Dos cosas que ya se saben antes de medir

Se escriben ahora para que nadie las explique después de ver las cifras.

1. **El peso transferido de «Nuevo pedido» probablemente salga mayor que en la 08-01.** Las librerías que antes llegaban comprimidas desde una CDN hoy salen sin comprimir del servidor de desarrollo. La 08-07 ya midió en local 724,4 KB contra los 658,4 KB de la 08-01, con 720,5 KB descomprimidos contra 1.374,8 [verificado en documentos: [bitácora de ejecución de la 08-07](../../99_bitacora/epica-08-frontend/bitacora-08-07-ejecucion.md); no es la medición de la 08-09]. En V1, V2 y V3, que no cargan librerías, se espera que baje [inferido].
2. **Los tiempos de dos días distintos no son comparables** sin más (D1 y D2).

Otro antecedente de la 08-07, también local y a 1280 px: contó 7 peticiones en el listado y 13 en «Nuevo pedido», donde la 08-01 había contado 17 en cada uno [verificado en documentos]. Desde entonces la 08-08 sumó un archivo propio al formulario de pedido y otro al acceso, y la 08-10 agrandó `index.js`.

## Alcance

1. Medir R y V1 a V4 con el método de la 08-01, sin cambios, sobre la aplicación actual.
2. Llenar las tablas A a F y el veredicto por vista.
3. Comprobar que ninguna pantalla pide nada fuera del propio servidor (recorrido aparte, no es medición).
4. Cerrar la matriz del criterio de término y los pendientes de la épica.

**Fuera de alcance:** corregir lo que se encuentre, cambiar código, pruebas, estáticos o configuración (salvo lo que decida D1, que hace el desarrollador y se deshace), comprimir estáticos, rediseñar (Épica 15) y medir el panel o el arranque del servidor.

## Método: el de la 08-01, sin cambios

El texto que manda es [«Método» de la 08-01](iteracion-08-01-medicion-inicial-del-navegador.md#método-se-repite-tal-cual-en-la-08-09) (M1 a M13), incluido el script de M8 **copiado tal cual**. Resumen:

| Punto | Qué es | En la 08-09 |
| :---- | :----- | :---------- |
| Herramienta | Playwright MCP, Edge sin ventana, perfil en memoria | Igual |
| Dónde | `http://127.0.0.1:8001`, base inventada `manzagrafica_e2e` | Igual |
| Datos | Siembra el mismo día de la medición; usuario de pruebas común | Igual |
| Ancho y modo | 1280 × 800; primero claro, luego oscuro (`browser_emulate_media` y recarga) | Igual |
| Entrada | R en pestaña aparte y sin sesión; después se ingresa con `?next=/pedidos/lista/`; nunca el panel | Igual |
| Cargas | 1 de calentamiento (no cuenta) y 5 medidas, sin cerrar el navegador | Igual |
| Archivos | `m-<vista>-<modo>-<n>.json` y `p-<vista>-<modo>.txt` | Mismos nombres, en una subcarpeta propia (abajo) |
| Peticiones | De `browser_network_requests` con `static: true` | Igual |
| Peso y tiempos | De M8 en cada carga; 1 KB = 1.000 bytes | Igual |
| Ruido | Si `(máx − mín) / mediana > 0,5` en FCP, LCP, carga o «listo», se repite la celda **una vez** (`-r2`) y se informan las dos | Igual |
| Descartes | Solo por M9 (error, bloqueo, alguien tocó el equipo). **Nunca por lento** | Igual |
| Resumen | Lo corre el desarrollador con el resumidor | Igual |
| A mano (M13) | Recursos sin tamaño | No se espera ninguno |

Un bloqueo de la lista de orígenes (M9) hoy significaría que **la aplicación pide algo de afuera**: repetir no lo arregla. La celda se informa así y el punto 1 del criterio queda «no cumplido».

### Lo que ya no es igual

| Qué | 08-01 | 08-09 | Cómo afecta la comparación |
| :-- | :---- | :---- | :------------------------- |
| Datos sembrados | 872 clientes, 55 productos, 54 pedidos (5, 27, 2 y 20 terminados) | El mismo volumen, con fechas relativas al día | No cambia el peso de forma apreciable; los números de pedido crecen al volver a sembrar [inferido] |
| Script de siembra | `sembrar_base_e2e.py` | El mismo, sin cambios desde `fce1dd2`; modelos, servicios, selectores y migraciones tampoco cambiaron [verificado en el código]. Sus pruebas van en la suite, en verde el 2026-12-24 [consola, evidencia 08-10] | Ninguno |
| Script resumidor | `resumir_medicion_navegador.py` | El mismo, sin cambios [verificado en el código] | Sin sitios externos, `T_tailwind` sale «—» y «Externas», 0. Su título seguirá diciendo «08-01» (solo el texto) |
| Carpeta de resultados | `.playwright-mcp/` | `.playwright-mcp/08-09/` | Sin esto los archivos nuevos pisarían o se mezclarían con los de la 08-01, que usan los mismos nombres. El resumidor recibe la carpeta como argumento [verificado en el código] |
| Herramienta | `@playwright/mcp`, versión no verificada | `0.0.86` fijada en `package.json` | Se anota |
| Navegador | Edge 159 | El que haya (Edge se actualiza solo) | Se anota; un cambio mayor puede mover los tiempos |
| Equipo | Dos estados: con uso y quieto | Según D2 | Solo los tiempos |
| Orígenes permitidos | El servidor local y cinco CDN | Solo el servidor local [verificado en el código, solo lectura] | Si algo pide afuera, se bloquea y se ve |
| Guardia de página del navegador | Instalada con la RDA-025 | Sigue configurada | Sin cambio esperado; su contenido no se comparó: **No verificado** |
| Estilos | Compilador de Tailwind en el navegador (146,5 KB transferidos; 510 descomprimidos) | `tailwind.css` compilado, 87.558 bytes | Menos trabajo y menos peso; `T_tailwind` «no aplica» |
| Librerías | jQuery, Select2, Summernote y SweetAlert2 desde CDN, comprimidas | Autoalojadas, sin comprimir en local, solo en los formularios; SweetAlert2 ya no existe | **Sube lo transferido en «Nuevo pedido»** |
| Fuentes | Google Fonts, incluida la de íconos | Dos `woff2` propias (13.768 y 48.368 bytes, los mismos tamaños que sirvió Google a Playwright) | Menos peticiones y menos peso |
| Íconos | Una fuente | SVG dentro del HTML, más una plantilla con los que inserta `index.js` | El HTML pesa más |
| JavaScript propio | `index.js` y scripts dentro de las plantillas | `index.js` (49.216 bytes, con el candado) y archivos aparte; en las vistas medidas, `acceso.js` y `pedido_envio.js` | Un archivo nuevo en R y otro en V4 |
| Candado de precio (08-10) | No existía | Con usuario común, el precio aparece cerrado, sin casilla y con un texto | El usuario de pruebas es común, igual que en la 08-01. Quien usa el sistema hoy ve además la casilla |
| Política de contenido | Solo observaba | Bloquea, salvo que el `.env` diga otra cosa | Se comprueba la cabecera antes de medir |
| Direcciones de estáticos y carpetas de plantillas | `pedidos/...` | `css/`, `js/`, `vendor/`, `fonts/` | Se comparan cantidades, pesos y sitios, no direcciones |
| Red | Las CDN dependían de internet | Todo viene del propio equipo | Favorece los tiempos de la 08-09 más de lo que vería el cliente |

Los límites 1 a 18 de la 08-01 siguen rigiendo, salvo lo que esta tabla cambia.

### ¿Sirven los dos scripts?

**Sí, los dos, sin tocarlos** [verificado en el código]. No se propone ningún ajuste. Si apareciera una línea `data:` en una lista de peticiones, el resumidor la contaría como externa; la 08-01 observó que la lista de Playwright no las trae (límite 18). Si aun así aparece, se detiene la medición y se consulta antes de cambiar el script, con su prueba primero y recalculando la 08-01 (M12).

## Tablas

La 08-01 queda copiada de su [bitácora de ejecución](../../99_bitacora/epica-08-frontend/bitacora-08-01-ejecucion.md), «Pasada 2E» [verificado en documentos]. **Ninguna celda de la 08-09 se llena antes de medir.** Tiempos en ms, `mediana (mín–máx)`.

### Tabla A · Tiempos

En esta tabla la 08-09 va como fila y no como columna, para que entren las nueve medidas. «Uso»: equipo con uso (tandas 1 y 2). «Quieto»: equipo sin tocar (tanda 3). «Antes (2026-12-24)»: el código `fce1dd2` medido el mismo día y con el equipo quieto (D1 = A); es la serie contra la que se juzga el tiempo. Cifras copiadas del resumidor.

| Vista | Modo · serie | TTFB | FCP | LCP | DCL | Carga | Listo | Q | T_tailwind | CLS |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| R Acceso | claro · 08-01 uso | 13,1 (7,9–14,8) | 292 (264–328) | 292 (264–328) | 276,8 (250,8–301) | 337,4 (327,2–372,6) | 358,3 (346,6–393,9) | 5/5 | 139,3 (126,9–159,7) | 0,026 (0,026–0,026) |
| R Acceso | claro · 08-01 quieto | 11,6 (11–20,5) | 532 (512–628) | 532 (512–628) | 517 (500–624,1) | 590,2 (561,1–726,4) | 644,2 (617,9–764,5) | 5/5 | 155,3 (142,5–186,8) | 0,026 (0,026–0,027) |
| R Acceso | claro · antes (2026-12-24) | 13,3 (9,1–30) | 272 (260–316) | 272 (260–316) | 247,5 (246,4–288,6) | 294,5 (286,3–329,3) | 322,9 (302,4–359,6) | 5/5 | 119,7 (111,2–135,8) | 0,027 (0,026–0,027) |
| R Acceso | claro · 08-09 | 11,2 (9,4–21,7) | 76 (68–84) | 76 (68–84) | 54,5 (52,5–64,6) | 75 (72,1–84,1) | 110,2 (105,1–120,1) | 5/5 | no aplica | 0,026 (0,026–0,026) |
| R Acceso | oscuro · 08-01 uso | 13,9 (10,3–29,2) | 312 (280–328) | 312 (280–328) | 283,8 (270–303,9) | 349,7 (334,9–375,6) | 364,1 (352,7–394) | 5/5 | 140,9 (138,9–157,7) | 0,026 (0,026–0,026) |
| R Acceso | oscuro · 08-01 quieto | 12,2 (9,9–15,8) | 496 (364–532) | 496 (364–532) | 475,5 (351,8–518,6) | 556,5 (406,6–607,1) | 578 (431,1–641,6) | 5/5 | 160,2 (137,2–167,6) | 0,026 (0,026–0,026) |
| R Acceso | oscuro · antes (2026-12-24) | 10 (9,1–11) | 268 (252–272) | 268 (252–272) | 249,7 (237,1–267,1) | 290,9 (272,4–315,3) | 305,5 (289,3–329) | 5/5 | 116,8 (115,1–138,5) | 0,026 (0,026–0,026) |
| R Acceso | oscuro · 08-09 | 11,1 (9,6–12,4) | 72 (68–80) | 72 (68–80) | 54,3 (51,3–57) | 74,1 (72,6–74,8) | 106,5 (105,7–108,5) | 5/5 | no aplica | 0,026 (0,026–0,026) |
| V1 Detalle de pedido | claro · 08-01 uso | 51,6 (36–72,5) | 476 (340–520) | 476 (340–520) | 483,7 (332,4–514,8) | 570,5 (394,8–605,1) | 644 (440,2–668,1) | 5/5 | 225,9 (170,3–267,3) | 0,348 (0,034–0,378) |
| V1 Detalle de pedido | claro · 08-01 quieto | 50,9 (48,5–52,5) | 696 (672–772) | 696 (672–772) | 770,4 (666,9–820) | 840 (756,3–927,5) | 926,9 (819–1031,7) | 5/5 | 217,1 (208,3–237,6) | 0,376 (0,348–0,378) |
| V1 Detalle de pedido | claro · antes (2026-12-24) | 40,2 (34,6–55,7) | 336 (328–376) | 336 (328–376) | 325,7 (315,7–375) | 367,3 (343,3–452,3) | 438,1 (409,3–497,2) | 5/5 | 154,6 (144,9–173,3) | 0,034 (0,033–0,380) |
| V1 Detalle de pedido | claro · 08-09 | 36,8 (33,9–39,3) | 108 (104–116) | 108 (104–116) | 81,5 (76,4–91,2) | 101 (96,1–112,1) | 160,5 (155,7–182,6) | 5/5 | no aplica | 0,017 (0,009–0,017) |
| V1 Detalle de pedido | oscuro · 08-01 uso | 37,9 (35,8–43,4) | 368 (360–404) | 368 (360–404) | 351,7 (347–398,9) | 416,7 (413,7–475,4) | 444,7 (440,2–510,1) | 5/5 | 177,7 (170,3–193,5) | 0,347 (0,347–0,347) |
| V1 Detalle de pedido | oscuro · 08-01 quieto | 43,3 (42–50,9) | 676 (596–716) | 676 (596–716) | 675,9 (612,9–729,1) | 783 (720,7–847,2) | 850,4 (818,3–934,6) | 5/5 | 204,3 (180,4–244,5) | 0,347 (0,034–0,377) |
| V1 Detalle de pedido | oscuro · antes (2026-12-24) | 35,3 (33,2–55,2) | 324 (304–412) | 324 (304–412) | 319,4 (302,3–404,8) | 366,4 (348,6–435,7) | 404 (384,5–506,1) | 5/5 | 147,7 (144–194) | 0,360 (0,033–0,360) |
| V1 Detalle de pedido | oscuro · 08-09 | 35,7 (35–37,9) | 108 (104–128) | 108 (104–128) | 80,6 (77,5–82,5) | 103,2 (98,4–107,6) | 161,9 (159,3–164,8) | 5/5 | no aplica | 0,017 (0,009–0,017) |
| V2 Listado de pedidos | claro · 08-01 uso | 34 (28,6–43,3) | 392 (360–460) | 392 (360–460) | 426,6 (371–492,6) | 476,4 (428,1–567,6) | 521,5 (479,2–643,4) | 5/5 | 180,9 (173–208,5) | 0,082 (0,067–0,119) |
| V2 Listado de pedidos | claro · 08-01 quieto | 40,2 (39,9–47,8) | 688 (604–724) | 688 (604–724) | 720,2 (663,4–790,2) | 837,6 (778,5–901,7) | 867,2 (824,6–935,1) | 5/5 | 203 (192,9–228,8) | 0,080 (0,080–0,082) |
| V2 Listado de pedidos | claro · antes (2026-12-24) | 30,3 (26,6–36,7) | 348 (324–368) | 348 (324–368) | 357,4 (333–372,4) | 406,4 (373,4–415) | 442,4 (408,9–459,1) | 5/5 | 139,5 (131,5–150,6) | 0,119 (0,078–0,119) |
| V2 Listado de pedidos | claro · 08-09 | 34,7 (31,7–38,7) | 116 (96–128) | 116 (96–128) | 83 (72,5–107,8) | 108,3 (93,4–133) | 162,3 (152,2–205,4) | 5/5 | no aplica | 0,029 (0,026–0,029) |
| V2 Listado de pedidos | oscuro · 08-01 uso | 33,1 (28,4–45,8) | 368 (356–380) | 368 (356–380) | 376,8 (362,7–411,1) | 422,2 (389,1–458,4) | 457,4 (440,5–495,7) | 5/5 | 182,5 (164,8–189,2) | 0,081 (0,067–0,144) |
| V2 Listado de pedidos | oscuro · 08-01 quieto | 38,4 (36,2–49,8) | 676 (664–724) | 676 (664–724) | 786,1 (705,6–865,1) | 871,1 (793,3–899,2) | 906,9 (817,1–924) | 5/5 | 217,1 (186,4–219,4) | 0,081 (0,058–0,095) |
| V2 Listado de pedidos | oscuro · antes (2026-12-24) | 27,3 (26,1–39,5) | 332 (308–388) | 332 (308–388) | 325,1 (316,5–398,2) | 356,8 (343,1–434,4) | 396,6 (386,2–467,1) | 5/5 | 150,4 (139–218,5) | 0,069 (0,057–0,109) |
| V2 Listado de pedidos | oscuro · 08-09 | 33,5 (31,3–34,5) | 108 (104–112) | 108 (104–112) | 78,3 (74–85,5) | 101,8 (96,5–107,1) | 158,6 (154,6–160,9) | 5/5 | no aplica | 0,029 (0,029–0,041) |
| V3 Trabajo Semanal | claro · 08-01 uso | 41,6 (40,5–44,1) | 372 (348–404) | 372 (348–404) | 375,6 (363,1–436) | 438,8 (426,2–532,5) | 484,4 (474,3–556) | 5/5 | 182,2 (165,5–189) | 0,236 (0,101–0,236) |
| V3 Trabajo Semanal | claro · 08-01 quieto | 61,5 (49,3–63,5) | 568 (512–716) | 568 (512–716) | 622,7 (546,1–938,5) | 765,3 (660,4–1017,6) | 812,1 (685,6–1051) | 5/5 | 206,6 (192–219,2) | 0,101 (0,101–0,161) |
| V3 Trabajo Semanal | claro · antes (2026-12-24) | 38,3 (35,7–50,9) | 332 (312–416) | 332 (312–416) | 347,8 (327,5–424,9) | 406,3 (368,1–491,4) | 443 (428,7–511,6) | 5/5 | 147,9 (142,1–182,2) | 0,101 (0,101–0,236) |
| V3 Trabajo Semanal | claro · 08-09 | 51,3 (48,7–54,6) | 140 (124–152) | 140 (124–152) | 115,5 (95,1–126,1) | 152,8 (120,8–167,3) | 275,4 (214–295,3) | 5/5 | no aplica | 0,028 (0,024–0,037) |
| V3 Trabajo Semanal | oscuro · 08-01 uso | 41,4 (35,7–42,5) | 352 (340–424) | 352 (340–424) | 361 (352,2–466,6) | 419 (415,3–749,6) | 458,1 (450,1–779,1) | 5/5 | 166,4 (158,5–173,2) | 0,177 (0,102–0,237) |
| V3 Trabajo Semanal | oscuro · 08-01 uso, repetición | 56,7 (39,7–98,8) | 420 (360–812) | 420 (360–812) | 440,9 (381,8–835,1) | 540,6 (499,9–942,5) | 583 (531,9–985,4) | 5/5 | 217 (183,3–373,5) | 0,177 (0,177–0,179) |
| V3 Trabajo Semanal | oscuro · 08-01 quieto | 46,4 (46,2–51,6) | 676 (644–748) | 676 (644–748) | 804,1 (704,3–919) | 953,4 (846,7–1022,6) | 1020,9 (884,8–1056,8) | 5/5 | 181,5 (177,7–209,5) | 0,102 (0,102–0,170) |
| V3 Trabajo Semanal | oscuro · antes (2026-12-24) | 35,5 (33,9–36,3) | 328 (304–392) | 328 (304–392) | 340,5 (324,2–392,1) | 390,7 (376,3–409,9) | 425,1 (392–477,6) | 5/5 | 143,1 (136,2–154,3) | 0,235 (0,102–0,236) |
| V3 Trabajo Semanal | oscuro · 08-09 | 39,7 (38,1–44,5) | 120 (116–120) | 120 (116–120) | 75,7 (74,8–79,5) | 106 (97,9–112,5) | 174,3 (167,5–180,5) | 5/5 | no aplica | 0,012 (0,012–0,024) |
| V4 Nuevo pedido | claro · 08-01 uso | 102,2 (100,5–143,2) | 476 (436–648) | 476 (436–648) | 549 (473,2–739,3) | 602,2 (516–829,7) | 629 (533,8–858,5) | 5/5 | 260 (233,2–320,1) | 0,037 (0,037–0,044) |
| V4 Nuevo pedido | claro · 08-01 uso, repetición | 101,4 (95,7–128,8) | 496 (416–548) | 496 (416–548) | 523,7 (444,8–761,9) | 591,1 (526,8–792,4) | 640,8 (574,8–820) | 5/5 | 273,7 (228,5–299,1) | 0,049 (0,037–0,054) |
| V4 Nuevo pedido | claro · 08-01 quieto | 115 (113,3–130,4) | 712 (676–764) | 712 (676–764) | 1125,3 (992–1183,4) | 1166,4 (1025,5–1229,8) | 1211,7 (1069,8–1275) | 5/5 | 275,6 (241,5–332,7) | 0,039 (0,039–0,039) |
| V4 Nuevo pedido | claro · antes (2026-12-24) | 133,1 (109,4–138,8) | 540 (484–556) | 540 (484–556) | 618,4 (558,2–786) | 681,5 (630,2–811,3) | 711,8 (652,5–847,9) | 5/5 | 280,1 (249,1–299,9) | 0,037 (0,037–0,040) |
| V4 Nuevo pedido | claro · 08-09 | 131,3 (118,8–170,9) | 280 (248–336) | 280 (248–336) | 294,2 (270,7–377,2) | 299,3 (275,2–383) | 382,5 (366,2–473,4) | 5/5 | no aplica | 0,039 (0,039–0,039) |
| V4 Nuevo pedido | oscuro · 08-01 uso | 98,7 (92,9–131,7) | 432 (396–552) | 432 (396–552) | 453,1 (435,1–701,9) | 497,8 (479,9–720,5) | 514,4 (496,5–753,9) | 5/5 | 232 (219,3–318,6) | 0,038 (0,038–0,043) |
| V4 Nuevo pedido | oscuro · 08-01 uso, repetición | 152,8 (93,4–170,7) | 620 (428–800) | 620 (428–800) | 698,4 (444,6–894,3) | 765,2 (537,5–984,4) | 800,7 (565,1–1013) | 5/5 | 331,1 (236,4–378,1) | 0,055 (0,038–0,055) |
| V4 Nuevo pedido | oscuro · 08-01 quieto | 111,2 (106–186,7) | 644 (620–824) | 644 (620–824) | 929,7 (691,3–1084,3) | 971,4 (757–1103,9) | 1014 (783,2–1140,7) | 5/5 | 296,7 (247,1–433,5) | 0,039 (0,038–0,039) |
| V4 Nuevo pedido | oscuro · antes (2026-12-24) | 84,6 (83–91,9) | 380 (360–384) | 380 (360–384) | 410,1 (403,6–470,6) | 457,4 (446,5–490,9) | 472,2 (465,2–514,9) | 5/5 | 198,1 (195,3–212,9) | 0,038 (0,038–0,038) |
| V4 Nuevo pedido | oscuro · 08-09 | 90,6 (88,6–93,7) | 192 (180–216) | 192 (180–216) | 200 (195,9–232) | 203,1 (199–236) | 261,9 (255,9–298) | 5/5 | no aplica | 0,039 (0,039–0,039) |

### Tabla B · Peso y peticiones

Iguales en claro y oscuro y en todas las tandas, salvo R claro de la tanda 1 (472,6, 470,8 y 903,7 KB). Si en la 08-09 los dos modos difieren, se informan por separado. KB.

| Dato | R 08-01 | R 08-09 | V1 08-01 | V1 08-09 | V2 08-01 | V2 08-09 | V3 08-01 | V3 08-09 | V4 08-01 | V4 08-09 |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| Peticiones (lista) | 12 | 8 | 17 | 7 | 17 | 7 | 17 | 7 | 17 | 14 |
| Peticiones (API) | 8 | 8 | 13 | 7 | 13 | 7 | 13 | 7 | 13 | 14 |
| Externas | 8 | 0 | 13 | 0 | 13 | 0 | 13 | 0 | 13 | 0 |
| Sitios externos | 4 | 0 | 5 | 0 | 5 | 0 | 5 | 0 | 5 | 0 |
| Transferido | 473,3 | 222,3 | 589,3 | 292,2 | 603,4 | 318,2 | 625,5 | 346,3 | 658,4 | 735,4 |
| Comprimido | 471,5 | 219,9 | 586,0 | 290,1 | 600,1 | 316,1 | 622,2 | 344,2 | 655,1 | 731,2 |
| Descomprimido | 904,3 | 219,9 | 1.305,8 | 290,1 | 1.319,8 | 316,1 | 1.342,0 | 344,2 | 1.374,8 | 731,2 |
| Sin tamaño | 6 | 0 | 6 | 0 | 6 | 0 | 6 | 0 | 6 | 0 |
| Medidos a mano | 6 | 0 | 6 | 0 | 6 | 0 | 6 | 0 | 6 | 0 |

Los dos modos dieron lo mismo. **«Peticiones (API)» sube en V4 (13 → 14) y no es un retroceso:** con el código antiguo esa columna no veía las fuentes de Google ni contaba aparte la redirección de Tailwind (lo dice el resumidor). La medida del método es la lista de Playwright: 17 → 14. El «antes» del mismo día, en la tabla G.

### Tabla C · Reparto por sitio de origen

Cada celda: peticiones / KB transferidos / KB descomprimidos. «—»: no se pidió.

| Sitio | R 08-01 | R 08-09 | V1 08-01 | V1 08-09 | V2 08-01 | V2 08-09 | V3 08-01 | V3 08-09 | V4 08-01 | V4 08-09 |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| `127.0.0.1:8001` | 4 / 58,5 / 57,3 | 8 / 222,3 / 219,9 | 4 / 97,9 / 96,7 | 7 / 292,2 / 290,1 | 4 / 111,9 / 110,7 | 7 / 318,2 / 316,1 | 4 / 134,1 / 132,9 | 7 / 346,3 / 344,2 | 4 / 166,9 / 165,8 | 14 / 735,4 / 731,2 |
| `cdn.tailwindcss.com` | 2 / 146,5 / 510,0 | — | 2 / 146,5 / 510,0 | — | 2 / 146,5 / 510,0 | — | 2 / 146,5 / 510,0 | — | 2 / 146,5 / 510,0 | — |
| `cdn.jsdelivr.net` | — | — | 5 / 76,7 / 362,1 | — | 5 / 76,7 / 362,1 | — | 5 / 76,7 / 362,1 | — | 5 / 76,7 / 362,1 | — |
| `code.jquery.com` | 1 / 30,7 / 87,5 | — | 1 / 30,7 / 87,5 | — | 1 / 30,7 / 87,5 | — | 1 / 30,7 / 87,5 | — | 1 / 30,7 / 87,5 | — |
| `fonts.googleapis.com` | 2 / 1,8 / 13,8 | — | 2 / 1,8 / 13,8 | — | 2 / 1,8 / 13,8 | — | 2 / 1,8 / 13,8 | — | 2 / 1,8 / 13,8 | — |
| `fonts.gstatic.com` | 3 / 235,8 / 235,8 | — | 3 / 235,8 / 235,8 | — | 3 / 235,8 / 235,8 | — | 3 / 235,8 / 235,8 | — | 3 / 235,8 / 235,8 | — |

En R claro de la tanda 1, `fonts.gstatic.com` fue 235,1 (límite 18).

### Tabla D · Hoja de la sesión

| Dato | 08-01 | 08-09 |
| :-- | :-- | :-- |
| Fecha y hora (Chile) | 2026-12-17: 20:41–20:52, 21:51–21:55 y 22:32–22:41 | 2026-12-24: «antes», hacia las 17:50–18:02; «después», hacia las 18:33–18:45 [derivado de las marcas UTC] |
| Commit medido | `fce1dd2`, `e85a2fe`, `6f53413` (la aplicación es la misma en los tres [verificado en el código]) | «Antes»: `fce1dd2` (copia aparte). «Después»: `2c91aa7` |
| `@playwright/mcp` y Edge | No verificado (`0.0.86` según `pruebas.md`); Edge 159 | `0.0.86` según `package.json`; Edge 159 sin ventana |
| `navigator.connection` | `4g`; rtt 100 y 50; bajada 1,45 a 1,6 (tanda 3: no se anotó) | `4g`; «antes», rtt 50 y bajada 1,65; «después», rtt 100 y 0, bajada 1,7 (primera carga medida de V1 a V4) |
| Servidor | `runserver 127.0.0.1:8001`; en la tanda 3 con `--noreload` | `runserver 127.0.0.1:8001 --noreload` en las dos series |
| Equipo | Con uso; quieto (solo Docker y PyCharm abiertos) | Quieto [dicho] |
| Siembra (fecha base y volumen) | 2026-12-17: 872 · 55 · 54 · 5 · 27 · 2 · 20 · 0 sin fecha | 2026-12-24: 872 · 55 · 54 · 5 · 27 · 2 · 20 · 0 sin fecha (una siembra para las dos series) |
| Pedido de detalle | 4 ítems y 2 pagos | 4 ítems y 2 pagos |
| Descartadas y topes de quietud | 0 y 0 | 0 y 0 en las dos series; ninguna celda repetida por ruido |
| Política de contenido | No se sabe | «Después»: bloquea (`Content-Security-Policy`) [consola]. «Antes»: no se comprobó |

### Tabla E · Recursos medidos a mano

| Sitio y ruta | 08-01: transferido / descomprimido (KB) | 08-09 |
| :-- | :-- | :-- |
| `cdn.tailwindcss.com` `/` y `/3.4.17` | 0,5 / 0,0 y 146 / 510 | no existe |
| `code.jquery.com` `jquery-3.7.1.min.js` | 30,7 / 87,5 | no existe |
| `fonts.gstatic.com` (Bebas, Inter, íconos y `/l/font`) | 13,768; 48,368; 173,62; 47,692 | no existe |

La 08-09 no tuvo recursos sin tamaño. Para el «antes» del 2026-12-24, el desarrollador midió a mano con F12 (transferido / descomprimido, kB) [captura]: `cdn.tailwindcss.com` 0,295 / 0 y 146 / 510; jQuery 30,5 / 87,5; Bebas 13,8 / 13,8; Inter 48,5 / 48,4; íconos 174 / 174. La `/l/font` no apareció en Edge con ventana.

### Tabla F · Lo que mide el desarrollador con F12 (Edge con ventana, «Nuevo pedido», local)

| Dato | 08-01 | 08-09 |
| :-- | :-- | :-- |
| Sin caché: solicitudes · transferido · recursos | 18 (una es `data:`) · 654 kB · 1,4 MB [dicho] | 15 (una es `data:`) · 735 kB · 731 kB [captura] |
| Con caché (4 cargas): solicitudes · transferido | 16 · 118 kB [dicho; la pantalla se asume] | 15 · 144 kB [captura] |
| Con caché: DCL · carga | 450–480 ms · 471–510 ms | 262–453 ms · 267–462 ms [captura] |

No se compara con la tabla A: es otra herramienta. La 08-09 se midió en Edge InPrivate. Sin caché, además: Finalizar 453 ms, `DOMContentLoaded` 397 ms y carga 406 ms. Las 4 cargas con caché (Finalizar / DCL / carga, ms): 506/453/462, 375/339/345, 342/293/298 y 310/262/267. Del «antes», una sola carga sin caché el 2026-12-24: 18 solicitudes (una `data:`), 657 kB, 1,4 MB, Finalizar 781, DCL 717 y carga 743 ms [captura].

### Tabla G · «Antes», mismo día: peso y peticiones

Código `fce1dd2`, 2026-12-24, con los 6 recursos sin tamaño medidos a mano. Iguales en claro y oscuro. KB.

| Dato | R | V1 | V2 | V3 | V4 |
| :-- | :-- | :-- | :-- | :-- | :-- |
| Peticiones (lista) | 12 | 17 | 17 | 17 | 17 |
| Sitios externos | 4 | 5 | 5 | 5 | 5 |
| Transferido | 473,4 | 589,5 | 603,5 | 625,7 | 658,6 |
| Comprimido | 471,6 | 586,2 | 600,2 | 622,4 | 655,3 |
| Descomprimido | 904,8 | 1.306,3 | 1.320,3 | 1.342,5 | 1.375,4 |

Coincide con la 08-01 escrita salvo décimas: las CDN entregan hoy casi lo mismo.

### Contraste de «Nuevo pedido» en producción (D5)

Medido por el desarrollador el 2026-12-24 a las 19:13 de Chile, con los pasos de la 08-01 [captura]. **Describe; no se compara** con las tablas A a C (otro navegador, otro servidor, otros datos) y no tiene un «antes» con este método. Tiempos del script en ms.

| Carga | TTFB | FCP | LCP | DCL | Carga | Listo | CLS | Solicitudes | kB transferidos / recursos | Resumen de Red: Finalizar · DCL · Carga |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| Sin caché 1 | 2.275,9 | 2.856 | 2.856 | 3.120,3 | 3.198,9 | 3.198,9 | 0,085 | 15 | 228 / 732 | 1,48 · 1,44 · 1,52 s |
| Sin caché 2 | 1.054 | 1.836 | 1.836 | 2.178,8 | 2.184,7 | 2.396,2 | 0,085 | 16 (2 `data:`) | 227 / 732 | 2,39 · 2,17 · 2,18 s |
| Sin caché 3 | 1.156,2 | 1.904 | 1.904 | 2.196,1 | 2.206,4 | 2.462,9 | 0,085 | 15 | 227 / 732 | 2,46 · 2,19 · 2,20 s |
| Con caché 1 | 706,6 | 884 | 884 | 958,8 | 967,8 | 967,8 | 0,062 | 14 | 28,8 / 732 | 822 · 938 · 947 ms |
| Con caché 2 | 446,8 | 576 | 576 | 617,9 | 625,2 | 671,5 | 0,062 | 15 | 28,8 / 732 | 667 · 613 · 621 ms |
| Con caché 3 | 418,9 | 596 | 596 | 654,5 | 662,3 | 704,6 | 0,062 | 15 | 28,8 / 732 | 700 · 650 · 658 ms |

- En las seis: quietud alcanzada; documento de 28,1 kB transferidos y 145,5 kB descomprimidos.
- `http/1.1`, `Content-Encoding: gzip`, política de contenido activa; `4g`, rtt 100, bajada 1,7. El calentamiento no fue lento y el equipo no se usó para otra cosa [dicho].
- **No verificado:** en la carga 1 sin caché, el resumen de Red (DCL 1,44 s) no calza con el script (3,12 s). No se sabe por qué.
- Descartado, por error de procedimiento [dicho]: tres lecturas hechas en local en vez de producción y dos relecturas idénticas de la carga 1 sin recargar.
- Pantallas de la base de datos, solo mirar: «Estadísticas BD», 6 solicitudes y 12,3 kB; «Respaldar BD», 6 y 12,2 kB; «Restaurar BD», 7 y 11,7 kB. Todo 200, sin `data:` [captura]. **Sin sitios externos, inferido** por los nombres de los archivos y la política de contenido: la columna «Dominio» no se veía.
- Volumen que muestra «Respaldar BD»: 1.195 pedidos, 983 clientes, 36 cotizaciones y 63 productos [captura].

### Veredicto por vista (se llena al medir)

Una vista cumple una medida solo si la cumple **en claro y en oscuro**, y si la celda se repitió por ruido, **en las dos tandas**.

| Vista | Primer contenido pintado | Peso transferido | Peticiones |
| :-- | :-- | :-- | :-- |
| V1 | **Bajó** en claro (336 → 108 ms) y en oscuro (324 → 108) | **Bajó** (589,3 → 292,2 KB) | **Bajó** (17 → 7) |
| V2 | **Bajó** en claro (348 → 116) y en oscuro (332 → 108) | **Bajó** (603,4 → 318,2) | **Bajó** (17 → 7) |
| V3 | **Bajó** en claro (332 → 140) y en oscuro (328 → 120) | **Bajó** (625,5 → 346,3) | **Bajó** (17 → 7) |
| V4 (se informa; no es del criterio) | **Bajó** en claro (540 → 280) y en oscuro (380 → 192) | **No bajó** (658,4 → 735,4) | **Bajó** (17 → 14) |

Palabras que se usan: **Bajó**, **No se puede asegurar** (mediana menor con rangos que se pisan) y **No bajó**. Peso y peticiones se comparan contra la 08-01 escrita; el tiempo, contra la serie que fijen D1 y D2. En las ocho celdas de tiempo, el mayor de los cinco «después» es menor que el menor de los cinco «antes» (D3).

### Qué explica las cifras

- **V1 a V3:** ya no piden nada fuera del servidor. Desaparecieron el compilador de estilos, las librerías y las fuentes de Google (tabla C).
- **V4 pesa más en local porque nada va comprimido:** 735,4 KB transferidos contra 731,2 descomprimidos. En la 08-01 eran 658,4 contra 1.374,8: el navegador hoy lee bastante menos. En producción, con `gzip`, F12 cuenta 227 a 228 kB (otra herramienta y otros datos).
- **El HTML de las vistas con sesión pesa más que antes** [verificado en las cargas `claro-1`, en bytes, sin comprimir]: V1 47.806 → 79.765; V2 61.816 → 105.742; V3 83.980 → 133.817; V4 116.870 → 143.570. Es coherente con los íconos SVG dentro del HTML (08-06) [inferido; no se midió por separado]. Explica que la carga con caché de la tabla F pase de 118 a 144 kB [inferido]. En producción el documento viaja comprimido: 28,1 kB de 145,5.
- **El TTFB no forma parte del criterio** y no muestra un cambio claro. En V3 claro salió más alto (51,3 contra 38,3 ms, con rangos que se pisan); la causa no se investigó.

## Criterio de término de la épica

| # | Punto | Con qué se comprobó | Resultado (2026-12-24) | Lo que queda |
| :- | :---- | :------------------ | :--------------------- | :----------- |
| 1 | Ninguna página carga recursos de otro dominio; sin violaciones de la política | Listas de peticiones y consola de las 5 vistas medidas (claro y oscuro) y de 22 pantallas más; F12 en las tres pantallas de la base de datos en producción; guardias de la suite | **Cumplido en lo revisado:** 0 peticiones externas y consola sin errores en local (solo el aviso de los acordeones); en producción, 6, 6 y 7 solicitudes sin archivos ajenos [inferido: la columna «Dominio» no se veía] | **Sin abrir en la 08-09:** el panel y el detalle, edición, borrado, conversión y PDF de cotización (la siembra no crea cotizaciones). Excepción aceptada (D7): la página de falla de CSRF se ve sin formato |
| 2 | Menos tiempo hasta el primer contenido pintado, menos peso y menos peticiones en las tres vistas | Tablas A, B y G y el veredicto | **Cumplido** en V1, V2 y V3, en claro y oscuro | Nada en el criterio. «Nuevo pedido», fuera de él, transfiere más en local |
| 3 | Ninguna plantilla repite el `<head>`, la navegación o el pie | Lectura de `templates/` y guardias de la 08-03 | **Cumplido, con la diferencia aceptada (D7):** el pie está escrito una sola vez, en `base.html`, y no en `partials/`. El PDF tiene su propia cabeza porque es un documento | Nada |
| 4 | Plantillas por dominio y suite en verde | Carpetas y `python manage.py test pedidos` | **Cumplido:** 1.327 pruebas en verde (2 omitidas), corridas después de medir [consola] | Nada |
| 5 | «Compilar estilos» figura en `despliegue.md` | Lectura de `docs/operacion/despliegue.md` | **Cumplido** [verificado en documentos] | Nada |

### Si las cifras no bajan

Se decide **ahora**, antes de ver ningún número:

1. Se informa lo que salió, con todas las series. **No se elige la tanda favorable, no se promedian, no se repite hasta que salga bien** y no se cambia la medida que decide (D3 y D4).
2. Solo se repite lo que ya manda el método: la celda con ruido, una vez (M7), y la carga inválida (M9).
3. La vista y la medida quedan «No bajó» o «No se puede asegurar», y el punto 2 del criterio, **no cumplido** para ellas.
4. Se explica con las tablas B y C (qué bytes y de dónde), no con suposiciones.
5. No se corrige nada dentro de la 08-09.
6. Decide el desarrollador: **cerrar la épica con la salvedad escrita**, como se cerró la 06, o **abrir una iteración nueva** para corregirlo, con su propia consulta.

## Pendientes abiertos de la Épica 08

Lo que se cierra con D1 a D7 está decidido. Los destinos de lo que se mueve o se descarta son los propuestos en la redacción; los confirma el desarrollador al cerrar la épica. **Confirmados el 2026-12-24 [dicho]**, al cerrar la Épica 08; el cuadro final está en la [definición de la épica](definicion-epica-08.md), «Cierre de la épica».

| Pendiente | Resultado al 2026-12-24 | Destino |
| :-------- | :---------------------- | :------ |
| Contraste de «Nuevo pedido» con producción (D8 de la 08-01) | **Cerrado:** medido (D5) | 08-09 |
| Comparabilidad con la 08-01 | **Cerrado:** «antes» y «después» el mismo día, con el equipo quieto (D1 y D2) | 08-09 |
| Cifras de hoy para la siembra | **Descartar:** cambiar el volumen rompe la comparación | — |
| AUD-04-005 («demora unos 10 s») | **Cerrado** (D6 = A) | La espera tras hibernar sigue en AUD-05-032 |
| Primer pedido guardado en producción con el candado (08-10) | **Sigue abierto:** todavía no se guarda un pedido real [dicho]. No se crean datos de prueba | Seguimiento en el registro; lo confirma el desarrollador cuando ocurra |
| Preguntar si algo dejó de responder (08-08) y avisar del candado (08-10) | **Cerrado** [dicho]: el dueño no notó fallas y sabe que el precio viene cerrado | 08-09 |
| Lector de pantalla, Safari, Firefox y teléfono reales (08-05 a 08-10) | La revisión visual de la épica siguiente los cubre | Épica 15 |
| Filas antiguas que muestran el aviso de descuento (08-10); línea base de errores y arranque de una sola muestra (08-10) | **Descartar:** informativos y ya pasados | — |
| 404 y 500 reales y diálogo de «Restaurar BD» en producción (08-08) | **Descartar:** las cubre la suite; no se provocan en producción | — |
| Filas guardadas con HTML que se podría ejecutar (08-08) | **Descartar:** la limpieza al mostrar ya las cubre | — |
| Página de falla de CSRF | Ya decidido (08-02, D4) | 09-01 |
| Validar precio y total en el servidor (RDA-035) | Ya decidido | Épica 09 |
| AUD-05-001 · AUD-05-006 y 007 | Ya decidido (RDA-032); anotado en sus filas de la auditoría el 2026-12-24 | 15-08 · 15-02 |
| AUD-05-008, parte 1 (parpadeo y rojo) | Confirmar lo propuesto; la parte 2 ya está resuelta (04-05) | Épica 15 |
| AUD-05-004 (un éxito pintado como «restaurada») | Mover | Épica 14 |
| AUD-05-014 (cuadro de confirmación) | Ya decidido | Épica 14 |
| Número de pedido con separador de miles | Mover, con los demás números | Épica 14 |
| A 360 px (menú, campo de precio, formularios, panel), foco azul en oscuro, listas del editor sin viñetas, paginación invisible bajo 640 px y su rótulo en inglés | Juntar en el rediseño | Épica 15 |
| El orden se pierde al cambiar de página; aviso de consola de los acordeones; Enter en la creación rápida; cotización sin «Detalles» no avisa | Mover | Épica 14 |
| El menú «Base de Datos» se muestra a todos | Ya anotado | 09-01 |
| Búsqueda sin codificar en los enlaces de página | **Cerrar:** la 08-03 la codificó [verificado en el código] | — |
| Botón de guardar que depende de un `index.js` viejo en caché | **Cerrar:** desde la 08-05 los estáticos de producción llevan huella [verificado en el código] | — |

## Decisiones

**Aprobadas el 2026-12-24 [dicho], antes de medir: D1 a D7 con la opción recomendada (A), con el inicio y la consulta previa.**

| # | Pregunta | Opciones | Recomendación | Costo |
| :- | :------- | :------- | :------------ | :---- |
| D1 | ¿Se vuelve a medir el «antes» el mismo día? | **A:** sí, con el commit `fce1dd2` junto a la aplicación actual. **B:** no; solo contra las cifras escritas, con los tiempos marcados «orientativos» | **A.** Sin ella, la diferencia entre días puede ser mayor que la mejora y el tiempo no se puede demostrar | A: una pasada más (en la 08-01 cada una tomó de 9 a 11 minutos [derivado]) y, de tu parte, preparar una copia del código antiguo, abrir de nuevo los cinco orígenes de Playwright y deshacerlo después |
| D2 | ¿En qué estado del equipo se mide? | **A:** quieto y con `--noreload`, una serie. **B:** las dos, con uso y quieto | **A.** Se puede repetir mejor; se compara con la tanda 3 | B duplica la medición |
| D3 | ¿Cuándo se dice que un tiempo bajó? | **A:** cuando el mayor de los cinco «después» es menor que el menor de los cinco «antes». **B:** basta con una mediana menor | **A.** B deja pasar el ruido como mejora | A puede dejar en «No se puede asegurar» una mejora pequeña y real |
| D4 | ¿Qué peso decide? | **A:** el transferido, como está escrito, en V1 a V3; V4 se informa aparte. **B:** el descomprimido | **A.** Cambiar de medida sería elegirla por su resultado; V4 se explica con el descomprimido y con D5 | A: la tabla mostrará «Nuevo pedido» más pesado en local |
| D5 | ¿Se mide «Nuevo pedido» en producción? | **A:** sí, 3 cargas sin caché y 3 con caché, con los pasos de la 08-01. **B:** no, y el pendiente se descarta | **A.** Es lo único que se parece a lo que vive el cliente. No hay un «antes» con ese método: describe, no compara | Unas cargas tuyas en producción, sin guardar nada |
| D6 | ¿Cuándo se cierra AUD-04-005? | **A:** aquí, con D5 medida; la espera tras hibernar sigue en AUD-05-032. **B:** cuando el cliente confirme que ya no demora | **A.** La parte del navegador queda medida y la del servidor tiene su propia fila | A: si vuelve a quejarse, es un reporte nuevo. B: queda abierta sin fecha |
| D7 | ¿Se aceptan las dos excepciones (el pie en `base.html` y la página de falla de CSRF)? | **A:** sí, escritas en el cierre. **B:** corregir antes de cerrar | **A.** El pie no está repetido y la página de CSRF la reemplaza la 09-01 | B: otra iteración con código y despliegue |

## Quién hace qué

| Parte | Agente | Desarrollador |
| :---- | :----: | :-----------: |
| Decidir D1 a D7 y aprobar el inicio | No | Sí |
| Encender Docker, dejar el equipo quieto y confirmar que no existe `.playwright-mcp/08-09/` | No | Sí |
| Sembrar `manzagrafica_e2e` | Sí | No |
| Preparar y levantar el código antiguo y abrir los orígenes (D1 = A) | **No** | Sí |
| Medir con Playwright (después y, si toca, antes) | Sí | No |
| Recorrido de recursos externos con el usuario común | Sí | No |
| Mirar con F12 las pantallas de la base de datos en producción | No | Sí |
| Tabla F y contraste de producción (D5) | **No** | Sí |
| Correr el resumidor | **No** | Sí |
| Llenar tablas, veredicto, matriz, bitácora, auditoría y registro; suite | Sí | Revisa |
| Commit | **No** | Sí |

## Pasos

0. **Desarrollador:** decide D1 a D7 y aprueba.
1. **Desarrollador:** `docker compose up -d`; cierra lo que no sea Docker y el IDE; confirma que no existe `.playwright-mcp/08-09/`.
2. **Agente:** comprueba `git status --short` vacío, el commit, el puerto 8001 en `000` y `showmigrations pedidos` de la base inventada con todo `[X]` (si falta una, se consulta).
3. **Agente:** siembra el mismo día.
4. **Agente, sondeo (no cuenta):** la cabecera es `Content-Security-Policy` y no la de solo observar; M8 corre y guarda en la subcarpeta; la lista no trae líneas `data:`; la consola está sin errores. Si algo falla, se consulta antes de seguir.
5. **Antes, mismo día (D1 = A).** El desarrollador prepara la copia y agrega los cinco orígenes de la 08-01 a la lista de Playwright, reconecta `/mcp` y levanta el servidor **desde la copia**, con el entorno virtual del proyecto:

   ```powershell
   git worktree add ..\medicion-0801 fce1dd2
   Copy-Item .env ..\medicion-0801\.env
   ```

   ```bash
   # Git Bash, dentro de ../medicion-0801
   DATABASE_URL= DB_NAME=manzagrafica_e2e python manage.py runserver 127.0.0.1:8001 --noreload
   ```

   El agente mide y guarda en `.playwright-mcp/08-09-antes/`. Después, el desarrollador detiene ese servidor, **quita los cinco orígenes** y reconecta `/mcp`. La base sirve igual: no hay migraciones nuevas. Las CDN entregan hoy lo que tengan hoy; si el peso difiere de la 08-01 escrita, se informan los dos.
6. **Agente:** levanta el servidor actual con `--noreload` y mide R, V1 a V4, claro y oscuro, en `.playwright-mcp/08-09/`.
7. **Agente:** repite solo las celdas con ruido (M7).
8. **Agente, recorrido (no es medición):** abre las demás pantallas que ve el usuario común y revisa que la lista de peticiones y la consola no muestren sitios externos ni infracciones. No entra al panel.
9. **Desarrollador:** tabla F en local, con F12.
10. **Desarrollador:** corre el resumidor y pega las tablas.

    ```bash
    python scripts/diagnostico/resumir_medicion_navegador.py .playwright-mcp/08-09
    python scripts/diagnostico/resumir_medicion_navegador.py .playwright-mcp/08-09-antes
    ```

11. **Desarrollador, en producción:** contraste de «Nuevo pedido» (D5) con los [pasos de la 08-01](../../99_bitacora/epica-08-frontend/bitacora-08-01-ejecucion.md#pasos-del-contraste-de-producción-d8-los-hace-el-desarrollador-el-agente-nunca-toca-producción); con F12, «Estadísticas BD», «Respaldar BD» y «Restaurar BD» (**solo mirar**) y cuántas peticiones van a otros dominios; y el primer pedido guardado con el candado. Solo cifras, sin capturas ni datos.
12. **Agente:** detiene el servidor y comprueba `000`; corre la suite, **después** de medir; llena tablas, veredicto y matriz; escribe la bitácora, las notas de auditoría (AUD-04-005, 05-001, 05-006, 05-007 y 05-008) y el registro; deja la iteración en `En revisión`.
13. **Desarrollador:** borra la copia (`Remove-Item ..\medicion-0801\.env` y `git worktree remove ..\medicion-0801`) y los archivos auxiliares de `.playwright-mcp/`; revisa y hace el commit.

## Criterios de aceptación

- [x] D1 a D7 decididas antes de la primera carga.
- [x] Siembra del mismo día, con el volumen de la 08-01.
- [x] R y V1 a V4, claro y oscuro, con 5 cargas válidas cada una; descartadas y repetidas informadas (0 y 0).
- [x] Tablas A, B, C, D y F llenas; ninguna cifra calculada a mano.
- [x] Veredicto por vista y medida, con las reglas escritas antes de medir.
- [x] Recorrido sin sitios externos ni infracciones, o lo encontrado informado.
- [x] Matriz del criterio de término completa y cada pendiente con su destino.
- [x] Orígenes de Playwright como estaban y copia del código antiguo borrada. (La copia la borró el desarrollador; comprobado el 2026-12-24 con `git worktree list` [consola].)
- [x] Suite en verde, `check` sin problemas y `makemigrations --check --dry-run` sin cambios.
- [x] Puerto 8001 apagado.

## Riesgos

| # | Riesgo | Qué lo contiene |
| :- | :----- | :-------------- |
| 1 | El estado del equipo se confunde con la mejora | D1 = A, D2 y la regla de rangos (D3) |
| 2 | «Nuevo pedido» más pesado en local se lee como un retroceso | Dicho antes de medir; descomprimido y producción al lado |
| 3 | Los archivos se mezclan con los de la 08-01 | Subcarpetas propias (paso 1) |
| 4 | Los orígenes quedan abiertos después de medir el «antes» | Paso 5 y criterio de aceptación |
| 5 | La copia deja un `.env` olvidado fuera del repositorio | Paso 13 |
| 6 | El código antiguo no arranca con el entorno de hoy | `requirements.txt` y las migraciones no cambiaron [verificado en el código]; si falla, se cae a D1 = B y se anota |
| 7 | Las cifras no bajan | «Si las cifras no bajan» |

## Cierre de la iteración y de la épica

- **Iteración:** queda `En revisión` con las tablas, el veredicto y la bitácora; pasa a `Terminada` cuando el desarrollador la aprueba y hace el commit. Sin etiqueta ni despliegue.
- **Épica:** con la matriz completa, decide el desarrollador. Si se cierra, la [definición](definicion-epica-08.md) pasa a `Terminada` con un resumen de cierre (qué se cumplió, salvedades y destino de cada pendiente), y el registro la mueve a las épicas terminadas. Si el punto 2 no se cumple, se cierra **con salvedad** o sigue `En curso` con una iteración nueva.
- **Commit propuesto para la ejecución:** `Épica 8 - Iteración 08-09: mide el navegador, bajan tiempo, peso y peticiones en las tres vistas y deja el veredicto del criterio de término; solo documentos.`

## Contradicciones y avisos

1. El criterio pide menos peso «en las tres vistas» y el servidor local no comprime: en la cuarta vista, «Nuevo pedido», el peso local va en sentido contrario (08-07).
2. El criterio dice que el pie se incluye desde `partials/`; está en `base.html`. La definición (alcance 3) nombra además `_header.html`, `_footer.html` y `_campo_formulario.html`, que no existen [verificado en el código].
3. El criterio pide la política «sin violaciones» y la página de falla de CSRF es una excepción conocida (08-08, D12).
4. Las filas de AUD-05-001, 006 y 007 en la auditoría todavía las asignan a la Épica 08; la definición dice 15-08 y 15-02.
5. La auditoría dice que AUD-04-005 «lo mide y cierra la 08-09», pero nada de lo que se mide en local explica la demora: hace falta D5 y D6.

## Datos requeridos del cliente

`PENDIENTE_CLIENTE`, no bloquea: «¿La aplicación todavía te demora en cargar? Si es así, ¿en qué pantalla y en qué momento del día?» (D6).

## Textos propuestos para documentos protegidos

Ninguno.
