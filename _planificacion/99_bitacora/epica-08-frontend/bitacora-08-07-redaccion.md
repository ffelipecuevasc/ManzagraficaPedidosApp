# Bitácora 08-07 · Redacción

- **Fecha:** 2026-12-23
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Iteración:** [08-07 · Librerías JavaScript sin CDN](../../10_epicas/epica-08-frontend/iteracion-08-07-librerias-javascript-sin-cdn.md)
- **Estado final:** iteración `Pendiente`; la Épica 08 queda `En curso`.
- **Tipo:** redacción, solo documentos. **No se implementó, instaló ni descargó ninguna librería**, no se editó código, plantillas, estáticos, pruebas, configuración ni documentos protegidos, no se corrió la suite, no se compiló Tailwind, no se levantó ningún servidor y no se usó el navegador. No se miró producción.
- **Base:** `main`, commit `cdd2d67`, árbol limpio al empezar.
- **Marcas:** [verificado], [consola], [derivado], [inferido] y [dicho], como las define la iteración.

## Resumen

Se redactó la 08-07 en dos partes con dos despliegues (recomendado): A, jQuery, Select2 y Summernote autoalojadas y SweetAlert2 retirada (`v8.8-librerias-locales`); B, cada página carga lo suyo (`v8.9-carga-por-pagina`). Quedan quince decisiones abiertas. Lo que más pesa: `sweetalert2@11` cambia sola en producción; el aviso de «Restaurar BD» probablemente se salta con Enter [inferido]; el script que falla en «Ingresar pago» no corre nunca, así que borrarlo no cambia nada; y los manejadores en línea de la tabla de ítems se romperían con la política estricta de la 08-08.

## Qué se leyó

- **Planificación:** `AGENTS.md`; `DESIGN.md`; `_planificacion/README.md`; la definición de la Épica 08; la iteración y la evidencia 08-06; la iteración y la bitácora de ejecución de la 08-01 en lo que toca a las librerías y las peticiones; de `decisiones.md`, RDA-010, 016, 020, 021 y 025; de `auditoria-tecnica.md`, AUD-03-005, 04-001, 04-005, 05-004, 05-005, 05-009, 05-014, 05-018 y los que tocan `index.js`; `logica-de-negocio.md` (precios y candado); el registro; `despliegue.md`, `pruebas.md` y `politica-de-contenido.md` en lo que aplica.
- **Código:** `templates/`, las plantillas de formularios de `pedidos/templates/`, `static/js/index.js`, `static/css/index.css` (sobrescrituras), `forms.py`, `sanitizar.py`, `views/respaldos.py`, `views/pedidos.py`, `settings.py` (estáticos y política), `tailwind.config.js`, `package.json`, `pnpm-lock.yaml`, `.gitattributes`, las pruebas que nombran las librerías y `storage.py` de Django 6.0.1.
- **No se leyó:** `.env` y variantes, respaldos, `.claude/` ni `../playwright-e2e/`.

## Qué se comprobó (solo lectura)

| Qué | Método | Resultado |
| :-- | :----- | :-------- |
| Versiones, licencias e integridad | Registro público de npm | Las tres fijas, MIT; `sweetalert2` 11.26.28 para `@11` |
| Nombres y tamaños de archivos | API de datos de jsDelivr (solo el listado) | Tabla E3 de la iteración; los cinco de jsDelivr suman los 362,1 KB de la 08-01 |
| Avisos de seguridad | API de OSV | Dos CVE de Summernote 0.8.18, en la vista de código; sin avisos en las demás |
| Cómo trata Django las referencias | Lectura de `storage.py` | Exige `url()`, `@import` y `sourceMappingURL` de CSS y JS |
| Usos en el código | Búsqueda y lectura | Tabla E2; jQuery en cuatro funciones de `index.js` |

A esos servicios externos solo se les envió el nombre y la versión de cada librería. El script de listado quedó en la carpeta temporal; no se agregó al repositorio.

## No verificado

- El contenido de los archivos de las librerías: qué rutas pide la hoja de Summernote, si sus `.js` referencian un mapa y el texto de las licencias.
- Que Enter se salte la confirmación de «Restaurar BD» y que pulsarlo en la creación rápida guarde el pedido.
- Qué texto muestra hoy el selector de cliente y si las ayudas del editor salen en inglés.
- Los atributos `style` que escriban Summernote y Select2.
- Las cabeceras de caché y la compresión de los `.js` en PythonAnywhere.
- La lista de orígenes de `.claude/mcp/playwright.config.json` (se toma de `pruebas.md`).

## Incidentes menores

Se negó un comando que nombraba `DESIGN.md` y un hook bloqueó otro por un patrón que también habría abierto `.env`; se siguió con las herramientas de lectura y búsqueda y con un listado acotado a nombres de paquetes. No se abrió nada prohibido.

## Archivos

| Archivo | Cambio |
| :------ | :----- |
| `_planificacion/10_epicas/epica-08-frontend/iteracion-08-07-librerias-javascript-sin-cdn.md` | nuevo |
| `_planificacion/99_bitacora/epica-08-frontend/bitacora-08-07-redaccion.md` | nuevo (este) |
| `_planificacion/10_epicas/epica-08-frontend/definicion-epica-08.md` | estado, última revisión y fila de la 08-07 |
| `_planificacion/00_producto/registro-pendientes.md` | sección 0, Épica 08, propuesta en la sección 4 e historial |

## Migraciones

Ninguna.

## Pendiente

El desarrollador aprueba el inicio, resuelve D1 a D15 y da la consulta previa (dependencias, `.gitattributes` y archivos nuevos). Sin eso no se empieza.
