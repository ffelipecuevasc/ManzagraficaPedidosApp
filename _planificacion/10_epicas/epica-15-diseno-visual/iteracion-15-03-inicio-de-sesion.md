# Iteración 15-03 · Inicio de sesión

- **Épica:** 15 · Diseño visual
- **Estado:** Terminada (2026-12-26), con salvedades: sin verificar Safari, Firefox, lector de pantalla ni el bloqueo por intentos en producción; el nombre de la imagen se corta en ventanas altas (a la 15-10); y lo transferido «antes» no se midió en producción. Desplegada como `v15.3-acceso` (commit `7ca99f9`) y verificada, sin retroceso ([producción](../../99_bitacora/epica-15-diseno-visual/bitacora-15-03-produccion.md)). Texto anterior: En revisión (2026-12-26): en `465b756`, con el despliegue preparado ([`despliegue.md`, 3.37](../../../docs/operacion/despliegue.md)); sin etiqueta ni despliegue ([bitácora](../../99_bitacora/epica-15-diseno-visual/bitacora-15-03.md)). Texto anterior: En revisión (2026-12-25): implementada y revisada en local; sin commit, etiqueta ni despliegue. Texto anterior: Pendiente.
- **Subfase del plan:** ninguna (anexo 5.4 del plan; RDA-032)
- **Depende de:** 15-02
- **RDA relacionadas:** RDA-016, RDA-032
- **Hallazgos que cierra:** Aporta a AUD-06-002
- **Cambio de esquema:** Ninguno
- **Respaldo previo al despliegue:** Sí, el de rutina
- **Etiqueta propuesta:** `v15.3-acceso`
- **Referencia visual:** [oscuro](referencias/capturas/acceso-oscuro.webp) · [claro](referencias/capturas/acceso-claro.webp) · [celular](referencias/capturas/acceso-celular.webp) · HTML en `referencias/html/acceso-*.html`
- **Reglas comunes:** [definición de la épica](definicion-epica-15.md#reglas-comunes-a-todas-las-iteraciones)

## Objetivo

Que la primera pantalla transmita la marca sin estorbar el ingreso: imagen a la izquierda, formulario a la derecha.

## Qué hay hoy

Leído en `main` = `e20300c` (2026-12-15). Verificar de nuevo en el paso 0.

- `registration/login.html`, servido por `LoginView` en `PedidosApp/urls.py`. Es una página independiente: no extiende `base.html`.
- Una sola tarjeta centrada con el logotipo, los dos campos, el botón y el cambio de tema.
- **Dos avisos:** «Acceso bloqueado por 15 minutos» cuando `form.bloqueado` (04-08, mismo mensaje exista o no el usuario) y «Credenciales incorrectas», que parpadea (`animate-pulse`).
- **Bloqueo de doble envío** con un script propio sobre `#form-acceso` y `#btn-acceso`, y los atributos `data-texto-normal`, `data-texto-procesando`, `data-icono-normal` y `data-icono-procesando` (00-06).
- Campo oculto `next` y cambio de tema con `#theme-toggle`.

## Tareas

1. Copiar `referencias/recursos/acceso-marca.svg` a `static/img/acceso-marca.svg`, **sin modificarlo**. Pesa unos 200 KB; si el servidor lo entrega sin comprimir, ofrecer además una versión `webp` de 1728 × 1800 y usar la que pese menos. Anotar ambos pesos. **(2026-12-26)** Producción lo entrega con gzip, 34,6 kB de 208 kB [captura]: no hace falta la versión `webp`.
2. **Desde 1024 px:** dos zonas a pantalla completa, **60 % imagen y 40 % formulario**. La imagen cubre su zona sin deformarse (`object-cover`) y va con un `<img>` con texto alternativo, ancho y alto declarados.
3. **Zona derecha:** fondo `#0A0A0A` en modo oscuro y `#FFFFFF` en modo claro. Logotipo con «GRÁFICA» inclinado, «SISTEMA DE CONTROL INTERNO», «Bienvenido», campos, botón «Ingresar al sistema», pie y cambio de tema. Ancho máximo del formulario: 384 px.
4. **Bajo 1024 px:** imagen arriba, como banda de 304 px de alto, y formulario debajo, sin repetir el logotipo, como en la referencia de celular. En una pantalla baja o apaisada la banda se reduce para que el botón siga a la vista. **(2026-12-25, decidido en la ejecución [dicho])** En pantallas anchas y altas (tablet) la banda crece hasta el 70 % del ancho, para que el nombre de la imagen no salga cortado; en un celular vertical sigue en 304 px.
5. **Avisos** sobre el formulario, sin parpadeo, con `role="alert"`, ícono y los textos actuales palabra por palabra.
6. `autocomplete="username"` y `autocomplete="current-password"` en los campos, que hoy no los tienen.
7. Mantener el bloqueo de doble envío, el campo `next`, el `csrf_token` y los identificadores `id_username`, `id_password`, `form-acceso`, `btn-acceso` y `theme-toggle`: los usan las pruebas, Playwright y `index.js`.

## Qué no cambia

- La vista, el límite de intentos, los mensajes y las rutas.
- La página sigue siendo pública y no muestra datos del sistema.

## Pruebas

- La página responde 200 y contiene los identificadores, el campo `next` y el `csrf_token`.
- Con credenciales malas y con el acceso bloqueado muestra su aviso exacto y no contiene `animate-pulse`.
- Las pruebas del límite de acceso (04-08) siguen en verde sin cambios.

## Criterios de aceptación

- [x] A 1280 px la imagen ocupa el 60 % del ancho y el formulario el 40 %, con un margen de 1 punto. Medido en local: 60,00 %. En producción, el computador se ve bien [dicho, 2026-12-26].
- [x] Coincide con las tres referencias, a juicio del desarrollador. **(2026-12-26)** Aprobó todas las capturas de `.playwright-mcp/15-03/` [dicho]. **Salvedad:** en producción, con una ventana emulada de 1961 × 1608, el nombre se corta a los lados [captura]; se ve en la 15-10.
- [x] Aviso de credenciales y de bloqueo revisados en ambos modos y a 360 px. En local, los dos avisos. En producción, el de credenciales, con datos inventados y un intento [dicho]; el de bloqueo no se provocó.
- [x] Se ingresa solo con el teclado y el gestor de contraseñas reconoce los campos. El teclado, comprobado en local; ~~el gestor lo revisa el desarrollador.~~ **(2026-12-26)** El gestor reconoce los campos en su PC [dicho]. ~~En producción se vuelve a mirar (3.37, P10).~~ En producción, teclado y gestor bien [dicho, 2026-12-26].
- [x] Doble clic en «Ingresar al sistema» envía una sola vez. En local: un solo POST.
- [x] Peso transferido de la página, antes y después, en la bitácora. **Cumplido con salvedad** (2026-12-26): en local, sin comprimir, 226.874 B antes y 436.046 B después; en producción, después, 136 kB transferidos y 435 kB de recursos en 9 solicitudes [captura]. Lo transferido «antes» no se midió en producción.

## Fuera de alcance

- Botón para mostrar la contraseña, recuperación de clave o «recordarme»: no se agregan.

## Datos requeridos del cliente

- Ninguno.
