# Procedimiento de respaldo verificado

Cómo generar, descargar, verificar y guardar un respaldo de la base de producción. Un respaldo que vive en el mismo disco que la base no es un respaldo, es una copia; y un respaldo que no se verificó no cuenta.

- **Creado en:** iteración 00-02 (2026-10-20).
- **Lo ejecuta:** el desarrollador. Los agentes no generan, no descargan ni abren volcados.
- **Comandos:** PowerShell en Windows 10, desde la raíz del repositorio.

## 1. Antes de empezar: cómo rota el servidor

> **Estado (2026-12-06):** la rotación en dos cajones está **desplegada** desde `v6.3-gestion-disco` (2026-12-05, 18:57:14; RDA-027). ~~Todavía no está desplegada: el servidor conserva solo los 5 más recientes por fecha de modificación.~~ **La descarga de respaldos desde la pantalla y la lista con origen y rotación (06-04) están desplegadas** desde `v6.4-modulo-bd` (2026-12-06): ~~hasta entonces, para bajar un respaldo que ya existe hay que usar la pestaña **Files** (sección 2, opción B) o generar uno nuevo~~ la pestaña **Files** (sección 2, opción B) sigue sirviendo si la aplicación no responde. El día 0 se descargó así un respaldo real y su SHA-256 coincidió en el servidor y en el PC [dicho por el desarrollador]; **el tiempo de una descarga no se midió**.

La aplicación guarda los volcados en `backups/` del servidor y los rota **en dos cajones** (`limpiar_backups_antiguos`, iteración 06-03, RDA-027), después de generar cada volcado:

1. **Cajón 1:** los **5 más recientes**, según la fecha y la hora del nombre del archivo.
2. **Cajón 2:** por cada **corte** (día 1 y día 15) de los **últimos 90 días**, **el primer respaldo con fecha igual o posterior al corte** (que no esté vacío). Solo se borra por antigüedad: cuando su corte sale de los 90 días. Un respaldo nuevo nunca lo desplaza.
3. Se borra lo que no está en ninguno de los dos cajones. Con el volcado de hoy son unos 11 o 12 archivos (cerca del 3,5 % de los 512 MiB).

**Solo rotan los archivos llamados `respaldo_DD-MM-AAAA_HH-MM-SS.sql`.** Cualquier otro archivo de `backups/` (un volcado hecho a mano con otro nombre, `medicion_…`, notas, la carpeta `tmp/`) **no se cuenta ni se borra**: si ya no lo necesitas, bórralo tú. El respaldo de emergencia sigue aparte (ver más abajo).

Para ver cómo repartiría la rotación lo que hay hoy en el servidor, **sin borrar nada**, corre `python manage.py medir_disco` (sección «Reparto de backups/») o, desde `v6.4`, mira la columna «Rotación» de «Respaldar BD» (usa la misma función).

- **Cada clic en «Generar Nuevo Respaldo BD» crea un volcado.** Los clics repetidos siguen empujando el cajón 1 (los 5 más recientes), pero ya no se llevan el primer respaldo de cada corte (cajón 2). Haz un solo clic y espera la descarga.
- ~~**Ese botón es un enlace GET** (`/base_datos/respaldar_bd/accion/`). Cada vez que esa dirección se abre se crea un volcado: al recargar la página, al reabrir la pestaña o al volver a pulsar el enlace en el historial del navegador. No abras esa dirección varias veces. Se corrige en la iteración 04-01 (AUD-02-006).~~ **Desde `v4.1-mutaciones-post` (04-01, 2026-11-18) el botón es un formulario POST** con CSRF: abrir la dirección con el navegador no genera nada. Cada clic en el botón sigue creando un volcado: haz un solo clic y espera la descarga.
- **Cada restauración crea además un volcado de emergencia** antes de restaurar, ~~que también cuenta como uno de los 5~~. **Desde `v4.6-restauracion` (04-04, desplegada el 2026-11-19):** se llama `emergencia_DD-MM-AAAA_HH-MM-SS.sql`, **no cuenta** entre los cajones ni lo borra la rotación, y se conserva **solo el último** (cada restauración nueva borra el anterior). «Respaldar BD» lo marca con la etiqueta «Emergencia». Si no sale completo (estructura de la 04-04, D2), la restauración se cancela y la base no se toca. **Desde `v6.4` (06-04, D5) también se puede descargar desde la pantalla** (sección 2, «Descargar un respaldo que ya existe»).
- **Desde `v4.6-restauracion`, «Restaurar» solo acepta** un `.sql` (sin importar mayúsculas) de hasta 20 MB, con la estructura de un volcado de esta aplicación (cabecera `-- MySQL dump`, línea de cierre, tablas `pedidos_pedido` y `django_migrations`, sin `CREATE DATABASE`, `DROP DATABASE`, `USE`, `GRANT` ni `CREATE USER`), y exige escribir `RESTAURAR`. Un volcado hecho a mano con `--databases` o `--skip-comments` se rechaza: usa las opciones de la opción B.
- Con 5 volcados de unos 1,4 MB (6,19 MB medidos el 2026-10-20), el disco no era el límite: la cuota es de 512 MB y se usaba el 35 %. Con la rotación en dos cajones el servidor guarda unos 11 o 12 volcados de unos 1,6 MB (el de producción del 2026-12-03 pesaba 1.635.979 bytes). Cuánto ocupa el disco se mide con `python manage.py medir_disco` (06-03); la orden mide un piso de lo que cuenta PythonAnywhere, no el total.

**Hora del nombre del archivo.** El nombre (`respaldo_DD-MM-AAAA_HH-MM-SS.sql`) lleva la **hora de Chile**, porque `TIME_ZONE = 'America/Santiago'` fija la zona horaria del proceso. La fecha y hora que muestra el servidor (panel de archivos o `ls -l`) está en **UTC**. Ejemplo medido: `respaldo_20-10-2026_13-09-17.sql` figura a las 16:09 UTC (3 horas de diferencia en horario de verano), y `respaldo_22-06-2026_20-37-15.sql`, a las 00:37 UTC del día siguiente (4 horas de diferencia en horario de invierno).

## 2. Generar y descargar

**Opción A, desde la aplicación (recomendada):**

1. Inicia sesión con un usuario superusuario y abre «Respaldar BD» (`/base_datos/respaldar_bd/`).
2. Pulsa **una sola vez** «Generar Nuevo Respaldo BD». El navegador descarga el `.sql` recién creado.
3. Si la descarga no empieza o aparece «Error crítico», no repitas el clic de inmediato: revisa en la misma pantalla si el volcado quedó listado. Si quedó, descárgalo desde el panel de archivos (opción B, paso 2).

**Descargar un respaldo que ya existe (desde `v6.4-modulo-bd`, 06-04; antes, usa la opción B):**

1. Inicia sesión con un usuario **superusuario** y abre «Respaldar BD» (`/base_datos/respaldar_bd/`).
2. La lista muestra cada `.sql` del servidor, del más reciente al más antiguo **por la fecha de su nombre** (no por la de modificación), con su tamaño, su **origen** («Mantención diaria», «Manual», «Previo a una restauración» o «Sin registro de origen») y su lugar en la rotación («Cajón 1», «Protegido por el corte del …», «Se borraría en la próxima rotación», «Fuera de la rotación»).
3. Pulsa **«Descargar»** en la fila del archivo. **No genera otro respaldo**, así que **no empuja la rotación**: es la forma de bajar uno que está por salir («Se borraría en la próxima rotación») sin crear uno nuevo.
4. Se pueden descargar los `respaldo_DD-MM-AAAA_HH-MM-SS.sql` y los `emergencia_DD-MM-AAAA_HH-MM-SS.sql` (el previo a una restauración, que se conserva solo el último: bájalo antes de que otra restauración lo reemplace). Cualquier otro archivo de `backups/` (por ejemplo `medicion_…`) figura como «No se descarga». Un nombre que no esté en la lista da un 404.
5. **Guarda el archivo directamente en la carpeta de respaldos** (sección 4); no lo dejes en `Descargas`. **Verifícalo igual que cualquier respaldo** (sección 3): la pantalla **no valida el contenido** del volcado.

- **Quién puede:** solo un superusuario. **Cualquier sesión de superusuario puede bajar todos los volcados, incluidos los antiguos**, que pueden traer datos que después se borraron (RDA-002); cierra la sesión en un equipo que no sea tuyo.
- **No queda rastro de quién descargó** (RDA-008 cierra el inventario de eventos; la descarga es de lectura y no escribe). Solo deja una línea `INFO` en `server.log`, que es complementaria y no una prueba (RDA-026): el día 0 de `v6.4` el desarrollador informó que **el log no la registra** [dicho]; no cuentes con ella.
- **Un solo worker:** una descarga lenta lo retiene mientras dura. El volcado es de ≈ 1,6 MB.
- **Comprobar que una descarga es íntegra:** el SHA-256 del archivo en el PC debe ser igual al del servidor (`sha256sum backups/<nombre>` en la consola de PythonAnywhere; `(Get-FileHash "<ruta>" -Algorithm SHA256).Hash.ToLower()` en el PC) y `verificar_respaldo.py` debe dar código `0`. El procedimiento del día 0 está en la evidencia de la 06-04.
- **AUD-02-024 sigue abierto:** el respaldo de emergencia, como los demás, vive en el mismo disco que la base; la copia fuera del servidor es de la Épica 14.

**Opción B, desde PythonAnywhere (si la aplicación no responde):**

1. Genera el volcado desde una consola Bash con `mysqldump`, con las mismas opciones que usa la aplicación (`--no-tablespaces --set-gtid-purged=OFF`). No agregues `--skip-comments`: esa opción quita la línea de cierre que el script verifica.
2. Descarga el archivo desde la pestaña **Files** del panel.
3. **Desde la 06-03,** un volcado hecho a mano dentro de `backups/` **no rota**: la rotación solo reconoce los archivos `respaldo_DD-MM-AAAA_HH-MM-SS.sql`. Si lo nombras así (con la fecha y hora de Chile), entra en la rotación como cualquier otro; con otro nombre se queda en `backups/` hasta que lo borres tú. Tampoco lo cuenta ni lo borra la aplicación.

Guarda la descarga **directamente** en la carpeta de respaldos definida por el desarrollador. No la dejes en `Descargas`, ni en el escritorio, ni dentro del repositorio.

## 3. Verificar

```powershell
python scripts\verificar_respaldo.py "<ruta del volcado>"
$LASTEXITCODE
```

- `0`: el volcado es válido. `1`: no es válido o no se pudo leer.
- El script revisa el tamaño (mínimo 500.000 bytes por defecto; se cambia con `--min-bytes N`), la línea de cierre `-- Dump completed`, las ~~19~~ 20 tablas esperadas (desde la 14-04) y el SHA-256. El informe no muestra ninguna línea del volcado, así que se puede copiar en la tabla de la sección 6 y en las evidencias.
- **Desde la 14-04** (migración `0010`) la lista tiene **20 tablas**: suma `pedidos_secuenciafolio`. Un volcado anterior a esa migración tiene 19 tablas y da `NO VÁLIDO (1 tabla(s) faltante(s))`, con `Tablas faltantes: pedidos_secuenciafolio`, con el script actual: verifícalo con la versión anterior, `git show v4.11-csp-observacion:scripts/verificar_respaldo.py > "$env:TEMP\verificar_respaldo_v411.py"` y `python "$env:TEMP\verificar_respaldo_v411.py" "<ruta>"`. Es el caso del respaldo previo al despliegue de la 14-04.
- **Desde el 2026-10-25** (01-06, migración 0007) la lista incluye `pedidos_registroevento`. Un volcado anterior a esa fecha tiene 18 tablas y da `NO VÁLIDO (1 tabla(s) faltante(s))` con el script actual: verifícalo con la versión anterior, `git show v0.2-correcciones:scripts/verificar_respaldo.py > "$env:TEMP\verificar_respaldo_v02.py"`.
- Para comprobar el hash por otro camino:

```powershell
(Get-FileHash "<ruta del volcado>" -Algorithm SHA256).Hash.ToLower()
```

Debe coincidir con la línea `SHA-256` del informe.

### Si la verificación falla

1. **No borres nada en el servidor** y no restaures con ese archivo.
2. Lee el motivo en la última línea del informe:
   - **Tamaño bajo el mínimo o sin línea de cierre:** casi siempre es una descarga interrumpida. Vuelve a descargar **el mismo** volcado desde la pestaña Files (no generes otro) y verifícalo de nuevo.
   - **Tabla faltante:** el volcado está incompleto o la base cambió de esquema. Si una migración nueva agregó una tabla, hay que actualizar la lista del script en una iteración; si no, avisa antes de seguir.
3. Si el volcado del servidor también falla, genera uno nuevo (un solo clic) y verifícalo.
4. Si sigue fallando, detén el despliegue previsto y registra el fallo en la tabla de la sección 6 con el resultado «NO VÁLIDO».

No bajes el tamaño mínimo ni ignores la línea de cierre para que un volcado pase: un criterio se cambia solo con una decisión registrada.

## 4. Dónde se guarda

- En **la carpeta de respaldos definida por el desarrollador**: una carpeta cifrada en su máquina, fuera del repositorio. Su ruta no se escribe en el repositorio.
- Nunca dentro del repositorio ni en una carpeta sincronizada con la nube sin cifrar (RDA-002): los volcados contienen nombres, teléfonos y montos de clientes reales.
- Los agentes de IA no leen, no abren ni copian esa carpeta (`AGENTS.md`, sección 6).

## 5. Cadencia y retención

**Cadencia:**

- **Uno antes de cada despliegue de fase**, verificado antes de empezar el despliegue.
- **Uno semanal de rutina.**

Motivo: hasta el 2026-10-20, los volcados del servidor se hicieron sin calendario y tuvieron huecos de hasta 120 días entre uno y otro (el mayor, de 119 días, entre el 2026-06-23 y el 2026-10-20 en UTC, `linea-base-produccion.md`, sección 3).

**Retención:**

| Dónde | Cuántos | Estado |
| :---- | :------ | :----- |
| Servidor (`backups/`) | ~~5, los que conserva hoy la aplicación~~ **Desde la 06-03 (RDA-027):** dos cajones, los 5 más recientes y el primer respaldo de cada corte (día 1 y 15) de los últimos 90 días (unos 11 o 12 en total) | ~~Decidido por el desarrollador el 2026-10-20~~ Decidido por el desarrollador el 2026-12-05 y **desplegado** como `v6.3-gestion-disco` (2026-12-05, 18:57:14) |
| Carpeta de respaldos definida por el desarrollador | Los 4 volcados semanales más recientes y el previo a cada despliegue, hasta que se cierre la fase siguiente | Confirmado por el desarrollador el 2026-10-21 |

Con la retención local vigente, un volcado previo a un despliegue de la fase N se puede borrar cuando la fase N+1 queda terminada.

## 6. Registro de respaldos

Una línea por respaldo verificado (o fallido). Solo fecha, tamaño, hash y resultado: nunca contenido del volcado.

| Fecha (hora de Chile) | Motivo | Tamaño (bytes) | SHA-256 | Resultado |
| :-------------------- | :----- | :------------- | :------ | :-------- |
| 2026-10-20 13:09:17 | Primer respaldo verificado (iteración 00-02) | 1.438.471 | `0fea064cb65fa1fc620663f2d66f6406d943489cd426a6e0cb37f31249d8d008` | VÁLIDO (código 0) |
| 2026-10-22 23:56:36 | Previo al despliegue `v0.1-higiene` (iteración 00-05) | 1.444.819 | `90765c548e5c8f9676431c3c774e4d5aea6deed2559c91cdec0f773130de5fbe` | VÁLIDO (código 0) |
| 2026-10-25 21:02:34 | Previo al despliegue `v1.1-observabilidad` (iteración 01-06) | 1.446.507 | `f3163addfce276441938c03419d646770ffecd10ef48d96739c8b2fc89490aa9` | VÁLIDO (código 0, 18 de 18, con la versión de `v0.2-correcciones`). Con el script de 19 tablas da NO VÁLIDO por `pedidos_registroevento`, código 1: es lo esperado, porque es anterior a la 0007 |
| 2026-11-03 22:34:09 | Previo al despliegue `v1.2-capturas` (iteración 01-09); también semanal de rutina de la parte D de la 01-06 | 1.481.608 | `600993c55d75fd97ff84cd812c68567f9a07220ef9e0b8c979a2e173f45d6afd` | VÁLIDO (código 0, 19 de 19) |
| 2026-11-04 00:12:37 | Validación posterior a `v1.2-capturas` (iteración 01-09, E2) | 1.481.788 | `348f44c3eb91a333a5cc3f44a6900b6605822743916e180ef8811e6c40595937` | VÁLIDO (código 0, 19 de 19), por el camino normal; descargado desde Files y guardado en la carpeta cifrada; la descarga automática se cortó (499 a los 1,994 s, AUD-03-002) |
| 2026-11-16 23:34:18 | Previo al despliegue `v3.1-integridad` (iteración 03-05); 13 min 54 s antes del reinicio de las 23:48:12. No se registra como semanal: no consta si el de hacia el 2026-11-10 u 11 se hizo (`PENDIENTE_DESARROLLADOR`) | 1.525.277 | `74e6e2a352d6b74eac5306edc34def597947bad01c45243abdac08cdeb0c3e1c` | VÁLIDO (código 0, 19 de 19) |
| 2026-11-18 14:26:45 | Réplica local: refresco de `manzagrafica_replica` (parte F de la 03-05). No es previo a un despliegue ni semanal | 1.535.086 | `774bda86774fa54b516d3cf4e92e2246827a9e8cc8b49a6aeef5e83a36625b35` | VÁLIDO (19 de 19). El código de salida no se informó |
| 2026-12-03 12:24:22 | Réplica local para la 14-07 (conciliación de abonos perdidos). No es previo a un despliegue ni semanal | 1.630.806 | `64f778c060e177e4ae5e2bb7fa61b4d88fc15ee04eccd3268b12db813f800d29` | VÁLIDO (código 0, 20 de 20) |
| 2026-12-03 (hora no informada) | Respaldo de la réplica antes del ensayo de la limpieza de `HistorialBD` (iteración 06-01), archivo `replica_antes_06-01.sql`. Es de la réplica, no de producción: no es previo a un despliegue ni semanal | 1.631.600 | `5c3919a7bbfc57064f7ef9e0b23d2cf6a0f9ee01bc413a207b54da3118e3e538` | VÁLIDO (20 de 20, `CUMPLE D2`) [consola]. El código de salida no se informó |
| 2026-12-03 20:44:38 | Previo al despliegue `v6.1-fechas-locales` (iteración 06-01); tomado con `v14.5-abono-edicion` activo, con rotación a las 20:44:39 en `server.log`, antes del checkout (hacia las 20:53) y del reinicio de las 20:55:03. Obligatorio: la iteración borra filas de `HistorialBD` | 1.635.979 | `1e7eefdaf05843e2385fda63176cde61d1674a58b995f6e1b7a8126b41ad5677` | VÁLIDO (código 0, 20 de 20, `RESULTADO: CUMPLE D2`) [consola]. Archivo `respaldo_03-12-2026_20-44-38.sql` |
| 2026-12-31 00:40:54 | Réplica local: refresco para la 14-08, etapa A. No es previo a un despliegue ni semanal. Archivo `respaldo_31-12-2026_00-40-54.sql` | 1.731.783 | `13b018834dd169a35f39d1c5d2e1aa704dd9f98e23bc9c6de00734eb88f65456` | Restaurado en la réplica. El resultado del verificador no se informó |
| 2026-12-31 15:45:08 | Previo al despliegue `v14.6-edicion-sin-items` (iteración 14-09); tomado con `v15.10-cierre-visual` activo, antes del checkout. Archivo `respaldo_31-12-2026_15-45-08.sql` | 1.735.209 | `1183390b8171f657544b4fd00f85cc1b276c4fa593be1ab70657f910c5bb5106` | VÁLIDO (20 de 20), igual en el PC y en el servidor [consola]. El código de salida no se informó |
| 2026-12-31 21:27:26 | Previo al despliegue `v14.7-cantidad-dos-decimales` (iteración 14-08); tomado con `v14.6-edicion-sin-items` activo, antes del checkout (hacia las 21:29). Archivo `respaldo_31-12-2026_21-27-26.sql` | No informado | `4358da8a0cb50f1d40ee44c6329bf88ecf1c593f962d3f96c392d18dce4b4b91` | VÁLIDO (código 0), igual en el PC y en el servidor [consola] |

**Nota sobre la fila del 2026-11-04 (posterior al reinicio).** Dos horas distintas, que no se deben confundir: **00:12:37** es la que lleva el **nombre** del archivo (`respaldo_04-11-2026_00-12-37.sql`) y **00:12:39** es la de la línea `INFO` de `pedidos.utils` en `server.log`. El reinicio efectivo de uWSGI quedó registrado a las **00:11:49** (hora de Chile, línea `Starting uWSGI`), así que el respaldo fue **posterior al reinicio** por 48 s según el nombre y por 50 s según el registro. Además, esa línea `INFO` empieza con 🔵, el emoji de `v1.2` (en `v1.1-observabilidad` era ❕). Entre el nombre y el registro hay 2 s; en el respaldo de las 22:34:09 coincidían al segundo. No cambia la conclusión. **Añadido el 2026-11-04:** esa diferencia de 2 s es compatible con la duración de la petición de ese respaldo, 1,994 s (frente a 0,861 s en el de las 22:34:09, cuyo nombre y registro coincidían al segundo); es una inferencia, no se comprobó. Detalle en [evidencia-01-09](../../_planificacion/10_epicas/epica-01-observabilidad/evidencia-01-observabilidad/evidencia-01-09.md) y [bitacora-01-09-despliegue](../../_planificacion/99_bitacora/epica-01-observabilidad/bitacora-01-09-despliegue.md).

## 7. Las imágenes de `media/` no están en el respaldo (AUD-02-023, documentado)

Escrito en la 04-07 (2026-11-20). Es una decisión del desarrollador del 2026-11-17: el punto se documenta y la solución va a la Épica 14.

- **Qué falta.** Las imágenes que suben los usuarios (`media/pedidos/` y `media/referencias/` en el servidor) no están en Git ni en el volcado de la base. El volcado solo guarda la ruta de cada imagen. El 2026-10-20 eran 11 archivos y unos 3 MB.
- **Qué pasa si se pierden.** Si se pierde el disco o un `checkout` borra esas carpetas, las imágenes desaparecen. Restaurar un respaldo (caso 3 de `retroceso.md`) deja pedidos que apuntan a archivos que no existen.
- **Qué protección hay hoy.** Solo una copia manual que hace el desarrollador. Cómo, cada cuánto y dónde se guarda: `PENDIENTE_DESARROLLADOR`. No hay un procedimiento escrito.
- **Destino.** Una copia fuera del servidor, en la Épica 14. Desde la RDA-022 ya no se usa S3, y el destino técnico es `PENDIENTE_DESARROLLADOR`. La 04-08 limitará cada imagen a 5 MB, lo que acota el crecimiento.
- **Réplica local.** La réplica no trae estos archivos: `GET /media/…` responde 404 en local. Las pantallas que muestran una imagen de referencia no se pueden revisar completas en la réplica.
- **Imágenes incrustadas en el texto (distinto de `media/`).** Dos pedidos de la réplica (al refresco del 2026-11-18) tienen una imagen incrustada en sus detalles. Desde la 04-07 esas imágenes no se muestran y se borran de la base si alguien edita y guarda el pedido. Esas imágenes sí están dentro del volcado de la base. El desarrollador guarda una copia aparte, y su rescate es un pendiente sin destino en `registro-pendientes.md`.
