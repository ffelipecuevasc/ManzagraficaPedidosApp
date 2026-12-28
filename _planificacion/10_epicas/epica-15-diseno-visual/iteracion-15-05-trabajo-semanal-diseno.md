# Iteración 15-05 · Trabajo Semanal: diseño

- **Épica:** 15 · Diseño visual
- **Estado:** Terminada, con salvedades (2026-12-28). En producción como `v15.5-trabajo-semanal` (commit `8f8f047`); retroceso `v15.4-panel`, no usado ([producción](../../99_bitacora/epica-15-diseno-visual/bitacora-15-05-produccion.md)). Texto anterior: En revisión (2026-12-27). Dos etapas y un solo despliegue (`v15.5-trabajo-semanal`): **A**, lógica y pruebas, en `4381448` ([bitácora](../../99_bitacora/epica-15-diseno-visual/bitacora-15-05-a.md)); **B**, diseño, en `6fac636` ([bitácora](../../99_bitacora/epica-15-diseno-visual/bitacora-15-05-b.md)). Criterios aprobados [dicho]; despliegue preparado ([`despliegue.md`, 3.39](../../../docs/operacion/despliegue.md)), sin desplegar. Texto anterior: En revisión (2026-12-27): etapa B en local y sin commit. Texto anterior: En curso (etapa A de dos) (2026-12-27). Texto anterior: Pendiente
- **Subfase del plan:** ninguna (anexo 5.4 del plan; RDA-032)
- **Depende de:** 15-02
- **RDA relacionadas:** RDA-015 (selectores), RDA-032
- **Hallazgos que cierra:** Parte visual de AUD-05-008 en esta pantalla; aporta a AUD-06-002 y AUD-06-003
- **Cambio de esquema:** Ninguno
- **Respaldo previo al despliegue:** Sí, el de rutina
- **Etiqueta propuesta:** `v15.5-trabajo-semanal`
- **Referencia visual:** [oscuro](referencias/capturas/trabajo-semanal-oscuro.webp) · [claro](referencias/capturas/trabajo-semanal-claro.webp) · [celular](referencias/capturas/trabajo-semanal-celular.webp) · HTML en `referencias/html/trabajo-semanal-*.html`
- **Reglas comunes:** [definición de la épica](definicion-epica-15.md#reglas-comunes-a-todas-las-iteraciones)

## Objetivo

Que el tablero que el cliente revisa varias veces al día se lea de arriba abajo sin esfuerzo: cuánta presión hay, qué día pesa más y qué pedido va primero.

## Qué hay hoy

Leído en `main` = `e20300c` (2026-12-15). Verificar de nuevo en el paso 0.

- Vista `trabajo_semanal` (`pedidos/views/trabajo_semanal.py`). Contexto: `criticos`, `urgentes`, `normales`, `nivel_presion`, `dia_peak_date`, `dia_peak_cantidad` y `hoy`.
- `activos` ya se carga completo en memoria (`len(activos)`), y además se hacen consultas aparte para cada zona, para el día más exigente y un `COUNT` de `normales` que dispara la plantilla.
- El título dice «Prioridad de Pedidos» y el menú «Trabajo Semanal».
- El estado toma el **color de la zona**: «Pendiente» sale rojo, amarillo o verde según dónde esté.
- Tres totales y la palabra «HOY» parpadean. El gráfico circular usa una etiqueta `<style>`.

## Tareas

1. **Título** «Trabajo Semanal» y bajada «Pedidos activos ordenados por su fecha de entrega.».
2. **Nivel de Presión:** cifra de 64 px, el texto actual según el umbral y una barra SVG dividida en atrasados, esta semana y futuros, con su leyenda. Reemplaza al gráfico circular y explica de dónde sale el porcentaje.
   - Los pedidos **sin fecha** también cuentan en el total. Hasta la 15-06 se muestran como un tramo neutro «Sin fecha».
3. **Día Más Exigente:** el día en amarillo, la cantidad y **ocho columnas**, de hoy a siete días más, con la cantidad de cada uno y el día más exigente destacado. La consulta agrupada que hoy toma solo el primero entrega todos los días; se completan con 0 los que falten. En un empate gana la fecha más próxima, como hoy. Sin entregas: «Sin carga».
4. **Zonas Crítica, Urgente y Normal**, con los identificadores `zona-critica`, `zona-urgente` y `zona-normal`: un solo recuadro con encabezado de color (ícono, nombre, explicación y total) y la tabla debajo.
5. **Columnas:** Pedido, Cliente, Resumen, Entrega, Estado y Acción. En Entrega va primero el plazo y debajo la fecha: «9 días de atraso», «1 día de atraso», «Hoy» en rojo, «Mañana», «En 3 días». El plazo se calcula en Python con `timezone.localdate()`, no en la plantilla.
6. **Estado** con `_estado.html` (15-02). **Acción** con `_boton_icono.html` y `aria-label="Ver el pedido N"`.
7. **Bajo 768 px** cada zona se muestra como lista, no como tabla: cliente, número y resumen, plazo y estado, y toda la fila es un enlace. Una sola estructura de HTML por pedido: no se duplica el contenido para escritorio y celular.
8. **Textos vacíos** con `_estado_vacio.html`, conservando los mensajes actuales.
9. **Consultas:** clasificar en Python desde `activos`, o en el selector si la 07-02 ya lo creó. La pantalla debe quedar con **las mismas consultas o menos**.
10. Dejar el cuerpo de cada zona en un parcial que reciba la lista de pedidos: la Épica 10 lo usará dos veces por zona (prioritarios y normales, TAB-06).

## Qué no cambia

- Las reglas de clasificación y la fórmula de presión (TAB-01): críticos más urgentes sobre activos.
- Los nombres del contexto que usan las pruebas: `criticos`, `urgentes`, `normales` y `nivel_presion`.

## Pruebas

- Plazo en palabras: vencido por 1 y por varios días, hoy, mañana y en varios días; y a las 22:00 de Chile, donde la fecha UTC ya es la del día siguiente.
- Los ocho días suman el total de urgentes; un empate lo gana la fecha más próxima; sin entregas no falla.
- «Pendiente» se ve igual en las tres zonas.
- `ClasificacionTests` en verde, con la presión de 50 % sin cambios.
- Número de consultas fijado en una prueba.

## Criterios de aceptación

- [x] Coincide con las referencias, sin contar la zona violeta, a juicio del desarrollador.
- [x] Mismas consultas o menos que antes (medido y en la bitácora).
- [x] Sin `style`, `<style>` ni `animate-pulse`.
- [x] A 360 px se lee cada pedido completo, sin desplazamiento horizontal.
- [x] Las cifras coinciden con las de antes, revisadas por el desarrollador en la réplica.

## Cierre (2026-12-28)

Desplegada como `v15.5-trabajo-semanal` y verificada en producción, sin retroceso: las cifras son iguales antes y después, y las comprobaciones P4 a P15 de [`despliegue.md`, 3.39](../../../docs/operacion/despliegue.md), conformes [dicho].

**Salvedades:**

- No se provocaron en producción: zonas vacías, «Sin carga», el día sin pedidos activos, el singular «1 entrega programada» ni «Sin fecha» en 0. Los cubren las pruebas.
- Sin evidencia en Safari, Firefox ni lector de pantalla (15-10).

## Fuera de alcance

- La zona «Por Agendar»: 15-06.
- Prioridad, cambio de estado desde el tablero, filtros y navegación entre semanas: Épica 10.

## Datos requeridos del cliente

- Ninguno.
