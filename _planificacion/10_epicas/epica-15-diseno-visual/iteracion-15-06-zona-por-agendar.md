# Iteración 15-06 · Trabajo Semanal: zona «Por Agendar»

- **Épica:** 15 · Diseño visual
- **Estado:** Terminada, con salvedades (2026-12-28). En producción como `v15.6-por-agendar` (commit `5966bd3`); retroceso `v15.5-trabajo-semanal`, no usado ([producción](../../99_bitacora/epica-15-diseno-visual/bitacora-15-06-produccion.md)). Texto anterior: En revisión (2026-12-28): implementada en local; sin commit ni despliegue ([bitácora](../../99_bitacora/epica-15-diseno-visual/bitacora-15-06.md)). Texto anterior: Pendiente.
- **Subfase del plan:** ninguna (anexo 5.4 del plan; RDA-032)
- **Depende de:** 15-05
- **RDA relacionadas:** RDA-032 (la trae desde la Épica 10), RDA-023
- **Hallazgos que cierra:** La parte de los pedidos sin fecha de AUD-02-013
- **Cambio de esquema:** Ninguno
- **Respaldo previo al despliegue:** Sí, el de rutina
- **Etiqueta propuesta:** `v15.6-por-agendar`
- **Referencia visual:** [oscuro](referencias/capturas/trabajo-semanal-oscuro.webp) · [claro](referencias/capturas/trabajo-semanal-claro.webp) · [celular](referencias/capturas/trabajo-semanal-celular.webp) · HTML en `referencias/html/trabajo-semanal-*.html`
- **Reglas comunes:** [definición de la épica](definicion-epica-15.md#reglas-comunes-a-todas-las-iteraciones)

## Objetivo

Que ningún pedido activo quede invisible: los que no tienen fecha de entrega aparecen primero en el tablero, con un botón para asignarla.

## Qué hay hoy

Leído en `main` = `e20300c` (2026-12-15). Verificar de nuevo en el paso 0.

- Un pedido activo sin `fecha_entrega` cuenta en el total de activos y no aparece en ninguna zona. El 2026-11-28 había 4 en producción [consola].
- Regla **TAB-03** (`logica-de-negocio.md`): zona propia, antes de la crítica, violeta, llamada «Zona Por Agendar». Aprobada por el cliente (2026-11-18) y el desarrollador (2026-12-07).
- `ClasificacionTests` **afirma que los pedidos sin fecha no están en ninguna categoría**: esa parte cambia aquí, porque la regla cambió.

## Decisión con valor por defecto

**D1 · ¿Los pedidos por agendar cuentan en el nivel de presión?** Si no se decide otra cosa antes de ejecutar, rige la A.

| Opción | Qué pasa | Para quién conviene |
| :----- | :------- | :------------------ |
| **A (recomendada)** | Siguen contando en el total, como hoy (TAB-01). La barra los muestra, así que el porcentaje se entiende. No cambia ninguna cifra | No cambiar una regla de negocio dentro de una iteración de diseño |
| B | Salen del total: la presión se calcula solo sobre pedidos con fecha y **sube** (en la referencia, de 56 % a 68 %) | Si el dueño quiere medir solo lo planificado. Cambia TAB-01 y sus pruebas |

**Decidida: A** (desarrollador, 2026-12-28, dicho).

## Tareas

1. **Lista `por_agendar`:** pedidos que no están `TERMINADO` y no tienen fecha de entrega, del más antiguo al más reciente según `fecha_solicitud`. Sale de los activos ya cargados: **sin consultas nuevas**.
2. **Zona**, primera de las cuatro, con identificador `zona-por-agendar`, colores `agendar`, ícono `event-busy-outline`, título «Zona Por Agendar» y el texto «Pedidos activos sin fecha de entrega. Asígnales una para que entren a la planificación.».
3. **Columnas:** Pedido, Cliente, Resumen, Solicitado (fecha y «hace 47 días»), Estado y Acción.
4. **Acción «Asignar fecha»:** enlace a `editar_pedido`, con `aria-label="Asignar fecha al pedido N"`. No se crea un formulario nuevo ni se guarda nada desde el tablero.
5. **Sin pedidos por agendar, la zona no se muestra.** Con la fecha obligatoria (PED-02, Épica 14) lo normal será que esté vacía, y una zona vacía al comienzo estorba.
6. En la barra de presión, el tramo «Sin fecha» de la 15-05 pasa a «Por agendar», en violeta.
7. Actualizar `logica-de-negocio.md` (TAB-03 a Implementada, con archivo y línea, y la sección 12), `docs/operacion/pruebas.md` (fila «Clasificación») y la nota de AUD-02-013 en `auditoria-tecnica.md`.

## Qué no cambia

- Las otras tres zonas y sus reglas.
- El panel de control: los pedidos sin fecha no entran en sus conteos.

## Pruebas

- Un pedido activo sin fecha aparece en `por_agendar` y en ninguna otra zona; uno `TERMINADO` sin fecha, en ninguna.
- El orden: el más antiguo primero.
- Sin pedidos sin fecha, el identificador `zona-por-agendar` no está en la página.
- El botón lleva a la edición del pedido correcto.
- `ClasificacionTests`: se actualiza **solo** la afirmación sobre los pedidos sin fecha. La presión de 50 % no cambia (D1).
- Mismo número de consultas que al terminar la 15-05.

## Criterios de aceptación

- [x] En el servidor de pruebas, un pedido sin fecha aparece en la zona, se le asigna fecha con el botón y pasa a la zona que corresponde. *(Evidencia: Playwright contra la base inventada, cuatro fechas asignadas ([ejecución](../../99_bitacora/epica-15-diseno-visual/bitacora-15-06.md)). En producción no se guardó ninguna fecha.)*
- [x] La zona va antes de la Zona Crítica y coincide con las tres referencias. *(Va antes; coincide: [dicho] del desarrollador, 2026-12-28.)* *(Producción: va antes de la Crítica [captura]. El parecido se aprobó antes de que el tramo de la barra pasara al color `agendar`.)*
- [x] Sin consultas nuevas (medido). *(Evidencia: 3 consultas antes y después, `ConsultasTests`, en la suite de 1.453 `OK` sobre `5966bd3`.)*
- [x] El desarrollador comprobó en la réplica que la cantidad coincide con el conteo de pedidos activos sin fecha. *([dicho] del desarrollador, 2026-12-28.)* *(Producción: la zona muestra 3 [captura] y hay 3 activos sin fecha [consola].)*
- [x] TAB-03 figura como Implementada. *(Evidencia: `logica-de-negocio.md`, TAB-03.)*

## Cierre (2026-12-28)

Desplegada como `v15.6-por-agendar` y verificada en producción, sin retroceso: las cifras son iguales antes y después, y las comprobaciones P4 a P15 de [`despliegue.md`, 3.40](../../../docs/operacion/despliegue.md), conformes [dicho].

**Salvedades:**

- No se provocaron en producción: la zona ausente, «hoy», «hace 1 día», otras zonas vacías, «Sin carga» ni el día sin pedidos activos. Los cubren las pruebas.
- No se guardó ninguna fecha desde la zona: «Asignar fecha» se abrió en dos filas sin guardar.
- Sin evidencia en Safari, Firefox ni lector de pantalla (15-10).

## Fuera de alcance

- Volver obligatoria la fecha (PED-02): Épica 14.
- Asignar la fecha sin salir del tablero: idea para la Épica 10.

## Datos requeridos del cliente

- Ninguno.
