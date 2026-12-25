# Bitácora 15-01 · Sistema de diseño y tokens · Producción y cierre

- **Fecha:** 2026-12-25
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** Terminada, con salvedades (aprobado por el desarrollador el 2026-12-25 [dicho])
- **Commit base:** `2e21099`, con `main` limpio.

## Resumen

La 15-01 se desplegó el 2026-12-25 como `v15.1-sistema-visual` (commit `2e21099`) y se verificó en producción, sin retroceso. La iteración se cierra como `Terminada` con dos salvedades: el azul del navegador en el campo de fecha y la página 500 sin revisar. Sigue la 15-02, sin iniciar. Solo documentos.

Marcas: [consola] es una salida que pegó el desarrollador; [dicho] es lo que informó; el agente no accedió a producción.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| Este archivo | Nuevo |
| `iteracion-15-01-sistema-de-diseno.md` | Estado `Terminada` y criterio de las 24 pantallas |
| `definicion-epica-15.md` | Estado de la épica y versión en producción |
| `docs/operacion/despliegue.md` | 3.35 (estado y resultado) y fila de la sección 5 |
| `registro-pendientes.md` | Cierre de la 15-01 |

## Verificación

### Producción (2026-12-25, hora de Chile)

| # | Comprobación | Resultado |
| :- | :----------- | :-------- |
| P1 | Línea base, 10:02:07 | Sin cambios locales, `v8.10-candado-de-precio`, `nivel=ERROR` 1 [consola] |
| P2 | Respaldo previo | `respaldo_25-12-2026_10-02-23.sql`, 1.714.850 bytes, 20 de 20 tablas, `VÁLIDO`, código 0, SHA-256 `93d9d28b32f30802f428269cb80596472a78ee0704c8917bf9abcba94683cc36` [consola] |
| P3 | Checkout, `collectstatic` y `check`, 10:04:40 | `v15.1-sistema-visual` (`2e21099`); 3 copiados, 265 sin cambios, 112 post-procesados; `check` sin problemas [consola] |
| Reload | Un arranque nuevo | `Starting uWSGI` 10:04:56 [consola]; el desarrollador anotó 10:05 [dicho] |
| P4 | Acceso | Bien [dicho] |
| P5 | Foco con teclado, claro y oscuro | Bien, sin azul [dicho] |
| P6 | Borde de los campos | Bien [dicho] |
| P7 | Aviso de descuento, sin guardar | Bien [dicho] |
| P8 | Panel y pantallas de la base | Bien [dicho] |
| P9 | Consola del navegador | Sin errores ni bloqueos; la advertencia del acordeón ya existía [dicho] |
| P10 | `server.log` | `aplicacion_lista` 0,31 s; `nivel=ERROR` 1, igual que en P1; `Missing staticfiles` 0 [consola] |
| 404 | Página de error | Revisada en producción [dicho] |

La línea `nivel=ERROR` es anterior al despliegue y no se investigó. No hubo retroceso.

### En el PC del agente

- `git rev-parse`: `v15.1-sistema-visual` es una etiqueta anotada (objeto `2970337`) sobre `2e21099`.
- `git diff --stat v8.10-candado-de-precio v15.1-sistema-visual -- requirements.txt pedidos/migrations`: vacío.
- Sin pruebas, servidor ni Playwright en este tramo: solo documentos. La verificación local está en la [bitácora 15-01](bitacora-15-01.md).

## Migraciones

- Ninguna.

## Criterios de aceptación

- [x] El desarrollador aplicó la propuesta en `DESIGN.md` (`4598ac9`).
- [x] Los tokens existen en claro y en oscuro (prueba en verde, bitácora 15-01).
- [x] El foco se ve con el teclado y llega a 3:1: medido en local (bitácora 15-01) y visto en producción (P5).
- [x] El borde de los campos llega a 3:1: medido en local y visto en producción (P6).
- [x] Las 24 pantallas se ven igual salvo foco, borde y aviso. **Cumplido con salvedad: la página 500 no se revisó.** Respaldo: comparación local del agente por estilos calculados (bitácora 15-01), revisión local del desarrollador sin detalle por pantalla [dicho], y en producción el panel, las pantallas de la base (P8) y la 404 [dicho].
- [x] El aviso de descuento usa `urgente`: medido en local y visto en producción (P7).
- [x] Ningún campo en modo oscuro muestra azul. **Cumplido con salvedad:** el día, mes o año elegido en el campo de fecha sigue con el azul del navegador (aceptado [dicho]).
- [x] El peso del CSS compilado quedó en la bitácora 15-01.

## Decisiones tomadas

- Cierre como `Terminada` con las dos salvedades (desarrollador, 2026-12-25 [dicho]).

## Pendientes y riesgos

- **La página 500 no se revisó** con los estilos nuevos, ni en local ni en producción. Sin destino decidido; la 15-09 toca las páginas de error.
- **No se informó:** `check --deploy` antes de etiquetar (3.35, A), `Ctrl+F5` en cada equipo y el aviso a quien usa el sistema.
- **Sin verificar:** Safari, Firefox, un teléfono y un lector de pantalla reales (15-10), y el uso real del negocio con esta versión.
- La línea `nivel=ERROR` anterior al despliegue sigue sin investigar.

## Commit sugerido

`Épica 15 - Iteración 15-01: cierra la iteración con la evidencia de producción de v15.1-sistema-visual y sus salvedades; solo documentos.`
