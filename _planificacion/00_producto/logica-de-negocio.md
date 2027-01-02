# Lógica de negocio · Manza Gráfica App

> **v1 · 2026-12-07 · incorporado a `_planificacion/00_producto/`, con la RDA-029 y la RDA-030 aceptadas el 2026-12-07.** Consolida el borrador v0 del 2026-11-20 con las decisiones del dueño (dichas por el desarrollador, 2026-12-07) y con una lectura del código en `main` = `1af6e66` (2026-12-07 12:25). Las referencias `archivo:línea` valen para ese commit y se vuelven a verificar al cerrar cada iteración, porque cualquier cambio en `views.py`, `models.py` o `forms.py` mueve líneas. **Aviso: las referencias a `views.py:NNN` quedarán desactualizadas cuando se despliegue la 07-01**, que reparte las vistas en el paquete `pedidos/views/` (hoy ejecutada en local, `En revisión`, ~~sin commit ni despliegue~~ **(2026-12-15)** con los commits `a1ae18c` y `960a7f8` en `origin/main` [dicho], sin etiqueta ni despliegue); al cerrarla hay que reapuntarlas al módulo que corresponda. **(2026-12-16, tras cerrar la 07-02) Hecho:** las referencias a `views.py:NNN` se reapuntaron al módulo y la función actuales (`views/`, `services/` y `selectors/`), **sin números de línea**, comprobadas con búsquedas en el código; las de ~~`models.py`, ~~`forms.py`, `utils.py`, `mantencion.py` y las plantillas siguen valiendo para `1af6e66` y no se volvieron a verificar. **(2026-12-16, tras la 07-03) Hecho:** las citas `models.py:NNN` de este documento se reapuntaron al módulo y la clase actuales (`models/<módulo>.py::<Clase>.<campo o método>`, en `pedidos/models/`), **sin números de línea**, comprobadas una por una con una búsqueda en el código nuevo. Las citas `models.py:NNN` de iteraciones, bitácoras, evidencias y auditorías son históricas y se refieren al archivo único anterior a la `v7.4`: no se reescriben. **Las pruebas no se ejecutaron** para este documento.

> **v1.1 · 2026-12-13 · cotizador por medidas (RDA-031).** Respuestas del dueño sobre su HTML «Manza Gráfica · Cotizador» y decisiones del desarrollador del mismo día, dichas por él. Solo se **agregan** reglas (COT-08 a COT-12; iteración **10-03**, redactada el mismo día), notas en BD-01, PED-03, ITM-03 y PRC-01, filas en las secciones 12 y 15, los abiertos A-10 a A-12 y la sección 16 b; la frase de BD-01 en «Cómo se lee» suma la excepción de la RDA-031. **Nada de lo anterior se borra.** Las referencias `archivo:línea` no se volvieron a verificar: siguen valiendo para `1af6e66`.

> **v1.2 · 2026-12-15 · Épica 15 «Diseño visual» (RDA-032).** Cambia el **destino** de TAB-03 (zona «Por Agendar»): de la Épica 10 a la iteración **15-06**. Se registra su nombre y su color, aprobados el 2026-12-07. Notas en PED-08 y TAB-06 y una fila en la sección 12. Ninguna otra regla cambia.

> **v1.3 · 2026-12-24 · A-12 resuelto (decisión del desarrollador, dicha por él).** En los pedidos **se mantiene** el aviso del 15 %; lo del cotizador es aparte. Solo se agregan notas en ITM-03, COT-11, A-12 y la sección 12. **Nada de lo anterior se borra.** La iteración **08-10** quedó redactada, sin ejecutar. **Después, el mismo día:** implementada en código, sin desplegar; se anotan en ITM-03 y A-01 las respuestas del dueño.

> **v1.4 · 2026-12-28 · TAB-03 implementada (15-06).** La zona «Por Agendar» está en código, en local y sin desplegar. Cambian el estado y las referencias de TAB-03 y su fila de la sección 12. Los pedidos sin fecha **siguen contando** en el nivel de presión (D1 = A, decidido por el desarrollador, dicho). Ninguna otra regla cambia.

> **v1.5 · 2026-12-28 · TAB-03 en producción (15-06).** La zona «Por Agendar» se desplegó como `v15.6-por-agendar`; lo que la nota v1.4 daba como sin desplegar queda cerrado. Ninguna regla cambia.

> **v1.6 · 2026-12-30 · cierre visual de la Épica 15 (15-10).** Cambios de presentación, en local y sin desplegar; **ninguna regla cambia.** En pantalla, el estado de pago `PAGADO` se lee «Pagado» y lo que falta por cobrar, «Saldo pendiente»; la lista de método de pago con abono 0 sigue deshabilitada, ahora legible (no adelanta PAG-07). Se vio que el alta rápida de producto acepta un precio negativo: es parte de PRC-01, pendiente en la Épica 14.

> **v1.7 · 2026-12-31 · 14-08 (AUD-05-039).** Regla nueva **ITM-07** (cantidad con hasta dos decimales), implementada en código y **sin desplegar**. Ninguna otra regla cambia; la pantalla de edición pasa a redondear cada línea como al agregar (ITM-06). Nada se borra.

> **v1.8 · 2026-12-31 · cierre de la 14-08.** ITM-07 está en producción (`v14.7-cantidad-dos-decimales`) y pasa a «Confirmado · cliente»: el máximo de dos decimales lo respondió el dueño (dicho por el desarrollador). Donde la v1.7 dice «sin desplegar», ya no rige.

> **v1.9 · 2027-01-01 · redacción de la 09-01.** USR-02: el operador edita pagos y no elimina cotizaciones (A-04 resuelto). ITM-02: precisiones sobre precios guardados, $0, negativos y redondeo. A-01: resuelto **solo para el operador**. Nada está implementado todavía y nada se borra.

## Para qué sirve este documento

Aquí están las reglas de negocio de la aplicación y el porqué de cada una, en un solo lugar, para que **ningún agente de IA ni ninguna persona las cambie por no conocerlas**. También sirve de base para conversar con el dueño.

Hay cosas que en el código parecen errores y no lo son (un pedido de $0 que aparece pagado al 100 %). Y hay otras que el dueño ya decidió cambiar, pero que el código todavía no cumple. Este documento separa los dos casos con dos ejes: de dónde sale la regla (**nivel**) y si el código ya la cumple (**estado**).

**Regla para agentes:** si tu tarea toca una regla de este documento, léela antes. Si la tarea la contradice, **detente y pregunta** (`AGENTS.md`, sección 11). No cambies una regla marcada «Confirmado» sin una decisión nueva, registrada en `registro-pendientes.md` o en una RDA. Una regla en estado **Pendiente** ya tiene destino: **no la «arregles» por tu cuenta**, porque su iteración fija el orden, las pruebas y el despliegue.

## Cómo se lee

Cada regla tiene un código (por ejemplo, `PED-03`), un **nivel**, un **estado en el código** y, si está pendiente, un **destino**.

**Nivel: de dónde sale la regla**

| Nivel | Significado |
| :---- | :---------- |
| **Confirmado · cliente** | Lo decidió el dueño. Se indica la fecha. **Todas sus respuestas llegaron a través del desarrollador**; el asistente nunca habló con el dueño. Fuentes: respuestas 1 a 13 y a a f del 2026-11-18 (`registro-pendientes.md`, sección 2; `bitacora-04-replanificacion.md`, secciones 5 y 11) y la revisión regla por regla del **2026-12-07** (tandas 1 a 6, dichas por el desarrollador en el chat). |
| **Confirmado · desarrollador** | Lo decidió el desarrollador, en una RDA o en una decisión fechada. **No es una confirmación del dueño.** |
| **Observado en el código** | Es lo que el código hace hoy. Nadie confirmó que sea la regla correcta. Cambiarlo es cambiar el comportamiento: hay que preguntar antes. |
| **Inferido / `PENDIENTE_CLIENTE`** | Sale de leer el código o de una suposición razonable. **No se usa como regla** hasta que se confirme. |

**Estado en el código**

| Estado | Significado |
| :----- | :---------- |
| **Implementada** | El código cumple la regla. |
| **Pendiente** | La regla está confirmada, pero el código todavía hace otra cosa. Se indica la épica de destino. |
| **Sin decidir** | No hay regla confirmada; el código hace algo. |

**Principio de esquema (BD-01).** Mientras no se diga otra cosa, las reglas nuevas **no tocan los modelos**: las obligaciones se aplican en el formulario y en la vista (servidor), nunca como restricción de columna. La única excepción autorizada el 2026-12-07 es el tipo de evento nuevo de EVT-05 (Clase 1, sin `ALTER`). **(2026-12-13) Segunda excepción, RDA-031:** el cotizador por medidas agrega **columnas nulas** (Clase 2, sin tabla nueva): `Cotizacion.descuento_pct` y las medidas (`ancho_cm`, `alto_cm`, `unidades`) en `ItemCotizacion` e `ItemPedido`. No hay otras.

---

## 0. Reglas transversales

**GEN-01 · Los montos son enteros en pesos chilenos.** Confirmado · desarrollador (`AGENTS.md` 8.13) · Implementada.
- **Qué:** `valor_venta`, `monto`, `valor_neto`, `iva`, `valor_bruto`, `precio_unitario` y `valor_total` son enteros: `models/pedidos.py::Pedido.valor_venta` (`PositiveIntegerField`), `models/pagos.py::Pago.monto` (también positivo), `models/productos.py::Producto.valor_neto`, `models/productos.py::Producto.iva`, `models/productos.py::Producto.valor_bruto`, `models/cotizaciones.py::Cotizacion.valor_total`, `models/pedidos.py::ItemPedido.precio_unitario` y `models/cotizaciones.py::ItemCotizacion.precio_unitario`. Sin centavos.
- **Por qué:** el peso chileno no usa centavos y los decimales con `float` producen diferencias de un peso.
- **Resuelto en la `v7.3-cantidades-decimal` (2026-12-16):** las cantidades se convierten con `Decimal` en `services/items.py::a_decimal`, que usan `crear_items_de_pedido` y `crear_items_de_cotizacion` (AUD-02-015, regla 8.13). Las dos lecturas con `float(item.cantidad)` que arman el JSON de las pantallas de edición se quedan (`views/pedidos.py::editar_pedido` y `views/cotizaciones.py::editar_cotizacion`). ~~**Abierto:** las cantidades se convierten con `float()` al guardar (`views.py:251`, `:352`, `:923`, `:976`), aunque la regla 8.13 pide `Decimal`.~~ Es deuda técnica, no regla de negocio (ver ITM-05).

**GEN-02 · El IVA es el 19 % del neto, redondeado al peso.** Confirmado · desarrollador (`AGENTS.md` 8.13) · Implementada.
- **Qué:** `Producto.save()` calcula `iva = int(round(valor_neto * 0.19))` y `valor_bruto = valor_neto + iva` (`models/productos.py::Producto.save`).
- **Detalle:** `round` de Python redondea las mitades al número par; la diferencia con el redondeo comercial es de a lo más $1 y se aceptó (decisión D1 de la 02-02). Pruebas: `test_dinero.IvaProductoTests`.
- **No cambiar sin consultar:** la tasa y el método de redondeo. La política de neto, IVA y bruto entre producto, cotización y pedido es el tema de la **RDA-029** (Aceptada el 2026-12-07).

**GEN-03 · «Hoy» es el día de Chile.** Confirmado · desarrollador (`AGENTS.md` 8.6) · **Implementada (06-01).**
- **Qué:** la base guarda en UTC y la zona es `America/Santiago` (`settings.py:243`, `:247`). «Hoy» sale de `timezone.localdate()` (el panel, de `timezone.localtime()`): `views/panel.py::dashboard`, `views/estadisticas.py::estadisticas_pedidos` y `::estadisticas_pagos`, `views/trabajo_semanal.py::trabajo_semanal`, `views/cotizaciones.py::crear_cotizacion` y `models/cotizaciones.py::Cotizacion.esta_vencida`. Los límites de un día o de un mes los dan `utils.py:454-473`, sin `__date` ni `TruncMonth` (comentario en `selectors/estadisticas.py::pedidos_por_mes`).
- **No cambiar sin consultar:** volver a `timezone.now().date()` o a `__date` reintroduce el desfase de 21:00 a 24:00 de Chile (horario de verano). Regresiones R8 y R9 (`test_regresiones`, `test_fechas_locales`).

**GEN-04 · Todo o nada en las escrituras compuestas.** Confirmado · desarrollador (RDA-019, `AGENTS.md` 8.3) · Implementada.
- **Qué:** un pedido con sus ítems y su abono, una cotización con sus ítems, una conversión, un pago con el estado financiero y reabrir un pedido se guardan en un solo `transaction.atomic()`. Si algo falla, no queda nada a medias (por ejemplo, `services/pedidos.py::crear_pedido` y `services/cotizaciones.py::convertir_cotizacion`).
- **Pruebas:** `test_fronteras_transaccionales`, `test_regresiones.ItemsTodoONadaTests`, `test_duplicar_items.AtomicidadTests`, `test_eliminar_pedido.AtomicidadTests`.

**GEN-05 · Un envío repetido no crea un duplicado.** Confirmado · desarrollador (03-04, decisión 5-A; AUD-04-001) · Implementada en crear pedido, crear cotización e ingresar pago.
- **Qué:** cada formulario de creación lleva un token de un solo uso en la sesión (`envio_unico.py`); el segundo envío termina en el registro ya creado.
- **Abierto:** «Reabrir pedido» no usa el token (AUD-05-017, Baja, Épica 14). La protección funciona con un solo worker; con varios haría falta una restricción en la base.

**GEN-06 · Los mensajes al usuario no muestran detalles técnicos.** Confirmado · desarrollador (RDA-013, contrato de error 03-04) · Implementada.
- **Qué:** el mensaje explica qué pasó y qué hacer, sin identificadores ni `str(e)`. La traza queda en `server.log`. Si falla un ítem, el formulario vuelve con lo escrito (`views/comun.py::TEXTO_ITEM_FALLIDO`; las causas que se atienden, `services/items.py::ERRORES_DE_ITEM`).

**GEN-07 · Las reglas obligatorias se validan en el servidor, no solo en la pantalla.** Confirmado · cliente (2026-12-07: «precio obligatorio… a nivel frontend como la fecha de entrega», aclarado: es la validación del formulario de Django) · Pendiente por regla.
- **Qué:** cuando decimos «obligatorio» o «mínimo» (fecha de entrega, precio del producto, método de pago, monto mínimo), la comprobación vive en el formulario o la vista de Django. El navegador solo ayuda (atributo `min`, aviso en pantalla). Sin tocar el modelo (BD-01).
- **Por qué:** la pantalla se puede saltar; el servidor, no. Es el patrón que ya usa `ReabrirPedidoForm` (`forms.py:226-242`).

---

## 1. Pedidos

**PED-01 · Qué se pide al crear un pedido.** Observado en el código · Implementada (con PED-02 pendiente).
- **Qué:** cliente, resumen, detalles, imagen de referencia opcional, fecha de entrega, valor de venta (calculado) y abono inicial opcional (`forms.py:90-116`, `Meta.exclude` en `:102`). El servidor fija estado `PENDIENTE`, estado financiero, autor y fecha de solicitud (el autor y el estado financiero, en `services/pedidos.py::crear_pedido`; el estado y la fecha, por defecto del modelo, `models/pedidos.py::Pedido.fecha_solicitud` y `models/pedidos.py::Pedido.estado`).
- **Pruebas:** `test_pedidos.CrearPedidoTests`.

**PED-02 · La fecha de entrega es obligatoria, empieza vacía y debe ser desde mañana.** Confirmado · cliente (respuestas 8 y f del 2026-11-18; precisado el 2026-12-07) · **Pendiente: Épica 14.**
- **Qué decidió el dueño:**
  - **Crear:** obligatoria, **sin valor por defecto** (el campo nace vacío), no se guarda vacía y debe ser **desde mañana** en hora de Chile: no se acepta hoy ni una fecha pasada.
  - **Reabrir:** igual. **Ya implementada** (`forms.py:226-242`, 14-02).
  - **Convertir una cotización:** igual. El campo nace vacío (se quita la fecha sugerida a 7 días) y la cotización **no se puede convertir con la fecha vacía** (COT-05).
  - **Editar:** la fecha es **siempre obligatoria**, también en un pedido antiguo que no la tiene. «Desde mañana» **solo rige si se cambia la fecha** (si no, un pedido atrasado no se podría editar).
- **Hoy:** el campo admite vacío (`models/pedidos.py::Pedido.fecha_entrega`, `blank=True, null=True`); el validador `FechaDesdeMananaValidator` existe pero solo lo usa «Reabrir» (`forms.py:210-224`); `ConversionCotizacionForm` exige fecha sin mínimo (`forms.py:181-187`) y la vista sugiere hoy + 7 (`views/cotizaciones.py::convertir_a_pedido`).
- **Cómo:** en el formulario (GEN-07), **sin** volver obligatoria la columna (sería Clase 3, prohibida). Los pedidos antiguos sin fecha siguen existiendo hasta que alguien los edite; mientras, se muestran en la zona nueva del tablero (TAB-03).
- **Aviso:** el docstring de `forms.py:213` dice que aplicar el validador al crear, editar o convertir es «trabajo de la Épica 10». Esta decisión lo trae a la **Épica 14** (RDA-024: acotado, un despliegue, sin rediseño). Alinear ese texto al redactar la iteración.

**PED-03 · El valor de venta siempre es la suma de los ítems; el precio de cada ítem lo edita solo un superusuario.** Confirmado · cliente (2026-12-07) · **Implementada en la pantalla; el servidor no la verifica.**
- **Qué:** la pantalla suma los subtotales y los escribe en «Valor Total», de solo lectura (`index.js:624`; `pedido_form.html:367`). **El total nunca se edita a mano.** Un descuento se hace bajando el precio de un ítem, y eso solo lo puede hacer un superusuario (ITM-02).
- **Qué hace el servidor hoy:** guarda el valor que llega y no lo compara con la suma (AUD-02-014). Regla acordada: **para el superusuario no se verifica** (decisión de que el servidor siga confiando); **para el operador el servidor sí valida** que cada precio sea el del catálogo y que el total sea la suma (ITM-02, Épica 09).
- **Cambia respecto del borrador v0:** la respuesta 4 del 2026-11-18 («poder dejar el valor distinto de la suma») quedó **aclarada**: no es una función que se quiera. Al reabrir un pedido el total también se recalcula (PED-06).
- **(2026-12-13, RDA-031) Descuento global de la cotización:** las **cotizaciones** tienen además un descuento global (COT-10). Al convertir, ese descuento **se reparte en el precio de cada ítem**, así que el pedido sigue siendo la suma de sus ítems y **esta regla no cambia**. En los pedidos, C-05 sigue igual: el descuento se hace con el precio del ítem.
- **Pruebas actuales:** `test_dinero.SubtotalItemsTests.test_valor_venta_distinto_de_la_suma_de_items_se_acepta` fija el comportamiento viejo del servidor. **No la borres ni la cambies sin consultar:** cuando se implemente la validación del operador, esa prueba debe seguir cubriendo al superusuario.

**PED-04 · Editar un pedido reemplaza todos sus ítems y no registra abonos.** Observado en el código + 14-06 · Implementada.
- **Qué:** al guardar, si llegan ítems se borran los anteriores y se crean los nuevos en una sola transacción; si no llegan, se conservan (`services/pedidos.py::editar_pedido`, con el borrón de los ítems dentro del mismo servicio). Después se recalcula el estado financiero. **La edición no tiene abono inicial:** `PedidoEdicionForm` lo quita (`forms.py:140-150`) y, si un envío viejo lo trae, `editar_pedido` lo rechaza con un aviso y no guarda nada (14-06). Los pagos se registran en «Ingresar pago» (PAG-02).
- **Pruebas:** `test_pedidos.EditarPedidoTests`, `test_abono_edicion`, `test_fronteras_transaccionales.EditarPedidoItemFallidoTests`.

**PED-05 · Eliminar un pedido borra también sus pagos y sus ítems.** Confirmado · cliente (respuesta 1, 2026-11-18) · Implementada (04-10).
- **Qué:** `Pago.pedido` e `ItemPedido.pedido` están en `CASCADE` (`models/pagos.py::Pago.pedido` y `models/pedidos.py::ItemPedido.pedido`). Si hay pagos, la pantalla muestra cuántos y cuánto suman y exige escribir `ELIMINAR` (`services/pedidos.py::eliminar_pedido`, que hace la comprobación; la pantalla es `views/pedidos.py::eliminar_pedido`). El evento guarda la cantidad de pagos, nunca el monto.
- **Quién:** hoy cualquier usuario con sesión. **El operador no podrá eliminar pedidos** (USR-02, Épica 09).
- **No cambiar sin consultar:** no pases `Pago.pedido` a `PROTECT` ni agregues un «anular» en lugar de borrar.
- **Pruebas:** `test_eliminar_pedido`.

**PED-06 · Reabrir un pedido.** Confirmado · cliente (respuestas 2 y f; **cambia el 2026-12-07**) · Implementada en lo esencial; **el precio cambia: Pendiente, Épica 14.**
- **Qué hace hoy (`v14.2-duplicar-items`):** crea un pedido nuevo con el mismo cliente, resumen, detalles e imagen (misma ruta, el archivo no se copia). Copia los ítems **con el precio histórico** y conserva el `valor_venta` del original. **No copia los pagos.** Nace `PENDIENTE`, con autor quien lo reabre y fecha de entrega pedida en una página intermedia (`views/pedidos.py::duplicar_pedido` y `services/pedidos.py::duplicar_pedido`; `forms.py:226-242`).
- **Qué decidió el dueño el 2026-12-07:**
  - El pedido reabierto usa el **precio actual del catálogo** (no el histórico) y su **total se recalcula en el servidor** con esos precios.
  - El botón «Reabrir» **solo aparece en un pedido `TERMINADO`** (ya es así: `pedido_detail.html:88-93`).
- **Por qué importa:** esto **revierte la decisión D1 A de la 14-02** («precio histórico»). Va con la RDA-029 y una nota en el registro; no se arregla suelto.
- **Hoy el servidor acepta reabrir un pedido en cualquier estado** (ni `views/pedidos.py::duplicar_pedido` ni `services/pedidos.py::duplicar_pedido` revisan el estado). Si debe exigir `TERMINADO` también en el servidor: ver «Abiertos» (A-03).
- **Pruebas:** `test_duplicar_items`, `test_pedidos.DuplicarPedidoTests`. Varias fijan el precio histórico y deberán actualizarse con la iteración.

**PED-07 · Estados operativos del pedido: Pendiente, En proceso y Terminado (= entregado).** Confirmado · cliente (2026-12-07) · Implementada; el flujo se mejorará más adelante.
- **Qué:** el negocio usa tres estados. **«Terminado» significa que el pedido ya se entregó.** El modelo conserva además `ENTREGADO` (`models/pedidos.py::Pedido.ESTADO_CHOICES`), pero **no se usa**: la pantalla no ofrece botón para llegar a él (`pedido_detail.html:43-93`). Solo el admin de Django lo permite (`admin.py:15-21`, `list_editable`).
- **Qué hace el servidor:** acepta cualquier transición, incluso retroceder o saltar, y solo por POST; un estado inexistente no cambia nada (`services/pedidos.py::cambiar_estado_pedido`, que llama la vista del mismo nombre). Cambiar el estado nunca toca el estado financiero.
- **Por qué no se quita `ENTREGADO`:** eliminar una opción de un campo es cambio de esquema Clase 3 si hay datos, y no aporta.
- **Pendiente sin épica:** «mejorar luego» el flujo de estados (por ejemplo, separar «Terminado» de «Entregado»). Es una propuesta fuera de alcance (registro, sección 4); no se mezcla con otras iteraciones.
- **Pruebas:** `test_pedidos.CambiarEstadoTests`, `test_mutaciones_post.CambiarEstadoPostTests`.

**PED-08 · Prioridad del pedido.** Confirmado · cliente (2026-12-07) · **Pendiente: Épica 10** (con TAB-06; la zona «Por Agendar», TAB-03, pasó a la 15-06 el 2026-12-15, RDA-032).
- **Qué decidió el dueño:** un pedido se puede marcar como **prioritario**. En el formulario hay un elemento llamativo **al inicio del paso 3** (donde se agregan los productos) que pregunta con una casilla si el pedido es prioritario.
- **Cómo, sin tocar el modelo:** `Pedido.prioridad` ya existe (`models/pedidos.py::Pedido.prioridad`, entero, por defecto 1) y hoy nadie lo usa. Convención: **1 = normal, 2 = prioritario, 3 = sin uso**. La casilla es un campo virtual del formulario (como `abono_inicial`) que escribe 1 o 2.
- **Antes de implementar:** contar en la réplica (solo lectura) que todos los pedidos actuales están en 1.
- **No cambiar sin consultar:** eliminar la columna sería Clase 3 (prohibida).

---

## 2. Ítems y precios

**ITM-01 · El ítem guarda el precio del momento de la venta.** Observado en el código · Implementada.
- **Qué:** `ItemPedido.precio_unitario` e `ItemCotizacion.precio_unitario` guardan el precio con que se vendió o cotizó (`models/pedidos.py::ItemPedido.precio_unitario` y `models/cotizaciones.py::ItemCotizacion.precio_unitario`). Si el catálogo cambia, los pedidos y cotizaciones anteriores no cambian. (La excepción es reabrir, PED-06, que ahora usa el catálogo vigente.)
- **Pruebas:** `test_pedidos.CrearPedidoTests.test_precio_del_item_queda_congelado`.

**ITM-02 · Solo un superusuario edita el precio de un ítem; al operador el servidor se lo impide.** Confirmado · cliente (2026-12-07) · **Pendiente: Épica 09** (09-01, control de acceso centralizado).
- **Qué decidió el dueño:** el precio de cada ítem lo puede cambiar **solo un superusuario**. Esto **reemplaza** la respuesta d del 2026-11-18 («cualquier usuario edita precios»).
- **Cómo se hace cumplir:** en la pantalla (campo bloqueado, ITM-03) **y en el servidor**, sin tocar los modelos. Para un **operador**, el servidor valida que cada `precio_unitario` sea el del catálogo y que el total sea la suma de los ítems; si no, rechaza y vuelve a mostrar el formulario. Para un superusuario el servidor no verifica nada.
- **Hoy:** `crear_pedido`, `editar_pedido`, `crear_cotizacion` y `editar_cotizacion` guardan el precio que llega en `items_json` sin compararlo con el catálogo (`services/items.py::_lineas`, que usan `crear_items_de_pedido` y `crear_items_de_cotizacion`). Con un solo usuario (superusuario) no hay diferencia práctica.
- **Atención:** validar el total exige que el servidor y `index.js` redondeen igual (ITM-06): redondeo por línea y total = suma de las líneas.
- **No cambiar sin consultar:** no aplicar esta validación al superusuario ni «recalcular» sus precios.
- **Prueba que deberá cambiar:** `test_pedidos.CrearPedidoTests.test_el_precio_lo_envia_el_navegador` (hoy fija que el servidor acepta cualquier precio).
- **(2026-12-31, desarrollador, dicho) Precios guardados:** al editar, el operador conserva los precios ya guardados; el catálogo se exige solo a las líneas nuevas. Mientras no se implemente la RDA-029, el precio de catálogo es el que propone la pantalla, **con IVA, también en cotizaciones**.
- **(2027-01-01, desarrollador, dicho) Cantidad y negativo guardado:** la validación del operador rechaza cantidades de 0 o menos, y un precio negativo aunque ya esté guardado. Al superusuario no se le valida y la regla de «Unitario» (ITM-05) no se toca. Se implementa en la etapa B de la 09-01.
- **(2027-01-01, desarrollador, dicho) $0, negativos y redondeo:** el operador guarda $0 solo si el catálogo es $0 o la línea ya estaba; un precio negativo se rechaza; al superusuario no se le valida. La pantalla redondea cada línea con enteros y el servidor con `Decimal`, mitades hacia arriba (ITM-06). `PENDIENTE_CLIENTE`, sin bloquear: si el operador debe poder agregar un ítem gratis desde la pantalla. Diseño en la [09-01](../10_epicas/epica-09-usuarios-roles/iteracion-09-01-control-de-acceso-por-rol.md), sin implementar.

**ITM-03 · Candado de precio y aviso de descuento sobre el 15 %.** Confirmado · cliente (2026-11-18 y 2026-12-07) · **Implementada (08-10, `v8.10-candado-de-precio`, 2026-12-24; RDA-035).** ~~Pendiente: Épica 08, con RDA.~~
- **Qué:** el precio del ítem viene **bloqueado** y una casilla lo habilita (solo para superusuarios, ITM-02). Si el precio queda **más de 15 % bajo el precio del catálogo**, la pantalla avisa.
- **Base del 15 %:** el «precio original» es el del catálogo. Como el neto y el bruto difieren en un factor constante (1,19), el porcentaje de descuento es el mismo en ambas bases salvo $1 de redondeo; se compara en la misma base que muestra la pantalla (bruto en pedidos, neto en cotizaciones, ITM-04). *Inferido; confirmar al redactar la iteración.*
- **El candado es solo de interfaz;** la garantía es la validación del servidor para el operador (ITM-02).
- **(2026-12-13) En el cotizador** el aviso pasa a ser un **dato informativo** con color propio, comparado contra el **precio base** del catálogo (COT-11). Si eso reemplaza también el aviso de los pedidos ~~está abierto (A-12)~~ se preguntó en A-12.
- **(2026-12-24, desarrollador, dicho) A-12 resuelto:** en los **pedidos se mantiene el aviso** cuando el precio queda más de 15 % bajo el precio del catálogo; el dato del cotizador no lo reemplaza. Iteración **08-10**, antes de la 08-09, con la RDA-035 ~~(en borrador)~~ (aceptada el 2026-12-24).
- **(2026-12-24) Implementado en la 08-10 y desplegado el mismo día** ~~(en código, sin desplegar)~~. Candado en pedidos y cotizaciones; **aviso solo en pedidos**, comparado en bruto contra el catálogo de hoy, con `precio × 100 < catálogo × 85`. Confirmado · cliente (2026-12-24, por medio del desarrollador): con un catálogo que subió **también** quiere el aviso; **no** lo necesita en cotizaciones; el candado **queda abierto** mientras arma el pedido; sobre $10.000 avisa desde $8.499, y con $8.500 justos no.
- **(2026-12-24) Un ítem gratis es legítimo** y se anota con **$0** (cliente, por medio del desarrollador). La validación del servidor que venga **debe aceptar 0** (ITM-02, A-01).

**ITM-04 · Precio que propone la pantalla: bruto en pedidos, neto en cotizaciones.** Confirmado · cliente (2026-12-07) · **Pendiente: Épica 14, con RDA-029.**
- **Qué decidió el dueño:** en los **pedidos** los ítems se cargan con el precio **bruto** (con IVA incluido); en las **cotizaciones** se cargan con el precio **neto**, y el PDF muestra neto, IVA y bruto (COT-02).
- **Hoy:** ambos formularios cargan `valor_bruto` (`pedido_form.html:150`, `cotizacion_form.html:145`), y el producto creado al vuelo devuelve el bruto (`views/productos.py::api_crear_producto_rapido`). Para cotizaciones habrá que cargar `valor_neto` y que el producto rápido devuelva ambos valores.

**ITM-05 · Un producto «Unitario» no admite cantidades con decimales.** Observado en el código · Implementada **solo en el navegador**.
- **Qué:** la pantalla rechaza decimales si la unidad es `UNITARIO`; m² y metro lineal aceptan decimales (`index.js:548-556`). La cantidad debe ser mayor que 0. El servidor no repite estas validaciones.
- **Nuevo (verificado en el modelo):** `cantidad` es `Decimal(10,2)` (`models/pedidos.py::ItemPedido.cantidad`). Una cantidad con **tres decimales se redondea en silencio a dos** al guardar (AUD-02-015, Épica 07-02). No hay regla del dueño sobre esto. **(2026-12-31)** Desde la 14-08 ya no se redondea: se rechaza (ITM-07).
- **No cambiar sin consultar:** si se agrega la validación en el servidor, debe dar exactamente la misma regla.

**ITM-07 · La cantidad de un ítem tiene como máximo dos decimales.** Confirmado · cliente (2026-12-31, respuesta del dueño a la P6 de la 14-08, transmitida por el desarrollador) · **Implementada (14-08), en producción desde el 2026-12-31.**
- **Qué:** con más de dos decimales, la pantalla avisa y **no agrega** el ítem (`index.js`), y el servidor **no guarda nada** en las cuatro puertas: crear y editar pedido y cotización (`services/items.py::_lineas`). No se redondea. Manda el valor: `1.50` y `1.000` se aceptan; `1.005` no.
- **Por qué:** la columna guarda dos decimales; con tres, el total se calculaba con una cantidad y quedaba guardada otra (AUD-05-039).
- **No cambiar sin consultar:** guardar tres decimales exige cambiar el tipo de columna (Clase 3, prohibida). La regla de «Unitario» sigue aparte, en ITM-05.
- **Pruebas:** `test_cantidades_items` y `test_cantidades_decimales`.

**ITM-06 · El subtotal se redondea por línea y el total es la suma de las líneas.** Confirmado · cliente (2026-12-07) · Implementada en la pantalla.
- **Qué:** el modelo calcula `cantidad × precio_unitario` en `Decimal`, sin redondear (`models/pedidos.py::ItemPedido.subtotal`). La pantalla redondea **cada línea** al peso (`index.js:568`, `:633`) y el total es la suma de las líneas redondeadas.
- **Por qué importa:** es la base de la validación del servidor para el operador (ITM-02) y de la diferencia de $1 a $2 entre PDF y pedido (COT-05).
- **Pruebas:** `test_dinero.SubtotalItemsTests`.

---

## 3. Pagos y estado financiero

**PAG-01 · El dinero real vive en la tabla de pagos.** Confirmado · desarrollador (02-02, 03-03) · Implementada.
- **Qué:** lo pagado es la suma de los `Pago` del pedido y el saldo es `valor_venta − pagado` (`models/pedidos.py::Pedido.total_pagado_real` y `models/pedidos.py::Pedido.saldo_pendiente`). El abono inicial se guarda como un `Pago` con la nota «Abono inicial al crear pedido» (`services/pedidos.py::crear_pedido`). El campo antiguo `valor_abonado` ya no existe.
- **Pruebas:** `test_dinero.SaldoPedidoTests`.

**PAG-02 · Registrar, editar y eliminar pagos recalcula el estado financiero, y nunca toca el estado operativo.** Confirmado · desarrollador (03-03) y cliente (2026-12-07) · Implementada; la prueba nueva está **Pendiente: Épica 14.**
- **Qué:** cada operación recalcula `estado_pago` en la misma transacción; si un pago cambia de pedido, se recalculan los dos (`services/pagos.py`: `registrar_pago` al ingresar, `modificar_pago` al editar y `eliminar_pago` al eliminar; las pantallas están en `views/pagos.py`). `actualizar_estado_pago_pedido` (`services/pagos.py`) guarda solo `estado_pago`.
- **Condición del dueño:** pagar **no cambia** el estado operativo del pedido (Pendiente, En proceso, Terminado). Hoy se cumple por construcción; se agrega **una prueba** que lo fije (Épica 14, paquete de pagos).
- **Pruebas:** `test_pedidos.PagosTests`, `test_pagos`, `test_pagos_ids`, `test_fronteras_transaccionales`.

**PAG-03 · Estado financiero: Pendiente, Parcial o Pagado.** Observado en el código · Implementada.
- **Qué:** saldo ≤ 0 → `PAGADO`; se pagó algo → `PARCIAL`; si no, `PENDIENTE` (`services/pagos.py::actualizar_estado_pago_pedido`).
- **Deuda conocida:** `estado_pago` repite lo que se calcula de los pagos (dos fuentes de verdad). Unificarlas sería Clase 3: se difiere. Toda escritura de pagos debe llamar a `actualizar_estado_pago_pedido`.
- **Pruebas:** `test_regresiones.OraculoEstadoPagoTests`, `EstadoPagoTests`.

**PAG-04 · Un pedido de $0 cuenta como pagado al 100 %.** Confirmado · cliente (respuesta 5, 2026-11-18) · Implementada.
- **Qué:** `porcentaje_pagado` devuelve 100 si el valor es 0 (`models/pedidos.py::Pedido.porcentaje_pagado`) y el estado queda `PAGADO`. Pero **todo abono a un pedido de $0 es sobrepago** (PAG-05).
- **Pruebas:** `test_dinero.SaldoPedidoTests.test_matriz_de_saldos`.

**PAG-05 · El sobrepago está prohibido, y el cliente final paga el total con IVA.** Confirmado · cliente (respuestas 6 y b, 2026-11-18; IVA aclarado el 2026-12-07) · **Pendiente: Épica 14, paquete de pagos.**
- **Qué:** no se puede registrar un pago que supere el saldo: se avisa y se vuelve a mostrar el formulario. Rige para el pago nuevo, la edición del pago (se suman los demás pagos del pedido más el monto nuevo) y el abono inicial. **Todo abono a un pedido de $0 se rechaza.**
- **IVA:** el cliente paga el **total con IVA** y el pedido nace **bruto** (COT-05, ITM-04); por eso el saldo coincide con lo que el cliente paga y el último abono no se rechaza. Esto cierra la brecha B-02.
- **Hoy:** se acepta y el saldo queda negativo. El abono inicial solo se rechaza si supera el valor **y el valor es mayor que 0** (`forms.py:130-137`; `forms.py:202-207` para la conversión; `index.js:322-345`). Un abono a un pedido de $0 hoy pasa.
- **Antes de implementar:** contar en la réplica (solo lectura) los pedidos con saldo negativo, para saber si hay datos que ya violan la regla.
- **Abierto:** qué pasa si se edita un pedido y su total queda por debajo de lo ya pagado (A-02).

**PAG-06 · Porcentaje pagado: se trunca, no se redondea.** Confirmado · desarrollador y cliente (2026-12-07) · Implementada (05-02).
- **Qué:** `total_pagado_real * 100 // valor_venta` (`models/pedidos.py::Pedido.porcentaje_pagado`): con enteros, 29 de 100 da 29, y nunca muestra 100 % mientras quede saldo. Con valor 0 da 100 (PAG-04).
- **No cambiar sin consultar:** pasar a «entero más cercano» mostraría 100 % con un peso pendiente.
- **Pruebas:** `test_regresiones.PorcentajePagadoTests` (R15).

**PAG-07 · El método de pago es obligatorio: «Selecciona un método de pago».** Confirmado · cliente (2026-12-07) · **Pendiente: Épica 14, paquete de pagos.**
- **Qué:** el selector parte en un texto guía «Selecciona un método de pago», sin ninguna opción elegida. Si no se elige, se avisa y no se guarda. Rige en los tres lugares donde se paga: el abono al crear un pedido, «Ingresar pago» y el abono al convertir una cotización (cuando hay abono).
- **Hoy:** el selector parte con una opción elegida (`pedido_form.html:457-462`, `cotizacion_convertir.html:93-98`); la vista toma `request.POST.get('metodo_pago', 'EFECTIVO')` en crear (`views/pedidos.py::crear_pedido`) y `'TRANSFERENCIA'` en convertir (`views/cotizaciones.py::convertir_a_pedido`) **sin comprobar** que sea una opción válida; `Pago.metodo` tiene `default='EFECTIVO'` (`models/pagos.py::Pago.metodo`). Los métodos son Efectivo, Transferencia, Débito y Crédito (`models/pagos.py::Pago.METODOS_PAGO`).
- **Cómo (GEN-07):** el formulario valida contra `Pago.METODOS_PAGO` en el servidor. Los valores por defecto desaparecen de las vistas.

**PAG-08 · Un pago es un entero de al menos $1.** Confirmado · cliente (2026-12-07) · **Pendiente: Épica 14, paquete de pagos.**
- **Qué:** el monto debe ser un entero **mayor o igual a $1**. No hay montos en cero, negativos ni con decimales.
- **Hoy:** `PositiveIntegerField` (`models/pagos.py::Pago.monto`) rechaza negativos y decimales **pero acepta 0**. El mínimo de $1 se agrega en el formulario, sin tocar el modelo. Un abono vacío o en 0 al crear o convertir sigue significando «sin abono», no un pago de $0.
- **Prueba:** `test_dinero.SaldoPedidoTests.test_monto_de_pago_no_admite_negativos_ni_decimales`.

---

## 4. Cotizaciones y conversión

**COT-01 · Ciclo de una cotización: Borrador, Aceptada y Vencida.** Confirmado · cliente (2026-12-07) · **Pendiente (Vencida): Épica 14, tema Cotizaciones.**
- **Qué decidió el dueño:** solo se usan tres estados. **Borrador** (nace así), **Aceptada** (al convertirla en pedido, `services/cotizaciones.py::convertir_cotizacion`) y **Vencida**, que **se calcula y no se guarda**: una cotización en Borrador cuya fecha de vencimiento ya pasó.
- **Hoy:** el modelo tiene cinco estados (`models/cotizaciones.py::Cotizacion.ESTADO_COTIZACION_CHOICES`). `esta_vencida` exige `ENVIADA` (`models/cotizaciones.py::Cotizacion.esta_vencida`), que nunca se asigna, por lo que **«vencida» no aparece jamás**.
- **Los estados `ENVIADA`, `RECHAZADA` y `EXPIRADA` se quedan en la base sin uso** (quitarlos sería Clase 3). Ningún agente debe agregarles pantallas ni transiciones.
- **Una cotización vencida no se renueva:** se crea una nueva (decisión del 2026-12-07, «con eso basta»).

**COT-02 · La cotización es neta, con línea de IVA y total bruto.** Confirmado · cliente (respuesta 3, 2026-11-18; precisado el 2026-12-07) · **Pendiente: Épica 14, tema Cotizaciones, con RDA-029.**
- **Qué:** como una factura chilena. Los ítems se cargan **netos** (ITM-04), la pantalla dice «Neto», y el **PDF muestra neto, IVA y total bruto**.
- **Hoy hay tres versiones que no calzan:** el formulario dice «TOTAL NETO» (`cotizacion_form.html:263`, `:307-308`) pero carga precios brutos (`:145`); el modelo dice «Precio neto propuesto» (`models/cotizaciones.py::Cotizacion.valor_total`); el PDF dice «El valor total a pagar ya incluye IVA» (`cotizacion_pdf.html:312`). También dicen «Neto» el detalle (`cotizacion_detail.html:161`) y la lista (`cotizacion_list.html:67`).
- **No cambiar sin consultar:** el texto del PDF y los rótulos van juntos con la RDA-029.

**COT-03 · Validez y vencimiento.** Observado en el código · Implementada.
- **Qué:** validez por defecto de 15 días (`models/cotizaciones.py::Cotizacion.validez`); vencimiento = emisión + validez (`models/cotizaciones.py::Cotizacion.fecha_vencimiento`). La fecha de emisión es hoy en hora de Chile (`views/cotizaciones.py::crear_cotizacion`) y no se edita en pantalla.
- **Pruebas:** `test_cotizaciones.CrearCotizacionTests`, `test_fechas_locales`.

**COT-04 · Una cotización aceptada no se edita ni se convierte; una vencida no se convierte; una aceptada sí se puede borrar.** Confirmado · cliente (2026-12-07) y desarrollador (03-03) · Implementada (aceptada); **Pendiente (vencida): Épica 14.**
- **Aceptada:** editar o convertir lleva al detalle sin cambiar nada (`views/cotizaciones.py::editar_cotizacion` y `::convertir_a_pedido`, y `services/cotizaciones.py::convertir_cotizacion`, que devuelve «ya aceptada»); la conversión bloquea la fila con `select_for_update` (`services/cotizaciones.py::convertir_cotizacion`).
- **Vencida:** **no se puede convertir** (nuevo). Hoy se puede, porque «vencida» nunca se calcula (COT-01). Debe comprobarse **en el servidor**, dentro de la misma transacción de la conversión.
- **Borrar una aceptada es válido:** el pedido que salió de ella queda, sin vínculo (no hay clave foránea entre los dos): `views/cotizaciones.py::eliminar_cotizacion`.
- **Pruebas:** `test_cotizaciones.EditarCotizacionTests`, `test_fronteras_transaccionales.ConversionRepetidaTests`.

**COT-05 · Convertir una cotización en pedido: el pedido nace bruto, con la fecha vacía.** Confirmado · cliente (respuesta a, 2026-11-18; **cambia el 2026-12-07**) · **Pendiente: Épica 14, con RDA-029.**
- **Qué hace hoy:** en una sola transacción crea el pedido con cliente, resumen, detalles, ítems con su precio, `valor_venta = valor_total` (el **neto**), la fecha del formulario y, si hay abono, el pago y el estado financiero; la cotización pasa a `ACEPTADA` y queda un evento (`services/cotizaciones.py::convertir_cotizacion`, que llama la vista `views/cotizaciones.py::convertir_a_pedido`).
- **Qué decidió el dueño el 2026-12-07:**
  - **El pedido nace bruto** (neto + IVA). Esto **reemplaza** la respuesta a del 2026-11-18 («queda neto»).
  - **El total puede diferir en $1 o $2 del PDF** (el PDF calcula el IVA sobre el neto total; el pedido suma líneas redondeadas): el dueño lo acepta.
  - **La fecha de entrega nace vacía**, debe ser **desde mañana** y la cotización **no se convierte con la fecha vacía** (PED-02).
  - **No se convierte una cotización vencida** (COT-04).
  - El abono no puede superar el total, y si el total fuera $0, cualquier abono es sobrepago (PAG-05).
- **Cómo se calculan los ítems del pedido convertido** (precio bruto por ítem desde el catálogo o neto × 1,19 por línea): se decide en la RDA-029 (`PENDIENTE_DESARROLLADOR`, A-05).
- **Pruebas:** `test_cotizaciones.ConvertirCotizacionTests`; `test_fronteras_transaccionales.ConversionFormularioTests`, `ConversionAtomicaTests`.

**COT-06 · PDF de la cotización.** Observado en el código · Implementada (el contenido cambia con COT-02).
- **Qué:** se genera con WeasyPrint, importado dentro de la vista para no alargar el arranque en frío (`views/cotizaciones.py::exportar_cotizacion_pdf`; `AGENTS.md` 8.9). Pasará a mostrar neto, IVA y bruto.

**COT-07 · Cada cotización tiene un folio visible, único y correlativo.** Confirmado · desarrollador (14-04, pedido del cliente del 2026-11-20) · Implementada (`v14.3-rut-y-folio`).
- **Qué:** `Cotizacion.folio` es único y no editable (`models/cotizaciones.py::Cotizacion.folio`); lo asigna `save()` con el contador `SecuenciaFolio` dentro de la misma transacción del `INSERT` (`models/cotizaciones.py::Cotizacion.save`; `models/cotizaciones.py::SecuenciaFolio`). Las URL siguen usando la clave interna, no el folio. Se muestra en la lista, el detalle, el PDF y la nota del abono de conversión.
- **Pruebas:** `test_rut_folio`.

### Cotizador por medidas (2026-12-13, RDA-031)

El dueño usaba un cotizador propio en HTML para responder en el mesón «¿cuánto me sale esto?», sin generar PDF. El 2026-12-13 aceptó que **el módulo de cotizaciones asuma ese rol** y, además, genere el PDF (dicho por el desarrollador). Las reglas COT-08 a COT-12 vienen de esa conversación y de la **RDA-031**. **Destino: la iteración 10-03 de la Épica 10, tema Cotizaciones** (RDA-031), redactada el 2026-12-13.

**Lo que no se trae del HTML:** la **escala de precios por volumen** (en el HTML, «tramos»: el precio por m² bajaba según el tamaño de la pieza, por ejemplo $18.000 desde 1 m² y $15.000 desde 2 m²). El desarrollador la **descartó** el 2026-12-13: obligaba a una tabla nueva no planificada. **La reemplaza el descuento global** (COT-10). Tampoco se traen el catálogo editable en pantalla, el guardado en el navegador ni el campo «IVA adicional».

**COT-08 · El cotizador calcula sin guardar; el cliente se pide solo al guardar o generar el PDF.** Confirmado · cliente (2026-12-13) · **Pendiente: 10-03 (RDA-031).**
- **Qué:** se eligen productos, medidas y cantidades y la pantalla muestra superficie, precio y totales **sin elegir cliente**. Para **guardar** la cotización (que recibe su folio, COT-07) o **generar el PDF**, el cliente es obligatorio, con su RUT (CLI-01).
- **Por qué:** en el mesón, pedir el RUT a quien solo pregunta un precio frena la atención.
- **Pantalla (D6 de la 10-03, 2026-12-13):** primero los productos y los totales; al final, el cliente junto al botón «Guardar».
- **No cambiar sin consultar:** no se crea un cliente genérico «mostrador» ni se relaja el RUT obligatorio.

**COT-09 · Productos por m²: medidas en centímetros que pasan al pedido.** Confirmado · cliente (2026-12-13) y desarrollador (RDA-031) · **Pendiente: 10-03.**
- **Qué:** para un producto `METRO_CUADRADO` se ingresan **ancho y alto en cm** y la **cantidad de piezas**. Superficie = ancho × alto × piezas / 10.000, y es la `cantidad` del ítem. El precio por m² es el **neto del catálogo** (un solo precio por producto; no hay escala).
- **Medidas:** se guardan en el ítem de la cotización y **pasan al pedido al convertir**, en columnas nulas nuevas de `ItemCotizacion` e `ItemPedido` (RDA-031). Los ítems antiguos quedan sin medidas.
- **Precio congelado (ITM-01):** el ítem guarda el precio con que se cotizó.
- **Pedidos (D7 de la 10-03, 2026-12-13):** el formulario de pedido usa el mismo componente de medidas, sin descuento global. Así un pedido hecho directo también guarda medidas y editar un pedido (que reemplaza sus ítems, PED-04) no las pierde.
- **Superficie (A-10, resuelto el 2026-12-13):** se redondea a **dos decimales** (33 × 47 cm = 0,1551 → 0,16 m²) y el servidor la recalcula desde las medidas, sin confiar en el navegador.
- **Metro lineal (2026-12-13):** **no** pide medidas; sigue con la cantidad en metros. Solo los productos por m² piden ancho y alto.

**COT-10 · Descuento global de la cotización: 5, 10, 15 o 20 %, solo superusuario, sobre el neto.** Confirmado · cliente (2026-12-13) y desarrollador (RDA-031) · **Pendiente: 10-03.**
- **Qué:** un selector con 0, 5, 10, 15 o 20 % (**20 % es el máximo hoy**). Solo lo aplica un **superusuario**, y el servidor también lo comprueba (GEN-07). Se aplica sobre el **neto, antes del IVA**. El PDF muestra: **subtotal neto → descuento → neto final → IVA → total**.
- **Al convertir:** el descuento **se reparte en el precio unitario de cada ítem**, redondeado **hacia abajo** (decisión del 2026-12-13: el pedido nunca cobra más que lo cotizado; puede quedar $1 o $2 bajo el PDF), y el pedido es la suma de sus ítems (PED-03).
- **Esquema:** el porcentaje se guarda en `Cotizacion.descuento_pct`, columna nula (RDA-031). Los valores permitidos los valida el formulario, **no** la columna: si mañana el dueño quiere un 25 % o un 30 %, se conversa y se cambia la lista en el formulario, sin migración.
- **Cambia respecto de C-05** solo en las cotizaciones: en los pedidos el descuento se sigue haciendo con el precio del ítem.

**COT-11 · «N % bajo el precio base»: dato informativo con color propio.** Confirmado · cliente (2026-12-13) · **Pendiente: 10-03.**
- **Qué:** en cada línea cuyo precio quedó bajo el **precio base del catálogo** (el neto guardado en la base), la pantalla muestra cuánto, por ejemplo «32 % bajo el precio base». **No es una alarma ni bloquea:** es un dato. Lleva un **color único**, distinto de todo el resto de la cotización, para que no pase inadvertido.
- **Por qué contra el precio base:** el dueño quiere saber cuánto se aleja cada precio del precio real del producto.
- **Color (D5 de la 10-03, 2026-12-13): fucsia**, que la aplicación no usa en ningún otro lugar: `fuchsia-800` sobre `fuchsia-50` en claro (7,67:1) y `fuchsia-300` sobre `fuchsia-900` al 30 % en oscuro (9,08:1). Se registra en `DESIGN.md` al implementar.
- **Incluye el descuento global** (2026-12-13): compara el precio final de la línea, con descuento, contra el neto del catálogo. El porcentaje se **trunca**, como el porcentaje pagado (PAG-06).
- ~~**Abierto:** si este dato reemplaza el aviso del 15 % también en pedidos (A-12, Épica 08).~~ **(2026-12-24, desarrollador, dicho)** No lo reemplaza: en los pedidos se mantiene el aviso (ITM-03).

**COT-12 · Precios del catálogo: se ingresan netos; si el precio con IVA no puede quedar redondo, se redondea hacia abajo.** Confirmado · cliente y desarrollador (2026-12-13; opción A) · **Pendiente: Épica 14, iteración «Productos» (propuesta).**
- **Qué:** con el IVA calculado sobre el neto (GEN-02), hay precios con IVA que ningún neto entero alcanza: $16.500 sale $16.499 (neto 13.865) o $16.501 (neto 13.866). El dueño **acepta que no queden exactos** y prefiere, **siempre que se pueda, el de abajo**.
- **Cómo (opción A, elegida por el desarrollador):** el catálogo **se sigue ingresando neto**. El formulario de producto ofrece escribir el **precio con IVA deseado** y propone el **neto más alto cuyo precio con IVA no se pasa** de lo deseado (16.500 → neto 13.865 → $16.499; si existe un neto exacto, lo usa: 18.000 → 15.126 → $18.000). **GEN-02 no cambia y no hace falta RDA.** Rige para **todo el catálogo**. Se calcula en el servidor (GEN-07); la pantalla solo ayuda.
- **Por qué es aceptable:** una diferencia de $1 no altera el cálculo de las estadísticas de pagos, ingresos ni deudas; esos cálculos suman enteros (el dueño lo aceptó el 2026-12-13).
- **Alcance:** rige para el **precio del catálogo**. **No** cambia por sí solo el redondeo por línea (ITM-06) ni el del IVA (GEN-02).
- **Precios en $0:** el dueño ingresa todos los precios con esta ayuda, **después** del despliegue de la iteración «Productos» y **antes** del despliegue del cotizador; al desplegar el cotizador no hay productos en $0 (respuesta 4 del 2026-12-13).

---

## 5. Productos (catálogo)

**PRC-01 · El catálogo guarda el neto, es obligatorio y mayor que cero; el IVA y el bruto se calculan.** Confirmado · cliente (2026-12-07) · Implementada (cálculo); **Pendiente (mayor que cero y limpieza): Épica 14.**
- **Qué:** se escribe el **valor neto**; `iva` y `valor_bruto` se calculan al guardar y no se editan (`models/productos.py::Producto.valor_neto` y `models/productos.py::Producto.save`; `admin.py:23-27`). Hay tres unidades: Unitario, m² y metro lineal (`models/productos.py::Producto.UNIDAD_CHOICES`).
- **Verificado:** `valor_neto` es `IntegerField` **sin nulos** (`models/productos.py::Producto.valor_neto`): **no existe un producto sin precio y no hace falta migración.** Lo que falta es que el formulario lo exija mayor que cero (hoy acepta $0 y negativos: `ProductoForm`, `forms.py:244-255`, sin `min_value`).
- **Pendiente (Épica 14):** el formulario exige un valor neto **de al menos $1** (GEN-07) y se **limpian los productos que hoy están en $0**. Antes, contarlos en la réplica (solo lectura). Un producto en $0 que ya está en pedidos o cotizaciones no se puede borrar (PRC-03): se corrige su precio, no se elimina.
- **Quién:** solo superusuarios crean y editan productos (USR-02).
- **(2026-12-13) Precio con IVA deseado y redondeo hacia abajo:** ver COT-12. El catálogo **se sigue ingresando neto** (GEN-02 no cambia); el formulario ayuda a llegar a un precio con IVA redondo. Rige para **todo el catálogo** y va en la misma iteración «Productos» de la Épica 14 (propuesta). El dueño ingresa todos los precios con esa ayuda **antes del despliegue del cotizador** (COT-12).

**PRC-02 · El «precio de lista» es el neto del catálogo.** Confirmado · cliente (2026-12-07) · Implementada en el modelo; la pantalla sigue con ITM-04.
- **Qué:** el catálogo guarda el neto. En un pedido se ofrece el bruto (neto + IVA); en una cotización, el neto. El aviso del 15 % usa el catálogo como referencia (ITM-03).

**PRC-03 · Un producto usado en pedidos o cotizaciones no se puede borrar, y no se ocultan productos.** Confirmado · desarrollador (`AGENTS.md` 8.14) y cliente (2026-12-07) · Implementada.
- **Qué:** `ItemPedido.producto` e `ItemCotizacion.producto` están en `PROTECT` (`models/pedidos.py::ItemPedido.producto` y `models/cotizaciones.py::ItemCotizacion.producto`). La vista muestra un mensaje que explica por qué (`views/productos.py::eliminar_producto`).
- **Decisión del dueño:** **no** se agrega «producto inactivo» ni archivado. Si el negocio deja de ofrecer algo, sigue en la lista.
- **Quién:** solo superusuarios eliminan productos (USR-02).

---

## 6. Clientes

**CLI-01 · Datos de un cliente: RUT obligatorio; teléfono válido para WhatsApp; avisos de repetidos.** Confirmado · desarrollador (14-04) y cliente (2026-12-07) · RUT **Implementada**; teléfono y repetidos **Pendiente: Épica 10 (tema Clientes, RDA-023).**
- **Qué hay hoy:** nombre, **RUT obligatorio** con dígito verificador de módulo 11 (`models/clientes.py::Cliente.rut`, `validadores.py:38-50`; `Cliente.clean()` lo normaliza a `12.345.678-5`, `models/clientes.py::Cliente.clean`), teléfono obligatorio de texto libre «Formato WhatsApp» (`models/clientes.py::Cliente.telefono`) y correo opcional. **No hay índice único en RUT ni en teléfono.** El RUT provisorio `00.000.000-0` (`validadores.py:12`) lo comparten los clientes anteriores a la 14-04, y un cliente nuevo no puede usarlo (`validadores.py:46`).
- **Qué decidió el dueño (2026-12-07):**
  - **No se archivan clientes antiguos** (CLI-02).
  - **Un teléfono bien escrito** es el que sirve para mandar un mensaje de WhatsApp. Definición operativa: móvil chileno **`56` + `9` + 8 dígitos** (por ejemplo `56994513333`, que en WhatsApp queda `+56994513333`), después de quitar espacios, `+`, guiones y paréntesis (la misma limpieza de `models/clientes.py::Cliente.telefono_whatsapp`). Teléfonos extranjeros y fijos quedan para la iteración de teléfonos (RDA-023).
  - **Un cliente repetido** se detecta **primero por RUT** (sin contar el provisorio) o por **teléfono normalizado**. En ambos casos **se avisa y no se bloquea**.
- **Por qué avisar y no bloquear:** el listado no tiene restricción en la base (BD-01) y hay clientes antiguos con RUT provisorio y teléfonos mal escritos.
- **Quién:** el operador lista, crea y edita clientes; no los borra (USR-02).
- **Pruebas:** `test_rut_folio`, `test_historial_clientes`.

**CLI-02 · Un cliente con historial no se puede borrar.** Confirmado · desarrollador (`AGENTS.md` 8.14; 04-06) y cliente (2026-12-07) · **Implementada (04-06, `v4.8-historial-clientes`).**
- **Qué:** `Pedido.cliente` y `Cotizacion.cliente` están en `PROTECT` (`models/pedidos.py::Pedido.cliente` y `models/cotizaciones.py::Cotizacion.cliente`). Si el cliente tiene pedidos o cotizaciones, la vista dice «No se puede eliminar este cliente porque tiene pedidos o cotizaciones registrados. Para conservar su historial, no está permitido borrarlo.», no borra nada y no registra evento (`views/clientes.py::eliminar_cliente`).
- **Quién puede borrar un cliente sin historial:** solo un superusuario (USR-02, Épica 09).
- **Pruebas:** `test_historial_clientes` (regresión R14).

---

## 7. Panel, trabajo semanal y estadísticas

**TAB-01 · Clasificación de pedidos activos: crítico, urgente y normal.** Observado en el código · Implementada.
- **Qué:** un pedido es «activo» si no está `TERMINADO`. **Crítico:** su fecha de entrega ya pasó. **Urgente:** vence entre hoy y los próximos 7 días. **Normal:** vence después. El nivel de presión es (críticos + urgentes) / activos (`selectors/trabajo_semanal.py::tablero_semanal`, que clasifica, y la vista `views/trabajo_semanal.py::trabajo_semanal`; en el panel, `selectors/panel.py::indicadores_del_panel`).
- **Pruebas:** `test_pedidos.ClasificacionTests`, `test_dinero.DashboardOraculoTests`.

**TAB-02 · «`ENTREGADO` sale del tablero»: sin efecto.** Confirmado · cliente (respuestas 7 y c, 2026-11-18) · **Reinterpretada el 2026-12-07: ya no aplica.**
- **Por qué:** el dueño usa «Terminado» como entregado y `ENTREGADO` no se usa (PED-07). El tablero y el panel excluyen solo `TERMINADO`, que es lo correcto. **No se hace la iteración «sacar ENTREGADO del tablero».**
- **Riesgo conocido:** si alguien pusiera `ENTREGADO` desde el admin, ese pedido aparecería como crítico si está atrasado (`selectors/panel.py::indicadores_del_panel` y `selectors/trabajo_semanal.py::tablero_semanal`). Se acepta.

**TAB-03 · Zona «Por Agendar» para los pedidos sin fecha de entrega.** Confirmado · cliente (respuesta 8, 2026-11-18) y desarrollador (nombre y color, 2026-12-07) · ~~**Pendiente:** Épica 15, iteración 15-06 (2026-12-15, RDA-032; antes, Épica 10).~~ ~~**Implementada (15-06, 2026-12-28; en local, sin desplegar).**~~ **Implementada y en producción (15-06, 2026-12-28; `v15.6-por-agendar`).**
- **Qué:** los pedidos sin fecha van a una zona nueva, **antes de la crítica** y con otro color. ~~Hoy cuentan en el total de activos pero en ninguna zona, y eso distorsiona el nivel de presión (AUD-02-013): `trabajo_semanal.html` solo tiene Zona Crítica, Urgente y Normal (`:75`, `:140`, `:210`).~~ **(2026-12-28)** Los activos sin fecha van del más antiguo al más reciente por `fecha_solicitud` (en empate, por `id`), con «hace N días» según el día de Chile, y **siguen contando en el total de activos** (D1 = A, desarrollador, dicho): la presión no cambia y la barra los muestra como «Por agendar». «Asignar fecha» lleva a editar el pedido; el tablero no guarda nada. Sin pedidos por agendar, la zona no se muestra.
- **Dónde:** `pedidos/selectors/trabajo_semanal.py:82` (reparto) y `:95` (orden); `pedidos/templates/pedidos/trabajo_semanal/trabajo_semanal.html:90` (zona); `templates/partials/_zona_pedidos.html:49` (acción). Líneas de la 15-06.
- **Pruebas:** `test_trabajo_semanal.PorAgendarTests` y `ZonaPorAgendarTests`, y `test_pedidos.ClasificacionTests`.
- **Nombre y color:** ~~(«Por Agendar», violeta) son propuestas sin confirmar; falta una propuesta para `DESIGN.md`~~ **Aprobados por el desarrollador el 2026-12-07** (dicho; registrado el 2026-12-15): se llama **«Zona Por Agendar»** y su color es el **violeta**, que `DESIGN.md` (sección 2.2) reserva para esta zona.
- **Relación con PED-02:** con la fecha obligatoria, los pedidos nuevos no caen aquí; la zona recoge los antiguos sin fecha hasta que alguien los edite.

**TAB-04 · Deuda crítica: pedidos terminados con saldo.** Observado en el código · Implementada; aprobada tal cual el 2026-12-07.
- **Qué:** el panel financiero llama «deuda crítica» a los pedidos `TERMINADO` con saldo y los lista; «riesgo» son los pedidos `EN_PROCESO` sin ningún pago (`selectors/estadisticas.py::kpis_de_deuda`). Las barras de progreso excluyen `ENTREGADO` (`selectors/estadisticas.py::barras_de_progreso`), que no se usa.
- **Pruebas:** `test_dinero.EstadisticasPagosOraculoTests`.

**TAB-05 · Estadísticas de pedidos.** Observado en el código · Implementada (06-01); aprobada tal cual.
- **Qué:** pedidos del mes, crecimiento contra el mes anterior, «eficiencia» (pedidos del mes ya `TERMINADO`) y un gráfico de enero a diciembre (`views/estadisticas.py::estadisticas_pedidos`, con `selectors/estadisticas.py::kpis_de_pedidos` y `::pedidos_por_mes`), con límites de mes en hora de Chile (`utils.py:468`), sin `TruncMonth`.

**TAB-06 · Prioridad en el tablero y en el panel.** Confirmado · cliente (2026-12-07) · **Pendiente: Épica 10** (junto con PED-08; TAB-03 va antes, en la 15-06, RDA-032).
- **Tablero:** cada zona (Por Agendar, Crítica, Urgente, Normal) tiene **dos tablas**: arriba los pedidos **prioritarios**, con el color original de la zona; abajo los de **prioridad normal**, con el mismo color **más claro** para que se note la diferencia.
- **Panel:** la tarjeta «Pedidos al Mes» (`dashboard.html:105-108`, `pedidos_mes_count` en `views/panel.py::dashboard`, que sale de `mes_actual` en `selectors/panel.py::indicadores_del_panel`) se **reemplaza** por **«PRIORITARIOS ATRASADOS»**: pedidos prioritarios (prioridad ≥ 2), **no `TERMINADO`**, con fecha de entrega **anterior a hoy** (hora de Chile). La métrica «pedidos del mes» **se queda** en el gráfico circular, que ya la usa.
- **Pendiente:** diseño de las dos tablas y color claro de cada zona en `DESIGN.md`.

---

## 8. Usuarios y roles

**USR-01 · Hoy hay un solo usuario, superusuario.** Confirmado · cliente (respuesta 12, 2026-11-18) · Implementada.
- **Qué:** toda vista exige sesión (`@login_required`). Las vistas de Base de datos (estadísticas, respaldar, descargar, generar y restaurar) exigen además ser superusuario: `es_superusuario` en `views/comun.py`, aplicado en `views/respaldos.py` a `respaldar_bd`, `descargar_respaldo_bd`, `generar_respaldo_bd`, `restaurar_bd` y `estadisticas_bd`. Las rutas públicas son solo `robots.txt` y el acceso.
- **Pruebas:** `test_acceso`, `test_rutas_publicas`.
- **No cambiar sin consultar:** una vista nueva sin `@login_required` queda pública; la prueba de inventario la detecta.

**USR-02 · Dos roles: superusuario y operador, con permisos separados.** Confirmado · cliente (2026-12-07) y desarrollador (RDA-017, enmendada por la RDA-030, Aceptada el 2026-12-07) · **Pendiente: Épica 09.**
- **Qué decidió el dueño:** el operador **no es** «todo menos la base de datos». Matriz acordada:

| Área | Superusuario | Operador |
| :--- | :----------- | :------- |
| Panel y estadísticas (incluido el panel financiero), trabajo semanal | Ve todo | **Ve** también el panel financiero |
| Pedidos | Crea, edita, cambia estado, reabre, **elimina** | Crea, edita, cambia estado, reabre; **no elimina** |
| Precio de cada ítem | Lo edita (ITM-02) | **No lo edita**: el servidor valida precio y total |
| Pagos | Registra, edita, **elimina** | Registra y edita (confirmado el 2027-01-01, desarrollador); **no elimina** |
| Clientes | Lista, crea, edita, **elimina** (sin historial) | Lista, crea, edita; **no elimina** |
| Productos | Crea (incluso el producto rápido), edita, elimina | **Solo ve**; no crea ni edita ni elimina |
| Cotizaciones | Todo | Crea, edita, convierte; **no elimina** (2027-01-01, desarrollador; A-04) |
| Base de datos, usuarios, admin de Django | Todo | **Nada** |

- **Cómo:** en la interfaz **y en el servidor** (no basta con ocultar un botón), **sin tocar los modelos**, con el control de acceso centralizado de la 09-01. Hoy ninguna de estas restricciones existe: productos (incluido `api_crear_producto_rapido`), clientes, pagos y pedidos son solo `@login_required` (`views/productos.py`, `views/clientes.py::eliminar_cliente`, `views/pagos.py::eliminar_pago` y `views/pedidos.py::eliminar_pedido`).
- **Excepción a `AGENTS.md` (sección 9):** la regla «nunca se confía en los datos que calcula el navegador» tiene una única excepción, fijada en la RDA-030: el servidor **no** verifica los precios ni el total que envía un superusuario; al operador sí los verifica contra el catálogo.
- **Dispositivos:** el equipo usa **computadores** (2026-12-07).
- **Autoría:** los usuarios se borran físicamente; el autor en pedidos, pagos y eventos queda en nulo (RDA-017).
- **Hasta la Épica 09:** hay un solo usuario, superusuario. Las reglas del operador no cambian nada en producción antes de eso.

---

## 9. Eventos y registro

**EVT-01 · Inventario cerrado de 16 eventos de negocio.** Confirmado · desarrollador (RDA-008, 01-04; 04-08) · Implementada.
- **Qué:** crear, modificar, eliminar, cambiar de estado y duplicar un pedido; registrar, modificar y eliminar un pago; convertir una cotización; eliminar un cliente o un producto; acceso exitoso, fallido y **bloqueado**; generar un respaldo y ejecutar una restauración (`models/registros.py::RegistroEvento.TIPO_CHOICES`). **Son 16**; el borrador v0 decía 15 porque faltaba `acceso_bloqueado`.
- **No registran evento:** crear o editar clientes y productos, y crear, editar o eliminar cotizaciones. Agregar un tipo es Clase 1 y obliga a estimar otra vez el crecimiento de la tabla.
- **Pruebas:** `test_eventos_negocio`, `test_eventos`.

**EVT-02 · Un evento guarda solo identificadores.** Confirmado · desarrollador (`AGENTS.md` 7.4; `models/registros.py::RegistroEvento.resumen`) · Implementada.
- **Qué:** nada de nombres, teléfonos, **montos** ni copias de objetos. En un acceso fallido solo se guarda el nombre de usuario si existe en la base (`senales.py`).

**EVT-03 · El evento se escribe solo si la operación se confirma.** Confirmado · desarrollador (RDA-013) · Implementada.
- **Qué:** `registrar_evento` usa `transaction.on_commit` y nunca hace fallar la petición (`eventos.py:28-57`).

**EVT-04 · Los eventos se guardan 365 días.** Confirmado · desarrollador (2026-10-25) · Implementada.
- **Qué:** `RETENCION_EVENTOS_DIAS = 365` (`eventos.py:60`). La purga corre dentro de la mantención diaria (`mantencion.py:122`, RDA-009/026). *Verificado en el código, no en producción.*

**EVT-05 · Cambiar el precio de un producto queda registrado.** Confirmado · cliente (2026-12-07) · **Pendiente: Épica 09.**
- **Qué:** un tipo de evento nuevo (propuesta: `producto_precio_modificado`) que se escribe cuando cambia el valor neto de un producto, con **quién** lo cambió y el **número del producto**, **sin guardar el precio** (EVT-02). Total de eventos: 17.
- **Cambio de esquema:** es Clase 1 (solo cambia `choices`; la migración no ejecuta `ALTER`). Es la **única excepción** autorizada a «sin tocar modelos» (2026-12-07). Hay que correr `sqlmigrate` y confirmar que no emite SQL de tabla (`AGENTS.md` sección 11) y estimar de nuevo el crecimiento de la tabla (RDA-008): el volumen es mínimo, porque los precios cambian pocas veces.
- **Por qué:** con operadores y precios bloqueados, el dueño quiere saber quién cambió un precio del catálogo.

---

## 10. Respaldo y restauración

**RES-01 · Respaldos: dos cajones, y uno automático los días 1 y 15.** Confirmado · desarrollador (RDA-027, 06-03; RDA-009 y 026, 06-02; RDA-028, 06-04) · Implementada.
- **Qué hay en el servidor:** los **5 más recientes** (cajón 1, `utils.py:228`) **más el primer respaldo posterior a cada corte** (día 1 y 15) de los **últimos 90 días** (cajón 2, `utils.py:229`), unos 11 o 12 archivos en total. El de **emergencia** va aparte y solo se conserva el último (`utils.py:138-146`, `:211-219`; `clasificar_respaldos` en `:299`).
- **Cómo se generan:** a mano (solo superusuario, solo POST; `views/respaldos.py::generar_respaldo_bd`) y **automáticamente los días 1 y 15** con la primera visita del día al panel (`mantencion.py:130-143`). Umbrales de la mantención: 5 s para considerar lenta la primera visita y 15 s de tope del volcado (`mantencion.py:57-58`).
- **Descarga:** un superusuario descarga un respaldo existente con su origen (automático, manual o emergencia): `views/respaldos.py::descargar_respaldo_bd`, RDA-028.
- **Verificado con la última iteración de la Épica 06:** el «5» se mantiene.
- **Abierto:** ~~la **primera ejecución automática** está prevista para el **2026-12-15** y todavía no ocurrió (`PENDIENTE`)~~ **La primera ejecución automática ocurrió el 2026-12-15** [dicho por el desarrollador; [evidencia-06-04](../10_epicas/epica-06-mantencion-respaldos/evidencia-06-mantencion-respaldos/evidencia-06-04.md), paso 11]: mantención de 3,45 s, sin `WARNING`, respaldo `respaldo_15-12-2026_10-12-56.sql` con origen «Mantención diaria». El tiempo de la petición del panel **no se midió**. La copia fuera del servidor sigue siendo manual (`docs/operacion/respaldo.md`).
- **Pruebas:** `test_rotacion_respaldos`, `test_mantencion`, `test_respaldos_descarga`.

**RES-02 · Restauración endurecida.** Confirmado · desarrollador (04-04, D1 a D6) · Implementada (`v4.6-restauracion`).
- **Qué, en orden:** archivo `.sql`; escribir `RESTAURAR`; hasta 20 MB; estructura de volcado válida (cabecera de `mysqldump`, cierre, UTF-8, tablas `pedidos_pedido` y `django_migrations`, sin `CREATE`/`DROP DATABASE`, `USE`, `GRANT` ni `CREATE USER`); **respaldo de emergencia obligatorio y válido** (si falla, no se restaura); constancia en `server.log` antes y después; evento al final. El archivo subido se borra siempre (`views/respaldos.py::restaurar_bd`; `utils.py:65-125`).
- **Pruebas:** `test_restauracion_endurecida`.
- **No cambiar sin consultar:** el orden de las comprobaciones y la regla «sin respaldo de emergencia, no se restaura».
- **Abierto:** la restauración real nunca se probó en producción, por diseño. El ensayo en la réplica cumplió (6,2 s).

---

## 11. Base de datos y réplica

**BD-01 · Clases de cambio de esquema.** Confirmado · desarrollador (RDA-003) y cliente (2026-12-07, como contexto) · Vigente.
- **Qué:** Clase 1 (metadatos, sin `ALTER`) y Clase 2 (aditiva) están autorizadas; **Clase 3 (renombrar, eliminar, cambiar tipo, volver obligatoria una columna existente) está prohibida.**
- **Consecuencia en este documento:** todas las obligaciones nuevas (fecha de entrega, precio del producto, método de pago, monto mínimo) se aplican en el formulario (GEN-07). El estado de `ENTREGADO`, `ENVIADA`, `RECHAZADA` y `EXPIRADA`, y el valor 3 de `prioridad`, se quedan sin uso por la misma razón.
- **Mirando adelante:** el dueño quiere hacer crecer la aplicación hacia un mini-ERP, y el desarrollador espera **reevaluar y refactorizar la estructura de la base** más adelante. Cuando eso ocurra habrá que revisar esta regla y las obligaciones que hoy viven solo en formularios. No se hace ahora.

**BD-02 · Métricas diarias del tamaño de la base.** Observado en el código · **Implementada (06-01).**
- **Qué:** `registrar_metricas_diarias` (`utils.py:474`) guarda, como mucho una vez al día, el tamaño de la base y los totales de pedidos, clientes, cotizaciones y productos. El día se calcula con el rango del día de Chile (`utils.py:454-466`), sin `__date`. **Ya no corre en las vistas:** la dispara la mantención de la primera visita del día (`views/panel.py::dashboard`, que llama a `mantencion_si_corresponde`; `mantencion.py:116`) y `estadisticas_bd` solo lee (`views/respaldos.py::estadisticas_bd`). `HistorialBD` no se purga.
- **Pruebas:** `test_mantencion`, `test_fechas_locales`.

**BD-03 · La réplica local es la única base de ensayo.** Confirmado · desarrollador (RDA-002, RDA-006) · Vigente.
- **Qué:** las pruebas y los ensayos corren contra MySQL en Docker, igual que producción, con un volcado real. Los datos personales no salen de ahí: las bitácoras registran solo conteos.

---

## 12. Mapa de destinos: qué falta y dónde va

Los números de iteración se fijan al redactar cada una (la Épica 14 llega hasta la 14-07; el siguiente número libre es la **14-08**; la 14-03 no se reasigna). Cada iteración de la Épica 14 debe cumplir el criterio de la RDA-024: acotada, un despliegue, sin rediseño y sin depender de las Épicas 07 u 08.

| Épica | Tema (propuesta de iteración) | Reglas | Requisitos previos |
| :---- | :---------------------------- | :----- | :----------------- |
| **14** | **Pagos:** sobrepago prohibido, mínimo $1, método obligatorio con texto guía, validación del método en el servidor y prueba «pagar no cambia el estado operativo» | PAG-02, PAG-05, PAG-07, PAG-08 | Contar en la réplica los pedidos con saldo negativo |
| **14** | **Fecha de entrega:** obligatoria, vacía y desde mañana al crear y convertir; siempre obligatoria al editar (desde mañana solo si cambia) | PED-02, COT-05 | Contar los pedidos sin fecha |
| **14** | **Cotizaciones y conversión:** ítems netos, PDF con neto, IVA y bruto, «vencida» calculada, no convertir vencida, pedido convertido nace bruto | COT-01, COT-02, COT-04, COT-05, COT-06, ITM-04 | RDA-029 **Aceptada el 2026-12-07**; antes de redactar se cierran sus puntos 8 y 9 (A-05, A-09) |
| **14** | **Reabrir con el precio del catálogo y total recalculado** | PED-06 | RDA-029 (revierte D1 A de la 14-02) |
| **14** | **Productos:** precio neto mayor que cero, limpieza de los de $0 y **ayuda «precio con IVA deseado»** con redondeo hacia abajo (2026-12-13) | PRC-01, COT-12 | Contar los productos en $0 en la réplica |
| **08** | **Candado de precio y aviso del 15 %** (2026-12-24: iteración **08-10** redactada) | ITM-03 | RDA (RDA-035, ~~en borrador~~ aceptada el 2026-12-24; implementada en código); la validación del servidor viene de la Épica 09 |
| **09** | **Matriz de permisos del operador** y control de acceso centralizado (09-01); **validación de precio y total para el operador**; **evento de cambio de precio del producto** | USR-02, ITM-02, EVT-05, PED-05, CLI-02, PRC-03 | RDA-030 **Aceptada el 2026-12-07** (su punto 7 sigue abierto, A-04); migración Clase 1 del evento (`sqlmigrate`) |
| **15 (15-06)** | ~~**Zona «Por Agendar»** del tablero (2026-12-15, RDA-032; iteración redactada). La Épica 15 se ejecuta entre la 08 y la 09~~ ~~**Implementada en local (2026-12-28), sin desplegar**~~ **En producción (2026-12-28, `v15.6-por-agendar`)** | TAB-03 | Épica 08 completa y 15-05; `DESIGN.md` actualizado en la 15-01 |
| **10** | **Tablero:** ~~zona «Por Agendar»,~~ **prioridad** (casilla, tablas por zona, tarjeta «Prioritarios atrasados») | PED-08, ~~TAB-03,~~ TAB-06 | Contar `prioridad` en la réplica; propuesta de `DESIGN.md` |
| **10** | **Clientes:** teléfono válido para WhatsApp, avisos de repetidos por RUT o teléfono | CLI-01 | RDA-023 |
| **10 (10-03)** | **Cotizaciones: cotizador por medidas** (2026-12-13, iteración redactada, decisiones resueltas): cálculo sin cliente, ancho y alto en cm que pasan al pedido, descuento global de 5 a 20 %, dato «% bajo el precio base» | COT-08 a COT-11 | **RDA-031**; precondición de la Épica 10 (Épicas 07 y 08); iteración «Cotizaciones y conversión» de la Épica 14 desplegada; iteración «Productos» de la Épica 14 desplegada y precios ingresados (COT-12); dueño con todos los precios ingresados |
| **07** | ~~**Cantidad con tres decimales redondeada en silencio**~~ **Resuelto en la `v7.3-cantidades-decimal` (2026-12-16; fila marcada en la 07-04, D8)** | ITM-05 | AUD-02-015, 07-02 (resuelta) |
| **Sin épica** | Mejorar el flujo de estados del pedido (Terminado / Entregado) | PED-07 | Propuesta fuera de alcance |
| **Cancelada** | «Sacar `ENTREGADO` del tablero» | TAB-02 | — |

**Orden sugerido dentro de la Épica 14** (sin fijar números): fecha de entrega y pagos primero (sin RDA, comportamiento ya decidido); productos; después cotizaciones y reabrir, que dependen de la RDA-029 (aceptada; faltan sus puntos 8 y 9).

---

## 13. Brechas del borrador v0: cómo quedaron

| # | Brecha | Estado |
| :- | :----- | :----- |
| B-01 | Neto o bruto en la cotización | **Resuelta** (2026-12-07): cotización neta, pedido bruto → RDA-029 |
| B-02 | IVA en los pagos | **Resuelta**: el cliente paga el total con IVA; el pedido nace bruto (PAG-05) |
| B-03 | `ENTREGADO` sin botón | **Resuelta**: «Terminado» es entregado y `ENTREGADO` no se usa (PED-07) |
| B-04 | Deudas que desaparecen con `ENTREGADO` | **Sin efecto**: `ENTREGADO` no se usa (TAB-02, TAB-04) |
| B-05 | Estados de cotización sin uso | **Resuelta**: Borrador, Aceptada y Vencida calculada (COT-01) |
| B-06 | «Hoy» en UTC | **Cerrada**: implementada en la 06-01 (GEN-03) |
| B-07 | Valor de venta de solo lectura | **Resuelta**: el total siempre es la suma de los ítems (PED-03) |

---

## 14. Abiertos que no bloquean

No son decisiones tomadas: son detalles que se resuelven al redactar la iteración correspondiente. **Ningún agente los decide por su cuenta.**

| # | Abierto | Dónde se resuelve |
| :- | :------ | :---------------- |
| A-01 | Un ítem con **precio $0 o negativo**: el servidor hoy lo acepta (el producto no puede ser $0, pero el ítem se edita). **(2026-12-24, cliente, por medio del desarrollador) El ítem de $0 es legítimo: hay ítems gratis.** Sigue abierto solo el precio **negativo** **(2027-01-01, desarrollador, dicho) Resuelto para el operador:** el negativo se rechaza y el $0 solo entra si el catálogo es $0 o la línea ya estaba (ITM-02). **Para el superusuario no cambia nada** | Épica 14 / 09, con ITM-02 |
| A-02 | Editar un pedido de modo que su total quede **por debajo de lo ya pagado** (saldo negativo sin ser un pago) | Paquete de pagos |
| A-03 | ¿El servidor debe exigir `TERMINADO` para reabrir, y qué prioridad nace en un pedido reabierto o convertido? | Iteraciones de PED-06 y PED-08 |
| A-04 | ~~¿Puede un operador **eliminar una cotización** o **editar un pago**? (el segundo está inferido como sí)~~ **Resuelto (2027-01-01, desarrollador, dicho):** no elimina cotizaciones y sí edita pagos | RDA-030, punto 7 (resuelto), 09-01 |
| A-05 | Cómo se calculan los **ítems del pedido convertido** (precio bruto del catálogo o neto × 1,19 por línea) y qué redondeo usa el IVA del PDF | RDA-029, punto 8 (abierto; recomendada: neto × 1,19 redondeado por línea) |
| A-06 | El servidor valida el **método de pago** contra las opciones válidas (hoy toma cualquier texto) | Paquete de pagos |
| A-07 | ~~**Primera ejecución automática** del respaldo, prevista el **2026-12-15**~~ **Resuelto el 2026-12-15 (dicho):** ocurrió, con un respaldo con origen «Mantención diaria»; el tiempo de la petición del panel no se midió | Registro de pendientes |
| A-08 | Conteos en la réplica, **solo lectura y aprobados el 2026-12-07**: productos en $0, pedidos con saldo negativo, pedidos sin fecha de entrega, valores de `prioridad` | Antes de cada iteración que los usa |
| A-09 | Pedidos y cotizaciones **antiguos con precios brutos** cargados bajo «neto» (cotizaciones ya existentes): qué se hace con ellas | RDA-029, punto 9 (abierto) |
| A-10 | ~~**Redondeo de la superficie** del cotizador: `cantidad` guarda dos decimales y una superficie puede tener cuatro~~ **Resuelto el 2026-12-13 (dicho): se redondea a dos decimales**, sin columna extra (COT-09) | — |
| A-11 | ~~Cómo se cumple COT-12~~ **Resuelto el 2026-12-13 (dicho): opción A** (neto ingresado, el formulario propone el neto desde el precio con IVA deseado), para **todo el catálogo**. Sin escala de precios (RDA-031) | — |
| A-12 | El dato «% bajo el precio base» (COT-11): ~~¿incluye el descuento global?~~ **sí (2026-12-13)**. ¿Reemplaza también el aviso del 15 % en los pedidos (ITM-03)? ~~**Sigue abierto.**~~ **Resuelto el 2026-12-24 (desarrollador, dicho): no; en los pedidos se mantiene el aviso** (08-10; coincide con C-07). El redondeo hacia abajo de COT-12 se extiende **solo al reparto del descuento** (2026-12-13); el subtotal por línea (ITM-06) y el IVA (GEN-02) no cambian | Épica 08 (aviso del 15 %) |

---

## 15. Índice para agentes: antes de tocar X, lee Y

| Si vas a tocar… | Lee antes | Y nunca, sin consultar… |
| :-------------- | :-------- | :---------------------- |
| `items_json`, precios de ítems, `index.js` | ITM-01 a ITM-07, PED-03, GEN-07 | aplicar la validación de precio al superusuario o forzar «valor = suma» en el servidor para él; cambiar el redondeo por línea |
| `valor_venta`, `valor_total`, IVA | GEN-02, PED-03, COT-02, COT-05, PRC-02, RDA-029 | cambiar neto/bruto o la tasa del IVA |
| Pagos, abono inicial, `estado_pago` | PAG-01 a PAG-08, GEN-04, GEN-07 | escribir pagos sin `actualizar_estado_pago_pedido`; hacer que un pago cambie el estado operativo |
| Eliminar pedido o pago | PED-05, EVT-01, USR-02 | pasar `Pago.pedido` a `PROTECT` o quitar la confirmación `ELIMINAR` |
| Reabrir o duplicar | PED-06, GEN-05 | copiar pagos |
| Estados del pedido | PED-07, TAB-02 | restringir transiciones, agregar pantallas para `ENTREGADO` o quitarlo del modelo |
| Prioridad, tablero, panel | PED-08, TAB-01, TAB-03, TAB-06, GEN-03 | cambiar qué cuenta como crítico, urgente, deuda o riesgo; borrar la columna `prioridad` |
| Cotizaciones y conversión | COT-01 a COT-07, ITM-04, RDA-029 | cambiar el texto del IVA del PDF, agregar estados o convertir una vencida |
| Cotizador por medidas, descuento global | COT-08 a COT-12, ITM-01, ITM-06, PED-03, BD-01, RDA-031 | crear una escala de precios por volumen o una tabla nueva; crear un cliente «mostrador»; dejar que un operador aplique el descuento; fijar los porcentajes del descuento en la columna; cambiar el redondeo por línea o el del IVA |
| Productos | PRC-01 a PRC-03, ITM-04, EVT-05 | quitar el `PROTECT`, ocultar o archivar productos |
| Clientes | CLI-01, CLI-02 | volver a `CASCADE`, bloquear por duplicado o borrar con historial |
| Fechas («hoy», entrega, emisión) | GEN-03, PED-02, PED-06, COT-03, COT-05 | volver obligatoria una columna (Clase 3) o usar `timezone.now().date()` |
| Permisos, vistas nuevas | USR-01, USR-02, RDA-017, RDA-030 | dejar una vista sin `@login_required` o restringir solo en la interfaz |
| Eventos | EVT-01 a EVT-05 | guardar nombres, montos o precios en un evento |
| Respaldo y restauración | RES-01, RES-02 | restaurar sin respaldo de emergencia válido; borrar respaldos por tu cuenta |
| Modelos y migraciones | BD-01, GEN-07 | escribir una migración de Clase 3 o poner una regla de negocio como restricción de columna |

---

## 16. Preguntas del borrador v0: respuestas del 2026-12-07

Respondidas por el dueño y dichas por el desarrollador. Las que cambian una respuesta anterior están marcadas.

| # | Respuesta | Reglas |
| :- | :-------- | :----- |
| C-01 | «Terminado» es entregado; `ENTREGADO` no se usa. Se mejorará el flujo más adelante | PED-07, TAB-02 |
| C-02 | Solo Borrador, Aceptada y Vencida (calculada). No se convierte una vencida. Sí se puede borrar una aceptada | COT-01, COT-04 |
| C-03 | El cliente paga el total con IVA; el pedido nace bruto. *Cambia la respuesta a del 2026-11-18* | PAG-05, COT-05 |
| C-04 | Sin efecto: `ENTREGADO` no se usa | TAB-04 |
| C-05 | El total siempre es la suma de los ítems; un descuento se hace con el precio del ítem, y solo un superusuario lo cambia | PED-03, ITM-02 |
| C-06 | Cotización: neto, con PDF neto, IVA y bruto. Pedido: bruto | ITM-04, PRC-02 |
| C-07 | El aviso del 15 % se mantiene; el precio lo edita solo un superusuario. *Cambia la respuesta d del 2026-11-18* | ITM-02, ITM-03 |
| C-08 | No se ocultan productos ni se archivan clientes antiguos | PRC-03, CLI-02 |
| C-09 | Computadores | USR-02 |
| C-10 | Sí: se marcarán pedidos prioritarios | PED-08 |

**Otras respuestas del 2026-11-18 que cambiaron:** la respuesta 2 (reabrir copia ítems con precio histórico) pasa a precio actual del catálogo (PED-06); las respuestas 7 y c («`ENTREGADO` sale del tablero») quedan sin efecto (TAB-02).

---

## 16 b. Cotizador por medidas: respuestas y decisiones del 2026-12-13

Respuestas del dueño y decisiones del desarrollador, dichas por él.

| # | Respuesta o decisión | Reglas |
| :- | :------------------- | :----- |
| Q-01 | **Dueño:** el cotizador calcula sin cliente y lo pide al guardar o generar el PDF | COT-08 |
| Q-02 | **Dueño:** descuento global de 5, 10, 15 o 20 % (máximo 20 %), solo superusuario, sobre el neto; al convertir se reparte en cada ítem | COT-10 |
| Q-03 | **Dueño:** el dato de cuánto baja un precio se compara contra el **precio base**; es informativo, con un color único | COT-11 |
| Q-04 | **Dueño:** las medidas **pasan al pedido** | COT-09 |
| Q-05 | **Dueño:** no habrá productos en $0 al desplegar el cotizador | COT-12 |
| Q-06 | **Dueño:** acepta precios con IVA no exactos; si hay que elegir, **hacia abajo** ($16.499 en vez de $16.501). Entendió que $1 no altera las estadísticas | COT-12 |
| Q-07 | **Desarrollador:** **sin escala de precios por volumen** («tramos» del HTML): no se agrega tabla; la reemplaza el descuento global. Más porcentajes, si el dueño los pide, se conversan | COT-10, RDA-031 |
| Q-08 | **Desarrollador:** A-11 = **A**: el catálogo se ingresa neto y el formulario propone el neto desde el precio con IVA deseado | COT-12 |
| Q-09 | **Desarrollador:** superficie redondeada a dos decimales; precio con descuento al convertir, hacia abajo; el «% bajo el precio base» incluye el descuento; el metro lineal no pide medidas. Con eso se redacta la **10-03** | COT-09 a COT-11 |
| Q-10 | **Desarrollador:** el dato «% bajo el precio base» va en **fucsia**; la pantalla de cotización muestra primero los productos y al final el cliente; el formulario de pedido usa el mismo componente de medidas, sin descuento (D5 a D7 de la 10-03) | COT-08, COT-09, COT-11 |

## 17. Qué se verificó y qué no

- **Código:** `main` = `1af6e66`, clon de solo lectura. Se leyeron `models.py` **(2026-12-16: archivo único anterior a la `v7.4`; hoy es el paquete `pedidos/models/`, ver la nota del encabezado)**, `forms.py`, `views.py`, `validadores.py`, `eventos.py`, `mantencion.py`, `utils.py`, `admin.py`, `static/pedidos/js/index.js` y las plantillas citadas (en las partes citadas, no completas). No se ejecutó nada.
- **Pruebas:** se verificó que existan los archivos, las clases y los métodos que se citan (`pedidos/tests/`); **no se ejecutaron** y no se comprobó qué fijan exactamente. Las pruebas que fijan el comportamiento viejo (precio histórico al reabrir, el servidor que acepta cualquier precio, el abono a un pedido de $0) deberán cambiar con su iteración.
- **Referencias de línea:** valen para `1af6e66`. La 07-01 (modularización de las vistas) está ejecutada en local y aún sin desplegar: cuando llegue a `main`, las referencias a `views.py:NNN` apuntarán a otro archivo y otra línea. **(2026-12-16)** Ya no citan `views.py`: apuntan al módulo y la función actuales (ver la nota del encabezado).
- **Producción:** nada. Los conteos de A-08 los hace el desarrollador en la réplica.
- **Respuestas del dueño:** se toman como las dijo el desarrollador; el asistente nunca habló con el dueño.
- **Documentos de planificación:** la lectura del clon puede ir atrasada respecto de la última sincronización del proyecto.
- **v1.1 (2026-12-13):** se editó sobre la copia que entregó el desarrollador ese día. El HTML del dueño se leyó completo; el código **no** se volvió a leer para esta versión.
- **v1.2 (2026-12-15):** para TAB-03 se leyó `pedidos/views/trabajo_semanal.py` en `main` = `e20300c`. Las demás referencias no se volvieron a verificar.