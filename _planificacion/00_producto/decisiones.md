# Registro de Decisiones Arquitectónicas (RDA)

Consolidado de las decisiones técnicas del proyecto. Formato y reglas en `_planificacion/README.md` (secciones 5.2 y 6.4).

Las RDA-002 a RDA-010 registran las nueve decisiones D1 a D9 que el plan de trabajo tomó antes de redactarse (`plan-de-trabajo.md`, sección 1.2). Se fechan el día en que se registraron aquí.

| RDA | Título | Estado |
| :-- | :----- | :----- |
| RDA-001 | Monolito Django con MySQL como arquitectura base | Aceptada |
| RDA-002 | Réplica local con volcado real de producción como entorno de pruebas (D1) | Aceptada |
| RDA-003 | Cambios de esquema autorizados: solo Clase 1 y Clase 2 (D2) | Aceptada |
| RDA-004 | PythonAnywhere en plan gratuito, con tarea diaria heredada (D3) | Aceptada |
| RDA-005 | Observabilidad local en tablas propias de MySQL con respaldo a salida estándar (D4) | Reemplazada en parte por RDA-013 |
| RDA-006 | Pruebas automatizadas contra MySQL en Docker idéntico a producción (D5) | Aceptada |
| RDA-007 | Rama única `main` con etiqueta anotada antes de cada despliegue (D6) | Aceptada |
| RDA-008 | Registro de eventos limitado a errores y eventos de negocio críticos (D7) | Aceptada; ampliada por RDA-030 (17 eventos) |
| RDA-009 | Una sola orden de gestión de mantención diaria (D8) | Aceptada; reemplazada en parte por RDA-026 (dónde se registra la ejecución) |
| RDA-010 | Tailwind CSS v3 compilado localmente con pnpm (D9) | Aceptada |
| RDA-011 | Épicas numeradas igual que las fases del plan | Reemplazada por RDA-014 |
| RDA-012 | Procedimientos operativos en `docs/operacion/` | Aceptada |
| RDA-013 | Errores en el registro del servidor con `logging`; eventos de negocio en MySQL | Aceptada |
| RDA-014 | Épicas numeradas según su orden de ejecución, de 00 a 14 | Aceptada; reemplazada en parte por RDA-022 (contenido de la Épica 14) y enmendada por RDA-032 (la Épica 15 va entre la 08 y la 09) |
| RDA-015 | Vistas delgadas con servicios y selectores; sin patrón repositorio sobre el ORM | Aceptada |
| RDA-016 | Interfaz renderizada en el servidor con plantillas de Django; sin migración a React | Aceptada |
| RDA-017 | Dos roles sobre la tabla nativa de usuarios y borrado físico con doble confirmación | Aceptada; enmendada en parte por RDA-030 (permisos del operador) |
| RDA-018 | Proyección de pedidos con la biblioteca estándar de Python; sin aprendizaje automático | Aceptada |
| RDA-019 | Se retira `@transaccion_segura`; los errores de vista los maneja Django y la atomicidad se declara donde se escribe | Aceptada |
| RDA-020 | Sanitización del HTML enriquecido con `nh3`, al guardar y al mostrar | Aceptada |
| RDA-021 | Sin esperas de 3, 5 ni 7 días: cada despliegue se valida con el día 0 y el plan de retroceso | Aceptada |
| RDA-022 | Las fallas se corrigen según su gravedad, y la Épica 14 pasa a ser «Mantenimiento», sin AWS | Aceptada |
| RDA-023 | Lista de clientes: arreglo mínimo en la Épica 14, funciones reales y teléfonos internacionales en la Épica 10 ampliada | Aceptada |
| RDA-024 | La Épica 14 pasa a ser «Mantenimiento: errores y mejoras puntuales» | Aceptada; enmienda a RDA-022 (solo el alcance de la Épica 14) |
| RDA-025 | Playwright MCP solo en desarrollo local, contra una base inventada y nunca contra producción | Aceptada |
| RDA-026 | La mantención diaria corre en la primera visita del día al panel: excepción a las reglas 5 y 8.10 de `AGENTS.md` | Aceptada; actualizada el 2026-12-05 (la prueba de que corrió es la fila de `HistorialBD` del día; los logs de PythonAnywhere no son prueba fiable) |
| RDA-027 | Respaldos en el servidor: rotación en dos cajones y medición del disco de solo lectura | Aceptada |
| RDA-028 | Módulo de base de datos (06-04): tres bloques en un despliegue, lectura del disco en la petición y descarga de respaldos por GET | Aceptada; excepción puntual a RDA-007 |
| RDA-029 | Política de neto, IVA y bruto: el catálogo guarda el neto, la cotización es neta y el pedido nace bruto | Aceptada; revierte la D1 A de la 14-02 y la respuesta a del 2026-11-18; puntos 8 y 9 abiertos |
| RDA-030 | Permisos del operador: matriz por área, validación en el servidor y evento de cambio de precio | Aceptada; enmienda RDA-017 y RDA-008; punto 7 resuelto el 2027-01-01 |
| RDA-031 | Cotizador por medidas en el módulo de cotizaciones: descuento global en vez de escala de precios, columnas nulas y Épica 10 ampliada | Aceptada; segunda excepción a «sin tocar modelos» (solo Clase 2); amplía la Épica 10 (iteración 10-03) |
| RDA-032 | La Épica 15 «Diseño visual» se ejecuta entre la 08 y la 09 y recibe la zona «Por Agendar» | Aceptada; enmienda a RDA-014 (solo el orden de ejecución) |
| RDA-033 | Librerías JavaScript autoalojadas con pnpm y cargadas por página; se retira SweetAlert2 y no se agregan otras | Aceptada; cierra la evaluación que pedía RDA-016 |
| RDA-034 | Política de contenido estricta sin código en línea | Aceptada; decisiones D1 a D12 de la 08-08 |
| RDA-035 | Candado de precio en la pantalla y aviso de descuento sobre el 15 % en pedidos | Aceptada; decisiones D1 a D11 de la 08-10. Excepción temporal: restringe solo en la interfaz hasta la 09-01 |

---

## RDA-001 · Monolito Django con MySQL como arquitectura base

- **Fecha:** 2026-10-19
- **Estado:** Aceptada

**Contexto:** la aplicación ya está en producción como un monolito Django 6.0.1 sobre Python 3.13 y MySQL 8.0, con una sola aplicación (`pedidos`) y datos reales. El plan de trabajo es de mejora, no de reescritura.
**Decisión:** se mantiene el monolito con el patrón Modelo-Vista-Plantilla, plantillas renderizadas en el servidor, autenticación nativa de Django y MySQL 8.0. La reorganización interna (vistas por dominio, capa de servicios) ocurre dentro de la misma aplicación.
**Alternativas consideradas:** separar una API y un frontend independiente (descartado: duplica el despliegue en un plan con un solo worker y no resuelve ningún hallazgo); cambiar a PostgreSQL (descartado: migrar datos reales es un riesgo sin beneficio para los hallazgos actuales).
**Consecuencias:** el código depende de particularidades de MySQL (zonas horarias, `information_schema`, `mysqldump`), por lo que las pruebas deben correr contra MySQL (RDA-006).

## RDA-002 · Réplica local con volcado real de producción como entorno de pruebas (D1)

- **Fecha:** 2026-10-19
- **Estado:** Aceptada

**Contexto:** varios defectos solo se manifiestan con historia acumulada (métricas duplicadas, saldos, estados financieros). Unos datos de prueba sintéticos no los reproducen.
**Decisión:** el entorno local se alimenta con un volcado real de producción restaurado en el MySQL local, y todo cambio de esquema se ensaya primero contra esa réplica.
**Alternativas consideradas:** datos sintéticos (descartado por baja fidelidad); entorno de preproducción en el servidor (descartado: el plan gratuito no lo permite y comparte el mismo disco).
**Consecuencias:** la máquina del desarrollador guarda datos personales de clientes reales: exige disco cifrado, ningún volcado en el repositorio ni en carpetas sincronizadas sin cifrar, y que los agentes no lean los volcados.

**Actualización 2026-10-21:** el cifrado obligatorio se cumple en D: (BitLocker al 100 %), donde están el repositorio, la carpeta de respaldos y el disco de Docker Desktop con la réplica (iteración 00-03). C: queda sin cifrar por decisión informada del desarrollador. El riesgo residual son restos de respaldos antiguos en C:; el desarrollador revisó y no encontró ninguno.

## RDA-003 · Cambios de esquema autorizados: solo Clase 1 y Clase 2 (D2)

- **Fecha:** 2026-10-19
- **Estado:** Aceptada

**Contexto:** cada migración sobre datos reales es un riesgo; algunas mejoras (unificar `estado_pago`) exigirían cambios destructivos.
**Decisión:** se autorizan cambios de Clase 1 (metadatos, sin alteración de tabla) y de Clase 2 (aditivos: índices, tablas nuevas, columnas que admiten nulo), con respaldo previo. La Clase 3 (renombrar, eliminar, cambiar tipo, imponer obligatoriedad) está prohibida. La clase se determina mirando el SQL de `sqlmigrate`, no la intención del cambio.
**Alternativas consideradas:** permitir Clase 3 con respaldo (descartado: el riesgo de pérdida no se justifica con el beneficio).
**Consecuencias:** la doble fuente de verdad de `estado_pago` queda como deuda conocida y diferida; mientras tanto, se mantiene sincronizada.

## RDA-004 · PythonAnywhere en plan gratuito, con tarea diaria heredada (D3)

- **Fecha:** 2026-10-19
- **Estado:** Aceptada

**Contexto:** la aplicación ya está publicada en el plan gratuito.
**Decisión:** se mantiene el plan gratuito y se diseña todo dentro de sus límites: 512 MiB de disco compartido, un worker de un núcleo, una tarea programada diaria, 100 segundos de CPU diarios para consolas y tareas, salida a lista blanca, hibernación y expiración por inactividad.
**Alternativas consideradas:** plan de pago (diferido; la sección 7.6 del plan define las señales que justificarían evaluarlo).
**Consecuencias:** sin servicios externos de monitoreo, sin entorno de preproducción y con arranque en frío inevitable.

**Actualización 2026-10-20:** medido en 00-01, la tarea programada diaria del plan está disponible, pero la cuenta no tiene ninguna creada (el formulario para crearla está habilitado). La orden de mantención de RDA-009 tendrá que crearla. Detalle en `99_bitacora/epica-00-blindaje/bitacora-00-01-produccion.md`.

**Actualización 2026-12-03 (RDA-009 y RDA-026):** la tarea programada diaria heredada **no se usa** desde el 2026-12-03: se detiene si no se renueva. La mantención diaria corre con la primera visita del día de Chile al panel. El resto de esta RDA (plan gratuito y sus límites) sigue vigente.

## RDA-005 · Observabilidad local en tablas propias de MySQL con respaldo a salida estándar (D4)

- **Fecha:** 2026-10-19
- **Estado:** Reemplazada en parte por RDA-013

**Contexto:** hoy un error no deja rastro útil y la lista blanca de salida descarta Sentry y equivalentes.
**Decisión:** dos tablas propias, una de errores y otra de eventos, consultables desde el admin. Si la escritura en la base falla, el error se emite a la salida estándar, que PythonAnywhere recoge en su registro del servidor.
**Alternativas consideradas:** servicios externos (descartados por la lista blanca); solo archivos de registro (descartado: no se consultan sin acceso al servidor).
**Consecuencias:** las tablas compiten por el disco y necesitan retención y purga desde su diseño; la escritura del error debe quedar fuera de la transacción que falló.

**Actualización 2026-10-25:** reemplazada en parte por RDA-013. Se descarta la tabla de errores: los errores se registran con `logging` y se diagnostican en `server.log` (corregido el 2026-10-25 en la 01-06; ver RDA-013). Sigue vigente la tabla de eventos de negocio, con retención y purga desde su diseño, consultable en el admin.

## RDA-006 · Pruebas automatizadas contra MySQL en Docker idéntico a producción (D5)

- **Fecha:** 2026-10-19
- **Estado:** Aceptada

**Contexto:** el código depende de particularidades de MySQL; SQLite no reproduce las conversiones de zona horaria ni las agregaciones tal como ocurren en producción.
**Decisión:** las pruebas corren contra un MySQL 8.0 en Docker, con la misma versión, conjunto de caracteres, colación y configuración de zona horaria que producción.
**Alternativas consideradas:** SQLite en memoria (descartado: más rápido pero engañoso).
**Consecuencias:** las pruebas son más lentas y requieren el contenedor encendido; el usuario de la base local necesita permiso para crear la base de pruebas.

## RDA-007 · Rama única `main` con etiqueta anotada antes de cada despliegue (D6)

- **Fecha:** 2026-10-19
- **Estado:** Aceptada

**Contexto:** desarrollador individual; el riesgo principal no es la colaboración sino no poder volver atrás tras un despliegue.
**Decisión:** se trabaja en `main`. Antes de cada despliegue, el desarrollador crea una etiqueta anotada con el formato definido en `docs/operacion/despliegue.md`. Los agentes no crean ramas salvo pedido explícito y nunca hacen commits, etiquetas ni despliegues.
**Alternativas consideradas:** una rama por iteración con merge a `main` (descartado como flujo por defecto: agrega pasos sin aportar retroceso adicional para una sola persona).
**Consecuencias:** `main` puede contener trabajo aún no desplegado; la etiqueta, no la punta de `main`, marca lo que está en producción. Un despliegue lleva un solo propósito.

**Actualización 2026-12-05 (decisión del desarrollador, dicha por él; RDA-028):** una excepción puntual para la iteración 06-04, que reúne tres bloques de solo lectura en un solo despliegue y una sola etiqueta, con un commit por bloque. La regla general no cambia.

## RDA-008 · Registro de eventos limitado a errores y eventos de negocio críticos (D7)

- **Fecha:** 2026-10-19
- **Estado:** Aceptada

**Contexto:** con un worker, cada escritura suma latencia; con 512 MiB, cada fila suma disco.
**Decisión:** se registran errores y un inventario cerrado de eventos de negocio (pedidos, pagos, estados, conversiones, eliminaciones, accesos, respaldos y restauraciones). Nunca peticiones de lectura ordinarias ni el contenido completo de los objetos.
**Alternativas consideradas:** registro de todas las peticiones (descartado por costo de latencia y disco).
**Consecuencias:** el inventario de eventos se define en 01-04 y cambiarlo requiere estimar de nuevo el crecimiento.

**Actualización 2026-12-07 (RDA-030):** el inventario pasa de 16 a 17 eventos con `producto_precio_modificado` (migración Clase 1, sin `ALTER`). El volumen esperado es mínimo: los precios del catálogo cambian pocas veces.

## RDA-009 · Una sola orden de gestión de mantención diaria (D8)

- **Fecha:** 2026-10-19
- **Estado:** Aceptada

**Contexto:** la plataforma concede una sola tarea programada diaria y 100 segundos de CPU.
**Decisión:** una orden de gestión de Django orquesta tres pasos independientes (métricas, purga de registros y respaldo), cada uno con su propio manejo de errores, y registra su propia ejecución en la tabla de eventos.
**Alternativas consideradas:** tres tareas separadas (imposible en el plan); mantener las métricas dentro de las vistas (descartado: escritura impredecible en el ciclo de petición).
**Consecuencias:** hay que medir el consumo de CPU de la orden y vigilar los días en que no se ejecuta.

**Actualización 2026-10-27 (decisión del desarrollador, reorganización RDA-014):** el paso de respaldo se ejecuta solo los días 1 y 15 de cada mes, en hora de Chile; métricas y purga siguen siendo diarias. Las automatizaciones de la Épica 11 se suman como un paso más, con su propio manejo de errores. Verificado en el panel (PDF de la pestaña **Tasks** del 2026-10-27) y en la ayuda de PythonAnywhere: la cuenta conserva una tarea diaria por ser anterior al 2026-01-15, y la tarea gratuita se detiene cada cuatro semanas si no se renueva (rutina de la 13-01). La orden se implementa en la 06-02.

**Actualización 2026-12-03 (decisión del desarrollador, dicha por él; iteración 06-01):** el registro diario de métricas lo dispara la **primera visita del día de Chile al panel**, no una tarea programada. La aplicación la usan una o dos personas que abren el panel a diario; un solo punto de disparo es fácil de reemplazar cuando el sistema pase a la nube, y no depende de un servicio de la plataforma que se detiene si no se renueva. Es la única excepción a la regla 5 de `AGENTS.md` («GET nunca escribe»). La orden `mantencion_diaria` existe como herramienta manual que hace lo mismo. Las automatizaciones de la Épica 11 se disparan igual, con la primera visita del día (decisión del mismo día). La 13-01 vigila solo la web app. ~~Cómo se disparan la purga y el respaldo de la 06-02 queda por decidir al redactarla (`PENDIENTE_DESARROLLADOR`).~~ Decidido el 2026-12-03 en la RDA-026.

**Actualización 2026-12-03:** la RDA-026 reemplaza en parte esta RDA en un punto: la orden **no** registra su ejecución en la tabla de eventos; la registra en `server.log` y solo usa el evento `respaldo_generado` (sin usuario) para los respaldos automáticos. El resto (orden única, tres pasos independientes, respaldo los días 1 y 15 en hora de Chile) sigue vigente.

## RDA-010 · Tailwind CSS v3 compilado localmente con pnpm (D9)

- **Fecha:** 2026-10-19
- **Estado:** Aceptada

**Contexto:** el compilador de Tailwind se descarga desde CDN y se ejecuta en el navegador en cada carga de página (unos 400 KB de JavaScript), y la configuración del tema está duplicada en `base.html` y `login.html`.
**Decisión:** Tailwind CSS v3 se compila en local con pnpm, con versiones exactas y archivo de bloqueo versionado; el CSS compilado se versiona y se sirve como estático.
**Alternativas consideradas:** seguir con el CDN (descartado); npm (descartado: pnpm verifica la integridad por paquete y reduce la superficie ante ataques de cadena de suministro); Tailwind v4 (no elegido en el plan).
**Consecuencias:** compilar antes de desplegar pasa a ser un paso obligatorio de la lista de comprobación; si se olvida, los estilos nuevos no llegan a producción.

**Actualización 2026-10-27 (reorganización RDA-014):** la implementación pasa de la 05-04 a la 08-05 (Épica 08, frontend). Node.js y pnpm se usan solo en la máquina del desarrollador; PythonAnywhere sirve el CSS compilado y no necesita Node.

## RDA-011 · Épicas numeradas igual que las fases del plan

- **Fecha:** 2026-10-19
- **Estado:** Reemplazada por RDA-014

**Contexto:** el plan de trabajo numera sus fases de 0 a 7 y sus subfases como 0.1, 0.2…
**Decisión:** la Épica `NN` es la Fase `N` y la iteración `NN-MM` es la subfase `N.M` (la iteración `00-03` es la subfase 0.3). Las iteraciones que no existían en el plan toman el siguiente correlativo libre de su épica.
**Alternativas consideradas:** numerar las épicas desde 01 (descartado: obliga a traducir cada número entre el plan y la planificación).
**Consecuencias:** existe una Épica 00, y los commits de la primera fase se escriben como `Épica 0 - Iteración 00-NN: …`.

**Reemplazada por RDA-014 (2026-10-27):** la reorganización agrega épicas que no existen en el plan y separa fases; desde la Épica 05 el número de iteración ya no coincide siempre con la subfase.

## RDA-012 · Procedimientos operativos en `docs/operacion/`

- **Fecha:** 2026-10-19
- **Estado:** Aceptada

**Contexto:** la Fase 0 produce procedimientos que se usan en cada despliegue (respaldo verificado, réplica local, despliegue, retroceso) y que la Fase 7 consolida como documentos vivos del repositorio. No son planificación ni bitácoras: son instrucciones de operación.
**Decisión:** viven en `docs/operacion/`, un archivo por procedimiento: `respaldo.md`, `replica-local.md`, `despliegue.md` y `retroceso.md`. Los agentes pueden editarlos; cada cambio queda descrito en la bitácora de la iteración que lo hizo.
**Alternativas consideradas:** dentro de `_planificacion/` (descartado: mezcla instrucciones permanentes con el registro del trabajo); en el README raíz (descartado: el README no lleva comandos).
**Consecuencias:** `AGENTS.md` y el README raíz remiten a esa carpeta.

**Actualización 2026-10-20:** aceptada por el desarrollador.

## RDA-013 · Errores en el registro del servidor con `logging`; eventos de negocio en MySQL

- **Fecha:** 2026-10-25
- **Estado:** Aceptada

**Contexto:** RDA-005 preveía dos tablas propias, una de errores y otra de eventos. Al detallar la Épica 01 se vio que la tabla de errores obliga a resolver dos trampas caras (escribir el error fuera de la transacción que falló y registrar en MySQL un fallo del propio MySQL) para un público que no la necesita: quien diagnostica errores es el desarrollador, no el usuario final. Los eventos de negocio («quién hizo qué y cuándo») sí son información del negocio y deben respaldarse con la base.
**Decisión:** los errores se emiten con `logging` de Python a la salida de error, que PythonAnywhere guarda en `server.log` (actualización del 2026-10-25, abajo), con traza completa, método, ruta, usuario y hora (The Twelve-Factor App, factor XI: la aplicación emite sus registros como flujo y el entorno los guarda). Los eventos de negocio se guardan en una tabla propia de MySQL (Clase 2), con índices, retención y purga desde su creación, y se consultan en el admin de Django. No hay código de error visible para el usuario ni identificador de petición.
**Alternativas consideradas:** tabla de errores en MySQL (descartada por YAGNI: el usuario final no diagnostica errores, y exige escritura fuera de la transacción y un camino de respaldo propio); servicios externos de monitoreo como Sentry (descartados: la lista blanca de salida de PythonAnywhere lo impide, RDA-004).
**Consecuencias:** los errores dependen de la rotación de registros de PythonAnywhere y se pierden si nadie los mira a tiempo; su revisión periódica es la iteración ~~07-03~~ **13-03, «Revisión periódica de registros» (2026-12-07: numeración antigua, RDA-014)**. Diagnosticar un error exige entrar al panel de PythonAnywhere. La tabla de eventos sigue compitiendo por el disco (estimación en 01-01) y su inventario lo cierra RDA-008. Desaparecen el aislamiento transaccional y la dependencia circular del registro de errores.

**Actualización 2026-10-25 (01-06, medido en producción):** la salida de error del proceso web termina en **`server.log`**, en hora de Chile, con la traza en la misma línea y los saltos escritos como `#012`. Ahí queda la línea completa con emoji y `clave=valor`. `error.log`, en UTC, recibe los mismos errores en el formato de PythonAnywhere (`fecha,ms: mensaje` y la traza debajo), sin método, ruta ni usuario. Decisión del desarrollador (opción A): **el diagnóstico se hace en `server.log`** y `error.log` se deja como lo escribe PythonAnywhere, sin cambiar código ni configuración. Que `error.log` lo alimente un manejador propio de PythonAnywhere en el registrador raíz es una deducción no confirmada ([bitacora-01-06-produccion](../99_bitacora/epica-01-observabilidad/bitacora-01-06-produccion.md)).

**Actualización 2026-10-26 (01-07 reabierta, decisión del desarrollador):** cambian los emojis del nivel, sin cambiar los campos: 🔴 ERROR, 🟡 WARNING, 🔵 INFO, 🔴🔴 CRITICAL, 🟢 DEBUG; un nivel personalizado sigue sin emoji. Viaja en `v1.2`. Para filtrar se busca `nivel=ERROR`, no el emoji, porque «🔴🔴 nivel=CRITICAL» contiene «🔴 nivel=».

## RDA-014 · Épicas numeradas según su orden de ejecución, de 00 a 14

- **Fecha:** 2026-10-27
- **Estado:** Aceptada; reemplazada en parte por RDA-022 (solo el contenido de la Épica 14)
- **Reemplaza a:** RDA-011
- **Reemplazada en parte por RDA-022 (2026-11-18):** la Épica 14 ya no es «Tecnología en la nube (AWS)» sino «Mantenimiento» (tabla de abajo, fila «— → Épica 14»). La numeración por orden de ejecución sigue vigente.
- **Enmendada por RDA-032 (2026-12-15):** la Épica 15 se ejecuta después de la 08 y antes de la 09. Es la única cuyo número no sigue el orden de ejecución.

**Contexto:** el desarrollador pidió, durante la Épica 02, sumar al plan trabajo que no existía en él: reorganizar el frontend, un módulo de usuarios con roles, mejoras del tablero «Trabajo Semanal», automatizaciones por correo, una proyección de pedidos y servicios de AWS. Además separó la antigua Fase 6 en dos (mantención y arquitectura) y sacó de la Fase 5 los estilos y recursos del navegador. Con eso, la regla «la Épica `NN` es la Fase `N`» de RDA-011 deja de ser posible.
**Decisión:** las épicas se numeran según su **orden de ejecución**, de 00 a 14, y el número de cada épica coincide con su lugar en la secuencia. El origen en el plan queda escrito en la cabecera de cada definición («Fase del plan») y en el anexo de `plan-de-trabajo.md`. Las iteraciones nuevas toman el correlativo libre de su épica; los números que quedan sin uso no se reasignan, para que ninguna referencia antigua apunte a otra cosa. Las referencias a la numeración anterior en documentos escritos antes de esta fecha (bitácoras, iteraciones cerradas, evidencias, Auditorías 01 y 02, documentos de la Épica 02 y `docs/operacion/`) no se reescriben: se leen con la tabla de equivalencias de abajo.

| Antes | Ahora | Contenido |
| :---- | :---- | :-------- |
| Épicas 00 a 04 | Épicas 00 a 04 | Sin cambio de número (la 03 ajusta su contrato de error; la 04 suma 04-07 a 04-09) |
| 05-01, 05-02, 05-03 | 05-01, 05-02, 05-03 | Sin cambio |
| 05-04 | 08-05 | Compilación local de Tailwind |
| 05-05 | 08-06 y 08-07 | Tipografías e íconos; librerías JavaScript |
| 05-06 | 05-00 y 05-06 (servidor); 08-01 y 08-09 (navegador) | Medición inicial y final |
| 06-01, 06-02, 06-03 | 06-01, 06-02, 06-03 | Sin cambio (la 06-02 suma la tarea programada y el respaldo de los días 1 y 15) |
| — | 06-04 | Rediseño del módulo de base de datos (nueva) |
| 06-04 | 07-01 | Modularización de las vistas |
| 06-05 | 07-02 | Capa de servicios (y selectores) |
| — | 07-03 | Modelos por dominio (nueva) |
| 06-06 | 07-04 | Deuda técnica menor |
| — | Épicas 08 a 12 | Frontend; usuarios y roles; mejoras del negocio; automatizaciones; proyección de pedidos (nuevas) |
| 07-01 a 07-06 (Épica 07) | 13-01 a 13-06 (Épica 13) | Operación continua |
| — | Épica 14 | Tecnología en la nube (AWS) (nueva) |

**Alternativas consideradas:** mantener RDA-011 y agregar las épicas nuevas como 08 en adelante con la operación continua en 07 (descartada por el desarrollador: la operación continua debe ir al final y el número debe decir el orden); renumerar también los documentos cerrados (descartado: las bitácoras no se editan y la tabla basta).
**Consecuencias:** el commit sigue el formato `Épica N - Iteración NN-NN: …` con el número nuevo. Un número de iteración desde la Épica 05 en adelante ya no se traduce directo a una subfase del plan: la tabla de iteraciones de cada definición dice su origen. Quien lea un documento anterior al 2026-10-27 debe usar la tabla.

## RDA-015 · Vistas delgadas con servicios y selectores; sin patrón repositorio sobre el ORM

- **Fecha:** 2026-10-27
- **Estado:** Aceptada (aprobada por el desarrollador junto con la reorganización del 2026-10-27)

**Contexto:** `pedidos/views.py` tiene 1.624 líneas con la lógica de negocio dentro de las vistas. El desarrollador pidió aplicar SOLID y evaluar los patrones repository y service, controladores por dominio y DTOs para los modelos.
**Decisión:** (1) vistas por dominio en `pedidos/views/`, que hacen de controlador y delegan; (2) `services` por dominio para los casos de uso que escriben, donde viven las transacciones; (3) `selectors` por dominio para las lecturas reutilizables; (4) modelos por dominio en `pedidos/models/`; (5) `dataclasses` solo para resultados compuestos de un servicio. Se implementa en la Épica 07.
**Alternativas consideradas:** patrón repositorio sobre el ORM (descartado: el `QuerySet` ya es un repositorio componible y perezoso, y envolverlo agrega código de paso y quita capacidades); DTOs como copia de cada modelo (descartado: duplican los campos sin aportar validación, que ya hacen los formularios de Django); dejar todo en las vistas (descartado: la lógica de negocio solo se prueba vía HTTP).
**Consecuencias:** la lógica de negocio se prueba directamente; cada iteración de la Épica 07 es una refactorización pura con su propio despliegue. Las funciones nuevas (Épicas 09 a 12) nacen en esta estructura.

## RDA-016 · Interfaz renderizada en el servidor con plantillas de Django; sin migración a React

- **Fecha:** 2026-10-27
- **Estado:** Aceptada (aprobada por el desarrollador junto con la reorganización del 2026-10-27)

**Contexto:** el desarrollador consultó si convenía migrar funciones del frontend a librerías de React para ganar fluidez y profesionalismo. La aplicación es un monolito Django que renderiza HTML con DTL, en un plan con un solo proceso y 512 MiB de disco, y la Épica 08 busca quitar JavaScript del navegador.
**Decisión:** la interfaz sigue renderizada en el servidor con DTL, parciales y estáticos propios. La fluidez se busca con librerías livianas que se evalúan en la 08-07, cada una con consulta y RDA propia (candidatas: HTMX para actualizar partes de una página, Alpine.js para interacciones pequeñas y Chart.js para gráficos).
**Alternativas consideradas:** aplicación de una sola página en React (descartada: exige una API, duplicar autenticación y CSRF, un segundo proyecto con su propia compilación y más JavaScript en el navegador; además no reemplaza la generación de PDF, que ocurre en el servidor con WeasyPrint).
**Consecuencias:** no se agrega Django REST Framework ni un proyecto de frontend separado. Si en el futuro apareciera un cliente distinto del navegador (por ejemplo, una aplicación móvil), se evalúa con una RDA nueva.

## RDA-017 · Dos roles sobre la tabla nativa de usuarios y borrado físico con doble confirmación

- **Fecha:** 2026-10-27
- **Estado:** Aceptada (decisión del desarrollador)

**Contexto:** hoy existe un solo usuario, superusuario. El dueño necesita crear cuentas para su equipo con un rol que pueda hacer todo el trabajo diario, salvo el módulo de base de datos y la gestión de usuarios.
**Decisión:** dos roles sobre `auth_user`: **superusuario** (`is_superuser=True`, `is_staff=True`) y **operador** (activo, `is_superuser=False`, `is_staff=False`), sin grupos ni permisos por modelo. Un usuario se elimina con **borrado físico** (no se desactiva), detrás de una página de confirmación con las consecuencias y una segunda confirmación que exige escribir el nombre de usuario. La vista impide borrarse a sí mismo y dejar el sistema sin superusuario. Se implementa en la Épica 09.
**Alternativas consideradas:** `Group` de Django «Operador» (descartado por el desarrollador: con dos roles basta el indicador); desactivar en vez de borrar (descartado por el desarrollador).
**Consecuencias:** al borrar un usuario, `Pedido.creado_por`, `Pago.registrado_por` y `RegistroEvento.usuario` quedan en nulo (`SET_NULL`) y la autoría solo sobrevive en el resumen de los eventos; si se quiere conservarla en todos, hace falta una columna de Clase 2 (pendiente en la 09-03). Un tercer rol obligaría a revisar esta RDA. La sanitización del HTML (04-07) es requisito previo, porque un operador no debe poder inyectar código que se ejecute en la sesión de un superusuario.

**Actualización 2026-12-07 (RDA-030):** los permisos del operador los fija la RDA-030 (matriz por área; sin editar precios de ítems, sin administrar el catálogo y sin eliminar pedidos, pagos ni clientes). La frase «un rol que pueda hacer todo el trabajo diario» ya no rige. El resto de esta RDA (dos roles, borrado físico de usuarios con doble confirmación) sigue vigente.

## RDA-018 · Proyección de pedidos con la biblioteca estándar de Python; sin aprendizaje automático

- **Fecha:** 2026-10-27
- **Estado:** Aceptada (decisión del desarrollador)

**Contexto:** el negocio quiere ver cuántos pedidos vienen en los próximos meses. La historia disponible son diez meses de 2026 (línea base, sección 5), y el disco es de 512 MiB.
**Decisión:** la proyección se calcula con la biblioteca estándar de Python 3.13 (`statistics`, `datetime`, `calendar`): carga comprometida real, ritmo del mes en curso, promedio móvil, tendencia lineal (`statistics.linear_regression`) y un margen, validados contra los meses pasados. No se usa aprendizaje automático, ni en el servidor ni en la nube. Se implementa en la Épica 12.
**Alternativas consideradas:** modelo supervisado con scikit-learn (descartado: diez puntos no permiten aprender estacionalidad ni generalizar, y numpy, scipy y scikit-learn ocupan una parte importante del disco); servicios de aprendizaje automático de AWS (descartados: costo y complejidad desproporcionados para el volumen).
**Consecuencias:** sin dependencias nuevas; la pantalla debe decir con cuántos meses de historia se calcula la estimación.

## RDA-019 · Se retira `@transaccion_segura`; los errores de vista los maneja Django y la atomicidad se declara donde se escribe

- **Fecha:** 2026-11-04
- **Estado:** Aceptada (decisión del desarrollador, iteración 03-01)

**Contexto:** `@transaccion_segura` (`pedidos/decorators.py`) estaba en 17 vistas. No abría ninguna transacción (AUD-01-001), capturaba también el `Http404` y respondía 500 en 12 rutas (AUD-02-029, R20) y pasaba `str(e)` a la plantilla. Desde la 01-03, Django ya responde la página 500 y deja la traza completa con método, ruta y usuario en `django.request`, así que cada error quedaba dos veces en `server.log`. El plan (subfase 3.1) proponía dividir el decorador en dos o unificarlo con el orden correcto.
**Decisión:** se retira el decorador de las 17 vistas y se elimina `pedidos/decorators.py` (opción C de la iteración 03-01). Los errores de vista quedan en el manejo nativo de Django (página 500 de la 01-03 y una línea `django.request` con traza). La atomicidad no se agrega en un decorador: se declara con `transaction.atomic` explícito, con la captura **fuera** del bloque, donde se escribe (03-03), y pasa a los servicios en la 07-02 (RDA-015).
**Alternativas consideradas:** dividir en `transaction.atomic` y un decorador de errores con nombre honesto (descartado: la mitad de errores repetía a Django, y envolver las 17 vistas adelantaba la 03-03 sin revisarlas una por una); un solo decorador con el orden correcto (descartado: juntaba dos responsabilidades y habría que deshacerlo en la 07-02).
**Consecuencias:** un `pk` inexistente responde 404 en todas las vistas. El registrador de los errores de vista pasa de `pedidos.decorators` a `django.request`, y la vista se lee en la traza (`docs/operacion/despliegue.md`). La 03-01 no deja ninguna vista más protegida que antes: la atomicidad llega en la 03-03, donde también se cierra AUD-01-001.

## RDA-020 · Sanitización del HTML enriquecido con `nh3`, al guardar y al mostrar

- **Fecha:** 2026-11-20. La decisión se tomó el 2026-11-17 (D1 a D4 de la 04-07) y se escribió al ejecutar la iteración.
- **Estado:** Aceptada (decisión del desarrollador, iteración 04-07)

**Contexto:** tres plantillas de detalle imprimían con `|safe` el HTML que escribe el editor Summernote: `pedido.detalles_pedido`, `cotizacion.detalles` y `producto.descripcion` (AUD-03-001, XSS almacenado). La RDA-017 exige cerrar esto antes de que la Épica 09 agregue operadores. Django no trae un sanitizador.

**Decisión:** se usa `nh3==0.3.8`. La función es una sola, `pedidos/sanitizar.py`, y su importación va dentro de la función (regla 8.9). Se aplica en dos momentos:
- **Al guardar:** `clean_<campo>` en `PedidoForm`, `CotizacionForm` y `ProductoForm`. Esto cubre también la creación rápida de productos.
- **Al mostrar:** el filtro `html_seguro` (`pedidos/templatetags/`) reemplaza a `|safe`.

La lista blanca es exactamente lo que ofrece la barra del editor: `p`, `br`, `b`, `strong`, `i`, `em`, `ul`, `ol` y `li`, sin ningún atributo. `script` y `style` se eliminan junto con su contenido. Las demás etiquetas y los comentarios se eliminan, pero su texto se conserva. Los datos ya guardados no se limpian. La inyección SQL queda vigilada por una prueba-guardia con `ast`.

**Alternativas consideradas:**
- `bleach`: descartado porque sus autores lo declararon obsoleto (inferido de su anuncio, no revisado).
- Un sanitizador propio con `html.parser`: descartado, porque ahí nacen los errores de seguridad.
- Texto plano: descartado, porque cambia lo que ve el usuario.
- Sanitizar en un solo momento: descartado. Solo al mostrar dejaría el HTML peligroso guardado. Solo al guardar no cubriría el admin, la duplicación, la conversión ni los datos anteriores.

**Consecuencias:**
- `nh3` es una dependencia nueva. Se instala desde una rueda precompilada: 837 kB, 1,17 s de CPU, y el entorno virtual pasa de 135 M a 137 M en el servidor (consola, 2026-11-20).
- Un despliegue que cambie `requirements.txt` instala `nh3` **antes** del Reload.
- Se pierde el formato de lo que use `div`, `span`, `style` o enlaces: 13 pedidos de la réplica, al refresco del 2026-11-18. Los pedidos 46 y 56 tienen una imagen incrustada: dejan de mostrarla y, si se editan y se guardan, se borra de la base. La decisión es del desarrollador, 2026-11-20.
- Sanitizar unos 820.000 caracteres tarda unos 10,6 ms (medido en local, en Windows, no en el servidor).
- Cualquier pantalla o exportación nueva que muestre estos campos como HTML tiene que usar `html_seguro`.

## RDA-021 · Sin esperas de 3, 5 ni 7 días: cada despliegue se valida con el día 0 y el plan de retroceso

- **Fecha:** 2026-11-18
- **Estado:** Aceptada (decisión del desarrollador, dicha por él)

**Contexto:** la 03-05 pedía una lectura del día 7 antes de cerrar la iteración y la Épica 03, y la Épica 04, ya redactada, ata sus despliegues a esa lectura y fija una observación de 3 días entre los dos escalones de HSTS de la 04-02. En los documentos solo consta una espera de 3 días (04-02) y una de 7 (03-05): no encontré una de 5 días (`PENDIENTE_DESARROLLADOR`: si existe, dónde). El 2026-11-18 el desarrollador hizo una lectura anticipada de la 03-05, de 38 h 34 min desde el reinicio (`evidencia-03-05`, parte D): sin `ERROR` nuevo salvo el `OSError` ya clasificado, sin `5xx` y sin duplicados. Sus dos incumplimientos (tiempos de `/pagos/ingresar/` y un «no se guardó» de un pago) son defectos anteriores, iguales en `v0.3-doble-envio` (dicho por el desarrollador): AUD-05-011 y AUD-05-010.
**Decisión:** se eliminan las esperas de 3, 5 y 7 días. Cada despliegue se valida con la lectura del día 0 y se respalda con el plan de retroceso (`docs/operacion/retroceso.md` y la regla de retroceso de la evidencia de la iteración); no hay un periodo de vigilancia posterior. Al cerrar una épica se pasa de inmediato a la siguiente. Se cancela la lectura del día 7 de la 03-05.
**Alternativas consideradas:** mantener las esperas (descartado por el desarrollador).
**Consecuencias:** la 03-05 y la Épica 03 quedan Terminadas el 2026-11-18. Un problema que aparezca días después de un despliegue se verá solo si el usuario lo reporta o si el desarrollador hace una lectura a demanda: es el riesgo que la decisión 5 de la 03-05 ya anotaba, ahora sin lecturas programadas. La etiqueta anotada, el respaldo previo y el retroceso siguen vigentes, así que **no contradice RDA-007** (verificado leyéndola: no fija ninguna espera). Quedan superados, sin borrar, los textos que condicionan trabajo a «cerrar la vigilancia» o fijan esperas: el día 7 de la 03-05 y, en la Épica 04 (que no se editó el 2026-11-18, por instrucción del desarrollador), «nada se despliega hasta cerrar la vigilancia», la fecha de la 04-01 «no antes del 2026-11-23 23:48» y la observación de 3 días de la 04-02 (D6). Cómo queda esa observación de 3 días entre los escalones de HSTS: `PENDIENTE_DESARROLLADOR`. La RDA-020 queda reservada para la sanitización con `nh3` (propuesta de la 04-07, se escribe al ejecutarla): por eso la numeración salta de RDA-019 a RDA-021.

**Actualización 2026-11-18 (decisión del desarrollador, dicha por él):** la observación de 3 días entre los dos escalones de HSTS de la 04-02 queda así: el segundo escalón (`604800`) **sube el mismo día, después de comprobar el primero** (`3600`), sin los 3 días; siguen siendo **dos despliegues**. La 04-01 y la 04-10 ya pueden ejecutarse (no hay vigilancia que cerrar). Los documentos de la Épica 04 se alinearon con esta RDA ([bitacora-04-replanificacion](../99_bitacora/epica-04-seguridad/bitacora-04-replanificacion.md)). Sigue sin respuesta si existe una espera de 5 días y dónde (`PENDIENTE_DESARROLLADOR`).

## RDA-022 · Las fallas se corrigen según su gravedad, y la Épica 14 pasa a ser «Mantenimiento», sin AWS

- **Fecha:** 2026-11-18
- **Estado:** Aceptada (decisión del desarrollador, dicha por él)
- **Reemplaza en parte a:** RDA-014 (solo el contenido de la Épica 14; la numeración por orden de ejecución sigue vigente)

**Contexto:** la lectura anticipada de la 03-05 dejó dos hallazgos anteriores a la Fase 3: AUD-05-010 (los pagos de pedidos desde el #1000 se rechazan sin avisar) y AUD-05-011 (el selector de pedidos de `/pagos/ingresar/` hace una consulta por pedido). El desarrollador le puso gravedad «Crítica» al primero, una gravedad que la escala de `_planificacion/README.md` (sección 5.3: Alta, Media y Baja) no tiene. La primera salida, sumarlo a la 04-01 («mutaciones solo por POST»), choca con «un despliegue, un propósito» (`AGENTS.md`, sección 10, punto 3, y RDA-007) y deja un defecto vivo en producción detrás de una iteración de otro tema. Faltaba un método para decidir dónde y cuándo se corrige cada falla. Además, la Épica 14 (AWS) era la última del plan y el desarrollador decidió sacar AWS del compromiso.
**Decisión:**

1. **Cada falla se corrige según su gravedad:**

   | Gravedad | Qué es | Dónde y cuándo se corrige |
   | :------- | :----- | :------------------------ |
   | **Crítica** | Rechazo o pérdida silenciosa de datos comerciales en producción (texto propuesto para la escala; ver «Consecuencias») | **Arreglo urgente:** una iteración propia con despliegue propio, **antes** de cualquier otra iteración pendiente, sin mezclar otros propósitos (RDA-007). Se numera en la Épica 14: la primera es la 14-01 |
   | **Alta** | La definición vigente de la sección 5.3 (bloquea la publicación o afecta al usuario o al negocio) | **La siguiente iteración** que se ejecute |
   | **Media** y **Baja** | Las definiciones vigentes de la sección 5.3 | **Épica 14**, agrupadas **por tema** (una iteración reúne las fallas de un mismo tema) |

2. **La Épica 14 pasa a llamarse «Mantenimiento» y queda abierta siempre:** nunca se marca Terminada; se cierran sus iteraciones, no la épica. Reúne los arreglos urgentes, las fallas Media y Baja por tema y el respaldo fuera del servidor (AUD-02-023 y AUD-02-024).
3. **AWS sale del plan.** Pasa a `producto.md`, sección 1, subsección «Objetivos a largo plazo»: una posibilidad futura, que solo se retoma después de conversarlo con el cliente. No hay cuenta de AWS, ni dependencia nueva, ni servicio externo nuevo. Las tres iteraciones que tenía la Épica 14 (14-01 cuenta de AWS, 14-02 respaldo en S3 y 14-03 restauración desde S3) quedan **Descartadas**; no tenían archivo de iteración.
4. **Numeración:** el número 14-01 se reasigna al arreglo urgente de pagos por decisión del desarrollador (2026-11-18), como excepción explícita a la regla de RDA-014 de no reasignar números sin uso. ~~Los números 14-02 y 14-03 **no** se reasignan.~~ **Actualización 2026-11-18 (decisión del desarrollador, dicha por él):** el número **14-02** se reasigna a la iteración que corrige AUD-05-012 (duplicar no copia los ítems), como **segunda excepción explícita** a la regla de RDA-014, igual que la de la 14-01. El número **14-03 sigue sin reasignarse**. La 14-02 se redacta después de ejecutar la 04-10.
5. **Respaldo fuera del servidor:** sigue en la Épica 14, pero sin S3. A dónde va esa copia: `PENDIENTE_DESARROLLADOR`.

**Alternativas consideradas:** sumar el arreglo de pagos a la 04-01 (descartada por el desarrollador el 2026-11-18: lleva despliegue propio); mantener la Épica 14 con AWS (descartada por el desarrollador).
**Consecuencias:**

- `_planificacion/README.md` es un documento protegido: la sección 5.3 sigue con tres severidades y la tabla de la sección 2.2 sigue llamando a la carpeta `epica-14-nube-aws` (actualización 2026-11-18: el desarrollador ya editó la sección 2.2 y la 5.3). Se entregó al desarrollador el texto propuesto para agregar la gravedad «Crítica» («rechazo o pérdida silenciosa de datos comerciales en producción») y el cambio del nombre de la carpeta ([bitacora-04-replanificacion](../99_bitacora/epica-04-seguridad/bitacora-04-replanificacion.md)). Mientras no se edite, la Auditoría 05 usa «Crítica» con esta RDA como respaldo.
- `plan-de-trabajo.md` (anexo, fila de la Épica 14) sigue diciendo «Tecnología en la nube (AWS)»: el plan no se reescribe (`_planificacion/README.md`, sección 2.1, punto 5) y esa fila queda superada por esta RDA, con una fila en el historial del registro.
- ~~La carpeta `10_epicas/epica-14-nube-aws/` conserva su nombre: moverla exige consulta previa (`AGENTS.md`, sección 6). Renombrarla (propuesta: `epica-14-mantenimiento`): `PENDIENTE_DESARROLLADOR`.~~ **Actualización 2026-11-18 (aprobado por el desarrollador):** las carpetas se renombraron a `epica-14-mantenimiento` en `10_epicas` y `99_bitacora` con `git mv`; `_planificacion/README.md`, sección 2.2, ya usa ese nombre.
- Cada falla crítica agrega un despliegue y retrasa el resto del plan lo que dure su arreglo. Con la RDA-021, cada despliegue se valida con el día 0 y el plan de retroceso, sin vigilancia posterior.
- Las fallas ya asignadas a otras épicas (por ejemplo AUD-05-001 y AUD-05-005 a AUD-05-008, a la Épica 08) se quedan donde están; si deben pasar a la Épica 14: `PENDIENTE_DESARROLLADOR`. Tampoco está decidido cuándo se ejecutan las iteraciones de Media y Baja de la Épica 14 (entre épicas, al cerrar cada una o al final del plan), ni si una falla Alta se numera en la Épica 14 o en la de su tema.

## RDA-023 · Lista de clientes: arreglo mínimo en la Épica 14, funciones reales y teléfonos internacionales en la Épica 10 ampliada

- **Fecha:** 2026-11-20
- **Estado:** Aceptada (decisión del desarrollador, dicha por él)

**Contexto:** en el día 0 de la 04-06 (`v4.8-historial-clientes`), el desarrollador revisó `/clientes/lista/` y encontró AUD-05-021 a AUD-05-024: «Filtros» y «Exportar» no hacen nada; la búsqueda solo corre al enviar y no tiene ayuda; la columna de pedidos no cuenta cotizaciones; «Clientes Activos» cuenta a quien tiene al menos un pedido de cualquier fecha, y las tres tarjetas se calculan sobre el listado filtrado. Además pidió cambiar cómo se ingresan y guardan los teléfonos.

**Decisión:**

1. **Arreglo mínimo → Épica 14, tema Clientes** (fallas Baja, RDA-022): las tarjetas pasan a «Registrados» y «Con pedidos», calculadas sobre **todos** los clientes (no sobre el filtro); los botones «Filtros» y «Exportar» dejan de parecer funciones disponibles (inertes) mientras no existan; la búsqueda muestra una ayuda de uso; la lista muestra también las cotizaciones de cada cliente (AUD-05-023, actualización del 2026-11-20).
2. **Funciones reales → Épica 10 ampliada, tema Clientes**, después de la 06-06 y de las Épicas 07 y 08: búsqueda en vivo; filtros «con historial», «sin historial» y «con saldo pendiente»; orden por nombre o por más pedidos; exportar.
3. **Teléfonos → iteración propia de la Épica 10, antes de «mejor coincidencia»:** en el formulario, un selector de país y un cuadro para el número; en la base, **una sola columna** en formato internacional sin espacios (`+56912345678`). Cambia la regla vigente de formato de teléfono y exige migrar los ~824 teléfonos existentes; los que no se puedan interpretar pasan a revisión manual (lista con conteos, sin datos personales en la documentación).
4. **Preguntas al cliente** (`PENDIENTE_CLIENTE`, registro, sección 2): qué filtrar, qué exportar, quién puede exportar y qué significa «cliente activo».

**Verificado en el código (2026-11-20):** `Cliente.telefono` es `CharField(max_length=20)` (`models.py:10`): `+56912345678` ocupa 12 caracteres y el máximo internacional (E.164, 15 dígitos más `+`) ocupa 16, así que **no hace falta cambiar el largo** (lo que sería Clase 3). `Pedido` no guarda el teléfono: lo lee del cliente. `Pedido` sí guarda fecha: `fecha_solicitud` (`DateTimeField`, editable, por defecto la hora actual) y `fecha_entrega` (`DateField`, opcional); no tiene fecha de creación automática.

**Alternativas consideradas:** hacer todo en la Épica 14 o todo en la Épica 10 (descartadas por el desarrollador: el arreglo mínimo va antes y las funciones nuevas esperan a la arquitectura y al frontend).

**Consecuencias:**

- La regla de formato vigente está en `AGENTS.md`, regla 7.1 (`+56 9 XXXX XXXX`, para mostrar) y en el texto de ayuda «Formato WhatsApp» del campo. `AGENTS.md` es protegido: el desarrollador edita la regla 7.1 cuando llegue la iteración de teléfonos.
- La conversión de los teléfonos reescribe datos de ~824 filas: no cambia el esquema, pero exige respaldo previo, ensayo en la réplica y conteos antes y después; la forma (migración de datos o comando de gestión) se decide al redactar la iteración.
- La Épica 10 crece; su definición se actualiza al redactarla. Ninguna de estas iteraciones está redactada.
- ~~El destino de AUD-05-023 (contar cotizaciones en la columna) no se fijó: `PENDIENTE_DESARROLLADOR`.~~ **Actualización 2026-11-20 (decisión del desarrollador):** AUD-05-023 va a la **Épica 14, tema Clientes, dentro del arreglo mínimo** (punto 1), junto a las etiquetas «Registrados» y «Con pedidos»: la lista muestra también las cotizaciones.
- **«Mejor coincidencia» (aclarado por el desarrollador, 2026-11-20):** es el nombre provisional del **tercer nivel** de la propuesta de búsqueda, después de «mínima» (Épica 14) y «en vivo» (Épica 10). Depende de normalizar antes los teléfonos (punto 3). Su alcance se define al redactar esa iteración.

## RDA-024 · La Épica 14 pasa a ser «Mantenimiento: errores y mejoras puntuales»

- **Fecha:** 2026-11-20
- **Estado:** Aceptada (decisión del desarrollador, dicha por él)
- **Enmienda a:** RDA-022 (solo el alcance de la Épica 14; la tabla de gravedades, «abierta siempre» y la numeración siguen vigentes)

**Contexto:** el 2026-11-20 el cliente pidió, a través del desarrollador, dos cambios acotados: que la cotización y su PDF muestren el RUT del cliente, y que la numeración de las cotizaciones parta en 1000. No son fallas (no hay hallazgo AUD ni gravedad), así que no caben en la RDA-022, que define la Épica 14 solo para fallas, arreglos urgentes y el respaldo fuera del servidor. Tampoco son las «funciones reales» de la Épica 10 (RDA-023), que esperan a las Épicas 07 y 08. Faltaba un lugar para los pedidos pequeños que se pueden entregar ya.

**Decisión:**

1. **La Épica 14 se llama «Mantenimiento: errores y mejoras puntuales».** Además de lo que fija la RDA-022, recibe **mejoras puntuales**.
2. **Criterio de mejora puntual** (las cuatro condiciones a la vez):
   - es un pedido acotado del cliente o del dueño del negocio;
   - cabe en **una iteración y un despliegue** (RDA-007);
   - no exige rediseño de pantallas ni de flujos;
   - no depende de las Épicas 07 (arquitectura) u 08 (frontend).

   Lo que no cumpla alguna condición va a la **Épica 10** o a una épica propia, con su RDA si cambia una regla del negocio (`AGENTS.md`, sección 1).
3. **La Épica 10 queda sin cambios.**
4. **La carpeta `epica-14-mantenimiento` no se renombra** (en `10_epicas` ni en `99_bitacora`): el nombre corto sigue siendo correcto y renombrarla rompería los enlaces de bitácoras ya entregadas.
5. **Numeración:** las mejoras puntuales siguen la numeración de la épica (RDA-014 y RDA-022, punto 4: el 14-03 no se reasigna). La primera es la **14-04** ([iteracion-14-04](../10_epicas/epica-14-mantenimiento/iteracion-14-04-rut-del-cliente-y-folio-de-cotizacion.md)): RUT del cliente y folio de cotización.

**Alternativas consideradas:** llevar el pedido a la Épica 10 (descartada: espera a las Épicas 07 y 08 y el cliente lo necesita ya); crear una épica nueva solo para mejoras (descartada: duplica el mecanismo de «abierta siempre» de la Épica 14).

**Consecuencias:**

- Cada mejora puntual que agrega un dato del negocio necesita la decisión del desarrollador o del cliente registrada en su iteración; si cambia una regla vigente, además una RDA.
- Una mejora puntual compite en el orden de despliegue con las iteraciones del plan: su posición la fija el desarrollador en el registro.
- `_planificacion/README.md` (protegido) menciona la Épica 14: si describe la épica solo como fallas, se entrega una propuesta de texto al desarrollador (bitácora de la 14-04).

## RDA-025 · Playwright MCP solo en desarrollo local, contra una base inventada y nunca contra producción

- **Fecha:** 2026-11-28
- **Estado:** Aceptada (decisión del desarrollador, dicha por él el 2026-11-28)
- **Relacionadas:** RDA-002 (réplica local), RDA-010 (pnpm con versiones exactas), RDA-014 (numeración de épicas)

**Contexto:** `AGENTS.md` (sección 10, paso 5) exige revisar las pantallas tocadas en escritorio y a 360 px, pero el agente no tiene navegador: las bitácoras de la 03-04, la 04-04 y la 04-05 dejan esa revisión al desarrollador («no hecha por el agente, no abrió el navegador»), y la Épica 08 necesita medir el navegador en la 08-01 y la 08-09. El servidor MCP de Playwright (`@playwright/mcp`, de Microsoft) le da al agente un navegador que controla con herramientas. Usarlo sin límites tiene cuatro riesgos propios de este proyecto: la réplica local tiene datos reales de clientes, que viajarían al modelo en cada lectura de página o captura; la aplicación publicada está a una dirección de distancia; las guías instalan el paquete con `npx …@latest`, que contradice la regla de versiones exactas; y el navegador puede abrir archivos locales. Las listas de orígenes de Playwright no sirven como barrera: su propia ayuda advierte que no son un límite de seguridad y que no aplican a las redirecciones.

**Decisión:**

1. **Solo desarrollo.** El MCP corre únicamente en el equipo del desarrollador. Nunca se instala, configura ni usa en PythonAnywhere, y nunca navega a producción: todo lo de producción lo revisa el desarrollador (`AGENTS.md`, sección 6; `_planificacion/README.md`, sección 5.5).
2. **Base inventada, no la réplica.** El navegador del agente trabaja solo contra `http://127.0.0.1:8001`, un `runserver` levantado contra la base `manzagrafica_e2e` del mismo MySQL de Docker, con datos ficticios y un usuario común (no superusuario, así que las vistas de la base de datos responden 302). El puerto 8000 sigue siendo el de la réplica y el agente no lo abre con el navegador. El servidor se levanta desde Bash con `DATABASE_URL= DB_NAME=manzagrafica_e2e python manage.py runserver 127.0.0.1:8001`: `DATABASE_URL` vacía obliga a `settings.py` a usar `DB_NAME` aunque `.env` defina `DATABASE_URL`, porque `load_dotenv` no pisa una variable que ya existe.
3. **Instalación fijada con pnpm.** `@playwright/mcp` entra como dependencia de desarrollo con versión exacta (`0.0.86`, la publicada el 2026-11-28) en un `package.json` y un `pnpm-lock.yaml` versionados, creados por el desarrollador **antes de la 08-05**. La 08-05 sumará Tailwind al mismo `package.json` (RDA-010). El servidor se lanza con `node node_modules/@playwright/mcp/cli.js` desde `.mcp.json`, nunca con `npx` ni `pnpm dlx`. Usa el Microsoft Edge instalado en Windows (`channel: msedge`), así que no descarga navegadores.
4. **Tres capas de control:**
   - **Playwright** (`.claude/mcp/playwright.config.json` y argumentos de `.mcp.json`): perfil en memoria (`isolated`), sin ventana (`headless`), ventana de 360 × 800, service workers bloqueados, sin herramientas que registre la página (`--no-webmcp`), `file://` bloqueado (valor por defecto), lista blanca con el puerto 8001 y los cinco CDN que las plantillas aún cargan, y lista negra con los dominios de PythonAnywhere. Es la capa de comodidad.
   - **Permisos de Claude Code** (`.claude/settings.json`): solo el servidor `playwright` de `.mcp.json` queda aprobado; las herramientas de lectura y de interacción, en `allow`; `browser_evaluate`, `browser_network_request` y `browser_drag`, en `ask`; `browser_run_code_unsafe` (ejecuta código en el proceso de Node), `browser_file_upload` y `browser_drop` (suben archivos locales), en `deny`. También quedan en `deny` `node`, `pnpm exec` y todo comando que nombre `playwright`, para que el agente no lance un navegador por fuera del MCP ni cambie la instalación.
   - **Hooks** (`.claude/hooks/`): `limitar_playwright_a_local.py` bloquea toda dirección que no sea `http://127.0.0.1:8001` (o `localhost` o `[::1]` en ese puerto), toda mención de `pythonanywhere` y el `runserver` del puerto 8001 sin `DB_NAME=manzagrafica_e2e` y `DATABASE_URL=` vacía; `bloquear_lectura_env.py` impide que una herramienta MCP reciba una ruta a `.env`. Es la capa que hace cumplir la decisión.
5. **Credenciales del usuario de pruebas fuera del repositorio.** Viven en `../playwright-e2e/credenciales.txt` (formato dotenv, junto al proyecto, como `../respaldos/`), que lee el servidor MCP con `--secrets`. El agente escribe el nombre (`E2E_USUARIO`, `E2E_CLAVE`) y Playwright pone el valor y lo oculta en sus respuestas; el agente tiene prohibido leer el archivo (`Read(../playwright-e2e/**)`).
6. **Salidas fuera de Git.** Las lecturas de página y las capturas van a `.playwright-mcp/`, excluida en `.gitignore`. Una bitácora registra qué se revisó, a qué ancho y el resultado; no copia capturas ni contenido de pantallas.

**Alternativas consideradas:** `npx @playwright/mcp@latest` (descartada: versión sin fijar, sin archivo de bloqueo, y `npx` está prohibido); imagen oficial de Playwright MCP en Docker (descartada por ahora: aísla mejor los archivos, pero exige agregar `host.docker.internal` a `ALLOWED_HOSTS` y `CSRF_TRUSTED_ORIGINS`, que es configuración); instalación global (descartada: no queda versionada); usar la réplica con datos reales (descartada: datos personales hacia el modelo, contra `AGENTS.md` 7.4); seguir solo con la revisión manual (sigue siendo válida si el MCP no está disponible).

**Consecuencias:**

- `package.json` y `pnpm-lock.yaml` existen antes de la 08-05; la 08-05 parte de ellos en vez de crearlos.
- La revisión manual de pantallas del paso 5 puede hacerla el agente con Playwright contra la base inventada; la revisión contra la réplica, con datos reales, sigue siendo del desarrollador.
- Mientras las plantillas carguen recursos desde CDN, la lista blanca los incluye; la 08-06 y la 08-07 los retiran a medida que se autoalojan.
- Una versión nueva de `@playwright/mcp` se instala solo con consulta y con `--save-exact`; 0.0.86 depende de `playwright` `1.66.0-alpha-2026-11-18`, que queda fijado en el archivo de bloqueo.
- La protección es de Claude Code. Otro agente (Antigravity, Codex) no lee `.claude/` ni sus hooks: si usa un MCP de navegador, rigen solo las reglas escritas de `AGENTS.md`.
- Límite conocido: las listas de orígenes no detienen una redirección, y la ocultación de secretos de Playwright es una comodidad. Por eso el usuario de pruebas no tiene permisos de superusuario y sus credenciales no sirven fuera de la base inventada.

**Actualización 2026-12-15 (decisión del desarrollador, dicha por él):** el agente usa el navegador con la menor cantidad posible de consultas, como en su proyecto La Jardinera Florería. Cambia el punto 4: `browser_evaluate`, `browser_network_request` y `browser_drag` pasan a `allow`, y la consulta queda solo para lo sensible, decidida por los hooks: abrir el panel, «Respaldar BD» o «Restaurar BD», y código que cambie la página. Se suman `revisar_evaluate_playwright.py`, el guardia de página `inicio-pagina.js`, una lista cerrada de herramientas y el límite de `filename` a `.playwright-mcp/` (antes, una captura podía escribirse en cualquier carpeta del repositorio). Siguen prohibidas `browser_run_code_unsafe`, `browser_file_upload` y `browser_drop`. Los puntos 1 a 3, 5 y 6 no cambian.

## RDA-026 · La mantención diaria corre en la primera visita del día al panel: excepción a las reglas 5 y 8.10 de `AGENTS.md`

- **Fecha:** 2026-12-03
- **Estado:** Aceptada (decisión del desarrollador, dicha por él en el chat el 2026-12-03; D1 = A y D6 = A de la 06-02)
- **Relacionadas:** RDA-009 (actualización del 2026-12-03; **la reemplaza en parte**, solo en dónde se registra la ejecución), RDA-008 (inventario cerrado de eventos, sin cambios), RDA-004 (plan gratuito), RDA-021 (día 0 y retroceso)
- **Iteración:** [06-02](../10_epicas/epica-06-mantencion-respaldos/iteracion-06-02-orden-de-mantencion-diaria.md); decisiones D1 a D6 en [bitacora-06-02-decisiones](../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-02-decisiones.md)

**Contexto:** el plan gratuito de PythonAnywhere tiene un solo worker, sin hilos ni Celery, y una tarea programada diaria que se detiene si no se renueva [documento: RDA-004, RDA-009; dicho]. El 2026-12-03 se descartó esa tarea y el registro de métricas pasó a la primera visita del día de Chile al panel, como única excepción a la regla 5 de `AGENTS.md` («GET nunca escribe»). La purga de eventos nunca se ejecuta (no hay quien la llame) y el respaldo de los días 1 y 15 necesita un disparador. Ambos pasos, puestos en esa misma visita, **amplían la excepción**: la purga borra filas, el respaldo escribe un archivo y un evento y corre un volcado de `mysqldump` dentro de la petición, lo que la regla 8.10 («ninguna tarea periódica ni operación lenta corre en el ciclo de una petición») prohíbe. Sin una RDA, la tarea contradice reglas aceptadas y `AGENTS.md`, sección 11, manda detenerse. El volcado de hoy no está medido (referencias: restauración de 6,2 s en la réplica [documento: 04-04]; peticiones de respaldo de 0,861 s y 1,994 s en noviembre [documento: respaldo.md]).

**Decisión:**

1. **Disparador.** La primera visita autenticada del día de Chile al panel (`dashboard`, GET) ejecuta la orden de mantención diaria, con tres pasos **independientes y en este orden**: métricas, purga de eventos y respaldo. Las visitas siguientes del mismo día no los repiten. La orden `mantencion_diaria` hace lo mismo desde una consola.
2. **Excepción a la regla 5.** La mantención escribe, como mucho, una fila de `HistorialBD` por día de Chile (ya vigente), borra los eventos anteriores a la retención (hoy 365 días) y, los días 1 y 15 en hora de Chile, genera un respaldo (archivo en `backups/` y evento `respaldo_generado` sin usuario). **El panel es la única vista que escribe por GET**: `estadisticas_bd` deja de hacerlo en la 06-02. No se agregan otras excepciones sin una decisión del desarrollador.
3. **Excepción a la regla 8.10 con tope.** El volcado corre dentro de la petición, con un **tope de tiempo**: si lo pasa, se corta, se borra el `.sql` parcial, se registra y el corte queda pendiente. El tope y el umbral aceptable de la primera visita **los fija el desarrollador después de medir** (al menos 10 corridas del volcado en la réplica y un dato en producción el día 0): `PENDIENTE_DESARROLLADOR`, no se inventan aquí. La excepción no cubre otras operaciones lentas (por ejemplo, la restauración desde la pantalla, que sigue en la lista de propuestas del registro).
4. **Ponerse al día.** Si nadie abre el panel el 1 o el 15, el respaldo de ese corte se hace en la primera visita posterior. Cuántos intentos por día de Chile se permiten si el volcado se corta, y cómo se marca «este corte ya se respaldó»: `PENDIENTE_DESARROLLADOR` (puntos de diseño de la 06-02).
5. **Aislamiento.** Cada paso tiene su propio manejo de error: un fallo se registra con `logger.exception` y no impide los otros ni rompe el panel (captura amplia permitida por la regla 8.4 porque el código no puede fallar hacia el usuario).
6. **Registro.** Inicio, fin, resultado de cada paso, tiempo y CPU van a `server.log` (`pedidos.mantencion`); los respaldos automáticos dejan además `respaldo_generado` sin usuario. **Sin tipos de evento nuevos y sin migración** (RDA-008 no cambia). Esto reemplaza en parte a RDA-009, que decía «tabla de eventos».
7. **Sin aviso en la 06-02.** Los días sin ejecución y la antigüedad del último respaldo se ven en la pantalla de la 06-04; un aviso por correo, si se quiere, es de la Épica 11.
8. **AUD-01-007** (escritura de mantenimiento dentro de las vistas de lectura) queda **aceptada con excepción** por esta RDA y la RDA-009: la del panel se conserva y la de `estadisticas_bd` se retira.
9. **`AGENTS.md`.** Las reglas 5 y 8.10 y sus líneas 50 y 199 deben reflejar esta RDA; los edita el desarrollador (textos propuestos en [bitacora-06-02-decisiones](../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-02-decisiones.md)). Mientras no lo haga, el documento contradice esta RDA y la ejecución de la 06-02 no debe empezar.

**Alternativas consideradas:**

- **Tasks de PythonAnywhere:** descartadas el 2026-12-03 (RDA-009): se detienen si no se renuevan.
- **Hilos o Celery:** no disponibles en el plan gratuito [dicho].
- **D1 B · Disparar purga y respaldo con un POST diferido desde JavaScript, después de cargar el panel** (descartada el 2026-12-03): agrega una ruta bajo `api/`, JavaScript y pruebas, y no libera al único worker mientras corre el volcado [inferido].
- **D1 C · Solo manual, sin disparo automático** (descartada el 2026-12-03): contradice el objetivo de la Épica 06 («que el mantenimiento ocurra solo»); la orden manual se conserva igual como herramienta.
- **D6 B · Otra «Actualización» de la RDA-009 en vez de una RDA** (descartada el 2026-12-03): una excepción a dos reglas de `AGENTS.md` merece su propia RDA y no quedar dentro de la de las métricas [inferido].
- **D6 C · Sin RDA si el disparo diferido cumpliera la regla 5** (descartada el 2026-12-03): dependía de D1 B, que se descartó.

**Consecuencias:**

- Se gana: no hay tarea que renovar ni vigilar; un solo punto de disparo, que además es fácil de reemplazar cuando el sistema cambie de plataforma (esa migración, incluida la idea «Épica 15 → AWS», es una **intención del desarrollador, no una decisión ni un plan documentado**; si se concreta, hará falta una RDA que reemplace en parte a la RDA-022).
- Se pierde: «GET nunca escribe» y «nada lento en la petición» tienen, desde ahora, una excepción documentada. Los días 1 y 15 la primera visita espera el volcado y el único worker queda ocupado.
- Riesgos que quedan abiertos: reintentos del volcado cortado en cada visita; la marca de «ya se respaldó» depende de que se escriba el evento, y `registrar_evento` absorbe sus propios errores; el tope compartido con el botón web podría cortar respaldos manuales; la rotación por cantidad (5) puede empujar fuera un respaldo manual hasta la 06-03.
- Se vigila: el tiempo de la primera visita del día (criterio de la Épica 06, que sustituye al de CPU contra los 100 segundos, que no aplica a la web app) y la CPU de las ejecuciones manuales en consola, contando los procesos hijos. Las automatizaciones de la Épica 11 se disparan igual (RDA-009); su umbral de tiempo sigue `PENDIENTE_DESARROLLADOR`.
- Las pruebas nunca ejecutan `mysqldump`: reemplazan la función que lo lanza, como R6c.

**Actualización 2026-12-05 (decisión del desarrollador, dicha por él en el chat):** los logs de PythonAnywhere (`server.log`, `error.log` y `access.log`) **no son una prueba fiable** de que la mantención corrió. **La prueba es la fila de `HistorialBD` del día de Chile y su hora**, que solo crea el paso `metricas` (`pedidos/mantencion.py`).

- **Por qué.** El 2026-12-05, la primera visita automática real dejó **146 filas** (la del día, creada a las 13:17:24 de Chile) y la segunda visita no creó otra, pero **ningún log** (rotados incluidos) tiene una línea de `mantencion_diaria`. Un control lo muestra: el respaldo del botón del 2026-12-04 a las 15:12 existe como archivo, y ni su petición ni el mensaje «Respaldo antiguo eliminado» de su rotación aparecen en esos logs. Los logs de la consola de PythonAnywhere son incompletos o van atrasados [inferido] ([evidencia-06-02](../10_epicas/epica-06-mantencion-respaldos/evidencia-06-mantencion-respaldos/evidencia-06-02.md), sección 5).
- **Qué cambia.** (1) Punto 6 (**Registro**): lo que la aplicación escribe en `server.log` (`inicio`, resultado de cada paso, `fin`, `WARNING` del tope y del umbral) sigue igual, pero queda como **complementario**: sirve para diagnosticar cuando está, y que falte **no prueba** que la mantención no corrió. (2) «**Se vigila** el tiempo de la primera visita del día»: no se puede vigilar por logs. Hasta que exista otra forma (la pantalla de la 06-04 y, si se quiere, el correo de la 11-01), solo consta el tiempo de la orden manual (2,86 s el día 0). El `WARNING` del umbral de 5 s también depende de los logs: no hay garantía de verlo.
- **Qué no cambia.** El disparador (la primera visita del día de Chile al panel), la excepción a las reglas 5 y 8.10, los tres pasos independientes, el tope de 15 s y el umbral de 5 s, y la ausencia de tipos de evento nuevos. No contradice lo decidido: precisa **qué cuenta como evidencia** de que corrió.
- **Consecuencia.** La 06-02 se cerró `Terminada` el 2026-12-05 con la fila de `HistorialBD` como evidencia principal y la salvedad de que **no consta el tiempo de la primera visita web**. La 06-04 debe leer la «última mantención» **desde la base** (la fila de `HistorialBD`), no desde los logs.

## RDA-027 · Respaldos en el servidor: rotación en dos cajones y medición del disco de solo lectura

- **Fecha:** 2026-12-05
- **Estado:** Aceptada (decisión del desarrollador, dicha por él en el chat el 2026-12-05; D1 a D7 y P12 = B de la 06-03)
- **Relacionadas:** RDA-008 (inventario cerrado de eventos: **no cambia**), RDA-026 (la rotación corre dentro del paso de respaldo de la primera visita del día; **sin excepción nueva**; cierra el riesgo de «la rotación por cantidad puede empujar fuera un respaldo manual hasta la 06-03»), RDA-004 (plan gratuito, 512 MiB), RDA-002 (los volcados traen datos personales), RDA-021 (día 0)
- **Iteración:** [06-03](../10_epicas/epica-06-mantencion-respaldos/iteracion-06-03-gestion-del-disco.md); redacción en [bitacora-06-03-redaccion](../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-03-redaccion.md)

**Contexto:** la rotación por cantidad (los 5 más recientes por fecha de modificación) borró entre el 2026-12-04 y el día 0 de la 06-02 los tres respaldos del 2026-12-01, incluido el primero de ese corte, empujados por tres respaldos nuevos. Además, el plan de trabajo (0.2 y 6.3) y AUD-01-014 pedían «reducir» la retención a dos o tres volcados, y la definición de la Épica 06 pedía retener más. La decisión de conservar cinco volcados (2026-10-20) era provisoria y nunca fue una RDA. La cuota del plan es de 512 MiB.

**Decisión:**

1. **Rotación en dos cajones.** Rotan los respaldos con nombre `respaldo_dd-mm-aaaa_HH-MM-SS.sql`, ordenados por la fecha y la hora del nombre. **Cajón 1:** los 5 más recientes. **Cajón 2:** por cada corte (día 1 y 15) de los últimos 90 días, el primer respaldo no vacío con fecha igual o posterior al corte (la misma lógica de la marca de la mantención). El cajón 2 se borra solo por antigüedad. Con el volcado de hoy son unos 11 o 12 archivos, cerca del 3,5 % de 512 MiB.
2. **Lo que no se reconoce no se cuenta ni se borra.** Cualquier archivo de `backups/` que no calce con ese nombre (incluidos volcados hechos a mano con otro nombre) queda fuera de la rotación. El respaldo `emergencia_` mantiene su regla: fuera de la rotación y solo el último.
3. **Medición del disco de solo lectura.** Una función mide `backups/`, `media/` y `media/referencias/` (esta última dentro de `media/`), con un tope de tiempo, y la orden `python manage.py medir_disco` la muestra. No escribe en la base, no deja evento nuevo (RDA-008), no migra y no escribe líneas de registro en el camino normal. **No corre en la mantención diaria**; la pantalla que la muestra es de la 06-04.
4. **Umbrales y base.** Amarillo desde el 70 % y rojo desde el 85 % de 512 MiB, comparados con enteros. El porcentaje se calcula sobre **lo medido más una «base fija»** (el código, el entorno y la caché, que la orden no recorre), constante que se fija con una medición del día 0. Mientras la base fija no tenga valor, la orden **no calcula el nivel**: muestra lo medido, avisa que es un piso y no entrega un «normal» falso. Los registros de PythonAnywhere no se miden (V2) y no se afirma si la base MySQL cuenta contra la cuota (V1).
5. **`media/referencias/`** solo se mide: no se borra, no se comprime y no se limita.
6. **`HistorialBD` no se purga** (el gráfico anual usa todo el historial); la retención de los registros de eventos ya la cubre la purga de la 06-02.
7. **La restauración dentro de la petición** queda fuera de esta decisión y va a la Épica 14.
8. **Criterio de término de la Épica 06.** «El uso de disco tiene un umbral vigilado por la orden de mantención» pasa a: el umbral lo calcula `medir_disco` y lo muestra la 06-04.

**Alternativas consideradas:**

- **Reducir a dos o tres volcados** (plan 0.2 y 6.3, AUD-01-014): descartada; no protege el primer respaldo de cada corte.
- **Conservar 5 por cantidad:** descartada; es el defecto que borró los tres respaldos del 2026-12-01.
- **Un evento al cruzar un umbral** (plan 6.3): descartada; RDA-008 cierra el inventario y agregar un tipo es una migración.
- **Medir en la mantención diaria:** descartada; sin evento, sin tabla y con logs poco fiables no habría dónde dejar el resultado.
- **Calcular el porcentaje solo sobre lo medido** (D2 al pie de la letra) y **sobre todo el proyecto** (`BASE_DIR`): descartadas (P12 = B); con las cifras del 2026-10-20, lo medido era ≈ 1,8 % de 512 y la cuenta usaba el 35 %, así que los umbrales no habrían avisado a tiempo.

**Consecuencias:**

- Se gana: ningún respaldo de corte desaparece por el simple paso de los clics; la rotación es una función pura, probada en sus bordes; el uso del disco se puede consultar sin tocar nada.
- Se pierde: la retención en el servidor sube de 5 a unos 12 volcados; un volcado hecho a mano con otro nombre ya no se rota y hay que borrarlo a mano; la medición es un piso y depende de una constante (la base fija) que hay que revisar cuando cambien las dependencias.
- Se vigila: el tamaño del volcado (creció 13,7 % entre el 2026-10-20 y el 2026-12-03); la cuota y si la base cuenta contra ella (V1); y que el cajón 2 pueda quedar protegiendo un respaldo malo (no se valida su contenido; el protocolo de `respaldo.md` sigue verificando cada respaldo descargado).
- Retroceder el código a `v6.2-mantencion-diaria` hace que la rotación vieja borre los archivos del cajón 2 en el primer respaldo: descarga antes los que quieras conservar.

**Nota del 2026-12-05 (fase 2 de la 06-03; la decisión no cambia):**

- **Constantes fijadas.** Tope de tiempo de la medición: **2,0 s** (dicho por el desarrollador; la réplica midió 0,155 s en frío y 0,012 a 0,014 s en caliente, 11 corridas; en producción no se cronometró la orden). Base fija: **205.172.438 bytes** = uso del panel (216.084.480 B = `du -sk ~`, 211.020 KiB) − total medido (10.912.042 B), producción con `v6.2`, 20:24 UTC. Con ellas, ese día da 40,2 % de 512 MiB, nivel «normal».
- **V1 y V2 resueltas** (las que el punto 4 de la decisión dejaba sin afirmar): la base MySQL (2,48 MB) **no** cuenta contra la cuota y los registros de `/var/log` (800 KiB) tampoco: el panel coincide con `du` del directorio personal más `/tmp`. El panel rotula «MB» pero **cuenta en MiB**.
- **Un recorrido incompleto (por el tope o por una carpeta ilegible) no declara nivel**: precisa el «no entrega un “normal” falso» del punto 4; no cambia lo decidido.
- **Se mantiene la regla de revisión** de «Se pierde»: la base fija se recalibra en cada despliegue si el panel y *(base fija + medido)* difieren en más de 2 MiB. Aviso: la orden suma bytes aparentes y `du` y el panel cuentan bloques; subestima unos 2 KiB por archivo chico de `media/` [inferido]; no se cambió el código.
- **Texto de `AGENTS.md`, sección 4** («512 MiB de disco compartidos entre archivos y MySQL»): ya no es exacto; propuesta en [bitacora-06-03-fase-2](../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-03-fase-2.md).

## RDA-028 · Módulo de base de datos (06-04): tres bloques en un despliegue, lectura del disco en la petición y descarga de respaldos por GET

- **Fecha:** 2026-12-05
- **Estado:** Aceptada (decisión del desarrollador, dicha por él en el chat el 2026-12-05; D1 a D7 de la 06-04)
- **Relacionadas:** RDA-007 (**excepción puntual**), RDA-002 (los volcados traen datos personales), RDA-008 (inventario cerrado de eventos: **no cambia**), RDA-026 (la mantención y la «última mantención» desde `HistorialBD`), RDA-027 (rotación y medición del disco: **no cambian**), RDA-021 (día 0 y retroceso), RDA-004 (plan gratuito)
- **Iteración:** [06-04](../10_epicas/epica-06-mantencion-respaldos/iteracion-06-04-rediseno-del-modulo-de-base-de-datos.md); redacción y alineación en [bitacora-06-04-redaccion](../99_bitacora/epica-06-mantencion-respaldos/bitacora-06-04-redaccion.md)

**Contexto:** la 06-04 rediseña el módulo de base de datos en tres bloques de solo lectura: (A) la pantalla de estadísticas, (B) una orden que cuenta los pedidos duplicados históricos y (C) la lista de respaldos con descarga. Tres cosas chocan con reglas vigentes: la RDA-007 manda «un despliegue, un propósito»; la regla 8.10 de `AGENTS.md` prohíbe operaciones lentas dentro de una petición y la pantalla mide el disco (0,047 a 0,363 s medidos **en consola** el día 0 de la 06-03; dentro de una petición no se midió); y la regla 8.5 reserva GET para lecturas, mientras que la descarga entrega volcados con datos personales. Antes, para bajar un respaldo existente había que generar otro (cada uno empuja el cajón 1) o entrar a la pestaña Files de PythonAnywhere.

**Decisión:**

1. **Un despliegue, tres bloques.** Los bloques B, A y C (en ese orden) se ejecutan en tres tandas, con **un commit por bloque**, y se despliegan juntos con **una sola etiqueta** (propuesta `v6.4-modulo-bd`; retroceso `v6.3-gestion-disco`). Es una **excepción puntual a la RDA-007**, solo para la 06-04. El retroceso **por bloque** es un `git revert` del commit del bloque y un despliegue nuevo; el retroceso total vuelve a la etiqueta anterior.
2. **Medición del disco en la petición.** La pantalla de estadísticas llama a `disco.medir_disco` (sin recalcular nada, sin consultar la base) con su tope de 2,0 s. Si la medición queda incompleta, **no declara nivel**. El **umbral de tiempo** de la medición dentro de la petición queda **abierto hasta el día 0** (`PENDIENTE_DESARROLLADOR`; propuesta: 1,0 s, tras cinco aperturas leyendo la pestaña Red). Si lo pasa, rige la escalera de la iteración (caché local, botón «Medir ahora», quitar el bloque).
3. **Texto de la regla 8.10** (lo aplica el desarrollador en `AGENTS.md`; este documento no lo edita): «Una **lectura de solo lectura con tope de tiempo**, visible solo para un superusuario y que no se repite por sí sola (la medición del disco en la pantalla de la base de datos, RDA-028) no cuenta como operación lenta; su tiempo dentro de la petición se mide en el día 0 de la iteración que la agrega.» Hasta que se aplique, esta RDA es la referencia.
4. **Descarga de respaldos.** Un GET solo para superusuario, que **no escribe** nada. El nombre debe cumplir, con `fullmatch` y en ASCII, el patrón `(respaldo|emergencia)_dd-mm-aaaa_HH-MM-SS.sql` con fecha y hora reales (**el respaldo `emergencia_` también se descarga**) **y** estar entre los archivos regulares de `backups/` (el listado real, que incluye los `emergencia_`); la ruta se arma con el nombre del listado, nunca con el texto recibido. Cualquier fallo responde el mismo 404. Cabecera `Cache-Control: no-store` y una línea `INFO` complementaria (los logs de PythonAnywhere no son prueba fiable, RDA-026).
5. **Duplicados históricos.** Una orden de gestión de solo lectura **cuenta** pedidos con el mismo cliente, los mismos ítems (producto y cantidad) y hasta 60 s de diferencia. **Nunca borra**: borrar es con confirmación del cliente, caso por caso, y queda fuera. La evidencia lleva conteos, nunca datos de clientes. El conteo es un piso (los duplicados ya borrados no aparecen).
6. **Última mantención y último respaldo.** La «última mantención» y los días sin fila salen de `HistorialBD`; el «último respaldo» sale de la fecha del nombre del archivo, con alerta sobre 16 días.

**Alternativas consideradas:**

- **Un despliegue por bloque** (descartada por D1: tres etiquetas y tres ventanas para tres cambios de solo lectura relacionados).
- **Descarga solo de `respaldo_…`** (D3 literal; descartada por D5): dejaba sin enlace el respaldo de emergencia, que es la copia previa a una restauración y se conserva solo el último.
- **Descarga por POST con un evento nuevo** (descartada por D3 y por RDA-008: un tipo de evento nuevo es una migración Clase 1 y obliga a estimar de nuevo el crecimiento).
- **Medir el disco solo desde la consola** (descartada: la 06-03 entregó la función para que la 06-04 la mostrara).
- **Mostrar los duplicados en la pantalla** (descartada: una operación que crece con la tabla, dentro de una petición con un solo worker, sin beneficio; va en una orden).

**Consecuencias:**

- Se gana: ver el disco, el último respaldo real y la mantención sin consola; bajar un respaldo que ya existe (incluido el de emergencia) sin generar otro; saber cuántos duplicados hubo.
- Se pierde: un retroceso **parcial** no es instantáneo (es un despliegue nuevo) y, si algo falla el día 0, el retroceso total quita también lo que sí funciona. **No quedará rastro de quién descargó un volcado** (D3 y RDA-008; la línea `INFO` es complementaria); un evento «respaldo descargado» sería otra decisión (migración Clase 1). Un superusuario con sesión abierta puede bajar **todos** los volcados, incluidos los antiguos, que pueden contener datos ya borrados (RDA-002).
- Se vigila: el tiempo de la petición de la pantalla (día 0); el número de superusuarios (por contar el día 0); que ningún 200 de la descarga entregue un nombre que no esté en `backups/` (motivo de retroceso inmediato del bloque C).

**Qué no cambia:** la rotación en dos cajones y que `emergencia_` queda fuera de ellos y se conserva solo el último (RDA-027, D3 de la 06-03); el inventario cerrado de eventos (RDA-008); la mantención diaria y su excepción (RDA-026); la regla 8.5 salvo lo ya dicho (una vista que solo entrega un archivo existente lee y no escribe); no hay migración ni tipos de evento nuevos; AUD-02-024 **sigue abierto** (la copia fuera del servidor es de la Épica 14).

## RDA-029 · Política de neto, IVA y bruto: el catálogo guarda el neto, la cotización es neta y el pedido nace bruto

- **Fecha:** 2026-12-07
- **Estado:** Aceptada (decisión del desarrollador, dicha por él en el chat el 2026-12-07, con las respuestas del dueño; **los puntos 8 y 9 siguen abiertos**: `PENDIENTE_DESARROLLADOR`)
- **Relacionadas:** RDA-003 (**no cambia**: sin cambios de Clase 3), RDA-024 (la implementación va en la Épica 14), RDA-017 y RDA-030 (el candado de precio depende del rol), **reemplaza en parte** la respuesta a del 2026-11-18 («el valor de venta queda neto») y la decisión **D1 A de la 14-02** («al reabrir se copia el precio histórico»)
- **Reglas de negocio:** `logica-de-negocio.md`: GEN-02, PED-03, PED-06, ITM-03, ITM-04, ITM-06, PAG-05, COT-02, COT-05, COT-06, PRC-01, PRC-02

**Contexto:** hoy hay tres versiones de «neto» que no calzan (brecha B-01). El catálogo guarda el neto y calcula el bruto (`models.py:143-159`); la cotización se llama «neta» (`models.py:225`; `cotizacion_form.html:263`) pero sus ítems se cargan con el precio **bruto** (`cotizacion_form.html:145`), y el PDF dice que el total «ya incluye IVA» (`cotizacion_pdf.html:312`). Al convertir, el pedido toma `valor_venta = valor_total` sin IVA (`views.py:1056`). El dueño respondió el 2026-11-18 que la cotización es neta y que el pedido queda neto, pero con el sobrepago prohibido (respuesta 6) el último abono de un cliente que paga el total con IVA se rechazaría (brecha B-02). El 2026-12-07 el dueño aclaró que **el cliente final paga el total con IVA**.

**Decisión:**

1. **El catálogo guarda el neto.** El valor neto es obligatorio y mayor que cero; el IVA (19 %, redondeado al peso) y el bruto se calculan al guardar y no se editan. No cambia el modelo: la obligación va en el formulario (GEN-07).
2. **El pedido trabaja en bruto.** Los ítems de un pedido se cargan con el **precio bruto** del catálogo y `valor_venta` es el total **con IVA**. Lo que el cliente paga es ese total; el saldo y el sobrepago (PAG-05) se calculan sobre él.
3. **La cotización trabaja en neto.** Los ítems de una cotización se cargan con el **precio neto**. El PDF y la pantalla muestran **neto, IVA y total bruto**, como una factura chilena. `Cotizacion.valor_total` sigue siendo el neto.
4. **Al convertir, el pedido nace bruto:** `valor_venta` = neto + IVA de la cotización. **El total del pedido puede diferir en $1 o $2 del bruto que muestra el PDF**, porque el pedido suma líneas redondeadas una por una (ITM-06) y el PDF calcula el IVA sobre el neto total. El dueño aceptó esa diferencia.
5. **Redondeo por línea.** El subtotal de cada línea se redondea al peso y el total es la suma de las líneas redondeadas, en pantalla y, para el operador, en la validación del servidor (RDA-030). No hay valor de venta distinto de la suma (PED-03).
6. **Reabrir un pedido usa el precio actual del catálogo** (bruto) y el servidor **recalcula el total** con esos precios. **Revierte la D1 A de la 14-02** (copiar el precio histórico). Los pagos siguen sin copiarse.
7. **El aviso de descuento sobre el 15 %** (Épica 08) compara el precio del ítem con el precio del catálogo en la **misma base que muestra la pantalla** (bruto en pedidos, neto en cotizaciones). Como bruto y neto difieren por un factor constante, el porcentaje es el mismo salvo $1 de redondeo.
8. **Punto abierto: cómo se arman los ítems del pedido convertido.** Al convertir, cada ítem de la cotización está en neto y el pedido necesita ítems en bruto cuya suma dé el `valor_venta`. Alternativas: (A) tomar el `valor_bruto` vigente del catálogo para cada producto (el pedido podría no calzar con lo cotizado si el precio del catálogo cambió); (B) calcular `neto del ítem × 1,19` redondeado por línea (calza con lo cotizado, con la diferencia de $1 o $2 de la decisión 4). Recomendada: **B**. `PENDIENTE_DESARROLLADOR`.
9. **Punto abierto: cotizaciones antiguas.** Las cotizaciones ya guardadas se cargaron con precios brutos bajo un rótulo «neto»; su `valor_total` y sus ítems no son comparables con las nuevas. Hay que decidir si se muestran como están, con una nota, o si se contabilizan en la réplica antes de cambiar el rótulo. `PENDIENTE_DESARROLLADOR` (conteo en la réplica, solo lectura).

**Alternativas consideradas:**

- **El pedido queda neto, con el IVA aparte** (respuesta a del 2026-11-18): descartada el 2026-12-07 porque el cliente paga con IVA y el sobrepago prohibido rechazaría el último abono; además obliga a explicar dos totales en pantalla.
- **La cotización y el pedido en bruto**: descartada por el dueño; la cotización debe verse como una factura chilena (neto, IVA, total).
- **Guardar el IVA en cada ítem**: descartada; exigiría columnas nuevas y no aporta, el IVA se calcula.
- **Mantener el precio histórico al reabrir** (D1 A de la 14-02): descartada por el dueño; el pedido reabierto debe salir con precios vigentes.
- **Cambiar el IVA a redondeo comercial** (mitades hacia arriba): fuera de alcance; la diferencia es de $1 y ya se aceptó en la D1 de la 02-02.

**Consecuencias:**

- Se gana: un solo criterio entre cotización, PDF y pedido; el saldo coincide con lo que paga el cliente; el sobrepago se puede prohibir sin rechazar el último abono.
- Se pierde: el total de un pedido convertido puede diferir en $1 o $2 del PDF; reabrir un pedido ya no reproduce el precio de entonces, y una prueba de la 14-02 (`test_duplicar_items.CopiaTests`) fija el comportamiento anterior y deberá cambiar.
- A vigilar: las cotizaciones antiguas (decisión 9); que el servidor y `index.js` redondeen igual (`index.js:568`, `:633`); que la iteración de cotizaciones y la de reabrir no se redacten antes de resolver los puntos 8 y 9. **Sin migración.**
- Esta RDA **no** cambia el candado de precio ni la validación del operador: esas van en la Épica 08 y en la RDA-030.

## RDA-030 · Permisos del operador: matriz por área, validación en el servidor y evento de cambio de precio

- **Fecha:** 2026-12-07
- **Estado:** Aceptada (decisión del desarrollador, dicha por él en el chat el 2026-12-07, con las respuestas del dueño; **el punto 7 sigue abierto**)
- **Relacionadas:** **enmienda la RDA-017** (el operador deja de hacer «todo el trabajo diario»), **enmienda la RDA-008** (el inventario cerrado pasa de 16 a 17 eventos), RDA-003 (excepción de Clase 1 autorizada el 2026-12-07), RDA-029 (precios y total), RDA-023 (clientes)
- **Reglas de negocio:** `logica-de-negocio.md`: USR-02, ITM-02, ITM-03, PED-05, PRC-03, CLI-02, EVT-05
- **Épica:** 09 (09-01, control de acceso centralizado)

**Contexto:** la RDA-017 definió dos roles (superusuario y operador) y dijo que el operador podía hacer todo el trabajo diario, salvo la base de datos y los usuarios, y `producto.md` (sección 4) repite que el operador gestiona productos. El 2026-11-18 el dueño había respondido que «cualquier usuario edita precios». El 2026-12-07 cambió esas dos cosas: el precio de un ítem y el catálogo son solo del superusuario, y el operador no elimina nada. Hoy ninguna restricción existe: productos (incluida la creación rápida, `views.py:1218-1245`), clientes, pagos y pedidos son solo `@login_required`, y los precios de los ítems se guardan tal como llegan (`views.py:251-252`, `:352-353`, `:923-924`, `:976-977`). Hay un solo usuario, superusuario, así que mientras no exista la Épica 09 nada de esto cambia en producción.

**Decisión:**

1. **Matriz de permisos.** (Detalle en `logica-de-negocio.md`, USR-02.)
   - **Operador:** ve el panel, las estadísticas y el **panel financiero**, y el trabajo semanal; crea y edita pedidos, cambia su estado y los reabre; **no elimina pedidos**; registra y edita pagos (*inferido, ver punto 7*) y **no los elimina**; lista, crea y edita clientes y **no los elimina**; **solo ve** los productos (no los crea, ni siquiera con la creación rápida, ni los edita ni los elimina); crea, edita y convierte cotizaciones; **no entra** a la base de datos, a la gestión de usuarios ni al admin de Django.
   - **Superusuario:** todo lo anterior, más editar los precios de los ítems, crear, editar y eliminar productos, eliminar pedidos, pagos y clientes sin historial, y los módulos de base de datos, usuarios y admin.
2. **Se aplica en la interfaz y en el servidor.** Ocultar un botón no basta: cada vista comprueba el rol. El control de acceso se centraliza en la 09-01 (un solo lugar que decide quién puede qué), no vista por vista. **Sin tocar los modelos** (BD-01).
3. **El precio del ítem lo edita solo un superusuario.** La interfaz bloquea el campo con el candado de la Épica 08. Para un **operador**, el servidor **valida** al crear o editar un pedido o una cotización que cada `precio_unitario` sea el del catálogo (en la base que corresponde, RDA-029) y que el total sea la suma de las líneas redondeadas; si no, rechaza y vuelve a mostrar el formulario con lo escrito. Para un **superusuario** el servidor sigue sin verificar nada. Esto es una **excepción a la sección 9 de `AGENTS.md`** («nunca se confía en los datos que calcula el navegador»): el superusuario es el único que puede dar un precio distinto del catálogo, y por eso no se le verifica; el texto de `AGENTS.md` se matiza en consecuencia.
4. **El cambio de precio de un producto queda registrado.** Un tipo de evento nuevo (propuesta de nombre: `producto_precio_modificado`) que se escribe cuando cambia el valor neto de un producto. Guarda quién (el usuario del evento) y el número del producto; **no guarda el precio** (regla 7.4 de `AGENTS.md`, EVT-02). El inventario de eventos pasa de 16 a **17**.
5. **Excepción a «sin tocar modelos».** Agregar el tipo de evento cambia las `choices` de `RegistroEvento.tipo` (`models.py:326-343`): es una **migración de Clase 1** (sin `ALTER`). Es la **única excepción** autorizada el 2026-12-07. La iteración debe correr `sqlmigrate` y confirmar que no emite SQL de tabla (`AGENTS.md`, sección 11), y estimar de nuevo el crecimiento de la tabla (RDA-008); se espera un volumen mínimo.
6. **Las vistas nuevas parten cerradas.** Toda vista nueva lleva `@login_required` y, si corresponde, la comprobación de rol; la prueba de inventario de rutas (`test_acceso.InventarioRutasTests`) debe cubrir la matriz.
7. **Puntos abiertos:** (a) si el operador puede **eliminar una cotización** (hoy cualquiera puede, `views.py:1018-1024`); (b) si el operador puede **editar un pago** (la matriz lo da por permitido por inferencia); (c) qué hace el servidor ante un precio de ítem en $0 o negativo (A-01). `PENDIENTE_DESARROLLADOR` / `PENDIENTE_CLIENTE`, a resolver al redactar la iteración.

**Alternativas consideradas:**

- **Grupos y permisos por modelo de Django**: descartada otra vez (RDA-017: con dos roles basta el indicador `is_superuser`).
- **Solo ocultar los botones**: descartada; un operador con una petición escrita a mano saltaría la restricción.
- **Validar el precio de todos los usuarios**: descartada; el superusuario es el único que puede dar un precio distinto del catálogo y por eso no se le verifica.
- **Un campo `creado_por` en el producto, o una tabla de historial de precios**: descartada ahora por ser Clase 2 o más y por la regla de no tocar modelos; el evento basta para saber quién y cuándo.
- **Registrar el precio anterior y el nuevo en el evento**: descartada por la regla de solo identificadores (EVT-02).

**Consecuencias:**

- Se gana: el dueño controla los precios y el catálogo; el operador no puede borrar historial por error; un cambio de precio de catálogo deja rastro.
- Se pierde: el operador no puede crear un producto al vuelo desde el formulario del pedido (la creación rápida pasa a ser solo del superusuario); la validación del precio exige que el servidor y `index.js` redondeen igual.
- A vigilar: la sección 9 de `AGENTS.md` quedó matizada con esta excepción (el desarrollador la edita); la prueba `test_pedidos.CrearPedidoTests.test_el_precio_lo_envia_el_navegador` fija que el servidor acepta cualquier precio y debe seguir cubriendo al superusuario; `producto.md` (sección 4) y la RDA-017 hay que actualizarlos con una línea que remita a esta RDA; cualquier evento nuevo fuera del inventario necesita su propia RDA.
- La RDA-017 y la RDA-008 recibieron su actualización con fecha 2026-12-07 (remiten a esta RDA).

**Actualización 2027-01-01 (redacción de la 09-01, decisiones del desarrollador):** esta RDA prevalece sobre la definición de la Épica 09 (D1, 2026-12-31). El punto 3 se precisa: al editar, el operador **conserva los precios guardados** y el catálogo se exige solo a líneas nuevas (D2); se valida contra el precio que hoy propone la pantalla, **con IVA también en cotizaciones**, hasta implementar la RDA-029 (D3). El punto 7 queda **resuelto**: (a) el operador **no** elimina cotizaciones y (b) sí edita pagos (D5); (c) guarda $0 solo si el catálogo es $0 o la línea ya estaba, y un precio negativo se rechaza; al superusuario no se le valida (D4). Una ruta prohibida responde 403 (D6). La pantalla redondea cada línea con enteros y el servidor con `Decimal`, mitades hacia arriba (D7).

**Actualización 2027-01-01 (ejecución de la 09-01, decisiones del desarrollador):** para un operador, el punto 3 rechaza además las cantidades de 0 o menos (P1) y un precio negativo aunque ya esté guardado (P2). Al superusuario no se le valida y no cambia la regla de «Unitario» de ITM-05. El admin de Django queda como está: a un operador lo lleva a su propio acceso (302) y no a un 403.

## RDA-031 · Cotizador por medidas en el módulo de cotizaciones: descuento global en vez de escala de precios, columnas nulas y Épica 10 ampliada

- **Fecha:** 2026-12-13
- **Estado:** Aceptada (decisión del desarrollador, dicha por él en el chat el 2026-12-13, con las respuestas del dueño del mismo día). Al redactar la iteración **10-03** (2026-12-13) se resolvieron A-10 y la mayor parte de A-12; queda abierto si el dato reemplaza el aviso del 15 % en pedidos (Épica 08).
- **Relacionadas:** RDA-003 (**no cambia**: solo Clase 2), RDA-029 (cotización neta y pedido bruto: **no cambia**), RDA-030 (el descuento es solo del superusuario), RDA-024 (por qué no va en la Épica 14), RDA-023 (antecedente: también amplió la Épica 10), RDA-015 (la lógica nueva nace en servicios si la 07-02 ya existe)
- **Reglas de negocio:** `logica-de-negocio.md`: COT-08 a COT-12, BD-01, PED-03, ITM-03, PRC-01

**Contexto:** el dueño usa un cotizador propio en HTML («Manza Gráfica · Cotizador») para responder en el mesón cuánto cuesta un trabajo, sin generar PDF. Calcula la superficie con ancho y alto en centímetros, aplica una **escala de precios por volumen** («tramos»: el precio por m² baja según el tamaño), un descuento en porcentaje y un «IVA adicional», y guarda todo solo en el navegador. El 2026-12-13 el dueño aceptó que el módulo de cotizaciones asuma ese rol y además genere el PDF. Tres cosas chocan con lo vigente: **BD-01** («las reglas nuevas no tocan los modelos», única excepción EVT-05); la escala exigía una **tabla nueva** no planificada; y crear una cotización exige un cliente con RUT válido (CLI-01), lo que frena la consulta en el mesón. Además, la tarea no cumple el criterio de mejora puntual de la RDA-024: cambia el flujo de creación de cotizaciones, toca `index.js` (compartido con los pedidos) y el modelo.

**Decisión:**

1. **El módulo de cotizaciones asume el cotizador.** Calcula superficie, precio y totales **sin cliente**; el cliente con RUT se pide solo para **guardar** (folio, COT-07) o **generar el PDF** (COT-08). No se crea un cliente genérico.
2. **Sin escala de precios por volumen.** El precio por m² es el **neto del catálogo**, uno por producto. **No se agrega ninguna tabla.** La escala la reemplaza el descuento global (punto 3). Si el dueño quiere más porcentajes (25 %, 30 %), se conversa y se cambia la lista del formulario.
3. **Descuento global** de 0, 5, 10, 15 o 20 % (máximo de hoy), **solo superusuario** (comprobado también en el servidor), sobre el **neto antes del IVA**. El PDF muestra subtotal neto → descuento → neto final → IVA → total. **Al convertir**, el descuento se **reparte en el precio unitario de cada ítem**, redondeado **hacia abajo** (el pedido nunca cobra más que lo cotizado), y el pedido sigue siendo la suma de sus ítems (PED-03, RDA-029). En los pedidos no hay descuento global.
4. **Medidas.** Para productos por m², ancho y alto en cm y número de piezas; la superficie es la `cantidad` del ítem, **redondeada a dos decimales** y recalculada en el servidor. Las medidas **pasan al pedido** al convertir, y el formulario de pedido usa el mismo componente de medidas, sin descuento, para no perderlas al editar (D7 de la 10-03). El metro lineal no pide medidas.
5. **Esquema: segunda excepción a «sin tocar modelos», solo Clase 2.** Columnas **nulas**, sin índice: `Cotizacion.descuento_pct`; `ancho_cm`, `alto_cm` y `unidades` en `ItemCotizacion` y en `ItemPedido`. Los porcentajes permitidos los valida el **formulario**, no la columna (sin `choices` en el modelo), para que ampliarlos no requiera migración. La iteración corre `sqlmigrate` y confirma que solo emite `ADD COLUMN … NULL` (`AGENTS.md`, sección 11), con respaldo previo y ensayo en la réplica. No hay otras excepciones.
6. **«N % bajo el precio base».** Dato informativo, no alarma, en **fucsia**, un color que la aplicación no usa en ningún otro lugar; se registra en `DESIGN.md` (COT-11; D5 de la 10-03).
7. **Precios del catálogo** (A-11 = A, sin RDA porque GEN-02 no cambia): se siguen ingresando netos; el formulario de producto propone el neto más alto cuyo precio con IVA no pasa el deseado. Va en la iteración «Productos» de la Épica 14 (destino propuesto). Al desplegar el cotizador no hay productos en $0.
8. **Destino: la iteración 10-03 de la Épica 10, tema Cotizaciones** (ampliación, como la de la RDA-023), redactada el 2026-12-13. Sigue la precondición de la Épica 10 (Épicas 07 y 08 completas) y además espera las iteraciones «Cotizaciones y conversión» (RDA-029, puntos 8 y 9) y «Productos» de la Épica 14.

**Alternativas consideradas:**

- **Escala de precios por volumen en una tabla nueva** (la del HTML): descartada por el desarrollador el 2026-12-13; tabla no planificada, más pruebas y una validación del operador más compleja (ITM-02), cuando el descuento global cubre la necesidad.
- **Escala calculada sumando las líneas del mismo material** (como el HTML): descartada por el dueño; cambiaba el precio de líneas ya agregadas.
- **Cliente genérico «mostrador»**: descartada; choca con el RUT obligatorio y ensucia el historial.
- **Ingresar el catálogo con IVA y calcular el neto** (A-11, opción B): descartada; cambiaba GEN-02 y la RDA-029.
- **Épica 14 como mejora puntual**: descartada; no cumple la RDA-024 (cambia un flujo, el modelo y `index.js` compartido).
- **Épica propia**: descartada; la Épica 10 ya recibe las mejoras del negocio que esperan a las Épicas 07 y 08 (RDA-023, RDA-024).

**Consecuencias:**

- Se gana: la cotización del mesón queda en el sistema, con folio, PDF y medidas que llegan a producción; sin tabla nueva.
- Se pierde: el descuento por volumen automático del HTML; las cotizaciones antiguas no tienen medidas ni descuento.
- A vigilar: que el servidor y `index.js` calculen y redondeen igual la superficie y el descuento; si el dato «% bajo el precio base» reemplaza el aviso del 15 % en pedidos (A-12, Épica 08); que la validación del operador (Épica 09) acepte el reparto del descuento hecho por un superusuario al convertir.
- La definición de la Épica 10 recibe una nota con fecha 2026-12-13; su objetivo escrito (el tablero) queda ampliado por esta RDA y por la RDA-023.
## RDA-032 · La Épica 15 «Diseño visual» se ejecuta entre la 08 y la 09 y recibe la zona «Por Agendar»

- **Fecha:** 2026-12-15
- **Estado:** Aceptada (decisión del desarrollador, dicha por él)
- **Enmienda a:** RDA-014, solo en el orden de ejecución

**Contexto:** el desarrollador pidió profesionalizar el diseño de la aplicación sin cambiar su estructura ni su paleta. La Épica 08 deja el rediseño fuera de su alcance, se valida comprobando que las pantallas se ven igual y termina comparando su medición con la inicial. Las Épicas 09 a 12 crean pantallas nuevas. La RDA-014 dice que el número de cada épica es su lugar en la secuencia, de 00 a 14.

**Decisión:**

1. Se crea la **Épica 15 · Diseño visual**, con diez iteraciones. Se ejecuta **después de la 08 y antes de la 09**. El orden vigente es: 07, 08, **15**, 09, 10, 11, 12, 13. La Épica 14 sigue abierta siempre (RDA-022).
2. **No se renumera nada.** La 15 es la excepción: su número no indica su lugar.
3. La **zona «Por Agendar»** (TAB-03) pasa de la Épica 10 a la **15-06**. La prioridad de los pedidos (PED-08, TAB-06) se queda en la 10 y se construye sobre el tablero rediseñado.
4. Los íconos son de **una sola familia, Material Symbols Rounded**, como SVG propios. La **08-06** los instala directamente en esa familia, para no migrarlos dos veces. Una excepción la autoriza solo el desarrollador.
5. Las referencias visuales aprobadas se versionan dentro de la carpeta de la épica (`referencias/`).

**Alternativas consideradas:**

- **Más iteraciones en la Épica 08:** descartada. Mezcla «cómo se construye» con «cómo se ve», impide validar la 08-04 por comparación y ensucia la medición de la 08-09.
- **Insertarla como Épica 09 y renumerar las siguientes:** descartada. Obliga a cambiar referencias en decenas de documentos y en las RDA.
- **Hacerla al final, después de la 13:** descartada. Las pantallas de las Épicas 09 a 12 nacerían con el diseño antiguo y habría que rehacerlas.
- **Tratarla en la Épica 14:** descartada. No cumple la RDA-024: es un rediseño y depende de la Épica 08.

**Consecuencias:**

- Se gana: las pantallas nuevas nacen con el diseño definitivo, y los pedidos sin fecha dejan de ser invisibles antes.
- Se pierde: las Épicas 09 a 12 empiezan más tarde.
- A vigilar: quien lea la numeración puede creer que la 15 va al final. Por eso las definiciones de las Épicas 08 a 12, el registro y `_planificacion/README.md` llevan la nota.
- A vigilar: el peso de las páginas no puede subir más de 10 % sobre la 08-09, salvo el acceso, que suma su imagen.
- La idea «Épica 15 → migrar todo a AWS» (registro, sección 4) pierde ese número. Si se retoma, toma el siguiente libre.

## RDA-033 · Librerías JavaScript autoalojadas con pnpm y cargadas por página; se retira SweetAlert2 y no se agregan otras

- **Fecha:** 2026-12-23
- **Estado:** Aceptada (decisión del desarrollador, dicha por él)
- **Cierra:** la evaluación de librerías que RDA-016 dejó para la 08-07

**Contexto:** todas las páginas pedían jQuery, Select2, Summernote y SweetAlert2 a dos dominios externos, las usaran o no, sin verificar su integridad (AUD-03-005). SweetAlert2 ni siquiera tenía versión fija. La 08-08 necesita que no quede ningún recurso externo.

**Decisión:**

1. **jQuery 3.7.1, Select2 4.1.0-rc.0 y Summernote 0.8.18** se mantienen, en las mismas versiones. Son dependencias de desarrollo exactas en `package.json`; `scripts/copiar_librerias.py` copia los archivos necesarios a `static/vendor/`, que se versiona junto con un manifiesto de versión, licencia y SHA-256. El servidor no usa Node.
2. **Sin atributo `integrity`.** La integridad la dan el archivo de bloqueo de pnpm, una prueba que compara cada archivo con el manifiesto y la huella en el nombre. Reemplaza el «SRI mientras existan» del alcance 10 de la Épica 08.
3. **Cada página carga solo lo que usa,** con bloques en `base.html` y un parcial por librería. Select2 queda para buscar clientes, pedidos y productos; las listas cortas usan el selector nativo.
4. **SweetAlert2 se retira.** La única pantalla que lo usaba, «Restaurar BD», confirma con un `<dialog>` propio.
5. **HTMX, Alpine.js y Chart.js no se agregan:** no hay un problema concreto que las pida. Una librería nueva sigue exigiendo consulta y su propia RDA.

**Alternativas consideradas:**

- **Descargar los archivos a mano:** descartada; la integridad dependería de hacerlo bien cada vez.
- **Subir de versión en la misma iteración:** descartada; mezclaría un cambio de comportamiento con el de alojamiento.
- **Reemplazar Summernote por un editor propio o un área de texto:** descartada; arriesga el texto de los pedidos ya guardados.
- **Autoalojar SweetAlert2:** descartada; 79 KB para una pantalla.

**Consecuencias:**

- Se gana: ninguna petición a otro dominio y páginas más livianas.
- Se pierde: la caché del CDN. PythonAnywhere no manda `Cache-Control`, así que hay que medir las cargas repetidas.
- A vigilar: Summernote 0.8.18 tiene dos avisos publicados (CVE-2024-29504 y CVE-2024-37629) en la vista de código, que la barra no ofrece; el servidor limpia el HTML igual (RDA-020). No se agrega ese botón sin subir de versión.
- A vigilar: una pantalla nueva con buscador o editor debe pedir su librería; `index.js` no falla si no está, simplemente no la activa.

## RDA-034 · Política de contenido estricta sin código en línea

- **Fecha:** 2026-12-24
- **Estado:** Aceptada (decisión del desarrollador, dicha por él)
- **Cierra:** las decisiones D1 a D12 de la [08-08](../10_epicas/epica-08-frontend/iteracion-08-08-politica-de-contenido-estricta.md)

**Contexto:** la política de contenido de la 04-09 solo observa. Para que bloquee, las pantallas no pueden llevar scripts, estilos ni manejadores escritos dentro del HTML.

**Decisión:**

1. **Ni nonce ni huellas.** Los scripts en línea pasan a `static/js/` y los manejadores `on…=` a atributos `data-accion` con una escucha.
2. **Los valores calculados de barras y gráficos van en atributos SVG,** sin `style=` ni `<style>`.
3. **El editor recibe el HTML ya limpio** (se limpia al pintar el formulario, sin tocar datos) y se crea sin su cuadro de ayuda, que necesita estilos en línea.
4. **Una sola entrega,** que en producción arranca observando. `CSP_MODO` con `observar` o `apagar` es el interruptor; sin definir, bloquea.
5. **La política** son las nueve directivas de la 04-09 más `frame-ancestors 'none'`, sin recibir reportes. El PDF se exime solo si falla al probarlo. La página de falla de CSRF puede verse sin formato hasta la 09-01.

**Alternativas consideradas:** están, con su costo, en la sección «Decisiones» de la iteración.

**Consecuencias:**

- Se gana: una segunda barrera contra el código inyectado.
- Se pierde: escribir un `onclick` o un `style` rápido en una plantilla deja de funcionar.
- A vigilar: un estilo bloqueado no avisa; una barra se vería completa. Las guardias G40 a G43 lo impiden.

## RDA-035 · Candado de precio en la pantalla y aviso de descuento sobre el 15 % en pedidos

- **Fecha:** 2026-12-24
- **Estado:** Aceptada (desarrollador, 2026-12-24: D1 a D11 con la opción recomendada)
- **Relacionadas:** RDA-030 (aplica en la interfaz su punto 3; la validación del servidor sigue en la 09-01), RDA-031 (cierra lo que dejó abierto: su dato del cotizador **no** reemplaza el aviso en pedidos), RDA-029 (no cambia), RDA-034
- **Reglas:** ITM-03, ITM-01, ITM-02, C-07, A-01, A-12
- **Épica:** 08 (iteración 08-10)

**Contexto:** el precio de cada ítem se podía escribir en el campo de agregar y en cada fila, y cambiaba sin que nada lo señalara. El dueño pidió un candado y un aviso (2026-11-18 y 2026-12-07). El cotizador (2026-12-13) trae un dato informativo propio y quedó abierto si reemplazaba el aviso (A-12).

Respuestas del dueño (2026-12-24, por medio del desarrollador): hay ítems gratis, anotados con $0; con un catálogo que subió también quiere el aviso; no necesita aviso en las cotizaciones; el candado queda abierto mientras arma el pedido; y sobre $10.000 avisa desde $8.499 (con $8.500 justos, no).

**Decisión:**

1. El precio viene cerrado (`readonly`) con el valor del catálogo, en el campo de agregar y en las filas; una casilla por formulario, visible solo para un superusuario, lo abre, queda como se deje mientras se esté en la pantalla y parte siempre desmarcada.
2. En pedidos, un aviso no bloqueante cuando `precio × 100 < catálogo × 85`, comparado con el catálogo vigente en precio bruto, con texto e ícono.
3. En cotizaciones rigen el candado y el arreglo del campo en 0; el aviso no.
4. Un producto sin precio deja el campo vacío y abierto; no se agrega un ítem con el precio vacío. Un 0 escrito a mano es un precio legítimo (ítem gratis).
5. El precio guardado de un ítem nunca se reemplaza por el del catálogo al editar.
6. **No es un control de seguridad.** El servidor no cambia: la garantía es la validación para el operador (ITM-02, 09-01).

**(2026-12-24) Desplegada** como `v8.10-candado-de-precio`; la única cuenta del sistema es de superusuario [dicho], así que hoy el candado evita cambios sin querer y no restringe a nadie. El retroceso es `v8.9-politica-estricta`.

**Excepción declarada y temporal:** el índice de `logica-de-negocio.md` pide no restringir solo en la interfaz. Aquí se hace, a sabiendas, hasta la 09-01. Hoy no hay a quién impedir (un solo usuario, superusuario). **La cierra la validación del servidor de la Épica 09.**

**A-12:** cerrado el 2026-12-24. RDA-031 y la iteración 10-03 lo nombran abierto; no se reescriben, y este es el registro del cierre.

**A-01:** el ítem de $0 es legítimo; sigue abierto el precio negativo. La validación del servidor que venga **debe aceptar 0**.

**Alternativas consideradas:** están, con su costo, en la sección «Decisiones» de la [iteración 08-10](../10_epicas/epica-08-frontend/iteracion-08-10-candado-de-precio-y-aviso-de-descuento.md). Además, llevarlo a la Épica 09: descartada por el desarrollador, porque la Épica 15 rediseña esos formularios entremedio.

**Consecuencias:**

- Se gana: un precio no cambia sin querer y un descuento grande se ve al escribirlo.
- Se pierde: un clic para cambiar un precio.
- A vigilar: la 10-03 y la 15-09 reescriben estos formularios y deben conservar candado y aviso; un precio con descuento de cotización (hasta 20 %) mostrará el aviso al editar el pedido; la 09-01 debe validar en el servidor con la misma base de precio.

**Actualización 2027-01-01 (redacción de la 09-01, decisiones del desarrollador):** la validación del servidor usa la misma base de precio que la pantalla (con IVA en pedidos y cotizaciones) y conserva el precio guardado de cada línea (punto 5). Para un **operador**, «debe aceptar 0» vale solo si el catálogo es $0 o la línea ya estaba (D4); el superusuario sigue anotando ítems gratis. `PENDIENTE_CLIENTE`, sin bloquear: si un operador debe poder agregar un ítem gratis desde la pantalla. La excepción de restringir solo en la interfaz se cierra con el segundo despliegue de la 09-01.
