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

## Pendiente (pasadas siguientes)

- Bloque C (pasos 9 a 13): ítems, pagos, pedidos y cotizaciones.
- Bloque D (14 a 17): lecturas y lista de respaldos.
- Bloque E (18 a 21) y bloque F (22 a 25).
- Propuesta al registro: actualizar el docstring de `ConversionCotizacionForm` cuando se toque `forms.py`.
