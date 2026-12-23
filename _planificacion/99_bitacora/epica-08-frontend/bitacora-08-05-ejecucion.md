# Bitácora 08-05 · Compilación local de Tailwind con pnpm (ejecución)

- **Fecha:** 2026-12-22
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** **En revisión** (parte A, 2026-12-22; ver «Cuarto tramo»). Historia: ~~En ejecución.~~ ~~**Primer tramo (pasos 3 a 9) terminado**; detenida a propósito a la espera de los pasos 10 a 12 del desarrollador.~~ ~~**Primer y segundo tramo (pasos 3 a 15 bis) terminados; detenida antes del paso 16**, a la espera de que el desarrollador compile.~~ ~~**Paso 16 hecho por el desarrollador (suite en verde) y tiempos D7 medidos; detenida antes del paso 18**, a la espera del paso 17.~~ ~~**Pasos 17 y 18 hechos y comparador escrito; falta que el desarrollador lo ejecute (paso 19).**~~ **Pasos 17 a 19 hechos, sin diferencias visibles; sigue el paso 20, del desarrollador.** Ver «Tercer tramo», al final.

## Resumen

Se registraron las decisiones D1 a D10 (D5 = B, manifiesto solo en producción) y se ajustó la iteración. Se guardó la foto del «antes», con el CDN puesto, en el servidor de pruebas y con datos inventados. Se escribieron las guardias G15 a G22: **todas fallan por lo que vigilan, salvo G21, que nace en verde** y se probó con su mutación. No se cambiaron plantillas, `settings.py`, `package.json` ni `static/`; no se instaló ni compiló nada.

**La suite queda en rojo a propósito:** no corresponde etiqueta ni despliegue.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `pedidos/tests/test_plantillas_y_estaticos.py` | G15 a G22 (11 pruebas nuevas) al final; la descripción del archivo dice que G22 usa la base de datos |
| `pedidos/tests/test_seguridad_produccion.py` | `'STORAGES'` en `NOMBRES`, para que G22 lea la configuración de producción en un proceso hijo |
| `_planificacion/10_epicas/.../iteracion-08-05-….md` | Decisiones resueltas, ajuste a D5 = B, correcciones de los pasos 2, 12 y 19, y precisiones de la ejecución (E4 y pasos 6, 14 y 15), tachando sin borrar |
| `_planificacion/00_producto/registro-pendientes.md` | Estado, decisiones y hallazgos nuevos |
| `_planificacion/99_bitacora/epica-08-frontend/bitacora-08-05-ejecucion.md` | Esta bitácora |

## Verificación

### Suite antes (paso 3)

`python manage.py test pedidos` sobre `baa57ad`, sin cambios de código: **1.230 pruebas, `OK` (2 omitidas)**, 1.308 s. Aviso conocido `mysql.W002`.

### Foto del «antes» (pasos 4 a 7)

Servidor 8001 con `manzagrafica_e2e`, Playwright MCP (Edge sin ventana). El panel (`/`) no se abrió. Archivos en `.playwright-mcp/08-05/antes/`: **96 capturas de estilos** (24 estados × claro y oscuro × 360 y 1280), más peticiones y pesos de 5 pantallas.

**Datos usados** (la base se sembró de nuevo el 2026-12-22 con `scripts/diagnostico/sembrar_base_e2e.py`, que vacía antes sus tablas de negocio). La base no tenía cotizaciones: se creó una, «Cotización de captura 08-05», para el primer cliente, con un ítem de cada uno de los dos primeros productos (cantidad 1, precio bruto) y el detalle `<p>Detalle <strong>inventado</strong> para capturar.</p><ul><li>Uno</li><li>Dos</li></ul>`. Identificadores: pedido de detalle 210, pedido sin terminar 176, cliente 2628, producto 173, cotización 5, pago 111. **Si se vuelve a sembrar, cambian.**

| N.º | Pantalla o estado | N.º | Pantalla o estado |
| :-- | :---------------- | :-- | :---------------- |
| 01 | Acceso | 13 | `/cotizaciones/detalle/5/` |
| 02 | `/pedidos/lista/` | 14 | `/pagos/lista/` |
| 03 | `/pedidos/210/` | 15 | `/pagos/ingresar/` |
| 04 | `/pedidos/nuevo/` | 16 | `/pagos/estadisticas/` |
| 05 | `/pedido/editar/176/` | 17 | `/pedidos/estadisticas/` |
| 06 | `/pedido/duplicar/210/` | 18 | `/pedidos/trabajo-semanal/` |
| 07 | `/clientes/lista/` | 19 | `/productos/eliminar/173/` |
| 08 | `/clientes/nuevo/` | 20 | Nuevo pedido con el desplegable de productos abierto |
| 09 | `/productos/lista/` | 21 | Nuevo pedido con la alerta «Cantidad Inválida» |
| 10 | `/productos/173/` | 22 | `/base_datos/estadisticas_bd/` |
| 11 | `/cotizaciones/lista/` | 23 | 404 (`/no-existe/`) |
| 12 | `/cotizaciones/nueva/` | 24 | 500 |

**Cómo repetirla en el paso 18, igual que ahora** (los anchos cambian el ancho que calcula Select2, así que el orden importa):

1. Modo: `browser_emulate_media` y **recargar**. Alto siempre 800.
2. La página se carga en el **primer ancho**, se captura, se redimensiona **sin recargar** y se captura el segundo. Primer ancho:
   - 01 a 19: 01 claro 360 y oscuro 1280; en los dos modos, los números pares (02 a 18) empiezan en 360 y los impares (03 a 19) en 1280.
   - 22: claro 1280, oscuro 360. 23: claro 360, oscuro 1280. 24: claro 1280, oscuro 360.
3. 20 y 21 (cada ancho con la página recién cargada): abrir el desplegable de cliente, `Enter`; abrir el de productos y capturar 20; `Enter`, escribir `0` en `#input-cantidad`, pulsar `#btn-agregar-item` y capturar 21.
4. 22 a 24: variante de `pruebas.md` 11.9 (superusuario temporal en la base inventada, módulo de ajustes fuera del repositorio con `BASE_DIR` temporal, `DEBUG = False`, `ALLOWED_HOSTS = ['127.0.0.1']` y una ruta `/forzar-500/`; `runserver --insecure --noreload`). `PYTHONPATH` lleva **solo** la carpeta temporal: con `;.` el hook parte la orden y la bloquea. El superusuario se borró al terminar y el servidor quedó apagado.
5. Función de captura (`browser_evaluate`, solo lectura, con `filename` `…/<modo>-<ancho>-<NN>-<nombre>.json`):

```javascript
async()=>{await document.fonts.ready;await new Promise(r=>setTimeout(r,900));const E=new Map(),N=[...getComputedStyle(document.body)].filter(n=>!n.startsWith('--')),id=(e,p)=>{const c=getComputedStyle(e,p);if(p&&p!='::placeholder'&&/^(none|normal)$/.test(c.content))return -1;const v=JSON.stringify(N.map(n=>c.getPropertyValue(n)));E.has(v)||E.set(v,E.size);return E.get(v)},els=[document.documentElement,...document.querySelectorAll('body,body *:not(option,optgroup,script,style,template)')].map(e=>[e.localName,e.getAttribute('class')||'',id(e),id(e,'::before'),id(e,'::after'),e.matches('input,textarea')?id(e,'::placeholder'):-1]),S=new Set(),L=(rs,m)=>{for(const r of rs){if(r.selectorText)r.selectorText.split(/,(?![^(\[]*[)\]])/).forEach(s=>S.add(m+s.trim()));else if(r.cssRules&&!(r instanceof CSSKeyframesRule))L(r.cssRules,m+'@'+r.conditionText+' ')}};document.querySelectorAll('style').forEach(s=>s.textContent.includes('--tw-')&&L(s.sheet.cssRules,''));return{resumen:{titulo:document.title,ancho:innerWidth,claseHtml:document.documentElement.className,elementos:els.length,estilos:E.size,selectores:S.size},head:[...document.head.children].map(e=>e.localName+' '+(e.getAttribute('src')||e.getAttribute('href')||e.textContent.trim().slice(0,30)+' '+e.textContent.length)),selectores:[...S].sort(),nombres:N,estilos:[...E.keys()].map(v=>JSON.parse(v)),elementos:els}}
```

`estilos` es la lista de combinaciones distintas de propiedades calculadas (en el orden de `nombres`); cada fila de `elementos` es `[etiqueta, clases, estilo, ::before, ::after, ::placeholder]` con índices de esa lista (`-1`: no existe).

### Orden de los hijos de `<head>` (paso 5)

1. `meta`, `meta`, `title`, ícono.
2. Fuentes: dos conexiones previas, la hoja de Inter y Bebas Neue y la de Material Icons.
3. `<script>` del CDN de Tailwind y `<script>` con `tailwind.config`.
4. Con librerías: enlace CSS de Select2 y de Summernote.
5. Enlace de `index.css`.
6. Solo en el acceso: su `<style>` propio.
7. **`<style>` que genera el CDN** (18.053 caracteres en el acceso; 27.825 en el listado).
8. Con librerías: **`<style>` de SweetAlert2**, al final (presente en 92 de las 96 capturas; las otras 4 son el acceso).

### Peticiones y pesos (paso 7)

1280 × 800, modo claro, una carga por pantalla. «Descomprimido» en bytes.

| Pantalla (nombre de la 08-01) | Peticiones | Documento | Estáticos propios |
| :---------------------------- | :--------: | --------: | ----------------: |
| R · Acceso | 12 | 8.492 | 48.880 |
| V1 · Detalle de pedido | 17 | 48.091 | 48.880 |
| V2 · Listado | 17 | 62.113 | 48.880 |
| V3 · Trabajo Semanal | 17 | 84.265 | 48.880 |
| V4 · Nuevo pedido | 17 | 117.155 | 48.880 |

Estáticos propios: `index.css` 9.578, `index.js` 39.043 y `favicon.svg` 259. En cada pantalla hay dos peticiones a `cdn.tailwindcss.com` (un 302 y la versión `3.4.17?plugins=forms@0.5.10,typography@0.5.16`, que confirma D1). **El navegador no entrega el tamaño de los recursos de otros dominios** (queda en 0): el peso del compilador se compara contra la medición a mano de la 08-01.

### Tiempos (paso 7, D7)

1280 × 800, claro, 1 carga de calentamiento y 5 medidas, sin la suite corriendo. Mediana (mínimo a máximo), en ms.

| Pantalla | TTFB | DOMContentLoaded | `load` | FCP = LCP | Último recurso |
| :------- | :--: | :--------------: | :----: | :-------: | :------------: |
| Listado | 40 (36–45) | 503 (419–531) | 558 (476–601) | 476 (416–528) | 576 (532–626) |
| Nuevo pedido | 110 (108–157) | 583 (517–670) | 642 (569–747) | 512 (460–596) | 688 (595–770) |

**Son de referencia.** D7 pide medir «antes» y «después» en la misma sesión: se vuelven a medir al empezar el paso 15, antes de tocar `_head.html`.

### Guardias (pasos 8 y 9)

Corrida de `test_plantillas_y_estaticos` y `test_seguridad_produccion`: 49 pruebas, **47 fallas** contando los subcasos, 0 errores.

| Guardia | Resultado | Por qué |
| :------ | :-------- | :------ |
| G15 | Roja (2 subcasos) | `templates/partials/_head.html` nombra `cdn.tailwindcss.com` y `tailwind.config` |
| G16 | Roja | `_head.html` no enlaza `css/tailwind.css` |
| G17 | Roja (2 pruebas) | No existe `static/css/tailwind.css` |
| G18 | Roja | No existe `tailwind.config.js` |
| G19 | Roja (3 subcasos) | `package.json` no declara los tres paquetes |
| G20 | Roja | `registration/login.html` pone su `<style>` después del parcial |
| G21 | **Verde** (2 pruebas) | No hay clases armadas. **Mutación M2:** con `text-{{ x }}-500` en `404.html` falló (`text-{{` y `}}-500`); deshecha, volvió a verde y `git status` no muestra plantillas cambiadas |
| G22 · pantallas | Roja (37 subcasos) | Las 37 pantallas se dibujan con su código esperado (200, 404 o 500), pero piden `favicon.svg`, `index.css` e `index.js` sin huella |
| G22 · sin la variable | **Verde** | Fija que local y pruebas no usen el manifiesto; nace así a propósito |

**G22 sí puede ponerse en verde:** se corrió una vez simulando desde la carpeta temporal el `STORAGES` del paso 15 bis, sin tocar `settings.py`: `Ran 2 tests … OK`. Con el manifiesto, las 37 pantallas se dibujan y piden todo con huella, así que hoy no hay referencias rotas que den error 500.

### Suite después

`python manage.py test pedidos` → **1.241 pruebas** (las 1.230 de antes más 11), 1.056 s, `FAILED (failures=47, skipped=2)`, **0 errores**. Las 47 fallas (contando subcasos) son de `test_plantillas_y_estaticos`, en las guardias de la tabla: 2 de G15, 1 de G16, 2 de G17, 1 de G18, 3 de G19, 1 de G20 y 37 de G22. **No falla ninguna prueba anterior.**

## Migraciones

Ninguna.

## Criterios de aceptación

Ninguno se cierra en este tramo: exigen la compilación y el cambio de plantillas.

## Decisiones tomadas

- G17 no repite la regla de la huella: importa `huella_de_fuentes(raiz)` de `scripts/compilar_css.py` (paso 14).
- G22 obtiene `STORAGES` de `settings.py` en un proceso hijo con la variable activa (el patrón de la 04-02) y dibuja con `BASE_DIR` y `STATIC_ROOT` temporales: no lee `backups/` ni escribe `staticfiles/`.
- G22 agrega una prueba que no estaba en la tabla: sin la variable no hay manifiesto.

## Pendientes y riesgos

- **No verificado:** el SweetAlert2 de «Restaurar BD» (pide elegir un archivo y el agente no puede subirlo); el panel; el PDF de cotización (no usa Tailwind); otros navegadores distintos de Edge; los estados `hover` y `focus` (los cubre la comparación de selectores, no la de estilos calculados).
- **Paso 19:** un comando de consola que nombre `.playwright-mcp` queda denegado por las reglas de permisos (pasó al intentar resumir las capturas). Lo probable es que la comparación la ejecute el desarrollador, como ya prevé el paso.
- Los archivos de `.playwright-mcp/08-05/antes/` son la única copia del «antes»: no los borres. Si se pierden, se pueden repetir mientras el CDN siga puesto.
- **Ajeno a la iteración, sin corregir:**
  - `/pagos/ingresar/` da `ReferenceError: $ is not defined` (ya registrado como AUD-05-009; sigue igual).
  - El cuadro de confirmación de `pedido_detail.html` no se puede abrir: ninguna plantilla tiene `data-confirm="true"`. Anotado en el registro como nota de AUD-05-014.
- **Bloqueos durante la ejecución, resueltos sin rodear la regla:** `bloquear_lectura_env.py` frenó un script temporal que leía `DATABASE_URL` (se le quitó la lectura, que no hacía falta); `limitar_playwright_a_local.py` frenó el arranque del servidor temporal por el `;` de `PYTHONPATH`.

## Commit sugerido

Solo `_planificacion/` (las pruebas en rojo quedan sin commit):

`Épica 8 - Iteración 08-05: registra D1 a D10 (D5 = B, manifiesto en producción) y la ejecución del primer tramo, con la foto del antes y las guardias en rojo; solo documentos.`

(Usado en `7563aad`, que además incluyó los dos archivos de prueba. Las dependencias quedaron en `095874d`.)

---

# Segundo tramo · pasos 13 a 15 y 15 bis

- **Fecha:** 2026-12-22. **Base:** `095874d`, árbol limpio. Pasos 10 a 12 hechos por el desarrollador: `tailwindcss` 3.4.17, `@tailwindcss/forms` 0.5.10 y `@tailwindcss/typography` 0.5.16, sin `pnpm-workspace.yaml` ni avisos de scripts ignorados [dicho].
- **No se ejecutó `node` ni `pnpm`, no se compiló y no existe `static/css/tailwind.css`.** Hasta el paso 16 las pantallas se ven **sin estilos** en local.

## Tiempos de «antes» (D7), medidos antes de tocar plantillas

Con el CDN todavía puesto. Mediana (mínimo a máximo), en ms.

| Pantalla | TTFB | DOMContentLoaded | `load` | FCP = LCP | Último recurso |
| :------- | :--: | :--------------: | :----: | :-------: | :------------: |
| Listado | 35 (32–45) | 418 (387–452) | 467 (447–507) | 388 (384–436) | 520 (497–561) |
| Nuevo pedido | 123 (108–169) | 593 (525–692) | 659 (577–711) | 516 (472–564) | 682 (603–740) |

Las cinco medidas, en el orden `TTFB DCL load FCP LCP último`:

- Listado: `45 431 481 420 420 521` · `33 418 467 388 388 497` · `35 388 456 384 384 520` · `32 452 507 436 436 561` · `40 387 447 388 388 504`.
- Nuevo pedido: `140 565 624 516 516 651` · `169 629 683 564 564 709` · `123 692 711 520 520 740` · `111 593 659 512 512 682` · `108 525 577 472 472 603`.

### Cómo repetirlo igual en el «después»

1. `DATABASE_URL= DB_NAME=manzagrafica_e2e python manage.py runserver 127.0.0.1:8001`, con **los mismos datos** (no sembrar de nuevo).
2. Playwright MCP (Edge sin ventana), 1280 × 800, `colorScheme: "light"`; entrar por `/accounts/login/?next=/pedidos/lista/` con `E2E_USUARIO` y `E2E_CLAVE`.
3. **Nada más corriendo** en el equipo (sin la suite ni compilaciones).
4. Por pantalla (primero el listado, `/pedidos/lista/`; después `/pedidos/nuevo/`): una carga de calentamiento que no se anota (en el listado, además, la del acceso) y **5 medidas**, cada una con `browser_navigate` y luego esta función en `browser_evaluate`:

```javascript
async () => { await document.fonts.ready; await new Promise((r) => setTimeout(r, 2500)); const n = performance.getEntriesByType('navigation')[0]; const lcp = await new Promise((r) => { let v = null; new PerformanceObserver((l) => { const e = l.getEntries(); v = e[e.length - 1].startTime; }).observe({ type: 'largest-contentful-paint', buffered: true }); setTimeout(() => r(v), 150); }); const fcp = performance.getEntriesByName('first-contentful-paint')[0]; const fin = Math.max(n.loadEventEnd, ...performance.getEntriesByType('resource').map((x) => x.responseEnd)); const t = performance.getEntriesByType('resource').some((x) => x.name.includes('tailwindcss.com')); return [n.responseStart, n.domContentLoadedEventEnd, n.loadEventEnd, fcp && fcp.startTime, lcp, fin].map((x) => Math.round(x)).join(' ') + (t ? ' cdn' : ' sin-cdn'); }
```

5. Control: cada línea del «antes» termina en `cdn`; las del «después» deben terminar en `sin-cdn`. El **TTFB es el testigo** (lo pone el servidor, no Tailwind): si cambia mucho, cambió el régimen del equipo y los tiempos no se comparan.

**Límite:** D7 pide «antes» y «después» en la misma sesión, y el «después» recién se puede medir tras el paso 16. Si se quiere estricto, se puede medir alternando: el parcial antiguo (`git show`) servido desde una carpeta temporal con un módulo de ajustes fuera del repositorio, **antes** del paso 17 (que bloquea el CDN). No está decidido.

## Archivos del segundo tramo

| Archivo | Qué hace |
| :------ | :------- |
| `tailwind.config.js` (nuevo) | El tema (colores, fuentes, modo oscuro, complementos) y la lista `content` de archivos donde Tailwind busca clases. Reemplaza al `<script>` del `<head>` |
| `frontend/entrada.css` (nuevo) | Las tres capas de Tailwind. Fuera de `static/`: el navegador no lo pide |
| `scripts/compilar_css.py` (nuevo) | Llama a la herramienta, minifica y anota al final la huella de las fuentes. `huella_de_fuentes(raiz)` la usa G17 |
| `pedidos/tests/test_script_compilar_css.py` (nuevo) | 11 pruebas del script, con `node` y `subprocess` simulados |
| `.gitattributes` | `static/css/tailwind.css` con fin de línea LF |
| `templates/partials/_head.html` | Sin compilador ni configuración; enlaza `tailwind.css` después de `index.css` |
| `templates/registration/login.html` | Su `<style>` pasa antes del parcial |
| `PedidosApp/settings.py` | `STORAGES` con manifiesto, solo con `SEGURIDAD_PRODUCCION` |
| `pedidos/tests/test_parciales.py` y `test_plantillas_y_estaticos.py` | Pruebas ajustadas (abajo) y un testigo nuevo en G17 |

## Pruebas que exigían el CDN: qué protegían y cómo sigue protegido

| Prueba | Protegía | Ahora |
| :----- | :------- | :---- |
| `HEAD_BASE` y `HEAD_ACCESO` | La lista exacta y el orden de los recursos del `<head>` | Igual de exacta: sale el compilador y `tailwind.css` va al final |
| `test_cada_pagina_trae_su_configuracion_…` (renombrada a `…_pide_una_vez_los_estilos_compilados_…`) | Una configuración por página, después del compilador, con tres colores del tema | Sin compilador ni configuración; `tailwind.css` una sola vez y después de `index.css`; en `tailwind.config.js`, **los cinco colores, las dos fuentes, el modo oscuro y los dos complementos**. Los tres colores en lo que recibe el navegador pasan al testigo nuevo de G17 |
| G8 | Una sola configuración, en `_head.html` | Un solo archivo `tailwind.config*`, ninguna plantilla define la suya y la hoja se enlaza en un solo lugar |
| G9 | La base y el acceso usan la misma cabeza sin repetir recursos | Igual, y además no pueden repetir `tailwind.css` |
| `MINIMO_STATIC` | Que G1 no pase en vacío | De 4 a 5 |

## Verificación

- **Tema:** comparados los valores del parcial confirmado con `tailwind.config.js`: **8 de 8 iguales**.
- **Script:** 11 pruebas en verde con la herramienta simulada; `--help` funciona. **No probado:** la compilación real, `--observar` real y que la herramienta termine bien en Windows.
- **`collectstatic` con manifiesto** (la configuración real de `settings.py`, `STATIC_ROOT` en una carpeta temporal, clave de mentira porque la local no cumple la regla de producción): 133 copiados y 133 procesados; 267 archivos y 2.976.255 bytes (los mismos de la medición previa); 130 del administrador; ningún destino faltante. Carpeta borrada. Falta `css/tailwind.css`, que aún no existe.
- **Con una hoja de mentira en una carpeta temporal** (fuera del repositorio): G1 y G22 en verde, y seis pantallas del administrador de Django responden 200 con todos sus estáticos con huella.
- **Mutaciones, deshechas:** `STORAGES` fuera del `if` → falla la prueba «sin la variable»; quitar `base_datos.py` de `content` → falla G18. M1 (agregar una clase sin compilar) queda para después del paso 16.
- `check` sin problemas; `makemigrations --check --dry-run`: sin cambios. Migraciones: ninguna.
- **Suite:** `python manage.py test pedidos` → **1.253 pruebas** (1.241 más 11 del script y 1 de G17), 1.028 s, `FAILED (failures=4, errors=37, skipped=2)`. Todo en rojo depende de que exista `static/css/tailwind.css`:

| Prueba | Fallas | Por qué |
| :----- | -----: | :------ |
| G1, `test_cada_static_literal_se_resuelve` | 1 falla | `_head.html` pide `css/tailwind.css` y el archivo no existe |
| G17, `test_contiene_los_selectores_testigo` | 1 falla | No hay hoja donde buscar |
| G17, `test_la_huella_coincide_con_las_fuentes` | 1 falla | No hay huella |
| G17, `test_trae_los_colores_del_tema` | 1 falla | No hay hoja donde buscar |
| G22, `test_las_pantallas_se_dibujan_y_piden_estaticos_con_huella` | 37 errores | `ValueError: Missing staticfiles manifest entry for 'css/tailwind.css'` en las 37 pantallas |

En G22, las 406 líneas `ValueError` de la salida son ese mismo mensaje. **No falla ninguna otra prueba.** (En el primer tramo G22 daba fallas; ahora da errores porque la página no llega a dibujarse.)

## Pendientes y riesgos del segundo tramo

- **Los cambios de código no se deben confirmar hasta compilar y comparar (pasos 16 a 19):** sin `tailwind.css`, `main` quedaría con las pantallas sin estilos.
- El paso 17 es del desarrollador (`.claude/`).
- `despliegue.md` y `pruebas.md` se editan en el paso 21.

---

# Tercer tramo · parte 1: compilación y tiempos (D7)

## Paso 16, ejecutado por el desarrollador [consola, pegada el 2026-12-22]

- `python scripts/compilar_css.py`: `static/css/tailwind.css`, **85.699 bytes**, huella `e43ffd404fd9`. Aviso de `caniuse-lite` desactualizado: no se actualiza nada.
- `python manage.py test pedidos`: **1.253 pruebas, `OK` (2 omitidas)**, 1.025,972 s.
- `git status --short`: solo `?? static/css/tailwind.css`.
- Comprobado por el agente: 85.699 bytes, termina en la huella `e43ffd404fd9…`, sin ningún `CR`.
- El `.env` de producción tiene `SEGURIDAD_PRODUCCION=True` [dicho]. El agente no leyó ningún `.env`. Con esto queda respondido lo que estaba sin verificar para D5 = B.

## El commit `82493f1` incluyó el código

Su mensaje dice «registra el segundo tramo…», pero además de los documentos lleva el código del segundo tramo (`settings.py`, `_head.html` sin el CDN, `login.html`, la configuración, el script y las pruebas), **sin `static/css/tailwind.css`** [verificado con `git show --stat`].

- **Ese commit no se etiqueta ni se despliega.** En él las pantallas quedan sin estilos y, en producción, `{% static 'css/tailwind.css' %}` no estaría en el manifiesto: **todo el sitio daría error 500**.
- No se reescribe la historia. Se completa con el commit que agregue `tailwind.css` después de comparar; la etiqueta `v8.4` va sobre ese o uno posterior.

## Tiempos «antes» y «después», alternados en la misma sesión

Reemplazan como comparación a las dos tandas anteriores de «antes» (quedan de referencia). **n = 10 por pantalla y versión**, 1280 × 800, claro. Mediana (mínimo a máximo), ms.

| Pantalla | Versión | TTFB | DOMContentLoaded | `load` | FCP = LCP | Último recurso |
| :------- | :------ | :--: | :--------------: | :----: | :-------: | :------------: |
| Listado | antes | 36 (32–50) | 472 (386–722) | 529 (431–772) | **454** (368–704) | 565 (476–823) |
| Listado | después | 38 (36–47) | 210 (195–239) | 286 (234–360) | **224** (204–248) | 347 (316–413) |
| Nuevo pedido | antes | 110 (106–165) | 544 (517–840) | 610 (571–872) | **482** (464–580) | 643 (593–907) |
| Nuevo pedido | después | 117 (107–153) | 346 (310–397) | 374 (351–405) | **308** (292–348) | 437 (398–548) |

- FCP: **−230 ms (−51 %)** en el listado y **−174 ms (−36 %)** en Nuevo pedido. Los rangos no se cruzan.
- El **TTFB** (testigo) casi no cambia: la diferencia la hace el navegador, no el servidor.
- El «antes» varió entre su primer y su último bloque (FCP del listado 436 y 508); el orden ABBA reparte esa deriva. El «después» fue estable (228 y 220).

**Límites de la medición:** es local. El CDN estaba en la caché del navegador, así que el «antes» mide sobre todo compilar en el navegador; el «después» trae `tailwind.css` desde el mismo equipo, sin red. En producción esos 85.699 bytes viajan desde PythonAnywhere: **la mejora allá no se puede deducir de estos números**. La compresión de `/static/` en el servidor no está verificada.

## Método de la medición alternada

1. Carpeta temporal fuera del repositorio: `antes/partials/_head.html` = `git show 095874d:templates/partials/_head.html`, y dos módulos de ajustes iguales salvo `TEMPLATES[0]['DIRS']` (`ajustes_antes` busca primero en `antes/`).
2. `PYTHONPATH=<carpeta> DJANGO_SETTINGS_MODULE=ajustes_antes|ajustes_despues DATABASE_URL= DB_NAME=manzagrafica_e2e python manage.py runserver 127.0.0.1:8001 --noreload`.
3. Orden **ABBA** (A = antes, B = después), con el mismo navegador, sesión y datos.
4. Por bloque: listado y después Nuevo pedido; calentamiento y 5 medidas con la función anotada más arriba. En los bloques B2 y A2 el listado tuvo una carga de más: se descartó la primera como calentamiento (`39 248 332 264 264 414` y `37 614 689 568 568 707`).
5. Todas las líneas de A terminaron en `cdn` y todas las de B en `sin-cdn`.
6. Al terminar se borró la carpeta temporal y el servidor quedó apagado (`000`). No se cambió ningún archivo del repositorio para medir.

Medidas, en el orden `TTFB DCL load FCP LCP último`:

| Bloque | Listado | Nuevo pedido |
| :----- | :------ | :----------- |
| A1 | `39 587 629 580 580 724` `50 463 514 436 436 537` `35 389 458 388 388 516` `38 386 431 368 368 476` `36 481 543 472 472 592` | `130 528 589 464 464 622` `108 840 872 568 568 907` `106 519 571 472 472 594` `110 517 573 468 468 593` `110 523 574 464 464 602` |
| B1 | `36 200 242 212 212 335` `38 204 286 208 208 336` `37 238 360 248 248 413` `36 211 285 228 228 350` `47 222 311 232 232 377` | `125 331 373 296 296 421` `107 310 351 292 292 398` `112 334 374 304 304 427` `118 352 400 324 324 446` `109 359 363 308 308 442` |
| B2 | `36 195 263 204 204 337` `42 199 234 220 220 316` `42 236 323 248 248 386` `36 239 312 236 236 371` `43 209 286 208 208 344` | `153 375 380 348 348 451` `113 397 405 316 316 548` `115 340 383 292 292 431` `130 356 362 308 308 442` `119 327 373 308 308 412` |
| A2 | `35 630 729 584 584 761` `34 722 772 704 704 823` `35 511 567 508 508 633` `32 396 451 396 396 503` `39 397 446 380 380 532` | `112 742 760 580 580 783` `112 560 630 488 488 664` `107 710 729 556 556 757` `107 526 581 476 476 608` `165 614 666 524 524 695` |

~~**Detenido aquí**, a la espera del paso 17 (quitar `cdn.tailwindcss.com` de la lista del navegador).~~

---

# Tercer tramo · parte 2: bloqueo del CDN, capturas y comparador (pasos 17 a 19)

## Paso 17 y comprobación del bloqueo

- El desarrollador quitó `https://cdn.tailwindcss.com` de `allowedOrigins`; quedaron seis direcciones [consola, pegada el 2026-12-22].
- **Primera comprobación: no bloqueaba** (302 y 200). El servidor `playwright` seguía con la configuración anterior: la lee al arrancar.
- Tras reconectarlo en `/mcp`: `https://cdn.tailwindcss.com/?plugins=forms,typography` → `FAILED net::ERR_BLOCKED_BY_CLIENT`.
- Método: una carga del acceso con el parcial antiguo (`095874d`) servido desde una carpeta temporal fuera del repositorio, sin navegar a ningún sitio externo. La carpeta se borró con autorización del desarrollador.

## Paso 18: capturas «después»

- **96 capturas** en `.playwright-mcp/08-05/despues/`: las mismas 24 pantallas, claro y oscuro, 360 y 1280, en el mismo orden de anchos y con los mismos clics. La función es la del «antes» más una línea que lee los selectores de `tailwind.css` ya normalizados por el navegador.
- Datos sin volver a sembrar y el mismo día (hora de Chile).
- Pantallas 22 a 24: superusuario temporal en la base inventada (creado y borrado; quedan 0) y ajustes temporales fuera del repositorio. Servidor apagado al terminar (`000`).

| Pantalla | Peticiones antes → después | Documento (bytes) antes → después |
| :------- | :------------------------: | :-------------------------------: |
| R · Acceso | 12 → **11** | 8.492 → 7.795 |
| V1 · Detalle de pedido | 17 → **16** | 48.091 → 47.389 |
| V2 · Listado | 17 → **16** | 62.113 → 61.411 |
| V3 · Trabajo Semanal | 17 → **16** | 84.265 → 83.563 |
| V4 · Nuevo pedido | 17 → **16** | 117.155 → 116.453 |

- Salen las dos peticiones al CDN y entra `tailwind.css`. **Ninguna de las cinco pide `cdn.tailwindcss.com`.**
- Estáticos propios: 48.880 → **134.579 bytes** sin comprimir (se suman los 85.699 de `tailwind.css`). El peso que se deja de bajar del CDN el navegador no lo entrega; la compresión en PythonAnywhere no está verificada.

## Paso 19: `scripts/diagnostico/comparar_estilos.py`

- Escrito. Solo lee las capturas: sin Django, base ni red. Informa selectores del CDN que faltan en `tailwind.css`, propiedades calculadas distintas (también `::before`, `::after` y `::placeholder`), elementos que sobran o faltan, y si alguna pantalla «después» pide el CDN.
- Probado con capturas **inventadas** (sin diferencias; con diferencias sembradas; con capturas de menos): los 3 casos dan lo esperado.
- **No lo ejecutó el agente sobre las capturas reales:** la regla que bloquea los comandos que nombran `playwright` alcanza a la carpeta `.playwright-mcp`. No se buscó otro camino. Lo ejecuta el desarrollador:

  ```powershell
  python scripts/diagnostico/comparar_estilos.py .playwright-mcp/08-05
  ```

- `test_capas`, `test_plantillas_y_estaticos` y `test_script_compilar_css`: 82 pruebas, `OK`. No se cambió código de la aplicación, plantillas ni configuración.

### Primera ejecución, del desarrollador (2026-12-22)

`RESULTADO: HAY DIFERENCIAS`: 96 capturas comparadas; ninguna «después» pide el CDN ni le falta `tailwind.css`; mismos anchos; 28.820 elementos; 1 selector, 126 diferencias de propiedad y 24 de estructura. Las causas, por grupo:

| Grupo | Cantidad | Causa | ¿Se ve? |
| --- | --- | --- | --- |
| `@keyframes spin` «falta» | 1 | Falsa: está en `tailwind.css`; la captura «después» no lista `@keyframes` | No |
| Estructura, solo el acceso | 24 (6 elementos × 4) | Falsa: la captura «antes» del acceso cortó las clases a 100 caracteres. Esos elementos quedaron **sin comparar** | Por confirmar |
| `transition-property` | 1 | El CDN agregaba `-webkit-text-decoration-color`, alias de `text-decoration-color` | No |
| Flecha del `select` y marca de la casilla | 2 | El SVG quedó reescrito por la minificación: mismo dibujo y color | No |
| `dark:text-red-400/70` | 9 (un solo color en 9 propiedades) | La hoja lo escribe en `hsla`: 248,113,113 pasa a 248,114,114 | No (1 de 255) |
| Anchos y orígenes de 0,016 px o menos | 80 | Redondeo de subpíxel: el mismo «antes» da los dos valores entre claro y oscuro | No |
| Gráficos y `animate-pulse` (`opacity`, `transform`, `stroke-dashoffset`) | 10 | Animaciones capturadas en distinto instante; `index.css` no cambió | No |
| `perspective-origin` de textos SVG | 24 | Varía entre capturas de la misma versión (claro y oscuro «después»); sin `perspective` no tiene efecto | No |

- Corregidas las dos fallas del script (empareja por los primeros 100 caracteres de la clase y busca los `@keyframes` en la hoja). No cambia qué valores se comparan. 4 casos con capturas inventadas, correctos.
- ~~**Falta:** que el desarrollador lo ejecute de nuevo, para comparar los 6 elementos del acceso.~~

### Segunda ejecución, del desarrollador (2026-12-22) [consola]

- 0 selectores del CDN faltantes; **28.844** elementos comparados (24 más: los del acceso); 0 diferencias de estructura; 0 pantallas pidiendo el CDN.
- Los mismos **126** grupos de propiedad, sin ninguno nuevo. Solo cambia `transition-property`: 3.788 veces en 96 capturas (antes 3.780 en 92).
- `RESULTADO: HAY DIFERENCIAS`, por los grupos ya explicados en la tabla. **Paso 19 terminado: ninguna diferencia visible atribuible al CSS compilado**, dentro de lo capturado.

## Para el paso 20 (lo que no se capturó)

- El SweetAlert2 de «Restaurar BD», el panel (`/`), el PDF de una cotización y `modal-confirmacion` (no se abre desde ninguna pantalla).
- Menú móvil abierto, mensajes de éxito o error después de guardar, formularios con errores de validación y el botón «Modo Oscuro» usado a mano.
- Estados al pasar el puntero, al enfocar y al presionar; otros navegadores y un teléfono real.
- Los datos reales (réplica, puerto 8000).
- Filas resaltadas en amarillo o rojo de los listados (`bg-yellow-50/50`, `bg-red-50/50`): ninguna captura las tiene. Por cálculo desde la hoja, cambiarían en 1 de 255 en un canal (no medido).

La parte (a) del comparador solo cubre las clases que el CDN generó en las 24 pantallas capturadas.

## Observado al capturar

- `pagos/ingresar/` deja `ReferenceError: $ is not defined`. Es anterior (ya anotado en el registro); también salió en el «antes».

---

# Cuarto tramo · paso 21: cierre de la parte A

## Paso 20, del desarrollador [dicho, 2026-12-22]

Con datos reales revisó el PDF de una cotización, el panel y la confirmación de «Restaurar BD», el menú del teléfono y «Modo Oscuro», los mensajes tras guardar y los formularios con errores, las filas amarillas y rojas, y los botones y enlaces al pasar el puntero o enfocarlos. **Todo bien, sin errores.** Cubre la lista de lo no capturado, salvo otros navegadores.

## Commit que completa `main`

`000af1e` (2026-12-22, ya en `origin/main`) agrega `static/css/tailwind.css` y el comparador, y quita el CDN de Playwright. Con él `main` queda completo tras `82493f1`: **la etiqueta `v8.4` va sobre `000af1e` o un commit posterior, nunca sobre `82493f1`.**

## Revisiones

- **Suite completa:** `python manage.py test pedidos` → **1.253 pruebas, `OK` (2 omitidas)**, 1.020,889 s.
- `check`: sin problemas. `makemigrations --check --dry-run`: `No changes detected`. Migraciones: ninguna.
- **Mutación M1, deshecha:** con una clase nueva en `404.html` sin compilar, `test_la_huella_coincide_con_las_fuentes` falla; al quitarla, las 3 pruebas de la guardia vuelven a `OK` y `git status` no muestra plantillas cambiadas.

## Criterios de aceptación de la parte A

| Criterio | Estado |
| :------- | :----- |
| Paquetes con versión exacta y `pnpm-lock.yaml` versionado, sin `node_modules/` | Cumplido |
| Ninguna pantalla pide `cdn.tailwindcss.com` | Cumplido en local (G15, 96 `<head>` y red de 5 pantallas) |
| `tailwind.css` versionado, con huella vigente | Cumplido (`000af1e`, G17) |
| Comparación sin diferencias sin explicar | Cumplido (paso 19) |
| Una petición menos en «Nuevo pedido» y peso anotado | Cumplido: 16 frente a 17; `tailwind.css` 85.699 bytes |
| Suite en verde, `check` sin errores, sin migraciones | Cumplido |
| `despliegue.md` con la compilación y el `collectstatic` obligatorio | Cumplido |
| Estáticos con huella en producción (P5); sin ella en local | Local cumplido (G22); **falta P5** |
| Disco sumado en el servidor (P2) | **Falta** |
| Día 0 conforme (P1 a P7) | **Falta** |

## Commit sugerido (paso 21)

`Épica 8 - Iteración 08-05: documenta el despliegue de v8.4 y su retroceso, verifica el archivo WSGI y las variables de producción y deja la parte A en revisión; solo documentos.`

## Documentos

- `despliegue.md`: punto 6 de la lista, sección 3.5 (orden obligatorio) y sección 3.28 nueva (`v8.4`: orden, comprobación de la huella y retroceso a `v8.3-plantillas-carpetas`). La 3.29 (`v8.5`) queda para la parte B.
- `pruebas.md`: «cinco CDN» pasa a cuatro.
- `archivo-wsgi-servidor.md`: verificado contra el archivo real [captura, del desarrollador], tabla de variables de producción y nota del HSTS (manda el código, 604800).
- `AGENTS.md`, `README.md` y `DESIGN.md`: textos de la parte A entregados en la conversación; los edita el desarrollador.

## Bloqueos

- `bloquear_lectura_env.py` frenó un guion temporal que iba a medir `collectstatic` en una carpeta fuera del repositorio. No se buscó otro camino: las cifras de `collectstatic` en `despliegue.md` van como inferidas.
- `guardian.sh`, del complemento `arriendo-playbook@arriendo-vela` (de otro proyecto), impidió leer `.env.example`, que `AGENTS.md` permite. La tabla de variables salió de `settings.py`.

## No verificado

- Todo lo de producción (P1 a P7): huella en el servidor, cifras de `collectstatic`, disco, cabeceras y compresión de `/static/`.
- Safari y Firefox.
- `check --deploy` con `SEGURIDAD_PRODUCCION=True` (lo corre el desarrollador, paso 22). El agente solo lo corrió con la variable apagada: `W004`, `W008`, `W009`, `W012` y `W016`, los de siempre en local.
- El nombre `tailwind.1e1745f07f60.css` es calculado (MD5 del archivo), no observado.

# Quinto tramo · parte B: contraste del amarillo y `cursive` (pasos 23 a 25)

## Decisiones del desarrollador (2026-12-22)

Día 0 de la parte A conforme y parte B aprobada [dicho]. AUD-05-020 y AUD-01-010 resueltos, y la fila de `aplicacion_lista` alta (07-03) cerrada: registrado en la auditoría, la definición de la épica y el registro.

## Foto del «antes»

Se tomó **después** de hacer los cambios, desde la etiqueta `v8.4-tailwind-local` extraída en una carpeta temporal fuera del repositorio (desviación aceptada por el desarrollador). La carpeta ya se borró. 96 capturas (24 pantallas × claro y oscuro × 360 y 1280) en `.playwright-mcp/08-05-B/antes`.

## Paso 23: G23 en rojo

`GuardiaDelTextoAmarilloTests` (4 pruebas) en `pedidos/tests/test_plantillas_y_estaticos.py`: antes de cambiar, `FAILED (failures=4)`.

## Paso 24: cambios

| Archivo | Cambio |
| :------ | :----- |
| `tailwind.config.js` | `textColor.primary: 'rgb(var(--texto-primary) / <alpha-value>)'`: solo cambia el texto, no los fondos ni los bordes |
| `frontend/entrada.css` | `--texto-primary: 133 77 14` en `:root` y `251 191 36` en `.dark` |
| `static/css/index.css` | `'Bebas Neue', cursive` → `'Bebas Neue', sans-serif` |
| `cotizacion_form.html`, `pedido_form.html`, `pago_list.html`, `estadisticas_pagos.html` | Seis elementos cuyo `hover` pasaba a un amarillo claro: en modo claro ahora van a `hover:text-yellow-900`; en oscuro conservan el color de antes con `dark:hover:` |
| `static/css/tailwind.css` | Compilado por el desarrollador: 86.032 bytes, huella `f3128196d855` |

**Desviación:** la primera edición de las plantillas perdió un espacio entre clases en los seis elementos (`dark:hover:text-yellow-400font-bold` y similares). Se corrigió y el desarrollador compiló de nuevo; la primera compilación (`43b88e2b5788`) no sirve.

## Paso 25: verificación

- **Suite completa:** 1.257 pruebas, `OK` (2 omitidas), 1.232,329 s.
- `check`: sin problemas. `makemigrations --check --dry-run`: `No changes detected`. Migraciones: ninguna.
- **CSS contra `v8.4`** (reglas comparadas con un guion temporal): 1.007 reglas antes y 1.011 después. Cambian solo las cuatro variantes de `text-primary`, que ahora usan la variable; se suman `:root`, `.dark`, `.hover:text-yellow-900` y las dos variantes `dark:hover:`, y sale `.hover:text-yellow-400`.
- **«Después»:** 96 capturas. Las primeras, tomadas sobre la compilación mala, se rehicieron todas.
- **Fecha de los datos inventados:** el «después» se completó pasada la medianoche; para que «hoy» siguiera siendo el 22 se usó `TIME_ZONE='Etc/GMT+4'` en unos ajustes temporales (desviación).
- **Comparación con `comparar_estilos.py`:** ejecutada por el desarrollador (una regla impide al agente nombrar `.playwright-mcp` en un comando); resultado abajo.

### Comparación de estilos (96 capturas contra 96; 28.764 elementos)

`RESULTADO: HAY DIFERENCIAS`, como se esperaba. Ninguna captura pide el CDN ni le falta `tailwind.css`, y no hay anchos distintos. Que las 96 del «antes» no tengan CDN es lo normal: se tomaron con la `v8.4`.

| Diferencia | Explicación |
| :--------- | :---------- |
| Falta el selector `.hover\:text-yellow-400:hover` (1.049 antes, 1.053 ahora) | Esperada: los seis elementos usan ahora `dark:hover:text-yellow-400` |
| `font-family`: `"Bebas Neue", cursive` → `"Bebas Neue", sans-serif` (196 veces, 96 capturas) | Esperada: es AUD-02-018. Con la fuente cargada no se ve |
| `color` de `rgb(251, 191, 36)` a `rgb(133, 77, 14)` (158 veces, 40 capturas) | Esperada: es el texto `primary` en modo claro. Las otras ocho propiedades con las mismas cifras (relleno y trazo de texto, cursor, contornos, líneas) copian el valor de `color` |
| Estructura: 84 reemplazos de la lista de clases | Esperada: son los seis elementos cuyo `hover` se corrigió, repetidos por pantalla, ancho y tema (21 por cada combinación de ancho y tema) |
| `opacity` en Trabajo semanal (4 capturas) | No es del cambio: el elemento tiene `animate-pulse` y cada captura lo toma en un instante distinto |
| Anchos que difieren en 1/64 de píxel en Estadísticas de pagos (4 capturas) y en «Duplicar» (1 captura, oscuro 1280) | No se ve: es la unidad mínima de dibujo de Edge. La causa no se investigó |

**Modo oscuro:** el informe no separa por tema, así que se buscó `rgb(133, 77, 14)` en las capturas oscuras: solo está en el listado, 8 veces por ancho antes y después (un `text-yellow-800` que ya existía). Ningún texto oscuro pasó a café.

### Contraste (mínimo 4,5:1; 3:1 en texto grande e íconos)

Medido con `browser_evaluate` en las pantallas de la lista y en el acceso, en claro y oscuro. No hay clases de color por ancho (`sm:`, `md:`…), así que una pasada por tema cubre 360 y 1280.

| Texto `primary` | Resultado |
| :-------------- | :-------- |
| Claro | Ninguno bajo el mínimo. El más bajo, 6,38:1, sobre `yellow-100`; sobre blanco, 6,85:1 |
| Oscuro | Ninguno bajo el mínimo. El más bajo, 7,72:1 |
| Puntero sobre enlaces (Historial de pagos y Estadísticas de pagos) | `#713F12` en claro; amarillo en oscuro |

La medición marcó además seis íconos en claro como «primary» (2,56:1): son las flechas del menú (`_nav.html`), que en reposo son `slate-400` y solo toman `primary` al pasar el puntero (`group-hover:text-primary`). Son anteriores a este cambio.

**Ya existían (solo se informan):** en claro, `slate-400` y `slate-300` sobre fondos claros (1,48 a 2,56), `yellow-600` y `yellow-500` usados como texto (1,84 a 3,32), verdes (2,18 a 3,77), blanco sobre el verde de WhatsApp (1,98) y sobre `green-600` (3,30), rojos (3,03 a 4,41) y Select2 abierto (2,85 y 2,90). En oscuro, `slate-500` y `slate-600` sobre superficies casi negras (2,37 a 4,16), `slate-300` sobre blanco (1,48), blanco sobre verdes y rojo claro (1,98 a 3,76) y algunos rojos (3,71 y 3,96). Son parte de AUD-06-002 (Épica 15). La alerta propia de la aplicación cumple en los dos temas.

## No verificado (parte B)

- El puntero sobre los cuatro botones de «crear rápido» de los formularios de pedido y cotización (llevan las mismas clases que los enlaces medidos).
- Safari, Firefox, el PDF (no se tocó) y los datos reales: los revisa el desarrollador.
- Las huellas `tailwind.7c90b0111c9d.css` e `index.52950b4ef766.css` son calculadas, no observadas.
