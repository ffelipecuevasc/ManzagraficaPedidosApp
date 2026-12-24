# Política de contenido

Desde la iteración 08-08, la aplicación envía en cada respuesta la cabecera `Content-Security-Policy`: el navegador **bloquea** lo que no cumple. Antes (04-09) solo lo anotaba. Esta página dice qué permite, qué no se puede escribir en el código, cómo leer lo que bloquea y cómo volver atrás sin desplegar.

**Estado (2026-12-24):** en producción desde `v8.9-politica-estricta`, **bloqueando**, con `CSP_MODO` sin definir en el servidor. Retroceso de código: `v8.8-librerias-locales` (`despliegue.md`, 3.33 D), que vuelve a solo observar. Antes de retroceder, prueba con `CSP_MODO=observar` (más abajo).

## Qué permite

Solo el propio sitio (`'self'`) para scripts, estilos, fuentes, peticiones y envíos de formularios; imágenes del sitio y `data:` (flechas de los selectores, marcas de las casillas y Summernote); ningún objeto incrustado (`object-src 'none'`) y ningún sitio puede mostrar la aplicación en un marco (`frame-ancestors 'none'`, además de `X-Frame-Options: DENY`).

- Se configura en `PedidosApp/settings.py` (`SECURE_CSP` y `CSP_MODO`).
- No hay un punto que reciba reportes: nada se guarda en la base ni se envía a terceros.
- Es una segunda defensa. La primera sigue siendo limpiar el HTML del editor (04-07), que desde la 08-08 también se hace al pintarlo en los formularios de edición.
- La respuesta del PDF lleva la misma política; no hizo falta eximirla.
- Las páginas técnicas de error de `DEBUG=True` van exentas (lo hace Django).
- **Excepción conocida:** la página de falla de CSRF (403) de Django trae estilos en línea y se ve sin formato, con el texto legible. La reemplaza la 09-01.

## Qué no se puede escribir

El navegador no distingue tu código del que alguien inyectó, así que bloquea ambos. En plantillas y en HTML armado desde JavaScript o Python:

| No | En su lugar |
| :-- | :---------- |
| `<script>…</script>` sin `src` | Un archivo en `static/js/` |
| `onclick="…"` y cualquier `on…=` | `data-accion="…"` y una escucha en `index.js` |
| `style="…"` y `<style>` | Clases de Tailwind; para valores calculados, atributos SVG (`width`, `stroke-dasharray`), con `unlocalize` en los números |
| Archivos de otro dominio | Alojarlos en `static/` |

`elemento.style.width = '40%'` desde un archivo propio sí está permitido. El PDF (`cotizacion_pdf.html`) puede usar estilos: lo lee WeasyPrint en el servidor.

Las guardias de `pedidos/tests/test_sin_codigo_en_linea.py` fallan si vuelve algo de la tabla. Leen código y HTML: no reemplazan mirar la consola.

## Cómo leer lo que bloquea

1. Abre el sitio en Chrome o Edge y pulsa `F12`.
2. Pestaña **Red**: elige la primera petición de la página (el documento) y mira las cabeceras de la respuesta. Debe traer `Content-Security-Policy` y **no** `Content-Security-Policy-Report-Only`. (En la respuesta de un PDF, el visor del navegador puede mostrar solo `frame-ancestors`.)
3. Pestaña **Consola**, con el filtro `Content Security Policy`: cada infracción dice qué directiva se violó (`script-src`, `style-src`…) y si fue bloqueada o solo anotada (`report-only`). No busques `[Report Only]`: las versiones recientes del navegador no escriben ese prefijo. Los avisos de observación salen en nivel informativo.
4. Si anotas algo, anota **solo conteos, directiva y pantalla**. Nunca la dirección con parámetros ni textos de la página: pueden traer nombres o teléfonos de clientes.

Los errores que causen las extensiones del navegador no son de la aplicación: repite en una ventana privada sin extensiones.

## Volver a observar o apagar (`CSP_MODO`)

Sirve si algo dejó de funcionar o de verse y se sospecha de la política. No requiere código ni `collectstatic`.

| `CSP_MODO` | Qué hace |
| :--------- | :------- |
| sin definir | **Bloquea** (lo normal) |
| `observar` | Anota en la consola y no bloquea. `frame-ancestors` no rige en este modo |
| `apagar` | No envía ninguna cabecera de política (`X-Frame-Options` sigue) |
| cualquier otro valor | Bloquea. Ningún valor impide que el sitio arranque |

El texto tiene que ser **exacto** (minúsculas, sin espacios).

1. En el `.env` del servidor (pestaña **Files** de PythonAnywhere), agrega:

   ```
   CSP_MODO=observar
   ```

2. **Un** Reload de la web app, confirmado con «Detectar reinicios de uWSGI» y `DESDE_CL` (`despliegue.md`, 3.6 y 3.14 B, paso 6).
3. **Confírmalo en la pestaña Red:** recarga la página y mira la cabecera.

En local, `$env:CSP_MODO = "observar"` en PowerShell antes de `runserver` (tiene prioridad sobre el `.env`); con `Remove-Item Env:CSP_MODO` vuelve.

**Para volver a bloquear:** borra la línea del `.env` y haz un Reload. La política no deja memoria en el navegador (a diferencia de HSTS): el cambio rige desde la siguiente carga.

La variable `CSP_OBSERVACION` de la 04-09 ya no existe: si quedó en algún `.env`, se ignora.

## Historia

El inventario de la 04-09 está en `_planificacion/10_epicas/epica-04-seguridad/iteracion-04-09-politica-de-contenido-en-observacion.md`; el de la 08-08, en su iteración.
