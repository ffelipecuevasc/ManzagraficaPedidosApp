# Bitácora 07-02 · Redacción

- **Fecha:** 2026-12-15
- **Iteración:** [07-02 · Capa de servicios y selectores](../../10_epicas/epica-07-arquitectura-codigo/iteracion-07-02-capa-de-servicios-y-selectores.md)
- **Tipo:** redacción, solo documentos. No se tocó código, pruebas, plantillas ni migraciones. **No se ejecutó la suite ni ningún comando de la aplicación.**
- **Base:** `main`, commit `9d2c2ef`, árbol limpio al empezar (`git status --short` sin salida).
- **Marcas:** [verificado] lo medí o leí con el comando que se cita; [documento] consta en otro documento; [dicho] lo afirmó el desarrollador en el encargo; [inferido] deducción mía no comprobada.

## Qué se leyó

- **Planificación:** `AGENTS.md`; `definicion-epica-07.md` y la 07-01 completas; las tres bitácoras de la 07-01 (redacción y ejecución completas; la de despliegue solo por la tabla de la iteración); en `decisiones.md`, las RDA-015, 019, 029, 030 y 031 completas; en `auditoria-tecnica.md`, las filas y las notas de AUD-02-014 y AUD-02-015 (por búsqueda de texto); en `logica-de-negocio.md`, el encabezado y las secciones 0 a 5 (hasta PRC-01); de la 03-03, el título, las tablas «Qué hace hoy» y «Pruebas que esta iteración toca» (líneas 40 a 95); del registro, la cabecera, la sección 0 y las filas por búsqueda de texto (05-02 D4, AUD-02-014 y AUD-02-015, la propuesta de la lista de respaldos y la tabla de la Épica 07); de la 10-03, las líneas 55 a 75; de la 15-05, la 11 y la 12, solo las menciones de `07-02` y de selectores; `docs/operacion/despliegue.md`, sección 1 (convención de etiquetas).
- **Código en `main`:** `pedidos/views/*.py` completos (los doce módulos, salvo `respaldos.py` líneas 190 a 340 y `errores.py`); `pedidos/consultas.py`; `pedidos/eventos.py`; `pedidos/models.py` (líneas 268 a 290); `pedidos/tests/test_modulos_vistas.py`, `test_arranque.py` (hasta la línea 62) y los fragmentos de las pruebas que parchan o leen código (`test_fronteras_transaccionales.py`, `test_errores.py`, `test_pedidos.py`, `test_duplicar_items.py`, `test_cotizaciones.py`, `test_eventos.py`); `pedidos/tests/factorias.py` y `ayudas.py` (solo los nombres).
- **No se leyó completo:** `registro-pendientes.md` (519 KB), `auditoria-tecnica.md` (164 KB), `logica-de-negocio.md` desde la sección 6, la RDA-028, `despliegue.md`, `retroceso.md`, la bitácora de despliegue de la 07-01, las pruebas fuera de los fragmentos citados, ni los documentos de las Épicas 08, 09, 11, 12 y 13 (salvo las menciones de la 07-02).

## Mediciones [verificado]

Todas de solo lectura, en `main`, commit `9d2c2ef`. El script de `ast` está en la carpeta temporal del agente, **fuera del repositorio**.

| Qué | Comando | Resultado |
| :-- | :------ | :-------- |
| Largo de cada vista (del decorador al final) y bloques `atomic` y eventos por función | script `medir_vistas.py` sobre `ast.parse` de `pedidos/views/*.py` | tabla E1 de la iteración; `atomic` = 10 (4 + 3 + 3); eventos en vistas de pedidos, cotizaciones y pagos = 9 |
| Tamaño de los módulos | `wc -l pedidos/views/*.py pedidos/*.py` | `pedidos.py` 422, `respaldos.py` 340, `cotizaciones.py` 321, `estadisticas.py` 233, `pagos.py` 165, `comun.py` 51, `consultas.py` 32, `base_datos.py` 358 |
| `transaction.atomic` | `grep -c 'transaction.atomic' pedidos/views/*.py` | 11 apariciones: 10 bloques y 1 mención en un docstring de `comun.py:38` |
| `float(` | Grep `float\(` en `pedidos/**/*.py` | 4 de escritura (`pedidos.py:101, 203`; `cotizaciones.py:103, 157`), 2 de lectura (`pedidos.py:229`; `cotizaciones.py:177`) y 1 de un conteo (`estadisticas.py:105`), más usos ajenos en `base_datos.py` y en pruebas |
| Usos de `actualizar_estado_pago_pedido` y `con_saldos` | `git grep -n` en `pedidos/`, `scripts/` y `PedidosApp/` | 7 llamadas en 6 vistas; `con_saldos` en 6 vistas, **ningún** código ni prueba fuera de ellas |
| Referencias a `consultas.py` fuera de `_planificacion/` | `git grep -n 'consultas\.py\|pedidos/consultas\|pedidos\.consultas' -- . ':(exclude)_planificacion'` | `estadisticas.py:149` (comentario) y `despliegue.md:1095` (línea histórica) |
| Parches con `mock` | `git grep -n 'patch' -- pedidos/tests/*.py` y recuento por módulo | 37 líneas: 29 `views.respaldos`, 4 `views.pagos`, 2 `views.clientes`, 1 `views.pedidos` y la ayuda `falla_al_final` |
| Lecturas de código como texto | `git grep -n 'getsource\|read_text'` en las pruebas | 8 sitios de `inspect.getsource` y 1 lectura de archivos (`test_errores.py:33`) |
| Pruebas que cuentan consultas | `git grep -n 'CaptureQueriesContext\|assertNumQueries'` | `test_consultas_por_fila`, `test_eliminar_pedido` (4 + 1 y 6 + 1), `test_duplicar_items` (≤ 5), `test_abono_edicion` |
| Cómo manda la cantidad el navegador | Grep `cantidad` en `pedidos/static/pedidos/js/index.js` | `parseFloat` (`:540`) y número en el JSON (`:566`) |
| Referencias a servicios y selectores en otras iteraciones | Grep `services?/\|servicios?/\|selectors?/\|selectores` en `_planificacion/10_epicas/` | 10-03 (módulo de servicios de cotizaciones), 11-03 (selectores de saldo), 15-05 (selector del trabajo semanal), Épica 12 |
| Menciones en documentos protegidos | Grep en `README.md` y `_planificacion/README.md` | ninguna a `views`, `consultas.py`, servicios ni selectores |

## Hechos del encargo: reconfirmados o corregidos

| Hecho [dicho] | Resultado |
| :------------ | :-------- |
| Largos de `crear_pedido` 113, `editar_pedido` 78, `duplicar_pedido` 37, `convertir_a_pedido` 84, `crear_cotizacion` 65, `editar_cotizacion` 64, `ingresar_pago` 54; `dashboard` 103, `estadisticas_pedidos` 125, `estadisticas_pagos` 94, `lista_pedidos` 74 | **Difieren por 1 a 3 líneas** (111, 76, 39, 82, 63, 62, 52; 104, 123, 95, 71). Es el método de conteo; se usan las medidas |
| 10 bloques `transaction.atomic` en vistas (4, 3, 3) | **Confirmado** |
| `actualizar_estado_pago_pedido` en `views/comun.py`; `con_saldos` en `consultas.py` | **Confirmado** |
| `float(` sobre cantidades: 4 que escriben y 2 que leen, con sus líneas | **Confirmado** (más un séptimo `float(` en `estadisticas.py:105`, de un conteo, que no es cantidad) |

## Hallazgos de la redacción

1. **Hay 8 sitios de `getsource` (6 en `test_fronteras_transaccionales.py`, uno en `test_pedidos.py` y otro en `test_duplicar_items.py`).** Dos de ellos (`test_fronteras_transaccionales.py:476` y `test_pedidos.py:236`) afirman que algo **no** está (`assertNotIn`) y **pasarían en vacío** sobre una vista delgada: pérdida de vigilancia silenciosa. Va a la iteración como aviso 8.
2. **`convertir_a_pedido` valida el formulario con el `valor_total` leído tras el `select_for_update`.** Un servicio que «recibe datos ya validados» (definición de la épica) tendría que validar antes del bloqueo y cambiaría la frontera. D7.4 propone que el servicio construya el formulario dentro del bloqueo. Aviso 6.
3. **`editar_pago` y `eliminar_pago` tienen dos trampas para quien las mueva:** el `ModelForm` ya cambió el pedido del pago al validar (el pedido anterior debe capturarse antes), y tras `pago.delete()` el `pk` de la instancia queda en `None` (el evento usa el de la URL). Quedan en el paso 10, con mutación M9.
4. **`float` → `Decimal` cambia el tipo de excepción** ante un texto no numérico (`ValueError` frente a `decimal.InvalidOperation`, que no está en `ERRORES_DE_ITEM`) [inferido]: de formulario con aviso a página 500. Va al bloque F.
5. **El navegador manda la cantidad como número en el JSON, las pruebas como texto.** Las pruebas actuales no ejercitan la ruta real; la tabla de entradas del paso 9 incluye ambas formas.
6. **No pude explicar el «1,125 → 1,13» de la 06-05 por lectura** (esperaría mitad al par) y **no lo ejecuté**. El «redondeo idéntico» que pide el encargo queda como algo que el paso 9 mide y el bloque F exige, no como algo ya demostrado. Aviso 2.
7. **Una consulta de la 05-02 ya prometía este destino:** el docstring de `consultas.py` y la D4 de la 05-02 dicen «la 07-02 la mueve a `selectors`». No hay contradicción: hay una decisión sin tomar (D2).
8. **La lista de respaldos no la prueba nadie por nombre.** Moverla no toca ningún parche; `views.respaldos` conserva `listar_respaldos`, `registrar_evento` y `open`.
9. **Las pruebas de la 07-01 que vigilan la forma de `pedidos.views` siguen valiendo**; los servicios y selectores necesitan sus propias guardias (D7).
10. **El día 0 de esta iteración no puede escribir en producción sin dejar rastro** (pedidos con número visible; folios correlativos de cotizaciones). D9.
11. **Las etiquetas** no coinciden con el número de la iteración (convención del correlativo por despliegue): la 07-03 pasaría a `v7.4` si se aprueba el segundo despliegue (D6).
12. **Ningún documento protegido necesita cambio:** ninguno nombra `views`, `consultas.py`, servicios ni selectores.

## Decisiones propuestas (D1 a D10; abiertas)

| D | Tema | Recomendada |
| :- | :--- | :---------- |
| D1 | Estructura de paquetes | A: `pedidos/services/` y `pedidos/selectors/`, un módulo por dominio, `__init__.py` sin reexportar |
| D2 | Destino de `consultas.py` | A: `con_saldos` a `selectors/pedidos.py` y eliminar el archivo |
| D3 | Destino de la lista de respaldos | A: `selectors/respaldos.py` |
| D4 | AUD-02-014 | A: sacarla de la 07-02 y fijar el comportamiento actual con las pruebas existentes |
| D5 | AUD-02-015 | B: último paso, redondeo idéntico, escrituras sí y lecturas no |
| D6 | Despliegue | B: dos (`v7.2-servicios-selectores` y `v7.3-cantidades-decimal`) |
| D7 | Forma de los servicios y de los selectores | las ocho reglas del documento; `convertir_cotizacion` arma su formulario bajo el bloqueo |
| D8 | Qué se mueve y qué se queda | A: núcleo de escritura y lecturas con lógica; `restaurar_bd`, CRUD simple y mantención del panel se quedan |
| D9 | Qué escribe el día 0 | A: nada; se observa la primera operación real |
| D10 | Umbral de arranque | A: criterio relativo, antes y después en la misma consola |

Ninguna necesita una RDA nueva: D1 a D3, D7 y D8 aplican la RDA-015; D4 y D5 se resuelven con una nota fechada en la definición de la épica; D6, D9 y D10 son de despliegue. **Numeración libre:** RDA-033.

## Archivos tocados

- `_planificacion/10_epicas/epica-07-arquitectura-codigo/iteracion-07-02-capa-de-servicios-y-selectores.md` (nuevo).
- `_planificacion/10_epicas/epica-07-arquitectura-codigo/definicion-epica-07.md`: una nota fechada al final de «Notas» y la «Última revisión»; no se cambió el alcance ni se resolvió ningún aviso.
- `_planificacion/00_producto/registro-pendientes.md`: sección 0 (resumen y «Última actualización», la anterior pasa a «Estados anteriores»), fila de la 07-02, filas de decisiones D1 a D10 y notas fechadas en las filas de la D4 de la 05-02, de AUD-02-014 y AUD-02-015 y de la propuesta de la lista de respaldos, y una línea del historial. Finales de línea: LF, sin cambio.
- Esta bitácora (nueva).

**No se tocó:** `AGENTS.md`, `DESIGN.md`, el `README.md` de la raíz, `_planificacion/README.md`, la 07-03, la Épica 15, `decisiones.md`, `auditoria-tecnica.md` ni `logica-de-negocio.md`.

## Decisiones del desarrollador (2026-12-15) [dicho]

Base: `main` = `3f8c658`, `git status --short` vacío antes de editar.

| D | Resuelta |
| :- | :------- |
| D1 | A: paquetes por dominio, `__init__` sin reexportar |
| D2 | A: `con_saldos` a `selectors/pedidos.py`, se elimina `consultas.py`; vale como consulta previa de `AGENTS.md`, sección 6 |
| D3 | A: `selectors/respaldos.py` |
| D4 | A: AUD-02-014 sale de la 07-02 y queda en la Épica 14 (RDA-029, puntos 8 y 9 abiertos) |
| D5 | B: bloque F, último paso, redondeo idéntico, solo escrituras |
| D6 | B: `v7.2-servicios-selectores` (A a E) y `v7.3-cantidades-decimal` (F); la 07-03 pasa a `v7.4` |
| D7 | A completa, con la regla 4 |
| D8 | A |
| D9 | A: el día 0 no escribe en producción |
| D10 | A: `importtime` relativo, en la misma consola |

**Aclaración D5/D6:** la primera respuesta de D6 fue «uno solo» (A), que contradecía D5 B (despliegue propio del bloque F). El desarrollador lo aclaró y D6 quedó B.

**Archivos tocados en esta pasada:** la iteración (estado, D1 a D10 resueltas, condicionales firmes; pasos y tabla de parches sin reescribir), la definición (una nota), el registro y esta bitácora.

## Pendiente

- ~~Decisiones D1 a D10 del desarrollador.~~ Resueltas el 2026-12-15.
- Aprobación del desarrollador para empezar la ejecución en local.
- Propuesta (no hecha): reapuntar las citas `views.py:NNN` de `logica-de-negocio.md` al cerrar la Épica 07.
