# Bitácora 07-04 · Redacción

- **Fecha:** 2026-12-17
- **Iteración:** [07-04 · Deuda técnica menor](../../10_epicas/epica-07-arquitectura-codigo/iteracion-07-04-deuda-tecnica-menor.md)
- **Tipo:** redacción, solo documentos. No se tocó código, pruebas, plantillas ni migraciones. **No se ejecutó la suite.** Se ejecutaron comandos de solo lectura de la aplicación (`check`, `makemigrations --check --dry-run`) y **una prueba de medición temporal** (la base de pruebas de MySQL local, datos inventados, destruida al terminar) que vive en la carpeta temporal del agente, **fuera del repositorio**.
- **Base:** `main`, commit `a282323`, árbol limpio al empezar (`git status --short` sin salida). `git` solo de lectura.
- **Marcas:** [verificado] lo medí o leí con el comando que se cita; [medido] salió del script temporal con datos inventados; [documento] consta en otro documento; [dicho] lo afirmó el desarrollador en el encargo; [derivado] cálculo mío sobre datos verificados; [inferido] deducción mía no comprobada. No vi producción: lo de producción es de otros documentos y lleva su marca.

## Qué se leyó

- **Planificación:** `AGENTS.md` (llegó con el contexto); `definicion-epica-07.md` completa; la 07-03 completa (el molde de estructura y de día 0); el registro (cabecera, sección 0, tabla de la Épica 07, filas de la sección 3 que tocan la 07-04, `Cerradas`, sección 4 y el final del historial); de `auditoria-tecnica.md`, las filas AUD-01-017, 01-024, 01-026, 02-004, 02-012 y 02-013 y la línea del destino de AUD-02-013; de `decisiones.md`, RDA-015 y RDA-022 completas; de `despliegue.md`, la fila de la 3.23 y la convención de etiquetas (no se editó); de `logica-de-negocio.md`, TAB-02, TAB-03, PED-07, la sección 12 y la línea 465; de `_planificacion/README.md`, convenciones, ciclo y plantillas; de `bitacora-07-02-ejecucion.md`, «Propuestas al desarrollador»; de `bitacora-07-03-redaccion.md`, la cabecera (el molde).
- **Código en `main`:** `pedidos/urls.py` y `PedidosApp/urls.py` completos; `pedidos/admin.py` completo; `views/clientes.py` completo; `forms.py` completo; `models/pedidos.py`, `models/pagos.py` y los `__str__` de `models/cotizaciones.py` y `models/registros.py`; `services/pagos.py`, `services/pedidos.py` (crear, editar, eliminar y duplicar) y el tramo de conversión de `services/cotizaciones.py`; `selectors/trabajo_semanal.py`; `views/pedidos.py` (lista y duplicar); `views/productos.py` (paginación); `cliente_list.html` y `producto_list.html` (los tramos de paginación y de tarjetas); `pedidos/tests/test_acceso.py` (inventario y rutas con `pk`), `test_admin_eventos.py` (cabecera), `test_capas.py` (docstring y guardias de lecturas), `ayudas.py` (oráculo de `estado_pago`) y `factorias.py`.
- **No se leyó:** `DESIGN.md` completo (solo se buscó «paginación», «Anterior» y «Siguiente»), los 15 usos de `estado_pago` de `test_fronteras_transaccionales.py`, las plantillas salvo los tramos citados, ni `retroceso.md` (se cita su caso 1 como lo citó la 07-03).

## Qué se midió (comandos de solo lectura)

| Qué | Comando o método | Resultado |
| :-- | :--------------- | :-------- |
| Base | `git log --oneline -3` y `git status --short` | `a282323`, árbol limpio (también al final) |
| Configuración | `python manage.py check` y `python manage.py makemigrations --check --dry-run` | `System check identified no issues` y `No changes detected` |
| Rutas | Lectura de `pedidos/urls.py` y de `test_acceso.py` | 41 nombres; **una sola** ruta con conversor en la raíz (`<int:pk>/`, línea 14) |
| Usos de `detalle_pedido` | `git grep -nE "detalle_pedido" -- pedidos` | 12 `{% url %}` en 9 plantillas; 8 `redirect` en 3 vistas |
| Ruta escrita a mano | `git grep -nE` sobre `pedidos/tests` y `scripts` | 27 líneas en 12 archivos de pruebas (26 en 11 archivos cambian; la de `test_script_consultas.py:88` no) y 8 en `consultas_por_pagina.py` |
| `estado_pago` | `git grep -nE "estado_pago" -- pedidos` (sin pruebas ni migraciones) | `actualizar_estado_pago_pedido` llamada en 7 puntos; oráculo ya existente en `ayudas.py:106` |
| `@dataclass` | `Grep` de `@dataclass` y `NamedTuple` | 3 en `services/` y `selectors/` y 9 anteriores a la 07-02 |
| Dato de clientes | `linea-base-produccion.md`, fila de `pedidos_cliente` | 722 clientes, 2026-10-20 [documento: medición de producción de esa fecha] |
| **Lista de clientes, 722 clientes** | Prueba temporal con 722 clientes y 430 pedidos inventados, mediana de 3 peticiones | **5 consultas**, **2.080.440 bytes**, **≈ 146 ms**, 722 filas en id ascendente, 430 activos y un principal de 6 pedidos [medido] |
| Lista de clientes con `?busqueda=a` | Misma prueba | 5 consultas, 722 filas (la búsqueda inventada coincide con todos) [medido] |
| **Listado de pedidos del admin** | Misma prueba, 25 pedidos, `list_per_page = 20` | **25 consultas** para 20 filas [medido] |
| `reverse` del detalle | Misma prueba | `reverse('detalle_pedido', args=[7])` = `/7/` [medido] |
| Servidor de pruebas | `curl … http://127.0.0.1:8001/accounts/login/` | `000`: ningún servidor quedó encendido |

**Cómo se midió:** un solo archivo `test_medir.py` en `…\scratchpad\medicion\` (fuera del repositorio), corrido con `python manage.py test <carpeta> --top-level-directory <carpeta> --noinput`. Usa las factorías de `pedidos/tests/factorias.py` y el cliente de pruebas de Django; la base de pruebas se crea y se destruye sola. **No se tocó la réplica ni producción.** La primera corrida falló al imprimir (una línea de contexto con un método que no existe) y se corrigió; la segunda dio las cifras de arriba.

## Hallazgos de la redacción

1. **`Cliente` no tiene orden:** paginar sin fijarlo daría páginas inestables y un `UnorderedObjectListWarning` (E1). D2 dice «de a 10, como las otras listas» pero no el orden; **P2**.
2. **`rutas_de_pedidos()` exige un nombre por ruta** (`reverse(patron.name)` en cada patrón): la redirección de `/<n>/` necesita decidir su nombre y su protección (**P1**). D3 dice que los nombres no cambian; esto agrega uno.
3. **D7 contradice los documentos vigentes** (E9): TAB-02 cancelada el 2026-12-07 (`ENTREGADO` no se usa), la zona sin fecha ya está en la 15-06 desde el 2026-12-15 (RDA-032) y la fecha obligatoria figura en la Épica 14. Se registró D7 tal como se dijo y la reconciliación es **P6**.
4. **La lista de clientes pesa ≈ 2,08 MB con 722 clientes** [medido, datos inventados]: la paginación importa más de lo que sugería «Media» en AUD-01-017.
5. **El listado de pedidos del admin hace 25 consultas para 20 filas** [medido]: confirma por qué D5 quita el saldo por fila.
6. **`clientes_nuevos: 0 # Placeholder`** es contexto muerto (no se lee en ninguna plantilla): supuesto S5.
7. **`TableroSemanal` queda fuera de la letra de la regla de la 07-02** (que nombra solo la conversión y la eliminación de pedido): P5.
8. **Un caso de borde de D4 que no está medido:** con `valor_venta = 0` y sin pagos el oráculo dice `PAGADO` y el código deja `PENDIENTE` [derivado]. La prueba usa valores mayores que cero y el caso queda como propuesta.
9. **Los enlaces de página de las otras tres listas no codifican la búsqueda** (`&busqueda={{ busqueda }}`): un texto con `&`, `#` o `+` se corta [inferido, no probado en navegador]. Fuera de alcance; propuesta.
10. **Una redirección permanente guardada en el navegador sobrevive a un retroceso:** con la `v7.4` el `/pedidos/<n>/` daría 404 (anotado en el retroceso de la iteración).
11. **`ClienteForm` usa `fields = '__all__'`:** propuesta aparte.
12. **`estado_pago` es editable en el formulario de cambio de `PedidoAdmin`:** D5 no lo pide; propuesta aparte.

## Decisiones

- **D1 a D8** (dichas por el desarrollador el 2026-12-17): pasadas a «Cerradas» del registro, ocho filas. Resumen en la iteración.
- **P1 a P6** (`PENDIENTE_DESARROLLADOR`, abiertas, con recomendación): P1 nombre y protección de la ruta antigua; P2 orden de la lista de clientes; P3 dónde vive la consulta de clientes; P4 qué hacer si la prueba de `estado_pago` falla; P5 criterio de los tres `@dataclass`; P6 destinos de lo que sale (D7 contra los documentos).
- **Supuestos S1 a S6** (míos, sin decisión): arranque con criterio relativo, mixin de admin compartido (también para `RegistroEventoAdmin`), pruebas con `reverse`, marcado de paginación de `producto_list.html`, quitar `clientes_nuevos` y dejar `SecuenciaFolio` fuera del admin.
- **Fila de la sección 3 cerrada por D6:** «Criterio único de nomenclatura del código (castellano o inglés)» (AUD-01-024) pasa a `Cerradas`; el texto propuesto para `AGENTS.md` queda en la iteración y como fila abierta (lo edita el desarrollador).

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `_planificacion/10_epicas/epica-07-arquitectura-codigo/iteracion-07-04-deuda-tecnica-menor.md` | Nuevo: la iteración (evidencia E1 a E10, alcance, D1 a D8, P1 a P6, S1 a S6, 19 pasos en seis bloques, 10 mutaciones, pruebas y guardias nuevas, texto propuesto para `AGENTS.md`, día 0, retroceso, cierre de la Épica 07, criterios, riesgos y avisos) |
| `_planificacion/99_bitacora/epica-07-arquitectura-codigo/bitacora-07-04-redaccion.md` | Nuevo: esta bitácora |
| `_planificacion/00_producto/registro-pendientes.md` | Sección 0 (resumen y «Última actualización»; la anterior pasa a «Estados anteriores»), fila de la 07-04 y encabezado de la Épica 07 de la sección 1, filas de la sección 3 (ocho cerradas, una movida a cerradas y siete abiertas nuevas), notas en filas de la sección 2 y de la 3 que tocan los temas, propuestas nuevas de la sección 4 y una línea del historial |
| `_planificacion/10_epicas/epica-07-arquitectura-codigo/definicion-epica-07.md` | Estado y última revisión; alcance 4 con nota fechada (AUD-02-013 sale de la 07-04, D7); decisión de la épica sobre el idioma (decidida, D6); nota fechada de la redacción de la 07-04 |

**No se tocaron:** `AGENTS.md`, `DESIGN.md`, `README.md` de la raíz, `_planificacion/README.md`, `decisiones.md`, `auditoria-tecnica.md`, `logica-de-negocio.md`, `despliegue.md`, ni código, pruebas, plantillas o migraciones. La edición de esos documentos de consulta queda para la ejecución (paso 17 de la iteración).

## Lo que no se pudo verificar

- **Nada de producción:** ni las 73 páginas (es 722 ÷ 10 de una medición del 2026-10-20), ni el tamaño real de la respuesta ni el número de consultas del servidor. Las cifras de la lista de clientes son de datos inventados en este equipo.
- **El orden de las filas en producción:** en el MySQL local salieron en id ascendente; MySQL no lo garantiza [inferido].
- **El defecto de `urlencode` de las otras tres listas:** deducido del marcado, no probado en un navegador.
- **El desglose de las 25 consultas del admin** (cuántas son de `saldo_pendiente`): derivado, no contado una por una.
- **La suite completa:** no se ejecutó (es una redacción); la cifra de 1.063 pruebas es la del cierre de la 07-03.
- **`DESIGN.md` completo:** solo se buscó la paginación; el paso 7 lo lee entero.
- **Las 15 menciones de `estado_pago` de `test_fronteras_transaccionales.py`** y si alguna ya encadena el ciclo de D4.
- **Que `RedirectView` con `login_required` y con nombre pase las pruebas de acceso** tal como están (el diseño de P1 A lo supone; el paso 4 lo comprueba).
- **Si hay otras líneas con la ruta a mano que mi búsqueda no vio** (por ejemplo `'/%d/' % pk` o una concatenación): la suite completa del bloque B las encuentra.

## Pendientes y riesgos

- **Antes de ejecutar:** el desarrollador aprueba el inicio y resuelve **P1, P2 y P3**; P4 y P5 se resuelven cuando lleguen sus pasos; P6 no bloquea.
- **`AGENTS.md`:** el desarrollador decide y edita el texto propuesto de D6 (regla 18 de la sección 8, con cuatro puntos para revisar).
- **El riesgo de D1** (cambios visibles e invisibles en un solo despliegue) está en la iteración, con su mitigación.
- **Propuestas nuevas para la sección 4 del registro:** el `urlencode` de las otras tres listas; el resto de la nomenclatura de rutas (AUD-01-024); `estado_pago` editable en el admin; el caso de `valor_venta = 0` en `estado_pago`; `ClienteForm` con `fields = '__all__'`; el marcado único de paginación (con la 15-08).

## Contadores

- **Registro, sección 3:** abiertas **126 → 132** (−1 movida a cerradas, +6 de P1 a P6, +1 del texto de `AGENTS.md`); cerradas **138 → 147** (+8 de D1 a D8, +1 movida). Se recalcularon también los números de los encabezados `Abiertas o con algo pendiente (…)` y `Cerradas (…)`.
- **Registro, «Estados anteriores»:** **217 → 218** entradas (la anterior pasa intacta al inicio).
- **Iteración:** 10 evidencias (E1 a E10), 6 decisiones nuevas (P1 a P6), 6 supuestos (S1 a S6), 19 pasos (0 a 18) en seis bloques, 10 mutaciones y 8 conjuntos de pruebas y guardias nuevas.
- **Suite de referencia:** 1.063 pruebas, `OK`, 2 omitidas (07-03); no se ejecutó.

## Commit sugerido

`Épica 7 - Iteración 07-04: redacta «Deuda técnica menor» (clientes paginados, pedidos/<n>/, admin de solo lectura, estado_pago, idioma); D1 a D8 resueltas, P1 a P6 abiertas; solo documentos.`

(195 caracteres, contados con `wc -m`.)
