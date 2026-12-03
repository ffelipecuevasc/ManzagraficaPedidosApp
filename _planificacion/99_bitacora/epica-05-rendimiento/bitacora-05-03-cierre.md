# Bitácora 05-03 · Cierre: cero índices, documentado

- **Fecha:** 2026-12-01 (hora de Chile)
- **Agente:** Claude Code (Opus 5.5)
- **Estado final:** **05-03 Terminada** con «cero índices, documentado» (D1 = A, decisión del desarrollador). Sin código, migración, etiqueta ni despliegue.
- **Tipo:** solo documentos de `_planificacion/`. El agente no vio la réplica: las cifras son del desarrollador.
- **Rótulos:** [consola] salida entregada por el desarrollador; [dicho] afirmación del desarrollador; [inferido] conclusión del agente; [cálculo] división o suma del agente con cifras [consola].
- **Bitácora anterior, sin editar:** [análisis](bitacora-05-03-analisis.md). Evidencia: [evidencia-05-03](../../10_epicas/epica-05-rendimiento/evidencia-05-rendimiento/evidencia-05-03.md).

## 1. Qué se leyó y qué puede estar desactualizado

Leído: la iteración 05-03, el análisis, `definicion-epica-05.md`, `registro-pendientes.md` (encabezado y fila 05-03), `decisiones.md` (RDA citadas, leídas en el análisis), `auditoria-tecnica.md` (por búsqueda), `bitacora-05-02-cierre` y `evidencia-05-02` (formato), y la sección «Para la redacción de 13-03» de `definicion-epica-13.md`. **No visto:** la salida cruda de MySQL (solo el resumen del desarrollador); las demás tablas de la réplica. **Puede estar desactualizado:** la réplica es del volcado del 2026-11-27 [inferido en la 05-00]; producción tenía 1.051 pedidos ese día [doc].

## 2. Mediciones [consola, réplica, MySQL 8.0.46, 1.049 pedidos]

| Candidato | Pantalla | 1.ª medición (ms) | Mediana corridas 3–7 (ms) | Página (ms, 05-02) | Fracción de la página [cálculo] |
| :-------- | :------- | ----------------: | ------------------------: | -----------------: | ------------------------------: |
| C1 | Listado, orden por defecto | 30 | **1,34** | 12 | 11 % |
| C2 | Listado por estado | 3,4 | **1,62** | 12 | 14 % |
| C5a | Trabajo semanal, críticos | 6,7 | **1,57** | 23 | 7 % |
| C5b | Trabajo semanal, urgentes | 4,3 | **1,90** | 23 | 8 % |
| C5c | Trabajo semanal, normales | 5,3 | **1,58** | 23 | 7 % |
| C6 (control) | Panel | 1,9 | — | — | — |
| C9 (control) | Historial del panel | 0,5 | — | — | — |

Todos con `Table scan` de 1.049 filas, `Filter` y `Sort`. Máximo de cualquier corrida repetida: 2,16 ms; C1 en caché frío: 6,14 ms. `pedidos_pedido`: 1.552 KB de datos y 96 KB de índices (`PRIMARY`, `cliente_id`, `creado_por_id`).

**Medido frente a inferido:** que la 1.ª medición (C1 30 ms) se inflara por caché frío y por el cronometraje por fila es **[inferido, no probado]**; la repetición sí está medida.

## 3. Veredicto contra D2 (≥ 5 ms **y** ≥ 10× filas **y** ≥ 20 % de la página)

- **Ningún candidato llega a 5 ms** en la repetición: falla la primera condición y **no hay índice**. Las otras dos no hacen falta para decidir. (C1 sí examina ≥ 10× lo que devuelve: 1.049 frente a 10 [cálculo]; tampoco llega al 20 %.)
- Los descartados del análisis (C3, C4, C7, C8, C10, C11) siguen descartados por el motivo ya escrito; los cubiertos (C12 a C17) no cambian.
- C6 y C9 eran controles. **C9 sigue en la 06-01** (D7 = A, AUD-01-006).

## 4. Avisos

1. **C5 sumado.** Las tres consultas del trabajo semanal suman 1,57 + 1,90 + 1,58 = **5,05 ms, ≈ 22 % de su página de 23 ms** [cálculo]. D2 se aplica **por consulta**, como está escrito, y ninguna pasa 5 ms: el veredicto no cambia. Se deja anotado porque un índice en `fecha_entrega` serviría a las tres a la vez. Es el primer candidato para la reevaluación de la 13-03.
2. **La 1.ª medición sí superaba 5 ms** (C1 30, C5a 6,7, C5c 5,3). Se decidió con la mediana de la repetición; si alguien relee solo la 1.ª medición, puede creer que había que indexar.
3. **Ejemplo inventado en D5.** La recomendación de D5 de la iteración ponía como ejemplo de disparador «10.000 pedidos o p95 del listado > 1 s». Ninguna de las dos cifras sale de un documento ni de una medición (`AGENTS.md`, sección 7, regla 2). Lo tacho en la iteración y lo reemplazo por los umbrales de D2.
4. **Plan 5.3 y alcance 4** suponían al menos un índice (aviso 3 del análisis): queda resuelto por D1 = A; nota agregada en el alcance 4.
5. **El criterio de término de la épica sigue abierto para la 05-06** (aviso 5 del análisis): el listado y el trabajo semanal no reciben cambios en la épica. La 05-06 ya no espera ningún despliegue de la 05-03.
6. **El plan 5.3 decía «fecha de registro del historial» y «fechas de la Fase 1»** (avisos 1 y 2 del análisis): no se toca el plan, que es registro histórico; queda explicado en la iteración.

## 5. Disparador de reevaluación (D5 = A) para la 13-03

Sin umbrales nuevos: en una revisión periódica de la 13-03 (o a demanda, RDA-021), repetir el SQL de la sección 6 del análisis en una réplica refrescada, con 7 corridas y la mediana de la 3 a la 7. **Si alguna consulta cumple D2** (≥ 5 ms, ≥ 10× filas y ≥ 20 % de su página), se abre una iteración nueva de índices; con RDA-014, el número libre de la Épica 05 es la 05-07 o, si la épica ya cerró, la Épica 14 según RDA-022. Anotado en `definicion-epica-13.md`, «Para la redacción de 13-03».

## 6. Criterios de cierre

Detalle por criterio en la iteración, «Resultado del cierre»: 1, 2, 7 y 8 cumplen; 3, 4 y 6 no aplican (sin índice); 5 cumple sin ejecutar nada nuevo, porque no cambió ningún archivo de `pedidos/`.
