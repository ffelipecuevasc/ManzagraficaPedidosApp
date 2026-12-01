# Bitácora 05-07 · Análisis: reasignación del número y tema candidato

- **Nota del 2026-12-01 (renombre):** este análisis se escribió como `bitacora-05-04-analisis.md`. Con D2 = B la iteración es la **05-07** y el archivo se renombró; el texto de abajo no se reescribe y habla de «05-04» porque así se llamaba el borrador. **D1 a D6 resueltas** (D1 = A, D2 = B, D3 = A, D4 = A, D5 = A, D6 sin despliegue) [dicho].
- **Fecha:** 2026-12-01 (hora de Chile)
- **Agente:** Claude Code (Opus 5.5)
- **Estado final:** 05-04 **redactada como borrador, `Pendiente`**, con D1 a D6 abiertas ([iteración](../../10_epicas/epica-05-rendimiento/iteracion-05-07-tiempo-del-pdf-de-cotizacion.md)). Solo documentos de `_planificacion/`; sin código, sin `decisiones.md`.
- **Rótulos:** [doc] leído en un documento; [código] leído en el código; [consola] cifra entregada por el desarrollador; [dicho] afirmación del desarrollador; [inferido] conclusión del agente.

## 1. Qué se leyó y qué no

**Leído:** `definicion-epica-05.md`; iteraciones 05-03 completa y 05-00 a 05-02 por su resumen en la definición y el registro; `registro-pendientes.md` (encabezado, secciones 1 y 3 por búsqueda); `auditoria-tecnica.md` (AUD-05-026 a AUD-05-036 y notas de la Auditoría 05); `decisiones.md` (RDA-014 completa; RDA-004, 007, 021 y 022 por sus citas en la 05-03 y la definición); `plan-de-trabajo.md` 5.1 a 5.6 y el anexo; bitácoras de análisis y cierre de la 05-03; `views.py:1099-1124` y `cotizacion_pdf.html` (búsqueda de recursos externos).

**No leído en detalle:** los textos completos de las iteraciones 05-00 a 05-02 y de RDA-004, 007, 021 y 022 (uso sus resúmenes, que pueden omitir matices); las bitácoras 05-00 a 05-02. **Puede estar desactualizado:** las cifras de AUD-05-033 son de todos los registros hasta el 2026-11-30; la réplica es del volcado del 2026-11-27 [doc].

## 2. Qué ocupaban la 05-04 y la 05-05 y adónde fue [doc]

| Número antiguo | Contenido | Destino (RDA-014) | Referencias vivas al número antiguo |
| :------------- | :-------- | :---------------- | :---------------------------------- |
| 05-04 | Compilación local de Tailwind (plan 5.4) | **08-05** | `auditoria-tecnica.md`: AUD-01-010, AUD-02-017 y AUD-02-018 dicen «Iteración 05-04» y están **Abiertos**; RDA-010 tiene la nota de traslado |
| 05-05 | Tipografías, íconos y librerías JS (plan 5.5) | **08-06 y 08-07** | `registro-pendientes.md:490` (favicon, «05-05 o 06-06», con nota de traslado) |

## 3. Candidatos dentro de «Rendimiento del servidor»

Alcance de la épica: arranque en frío, consultas por fila, índices, costo de una recarga y medición [doc]. Ningún hallazgo tiene hoy **destino decidido** en la Épica 05 que no esté cerrado [doc].

| # | Candidato | Evidencia | Cambio mínimo | Clase de migración | ¿Despliegue? (RDA-007) | Veredicto |
| :- | :-------- | :-------- | :------------ | :----------------- | :--------------------- | :-------- |
| K1 | **AUD-05-033**, PDF de cotización | n = 15, mediana 5,0 s, máx. 12,2 s, 12 sobre 2 s [consola]; ruta no informada; causa no investigada [doc]. La plantilla del PDF no carga recursos externos [código] | Medir por partes en la réplica (script) | Ninguna | No, si solo mide | **Recomendado** (D1 = A). Destino hoy `PENDIENTE_DESARROLLADOR` entre «Épica 14» y «05-01» (ya cerrada) |
| K2 | AUD-05-034, acceso | `POST` aceptado n = 10, mediana 1,84 s, máx. 6,20 s [consola]; causa probable el hash [inferido] | Medir en la réplica | Ninguna | No | Débil: el costo del hash es deliberado y no se propone bajarlo [doc] |
| K3 | Lecturas pendientes del arranque: hora UTC del banner, caso de 56,8 s, despliegues del 2026-11-19 | Anotadas como «sin explicar» y «05-06 o a demanda» [doc] | Lectura de `server.log` por el desarrollador | Ninguna | No | Ya tienen sitio en la 05-06 o a demanda (RDA-021); una iteración propia duplica |
| K4 | AUD-05-035 (atribución de AUD-04-002) | Documental, sin destino decidido [doc] | Nota documental | Ninguna | No | No es rendimiento: es constancia; su acción remite a la 13-02 [doc] |
| K5 | Selector general del formulario de pago (1.049 opciones, ≈ 110 ms) | Observación de la 05-00, 7 `GET` sin pedido en la ventana [consola] | Paginar o buscar en servidor | Ninguna | Sí | Descartado: uso bajo y la 05-03 lo dejó fuera explícitamente |
| — | AUD-05-036 (detalle de pedido por ítem) | Medido [consola] | `select_related('producto')` | Ninguna | Sí | **Excluido:** destino Épica 14 «sin excepción», decidido el 2026-11-30 [doc] |
| — | No abrir la 05-04 | — | — | — | — | Válido (D1 = D): la épica puede ir directo a la 05-06 |

## 4. Efecto sobre la 05-06

- **Qué mide:** no cambia. Las tres vistas y las siete pantallas están fijas desde la 05-00 [doc]; el PDF no es una de ellas y **no se agrega** (cambiaría el método a mitad de épica). Si la 05-04 se ejecuta, la 05-06 depende también de ella (o de la 05-07).
- **Aviso 5 (criterio de término):** **la 05-04 no lo resuelve.** Ningún candidato toca el listado ni el trabajo semanal, y la 05-03 mostró que su tiempo en base es de 1 a 2 ms por consulta [consola]. Hay que decidir antes de la 05-06 cómo se lee «reducción en las tres vistas» cuando dos no cambiaron: por ejemplo, «reducción en la vista que cambió y sin empeorar en las otras dos, con la explicación medida». Eso es un cambio de la definición de la épica que decide el desarrollador en el análisis de la 05-06, no aquí.

## 5. Texto propuesto para RDA-014 (solo si D2 = A; no se editó `decisiones.md`)

**No aplicada (D2 = B, 2026-12-01):** la RDA-014 no cambia y el número 05-04 sigue sin uso.

Agregar al final de la sección «RDA-014», como actualización fechada:

> **Actualización 2026-12-01 (decisión del desarrollador):** el número **05-04** se reasigna a «Tiempo del PDF de cotización» (AUD-05-033). Las menciones a «Iteración 05-04» anteriores a esta fecha (AUD-01-010, AUD-02-017, AUD-02-018 y RDA-010) se leen como **08-05** con la tabla de arriba. El número 05-05 sigue sin uso.

Y en `auditoria-tecnica.md`, una nota (no reescritura) que remita esas tres filas a la 08-05. **Consecuencia si no se hace y se reasigna igual:** tres hallazgos Abiertos apuntan a una iteración con otro tema.

## 6. Avisos

1. **Contradicción con RDA-014:** el pedido de reasignar la 05-04 contradice una RDA aceptada (`AGENTS.md`, sección 11). Se deja D2 abierta y el texto de cambio; no se edita la RDA.
2. **Referencias vivas a «05-04»** en tres hallazgos Abiertos (sección 2). Es el costo concreto de D2 = A.
3. **AUD-05-035 no tiene destino en la Épica 05** [doc]: su destino y gravedad siguen como decisión pendiente (`registro-pendientes.md`, sección 3). El encargo lo citaba como ejemplo de hallazgo con destino Épica 05.
4. **AUD-05-033 tiene como destino posible «05-01»**, ya Terminada. Si D1 ≠ A, conviene fijarlo en la Épica 14 (D3 = B).
5. **Nombre del archivo:** se creó como `iteracion-05-04-…` porque así lo pidió el encargo; si D2 = B, el desarrollador lo renombra a `iteracion-05-07-…`.
6. **Aviso 5 de la 05-03 sigue abierto** para la 05-06 (sección 4).
