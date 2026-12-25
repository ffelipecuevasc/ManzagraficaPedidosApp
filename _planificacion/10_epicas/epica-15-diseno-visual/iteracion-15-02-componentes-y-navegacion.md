# Iteración 15-02 · Componentes base y navegación adaptable

- **Épica:** 15 · Diseño visual
- **Estado:** Terminada (2026-12-25), con salvedades: la página 500 sin ver, y las pantallas de la base de datos y la 404 vistas a ancho de celular solo en un teléfono de modelo no informado. Desplegada como `v15.2-navegacion` y verificada, sin retroceso ([producción](../../99_bitacora/epica-15-diseno-visual/bitacora-15-02-produccion.md)). Texto anterior: En revisión (2026-12-25): etapas A ([bitácora](../../99_bitacora/epica-15-diseno-visual/bitacora-15-02-a.md)) y B ([bitácora](../../99_bitacora/epica-15-diseno-visual/bitacora-15-02-b.md)) hechas, la B en `f4a6917`; despliegue preparado ([`despliegue.md`, 3.36](../../../docs/operacion/despliegue.md)); sin etiqueta ni despliegue. Texto anterior: En revisión (2026-12-25): etapas A y B hechas; la B sin commit; sin etiqueta ni despliegue. Texto anterior: En curso (2026-12-25): aprobada por el desarrollador; etapa A lista para revisión, etapa B sin empezar. Texto anterior: Pendiente.
- **Subfase del plan:** ninguna (anexo 5.4 del plan; RDA-032)
- **Depende de:** 15-01
- **RDA relacionadas:** RDA-016 (plantillas de Django), RDA-032
- **Hallazgos que cierra:** AUD-06-001, AUD-05-006, AUD-05-007; aporta a AUD-06-003 y AUD-06-004
- **Cambio de esquema:** Ninguno
- **Respaldo previo al despliegue:** Sí, el de rutina
- **Etiqueta propuesta:** `v15.2-navegacion`
- **Referencia visual:** [oscuro](referencias/capturas/panel-oscuro.webp) · [claro](referencias/capturas/panel-claro.webp) · [celular](referencias/capturas/panel-celular.webp) · HTML en `referencias/html/panel-*.html`. El menú y el encabezado son iguales en todas.
- **Reglas comunes:** [definición de la épica](definicion-epica-15.md#reglas-comunes-a-todas-las-iteraciones)

## Objetivo

Que todas las pantallas compartan las mismas piezas y que la aplicación se pueda usar en un celular.

## Qué hay hoy

Leído en `main` = `e20300c` (2026-12-15). Verificar de nuevo en el paso 0.

- `base.html`: menú `aside` fijo de 256 px (`w-64`) y contenido con `ml-64`, sin variante para pantallas angostas. A 360 px el contenido queda con 104 px.
- El menú usa acordeones (`.btn-accordion`, `.accordion-content`, `.chevron-icon`) que maneja `initSidebarAccordions` en `index.js`. **Esa función encuentra la sección activa buscando `.accordion-content a.text-primary`:** si la clase cambia, el menú deja de abrirse solo. Además escribe en la consola «Iniciando Acordeones...».
- En modo claro, el enlace activo es amarillo sobre amarillo pálido (cerca de 1,6:1).
- El aviso de error de `base.html` alinea mal el ícono con el texto (AUD-05-006) y `TEXTO_ITEM_FALLIDO` se muestra como un solo párrafo (AUD-05-007).
- El botón del tema tiene el identificador `theme-toggle`, también usado en el acceso.

## Tareas

1. **Parciales** en `templates/partials/`, reutilizando los que ya haya dejado la 08-03: `_boton.html` (principal, secundario, peligro), `_estado.html` (punto de color y nombre del estado), `_tarjeta.html` o su clase, `_encabezado_pagina.html` (título, bajada y acciones), `_boton_icono.html` (con `aria-label` obligatorio), `_campo_formulario.html`, `_estado_vacio.html` y `_mensajes.html`.
2. **`_estado.html`** recibe el valor del estado y muestra siempre lo mismo: `PENDIENTE` «Pendiente» con punto rojo, `EN_PROCESO` «En proceso» con punto amarillo, `TERMINADO` «Terminado» con punto verde. Un estado desconocido se muestra en gris con su nombre. Lo usarán la 15-05 a la 15-09.
3. **Menú lateral desde 1024 px:** igual que la referencia. Enlaces de 44 px de alto, acordeones en la misma posición y los mismos textos.
4. **Bajo 1024 px:** barra superior de 64 px con el logotipo y un botón «Abrir el menú». El menú se abre encima del contenido, con fondo oscurecido. Se cierra con su botón, con `Escape`, al tocar fuera y al elegir un enlace. Mientras está abierto, el foco no sale de él y la página no se desplaza; al cerrarse, el foco vuelve al botón. Usar el elemento nativo `<dialog>` o un panel con `inert` en el contenido. Sin librerías.
5. **Enlace activo con `aria-current="page"`**, y en `index.js` cambiar el selector a `.accordion-content a[aria-current="page"]`. Los botones del acordeón llevan `aria-expanded` y `aria-controls`. Quitar el `console.log`.
6. **Contenido:** ancho máximo y márgenes de `DESIGN.md`, sección 4. Un solo `<h1>` por página.
7. **Aviso de error:** ícono alineado con la primera línea. Para el ítem fallido, la primera frase como título y el resto debajo, **con las mismas palabras** (AUD-05-007).
8. Cerrar sesión sigue siendo un formulario POST con su `csrf_token`; pasa a botón de ícono con `aria-label="Cerrar sesión"`.
9. Reemplazar el encabezado de cada pantalla por `_encabezado_pagina.html`, sin cambiar su contenido.

## Etapas (decisión del 2026-12-25)

Dos etapas y **un solo despliegue** (`v15.2-navegacion`), al final de la B.

| Etapa | Tareas | Estado |
| :---- | :----- | :----- |
| A | 3, 4, 5, 6 (ancho máximo y márgenes) y 8 | En `41c3a0a`; desplegada (2026-12-25) |
| B | 1, 2, 7, 9 y un solo `<h1>` por página (resto de la 6) | En `f4a6917`; desplegada (2026-12-25) |

## Qué no cambia

- Las rutas, los textos y el orden de las secciones del menú.
- La preferencia de tema en `localStorage` (`color-theme`) y el identificador `theme-toggle`.
- El contrato de `data-bloquear-envio` (00-07).

## Pruebas

- Cada pantalla con sesión responde 200 y tiene exactamente un `<h1>` y un enlace del menú con `aria-current="page"`, cuando la pantalla está en el menú.
- `_estado.html` entrega nombre y color correctos para los tres estados y para uno desconocido.
- Ajustar, sin perder lo que comprueban, las pruebas que buscan `TEXTO_ITEM_FALLIDO` (`docs/operacion/pruebas.md`, nota de AUD-05-007).

## Criterios de aceptación

- [x] A 360 × 800 las 24 pantallas de la Auditoría 06 se usan sin desplazamiento horizontal de página. Las que aún no se rediseñan pueden conservar su tabla ancha dentro de su recuadro. **Cumplido con salvedad** (2026-12-25): en local, 31 direcciones a 360 px sin desplazamiento; en producción, en un celular real, sin desplazamiento en las tres de la base de datos y una 404, además de las principales [dicho]. No se informó el modelo del celular, y la página 500 no se vio.
- [x] El menú del celular se abre y se cierra con el dedo y con el teclado, y devuelve el foco. Con el dedo, en producción, en un celular real (botón, fondo y enlace) [dicho]; teclado y devolución del foco, en local.
- [x] La sección correcta del menú aparece abierta al entrar a cada pantalla. En local, en las 31 direcciones vistas y por las pruebas (incluidas las de la base de datos); en producción, detalle y edición de pedido y detalle de pago [dicho].
- [x] El enlace activo cumple 4,5:1 en ambos modos. Claro 17,26:1 y oscuro 14,54:1, medido en local (etapa A); claro y oscuro bien en producción [dicho].
- [x] AUD-05-006 y AUD-05-007 comprobados en pantalla, con un error provocado en el servidor de pruebas. En local, a 360 px, claro y oscuro. En producción no se provocó.
- [x] Consola del navegador sin errores, sin avisos propios y sin infracciones de la política de contenido. En local, en las pantallas vistas; en producción, sin errores [dicho].

## Fuera de alcance

- El diseño interior de cada pantalla: 15-03 a 15-09.
- Cambiar de lugar o de nombre las secciones del menú.

## Datos requeridos del cliente

- Ninguno.
