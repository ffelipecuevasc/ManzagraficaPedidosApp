# Iteración 15-01 · Sistema de diseño y tokens

- **Épica:** 15 · Diseño visual
- **Estado:** Pendiente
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

## Qué no cambia

- Ninguna plantilla se rediseña aquí. La única diferencia visible permitida es el foco y el borde de los campos.

## Pruebas

- Prueba que lee el CSS compilado y comprueba que están los tokens en claro y en oscuro, la regla `prefers-reduced-motion` y las clases que usa `base_datos.py`.
- Suite completa en verde.

## Criterios de aceptación

- [ ] El desarrollador aplicó `propuesta-design.md` en `DESIGN.md`.
- [ ] Los tokens existen en claro y en oscuro con los valores de la propuesta (prueba en verde).
- [ ] El foco se ve con el teclado en un botón, un enlace y un campo, en ambos modos, con contraste de al menos 3:1.
- [ ] El borde de los campos llega a 3:1 en ambos modos.
- [ ] Las 24 pantallas se ven igual que antes, salvo el foco y el borde de los campos.
- [ ] El peso del CSS compilado, antes y después, queda en la bitácora.

## Fuera de alcance

- Parciales y menú: 15-02.
- Retirar los tokens antiguos: 15-10.

## Datos requeridos del cliente

- Ninguno.
