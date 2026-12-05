# Bitácora · 06-04 Redacción (2026-12-05)

- **Fecha:** 2026-12-05 (hora de Chile)
- **Agente:** Claude Code (Sonnet 5.5)
- **Estado final:** iteración 06-04 redactada, `Pendiente`. Sin ejecutar.
- **Alcance:** solo documentos. Sin código, pruebas, migraciones, comandos de base de datos, commit ni etiqueta. Nada en producción. No abrí `backups/` ni ejecuté `manage.py`. No creé ninguna RDA. No edité documentos protegidos (`AGENTS.md`, `DESIGN.md`, `README.md`, `_planificacion/README.md`) ni `plan-de-trabajo.md`, `decisiones.md` ni `auditoria-tecnica.md`: sus textos se **proponen** abajo.
- **Precondición:** la 06-02 y la 06-03 están `Terminadas` (2026-12-05).
- **Origen de los datos:** [código], [documento], [consola] (lo medido por el desarrollador: es lo único «medido» que hay; yo no medí nada), [dicho], [inferido] y [cálculo mío], como en la [iteración](../../10_epicas/epica-06-mantencion-respaldos/iteracion-06-04-rediseno-del-modulo-de-base-de-datos.md).
- **Decisiones D1 a D4:** las dijo el desarrollador en el chat el 2026-12-05 y se transcriben tal cual. P1 a P16 son propuesta mía; **solo P11 pide decisión**.

## Qué se hizo

| Archivo | Cambio |
| :------ | :----- |
| `10_epicas/epica-06-mantencion-respaldos/iteracion-06-04-rediseno-del-modulo-de-base-de-datos.md` | Nuevo: iteración redactada, `Pendiente`, con D1 a D4, 7 hallazgos de evidencia (E1 a E7), 16 puntos de diseño, el costo del disco en la petición con su escalera de fallos, 43 pruebas esperadas (B1 a B12, A1 a A18, C1 a C13), despliegue y día 0 sin logs, retroceso por bloque y total, 13 riesgos |
| `10_epicas/epica-06-mantencion-respaldos/definicion-epica-06.md` | Estado y revisión; alcance 4 con lo decidido (D1 a D4); fila de la 06-04 en la tabla; «Para la redacción de 06-04» resuelto y tachado; D4 anotado en la 06-05; criterio de la pantalla |
| `00_producto/registro-pendientes.md` | Fila 06-04 («Pendiente (redactada)»); cabecera y última actualización; la pregunta de duplicados (AUD-04-001), la «última mantención» y el criterio de duplicado pasan a «resueltos o encaminados»; tres filas nuevas en la sección 3; dos propuestas en la sección 4; historial |
| `99_bitacora/epica-06-mantencion-respaldos/bitacora-06-04-redaccion.md` | Nueva (esta) |

**No se tocaron** `plan-de-trabajo.md`, `AGENTS.md`, `decisiones.md` (no se creó la RDA-028), `auditoria-tecnica.md`, `definicion-epica-14.md`, `docs/operacion/`, el código ni las pruebas.

## Qué se verificó (lectura del 2026-12-05)

Todo es **[código]** salvo que diga otra cosa; los números de línea son de hoy (`main`, `4eb0fd6`).

- `dashboard` toma el «último respaldo» con `max(..., key=os.path.getmtime)` sobre todo `*.sql` (`views.py:95-106`); `estadisticas_bd`, igual, y fija «Copia de seguridad exitosa» (`views.py:1448-1463`); `respaldar_bd` lista con `st_mtime` y ordena por esa fecha (`views.py:1275-1292`); el «Estado» de la tabla es un «Disponible» fijo (`respaldar_bd.html:113-118`).
- `historial[count - 30]` es 29 registros atrás (`views.py:1478`); el KPI se rotula «30 días» (`estadisticas_bd.html:53`); con base 0 devuelve 100 % (`views.py:1480-1483`).
- El gráfico toma 6 filas (`views.py:1501`) y la plantilla dice «Últimos 6 registros» (`estadisticas_bd.html:88-89`).
- `obtener_peso_real_bd` divide por `1024 * 1024` (`utils.py:433`): la unidad es MiB, rotulada «MB».
- `respaldar_bd.html:131` dice «últimos 5 archivos»: falso desde la 06-03. Una búsqueda de «últimos 5|5 archivos|cinco respaldos|5 más recientes…» en `pedidos/*.html|py|js` la encuentra solo ahí (más comentarios y mensajes correctos de la 06-03).
- `disco.medir_disco(base_dir, hoy, tope_segundos, base_fija, cuota, reloj, incluir_base)` ya acepta `incluir_base=False` (`disco.py:164-165`); con `True` consulta `information_schema` (`disco.py:184-189`).
- `utils.clasificar_respaldos`, `listar_respaldos`, `momento_del_respaldo`, `fecha_del_respaldo` y `_NOMBRE_DE_RESPALDO` (`utils.py:233-332`); `hay_respaldo_desde` (`mantencion.py:95-110`).
- El evento `respaldo_generado` de la mantención: `usuario=None` y «Origen: mantencion_diaria · Respaldo {nombre} generado» (`mantencion.py:147-148`); el del botón lleva `request.user` (`views.py:1308`); `RegistroEvento.usuario` es `SET_NULL` (`models.py:348`).
- `Pedido` no tiene fecha de creación; `fecha_solicitud` (`models.py:57`) está excluida de `PedidoForm` (`forms.py:102`); `PedidoAdmin` no la marca de solo lectura (`admin.py:15-21`).
- `duplicar_pedido` copia cliente e ítems (`views.py:552-566`); `convertir_a_pedido` bloquea la cotización (`views.py:1044-1048`).
- `LocMemCache` configurada como `default` (`settings.py:283-286`); `TIME_ZONE = 'America/Santiago'` (`settings.py:243`).
- `generar_respaldo_bd` solo POST (`views.py:1301`); `test_mutaciones_post.py:124-130` fija que la plantilla no recarga y que generar es un formulario con CSRF.
- Las pruebas que hoy tocan `estadisticas_bd` verifican acceso y que no escriba (`test_acceso.py`, `test_fechas_locales.py:196`, `test_mantencion.py:406`, `test_eventos_negocio.py:235`); **ninguna fija su contenido** [grep]. Los `lista_puntos` y `crecimiento_pct` de `test_dinero.py` y `test_fechas_locales.py:103-111` son de `estadisticas_pedidos`, no de esta pantalla.
- [documento] RDA-007, RDA-008, RDA-009 (con sus actualizaciones), RDA-026 (con la del 2026-12-05) y RDA-027 (con su nota); AUD-03-003 y AUD-04-001 (texto completo); AUD-02-024, AUD-01-014; el registro (filas 06-04, secciones 3 y 4, historial); la iteración 06-03 entera; `evidencia-06-03` (A a F); `mantencion-diaria.md` (líneas 107, 119 y 178); `definicion-epica-06.md`; `DESIGN.md` (secciones 2, 4, 5, 8, 9 y 10).

## Qué no pude ver ni verificar

- **El estado de la 04-01 en producción.** Los documentos dicen `Terminada · verificada en producción el 2026-11-18` con `v4.1-mutaciones-post` y «día 0 dicho por el desarrollador». En el **código** confirmé lo que importa a esta iteración: `generar_respaldo_bd` es solo POST y la plantilla ya no recarga. No ejecuté `git` ni vi las etiquetas ni el servidor.
- **`backups/` del servidor y de la réplica** (prohibido). Los tamaños y fechas de respaldos de la iteración salen de documentos.
- **Producción:** cuánto tarda **la petición** de la pantalla (nunca se midió); cuántos superusuarios hay; cuántos duplicados existen; si `fecha_solicitud` se editó alguna vez desde el admin; la fecha de carga de la réplica («No informado» en la 05-00).
- **Las cabeceras que emite producción** (`nosniff`, HSTS): el registro dice que el 2026-11-27 no constaban HSTS ni `X-Frame-Options`.
- **Archivos que no leí enteros:** `plan-de-trabajo.md` (solo las líneas 501 a 541); `iteracion-06-02` (solo el encabezado: lo que uso de ella viene de RDA-026 y del registro); `evidencia-06-02`, `bitacora-06-02-*`, `bitacora-06-03-fase-1`, `bitacora-06-03-fase-2` y `bitacora-06-03-cierre` (solo lo que citan el registro y la iteración 06-03); `despliegue.md`, `pruebas.md`, `retroceso.md` y `respaldo.md` (solo encabezados y líneas sueltas); `DESIGN.md` secciones 1, 3, 6 y 7.
- **Si el desarrollador aplicó los textos propuestos por la 06-03:** vi que `AGENTS.md`, sección 4, sigue diciendo «512 MiB de disco compartidos entre archivos y MySQL» y que `plan-de-trabajo.md` 6.3 sigue pidiendo «Reducir la retención» y «registro de evento cuando se cruce un umbral». **No constan aplicados.**
- **Los helpers de pruebas** (`factorias.py`, `ayudas.py`): sé por otras pruebas que existen `ayudas.congelar_hora`, `ayudas.cerrar_respuesta` y `factorias.crear_evento`; no leí sus firmas.
- **Las alternativas que el desarrollador descartó** en D1 a D4: no las conozco; la iteración no lleva opciones tachadas.
- **El contraste de lo que hoy hay en la pantalla.** No lo medí; la ejecución debe calcularlo.

## Contradicciones y avisos

1. **La 06-03 dejó un texto falso en pantalla.** «Se conservan automáticamente los últimos 5 archivos» (`respaldar_bd.html:131`). Su criterio de aceptación buscaba otra frase («solo los 5 más recientes»). Se corrige en el bloque C. **Aviso para el cierre de la 06-03:** esa casilla se marcó con una búsqueda incompleta.
2. **D3 frente a AUD-02-024.** El patrón literal `respaldo_dd-mm-aaaa_HH-MM-SS.sql` deja fuera a `emergencia_…`, que es precisamente la copia sin enlace de descarga que describe AUD-02-024. **Pide decisión (P11).** Mi recomendación es ampliar el patrón (mismo rigor, mismas dos guardas); si no, el hallazgo sigue abierto y la 06-04 solo lo «complementa».
3. **Regla 8.10 y la medición del disco dentro de una petición.** La 06-03 (aviso 5) dejó dicho que la 06-04 «debe medirla y justificarla». La justificación está en la iteración: lectura con tope, solo superusuario, no periódica, y 0,047 a 0,363 s medidos **en consola**. **Lo que no hay es el tiempo dentro de la petición**: se mide el día 0 y el umbral lo fija el desarrollador. Texto propuesto para `AGENTS.md` abajo.
4. **RDA-007 y D1.** Tres bloques en un despliegue es una excepción a «un despliegue, un propósito». Está declarada en la iteración; propongo escribirla en una RDA (abajo).
5. **Descarga sin rastro.** D3 pide «GET que no escribe» y RDA-008 cierra el inventario de eventos: no quedará registro de quién descargó un volcado (los logs de PythonAnywhere no son prueba, RDA-026). La línea `INFO` es complementaria. Si algún día importa, un evento nuevo es una migración Clase 1 y estimar de nuevo el crecimiento. **No lo hago ni lo propongo como parte de la 06-04.**
6. **El patrón de nombre de la 06-03 no basta para entregar archivos.** `_NOMBRE_DE_RESPALDO` usa `\d` y `$`: en textos, `\d` acepta dígitos de otros alfabetos y `$` acepta un salto de línea final [inferido de cómo funciona `re`, no lo ejecuté; la prueba C6 lo confirma al fallar]. Para rotar es inocuo, y por eso no es un defecto de la 06-03. Para entregar un archivo no alcanza: la iteración exige `fullmatch`, `re.ASCII` **y** que el nombre esté en el listado real. Tocar ese patrón es tocar código ya desplegado: lo anoto como riesgo R12.
7. **«Último respaldo» hoy miente por diseño** (fecha de modificación, `emergencia_`, vacíos, texto fijo «exitosa») y contradice a la rotación y a la marca del corte, que usan el nombre. **No hay evidencia de que haya ocurrido en producción.**
8. **El crecimiento «30 registros atrás» es 29.** Y se rotula «30 días» aunque las filas no siempre son días (cobertura del 47 % antes de la 06-01 [documento: AUD-03-003]).
9. **La unidad de `tamano_mb` es MiB.** El modelo dice «Megabytes» en su `help_text`; corregirlo es una migración Clase 1, fuera de alcance. La pantalla rotulará MiB.
10. **El crecimiento mensual del disco no se puede mostrar** (aviso 15 de la 06-03): `backups/` y `media/` no tienen historial y D2 de la 06-03 prohíbe tabla o evento. El alcance de la épica decía «crecimiento mensual»: aplica a la base, que sí tiene `HistorialBD`. Lo más cercano para el disco es el tamaño de cada respaldo en la lista.
11. **La alerta de 16 días y los meses de 31 días.** Entre el 15 y el 1 siguiente hay 17 días en enero, marzo, mayo, julio, agosto, octubre y diciembre [cálculo mío]; la mañana del día 1, antes de la primera visita al panel, la alerta saldría encendida sin que nada haya fallado. Mantuve el 16 que se pidió y agregué la línea del corte vigente. **Si prefieres 17, es un cambio de una constante.**
12. **«Origen = usuario nulo».** Sirve, con dos límites que quedan escritos y probados: «Mantención diaria» incluye la orden manual y `--forzar-respaldo` (el evento es el mismo), y un usuario borrado deja el evento con usuario nulo (`SET_NULL`).
13. **Lo que la fila de `HistorialBD` no prueba.** Prueba que la mantención **empezó** (el paso `metricas` es el primero), no que la purga y el respaldo terminaron bien. El respaldo se vigila con la alerta de 16 días; **la purga no tiene ninguna señal en pantalla** (propuesta abajo y en el registro).
14. **`Pedido` no tiene fecha de creación.** Uso `fecha_solicitud` (no está en el formulario). Solo el admin podría haberla editado, y tuvo 0 peticiones. Los duplicados que el cliente ya borró (como el 917 del 2026-10-27) **no aparecen**: el conteo es un piso, y la salida lo dice.
15. **D2 y los pedidos sin ítems.** «Mismos ítems» se cumple trivialmente entre dos pedidos sin ítems. Los cuento (D2 literal) pero los separo en el desglose. Lo mismo con «mismo resumen» y «mismo valor»: no cambian el conteo, ayudan a separar lo claro de lo dudoso.
16. **Toco el panel (P2) y `_NOMBRE_DE_RESPALDO`**, dos cosas que D1 no nombra. Las dos se pueden quitar sin afectar el resto (P2) o son necesarias para D3 (el patrón).
17. **La base fija envejece con este despliegue.** La 06-03 dejó anotado que la efectiva subió 1,4 MiB en horas; el día 0 la recalibra si pasa de 2 MiB.
18. **Pendientes abiertos de la 06-03** (visita automática del 2026-12-15, `mysql.W002`, base fija): no los resuelve esta iteración, pero **si la 06-04 ya está desplegada el 12-15, la pantalla da la evidencia sin logs** (fila de `HistorialBD` y respaldo con origen «Mantención diaria»).
19. **Textos no tocados por ser de otras épicas:** `restaurar_bd.html` y la lista de «Emergencia» siguen como están.

## Propuestas de texto (los documentos no se editaron; los edita el desarrollador)

### `plan-de-trabajo.md`

**Agregar después de 6.3, antes de «6.4. Modularización del módulo de vistas»:**

> ### 6.3 bis. Rediseño del módulo de base de datos (Épica 06, iteración 06-04)
>
> **El problema.** La pantalla de estadísticas muestra seis filas sueltas y un crecimiento calculado «30 registros atrás»; el «último respaldo» se toma de la fecha de modificación del archivo y se rotula «exitoso» sin comprobar nada; no hay forma de ver desde la aplicación el uso del disco ni si la mantención corrió; y para bajar un respaldo que ya existe hay que generar otro o entrar a PythonAnywhere.
>
> **Trabajo a realizar:**
>
> - **Mostrar el disco** con la función de solo lectura de 6.3 (uso frente a 512 MiB, nivel, aviso de que solo vale en producción).
> - **Mostrar el último respaldo por la fecha de su nombre**, con alerta si pasan más de 16 días, y la última mantención y los días sin fila desde `HistorialBD`.
> - **Mostrar la base mes a mes**, en MiB, sin librerías nuevas.
> - **Una orden de solo lectura** que cuente los pedidos duplicados históricos (mismo cliente, mismos ítems, hasta 60 s de diferencia). No borra nada.
> - **Listar los respaldos con su origen y su lugar en la rotación, y permitir descargar los reconocidos** (solo superusuario, nombre validado, sin escribir).
>
> **Un solo despliegue** para los tres trabajos, por decisión del desarrollador (excepción declarada a RDA-007).

**Recordatorio de lo que la 06-03 propuso para 6.3** (bitácora [bitacora-06-03-redaccion](bitacora-06-03-redaccion.md), «Propuestas de texto»): hoy 6.3 sigue diciendo «Reducir la retención de volcados en servidor» y «registro de evento cuando se cruce un umbral»; ninguna de las dos cosas es lo decidido (RDA-027). Si ya la aplicaste, ignora este párrafo.

### `AGENTS.md` (documento protegido: propuesta según la sección 2)

1. **Sección 8, regla 8.10** («Un worker, peticiones en serie»). **Texto actual:** «Ningún servicio externo de terceros en tiempo de ejecución del servidor: la lista blanca de PythonAnywhere lo impide.» **Agregar antes de esa frase:** «Una **lectura de solo lectura con tope de tiempo**, visible solo para un superusuario y que no se repite por sí sola (la medición del disco en la pantalla de la base de datos, RDA-028) no cuenta como operación lenta; su tiempo dentro de la petición se mide en el día 0 de la iteración que la agrega.» **Por qué:** sin esa frase, la regla prohíbe literalmente algo que la 06-04 hace con una justificación medida; mejor que la excepción quede escrita. **Si no se hace:** cada lectura nueva obliga a argumentar contra la regla.
2. **Sección 4, «Hosting»** (línea de PythonAnywhere). **Texto actual:** «512 MiB de disco compartidos entre archivos y MySQL». **Propuesta:** «512 MiB de disco para los archivos de la cuenta (la base MySQL no cuenta contra la cuota: medido el 2026-12-05, RDA-027)». **Por qué:** V1 se resolvió dos veces; el texto actual sigue diciendo lo contrario. (La 06-03 ya propuso esto en su bitácora de la fase 2; **no consta aplicado**.)
3. **Sección 5, «Comandos».** Agregar, bajo «Revisión de configuración»: `python manage.py medir_disco` (uso del disco, solo lectura) y `python manage.py contar_duplicados` (pedidos duplicados históricos, solo lectura; `--ids` lista los números). **Por qué:** `medir_disco` ya existe y no está en la lista; la orden nueva tampoco lo estará.
4. **Sección 8, regla 8.5 (opcional).** Agregar al final: «Una vista que solo **entrega un archivo ya existente** (descarga de un respaldo) lee y no escribe: responde GET, es solo para superusuario y valida el nombre contra el listado real.» **Por qué:** la regla dice que las acciones que «ejecutan procesos» son POST; una descarga no ejecuta nada, pero conviene que no quede a interpretación.

### `auditoria-tecnica.md` (notas para cuando se cierre la ejecución, no antes)

- **AUD-03-003:** «Resuelto en 06-04» (pantalla con disco, último respaldo por nombre, última mantención, crecimiento mensual y gráfico mensual), con la evidencia del día 0.
- **AUD-04-001:** nota fechada: «La consulta de duplicados históricos (06-04) entregó N grupos y S sobrantes; es un piso (los ya borrados no se ven). Siguen abiertos el indicador de carga (08-07) y la decisión sobre lo encontrado». **El estado sigue Abierto.**
- **AUD-02-024:** si P11 = sí, «Resuelto en 06-04 (enlace de descarga; la copia fuera del servidor sigue en la Épica 14)»; si no, nota «sin cambios».

### `definicion-epica-14.md` (propuestas, sin iteración)

- **Una señal de que la purga corrió** (por ejemplo, la antigüedad del evento más viejo de `RegistroEvento` frente a la retención): barata (una consulta con índice por `momento`), pero es una decisión de qué se vigila. Está en el registro (sección 4).
- **Un evento «respaldo descargado»:** exige migración Clase 1 y RDA-008; solo si el desarrollador necesita saber quién bajó qué.

## RDA propuesta (no creada)

**RDA-028 · Módulo de base de datos: lectura del disco en la petición, descarga de respaldos por GET y un solo despliegue**

- **Fecha propuesta:** 2026-12-05. **Estado propuesto:** Aceptada (decisiones D1 a D4 del desarrollador, dichas en el chat el 2026-12-05).
- **Relacionadas:** RDA-007 (se declara una excepción), RDA-002, RDA-008 (no cambia), RDA-026, RDA-027, RDA-021.
- **Contexto:** la 06-04 junta tres bloques de solo lectura en un despliegue, mide el disco dentro de la petición de la pantalla y entrega volcados por GET.
- **Decisión:** (1) tres bloques, un despliegue y una etiqueta, con un commit por bloque; (2) la pantalla de estadísticas llama a `medir_disco` (lectura con tope de 2,0 s) y no declara nivel si la medición queda incompleta; (3) la descarga es un GET solo para superusuario, con el nombre validado contra el patrón y contra el listado real, sin escribir en la base ni en el disco; (4) los duplicados históricos se cuentan con una orden de solo lectura y no se borra nada sin confirmación del cliente.
- **Alternativas:** un despliegue por bloque (descartada por D1); la medición en una orden aparte sin pantalla (descartada: la 06-03 la entregó para que la 06-04 la mostrara); descarga por POST con evento (descartada por D3 y por RDA-008).
- **Consecuencias:** se gana ver y bajar lo que hay sin generar otro respaldo; se pierde la separación de un retroceso por bloque (es un despliegue nuevo) y no queda rastro de quién descargó.

## Pendiente

- Que el desarrollador **confirme P1 a P16** (**decida P11**).
- Que fije, tras el día 0, el **umbral de tiempo** de la pantalla (propuesta: 1,0 s) (`PENDIENTE_DESARROLLADOR`).
- Que decida si la **RDA-028** se escribe, y aplique los textos de `plan-de-trabajo.md` y `AGENTS.md` que quiera.
- Que confirme si aplicó los textos de la 06-03 (`AGENTS.md` sección 4; plan 6.3).
- **Para la ejecución** (no se hace aquí): las pruebas B, A y C; el ensayo de la orden de duplicados en la réplica; las cifras de producción de solo lectura (número de superusuarios, cronometrar `contar_duplicados`).
- Cerrar la casilla del texto viejo de la 06-03 (aviso 1) cuando se corrija en la 06-04.

## Commits sugeridos

**Para esta redacción** (una línea, máximo 200 caracteres):

`Épica 6 - Iteración 06-04: redacta el rediseño del módulo de base de datos (pantalla, duplicados históricos y descarga de respaldos); solo documentos, queda Pendiente.`

**Para la ejecución, un commit por bloque (D1; propuestos, los hace el desarrollador):**

- `Épica 6 - Iteración 06-04: agrega la orden contar_duplicados, de solo lectura, con su lógica y sus pruebas (bloque B).`
- `Épica 6 - Iteración 06-04: rediseña las estadísticas de la base con disco, último respaldo, mantención y crecimiento mensual (bloque A).`
- `Épica 6 - Iteración 06-04: lista los respaldos con origen y rotación y agrega la descarga solo para superusuario (bloque C).`

---

## Alineación (2026-12-05)

- **Alcance:** solo documentos. Sin código, pruebas, migraciones ni `manage.py`; no abrí `backups/`; sin commit. No edité `AGENTS.md`, `plan-de-trabajo.md` ni `DESIGN.md`. **Lo de arriba no se reescribe** (las bitácoras no se editan después de entregadas): esta sección dice qué quedó superado.
- **Decisiones del desarrollador (dichas en el chat, 2026-12-05):** **D5** = P11 ampliar (la descarga también sirve `emergencia_`); **D6** = la RDA-028 se escribe como `Aceptada`; **D7** = ejecución en tres tandas (orden B, A, C), un commit por bloque, un solo despliegue y una sola etiqueta; el umbral de tiempo de la medición en la petición queda abierto hasta el día 0 (propuesta 1,0 s, tras cinco aperturas con la pestaña Red).

### Qué cambió

| Archivo | Cambio |
| :------ | :----- |
| `10_epicas/…/iteracion-06-04-rediseno-del-modulo-de-base-de-datos.md` | D5 a D7 registradas; P10 y P11 reescritos (patrón `(respaldo\|emergencia)_…`, segunda guarda con los `emergencia_`, patrón de descarga aparte del de la rotación); P8 y P9 con el caso `emergencia_`; **pruebas: 43 → 48** (C14 a C18 nuevas; C7 y C11 precisadas, ninguna quitada); aviso 2 pasa de «pide decisión» a «decidido»; hallazgos, criterios, pasos (tres tandas) y día 0 ajustados. Estado: `Pendiente`, decisiones cerradas salvo el umbral del día 0 |
| `00_producto/decisiones.md` | **RDA-028 creada (`Aceptada`, 2026-12-05)**, fila en el índice y una «Actualización» breve en la RDA-007 que remite a ella (regla 5.2: las actualizaciones van al final de la RDA) |
| `00_producto/auditoria-tecnica.md` | **AUD-02-019: `Resuelto en 06-03 (v6.3-gestion-disco, 2026-12-05)`** con enlace a la evidencia y su salvedad; **AUD-02-024: sigue `Abierto`**, con nota de que la 06-04 agrega el enlace del `emergencia_`; sección de notas nueva al final |
| `00_producto/registro-pendientes.md` | Estado, entrada de alineación, fila 06-04, P11 resuelto, umbral con D7, textos y RDA, historial |
| `10_epicas/…/definicion-epica-06.md` | Estado, última revisión, alcance 4 (D5), «Para la redacción de 06-04» (P11 resuelto) y fila 06-04 |

### Qué se verificó en esta tanda (lectura del 2026-12-05)

- **[código] `listar_respaldos` ya entrega los `emergencia_`.** Devuelve todos los archivos regulares de `backups/`, sin filtrar por nombre (`utils.py:317-332`). Lo que los deja fuera de la rotación es `clasificar_respaldos`, que solo reconoce `respaldo_…` y pone el resto en `ignorados` (`utils.py:283-314`). **Esto corrige la premisa del encargo** («`listar_respaldos` no los entrega hoy»): la segunda guarda ya los incluye sin tocar esa función. Lo que sí hay que agregar es un patrón de descarga aparte de `_NOMBRE_DE_RESPALDO` (que no debe pasar a reconocer `emergencia_`, porque la rotación cambiaría). Las pruebas C14 y C18 fijan que `listar_respaldos` los entrega, para que un cambio futuro no rompa la guarda.
- **[código] El respaldo de emergencia no deja evento `respaldo_generado`:** `restaurar_bd` llama a `generar_respaldo_mysql(prefijo='emergencia')` sin `registrar_evento` (`views.py:1375-1380`); el evento que deja la restauración es `restauracion_ejecutada` (`views.py:1405`). Por eso su «origen» en la lista sale del prefijo («Previo a una restauración»), no de la consulta de eventos.
- **[código] La pantalla de respaldos ya marca «Emergencia»** (`views.py:1288`, `respaldar_bd.html:102-104`; prueba `test_restauracion_endurecida.py:330-337`); D5 le suma el enlace.
- **[documento]** RDA-007 y RDA-027 completas; AUD-02-019 y AUD-02-024 (fila y notas); `evidencia-06-03` (D) para el cierre de AUD-02-019.

### Qué quedó superado en el texto de arriba

- «**Solo P11 pide decisión**» y el aviso 2 («Pide decisión (P11)»): **decidido por D5**.
- «**43 pruebas**»: ahora **48**.
- «**RDA-028 propuesta, no creada**» y la sección «RDA propuesta (no creada)»: **la RDA-028 está escrita y `Aceptada`** (con ajustes a D5 y al texto de la regla 8.10). Los textos de abajo para `AGENTS.md` y `plan-de-trabajo.md` siguen siendo **propuestas** que aplica el desarrollador.
- En «Pendiente»: «confirmar P1 a P16 (decida P11)» queda en «confirmar P1 a P16» (P11 cerrado), y «decida si la RDA-028 se escribe» queda cerrado por D6.
- La propuesta de `AGENTS.md`, punto 4 (regla 8.5), dice «descarga de un respaldo»: ahora también cubre el de emergencia (ver abajo).
- «Commits sugeridos» para la ejecución: siguen valiendo (un commit por bloque, D7). El del bloque C dice «agrega la descarga solo para superusuario»; puedes añadir «y del respaldo de emergencia» si te cabe.

### Cambios pendientes en `AGENTS.md` y `plan-de-trabajo.md` (los hace el desarrollador)

**`AGENTS.md`** (documento protegido; propuesta según su sección 2):

1. **Sección 8, regla 8.10.** Agregar, antes de «Ningún servicio externo de terceros en tiempo de ejecución del servidor…»: «Una **lectura de solo lectura con tope de tiempo**, visible solo para un superusuario y que no se repite por sí sola (la medición del disco en la pantalla de la base de datos, RDA-028) no cuenta como operación lenta; su tiempo dentro de la petición se mide en el día 0 de la iteración que la agrega.» **Por qué:** es el texto de la RDA-028 (punto 3); mientras no esté en `AGENTS.md`, la regla dice literalmente lo contrario. **Si no se hace:** la RDA-028 y el documento se contradicen y `AGENTS.md`, sección 11, manda detenerse.
2. **Sección 4, «Hosting».** Cambiar «512 MiB de disco compartidos entre archivos y MySQL» por «512 MiB de disco para los archivos de la cuenta (la base MySQL no cuenta contra la cuota: medido el 2026-12-05, RDA-027)». **Sigue sin constar aplicado** (viene de la 06-03).
3. **Sección 5, «Comandos».** Agregar `python manage.py medir_disco` (uso del disco, solo lectura) y `python manage.py contar_duplicados` (pedidos duplicados históricos, solo lectura; `--ids` lista los números). Esta última existirá cuando se ejecute el bloque B; conviene agregarla en esa tanda.
4. **Sección 8, regla 8.5 (opcional).** Agregar al final: «Una vista que solo **entrega un archivo ya existente** (la descarga de un respaldo o del respaldo de emergencia) lee y no escribe: responde GET, es solo para superusuario y valida el nombre contra el listado real.»

**`plan-de-trabajo.md`:**

1. **Agregar el apartado 6.3 bis** (texto en «Propuestas de texto» de arriba). Un ajuste a D5: en el cuarto punto, «permitir descargar los reconocidos» pasa a «permitir descargar los respaldos y el respaldo de emergencia».
2. **Corregir el 6.3** («Reducir la retención de volcados…» y «registro de evento cuando se cruce un umbral»): sigue **sin constar aplicado** (viene de la 06-03; texto en `bitacora-06-03-redaccion.md`).

### Avisos de esta tanda

1. **La premisa sobre `listar_respaldos` era inexacta** (arriba). Lo digo para que no se escriba código para algo que ya funciona.
2. **AUD-02-019 se marcó `Resuelto en 06-03` con evidencia resumida:** el día 0 informó el resultado de las rotaciones, **no** las listas de `ls -l backups/` ni si coincidieron palabra por palabra con la vista previa (lo dice la evidencia). La salvedad (clics repetidos, copia fuera del servidor) quedó escrita. Si prefieres esperar la rotación automática del 2026-12-15, se revierte el estado.
3. **AUD-02-024 no se cierra:** el enlace de descarga cubre una parte del hallazgo («sin enlace de descarga»); sigue el mismo disco y la rotación puede reemplazar el de emergencia por otro (solo se conserva el último).
4. **La RDA-028 punto 3 funciona como referencia hasta que apliques la regla 8.10.** Está dicho en la RDA.
5. **Nueva superficie de datos personales:** el respaldo de emergencia lleva los mismos datos que cualquier volcado (RDA-002). No suma un riesgo nuevo respecto de los demás, pero **hoy nadie lo puede bajar sin entrar a Files**; D5 lo hace accesible a cualquier superusuario. Quedó en la RDA-028 («Consecuencias»).
6. **Toqué la RDA-007** con una «Actualización» de dos líneas que remite a la RDA-028. No me lo pediste; la regla 5.2 de `_planificacion/README.md` lo pide (la RDA aceptada no se contradice sin dejar rastro). Si prefieres que no esté, se quita.
7. **Qué no pude ver:** producción (cuántos superusuarios hay, cuánto tarda la petición, si existe un `emergencia_` hoy en el servidor); `backups/`; el texto actual de `plan-de-trabajo.md` fuera de las líneas 501 a 541; los archivos que enumeré como no leídos en «Qué no pude ver ni verificar» de arriba siguen sin leerse.

### Commit sugerido para esta alineación (una línea, ≤ 200 caracteres)

`Épica 6 - Iteración 06-04: alinea la 06-04 con D5 a D7 (descarga también de emergencia_, RDA-028 Aceptada, tres tandas) y marca AUD-02-019 resuelta; solo documentos.`
