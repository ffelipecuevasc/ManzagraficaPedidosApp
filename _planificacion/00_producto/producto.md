# Producto · Manza Gráfica App

- **Cliente:** Manza Gráfica (diseño, publicidad e impresión)
- **Desarrollador:** Francisco Felipe Cuevas Cerón · https://felipecuevas.dev
- **Documento base:** `plan-de-trabajo.md` (Plan de Trabajo Técnico — ManzagraficaPedidosApp)
- **Última revisión:** 2026-12-15 (Épica 15 «Diseño visual» entre la 08 y la 09, RDA-032; antes, 2026-12-07: reglas de negocio consolidadas en `logica-de-negocio.md`; neto, IVA y bruto, RDA-029; permisos del operador, RDA-030; antes, 2026-11-18, RDA-022: la Épica 14 pasa a «Mantenimiento» y AWS sale del plan)

---

## 1. Propósito

Que el equipo de Manza Gráfica pueda cotizar, registrar, producir, entregar y cobrar sus trabajos en un solo sistema confiable, y que ese sistema nunca pierda ni corrompa en silencio el historial comercial que ya contiene.

La primera parte de este ciclo (Épicas 00 a 08) no agrega funciones de negocio: convierte una aplicación que funciona en una aplicación en la que se puede confiar, que se puede diagnosticar cuando falla y que se puede cambiar sin miedo. Desde el 2026-10-27, por decisión del desarrollador, el ciclo continúa con funciones nuevas construidas sobre esa base (Épicas 09 a 12) y con el mantenimiento continuo de las fallas (Épica 14, RDA-022). Entre ambas partes va la Épica 15, que mejora el diseño visual sin cambiar la estructura ni la paleta (RDA-032, 2026-12-15).

### Objetivos a largo plazo

Posibilidades futuras que **no forman parte del plan** ni de ninguna épica. Solo se retoman después de conversarlas con el cliente y con una RDA propia.

- **Respaldos en la nube (AWS, Amazon S3).** Estuvo planeada como Épica 14 (2026-10-27) y salió del plan el 2026-11-18 por decisión del desarrollador (RDA-022). Contexto de la definición anterior, que no se volvió a verificar:
  - **Qué cubriría:** hoy los respaldos automáticos quedan en el mismo disco de 512 MiB que la base (AUD-01-014, AUD-02-019, AUD-02-024) y las imágenes de `media/` no tienen copia (AUD-02-023). Si el disco falla, se pierden la base y sus copias a la vez.
  - **Viabilidad medida el 2026-10-27:** `.amazonaws.com` está en la lista blanca de salida de PythonAnywhere, así que el plan gratuito puede subir archivos a S3. S3 guarda archivos; un servicio de bases de datos (RDS, DynamoDB) sería un servidor que administrar y pagar.
  - **Costo (dato de la definición anterior):** las cuentas nuevas de AWS entran a un plan gratuito con créditos por tiempo limitado y después pasan a un plan pagado; con unos 24 respaldos al año de pocos MB el almacenamiento cuesta del orden de centavos de dólar al mes, pero exige una tarjeta registrada.
  - **Condiciones si se retomara:** cuenta a nombre del negocio, autenticación de dos factores en la cuenta raíz, un usuario con mínimo privilegio (solo subir a un prefijo, sin borrar ni listar), alerta de presupuesto, bucket privado con cifrado y versionado, y credenciales solo en el entorno. Exigiría una biblioteca de AWS (dependencia nueva, a medir en disco) y sería el primer servicio externo de la aplicación después del correo: RDA-004 no lo contemplaba.
  - **Mientras tanto:** la copia fuera del servidor es la descarga manual del protocolo de la 00-02. A dónde irá una copia automática sin AWS: `PENDIENTE_DESARROLLADOR` (Épica 14).
- **Correo con Amazon SES** como alternativa al canal de la 11-01, si este resultara poco confiable. Misma condición: conversarlo antes.

## 2. Qué es

1. Una aplicación web interna, con acceso por usuario y contraseña, para el equipo de la empresa.
2. Un registro de clientes, catálogo de productos, cotizaciones, pedidos con ítems, pagos y producción semanal, ya en uso con datos reales.
3. Un monolito Django publicado en el plan gratuito de PythonAnywhere, que debe funcionar dentro de sus límites (disco, un solo proceso, una tarea diaria, salida a internet solo hacia la lista blanca de la plataforma). El único servicio externo previsto es el correo saliente (Épica 11); AWS no forma parte del plan (sección 1, «Objetivos a largo plazo»).
4. En este ciclo, un proyecto de **mejora continua**: blindaje, observabilidad, pruebas, integridad, seguridad, rendimiento, mantención y respaldos, arquitectura del código, frontend y diseño visual; luego usuarios y roles, mejoras del tablero «Trabajo Semanal», automatizaciones por correo y proyección de pedidos; y al final operación continua y mantenimiento de fallas, en ese orden de dependencias (Épicas 00 a 15; la 15, de diseño visual, va después de la 08, RDA-032).
5. Las **reglas de negocio** que decide el cliente (cómo se calculan los precios, cuándo es obligatoria la fecha de entrega, qué puede hacer cada rol, qué estados se usan) están en [`logica-de-negocio.md`](logica-de-negocio.md), con su nivel de certeza y si el código ya las cumple. Si algo de este documento discrepa con esa lista, prevalece `logica-de-negocio.md`.

## 3. Qué no es

1. No es un sitio público ni una tienda en línea: no hay registro de clientes externos, carrito ni pagos en línea.
2. No es un sistema contable ni tributario: no emite boletas ni facturas electrónicas.
3. No es un inventario de stock: el catálogo de productos fija precios, no existencias.
4. No es una API para terceros: los endpoints JSON existen solo para la propia interfaz.
5. No se agregan módulos ni funciones de negocio fuera de las Épicas 09 a 12, aprobadas por el desarrollador el 2026-10-27, salvo la zona «Por Agendar» del tablero, que la RDA-032 trae a la Épica 15; las ideas que aparezcan se anotan como propuestas fuera de alcance.
6. No se cambia de hosting ni de plan como parte de este trabajo; el plan define de antemano las señales que justificarían evaluarlo. AWS no forma parte del plan: sería, en el futuro y solo después de conversarlo con el cliente, un lugar donde guardar respaldos, no donde alojar la aplicación ni la base (sección 1).
7. No es un sistema de aprendizaje automático: la proyección de pedidos usa estadística simple con la biblioteca estándar de Python (RDA-018).

Cualquier sección o función adicional se cotiza por separado.

## 4. Público objetivo

| Perfil | Situación | Qué necesita del producto |
| :----- | :-------- | :------------------------ |
| Equipo de atención y ventas | Atiende clientes y les escribe por WhatsApp desde la aplicación | Crear cotizaciones y pedidos rápido, encontrar al cliente por nombre o teléfono, registrar el abono en el momento |
| Equipo de producción | Planifica la semana según fechas de entrega | Ver qué está atrasado, qué vence esta semana y cambiar el estado del pedido sin errores |
| Dueño o administración | Revisa el estado del negocio y la cobranza | Saldos pendientes confiables, deudas de trabajos terminados, evolución mensual |
| Superusuario (dueño y desarrollador) | El cliente, dueño de Manza Gráfica, y el desarrollador, que mantiene el sistema | Todo lo anterior, más el módulo de base de datos (estadísticas, respaldo y restauración), la gestión de usuarios (Épica 09), las automatizaciones (Épica 11), respaldos verificables, diagnóstico de errores sin entrar al servidor y despliegues reversibles; además, editar los precios de los ítems, administrar el catálogo y eliminar pedidos, pagos y clientes sin historial |
| Operador (Épica 09) | Persona del equipo con cuenta propia | Atender y producir: ver el panel (incluido el financiero) y el trabajo semanal; crear y editar clientes, pedidos, cotizaciones y pagos; cambiar el estado y reabrir pedidos. **No** edita precios de ítems, **no** crea ni edita productos (solo los ve), **no** elimina pedidos, pagos ni clientes, y no entra a la base de datos, a la gestión de usuarios ni al admin de Django. Matriz completa en `logica-de-negocio.md` (USR-02) y RDA-030 |

Los roles son dos, superusuario y operador (RDA-017, con los permisos de la RDA-030). Hoy hay un solo usuario, superusuario; el equipo trabaja con **computadores** (2026-12-07). El número de usuarios que tendrá es `PENDIENTE_CLIENTE`.

Condiciones de uso a considerar en todo diseño:

- La aplicación hiberna por inactividad: la primera visita del día puede tardar varios segundos en responder.
- Un solo proceso atiende todas las peticiones en serie: una página lenta hace esperar a todos los usuarios.
- Los datos son reales y no tienen otra copia que los respaldos: un error silencioso es pérdida de información comercial.

## 5. Idioma y tono

- Todo el producto está en **español de Chile**: ortografía, vocabulario local y formato de números chilenos (`$15.000`, `+56 9 XXXX XXXX`).
- Trato de **tú**, frases cortas y directas, sin tecnicismos innecesarios.
- Los mensajes de error al usuario no muestran detalles técnicos; muestran qué pasó y qué hacer. No llevan identificador (RDA-013): para informar un problema basta contar qué pantalla se usaba y a qué hora, y el desarrollador encuentra la traza en el registro del servidor (contrato de error de la Épica 03).

## 6. Indicadores de éxito

1. **Retroceso garantizado:** ante un despliegue fallido, volver al estado anterior en menos de 15 minutos sin perder datos, con el procedimiento ensayado al menos una vez.
2. **Diagnóstico remoto:** un error real en producción se diagnostica en menos de 5 minutos sin acceso al servidor.
3. **Integridad:** una operación compuesta que falla a mitad de camino no deja rastro en la base de datos; lo comprueban las pruebas de regresión en verde.
4. **Seguridad:** `python manage.py check --deploy` sin advertencias y ninguna ruta que modifique datos por GET.
5. **Rendimiento:** reducción medida del tiempo hasta el primer contenido pintado, del peso transferido, del número de peticiones y del número de consultas por página en las tres vistas más usadas, contra la línea base (servidor en la Épica 05, navegador en la Épica 08).
6. **Operación autónoma:** la tarea diaria se ejecuta sola y deja constancia de cada ejecución; la base se respalda sola los días 1 y 15 de cada mes; el uso de disco está vigilado con un umbral.
7. **Roles:** un operador no puede abrir el módulo de base de datos, la gestión de usuarios ni el admin, no edita precios de ítems, no crea ni edita productos y no elimina pedidos, pagos ni clientes (RDA-030); lo comprueban las pruebas de control de acceso.
8. **Respaldo fuera del servidor:** hay una copia de los respaldos fuera del disco del servidor y una de ellas se restaura con éxito en la réplica (Épica 14). Hoy la copia es la descarga manual de la 00-02; el destino de una copia automática sin AWS es `PENDIENTE_DESARROLLADOR`.

## 7. Hitos comprometidos

| Semana o fecha | Hito | Referencia |
| :------------- | :--- | :--------- |
| PENDIENTE_DESARROLLADOR | Fase 0 completa: respaldo verificado, réplica local y retroceso ensayado | Épica 00 |
| PENDIENTE_DESARROLLADOR | Fases 1 y 2 completas: observabilidad y red de pruebas | Épicas 01 y 02 |
| PENDIENTE_DESARROLLADOR | Fase 3 completa: integridad transaccional en producción | Épica 03 |

El plan no es un cronograma sino una secuencia de dependencias: las fases 0, 1, 2 y 3 van en ese orden estricto; las fases 4, 5 y 6 pueden reordenarse según la prioridad del negocio siempre que se cumplan sus precondiciones.