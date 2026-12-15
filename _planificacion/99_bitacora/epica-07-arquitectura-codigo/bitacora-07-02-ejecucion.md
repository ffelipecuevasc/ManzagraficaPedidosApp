# Bitácora 07-02 · Capa de servicios y selectores (ejecución en local)

- **Fecha:** 2026-12-15
- **Iteración:** [07-02 · Capa de servicios y selectores](../../10_epicas/epica-07-arquitectura-codigo/iteracion-07-02-capa-de-servicios-y-selectores.md)
- **Alcance de esta pasada:** **pasada 1 = bloques A y B (pasos 0 a 8).** Quedan los bloques C a F (pasos 9 a 25), sin empezar.
- **Base:** `main`, commit `d684333`, árbol limpio al empezar [verificado con `git status --short`].
- **Estado al cerrar la pasada:** `En ejecución (pasada 1: bloques A y B)`. Sin commit, etiqueta ni despliegue. Sin migraciones, plantillas, `index.js` ni `requirements.txt`. Playwright no se usó (la pasada no lo pedía).
- **Marcas:** [verificado] lo medí o ejecuté; [dicho] lo afirmó el desarrollador; [inferido] deducción no comprobada.
- **Dónde quedaron los temporales:** carpeta temporal del agente, `scratchpad/lb/` (fuera del repositorio): scripts, salidas de la línea base, las salidas rojas y verdes y las copias de las mutaciones.

## Para quien llega: qué se hizo

La conversión de cotización en pedido vivía dentro de la vista `convertir_a_pedido`. Ahora vive en `pedidos/services/cotizaciones.py::convertir_cotizacion`, que no conoce la petición; la vista la llama y elige la respuesta. `actualizar_estado_pago_pedido`, que usan tres dominios, pasó a `pedidos/services/pagos.py`. Se agregaron las guardias de la capa nueva. El comportamiento no cambia: mismas rutas, mismas consultas por operación, mismos eventos y mismo contexto de las lecturas.

## Paso 0 · Deriva [verificado]

| Comando | Resultado |
| :------ | :-------- |
| `git status --short` | vacío |
| `git log --oneline 9d2c2ef..HEAD` | 3 commits, todos de documentos o de configuración de Playwright: `2e65534`, `3f8c658`, `d684333` |
| `git diff --stat 9d2c2ef..HEAD -- pedidos PedidosApp` | vacío: **ningún cambio** en `pedidos/` ni en `PedidosApp/`; los números de línea de E1 a E5 siguen valiendo |

## Paso 1 · Línea base [verificado]

Todo con la base de pruebas (`test_manzagrafica`) y datos inventados; nada contra la réplica ni producción.

| Qué | Comando | Resultado |
| :-- | :------ | :-------- |
| Suite | `python manage.py test pedidos --noinput` | **883 pruebas, `OK`, 2 omitidas**, 1.494,0 s (con el equipo en uso paralelo) |
| `check` | `python manage.py check` | sin problemas |
| Migraciones | `python manage.py makemigrations --check --dry-run` | `No changes detected` |
| Rutas | script de solo lectura sobre `get_resolver()` (`rutas.py`) | 98 rutas más `handler404` y `handler500`; patrón, nombre, función y módulo |
| `importtime` | `python -X importtime manage.py check`, 3 corridas, sin carga | `pedidos.views` acumulado 24,7 / 19,2 / 20,1 ms (mediana **20,1 ms**). Una primera serie, con la suite corriendo en paralelo, dio 23,5 / 24,0 / 21,0 ms |
| Consultas, eventos y contexto | `lb_linea_base.py`, como prueba de Django (2 pruebas; correrla dos veces dio JSON idéntico) | tabla de abajo |

### Consultas y eventos por operación (antes = después)

| Operación | Consultas | Eventos que escribe |
| :-------- | --------: | :------------------ |
| `crear_pedido` sin abono / con abono | 12 / 16 | `pedido_creado` (1) |
| `editar_pedido` | 14 | `pedido_modificado` |
| `cambiar_estado_pedido` | 4 | `pedido_estado_cambiado` |
| `duplicar_pedido` | 8 | `pedido_duplicado` |
| `eliminar_pedido` sin pagos / con pagos | 8 / 8 | `pedido_eliminado` |
| `crear_cotizacion` / `editar_cotizacion` | 16 / 11 | ninguno / ninguno |
| `convertir_a_pedido` sin abono / con abono | 12 / 16 | `cotizacion_convertida` |
| `convertir_a_pedido` repetida / abono inválido | 6 / 7 | ninguno (302 y 200, sin escribir) |
| `ingresar_pago` / `editar_pago` / `eliminar_pago` | 13 / 12 / 10 | `pago_registrado` / `pago_modificado` / `pago_eliminado` |

Lecturas (consultas): `dashboard` 4, `lista_pedidos` 5 (con filtro también 5), `estadisticas_pedidos` 6, `estadisticas_pagos` 6, `trabajo_semanal` 8. El contexto se guarda normalizado (sin pks ni direcciones de memoria). `respaldar_bd` **no** se midió: lista la carpeta `backups/`, que no se abre (`AGENTS.md`, sección 6); le toca al bloque D.

## Paso 2 · E2 confirmada con `ast` [verificado]

`fronteras.py` (solo lectura) recorrió `views/pedidos.py`, `cotizaciones.py` y `pagos.py`: para cada función, las líneas del `with transaction.atomic()`, del evento, del `select_for_update` y del estado de pago, si el evento queda dentro del bloque, y cada `try`.

| Función | `atomic` | Evento (dentro) | Otros |
| :------ | :------- | :-------------- | :---- |
| `crear_pedido` | 77 | 132 (sí) | estado de pago 125; `try ERRORES_DE_ITEM` en 76, con el `with` dentro |
| `editar_pedido` | 191 | 209 (sí) | estado de pago 208; `try` en 190 |
| `eliminar_pedido` | 261 | 276 (sí) | — |
| `cambiar_estado_pedido` | ninguno | 305 (fuera) | — |
| `duplicar_pedido` | 402 | 418 (sí) | — |
| `crear_cotizacion` / `editar_cotizacion` | 89 / 145 | ninguno | `try` en 88 / 144 |
| `convertir_a_pedido` | 224 | 274 (sí) | `select_for_update` 225; estado de pago 268; sin `try` |
| `ingresar_pago` / `editar_pago` / `eliminar_pago` | 68 / 107 / 142 | 75 / 115 / 147 (sí) | estado de pago 74 / 111 y 114 / 146 |

**Coincide con la tabla E2 sin diferencias.** No hubo motivo para detenerse. La salida completa está en `lb/fronteras_antes.txt`.

## Paso 3 · Esqueleto y guardias [verificado]

- `pedidos/services/__init__.py` y `pedidos/selectors/__init__.py`: solo docstring.
- `pedidos/tests/test_capas.py`, 13 pruebas: `__init__` sin nombres; tope de 450 líneas; ningún servicio recibe `request` ni importa `redirect`, `render`, `messages`, `HttpRequest` ni `logging`; los selectores no registran y no escriben; dependencias de la tabla de D7; frontera de cada servicio de la tabla (un `atomic`, evento dentro, `select_for_update`, sin `try`) y ningún `except Exception` en `services/`; y las vistas ya movidas no abren transacciones ni registran eventos. La tabla `FRONTERAS` y la lista `VISTAS_MOVIDAS` se amplían en las pasadas siguientes.

## Paso 4 · `actualizar_estado_pago_pedido` a `services/pagos.py` [verificado]

Movida **tal cual** (mismo código y docstring). `views/comun.py` ya no la define (queda un comentario); `views/pedidos.py`, `pagos.py` y `cotizaciones.py` importan de `..services.pagos`. Pruebas dirigidas (pagos, regresiones, cotizaciones, fronteras, módulos de vistas): 81 `OK`.

## Pasos 5 a 7 · La conversión

**Paso 5, pruebas directas primero (rojas).** `pedidos/tests/test_servicios_cotizaciones.py`, 15 pruebas sin cliente HTTP: convierte sin abono; **`valor_venta` = `valor_total` sin IVA** (D4); abono parcial y total (`PARCIAL`, `PAGADO`); total cero; evento con su resumen; ya aceptada; dos conversiones seguidas; datos inválidos (fecha vacía, ilegible, abono no numérico, negativo y mayor que el total); la cotización en el resultado; 404; falla al final; falla al copiar ítems; una `atomic`, un `select_for_update` y ningún `except` en el texto del servicio; y que no recibe `request`.

Salida roja [verificado, `lb/rojo_servicios_cotizaciones.txt`]:

```
Ran 15 tests in 0.062s
FAILED (errors=15)
ImportError: cannot import name 'cotizaciones' from 'pedidos.services'  (×15)
```

**Paso 6, el servicio.** `pedidos/services/cotizaciones.py::convertir_cotizacion(pk, usuario, datos, metodo_pago)` con `ResultadoConversion` (`estado` ∈ `CONVERTIDA`, `YA_ACEPTADA`, `FORMULARIO_INVALIDO`; `cotizacion`, `pedido`, `form`). El formulario se arma **dentro del bloqueo** (D7, regla 4). Verde: las 15 más las 13 guardias, `Ran 28, OK` (antes de adelgazar la vista falló solo la guardia de «vista movida», como debía).

**Paso 7, la vista delgada.** `convertir_a_pedido` conserva la lectura previa de la cotización (GET y contexto), llama al servicio con `request.POST` y `request.POST.get('metodo_pago', 'TRANSFERENCIA')` (el valor por defecto sigue en la vista) y elige: `YA_ACEPTADA` → detalle; `CONVERTIDA` → `messages.success` y redirección al pedido; inválido → la plantilla con el formulario. La vista ya no importa `registrar_evento`, `Pedido`, `ItemPedido` ni `Pago`.

**Diff del cuerpo movido** (`git diff --no-index -w` entre el bloque de `HEAD:pedidos/views/cotizaciones.py` líneas 210-291 y el servicio): solo cambian `request.user` → `usuario`, `request.POST` → `datos`, `metodo` → `metodo_pago` y la forma del retorno. **Una diferencia de forma, no de orden:** el `if form.is_valid():` anidado pasó a una salida anticipada (`if not form.is_valid(): return …`), porque el servicio devuelve un resultado en vez de caer al final de la vista; las escrituras siguen en el mismo orden.

Reapuntados (tabla de la iteración): `test_fronteras_transaccionales.py:495` (`falla_al_final` → `services.cotizaciones`), `:476` y `:502` (lectura de texto → el servicio, **y** se conserva sobre la vista). El de `:502` pasó de afirmar que la vista abre la transacción a afirmar que la abre el servicio y que la vista **no** la tiene; se renombró (`test_el_servicio_abre_su_transaccion_y_bloquea_la_cotizacion`). No se borró ni se saltó ninguna prueba.

Pruebas dirigidas (servicios, guardias, fronteras, cotizaciones, módulos de vistas, arranque, configuración, errores, contrato de error, envío único, eventos de negocio): **160 `OK`**.

### Mutaciones de la conversión [verificado]

Cada una se hizo sobre una copia de seguridad, se vio en rojo y se deshizo copiando la original; `diff` sin salida y `grep MUTACION` = 0 en ambos archivos.

| # | Mutación temporal | Resultado |
| :- | :---------------- | :-------- |
| M1 | `registrar_evento` fuera del `with transaction.atomic()` | Rojo en 3 pruebas: la directa «un fallo al final no deja nada a medias», `ConversionAtomicaTests.test_un_fallo_al_final…` y la guardia de frontera |
| M7 | `select_for_update()` sustituido por `.all()` | Rojo: la prueba directa del texto, la de `ConversionAtomicaTests` y la guardia de frontera |
| M2 | `transaction.atomic()` reintroducido en la vista | Rojo: la guardia «las vistas movidas no abren transacciones» |

M7 y M2 se corrieron juntas y fallaron 4 pruebas en total (cada una vigila una de las dos). Las demás mutaciones de la iteración (M3, M4, M5, M6, M8, M9) corresponden a servicios y selectores que esta pasada no crea; quedan para el paso 19.

## Paso 8 · Cierre del bloque B [verificado]

| Comparación contra la línea base | Resultado |
| :------------------------------- | :-------- |
| Suite completa | **911 pruebas** (883 + 15 directas + 13 guardias), **`OK`, 2 omitidas**, 839,3 s |
| `check` / `makemigrations --check --dry-run` | sin problemas / `No changes detected` |
| Rutas (patrón, nombre, función **y módulo**) | **idénticas** (`diff` sin salida). El módulo de `convertir_a_pedido` sigue siendo `pedidos.views.cotizaciones` |
| Consultas, eventos y contexto de las lecturas | **idénticos** (`diff` de los JSON sin salida): las 16 operaciones y las 6 lecturas de arriba |
| `importtime` (3 corridas) | `pedidos.views` 20,6 / 22,2 / 21,9 ms (mediana **21,9 ms**; antes 20,1); `pedidos.services` 0,39 / 0,40 / 0,41 ms. **+1,8 ms** en la mediana, a confirmar en el servidor con el criterio relativo de D10 |
| `wc -l` | `views/cotizaciones.py` 321 → 270; `services/cotizaciones.py` 101; `services/pagos.py` 19; ningún módulo sobre 450 |

## Qué no coincidió con la iteración (imprevistos y avisos)

1. **Guardias de ayuda:** `test_capas.py` quedó con 13 pruebas y cubre más de lo que el paso 3 pedía (la frontera de la conversión y la vista movida), porque no se podía escribir la guardia de la vista sin ellas. Se amplía en cada paso.
2. **Una prueba renombrada.** `test_la_vista_abre_su_transaccion_y_bloquea_la_cotizacion` pasó a `test_el_servicio_abre_su_transaccion_y_bloquea_la_cotizacion`: sin cambiar el nombre, la afirmación «la vista abre la transacción» habría quedado falsa. Sigue vigilando la misma propiedad.
3. **Mutaciones antes de tiempo.** La iteración las reúne en el paso 19; se hicieron M1, M7 y M2 ya en esta pasada porque la conversión es la operación más delicada. M3 a M6, M8 y M9 siguen para el paso 19.
4. **Trampa del panel en la línea base.** `GET /` ejecuta la mantención diaria y **hoy es día 15**: dispararía un volcado real con `mysqldump`. El script de lecturas parcha `pedidos.views.panel.mantencion_si_corresponde`. Sin ese parche la línea base habría corrido el respaldo.
5. **Comparación de rutas en dos formas.** La comparación con módulo (el criterio de la iteración) dio idénticos. Una segunda comparación sin módulo mostró diferencias en todas las líneas por un fin de línea (`\r`) de mi propio script, no por las rutas; se descartó y no cambia el resultado.
6. **Docstring desactualizado fuera de alcance.** `ConversionCotizacionForm` (`forms.py:176-180`) dice «El estado de la cotización lo comprueba la vista, dentro de la transacción»: ahora lo hace el servicio. No se tocó (fuera de lo pedido; `forms.py` no es de esta pasada). Propuesta para el registro.
7. **Hooks.** El hook del proyecto bloquea heredocs, `grep -r` y algunos `git` de lectura; se usaron archivos de script y las herramientas dedicadas, como indica `AGENTS.md`, sección 5.
8. **La suite tardó 14 minutos (911 pruebas) al cierre del bloque B y 25 minutos la línea base** (equipo en uso paralelo): dentro del rango de 12 a 27 minutos de la iteración.
9. **Sin `showmigrations`.** No hizo falta: no se tocó ningún modelo.

## Archivos tocados (pasada 1)

Código y pruebas:
- `pedidos/services/__init__.py`, `pedidos/services/pagos.py`, `pedidos/services/cotizaciones.py` (nuevos)
- `pedidos/selectors/__init__.py` (nuevo)
- `pedidos/views/comun.py`, `pedidos/views/cotizaciones.py`, `pedidos/views/pagos.py`, `pedidos/views/pedidos.py`
- `pedidos/tests/test_capas.py`, `pedidos/tests/test_servicios_cotizaciones.py` (nuevos); `pedidos/tests/test_fronteras_transaccionales.py`

Documentos: esta bitácora, la iteración (estado y nota de la pasada) y el registro.

---

# Pasada 2 · tramo C1: ítems y pagos (pasos 9 y 10)

- **Fecha:** 2026-12-15 (noche)
- **Base:** `main`, commit `1e31325` (la pasada 1), árbol limpio [verificado con `git status --short`]. `git log --oneline 1e31325..HEAD -- pedidos/ PedidosApp/`: **vacío**, sin deriva.
- **Estado al cerrar:** `En ejecución (pasada 2, tramo C1)`. Sin commit, etiqueta ni despliegue. Solo `pedidos/` (código y pruebas): sin migraciones, plantillas, `index.js`, `forms.py` ni `requirements.txt`. Sin Playwright, sin docker, sin `mysql`.
- **No se tocó el paso 11 ni el bloque F.** `float(` e `int(` siguen donde estaban (ahora en un solo lugar).

## Paso 9 · Ítems

### La caracterización de la cantidad, antes de mover nada [verificado]

Un script temporal (`lb_cantidades.py`, fuera del repositorio) mandó 37 entradas por **las cuatro puertas** (crear y editar pedido, crear y editar cotización) con el código de la pasada 1 y guardó qué queda en la base. **Las cuatro puertas dan el mismo resultado en las 37 entradas.** Con esos valores se escribió `pedidos/tests/test_cantidades_items.py` (4 pruebas, una por puerta, 37 subpruebas cada una), que **pasó con el código de hoy antes de mover nada** (`Ran 4 tests`, `OK`; `lb/caracterizacion_antes.txt`).

| Entrada (JSON) | Qué se guarda hoy |
| :------------- | :---------------- |
| número `2`, `1.5`, `0.5` | 2,00 · 1,50 · 0,50 |
| número `1.125` · `2.675` · `0.285` · `1.005` | **1,13 · 2,68 · 0,29 · 1,01** (mitad hacia arriba) |
| número `0.005` · `0.015` · `0.004` | 0,01 · 0,02 · 0,00 |
| número `1e-3` · `1E2` | 0,00 · 100,00 |
| número `-1` · `0` | **−1,00 · 0,00** (se guardan; el servidor no los rechaza) |
| número `99999999.99` | 99999999,99 |
| número `100000000` | **99999999,99** (se recorta en silencio) |
| número `12345678.904` | 12345678,90 |
| número `NaN`, `Infinity`, `-Infinity` | **página 500**, nada guardado |
| texto `"2.5"` · `"1.125"` · `"2.675"` · `"0.004"` | 2,50 · 1,13 · 2,68 · 0,00 |
| texto `" 3 "` · `"1e2"` | 3,00 · 100,00 |
| texto `"1,5"` (coma) · `"abc"` · `""` | formulario con el aviso fijo, nada guardado |
| texto `"nan"`, `"inf"` | **página 500**, nada guardado |
| `null` · `[]` · `{}` · clave ausente | formulario con el aviso fijo, nada guardado |
| `true` · `false` | 1,00 · 0,00 |

**Corrige un [inferido] de la redacción:** la iteración (E4) y la bitácora de redacción decían que, por lectura de Django, esperaba que la mitad se redondeara **al par** (1,125 → 1,12) y que la diferencia con el «1,13» de la 06-05 podía venir de dónde se leyó. **Medido: la mitad se redondea hacia arriba** (1,125 → 1,13, 0,005 → 0,01, 1,005 → 1,01); el 1,13 de la 06-05 es lo que se guarda. Va como nota en E4. La tabla es el criterio del «redondeo idéntico» del bloque F.

### `services/items.py` [verificado]

- `ERRORES_DE_ITEM` (la misma tupla de cinco excepciones) vive ahora aquí; `views/comun.py` ya no la define ni importa `json` ni `Producto`; `views/pedidos.py` y `views/cotizaciones.py` la importan de `..services.items`.
- `_lineas(items_json)` es un **generador** que hace, por línea y en el mismo orden de antes: `Producto.objects.get(pk=…)`, `float(cantidad)`, `int(precio)`. Un fallo en una línea llega después de haber creado las anteriores, y el `atomic` de quien llama las revierte.
- `crear_items_de_pedido(pedido, items_json)` y `crear_items_de_cotizacion(cotizacion, items_json)` hacen el `create` de cada línea. **Las cuatro copias del bucle** (`pedidos.py:93-103` y `:194-205`; `cotizaciones.py:93-105` y `:148-159` de `HEAD`) quedan en una sola. `float(` de escritura: **de 4 sitios a 1** (`services/items.py`, en `_lineas`); las 2 lecturas del JavaScript no se tocan.
- El `if items_json:` y el borrado de los ítems anteriores (`items.all().delete()`) **se quedan en la vista**, dentro de su `atomic` actual, como pidió el tramo: las cuatro vistas llaman a la función dentro de su bloque.
- No abre transacción, no registra eventos y no importa nada de HTTP.

### Pruebas [verificado]

- `test_cantidades_items.py` (4): caracterización, **pasó antes y después** de mover.
- `test_servicios_items.py` (8): crea ítems de pedido y de cotización en orden; lista vacía; las seis causas de fallo (producto inexistente, JSON inválido, clave ausente, cantidad y precio no numéricos, cantidad nula) con su excepción; que están en `ERRORES_DE_ITEM`; que la primera línea existe antes de leer la segunda y el bloque la revierte; que el módulo no usa `transaction` ni `registrar_evento`.
- `test_capas.py`: guardia 8 (`ItemsTests`, 2 pruebas): las vistas capturan **la misma tupla** del servicio y ya no tienen `json.loads`, `item['producto_id']` ni `float(item['cantidad'])`.

Pruebas dirigidas del paso (servicios de ítems, caracterización, fronteras, pedidos, cotizaciones, capas, errores, contrato de error, regresiones, abono en edición, duplicar ítems): **182 `OK`** tras corregir una prueba mía (`lb/dirigidas_p9.txt`): `test_el_servicio_no_abre_transaccion_ni_registra_eventos` buscaba «transaction» en el texto del módulo y su docstring la nombra; ahora comprueba los nombres que el módulo usa.

## Paso 10 · Pagos

Orden pedido: `registrar_pago`, `modificar_pago`, `eliminar_pago`. Pruebas directas **rojas primero**, servicio, verdes, vista delgada.

**Salida roja** [verificado, `lb/rojo_servicios_pagos.txt`]: `test_servicios_pagos.py`, 15 pruebas sin cliente HTTP: `Ran 15 tests`, `FAILED (errors=15)` (`AttributeError`: `pedidos.services.pagos` no tiene `registrar_pago`, `modificar_pago` ni `eliminar_pago`, ni `registrar_evento`).

**Verde** [verificado, `lb/verde_servicios_pagos.txt`]: `Ran 15 tests`, `OK`.

| Servicio | Firma | Dentro del bloque (en orden) | Evento |
| :------- | :---- | :--------------------------- | :----- |
| `registrar_pago` | `(form, usuario)` → pago | `form.save(commit=False)`, autor, `save()`, estado del pedido | `pago_registrado`, al final |
| `modificar_pago` | `(form, usuario, pedido_anterior)` → pago | `form.save()`, estado del pedido nuevo y, si cambió de pedido, del anterior | `pago_modificado`, al final |
| `eliminar_pago` | `(pago, usuario)` | `pago.delete()`, estado del pedido | `pago_eliminado`, con el `pk` capturado antes |

Las dos trampas del paso 10, cubiertas por prueba directa y por mutación:
- `editar_pago` (la vista): sigue leyendo `pedido_asociado` **antes** de armar el formulario y se lo pasa a `modificar_pago`. La prueba directa `test_cambiar_de_pedido_recalcula_los_dos` lo cubre.
- `eliminar_pago` (el servicio): `pk = pago.pk` y `pedido = pago.pedido` se leen **antes** de `delete()`; `test_el_evento_lleva_el_pk_del_pago_borrado` lo cubre. El `pedido` ya venía cargado por la vista (`pago.pedido`), así que no suma consultas.

Las tres vistas ya no importan `transaction` ni `registrar_evento` (`views/pagos.py` 166 → 142 líneas). `lista_pagos` y `detalle_pago` no cambian.

**Reapuntados** (tabla de parches de la iteración): `test_eventos.py:66` → `pedidos.services.pagos.registrar_evento`; `test_fronteras_transaccionales.py:255, 268, 280` → `falla_al_final(servicios_pagos)` (`views.pagos` → `services.pagos`); y la lectura de texto `:289`: el bucle sobre las tres vistas ahora comprueba **el servicio** (`transaction.atomic()` presente, sin `except Exception`) **y la vista** (sin `transaction.atomic()` y sin `except Exception`), para que no pase en vacío; conserva su nombre. `test_capas.py`: `FRONTERAS` suma `registrar_pago`, `modificar_pago` y `eliminar_pago` (un `atomic`, evento dentro, sin `select_for_update`, sin `try`) y `VISTAS_MOVIDAS` suma las tres vistas.

**Diff del cuerpo movido** (`git diff --no-index -w` entre los bloques de `HEAD:pedidos/views/pagos.py` y `services/pagos.py`): solo `request.user` → `usuario` y `pedido_asociado` → `pedido_anterior`; el resto es el recorte de contexto de la vista (formulario, mensajes, redirección).

### Mutaciones [verificado]

Sobre una copia del servicio (`lb/copias/servicio_pagos.py`); `diff` sin salida y `grep MUTACION` = 0 al deshacer.

| # | Mutación temporal | Resultado |
| :- | :---------------- | :-------- |
| M9 | `eliminar_pago` usa `pago.pk` (queda `None`) en el evento | Rojo: `test_el_evento_lleva_el_pk_del_pago_borrado` |
| — | `modificar_pago` ignora el pedido anterior (`if False and …`) | Rojo: `test_cambiar_de_pedido_recalcula_los_dos` |
| M1 | `registrar_pago`: `registrar_evento` fuera del `with` | Rojo en 3: la directa «un fallo al final…», `PagosAtomicosTests.test_ingresar_pago_con_fallo…` y la guardia de frontera |

Las tres corridas juntas: `Ran 34 tests`, `FAILED (failures=5)` (una prueba por mutación más la guardia).

## Cierre del tramo C1 [verificado]

| Comparación contra la línea base de la pasada 1 | Resultado |
| :---------------------------------------------- | :-------- |
| Suite completa | **940 pruebas** (911 + 4 caracterización + 8 ítems + 15 pagos + 2 guardias), **`OK`, 2 omitidas**, 857,3 s |
| `check` / `makemigrations --check --dry-run` | sin problemas / `No changes detected` |
| Rutas (patrón, nombre, función y módulo) | **idénticas** (`diff` sin salida) |
| Consultas por operación, eventos y contexto de las 6 lecturas | **idénticos** (`diff` de `lb/linea_base_antes.json` y `lb/linea_base_p2.json` sin salida): las 16 operaciones, incluidas las tres de pagos (13, 12 y 10 consultas) |
| Tabla de la cantidad | **idéntica** a la medida antes de mover (`diff` de `cantidades_antes.json` y `cantidades_p2.json` sin salida: las 37 entradas por las cuatro puertas) |
| `importtime` (3 corridas) | `pedidos.views` 21,1 / 20,9 / 23,6 ms (mediana **21,1 ms**; línea base 20,1; cierre de la pasada 1 21,9). `pedidos.services` 0,4 ms; `.pagos` 0,37; `.items` 0,4 a 0,5; `.cotizaciones` 2,3 a 2,5 acumulados (incluye `pagos` y el formulario) |
| Tamaños (`wc -l`) | `services/items.py` 54, `services/pagos.py` 85, `services/cotizaciones.py` 101; `views/pagos.py` 142, `views/pedidos.py` 408, `views/cotizaciones.py` 254; ningún módulo sobre 450 |

## Qué no coincidió con la iteración

1. **Las pruebas directas de ítems no fueron rojas primero.** El paso 9 pide como «pruebas primero» la caracterización (que sí pasó antes de mover y es la red de seguridad); `test_servicios_items.py` se escribió **después** de crear `items.py`. Los ítems no tienen una conducta nueva que declarar roja: el servicio es la extracción literal del bucle.
2. **Un [inferido] mío resultó falso** (redondeo al par frente a mitad hacia arriba); está corregido arriba y en una nota de E4 de la iteración.
3. **Mi script de descubrimiento** acumulaba filas de cotizaciones entre casos (la lista de `crear_cotizacion` mostraba 2 cantidades); se corrigió antes de escribir la prueba y las cuatro puertas coincidieron en los 37 casos.
4. **La prueba `test_las_vistas_de_pagos_abren_su_transaccion_y_no_capturan` conserva su nombre** pero ahora comprueba servicio y vista (la lectura de texto sobre la vista delgada habría pasado en vacío).
5. **`views/pedidos.py` y `views/cotizaciones.py` importan la tupla de dos maneras** (`from ..services import items as servicios_items` y `from ..services.items import ERRORES_DE_ITEM`): el primero para llamar, el segundo para el `except`. Es intencional, no duplicado.
6. **Mutaciones pendientes del paso 19:** M3, M4, M5, M6 y M8 siguen para su paso; M6 (llamada a `registrar_evento` en `lista_pagos`) no se hizo porque `views.pagos` ya no importa `registrar_evento` y el parche viejo falla con `AttributeError` (la red de D1), que es lo que se quiere.
7. **Sin «guardia 9» de `float(`** (bloque F): el servicio de ítems conserva `float(` e `int(` a propósito.

## Archivos tocados (pasada 2, C1)

Código y pruebas:
- `pedidos/services/items.py` (nuevo); `pedidos/services/pagos.py` (suma los tres servicios)
- `pedidos/views/comun.py`, `pedidos/views/pedidos.py`, `pedidos/views/cotizaciones.py`, `pedidos/views/pagos.py`
- `pedidos/tests/test_cantidades_items.py`, `test_servicios_items.py`, `test_servicios_pagos.py` (nuevos); `test_capas.py`, `test_eventos.py`, `test_fronteras_transaccionales.py`

Documentos: esta bitácora, la iteración (estado y nota en E4) y el registro.

## Pendiente tras C1

(Superado por C2: ver abajo.) Pasos 11 y 12 y cierre del bloque C; luego bloques D, E y F.

---

# Pasada 2 · tramo C2: pedidos y cotizaciones (pasos 11 a 13) — bloque C completo

- **Fecha:** 2026-12-15 (noche)
- **Base:** `main`, commit `467bca4` (el tramo C1), árbol limpio [verificado con `git status --short`]. `git log --oneline 467bca4..HEAD -- pedidos/ PedidosApp/`: **vacío**, sin deriva.
- **Estado al cerrar:** `En ejecución (pasada 2, tramo C2: bloque C completo)`. Sin commit, etiqueta ni despliegue. Solo `pedidos/` (código y pruebas): sin migraciones, plantillas, `index.js`, `forms.py` ni `requirements.txt`. Sin Playwright, docker ni `mysql`. No se tocó el paso 14, el bloque F, `float(`, `int(` ni AUD-02-014.

## Paso 11 · Pedidos

Orden: `crear_pedido`, `editar_pedido`, `eliminar_pedido`, `duplicar_pedido`, `cambiar_estado_pedido`. Pruebas directas **rojas primero**, servicio, verdes, vista delgada.

**Salida roja** [verificado, `lb/rojo_servicios_pedidos.txt`]: `test_servicios_pedidos.py`, `Ran 41 tests`, `FAILED (errors=41)`, las 41 con `ImportError: cannot import name 'pedidos' from 'pedidos.services'`. **Verde** [`lb/verde_servicios_pedidos.txt`]: `Ran 41 tests`, `OK`.

| Servicio | Firma | Dentro del bloque (en orden) | Evento |
| :------- | :---- | :--------------------------- | :----- |
| `crear_pedido` | `(form, usuario, items_json, metodo_pago)` → pedido | `form.save(commit=False)`, autor y `PENDIENTE`, `save()`, ítems si llegan, abono: `Pago.create` y estado de pago | `pedido_creado`, al final |
| `editar_pedido` | `(form, usuario, items_json)` → pedido | `form.save()`, si llegan ítems: borrado y recreación, estado de pago | `pedido_modificado`, al final |
| `eliminar_pedido` | `(pk, usuario, pagos_vistos, confirmacion)` → `ResultadoEliminacionPedido` | `get_object_or_404(pedido_con_pagos())`, comparaciones, `delete()` | `pedido_eliminado`, solo si borra |
| `duplicar_pedido` | `(original, fecha_entrega, usuario)` → pedido nuevo | `Pedido.create`, `ItemPedido.bulk_create` | `pedido_duplicado`, al final |
| `cambiar_estado_pedido` | `(pedido, nuevo_estado, usuario)` → `bool` | **sin `atomic`**, como hoy: `save()` | `pedido_estado_cambiado`, **fuera** de toda transacción y solo si cambia |

- `selectors/pedidos.py::pedido_con_pagos()` (21 líneas) devuelve el queryset anotado con `cantidad_pagos` y `total_pagos`; lo usan **el servicio** (POST, dentro del bloque) **y la vista** (GET). El servicio importa de `selectors.pedidos`, que la tabla de D7 permite.
- `ResultadoEliminacionPedido(estado, pedido)` con `ELIMINADO`, `CAMBIO` y `CONFIRMACION`; los valores `'cambio'` y `'confirmacion'` son los mismos que la plantilla ya leía en `error`.
- **En la vista quedan:** `envio_unico` (estado, consumir, emitir), los mensajes, los redirects, `_abono_devuelto` (antes del bloque), `_avisar_si_se_pierde_la_imagen`, el formulario nuevo tras `ERRORES_DE_ITEM`, el armado de ítems para el JavaScript y la lectura de `metodo_pago` con su valor por defecto `'EFECTIVO'`. La captura `except ERRORES_DE_ITEM` sigue **fuera** del servicio.
- `views/pedidos.py`: 422 → **307 líneas**; ya no importa `transaction`, `registrar_evento`, `Pago`, `ItemPedido`, `timezone`, `Sum`, `Value`, `Coalesce` ni `actualizar_estado_pago_pedido`.

## Paso 12 · Cotizaciones

`crear_cotizacion(form, items_json)` y `editar_cotizacion(form, items_json)` en `services/cotizaciones.py`, **sin evento** (E2), un `atomic` cada una. **Rojo** [`lb/rojo_servicios_cotizaciones_c2.txt`]: 12 pruebas nuevas en `test_servicios_cotizaciones.py`, `FAILED (errors=12)` (`AttributeError`: sin `crear_cotizacion` ni `editar_cotizacion`). **Verde** [`lb/verde_servicios_cotizaciones_c2.txt`]: el archivo completo, `Ran 27 tests`, `OK` (15 de la conversión + 12). El rechazo de una cotización `ACEPTADA` (`editar_cotizacion`) **sigue en la vista**, antes del formulario y fuera del bloque. `views/cotizaciones.py`: 254 → **240 líneas**; ya no importa `transaction`.

## Reapuntados y guardias [verificado]

| Sitio | Cambio |
| :---- | :----- |
| `test_envio_unico.py:245` | `mock.patch.object(views.pedidos, 'registrar_evento')` → `servicios_pedidos` (y se quita el import de `views`, que ya no se usaba) |
| `test_fronteras_transaccionales.py:130` (`falla_al_final`) | `views.pedidos` → `servicios_pedidos` |
| `test_fronteras_transaccionales.py:156, 195, 239` (lectura de texto) | ahora el **servicio** (`transaction.atomic()` presente, sin `except Exception`) **y la vista** (sin `transaction.atomic()`, sin `except Exception`) |
| `test_pedidos.py:236` | el `assertNotIn('except Exception')` mira el servicio **y** la vista (sobre la vista sola habría pasado en vacío) |
| `test_duplicar_items.py:189` | el servicio tiene **1** `transaction.atomic()` y la vista **0** |

El encargo decía `falla_al_final` en `:195` y `:239`; en esos sitios hay **lecturas de texto**, no `falla_al_final`, y se trataron como tales (la tabla de la iteración y el código coinciden con esto).

`test_capas.py` (ahora 16 pruebas): `FRONTERAS` suma los cinco servicios de pedidos y los dos de cotizaciones (`cambiar_estado_pedido`: **0 `atomic`**, evento `'fuera'`; `crear` y `editar_cotizacion`: 1 `atomic` y **ningún** evento); `VISTAS_MOVIDAS` suma las cinco vistas de pedidos y `crear_cotizacion` y `editar_cotizacion`; **guardia 7 completa** (`VistasDeEscrituraTests`): ninguno de `views/pedidos.py`, `views/cotizaciones.py` ni `views/pagos.py` importa `transaction` ni `registrar_evento`, ni contiene un `with transaction.atomic()` ni una llamada a `registrar_evento` (sobre `ast` del módulo entero).

`test_cantidades_items.py`: la fila `número 100000000 (se recorta)` lleva el comentario `# Depende del truncado silencioso (AUD-02-020)`. **Para el desarrollador:** `pruebas.md`, sección 4, afirma que «hoy **ninguna prueba depende** del truncado» (medición de la 06-05); esta prueba, desde C1, **sí** depende de él en esa fila, así que la frase quedó desactualizada. No se editó `pruebas.md` (no estaba en el alcance); se anota aquí como propuesta.

## Mutaciones [verificado]

Sobre copias (`lb/copias/`); al deshacer, `diff` sin salida y `grep MUTACION` = 0 en los cuatro archivos.

| # | Mutación temporal | Resultado |
| :- | :---------------- | :-------- |
| M1 | `crear_pedido`: `registrar_evento` fuera del `with` | Rojo: `test_un_fallo_al_final_no_deja_nada_a_medias` (directa) y la guardia de frontera `pedidos.crear_pedido` |
| M3 | `try/except Exception` en `services/pedidos.py` | Rojo: `test_ningun_servicio_captura_excepciones_amplias` |
| M4 | parámetro `request=None` en `cambiar_estado_pedido` | Rojo: `test_ningun_servicio_recibe_la_peticion` |
| M5 | `.update(...)` dentro de `selectors/pedidos.py` | Rojo: `test_ningun_selector_escribe` |
| M2 | `transaction.atomic()` reintroducido en la vista `cambiar_estado_pedido` | Rojo en 2: `VistasMovidasTests` y `VistasDeEscrituraTests` |
| M8 | `from . import pedidos` en `services/cotizaciones.py` | **Verde la primera vez: la guardia tenía un hueco** (ver abajo); rojo tras corregirla |

Primera corrida (M1, M3, M4, M5, M2 y M8 juntas): `Ran 26 tests`, `FAILED (failures=7)`; M8 no estaba entre los fallos.

## Hallazgo: la guardia de dependencias no veía `from . import x`

La guardia «los servicios importan solo los hermanos permitidos» (escrita en la pasada 1) miraba `ImportFrom.module`; para `from . import items as servicios_items` el `module` es vacío y el hermano está en los **nombres**, así que cualquier importación con esa forma, **la que usa el propio código**, pasaba sin revisión. La mutación M8 lo mostró. Se corrigió con `hermanos_importados()` (cuenta el módulo o, si falta, los nombres) y se aplicó también a los selectores; sin mutación: `Ran 16 tests`, `OK`; con M8: `FAILED (failures=1)` en `cotizaciones.py`. Ningún módulo actual viola la tabla (la suite completa pasa).

## Paso 13 · Cierre del bloque C [verificado]

| Comparación contra la línea base de la pasada 1 | Resultado |
| :---------------------------------------------- | :-------- |
| Suite completa | **994 pruebas** (940 + 41 pedidos + 12 cotizaciones + 1 guardia), **`OK`, 2 omitidas**, 1.417,7 s |
| `check` / `makemigrations --check --dry-run` | sin problemas / `No changes detected` |
| Rutas (patrón, nombre, función y módulo) | **idénticas** (`diff` sin salida) |
| Consultas por operación, eventos y contexto de las 6 lecturas | **idénticos** (`diff` de `linea_base_antes.json` y `linea_base_c2.json` sin salida): las 16 operaciones, incluidas las de pedidos (12, 16, 14, 4, 8, 8 y 8 consultas) y las de cotizaciones |
| Tabla de la cantidad (37 entradas × 4 puertas) | **idéntica** (`diff` de `cantidades_antes.json` y `cantidades_c2.json` sin salida), y `test_cantidades_items.py` en verde |
| Tamaños (`wc -l`) | `services/pedidos.py` 187, `services/cotizaciones.py` 138, `services/items.py` 54, `services/pagos.py` 85, `selectors/pedidos.py` 21; `views/pedidos.py` 307, `views/cotizaciones.py` 240, `views/pagos.py` 142; ningún módulo sobre 450 |
| Diff de cuerpos (`comparar_bloques.py`, sin sangría ni comentarios) | Solo nombres (`request.user` → `usuario`, `vistos` → `pagos_vistos`, `metodo_seleccionado` → `metodo_pago`, `con_pagos` → `pedido_con_pagos()`) y **dos cambios de forma de control**: `eliminar_pedido` (`if/elif/else` → salidas anticipadas) y `cambiar_estado_pedido` (condición invertida con salida anticipada); mismas escrituras, mismo orden |

### `importtime`: señal de ruido, no de código [verificado, con una reserva]

| Medición | `pedidos.views` (acumulado) |
| :------- | :------------------------- |
| Línea base de la pasada 1 (equipo en reposo) | 24,7 / 19,2 / 20,1 ms (mediana **20,1**) |
| Cierre de C1 (en reposo) | 21,1 / 20,9 / 23,6 ms (mediana **21,1**) |
| Cierre de C2, justo después de crear los módulos (equipo ocupado) | 25,8 / 26,2 / 34,1 ms; luego, con más corridas, 40 a 88 ms |
| Cierre de C2, **tras la suite** (5 corridas) | 31,8 / 26,7 / 35,3 / 29,3 / 29,8 ms (mediana **29,8**) |

El equipo estaba claramente más lento: en la misma corrida, módulos que **no cambié** se midieron 1,4 a 1,8 veces más lentos que en C1 (`pedidos.forms` 7,3 → 11,0 ms; `pedidos.views.panel` 10,3 → 13,2; `pedidos.views.clientes` 1,4 → 2,5; `pedidos.views.estadisticas` 0,8 → 1,4). La razón `pedidos.views` / `pedidos.forms` es la misma en C1 (21,1 / 7,3 = 2,9) y ahora (31,8 / 11,0 = 2,9). **Lo que sí aportan los módulos nuevos** (corrida en reposo de C1 y la última): `pedidos.services` acumulado ≈ 0,4 a 0,5 ms; `services.items` 0,4 a 0,5; `services.pagos` 0,35 a 0,4; `services.cotizaciones` 2,1 a 3,6 (incluye `pagos` e `items`); `services.pedidos` 1,4 a 2,7; `selectors.pedidos` 0,9 a 2,2 (incluye el paquete). Suma de los tres paquetes nuevos (con lo que cada uno arrastra de `forms` y `models`, que `pedidos.views` ya cargaba), del orden de **5 a 9 ms** según el estado del equipo [derivado de esas cifras, no medido como un total]. **Reserva:** no hice la comparación A/B sobre el mismo estado del equipo (necesitaría el código de la pasada anterior en otra carpeta, y esa copia no tendría el `.env`, que no se lee); la razón entre módulos es evidencia, no prueba. La medida que vale es la del servidor, antes y después, en la misma consola (D10).

## Qué no coincidió con la iteración

1. **Paso 12 sin «guardia 6» propia para `eliminar_pedido`:** quedó cubierta por la tabla `FRONTERAS` (un `atomic`, evento dentro) y la prueba `test_recuento_y_borrado_ocurren_dentro_del_mismo_atomic` de `test_eliminar_pedido.py`, que sigue en verde sin edición (el servicio agrega exactamente un `atomic`, como la vista de antes).
2. **La guardia de dependencias tenía un hueco** (arriba). Es un defecto mío de la pasada 1; no afectó al comportamiento, solo a la vigilancia.
3. **El encargo ubicaba `falla_al_final` en `:195` y `:239`;** son lecturas de texto. Se hicieron igual como lecturas de texto.
4. **`servicios_items` ya no se usa en las vistas:** tras mover los dos bucles, `views/pedidos.py` y `views/cotizaciones.py` solo importan `ERRORES_DE_ITEM` de `services/items`.
5. **`importtime` ruidoso** (arriba).
6. **`pruebas.md`, sección 4, queda desactualizada** por el comentario de truncado (propuesta al desarrollador).
7. **Mutaciones pendientes del paso 19:** M6 (`lista_pagos` con `registrar_evento`) sigue sin hacerse por lo dicho en C1; M7 (conversión) y M9 (pagos) ya se hicieron en la pasada 1 y en C1.

## Archivos tocados (pasada 2, C2)

Código y pruebas:
- `pedidos/services/pedidos.py`, `pedidos/selectors/pedidos.py` (nuevos); `pedidos/services/cotizaciones.py`
- `pedidos/views/pedidos.py`, `pedidos/views/cotizaciones.py`
- `pedidos/tests/test_servicios_pedidos.py` (nuevo); `test_servicios_cotizaciones.py`, `test_capas.py`, `test_cantidades_items.py`, `test_envio_unico.py`, `test_pedidos.py`, `test_duplicar_items.py`, `test_fronteras_transaccionales.py`

Documentos: esta bitácora, la iteración (estado) y el registro.

## Pendiente (pasadas siguientes)

- Bloque D (14 a 17): `con_saldos` a `selectors/pedidos.py` y eliminar `consultas.py`; selectores de lectura; lista de respaldos.
- Bloque E (18 a 21) y bloque F (22 a 25).
- Propuestas al desarrollador (no hechas): actualizar el docstring de `ConversionCotizacionForm` (`forms.py`) y la frase de `pruebas.md`, sección 4, sobre el truncado.
