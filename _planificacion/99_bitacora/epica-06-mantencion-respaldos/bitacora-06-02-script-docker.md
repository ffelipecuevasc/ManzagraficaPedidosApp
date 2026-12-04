# Bitácora 06-02 · Script de medición del volcado por `docker exec`

- **Fecha:** 2026-12-04 (horas de Chile)
- **Agente:** Claude Code (Sonnet 5.5)
- **Estado final:** En revisión. **Cambio solo de `scripts/` y de pruebas: no cambia el código desplegado** (`v6.2-mantencion-diaria`) ni la iteración 06-02, que sigue `En revisión`. Sin commit, etiqueta, migraciones ni producción. **No se ejecutó `docker`, `mysql` ni `mysqldump`** (`AGENTS.md`, sección 6).
- **Origen de los datos:** **[consola]** = salida de un comando que corrió el agente en el PC de desarrollo; **[dicho]** = lo afirma el desarrollador; **[código]** = verificado leyendo el código.

## Resumen

`scripts/diagnostico/medir_volcado.py` fallaba en el PC del desarrollador con `FileNotFoundError [WinError 2]`: `generar_respaldo_mysql()` lanza `mysqldump` desde el `PATH` y ese equipo no lo tiene ni se instala (`replica-local.md`). Por decisión del desarrollador (2026-12-04), el script ahora **elige solo cómo volcar**: con `mysqldump` en el `PATH` sigue como antes, con `generar_respaldo_mysql()`; sin él y con `docker`, ejecuta `docker exec` contra el contenedor `manzagrafica-mysql`; sin ninguno, se niega y lo explica. El informe dice con claridad qué se midió. Las pruebas se escribieron antes y fallaron; después, la suite completa dio 689 pruebas `OK`.

## Dato de partida [dicho]

La medición manual que funcionó: `docker exec manzagrafica-mysql sh -c "exec mysqldump -uroot -p$MYSQL_ROOT_PASSWORD --no-tablespaces --set-gtid-purged=OFF manzagrafica_replica"`, con la salida a `NUL` y cronometrada con `Measure-Command`: 15 corridas, de 0,281 a 0,371 s, volcado de 1.627.123 bytes. El script adaptado replica ese comando.

## Qué cambió y por qué

| Pieza | Qué hace | Por qué así |
| :---- | :------- | :---------- |
| `elegir_volcado()` | `shutil.which('mysqldump')` → `generar_respaldo_mysql`; si no, `shutil.which('docker')` → `volcar_con_docker`; si no, `ErrorDeMedicion` con un mensaje que nombra los dos | Con `mysqldump` el comportamiento no cambia; el `docker exec` es solo el camino de respaldo. Se decide **antes** de crear la carpeta temporal: sin método, no se hace nada |
| `volcar_con_docker(prefijo)` | Misma firma que `generar_respaldo_mysql`: `subprocess.run(['docker', 'exec', 'manzagrafica-mysql', 'sh', '-c', COMANDO], stdout=<archivo>, …)` y devuelve la ruta | `medir()` no se enteró del cambio: sigue llamando `generar(prefijo=…)` |
| `COMANDO_EN_CONTENEDOR` | `exec mysqldump -uroot -p"$MYSQL_ROOT_PASSWORD" --no-tablespaces --set-gtid-purged=OFF manzagrafica_replica` | Es el comando de `replica-local.md`. La base va fija (`BASE_REPLICA`), **nunca** la del entorno: aunque algo fallara en la negativa, el volcado no apunta a otra base |
| Contraseña | La expande `sh` **dentro del contenedor** (`$MYSQL_ROOT_PASSWORD`). El script no la lee, no está en los argumentos del equipo, no va a ningún archivo ni se imprime | Con la lista de argumentos de `subprocess` no hay shell en el equipo que expanda la variable. La prueba lo fija con una contraseña de prueba en `settings` que no debe aparecer en nada |
| Archivos | `BASE_DIR` apunta a una carpeta temporal solo en este proceso; el `.sql` va a `<temporal>/backups/` y la carpeta se borra al terminar | Igual que antes: nada queda en `backups/` y la rotación no toca los respaldos reales |
| Errores | `CalledProcessError` → se borra el parcial y se explica con la **primera línea útil** de la salida de error (se salta el aviso «Using a password on the command line» de `mysqldump`, que no dice nada) más «¿Está encendido el contenedor `manzagrafica-mysql` (`docker compose up -d`)?». `OSError` (`docker` desapareció) → igual, sin parcial | Que el desarrollador sepa qué falló sin leer una traza, y que el aviso inútil de `mysqldump` no tape el error real |
| Informe | Línea «Método:» con el texto de cada método | Ver abajo |

**Lo que dice el informe** (una línea «Método» y una de «piso», ya no el texto fijo `generar_respaldo_mysql(prefijo='medicion')`):

- Con `docker`: «`docker exec` contra el contenedor `manzagrafica-mysql` (incluye su costo, unas décimas de segundo; no pasa por `generar_respaldo_mysql()`: mide el volcado, no esa función)».
- Con `mysqldump`: «`generar_respaldo_mysql()` (la misma función de la mantención y del botón web), con el `mysqldump` del PATH».
- En los dos: «Es un piso, no la cifra de producción: la réplica es local, sin la red hacia PythonAnywhere».

Por qué la distinción importa: el `docker exec` agrega su propio costo (unas décimas de segundo) y **no ejerce** el código de `generar_respaldo_mysql()` (el archivo de opciones, la rotación). Mide el volcado, no la función que usa la mantención. Quien lea una cifra tiene que saber de cuál de las dos viene.

## Pruebas

| Momento | Resultado [consola] |
| :------ | :------------------ |
| Línea base | **671 pruebas, `OK`** (fase 2, dicho por el desarrollador y por el agente) |
| Pruebas nuevas antes del cambio (regla 15) | `test_script_medir_volcado.py`: 26 pruebas, **16 errores** (las nuevas, `AttributeError: module 'medir_volcado' has no attribute 'shutil'` y `'subprocess'`; no existían `elegir_volcado`, `volcar_con_docker` ni las constantes) y las 10 anteriores en verde |
| Después | `test_script_medir_volcado.py` y `test_script_consultas.py`: 39 pruebas, `OK` |
| **Suite completa después** | `python manage.py test pedidos` → **689 pruebas, `OK`, 844 s.** 689 = 671 + 18 |
| `check` / `makemigrations --check --dry-run` | Sin problemas / «No changes detected» |

Las 18 nuevas (todas en `pedidos/tests/test_script_medir_volcado.py`; **reemplazan `subprocess` y `shutil.which`: ninguna ejecuta `docker`, `mysql` ni `mysqldump`**):

- **`ElegirMetodoTests` (5):** con `mysqldump` usa `generar_respaldo_mysql`; con los dos prefiere `mysqldump`; sin él y con `docker` usa `docker exec`; sin ninguno explica que falta y nombra ambos; elegir no ejecuta nada.
- **`VolcadoPorDockerTests` (7):** el `docker exec` contra `manzagrafica-mysql` con `sh -c` y las opciones y la base correctas; la contraseña se lee dentro del contenedor y no viaja ni se imprime (ni en los argumentos, ni en las opciones, ni en la ruta; sin `shell=True`); el volcado va a la carpeta temporal y no a `backups/`; si `docker` falla borra el parcial y explica sin la contraseña; el aviso de contraseña de `mysqldump` no tapa el error real; si `docker` desaparece del equipo lo explica y no deja parcial; sugerencia de encender el contenedor.
- **`EjecutarPorDockerTests` (6):** sin `mysqldump` mide por `docker exec` y el informe lo dice (`incluye su costo, unas décimas de segundo`, `piso`); aclara que no pasa por `generar_respaldo_mysql()`; con `mysqldump` el informe dice `generar_respaldo_mysql()` y no menciona `docker exec`; los archivos quedan en la carpeta temporal que se borra y `BASE_DIR` se restaura; no imprime la contraseña ni rutas; sin ninguno de los dos no corre nada.
- Siguen en verde las **negativas de seguridad existentes** (solo la base `manzagrafica_replica`, nunca otra, ni un servidor no local) y las de la carpeta temporal.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `scripts/diagnostico/medir_volcado.py` | `elegir_volcado`, `volcar_con_docker`, `primera_linea_util`, constantes del contenedor y del comando; `ejecutar(…, metodo=None)` y el informe con la línea «Método»; docstring y mensaje de error actualizados |
| `pedidos/tests/test_script_medir_volcado.py` | 18 pruebas nuevas |
| `docs/operacion/mantencion-diaria.md` | Sección 6: cómo se mide el volcado (los tres casos, lo que cada uno incluye y que son pisos) |
| `_planificacion/00_producto/registro-pendientes.md` | Cierra la propuesta abierta; fila en el historial |
| Esta bitácora | Nueva |

**No se tocaron:** el código de la aplicación (`pedidos/*.py` salvo las pruebas), `generar_respaldo_mysql`, `consultas_por_pagina.py`, la rotación, `purgar_registros.py`, `settings.py`, `compose.yaml` ni la iteración 06-02. El código desplegado en producción (`v6.2-mantencion-diaria`) no cambia.

## Migraciones

- **Ninguna.** `makemigrations --check --dry-run`: «No changes detected» [consola].

## Lo que no se pudo verificar

- **El script adaptado no se ha ejecutado contra Docker.** El agente no ejecuta `docker`; las pruebas reemplazan `subprocess.run` y verifican el comando, no el resultado real. **La primera corrida la hace el desarrollador** (`python scripts/diagnostico/medir_volcado.py --corridas 15`, con `DB_NAME=manzagrafica_replica`): sus cifras deberían caer en el rango de la medición a mano (0,281 a 0,371 s), más unas décimas de segundo si el costo del script difiere.
- **El paso de comillas por Windows** al `docker exec` no está probado: `subprocess` con lista de argumentos escapa las comillas dobles del comando (`-p"$MYSQL_ROOT_PASSWORD"`) con las reglas de Windows y el cliente de Docker las debería restaurar [inferido]. Si el primer intento falla con un error del propio `mysqldump` o de `sh`, es lo primero que hay que mirar, y el mensaje lo muestra (primera línea útil de la salida de error).
- **Dependencia:** si el contenedor tuviera otro nombre que `manzagrafica-mysql` (el `container_name` de `compose.yaml`), el script falla con «No such container» y la sugerencia de `docker compose up -d`.

## Criterios de aceptación

- [x] Pruebas escritas antes y fallando (16 errores de las nuevas; las 10 anteriores en verde).
- [x] Sin `mysqldump` en el `PATH` y con `docker`: usa `docker exec` contra `manzagrafica-mysql`; con `mysqldump`: sigue con `generar_respaldo_mysql()` (probado con `subprocess` y `shutil.which` reemplazados).
- [x] Negativas de seguridad intactas: solo la réplica, nunca producción, carpeta temporal, nada en `backups/`.
- [x] La contraseña no se lee, no viaja ni se imprime (probado).
- [x] El informe dice qué se midió y que ambos son pisos (probado).
- [x] Suite completa, `check` y `makemigrations --check --dry-run` en verde.
- [ ] **Falta (desarrollador):** la primera corrida real contra Docker.

## Decisiones tomadas

- **`mysqldump` manda si está en el `PATH`** (comportamiento anterior intacto); `docker exec` es el respaldo. Así un equipo con el cliente instalado sigue midiendo la función real.
- **La base va fija a `manzagrafica_replica`** en el comando del contenedor y no se toma del entorno.
- **Se escribe a un archivo temporal** (no a `NUL`): así se mide también la escritura y el tamaño, como en el método con `mysqldump`. La medición a mano iba a `NUL`: las diferencias son décimas de segundo.

## Pendientes y riesgos

- La primera corrida real y la comprobación de las comillas (arriba).
- La iteración 06-02 (`iteracion-06-02-…md`, sección D3) todavía dice, en su hallazgo del 2026-12-04, que el script «no se modificó»: era cierto cuando se escribió. Su línea de estado también está desactualizada respecto del registro. No se tocaron en este cambio (fuera de alcance); el registro prevalece. Conviene alinearlas.

## Commit sugerido

`Épica 6 - Iteración 06-02: adapta medir_volcado.py para medir por docker exec si no hay mysqldump, con pruebas y docs; solo scripts y pruebas, no cambia el código desplegado`
