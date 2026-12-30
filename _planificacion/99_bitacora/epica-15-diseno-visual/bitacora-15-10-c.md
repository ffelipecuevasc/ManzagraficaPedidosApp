# Bitácora 15-10 · Revisión final, limpieza y medición · Etapa C: medición final y documentos

- **Fecha:** 2026-12-30
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** la iteración pasa a `En revisión`. No está terminada: faltan el despliegue y la aprobación de la épica por el desarrollador. Sus pruebas están en la sección 9; el despliegue quedó preparado en `despliegue.md` 3.44.
- **Commit base:** `655b762` (etapa B), con `main` limpio al empezar.

## Resumen

Se volvió a medir todo en local. En las 24 pantallas, en claro y oscuro, **ningún texto queda bajo el contraste mínimo, ninguno bajo 12 px y ningún control de solo ícono queda sin nombre**. Lo mismo en los formularios de la 15-09, incluido «Convertir» con abono 0. Sin desplazamiento horizontal a 360 px. Con el mismo volumen de datos de la 08-09, las tres vistas pesan menos de un 10 % más (la que más, Trabajo Semanal, +8,2 %). No cambió código, plantillas, estilos, pruebas ni `DESIGN.md`.

Marcas: **[medido]** salió de una ejecución o del navegador; **[inferido]** es una conclusión, un cálculo o una lectura de capturas; **[dicho]** lo informó el desarrollador.

## Informado por el desarrollador [dicho, 2026-12-30]

- Acepta el borde recto entre las franjas amarillas y la imagen del acceso.
- Revisó en el navegador, en computador y a 360 px, sin errores: panel, «Restaurar BD», las dos estadísticas, «Reabrir», detalle de producto, confirmaciones y «Editar cotización».

Esa revisión no se usa para marcar los criterios que exigen medición.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| Este archivo | Nuevo |
| `iteracion-15-10-revision-final.md` | `En revisión`, criterios marcados |
| `definicion-epica-15.md` | Estado de la 15-10 y nota |
| `registro-pendientes.md` | Resumen, tabla de la épica e historial |
| `auditoria-tecnica.md` | AUD-06-002, 004 y 005, y nota del cierre |
| `logica-de-negocio.md` | Nota v1.6: ninguna regla cambia |
| `definicion-epica-10.md` | Nota: lo que la Épica 15 dejó hecho en el tablero |

## Método

- Servidor `runserver` en `127.0.0.1:8001` con `manzagrafica_e2e` (datos inventados), Edge de Playwright MCP, usuario de pruebas y un superusuario temporal. Los ajustes temporales, fuera del repositorio, solo cambian `BASE_DIR`, igual que en la etapa A.
- Datos: siembra normal de la etapa A (58 pedidos, 4 sin fecha) más 5 cotizaciones inventadas; para el peso, además, el volumen de la 08-09 (`SIN_FECHA=0`, 54 pedidos).
- Contraste: 24 pantallas a 1440 × 900, en claro y oscuro. Compone la opacidad y el fondo de cada antecesor, e incluye valores de campos y textos de ejemplo. Umbral 4,5:1 (3:1 desde 24 px, o desde 18,66 px en negrita).

### Diferencias con la etapa A

- El script es una versión abreviada: el de la etapa A no se pudo leer (lo denegaron las reglas de permisos). Decide qué texto se ve por la caja del elemento, por lo que en algunos formularios cuenta 2 o 3 textos menos.
- **Las dos pantallas de edición se miden después de 1 a 2 segundos.** Al cargar, «Editar pedido» y «Editar cotización» tienen transiciones de color de 0,7 s; medidas de inmediato, en oscuro daban contrastes de 1,03:1 a 1,06:1 que no existen. Con las transiciones terminadas, 0 textos bajo el umbral [medido].
- En oscuro se midieron contraste y tamaño. Nombres y tamaño de los controles, solo en claro: el HTML es el mismo [inferido].
- Peso: la medición abreviada no anota LCP ni CLS.

## 1 · Comparación: Auditoría 06, etapa A y hoy

### Contraste, texto y controles (24 pantallas)

| Medida | 06 oscuro | 06 claro | A oscuro | A claro | Hoy oscuro | Hoy claro |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Textos medidos | 1.388 | 1.388 | 1.683 | 1.683 | no se sumó | 1.698 |
| Bajo el contraste mínimo | 179 | 234 | 3 | 3 | **0** | **0** |
| Bajo 12 px | 147 | 147 | 0 | 0 | **0** | **0** |
| Controles de solo ícono sin nombre propio | 169 | 169 | 0 | 0 | **0** | **0** |
| Controles de menos de 24 px | 64 | 64 | 27 | 27 | no se repitió | **23** |

- Los 15 textos de más respecto de la etapa A son todos de «Editar pedido» (89 antes, 104 hoy). La causa probable es que la etapa A midió esa pantalla durante la transición [inferido].
- Controles de solo ícono con nombre: 209 (207 en la etapa A; los 2 de diferencia son también de «Editar pedido») [medido; causa no investigada]. Ningún nombre repetido y ninguno igual al nombre de un ícono.
- Los 23 controles de menos de 24 px son el mismo enlace, «FELIPE CUEVAS», del pie (107 × 15), uno por pantalla con sesión. Es un enlace dentro de una línea, que la norma exceptúa [inferido]. La casilla «Editar el precio» y la cruz de Select2 ya no aparecen (M14).

### Por pantalla [medido, hoy]

Bajo contraste y bajo 12 px: 0 en todas.

| Pantalla | Textos (claro) | Botones de ícono con nombre | Razón más baja en oscuro |
| :--- | ---: | ---: | ---: |
| Acceso | 9 | 0 | 6,43 |
| Panel | 54 | 1 | 6,21 |
| Trabajo Semanal | 328 | 35 | 6,24 |
| Estadísticas BD | 84 | 1 | 6,99 |
| Respaldar BD | 56 | 1 | 6,43 |
| Restaurar BD | 38 | 1 | 4,83 |
| Pedidos, listado | 87 | 33 | 6,43 |
| Pedido, detalle | 85 | 5 | 6,43 |
| Pedido, crear | 38 | 1 | 6,43 |
| Pedido, editar | 104 | 10 | 6,43 |
| Pedido, eliminar | 32 | 1 | 4,83 |
| Estadísticas de pedidos | 31 | 1 | 6,99 |
| Estadísticas de pagos | 62 | 1 | 6,48 |
| Pagos, listado | 110 | 31 | 6,99 |
| Pago, detalle | 47 | 1 | 6,99 |
| Pago, formulario | 40 | 1 | 6,43 |
| Clientes, listado | 95 | 22 | 6,43 |
| Cliente, formulario | 34 | 1 | 6,43 |
| Productos, listado | 101 | 32 | 6,43 |
| Producto, formulario | 41 | 6 | 6,99 |
| Cotizaciones, listado | 57 | 14 | 6,43 |
| Cotización, detalle | 47 | 1 | 6,48 |
| Cotización, editar | 78 | 8 | 6,43 |
| Cotización, convertir | 40 | 1 | 6,21 |
| **Total** | **1.698** | **209** | |

## 2 · Formularios de la 15-09 [medido, 1440 × 900]

Bajo contraste y bajo 12 px: **0 en todos, en ambos modos**. «Textos», «de ejemplo» y «valores» son las cifras de claro.

| Formulario y estado | Textos | De ejemplo | Valores | Razón más baja, claro / oscuro |
| :--- | ---: | ---: | ---: | :--- |
| Reabrir | 29 | 0 | 0 | 4,76 / 5,17 |
| Cliente, nuevo | 31 | 4 | 0 | 4,83 / 6,43 |
| Producto, nuevo | 37 | 2 | 2 | 4,83 / 6,43 |
| Cotización, nueva sin cliente | 33 | 0 | 0 | 6,85 / 6,43 |
| Cotización, nueva con cliente | 63 | 2 | 2 | 4,83 / 6,43 |
| Pedido, con el alta rápida de cliente | 44 | 4 | 0 | 4,83 / 6,43 |
| Pedido, con cliente elegido | 67 | 2 | 2 | 4,83 / cubierto por la fila siguiente |
| Pedido, con cliente y alta rápida de producto | 75 | 4 | 3 | 4,83 / 6,43 |
| **Convertir, abono 0** | 37 | 0 | 3 | **4,55 / 6,21** |

Editar pedido, editar cotización, pago, editar cliente, editar producto y «Restaurar BD» están en la tabla por pantalla.

## 3 · Lo que la etapa B dejó sin verificar [medido, claro y oscuro]

| Pantalla | Textos | Bajo contraste | Bajo 12 px | Razón más baja |
| :--- | ---: | ---: | ---: | ---: |
| Eliminar cotización | 27 | 0 | 0 | 4,83 |
| Eliminar cliente | 24 | 0 | 0 | 4,83 |
| Eliminar producto | 26 | 0 | 0 | 4,83 |
| Eliminar pago | 25 | 0 | 0 | 4,83 |
| Detalle de producto | 37 | 0 | 0 | 5,48 claro; 6,48 oscuro |

- Panel, «Restaurar BD», las dos estadísticas, «Reabrir» y «Editar cotización»: incluidos en las tablas anteriores.
- Siguen sin verificar el error de conexión del alta rápida y el destello del precio.

## 4 · 360 px [medido, 360 × 800; en claro, salvo el acceso, en oscuro]

Sin desplazamiento horizontal de página (`scrollWidth` 360) en las 24 pantallas, en «Reabrir», en el detalle de producto ni con las altas rápidas abiertas.

## 5 · Teclado, zoom y movimiento

### Orden de teclado

- **Análisis por posición a 360 px** [medido]: ningún control queda, en el orden del teclado, más arriba que el anterior, en 16 estados (panel, Trabajo Semanal, listado y detalle de pedidos, pedido nuevo vacío y con alta rápida, editar pedido, reabrir, pago, editar cliente, editar producto, editar cotización, cotización nueva con alta rápida, convertir, «Restaurar BD» y acceso). Los saltos de la etapa A ya no están. Sin `tabindex` positivos y un solo `h1` por pantalla.
- **Recorrido con la tecla Tab** [medido], a 360 px:

| Pantalla | Modo | Orden | Contorno de foco |
| :--- | :--- | :--- | :--- |
| Editar cliente | Claro | Menú, nombre, RUT, teléfono, correo, «Cancelar», «Guardar Cambios», pie | 2 px, `#0F172A` |
| Cliente, nuevo | Oscuro | Menú, nombre, RUT, teléfono, correo, «Cancelar», «Registrar Cliente» | 2 px, `#FBBF24` |
| Acceso | Oscuro | Usuario, contraseña, «Ingresar al sistema», cambio de modo | 2 px, `#FBBF24` |

- **No se recorrieron con Tab las otras pantallas.** Sigue igual que en la etapa A: a 1280 px hay 13 paradas antes del contenido y no hay enlace para saltar el menú.

### Zoom 200 % [inferido: emulado con una ventana de 640 × 400]

Panel, Trabajo Semanal, listado y detalle de pedidos, editar pedido, estadísticas y listado de pagos, editar cotización, Estadísticas BD y listado de productos: `scrollWidth` 640 y ningún elemento del contenido pasa del borde derecho.

### Movimiento reducido [medido]

«Restaurar BD» (255 elementos) y «Editar pedido» (1.558): ninguna transición ni animación de más de 0,02 ms y `scroll-behavior: auto`.

## 6 · Acceso [medido]

- Título de la pestaña: «Iniciar sesión - Manza Gráfica».
- A 1961 × 1608 y a 1024 × 768, la «M» y la «A» se ven completas [medido en capturas]. Se ve el borde recto que el desarrollador aceptó.
- Contraste: 0 textos bajo el umbral en ambos modos, con sus 2 textos de ejemplo.

## 7 · Peso y peticiones [medido]

1 KB = 1.000 bytes. Los bytes fueron iguales en todas las cargas. Siembra normal: 6 cargas en claro y 3 en oscuro por vista, a 1280 × 800. Mismo volumen: 3 cargas en claro.

| Vista | 08-09 | Etapa A | Hoy, mismo volumen | Contra la 08-09 | Hoy, siembra normal |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Acceso | 222,3 KB · 8 | 432,5 KB · 9 | 429,3 KB · 9 | +93,1 % | 429,3 KB · 9 |
| V1 · detalle de pedido | 292,2 KB · 7 | 285,1 KB · 7 | 278,3 KB · 7 | −4,8 % | 278,3 KB · 7 |
| V2 · listado de pedidos | 318,2 KB · 7 | 316,9 KB · 7 | 313,5 KB · 7 | −1,5 % | 313,5 KB · 7 |
| V3 · Trabajo Semanal | 346,3 KB · 7 | 378,2 KB · 7 | 374,8 KB · 7 | **+8,2 %** | 390,7 KB · 7 (+12,8 %) |

- **V3 cumple solo con el mismo volumen.** La siembra normal tiene 4 pedidos sin fecha que la comparación de la 08-09 no tenía. El margen es de 1,8 puntos; en producción el peso depende de cuántos pedidos activos haya [inferido].
- **Acceso:** la diferencia es `acceso-marca.svg` (208.407 bytes). Sin la imagen, 220,9 KB (−0,6 %) [inferido]. El criterio de peso nombra las tres vistas, no el acceso.
- Son cifras de local, sin compresión.

### Resumidor

No se ejecutó: el comando nombra una carpeta que las reglas de permisos bloquean. Las cargas quedaron guardadas, fuera de git. Para calcular las medianas:

```bash
python scripts/diagnostico/resumir_medicion_navegador.py .playwright-mcp/15-10c-normal
python scripts/diagnostico/resumir_medicion_navegador.py .playwright-mcp/15-10c-volumen
```

## 8 · Documentos

- **`logica-de-negocio.md`:** nota v1.6. Ninguna regla cambia. El alta rápida de producto con precio negativo (anotada en el registro) se relaciona con PRC-01, pendiente en la Épica 14.
- **Épica 10:** nota en su definición con lo que encuentra hecho en el tablero. La regla del RUT repetido (CLI-01) ya estaba asignada a esa épica.
- **`auditoria-tecnica.md`:** AUD-06-001 a 005 resueltos. Los de la etapa B se midieron en local y no están desplegados.

### Propuestas para `DESIGN.md` (las aplica el desarrollador)

Si no se hacen, el documento sigue nombrando tokens que ya no existen y avisos `amber` que ya no quedan. **(2026-12-30) El desarrollador las aplicó (`197acb3`).**

**P1 · Introducción**

- Actual: «…que las pantallas adoptan iteración por iteración (15-01 a 15-10).»
- Propuesto: «…que las pantallas adoptaron iteración por iteración (15-01 a 15-10).»

**P2 · 2.1, tabla de superficies** (los cuatro tokens antiguos se retiraron, G2)

- Actual: las filas `background-light`, `background-dark`, `card-dark`, `border-dark` y «Blanco».
- Propuesto, con los mismos colores y los nombres vigentes:

| Token | Claro | Oscuro | Uso |
| :---- | :---- | :----- | :-- |
| `fondo` | `#F9FAFB` | `#0A0A0A` | Fondo de página y, en oscuro, barra lateral |
| `tarjeta` | `#FFFFFF` | `#171717` | Tarjetas y paneles; en claro, también barra lateral y campos; en oscuro, el menú al pasar el puntero |
| `linea` | `#E2E8F0` | `#262626` | Bordes de separación |

**P3 · 2.2, filas «Texto secundario claro» y «Advertencia»**

- Actual: «Etiquetas y textos de apoyo en modo claro. Las pantallas sin rediseñar todavía usan `#64748B`»
- Propuesto: «Etiquetas y textos de apoyo en modo claro. Quedan textos sueltos en `#64748B` en «Convertir», «Reabrir», «Restaurar BD» y los formularios de pedido y cotización.»
- Actual: «…siempre con ícono y texto. El aviso de descuento cambió en la 15-01 y el panel en la 15-04; el detalle de pago (15-08) y la confirmación de eliminar pedido (15-09) siguen en `amber` hasta su iteración»
- Propuesto: «…siempre con ícono y texto.»

**P4 · 2.3, tabla de contrastes**

- Actual: las filas «`primary` sobre `background-dark`», «`primary` sobre `card-dark`», «`primary` sobre `background-light`», «slate-900 sobre `background-light`», «slate-100 sobre `background-dark`», «slate-400 sobre `card-dark`», «slate-400 sobre `background-dark`», y «`#854D0E` sobre `background-light`».
- Propuesto: los mismos ratios, nombrando `fondo` (claro u oscuro) en lugar de `background-light` y `background-dark`, y `tarjeta` en lugar de `card-dark`.
- Actual: las filas «`#92400E` sobre blanco… Aviso `amber`…» y «`#FCD34D` sobre `card-dark`… Aviso `amber`…».
- Propuesto: eliminarlas.

**P5 · 2.4, primer párrafo**

- Actual: «Donde difieran de las tablas 2.1 y 2.2, mandan los tokens. Los nombres de 2.1 y 2.2 se conservan hasta la 15-10.»
- Propuesto: «Donde difieran de las tablas 2.1 y 2.2, mandan los tokens.»

**P6 · 4, «Altura de los controles»**

- Actual: «…Los botones de solo ícono miden 40 px y en el celular 44 px.»
- Propuesto: agregar «Ningún control propio mide menos de 24 × 24 px.»

**P7 · 5, fila «Paginación»**

- Actual: «…(con la búsqueda codificada para la dirección). Hoy conviven cuatro presentaciones (íconos, texto, texto con conteo y texto corto); su unificación es de la Épica 15.»
- Propuesto: «…(con la búsqueda codificada para la dirección). Todos los listados usan `partials/_paginacion.html`.»

**P8 · 5, fila «Mensajes»**

- Actual: «…los mensajes de éxito no se muestran (la excepción es el resultado de restaurar la base).»
- Propuesto: agregar «Cuando la acción ocurre sin recargar la página (alta rápida de cliente o producto), se avisa con la ventana de la aplicación y su botón «Entendido»; no se usa `alert()`.»

**P9 · 5.1, después de «Un botón de peligro…»** (decisión M4)

- Propuesto, párrafo nuevo: «Bajo 768 px los botones de una fila se apilan en el mismo orden del teclado: el principal queda abajo. No se invierte la fila.»

**P10 · 7, punto 1** (decisión M3)

- Actual: «…y la imagen de marca del acceso (`static/img/acceso-marca.svg`, un archivo fijo del proyecto que no se edita).»
- Propuesto: agregar «Desde 1024 px, en ventanas más altas que 7:5, se muestra completa sobre franjas amarillas; no se recorta.»

**P11 · 9, segundo punto**

- Actual: «Las que aún no se rediseñan conservan sus clases hasta su iteración.»
- Propuesto: «Quedan tonos sueltos de Tailwind (grises `slate` y `neutral`, azules y amarillos) en algunos formularios; están anotados como propuesta en el registro.»

**Sigue abierto en `DESIGN.md`:** 7, punto 2, «Formatos aceptados, tamaño máximo y optimización: PENDIENTE_DESARROLLADOR». No es visual y la Épica 15 no lo decidió; no se propone un texto.


## 9 · Pruebas del desarrollador

**Responsable de las pruebas:** Felipe Cuevas (desarrollador).

Se realizaron pruebas manuales de compatibilidad, visualización y funcionamiento en Firefox, Chrome de escritorio, Chrome en un teléfono real y Narrador de Windows. Todas las pruebas realizadas finalizaron sin errores ni comportamientos inesperados.

Safari no pudo probarse por falta de acceso a equipos Apple (Mac, iPad o iPhone).

| Prueba | Quién | Equipo | Versión | Pantallas | Resultado |
| :----- | :---- | :----- | :------ | :-------- | :-------- |
| Safari | Felipe Cuevas | No disponible | No disponible | No probado | No probado: sin acceso a equipos Apple (Mac, iPad o iPhone). |
| Firefox | Felipe Cuevas | PC con Windows 10 Pro | Firefox 162 | Acceso, Panel, Trabajo Semanal y Nuevo pedido | Conforme. Sin errores ni problemas de visualización o funcionamiento. |
| Teléfono real | Felipe Cuevas | Samsung Galaxy A55 | Chrome (versión no registrada) | Acceso, Panel, Trabajo Semanal y Nuevo pedido | Conforme. Sin errores ni problemas de visualización o funcionamiento. |
| Narrador de Windows | Felipe Cuevas | PC con Windows 10 Pro | Narrador de Windows 10 | Acceso, Panel y Nuevo pedido | Conforme. Sin errores ni problemas de funcionamiento. |

### Pruebas complementarias

Se realizó una prueba adicional en Chrome de escritorio, en el mismo equipo con Windows 10 Pro.

| Prueba | Quién | Equipo | Versión | Pantallas | Resultado |
| :----- | :---- | :----- | :------ | :-------- | :-------- |
| Chrome (escritorio) | Felipe Cuevas | PC con Windows 10 Pro | Chrome 159.0.8154.113 | Acceso, Panel, Trabajo Semanal y Nuevo pedido | Conforme. Sin errores ni problemas de visualización o funcionamiento. |

### Observaciones

- En Firefox y Chrome de escritorio, la aplicación funcionó correctamente, sin errores ni desbordamientos visuales.
- En el Samsung Galaxy A55, la aplicación funcionó correctamente desde Chrome, sin problemas de visualización ni interacción.
- Con Narrador de Windows, la navegación y el funcionamiento de la aplicación no presentaron errores.
- Safari queda pendiente de verificación por falta de disponibilidad de un dispositivo Apple.
- Las pruebas se realizaron manualmente por el desarrollador, Felipe Cuevas.

### Complemento [dicho, 2026-12-30]

- Todas las pruebas se hicieron contra la réplica, incluidas las del celular.
- **Trabajo Semanal con el Narrador no figura como probado.** No se registró el motivo.
- **No se registró la versión de Chrome del celular.**
- **Safari no se probó** por falta de un equipo Apple.

**Nota del cierre (2026-12-30):** la versión del celular y el Narrador en Trabajo Semanal se informaron después; están en la [bitácora de producción](bitacora-15-10-produccion.md).

### Guía

Producción todavía no tiene los cambios de la etapa B: prueba después de desplegar, o antes en la réplica (puerto 8000).

1. **Pantallas:** acceso, panel, Trabajo Semanal y un formulario (sugerido: «Nuevo pedido», eligiendo un cliente, sin guardar).
2. **Safari, Firefox y teléfono:** en cada pantalla revisa que nada se corte ni se desborde, que el texto se lea en claro y oscuro, que el menú abra y cierre, y que en el formulario la lista de clientes funcione. En el teléfono, además, que la pantalla no se acerque sola al tocar un campo.
3. **Versión:** anota la del navegador (en «Acerca de») y la del sistema del teléfono.
4. **Narrador:** enciéndelo y apágalo con Ctrl + Windows + Entrar. Avanza con Tab y vuelve con Mayús + Tab. Con Bloq Mayús + Espacio entras al modo de examen y la tecla H salta entre títulos.
5. **Con el Narrador, anota:** si cada control dice qué hace (ningún «botón» sin nombre), si los campos dicen su etiqueta, si los estados se entienden sin mirar el color y si un error del formulario se anuncia.
6. **Recorrido final** para aprobar la épica: la aplicación en la réplica, en computador y en tu celular.

## Criterios de aceptación

| Criterio | Estado | Evidencia o motivo |
| :------- | :----- | :----------------- |
| Contraste y 12 px en las 24 pantallas | Cumple, en local | Sección 1; el método es el reconstruido en la etapa A, más estricto que el de la línea base |
| Formularios de la 15-09 | Cumple, en local | Sección 2 |
| Cero botones con nombre de ícono | Cumple, en local | Sección 1 |
| Sin desplazamiento a 360 px | Cumple, en local | Sección 4 |
| Peso y peticiones | Cumple con el mismo volumen | Sección 7; con la siembra normal V3 da +12,8 % |
| AUD-06-001 a 005 cerrados | Cumple | `auditoria-tecnica.md`; lo de la etapa B, sin desplegar |
| Título del acceso en español | Cumple, en local | Sección 6 |
| «M» y «A» completas | Cumple, en local | Sección 6 |
| Recorrido y aprobación del desarrollador | **Sin marcar** | El desarrollador aprobará después de ver producción [dicho, 2026-12-30] |
| Safari, Firefox, teléfono y lector | **Cumple en parte** [dicho]; sin marcar | Sección 9. Safari sin probar (sin equipo Apple). Faltan la versión de Chrome del celular y Trabajo Semanal con el Narrador, o su motivo |

## No medido

- Recorrido con Tab por todas las pantallas.
- Zoom real del navegador (se emuló).
- Estados al pasar el puntero, texto sobre imágenes o dentro de SVG.
- Contraste de la 404 y la 500, de los errores de validación, de las ventanas abiertas y de las listas desplegadas.
- Error de conexión del alta rápida y destello del precio.
- Safari e impresora real. Firefox, el teléfono real y el Narrador los probó el desarrollador (sección 9), no el agente.
- Producción, peso comprimido, LCP y CLS.
- Suite y `check`: no se ejecutaron, porque solo cambiaron documentos.

## Denegado o bloqueado

Respetado sin buscar otro camino: un comando que leía la transcripción para recuperar el script de la etapa A; un listado de la carpeta de capturas; y una evaluación en el navegador que usaba `location` por descuido (se quitó la palabra, que no hacía falta).

## Cierre del entorno [medido]

Servidor detenido (`000`), navegador cerrado, superusuario temporal borrado (quedan 0) y base inventada con la siembra normal.

## Migraciones

- Ninguna.

## Commit sugerido

`Épica 15 - Iteración 15-10: etapa C, mide contraste, 360 px, peso, teclado y zoom, cierra la Auditoría 06 en local y deja la iteración en revisión; solo documentos.`
