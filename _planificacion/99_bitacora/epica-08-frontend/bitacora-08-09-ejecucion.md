# Bitácora 08-09 · Medición final del navegador (ejecución)

- **Fecha:** 2026-12-24
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** En revisión

## Resumen

Se midió el navegador con el método de la 08-01, el código antiguo (`fce1dd2`) y el actual (`2c91aa7`) el mismo día, con la misma siembra y el equipo quieto. En V1, V2 y V3 bajan el primer contenido pintado, el peso transferido y las peticiones. «Nuevo pedido», fuera del criterio, transfiere más en local porque el servidor de desarrollo no comprime. No se cambió código. La épica la cierra el desarrollador.

Las cifras, el veredicto, la matriz del criterio de término y los pendientes están en la [iteración](../../10_epicas/epica-08-frontend/iteracion-08-09-medicion-final-del-navegador.md). Aquí va cómo se obtuvieron.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `_planificacion/10_epicas/epica-08-frontend/iteracion-08-09-medicion-final-del-navegador.md` | Estado, tablas, producción, veredicto, matriz, pendientes, decisiones y criterios |
| `_planificacion/10_epicas/epica-08-frontend/definicion-epica-08.md` | Fila de la 08-09 y última revisión |
| `_planificacion/00_producto/auditoria-tecnica.md` | AUD-04-005 resuelto; destinos de AUD-05-001, 004, 006, 007 y 008; notas del cierre |
| `_planificacion/00_producto/registro-pendientes.md` | Estado, pendientes e historial |
| `_planificacion/99_bitacora/epica-08-frontend/bitacora-08-09-ejecucion.md` | Esta bitácora |

Sin cambios en código, plantillas, estáticos, pruebas, configuración ni documentos protegidos. Lo generado al medir queda en `.playwright-mcp/`, fuera del repositorio.

## Verificación

### Antes de medir

- `git status --short` vacío, `HEAD` = `2c91aa7`, puerto 8001 en `000` y las 12 migraciones de la base inventada en `[X]`.
- Siembra con fecha base 2026-12-24: 872 clientes, 55 productos, 54 pedidos (5 críticos, 27 urgentes, 2 futuros y 20 terminados), 69 ítems y 33 pagos. El pedido de detalle tiene 4 ítems y 2 pagos, como en la 08-01.
- Sondeo: política de contenido que bloquea, sin `Content-Encoding`, sin líneas `data:` en la lista y sin errores de consola.

### Series

- «Antes»: se comprobó primero que respondía el código antiguo (pedía Google Fonts, el compilador de Tailwind y jQuery). 60 cargas (50 válidas y 10 de calentamiento) y 10 listas.
- Entre las dos: el desarrollador detuvo el servidor antiguo y quitó los cinco orígenes. Comprobado: 8001 en `000` y la configuración de Playwright solo con el servidor local.
- «Después»: 60 cargas y 10 listas; ninguna pidió nada fuera de `127.0.0.1:8001`.
- En las 120 cargas: ancho 1280, el modo que correspondía, quietud alcanzada y sin errores de red. 0 descartadas. **Ninguna celda superó el umbral de ruido: no se repitió nada.**
- El resumidor lo corrió el desarrollador; la tabla del «antes», con `--a-mano`.

### Recorrido (no es medición)

22 pantallas más, con el usuario común: listados de clientes, cotizaciones, productos y pagos; estadísticas de pedidos y de pagos; editar, duplicar y eliminar un pedido; crear, editar y eliminar un cliente; nueva cotización; crear, ver, editar y eliminar un producto; y registrar (dos vías), ver, editar y eliminar un pago. Solo se abrieron (GET): 0 sitios externos, 0 respuestas de error y consola sin errores (un aviso: «No se encontraron botones de acordeón»).

**Sin abrir:** el panel, y el detalle, edición, borrado, conversión y PDF de cotización (la siembra no crea cotizaciones). En las plantillas, las únicas direcciones de otros sitios son enlaces (WhatsApp y LinkedIn), no recursos [verificado en el código].

### Después de medir

- Servidor 8001 detenido (`000`) y navegador cerrado.
- `python manage.py check`: sin problemas. `python manage.py makemigrations --check --dry-run`: `No changes detected`.
- Pruebas: `python manage.py test pedidos` → 1.327 pruebas `OK` (2 omitidas), 1.081 s [consola].
- Las cifras 08-01 copiadas en la iteración coinciden con su bitácora (0 diferencias).
- Revisión de pantallas a 360 px: no corresponde, no se tocó ninguna.

## Lo que se desvió del plan

- **Tres bloqueos de los hooks, sin rodearlos.** Un guion para hallar el pedido de detalle leía variables de entorno: el pedido se buscó por el listado. Abrir el acceso sin `?next=` en una pestaña aislada: se usó `?next=`. Leer la dirección desde `browser_evaluate`: se usó la lista de peticiones.
- Una pestaña aislada nueva abre a 360 px: se vuelve a fijar el ancho y el modo antes de medir.
- El acceso en oscuro se midió al final en las dos series, para mantenerlas iguales entre sí.
- El resumidor del «antes» se corrió antes de apagar ese servidor (el plan lo ponía al final), por si había que repetir una celda.
- Los recursos sin tamaño del «antes» los midió el desarrollador con F12; el agente los pasó a `recursos-a-mano.json`.
- La tabla F se midió en Edge InPrivate.
- La política de contenido del código antiguo no se comprobó en la sesión.
- En producción se descartaron tres lecturas hechas en local y dos relecturas sin recargar [dicho].

## Lo que no se verificó

- Por qué en la carga 1 de producción el resumen de Red (DCL 1,44 s) no calza con el script (3,12 s).
- Que las tres pantallas de la base de datos no pidan nada externo: se infiere de los nombres y la política; la columna «Dominio» no se veía.
- El primer pedido real guardado con el candado: todavía no ocurre [dicho].
- La respuesta del dueño sobre si la aplicación todavía demora.
- Safari, Firefox, un teléfono y un lector de pantalla reales (Épica 15).

## Migraciones

- Ninguna.

## Criterios de aceptación

Marcados en la iteración. Queda sin marcar la copia `..\medicion-0801`, que borra el desarrollador.

## Decisiones tomadas

- D1 a D7 = A, con el inicio y la consulta previa (2026-12-24, desarrollador), antes de medir.

## Pendientes y riesgos

- **Del desarrollador:** borrar la copia (`Remove-Item ..\medicion-0801\.env` y `git worktree remove ..\medicion-0801`) y los auxiliares de `.playwright-mcp/`; revisar y hacer el commit; decidir el cierre de la épica y confirmar los destinos propuestos.
- **El HTML de las vistas con sesión pesa más que en la 08-01** (cifras en la iteración). En producción viaja comprimido; la Épica 15, que rediseña esas pantallas, puede tenerlo presente.
- Los tiempos del «antes» de hoy son más bajos que los de la 08-01 (por ejemplo, V1 en claro: 336 ms hoy y 696 con el equipo quieto el 2026-12-17). Sin medir el «antes» el mismo día, la mejora se habría confundido con la diferencia entre días.

## Commit sugerido

`Épica 8 - Iteración 08-09: mide el navegador, bajan tiempo, peso y peticiones en las tres vistas y deja el veredicto del criterio de término; solo documentos.`
