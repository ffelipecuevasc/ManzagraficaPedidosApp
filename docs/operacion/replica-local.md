# Réplica local de producción

Cómo levantar el MySQL local, restaurar en él un respaldo verificado de producción, comprobar que se comporta igual que producción y refrescarlo cuando los datos queden viejos.

- **Creado en:** iteración 00-03 (2026-10-21).
- **Lo ejecuta:** el desarrollador. Los agentes no ejecutan `docker`, `mysql` ni `mysqldump`, y no leen volcados.
- **Comandos:** PowerShell 7 (`pwsh`) en Windows 10, desde la raíz del repositorio. Windows PowerShell 5 pasa mal las comillas a `docker`: no lo uses para estos comandos.

> **Advertencia: la réplica contiene datos personales reales.** Trae nombres, teléfonos y montos de clientes, las sesiones de `django_session` y **los hashes de contraseña de los usuarios de producción** (`auth_user`). Por eso:
>
> - **La unidad cifrada es obligatoria.** La réplica vive en el volumen de Docker, cuyo disco virtual (`ext4.vhdx`) está en D:, igual que el repositorio y la carpeta de respaldos. D: debe tener BitLocker con «Protección activada» y el 100 % cifrado, y el disco de Docker tiene que estar en D: (sección 2). Sin esas dos confirmaciones no se restauran datos reales.
> - No exportes, copies ni compartas la réplica, y no le saques capturas con datos de clientes.
> - No dejes el puerto de MySQL abierto a la red: el compose lo publica solo en `127.0.0.1`.

> **Nunca ejecutes `docker volume rm mysql_data` ni `docker compose down -v`.** Borran el volumen con todas las bases locales: `manzagrafica_local` (tus datos de desarrollo) y la réplica. Para detener el contenedor usa `docker compose stop` o `docker compose down` **sin** `-v`.

## 1. Qué hay en el contenedor

| Elemento | Valor |
| :------- | :---- |
| Archivo | `compose.yaml` en la raíz |
| Servicio · contenedor | `db` · `manzagrafica-mysql` |
| Imagen | `mysql:8.0.46`, la misma versión que producción |
| Volumen | `mysql_data`, externo: el compose lo usa pero no lo crea ni lo borra |
| Puerto | `127.0.0.1:3306`, o el de `DB_PORT` |
| Configuración | `utf8mb4`, `utf8mb4_unicode_ci`, `--default-time-zone=UTC`, `sql_mode = NO_ENGINE_SUBSTITUTION` |
| Bases | `manzagrafica_local` (desarrollo, **no se toca**) y `manzagrafica_replica` (copia de producción) |

**Variables de `.env`** (documentadas en `.env.example` desde la 00-04):

| Variable | Uso |
| :------- | :-- |
| `DB_NAME` | Nombre de la base que usa la app. Si está vacía: `manzagrafica_local`. |
| `DB_USER` | Usuario de MySQL. Si está vacía: `root`. |
| `DB_PASSWORD` | Contraseña de root. Obligatoria: sin ella (y sin `DATABASE_URL`), la app no arranca y lo dice. El compose la pasa como `MYSQL_ROOT_PASSWORD`. |
| `DB_HOST` | Si está vacía: `127.0.0.1`. |
| `DB_PORT` | Puerto publicado. Si está vacía: `3306`. |
| `ALLOWED_HOSTS` | En local no hace falta: si está vacía, se permiten `localhost` y `127.0.0.1`. |

`MYSQL_ROOT_PASSWORD` solo se aplica cuando el volumen está vacío. Como se reutiliza `mysql_data`, `DB_PASSWORD` tiene que ser **la contraseña de root que ya tiene el volumen**. Si no coincide, el contenedor arranca igual, pero la conexión falla.

## 2. Comprobación previa: cifrado

Las dos comprobaciones deben pasar. Si alguna falla, detente y no restaures.

**a) D: cifrada.** En PowerShell como administrador:

```powershell
manage-bde -status D:
```

Debe decir **«Estado de protección: Protección activada»** («Protection Status: Protection On») y **«Porcentaje cifrado: 100,0 %»** («Percentage Encrypted: 100.0%»).

**b) El disco de Docker está en D:.** En Docker Desktop, abre *Settings → Resources → Advanced → Disk image location*: la ruta tiene que empezar con `D:\`. Para confirmar que el archivo existe ahí:

```powershell
Get-ChildItem "<ruta de Disk image location>" -Recurse -Filter *.vhdx | Select-Object FullName, Length
```

Debe aparecer `ext4.vhdx` (en versiones recientes de Docker Desktop puede llamarse `docker_data.vhdx`) con una ruta en D:.

> **Nota 2026-11-04:** la comprobación (b) **hoy falla**: el disco de datos de Docker (`docker_data.vhdx`) está en C:, que no está cifrada, y no en D:. La comprobación (a) pasa (D: con BitLocker al 100 %). Causa probable, no verificada: una actualización de Docker Desktop. Ver AUD-05-002 en `_planificacion/00_producto/auditoria-tecnica.md`. Los pasos de esta sección no cambian.

> **Nota 2026-11-18 (dicho por el desarrollador; AUD-05-002 resuelto):** la comprobación (b) **ya pasa**. El disco de datos de Docker está en `D:\Docker\datos_nuevos_nov_2026\DockerDesktopWSL` y no hay ningún `.vhdx` en C:. `manage-bde` sobre D: informa «Cifrado completo», 100,0 % y «Protección activada». Queda una copia vieja de 40,3 GB en `D:\Docker\datos`, también en D: (cifrada); borrarla: `PENDIENTE_DESARROLLADOR`.

## 3. Pasar del contenedor «mysql» al compose (una sola vez)

El contenedor anterior se llama `mysql`, usa `mysql:8.0` (8.0.43) y guarda los datos en el volumen `mysql_data`. Quitarlo **no** borra el volumen.

1. Opcional, pero recomendado: respalda tus datos de desarrollo antes de la actualización de versión.

   ```powershell
   docker exec mysql sh -c 'exec mysqldump -uroot -p"$MYSQL_ROOT_PASSWORD" --no-tablespaces --set-gtid-purged=OFF manzagrafica_local' > "<carpeta de respaldos>\manzagrafica_local_antes_00-03.sql"
   ```

   Comprueba después que el archivo pese más de 0 bytes. Guárdalo en la carpeta cifrada, nunca en el repositorio.

2. Comprueba el volumen y el contenedor:

   ```powershell
   docker volume ls --filter name=mysql_data
   docker inspect mysql --format "{{range .Mounts}}{{.Name}} -> {{.Destination}}{{println}}{{end}}"
   ```

   Debe aparecer `mysql_data -> /var/lib/mysql`. Si aparece otro nombre, detente: el compose apuntaría a un volumen equivocado.

3. Detén el contenedor y quítalo **sin** `-v`:

   ```powershell
   docker stop mysql
   docker rm mysql
   docker volume ls --filter name=mysql_data
   ```

   El volumen tiene que seguir apareciendo.

4. Levanta el compose:

   ```powershell
   docker compose up -d
   docker compose logs -f db
   ```

   Espera a ver `ready for connections` y sal con Ctrl+C. Como la imagen pasa de 8.0.43 a 8.0.46, MySQL actualiza las tablas de sistema solo la primera vez (en los registros aparece «upgrade»). **No se puede volver a 8.0.43 con ese volumen**: para eso sirve el respaldo del paso 1.

5. Comprueba que tus datos de desarrollo siguen ahí:

   ```powershell
   docker compose exec db sh -c 'exec mysql -uroot -p"$MYSQL_ROOT_PASSWORD" -e "SHOW DATABASES; SELECT @@version, @@time_zone, @@sql_mode;"'
   ```

   Esperado: `manzagrafica_local` en la lista, `8.0.46`, `UTC` y `NO_ENGINE_SUBSTITUTION`.

**Si el contenedor no arranca y el registro dice `Unknown or incorrect time zone: 'UTC'`**, las tablas de zona horaria no están cargadas en el volumen. Producción sí las tiene (línea base, sección 5) y el volumen actual también (bitácora 00-01 SQL local). Para cargarlas: quita temporalmente `--default-time-zone=UTC` del compose, levanta el contenedor y ejecuta:

```powershell
docker compose exec db sh -c 'mysql_tzinfo_to_sql /usr/share/zoneinfo | mysql -uroot -p"$MYSQL_ROOT_PASSWORD" mysql'
```

Después vuelve a poner la opción y ejecuta `docker compose up -d`.

## 4. Crear la base de la réplica

Primero confirma que no existe, para no pisar nada:

```powershell
docker compose exec db sh -c 'exec mysql -uroot -p"$MYSQL_ROOT_PASSWORD" -e "SHOW DATABASES LIKE ''manzagrafica_replica'';"'
```

Si no devuelve nada, créala vacía:

```powershell
docker compose exec db sh -c 'exec mysql -uroot -p"$MYSQL_ROOT_PASSWORD" -e "CREATE DATABASE manzagrafica_replica CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"'
```

## 5. Restaurar un volcado verificado

1. El volcado tiene que haber pasado `scripts\verificar_respaldo.py` con código 0 y estar en el registro de `docs/operacion/respaldo.md`.
2. Restaura y mide el tiempo. La redirección `<` va dentro de `cmd /c` para que PowerShell no cambie la codificación del archivo:

   ```powershell
   $t = Measure-Command { cmd /c "docker compose exec -T db sh -c ""exec mysql -uroot -p`$MYSQL_ROOT_PASSWORD manzagrafica_replica"" < ""<ruta del volcado>""" }
   "Código: $LASTEXITCODE · Segundos: $([math]::Round($t.TotalSeconds, 1))"
   ```

   Código 0 y sin mensajes `ERROR` significa que terminó bien.
3. Comprueba que no apareció ninguna base inesperada y que la réplica tiene ~~18~~ 19 tablas (desde la `0007`; 20 después de la 14-04):

   ```powershell
   docker compose exec db sh -c 'exec mysql -uroot -p"$MYSQL_ROOT_PASSWORD" -e "SHOW DATABASES; SELECT COUNT(*) AS tablas FROM information_schema.tables WHERE table_schema = ''manzagrafica_replica'';"'
   ```

## 6. Apuntar la aplicación a la réplica

Desde la 00-04, la app toma la base de `DB_NAME`. Para usar la réplica sin cambiar tu `.env`, define `DB_NAME` **solo en la sesión de PowerShell**. Una variable de la sesión tiene prioridad sobre el `.env`, y la contraseña sigue saliendo de tu `.env`:

```powershell
$env:DB_NAME = "manzagrafica_replica"
```

- **La variable se pierde al cerrar la sesión.** Al abrir otra terminal, la app vuelve a la base de tu `.env` (o a `manzagrafica_local`). Para volver antes, ejecuta `Remove-Item Env:DB_NAME`.
- No definas `DATABASE_URL` en local: si existe, reemplaza a todas las `DB_*`.
- Comprueba a qué base apunta antes de hacer cualquier cosa: la línea «Base medida» de la sección 7.

## 7. Comprobar la paridad

Con `DB_NAME` apuntando a la réplica (sección 6) y el `.venv` activo:

```powershell
python scripts\diagnostico\paridad_replica.py
$LASTEXITCODE
```

El guion es de solo lectura y no muestra filas. Compara con producción la versión de MySQL, el conjunto de caracteres, la colación, `@@time_zone`, `@@system_time_zone`, `@@sql_mode`, las tablas de zona horaria, la versión de Python y la diferencia entre `pip freeze` y `requirements.txt`. Las diferencias aceptadas están en `DIFERENCIAS_ACEPTADAS`, al inicio del guion (hoy solo Python 3.13.0 frente a 3.13.1). Salen como «No (aceptada)» y no cambian el resultado. **Código 0:** paridad, con o sin diferencias aceptadas. **Código 1:** hay al menos una diferencia no aceptada o no se pudo medir. Para aceptar una diferencia nueva, primero se registra la decisión en la tabla siguiente y después en el guion.

### Tabla de paridad

Producción medida el 2026-10-20 (`linea-base-produccion.md`, secciones 5 y 7). Los valores locales de MySQL son los que fija el compose. Se confirman con el guion en `evidencia-00-03.md`.

| Elemento | Producción (00-01) | Local | Coincide |
| :------- | :----------------- | :---- | :------- |
| Versión de MySQL | 8.0.46 | 8.0.46 (`mysql:8.0.46`; antes 8.0.43) | Sí |
| Conjunto de caracteres de la base | `utf8mb4` | `utf8mb4` (base creada con ese conjunto) | Sí |
| Colación de la base | `utf8mb4_unicode_ci` | `utf8mb4_unicode_ci` | Sí |
| `@@time_zone` | `UTC` | `UTC` (`--default-time-zone=UTC`; antes `SYSTEM`) | Sí |
| `@@system_time_zone` | `UTC` | `UTC` | Sí |
| Tablas de zona horaria | Cargadas | Cargadas (vienen en el volumen) | Sí |
| `@@sql_mode` | `NO_ENGINE_SUBSTITUTION` | `NO_ENGINE_SUBSTITUTION` | Sí. Decisión del desarrollador (2026-10-21): opción A, paridad. El modo estricto solo para la base de pruebas (opción C) se evalúa en 02-01 (AUD-02-020). |
| Versión de Python | 3.13.1 | 3.13.0 (`.venv`, medido el 2026-10-21) | No. Decisión: se acepta por ser un parche menor de la misma versión. |
| `pip freeze` frente a `requirements.txt` | 21 y 21, sin diferencias | 21 y 21, sin diferencias (medido el 2026-10-21) | Sí |

## 8. Arrancar la aplicación

Antes de abrir pantallas, termina la comparación de conteos con la línea base: ~~**abrir «Estadísticas» agrega una fila a `pedidos_historialbd`** (AUD-01-006) y cambia ese conteo.~~ **(Corregido el 2026-12-03, 06-01):** ya no hay una fila por visita, sino **una por día de Chile**: abrir el panel o «Estadísticas» agrega, como mucho, la fila del día (la primera visita) y las siguientes no escriben. Cuenta antes de abrirlos; si la réplica ya trae la fila de hoy, el conteo no cambia.

```powershell
python manage.py showmigrations pedidos
python manage.py check
python manage.py runserver
```

- Desde la 00-04, `runserver` responde en `127.0.0.1` y `localhost` sin tocar `settings.py` (AUD-02-022). Antes de la 00-04 respondía 400 y había que editar `settings.py` a mano; ya no hace falta.
- Inicia sesión con **tu propia cuenta de producción**: la réplica trae los usuarios de producción. No crees usuarios nuevos en la réplica.
- **No uses en la réplica «Respaldar BD» ni «Restaurar»**: escriben volcados con datos reales en `backups/` del repositorio y modifican la base.
- **Excepción única y acotada (04-03, aprobada por el desarrollador el 2026-11-19):**
  - **Motivo:** la 04-03 cambia cómo la app pasa la contraseña a `mysqldump` y `mysql` (archivo temporal de opciones) y exige ensayar un respaldo y una restauración reales antes de desplegar. El equipo no tiene el cliente de MySQL y no se instala.
  - **Alcance:** una sola corrida (o sus repeticiones hasta que cumpla) del script puente de la 04-03, que llama a las funciones `generar_respaldo_mysql()` y `restaurar_bd_mysql()` sin pasar por los botones de la web. Solo sobre `manzagrafica_replica` (`DB_NAME` solo en la sesión; el script se niega con otra base). Volcados fuera de `backups/` del repo, en una carpeta de volcados del desarrollador. Volcado de seguridad nativo antes de restaurar, y se restaura el mismo volcado recién generado (los datos no cambian). Lo ejecuta el desarrollador.
  - **Vigencia:** termina cuando el ensayo de la 04-03 sale `CUMPLE`. Cualquier otro uso sigue prohibido; la 04-04, si necesita ensayar la restauración, pide su propia excepción.
  - **Procedimiento:** `despliegue.md`, sección 3.10.
  - **Usada el 2026-11-19:** el ensayo salió `CUMPLE` (dicho y pegado por el desarrollador). **La excepción quedó agotada**: desde aquí vuelve a regir la regla completa. El borrado de la carpeta del ensayo (volcados con datos reales) no fue informado.
- **Excepción única y acotada (04-04, aprobada por el desarrollador el 2026-11-19):**
  - **Motivo:** la 04-04 cambia la vista `restaurar_bd` (validación del volcado, confirmación `RESTAURAR`, respaldo `emergencia_`, constancia en el registro) y su criterio de término exige ensayar en la réplica que un volcado propio se restaura y uno inválido se rechaza sin tocar la base. El equipo no tiene el cliente de MySQL y no se instala.
  - **Alcance:** una sola corrida (o sus repeticiones hasta que cumpla) del script puente de la 04-04, que llama a la vista real `restaurar_bd` con el cliente de pruebas de Django (no por el navegador), con un superusuario de la réplica. Tres casos: volcado inválido, sin `RESTAURAR` y restauración real del volcado recién generado por la propia réplica (los datos no cambian, salvo el evento de la restauración). Solo sobre `manzagrafica_replica` (`DB_NAME` solo en la sesión; el script se niega con otra base). **Obligatorios antes:** el respaldo de la réplica del paso 0 (el script lo exige por argumento y comprueba su estructura) y el volcado de seguridad nativo que hace el propio script. Volcados fuera de `backups/` del repo. Lo ejecuta el desarrollador.
  - **Vigencia:** termina cuando el ensayo de la 04-04 sale `CUMPLE`. Cualquier otro uso sigue prohibido.
  - **Procedimiento:** `despliegue.md`, sección 3.11. ~~**Estado (2026-11-19): pendiente de ejecutar por el desarrollador.**~~
  - **Usada el 2026-11-19:** el ensayo salió `CUMPLE` (pegado por el desarrollador; restauración de 6,2 s). **La excepción quedó agotada**: desde aquí vuelve a regir la regla completa. El borrado de la carpeta del ensayo y del respaldo del paso 0 (volcados con datos reales) no fue informado.
- Al terminar, detén `runserver` (Ctrl+C) y ejecuta `docker compose stop`.

## 9. Refrescar la réplica

Cuando los datos queden viejos (por ejemplo, antes de ensayar una migración o un retroceso):

1. Genera, descarga y verifica un respaldo nuevo (`docs/operacion/respaldo.md`).
2. Repite la comprobación de cifrado (sección 2).
3. Borra **solo la base de la réplica** y créala de nuevo vacía. Revisa dos veces el nombre antes de pulsar Enter:

   ```powershell
   docker compose exec db sh -c 'exec mysql -uroot -p"$MYSQL_ROOT_PASSWORD" -e "DROP DATABASE manzagrafica_replica; CREATE DATABASE manzagrafica_replica CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"'
   ```

   Nunca borres `manzagrafica_local` ni el volumen.
4. Restaura (sección 5), comprueba la paridad (sección 7) y anota la fecha del volcado usado y el tiempo de restauración en la tabla siguiente.

| Fecha del refresco | Volcado (fecha en hora de Chile) | Tiempo de restauración (s) | Paridad |
| :----------------- | :------------------------------- | :------------------------- | :------ |
| 2026-10-21 (primera restauración, 00-03) | 2026-10-20 13:09:17 | 4,17 | 7 de 8 coinciden; Python aceptado; `pip freeze` 21/21 |
| 2026-10-25 (ensayo de retroceso de la 01-06, parte A3) | 2026-10-25 21:02:34 | 3,6 | No se repitió la comprobación completa de la sección 7. Se comprobaron 18 tablas, `[X] 0006` como última migración y 79 pruebas en `OK` con la réplica restaurada y migrada (A5) |
| 2026-11-18 (refresco de la parte F de la 03-05) | 2026-11-18 14:26:45 (`respaldo_18-11-2026_14-26-45.sql`, 19 de 19, `VÁLIDO`) | 4,4 | Código 0; 19 tablas; última migración `0007`. La comprobación completa de la sección 7 no se informó |
| 2026-11-27 (antes de implementar la 14-04) | 2026-11-27 10:51:07 (`respaldo_27-11-2026_10-51-07.sql`, 1.585.017 bytes, SHA-256 `2126d253bace…`, 19 de 19, `VÁLIDO`) | 5,5 | Paridad 0 diferencias; 19 tablas; última migración `0009` (consola). Cifrado comprobado **después** de restaurar: D: con BitLocker al 100,0 % y protección activada; disco de Docker en `D:\Docker\datos_nuevos_nov_2026\DockerDesktopWSL`; nada en C: ni en Descargas (consola) |
| 2026-12-03 (corrida de la 14-07, conciliación de abonos perdidos) | 2026-12-03 12:24:22 (`respaldo_03-12-2026_12-24-22.sql`, 1.630.806 bytes, SHA-256 `64f778c060e1…`, 20 de 20, `VÁLIDO`) | 5,5 | Código 0; 20 tablas; última migración `0012_folio_unico`; paridad: 0 diferencias no aceptadas y 1 aceptada (Python) (consola). Cifrado: D: al 100 % y Docker en D: (consola); ~~no se informó si se comprobó antes o después de restaurar~~ **(corrección del 2026-12-03):** comprobado **antes** de restaurar (paso 2; dicho por el desarrollador) |
| 2026-12-31 (14-08, etapa A) | 2026-12-31 00:40:54 (`respaldo_31-12-2026_00-40-54.sql`, 1.731.783 bytes, SHA-256 `13b018834dd1…`) | 6,7 | Paridad 0 diferencias. **Cifrado no verificado:** `manage-bde` necesita una consola de administrador |

> **Nota 2026-11-04:** el paso 2 (repetir la comprobación de cifrado) hoy no pasa, por el disco de Docker en C: (AUD-05-002). El traslado del disco a D: (o el cifrado de C:) y el refresco de la réplica con el respaldo del 2026-11-04 00:12:37 se hacen al cerrar la Épica 03, sin respaldo nuevo. Hasta entonces, la última fila de la tabla es la del 2026-10-25. Los pasos de esta sección no cambian.

> **Nota 2026-11-18:** la nota anterior quedó superada: el paso 2 (comprobación de cifrado) ya pasa, el disco de Docker está en D: y la réplica se refrescó ese día con un respaldo nuevo (el del 2026-11-18 14:26:45), no con el del 2026-11-04 (AUD-05-002 resuelto; [evidencia-03-05](../../_planificacion/10_epicas/epica-03-integridad-transaccional/evidencia-03-integridad-transaccional/evidencia-03-05.md), parte F). Este refresco también borra los datos de prueba de las revisiones de la 03-03 y la 03-04. Los pasos de esta sección no cambian.
