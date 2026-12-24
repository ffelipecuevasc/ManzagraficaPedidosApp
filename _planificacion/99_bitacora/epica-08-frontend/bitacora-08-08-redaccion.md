# Bitácora 08-08 · Redacción

- **Fecha:** 2026-12-24
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Iteración:** [08-08 · Política de seguridad de contenido estricta](../../10_epicas/epica-08-frontend/iteracion-08-08-politica-de-contenido-estricta.md)
- **Estado final:** iteración `Pendiente`; la Épica 08 sigue `En curso`.
- **Tipo:** redacción, solo documentos. No se editó código, plantillas, estáticos, pruebas, configuración ni documentos protegidos; no se corrió la suite, no se compiló Tailwind y no se miró producción.
- **Base:** `main`, commit `7719759`, árbol limpio al empezar.

## Resumen

Se redactó la 08-08 en una entrega de dos bloques, con 12 decisiones abiertas y etiqueta propuesta `v8.9-politica-estricta`. Lo que más pesa: el HTML guardado **se ejecuta** en los formularios de edición (la limpieza de la 04-07 no cubre ese camino); una barra con el estilo bloqueado se vería al 100 %, un dato falso sin error; el cuadro de ayuda de Summernote crea 28 estilos por editor; y `data:` no se puede quitar de `img-src`, al contrario de lo que anotó la 04-09.

## Qué se comprobó

| Qué | Método | Resultado |
| :-- | :----- | :-------- |
| Inventario en plantillas | Búsqueda y lectura | 3 scripts, 3 manejadores, 5 `style=` de pantallas (10 más en el PDF) y 1 `<style>` |
| Librerías y scripts propios | Script de conteo en la carpeta temporal | Sin `eval`; `url(data:)` en dos hojas |
| Infracciones | Playwright en el 8001, 1280 × 800, política en observación | Tabla E4 de la iteración |
| Origen de las 28 infracciones | Atributos de la página y lectura de `createShortcutList` | Cuadro de ayuda de Summernote |
| HTML guardado en el editor | Marca inofensiva en un pedido de `manzagrafica_e2e`, puesta con un script y retirada después | La marca se ejecutó al abrir «Editar pedido» |
| Páginas de Django | Lectura de `views/debug.py`, `csrf_403.html` y plantillas del administrador | Sección E6 |

El servidor del 8001 se levantó dos veces con el comando de `AGENTS.md` y quedó apagado (`curl` respondió `000`). No se abrieron el panel ni «Base de Datos», no se usó un superusuario y no se guardó ningún formulario. Las consolas quedaron en `.playwright-mcp/`, fuera de Git.

## No verificado

- El conteo de E5 en la réplica y en producción; el comando que se entrega **no se probó**.
- Qué se rompe **bloqueando**: solo se midió en observación.
- La opción para desactivar `helpDialog`, el PDF, el interior del administrador, las pantallas de superusuario, la 404 y la 500, 360 px, Safari y Firefox.

## Incidentes menores

- La consola negó un comando que nombraba la carpeta de Playwright y otro que listaba etiquetas; las consolas se contaron con la herramienta de búsqueda y la lista de etiquetas no se consultó.
- Los hooks bloquearon dos búsquedas cuyo filtro habría abierto `.env`, dos mediciones en la página (se corrigió el código) y el comando en línea del conteo de E5 (no se reintentó).

## Archivos

| Archivo | Cambio |
| :------ | :----- |
| `_planificacion/10_epicas/epica-08-frontend/iteracion-08-08-politica-de-contenido-estricta.md` | nuevo |
| `_planificacion/99_bitacora/epica-08-frontend/bitacora-08-08-redaccion.md` | nuevo (este) |
| `_planificacion/10_epicas/epica-08-frontend/definicion-epica-08.md` | enlace en la tabla y última revisión |
| `_planificacion/00_producto/registro-pendientes.md` | sección 0, Épica 08, sección 4 e historial |

## Migraciones

Ninguna.

## Pendiente

El desarrollador aprueba el inicio, resuelve D1 a D12, da la consulta previa y decide dónde van AUD-05-005, el candado de precio, AUD-05-004 y el resto de AUD-05-008.
