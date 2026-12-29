# Iteración 15-09 · Formularios, confirmaciones y páginas de error

- **Épica:** 15 · Diseño visual
- **Estado:** Terminada, con salvedades (2026-12-29): en producción como `v15.9-formularios` (`59eab9a`); [producción](../../99_bitacora/epica-15-diseno-visual/bitacora-15-09-produccion.md). Texto anterior: En revisión (2026-12-29)
- **Salvedades:** un criterio sin marcar, el de contraste y 12 px (pendiente de la 15-10); el SHA-256 del respaldo en el servidor se leyó después del checkout; sin comprobar en producción guardar, convertir, reabrir, pagar, eliminar, restaurar, los errores de validación, la página 500, Safari, Firefox ni lector de pantalla; el primer pedido real, por observar.
- **Etapas (decisión del desarrollador, 2026-12-29):** tres etapas y un solo despliegue. A: crear y editar pedido ([bitácora](../../99_bitacora/epica-15-diseno-visual/bitacora-15-09-a.md)). B: los demás formularios; «Restaurar BD» se revisa con superusuario temporal ([bitácora](../../99_bitacora/epica-15-diseno-visual/bitacora-15-09-b.md)). C: confirmaciones, 404 y 500 ([bitácora](../../99_bitacora/epica-15-diseno-visual/bitacora-15-09-c.md)).
- **Despliegue (2026-12-29):** `v15.9-formularios` desplegado y verificado, sin retroceso ([`despliegue.md`, 3.43](../../../docs/operacion/despliegue.md)); retroceso, `v15.8-listados-detalles`. El desarrollador probó en su réplica las confirmaciones, «Editar cliente», «Editar producto» y un pedido solo con teclado [dicho]; los criterios sin marcar no quedan cubiertos con eso. **(2026-12-29, después del cierre)** El desarrollador informó comprobaciones propias más amplias [dicho], que cubren teclado, desborde a 360 px y listas del editor (criterios, abajo).
- **Subfase del plan:** ninguna (anexo 5.4 del plan; RDA-032)
- **Depende de:** 15-02
- **RDA relacionadas:** RDA-013 (mensajes sin detalles técnicos), RDA-032
- **Hallazgos que cierra:** Parte visual de AUD-05-008 en `producto_confirm_delete.html`; aporta a AUD-06-002 y AUD-06-005
- **Cambio de esquema:** Ninguno
- **Respaldo previo al despliegue:** Sí, el de rutina
- **Etiqueta propuesta:** `v15.9-formularios`
- **Referencia visual:** No tiene captura propia: se deriva de [sistema](referencias/capturas/sistema-oscuro.webp) y de los campos de [acceso](referencias/capturas/acceso-oscuro.webp). **El agente muestra el primer formulario terminado (crear pedido) al desarrollador y espera su aprobación antes de seguir con los demás.**
- **Reglas comunes:** [definición de la épica](definicion-epica-15.md#reglas-comunes-a-todas-las-iteraciones)

## Objetivo

Que registrar un pedido, una cotización o un pago sea claro también en el celular, y que confirmar algo irreversible no deje dudas.

## Qué hay hoy

Leído en `main` = `e20300c` (2026-12-15). Verificar de nuevo en el paso 0.

- **Formularios:** `crear_pedido` y `editar_pedido`, `crear_cotizacion` y `editar_cotizacion`, `convertir_a_pedido`, `duplicar_pedido`, `ingresar_pago` y `editar_pago`, clientes, productos y `restaurar_bd`.
- **Confirmaciones:** eliminar pedido, cotización, pago, cliente y producto, el modal general de `base.html` y los de `index.js`.
- **Errores:** `404.html` y `500.html`.
- Pedido y cotización avanzan por pasos: los siguientes se ven apagados hasta completar el anterior. `index.js` depende de identificadores y clases de estas plantillas, y calcula los totales en pantalla.
- Las tarjetas de paso llevan una franja amarilla a la izquierda.
- Editar un pedido dice «Sigue los pasos para crear la orden de trabajo».

## Tareas

1. **Campos** con `_campo_formulario.html`: etiqueta arriba, ayuda debajo y error junto al campo con ícono, texto y `aria-describedby`. Los obligatorios se indican con texto, no solo con color.
2. **Pasos:** número en círculo amarillo, título y recuadro, sin la franja lateral. Los pasos que faltan se distinguen con una frase («Completa el paso anterior») y siguen siendo legibles: no basta con bajar la opacidad.
3. **Tabla de ítems:** cantidades y precios alineados a la derecha. Bajo 768 px, cada ítem es un bloque con sus campos. El total queda siempre a la vista al final de la lista.
4. **Botones finales:** principal a la derecha y «Cancelar» como secundario. En el celular, a todo el ancho y el principal primero.
5. **Editar pedido:** la bajada pasa a «Modifica los datos del pedido y guarda los cambios.».
6. **Confirmaciones:** qué se va a borrar, qué consecuencia tiene y, donde ya se exige, escribir la palabra. El botón de peligro dice la acción («Eliminar pedido»). Sin parpadeos. Los textos de advertencia se conservan.
7. **Selectores con búsqueda, editor de texto y avisos emergentes:** aplicar los tokens a lo que haya decidido la 08-07.
8. **404 y 500:** mismo lenguaje visual, qué pasó y un enlace al panel. La 500 no puede depender de la base de datos ni de la sesión.
9. **Antes de tocar cada plantilla**, listar los identificadores, nombres, clases y atributos `data-` que usa `index.js` y comprobar al final que siguen.
10. **Formularios y campo de precio a 360 px (pendiente recibido el 2026-12-24).** Ningún formulario de «Qué hay hoy» se desborda ni corta campos, y el campo de precio para agregar un ítem, en pedido y cotización, muestra el número completo (hoy es tan angosto que no se ve).
11. **Listas del editor de texto (pendiente recibido el 2026-12-24).** Mientras se escribe, las listas con viñetas muestran viñetas y las numeradas, números. Hoy se guardan bien, pero el reinicio de Tailwind las oculta.
12. **Color de advertencia (decisión del 2026-12-24).** Los tonos `amber` de la confirmación de eliminar pedido pasan a los tokens del sistema.
13. **Revisión de la página 500 (decisión del 2026-12-25; salvedad de la 15-01).** La 500 no se revisó con los estilos de la 15-01, ni en local ni en producción. Se abre dibujada por el navegador, en claro y oscuro, a 360 y 1280 px, con los estilos vigentes y la navegación de la 15-02.

## Qué no cambia

- Nombres de campos, validaciones, cálculos, `items_json`, envío único (`envio_unico`), `data-bloquear-envio` y `csrf_token`.
- La fecha obligatoria, el método de pago obligatorio y el candado de precio: los traen otras épicas. Si ya están, se conservan.

## Pruebas

- Cada formulario conserva sus campos: se compara la lista de `name` antes y después.
- Un error de validación se muestra junto a su campo, con `aria-describedby`, y conserva lo escrito.
- La 500 se dibuja sin base de datos.
- Las pruebas de creación, edición, conversión, pagos, envío único y confirmación siguen en verde.

## Criterios de aceptación

- [x] Recorrido completo en el servidor de pruebas, en escritorio y a 360 px: crear cliente, crear pedido con dos ítems y abono, editarlo, ingresar un pago, crear y convertir una cotización, y eliminar.
- [x] Los totales de `index.js` coinciden con los de antes en un pedido con cantidades decimales. (Iguales que antes; el descuadre anterior con 3 decimales está en la bitácora C y en el registro.)
- [x] Cada formulario se completa solo con el teclado. (Evidencia [dicho]: el desarrollador completó sin mouse pedido, cotización, convertir, reabrir, pago, cliente, producto y «Restaurar BD». Entorno y fecha no informados; sin mediciones registradas por el agente.)
- [ ] Ningún texto bajo el contraste mínimo ni bajo 12 px, incluidos los textos de ejemplo de los campos. (En «Convertir», con abono 0, hay poco contraste. Pendiente de la [15-10](iteracion-15-10-revision-final.md), tarea 12.)
- [x] Consola sin errores ni infracciones de la política de contenido. (En local, por etapas; en producción, P22 recorrió formularios y confirmaciones en el computador, sin guardar [dicho].)
- [x] A 360 × 800, en cada formulario de «Qué hay hoy», `scrollWidth` del documento no supera su `clientWidth` (medido) y ningún campo queda cortado. (Evidencia [dicho]: el desarrollador midió a 360 × 800 que ningún formulario se desborda hacia los lados, incluidos «Editar cliente» y «Editar producto». Entorno y fecha no informados; sin mediciones registradas por el agente.)
- [x] A 360 × 800, en pedido y cotización, el campo de precio para agregar un ítem muestra completo un precio de siete cifras (`1500000`): su `scrollWidth` no supera su `clientWidth` (medido).
- [x] En el editor de texto de pedido y de cotización, en claro y oscuro, una lista con viñetas muestra viñetas y una numerada muestra números mientras se escribe. (Evidencia [dicho]: el desarrollador lo vio en las ocho combinaciones. Entorno y fecha no informados; sin mediciones registradas por el agente.)
- [x] La plantilla de la confirmación de eliminar pedido no tiene ningún tono `amber` (búsqueda).
- [x] La página 500 se vio en el navegador, en claro y oscuro, a 360 y 1280 px: se lee completa, con sus estilos, sin desplazamiento horizontal y sin errores de consola. La bitácora dice cómo se provocó. (La consola muestra solo el aviso del propio código 500.)

## Fuera de alcance

- Cambiar el orden de los pasos o los campos. El cotizador por medidas (10-03) y la casilla de prioridad (Épica 10) rediseñan su parte.
- El precio que parte en 0 (AUD-05-005): va con el candado de precio, en la Épica 08.

## Datos requeridos del cliente

- Ninguno.
