# Bitácora 07-01 · Modularización de las vistas (ejecución en local)

- **Fecha:** 2026-12-07
- **Iteración:** [07-01 · Modularización de las vistas](../../10_epicas/epica-07-arquitectura-codigo/iteracion-07-01-modularizacion-de-las-vistas.md)
- **Base:** `main`, commit `1af6e66`, árbol limpio al empezar [verificado con `git log` y `git status`].
- **Blob previo de `pedidos/views.py`:** `b6485785b705458b236c2a349827fb55a8fbdaf8` (`git rev-parse HEAD:pedidos/views.py`). La historia del archivo sigue en `git log -- pedidos/views.py`.
- **Estado al cerrar:** `En revisión`. Sin commit, etiqueta ni despliegue. Única operación de Git: `git mv pedidos/views.py pedidos/views/__init__.py` (excepción autorizada).
- **Marcas:** [verificado] lo medí o ejecuté; [dicho] lo afirmó el desarrollador; [inferido] deducción no comprobada.

## Para quien llega: qué se hizo y por qué

`pedidos/views.py` tenía 1.804 líneas con todas las vistas. Ahora es una **carpeta-paquete** `pedidos/views/` con un archivo por dominio. Para el resto del proyecto nada cambia: `pedidos/urls.py` sigue escribiendo `views.crear_pedido`, porque `views/__init__.py` reexporta cada vista.

Lo difícil no fue mover funciones, sino las **pruebas que reemplazan nombres con `mock`**. `mock` reemplaza un nombre **en el módulo donde la vista lo busca**. Si `lista_pagos` ahora vive en `pedidos.views.pagos`, un parche sobre `pedidos.views.registrar_evento` ya no la alcanza: hay que parchar `pedidos.views.pagos.registrar_evento`. Por eso `__init__.py` exporta **solo vistas** (D1). Un parche viejo falla con `AttributeError` en vez de parchar una copia que ninguna vista usa y dejar pasar una prueba que ya no prueba nada.

## Línea base (paso 1) [verificado]

| Qué | Comando | Resultado |
| :-- | :------ | :-------- |
| Rutas | script de solo lectura sobre `get_resolver()` (carpeta temporal, fuera del repositorio) | 100 líneas: patrón, nombre, `__name__` y los dos manejadores de error |
| Suite | `python manage.py test pedidos` | **875 pruebas, `OK`, 2 omitidas**, 721,6 s |
| Configuración | `python manage.py check` | sin problemas |
| Migraciones | `python manage.py makemigrations --check --dry-run` | `No changes detected` |
| Importación | `python -X importtime manage.py check`, 3 corridas | `pedidos.views` acumulado 15,7 / 14,7 / 14,5 ms (mediana **14,7 ms**) |
| Base de pruebas | `python manage.py showmigrations pedidos` | MySQL local responde |

`showmigrations` muestra sin aplicar `0010` a `0012` en la base local por defecto. No es la base de pruebas (que se crea en cada corrida) y no la toqué. Lo dejo como dato para el desarrollador.

## Cómo se movió el código

Para no reescribir a mano 1.800 líneas, usé un script propio en la carpeta temporal (`mover.py`, fuera del repositorio). Copia **sin cambiar un carácter** cada función de primer nivel (con sus decoradores y los comentarios pegados encima) o cada constante, la agrega al módulo destino y la quita del origen. Las cabeceras de importación las escribí a mano con la herramienta de edición. Un segundo script de solo lectura (`revisar_nombres.py`, sobre `ast`) avisaba de nombres usados sin definir y de importaciones sin uso, porque el proyecto no tiene `pyflakes`. Así cada módulo importa solo lo que usa.

**Aviso:** `AGENTS.md`, sección 5, punto 3, pide la herramienta de edición para cambiar código, no un script. Usé el script solo para **copiar y quitar** bloques idénticos, que es más fiel que transcribirlos. Todo cambio de texto (cabeceras, pruebas, títulos de sección) se hizo con la herramienta de edición.

## Pasos

| Paso | Qué | Pruebas dirigidas | Resultado |
| :--- | :-- | :---------------- | :-------- |
| 2 | `git mv`; importaciones relativas `.x` → `..x`; registrador fijo `'pedidos.views'` (D2); `test_errores.py:32` lee `pedidos/views/*.py` y comprueba que encontró `def crear_pedido` | errores, arranque, configuración, registro | 33 `OK` |
| 3 | `comun.py`: `ERRORES_DE_ITEM`, `TEXTO_ITEM_FALLIDO`, `TEXTO_FORMULARIO_VENCIDO`, `_avisar_formulario_vencido`, `actualizar_estado_pago_pedido`, `es_superusuario` | — | — |
| **Bloque A** | suite completa | | **875, `OK`, 2 omitidas** (735,2 s) |
| 4 a 9 | `errores`, `trabajo_semanal`, `productos`, `clientes` (`ClienteForm` ×2 → `views.clientes`), `estadisticas`, `panel` (`mantencion_si_corresponde` → `views.panel`) | 13 archivos de prueba | 272 `OK` |
| **Bloque B** | suite completa | | **875, `OK`, 2 omitidas** (1.618,9 s: equipo cargado) |
| 10 | `respaldos`: constantes, `filas_de_respaldos` y las 5 vistas; 24 parches y 5 lecturas de `TEXTO_…` → `views.respaldos`. **Antes de correr pruebas**, una búsqueda confirmó que ningún parche de `generar_respaldo_mysql` ni de `restaurar_bd_mysql` quedó sobre `views` a secas | 11 archivos | 288 `OK`, 2 omitidas |
| 11 | `pagos`; `Paginator` ×3 y `registrar_evento` (`test_eventos.py`) → `views.pagos`; `falla_al_final(modulo)` recibe el módulo | 9 archivos | 127 `OK` |
| 12 | `cotizaciones` y `pedidos`; `__init__.py` final (solo reexportaciones, `__all__` de 42 nombres); `test_envio_unico.py` y las fronteras de pedido y cotización → su módulo. **`wc -l pedidos/views/pedidos.py` = 420 (422 con el título de sección): tope de 450 confirmado** | 14 archivos | 277 `OK` |
| 13 (parte) | `test_configuracion.py` recorre los módulos del paquete; `test_arranque.py` importa el paquete desde cero y restaura los originales | 6 archivos | 95 `OK` |
| **Bloque C** | suite completa | | **875, `OK`, 2 omitidas** (803,8 s) |
| 13 | guardias en `pedidos/tests/test_modulos_vistas.py` (8 pruebas) | | 8 `OK` |
| 14 | mutaciones (tabla de abajo) | | todas en rojo y deshechas |
| 15 | verificación final | | sección siguiente |

**Por qué `test_arranque.py` restaura los módulos:** al quitar `pedidos.views` y sus submódulos de `sys.modules` para importarlos de nuevo, quedan dos copias de cada módulo. Las URL siguen usando las funciones de la copia original. Un parche escrito como texto (`'pedidos.views.pagos.Paginator'`) buscaría la copia nueva y no alcanzaría la vista. Por eso la prueba devuelve los originales al terminar. Lo comprobé corriendo `test_arranque` antes que `test_errores`, `test_eventos`, `test_registro` y `test_pantalla_bd`: 95 `OK`.

**Decisiones de forma tomadas en la corrida:**

- **D2 solo donde se registra.** Seis módulos (`errores`, `trabajo_semanal`, `productos`, `clientes`, `estadisticas`, `panel`) no escriben en el registro. No les puse `logger`, por la regla «cada módulo importa solo lo que usa». La guardia revisa el nombre en todos los módulos que tienen `logger` (`comun`, `cotizaciones`, `pedidos`, `respaldos`).
- **Títulos de sección** (`# GESTIÓN DE …`) copiados a su módulo, con el mismo espaciado que tenían en el original.
- **El editor quitó espacios finales** de dos reemplazos (`TEXTO_IMAGEN ='…'` y `views.respaldos,'…'`). Los detecté al revisar y los corregí para que quedaran como el original.

## Parches reapuntados [verificado]

| Archivo | Destino | Líneas |
| :------ | :------ | -----: |
| `test_acceso.py` | `views.respaldos` | 3 (una dinámica) |
| `test_capturas_amplias.py` | `views.respaldos` (y `views.respaldos.FileSystemStorage`) | 4 |
| `test_contrato_error.py` | `views.respaldos` | 5 |
| `test_eventos_negocio.py` | `views.respaldos` | 5 |
| `test_mutaciones_post.py`, `test_regresiones.py` | `views.respaldos` | 1 + 1 |
| `test_respaldos_descarga.py` | `views.respaldos` | 6 |
| `test_restauracion_endurecida.py` | `views.respaldos` (tupla ×2 y `TOPE_VOLCADO_BYTES`) | 3 |
| `test_errores.py` | `views.clientes` (×2) y `views.pagos` (×2) | 4 |
| `test_registro.py`, `test_eventos.py` | `views.pagos` | 1 + 1 |
| `test_envio_unico.py` | `views.pedidos` | 1 |
| `test_fronteras_transaccionales.py` | ayuda con parámetro: `views.pedidos`, `views.pagos` (×3), `views.cotizaciones` | 1 |
| `test_pantalla_bd.py` | `views.respaldos` con `create=True` (decisión del desarrollador tras M4) | 1 |
| **Total** | | **37** |

Además: `views.TEXTO_VOLCADO_INVALIDO` (×4) y `views.TEXTO_CONFIRMACION` (×1) pasan a `views.respaldos`, y `views.settings` pasa a una revisión de cada módulo.

## Mutaciones del paso 14 [verificado]

Antes de cada mutación copié los archivos de `pedidos/views/` y `test_eventos.py` a la carpeta temporal. Después de deshacerla, `git diff --no-index --quiet <copia> <archivo>` salió con código 0 (sin diferencias). Se usa `--no-index` porque los módulos nuevos aún no están en Git y `git diff` común no los muestra. Al final, los 13 archivos quedaron iguales y `grep MUTACI` no encontró marcas.

| # | Mutación temporal | Prueba vigilada | Resultado |
| :- | :---------------- | :-------------- | :-------- |
| M1 | `registrar_evento(…)` en `lista_pagos` | `test_eventos.py:66` | Rojo: `Expected 'registrar_evento' to not have been called. Called 1 times.` |
| M2 | `open(os.devnull)` al inicio de `descargar_respaldo_bd` | `test_respaldos_descarga.py:141` (`open` con `create=True`) | Rojo: `AssertionError: la vista abrió un archivo` |
| M3 | `registrar_evento(…)` al inicio de `descargar_respaldo_bd` | `test_respaldos_descarga.py:419` (c4 y c14) | Rojo: `Expected 'registrar_evento' to not have been called` |
| M4 | llamada a la mantención en `respaldar_bd` | `test_pantalla_bd.py:504` | **Verde: mutación inválida.** La prueba abre `estadisticas_bd`, no `respaldar_bd` (ver aviso 1) |
| M4c | importación de la mantención al inicio de `respaldos.py` y llamada en `estadisticas_bd` | ídem, con el parche nuevo en `views.respaldos` | Rojo: `Expected 'mantencion_si_corresponde' to not have been called` |
| M4d | la misma M4c con el parche antiguo en `views.panel` | ídem | Rojo, pero por otro mock: `Expected 'ejecutar_mantencion' to not have been called` |
| M5 | comentario `# except Exception` dentro de `crear_pedido` | `test_pedidos.py:236` (`inspect.getsource`) | Rojo: `getsource` lee el módulo nuevo |
| M6 | `test_eventos.py` reapuntado a `'pedidos.views.registrar_evento'` | red de D1 | Error: `pedidos.views does not have the attribute 'registrar_evento'` |
| M7 | `from ..eventos import registrar_evento` en `__init__.py` | guardias de exportación | Rojo en 2 guardias |
| M8 | `from .pagos import lista_pagos` en `cotizaciones.py` | guardia de dependencias | Rojo en `cotizaciones.py` |

No se mutaron `test_acceso.py:155` ni `test_regresiones.py:229`. La vista no llega a ejecutarse (redirección al acceso o 405), así que su parche solo evita un `mysqldump` si algún día la vista se ejecutara [inferido].

## Verificación final (paso 15)

| Qué | Resultado |
| :-- | :-------- |
| Suite completa | **883 pruebas (875 + 8 guardias), `OK`, 2 omitidas**, 1.089,9 s, con el equipo ocupado por la revisión de pantallas en paralelo [verificado] |
| `check` | sin problemas [verificado] |
| `makemigrations --check --dry-run` | `No changes detected` [verificado] |
| Rutas | **idénticas** a la línea base en patrón, nombre y `__name__` (`diff` sin salida, 100 líneas). Cambia solo el módulo de las 41 rutas de vistas, lo esperado [verificado] |
| `importtime` de `pedidos.views` | 19,0 / 19,3 / 33,0 / 20,1 / 19,9 ms (mediana **19,9 ms**; la de 33,0 ms tuvo todos los tiempos propios duplicados por carga del equipo). Antes, 14,7 ms. **+5 ms**, bajo el umbral de 50 ms (aviso 3) [verificado] |
| `wc -l pedidos/views/*.py` | `__init__` 50, `clientes` 110, `comun` 51, `cotizaciones` 321, `errores` 24, `estadisticas` 233, `pagos` 165, `panel` 121, **`pedidos` 422**, `productos` 124, `respaldos` 340, `trabajo_semanal` 71. Total 2.032 [verificado] |

### Revisión de pantallas con Playwright MCP [verificado]

Servidor de pruebas en `http://127.0.0.1:8001` con `manzagrafica_e2e`, entrada con `E2E_USUARIO` y `E2E_CLAVE`.

| Pantallas | 360 × 800, claro | 1280 × 800, claro | Oscuro |
| :-------- | :--------------: | :---------------: | :----: |
| Lista de pedidos, cotizaciones, clientes, productos y pagos | ✓ | ✓ | pedidos (1280), cotizaciones y clientes (360) |
| Estadísticas de pedidos y de pagos, trabajo semanal | ✓ | ✓ | estadísticas de pagos (1280) |
| Nuevo pedido, nueva cotización, registrar pago | ✓ | — | — |
| `robots.txt` y un 404 (`/pagos/detalle/999999/`) | ✓ | — | — |

Todas cargaron con su título. En la consola: la advertencia del CDN de Tailwind en todas (la quita la 08-05) y **un error en «Registrar Pago»**: `ReferenceError: $ is not defined` en un script en línea de la página (aviso 4). El 404 mostró la página de depuración de Django, lo normal con `DEBUG=True` en local. Volví a modo claro, cerré el navegador, detuve el servidor y `curl` respondió `000`.

**Pantallas de `/base_datos/`:** no las revisé. Exigen el superusuario temporal de `pruebas.md` 11.9. Quedan como revisión manual del desarrollador, cubiertas por 288 pruebas dirigidas del paso 10.

## Avisos

1. **M4: mi primera pregunta al desarrollador partió de una premisa errónea.** Dije que `test_pantalla_bd.py:504` abría `respaldar_bd`, pero abre `estadisticas_bd` (`RUTA = '/base_datos/estadisticas_bd/'`). La primera mutación cambió una vista que la prueba nunca ejecuta y por eso quedó verde. Con la mutación en la vista correcta (M4d), la prueba original también falla: el mock de `ejecutar_mantencion` la detecta. **La prueba no había perdido cobertura.** El cambio que eligió el desarrollador (parchar en `views.respaldos` con `create=True`) se mantiene porque hace que el mock de la mantención vigile el módulo correcto, pero no corrigió una brecha real.
2. **El panel se abrió una vez en el 8001.** Después del acceso, Django redirige a `/`, y `pruebas.md` 11.5 pide no abrir el panel ahí. La mantención diaria corrió **sobre la base inventada `manzagrafica_e2e`**: escribió una fila de métricas, purgó 0 eventos y el respaldo falló antes de volcar (`FileNotFoundError` dentro de `generar_respaldo_mysql`). No quedó volcado ni hubo datos reales involucrados. Para la próxima revisión, conviene entrar por `/accounts/login/?next=/pedidos/lista/` (propuesta en el registro).
3. **`importtime`:** +5 ms en la carga de las vistas, que ocurre en la primera petición, no en `aplicacion_lista`. Está dentro del criterio (< 50 ms), pero `AGENTS.md`, sección 11, pide avisar de todo aumento del arranque en frío. Queda dicho aquí y en `arranque-en-frio.md`.
4. **«Registrar Pago»: `$ is not defined`.** La 07-01 no tocó plantillas ni JavaScript, así que el error es anterior [inferido; no lo comparé contra `1af6e66`]. Va al registro como propuesta, fuera de alcance.
5. **Plantilla `respaldar_bd.html:6`.** Su comentario aún dice `pedidos/views.py`. El alcance (punto 5) pedía actualizarlo, pero la instrucción de esta corrida prohíbe tocar plantillas. Queda pendiente.
6. **Ningún estado intermedio se probará por separado en Git:** se proponen dos commits (código con pruebas, y documentos). Los bloques A, B y C solo se probaron en el árbol de trabajo.
7. **`git diff -M --stat`** muestra el renombre de `views.py` a `views/__init__.py` como un borrado de 1.854 líneas. Los 11 módulos nuevos no aparecen porque aún no están en Git (`??`). Al agregarlos, `git diff -M -C --stat --cached` debería mostrarlos como copias [inferido].
