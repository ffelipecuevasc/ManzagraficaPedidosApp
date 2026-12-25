# Bitácora 15-02 (etapa A) · Navegación adaptable

- **Fecha:** 2026-12-25
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** etapa A lista para revisión. La iteración sigue `En curso`: falta la etapa B.

## Resumen

Menú desde 1024 px como la referencia; bajo 1024 px, barra superior de 64 px y menú que se abre encima. Enlace activo con `aria-current="page"`, contenido con ancho máximo y márgenes de `DESIGN.md` 4, y cierre de sesión con botón de ícono. Etapa A de dos (tareas 3, 4, 5, ancho y márgenes de la 6, y 8). Un solo despliegue, al final de la B (`v15.2-navegacion`): **esta etapa no se despliega sola**.

## Paso 0

- `main` limpio; commit base `f6f7c4f`.
- **Cambió desde que se redactó la iteración (2026-12-15):** los parciales ya existen en `templates/partials/` (08-03); los íconos son SVG con `{% icono %}`; Tailwind se compila en local; una prueba del menú dependía de la clase `text-primary`; faltaban `menu.svg` y `logout.svg` en `static/icons/`; el ingreso dejaba un aviso propio en la consola; no había `aria-current`.
- **Suite antes:** 1.344 pruebas, `OK` (2 omitidas).
- **Consola del ingreso antes:** 0 errores, 1 aviso propio (acordeones).
- **Capturas antes** (no versionadas): listado a 360, 768 y 1280 px.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `templates/partials/_nav.html` | Barra del celular, fondo oscurecido y menú con los tokens; `aria-current`, `aria-controls`, `aria-expanded`; cierre de sesión con ícono |
| `templates/partials/_nav_item.html` | Enlace de 44 px con `aria-current="page"` |
| `templates/base.html` | Sin `ml-64`; márgenes 16/24/32 px y contenido de 1.440 px como máximo; alto `100dvh` |
| `static/js/index.js` | `initMenuLateral()` nuevo; acordeones por `aria-current` y `aria-expanded`, sin `console.log` ni `console.warn` |
| `static/icons/menu.svg`, `static/icons/logout.svg` | Copiados de los recursos de la referencia |
| `static/css/tailwind.css` | Compilado por el desarrollador (huella `34a3bc5624ce`) |
| `pedidos/tests/test_navegacion.py` | Pruebas nuevas |
| `pedidos/tests/test_parciales.py` | `enlaces_activos` busca `aria-current="page"` en vez de `text-primary` |
| `_planificacion/` | Iteraciones 15-02 y 15-09, definición de la épica, registro y esta bitácora |

## Verificación

- **Pruebas primero:** `test_navegacion` y `test_parciales` antes de implementar: 48 pruebas, 80 fallos. Ya implementado y sin compilar (ocho módulos de interfaz): 227 pruebas, 11 fallos, todos por el CSS.
- Pruebas: `python manage.py test pedidos` → 1.362 pruebas, `OK` (2 omitidas); 18 más que antes.
- `check`: sin problemas. `makemigrations --check --dry-run`: `No changes detected`.
- **Pesos:** `tailwind.css` 89.038 → 90.751 B.
- **Consultas:** no se midieron aparte. Las plantillas tocadas no leen nada nuevo de la base (usan `request` y `user`).

### Pantallas (el agente, Playwright MCP contra `manzagrafica_e2e`, sin capturas versionadas)

| Qué | Resultado |
| :-- | :-------- |
| 1280 y 1024 px | Menú fijo de 256 px, sin barra; margen de 32 px |
| 1023 y 768 px | Barra de 64 px con botón de 44 × 44; menú oculto; margen de 24 px |
| Alturas | Enlaces y acordeones, 44 px |
| Enlace activo | Claro 17,26:1 (ícono 6,62:1); oscuro 14,54:1 (ícono 9,54:1) |
| Abrir | Foco en el botón de cierre; `<main>` y la barra quedan `inert`; fondo oscurecido; la página no se desplaza |
| Cerrar | Botón, `Escape`, toque en el fondo y elegir un enlace; el foco vuelve a «Abrir el menú» (con un enlace, se carga la pantalla nueva) |
| Teclado | `Enter` abre; `Shift+Tab` desde el primero va al último y `Tab` desde el último al primero; contorno de 2 px; `Enter` pliega un acordeón |
| Ensanchar con el menú abierto | Se cierra y no queda nada `inert` |
| 360 × 640 | El menú se desplaza por dentro; usuario y botón de tema quedan a la vista |
| Botón de tema | Cambia y guarda `color-theme` |
| 360 px, desplazamiento horizontal | 0 px en 29 direcciones: panel, listados, altas, detalles, ediciones, confirmaciones, estadísticas de pedidos y de pagos, y trabajo semanal |
| Consola | 0 errores y 0 avisos; sin bloqueos de la política de contenido. En el ingreso, solo una nota informativa del navegador sobre `autocomplete` |
| Cerrar sesión | Sale al ingreso |
| Impresión (emulada, detalle de pedido) | Igual que antes: en blanco (ver riesgos) |

**No se vio:** «Respaldar BD», «Restaurar BD» y «Estadísticas BD» (solo superusuario; el enlace activo de las tres lo cubre una prueba); las páginas 404 y 500; el PDF y «convertir en pedido»; un teléfono real, Safari, Firefox y lector de pantalla; una impresora; los datos reales de la réplica.

## Migraciones

- Ninguna.

## Criterios de aceptación (lo que toca a la etapa A)

- [ ] 24 pantallas sin desplazamiento horizontal a 360 px: 0 px en las 29 direcciones vistas; faltan las tres de la base de datos. Se cierra con la B.
- [x] El menú del celular se abre y se cierra con clic y con teclado, y devuelve el foco (emulado; no con un dedo en un teléfono).
- [x] La sección del menú se abre en las pantallas que están en el menú. En detalles, ediciones y confirmaciones no se abre ninguna, igual que antes.
- [x] Enlace activo con 4,5:1 o más en ambos modos.
- [x] Consola sin errores, avisos propios ni infracciones.
- [ ] AUD-05-006 y AUD-05-007: etapa B.

## Decisiones tomadas

- `inert` en vez de `<dialog>`: el menú de escritorio y el del celular son el mismo `<aside>`, y un diálogo cerrado que se muestra en escritorio se anunciaría como diálogo.
- Además de `inert`, el foco da la vuelta con `Tab` dentro del menú.
- El ítem activo conserva el ícono de contorno (la referencia usa uno relleno solo en el panel).
- El botón de tema lleva borde `linea`, como la referencia.

## Pendientes y riesgos

- **Etapa B:** parciales (tareas 1 y 2), aviso de error (7), encabezado de cada pantalla (9) y un solo `<h1>` por página.
- **Para decidir:** el criterio «sección abierta al entrar a cada pantalla» no se cumple en detalles y ediciones. Abrirla ahí pide asociar cada ruta a su sección; no se hizo.
- **Defecto anterior:** imprimir desde la aplicación saca la hoja en blanco (anotado en el registro).
- **Para la 15-05:** a 360 px el medidor «Nivel de presión» de Trabajo Semanal se ve ovalado.

## Commit sugerido

`Épica 15 - Iteración 15-02: navegación adaptable con menú para celular, enlace activo accesible y cierre de sesión con ícono (etapa A).`
