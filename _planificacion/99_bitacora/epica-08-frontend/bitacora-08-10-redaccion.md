# Bitácora 08-10 · Redacción

- **Fecha:** 2026-12-24
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Iteración:** [08-10 · Candado de precio y aviso de descuento](../../10_epicas/epica-08-frontend/iteracion-08-10-candado-de-precio-y-aviso-de-descuento.md)
- **Estado final:** iteración `Pendiente`; la Épica 08 sigue `En curso`. Orden: 08-10 → 08-09.
- **Tipo:** redacción, solo documentos. No se editó código, plantillas, estáticos, pruebas, configuración ni documentos protegidos; no se corrió la suite, no se compiló Tailwind, no se usó el navegador y no se miró producción.
- **Base:** `main`, commit `93d7a3e`, árbol limpio al empezar.

## Resumen

Se redactó la 08-10 con 11 decisiones abiertas, el borrador de la RDA-035 y la etiqueta propuesta `v8.10-candado-de-precio`. Lo que más pesa: el precio se edita en **dos lugares** (el campo de agregar y cada fila); ninguno de los dos se envía, porque el precio viaja en `items_json`; las cotizaciones comparten el script y hoy cargan el precio bruto; y el usuario de Playwright, común, no podría revisar la casilla. Se cerró A-12 en `logica-de-negocio.md` con una nota fechada.

## Qué se comprobó

| Qué | Método | Resultado |
| :-- | :----- | :-------- |
| Campos de precio y envío | Lectura de `index.js`, las dos plantillas, vistas y servicios | E1 a E3 de la iteración |
| Causa de AUD-05-005 | Lectura del código y bitácora de la 08-07 (reproducido ahí) | E4 |
| Peso de `index.css` sobre los campos numéricos | Lectura | E6; no probado en el navegador |
| Contrastes propuestos y límite del 15 % | Script en la carpeta temporal | Cifras de D4, D10 y D11 |

## No verificado

- Todo lo que depende del navegador: `readonly` en campos numéricos, la restauración de la casilla con «atrás», el aspecto del campo cerrado y el aviso a 360 px.
- Si el dueño acepta las opciones recomendadas: cinco preguntas quedan en la iteración.

## Incidentes menores

Un hook bloqueó dos búsquedas recursivas que habrían incluido `.env`, y la consola negó un comando que nombraba `DESIGN.md`; se usaron las herramientas de lectura y búsqueda.

## Archivos

| Archivo | Cambio |
| :------ | :----- |
| `_planificacion/10_epicas/epica-08-frontend/iteracion-08-10-candado-de-precio-y-aviso-de-descuento.md` | nuevo |
| `_planificacion/99_bitacora/epica-08-frontend/bitacora-08-10-redaccion.md` | nuevo (este) |
| `_planificacion/10_epicas/epica-08-frontend/definicion-epica-08.md` | alcance 11, tabla, orden, excepción y última revisión |
| `_planificacion/00_producto/logica-de-negocio.md` | A-12 cerrado; notas en ITM-03, COT-11, sección 12 y encabezado |
| `_planificacion/00_producto/registro-pendientes.md` | sección 0, Épica 08, secciones 2, 3 y 4 e historial |

## Migraciones

Ninguna.

## Pendiente

El desarrollador resuelve D1 a D11, acepta la RDA-035, aprueba el inicio y da la consulta previa, incluido el superusuario temporal en la base inventada.
