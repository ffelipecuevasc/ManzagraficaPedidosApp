# Iteración 08-08 · Política de seguridad de contenido estricta

- **Épica:** [08 · Frontend](definicion-epica-08.md)
- **Estado:** **Terminada (2026-12-24):** desplegada como `v8.9-politica-estricta` sobre `4d951b1`, en dos etapas, y día 0 conforme ([evidencia](evidencia-08-frontend/evidencia-08-08.md), [bitácora A](../../99_bitacora/epica-08-frontend/bitacora-08-08-ejecucion.md), [bitácora B](../../99_bitacora/epica-08-frontend/bitacora-08-08b-ejecucion.md)). La política bloquea en producción, con `CSP_MODO` sin definir. Sin verificar: Safari, Firefox, lector de pantalla y las páginas 404 y 500 reales. Antes: `En revisión`, `En ejecución` (bloque A) y `Pendiente`, redactada el 2026-12-24.
- **Aprobación (2026-12-24, del desarrollador):** inicio; D1 a D12 con la opción recomendada (A), registradas en la RDA-034; consulta previa para `PedidosApp/settings.py`, `templates/`, `static/` y archivos nuevos en `static/js/`. AUD-03-001 no se reabre. La 08-10 no está decidida.
- **Conteo de E5 en la réplica local (2026-12-24, [consola] del desarrollador):** Pedido 0, Cotizacion 0, Producto 0. D4 no se adelanta. No es un dato de producción.
- **Subfase del plan:** nueva; continúa la 04-09.
- **Depende de:** 04-09, 08-06 y 08-07 (`Terminadas`). Se redacta sobre `v8.8-librerias-locales`.
- **RDA relacionadas:** RDA-016, RDA-020 (limpieza del HTML del editor), RDA-007 (un despliegue, un propósito), RDA-010, RDA-025, RDA-033. Lo que se decida aquí quedaría en una **RDA-034**.
- **Hallazgos:** ninguno abierto en la auditoría. **Encuentra uno nuevo** (E5): el HTML guardado se ejecuta en los formularios de edición. Toca AUD-03-001 y RDA-020.
- **Cambio de esquema:** ninguno.
- **Respaldo previo:** no.
- **La espera:** 08-09.
- **Etiqueta propuesta:** `v8.9-politica-estricta`; retroceso `v8.8-librerias-locales`.
- **Base de las lecturas:** `main`, commit `7719759`, árbol limpio.

## Objetivo

Que el navegador **bloquee**, y no solo anote, todo script, estilo o recurso que la aplicación no declare. Para eso hay que sacar primero lo que hoy va escrito dentro de las páginas. **Las pantallas se ven y se comportan igual**, salvo lo que una decisión cambie a propósito.

## Cómo se lee este documento

- **[verificado]:** lo leí en el código o en los documentos de `main`.
- **[navegador]:** lo medí con Playwright en `127.0.0.1:8001`, base inventada `manzagrafica_e2e`.
- **[consola]:** salida de un comando que corrí.
- **[derivado]:** cuenta hecha a partir de lo anterior.
- **[inferido]:** deducción sin probar.
- **[dicho]:** lo dijo el desarrollador.
- **No verificado:** no lo pude comprobar.

## Qué pasa hoy

### E1. La política solo observa [verificado]

`PedidosApp/settings.py:326-347` define `SECURE_CSP_REPORT_ONLY` (nueve directivas, solo `'self'`, más `data:` en imágenes) y la variable `CSP_OBSERVACION`. No define `SECURE_CSP`. El middleware está en `:125` y los procesadores de contexto (`:146-150`) no incluyen `csp`, así que hoy no hay nonce disponible. **La política no protege contra nada.**

### E2. Lo que hay escrito dentro de las plantillas [verificado]

| Qué | Archivo y línea | ¿La política estricta lo bloquea? |
| :-- | :-------------- | :-------------------------------- |
| `<script>` sin `src` (3) | `templates/registration/login.html:114-146` (doble envío del acceso) | sí |
| | `pedidos/templates/pedidos/pedidos/pedido_form.html:497-529` (doble envío del pedido, 00-07) | sí |
| | `pedidos/templates/pedidos/productos/producto_form.html:136-157` (calcula el bruto) | sí |
| Manejadores `on…=` (3) | `pedidos/templates/pedidos/pagos/pago_detail.html:24` (`window.print()`) | sí |
| | `pedidos/templates/pedidos/pedidos/pedido_detail.html:18` (`window.print()`) | sí |
| | `templates/500.html:24` (`location.reload()`) | sí |
| Atributos `style=` (5) | `pedidos/templates/pedidos/panel/dashboard.html:128` (gráfico circular) y `:190` (barras de clientes, dentro de un bucle) | sí |
| | `pedidos/templates/pedidos/estadisticas/estadisticas_pagos.html:157`, `:168`, `:179` (barras) | sí |
| Bloque `<style>` (1) | `pedidos/templates/pedidos/trabajo_semanal/trabajo_semanal.html:7-12` (anillo con `{{ nivel_presion }}`) | sí |
| `<style>` (1) y `style=` (10) del PDF | `pedidos/templates/pedidos/pdf/cotizacion_pdf.html` | **no:** la lee WeasyPrint en el servidor, no el navegador |

- Los 15 `style=` de un conteo rápido son **5 de pantallas y 10 del PDF** [derivado].
- La 04-09 contó 8 en pantallas; los 3 de `estadisticas_bd.html` desaparecieron en la 06-04 [verificado].
- Ninguno de los tres scripts usa etiquetas de plantilla: se pueden mover tal cual a archivos.
- Ninguna vista ni etiqueta propia genera `style=` ni `on…=` en Python [verificado, búsqueda en `pedidos/`].

### E3. Lo que se genera mientras la página funciona

| Pieza | Qué hace | ¿Se bloquea? |
| :---- | :------- | :----------- |
| `index.js` | Arma la tabla de ítems sin `style` ni `on…` (08-07). Cambia estilos con `.style.x` y `.css()` | no [verificado y navegador] |
| `restaurar_bd.js` | Sin estilos ni HTML | no [verificado] |
| Select2 | Lee el atributo `style` y ajusta con `.css()` | no [navegador] |
| jQuery | Prueba el navegador con `style.cssText` | no [navegador] |
| **Summernote, cuadro de ayuda** | Crea 28 `<label style="width: 180px; margin-right: 10px;">`: pone el estilo con `.css()`, lo convierte a texto con `.html()` y lo vuelve a insertar | **sí: 28 por cada editor creado** [navegador y verificado en `createShortcutList`] |
| Summernote, resto | Alto del editor, ventanas ocultas, texto de ayuda | no [navegador] |
| Imágenes `data:` | `tailwind.css` (flechas y casillas de `@tailwindcss/forms`) y la hoja de Summernote | **permitidas solo si `img-src` mantiene `data:`** [verificado] |
| Fuentes | Inter, Bebas Neue y la de Summernote, del mismo sitio | no [verificado] |
| `eval` o `new Function` | No aparecen en `index.js`, jQuery, Select2 ni Summernote | no hace falta `'unsafe-eval'` [consola] |

**La diferencia que decide todo:** `elemento.style.height = "200px"` está permitido; un atributo `style` que llega **como texto HTML** no. En el inspector se ven iguales, pero solo el segundo genera infracción. Se comprobó en «Nuevo pedido»: el alto del editor aparece como atributo y no se reporta; las 28 etiquetas de ayuda sí [navegador].

### E4. Infracciones medidas [navegador]

1280 × 800, modo claro con un cambio a oscuro, política en observación.

| Pantalla | Infracciones | De qué |
| :------- | :----------- | :----- |
| Acceso | 1 | script en línea |
| Nuevo pedido | 29 | 1 script y 28 estilos; **28 más al cambiar de tema** |
| Editar pedido | 29 | ídem |
| Nueva cotización | 28 | estilos del editor |
| Nuevo y editar producto | 29 | 1 script y 28 estilos |
| Detalle de pedido y detalle de pago | 1 cada una | manejador de «Imprimir» |
| Trabajo semanal | 1 | bloque `<style>` |
| Estadísticas de pagos | 3 | `style=` de las barras |
| Listados de pedidos, cotizaciones, productos y clientes; detalle de cotización y de producto; ingresar y editar pago; nuevo cliente; reabrir y eliminar pedido; estadísticas de pedidos; acceso del administrador | 0 | — |

En «Nuevo pedido» se eligió cliente y producto, se agregó un ítem, se escribió, se puso y quitó negrita, se hizo una lista, se borró el formato y se cambió de tema: **sin infracciones distintas de las de la tabla**. No se guardó nada.

**Sin medir:** el panel (ejecuta la mantención diaria), el listado de pagos, editar y convertir cotización (las probadas ya estaban convertidas), editar y eliminar clientes, el interior del administrador, las tres pantallas de «Base de Datos» (superusuario), las páginas 404 y 500, el PDF, 360 px, Safari y Firefox. En el panel se esperan hasta 6: el gráfico y hasta 5 barras [derivado].

### E5. El contenido guardado se ejecuta al editar [navegador]

- La 04-07 limpia el HTML del editor **al guardar** y **al mostrarlo** en los detalles (`pedidos/sanitizar.py`).
- El formulario de edición no pasa por ninguno de los dos: entrega al editor el valor tal como está en la base, y Summernote lo inserta como HTML.
- **Comprobado:** en un pedido inventado se guardó, sin pasar por el formulario, una imagen rota con `onerror` que solo escribe una marca en la consola. Al abrir «Editar pedido», **la marca apareció: el código se ejecutó**. El pedido se dejó como estaba.
- **A quién afecta:** solo a filas escritas antes de la 04-07 o sin pasar por los formularios (duplicar y convertir copian el texto tal cual: `services/pedidos.py:152`, `services/cotizaciones.py:101`). **No verificado** cuántas hay en producción. La 04-07 registró pedidos antiguos con imágenes `data:`, que no ejecutan nada.
- La política estricta lo bloquea (segunda capa). La corrección de fondo es D4.
- **Estilos antiguos guardados:** un `style=` en esas filas se bloquearía en el editor y se vería sin formato. No cambia lo que se guarda: hoy el guardado ya lo quita [derivado].

Para contar en la réplica, dentro de `python manage.py shell` (**no probado**: un hook no me dejó ejecutarlo; solo entrega conteos):

```python
from pedidos.models import Pedido, Cotizacion, Producto
patron = r'<script|<[^>]+ on[a-z]+ *='
for modelo, campo in ((Pedido, 'detalles_pedido'), (Cotizacion, 'detalles'), (Producto, 'descripcion')):
    print(modelo.__name__, modelo.objects.filter(**{campo + '__iregex': patron}).count())
```

Si alguno da más que 0, conviene adelantar D4 (se puede desplegar sola).

### E6. Páginas que genera Django [verificado]

| Página | Qué pasa con la política estricta |
| :----- | :-------------------------------- |
| Depuración (`DEBUG=True`) | Django la exime (`csp_override({})` en `views/debug.py`) |
| Falla de CSRF (403) | Trae un `<style>` sin eximir: se vería sin formato, con el texto legible [inferido] |
| Administrador | `change_list.html` tiene un `<style>` que solo se pinta con las acciones desactivadas arriba y abajo; no es el caso. El interior está **sin medir** |
| PDF de cotización | La respuesta lleva la cabecera. **No verificado** si el visor del navegador se ve afectado |

### E7. Pruebas que fijan lo de hoy [verificado]

| Archivo | Qué fija | Qué le pasa |
| :------ | :------- | :---------- |
| `test_csp.py` | Solo observación, `SECURE_CSP` vacío, sin `frame-ancestors`, `CSP_OBSERVACION` | se reescribe a propósito |
| `test_bloqueo_envio.py:49-55` | El script de la 00-07 dentro del HTML del pedido | cambia a propósito |
| `test_parciales.py` | Scripts del acceso y de la base | cambia si se agregan archivos |
| `test_librerias.py` | Qué pide cada pantalla | posiblemente cambie [inferido] |
| `test_plantillas_y_estaticos.py` | `collectstatic` con manifiesto, huella de `tailwind.css` | cubre los archivos nuevos |

### E8. Servidor [verificado]

`collectstatic` con huella solo en producción. `/static/` responde sin `Cache-Control` (evidencia 08-06): cada archivo nuevo puede sumar una revalidación de unos 155 ms por página (una muestra).

## Explicación para principiante

### XSS: el problema

*Cross-site scripting* es lograr que el navegador de otra persona ejecute código que tú escribiste, dentro de un sitio en el que ella confía. Corre con su sesión: puede leer lo que ve y enviar formularios a su nombre.

```html
<!-- Ejemplo: no es código del proyecto. Alguien guarda esto como «detalle» de un pedido. -->
<img src="no-existe" onerror="fetch('/accion', { method: 'POST' })">
```

La imagen no carga, se dispara `onerror` y el código corre. La primera defensa es **limpiar** el texto (04-07). La CSP es la segunda, para cuando la limpieza falla o no alcanza un camino, como en E5.

### CSP: la lista de lo permitido

Una *Content Security Policy* es una cabecera con la que el servidor le dice al navegador de dónde puede cargar cada cosa.

```text
# Ejemplo: no es código del proyecto.
Content-Security-Policy: default-src 'self'; script-src 'self'; img-src 'self' data:
```

`'self'` es «solo mi propio sitio». Con eso, el navegador **no ejecuta nada escrito dentro de la página**, porque no puede distinguir tu script del que inyectó otro.

### Solo reporte frente a bloqueo

| Cabecera | Qué hace el navegador |
| :------- | :-------------------- |
| `Content-Security-Policy-Report-Only` | Anota en la consola y **deja pasar todo**. Es lo de hoy |
| `Content-Security-Policy` | **Bloquea**. Lo bloqueado no corre ni se ve, y la página no avisa al usuario |

### Nonce: una contraseña de un solo uso

El servidor inventa un valor distinto en cada respuesta, lo pone en la cabecera y en los `<script>` legítimos. El atacante no puede adivinarlo.

```html
<!-- Ejemplo: no es código del proyecto. Cabecera: script-src 'self' 'nonce-Xy9' -->
<script nonce="Xy9">console.log('corre');</script>
<script>console.log('bloqueado');</script>
```

### Por qué un nonce no cubre `style="…"` ni `onclick="…"`

El nonce es un atributo **de una etiqueta** `<script>` o `<style>`. Un `onclick` o un `style` son atributos **de otra etiqueta**: no hay dónde ponerles el nonce, y la norma dice que no aplica.

```html
<!-- Ejemplo: no es código del proyecto. Los tres quedan bloqueados aunque exista un nonce. -->
<button nonce="Xy9" onclick="imprimir()">Imprimir</button>
<div style="width: 40%"></div>
<div nonce="Xy9" style="width: 40%"></div>
```

Las salidas son quitar el atributo (lo recomendado) o abrir `'unsafe-inline'`, que también deja entrar lo del atacante. En cambio, esto **sí** está permitido, porque lo ejecuta un archivo propio:

```js
// Ejemplo: no es código del proyecto. Archivo externo servido por el mismo sitio.
document.querySelector('[data-accion="imprimir"]').addEventListener('click', () => window.print());
document.querySelector('.barra').style.width = '40%';
```

## Alcance

**Bloque A · Sacar lo que va en línea** (la política sigue igual)

1. Los 3 scripts a archivos en `static/js/` (D1) y los 3 manejadores a `addEventListener` (D2).
2. Las barras y los gráficos sin `style=` ni `<style>` (D3).
3. El editor recibe el contenido limpio (D4) y deja de crear estilos en su cuadro de ayuda (D5).

**Bloque B · Bloquear**

4. `SECURE_CSP` con la política final (D9) y la variable para volver a observar o apagar (D7, D8).
5. Guardias que impidan volver a escribir código en línea.
6. `docs/operacion/`: política, despliegue y flujos.

## Fuera de alcance

- Cambios visuales (Épica 15), salvo lo mínimo para conservar el aspecto de barras y gráficos.
- AUD-05-028, 029 y 030 (impresión y gráficos SVG): no se corrigen de paso.
- La plantilla 403 propia (09-01, decisión D4 de la 08-02).
- Cambiar versiones o editar archivos de `static/vendor/`.
- Recibir reportes (salvo que D10 diga otra cosa), `Permissions-Policy` y *Trusted Types*.
- Limpiar datos guardados en la base.
- AUD-05-005 y el candado de precio (sección «Pendientes de la Épica 08»).

## Quién hace qué

| Desarrollador | Agente |
| :------------ | :----- |
| Aprobar el inicio, resolver D1 a D12 y dar la consulta previa | Pruebas en rojo, código, documentos y bitácora |
| Contar las filas de E5 en la réplica | Entregar el comando |
| `python scripts/compilar_css.py` | Revisión con Playwright en el 8001 |
| Pantallas de superusuario, administrador, datos reales, PDF y teléfono | — |
| `.env` y `.env.example`, commit, etiqueta, despliegue y día 0 | Proponer las líneas |

## Consulta previa

| Qué | Por qué se consulta |
| :-- | :------------------ |
| `PedidosApp/settings.py` | Configuración |
| `.env.example` (lo edita el desarrollador) | Configuración |
| Editar `templates/` y `static/` | Fuera de «Permitido sin consulta» |
| Archivos nuevos en `static/js/` | — |

Sin dependencias, migraciones ni cambios de consultas. No suma importaciones al arranque: la limpieza del HTML ya se importa dentro de la función [verificado].

## Decisiones

**Resueltas el 2026-12-24:** en las doce, la opción recomendada (A). Las tablas se conservan como registro.

### D1 · Los tres scripts: ¿nonce o archivos?

| Opción | Pros | Costo |
| :----- | :--- | :---- |
| **A (recomendada):** moverlos tal cual a `static/js/` (`acceso.js`, `pedido_envio.js`, `producto_bruto.js`) | Política de solo `'self'`, sin nonce ni procesador de contexto; los archivos se guardan en caché | Una petición más en tres pantallas (E8) |
| B: nonce | No se mueve nada | Cambia `TEMPLATES` y la política; cada script futuro necesita el atributo; no sirve para D2 ni D3 |
| C: huella (`sha256-…`) de cada script en la política | No se mueve nada | Cambiar un espacio en el script lo bloquea en silencio |

### D2 · Los tres manejadores `on…=`

| Opción | Pros | Costo |
| :----- | :--- | :---- |
| **A (recomendada):** `data-accion="imprimir"` o `"recargar"` y una escucha en `index.js` | Un solo lugar; la 500 ya carga `index.js` | Pocas líneas y sus pruebas |
| B: `'unsafe-hashes'` con la huella de cada manejador | Sin tocar plantillas | Debilita la política y depende del texto exacto |
| C: para «Recargar», un enlace `href=""` | Funciona sin JavaScript | Cambia el comportamiento (una pantalla enviada por POST se pide por GET); «Imprimir» sigue necesitando A |

### D3 · ¿Cómo se quitan los `style=` y el `<style>`?

| Opción | Pros | Costo |
| :----- | :--- | :---- |
| **A (recomendada):** SVG con atributos (`width`, `stroke-dasharray`, `pathLength="100"`), como en la 06-04 | Valores exactos sin JavaScript; es lo que usa la Épica 15 | Rehacer el dibujo de 1 gráfico circular, 1 anillo y 4 juegos de barras, y compararlos |
| B: clases por tramos (`w-[5%]`, `w-[10%]`…) | Sin SVG | Se redondean los valores; no resuelve los gráficos circulares |
| C: `data-valor` y un script que asigne `.style` | Cambio chico en la plantilla | Sin JavaScript no hay gráficos; un archivo más |
| D: `style-src-attr 'unsafe-inline'` | Nada que rehacer | Reabre los estilos inyectados en todo el sitio |

Con A, los números van con `unlocalize`: los SVG ya fallaron por la coma decimal (AUD-05-029 y 030). Hoy los porcentajes de las barras son enteros; los cortes del gráfico circular pueden tener decimales [verificado].

### D4 · El contenido guardado en el editor (E5)

| Opción | Pros | Costo |
| :----- | :--- | :---- |
| **A (recomendada):** un control de formulario propio que limpie el valor **al pintarlo** (también cuando el formulario vuelve con errores), en los tres campos | Cierra el camino de E5 aunque la política esté apagada; sin tocar datos | Unas líneas en `forms.py` y una prueba; el editor muestra lo que de todos modos se guardaría |
| B: dejarlo a la política | Nada que escribir | Con `CSP_MODO=observar` o `apagar`, y en navegadores sin CSP, el código corre |
| C: limpiar la base | Los datos quedan sanos | Escribe sobre datos reales; necesita respaldo, ensayo y decisión aparte |

### D5 · Los 28 estilos del cuadro de ayuda de Summernote

El cuadro no se puede abrir desde la barra configurada.

| Opción | Pros | Costo |
| :----- | :--- | :---- |
| **A (recomendada):** crear el editor sin el módulo `helpDialog` (opción `modules` en `index.js`) | Sin excepciones en la política ni editar la librería | Depende de una opción poco usada: se prueba (**no probado**) |
| B: permitir esa huella (`'unsafe-hashes' 'sha256-J7S43U7P4IyRwR2p1HK6h8nBUj1WYn8uQhCoaTy1GMU='`) | Una línea; permite solo ese texto | La huella cambia al actualizar la librería |
| C: `'unsafe-inline'` en estilos | Sin trabajo | Pierde la protección de estilos |
| D: dejar que se bloquee | Sin trabajo | Ruido en la consola que esconde fallas reales; rompe el criterio «cero infracciones» |

```js
// Ejemplo de la opción A: no es código del proyecto.
const modulos = $.extend({}, $.summernote.options.modules);
delete modulos.helpDialog;
$('.editor').summernote({ modules: modulos });
```

### D6 · ¿Una parte o dos?

| Opción | Pros | Costo |
| :----- | :--- | :---- |
| **A (recomendada):** una entrega y una etiqueta; en producción arranca observando y el bloqueo se activa después con el `.env` (D7) | Se prueba con datos reales antes de bloquear; un solo `collectstatic` | Dos recorridos de pantallas; retroceder de etiqueta deshace todo |
| B: dos despliegues (`v8.9-sin-codigo-en-linea` y `v8.10-politica-estricta`) | Cada cambio con su retroceso (lectura estricta de RDA-007) | Dos despliegues y dos días 0 |
| C: bloquear directo | Lo más corto | Cualquier olvido rompe en silencio frente al cliente |

### D7 · ¿Cómo se pasa de observar a bloquear?

| Opción | Pros | Costo |
| :----- | :--- | :---- |
| **A (recomendada):** variable `CSP_MODO`; **sin definir, bloquea**. El servidor se prepara con `CSP_MODO=observar` antes del despliegue y se borra la línea después | Tu PC y las pruebas trabajan bloqueando: un descuido se ve ahí; activar no requiere código | Si olvidas la línea, se despliega bloqueando: el paso la comprueba |
| B: sin definir, observa; `CSP_MODO=bloquear` activa | Olvidar la línea no rompe nada | En local y en las pruebas no se bloquea salvo que se configure |
| C: cambiar `settings.py` en un segundo despliegue | Sin variable nueva para activar | Otro despliegue, y sin interruptor |

### D8 · Interruptor de emergencia sin desplegar código

| Opción | Pros | Costo |
| :----- | :--- | :---- |
| **A (recomendada):** `CSP_MODO` con `observar` o `apagar` (texto exacto) y un Reload; cualquier otro valor bloquea y nunca detiene el arranque | Un solo interruptor con tres estados | Reemplaza a `CSP_OBSERVACION` (04-09): hay que actualizar documentos y pruebas |
| B: conservar `CSP_OBSERVACION` y agregar `CSP_BLOQUEO` | Sin renombrar | Dos variables y cuatro combinaciones |
| C: solo volver a la etiqueta anterior | Sin variables | Requiere consola y `collectstatic` en plena emergencia |

No deja memoria en el navegador (a diferencia de HSTS): rige desde la siguiente carga [inferido].

### D9 · ¿Qué directivas?

| Opción | Pros | Costo |
| :----- | :--- | :---- |
| **A (recomendada):** las nueve de hoy más `frame-ancestors 'none'` | Impide que otro sitio muestre la aplicación en un marco; es el reemplazo actual de `X-Frame-Options`, que se conserva | Cambia una prueba de la 04-09 |
| B: las nueve de hoy | Sin cambios | Se depende solo de `X-Frame-Options` |
| C: `default-src 'none'` y declarar todo | La más cerrada | Más fácil olvidar un tipo de recurso |

Con A: `default-src`, `script-src`, `style-src`, `font-src`, `connect-src`, `base-uri` y `form-action` en `'self'`; `img-src 'self' data:`; `object-src 'none'`; `frame-ancestors 'none'`. Sin `'unsafe-inline'`, `'unsafe-eval'` ni `upgrade-insecure-requests` (ya hay HSTS y no queda nada externo). `frame-ancestors` no tiene efecto en modo observación.

### D10 · ¿Conviene recibir reportes?

| Opción | Pros | Costo |
| :----- | :--- | :---- |
| **A (recomendada):** no; se mira la consola (D4 de la 04-09) | Sin superficie nueva | Una falla en el equipo del cliente solo se sabe si la informa |
| B: una ruta propia que anote en `server.log` | Aviso de fallas reales | Ruta que acepta POST sin sesión ni CSRF, ruido de extensiones, disco y CPU del único proceso; necesita límite |
| C: servicio externo | Panel listo | Enviaría direcciones de pantallas a un tercero; no se propone |

### D11 · El PDF

| Opción | Pros | Costo |
| :----- | :--- | :---- |
| **A (recomendada):** probarlo bloqueando y solo si falla, eximir esa vista con `csp_override` | Sin excepciones preventivas | Lo prueba el desarrollador en Edge o Chrome y en el teléfono |
| B: eximirla desde ya | Sin riesgo de PDF en blanco | Una excepción quizá innecesaria |

### D12 · La página de falla de CSRF

| Opción | Pros | Costo |
| :----- | :--- | :---- |
| **A (recomendada):** aceptar que se vea sin formato; la plantilla 403 es de la 09-01 | Nada que hacer ahora | Una página rara de ver, fea hasta la 09-01 |
| B: agregar `templates/403_csrf.html` | Se ve bien | Adelanta trabajo de la 09-01 |

## Supuestos

- **S1.** Las pantallas sin medir de E4 no traen piezas que no estén en E2 y E3.
- **S2.** Chrome o Edge en el equipo del cliente; no se ha preguntado y no cambia la política.
- **S3.** El proxy de PythonAnywhere entrega la cabecera que bloquea igual que la de observación.

## Pasos

0. Aprobación, consulta previa y decisiones.
1. Línea base: suite en verde, `check`, y capturas en `.playwright-mcp/` del panel, Finanzas y Trabajo semanal para comparar.
2. Guardias G40 a G48 escritas y vistas en rojo.

**Bloque A**

3. Scripts a archivos y manejadores a escuchas.
4. Barras y gráficos en SVG.
5. Control de formulario que limpia al pintar; editor sin `helpDialog`.
6. `python scripts/compilar_css.py` (desarrollador) y suite completa.
7. Playwright en observación: **cero `[Report Only]`** en las pantallas de E4.

**Bloque B**

8. `SECURE_CSP`, `CSP_MODO` y reescritura de `test_csp.py`.
9. Suite, `check`, `check --deploy` y `makemigrations --check --dry-run`.
10. Flujos F1 a F7 **bloqueando**, en claro y oscuro, a 360 y 1280. El comando del 8001 no cambia: sin la variable, bloquea.
11. Mutaciones (devolver un `onclick` y un `style=` y ver las guardias en rojo), documentos y bitácora.

## Pruebas en rojo

| Guardia | Comprueba | Hoy |
| :------ | :-------- | :-- |
| **G40** | Ninguna plantilla del navegador (todas salvo la del PDF) tiene `<script>` sin `src` | falla (3) |
| **G41** | Ninguna tiene atributos `on…=` | falla (3) |
| **G42** | Ninguna tiene `style=` ni `<style>` | falla (5 y 1) |
| **G43** | Cada ruta, dibujada con datos, no trae nada de G40 a G42 (cubre controles y etiquetas propias) | falla |
| **G44** | Sin `CSP_MODO`, `SECURE_CSP` es la política de D9 y no hay cabecera de observación; `observar`, `apagar` y otros valores, en procesos hijos | falla |
| **G45** | Los tres campos del editor entregan el valor limpio, al editar y con errores | falla |
| **G46** | `index.js` crea el editor sin `helpDialog` | falla |
| **G47** | Barras y gráficos: atributos SVG con los valores del contexto, sin coma decimal | falla |
| **G48** | Acceso, pedido y producto cargan su archivo, y el archivo conserva el bloqueo de doble envío y el cálculo del bruto | falla |

Las guardias leen código y HTML: **no prueban lo que hace el navegador**. Eso lo prueban los flujos con la consola abierta.

### Flujos (datos inventados, bloqueando, consola abierta: cero infracciones y cero errores)

| Flujo | Qué se hace |
| :---- | :---------- |
| F1 | Pedido nuevo: buscar cliente, creación rápida de cliente y de producto, agregar ítems, cambiar un precio con Enter y quitar uno, negrita, lista, borrar formato, pegar varias líneas, cambiar de tema con texto escrito, abono y guardar. El botón muestra «Guardando…» |
| F2 | Editar ese pedido: ítems, cliente y texto cargan. Con la marca de E5 puesta a mano, no se ejecuta |
| F3 | Cotización nueva, editarla y convertirla |
| F4 | Producto nuevo con descripción (el bruto se calcula solo) y editarlo |
| F5 | Pago desde el pedido, desde el menú y edición; «Imprimir» en el detalle de pedido y de pago |
| F6 | Superusuario (desarrollador): «Restaurar BD» con el `.sql` que se rechaza (Cancelar, Escape y Enter), «Respaldar BD», estadísticas de la base y el administrador (listados y filtros). **Nunca con un respaldo de verdad** |
| F7 | Acceso (botón «Ingresando…»), panel (gráfico circular y barras), Trabajo semanal (anillo), las dos estadísticas, listados, PDF, 404, 500 («Recargar») y la cabecera en la pestaña Red |

## Criterios de aceptación

Marcados al cierre (2026-12-24); las salvedades van en cada uno.

- [x] La respuesta trae `Content-Security-Policy` con la política de D9 y no trae la de observación. (En local y en producción.)
- [x] Ninguna plantilla del navegador tiene scripts, estilos ni manejadores en línea (G40 a G43).
- [x] F1 a F7 sin infracciones ni errores en la consola. (F1 a F5 y F7, el agente con Playwright; F6, el desarrollador, «todo bien», sin conteo por pantalla. **Salvedades:** las interacciones, solo a 1280 en claro; la 404 de F7 **no se abrió en un navegador**: la cubren la suite y las guardias.)
- [x] Barras y gráficos muestran los mismos porcentajes que antes, comparados con las capturas del paso 1.
- [x] Imprimir, recargar, el doble envío y el cálculo del bruto funcionan. (**Salvedad:** «Ingresando…» se vio [dicho]; el botón del pedido desactivado durante el envío lo fija G48 y no se observó.)
- [x] El contenido guardado con código no se ejecuta en ningún formulario de edición, **también con `CSP_MODO=apagar`**. (Con registros en memoria y los formularios reales, y con G45; no con un registro guardado en la base.)
- [x] `observar` y `apagar` hacen lo que dicen, probado en local.
- [x] Suite en verde, `check` sin errores y sin migraciones.
- [x] En producción: día 0 en las dos etapas, con evidencia. ([Evidencia](evidencia-08-frontend/evidencia-08-08.md). No se informaron el conteo por pantalla ni las cifras del segundo arranque.)

## Despliegue, día 0, retroceso y evidencia

**Antes (en tu PC):** `compilar_css.py`, suite, `check`, `check --deploy` de producción, `makemigrations --check --dry-run`, el conteo de E5 en la réplica, F6 y el PDF, `git status --short` vacío, etiqueta anotada `v8.9-politica-estricta` y `git push`. `git diff --stat v8.8-librerias-locales v8.9-politica-estricta -- requirements.txt pedidos/migrations` sale vacío.

**Etapa 1 · Observando**

1. En el `.env` del servidor (pestaña **Files**) agrega `CSP_MODO=observar`. La `v8.8` la ignora.
2. Línea base: `git describe --tags`, `git status --short`, conteo de `nivel=ERROR` y `grep -c '^CSP_MODO=observar$' .env`, que debe responder `1`. **Si responde 0, no sigas.**
3. Seguidos y sin pausa: `git fetch origin --tags`, `git checkout v8.9-politica-estricta`, `python manage.py collectstatic --noinput` y **un** Reload. Si `collectstatic` falla, no recargues: retrocede.
4. Recorre las pantallas sin guardar, con la consola abierta: la cabecera es `…-Report-Only` y **no aparece ningún `[Report Only]`**. Si aparece uno, anota directiva y pantalla (sin textos ni direcciones con parámetros) y **no pases a la etapa 2**.

**Etapa 2 · Bloqueando** (el mismo día o después, en un momento de poco uso)

5. Borra la línea `CSP_MODO=observar` y haz un Reload.
6. Pestaña Red: llega `Content-Security-Policy` y no `…-Report-Only`.
7. Sin guardar: panel, Finanzas, Trabajo semanal, «Nuevo pedido» (agregar y quitar un ítem, escribir, cambiar de tema), «Nuevo producto» (el bruto), «Imprimir», un PDF, ~~«Restaurar BD» (abrir el diálogo y **cancelar**)~~ «Restaurar BD» (solo mirar la pantalla; corregido el 2026-12-24: sin un archivo el diálogo no se abre), administrador, claro, oscuro y teléfono.
8. Los días siguientes, pregunta a quien usa el sistema si algo dejó de responder.

**Evidencia** (`evidencia-08-frontend/evidencia-08-08.md`, sin nombres ni montos): horas de checkout y Reload, cabeceras de las dos etapas (solo el nombre y las directivas), conteo de infracciones por pantalla, `nivel=ERROR` antes y después y `aplicacion_lista`.

**Retroceso**

| Nivel | Cuándo | Qué |
| :---- | :----- | :-- |
| 1 | Algo dejó de funcionar o de verse | `CSP_MODO=observar` y Reload. Sin código |
| 2 | La falla sigue observando (es del código movido o de los SVG) | `git checkout v8.8-librerias-locales`, `python manage.py collectstatic --noinput`, `check` y Reload |

No hay datos que deshacer. Con el nivel 2 vuelve el modo observación y vuelve E5.

## Riesgos

| # | Riesgo: pantallas que fallan **en silencio** | Qué lo contiene |
| :- | :------------------------------------------- | :-------------- |
| 1 | Una barra con el estilo bloqueado se ve **al 100 %**: el dato mostrado es falso y nadie ve un error | G42, G43, G47 y la comparación de F7 |
| 2 | El anillo de Trabajo semanal o el gráfico del panel desaparecen | ídem |
| 3 | El doble envío deja de bloquearse en la pantalla. El pedido no se duplica por el envío único del servidor (03-04) | G48 y F1 |
| 4 | El bruto del producto queda vacío; «Imprimir» y «Recargar» no hacen nada | G48, F4, F5 y F7 |
| 5 | Sin `data:` en `img-src` desaparecen las flechas de los selectores y las marcas de las casillas | D9 y G44 |
| 6 | Una pantalla sin medir (administrador, «Base de Datos», 500, PDF) falla | F6, F7 y etapa 1 |
| 7 | Una plantilla futura agrega un `onclick` | G40 a G43, y en local ya bloquea |
| 8 | Extensiones del navegador que inyectan estilos generan ruido | No son de la aplicación: probar en una ventana sin extensiones |
| 9 | `collectstatic` falla o se omite: 500 en las pantallas con archivos nuevos | Orden del despliegue |
| 10 | Desactivar `helpDialog` afecta al editor | F1 a F4; alternativa D5-B |

## Contradicciones y avisos

1. La definición (alcance 8) dice «con `nonce` para los scripts en línea que queden». Con D1 = A y D2 = A no queda ninguno: no se usa nonce.
2. La 04-09 dice que esta iteración puede quitar `data:` de `img-src`, porque no lo observó. **No se puede:** `tailwind.css` y Summernote lo usan (E3).
3. D8-A reemplaza el interruptor `CSP_OBSERVACION` de la 04-09 (su D3), y D9-A revierte su prueba «sin `frame-ancestors`».
4. RDA-020 y AUD-03-001 dan por cubierto el HTML del editor al guardar y al mostrar. **El formulario de edición no quedó cubierto** (E5). AUD-03-001 no se reabre aquí: se decide al aprobar.
5. La definición pide «la política estricta sin violaciones»: con D12-A, la página de falla de CSRF queda como excepción conocida.
6. El registro (sección 4, 2026-11-04) asigna la página de CSRF a la Épica 08; la 08-02 (D4) la dejó en la 09-01.
7. La definición no prevé una iteración para AUD-05-005, el candado de precio ni AUD-05-004.

## Pendientes de la Épica 08 sin iteración

**Al cierre de la 08-08 (2026-12-24), la 08-10 (AUD-05-005 y candado de precio) sigue sin decidir.** No está redactada.

No se redactan. Propuesta para decidir:

| Pendiente | Propuesta | Motivo |
| :-------- | :-------- | :----- |
| AUD-05-005 (precio que parte en 0) y **candado de precio** (ITM-03) | Una iteración **08-10**, los dos juntos, después de la 08-08 y **antes de la 08-09** | Tocan el mismo campo; `is_superuser` alcanza para la pantalla (la validación del servidor para el operador es de la 09). Necesita RDA y cerrar A-12 (`logica-de-negocio.md`). La 08-09 pasaría a depender de ella |
| Alternativa a lo anterior | Moverlos a la Épica 09, después de la 09-01 | La Épica 08 cierra antes, pero la Épica 15 rediseña esos formularios entremedio y habría que cambiar ITM-03 |
| AUD-05-004 (un éxito pintado como «restaurada») | Épica 14, agrupado por tema | Baja y ajena al propósito de la 08 |
| AUD-05-008, parte 1 (`animate-pulse`, `text-red-500`) | Épica 15, confirmar lo propuesto el 2026-12-15 | Es visual |

## Textos propuestos para documentos protegidos

Los edita el desarrollador, al ejecutar. **Aplicado en `4d951b1` (2026-12-24)**, junto con la línea de `CSP_MODO` en `.env.example`.

| Archivo y sección | Hoy | Propuesto | Por qué; si no se hace |
| :---------------- | :-- | :-------- | :--------------------- |
| `AGENTS.md`, 8, regla 17 | «Ningún recurso se carga desde un CDN ni desde otro dominio.» | Agregar: «Ninguna plantilla ni script escribe `<script>` sin `src`, `<style>`, `style=` ni `on…=`: la política de contenido los bloquea. Los valores calculados van en atributos SVG.» | Alguien escribiría un `onclick` que no hace nada |

## Datos requeridos del cliente

Ninguno. La 08-10 propuesta sí tiene una pregunta abierta (A-12).

## Avisos para las siguientes

- **08-09:** contar los archivos nuevos en las peticiones de acceso, «Nuevo pedido» y producto, y anotar que la política bloquea.
- **09-01:** la plantilla 403 reemplaza de paso la página de falla de CSRF (D12).
- **Épica 15:** sin `style=` ni `<style>`; los valores dinámicos van en SVG.
