# Bitácora 15-03 · Inicio de sesión

- **Fecha:** 2026-12-25
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** En revisión. Sin commit, etiqueta ni despliegue.

## Resumen

Acceso nuevo: imagen de marca y formulario (60/40 desde 1024 px; banda arriba bajo eso), avisos sin parpadeo y campos con `autocomplete`. La vista, el límite de intentos, los mensajes, las rutas, `next`, el token, el doble envío y los identificadores no cambian.

## Paso 0

- `main` limpio; commit base `8974c50`.
- **Suite antes:** 1.384 pruebas, `OK` (2 omitidas), 1.197,8 s.
- **`tailwind.css` antes:** 91.554 B (14.441 B con gzip).
- **Página antes:** 226.874 B en 8 peticiones.
- **Capturas antes** (no versionadas): 1280 y 360 px, claro y oscuro.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `templates/registration/login.html` | Dos zonas, logotipo, textos de las referencias, avisos con los tokens `critico`, `autocomplete`, imagen |
| `static/img/acceso-marca.svg` | Nuevo: copia sin modificar de la referencia (mismo SHA-256) |
| `frontend/entrada.css` | `.acceso-banda` (alto de la banda) y `.campo-acceso` (campos de 48 px, que pisan las reglas globales de `index.css`) |
| `static/css/tailwind.css` | Compilado por el desarrollador, dos veces (huella `a64037c48294`) |
| `pedidos/tests/test_pantalla_acceso.py` | Nuevo: 9 pruebas |
| `_planificacion/` | Iteraciones 15-03 y 15-08, definición de la épica, registro, esta bitácora y la [corrección de la 15-02](bitacora-15-02-correccion.md) |
| `docs/operacion/despliegue.md` | 3.36, apartado D (corrección de la 15-02) |

## Verificación

- **Pruebas primero:** las 9 nuevas antes de implementar: 9 fallos contando subpruebas; pasaban 3 de caracterización (identificadores, `next` y token; sin errores no hay aviso; aviso de bloqueo). La comprobación de la banda en tablet se agregó después y falló antes de compilar.
- Pruebas: `python manage.py test pedidos` → 1.393 pruebas, `OK` (2 omitidas), 1.687,2 s; 9 más que antes. Ninguna prueba anterior cambió.
- `python manage.py check`: sin problemas. `makemigrations --check --dry-run`: sin cambios.

### Pantallas

El agente, con Playwright MCP contra el servidor de pruebas (`manzagrafica_e2e`), sin capturas versionadas.

| Tamaño | Resultado |
| :----- | :-------- |
| 1440 × 900, oscuro | Posiciones casi iguales a la captura de referencia |
| 1280 × 800, claro y oscuro | Reparto **60,00 %** / 40 %; campos de 384 × 48 px |
| 1024 × 768, oscuro | Dos zonas; la imagen recorta unos píxeles de las letras de los extremos |
| 768 × 1024, claro y oscuro | Banda de 537 px, nombre completo |
| 390 × 844 y 360 × 800 | Banda de 304 px; pie en una línea; botón a la vista |
| 360 × 640 | Banda de 280 px; botón a la vista (629 px) |
| 844 × 390 (apaisada) | Banda de 78 px; botón a la vista (383 px); el nombre de la imagen no se lee |

- **Sin desplazamiento horizontal** en los anchos medidos (360, 768, 844 y 1280 px).
- **Consola:** sin errores ni bloqueos de la política de contenido.
- **Teclado:** orden usuario, contraseña, botón y tema; contorno de 2 px; el tema cambia con `Enter` y se ingresa con `Enter`.
- **Doble clic** con datos inventados: un solo `POST`.
- **Avisos** a 360 px, claro y oscuro, con usuarios inventados; el de bloqueo, al final.
- El servidor quedó apagado.

### Peso

Suma del cuerpo sin comprimir de la página y sus recursos, en local, sin sesión, a 1280 × 800.

| | Antes | Después |
| :- | ----: | ------: |
| Página completa | 226.874 B | 436.046 B |
| Peticiones | 8 | 9 |
| `tailwind.css` | 91.554 B | 93.160 B |
| `tailwind.css` con gzip | 14.441 B | 14.837 B |
| `acceso-marca.svg` | — | 208.107 B (31.956 B con gzip -9) |

Sin la imagen, la página crece 1.065 B.

## Migraciones

- Ninguna.

## Criterios de aceptación

- [x] 1280 px: imagen 60 %, formulario 40 % (60,00 %).
- [ ] Coincide con las tres referencias: **lo juzga el desarrollador**.
- [x] Avisos en ambos modos y a 360 px.
- [ ] Teclado y gestor de contraseñas: el teclado, comprobado; **el gestor lo prueba el desarrollador**.
- [x] El doble clic envía una sola vez.
- [x] Peso antes y después, arriba.

## Decisiones tomadas

- **Banda en tablet** (desarrollador, 2026-12-25 [dicho]): con 304 px el nombre salía cortado a 768 px. La banda crece hasta el 70 % del ancho, solo si hay alto. En un celular vertical sigue en 304 px.
- **Pantallas bajas y avisos:** la banda se achica según el alto, un poco más cuando hay un aviso; con menos de 500 px de alto se juntan los elementos del formulario.
- **Piezas de la 15-02:** ninguna calza. `_boton.html` no admite el `id`, los atributos ni los dos íconos del doble envío; `_campo_formulario.html` pide un campo de Django (y volvería a llenar el usuario, que hoy queda vacío); `_mensajes.html` es para los mensajes de Django.
- **Corrección de la 15-02:** en una bitácora nueva, no sobre la entregada (`_planificacion/README.md`, 5.4).

## Pendientes y riesgos

- **Del desarrollador:** parecido con las referencias, gestor de contraseñas, commit y despliegue.
- **Despliegue (`v15.3-acceso`):** respaldo de rutina, `collectstatic`, un Reload y `Ctrl+F5`. Sin `migrate` ni `pip`. **Comprobar la compresión** de `acceso-marca.svg` (F12 → Red → cabecera `content-encoding` de la respuesta): sin ella, la primera visita baja 208 KB.
- **Disco:** la imagen ocupa unos 0,6 MB en el servidor con las copias de `collectstatic` (cálculo, no medido).
- **Sin verificar:** Safari, Firefox, un teléfono real y un lector de pantalla (15-10). El cambio usa `svh`; en un navegador que no lo entienda la banda queda en 304 px.
- **Fuera de alcance:** la pestaña se llama «Login - Manza Gráfica», en inglés.

### Propuesta para `DESIGN.md` (la decide y la edita el desarrollador)

- **Dónde:** sección 7, punto 1.
- **Dice:** «Las únicas imágenes de contenido son las imágenes de referencia que el equipo sube a un pedido; se guardan en `media/referencias/` y consumen el mismo disco que la base de datos.»
- **Propuesta:** «Las imágenes de contenido son las de referencia que el equipo sube a un pedido (se guardan en `media/referencias/` y consumen el mismo disco que la base de datos) y la imagen de marca del acceso (`static/img/acceso-marca.svg`, un archivo fijo del proyecto que no se edita).»
- **Por qué:** sin el cambio, el documento dice que la imagen del acceso no debería existir.

## Commit sugerido

`Épica 15 - Iteración 15-03: inicio de sesión con imagen de marca, avisos sin parpadeo y campos con autocompletado.`

## Anotación del 2026-12-26 · Revisión del desarrollador y preparación del despliegue

- La iteración quedó en `465b756`. Preparado sobre `c38dfd5`, con `main` igual a `origin/main` [consola].
- **Parecido con las referencias:** aprobó todas las capturas de `.playwright-mcp/15-03/` [dicho]. Criterio cumplido.
- **Gestor de contraseñas:** reconoce los campos en su PC [dicho]. Con el teclado ya comprobado, el criterio queda cumplido en local.
- **Título «Login - Manza Gráfica»:** se corrige en la 15-10 (tarea y criterio agregados).
- **`DESIGN.md`, sección 7, punto 1:** lo actualizó para admitir la imagen de marca [dicho]; está en `c38dfd5` [consola]. La propuesta de arriba queda cerrada.
- Preparado, solo en documentos, el despliegue `v15.3-acceso`: [`despliegue.md`, 3.37](../../../docs/operacion/despliegue.md), y su fila pendiente en la sección 5. Retroceso: `v15.2-navegacion`.
- **Requisitos [consola]:** entre `v15.2-navegacion` y `c38dfd5` no cambian `requirements.txt` ni `pedidos/migrations/`; en `static/` cambian `tailwind.css` y `acceso-marca.svg` (con `collectstatic`).
- No se ejecutó la suite de nuevo, no se creó ninguna etiqueta ni se desplegó. La iteración sigue `En revisión`.
