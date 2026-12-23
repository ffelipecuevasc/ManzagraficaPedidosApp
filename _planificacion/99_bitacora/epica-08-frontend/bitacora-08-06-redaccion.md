# Bitácora 08-06 · Redacción

- **Fecha:** 2026-12-23
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Iteración:** [08-06 · Tipografías e íconos autoalojados](../../10_epicas/epica-08-frontend/iteracion-08-06-tipografias-e-iconos-autoalojados.md)
- **Estado final:** iteración `Pendiente`.
- **Tipo:** redacción, solo documentos. **No se implementó, instaló ni descargó nada**, no se editó código, plantillas, estáticos, pruebas, configuración ni documentos protegidos, no se corrió la suite, no se compiló Tailwind, no se levantó ningún servidor y no se usó el navegador. No se miró producción.
- **Base:** `main`, commit `b828c52`, árbol limpio al empezar.
- **Marcas:** [verificado], [consola], [derivado], [inferido] y [dicho], como las define la iteración.

## Resumen

Se redactó la 08-06 en dos partes con dos despliegues (recomendado): A, Inter y Bebas Neue propias y `favicon.ico` (`v8.6-fuentes-locales`); B, los íconos como SVG de Material Symbols Rounded (`v8.7-iconos-svg`). Quedan doce decisiones abiertas. Lo que más pesa: un SVG suelto no ocupa la misma caja que el ícono de hoy, así que la forma del HTML decide si las pantallas se mueven.

## Qué se leyó

- **Planificación:** `AGENTS.md`; `DESIGN.md`; `_planificacion/README.md`; la definición de la Épica 08; la iteración y la evidencia 08-05; la medición de la 08-01 en lo que toca a fuentes y peticiones; el mapa de íconos y la carpeta de SVG y de fuentes de la Épica 15, y su propuesta de `DESIGN.md`; de `decisiones.md`, RDA-032; de `auditoria-tecnica.md`, AUD-06-004 y lo que nombra fuentes, íconos o `favicon.ico`; del registro, las filas de la 08-06 y del `favicon.ico`; `despliegue.md` y `pruebas.md` en las partes que aplican.
- **Código:** `templates/`, `pedidos/templates/`, `static/`, `base_datos.py`, `views/errores.py`, `urls.py` (de la app y del proyecto), `templatetags/`, `tailwind.config.js`, `settings.py` (estáticos y política de contenido), `.gitattributes`, las pruebas que nombran íconos o fuentes y `.claude/mcp/playwright.config.json` (solo lectura).
- **No se leyó:** `.env` y variantes, respaldos ni `../playwright-e2e/`.

## Qué se comprobó (solo lectura)

| Qué | Método | Resultado |
| :-- | :----- | :-------- |
| Base | `git status --short`, `git rev-parse` | `b828c52`, árbol limpio |
| Usos de Material Icons | Script de inventario en la carpeta temporal | 258 elementos, 6 inserciones de `index.js`, 3 nombres en Python; 114 nombres distintos |
| Contra el mapa | El mismo script | Los mismos 114 nombres; ningún SVG falta; 110 archivos (60.317 B); 14 sobran (son de la Épica 15) |
| Accesibilidad | El mismo script y lectura | 28 de 258 con `aria-hidden`; 26 controles de solo ícono sin `aria-label`, 7 sin ningún nombre |
| Pesos de fuente | Script de conteo de clases | Se usan 400, 500, 600, 700 y 900 (este se dibuja con 700); el 300 no se usa |
| `woff2` de las referencias | `fontTools` | Bebas 13.768 B; Inter estáticos 400 a 700, 96.744 B en total; 230 glifos; licencia OFL |
| PDF y admin | Lectura | No dependen de Inter ni de Bebas |
| Costo de render | Django aislado en el PC, 75 íconos | Sin íconos 0,04 ms; etiqueta con caché 0,22 ms; `{% include %}` 0,63 ms |
| Peso del HTML | El mismo script | 75 íconos variados: 46.143 B, 6.193 B con gzip |

Los scripts quedaron en la carpeta temporal de la sesión; no se agregaron al repositorio.

## No verificado

- Que la hoja de íconos de Google tenga las reglas que se le suponen y que el archivo de Inter de hoy siga disponible y sea variable.
- El origen de los `woff2` de las referencias y que Bebas sea idéntica a la de Google (solo coincide el tamaño).
- Las cabeceras de caché de los `woff2` y la compresión del HTML en PythonAnywhere.
- Cómo se ven los SVG nuevos en pantalla y el tiempo de render en el servidor.
- Las fuentes o los íconos que pidan las librerías de jsDelivr (08-07).

## Incidentes menores

Un comando se negó por nombrar `_planificacion/README.md` y una búsqueda con exclusión la bloqueó un hook; se siguió con las herramientas de lectura y búsqueda, acotadas a carpetas concretas. No se abrió nada prohibido.

## Archivos

- `_planificacion/10_epicas/epica-08-frontend/iteracion-08-06-tipografias-e-iconos-autoalojados.md` (nuevo).
- `_planificacion/99_bitacora/epica-08-frontend/bitacora-08-06-redaccion.md` (este).
- `_planificacion/10_epicas/epica-08-frontend/definicion-epica-08.md` (fila de la 08-06 y última revisión).
- `_planificacion/00_producto/registro-pendientes.md` (sección 0, fila de la 08-06, decisiones e historial).

## Pendiente

El desarrollador aprueba el inicio, resuelve D1 a D12 y da la consulta previa (archivos nuevos y descargas). Sin eso no se empieza.
