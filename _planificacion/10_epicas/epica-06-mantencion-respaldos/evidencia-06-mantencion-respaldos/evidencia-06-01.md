# Evidencia 06-01 · Fechas locales y registro diario de métricas

- **Iteración:** [iteracion-06-01](../iteracion-06-01-fechas-locales-y-metricas-diarias.md)
- **Etiqueta:** `v6.1-fechas-locales` (D7 = A). Retroceso: la versión estable vigente al desplegar (según el registro, `v14.5-abono-edicion`; confírmala con `git describe --tags` en el servidor).
- **Quién ejecuta:** todo lo de este archivo lo ejecuta el **desarrollador**. El agente no ejecuta nada en producción.
- **Cambio de esquema:** ninguno (`makemigrations --check --dry-run`: «No changes detected»).

Completa cada `→ Resultado:` con lo que veas, sin nombres ni montos de clientes.

## 0. Re-medición en la réplica (antes de desplegar)

Con la réplica levantada en local (puerto 8000, `manzagrafica_replica`), la orden en modo ensayo **solo cuenta**:

```bash
python manage.py limpiar_historial_bd
```

→ Resultado (filas, días de Chile, sobrantes): `PENDIENTE_DESARROLLADOR`

Ensayo de la limpieza real en la réplica (respalda antes la réplica si quieres conservarla tal cual):

```bash
python manage.py limpiar_historial_bd --ejecutar
python manage.py limpiar_historial_bd
```

→ Resultado (borradas, quedan; el segundo comando debe decir `sobrantes: 0`): `PENDIENTE_DESARROLLADOR`

## 1. Respaldo previo (obligatorio)

Sigue `docs/operacion/respaldo.md`, secciones 2 y 3: genera, descarga y verifica con `scripts/verificar_respaldo.py`.

→ Resultado (archivo y veredicto): `PENDIENTE_DESARROLLADOR`

## 2. Despliegue

Sigue `docs/operacion/despliegue.md`, sección 3, con la etiqueta `v6.1-fechas-locales`. No hay migración ni estáticos nuevos.

→ Resultado (commit, hora del Reload, `Starting uWSGI`): `PENDIENTE_DESARROLLADOR`

## 3. Limpieza en producción (consola Bash de PythonAnywhere)

```bash
cd /home/manzagrafica/ManzagraficaPedidosApp
source venv/bin/activate
python manage.py limpiar_historial_bd
```

→ Resultado del ensayo: `PENDIENTE_DESARROLLADOR`. Debe parecerse a lo de la réplica más las filas que se hayan sumado desde el refresco.

Si el ensayo es razonable:

```bash
python manage.py limpiar_historial_bd --ejecutar
python manage.py limpiar_historial_bd
```

→ Resultado (borradas, quedan, `sobrantes: 0`): `PENDIENTE_DESARROLLADOR`

Si el modo real informa «Resultado inesperado», no borró nada (transacción): detente y avisa.

## 4. Día 0 (RDA-021)

1. Cuenta las filas de `HistorialBD` (segundo comando del paso 3: `filas: N`).
2. Abre el panel dos veces. Repite el conteo: como mucho una fila más, la de hoy (la primera visita del día de Chile la escribe; la segunda no). Si la limpieza ya dejó la fila de hoy, el conteo no cambia.
3. Abre trabajo semanal, estadísticas de pedidos (gráfico anual con datos) y estadísticas de pagos: sin errores.
4. Crea una cotización de prueba solo hasta ver el formulario: la «Fecha Emisión» es la de hoy en Chile.

→ Resultado: `PENDIENTE_DESARROLLADOR`

## 5. Regla de retroceso

- Un 5xx en las pantallas tocadas o cifras incoherentes: `docs/operacion/retroceso.md`, caso 1 (volver a la etiqueta anterior). Sin migración.
- La limpieza borró de más: caso 3 (restaurar el respaldo del paso 1), decisión del desarrollador con los conteos a la vista.

## 6. Día siguiente

Abre el panel al día siguiente y cuenta de nuevo: una fila más, la del nuevo día de Chile.

→ Resultado: `PENDIENTE_DESARROLLADOR` (no bloquea el cierre de la iteración).
