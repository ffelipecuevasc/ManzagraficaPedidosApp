# Bitácora 08-05 · Compilación local de Tailwind con pnpm (ejecución)

- **Fecha:** 2026-12-22
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** En ejecución. **Primer tramo (pasos 3 a 9) terminado**; detenida a propósito a la espera de los pasos 10 a 12 del desarrollador.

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
