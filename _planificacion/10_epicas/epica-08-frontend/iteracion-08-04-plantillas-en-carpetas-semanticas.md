# Iteración 08-04 · Plantillas en carpetas semánticas

- **Estado:** **Terminada (2026-12-22)**, tras el día 0 de `v8.3-plantillas-carpetas` ([evidencia 08-04](evidencia-08-frontend/evidencia-08-04.md), [bitácora de cierre](../../99_bitacora/epica-08-frontend/bitacora-08-04-cierre.md)). ~~**En revisión**~~ (ejecutada en local el 2026-12-22, ~~sin commit, etiqueta ni despliegue~~; [bitácora de ejecución](../../99_bitacora/epica-08-frontend/bitacora-08-04-ejecucion.md)). El desarrollador aprobó el inicio, dio la consulta previa («Eliminar o mover archivos»), confirmó S1 a S8 y resolvió D1 a D6 el 2026-12-19 con las opciones recomendadas (D1 A, D2 A, D3 A, D4 A, D5 A y D6 A); el apartado «Decisiones» conserva el análisis como se redactó. ~~**Pendiente** (redactada el 2026-12-19; solo documentos, sin ejecutar).~~
- **Épica:** 08 · Frontend ([definición](definicion-epica-08.md), alcance 4). Es la **cuarta** iteración de la épica; la 08-01, la 08-02 y la 08-03 ya están `Terminadas`.
- **Fase del plan:** nueva en la reorganización del 2026-10-27 (RDA-014): no viene de una subfase del plan original.
- **Hallazgos que cierra:** ninguno. **Cumple**, al terminar, el criterio de término de la épica «`pedidos/templates/pedidos/` organizado por dominio» (`definicion-epica-08.md:100`).
- **Clase de migración:** ninguna. No se crea, edita ni aplica una migración.
- **Requiere respaldo previo al despliegue:** **no** (ver «Respaldo previo»). No cambia el esquema ni los datos.
- **Depende de:** 08-03 (`Terminada`, desplegada como `v8.2-parciales-plantilla`: dejó `base.html`, `login.html` y los parciales en `templates/`, que **no** se mueven aquí).
- **La esperan:** 08-05 (el barrido de clases de Tailwind debe recorrer subcarpetas: ver «Avisos para la 08-05»), 08-06 a 08-08 (editan plantillas), la Épica 15 y el cotizador (10-03), que citan archivos **por nombre** (por eso D2 recomienda conservar los nombres) y las Épicas 09 a 12 (sus pantallas nuevas nacen en una carpeta de dominio).
- **Etiqueta:** `v8.3-plantillas-carpetas` (propuesta; se decide en D4). Partida y retroceso: `v8.2-parciales-plantilla`.
- **Redactada:** 2026-12-19 ([bitácora de redacción](../../99_bitacora/epica-08-frontend/bitacora-08-04-redaccion.md)). **Base de las lecturas:** `main`, commit `d93b7b4`, árbol limpio.

## Objetivo

Que las 29 plantillas de pantalla que hoy están **todas juntas** en `pedidos/templates/pedidos/` queden ordenadas en una carpeta por dominio (pedidos, clientes, cotizaciones, productos, pagos, base de datos, estadísticas, Trabajo Semanal, panel y PDF), con el **nombre** de cada plantilla actualizado en las vistas, en las pruebas y en el único script que la nombra, **sin cambiar una sola línea del contenido de ninguna plantilla** y sin que ninguna pantalla cambie su aspecto ni su comportamiento. Es refactorización pura: se cambia **dónde vive** cada archivo y **cómo se le llama**.

Para quien llega sin contexto: hoy la carpeta mezcla cinco pantallas de pedidos, tres de clientes, cinco de cotizaciones, cuatro de productos, cuatro de pagos, tres de base de datos, dos de estadísticas, Trabajo Semanal, el panel y la plantilla del PDF. Con cada épica nueva (09 a 12) la lista crece, y encontrar «la pantalla de X» obliga a leer nombres. Pero el riesgo de este cambio no está en el contenido: está en **los nombres**. Una vista que pide `pedidos/pago_list.html` cuando el archivo ya se llama `pedidos/pagos/pago_list.html` **no falla al arrancar ni al cargar el módulo**: falla recién cuando alguien abre esa pantalla (`TemplateDoesNotExist`, un error 500). Por eso esta iteración empieza por las pruebas y las guardias, y recién después mueve un archivo.

## Cómo se lee este documento

- **[verificado en documentos]:** lo leí en un archivo del repositorio (código, prueba o documento) el 2026-12-19, en `main`, commit `d93b7b4`; cito ruta y línea.
- **[consola]:** lo comprobé hoy ejecutando un script **de solo lectura**, guardado en mi carpeta temporal y no en el repositorio. Cito qué hice y qué salió.
- **[derivado]:** cálculo o deducción directa sobre algo verificado.
- **[inferido]:** deducción mía, razonada pero **no comprobada**. Digo cómo se comprueba.
- **[dicho]:** lo afirmó el desarrollador.
- **No verificado:** lo digo con esas palabras. No vi producción ni abrí el navegador: nada de esta redacción se midió en pantalla.
- Los nombres de pruebas, de carpetas y de la etiqueta son **propuestas**: se fijan al ejecutar. Los nombres de las carpetas son los de la definición de la épica, salvo donde D1 y D3 los discuten.

## Conceptos que necesitas

Siete ideas bastan para entender todo lo demás. Si ya conoces cómo Django busca plantillas, salta a «Qué pasa hoy».

1. **El cargador de plantillas busca por nombre, no por «ruta de archivo».** Cuando una vista dice `render(request, 'pedidos/pedido_list.html')`, Django recorre sus **carpetas de búsqueda** en orden y prueba `<carpeta>/pedidos/pedido_list.html` en cada una. Aquí son dos: primero `TEMPLATES['DIRS']` (la carpeta global `templates/`) y después la carpeta `templates/` de cada aplicación instalada (`APP_DIRS`) [verificado en documentos: `test_plantillas_y_estaticos.py:121-122` fija `DIRS == [BASE_DIR / 'templates']` y `APP_DIRS` verdadero; `PedidosApp/settings.py:144`]. El nombre es **un texto**: Python no lo valida al importar la vista.
2. **Namespacing por carpeta.** Todas las aplicaciones comparten **un solo espacio de nombres** de plantillas. Si dos aplicaciones tuvieran un `base.html`, ganaría la primera de la lista. Por eso la convención es `<aplicación>/templates/<aplicación>/archivo.html`: la carpeta interior `pedidos/` es el **apellido** que evita choques. Una subcarpeta de dominio agrega **un nivel más** al nombre: el archivo `pedidos/templates/pedidos/clientes/cliente_list.html` se llama `pedidos/clientes/cliente_list.html`. **La ruta en disco y el nombre son lo mismo**: mover el archivo cambia su nombre, y todo texto que lo cite debe cambiar en el mismo paso.
3. **Un nombre mal escrito falla al dibujar, no al compilar.** `{% include 'no_existe.html' %}` y `render(request, 'no_existe.html')` no dan error hasta que se **dibuja esa pantalla**, y entonces lanzan `TemplateDoesNotExist` (no se silencia: es un 500 en producción) [consola, ya comprobado en la 08-03 con Django 6.0.1]. Es el mismo problema que cubrieron las guardias G2 (`extends`) y G5 (`include`), pero **ninguna de las dos mira las vistas**: solo leen etiquetas dentro de las plantillas (E3).
4. **Qué cambia y qué no al mover una plantilla.** `{% extends 'base.html' %}` y `{% include 'partials/_nav.html' %}` usan nombres **contados desde la raíz de una carpeta de búsqueda**, no relativos a la carpeta del archivo. Por eso mover una plantilla de pantalla **no obliga a editarla** [verificado en documentos y consola: las 28 plantillas de pantalla que extienden dicen `{% extends 'base.html' %}`, sus 14 `{% include %}` apuntan a `partials/…` y **ninguna nombra a otra plantilla de `pedidos/`**]. Lo único que cambia son las **cadenas** que las piden desde fuera: vistas, pruebas y un script.
5. **El cargador guarda en memoria las plantillas ya leídas, y eso crea una ventana peligrosa en el despliegue.** Django 6.0.1, con `debug` apagado (como en producción), usa el cargador con caché: la primera vez que se dibuja una pantalla, la plantilla se lee del disco y queda en la memoria del proceso. Si entre el `git checkout` y el Reload los archivos cambian de carpeta, **el proceso viejo sigue sirviendo las pantallas que ya tenía en memoria y falla en las que no** [consola, 2026-12-19: en una carpeta temporal, el proceso cargó `pedidos/a.html`; se movieron `a.html` y `b.html` a una subcarpeta sin reiniciar; `a` se sirvió desde la memoria y `b` dio `TemplateDoesNotExist`]. La 08-03 tuvo 13 horas entre el checkout y el Reload sin errores **porque no cambió ningún nombre**; esta sí los cambia. La consecuencia está en el despliegue: checkout y Reload **seguidos** (riesgo 2).
6. **`git mv` y la detección de renombrados.** Git **no guarda «movimientos»**: guarda fotos del repositorio y, al comparar dos fotos, **deduce** que un archivo se movió si encuentra otro con contenido igual o muy parecido (por defecto, desde un 50 % de similitud). `git mv` es solo `mv` más `git add`. Mientras el contenido no cambie, la similitud es del **100 %**, el historial (`git log --follow`, `git blame`) acompaña al archivo y la revisión del commit muestra 29 renombrados y **cero líneas** cambiadas en plantillas [consola, repositorio descartable fuera del proyecto: con tres plantillas reales movidas con `git mv`, `git diff --cached -M --summary` mostró `rename … (100%)` las tres y `git log --follow` encontró los dos commits]. **Regla:** el movimiento no se mezcla con una edición del mismo archivo. En el mismo experimento, mover y reescribir mucho una plantilla chica bajó la similitud a 75 % (aún detectada, pero con menos margen: un archivo de 38 líneas con cambios mayores cae bajo el 50 % y se vería como «borrado + nuevo»).
7. **Una guardia que recorre carpetas puede pasar en vacío.** `Path.rglob('*.html')` recorre **todas las subcarpetas**; `Path.glob('*.html')` solo el **primer nivel**. Las guardias G1, G2 y G5 usan `_plantillas()` con `rglob` y por eso **ya cubren** las subcarpetas nuevas. **G10 no**: usa `glob('*.html')` sobre `pedidos/templates/pedidos/` (`test_plantillas_y_estaticos.py:277`). Después de mover, ese `glob` no encontraría **ningún archivo**, el `for` no iteraría y la guardia seguiría en verde **sin revisar nada**. Es la misma trampa de los «mínimos» de la 08-02 y la 08-03, y es la razón de la mutación M5.

## Qué pasa hoy (evidencia)

### E1. Inventario: 29 plantillas, no 28 [verificado en documentos y consola]

- `pedidos/templates/pedidos/` tiene **29** archivos `.html` (5.120 líneas en total [consola: `wc -l`]): **28** con `{% extends 'base.html' %}` en la línea 1 y `cotizacion_pdf.html`, que **no** extiende nada (lo convierte WeasyPrint en el servidor). La definición de la épica dice «28» (`definicion-epica-08.md:11`): cuenta las que extienden. Con la del PDF son 29, y la propia definición le asigna una carpeta `pdf/` (`:23`).
- Versionados: 29 en `pedidos/templates/` y 11 en `templates/` (la base, las dos páginas de error, el acceso y siete parciales) [consola: `git ls-files`].
- En el disco local quedan dos carpetas **vacías** que Git no versiona: `pedidos/templates/pedidos/errors/` y `pedidos/templates/registration/` [consola: `find`]. La 08-02 pidió borrarlas a mano; **no afectan** (una carpeta vacía no tiene plantillas) y no hay que hacer nada con ellas aquí.

### E2. Quién nombra a las 29 plantillas [verificado en documentos; consola con `ast`]

**En las vistas: 34 llamadas, no «unas 35».** Un script de solo lectura recorrió `pedidos/views/*.py` con el módulo `ast` de Python y listó las llamadas a `render(request, …)` y `render_to_string(…)`: hay **36**, y **todas** pasan el nombre como texto literal (ninguna usa una variable). Dos son las globales `404.html` y `500.html` (`views/errores.py:13` y `:17`), que **no cambian**; las otras **34** piden `pedidos/<archivo>.html`:

| Módulo de vistas | Llamadas | Líneas |
| :--------------- | :------: | :----- |
| `pedidos.py` | 6 | 114, 166, 191, 198, 244, 268 |
| `cotizaciones.py` | 7 (6 pantallas y el PDF) | 62, 102, 156, 167, 176, 210, 219 |
| `productos.py` | 5 | 43, 56, 70, 87, 96 |
| `pagos.py` | 5 | 33, 75, 106, 130, 142 |
| `clientes.py` | 4 | 38, 51, 65, 84 |
| `respaldos.py` | 3 | 65, 236, 248 |
| `estadisticas.py` | 2 | 99, 174 |
| `trabajo_semanal.py` | 1 | 49 |
| `panel.py` | 1 | 93 |
| **Total** | **34** | |

- **Cinco plantillas se piden dos veces** (la de «nuevo» y la de «editar» usan el mismo formulario): `pedido_form`, `cotizacion_form`, `cliente_form`, `producto_form` y `pago_form`. Los 34 textos corresponden, por tanto, a **29 nombres distintos**: ninguna plantilla queda sin vista **ni** hay una vista que pida un nombre que no exista [consola: las 29 del disco son exactamente las 29 que piden las vistas].
- **Ninguna vista usa vistas basadas en clases** con `template_name` (0 coincidencias de `TemplateView`, `ListView`, `DetailView`, `CreateView`, `UpdateView`, `DeleteView`, `FormView` ni `template_name` en `pedidos/`) [verificado en documentos]. Si algún día aparece una, G13 la señala (ver «Pruebas y guardias»).
- **En los scripts:** `scripts/diagnostico/tiempo_pdf_cotizacion.py:9` (docstring) y `:115` (`render_to_string('pedidos/cotizacion_pdf.html', …)`). Lo ejecuta de punta a punta `test_script_tiempo_pdf.py:117` (solo se reemplaza WeasyPrint por un doble), así que con el nombre viejo esa prueba **se pondría en rojo** [verificado en documentos: `:106-115`].
- **En las pruebas:** **21** textos `'pedidos/<archivo>.html'` en 8 archivos, más una lectura por carpeta (E3):

  | Archivo | Textos | Plantillas |
  | :------ | :----: | :--------- |
  | `test_envio_unico.py` | 7 | `pedido_form` (145, 171, 179, 189, 211), `cotizacion_form` (195), `pago_form` (196) |
  | `test_contrato_error.py` | 4 | `pedido_form` (132, 215), `cotizacion_form` (232, 242) |
  | `test_fronteras_transaccionales.py` | 4 | `pedido_form` (124), `cotizacion_form` (188, 234), `cotizacion_convertir` (457) |
  | `test_duplicar_items.py` | 2 | `pedido_duplicar` (107, 139) |
  | `test_mutaciones_post.py` | 1 | `pago_confirm_delete` (67) |
  | `test_pedidos.py` | 1 | `pedido_form` (215) |
  | `test_rutas.py` | 1 | `pedido_detail` (29) |
  | `test_rut_folio.py` | 1 | `cotizacion_pdf` (274) |

- **Comentarios que nombran un archivo sin ruta** (`static/js/index.js:850` cita `pedido_form.html`; `pedidos/base_datos.py:348`, `estadisticas_bd.html`; los comentarios de `templates/partials/_mensajes.html:3` y `_confirmacion_post.html:6`; docstrings de pruebas): **siguen siendo ciertos** si se conservan los nombres de archivo (D2 = A). Con D2 = B o C habría que revisarlos.
- **Ninguna plantilla de pantalla nombra a otra de `pedidos/`** (0 coincidencias de `{% extends %}` o `{% include %}` con `pedidos/…`; las 404 y 500 extienden `base.html`) [consola].
- **WeasyPrint no depende de la ruta de la plantilla:** `exportar_cotizacion_pdf` entrega el texto ya dibujado y usa `base_url=request.build_absolute_uri()` (`views/cotizaciones.py:229`), no la carpeta del archivo [verificado en documentos].

### E3. Qué fija hoy una carpeta o un nombre en las pruebas y las guardias [verificado en documentos]

- **`test_mutaciones_post.py:21`** fija `PLANTILLAS = BASE_DIR/pedidos/templates/pedidos` y `_plantilla(nombre)` (`:24-25`) lee el archivo por **ruta de disco**; la usa `:125` (`_plantilla('respaldar_bd.html')`). Con las carpetas nuevas esa lectura dejaría de encontrar el archivo (`FileNotFoundError`).
- **`test_plantillas_y_estaticos.py`:**
  - `_plantillas()` (`:44`) usa `rglob('*.html')` sobre `templates/` y `pedidos/templates/`: G1, G2 y G5 **ya cubren** las subcarpetas (concepto 7). `MINIMO_EXTENDS = 30` (`:39`, 28 de pantallas más `404.html` y `500.html`) **sigue valiendo**; solo su comentario («28 plantillas de `pedidos/templates/pedidos/`») queda a medias.
  - **G10** (`:275-281`, `test_g10_la_paginacion_vive_solo_en_su_parcial`) recorre `(BASE_DIR / 'pedidos' / 'templates' / 'pedidos').glob('*.html')`: **primer nivel solamente**. Tras mover, no revisa nada y pasa (concepto 7).
  - **G4** (`:136-170`): `test_las_paginas_de_error_ya_no_estan_dentro_de_pedidos` (`:146`, mira `pedidos/templates/pedidos/errors`) y `test_las_plantillas_movidas_ya_no_estan_en_su_lugar_viejo` (`:162`, lista las rutas viejas de la 08-02). Es el **molde** para las guardias de esta iteración.
- **G2 y G5 no ven las vistas.** Leen `{% extends %}` y `{% include %}` dentro de las plantillas; el nombre que una vista pasa a `render` no lo mira nadie, salvo las pruebas que dibujan esa pantalla. **Qué pantallas dibuja hoy la suite no lo medí** (no verificado); lo que sí consta es que **solo 9 de las 29** plantillas aparecen nombradas por una prueba: `pedido_form`, `cotizacion_form`, `pago_form`, `pedido_duplicar`, `cotizacion_convertir`, `pago_confirm_delete`, `pedido_detail`, `cotizacion_pdf` y `respaldar_bd` (esta última leída como texto). Un nombre mal escrito en alguna de las otras 20 se descubriría **solo si otra prueba abre esa pantalla** o, si no, en producción. De ahí D6.

### E4. Las plantillas ambiguas [verificado en documentos]

| Plantilla | Ruta (`pedidos/urls.py`) | Vista | Grupo del menú (`partials/_nav.html`) | Observación |
| :-------- | :----------------------- | :---- | :------------------------------------ | :---------- |
| `dashboard.html` | `''` (`:12`) | `views/panel.py:15` | «Panel de Control», fuera de los acordeones | La definición **no** le da carpeta. Existe el módulo `views/panel.py` y `selectors/panel.py` |
| `estadisticas_bd.html` | `base_datos/estadisticas_bd/` (`:58`) | `views/respaldos.py:248` | «Base de Datos» (`:120`) | Su nombre dice «estadísticas»; su ruta, su vista y su menú dicen «base de datos» |
| `respaldar_bd.html` | `base_datos/respaldar_bd/` (`:54`) | `views/respaldos.py:65` | «Base de Datos» (`:121`) | Sin ambigüedad |
| `restaurar_bd.html` | `base_datos/restaurar_bd/` (`:57`) | `views/respaldos.py:236` | «Base de Datos» (`:122`) | Sin ambigüedad |
| `pedido_duplicar.html` | `pedido/duplicar/<pk>/` (`:23`) | `views/pedidos.py:268` | No está en el menú | Duplicar un pedido produce otro pedido |
| `cotizacion_convertir.html` | `cotizaciones/convertir/<pk>/` (`:42`) | `views/cotizaciones.py:210` | No está en el menú | Parte de una cotización y **crea un pedido** |
| `trabajo_semanal.html` | `pedidos/trabajo-semanal/` (`:26`) | `views/trabajo_semanal.py:49` | «Pedidos» | Es de pedidos por su ruta, pero la definición le da carpeta propia |

- **Tres nombres para lo mismo:** la definición escribe `base_de_datos/`; la ruta y el módulo de cálculo se llaman `base_datos` (`urls.py:54-58`, `pedidos/base_datos.py`); y las vistas viven en `views/respaldos.py`. Se recomienda `base_de_datos/` (la de la definición; S3).
- **La carpeta de dominio de pedidos:** la definición pide `pedidos/` dentro de `pedidos/templates/pedidos/`, que da un **nombre doble** (`pedidos/pedidos/pedido_list.html`). Ya existe un precedente en el propio proyecto: el módulo `pedidos/views/pedidos.py` (07-01). D3.

### E5. Documentos que citan la ruta vieja [verificado en documentos]

- **`AGENTS.md:47`:** «…y las de cada pantalla en `pedidos/templates/pedidos/`…».
- **`README.md:57`** (árbol de la sección 4): `│   └── templates/       Plantillas HTML de cada pantalla y del PDF`. La línea 41 («las plantillas de cada pantalla») no cita ruta y **sigue siendo cierta**.
- **`docs/operacion/despliegue.md:1242` y `:1310`** nombran `templates/pedidos/cliente_list.html` y `pedidos/templates/pedidos/errors/`: describen despliegues **pasados** y no se editan.
- `DESIGN.md`, `_planificacion/README.md`, `pruebas.md`, `arranque-en-frio.md` y `retroceso.md`: **sin citas** de la ruta [verificado con `Grep`].
- **La planificación cita los nombres de archivo (sin ruta) en 261 líneas de 46 archivos de `_planificacion/10_epicas/`** [verificado en documentos: `Grep` con los 29 nombres, contando líneas]. Casi todo es historia (bitácoras e iteraciones ya terminadas), pero entre las que **aún no se ejecutan** están la 10-02, la 10-03, la 15-04 y la 15-09. Conservar los nombres (D2 = A) deja todas esas citas **válidas**; renombrarlos las dejaría apuntando a archivos que ya no existen.

### E6. Qué dicen la definición, las iteraciones anteriores y las decisiones [verificado en documentos]

- **Definición, alcance 4** (`:23`): «las plantillas de `pedidos/templates/pedidos/` se ordenan por dominio (`pedidos/`, `clientes/`, `cotizaciones/`, `productos/`, `pagos/`, `base_de_datos/`, `estadisticas/`, `trabajo_semanal/`, `pdf/`), con los nombres de plantilla actualizados en las vistas. Refactorización pura: las pantallas se ven igual». **Decisiones de la épica** (`:87`): «08-02 y 08-04 mueven archivos sin cambiar su contenido; se hacen con `git mv` para conservar el historial». Esta iteración las cumple al pie de la letra.
- **Avisos que dejaron las anteriores:** la 08-02 (`iteracion-08-02…:467`) y la 08-03 (`iteracion-08-03…:588-593`): `test_mutaciones_post.py:21` y sus lecturas por nombre, los `assertTemplateUsed('pedidos/…')` y **G10** deben cambiar al mover. Todos están cubiertos aquí (pasos 5 y 6).
- **RDA-032** (`decisiones.md:691`): la Épica 08 deja el rediseño fuera para poder «validar la 08-04 por comparación». Es el argumento de fondo para que el HTML antes y después sea **idéntico** (paso 3 y paso 20).
- **RDA-007:** rama única `main` y etiqueta anotada antes de cada despliegue. **RDA-016:** interfaz renderizada en el servidor con plantillas de Django. Ninguna cambia.

### E7. Lo que no se toca [verificado en documentos]

El **contenido** de las 29 plantillas (0 líneas; el cotizador y la regla ITM-05 quedan intactos: `cotizacion_form.html` y las filas de ítems de `pedido_form.html` solo **cambian de carpeta**), `templates/` completa (base, errores, acceso y parciales), `static/`, `PedidosApp/settings.py`, los modelos, las migraciones, `requirements.txt`, las rutas (`urls.py`), los nombres de las vistas y de las rutas (`{% url %}`), y el contrato de `index.js` con el menú.

## Cómo queda (con las opciones recomendadas)

Esta es la imagen de **la recomendación de cada decisión**; si el desarrollador elige otra opción, cambian las filas que la decisión nombra.

```text
pedidos/templates/pedidos/
├── base_de_datos/    respaldar_bd, restaurar_bd, estadisticas_bd
├── clientes/         cliente_list, cliente_form, cliente_confirm_delete
├── cotizaciones/     cotizacion_list, cotizacion_form, cotizacion_detail, cotizacion_confirm_delete, cotizacion_convertir
├── estadisticas/     estadisticas_pedidos, estadisticas_pagos
├── pagos/            pago_list, pago_form, pago_detail, pago_confirm_delete
├── panel/            dashboard
├── pdf/              cotizacion_pdf
├── pedidos/          pedido_list, pedido_form, pedido_detail, pedido_confirm_delete, pedido_duplicar
├── productos/        producto_list, producto_form, producto_detail, producto_confirm_delete
└── trabajo_semanal/  trabajo_semanal
```

**Diez carpetas, 29 archivos y ninguno suelto en la raíz.** Nueve carpetas son las de la definición; `panel/` es la décima (D1).

### Mapa antiguo → nuevo (el que usan las vistas, las pruebas y el script)

Cada fila cambia **solo la parte de la carpeta**: el nombre del archivo se conserva (D2 = A).

| Carpeta | Nombre actual (lo que piden hoy las vistas) | Nombre nuevo |
| :------ | :------------------------------------------ | :----------- |
| `pedidos/` | `pedidos/pedido_list.html` | `pedidos/pedidos/pedido_list.html` |
| | `pedidos/pedido_form.html` | `pedidos/pedidos/pedido_form.html` |
| | `pedidos/pedido_detail.html` | `pedidos/pedidos/pedido_detail.html` |
| | `pedidos/pedido_confirm_delete.html` | `pedidos/pedidos/pedido_confirm_delete.html` |
| | `pedidos/pedido_duplicar.html` | `pedidos/pedidos/pedido_duplicar.html` |
| `clientes/` | `pedidos/cliente_list.html` | `pedidos/clientes/cliente_list.html` |
| | `pedidos/cliente_form.html` | `pedidos/clientes/cliente_form.html` |
| | `pedidos/cliente_confirm_delete.html` | `pedidos/clientes/cliente_confirm_delete.html` |
| `cotizaciones/` | `pedidos/cotizacion_list.html` | `pedidos/cotizaciones/cotizacion_list.html` |
| | `pedidos/cotizacion_form.html` | `pedidos/cotizaciones/cotizacion_form.html` |
| | `pedidos/cotizacion_detail.html` | `pedidos/cotizaciones/cotizacion_detail.html` |
| | `pedidos/cotizacion_confirm_delete.html` | `pedidos/cotizaciones/cotizacion_confirm_delete.html` |
| | `pedidos/cotizacion_convertir.html` | `pedidos/cotizaciones/cotizacion_convertir.html` |
| `productos/` | `pedidos/producto_list.html` | `pedidos/productos/producto_list.html` |
| | `pedidos/producto_form.html` | `pedidos/productos/producto_form.html` |
| | `pedidos/producto_detail.html` | `pedidos/productos/producto_detail.html` |
| | `pedidos/producto_confirm_delete.html` | `pedidos/productos/producto_confirm_delete.html` |
| `pagos/` | `pedidos/pago_list.html` | `pedidos/pagos/pago_list.html` |
| | `pedidos/pago_form.html` | `pedidos/pagos/pago_form.html` |
| | `pedidos/pago_detail.html` | `pedidos/pagos/pago_detail.html` |
| | `pedidos/pago_confirm_delete.html` | `pedidos/pagos/pago_confirm_delete.html` |
| `base_de_datos/` | `pedidos/respaldar_bd.html` | `pedidos/base_de_datos/respaldar_bd.html` |
| | `pedidos/restaurar_bd.html` | `pedidos/base_de_datos/restaurar_bd.html` |
| | `pedidos/estadisticas_bd.html` | `pedidos/base_de_datos/estadisticas_bd.html` |
| `estadisticas/` | `pedidos/estadisticas_pedidos.html` | `pedidos/estadisticas/estadisticas_pedidos.html` |
| | `pedidos/estadisticas_pagos.html` | `pedidos/estadisticas/estadisticas_pagos.html` |
| `trabajo_semanal/` | `pedidos/trabajo_semanal.html` | `pedidos/trabajo_semanal/trabajo_semanal.html` |
| `panel/` | `pedidos/dashboard.html` | `pedidos/panel/dashboard.html` |
| `pdf/` | `pedidos/cotizacion_pdf.html` | `pedidos/pdf/cotizacion_pdf.html` |

Un script de solo lectura comprobó este mapa contra el disco [consola, 2026-12-19]: **29 filas = los 29 archivos**, 29 nombres nuevos distintos, y los 34 textos de las vistas, los 21 de las pruebas y el del script **caen todos dentro del mapa** (ninguno queda sin traducir).

## Alcance

1. Crear las diez carpetas y mover las 29 plantillas con `git mv`, **sin tocar su contenido**.
2. Cambiar el nombre en las 34 llamadas de las vistas (nueve módulos), en los 21 textos de las pruebas, en la lectura por carpeta de `test_mutaciones_post.py` y en `scripts/diagnostico/tiempo_pdf_cotizacion.py` (docstring y código).
3. Escribir **primero** las guardias nuevas (G12 a G14) y corregir G10; actualizar las pruebas existentes y verlas en rojo por la razón correcta **antes** de mover.
4. Demostrar que ninguna pantalla cambió: el HTML que entrega el servidor, normalizado, de las 29, antes y después; y las pantallas de D5 con Playwright en el 8001.
5. `despliegue.md`: sección 3.27 nueva. Entregar al desarrollador los textos propuestos para `AGENTS.md` y `README.md` (sin editar esos archivos).
6. Pedir y registrar la evidencia de producción (sección «Evidencia de producción»).

## Fuera de alcance

- **Cualquier cambio de contenido** de una plantilla: ni una clase, ni un espacio. Si al mover aparece algo que corregir, se anota como propuesta en la sección 4 del registro.
- Renombrar las **plantillas** (salvo que D2 lo decida), las **rutas**, las **vistas** o los **`{% url %}`**.
- Mover `templates/` (la base, el acceso, las páginas de error) o sus parciales: ya están en su lugar (08-02 y 08-03).
- **El cotizador** (RDA-031; COT-08 a COT-12; A-10 a A-12; 10-03) y la regla ITM-05: `cotizacion_form.html` y las filas de ítems de `pedido_form.html` **solo cambian de carpeta**, sin tocar su contenido.
- Compilar Tailwind, autoalojar fuentes, íconos o librerías (08-05 a 08-08), el rediseño visual (Épica 15) y los defectos que las anteriores dejaron propuestos (paginación bajo 640 px, `orden` perdido, `aria-label` en inglés, «modal» en `DESIGN.md`).
- Código nuevo de la aplicación: las vistas solo cambian cadenas de texto. El código nuevo son **pruebas**.
- El menú por rol y el grupo «Base de Datos» visible para todos: lo decide la 09-01.

## Quién hace qué

| Parte | Agente | Desarrollador |
| :---- | :----: | :-----------: |
| Aprobar el inicio y dar la consulta previa («Eliminar o mover archivos») | No | Sí |
| Resolver D1 a D6 | No | Sí |
| Pruebas y guardias primero, `git mv`, edición de vistas, pruebas y script, comparación de HTML, revisión de pantallas en el 8001 | Sí | Revisa |
| Servidor 8001 (levantarlo y apagarlo) | Sí (Bash, `manzagrafica_e2e`) | Comprueba si pide aviso |
| Editar `AGENTS.md` y `README.md` | **No** (propone el texto) | Sí, en el mismo commit |
| Commit, etiqueta, push y despliegue | No | Sí |
| Evidencia de producción y día 0 | **No** (nunca producción) | Sí; el agente entrega los pasos |

## Decisiones

**Ninguna está tomada.** Cada una lleva opciones, pros, contras y una **recomendada** (marcada, no decidida). Ninguna contradice una RDA aceptada: respetan RDA-007 (un despliegue, un propósito, etiqueta anotada), RDA-016 (plantillas de Django en el servidor) y RDA-032 (validar por comparación); ninguna toca el cotizador (RDA-031).

### D1 · A qué carpeta va cada plantilla ambigua · Abierta (`PENDIENTE_DESARROLLADOR`; bloquea el paso 7 en adelante)

Las seis que pediste mirar, con la evidencia de E4. La decisión es **una regla** que las ordena todas a la vez:

| Plantilla | A: donde vive su vista y su ruta | B: por lo que muestra | C: por el prefijo del nombre del archivo |
| :-------- | :------------------------------- | :-------------------- | :--------------------------------------- |
| `dashboard.html` | `panel/` (carpeta nueva) | `estadisticas/` | sin carpeta (queda suelta en la raíz) |
| `estadisticas_bd.html` | `base_de_datos/` | `estadisticas/` | `estadisticas/` |
| `respaldar_bd.html` y `restaurar_bd.html` | `base_de_datos/` | `base_de_datos/` | `base_de_datos/` |
| `pedido_duplicar.html` | `pedidos/` | `pedidos/` | `pedidos/` |
| `cotizacion_convertir.html` | `cotizaciones/` | `pedidos/` (crea un pedido) | `cotizaciones/` |

- **A (recomendada): la plantilla va junto a la vista que la dibuja, a su ruta y a su grupo del menú.** *Pros:* es una regla que se verifica abriendo `urls.py` y `views/`, sin interpretar «qué muestra» cada pantalla; las tres pantallas de «Base de Datos» quedan juntas, como en el menú; `panel/` calza con `views/panel.py` y `selectors/panel.py`; ninguna queda suelta (el criterio de término de la épica es «organizado por dominio»). *Contras:* agrega una carpeta que la definición no nombra (`panel/`, con un solo archivo); `estadisticas_bd.html` queda lejos de las otras dos «estadísticas».
- **B: por lo que muestra.** *Pros:* `estadisticas/` junta las tres pantallas de estadísticas y el panel (que muestra indicadores). *Contras:* separa `estadisticas_bd` de su vista (`respaldos.py`) y de su grupo del menú; manda `cotizacion_convertir` a `pedidos/` aunque su ruta, su vista y su botón están en cotizaciones; «qué muestra» es opinable y el próximo agente lo decidiría distinto.
- **C: por el prefijo del nombre del archivo; lo que no tiene dominio queda en la raíz.** *Pros:* es mecánica; no crea carpetas fuera de la definición. *Contras:* deja `dashboard.html` suelto (la guardia G12 tendría que tolerar una excepción); `estadisticas_bd` se separa de las otras dos de «Base de Datos».

*Compatible con cualquiera:* `trabajo_semanal.html` va a `trabajo_semanal/` (la definición lo nombra; una carpeta con un solo archivo) y `cotizacion_pdf.html` a `pdf/`.

### D2 · Conservar los nombres de archivo o renombrarlos · Abierta (`PENDIENTE_DESARROLLADOR`; bloquea el paso 7 en adelante)

- **A (recomendada): conservar los nombres.** `pedido_list.html` pasa a `pedidos/pedidos/pedido_list.html`: solo cambia la carpeta. *Pros:* es la única opción que mantiene **válidas** las 261 líneas de la planificación que citan los archivos y las de las iteraciones por ejecutar (10-02, 10-03, 15-04, 15-09; E5), los comentarios del código (E2) y la búsqueda de «dónde se cambió `pedido_list.html`»; cada renombrado sigue al 100 % con el mismo nombre de archivo; es lo que hace la mínima cantidad de edición (34 + 21 + 3 textos). La regla 18 de `AGENTS.md` dice que **no se renombra código existente solo por el idioma**. *Contras:* los sufijos `_list`, `_form`, `_detail` y `_confirm_delete` quedan en inglés (son los nombres que Django da por defecto a sus vistas basadas en clases [inferido de la documentación de Django]); el nombre repite el dominio (`pedidos/clientes/cliente_list.html`).
- **B: renombrar a nombres cortos en castellano.** `lista.html`, `formulario.html`, `detalle.html`, `confirmar_eliminacion.html`, `duplicar.html`, `convertir.html`, `respaldar.html`… dentro de cada carpeta. *Pros:* la carpeta ya dice el dominio, así que el archivo no lo repite (`clientes/lista.html`). *Contras:* mezcla **dos cambios** (mover y renombrar) en una refactorización cuya fuerza es «no cambia nada más»; invalida las citas de la planificación y deja comentarios desactualizados (`index.js:850`, `base_datos.py:348`, los de dos parciales); hay nombres que chocan en el mismo dominio o que no tienen equivalente evidente (`estadisticas_pagos` y `estadisticas_pedidos` en `estadisticas/`); contradice la regla 18.
- **C: renombrar solo los sufijos en inglés** (`_list`→`_lista`, `_form`→`_formulario`, `_detail`→`_detalle`, `_confirm_delete`→`_confirmar_eliminacion`). *Pros:* cumple el espíritu de la regla 18 sin perder el prefijo. *Contras:* los mismos de B (invalida citas y comentarios), con menos beneficio; toca 17 de las 29 plantillas por una cuestión de estilo.

*Si se elige B o C,* el paso 6 y los mapas cambian de nombre nuevo, G13 y G14 no cambian, y **no** se pueden reutilizar los comentarios de E2.

### D3 · Ubicación y nombre de la carpeta de dominio de «pedidos» · Abierta (`PENDIENTE_DESARROLLADOR`; bloquea el paso 16)

La definición pide una carpeta `pedidos/` dentro de `pedidos/templates/pedidos/`, y eso da un nombre doble.

- **A (recomendada): `pedidos/templates/pedidos/pedidos/`**, con nombres como `pedidos/pedidos/pedido_list.html`. *Pros:* **una sola regla** para todos los dominios (`pedidos/<dominio>/<archivo>`); G12 puede exigir «nada suelto en la raíz» sin excepciones; ya existe el precedente `pedidos/views/pedidos.py` (módulo por dominio con el mismo nombre que la aplicación). *Contras:* se lee raro la primera vez («¿qué `pedidos` es cuál?»): la primera es la aplicación y la segunda el dominio; quien llega tiene que aprenderlo (el concepto 2 y el árbol de arriba lo explican).
- **B: dejar las cinco plantillas de pedidos en la raíz de la aplicación** (`pedidos/pedido_list.html` no cambia de nombre). *Pros:* sin nombre doble; **24** movimientos en vez de 29; cero cambios en las vistas de pedidos. *Contras:* queda un grupo de archivos sueltos junto a las carpetas (contra «organizado por dominio»); G12 necesita una excepción por nombre; la próxima pantalla de pedidos nacería suelta; los nombres de dos dominios dejarían de seguir la misma regla.
- **C: una carpeta con otro nombre** (`pedido/`, en singular, solo para este dominio): `pedidos/pedido/pedido_list.html`. *Pros:* evita el nombre doble. *Contras:* rompe el plural de los demás (`clientes/`, `pagos/`…) y obliga a explicar la excepción; si se pasara **todo** a singular se aparta de la definición y de los módulos de vistas (`clientes.py`, `pagos.py`).

*Descartada:* sacar las carpetas de dominio a `templates/` (global). Contradice la 08-02, que dejó la carpeta global solo para la base, las páginas de error, el acceso y los parciales, y vaciaría `pedidos/templates/`.

### D4 · Etiqueta y cómo se despliega · Abierta (`PENDIENTE_DESARROLLADOR`; bloquea solo el paso 29 y el despliegue)

**Supuesto de partida [derivado]: esta iteración se despliega sola, sin migraciones ni `collectstatic`. Confírmalo aquí.** Lo sostiene lo siguiente:

| Qué | Por qué | Cómo se comprueba antes de desplegar |
| :-- | :------ | :----------------------------------- |
| Sin migraciones | No cambia modelos ni campos | `makemigrations --check --dry-run` → `No changes detected`; `git diff --stat v8.2-parciales-plantilla HEAD -- pedidos/migrations pedidos/models` vacío |
| Sin `collectstatic` | No toca `static/` y las plantillas **no** se copian a `staticfiles/` | `git diff --stat v8.2-parciales-plantilla HEAD -- static pedidos/static` vacío (el paso 3.5 de `despliegue.md` se salta) |
| Sin `pip` | No toca `requirements.txt` | `git diff` de `requirements.txt` vacío |
| **Con Reload obligatorio, y seguido del checkout** | Las plantillas se leen al dibujar y el cargador las guarda en memoria (concepto 5) | El orden de «Despliegue, evidencia y retroceso» |
| Sin respaldo previo | No toca datos ni esquema (`despliegue.md`, sección 2, punto 5) | Ver «Respaldo previo» |

El formato de la etiqueta es `v<fase>.<correlativo>-<propósito>` (`despliegue.md`, sección 1). La última de la fase 8 es `v8.2-parciales-plantilla`, así que el correlativo es `.3` [verificado en documentos: `despliegue.md`, 3.26 y sección 5].

- **A (recomendada): `v8.3-plantillas-carpetas`, desplegada sola.** *Pros:* sigue el patrón de `v8.1-estaticos-plantillas` y `v8.2-parciales-plantilla`; un despliegue, un propósito (`AGENTS.md`, sección 10, paso 3; RDA-007); si algo falla, la causa es el movimiento. *Contras:* un Reload más.
- **B: `v8.3-plantillas-dominio`, desplegada sola.** Igual que A con otro nombre. *Pros:* dice «dominio». *Contras:* «carpetas» describe mejor lo que cambia en el servidor.
- **C: desplegarla junto con la 08-05** (la que compila Tailwind y barre todas las plantillas). *Pros:* un solo Reload. *Contras:* la 08-05 agrega un paso de compilación y cambia el CSS de todas las pantallas; si algo se ve distinto no se sabría si fue el movimiento o el estilo; contradice «un despliegue, un propósito» y la razón de RDA-032. No la recomiendo.

### D5 · Pantallas a revisar con Playwright MCP · Abierta (`PENDIENTE_DESARROLLADOR`; bloquea los pasos 4 y 21)

`AGENTS.md`, sección 10, paso 5, pide revisar las pantallas tocadas a 360 × 800 y 1280 × 800, en claro y oscuro, **solo** contra `http://127.0.0.1:8001` y la base `manzagrafica_e2e`. Esta iteración toca los 29 **nombres**, pero **no** su contenido, y hay pantallas que Playwright **no puede** abrir:

- **Fuera de su alcance** (por regla, no por elección): el panel (`/`; el hook pregunta antes: corre la mantención diaria), «Respaldar BD», «Restaurar BD» y «Estadísticas BD» (solo superusuario; `pruebas.md`, sección 11.9), el PDF (necesita una cotización) y todo lo que parta de una cotización (detalle, convertir y eliminar): la base inventada tiene **0 cotizaciones** [verificado en documentos: `iteracion-08-03…:110`].
- **Para esas** vale la comparación del HTML del servidor (paso 3 y paso 20), que sí las abre todas con el cliente de pruebas de Django.

- **A (recomendada): una pantalla por carpeta alcanzable, nueve en total:** listado de pedidos, «Nuevo pedido», detalle de un pedido, listado de clientes, listado de productos, listado de pagos, listado de cotizaciones (vacío), estadísticas de pedidos y Trabajo Semanal. **9 × 2 anchos × 2 modos = 36 revisiones** antes y 36 después. *Pros:* cada carpeta alcanzable se ve al menos una vez (pedidos, clientes, productos, pagos, cotizaciones, estadísticas y Trabajo Semanal), incluidas las dos pantallas más pesadas (el formulario y el detalle de pedido); reutiliza el método de la 08-02 y la 08-03 (peticiones, mayor `scrollHeight`, elementos, hojas, enlace activo y acordeón abierto, huella del DOM). *Contras:* nada de `panel/`, `base_de_datos/` ni `pdf/` (los cubre la comparación de HTML y las pruebas).
- **B: las cuatro pantallas movidas de la 08-02 más el acceso como control** (detalle, listado de pedidos, Trabajo Semanal, «Nuevo pedido» y acceso): 20 revisiones. *Pros:* comparable con la 08-02; rápido. *Contras:* no ve clientes, productos, pagos, cotizaciones ni estadísticas.
- **C: A más las páginas de eliminar de un cliente y de un producto (solo con `GET`, sin enviar), el detalle de un producto y el formulario de «Nuevo cliente»:** 13 pantallas, 52 revisiones. *Pros:* ejercita también `confirm_delete`, `detail` y `form`. *Contras:* el doble de trabajo para plantillas que la comparación de HTML ya compara byte a byte.

*Restricciones en cualquier opción:* nada de producción ni de la réplica; las páginas de eliminar y de restaurar **no se envían**; se entra por `…/accounts/login/?next=/pedidos/lista/`; la 404 y la 500 propias no se ven en el 8001 (`DEBUG` activo). Sin capturas en los documentos: la comparación es numérica, como en la 08-02 y la 08-03.

### D6 · Qué guardias agrega la iteración · Abierta (`PENDIENTE_DESARROLLADOR`; bloquea el paso 5)

El hueco es el de E3: **nadie mira los nombres que piden las vistas**. Y G10 se vaciaría (concepto 7).

- **A (recomendada): guardias estáticas, sin base de datos.** **G13:** cada texto que una vista pasa a `render(request, …)` o `render_to_string(…)` se resuelve con el cargador de Django (se leen las vistas con el módulo `ast`; exige al menos 36 llamadas y falla si algún nombre no es un texto literal). **G14:** cada plantilla de `pedidos/templates/pedidos/` la pide alguna vista o alguna etiqueta (sin plantillas huérfanas). **G12:** nada suelto en la raíz de `pedidos/templates/pedidos/`, el conjunto de carpetas es exactamente la lista declarada y las 29 rutas viejas ya no existen. **G10 corregida:** `rglob` y un mínimo de cinco listados revisados. *Pros:* baratas (no tocan MySQL); cubren **el** riesgo de esta iteración (un nombre mal escrito en una vista), también para las 20 plantillas que ninguna prueba nombra; quedan como protección permanente para las Épicas 09 a 12; siguen el molde de G1 a G11. *Contras:* G12 obliga a **declarar** una carpeta nueva cuando llegue una pantalla de un dominio nuevo (es a propósito: se decide la carpeta, no se improvisa); G13 es código de prueba nuevo con `ast`.
- **B: A y además una prueba de humo** (C8) que abra con el cliente de pruebas las 29 pantallas, con datos de las factorías, y compruebe `assertTemplateUsed` con el nombre nuevo. *Pros:* lo único que ve **dibujar** cada pantalla en la suite. *Contras:* mucho código de datos (pedido con ítems y pagos, cotización, superusuario, mantención del panel desactivada) en una iteración cuyo cambio no toca el dibujo; esa comparación ya la hace el paso 20, fuera del repositorio. Se puede dejar como propuesta para la 15.
- **C: ninguna guardia nueva:** solo corregir G10 y actualizar los 21 textos de las pruebas. *Pros:* el cambio más chico. *Contras:* un nombre mal escrito en una de las 20 plantillas sin prueba llegaría a producción; es justo el defecto que esta iteración puede introducir.

## Supuestos del redactor (sin decisión; el desarrollador puede vetarlos al aprobar el inicio)

- **S1 · Cero líneas de contenido.** Si una de las 29 plantillas necesitara una edición para funcionar en su carpeta nueva, el paso se **detiene** y se consulta (`AGENTS.md`, sección 11); no se «arregla de paso». El criterio de aceptación 3 lo mide con `git diff -M`.
- **S2 · Un solo commit de código** (movimientos, vistas, pruebas y script), más el de documentos. Dividirlo por dominio dejaría commits intermedios en rojo (G12 solo se cumple cuando están las diez carpetas). El desarrollador puede juntarlo o dividirlo; el agente trabaja por dominio dentro de un mismo árbol.
- **S3 · La carpeta se llama `base_de_datos/`** (el nombre de la definición), aunque la ruta y el módulo de cálculo se llamen `base_datos` y las vistas vivan en `respaldos.py` (E4).
- **S4 · `panel/` y `trabajo_semanal/` son carpetas de un solo archivo.** Se aceptan: una pantalla nueva del mismo dominio (por ejemplo, la zona «Por Agendar» de la 15-06) cabe ahí sin crear carpetas.
- **S5 · Sin código nuevo de la aplicación:** las vistas cambian cadenas; no se agregan etiquetas de plantilla ni procesadores de contexto.
- **S6 · No se renombra ninguna ruta, vista ni `{% url %}`.** La dirección de cada pantalla no cambia.
- **S7 · Los nombres de pruebas van en castellano** (`AGENTS.md`, regla 18); los documentos llevan conteos y rutas, nunca datos de clientes (regla 4 de la sección 7).
- **S8 · Las carpetas locales vacías** `errors/` y `registration/` (E1) las borra el desarrollador a mano si quiere; no son parte de la iteración.

## Pasos

Cada paso se anota en la bitácora de ejecución. **Qué bloquea qué:** D1 y D2 bloquean el paso 7 en adelante; D3, el 16; D4, el 29; D5, los pasos 4 y 21; D6, el 5. **Por qué este orden:** (1) se mide el «antes» con la estructura vieja, porque después ya no se puede; (2) las guardias y las pruebas se escriben **antes** y se ven fallar por la razón correcta (`AGENTS.md`, regla 15); (3) los movimientos se hacen **de a un dominio** (del que tiene menos referencias al que tiene más), con las pruebas del módulo entre uno y otro; (4) al final se mide de nuevo y se compara byte a byte; (5) los documentos se escriben con lo que de verdad pasó. **Comandos:** uno por llamada y cortos; los scripts, en la carpeta temporal y no en el repositorio (`AGENTS.md`, sección 5).

### Bloque A · Antes de tocar nada

0. **Deriva.** `git status --short` y `git log --oneline d93b7b4..HEAD -- templates pedidos/templates pedidos/views pedidos/tests scripts docs/operacion/despliegue.md`. Si algo cambió (por ejemplo, una iteración de la Épica 14 que toque una plantilla o agregue una), se vuelven a leer E1 a E3 y se avisa: los números de este documento valen para `d93b7b4`.
1. **Aprobación y consulta previa** (`AGENTS.md`, sección 6: «Eliminar o mover archivos»). El desarrollador aprueba el inicio, resuelve D1 a D6 y confirma S1 a S8. *Nota:* editar `pedidos/` no exige consulta; **mover** sí.
2. **Línea base del código.** `python manage.py test pedidos` (1.224 pruebas y 2 omitidas el 2026-12-19; se vuelve a contar), `check`, `check --deploy` con `DEBUG=False`, `SEGURIDAD_PRODUCCION=True` y una clave generada (`despliegue.md`, sección 2), `makemigrations --check --dry-run` y `collectstatic --noinput --dry-run` (133 archivos; los mismos tres propios). Se repite el inventario de E2 con el script de la carpeta temporal (29 / 34 / 21) para confirmar que nada cambió desde la redacción. Todo a la bitácora.
3. **Línea base del HTML (H1; fuera del repositorio).** Un script de la carpeta temporal que use el ejecutor de pruebas de Django (MySQL de pruebas) y las factorías de `pedidos/tests/factorias.py` para pedir con el cliente de pruebas **las 28 pantallas** (con un superusuario para las de base de datos; con la mantención diaria del panel reemplazada por una función vacía, para que no escriba ni genere respaldos) y dibujar `cotizacion_pdf.html` con `render_to_string`. Por pantalla: estado, **huella del HTML normalizado** (espacios, token CSRF, `token_envio` de «Nuevo pedido» y horas) y **número de consultas**. Se guarda en la carpeta temporal. Es la prueba más fuerte de «se ve igual» y sirve para las pantallas que Playwright no puede abrir.
4. **Línea base del navegador (D5).** Levantar el 8001 como manda `AGENTS.md`, sección 5, y entrar por `…/accounts/login/?next=/pedidos/lista/`. Por cada pantalla, ancho y modo de D5: la lista de peticiones (`browser_network_requests` con `static: true`), el mayor `scrollHeight` entre todos los elementos, el número de elementos y de hojas, la clase `dark`, el enlace activo con su acordeón abierto y, solo si es estable, la huella del DOM. Apagar el servidor y comprobar `000`.

### Bloque B · Primero las pruebas y las guardias

5. **Guardias de estructura (D6 = A):** **G12**, **G13**, **G14** y **G10 corregida**, en `pedidos/tests/test_plantillas_y_estaticos.py` (o en un archivo nuevo si crece). Se ve **cada una** por la razón correcta (ver «Pruebas y guardias»): G12 en rojo (hoy hay 29 archivos sueltos y ninguna carpeta); G13, G14 y G10 corregida en **verde hoy**, y su capacidad de fallar se comprueba con las mutaciones del paso 22. Actualizar el comentario de `MINIMO_EXTENDS` (`:39`).
6. **Actualizar las pruebas existentes al nombre nuevo:** los 21 textos de E2 y `test_mutaciones_post.py:21-25` (que deja de fijar una carpeta y lee la plantilla **por nombre con el cargador de Django**, `engines['django'].get_template(nombre).origin.name`, para que la prueba no vuelva a depender de dónde está el archivo) y su uso en `:125`. Correr esas pruebas y **verlas en rojo** (`TemplateDoesNotExist`, `AssertionError` de `assertTemplateUsed` o `FileNotFoundError`) y anotar cuántas son. *Esto es el equivalente de «una prueba que falla» para esta refactorización.*

### Bloque C · Mover, un dominio a la vez

Para **cada** dominio de la tabla siguiente, en ese orden: (a) crear la carpeta; (b) un `git mv` por archivo (`git mv pedidos/templates/pedidos/<archivo> pedidos/templates/pedidos/<carpeta>/`); (c) editar los textos de sus vistas con la herramienta de edición (no con un script que reemplace texto: `AGENTS.md`, sección 5, punto 3); (d) correr las pruebas del módulo y las guardias G13 y G14; (e) `git status --short`: cada plantilla movida figura como `R` (renombrada) **sin** ` M` en el mismo archivo. Si cae una prueba que no es de las que se actualizaron, **se detiene y se consulta**.

| Paso | Carpeta | Archivos | Textos en vistas | Pruebas y script que lo nombran |
| :--: | :------ | :------: | :--------------- | :------------------------------ |
| 7 | `trabajo_semanal/` | 1 | `trabajo_semanal.py:49` | ninguno |
| 8 | `panel/` | 1 | `panel.py:93` | ninguno |
| 9 | `pdf/` | 1 | `cotizaciones.py:219` | `test_rut_folio.py:274`; `scripts/diagnostico/tiempo_pdf_cotizacion.py:9` y `:115` (lo ejercita `test_script_tiempo_pdf.py`) |
| 10 | `estadisticas/` | 2 | `estadisticas.py:99`, `:174` | ninguno |
| 11 | `base_de_datos/` | 3 | `respaldos.py:65`, `:236`, `:248` | `test_mutaciones_post.py:125` (por nombre) |
| 12 | `clientes/` | 3 | `clientes.py:38`, `:51`, `:65`, `:84` | ninguno |
| 13 | `productos/` | 4 | `productos.py:43`, `:56`, `:70`, `:87`, `:96` | ninguno |
| 14 | `pagos/` | 4 | `pagos.py:33`, `:75`, `:106`, `:130`, `:142` | `test_envio_unico.py:196`, `test_mutaciones_post.py:67` |
| 15 | `cotizaciones/` | 5 | `cotizaciones.py:62`, `:102`, `:156`, `:167`, `:176`, `:210` | `test_contrato_error.py:232`, `:242`; `test_envio_unico.py:195`; `test_fronteras_transaccionales.py:188`, `:234`, `:457` |
| 16 | `pedidos/` | 5 | `pedidos.py:114`, `:166`, `:191`, `:198`, `:244`, `:268` | `test_contrato_error.py:132`, `:215`; `test_duplicar_items.py:107`, `:139`; `test_envio_unico.py:145`, `:171`, `:179`, `:189`, `:211`; `test_fronteras_transaccionales.py:124`; `test_pedidos.py:215`; `test_rutas.py:29` |

*«Ninguno» significa que ninguna prueba nombra esa plantilla [verificado en documentos: `Grep` de los 29 nombres en `pedidos/tests`]; si otra prueba las dibuja al abrir la pantalla por su dirección no lo medí (E3); G13 cubre el nombre que piden las vistas en todo caso.* Con D1, D2 o D3 distintos de la recomendación, esta tabla cambia de carpeta o de nombre.

17. **Revisión de estructura.** `git grep -n "pedidos/[a-z_]*\.html" -- pedidos scripts` no debe mostrar **ningún** nombre viejo (los nuevos tienen una carpeta en medio y no coinciden con el patrón); `git status --short` muestra 29 `R`; **`git diff --cached -M --summary` muestra 29 `rename … (100%)`** y `git diff --cached -M --stat -- pedidos/templates` **0 inserciones y 0 eliminaciones**; `pedidos/templates/pedidos/` no tiene ningún `.html` suelto y tiene exactamente las diez carpetas; G12 a G14 y G10 en verde.

### Bloque D · Comprobar en local

18. **Suite completa.** `python manage.py test pedidos`: 1.224 más las nuevas (unas 7), `OK`, 2 omitidas; **ninguna prueba existente cambia de resultado** salvo las actualizadas del paso 6.
19. **Revisiones de Django.** `check`, `check --deploy` (solo `W005` y `W021`), `makemigrations --check --dry-run` → `No changes detected`, `collectstatic --noinput --dry-run` (los mismos tres archivos propios) y los diffs de `static`, `pedidos/static`, `pedidos/migrations`, `pedidos/models`, `PedidosApp/settings.py`, `PedidosApp/urls.py` y `requirements.txt` contra `v8.2-parciales-plantilla` **vacíos**.
20. **Línea base del HTML, después.** Repetir el paso 3 con la estructura nueva y comparar: las 29 huellas **idénticas** y el mismo número de consultas. Cualquier diferencia se **explica o se corrige**; no se acepta «parecida».
21. **Pantallas (D5).** Repetir el paso 4 y comparar: mismas peticiones y 200 (salvo la redirección de Tailwind), mismo mayor `scrollHeight`, mismos elementos y hojas, mismo enlace activo y acordeón, misma huella del DOM (si fue estable). Consola sin errores propios. Servidor apagado (`000`) y navegador cerrado.
22. **Mutaciones** (cada una vista en rojo y deshecha con la herramienta de edición, no con Git): **M1** un nombre mal escrito en una vista (`'pedidos/clientes/cliente_lis.html'`) → G13 falla; **M2** volver a dejar una plantilla suelta en la raíz (copiar `dashboard.html` a `pedidos/templates/pedidos/`) → G12 falla; **M3** crear `pedidos/templates/pedidos/pagos/pago_x.html` que nadie pide → G14 falla; **M4** una vista que pide la plantilla de otra carpeta (`pedidos/pagos/pedido_list.html`) → G13 falla; **M5** devolver G10 a `glob('*.html')` → la prueba de «mínimo de listados revisados» falla (no pasa en vacío); **M6** una vista que pasa el nombre en una variable (`nombre = '…'; render(request, nombre)`) → G13 falla por «no literal». Si una mutación **no** pone en rojo su guardia, la guardia no vale y se rehace.

### Bloque E · Documentos y entrega

23. **`despliegue.md`:** escribir la sección 3.27 con el texto de «Cambios de `despliegue.md`» (la fila de la sección 5 se agrega al desplegar, no antes).
24. **Textos para los documentos protegidos:** se entregan al desarrollador tal como están en «Textos para `AGENTS.md` y `README.md`», sin editar esos archivos.
25. **Archivo de evidencia:** crear `evidencia-08-frontend/evidencia-08-04.md` con la plantilla 6.3 de `_planificacion/README.md` y las preguntas de «Evidencia de producción».
26. **Bitácora de ejecución** (`bitacora-08-04-ejecucion.md`) con la plantilla 6.2: pruebas antes y después, rojos y mutaciones, comparación de HTML, pantallas revisadas, y lo no verificado.
27. **Registro y notas:** fila de la 08-04 y sección 0 del registro; en la sección 4, las propuestas que hayan salido; `decisiones.md`: solo si el desarrollador pide una RDA. **No** hay hallazgos de `auditoria-tecnica.md` que esta iteración cierre.
28. **Entrega.** Estado **`En revisión`** (`AGENTS.md`, sección 10, paso 8). Resumen, archivos modificados, «no requiere respaldo previo» y un mensaje de commit de una línea de **200 caracteres o menos**, por ejemplo: `Épica 8 - Iteración 08-04: mueve las 29 plantillas de pantalla a carpetas por dominio con git mv (sin cambiar su contenido) y actualiza vistas, pruebas y guardias`. La etiqueta y el despliegue son del desarrollador.
29. *(Del desarrollador)* etiqueta (D4), commit, push, despliegue y día 0 según «Despliegue, evidencia y retroceso».

## Cambios de `despliegue.md`

Se escriben en el paso 23. No se editan antes porque describirían archivos que aún no existen.

### 3.5 Archivos estáticos: sin cambio

El comando de 3.5 (`git diff --stat <anterior> <etiqueta> -- static pedidos/static`) **sale vacío** en esta iteración y el paso se salta.

### 3.27 Despliegue de la 08-04 (`v8.3-plantillas-carpetas`): plantillas en carpetas por dominio (estructura del texto)

Se redacta al desplegar, con las cifras reales. Estructura:

- **Encabezado:** qué cambia (29 plantillas de pantalla pasan a diez carpetas de dominio; **sin migraciones, sin `pip`, sin `collectstatic` y sin respaldo previo obligatorio**), etiqueta (D4), partida y retroceso `v8.2-parciales-plantilla`, y **dos avisos**: que **el Reload es obligatorio y debe hacerse justo después del checkout** (concepto 5: un proceso con el código viejo en memoria falla en las pantallas que aún no había dibujado) y que **ninguna pantalla cambia**.
- **A. Antes (en tu PC):** suite en verde; `makemigrations --check --dry-run` sin cambios; `git log --oneline v8.2-parciales-plantilla..main` (si una iteración de la Épica 14 entró a `main`, viaja junta y se decide antes: RDA-007); `git diff -M --stat v8.2-parciales-plantilla HEAD -- . ":(exclude)_planificacion" ":(exclude)docs"` debe mostrar **solo**: 29 renombrados `(100%)` en `pedidos/templates/pedidos/`; los nueve módulos de `pedidos/views/` (solo las cadenas); `scripts/diagnostico/tiempo_pdf_cotizacion.py`; las pruebas actualizadas y las guardias nuevas; y `AGENTS.md` y `README.md` si el desarrollador los edita en el mismo commit. Los diffs de `static/`, `templates/`, `PedidosApp/`, `requirements.txt`, `pedidos/migrations`, `pedidos/models` y `pedidos/urls.py` salen **vacíos**.
- **B. Orden:** el de «Despliegue, evidencia y retroceso», abajo (con checkout y Reload seguidos).
- **C. Retroceso** y **D. Resultado del día 0** (se llena después).

## Textos para `AGENTS.md` y `README.md`

Los edita el desarrollador **en el mismo commit que la ejecución** (no antes: describirían una estructura que aún no existe). Cada propuesta lleva lo que pide `AGENTS.md`, sección 2. **Los números de línea valen para el commit `d93b7b4`.** *(`DESIGN.md` y `_planificacion/README.md` no citan la ruta: sin propuesta.)*

### 1. `AGENTS.md`, sección 4, línea 47

- **Texto actual:** `- **Interfaz:** plantillas globales (la base, las páginas de error y el acceso) y sus parciales en `templates/` (los parciales, en `templates/partials/`) y las de cada pantalla en `pedidos/templates/pedidos/`; estáticos propios en `static/` (`static/css/index.css`, `static/js/index.js`); estilos con Tailwind CSS, jQuery, Select2, Summernote y SweetAlert2.`
- **Texto propuesto** *(con la recomendación de D1 y D3; cambia si el desarrollador elige otra)*: `- **Interfaz:** plantillas globales (la base, las páginas de error y el acceso) y sus parciales en `templates/` (los parciales, en `templates/partials/`) y las de cada pantalla en `pedidos/templates/pedidos/<dominio>/` (una carpeta por dominio: `pedidos/`, `clientes/`, `cotizaciones/`, `productos/`, `pagos/`, `base_de_datos/`, `estadisticas/`, `trabajo_semanal/`, `panel/` y `pdf/`; el nombre de plantilla lleva la carpeta: `pedidos/clientes/cliente_list.html`); estáticos propios en `static/` (`static/css/index.css`, `static/js/index.js`); estilos con Tailwind CSS, jQuery, Select2, Summernote y SweetAlert2.`
- **Por qué:** la carpeta de cada plantilla es ahora parte de su **nombre**, y un agente que escribe una vista o una prueba debe saber dónde buscar y dónde dejar una pantalla nueva. **Si no se cambia:** el agente puede dejar una plantilla suelta en `pedidos/templates/pedidos/` (G12 la detecta, pero después de escribirla) o pedirla con el nombre viejo.

### 2. `AGENTS.md`, sección 8, regla 17, línea 178

- **Texto actual:** `17. **Interfaz.** Las plantillas extienden `base.html` (en `templates/`), arman las piezas repetidas con los parciales de `templates/partials/` (`{% include %}`; los que llevan formulario o usan `request` no se incluyen con `only`) y siguen `DESIGN.md`. No se agregan recursos nuevos desde CDN. Texto y controles cumplen contraste WCAG 2.2 AA y tienen foco visible.`
- **Texto propuesto:** `17. **Interfaz.** Las plantillas extienden `base.html` (en `templates/`), arman las piezas repetidas con los parciales de `templates/partials/` (`{% include %}`; los que llevan formulario o usan `request` no se incluyen con `only`), viven en la carpeta de su dominio (`pedidos/templates/pedidos/<dominio>/`; una pantalla nueva no queda suelta en la raíz) y siguen `DESIGN.md`. No se agregan recursos nuevos desde CDN. Texto y controles cumplen contraste WCAG 2.2 AA y tienen foco visible.`
- **Por qué:** convierte en regla lo que hoy solo vigila la guardia G12 y evita que las Épicas 09 a 12 vuelvan a llenar la raíz. **Si no se cambia:** la regla vive solo en la guardia y en esta iteración. *Es opcional: el desarrollador puede preferir dejar la regla 17 como está y quedarse con el texto 1.*

### 3. `README.md`, sección 4 («Organización del repositorio»), línea 57

- **Texto actual:** `│   └── templates/       Plantillas HTML de cada pantalla y del PDF`
- **Texto propuesto:** `│   └── templates/       Plantillas HTML de cada pantalla y del PDF, en una carpeta por dominio`
- **Por qué:** el árbol dice que hay plantillas, pero no que están ordenadas por dominio. **Si no se cambia:** el árbol sigue siendo cierto, pero incompleto; quien lo lee espera una carpeta plana. La línea 41 («las plantillas de cada pantalla») sigue siendo cierta y no se toca.

*Fuera de esta iteración y sin cambio:* la propuesta 3 de la 08-03 (agregar `templates/` y `static/` a «Permitido sin consulta», `AGENTS.md:145`) **no está aplicada** en el archivo, aunque el registro habla de «los cinco textos»; ver «Contradicciones y avisos», 6.

## Despliegue, evidencia y retroceso

### Respaldo previo

**No corresponde.** `despliegue.md`, sección 2, punto 5, exige respaldo verificado «si el despliegue toca datos o esquema»: éste no cambia ninguna tabla ni dato (sin migraciones). El respaldo automático de los días 1 y 15 sigue su curso.

### Orden del despliegue (lo hace el desarrollador; texto base de 3.27 B)

Desde la consola Bash de PythonAnywhere, en la raíz del proyecto (`/home/<usuario>/<proyecto>`) y con el entorno virtual activo (variables `PROYECTO` y `VENV` de `despliegue.md`, sección 0).

1. Etiqueta anotada y `git push` (sección 1); en el PC, el diff de A.
2. **Abre una ventana corta y no la interrumpas:** los pasos 3 a 6 se hacen **seguidos, en pocos minutos**. Entre el checkout y el Reload, el proceso viejo falla en cualquier pantalla que aún no tenga en memoria (concepto 5). **Anota la hora del checkout y la del Reload** (la 08-03 tuvo 13 horas de diferencia; aquí debe ser de minutos).
3. **Checkout** (3.2): `git fetch origin --tags` y `git checkout v8.3-plantillas-carpetas` (nunca `git pull`); `git describe --tags` → la etiqueta; `git status --short` **vacío**.
4. **Sin `collectstatic`.** `git diff --stat v8.2-parciales-plantilla v8.3-plantillas-carpetas -- static pedidos/static` no debe mostrar nada. **Si muestra algo, no es esta iteración: detente y avisa.**
5. **Comprobar que cada plantilla se carga**, con su carpeta nueva (P1):

   ```bash
   python manage.py shell -c "from pathlib import Path; from django.template.loader import get_template as g; n=[p.relative_to(b).as_posix() for b in (Path('templates'), Path('pedidos/templates')) for p in sorted(b.rglob('*.html'))]; [g(x) for x in n]; print(len(n), 'plantillas OK')"
   ```

   imprime `40 plantillas OK` (11 globales y parciales más 29 de pantalla). Además, `find /home/<usuario>/<proyecto>/pedidos/templates -maxdepth 2 -name '*.html' | wc -l` → `0` (ninguna suelta en la raíz de la aplicación). *(Este comando comprueba que **los archivos** existen y compilan; **no** comprueba que cada vista pida el nombre correcto: eso lo cubre G13 en tu PC y P3 y P4 en pantalla.)* **Si algo falla aquí, no recargues:** `git checkout v8.2-parciales-plantilla` devuelve los archivos a su sitio viejo y el proceso que sigue corriendo vuelve a ser coherente.
6. `python manage.py makemigrations --check --dry-run` → `No changes detected`; `migrate --plan` → `No planned migration operations.`; `check --deploy` → solo `W005` y `W021`. Luego **un solo Reload** (3.6), **de inmediato**, con una sola línea `Starting uWSGI`; anota su hora y el `aplicacion_lista` de `arranque-en-frio.md`.
7. **Día 0** (P2 a P5), **sin escribir datos de prueba**. `server.log` desde el último `Starting uWSGI`: **cero** `TemplateDoesNotExist` y **ningún** `nivel=ERROR` nuevo.
8. Cierra el día 0 antes de la fecha de «Run until» de la web app (**2027-01-15** [dicho por el desarrollador, 2026-12-15]) o renueva antes.

### Retroceso

- `retroceso.md`, **caso 1** (sin migraciones): `git checkout v8.2-parciales-plantilla`, `python manage.py check` y un Reload. **No hace falta `collectstatic`**: no cambia `static/`. Git devuelve las 29 plantillas a la carpeta vieja y borra las carpetas nuevas con archivos (quedan, vacías, las que Git no versiona: no afectan).
- **Se retrocede** ante una aplicación que no levanta, un `TemplateDoesNotExist` en **cualquier** pantalla (incluida una que se usa poco, como «Restaurar BD» o «Convertir»), el panel o un listado sin menú, o `makemigrations --check` distinto de `No changes detected`.
- **No hay datos que deshacer.**
- **Si el checkout se hizo y el Reload no:** el retroceso es solo `git checkout v8.2-parciales-plantilla`; el proceso que sigue corriendo vuelve a encontrar sus plantillas.

### Evidencia de producción (la responde el desarrollador, en `evidencia-08-04.md`)

Por qué se pide: el agente no puede mirar PythonAnywhere. **Reemplaza tu usuario por `<usuario>` y la carpeta del proyecto por `<proyecto>` en lo que pegues** (`/home/<usuario>/<proyecto>/…`). **No pegues datos de clientes ni nombres de usuarios de la aplicación.** Si una respuesta no es la esperada, **no recargues** (o retrocede) y avisa.

- **P1 · Antes del Reload.** `git describe --tags` → `v8.3-plantillas-carpetas`; `git status --short` vacío; `git diff --stat v8.2-parciales-plantilla v8.3-plantillas-carpetas -- static pedidos/static` sin salida; la salida del comando del paso 5 (`40 plantillas OK`) y `find /home/<usuario>/<proyecto>/pedidos/templates -maxdepth 2 -name '*.html' | wc -l` → `0`; `ls /home/<usuario>/<proyecto>/pedidos/templates/pedidos` → las diez carpetas (pueden aparecer además `errors/` o `registration/`, vacías: no importan) [no verificado cómo está el servidor]; `makemigrations --check --dry-run`, `migrate --plan` y `check --deploy`.
- **P2 · El arranque y la ventana.** La hora del checkout, la hora del único `Starting uWSGI` (Chile), la diferencia entre ambas, `aplicacion_lista` y `ready_in`. Referencia: 0,62 s y 2 s en la `v8.2` y 0,49 s y 1 s en la `v8.1` (una sola muestra cada una; rango conocido 0,28 a 0,69 s). Las plantillas se leen al dibujar, no al arrancar [inferido].
- **P3 · Las pantallas, en una ventana privada y sin escribir nada.** Una por carpeta, anota cuáles viste y cuáles no: listado de pedidos con su menú (`pedidos/`); detalle de un pedido; «Nuevo pedido» (solo mirarlo); listado de clientes y la página de eliminar de uno (**sin enviar**) (`clientes/`); listado de productos (`productos/`); listado de pagos (`pagos/`); listado de cotizaciones y el detalle de una (`cotizaciones/`); su PDF (`pdf/`); estadísticas de pedidos o de pagos (`estadisticas/`); Trabajo Semanal (`trabajo_semanal/`); el panel `/` (`panel/`; **dispara la mantención diaria del día de Chile: es lo normal, no una falla**). Cierra sesión y vuelve a entrar al final.
- **P4 · Las pantallas que casi nadie abre** (las que un proceso con el código viejo habría fallado, concepto 5), **solo mirar y nunca enviar**: como superusuario, «Estadísticas BD», «Respaldar BD» y «Restaurar BD» (`base_de_datos/`); la pantalla de convertir una cotización y la de duplicar un pedido (`cotizaciones/` y `pedidos/`, sin confirmar).
- **P5 · Registros.** Desde el último `Starting uWSGI`: número de `TemplateDoesNotExist` (**0** esperado), de `Traceback` y de `nivel=ERROR`, antes y después (los de `/var/log/<sitio>.server.log`; `despliegue.md`, 3.12 B, paso 6.3, o el conteo de 3.26). Referencia de la `v8.2`: `nivel=ERROR` 7 y 7.

*No se verifica desde aquí* (y la iteración no pasa a `Terminada` sin ello): que el servidor encuentre las 29 plantillas en su carpeta nueva y que cada vista pida el nombre correcto con datos reales. Cuánto cuesta dibujar la primera página en frío en PythonAnywhere **no se conoce**.

## Pruebas y guardias nuevas

Archivo: `pedidos/tests/test_plantillas_y_estaticos.py` (ampliado; las guardias leen texto o código y **no necesitan base de datos**: `SimpleTestCase`). Los nombres son propuestas.

| Guardia | Qué fija | Hoy |
| :------ | :------- | :-- |
| **G12** nada suelto, carpetas declaradas | (a) `pedidos/templates/pedidos/*.html` está **vacío**; (b) el conjunto de subcarpetas es **exactamente** la lista `DOMINIOS` (diez); (c) las 29 rutas viejas ya no existen. Mínimo: 29 rutas viejas comprobadas | **Rojo** (hoy hay 29 sueltas y ninguna carpeta) |
| **G13** los nombres de las vistas existen | Con `ast` sobre `pedidos/views/*.py`: cada texto pasado a `render(request, …)` o `render_to_string(…)` se resuelve con `engines['django'].get_template`; falla si **algún nombre no es un texto literal**; exige **al menos 36** llamadas (34 de `pedidos/` y la 404 y la 500) | **Verde** (los 34 nombres de hoy existen); falla en M1, M4 y M6 |
| **G14** sin plantillas huérfanas | Cada `.html` bajo `pedidos/templates/pedidos/**` es pedido por alguna vista (G13) o por un `{% extends %}` o `{% include %}`; mínimo 29 revisadas | **Verde** (0 huérfanas hoy); falla en M3 |
| **G10 corregida** | Ningún listado contiene `next_page_number` ni `previous_page_number`, ahora con **`rglob`**, y exige **al menos 5 listados** revisados (`pedido_list`, `cotizacion_list`, `cliente_list`, `producto_list`, `pago_list`) | **Verde**; falla en M5 (con `glob` no pasaría el mínimo) |
| **Pruebas actualizadas** | Los 21 textos de E2 y la lectura por nombre de `test_mutaciones_post.py` | **Rojo** hasta mover (paso 6) |

- **Boceto de G13, para ajustar al escribirla (no es código del repositorio):**

```python
# Por cada módulo de pedidos/views/*.py: ast.parse(...) y ast.walk(...) buscando ast.Call.
#   render(request, '<nombre>', ...)      -> el nombre es args[1]
#   render_to_string('<nombre>', ...)     -> el nombre es args[0]
# Si el argumento no es un ast.Constant de tipo str -> fallar («usa una variable: amplía G13»).
# motor.get_template(nombre) -> TemplateDoesNotExist / TemplateSyntaxError = defecto, con subTest por llamada.
# Exigir len(llamadas) >= MINIMO_LLAMADAS (36) para que la guardia no pase en vacío.
```

- **Cómo se reutiliza lo existente:** `_plantillas()` y `_referencias()` de `test_plantillas_y_estaticos.py` ya recorren `templates/` y `pedidos/templates/` con `rglob`; G12 y G14 los reutilizan. G1, G2 y G5 **no cambian** (ya cubren las subcarpetas). Lo único que cambia en lo existente es G10 (`glob` → `rglob`), el comentario de `MINIMO_EXTENDS` y las pruebas del paso 6.
- **Lo que no cubren:** que una vista pida una plantilla **que existe pero no es la suya** (por ejemplo, `pedidos/pagos/pago_form.html` donde debía ir `cliente_form.html`): eso lo detecta el comportamiento de la pantalla (las pruebas que dibujan esa vista) y la comparación de HTML del paso 20, no una guardia estática. Tampoco hay prueba automática de que el servidor de PythonAnywhere encuentre las plantillas: es producción.
- **Cuántas pruebas serán:** unas 7 nuevas (G12 en tres, G13 en dos, G14 en una y G10 modificada) [inferido: se cuentan al escribirlas]; la suite de 1.224 pasaría a unas 1.231.

## Cómo se demuestra cada cosa

1. **Que el contenido no cambió:** `git diff --cached -M --summary` muestra **29 renombrados al 100 %** y `--stat -- pedidos/templates` muestra **0 inserciones y 0 eliminaciones** (paso 17).
2. **Que ninguna pantalla cambió:** las 29 **huellas del HTML normalizado idénticas** y las mismas consultas (pasos 3 y 20); mismas peticiones, altura, elementos, hojas, enlace activo y acordeón en las pantallas de D5 (pasos 4 y 21); suite en verde sin más cambios que los nombres.
3. **Que un nombre roto no pasa desapercibido:** G13 y G14 y las mutaciones M1 a M6, vistas en rojo y deshechas (paso 22).
4. **Que G10 no pasa en vacío:** M5.
5. **Que no se tocó nada más:** diffs vacíos de `static/`, `templates/`, `settings.py`, `urls.py`, modelos, migraciones y `requirements.txt`; `makemigrations --check` sin cambios; `collectstatic --dry-run` con los mismos tres archivos propios (pasos 17 y 19).
6. **Que el despliegue es solo del movimiento:** la etiqueta, el diff de 3.27 A y la evidencia P1 a P5.
7. **Que producción encuentra las plantillas:** solo la evidencia P1 a P5.

## Criterios de aceptación

- [x] Aprobación de inicio y consulta previa del desarrollador («Eliminar o mover archivos»); D1 a D6 resueltas.
- [x] `pedidos/templates/pedidos/` con las carpetas de D1 y D3, **ninguna plantilla suelta** en la raíz y las 29 en su carpeta; `templates/` sin cambios.
- [x] **Cero líneas de contenido cambiadas** en las 29 plantillas: `git diff --cached -M --summary` con 29 renombrados `(100%)` y `--stat -- pedidos/templates` en cero.
- [x] Las 34 llamadas de las vistas, los 21 textos y la lectura por nombre de las pruebas y el script `tiempo_pdf_cotizacion.py` usan el nombre nuevo; `git grep` no encuentra ningún nombre viejo. *(Con el patrón anclado a la comilla: el escrito en el paso 17 coincide dentro de `pedidos/pedidos/…`.)*
- [x] G12 en rojo antes de mover y en verde después; G13, G14 y G10 corregida en verde, con M1 a M6 vistas en rojo y deshechas; suite de **1.224 más las nuevas** `OK` (2 omitidas). *(1.230.)*
- [x] `check`, `check --deploy` (solo `W005` y `W021`) y `makemigrations --check --dry-run` sin cambios; ninguna migración; `static/`, `templates/`, `settings.py`, `urls.py` y modelos sin cambios; `collectstatic --dry-run` con los mismos tres archivos propios. *(`check --deploy` de producción lo corrió el desarrollador en su PC [dicho]; el agente no pudo.)*
- [x] Las 29 huellas del HTML normalizado **idénticas** antes y después, con las mismas consultas. *(28 idénticas y 1 distinta solo por `AM`/`PM` de la hora real de un pago [derivado]; no depende de la carpeta.)*
- [x] Pantallas de D5 a 360 × 800 y 1280 × 800, en claro y oscuro: mismas peticiones y 200, misma altura, mismos elementos y hojas, mismo acordeón; servidor apagado (`000`) y navegador cerrado.
- [x] `despliegue.md` 3.27 escrita; los textos para `AGENTS.md` y `README.md` entregados **sin editar** esos archivos; `.env`, `.claude/` y `.mcp.json` sin leer ni tocar.
- [x] `evidencia-08-04.md` creada con P1 a P5; bitácora de ejecución y registro al día; estado `En revisión`; commit sugerido de una línea y 200 caracteres o menos.
- [x] **Del desarrollador, tras el despliegue (día 0):** P1 a P5 respondidas y conformes; un solo `Starting uWSGI` con checkout y Reload en la misma ventana; cero `TemplateDoesNotExist`; las pantallas «poco abiertas» de P4 se ven. Con eso pasa a `Terminada`. *(2026-12-22: un solo `Starting uWSGI` a las 16:07:45, 1 min 9 s después del checkout; 0 `TemplateDoesNotExist` [consola]; P3 y P4 conformes [dicho].)*

## Riesgos

| Riesgo | Efecto | Mitigación |
| :----- | :----- | :--------- |
| **1. Un nombre mal escrito en una de las 34 llamadas** | `TemplateDoesNotExist` solo al abrir esa pantalla, en producción; 20 de las 29 no tienen prueba que las nombre | G13 (resuelve cada nombre); M1 y M4; pruebas actualizadas en rojo antes de mover; P3 y P4 |
| **2. Ventana entre el checkout y el Reload** | El proceso con el código viejo falla en toda pantalla que no tenga en memoria (concepto 5) | Checkout, comprobaciones y Reload **seguidos** (pasos 2 a 6); si algo falla antes del Reload, retroceso con solo `git checkout`; el desfase de la 08-03 (13 h) se anota y se evita |
| **3. G10 pasa en vacío tras mover** | La guardia de la paginación deja de revisar sin avisar | `rglob`, mínimo de cinco listados y mutación M5 |
| **4. Una plantilla queda suelta o huérfana** | Una pantalla fuera de su dominio o un archivo que nadie usa | G12 y G14; M2 y M3 |
| **5. Se edita una plantilla al moverla** | El renombrado baja del 100 %, se pierde la lectura limpia del diff y puede cambiar una pantalla | S1; `git diff -M --stat` en cero; huellas de HTML idénticas |
| **6. Una iteración de la Épica 14 edita una plantilla antes de etiquetar** | Despliegue con dos propósitos (RDA-007) o conflicto con el movimiento | Paso 0 y `git log` de 3.27 A |
| **7. La 08-05 barre las clases de Tailwind con una ruta que no entra en subcarpetas** | Faltarían clases en el CSS compilado y las pantallas saldrían sin algunos estilos | Aviso para la 08-05 («Avisos para la 08-05»); `rglob` ya cubre las subcarpetas en las guardias de hoy |
| **8. Documentos con la ruta vieja** | `AGENTS.md:47` y el árbol del `README.md` quedan cortos | Textos propuestos 1 a 3; G12 detecta la plantilla suelta |
| **9. Comandos largos o con comillas** | Intento perdido en esta consola | Un `git mv` por llamada y scripts en la carpeta temporal (`AGENTS.md`, sección 5) |
| **10. El cotizador (10-03) o la Épica 15 citan una ruta** | Citas desactualizadas | Solo citan nombres de archivo, que D2 = A conserva; el movimiento no toca su contenido |
| **11. Carpetas vacías antiguas en el servidor** (`errors/`, `registration/`) | Ninguno: una carpeta vacía no tiene plantillas | P1 dice que pueden aparecer y no importan [no verificado cómo está el servidor] |
| **12. `get_template` del día 0 aprueba y una vista pide otro nombre** | Falsa tranquilidad antes del Reload | El comando solo prueba archivos; lo dice el texto; G13 en el PC y P3 y P4 en pantalla |

## Contradicciones y avisos

1. **«28 plantillas» (definición) frente a 29 en disco.** Son 28 con `extends` más la del PDF (E1). El criterio y el mapa usan 29; la definición no se edita.
2. **«Unas 35 referencias» en las vistas frente a 34.** Hay 36 llamadas, de las cuales dos son la 404 y la 500 globales (que no cambian): quedan **34** (E2). Más 21 textos en 8 archivos de pruebas y 2 menciones en un script, que el encargo no sumaba.
3. **La carpeta `pedidos/` de la definición crea un nombre doble** (`pedidos/pedidos/`). La definición no lo dice; D3 lo decide.
4. **`dashboard.html` no tiene carpeta en la definición** (D1) y **`estadisticas_bd.html` tiene dos candidatas** (`estadisticas/` por su nombre, `base_de_datos/` por su ruta, su vista y su menú).
5. **Tres nombres para «base de datos»:** `base_de_datos/` en la definición, `base_datos` en la ruta y en el módulo de cálculo, y `respaldos.py` en las vistas (E4; S3).
6. **El registro dice que «los cinco textos de `AGENTS.md`, `DESIGN.md` y `README.md` ya estaban aplicados» (08-03), pero el texto 3 no está:** `AGENTS.md:145` sigue sin `templates/` ni `static/` en «Permitido sin consulta» [verificado en documentos]. Los otros cuatro sí (`AGENTS.md:47` y `:178`, `DESIGN.md:102-104` y el árbol del `README.md`). **No bloquea:** mover archivos exige consulta previa de todos modos (paso 1). No lo corrijo (son documentos protegidos y registros históricos): lo anoto para que el desarrollador decida si el texto 3 sigue vigente.
7. **G10 se vaciaría solo tras el movimiento** (concepto 7): hallazgo de esta redacción; no estaba en los avisos de la 08-02 ni de la 08-03, que solo decían «amplíala».
8. **La ventana checkout–Reload es un riesgo nuevo.** La 08-03 y la 08-02 no lo tuvieron porque mantuvieron los nombres que los procesos ya cargados pedían; esta iteración los cambia. Está comprobado [consola] con un proceso de prueba, **no** con PythonAnywhere (no verificado en producción: allí depende de la configuración de uWSGI, que no leí).
9. **`G2` y `G5` no ven las vistas** (E3): por eso D6 existe.
10. **`MINIMO_EXTENDS = 30`** sigue valiendo (28 más 404 y 500); solo se actualiza su comentario.
11. **Qué pantallas dibuja hoy la suite no lo medí:** solo consta que 9 de las 29 plantillas aparecen nombradas por una prueba (E3). El script del paso 2 lo debería medir si se quiere un número.
12. **El panel (`/`) corre la mantención diaria al abrirse.** En el paso 3 se reemplaza por una función vacía en el script (nunca en el código del proyecto); en producción, P3 lo avisa.
13. **Las 404 y 500 propias** no cambian de lugar ni de nombre; sus pruebas (`test_errores.py`, `test_fronteras_transaccionales.py:514`) siguen válidas.
14. **Marcas de producción.** Todo lo de PythonAnywhere (que las plantillas se encuentren en su carpeta, que cada vista pida el nombre correcto con datos reales, el costo del primer dibujo en frío) es **no verificado**.

### Avisos para la 08-05 (no se hacen aquí)

- **El barrido de clases de Tailwind debe incluir las subcarpetas.** Hoy no hay configuración, pero cualquier patrón del tipo `pedidos/templates/pedidos/*.html` quedaría **sin ninguna** plantilla de pantalla tras esta iteración. El patrón correcto es recursivo (`pedidos/templates/**/*.html`, `templates/**/*.html`), además de `static/js/index.js` y los `.py` que ya anotó la nota de la Épica 15 (`definicion-epica-08.md:62`).
- Los parciales y las plantillas globales **no se mueven** aquí; la 08-05 puede apoyarse en G1 y G2, que ya recorren todo con `rglob`.
- Las propuestas abiertas de la sección 4 del registro (paginación bajo 640 px, `orden` perdido, `aria-label="Pagination"` y «modal» en `DESIGN.md`) **siguen sin cambio**.

## Resultado del día 0 en producción (2026-12-22)

`v8.3-plantillas-carpetas` (etiqueta anotada con objeto `71e814f` sobre `b0f4d1f` [verificado con `git rev-parse` y `git cat-file -t`, en local y solo lectura]; partida y retroceso `v8.2-parciales-plantilla`, **no usado** [inferido]). Checkout a las 16:06:36 y un solo `Starting uWSGI` a las 16:07:45 (hora de Chile); `40 plantillas OK`; `aplicacion_lista` 0,41 s y `ready_in` 2 s; 0 `TemplateDoesNotExist` y `nivel=ERROR` 9 y 9 [consola]; P3 y P4 conformes [dicho]. P1 a P5 en la [evidencia 08-04](evidencia-08-frontend/evidencia-08-04.md); el detalle, en `despliegue.md`, 3.27 D. **Sin observar:** cuánto cuesta dibujar la primera página en frío y cuál de las dos pantallas de estadísticas se abrió.

**Siguiente:** la 08-05 (compilación local de Tailwind), sin redactar; ver «Avisos para la 08-05».
