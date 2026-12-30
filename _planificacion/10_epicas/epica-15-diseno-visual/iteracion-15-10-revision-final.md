# Iteración 15-10 · Revisión final, limpieza y medición

- **Épica:** 15 · Diseño visual
- **Estado:** Terminada, con salvedades (2026-12-30). En producción como `v15.10-cierre-visual` (commit `f8dd1c7`), sin retroceso ([producción](../../99_bitacora/epica-15-diseno-visual/bitacora-15-10-produccion.md)). Salvedades: Safari sin probar; recorrido con Tab solo en tres pantallas; peso de Trabajo Semanal +12,8 % con la siembra normal; orden de los botones del panel en el celular sin verificar en producción
- **Subfase del plan:** ninguna (anexo 5.4 del plan; RDA-032)
- **Depende de:** 15-03 a 15-09
- **RDA relacionadas:** RDA-010, RDA-032
- **Hallazgos que cierra:** AUD-06-001 a AUD-06-005
- **Cambio de esquema:** Ninguno
- **Respaldo previo al despliegue:** Sí, el de rutina
- **Etiqueta propuesta:** `v15.10-cierre-visual`
- **Referencia visual:** Todas las de [referencias](referencias/README.md)
- **Reglas comunes:** [definición de la épica](definicion-epica-15.md#reglas-comunes-a-todas-las-iteraciones)

## Objetivo

Comprobar que todo quedó como un solo sistema, retirar lo que ya no se usa y demostrar con cifras que la aplicación no se puso más pesada.

## Qué hay hoy

Leído en `main` = `e20300c` (2026-12-15). Verificar de nuevo en el paso 0.

- Al llegar aquí conviven los tokens antiguos y los nuevos, y puede haber clases, parciales, íconos o reglas de `index.css` sin uso.
- Línea base de la Auditoría 06 (2026-12-15), en 24 pantallas: textos bajo el contraste mínimo, 234 en claro y 179 en oscuro, de 1.388 en cada modo; 147 textos de menos de 12 px; 169 botones con el nombre del ícono como nombre accesible.

## Tareas

1. **Repetir la medición de la Auditoría 06** en las mismas pantallas y anotar antes y después. El método está en la bitácora de redacción de la épica. El script se ejecuta con `browser_evaluate`, sin consulta mientras solo lea la página (RDA-025, actualización del 2026-12-15).
2. **Recorrido de teclado** por todas las pantallas: orden lógico, foco visible y nada inalcanzable.
3. **Lector de pantalla:** el desarrollador recorre el acceso, el panel, el trabajo semanal y un formulario con el Narrador de Windows.
4. **Zoom de 200 %** a 1280 px y `prefers-reduced-motion`.
5. **Coherencia:** buscar en las plantillas tonos retirados (`rose`, `amber`, `green`), `animate-pulse`, tamaños fijos como `text-[10px]`, `style=`, íconos de la familia antigua y los textos «Completado» y «Sin Agendar». No debe quedar ninguno, salvo en el PDF de cotización.
6. **Limpieza:** retirar los tokens antiguos, las reglas sin uso de `index.css`, y los parciales e íconos que nadie usa. **Eliminar archivos requiere consulta** (`AGENTS.md`, sección 6).
7. **Medir** las tres vistas de la 08-09 con el mismo método, y además el acceso.
8. **Documentos:** `DESIGN.md` sin pendientes visuales (propuesta al desarrollador), `logica-de-negocio.md`, `auditoria-tecnica.md`, y la nota a la Épica 10 con lo que encuentra hecho en el tablero.
9. **Navegadores, teléfono y lector de pantalla (pendiente recibido el 2026-12-24).** El desarrollador prueba en Safari, en Firefox y en un teléfono real el acceso, el panel, el Trabajo Semanal y un formulario; el lector de pantalla es el de la tarea 3. El agente no puede hacer estas pruebas: su navegador es Edge.
10. **Título de la pestaña del acceso (pedido del desarrollador el 2026-12-26).** Dice «Login - Manza Gráfica», en inglés (`templates/registration/login.html`): pasa a español, con la misma forma que las otras pantallas. Propuesta: «Iniciar sesión - Manza Gráfica»; se confirma al ejecutar. La prueba `pedidos/tests/test_parciales.py` exige hoy el título antiguo y se actualiza antes del cambio.
11. **Nombre de la imagen del acceso cortado en ventanas altas (hallazgo del 2026-12-26, producción).** Con una ventana emulada de 1961 × 1608 faltan partes de la «M» y la «A» a los lados; en local ya se veía algo a 1024 × 768. Causa probable, sin probar: desde 1024 px la zona toma el 60 % del ancho y, en ventanas más altas que 16:10, `object-cover` recorta los lados. Se revisa y se decide cómo resolverlo sin modificar el SVG ([producción de la 15-03](../../99_bitacora/epica-15-diseno-visual/bitacora-15-03-produccion.md)).
12. **Contraste y 12 px en los formularios (pendiente recibido de la 15-09 el 2026-12-29).** En los formularios de la 15-09 (pedido, cotización, convertir, reabrir, pago, cliente, producto y «Restaurar BD»), ningún texto queda bajo el contraste mínimo ni bajo 12 px, incluidos los textos de ejemplo de los campos, en claro y oscuro. Ya se sabe que en «Convertir», con abono 0, el bloque de método de pago se atenúa y tiene poco contraste ([producción de la 15-09](../../99_bitacora/epica-15-diseno-visual/bitacora-15-09-produccion.md)).

## Etapas

**(2026-12-29)** El desarrollador decidió [dicho] hacer la 15-10 antes de la iteración del descuadre de montos, que sigue pendiente.

| Etapa | Qué incluye | Estado |
| :---- | :---------- | :----- |
| A · Medir e inventariar | Paso 0, mediciones, coherencia, inventario de lo sin uso, diagnóstico del acceso y propuestas. No cambia la aplicación ni borra nada | Entregada para revisión ([bitácora](../../99_bitacora/epica-15-diseno-visual/bitacora-15-10-a.md)) |
| B · Corregir y limpiar | Las propuestas que apruebe el desarrollador y la prueba de coherencia | **(2026-12-30)** M1 a M16, G1 y G2 hechas y entregadas para revisión ([bitácora](../../99_bitacora/epica-15-diseno-visual/bitacora-15-10-b.md)) |
| C · Cerrar | Medición final, documentos, despliegue y pruebas del desarrollador (tareas 3 y 9) | **(2026-12-30)** Medición y documentos entregados para revisión ([bitácora](../../99_bitacora/epica-15-diseno-visual/bitacora-15-10-c.md)). Pruebas del desarrollador registradas y despliegue verificado ([producción](../../99_bitacora/epica-15-diseno-visual/bitacora-15-10-produccion.md)) |

El reparto de B y C es una propuesta del agente y lo confirma el desarrollador. Los criterios de aceptación se marcan con la medición posterior a la etapa B.

## Qué no cambia

- Ninguna pantalla se rediseña aquí. Un ajuste mayor que un detalle se registra como propuesta.

## Pruebas

- Una prueba que recorre las plantillas y falla si encuentra un tono retirado, `animate-pulse`, `style=` o la familia antigua de íconos, con el PDF como única excepción. Evita que el problema vuelva.
- Suite completa en verde.

## Criterios de aceptación

- [x] Cero textos bajo el contraste mínimo y cero bajo 12 px en las 24 pantallas, en ambos modos, con el mismo método de la línea base. **(2026-12-30, en local; método reconstruido en la etapa A, más estricto)**
- [x] En cada formulario de la 15-09, en claro y oscuro, incluidos los textos de ejemplo y «Convertir» con abono 0, cero textos bajo el contraste mínimo y cero bajo 12 px, medido. **(2026-12-30, en local)**
- [x] Cero botones cuyo nombre accesible sea el nombre de un ícono. **(2026-12-30, en local)**
- [x] Sin desplazamiento horizontal de página a 360 px en ninguna pantalla. **(2026-12-30, en local)**
- [x] Peso y peticiones de las tres vistas: no más de 10 % sobre la 08-09. **(2026-12-30, con el mismo volumen de datos: la mayor, Trabajo Semanal, +8,2 %; con la siembra normal, +12,8 %)**
- [x] AUD-06-001 a AUD-06-005 cerrados con su evidencia. **(2026-12-30; lo de la etapa B, desplegado ese día)**
- [x] La pestaña del acceso tiene su título en español, sin «Login». **(2026-12-30, en local)**
- [x] En el acceso, a 1961 × 1608 y a 1024 × 768, la «M» y la «A» del nombre se ven completas, o el desarrollador acepta el recorte por escrito. **(2026-12-30, en local: se ven completas)**
- [x] El desarrollador recorrió la aplicación en la réplica, en escritorio y en su celular, y da por aprobada la épica. **(2026-12-30, [dicho]: pruebas en la réplica, incluido el celular; comprobaciones de producción P5 a P18; aprueba la Épica 15)**
- [x] La bitácora registra, para Safari, Firefox, un teléfono real y el lector de pantalla, quién probó, en qué equipo y versión, qué pantallas (al menos las de la tarea 9) y el resultado de cada una. Lo que no se haya podido probar queda escrito como no probado, con el motivo. **(2026-12-30, [dicho])** Pruebas en Firefox, Chrome de escritorio (159.0.8154.113), teléfono real (Chrome 159.0.8154.112) y Narrador; Safari, no probado por falta de equipo Apple. El Narrador en Trabajo Semanal se probó sin problemas, sin informar el entorno ([bitácora C](../../99_bitacora/epica-15-diseno-visual/bitacora-15-10-c.md), sección 9, y [producción](../../99_bitacora/epica-15-diseno-visual/bitacora-15-10-produccion.md)).

## Fuera de alcance

- Pantallas de las Épicas 09 a 12, que nacen con este sistema.

## Datos requeridos del cliente

- Ninguno.
