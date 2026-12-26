# Bitácora 15-04 · Panel de control

- **Fecha:** 2026-12-26
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** En revisión. Sin commit, etiqueta ni despliegue.

## Resumen

Panel nuevo: las dos zonas van primero, anchas y con su color, y enlazan a su sección de Trabajo Semanal; el respaldo dice «Hoy», «Ayer» o la fecha y avisa si es antiguo o no existe; gráficos SVG nuevos y vista de dos columnas para el celular. Sin cambios en los cálculos, la mantención diaria ni las consultas.

## Paso 0

- `main` limpio; commit base `312309b`.
- **Suite antes:** 1.393 pruebas, `OK` (2 omitidas), 1.036,3 s.
- **`tailwind.css` antes:** 93.160 B (15.016 B con gzip).
- **Consultas del panel:** 5 (las fija `test_a17_el_panel_mantiene_sus_consultas`).
- **Cifras antes** (base inventada, respaldo ficticio): Crítica 13; Urgente 20; mes 9 (3 pendientes, 2 en proceso, 4 terminados; 33, 22 y 44 %); Top 5 con 2, 1, 1, 1 y 1 pedidos.
- **Capturas antes** (no versionadas): 1280 y 360 px, claro y oscuro.

### Diferencias con «Qué hay hoy»

- La 08-08 ya había reemplazado el `conic-gradient` y los `style` por SVG: no quedaba ningún `style`.
- El encabezado ya usaba `{% encabezado_pagina %}` (15-02).
- La tarjeta de respaldo se titulaba «Seguridad MySQL BD», y «Todo al día» existía solo en Zona Crítica.
- En Trabajo Semanal, las zonas Crítica y Urgente se dibujan siempre, también vacías: las anclas van en su `<section>` y no hizo falta nada más.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `pedidos/views/panel.py` | Entrega `ultimo_respaldo_dias` y `respaldo_en_alerta` (con `DIAS_ALERTA_RESPALDO`) |
| `pedidos/templates/pedidos/panel/dashboard.html` | Encabezado, cuatro tarjetas, gráfico circular, Top 5 y vista para celular |
| `pedidos/templates/pedidos/trabajo_semanal/trabajo_semanal.html` | Solo `id="zona-critica"` e `id="zona-urgente"` |
| `pedidos/tests/test_panel_de_control.py` | Nuevo: 16 pruebas |
| `pedidos/tests/test_plantillas_y_estaticos.py` | `_boton.html` sale de la lista de parciales por usar |
| `static/css/tailwind.css` | Compilado por el desarrollador (huella `171908f58e78`) |
| `static/icons/pie-chart-outline.svg`, `static/icons/stars-outline.svg` | Borrados: quedaban sin uso (autorizado el 2026-12-26) |
| `_planificacion/` | Iteración 15-04, definición de la épica, registro y esta bitácora |

## Verificación

- **Pruebas primero:** las 16 nuevas antes de implementar: 21 fallos contando subpruebas. Ya pasaban las de caracterización (sin `style` ni `<style>`) y la de anillo sin cortes, que entonces no tenía nada que mirar.
- Pruebas: `python manage.py test pedidos` → 1.409 pruebas, `OK` (2 omitidas), 1.094,3 s
- Una prueba anterior cambió, en una lista y no en lo que comprueba: G7 exige sacar un parcial de `PARCIALES_PARA_DESPUES` cuando una pantalla lo usa, y el panel es la primera que incluye `_boton.html`. La primera corrida completa falló solo por eso (1 de 1.409).
- `test_a17`, `DashboardOraculoTests` y `ClasificacionTests` pasan sin cambios.
- `python manage.py check`: sin problemas. `makemigrations --check --dry-run`: sin cambios.

### Pantallas

El agente, con Playwright MCP contra el servidor de pruebas (`manzagrafica_e2e`), sin capturas versionadas. Para que el panel no leyera ni escribiera en `backups/`, el servidor usó un módulo de ajustes fuera del repositorio con `BASE_DIR` en una carpeta temporal (la variante de `pruebas.md`, 11.9).

| Tamaño | Resultado |
| :----- | :-------- |
| 1280 × 800, claro y oscuro | Cuatro tarjetas en una fila; gráfico y Top 5 en dos columnas |
| 768 × 1024, claro y oscuro | Tarjetas de dos en dos; bloques apilados; sin desplazamiento horizontal |
| 360 × 800, claro y oscuro | `scrollWidth` 360 = `clientWidth` 360; tarjetas de 158 px, de dos en dos; botones de 328 × 44 px; nada cortado ni encimado |

- **Cifras después:** iguales a las de antes. El respaldo se ve como «Hoy 10:12».
- **Contraste** (41 textos, 1280 px): ninguno bajo el mínimo; el menor es 6,21:1 en oscuro y 5,91:1 en claro. Borde de las barras: 6,85:1 en claro.
- **Teclado:** el contenido del panel tiene cuatro destinos, en este orden: Estadísticas, Trabajo Semanal, Crítica y Urgente. Con `Tab` se comprobó el contorno de 2 px en Zona Crítica, y con `Enter` se llegó a su zona. Zona Urgente usa las mismas clases y se probó con clic, no con teclado.
- **Anclas:** a 1280 y 360 px la zona queda arriba del contenido.
- **Respaldo en pantalla:** hoy, de hace 17 días y ausente (los dos últimos, a 360 px en oscuro).
- **Solo cubierto por pruebas:** conteos en 0, mes sin pedidos, respaldo de ayer y el límite de 16 días.
- **Consola:** sin mensajes (0 errores, 0 infracciones de la política de contenido).
- El servidor quedó apagado (`000`).

### Peso

| | Antes | Después |
| :- | ----: | ------: |
| `tailwind.css` | 93.160 B | 93.876 B |
| `tailwind.css` con gzip | 15.016 B | 15.246 B |

## Migraciones

- Ninguna.

## Criterios de aceptación

- [ ] Coincide con las tres referencias: **lo juzga el desarrollador**.
- [x] Mismo número de consultas: 5.
- [x] Sin `style`, `<style>` ni `animate-pulse` en la plantilla.
- [x] Ningún texto bajo el contraste mínimo en ambos modos.
- [ ] Las cifras coinciden con las de antes, **revisadas por el desarrollador en la réplica**. En la base inventada coinciden.
- [x] A 360 × 800, claro y oscuro (arriba).
- [x] La plantilla del panel no tiene ningún tono `amber`.

## Decisiones tomadas

- **Solo las dos zonas son enlaces.** El HTML de referencia pone `href="#"` en las cuatro tarjetas; la iteración pide dos.
- **Zona en 0:** neutra, con «Todo al día», y sigue siendo enlace.
- **Textos del respaldo en alerta** (la iteración no los fija): «Último respaldo hace N días», «Sin copias» y «No hay respaldos guardados», con `warning-outline`. Así no depende solo del color.
- **Cuatro columnas desde 1280 px;** más angosto, dos: a 1024 px la tarjeta del respaldo no cabe en una fila de cuatro.
- **Botones en el celular:** «Trabajo Semanal» arriba, como la referencia. El orden del teclado es el del escritorio (Estadísticas primero).
- **«1 pedido»** en singular en el Top 5 (antes, «1 pedidos»). Es el único texto corregido fuera de lo pedido.
- **Arcos del gráfico:** siguen con `0 100` en un mes sin pedidos, así la prueba anterior G47 comprueba lo mismo.
- **Medición sin guion propio:** el hook de secretos bloqueó el guion que definía las variables de entorno. No se buscó otra forma: las consultas se miden con `test_a17` y las cifras se leyeron en pantalla.

## Pendientes y riesgos

- **Del desarrollador: parecido con las referencias.** Abrir `referencias/capturas/panel-oscuro.webp`, `panel-claro.webp` y `panel-celular.webp` junto al panel a 1440 × 900 (claro y oscuro) y a 390 px de ancho (oscuro).
- **Del desarrollador: cifras en la réplica.** El mismo día, con el código de `v15.3-acceso` anotar las cuatro tarjetas, la leyenda del gráfico y el Top 5; volver a este código y comparar. Además, Crítica y Urgente deben igualar «Total Atrasados» y «Total Semanal» de Trabajo Semanal.
- A 360 px, «Pedidos al Mes» ocupa dos líneas.
- En claro, los arcos amarillo y verde no llegan a 3:1 contra la tarjeta; las cifras están en la leyenda y en el texto alternativo. Son los colores de estado de `DESIGN.md`.
- **Sin verificar:** Safari, Firefox, un teléfono real y un lector de pantalla (15-10).
- **Despliegue (`v15.4-panel`):** respaldo de rutina, `collectstatic`, un Reload y `Ctrl+F5`. Sin `migrate` ni `pip`. Retroceso: `v15.3-acceso`, también con `collectstatic`.

### Propuesta para `DESIGN.md` (la decide y la edita el desarrollador)

- **Dónde:** sección 2.2, fila «Advertencia».
- **Dice:** «El aviso de descuento cambia en la 15-01; el panel (15-04), el detalle de pago (15-08) y la confirmación de eliminar pedido (15-09) siguen en `amber` hasta su iteración».
- **Propuesta:** «El aviso de descuento cambió en la 15-01 y el panel en la 15-04; el detalle de pago (15-08) y la confirmación de eliminar pedido (15-09) siguen en `amber` hasta su iteración».
- **Por qué:** sin el cambio, el documento dice que el panel sigue en `amber`.

## Commit sugerido

`Épica 15 - Iteración 15-04: panel de control con prioridad a las zonas, gráficos nuevos y vista para celular.`

## Anotación del 2026-12-26 · Revisión del desarrollador y preparación del despliegue

- La iteración quedó en `47c61a2`. Preparado sobre `93fffbb` (solo `DESIGN.md`), con `main` igual a `origin/main` [consola].
- **Parecido con las referencias:** el panel se parece a las tres [dicho]. Criterio cumplido.
- **Cifras en la réplica:** las de las tarjetas, la leyenda y el Top 5 no cambiaron [dicho]. Criterio cumplido.
- **`DESIGN.md`, 2.2, fila «Advertencia»:** la actualizó el desarrollador, con la propuesta de arriba (`93fffbb`).
- **Requisitos del despliegue:** entre `v15.3-acceso` y `93fffbb` no cambian `requirements.txt` ni `pedidos/migrations/` (`git diff` vacío). En `static/` cambia `tailwind.css` y se borran dos íconos.
- **Preparado, sin desplegar:** `v15.4-panel` en [`despliegue.md`, 3.38](../../../docs/operacion/despliegue.md), con la fila pendiente en su sección 5. No se cambió código y no se volvió a correr la suite; la iteración sigue `En revisión`.

### Commit sugerido de la preparación

`Épica 15 - Iteración 15-04: prepara el despliegue de v15.4-panel; solo documentos.`
