# Bitácora · 06-04 · Tanda 3 · Bloque C (lista de respaldos con descarga) (2026-12-06)

- **Fecha:** 2026-12-06 (hora de Chile)
- **Agente:** Claude Code (Sonnet 5.5)
- **Estado final:** bloque C **hecho en local**, sin commit, etiqueta ni despliegue. La iteración 06-04 sigue `Pendiente` (**tanda 3 hecha en local**). **No es el cierre:** faltan los commits de los tres bloques, la documentación operativa (`respaldo.md`, `mantencion-diaria.md`, `despliegue.md`), `evidencia-06-04`, el ensayo de B en la réplica, la revisión con datos reales y el despliegue.
- **Alcance:** la lista de `respaldar_bd`, la descarga y los patrones de nombre. **No** se tocaron `estadisticas_bd`, el panel, `base_datos.py` ni `contar_duplicados`. Sin migración, sin tipos de evento, sin cambios en `AGENTS.md`, `plan-de-trabajo.md` ni `DESIGN.md`. No ejecuté docker, `mysql` ni `mysqldump`; no abrí `backups/` (pruebas y revisión visual con carpetas temporales). Nada en producción.
- **Origen de los datos:** [código], [documento], [medido] (lo que ejecuté en esta tanda y vi la salida), [consola] (lo que pegó el desarrollador en documentos anteriores) e [inferido]. [Iteración](../../10_epicas/epica-06-mantencion-respaldos/iteracion-06-04-rediseno-del-modulo-de-base-de-datos.md).

## Qué se hizo

| Archivo | Cambio |
| :------ | :----- |
| `pedidos/tests/test_respaldos_descarga.py` | **Nuevo, escrito primero.** 52 pruebas: C1 a C18, los patrones de nombre y los límites del origen |
| `pedidos/tests/test_acceso.py` | 1 prueba nueva (usuario común y anónimo no descargan, con `respaldo_` y `emergencia_`); el inventario pasa de 40 a 41 rutas y `ARGUMENTOS` suma `nombre` |
| `pedidos/utils.py` | `_NOMBRE_DE_RESPALDO` con `re.ASCII` y `fullmatch`; patrón aparte `_NOMBRE_DESCARGABLE` (`respaldo_` o `emergencia_`); `momento_descargable()` |
| `pedidos/views.py` | `filas_de_respaldos` (fecha del nombre, tamaño, origen con **una** consulta, rotación con `clasificar_respaldos`); `respaldar_bd` la usa; vista nueva `descargar_respaldo_bd` |
| `pedidos/urls.py` | Ruta `base_datos/respaldar_bd/descargar/<str:nombre>/` (`descargar_respaldo_bd`) |
| `pedidos/templates/pedidos/respaldar_bd.html` | Tabla con columnas Archivo, Fecha del respaldo, Tamaño, Origen, Rotación y Descarga; pie nuevo |

Código tocado, además de las pruebas: **5 archivos**, ninguno de configuración. `git status` al terminar: esos más el archivo de pruebas nuevo y los documentos de esta bitácora y del registro. La tanda 3 no editó `AGENTS.md`, `DESIGN.md`, `README.md` ni `_planificacion/README.md`.

## Orden de trabajo (regla 15)

1. **Línea base [medido]:** `python manage.py test pedidos` → **822 pruebas, `OK (skipped=1)`**, 727 s.
2. **Consultas «antes» [medido]:** la prueba C13, escrita primero, falló con `6 != 7`: `respaldar_bd` hacía **6 consultas = 2 de sesión y usuario + 4 `COUNT`**.
3. **Pruebas primero [medido]:** con el código viejo, `test_respaldos_descarga.py` + `test_acceso.py` (68 pruebas) dieron **29 fallos y 183 errores** (cuentan subpruebas). Por motivo:
   - **Fallan por el comportamiento viejo:** C1 (orden por fecha de modificación y «últimos 5»), C2 (sin origen), C3 (sin columna «Rotación»), C13 (`6 != 7`) y el patrón viejo de la rotación, que **acepta `…sql\n` y los dígitos de otro alfabeto** (`R12`; las tres subpruebas de la 06-03 fallan).
   - **Fallan porque no existe lo que prueban:** C4, C5, C6 (la parte de la vista), C7 a C12, C14 a C17 (`AttributeError`: no existen `views.descargar_respaldo_bd`, `views.listar_respaldos` ni `utils.momento_descargable`; `NoReverseMatch` para la ruta). **Reserva honesta:** estas fallan por «no existe», no por un comportamiento viejo equivocado; la forma de la prueba es la que importa y la muestran las mutaciones de abajo.
   - **Pasan con el código viejo:** la primera prueba de C18 (`listar_respaldos` entrega el `emergencia_` y `clasificar_respaldos` lo ignora: fija lo que **no** debe cambiar) y las pruebas de patrón que ya eran correctas (fecha y hora imposibles). La segunda de C18 (descargar no mueve el archivo) necesita la ruta nueva y falla por eso.
4. **Implementación [medido]:** la primera corrida del código nuevo dejó 76 fallos, **todos de mi comparación**: el 404 es una página completa con token CSRF que cambia en cada petición. Se arregló la prueba (se normaliza el token), no la vista.
5. **Mutaciones [medido]:** quité la guarda del patrón → **76 fallos y 1 error**; quité la guarda del listado → **1 fallo y 2 errores**. Cada guarda tiene pruebas que la necesitan solas. No probé mutaciones del orden ni de las cabeceras.
6. **Suite completa [medido]:** **875 pruebas, `OK (skipped=2)`**, 883 s. 822 de la línea base más 53 nuevas; ninguna existente en rojo.
7. `python manage.py check`: sin problemas. `python manage.py makemigrations --check --dry-run`: `No changes detected` [medido].

## Consultas antes y después (regla 8.12)

| Pantalla | Antes | Después | Meta |
| :------- | :---- | :------ | :--- |
| `respaldar_bd`, consultas propias | **4** (6 con sesión y usuario) | **5** (7 con sesión y usuario) | 4 a 5: **cumplida** |

Lo fijan C13 (7 en total, igual con 1 y con 9 archivos) y C2 (exactamente una consulta a `pedidos_registroevento`, con 1 y con 8 archivos). La descarga hace **0 consultas propias**: solo la sesión y el usuario. La lista no escribe nada (C13 bis).

## Qué hace (P8, P9, P10 y D5)

- **Lista:** primero los `respaldo_…` por la fecha **del nombre** (más reciente primero), después los `emergencia_…` y al final lo que no es respaldo. Se listan solo los `.sql` (el `.gitkeep` no aparece, como antes). Fecha `dd-mm-aaaa HH:MM` del nombre; tamaño con `formatear_mib`.
- **Rotación:** lo decide `clasificar_respaldos`, sin lógica nueva. «Cajón 1», «Protegido por el corte del dd-mm-aaaa [y N cortes más]», «Se borraría en la próxima rotación» o «Fuera de la rotación»; los `emergencia_`: «Fuera de los cajones: se conserva solo el último». Un archivo en los dos cajones dice las dos cosas.
- **Origen:** **una** consulta a `RegistroEvento` (`respaldo_generado`, últimos 400 días, más reciente primero) y se busca el nombre dentro de cada `resumen`. Sin usuario → «Mantención diaria»; con usuario → «Manual»; sin evento → «Sin registro de origen»; `emergencia_` → «Previo a una restauración» (por el nombre, sin evento).
- **Descarga:** `login_required`, `es_superusuario` y `require_safe` (GET y HEAD). Guarda 1: `momento_descargable` (ASCII, `fullmatch`, fecha y hora reales, `respaldo_` o `emergencia_`). Guarda 2: el nombre debe estar en `listar_respaldos`, y la ruta se arma con el nombre **del listado**. Todo fallo (incluido `FileNotFoundError` al abrir) lanza el mismo `Http404`. `FileResponse(attachment)`, `Cache-Control: no-store` y una línea `INFO` (nombre y `extra={'request': request}`) solo cuando la descarga sale. No escribe nada, no registra evento.
- **Generar** sigue siendo un formulario POST con CSRF (C12).
- **Pie:** ya no dice «últimos 5». Explica los cajones con las constantes reales (`RESPALDOS_RECIENTES`, `DIAS_DE_PROTECCION`), dice que la fecha es la del nombre, que la aplicación **no valida el contenido** y remite a `scripts/verificar_respaldo.py` y a `docs/operacion/respaldo.md`.

## Decisiones mías (con su porqué)

1. **La lógica de la lista vive en `views.py` (`filas_de_respaldos`), no en `base_datos.py`.** Me pediste no tocar `base_datos.py`; el costo es una vista más larga. Moverla es mover tres funciones y un import.
2. **«Y N cortes más».** Con la secuencia real del 01 al 04-12, el primer respaldo del 01-12 protege **seis** cortes a la vez; listarlos todos es ilegible. Se muestra el más reciente y cuántos más cubre.
3. **El nombre dentro del resumen es un `in`.** Es lo que dice P9 y es simple. Un nombre es de largo fijo y termina en `.sql`, así que uno no puede ser parte de otro; una prueba (C2) fija que un evento de otro nombre o de otro tipo no contamina.
4. **Los no reconocidos** (`medicion_…sql`, `respaldo_31-02-…sql`): sin fecha, origen «—», «Fuera de la rotación» y «No se descarga». Es lo que decidí; P8 solo dice que van al final.
5. **Solo `FileNotFoundError` se convierte en 404.** Un `PermissionError` es un fallo real del servidor y debe verse como 500 con traza (regla 8.4). Un directorio que reemplaza al archivo entre el listado y la apertura daría `IsADirectoryError`/500: es una carrera casi imposible y no la cubrí.
6. **`content_type='application/octet-stream'` explícito.** El navegador nunca interpreta el volcado; `generar_respaldo_bd` no lo hace y no lo toqué.
7. **`@require_safe` va después del permiso.** Un anónimo que hace POST recibe el 302 al acceso (como en `generar_respaldo_bd`) y no un 405 que revele la ruta; el superusuario recibe 405.
8. **El INFO solo con descarga exitosa.** Un nombre rechazado ya deja el 404 de Django; no agregué una línea por intento (`assertNoLogs` lo fija). Si quieres rastrear los rechazos, es una línea `WARNING` más.
9. **El enlace de descarga se repite en la primera celda, solo a menos de 768 px** (`md:hidden`; el de la columna se oculta ahí). A 360 px la columna «Descarga» quedaba fuera de la vista y el botón principal era invisible sin deslizar. En el DOM hay dos `<a>` por fila, pero solo uno es visible y accesible a la vez.
10. **Las pruebas pasan por el cliente y también llaman a la vista directo** (`RequestFactory` con el listado forzado y `open` que explota). Así la guarda del patrón se prueba **sola**, aunque el resolvedor de rutas ya rechace los nombres con `/`.
11. **53 pruebas en lugar de las 48 de la iteración:** B y A ya estaban; C1 a C18 se dividieron en subpruebas por caso y se agregaron los patrones de nombre y los límites (b) y (c) del origen. No se quitó ninguna.
12. **`datetime` sigue importado en `views.py`:** otras vistas lo usan.

## Revisión de pantallas con Playwright MCP

**Cómo (y desviaciones):** servidor de pruebas en `127.0.0.1:8001` con la base inventada `manzagrafica_e2e`, **más un módulo de ajustes fuera del repositorio** (scratchpad) que solo cambia `BASE_DIR` hacia una carpeta temporal con 10 archivos ficticios (8 `respaldo_`, 1 `emergencia_`, 1 `medicion_`, de 1 a 7 KB). Un **superusuario temporal** (`pw_revision_tmp`) y dos eventos de origen ficticios; el usuario de pruebas E2E no es superusuario. Entré con `next=/base_datos/respaldar_bd/`: **no abrí el panel** (`/`). Como el servidor corre sin recarga, reinicié el servidor tres veces para ver los cambios de plantilla (cada reinicio, comprobado apagado con `curl`).

**Al terminar:** servidor apagado (`curl` responde `000`), el usuario y los dos eventos **borrados** de la base inventada, navegador cerrado, nada copiado desde `.playwright-mcp/`. La carpeta temporal con los archivos ficticios queda en el scratchpad, fuera del repositorio.

| Vista | Modo | Resultado [medido en el navegador] |
| :---- | :--- | :--------------------------------- |
| 1280 px | claro | Seis columnas sin desborde (tabla 973 px en un contenedor de 960 px, sin barra); fecha y tamaño en una línea; insignias con texto e ícono; la fila `emergencia_` lleva la etiqueta «Emergencia» y la descarga; `medicion_` dice «No se descarga» |
| 1280 px | oscuro | Igual; insignias verde, amarilla y gris legibles |
| 360 px (menú oculto) | oscuro y claro | Sin desborde de la página; la tabla se desliza dentro de su contenedor (957 px de contenido en 294 px visibles); el botón «Descargar» aparece bajo cada nombre (9 enlaces visibles de 18 en el DOM); el aviso «Desliza la tabla…» es visible |
| Foco | claro y oscuro | Medido: el enlace «Descargar» recibe `:focus-visible` con contorno sólido de 2 px: `rgb(15, 23, 42)` (slate-900) en claro y `rgb(251, 191, 36)` (`primary`) en oscuro |
| Consola | — | 0 errores y 1 advertencia (la de `cdn.tailwindcss.com`, que cubre la 08-05) en la navegación normal; 4 errores de red **provocados a propósito** (los 404 y el 403 de las pruebas de abajo) |
| Descarga real | — | `fetch` desde la página: `respaldo_04-12-…` → **200**, `attachment; filename="…"`, `Cache-Control: no-store`, `application/octet-stream`, **6.600 bytes** (son los que sembré); `emergencia_02-12-…` → **200**; `respaldo_31-02-…` → **404**; `medicion_…` → **404**; `..%2F..%2Fmanage.py` → **404**; POST → **403** (lo corta el CSRF antes que la vista) |

**A 360 px el menú lateral no se oculta** (`aside` fijo de 256 px y `main` con `ml-64`: el contenido queda con 104 px). Es el defecto preexistente ya registrado el 2026-11-28; no lo toqué y para evaluar mi contenido oculté el menú **solo en el navegador**. Lo que digo de 360 px vale bajo ese supuesto.

### Contraste (WCAG 2.2 AA) de cada combinación nueva

Calculado con la fórmula de luminancia relativa en un script (scratchpad). Texto: mínimo 4,5:1; bordes y foco: 3:1. Los colores oscuros de fondo salen de lo medido en el navegador (`card-dark` = `rgb(23, 23, 23)`, `neutral-800` = `rgb(38, 38, 38)`).

| Combinación | Razón | Resultado |
| :---------- | ----: | :-------- |
| Cajón/Protegido, claro: green-900 / green-50 | 8,70 | cumple |
| «Se borraría», claro: yellow-900 / yellow-50 | 8,38 | cumple |
| «Fuera de…», claro: slate-800 / slate-100 | 13,35 | cumple |
| Etiqueta «Emergencia», claro: red-900 / red-50 (antes red-700) | 9,16 | cumple |
| Cajón/Protegido, oscuro: green-300 / green-900 al 30 % | 10,92 | cumple |
| «Se borraría», oscuro: yellow-300 / yellow-900 al 30 % | 11,48 | cumple |
| «Fuera de…», oscuro: slate-200 / neutral-800 | 12,28 | cumple |
| Etiqueta «Emergencia», oscuro: red-300 / red-900 al 30 % | 8,45 | cumple |
| Texto de celda, claro: slate-600 / blanco | 7,58 | cumple |
| Texto de celda, oscuro: slate-400 / card-dark | 6,99 | cumple |
| «No se descarga», claro: slate-500 / blanco | 4,76 | cumple |
| Cabecera, claro: slate-500 / slate-50 | 4,55 | cumple (por poco) |
| Pie, claro: slate-600 / slate-50 | 7,24 | cumple |
| Pie, oscuro: slate-400 / card-dark | 6,99 | cumple |
| Botón, texto claro: slate-900 / blanco; oscuro: slate-100 / neutral-800 | 17,85; 13,81 | cumple |
| Borde del botón, claro: slate-500 / blanco; oscuro: slate-400 / card-dark | 4,76; 6,99 | cumple (3:1) |
| Foco, claro: slate-900 / blanco; oscuro: `primary` / card-dark | 17,85; 10,74 | cumple (3:1) |
| Aviso a 360 px: slate-600 / blanco | 7,58 | cumple |

**Lo que no medí:** el contraste real del render (usé los valores de la paleta y los colores calculados que leí del navegador); el contraste con el `hover` de las filas; ni el de las tarjetas de métricas de arriba (no las toqué).

## Pruebas

- **Nuevas:** 52 en `test_respaldos_descarga.py` + 1 en `test_acceso.py` = **53**. C1 a C18 (con sus variantes), los patrones de nombre (también `_NOMBRE_DE_RESPALDO`) y el acceso.
- **Suite completa:** antes 822 `OK (skipped=1)`; después **875 `OK (skipped=2)`**. La segunda omitida es la de C8 (enlace simbólico con nombre válido), que no puede crearse en Windows sin privilegios, como la de la 06-03. **El caso del enlace simbólico no se ejecutó en esta máquina.**
- Las pruebas de la 04-04, de la 06-03 y de la 04-01 (`test_restauracion_endurecida`, `test_rotacion_respaldos`, `test_mutaciones_post`) siguen en verde sin cambios.

## Migraciones

Ninguna.

## Riesgos de entregar volcados (RDA-002), con lo que hizo esta tanda

1. **Una sesión de superusuario baja todos los volcados, incluidos los viejos** (pueden contener datos ya borrados) [inferido]. Mitigación: solo superusuario; pero un robo de sesión basta. Sin cambio.
2. **No queda rastro de quién descargó.** D3 y RDA-008 cierran los eventos; solo hay la línea `INFO`, que no es prueba fiable (RDA-026). Un evento «respaldo descargado» es otra decisión (migración Clase 1); ya está como propuesta en el registro.
3. **El archivo cae en `Descargas`.** El pie y el protocolo de `respaldo.md` lo dicen; la documentación operativa de esta regla queda para el cierre.
4. **No sé cuántos superusuarios hay** [no consta]. El día 0 el desarrollador confirma el número (sin nombres).
5. **Un solo worker:** una descarga lenta lo retiene mientras dura. En la revisión local la respuesta es de 6,6 KB y no dice nada de una conexión lenta con un volcado de ≈ 1,6 MB. El tiempo se mide el día 0.
6. **Cabeceras:** `no-store` está probado y visto (C4 y el `fetch`). **No sé qué cabeceras de seguridad emite hoy producción** (HSTS, `X-Frame-Options`; el registro dice que no constaban el 2026-11-27); `application/octet-stream` evita que el navegador interprete el archivo.

**Un séptimo punto, que vi y no estaba en la lista [inferido]:** `open` sigue enlaces simbólicos. Entre el listado y la apertura, alguien con escritura en `backups/` podría reemplazar un archivo por un enlace. Quien puede hacerlo ya puede leer los volcados, así que el riesgo **nuevo** es mínimo; endurecerlo (`O_NOFOLLOW`) no existe en Windows y no se puede probar aquí. No lo hice.

## Avisos

1. **El hallazgo del bucle de redirecciones** (usuario autenticado no superusuario) quedó registrado en `registro-pendientes.md`, sección 4, **sin corregir**. La descarga lo hereda (usa los mismos decoradores); hoy no afecta porque producción tiene un solo usuario, superusuario.
2. **El POST de la descarga da 403 en el navegador** porque el CSRF actúa antes que `require_safe`; la prueba con el cliente de Django (que no aplica CSRF por defecto) da 405. Es coherente, pero la respuesta depende de si el CSRF está activo.
3. **Dos `<a>` por fila en el DOM** (uno solo visible según el ancho). Si una herramienta cuenta enlaces por fila, verá dos.
4. **La nota de la tanda 2 se cumple:** `pruebas.md` aún no dice cómo revisar estas pantallas con un superusuario temporal. Sigue pendiente para el cierre.
5. **«Se borraría en la próxima rotación» es una vista previa con los archivos de hoy.** Al generar un respaldo nuevo, el más antiguo del cajón 1 también sale de la rotación; el pie lo dice, la insignia no.
6. **Los hooks `bloquear_lectura_env.py` y `bloquear_comandos_fragiles.py` bloquearon dos comandos míos** (un `grep` con `.*` y un heredoc de Python) sin que leyeran `.env`; los reescribí sin esos patrones, sin rodear la regla.

## Qué no pude ver

- Producción y la réplica: cómo se ve la lista con los respaldos reales (≈ 1,6 MB, nombres reales), el tiempo de una descarga real y las cabeceras de producción.
- El enlace simbólico con nombre válido (omitida en Windows).
- El panel (`/`) en el navegador (no hice cambios allí).
- El contraste real renderizado (solo el nominal y los colores computados leídos).
- A 360 px: el menú lateral tal como está (no evaluable).
- `.env` (no lo leí).

## Pendiente

- **Desarrollador:** commit del bloque C (y de los bloques B y A), revisión de la lista contra la réplica en escritorio y a 360 px, y los textos pendientes de `AGENTS.md` y del plan.
- **Cierre (otra tanda):** documentación operativa, `evidencia-06-04`, etiqueta y despliegue.

## Commit sugerido

`Épica 6 - Iteración 06-04: agrega la lista de respaldos con origen y rotación y la descarga de respaldo_ y emergencia_ con doble guarda, 53 pruebas escritas antes (bloque C).` (177 caracteres, contados).
