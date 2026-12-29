# Bitácora 15-08 · Listados, detalles y estadísticas de negocio: etapa A (listados y paginación)

- **Fecha:** 2026-12-29
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** En curso (etapa A de tres). Sin commit, etiqueta ni despliegue.

## Resumen

Los seis listados usan la misma tabla, la pieza común de estado y botones de fila con nombre propio; bajo 768 px cada fila se muestra como lista. La paginación se ve en todos los anchos y se anuncia como «Paginación». AUD-05-001 se reprodujo, se anotó su causa y quedó corregido. Las consultas, el orden, los filtros, la búsqueda, las rutas, los permisos y los formularios no cambiaron. B (detalles) y C (estadísticas) no se empezaron.

## Decisiones del desarrollador (2026-12-28 y 2026-12-29)

- Tres etapas y un solo despliegue.
- Los enlaces de página no cambian.
- «Respaldar BD» se revisa con superusuario temporal (`pruebas.md` 11.9), solo para esa pantalla.

## Paso 0

`main` limpio en `498c3f0`. Existen los seis listados con su vista, plantilla y JavaScript (`initTableSorting` en `static/js/index.js`). No faltó nada que la iteración diera por existente.

Contradicciones encontradas:

1. La tarea A1 pide que los enlaces conserven «búsqueda, filtro, orden y página», pero los de página nunca llevaron el orden y «Qué no cambia» los deja como están. Se decidió no cambiarlos.
2. «Codificar la búsqueda queda anotado»: los enlaces de página ya la codifican (`|urlencode`) desde la 08-03. Lo que no conservan es el orden. La fila de la 07-04 sobre la codificación, en la sección 4 del registro, es anterior a ese cambio.
3. La referencia marca el filtro activo con `aria-current="page"`; una prueba existente exige un solo `aria-current="page"` por pantalla (el del menú). Se usó `aria-current="true"`.

## Causa de AUD-05-001

Reproducido con datos inventados de texto largo (nombre de cliente de 90 caracteres y resumen de 150). Antes de corregir:

| Ancho | Listado | Espacio | Tabla | Sobra |
| :---- | :------ | ------: | ----: | ----: |
| 1280 | Cotizaciones | 958 | 1661 | 703 |
| 1280 | Pedidos | 958 | 1571 | 613 |
| 1366 | Cotizaciones | 1044 | 1661 | 617 |

En cotizaciones a 1366 px, «Acciones» empezaba en x = 1804 y el recuadro terminaba en 1333. Pagos, clientes y productos no desbordaban.

**Causa:** `whitespace-nowrap` en todas las celdas, dentro de un recuadro con desplazamiento horizontal. Se suman dos efectos: la columna Cliente crece sin tope con el nombre, y el resumen (`max-w-xs truncate`) se corta a 320 px pero reserva ese ancho fijo. Con nombre corto y resumen largo la tabla medía 1114 px (Cliente 221, Resumen 320); con nombre largo y resumen corto, 1454 px (Cliente 717, Resumen 164). La hipótesis de la iteración (el `truncate` del resumen) era cierta solo en parte. No se comprobó con los datos reales.

## Qué cambió

- **A1:** cuatro filtros compactos con su cantidad; el activo con borde amarillo y `aria-current`.
- **A2:** búsqueda dentro del recuadro de la tabla, con `aria-label`.
- **A3:** encabezados de 12 px sin mayúsculas, filas de 56 px como mínimo (crecen con textos largos), nombre como encabezado de fila, montos a la derecha con cifras de ancho fijo.
- **A4:** textos que se ajustan en vez de `nowrap`. Bajo 1280 px, márgenes más angostos, la fecha puede ocupar dos líneas y Cliente y Resumen tienen un ancho mínimo.
- **A5:** los encabezados que ordenan son botones con `data-sort`; `aria-sort` va en la celda. `initTableSorting` busca `button.sortable`.
- **A6:** `_estado.html` suma los cinco estados de cotización. Ninguna pantalla dice «Completado».
- **A7:** bajo 768 px cada fila se muestra como lista; la tabla conserva sus roles. En pedidos los botones de orden siguen a la vista.
- **D1 y D2:** `_paginacion.html` muestra «Página X de Y» y controles de 44 px en todos los anchos, dentro de `<nav aria-label="Paginación">`. Los `href` son los de antes.

**Cambios visibles que no pedía una tarea:**

- Botones y encabezados en tipo oración («Nuevo Pedido», «Total neto»; «ID Pedido» pasa a «Pedido» e «ID Pago» a «Pago»).
- Textos de ayuda de los buscadores sin mayúsculas ni puntos suspensivos.
- Fechas con el mes en minúscula, como en la referencia.
- Pedidos y cotizaciones sin el círculo con iniciales, como en la referencia; clientes lo conserva.
- «Respaldar BD»: un solo «Descargar» por fila (había uno para escritorio y otro para celular) y sin el aviso «Desliza la tabla».
- Pie de página (`templates/base.html`): en oscuro su contraste era de 4,16; quedó en 7,72. Afecta a todas las pantallas.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `pedidos/templates/pedidos/pedidos/pedido_list.html` | Filtros, búsqueda, tabla, botones de orden y lista |
| `pedidos/templates/pedidos/cotizaciones/cotizacion_list.html` | Tabla común y estados |
| `pedidos/templates/pedidos/pagos/pago_list.html` | Tabla común |
| `pedidos/templates/pedidos/clientes/cliente_list.html` | Tabla común |
| `pedidos/templates/pedidos/productos/producto_list.html` | Tabla común |
| `pedidos/templates/pedidos/base_de_datos/respaldar_bd.html` | Tabla común y un solo enlace de descarga |
| `templates/base.html` | Color del pie |
| `templates/partials/_estado.html` | Estados de cotización |
| `templates/partials/_paginacion.html` | Visible en todos los anchos, «Paginación» |
| `templates/partials/_estado_vacio.html` | Vista de lista y contraste |
| `templates/partials/_boton_icono.html` | Parámetro opcional `titulo` |
| `static/js/index.js` | Orden desde botones |
| `static/css/tailwind.css` | Compilado por el desarrollador (93.588 bytes; antes 96.637) |
| `pedidos/tests/test_listados_diseno.py` | 22 pruebas nuevas |
| `pedidos/tests/test_plantillas_y_estaticos.py` | Una guardia busca también en la pieza (ver abajo) |

## Verificación

- **Pruebas primero:** las 22 nuevas se corrieron contra las plantillas anteriores y fallaron (44 fallos y 4 errores, contando los subcasos). Antes de implementar se corrigió una (`aria-current`).
- **Suite:** primera pasada, 1503 pruebas con 1 falla y 2 omitidas. Pasada final, `python manage.py test pedidos` → **1503 pruebas, `OK`, 2 omitidas**.
- **Prueba existente ajustada:** `GuardiaDeNombresDeControlesTests.test_en_las_plantillas`. Contaba los controles de solo ícono escritos a mano y exige 23; los de fila ahora salen de `_boton_icono.html` y quedaban 11. Ahora cuenta además cada `include` de esa pieza y exige su `etiqueta`. No cambiaron el mínimo ni lo que comprueba.
- `python manage.py check`: sin problemas. `python manage.py makemigrations --check --dry-run`: sin cambios.
- **Consultas por pantalla** (superusuario, datos inventados, antes → después): pedidos 5 → 5 (con filtro y búsqueda, 5 → 5); cotizaciones 14 → 14; pagos 4 → 4; clientes 6 → 6; productos 5 → 5; respaldar 6 → 6.

### Revisión de pantallas

La hizo el agente con Playwright MCP (Edge sin ventana) contra `manzagrafica_e2e` en el puerto 8001, con textos largos inventados.

| Ancho | Modo | Pantallas | Resultado |
| :---- | :--- | :-------- | :-------- |
| 360 | Claro y oscuro | Las seis | Sin desplazamiento horizontal; paginación y botones de fila de 44 px |
| 768 | Claro y oscuro | Las seis | La tabla cabe; «Acciones» a la vista |
| 1024 | Claro | Las seis | La tabla cabe (702 px, el ancho más justo) |
| 1280 | Claro | Las seis | La tabla cabe (958 px) |
| 1366 y 1440 | Oscuro | Las seis | La tabla cabe (1044 y 1118 px) |

- **Contraste y texto mínimo:** sin textos bajo el mínimo ni bajo 12 px, medido en claro a 1280 px y en oscuro a 360 y 768 px.
- **Teclado:** se ordena, se filtra y se cambia de página con Tab y Enter, con el foco visible.
- **Paginación a 360 × 800:** en pedidos y cotizaciones se va a la página siguiente y se vuelve.
- **Consola:** sin errores ni avisos.

La primera revisión encontró defectos de esta etapa, ya corregidos: a 768 y 1024 px la columna Cliente quedaba en 65 a 82 px y partía las palabras; a 360 px la fecha y las acciones angostaban el nombre; y a 1280 px el nombre del respaldo se partía en dos líneas. Por eso hubo tres compilaciones.

## Migraciones

- Ninguna.

## Criterios de aceptación

- [x] AUD-05-001: causa anotada y «Acciones» visible a 1280, 1366 y 1440 px en los seis listados.
- [x] A 360 × 800, pedidos y cotizaciones muestran los controles de paginación y con ellos se avanza y se vuelve.
- [x] Ninguna plantilla contiene «Pagination» y la navegación se anuncia como «Paginación».
- [ ] `listado-pedidos` coincide con la referencia: lo juzga el desarrollador.
- [ ] Sin desplazamiento a 360 px, contraste, 12 px y mismas consultas «en las doce»: medidos en las seis de esta etapa; las otras seis son de B y C.

## Entorno de revisión

- Los datos de texto largo se sembraron y borraron en `manzagrafica_e2e`; al terminar quedó en sus conteos de partida (872 clientes, 55 productos, 58 pedidos, 35 pagos, 0 cotizaciones) y sin superusuarios. El folio de cotización avanzó.
- El superusuario temporal se creó solo ahí, con un módulo de ajustes fuera del repositorio que cambia `BASE_DIR` a una carpeta con respaldos ficticios. No se abrió el panel ni se leyó `backups/`.
- Dos bloqueos del entorno, sin efecto en el resultado: un comando que nombraba el `README.md` de las referencias (se consultó y se leyó con la herramienta de lectura), y el hook de `.env`, que detuvo un guion temporal que escribía variables de entorno y un filtro de salida cuyo `.*` tomó por un comodín de archivos. Se rehicieron sin esas construcciones.

## Pendientes y riesgos

- Revisar los seis listados con los datos reales de la réplica (puerto 8000).
- No se probó con lector de pantalla, en un teléfono real ni en otro navegador. El contraste de bordes e íconos (3:1) no se midió con guion.
- AUD-05-001 sigue abierto en `auditoria-tecnica.md` hasta el despliegue.
- Propuestas nuevas, anotadas en el registro: cotizaciones hace una consulta por fila (cliente) y los buscadores muestran dos «×». Ya estaban anotados el orden que se pierde al paginar y el separador de miles (AUD-05-013 y AUD-05-015).

## Commit sugerido

`Épica 15 - Iteración 15-08: etapa A, listados y paginación con el sistema de diseño, acciones siempre visibles, estados comunes y vista de lista en el celular.`
