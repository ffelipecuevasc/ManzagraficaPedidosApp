# Mantención diaria

Qué hace la aplicación sola cada día de Chile, cómo se dispara, cómo se ejecuta a mano y qué mirar si un paso falla. La decisión que lo sustenta es la RDA-026 (excepción a las reglas 5 y 8.10 de `AGENTS.md`); el diseño, la iteración 06-02 (`_planificacion/10_epicas/epica-06-mantencion-respaldos/`).

> **Estado (2026-12-05):** **desplegado como `v6.2-mantencion-diaria`** (un solo `Starting uWSGI` el 2026-12-04 a las 15:24:54) y **comprobado**: la primera visita automática real (2026-12-05) dejó la fila de `HistorialBD` del día, **146 filas** (`evidencia-06-02.md`, sección 5). Tope del volcado **15 s** y umbral de la primera visita **5 s** (sección 6). **La prueba de que la mantención corrió es la fila de la base, no los logs** (sección 4).
>
> **Actualización (2026-12-06):** la 06-04 (`v6.4-modulo-bd`, ~~propuesta; **hecha en local, pendiente de desplegar**~~ **desplegada el 2026-12-06**) muestra esa fila **en la pantalla «Estadísticas BD»**, sin consola ni logs (sección 9). ~~Mientras no esté desplegada, rige la consola de la sección 4.~~ La consola de la sección 4 sigue sirviendo para contrastar lo que muestra la pantalla. ~~**Aún no se vio una mantención automática de un día 1 o 15 con la pantalla** (queda para el 2026-12-15).~~ **(Actualizado el 2026-12-15)** La primera mantención automática de un día 15 **ya se vio** con la pantalla [dicho por el desarrollador; capturas y consola]: empezó a las 10:12:55 (Chile), duró **3,45 s** (bajo el umbral de 5 s, sin `WARNING`) y dejó `respaldo_15-12-2026_10-12-56.sql` con origen «Mantención diaria» y el evento con `usuario_id` `None`. **No se midió el tiempo de la petición del panel** (pestaña Red). Desde `v6.3-gestion-disco` (2026-12-05) la rotación es en dos cajones.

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
- ~~La rotación (5 respaldos por cantidad) no toca la marca… cada respaldo automático empuja fuera uno de los 5, también uno manual reciente (R3, hasta que la 06-03 rediseñe la rotación por antigüedad)~~ **Desde la 06-03 (RDA-027)** la rotación es en **dos cajones**: los 5 más recientes y, por cada corte (día 1 y 15) de los últimos 90 días, el primer respaldo con fecha igual o posterior. No toca la marca: el respaldo más reciente está siempre en el cajón 1. **R3 queda resuelto para los cortes:** el primer respaldo de cada corte ya no se pierde por los respaldos que vengan después. Los clics repetidos siguen empujando el cajón 1. ~~Hasta que `v6.3` esté desplegada, sigue valiendo la rotación vieja.~~ `v6.3-gestion-disco` está desplegada (2026-12-05): descarga y verifica en tu equipo los respaldos que quieras conservar (`respaldo.md`).
- **Esta orden no mide el disco.** Eso lo hace `python manage.py medir_disco` (solo lectura; sección 8). La mantención solo rota al generar un respaldo.

## 2. Cómo se dispara

- **El panel** (`GET /`, `dashboard`) llama a `mantencion_si_corresponde()`. Si **no hay fila de `HistorialBD` del día de Chile**, es la primera visita: ejecuta los tres pasos. Desde la segunda visita solo cuesta una consulta de lectura (la misma del chequeo de antes) y no escribe nada.
- **Un solo intento de respaldo por día de Chile.** Como el respaldo corre en la primera visita, si el volcado se corta o falla, **el corte queda pendiente para la primera visita del día siguiente**. No se reintenta en cada visita.
- La primera visita de un día con respaldo **espera el volcado** y el único worker queda ocupado. Por eso el volcado tiene un **tope de 15 s** (sección 6): si lo pasa, se corta, no deja un `.sql` parcial y el corte queda pendiente para el día siguiente.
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
- Si un paso falla, imprime el resumen y termina con error (`Fallaron estos pasos: …`), sin el texto técnico. La traza sale **en la propia consola, por la salida de error**, no en `server.log` (ver la sección 4).

## 4. Qué queda en el registro

Todo va al registrador `pedidos.mantencion`, que escribe por la **salida de error del proceso** (sin tipos de evento nuevos). **Dónde queda depende de quién ejecuta:**

| Quién ejecuta | Dónde queda el registro |
| :------------ | :---------------------- |
| La **primera visita** al panel (web app) | `server.log` de PythonAnywhere |
| La **orden manual** en una consola | **La propia consola** (la salida de error), **no `server.log`**. Medido el 2026-12-04: tras la corrida de las 15:30, `server.log` no tenía líneas nuevas. Si quieres conservar el registro de una corrida manual, **pega lo que imprime la consola** |
| Una visita con la fila del día ya existente | **Nada**: no es primera visita, no se ejecuta ni se registra |

Por ejecución (formato de ejemplo: los tiempos y el nombre del archivo no son mediciones):

```text
mantencion_diaria: inicio (día de Chile 2026-12-04)
mantencion_diaria: paso metricas: hecho (fila creada) en 0.04 s
mantencion_diaria: paso purga: hecho (0 evento(s) eliminado(s)) en 0.01 s
mantencion_diaria: paso respaldo: hecho (respaldo_04-12-2026_09-15-02.sql (corte del 01-12-2026)) en 1.20 s
mantencion_diaria: fin; tiempo 1.26 s; CPU 0.03 s (con procesos hijos)
```

Dos líneas `nivel=WARNING` son esperables y **no son errores de programa** (sin traza):

```text
mantencion_diaria: el volcado pasó el tope de 15 s y se cortó; el corte del 01-12-2026 queda pendiente para la primera visita del día siguiente
mantencion_diaria: la visita tardó 6.40 s y pasó el umbral de 5.00 s
```

(Formato de ejemplo; las cifras no son mediciones.) La primera es el tope: el paso `respaldo` queda `fallido`, no se escribió ningún archivo ni evento y se reintenta **una vez por día**. La segunda es el umbral: solo avisa, no corta nada; mide la mantención de esa visita (métricas, purga y volcado), no el resto de la página.

### Cómo comprobar que la mantención corrió: la fila de la base

**La prueba es la fila de `HistorialBD` del día de Chile y su hora**, no los logs. La crea el paso `metricas` y nada más en la aplicación (`pedidos/mantencion.py`); desde el 2026-12-05 es el criterio de la RDA-026 (actualización de esa fecha).

**[PA · Bash]** (con el `venv` activo, en el proyecto). Ambos solo leen:

```bash
python manage.py limpiar_historial_bd
python manage.py shell -c "from django.utils import timezone; from pedidos.models import HistorialBD; [print(timezone.localtime(f)) for f in HistorialBD.objects.order_by('-fecha_registro').values_list('fecha_registro', flat=True)[:3]]"
```

- La primera orden, en modo ensayo, **solo cuenta** (no borra): `filas`, días de Chile y sobrantes. Se espera **una fila por día de Chile y 0 sobrantes**; un día sin fila significa que nadie abrió el panel ese día (o que el paso `metricas` falló: en ese caso debería haber un `ERROR` en el log de ese día, si el log lo muestra).
- La segunda imprime la **hora, en Chile**, de las tres últimas filas. La hora de la fila de hoy es la de la primera visita. (Esta segunda línea no la ensayó el agente: usa solo la API de Django y no muestra datos de clientes.)
- **Qué prueba y qué no.** La fila prueba que la mantención se ejecutó en esa visita y que la segunda visita no la repitió (no hay una segunda fila). **No prueba** cuánto tardó ni que la purga y el chequeo del respaldo hayan corrido: esos dos no dejan huella visible cuando no hay nada que hacer (sin eventos purgables, corte ya cubierto). Un respaldo sí queda como archivo en `backups/` y como evento `respaldo_generado`.
- **Medido el 2026-12-05:** 146 filas en 146 días, 0 sobrantes; la fila de ese día se creó a las 13:17:24 de Chile [consola del desarrollador].

### Los logs son complementarios

Los logs de PythonAnywhere **no son una prueba fiable**: el 2026-12-05 no mostraron ninguna línea de `mantencion_diaria` aunque la fila de la base prueba que corrió, y un control con el respaldo del botón del 2026-12-04 (existe el archivo, pero su petición y el mensaje de la rotación no aparecen en `server.log`, `error.log` ni `access.log`) muestra que son incompletos o van atrasados [inferido]. Úsalos para **diagnosticar** cuando estén (el tiempo y la CPU de la visita, los `WARNING` y la traza de un fallo), **nunca** para concluir que algo no ocurrió.

Para buscar las visitas al panel: `grep "mantencion_diaria" server.log` (solo encuentra la **primera visita** de cada día, nunca la orden manual, y **puede no encontrar nada aunque la mantención haya corrido**). El **tiempo de la primera visita** es el que importa para el usuario (el worker está ocupado); la CPU no cuenta contra los 100 segundos diarios, que son de consolas y tareas, no de la web app. La CPU de la orden manual en consola **sí** los consume y por eso se mide con los procesos hijos.

El único dato durable es la fila de `HistorialBD` (un día sin fila = nadie abrió el panel ese día) y el evento `respaldo_generado` sin usuario (pantalla de registros, filtro por tipo). ~~El hueco entre respaldos se verá en la pantalla de la 06-04~~ **Desde `v6.4` (desplegada el 2026-12-06) el hueco entre respaldos y los días sin fila se ven en «Estadísticas BD»** (sección 9); el aviso por correo es de la Épica 11.

## 5. Si un paso falla

Cada fallo deja una línea `nivel=ERROR registrador=pedidos.mantencion … mensaje="mantencion_diaria: falló el paso <paso>"` con la traza, y el usuario no ve nada técnico. Si falló en una **visita**, está en `server.log`; si falló en la **orden manual**, salió por la consola (sección 4).

| Paso | Qué mirar | Qué hacer |
| :--- | :-------- | :-------- |
| `metricas` | La traza (suele ser la base) | Revisa que la base responde; la orden manual lo reintenta |
| `purga` | La traza; el borrado es atómico: no quedó nada a medias | Reintenta con la orden manual; si borró de más, `retroceso.md`, caso 3 |
| `respaldo` | La traza (`mysqldump` sin PATH, credenciales, disco lleno) y `backups/` (no debe quedar un `.sql` parcial). Un volcado cortado por el tope no deja traza: deja el `WARNING` de la sección 4 | El corte sigue pendiente: se reintenta en la primera visita del día siguiente. Para no esperar, `python manage.py mantencion_diaria --forzar-respaldo` (también con tope de 15 s). **Si el tope corta varios días seguidos**, el volcado creció o la red hacia la base se volvió lenta: mide de nuevo (sección 6) y sube el tope en `pedidos/mantencion.py` |

- Si un paso falla **todos los días**, solo se nota en `server.log` (cuando el log lo muestra: ver «Los logs son complementarios») hasta que existan la pantalla de la 06-04 (desplegada el 2026-12-06; muestra la fila del día, no que cada paso terminara bien) y el aviso de la 11-01. Revisa el registro de errores después de cada despliegue.
- Si el panel tarda de más el primer acceso del día, mira `tiempo` en la línea `fin`.
- Si el respaldo corre pero no aparece el evento, el archivo igual marca el corte (no se repetirá).

## 6. Tope del volcado y umbral de la primera visita (D3)

El volcado corre dentro de la petición y retiene al único worker. El desarrollador fijó el 2026-12-04, en `pedidos/mantencion.py`, después de medir:

| Constante | Valor | Qué hace |
| :-------- | ----: | :------- |
| `TOPE_VOLCADO_SEGUNDOS` | **15 s** | Corta `mysqldump`, borra el `.sql` parcial y deja el corte pendiente para el día siguiente |
| `UMBRAL_PRIMERA_VISITA_SEGUNDOS` | **5 s** | Deja un `WARNING` si la mantención de la primera visita dura más. No corta nada |

**Mediciones en que se apoyan** (dichas por el desarrollador, [consola]):

| Dónde | Resultado |
| :---- | :-------- |
| Réplica local, 15 corridas con `docker exec` | De 0,281 a 0,371 s, promedio 0,302 s; la primera (caché fría), 0,371 s; volcado de 1.627.123 bytes. **Es un piso:** MySQL corre en la misma máquina, sin la red hacia PythonAnywhere |
| Producción, una corrida con `v6.1` (`generar_respaldo_mysql()`, 2026-12-04, 12:21 de Chile) | 2,359 s |
| Producción, día 0 de `v6.2`: `mantencion_diaria --forzar-respaldo` (2026-12-04, 15:30) | Paso `respaldo` 2,49 s; purga 0,13 s; total 2,86 s; CPU 0,07 s; volcado de 1.634.952 bytes (dicho, [consola]) |
| Referencias de noviembre (camino web) | 0,861 s y 1,994 s |

Con **dos datos de producción** (2,359 s y 2,49 s), el margen del tope es amplio a propósito (unas 6 veces esas corridas): corta un volcado trabado, no uno lento. Un tope muy bajo dejaría de respaldar sin que nadie lo note. Revísalos si el volcado crece (hoy, 1,6 MB) o si el `tiempo` de la línea `fin` se acerca al umbral. El dato del **día 0 de la 06-02** (`python manage.py mantencion_diaria --forzar-respaldo`, 2,49 s el paso del respaldo, 2,86 s en total y 0,07 s de CPU) está en la evidencia y es del mismo orden que la corrida anterior; los valores los ajusta el desarrollador si hace falta.

El tope vale **solo para la mantención** (y la orden manual, que es la misma lógica); el botón de la pantalla de la base no lo usa.

**Cómo se mide el volcado en la réplica.** Con `scripts/diagnostico/medir_volcado.py`, desde la raíz del repositorio, con el `.venv` activo y Docker encendido (lo ejecuta el desarrollador):

```powershell
$env:DB_NAME = "manzagrafica_replica"
python scripts/diagnostico/medir_volcado.py --corridas 15
Remove-Item Env:DB_NAME
```

El script **elige solo cómo volcar y lo dice en el informe** (línea «Método»):

| Si hay… | Método | Qué mide |
| :------ | :----- | :------- |
| `mysqldump` en el `PATH` | `generar_respaldo_mysql()` | La misma función de la mantención y del botón web |
| No hay `mysqldump`, pero sí `docker` (el PC del desarrollador, `replica-local.md`) | `docker exec` contra el contenedor `manzagrafica-mysql` | El volcado dentro del contenedor, con la contraseña leída **dentro** del contenedor (`$MYSQL_ROOT_PASSWORD`, como en `replica-local.md`): el script ni la lee ni la imprime. **Incluye el costo del propio `docker exec`** (unas décimas de segundo) y **no pasa por `generar_respaldo_mysql()`**: mide el volcado, no esa función |
| Ninguno de los dos | Se niega y lo explica | — |

- Los **dos son un piso, no la cifra de producción** (MySQL local, sin la red hacia PythonAnywhere). El dato de producción es el de la orden manual en la consola.
- En ambos, los volcados van a una carpeta temporal que se borra: **nada queda en `backups/`** y la rotación no toca los respaldos. Solo corre con la base `manzagrafica_replica`; con cualquier otra se niega.
- El método `docker exec` replica la medición a mano que se hizo el 2026-12-04 (15 corridas, de 0,281 a 0,371 s). **El script adaptado todavía no se ha ejecutado contra Docker** (el agente no ejecuta `docker`, `mysql` ni `mysqldump`): la primera corrida real la hace el desarrollador, y sus cifras deberían caer en el mismo rango.

## 7. Cuidado con el servidor de pruebas y los scripts

El panel dispara la mantención y, **cualquier día** sin respaldo posterior al último corte, ejecutaría `mysqldump` contra la base que esté configurada. Por eso:

- Las pruebas reemplazan el volcado (`pedidos/tests/__init__.py`) y `consultas_por_pagina.py` también.
- **No abras el panel en el servidor de pruebas (8001) ni en la réplica (8000) sin saber si `backups/` tiene un respaldo posterior al último corte**: generaría un archivo real y la rotación podría borrar respaldos reales. En el 8001, el agente no abre el panel.

## 8. Medir el disco: `medir_disco` (iteración 06-03, RDA-027)

```powershell
python manage.py medir_disco
```

**Solo lee** nombres y tamaños: no abre ningún archivo, no escribe en el disco ni en la base, no deja eventos ni líneas de registro, y **no borra nada** (aunque muestre qué borraría la rotación). **No corre en la mantención diaria**: la corres tú cuando quieras ver cómo está el disco; ~~la pantalla de la base (06-04) la mostrará~~ desde `v6.4` la pantalla «Estadísticas BD» muestra la misma medición (sección 9).

Qué muestra:

- `backups/`, `media/` y `media/referencias/` (esta última está **dentro** de `media/`: no se suma dos veces) con su tamaño en **MiB** (1 MiB = 1.048.576 bytes) y también en MB de 1.000.000 bytes, solo como referencia. **El panel de PythonAnywhere rotula «MB» pero cuenta en MiB** (medido el 2026-12-05: `du -sk ~` dio 211.020 KiB = 206,07 MiB y el panel marcó 206,1).
- «registros: no se miden»: los de PythonAnywhere están en `/var/log`, fuera de tu carpeta, y **no cuentan** contra la cuota (V2, medido el 2026-12-05: 800 KiB fuera del panel).
- **Es un piso**: no incluye el código, el entorno ni la caché; de eso se encarga la base fija (abajo). **La base MySQL no cuenta contra la cuota** (V1, medido el 2026-12-05: el panel coincide con `du` del directorio personal más `/tmp`, sin sumarle la base de 2,48 MB). El «tamaño de la base» va aparte, solo informativo.
- **La base fija y el nivel.** El porcentaje de la cuota (512 MiB) se calcula sobre lo medido **más una base fija** (`BASE_FIJA_BYTES` en `pedidos/disco.py`: lo que usa la cuenta y la orden no recorre). Con ella, el nivel es **amarillo desde el 70 %** y **rojo desde el 85 %**. Si la constante valiera `None`, la orden no calcularía el nivel y lo diría: un «normal» sería falso. **Con la medición incompleta tampoco hay nivel.**
- **Reparto de `backups/`** (vista previa de la rotación): cuántos respaldos hay en el cajón 1 y en el cajón 2, cuáles se borrarían en el próximo respaldo y cuántos archivos están fuera de la rotación.
- **«Medición INCOMPLETA»** si el recorrido pasó el tope de tiempo (`TOPE_MEDICION_SEGUNDOS`, 2,0 s) o no pudo leer una carpeta: las cifras son entonces aún más bajas que lo real y no se declara nivel.
- **Tiempo de la medición.**

Qué hacer con el resultado: **rojo** es cierto (el disco está cerca de llenarse); **normal** no garantiza que haya espacio, porque la medición es un piso. `media/referencias/` solo se mide: nada lo borra, lo comprime ni lo limita.

### De dónde salen las dos constantes (fase 2, 2026-12-05)

Todo en producción con `v6.2`, consola del desarrollador, a las 20:24 UTC:

| Dato | Valor | Origen |
| :--- | ----: | :----- |
| `backups/` | 8.170.235 B | `find`/`du` de bytes aparentes: 5 respaldos y un `.gitkeep` de 0 B |
| `media/` | 2.741.807 B | 10 archivos; incluye `media/referencias/` (728.847 B, 2 archivos) |
| Total medido | 10.912.042 B | suma de las dos filas anteriores |
| `du -sk ~` | 211.020 KiB = 216.084.480 B | bloques de disco del directorio personal |
| Panel de PythonAnywhere | 206,1 «MB» de 512,0 (40 %) | 216.084.480 B = 206,07 MiB: el panel cuenta en MiB |
| **Base fija** | **205.172.438 B** (195,7 MiB) | 216.084.480 − 10.912.042 |
| Tope de tiempo | 2,0 s | dicho por el desarrollador; la réplica midió 0,155 s en frío y 0,012 a 0,014 s en caliente (11 corridas) |

- **Recalibrar la base fija en cada despliegue.** Compara el uso del panel con *base fija + total medido* (en MiB). Si difieren en **más de 2 MiB**, calcula una base nueva (panel en bytes − total medido en la línea «Exacto») y cámbiala en `pedidos/disco.py`. La base fija cambia cuando cambian el código, las dependencias o la caché (`~/.cache` pesaba 32 MiB).
- **Bytes aparentes frente a bloques.** `du` y el panel cuentan bloques; la orden suma bytes aparentes. Subestima unos 2 KiB por cada archivo chico de `media/` [inferido de bloques de 4 KiB; no medido]. La base fija absorbe la diferencia de hoy, no la de los archivos nuevos: con muchas imágenes nuevas, recalibra antes.
- **El nivel es solo referencial fuera de producción.** La base fija es la de producción: en la réplica o en tu máquina el porcentaje y el nivel no describen ningún disco real. Las cifras de `backups/` y `media/` locales sí son las de esa carpeta.
- ~~**Pendiente:** el tiempo de `medir_disco` en producción no se cronometró (solo `find` y `du`); queda para el día 0 del despliegue.~~ **Medido el día 0 de la 06-03 (2026-12-05):** 11 corridas en producción, de 0,047 a 0,363 s, todas completas [consola del desarrollador, `evidencia-06-03.md`, C]. **El tiempo de la petición completa de la pantalla** (que mide el disco al abrirla) **aún no se midió**: es el paso 3 del día 0 de la 06-04.

## 9. Leer la mantención en la pantalla «Estadísticas BD» (iteración 06-04, desplegada el 2026-12-06)

La pantalla `/base_datos/estadisticas_bd/` (solo superusuario) muestra, **sin logs ni consola**, lo que la mantención deja. **Solo lee:** no escribe en la base ni en el disco, y **no ejecuta la mantención** (la ejecuta el panel, no esta pantalla). Qué mirar y cómo leerlo:

| Sección | Qué dice | Cómo se lee |
| :------ | :------- | :---------- |
| **Última mantención** | La fecha y hora (de Chile) de la **fila más reciente de `HistorialBD`**, cuántos días atrás, y «Días sin fila en los últimos 30 días (sin contar hoy)» | La fila es la prueba de que la mantención **empezó** (el paso `metricas` es el primero): **no prueba** que la purga y el respaldo terminaran bien. **Un día sin fila significa que nadie abrió el panel ese día; no es un fallo** y no lleva color de alerta (D5 = A de la 06-02). Los días anteriores a la primera fila no cuentan. |
| **Último respaldo** | La fecha y hora **del nombre** del `respaldo_…` reconocido, no vacío, más reciente, con su antigüedad, y la línea «Corte vigente: dd-mm-aaaa · con respaldo / sin respaldo» | No cuentan `emergencia_…`, los vacíos ni los nombres ajenos. **Alerta si pasaron más de 16 días.** Entre el 15 y el día 1 siguiente hay 17 días en los meses de 31 días: **la mañana del día 1, antes de la primera visita al panel, la alerta puede salir encendida sin que nada haya fallado**; la línea del corte lo aclara («sin respaldo (se pone al día en la próxima visita al panel)»). La pantalla **no valida el contenido** del volcado: usa `scripts/verificar_respaldo.py`. |
| **Uso del disco** | La medición de `medir_disco` (una vez, sin recalcular nada): porcentaje de los 512 MiB, nivel con texto e ícono, desglose, «Medido en X s» | **El nivel solo vale en producción** (la base fija es la de producción; fuera de ella, la pantalla lo avisa). Con la medición incompleta no declara nivel (sección 8). |
| **Tamaño de la base, filas por tabla y gráfico mensual** | El tamaño de la última fila de `HistorialBD`, las cuatro tablas de esa fila (pedidos, clientes, cotizaciones y productos) y el último registro de cada mes de Chile, en **MiB** | **No se cuentan en vivo:** son las cifras de la última mantención. El crecimiento mensual es el de la **base**; el disco no tiene historial (D2 de la 06-03). |

- **Cómo comprobar que la mantención corrió un día 1 o 15** (~~la primera visita automática del 2026-12-15 [inferido por calendario]~~ **hecho el 2026-12-15**, ver el estado de arriba; sirve para cualquier día 1 o 15): abre el panel una vez, y después «Estadísticas BD» y «Respaldar BD». Debes ver la hora de la visita en «Última mantención», «Corte vigente: … con respaldo» y un respaldo nuevo con origen **«Mantención diaria»**. Sin consola y sin logs.
- **Origen «Mantención diaria»** incluye también la orden manual `mantencion_diaria` y `--forzar-respaldo`: el evento `respaldo_generado` no los distingue. Un respaldo de un usuario que se borró después también se lee «Mantención diaria» (el usuario del evento queda nulo). Un evento purgado (365 días) o perdido da «Sin registro de origen».
- **La purga no tiene señal en pantalla:** si falla, solo se vería en `server.log` (propuesta en el registro, sin iteración).
- **Tiempo de la petición.** La medición del disco ocurre dentro de la petición de la pantalla (excepción de la RDA-028 a la regla 8.10). ~~**El umbral de tiempo lo fija el desarrollador el día 0** tras cinco aperturas (`PENDIENTE_DESARROLLADOR`)~~ **El umbral quedó fijado en 1,0 s el 2026-12-06** [dicho por el desarrollador] tras cinco aperturas (287 a 686 ms la petición completa; «Medido en» de 0,004 a 0,013 s); si la medición lo pasa, rige la escalera de la iteración 06-04.
