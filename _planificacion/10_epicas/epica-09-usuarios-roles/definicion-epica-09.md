# Épica 09 · Usuarios y roles

- **Estado:** Pendiente
- **Fase del plan:** no existe en el plan original; anexo del plan del 2026-10-27 (RDA-014)
- **Objetivo:** que el cliente (dueño de Manza Gráfica, superusuario) pueda administrar desde la propia aplicación las cuentas de su equipo, con dos roles: **superusuario** y **operador**. Con varias personas usando el sistema, la tabla de eventos de la Épica 01 pasa a responder de verdad «quién hizo qué».
- **Precondición:** 04-07 desplegada (**obligatoria**: sin sanitizar el HTML enriquecido, un operador podría ejecutar código en la sesión de un superusuario, AUD-03-001), 04-08 desplegada (más cuentas, más superficie para fuerza bruta), Épicas 07 y 08 completas (el módulo nace en la estructura nueva y con los parciales), **Épica 15 completa (2026-12-15, RDA-032: nace con el diseño definitivo)** y 02-05 terminada (las pruebas de control de acceso son la red de esta épica).
- **Última revisión:** 2027-01-01 (redacción de la 09-01: prevalece la RDA-030 y cambian el rol de operador, el alcance 1 y el criterio de término). Antes, 2026-12-24 (pendientes que llegan del cierre de la Épica 08). Antes, 2026-12-15 (precondición: Épica 15, RDA-032). Antes, 2026-10-27 (creada a pedido del desarrollador).

## Roles (RDA-017, enmendada por la RDA-030)

| Rol | Cómo se representa | Puede | No puede |
| :-- | :----------------- | :---- | :------- |
| **Superusuario** | `is_superuser=True` y `is_staff=True` en la tabla nativa `auth_user` | Todo, incluido editar precios de ítems, administrar productos, eliminar registros, el módulo de base de datos, el módulo de usuarios y el admin de Django | — |
| **Operador** | Usuario activo con `is_superuser=False` e `is_staff=False` | Panel, estadísticas (incluido el panel financiero) y trabajo semanal; crear, editar, reabrir y cambiar el estado de pedidos; registrar y editar pagos; listar, crear y editar clientes; crear, editar y convertir cotizaciones; **ver** productos | Cambiar precios de ítems; crear, editar o eliminar productos; eliminar pedidos, pagos, clientes o cotizaciones; entrar a la base de datos, al módulo de usuarios o al admin de Django |

El 2027-01-01 esta tabla reemplazó a la de 2026-10-27, que daba al operador todo el trabajo diario, incluidos los productos (decisión D1 de la 09-01).

No se crean grupos, permisos por modelo ni tablas nuevas: con dos roles, el indicador `is_superuser` ya distingue todo lo necesario (decisión del desarrollador del 2026-10-27). Si algún día aparece un tercer rol, se evalúa `Group` de Django con una RDA nueva.

## Alcance

1. **Control de acceso centralizado ([09-01](iteracion-09-01-control-de-acceso-por-rol.md)):** un único decorador `solo_superusuario` protege la base de datos, los productos y las eliminaciones (y, desde la 09-02, el módulo de usuarios). Un operador recibe **403** con la página del proyecto. La pantalla no le muestra lo que no puede usar. El servidor valida precio y total de lo que guarda (RDA-030, D2 a D4 y D7). El cambio de precio de un producto queda registrado (EVT-05, migración de Clase 1). Incluye la página de falla de CSRF. Las pruebas de la 02-05 se amplían con un usuario operador.
2. **Módulo de gestión de usuarios (09-02), solo superusuarios:**
   - listado de usuarios con su rol y su último acceso;
   - crear usuario con nombre de usuario, nombre, correo (lo usará la Épica 11), rol y contraseña inicial, validada con `AUTH_PASSWORD_VALIDATORS`;
   - editar nombre, correo y rol;
   - restablecer la contraseña de otro usuario;
   - **cambio de la propia contraseña** para cualquier usuario, superusuario u operador (vistas nativas de Django).
3. **Eliminación de usuarios con confirmación (09-03):** por decisión del desarrollador, un usuario **se borra de la base** (no se desactiva). El borrado exige:
   - una página de confirmación que explique las consecuencias con cifras: cuántos pedidos, pagos y eventos quedarán sin autor;
   - escribir el nombre de usuario para habilitar el botón (segunda confirmación);
   - petición POST con token CSRF.

   Reglas que la vista impide: un usuario no puede borrarse a sí mismo y el sistema nunca queda sin superusuario. El evento `usuario_eliminado` se registra a nombre de quien borra y guarda en su resumen el nombre de usuario borrado.
4. **Eventos de la gestión de usuarios (en 09-02 y 09-03):** `usuario_creado`, `usuario_modificado`, `rol_cambiado`, `contrasena_restablecida` y `usuario_eliminado`. Amplía el inventario cerrado de RDA-008: se estima de nuevo el crecimiento (despreciable) y se agregan las opciones al campo de tipo (migración de Clase 1).

**Pendiente que viene de la 08-10 (2026-12-24, RDA-035).** El candado de precio es **solo de pantalla**, una excepción temporal y declarada a «no restringir solo en la interfaz». **La cierra esta épica (09-01)** con la validación en el servidor de ITM-02 y RDA-030: el precio y el total de un operador se verifican contra el catálogo, en precio bruto. La validación **tiene que aceptar el precio 0** (hay ítems gratis; el negativo sigue abierto, A-01) y debe decidir qué pasa cuando un operador elige un producto sin precio de catálogo, que hoy no puede agregar. La prueba `test_c2_el_servidor_acepta_otro_precio_de_un_usuario_comun` cambia ahí.

**Pendientes que llegan del cierre de la Épica 08 (2026-12-24), los dos para la 09-01:**

- **Página de falla de CSRF:** hoy se ve sin formato, porque la política de contenido le bloquea el estilo. La 09-01 la reemplaza (D4 de la 08-02 y D12 de la 08-08).
- **El menú «Base de Datos» se muestra a todos los usuarios**, aunque sus pantallas son solo de superusuario (alcance 1: la navegación no muestra a un operador lo que no puede usar).

## Iteraciones

| Iteración | Nombre |
| :-------- | :----- |
| [09-01](iteracion-09-01-control-de-acceso-por-rol.md) | Control de acceso centralizado por rol |
| 09-02 | Módulo de gestión de usuarios |
| 09-03 | Eliminación de usuarios con confirmación |

## Decisiones de la épica

- **2026-10-27 · Dos roles sobre la tabla nativa, sin grupos (RDA-017, decisión del desarrollador).**
- **2026-10-27 · Borrado físico con doble confirmación (RDA-017, decisión del desarrollador).** **Consecuencia que se acepta:** `Pedido.creado_por`, `Pago.registrado_por` y `RegistroEvento.usuario` usan `on_delete=SET_NULL`, así que al borrar un usuario esos registros quedan sin autor y su autoría solo sobrevive en el texto del resumen de cada evento. La página de confirmación lo informa antes de borrar.
- ¿El evento guarda una copia del nombre del usuario en una columna propia (Clase 2), para que la autoría sobreviva al borrado en todos los eventos y no solo en el resumen? `PENDIENTE_DESARROLLADOR`, se decide en 09-03.
- ~~Respuesta a un operador que entra a una ruta prohibida (403 o redirección): `PENDIENTE_DESARROLLADOR`, se decide en 09-01.~~ **Resuelto el 2027-01-01: 403.** El admin de Django no cambia.
- **2026-12-31 · La RDA-030 prevalece sobre esta definición** (09-01, D1). El operador conserva al editar los precios guardados (D2) y se valida contra el precio que hoy propone la pantalla, con IVA, hasta la RDA-029 (D3).
- **2027-01-01 · Decisiones de la 09-01** (D4 a D9): $0 y negativos, el operador edita pagos y no elimina cotizaciones, redondeo con enteros y `Decimal`, tres etapas con dos despliegues y cuenta de operador de pruebas. Detalle en la [iteración](iteracion-09-01-control-de-acceso-por-rol.md).
- El admin de Django sigue disponible solo para superusuarios; el módulo nuevo existe porque el admin no está pensado para el uso diario del cliente.

## Fuera de alcance

- Más de dos roles o permisos por modelo.
- Registro de usuarios desde fuera ni recuperación de contraseña por correo (exigiría el canal de correo de la Épica 11; se puede evaluar allí).
- Desactivar usuarios en lugar de borrarlos (descartado por el desarrollador).

## Criterio de término

- Un operador recibe 403 en todas las rutas solo de superusuario (base de datos, productos, eliminaciones y módulo de usuarios) y no entra al admin (pruebas automatizadas que recorren las rutas).
- Un operador no puede guardar un precio ni un total alterados, tampoco con una petición armada a mano.
- Cambiar el precio de un producto deja un evento, sin el monto.
- Un superusuario crea, edita, cambia de rol, restablece la contraseña y borra un usuario desde la web, y cada acción deja su evento.
- Ninguna combinación de acciones deja el sistema sin superusuario ni permite borrarse a sí mismo (pruebas automatizadas).
- El borrado no procede sin la segunda confirmación.

## Notas

- **2026-10-27:** creada a pedido del desarrollador. Medido en la réplica (volcado del 2026-10-20): hoy hay un solo usuario y es superusuario.
