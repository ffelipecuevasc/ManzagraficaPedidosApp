# Épica 11 · Automatizaciones y notificaciones por correo

- **Estado:** Pendiente
- **Fase del plan:** no existe en el plan original; anexo del plan del 2026-10-27 (RDA-014)
- **Objetivo:** que la aplicación avise por correo, sin que nadie tenga que buscar los datos a mano, de las situaciones que le importan al dueño: pedidos impagos, pedidos muy atrasados y otras que el desarrollador elija. Cada automatización se configura desde la propia aplicación, solo por superusuarios.
- **Precondición:** 06-02 desplegada (la mantención diaria es el único lugar donde corren las automatizaciones; cómo se disparan la purga y el respaldo de la 06-02 sigue `PENDIENTE_DESARROLLADOR`), Épica 09 completa (los destinatarios son usuarios con correo y rol), Épicas 07, 08 y **15** completas (la 15, desde el 2026-12-15, RDA-032).
- **Última revisión:** 2026-12-15 (precondición: Épica 15, RDA-032). Antes, 2026-12-03 (disparo por la primera visita del día al panel, decisión del desarrollador). Creada el 2026-10-27 a pedido del desarrollador.

## Restricciones que dan forma a la épica (verificadas el 2026-10-27; disparo actualizado el 2026-12-03)

- **Disparo por la primera visita del día al panel** (RDA-009, actualización del 2026-12-03; decisión del desarrollador, dicha por él): las automatizaciones son un paso más de la mantención diaria, con manejo de error propio, y corren cuando alguien abre el panel por primera vez en el día de Chile. Un día sin visitas es un día sin avisos; no se recuperan al día siguiente salvo que una iteración lo decida. «Configurable» significa activar o desactivar, umbrales, destinatarios y días de la semana, no la hora exacta. Al implementarse, la épica amplía la excepción de la regla 5 de `AGENTS.md`, que hoy solo nombra el registro de métricas.
- **Correo saliente en el plan gratuito:** el único SMTP permitido es el de Gmail, con contraseña de aplicación; la otra vía es una API por HTTPS de un servicio que esté en la lista blanca de PythonAnywhere (por ejemplo Brevo, `api.brevo.com`).
- **Tiempo de la primera visita del día:** el trabajo corre dentro de la petición del panel, así que no gasta los 100 segundos de CPU diarios (esos cubren consolas y tareas, no la web app), pero quien abre el panel espera a que termine. Cada automatización mide el tiempo que agrega; el envío de correo lleva un tiempo máximo de espera para que un servidor de correo lento no deje colgado el panel. Umbral aceptable para esa primera visita: `PENDIENTE_DESARROLLADOR`.

## Alcance

1. **Canal de correo (11-01):** elegir el canal (Gmail con contraseña de aplicación o una API como Brevo) con una RDA; credenciales solo en `.env`; plantillas de correo en DTL (texto plano y HTML simple); orden `enviar_correo_prueba` para verificar el canal en producción.
2. **Configuración de automatizaciones desde la web (11-02):** una tabla nueva (Clase 2) con una fila por automatización: activa o no, umbral (por ejemplo, días de atraso o monto mínimo), días de la semana en que se envía y destinatarios (superusuarios, y opcionalmente operadores). Pantalla solo para superusuarios, construida con los parciales de la Épica 08. Cada cambio de configuración deja un evento.
3. **Aviso de pedidos impagos (11-03):** resumen con la cantidad de pedidos con saldo pendiente, el monto total y el detalle de los más antiguos, con enlace a cada pedido. Usa los selectores de saldo de la 07-02.
4. **Aviso de pedidos muy atrasados (11-04):** pedidos activos cuya fecha de entrega venció hace más de N días (N configurable), ordenados por atraso.
5. **Registro de cada envío:** cada correo enviado (o fallido) deja un evento (`notificacion_enviada`, `notificacion_fallida`), sin copiar el contenido del correo. Amplía el inventario de RDA-008: se estima de nuevo el crecimiento.

## Ideas propuestas para nuevas automatizaciones (el desarrollador elige; cada una sería una iteración 11-05 en adelante)

| Idea | Qué avisa | Para quién |
| :--- | :-------- | :--------- |
| **Agenda de mañana** | Pedidos con entrega al día siguiente, enviado con la primera visita del día | Superusuarios y operadores |
| **Cotizaciones sin respuesta** | Cotizaciones no convertidas tras N días, para hacer seguimiento comercial | Superusuarios |
| **Salud del sistema** | Disco sobre el umbral de la 06-03, último respaldo con más de 16 días o la mantención diaria que no corrió ayer por falta de visitas (responde a la pregunta abierta de RDA-009) | Superusuarios |
| **Resumen semanal** | Pedidos del período, monto cobrado y por cobrar | Superusuarios |

## Iteraciones

| Iteración | Nombre |
| :-------- | :----- |
| 11-01 | Canal de correo |
| 11-02 | Configuración de automatizaciones desde la web |
| 11-03 | Aviso de pedidos impagos |
| 11-04 | Aviso de pedidos muy atrasados |
| 11-05 en adelante | Una por cada idea que el desarrollador elija |

## Decisiones de la épica

- Canal de correo (Gmail con contraseña de aplicación o API por HTTPS): `PENDIENTE_DESARROLLADOR`, se decide en 11-01 con una RDA. Una cuenta de Gmail del negocio, no la personal del desarrollador.
- Qué ideas propuestas se implementan: `PENDIENTE_DESARROLLADOR`.
- Un correo que falla no detiene la mantención ni los otros pasos, ni impide que el panel se muestre (RDA-009); el fallo queda en `server.log` y como evento.
- Umbral de tiempo aceptable para la primera visita del día al panel: `PENDIENTE_DESARROLLADOR`.

## Fuera de alcance

- **Correos a los clientes de Manza Gráfica** (avisos de entrega o cobranza a terceros): exigen consentimiento, cuidar la reputación del remitente y redactar textos comerciales. Se evalúan aparte si el negocio lo pide.
- Notificaciones por WhatsApp, SMS o mensajería: no están en la lista blanca del plan gratuito o requieren servicios pagados.
- Envíos en tiempo real (al momento de crear un pedido): todo pasa por la mantención diaria.

## Criterio de término

- El correo de prueba llega a la casilla del superusuario desde producción.
- Las automatizaciones 11-03 y 11-04 se activan, desactivan y ajustan desde la web, y la primera visita del día al panel envía solo las activas el día configurado, una sola vez por día de Chile (pruebas automatizadas con el correo simulado y la hora fijada).
- Cada envío deja su evento, y el tiempo que agrega la mantención a la primera visita del día queda medido y dentro del umbral decidido.

## Notas

- **2026-10-27:** creada a pedido del desarrollador («automatización de tareas con Python»). Las ideas de la tabla son propuestas del asistente.
