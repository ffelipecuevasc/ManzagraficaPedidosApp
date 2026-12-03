# Iteración 00-07 · Correcciones tempranas II

- **Épica:** 00 · Blindaje y punto de retorno (reabierta el 2026-10-27 solo para esta iteración; **cerrada de nuevo como Terminada el 2026-11-17**, ver [definicion-epica-00](definicion-epica-00.md))
- **Estado:** **Terminada (2026-11-17, decisión del desarrollador, dicha por él).** Desplegada el 2026-11-04 como `v0.3-doble-envio`; medición del 2026-11-16 hacia las 23:13 con `segundos_repetidos=0` en 12 de 13 días con registro; salvedad: el 2026-11-08 (domingo) salió con `lineas=0` y no se sabe si fue falta de uso o de registro. Estado anterior, superado el 2026-11-17: En revisión (desplegada el 2026-11-04 como `v0.3-doble-envio`; ~~falta la medición del 2026-11-11~~ falta la medición: no se hizo el 2026-11-11 (dicho por el desarrollador, 2026-11-16) y se hace antes del despliegue de la 03-05, el 2026-11-17). Implementada y verificada en local el 2026-10-27 ([bitacora-00-07-revision](../../99_bitacora/epica-00-blindaje/bitacora-00-07-revision.md)); despliegue y validación en [bitacora-00-07-despliegue](../../99_bitacora/epica-00-blindaje/bitacora-00-07-despliegue.md). ~~Despliegue sin fecha, domingo 2026-11-01~~
- **Subfase del plan:** 0.6 (continuación; nueva, por hallazgos de producción del 2026-10-27)
- **Depende de:** 00-05 (protocolo de despliegue). En producción, va después de validar `v1.2-capturas` (decisión 5).
- **RDA relacionadas:** RDA-007
- **Hallazgos que cierra:** ninguno por completo. Avanza AUD-04-001 (el lado del servidor queda en la 03-04).
- **Cambio de esquema:** Ninguno (sin migración). ~~Ninguno (solo plantilla o JavaScript; riesgo de Clase 1 en el sentido de que no toca datos ni estructura)~~ Reemplazado el 2026-10-27: las clases de `AGENTS.md` (sección 8, regla 1) solo clasifican migraciones.
- **Respaldo previo al despliegue:** No (no toca datos ni esquema), pero sí etiqueta y despliegue propios
- **Etiqueta:** `v0.3-doble-envio`
- **Partida y destino de retroceso:** `v1.2-capturas`
- **Ventana:** real: 2026-11-04, con reinicio efectivo a las 01:32:51 (hora de Chile), después de validar `v1.2-capturas` (2026-11-04); ~~domingo 2026-11-01~~
- **Evidencia:** [evidencia-00-07](evidencia-00-blindaje/evidencia-00-07.md)

## Objetivo

Que un doble clic en «Crear Pedido» no envíe dos veces el formulario de pedido, ni al crear ni al editar, con una corrección mínima del lado del cliente que se despliega sola, antes de que la Épica 03 pueda empezar.

`pedidos/templates/pedidos/pedido_form.html` es una plantilla compartida: la renderizan `crear_pedido` y `editar_pedido`. Las cotizaciones (`cotizacion_form.html`, que usa el mismo id `pedidoForm`) no se tocan.

> ~~Que un doble clic en «Confirmar» de «Nuevo pedido» no cree dos pedidos, con una corrección mínima del lado del cliente que se despliega sola, antes de que la Épica 03 pueda empezar.~~ Reemplazado el 2026-10-27 (decisión 1): el alcance es crear y editar, y el botón dice «Crear Pedido».

## Contexto

El 2026-10-27 a las 14:36:20, dos `POST /pedidos/nuevo/` en el mismo segundo crearon dos pedidos (AUD-04-001). El botón `id="btn-confirmar-pedido"` de `pedido_form.html` (cerca de la línea 416), con el texto **«Crear Pedido»** (también en modo edición), no se desactiva al enviar, y ningún manejador escucha el `submit` del formulario. La 00-06 resolvió lo mismo en el acceso y dejó «los demás formularios» para la 03-04. Esta iteración adelanta solo el formulario de pedido; la 00-06 no se reabre. `DESIGN.md` (sección 5.1) ya pide que un botón que envía un formulario se deshabilite tras el primer clic.

## Tareas

1. En `pedido_form.html`, agregar al botón `btn-confirmar-pedido` los elementos `data-texto-normal`, `data-texto-procesando` («Guardando…», válido para crear y editar), `data-icono-normal` y `data-icono-procesando` (ícono que gira), y las clases `disabled:` del botón de acceso.
2. Un script propio de la plantilla en `{% block scripts %}` (que `base.html` carga después de `index.js`), atado al `submit` del formulario `pedidoForm` y no al `click`: desactiva el botón, marca `aria-busy`, cancela un segundo `submit` y restaura el botón en `pageshow`. Patrón de la 00-06 en `login.html`. No se toca `index.js`.
3. Revisión manual en la réplica, en escritorio y a 360 px, modo claro y oscuro: crear, editar y «Nueva cotización» sin cambios.
4. Despliegue propio con la lista de comprobación de `docs/operacion/despliegue.md` y la etiqueta `v0.3-doble-envio` ([evidencia-00-07](evidencia-00-blindaje/evidencia-00-07.md)).

> Texto original de las tareas (reemplazado el 2026-10-27 por las decisiones 1 a 3):
> 1. ~~En «Nuevo pedido», desactivar `btn-confirmar-pedido` al primer envío del formulario `pedidoForm` y mostrar que se está procesando, siguiendo el patrón de la 00-06 en el acceso.~~
> 2. ~~Si el envío no ocurre (validación del navegador o del propio JavaScript que lo cancela), el botón vuelve a quedar disponible.~~ Se conserva como criterio.
> 3. ~~Revisión manual en la réplica, en escritorio y a 360 px.~~
> 4. ~~Despliegue propio con la lista de comprobación de `docs/operacion/despliegue.md` y etiqueta propia.~~

## Criterios de aceptación

- [x] En la réplica, un doble clic rápido en «Crear Pedido» al crear deja un solo pedido nuevo (conteo de pedidos antes y después en la bitácora). ~~«Confirmar» de «Nuevo pedido»~~
- [x] En la réplica, un doble clic rápido en «Crear Pedido» al editar deja un solo guardado (la edición tampoco se envía dos veces).
- [x] El botón queda desactivado y muestra «Guardando…» con su ícono tras el primer clic, con contraste y foco visibles (escritorio y 360 px, modo claro y oscuro).
- [x] Si la validación nativa del navegador impide el envío, el botón sigue disponible.
- [x] Al volver con «atrás» después de enviar, el botón vuelve a su estado normal (`pageshow`).
- [x] «Nueva cotización» se comporta igual que antes.
- [x] `python manage.py test pedidos` sin cambios en el recuento (`Ran 184 tests`, `OK (expected failures=19)`), `check` sin errores y `makemigrations --check --dry-run` sin cambios. **2026-10-27:** `check` sin problemas y `makemigrations` sin cambios; las pruebas no corrieron porque el contenedor MySQL estaba apagado (bitácora). **Revisión del 2026-10-27:** `Ran 184 tests`, `OK (expected failures=19)`, antes y después del cambio de texto ([bitacora-00-07-revision](../../99_bitacora/epica-00-blindaje/bitacora-00-07-revision.md)).
- [x] El botón dice «Editar Pedido» al editar y «Crear Pedido» al crear (decisión 7; observado por el desarrollador en la revisión del 2026-10-27).
- [x] Desplegada con su propia etiqueta, `v0.3-doble-envio`, distinta de `v1.2-capturas`. **Medido el 2026-11-04:** etiqueta anotada (objeto `e68f87212245679d68ba8340db46cd9c3218419d`) sobre `5dc82a8`, publicada (`ls-remote`, una línea); en el servidor, `describe` = `v0.3-doble-envio`; reinicio efectivo a las 01:32:51; sin migraciones, `pip` ni `collectstatic`; sin retroceso ([evidencia-00-07](evidencia-00-blindaje/evidencia-00-07.md), partes B y C).
- [x] `v1.2-capturas` apunta al último commit anterior a la 00-07, y `git diff --stat <ese commit>..v0.3-doble-envio` muestra solo `pedido_form.html` y documentos (evidencia, parte B). **Medido el 2026-11-04:** `v1.2-capturas` → `81005df`; el `diff` sin `_planificacion` ni `docs` lista solo `pedido_form.html` (1 archivo, 41 inserciones, 3 eliminaciones).
- [x] Una semana después del despliegue, `access.log` no muestra dos `POST /pedidos/nuevo/` en el mismo segundo (evidencia, parte D). **Medición hecha el 2026-11-16 hacia las 23:13 (dicho por el desarrollador; marcado el 2026-11-17 al pasar la iteración a Terminada, por decisión suya):** 12 de 13 días con registro (2026-11-04 a 2026-11-16) y `segundos_repetidos=0` en todos; **salvedad:** el 2026-11-08 (domingo) salió con `lineas=0` y no se sabe si fue falta de uso o de registro; el 2026-11-17 (UTC) también salió con `lineas=0`, pero solo llegaba hasta la hora de la medición; cumple, ver la parte D de [evidencia-00-07](evidencia-00-blindaje/evidencia-00-07.md). Texto anterior (antes de marcar): ~~medición el **2026-11-11, hacia las 01:32** (hora de Chile)~~ la medición no se hizo el 2026-11-11 (dicho por el desarrollador, 2026-11-16); se hace **antes del despliegue de la 03-05** (2026-11-17), con 12 o 13 días desde el reinicio en lugar de siete y el guion ajustado de la parte D de [evidencia-00-07](evidencia-00-blindaje/evidencia-00-07.md).

## Fuera de alcance

- **Protección del lado del servidor** (token de envío único o idempotencia) en pedido, cotización y pago: 03-04 (AUD-04-001).
- **Los demás formularios** (cotización, pago, conversión): 03-04. ~~(editar pedido, cotización, pago, conversión)~~ La edición de pedido entra por la decisión 1.
- **Regresión R21** («dos POST idénticos crean un solo pedido»): 03-04. Esta iteración no la escribe, porque un bloqueo en el navegador no la hace pasar.
- Indicador de carga y confirmación visible en todos los envíos: Épica 08 (08-07).
- Detectar o limpiar duplicados históricos: 06-04.
- `index.js`, incluida la validación de montos que busca `btn-submit-pedido` (inexistente): solo se registra como propuesta.
- ~~El texto «Crear Pedido» en modo edición: solo se registra como propuesta.~~ Reemplazado el 2026-10-27 por la decisión 7: entra en esta iteración.
- La compatibilidad del ícono que gira con `DESIGN.md` (sección 8): pendiente registrado, no se resuelve aquí.

## Datos requeridos del cliente

- Ninguno. Conviene avisar a Manza Gráfica de la ventana del despliegue.

## Decisiones del desarrollador (2026-10-27)

1. **Alcance:** crear y editar pedido (`crear_pedido` y `editar_pedido` renderizan `pedido_form.html`). Las cotizaciones quedan fuera (03-04).
2. **Ubicación del código:** un script propio en `pedido_form.html`, dentro de `{% block scripts %}`, que `base.html` carga después de `index.js` (`base.html:317` y `:319`). No se toca `index.js`: su manejador del id `pedidoForm` alcanza también a `cotizacion_form.html`, y no tocar estáticos evita `collectstatic`.
3. **Indicador:** texto de procesando e ícono que gira, igual que la 00-06 en `login.html` (`disabled`, `aria-busy`, los cuatro elementos `data-*`, cancelar el segundo `submit` y restaurar en `pageshow`). La posible contradicción con `DESIGN.md` (sección 8) queda como pendiente en el registro.
4. **Etiqueta:** `v0.3-doble-envio`. **Destino de retroceso:** `v1.2-capturas`.
5. **Orden en producción (~~domingo 2026-11-01~~; real: 2026-11-04, reinicio efectivo a las 01:32:51):** parte D de la 01-06 → `v1.2-capturas` → validación de `v1.2` → `v0.3-doble-envio` → validación. Si `v1.2` se retrocede, la 00-07 se pospone.
6. **Commits y etiquetas:** el desarrollador hace el commit de la 00-07 en `main` esta semana. El domingo, `v1.2-capturas` se crea sobre el último commit anterior a la 00-07 (`git tag -a v1.2-capturas <hash>`) y `v0.3-doble-envio` sobre la punta de `main`.

7. **Texto del botón al editar (2026-10-27, durante la revisión):** «Editar Pedido» en modo edición y «Crear Pedido» al crear, con la condición `{% if form.instance.pk %}` que ya usa el título. Se eligió sobre «Guardar cambios» porque remite al cliente a lo que está haciendo. Requiere un commit nuevo antes del despliegue.

## Notas

- **2026-10-27 (decisión del desarrollador):** se crea esta iteración y se reabre la Épica 00 solo para ella, en lugar de reabrir la 00-06 (terminada y desplegada como `v0.2-correcciones`). Origen: P4 de la Auditoría 04.
- **2026-10-27 (decisiones 1 a 6):** se ajustan objetivo, tareas, criterios, cabecera y fuera de alcance; el texto anterior queda tachado ([bitacora-00-07](../../99_bitacora/epica-00-blindaje/bitacora-00-07.md)).
- **2026-11-04 (decisión del desarrollador):** las fechas «domingo 2026-11-01» del estado, de la ventana y de la decisión 5 eran fechas de plan y se tacharon. Esta iteración sigue pendiente de despliegue y queda **sin fecha** (no se pone 2026-11-04: ese día se desplegó `v1.2-capturas`, no esta iteración). `v1.2-capturas` quedó validada el 2026-11-04 ([evidencia-01-09](../epica-01-observabilidad/evidencia-01-observabilidad/evidencia-01-09.md)), así que la condición de la decisión 5 está cumplida. Conviene avisar a Manza Gráfica de la ventana.
- **2026-11-04 (despliegue):** `v0.3-doble-envio` se desplegó esa noche (reinicio efectivo a las 01:32:51, hora de Chile; orden de Reload a las 01:32:45) y quedó validada sin retroceso: acceso, panel, listado, detalle, «Nuevo pedido» y «Editar pedido» abren y muestran el cambio, sin enviar formularios, y 0 líneas con `nivel=` desde el reinicio. Pruebas y `check --deploy` no se repitieron: el código es idéntico al de `bd07f21`, donde corrieron el mismo día. Sin respaldo nuevo (no toca datos ni esquema). Quedan sin marcar la medición de `access.log` del 2026-11-11 y el cierre de la iteración, que se hace con esa medición. La nota anterior («sin fecha») queda superada ([bitacora-00-07-despliegue](../../99_bitacora/epica-00-blindaje/bitacora-00-07-despliegue.md)).
- **2026-11-17 (cierre, decisión del desarrollador, dicha por él):** la iteración pasa a **Terminada**. La medición del 2026-11-16 cumple: 12 de 13 días con registro y `segundos_repetidos=0` en todos; el 2026-11-08 (domingo) salió con `lineas=0` y no se sabe si fue falta de uso o de registro. Los datos de la medición son dichos por el desarrollador; el agente no vio la salida ([evidencia-00-07](evidencia-00-blindaje/evidencia-00-07.md), parte D). El cierre formal de la Épica 00 (su cabecera dice «Reabierta el 2026-10-27 solo para la 00-07») no se decidió: queda como pendiente en `registro-pendientes.md`.
- **2026-11-17 (cierre de la Épica 00, decisión del desarrollador, dicha por él):** la Épica 00 pasa a Terminada ([definicion-epica-00](definicion-epica-00.md)). Reemplaza la frase de la nota anterior del mismo día que decía que su cierre «no se decidió»: esa nota se conserva como registro.
