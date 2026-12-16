# Épica 07 · Arquitectura del código

- **Estado:** ~~Pendiente~~ **En curso (2026-12-16): 07-01 `Terminada`; 07-02 desplegada como `v7.2-servicios-selectores` (bloques A a E), día 0 hecho en lecturas y falta la primera escritura real, así que todavía no está `Terminada`; el bloque F (AUD-02-015) sigue pendiente; 07-03 y 07-04 `Pendientes`.** Estado del 2026-12-15, tachado: ~~**En curso (2026-12-15): 07-01 `Terminada`** (desplegada como `v7.1-vistas-modulos`, con una salvedad: `importtime` de `pedidos.views` en producción, 56,1 ms en una corrida, sobre los 50 ms de las medidas locales); 07-02, 07-03 y 07-04 `Pendientes`~~
- **Fase del plan:** 6, subfases 6.4 a 6.6 (`plan-de-trabajo.md`, «FASE 6»), separada el 2026-10-27 (anexo del plan, RDA-014)
- **Objetivo:** que el código sea fácil de navegar, de probar y de cambiar: vistas delgadas por dominio que delegan en servicios (escritura) y selectores (lectura), aplicando los principios SOLID de forma práctica y sin capas que no aporten (RDA-015).
- **Precondición:** Épicas 01, 02 y 03 completas. Se ejecuta después de la Épica 06 y **antes** de las épicas que agregan funciones (08 a 12), para que lo nuevo nazca en la estructura nueva y no dentro de `views.py`.
- **Última revisión:** 2026-12-16 (07-02 desplegada como `v7.2-servicios-selectores`, día 0 en lecturas; [bitácora de despliegue](../../99_bitacora/epica-07-arquitectura-codigo/bitacora-07-02-despliegue.md)). Antes, 2026-12-15 (más tarde: 07-02 redactada, `Pendiente`, con decisiones D1 a D10 abiertas; ver «Notas»). Antes, el mismo día (07-01 `Terminada`, desplegada como `v7.1-vistas-modulos`, por instrucción expresa del desarrollador; [bitácora de despliegue](../../99_bitacora/epica-07-arquitectura-codigo/bitacora-07-01-despliegue.md)). Antes, 2026-12-07 (07-01 redactada: tope de 450 líneas, lista de dominios corregida y 37 parches). Antes, el mismo día (cifras de tamaño medidas de nuevo en `main`, commit `df3fa5f`). Antes, 2026-10-27 (creada a partir de la antigua Épica 06).

## Por qué esta épica (contexto para quien llega)

`pedidos/views.py` tiene ~~1.624 líneas (medido el 2026-10-27 en `main`, commit `ac70401`)~~ **1.804 líneas (medido el 2026-12-07 en `main`, commit `df3fa5f`, con `wc -l pedidos/views.py`)**: todas las vistas conviven con la lógica de negocio (interpretar el formulario dinámico de ítems, calcular totales, convertir cotizaciones, aplicar pagos). No es un defecto funcional, pero es fricción permanente: cada cambio obliga a recorrer un archivo enorme, y la lógica de negocio solo se puede probar a través de peticiones HTTP.

**Medición del 2026-12-07** (`main`, commit `df3fa5f`, sobre `pedidos/views.py` salvo que se indique):

| Cifra | Valor | Comando |
| :---- | ----: | :------ |
| Líneas de `views.py` | 1.804 | `wc -l pedidos/views.py` |
| Líneas de `models.py` | 364 | `wc -l pedidos/models.py` |
| Funciones y clases de primer nivel | 50 | `grep -cE '^(def\|class\|async def) ' pedidos/views.py` |
| Usos de `transaction.atomic` | 11 | `grep -c 'transaction.atomic' pedidos/views.py` |
| `float(` | 7: 6 sobre cantidades (líneas 251, 352, 378, 923, 976, 996) y 1 sobre un total (línea 659) | `grep -n 'float(' pedidos/views.py` |
| Parches de pruebas sobre `pedidos.views` | **37 (corregido el 2026-12-07, ver abajo)**; ~~35~~: 7 con `patch('pedidos.views.X')` y 28 con `mock.patch.object(views, …)` (27 sobre una función de `views` y 1 sobre `views.FileSystemStorage`) | búsqueda en `pedidos/tests/` de `patch\(['"]pedidos\.views\.` y de `patch\.object\(\s*views` |

**Corrección 2026-12-07 (redacción de la 07-01):** la búsqueda de arriba no veía dos parches escritos con `views` dentro de una tupla (`test_restauracion_endurecida.py:172-173`). Con ellos son **37**, como dijo el desarrollador; ~~35~~ queda solo como cifra de la búsqueda por forma literal (detalle en la iteración 07-01, E4).

**Aviso:** la referencia previa del desarrollador decía 37 parches y 7 `float(` sobre cantidades; la medición da 35 y 6 (el séptimo convierte un total, no una cantidad). Se usa el total de 35, ambas formas sumadas, como línea base de la 07-01.

## Alcance

1. **Modularización de las vistas (07-01):** `pedidos/views/` como paquete con un módulo por dominio ~~(pedidos, clientes, cotizaciones, productos, pagos, base de datos, estadísticas, trabajo semanal y acceso)~~ **(2026-12-07, D3 de la 07-01: pedidos, cotizaciones, clientes, productos, pagos, respaldos y base de datos, estadísticas, panel, trabajo semanal, y errores y `robots.txt`, más un módulo común; no hay vistas de acceso: el ingreso es `LoginView` en `PedidosApp/urls.py`)**. Es una **refactorización pura**: cero cambios de comportamiento, los mismos nombres de rutas y un despliegue dedicado, validado por la suite de pruebas. En Django la vista cumple el papel de «controlador»: recibe la petición, valida con un formulario, llama a un servicio o a un selector y elige la respuesta.
2. **Capa de servicios y selectores (07-02):** la lógica de negocio sale de las vistas.
   - `services` por dominio: casos de uso que **escriben** (crear o editar pedido con sus ítems, convertir cotización, registrar pago). Reciben datos ya validados y devuelven resultados, sin depender del objeto `request`. **Las fronteras transaccionales que fijó la Épica 03 se trasladan aquí**, sin cambiarlas.
   - `selectors` por dominio: consultas de **lectura** reutilizables, con las anotaciones de la 05-02 (saldos, totales, filtros del panel).
   - Se empieza por la conversión de cotización a pedido, la operación más compleja. Incluye convertir cantidades con `Decimal` (AUD-02-015), ~~el porcentaje pagado con `float` (AUD-02-025, regresión R15 de la 02-04; asignado por el desarrollador el 2026-10-26 a la antigua 06-05, hoy 07-02)~~ **(2026-12-01: AUD-02-025 sale de la 07-02; lo corrige la 05-02 por excepción a RDA-007, D3 = C)** y, según la respuesta del cliente, la regla de neto o total en la conversión (AUD-02-014).
   - Las `dataclasses` se usan solo donde un servicio devuelve un resultado compuesto (por ejemplo, un resumen financiero), no como copia de los modelos.
3. **Modelos por dominio (07-03):** `pedidos/models.py` (~~288~~ **364 líneas, medido el 2026-12-07 con `wc -l`**) pasa a un paquete `pedidos/models/` con un módulo por dominio, reexportados desde `__init__.py`. Django lo admite **sin migraciones**: la iteración lo comprueba con `makemigrations --check --dry-run` sin cambios. Se hace en esta épica porque la estructura de servicios y selectores sigue la misma división por dominio.
4. **Deuda técnica menor (07-04):** paginación de clientes, sincronía de `estado_pago` mientras siga siendo doble fuente de verdad, nomenclatura de rutas, captura de rutas numéricas en la raíz, criterio de idioma del código, el admin de los modelos de negocio (AUD-02-012) y la regla de pedidos entregados y sin fecha en el panel y en el trabajo semanal (AUD-02-013, con la respuesta del cliente o la decisión del desarrollador).

## Iteraciones

| Iteración | Nombre | Origen |
| :-------- | :----- | :----- |
| 07-01 | Modularización de las vistas | 6.4 (antes 06-04) |
| 07-02 | Capa de servicios y selectores | 6.5 (antes 06-05), ampliada con selectores |
| 07-03 | Modelos por dominio | Nueva (reorganización 2026-10-27) |
| 07-04 | Deuda técnica menor | 6.6 (antes 06-06) |

## Decisiones de la épica

- **2026-10-27 · Sin patrón repositorio ni DTOs para los modelos (RDA-015).** El ORM de Django ya cumple el papel de repositorio: un `QuerySet` es una consulta componible y perezosa. Envolverlo en clases `…Repository` agrega código de paso y quita esa capacidad. Los principios SOLID se aplican así: responsabilidad única (vista, servicio y selector hacen una cosa cada uno), dependencias explícitas (los servicios reciben datos, no la petición) y abierto a extensión (servicios pequeños que se componen).
- Cada iteración de esta épica es un despliegue propio, sin mezclar cambios funcionales: si algo falla, la causa es inequívoca.
- Criterio único de idioma del código (castellano o inglés): `PENDIENTE_DESARROLLADOR` (registro, sección 3), se decide en 07-04 y se aplica de forma gradual.

## Fuera de alcance

- Reorganizar las plantillas en carpetas semánticas: Épica 08 (los nombres de plantilla que usan las vistas se actualizan allí).
- Unificar `estado_pago` (Clase 3): deuda diferida, 13-05.
- Vistas basadas en clases como norma: se evalúan caso a caso, no se migra todo.

## Criterio de término

- `pedidos/views.py` ya no existe como archivo único; ~~cada módulo de `pedidos/views/` tiene menos de 400 líneas~~ **ningún módulo de `pedidos/views/` supera 450 líneas (`wc -l`), tope propuesto el 2026-12-07 (D3 de la 07-01) y confirmado con la medición real del módulo de pedidos en la ejecución; pedidos queda en un solo módulo**. **(2026-12-15) Cumplido por la 07-01:** `pedidos.py` quedó en 422 líneas y `pedidos/views.py` ya no existe; desplegado como `v7.1-vistas-modulos`.
- Ninguna vista contiene lógica de negocio: crear, editar, convertir y pagar pasan por servicios con pruebas directas (sin cliente HTTP).
- `makemigrations --check --dry-run` no detecta cambios después de 07-03.
- La suite completa en verde después de cada iteración, con el mismo número de regresiones declaradas.

## Notas

- **2026-10-27 (reorganización, RDA-014):** creada con las subfases 6.4 a 6.6 de la antigua Épica 06 y ampliada a pedido del desarrollador (servicios y selectores por dominio, modelos por dominio, SOLID). La propuesta de usar el patrón repositorio y DTOs para los modelos se descartó en RDA-015.
- **2026-12-07 (redacción de la 07-01):** las citas `views.py:NNN` en `_planificacion/` (bitácoras, iteraciones, auditorías y registro) se refieren al archivo único anterior a `v7.1-vistas-modulos` y no se reescriben. Para ubicarlas en el código nuevo, busca la función por su nombre en `pedidos/views/`.
- **2026-12-15 (07-01 `Terminada`, día 0 en producción):** desplegada como `v7.1-vistas-modulos` (commit `4daabd0`, objeto `5d6d268`; retroceso `v6.4-modulo-bd`), sin migraciones, `pip` ni `collectstatic`; rutas, registrador (`pedidos.views`, 0 líneas con submódulo) y arranque (`aplicacion_lista` 0,56 s, `ready_in=2s`) sin cambios atribuibles. **Salvedad:** `importtime` de `pedidos.views` en el servidor dio 56,1 ms acumulados (una corrida; `panel` 36,6 ms); ningún módulo pasa de 50 ms, pero la suma del paquete sí, y el umbral de 50 ms venía de medidas locales (19,9 ms). Abierta en el registro, sección 3. La Épica 07 sigue en curso.
- **2026-12-15 (redacción de la 07-02, solo documentos):** [iteración](iteracion-07-02-capa-de-servicios-y-selectores.md) y [bitácora de redacción](../../99_bitacora/epica-07-arquitectura-codigo/bitacora-07-02-redaccion.md), `Pendiente`, con diez decisiones abiertas (D1 a D10, `PENDIENTE_DESARROLLADOR`). **Este documento no se corrige:** el alcance 2 sigue como está y las contradicciones quedan **sin resolver**, con propuesta. (1) AUD-02-014: el alcance 2 la incluye «según la respuesta del cliente»; la RDA-029 la lleva a la Épica 14 y deja abiertos sus puntos 8 y 9 (D4, recomendada: sacarla). (2) AUD-02-015 cambia un tipo y la épica exige refactor puro (D5 y D6, recomendada: último paso, redondeo idéntico y despliegue propio, `v7.3-cantidades-decimal`). (3) El cotizador (RDA-031, 10-03) solo encuentra aquí un lugar, `services/cotizaciones.py`; no se crea nada suyo. (4) Destino de `consultas.py` y de la lista de respaldos (D2 y D3). Si el desarrollador resuelve D4 o D5 en otro sentido, el alcance 2 se corrige con una nota fechada.
- **2026-12-15 (decisiones de la 07-02, dichas por el desarrollador):** D1 a D10 resueltas (todas las recomendadas: D5 B y D6 B). **AUD-02-014 sale de la 07-02** (D4 A) y queda en la Épica 14 con la RDA-029 (puntos 8 y 9 abiertos): la mención del alcance 2 ya no rige. **AUD-02-015 va en el bloque F** de la 07-02, con despliegue propio (`v7.3-cantidades-decimal`); el refactor se despliega antes como `v7.2-servicios-selectores`. **La 07-03 pasa a `v7.4`.**
- **2026-12-16 (07-02 desplegada, día 0 en lecturas):** bloques A a E desplegados como `v7.2-servicios-selectores` (commit `87b7369`, objeto `17a94ec`; partida y retroceso `v7.1-vistas-modulos`), sin migraciones, `pip` ni `collectstatic`; el bloque F **no viaja** y sigue siendo `v7.3-cantidades-decimal`. Las pantallas de lectura, en el servidor y en la réplica, sin error [dicho]; ninguna línea del registro dice `pedidos.services` ni `pedidos.selectors`. **Lo que sube:** el `importtime` de `pedidos.views` en el servidor pasó de una mediana de 14,5 a 34,4 ms (**+20,0 ms**, tres corridas por serie; en local, +6,5 ms): se avisa y no bloquea (D10). **Lo que falta:** la primera escritura real del negocio; hasta que ocurra, **la 07-02 no pasa a `Terminada`** y el criterio de término («crear, editar, convertir y pagar pasan por servicios con pruebas directas») está cumplido en el código y **sin comprobar en producción**. La Épica 07 sigue en curso. Detalle: [bitácora de despliegue](../../99_bitacora/epica-07-arquitectura-codigo/bitacora-07-02-despliegue.md).
