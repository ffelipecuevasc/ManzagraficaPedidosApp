# Bitácora 14-05 · Cierre (fecha de entrega e ícono de calendario)

- **Fecha:** 2026-11-28
- **Estado de la iteración:** **Terminada (2026-11-28) · verificada en producción.**
- **Versión en producción y destino de retroceso del despliegue siguiente:** `v14.4-fecha-entrega` (`5e174a7`); previo `v14.3-rut-y-folio`. El retroceso siguiente es a `v14.4-fecha-entrega`, con `collectstatic` si el cambio incluye estáticos.
- **Alcance de este cierre:** solo documentos. Sin código, commit, push, etiqueta, servidor, bases ni navegador. No se empezó la Épica 05 ni otra iteración.
- **Rótulos:** **[doc]** documento; **[consola]** salida informada por el desarrollador; **[dicho]** dicho por el desarrollador, sin salida; **[inferido]** conclusión no comprobada; **[prueba]** salida de las pruebas en la base `test_…`; **[navegador]** Playwright MCP contra `manzagrafica_e2e`.
- **Bitácoras anteriores:** [bitacora-14-05-analisis](bitacora-14-05-analisis.md), [bitacora-14-05](bitacora-14-05.md) (redacción) y [bitacora-14-05-implementacion](bitacora-14-05-implementacion.md) (implementación y despliegue).

## Qué se hizo

| Fecha | Paso | Resultado |
| :---- | :--- | :-------- |
| 2026-11-28 | Análisis: el defecto real está solo en el GET de edición del pedido (`forms.py:97`); `forms.py:69` latente; ícono con `color-scheme: dark`; cota de fechas perdidas; 14 pruebas propuestas | [doc] |
| 2026-11-28 | Redacción y decisiones D1 a D7; consultas de producción: 22 sin fecha, 1 con edición registrada, 4 activos sin fecha, 13 ediciones | [doc], [consola] |
| 2026-11-28 | Implementación: línea base 500; 14 pruebas, fallaron exactamente las 6 rojas antes del arreglo; defecto reproducido en un navegador real; `FechaInput` en `forms.py` y `.dark input[type="date"] { color-scheme: dark; }` en `index.css`; 514, `OK (expected failures=3)`; consultas de `GET /pedido/editar/<id>/`: 9 y 9 | [prueba], [navegador] |
| 2026-11-28 | Despliegue: respaldo previo 20 de 20, etiqueta, checkout, `collectstatic`, un solo Reload a las 22:00:26; día 0 con casos 1 a 9 correctos; conteo de errores a las 22:09:38: 0 | [consola], día 0 [dicho] |
| 2026-11-28 | Revisión de la réplica (A2): fecha llena y vacía según el pedido; ícono visible en oscuro, también a 360 px; hizo falta `Ctrl+F5`. Pruebas A1 del desarrollador: 514, `OK (expected failures=3)`; `makemigrations --check` sin cambios; `git describe --tags` en PythonAnywhere = `v14.4-fecha-entrega` | [dicho], [consola] |

Los nueve criterios de aceptación tienen evidencia; la tabla con la sección y fila de cada una está en la iteración, «Resultado del cierre» [doc]. Los criterios 5, 7 y 8 llevan una salvedad o un punto sin evidencia, dichos ahí.

## Desviaciones

| # | Qué estaba previsto | Qué pasó | Efecto |
| :- | :------------------ | :------- | :----- |
| 1 | Evidencia B1.3: el diff mostraría solo `forms.py`, `index.css`, las pruebas y documentos | 33 archivos (+2750 −117); trajo además el equipamiento de Playwright MCP (RDA-025: `.mcp.json`, `.claude/`, `package.json`, `pnpm-lock.yaml`, `.gitignore`) [consola] | Sin efecto en el código que corre. Los archivos llegaron al árbol del servidor con el checkout: abre el aviso sobre la RDA-025 punto 1 (abajo) |
| 2 | Evidencia B2.3: `rev-parse` antes del checkout | Se informó `describe` y no el `rev-parse`; `d8be534` consta en el mensaje del checkout [consola] | Ninguno |
| 3 | Evidencia, parte C: ventana privada, `Ctrl+F5`, hora del último uso y valor de la fecha sugerida registrados | Siguen «No informado» | No se sabe si el conteo de errores fue posterior al último uso. Que el día 0 se hizo con el CSS nuevo es [inferido] de que el ícono se vio en oscuro |
| 4 | Revisión con Playwright a 360 px: ícono visible en las pantallas con calendario | No evaluable: el menú lateral fijo de 256 px deja el campo de fecha en unos 35 px [navegador]. El desarrollador sí lo vio bien a 360 px en la réplica [dicho] | Ambas cosas constan; **no se afirma la causa** de la diferencia. A 360 px no hay evidencia de producción |
| 5 | La iteración decía «foco amarillo» en los campos de fecha | El foco es **azul** y un campo de texto se ve igual [navegador] | Corrección ya hecha en la iteración; hallazgo Baja registrado, sin corregir |

## Lecciones

1. **Un navegador real antes de arreglar enseña lo que el cliente de pruebas no ve.** La reproducción previa con Playwright (campo vacío, aviso de consola, fecha perdida, ícono tenue) cerró lo que la 14-04 solo había emulado, y de paso mostró el foco azul y el menú lateral a 360 px [doc].
2. **La prueba que emula la regla del navegador** (`valor_que_envia_un_input_date`) cubre un defecto que `client.get` y `client.post` no pueden ver: ningún test del cliente de Django descarta un `value` mal formateado. Las pruebas de edición no enviaban `fecha_entrega`, por eso la suite estuvo en verde con el defecto [doc].
3. **La fila «el diff trae solo estos archivos» debe prever lo que haya en `main` sin desplegar.** El diff de la etiqueta incluyó el equipamiento de Playwright MCP porque estaba en `main` desde la RDA-025. Para la próxima, la fila B1.3 debe decir «y lo que `main` lleve sin desplegar» o se etiqueta un commit anterior (`despliegue.md`, «Etiquetar un commit anterior a la punta») [inferido].
4. **Una guardia por clase evita repetir el error en el próximo campo.** Un widget compartido (`FechaInput`) y una prueba que recorre todo campo `type="date"` dejan el formato en un solo lugar [doc].
5. **Pedir al día 0 la hora del último uso.** Sin ella, «contado después del uso» no se puede comprobar (criterio 8) [doc].

## Pendientes que siguen abiertos (no se resuelven aquí)

| Pendiente | Estado | Dónde queda |
| :-------- | :----- | :---------- |
| **Aparte (D2):** el pedido 1014, con edición registrada y sin fecha [dicho], y los 4 pedidos activos sin fecha (no salen en el tablero semanal): revisión, aviso al dueño y si el dueño debe completarlos | «No informado» la revisión y el aviso; `PENDIENTE_CLIENTE` si hay que completarlos. No se restituye nada con un paso único (D2) | Evidencia, «Aparte (D2)»; registro, sección 3 |
| **Tensión RDA-025 punto 1 («nunca se instala, configura ni usa en PythonAnywhere») frente a los archivos del MCP en el árbol del servidor.** Solo archivos; no consta que se instalara nada [inferido] | Sin decidir: dejarlos, excluirlos del servidor o aclarar la RDA | Evidencia, «Avisos»; registro, sección 3 |
| Hallazgo Baja, sin número AUD: el **foco** de los formularios en modo oscuro es azul, no amarillo | Sin corregir; causa [inferido]; `DESIGN.md` deja el estilo de foco como `PENDIENTE_DESARROLLADOR` | Registro, sección 4 |
| Hallazgo: el **menú lateral fijo a 360 px** comprime el contenido (campo de fecha de unos 35 px) | Sin corregir; ya registrado el 2026-11-28 | Registro, sección 4 |
| Hallazgo: la advertencia de `index.js:738` (acordeón) | Sin corregir; ya registrado el 2026-11-28 | Registro, sección 4 |
| **AUD-02-003**: «hoy» en UTC; incluye `fecha_hoy`, la fecha inicial de `CotizacionForm` y `fecha_sugerida` (confirmado en pantalla: la fecha sugerida salió con el día UTC) | Abierto; lo corrige la 06-01 | Auditoría; registro |
| **AUD-05-027 a AUD-05-031** (ver auditoría) | Abiertos, sin cambios | Auditoría; registro |
| «No informado» del día 0: ventana privada, `Ctrl+F5` en producción, hora del último uso, valor de la fecha sugerida | Se conservan así | Evidencia, «Qué no consta» |
| Renovar la web app antes del 2026-12-13 | Pendiente | Registro, próximo hito |

## Auditoría y decisiones

- **`auditoria-tecnica.md`:** AUD-05-026 (Media) y AUD-05-025 (Baja) pasan a «Corregido y verificado en producción (14-05, 2026-11-28)», con la evidencia (día 0, casos 3, 4, 6 y 7). **No cambia la gravedad.** No hay hallazgo nuevo con número AUD [doc].
- **`decisiones.md`: sin cambios.** D1 a D7 son decisiones de la iteración y no cambian una regla del negocio ni la arquitectura. La tensión con la RDA-025 queda como aviso sin decidir [doc].
- **`_planificacion/README.md`: sin cambios.** Es un documento protegido y el cierre no lo exige.

## Archivos de este cierre

- `_planificacion/10_epicas/epica-14-mantenimiento/iteracion-14-05-fecha-de-entrega-e-icono-de-calendario.md`: Terminada y «Resultado del cierre».
- `../../10_epicas/epica-14-mantenimiento/evidencia-14-mantenimiento/evidencia-14-05.md`: estado, A1, A2, B3.1, desviaciones y «Qué no consta».
- `_planificacion/10_epicas/epica-14-mantenimiento/definicion-epica-14.md`: 14-05 Terminada y próximo hito.
- `_planificacion/00_producto/auditoria-tecnica.md`: AUD-05-025 y AUD-05-026.
- `_planificacion/00_producto/registro-pendientes.md`: iteración activa, próximo hito, secciones 3 y 4 e historial.
- `docs/operacion/despliegue.md`: estado de 3.18 y la fila de la sección 5.
- Esta bitácora (nueva).

## Commit sugerido

`Épica 14 - Iteración 14-05: cierra la iteración, Terminada y verificada en producción (v14.4-fecha-entrega); AUD-05-026 y AUD-05-025 corregidos; próximo hito Épica 05` (172 caracteres)
