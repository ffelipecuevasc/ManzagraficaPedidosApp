# Iteración 07-02 · Capa de servicios y selectores

- **Estado:** **Terminada (2026-12-16).** Los bloques A a E se desplegaron como `v7.2-servicios-selectores` (commit `87b7369`, objeto `17a94ec`) y el bloque F como `v7.3-cantidades-decimal` (commit `50493a9`, etiqueta anotada con objeto `e2ba7da`; partida y retroceso `v7.2-servicios-selectores`), los dos el 2026-12-16 y sin retroceso [inferido: no se informó ninguno]. **Día 0 de la `v7.3` [consola, dicho]:** un solo `Starting uWSGI` (Reload a las 16:36:30), `aplicacion_lista` 0,48 s y `ready_in=1s`, `check --deploy` del servidor solo `W005` y `W021`, `nivel=ERROR` 27 y 27 (0 desde el Reload), pantallas sin errores, primera escritura con decimales (`pedido_creado` a las 16:40:48, `1,125` → `1,13`) y primera observación de `eliminar_pedido` (16:45:29), todo sin errores. **El criterio 12 (bloque F) está marcado y las decisiones D1 a D10 están cerradas** (la diferencia con 11 o más cifras significativas la **aceptó el desarrollador**). **Sin observar en producción** (solo las cubren las pruebas): editar un pedido o una cotización, duplicar, convertir una cotización y una cotización con decimales; son pendiente no bloqueante y «Terminada» no las prueba. Detalle del día 0: [bitácora de despliegue](../../99_bitacora/epica-07-arquitectura-codigo/bitacora-07-02-despliegue.md) y [`despliegue.md`, 3.22 y sección 5](../../../docs/operacion/despliegue.md). ~~**En curso: bloques A a E Terminados y verificados en producción (v7.2, 2026-12-16); bloque F hecho en local (2026-12-16), sin commit ni despliegue (`v7.3-cantidades-decimal`, `despliegue.md`, 3.22).** El criterio 12 (bloque F) **sigue sin marcar**: lo marca el cierre, tras el día 0 de la `v7.3`.~~ Detalle del bloque F: [bitácora de ejecución, pasada 5](../../99_bitacora/epica-07-arquitectura-codigo/bitacora-07-02-ejecucion.md) (`a_decimal` en `services/items.py`; lo que se guarda es lo mismo hasta 10 cifras significativas y cambia con más; guardia 9 en `test_capas.py`; 1.055 pruebas `OK`, 2 omitidas). ~~**En curso: bloques A a E Terminados y verificados en producción (v7.2, 2026-12-16); falta el bloque F (`v7.3-cantidades-decimal`).**~~ ~~La 07-02 incluye el bloque F, así que **NO pasa a `Terminada`** hasta que el bloque F se haga, se despliegue y cierre su día 0.~~ **(Cumplido el 2026-12-16, tarde: el bloque F se hizo, se desplegó y cerró su día 0.)** Los bloques A a E se desplegaron como `v7.2-servicios-selectores` y el día 0 cerró con la primera escritura real [consola, 2026-12-16 a las 12:01]: 2 eventos `pedido_creado` desde el Reload, 2 pedidos nuevos, 1 pago (probablemente el abono de una creación [inferido]) y 0 `nivel=ERROR` desde el Reload. **Observado en producción:** crear pedido (dos veces, con su evento). **No observado:** editar, eliminar, duplicar, cambiar estado, conversión de cotización y pagos sueltos; solo los cubren las pruebas. ~~**Desplegada (2026-12-16) como `v7.2-servicios-selectores`; día 0 hecho en lecturas; falta la primera escritura real.** **Hasta que esa escritura ocurra y el registro quede sin un `nivel=ERROR` nuevo, la 07-02 NO pasa a `Terminada`** (criterio del paso 6 del día 0; la primera escritura la hace el dueño del negocio, [dicho, 2026-12-16]). Los bloques A a E están desplegados; **el bloque F sigue sin hacerse** y es otro despliegue (`v7.3-cantidades-decimal`).~~ Detalle del día 0, con lo dicho y lo medido: [bitácora de despliegue](../../99_bitacora/epica-07-arquitectura-codigo/bitacora-07-02-despliegue.md) y [`despliegue.md`, 3.21](../../../docs/operacion/despliegue.md). ~~**En revisión (bloques A a E hechos en local el 2026-12-15; sin commit ni despliegue)**~~ (historia: [bitácora de ejecución](../../99_bitacora/epica-07-arquitectura-codigo/bitacora-07-02-ejecucion.md): 1.039 pruebas `OK`, 2 omitidas; rutas, consultas, eventos, contexto, HTML de «Respaldar BD» y tabla de cantidades idénticos a la línea base; flujos de escritura y pantallas de lectura revisados con Playwright en el 8001; `importtime` local A/B de `pedidos.views`: 23,4 → 29,9 ms, +6,5 ms). **Queda el bloque F (pasos 22 a 25, AUD-02-015), que es otro despliegue (`v7.3-cantidades-decimal`).** Sección de despliegue: [`despliegue.md`, 3.21](../../../docs/operacion/despliegue.md). Antes: ~~**En ejecución (pasada 3, bloque D: lecturas, pasos 14 a 17)**~~, el bloque C (994 pruebas `OK`) y los bloques A y B (911). ~~Pendiente (redactada el 2026-12-15; D1 a D10 abiertas).~~ ~~**Pendiente, decisiones resueltas el 2026-12-15 (D1 A, D2 A, D3 A, D4 A, D5 B, D6 B, D7 A, D8 A, D9 A, D10 A), lista para ejecutar; espera la aprobación de inicio del desarrollador.**~~ Hasta la redacción: solo documentos, sin ejecutar. La pasada 1 tocó solo `pedidos/` (código y pruebas): sin migraciones, plantillas, `index.js` ni `requirements.txt`.
- **Épica:** 07 · Arquitectura del código ([definición](definicion-epica-07.md))
- **Fase del plan:** 6, subfase 6.5 (antes 06-05; RDA-014, RDA-015)
- **Hallazgos que cierra:** **AUD-02-015** (cantidades con `float`), en el bloque F, con su propio despliegue (D5 B y D6 B). **Resuelto en la `v7.3-cantidades-decimal` (2026-12-16)** con `a_decimal`; nota de estado en `auditoria-tecnica.md`. **No cierra AUD-02-014:** sale de la 07-02 y queda en la Épica 14 (D4 A). AUD-02-025 ya salió de esta iteración en la 05-02 (2026-12-01).
- **Clase de migración:** ninguna. No se crea, edita ni aplica una migración.
- **Requiere respaldo previo al despliegue:** no (no cambia el esquema ni los datos existentes). El respaldo de los días 1 y 15 sigue su curso normal.
- **Etiquetas propuestas** (convención de `despliegue.md`, sección 1: el correlativo sigue el orden de los despliegues, no el de las iteraciones): `v7.2-servicios-selectores` (bloques A a E) y `v7.3-cantidades-decimal` (bloque F) (D6 B). Retroceso: `v7.1-vistas-modulos` y `v7.2-servicios-selectores`. La 07-03 pasa a `v7.4-…`.
- **Depende de:** 07-01 `Terminada` (desplegada como `v7.1-vistas-modulos`). No depende de la Épica 08.
- **La esperan:** 10-03 (el «módulo de servicios de cotizaciones»), 11-03 («selectores de saldo»), 15-05 (selector del trabajo semanal, «si la 07-02 ya lo creó») y la Épica 12 (cálculos en selectores).
- **Redactada:** 2026-12-15 ([bitácora de redacción](../../99_bitacora/epica-07-arquitectura-codigo/bitacora-07-02-redaccion.md)). **Base de las mediciones:** `main`, commit `9d2c2ef`, árbol limpio.

## Objetivo

Sacar la lógica de negocio de las vistas de pedidos, cotizaciones y pagos y de las lecturas con lógica (panel, estadísticas, lista de pedidos, trabajo semanal, lista de respaldos), **sin cambiar el comportamiento**: las mismas rutas, las mismas respuestas, las mismas escrituras en el mismo orden, las **mismas fronteras transaccionales**, los mismos eventos y el mismo número de consultas. Las vistas quedan como controladores (reciben, validan con un formulario, llaman y eligen la respuesta); lo que escribe vive en `pedidos/services/` y lo que lee con lógica reutilizable, en `pedidos/selectors/` (RDA-015). Al terminar, cada caso de uso de escritura se prueba **sin cliente HTTP**.

## Cómo se lee este documento

- **[verificado]:** lo medí o leí en el repositorio el 2026-12-15, en `main`, commit `9d2c2ef`, con el comando que se cita.
- **[documento]:** consta en otro documento del repositorio, que se cita.
- **[dicho]:** lo afirmó el desarrollador en el encargo de esta redacción y lo reconfirmé o lo corrijo abajo.
- **[inferido]:** deducción mía, razonada pero **no comprobada** (no ejecuté nada).
- Los bloques «no es código del proyecto» son ejemplos para entender una idea.
- Las firmas y los nombres de funciones nuevas son **propuestas [inferido]**: se fijan al ejecutar y quedan en la bitácora. Lo que no se negocia es lo que dice «idéntico».

### Para quien llega: servicio y selector

Una **vista** de Django recibe la petición, valida con un formulario, llama a algo y elige la respuesta. Hoy ese «algo» está escrito dentro de la vista: abrir la transacción, borrar y recrear ítems, calcular el estado de pago, registrar el evento. Un **servicio** es una función que hace ese trabajo de **escritura** y no conoce la petición: recibe datos ya listos (el formulario validado, el usuario) y devuelve un resultado. Un **selector** es lo mismo para la **lectura**: una función que arma una consulta o un conjunto de cifras y no escribe nada. La vista sigue decidiendo qué se muestra y adónde se redirige.

```python
# Ejemplo: no es código del proyecto.
# views/pagos.py — la vista queda delgada
@login_required
def ingresar_pago(request):
    form = PagoForm(request.POST)
    if form.is_valid():
        pago = servicios.registrar_pago(form, request.user)   # no recibe `request`
        messages.success(request, f'Pago de ${pago.monto} registrado.')
        return redirect('lista_pagos')

# services/pagos.py — el servicio abre la transacción y escribe
def registrar_pago(form, usuario):
    with transaction.atomic():
        pago = form.save(commit=False)
        ...
```

## Qué pasa hoy (evidencia)

### E1. Qué vistas tienen lógica y cuánto miden [verificado]

Medido con un script de solo lectura sobre el árbol `ast` de `pedidos/views/*.py` (guardado en la carpeta temporal del agente, fuera del repositorio): del primer decorador a la última línea de cada función de primer nivel.

| Vista | Módulo | Líneas | Lo dicho [dicho] | `atomic` | Evento |
| :---- | :----- | -----: | ---------------: | :------: | :----- |
| `crear_pedido` | `pedidos.py` | 111 | 113 | 1 | `pedido_creado` |
| `editar_pedido` | `pedidos.py` | 76 | 78 | 1 | `pedido_modificado` |
| `eliminar_pedido` | `pedidos.py` | 34 | — | 1 | `pedido_eliminado` |
| `duplicar_pedido` | `pedidos.py` | 39 | 37 | 1 | `pedido_duplicado` |
| `cambiar_estado_pedido` | `pedidos.py` | 17 | — | 0 | `pedido_estado_cambiado` (solo si cambia) |
| `crear_cotizacion` | `cotizaciones.py` | 63 | 65 | 1 | ninguno |
| `editar_cotizacion` | `cotizaciones.py` | 62 | 64 | 1 | ninguno |
| `convertir_a_pedido` | `cotizaciones.py` | 82 | 84 | 1 | `cotizacion_convertida` |
| `ingresar_pago` | `pagos.py` | 52 | 54 | 1 | `pago_registrado` |
| `editar_pago` | `pagos.py` | 37 | — | 1 | `pago_modificado` |
| `eliminar_pago` | `pagos.py` | 24 | — | 1 | `pago_eliminado` |
| `dashboard` (lectura) | `panel.py` | 104 | 103 | 0 | — |
| `estadisticas_pedidos` (lectura) | `estadisticas.py` | 123 | 125 | 0 | — |
| `estadisticas_pagos` (lectura) | `estadisticas.py` | 95 | 94 | 0 | — |
| `lista_pedidos` (lectura) | `pedidos.py` | 71 | 74 | 0 | — |
| `trabajo_semanal` (lectura) | `trabajo_semanal.py` | 60 | — | 0 | — |
| `filas_de_respaldos` (lectura) | `respaldos.py` | 45 (más 32 de dos auxiliares) | — | 0 | — |

Las cifras de los dos lados no coinciden por 1 a 3 líneas: es el método de conteo, no un cambio del código. **Lo demás sí coincide:** hay **10 bloques `transaction.atomic()` en las vistas** (4 en `pedidos.py`, 3 en `cotizaciones.py`, 3 en `pagos.py`); `grep -c 'transaction.atomic' pedidos/views/*.py` da 11 porque `comun.py:38` lo nombra en un docstring. `actualizar_estado_pago_pedido` vive en `views/comun.py:35-47` y `con_saldos` en `pedidos/consultas.py:10-32` (32 líneas el archivo).

### E2. Fronteras transaccionales vigentes [verificado, lectura de `main` en `9d2c2ef`]

Es la tabla que la 07-02 **traslada sin cambiar** (la de la 03-03 describía el código anterior y ya no vale). Los números de línea son de `pedidos/views/`.

| Vista | `atomic` | Dentro del bloque, en este orden | Evento | Captura | Fuera del bloque |
| :---- | :------- | :------------------------------- | :----- | :------ | :--------------- |
| `crear_pedido` | `pedidos.py:77` | `pedido.save()` (estado de pago `PENDIENTE`, autor) → **lectura del JSON y creación de los ítems** (`json.loads`, `Producto.get`, `ItemPedido.create`) → si hay abono: `Pago.create` y `actualizar_estado_pago_pedido` | `:132` (`on_commit`), al final | `except ERRORES_DE_ITEM` en `:137`, **fuera** | `envio_unico.consumir`, `redirect`; en la captura: `logger.exception`, mensaje y formulario nuevo |
| `editar_pedido` | `pedidos.py:191` | `form.save()` → si llegan ítems: `items.all().delete()` y recreación → `actualizar_estado_pago_pedido` (siempre) | `:209`, al final | `:213`, **fuera** | `redirect`; el aviso por abono (`_abono_devuelto`) se resuelve **antes** del bloque |
| `eliminar_pedido` | `pedidos.py:261` | `get_object_or_404` con recuento de pagos → comparación de `pagos_vistos` y de la confirmación → `pedido.delete()` (borra pagos e ítems en cascada) | `:276`, dentro de la rama que borra | ninguna | `redirect`; las ramas `cambio` y `confirmacion` **no escriben** |
| `duplicar_pedido` | `pedidos.py:402` | `Pedido.create` → `ItemPedido.bulk_create` | `:418`, al final | ninguna | `redirect`; el GET no escribe |
| `cambiar_estado_pedido` | **ninguno** | `pedido.save()` | `:305`, **fuera** de toda transacción (se escribe al instante) | ninguna | `redirect` |
| `crear_cotizacion` | `cotizaciones.py:89` | `form.save()` (`Cotizacion.save` abre su propia transacción interna para el folio: `models.py:251`) → ítems | **ninguno** | `:111`, **fuera** | `envio_unico.consumir`, `redirect` |
| `editar_cotizacion` | `cotizaciones.py:145` | `form.save()` → si llegan ítems: borrado y recreación | **ninguno** | `:161`, **fuera** | `redirect`; el rechazo de una `ACEPTADA` (`:136`) va **antes** del bloque y sin bloqueo |
| `convertir_a_pedido` | `cotizaciones.py:224` | `select_for_update` de la cotización (`:225`) → si ya es `ACEPTADA`, sale sin escribir → **`ConversionCotizacionForm` con el `valor_total` leído tras el bloqueo** → `Pedido.create` (`valor_venta = valor_total`) → copia de ítems → si hay abono: `Pago.create` y `actualizar_estado_pago_pedido` → `cotizacion.estado = 'ACEPTADA'` | `:274`, al final | ninguna | `messages.success` y `redirect` (hoy dentro del `with`, sin efecto en la base); formulario inválido: sale sin escribir |
| `ingresar_pago` | `pagos.py:68` | `pago.save()` → `actualizar_estado_pago_pedido` | `:75`, al final | ninguna | `messages`, `envio_unico.consumir`, `redirect` |
| `editar_pago` | `pagos.py:107` | `form.save()` → `actualizar_estado_pago_pedido` del pedido nuevo → y del anterior si el pago cambió de pedido | `:115`, al final | ninguna | `messages`, `redirect`; el pedido anterior se lee **antes** de armar el formulario |
| `eliminar_pago` | `pagos.py:142` | `pago.delete()` → `actualizar_estado_pago_pedido` | `:147`, al final | ninguna | `messages`, `redirect` |

Sin transacción y sin cambio en esta iteración (D8): `eliminar_cotizacion`, `eliminar_cliente`, `eliminar_producto`, las creaciones y ediciones simples de clientes y productos, y las dos APIs rápidas.

**Reglas que se conservan** (`AGENTS.md`, 8.3): toda escritura de varias filas en un solo `atomic`; la captura de `ERRORES_DE_ITEM` **fuera** del bloque; el evento con `on_commit` (`pedidos/eventos.py:44`), de modo que un bloque revertido no deja evento.

### E3. Lo que comparten varias vistas [verificado]

| Nombre | Lo usan |
| :----- | :------ |
| `actualizar_estado_pago_pedido` | `crear_pedido`, `editar_pedido`, `convertir_a_pedido`, `ingresar_pago`, `editar_pago` (2 veces), `eliminar_pago`: 7 llamadas en 6 vistas de 3 dominios |
| `ERRORES_DE_ITEM` | `crear_pedido`, `editar_pedido`, `crear_cotizacion`, `editar_cotizacion` (la captura) |
| El bucle de ítems (`json.loads` → `Producto.get` → `create` con `float(cantidad)` e `int(precio)`) | copiado 4 veces: `pedidos.py:93-103` y `:194-205`, `cotizaciones.py:93-105` y `:148-159` |
| `con_saldos` | `detalle_pedido`, `editar_pedido`, `ingresar_pago`, `editar_pago`, `detalle_pago`, `estadisticas_pagos` (`git grep con_saldos`) |

### E4. Cantidades con `float` [verificado: `grep -n 'float(' pedidos/views/*.py`]

| Sitio | Qué hace | Tipo |
| :---- | :------- | :--- |
| `pedidos.py:101` y `:203` | `cantidad=float(item['cantidad'])` al crear un `ItemPedido` | **escritura** |
| `cotizaciones.py:103` y `:157` | ídem, `ItemCotizacion` | **escritura** |
| `pedidos.py:229` y `cotizaciones.py:177` | `'cantidad': float(item.cantidad)` al armar el JSON que lee el JavaScript | **lectura** |
| `estadisticas.py:105` | `float(dato['total'])` en la geometría del gráfico (un conteo, no una cantidad) | no es cantidad; no entra |

Hechos que importan para el bloque F:

- **El navegador manda un número, no un texto.** `index.js:540` usa `parseFloat` y `:566` mete ese número en `items_json`; `json.loads` lo devuelve como `float`. Las pruebas, en cambio, mandan texto (`"2.5"`, `ayudas.items_json`). Una prueba que solo manda texto no ejercita la ruta real [verificado en `index.js` y `pedidos/tests/ayudas.py:28`].
- `ItemPedido.cantidad` e `ItemCotizacion.cantidad` son `DecimalField(10, 2)` (`models.py:276`). El redondeo a dos decimales ocurre en Django antes de llegar a MySQL (06-05) [documento]. **Cómo redondea exactamente (mitad al par o mitad hacia arriba) no lo comprobé:** la 06-05 observó «1,125 → 1,13» en pantalla, y por lectura del código de Django yo esperaría que `Decimal` con el contexto por defecto redondee la mitad al par; la diferencia puede venir de dónde se leyó el 1,13. **No lo ejecuté** [inferido]. ~~Por eso el bloque F **mide primero**~~ **Corrección (2026-12-15, pasada 2, medido):** la mitad se redondea **hacia arriba** (1,125 → 1,13; 0,005 → 0,01; 1,005 → 1,01), no al par; el 1,13 de la 06-05 es lo que se guarda. La tabla completa está en la [bitácora de ejecución](../../99_bitacora/epica-07-arquitectura-codigo/bitacora-07-02-ejecucion.md) y en `test_cantidades_items.py`. El bloque F **mide primero** y fija cada resultado en una prueba antes de cambiar nada.
- **Trampa de excepciones [inferido, por lectura de `decimal`]:** `float('abc')` lanza `ValueError`, que está en `ERRORES_DE_ITEM` y devuelve el formulario con el aviso. `Decimal('abc')` lanza `decimal.InvalidOperation`, que **no** es un `ValueError` y **no** está en `ERRORES_DE_ITEM`: la misma entrada pasaría de «formulario con aviso» a «página 500». El cambio a `Decimal` debe convertir esa excepción en `ValueError` (o agregarla a la tupla), con su prueba.
- `Producto.save()` calcula el IVA con `float` (`int(round(valor_neto * 0.19))`): GEN-02, solo anotado por decisión del desarrollador (D1 del 2026-10-26). **No entra aquí.**

### E5. Las pruebas que esta iteración mueve [verificado]

**Parches con `mock`** (los 37 de la 07-01; tabla completa abajo): 34 siguen valiendo tal cual y **3 líneas cambian de destino**, porque el nombre parchado (`registrar_evento`) se usa ahora dentro de un servicio y no en la vista: `test_envio_unico.py:245`, `test_eventos.py:66` y la ayuda `falla_al_final` de `test_fronteras_transaccionales.py:54` (con 5 sitios de uso). Las vistas dejan de importar `registrar_evento`, así que un parche viejo falla con `AttributeError`: la misma red de seguridad que D1 de la 07-01.

**Pruebas que leen el código como texto** (`inspect.getsource`), 8 sitios (6 en `test_fronteras_transaccionales.py`, el último de ellos un bucle sobre tres vistas):

| Prueba | Afirma | Qué pasa tras mover |
| :----- | :----- | :------------------ |
| `test_fronteras_transaccionales.py:156` (`editar_pedido`), `:195` (`crear_cotizacion`), `:239` (`editar_cotizacion`), `:502` (`convertir_a_pedido`) | `assertNotIn('except Exception')` **y** `assertIn('transaction.atomic()')` | El `assertIn` **falla** (la vista ya no abre la transacción): ruidoso, se ve. Hay que apuntar al servicio |
| `:289` (bucle sobre `ingresar_pago`, `editar_pago`, `eliminar_pago`) | ídem | ídem |
| `:476` (`convertir_a_pedido`) | `assertNotIn('except ValueError')` | **Pasa en vacío** sobre una vista delgada: pérdida de vigilancia **silenciosa** |
| `test_pedidos.py:236` (`crear_pedido`) | `assertNotIn('except Exception')` | **Pasa en vacío**: silenciosa |
| `test_duplicar_items.py:189` (`duplicar_pedido`) | `count('transaction.atomic()') == 1` | Pasa a 0 y **falla**: ruidoso |

Las dos silenciosas son las peligrosas: se reapuntan al servicio y la guardia nueva exige que ninguna vista abra transacciones, así que no basta con que «sigan en verde».

**Otras:**

- `test_arranque.py:23` quita `pedidos.views*` de `sys.modules` y comprueba que WeasyPrint no se cargó. Con servicios importados por las vistas, esa prueba debe quitar también `pedidos.services*` y `pedidos.selectors*`, o un servicio que importara algo pesado pasaría inadvertido.
- `test_errores.py:33` lee todos los `.py` de `pedidos/views/` buscando `transaccion_segura`; se amplía a `services/` y `selectors/`.
- `test_modulos_vistas.py` (8 guardias de la 07-01) sigue vigente tal cual; sus reglas de dependencias (`comun` sin hermanos, ningún dominio importa a otro) valen para `views/`. Los servicios y selectores tienen **reglas propias** (D7 y paso 3).
- **Pruebas que cuentan consultas** y deben seguir en verde sin cambio: `test_consultas_por_fila.py`, `test_eliminar_pedido.py` (`GET` ≤ 4 + 1, `POST` ≤ 6 + 1), `test_duplicar_items.py:171` (≤ 5), `test_abono_edicion.py:179`.
- **Pruebas que fijan lo que NO se cambia** (D4): `test_cotizaciones.py:143` (`valor_venta` es el `valor_total` de la cotización, sin IVA), `test_fronteras_transaccionales.py:469` (ídem, tras la conversión) y `test_dinero.py:175` (el servidor acepta un `valor_venta` distinto de la suma de los ítems; RDA-030).
- Pruebas con factorías disponibles: `crear_cliente`, `crear_producto`, `crear_pedido(items=…)`, `crear_pago`, `crear_cotizacion(items=…)`, `crear_item_*` (`pedidos/tests/factorias.py`). Sirven para las pruebas directas sin cliente HTTP.

### E6. Las lecturas [verificado]

- `dashboard` mezcla una escritura (`mantencion_si_corresponde(request)`, la **única excepción** de la regla 5, RDA-009 y RDA-026) con seis conteos en un `aggregate`, el ranking de clientes y los porcentajes de la dona. La mantención **se queda en la vista**: recibe `request` y es la excepción documentada.
- `estadisticas_pedidos` mezcla KPIs, el conteo de 12 meses (una consulta con `Count(filter=…)`, sin `TruncMonth`) y la **geometría del gráfico SVG** (presentación pura, sin base).
- `estadisticas_pagos` ya usa `con_saldos`; el resto son agregados y la lista de deudores.
- `lista_pedidos` arma conteos, ordenamiento permitido, filtros y paginación. `Paginator` lo parchan 3 pruebas en `views.pagos` y ninguna en `views.pedidos`.
- `trabajo_semanal` clasifica en tres consultas y deriva el nivel de presión y el día peak.
- `filas_de_respaldos` y sus auxiliares viven en `views/respaldos.py:58-138`; **ninguna prueba los importa**: solo se ejercitan por HTTP. Un único comentario de plantilla los nombra (`respaldar_bd.html:6`).
- `pedidos/consultas.py` (32 líneas) dice en su docstring que «la Épica 07 (07-02) moverá estas funciones a `selectors` por dominio»; la D4 de la 05-02 dice «la 07-02 la mueve a `selectors` tal cual». Fuera de `_planificacion/`, solo la nombran `estadisticas.py:149` (comentario) y una línea histórica de `despliegue.md:1095`; **ningún código ni prueba importa `pedidos.consultas` salvo las tres vistas** [verificado con `git grep`].

### E7. Lo que esta iteración no toca, pero deja un lugar [verificado en documentos]

| Tema | Dónde está | Qué hace la 07-02 |
| :--- | :--------- | :---------------- |
| Cotizador por medidas (RDA-031; COT-08 a COT-12; A-10 a A-12; 10-03) | Épica 10 | Deja `services/cotizaciones.py` como el lugar natural de su «servicio de cálculo». **No crea** servicio de medidas, superficie, descuento ni columnas, y **no toca** esas filas. Que `cantidad` quede en un solo punto de conversión (bloque F) no amplía el alcance |
| Política de neto, IVA y bruto (RDA-029; puntos 8 y 9 abiertos) | Épica 14 | No se toca el `valor_venta` de la conversión (D4) |
| Permisos del operador y validación de precios (RDA-030; ITM-02) | Épica 09 | El servicio recibe `usuario` para el evento; no decide permisos |
| Fecha de entrega obligatoria, método de pago obligatorio, sobrepago (PED-02, PAG-07, PAG-05) | Épica 14 | Se copian los valores por defecto de hoy (`'EFECTIVO'`, `'TRANSFERENCIA'`) tal cual |

## Alcance

1. Crear `pedidos/services/` y `pedidos/selectors/` (D1) y mover a ellos, **sin cambiar lo que hace cada línea**, lo que fija D8:
   - **Servicios que escriben:** crear, editar, eliminar y duplicar pedido; cambiar su estado; crear y editar cotización; convertir cotización; registrar, modificar y eliminar pago; `actualizar_estado_pago_pedido`; el bucle de ítems (consolidado en una función, paso 9).
   - **Selectores que leen:** `con_saldos` (D2); la consulta de `lista_pedidos`; los datos del panel, de las dos estadísticas y del trabajo semanal; la lista de respaldos (D3).
2. Que las vistas movidas **no importen** `transaction` ni `registrar_evento` y no llamen a métodos de escritura del ORM.
3. Pruebas directas de cada servicio **antes** de moverlo; pruebas de equivalencia de cada selector.
4. Reapuntar los parches (3 líneas) y las 8 lecturas de código como texto de E5; ajustar `test_arranque.py` y `test_errores.py`.
5. Guardias de capa nuevas (`test_capas.py`).
6. Documentos vivos: sección nueva en `docs/operacion/despliegue.md` (3.21), la cifra de `importtime` en `docs/operacion/arranque-en-frio.md`, el comentario de `respaldar_bd.html:6` (y el de `estadisticas.py:149`, que deja de ser cierto con D2).
7. **Bloque F (D5):** convertir la cantidad con `Decimal` en el único punto que escribe, con redondeo idéntico y su propio despliegue.
8. Las citas `views.py:NNN` de `_planificacion/` **no se reescriben** (nota de la definición de la Épica 07, 2026-12-07). Las de `logica-de-negocio.md` (documento de consulta viva) se proponen para reapuntar al cerrar la Épica 07; no es parte de esta iteración (aviso 11).

## Fuera de alcance

- **AUD-02-014** (qué valor pasa al pedido al convertir): D4.
- Cualquier cambio de comportamiento, aunque parezca defecto: se anota en el registro como propuesta. En particular: que `crear_cotizacion` y `editar_cotizacion` no registren evento (inventario cerrado, RDA-008 y RDA-030), que `editar_cotizacion` rechace una `ACEPTADA` fuera del bloque y sin bloqueo (COT-04, Épica 14) y que `cambiar_estado_pedido` no abra transacción.
- `restaurar_bd`, `generar_respaldo_bd`, `descargar_respaldo_bd`, `respaldar_bd`, `estadisticas_bd` (D8): son infraestructura con 29 parches sobre `mysqldump` y restauración.
- CRUD simple de clientes y productos, las dos APIs rápidas, `eliminar_cotizacion`, los `detalle_*` y la lista de pagos, de cotizaciones, de clientes y de productos (consultas de una a tres líneas, sin reutilización).
- `PedidosApp/urls.py`, `pedidos/urls.py`, modelos, formularios, plantillas (salvo el comentario de `respaldar_bd.html`), migraciones, `index.js` y `requirements.txt`.
- Cambiar los dos `float(item.cantidad)` que **leen** para el JavaScript (D5).
- Modelos por dominio: 07-03.

## Quién hace qué

| Parte | Agente | Desarrollador |
| :---- | :----: | :-----------: |
| Pasos 0 a 25 en local | Sí | Aprueba el inicio y revisa el diff |
| Revisión de pantallas con Playwright MCP (puerto 8001, base `manzagrafica_e2e`) | Sí, si el MCP está conectado; incluye los flujos de escritura (crear, editar, convertir, pagar, duplicar, eliminar) | Si no, revisión manual contra la réplica |
| Datos reales (réplica, puerto 8000) y producción | No | Sí |
| Commit, etiquetas, despliegue y día 0 en PythonAnywhere | No | Sí; el agente entrega los comandos |
| Eliminar `consultas.py` y mover `filas_de_respaldos` (`AGENTS.md`, sección 6: mover o eliminar archivos requiere consulta previa) | Propone | La aprobación de D2 y D3 es esa consulta |

## Decisiones (D1 a D10, resueltas por el desarrollador el 2026-12-15)

**Resultado:** D1 A, D2 A, D3 A, D4 A, D5 B, D6 B, D7 A (completa, con la regla 4), D8 A, D9 A, D10 A: todas las recomendadas. D2 A es además la consulta previa de `AGENTS.md`, sección 6, para mover y eliminar archivos. **Aclaración:** al responder, D6 salió primero como «uno solo» (A), que contradecía D5 B (despliegue propio del bloque F); el desarrollador lo aclaró y quedó **B**. Las alternativas se conservan como registro. **(2026-12-16, tarde) D1 a D10 cerradas:** todas se aplicaron como se resolvieron. D1 a D3, D7 y D8: `services/`, `selectors/`, `consultas.py` eliminado y la lista de respaldos en `selectors/respaldos.py` (`v7.2`); D4: AUD-02-014 no se tocó y queda en la Épica 14; D5 y D6: el bloque F con su propio despliegue, `v7.3-cantidades-decimal`; D9: el día 0 de la `v7.2` no escribió y la primera escritura fue la real; D10: criterio relativo, `importtime` +20,0 ms en el servidor, avisado y sin bloquear. Sus filas del registro pasaron a «Cerradas».

Cada una traía sus opciones y una recomendada. Ninguna contradice una RDA aceptada: D1 a D3, D7 y D8 aplican la RDA-015; D6, D9 y D10 son de despliegue; D4 y D5 son los dos avisos de contradicción de más abajo y las resuelve el desarrollador.

### D1. Estructura de paquetes

**Resuelta (2026-12-15): opción A.**

- **A (recomendada):** `pedidos/services/` y `pedidos/selectors/` como **paquetes con un módulo por dominio**, con `__init__.py` **sin reexportaciones**. Servicios: `pedidos.py`, `cotizaciones.py`, `pagos.py`, `items.py`. Selectores: `pedidos.py`, `panel.py`, `estadisticas.py`, `trabajo_semanal.py`, `respaldos.py` (D3). Las vistas importan el **módulo** (`from ..services import pagos as servicios_pagos`) y llaman `servicios_pagos.registrar_pago(...)`.
- **B:** dos archivos, `services.py` y `selectors.py`. Descartada: solo los servicios de escritura sumarían unas 350 a 450 líneas [inferido] y chocarían con el tope de 450 líneas por módulo (D3 de la 07-01).
- **C:** servicios dentro de `pedidos/views/`. Descartada: invierte la dependencia (la capa de negocio importaría de la de presentación) y rompe «los servicios no conocen la petición».

**Por qué A:** repite la forma probada de la 07-01 (un módulo por dominio, `__init__` sin reexportar para que un parche viejo falle en voz alta) y anticipa la división de modelos de la 07-03. Un `__init__` vacío evita que un parche sobre `pedidos.services.registrar_evento` parche una copia que nadie usa. Importar el módulo y no el nombre mantiene a la vista y al parche mirando el mismo lugar.

### D2. Destino de `pedidos/consultas.py` (aviso 4)

**Resuelta (2026-12-15): opción A.** Es la consulta previa de `AGENTS.md`, sección 6, para mover `con_saldos` y eliminar `consultas.py`.

- **A (recomendada):** `con_saldos` pasa **tal cual** a `pedidos/selectors/pedidos.py`, con su docstring (la trampa de las dos sumas) y los nombres `pagado_db` y `saldo_db`; `consultas.py` se **elimina** en el mismo paso y se reapuntan las tres vistas. Es lo que ya dicen la D4 de la 05-02 y el docstring del propio archivo. Ningún código ni prueba fuera de esas vistas lo importa (E6).
- **B:** dejar `consultas.py` y que los selectores nuevos lo importen. Deja dos lugares para lo mismo y el docstring seguiría prometiendo una mudanza que no ocurre.
- **C:** mover y dejar `consultas.py` como reexportación temporal. Sin usuarios externos, no aporta.

### D3. Destino de la lista de respaldos (aviso 4; propuesta del registro, 2026-12-06)

**Resuelta (2026-12-15): opción A**, `pedidos/selectors/respaldos.py`.

La propuesta del registro dice «un módulo de datos (`base_datos.py` u otro)».

- **A (recomendada):** `pedidos/selectors/respaldos.py` con `filas_de_respaldos`, `_origenes_de_respaldos`, `_texto_de_rotacion` y sus constantes `ORIGEN_*`, `TEXTO_*` y `DIAS_DE_EVENTOS_DE_RESPALDO`. `views/respaldos.py` conserva `listar_respaldos`, `registrar_evento` y `open`, que **usan** `descargar_respaldo_bd`, `generar_respaldo_bd` y `restaurar_bd`: los 29 parches de `views.respaldos` no cambian. Contra: `ultimo_respaldo` sigue en `base_datos.py`, así que la lectura de respaldos queda en dos lugares hasta que se decida mover también ese módulo.
- **B:** `pedidos/base_datos.py`, que ya es un módulo de solo lectura de este dominio (su docstring lo dice). Contra: pasaría de 358 a unas 440 líneas [inferido] y mezclaría la pantalla de estadísticas con la de respaldos.
- **C:** dejarlo en `views/respaldos.py` (340 líneas, ya bajo el tope). Es lo de menor riesgo y menos aporta.

### D4. AUD-02-014 (aviso 1)

**Resuelta (2026-12-15): opción A.** AUD-02-014 sale de la 07-02 y queda en la Épica 14 (RDA-029, puntos 8 y 9 abiertos).

- **A (recomendada):** **sacarla de la 07-02.** Se queda en la Épica 14 (iteración «Cotizaciones y conversión», aún sin redactar), con la RDA-029 y sus puntos 8 y 9 abiertos. La 07-02 **fija el comportamiento actual** con las pruebas que ya existen (E5) y copia al servicio `valor_venta = cotizacion.valor_total`, con un comentario que remite a la RDA-029.
- **B:** corregirla aquí. Contradice la RDA-029 (la implementación va en la Épica 14), no se puede hacer sin resolver los puntos 8 y 9, y rompe «refactor puro, un despliegue, un propósito».
- **C:** dejarla en la 07-02 solo como prueba de caracterización nueva. Redundante: las tres de E5 ya la fijan.

### D5. AUD-02-015 (aviso 2)

**Resuelta (2026-12-15): opción B.** Bloque F, último paso, redondeo idéntico, solo escrituras.

- **A:** dentro del mismo despliegue que el refactor. Mezcla un cambio de tipo con una mudanza de código: si algo falla, la causa no es inequívoca.
- **B (recomendada):** **como último paso (bloque F) y con su propio despliegue**, con **redondeo idéntico**: cada valor que hoy se guarda, se guarda igual. Distingue **escrituras** (los 4 sitios, que el bloque C reduce a 1) de **lecturas** (los 2 `float(item.cantidad)` del JSON para el JavaScript): **las lecturas se quedan**, porque `json.dumps` no serializa `Decimal` y cambiarlas alteraría el JSON que consume `index.js` (`2.0` frente a `"2.00"`), un cambio de contrato fuera de alcance. La guardia de `float(` lleva una lista explícita de esos dos sitios.
- **C:** sacarla de la 07-02 (a la 07-04 o a la Épica 14). Contra: la definición de la épica y el registro la asignan aquí, y tras el bloque C el cambio es de una línea.

Sin importar la opción: **no se agrega validación de decimales en el servidor** (ITM-05, «no cambiar sin consultar») ni se avisa al usuario del redondeo (no hay regla del dueño). Un `Decimal` con más de dos decimales se sigue redondeando a dos al guardar, como hoy.

### D6. Despliegue único o por bloques

**Resuelta (2026-12-15): opción B**, dos despliegues: `v7.2-servicios-selectores` (bloques A a E) y `v7.3-cantidades-decimal` (bloque F); la 07-03 pasa a `v7.4`. La primera respuesta fue A («uno solo»), que contradecía D5 B; el desarrollador la aclaró el mismo día.

- **A:** un solo despliegue con todo, incluido el bloque F.
- **B (recomendada):** **dos**: `v7.2-servicios-selectores` (bloques A a E: refactor puro) y `v7.3-cantidades-decimal` (bloque F). Es la única frontera real de riesgo: el refactor no cambia datos ni tipos; el bloque F sí cambia cómo se guarda una cantidad.
- **C:** uno por bloque (conversión, pedidos y pagos, lecturas, cantidades): cuatro días 0. Más aislamiento, pero cada despliegue es un día 0 en un plan gratuito que hiberna, con «Run until» en **2027-01-15** y sin tarea programada. Se justifica solo si el desarrollador quiere desplegar la conversión sola.

### D7. Forma de los servicios, de los selectores y sus dependencias

**Resuelta (2026-12-15): opción A completa**, las ocho reglas, incluida la 4 (`convertir_cotizacion` arma el formulario dentro del bloqueo).

Propuesta de reglas (todas con guardia, paso 3):

1. **Entradas:** nunca `request`. Reciben el formulario ya validado (un `ModelForm` o un `Form`), el `usuario` y los datos sueltos que necesitan (`items_json` **tal cual** y no parseado: así la lectura del JSON queda **dentro** de la frontera, como hoy; `metodo_pago`; confirmaciones). Los valores por defecto (`'EFECTIVO'`, `'TRANSFERENCIA'`) los sigue poniendo la vista.
2. **Salidas:** el objeto creado, o un resultado compuesto como `dataclass` solo donde hay más de un desenlace posible: `ResultadoConversion` (`estado` ∈ `CONVERTIDA`, `YA_ACEPTADA`, `FORMULARIO_INVALIDO`; `cotizacion`, `pedido`, `form`) y `ResultadoEliminacionPedido` (`ELIMINADO`, `CAMBIO`, `CONFIRMACION`; `pedido`). Mensajes, redirecciones y `envio_unico` se quedan en la vista.
3. **Errores:** la excepción sale del servicio y la vista la captura **fuera**, como hoy (`except ERRORES_DE_ITEM` con `logger.exception(..., extra={'request': request})`). Para un `pk` inexistente que hoy responde 404 dentro del bloque (`eliminar_pedido`, `convertir_cotizacion`), el servicio usa `get_object_or_404`: es la única dependencia de `django.shortcuts` y mantiene idéntico el rollback.
4. **`convertir_cotizacion` recibe los datos del formulario crudos** y construye `ConversionCotizacionForm` **dentro del bloqueo**, con el `valor_total` leído después del `select_for_update` (como hoy). **Recomendada** frente a validar en la vista antes del bloqueo, que movería la lectura de `valor_total` fuera de la frontera (la «vista que abre el bloqueo» vulnera RDA-015). Contradice la letra de la definición («reciben datos ya validados»): aviso 6.
5. **Registro:** los servicios y selectores **no registran** (ningún `logging`). Las líneas de `server.log` siguen diciendo `registrador=pedidos.views` (D2 de la 07-01). Si algún día un servicio debe registrar, lleva `pedidos.services` y se actualizan las guías de lectura.
6. **Dependencias en un sentido** (tabla de abajo): `items` y `pagos` no importan hermanos; `pedidos` y `cotizaciones` importan de `items` y `pagos`, no entre sí; los servicios pueden importar `selectors.pedidos`; los selectores no importan servicios ni vistas; las vistas importan de ambos.
7. **Selectores solo leen:** ninguna llamada a `save`, `create`, `delete`, `update`, `bulk_*`, `get_or_create` ni `update_or_create`. Reciben las fechas como parámetro (`hoy`), que la vista obtiene con `timezone.localdate()` (`AGENTS.md`, 8.6).
8. **Un selector existe** cuando la consulta tiene lógica (anotación, agregados, clasificación) o se reutiliza. Una consulta de una a tres líneas se queda en la vista (RDA-015: «sin capas que no aporten»).

Alternativa a la regla 6: una `comun` compartida (la forma de las vistas). Descartada: `actualizar_estado_pago_pedido` es del dominio de pagos (PAG-03) y una `comun` de servicios sería un cajón de sastre.

| Módulo | Importa de (hermanos) |
| :----- | :-------------------- |
| `services/items.py` | ninguno |
| `services/pagos.py` | ninguno |
| `services/pedidos.py` | `items`, `pagos`, `selectors.pedidos` |
| `services/cotizaciones.py` | `items`, `pagos` |
| `selectors/pedidos.py`, `panel.py`, `trabajo_semanal.py`, `respaldos.py` | ninguno |
| `selectors/estadisticas.py` | `selectors.pedidos` |

### D8. Qué se mueve y qué se queda

**Resuelta (2026-12-15): opción A**, núcleo de escritura y lecturas con lógica.

- **A (recomendada):** se mueve lo del alcance (arriba). Se quedan en la vista: la mantención del panel; la geometría del gráfico SVG de `estadisticas_pedidos` (presentación pura); la serialización de ítems para el JavaScript (los 2 `float` de lectura); el rechazo de una cotización `ACEPTADA` en `editar_cotizacion` (COT-04, la moverá la Épica 14 con su comprobación en el servidor); el aviso por abono en `editar_pedido` (`_abono_devuelto`); `restaurar_bd` y compañía; el CRUD simple de clientes y productos; `Paginator`.
- **B:** además, `eliminar_cliente` y `eliminar_producto` (la captura de `ProtectedError`, `AGENTS.md`, regla 8.14) a servicios. Poco valor: no hay lógica más allá de capturar.
- **C:** además, `restaurar_bd`. Descartada: 113 líneas, dependen de ella 29 parches y de ella depende `mysqldump`; ganancia baja, riesgo alto.

Criterio de término de la definición («ninguna vista contiene lógica de negocio: crear, editar, convertir y pagar pasan por servicios») se cumple con A: lo que queda en la vista es protocolo HTTP, presentación o infraestructura (aviso 7).

### D9. Qué escribe el día 0 en producción

**Resuelta (2026-12-15): opción A.** El día 0 no escribe en producción.

Las escrituras de esta iteración no son lecturas: probarlas en producción deja datos reales.

- **A (recomendada):** el día 0 **no escribe**: pantallas de lectura, `server.log` y la primera operación real del negocio observada. Las escrituras se comprueban antes, en local, con la suite, las pruebas directas y Playwright en el 8001 (base inventada), y en la réplica por el desarrollador.
- **B:** crear en producción un pedido de prueba con abono y borrarlo. Un pedido consume un número visible (`Pedido #N`) y deja eventos; **no** se deben crear cotizaciones de prueba: el folio es único y correlativo (COT-07) y borrarlas dejaría un hueco.
- **C:** ninguna comprobación de escritura en producción. No recomendada: la primera escritura real sería la prueba.

### D10. Umbral de arranque (`importtime`)

**Resuelta (2026-12-15): opción A**, criterio relativo, antes y después en la misma consola.

La 07-01 dejó una lección (aviso 8 de esa iteración): el umbral de 50 ms salió de medidas locales y en el servidor la suma dio 56,1 ms. `AGENTS.md`, sección 11, pide avisar de todo aumento del arranque en frío.

- **A (recomendada):** criterio **relativo**, medido en la misma consola y el mismo día: la suma de `pedidos.views`, `pedidos.services` y `pedidos.selectors` (mediana de tres corridas) **antes y después** del checkout. Sin tope absoluto: el desarrollador juzga la diferencia con la medición delante; se registra y no bloquea.
- **B:** un tope absoluto nuevo, fijado con la medición local del paso 1 más un margen. Repite el error de la 07-01 si el margen sale de medidas locales.
- **C:** sin criterio de `importtime`. No recomendada.

Local: la línea base del paso 1 y la final (paso 20).

## Pasos

Cada paso termina con las pruebas dirigidas del dominio tocado (`python manage.py test pedidos.tests.test_<archivo>`) y, al cierre de cada **bloque**, con la suite completa. **Referencia de la suite:** 883 pruebas, 2 omitidas (bitácora de la 07-01, 2026-12-07; **se vuelve a medir en el paso 1**). Los pasos siguen las decisiones resueltas el 2026-12-15: D1 a D4 A, D5 B, D6 B, D7 a D10 A.

**Por qué este orden:** (1) se mide todo lo que no debe cambiar antes de tocar nada; (2) se empieza por la **conversión**, la operación más compleja (bloqueo, formulario validado bajo el bloqueo, pedido, ítems, pago, estado y cierre en una transacción): si el patrón sirve ahí, el resto es más simple; (3) en cada operación, la **prueba directa del servicio va antes de mover**: queda roja (el servicio no existe), se crea copiando el cuerpo, queda verde, y recién entonces la vista se adelgaza y la prueba por HTTP (que no se toca, salvo los parches) confirma que nada cambió; (4) las lecturas van después porque no escriben y su riesgo es menor; (5) la cantidad con `Decimal` va al final y sola.

### Bloque A · Línea base y esqueleto

0. **Deriva.** `git log --oneline 9d2c2ef..HEAD -- pedidos/ PedidosApp/` y `git status --short`. Si una iteración de la Épica 14 (u otra) cambió `views/pedidos.py`, `views/cotizaciones.py`, `views/pagos.py`, `forms.py` o `models.py`, **se vuelven a medir E1 a E5 y se avisa** antes de seguir: los números de línea de este documento valen para `9d2c2ef`.
1. **Línea base.** En la carpeta temporal del agente, **fuera del repositorio**, con la base de pruebas y **datos inventados** (nunca la réplica ni producción):
   - listado de rutas (patrón, nombre y `__name__`) con `get_resolver()`;
   - `python manage.py test pedidos` (cifra, `OK`, omitidas), `check` y `makemigrations --check --dry-run`;
   - `python -X importtime manage.py check`, tres corridas: `pedidos.views` y suma de lo que cuelga de `pedidos.`;
   - **consultas por operación:** `scripts/diagnostico/consultas_por_pagina.py` en modo fábrica para las lecturas, más un script temporal con `Client` y `CaptureQueriesContext` para las **diez escrituras** de E2 y `cambiar_estado_pedido` (número de consultas por petición);
   - **eventos por operación:** tipo, entidad y resumen que escribe cada escritura (con `captureOnCommitCallbacks`);
   - **contexto de las lecturas:** claves y valores no personales de `response.context` de `dashboard`, `lista_pedidos`, `estadisticas_pedidos`, `estadisticas_pagos` y `trabajo_semanal` con un conjunto fijo de datos de factorías, y el HTML de la lista de respaldos.
2. **Confirmar E2.** Un script de solo lectura sobre `ast` revisa, para cada función de la tabla, dónde está `atomic`, dónde el evento y dónde la captura. Si algo difiere de E2, **se detiene** (`AGENTS.md`, sección 11).
3. **Esqueleto y guardias genéricas.** Crear `pedidos/services/__init__.py` y `pedidos/selectors/__init__.py` (solo docstring) y `pedidos/tests/test_capas.py` con las guardias que ya pueden pasar (ver «Guardias»): ningún reexport, tope de 450 líneas, ningún servicio recibe `request`, ningún módulo registra, selectores sin escritura, dependencias de D7. Cada paso siguiente agrega la guardia de su módulo.

### Bloque B · La conversión primero

4. **`actualizar_estado_pago_pedido` a `services/pagos.py`**, sin cambiar una línea. Lo llaman 3 dominios; así el servicio de conversión no depende de una vista. `views/comun.py` deja de definirla y las tres vistas importan de `..services.pagos`. Pruebas dirigidas de pagos, pedidos y cotizaciones.
5. **Pruebas directas de `convertir_cotizacion`** (`test_servicios_cotizaciones.py`; **rojas**: el servicio no existe). Sin cliente HTTP: factorías y llamada directa. Casos: convierte sin abono; con abono (pago, `PARCIAL` o `PAGADO` según el monto); copia los ítems con cantidad y precio; **`valor_venta` = `valor_total` sin IVA** (D4); cotización ya `ACEPTADA` → `YA_ACEPTADA` y no escribe; abono mayor que el total → `FORMULARIO_INVALIDO` y no escribe; fecha vacía → inválido; evento `cotizacion_convertida` con el mismo resumen que la línea base; **falla al final** (se parcha `services.cotizaciones.registrar_evento` para que lance) → no queda pedido, ítems, pago ni cambio de estado; y una comprobación sobre el texto del servicio: un `transaction.atomic()` y un `select_for_update()`.
6. **Crear `services/cotizaciones.py::convertir_cotizacion`** copiando el cuerpo de la vista, con `ResultadoConversion` (D7). Pruebas directas en **verde**.
7. **Adelgazar `convertir_a_pedido`.** La vista conserva la lectura previa de la cotización (GET y contexto), llama al servicio y elige: `CONVERTIDA` → `messages.success` y `redirect('detalle_pedido')`; `YA_ACEPTADA` → `redirect('detalle_cotizacion')`; `FORMULARIO_INVALIDO` → plantilla con el formulario devuelto. Reapuntar `test_fronteras_transaccionales.py:495` a `views.cotizaciones` → `services.cotizaciones` y las lecturas de texto `:476` y `:502` al servicio. Pruebas dirigidas: `ConversionRepetidaTests`, `ConversionFormularioTests`, `ConversionAtomicaTests`, `test_cotizaciones.ConvertirCotizacionTests`. Agregar a `test_capas.py` la guardia «`views/cotizaciones.py` no abre transacciones» **cuando** los tres bloques de cotizaciones estén movidos (paso 12).
8. **Cierre del bloque B.** Suite completa; contra la línea base: rutas, consultas y eventos de la conversión idénticos.

### Bloque C · Ítems, pagos, pedidos y cotizaciones

9. **`services/items.py`** (pruebas primero): `ERRORES_DE_ITEM` (se mueve desde `views/comun.py:18`; `views/*.py` la importan de aquí) y una función que lee `items_json` y crea los ítems de un pedido o de una cotización, **consolidando las cuatro copias** de E3 **sin cambiar** `float(...)` ni `int(...)` todavía. Antes de mover: **pruebas de caracterización de la cantidad**, que pasan hoy, con una tabla de entradas que incluye la forma real del navegador (JSON **número**) y la de las pruebas (texto): enteros, 1.5, 0.5, 1.125, 2.675, 0.005, 0.004, 1e-3, `"1,5"` (coma), `"abc"`, `""`, `null`, `true`, `NaN` y `Infinity` (que `json.loads` acepta), negativos, 0 y un valor de más de diez dígitos. Cada fila fija **lo que hoy se guarda** o **qué excepción sale**. Es la red de seguridad del bloque F. `float(` de escritura: de 4 sitios a 1.
10. **Pagos.** Para cada uno de `registrar_pago`, `modificar_pago` y `eliminar_pago`: pruebas directas rojas → servicio → verdes → vista delgada.
    - `registrar_pago(form, usuario)`: `pago.save()`, estado, evento.
    - `modificar_pago(form, usuario, pedido_anterior)`: **trampa:** al validar, el `ModelForm` ya cambió `pago.pedido_id` en memoria, así que el pedido anterior debe capturarlo la vista **antes** de validar, como hoy (`pagos.py:100`), y pasarlo. La prueba directa cubre el cambio de pedido (se recalculan los dos).
    - `eliminar_pago(pago, usuario)`: **trampa:** tras `pago.delete()` el `pk` de la instancia queda `None`; el evento debe llevar el `pk` capturado **antes** (hoy lo hace la vista con la variable de la URL).
    - Reapuntar `test_eventos.py:66` y los sitios `:255`, `:268`, `:280` de `falla_al_final` a `services.pagos`, y la lectura de texto `:289`.
11. **Pedidos.** Mismo ciclo para `crear_pedido(form, usuario, items_json, metodo_pago)`, `editar_pedido(form, usuario, items_json)`, `eliminar_pedido(pk, usuario, pagos_vistos, confirmacion)` (devuelve `ResultadoEliminacionPedido`; usa un selector `pedido_con_pagos` que la vista también usa en el GET), `duplicar_pedido(original, fecha_entrega, usuario)` y `cambiar_estado_pedido(pedido, nuevo_estado, usuario)` (**sin** `atomic`, como hoy). Reapuntar `test_envio_unico.py:245`, `falla_al_final` en `:130`, y las lecturas de texto de `test_pedidos.py:236`, `test_duplicar_items.py:189` y `test_fronteras_transaccionales.py:156`. `crear_pedido` conserva en la vista: `envio_unico`, el formulario nuevo tras `ERRORES_DE_ITEM` y la lectura de `metodo_pago` con su valor por defecto.
12. **Cotizaciones.** `crear_cotizacion(form, items_json)` y `editar_cotizacion(form, items_json)`, sin evento (E2). Reapuntar `:195` y `:239`. Agregar la guardia «las tres vistas de escritura no abren transacciones ni importan `registrar_evento`».
13. **Cierre del bloque C.** Suite completa; contra la línea base: consultas, eventos y rutas idénticos.

### Bloque D · Lecturas

14. **`con_saldos` a `selectors/pedidos.py`** (D2) y eliminación de `consultas.py`. Reapuntar las tres vistas y el comentario de `estadisticas.py:149`.
15. **Selectores de lectura**, cada uno con prueba de equivalencia (mismas cifras sobre el mismo conjunto de datos que la línea base) y con el mismo número de consultas:
    - `lista_pedidos`: conteos por estado y consulta filtrada y ordenada; el `Paginator` se queda en la vista.
    - `dashboard`: indicadores del panel y clientes con más pedidos; `mantencion_si_corresponde(request)` se queda en la vista y `hoy` entra como parámetro.
    - `estadisticas_pedidos` y `estadisticas_pagos`: KPIs, conteo por mes y deudores; la geometría del gráfico queda en la vista como función privada.
    - `trabajo_semanal`: las tres consultas del tablero; los querysets se devuelven **sin evaluar** para conservar el número de consultas (la vista sigue llamando `len()` donde hoy).
16. **Lista de respaldos** a `selectors/respaldos.py` (D3) y actualizar el comentario de `respaldar_bd.html:6`. Comprobar que `views.respaldos` sigue teniendo `listar_respaldos`, `registrar_evento` y `open` (los usan 29 parches).
17. **Cierre del bloque D.** Suite completa; contexto de las cinco lecturas y HTML de la lista de respaldos idénticos a la línea base; consultas iguales.

### Bloque E · Cierre del primer despliegue

18. **Pruebas ajustadas:** `test_arranque.py` (quita también `pedidos.services*` y `pedidos.selectors*` de `sys.modules` y los restaura, como hizo la 07-01 con las vistas), `test_errores.py:33` (lee los tres paquetes) y la lista de nombres de `test_modulos_vistas.py` si hace falta.
19. **Comprobación deliberada** (mutaciones temporales; cada una se hace, se ve en **rojo**, se deshace a mano y se confirma con `git diff`): ver «Mutaciones».
20. **Verificación final:**
    - suite completa: las mismas pruebas más las nuevas, 2 omitidas, sin fallos;
    - `check` y `makemigrations --check --dry-run` sin cambios;
    - rutas **idénticas** a la línea base en patrón, nombre y `__name__`;
    - consultas por operación **iguales** o menos, tabla antes y después en la bitácora (`AGENTS.md`, 8.12);
    - eventos por operación idénticos (tipo, entidad y resumen);
    - `wc -l` de cada módulo de los tres paquetes ≤ 450;
    - `importtime` local, tres corridas, contra la línea base (D10);
    - Playwright MCP en el 8001 a 360 × 800 y 1280 × 800, claro y oscuro: **flujos de escritura completos** (crear, editar y duplicar pedido; convertir cotización con y sin abono; ingresar, editar y eliminar pago; eliminar pedido con y sin pagos) y las pantallas de lectura. Entrar por `/accounts/login/?next=/pedidos/lista/`, **no** por la portada: el panel dispara la mantención diaria (aviso 2 de la 07-01).
21. **Documentos vivos** (alcance, punto 6), bitácora y registro. Sección 3.21 de `despliegue.md` con etiqueta, día 0 y retroceso.

### Bloque F · AUD-02-015, segundo despliegue (D5 B y D6 B, resueltas)

22. **Prueba roja:** una guardia que busca `float(` aplicado a una cantidad en `services/` y falla mientras `items.py` conserve su uso. Lista explícita de los dos sitios de lectura que quedan permitidos.
23. **Conversión.** Una función `a_decimal` en `services/items.py` (opciones: `Decimal(str(valor))` sobre lo que devuelve `json.loads`, o `json.loads(..., parse_float=Decimal)`, que evita el `float` intermedio; se elige con la prueba delante). Convierte `decimal.InvalidOperation` en `ValueError` para no cambiar el contrato con `ERRORES_DE_ITEM` (E4). **Todas las filas de la tabla del paso 9 deben seguir dando exactamente lo mismo**, sin editarlas: eso es el «redondeo idéntico».
24. **Verificación:** guardia en verde; tabla del paso 9 intacta; suite; `check`; rutas, consultas y eventos idénticos; las dos lecturas con `float` sin cambio; Playwright con una cantidad de dos y de tres decimales en un producto por metro (la pantalla bloquea decimales en «Unitario», ITM-05).
25. **Documentos:** sección 3.22 de `despliegue.md`, bitácora, registro, y la nota de estado de AUD-02-015 en `auditoria-tecnica.md` (la hace el cierre, no esta redacción).

### Mutaciones del paso 19 (propuestas)

| # | Mutación temporal | Debe ponerse en rojo |
| :- | :---------------- | :------------------- |
| M1 | En un servicio, sacar `registrar_evento` fuera del `with transaction.atomic()` | Prueba directa «falla al final» y guardia de frontera |
| M2 | Reintroducir `transaction.atomic()` en una vista movida | Guardia «las vistas no abren transacciones» |
| M3 | `except Exception` dentro de un servicio | Guardia de capturas y las lecturas de texto apuntadas al servicio |
| M4 | Un parámetro `request` en un servicio | Guardia de firmas |
| M5 | `.save()` dentro de un selector | Guardia de selectores |
| M6 | En `lista_pagos`, una llamada a `registrar_evento` importada desde el servicio de pagos (adaptación de la M1 de la 07-01) | `test_eventos.py:66`, ya apuntado a `services.pagos` |
| M7 | Quitar `select_for_update()` de `convertir_cotizacion` | La lectura de texto del servicio |
| M8 | `from .pedidos import …` dentro de `services/cotizaciones.py` | Guardia de dependencias |
| M9 | En `eliminar_pago`, usar `pago.pk` después de `delete()` | La prueba directa del evento (el `entidad_id` no es el del pago) |

## Tabla de parches y su destino

`views` = `from pedidos import views`. Son los 37 parches de la 07-01 [verificado con `git grep` en `pedidos/tests/`]: 29 sobre `views.respaldos`, 4 sobre `views.pagos`, 2 sobre `views.clientes`, 1 sobre `views.pedidos` y la ayuda `falla_al_final`.

| Archivo:línea | Nombre parchado | Hoy apunta a | Tras la 07-02 | ¿Se nota si queda mal? |
| :------------ | :-------------- | :----------- | :------------ | :--------------------- |
| `test_acceso.py:155-156, 187` | `generar_respaldo_mysql`, `restaurar_bd_mysql` | `views.respaldos` | **sin cambio** (D8) | como en la 07-01 |
| `test_capturas_amplias.py:47, 58, 59, 86` | ídem, `FileSystemStorage.save` | `views.respaldos` | **sin cambio** | Sí |
| `test_contrato_error.py:34, 54, 55, 67, 68` | ídem | `views.respaldos` | **sin cambio** | Sí |
| `test_eventos_negocio.py:146, 156-157, 167-168` | ídem | `views.respaldos` | **sin cambio** | Sí |
| `test_mutaciones_post.py:87`; `test_regresiones.py:229` | `generar_respaldo_mysql` | `views.respaldos` | **sin cambio** | Sí; el segundo, no (el 405 sale antes) |
| `test_restauracion_endurecida.py:172-173, 213` | ídem, `TOPE_VOLCADO_BYTES` | `views.respaldos` | **sin cambio** | Sí |
| `test_respaldos_descarga.py:140, 141, 419, 481, 644, 654` | `listar_respaldos`, `open`, `registrar_evento` | `views.respaldos` | **sin cambio** (D3 = A deja esos tres nombres en el módulo; guardia del paso 16) | `:141` no (`create=True`); `:419` parcial |
| `test_pantalla_bd.py:506` | `mantencion_si_corresponde` (`create=True`) | `views.respaldos` | **sin cambio** | No (como en la 07-01, M4) |
| `test_errores.py:41, 73` | `ClienteForm` | `views.clientes` | **sin cambio** | Sí |
| `test_errores.py:57, 91`; `test_registro.py:190` | `Paginator` | `views.pagos` | **sin cambio** (`lista_pagos` queda en la vista, D8) | Sí |
| `test_envio_unico.py:245` | `registrar_evento` | `views.pedidos` | **`services.pedidos`** (`crear_pedido`) | Sí: `AttributeError` si queda en la vista |
| `test_eventos.py:66` | `registrar_evento` | `views.pagos` | **`services.pagos`** (la prueba afirma que el listado no escribe eventos) | **No** si apunta a otro módulo que también lo importe: mutación M6 |
| `test_fronteras_transaccionales.py:54` (ayuda `falla_al_final(modulo)`) | `registrar_evento` | el módulo que recibe | sitios `:130` → `services.pedidos`; `:255`, `:268`, `:280` → `services.pagos`; `:495` → `services.cotizaciones` | Sí: afirman el 500 y la reversión |

**Lecturas de código como texto** (E5): `test_fronteras_transaccionales.py:156, 195, 239, 289, 476, 502`, `test_pedidos.py:236` y `test_duplicar_items.py:189` pasan a leer el **servicio** y se **conservan** además sobre la vista donde tengan sentido (`except Exception` ausente). Los dos `assertNotIn` que pasarían en vacío (`:476` y `test_pedidos.py:236`) son los que obligan a revisar.

Sin cambio: `views.respaldos.TEXTO_VOLCADO_INVALIDO`, `TEXTO_CONFIRMACION` y `TOPE_VOLCADO_BYTES` (siguen en su módulo).

## Guardias (`pedidos/tests/test_capas.py`, `SimpleTestCase`, sobre `ast`)

1. `services/__init__.py` y `selectors/__init__.py` no definen ni reexportan nombres.
2. Ningún módulo de `services/` ni de `selectors/` supera 450 líneas.
3. Ninguna función de `services/` tiene un parámetro llamado `request`; ningún servicio importa `redirect`, `render`, `messages` ni `HttpRequest`; ningún servicio ni selector importa `logging`.
4. Los selectores no llaman a `save`, `create`, `delete`, `update`, `bulk_create`, `bulk_update`, `get_or_create` ni `update_or_create`.
5. Dependencias (tabla de D7): `items` y `pagos` sin hermanos; `pedidos` y `cotizaciones` solo `items`, `pagos` y `selectors.pedidos`; los selectores sin servicios ni vistas.
6. **Fronteras** (datos de la tabla E2): para cada servicio de escritura, la cantidad de `with transaction.atomic()`; `registrar_evento` **dentro** del bloque; ninguna captura dentro del bloque; ningún `except Exception` en `services/`. `cambiar_estado_pedido` tiene **cero** `atomic`.
7. `views/pedidos.py`, `views/cotizaciones.py` y `views/pagos.py` no importan `transaction` ni `registrar_evento` y no contienen `transaction.atomic`.
8. `ERRORES_DE_ITEM` vive en `services/items.py` y es la misma tupla que importan las vistas.
9. (Bloque F) ninguna cantidad que se guarda pasa por `float(`; los dos sitios de lectura están en una lista explícita.
10. `views/__init__.py` sigue exportando solo vistas (guardias de la 07-01, sin cambio).

## Cómo se demuestra «cero cambios»

1. Mismas rutas con el mismo patrón, nombre y función (paso 20 contra la línea base del paso 1).
2. La suite entera en verde: las mismas pruebas, sin borrar ni saltar ninguna, más las nuevas. Cambian **solo** los parches y las lecturas de texto de E5.
3. Mismo número de consultas por operación y por pantalla, y mismos eventos (tipo, entidad y resumen).
4. Mismo contexto en las cinco lecturas y mismo HTML de la lista de respaldos sobre los mismos datos inventados.
5. Mismas fronteras: la guardia 6 y las pruebas de `test_fronteras_transaccionales.py` (que se reapuntan, no se reescriben).
6. `makemigrations --check --dry-run` sin cambios.
7. `git diff -M -C --color-moved` por función: el cuerpo de cada servicio es el bloque que salió de la vista; se revisa cada diferencia.

## Despliegue y día 0 (lo hace el desarrollador)

Antes de etiquetar: `git log --oneline v7.1-vistas-modulos..main` en el PC, para ver todo lo que viajaría (si una iteración de la Épica 14 entró entremedio, viaja junto: se decide antes). Según `docs/operacion/despliegue.md`: checkout de la etiqueta, **sin** `pip`, `migrate` ni `collectstatic`, y recarga de la web app.

Desde la consola de PythonAnywhere, con el entorno virtual activo:

1. `git describe --tags` y `git status --short` (vacío). Para `v7.2-servicios-selectores`: `v7.2-servicios-selectores`.
2. **`importtime` antes y después, en la misma consola y el mismo día (D10):** tres corridas de `python -X importtime manage.py check 2>&1 | grep -E 'pedidos\.(views|services|selectors)'` con la etiqueta anterior **antes** del checkout y tres con la nueva **después**. Cada corrida cuenta para los 100 segundos diarios de CPU de las consolas. Se anota la suma de los tres paquetes y su mediana.
3. Tras la recarga: el arranque con el comando de `arranque-en-frio.md` (sección 5): un `Starting uWSGI`, `aplicacion_lista` con cifra y `ready_in`. Por E7 de la 07-01, **no se espera** que `aplicacion_lista` cambie (las vistas se cargan en la primera petición).
4. Abrir, sin escribir (D9 = A): panel, lista y detalle de un pedido, lista y detalle de una cotización, lista y detalle de pago, estadísticas de pedidos y de pagos, trabajo semanal, «Respaldar BD» y «Estadísticas BD».
5. `server.log`: `nivel=ERROR` antes y después (el contador de la 07-01 fue 6 y 6); ~~toda línea de la aplicación sigue diciendo `registrador=pedidos.views`;~~ **ninguna** dice `pedidos.services` ni `pedidos.selectors`. **(Corregido el 2026-12-16)** esperar líneas `pedidos.views` era un error: las vistas solo registran rechazos y errores, y las dos creaciones exitosas del día 0 no dejaron línea [inferido]; esa mitad del criterio solo se vería en un rechazo.
6. **La primera escritura real del negocio** (crear un pedido, ingresar un pago…): `server.log` sin `ERROR` nuevo y el resultado como siempre. Si algo falla: retroceso inmediato. **Hecho el 2026-12-16 (12:01, [consola])** para `v7.2`: dos creaciones de pedido con su evento, 0 `nivel=ERROR` desde el Reload; ver [bitácora de despliegue](../../99_bitacora/epica-07-arquitectura-codigo/bitacora-07-02-despliegue.md). Para `v7.3` se repite.
7. **Cierre antes de «Run until»** (**2027-01-15**, renovada el 2026-12-15): el despliegue y su día 0 cierran antes, o se renueva antes.

Para `v7.3-cantidades-decimal` se repite lo mismo y, en el paso 6, la primera escritura con una cantidad con decimales se observa en el log y en la pantalla (el desarrollador no necesita crear datos de prueba). **Hecho el 2026-12-16 (tarde, [consola]):** `pedido_creado` a las 16:40:48, `1,125` → `1,13`, 0 `nivel=ERROR` desde el Reload; ver [bitácora de despliegue](../../99_bitacora/epica-07-arquitectura-codigo/bitacora-07-02-despliegue.md).

**Retroceso:** `docs/operacion/retroceso.md`, caso 1: a `v7.1-vistas-modulos` desde `v7.2-servicios-selectores`, y a `v7.2-servicios-selectores` desde `v7.3-cantidades-decimal`. No hay migraciones, datos ni estáticos que deshacer. Una carpeta `pedidos/services/` con `__pycache__/` olvidada tras un retroceso no rompe nada, pero un `git status --short` limpio lo confirma.

## Criterios de aceptación

- [x] `pedidos/services/` y `pedidos/selectors/` existen con los módulos de D1; sus `__init__.py` no reexportan nada.
- [x] Las vistas de pedidos, cotizaciones y pagos no abren transacciones ni importan `registrar_evento`; los 10 `transaction.atomic()` están en servicios, en las mismas posiciones de E2, y `cambiar_estado_pedido` sigue sin ninguno (guardia 6 y 7).
- [x] Cada servicio de escritura tiene pruebas directas sin cliente HTTP, incluida la de «falla al final» con la reversión comprobada.
- [x] Rutas idénticas; consultas por operación y por pantalla iguales o menos; eventos y contexto de lecturas idénticos (paso 20).
- [x] Los 37 parches y las 8 lecturas de texto están apuntados al módulo donde se usa el nombre; las mutaciones del paso 19 constan en la bitácora, todas en rojo y deshechas.
- [x] `consultas.py` ya no existe y `con_saldos` está en `selectors/pedidos.py` (D2 A).
- [x] La lista de respaldos está donde dice D3, con `views.respaldos` conservando `listar_respaldos`, `registrar_evento` y `open`.
- [x] `AUD-02-014` no se tocó y sus tres pruebas de E5 siguen en verde sin edición (D4).
- [x] Suite completa en verde con 2 omitidas; `check` y `makemigrations --check --dry-run` sin cambios; ningún módulo sobre 450 líneas.
- [x] `importtime` antes y después registrados en local y, en el día 0, en el servidor (D10). *(Local: +6,5 ms; servidor, 2026-12-16: mediana 14,5 → 34,4 ms, +20,0 ms; se avisó y no bloquea. La 07-03 sumará módulos y habrá que medirlo.)*
- [x] Documentos vivos (alcance, punto 6), bitácora y registro al día; estado `En revisión`. *(Cumplido el 2026-12-15 al cerrar el bloque E, paso 21; el estado `En revisión` quedó superado por el despliegue: hoy es «En curso», ver arriba.)*
- [x] **Bloque F:** la tabla de entradas del paso 9 da lo mismo con `Decimal`; la guardia 9 en verde; `AUD-02-015` con nota de estado. *(Cumplido el 2026-12-16: las 37 entradas por las cuatro puertas, sin editar, y 24 filas nuevas; guardia 9 en rojo y luego en verde; 1.055 pruebas `OK`, 2 omitidas. «Lo mismo» vale hasta 10 cifras significativas: con 11 o más el resultado cambia, por el doble redondeo que tenía el `float`, y el desarrollador lo **aceptó** el 2026-12-16. Nota de estado en `auditoria-tecnica.md`, AUD-02-015. Desplegado como `v7.3-cantidades-decimal`, día 0 sin errores.)*

## Riesgos

| Riesgo | Efecto | Mitigación |
| :----- | :----- | :--------- |
| El evento queda fuera del bloque, o una captura entra en él | Un evento de una operación revertida, o una confirmación que debía revertirse | Guardia 6, `falla_al_final` por servicio y mutaciones M1 y M3 |
| Un parche apunta al servicio equivocado (`registrar_evento` existe en tres módulos) | La prueba corre con la función real y no vigila lo que cree | Pruebas directas que afirman filas, no solo la llamada; M6 y M9 |
| `convertir`: el formulario se valida antes del bloqueo | Una conversión repetida o un abono contra un total desactualizado | D7.4: el formulario se arma dentro del bloqueo |
| `editar_pago`: el `ModelForm` ya cambió el pedido del pago | No se recalcula el pedido anterior | Paso 10: la vista captura el pedido antes de validar; prueba del cambio de pedido |
| `eliminar_pago`: `pk` en `None` tras borrar | Evento con `entidad_id` vacío | Paso 10 y M9 |
| Una lectura evalúa su consulta antes o después | Más consultas por pantalla | Los selectores devuelven querysets sin evaluar; comparación de consultas del paso 20 |
| Las lecturas de código como texto pasan en vacío | Pérdida de vigilancia silenciosa | Reapuntarlas al servicio; la guardia 7 es el respaldo |
| `Decimal` cambia una entrada que hoy se acepta | Un 500 donde había aviso, o un valor distinto guardado | Tabla del paso 9 antes de tocar; `InvalidOperation` → `ValueError` |
| Un arreglo de la Épica 14 modifica las mismas vistas | Mudanza sobre código que cambió | Paso 0; rebase mental; `git log` antes de etiquetar |
| El arranque en frío sube | Un arranque más lento en un plan que hiberna | D10; `importtime` antes y después en el servidor |
| Importación circular entre servicios | Error al arrancar o nombre `None` | Guardia 5 |
| La suite tarda ≈ 12 a 27 minutos [documento: bitácora 07-01] | Muchas corridas completas | Pruebas dirigidas por paso; la completa al cierre de cada bloque |

## Qué se aprende

- **El servicio es el dueño de la transacción.** Si la vista abre el bloque, la lógica de negocio sigue repartida; por eso `convertir` arma su formulario bajo el bloqueo.
- **Un parche vive donde se busca el nombre.** Mover `registrar_evento` a un servicio mueve el parche con él; y un `assertNotIn` sobre el código de una vista que ya no tiene código pasa en vacío.
- **Un refactor y un cambio de tipo no se despliegan juntos**, aunque salgan de la misma pasada por el código.
- **Mide antes de afirmar «redondeo idéntico».** Se pudo razonar por lectura, pero la tabla de entradas del paso 9 lo demuestra. **(2026-12-16)** La tabla de 37 entradas bastó para «idéntico hasta 10 cifras», pero no mostraba el doble redondeo con 11 o más: lo vio la comparación contra 241.600 entradas ([bitácora de ejecución, pasada 5](../../99_bitacora/epica-07-arquitectura-codigo/bitacora-07-02-ejecucion.md)).

## Contradicciones y avisos

1. **AUD-02-014: la definición la manda a la 07-02; la RDA-029 la lleva a la Épica 14.** `definicion-epica-07.md` (alcance 2) la incluye «según la respuesta del cliente»; la RDA-029 (Aceptada, 2026-12-07) dice que la implementación va en la Épica 14 (RDA-024) y deja abiertos sus puntos 8 y 9; `logica-de-negocio.md` COT-05 la marca «Pendiente: Épica 14»; el registro (sección 3, fila de «destino del hallazgo») la tiene sin destino único. ~~**No la resuelvo.** Propuesta: D4 = A.~~ **Resuelto el 2026-12-15 (D4 A):** sale de la 07-02 y queda en la Épica 14; la definición lleva una nota fechada.
2. **AUD-02-015 (ITM-05) cambia un tipo y la épica exige refactor puro.** **Resuelto el 2026-12-15: D5 B y D6 B** (último paso, redondeo idéntico, despliegue propio), distinguiendo **escrituras** (4 sitios; 1 tras el bloque C) de **lecturas** (2, se quedan). **El «redondeo idéntico» no está demostrado por lectura:** no ejecuté nada y no sé si Django redondea la mitad al par o hacia arriba (E4); el paso 9 lo mide y el bloque F lo exige. Además, la trampa de `InvalidOperation` (E4) cambiaría un aviso por un 500 si se omitiera. **(2026-12-16) Medido en el bloque F:** el redondeo es idéntico hasta 10 cifras significativas; con 11 o más cambia (el `float` pasaba por un doble redondeo) y el desarrollador lo **aceptó**.
3. **Cotizador (RDA-031, COT-08 a COT-12, A-10 a A-12, 10-03).** La 07-02 solo deja `services/cotizaciones.py` como lugar natural. No crea servicio de medidas, superficie ni descuento, no agrega columnas y no toca esas filas del registro ni de la lógica. La superficie se guarda en `cantidad`: que la conversión de cantidad quede en un punto (`services/items.py`) **no amplía el alcance**; la 10-03 deberá cuidar que su `superficie_m2` use `Decimal` y se integre con `a_decimal`.
4. **Destino de `consultas.py` y de la lista de respaldos.** No hay contradicción de documentos sino decisiones sin tomar: la D4 de la 05-02 y el docstring dicen «a `selectors`»; el registro tiene la D4 de la 05-02 en la sección 3, «Decisiones por tomar», y la propuesta de la lista de respaldos en la sección 4. D2 y D3 las proponen con opciones.
5. **Las cifras del encargo difieren por 1 a 3 líneas** de las medidas (E1). Se usan las medidas, con su comando.
6. **«Reciben datos ya validados» (definición) frente a `convertir_cotizacion`.** La validación del abono usa el `valor_total` leído tras el bloqueo (E2). D7.4 propone que el servicio construya el formulario dentro del bloqueo; es una desviación de la letra de la definición para respetar «fronteras idénticas». La resuelve el desarrollador.
7. **«Ninguna vista contiene lógica de negocio» (criterio de término) frente a lo que D8 deja en la vista** (COT-04, `_abono_devuelto`, mantención del panel, geometría SVG, `restaurar_bd`, CRUD simple). D8 lo explica como protocolo HTTP, presentación o infraestructura; si el desarrollador lee el criterio de forma más estricta, D8 = B o C amplía el alcance.
8. **Pruebas que perderían vigilancia en silencio** (E5): dos `assertNotIn` sobre el código de la vista pasan en vacío tras mover. La guardia 7 y el reapuntado son el remedio; sin ellos, «la suite en verde» no demostraría nada.
9. **Umbral de `importtime`.** La 07-01 dejó dos formas de medir lo mismo y un umbral local que el servidor superó (56,1 ms). D10 propone un criterio relativo medido en la misma consola.
10. **Día 0 sin escrituras** (D9). Es una limitación consciente: el día 0 de esta iteración no puede comprobar en producción lo que más cambió. Lo cubren la suite, las pruebas directas, Playwright en el 8001, la réplica del desarrollador y el retroceso rápido.
11. **Citas `views.py:NNN`.** `logica-de-negocio.md` (y su aviso de la v1) siguen citando el archivo anterior a la 07-01. La nota de la definición cubre las de `_planificacion/` en general; para ese documento, que se consulta vivo, **propongo** reapuntar al cerrar la Épica 07. No lo hace esta iteración.
12. **Documentos protegidos.** `AGENTS.md`, `DESIGN.md`, el `README.md` y `_planificacion/README.md` no nombran `views`, `services`, `selectors` ni `consultas.py` (búsqueda con Grep): no hay propuesta de cambio. Si el desarrollador quiere listar los paquetes nuevos en la sección de arquitectura del `README.md`, esa edición es suya.
13. **Mover y eliminar archivos** (`consultas.py`, `filas_de_respaldos`) exige consulta previa (`AGENTS.md`, sección 6): la aprobación de D2 y D3 es esa consulta.
