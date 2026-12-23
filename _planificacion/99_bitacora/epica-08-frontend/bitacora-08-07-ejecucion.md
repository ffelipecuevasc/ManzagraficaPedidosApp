# Bitácora 08-07 · Librerías JavaScript sin CDN (ejecución)

- **Fecha:** 2026-12-23
- **Agente:** Claude Code (Claude Opus 5.6)
- **Iteración:** [08-07](../../10_epicas/epica-08-frontend/iteracion-08-07-librerias-javascript-sin-cdn.md)
- **Estado:** `En revisión`; sin commit, etiqueta ni despliegue. Falta F6, que hace el desarrollador.
- **Base:** `main`, commit `0c5528b`, con el `pnpm add` del desarrollador (`package.json` y `pnpm-lock.yaml`).

## Aprobación (2026-12-23) [dicho]

- Inicio de la iteración y consulta previa: `package.json`, `pnpm-lock.yaml`, `.gitattributes`, `static/vendor/`,
  `static/js/` y `templates/partials/`.
- **D1 = B** (una sola parte, `v8.8-librerias-locales`, retroceso `v8.7-iconos-svg`, sin `v8.9`) y **D2 a D15 = lo
  recomendado** (RDA-033). El SRI del alcance 10 se reemplaza por D3 y AUD-05-009 se resuelve borrando el script.
- El desarrollador corrió `pnpm add -DE jquery@3.7.1 select2@4.1.0-rc.0 summernote@0.8.18`. El agente no instaló ni
  descargó nada.

## Antes de cambiar nada

- **Suite:** 1.279 pruebas, 2 omitidas y **un fallo: G17**, la huella de los estilos (1.198,8 s). Lo causa el
  `pnpm add`: la huella incluye `package.json`. Comprobado: con el `package.json` de `0c5528b`, la huella anotada
  coincide. Se resuelve al compilar.
- **Paquetes:** los tres `sha512` de `pnpm-lock.yaml` son los de la iteración.
- **S1 comprobado:** los archivos copiados pesan lo mismo que los de jsDelivr (tabla E3).
- **Mapa de Summernote:** su `.js` sí lo nombra en la última línea, así que se copia; sin él, `collectstatic` con
  huella fallaría.

### Medición (Playwright, `manzagrafica_e2e`, 1280 × 800, claro)

| Pantalla | Peticiones | A otros dominios | KB transferidos | KB descomprimidos |
| :------- | ---------: | ---------------: | --------------: | ----------------: |
| Acceso | 8 | 1 | 210,9 | 208,8 |
| Listado de pedidos | 13 | 6 | 383,8 | 667,0 |
| Panel | 13 | 6 | 342,7 | 625,9 |
| Nuevo pedido | 13 | 6 | 421,6 | 704,8 |

KB de 1.000 bytes, según la API de rendimiento. **No incluyen jQuery** (87,5 KB descomprimidos), porque
`code.jquery.com` no informa su tamaño al navegador. El servidor de desarrollo no comprime.

- **Consola:** un error, `$ is not defined`, en «Ingresar pago» (con y sin pedido fijo) y en «Editar pago»
  (AUD-05-009). La advertencia de los acordeones en el acceso es anterior. Los listados, el panel y los
  formularios, sin errores al cargar.
- **El panel se abrió sin `mysqldump`:** el servidor usó la variante de `pruebas.md`, 11.9, con una carpeta de
  respaldos ficticia que ya cubría el corte del día 15. El registro dice «paso respaldo: no corresponde hoy».

### Flujos en la versión anterior (1280 × 800, claro)

| Flujo | Resultado |
| :---- | :-------- |
| F1 | Buscar cliente, crear un producto, agregar, Enter en el precio (recalcula y no envía), abono y guardar: bien |
| F2 | Los ítems, el cliente y el texto se cargan; negrita, lista y cambio de tema conservan el texto |
| F3 | Crear cliente, agregar y quitar ítems, guardar, editar y convertir: bien, con los dos hallazgos de abajo |
| F4 | Editar un producto con descripción: bien |
| F5 | Pago desde el pedido, desde el menú con buscador y edición: guardan bien, con el error de consola |
| F6 | No probado en el navegador: el agente no puede elegir archivos |
| F7 | Seis peticiones a otros dominios en cada pantalla y una en el acceso |

**Vistos, anteriores a esta iteración y fuera de su alcance:**

1. En «Nueva cotización», «Detalles» es obligatorio, pero el editor oculta el campo: si queda vacío, el botón de
   guardar no hace nada ni avisa (solo un error en la consola).
2. Enter en los campos de la creación rápida de cliente intenta enviar el formulario completo. El navegador lo
   detiene por los campos obligatorios ocultos y tampoco avisa.

## Avance

- **Pruebas en rojo:** `test_librerias.py` (G33 a G39) falló entera antes de escribir código, salvo las 5 de
  `test_script_copiar_librerias.py`, que nacieron con el script.
- **Bloque A:** `scripts/copiar_librerias.py`, `static/vendor/` (14 archivos, 873.186 bytes, y su manifiesto),
  `.gitattributes`, rutas con `{% static %}` en la base, la cabeza y el acceso, SweetAlert2 retirada y
  `static/js/restaurar_bd.js`. El diálogo intercepta el envío del formulario, no el clic: detiene también el Enter.
- **Suite entre los bloques:** 1.296 pruebas (las 1.279 y 17 nuevas), 2 omitidas. Fallan solo G17 y las guardias
  del bloque B, todavía en rojo. También falló `test_nombre_de_la_base_de_pruebas`, por la forma de correrla: la
  suite se repartió en procesos simultáneos, cada uno con su base de pruebas, y esa prueba exige el nombre fijo.
  Desde la corrida siguiente va en una parte con los ajustes normales.
- **Bloque B:** cinco parciales de librerías y dos bloques en `base.html`; el acceso sin jQuery; `index.js` avisa en
  la consola si falta una librería y sigue funcionando; delegación en la tabla de ítems, con el nombre y la unidad
  escritos como texto; rama `CLONAR` fuera (AUD-05-018); script de `pago_form.html` borrado (AUD-05-009); selector
  de unidad nativo y editor en español.
- **Selector de unidad:** con la clase `form-select` quedaba con esquinas rectas y otro borde. Usa `form-control`,
  como los campos vecinos, en claro y oscuro.
- **Suite del bloque B:** 1.296 pruebas, 2 omitidas, un solo fallo: G17. `check` sin problemas y
  `makemigrations --check --dry-run` sin cambios. El ajuste del selector es posterior: se volvieron a correr los dos
  módulos que dibujan las pantallas (77 pruebas, el mismo fallo).
- **Primera revisión en el navegador, antes de compilar** (1280, claro): acceso y listado, 7 peticiones; «Nuevo
  pedido», 13; ninguna a otro dominio y sin errores, tampoco en «Ingresar pago». Precio con Enter, quitar ítem y
  totales correctos.
- **AUD-05-005 reproducido** con un producto inventado de $0: el precio del ítem parte en «0» y se puede agregar así.
  No se corrige aquí (D13).

## Después de compilar

El desarrollador corrió `compilar_css.py`, quitó los dos orígenes de la lista de Playwright y reconectó `/mcp` [dicho].

- **Suite completa:** 1.296 pruebas, 2 omitidas, **0 fallos** (G17 incluida). `check` sin problemas y
  `makemigrations --check --dry-run` sin cambios.
- **Mutaciones:** 9 de 9 detectadas por `test_librerias.py`: script de otro dominio, un byte cambiado en jQuery,
  vuelta de `Swal`, envío sin interceptar, pago sin Select2, acceso con jQuery, `onclick` generado, nombre del ítem
  como HTML y `$` en línea en el pago. Los archivos quedaron idénticos (misma huella del árbol antes y después).

### Medición (mismo método, 1280 × 800, claro)

| Pantalla | Peticiones antes → después | A otros dominios | KB descomprimidos antes → después |
| :------- | -------------------------: | ---------------: | --------------------------------: |
| Acceso | 8 → 7 | 1 → 0 | 296,3 → 209,8 |
| Listado de pedidos | 13 → 7 | 6 → 0 | 754,5 → 305,5 |
| Panel | 13 → 7 | 6 → 0 | 713,4 → 264,4 |
| Nuevo pedido | 13 → 13 | 6 → 0 | 792,3 → 720,5 |

- El «antes» suma aquí los 87,5 KB de jQuery que la API no informaba, para comparar lo mismo [derivado].
- **Los KB transferidos no son comparables en local:** los CDN comprimen y el servidor de desarrollo no («Nuevo
  pedido» pasa de 421,6 a 724,4). Lo real se mide en el día 0.
- Al mostrarse el editor se suma su fuente de íconos (`summernote.woff2`), también local: una petición más.

### Flujos en la versión nueva (Playwright, `manzagrafica_e2e`)

| Flujo | 1280 claro | 1280 oscuro | 360 claro y oscuro |
| :---- | :--------- | :---------- | :----------------- |
| F1 | Bien, con pegado, negrita, lista y cambio de tema con texto escrito | Bien, sin repetir pegado ni cambio de tema | No se puede completar (abajo) |
| F2 | Bien | Bien | No se puede completar |
| F3 | Bien: nueva, editar y convertir | Bien | No se puede completar |
| F4 | Bien: nuevo y editar | Bien: editar | No se puede completar |
| F5 | Bien: desde el pedido, desde el menú y edición | Bien | No se puede completar |
| F6 | **No probado:** el agente no puede elegir archivos ni abrió la pantalla | Ídem | Ídem |
| F7 | Acceso, panel y listados sin errores | Sin errores | Sin errores |

- **A 360 px** el menú fijo de 256 px deja unos 40 px al contenido y tapa los botones. Es anterior (nota de la 14-06 en
  la auditoría) y `base.html` no cambió en eso. Ahí solo se comprobó que las pantallas cargan, sin errores ni
  peticiones externas.
- **Pegado:** el texto con formato entra como texto plano. Los montos guardados coinciden con los de la pantalla.
- **Consola:** ningún error nuevo. Quedan la advertencia de los acordeones en el acceso y los dos avisos de Enter en
  la creación rápida, ambos anteriores.
- El puerto 8001 quedó apagado (`000`). En `manzagrafica_e2e` quedan los registros inventados de estos flujos.

**Otro hallazgo anterior:** dentro del editor las listas se ven sin viñetas ni números, porque el reinicio de Tailwind
las quita. Se guardan bien.

## Archivos

- **Nuevos:** `static/vendor/`, `static/js/restaurar_bd.js`, `scripts/copiar_librerias.py`, cinco parciales en
  `templates/partials/`, `test_librerias.py`, `test_script_copiar_librerias.py`, esta bitácora y la plantilla de
  evidencia.
- **Código:** `index.js`, `tailwind.css` (compilado), `base.html`, `_head.html`, `login.html`, los formularios de
  pedido, cotización, producto y pago, `restaurar_bd.html` y `forms.py`.
- **Pruebas:** `test_bloqueo_envio.py`, `test_parciales.py` y `test_plantillas_y_estaticos.py`.
- **Configuración:** `package.json`, `pnpm-lock.yaml`, `.gitattributes` y la lista de Playwright (la editó el
  desarrollador).
- **Documentos:** iteración, definición, registro, RDA-033, auditoría, `despliegue.md` (3.32), `pruebas.md` (11.10 y
  11.11) y `politica-de-contenido.md`.

## Sin verificar

- «Restaurar BD» en el navegador (F6), incluido si el Enter se saltaba el aviso en la versión desplegada.
- Datos reales, teléfono, Safari, Firefox y lector de pantalla.
- Compresión, caché y `collectstatic` del servidor: día 0.

## F6 para el desarrollador

En local, con superusuario y **solo** con un `.sql` de una línea de comentario (`pruebas.md`, 11.10). Con la palabra
`RESTAURAR` escrita: Enter abre el aviso con «Cancelar» enfocado; Escape y «Cancelar» no envían nada; «Sí, restaurar
ahora» responde que el archivo no es un respaldo válido y que no se tocó la base.
