# Bitácora 14-06 · Redacción: abono al editar un pedido (y 14-07)

- **Fecha:** 2026-12-01
- **Agente:** Claude Code (Claude Opus 5.5)
- **Estado final:** 14-06 y 14-07 **Pendientes (redactadas, decisiones abiertas)**. Solo documentos.

## Resumen

El dueño reportó que un segundo abono de $20.000 ingresado al editar el pedido 1061 no se guardó. La lectura del código lo confirma: `editar_pedido` nunca lee `abono_inicial`. Se registró **AUD-05-037 (Crítica)** y se agregó una nota a AUD-02-004. Se redactó la **14-06** (arreglo urgente) y, aparte, la **14-07** (conciliación de solo lectura en la réplica). Se cerró en el registro la propuesta de la decisión 8-A de la 03-03. No se tocó código, pruebas, configuración, migraciones ni la réplica.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `_planificacion/00_producto/auditoria-tecnica.md` | AUD-05-037 nuevo; nota fechada en AUD-02-004; notas del 2026-12-01 |
| `_planificacion/10_epicas/epica-14-mantenimiento/iteracion-14-06-abono-al-editar-un-pedido.md` | Nuevo |
| `_planificacion/10_epicas/epica-14-mantenimiento/iteracion-14-07-conciliacion-de-abonos-perdidos.md` | Nuevo |
| `_planificacion/10_epicas/epica-14-mantenimiento/definicion-epica-14.md` | Filas 14-06 y 14-07, próximo hito y nota del 2026-12-01 |
| `_planificacion/00_producto/registro-pendientes.md` | Iteración activa, filas 14-06 y 14-07, pregunta al cliente, decisiones, propuesta `exclude`, cierre de la 8-A e historial |
| Esta bitácora | Nueva |

## Verificación (lectura del código en `main`, `aa76525`)

- `pedido_form.html:381-420`: el bloque «Pago Inicial (Opcional)» se pinta sin condición, al crear y al editar.
- `forms.py:92` y `:130`: `abono_inicial` declarado y validado contra el valor de venta. `:102`: `Meta.exclude`.
- `views.py:320-361`: `editar_pedido` no lee `abono_inicial` ni toca pagos. `:256-280`: solo `crear_pedido` crea el `Pago`.
- `models.py:328`: tipo de evento `pedido_modificado`.
- `pedido_detail.html:274-276`: el botón del camino correcto dice **«Ingresar Pago»**, no «Registrar pago».
- Numeración: último AUD usado AUD-05-036; última regresión R21; 14-03 descartada y no reasignada.
- Pruebas: no se ejecutaron (solo documentos).

## Migraciones

- Ninguna.

## Decisiones tomadas

- Ninguna de producto. Las decisiones D1 a D5 de la 14-06 y D1 a D4 de la 14-07 quedan abiertas para el desarrollador.

## Pendientes y riesgos

- **Matiz del hallazgo:** con un abono mayor que el valor de venta, la edición sí muestra un error (no es silencioso). El descarte silencioso es con un abono mayor que 0 y no mayor que el valor.
- **No verificado por el agente:** que el defecto exista en `v0.0-inicial`; que `pedido_modificado` exista desde el 2026-10-25; el caso del pedido 1061 (dicho por el dueño).
- **Nombre del botón:** el mensaje al dueño usa «Ingresar Pago», que es lo que ve hoy en pantalla.
- Mientras la 14-06 no se despliegue, el defecto sigue vivo: el mensaje de abajo es la única protección.

## Comunicación al dueño (solo texto; la envía el desarrollador, no se envió)

> Hola. Encontramos por qué no se guardó el segundo abono del pedido 1061: cuando editas un pedido, el campo «Monto a Abonar» **no guarda pagos**. Lo que se escribe ahí se pierde, aunque la página no avise. Ya lo estamos corrigiendo.
>
> Mientras tanto, por favor:
>
> 1. Registra **todos los abonos posteriores** solo desde el detalle del pedido, con el botón **«Ingresar Pago»**. Al editar un pedido, no uses el campo de abono.
> 2. **No cobres deudas antiguas sin revisarlas primero.** Algunos pedidos pueden aparecer con deuda aunque el cliente ya pagó, si ese pago se anotó al editar. Antes de cobrar, compara con tus comprobantes.
> 3. Si recuerdas pedidos que «abonaste» desde la edición, cuéntanos cuáles o desde cuándo lo haces así. Te vamos a entregar una lista de pedidos para revisar juntos.
