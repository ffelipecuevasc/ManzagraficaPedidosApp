# Iteración 07-01 · Modularización de las vistas

- **Estado:** ~~Pendiente~~ ~~En revisión~~ **Terminada (2026-12-15), por instrucción expresa del desarrollador** (excepción a `AGENTS.md`, sección 10, paso 8): desplegada como `v7.1-vistas-modulos` (commit `4daabd0`, objeto de la etiqueta `5d6d268`; partida y retroceso `v6.4-modulo-bd`, `21de5e8`), **con una salvedad:** `importtime` de `pedidos.views` en producción dio **56,1 ms** acumulados (una corrida), sobre los 50 ms que la iteración fijó con medidas locales; ningún módulo suelto pasa de 50 ms (`panel`, el mayor, 36,6 ms) y el umbral de la suma del paquete no se había medido en el servidor (ver «Resultado del día 0»). Historia: ejecutada en local el 2026-12-07 (15 pasos; ~~sin commit ni despliegue~~ **(corregido el 2026-12-15)** con dos commits en `origin/main` [dicho; verificado con `git`, solo lectura]: `a1ae18c` (2026-12-07; mezcla código, pruebas y documentos, aunque su mensaje dice «solo documentos») y `960a7f8` (2026-12-15; corrigió tres comentarios)); [bitácora de ejecución](../../99_bitacora/epica-07-arquitectura-codigo/bitacora-07-01.md); [bitácora de despliegue](../../99_bitacora/epica-07-arquitectura-codigo/bitacora-07-01-despliegue.md)
- **Épica:** 07 · Arquitectura del código ([definición](definicion-epica-07.md))
- **Fase del plan:** 6, subfase 6.4 (antes 06-04; RDA-014)
- **Hallazgos que cierra:** ninguno. Es una refactorización pura (RDA-015).
- **Clase de migración:** ninguna. No se crea, edita ni aplica una migración.
- **Requiere respaldo previo al despliegue:** no (no cambia el esquema ni los datos). El respaldo de los días 1 y 15 sigue su curso normal.
- **Etiqueta propuesta:** `v7.1-vistas-modulos`. Retroceso a `v6.4-modulo-bd`.
- **Ejecución:** en local, apenas el desarrollador la apruebe. ~~**Despliegue:** solo después del 2026-12-15 [dicho].~~ **Despliegue:** hecho el 2026-12-15 a las 11:44 (hora de Chile), el mismo día y después de la mantención de las 10:12:55 [dicho]. ~~El texto «después del 2026-12-15» no precisaba si incluía ese día: [inferido] se leyó como «tras la mantención del día»~~ **(corregido el 2026-12-15, [dicho])** el despliegue se difirió para no mezclarlo con la observación de la primera mantención del día 15, que terminó a las 10:12; se hizo a las 11:44 del mismo día por decisión del desarrollador (aviso 6).
- **Redactada:** 2026-12-07 ([bitácora de redacción](../../99_bitacora/epica-07-arquitectura-codigo/bitacora-07-01-redaccion.md)).

## Objetivo

Convertir `pedidos/views.py` (un archivo de 1.804 líneas) en el paquete `pedidos/views/`, con un módulo por dominio, **sin cambiar el comportamiento**: las mismas rutas con los mismos nombres, las mismas respuestas, las mismas líneas de registro y la misma suite de pruebas en verde.

## Cómo se lee este documento

- **[verificado]:** lo medí en el repositorio el 2026-12-07, en `main`, commit `df3fa5f`, con el comando que se cita.
- **[dicho]:** lo afirmó el desarrollador y no lo pude comprobar desde el repositorio.
- **[inferido]:** es una deducción mía, razonada pero no comprobada.
- Los bloques marcados «no es código del proyecto» son ejemplos para entender una idea. No se copian tal cual.

### Para quien llega: qué es un «paquete» de Python

Un módulo es un archivo `.py`. Un **paquete** es una carpeta con un archivo `__init__.py`. Cuando el código hace `from pedidos import views`, a Python le da lo mismo que `views` sea `views.py` o la carpeta `views/`: en el segundo caso ejecuta `views/__init__.py` y lo que ese archivo define (o importa) es lo que se ve como `views.algo`.

Eso permite partir el archivo **sin tocar** `pedidos/urls.py` (que usa `views.crear_pedido`) ni `PedidosApp/urls.py` (que usa el texto `'pedidos.views.error_404'`): basta con que `views/__init__.py` reexporte esos nombres.

```python
# Ejemplo: no es código del proyecto.
# pedidos/views/__init__.py
from .clientes import lista_clientes, crear_cliente   # urls.py sigue viendo views.lista_clientes
```

## Qué pasa hoy (evidencia)

### E1. Tamaño y forma de `views.py` [verificado]

| Cifra | Valor | Comando |
| :---- | ----: | :------ |
| Líneas | 1.804 | `wc -l pedidos/views.py` |
| Funciones y clases de primer nivel | 50 | `grep -cE '^(def\|class\|async def) ' pedidos/views.py` |
| `transaction.atomic` | 11 | `grep -c 'transaction.atomic' pedidos/views.py` |
| Llamadas a `registrar_evento` | 13 (más la línea de importación: 14 apariciones) | script de solo lectura con `ast` (bitácora de redacción) |

Líneas por dominio (de la primera línea de decorador al final de cada función; sin importaciones ni constantes), medidas con un script de solo lectura sobre el árbol `ast` de `views.py`:

| Dominio | Líneas | Funciones |
| :------ | -----: | :-------- |
| Pedidos | 386 | `crear_pedido`, `editar_pedido`, `eliminar_pedido`, `detalle_pedido`, `cambiar_estado_pedido`, `lista_pedidos`, `duplicar_pedido`, `actualizar_estado_pago_pedido` y los tres avisos `_abono_devuelto`, `_avisar_si_se_pierde_la_imagen`, `_avisar_formulario_vencido` |
| Cotizaciones | 279 | `lista_`, `crear_`, `editar_`, `detalle_`, `eliminar_cotizacion`, `convertir_a_pedido`, `exportar_cotizacion_pdf` |
| Respaldos y base de datos | 271 | `es_superusuario`, `_origenes_de_respaldos`, `_texto_de_rotacion`, `filas_de_respaldos`, `respaldar_bd`, `descargar_respaldo_bd`, `generar_respaldo_bd`, `restaurar_bd`, `estadisticas_bd` |
| Pagos | 138 | `lista_`, `ingresar_`, `editar_`, `eliminar_`, `detalle_pago` |
| Estadísticas de pedidos | 123 | `estadisticas_pedidos` |
| Panel | 104 | `dashboard` |
| Productos | 97 | seis vistas, con `api_crear_producto_rapido` |
| Estadísticas de pagos | 95 | `estadisticas_pagos` |
| Clientes | 87 | cinco vistas, con `api_crear_cliente_rapido` |
| Trabajo semanal | 60 | `trabajo_semanal` |
| Errores y `robots.txt` | 9 | `error_404`, `error_500`, `robots_txt` |

Las cifras coinciden con las que entregó el desarrollador.

**No hay vistas de «acceso».** El ingreso es `LoginView` de Django, declarado en `PedidosApp/urls.py` [verificado]. La lista de dominios de la definición se corrige (D3).

### E2. Lo que comparten varios dominios [verificado, mismo script]

| Nombre | Lo usan |
| :----- | :------ |
| `actualizar_estado_pago_pedido` | `crear_pedido`, `editar_pedido`, `convertir_a_pedido`, `ingresar_pago`, `editar_pago` (2 veces), `eliminar_pago`: 7 llamadas en 6 vistas de 3 dominios |
| `ERRORES_DE_ITEM` y `TEXTO_ITEM_FALLIDO` | `crear_pedido`, `editar_pedido`, `crear_cotizacion`, `editar_cotizacion` |
| `_avisar_formulario_vencido` (con `TEXTO_FORMULARIO_VENCIDO`) | `crear_pedido`, `crear_cotizacion`, `ingresar_pago` |
| `es_superusuario` | las 5 vistas de la base de datos |

Si esos nombres quedaran dentro de, por ejemplo, el módulo de pedidos, el módulo de pagos tendría que importar desde el de pedidos y el de pedidos quizá desde el de pagos: eso es una **importación circular**, que en Python falla o deja nombres a medio definir según el orden de carga. Por eso van a un módulo común del que todos importan y que no importa a ninguno (D3 y paso 2).

### E3. El nombre `base_datos` ya está ocupado [verificado]

Existe `pedidos/base_datos.py` (lógica del módulo de base de datos de la 06-04) y `views.py` lo importa (`from . import base_datos, envio_unico`). Si el módulo de vistas se llamara `pedidos/views/base_datos.py`, dentro del paquete `views` habría dos cosas con el mismo nombre y una importación relativa podría resolver la equivocada. El módulo de vistas se llama **`respaldos.py`**.

### E4. Las pruebas parchan nombres «a través de» `pedidos.views` [verificado]

`mock.patch` reemplaza un nombre **en el módulo donde se busca**, no en el módulo donde se definió. Hoy todas las vistas viven en `pedidos.views`, así que `mock.patch('pedidos.views.registrar_evento')` alcanza a todas. Cuando `crear_pedido` viva en `pedidos.views.pedidos`, buscará `registrar_evento` en **su** módulo, y el parche puesto en `pedidos.views` dejará de tener efecto.

```python
# Ejemplo: no es código del proyecto.
# Antes: la vista busca registrar_evento en pedidos.views → el parche la alcanza.
mock.patch('pedidos.views.registrar_evento')
# Después: la vista lo busca en pedidos.views.pedidos → hay que parchar ahí.
mock.patch('pedidos.views.pedidos.registrar_evento')
```

**Conteo** [verificado con búsquedas en `pedidos/tests/`]:

| Forma | Líneas |
| :---- | -----: |
| `mock.patch('pedidos.views.X')` (texto) | 7 |
| `mock.patch.object(views, 'X', …)` (incluye la dinámica de `test_acceso.py:187` y `views.FileSystemStorage`) | 28 |
| `mock.patch.object(objetivo, …)` con `views` dentro de una tupla (`test_restauracion_endurecida.py:172-173`) | 2 |
| **Total** | **37** |

La limpieza documental de hoy midió 35 porque su búsqueda no veía la forma con tupla; con ella, la cifra del desarrollador (37) cuadra. La definición de la épica se corrige con una nota.

**Además de parches, las pruebas leen atributos de `views` que no son vistas** [verificado, `grep -ohE "\bviews\.[A-Za-z_]+"`]: `views.TEXTO_VOLCADO_INVALIDO` (4), `views.TEXTO_CONFIRMACION` (1) y `views.settings` (1, `test_configuracion.py:49`). Con D1 esos nombres dejan de estar en `pedidos.views` y fallan con `AttributeError`; se reapuntan a `views.respaldos` (los textos) o se reescribe la prueba (`settings`, paso 13).

### E5. Pruebas que leen el código como texto [verificado]

- `test_errores.py:32` lee `pedidos/views.py` como texto para comprobar que no queda `transaccion_segura`. Con el paquete, el archivo no existe y la prueba **falla** con `FileNotFoundError`. Debe leer todos los `.py` de `pedidos/views/`.
- `inspect.getsource(views.X)` en `test_fronteras_transaccionales.py` (6 usos), `test_pedidos.py:236` y `test_duplicar_items.py:189`: como `views.X` seguirá siendo la misma función (reexportada), `getsource` devuelve el código **nuevo** de su módulo. Siguen vigilando [inferido: así funciona `inspect`; se comprueba en el paso 14 con una mutación].
- `test_arranque.py:17-19` hace `importlib.reload(pedidos.views)` y comprueba que WeasyPrint no se cargó. Con un paquete, `reload` vuelve a ejecutar solo `__init__.py`, y los submódulos quedan en caché: la prueba pasaría **aunque** un submódulo importara WeasyPrint arriba [inferido]. Se ajusta en el paso 13 para quitar `pedidos.views` y sus submódulos de `sys.modules` antes de importar.

### E6. El nombre del registrador está fijado en pruebas y en producción [verificado]

`views.py` usa `logging.getLogger(__name__)`, que hoy da `pedidos.views`. Las pruebas lo afirman literalmente (`test_fronteras_transaccionales.py:87` y `test_pedidos.py:228` comparan `r.name == 'pedidos.views'`; `test_registro.py` arma la línea `registrador=pedidos.views`), y las guías de lectura de `server.log` filtran por ese texto. En un submódulo, `__name__` sería `pedidos.views.pedidos`. D2 fija el nombre.

### E7. Qué mide `aplicacion_lista` [verificado en `docs/operacion/arranque-en-frio.md:114`]

La línea `aplicacion_lista` mide desde que Python importa `pedidos` hasta `PedidosConfig.ready()`. **Las vistas no se importan ahí**: se cargan con las URL, en la primera petición. Por eso `aplicacion_lista` no debería moverse con esta iteración, y la medida que sí ve el cambio es `python -X importtime manage.py check` (que carga las URL). Referencia de la 05-01: `pedidos.views` ≤ 6 ms acumulados, umbral de 50 ms [verificado en el documento]. `aplicacion_lista` local de referencia: 0,15 s [verificado en el documento].

## Alcance

1. Crear `pedidos/views/` con `git mv` (para que Git conserve la historia del archivo) y repartir las funciones en estos módulos:

   | Módulo | Contenido | Estimado [inferido] |
   | :----- | :-------- | ------------------: |
   | `comun.py` | `actualizar_estado_pago_pedido`, `ERRORES_DE_ITEM`, `TEXTO_ITEM_FALLIDO`, `_avisar_formulario_vencido`, `TEXTO_FORMULARIO_VENCIDO`, `es_superusuario` | ≈ 60 |
   | `pedidos.py` | las vistas de pedidos y sus avisos propios (`_abono_devuelto`, `_avisar_si_se_pierde_la_imagen`, `TEXTO_IMAGEN`, `TEXTO_ABONO_AL_EDITAR`) | ≈ 400 |
   | `cotizaciones.py` | las siete vistas de cotizaciones | ≈ 310 |
   | `respaldos.py` | las vistas de la base de datos, sus constantes y `filas_de_respaldos` | ≈ 320 |
   | `pagos.py` | las cinco vistas de pagos | ≈ 165 |
   | `estadisticas.py` | `estadisticas_pedidos` y `estadisticas_pagos` | ≈ 245 |
   | `panel.py` | `dashboard` | ≈ 125 |
   | `productos.py`, `clientes.py`, `trabajo_semanal.py` | sus vistas | ≈ 120, 110, 80 |
   | `errores.py` | `error_404`, `error_500`, `robots_txt` | ≈ 25 |
   | `__init__.py` | solo reexportaciones (D1) | ≈ 50 |

   El estimado suma las líneas de E1 más las importaciones que necesita cada módulo; el valor real se mide en cada paso.
2. Reapuntar los 37 parches y los 6 accesos a atributos de E4 al módulo donde se usa cada nombre.
3. Ajustar las tres pruebas de E5 que dependen de que `views` sea un archivo.
4. Agregar pruebas guardia (paso 13) que fijan la forma nueva.
5. Actualizar las referencias vivas a `pedidos/views.py` fuera de `_planificacion/`: el comentario de `pedidos/templates/pedidos/respaldar_bd.html:6`, la cabecera de `scripts/diagnostico/tiempo_pdf_cotizacion.py:4`, `docs/operacion/arranque-en-frio.md:97` (con la cifra nueva de `importtime`) y una sección nueva en `docs/operacion/despliegue.md`. Las secciones antiguas de `despliegue.md` (13 menciones) quedan como registro histórico [verificado: `AGENTS.md`, `README.md` y `DESIGN.md` no nombran `views.py`, búsqueda con Grep].
6. En `_planificacion/`, las citas con número de línea de `views.py` (`views.py:NNN`) **no se reescriben**: se agrega una sola nota en la definición de la épica que dice que esas citas se refieren al archivo anterior a `v7.1-vistas-modulos`.

## Fuera de alcance

- Mover lógica de negocio a servicios o selectores: 07-02. Aquí **ninguna función cambia por dentro**: se copia tal cual a su módulo.
- Cambiar `float(` por `Decimal` (AUD-02-015): 07-02.
- Quitar la importación sin uso de `HistorialBD` (propuesta del cierre de la 06-04): se ve en el paso donde se crean los módulos, y como cada módulo importa solo lo que usa, desaparece sola. No es una corrección aparte [inferido].
- Tocar `pedidos/urls.py`, `PedidosApp/urls.py`, `handler404`, `handler500`, modelos, formularios, plantillas (salvo el comentario de E5 del punto 5) o migraciones.
- Corregir cualquier defecto que aparezca: se anota en el registro como propuesta.

## Quién hace qué

| Parte | Agente | Desarrollador |
| :---- | :----: | :-----------: |
| Pasos 1 a 15 en local | Sí | Aprueba el inicio y revisa el diff |
| Revisión de pantallas con Playwright MCP (puerto 8001) | Sí, si el MCP está conectado | Si no, revisión manual contra la réplica |
| Commit, etiqueta `v7.1-vistas-modulos`, despliegue | No | Sí |
| Día 0 en PythonAnywhere (sección «Despliegue y día 0») | Entrega los comandos | Ejecuta y pega la salida |

## Decisiones (D1 a D4, decididas por el desarrollador el 2026-12-07) [dicho]

### D1. Qué exporta `views/__init__.py`

**Decisión:** exporta **solo** las vistas (~~las 39 que usan las URL: 50 funciones menos 9 auxiliares y menos `error_404` y `error_500` [verificado con E1 y E2]~~ **corrección 2026-12-07, antes de ejecutar: son 40 vistas que usa `pedidos/urls.py` más `error_404` y `error_500`, 42 nombres; las auxiliares son 8, no 9. Las guardias no fijan la cifra: comparan contra las rutas reales**) y `error_404` y `error_500`. `pedidos/urls.py`, `PedidosApp/urls.py` y los `handler404`/`handler500` no se tocan. Los parches se reapuntan al módulo donde se usa cada nombre.

**Por qué:** si `__init__.py` reexportara también `registrar_evento`, `Paginator` o `generar_respaldo_mysql`, un parche viejo sobre `pedidos.views.registrar_evento` **no fallaría**: reemplazaría una copia del nombre que ninguna vista usa y la prueba seguiría corriendo con la función real. Con D1, ese parche falla de inmediato con `AttributeError`, que es lo que queremos: una **red de seguridad** que avisa en vez de callar.

**Límite de la red** [inferido]: no cubre un parche reapuntado a un módulo equivocado que **también** tiene ese nombre (por ejemplo, `registrar_evento` existe en cuatro módulos) ni los parches con `create=True` (`open`), que crean el nombre si no existe. Para esos está la comprobación deliberada del paso 14.

### D2. Nombre del registrador

**Decisión:** todos los módulos usan `logger = logging.getLogger('pedidos.views')`, con el nombre fijo en vez de `__name__`.

**Por qué:** la línea de producción no cambia (`registrador=pedidos.views`), las guías de `server.log` siguen sirviendo y las pruebas de E6 no se tocan.

### D3. Un solo módulo de pedidos y un tope medido

**Decisión:** pedidos queda en **un** módulo, aunque es el más grande. El criterio «cada módulo tiene menos de 400 líneas» de la definición se reemplaza por un tope medido.

**Propuesta de tope:** **450 líneas** por módulo (`wc -l`). El estimado de `pedidos.py` es ≈ 400 [inferido]; 450 deja margen sin permitir que un módulo vuelva a crecer sin control. **Se confirma en el paso 12** con el `wc -l` real de `pedidos.py`: si supera 450, el agente se detiene y consulta (no parte el módulo por su cuenta).

**Lista de dominios corregida:** pedidos, cotizaciones, clientes, productos, pagos, respaldos y base de datos, estadísticas, panel, trabajo semanal, y errores y `robots.txt`. Sin «acceso».

### D4. Rama única y riesgo con la Épica 14

**Decisión:** se trabaja en `main` (RDA-007). Se acepta el riesgo de que un arreglo urgente de la Épica 14 antes del 2026-12-15 viaje junto con la 07-01.

**Qué significa:** si la 07-01 ya tiene commits en `main` y hace falta desplegar un arreglo antes del 2026-12-15, la etiqueta de ese arreglo incluirá también la modularización.

**Qué viajaría:** todo lo que liste `git log --oneline v6.4-modulo-bd..<etiqueta nueva>` en el PC. El desarrollador lo revisa antes de etiquetar.

**Retroceso:** `docs/operacion/retroceso.md`, caso 1, a `v6.4-modulo-bd`. No hay migraciones, datos ni estáticos que deshacer. Si el arreglo urgente viajó junto, el retroceso también lo quita; hay que volver a aplicarlo después.

## Pasos

Cada paso termina con las pruebas dirigidas del dominio movido (`python manage.py test pedidos.tests.test_<archivo>`) y, al cierre de cada **bloque**, con la suite completa. Referencia de la suite: ≈ 844 s, 875 pruebas `OK`, 2 omitidas [dicho].

**Por qué este orden:** primero un cambio que no mueve ningún nombre (paso 1), para separar «Python encuentra el paquete» de «cada nombre está en su lugar». Después, el módulo común, porque los demás importan de él. Luego, del dominio más independiente (pocos parches, sin compartidos) al más acoplado (pedidos), para que los errores aparezcan donde son baratos de entender.

### Bloque A · Línea base y paquete

1. **Línea base.** Guardar en la carpeta temporal del agente, **fuera del repositorio**:
   - el listado de rutas (patrón, nombre y `__name__` de la vista) con un script de solo lectura que recorre `get_resolver()`;
   - `python manage.py test pedidos` (cifra de pruebas, `OK` y omitidas);
   - `python manage.py check` y `python manage.py makemigrations --check --dry-run`;
   - `python -X importtime manage.py check 2> <temporal>/importtime-antes.txt` (tres corridas).
2. **Paquete sin cambios.** `git mv pedidos/views.py pedidos/views/__init__.py`. Suite completa: debe dar lo mismo que la línea base **salvo** `test_errores.py:32` (E5), que fallará; corregirla aquí para leer `pedidos/views/*.py` y volver a correr.
3. **`comun.py`.** Mover los nombres de E2. `__init__.py` los importa de vuelta por ahora. `comun.py` **no** importa ningún otro módulo de `views`.

### Bloque B · Dominios independientes

4. **`errores.py`.** Sin parches.
5. **`trabajo_semanal.py`.** Sin parches.
6. **`productos.py`.** Sin parches.
7. **`clientes.py`.** Reapuntar `test_errores.py:38` y `:70` (`ClienteForm`) a `pedidos.views.clientes`.
8. **`estadisticas.py`.** Sin parches.
9. **`panel.py`.** Reapuntar `test_pantalla_bd.py:504` (`mantencion_si_corresponde`) a `pedidos.views.panel`. La prueba visita la pantalla de la base de datos y afirma que **no** se llamó la mantención; el parche debe estar donde se importa la mantención, que es el panel.

Suite completa al cierre del bloque.

### Bloque C · Dominios con parches pesados

10. **`respaldos.py`.** Es el que más parches recibe (tabla de abajo). Antes de correr las pruebas, comprobar que **ningún** parche de `generar_respaldo_mysql` ni de `restaurar_bd_mysql` quedó apuntando a `views` a secas: si quedara uno, la prueba ejecutaría `mysqldump` o una restauración real contra la base de pruebas.
11. **`pagos.py`.** Reapuntar `Paginator` (~~4~~ **3: `test_errores.py:54` y `:88` y `test_registro.py:190`, todos sobre `/pagos/lista/`; corrección 2026-12-07**) y `registrar_evento` de `test_eventos.py:66`.
12. **`cotizaciones.py`** y luego **`pedidos.py`.** Lo que queda en `__init__.py` se mueve a `pedidos.py`. `test_fronteras_transaccionales.py:52` necesita un ajuste: su ayuda `falla_al_final()` parcha un solo `registrar_evento` y hoy la usan vistas de pedidos (línea 128), pagos (253, 266, 278) y cotizaciones (493). Pasa a recibir el módulo: `falla_al_final(modulo)`. Medir `wc -l pedidos/views/*.py` y confirmar el tope de D3.

Suite completa al cierre del bloque.

### Bloque D · Cierre

13. **`__init__.py` final y guardias.** `__init__.py` queda solo con reexportaciones (D1). Ajustes y pruebas nuevas, en un archivo `pedidos/tests/test_modulos_vistas.py`:
    - cada ruta de `pedidos/urls.py` resuelve a una función cuyo `__module__` empieza por `pedidos.views.`;
    - ningún `.py` de `pedidos/views/` supera el tope de D3;
    - `pedidos.views` no expone nombres que no sean vistas (D1): `registrar_evento`, `generar_respaldo_mysql` y `Paginator` no existen como atributo;
    - el registrador de cada módulo se llama `pedidos.views` (D2);
    - `comun.py` no importa ningún módulo hermano;
    - `test_configuracion.py:49` (`views.settings`) se reescribe para recorrer los módulos del paquete y afirmar que el `settings` de cada uno, si existe, es `django.conf.settings`;
    - `test_arranque.py:17-19` quita `pedidos.views` y sus submódulos de `sys.modules` antes de importar (E5).
14. **Comprobación deliberada de los parches.** Para cada parche de la tabla cuya prueba **no** fallaría si quedara mal apuntado (columna «¿Se nota si queda mal?» = «No»), hacer en local una mutación temporal que lo obligue a notarse, ver la prueba **en rojo**, deshacer la mutación a mano y confirmar con `git diff` que no queda rastro. Por ejemplo: agregar temporalmente una llamada a `registrar_evento` en `lista_pagos` y comprobar que `test_eventos.py:66` falla. Lo mismo con una mutación en una vista vigilada por `inspect.getsource` (E5). Cada mutación y su resultado van a la bitácora.
15. **Verificación final.**
    - Suite completa: mismas 875 pruebas más las nuevas del paso 13, 2 omitidas, ningún fallo.
    - `python manage.py check` y `makemigrations --check --dry-run` sin cambios.
    - El listado de rutas idéntico a la línea base en patrón, nombre y `__name__`. El módulo de cada vista cambia, y eso es lo esperado.
    - `python -X importtime manage.py check`, tres corridas: `pedidos.views` (suma del paquete) por debajo de 50 ms.
    - Revisión de pantallas con Playwright MCP (AGENTS.md, sección 5): panel, un listado y un detalle de cada dominio, y la pantalla de la base de datos (sección 11.9 de `pruebas.md`), a 360 y 1280 px, en modo claro y oscuro. Como no cambia ninguna plantilla, basta con que todas respondan igual que antes.
    - Documentos vivos (alcance, punto 5), bitácora y registro.

### Tabla de parches y su destino

`views` = `from pedidos import views`. «¿Se nota si queda mal?» dice si la prueba fallaría sola con un parche mal apuntado [inferido de cada afirmación de la prueba].

| Archivo:línea | Nombre parchado | Destino | ¿Afirma la llamada? | ¿Se nota si queda mal? |
| :------------ | :-------------- | :------ | :------------------ | :--------------------- |
| `test_acceso.py:155-156` | `generar_respaldo_mysql`, `restaurar_bd_mysql` | `views.respaldos` | `assert_not_called` | No (anónimo: no llega a la vista) |
| `test_acceso.py:187` (dinámico, desde 183-184) | ídem | `views.respaldos` | `assert_not_called` (208-209), `assert_called_once_with` (224) | Sí, por la 224 |
| `test_capturas_amplias.py:47, 58, 59` | ídem | `views.respaldos` | no; afirma el `ERROR` registrado | Sí |
| `test_capturas_amplias.py:86` | `views.FileSystemStorage.save` | `views.respaldos.FileSystemStorage` (parcha la clase de Django, efecto global) | no | Sí |
| `test_contrato_error.py:34, 54, 55, 67, 68` | ídem | `views.respaldos` | no; afirma el mensaje en pantalla | Sí |
| `test_envio_unico.py:245` | `registrar_evento` | `views.pedidos` | no; afirma el 500 | Sí |
| `test_errores.py:38, 70` | `ClienteForm` | `views.clientes` | no; afirma el 500 | Sí |
| `test_errores.py:54, 88` | `Paginator` | `views.pagos` (`/pagos/lista/`) | no; afirma el 500 | Sí |
| `test_eventos.py:66` | `registrar_evento` | `views.pagos` | `assert_not_called` | **No** |
| `test_eventos_negocio.py:146` | `generar_respaldo_mysql` | `views.respaldos` | no | Sí (sin parche, `AttributeError` por D1) |
| `test_eventos_negocio.py:156-157` | ídem y `restaurar_bd_mysql` | `views.respaldos` | `assert_called_once` (160-161) | Sí |
| `test_eventos_negocio.py:167-168` | ídem | `views.respaldos` | no; afirma el evento | Sí |
| `test_mutaciones_post.py:87` | `generar_respaldo_mysql` | `views.respaldos` | `.called` (92) | Sí |
| `test_fronteras_transaccionales.py:52` | `registrar_evento` | según la vista: `views.pedidos`, `views.pagos`, `views.cotizaciones` | no; afirma el 500 y la reversión | Sí |
| `test_respaldos_descarga.py:140` | `listar_respaldos` | `views.respaldos` | no; afirma el 404 | Sí |
| `test_respaldos_descarga.py:141` | `open` (`create=True`) | `views.respaldos` | `assert_not_called` | **No** (`create=True` lo crea en cualquier módulo) |
| `test_respaldos_descarga.py:419` | `registrar_evento` | `views.respaldos` | `assert_not_called` | **Parcial** (también compara conteos de eventos) |
| `test_respaldos_descarga.py:481` | `open` | `views.respaldos` | `assert_called_once` | Sí |
| `test_respaldos_descarga.py:644` | `listar_respaldos` | `views.respaldos` | no; afirma el 404 | Sí |
| `test_respaldos_descarga.py:654` | `open` | `views.respaldos` | no; afirma el 404 | Sí |
| `test_regresiones.py:229` | `generar_respaldo_mysql` | `views.respaldos` | `.called` (233) | No (el 405 sale antes) |
| `test_registro.py:190` | `Paginator` | `views.pagos` | no; afirma el 500 | Sí |
| `test_restauracion_endurecida.py:172-173` (tupla) | `generar_respaldo_mysql`, `restaurar_bd_mysql` | `views.respaldos` | varias (195-278) | Sí |
| `test_restauracion_endurecida.py:213` | `TOPE_VOLCADO_BYTES` | `views.respaldos` | no; afirma el mensaje | Sí |
| `test_pantalla_bd.py:504` | `mantencion_si_corresponde` | `views.panel` | `assert_not_called` | **No** |

Suman 37 líneas de parche. Entre ellas, 20 protegen `generar_respaldo_mysql` o `restaurar_bd_mysql` (el desarrollador estimó ≈ 17; la diferencia depende de si se cuentan la dinámica y la tupla). Los accesos de E4 (`views.TEXTO_VOLCADO_INVALIDO`, `views.TEXTO_CONFIRMACION`) pasan a `views.respaldos`.

## Cómo se demuestra «cero cambios»

1. Mismas rutas, con el mismo patrón, nombre y función (paso 15 contra la línea base del paso 1).
2. Las mismas 875 pruebas en verde, sin borrar ni saltar ninguna; solo se agregan las guardias.
3. `makemigrations --check --dry-run` sin cambios: no se tocó un modelo.
4. Las guardias del paso 13 impiden que la forma se degrade después.
5. `git diff -M --stat` muestra `views.py → views/__init__.py` como renombre, y cada función aparece movida, no reescrita. El diff de cada módulo se revisa contra el bloque original con `git diff -M -C`.

## Despliegue y día 0 (lo hace el desarrollador, después del 2026-12-15)

Antes de etiquetar: `git log --oneline v6.4-modulo-bd..main` en el PC, para ver todo lo que viajaría (D4).

Según `docs/operacion/despliegue.md`: checkout de `v7.1-vistas-modulos`, **sin** `pip`, `migrate` ni `collectstatic`, y recarga de la web app.

En la consola de PythonAnywhere, desde `/home/<usuario>/<carpeta del proyecto>` y con el entorno virtual activo:

1. `git describe --tags` → `v7.1-vistas-modulos`, y `git status --short` vacío. Que el árbol quede limpio importa aquí: una carpeta `pedidos/views/` con `__pycache__/` olvidada en un retroceso no rompe nada (Python prefiere `views.py` frente a una carpeta sin `__init__.py`), pero confunde [inferido].
2. `python -c "import django, os; os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'PedidosApp.settings'); django.setup(); import pedidos.views as v; print(v.__file__)"` debe terminar en `pedidos/views/__init__.py`.
3. `python -X importtime manage.py check 2>&1 | grep -E 'pedidos\.views'`: ningún módulo de `pedidos.views` pasa de 50 ms acumulados. Atención: cuenta para los 100 segundos diarios de CPU de las consolas.
4. Después de la recarga, el arranque con el comando de `arranque-en-frio.md` (sección 5): un `Starting uWSGI`, una `aplicacion_lista` con cifra y su `ready_in`. Por E7, **no se espera** que `aplicacion_lista` cambie frente a la referencia (0,33 s en producción el 2026-12-01; 0,15 s en local); si sube de forma clara, avisa.
5. Abrir el panel, un pedido y la pantalla de la base de datos. En `server.log`, cualquier línea de la aplicación de esas pantallas debe decir `registrador=pedidos.views` (D2). No debe aparecer `registrador=pedidos.views.` seguido de un submódulo.
6. **Cierre antes de «Run until».** ~~La fecha vigente no está verificada: 2027-01-01 o 2027-01-03 (registro, `PENDIENTE_DESARROLLADOR` de la 06-01). Se toma la más temprana: el despliegue y su día 0 cierran antes del 2027-01-01, o se renueva antes.~~ **(2026-12-15, dicho por el desarrollador)** La web app se renovó ese día y «Run until» quedó en **2027-01-15** (antes marcaba el 7 ENE 2027; ~~ni 2027-01-01 ni 2027-01-03 eran correctas~~ **corrección (2026-12-15) [inferido]:** el botón de renovar fija «1 month from today» (iteración 06-01, línea 65), así que 2027-01-01 y 2027-01-03 eran, con alta probabilidad, el resultado de las renovaciones del 2026-12-01 y del 2026-12-03, no valores equivocados; la del 2026-12-15 las reemplazó. De una renovación del 2026-12-07 no hay recuerdo [dicho]: no se afirma). El despliegue y su día 0 cierran antes del 2027-01-15, o se renueva antes.

**Retroceso:** `retroceso.md`, caso 1, a `v6.4-modulo-bd` (D4).

## Resultado del día 0 (2026-12-15)

**Origen:** **[dicho]** por el desarrollador; **[consola]** salidas completas de la consola del servidor, que recibió el desarrollador-chat y **no este agente** (~~«un resumen en el chat, no las salidas completas»~~ **corregido el 2026-12-15**: el agente conoce lo que se le traspasó, no las salidas); **[medido por el agente]** solo lo de `git` en local (solo lectura); **[verificado en documentos]** lo que está escrito en otro documento del repositorio; **[derivado]** cuentas del agente; **[inferido]** deducción del agente. «No informado» = no venía en lo que se le traspasó al agente, no que no se haya hecho (hoy: la verificación del respaldo del día 15 con `verificar_respaldo.py`, que 3.20 no exigía). Sin IP, sin datos de clientes y sin números de pedido. Detalle en [bitacora-07-01-despliegue](../../99_bitacora/epica-07-arquitectura-codigo/bitacora-07-01-despliegue.md).

| Paso | Resultado | Origen |
| :--- | :-------- | :----- |
| 1 · Etiqueta y diffs | `v7.1-vistas-modulos`, **etiqueta anotada**, objeto `5d6d268`, commit `4daabd0` (el `HEAD` local); partida y retroceso `v6.4-modulo-bd` (`21de5e8`). Los diffs de `requirements.txt`, `pedidos/static` y `pedidos/migrations` entre las dos etiquetas salen **vacíos**. La etiqueta trae 16 commits desde `v6.4-modulo-bd`, **ninguno de la Épica 14** (D4 no se materializó). Fuera de las vistas y de las pruebas solo cambian `AGENTS.md` y dos comentarios (plantilla `respaldar_bd.html` y el encabezado de `tiempo_pdf_cotizacion.py`) | [dicho]; etiqueta, diffs y lista [medido por el agente] |
| 2 · Consola, antes del Reload | `migrate --plan` sin operaciones; `check --deploy` solo `W005` y `W021`; `pedidos.views` se carga desde `pedidos/views/__init__.py`. ~~`git describe --tags` y `git status --short` del servidor: **no informados**~~ **(corregido el 2026-12-15, [consola])** `git status --short` vacío antes y después del checkout; `git describe --tags` = `v6.4-modulo-bd` antes y `v7.1-vistas-modulos` después | [dicho]; git [consola] |
| 3 · `importtime` | Una corrida en el servidor: `pedidos.views` **56.065 µs acumulados (56,1 ms)**; `panel` 36.559 µs (el mayor); el resto suma ≈ 19 ms. Local: 14,7 ms antes y 19,9 ms después. **Ningún módulo pasa de 50 ms** (el criterio de este documento, paso 3 del día 0): cumple. **La línea del paquete pasa de 50.000 µs** (la lectura de `despliegue.md` 3.20, B.4, escrita el 2026-12-07): no cumple. El umbral de 50 ms viene de las medidas locales; no consta una medición de producción previa con que comparar [verificado en documentos] | [dicho]; local [verificado en documentos: bitácora-07-01] |
| 4 · Reload y arranque | Checkout hacia las 11:39 (hora de Chile); **un solo** `Starting uWSGI` a las 11:44:14; `ready_in=2s`; `aplicacion_lista=0,56 s`. Arranques previos sin despliegue: 0,49 s (12-09), 0,60 s (12-13) y 0,69 s (12-14); la referencia de 0,33 s del 2026-12-01 era una sola muestra y quedó vieja (el despliegue de la 05-02 ya había dado 0,60 s). Por E7 no se esperaba que `aplicacion_lista` se moviera: **no hay efecto atribuible a la 07-01** [inferido] | [dicho]; 0,33 y 0,60 del 12-01 [verificado en documentos] |
| 5 · Pantallas | Todas sin errores: acceso, panel, listado y detalle de un pedido, una cotización, pagos, estadísticas, «Estadísticas BD», «Respaldar BD», una dirección inexistente (404) y `robots.txt`. ~~La lista de pantallas abiertas no vino en el resumen~~ **(corregido el 2026-12-15)** | [dicho] |
| 6 · Registrador (D2) | **0** líneas con un submódulo en `registrador=` | [dicho] |
| 7 · Errores | `nivel=ERROR`: **6 antes y 6 después**. El sexto es del 2026-12-14 13:32:23 (`OSError: write error`, el mismo tipo ya registrado, AUD-04-004), anterior al despliegue; los cinco anteriores son los que se contaron el 2026-12-06 | [dicho] |
| 8 · CPU de la consola | **0,00 s «antes»** (no cuadra con las consolas previas) y **8,49 s «después»**. Sin explicar | [dicho] |
| 9 · Rotación del 15-12 | El log dice `Respaldo antiguo eliminado: …backups/respaldo_04-1…`: línea cortada, **el archivo no se puede identificar**. Evidencia parcial de la salvedad de la 06-03 (qué dejó la rotación); **no la cierra** | [dicho] |
| 10 · «Run until» | Hoy temprano marcaba 7 ENE 2027; renovada hoy, quedó **2027-01-15** | [dicho] |

**Salvedad que deja:** `importtime` en producción (56,1 ms la suma del paquete, una corrida, sobre los 50 ms de las medidas locales). No bloquea: ningún módulo pasa de 50 ms, la carga ocurre en la primera petición (no en `aplicacion_lista`) y no hay medición de producción anterior. Queda en el registro, sección 3, para decidir si se fija un umbral de producción.

**Aviso (`AGENTS.md`, sección 11):** esta iteración aumenta el tiempo de la primera petición tras un arranque (+≈ 5 ms medidos en local, 19,9 ms en total; 56,1 ms en una corrida en producción). Queda dicho aquí, en `arranque-en-frio.md` (2.5) y en la entrega.

**Pendientes que deja** (en `registro-pendientes.md`, sección 3): salvedad del `importtime`; rotación del 15-12 sin identificar; contador de CPU de la consola; y la base fija (`BASE_FIJA_BYTES`), que sigue sin aplicarse porque esta iteración no toca `pedidos/disco.py`.

## Criterios de aceptación

Marcados el 2026-12-15 con su evidencia ([bitácora de ejecución](../../99_bitacora/epica-07-arquitectura-codigo/bitacora-07-01.md), salvo donde se indica).

- [x] `pedidos/views.py` no existe; `pedidos/views/` tiene los módulos del alcance y su historia está en Git ~~(`git log --follow pedidos/views/__init__.py`)~~ **(corrección 2026-12-07: la historia sigue en `git log -- pedidos/views.py`; como `__init__.py` queda chico, Git no verá un renombre en un solo commit. La bitácora anota el blob previo con `git rev-parse HEAD:pedidos/views.py`)**.
- [x] Ningún módulo de `pedidos/views/` supera el tope de D3 (450, confirmado en el paso 12: `pedidos.py` con 422).
- [x] `pedidos/urls.py` y `PedidosApp/urls.py` sin cambios (no figuran entre los archivos que cambian entre `v6.4-modulo-bd` y `v7.1-vistas-modulos` [medido por el agente]).
- [x] `views/__init__.py` exporta solo vistas y `error_404`/`error_500` (D1), con prueba guardia.
- [x] Todos los registradores se llaman `pedidos.views` (D2), con prueba guardia; en producción, 0 líneas con un submódulo [dicho].
- [x] `comun.py` no importa módulos hermanos; ningún módulo de dominio importa otro de dominio.
- [x] Los 37 parches y los accesos de E4 apuntan al módulo donde se usa cada nombre; las comprobaciones deliberadas del paso 14 constan en la bitácora (M1 a M8).
- [x] Suite completa en verde: 883 (875 más 8 guardias), 2 omitidas.
- [x] `check` y `makemigrations --check --dry-run` sin cambios; listado de rutas idéntico a la línea base.
- [x] `importtime` local: `pedidos.views` bajo 50 ms (19,9 ms). **Salvedad:** en producción la suma del paquete dio 56,1 ms (una corrida); ver «Resultado del día 0».
- [x] Documentos vivos actualizados (alcance, punto 5) y nota única sobre las citas `views.py:NNN` en la definición. El comentario de `respaldar_bd.html` lo corrigió el commit `960a7f8`.
- [x] Bitácora de ejecución y registro al día; ~~estado `En revisión`~~ estado `Terminada` (2026-12-15, por instrucción expresa del desarrollador).

## Riesgos

| Riesgo | Efecto | Mitigación |
| :----- | :----- | :--------- |
| Un parche queda apuntando al módulo equivocado | La prueba corre con la función real: en respaldos, un `mysqldump` o una restauración contra la base de pruebas | D1 (`AttributeError`), paso 10 (búsqueda explícita), paso 14 (mutaciones) |
| Importación circular entre módulos | Error al arrancar o un nombre `None` | `comun.py` sin hermanos y guardia del paso 13 |
| `reload` en `test_arranque.py` deja de vigilar WeasyPrint | Una importación pesada pasa inadvertida | Ajuste del paso 13 |
| El registrador cambia de nombre | Las guías de `server.log` dejan de encontrar las líneas | D2 y guardia |
| Un arreglo urgente de la Épica 14 viaja junto | Un despliegue con dos propósitos | Aceptado en D4; `git log` antes de etiquetar |
| La suite tarda ≈ 14 minutos | Muchas corridas completas | Pruebas dirigidas por paso; completa solo al cierre de bloque |

## Qué se aprende

- **Parchar donde se busca, no donde se define.** Es la regla de oro de `unittest.mock` y la causa de casi todo el trabajo de esta iteración.
- **Una red de seguridad que falla fuerte vale más que una que calla.** Exportar de más desde `__init__.py` haría pasar pruebas que ya no prueban nada.
- **Refactorizar en pasos chicos y verdes:** si un paso rompe algo, la causa está en ese paso.
- **Las dependencias van en una sola dirección:** el común no conoce a nadie; los dominios conocen al común; `__init__` conoce a todos.

## Contradicciones y avisos

1. **Cifra de parches.** La limpieza documental de hoy anotó 35 en la definición; con la forma en tupla son 37 (E4). Se corrige la definición con una nota.
2. **`aplicacion_lista` no mide la carga de las vistas** (E7). Se mantiene en el día 0 porque lo pidió el desarrollador y porque confirma que el arranque sigue sano, pero la medida del cambio es `importtime`.
3. **Parches que protegen respaldos.** El desarrollador estimó ≈ 17; la tabla da 20 líneas. No cambia el plan: todas van a `views.respaldos`.
4. **`es_superusuario` en `comun.py`.** Solo lo usa `respaldos.py` [verificado]. Va a `comun.py` por indicación del desarrollador [dicho]; dejarlo en `respaldos.py` también cumpliría las reglas. No cambia el comportamiento.
5. **Documentos protegidos.** `AGENTS.md` no nombra `views.py` [verificado], así que no hace falta proponer un cambio. Si el desarrollador quiere listar los módulos nuevos en `README.md` (sección de arquitectura), es una edición suya.
6. **Fecha del 2026-12-15.** ~~No consta en este documento por qué el despliegue espera hasta esa fecha [dicho].~~ **(2026-12-15)** El despliegue se difirió para no mezclarlo con la observación de la primera mantención del día 15 [dicho, traspaso del 2026-12-07]. Esa observación terminó a las 10:12; el despliegue fue a las 11:44 del mismo día, por decisión del desarrollador [dicho, 2026-12-15].
7. **Ejecución (2026-12-07).** Tope confirmado: `pedidos.py` quedó en 422 líneas. D2 se aplica solo a los módulos que registran: los seis que no usan `logger` no lo definen. `test_pantalla_bd.py:504` se parcha en `views.respaldos` con `create=True` (la prueba abre `estadisticas_bd`, no el panel), por decisión del desarrollador. El comentario de `respaldar_bd.html:6` (alcance, punto 5) **no se tocó**: la instrucción de la corrida prohíbe tocar plantillas. Detalle y mutaciones en la bitácora de ejecución.
8. **Día 0 (2026-12-15).** Dos formas de medir lo mismo quedaron escritas: este documento (paso 3 del día 0) habla de «ningún módulo» sobre 50 ms; `despliegue.md` 3.20, B.4, pedía la línea `pedidos.views` acumulada bajo 50.000 µs. En producción: ningún módulo lo pasa (`panel`, 36,6 ms) y la línea del paquete sí (56,1 ms, una corrida). Por instrucción del desarrollador, 3.20 B.4 se alineó con este documento (el texto anterior queda tachado) y la diferencia queda como salvedad de la iteración, no como fallo: el umbral de 50 ms salió de medidas locales y no se había medido nunca en el servidor. El paso 15 y los criterios de arriba hablan de la suma del paquete **en local** (19,9 ms), y esa sí cumple.
