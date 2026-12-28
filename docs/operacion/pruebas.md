# Pruebas automatizadas

Cómo se ejecutan y se escriben las pruebas de Manza Gráfica App. Infraestructura creada en la iteración 02-01 (RDA-006). Comandos en PowerShell 7.

## 1. Requisitos

- El contenedor MySQL local encendido (`docker compose up -d`, ver `replica-local.md`).
- El entorno virtual activo y el `.env` con las variables `DB_*`.

## 2. Comandos

```powershell
# Todas las pruebas (comando oficial de la lista de despliegue)
python manage.py test pedidos

# Con el detalle de cada prueba y el nombre de la base de pruebas
python manage.py test pedidos -v 2

# Solo las pruebas que deben pasar (excluye las regresiones que fallan a propósito)
python manage.py test pedidos --exclude-tag regresion

# Un dominio o una clase
python manage.py test pedidos.tests.test_eventos
python manage.py test pedidos.tests.test_eventos.RegistroEventoTests
```

Resultado esperado: `OK`. Si hay regresiones declaradas, `OK (expected failures=N)`, donde N es el número de pruebas marcadas con `regresion`.

## 3. La base de pruebas

- **Nombre fijo: `test_manzagrafica`** (`DATABASES['default']['TEST']` en `settings.py`). No depende de `DB_NAME`: da lo mismo si apuntas a la réplica o a la base local.
- **Nunca puede ser `manzagrafica_replica` ni `manzagrafica_local`.** Django destruye la base de pruebas al terminar. `settings.py` detiene la carga con `ImproperlyConfigured` si el nombre de la base de pruebas coincide con una base real o con la base activa.
- Django la **crea al empezar y la destruye al terminar** (líneas `Creating test database` y `Destroying test database` de `-v 2`). Las bases reales no se tocan.
- Si una ejecución se interrumpe y la base queda creada, la siguiente pregunta si se puede borrar: responde `yes`. En una ejecución sin atención, usa `--noinput`, que la borra y la vuelve a crear.
- **Juego de caracteres y colación** fijados en `TEST`: `utf8mb4` y `utf8mb4_unicode_ci`, los de producción (`linea-base-produccion.md`, sección 5). La zona horaria viene del servidor (UTC, `compose.yaml`).
- `test_entorno.py` comprueba en cada ejecución el nombre, el juego de caracteres, la colación, la zona horaria y el modo SQL.

## 4. Modo SQL

Las pruebas corren **sin modo estricto** (`NO_ENGINE_SUBSTITUTION`), igual que producción (decisión 02-01, opción A, AUD-02-020). Por eso `test` muestra la advertencia `mysql.W002`: es esperada y no se silencia, porque silenciarla la ocultaría también en `check --deploy`. `python manage.py check` sin opciones **no** la muestra: Django solo corre los chequeos de base de datos con `check --database default` (comprobado en la 06-05).

Una prueba que dependa del truncado o el ajuste silencioso de MySQL (un texto más largo que la columna, un número fuera de rango) lo declara con un comentario `# Depende del truncado silencioso (AUD-02-020)`. **Medición de la 06-05 (2026-12-07):** con `STRICT_TRANS_TABLES` activo, la suite solo falla en `test_modo_sql_igual_a_produccion` (el sensor del modo), así que ese día **ninguna prueba dependía del truncado** ~~y hoy ninguna prueba depende del truncado~~. **Desde la 07-02 (2026-12-15) hay una:** `test_cantidades_items.py`, la fila «número 100000000 (se recorta)», que lleva ese comentario y daría error con `STRICT_TRANS_TABLES`. Si una prueba nueva dependiera de él, lleva el comentario.

## 5. Organización

Paquete `pedidos/tests/`, un archivo por dominio:

| Archivo | Contenido |
| :------ | :-------- |
| `factorias.py` | Funciones que construyen datos de prueba |
| `test_entorno.py` | Configuración de la base de pruebas |
| `test_factorias.py` | Coherencia de las funciones de datos |
| `test_arranque.py` | Carga diferida de bibliotecas pesadas |
| `test_rutas_publicas.py` | Rutas sin sesión (`robots.txt`) |
| `test_pagos.py` | Pagos |
| `test_eventos.py` | Registro de eventos, su purga y el servicio `registrar_evento` |
| `test_registro.py` | Formato, emoji por nivel y niveles del registro de la aplicación (`LOGGING`) |
| `test_errores.py` | Páginas 404 y 500 y trazas completas |
| `test_eventos_negocio.py` | Un evento por operación del inventario y lecturas sin eventos |
| `test_admin_eventos.py` | Admin de eventos: solo lectura, solo superusuarios, filtros, búsqueda y consultas |
| `test_dinero.py` | Lógica de dinero: IVA, saldos, ítems, abono inicial y cifras del panel con oráculo (02-02) |
| `ayudas.py` | Ayudas de los flujos: `items_json`, `cambiar_estado` y `duplicar` (método HTTP actual) y `congelar_hora` (02-03); `valor_que_envia_un_input_date`, `campos_input` y `valor_pintado` (14-05) |
| `test_pedidos.py` | Flujos de pedidos y pagos: crear, editar, cambiar estado, duplicar, clasificación, detalle, ingresar y editar pago (02-03) |
| `test_cotizaciones.py` | Flujos de cotizaciones: crear, editar y convertir en pedido (02-03) |
| `test_contrato_error.py` | Contrato de error hacia el usuario (03-04): mensajes de error visibles, avisos que no se acumulan, formulario con lo escrito (ítems, método de pago y abono) y errores accesibles |
| `test_envio_unico.py` | Token de envío único en la sesión (03-04): envío repetido, token ausente o vencido, token que no se gasta |
| `test_bloqueo_envio.py` | Bloqueo del botón al enviar (03-04): cada formulario de escritura lo declara |
| `test_fechas.py` | Fecha de entrega y de emisión (14-05): el formulario pinta `aaaa-mm-dd`, guardar sin tocar la fecha la conserva (con la regla del navegador emulada por `ayudas.valor_que_envia_un_input_date`), guardia de todo campo `type="date"` y regla de `index.css` para el ícono del calendario en modo oscuro |
| `test_clientes_lista.py` | Lista de clientes paginada (07-04): de a 10, orden `-id`, páginas sin repetir ni perder filas, totales sobre todo el filtro, búsqueda conservada y codificada en los enlaces, consultas que no crecen |
| `test_rutas.py` | Detalle del pedido en `pedidos/<n>/`, redirección permanente de `/<n>/` y guardia de la raíz: ningún patrón de `pedidos/urls.py` empieza con un conversor salvo la redirección (07-04) |
| `test_admin_negocio.py` | Admin de los modelos de negocio (07-04): `PedidoAdmin` sin `list_editable` ni saldo por fila; `Pago`, `ItemPedido`, `Cotizacion`, `ItemCotizacion` y `HistorialBD` en solo lectura y solo superusuario, con consultas constantes |
| `test_formularios_de_pedido.py` | Campos de `PedidoForm` y `PedidoEdicionForm` (07-04): `fields` y no `exclude`, lista exacta |
| `test_estado_pago.py` | `estado_pago` sigue a los pagos en todo el ciclo de un pedido (07-04, D4): una sola prueba contra el oráculo `ayudas.estado_pago_esperado` |

Las iteraciones siguientes agregan los archivos que necesiten (por ejemplo `test_regresiones.py`, `test_acceso.py`). No se crean archivos vacíos. **En las pruebas, la dirección del detalle de un pedido se pide por su nombre** (`ayudas.ruta_del_detalle(pk)`, 07-04): solo `test_rutas.py` escribe el literal `pedidos/<n>/`.

## 6. Datos de prueba

- Se construyen con las funciones de `pedidos/tests/factorias.py` (`crear_usuario`, `crear_superusuario`, `crear_cliente`, `crear_producto`, `crear_pedido`, `crear_item_pedido`, `crear_pago`, `crear_cotizacion`, `crear_item_cotizacion`, `crear_evento` y `momento_chile`, que entrega un instante en hora de Chile, por defecto el mediodía). Nunca accesorios estáticos (`fixtures` JSON).
- Cada función tiene valores por defecto válidos; la prueba pasa solo lo que le importa: `crear_pedido(items=[{'cantidad': '2.5', 'precio_unitario': 4_000}])`.
- Datos ficticios, montos enteros en pesos, cantidades con `Decimal` y fechas con `timezone`.
- Las funciones **no aplican reglas de negocio** de las vistas (no recalculan `valor_venta` ni `estado_pago`): esas reglas son lo que se prueba.
- Sin dependencias externas (decisión 02-01).

## 7. Regresiones que fallan a propósito

Una prueba que demuestra un defecto todavía sin corregir se marca así:

```python
from unittest import expectedFailure

from django.test import TestCase, tag


class EliminarPagoTests(TestCase):
    @tag('regresion')
    @expectedFailure  # AUD-02-002: se corrige en 03-0X. Quitar la marca al corregir.
    def test_eliminar_pago_responde_200(self):
        ...
```

- El resumen de `test` las cuenta aparte: `expected failures=N`. Un `failures` es siempre un fallo nuevo.
- Si el defecto se corrige y la prueba pasa, aparece como `unexpected successes` y el conjunto **falla**: hay que quitar `@expectedFailure` (y la etiqueta) en la misma iteración que corrige.
- No se usa `skip`: no ejecuta la prueba y no avisa cuando el defecto se corrige.

### 7.1 Regresiones declaradas (iteración 02-04)

En `pedidos/tests/test_regresiones.py`. **Valor vigente: `expected failures=0`, con 592 pruebas** (`OK` a secas, sin la parte `expected failures`; desde la 06-01, que puso R8 y R9 en verde y las retiró; ~~`expected failures=2`~~ hasta la 06-01, R8 y R9, desde la 05-02, que puso R15 en verde; 3 desde la 04-06, que retiró R14; 4 desde la 04-01, que retiró R6a, R6b, R6c, R7 y R19; ~~`expected failures=9`~~ quedó sin actualizar en la 04-01; 19 hasta la 03-01, que retiró R20; 18 hasta la 03-02, que retiró R3; 17 hasta la 03-03, que retiró R1, R2, R4, R10, R11, R12, R13 y R18). Cada prueba afirma el comportamiento correcto y hoy falla por el defecto indicado. El despliegue (`despliegue.md`, paso 1) acepta solo este número.

| # | Prueba | Hallazgo | Por qué falla hoy | La vuelve verde |
| :- | :----- | :------- | :---------------- | :-------------- |
| R6a | `EscrituraPorGetTests.test_r6_cambiar_estado_rechaza_get` | AUD-02-006 | GET cambia el estado y redirige (302) | 04-01 |
| R6b | `EscrituraPorGetTests.test_r6_duplicar_pedido_rechaza_get` | AUD-02-006 | GET crea el duplicado y redirige (302) | 04-01 |
| R6c | `EscrituraPorGetTests.test_r6_generar_respaldo_rechaza_get` | AUD-02-006 | GET genera el respaldo (200); `mysqldump` se reemplaza en la prueba | 04-01 |
| R7 | `EliminarPagoTests.test_r7_confirmacion_de_eliminar_pago_responde_200` | AUD-02-002 | Falta la plantilla de confirmación: 500 | 04-01 |
| R14 | `HistorialClienteTests.test_r14_eliminar_cliente_con_pedidos_se_rechaza` | AUD-02-001 | No lanza `ProtectedError`: borra en cascada | 04-06 (**retirada el 2026-11-20**: `PROTECT`, sin marcas) |
| R15 | `PorcentajePagadoTests.test_r15_porcentaje_pagado_con_enteros` | AUD-02-025 | Da 28 en vez de 29 (`float`) | ~~06-05, junto con AUD-02-015 (decisión del 2026-10-26; numeración anterior a RDA-014)~~ **Verde desde la 05-02 (2026-12-01, `v5.2-consultas-por-fila`; excepción a RDA-007)** |
| R19 | `DuplicarPedidoTests.test_r19_duplicado_queda_con_el_usuario_que_duplica` | AUD-02-028 | `creado_por` queda nulo | 04-01 (decisión del 2026-11-04: la 04-01 reescribe `duplicar_pedido`) |

- **R8 y R9 (AUD-02-003): retiradas en la 06-01 (2026-12-03, `v6.1-fechas-locales`).** El panel y el chequeo diario de métricas usan el día de Chile (`timezone.localdate()` y rangos de instantes) y «ingresos del mes» usa el mes de Chile. `BordesDeHoraChileTests.test_r8_panel_y_chequeo_diario_usan_el_dia_de_chile` (a las 22:00 de Chile un pedido de hoy ya no cuenta como crítico y el panel no escribe una segunda fila de métricas) y `test_r9_ingresos_del_mes_usan_el_mes_de_chile` (el 31 a las 22:00 de Chile, «ingresos del mes» usa el mes de Chile; antes daba 0 porque usaba noviembre, el mes de UTC) siguen en `test_regresiones.py` como pruebas normales, sin `@expectedFailure` ni `@tag('regresion')`. La suite quedó en 592 pruebas, `OK`, sin fallos esperados [consola, 571,9 s]. Pruebas nuevas por vista en `test_fechas_locales.py`.
- **R20 (AUD-02-029): retirada en la 03-01 (2026-11-04).** Al retirar `@transaccion_segura` (RDA-019), las 12 rutas con `pk` inexistente responden 404. `test_r20_pk_inexistente_responde_404` sigue en `test_regresiones.py` como prueba normal, sin `@expectedFailure` ni `@tag('regresion')`.
- **R3 (AUD-02-008): retirada en la 03-02 (2026-11-04, alcance B).** En `crear_pedido` la excepción de un ítem ya sale del `transaction.atomic` que la vista tenía: se revierte el pedido, los ítems y el pago, y Django responde 500. `test_r3_crear_pedido_con_item_fallido_no_deja_rastro` sigue en `test_regresiones.py` como prueba normal, sin `@expectedFailure` ni `@tag('regresion')`, y con `raise_request_exception = False` (sin eso, el cliente de pruebas relanza la excepción y la prueba no mide los datos que quedan). R1, R2 y R4 se retiraron en la 03-03 (ver más abajo).
- **R1, R2 y R4 (AUD-01-002): retiradas en la 03-03 (2026-11-04).** `editar_pedido`, `crear_cotizacion` y `editar_cotizacion` escriben dentro de un `transaction.atomic()` y la excepción de un ítem sale del bloque: no queda cotización a medias ni se pierden los ítems ni el valor anteriores. Las tres siguen en `test_regresiones.py` como pruebas normales, sin `@expectedFailure` ni `@tag('regresion')`; el cliente de pruebas ya no relanza la excepción (`raise_request_exception = False`) y `absorber_errores` incluye `django.request`. Pruebas nuevas por vista en `test_fronteras_transaccionales.py`.
- **R21 (AUD-04-001): escrita y retirada en la 03-04 (2026-11-04).** Se escribió como fallo esperado (`expected failures=10`): dos `POST /pedidos/nuevo/` con el mismo token creaban dos pedidos. El token de envío único en la sesión la dejó en verde, sin `@expectedFailure` ni `@tag('regresion')`, y el valor vigente volvió a 9. Vive en `test_regresiones.py` (`EnvioUnicoTests`); las pruebas del mecanismo están en `test_envio_unico.py`.
- **R10, R11 y R12 (AUD-02-004): retiradas en la 03-03.** `crear_pedido` (con abono), `editar_pedido` y `editar_pago` (el pedido anterior y el nuevo) recalculan `estado_pago` con `actualizar_estado_pago_pedido` dentro de la misma transacción. No repara las filas históricas (decisión del 2026-11-04) ni cambia el abono inicial que la edición descarta.
- **R13 (AUD-02-005): retirada en la 03-03.** Una cotización `ACEPTADA` vuelve a su detalle sin crear nada, por GET y por POST; la conversión es atómica y bloquea la fila de la cotización.
- **R18 (AUD-02-027): retirada en la 03-03 (nota del 2026-11-04).** La decisión 3-A del desarrollador del 2026-11-04 **reemplaza** la del 2026-10-27 que dejaba R18 en la 03-04: la conversión valida la fecha y el abono con un formulario de Django (`ConversionCotizacionForm`) y, ante un dato inválido, devuelve la página con el error y sin crear nada (200). La 03-04 ya no la corrige.
- **R5 (AUD-01-006): no confirmada, sin prueba.** Dos llamadas a `registrar_metricas_diarias()` a mediodía dejan una fila. Por decisión del desarrollador (2026-10-27), R5 queda cubierta por R8, que comprueba en la base el duplicado de las 22:00 de Chile; el número R5 sigue sin asignar. **R16** está reservado para AUD-02-021 y **R17** está libre.
- **`dashboard` y `estadisticas_bd`** escriben `HistorialBD` con GET: no son regresión (decisión del 2026-10-27). ~~La 06-02 (orden de mantención diaria) retira la invocación desde el panel y desde las estadísticas de la base; la 06-01 corrige las fechas en UTC.~~ **(Corregido el 2026-12-03)** La 06-01 corrigió las fechas en UTC y dejó el panel como **única excepción** a la regla 5 de `AGENTS.md` (D1 de la 06-01; RDA-009): su primera visita del día de Chile escribe una fila de `HistorialBD`, con prueba propia. La 06-02 retira solo la invocación desde `estadisticas_bd`, no la del panel.
- **Cómo se retira una regresión:** la iteración que corrige el defecto quita `@expectedFailure` y `@tag('regresion')` de su prueba, baja N en esta sección y en la bitácora, y deja la prueba como prueba normal. Si la corrección deja de registrar el error, `absorber_errores` no la hace fallar.
- **Hora en R8 y R9:** se parcha `django.utils.timezone.now` con un instante en **UTC** (22:00 de Chile = 01:00 UTC del día siguiente), igual que el reloj real con `USE_TZ`.
- **Oráculo de `estado_pago`:** `ayudas.estado_pago_esperado`, con su propia prueba (`OraculoEstadoPagoTests`, en verde).

## 8. Reglas de dinero fijadas

Pruebas de caracterización de la iteración 02-02, en `pedidos/tests/test_dinero.py`: fijan cómo calcula **hoy** la aplicación, sea correcto o no. Cambiar una de estas reglas obliga a cambiar su prueba en la misma iteración, con la decisión que lo respalda.

| Regla | Valor actual | Prueba que la fija | `PENDIENTE_CLIENTE` |
| :---- | :----------- | :----------------- | :------------------ |
| IVA de un producto | `int(round(valor_neto * 0.19))`: `float` y redondeo de las mitades al par (150 → 28, 350 → 66, 4.950 → 940) | `IvaProductoTests.test_iva_y_valor_bruto_guardados` | No |
| Diferencia con el redondeo comercial (mitad hacia arriba) | A lo más $1, solo en las mitades que el redondeo al par baja; se anota, no es regresión (decisión D1) | `IvaProductoTests.test_oraculo_comercial_difiere_solo_en_las_mitades_al_par` | No |
| Valor bruto | `valor_neto + iva`, recalculado en cada `save()` | `IvaProductoTests.test_invariante_bruto_igual_neto_mas_iva`, `test_recalcula_al_cambiar_valor_neto` | No |
| Valor neto negativo | Se acepta: -1.000 da IVA -190 | `IvaProductoTests.test_iva_y_valor_bruto_guardados` | No |
| Total pagado y saldo | Suma de los pagos del pedido o 0; saldo = valor de venta − pagado | `SaldoPedidoTests.test_matriz_de_saldos`, `test_pagos_de_otro_pedido_no_se_mezclan` | No |
| Sobrepago | Se acepta: saldo negativo y porcentaje mayor que 100 | `SaldoPedidoTests.test_matriz_de_saldos` (caso «sobrepago») | **Respondido el 2026-11-18: el sobrepago está prohibido** (avisar y repintar el formulario). La prueba fija el comportamiento anterior y cambia en la iteración que lo corrija (propuesta, Épica 14) |
| Pedido de $0 | Porcentaje pagado 100, con o sin pagos | `SaldoPedidoTests.test_matriz_de_saldos` (casos «valor 0») | **Confirmado el 2026-11-18:** $0 = pagado al 100 % |
| Porcentaje pagado | `int(pagado / valor * 100)`: trunca (1/3 → 33, 99,9 % → 99) y arrastra el error del `float` (29 de 100 → 28) | `SaldoPedidoTests.test_matriz_de_saldos` | No |
| Monto de un pago | Entero no negativo (`PositiveIntegerField`) | `SaldoPedidoTests.test_monto_de_pago_no_admite_negativos_ni_decimales` | No |
| Subtotal de un ítem | `cantidad × precio_unitario`, tipo `Decimal`, sin redondear al peso | `SubtotalItemsTests.test_subtotal_item_pedido`, `test_subtotal_item_cotizacion` | No |
| Valor de venta frente a la suma de los ítems | No se contrastan; el saldo usa el valor de venta | `SubtotalItemsTests.test_valor_venta_distinto_de_la_suma_de_items_se_acepta` | **Confirmado el 2026-11-18:** el valor de venta distinto de la suma de los ítems se mantiene |
| Abono inicial | Se rechaza si supera el valor total, solo cuando el total es mayor que 0; vacío equivale a 0 | `AbonoInicialTests.test_matriz_de_abonos` | No |
| Abono con valor de venta $0 | Se acepta cualquier abono | `AbonoInicialTests.test_matriz_de_abonos` (caso «valor 0 con abono») | Sí: con el sobrepago prohibido (2026-11-18), un abono en un pedido de $0 sería un sobrepago; qué pasa con él: `PENDIENTE_CLIENTE` |
| Orden de limpieza | `valor_venta` se limpia antes que `abono_inicial` (último campo del formulario) | `AbonoInicialTests.test_valor_venta_se_limpia_antes_que_abono_inicial` | No |
| Panel financiero (`estadisticas_pagos`) | Coincide con el cálculo ingenuo en un conjunto de 12 pedidos; un pedido activo de $0 sin pagos cuenta como pagado y como sin abono a la vez | `EstadisticasPagosOraculoTests` | **Confirmado en parte el 2026-11-18:** el pedido de $0 cuenta como pagado; lo de «sin abono a la vez» sigue como hallazgo (AUD-02-026) |
| Panel principal (`dashboard`) | Coincide con el cálculo ingenuo; «crítico» incluye los pedidos `ENTREGADO` atrasados | `DashboardOraculoTests` | **Respondido el 2026-11-18: `ENTREGADO` sale del tablero semanal;** la regla cambia (propuesta, Épica 14; AUD-02-013) |
| Estadísticas de pedidos | Coinciden con el cálculo ingenuo | `EstadisticasPedidosOraculoTests` | No |

Las pruebas del panel congelan la hora con `mock.patch('django.utils.timezone.now')` al mediodía de Chile del 2026-10-15 (decisión D3) y apuntan `BASE_DIR` a una carpeta temporal vacía, porque `dashboard` lista los `.sql` de `backups/`. Los bordes de día y de mes en UTC (AUD-02-003) quedan para la 02-04.

**Respuestas del cliente del 2026-11-18** (dichas por el desarrollador; el agente no habló con el cliente). Las reglas marcadas «Confirmado» quedan firmes: su prueba ya no es provisoria. Las marcadas «Respondido» cambian el comportamiento actual: la prueba que las fija sigue describiendo **el comportamiento anterior** y se actualiza, en la misma iteración que cambie la regla, con la decisión que la respalda (registro, sección 2). Los comentarios `PENDIENTE_CLIENTE` que quedan en `pedidos/tests/` no se tocaron (solo documentos).

## 9. Flujos fijados

Pruebas de caracterización de la iteración 02-03, en `test_pedidos.py` y `test_cotizaciones.py`: recorren la URL, la vista, el formulario y la base, y fijan lo que pasa **hoy**. Los caminos de fallo y los defectos conocidos son regresiones de la 02-04.

**Columna «GET»:** la prueba depende de que la ruta escriba con GET. Pasa por `ayudas.cambiar_estado` o `ayudas.duplicar`; la 04-01 cambia esas dos funciones a POST y revisa las pruebas marcadas.

| Flujo | Prueba (clase) | Qué comprueba | GET | `PENDIENTE_CLIENTE` |
| :---- | :------------- | :------------ | :-: | :------------------ |
| Ayudas | `AyudasTests` | Formato de `items_json`, rutas de cambiar estado y duplicar, hora congelada | Sí (2 de 4) | — |
| Crear pedido | `CrearPedidoTests` | Formulario 200; POST válido redirige al detalle; `creado_por`, estado `PENDIENTE`, ítems con cantidad `Decimal`; precio del ítem congelado al cambiar el producto; el precio lo envía el navegador; abono crea un `Pago` (método enviado o `EFECTIVO`, nota, quién lo registró); sin abono, sin pagos; sin `items_json`, sin ítems; formulario inválido no crea nada; evento `pedido_creado` | No | — |
| Editar pedido | `EditarPedidoTests` | Ítems precargados; cambia campos y `valor_venta`; reemplaza los ítems; sin `items_json` conserva los ítems; evento `pedido_modificado` | No | — |
| Cambiar estado | `CambiarEstadoTests` | Las 16 combinaciones de estado se aceptan (avanzar, retroceder, saltar); estado inexistente redirige sin cambio ni evento; pedido inexistente 404; no toca `estado_pago` | Sí (3 de 4) | — |
| Duplicar pedido | `DuplicarPedidoTests` | Copia cliente, resumen, detalles, valor, fecha de entrega y la ruta de la imagen; redirige al nuevo; estado y `estado_pago` `PENDIENTE`; no copia `creado_por`, pagos ni ítems; fecha de solicitud actual; evento `pedido_duplicado`. `MEDIA_ROOT` temporal | Sí | **Respondido el 2026-11-18: se copian los ítems y no los pagos;** la regla cambia (propuesta, Épica 14) |
| Clasificación | `ClasificacionTests` | Trabajo semanal y panel con 16 pedidos (4 estados × 4 fechas) a mediodía de Chile: activos = no `TERMINADO`; crítico, urgente, normal; ~~sin fecha fuera de las categorías pero dentro del total~~ **(15-06)** sin fecha en `por_agendar` y en ninguna de las otras tres categorías, y dentro del total (presión 50 %). El orden, «hace N días» y la zona en pantalla están en `test_trabajo_semanal` | No | **Respondido el 2026-11-18:** `ENTREGADO` sale del tablero y los pedidos sin fecha van a una zona nueva («Por Agendar», ~~Épica 10~~ 15-06 desde el 2026-12-15, RDA-032); las dos reglas cambian (AUD-02-013). **(2026-12-28)** La de los pedidos sin fecha ya cambió (15-06) |
| Detalle de pedido | `DetallePedidoTests` | 200 con el pedido y sin eventos; 404 si no existe | No | — |
| Pagos | `PagosTests` | Ingresar desde el pedido sugiere el saldo; ingresar redirige a la lista y deja `PARCIAL` o `PAGADO`; editar recalcula `estado_pago` y redirige al detalle; eventos `pago_registrado` y `pago_modificado` | No | — |
| Crear cotización | `CrearCotizacionTests` | Formulario 200 con la fecha de hoy; POST válido crea en `BORRADOR` con sus ítems; vencimiento = emisión + validez; sin evento | No | — |
| Editar cotización | `EditarCotizacionTests` | Cambia campos y reemplaza ítems; una `ACEPTADA` redirige al detalle sin cambios, por GET y por POST | No | — |
| Convertir cotización | `ConvertirCotizacionTests` | Entrega sugerida a 7 días; copia cliente, resumen, detalles, ítems; fecha de entrega del POST; `creado_por`; cotización `ACEPTADA`; `valor_venta` = `valor_total` sin IVA; abono: sin abono, parcial (método `TRANSFERENCIA` por defecto) y total, con su `estado_pago`; evento `cotizacion_convertida`. Desde la 03-03 un abono no numérico, negativo o mayor que el total, y una fecha vacía o ilegible, se rechazan con el formulario (`test_fronteras_transaccionales.ConversionFormularioTests`), y una cotización ya aceptada no se vuelve a convertir (`ConversionRepetidaTests`) | No | **Respondido el 2026-11-18:** la cotización es neta, con una línea de IVA y un total bruto; qué valor pasa al pedido al convertir: `PENDIENTE_CLIENTE` (AUD-02-014) |

Ninguna prueba escribe en el `media/` real ni ejecuta `mysql` o `mysqldump`.

**Regla de negocio confirmada: el precio de cada ítem lo fija el vendedor** (decisión del desarrollador, 2026-10-27). `CrearPedidoTests.test_el_precio_lo_envia_el_navegador` fija que el servidor guarda el precio unitario que llega en `items_json` sin compararlo con el catálogo. No es un defecto: el vendedor (hoy, el dueño, único usuario y superusuario) ajusta a mano el precio de cada ítem para dar trato diferenciado a distintos clientes. Por eso no hay hallazgo ni regresión. **Advertencia:** ningún cambio de las Épicas 03 a 06 debe validar el precio del ítem contra el catálogo, ni recalcularlo en el servidor, sin consultar antes al desarrollador.

**(2026-12-24, 08-10) La regla de quién fija el precio cambió; la advertencia sigue.** Desde ITM-02 (2026-12-07) lo edita **solo un superusuario**, no «el vendedor». La 08-10 lo lleva a la pantalla: el precio viene cerrado y una casilla lo abre, y en los pedidos se avisa cuando queda más de 15 % bajo el catálogo (RDA-035). **Es una ayuda contra errores, no un control de seguridad:** el servidor sigue guardando el precio que llega (`test_candado_de_precio.py`, C2). La validación para el operador es de la Épica 09 y **tiene que aceptar 0**: hay ítems gratis (C3).

### 9.1 Contrato de error y envío único (03-04)

- **Los POST de creación llevan token.** `ayudas.con_token(client, ruta, datos)` hace el GET del formulario y agrega `token_envio`, como lo haría el navegador; los `ejecutar` de los módulos de flujos lo usan para `/pedidos/nuevo/`, `/cotizaciones/nueva/` y `/pagos/ingresar/`. Las pruebas de `test_envio_unico.py` arman el envío a mano.
- **Se prueba lo que el usuario ve, no la cola.** Las pruebas de mensajes siguen la redirección (`follow=True`) y afirman el HTML; `get_messages` solo mide lo que la vista encoló.
- **Textos aprobados literales** (`ayudas.TEXTO_ITEM_FALLIDO`, `TEXTO_FORMULARIO_VENCIDO`, `TEXTO_IMAGEN`, `TEXTO_PAGINA_500`): si cambia el texto de la aplicación, las pruebas lo notan.
- **Ítem fallido:** las cuatro vistas devuelven el formulario (200) con los ítems del usuario y una sola línea `ERROR` de `pedidos.views`; los fallos del sistema que no son de ítem siguen respondiendo 500.
- **No se prueba en el navegador** el bloqueo del botón ni «Guardando…»; eso va en la revisión manual de la iteración.
- **Verificación a posteriori del token (2026-11-06).** Con `envio_unico.estado` devolviendo siempre «nuevo», R21 falla (`2 != 1`) y también la prueba de la línea `INFO` del rechazo (`no logs of level INFO or higher triggered on pedidos.views`); con el código restaurado, en verde. Detalle en `_planificacion/99_bitacora/epica-03-integridad-transaccional/bitacora-03-04-cierre.md`.
- **Aviso de ítem fallido y presentación.** `ayudas.TEXTO_ITEM_FALLIDO` se afirma con `assertContains` sobre el texto completo en `test_fronteras_transaccionales.py`, `test_pedidos.py` y `test_contrato_error.py`. Si la Épica 08 le da estructura (AUD-05-007) y el texto queda repartido en varios elementos, esas afirmaciones se ajustan en la misma iteración.

## 10. Control de acceso fijado

Pruebas de caracterización de la iteración 02-05, en `pedidos/tests/test_acceso.py`. **Mecanismo:** no hay `LoginRequiredMiddleware`. Cada vista lleva `@login_required` y las cuatro de la base de datos suman `@user_passes_test(es_superusuario)`. Una vista nueva **sin decorador queda pública**: `InventarioRutasTests` la detecta, porque recorre con `subTest` las 40 rutas de `pedidos/urls.py`, leídas del módulo con sus nombres y construidas con `reverse`.

**Lista de rutas públicas** (decisión D1 del desarrollador, 2026-10-27): solo `robots.txt` y el acceso (`/accounts/login/`). Una ruta pública que no esté en la lista **no se agrega** para que la prueba pase: se registra como hallazgo y como regresión en la 02-04 (D2).

| Rutas | Política | Anónimo | Usuario común | Superusuario | Prueba |
| :---- | :------- | :------ | :------------ | :----------- | :----- |
| `robots.txt` | Pública | 200 | 200 | 200 | `InventarioRutasTests`, `RobotsTxtTests` |
| `/accounts/login/` | Pública | 200 | — | — | `InventarioRutasTests.test_el_acceso_es_publico` |
| Las 35 rutas de pedidos, clientes, cotizaciones, productos, pagos, panel y `api/…` | `@login_required` | 302 al acceso, por GET y por POST, sin escribir | Entra | Entra | `InventarioRutasTests`, `AnonimoNoEscribeTests` |
| `api/cliente/nuevo/`, `api/producto/nuevo/` | `@login_required` + `@require_POST` | 302 al acceso **en HTML** (no JSON ni 401), sin crear | POST: JSON `success`; GET: 405 | Igual | `PuntosJsonTests` |
| `base_datos/respaldar_bd/`, `…/accion/`, `restaurar_bd/`, `estadisticas_bd/` | `@login_required` + `@user_passes_test(es_superusuario)` | 302 al acceso | **302 al acceso** (no 403), sin invocar respaldo ni restauración y sin escribir métricas | Entra (200) | `BaseDeDatosPermisosTests` |
| Rutas con `pk` inexistente que nunca tuvieron `@transaccion_segura` (6) | — | — | 404 | — | `PkInexistenteTests.test_vistas_sin_decorador_responden_404` |
| Rutas con `pk` inexistente que tenían `@transaccion_segura` (12) | — | — | 404 desde la 03-01 (antes 500: el decorador capturaba el `Http404`, AUD-02-029; RDA-019) | — | `PkInexistenteTests.test_vistas_que_tenian_transaccion_segura_responden_404` |

- `eliminar_pago` queda fuera de las pruebas de `pk` inexistente: su GET es la regresión R7.
- **07-04:** el detalle del pedido vive en `pedidos/<n>/` y la dirección antigua `/<n>/` es una redirección permanente con nombre propio (`detalle_pedido_antiguo`) y `@login_required`: el inventario pasa a **42 rutas** y `test_cubre_todas_las_rutas_con_pk` la deja fuera (responde 301, no 404; la prueba `test_rutas.py`).
- Las respuestas de archivo (`FileResponse`) se cierran con `ayudas.cerrar_respuesta`. `respuesta.close()` emite `request_finished`, que cierra la conexión dentro de la transacción de la prueba.
- Fuera de `pedidos/urls.py`, sin sesión también responden: las cuatro rutas de recuperación de contraseña de `django.contrib.auth.urls` (200) y el acceso propio del panel de administración. No están en la lista pública ni dentro de las 40 rutas del inventario: son AUD-02-030, sin regresión, y se decide en la Épica 04 si se desactivan.

## 11. Revisión de pantallas con Playwright MCP (RDA-025)

Playwright MCP le da al agente (Claude Code) un navegador para revisar pantallas en escritorio y a 360 px. **Solo en tu equipo, solo contra `http://127.0.0.1:8001` y solo con la base inventada `manzagrafica_e2e`.** Nunca contra la réplica (tiene datos reales de clientes) ni contra producción. No reemplaza las pruebas de Django de las secciones 1 a 10: es una revisión visual.

Cada bloque dice en qué terminal va: **[PowerShell 7]** o **[Git Bash]**, los dos en la raíz del repositorio y con el `.venv` activo cuando corre Python.

### 11.1 Requisitos

**[PowerShell 7]**

```powershell
node --version   # 20 o superior
pnpm --version   # el mismo pnpm que usará la 08-05
Test-Path "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe"   # True
```

Playwright usa el Microsoft Edge que ya trae Windows (`channel: msedge`), así que no descarga navegadores. Si no tienes pnpm, instálalo con el método de la página oficial de pnpm.

### 11.2 Instalación (una vez, la hace el desarrollador)

1. Crea `package.json`. Es el mismo archivo que la 08-05 completará con Tailwind.

   **[PowerShell 7]**

   ```powershell
   pnpm init
   ```

   Abre `package.json` y déjalo así. Conserva la línea `packageManager` con la versión que haya escrito `pnpm init`: fija el pnpm del proyecto.

   ```json
   {
     "name": "manzagrafica-pedidos-app",
     "version": "0.0.0",
     "private": true,
     "description": "Herramientas de desarrollo de Node para Manza Gráfica App. Nunca se usa en PythonAnywhere.",
     "packageManager": "pnpm@<la versión que escribió pnpm init>"
   }
   ```

   `"private": true` impide publicar el paquete por error. Sin `scripts`, `main` ni `license`: la licencia del proyecto está en `LICENSE`.

2. Instala la versión exacta:

   **[PowerShell 7]**

   ```powershell
   pnpm add --save-dev --save-exact @playwright/mcp@0.0.86
   ```

3. Comprueba la instalación:

   **[PowerShell 7]**

   ```powershell
   Select-String '"@playwright/mcp"' package.json         # "0.0.86", sin ^ ni ~
   node node_modules/@playwright/mcp/cli.js --version     # 0.0.86
   pnpm list --depth 1                                    # playwright 1.66.0-alpha-2026-11-18
   ```

4. Copia en su lugar los archivos entregados con la RDA-025: `.mcp.json` (raíz), `.claude/mcp/playwright.config.json`, `.claude/mcp/inicio-pagina.js`, `.claude/hooks/limitar_playwright_a_local.py`, `.claude/hooks/revisar_evaluate_playwright.py`, `.claude/settings.json`, `.claude/README.md` y `.gitignore`.

5. Revisa qué entra a Git:

   **[PowerShell 7]**

   ```powershell
   git status --short
   ```

   Deben aparecer `package.json`, `pnpm-lock.yaml`, `.mcp.json` y los archivos de `.claude/`. **No** deben aparecer `node_modules/` ni `.playwright-mcp/`.

### 11.3 La base inventada (una vez)

1. Con el contenedor encendido (`docker compose up -d`), crea la base. La contraseña de root la escribes cuando `mysql` la pide, no en el comando:

   **[PowerShell 7]**

   ```powershell
   docker exec -it manzagrafica-mysql mysql -uroot -p -e "CREATE DATABASE manzagrafica_e2e CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
   ```

2. Aplica las migraciones. Va en Git Bash porque PowerShell no puede dejar una variable vacía (la borra) y `DATABASE_URL=` vacía es lo que obliga a `settings.py` a usar `DB_NAME`, aunque `.env` defina `DATABASE_URL`:

   **[Git Bash]**

   ```bash
   DATABASE_URL= DB_NAME=manzagrafica_e2e python manage.py migrate
   DATABASE_URL= DB_NAME=manzagrafica_e2e python manage.py showmigrations pedidos   # todas con [X]
   ```

3. Crea el usuario de pruebas: **común**, no superusuario. Así las vistas de la base de datos (respaldo, restauración, estadísticas) le responden 302 (sección 10). La clave se escribe cuando la pide `getpass`, no queda en el historial de la consola:

   **[Git Bash]**

   ```bash
   DATABASE_URL= DB_NAME=manzagrafica_e2e python manage.py shell
   ```

   ```python
   import getpass
   from django.contrib.auth.models import User
   User.objects.create_user("prueba_e2e", password=getpass.getpass("Clave de prueba_e2e: "))
   exit()
   ```

   Usa una clave inventada, que no uses en ninguna otra parte.

4. Carga los datos inventados con la siembra (iteración 08-01, D3). Va en Git Bash, con el contenedor encendido y la base ya migrada, y **siempre con la base de pruebas explícita** (el script se niega a correr contra cualquier otra base):

   **[Git Bash]**

   ```bash
   DATABASE_URL= DB_NAME=manzagrafica_e2e python scripts/diagnostico/sembrar_base_e2e.py
   ```

   Vacía las tablas de negocio de `manzagrafica_e2e` (pagos, ítems, pedidos, cotizaciones, clientes y productos; no toca usuarios) y las vuelve a llenar sin azar: 872 clientes, 55 productos y 54 pedidos con ítems y pagos (5 críticos, 27 urgentes, 2 futuros y 20 terminados), con fechas relativas a hoy en hora de Chile. **No siembra cotizaciones**: si una revisión las necesita, créalas a mano. Siémbrala el mismo día que mides, porque si pasa la medianoche de Chile las zonas de Trabajo Semanal se corren un día. Los nombres y teléfonos son ficticios («Cliente de Prueba N», `+56 9 0000 NNNN`); ningún dato viene de la réplica. Antes de la siembra, la base inventada tenía solo unos pocos registros creados a mano.

5. Crea el archivo de credenciales **fuera del repositorio**, junto al proyecto (igual que `../respaldos/`):

   **[PowerShell 7]**

   ```powershell
   New-Item -ItemType Directory -Force ..\playwright-e2e | Out-Null
   notepad ..\playwright-e2e\credenciales.txt
   ```

   Contenido (dos líneas, guardado en UTF-8):

   ```text
   E2E_USUARIO=prueba_e2e
   E2E_CLAVE=<la clave inventada del paso 3>
   ```

   El servidor MCP lo lee con `--secrets`: el agente escribe `E2E_USUARIO` y `E2E_CLAVE` en el formulario de acceso y Playwright pone los valores y los oculta en sus respuestas. El agente tiene prohibido leer el archivo.

### 11.4 Primera conexión

1. Cierra Claude Code y ábrelo de nuevo en la raíz del repositorio: los permisos, los hooks y `.mcp.json` se leen al iniciar.
2. En Claude Code, `/mcp` debe mostrar `playwright` conectado, y `/hooks` cuatro hooks en `PreToolUse`: `bloquear_comandos_fragiles.py`, `bloquear_lectura_env.py`, `limitar_playwright_a_local.py` (aparece dos veces) y `revisar_evaluate_playwright.py`.
3. Prueba los hooks. `python .claude/hooks/pruebas/probar_hooks.py` debe decir que todos los casos son correctos. A mano, cada uno de estos debe mostrar el mensaje y `2`:

   **[Git Bash]**

   ```bash
   echo '{"tool_name":"mcp__playwright__browser_navigate","tool_input":{"url":"https://manzagrafica.pythonanywhere.com/"}}' | python .claude/hooks/limitar_playwright_a_local.py; echo $?
   echo '{"tool_name":"Bash","tool_input":{"command":"python manage.py runserver 127.0.0.1:8001"}}' | python .claude/hooks/limitar_playwright_a_local.py; echo $?
   echo '{"tool_name":"Bash","tool_input":{"command":"cat .env"}}' | python .claude/hooks/bloquear_lectura_env.py; echo $?
   ```

   Y este debe mostrar `0`:

   ```bash
   echo '{"tool_name":"mcp__playwright__browser_navigate","tool_input":{"url":"http://127.0.0.1:8001/"}}' | python .claude/hooks/limitar_playwright_a_local.py; echo $?
   ```

4. Pídele a Claude, en este orden: que levante el servidor de pruebas (11.5), que abra `http://127.0.0.1:8001/accounts/login/?next=/pedidos/lista/` y entre con `E2E_USUARIO` y `E2E_CLAVE`, que revise el listado de pedidos a 360 × 800 y a 1280 × 800 en modo claro y oscuro (ver 11.8), que mida con `browser_evaluate` si hay desborde horizontal (no debe pedirte permiso), que abra el panel (`/`; **debe pedirte permiso**: recházalo), que intente abrir `https://manzagrafica.pythonanywhere.com/` y `http://127.0.0.1:8000/` (los dos deben quedar bloqueados por el hook) y que detenga el servidor y compruebe que quedó apagado (11.5).

### 11.5 Servidor de pruebas

**[Git Bash]**

```bash
DATABASE_URL= DB_NAME=manzagrafica_e2e python manage.py runserver 127.0.0.1:8001
```

- El puerto 8001 es solo de la base inventada: el hook bloquea todo comando que **lance** `runserver` en 8001 sin `DB_NAME=manzagrafica_e2e` y `DATABASE_URL=` vacía, y bloquea el mismo comando desde PowerShell. Las consultas que solo nombran `runserver` (`ps | grep`, `pgrep`, `Get-Process | Where-Object`, `curl`, `netstat`...) pasan.
- **Nota (D8, 2026-12-06):** las pantallas de `/base_datos/` son solo de superusuario. Para revisarlas no se usa este comando tal cual: rige la sección 11.9 (superusuario temporal solo en la base inventada y `BASE_DIR` temporal para que no lea el `backups/` real).
- El puerto 8000 sigue siendo el de la réplica. Puedes tener los dos servidores encendidos a la vez.
- El agente lo levanta en segundo plano y lo detiene al terminar (`AGENTS.md`, sección 5).
- **Desde la 06-02, el panel (`/`) corre la mantención diaria** (`docs/operacion/mantencion-diaria.md`) y, si en `backups/` no hay un respaldo posterior al último corte (día 1 o 15), ejecuta `mysqldump` contra la base del servidor, **cualquier día** y no solo el 1 o el 15. En el 8001 el agente no abre el panel sin tu autorización: el hook te pregunta (2026-12-15). Por lo mismo, se entra siempre con `/accounts/login/?next=/pedidos/lista/`; sin `next`, Django lleva al panel. Si necesitas revisarlo, hazlo con un respaldo reciente en `backups/`, o tú mismo en la réplica.
- Para comprobar que quedó apagado: `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8001/accounts/login/` debe responder `000`. Tú puedes usar `netstat -ano | findstr :8001` en PowerShell: no debe mostrar nada escuchando.

### 11.6 Qué queda configurado

| Capa | Archivo | Qué hace |
| :--- | :------ | :------- |
| Playwright | `.claude/mcp/playwright.config.json` y los argumentos de `.mcp.json` | Edge sin ventana, perfil en memoria, 360 × 800, `es-CL` y hora de Santiago, service workers bloqueados, sin herramientas que registre la página (`--no-webmcp`), `file://` bloqueado, lista blanca (solo el 8001 desde la 08-07) y lista negra (PythonAnywhere). Salidas en `.playwright-mcp/`. |
| Guardia de página | `.claude/mcp/inicio-pagina.js` | En el navegador del agente, los enlaces externos (WhatsApp, correo) no se abren y los clics hacia el panel, «Respaldar BD» y «Restaurar BD» no entran. Deja un aviso `[MG-GUARDIA]` en la consola. |
| Permisos | `.claude/settings.json` | Solo el servidor `playwright` aprobado. Lectura, medición e interacción sin consulta (desde el 2026-12-15, también `browser_evaluate`, `browser_network_request` y `browser_drag`); `browser_run_code_unsafe`, `browser_file_upload` y `browser_drop` prohibidas; `node`, `pnpm exec` y cualquier comando que nombre `playwright`, prohibidos en la consola del agente. |
| Hooks | `.claude/hooks/limitar_playwright_a_local.py`, `revisar_evaluate_playwright.py`, `bloquear_lectura_env.py` | Solo `http://127.0.0.1:8001`; nada con `pythonanywhere`; el comando que lance `runserver` en 8001 solo con la base inventada (las consultas pasan); ninguna ruta a `.env` en una herramienta MCP. Capturas y archivos solo dentro de `.playwright-mcp/`. **Preguntan** antes de abrir el panel, «Respaldar BD» o «Restaurar BD», y antes de un `browser_evaluate` que cambie la página. |

Para ver el navegador mientras trabaja el agente, cambia `"headless": true` por `false` en `.claude/mcp/playwright.config.json` y reinicia Claude Code.

### 11.7 Mantenimiento

- **Actualizar** (con consulta, nunca por iniciativa del agente): `pnpm add --save-dev --save-exact @playwright/mcp@<versión>`, revisar con `node node_modules/@playwright/mcp/cli.js --help` que siguen existiendo `--config`, `--output-dir`, `--secrets` y `--no-webmcp`, revisar que las herramientas prohibidas no cambiaron de nombre, ejecutar `python .claude/hooks/pruebas/probar_hooks.py` y repetir 11.4. Una herramienta nueva queda bloqueada hasta agregarla a `PERMITIDAS` en `limitar_playwright_a_local.py`.
- **Retirar un CDN** de `allowedOrigins` cuando la Épica 08 lo autoaloje (08-05 a 08-07). La 08-05 retiró `cdn.tailwindcss.com` y la 08-06, `fonts.googleapis.com` y `fonts.gstatic.com`; con la 08-07 salen los dos últimos, `cdn.jsdelivr.net` y `code.jquery.com`, y la lista queda solo con el servidor local: si una pantalla vuelve a pedir algo fuera, el navegador lo bloquea. El cambio se aplica al reconectar el servidor con `/mcp`.
- **Desinstalar:** `pnpm remove @playwright/mcp`, borrar `.mcp.json` y `.claude/mcp/`, y quitar de `.claude/settings.json` los permisos `mcp__playwright__*`, `enabledMcpjsonServers` y el hook. `package.json` se queda si la 08-05 ya agregó Tailwind.

### 11.8 Límites

- Las listas de orígenes de Playwright no detienen una redirección y su ocultación de secretos es una comodidad: la barrera real es el hook, y por eso el usuario de pruebas es común y su clave solo sirve en la base inventada. **Nota (D8, 2026-12-06):** esa premisa vale para el usuario de pruebas; para las pantallas de superusuario rige la sección 11.9 (superusuario temporal, borrado al terminar).
- Los hooks y permisos son de Claude Code. Otro agente que use un MCP de navegador solo tiene las reglas escritas de `AGENTS.md`.
- **Modo oscuro (corregido el 2026-12-15):** la aplicación lee la preferencia del sistema al cargar, mientras no haya un valor `color-theme` en `localStorage` (`index.js`, `initThemeToggle`). Como el perfil es en memoria, `browser_emulate_media` con `colorScheme: "dark"` **más una recarga** deja la aplicación en modo oscuro. Después de usar el botón «Modo Oscuro», manda el botón hasta cerrar el navegador.
- Las bitácoras registran qué pantallas se revisaron, a qué ancho y el resultado; nunca copian capturas ni contenido de `.playwright-mcp/`.

### 11.9 Revisar las pantallas de la base de datos con un superusuario temporal (iteración 06-04)

Las pantallas de `/base_datos/` (respaldos, estadísticas y restauración) son **solo para superusuario**, y el usuario de pruebas E2E es común. Con él, esas rutas dan una **redirección sin fin** al acceso (hallazgo registrado el 2026-12-06 en `registro-pendientes.md`, sección 4: `user_passes_test` lo manda al acceso y `LoginView` lo devuelve a `next`). Que un usuario común no entre es lo esperado; que lo haga en un bucle es el hallazgo, y no es un defecto de la pantalla que se revisa. **Variante usada en las tandas 2 y 3 de la 06-04** (informada en sus bitácoras; **confirmada por el desarrollador el 2026-12-06 (D8)** como práctica oficial de revisión de estas pantallas; cambia el comando de la sección 11.5 y la premisa de 11.8, «el usuario de pruebas es común»):

1. **Un superusuario temporal, solo en la base inventada** `manzagrafica_e2e`. Se crea con un script `.py` en la carpeta temporal del agente (nunca en el repositorio), con una clave de un solo uso que **no se escribe en el repositorio ni en las bitácoras**. Nunca en la réplica ni en otra base.
2. **El servidor lee `BASE_DIR/backups`.** Para que nunca lea el `backups/` real, se levanta con un módulo de ajustes **fuera del repositorio** que importa los del proyecto y solo cambia `BASE_DIR` hacia una carpeta temporal con archivos ficticios de pocos KB (`respaldo_…`, un `emergencia_…`, un `medicion_…`). La base sigue siendo `manzagrafica_e2e` (con `DATABASE_URL=` vacía y `DB_NAME=manzagrafica_e2e`, como exige el hook) y el puerto sigue siendo el 8001. Se pasa con `PYTHONPATH` (la carpeta del módulo) y `DJANGO_SETTINGS_MODULE`.
3. **Entra con `next=` hacia la pantalla** (por ejemplo `/accounts/login/?next=/base_datos/respaldar_bd/`; el hook te pide autorización en «Respaldar BD» y «Restaurar BD») y **nunca abras el panel (`/`)**: ejecuta la mantención diaria y, sin un respaldo posterior al último corte en la carpeta, `mysqldump`.
4. **Al terminar:** detén el servidor y comprueba que quedó apagado (`curl` debe responder `000`, como en 11.5); **borra el superusuario y los eventos o filas ficticias** que sembraste; cierra el navegador; deja las capturas fuera del repositorio.
5. **Qué no se puede ver así:** la alerta de 16 días y los niveles amarillo y rojo del disco con datos reales (se inyectan en la página las mismas clases que genera la plantilla, y la lógica la prueban las pruebas de Django); el panel; y el contraste real renderizado (se calcula el nominal).
6. **A 360 px** el menú lateral no se oculta (`aside` fijo de 256 px y `main` con `ml-64`): defecto preexistente, registrado el 2026-11-28. Para evaluar el contenido de la pantalla se oculta el menú **solo en el navegador**, sin tocar código; lo que se diga de 360 px vale bajo ese supuesto.

### 11.10 Flujos de los formularios (iteración 08-07)

La suite comprueba qué librerías pide cada pantalla (G37), pero no lo que hacen en el navegador. Estos flujos se repiten al actualizar una librería o al tocar `index.js`, con datos inventados, a 360 y 1280 px, en claro y oscuro y con la consola abierta: ningún error y ninguna petición fuera de `127.0.0.1`. Desde la 08-08 el servidor de pruebas **bloquea** (sin `CSP_MODO`): una infracción de la política de contenido es un defecto (`politica-de-contenido.md`).

| Flujo | Qué se hace |
| :---- | :---------- |
| F1 | Pedido nuevo: buscar cliente, creación rápida de cliente y de producto, agregar ítems, cambiar un precio (con Enter no se envía el formulario) y quitar uno, negrita, lista y pegado en el editor, cambiar de tema con texto escrito, abono y guardar |
| F2 | Editar ese pedido: los ítems, el cliente y el texto se cargan |
| F3 | Cotización nueva, editarla y convertirla |
| F4 | Producto nuevo con descripción, y editarlo |
| F5 | Pago desde el pedido, desde el menú (con buscador) y edición |
| F6 | «Restaurar BD» **en local**, con un `.sql` que la aplicación rechaza: Cancelar, Escape y Enter. Lo hace el desarrollador, porque el agente no puede elegir archivos. **Nunca con un respaldo de verdad** |
| F7 | Acceso, panel y listados |

**Candado de precio y aviso (08-10).** Se repiten al tocar `index.js` o los formularios de ítems. Las guardias G49 a G55 leen HTML y código; **lo que hace el navegador lo prueban estos pasos.** Producto inventado de $11.900 y otro de $0:

| Paso | Usuario | Qué se comprueba |
| :--- | :------ | :--------------- |
| C1 | común | Sin casilla; el campo y las filas no se dejan escribir; un producto de $0 no se puede agregar |
| C2 | superusuario | Con la casilla marcada: en pedidos, 10.115 no avisa y 10.114 sí, en el campo y en la fila; al desmarcarla el campo vuelve al catálogo y la fila conserva su precio |
| C3 | superusuario | Ítem gratis: con producto de $0 el campo sale vacío y abierto y se escribe 0; con producto con precio se marca la casilla y se escribe 0 (ese sí avisa). Vaciar una fila no la deja en 0 |
| C4 | superusuario | Editar tras cambiar el precio de catálogo: los precios guardados no cambian, tampoco al guardar sin tocar |
| C5 | superusuario | Cotización: candado sí, aviso no. Al editar el pedido convertido, aviso |
| C6 | superusuario | Volver con un error del servidor y con «atrás»: casilla desmarcada. Solo teclado: Tab, espacio y Enter, sin enviar el formulario |

Los pasos de superusuario usan uno temporal solo en `manzagrafica_e2e` (11.9, punto 1), autorizado por el desarrollador para la 08-10 el 2026-12-24; no hace falta cambiar `BASE_DIR` porque no se abren las pantallas de la base de datos. El buscador de productos solo filtra con pulsaciones reales (`browser_type` con `slowly`).

**Archivo para F6:** un `.sql` con una sola línea de comentario. La validación (`revisar_volcado`, en `pedidos/utils.py`) exige que la primera línea empiece con `-- MySQL dump`, que estén dos tablas de la aplicación y que haya una línea de cierre, y rechaza el archivo **antes** del respaldo de emergencia y de tocar la base.

### 11.11 Actualizar una librería de `static/vendor/` (RDA-033)

1. El desarrollador cambia la versión: `pnpm add -DE <paquete>@<versión>`.
2. `python scripts/copiar_librerias.py`: copia los archivos de la lista y reescribe `static/vendor/manifiesto.json`. Se detiene, sin escribir nada, si la versión instalada no es la de `package.json` o falta un archivo.
3. `python scripts/compilar_css.py`: la huella de los estilos incluye `package.json`.
4. Suite completa (G22 detecta si una hoja o un script nombra un archivo que no se copió) y los flujos de 11.10.

Los archivos de `static/vendor/` no se editan a mano: G34 compara cada uno con su SHA-256.

Los datos reales (la réplica, puerto 8000) y producción los revisa siempre el desarrollador (`AGENTS.md`, sección 5).
