# Bitácora 15-01 · Sistema de diseño y tokens

- **Fecha:** 2026-12-24
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** En revisión
- **Commit base:** `4598ac9`, con `main` limpio.

## Resumen

Los tokens de `DESIGN.md` 2.4 quedaron como variables CSS en claro y oscuro y expuestos en Tailwind con nombres en español. Hay un foco global de 2 px con el token `foco`, borde de campos con el token `control`, bloque de movimiento reducido y el aviso de descuento en `urgente`. Sin plantillas, dependencias ni migraciones.

## Paso 0: qué cambió desde que se redactó la iteración

La iteración se leyó sobre `e20300c` (2026-12-15). Desde entonces se ejecutaron las Épicas 07 y 08.

- La tarea 1 (`DESIGN.md`) y la 9 (dónde viven los tokens, sección 9) ya estaban hechas en `4598ac9`.
- Los estilos y el JavaScript propios ya viven en `static/` y en `frontend/entrada.css`, y Tailwind se compila en local (08-05). La tarea 2 usa ese archivo.
- El compilador ya incluía `pedidos/base_datos.py` y `static/js/`: la prueba de esas clases nació en verde y queda como resguardo.
- Seguían vigentes el borde de campos `#D1D5DB` y `#404040`, el foco sin contorno con borde amarillo y el anillo azul del plugin de formularios.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `frontend/entrada.css` | Tokens en `:root` y `.dark` como canales RGB, sombra suave, `:focus-visible` global y `prefers-reduced-motion`. `--texto-primary` se conserva y `--acento` lo usa. |
| `tailwind.config.js` | Colores, escala tipográfica, radios y sombra con nombres nuevos. No se sobrescribe ni se quita ninguna clave anterior. |
| `static/css/index.css` | Borde de campos, editor y Select2 con `control`; fuera el foco sin contorno y sus colores; opción resaltada de Select2 con `foco`; contorno del editor dibujado en su marco. |
| `static/js/index.js` | El aviso de descuento pasa de `amber` a `text-urgente`. |
| `static/css/tailwind.css` | Compilado por el desarrollador (huella `4b6e43ebdc81`). |
| `pedidos/tests/test_sistema_de_diseno.py` | Nuevo: 17 pruebas. |

## Verificación

### Peso

| Archivo | Antes | Después | Diferencia |
| :------ | ----: | ------: | ---------: |
| `static/css/tailwind.css` | 87.558 B | 89.038 B | +1.480 B (+1,7 %) |
| `static/css/index.css` | 11.200 B | 12.528 B | +1.328 B |
| `static/js/index.js` | 49.216 B | 49.194 B | −22 B |

`index.css` se midió en la copia de trabajo, con fin de línea CRLF.

El CSS compilado pasa de 1.030 a 1.032 reglas. Salen los bloques anteriores de variables y `.dark:text-amber-300`; entran los bloques nuevos, `.text-urgente`, `:focus-visible` y la consulta de movimiento reducido. No entra ninguna otra clase.

### Pruebas y comandos

- Antes: `python manage.py test pedidos` → 1.327 pruebas, `OK` (`skipped=2`).
- Pruebas primero: las 16 iniciales dieron 124 fallos de subpruebas antes de implementar, salvo la de las clases de `base_datos.py`. La 17 (contorno del editor) falló antes de su corrección.
- Después: `python manage.py test pedidos` → 1.344 pruebas, `OK` (`skipped=2`): las 1.327 anteriores y las 17 nuevas.
- `python manage.py check`: sin observaciones.
- `python manage.py makemigrations --check --dry-run`: `No changes detected`.
- Los mensajes `FileNotFoundError` de tres íconos en la salida de la suite ya estaban antes.

### Pantallas

Las revisó el agente con Playwright MCP contra `http://127.0.0.1:8001` (`manzagrafica_e2e`).

**Comparación antes y después**, 1280 px, claro y oscuro, por estilos calculados: login; pedidos (nuevo, lista, detalle, duplicar, editar, eliminar, trabajo semanal, estadísticas); clientes (lista, nuevo, eliminar); cotizaciones (lista, nueva, detalle, eliminar, convertir); productos (lista, nuevo, eliminar, detalle); pagos (lista, ingresar, detalle, eliminar, estadísticas). Son 26 pantallas y 52 combinaciones: **solo cambia el color del borde de los campos**; ni posición, ni tamaño, ni fondo, ni texto. El aviso de descuento y el foco no aparecen en una pantalla en reposo y se midieron aparte.

**360 y 768 px:** «Nuevo pedido» en claro se ve igual que antes salvo el borde. El formulario de cliente se miró en oscuro con el foco puesto, sin «antes». A 360 px el menú lateral deja casi sin ancho el contenido; ya pasaba antes (15-02).

**Teclado y foco** (contorno sólido de 2 px separado 2 px, sin sombra):

| Modo | Elementos medidos | Color | Contraste |
| :--- | :---------------- | :---- | :-------- |
| Claro | Campo de texto, fecha, buscador de Select2, botón, enlace | `#0F172A` | 17,85 sobre `#FFFFFF`; 17,08 sobre `#F9FAFB` |
| Oscuro | Campo de texto, número, fecha, lista, área de texto, búsqueda, Select2, editor, botón, enlace del menú | `#FBBF24` | 10,74 sobre `#171717`; 11,86 sobre `#0A0A0A`; 9,07 sobre `#262626` |

Ningún campo medido muestra contorno, borde ni sombra azul.

**Borde de campos**

| Modo | Antes | Después |
| :--- | :---- | :------ |
| Claro | `#D1D5DB`: 1,47 sobre blanco | `#64748B`: 4,76 sobre blanco; 4,55 sobre `#F9FAFB` |
| Oscuro | `#404040`: 1,46 sobre `#262626` | `#737373`: 3,19 sobre `#262626`; 3,78 sobre `#171717`; 4,18 sobre `#0A0A0A` |

**Aviso de descuento** (texto de 12 px, medido al editar un pedido): `#854D0E` en claro, 6,85 sobre blanco; `#FBBF24` en oscuro, 10,74 sobre `#171717`.

**Movimiento reducido** (emulado, estadísticas de pedidos): animaciones de 0,01 ms con una vuelta y sin demora, transiciones en 0 s, y el gráfico queda dibujado completo.

**Consola:** 0 errores y ningún bloqueo de la política de contenido. Una advertencia anterior al cambio: `index.js:957` no encuentra el acordeón en el login.

**No vistas:** panel de control (corre la mantención), las 3 pantallas de la base de datos (solo superusuario) y las plantillas 404 y 500 (en local se ve la página de depuración). Tampoco las casillas y demás elementos de superusuario. El envío con su texto no se probó en el navegador.

## Migraciones

- Ninguna.

## Criterios de aceptación

- [x] El desarrollador aplicó la propuesta en `DESIGN.md` (`4598ac9`).
- [x] Los tokens existen en claro y en oscuro con los valores de la propuesta (prueba en verde).
- [x] El foco se ve con el teclado en botón, enlace y campo, en ambos modos, con al menos 3:1.
- [x] El borde de los campos llega a 3:1 en ambos modos.
- [ ] Las 24 pantallas se ven igual salvo foco, borde y aviso: comprobado en las pantallas listadas; faltan el panel, las 3 de la base de datos, 404 y 500.
- [x] El aviso usa `urgente`, `index.js` no tiene `amber` y los colores medidos son los pedidos.
- [ ] Ningún campo en oscuro muestra azul: cumplido en contorno, borde y sombra de los cinco tipos. **Salvedad:** el día, mes o año elegido dentro del campo de fecha lo pinta el navegador con su azul y el CSS de la aplicación no lo cambió (probado en Edge con la regla cargada y `!important`). El desarrollador decide si la acepta.
- [x] El peso del CSS compilado, antes y después, queda en esta bitácora.

## Decisiones tomadas

- La opción resaltada de Select2 usa `foco` con texto `tarjeta` en ambos modos; en claro pasa de azul a casi negro. Se ve solo con la lista abierta.
- Los campos de búsqueda y las casillas sin marcar toman el borde `control` desde `index.css`, porque el plugin de formularios les pone otro.
- El contorno del editor de texto va en su marco: el `overflow: hidden` del marco recortaba el del área de texto y el foco no se veía.
- La sombra suave es una variable (`--sombra-suave`), sin sombra en oscuro.
- La escala tipográfica no fija interlineado: `DESIGN.md` no lo define.

## Pendientes y riesgos

- **Defecto anterior, fuera de alcance:** en «Nueva cotización», guardar con «Detalles» vacío no hace nada y no avisa (consola: `An invalid form control with name='detalles' is not focusable`). Ya estaba en el registro, sección 4, como propuesta de la 08-07.
- El desplegable de una lista, el calendario y el texto seleccionado siguen con los colores del sistema.
- Las casillas marcadas no se revisaron en el navegador.
- En `manzagrafica_e2e` quedó una cotización de prueba nueva (número 11). El precio del producto usado para ver el aviso se restauró.
- **Despliegue:** sin migraciones; respaldo de rutina; hay que ejecutar `collectstatic`; etiqueta propuesta `v15.1-sistema-visual`.

## Commit sugerido

`Épica 15 - Iteración 15-01: tokens del sistema de diseño, foco visible, borde de campos, movimiento reducido y aviso de descuento en color urgente.`

## Actualización 2026-12-25 · Preparación del despliegue

Lo de arriba queda como se entregó. El commit de la iteración es `9d1dfaf`.

- **Salvedad aceptada** [dicho]: el desarrollador acepta el resaltado azul del navegador en el día, mes o año del campo de fecha. El criterio de los campos en modo oscuro queda **cumplido con salvedad**.
- **Revisión local** [dicho]: el desarrollador informa que ya revisó en local, sin detalle por pantalla. El criterio de las 24 pantallas sigue sin marcar.
- **Diff** `v8.10-candado-de-precio` → `9d1dfaf`: sin cambios en `pedidos/migrations/` ni en `requirements.txt`. Lo que cambia para el servidor son tres estáticos (`index.css`, `tailwind.css`, `index.js`), además de `frontend/entrada.css`, `tailwind.config.js`, una prueba y documentos.
- **Despliegue:** [`despliegue.md`, 3.35](../../../docs/operacion/despliegue.md), etiqueta `v15.1-sistema-visual`, retroceso a `v8.10-candado-de-precio`. Sin desplegar.
- **Estado:** `En revisión` hasta la evidencia de producción (P1 a P10 de la 3.35).
