# Iteración 08-05 · Compilación local de Tailwind con pnpm

- **Estado:** **Terminada** (2026-12-23). ~~**En revisión** (parte B).~~ ~~**En curso.**~~ **Parte A** desplegada como `v8.4-tailwind-local` y verificada en producción el 2026-12-22 ([cierre](../../99_bitacora/epica-08-frontend/bitacora-08-05-cierre.md), [evidencia](evidencia-08-frontend/evidencia-08-05.md)); ~~**parte B pendiente**~~ **parte B** implementada el 2026-12-23 (pasos 23 a 25) ~~y sin desplegar, así que la iteración no está `Terminada`~~, desplegada como `v8.5-contraste-amarillo` y verificada en producción ese día ([evidencia](evidencia-08-frontend/evidencia-08-05.md), parte B). ~~**En revisión** (parte A: pasos 3 a 21 hechos; sigue el 22, del desarrollador).~~ ([bitácora de ejecución](../../99_bitacora/epica-08-frontend/bitacora-08-05-ejecucion.md)). El desarrollador aprobó el inicio, dio la consulta previa (instalar las tres dependencias y crear o editar los archivos de configuración) y resolvió D1 a D10 [dicho]; ver «Decisiones». ~~**Pendiente** (redactada el 2026-12-22; solo documentos, sin ejecutar, sin instalar ni compilar nada).~~
- **Épica:** 08 · Frontend ([definición](definicion-epica-08.md), alcance 5). Es la **quinta** iteración de la épica; la 08-01 a la 08-04 están `Terminadas`.
- **Fase del plan:** subfase 5.4 (antes 05-04; `plan-de-trabajo.md`, «Compilación local de estilos»).
- **RDA relacionadas:** RDA-010 (Tailwind v3 compilado en local), RDA-025 (Playwright), RDA-007 (etiqueta antes de desplegar).
- **Hallazgos que cierra:** AUD-02-017 y AUD-02-018, en la **parte B** (ver D8). No cierra AUD-03-005.
- **Clase de migración:** ninguna.
- **Requiere respaldo previo al despliegue:** no. No cambia el esquema ni los datos.
- **Depende de:** 08-04 (`Terminada`, desplegada como `v8.3-plantillas-carpetas`).
- **La esperan:** 08-06 (tipografías e íconos), 08-07 (librerías), 08-08 (política estricta), 08-09 (medición final) y la Épica 15.
- **Etiquetas propuestas:** `v8.4-tailwind-local` (parte A) y `v8.5-contraste-amarillo` (parte B). Partida y retroceso de A: `v8.3-plantillas-carpetas` (D10).
- **Redactada:** 2026-12-22 ([bitácora de redacción](../../99_bitacora/epica-08-frontend/bitacora-08-05-redaccion.md)). **Base de las lecturas:** `main`, commit `4b798bc`, árbol limpio.

## Objetivo

Que el navegador deje de descargar y ejecutar el **compilador** de Tailwind desde `cdn.tailwindcss.com` y reciba en su lugar **un archivo CSS ya compilado**, generado en el computador del desarrollador con pnpm, versionado en el repositorio y servido como cualquier estático, **sin que ninguna pantalla cambie de aspecto** (parte A). Después, en un despliegue aparte, corregir el texto amarillo ilegible en modo claro y el respaldo `cursive` de Bebas Neue (parte B, que sí cambia lo que se ve).

## Qué problema resuelve, con evidencia del proyecto

- `templates/partials/_head.html:16` carga el compilador en **todas** las pantallas, incluido el acceso [verificado en documentos].
- En la línea base de la 08-01, Tailwind fue el recurso **más pesado descomprimido**: 510,0 KB (146,5 KB transferidos), en 2 peticiones a un servidor externo (una redirección 302 y el script) (`iteracion-08-01-medicion-inicial-del-navegador.md:729` y `:734`) [verificado en documentos].
- El primer contenido pintado llegó **después** de Tailwind (hipótesis H4 de la 08-01): la página espera al compilador [verificado en documentos].
- El CSS se vuelve a generar **en el navegador, en cada carga** [consola: el script descargado hoy observa el documento y escribe un `<style>`].
- El CDN decide la versión, no tú: hoy redirige a `3.4.17` (E3). Si mañana redirige a otra, las pantallas cambian sin que haya un commit [inferido].

## Cómo se lee este documento

- **[verificado en documentos]:** lo leí en un archivo del repositorio; cito ruta y línea.
- **[consola]:** lo comprobé el 2026-12-22 con un comando o un script de solo lectura (guardados en mi carpeta temporal, fuera del repositorio).
- **[derivado]:** cálculo o deducción directa sobre algo verificado.
- **[inferido]:** deducción razonada y **no comprobada**.
- **[dicho]:** lo afirmó el desarrollador.
- **No verificado:** lo digo con esas palabras. No levanté ningún servidor, no usé el navegador, no corrí la suite y no vi producción.

## Conceptos que necesitas

1. **Compilar Tailwind.** Tailwind no es una hoja de estilos fija: es un programa que lee tus archivos, encuentra las clases que usas y escribe solo el CSS de esas clases. El **CDN** hace ese trabajo en el navegador de cada persona, cada vez. La **herramienta de línea de comandos** lo hace una vez, en tu PC, y deja un archivo.
2. **Barrido de contenido (`content`).** La herramienta no entiende Django ni JavaScript: busca **textos** que parezcan clases. Solo encuentra una clase si está escrita **completa**.

   ```text
   Ejemplo que NO es código del proyecto:
   <p class="text-{{ color }}-600">        ← el compilador nunca ve "text-green-600"
   <p class="{% if ok %}text-green-600{% else %}text-red-600{% endif %}">   ← ve las dos
   ```

   Un archivo que no está en la lista `content` no se lee, y sus clases **no existen** en el CSS final. Nada falla: la pantalla solo se ve sin ese estilo.
3. **Cascada y orden.** Cuando dos reglas tienen la misma fuerza (especificidad), gana la que está **más abajo** en el documento. El CDN agrega su `<style>` **al final del `<head>`** [consola]; un `<link>` queda donde lo escribas.

   ```text
   Ejemplo que NO es código del proyecto:
   <style> .icono { display: inline-block } </style>
   <style> .hidden { display: none } </style>   ← gana: el elemento queda oculto
   (si inviertes el orden, el elemento se ve)
   ```

4. **Modo oscuro por clase.** `darkMode: "class"` significa que las variantes `dark:` se activan cuando `<html>` tiene la clase `dark`. La pone o la quita `index.js`, no Tailwind. Compilar no cambia esa lógica.
5. **Plugins.** `forms` da un estilo base a campos y agrega clases como `form-select`; `typography` agrega `prose`, que da formato a texto largo sin clases propias. El CDN los pide con `?plugins=forms,typography`; en local se declaran en la configuración.
6. **Versiones exactas y archivo de bloqueo.** `package.json` dice qué pides (`"tailwindcss": "3.4.17"`, sin `^`); `pnpm-lock.yaml` fija además cada dependencia indirecta con su huella de integridad.
7. **Estáticos y `collectstatic`.** En producción, PythonAnywhere sirve `staticfiles/`, no `static/`. `collectstatic` copia de uno a otro. Si no lo corres, el servidor sigue entregando el archivo viejo (o ninguno).
8. **Caché del navegador.** El navegador puede guardar un archivo y no volver a pedirlo. Si cambia el contenido pero no la dirección, alguien puede ver HTML nuevo con CSS viejo. Se evita cambiando la dirección cuando cambia el contenido ~~(`tailwind.css?v=1a2b3c`, ejemplo que no es código del proyecto)~~. Con D5 = B cambia el **nombre** del archivo:

   ```text
   Ejemplo que NO es código del proyecto:
   css/index.css  →  /static/css/index.3f9c1a2b4d5e.css
   ```

9. **Manifiesto (`ManifestStaticFilesStorage`).** Al correr `collectstatic`, Django copia cada archivo también con una **huella** de su contenido en el nombre y anota la correspondencia en `staticfiles.json`. `{% static %}` busca ahí el nombre. Tres consecuencias: (a) cada proceso lee el manifiesto **una sola vez** (`django/contrib/staticfiles/storage.py:470` en Django 6.0.1), así que `collectstatic` va **antes** del Reload; (b) si una plantilla pide un archivo que no está anotado, lanza `ValueError` y la página da **error 500**; (c) con `DEBUG=True` las direcciones salen sin huella.

## Qué pasa hoy (estado verificado)

### E1. El compilador y el tema viven en el parcial del `<head>` [verificado en documentos]

- `templates/partials/_head.html:16`: `<script src="https://cdn.tailwindcss.com?plugins=forms,typography"></script>`.
- `:17-36`: `tailwind.config` con `darkMode: "class"`, los colores `primary` `#FBBF24`, `background-light` `#F9FAFB`, `background-dark` `#0A0A0A`, `card-dark` `#171717` y `border-dark` `#262626`, y las familias `display` (Bebas Neue) y `sans` (Inter).
- `:37-40`: las hojas de Select2 y Summernote (solo la base); `:42`: `css/index.css`.
- Lo incluyen `templates/base.html:8` (con las librerías) y `templates/registration/login.html:9`. Hay **una sola** configuración desde la 08-03.

### E2. Node en el proyecto [verificado en documentos]

`package.json` tiene `packageManager: "pnpm@12.23.0"` y una dependencia de desarrollo, `@playwright/mcp` 0.0.86; no tiene `scripts`. No existen `tailwind.config.js`, `postcss.config.js` ni `pnpm-workspace.yaml`. `.gitignore` ya ignora `node_modules/` y `staticfiles/`; no ignora nada dentro de `static/`.

### E3. Versiones [consola, 2026-12-22]

| Paquete | La que sirve hoy el CDN | La más nueva de la misma línea en npm |
| :------ | :---------------------- | :------------------------------------ |
| `tailwindcss` | **3.4.17** (publicada el 2024-12-17) | 3.4.19 (`v3-lts`; 2025-12-10). La `latest` es 4.3.5 |
| `@tailwindcss/forms` | **0.5.10** (2025-01-07) | 0.5.11 (2025-12-17) |
| `@tailwindcss/typography` | **0.5.16** (2025-01-07) | 0.5.20 (2026-06-08) |

- La dirección del CDN respondió `302` hacia `/3.4.17?plugins=forms@0.5.10,typography@0.5.16`, con `Cache-Control: max-age=14400`.
- Ninguno de los tres paquetes declara scripts que se ejecuten al instalar. **No verificado** en sus dependencias indirectas.
- `tailwindcss` 3.4.17 pide Node 14 o superior. Su línea de comandos es `lib/cli.js` y ya trae autoprefixer y el minificador (`cssnano`): no hace falta declarar nada más.

### E4. El orden de la cascada cambia, y en el acceso rompe algo [verificado en documentos y consola]

- El CDN procesa las clases **que están en el documento** (también las que ponen Select2, Summernote o `index.js`) y agrega su `<style>` al final del `<head>`.
- **`login.html:11-26` tiene un `<style>` propio después del parcial**, con `.material-icons-round { display: inline-block; font-size: 24px; … }`. Hoy el CSS del CDN queda **después** y le gana.
- Si el CSS compilado se enlaza dentro de `_head.html`, ese `<style>` quedará **después** y ganará él: `text-2xl` (`:49`, `:59`), `text-lg` (`:79`, `:93`, `:106`, `:107`) y `text-base` (`:123`) dejarían de cambiar el tamaño del ícono, y `hidden` (`:107`, el ícono «procesando») **dejaría de ocultarlo** [derivado de la cascada; se comprueba en la captura del paso 17].
- `base.html` no tiene ese caso. El otro `<style>` con Tailwind cerca, `trabajo_semanal/trabajo_semanal.html:7-12`, está en el cuerpo y ya queda después hoy. `pdf/cotizacion_pdf.html` no usa Tailwind (WeasyPrint).
- ~~El orden exacto de los `<style>` que hoy agregan el CDN y SweetAlert2 **no está verificado**: se anota en el paso 3.~~ **[verificado el 2026-12-22 en el navegador, 8001]** En las pantallas con librerías: enlaces de Select2 y Summernote, `index.css`, `<style>` del CDN y, **al final**, `<style>` de SweetAlert2. En el acceso: `index.css`, el `<style>` propio y el del CDN. Con el enlace de `tailwind.css` después de `index.css`, SweetAlert2 sigue quedando después.

### E5. Clases que no están en una plantilla [verificado en documentos]

| Archivo | Qué tiene |
| :------ | :-------- |
| `pedidos/base_datos.py:298-305` y `:325` | Clases completas de los niveles del disco (`bg-green-50 … dark:text-green-300`, `fill-green-600`, amarillo, rojo, `fill-slate-500`). Se usan en `base_de_datos/estadisticas_bd.html:26` y `:48` |
| `pedidos/forms.py:97-256` | `form-control`, `form-select`, `select2`, `summernote-editor` en los atributos de los campos (`form-select` es del plugin `forms`) |
| `static/js/index.js` | Clases completas al alternar el menú, el tema, las filas de ítems y los avisos |
| `base_de_datos/restaurar_bd.html:67-100` | `customClass` de SweetAlert2, en un `<script>` de la plantilla |

**Clases armadas por partes: no encontré ninguna** en `templates/`, `pedidos/templates/` ni `static/js/` (busqué prefijos de color pegados a `{{`, `{%` o `${`). Los dos casos en que una clase llega desde una variable son los de `estadisticas_bd.html`, y salen de `base_datos.py`. Hay clases pegadas a una etiqueta de plantilla (`{% endif %}clase`) en `estadisticas_bd`, `cotizacion_detail`, `estadisticas_pedidos`, `pedido_form` y `pedido_list`: se comprueban en la comparación del paso 19 [inferido: la herramienta las reconoce].

### E6. Uso de los plugins [verificado en documentos]

`prose prose-sm dark:prose-invert` en `cotizaciones/cotizacion_detail.html:154`, `pedidos/pedido_detail.html:122` y `productos/producto_detail.html:52`. `form-select` en `pedidos/forms.py`.

### E7. Amarillo sobre claro (AUD-02-017) [consola]

- `text-primary` sin prefijo aparece **53 veces en 24 archivos** (41 en `pedidos/templates/`, 7 en `index.js` y 5 en `templates/`). La auditoría dice 46: la cifra quedó vieja. Además: `group-hover:text-primary` 13, `hover:text-primary` 6 y `dark:text-primary` 2.
- `index.js:768` y `:778` usan `text-primary` para marcar el elemento activo del menú.
- No encontré ninguna línea con fondo oscuro y `text-primary` juntos; **no revisé los elementos padre**.

### E8. `cursive` (AUD-02-018) [verificado en documentos]

`static/css/index.css:9`: `.display-font { font-family: 'Bebas Neue', cursive; }`. La usan `_nav.html`, `login.html` y `trabajo_semanal.html`. `DESIGN.md:69` pide `sans-serif`.

### E9. Estáticos [verificado en documentos]

`PedidosApp/settings.py:251-253`: `STATIC_URL`, `STATICFILES_DIRS = [BASE_DIR / "static"]` y `STATIC_ROOT`. No hay `STORAGES`: los archivos se publican **con su nombre, sin huella**. ~~**No verificado:** qué cabeceras de caché envía PythonAnywhere para `/static/`.~~

**Cabeceras medidas el 2026-12-22 en `/static/css/index.css` de producción** [consola, pegada por el desarrollador]: **sin `Cache-Control`, `Expires` ni `ETag`; con `Last-Modified`**. Sin instrucciones de caché, el navegador decide por su cuenta cuánto guardar el archivo [inferido], así que la dirección debe cambiar cuando cambia el contenido.

**Disco medido en local** (2026-12-22, `collectstatic` a carpetas temporales) [consola]:

| Almacenamiento | Archivos | Bytes |
| :------------- | -------: | ----: |
| El de hoy | 133 | 1.482.449 |
| Con manifiesto | 267 (133 originales, 133 copias con huella y `staticfiles.json`, de 10.744 bytes) | 2.976.255 |

Suma **1.493.806 bytes (1,42 MiB)**, el 0,28 % de los 512 MiB de la cuota [derivado]. Repetir `collectstatic` sin cambios no agrega archivos. **Cada vez que un archivo cambia queda además su copia anterior** (una por versión) hasta que alguien limpie `staticfiles/`.

### E10. Pruebas que hoy exigen el CDN [verificado en documentos]

- `pedidos/tests/test_parciales.py:47-58` (`HEAD_BASE`, `HEAD_ACCESO`) y `:154-159` (la configuración debe ir después del compilador).
- `pedidos/tests/test_plantillas_y_estaticos.py:49` (`MINIMO_STATIC = 4`), `:273` (G8: la configuración aparece una vez, en `_head.html`) y `:278` (G9).
- `test_csp.py` y `test_script_resumir_medicion.py` nombran el CDN como texto de la política o como dato de ejemplo: **no cambian**.

## Cómo queda

```text
tailwind.config.js               nuevo: el tema que hoy está en _head.html, con la lista content
frontend/entrada.css             nuevo: las tres líneas @tailwind (fuera de static/, no se publica)
static/css/tailwind.css          nuevo: generado, minificado y versionado; no se edita a mano
scripts/compilar_css.py          nuevo: compila y deja la huella de las fuentes
templates/partials/_head.html    sin el script ni la configuración; enlaza tailwind.css después de index.css
templates/registration/login.html  su <style> pasa antes del parcial
PedidosApp/settings.py           STORAGES con manifiesto, solo si SEGURIDAD_PRODUCCION es True (D5 = B)
```

(Las ubicaciones se deciden en D2.)

## Alcance

**Parte A · Compilar sin cambiar lo que se ve** (un despliegue, `v8.4`):

1. Instalar los tres paquetes con versión exacta.
2. Trasladar el tema y el modo oscuro a `tailwind.config.js`.
3. Compilar y versionar `static/css/tailwind.css`.
4. Quitar el compilador del `<head>` y conservar el orden de la cascada.
5. Protegerse de un CSS desactualizado (prueba, lista de despliegue y caché: nombres con huella en producción, D5 = B).
6. Comprobar que se ve igual y comparar peso y carga.

**Parte B · Accesibilidad** (otro despliegue, `v8.5`, después del día 0 de A): AUD-02-017 y AUD-02-018.

## Fuera de alcance

- Tailwind v4 (exige una RDA que reemplace la RDA-010).
- Tipografías, íconos y librerías desde CDN (08-06 y 08-07) y la política estricta (08-08).
- Mover la decisión del tema a un script en el `<head>` (posible parpadeo, riesgo 6): se anota como propuesta.
- Los demás amarillos (`text-yellow-*`), el foco de los campos en modo oscuro y cualquier rediseño (Épica 15).
- El cotizador (10-03) e ITM-05.

## Quién hace qué

| Tarea | Quién | Por qué |
| :---- | :---- | :------ |
| Instalar paquetes, compilar, ~~comparar capturas,~~ commit, etiqueta, despliegue y evidencia | **Desarrollador** | `AGENTS.md`, sección 6: las dependencias exigen consulta y el agente no ejecuta `node` ni `pnpm exec`. Un script que llame a `node` tampoco lo puede correr el agente: sería hacer lo mismo por otro camino |
| Quitar `cdn.tailwindcss.com` de `.claude/mcp/playwright.config.json` | **Desarrollador** | `.claude/` no la editan los agentes |
| Editar `AGENTS.md`, `DESIGN.md` y `README.md` | **Desarrollador** | Documentos protegidos (textos propuestos abajo) |
| Pruebas, plantillas, configuración (con consulta previa), script, capturas con Playwright, comparación de capturas (Python, sin `node`; corrección del 2026-12-22), `despliegue.md`, `pruebas.md` y bitácoras | **Agente** | Sin `node`: escribe los archivos y corre la suite |

Consecuencia práctica: cuando el agente agregue o quite una clase, **la suite quedará en rojo hasta que tú compiles**. Es intencional.

## Decisiones (`PENDIENTE_DESARROLLADOR`)

~~Ninguna está tomada.~~ La primera opción de cada una es la recomendada. **Resueltas todas el 2026-12-22** [dicho]; el análisis queda como se redactó:

| Decisión | Elegida |
| :------- | :------ |
| D1, D2, D3, D4, D6, D7 y D10 | **A** (la recomendada) |
| D5 · caché del navegador | **B**, `ManifestStaticFilesStorage` (**no** la recomendada). Con una condición del desarrollador: solo con `SEGURIDAD_PRODUCCION=True`, para que local y las pruebas sigan igual |
| D8 · AUD-02-017 y AUD-02-018 | **A**: parte B con su propio despliegue |
| D9 · color y forma | **A**, `#854D0E` en el color de texto `primary` |

**Comprobación de que D5 = B se sostiene (2026-12-22):**

- El servidor define `SEGURIDAD_PRODUCCION=True` en su `.env` y sin ella no arranca con el dominio de producción (`settings.py:56-64`) [verificado en documentos].
- Ese `.env` lo carga `settings.py:25`, así que la consola donde se corre `collectstatic` y la web app leen **la misma** variable [derivado; el archivo WSGI del servidor no define otras, `archivo-wsgi-servidor.md:51`]. Si la consola no la viera, `collectstatic` no escribiría el manifiesto y la web app daría 500.
- La suite corre con la variable apagada (`test_seguridad_produccion.py:105-107`): local y pruebas no cambian.
- `STORAGES` reemplaza **entero** el valor por defecto de Django: hay que declarar `default` además de `staticfiles`.
- Las hojas propias no usan `url()` ni `sourceMappingURL`; `collectstatic` con manifiesto terminó bien en local («133 post-processed») [consola].

### D1 · Versiones

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** las que sirve el CDN: `3.4.17`, `0.5.10`, `0.5.16` | Paridad: cualquier diferencia visual es un error nuestro, no de la versión | No trae las correcciones posteriores |
| B: `3.4.19`, `0.5.11`, `0.5.20` | Más al día | Mezcla dos cambios; una diferencia no se sabría atribuir |
| C: Tailwind 4 | Línea actual | Contradice RDA-010; cambia configuración y clases |

Con A, subir de versión es una tarea aparte, después, con la misma comparación.

### D2 · Dónde viven la configuración y el CSS compilado

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** `tailwind.config.js` en la raíz, entrada en `frontend/entrada.css`, salida en `static/css/tailwind.css` | La herramienta encuentra la configuración sola; `collectstatic` publica solo el resultado | Un archivo y una carpeta nuevos en la raíz |
| B: todo dentro de `frontend/` (configuración incluida) | Raíz más limpia | Hay que pasar `-c` y cuidar las rutas relativas |
| C: entrada y salida en `static/css/` | Sin carpeta nueva | Se publica también el archivo fuente, que no sirve al navegador |

### D3 · Quién compila y cuándo

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** tú, con `python scripts/compilar_css.py`, antes de correr la suite y de cada commit que toque plantillas, JavaScript, `forms.py`, `base_datos.py` o la configuración. La prueba de la huella lo exige | No cambia permisos; no depende de que te acuerdes | La revisión con Playwright de un cambio de clases necesita que compiles primero |
| B: el agente compila | Menos interrupciones | Exige cambiar `AGENTS.md` y `.claude/`; el agente ejecutaría `node` |
| C: un gancho de Git que compile antes del commit | Automático | Los ganchos no se versionan; hay que instalarlos en cada equipo y fallan en silencio si faltan |

Compilar en el servidor no es opción: PythonAnywhere no usa Node (RDA-010). La opción A **no agrega `scripts` a `package.json`**: el comando es de Python y `pruebas.md:257` sigue siendo cierto. Si prefieres `pnpm run css:compilar`, se agrega el alias y se corrige esa línea.

### D4 · Qué archivos `.py` entran al barrido

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** solo `pedidos/base_datos.py` y `pedidos/forms.py`, más una guardia que falle si otro `.py` (fuera de pruebas y migraciones) trae clases de color | Solo recompilas cuando cambia algo que puede tener clases | La guardia reconoce patrones, no todo |
| B: `pedidos/**/*.py` | Nada se escapa | Cualquier cambio de backend obliga a recompilar y entran palabras sueltas como clases |
| C: sacar las clases de Python | El barrido queda simple | Es una refactorización aparte |

### D5 · Caché del navegador

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** una etiqueta de plantilla que agregue `?v=<huella>` al enlace de `tailwind.css` y de `index.css`, leyendo el archivo **que se sirve** (`STATIC_ROOT`; con `DEBUG`, el de `static/`) | Sin cambiar `settings.py`; la dirección cambia sola | Código nuevo; hay que ajustar `HEAD_BASE`; no puede fallar nunca (si no lee el archivo, enlaza sin `?v`) |
| B: `ManifestStaticFilesStorage` de Django | Solución estándar, cubre todos los estáticos | Cambia `settings.py`; las pruebas con `DEBUG=False` necesitan el manifiesto; si olvidas `collectstatic`, error 500 |
| C: la versión en el nombre (`tailwind-84.css`) | Muy simple | Depende de acordarse y deja archivos viejos |
| D: nada | Sin código | Alguien puede ver estilos viejos tras un despliegue |

El paso 1 (cabeceras reales de producción) puede cambiar esta decisión.

### D6 · Cómo se comprueba que se ve igual

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** antes y después, volcar los estilos calculados de cada elemento y los selectores que genera el CDN; un script compara | Detecta un píxel o una clase ausente, también en lo que no salta a la vista | Más trabajo la primera vez; solo prueba Edge (Chromium) |
| B: capturas lado a lado | Simple | El ojo no ve un borde o un estado `hover` perdido |
| C: revisión manual | Nada que escribir | No hay evidencia repetible |

### D7 · Cómo se mide peso y carga

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** peticiones y pesos contra la línea base de la 08-01; tiempos midiendo «antes» y «después» **en la misma sesión** para «Nuevo pedido» y el listado | Compara lo firme con lo firme y los tiempos sin cambiar de régimen | Dos pantallas, no las cinco |
| B: repetir el método completo de la 08-01 antes y después | Comparación total | Es la mitad de la 08-09 hecha por adelantado |
| C: solo pesos | Rápido | No dice si se ve antes |

Los tiempos de la 08-01 difieren entre 1,46 y 2,28 veces según el régimen del equipo: no se comparan entre sesiones distintas. Esta decisión también responde lo que la 08-01 dejó abierto para la 08-09 solo en lo que toca a esta iteración.

### D8 · AUD-02-017 y AUD-02-018: ¿aquí o aparte?

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** en esta iteración, como **parte B con su propio despliegue** (precedente: la 07-02 desplegó un bloque aparte como `v7.3`) | La parte A se puede exigir «idéntica»; cumple «un despliegue, un propósito» y la definición | Dos despliegues y dos días 0 |
| B: todo en un despliegue, como sugiere la definición | Un solo día 0 | La comparación de A mezcla diferencias buscadas y errores |
| C: llevarlas a otra iteración (por ejemplo 15-01) | Iteración más corta | Hay que corregir la definición; la 15 las da por hechas aquí (nota del 2026-12-15) |

### D9 · Color y forma de aplicar AUD-02-017

Color para texto `primary` sobre fondos claros [consola, contraste calculado]:

| Color | Blanco | `#F9FAFB` | `slate-100` | Nota |
| :---- | :----: | :-------: | :---------: | :--- |
| **`#854D0E` (recomendado)** | 6,85 | 6,56 | 6,25 | Es el aprobado en las referencias de la Épica 15 |
| `#B45309` | 5,02 | 4,81 | 4,58 | Cumple, con poco margen; más anaranjado |
| `#A16207` | 4,92 | 4,71 | **4,49** | No cumple sobre `slate-100` |
| `#FBBF24` (hoy) | 1,67 | 1,60 | 1,52 | No cumple |

Forma de aplicarlo:

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** el **color de texto** `primary` sale de una variable CSS: `#854D0E` en claro y `#FBBF24` con `.dark` | No edita las 53 apariciones ni `index.js`; `bg-primary` sigue amarillo | Hay que buscar textos amarillos sobre fondos oscuros en modo claro, que quedarían oscuros sobre oscuro |
| B: cambiar cada aparición a `text-… dark:text-primary` | Explícito | Muchas ediciones; toca el contrato del menú activo |
| C: un color nuevo (`acento`) | Nombre claro | Igual de invasivo que B |

### D10 · Etiquetas y despliegue

| Opción | Pros | Contras |
| :----- | :--- | :------ |
| **A (recomendada):** `v8.4-tailwind-local` (retroceso `v8.3-plantillas-carpetas`) y luego `v8.5-contraste-amarillo` (retroceso `v8.4`) | Cada cambio se deshace solo | Dos etiquetas |
| B: una sola etiqueta `v8.4-tailwind-local` con todo | Menos pasos | Retroceder el color obliga a volver al CDN |

## Supuestos (míos; confírmalos o corrígelos)

- **S1.** La parte A no cambia ninguna clase de ninguna plantilla.
- **S2.** La lista blanca de Playwright se ajusta después de la captura del «antes».
- **S3.** No se agrega `cssnano`, `autoprefixer` ni `postcss` como dependencias directas.
- **S4.** `static/css/tailwind.css` se guarda con fin de línea LF (`.gitattributes`).
- ~~**S5.** `index.js` no necesita `?v=` en esta iteración (propuesta aparte).~~ Sin efecto con D5 = B: el manifiesto cubre todos los estáticos, `index.js` incluido.

## Pasos

### Bloque 0 · Antes de empezar (desarrollador)

1. Aprueba el inicio, resuelve D1 a D10 y da la consulta previa para: instalar las tres dependencias y editar o crear los archivos de configuración. Además, mira las cabeceras actuales de producción (solo lectura):

   ```powershell
   curl.exe -sI https://manzagrafica.pythonanywhere.com/static/css/index.css
   ```

   Anota `Cache-Control`, `Expires`, `Last-Modified`, `ETag` y `Content-Encoding`.
2. ~~Comprueba que la etiqueta de partida existe y que~~ La etiqueta `v8.3-plantillas-carpetas` ya existe [dicho, 2026-12-22]. Comprueba que no hay cambios sueltos:

   ```powershell
   git status --short
   ```

   ~~`git tag --list 'v8.3*'`~~

### Bloque 1 · Foto del «antes», con el CDN todavía puesto (agente)

3. Suite en verde y conteo anotado (último conocido: 1.230 `OK`, 2 omitidas).
4. Levanta el servidor de pruebas (8001). Crea una cotización inventada (la base tiene 0).
5. Por pantalla, a 360 × 800 y 1280 × 800, en claro y oscuro, guarda dentro de `.playwright-mcp/`: estilos calculados de cada elemento (`browser_evaluate`, solo lectura), los selectores del `<style>` del CDN y el orden de los hijos de `<head>`. **Pantallas:** acceso; listado, detalle, nuevo, editar y duplicar pedido; clientes (listado y formulario); productos (listado y detalle); cotizaciones (listado, nueva y detalle); pagos (listado y formulario); las dos de estadísticas; Trabajo Semanal; y «Estadísticas de la base de datos» con el superusuario temporal (`pruebas.md`, 11.9). El panel, solo si lo autorizas cuando pregunte el hook.
6. Con las ventanas abiertas: Select2, Summernote, un SweetAlert2 (sin confirmar) y el modal de alerta. (2026-12-22: el SweetAlert2 **no se capturó**; solo aparece en «Restaurar BD» después de elegir un archivo, y el agente no puede subir archivos. Lo mira el desarrollador en el paso 20.)
7. Mide peticiones y pesos, y los tiempos según D7.

### Bloque 2 · Pruebas en rojo (agente)

8. Escribe las guardias G15 a G22 (tabla más abajo) antes de tocar plantillas.
9. Corre la suite y anota qué falla y por qué. Deben fallar G15 a G20 y G22; G21 nace en verde y se prueba con una mutación.

### Bloque 3 · Dependencias (desarrollador, PowerShell 7, en la raíz del proyecto)

10. Revisa el punto de partida:

    ```powershell
    git status --short
    node --version
    pnpm --version
    ```

    `pnpm` debe decir `12.23.0`. Tailwind 3.4.17 pide Node 14 o superior; la versión mínima que pide `pnpm` 12 no la verifiqué: si hoy funciona para Playwright, sirve [inferido].
11. Instala con versión exacta (las comillas van a propósito):

    ```powershell
    pnpm add --save-dev --save-exact 'tailwindcss@3.4.17' '@tailwindcss/forms@0.5.10' '@tailwindcss/typography@0.5.16'
    ```

12. Comprueba:

    ```powershell
    pnpm list --depth 0
    Select-String -Path package.json -Pattern 'tailwind'
    git status --short
    ```

    Esperado: las tres versiones sin `^` ni `~`, ~~y solo `package.json` y `pnpm-lock.yaml` cambiados~~ y que `package.json` y `pnpm-lock.yaml` aparezcan cambiados **además** de lo que ya dejaron los pasos anteriores sin commit (las pruebas de los pasos 8 y 9 y, si no los confirmaste, los documentos). Este paso no debe tocar ningún otro archivo. **Detente y avisa** si aparece `pnpm-workspace.yaml` o un aviso de scripts de instalación ignorados.

### Bloque 4 · Configuración y compilación

13. (Agente) `tailwind.config.js`, con el tema **copiado tal cual**:

    ```js
    module.exports = {
      darkMode: 'class',
      content: [
        './templates/**/*.html',
        './pedidos/templates/**/*.html',
        './static/js/**/*.js',
        './pedidos/base_datos.py',
        './pedidos/forms.py',
      ],
      theme: {
        extend: {
          colors: {
            primary: '#FBBF24',
            'background-light': '#F9FAFB',
            'background-dark': '#0A0A0A',
            'card-dark': '#171717',
            'border-dark': '#262626',
          },
          fontFamily: {
            display: ['Bebas Neue', 'sans-serif'],
            sans: ['Inter', 'sans-serif'],
          },
        },
      },
      plugins: [require('@tailwindcss/forms'), require('@tailwindcss/typography')],
    };
    ```

    Y `frontend/entrada.css` con `@tailwind base;`, `@tailwind components;` y `@tailwind utilities;`. En `.gitattributes`, `static/css/tailwind.css text eol=lf`. `.gitignore` no cambia.
14. (Agente) `scripts/compilar_css.py`, solo con la biblioteca estándar:
    - ejecuta `node node_modules/tailwindcss/lib/cli.js -c tailwind.config.js -i frontend/entrada.css -o static/css/tailwind.css --minify`;
    - **solo si terminó bien**, agrega al final `/*! huella-fuentes: <sha256> */`;
    - la huella cubre los archivos de `content`, `tailwind.config.js`, `frontend/entrada.css` y `package.json`, ordenados y con `CRLF` normalizado a `LF`;
    - con `--observar` compila en continuo, sin huella (lo que deja no se versiona).
    - (2026-12-22) expone `huella_de_fuentes(raiz)`, que devuelve el sha256 en hexadecimal: **G17 la importa** desde este archivo, así la regla vive en un solo lugar.
15. (Agente) **Antes de tocar `_head.html`**, vuelve a medir los tiempos de «antes» en la misma sesión en que medirá el «después» (D7; los del primer tramo son solo de referencia). Plantillas: en `_head.html`, quita las líneas 16 a 36 y enlaza `css/tailwind.css` **después** de `css/index.css`, con `{% static %}` como los demás. En `login.html`, sube el `<style>` para que quede **antes** del `include`. ~~Con D5 = A, escribe la etiqueta en `pedidos/templatetags/`.~~ Ajusta `HEAD_BASE`, `HEAD_ACCESO`, la prueba de `test_parciales.py:154`, G8, G9 y `MINIMO_STATIC` (pasa a 5).

15 bis. (Agente, D5 = B) En `PedidosApp/settings.py`, después de `STATIC_ROOT`:

    ```python
    if SEGURIDAD_PRODUCCION:
        STORAGES = {
            'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
            'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.ManifestStaticFilesStorage'},
        }
    ```

    Sin la variable no se define nada y Django usa el almacenamiento de siempre.

    **Ejecutados 13, 14, 15 y 15 bis el 2026-12-22** (detalle en la bitácora, «Segundo tramo»). Agregados a lo redactado: el script detiene la compilación si una ruta de `content` no encuentra archivos y no duplica la huella (la herramienta no reescribe una salida idéntica, `lib/cli/build/utils.js`); tiene sus propias pruebas (`test_script_compilar_css.py`); y G17 comprueba además los tres colores del tema en la hoja compilada. **Hasta compilar quedan en rojo G1, G17 y G22** (las tres esperan `static/css/tailwind.css`), y las pantallas locales se ven sin estilos.
16. (Desarrollador) Compila y revisa:

    ```powershell
    python scripts/compilar_css.py
    python manage.py test pedidos
    ```

17. (Desarrollador) Quita `https://cdn.tailwindcss.com` de `allowedOrigins` en `.claude/mcp/playwright.config.json` y reconecta el servidor `playwright` (`/mcp`) o reinicia la sesión. Desde aquí, si algo pide el CDN, el navegador lo bloquea.

### Bloque 5 · Comparar (agente captura, desarrollador ejecuta el script)

18. (Agente) Repite los pasos 4 a 7.
19. ~~(Desarrollador)~~ (Agente; corrección del 2026-12-22: es Python, sin `node`) `python scripts/diagnostico/comparar_estilos.py` sobre las capturas. Si las reglas de permisos bloquean el comando, se detiene y lo ejecuta el desarrollador: no se busca otro camino. El script (lo escribe el agente) informa: (a) selectores del CDN que **no** están en `tailwind.css`, comparados uno a uno y normalizados por el navegador, porque el minificador une reglas; (b) propiedades calculadas distintas por elemento. **Esperado en la parte A: ninguna diferencia.** Cada diferencia se explica o se corrige.
20. (Desarrollador) Mira con tus datos reales (réplica, puerto 8000) las pantallas de la lista y el PDF de una cotización.

### Bloque 6 · Cierre de la parte A

21. (Agente) `check`, `makemigrations --check --dry-run`, `despliegue.md`, `pruebas.md` y bitácora de ejecución. Estado `En revisión`.
22. (Desarrollador) `python manage.py check --deploy` con `DEBUG=False`, textos de documentos protegidos, commit, etiqueta `v8.4-tailwind-local`, despliegue y evidencia.

### Bloque 7 · Parte B (solo con el día 0 de A conforme)

23. (Agente) Prueba en rojo G23 (no queda `cursive` en `index.css`; `tailwind.css` define el color de texto claro y oscuro).
24. (Agente) Con D9 = A, en `tailwind.config.js` agrega `textColor: { primary: 'rgb(var(--texto-primary) / <alpha-value>)' }` dentro de `extend`, y en `frontend/entrada.css` define `--texto-primary: 133 77 14` en `:root` y `251 191 36` en `.dark`. En `index.css:9`, `cursive` pasa a `sans-serif`.
25. (Desarrollador) Compila. (Agente) Revisa que las **únicas** diferencias sean el color del texto `primary` en modo claro, y busca con `browser_evaluate` textos con contraste menor que 4,5:1.
26. Cierre, commit, etiqueta `v8.5-contraste-amarillo`, despliegue y evidencia.

## Cambios en `despliegue.md` y `pruebas.md` (los hace el agente al ejecutar)

- **`despliegue.md`, sección 2, punto 6** (`:99`), texto propuesto:

  > | 6 | Estilos compilados | PC | `python scripts/compilar_css.py`; luego `python manage.py test pedidos` en verde (falla si el CSS quedó desactualizado) y `git status --short` sin `static/css/tailwind.css` pendiente. |

- **Sección 3.28** (`v8.4`) y **3.29** (`v8.5`), con los comandos de «Despliegue».
- **Sección 3.5** (D5 = B): desde la `v8.4`, `collectstatic` es obligatorio antes del Reload **siempre que cambie cualquier estático**, y también la primera vez aunque `git diff` no muestre cambios en `static/`: sin el manifiesto, **todas** las páginas dan error 500.
- **`pruebas.md`** `:394` y `:404`: «cinco CDN» pasa a cuatro.

## Textos propuestos para documentos protegidos (los editas tú)

**1. `AGENTS.md`, sección 4, «Herramientas de Node» (línea 48).**

- Actual: «… Hoy `package.json` tiene una sola dependencia de desarrollo, `@playwright/mcp` (RDA-025); la 08-05 agrega Tailwind. Node no se usa en PythonAnywhere.»
- Propuesto: «… `package.json` tiene `@playwright/mcp` (RDA-025) y Tailwind CSS v3 con sus plugins `forms` y `typography` (RDA-010), con los que se compila `static/css/tailwind.css`. El archivo compilado se versiona y no se edita a mano. Node no se usa en PythonAnywhere.»
- Si no se cambia: un agente creería que Tailwind aún no está instalado.

**2. `AGENTS.md`, sección 5, dentro del bloque de comandos.**

- Propuesto (se agrega):

  ```bash
  # Compilar los estilos (lo ejecuta el desarrollador; usa node). Obligatorio antes de la suite
  # y del commit si cambiaron plantillas, static/js, forms.py, base_datos.py o la configuración
  python scripts/compilar_css.py
  ```

**3. `AGENTS.md`, sección 6, viñeta «Instalar, actualizar o configurar Playwright, ejecutar `node`…».**

- Propuesto (se agrega al final): «… ni ejecutar `scripts/compilar_css.py`, que llama a `node`.»
- Si no se cambia: la regla queda implícita.

**4. `README.md`, sección 5 (línea 73).**

- Actual: «Para recompilar los estilos, Node.js con pnpm.»
- Propuesto: «Para recompilar los estilos, Node.js con pnpm: `pnpm install` y luego `python scripts/compilar_css.py`.»
- También, en el árbol de la sección 4: `frontend/` (entrada de Tailwind) y `tailwind.config.js` (tema).

**5. `DESIGN.md`, sección 9 (línea 149).**

- Actual: «Los tokens de color y las familias tipográficas viven en un único archivo de configuración de Tailwind CSS v3, compilado localmente con pnpm. El CSS compilado se sirve como archivo estático junto a `index.css`. …»
- Propuesto: «Los tokens de color y las familias tipográficas viven en `tailwind.config.js` (Tailwind CSS v3, compilado localmente con pnpm). El resultado es `static/css/tailwind.css`, que se enlaza **después** de `index.css` y de las hojas de las librerías y no se edita a mano. Ninguna plantilla define su propia configuración, carga el compilador ni pone un `<style>` en el `<head>` después de él.»

**6. `DESIGN.md`, sección 2 (línea 60), solo parte B.**

- Actual: «El color de reemplazo para texto amarillo en modo claro es `PENDIENTE_DESARROLLADOR`.»
- Propuesto: «En modo claro, el texto `primary` usa `#854D0E` (6,85:1 sobre blanco); en modo oscuro, `#FBBF24`. Los fondos `bg-primary` no cambian.» Agregar la fila de contraste en la tabla.

`_planificacion/README.md`: sin cambios.

## Despliegue, día 0, retroceso y evidencia

### Despliegue

Sin migraciones, `pip`, Node en el servidor ni respaldo previo. **Con `collectstatic`.**

```bash
git fetch --tags
git checkout v8.4-tailwind-local
python manage.py collectstatic --noinput
```

y **Reload** en la pestaña Web, los tres seguidos. ~~El orden importa: con `collectstatic` después del Reload, las pantallas quedarían sin estilos. Entre el `checkout` y el Reload el proceso viejo sigue en marcha, y una plantilla que no tenga en memoria se leería nueva y podría no conocer la etiqueta de D5 (error 500) [inferido]: por eso la ventana debe ser corta. En la parte A se espera que `collectstatic` copie un solo archivo [inferido].~~

**Con D5 = B el orden no se negocia:**

- **Sin `collectstatic` antes del Reload, todo da error 500**, incluidos el acceso y la propia página 404 o 500: la excepción (`ValueError: Missing staticfiles manifest entry`) escapa incluso del manejador de errores y se ve la página genérica del servidor [consola, comprobado en local].
- **Si corres `collectstatic` después del Reload, haz otro Reload:** el proceso ya leyó el manifiesto.
- **Antes del Reload, lee la salida:** debe terminar con «… static files copied …, N post-processed» y sin `Traceback`. Si falla a la mitad (por ejemplo, disco lleno), queda el manifiesto anterior o ninguno [derivado del código de Django].
- El proceso viejo, con la configuración anterior, sigue usando los nombres sin huella, que `collectstatic` conserva: la ventana entre el `checkout` y el Reload no da 500 [derivado]. Entre el `checkout` y el `collectstatic`, una plantilla que no tenga en memoria podría pedir un `tailwind.css` que aún no existe (pantalla sin estilos) y un reinicio espontáneo de la web app en ese instante sí daría 500 [inferido]: los comandos van seguidos.
- En la parte A se espera que `collectstatic` copie los archivos nuevos o cambiados y **procese los 134** (los 133 de hoy más `tailwind.css`) [inferido].

### Día 0

1. El acceso, el listado, «Nuevo pedido», un detalle, Estadísticas y «Base de Datos» se ven como antes, en claro y oscuro.
2. En las herramientas del navegador, pestaña Red: `tailwind.css` responde 200 y no hay ninguna petición a `cdn.tailwindcss.com`.
3. Un solo `Starting uWSGI`, sin `TemplateDoesNotExist` ni `TemplateSyntaxError`, y el conteo de `nivel=ERROR` igual antes y después.

### Retroceso

```bash
git checkout v8.3-plantillas-carpetas
python manage.py collectstatic --noinput
```

y Reload. La `v8.3` vuelve a pedir el CDN; el `tailwind.css` que queda en `staticfiles/` no lo usa nadie. Desde la `v8.5` se vuelve a la `v8.4` igual, con `collectstatic` (cambian `index.css` y `tailwind.css`). No hay datos que revertir.

Con D5 = B: la `v8.3` no define `STORAGES`, así que vuelve a servir los nombres sin huella, que siguen en `staticfiles/`; `staticfiles.json` y las copias con huella quedan sin uso (1,42 MiB) y no molestan. En cambio, de la `v8.5` a la `v8.4` el `collectstatic` es **obligatorio** y va antes del Reload: regenera el manifiesto.

### Preguntas de evidencia (sin nombres ni montos)

- **P1.** Salida de `git status --short` en el servidor antes del `checkout`, y horas del `checkout` y del Reload.
- **P2.** La línea final de `collectstatic`, y `du -sh staticfiles` antes y después.
- **P3.** ¿Alguna pantalla del día 0 se ve distinta? ¿Cuál, en qué modo y ancho?
- **P4.** Red del navegador en «Nuevo pedido» con la caché desactivada: cantidad de solicitudes, KB transferidos y tamaño de `tailwind.css`. ¿Alguna petición al CDN?
- **P5.** La dirección que usa la página para `tailwind.css` (debe llevar la huella) y `curl.exe -sI` de esa dirección: `Cache-Control`, `Last-Modified`, `ETag`, `Content-Encoding`.
- **P6.** Del registro de errores: `Starting uWSGI`, `aplicacion_lista` y `nivel=ERROR` antes y después.
- **P7.** Tras borrar las cookies del sitio y volver a entrar, ¿siguen apareciendo las dos cookies `_ga` con dominio de Tailwind (AUD-05-020)?

## Pruebas en rojo antes de cambiar

En `pedidos/tests/test_plantillas_y_estaticos.py` (nombres propuestos):

| Guardia | Qué exige | Hoy |
| :------ | :-------- | :-- |
| G15 | Ninguna plantilla nombra `cdn.tailwindcss.com` ni `tailwind.config` | Roja |
| G16 | `_head.html` enlaza `css/tailwind.css` después de `css/index.css` | Roja |
| G17 | `static/css/tailwind.css` existe, contiene selectores testigo (`.bg-primary`, una variante `dark:`, `.prose`, `.form-select`, `.fill-green-600`, `.bg-green-50`) y su huella coincide con las fuentes | Roja |
| G18 | Todo `.py` con clases de color (fuera de pruebas y migraciones) está en `content` | Roja (no hay configuración) |
| G19 | `package.json` fija los tres paquetes con versión exacta | Roja |
| G20 | Ninguna plantilla pone un `<style>` en el `<head>` después del parcial | Roja (`login.html`) |
| G21 | Ninguna plantilla ni `index.js` arma clases de color por partes | Verde (se prueba con una mutación) |
| G22 | ~~El enlace lleva `?v=` y la etiqueta no falla si el archivo no está (D5 = A)~~ **D5 = B:** con la configuración de `SEGURIDAD_PRODUCCION=True` y `collectstatic` a una carpeta temporal, los `{% static %}` propios salen con huella y las pantallas, incluidas acceso, 404 y 500, se dibujan | Roja |
| G23 (parte B) | Sin `cursive` en `index.css`; color de texto `primary` distinto en claro y oscuro | Roja |

**Mutaciones para comprobar que las guardias sirven:** M1, agregar una clase a una plantilla sin compilar (G17 roja); M2, escribir `text-{{ x }}-500` (G21 roja); M3, devolver el `<style>` del acceso a su lugar (G20 roja); M4, quitar `base_datos.py` de `content` (G18 roja); M5, poner `^` en una versión (G19 roja).

## Criterios de aceptación

**Parte A**

- [x] `package.json` tiene los tres paquetes con versión exacta y `pnpm-lock.yaml` está versionado; `node_modules/` no.
- [x] Ninguna pantalla pide `cdn.tailwindcss.com` (red del navegador y G15). *(En local, 96 `<head>` y la red de 5 pantallas; en producción, «Nuevo pedido», P4.)*
- [x] `static/css/tailwind.css` versionado, con huella vigente.
- [x] La comparación del paso 19 no muestra selectores faltantes ni propiedades distintas sin explicación, en las pantallas de la lista, a 360 y 1280, en claro y oscuro.
- [x] En «Nuevo pedido» hay una petición menos que en la línea base (16 frente a 17) [derivado] y ninguna de Tailwind a un servidor externo; el peso nuevo queda anotado (transferido y descomprimido). *(P4: 16 de red; 14,0 kB transferidos y 85,7 kB.)*
- [x] Suite en verde, `check` sin errores y sin migraciones nuevas. *(1.253 pruebas, `OK`, 2 omitidas.)*
- [x] `despliegue.md` incluye el paso de compilar y el `collectstatic` obligatorio antes del Reload.
- [x] (D5 = B) En producción, los estáticos propios se piden con huella (P5); en local y en las pruebas, sin ella. G22 en verde. *(P5 y P4: `tailwind.css`, `index.css` e `index.js`; `favicon.svg` no se informó.)*
- [x] (D5 = B) El disco sumado en el servidor queda anotado (P2). *(1,9M a 3,9M; estimado 1,42 MiB: ver la evidencia.)*
- [x] Día 0 conforme (P1 a P7). *(Sin `ready_in` leído y sin constancia de que se borraran las cookies antes de P7.)*

**Parte B**

- [x] Ningún texto `primary` bajo 4,5:1 en modo claro en las pantallas revisadas; el modo oscuro y los fondos amarillos, sin cambio. *(El más bajo es 6,38:1; la comparación de estilos no muestra cambios de color en oscuro ni en fondos.)*
- [x] `cursive` no aparece en `index.css`. *(G23 en verde.)*
- [x] AUD-02-017 y AUD-02-018 marcados como resueltos en `auditoria-tecnica.md`, tras el día 0. *(2026-12-23.)*

## Resultado del día 0 de la parte A (2026-12-22)

`v8.4-tailwind-local` sobre `f612214`, sin retroceso [inferido]. P1 a P7 en la [evidencia 08-05](evidencia-08-frontend/evidencia-08-05.md) y el detalle en `despliegue.md`, 3.28 D. **La parte B** (criterios de abajo de «Parte B») ~~**queda pendiente** y no ha empezado~~ se implementó el 2026-12-23 ([bitácora](../../99_bitacora/epica-08-frontend/bitacora-08-05-ejecucion.md), quinto tramo); se despliega aparte, como `v8.5-contraste-amarillo`, con retroceso a `v8.4-tailwind-local`.

## Resultado del día 0 de la parte B (2026-12-23)

`v8.5-contraste-amarillo` (objeto `eef5845` sobre `28b7e8e`), sin retroceso [inferido]. Inicio 00:33:58 (hora de Chile), un solo `Starting uWSGI` a las 00:34:27, `aplicacion_lista` 0,48 s y `nivel=ERROR` 9 antes y después [consola]. En producción, texto café en claro, oscuro sin cambios y los dos CSS con huella en 200; teléfono, Safari, Firefox y PDF realizados [dicho]. Detalle, y lo que no se verificó, en la [evidencia 08-05](evidencia-08-frontend/evidencia-08-05.md), parte B, y en `despliegue.md`, 3.29 D.

## Riesgos

| # | Riesgo | Cómo se controla |
| :- | :----- | :--------------- |
| 1 | Falta una clase en el CSS (archivo fuera de `content` o clase armada) | Comparación de selectores, G18 y G21 |
| 2 | Se despliega un CSS desactualizado | G17, punto 6 de la lista y día 0 |
| 3 | Se olvida `collectstatic` o se hace Reload antes | Orden fijo en 3.28. ~~D5 = A no falla, pero la pantalla quedaría sin estilos~~ **Con D5 = B, todo el sitio da error 500** |
| 4 | El orden de la cascada cambia (acceso, librerías) | Enlace después de `index.css`, G20 y comparación |
| 5 | Una clase que solo pone una librería (`container`, `hidden`, `table`, `collapse`…) coincide con una utilidad: el CDN la estilaba porque estaba en la pantalla y el compilado puede no tenerla, o al revés, porque la palabra estaba en un archivo | Comparación en ambos sentidos con las librerías abiertas (paso 6) |
| 6 | Al pintar antes, se nota un destello oscuro en modo claro (`<html class="dark">` hasta que corre `index.js`) [inferido] | Se observa en el paso 18; si aparece, se anota como propuesta |
| 7 | Autoprefixer o el minificador dejan diferencias en Safari o Firefox | La comparación solo prueba Edge: **no verificado** en otros; míralo en tu teléfono |
| 8 | Alguien ve CSS viejo en caché | D5 = B: el nombre cambia con el contenido |
| 9 | ~~Error 500 en la ventana entre `checkout` y Reload~~ Sin la etiqueta de D5 = A ya no aplica; queda la ventana corta descrita en «Despliegue» | Comandos seguidos |
| 10 | (D5 = B) Un `{% static %}` nuevo que apunte a un archivo inexistente, o una referencia rota dentro de un CSS, da 500 o detiene `collectstatic` **solo en producción** (local no usa manifiesto) | G1 (existe el archivo), G22 (dibuja con manifiesto) y leer la salida de `collectstatic` |
| 11 | (D5 = B) Las copias antiguas con huella se acumulan en `staticfiles/` | Medir en P2 y en las iteraciones que toquen estáticos; limpiar es una tarea aparte (`collectstatic --clear` deja un instante sin archivos) |

El arranque en frío casi no cambia: el servidor no instala nada y lee el manifiesto (10,7 KB) una vez por proceso [inferido]. El disco suma 1,42 MiB medidos en local más el CSS compilado, cuyo tamaño **no se estima**: se mide.

## Contradicciones y avisos

1. **`auditoria-tecnica.md:32`, `:82` y `:83`** dicen «Iteración 05-04» para AUD-01-010, AUD-02-017 y AUD-02-018: es la 08-05 (y AUD-01-010, la 08-06).
2. **La definición (`:11` y `:24`)** dice que el compilador está en `base.html` y el tema en `base.html` y `login.html`: desde la 08-03 ambos están en `_head.html`. También dice 28 plantillas: son 29.
3. **«Unos 400 KB»** (definición `:11`, `plan-de-trabajo.md:472`) no calza con lo medido: 510,0 KB descomprimidos y 146,5 transferidos.
4. **AUD-02-017** cuenta 46 apariciones; hoy son 53.
5. **La definición junta** la compilación y los dos AUD; `AGENTS.md` pide un propósito por despliegue: ver D8.
6. **`despliegue.md:99`** dice «no aplica» hasta que exista la compilación.
7. **La 08-01 (E2)** describe el acceso con una configuración distinta de la base: ya no es así desde la 08-03.
8. ~~**La etiqueta `v8.3-plantillas-carpetas`** la tomo de los documentos y de tu mensaje: no pude listar las etiquetas (`git tag` está denegado para el agente). Compruébala en el paso 2.~~ Confirmado: la etiqueta ya existe [dicho, 2026-12-22].
9. **AUD-03-005** (librerías sin `integrity`) no se toca aquí: lo cierran la 08-07 y la 08-08.
10. Las advertencias de consola sobre `cdn.tailwindcss.com` anotadas en el registro desaparecen con la parte A [inferido].

## Avisos para la 08-06 y siguientes

- Toda clase nueva obliga a compilar antes de la suite y del commit.
- La 08-06 quita Google Fonts: el `<style>` de `.material-icons-round` del acceso deja de tener respaldo externo; se reemplaza junto con los íconos.
- La 08-07 autoaloja las librerías: mantener `tailwind.css` después de sus hojas.
- La 08-09 compara contra la 08-01; `T_tailwind` pasa a «no aplica».
