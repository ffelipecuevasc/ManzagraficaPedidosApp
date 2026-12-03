# Bitácora 05-00 · Cierre: iteración Terminada

- **Fecha:** 2026-11-30 (noche, hora de Chile)
- **Agente:** Claude Code (Sonnet 5.5)
- **Estado final:** **la iteración 05-00 queda `Terminada`.** Esta bitácora es el último tramo; es solo documental.
- **Complementa a:** [bitacora-05-00](bitacora-05-00.md) (consolidada, entregada: **no se edita**). Donde difieran, **vale esta**; el índice de las bitácoras de la iteración está en aquella.
- **Alcance:** **solo documentos.** Sin código, migraciones, commit, etiqueta ni despliegue. No se consultó producción ni la réplica; no se leyó ningún respaldo ni `.env`.
- **Rótulos:** **[consola]** cifra o salida que el desarrollador sacó de producción y entregó (el agente no vio la salida cruda); **[dicho]** dato dicho por el desarrollador; **[medido]** lo midió el agente en esta máquina; **[inferido]** conclusión del agente, no comprobada.
- **Privacidad:** solo conteos, tiempos y rutas con `N`; sin IP, cadena de consulta, nombres, teléfonos, RUT ni montos (AUD-04-003).

## Resumen

El desarrollador entregó la noche del 2026-11-30 las últimas piezas que faltaban. Con ellas se cumplen los diez criterios de la 05-00 (tres con límites declarados) y la iteración pasa a `Terminada`:

- **Criterio 8 cumplido en producción:** `git describe --tags --exact-match` devolvió `v14.4-fecha-entrega`; **no hubo despliegue** [consola].
- **Formulario de pago resuelto:** las 88 peticiones son **81 `GET` con pedido y 7 `GET` sin pedido**; la única desconexión es del `GET` sin pedido (1 de 7); hubo además **85 `POST`** (84 + 1) [consola]. Ya no queda `PENDIENTE_DESARROLLADOR` por esto.
- **Re-corrida de B1 como verificación:** 3.547 peticiones; **la línea base sigue siendo 3.518** y no se mezclan; **las mismas 16 desconexiones**.
- **n de respuestas 200 por ruta informado:** el criterio 4 pierde el límite «no se informó el n».
- **Se corrige la nota de 3.568 frente a 3.518:** la diferencia no es «de estáticos».

## Datos nuevos [consola de producción, noche del 2026-11-30]

| Dato | Valor | Fuente |
| :--- | :---- | :----- |
| Criterio 8 | `git describe --tags --exact-match` → **`v14.4-fecha-entrega`**; no hubo despliegue | [consola] |
| Re-corrida de B1 (02:16, hora de Chile) | `TOTAL` **3.547**. La corrida anterior dio **3.518**; los **29** de diferencia son uso posterior [dicho]. **Se conserva 3.518 y todas las cifras anteriores como línea base**; la re-corrida es solo verificación | [consola] |
| Desconexiones en la re-corrida | **Las mismas 16:** 11 en las siete pantallas + 5 (cambio de estado 2, descarga de respaldo 2, editar pedido 1) | [consola] |
| Cambios de estado | 106 + 96 = **202** | [consola] |
| Formulario de pago | 88 = **81 `GET` con pedido + 7 `GET` sin pedido** (selector general); la desconexión es del `GET` sin pedido (**1 de 7**; con pedido, 0 de 81); **85 `POST`** (84 + 1) aparte | [consola] |
| Admin de pedidos | **0 peticiones** (confirmado). El admin sí tuvo uso en `registroevento` (3) y en la portada (3) | [consola] |
| n de respuestas 200 | detalle de pedido **969** · listado **884** · trabajo semanal **144** · panel **62** · formulario de pago **87** · detalle de pago **3** · estadísticas de pagos **1** | [consola] |
| 3.568 frente a 3.547 | El script de la cobertura excluye solo `/static` y `/media`; B1 excluye además `favicon` y `robots.txt`. La diferencia (21 = 3.568 − 3.547) son `favicon` y `robots.txt`; con los 29 de uso posterior se explican las 50 de 3.568 − 3.518 | [inferido] |

## Correcciones a lo escrito antes

| Dónde | Decía | Dice ahora |
| :---- | :---- | :--------- |
| Evidencia (parte A3) y línea base (cobertura) | La diferencia de 50 entre 3.568 y 3.518 «son estáticos que B1 descarta» | **No son «estáticos»:** son `favicon`, `robots.txt` (21) y uso posterior (29) [inferido] |
| Evidencia, línea base, [bitacora-05-00](bitacora-05-00.md) y registro | «Formulario de pago `GET`: 7 peticiones y 1 desconexión; no cuadra con las 88 y 1» (`PENDIENTE_DESARROLLADOR`) | **Cuadra:** los 7 son los `GET` sin pedido; 88 = 81 + 7 |
| [bitacora-05-00](bitacora-05-00.md), criterio 4 | «No se informó el n de respuestas 200 por ruta» | **Informado** (arriba) |
| [bitacora-05-00](bitacora-05-00.md), criterio 8 | «Verificado solo en el repositorio; falta la confirmación en producción» | **Cumplido** en producción |
| Admin | «Sin uso» | Lista de **pedidos**: sin uso (0). **Otras pantallas del admin:** 3 en `registroevento` y 3 en la portada; «sin uso» vale solo para la lista de pedidos |

[bitacora-05-00](bitacora-05-00.md) ya estaba entregada y **no se editó**; los documentos vivos (evidencia, iteración, definición, línea base, auditoría y registro) sí se corrigieron, con lo reemplazado tachado.

## Criterios de aceptación: estado final

| # | Criterio | Estado | Fuente y límites |
| :- | :------- | :----- | :--------------- |
| 1 | Tres vistas fijadas con el conteo de peticiones por ruta | **Cumplido** | Detalle de pedido (971), listado (893) y trabajo semanal (146). Sin el ranking completo (B1) |
| 2 | Tabla de consultas de las siete pantallas (fábrica y réplica) | **Cumplido** | [bitacora-05-00-fabrica](bitacora-05-00-fabrica.md) y [bitacora-05-00-replica](bitacora-05-00-replica.md). El panel de la réplica se midió de noche (defecto AUD-01-006 / AUD-02-003) |
| 3 | Tasa de 499 por ruta, con denominador, ventana y respuesta a la premisa | **Cumplido, con límites** | 16 < 20: «no concluyente por ruta». Denominadores completos, **incluido el desglose del formulario de pago**. Límites: `SIGPIPE` (63) no se midió por ruta ni son parte de las 16; la descarga de respaldo tiene 5 peticiones (no concluye) |
| 4 | `response-time` por ruta (n, mediana, p95, máximo) y cobertura | **Cumplido, con límites** | Cobertura **100 %** (3.568 de 3.568); **n de respuestas 200 por ruta informado**; medianas, p95 y máximos de las cinco pantallas con más datos. Límites: los tiempos del detalle de pago (3 respuestas) no se informaron; estadísticas de pagos (1) no tiene valor |
| 5 | Costo de un arranque con comparación, sin provocar recargas | **Cumplido, con límites** | 35 arranques: 22 con clic (mediana 0,50 s, rango 0,10 a 1,08 s; 16 con petición) y 13 solos (mediana 5,66 s de los 9 con espera visible, de 5,00 a 7,97 s; 6 de 13 fallaron al primer intento). Límites: `access.log` ordena por hora de término; 5 de las 9 esperas son 499 (mínimos); 6 arranques con clic sin peticiones; el caso de 56,8 s sigue sin explicar |
| 6 | Sección 10 de la línea base | **Cumplido** | Corregida hoy (formulario de pago, n, cobertura, B1 re-corrida, admin) |
| 7 | Sin cambios en `pedidos/` y demás; suite, `check` y `makemigrations` limpios | **Cumplido** | Ver «Verificación» |
| 8 | Sin etiqueta ni despliegue | **Cumplido** | `git describe --tags --exact-match` en producción → `v14.4-fecha-entrega` [consola]; el repositorio no tiene una etiqueta más nueva (`git describe --tags --long`) [medido] |
| 9 | Definición y registro alineados; notas en la auditoría sin cambiar estados | **Cumplido** | Notas de AUD-04-004, AUD-04-005 y AUD-01-008 agregadas el 2026-11-30; hoy una precisión adicional. Ningún estado cambió |
| 10 | Parte G | **No aplica** | Retirada (D10) |

## Lo que sigue abierto y no impide cerrar

- **AUD-05-035 (pendiente, NO bloqueante):** los arranques del 2026-10-27 (14:35:47 y 14:42:44) frente a la ventana que empieza el 2026-10-28, y si el patrón del clic de recarga los habría encontrado. AUD-04-002 no se reabre.
- **Gravedad y destino de AUD-05-032 a AUD-05-036**, a decidir por el desarrollador (AUD-05-036 ya tiene destino: Épica 14, sin excepción; AUD-05-032 va a la 05-01 por excepción explícita a la RDA-022).
- **Sin informar, sin bloquear:** archivos y fechas de los registros (A1, A4), muestras del formato (A2), ranking completo (B1), fecha de carga de la réplica, tiempos del detalle de pago.
- **Corrida limpia del panel antes de las 21:00** (opcional): el panel de la réplica midió de noche.

## Verificación

- **Última suite completa:** `python manage.py test pedidos` → **525 pruebas, `OK (expected failures=3)`** (654 s) [medido, 2026-11-30]. Son las 514 de la 14-05 más las 11 de `test_script_consultas.py`; las tres fallas esperadas son R8, R9 y R15 y no cambian.
- **Desde esa corrida solo se tocaron documentos:** `git status` y `git diff --stat HEAD -- . ':(exclude)_planificacion'` no muestran ningún cambio fuera de `_planificacion/` [medido]. No se volvió a correr la suite porque no hay cambios de código.
- `python manage.py check` → `System check identified no issues (0 silenced).` y `python manage.py makemigrations --check --dry-run` → `No changes detected` [medido, 2026-11-30].
- Desde `v14.4-fecha-entrega`, fuera de `_planificacion/`, solo cambian `scripts/diagnostico/consultas_por_pagina.py`, `pedidos/tests/test_script_consultas.py` y `docs/operacion/despliegue.md` (5 líneas del cierre de la 14-05, anterior a la 05-00) [medido]. Sin cambios en `PedidosApp/`, `requirements.txt`, modelos, migraciones ni `.claude/`.
- **Producción:** `git describe --tags --exact-match` → `v14.4-fecha-entrega` [consola].
- **Datos personales:** revisado que esta bitácora no traiga nombres, teléfonos, RUT, IP ni cadenas de consulta.
- Revisión de pantallas: no aplica (no cambia plantillas ni estilos).

## Archivos creados o modificados en este tramo

| Archivo | Cambio |
| :------ | :----- |
| `_planificacion/99_bitacora/epica-05-rendimiento/bitacora-05-00-cierre.md` | Nuevo (este archivo) |
| `../../10_epicas/epica-05-rendimiento/evidencia-05-rendimiento/evidencia-05-00.md` | B1 re-corrida, formulario de pago, admin, n de respuestas 200, nota de 3.568 y cierre |
| `_planificacion/10_epicas/epica-05-rendimiento/iteracion-05-00-medicion-inicial-del-servidor.md` | Estado `Terminada` y estado final de los criterios |
| `_planificacion/10_epicas/epica-05-rendimiento/definicion-epica-05.md` | Estado de la 05-00 y de la épica |
| `_planificacion/00_producto/linea-base-produccion.md` | Sección 10: formulario de pago, cobertura, n, admin y B1 re-corrida |
| `_planificacion/00_producto/auditoria-tecnica.md` | Dos notas: precisión del formulario de pago en AUD-04-004 y AUD-05-035 como no bloqueante. **Ningún estado cambia** |
| `_planificacion/00_producto/registro-pendientes.md` | Iteración activa cerrada, próximo hito (análisis previo de la 05-01), pendientes e historial |

No se editó ninguna bitácora entregada (incluida [bitacora-05-00](bitacora-05-00.md)) ni `pedidos/`, `scripts/`, `AGENTS.md`, `DESIGN.md`, `README.md`, `_planificacion/README.md`, `.claude/`, `.mcp.json` ni `.env`.

## Decisiones tomadas

- **`Terminada`:** se marca porque los diez criterios están cumplidos (3, 4 y 5 con límites declarados; 10 sin objeto), con el criterio 8 confirmado en producción.
- **B1 re-corrida = verificación:** se mantienen 3.518 y todas las cifras anteriores como línea base, como pidió el desarrollador; no se mezclan.
- **Bitácora nueva y no edición de `bitacora-05-00.md`:** está entregada (`_planificacion/README.md`, 5.4).

## Pendientes y riesgos

- **Siguiente:** análisis previo de la **05-01** (reducción del arranque en frío), solo documentos, cuando el desarrollador lo indique. Punto de partida: mediana 5,66 s de los arranques solos con espera visible, 6 de 13 fallidos, techo recortable por código ≈ 2 s [inferido].
- **Riesgo para la 05-06:** pocos eventos (16 desconexiones, 13 arranques solos). Conviene guardar los comandos exactos de la medición de producción y repetir el panel de día.

## Commit sugerido

`Épica 5 - Iteración 05-00: queda Terminada (criterio 8 confirmado en producción); formulario de pago resuelto, n por ruta informado y nota de 3.568 corregida; próximo hito: análisis de la 05-01` (198 caracteres)
