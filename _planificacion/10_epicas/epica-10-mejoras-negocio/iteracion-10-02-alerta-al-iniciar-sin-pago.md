# Iteración 10-02 · Alerta al iniciar un pedido sin pago

- **Épica:** 10 · Mejoras para el negocio
- **Estado:** **Pendiente (redactada el 2026-12-03, decisiones abiertas).** Sin implementar.
- **Tipo:** mejora de negocio, no hallazgo: **no lleva gravedad** (RDA-022 solo clasifica fallas).
- **Origen:** decisiones del desarrollador, dichas por él el 2026-12-03.
- **Número:** 10-02 es el correlativo libre de la épica: solo existe la 10-01 y no hay números sin uso que respetar (RDA-014).
- **RDA relacionadas:** RDA-007 (un propósito), RDA-014 (numeración), RDA-023 y RDA-024 (dónde van las mejoras).
- **Encaje en la épica:** el objetivo escrito de la Épica 10 es el tablero «Trabajo Semanal», y esta mejora toca el detalle del pedido. **`PENDIENTE_DESARROLLADOR`:** confirmar que cabe en la Épica 10. Ver «Avisos».
- **Cambio de esquema:** ninguno. **Inventario de eventos:** sin cambios (se reutiliza `pedido_estado_cambiado`).
- **Despliegue:** uno, con `collectstatic` si el modal se escribe en `index.js` [inferido].

## Objetivo

Cuando alguien inicia un pedido (PENDIENTE → EN_PROCESO) que no tiene ningún abono, la aplicación le explica el riesgo de trabajar sin anticipo y le pide escribir `INICIAR` para confirmar. **Solo advierte, no bloquea.** Si el pedido tiene cualquier abono, el botón funciona como hoy.

## Lo que hay hoy (verificado en el código el 2026-12-03)

- **`cambiar_estado_pedido`** (`pedidos/views.py:441`):
  - Acepta solo POST (`require_POST`) y cualquier estado de `Pedido.ESTADO_CHOICES`, desde cualquier estado.
  - Guarda el pedido y, si el estado cambió, llama a `registrar_evento('pedido_estado_cambiado', …)` con el resumen `Pedido #N: ANTERIOR -> NUEVO`.
  - No usa `transaction.atomic`. El evento se escribe con `on_commit`.
  - Siempre redirige al detalle.
- **`RegistroEvento`** (`pedidos/models.py:323`) no tiene un campo «detalle»: guarda `momento`, `tipo`, `usuario`, `entidad`, `entidad_id` y `resumen` (`CharField` de 255). El inicio sin pago va en el texto de `resumen`.
- **Botones** (`pedido_detail.html:63-93`): con estado PENDIENTE solo está «Iniciar Pedido (En Proceso)»; con EN_PROCESO, «TERMINAR PEDIDO». Los dos son formularios POST con `data-bloquear-envio`.
- **WhatsApp:**
  - `Cliente.telefono_whatsapp` (`models.py:21`) es una propiedad que limpia `telefono`; queda vacía si no hay teléfono.
  - El detalle ya tiene un enlace `wa.me` (`pedido_detail.html:255-256`) con saludo, número y resumen del pedido, y sin monto.
- **Saldos:** el detalle se carga con `con_saldos(...)` (05-02), que anota `pagado_db` con `Coalesce(Sum('pagos__monto'), 0)` (`pedidos/consultas.py:29`). Saber si el pedido no tiene pago no suma consultas.
- **El riesgo ya se mide:** el KPI de riesgo de estadísticas de pagos cuenta los pedidos `EN_PROCESO` con pagado 0 (`views.py:1740-1741`). Esta mejora apunta a que ese número no crezca sin que nadie lo note.
- **Mensajes:** `base.html` solo pinta los mensajes de error (03-04).

## Alcance

1. **Modal al iniciar sin pago.** En el detalle, con estado PENDIENTE y **total pagado = 0**, el botón «Iniciar Pedido» abre un modal en lugar de enviar el formulario.
   - El modal explica en lenguaje simple el riesgo de trabajar sin anticipo: material y horas sin respaldo si el cliente no vuelve.
   - Tiene un campo donde hay que escribir `INICIAR`. El botón «Iniciar de todos modos» se habilita solo con la palabra exacta (sin distinguir mayúsculas: ver D3).
   - Tiene un botón «Cancelar».
   - Sigue la fila «Modal de confirmación» de `DESIGN.md`: explica la consecuencia y la acción se envía como formulario POST.
2. **Con cualquier abono no hay modal.** Si el total pagado es mayor que 0, el botón funciona directo, como hoy. **No se calcula ningún porcentaje** (ni el 50 % ni otro).
3. **Servidor:**
   - `cambiar_estado_pedido` vuelve a calcular en el servidor si el pedido tiene pagos: no confía en el navegador.
   - En una transición desde PENDIENTE sin pagos hacia EN_PROCESO, exige el campo `confirmacion` con la palabra correcta (D1).
   - Si la palabra falta o es otra, no cambia el estado, no registra evento y vuelve al detalle con un mensaje de error.
   - Si es correcta, cambia el estado y agrega «sin pago» al resumen del evento: `Pedido #N: PENDIENTE -> EN_PROCESO (sin pago)`.
4. **Botón de WhatsApp dentro del modal.**
   - Usa `Cliente.telefono_whatsapp`, con un mensaje prellenado genérico: un saludo y el número del pedido, **sin monto** (texto exacto en D2).
   - Si el cliente no tiene teléfono, el botón no aparece.
   - Es un enlace que abre WhatsApp: no escribe en la base.
5. **Botón directo a TERMINADO.** Si la idea 1 de la sección 4 del registro se adopta, la misma regla cubre PENDIENTE → TERMINADO sin pago: mismo modal, palabra según D4 y la marca «(sin pago)» en el evento. Mientras no exista ese botón, la regla del servidor se aplica igual a toda transición que salga de PENDIENTE sin pagos, porque la vista ya acepta PENDIENTE → TERMINADO por POST.

## Fuera de alcance

- Cambiar el modelo, los estados o el inventario de eventos.
- Calcular montos, porcentajes o sugerir un anticipo.
- Bloquear el inicio: la palabra confirma, no prohíbe.
- Avisos fuera del detalle del pedido (tablero, listado): si la idea B de la Épica 10 agrega cambios de estado desde el tablero, esa iteración reutiliza esta regla.
- Migrar teléfonos (iteración de teléfonos de la Épica 10, RDA-023).

## Decisiones abiertas (`PENDIENTE_DESARROLLADOR`)

| # | Decisión | Opciones |
| :- | :------- | :------- |
| D1 | Quién exige la palabra | **A (Recomendada):** el navegador y también el servidor; sin la palabra, el servidor no cambia el estado. Así el aviso no se salta con un JavaScript viejo en caché (riesgo ya visto en la 14-06). B: solo el navegador (más simple, pero un envío sin JavaScript inicia sin aviso). |
| D2 | Texto de WhatsApp | **Propuesta:** «Hola! Te escribo de Manza Gráfica por el pedido #N. Para comenzar el trabajo necesitamos un abono. ¿Te puedo enviar los datos de transferencia?». Sin monto. Lo confirma el desarrollador o el dueño. |
| D3 | Cómo se compara la palabra | **A (Recomendada):** sin distinguir mayúsculas ni espacios a los lados (`iniciar` vale). B: exacta. |
| D4 | Palabra para PENDIENTE → TERMINADO | Solo si se adopta el botón directo: **A:** la misma `INICIAR`. **B:** `TERMINAR`. |
| D5 | Qué cuenta como «sin pago» | **A (Recomendada):** total pagado = 0, coherente con el KPI de riesgo (`pagado_db=0`). Un pago de $0, que `PositiveIntegerField` permite, no cuenta como abono. B: que no exista ninguna fila de pago. |

## Criterios de término

- [ ] Con estado PENDIENTE y total pagado 0, «Iniciar Pedido» abre el modal; sin la palabra correcta, el estado no cambia (navegador y, con D1-A, servidor).
- [ ] Con la palabra correcta, el pedido pasa a EN_PROCESO y el evento dice `(sin pago)`.
- [ ] Con cualquier abono mayor que 0, el botón funciona directo, sin modal y con el evento de siempre.
- [ ] El botón de WhatsApp aparece solo si hay teléfono y su mensaje no trae montos.
- [ ] La transición PENDIENTE → TERMINADO sin pagos sigue la misma regla en el servidor.
- [ ] GET a la ruta de cambio de estado sigue respondiendo 405.
- [ ] El detalle del pedido no suma consultas: se mide con `CaptureQueriesContext` antes y después (regla 8.12).
- [ ] Revisión de pantallas a 360 × 800 y 1280 × 800, en modo claro y oscuro, con foco visible y contraste AA (regla 8.17).
- [ ] Suite completa en verde, `check` sin errores y `makemigrations --check` sin cambios.

## Pruebas esperadas

En un archivo nuevo, por ejemplo `pedidos/tests/test_inicio_sin_pago.py`, con las factorías. Es una mejora y no una corrección, así que **no consume números R**. Se escriben antes que el código (regla 8.15) y deben fallar al principio.

1. **Sin pago, palabra correcta:** el estado pasa a EN_PROCESO y hay un solo evento, con `(sin pago)` en el resumen.
2. **Sin pago, palabra incorrecta** (`INICIA`, vacía, `TERMINAR`): el estado sigue en PENDIENTE, no hay evento y queda un mensaje de error.
3. **Sin pago, sin el campo** (envío sin JavaScript): igual que el caso 2 si D1 = A.
4. **Con un pago de $1:** sin palabra, pasa a EN_PROCESO; el evento no dice `(sin pago)`.
5. **Pagado completo:** igual que el caso 4.
6. **PENDIENTE → TERMINADO sin pago:** misma regla que el caso 2 y el caso 1.
7. **EN_PROCESO → TERMINADO sin pago:** sin cambios respecto de hoy (la regla solo mira las salidas de PENDIENTE).
8. **Detalle, cliente sin teléfono:** el HTML no trae el enlace de WhatsApp del modal.
9. **Detalle, cliente con teléfono:** el enlace usa `wa.me/<telefono_whatsapp>` y el texto no contiene `$` ni el valor de venta.
10. **Detalle, con pago:** el HTML no trae el modal (o lo trae desactivado, según cómo se implemente).
11. **Consultas del detalle:** el mismo número con y sin pagos.

## Por qué va en este orden

1. **Pruebas primero:** fijan la regla del servidor (casos 1 a 7) antes de tocar la vista. Ahí está el riesgo real: que el aviso se salte.
2. **Servidor antes que la interfaz:** con D1-A, el servidor es la red de seguridad. El modal es la ayuda visual. Si el modal falla, el servidor igual protege.
3. **Plantilla y modal después:** dependen de saber qué campo espera el servidor (`confirmacion`).
4. **WhatsApp al final:** es un enlace sin escritura, de bajo riesgo, y su texto depende de D2.
5. **Respecto de otras iteraciones:** va antes que cualquier botón directo a TERMINADO (idea 1 de la sección 4 del registro), para que ese botón nazca ya cubierto. Respecto de las precondiciones de la Épica 10 (Épicas 07 y 08), ver «Avisos».

## Qué se aprende

- **El navegador ayuda, el servidor decide.** Un modal se puede saltar (JavaScript viejo, un envío a mano). Por eso la regla vive también en la vista, igual que con los precios (`AGENTS.md`, sección 9: nunca confiar en lo que calcula el navegador).
- **Advertir no es bloquear.** La palabra escrita obliga a leer sin quitarle la decisión al usuario. Es un patrón de «fricción intencional» para acciones con costo.
- **Reutilizar antes que crear.** El evento existente con un resumen más rico evita una migración y un tipo nuevo (RDA-008). La trazabilidad sale gratis.
- **Medir lo que ya existe.** El KPI de riesgo ya cuenta los pedidos en proceso sin pago: es la métrica para saber si la mejora sirvió.

## Avisos

1. **Objetivo de la épica.** La Épica 10 se define como mejoras del tablero «Trabajo Semanal», y esta iteración toca el detalle del pedido. Su «Fuera de alcance» dice que las mejoras de otras pantallas se anotan en la sección 4 y se evalúan aparte. **`PENDIENTE_DESARROLLADOR`:** confirmar que cabe en la Épica 10, sin cambiar su objetivo escrito.
2. **10-01 todavía no existe.** La definición dice que la 10-01 elige las mejoras y que cada una es después una iteración. Esta 10-02 se redacta antes que la 10-01. **`PENDIENTE_DESARROLLADOR`:** confirmar el orden.
3. **Precondiciones de la épica.** Las Épicas 07 y 08 deben estar completas, y esta mejora no depende de ellas. Por la RDA-024, una mejora acotada, de un despliegue, sin rediseño y sin dependencia de 07 u 08 cabe en la Épica 14 como mejora puntual. El desarrollador la puso en la Épica 10, así que se respeta. Si se necesita antes, la decisión de mover la épica es suya.
4. **Pruebas existentes.** Si alguna prueba compara el resumen exacto de `pedido_estado_cambiado`, puede cambiar [inferido, no revisado].
5. **Teléfonos.** La iteración de teléfonos (RDA-023) cambiará el formato guardado. `telefono_whatsapp` tendrá que seguir dando un número válido para `wa.me`.
