# Bitácora 09-01 · Control de acceso por rol (día 0 y etapa A)

- **Fecha:** 2027-01-01
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** En revisión (etapa A). Las etapas B y C no se empezaron

## Resumen

Día 0 medido y etapa A implementada: `solo_superusuario` en las 13 rutas de superusuario, páginas propias de 403 y de formulario vencido, y menú, botones y creación rápida de producto según el usuario. El operador todavía puede guardar cualquier precio: eso es la etapa B.

## Día 0 (antes de tocar código)

- Suite de partida: 1.656 pruebas, `OK` (2 omitidas), 1.417 s.
- Prototipo desechable (restricción de las 13 rutas y comprobación mínima de precio y total), en una sola corrida que anotó la causa por prueba: 1.665 pruebas, 178 `failures` y 33 `errors` (2 omitidas). Son 82 métodos; 1 era efecto del prototipo (envolvía las rutas y chocaba con `test_modulos_vistas`). **Quedan 81 reales: 23 solo de acceso y 58 de precio, total o cantidad.**
- El prototipo se deshizo con la herramienta de edición; `git status` y una búsqueda de sus marcas no dejaron restos.

Métodos que fallan, por archivo (las causas se cruzan dentro de un mismo método):

| Archivo de `pedidos/tests/` | Pruebas | Acceso | Precio | Total | Cantidad |
| :-------------------------- | ------: | -----: | -----: | ----: | -------: |
| `test_abono_edicion` | 3 | 0 | 3 | 1 | 0 |
| `test_acceso` | 6 | 6 | 0 | 0 | 0 |
| `test_candado_de_precio` | 2 | 0 | 2 | 1 | 0 |
| `test_cantidades_decimales` | 1 | 0 | 0 | 1 | 0 |
| `test_cantidades_items` | 5 | 0 | 5 | 5 | 4 |
| `test_contrato_error` | 1 | 1 | 0 | 0 | 0 |
| `test_cotizaciones` | 3 | 0 | 3 | 1 | 0 |
| `test_edicion_sin_items` | 1 | 0 | 1 | 0 | 0 |
| `test_envio_unico` | 9 | 0 | 9 | 0 | 0 |
| `test_estado_pago` | 1 | 0 | 1 | 0 | 0 |
| `test_fechas` | 1 | 0 | 1 | 0 | 0 |
| `test_fronteras_transaccionales` | 7 | 2 | 2 | 4 | 0 |
| `test_mutaciones_post` | 2 | 2 | 0 | 0 | 0 |
| `test_parciales` | 5 | 5 | 0 | 0 | 0 |
| `test_pedidos` | 8 | 0 | 6 | 3 | 0 |
| `test_regresiones` | 5 | 2 | 0 | 3 | 0 |
| `test_respaldos_descarga` | 2 | 2 | 0 | 0 | 0 |
| `test_rut_folio` | 2 | 1 | 1 | 0 | 0 |
| `test_sanitizacion_html` | 3 | 2 | 1 | 0 | 0 |
| `test_servicios_pedidos` | 14 | 0 | 4 | 14 | 0 |

- **Las cifras de acceso quedaron cortas:** el prototipo no ocultaba nada en las plantillas. En la etapa A fallaron además pruebas que miran el menú completo o los botones de eliminar con un usuario común, en `test_parciales.MenuTests`, `test_componentes`, `test_detalles_diseno`, `test_estado_pago` y `test_navegacion`. La primera suite completa tras el cambio dio 16 `failures` en 1.678 pruebas, todas de ese tipo.
- **Conteo en la réplica (pendiente, lo corre el desarrollador):** líneas con precio negativo, con cantidad 0 o menor y cuyo subtotal cambia con D7, en pedidos y cotizaciones. En PowerShell, en la raíz, con el entorno virtual y Docker encendido:

  ```powershell
  $env:DB_NAME = "manzagrafica_replica"
  python scripts\diagnostico\lineas_del_operador.py
  Remove-Item Env:DB_NAME
  ```

  Solo acepta la réplica local, entrega solo conteos y deshace su transacción. Códigos de salida: `0`, `1` y `2`.
- **Consultas antes** (2 líneas, sin abono; iguales para operador y superusuario): pedido, crear 15 y editar 17; cotización, crear 18 y editar 13.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `pedidos/views/comun.py` | `solo_superusuario` (con respuesta JSON para la API) en lugar de `es_superusuario` |
| `pedidos/views/productos.py`, `pedidos.py`, `pagos.py`, `clientes.py`, `cotizaciones.py`, `respaldos.py` | El decorador en las 13 rutas |
| `templates/403.html`, `templates/403_csrf.html` | Nuevas |
| `templates/partials/_nav.html`, `_estado_vacio.html` | «Nuevo Producto» y «Base de Datos» solo para superusuario; sin enlace vacío |
| 9 plantillas de `pedidos/templates/pedidos/` | Botones de producto y de eliminar, y creación rápida, solo para superusuario |
| `static/css/tailwind.css` | Compilado por el desarrollador (huella `5709213c4471`) |
| `pedidos/tests/test_permisos.py` | Nuevo: R32 a R35, matriz de las 43 rutas e interfaz por rol |
| 15 archivos de `pedidos/tests/` | Usuario de superusuario donde la prueba no trata de permisos; 403 en vez de 302; dos plantillas globales más |
| `scripts/diagnostico/lineas_del_operador.py`, `pedidos/tests/test_script_lineas_del_operador.py` | Conteo de solo lectura y sus 9 pruebas |
| `docs/operacion/despliegue.md` | Sección 3.47 (despliegue 1) |
| `_planificacion/` | Decisiones P1 y P2, RDA-030, ITM-02, iteración, registro y esta bitácora |

## Verificación

- Regresiones antes del cambio: `test_permisos` → 13 pruebas, 133 `failures` (9 métodos en rojo; 4 de guardia en verde). Después: 13, `OK`.
- Pruebas: `python manage.py test pedidos` → 1.678 pruebas, `OK` (2 omitidas), 1.979 s. Son las 1.656 de partida más 13 de permisos y 9 del script. La corrida tardó más que la de partida (1.417 s); no se investigó la causa.
- `python manage.py check`: sin problemas. `makemigrations --check --dry-run`: `No changes detected`.
- Revisión de pantallas (el agente, con Playwright MCP contra el servidor de pruebas, usuario común = operador), a 360 × 800 y 1280 × 800, claro y oscuro:
  - Páginas de 403 y de formulario vencido: sin desborde; contraste medido del 403, entre 7,25 y 18,07; botón de 44 px.
  - Menú: sin «Nuevo Producto» ni «Base de Datos».
  - «Nuevo pedido» y «Nueva cotización»: sin «Crear Nuevo Producto» y con «Crear Nuevo Cliente».
  - Listados y detalles a 360 px, más algunos a 1280: sin botones de eliminar ni de producto. Para el detalle se creó una cotización inventada.
  - Consola: solo los 403 esperados. El servidor quedó apagado.
- **No revisado en el navegador:** la vista de superusuario (la cubre `test_permisos.py`; se mira en el día 0).

## Migraciones

- Ninguna.

## Criterios de aceptación (etapa A)

- [x] R32 a R35 fallaban antes y pasan después.
- [x] La matriz se recorre completa: 403 al operador en las 13 rutas y el superusuario sigue entrando.
- [x] El operador no ve ningún elemento de la tabla de interfaz; el superusuario los ve todos.
- [x] Recorrido a 360 y 1280 px, claro y oscuro.
- [x] Suite en `OK`, `check` sin errores y sin migraciones pendientes.

## Decisiones tomadas

- D10 a D13 (P1, P2, textos aprobados y admin sin cambios), anotadas en la iteración.
- La respuesta JSON del 403 de la API reutiliza el texto aprobado de la página; no hay texto nuevo.
- En el detalle del producto se oculta la «Zona de riesgo» completa, no solo su botón: sin él, la advertencia no tiene sentido.
- Día 0 del despliegue: para ver el formulario vencido hay que **iniciar** sesión en otra pestaña; cerrarla no cambia el token CSRF. Corregido en la iteración y comprobado en el navegador.

## Pendientes y riesgos

- **P3** (texto para rechazar una cantidad de 0 o menos): bloquea la etapa B.
- Conteo en la réplica (día 0, paso 4).
- Hasta el despliegue 2 un operador puede guardar cualquier precio: no entregar cuentas reales (D9).
- Desde el despliegue 1, un usuario activo que no sea superusuario pierde permisos: la lista previa de 3.47 pide contarlos.
- El texto «Solo un administrador puede cambiarlo» del formulario es anterior y el servidor no lo hace cumplir hasta la etapa B.

## Commit sugerido

`Épica 9 - Iteración 09-01: etapa A, acceso por rol con 403 y formulario vencido propios, y menú y botones según el usuario. Sin migraciones; queda En revisión.`
