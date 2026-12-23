# Bitácora 08-06 · Tipografías e íconos autoalojados (ejecución)

- **Fecha:** 2026-12-23
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Iteración:** [08-06](../../10_epicas/epica-08-frontend/iteracion-08-06-tipografias-e-iconos-autoalojados.md)
- **Alcance de esta ejecución:** solo la **parte A** (tipografías y `favicon.ico`). La parte B no se toca.
- **Estado final:** **En revisión** (parte A). Sin commit, etiqueta ni despliegue.
- **Base:** `main`, commit `d74f538`, árbol limpio al empezar.

## Aprobación (2026-12-23) [dicho]

- Inicio de la 08-06, parte A.
- **D1 a D12 = opción A.**
- **S1** confirmado (íconos de contorno, parte B); **S2 a S4** como están escritos.
- **Consulta previa** dada para crear `static/fonts/` con los `woff2` y sus licencias.
- El desarrollador descargó en `..\descargas-0806\`, fuera del repositorio: Inter variable latino y los textos de licencia. El agente no instala ni descarga nada.

## Archivos de tipografía, comprobados antes de usarlos [verificado]

Con un script de solo lectura y `fontTools`, fuera del repositorio.

| Archivo | Origen | Bytes | Firma | Contenido |
| :------ | :----- | ----: | :---- | :-------- |
| `inter-latin-variable.woff2` | Descarga del desarrollador | 48.368 | `wOF2` | Inter 4.001, variable, eje `wght` de 100 a 900 (cubre 400 a 700); 230 caracteres, sin `→`, `←` ni `✓` |
| `bebas-neue.woff2` | Referencias de la Épica 15 | 13.768 | `wOF2` | Bebas Neue 2.000, estática, peso 400 |

`OFL-Inter.txt` y `OFL-BebasNeue.txt` son la SIL Open Font License 1.1. `LICENSE-MaterialSymbols.txt` es de la parte B y no se copia.

## Foto del «antes» (con el árbol sin cambios en la aplicación)

- **Dónde:** Playwright MCP contra `http://127.0.0.1:8001`, base inventada `manzagrafica_e2e`. Archivos en `.playwright-mcp/08-06/antes/` (no se versionan).
- **Qué:** 24 estados a 360 × 800 y 1280 × 800, en claro y oscuro: **96 volcados** de la caja de cada elemento y de cada tramo de texto (etiqueta, familia, peso, posición y tamaño), cada uno con una huella. Además, capturas de página completa de algunas pantallas.
- **Estados:** acceso, listado, detalle, «Nuevo pedido», editar, reabrir, clientes (lista y nuevo), productos (lista, detalle y eliminar), cotizaciones (lista, nueva y detalle), pagos (lista, ingresar y estadísticas), estadísticas de pedidos, Trabajo semanal, desplegable de Select2 abierto, alerta de SweetAlert2, «Base de Datos», 404 y 500.
- **«Base de Datos», 404 y 500:** con la variante de `pruebas.md` 11.9 (`DEBUG=False`, `BASE_DIR` temporal con respaldos ficticios, ruta que falla) y un superusuario temporal en la base inventada, borrado al terminar.
- **Un volcado repetido:** en la primera pasada en oscuro, la dirección de acceso con la sesión abierta redirigió al listado. Los dos volcados de «acceso» en oscuro se rehicieron sin sesión.

### Peticiones y pesos (las cinco pantallas de la 08-01, 1280 px, claro)

| Pantalla | Peticiones | A Google | Documento (bytes sin comprimir) |
| :------- | ---------: | -------: | ------------------------------: |
| R · acceso | 11 | 5 | 7.795 |
| V1 · detalle de pedido | 16 | 5 | 47.389 |
| V2 · listado | 16 | 5 | 61.411 |
| V3 · Trabajo semanal | 16 | 5 | 83.067 |
| V4 · «Nuevo pedido» | 16 | 5 | 116.507 |

Las 5 a Google son 2 hojas (`css2` e íconos) y 3 fuentes, con `content-length` de 13.768 (Bebas Neue), 48.368 (Inter) y 173.620 (Material Icons Round): **235.756 bytes**, lo mismo que la 08-01.

**Visto de paso, sin relación con esta iteración:** `ReferenceError: $ is not defined` en `/pagos/ingresar/` (AUD-05-009 y AUD-05-027, ya registrados).

## Guardias en rojo [verificado]

G24, G25 y G26, al final de `pedidos/tests/test_plantillas_y_estaticos.py`, corridas antes de cambiar la aplicación: **6 pruebas, 8 fallas** (subpruebas incluidas).

| Guardia | Falla |
| :------ | :---- |
| G24 | `templates/partials/_head.html` pide la hoja `css2` |
| G25 | No hay `@font-face`, no hay `url()` propias que revisar y faltan las dos licencias |
| G26 | `/favicon.ico` responde 404 (GET, HEAD y POST) |

**Suite antes de cambiar nada [verificado]:** 1.257 pruebas, `OK` (2 omitidas), 1.091 s.

## Cambios de la parte A

| Archivo | Cambio |
| :------ | :----- |
| `static/fonts/` (nueva) | `inter-latin-variable.woff2`, `bebas-neue.woff2`, `OFL-Inter.txt` y `OFL-BebasNeue.txt` |
| `static/css/index.css` | Dos `@font-face` con `font-display: swap`; Inter de 400 a 700 |
| `templates/partials/_head.html` | Sale la hoja `css2`; se quedan los `preconnect` y la hoja de íconos (parte B) |
| `pedidos/views/errores.py`, `views/__init__.py`, `urls.py` | Ruta pública `favicon.ico`, que redirige (302) a `static('img/favicon.svg')` |
| `pedidos/tests/test_parciales.py` | `HEAD_BASE` sin la hoja `css2` |
| `pedidos/tests/test_acceso.py` | 43 rutas; `favicon_ico` entre las públicas, comprobando que redirige al ícono |
| `pedidos/tests/test_plantillas_y_estaticos.py` | Guardias G24, G25 y G26 |
| `static/css/tailwind.css` | Recompilado; solo cambia la línea de la huella |
| `scripts/diagnostico/comparar_cajas.py` (nuevo) | Compara los volcados de cajas del «antes» y el «después» |
| `docs/operacion/despliegue.md` | Sección 3.30 (`v8.6-fuentes-locales`) |

**Pruebas de los archivos tocados, antes de compilar [verificado]:** 106 pruebas, 1 falla, la esperada: G17 (la huella de `tailwind.css` ya no coincide porque cambió una plantilla).

**Compilación [consola del desarrollador]:** `python scripts/compilar_css.py` → `tailwind.css`, 86.032 bytes, huella `33bf046c617f`. En ese archivo solo cambió la línea de la huella [verificado].

## Foto del «después» y comparación [verificado]

Mismas 24 pantallas, anchos, modos y orden: **96 volcados** en `.playwright-mcp/08-06/despues/`.

- **95 huellas idénticas** a las del «antes»: la misma caja, familia y peso en cada elemento y tramo de texto, con una décima de píxel de precisión.
- **1 distinta:** «Estadísticas de pedidos», oscuro, 1280 px. Dos etiquetas SVG del eje del gráfico se movieron **0,1 px** (309,5 → 309,6 y 391,4 → 391,5), muy por debajo de la tolerancia de 1 px. Repetido, dio la misma huella. En ese volcado revisé a mano el gráfico y los tramos de texto finales; el resto de las cajas lo confirma el comparador.
- **Una captura rehecha, por el método y no por la aplicación:** los puntos del gráfico se animan (1,5 s de retraso y 0,5 s de duración) y la pantalla ahora carga antes, así que «Estadísticas de pedidos» a 1280 px quedó a mitad de la animación. Se repitió esperando 3 s y quedó idéntica. Esa pantalla y «Finanzas y cobranza» en oscuro se volcaron con la misma espera.
- **Sin hacer por el agente:** la comparación de píxeles de las 8 capturas y el informe del comparador, porque los permisos no le dejan correr comandos sobre `.playwright-mcp/`. Comando para el desarrollador: `python scripts/diagnostico/comparar_cajas.py .playwright-mcp/08-06`.

### Peticiones y pesos después (1280 px, claro)

| Pantalla | Peticiones antes → después | A Google antes → después |
| :------- | :------------------------: | :----------------------: |
| R · acceso | 11 → 10 | 5 → 2 |
| V1 · detalle de pedido | 16 → 15 | 5 → 2 |
| V2 · listado | 16 → 15 | 5 → 2 |
| V3 · Trabajo semanal | 16 → 15 | 5 → 2 |
| V4 · «Nuevo pedido» | 16 → 15 | 5 → 2 |

- Las 2 que quedan a Google son las de íconos (hoja y fuente de 173.620 bytes), hasta la parte B.
- Las fuentes pesan lo mismo que antes (235.756 bytes en total); 62.136 salen ahora del propio servidor.
- Documento de «Nuevo pedido»: 116.507 → 116.358 bytes. `index.css`: 9.581 → 10.150 bytes.
- **Disco [derivado]:** los cuatro archivos de `static/fonts/` suman 70.853 bytes; en el servidor, con la copia de `collectstatic` y la copia con huella, unos 0,2 MiB en total.
- **`/favicon.ico` [verificado con `curl`]:** 302 a `/static/img/favicon.svg`. Abrir esa dirección a mano en el navegador de Playwright dio `ERR_ABORTED`, sin investigar; qué hace un navegador normal cuando pide el ícono por su cuenta, **No verificado**.

## Huellas para el despliegue [verificado en temporal]

Calculadas con `collectstatic` a una carpeta temporal, con fin de línea LF. El mismo método reproduce las dos huellas que producción confirmó en la `v8.5`. Valores en `despliegue.md`, 3.30, paso 4.

## Otras comprobaciones [verificado]

- `python manage.py check`: sin problemas.
- `python manage.py makemigrations --check --dry-run`: `No changes detected`.
- Git trata los dos `woff2` como binarios y no los ignora.
- Servidores de prueba apagados (`000`) y superusuario temporal borrado.

## Suite y mutaciones [verificado]

**Suite con los cambios:** 1.263 pruebas, `OK` (2 omitidas), 1.131 s: las 1.257 de antes más las 6 de G24 a G26.

| Mutación | Resultado |
| :------- | :-------- |
| Sacar `bebas-neue.woff2` | G25 en rojo (la `url()` no existe) y G22 en error (`ValueError`: el archivo no se encuentra) |
| Declarar Inter solo con peso 400 | G25 en rojo |

Ambas se deshicieron: los `sha256` de `static/fonts/` y de `index.css` son los de antes y las 49 pruebas del archivo quedaron en verde.

## No verificado

- Datos reales (réplica local) y producción.
- Teléfono, Safari y Firefox: todo se miró con Edge sin ventana.
- El PDF de una cotización (no usa estas tipografías).
- Cabeceras de caché de `/static/fonts/` en producción.

## Queda para el desarrollador

1. `python scripts/diagnostico/comparar_cajas.py .playwright-mcp/08-06`.
2. Mirar con datos reales en el puerto 8000: acceso, listado, «Nuevo pedido», un detalle, Trabajo semanal y Estadísticas, en claro y oscuro.
3. `check --deploy` con la configuración de producción, commit, etiqueta `v8.6-fuentes-locales`, despliegue y día 0 (`despliegue.md`, 3.30).
4. Editar `DESIGN.md`, sección 3, con el texto propuesto en la iteración («Textos propuestos para documentos protegidos», 1).
