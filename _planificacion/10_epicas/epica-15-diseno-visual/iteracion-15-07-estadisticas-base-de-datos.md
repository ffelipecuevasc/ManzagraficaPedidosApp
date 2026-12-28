# Iteración 15-07 · Estadísticas de la base de datos

- **Épica:** 15 · Diseño visual
- **Estado:** Terminada, con salvedades (2026-12-28). En producción como `v15.7-estadisticas-bd` (commit `daf917c`); retroceso `v15.6-por-agendar`, no usado ([producción](../../99_bitacora/epica-15-diseno-visual/bitacora-15-07-produccion.md)). Texto anterior: En revisión (2026-12-28): las dos etapas en `main` (`612902e`), criterios cumplidos y despliegue preparado, sin desplegar (`despliegue.md`, 3.41). Texto anterior: En revisión (2026-12-28): etapa B, diseño nuevo, en local, sin commit ni despliegue; faltan las referencias y la lectura, que juzga el desarrollador ([bitácora](../../99_bitacora/epica-15-diseno-visual/bitacora-15-07-b.md)). Texto anterior: En curso (etapa A de dos) (2026-12-28): veredicto y sus pruebas, en local, sin commit ni despliegue ([bitácora](../../99_bitacora/epica-15-diseno-visual/bitacora-15-07-a.md)). Texto anterior: Pendiente
- **Subfase del plan:** ninguna (anexo 5.4 del plan; RDA-032)
- **Depende de:** 15-02
- **RDA relacionadas:** RDA-027 y RDA-028 (disco y módulo de base de datos), RDA-032
- **Hallazgos que cierra:** Ninguno
- **Cambio de esquema:** Ninguno
- **Respaldo previo al despliegue:** Sí, el de rutina
- **Etiqueta propuesta:** `v15.7-estadisticas-bd`
- **Referencia visual:** [oscuro](referencias/capturas/estadisticas-bd-oscuro.webp) · [claro](referencias/capturas/estadisticas-bd-claro.webp) · [celular](referencias/capturas/estadisticas-bd-celular.webp) · HTML en `referencias/html/estadisticas-bd-*.html`
- **Reglas comunes:** [definición de la épica](definicion-epica-15.md#reglas-comunes-a-todas-las-iteraciones)

## Objetivo

Que una persona que no es desarrolladora entienda en diez segundos si todo está bien, y que quien necesite el detalle lo encuentre completo.

## Qué hay hoy

Leído en `main` = `e20300c` (2026-12-15). Verificar de nuevo en el paso 0.

- Vista `estadisticas_bd` (`pedidos/views/respaldos.py`), solo para superusuario. Los datos salen de `pedidos/base_datos.py`, con una sola consulta propia.
- La 06-04 dejó la información correcta y bien probada: `test_pantalla_bd.py` tiene **49 pruebas**. Lo que falla es la presentación: todo tiene el mismo peso y los párrafos de apoyo compiten con las cifras.
- **Las pruebas buscan textos dentro de secciones por su identificador:** `disco`, `respaldo`, `mantencion`, `tamano`, `tablas`, `grafico` y `pie`, con una expresión que corta en el primer `</section>`. **No se pueden anidar secciones.**

## Regla del veredicto

Se evalúa de arriba abajo y gana la primera que se cumple.

| Nivel | Cuándo | Título | Frase |
| :---- | :----- | :----- | :---- |
| **Crítico** (rojo) | Sin ningún respaldo reconocido, o más de 16 días sin uno | «Hay que respaldar» | «No hay un respaldo reciente. Genera uno ahora.» |
| **Crítico** (rojo) | Disco en nivel rojo | «Queda poco espacio» | «El disco está en nivel crítico. Revisa el detalle antes de subir más archivos.» |
| **Atención** (amarillo) | Disco en nivel amarillo | «Conviene revisar el espacio» | «El disco va pasando el nivel de atención. Todavía no es urgente.» |
| **Atención** (amarillo) | Medición incompleta, sin base fija o sin registros de mantención | «Falta información» | «No se pudo medir todo. Revisa el detalle.» |
| **Normal** (verde) | Nada de lo anterior | «Todo en orden» | «Queda espacio de sobra, el último respaldo es de {hoy / ayer / hace N días} y la mantención diaria está corriendo.» |

## Decisión con valor por defecto

**Decidido el 2026-12-28** [dicho]: rige la tabla, sin cambios (D1). La iteración se hace en dos etapas (A: lógica y pruebas; B: diseño) con un solo despliegue, `v15.7-estadisticas-bd`. En la etapa B, la revisión en navegador usa un superusuario temporal (`pruebas.md` 11.9), solo en la 15-07.

**D1 · ¿La tabla de arriba es la regla del veredicto?** El desarrollador aprobó «Todo en orden» en la referencia; los demás textos y casos son propuesta de esta iteración. Si no se decide otra cosa antes de ejecutar, rige la tabla. Un día sin mantención **no** cambia el veredicto, porque significa que nadie abrió el panel (RDA-026).

## Tareas

1. **Veredicto** arriba, con ícono, título, una frase y el enlace «Ver los respaldos». La regla está en la tabla de esta iteración. Se calcula en `base_datos.py`, en una función con pruebas propias.
2. **Tres preguntas** en un solo recuadro con divisiones, sin tarjetas separadas:
   - «¿Queda espacio en el disco?»: porcentaje usado, MiB usados y totales, y la barra con las marcas de atención y crítico.
   - «¿Está respaldada la información?»: «Hoy, 10:12», fecha completa y cada cuántos días se avisa.
   - «¿Se está haciendo la mantención?»: «Hoy, 11:56» y los días sin visitas, aclarando que no es una falla.
3. **«Cuánto ocupa la base de datos»:** tamaño, crecimiento del mes y el gráfico de barras SVG del servidor, con el valor sobre cada barra y el mes en curso en amarillo.
4. **«Qué hay guardado»:** la tabla de registros con su cambio en el mes.
5. **«Detalles y explicaciones»:** cuatro bloques `<details>` nativos: cómo se calcula el uso del disco (abierto al entrar), tamaño mes a mes, qué significan las fechas y qué no comprueba la pantalla. **Todo texto y toda cifra de la 06-04 se conserva**, palabra por palabra: aquí o en los bloques de arriba.
6. **Casos que la referencia no muestra** y deben verse bien: medición incompleta, sin base fija, sin respaldos, sin registros, un solo mes, y el aviso de entorno de desarrollo, que va visible arriba y no dentro de un bloque cerrado.
7. Antes de tocar la plantilla, escribir en la bitácora una lista de **cada texto actual y dónde queda**. Es la garantía de que no se pierde nada.

## Qué no cambia

- Los cálculos, los umbrales (70 %, 85 % y 16 días), la única consulta y que abrir la pantalla no escribe nada.
- Las cifras siguen en MiB.

## Pruebas

- Las 49 pruebas se mantienen. Donde un texto cambió de bloque, cambia el identificador en que se busca y **nada más**. El gráfico conserva `role="img"`, `data-mes` y la tabla equivalente con `data-mes-fila`.
- Pruebas nuevas del veredicto: una por cada fila de la tabla y una de precedencia (rojo gana a amarillo).
- `test_a16` (una consulta) y `test_a15` (no escribe) sin cambios.

## Criterios de aceptación

- [x] La lista de textos de la bitácora no tiene ninguno sin destino. *(Evidencia: [etapa A](../../99_bitacora/epica-15-diseno-visual/bitacora-15-07-a.md), con los ⚠ aprobados en la [etapa B](../../99_bitacora/epica-15-diseno-visual/bitacora-15-07-b.md); `test_pantalla_bd_diseno.py` comprueba los textos fijos.)*
- [x] Veredicto correcto en sus tres niveles, revisado en el servidor de pruebas (superusuario temporal, `pruebas.md` 11.9). *(Evidencia: [etapa B](../../99_bitacora/epica-15-diseno-visual/bitacora-15-07-b.md). En producción solo se vio el que correspondía a las cifras (P4, [dicho]).)*
- [x] Los `<details>` se abren con el teclado. *(Evidencia: servidor de pruebas; en producción, P8 conforme [dicho].)*
- [x] Coincide con las tres referencias, a juicio del desarrollador. **(2026-12-28)** En su réplica: se parece; se quedan las cifras en 36 px y el título del veredicto en 28 px [dicho].
- [x] Una persona que no programa la lee y explica con sus palabras si hay algo que hacer. La prueba la hace el desarrollador; basta una persona. **(2026-12-28)** La leyó y explicó bien qué hacer [dicho].
- [x] Una consulta propia, medida. *(Evidencia: `test_a16`, en la suite de 1.481 `OK` antes de etiquetar.)*

## Cierre (2026-12-28)

Desplegada como `v15.7-estadisticas-bd` y verificada en producción, sin retroceso: las cifras son iguales antes y después, P11 entregó `codigo 302` y las demás comprobaciones de [`despliegue.md`, 3.41](../../../docs/operacion/despliegue.md), conformes [dicho].

**Salvedades:**

- **Desviación:** el respaldo verificado de este despliegue se generó después del Reload, no antes como pide 3.41. Antes del cambio regía el de las 11:05:29, verificado en el despliegue de la 15-06. La versión no cambia datos ni esquema.
- No se provocaron en producción: los niveles amarillo y rojo del disco; los veredictos «Hay que respaldar», «Queda poco espacio», «Conviene revisar el espacio» y «Falta información»; sin respaldos o con más de 16 días; medición incompleta, sin base fija, sin registros y un solo mes.
- Sin evidencia en Safari, Firefox ni lector de pantalla (15-10).

## Fuera de alcance

- Las pantallas de respaldar y restaurar: 15-08 y 15-09.
- Medir cosas nuevas o cambiar la mantención.

## Datos requeridos del cliente

- Ninguno.
