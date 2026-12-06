# Bitácora · 06-04 · Tanda 2 · Bloque A (pantalla «Estadísticas de la base de datos») (2026-12-06)

- **Fecha:** 2026-12-06 (hora de Chile; la sesión empezó el 2026-12-05)
- **Agente:** Claude Code (Sonnet 5.5)
- **Estado final:** bloque A **hecho en local**, sin commit, etiqueta ni despliegue. La iteración 06-04 sigue `Pendiente` (**tanda 2 hecha en local**); falta la tanda 3 (bloque C).
- **Alcance:** la pantalla `estadisticas_bd` y la tarjeta del panel (P2). **No** se tocaron `respaldar_bd` ni su plantilla, la descarga, `_NOMBRE_DE_RESPALDO` ni `contar_duplicados`. Sin migración, sin tipos de evento, sin cambios en `AGENTS.md`, `plan-de-trabajo.md` ni `DESIGN.md`. No abrí `backups/` (las pruebas y la revisión visual usan carpetas temporales). Nada en producción.
- **Origen de los datos:** [código], [documento], [medido] (lo que ejecuté en esta tanda y vi: suite, consultas, navegador), [consola] (lo que pegó el desarrollador en documentos anteriores) e [inferido]. [Iteración](../../10_epicas/epica-06-mantencion-respaldos/iteracion-06-04-rediseno-del-modulo-de-base-de-datos.md).

## Qué se hizo

| Archivo | Cambio |
| :------ | :----- |
| `pedidos/tests/test_pantalla_bd.py` | **Nuevo, escrito primero.** 49 pruebas (A1 a A17 y la función única) |
| `pedidos/tests/test_acceso.py` | Una prueba nueva: A18 (usuario común y anónimo no llegan a la medición del disco) |
| `pedidos/base_datos.py` | **Nuevo.** `ultimo_respaldo`, `DIAS_ALERTA_RESPALDO = 16`, última mantención, días sin fila, filas por tabla, crecimiento mensual, geometría del gráfico y datos del disco; **una sola consulta** a `HistorialBD` |
| `pedidos/views.py` | `estadisticas_bd` reducida a una llamada; la tarjeta del `dashboard` usa `base_datos.ultimo_respaldo` (se borraron ≈ 140 líneas viejas) |
| `pedidos/templates/pedidos/estadisticas_bd.html` | Reescrita |

Código fuente tocado, además de las pruebas: **3 archivos** (uno nuevo). `git status` al terminar: solo esos y los dos de pruebas.

## Orden de trabajo (regla 15)

1. **Línea base [medido]:** `python manage.py test pedidos` → 772 `OK (skipped=1)` (la de la tanda 1).
2. **Consultas «antes» [medido]** con una prueba temporal (ya borrada), con sesión iniciada, 41 filas de `HistorialBD`, 3 pedidos y 2 respaldos en una carpeta temporal:
   - `estadisticas_bd`: **7 consultas = 2 de sesión y usuario + 5 propias** (`exists`, `last`, `count`, `historial[count-30]`, las 6 filas).
   - `dashboard` (con fila de hoy, sin ejecutar la mantención): **5 = 2 + 3 propias** (la comprobación de la mantención, los conteos de pedidos y los clientes con más pedidos). Coincide con lo que dejó la 05-00.
3. **Pruebas primero [medido]:** con el código viejo, `test_pantalla_bd.py` + `test_acceso.py` dieron **52 fallos y 3 errores** de 64. Los tres errores son la prueba de la función única (el módulo no existía). Fallan, entre otras, A1, A2, A8, A9 y A16, como pedías. **Reserva honesta:** la mayoría falla porque la sección nueva de la pantalla no existe (`seccion()` lanza un `AssertionError`); solo A9 y A16 fallan contra el comportamiento viejo con una cifra o un texto (A16: 7 consultas contra 3). Pasaron con el código viejo A15, A17 y A18, que fijan lo que **no** debe cambiar.
4. **Implementación [medido]:** en la primera corrida del código nuevo fallaron 4 de 49 por dos defectos **de las pruebas** (una sesión que vencía con el reloj congelado a más de dos semanas, y una expresión que esperaba `<title>` sin atributos); se corrigieron las pruebas y pasaron las 64.
5. **Después [medido]:** `estadisticas_bd` **3 consultas = 2 + 1 propia**; `dashboard` **5, sin cambio**.

## Consultas antes y después (regla 8.12)

| Pantalla | Antes | Después | Meta |
| :------- | :---- | :------ | :--- |
| `estadisticas_bd`, consultas propias | **5** (7 con sesión y usuario) | **1** (3 con sesión y usuario) | 5 a 1: **cumplida** |
| `dashboard`, consultas propias | 3 (5 en total) | 3 (5 en total) | sin cambio: **cumplida** |

Lo fijan las pruebas A16 (3 en total), A16 bis (no crece con las filas), A16 ter (una sola consulta a `HistorialBD`, sin `COUNT`) y A17 (el panel, 5).

## Qué hace (P1 a P7 y P14)

- **Último respaldo (P1):** `ultimo_respaldo(directorio, hoy)`: el reconocido, no vacío, de mayor fecha **del nombre**; sin `emergencia_`, sin nombres ajenos. No mira la fecha de modificación y no abre ningún archivo. La pantalla y la tarjeta del panel usan la misma función. Se retira «Copia de seguridad exitosa».
- **Alerta (P3):** `DIAS_ALERTA_RESPALDO = 16`; `dias > 16` con `timezone.localdate()`. Línea fija «Corte vigente: dd-mm-aaaa · con respaldo / sin respaldo (se pone al día en la próxima visita al panel)» con `hay_respaldo_desde` (sin duplicar la lógica).
- **Última mantención y días sin fila (P4):** de la fila más reciente de `HistorialBD`, en hora de Chile; días sin fila de los últimos 30, sin contar hoy ni los anteriores a la primera fila. Sin color de alerta.
- **Filas por tabla (P5):** las cuatro de la última fila, con su fecha y el cambio frente al cierre del mes anterior; cero `COUNT`.
- **Crecimiento mensual (P6):** una consulta con `fecha_registro__gte` (400 días de ventana); el último registro de cada mes de Chile, agrupado **en Python** (sin `TruncMonth` ni `__date`); KPI «Crecimiento del mes»; «Sin datos para comparar» si falta el mes anterior o vale 0. Gráfico de barras SVG del servidor, hasta 12 meses, `role="img"`, `<title>`, **tabla con los mismos valores**; mes en curso «(parcial)». Unidad MiB.
- **Disco (P7):** `disco.medir_disco(incluir_base=False)` una vez; porcentaje, nivel con **texto e ícono**, barra SVG, desglose y segundos; «Medición incompleta» sin nivel; «Sin base fija» sin nivel; el aviso de producción siempre y el reforzado con `DEBUG`.
- **Textos (P14):** título en español; se retiran «Servidor Online», «MySQL 8.0», «Crecimiento (30 días)», «Últimos 6 registros» y «Tendencia de Crecimiento»; pie fijo con lo que mide y lo que no.

## Decisiones mías (con su porqué)

1. **Módulo `pedidos/base_datos.py`.** El nombre estaba `PENDIENTE_DESARROLLADOR`; lo pongo así porque agrupa los datos de «la base de datos» para la pantalla y el panel. Si prefieres otro, es renombrar un archivo y dos importaciones.
2. **Las vistas no formatean; el módulo sí.** Las cifras llegan al HTML ya escritas con `formatear_numero` y `formatear_mib` (punto de miles, coma decimal): evita un filtro nuevo y mantiene una sola forma de escribir los números. Costo: las pruebas comprueban texto.
3. **`localize off` en los SVG.** Con `LANGUAGE_CODE` español, Django escribiría `12,5` en un atributo SVG y lo rompería; los números se escriben con punto dentro del bloque.
4. **Barras desde 0.** Con un eje que no parte de 0 las barras mentirían; el precio es que un crecimiento de centésimas casi no se ve en el dibujo. Por eso el KPI y la tabla llevan el cambio en cifras.
5. **El cambio del mes compara con el mes calendario anterior al de la última fila.** Si ese mes no tiene filas: «Sin datos», aunque haya meses más antiguos (no invento una comparación de dos meses).
6. **La lectura de `HistorialBD` tiene ventana de 400 días.** Si la última fila fuera más vieja que eso, la pantalla diría «Todavía no hay registros». Es un límite aceptado: significaría que la mantención lleva más de un año sin correr.
7. **Sin estilos en línea.** Los anchos y alturas van como atributos SVG (`width`, `height`), no como `style=""`: la 08-08 endurecerá la política de contenido y no debería romper esta pantalla.
8. **Nivel del disco con la palabra y el ícono además del color** (`Normal`/`Atención`/`Crítico`, `check_circle`/`warning`/`error`).
9. **No capturo excepciones inesperadas de `medir_disco`** (P7): lo esperado vuelve «incompleta»; un error de programa da 500 con traza (regla 8.4).
10. **`HistorialBD` queda importada en `views.py` aunque ya no la use esa vista.** Otras partes del archivo pueden usarla y no quise ampliar el cambio; la limpieza de imports es de la Épica 07.
11. **Una prueba prevista no se escribió tal cual:** la iteración decía que A8 «fija el desfase de E2 (29 atrás)». Con el rediseño ya no existe el cálculo «30 registros atrás»; lo fijan A8 bis a quinquies (el cierre del mes anterior, el cambio en MiB y en %, y los casos sin datos).

## Revisión de pantallas con Playwright MCP

**Cómo (y desviaciones, para que se sepan):**

- Servidor de pruebas en `127.0.0.1:8001` con la base inventada `manzagrafica_e2e`, con el comando de `AGENTS.md`, **más un módulo de ajustes fuera del repositorio** (scratchpad) que solo cambia `BASE_DIR` hacia una carpeta temporal con dos respaldos ficticios de pocos bytes: así la pantalla **nunca leyó el `backups/` del repositorio**.
- Datos: 34 filas ficticias de `HistorialBD` (seis cierres mensuales y 28 días, con cuatro huecos) cargadas con `loaddata` desde un JSON generado en el scratchpad; un **superusuario temporal** (`pw_revision_tmp`), porque el usuario de pruebas E2E **no es superusuario** (con él, la pantalla da una redirección sin fin al acceso: es el comportamiento correcto). Entré con una `next=` a esta pantalla para **no abrir el panel** (`/`), que correría la mantención.
- **Al terminar:** servidor apagado (`curl` responde `000`), 34 filas y el usuario temporal **borrados** de la base inventada (quedaron las 2 filas que ya tenía), navegador cerrado y capturas fuera del repositorio. **No copio capturas ni contenido de `.playwright-mcp/`** (`AGENTS.md`).
- **Lo que no se pudo hacer:** una prueba de mover los respaldos para ver la alerta con datos reales fue bloqueada por una regla de denegación del entorno; **no la rodeé**. La alerta (y los niveles amarillo y rojo del disco) se vieron **inyectando en la página las mismas clases** que genera la plantilla, no con datos reales; la lógica la prueban A3 y A13.

**360 × 800 (con una salvedad grande):** a ese ancho, **el menú lateral no se oculta** (`aside` fijo de 256 px y `main` con `ml-64`): el contenido queda con ≈ 100 px y se corta. Es el defecto **ya registrado el 2026-11-28** («Panel a 360 px: el menú lateral no se oculta», sin número AUD) y **no es de esta pantalla**. Para evaluar mi contenido a 360 px oculté el menú y quité el margen **solo en el navegador** (sin tocar código); con eso, `scrollWidth` = `clientWidth` (**sin desborde horizontal**) y todo se lee. Lo que digo del ancho 360 vale **bajo ese supuesto**.

| Vista | Modo | Resultado [medido en el navegador] |
| :---- | :--- | :--------------------------------- |
| 360 px (menú oculto) | claro | Todo legible; las tarjetas se apilan; el gráfico cabe (etiquetas de 3 letras y el año bajo la primera barra y enero); tablas con desplazamiento propio si hiciera falta; sin desborde |
| 360 px (menú oculto) | oscuro | Igual; la alerta roja, la insignia verde y las barras se leen |
| 1280 px | claro | Cuadrícula de dos columnas; el disco ocupa el ancho; el gráfico se centra a 576 px de ancho máximo |
| 1280 px | oscuro | Igual; el mes parcial lleva borde discontinuo visible (en oscuro solo ese; los demás sin borde) |
| Niveles | ambos | Amarillo y rojo vistos con las clases reales de la plantilla |
| Foco | oscuro | Medido: el enlace «Ver los respaldos del servidor» recibe `:focus-visible` con contorno **sólido de 2 px `rgb(251, 191, 36)`** (`primary`); en claro, `slate-900` |
| Consola | — | 0 errores; 1 advertencia (la del `cdn.tailwindcss.com` que ya cubre la 08-05) |

**Un hallazgo de la revisión (corregido):** al principio la barra del disco ocupaba solo 267 px de 910 a 1280 px (el SVG conservaba la proporción). Se arregló con `preserveAspectRatio="none"` y `vector-effect="non-scaling-stroke"`; medido después: el SVG mide 910 px y el relleno 347,8 px (38,2 %).

### Contraste (WCAG 2.2 AA) de cada combinación nueva

Calculado con la fórmula de luminancia relativa en un script (scratchpad, fuera del repositorio). Texto: mínimo 4,5:1; gráficos y foco: 3:1. Los colores son los de `DESIGN.md` y la paleta de Tailwind.

| Combinación | Razón | Resultado |
| :---------- | ----: | :-------- |
| Texto principal claro, slate-900 / blanco | 17,85 | cumple |
| Texto de apoyo claro, slate-500 / blanco | 4,76 | cumple |
| Texto principal oscuro, slate-100 / `card-dark` | 16,36 | cumple |
| Texto de apoyo oscuro, slate-400 / `card-dark` | 6,99 | cumple |
| Insignia normal, claro: green-900 / green-50 | 8,70 | cumple |
| Insignia atención, claro: yellow-900 / yellow-50 | 8,38 | cumple |
| Insignia crítico y alerta de respaldo, claro: red-900 / red-50 | 9,16 | cumple |
| Insignia normal, oscuro: green-300 / green-900 al 30 % | 10,92 | cumple |
| Insignia atención, oscuro: yellow-300 / yellow-900 al 30 % | 11,49 | cumple |
| Insignia crítico y alerta, oscuro: red-300 / red-900 al 30 % | 8,45 | cumple |
| Barra de uso normal, claro: green-600 / blanco | 3,30 | cumple (3:1) |
| Barra de uso crítico, claro: red-600 / blanco | 4,83 | cumple |
| Barra de uso, oscuro: green-400, yellow-400, red-400 / `card-dark` | 10,29; 11,71; 6,48 | cumple |
| Barra de uso atención, claro: yellow-600 / blanco | **2,94** | **no cumple por sí sola** |
| Barra del gráfico mensual, claro: yellow-600 / blanco | **2,94** | **no cumple por sí sola** |
| Barra del gráfico mensual, oscuro: `primary` / `card-dark` | 10,74 | cumple |
| Pista de la barra de uso, claro: slate-400 / blanco | **2,56** | **no cumple por sí sola** |
| Foco, claro: slate-900 / blanco; oscuro: `primary` / `card-dark` | 17,85; 10,74 | cumple (en oscuro medí el contorno real; en claro es el nominal por las clases, no lo medí en el navegador) |

**Cómo se resolvieron los tres «no cumple»:** las barras amarillas y la pista llevan un **borde** (`stroke="currentColor"`): `yellow-900` o `slate-700` en las barras (sobre blanco: > 8:1) y `slate-500` en la pista (4,76:1), de modo que el límite de cada gráfico sí tiene contraste suficiente (WCAG 1.4.11). En modo oscuro el borde es transparente salvo en el mes parcial. **Lo que no medí:** el contraste real de la pantalla ya renderizada (usé los valores nominales de la paleta); y el borde discontinuo del mes parcial en claro es `yellow-900` sobre el relleno al 65 %, que no calculé por separado. Además, ninguna información depende solo del color: el nivel lleva palabra e ícono, el mes parcial lleva «(parcial)» y la tabla repite el gráfico.

## Pruebas

- **Nuevas:** 49 en `test_pantalla_bd.py` + 1 en `test_acceso.py` = **50**. Cubren A1 a A18 (con variantes bis, ter, quater), la función única y las constantes.
- **Suite completa [medido]:** **822 pruebas, `OK (skipped=1)`** en 1.046 s (las 772 de la línea base más las 50 nuevas; ninguna existente en rojo). Antes: 772 `OK`; después: 822 `OK`.
- `python manage.py check`: sin problemas. `python manage.py makemigrations --check --dry-run`: `No changes detected` [medido].

## Migraciones

Ninguna.

## El umbral de tiempo de la medición en la petición

**Sigue abierto hasta el día 0** (D7; `PENDIENTE_DESARROLLADOR`). La pantalla muestra «Medido en X s» (los segundos de la medición) y el desarrollador lee el tiempo total en la pestaña Red, cinco aperturas; propuesta 1,0 s. Aquí **no** se midió: en el entorno de pruebas la medición dura milésimas porque la carpeta es ficticia y de pocos archivos (0,000 a 0,001 s), lo que **no dice nada** de producción. La escalera si falla está en la iteración.

## Avisos

1. **Menú lateral a 360 px (preexistente):** impide revisar cualquier pantalla a ese ancho sin ocultarlo. Ya está en el registro (2026-11-28) y no lo toqué.
2. **El usuario de pruebas E2E no es superusuario:** para revisar las pantallas de la base hace falta uno. Lo resolví con uno temporal ya borrado; conviene dejar escrito en `pruebas.md` cómo se revisa esta pantalla (lo propongo, no lo hice: es del bloque de documentación de la tanda 3).
3. **El hook `bloquear_lectura_env.py` bloqueó tres comandos míos** por «leer variables de entorno» (dos versiones de un guion de siembra y un `shell -c` de limpieza) aunque ninguno leía `.env` ni el entorno; no sé qué patrón lo activó (mis guiones mencionaban `DB_NAME`, `DATABASES` y `DATABASE_URL` en un comentario y en una comprobación). Reescribí los guiones sin esas menciones, sin leer nada del entorno, y no rodeé la regla. Aparte, una regla de denegación del entorno bloqueó un `mv` de respaldos ficticios. Lo anoto por si el desarrollador quiere afinar el hook.
4. **La pantalla del panel (`/`) no se abrió en el navegador** (correría la mantención, que escribe y ejecuta `mysqldump`): la tarjeta se verifica con A1 bis y A17, no a ojo.
5. **El contraste es nominal** (ver arriba).
6. **`DEBUG` activo en el servidor de pruebas** mostró el aviso reforzado, lo que confirma esa rama; la rama sin `DEBUG` la cubre A12.
7. **Producción tiene un solo usuario, superusuario:** no lo usé como dato en documentos ni pruebas; las pruebas crean los suyos.
8. **Un día sin fila no es un fallo, y la fila no prueba que la purga y el respaldo hayan terminado** (se dice en pantalla). La purga sigue sin señal visible (propuesta en el registro).

## Qué no pude ver

- Producción y la réplica: cómo se ve la pantalla con datos reales, cuánto tarda la petición y cuánto el disco.
- El contraste real renderizado (solo el nominal).
- La alerta y los niveles amarillo y rojo con datos reales (solo con clases inyectadas).
- El panel (`/`) en el navegador.
- A 360 px: el menú lateral tal como está (no evaluable).
- `.env` (no lo leí).

## Pendiente

- **Desarrollador:** commit del bloque A, revisión de la pantalla contra la réplica (datos reales) en escritorio y a 360 px, y los textos de `AGENTS.md` y del plan de la bitácora de redacción.
- **Tanda 3:** bloque C (lista y descarga), documentación operativa (incluida la nota de cómo revisar esta pantalla con Playwright), `evidencia-06-04` y cierre. El umbral de tiempo se fija el día 0.

## Commit sugerido

`Épica 6 - Iteración 06-04: rediseña las estadísticas de la base (disco, último respaldo por nombre, mantención y crecimiento mensual) con 50 pruebas escritas antes (bloque A).`
