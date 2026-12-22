# Bitácora 08-05 · Redacción

- **Fecha:** 2026-12-22
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Iteración:** [08-05 · Compilación local de Tailwind con pnpm](../../10_epicas/epica-08-frontend/iteracion-08-05-compilacion-local-de-tailwind-con-pnpm.md)
- **Estado final:** iteración `Pendiente`.
- **Tipo:** redacción, solo documentos. **No se instaló ni se compiló nada**, no se editó código, plantillas, estáticos, pruebas ni configuración, no se corrió la suite, no se levantó ningún servidor y no se usó el navegador de Playwright. No se midió nada en producción.
- **Base:** `main`, commit `4b798bc`, árbol limpio al empezar.
- **Marcas:** [verificado en documentos], [consola], [derivado], [inferido] y [dicho], como las define la iteración.

## Resumen

Se redactó la 08-05 en dos partes con dos despliegues: A, compilar Tailwind sin cambiar lo que se ve (`v8.4`); B, AUD-02-017 y AUD-02-018 (`v8.5`). Quedan diez decisiones abiertas. El hallazgo que más pesa: cambiar el `<script>` del CDN por un `<link>` invierte el orden de la cascada en el acceso.

## Qué se leyó

- **Planificación:** `AGENTS.md`; `DESIGN.md` (secciones 2, 3 y 9); `_planificacion/README.md` (secciones 5 y 6); la definición de la Épica 08; las iteraciones 08-01 y 08-04 (con sus avisos); de `decisiones.md`, RDA-010 y RDA-025; de `auditoria-tecnica.md`, las filas AUD-01-010, AUD-02-017, AUD-02-018, AUD-03-005 y AUD-05-020; `despliegue.md`, `retroceso.md` y `pruebas.md` en las partes que aplican; del registro, el cómo leerlo, la sección 0 y las filas de la Épica 08; `plan-de-trabajo.md`, 5.4 a 5.6; `README.md`.
- **Código:** `_head.html`, `base.html`, `login.html`, `index.css`, `index.js`, `base_datos.py`, `forms.py`, `package.json`, `.gitignore`, `.gitattributes`, `settings.py` (plantillas y estáticos), las pruebas que nombran el CDN y las búsquedas de clases en `templates/`, `pedidos/templates/` y `static/js/`.
- **No se leyó:** `.env` y variantes; `.claude/` y `.mcp.json`; respaldos; `../playwright-e2e/`. No se trabajó sobre el cotizador ni ITM-05.

## Qué se comprobó (solo lectura)

| Qué | Método | Resultado |
| :-- | :----- | :-------- |
| Base | `git status --short`, `git log` | `4b798bc`, árbol limpio |
| Versión que sirve el CDN | `curl` a `cdn.tailwindcss.com/?plugins=forms,typography` | 302 a `/3.4.17?plugins=forms@0.5.10,typography@0.5.16` |
| Versiones publicadas | Registro de npm (consulta, sin instalar) | `v3-lts` 3.4.19, `latest` 4.3.5; forms 0.5.11; typography 0.5.20 |
| Scripts de instalación | Metadatos de los tres paquetes | Ninguno; dependencias indirectas sin revisar |
| Cómo inyecta el CSS | Lectura del script del CDN, descargado a la carpeta temporal y no ejecutado | Observa el documento y agrega un `<style>` al final del `<head>` |
| Línea de comandos de 3.4.17 | Lectura de `lib/cli/build/deps.js` y `plugin.js` desde unpkg | Trae autoprefixer y `cssnano`; `--minify` y `--watch` |
| Clases armadas por partes | `Grep` en plantillas y JavaScript | Ninguna |
| `text-primary` sin prefijo | Script en la carpeta temporal | 53 apariciones en 24 archivos |
| Contrastes | Mismo script | `#854D0E` 6,85 sobre blanco; `#A16207` 4,49 sobre `slate-100` |

No se descargó ni instaló ningún paquete en el proyecto.

**Intentos bloqueados, sin reintentar por otro camino:** un comando que incluía `git tag --list` (denegado por las reglas; la etiqueta `v8.3-plantillas-carpetas` se toma de los documentos) y una búsqueda con un filtro de carpetas que abría `.env` (la bloqueó el hook; se repitió limitada a las carpetas de código).

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `_planificacion/10_epicas/epica-08-frontend/iteracion-08-05-compilacion-local-de-tailwind-con-pnpm.md` | Nuevo, `Pendiente` |
| `_planificacion/99_bitacora/epica-08-frontend/bitacora-08-05-redaccion.md` | Nuevo (esta bitácora) |
| `_planificacion/00_producto/registro-pendientes.md` | Sección 0 (tres filas del resumen y «Última actualización»; la anterior pasa sin cambios a «Estados anteriores», de 239 a 240), fila de la 08-05 y una línea en «Diciembre 2026». Finales de línea LF |

**No se tocaron:** los documentos protegidos, la definición de la épica, `decisiones.md`, `auditoria-tecnica.md`, `despliegue.md`, `pruebas.md` ni nada fuera de `_planificacion/`.

## Verificación

- Pruebas: no se corrieron (no cambió código). Último conteo conocido: 1.230 `OK`, 2 omitidas.
- Revisión de pantallas: no corresponde.

## Migraciones

- Ninguna.

## Decisiones tomadas

- Ninguna. D1 a D10 quedan `PENDIENTE_DESARROLLADOR` en la iteración. No se agregaron filas a la sección 3 del registro (como en la redacción de la 08-04): están en la sección 0 y en la iteración.

## Pendientes y riesgos

- **Antes de ejecutar:** aprobar el inicio, resolver D1 a D10 y S1 a S5, dar la consulta previa (dependencias y configuración) y mirar las cabeceras de caché de producción.
- **No verificado:** que el CSS compilado se vea igual; su tamaño; el orden real de los `<style>` en el navegador; las cabeceras de `/static/` en PythonAnywhere; los scripts de instalación de las dependencias indirectas; la versión mínima de Node que pide `pnpm` 12; el comportamiento en Safari y Firefox; el origen de las cookies `_ga` (AUD-05-020); la existencia de la etiqueta `v8.3-plantillas-carpetas` en el repositorio; el efecto del orden de la cascada en el acceso, que es una deducción.

## Commit sugerido

`Épica 8 - Iteración 08-05: redacta la compilación local de Tailwind con pnpm (parte A sin cambios visibles, parte B contraste); D1 a D10 abiertas, sin ejecutar; solo documentos`
