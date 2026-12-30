# Épica 10 · Mejoras para el negocio: Trabajo Semanal

- **Estado:** Pendiente
- **Fase del plan:** no existe en el plan original; anexo del plan del 2026-10-27 (RDA-014)
- **Objetivo:** enriquecer el tablero «Trabajo Semanal», la pantalla que el cliente revisa varias veces al día, con funciones que le ahorren pasos y le anticipen problemas.
- **Precondición:** Épicas 07 y 08 completas (selectores reutilizables y parciales), **Épica 15 completa (2026-12-15, RDA-032: el tablero ya rediseñado)**, 05-02 terminada (saldos por anotación, sin consultas por fila) y 04-01 desplegada (los cambios de estado son POST).
- **Última revisión:** 2026-12-15 (precondición: Épica 15, RDA-032). Antes, 2026-10-27 (creada a pedido del desarrollador).

## Cómo se define el alcance

Las mejoras las idea y elige **el desarrollador**, sin una entrevista previa con el cliente (decisión del 2026-10-27). El antecedente lo justifica: el cliente no sabía que necesitaba el tablero hasta que el desarrollador lo implementó y se lo explicó, y hoy es la pantalla que más usa. La primera iteración deja por escrito qué mejoras se construyen, con su comportamiento esperado; cada mejora elegida es después una iteración propia.

## Qué hace hoy el tablero (medido en el código, `trabajo_semanal` en `pedidos/views.py`, commit `ac70401`)

- Toma los pedidos que no están `TERMINADO` y los separa en **críticos** (entrega vencida), **urgentes** (entrega en los próximos 7 días) y **normales** (después).
- Calcula un **nivel de presión** (críticos más urgentes sobre el total de activos) y el **día peak** de entregas de la semana.
- Observaciones para la definición:
  - Un pedido activo **sin fecha de entrega** no cae en ninguna de las tres listas, pero sí cuenta en el total de activos.
  - Un pedido `ENTREGADO` con fecha vencida aparece como crítico.

  Ambas son las reglas sin confirmar de AUD-02-013, que la 07-04 resuelve antes de esta épica.
- «Hoy» se calcula con `timezone.now().date()`, que es la fecha en UTC (AUD-02-003, se corrige en 06-01).

## Ideas propuestas para que el desarrollador elija (no son compromisos)

| # | Idea | Qué le resuelve al cliente |
| :- | :--- | :------------------------ |
| A | **Vista por días:** columnas de lunes a sábado con los pedidos de cada día y su carga | Ver de un vistazo cómo se reparte la semana, no solo el día peak |
| B | **Cambio de estado desde el tablero** con un formulario POST en cada tarjeta | Marcar avances sin abrir el detalle de cada pedido |
| C | **Saldo por cobrar** en cada tarjeta y total por cobrar de lo que se entrega en la semana | Llegar a la entrega sabiendo cuánto cobrar |
| ~~D~~ | ~~**Días de atraso** visibles en los críticos, ordenados del más atrasado al menos~~ **Pasa a la 15-05 (2026-12-15, RDA-032)** | Priorizar lo que más urge |
| E | **Navegación entre semanas** (anterior y siguiente) y vista «mañana» | Planificar más allá de los próximos 7 días |
| F | **Filtros rápidos:** por estado, solo con saldo pendiente, solo de hoy | Encontrar rápido lo que busca |
| G | **Lista imprimible del día** para el taller | Llevar el trabajo del día al taller sin pantalla |
| H | **Actualización automática** cada cierto tiempo (por ejemplo con HTMX, si la 08-07 lo adopta) | La pantalla siempre al día, sin recargar a mano |
| ~~I~~ | ~~**Sección de pedidos sin fecha de entrega**~~ **Pasa a la 15-06, «Zona Por Agendar» (2026-12-15, RDA-032)** | Que ningún pedido activo quede invisible |

## Iteraciones

| Iteración | Nombre |
| :-------- | :----- |
| 10-01 | Definición funcional de las mejoras del tablero |
| 10-02 | Alerta al iniciar un pedido sin pago (redactada el 2026-12-03, decisión del desarrollador; [iteracion-10-02](iteracion-10-02-alerta-al-iniciar-sin-pago.md)). Pantalla: detalle del pedido, no el tablero. Encaje en la épica: `PENDIENTE_DESARROLLADOR` |
| 10-03 | **Tema Cotizaciones: cotizador por medidas** (RDA-031; redactada el 2026-12-13, decisiones D1 a D7 resueltas; [iteracion-10-03](iteracion-10-03-cotizador-por-medidas.md)): cálculo sin cliente, medidas en cm que pasan al pedido, descuento global de 5 a 20 % |
| ~~10-02 en adelante~~ ~~10-03 en adelante (2026-12-03)~~ 10-04 en adelante (2026-12-13) | Una iteración por mejora elegida en 10-01, en el orden que fije el desarrollador |

## Decisiones de la épica

- Qué ideas se construyen y en qué orden: `PENDIENTE_DESARROLLADOR`, se decide en 10-01.
- Ninguna mejora agrega escrituras en peticiones de lectura ni consultas por fila: cada una se mide con la herramienta de diagnóstico de consultas de la 05-02.
- Las mejoras que dependan de una librería nueva (por ejemplo, la actualización automática) esperan la decisión de la 08-07.

## Fuera de alcance

- Mejoras de otras pantallas: si aparecen ideas, se anotan en la sección 4 del registro y se evalúan como épica o iteración aparte.
- Avisos por correo de lo que muestra el tablero: Épica 11.

## Criterio de término

- Cada mejora elegida en 10-01 está desplegada y cumple el comportamiento escrito en 10-01.
- El tablero no hace más consultas por carga que antes de la épica, salvo las justificadas en la bitácora (medido con la herramienta de diagnóstico de consultas).

## Notas

- **2026-10-27:** creada a pedido del desarrollador. Las ideas A a I son propuestas del asistente; el desarrollador puede descartarlas o agregar otras en 10-01.
- **2026-11-20 (decisión del desarrollador, RDA-023):** la épica se amplía con el **tema Clientes**, después de la 06-06 y de las Épicas 07 y 08: búsqueda en vivo; filtros con o sin historial y con saldo pendiente; orden por nombre o por más pedidos; exportar (AUD-05-021, AUD-05-022). Y una **iteración propia de teléfonos** (selector de país y número; una columna en formato internacional `+56912345678`; migración de ~824 teléfonos, los no interpretables a revisión manual), antes de «mejor coincidencia»: nombre provisional del tercer nivel de la búsqueda (después de «mínima» y «en vivo»), que depende de normalizar antes los teléfonos; su alcance se define al redactar esa iteración. Sin redactar.
- **2026-12-13 (decisión del desarrollador, RDA-031):** la épica se amplía con el **tema Cotizaciones**: una iteración propia para que el módulo de cotizaciones asuma el cotizador por medidas del dueño (cálculo sin cliente; ancho y alto en cm que pasan al pedido; descuento global de 5 a 20 %, solo superusuario, en vez de la escala de precios por volumen del HTML; dato «% bajo el precio base»). Columnas nulas (Clase 2), sin tabla nueva. Sigue la precondición de la épica y espera las iteraciones «Cotizaciones y conversión» y «Productos» de la Épica 14. Reglas: `logica-de-negocio.md`, COT-08 a COT-12. Como la ampliación de la RDA-023, deja sin efecto para este tema la línea «Mejoras de otras pantallas» de «Fuera de alcance». **Redactada el mismo día como la 10-03**; las mejoras del tablero elegidas en la 10-01 pasan a numerarse desde la 10-04.
- **2026-12-15 (decisión del desarrollador, RDA-032):** la **Épica 15 «Diseño visual»** se ejecuta antes que esta. Se lleva la idea I (zona «Por Agendar», 15-06) y la idea D (días de atraso, 15-05). De la idea A, la 15-05 deja un gráfico con las entregas de los próximos 8 días; la vista por columnas sigue aquí como idea. **Se quedan en esta épica** la prioridad de los pedidos, las dos tablas por zona y la tarjeta «Prioritarios atrasados» (PED-08, TAB-06). La 15-05 deja el cuerpo de cada zona en un parcial para poder mostrarlo dos veces.
- **2026-12-30 (cierre de la Épica 15, 15-10): lo que la épica encuentra hecho en el tablero.** La sección «Qué hace hoy el tablero» describe el código del 2026-10-27; revisarla en la 10-01 contra esto:
  - El tablero se arma en `pedidos/selectors/trabajo_semanal.py::tablero_semanal`, con una consulta, y «hoy» es el día de Chile.
  - **Zonas:** Por Agendar (pedidos sin fecha, con su antigüedad y el enlace para asignarla; idea I, 15-06), Crítica, Urgente y Normal. Un pedido sin fecha ya no queda fuera de las listas.
  - **Cada pedido** dice cuánto falta o cuánto va de atraso («3 días de atraso», «Hoy», «Mañana», «En 3 días»; idea D, 15-05) y su estado con `partials/_estado.html`, igual en todas las zonas.
  - **Resumen:** barra de presión con los cuatro tramos y gráfico de entregas de los próximos 8 días (parte de la idea A; la vista por columnas sigue pendiente).
  - **Para la prioridad (TAB-06):** el cuerpo de cada zona es `partials/_zona_pedidos.html` y se puede incluir dos veces. No hay nada de prioridad en pantalla.
  - **Sin hacer:** ideas B (cambio de estado desde el tablero), C (saldo por cobrar), E, F, G y H.
  - **Diseño:** el tablero usa los tokens de `DESIGN.md`; una mejora nueva los usa también.
  - El **RUT repetido** (CLI-01) sigue pendiente en el tema Clientes (RDA-023); la 15-10 no lo tocó.
