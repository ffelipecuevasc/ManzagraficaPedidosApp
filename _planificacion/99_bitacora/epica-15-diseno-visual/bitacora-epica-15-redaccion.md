# Bitácora · Épica 15 · Redacción (2026-12-15)

- **Fecha:** 2026-12-15 (hora de Chile)
- **Agente:** Claude (Opus 5.5), en el proyecto de claude.ai, sobre un clon de solo lectura de `main`. El código se leyó en `e20300c`; los documentos se editaron sobre `16c9592`, el último commit del día, que solo cambia documentos
- **Estado final:** épica definida, iteraciones 15-01 a 15-10 redactadas, `Pendientes`. Sin ejecutar.
- **Alcance:** solo documentos y referencias. Sin código de la aplicación, pruebas, migraciones, commit ni etiqueta. Nada en producción. No se abrió `backups/`.
- **Marcas de origen:** [dicho], [medido], [código] e [inferido].

## Pedido

El desarrollador pidió profesionalizar el diseño **manteniendo la estructura y la paleta**: íconos de Material Symbols, zona para los pedidos sin agenda, estadísticas de la base menos recargadas y un acceso dividido con imagen de marca. Preguntó si correspondía una épica nueva o ampliar la 08.

## Decisiones del desarrollador [dicho]

| Fecha | Decisión |
| :---- | :------- |
| 2026-12-07 | «Zona Por Agendar»: nombre, violeta y posición antes de la Crítica (TAB-03). Registrado el 2026-12-15 en `logica-de-negocio.md` |
| 2026-12-15 | Épica nueva, número 15, entre la 08 y la 09 (RDA-032) |
| 2026-12-15 | La zona «Por Agendar» pasa de la Épica 10 a la 15 |
| 2026-12-15 | Acceso: 60 % imagen y 40 % formulario |
| 2026-12-15 | Íconos: solo Material Symbols Rounded, salvo excepción que autorice él |
| 2026-12-15 | Dirección visual aprobada; «Pendiente» sigue en rojo; las vistas previas se guardan como referencia |

## Qué se midió

**Método.** Copia local de la aplicación (`4daabd0`) con datos inventados. Playwright con Chromium, 24 pantallas a 1440 × 900 en modo oscuro y claro (48 cargas), más 5 a 360 px. En cada una, un script recorre los textos visibles, calcula el contraste contra el primer fondo opaco de sus elementos padres y lo compara con 4,5:1 (3:1 para texto grande). No cubre los estados al pasar el puntero, los fondos con imagen ni el texto dentro de SVG.

**Pantallas:** acceso, panel, trabajo semanal, estadísticas de la base, respaldar, restaurar; listado, detalle, crear, editar y eliminar de pedidos; estadísticas de pedidos y de pagos; listado, detalle y formulario de pagos; listado y formulario de clientes y de productos; listado, detalle, formulario y conversión de cotizaciones.

| Medida, por modo | Oscuro | Claro |
| :--------------- | -----: | ----: |
| Textos visibles | 1.388 | 1.388 |
| Bajo el contraste mínimo | 179 | 234 |
| De menos de 12 px | 147 | 147 |
| Controles de solo ícono sin nombre propio | 169 | 169 |
| Controles de menos de 24 px | 64 | 64 |

A 360 px, las 5 pantallas revisadas (panel, trabajo semanal, estadísticas de la base, listado y crear pedido) se desbordan: el menú ocupa 256 px.

**Las cifras dependen de los datos inventados** (cuántas filas hay). Para comparar al cierre (15-10) hay que medir antes y después con los mismos datos; el porcentaje se compara mejor que la cantidad.

**Referencias nuevas:** 18 vistas medidas con el mismo método: 0 textos bajo el mínimo [medido].

## Qué se escribió

- `10_epicas/epica-15-diseno-visual/`: definición, diez iteraciones, `propuesta-design.md`, `mapa-de-iconos.md` y `referencias/`.
- RDA-032, Auditoría 06, anexo 5.4 del plan y notas en `producto.md`, `logica-de-negocio.md` (v1.2), `registro-pendientes.md`, `docs/operacion/pruebas.md` y las definiciones de las Épicas 08 a 12.
- `_planificacion/README.md` (protegido): se entrega editado para que **el desarrollador** lo reemplace. `DESIGN.md` no se toca: su texto va en `propuesta-design.md`.

## Ajuste posterior a la aprobación

Al calcular los contrastes para la propuesta, el **borde de los campos y botones secundarios** de las vistas aprobadas no llegaba a 3:1 (1,73:1 en oscuro y 2,56:1 en claro). Se oscureció en claro y se aclaró en oscuro (`#64748B` y `#737373`), y se regeneraron las referencias. Es el único cambio de color respecto de lo que vio el desarrollador.

## Por confirmar

1. **15-06, D1:** si los pedidos por agendar cuentan en el nivel de presión. Por defecto, sí, como hoy.
2. **15-07, D1:** los textos y casos del veredicto. Por defecto, la tabla de la iteración.
3. **Destinos de los hallazgos** (Auditoría 06 y AUD-05-001, 006, 007 y 008): propuestos aquí, sin confirmación expresa.
4. **Épica 14:** si una de sus iteraciones toca las mismas plantillas, se termina una antes de empezar la otra.

## No verificado

- El aspecto con datos reales, en producción o en un celular físico.
- Rutas y líneas después de las Épicas 07 y 08: cada iteración parte verificándolas.
- La suite de pruebas no se ejecutó. Las 49 pruebas de `test_pantalla_bd.py` se contaron leyendo el archivo [código].
