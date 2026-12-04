# Mantención diaria

Qué hace la aplicación sola cada día de Chile, cómo se dispara, cómo se ejecuta a mano y qué mirar si un paso falla. La decisión que lo sustenta es la RDA-026 (excepción a las reglas 5 y 8.10 de `AGENTS.md`); el diseño, la iteración 06-02 (`_planificacion/10_epicas/epica-06-mantencion-respaldos/`).

> **Estado (2026-12-04, fase 1 de la 06-02):** el disparo, los pasos y la orden manual están en el código. Quedan `PENDIENTE_DESARROLLADOR` el **tope del volcado** y el **umbral de la primera visita** (ver la sección 6): mientras no se fijen, el volcado no tiene tope y no se avisa de visitas lentas. Nada de esto está desplegado.

## 1. Qué hace

Tres pasos, siempre en este orden y cada uno **independiente** (si uno falla, los otros se ejecutan igual y el panel responde normal):

| Paso | Qué hace | Cuándo hace algo |
| :--- | :------- | :--------------- |
| `metricas` | Guarda una fila en `HistorialBD` con el peso de la base y los totales | Una vez por día de Chile (si ya hay fila del día, «no corresponde hoy») |
| `purga` | Borra los eventos de `RegistroEvento` anteriores a 365 días, en una transacción | Siempre corre; hoy borra 0 filas (el primer evento purgable aparece hacia el 2027-10-25) |
| `respaldo` | Genera un `.sql` en `backups/` y deja el evento `respaldo_generado` sin usuario | Si el **último corte** (día 1 o 15 ya pasado) no tiene respaldo; ver abajo |

**El corte.** El calendario son los días 1 y 15, en hora de Chile. El paso no pregunta «¿hoy es 1 o 15?»: pregunta cuál fue el último corte (el 1 o el 15 más reciente que ya llegó) y si en `backups/` hay un respaldo con fecha en el nombre **igual o posterior**. Si no hay, respalda. Así, si nadie abrió el panel el 1, el respaldo se hace en la primera visita de los días siguientes.

- Cuenta **cualquier** `respaldo_dd-mm-aaaa_HH-MM-SS.sql`, hecho a mano (botón de la pantalla de la base) o por la mantención. **No** cuentan el de emergencia (`emergencia_…`, el previo a restaurar) ni los de medición.
- La marca es el **archivo**, no el evento. `registrar_evento` absorbe sus errores y un evento perdido no repite el respaldo.
- La rotación (5 respaldos por cantidad) no toca la marca: conserva los más recientes y el que marca el corte es el más reciente. Pero **cada respaldo automático empuja fuera uno de los 5, también uno manual reciente** (R3, hasta que la 06-03 rediseñe la rotación por antigüedad): descarga y verifica en tu equipo los respaldos manuales que quieras conservar (`respaldo.md`).

## 2. Cómo se dispara

- **El panel** (`GET /`, `dashboard`) llama a `mantencion_si_corresponde()`. Si **no hay fila de `HistorialBD` del día de Chile**, es la primera visita: ejecuta los tres pasos. Desde la segunda visita solo cuesta una consulta de lectura (la misma del chequeo de antes) y no escribe nada.
- **Un solo intento de respaldo por día de Chile.** Como el respaldo corre en la primera visita, si el volcado se corta o falla, **el corte queda pendiente para la primera visita del día siguiente**. No se reintenta en cada visita.
- La primera visita de un día con respaldo **espera el volcado** y el único worker queda ocupado. Por eso el volcado tendrá un tope de tiempo (sección 6).
- `estadisticas_bd` **ya no escribe**: el panel es la única vista que escribe por GET.
- El día del despliegue la fila de ese día suele existir ya (la creó una visita anterior al despliegue): ese día la mantención no corre sola. El día 0 se ejecuta a mano (sección 3).

## 3. Cómo se ejecuta a mano

Desde la raíz del repositorio (local) o desde una consola de PythonAnywhere:

```bash
python manage.py mantencion_diaria
python manage.py mantencion_diaria --forzar-respaldo
```

- Sin opciones hace lo mismo que la primera visita, **sin mirar la primera visita**: cada paso ya es idempotente (la fila del día, la purga que no encuentra nada, la marca del corte). Ejecutarla dos veces el mismo día no duplica nada.
- `--forzar-respaldo` genera un respaldo **aunque el corte ya esté cubierto**; las métricas y la purga siguen sus reglas. Es el respaldo manual del día 0 de un despliegue (RDA-021). Deja el mismo evento `respaldo_generado`.
- La salida resume cada paso con su tiempo, y al final el tiempo total y la CPU, por ejemplo:

```text
Mantención del día de Chile 04-12-2026:
  metricas: hecho (fila creada) en 0.04 s.
  purga: hecho (0 evento(s) eliminado(s)) en 0.01 s.
  respaldo: no corresponde hoy (el corte del 01-12-2026 ya tiene respaldo) en 0.00 s.
Tiempo total: 0.05 s. CPU: 0.03 s (con procesos hijos).
```

  (El ejemplo muestra el formato; no son mediciones.) En Windows dice `sin procesos hijos`: `resource` no existe y la CPU de `mysqldump` no se puede sumar; en PythonAnywhere (Linux) sí.
- Si un paso falla, imprime el resumen y termina con error (`Fallaron estos pasos: …`), sin el texto técnico. La traza está en `server.log`.

## 4. Qué queda en el registro

Todo va al registrador `pedidos.mantencion` (`server.log` en PythonAnywhere; sin tipos de evento nuevos). Por ejecución (formato de ejemplo: los tiempos y el nombre del archivo no son mediciones):

```text
mantencion_diaria: inicio (día de Chile 2026-12-04)
mantencion_diaria: paso metricas: hecho (fila creada) en 0.04 s
mantencion_diaria: paso purga: hecho (0 evento(s) eliminado(s)) en 0.01 s
mantencion_diaria: paso respaldo: hecho (respaldo_04-12-2026_09-15-02.sql (corte del 01-12-2026)) en 1.20 s
mantencion_diaria: fin; tiempo 1.26 s; CPU 0.03 s (con procesos hijos)
```

Para buscarlo: `grep "mantencion_diaria" server.log`. El **tiempo de la primera visita** es el que importa para el usuario (el worker está ocupado); la CPU no cuenta contra los 100 segundos diarios, que son de consolas y tareas, no de la web app. La CPU de la orden manual en consola **sí** los consume y por eso se mide con los procesos hijos.

El único dato durable es la fila de `HistorialBD` (un día sin fila = nadie abrió el panel ese día) y el evento `respaldo_generado` sin usuario (pantalla de registros, filtro por tipo). El hueco entre respaldos se verá en la pantalla de la 06-04; el aviso por correo es de la Épica 11.

## 5. Si un paso falla

Cada fallo deja una línea `nivel=ERROR registrador=pedidos.mantencion … mensaje="mantencion_diaria: falló el paso <paso>"` con la traza, y el usuario no ve nada técnico.

| Paso | Qué mirar | Qué hacer |
| :--- | :-------- | :-------- |
| `metricas` | La traza (suele ser la base) | Revisa que la base responde; la orden manual lo reintenta |
| `purga` | La traza; el borrado es atómico: no quedó nada a medias | Reintenta con la orden manual; si borró de más, `retroceso.md`, caso 3 |
| `respaldo` | La traza (`mysqldump` sin PATH, credenciales, disco lleno, volcado cortado por el tope) y `backups/` (no debe quedar un `.sql` parcial) | El corte sigue pendiente: se reintenta en la primera visita del día siguiente. Para no esperar, `python manage.py mantencion_diaria --forzar-respaldo` |

- Si un paso falla **todos los días**, solo se nota en `server.log` hasta que existan la pantalla de la 06-04 y el aviso de la 11-01. Revisa el registro de errores después de cada despliegue.
- Si el panel tarda de más el primer acceso del día, mira `tiempo` en la línea `fin`.
- Si el respaldo corre pero no aparece el evento, el archivo igual marca el corte (no se repetirá).

## 6. Pendientes de la medición (D3)

El volcado corre dentro de la petición. Antes de fijar su tope y el umbral aceptable de la primera visita hay que medirlo:

1. **Réplica (al menos 10 corridas):** `scripts/diagnostico/medir_volcado.py`, solo con la base `manzagrafica_replica`; los volcados van a una carpeta temporal y no tocan `backups/`. El resultado es un **piso** (la réplica es local, sin la red hacia PythonAnywhere).
2. **Producción, día 0:** `python manage.py mantencion_diaria --forzar-respaldo` en la consola; anota el tiempo de pared y la CPU de la línea final.
3. El desarrollador fija `TOPE_VOLCADO_SEGUNDOS` y `UMBRAL_PRIMERA_VISITA_SEGUNDOS` en `pedidos/mantencion.py` (hoy `None`: sin tope y sin aviso). Un tope muy bajo deja de respaldar sin que nadie lo note (la prueba de la iteración lo cubre en la fase 2).

El tope vale **solo para la mantención**; el botón de la pantalla de la base no lo usa.

## 7. Cuidado con el servidor de pruebas y los scripts

El panel dispara la mantención y, **cualquier día** sin respaldo posterior al último corte, ejecutaría `mysqldump` contra la base que esté configurada. Por eso:

- Las pruebas reemplazan el volcado (`pedidos/tests/__init__.py`) y `consultas_por_pagina.py` también.
- **No abras el panel en el servidor de pruebas (8001) ni en la réplica (8000) sin saber si `backups/` tiene un respaldo posterior al último corte**: generaría un archivo real y la rotación podría borrar respaldos reales. En el 8001, el agente no abre el panel.
