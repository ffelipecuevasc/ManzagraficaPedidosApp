# Bitácora · 06-04 · Tanda 1 · Bloque B (duplicados históricos) (2026-12-05)

- **Fecha:** 2026-12-05 (hora de Chile)
- **Agente:** Claude Code (Sonnet 5.5)
- **Estado final:** bloque B **hecho en local**, sin commit, etiqueta ni despliegue. La iteración 06-04 sigue `Pendiente` (**tanda 1 hecha en local**; faltan las tandas 2 y 3: bloques A y C).
- **Alcance:** solo el bloque B (D7: orden B, A, C). **No** se tocaron la pantalla, las vistas ni las plantillas; no hay migración, ni tipos de evento, ni cambios en `AGENTS.md`, `plan-de-trabajo.md` o `DESIGN.md`. No ejecuté docker, `mysql` ni `mysqldump`; no abrí `backups/`. Nada en producción.
- **Origen de los datos:** [código], [documento], [medido] (lo que ejecuté en esta tanda y vi la salida; es suite local contra el MySQL del desarrollador), [consola] (lo que pegue el desarrollador) e [inferido]. [Iteración](../../10_epicas/epica-06-mantencion-respaldos/iteracion-06-04-rediseno-del-modulo-de-base-de-datos.md).

## Qué se hizo

| Archivo | Cambio |
| :------ | :----- |
| `pedidos/tests/test_duplicados.py` | **Nuevo, escrito primero.** 21 pruebas: B1 a B12 de la iteración más 9 de apoyo (puras y de borde) |
| `pedidos/duplicados.py` | **Nuevo.** Lógica pura (`firma_de_items`, `candidatos`, `agrupar`), los tipos (`FilaPedido`, `Grupo`, `Resultado`) y `buscar_duplicados()`, que lee con dos consultas |
| `pedidos/management/commands/contar_duplicados.py` | **Nuevo.** La orden, con `--ids` |

No se modificó ningún archivo existente (`git status`: solo esos tres archivos nuevos en el código). Esta bitácora y el registro son los únicos documentos tocados.

## Orden de trabajo (regla 15)

1. **Línea base [medido]:** `python manage.py test pedidos` → **751 pruebas, `OK (skipped=1)`**, 735 s. Coincide con lo que dejó la 06-03.
2. **Pruebas primero [medido]:** escribí `test_duplicados.py` sin el módulo y la corrida falló **por el motivo correcto**: `ImportError: cannot import name 'duplicados' from 'pedidos'`. Para demostrarlo con el módulo ya escrito lo moví un momento fuera de `pedidos/` y lo devolví.
3. **Implementación [medido]:** con el módulo y la orden, las 20 pruebas de entonces pasaron a la primera.
4. **Comprobación de que las pruebas muerden [medido]:** cambié `<=` por `<` en la cadena de `agrupar` y **falló B2** (el borde de 60 s inclusive), como debía; lo devolví. No probé mutaciones de los demás bordes.
5. **Una prueba más:** `test_b10_bis` (sin candidatos, una sola consulta) y B10 con el número exacto (2 consultas). Corrida del módulo: **21 pruebas `OK`**.

## Qué hace (P12 y P13)

- **Instante:** `fecha_solicitud` (E6 de la iteración [código]: está fuera de `PedidoForm`).
- **Firma:** cliente + multiconjunto de `(producto, cantidad)` con `Decimal` normalizado (`2`, `2,00` y `2E+0` son iguales); se ignoran el orden y el precio; **una línea repetida cuenta dos veces** (dos líneas de 1 no son una línea de 2: es una decisión mía, con su prueba).
- **Grupo:** consecutivos de la misma firma a **≤ 60 s inclusive**. Tres a 40 s cada uno son un grupo de 3; 40 s y 70 s, un grupo de 2 y uno suelto.
- **Dos consultas:** (1) todos los pedidos, ordenados, con id, cliente, fecha, resumen y valor (el resumen y el valor solo se comparan, **nunca se imprimen**); (2) los ítems **solo de los candidatos** (los que tienen otro del mismo cliente a ≤ 60 s). Sin candidatos, la segunda no se ejecuta (**1 consulta**).
- **Mes de Chile en Python** con `timezone.localtime` (regla 8.6), el del primer pedido del grupo.
- **Desgloses (no cambian el conteo):** grupos de 2 y de 3 o más; diferencia máxima ≤ 5 s y de más de 5 s hasta 60 s (**dos cubetas excluyentes que suman el total**: la iteración decía «≤ 5 s y ≤ 60 s», que se prestaba a contar dos veces); sin ítems; mismo resumen; mismo valor de venta; por mes.
- **Salida** por `self.stdout`, sin `print`, con punto de miles y coma decimal (`formatear_numero` de `pedidos.disco`). Sin `--ids` no hay ningún `#`. Con `--ids` agrega, por grupo, `pedidos #a, #b · dd-mm-aaaa HH:MM:SS · diferencia máxima x,y s`. Termina con «Tiempo de la consulta» y «**Es un piso: los duplicados que ya se borraron no aparecen.**».

## Consultas antes y después (regla 8.12)

| | Antes | Después |
| :-- | :---- | :------ |
| Consultas de `buscar_duplicados()` | No existía | **2** con candidatos, **1** sin ellos [medido por B10 y B10 bis con `CaptureQueriesContext`] |
| Con 10 y con 200 pedidos | — | **2 y 2** (iguales: no crece por fila) [medido por B10] |
| Escrituras (`INSERT`, `UPDATE`, `DELETE`, DDL) | — | **0** [medido por B9] |

No hay «antes» porque la orden es nueva: no se tocó ninguna consulta existente. Las pantallas no se tocaron.

## Cómo cubren la iteración B1 a B12

| Prueba de la iteración | Dónde |
| :--------------------- | :---- |
| B1 · 10 s | `DefinicionTests.test_b1_…` |
| B2 · borde de 60 s | `test_b2_…` (60,000000 s entra; 60,000001 s no, con microsegundos guardados en MySQL) |
| B3 · lo que cuenta y lo que no | `test_b3_…` (otro cliente, producto, cantidad, ítem de más; `2`/`2,00`, otro precio, otro orden) |
| B4 · cadena | `test_b4_…` |
| B5 · sin ítems | `DesgloseTests.test_b5_…` |
| B6 · desgloses | `test_b6_…` |
| B7 · mes de Chile | `test_b7_…` (02:30 UTC del 01-12 cuenta en noviembre) y `test_b7_bis_…` (orden de los meses) |
| B8 · orden por fecha | `DefinicionTests.test_b8_…` |
| B9 · solo lectura | `SoloLecturaTests.test_b9_…` (conteo de filas de 7 tablas antes y después; `registrar_evento` sin llamar; cero escrituras en el SQL; `makemigrations --check` sin cambios) y una prueba que busca en el **código fuente** de los dos módulos `.delete(`, `.save(`, `.create(`, `.update(`, `bulk_`, `transaction`, `print(`, `registrar_evento`, `.raw(` y `cursor(` |
| B10 · consultas constantes | `test_b10_…` y `test_b10_bis_…` |
| B11 · salida | `OrdenTests.test_b11_…` (no aparece el nombre, el teléfono, el resumen ni el monto de un cliente ficticio; sin `--ids` no hay números de pedido; con `--ids` sí, y tampoco hay datos de clientes) y `test_b11_bis_…` (1.234 con punto de miles; el tiempo con coma) |
| B12 · sin pedidos y con uno | `test_b12_…` |
| Apoyo (puras) | `FuncionesPurasTests`: firma, línea repetida, candidatos, orden de `agrupar`, resultado vacío |

## Verificación

- `python manage.py check` → `System check identified no issues` [medido].
- `python manage.py makemigrations --check --dry-run` → `No changes detected` [medido].
- **Suite completa:** véase «Resultado de la suite» abajo.
- `git status` [medido]: solo `pedidos/duplicados.py`, `pedidos/management/commands/contar_duplicados.py` y `pedidos/tests/test_duplicados.py`.

## Resultado de la suite

**772 pruebas, `OK (skipped=1)`** en 1.001 s [medido]: las 751 de la línea base más las 21 nuevas, sin ninguna existente en rojo. La omitida es la misma de siempre (enlaces simbólicos en Windows, 06-03). Antes: 751 `OK`; después: 772 `OK`.

## Migraciones

Ninguna. `sqlmigrate` no aplica. `makemigrations --check --dry-run` sin cambios.

## Réplica: ensayo previo a producción (lo hace el desarrollador)

La iteración pide ensayar la orden en la réplica (≥ 10 corridas con su tiempo) antes de correrla en producción. Con el contenedor MySQL encendido y tu `.env` habitual de la réplica, en Git Bash, desde la raíz del repositorio:

```
python manage.py contar_duplicados
for i in $(seq 1 10); do python manage.py contar_duplicados | grep "Tiempo de la consulta"; done
time python manage.py contar_duplicados > /dev/null
python manage.py contar_duplicados --ids > ~/duplicados-ids-replica.txt
```

1. La **primera** muestra los conteos (lo único que se pega).
2. La **segunda** da 10 tiempos (la primera corrida suele ser más lenta, en frío; anótala aparte).
3. La **tercera** da el tiempo de pared y la CPU (`user` y `sys`) del proceso completo, con el arranque de Django.
4. La **cuarta** deja los números de pedido **fuera del repositorio** (`~/`), para revisarlos tú con el cliente. **No los pegues en documentos** (D2: la evidencia lleva conteos). No hay nombres en ese archivo, pero sí números de pedido y fechas.

**Qué pegar de vuelta (solo esto):**

| Dato | Valor |
| :--- | :---- |
| Pedidos revisados | |
| Grupos · pedidos en grupos · sobrantes | |
| De 2 · de 3 o más | |
| Hasta 5 s · más de 5 y hasta 60 s | |
| Sin ítems · mismo resumen · mismo valor | |
| Por mes de Chile | |
| Tiempo de la consulta, 10 corridas (la primera aparte) | |
| `real`, `user`, `sys` de la tercera orden | |
| Fecha de carga de la réplica | (No informado hasta hoy [documento: 05-00]) |

Con los tiempos fijas tú lo que quieras vigilar; **no hay umbral para esta orden** y no lo inventé. La consola de producción cuenta contra los 100 s de CPU diarios [documento: `AGENTS.md`, sección 4]: la CPU de la tercera orden dirá si cabe holgada.

No hay `evidencia-06-04.md`: la iteración la pide en la tanda 3 (despliegue y día 0, con la orden en producción), no ahora. Hasta entonces, lo de arriba es el único pedido al desarrollador.

## Decisiones y desviaciones menores (para que no sorprendan)

1. **Cubetas de diferencia máxima:** excluyentes (`hasta_5s` y `de_5_a_60s`), no acumulativas. Propuesta mía; cambia una línea si prefieres otra.
2. **«Diferencia máxima» de un grupo** = la mayor entre **consecutivos** (no entre el primero y el último), coherente con la cadena de P13.
3. **`formatear_numero` se importa de `pedidos.disco`.** Evita duplicar el formato chileno; acopla la orden a ese módulo. Si el bloque A mueve el formato a otro lugar, se ajusta aquí.
4. **Una línea repetida de un mismo producto no se suma** (dos líneas de 1 ≠ una de 2).
5. La orden no usa `transaction.atomic()` ni nada parecido: solo lee.

## Avisos

1. **Producción tiene un solo usuario, superusuario** (aviso del encargo): no lo usé como dato en ningún documento ni prueba. Las pruebas crean sus propios usuarios y clientes ficticios con las factorías.
2. **El conteo es un piso** (E6): los duplicados que ya se borraron (como el 917 de AUD-04-001) no aparecen, ni los que se editaron después de crearse. La salida lo dice.
3. **`fecha_solicitud` no es estrictamente la fecha de creación:** solo el admin podría editarla [código] y no consta que se haya hecho [no medido].
4. **`pedidos_revisados` trae todos los pedidos a memoria** (cinco columnas por pedido). Con ≈ 1.100 pedidos [documento: 05-00 y 14-06] es poco; si la tabla creciera mucho, la orden crece con ella. No medí memoria.
5. **El filtro por candidatos usa `IN (…)`** con los ids de los candidatos. Con muchos candidatos la consulta se alarga; con los volúmenes de hoy no importa. No lo parto en tandas para no perder la cuenta constante de consultas.
6. **El ensayo de rendimiento real (tiempo con los datos reales) no se hizo:** lo único medido es la suite con datos sintéticos.

## Qué no pude ver

- La **réplica** y **producción** (cuántos duplicados hay, cuánto tarda la orden con ≈ 1.100 pedidos, la fecha de carga de la réplica).
- Si alguna vez se editó `fecha_solicitud` desde el admin.
- El tiempo de la orden dentro de la consola de PythonAnywhere (CPU frente a los 100 s).
- No leí `.env` ni sé a qué base apuntaba la suite aparte de que es la de pruebas de Django contra el MySQL del desarrollador (que la 06-03 describe como Docker local).

## Pendiente

- **El desarrollador:** commit del bloque B (mensaje sugerido abajo), el ensayo en la réplica con los comandos de arriba y los conteos que pegue.
- **Tanda 2:** bloque A (pantalla). **Tanda 3:** bloque C (lista y descarga), documentación operativa (`respaldo.md`, `mantencion-diaria.md`, `despliegue.md`), `evidencia-06-04` y cierre. En la tanda 3 se agrega `python manage.py contar_duplicados` a los comandos de `AGENTS.md` (propuesta de texto en la bitácora de redacción).

## Commit sugerido

`Épica 6 - Iteración 06-04: agrega la orden contar_duplicados, de solo lectura, con su lógica y 21 pruebas escritas antes (bloque B); tanda 1 hecha en local.`
