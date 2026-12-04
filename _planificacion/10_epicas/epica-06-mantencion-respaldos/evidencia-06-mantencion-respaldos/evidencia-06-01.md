# Evidencia 06-01 · Fechas locales y registro diario de métricas

- **Iteración:** [iteracion-06-01](../iteracion-06-01-fechas-locales-y-metricas-diarias.md)
- **Etiqueta:** `v6.1-fechas-locales` (D7 = A), commit `83b7988`. Partida y retroceso: `v14.5-abono-edicion` (`a9c2c93`) [dicho por el desarrollador el 2026-12-03; coincide con [bitacora-14-06-cierre](../../../99_bitacora/epica-14-mantenimiento/bitacora-14-06-cierre.md)]. ~~Retroceso: la versión estable vigente al desplegar (según el registro, `v14.5-abono-edicion`; confírmala con `git describe --tags` en el servidor).~~ El `git describe` posterior al checkout no se informó.
- **Quién ejecuta:** todo lo de este archivo lo ejecuta el **desarrollador**. El agente no ejecuta nada en producción.
- **Cambio de esquema:** ninguno (`makemigrations --check --dry-run`: «No changes detected»).
- **Estado de esta evidencia (2026-12-03):** completada con lo que el desarrollador pegó de la consola y lo que dijo. Todas las horas son de Chile.

**Cómo se lee.** **Comprobado (consola)** es lo que el desarrollador pegó de una consola (réplica, PC o PythonAnywhere). **Dicho** es lo que el desarrollador afirma sin haber pegado la salida. Lo que no consta se escribe como «No consta».

## 0. Re-medición en la réplica (antes de desplegar)

Con la réplica levantada en local (puerto 8000, `manzagrafica_replica`), la orden en modo ensayo **solo cuenta**:

```bash
python manage.py limpiar_historial_bd
```

→ Resultado (filas, días de Chile, sobrantes): **Comprobado (consola):** 229 filas, 144 días de Chile, 85 sobrantes. No se informó el máximo de filas por día.

Ensayo de la limpieza real en la réplica (respalda antes la réplica si quieres conservarla tal cual):

```bash
python manage.py limpiar_historial_bd --ejecutar
python manage.py limpiar_historial_bd
```

→ Resultado (borradas, quedan; el segundo comando debe decir `sobrantes: 0`): **Comprobado (consola):** borradas 85, quedan 144; el reconteo dio `sobrantes: 0`. Coincide con el ensayo (229 − 85 = 144).

- **Respaldo previo de la réplica** (**Comprobado (consola)**): `replica_antes_06-01.sql`, 1.631.600 bytes, SHA-256 `5c3919a7bbfc57064f7ef9e0b23d2cf6a0f9ee01bc413a207b54da3118e3e538`, `VÁLIDO` 20 de 20, `CUMPLE D2`.
- **`mantencion_diaria` en la réplica** (**Comprobado (consola)**): las dos veces que se corrió dijo «ya existía la fila del día»: la réplica ya traía la fila de hoy. Por eso **la rama «fila creada» no se ensayó en la réplica**; la cubren las pruebas automatizadas.

## 1. Respaldo previo (obligatorio)

Sigue `docs/operacion/respaldo.md`, secciones 2 y 3: genera, descarga y verifica con `scripts/verificar_respaldo.py`.

→ Resultado (archivo y veredicto): **Comprobado (consola):** `respaldo_03-12-2026_20-44-38.sql`, 1.635.979 bytes, SHA-256 `1e7eefdaf05843e2385fda63176cde61d1674a58b995f6e1b7a8126b41ad5677`, `VÁLIDO` 20 de 20, `RESULTADO: CUMPLE D2`, código de salida 0. Tomado con `v14.5-abono-edicion` activo. La rotación quedó en `server.log` a las 20:44:39 y el checkout fue hacia las 20:53: el respaldo es anterior al checkout (consola).

## 2. Despliegue

Sigue `docs/operacion/despliegue.md`, sección 3, con la etiqueta `v6.1-fechas-locales`. No hay migración ni estáticos nuevos.

→ Resultado (commit, hora del Reload, `Starting uWSGI`): commit `83b7988`. **Comprobado (consola):** un solo `Starting uWSGI`, a las **20:55:03**. En el servidor, antes del Reload (**Comprobado (consola)**): diff de `requirements.txt`, migraciones y estáticos **vacío**; `migrate --plan` **sin operaciones**; `check --deploy` solo **W005 y W021**; sin `collectstatic`.

- **El diff de la etiqueta** (12 archivos, +937 −49) trae, además del código de la iteración, el hook de `.env`, `AGENTS.md` y dos archivos de la 14-07 (`75113ce` y `10f7717`), sin efecto en el servidor (**Comprobado (consola)**).
- **Pruebas locales** (**Comprobado (consola)**): 592 pruebas, `OK`, sin fallos esperados, 571,9 s.

## 3. Limpieza en producción (consola Bash de PythonAnywhere)

```bash
cd /home/manzagrafica/ManzagraficaPedidosApp
source venv/bin/activate
python manage.py limpiar_historial_bd
```

→ Resultado del ensayo: **Comprobado (consola):** 229 filas, 144 días de Chile, 85 sobrantes: **igual a la réplica**.

Si el ensayo es razonable:

```bash
python manage.py limpiar_historial_bd --ejecutar
python manage.py limpiar_historial_bd
```

→ Resultado (borradas, quedan, `sobrantes: 0`): **Comprobado (consola):** borradas 85, quedan 144; reconteo **144 filas, 144 días, 0 sobrantes**, hacia las 21:01.

- **CPU** (**Comprobado (consola)**, user+sys): 0,53 s y 0,63 s en las dos corridas medidas (no se informó a qué comando corresponde cada una); `mantencion_diaria`: 0,01 s. Todo muy por debajo de los 100 s diarios de CPU de la consola.

Si el modo real informa «Resultado inesperado», no borró nada (transacción): detente y avisa. **No ocurrió.**

## 4. Día 0 (RDA-021)

1. Cuenta las filas de `HistorialBD` (segundo comando del paso 3: `filas: N`).
2. Abre el panel dos veces. Repite el conteo: como mucho una fila más, la de hoy (la primera visita del día de Chile la escribe; la segunda no). Si la limpieza ya dejó la fila de hoy, el conteo no cambia.
3. Abre trabajo semanal, estadísticas de pedidos (gráfico anual con datos) y estadísticas de pagos: sin errores.
4. Crea una cotización de prueba solo hasta ver el formulario: la «Fecha Emisión» es la de hoy en Chile.

→ Resultado:

| Punto | Resultado | Origen |
| :---- | :-------- | :----- |
| 1. Conteo tras la limpieza | 144 filas (paso 3) | Comprobado (consola) |
| 2. Panel dos veces | Abrió dos veces, sin errores | **Dicho** |
| 2. Hora de las dos visitas al panel | **No consta.** No se informó; el 144 de hacia las 21:01 no se puede ubicar frente a ellas | — |
| 2. Conteo después de las visitas | ~~No consta.~~ **Comprobado (consola), ~21:34 de Chile (00:34 UTC en la consola):** `limpiar_historial_bd` (ensayo) dio **144 filas, 144 días de Chile, 0 sobrantes**. Es posterior a todo el uso del navegador (el último, a las 21:06): no hay filas duplicadas tras las visitas. No distingue si la fila de hoy ya la dejó la limpieza o la escribió la primera visita [inferido] | Comprobado (consola) |
| 3. Trabajo semanal, estadísticas de pedidos (gráfico con datos) y de pagos | Sin errores | **Dicho** |
| 4. «Nueva cotización» (solo el formulario) | A las 21:06 mostró la fecha de hoy | **Dicho** |

- **Registro de errores** (**Comprobado (consola)**, 21:03:52): 5 líneas `nivel=ERROR` (`OSError: write error`, de `root`), **todas anteriores al Reload**; la última es del 15:01:02. Esa hora de `server.log` (21:03:52, Chile) coincidió con la que mostraba la consola de PythonAnywhere en UTC (00:03): Chile estaba en UTC−3.
- **Registro de errores, chequeo posterior** (**Comprobado (consola)**, ~21:34 de Chile; 00:34 UTC en la consola): `grep -c nivel=ERROR` dio **5**, igual que a las 21:03:52. Es posterior a todo el uso del navegador (el último, a las 21:06), así que cubre el chequeo del registro que figuraba como «No consta»: ningún `ERROR` nuevo tras el uso de las pantallas.
- **Franja del defecto.** Las 21:06 de Chile eran las 00:06 UTC del día siguiente (UTC−3, [consola]): la fecha de hoy que mostró «Nueva cotización» a esa hora [dicho] es la comprobación de F6 en la franja en que el defecto aparecía.

## 5. Regla de retroceso

- Un 5xx en las pantallas tocadas o cifras incoherentes: `docs/operacion/retroceso.md`, caso 1 (volver a la etiqueta anterior). Sin migración.
- La limpieza borró de más: caso 3 (restaurar el respaldo del paso 1), decisión del desarrollador con los conteos a la vista.

**No se activó** (dicho: sin errores en las pantallas del día 0; el conteo final de la limpieza fue el esperado).

## 6. Día siguiente

Abre el panel al día siguiente y cuenta de nuevo: una fila más, la del nuevo día de Chile.

→ Resultado: `PENDIENTE_DESARROLLADOR`. Abrir el panel el **2026-12-04** y contar: se espera **145 filas** [inferido: 144 de hoy más la del nuevo día de Chile]. No bloquea el cierre de la iteración.

## Pendientes de esta evidencia

- `PENDIENTE_DESARROLLADOR`: el conteo del día siguiente (paso 6, 145 filas esperadas).
- `PENDIENTE_DESARROLLADOR`: la fecha vigente de «Run until» de la web app en PythonAnywhere. La iteración registró 2027-01-03 [dicho] frente a 2027-01-01 en `evidencia-05-06.md:23`; no consta cuál rige hoy ni si se renovó.
- No consta: la hora de las dos visitas al panel (paso 4.2). ~~El conteo de filas tras las visitas y un chequeo del registro de errores posterior al uso de las pantallas~~ constan desde el chequeo de las ~21:34 (paso 4).
