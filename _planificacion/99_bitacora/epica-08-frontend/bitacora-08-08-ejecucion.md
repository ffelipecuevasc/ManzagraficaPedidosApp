# Bitácora 08-08 · Ejecución (bloque A)

- **Fecha:** 2026-12-24
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Iteración:** [08-08 · Política de seguridad de contenido estricta](../../10_epicas/epica-08-frontend/iteracion-08-08-politica-de-contenido-estricta.md)
- **Estado final:** En revisión (solo el bloque A). La iteración sigue `En ejecución`: el bloque B no se ha empezado.
- **Base:** `main`, commit `445c048`, árbol limpio al empezar.

## Aprobaciones

- Inicio, D1 a D12 con la opción A (RDA-034) y consulta previa (`settings.py`, `templates/`, `static/`, archivos nuevos en `static/js/`).
- Solo el bloque A, pasos 1 a 7.
- **Conteo de E5 en la réplica local [consola del desarrollador]:** Pedido 0, Cotizacion 0, Producto 0. No es un dato de producción.

## Resumen

Se sacó de las páginas del navegador todo lo escrito en línea: tres scripts, tres manejadores, cinco `style=` y un bloque `<style>`. Los tres campos del editor ahora limpian el contenido al pintarlo y el editor se crea sin su cuadro de ayuda. La política no cambió: sigue solo observando. No se tocó `settings.py`, no se definió `SECURE_CSP` ni `CSP_MODO`.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `static/js/acceso.js`, `pedido_envio.js`, `producto_bruto.js` | Nuevos: los tres scripts que estaban en las plantillas, sin cambios de lógica (D1) |
| `static/js/index.js` | Una sola escucha para `data-accion` (`imprimir`, `recargar`) y editor sin `helpDialog` (D2 y D5) |
| `templates/registration/login.html`, `pedidos/.../pedido_form.html`, `producto_form.html` | Cargan su archivo en lugar del script en línea |
| `templates/500.html`, `pago_detail.html`, `pedido_detail.html` | `onclick` por `data-accion` |
| `panel/dashboard.html` | Dona y barras de clientes en SVG (D3) |
| `estadisticas/estadisticas_pagos.html` | Tres barras en SVG, números con `unlocalize` |
| `trabajo_semanal/trabajo_semanal.html` | Anillo en SVG; sin bloque `<style>` |
| `pedidos/forms.py` | `AreaDeEditor`: limpia al pintar en `detalles_pedido`, `detalles` y `descripcion` (D4) |
| `static/css/tailwind.css` | Compilado por el desarrollador (clases `fill-*`) |
| `pedidos/tests/test_sin_codigo_en_linea.py` | Nuevo: guardias G40 a G43 y G45 a G48 |
| `test_bloqueo_envio.py`, `test_parciales.py`, `test_librerias.py` | Leen los archivos nuevos en lugar del script en línea |
| `_planificacion/` | Estado de la iteración, RDA-034, nota en AUD-03-001, registro y esta bitácora |

## Verificación

### Línea base (antes de tocar)

- `python manage.py test pedidos`: 1296 pruebas, OK, 2 omitidas.
- `check` sin problemas; `makemigrations --check --dry-run` sin cambios.
- Capturas del panel, Finanzas y Trabajo semanal a 1280, claro y oscuro, en `.playwright-mcp/` (no versionadas).

### Guardias en rojo

- Antes de corregir: 17 pruebas, 31 fallas y 1 error (el error era la falta de `data-tramo`, esperado). Después se reforzó la prueba del anillo con un pedido atrasado.
- G44 no se escribió: es del bloque B.

### Después

- Pruebas dirigidas (guardias nuevas, envío, parciales, librerías y limpieza): 86, OK. Luego se ajustaron los SVG; lo cubre la suite completa.
- **Suite completa sin compilar el CSS:** 1313 pruebas (17 nuevas), **1 falla esperada** y 2 omitidas. La falla es `test_la_huella_coincide_con_las_fuentes`: cambiaron las fuentes y falta compilar.
- **CSS compilado por el desarrollador:** `static/css/tailwind.css`, 86.344 bytes, huella `f7a878715334`.
- **Suite completa con el CSS compilado:** 1313 pruebas, `OK`, 2 omitidas.
- `check` sin problemas y `makemigrations --check --dry-run` sin cambios.

### Infracciones `[Report Only]` por pantalla

«Antes» es la medición de E4 (1280, claro con un cambio a oscuro). «Después»: el agente con Playwright MCP contra el 8001, usuario común y datos inventados, a **360 y 1280, claro y oscuro**.

| Pantalla | Antes | Después |
| :------- | :---- | :------ |
| Acceso | 1 | 0 |
| Nuevo pedido | 29 (+28 al cambiar de tema) | 0 |
| Editar pedido | 29 | 0 |
| Nueva cotización | 28 | 0 |
| Nuevo y editar producto | 29 | 0 |
| Detalle de pedido y de pago | 1 cada una | 0 |
| Trabajo semanal | 1 | 0 |
| Estadísticas de pagos | 3 | 0 |
| Panel | sin medir (hasta 6 esperadas) | 0 |
| Listado de pagos, editar y convertir cotización, editar y eliminar cliente | sin medir | 0 |
| Resto de los listados y detalles de E4, ingresar y editar pago, eliminar pago, producto y cotización | 0 o sin medir | 0 |

El panel se abrió con ajustes temporales fuera del repositorio que apuntan la mantención diaria a una carpeta con un respaldo ficticio, para no tocar `backups/`.

### Barras y gráficos (mismo dato que antes)

Con páginas de muestra temporales, fuera del repositorio, que dibujan la plantilla anterior y la nueva con los mismos valores, a 1280:

- Barras del panel: mismo ancho en los 10 casos (incluye 0, 1, 14, 43 y 100 %).
- Barras de estadísticas de pagos: mismo ancho en los 15 casos (incluye 0 %, 100 % y el mínimo de 16 px). Una difiere 0,1 px.
- Anillo de Trabajo semanal: igual a la vista en 0, 1, 50, 92 y 100 %, también cuando el contenedor se comprime.
- Dona del panel: igual a la vista en 5 casos; el ajuste posterior del recorte se comprobó con los datos del panel (73, 9 y 18 %).

Los casos «sin datos» de las tres pantallas los cubre G47.

Con el CSS ya compilado, el panel y estadísticas de pagos a 1280, en claro y oscuro, y Trabajo semanal en oscuro muestran **los mismos colores que las capturas de la línea base**, sin infracciones. Las cifras difieren solo por el pedido de prueba creado al revisar.

### Editor (D4 y D5)

- **D5:** barra, negrita, lista, copiar y pegar y cambio de tema funcionan; el atajo de ayuda no abre nada ni da error; cero etiquetas con `style`.
- **D4:** los tres campos, con un registro **en memoria** que traía una marca inofensiva: el editor muestra solo el texto y la marca no corre. Con el control de antes, la misma muestra ejecutó la marca (la muestra sí la detecta). No se guardó nada. El formulario que vuelve con errores y la conservación del valor guardado los cubre G45.
- No se repitió la prueba con un registro guardado en la base: un hook bloqueó el script que ponía la marca porque lee variables de entorno, y no se buscó otro camino.

### Interacciones (D2 y D1)

- Imprimir: el clic dentro del botón dispara `beforeprint` (página de muestra) y el botón existe y se puede pulsar en detalle de pedido y de pago.
- Recargar: el botón de la página 500, dibujada en una muestra, vuelve a cargarla.
- Pedido nuevo: la validación nativa frena el envío sin resumen y el botón sigue activo; completo, se crea un pedido inventado (n.º 236).
- Producto nuevo: el valor bruto se calcula (10.000 da 11.900).

## Migraciones

- Ninguna.

## Criterios de aceptación

Del bloque A. Los demás son del bloque B.

- [x] Ninguna plantilla del navegador tiene scripts, estilos ni manejadores en línea (G40 a G43, suite final).
- [x] Barras y gráficos muestran los mismos porcentajes (comparación descrita arriba y G47).
- [x] Imprimir, recargar, el doble envío y el cálculo del bruto funcionan (ver «Interacciones»; el botón desactivado durante el envío lo fija G48, no se observó en el navegador).
- [x] El contenido guardado con código no se ejecuta en los formularios de edición con la política sin bloquear (muestra en memoria y G45).

## Decisiones tomadas

- D1 a D12: [RDA-034](../../00_producto/decisiones.md).
- Los gráficos circulares usan una máscara para no dejar un borde de color por el suavizado, y `preserveAspectRatio="xMidYMid slice"` para comprimirse igual que antes.

## Pendientes y riesgos

- **Del desarrollador:** las pantallas de superusuario («Base de Datos»), el interior del administrador, el PDF, los datos reales en la réplica y un teléfono. El commit debe incluir `static/css/tailwind.css`.
- **No verificado:** Safari y Firefox; pegar desde Word u otra página; las páginas 404 y 500 reales (`DEBUG=False`).
- **Ya existía, fuera de alcance:** a 360 px el menú lateral aparece abierto y tapa gran parte del contenido; impide revisar a la vista las barras y el anillo a ese ancho.
- La base inventada quedó con un pedido de prueba más (n.º 236).

## Commit sugerido

`Épica 8 - Iteración 08-08: saca el código en línea de las pantallas y limpia el editor al pintar (bloque A); la política sigue observando.`
