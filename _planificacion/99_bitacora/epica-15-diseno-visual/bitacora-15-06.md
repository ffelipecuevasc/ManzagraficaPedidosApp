# Bitácora 15-06 · Trabajo Semanal: zona «Por Agendar»

- **Fecha:** 2026-12-28
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** En revisión. Sin commit, etiqueta ni despliegue.

## Resumen

Los pedidos activos sin fecha de entrega salen en la **Zona Por Agendar**, antes de la Zona Crítica, del más antiguo al más reciente y con el botón «Asignar fecha», que lleva a editar el pedido. En la barra de presión, «Sin fecha» pasa a «Por agendar», en violeta, y enlaza a la zona. Ninguna cifra cambia (D1 = A) y las consultas siguen en 3.

## Paso 0

- `main` limpio; commit base `0781a31`. La iteración se redactó sobre `e20300c`.
- El selector, la vista, la plantilla, el parcial y las pruebas de la 15-05 están como la iteración los describe: sin contradicciones que cambien el alcance.
- `ClasificacionTests` está en `pedidos/tests/test_pedidos.py`.

## Cómo queda

- **Selector:** `por_agendar` sale de los activos ya cargados, ordenado en Python por `fecha_solicitud` e `id`. `antiguedad_en_palabras` da «hoy», «hace 1 día» o «hace N días» con el día de Chile.
- **Zona:** `id="zona-por-agendar"`, colores `agendar`, ícono `event-busy-outline`. Sin pedidos, no se dibuja.
- **Parcial:** `_zona_pedidos.html` recibe `zona='agendar'`, que cambia la cuarta columna («Solicitado») y la acción. Bajo 768 px la fila entera es el enlace, con un solo HTML por pedido.
- **Barra:** el tramo conserva su clave interna `sin_fecha`; cambian el texto, el color (`violet-500`, como la referencia) y el nombre accesible. Con 0 pedidos la leyenda no enlaza.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `pedidos/selectors/trabajo_semanal.py` | `por_agendar` (antes `sin_fecha`), `antiguedad_en_palabras` |
| `pedidos/views/trabajo_semanal.py` | `por_agendar` en el contexto |
| `pedidos/templates/pedidos/trabajo_semanal/trabajo_semanal.html` | Zona nueva y leyenda de la barra |
| `templates/partials/_zona_pedidos.html` | Variante `agendar` |
| `static/icons/event-busy-outline.svg`, `edit-calendar-outline.svg` | Nuevos, copiados sin cambios desde `referencias/recursos/iconos/` |
| `static/css/tailwind.css` | Compilado por el desarrollador (huella `cf470a13faeb`) |
| `scripts/diagnostico/sembrar_base_e2e.py` | 4 pedidos inventados sin fecha, al final para no alterar los demás |
| `pedidos/tests/` | Ver «Pruebas» |
| `docs/operacion/pruebas.md` | Fila «Clasificación» |
| `_planificacion/` | Iteración, definición de la épica, lógica de negocio, auditoría, registro y esta bitácora |

## Pruebas

- **Primero las pruebas:** antes de implementar, 68 pruebas de tres módulos corridas, con 8 fallas y 16 errores (contando subpruebas).
- **Nuevas (13)** en `test_trabajo_semanal.py`: texto de la antigüedad y fecha futura; orden y desempate por `id`; día de Chile a las 22:00; zona antes de la crítica con nombre, texto, total, ícono y color; columnas; fecha y «hace N días»; un solo enlace por fila a la edición correcta, sin formulario; número de cuatro cifras; fila enlace en el celular; zona ausente; leyenda con y sin enlace.
- **Existentes que cambiaron, y por qué:**

| Prueba | Cambio | Por qué |
| :----- | :----- | :------ |
| `ClasificacionTests.test_trabajo_semanal` | Suma que los sin fecha son exactamente `por_agendar`; la presión sigue en 50 % | La regla cambió (TAB-03) |
| `ZonasTests`, la de los sin fecha | Nombre nuevo (ya no es cierto «no va a ninguna zona»), comprueba `por_agendar` y suma un terminado sin fecha | La regla cambió |
| `BarraDePresionTests`, dos pruebas | «Sin fecha» → «Por agendar» | Cambió el texto |
| `ConsultasTests`, la del selector | `tablero.sin_fecha` → `tablero.por_agendar` | El campo se renombró |
| `test_script_sembrar_base_e2e.py` | 54 → 58 pedidos, 34 → 38 activos, 0 → 4 sin fecha | La siembra suma 4 pedidos |

## Verificación

- Línea base (`0781a31`): 1.440 pruebas `OK`, 2 omitidas, 1.413,6 s.
- Con los cambios: `python manage.py test pedidos` → 1.453 pruebas `OK`, 2 omitidas, 1.065,5 s (con los estilos compilados).
- `python manage.py check`: sin problemas. `makemigrations --check --dry-run`: sin cambios. La suite avisa `mysql.W002` (modo estricto), de la configuración, que no se tocó.
- **Consultas:** 3 antes y 3 después (`ConsultasTests`, con y sin pedidos sin fecha); 1 en el selector.
- **Las otras tres zonas:** el parcial, dibujado antes y después con los mismos datos, con pedidos y vacío, da el mismo marcado (214 líneas, sin contar sangrías ni líneas en blanco).

### Revisión de pantallas

El agente, con Playwright MCP contra el 8001 y la base inventada `manzagrafica_e2e` (sembrada ese día). No se abrió el panel.

| Ancho | Modo | Resultado |
| ----: | :--- | :-------- |
| 360 | Claro y oscuro | Lista sin desplazamiento horizontal; filas de 82 px con un solo enlace de 316 × 71 px; texto mínimo 12 px |
| 768 | Claro y oscuro | Tabla sin desborde; botón de 141 × 40 px |
| 1440 | Claro y oscuro | Como la referencia: zona antes de la crítica, violeta, con botón |

- **Contraste en la zona:** texto mínimo 6,24 en oscuro y 6,48 en claro; borde del botón 3,78 y 4,76; ícono del botón 6,59 y 7,10; punto y tramo violeta 4,23 en los dos modos.
- **Teclado:** desde «Por agendar» de la leyenda, el siguiente tabulador llega al primer «Asignar fecha», con contorno de 2 px; Enter abre la edición.
- **Asignar fecha:** a cuatro pedidos, uno tocando la fila a 360 px. Pasaron a la crítica (1), la urgente (2) y la normal (1); la zona bajó de 4 a 3 y, sin ninguno, desapareció, con «0 Por agendar» sin enlace.
- **Consola:** sin mensajes.

**No se revisó:** un teléfono real, Safari, Firefox ni un lector de pantalla; textos largos de datos reales; el estado «hoy» y «hace 1 día» en el navegador (solo por pruebas); ni el peso de la pantalla.

## Migraciones

- Ninguna.

## Criterios de aceptación

- [x] Un pedido sin fecha aparece en la zona, se le asigna fecha con el botón y pasa a la que corresponde.
- [ ] La zona va antes de la crítica y coincide con las tres referencias: va antes; el parecido lo juzga el desarrollador.
- [x] Sin consultas nuevas: 3 y 3.
- [ ] La cantidad coincide con el conteo de activos sin fecha en la réplica: desarrollador.
- [x] TAB-03 figura como Implementada.

## Decisiones tomadas

- **D1 = A** (desarrollador, dicho): los pedidos sin fecha siguen contando en la presión.
- El botón lleva el ícono `edit-calendar-outline`, que muestran las referencias y figura en `mapa-de-iconos.md`; el encargo solo nombraba `event-busy-outline`.
- La clave interna del tramo sigue siendo `sin_fecha`, para no cambiar pruebas que no dependen del texto.
- El tramo y su punto usan `violet-500`, como la referencia y como los otros tramos (`red-500`, `emerald-500`). `DESIGN.md` (sección 9) pide usar el token, y la carpeta de referencias dice que `DESIGN.md` manda: queda a decisión del desarrollador pasarlo a `agendar` (dos clases y compilar).
- La definición de la épica queda `En revisión`, como pide el encargo; en iteraciones anteriores seguía `En curso`.

## Pendientes y riesgos

- **Desarrollador:** juzgar el parecido, comparar la cantidad en la réplica, commit, etiqueta `v15.6-por-agendar` y despliegue (respaldo de rutina, `collectstatic`, un Reload y `Ctrl+F5`). Si cambia una plantilla, hay que compilar otra vez.
- **Defecto anterior, no corregido:** a 360 px, al llegar por un ancla, `<html>` se desplaza 64 px: la barra superior queda fuera de la vista y abajo aparece un vacío. Pasa con `#zona-critica` y sin la zona nueva. Causa probable [inferido]: textos `sr-only` dentro de un `<main>` que no es `relative`. Propuesta anotada en el registro.
- **Medición de la 15-10:** la siembra tiene ahora 4 pedidos más, así que Trabajo semanal no es directamente comparable con la medición de la 08-09.

## Commit sugerido

`Épica 15 - Iteración 15-06: agrega la Zona Por Agendar a Trabajo semanal, con botón para asignar la fecha.`

## Anotación: color del tramo «Por agendar» (2026-12-28)

Ajuste sobre `6e1053c`, antes de preparar el despliegue. Las secciones anteriores describen el cierre antes de este ajuste.

- **Decidido** (desarrollador, 2026-12-28, dicho): el tramo y su punto de leyenda usan el token `agendar` (`DESIGN.md`), no `violet-500`. Reemplaza lo anotado en «Cómo queda» y en «Decisiones tomadas».
- **Cambios:** en `trabajo_semanal.html`, `fill-violet-500` → `fill-agendar` y `bg-violet-500` → `bg-agendar`; los otros tramos no cambian. La prueba `test_por_agendar_va_en_violeta_y_enlaza_a_su_zona` exige ahora el token (vista fallar antes del cambio). `tailwind.css` compilado por el desarrollador (huella `c93f430741ab`).
- **Pruebas:** `test_trabajo_semanal` y `test_plantillas_y_estaticos` → 108 pruebas `OK`, 44,6 s. La suite completa no se repitió después del ajuste.
- **Contraste** contra la tarjeta, del tramo y del punto, a 1440 px (Playwright MCP, base `manzagrafica_e2e` vuelta a sembrar):

| Modo | Color | Antes (`violet-500`) | Ahora (`agendar`) |
| :--- | :---- | -------------------: | ----------------: |
| Oscuro | `#A78BFA` sobre `#171717` | 4,23 | 6,59 |
| Claro | `#6D28D9` sobre blanco | 4,23 | 7,10 |

- **Consola:** sin mensajes. No se volvió a revisar a 360 ni a 768 px.
- **Criterios:** el desarrollador dice que la pantalla coincide con las referencias y que la cantidad coincide en la réplica (2026-12-28, dicho); quedan marcados en la iteración.

## Anotación: preparación del despliegue (2026-12-28)

Solo documentos, sobre `d59bf18`, con `main` limpio al empezar.

- Preparado `v15.6-por-agendar` ([`despliegue.md`, 3.40](../../../docs/operacion/despliegue.md)); retroceso `v15.5-trabajo-semanal`. La iteración sigue `En revisión`.
- Entre `v15.5-trabajo-semanal` (`8f8f047`) y `d59bf18` no cambian `requirements.txt`, `pedidos/migrations/` ni los modelos. De aplicación cambian siete archivos [consola].
- **El parecido aprobado es anterior** al cambio de `violet-500` por `agendar`.
- **Ventana entre el checkout y el Reload:** evaluada leyendo el código [derivado]. La simulación se intentó y la bloqueó el hook `bloquear_lectura_env.py`, porque el guion definía variables de entorno; no se buscó otro camino. Del CSS sí se comprobó qué clases trae cada versión [consola].
- La suite completa no se corrió en esta preparación: se repite antes de etiquetar.
- **Corregido en `despliegue.md`, 3.39:** ya no se nombra la carpeta de respaldos (decisión del desarrollador).
