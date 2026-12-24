# Bitácora · 08-10 «Candado de precio y aviso de descuento» (ejecución)

- **Fecha:** 2026-12-24
- **Iteración:** [08-10](../../10_epicas/epica-08-frontend/iteracion-08-10-candado-de-precio-y-aviso-de-descuento.md)
- **Estado al cierre:** `En revisión`. Sin commit, etiqueta ni despliegue.
- **Después, el mismo día:** desplegada y `Terminada`. La revisión local (incluidas la rueda y Enter en una fila) y el día 0 están en la [evidencia](../../10_epicas/epica-08-frontend/evidencia-08-frontend/evidencia-08-10.md). Lo de abajo queda como se escribió.
- **Partida:** `f76c6f2`, árbol limpio. Suite antes de tocar código: **1.317 pruebas `OK`** (2 omitidas, 1.223,9 s); `check` sin problemas.

## Qué se hizo

- El precio viene **cerrado** (`readonly`) en el campo de agregar y en cada fila de pedidos y cotizaciones. La casilla «Editar el precio» lo abre y solo existe para un superusuario; los demás leen «Solo un administrador puede cambiarlo».
- **Aviso** (solo pedidos): ícono y texto bajo el campo y bajo la fila cuando el precio queda más de 15 % bajo el catálogo; se anuncia en una región `aria-live`. No impide guardar.
- Sin precio de catálogo el campo parte **vacío y abierto** (superusuario) y vacío no se agrega (AUD-05-005).
- Sin migraciones, vistas, modelos ni formularios de Django. El precio sigue **sin validarse en el servidor** (Épica 09, RDA-035).

## Archivos

| Archivo | Cambio |
| :------ | :----- |
| `static/js/index.js` | Candado, aviso, precio vacío y selección al entrar |
| `pedidos/templates/pedidos/pedidos/pedido_form.html` | Casilla, texto, `readonly`, umbral, región de anuncio |
| `pedidos/templates/pedidos/cotizaciones/cotizacion_form.html` | Casilla, texto y `readonly`; sin aviso |
| `templates/base.html` | Ícono `warning-outline` para el script |
| `static/css/tailwind.css` | Compilado por el desarrollador: 87.558 bytes, huella `bd29b1a82290` |
| `pedidos/tests/test_candado_de_precio.py` | Nuevo: guardias G49 a G55 y caracterización C1 a C3 |
| `_planificacion/` y `docs/operacion/` | RDA-035, notas fechadas, pasos de prueba y despliegue 3.34 |

## Pruebas

| Comprobación | Resultado |
| :----------- | :-------- |
| Guardias antes del código | 17 fallos (G49 a G55, con sus subpruebas); C1 a C3 en verde |
| Mutaciones (4), deshechas | Sin `readonly` en cotización → G51; umbral 14 → G52; sin el candado en la fila → G53; `value = catalogo` → G55: las cuatro en rojo |
| Suite final | **1.327 pruebas `OK`** (2 omitidas, 1.073,4 s) |
| `check` / `makemigrations --check --dry-run` | Sin problemas / `No changes detected` |
| Fin de línea | En el repositorio, LF. En la copia de trabajo, `index.js`, `cotizacion_form.html` y `despliegue.md` están en CRLF, sin mezclas, y el diff solo muestra las líneas cambiadas |

La salida de la suite trae errores de íconos que no existen (`inbox.svg`, `delete.svg`); **ya aparecían en la corrida de partida**.

## Pantallas (Playwright MCP, 8001, `manzagrafica_e2e`, datos inventados)

Consola: 0 errores (un aviso previo en el acceso: «No se encontraron botones de acordeón»).

**Los flujos se recorrieron a 1280 × 800 en modo claro.** El modo oscuro y los 360 px se revisaron por estados, no flujo por flujo.

| Flujo | Resultado |
| :---- | :-------- |
| F1 común, pedido nuevo | Conforme: sin casilla, no se deja escribir (teclado y flechas), la fila tampoco. **Rueda: no probada** |
| F2 aviso y límite | Conforme: 10.115 no avisa, 10.114 sí, en campo y fila; al desmarcar, el campo vuelve al catálogo y la fila conserva su precio |
| F3 al vuelo con y sin precio | Conforme: cerrado / vacío y abierto; vacío no entra; 0 entra |
| F4 editar con precio distinto | Conforme: se conserva, avisa y guardar sin tocar no lo cambia; también tras subir el catálogo |
| F5 cotización | Conforme: candado y 0 sí, aviso no; el pedido convertido avisa al editarlo |
| F6 error del servidor y «atrás» | Conforme: casilla desmarcada, ítems y precios intactos |
| F7 solo teclado | Conforme: Tab, espacio y Enter en el precio agrega sin enviar. **Enter en una fila: no probado** (manejador que no se tocó) |
| F8 común, reabrir y convertir | Reabrir conforme (copia precios, también el $0). **La conversión se hizo como superusuario** |

**Ítem gratis (lo pedido comprobar):** se guardó con catálogo en $0 escribiendo 0, y con catálogo mayor que 0 abriendo la casilla (con aviso). Sin superusuario no hay forma de abrir el campo.

### Modo oscuro y 360 px, por estado

| Estado | 1280 claro | 1280 oscuro | 360 claro | 360 oscuro |
| :----- | :--------- | :---------- | :-------- | :--------- |
| Campo cerrado | visto | visto | no visto | no visto |
| Aviso bajo el campo | sin captura | visto | visto | no visto |
| Fila con aviso | visto | visto | visto | no visto |
| Nota «sin precio» | no visto | no visto | no visto | visto |
| Cotización | sin captura | no visto | visto | no visto |

A 360 px se ocultó el menú lateral **solo en el navegador** (`pruebas.md`, 11.9, punto 6): con él, el contenido queda en 104 px. La página no desborda y la tabla desplaza dentro de su caja.

### Contraste, con los colores que informó el navegador

| Par | Razón |
| :-- | :---- |
| Campo cerrado, claro: `#334155` sobre `#F1F5F9` | 9,45:1 |
| Campo cerrado, oscuro: `#CBD5E1` sobre `#262626` | 10,19:1 |
| Aviso, claro: `#92400E` sobre blanco | 7,09:1 |
| Aviso, oscuro: `#FCD34D` sobre `#171717` | 12,43:1 |

## Incidentes y desvíos

- El hook `bloquear_lectura_env.py` bloqueó la primera versión del script del superusuario temporal (leía variables de entorno y usaba `secrets`). Se reescribió sin eso; la base se elige en la línea de comandos, como en `pruebas.md`, 11.3.
- En el navegador el aviso de la fila salía en cinco líneas: se le quitó el corte y se volvió a compilar.
- La primera corrida final se detuvo para ese arreglo y dejó creada la base de pruebas; se relanzó con `--noinput`.
- G53 era débil (no veía que se quitara el candado de la fila): se reforzó antes de las mutaciones.
- El anuncio no se repetía al volver a elegir el mismo producto: la región se limpia al elegir.
- **Superusuario temporal y datos inventados: borrados.** La base quedó con los mismos totales, 1 usuario y 0 superusuarios. Servidor apagado (`000`).

## Visto de paso, sin corregir

- A 360 px el campo de precio para agregar es tan angosto (relleno izquierdo más flechas) que **el número no se ve**, y el botón «Agregar» se corta. La grilla no se tocó en esta iteración; con el precio cerrado pesa más. Propuesta para la Épica 15.
- El aviso de cantidad con decimales pone el nombre del producto dentro de `innerHTML` (`index.js`, anterior a esta iteración).

## Sin verificar

Rueda sobre el campo cerrado; restauración desde la caché de retroceso (`pageshow` con `persisted`); lector de pantalla real; Safari y Firefox; teléfono real; datos reales; producción.
