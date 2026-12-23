# Bitácora 08-06 · Tipografías e íconos autoalojados (ejecución de la parte B)

- **Fecha:** 2026-12-23
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Iteración:** [08-06](../../10_epicas/epica-08-frontend/iteracion-08-06-tipografias-e-iconos-autoalojados.md)
- **Alcance de esta ejecución:** solo la **parte B** (íconos SVG). La parte A está en [su bitácora](bitacora-08-06-ejecucion.md).
- **Estado final:** `En revisión` (parte B hecha en local; sin commit, etiqueta ni despliegue).
- **Base:** `main`, commit `5cc74a6`, árbol limpio al empezar.

## Aprobación (2026-12-23) [dicho]

- Inicio de la parte B, con la parte A desplegada y verificada.
- **D4 a D10 y D12 = opción A.**
- Íconos de contorno (`-outline`).
- **Consulta previa** dada para crear `static/icons/` y `pedidos/templatetags/`.
- La licencia de Material Symbols está en `..\descargas-0806\`, fuera del repositorio. El agente no instala ni descarga nada.

## Suite y conteo antes de cambiar nada

- Suite completa: **1.263 pruebas, `OK`, 2 omitidas** (1.127,7 s).
- Conteo en `main`, igual al de la iteración: 258 elementos en plantillas (247 con el nombre escrito y 11 con
  variable o condición), 6 inserciones en `index.js`, 25 `icono=` en `include`, 3 desde `base_datos.py`,
  114 nombres distintos y **110 archivos necesarios** (60.317 bytes), todos en las referencias de la Épica 15.
- **Única diferencia:** 2 de los 258 elementos no son `<span>`, son los `<button>` de búsqueda de clientes y
  de productos, que llevan la clase del ícono en el propio botón.

## Foto del «antes»

- **Cajas:** 108 volcados en `.playwright-mcp/08-06b/antes/` (27 pantallas × 360 y 1280 px × claro y oscuro):
  acceso, listado, detalle, nuevo, editar y duplicar pedido, clientes, cliente nuevo, productos, producto,
  cotizaciones, cotización nueva y detalle, pagos, pago nuevo, estadísticas de pagos y de pedidos, trabajo
  semanal, eliminar producto, desplegable abierto, alerta, dos «sin resultados», menú abierto, y Base de
  datos, 404 y 500 con la variante del servidor (superusuario temporal creado y borrado: quedan 0).
  La función de captura quita las clases `icono` y `material-icons-round` y marca lo que está dentro de un
  ícono, para que el interior no cuente en la huella.
- **Capturas para mirar:** claro a 1280 (todas las pantallas), algunas a 360 y algunas en oscuro.
- **Peticiones** (sin caché), del listado: 15, de ellas 2 a Google (`fonts.googleapis.com` y
  `fonts.gstatic.com`); acceso, 10 y 2; «Nuevo pedido», 15 y 2.
- **Estáticos recolectados** (`collectstatic` con manifiesto a una carpeta temporal): 277 archivos,
  3.288.954 bytes, `du -sh` 4,0 MB.
- **Peso del HTML y tiempo de respuesta** [captura del desarrollador, antes de tocar plantillas; el hook
  `bloquear_lectura_env.py` bloqueó el script al agente]. Cliente de pruebas de Django en la base inventada,
  30 peticiones por pantalla, alternadas, tras 5 de calentamiento:

  | Pantalla | HTML | gzip | Mediana | P90 |
  |---|---|---|---|---|
  | Listado | 61.262 B | 5.562 B | 11,6 ms | 12,1 ms |
  | Nuevo pedido | 116.358 B | 14.392 B | 69,9 ms | 78,7 ms |

## Avance

- **Guardias G27 a G32 en rojo** antes de escribir código: 9 fallos y 11 errores. El recorrido de pantallas de
  G22 pasó a una clase común para que G31 dibuje las mismas; G22 sigue en verde.
- **`static/icons/`:** 110 SVG copiados sin modificar desde las referencias y
  `LICENSE-MaterialSymbols.txt` (11.357 bytes).
- **Etiqueta** `pedidos/templatetags/iconos.py`. La carpeta `templatetags/` ya existía. La ruta de los SVG
  sale de la ubicación del módulo, no de `settings.BASE_DIR`, que G22 reemplaza en las pruebas.
- **`index.css`:** reglas `.icono`.
- **`comparar_cajas.py`:** ignora el interior de cada ícono, tapa su caja en las imágenes y avisa si cambia la
  cantidad de íconos; sigue leyendo los volcados de la parte A. Demostrado con capturas inventadas: un cambio
  solo interior no se informa, y sí se informan la caja 2 px más ancha, un elemento 3 px más abajo, un píxel
  fuera del ícono y un ícono que falta.
- **Reemplazo por tramos**, con la suite completa después de cada uno. En los cinco solo fallaron guardias que
  todavía no se podían cumplir, sin errores (1.279 pruebas, 2 omitidas):

  | Tramo | Qué | Fallos esperados |
  | :---- | :-- | ---------------: |
  | 1 | Parciales, base y los nombres `icono=` de los `include` | 7 |
  | 2 | Acceso, 404, 500 y `<template id="iconos-js">` | 7 |
  | 3 | Pantallas por dominio | 6 |
  | 4 | `base_datos.py` y la insignia del disco | 5 |
  | 5 | `index.js` con `iconoHtml()` (D8) | 3 |

- **Accesibilidad en el mismo paso:** `aria-label` en los controles de solo ícono (el texto de `title` cuando
  existía), `role="img"` en el ícono del IVA y `aria-sort` en el encabezado que ordena el listado de pedidos.
- **Flechas de orden del listado:** el ícono activo se decide por el orden exacto. Antes bastaba que `?orden=`
  contuviera el nombre de la columna; solo cambia con una dirección inválida escrita a mano.
- **Paso 6:** salieron la hoja de Material Icons, los dos `preconnect` y el `<style>` del acceso. Los tres
  módulos tocados: 144 pruebas y un solo fallo, la huella de los estilos (G17), que se resuelve al compilar.
- **Pruebas actualizadas:** `test_parciales.py` y `test_pantalla_bd.py` comprueban el `data-icono` nuevo donde
  antes comprobaban el nombre de la tipografía; el orden del `<head>` pierde las tres líneas de Google, y la
  prueba del acceso exige ahora sus dos íconos de envío y ningún `<style>`.
- **Paso 7 (desarrollador):** compiló (`tailwind.css` 85.950 bytes, huella `9e4643645e8b`), quitó los dos
  orígenes de Google de la lista de Playwright y reconectó el navegador.
- **Suite con los estilos compilados:** 1.279 pruebas en verde, 2 omitidas; `check` sin problemas y
  `makemigrations --check --dry-run` sin cambios.
- **Peticiones:** el acceso pasa de 10 a 8 y el listado y «Nuevo pedido» de 15 a 13; ninguna va a Google ni a
  `static/icons/`.
- **Primera foto del «después» (solo claro): se movieron cajas.** En el acceso a 360 px todo baja o sube 1 px y
  el bloque del botón «Modo oscuro» pasa de 26 a 24 px de alto. Causa [inferido de los volcados]: la línea base
  del `span` de un ícono queda 0,136 em más arriba que la de Material Icons; `vertical-align` lo compensa dentro
  de una frase, pero no cuando el ícono es hijo de un contenedor flex. Corregirlo cambia una regla que la
  iteración describe (`display:inline-block`): se detuvo la foto y se preguntó.
- **Corrección aprobada (opción A):** `.icono` pasa a `inline-flex`, con `flex-wrap`, `align-content:flex-start`,
  `align-items:center` y un `::after` de ancho cero; queda anotado en la iteración. Inventario de las clases que
  recibe cada ícono (279 usos, ninguna por variable): cambiaron `block` a `flex justify-center` en el estado
  vacío compacto, `block` a `flex` en los dos botones de buscar y `dark:block` a `dark:inline-flex` en el botón
  de tema. `hidden`, `dark:hidden`, `align-middle` y `p-1.5` se quedan.
- **`comparar_cajas.py`** ahora compara además la posición de cada dibujo con la del glifo anterior (1 px) y
  escribe todos los detalles en el archivo. Demostrado: informa un SVG 3 px más abajo en una caja igual y una
  caja sin dibujo.
- **Segunda compilación (desarrollador):** `tailwind.css` 86.001 bytes, huella `30735e185776`.
- **Clases renombradas en el comparador:** como la huella incluye el texto de las clases y el botón de tema está
  en el menú de casi todas las pantallas, se emparejan las tres clases cambiadas, solo en cajas de ícono y
  comparando igual posición y tamaño; el informe las nombra. Demostrado: otra clase, o la renombrada en algo que
  no es ícono, sí se informan. La suite completa marcó que el archivo tenía clases de color (G18); se
  reescribió sin ellas.

## Comparación final

Foto completa repetida: 108 volcados y sus capturas. El comparador lo corrió el desarrollador, porque la regla
que prohíbe comandos que nombren `playwright` alcanza a la carpeta de los volcados.

- **Cajas y textos:** 47.480 comparados; **1 captura con una diferencia de más de 1 px** (máximo 2,7 px).
- **Imágenes:** 31 comparadas, tapando los íconos; 2 difieren.

| Captura (claro, 1280) | Diferencia | Causa |
|---|---|---|
| Base de datos | Un texto 2,7 px más angosto y sus píxeles | El tiempo medido cambió: «Medido en 0,000 s.» a «0,001 s.» |
| Trabajo semanal | Píxeles en «Total atrasados» | El bloque parpadea (`animate-pulse`) |

Ninguna viene de los íconos. El acceso quedó idéntico al «antes» en las cuatro combinaciones.

## Peso, peticiones y estáticos

| Medida | Antes | Después |
|---|---|---|
| Peticiones: acceso / listado / Nuevo pedido | 10 / 15 / 15 | 8 / 13 / 13 |
| De ellas, a Google | 2 en cada pantalla | 0 |
| Estáticos recolectados (archivos) | 277 | 499 |
| Estáticos (bytes) | 3.288.954 | 3.443.853 |
| En bloques de 4 KiB | 4.083.712 | 5.009.408 |
| `du -sh` | 4,0 MB | 4,6 MB |

El disco sube unos 904 KiB en bloques (0,17 % de la cuota), bajo la estimación de la iteración (1,2 a 1,5 MiB).
HTML y tiempo de respuesta, con `medir_paginas.py` corrido por el desarrollador (cliente de pruebas de Django,
`manzagrafica_e2e`, 30 peticiones, mismo día):

| Pantalla | HTML (bytes) | Comprimido con gzip | Mediana | P90 |
|---|---|---|---|---|
| Listado, antes | 61.262 | 5.562 | 11,6 ms | 12,1 ms |
| Listado, después | 105.727 | 11.848 | 13,9 ms | 14,5 ms |
| Nuevo pedido, antes | 116.358 | 14.392 | 69,9 ms | 78,7 ms |
| Nuevo pedido, después | 143.513 | 20.610 | 69,9 ms | 73,9 ms |

El HTML sube 44.465 bytes en el listado y 27.155 en «Nuevo pedido» (la iteración estimaba unos 46 KB en este),
unos 6 KB comprimidos en cada uno. El listado tarda 2,3 ms más; «Nuevo pedido», lo mismo. Si producción
comprime el HTML, no está verificado: se mira en P4 del día 0 (riesgo 5 de la iteración).

## Mutaciones

| Cambio provocado | En rojo |
|---|---|
| Nombre de ícono mal escrito en `producto_list.html` | G28 |
| Quitar el `aria-label` del botón «Buscar» | G31 (plantillas y pantallas dibujadas) |
| `<script>` dentro de `search-outline.svg` | G29 |

Los dos archivos quedaron con la misma suma SHA-256 que antes.

## Revisión de pantallas (Playwright MCP, base inventada)

Las 27 pantallas de la foto del «antes», a 360 × 800 y 1280 × 800, en claro y oscuro. Consola: la advertencia de
acordeones del acceso y el `$ is not defined` de «Registrar Pago» (AUD-05-009), ambos anteriores. El servidor
quedó apagado (`000`) y el superusuario temporal, borrado.

## Verificación final

- `python manage.py test pedidos`: **1.279 pruebas, `OK`, 2 omitidas** (1.031,7 s).
- `check` sin problemas; `makemigrations --check --dry-run` → `No changes detected`. Sin migraciones.

## Archivos

- **Nuevos:** `static/icons/` (110 SVG y la licencia), `pedidos/templatetags/iconos.py` y esta bitácora.
- **Plantillas:** `templates/` (base, 404, 500, acceso y parciales) y las pantallas de `pedidos/templates/`.
- **Estáticos y código:** `static/css/index.css`, `static/css/tailwind.css` (compilado por el desarrollador),
  `static/js/index.js`, `pedidos/base_datos.py`.
- **Pruebas y diagnóstico:** `test_plantillas_y_estaticos.py`, `test_parciales.py`, `test_pantalla_bd.py` y
  `scripts/diagnostico/comparar_cajas.py`.
- **Documentos:** `despliegue.md` (3.31), `pruebas.md`, la iteración y el registro.
- **Del desarrollador:** `.claude/mcp/playwright.config.json` (los dos orígenes de Google).

## Comandos que no corrí

- `medir_paginas.py`: el hook `bloquear_lectura_env.py` lo bloquea; lo corre el desarrollador.
- El comparador sobre los volcados: ver arriba.
- Un `grep -r` sobre la raíz (hook) y un `git status` que nombraba `.claude` (permiso), ambos mal armados y sin
  necesidad. No se repitieron.

## No verificado

Safari y Firefox; un teléfono real; los datos reales de la réplica; producción.
