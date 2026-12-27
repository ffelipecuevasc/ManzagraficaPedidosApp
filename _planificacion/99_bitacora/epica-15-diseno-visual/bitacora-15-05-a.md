# Bitácora 15-05 · Trabajo Semanal: etapa A (lógica y pruebas)

- **Fecha:** 2026-12-27
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** En curso (etapa A de dos). Sin commit, etiqueta ni despliegue. La suite queda con una falla esperada hasta compilar los estilos.

## Resumen

Los pedidos activos se cargan una sola vez y el selector calcula en Python las zonas, el plazo en palabras, la carga de ocho días y los tramos de presión. La pantalla pasa de 8 a 3 consultas y se ve igual. La etapa B hará el diseño; un solo despliegue (`v15.5-trabajo-semanal`).

## Paso 0

- `main` limpio; commit base `88bbcac`.

### Diferencias con «Qué hay hoy»

- El selector `selectors/trabajo_semanal.py` ya existía (07-02): las consultas no estaban en la vista.
- La clasificación no usaba `activos`: cada zona era su propia consulta.
- El anillo de presión ya era SVG (08-08, sin `<style>`).
- Las zonas Crítica y Urgente ya tenían sus identificadores (15-04); falta `zona-normal` (etapa B).
- `scripts/diagnostico/sembrar_base_e2e.py` y su prueba usaban `.count()` sobre las zonas; la iteración no lo mencionaba.
- Los totales no parpadeaban con `<style>`, sino con la clase `animate-pulse` (se quita en la etapa B).

## Consultas

Medidas con datos inventados en la base de pruebas, antes de cambiar código, con 0, 11 y 31 pedidos.

| | Antes | Después |
| :- | ----: | ------: |
| Total de la pantalla | 8 | 3 |
| Sobre pedidos | 6 | 1 |

Las otras dos son de la sesión y el usuario. Antes: atrasados, urgentes, activos, día más exigente, y un `COUNT` y un `SELECT` de la Zona Normal.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `pedidos/selectors/trabajo_semanal.py` | Una sola carga; zonas como listas, `plazo`, `carga_de_la_semana` y `tramos_de_presion` |
| `pedidos/views/trabajo_semanal.py` | Contexto nuevo: `carga_semana` y `tramos_presion` |
| `pedidos/templates/pedidos/trabajo_semanal/trabajo_semanal.html` | Solo los tres totales: `.count` por `|length` |
| `pedidos/tests/test_trabajo_semanal.py` | Nuevo: 13 pruebas |
| `pedidos/tests/test_selectores.py` | Ajuste de consultas (ver abajo) |
| `scripts/diagnostico/sembrar_base_e2e.py`, `pedidos/tests/test_script_sembrar_base_e2e.py` | `len()` en lugar de `.count()` sobre las zonas |
| `_planificacion/` | Iteración, definición de la épica, registro y esta bitácora |

### Pruebas anteriores ajustadas

Ningún pedido, cantidad ni fecha esperada cambió; cambian los números de consultas y la forma de contar.

- `test_el_tablero_se_arma_sin_consultar` → `..._en_una_consulta`: 0 a 1.
- `test_cada_grupo_es_una_consulta_con_el_cliente_cargado` → `test_recorrer_los_grupos_no_consulta_y_el_cliente_viene_cargado`: 3 a 0.
- `test_el_dia_peak_es_el_de_mas_urgentes...`: 1 a 0.
- `test_script_sembrar_base_e2e`: `.count()` y `.filter().exists()` por `len()` y un conjunto de estados.

## Verificación

- **Pruebas primero:** las 13 nuevas antes de implementar: 9 en rojo (16 errores y 1 falla contando subpruebas) y 4 en verde, que fijan lo que ya funcionaba (orden y sin fecha, y los tres totales).
- **Trampa de `.count`:** con el selector nuevo y la plantilla vieja, los dos casos de totales fallaron con `['', '', '']`, sin error en la pantalla. Pasan con `|length`.
- Pruebas: `python manage.py test pedidos` → 1.422 pruebas, **1 falla**, 2 omitidas, 992,8 s. La falla es `test_la_huella_coincide_con_las_fuentes`: cambió una plantilla y falta compilar los estilos.
- `python manage.py check`: sin problemas. `makemigrations --check --dry-run`: sin cambios.
- **Se ve igual:** se comparó el HTML de antes y de después (sin el token CSRF). Sin pedidos y con 11 pedidos es idéntico byte a byte. Con 31 cambia solo el orden entre pedidos de la misma fecha, que ahora va por id.
- **Revisión de pantallas:** no se hizo con navegador; el HTML casi idéntico la reemplaza en esta etapa. La etapa B la requiere.

## Migraciones

- Ninguna.

## Criterios de aceptación

- [ ] Coincide con las referencias: etapa B.
- [x] Mismas consultas o menos: 8 antes, 3 después.
- [ ] Sin `style`, `<style>` ni `animate-pulse`: etapa B.
- [ ] A 360 px se lee cada pedido completo: etapa B.
- [ ] Las cifras coinciden con las de antes, revisadas por el desarrollador en la réplica.

## Decisiones tomadas

- Las zonas son listas, así que en las plantillas se cuentan con `|length`.
- `carga_semana` es una lista de ocho `DiaDeCarga` (`fecha`, `cantidad`, `es_el_mas_exigente`); `tramos_presion`, un diccionario con `atrasados`, `esta_semana`, `futuros` y `sin_fecha`.

## Pendientes y riesgos

- **Desarrollador:** `python scripts/compilar_css.py` antes del commit, y volver a correr la suite.
- La pantalla carga todos los pedidos no terminados, como antes; ahora una sola vez.

## Commit sugerido

`Épica 15 - Iteración 15-05: etapa A, clasificación, plazos y carga de ocho días de Trabajo semanal.`
