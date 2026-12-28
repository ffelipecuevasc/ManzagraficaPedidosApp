# Bitácora 15-05 · Trabajo Semanal: etapa B (diseño)

- **Fecha:** 2026-12-27
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** En revisión. Sin commit, etiqueta ni despliegue.

## Resumen

La pantalla se llama «Trabajo Semanal» y se lee de arriba abajo: nivel de presión con su barra, día más exigente con ocho columnas y las tres zonas, cada una en un recuadro. Bajo 768 px cada pedido es un elemento de lista y toda la fila abre su detalle. La lógica y las cifras no cambian y las consultas siguen en 3.

## Paso 0

- `main` limpio; commit base `b185c37`.

## Cómo queda

- **Un solo HTML por pedido.** Es una tabla desde 768 px; bajo eso, CSS acomoda cada fila como rejilla. Los `role` van escritos porque al cambiar el `display` de una tabla algunos navegadores dejan de anunciarla. El encabezado queda solo para el lector de pantalla y el enlace de «Acción» se estira sobre la fila, con 4 px de margen para que se vea el contorno del foco.
- **Barra de presión:** SVG con las medidas en atributos. La vista calcula posición y ancho de cada tramo (`barra_de_presion`); es solo dibujo. «Atrasados», «Esta semana» y «Futuros» de la leyenda llevan a su zona.
- **Cuerpo de zona:** `templates/partials/_zona_pedidos.html` recibe la lista (la Épica 10 lo usará dos veces por zona).

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `pedidos/templates/pedidos/trabajo_semanal/trabajo_semanal.html` | Diseño nuevo |
| `templates/partials/_zona_pedidos.html` | Nuevo: cuerpo de una zona |
| `templates/partials/_boton_icono.html` | Parámetros opcionales `url` (es un enlace) y `numero` (completa la etiqueta) |
| `templates/partials/_estado_vacio.html` | Presentación nueva `zona`; las otras tres no cambian |
| `pedidos/views/trabajo_semanal.py` | `barra_de_presion`; contexto `barra_presion` y `total_activos` |
| `static/css/tailwind.css` | Compilado por el desarrollador |
| `pedidos/tests/` | Ver «Pruebas» |
| `_planificacion/` | Iteración, definición de la épica, registro y esta bitácora |

## Pruebas

- **Primero las de estructura:** antes de implementar, 32 pruebas corridas con 28 fallas y 6 errores (contando subpruebas).
- Nuevas en `test_trabajo_semanal.py`: título y bajada, tres anclas, seis columnas, «Pendiente» igual en las tres zonas, un enlace por fila con «Ver el pedido N», plazo y fecha, fila enlace en el celular, roles, zonas vacías, ocho columnas, «Sin carga», tramo «Sin fecha», tramos en cero, sin pedidos activos y sin `style`, `<style>`, `animate-` ni `amber`. En `test_componentes.py`: el botón con `url`.
- **Ajustadas**, sin cambiar lo que comprueban: el título antiguo (`test_componentes.py`), los totales (se leen en cada zona), la medida de presión (ya no es un anillo, `test_sin_codigo_en_linea.py`), `_estado.html` sale de `PARCIALES_PARA_DESPUES` y el parcial nuevo entra en los contextos.
- **Un piso bajó:** `MINIMO_CONTROLES_SOLO_ICONO` de 25 a 23, porque tres enlaces «ver» repetidos pasaron a un solo parcial, cuya etiqueta cubre la prueba del botón con `url`.

## Verificación

- Pruebas: `python manage.py test pedidos` → 1.440 pruebas `OK`, 2 omitidas, 1.185,0 s (con los estilos compilados, huella `b6ff805423fc`).
- `python manage.py check`: sin problemas. `makemigrations --check --dry-run`: sin cambios.
- **Consultas:** 3 (1 sobre pedidos) con 0, 11 y 31 pedidos, igual que en la etapa A; antes de la iteración eran 8.
- **Números de cuatro cifras:** la suite completa dio 1.439 pruebas con 1 falla y 5 errores, todos de las filas: el proyecto separa los miles (`USE_THOUSAND_SEPARATOR`) y el número salía «1 234» también en el atributo interno; solas pasaban porque los números eran bajos. Se escribió una prueba con el pedido 1234 (vista fallar) y se corrigió. Lo visible sigue como en el listado; el atributo y la etiqueta «Ver el pedido 1234» van sin separador.
- **Parciales compartidos:** `_estado_vacio` y `_boton_icono` dibujan, con los usos anteriores, un HTML idéntico byte a byte.

### Revisión de pantallas

Playwright MCP contra el 8001, con la base inventada `manzagrafica_e2e`. No se abrió el panel.

| Ancho | Modo | Resultado |
| ----: | :--- | :-------- |
| 360 | Claro | Sin desplazamiento horizontal; 34 pedidos en lista, filas de 82 px y enlace de 316 × 71 px; 8 de 8 puntos de la fila caen en el enlace |
| 360 | Oscuro | Legible, mismos contenidos |
| 768 | Claro y oscuro | Tabla, sin desplazamiento horizontal; enlace de 40 × 40 px |
| 1440 | Claro y oscuro | Tarjetas lado a lado, sin desplazamiento horizontal |

- **Contraste mínimo del texto:** 4,55 en claro (el pie de página, que no cambió) y 6,28 en oscuro (tarjetas y zonas).
- **Teclado:** el sexto tabulador llega a la primera fila, con contorno visible; Enter abre su detalle.
- **Lector de pantalla:** el árbol de accesibilidad del celular conserva fila, encabezado de fila, celdas y el enlace con su nombre.
- **Consola:** sin mensajes.
- **Anclas del panel:** `#zona-critica` y `#zona-urgente` dejan la zona arriba; que el panel apunte ahí lo comprueba `test_panel_de_control.py`.
- **Cifras:** antes y después, 17 críticos, 16 urgentes, 1 normal, 94 % y «Domingo 27» con 3 entregas. El tramo «Sin fecha» muestra 1.
- Capturas en `.playwright-mcp/15-05/`.

**No se revisó:** las zonas vacías, «Sin carga» y «Sin pedidos activos» en el navegador (solo por pruebas); un lector de pantalla real; Safari y Firefox; ni textos largos de datos reales.

## Migraciones

- Ninguna.

## Criterios de aceptación

- [ ] Coincide con las referencias: a juicio del desarrollador.
- [x] Mismas consultas o menos: 8 antes, 3 después.
- [x] Sin `style`, `<style>` ni `animate-pulse`.
- [x] A 360 px se lee cada pedido completo, sin desplazamiento horizontal (con datos inventados).
- [ ] Las cifras coinciden con las de antes, revisadas por el desarrollador en la réplica.

## Decisiones tomadas

- Las tarjetas de arriba conservan sus íconos, que la referencia no tiene: quitarlos deja dos SVG sin uso y borrar archivos necesita permiso.
- En un empate de la carga se destaca la fecha más próxima, como antes.
- Las columnas muestran solo el día («Lun») bajo 640 px; el número queda para el lector de pantalla.

## Pendientes y riesgos

- **Desarrollador:** juzgar el parecido, revisar las cifras en la réplica, commit y despliegue `v15.5-trabajo-semanal`.
- Los estilos ya están compilados; si cambia una plantilla, hay que compilar otra vez.

## Commit sugerido

`Épica 15 - Iteración 15-05: etapa B, diseño de Trabajo semanal con zonas, barra de presión y vista para celular.`

## Anotación: preparación del despliegue (2026-12-27)

Solo documentos; las secciones anteriores describen el cierre de la etapa B, antes del commit.

- La etapa B quedó en `6fac636`; `main` limpio y sincronizado al empezar.
- **Aprobado por el desarrollador [dicho, 2026-12-27]:** la pantalla se parece a las referencias y las cifras de su réplica coinciden con las de producción el mismo día. Los criterios quedan marcados en la iteración.
- Entre `v15.4-panel` y `6fac636` no cambian `requirements.txt` ni `pedidos/migrations/`. De aplicación cambian siete archivos: el selector, la vista, `trabajo_semanal.html`, `_boton_icono.html`, `_estado_vacio.html`, `tailwind.css` y el nuevo `_zona_pedidos.html`.
- **Ventana entre el checkout y el Reload:** simulada en local, la plantilla nueva con los datos de la vista anterior se dibuja sin error y sin barra, columnas ni plazos.
- El comando de conteo de activos de la sección 3.39 no se ejecutó: el hook del agente bloquea el código en línea.
- Preparado `v15.5-trabajo-semanal` ([`despliegue.md`, 3.39](../../../docs/operacion/despliegue.md)). La iteración sigue `En revisión`.
