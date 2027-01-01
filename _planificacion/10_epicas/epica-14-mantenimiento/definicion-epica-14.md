# Épica 14 · Mantenimiento: errores y mejoras puntuales

~~# Épica 14 · Mantenimiento~~ (título anterior, hasta el 2026-11-20; RDA-024)

- **Estado:** Abierta siempre (RDA-022). Nunca se marca Terminada: se cierran sus iteraciones, no la épica.
- **Fase del plan:** no existe en el plan original; anexo del plan del 2026-10-27 (RDA-014), donde era «Tecnología en la nube (AWS)». **Desde el 2026-11-18 (RDA-022) es «Mantenimiento» y AWS sale del plan** (ver «Qué salió de la épica»). La carpeta se llamó `epica-14-nube-aws` hasta el 2026-11-18, cuando se renombró a `epica-14-mantenimiento` en `10_epicas` y en `99_bitacora` (aprobado por el desarrollador).
- **Objetivo:** ~~que las fallas se corrijan según su gravedad y no queden sin dueño: los arreglos urgentes con despliegue propio, las fallas Media y Baja agrupadas por tema y el respaldo fuera del servidor.~~ **(2026-11-20, RDA-024)** que las fallas se corrijan según su gravedad y no queden sin dueño (los arreglos urgentes con despliegue propio, las fallas Media y Baja agrupadas por tema y el respaldo fuera del servidor), y que las **mejoras puntuales** que pide el cliente o el dueño se entreguen en una iteración y un despliegue, sin esperar a las Épicas 07 y 08.
- **Precondición:** ninguna. La 14-01 se ejecuta y se despliega **antes** de la 04-01 (decisión del desarrollador, 2026-11-18).
- **Próximo hito (2026-12-31, tras el cierre de la 14-08):** **versión estable vigente: `v14.7-cantidad-dos-decimales`** (`9ff6ebe`); destino de retroceso del próximo despliegue, la misma. Ninguna iteración en ejecución; la 14-07 sigue pendiente, con decisiones abiertas. El campo de precio que lee mal los puntos queda para una iteración futura, no urgente («Notas», 2026-12-31).
- ~~**Próximo hito (2026-12-01, tras el cierre de la 14-06):**~~ la **14-07** (conciliación de abonos perdidos, solo lectura en la réplica), con D1 a D4 abiertas; ninguna iteración en ejecución. La **14-06 está Terminada · verificada en producción**; **versión estable vigente: `v14.5-abono-edicion`** (`a9c2c93`), retroceso anterior `v5.2-consultas-por-fila` ([bitacora-14-06-cierre](../../99_bitacora/epica-14-mantenimiento/bitacora-14-06-cierre.md)). Pendiente: comunicar al dueño la regla de abonar solo desde «Ingresar Pago».
- ~~**Próximo hito (2026-12-01, tras AUD-05-037):**~~ que el desarrollador resuelva D1 a D5 de la **14-06** (arreglo urgente, Crítica) y la ejecute antes de cualquier otra iteración pendiente; después, la **14-07** (conciliación de solo lectura). Ninguna está en ejecución ([bitacora-14-06-redaccion](../../99_bitacora/epica-14-mantenimiento/bitacora-14-06-redaccion.md)).
- ~~**Próximo hito (2026-11-28, tras el cierre de la 14-05):**~~ la **Épica 05**, sin iniciarla; la define el desarrollador. Ninguna iteración de la Épica 14 está en ejecución ([bitacora-14-05-cierre](../../99_bitacora/epica-14-mantenimiento/bitacora-14-05-cierre.md)).
- ~~**Próximo hito (2026-11-28, tras implementar la 14-05):** el desarrollador revisa la 14-05 en la réplica, hace el commit y la etiqueta `v14.4-fecha-entrega` y la despliega; después la Épica 05.~~
- ~~**Próximo hito (2026-11-28, tras redactar la 14-05):** ejecutar la 14-05 (AUD-05-026 y AUD-05-025; `v14.4-fecha-entrega`), cuando el desarrollador lo indique, y después la Épica 05. Ninguna iteración de la épica está en ejecución.~~
- ~~**Próximo hito (2026-11-28, tras el cierre de la 14-04):** decidir si va primero la **14-05** (AUD-05-026) o la **Épica 05**. Decidido el 2026-11-28: primero la 14-05 y después la Épica 05. La 14-05 sigue sin redactar.~~ ([bitacora-14-04-avisos](../../99_bitacora/epica-14-mantenimiento/bitacora-14-04-avisos.md))
- **Última revisión:** 2026-12-01 (cierre de la 14-06); antes, 2026-12-01 (AUD-05-037; redacción de la 14-06 y la 14-07); antes, 2026-11-28 (cierre de la 14-05); 2026-11-28 (cierre de la 14-04); 2026-11-20 (RDA-024: mejoras puntuales y 14-04); ~~2026-11-18~~ antes, 2026-11-18 (reescrita por RDA-022) y creada el 2026-10-27 a pedido del desarrollador.

## Cómo funciona (RDA-022 y RDA-024)

| Gravedad | Qué es | Dónde y cuándo se corrige |
| :------- | :----- | :------------------------ |
| **Crítica** | Rechazo o pérdida silenciosa de datos comerciales en producción | **Arreglo urgente**: una iteración propia con despliegue propio, antes de cualquier otra iteración pendiente, sin mezclar otros propósitos. Se numera aquí |
| **Alta** | La definición vigente de `_planificacion/README.md`, sección 5.3 | La siguiente iteración que se ejecute |
| **Media** y **Baja** | Las definiciones vigentes de la sección 5.3 | Esta épica, agrupadas por tema |
| **Mejora puntual** (RDA-024, no es una gravedad) | Pedido acotado del cliente o del dueño que cabe en una iteración y un despliegue, sin rediseño ni dependencia de las Épicas 07 u 08 | Esta épica, una iteración propia por pedido o por tema; si no cumple el criterio, va a la Épica 10 o a una épica propia |

- **Una iteración, un propósito (RDA-007).** Una iteración de mantenimiento reúne las fallas de **un** tema; si dos fallas no comparten tema, van en iteraciones y despliegues distintos.
- **Cada arreglo escribe antes la prueba que falla** (`AGENTS.md`, sección 8, regla 15) y trae su plan de retroceso y su verificación del mismo día (RDA-021).
- **Lo que ya está asignado a otra épica se queda ahí** hasta que el desarrollador lo mueva (por ejemplo, AUD-05-001 y AUD-05-005 a AUD-05-008, a la Épica 08): `PENDIENTE_DESARROLLADOR`. ~~Hoy no hay ninguna falla Media o Baja movida a esta épica.~~ **(2026-12-03)** Ya hay fallas Media y Baja con destino en esta épica; las de la Épica 05 están en «Notas» (2026-12-03).
- **Cuándo se ejecutan las iteraciones de Media y Baja** (entre épicas, al cerrar cada una o al final del plan): `PENDIENTE_DESARROLLADOR`.

## Iteraciones

| Iteración | Nombre | Estado |
| :-------- | :----- | :----- |
| 14-01 | [Arreglo urgente de pagos](iteracion-14-01-arreglo-urgente-de-pagos.md): AUD-05-010 (Crítica) y AUD-05-011 (Alta); AUD-05-009 no entró (D3 A) | **Terminada (2026-11-18): verificada en producción**, `v14.1-pagos` |
| 14-02 | [Copiar los ítems al duplicar un pedido](iteracion-14-02-copiar-items-al-duplicar.md): AUD-05-012 (Alta) | ~~Implementada, pendiente de revisión manual y despliegue (2026-11-19)~~ **Terminada · verificada en producción el 2026-11-19** (`v14.2-duplicar-items`, `068be10`); D1 a D4 resueltas ([bitacora-14-02](../../99_bitacora/epica-14-mantenimiento/bitacora-14-02.md)). Número reasignado el 2026-11-18 por decisión del desarrollador, segunda excepción explícita a la RDA-022, punto 4 |
| ~~14-02 (anterior)~~ | ~~Respaldo de la base en S3~~ | **Descartada** (RDA-022). El número 14-02 se reasignó a AUD-05-012 |
| ~~14-03~~ | ~~Restauración ensayada desde S3~~ | **Descartada** (RDA-022). El número no se reasigna |
| 14-04 | [RUT del cliente y folio de cotización](iteracion-14-04-rut-del-cliente-y-folio-de-cotizacion.md): mejora puntual (RDA-024), pedido del cliente del 2026-11-20 | **Terminada (2026-11-28) · verificada en producción**, `v14.3-rut-y-folio` (`d8be534`), sin retroceso ([bitacora-14-04-cierre](../../99_bitacora/epica-14-mantenimiento/bitacora-14-04-cierre.md)). ~~En revisión (2026-11-28): desplegada, pendiente de cierre.~~ ~~Implementada (`e82c9cf`) y ensayada en la réplica, con revisión manual en escritorio y a 360 px; faltan avisos, hora y despliegue.~~ ~~2026-11-27: implementada en local, 500 pruebas OK; falta ensayo en la réplica y despliegue~~ ([bitacora-14-04-implementacion](../../99_bitacora/epica-14-mantenimiento/bitacora-14-04-implementacion.md)). Antes: ~~**Pendiente (redactada, análisis hecho el 2026-11-27)**.~~ ~~espera a que la 04-08 (migración `0009`) esté implementada en `main`~~ (cumplido: `0009` en `main` y en producción). Va excepcionalmente antes de la Épica 05 (decisión del desarrollador, 2026-11-27); retroceso `v4.11-csp-observacion`. ~~Antes de implementarla: arreglo urgente de AUD-05-026 (comprobado el 2026-11-27, Crítica propuesta) y decisiones de los avisos 1 y 2~~ **Decisiones resueltas el 2026-11-27 (dichas): lista para implementar.** AUD-05-026 queda Media y va después, en la 14-05 (número al redactarla) ([bitacora-14-04-analisis](../../99_bitacora/epica-14-mantenimiento/bitacora-14-04-analisis.md)) |
| 14-05 | Fecha de entrega: formato al editar y ícono en modo oscuro (AUD-05-026, Media: `fecha_entrega` y `fecha_emision`; AUD-05-025, Baja) | **Terminada (2026-11-28) · verificada en producción**, `v14.4-fecha-entrega` (`5e174a7`), sin retroceso ([bitacora-14-05-cierre](../../99_bitacora/epica-14-mantenimiento/bitacora-14-05-cierre.md), [evidencia-14-05](evidencia-14-mantenimiento/evidencia-14-05.md)); AUD-05-026 y AUD-05-025 corregidos y verificados. ~~**En revisión (2026-11-28): implementada en local, pendiente de revisión en la réplica y de despliegue**~~ ([bitacora-14-05-implementacion](../../99_bitacora/epica-14-mantenimiento/bitacora-14-05-implementacion.md)). ~~**Pendiente (redactada el 2026-11-28; análisis hecho)**~~ [iteración](iteracion-14-05-fecha-de-entrega-e-icono-de-calendario.md), decisiones D1 a D7 resueltas ([bitacora-14-05](../../99_bitacora/epica-14-mantenimiento/bitacora-14-05.md)). Etiqueta **`v14.4-fecha-entrega`** (elegida el 2026-11-28); retroceso `v14.3-rut-y-folio`; respaldo previo de rutina (20 tablas); con `collectstatic`. ~~**En análisis (2026-11-28); sin redactar.**~~ Reúne las dos fallas por tema (RDA-022): mismo campo y mismo despliegue (decisión del desarrollador, 2026-11-28, dicha). **Va primero, antes de la Épica 05.** Sin migración; etiqueta propuesta `v14.4-fecha-entrega`; retroceso `v14.3-rut-y-folio` ([bitacora-14-05-analisis](../../99_bitacora/epica-14-mantenimiento/bitacora-14-05-analisis.md)). ~~**Sin redactar.** El número se fija al redactarla.~~ El número 14-05 quedó fijado |
| 14-06 | [Arreglo urgente: abono al editar un pedido](iteracion-14-06-abono-al-editar-un-pedido.md): AUD-05-037 (Crítica) | **Terminada · verificada en producción (2026-12-01)**: `v14.5-abono-edicion` (`a9c2c93`), retroceso `v5.2-consultas-por-fila`; sin migración, con `collectstatic`; primer uso real en el pedido #1104 (crear con abono). No verificado: otros equipos del dueño y una edición real del dueño. ~~Pendiente (redactada, decisiones abiertas) (2026-12-01). D1 a D5 abiertas; etiqueta propuesta `v14.5-abono-edicion`; sin migración. Va antes de cualquier otra iteración pendiente~~ |
| 14-07 | [Conciliación de abonos perdidos (solo lectura)](iteracion-14-07-conciliacion-de-abonos-perdidos.md): AUD-05-037, datos ya perdidos | **Pendiente (redactada, decisiones abiertas)** (2026-12-01). Solo réplica, cero escrituras, sin despliegue; propuesta: después de la 14-06 |
| 14-08 | [Descuadre entre la cantidad de los ítems y el total](iteracion-14-08-descuadre-cantidad-y-total.md): AUD-05-039 (Crítica) | **Terminada (2026-12-31) · verificada en producción**, `v14.7-cantidad-dos-decimales` (`9ff6ebe`), sin vuelta atrás; sin migración; AUD-05-039 cerrado; el rechazo del servidor y una edición guardada no se probaron en producción ([producción](../../99_bitacora/epica-14-mantenimiento/bitacora-14-08-produccion.md)). Antes: ~~**Pendiente (redactada el 2026-12-30)**; D1 a D3 resueltas, P1 a P6 abiertas~~ **En curso (2026-12-30)**: etapa A escrita, falta correr el conteo en la réplica; P1, P3 y P4 resueltas; P2, P5 y P6 abiertas; sin migración; etiqueta propuesta ~~`v14.6-cantidad-dos-decimales`~~ `v14.7-cantidad-dos-decimales`; **va después de la 14-09** (2026-12-31). **Desbloqueada (2026-12-31):** la 14-09 está en producción; ~~etapa B pendiente~~ etapas A y B completas (conteo corrido; R24 a R27 reproducen el defecto); P2 y P6 resueltas; ~~falta la C~~ etapa C completa (servidor); ~~falta la D~~ etapa D completa (pantalla); ~~falta la E; no desplegable~~ etapa E completa: **`En revisión`**, lista para desplegar como `v14.7-cantidad-dos-decimales` |
| 14-09 | [Editar un pedido sin ítems deja el total en $0](iteracion-14-09-edicion-sin-items.md): AUD-05-040 (Crítica) | **Terminada (2026-12-31) · verificada en producción**, `v14.6-edicion-sin-items` (`2a37cbd`), sin vuelta atrás; sin migración; el rechazo del servidor no se probó en producción; P1 a P3 abiertas ([producción](../../99_bitacora/epica-14-mantenimiento/bitacora-14-09-produccion.md)). ~~En revisión (2026-12-31): arreglo urgente, con despliegue propio antes que la 14-08~~ |
| ~~14-01 (anterior)~~ | ~~Cuenta de AWS y seguridad~~ | **Descartada** (RDA-022). El número 14-01 se reasignó al arreglo de pagos por decisión del desarrollador; esta iteración nunca tuvo archivo |

### Propuestas de destino, sin redactar (2026-11-18)

Salen de las respuestas del cliente (registro, sección 2). Son **propuestas**: el desarrollador confirma el destino y el número se fija al redactar cada una (el 14-02 quedó para AUD-05-012 y el 14-03 no se reasigna, así que las nuevas parten en 14-04). Las que cambian una regla del negocio necesitan una RDA aprobada antes de redactarse (`AGENTS.md`, sección 1).

| Tema | Qué | Origen | Gravedad |
| :--- | :-- | :----- | :------- |
| Pagos | No permitir el sobrepago: avisar y repintar el formulario (pago, edición del pago y abono inicial) | Respuesta 6 | `PENDIENTE_DESARROLLADOR`; va después de la 14-01, no con ella |
| Pedidos | Al duplicar un pedido, copiar los ítems (no los pagos) | Respuesta 2 | `PENDIENTE_DESARROLLADOR`; después de la 04-01, que reescribe `duplicar_pedido` |
| Tablero semanal y panel | Sacar los pedidos `ENTREGADO` del tablero semanal (si también salen de «crítico» del panel principal: `PENDIENTE_CLIENTE`) | Respuesta 7 | `PENDIENTE_DESARROLLADOR` |
| Cotizaciones | Cotización neta con línea de IVA y total bruto, como una factura chilena | Respuesta 3 | Cambia una regla del negocio: requiere RDA |
| Respaldos | Copia de los respaldos y de `media/` fuera del servidor (AUD-02-023, AUD-02-024) | RDA-022 | Media; destino de la copia sin S3: `PENDIENTE_DESARROLLADOR` |

El resto de las respuestas (8, 9 y 12) tiene destino fuera de esta épica: ver el registro.

## Qué salió de la épica (AWS)

La definición anterior (2026-10-27) proponía sacar los respaldos a Amazon S3 en una cuenta de AWS del negocio (14-01 cuenta y seguridad, 14-02 respaldo en S3, 14-03 restauración ensayada). **El desarrollador sacó AWS del plan el 2026-11-18 (RDA-022).** Pasa a «Objetivos a largo plazo» de `producto.md`, sección 1, con el contexto de la definición anterior (la viabilidad con la lista blanca, el costo y las condiciones de seguridad). Si algún día se retoma, se conversa primero con el cliente y se redacta de nuevo, con su RDA.

Siguen vigentes dos hallazgos que ese plan resolvía y que ahora quedan en esta épica sin destino técnico definido: AUD-02-023 (las imágenes de `media/` no tienen copia) y AUD-02-024 (el respaldo de emergencia de la restauración vive en el mismo disco que la base). Mientras tanto, la protección es la descarga manual del protocolo de la 00-02 (`docs/operacion/respaldo.md`).

## Decisiones de la épica

- 2026-11-18 · Gravedad, destino de cada falla y «Mantenimiento, abierta siempre»: RDA-022.
- A dónde va la copia fuera del servidor ahora que AWS salió: `PENDIENTE_DESARROLLADOR`.
- Si las fallas ya asignadas a otras épicas se mueven aquí: `PENDIENTE_DESARROLLADOR`.
- 2026-10-27 · Sin aprendizaje automático en la nube (RDA-018). Sigue vigente, sin nube.

## Fuera de alcance

- Funcionalidades nuevas del negocio sin una RDA aprobada ~~.~~, salvo las mejoras puntuales que cumplen el criterio de la RDA-024 (que es la RDA que las ampara).
- Cambiar de hosting o mover la base de datos a la nube.
- Servicios de aprendizaje automático (RDA-018).

## Criterio de término

Ninguno: la épica queda abierta. Cada iteración trae sus propios criterios de aceptación.

## Notas

- **2026-10-27:** creada a pedido del desarrollador, que pidió sacar de la Épica 06 todo lo de S3 y reunir lo de AWS al final del plan.
- **2026-11-18:** RDA-022. La épica pasa a «Mantenimiento», abierta siempre; AWS sale a `producto.md`; la 14-01 pasa a ser el arreglo urgente de pagos ([bitacora-04-replanificacion](../../99_bitacora/epica-04-seguridad/bitacora-04-replanificacion.md)).
- **2026-11-20 (decisión del desarrollador, RDA-023):** **tema Clientes**, arreglo mínimo de `/clientes/lista/`: tarjetas «Registrados» y «Con pedidos» sobre todos los clientes, botones «Filtros» y «Exportar» inertes, ayuda de búsqueda y la lista con las cotizaciones de cada cliente, además de los pedidos (AUD-05-021, AUD-05-022, AUD-05-023, AUD-05-024). Sin número ni redacción.
- **2026-11-20 (decisión del desarrollador, RDA-024):** la épica pasa a «Mantenimiento: errores y mejoras puntuales»; la carpeta no se renombra. Primera mejora puntual: la **14-04**, RUT del cliente y folio de cotización.
- **2026-12-03 (cierre de la Épica 05; decisiones del desarrollador, dichas por él):** llegan a esta épica, agrupados por tema (RDA-022), sin número ni redacción: **AUD-05-032** (Media, tema arranque en frío; acotado y documentado en la 05-01, no resuelto), **AUD-05-033** (Baja, tema Cotizaciones: PDF), **AUD-05-034** (Baja, tema Acceso) y **AUD-05-036** (Baja, tema Pedidos: una consulta por ítem en el detalle). Cuándo se ejecutan sigue `PENDIENTE_DESARROLLADOR`.
- **2026-12-24 (cierre de la Épica 08; destinos aceptados por el desarrollador, dichos por él):** llegan a esta épica, sin número de iteración ni redacción:
  - **AUD-05-004** (Baja, tema Base de datos): un éxito cualquiera puede pintarse como «¡Base de Datos Restaurada Exitosamente!».
  - **AUD-05-014** (Baja): el cuadro de confirmación del detalle del pedido no se cierra con Escape ni toma el foco (hoy no se puede abrir; ver el registro, sección 4).
  - Sin número AUD: el número de pedido con separador de miles («#1.002»); el orden que se pierde al cambiar de página en el listado de pedidos; el aviso de consola «No se encontraron botones de acordeón»; Enter en la creación rápida de cliente o producto; y «Nueva cotización», que no avisa si «Detalles» queda vacío.
  - **AUD-05-032** (la espera tras hibernar) ya estaba aquí desde el 2026-12-03.
- **2026-12-01:** el dueño reportó que un abono escrito al editar el pedido 1061 no se guardó. Se registró **AUD-05-037 (Crítica, pérdida silenciosa)**, que reclasifica la parte del abono de AUD-02-004 (decisión 8-A de la 03-03). Se redactaron la **14-06** (arreglo urgente) y la **14-07** (conciliación de solo lectura, separada por RDA-007). Es el segundo arreglo urgente con el criterio de la tabla de «Cómo funciona» ([bitacora-14-06-redaccion](../../99_bitacora/epica-14-mantenimiento/bitacora-14-06-redaccion.md)).
- **2026-12-31 (hallazgo al cerrar la 14-08; dicho por el desarrollador):** llegan a esta épica, sin número ni redacción y **no urgentes** (tema Precios): el campo de precio lee «15.000» como $15 y «1.5» como $1, y la etiqueta «Precio Final (Unitario)» se confunde con la unidad del producto ([registro](../../00_producto/registro-pendientes.md), sección 3).
