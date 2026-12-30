# Bitácora 15-10 · Revisión final, limpieza y medición · Etapa B: corregir y limpiar

- **Fecha:** 2026-12-29 y 2026-12-30
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** etapa B entregada para revisión; la iteración sigue `En curso`
- **Commit base:** `b63246b` (etapa A), con `main` limpio al empezar.

## Resumen

Se hicieron M1 a M16, G1 y G2. «Convertir» y «Crear pedido» con abono 0 ya no tienen textos bajo el contraste mínimo, los totales con cantidades decimales son los mismos que antes y los dos detalles se imprimen igual. Sin modelos, migraciones, consultas, URL, dependencias ni cambios en montos o cálculos. La medición de las 24 pantallas queda para la etapa C.

Marcas: **[medido]** salió de una ejecución o del navegador; **[inferido]** es una conclusión o una lectura de capturas; **[dicho]** lo informó el desarrollador.

Decisiones del desarrollador para este tramo [dicho, 2026-12-29]:

- Entran M1 a M16, G1 y G2; autorizado cambiar `tailwind.config.js`; `primary` se queda.
- M4: el botón principal pasa abajo bajo 768 px; incluye M15. M3: opción B, sin tocar el SVG.
- M15: en el celular la papelera pasa bajo el total, sin mover nada en el HTML.
- G5 sale de la 15-10 (iteración de la Épica 14), G6 va a la Épica 10, G3 queda como propuesta y G4 y G7 no se hacen.

El CSS lo compiló el desarrollador [dicho; salida: 79.985 bytes, huella `f789b2ae2b44`].

## Qué se hizo, por corrección

Todas tienen prueba en `pedidos/tests/test_cierre_visual.py` o en una prueba antigua actualizada, escrita antes del cambio y vista en rojo [medido].

| # | Qué se hizo | Archivos | Verificación |
| :- | :--- | :--- | :--- |
| M1 | El bloque de método de pago ya no se atenúa. La lista sigue deshabilitada, con `disabled:opacity-100` porque el navegador le baja la opacidad por su cuenta | `cotizacion_convertir.html`, `pedido_form.html`, `index.js` | [medido] ver «Contraste» |
| M2 | Título «Iniciar sesión - Manza Gráfica» | `login.html` | [medido] en el navegador |
| M3 | `object-contain` desde 1024 px cuando la ventana es más alta que 7:5 | `login.html` | [medido] a 1961 × 1608 y 1024 × 768; ver «Acceso» |
| M4 | `flex-col` en los 13 lugares: lo que se ve sigue el orden del teclado | 9 plantillas | [medido] en «Convertir» (360 px) y «Eliminar pedido» (360 px): «Cancelar» arriba y el principal abajo. Los demás, por prueba |
| M5 | «Pagado» y «Saldo pendiente»; en «Editar pedido» el saldo toma los colores del detalle (urgente, crítico si es negativo, normal en cero). Las opciones del modelo no se tocaron | `pago_detail.html`, `pedido_form.html`, `estadisticas_pagos.html` | [medido] «Editar pedido» (urgente) y detalle de pago; estadísticas, por prueba |
| M6 | Verde retirado: el «Guardar» del alta rápida de producto queda como el de cliente, y el destello del precio usa `bg-normal-fondo` | `pedido_form.html`, `cotizacion_form.html`, `index.js` | Por prueba; el destello no se observó |
| M7 | Sin `animate-fade-in` ni `animate-fade-in-up` | `restaurar_bd.html`, `estadisticas_pagos.html`, `estadisticas_pedidos.html` | Por prueba |
| M8 | Bebas y tipo oración en las cinco confirmaciones, «Reabrir», «Convertir» y el aviso del sistema, y en los títulos que escribe el script | `*_confirm_delete.html`, `pedido_duplicar.html`, `cotizacion_convertir.html`, `base.html`, `index.js` | [medido] «Convertir», «Eliminar pedido» y el aviso (26 px a 360 px); el resto, por prueba |
| M9 | «Entendido» en amarillo de marca y texto negro | `base.html` | [medido] 44 px de alto |
| M10 | Sin `alert()`: el alta rápida usa el aviso del sistema, con los mensajes del formulario como texto, nunca el JSON. El foco vuelve a «Guardar» | `index.js` | [medido] nombre vacío y nombre demasiado largo; el error de conexión no se provocó |
| M11 | Fuera `modal-confirmacion` e `initDetailModals`. Búsqueda previa: `data-confirm` solo estaba en `index.js` | `pedido_detail.html`, `index.js` | [medido] búsqueda y consola sin errores |
| M12 | Fuera `.card`, `.no-print`, las tres `.print\:*` sin uso, `.chart-grid`, `#id_valor_total` y `.rotate-180`. Se conserva `.print\:hidden`. Corregido el comentario de `frontend/entrada.css` que nombraba `.card` | `index.css`, `frontend/entrada.css` | [medido] impresión igual; la flecha del menú sigue girando [inferido de una captura] |
| M13 | Pestaña del detalle de producto con «- Manza Gráfica»; «Zona de riesgo» y «Acción denegada» | `producto_detail.html`, `producto_confirm_delete.html` | Por prueba |
| M14 | Casilla «Editar el precio» y cruz de Select2 a 24 × 24 px | `pedido_form.html`, `cotizacion_form.html`, `index.css` | [medido] «Editar pedido» y «Crear pedido» |
| M15 | «Quitar ítem 1», «Quitar ítem 2»…; bajo 768 px la papelera queda bajo el total | `index.js` | [medido] a 360 px, y al quitar un ítem se renumera |
| M16 | Prueba de coherencia sobre plantillas y `static/js` (menos el PDF), con un caso que comprueba que cada patrón encuentra su ejemplo | `test_cierre_visual.py` | [medido] |
| G1 | Los cuatro contadores de «Respaldar BD» usan las mismas tarjetas que las estadísticas; misma disposición | `respaldar_bd.html` | [medido] ver «Contraste» |
| G2 | `bg-fondo`, `bg-tarjeta` y `border-linea` en lugar de los cuatro tokens antiguos, ya fuera de la configuración. Los valores de color son los mismos | `base.html`, `cotizacion_convertir.html`, `pedido_duplicar.html`, `tailwind.config.js` | [medido] búsqueda sin restos; suite |

## Pruebas antiguas que cambiaron

| Archivo | Qué cambió y por qué |
| :--- | :--- |
| `test_parciales.py` | La configuración ya no debe tener los cuatro tokens antiguos (G2); el título del acceso (M2) |
| `test_formulario_pedido_diseno.py`, `test_formularios_diseno.py` | Exigían la fila invertida; ahora exigen la fila normal (M4). La segunda cambió de nombre |
| `test_detalles_diseno.py`, `test_consultas_por_fila.py` | «Saldo pendiente» y «Pagado» (M5) |
| `test_confirmaciones_diseno.py` | «¿Eliminar pedido #» y «Acción denegada» (M8 y M13) |
| `test_contrato_error.py` | Buscaba la palabra `disabled` en la etiqueta y ahora la encontraba en las clases `disabled:…` (M1). Busca el atributo |
| `test_plantillas_y_estaticos.py` | El testigo del CSS para `index.js` era `bg-green-50`, que se retiró (M6); los testigos de color pasan a llamarse fondo y tarjeta (G2) |

## Contraste [medido]

Método de la etapa A, solo sobre los textos del bloque o de la tarjeta.

| Pantalla y texto | Antes, claro / oscuro | Ahora, claro / oscuro |
| :--- | :--- | :--- |
| «Convertir», valor de la lista (1280 px) | 1,84 / 3,14 | 6,92 / 6,43 |
| «Convertir», etiqueta (1280 px) | 2,29 / 3,91 | 7,24 / 12,08 |
| «Convertir», ayuda (1280 px) | 2,29 / 2,69 | 7,24 / 6,99 |
| «Crear pedido», valor de la lista (360 px) | 2,15 / 3,14 | 6,92 / 6,43 |
| «Crear pedido», etiqueta (360 px) | 3,41 / pasaba | 17,85 / 16,36 |
| «Respaldar BD», tarjetas (1280 claro, 360 oscuro) | — | mínimo 7,58 / 6,99 |

Con abono 1000 la lista se habilita [medido en oscuro].

## Totales con cantidades decimales [medido]

«Crear pedido», antes de tocar el código y después de compilar: 2,25 × $17.850 = $40.163; 1,337 × $7.140 = $9.546; total $49.709 y el mismo valor en el campo de venta. **Sin diferencias.** Al quitar el primer ítem, total $9.546.

## Impresión [medido, emulada]

| Detalle | Textos visibles antes / ahora | Color y fondo |
| :--- | :--- | :--- |
| Pedido | 63 / 63, los mismos 970 caracteres | negro sobre blanco, también con modo oscuro |
| Pago | 25 / 25; 11 caracteres menos, los de « Totalmente» | igual |

## Acceso [medido]

A 1961 × 1608 (zona de 1177 × 1608) y a 1024 × 768 (614 × 768) la imagen usa `contain` y el nombre se ve completo. **La unión entre las franjas amarillas y el dibujo se nota** [inferido de las capturas]: la cuadrícula y las curvas terminan en un borde recto. Es el riesgo que tenía la opción B; no se tocó el SVG.

## Cambios que ve el usuario

- El método de pago con abono 0 se lee.
- En el celular, el botón principal queda debajo de «Cancelar», y la papelera de cada ítem, bajo su total.
- «Pagado» en lugar de «Pagado Totalmente»; «Saldo pendiente» en urgente al editar un pedido; «% Pagados».
- Títulos en Bebas en las confirmaciones y el aviso; «Entendido» en amarillo.
- El alta rápida de producto avisa con la ventana de la aplicación.
- Contadores de «Respaldar BD» sin colores sueltos.
- El acceso en ventanas altas, con franjas amarillas y el nombre completo.
- Casilla y cruz un poco más grandes.

## Comandos

```bash
python manage.py test pedidos
python manage.py check
python manage.py makemigrations --check --dry-run
python scripts/compilar_css.py      # lo ejecutó el desarrollador
DATABASE_URL= DB_NAME=manzagrafica_e2e python manage.py runserver 127.0.0.1:8001   # con los ajustes temporales de la etapa A
DATABASE_URL= DB_NAME=manzagrafica_e2e python scripts/diagnostico/sembrar_base_e2e.py
```

- **Suite antes de compilar:** 1.622 pruebas, 2 fallos esperados (la regla nueva sin compilar y la huella del CSS), 2 omitidas [medido].
- **Suite después de compilar:** 1.622 pruebas `OK`, 2 omitidas, en 2.106 s [medido].
- **`check`:** sin problemas. **`makemigrations --check --dry-run`:** sin cambios [medido].
- **Consola del navegador:** 0 errores y 0 avisos [medido].
- **Cierre:** servidor detenido (`000`), superusuario temporal borrado (quedan 0) y base inventada sembrada de nuevo [medido].

## No verificado

- En el navegador: el panel (M4), «Restaurar BD», las estadísticas de pedidos y de pagos, «Reabrir», las confirmaciones de cotización, pago, cliente y producto, y el detalle de producto. Quedan cubiertas solo por pruebas; la etapa C las vuelve a medir.
- «Editar cotización» después de compilar: la medición fue rechazada por un hook (el código usaba `location`) y no se repitió. Usa las mismas clases que «Editar pedido» [inferido].
- El error de conexión del alta rápida y el destello del precio.
- Recorrido con Tab, zoom, peso, las 24 pantallas, Safari, Firefox, teléfono real, lector de pantalla e impresora real: etapa C.

## Hallazgos fuera de alcance, sin hacer

| Hallazgo | Detalle |
| :--- | :--- |
| **El alta rápida de producto acepta un precio negativo** | Anterior a la 15-10. Con −5 creó un producto a −$6 en la base inventada [medido] |
| Código muerto en `index.js` | `btnSubmit` busca `btn-submit-pedido` (líneas 390 a 432), que no existe en ninguna plantilla. La etapa A anotó por error dos de sus líneas como parte de M1 |
| «¡ADVERTENCIA CRÍTICA!» | `restaurar_bd.html:76`: no estaba en la lista de M8 |
| Casilla «quitar imagen» | `pedido_form.html`, 20 × 20 px: no estaba en la lista de M14 |
| Mensajes de Django en «usted» | El aviso muestra «Asegúrese de que…»; la regla del proyecto es tratar de tú. Igual que en el alta rápida de cliente |

**`DESIGN.md`** (lo edita el desarrollador): la línea 79 conserva los nombres antiguos «hasta la 15-10»; ya no existen. La propuesta completa va en la etapa C.

## Migraciones

- Ninguna.

## Criterios de aceptación

No se marca ninguno: se marcan con la medición de la etapa C.

## Commit sugerido

`Épica 15 - Iteración 15-10: etapa B, corrige contraste, orden de botones, etiquetas y títulos; retira lo sin uso y los tokens antiguos.`
