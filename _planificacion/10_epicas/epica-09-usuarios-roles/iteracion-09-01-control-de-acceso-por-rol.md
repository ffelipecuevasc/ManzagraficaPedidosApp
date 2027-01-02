# Iteración 09-01 · Control de acceso centralizado por rol

- **Épica:** 09 · Usuarios y roles
- **Estado:** En revisión (2027-01-01: día 0 y etapa A hechos, sin desplegar; etapas B y C sin empezar; P3 abierta, bloquea la B). [Bitácora](../../99_bitacora/epica-09-usuarios-roles/bitacora-09-01-etapa-a.md)
- **Subfase del plan:** ninguna (anexo, RDA-014).
- **Depende de:** 04-07, 04-08, Épicas 07, 08 y 15 (RDA-032) y 02-05.
- **RDA relacionadas:** RDA-008, RDA-017, RDA-019, RDA-029, RDA-030, RDA-035.
- **Reglas de negocio:** USR-02, ITM-01, ITM-02, ITM-03, ITM-06, ITM-07, EVT-01, EVT-02, EVT-05.
- **Cambio de esquema:** Clase 1, una migración (`0013`), solo en el segundo despliegue.
- **Respaldo previo al despliegue:** 1: respaldo de rutina. 2: **Sí**, descargado y verificado antes del checkout.
- **Despliegue:** dos. Etiquetas propuestas `v9.1-acceso-por-rol` y `v9.2-precio-operador`.

## Objetivo

Que un operador pueda hacer su trabajo diario sin eliminar registros, sin administrar el catálogo, sin cambiar precios y sin entrar a la base de datos, tanto en la pantalla como en el servidor (RDA-030).

## Decisiones del desarrollador (dichas)

| N.º | Fecha | Decisión |
| :-- | :---- | :------- |
| D1 | 2026-12-31 | La RDA-030 prevalece sobre la definición de la Épica 09 |
| D2 | 2026-12-31 | Al editar, el operador conserva los precios guardados; el catálogo se exige solo a líneas nuevas |
| D3 | 2026-12-31 | Se valida contra el precio que hoy propone la pantalla (con IVA, **también en cotizaciones**), hasta la RDA-029 |
| D4 | 2027-01-01 | El operador guarda $0 solo si el catálogo es $0 o la línea ya estaba. Precio negativo, rechazado. Al superusuario no se le valida |
| D5 | 2027-01-01 | El operador edita pagos y **no** elimina cotizaciones (cierra A-04) |
| D6 | 2027-01-01 | Ruta prohibida: 403 |
| D7 | 2027-01-01 | `index.js` redondea con enteros y el servidor con `Decimal`, mitades hacia arriba |
| D8 | 2027-01-01 | Una iteración, tres etapas con la suite en verde y dos despliegues |
| D9 | 2027-01-01 | El desarrollador crea en el admin la cuenta de operador de pruebas y un cliente de pruebas, tras el despliegue 1. No se entregan cuentas reales antes del despliegue 2 |
| D10 | 2027-01-01 | (P1) La validación del operador rechaza cantidades de 0 o menos. Al superusuario no se le valida y no se toca la regla de «Unitario» de ITM-05 |
| D11 | 2027-01-01 | (P2) Un precio negativo se rechaza aunque ya esté guardado |
| D12 | 2027-01-01 | Textos propuestos (403, falla de CSRF y los dos rechazos), aprobados tal cual |
| D13 | 2027-01-01 | El admin de Django queda como está: a un operador lo lleva a su acceso (302) |

## Quién es operador

Usuario activo con `is_superuser=False`. La aplicación decide solo por `is_superuser` (RDA-017). El operador se crea además con `is_staff=False`.

## Matriz de rutas (43)

«Sesión» es `@login_required`; «SU», solo superusuario. Referencias del 2027-01-01, relativas a `pedidos/`.

| Rutas | Hoy | Con la 09-01 | Dónde | Etapa |
| :---- | :-- | :----------- | :---- | :---- |
| `robots_txt`, `favicon_ico` | Pública | Igual | `views/errores.py:24-36` | — |
| `dashboard` | Sesión | Igual | `views/panel.py:14` | — |
| `crear_pedido`, `editar_pedido` | Sesión | Sesión; operador validado | `views/pedidos.py:58`, `:125` | B |
| `lista_pedidos`, `detalle_pedido`, `cambiar_estado`, `duplicar_pedido` | Sesión | Igual | `views/pedidos.py:246`, `:218`, `:235`, `:281` | — |
| `detalle_pedido_antiguo` | Sesión | Igual | `urls.py:21` | — |
| `trabajo_semanal`, `estadisticas_pedidos`, `estadisticas_pagos` | Sesión | Igual | `views/trabajo_semanal.py:23`, `views/estadisticas.py:9`, `:105` | — |
| `eliminar_pedido` | Sesión | **SU** | `views/pedidos.py:200` | A |
| `lista_clientes`, `crear_cliente`, `editar_cliente`, `api_crear_cliente_rapido` | Sesión | Igual | `views/clientes.py:18-89` | — |
| `eliminar_cliente` | Sesión | **SU** | `views/clientes.py:68` | A |
| `crear_cotizacion`, `editar_cotizacion` | Sesión | Sesión; operador validado | `views/cotizaciones.py:66`, `:119` | B |
| `lista_cotizaciones`, `detalle_cotizacion`, `convertir_a_pedido`, `exportar_cotizacion_pdf` | Sesión | Igual | `views/cotizaciones.py:31`, `:182`, `:197`, `:231` | — |
| `eliminar_cotizacion` | Sesión | **SU** | `views/cotizaciones.py:188` | A |
| `lista_productos`, `detalle_producto` | Sesión | Igual | `views/productos.py:18`, `:93` | — |
| `crear_producto`, `editar_producto`, `eliminar_producto` | Sesión | **SU** | `views/productos.py:46`, `:59`, `:73` | A |
| `api_crear_producto_rapido` | Sesión | **SU**, 403 en JSON | `views/productos.py:99` | A |
| `lista_pagos`, `ingresar_pago_general`, `ingresar_pago`, `detalle_pago`, `editar_pago` | Sesión | Igual | `views/pagos.py:19`, `:36`, `:133`, `:82` | — |
| `eliminar_pago` | Sesión | **SU** | `views/pagos.py:113` | A |
| `respaldar_bd`, `generar_respaldo_bd`, `descargar_respaldo_bd`, `restaurar_bd`, `estadisticas_bd` | SU, redirige | SU, 403 | `views/respaldos.py:49-241` | A |

El admin de Django (`PedidosApp/urls.py:27`) **no cambia**: exige `is_staff` y a un operador lo lleva a su propio acceso (302), no a un 403.

Un anónimo sigue yendo al acceso en todas las rutas no públicas. En las rutas SU, el operador recibe 403 **antes** de buscar el objeto, exista o no.

## Diseño

### Control de acceso (etapa A)

- Un solo decorador `solo_superusuario` en `views/comun.py`, que reemplaza a `es_superusuario` y a los `user_passes_test`. Lanza `PermissionDenied`.
- Orden: `login_required`, `solo_superusuario` y después `require_POST` o `require_safe`.
- La API de producto responde 403 con el contrato de siempre, `{"success": false, "errors": {...}}`; `index.js` ya muestra esos errores, así que no cambia.
- `templates/403.html` y `templates/403_csrf.html` nuevas. Django las usa por su nombre, sin tocar la configuración, y las dos se dibujan **con la petición** (`django/views/csrf.py:70` y `django/views/defaults.py:149`), así que pueden extender `base.html`. No muestran el motivo técnico.

Textos (aprobados el 2027-01-01, D12):

> **No tienes acceso a esta página.** Si necesitas entrar, pídeselo a quien administra el sistema.
>
> **Este formulario venció y no se guardó.** Vuelve atrás, recarga la página y envíalo otra vez.

### Interfaz (etapa A)

| Qué se oculta a un operador | Dónde |
| :-------------------------- | :---- |
| «Nuevo Producto» y todo «Base de Datos» | `templates/partials/_nav.html:97`, `:115-128` |
| Nuevo, editar y eliminar producto | `producto_list.html:12-13`, `:84-87`, `:92-93`; `producto_detail.html:14-15`, `:71-72` |
| Eliminar pedido, pago y cliente | `pedido_list.html:117-118`; `pedido_detail.html:61-62`, `:211-212`; `pago_list.html:63-64`; `cliente_list.html:108-109` |
| Eliminar cotización | `cotizacion_list.html:74-75`; `cotizacion_detail.html:36-37` |
| Creación rápida de producto (botón y panel) | `pedido_form.html:168-175`, `:210-247`; lo equivalente en `cotizacion_form.html` (desde `:161`) |

El candado de precio ya es solo del superusuario (08-10) y la creación rápida de **clientes** se mantiene. `index.js` ya comprueba que los botones existan antes de usarlos (`:888-901`).

### Validación de precio y total (etapa B)

Solo para un operador. Vive en `services/items.py`, por donde ya pasan las cuatro puertas (`_lineas`), y dentro del `transaction.atomic()` que ya abre cada servicio: no se agregan bloques ni `select_for_update` (`test_capas` fija esas fronteras).

**Líneas guardadas.** `items_json` no trae identificador de línea y editar borra y recrea los ítems. Antes de borrar, el servicio lee las líneas guardadas como un conteo de `(producto, cantidad, precio)`.

Cada línea enviada, en este orden:

1. Precio negativo: se rechaza, aunque ya estuviera guardado (D4 y D11).
2. Cantidad 0 o negativa: se rechaza, aunque ya estuviera guardada (D10).
3. Calza con una guardada que quede sin consumir: se acepta **y la consume**.
4. El precio es el `valor_bruto` actual del producto: se acepta. Así, $0 solo entra como línea nueva si el catálogo es $0.
5. Si no, se rechaza todo el envío.

El precio negativo usa el texto de precio. La cantidad de 0 o menos no tiene todavía un texto aprobado (P3).

La comparación de cantidad es por valor (`1` y `1.00` son iguales) y la de precio, sobre el entero que se guardaría. No se calza solo por producto y precio: permitiría subir la cantidad a un precio rebajado. La pantalla no deja cambiar la cantidad de una fila (`index.js:793-800`), así que el envío no cambia.

**Total.** Después de escribir, el servidor suma las líneas que quedaron en el registro, cada una redondeada, y la compara con `valor_venta` o `valor_total`. Así rige igual **con y sin `items_json`** (`services/pedidos.py:103-107`, `services/cotizaciones.py:71-75`). Al crear sin ítems, el total debe ser 0.

**Redondeo (D7).**

- `index.js:605`, `:746` y `:857`: una sola función, `Math.round(Math.round(cantidad * 100) * precio / 100)`.
- Servidor: `Decimal`, `ROUND_HALF_UP`, por línea.
- Caso testigo: 2,05 × $30 da hoy $61 en la pantalla y $62 con el cálculo exacto. Con D7, $62 en las dos.

**Rechazo.** Excepciones propias (subclases de `ValueError`), capturadas antes de `ERRORES_DE_ITEM`, como `DemasiadosDecimales`. No se guarda nada, se registra en `INFO` sin contenido y el formulario vuelve con lo escrito. `crear_cotizacion` y `editar_cotizacion` pasan a recibir el usuario, como parámetro **obligatorio**.

Textos (aprobados el 2027-01-01, D12):

> **No se guardó: el precio de «{producto}» no es el del catálogo.** Quítalo de la lista, agrégalo de nuevo y vuelve a guardar.
>
> **No se guardó: el total no coincide con la suma de los productos.** Revisa la lista y vuelve a guardar.

No se valida al duplicar ni al convertir: el servidor copia desde la base (`services/pedidos.py:146-173`, `services/cotizaciones.py:113-120`).

### Evento de cambio de precio (etapa C)

- Tipo `producto_precio_modificado`, «Precio de producto modificado». El inventario pasa de 16 a 17.
- Se registra cuando `valor_neto` está en `form.changed_data`, en **las dos puertas**: `editar_producto` (`views/productos.py:63-65`) y `ProductoAdmin.save_model` (`admin.py:51`).
- Solo identificadores: entidad `producto`, su número y «Producto #N: precio modificado». Sin precio (EVT-02).
- Crecimiento: una fila por cambio de precio, sin dato de frecuencia; la purga de 365 días ya existe (EVT-04).

## Casos que pueden bloquear a un operador

| Caso | Resultado |
| :--- | :-------- |
| Duplicar («Reabrir») un pedido | No valida; al editarlo después conserva los precios copiados |
| Convertir una cotización | No recibe precios del navegador: no bloquea |
| Producto sin precio en el catálogo | No lo puede agregar (la pantalla lo impide, `index.js:732-737`) |
| Ítem gratis en un producto con precio | No puede. `PENDIENTE_CLIENTE` |
| Cambiar la cantidad de una línea rebajada | Hay que quitarla y agregarla: toma el precio del catálogo |
| El catálogo o la línea guardada cambian con el formulario abierto | Rechazo; se corrige quitando y agregando la línea |
| Pedido con total distinto de la suma | La pantalla recalcula y pasa; el total cambia, como hoy |

## Día 0 de la ejecución (antes de tocar código)

1. Correr la suite y anotar el total de pruebas y el resultado.
2. **Medir cuántas fallan porque `crear_usuario()` es un operador.** Aplicar en el árbol de trabajo un prototipo desechable (el decorador en las rutas SU y la comprobación mínima de precio y total), correr la suite y anotar las fallas **por archivo y causa** (acceso, precio, total, cantidad). Deshacer el prototipo con la herramienta de edición y comprobar con `git status` que no quede nada.
3. Regla para corregirlas: la prueba que no trata de permisos pasa a `crear_superusuario()`; `crear_usuario()` no cambia.
4. (Desarrollador, réplica, solo lectura, solo conteos.) Líneas con precio negativo, líneas con cantidad 0 o negativa y líneas cuyo subtotal cambia con D7, en pedidos y cotizaciones. El agente entrega el script en `scripts/diagnostico/`.
5. Anotar las consultas de crear y editar pedido y cotización, antes. Se espera que suban solo para el operador (leer las líneas guardadas y sumar las que quedan); para el superusuario no cambian.

## Etapas y despliegues

| Etapa | Qué | Despliegue |
| :---- | :-- | :--------- |
| A | Decorador, 403, falla de CSRF, menú, botones y creación rápida. Sin migración | **1** |
| B | Validación de precio y total, y redondeo | **2** |
| C | Evento y migración `0013` | **2** |

Cada etapa escribe primero sus regresiones (que fallan), termina con la suite en verde y queda en su propio commit. Como cambian plantillas (A) y `static/js/` (B), el **desarrollador** corre `python scripts/compilar_css.py` antes de la suite y del commit.

Consulta previa: crear y aplicar la migración `0013` (etapa C).

## Regresiones (fallan antes del cambio)

| N.º | Etapa | Qué comprueba |
| :-- | :---- | :------------ |
| R32 | A | Un operador recibe 403 en crear, editar y eliminar producto y en la API (en JSON); no cambia ninguna fila |
| R33 | A | Un operador recibe 403 al eliminar pedido, pago, cliente y cotización; no cambia ninguna fila ni hay evento |
| R34 | A | Un operador recibe 403 en las cinco rutas de base de datos, sin efecto |
| R35 | A | La falla de CSRF y el 403 muestran las plantillas del proyecto, sin estilos en línea |
| R36 | B | Precio alterado al crear y al editar un pedido: no se guarda nada ni hay evento |
| R37 | B | Lo mismo al crear y editar una cotización |
| R38 | B | Total distinto de la suma, con y sin `items_json`, en pedido y cotización |
| R39 | B | 2,05 × $30: el servidor acepta $62 y rechaza $61; `index.js` usa la cuenta con enteros |
| R40 | C | Cambiar el precio en la vista y en el admin deja un evento sin monto; cambiar otro campo no |

**Pruebas de resguardo** (etapa B): el superusuario guarda cualquier precio y total; el operador conserva un precio guardado aunque el catálogo haya cambiado; no puede subir la cantidad de una línea rebajada ni usar dos veces una guardada; no guarda un precio negativo; guarda $0 con catálogo $0 o línea ya guardada.

## Pruebas que cambian

Lista mínima, vista en el código; el día 0 la completa.

| Etapa | Prueba | Cambio |
| :---- | :----- | :----- |
| A | `test_acceso`: encabezado del módulo y `BaseDeDatosPermisosTests` | De 302 al acceso a 403 |
| A | `test_acceso.PuntosJsonTests.test_con_sesion_crean_y_responden_json` | El operador no crea productos |
| A | `test_acceso.PkInexistenteTests` | En rutas SU, el operador recibe 403 y no 404: probar con superusuario |
| A | `test_respaldos_descarga` (C5 y C17, desde `:505`) | De 302 a 403 |
| A | `test_plantillas_y_estaticos` (lista de plantillas globales, `:57`) | Suma las dos páginas 403 |
| B | `test_candado_de_precio…test_c2_el_servidor_acepta_otro_precio_de_un_usuario_comun` | El operador es rechazado |
| B | `test_candado_de_precio…test_c3_un_item_gratis_se_guarda` | El operador guarda $0 con catálogo $0 y no con catálogo mayor; el superusuario, en los dos |
| B | `test_pedidos…test_el_precio_lo_envia_el_navegador` | Vale para el superusuario; el comentario, desactualizado, se corrige |
| B | `test_servicios_cotizaciones` | Los servicios reciben el usuario |

`test_acceso.InventarioRutasTests` no cambia: siguen siendo 43 rutas.

## Criterios de aceptación

### Etapa A

- [x] R32 a R35 fallaban antes y pasan después.
- [x] Una prueba recorre la matriz: el operador recibe 403 en las 13 rutas SU (3 de producto y su API, 4 eliminaciones y 5 de base de datos) y el superusuario sigue entrando.
- [x] Con un operador no aparece ninguno de los elementos de la tabla de interfaz; con un superusuario aparecen todos.
- [x] Recorrido a 360 y 1280 px, claro y oscuro, de las dos páginas 403, el menú y los formularios sin creación rápida.
- [x] Suite en `OK`, `check` sin errores y `makemigrations --check --dry-run` sin cambios.

### Etapa B

- [ ] R36 a R39 y las pruebas de resguardo pasan.
- [ ] Un envío armado a mano de un operador con precio o total alterado no cambia ninguna fila.
- [ ] En el navegador, un operador crea y edita un pedido y una cotización sin rechazos, incluido el caso 2,05 × $30.
- [ ] Quedan anotadas las consultas antes y después, para operador y superusuario.
- [ ] Suite en `OK`, `check` sin errores y `makemigrations --check --dry-run` sin cambios.

### Etapa C

- [ ] R40 pasa.
- [ ] La salida de `sqlmigrate` está en la bitácora y no tiene SQL de tabla.
- [ ] Suite en `OK` y `makemigrations --check --dry-run` sin cambios.

## Migración

Solo la `0013`: `AlterField` de las `choices` de `RegistroEvento.tipo`.

```bash
python manage.py sqlmigrate pedidos 0013
```

Salida esperada: solo comentarios, con `(no-op)`. Si aparece un `ALTER` u otra sentencia, **no es Clase 1: detenerse** (`AGENTS.md`, sección 11).

## Despliegue y vuelta atrás

Los pasos se escriben en [`despliegue.md`](../../../docs/operacion/despliegue.md), secciones 3.47 y 3.48, al preparar cada uno. En el servidor los estáticos llevan manifiesto (`PedidosApp/settings.py:262`): si cambia algo en `static/`, **sin `collectstatic` no se ve**.

**Despliegue 1** (`v9.1-acceso-por-rol`): lista previa, respaldo de rutina, traer la etiqueta, `collectstatic`, Reload.

- Día 0: el superusuario ve el mismo menú y sus botones. Con la cuenta de pruebas (D9): menú sin «Base de Datos», 403 al escribir una ruta SU y formulario vencido con la página nueva (abrir el acceso en dos pestañas, entrar en una y enviar la otra; cerrar la sesión no basta, porque el token CSRF cambia al iniciarla, corregido el 2027-01-01).
- **Vuelta atrás:** `git checkout v14.7-cantidad-dos-decimales`, `collectstatic` y Reload. **Además, desactivar la cuenta de pruebas**: con el código anterior puede hacer todo salvo la base de datos.

**Despliegue 2** (`v9.2-precio-operador`): lista previa, **respaldo descargado y verificado**, traer la etiqueta, `showmigrations`, `migrate`, `collectstatic` (cambia `index.js`), Reload.

- Día 0: con la cuenta de pruebas, crear un pedido a precio de catálogo para el cliente de pruebas; el superusuario lo elimina. Para el evento, crear un producto de prueba, cambiarle el precio, verlo en el admin y eliminarlo. **No tocar precios reales.**
- **Vuelta atrás:** `git checkout v9.1-acceso-por-rol`, `collectstatic` y Reload. La `0013` queda anotada y no se revierte: no cambió ninguna tabla. Desactivar la cuenta de pruebas.

Las cuentas reales se entregan solo después del despliegue 2 (D9).

## Fuera de alcance

- Módulo de usuarios (09-02 y 09-03) y el admin de Django.
- Precio neto en cotizaciones y reabrir con precio de catálogo (RDA-029, Épica 14).
- El cotizador (RDA-031) e ITM-05.
- Validar precios o totales al superusuario, y corregir datos guardados.

## Datos requeridos del cliente

- `PENDIENTE_CLIENTE`, sin bloquear: ¿un operador debe poder agregar un ítem gratis desde la pantalla? Hoy no puede: el precio está cerrado.

## Preguntas abiertas (`PENDIENTE_DESARROLLADOR`)

| # | Pregunta | Recomendación |
| :- | :------- | :------------ |
| P3 | Texto del rechazo cuando la cantidad es 0 o menos (etapa B) | «**No se guardó: la cantidad de «{producto}» debe ser mayor que 0.** Quítalo de la lista, agrégalo de nuevo y vuelve a guardar.» |

P1 y P2 se resolvieron el 2027-01-01 (D10 y D11).
