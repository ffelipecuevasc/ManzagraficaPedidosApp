# Iteración 07-04 · Deuda técnica menor

- **Estado:** **Terminada (2026-12-17). Desplegada como `v7.5-deuda-tecnica-menor` (etiqueta anotada con objeto `d3b5e3f` sobre `472e5ee`; partida y retroceso `v7.4-modelos-dominio`, no usado) y verificada en producción en lo que se observó [consola, dicho]; con dos advertencias: el arranque en el borde alto (`aplicacion_lista` 0,67 s, segunda muestra seguida) y ninguna operación real del negocio observada. El cierre lo decidió el desarrollador [dicho]. Con ella se cierra la Épica 07.** Resultado en «Resultado del día 0 en producción», al final, y en la [bitácora de ejecución](../../99_bitacora/epica-07-arquitectura-codigo/bitacora-07-04-ejecucion.md). ~~**En revisión (2026-12-17): ejecutada en local, pasos 0 a 18; sin commit, etiqueta ni despliegue.** Faltan el despliegue, el día 0 y el cierre de la Épica 07 (del desarrollador); no está `Terminada`. Resultado en «Resultado de la ejecución», al final.~~ ~~**En curso (2026-12-17): inicio aprobado por el desarrollador, supuestos S1 a S6 aprobados y P1 a P6 resueltas (todas las recomendadas; D7 corregida); ejecución en local, sin commit, etiqueta ni despliegue.**~~ Dos correcciones documentales previas al paso 0: D7 (destinos) y la cifra de clientes (872, no 722). Detalle en «Resultado de la ejecución» (se escribe al cerrar) y en la [bitácora de ejecución](../../99_bitacora/epica-07-arquitectura-codigo/bitacora-07-04-ejecucion.md). ~~**Pendiente (redactada el 2026-12-17; solo documentos).** Las decisiones **D1 a D8 están resueltas** (dichas por el desarrollador el 2026-12-17) y las **P1 a P6 están abiertas** (`PENDIENTE_DESARROLLADOR`, ver «Decisiones nuevas»): **P1, P2 y P3 hay que resolverlas antes de ejecutar los pasos 3, 6 y 7**. No se ha ejecutado nada: ni código, ni pruebas, ni migraciones, ni commit, etiqueta o despliegue. Espera la aprobación de inicio del desarrollador.~~
- **Épica:** 07 · Arquitectura del código ([definición](definicion-epica-07.md)). **Es la última iteración de la épica:** al terminarla (despliegue y día 0 hechos) la Épica 07 pasa a `Terminada` y el trabajo sigue en la Épica 08 (ver «Cierre de la Épica 07»). **(2026-12-17) Hecho: la 07-04 está `Terminada` y la Épica 07, cerrada.**
- **Fase del plan:** 6, subfase 6.6 (RDA-014; antes 06-06)
- **Hallazgos que cierra:** AUD-01-017 (clientes sin paginación) y AUD-02-012 (admin de los modelos de negocio). **Avanza, sin cerrar:** AUD-01-024 (solo la ruta numérica de la raíz; el resto de la nomenclatura queda como está, D3) y AUD-01-026 (la sincronía de `estado_pago` queda fijada con una prueba; la doble fuente de verdad sigue diferida en la 13-05). **No cierra AUD-02-013** (sale de la 07-04, D7) ni toca AUD-02-004 (ya `Resuelto` en el código por la 03-03; esta iteración solo agrega una prueba).
- **Clase de migración:** ninguna. No se crea, edita ni aplica una migración; `makemigrations --check --dry-run` sigue diciendo `No changes detected`.
- **Requiere respaldo previo al despliegue:** no (no cambia el esquema ni los datos). El respaldo de los días 1 y 15 sigue su curso.
- **Etiqueta propuesta** (convención de `despliegue.md`, sección 1): **`v7.5-deuda-tecnica-menor`** (D1). Partida y retroceso: `v7.4-modelos-dominio`. **Un solo despliegue**, sin migraciones, `pip` ni `collectstatic`.
- **Depende de:** 07-01, 07-02 y 07-03 `Terminadas` (desplegadas como `v7.1` a `v7.4`).
- **La esperan:** la Épica 08 (precondición: Épica 07 completa, `definicion-epica-08.md`) y, a futuro, las iteraciones de la Épica 14 que toquen pedidos y pagos (nacerán sobre la ruta nueva `pedidos/<n>/` y sobre una prueba que ya vigila `estado_pago`).
- **Redactada:** 2026-12-17 ([bitácora de redacción](../../99_bitacora/epica-07-arquitectura-codigo/bitacora-07-04-redaccion.md)). **Base de las mediciones:** `main`, commit `a282323`, árbol limpio.

## Objetivo

Cerrar la Épica 07 con la deuda técnica menor que la definición reunió en esta iteración, **en un solo despliegue** (D1): paginar la lista de clientes (hoy trae los 872 de una vez), mover el detalle del pedido de `/<n>/` a `pedidos/<n>/` con una redirección permanente para los enlaces antiguos, fijar con una prueba que `estado_pago` sigue a los pagos, dejar el admin de los modelos de negocio sin atajos y en solo lectura, fijar el criterio de idioma del código y limpiar cuatro asuntos menores (`PedidoForm` con `fields`, un docstring desactualizado, los tres `@dataclass` y una fila de ideas ya resuelta).

A diferencia de la 07-01, 07-02 y 07-03, **esta iteración no es una refactorización pura**: tres de sus cambios se ven (la lista de clientes, la dirección del detalle del pedido y el admin). El criterio de «cero cambios» vale solo para lo invisible (D8, D4); para lo visible, el criterio es el comportamiento descrito en cada paso.

## Cómo se lee este documento

- **[verificado]:** lo medí o leí en el repositorio el 2026-12-17, en `main`, commit `a282323`, con el comando o el archivo que se cita.
- **[medido]:** salió de un script de solo lectura que corrí en la carpeta temporal del agente (fuera del repositorio), con la base de pruebas (MySQL local en Docker, destruida al terminar) y **datos inventados**: nunca la réplica ni producción. Las cifras son de este equipo, no del servidor.
- **[documento]:** consta en otro documento del repositorio, que se cita. Las cifras de producción que cita son de ese documento y llevan su marca original ([consola], [dicho]).
- **[dicho]:** lo afirmó el desarrollador en el encargo de esta redacción (2026-12-17).
- **[derivado]:** cálculo mío sobre datos verificados.
- **[inferido]:** deducción mía, razonada pero **no comprobada**.
- Los nombres de archivos, módulos, funciones y pruebas nuevos son **propuestas**: se fijan al ejecutar y quedan en la bitácora. Lo que no se negocia es lo que dice «idéntico» o «exactamente».

## Qué pasa hoy (evidencia)

### E1. La lista de clientes no tiene paginación (AUD-01-017) [verificado y medido]

- `lista_clientes` (`pedidos/views/clientes.py:17-45`) anota cada cliente con `Count('pedido')`, aplica la búsqueda (`nombre`, `email` o `teléfono` con `icontains`) y entrega **todos** los clientes a la plantilla. Hace además dos consultas más: los clientes activos (`filter(total_pedidos__gt=0).count()`) y el «principal» (`order_by('-total_pedidos').first()`).
- **Tamaño real:** ~~722 clientes al 2026-10-20 [documento: `linea-base-produccion.md`] → 73 páginas de 10~~ **(corregido el 2026-12-17, al iniciar la ejecución) 872 clientes en producción** [consola, 2026-11-27: `evidencia-14-04.md`, fila «Producción: clientes y cotizaciones» y paso C.11, «872 de 872»; verificado en documentos] → **88 páginas de 10** (872 ÷ 10, hacia arriba) [derivado]. El 722 es de la línea base del 2026-10-20 (`linea-base-produccion.md`) y quedó atrasado: la redacción lo usó sin buscar una cifra más reciente.
- **Medida local de la redacción, con 722 inventados** (la cifra vieja; la medida con 872 inventados está en «Resultado de la ejecución») (722 clientes y 430 pedidos inventados, cliente de pruebas de Django, mediana de 3 peticiones): **5 consultas** (la sesión, el usuario, la lista, los activos y el principal), **2.080.440 bytes de HTML (≈ 2,08 MB)** y **≈ 146 ms**. Con `?busqueda=a` el resultado es el mismo: 5 consultas y 722 filas, porque la búsqueda inventada coincide con todos [medido].
- **No hay orden.** `Cliente` no declara `Meta.ordering` (`models/clientes.py`) y la vista no llama a `order_by` salvo para el principal. Las 722 filas de esa medida llegaron en **id ascendente** en el MySQL local [medido], pero MySQL no lo garantiza con un `GROUP BY` ([inferido]). **Paginar sin orden da páginas inestables** (una fila puede repetirse o faltar entre páginas) y Django lo avisa con `UnorderedObjectListWarning` [derivado de la documentación de Django 6.0; se comprueba en el paso 2]. Hay que fijar un orden: es P2.
- **El `top_cliente` también carece de desempate:** con dos clientes empatados en pedidos, el «principal» queda a elección de MySQL (en la medida local el principal tenía 6 pedidos y era único) [inferido].
- **Plantilla (`cliente_list.html`, 147 líneas):** la tarjeta de total usa `{{ clientes|length }}` (línea 20), la de activos `{{ clientes_activos }}` (25) y la del principal `top_cliente.nombre` y `top_cliente.total_pedidos` (30-35); las filas arrancan en la 77; el formulario de búsqueda usa `name="busqueda"` (≈ 50). **Con paginación, `clientes|length` pasaría a contar solo la página:** la tarjeta debe leer el total del paginador (D2: los totales cubren todos los clientes filtrados).
- **`clientes_nuevos: 0  # Placeholder`** (`views/clientes.py:41`) **no se lee en la plantilla ni en ninguna parte** (`git grep`: solo aparece en la vista) [verificado]: es contexto muerto (supuesto S5).
- **Las otras cuatro listas ya paginan de a 10** [verificado]: productos (`order_by('-fecha_ingreso')`), cotizaciones (`-created_at`), pagos (`-id`) y pedidos (selector, `-fecha_solicitud` por defecto). Tienen **dos marcados distintos**: `producto_list.html:129-145` («Página X de Y» y «Anterior/Siguiente», con `&busqueda={{ busqueda }}`) y el de `pedido_list.html:233-254` y `cotizacion_list.html:158-179` (con `request.GET.busqueda` y `estado`). **`DESIGN.md` no define un componente de paginación** (búsqueda de «paginaci…», «Anterior» y «Siguiente»: sin resultados) [verificado]; el paso 7 lo lee igual por los estilos de la lista.
- **Defecto latente en los tres enlaces de página existentes** [inferido, no probado en navegador]: escriben `&busqueda={{ busqueda }}` sin `|urlencode`. Django escapa el valor para HTML pero no lo codifica para una URL: un texto con `&`, `#` o `+` pierde parte de la búsqueda al pasar de página. La lista nueva usará `|urlencode`; las tres existentes quedan **fuera** y se anotan como propuesta (registro, sección 4).
- **Lo que la lista de clientes no hace hoy y sigue sin hacer:** los botones «Filtros» y «Exportar» de la plantilla no tienen acción (fuera de alcance).

### E2. La única ruta numérica en la raíz (AUD-01-024, parte) [verificado]

- `pedidos/urls.py:14`: `path('<int:pk>/', views.detalle_pedido, name='detalle_pedido')`. Es la **única** de las 41 rutas de `pedidos/urls.py` que empieza con un conversor [verificado por lectura del archivo; el inventario de `test_acceso.py` cuenta 41 nombres, línea 86].
- `reverse('detalle_pedido', args=[7])` da `/7/` [medido]. Otras rutas del detalle: `productos/<int:pk>/`, `cotizaciones/detalle/<int:pk>/`, `pagos/detalle/<int:pk>/`.
- **Quién usa `detalle_pedido`** [verificado con `git grep`]: **12 usos de `{% url 'detalle_pedido' … %}` en 9 plantillas** (`estadisticas_pagos`, `pago_confirm_delete`, `pago_detail`, `pago_form` ×2, `pago_list`, `pedido_confirm_delete`, `pedido_duplicar`, `pedido_list` y `trabajo_semanal` ×3) y **8 `redirect('detalle_pedido', …)`** en tres vistas (`cotizaciones.py`, `pagos.py` y `pedidos.py`). Todos resuelven por nombre: **no cambian**. En `pedidos/static` y en las plantillas no hay una dirección `/<n>/` escrita a mano (la búsqueda de `href="/…` no devolvió nada).
- **Quién la escribe a mano:** **26 líneas en 11 archivos de pruebas** (`/{pk}/` y `/999999/`: `test_pedidos.py` 9, `test_sanitizacion_html.py` 4, `test_consultas_por_fila.py` 3, `test_duplicar_items.py` 2, `test_envio_unico.py` 2 y uno cada uno `test_abono_edicion`, `test_acceso`, `test_cotizaciones`, `test_errores`, `test_eventos_negocio` y `test_fechas`), más **8 líneas del script** `scripts/diagnostico/consultas_por_pagina.py` (362, 364, 366, 368, 370, 519, 521 y 524). La línea 88 de `test_script_consultas.py` (`normalizar_ruta('/1234/')`) usa `/1234/` solo como texto de entrada y no cambia. Las tuplas de `test_acceso.py` (`CON_404`) también las usa R20 (`test_regresiones`).
- **El contrato de `test_acceso.py` que obliga a decidir (P1):** `rutas_de_pedidos()` (línea 56) llama a `reverse(patron.name, …)` por **cada** patrón de `urlpatterns`, así que **una ruta sin nombre rompe el ayudante**; además `test_el_inventario_sale_del_resolvedor` exige exactamente 41 nombres distintos, `test_anonimo_es_redirigido_al_acceso_salvo_rutas_publicas` exige que toda ruta no pública redirija al acceso, y `test_cubre_todas_las_rutas_con_pk` compara las rutas que contienen `/1/` con las tuplas escritas.
- **`pedidos/<int:pk>/` no choca** con `pedidos/nuevo/`, `pedidos/lista/`, `pedidos/trabajo-semanal/` ni `pedidos/estadisticas/`: el conversor `int` no captura texto [verificado por lectura de las rutas].
- **El resto de la nomenclatura (AUD-01-024), inventariado y sin cambio por D3** [verificado]: (a) las acciones del pedido viven en `pedido/…` (singular: `pedido/editar/<pk>/`, `pedido/eliminar/<pk>/`, `pedido/duplicar/<pk>/`, `pedido/<pk>/cambiar/<estado>/`) mientras la lista, la creación y las estadísticas viven en `pedidos/…` (plural); (b) el detalle tiene cuatro formas (`<pk>/`, `productos/<pk>/`, `cotizaciones/detalle/<pk>/`, `pagos/detalle/<pk>/`); (c) el PDF va en `cotizaciones/<pk>/pdf/`; (d) «nuevo» y «nueva» según el género, y `pagos/ingresar/` donde las demás dicen «nuevo». La 07-04 mueve **solo** (b) en lo que toca al pedido.

### E3. `estado_pago`: doble fuente de verdad (AUD-01-026, AUD-02-004) [verificado]

- `estado_pago` se guarda en `Pedido` (`models/pedidos.py:38`) y también se deriva de los pagos. Lo escribe `actualizar_estado_pago_pedido` (`services/pagos.py:16-28`), **llamada en 7 puntos**: `registrar_pago` (43), `modificar_pago` (61 y 64, el pedido nuevo y el anterior), `eliminar_pago` (83), `crear_pedido` con abono (`services/pedidos.py:78`), `editar_pedido` (107) y `convertir_cotizacion` con abono (`services/cotizaciones.py:129`). Sin abono, `crear_pedido` fija `PENDIENTE` (línea 50), y `duplicar_pedido` y `convertir_cotizacion` sin abono dejan el valor por defecto (`PENDIENTE`).
- **Ya existe el oráculo:** `ayudas.estado_pago_esperado` (`pedidos/tests/ayudas.py:106`, 02-04): `PAGADO` si `valor_venta − pagado ≤ 0`, `PARCIAL` si hay pagos, `PENDIENTE` si no; suma los pagos en Python, sin usar el modelo ni el servicio. Lo usan R10, R11 y R12 (`test_regresiones.py:300-334`), que prueban **cada escritura por separado**. `test_fronteras_transaccionales.py` tiene 15 menciones de `estado_pago` que no leí una por una. **No encontré una prueba que encadene las escrituras de un mismo pedido y compare tras cada una** [verificado en R10 a R12; el resto, no].
- **Filas históricas:** 610 de 870 pedidos estaban desincronizados al 2026-10-20 [documento: AUD-02-004, medición de producción de esa fecha]; la decisión 6-A de la 03-03 **no las repara** y D4 la mantiene.
- **El admin muestra `estado_pago` editable** en el formulario de cambio de `PedidoAdmin` (la clase no declara `fields` ni `readonly_fields`) [derivado de `admin.py:15-21`]. Queda fuera (propuesta, registro sección 4).
- **Caso de borde que la prueba no debe esconder** [derivado, no probado]: con `valor_venta = 0` y sin pagos, el oráculo dice `PAGADO` y `crear_pedido`, `duplicar_pedido` y `convertir_cotizacion` sin abono dejan `PENDIENTE`. En producción no hubo pedidos de $0 al 2026-10-20 [documento: AUD-02-004], y la regla del $0 es `PENDIENTE_CLIENTE` (registro, fila de la decisión 6-A). **La prueba usa valores mayores que cero** y el caso queda como propuesta.

### E4. El admin de los modelos de negocio (AUD-02-012) [verificado y medido]

- **Registrados (4 de 10):** `Cliente`, `Pedido`, `Producto` y `RegistroEvento`. **Sin registrar:** `Pago`, `ItemPedido`, `Cotizacion`, `ItemCotizacion`, `HistorialBD` y `SecuenciaFolio`. D5 pide registrar los cinco primeros; **`SecuenciaFolio` (el contador del folio) queda fuera** (supuesto S6).
- **`PedidoAdmin`** (`admin.py:15-21`): `list_editable = ('estado',)` (cambia el estado desde el listado, saltando el servicio `cambiar_estado_pedido` y su evento `pedido_estado_cambiado` [derivado]) y `saldo_pendiente` en `list_display`, que consulta por fila (`total_pagado_real` hace un `aggregate`). **Medido:** el listado con 25 pedidos y `list_per_page = 20` hace **25 consultas para 20 filas** [medido; del desglose, 20 vienen de `saldo_pendiente` por derivación].
- **`RegistroEventoAdmin` (`admin.py:29-60`) es el molde que pide D5:** `has_module_permission` y `has_view_permission` solo para superusuario activo; `has_add_permission`, `has_change_permission` y `has_delete_permission` en `False`; `fields = readonly_fields`. Sus pruebas: `test_admin_eventos.py`, que cuentan consultas con `CaptureQueriesContext`.
- **Quién entra al admin:** el operador (`is_staff=False`, RDA-017) no puede; hoy solo el superusuario. La restricción por superusuario es una segunda barrera [derivado].
- **Cuidado con las consultas por fila:** `Pedido.__str__` y `Cotizacion.__str__` leen el cliente, `ItemPedido.__str__` lee el producto y el pedido (que a su vez lee su `id`, sin consulta) e `ItemCotizacion.__str__` lee el producto (`models/pedidos.py:44, 90` y `models/cotizaciones.py:110, 122`): un listado que muestre esas columnas sin `list_select_related` hace una consulta por fila. Las pruebas del paso 10 fijan que el número de consultas **no crece con las filas**.
- `Cotizacion.detalles` es HTML saneado (04-07): en solo lectura el admin lo escapa y muestra el texto con sus etiquetas, sin ejecutar nada [inferido; se comprueba en el paso 10].

### E5. Idioma del código (D6) [verificado, búsqueda no exhaustiva]

- El código propio está **casi todo en castellano**: módulos (`eventos`, `registro`, `mantencion`, `disco`, `duplicados`, `validadores`, `sanitizar`, `envio_unico`, `limite_acceso`, `senales`), funciones (`registrar_pago`, `lista_clientes`, `tablero_semanal`) y clases (`ResultadoConversion`).
- **Nombres propios en inglés que encontré:** la vista y la ruta `dashboard` (`views/panel.py:15`), `dia_peak` (`selectors/trabajo_semanal.py:39`), el módulo `utils.py`, los paquetes `services/` y `selectors/` (RDA-015), `robots_txt` (el nombre lo fija el protocolo) y el prefijo `api/` (`AGENTS.md`, sección 9). Los sufijos de convención de Django o de Python (`Form`, `Admin`, `Mixin`) se usan junto a nombres en castellano (`ErroresAccesiblesMixin`, `ClienteForm`).
- **Nombres que impone Django o Python:** `Meta`, `save`, `clean`, `handle`, `has_view_permission`, `get_queryset`, `urlpatterns`, `setUp`, `__str__`.
- **D6 no renombra nada existente** (ni modelos, ni `dashboard`, ni `dia_peak`, ni `utils.py`): rige para el código **nuevo y tocado**. Esta iteración toca `urls.py`, `admin.py`, `forms.py`, `views/clientes.py` y las plantillas de clientes, y crea código nuevo (selector, mixin del admin, pruebas): todos esos nombres nacen en castellano. El texto propuesto para `AGENTS.md` está más abajo.

### E6. `PedidoForm` usa `exclude` (D8) [verificado]

- `forms.py:102`: `exclude = ['fecha_solicitud', 'creado_por', 'estado_pago', 'estado', 'prioridad']`. `Pedido` declara 11 campos (`models/pedidos.py`): el formulario expone 6 (`cliente`, `resumen_pedido`, `detalles_pedido`, `imagen_referencia`, `fecha_entrega`, `valor_venta`) más `abono_inicial`, declarado en la clase. **Un campo nuevo del modelo entraría al formulario sin que nadie lo decida** (el origen es la propuesta de la 14-06, registro sección 4).
- **Usos de `PedidoForm`** [verificado con `git grep`]: `crear_pedido` (`views/pedidos.py:68, 89 y 98`) y, por herencia, `PedidoEdicionForm` en `editar_pedido` (124 y 147); `services/pedidos.py` lo recibe ya validado. **Duplicar y convertir no lo usan:** `duplicar_pedido` valida con `ReabrirPedidoForm` (un formulario sin modelo) y `convertir_cotizacion` con `ConversionCotizacionForm`, y arman el `Pedido` con campos explícitos (`services/pedidos.py:149-158` y `services/cotizaciones.py:~96-105`). La revisión que pide D8 queda así: **solo crear y editar** dependen del cambio.
- **La plantilla pinta campo por campo** (`form.cliente`, `form.resumen_pedido`…, `pedido_form.html:67 y 293`): el orden de `fields` no cambia lo que se ve [verificado por búsqueda; no leí la plantilla completa].
- Seis archivos de pruebas nombran `PedidoForm` o `PedidoEdicionForm` (`test_dinero`, `test_fechas`, `test_fronteras_transaccionales`, `test_limites_subida`, `test_sanitizacion_html` y `test_servicios_pedidos`).
- Fuera de D8, **`ClienteForm` usa `fields = '__all__'`** (`forms.py:71`) sobre un modelo de 4 campos: se anota como propuesta, no se cambia.

### E7. El docstring y los tres `@dataclass` (D8) [verificado]

- **Docstring** de `ConversionCotizacionForm` (`forms.py:175-180`): dice «El estado de la cotización lo comprueba la vista, dentro de la transacción». Desde la 07-02 lo comprueba el servicio `convertir_cotizacion` (`services/cotizaciones.py:77`; el desenlace `YA_ACEPTADA` sale en la línea 88). Es código de `pedidos/` (edición permitida sin consulta); la 07-02 lo dejó anotado para esta iteración.
- **Los tres `@dataclass`:** `ResultadoConversion` (`services/cotizaciones.py:33`, 4 campos, 3 desenlaces), `ResultadoEliminacionPedido` (`services/pedidos.py:28`, 2 campos, 3 desenlaces) y `TableroSemanal` (`selectors/trabajo_semanal.py:15`, 4 campos: un grupo de `QuerySet`s, un solo desenlace). **La regla de la 07-02** («`dataclass` solo en conversión y eliminación de pedido», D7 de la 07-02; iteración 07-02, forma de los servicios, punto 2) **nombra solo las dos primeras y habla de servicios, no de selectores** [verificado y derivado]: `TableroSemanal` queda fuera de la letra de la regla.
- **Costo de importación medido en la 07-02** [documento: bitácora de ejecución de la 07-02, pasada 4, microprueba]: 0,42 ms por `@dataclass`, 0,12 ms por `NamedTuple`, 0,006 ms por clase simple. Los tres suman ≈ 1,3 ms [derivado]; el efecto atribuible en el servidor no se pudo medir en ninguna de las iteraciones anteriores.
- Hay además **9 `@dataclass` anteriores a la 07-02** fuera de `services/` y `selectors/` (`base_datos.py` 2, `disco.py` 2, `duplicados.py` 2, `mantencion.py` 2 y `utils.py` 1): no los cubre la regla de la 07-02 y quedan fuera.

### E8. La fila de ideas de `logica-de-negocio.md` (D8) [verificado]

- Sección 12 («Mapa de destinos»), línea 465: `| **07** | **Cantidad con tres decimales redondeada en silencio** | ITM-05 | AUD-02-015, 07-02 |`. **AUD-02-015 ya está resuelta** en la `v7.3-cantidades-decimal` (la línea 47 del mismo documento lo dice). La fila se marca resuelta; **no se amplía ITM-05 ni se toca el cotizador.**

### E9. AUD-02-013 sale de la 07-04, con los destinos que dicen los documentos (D7, corregida el 2026-12-17) [verificado]

~~D7, como se redactó: `ENTREGADO` fuera del tablero y del panel va a la Épica 14; la zona sin fecha y la fecha obligatoria van a la Épica 10.~~ **Corrección del desarrollador (2026-12-17, al aprobar el inicio): AUD-02-013 sale de la 07-04, pero los destinos son los de los documentos vigentes, sin cambiarlos:** `ENTREGADO`, TAB-02 cancelada (**sin destino**); zona sin fecha, **15-06**; fecha obligatoria, **Épica 14**. Esta iteración **no toca** esos destinos. Lo que dicen los documentos:

| Tema | Lo que dijo la redacción de D7 [superado] | Destino vigente [verificado en documentos] |
| :--- | :---------------------------------------- | :----------------------------------------- |
| `ENTREGADO` fuera del tablero y del panel | Épica 14 | **TAB-02 está cancelada desde el 2026-12-07**: el dueño usa «Terminado» como entregado y `ENTREGADO` no se usa; «no se hace la iteración "sacar ENTREGADO del tablero"» (`logica-de-negocio.md`, TAB-02; registro, sección 2) |
| Zona sin fecha («Por Agendar») | Épica 10 | **Épica 15, iteración 15-06** desde el 2026-12-15 (RDA-032): TAB-03, `iteracion-15-06-zona-por-agendar.md` y `auditoria-tecnica.md` («AUD-02-013, la parte de los pedidos sin fecha: 15-06») |
| Fecha de entrega obligatoria | Épica 10 | Fila de la **Épica 14** en el mapa de destinos (PED-02 y COT-05: «obligatoria, vacía y desde mañana al crear y convertir») |

No hay nada que reconciliar: **P6 se resolvió** corrigiendo D7 (ver «Decisiones nuevas»). La nota fechada de la definición, el registro y esta iteración dicen ahora lo mismo que los documentos de destino.

### E10. Lo que esta iteración no toca [verificado en documentos]

| Tema | Dónde está | Qué hace la 07-04 |
| :--- | :--------- | :---------------- |
| Cotizador por medidas (RDA-031; 10-03) | Épica 10 | Nada. No se toca el cotizador ni se amplía ITM-05 |
| Doble fuente de `estado_pago` (Clase 3) | 13-05 | Nada: solo una prueba (D4) |
| AUD-02-013 (`ENTREGADO`, pedidos sin fecha) | Ver E9 | Nada (D7) |
| Neto, IVA y bruto (RDA-029) | Épica 14 | Nada |
| Modelos (`pedidos/models/`), migraciones, estáticos, `requirements.txt` y `settings.py` | — | Nada |
| Reorganizar plantillas | Épica 08 | Solo `cliente_list.html` y su paginación |

## Alcance

1. **Clientes paginados (D2).** De a 10, como las otras listas; la búsqueda se conserva en los enlaces de página; las tarjetas de total, activos y principal cubren **todos** los clientes filtrados, no solo la página.
2. **Ruta del detalle del pedido (D3).** `pedidos/<int:pk>/` con el nombre `detalle_pedido`; la ruta antigua `<int:pk>/` redirige de forma permanente. Los nombres de ruta existentes no cambian. Se ajustan las pruebas y el script con la ruta escrita a mano.
3. **`estado_pago` (D4).** Una prueba que recorra crear con abono, editar el pedido, crear, editar y eliminar un pago, convertir una cotización y duplicar, y compruebe tras cada escritura que `estado_pago` coincide con los pagos. Sin reparar filas históricas (6-A).
4. **Admin (D5).** `PedidoAdmin` sin `list_editable` de `estado` y sin el saldo por fila; `Pago`, `ItemPedido`, `Cotizacion`, `ItemCotizacion` y `HistorialBD` registrados en solo lectura y solo superusuario, como `RegistroEventoAdmin`.
5. **Idioma (D6).** Criterio: castellano para el dominio; inglés solo donde lo imponga Django o Python; rige para código nuevo y tocado; sin renombrar modelos. El texto propuesto para `AGENTS.md` queda en esta iteración (más abajo).
6. **`PedidoForm` con `fields` (D8).** En vez de `exclude`; con la revisión de creación, duplicación y conversión de E6.
7. **Docstring de `ConversionCotizacionForm` (D8).**
8. **Los tres `@dataclass` (D8).** Evaluar con la regla de la 07-02 (P5).
9. **La fila de ideas de `logica-de-negocio.md` (D8).** Marcarla resuelta (E8).
10. **Documentos vivos y cierre de la Épica 07.**

## Fuera de alcance

- AUD-02-013, en todas sus partes (D7).
- Renombrar las demás rutas (E2, puntos a a d), los modelos o cualquier nombre existente por razones de idioma.
- Paginación nueva en otras listas; arreglar el `urlencode` de las tres listas existentes; unificar los dos marcados de paginación (Épica 15, 15-08, «listados»).
- Reparar las filas históricas de `estado_pago`; unificar la doble fuente (13-05); la regla del $0.
- Hacer editable o de solo lectura el campo `estado_pago` en el formulario de cambio de `PedidoAdmin`; registrar `SecuenciaFolio` en el admin.
- `ClienteForm` con `fields = '__all__'`; los botones «Filtros» y «Exportar» de la lista de clientes.
- Migraciones, modelos, servicios (salvo lo que P5 decida sobre los `@dataclass`), `index.js`, estáticos, `requirements.txt` y `settings.py`.
- Todo lo del cotizador (RDA-031) y ITM-05.

## Quién hace qué

| Parte | Agente | Desarrollador |
| :---- | :----: | :-----------: |
| Pasos 0 a 18 en local | Sí | Aprueba el inicio, resuelve P1 a P3 antes de los pasos que dependen de ellas y revisa el diff |
| Revisión de pantallas con Playwright MCP (puerto 8001, base `manzagrafica_e2e`) | Sí, si el MCP está conectado | Si no, revisión manual contra la réplica |
| Pantallas del admin y de `/base_datos/` (solo superusuario; `pruebas.md`, sección 11.9) | No | Sí |
| Datos reales (réplica, puerto 8000) y producción | No | Sí |
| Edición de `AGENTS.md` (texto propuesto de D6) | Propone | Decide y edita |
| Commit, etiqueta, despliegue y día 0 en PythonAnywhere | No | Sí; el agente entrega los comandos |

## Decisiones resueltas (D1 a D8, dichas por el desarrollador el 2026-12-17)

Ninguna contradice una RDA aceptada: D1 aplica la regla de «un despliegue» de la RDA-007 con los límites de más abajo; D2 a D5 y D8 son de mantenimiento; D6 propone un cambio a `AGENTS.md` que decide el desarrollador; D7 reencamina un hallazgo (ver E9 y P6).

- **D1 · Un solo despliegue.** Etiqueta propuesta `v7.5-deuda-tecnica-menor`, retroceso `v7.4-modelos-dominio`, sin migraciones. **Riesgo anotado:** la iteración mezcla cambios **visibles** (lista de clientes, dirección del detalle del pedido, admin) e **invisibles** (`PedidoForm`, docstring, `@dataclass`, prueba de `estado_pago`); si algo falla en producción la causa es menos inequívoca que en la 07-01 a 07-03 (ver «Riesgos»). **El día 0 abre la lista de clientes y un enlace antiguo `/<n>/`.**
- **D2 · Clientes paginados de a 10**, como las otras listas. La búsqueda se conserva en los enlaces y los totales (activos y principal) cubren todos los clientes filtrados.
- **D3 · Solo la ruta numérica de la raíz.** El detalle de pedido pasa a `pedidos/<n>/` y la antigua redirige de forma permanente; **los nombres de ruta no cambian**. Se ajustan las pruebas con ruta escrita a mano.
- **D4 · `estado_pago`: solo una prueba** que recorra crear con abono, editar el pedido, crear, editar y eliminar un pago, convertir y duplicar, y compruebe que coincide con los pagos. **Sin reparar filas históricas (6-A).**
- **D5 · Admin (AUD-02-012).** Quitar de `PedidoAdmin` el `list_editable` de `estado` y el saldo por fila; registrar `Pago`, `ItemPedido`, `Cotizacion`, `ItemCotizacion` y `HistorialBD` en solo lectura y solo superusuario, como `RegistroEventoAdmin`.
- **D6 · Idioma.** Castellano para el dominio; inglés solo donde lo imponga Django o Python; rige para código nuevo y tocado, sin renombrar modelos. El texto propuesto para `AGENTS.md` queda en esta iteración.
- **D7 · AUD-02-013 sale de la 07-04.** ~~`ENTREGADO` fuera del tablero y del panel va a la Épica 14; la zona sin fecha y la fecha obligatoria, a la Épica 10.~~ **Corregida el 2026-12-17: los destinos son los de los documentos vigentes:** `ENTREGADO` (TAB-02 cancelada, sin destino), zona sin fecha en la 15-06 y fecha obligatoria en la Épica 14; no se cambian. Se corrige el alcance 4 de la definición con una nota fechada. Ver E9.
- **D8 · Entran:** `PedidoForm` con `fields` en vez de `exclude` (revisando creación, duplicación y conversión), el docstring de `ConversionCotizacionForm`, evaluar los tres `@dataclass` (regla de la 07-02) y la fila de ideas de `logica-de-negocio.md` que cita AUD-02-015, ya resuelta.

## Decisiones nuevas (P1 a P6, resueltas el 2026-12-17)

**Resueltas por el desarrollador el 2026-12-17, al aprobar el inicio (dichas): P1 A, P2 A, P3 A, P4 A y P5 A (todas las recomendadas) y P6 corregida (D7 con los destinos de los documentos).** Pasadas a «Cerradas» en el registro. Abajo se conservan las opciones como registro.

### P1. Nombre y protección de la ruta antigua `<int:pk>/` (paso 3) · **Resuelta: A**

D3 dice «los nombres de ruta no cambian», pero la ruta que redirige necesita decidir si lleva nombre, porque `rutas_de_pedidos()` (E2) llama a `reverse(patron.name)` en cada patrón.

- **A (recomendada):** nombre nuevo **`detalle_pedido_antiguo`**, envuelta en `login_required` y con `RedirectView(pattern_name='detalle_pedido', permanent=True)`. Un anónimo que abra `/<n>/` va al acceso con `?next=/<n>/`, igual que en el resto de la aplicación, y la regla «toda ruta exige usuario autenticado» no tiene excepción. En `test_acceso.py` el inventario pasa de 41 a 42 nombres y `test_cubre_todas_las_rutas_con_pk` incluye la ruta nueva. Costo: un nombre que se queda hasta que se retire la redirección.
- **B:** sin nombre y sin `login_required`: el ayudante `rutas_de_pedidos()` omite las rutas sin nombre y un anónimo llega al acceso en dos saltos (primero a `pedidos/<n>/`, luego al acceso). Costo: se toca el ayudante y la regla de acceso tiene una excepción.

### P2. Orden de la lista de clientes (paso 6) · **Resuelta: A (`-id`)**

Hoy no hay orden (E1). Hay que fijar uno para que las páginas sean estables, y un desempate para el «principal».

- **A (recomendada):** `-id` (el más nuevo primero), como pedidos (`-fecha_solicitud`), pagos (`-id`), cotizaciones y productos; el cliente recién creado cae en la página 1 (el formulario de «Nuevo cliente» vuelve a la lista). Desempate del principal: el de menor `id`.
- **B:** `nombre` alfabético (y `id` como desempate): más cómodo para buscar entre 872, pero cambia el orden que se ve hoy (id ascendente en la medida local).
- **C:** `id` ascendente, lo más parecido a lo de hoy; los clientes nuevos quedan en la última página (hoy la 88).

### P3. Dónde vive la consulta de la lista de clientes (paso 6) · **Resuelta: A (selector nuevo)**

- **A (recomendada):** un selector nuevo `pedidos/selectors/clientes.py` con la consulta anotada, la búsqueda, el orden y los dos totales, y una guardia como la de `lista_pedidos` (`test_lista_pedidos_no_arma_su_consulta`): la 07-02 dejó las lecturas con lógica en selectores. Costo: un módulo nuevo (≈ 0,4 ms por existir en la medida local de la 07-02 [documento]).
- **B:** se queda en la vista. Sin módulo nuevo, pero la vista de clientes sigue siendo la única de las listas con lógica de lectura propia.

### P4. Si la prueba de `estado_pago` encuentra una desincronía en el código (paso 13) · **Resuelta: A (detenerse y consultar)**

La prueba es de caracterización: **se espera que pase** con valores mayores que cero (E3). Si falla en un camino con valores válidos, es un defecto de otro propósito.

- **A (recomendada):** detenerse y consultar (`AGENTS.md`, sección 11; un despliegue, un propósito). La prueba queda como regresión declarada a propósito (`expectedFailure`) y el defecto se anota en el registro para su iteración.
- **B:** corregirlo en esta misma iteración, con la prueba que falla primero (regla 8.15) y una nota propia en la bitácora y en `auditoria-tecnica.md`. Mezcla un cuarto propósito en el despliegue.

### P5. Criterio para los tres `@dataclass` (paso 14) · **Resuelta: A (conservar los tres y ajustar la regla)**

- **A (recomendada):** conservar los tres y ajustar la **redacción** de la regla para que diga «resultado compuesto de un servicio o de un selector». El costo de importación medido (≈ 0,42 ms cada uno) no se pudo atribuir en producción y el cambio no aporta nada visible.
- **B:** conservar los dos de servicios y cambiar `TableroSemanal` a `NamedTuple` (≈ 0,12 ms: ahorra ≈ 0,3 ms, indetectable); toca `selectors/trabajo_semanal.py` y quizá su prueba.
- **C:** eliminar los tres y devolver tuplas o diccionarios: pierde claridad y descarta lo que el punto 5 de la RDA-015 prevé para los resultados compuestos («`dataclasses` solo para resultados compuestos de un servicio»).

### P6. Destinos de lo que sale de la 07-04 (no bloquea ningún paso) · **Resuelta: se corrige D7; los destinos son los de los documentos, sin cambiarlos** (ver E9)

D7 dice Épica 14 (`ENTREGADO`) y Épica 10 (zona sin fecha y fecha obligatoria); los documentos dicen otra cosa (E9).

- **A (recomendada):** dejar D7 escrito tal como se dijo, con el aviso de E9 (en la nota fechada de la definición, en la fila del registro y aquí), y **no tocar** `logica-de-negocio.md`, `auditoria-tecnica.md` ni la 15-06 hasta que el desarrollador confirme los destinos. Se confirma antes de redactar la iteración de destino, no antes de ejecutar la 07-04.
- **B:** alinear ahora los documentos de destino con D7 (tocaría TAB-02, TAB-03, PED-02, AUD-02-013 y la 15-06): fuera de los archivos de esta redacción.

## Supuestos del redactor (sin decisión; el desarrollador puede vetarlos al aprobar el inicio)

- **S1 · Arranque:** el criterio relativo heredado de la 07-02 (D10) y la 07-03 (D6): se mide `importtime` de `pedidos.views`, `pedidos.selectors` y `pedidos.forms` (tres corridas antes y después) y, en el día 0, `aplicacion_lista` y `ready_in`; se **avisa** y no bloquea. Los modelos no cambian, así que no se mide `import_models`.
- **S2 · El admin comparte un mixin:** `RegistroEventoAdmin` pasa a usar el mismo mixin de solo lectura y solo superusuario que las cinco clases nuevas (comportamiento idéntico; `test_admin_eventos.py` lo guarda).
- **S3 · Pruebas con la ruta escrita a mano:** pasan a `reverse('detalle_pedido', args=[pk])`, salvo una prueba que fija el literal `pedidos/<n>/` y otra que fija la redirección `/<n>/`. Así la próxima vez que cambie la ruta no hay que editar 26 líneas.
- **S4 · Marcado de la paginación de clientes:** el de `producto_list.html` («Página X de Y» y «Anterior/Siguiente»), que solo lleva `busqueda`, con `|urlencode`. El de pedidos y cotizaciones lleva además `estado`.
- **S5 · `clientes_nuevos`** (el `0` de relleno sin uso) se quita al reescribir la vista.
- **S6 · `SecuenciaFolio` no se registra en el admin:** es un contador técnico y D5 no la nombra.

## Pasos

Cada paso termina con las pruebas dirigidas del dominio tocado (`python manage.py test pedidos.tests.test_<archivo>`) y, al cierre de cada **bloque**, con la suite completa. **Referencia de la suite:** 1.063 pruebas, `OK`, 2 omitidas (despliegue de la `v7.4`, 2026-12-16 [documento]; **se vuelve a contar en el paso 1**). La suite tarda entre 12 y 27 minutos [documento: bitácora 07-01]; por eso las dirigidas.

**Por qué este orden:** (1) se mide todo lo que no debe cambiar antes de tocar nada; (2) las pruebas nuevas se escriben **primero y en rojo**, como en las iteraciones anteriores, salvo la de `estado_pago`, que es de caracterización y se espera en verde; (3) **la ruta va primero entre los cambios visibles** porque es mecánica, toca 34 líneas ajenas y sus fallos son inequívocos, así que conviene dejarla en verde antes de mezclar nada más; (4) la lista de clientes va después de la ruta (depende de P2 y P3 y es el cambio de plantilla); (5) el admin es independiente de lo anterior y va tercero para que un fallo en las consultas por fila no se confunda con la paginación; (6) lo invisible va al final, de menor a mayor incertidumbre: `fields`, docstring, la prueba de `estado_pago` (que puede abrir P4) y los `@dataclass` (que pueden abrir una edición de la regla); (7) la verificación, los documentos y la entrega van al cierre, cuando el código ya es el definitivo.

**Qué decisión bloquea qué:** P1 → paso 3; P2 y P3 → pasos 6 y 7; P4 → solo si la prueba del paso 13 falla; P5 → paso 14; P6 → ninguno. Sin P1 a P3 resueltas, se hacen los pasos 0 a 2 y se detiene.

### Bloque A · Línea base y pruebas en rojo

0. **Deriva.** `git log --oneline a282323..HEAD -- pedidos/ PedidosApp/ scripts/` y `git status --short`. Si cambiaron `pedidos/urls.py`, `admin.py`, `forms.py`, `views/clientes.py`, `cliente_list.html`, `pedidos/models/` o llegó una migración (por ejemplo, una iteración de la Épica 14), **se vuelven a medir E1 a E7 y se avisa** antes de seguir: los números de este documento valen para `a282323`.
1. **Línea base.** En la carpeta temporal del agente, **fuera del repositorio**, con la base de pruebas y **datos inventados** (nunca la réplica ni producción):
   - `python manage.py test pedidos` (cifra, `OK`, omitidas), `check`, `makemigrations --check --dry-run` (`No changes detected`) y `showmigrations pedidos` (la base local marca 6 de 12; es una fila abierta del registro y no se toca);
   - **la lista de clientes:** consultas, bytes y tiempo con 872 clientes (la cifra de producción), con 722 (la de la redacción, para comparar) y con 25 (script como el de esta redacción, tres peticiones, mediana), y el orden de las filas;
   - **el listado de pedidos del admin** con 25 pedidos: consultas (referencia de esta redacción: 25);
   - **`importtime`** de `pedidos.views`, `pedidos.selectors` y `pedidos.forms` (tres corridas, S1);
   - `list(PedidoForm().fields)` y `list(PedidoEdicionForm().fields)` guardados para compararlos en el paso 11, y `git grep` de las 34 líneas con ruta a mano (26 de pruebas y 8 del script);
   - `wc -l` de los archivos que se tocan y `reverse('detalle_pedido', args=[7])` (`/7/`).
2. **Pruebas en rojo.** Escribir las pruebas y guardias de la sección «Pruebas y guardias nuevas», salvo la de `estado_pago`, que se escribe en el paso 13. Deben fallar **por lo que corresponde** (todavía no hay paginación, ni ruta nueva, ni admin de solo lectura, ni `fields`): no por un error de sintaxis. Comprobar además que paginar sin orden da `UnorderedObjectListWarning` (E1).

### Bloque B · La ruta del detalle del pedido (D3)

3. **`pedidos/urls.py`.** `path('pedidos/<int:pk>/', views.detalle_pedido, name='detalle_pedido')` (misma vista, mismo nombre) junto a las demás rutas de pedidos, y la redirección según P1 (`RedirectView` permanente hacia `detalle_pedido`, con el nombre y la protección que decida P1). Ninguna otra ruta cambia. `reverse('detalle_pedido', args=[7])` → `/pedidos/7/`.
4. **Pruebas y script con la ruta a mano** (S3): las 26 líneas de 11 archivos y las 8 del script `consultas_por_pagina.py`; `test_acceso.py` (conteo de nombres y la tupla de `pk`). Comprobar con `git grep` que no queda ninguna dirección `/{pk}/` escrita, salvo la prueba del literal y la de la redirección.
5. **Verificación inmediata.** `check`; `makemigrations --check --dry-run`; las pruebas dirigidas de la lista de «Pruebas dirigidas» de la ruta; la guardia de la raíz en verde. **Cierre del bloque B:** suite completa (las mismas pruebas más las nuevas, 2 omitidas).

### Bloque C · La lista de clientes (D2)

6. **Selector y vista** (P2, P3). Con P3 = A: `selectors/clientes.py` arma el conjunto filtrado (búsqueda con `Q` en nombre, email y teléfono, como hoy), anotado con `Count('pedido')` y ordenado según P2; entrega además los **dos totales sobre el conjunto filtrado completo** (activos con `total_pedidos > 0` y el principal con el desempate de P2). La vista pagina de a 10 (`Paginator`, `get_page`, como las otras listas) y el contexto lleva `clientes` (la página), `page_obj`, `is_paginated`, `total_clientes` (`paginator.count`), `clientes_activos`, `top_cliente` y `busqueda`; **sin** `clientes_nuevos` (S5). Meta de consultas: **4 propias** (conteo, página, activos y principal; 6 con sesión y usuario) frente a las 3 propias de hoy (5 con sesión), con la fila de la regla 8.12 en la bitácora (antes y después, con 722 clientes y con 25).
7. **`cliente_list.html` y `DESIGN.md`.** Leer `DESIGN.md` (estilos de lista y tabla; no define un componente de paginación, E1). La tarjeta de total usa `total_clientes` y las filas, `page_obj`; el pie reproduce el de `producto_list.html:129-145` con `{{ busqueda|urlencode }}` (S4), modo claro y oscuro, foco visible y contraste AA (`AGENTS.md`, regla 8.17), sin recursos nuevos desde CDN. Si hay una sola página, no se muestra el pie (como las otras listas).
8. **Verificación del bloque.** Pruebas dirigidas de la lista de clientes (sección «Pruebas»); con Playwright MCP en el 8001 a 360 × 800 y 1280 × 800, claro y oscuro, la lista con ≥ 11 clientes (si la base `manzagrafica_e2e` tiene menos, se crean con el formulario «Nuevo cliente»), la página 2, la búsqueda conservada al paginar y el estado vacío; entrar por `/accounts/login/?next=/pedidos/lista/` (aviso de `AGENTS.md`, sección 5). Cierre del bloque: suite completa.

### Bloque D · El admin (D5)

9. **`pedidos/admin.py`.** Un mixin en castellano (por ejemplo `SoloLecturaSuperusuarioAdmin`) con los cinco `has_*_permission` de `RegistroEventoAdmin` (S2); `PagoAdmin`, `ItemPedidoAdmin`, `CotizacionAdmin`, `ItemCotizacionAdmin` y `HistorialBDAdmin` con `list_display`, `list_select_related` para las relaciones que muestran (`pedido__cliente`, `registrado_por`, `producto`, `cliente`) y `list_per_page`, sin `search_fields` que consulten el HTML de `Cotizacion.detalles`; `PedidoAdmin` sin `list_editable` y sin `saldo_pendiente` en `list_display`; `RegistroEventoAdmin` sobre el mismo mixin sin cambiar su comportamiento. `SecuenciaFolio` queda sin registrar (S6).
10. **Verificación del bloque.** `test_admin_eventos.py` sin editar y en verde; las pruebas de `test_admin_negocio.py` (sección «Pruebas»); medir las consultas del listado de pedidos con 25 pedidos (referencia 25; ahora debe ser **constante** y menor). Las pantallas del admin las revisa el desarrollador (`pruebas.md`, sección 11.9). Cierre del bloque: suite completa.

### Bloque E · Lo invisible (D8, D4)

11. **`PedidoForm` con `fields`** (E6): `fields = ['cliente', 'resumen_pedido', 'detalles_pedido', 'imagen_referencia', 'fecha_entrega', 'valor_venta']`, sin `exclude`. Comparar `list(PedidoForm().fields)` y `list(PedidoEdicionForm().fields)` con la línea base del paso 1: **idénticas** (o, si cambia solo el orden, avisar: la plantilla pinta campo por campo). Pruebas dirigidas de los seis archivos que nombran el formulario y una prueba nueva que lo fija.
12. **Docstring de `ConversionCotizacionForm`** (`forms.py:175-180`): que diga que el estado de la cotización lo comprueba el servicio `convertir_cotizacion`, dentro de la transacción. Sin tocar código.
13. **La prueba de `estado_pago` (D4).** Un solo método de prueba, `test_estado_pago_sigue_a_los_pagos_en_todo_el_ciclo` (nombre propuesto), que usa el cliente HTTP (vistas y servicios juntos) y `ayudas.estado_pago_esperado`, con valores mayores que cero: (a) crear un pedido con abono parcial; (b) editar el pedido cambiando `valor_venta`; (c) crear un pago que completa la deuda; (d) editar ese pago a un monto menor; (e) eliminarlo; (f) convertir una cotización con abono; (g) duplicar un pedido pagado. **Después de cada paso** compara `estado_pago` con el oráculo y dice cuál paso falló. Se espera en **verde**. Si falla: P4.
14. **Los tres `@dataclass`** (P5): medir el costo de importación en local (microprueba A/B de la 07-02, tres corridas) y aplicar la opción resuelta. Con P5 = A, el único cambio es la redacción de la regla en la bitácora y en el docstring de `selectors/trabajo_semanal.py`, si lo dice.

### Bloque F · Cierre

15. **Mutaciones** (tabla «Mutaciones del paso 15»): cada una se hace, se ve en **rojo**, se deshace a mano y se confirma con `git diff`.
16. **Verificación final:**
    - suite completa: las mismas pruebas más las nuevas, 2 omitidas, sin fallos;
    - `check` y `makemigrations --check --dry-run` sin cambios; `showmigrations pedidos` igual;
    - `git diff --stat a282323 -- pedidos/` solo en los archivos previstos (`urls.py`, `admin.py`, `forms.py`, `views/clientes.py`, `selectors/clientes.py` si P3 = A, `cliente_list.html`, pruebas y, según P5, `selectors/trabajo_semanal.py`); **ninguna** migración, ningún archivo de `pedidos/models/` ni de `pedidos/static/`, ni `requirements.txt` ni `settings.py`;
    - las 34 líneas con ruta a mano ya no existen (paso 4);
    - consultas antes y después de la lista de clientes (872, 722 y 25) y del listado de pedidos del admin, con los bytes de la lista;
    - arranque local (S1): `importtime` de `pedidos.views`, `pedidos.selectors` y `pedidos.forms`, tres corridas antes y después, con la mediana de cada serie;
    - Playwright MCP en el 8001, 360 × 800 y 1280 × 800, claro y oscuro: la lista de clientes (páginas 1 y 2, búsqueda), el detalle de un pedido abierto desde la lista y desde un pago, `/<n>/` redirigido, y los flujos de escritura de siempre (crear pedido con abono, crear y convertir una cotización, ingresar y eliminar un pago, crear cliente y producto desde el formulario). Servidor apagado al terminar (`curl … /accounts/login/` responde `000`).
17. **Documentos vivos.** `despliegue.md`, sección 3.24 y la fila de la sección 5 (etiqueta, día 0 y retroceso; el archivo usa **CRLF**, se conservan); `arranque-en-frio.md` (cifras locales y, tras el día 0, las del servidor); `pruebas.md` (el conteo y las pruebas nuevas, si lo lleva); `auditoria-tecnica.md` (AUD-01-017 y AUD-02-012 `Resueltos`, AUD-01-024 y AUD-01-026 con su nota, AUD-02-013 con la nota de que sale de la 07-04); `logica-de-negocio.md` (la fila de ideas de E8 resuelta, y las citas que mencionen `/<n>/` si las hay); bitácora de ejecución y registro (incluida la fila de la sección 4 de las propuestas nuevas).
18. **Entrega al desarrollador:** resumen de archivos, mensaje de commit sugerido (`Épica 7 - Iteración 07-04: …`, una línea de máximo 200 caracteres), los comandos del despliegue y el texto de `AGENTS.md` ya listo para que lo edite. El commit, la etiqueta y el despliegue los hace el desarrollador.

### Mutaciones del paso 15 (propuestas)

| # | Mutación temporal | Debe ponerse en rojo |
| :- | :---------------- | :------------------- |
| M1 | Quitar el `order_by` de la lista de clientes | La prueba del orden y la de «las páginas no repiten ni pierden filas» (y el aviso de Django como error) |
| M2 | Calcular activos y principal solo sobre la página | La prueba de totales con más de una página |
| M3 | Quitar el filtro `urlencode` del enlace de página | La prueba de la búsqueda con `&` y espacio |
| M4 | Volver a `path('<int:pk>/', …)` para el detalle | La guardia de la raíz y la prueba de `reverse` |
| M5 | Quitar `login_required` a la ruta antigua (si P1 = A) | `test_anonimo_es_redirigido_al_acceso…` |
| M6 | Reponer `list_editable = ('estado',)` en `PedidoAdmin` | La prueba del listado de pedidos y la guardia de `list_editable` |
| M7 | `has_change_permission` en `True` en `PagoAdmin` | La prueba de solo lectura de los cinco admin |
| M8 | Quitar `list_select_related` de `PagoAdmin` | La prueba de consultas constantes |
| M9 | Volver `exclude` en `PedidoForm` | La prueba de los campos del formulario y la guardia |
| M10 | Quitar `actualizar_estado_pago_pedido` de `editar_pedido` (`services/pedidos.py:107`) | La prueba del ciclo, en el paso (b) (y R11) |

## Pruebas y guardias nuevas

Los nombres y los conteos son propuestas; lo que se exige es que cada fila exista y que se vea fallar primero (salvo la de `estado_pago`).

| Archivo | Qué fija | Estado esperado antes de implementar |
| :------ | :------- | :----------------------------------- |
| `test_clientes_lista.py` (nuevo) | 25 clientes → página 1 con 10, «Página 1 de 3», página 3 con 5, página fuera de rango entrega la última; el orden es el de P2 y las páginas **no repiten ni pierden** filas; el total, los activos y el principal cubren **todos** los clientes filtrados (con más de una página); `?busqueda=…` se conserva en «Anterior» y «Siguiente» y con `&` y espacios queda codificada; con la búsqueda sin resultados no hay pie y sale el estado vacío; el número de consultas no crece de 25 a 100 clientes; paginar no emite `UnorderedObjectListWarning` (las advertencias, como error) | Rojo |
| `test_rutas.py` (nuevo) | `reverse('detalle_pedido', args=[7])` es `/pedidos/7/` y responde 200 con sesión; **la guardia de la raíz:** ningún patrón de `pedidos/urls.py` empieza con un conversor, salvo la ruta antigua (P1); `/<n>/` responde **301** a `/pedidos/<n>/` (también para un pedido inexistente, que termina en 404); un anónimo en `/<n>/` va al acceso con `?next=` (P1 = A); `pedidos/nuevo/` y `pedidos/lista/` no las captura la ruta numérica | Rojo |
| `test_acceso.py` (ajuste) | El inventario pasa de 41 a 42 nombres (P1 = A), `CON_404` y `PkInexistenteTests` usan la ruta nueva | Rojo hasta el paso 3 |
| `test_admin_negocio.py` (nuevo) | `PedidoAdmin` no declara `list_editable` y su listado no muestra `saldo_pendiente`; un `POST` al listado con `form-0-estado` no cambia el estado; los cinco modelos nuevos tienen listado y vista de detalle para un superusuario (200); un usuario común y uno `is_staff` sin ser superusuario no los ven; **agregar, cambiar y eliminar responde 403** (los tres, en cada modelo); el listado de cada uno hace el **mismo número de consultas con 5 y con 25 filas** (`CaptureQueriesContext`); la guardia de `ast`: ningún `ModelAdmin` de `admin.py` define `list_editable` | Rojo |
| `test_forms.py` o la sección que corresponda (nuevo) | `list(PedidoForm.base_fields)` y `list(PedidoEdicionForm.base_fields)` son exactamente los seis campos (más `abono_inicial` en el primero); la guardia de `ast`: `PedidoForm.Meta` define `fields` y no `exclude` | Rojo (la guardia) |
| `test_estado_pago.py` (nuevo) | El ciclo del paso 13, con un solo método de prueba | **Verde** (caracterización) |
| `test_capas.py` (guardia de la lista, si P3 = A) | `lista_clientes` no arma su consulta (sin `.annotate(`, `.filter(`, `.order_by(` ni `Count`), como `test_lista_pedidos_no_arma_su_consulta` | Rojo |
| Pruebas existentes | Las 26 líneas ajustadas (paso 4); `test_admin_eventos.py` sin editar | Rojo (ruta), verde (admin) |

**Pruebas dirigidas de la ruta (paso 5):** `test_acceso`, `test_pedidos`, `test_consultas_por_fila`, `test_duplicar_items`, `test_envio_unico`, `test_errores`, `test_eventos_negocio`, `test_fechas`, `test_sanitizacion_html`, `test_abono_edicion`, `test_cotizaciones`, `test_regresiones` (R20), `test_script_consultas` y `test_rutas`.

## Texto propuesto para `AGENTS.md` (D6, documento protegido: lo edita el desarrollador)

`AGENTS.md` es un documento protegido (sección 2): esta iteración **no lo edita**. Propuesta, con el formato que pide esa sección:

1. **Archivo y sección:** `AGENTS.md`, sección 8 («Reglas técnicas»), una **regla nueva, la 18**, después de la 17 («Interfaz»).
2. **Texto actual:** no existe una regla de idioma del código. La sección 7, regla 1, fija el idioma del **texto visible y de la documentación** («español de Chile, trato de tú»), pero no dice nada de los nombres del código.
3. **Texto que propongo:**

   > 18. **Idioma del código.** El dominio del negocio se nombra en castellano: modelos, campos, funciones, clases, módulos, constantes, rutas y sus nombres, y pruebas (`registrar_pago`, `saldo_pendiente`, `lista_clientes`). Los comentarios y los docstrings van en castellano. Se usa inglés solo donde lo imponen Django o Python: los nombres que exige el marco (`Meta`, `save`, `clean`, `handle`, `get_queryset`, `has_view_permission`, `urlpatterns`, `setUp`, `__str__`) y los sufijos de convención (`Form`, `Admin`, `Mixin`). La regla rige para el código **nuevo y el que se toca**; no se renombra código existente por este solo motivo, y nunca los modelos ni sus campos (cambiar un nombre de tabla o de columna es una migración de Clase 3, regla 1).

4. **Por qué conviene y qué pasa si no se hace:** la definición de la Épica 07 y el registro dejaron abierto el «criterio único de nomenclatura del código (castellano o inglés)» (AUD-01-024); D6 lo decidió. Sin una regla escrita, cada agente vuelve a elegir y el código mezcla idiomas con el tiempo: hoy el código propio es casi todo castellano (E5), con unas pocas excepciones (`dashboard`, `dia_peak`, `utils`), y las Épicas 08 a 15 agregarán mucho código nuevo.
5. **Lo que debes revisar tú:** (a) si los **comentarios y docstrings** deben ir en la regla (lo agregué porque es lo que ya se hace; D6 no lo dijo); (b) si **«rutas y sus nombres»** entra en «dominio» (hoy el prefijo `api/` y `robots.txt` son excepciones del protocolo); (c) la frase final sobre los modelos amplía «sin renombrar modelos» a «ni sus campos»; (d) la lista de nombres imponidos es un ejemplo y no cierra el caso.

Mientras `AGENTS.md` no cambie, la iteración aplica D6 a lo que toca y lo deja en la bitácora.

## Cómo se demuestra cada cambio

**Lo invisible (criterio de «cero cambios», como en la 07-03):**

1. Los campos de `PedidoForm` y de `PedidoEdicionForm`, idénticos antes y después (paso 11).
2. La prueba del ciclo de `estado_pago` en verde (paso 13); lo que ya cubrían R10 a R12 sigue en verde.
3. `makemigrations --check --dry-run` sin cambios; `git diff --stat`: sin migraciones, modelos ni estáticos.
4. Los `@dataclass`: sin cambio de código (P5 = A) o un cambio medido (P5 = B).

**Lo visible (criterio de comportamiento):**

5. **Clientes:** las pruebas de `test_clientes_lista.py`, el número de consultas y los bytes antes y después (regla 8.12) y Playwright MCP.
6. **Ruta:** las pruebas de `test_rutas.py`, las 34 líneas ajustadas, y el día 0 con un enlace antiguo real.
7. **Admin:** las pruebas de `test_admin_negocio.py` y la revisión del desarrollador.

## Despliegue y día 0 (lo hace el desarrollador)

Según `docs/operacion/despliegue.md`: etiqueta anotada **`v7.5-deuda-tecnica-menor`** (propuesta; la confirma el desarrollador al etiquetar), checkout de la etiqueta, **sin `pip`, `migrate` ni `collectstatic`**, recarga de la web app. Sección propia: 3.24 (se escribe en la ejecución; **esta redacción no toca `despliegue.md`**).

**Antes (en tu PC):** suite en verde (1.063 y las nuevas, 2 omitidas; vuelve a contarlas), `makemigrations --check --dry-run` → `No changes detected`, `check` sin problemas, `git log --oneline v7.4-modelos-dominio..main` (si una iteración de la Épica 14 entró, viaja junta: se decide antes) y los diffs de `requirements.txt`, `pedidos/migrations`, `pedidos/models` y `pedidos/static` contra `v7.4-modelos-dominio` **vacíos**. `git diff --stat v7.4-modelos-dominio -- pedidos/` debe mostrar solo los archivos del paso 16.

**Día 0, desde la consola de PythonAnywhere, con el entorno virtual activo** (D1: el día 0 abre la lista de clientes y un enlace antiguo `/<n>/`):

1. **Antes del checkout** (con `v7.4-modelos-dominio` desplegada): `python -X importtime manage.py check 2>&1 | grep -E 'pedidos\.(views|selectors|forms)'`, **tres corridas**, y la mediana de cada una (cada corrida cuenta para los 100 segundos diarios de CPU de las consolas).
2. Checkout de la etiqueta como en 3.2. Los diffs de requisitos, migraciones, modelos y estáticos contra `v7.4-modelos-dominio` salen **vacíos**.
3. `git describe --tags` → `v7.5-deuda-tecnica-menor` y `git status --short` **vacío**.
4. **Después del checkout:** las mismas tres corridas de `importtime`, en la misma consola y el mismo día.
5. `python manage.py makemigrations --check --dry-run` → `No changes detected` y `python manage.py showmigrations pedidos` (12 aplicadas): comprobación de solo lectura.
6. **Un solo Reload** y una sola línea `Starting uWSGI` (3.6). Con el comando de `arranque-en-frio.md`, sección 5: `aplicacion_lista` con cifra y `ready_in`. Referencia: 0,28 a 0,69 s en los arranques anteriores (`despliegue.md` y `arranque-en-frio.md`); **0,68 s en la `v7.4`**, que sigue sin explicación (fila abierta del registro): se vuelve a mirar. Un valor dentro del rango no es evidencia de nada; uno fuera se anota.
7. **Si la aplicación no levanta** (no sale `ready in`, o la web muestra el error de uWSGI), **retroceso inmediato**.
8. **Lecturas, sin escribir:** (a) **la lista de clientes**: página 1 (10 filas, «Página 1 de N»), página 2 y una búsqueda de una palabra; comprueba que las tarjetas de total, activos y principal no cambian al pasar de página; (b) **el enlace antiguo**: abre `/<n>/` con el número de un pedido que ya exista (no lo anotes en ningún documento): debe terminar en `/pedidos/<n>/` mostrando el detalle; abre también el detalle desde la lista de pedidos, desde un pago y desde el trabajo semanal (los enlaces usan el nombre de la ruta); (c) **el admin** (`/acceso-manzagrafica-admin/`): el listado de Pedidos **sin** el selector de estado ni la columna de saldo; Pagos, Ítems de pedido, Cotizaciones, Ítems de cotización e Historial de BD, **en solo lectura** y sin botones «Añadir», «Guardar» ni «Eliminar»; (d) las pantallas de siempre (panel, pedidos, cotizaciones, pagos, productos, trabajo semanal, estadísticas, «Estadísticas BD» y «Respaldar BD»). **No crees ni borres nada.**
9. `server.log`: `nivel=ERROR` antes y después (referencia: 27 al 2026-12-17 [consola]; vuelve a contarlos); ninguna línea de error con `pedidos.views.clientes`, `pedidos.selectors.clientes` ni `pedidos.admin`.
10. **La primera operación real del negocio** (a diferencia de la 07-03, vale la pena **esperarla**: esta iteración toca `estado_pago` y el detalle del pedido): anota cuál fue y que no apareció un `nivel=ERROR` nuevo. **No se exige** ver duplicar, convertir, editar una cotización, registrar un pago ni una cotización con decimales (siguen sin observarse en producción, desde la 07-02); lo que no se observó se anota.
11. **Cierre antes de «Run until»** (**2027-01-15** [dicho]) o renueva antes.

**Retroceso:** `docs/operacion/retroceso.md`, caso 1 (sin migraciones, sin estáticos): `git checkout v7.4-modelos-dominio` y un Reload. Se retrocede ante una aplicación que no levanta, un 5xx en cualquier pantalla, un `nivel=ERROR` nuevo, una lista de clientes que no carga, un detalle de pedido que no abre desde la lista o un `makemigrations --check` distinto de `No changes detected`. No hay datos que deshacer (el admin queda en solo lectura y no se escribió nada). **Dos efectos del retroceso que conviene saber** [inferido]: (1) un navegador que **guardó la redirección permanente** `/<n>/` → `/pedidos/<n>/` mientras la `v7.5` estuvo arriba iría a `/pedidos/<n>/` y recibiría un 404 con la `v7.4`, hasta que se borre su caché; ocurre solo si alguien escribió o guardó la dirección antigua a mano, porque los enlaces de la aplicación usan el nombre de la ruta; (2) un enlace `/pedidos/<n>/` guardado durante la `v7.5` tampoco abre con la `v7.4`.

## Cierre de la Épica 07

**Hecho el 2026-12-17** (el resultado de cada punto está en «Resultado del cierre de la Épica 07», más abajo). **Al terminar la 07-04 (despliegue y día 0 hechos, criterios marcados) se cierra la Épica 07** y el trabajo pasa a la Épica 08. En ese cierre, por este orden:

1. **Criterio de término de la épica** (`definicion-epica-07.md`): se marcan los cuatro con su evidencia: `pedidos/views.py` ya no existe (07-01); ninguna vista contiene lógica de negocio y las fronteras viven en servicios (07-02); `makemigrations --check --dry-run` no detecta cambios (07-03 y 07-04); la suite en verde después de cada iteración. **La lista de clientes (E1) es la única vista de lectura que sale de la 07-04 sin lógica propia solo si P3 = A**; con P3 = B, se anota como excepción.
2. **Estado:** la definición pasa a `Terminada` y el registro (sección 0, sección 1 y fila de la 07-04) también.
3. **Traspaso a la Épica 08:** su precondición («Épica 07 completa y 04-09 desplegada», `definicion-epica-08.md`) se cumple en lo que toca a la 07; la 04-09 se verifica aparte. **Nada de la 08 se adelanta aquí:** ni la reorganización de plantillas ni Tailwind. Las propuestas que esta iteración deje para ella (el marcado único de paginación, el `urlencode` de las otras tres listas) se anotan en el registro, sección 4.
4. **Numeración:** la 07-05 sigue libre (no se reasigna).

## Criterios de aceptación

- [x] La lista de clientes pagina de a 10; el orden es el de P2 y las páginas no repiten ni pierden filas; la búsqueda se conserva (con `&` y espacios) en «Anterior» y «Siguiente»; el total, los activos y el principal cubren todos los clientes filtrados.
- [x] Consultas y bytes de la lista de clientes antes y después registrados (872 y 25 clientes); el número de consultas no crece con los clientes; la respuesta con 872 clientes baja de ≈ 2,08 MB a una fracción [medido; se mide en el paso 16].
- [x] `reverse('detalle_pedido', args=[pk])` es `/pedidos/<pk>/`; `/<n>/` redirige de forma permanente; ningún patrón de `pedidos/urls.py` empieza con un conversor salvo la redirección; los nombres de ruta existentes no cambiaron.
- [x] Las 26 líneas de pruebas y las 8 del script con la ruta a mano están ajustadas (S3); `test_acceso.py` ajustado según P1.
- [x] La prueba del ciclo de `estado_pago` existe y pasa (o P4 está resuelta); R10 a R12 siguen en verde; no se repara ninguna fila histórica.
- [x] `PedidoAdmin` sin `list_editable` ni saldo por fila; `Pago`, `ItemPedido`, `Cotizacion`, `ItemCotizacion` y `HistorialBD` registrados en solo lectura y solo superusuario; consultas de cada listado constantes; `test_admin_eventos.py` sin editar y en verde.
- [x] `PedidoForm` usa `fields`; los campos de `PedidoForm` y `PedidoEdicionForm` son los mismos que antes; la guardia lo fija.
- [x] El docstring de `ConversionCotizacionForm` ya no dice que la vista comprueba el estado de la cotización.
- [x] Los tres `@dataclass` evaluados con la medición del paso 14 y la opción de P5 aplicada.
- [x] La fila de ideas de `logica-de-negocio.md` (E8) está marcada resuelta; ITM-05 y el cotizador, intactos.
- [x] Texto propuesto para `AGENTS.md` entregado al desarrollador (D6); `AGENTS.md`, `DESIGN.md`, `README.md` y `_planificacion/README.md` sin editar.
- [x] Sin migraciones nuevas ni editadas; `makemigrations --check --dry-run` sin cambios; sin cambios en `pedidos/models/`, `pedidos/static/`, `requirements.txt` ni `settings.py`.
- [x] Mutaciones M1 a M10 vistas en rojo y deshechas; suite completa en verde (1.063 y las nuevas, 2 omitidas); `check` sin problemas. *(1.097 pruebas, `OK`, 2 omitidas, 979,5 s; M8 hubo que reforzarla.)*
- [x] *(local: `pedidos.views` 32,7 → 27,6 ms. **Servidor, día 0 [consola]:** `pedidos.views` 29,0 → 31,8 ms (+2,8), `pedidos.forms` 10,8 → 11,2 ms y `pedidos.selectors.clientes` ≈ 1,5 ms; medianas de tres corridas; solo advertencia, S1)* `importtime` (tres corridas) antes y después registrado en local y, en el día 0, en el servidor (S1); el aumento, si lo hay, se avisa.
- [x] *(Playwright MCP hecho por el agente en la lista de clientes, el detalle y la redirección; el desarrollador abrió el admin y las pantallas de siempre en el servidor: sin 400 ni 500 [dicho]. ~~**Sin ver:** la creación de un pedido por la interfaz, que nadie hizo, y el detalle de lo que mostró el admin, que no se informó punto por punto~~ **(2026-12-17, corrección)** el desarrollador revisó con los ojos la lista de clientes, el enlace antiguo y el admin en producción y dijo que «todo se mostró perfectamente», sin errores HTTP [dicho]; no dio el detalle punto por punto (páginas, tarjetas al paginar, botones del admin), y no se infiere. **Sin ver:** la creación de un pedido por la interfaz, que nadie hizo)* Revisión de pantallas con Playwright MCP, o revisión manual del desarrollador; el admin, revisado por el desarrollador.
- [x] Documentos vivos (sección 3.24 de `despliegue.md`, `arranque-en-frio.md`, `auditoria-tecnica.md`, `logica-de-negocio.md`), bitácora de ejecución y registro al día; estado `En revisión`.
- [x] **Día 0 (el desarrollador):** un solo `Starting uWSGI` (12:26:39, hora de Chile) [consola]; `makemigrations --check --dry-run` en el servidor sin cambios [consola]; la lista de clientes (páginas 1 y 2 y una búsqueda), un enlace antiguo `/<n>/` y el admin en solo lectura abiertos sin 400 ni 500 [dicho]; sin `nivel=ERROR` nuevo [consola]; la primera operación real anotada: **no hubo** (ver el resultado, al final). ~~*Lo que dice «funcionan» y «se ve en solo lectura» descansa en que no hubo errores, no en una descripción de lo que se vio.*~~ *(2026-12-17, corrección) El desarrollador revisó con los ojos la lista de clientes, el enlace antiguo y el admin en producción: «todo se mostró perfectamente», sin errores HTTP [dicho]. No dio cifras ni detalle punto por punto (número de páginas, tarjetas al paginar, botones del admin) y no se infieren.*
- [x] **Cierre de la Épica 07** hecho según su sección (criterios de la épica marcados y traspaso a la 08), 2026-12-17.

## Riesgos

| Riesgo | Efecto | Mitigación |
| :----- | :----- | :--------- |
| **D1: un despliegue con cambios visibles e invisibles** | Si falla algo en producción, la causa es menos inequívoca que en la 07-01 a 07-03 (la definición pedía «un despliegue propio sin mezclar cambios funcionales») | Un paso y una prueba por tema; mutaciones por tema; el día 0 revisa cada cambio visible por separado (8a, 8b y 8c); retroceso entero a `v7.4-modelos-dominio` sin datos que deshacer; lo invisible casi no tiene efecto en producción (solo `fields`, que se compara) |
| Paginar sin orden | Páginas inestables: una fila repetida o perdida entre páginas | P2; prueba de «no repiten ni pierden»; M1 |
| Los totales se calculan sobre la página y no sobre el filtro | Tarjetas de total, activos y principal engañosas | Prueba con más de una página; M2 |
| Enlace de página con la búsqueda sin codificar | La búsqueda con `&`, `#` o `+` pierde parte del texto al paginar | El filtro `urlencode` y su prueba; M3. Las otras tres listas conservan el defecto (propuesta, registro, sección 4) |
| La ruta antigua `<int:pk>/` sigue capturando enlaces o el nuevo patrón captura otro | Un enlace roto o una pantalla distinta | Guardia de la raíz; `pedidos/<int:pk>/` no choca con las rutas de texto (E2); día 0 con un enlace real |
| El ayudante `rutas_de_pedidos()` rompe con una ruta sin nombre | Una prueba de acceso en rojo, o peor, una ruta sin protección sin que la suite lo diga | P1 (recomendada A: con nombre y `login_required`) |
| Una redirección permanente queda guardada en el navegador | Tras un retroceso, `/<n>/` lleva a un 404 hasta limpiar la caché (retroceso) | Anotado; solo afecta a quien usó la dirección antigua durante la `v7.5`; los enlaces de la aplicación usan el nombre de la ruta |
| 26 líneas de pruebas y 8 del script con la ruta a mano, y otras que la búsqueda no vio | Un fallo en la suite que parece ajeno | La búsqueda de E2 y la suite completa del bloque B; S3 (en adelante, `reverse`) |
| El admin en solo lectura hace una consulta por fila | Un listado lento en una base con miles de filas | `list_select_related`, pruebas de consultas constantes, M8 |
| Un `ModelAdmin` de solo lectura aún permite agregar o borrar | Un superusuario salta los servicios, los eventos y los saldos | Prueba de 403 en los tres permisos de cada modelo; M7 |
| `RegistroEventoAdmin` cambia al usar el mixin | Se rompe la consulta de eventos de la 01-05 | `test_admin_eventos.py` sin editar; el mixin repite sus cinco métodos tal cual |
| La prueba de `estado_pago` encuentra una desincronía real | Una iteración que corrige un defecto de otra fase | P4 (recomendada A: detenerse y consultar); el caso del $0 queda fuera (E3) |
| `PedidoForm` con `fields` cambia lo que se guarda | Un campo que antes entraba deja de entrar, o al revés | Comparación de `base_fields` antes y después; guardia; las pruebas de crear y editar |
| Un cambio de plantilla de clientes rompe 360 px u oscuro | Una lista inutilizable en el celular | Playwright MCP en las cuatro combinaciones (paso 8); reutiliza el marcado de `producto_list.html` |
| El arranque en frío sube | Un arranque más lento en un plan que hiberna; `aplicacion_lista` y `ready in` lo reflejan | S1, `importtime` antes y después; el aumento esperado (un módulo nuevo, ≈ 0,4 ms [documento]) está dentro del ruido; `aplicacion_lista` 0,68 s de la `v7.4` sin atribuir |
| Un arreglo de la Épica 14 toca `forms.py`, `admin.py` o las plantillas en medio | Mudanza sobre un archivo que cambió | Paso 0; `git log` antes de etiquetar |
| La suite tarda 12 a 27 minutos | Muchas corridas completas | Pruebas dirigidas por paso; la completa al cierre de cada bloque |

## Contradicciones y avisos

1. ~~**D7 contradice los documentos vigentes** (E9): `ENTREGADO` (TAB-02 cancelada el 2026-12-07), la zona sin fecha (15-06 desde el 2026-12-15) y la fecha obligatoria (Épica 14, PED-02). Se registra D7 tal como se dijo; la reconciliación es **P6** y no bloquea la ejecución.~~ **Resuelto el 2026-12-17:** D7 se corrigió; los destinos son los de los documentos (`ENTREGADO`, TAB-02 cancelada, sin destino; zona sin fecha, 15-06; fecha obligatoria, Épica 14).
2. **D1 contradice, en la letra, la regla de la épica** («cada iteración de esta épica es un despliegue propio, sin mezclar cambios funcionales», `definicion-epica-07.md`, «Decisiones de la épica») y la de `AGENTS.md`, sección 10, punto 3 («un despliegue, un propósito»). Es una decisión del desarrollador y el propósito es uno solo, la deuda técnica menor de la fase 6.6; el riesgo queda anotado arriba. La nota fechada de la definición lo dice.
3. **La definición dice «nomenclatura de rutas» y «captura de rutas numéricas en la raíz» como dos temas;** D3 los reduce a uno (solo la raíz). AUD-01-024 **avanza y no se cierra**: queda la inconsistencia entre secciones de E2 (puntos a a d), que se anota como propuesta en el registro.
4. **`rutas_de_pedidos()` exige un nombre por patrón** (E2): D3 dice «los nombres de ruta no cambian» y aquí hace falta uno nuevo para la redirección (P1).
5. **«Paginar» exige un orden que hoy no existe** (E1): P2 es una decisión, no un detalle. El orden «id ascendente» de la medida local no lo garantiza MySQL.
6. **Las otras tres listas paginadas pierden la búsqueda con `&`, `#` o `+`** [inferido, no probado en el navegador]: queda fuera y se anota. Probarlo en una de ellas cuesta poco y lo hace el desarrollador.
7. **`estado_pago` en el admin sigue editable** en el formulario de cambio de `PedidoAdmin`: D5 no lo pide y el campo sigue siendo una doble fuente. Queda como propuesta; la prueba de D4 vigila el código, no el admin.
8. **El caso de `valor_venta = 0`** (E3): el oráculo y el código discrepan sin pagos; no aparece en producción al 2026-10-20 y la regla del $0 es `PENDIENTE_CLIENTE`. Queda fuera de la prueba y como propuesta.
9. **`DESIGN.md` no define un componente de paginación** (E1): se reutiliza el marcado de `producto_list.html`; si el desarrollador quiere un componente definido, es una propuesta de cambio a `DESIGN.md` que escribe él (o la 15-08).
10. **Documentos protegidos.** `AGENTS.md`: el texto propuesto de D6 está más arriba y **no se edita**. `DESIGN.md`, el `README.md` de la raíz y `_planificacion/README.md`: **no los edito**; los he leído solo en lo que toca a esta iteración (`DESIGN.md`, búsqueda de «paginación»: sin resultados) y no encontré nada que contradiga este plan.
11. **`despliegue.md` usa finales de línea CRLF** (07-03, aviso 8): la sección 3.24 y la fila de la sección 5 se escriben conservándolos. Los demás archivos de esta iteración y de su bitácora usan LF.
12. **Sin etiqueta fijada.** `v7.5-deuda-tecnica-menor` es una propuesta (D1); el nombre lo confirma el desarrollador al etiquetar.
13. **Marcas de producción.** Las cifras de producción de este documento (872 clientes [consola, 2026-11-27], 610 de 870 pedidos desincronizados, 27 `nivel=ERROR`, `aplicacion_lista` 0,68 s, «Run until» 2027-01-15) vienen de otros documentos del repositorio y llevan su marca original; esta redacción no vio producción.

## Resultado de la ejecución (2026-12-17, en local; detalle en la [bitácora de ejecución](../../99_bitacora/epica-07-arquitectura-codigo/bitacora-07-04-ejecucion.md))

Base: `main`, `bf6b3ef`; paso 0 sin deriva. Todo [verificado] o [medido] con la base de pruebas y datos inventados.

| Qué | Resultado |
| :-- | :-------- |
| Suite | Antes 1.063 pruebas, `OK`, 2 omitidas, 963 s. Después **1.097** (las mismas más 34 nuevas), `OK`, 2 omitidas, 979,5 s. `check` sin problemas; `makemigrations --check --dry-run` → `No changes detected` |
| Lista de clientes, 872 | 5 consultas, 2.507.655 B, 159 ms → **6 consultas, 54.226 B (−97,8 %), 17 ms**, 10 filas, orden `-id`, 88 páginas |
| Listado de pedidos del admin (20 filas) | 25 → **5 consultas** |
| Ruta | `pedidos/<n>/`; `/<n>/` → 301, con nombre `detalle_pedido_antiguo` y `login_required`; inventario de 41 a 42; 26 líneas de pruebas y 8 del script ajustadas |
| `estado_pago` | El ciclo pasa en verde en la primera corrida; **P4 no se activó** |
| `PedidoForm` | `fields`; campos idénticos a la línea base; guardia `ast` |
| `@dataclass` | Se conservan (P5 A); microprueba 0,46 · 0,16 · 0,006 ms (`@dataclass`, `NamedTuple`, clase simple); docstring de `TableroSemanal` con la regla ampliada a selectores |
| Arranque (local, 3 corridas) | `pedidos.views` 32,7 → 27,6 ms; `pedidos.forms` 7,9 → 7,2 ms; `pedidos.selectors.clientes` ≈ 1,2 ms acumulado. No sube |
| Mutaciones | M1 a M10 vistas en rojo y deshechas. **M8 no cayó la primera vez** (el admin ya sigue las FK no nulas con `select_related()`; faltaba un pago con autor): prueba reforzada, luego `25 != 8` |
| Playwright MCP (8001) | Lista de clientes (1280 y 360 px, claro y oscuro: sin desborde, contraste del pie 6,99:1 en oscuro), búsqueda con `&`, página 2, redirección `/13/` → `/pedidos/13/`, editar pedido; 0 errores de consola; servidor apagado. **No revisado por mí:** el admin y la creación de un pedido por la interfaz (`valor_venta` es de solo lectura, lo calcula el JavaScript de los ítems) |

**Hallazgos de la ejecución:**

1. **El admin ya hace `select_related()` sin argumentos** cuando el listado muestra FK: solo las FK que admiten nulo (`registrado_por`) necesitan `list_select_related`. La prueba de consultas constantes se reforzó con pagos con autor (M8).
2. **`rutas_de_pedidos()` y la redirección:** el inventario pasa a 42 y `test_cubre_todas_las_rutas_con_pk` deja fuera la ruta que responde 301.
3. **El hook de Playwright/entorno** bloqueó un script que poblaba la base `manzagrafica_e2e` (toca variables de entorno): no se reintentó; los clientes de prueba se crearon con el formulario (6, «Ana & Luis 01 a 06»).
4. **Desviación de proceso:** la suite completa se corrió tras los bloques B a E juntos y al final, no al cierre de cada bloque.
5. **Cantidad de clientes:** la medición con 872 inventados confirma el orden de magnitud de la de 722 de la redacción (el HTML crece ≈ 2,9 KB por fila).

**No se pudo verificar (al ejecutar en local):** ~~el efecto en el servidor (`importtime`, `aplicacion_lista`, `ready_in`, `makemigrations` y `showmigrations` contra la base de producción, el orden real de los clientes); el admin en pantalla; el retroceso; nada con la réplica ni con datos reales.~~ **(2026-12-17) El servidor se midió en el día 0 (`importtime`, `aplicacion_lista`, `ready_in`, `makemigrations` y `showmigrations`) y el desarrollador abrió el admin; lo que sigue sin verse está en la sección siguiente.** Nunca se probó con la réplica ni con datos reales, y el retroceso no se usó.

## Resultado del día 0 en producción (2026-12-17) [consola, dicho; no lo vio el agente]

Todo lo de producción es [consola] o [dicho], pegado por el desarrollador; el agente no vio el servidor. Las cifras de `git` marcadas [verificado] las comprobó el agente en local, solo lectura. Detalle en [`despliegue.md`, 3.24 (apartado D) y sección 5](../../../docs/operacion/despliegue.md) y en la [bitácora de ejecución](../../99_bitacora/epica-07-arquitectura-codigo/bitacora-07-04-ejecucion.md).

| Qué | Resultado |
| :-- | :-------- |
| Etiqueta | `v7.5-deuda-tecnica-menor`, **anotada, objeto `d3b5e3f` sobre `472e5ee`** [consola; [verificado] con `git rev-parse`]. `472e5ee` es el commit que agrega la regla 18 a `AGENTS.md` (D6), después del commit de la ejecución (`5f84e39`). Partida y retroceso `v7.4-modelos-dominio` (`55f49f7`), **no usado**. Sin migraciones, `pip` ni `collectstatic` |
| PC | 1.097 pruebas `OK`, 2 omitidas, 977,8 s; `makemigrations --check --dry-run` sin cambios; `check --deploy` con `W004`, `W008`, `W009`, `W012` y `W016` (no cuentan); `pedidos/` con 25 archivos (+744 −69) [consola; [verificado] con `git diff --shortstat v7.4-modelos-dominio 472e5ee -- pedidos/`: coincide]; diffs de `requirements.txt`, migraciones, modelos y estáticos **vacíos** [consola; [verificado] con `git diff --stat`] |
| Servidor, antes del Reload | Checkout limpio; **39 archivos (+1.703 −127)** [consola; [verificado]: es el diff completo de la etiqueta, no solo `pedidos/`, y coincide con `git diff --shortstat v7.4-modelos-dominio 472e5ee`]; `makemigrations --check --dry-run` sin cambios; las 12 migraciones en `[X]`; `check --deploy` solo con `W005` y `W021` |
| `importtime`, mediana de 3, antes → después | `pedidos.views` 29,0 → 31,8 ms (**+2,8 ms**); `pedidos.forms` (control) 10,8 → 11,2 ms; `pedidos.selectors.clientes` ≈ 1,5 ms (sin «antes»). **Solo advertencia** (S1: criterio relativo, sin tope) |
| Arranque | Un solo `Starting uWSGI` a las **12:26:39** (hora de Chile); `aplicacion_lista` **0,67 s**; `ready_in` 2 s. La `v7.4` marcó 0,68 s: **dos muestras seguidas en el borde alto del rango (0,28 a 0,69 s), sin causa atribuida**; la fila del registro sigue abierta |
| `nivel=ERROR` | Archivo actual: 7 antes y 7 después. Con los rotados: **27** (12:53:18), igual a la referencia de 27 [derivado]; 0 líneas con `pedidos.views.clientes`, `pedidos.selectors.clientes` ni `pedidos.admin`. El 27 cuenta los rotados |
| Paso 8 (lecturas) | La lista de clientes, el enlace `/<n>/`, el admin de solo lectura y las pantallas de siempre: **sin 400 ni 500** [dicho]. **(2026-12-17, corrección)** El desarrollador revisó con los ojos la lista de clientes, el enlace antiguo y el admin en producción y dijo que «todo se mostró perfectamente» [dicho]; sin detalle punto por punto (páginas, tarjetas al paginar, botones del admin) |
| Operación real del negocio (paso 10) | **No se buscó ni se creó un pedido de prueba.** Sin observar en producción: duplicar, convertir una cotización, editar un pedido, editar una cotización, registrar un pago y una cotización con decimales |
| Retroceso | No se usó |

**Advertencias:**

1. **Arranque en el borde alto, dos veces.** `aplicacion_lista` 0,68 s (`v7.4`) y 0,67 s (`v7.5`), con rango previo de 0,28 a 0,69 s. Esta iteración no toca modelos ni `settings.py`; su módulo nuevo cuesta ≈ 1,5 ms [derivado de `importtime`] y se importa en la primera petición. **Una corrección a S1 y al apartado 2.8 de `arranque-en-frio.md`:** `pedidos/admin.py` sí se importa dentro de `django.setup()` (el admin está en `INSTALLED_APPS`) [inferido], y la 07-04 le agrega un mixin y cinco clases; **ese costo no se midió**, pero `aplicacion_lista` no subió respecto de la `v7.4` (0,68 → 0,67 s; una muestra por versión) [derivado]. Que el borde alto sea ahora lo habitual (caché fría, hibernación u otra causa) es [inferido], no medido. La fila abierta del registro se mantiene.
2. **Ninguna operación real del negocio observada, y esta iteración sí toca lo que esas operaciones usan.** El paso 10 pedía esperarla («vale la pena esperarla») sin exigirla. **El cierre lo decidió el desarrollador** [dicho], sin esperarla. Lo que cambió en código y se usa al escribir es `PedidoForm` con `fields` (crear y editar un pedido); la prueba de `estado_pago` no cambió código. [Derivado] Crear y editar un pedido **solo los cubren las pruebas** con la `v7.5`. Si falla una de ellas, el retroceso a `v7.4-modelos-dominio` sigue disponible y no hay datos que deshacer.
3. ~~**«Sin 400 ni 500» no describe lo que se vio.** No se informó cuántas páginas mostró la lista de clientes, ni que las tarjetas se mantuvieran al pasar de página, ni que el admin no mostrara el selector de estado y los botones «Añadir», «Guardar» y «Eliminar». Es una ausencia de errores, no una confirmación punto por punto de los criterios del paso 8 [derivado].~~ **(2026-12-17, corrección) Revisión visual hecha por el desarrollador [dicho], sin detalle punto por punto.** Dijo: «revisé el detalle de la lista de clientes, el enlace antiguo y el admin en producción» y «todo se mostró perfectamente», sin errores HTTP. No dio cifras (número de páginas, tarjetas al paginar, botones del admin) y este documento no las infiere ni las escribe.
4. **Crear un pedido por la interfaz sigue sin verse** (ni el agente en local, por `valor_venta`, ni el desarrollador en producción).

## Resultado del cierre de la Épica 07 (2026-12-17)

Hecho por la sección «Cierre de la Épica 07», por este orden:

1. **Criterios de término de la épica** marcados en [`definicion-epica-07.md`](definicion-epica-07.md), con su evidencia: `pedidos/views.py` ya no existe (07-01); las fronteras transaccionales viven en servicios (07-02); `makemigrations --check --dry-run` sin cambios en el servidor (07-03 y 07-04); suite en verde después de cada iteración (07-02: 1.039 y 1.055; 07-03: 1.063; 07-04: 1.097; siempre con 2 omitidas). **La lista de clientes sale sin lógica de lectura en la vista** (P3 = A: selector y guardia `test_lista_clientes_no_arma_su_consulta`), así que no hace falta anotar la excepción prevista.
2. **Estado:** la definición, la iteración y el registro (sección 0, sección 1 y fila de la 07-04) pasan a `Terminada`.
3. **Traspaso a la Épica 08:** su precondición («Épica 07 completa y 04-09 desplegada», `definicion-epica-08.md`) **se cumple en lo que toca a la 07**; **la 04-09 se verifica aparte** (no se leyó en este cierre). No se tocó ningún documento de la Épica 08.
4. **Numeración:** la 07-05 sigue libre.
5. **Propuestas para la 08** (el marcado único de paginación, el `urlencode` de las otras tres listas) siguen en el registro, sección 4, sin cambio.
