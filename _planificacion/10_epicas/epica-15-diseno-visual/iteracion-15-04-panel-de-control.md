# Iteración 15-04 · Panel de control

- **Épica:** 15 · Diseño visual
- **Estado:** Terminada (2026-12-27), con salvedades: desplegada como `v15.4-panel` y verificada, sin retroceso; no se provocaron en producción las zonas en 0, el mes sin pedidos ni un respaldo antiguo o ausente, y no hay evidencia en Safari, Firefox ni lector de pantalla ([producción](../../99_bitacora/epica-15-diseno-visual/bitacora-15-04-produccion.md)). Texto anterior: En revisión (2026-12-26): en `47c61a2`; despliegue `v15.4-panel` preparado, sin desplegar ([`despliegue.md`, 3.38](../../../docs/operacion/despliegue.md); [bitácora](../../99_bitacora/epica-15-diseno-visual/bitacora-15-04.md)). Texto anterior: En revisión (2026-12-26): implementada en local; sin commit ni despliegue
- **Subfase del plan:** ninguna (anexo 5.4 del plan; RDA-032)
- **Depende de:** 15-02
- **RDA relacionadas:** RDA-009 y RDA-026 (mantención en la primera visita), RDA-032
- **Hallazgos que cierra:** Parte visual de AUD-05-008 en esta pantalla; aporta a AUD-06-002
- **Cambio de esquema:** Ninguno
- **Respaldo previo al despliegue:** Sí, el de rutina
- **Etiqueta:** `v15.4-panel` (sobre `19cc9a5`, desplegada el 2026-12-27)
- **Referencia visual:** [oscuro](referencias/capturas/panel-oscuro.webp) · [claro](referencias/capturas/panel-claro.webp) · [celular](referencias/capturas/panel-celular.webp) · HTML en `referencias/html/panel-*.html`
- **Reglas comunes:** [definición de la épica](definicion-epica-15.md#reglas-comunes-a-todas-las-iteraciones)

## Objetivo

Que el panel diga de un vistazo qué necesita atención hoy y deje en segundo plano lo informativo.

## Qué hay hoy

Leído en `main` = `e20300c` (2026-12-15). Verificar de nuevo en el paso 0.

- Vista `dashboard` (`pedidos/views/panel.py`), plantilla `dashboard.html`. Una sola consulta agregada para los conteos y otra para los cinco clientes.
- Cuatro tarjetas iguales en este orden: respaldo, Zona Crítica, Zona Urgente y pedidos del mes, cada una con el mismo ícono dos veces.
- «Estadísticas de Pagos» es un botón **rojo que parpadea**.
- El gráfico circular usa `conic-gradient` en un atributo `style`, y las barras de clientes un `style="width: …"`. La 08-08 ya tendrá que haberlos resuelto.
- El respaldo se muestra con `ultimo_respaldo_fecha|date:"d M H:i"`.

## Tareas

1. **Encabezado:** «Estadísticas de Pagos» como botón secundario y «Trabajo Semanal» como principal. Nada parpadea.
2. **Tarjetas, en este orden:** Zona Crítica, Zona Urgente, Pedidos al Mes, Respaldo BD. Las dos primeras son más anchas, con fondo de su color y cifra de 72 px. Las otras dos, neutras y con cifra de 48 px.
3. Zona Crítica y Zona Urgente son enlaces a `trabajo_semanal` con ancla a su zona (`#zona-critica`, `#zona-urgente`). Si el conteo es 0, la tarjeta va neutra y dice «Todo al día».
4. **Respaldo BD:** «Hoy 10:12», «Ayer 10:12» o «12 dic 10:12». Para saber los días, la vista entrega también `ultimo.dias`, que `base_datos.ultimo_respaldo` ya calcula. Con más de 16 días, o sin respaldo, la tarjeta pasa a estado crítico, con la misma constante `DIAS_ALERTA_RESPALDO` de la pantalla de la base.
5. **Distribución de Pedidos:** gráfico circular en SVG de tres arcos con separación y leyenda al lado. Con `pathLength="100"`, los arcos se dibujan con los valores que la vista ya entrega (`donut_stop_1` y `donut_stop_2`), dentro de `{% localize off %}`. Texto alternativo con las tres cifras. Sin pedidos en el mes: un anillo neutro y «Todavía no hay pedidos este mes».
6. **Top 5 Clientes:** barras SVG de un solo amarillo, sin opacidades distintas. En claro llevan borde para llegar a 3:1. Bajada: «Pedidos históricos de cada cliente».
7. **Celular:** botones a todo el ancho, tarjetas de dos en dos y bloques apilados, como la referencia.
8. **Panel a 360 px (pendiente recibido el 2026-12-24).** Revisarlo a 360 × 800, con el menú de la 15-02 cerrado, y corregir todo lo que se desborde, se corte o quede encimado.
9. **Color de advertencia (decisión del 2026-12-24).** Los tonos `amber` del panel pasan a los tokens del sistema.

## Qué no cambia

- Los cálculos, la mantención diaria y el número de consultas.
- La tarjeta «Pedidos al Mes» se queda: la reemplaza la Épica 10 por «Prioritarios atrasados» (TAB-06) en el mismo lugar.

## Pruebas

- El orden de las tarjetas, los enlaces con ancla y el texto «Todo al día» con conteo 0.
- Respaldo de hoy, de ayer, de hace 17 días y sin respaldo.
- Mes sin pedidos: no divide por cero y muestra el texto vacío.
- `test_a17_el_panel_mantiene_sus_consultas`, `DashboardOraculoTests` y `ClasificacionTests` en verde sin cambiar sus cifras.

## Criterios de aceptación

- [x] Coincide con las tres referencias, a juicio del desarrollador (2026-12-26, [dicho]).
- [x] Mismo número de consultas que antes (medido).
- [x] Sin `style`, `<style>` ni `animate-pulse` en la plantilla.
- [x] Ningún texto bajo el contraste mínimo en ambos modos.
- [x] Las cifras coinciden con las de antes del cambio, revisadas por el desarrollador en la réplica (2026-12-26, [dicho]: tarjetas, leyenda y Top 5).
- [x] A 360 × 800, en claro y oscuro: `scrollWidth` del documento no supera su `clientWidth` (medido), las tarjetas van de dos en dos y ningún texto, cifra ni botón queda cortado o encimado.
- [x] La plantilla del panel no tiene ningún tono `amber` (búsqueda).

**Evidencia de producción (2026-12-27):** cifras iguales antes y después [captura]; Crítica y Urgente coinciden con Trabajo semanal, anclas, celular real (Galaxy A55, Chrome), claro, oscuro y consola bien [dicho]. Detalle y salvedades en la [bitácora de producción](../../99_bitacora/epica-15-diseno-visual/bitacora-15-04-produccion.md).

## Fuera de alcance

- Métricas nuevas o próximas entregas en el panel.

## Datos requeridos del cliente

- Ninguno.
