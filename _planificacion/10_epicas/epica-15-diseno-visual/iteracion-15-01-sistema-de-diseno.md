# Iteración 15-01 · Sistema de diseño y tokens

- **Épica:** 15 · Diseño visual
- **Estado:** Terminada (2026-12-25), con salvedades: el azul del navegador en el campo de fecha y la página 500 sin revisar. Desplegada como `v15.1-sistema-visual` y verificada, sin retroceso ([producción](../../99_bitacora/epica-15-diseno-visual/bitacora-15-01-produccion.md); [ejecución](../../99_bitacora/epica-15-diseno-visual/bitacora-15-01.md); [`despliegue.md`, 3.35](../../../docs/operacion/despliegue.md)).
- **Subfase del plan:** ninguna (anexo 5.4 del plan; RDA-032)
- **Depende de:** 08-09 (Épica 08 completa)
- **RDA relacionadas:** RDA-010 (Tailwind v3), RDA-032
- **Hallazgos que cierra:** AUD-05-019 (parte documental de `DESIGN.md`)
- **Cambio de esquema:** Ninguno
- **Respaldo previo al despliegue:** Sí, el de rutina
- **Etiqueta propuesta:** `v15.1-sistema-visual`
- **Referencia visual:** [oscuro](referencias/capturas/sistema-oscuro.webp) · [claro](referencias/capturas/sistema-claro.webp) · HTML en `referencias/html/sistema-*.html`
- **Reglas comunes:** [definición de la épica](definicion-epica-15.md#reglas-comunes-a-todas-las-iteraciones)

## Objetivo

Que cada decisión visual tenga un solo valor y un solo lugar: escrita en `DESIGN.md` y disponible como token en el CSS compilado. Las pantallas todavía se ven igual.

## Qué hay hoy

Leído en `main` = `e20300c` (2026-12-15). Verificar de nuevo en el paso 0.

- `DESIGN.md` deja `PENDIENTE_DESARROLLADOR` el concepto visual, el color por estado, el reemplazo del amarillo en modo claro, la escala tipográfica, el contenedor, la retícula, los radios, las sombras, el foco y el movimiento.
- El tema de Tailwind define solo `primary`, `background-light`, `background-dark`, `card-dark`, `border-dark` y dos familias. Cada color se repite en la plantilla con su variante `dark:`.
- Conviven tonos casi iguales para lo mismo: `green` y `emerald`, `red` y `rose`, `yellow` y `amber`.
- `index.css` pinta el borde de los campos con `#D1D5DB` en claro y `#404040` en oscuro. Ninguno llega a 3:1 sobre su fondo.
- Hay clases de Tailwind dentro de `pedidos/base_datos.py` (niveles del disco) y de `index.js`.

## Tareas

1. **`DESIGN.md` (lo edita el desarrollador; es protegido).** Entregar el texto de [propuesta-design.md](propuesta-design.md), revisado contra lo que hayan cambiado las Épicas 07, 08 y 14. Sin esa edición aplicada, la iteración no sigue.
2. Definir los tokens como **variables CSS** en el archivo de entrada de Tailwind, una vez para `:root` y otra para `.dark`, con los valores de `propuesta-design.md`, sección 2.
3. Exponerlos en la configuración de Tailwind con nombres en español (`tarjeta`, `linea`, `control`, `texto`, `apoyo`, `acento`, `critico`, `urgente`, `normal`, `agendar`, `info`), para escribir `bg-tarjeta text-apoyo` y no repetir cada color con `dark:`. **Editar esa configuración requiere consulta previa** (`AGENTS.md`, sección 6).
4. **Conservar los tokens actuales** (`primary`, `card-dark` y los demás) hasta la 15-10: las pantallas que aún no se rediseñan los usan.
5. Definir en el tema la escala tipográfica, los radios y la sombra de `propuesta-design.md`, secciones 3 y 4.
6. Estilo de **foco** global y visible: contorno de 2 px separado 2 px, con el token de foco. Reemplaza el anillo azul del plugin de formularios.
7. Bloque `prefers-reduced-motion`: sin transiciones ni giros, salvo el indicador de envío, que se mantiene con su texto.
8. Comprobar que el barrido de clases del compilador incluye plantillas, `index.js` **y los archivos `.py`**: las clases de `base_datos.py` deben estar en el CSS compilado.
9. Registrar en `DESIGN.md`, sección 9, dónde viven los tokens.
10. **Color de advertencia (decisión del 2026-12-24).** En `static/js/index.js`, el aviso de descuento pasa de `amber` al token `urgente`. Es el único `amber` que cambia aquí: el del panel va en la 15-04, el del detalle de pago en la 15-08 y el de la confirmación de eliminar pedido en la 15-09. La fila «Advertencia» de `DESIGN.md` nombra hoy esos dos tonos `amber` y `propuesta-design.md` no la trata: al entregar el texto de la tarea 1, incluir su ajuste.
11. **Foco azul en modo oscuro (pendiente recibido el 2026-12-24).** Comprobar que el foco global de la tarea 6 reemplaza el azul en todo tipo de campo: texto, número, fecha, lista y área de texto.

## Qué no cambia

- Ninguna plantilla se rediseña aquí. Las únicas diferencias visibles permitidas son el foco, el borde de los campos y, como excepción escrita a «las pantallas se ven igual» (decisión del 2026-12-24), el color del aviso de descuento.

## Pruebas

- Prueba que lee el CSS compilado y comprueba que están los tokens en claro y en oscuro, la regla `prefers-reduced-motion` y las clases que usa `base_datos.py`.
- Suite completa en verde.

## Criterios de aceptación

- [x] El desarrollador aplicó `propuesta-design.md` en `DESIGN.md`.
- [x] Los tokens existen en claro y en oscuro con los valores de la propuesta (prueba en verde).
- [x] El foco se ve con el teclado en un botón, un enlace y un campo, en ambos modos, con contraste de al menos 3:1.
- [x] El borde de los campos llega a 3:1 en ambos modos.
- [x] Las 24 pantallas se ven igual que antes, salvo el foco, el borde de los campos y el color del aviso de descuento. **Cumplido con salvedad** (2026-12-25): la página 500 no se revisó. Revisión local del desarrollador sin detalle por pantalla; en producción, panel, pantallas de la base y 404 [dicho].
- [x] El aviso de descuento usa el token `urgente`: `static/js/index.js` no tiene ningún `amber` (búsqueda), el color calculado de su texto es `#854D0E` en claro y `#FBBF24` en oscuro y llega a 4,5:1 (medido).
- [x] En modo oscuro, al enfocar con el teclado un campo de texto, uno de número, uno de fecha, una lista y un área de texto, ninguno muestra contorno, borde ni sombra azul: el contorno es el del token `foco`, `#FBBF24` (medido). **Cumplido con salvedad** (2026-12-25 [dicho]): se acepta el resaltado azul del navegador en el día, mes o año del campo de fecha.
- [x] El peso del CSS compilado, antes y después, queda en la bitácora.

## Fuera de alcance

- Parciales y menú: 15-02.
- Retirar los tokens antiguos: 15-10.

## Datos requeridos del cliente

- Ninguno.
