# Bitácora 08-05 · Compilación local de Tailwind con pnpm (ejecución)

- **Fecha:** 2026-12-22
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** En ejecución. ~~**Primer tramo (pasos 3 a 9) terminado**; detenida a propósito a la espera de los pasos 10 a 12 del desarrollador.~~ **Primer y segundo tramo (pasos 3 a 15 bis) terminados; detenida antes del paso 16**, a la espera de que el desarrollador compile. Ver «Segundo tramo», al final.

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
