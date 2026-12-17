# Bitácora 07-04 · Ejecución

- **Fecha:** 2026-12-17
- **Agente:** Claude Code (Sonnet 5.5)
- **Iteración:** [07-04 · Deuda técnica menor](../../10_epicas/epica-07-arquitectura-codigo/iteracion-07-04-deuda-tecnica-menor.md)
- **Estado final:** En revisión (ejecutada en local, pasos 0 a 18; sin commit, etiqueta ni despliegue; el día 0 y el cierre de la Épica 07 son del desarrollador)
- **Base:** `main`, commit `bf6b3ef` (la redacción de la 07-04, solo documentos, sobre `a282323`), árbol limpio al empezar. Paso 0: `git log --oneline a282323..HEAD -- pedidos/ PedidosApp/ scripts/` sin salida; **sin deriva**, sin migraciones nuevas.
- **Marcas:** [verificado] lo medí o leí con el comando que se cita; [medido] salió de un script o prueba temporal fuera del repositorio, con la base de pruebas y datos inventados (nunca la réplica ni producción); [consola] y [dicho] vienen de otros documentos; [inferido] es deducción mía.

## Resumen

Se ejecutó la iteración 07-04 completa en local, sin tocar `pedidos/models/`, migraciones, `requirements.txt`, `settings.py`, estáticos, el cotizador, `AGENTS.md`, `DESIGN.md`, `README.md` ni `_planificacion/README.md`. **Antes del paso 0 hubo dos correcciones documentales** pedidas por el desarrollador: (1) D7: AUD-02-013 sale de la 07-04, pero los destinos son los de los documentos (`ENTREGADO`, TAB-02 cancelada, sin destino; zona sin fecha, 15-06; fecha obligatoria, Épica 14); (2) clientes en producción: **872** [consola, 2026-11-27, `evidencia-14-04.md`], no los 722 de la línea base del 2026-10-20 (**88 páginas**, no 73); se midió también con 872 inventados. Las decisiones P1 a P6 (todas las recomendadas; P6 = corregir D7) pasaron a «Cerradas».

Qué cambió: la lista de clientes pagina de a 10 con un selector nuevo; el detalle del pedido vive en `pedidos/<n>/` con una redirección permanente `/<n>/` (`detalle_pedido_antiguo`, con `login_required`); el admin de `Pedido` sin `list_editable` ni saldo por fila y cinco modelos en solo lectura y solo superusuario; `PedidoForm` con `fields`; el docstring de `ConversionCotizacionForm` corregido; la regla de los `@dataclass` ajustada en un docstring; una prueba del ciclo de `estado_pago`; y las pruebas y el script con la ruta a mano ajustados.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `pedidos/urls.py` | `pedidos/<int:pk>/` para `detalle_pedido`; `<int:pk>/` pasa a `RedirectView` permanente con `login_required` y el nombre `detalle_pedido_antiguo` |
| `pedidos/selectors/clientes.py` (nuevo) | `clientes_de_la_lista` (búsqueda, `Count('pedido')`, `-id`) y `totales_de_clientes` (activos y principal con desempate por id menor) |
| `pedidos/views/clientes.py` | `lista_clientes` pagina de a 10 con `Paginator`; contexto `total_clientes`, `page_obj`, `is_paginated`; sin `clientes_nuevos`; sin consultas en la vista |
| `pedidos/templates/pedidos/cliente_list.html` | Tarjeta de total con `total_clientes`; pie con «Página X de N · a a b de c clientes» y «Anterior/Siguiente» con `busqueda\|urlencode`; foco visible; texto del pie con contraste AA |
| `pedidos/admin.py` | Mixin `SoloLecturaSuperusuarioAdmin`; `PagoAdmin`, `ItemPedidoAdmin`, `CotizacionAdmin`, `ItemCotizacionAdmin`, `HistorialBDAdmin`; `RegistroEventoAdmin` sobre el mixin; `PedidoAdmin` sin `list_editable` ni `saldo_pendiente` |
| `pedidos/forms.py` | `PedidoForm.Meta.fields` en vez de `exclude`; docstring de `ConversionCotizacionForm` |
| `pedidos/selectors/trabajo_semanal.py` | Solo el docstring (P5 A) |
| `scripts/diagnostico/consultas_por_pagina.py` | 8 líneas: `/{pk}/` → `/pedidos/{pk}/` |
| `pedidos/tests/` (nuevos) | `test_clientes_lista.py`, `test_rutas.py`, `test_admin_negocio.py`, `test_formularios_de_pedido.py`, `test_estado_pago.py` |
| `pedidos/tests/` (ajustados) | `ayudas.py` (`ruta_del_detalle`), `test_acceso.py` (42 rutas y la redirección), `test_capas.py` (guardia de `lista_clientes` y la tabla de selectores), y 25 líneas con la ruta a mano en 10 archivos (S3; la 26.ª está en `test_acceso.py`) |
| `docs/operacion/despliegue.md` | Sección 3.24 y fila de la sección 5 (CRLF conservado: solo la última línea del archivo no lleva fin de línea, como antes) |
| `docs/operacion/arranque-en-frio.md` | Apartado 2.8 |
| `docs/operacion/pruebas.md` | Archivos nuevos en la sección 5 y la ruta de redirección en la sección 10 |
| `_planificacion/00_producto/auditoria-tecnica.md` | Notas y estado de AUD-01-017, AUD-01-024, AUD-01-026, AUD-02-012 y AUD-02-013 |
| `_planificacion/00_producto/logica-de-negocio.md` | La fila de ideas de AUD-02-015 (sección 12) marcada resuelta; ITM-05 y el cotizador intactos |
| `_planificacion/` (iteración, definición de la épica, registro y esta bitácora) | Estado, resultado, criterios y cierre del registro |

## Verificación

**Línea base (paso 1)** [medido y verificado, base de pruebas y datos inventados]:

| Qué | Antes |
| :-- | :---- |
| Suite | 1.063 pruebas, `OK`, 2 omitidas, 963,2 s |
| `check` y `makemigrations --check --dry-run` | sin problemas y `No changes detected` |
| Lista de clientes | 25: 5 consultas, 96.374 B, 17,4 ms · 722: 5 consultas, 2.080.455 B, 140,5 ms · **872: 5 consultas, 2.507.655 B, 158,8 ms**; las filas salen en id ascendente |
| Listado de pedidos del admin (25 pedidos, 20 filas) | 25 consultas |
| Campos | `PedidoForm`: 6 + `abono_inicial`; `PedidoEdicionForm`: 6 |
| `importtime` (3 corridas, ms) | `pedidos.views` 33,0 · 32,7 · 32,0 (mediana **32,7**); `pedidos.forms` 7,8 · 9,8 · 7,9 (mediana 7,9) |

**Pruebas en rojo (paso 2):** de las 34 nuevas, fallaban por lo que corresponde (sin paginación, sin ruta nueva ni admin, `Meta` con `exclude`, módulo de selector inexistente); pasaban en verde las 3 de campos de `PedidoForm` y **la del ciclo de `estado_pago`** (de caracterización), como se esperaba.

**`estado_pago` (D4, paso 13):** el ciclo (crear con abono, editar el pedido a tres valores, crear, editar y eliminar pagos, convertir con y sin abono y duplicar) pasa con las siete rutas respondiendo 302 y el oráculo coincidiendo tras cada paso. **P4 no se activó** (no hubo desincronía en el código con valores mayores que cero).

**Después (paso 16)** [medido]:

| Qué | Después |
| :-- | :------ |
| Suite, bloques B a E | **1.097 pruebas, `OK`, 2 omitidas**, 1.227,5 s (1.063 + 34 nuevas) |
| Suite final (código definitivo, tras las mutaciones y la prueba reforzada de M8) | **1.097 pruebas, `OK`, 2 omitidas, 979,5 s**; `check`: sin problemas |
| `makemigrations --check --dry-run` | `No changes detected` |
| Lista de clientes | 25: 6 consultas, 54.172 B, 14,1 ms · 722: 6 consultas, 54.216 B, 17,2 ms · **872: 6 consultas, 54.226 B (−97,8 %), 16,8 ms**; 10 filas |
| Listado de pedidos del admin | **5 consultas** (de 25) |
| Campos de los formularios | idénticos a la línea base |
| `importtime` (3 corridas) | `pedidos.views` 30,8 · 27,2 · 27,6 (mediana **27,6**); `pedidos.forms` 7,5 · 7,0 · 7,2 (mediana 7,2); `pedidos.selectors.clientes` ≈ 1,2 ms acumulado |
| `@dataclass` (microprueba, 7 series de 300) | 0,46 ms; `NamedTuple` 0,16; clase simple 0,006 |
| `git diff --stat` fuera de lo previsto | `pedidos/models/`, `pedidos/migrations/`, `pedidos/static/`, `requirements.txt` y `PedidosApp/`: sin cambios; `pedidos/services/`: sin cambios (la mutación M10 se deshizo) |

**Pruebas dirigidas por bloque:** ruta (222 pruebas `OK`), clientes y guardias (106 y 59 `OK` tras registrar `clientes` en la tabla de selectores de `test_capas.py`), admin (50 y 9 `OK`), formularios y `estado_pago` (151 `OK`).

**Revisión de pantallas con Playwright MCP** (8001, base `manzagrafica_e2e`, entrando por `/accounts/login/?next=/pedidos/lista/`; sin capturas):

- **Lista de clientes** (con 11 clientes: los 5 de la base más 6 que creé con el formulario, «Ana & Luis 01 a 06»): a **1280 × 800, claro:** 10 filas, tarjeta de total 11, pie «Página 1 de 2 · 1 a 10 de 11 clientes», enlace `?page=2`, ids de 11 a 2 (más nuevo primero); página 2 con 1 fila, totales iguales y enlace `?page=1`; búsqueda `&`: 6 filas, total 6 y activos 0 (los totales siguen al filtro), sin pie. **360 × 800, claro:** sin desborde de página (la tabla desplaza dentro de su contenedor, como antes), pie visible, texto `slate-600` sobre `slate-50`, enlace de 79 × 26 px. **360 × 800, oscuro** (recargado tras emular): sin desborde, contraste del texto del pie 6,99:1 y del enlace 12,08:1.
- **Detalle del pedido:** los enlaces de la lista de pedidos y del trabajo semanal apuntan a `/pedidos/<n>/`; abrir `/13/` terminó en `/pedidos/13/` mostrando «Pedido #13».
- **Editar pedido:** la pantalla carga con los campos de `PedidoEdicionForm` y los valores guardados.
- **Consola del navegador:** 0 errores en toda la sesión (1 advertencia de siempre).
- **No se revisó con Playwright:** la **creación de un pedido con abono**, porque `valor_venta` es de solo lectura y lo calcula el JavaScript de los ítems (no se probó armar ítems por la interfaz); la cubren `test_estado_pago.py`, R10 y las pruebas de creación. Tampoco el **admin**, que es del desarrollador (`pruebas.md`, 11.9), ni «Estadísticas BD» ni el panel (la mantención diaria).
- **El servidor 8001 quedó apagado** (`curl … /accounts/login/` responde `000`).

## Migraciones

- Ninguna. `makemigrations --check --dry-run` → `No changes detected`.

## Mutaciones del paso 15 (todas vistas en rojo y deshechas)

| # | Qué se hizo | Lo que se puso en rojo |
| :- | :---------- | :--------------------- |
| M1 | Quitar el `order_by('-id')` del selector | La prueba del orden, la del advertencia de lista sin orden y la de totales con más de una página (3) |
| M2 | Calcular los activos solo sobre la página | Las dos de totales (con más de una página y con búsqueda) |
| M3 | Quitar `urlencode` del enlace «Siguiente» | La prueba de la búsqueda con `&` y espacios |
| M4 | Volver a `<int:pk>/` para el detalle | `test_rutas`: `reverse`, redirección, pedido inexistente y la guardia de la raíz (4) |
| M5 | Quitar `login_required` a la redirección | `test_rutas` (anónimo al acceso) y `test_acceso` (anónimo redirigido) |
| M6 | Reponer `list_editable = ('estado',)` | La prueba del listado y la guardia `ast` |
| M7 | `has_change_permission` en `True` en el mixin | Las pruebas de 403 y de no superusuario (12 fallos), **incluidas las de `RegistroEventoAdmin`** (`test_admin_eventos`): demuestra que sigue protegido por el mismo mixin |
| M8 | Quitar `list_select_related` de `PagoAdmin` | **La primera vez no cayó** (el admin ya aplica `select_related()` sin argumentos a las FK no nulas, y la fila de prueba no tenía `registrado_por`, que admite nulo y no se sigue solo). Se reforzó la prueba (pagos con autor) y entonces `25 != 8` |
| M9 | Volver a `exclude` en `PedidoForm` | Solo la guardia `ast` (los campos quedan iguales, por eso la prueba de campos no cae: es lo esperado) |
| M10 | Quitar `actualizar_estado_pago_pedido` de `editar_pedido` | La prueba del ciclo (`'PARCIAL' != 'PAGADO'`) y R11 |

Cada archivo se restauró desde una copia tomada antes y se comprobó con `diff`; `git status` no muestra `services/pedidos.py` como modificado.

## Criterios de aceptación

Ver la iteración, sección «Criterios de aceptación», con los marcados que se midieron. **Sin marcar** (dependen del desarrollador): `importtime` en el servidor, la revisión del admin, el día 0 y el cierre de la Épica 07.

## Decisiones tomadas

- **P1 a P6** (dichas por el desarrollador, todas las recomendadas; P6 = corregir D7): A, A, A, A, A y la corrección de D7.
- **Orden de los pasos:** la ruta primero entre los cambios visibles (mecánica, 34 líneas ajenas: 26 de pruebas y 8 del script), luego clientes, admin y lo invisible. La suite completa se corrió **una vez tras los bloques B a E juntos** (y otra al final), no al cierre de cada bloque como dice la iteración (dirigidas sí por bloque): cada corrida cuesta unos 16 a 20 minutos y no se podía tocar el código mientras corría. Desviación anotada.
- **Marcado de «Siguiente/Anterior»:** se escribió `&amp;busqueda=` en la plantilla (HTML válido) y las pruebas buscan `&amp;`.
- **Ayuda de pruebas:** `ayudas.ruta_del_detalle` (S3) en vez de `reverse` en cada archivo; el literal `pedidos/<n>/` solo en `test_rutas.py` y en el script diagnóstico (que no puede resolver rutas antes de `django.setup()`).
- **`test_acceso.py`:** `test_cubre_todas_las_rutas_con_pk` deja fuera la redirección (responde 301 y no 404) y el inventario pasa de 41 a 42.

## Pendientes y riesgos

- **Texto propuesto para `AGENTS.md`** (regla 18, idioma del código): en la iteración, sin editar. Lo edita el desarrollador.
- **Hallazgo de proceso:** el hook bloqueó un script de datos (`poblar_e2e.py`) porque toca variables de entorno; no se reintentó por otro camino y los clientes de prueba se crearon con el formulario. La base `manzagrafica_e2e` queda con 6 clientes de más («Ana & Luis 01 a 06»), inventados.
- **El caso `valor_venta = 0` de `estado_pago`** queda fuera de la prueba (propuesta, registro, sección 4).
- **El defecto de `urlencode` de las otras tres listas** sigue sin tocar (propuesta, sección 4); solo la lista de clientes codifica la búsqueda.
- **Día 0:** `despliegue.md`, 3.24. Lo no observado en producción (duplicar, convertir, editar una cotización, registrar un pago y una cotización con decimales) sigue igual; esta vez conviene **esperar la primera operación real**.
- **Al terminar la 07-04 (despliegue y día 0) se cierra la Épica 07** y el trabajo pasa a la 08.

## Commit sugerido

`Épica 7 - Iteración 07-04: ejecuta la deuda técnica menor en local (clientes paginados, pedidos/<n>/, admin de solo lectura, PedidoForm con fields); 1.097 pruebas OK; sin desplegar.`

(184 caracteres, contados con `wc -m`.)
