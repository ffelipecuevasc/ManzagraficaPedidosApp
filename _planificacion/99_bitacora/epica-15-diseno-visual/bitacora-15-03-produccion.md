# Bitácora 15-03 · Inicio de sesión · Producción y cierre

- **Fecha:** 2026-12-26
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** Terminada, con salvedades
- **Commit base:** `7ca99f9`, con `main` limpio.

## Resumen

La 15-03 se desplegó el 2026-12-26 como `v15.3-acceso` (commit `7ca99f9`) y se verificó en producción, sin retroceso. Se cierra como `Terminada` con salvedades. La próxima es la 15-04, sin iniciar. Solo documentos.

Marcas: [consola] es una salida que pegó el desarrollador; [captura], lo que se ve en sus capturas; [dicho], lo que informó. El agente no accedió a producción.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| Este archivo | Nuevo |
| `iteracion-15-03-inicio-de-sesion.md` | Estado `Terminada`, salvedades y evidencia de cada criterio |
| `iteracion-15-10-revision-final.md` | Tarea y criterio del nombre cortado en ventanas altas |
| `definicion-epica-15.md` | Estado de la épica y versión en producción |
| `auditoria-tecnica.md` | Aporte a AUD-06-002, que sigue Abierto |
| `docs/operacion/despliegue.md` | 3.37 (estado y resultado) y fila de la sección 5 |
| `registro-pendientes.md` | Cierre de la 15-03 |

## Verificación

### En el PC, antes de etiquetar [consola del desarrollador]

Huella `a64037c48294`; suite de 1.393 pruebas `OK` (2 omitidas); `check` sin problemas; `No changes detected`; `check --deploy` solo con `W005` y `W021`; sin cambios en `requirements.txt` ni en las migraciones.

### Producción (2026-12-26, hora de Chile)

| # | Comprobación | Resultado |
| :- | :----------- | :-------- |
| P1 | Línea base, 00:54:13 | Sin cambios locales, `v15.2-navegacion`, `nivel=ERROR` 1, `Missing staticfiles` 0 [consola] |
| P2 | Respaldo previo al checkout | `respaldo_26-12-2026_00-54-32.sql`, 1.715.195 bytes, 20 de 20 tablas, `VÁLIDO`, código 0, SHA-256 `f9f42e63fa0d44aa4bdf1d86920d02bde002df4c8617e2f8341617ff43f408e8` [consola] |
| P3 | Checkout, `collectstatic` y `check` | `v15.3-acceso`; 2 copiados, 269 sin cambios, 113 post-procesados; `check` sin problemas (00:55:17) [consola] |
| Reload | Un arranque nuevo | `Starting uWSGI` 00:55:28; `aplicacion_lista` 0,29 s [consola] |
| P4 | Ingreso en el computador | Bien [dicho] |
| P5 y P6 | Celular vertical y apaisado | Bien, en un Samsung Galaxy A55 con Chrome [dicho] |
| P7 | Claro y oscuro, computador y celular | Bien [dicho] |
| P8 | Aviso de credenciales, datos inventados, un intento | Bien [dicho] |
| P9 | Ingreso con teclado | Bien [dicho] |
| P10 | Gestor de contraseñas | Bien [dicho] |
| P11 | Consola del navegador | Sin errores [dicho] |
| P12 | `acceso-marca.svg` | `content-encoding: gzip`, 34,6 kB transferidos de 208 kB [captura] |
| P12 | Página de ingreso | 9 solicitudes, 136 kB transferidos, 435 kB de recursos [captura] |
| P13 | `server.log`, tras las comprobaciones | `nivel=ERROR` 1, igual que en P1; `Missing staticfiles` 0 [consola] |

`Ctrl+F5` en los equipos y aviso a quien usa el sistema [dicho]. No hubo retroceso.

### Hallazgo

- **El nombre de la imagen se corta en una ventana alta** [captura]: emulada de 1961 × 1608, a los lados faltan partes de la «M» y la «A». El desarrollador decide verlo en la 15-10.
- **Causa probable** [derivado, sin probar]: la imagen mide 864 × 900 y cubre su zona (`object-cover`). Desde 1024 px la zona toma el 60 % del ancho, así que en ventanas más altas que 16:10 queda más angosta que la imagen y se recortan los lados. Es el mismo efecto, mayor, visto en local a 1024 × 768.

### En el PC del agente

- `git rev-parse`: `v15.3-acceso` es una etiqueta anotada (objeto `02480fa`) sobre `7ca99f9`, igual que `main` y `origin/main`.
- `git diff --stat v15.2-navegacion v15.3-acceso`: sin cambios en `requirements.txt` ni en `pedidos/migrations/`; en `static/` y `templates/` cambian `tailwind.css`, `acceso-marca.svg` y `login.html`.
- Sin pruebas, servidor ni Playwright en este tramo: solo documentos. La verificación local está en la [bitácora de ejecución](bitacora-15-03.md).

## Migraciones

- Ninguna.

## Criterios de aceptación

Marcados en la iteración, cada uno con su evidencia. Todos cumplidos; el de las referencias y el del peso, con salvedad.

## Decisiones tomadas

- El nombre cortado en ventanas altas se ve en la 15-10 (desarrollador, 2026-12-26).
- La compresión quedó comprobada: **no se hace la versión `webp`** que pedía la tarea 1 en caso contrario.

## Pendientes y riesgos

- **Sin verificar:** Safari, Firefox, lector de pantalla y el bloqueo por intentos en producción (probado en local).
- **Peso:** el «antes» y el «después» sin comprimir son de local (226.874 y 436.046 B); en producción solo se midió el «después», así que no hay comparación de lo transferido.
- **A la 15-10:** el nombre cortado y el título «Login - Manza Gráfica».

## Commit sugerido

`Épica 15 - Iteración 15-03: cierra la iteración con la evidencia de producción de v15.3-acceso; solo documentos.`
