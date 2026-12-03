# Línea base de producción

Cifras reales de producción contra las que se compara toda corrección u optimización posterior. Cada cifra lleva su fecha de medición y nunca datos personales (solo conteos, tamaños, fechas y estados).

- **Estado:** medida el 2026-10-20 (iteración 00-01, tarea 6). Detalle y salvedades en `99_bitacora/epica-00-blindaje/bitacora-00-01-produccion.md`.
- **Marcador:** `PENDIENTE_DESARROLLADOR` significa que el dato no vino en la evidencia y no se inventó. Los datos que faltaban se completaron con la respuesta del desarrollador al cierre de la iteración (medición del 2026-10-20).
- **Fechas:** formato `AAAA-MM-DD`. La medición se hizo el 2026-10-20 en UTC, que también es 2026-10-20 en hora de Chile continental. Las horas y los días que dicen «UTC» se dejan en UTC.
- **Fuentes:** «Guion SQL» = `scripts/diagnostico/linea_base.sql` (sección entre paréntesis); «Guion Bash» = `scripts/diagnostico/linea_base.sh` (sección entre paréntesis); «Clave» y «Registros» = fragmentos del archivo de evidencia; «Panel» = lectura manual en PythonAnywhere. Todas las salidas las pegó el desarrollador desde las consolas y el panel de PythonAnywhere.

## 1. Registro diario de métricas (`pedidos_historialbd`) · AUD-01-006

| Métrica | Valor | Fecha de medición | Fuente |
| :------ | :---- | :---------------- | :----- |
| Filas totales | 187 | 2026-10-20 | Guion SQL (1a) |
| Fecha de la primera y de la última fila (UTC) | 2026-02-07 03:41 · 2026-10-20 16:09 | 2026-10-20 | Guion SQL (1a) |
| Días distintos con registro (día en UTC) | 121 | 2026-10-20 | Guion SQL (1a, 1b) |
| Días distintos con registro (día en hora de Chile) | 119 | 2026-10-20 | Guion SQL (1a, 1b) |
| Máximo de filas registradas en un mismo día | 16 (día en UTC) · 17 (día en hora de Chile) | 2026-10-20 | Guion SQL (1b) |
| Días con más de una fila | 23 (UTC) · 24 (hora de Chile) | 2026-10-20 | Guion SQL (1b) |
| Filas sobrantes (filas menos días) | 66 (UTC) · 68 (hora de Chile) | 2026-10-20 | Guion SQL (1b) |
| Filas registradas en los últimos 7 días | 2 | 2026-10-20 | Guion SQL (1a) |
| Cobertura (días con registro sobre días transcurridos desde la primera fila) | 121 de 256 días (47 %) | 2026-10-20 | Cálculo con las filas anteriores |
| ¿Defecto confirmado? (varias filas en un mismo día: sí o no) | Sí | 2026-10-20 | Guion SQL (1b) |

La cobertura es baja porque la métrica solo se registra cuando alguien abre la pantalla de estadísticas y no hay tarea programada (sección 7).

## 2. Peso de la base y disco de la cuenta

Límite del plan: 512 MiB compartidos entre archivos y MySQL.

| Métrica | Valor | Fecha de medición | Fuente |
| :------ | :---- | :---------------- | :----- |
| Tablas de la base | 18 | 2026-10-20 | Guion SQL (2a) |
| Peso de la base, datos más índices (MB) | 2,20 (referencial, ver nota) | 2026-10-20 | Guion SQL (2a) |
| Datos (MB) / índices (MB) | 1,86 / 0,34 | 2026-10-20 | Guion SQL (2a) |
| Vigencia de las estadísticas de `information_schema` (segundos) | 86400 (hasta 24 h de antigüedad) | 2026-10-20 | Guion SQL (2c) |
| Tamaño del volcado más reciente (bytes) | 1.438.471 | 2026-10-20 | Guion Bash (C) |
| Uso de disco de los archivos de la cuenta (MB) | 181 (proyecto 150; `.cache` 31; `.virtualenvs`, `.local` e `.ipython` 1 cada una) | 2026-10-20 | Guion Bash (B) |
| Uso de disco que informa el panel (valor y límite) | 180,8 MB de 512 MB | 2026-10-20 | Panel (Dashboard) |
| Uso de disco frente a los 512 MiB (porcentaje) | 35 % | 2026-10-20 | Panel (Dashboard) |

**Nota sobre el peso de la base:** las estadísticas de `information_schema` pueden tener hasta 24 horas y las filas estimadas quedan muy por debajo de las reales (pedidos: 191 estimadas contra 870 exactas). El peso sirve solo como referencia; el tamaño del volcado es la cifra más confiable del volumen de datos.

### Peso por tabla (de la más pesada a la más liviana)

| Tabla | Filas estimadas | Datos (MB) | Índices (MB) | Total (MB) | Fecha de medición | Fuente |
| :---- | :-------------- | :--------- | :----------- | :--------- | :---------------- | :----- |
| `pedidos_pedido` | 191 | 1,516 | 0,031 | 1,547 | 2026-10-20 | Guion SQL (2b) |
| `pedidos_pago` | 178 | 0,063 | 0,031 | 0,094 | 2026-10-20 | Guion SQL (2b) |
| `django_session` | 96 | 0,047 | 0,016 | 0,063 | 2026-10-20 | Guion SQL (2b) |
| `auth_group_permissions` | 0 | 0,016 | 0,031 | 0,047 | 2026-10-20 | Guion SQL (2b) |
| `pedidos_itempedido` | 141 | 0,016 | 0,031 | 0,047 | 2026-10-20 | Guion SQL (2b) |
| `pedidos_itemcotizacion` | 48 | 0,016 | 0,031 | 0,047 | 2026-10-20 | Guion SQL (2b) |
| `django_admin_log` | 0 | 0,016 | 0,031 | 0,047 | 2026-10-20 | Guion SQL (2b) |
| `auth_user_user_permissions` | 0 | 0,016 | 0,031 | 0,047 | 2026-10-20 | Guion SQL (2b) |
| `auth_user_groups` | 0 | 0,016 | 0,031 | 0,047 | 2026-10-20 | Guion SQL (2b) |
| `django_content_type` | 9 | 0,016 | 0,016 | 0,031 | 2026-10-20 | Guion SQL (2b) |
| `pedidos_cotizacion` | 25 | 0,016 | 0,016 | 0,031 | 2026-10-20 | Guion SQL (2b) |
| `auth_user` | 0 | 0,016 | 0,016 | 0,031 | 2026-10-20 | Guion SQL (2b) |
| `auth_permission` | 40 | 0,016 | 0,016 | 0,031 | 2026-10-20 | Guion SQL (2b) |
| `auth_group` | 0 | 0,016 | 0,016 | 0,031 | 2026-10-20 | Guion SQL (2b) |
| `django_migrations` | 18 | 0,016 | 0 | 0,016 | 2026-10-20 | Guion SQL (2b) |
| `pedidos_cliente` | 105 | 0,016 | 0 | 0,016 | 2026-10-20 | Guion SQL (2b) |
| `pedidos_historialbd` | 61 | 0,016 | 0 | 0,016 | 2026-10-20 | Guion SQL (2b) |
| `pedidos_producto` | 12 | 0,016 | 0 | 0,016 | 2026-10-20 | Guion SQL (2b) |

Las filas estimadas están desactualizadas (estadísticas de hasta 24 horas); las cifras exactas están en la sección 4.

## 3. Respaldos y archivos

| Métrica | Valor | Fecha de medición | Fuente |
| :------ | :---- | :---------------- | :----- |
| Número de volcados en `backups/` | 5 (la salida original decía 6 porque contaba `.gitkeep`; el guion ya lo excluye) | 2026-10-20 | Guion Bash (C), corregido |
| Tamaño total de los volcados (MB) | 6,19 (1,22; 1,24; 1,27; 1,32; 1,44) | 2026-10-20 | Guion Bash (C) |
| Fechas de los volcados | 2026-03-26, 2026-04-13, 2026-05-05, 2026-06-23, 2026-10-20 (este último, generado a mano por el desarrollador ese día) | 2026-10-20 | Guion Bash (C) |
| Antigüedad del volcado más antiguo y del más reciente (días) | 208 · 0 | 2026-10-20 | Guion Bash (C), corregido |
| Tamaño de `backups/` completo, con subcarpetas (MB) | 7 | 2026-10-20 | Guion Bash (C) |
| Tamaño de `media/` (MB) y número de archivos | 3 MB · 11 archivos | 2026-10-20 | Guion Bash (D) |

## 4. Volumen por tabla de negocio

| Tabla | Filas | Fecha de medición | Fuente |
| :---- | :---- | :---------------- | :----- |
| Clientes (`pedidos_cliente`) | 722 | 2026-10-20 | Guion SQL (3) |
| Pedidos (`pedidos_pedido`) | 870 | 2026-10-20 | Guion SQL (3) |
| Ítems de pedido (`pedidos_itempedido`) | 850 | 2026-10-20 | Guion SQL (3) |
| Cotizaciones (`pedidos_cotizacion`) | 25 | 2026-10-20 | Guion SQL (3) |
| Ítems de cotización (`pedidos_itemcotizacion`) | 52 | 2026-10-20 | Guion SQL (3) |
| Productos (`pedidos_producto`) | 55 | 2026-10-20 | Guion SQL (3) |
| Pagos (`pedidos_pago`) | 1.033 | 2026-10-20 | Guion SQL (3) |

## 5. MySQL y zona horaria · paridad con la réplica local (00-03) · AUD-02-007

| Métrica | Valor | Fecha de medición | Fuente |
| :------ | :---- | :---------------- | :----- |
| Versión de MySQL | 8.0.46 | 2026-10-20 | Guion SQL (4) |
| Conjunto de caracteres de la base (`@@character_set_database`) | `utf8mb4` | 2026-10-20 | Guion SQL (4) |
| Colación de la base (`@@collation_database`) | `utf8mb4_unicode_ci` | 2026-10-20 | Guion SQL (4) |
| Zona horaria (`@@time_zone`) y del sistema (`@@system_time_zone`) | `UTC` · `UTC` | 2026-10-20 | Guion SQL (4) |
| Modo SQL (`@@sql_mode`), contexto adicional para la paridad | `NO_ENGINE_SUBSTITUTION` (sin modo estricto, AUD-02-020) | 2026-10-20 | Guion SQL (4) |
| ¿Tablas de zona horaria cargadas? (sí o no) | Sí | 2026-10-20 | Guion SQL (5) |
| ¿El gráfico anual de estadísticas tiene datos? (sí o no) | Sí | 2026-10-20 | Guion SQL (6c) |
| Pedidos del año en curso y los que quedan con conversión nula | 870 (todos los pedidos son de 2026) · 0 | 2026-10-20 | Guion SQL (6a, 6b, 6c) |

### Pedidos por mes de 2026 (mes en hora de Chile)

| Ene | Feb | Mar | Abr | May | Jun | Jul | Ago | Sep | Oct |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| 109 | 121 | 91 | 82 | 85 | 87 | 65 | 77 | 89 | 64 |

Con el mes calculado en UTC solo cambian julio (64) y agosto (78). Fuente: Guion SQL (6b), medido el 2026-10-20.

## 6. Consistencia de `estado_pago` · AUD-02-004

| Métrica | Valor | Fecha de medición | Fuente |
| :------ | :---- | :---------------- | :----- |
| Pedidos totales | 870 | 2026-10-20 | Guion SQL (7a) |
| Pedidos con `estado_pago` inconsistente | 610 (70,1 %) | 2026-10-20 | Guion SQL (7a) |
| Pedidos con valor de venta $0 y, entre ellos, los inconsistentes | 0 · 0 | 2026-10-20 | Guion SQL (7a) |
| Matriz estado registrado frente a estado esperado | Ver tabla siguiente | 2026-10-20 | Guion SQL (7b) |

| Registrado → esperado | Pedidos |
| :-------------------- | :------ |
| `PAGADO` → `PAGADO` | 234 |
| `PARCIAL` → `PARCIAL` | 4 |
| `PENDIENTE` → `PAGADO` | 563 |
| `PENDIENTE` → `PARCIAL` | 47 |
| `PENDIENTE` → `PENDIENTE` | 22 |

## 7. Entorno de la web app

| Métrica | Valor | Fecha de medición | Fuente |
| :------ | :---- | :---------------- | :----- |
| Versión de Python de producción | 3.13.1 | 2026-10-20 | Guion Bash (E) |
| Diferencias entre `pip freeze` y `requirements.txt` | Ninguna: 21 paquetes en cada uno (`requirements.txt` en UTF-16) | 2026-10-20 | Guion Bash (F) |
| ¿Tarea programada disponible? (sí o no) | Sí, disponible; **no hay ninguna creada**. El formulario para crear una diaria está habilitado (hora por defecto 21:15 UTC) | 2026-10-20 | Panel (Tasks) |
| Fecha de expiración de la web app | 2026-11-20, resultado de la renovación hecha el 2026-10-20 con «Run until 1 month from today» (confirmado por el desarrollador). **Nota 2026-11-16:** el desarrollador dice que hoy vence el **2026-12-13**; la fecha de esta fila fue la vigente al 2026-10-20 y la renovación posterior no consta (no visto en el panel) | 2026-10-20 | Panel (Web) |
| Procedimiento de renovación de la web app | Iniciar sesión y pulsar «Run until 1 month from today», al menos una vez al mes. PythonAnywhere avisa por correo una semana antes | 2026-10-20 | Panel (Web) |
| Tráfico según el panel | Este mes 1.197 (anterior 1.835); hoy 96 (ayer 65) | 2026-10-20 | Panel (Web) |
| CPU de consolas del Dashboard durante la medición (cuota 100 s) | 0,00 s antes; 3,13 s (3 %) después de `linea_base.sh`; 5,11 s (5 %) después del guion SQL | 2026-10-20 | Panel (Dashboard) |
| Configuración visible de la web app | Force HTTPS activado; sin protección con contraseña; campo «Source code» vacío; estáticos `/static/` → `staticfiles`, `/media/` → `media` | 2026-10-20 | Panel (Web) |
| Código desplegado | `HEAD` `2442f3b` (2026-03-12), rama `main`, sin archivos versionados modificados; sin versionar: `media/pedidos/` (8 imágenes), `media/referencias/` y `staticfiles/` | 2026-10-20 | Consola Bash (`git`) |

## 8. Registro del servidor · insumo para medir 00-06

Método: conteo **por fecha de cada línea**, no por archivo, porque los archivos rotan de forma irregular (ver `evidencia-00-01.md`, «Método reutilizable para 00-06»). Formatos: el registro del servidor empieza cada línea con `AAAA-MM-DD HH:MM:SS` en UTC; el de accesos lleva `[dd/Mon/aaaa:hh:mm:ss +0000]`. Periodo: 2026-10-15 a 2026-10-21 en UTC; el 21 cubre solo unos minutos.

| Métrica | Valor | Fecha de medición | Fuente |
| :------ | :---- | :---------------- | :----- |
| Desconexiones en los últimos 7 días | `Broken pipe` 4 · `SIGPIPE` o cerrado 12 | 2026-10-20 | Registros (conteo por día, registro del servidor) |
| Desconexiones por día (`Broken pipe` / `SIGPIPE`) | 15: 2/4 · 16: 0/1 · 17: 1/2 · 18: 0/1 · 19: 0/2 · 20: 1/2 · 21: 0/0 | 2026-10-20 | Registros (conteo por día) |
| Tasa de `Broken pipe` en el periodo largo | 39 en 89 días (2026-07-23 a 2026-10-20), unas 0,44 por día; `write error` 0; `SIGPIPE` o cerrado 152 | 2026-10-20 | Registros (`contar_logs`, por archivo) |
| Peticiones a `/robots.txt` en los últimos 7 días | 7 (15: 2 · 16: 0 · 17: 0 · 18: 1 · 19: 2 · 20: 2 · 21: 0); las líneas de muestra responden 404 | 2026-10-20 | Registros (conteo por día, registro de accesos) |
| Tasa de `/robots.txt` en el periodo largo | Unas 1,1 por día (44 en todos los archivos de acceso disponibles) | 2026-10-20 | Registros (`contar_logs`, por archivo) |
| Patrón de texto usado para contar desconexiones | `Broken pipe` (aparece como `uwsgi_response_write_headers_do(): Broken pipe`) y `SIGPIPE: writing to a closed pipe/socket/fd`; `write error` no aparece | 2026-10-20 | Registros (`contar_logs`, mensajes más repetidos) |
| Errores capturados por el decorador (enero a octubre de 2026) | 33: `eliminar_pago` 14, `crear_pedido` 7, `eliminar_producto` 4, `crear_cotizacion` 3, `crear_cliente` 3, `eliminar_cotizacion` 2 | 2026-10-20 | Registros (registro del servidor) |

## 9. Clave secreta · AUD-02-010

Nunca se registra la clave, solo estas dos respuestas.

| Métrica | Valor | Fecha de medición | Fuente |
| :------ | :---- | :---------------- | :----- |
| ¿La clave de producción empieza con `django-insecure-`? (sí o no) | No | 2026-10-20 | Clave (paso 3 de la evidencia) |
| ¿Coincide con la clave del commit `713260c`? (sí o no) | No | 2026-10-20 | Clave (paso 3 de la evidencia) |

## 10. Rendimiento del servidor (05-00) · AUD-04-004 · AUD-04-005

Medición de la iteración 05-00 sobre los registros de PythonAnywhere: **solo cifras de producción**, sin datos personales. Detalle, salvedades y lo que no se informó en `99_bitacora/epica-05-rendimiento/bitacora-05-00-produccion.md` y ~~`10_epicas/epica-05-rendimiento/evidencia-05-00.md`~~ `10_epicas/epica-05-rendimiento/evidencia-05-rendimiento/evidencia-05-00.md` (movido el 2026-12-03, commit `75113ce`). «Consola» = cifra que el desarrollador sacó de los registros y pasó al agente; «Cálculo» = división o suma hecha con esas cifras. **Consultas por pantalla: ver `99_bitacora/epica-05-rendimiento/bitacora-05-00.md`** (consolidada; el detalle, en `bitacora-05-00-fabrica.md` y `bitacora-05-00-replica.md`). No son una cifra de producción: son una propiedad del código con un volumen dado. La bitácora consolidada reúne todas las de la iteración. Las tres vistas fijadas el 2026-11-30 son detalle de pedido, listado de pedidos y trabajo semanal.

Ventana: 2026-10-28 a 2026-11-30 (`access.log` en UTC, `server.log` en hora de Chile), sin estáticos y sin cadena de consulta ni IP. Medida y entregada el 2026-11-30.

### Peticiones y desconexiones por ruta

| Métrica | Valor | Fecha de medición | Fuente |
| :------ | :---- | :---------------- | :----- |
| Peticiones en la ventana (sin estáticos) | 3.518 | 2026-11-30 | Consola (`access.log`) |
| Desconexiones (499 = `Broken pipe` = `OSError: write error`; coinciden por día y ruta) | 16 (0,45 %; unas 0,47 por día) | 2026-11-30 | Consola; tasa y promedio: cálculo |
| Peticiones y desconexiones, detalle de pedido `GET /N/` | 971 · 1 (0,10 %) | 2026-11-30 | Consola; tasa: cálculo |
| Peticiones y desconexiones, listado de pedidos `GET /pedidos/lista/` | 893 · 5 (0,56 %) | 2026-11-30 | Consola; tasa: cálculo |
| Peticiones y desconexiones, trabajo semanal `GET /pedidos/trabajo-semanal/` | 146 · 2 (1,37 %) | 2026-11-30 | Consola; tasa: cálculo |
| Peticiones y desconexiones, formulario de pago `GET /pagos/ingresar/` y `/pagos/ingresar/N/` | 88 · 1 (1,14 %) = **81 con pedido · 0** + **7 sin pedido (selector general) · 1** (1 de 7); además 85 `POST` (84 + 1), que no entran en las 88 | 2026-11-30 (desglose: noche del 2026-11-30) | Consola; tasa: cálculo |
| Peticiones y desconexiones, panel `GET /` | 81 · 2 (2,47 %) | 2026-11-30 | Consola; tasa: cálculo |
| Peticiones y desconexiones, detalle de pago `GET /pagos/detalle/N/` | 3 · 0 | 2026-11-30 | Consola |
| Peticiones y desconexiones, estadísticas de pagos `GET /pagos/estadisticas/` | 1 · 0 | 2026-11-30 | Consola |
| Peticiones y desconexiones, admin, lista de pedidos | 0 · 0 (sin uso) | 2026-11-30 | Consola |
| Desconexiones en rutas fuera de las siete pantallas | 5 de 1.335 peticiones (0,37 %): cambio de estado 2, descarga de respaldo 2 y editar pedido 1 | 2026-11-30 | Consola (rutas, corrección del 2026-11-30); cálculo (3.518 − 2.183; 16 − 11) |
| Peticiones y desconexiones, editar pedido | 18 · 1 (5,6 %) | 2026-11-30 | Consola (cierre de la 05-00); tasa: cálculo |
| Peticiones y desconexiones, descarga de respaldo | 5 · 2 (40 %; con 5 peticiones no permite concluir) | 2026-11-30 | Consola (cierre de la 05-00); tasa: cálculo |
| ~~Peticiones y desconexiones, formulario de pago `GET` (según el desarrollador)~~ | ~~7 · 1; no cuadra con las 88 · 1 (`PENDIENTE_DESARROLLADOR`)~~ **Resuelto: eran los 7 `GET` sin pedido (1 desconexión); ver la fila del formulario de pago** | 2026-11-30 (noche) | Consola |
| Cambio de estado, desglose | 106 + 96 = 202 peticiones (re-corrida de B1) | 2026-11-30 (noche) | Consola (re-corrida) |
| Admin: peticiones | Lista de pedidos: **0** (confirmado). Otras pantallas del admin: 3 en `registroevento` y 3 en la portada | 2026-11-30 (noche) | Consola |
| Verificación: re-corrida de B1 (02:16, hora de Chile) | `TOTAL` 3.547 (la línea base sigue siendo 3.518; los 29 de diferencia son uso posterior) y **las mismas 16 desconexiones** (11 en las siete pantallas + 5: cambio de estado 2, descarga de respaldo 2, editar pedido 1). **No se mezcla con las cifras de arriba** | 2026-11-30 (noche) | Consola (re-corrida) |
| Desconexiones por tipo de registro | 16 `OSError: write error` en `error.log` desde 2026-10-28 (tercera fuente); 63 `SIGPIPE` en `server.log`, **no son parte de las 16** y no se midieron por ruta | 2026-11-30 | Consola |
| Cobertura de `response-time` | 3.568 de 3.568 líneas (100 %). La diferencia con las 3.518 de B1 **no son «estáticos»**: el script de la cobertura excluye solo `/static` y `/media`, y B1 además `favicon` y `robots.txt`; frente a la re-corrida (3.547), los 21 de diferencia son `favicon` y `robots.txt` [inferido] | 2026-11-30 | Consola (`access.log`, todos los registros disponibles) |
| n de respuestas 200 por ruta (base de las medianas) | detalle de pedido 969 · listado 884 · trabajo semanal 144 · panel 62 · formulario de pago 87 · detalle de pago 3 · estadísticas de pagos 1 | 2026-11-30 (noche) | Consola (`access.log`) |
| Peticiones de cambio de estado del pedido (acción con redirección, no es una pantalla) | 202 · 2 desconexiones (0,99 %); más que el trabajo semanal (146), pero no entra en las tres vistas | 2026-11-30 | Consola; tasa: cálculo |
| `OSError: write error` en `error.log` | 16 desde el 2026-10-28 (tercera fuente de las 16) | 2026-11-30 | Consola (`error.log`) |
| `SIGPIPE` en `server.log` | 63; **no son parte de las 16** (ventana no precisada) | 2026-11-30 | Consola (`server.log`) |
| ¿Se concentran las desconexiones en alguna ruta? | No concluyente: 16 < 20 (umbral decidido el 2026-11-30) | 2026-11-30 | Decisión del desarrollador |

### Tiempo de respuesta del servidor (`response-time`, solo respuestas 200, segundos)

| Métrica | Valor (mediana · p95 · máximo) | Fecha de medición | Fuente |
| :------ | :----------------------------- | :---------------- | :----- |
| Detalle de pedido | 0,114 · 0,392 · 2,2. Las respuestas de 2,2 s (2026-11-06) y de 5,51 s (2026-11-07) cayeron en arranques solos; la de 5,51 s fue un **499** (corrección del cierre de la 05-00), así que el máximo de 2,2 s de las respuestas 200 es válido | 2026-11-30 | Consola (`access.log`) |
| Listado de pedidos | 0,105 · 0,827 · 5,659 | 2026-11-30 | Consola (`access.log`) |
| Trabajo semanal | 0,145 · 0,739 · 1,906 | 2026-11-30 | Consola (`access.log`) |
| Panel | 0,442 · 1,792 · 5,288 | 2026-11-30 | Consola (`access.log`) |
| Formulario de pago | 0,120 · 1,114 · 6,643 (máximo anterior a la 14-01) | 2026-11-30 | Consola (`access.log`) |
| Estadísticas de pagos y detalle de pago | Estadísticas: 1 respuesta, sin valor; detalle de pago: no informado | 2026-11-30 | Consola |
| Respuestas del listado de más de 2 s | 6, todas coinciden con arranques sin clic de recarga | 2026-11-30 | Consola |
| Respuestas de más de 2 s de las tres vistas fuera de arranques solos | Ninguna (confirmado para las tres) | 2026-11-30 | Consola |

### Arranques y costo de una recarga

| Métrica | Valor | Fecha de medición | Fuente |
| :------ | :---- | :---------------- | :----- |
| Arranques (`Starting uWSGI`) en la ventana | 35 | 2026-11-30 | Consola (`server.log`) |
| …precedidos de un clic de recarga · primera respuesta | 22. De ellos, 16 con petición en los 5 minutos siguientes: **mediana 0,50 s, rango de 0,10 a 1,08 s** (el 0,10 es un 302); los otros 6 no tuvieron peticiones. ~~De 0,15 a 1,1 s~~ (cifra anterior, superada) | 2026-11-30 | Consola (`server.log`, `access.log`; cierre de la 05-00) |
| …sin clic de recarga · primera línea de cada arranque, en orden de término | 13. **9 con espera visible: 5,00 · 5,21 · 5,29 · 5,51 · 5,66 · 6,12 · 6,25 · 6,97 · 7,97 s, mediana 5,66 s**; 4 sin espera en la primera línea: 0,84 · 1,72 · 0,10 (2026-11-23) · un 502 de 0,00 s (2026-10-31). **6 de los 13 fallaron al primer intento:** 5 fueron 499 (5,21; 6,25; 5,51; 6,97 y 6,12 s, mínimos) y 1 fue 502. ~~De 4,5 a 8,0 s, mediana ≈ 5,5 s~~ (cifra anterior, superada: el 4,5 s no se pudo reconciliar; la mediana de los 13 mezclados, 5,29 s, no se usa). Limitación: `access.log` ordena por hora de término, así que la primera línea puede no ser la petición que llegó primero | 2026-11-30 | Consola (`server.log`, `access.log`; cierre de la 05-00) |
| Caso aparte (no es uno de los 13) | `GET` al listado con 302, 56,8 s, el 2026-11-23: llegó ≈ 2 s antes del arranque (13:08:48 UTC), se respondió a las 13:09:43 y otras peticiones se atendían desde las 13:09:09; causa sin explicar. No fue la primera petición de un arranque | 2026-11-30 | Consola |
| CPU del Dashboard (cuota 100 s) durante las partes A a D | 0 % antes · 5 % después; es un tope, porque incluye la app web | 2026-11-30 | Panel (Dashboard) |

### PDF de cotización y acceso (todos los registros disponibles, no solo la ventana)

| Métrica | Valor | Fecha de medición | Fuente |
| :------ | :---- | :---------------- | :----- |
| Descarga del PDF de cotización | n = 15 · mediana 5,0 s · máximo 12,2 s · 12 de 15 sobre 2 s | 2026-11-30 | Consola (`access.log`) |
| Acceso: `GET` de la página | n = 10 · mediana 0,003 s | 2026-11-30 | Consola (`access.log`) |
| Acceso: `POST` aceptado (302) | n = 10 · mediana 1,84 s · máximo 6,20 s · 3 sobre 2 s | 2026-11-30 | Consola (`access.log`) |
| Acceso: `POST` rechazado (200) | n = 26 · mediana 1,18 s · máximo 2,50 s | 2026-11-30 | Consola (`access.log`) |
| Acceso: `POST` rechazados sobre el total de `POST` | 26 de 36 (72 %) | 2026-11-30 | Consola; porcentaje: cálculo |
| Respuestas 502 en la ventana | 1 | 2026-11-30 | Consola (`access.log`) |

### Medición final (05-06) · ventana desde 2026-12-01 17:11:35 UTC, ≈ 1,71 días, `v14.5-abono-edicion`

Lectura ≈ 10:10 UTC del 2026-12-03 [inferido]. Mismo método que la 05-00; mediana siempre, p95 y máximo solo con n ≥ 20 (D4). Detalle en [bitacora-05-06-cierre](../99_bitacora/epica-05-rendimiento/bitacora-05-06-cierre.md).

| Métrica | 05-00 | 05-06 | Fecha de medición | Fuente |
| :------ | :---- | :---- | :---------------- | :----- |
| Peticiones (sin estáticos) · 499 | 3.518 · 16 | 457 · 3 (2 nuevo pedido, 1 listado); no concluyente | 2026-12-03 | Consola (`access.log`) |
| Detalle de pedido: mediana · p95 · máx (n) | 0,114 · 0,392 · 2,2 (969) | 0,111 · 0,295 · 0,464 (136) | 2026-12-03 | Consola |
| Listado | 0,105 · 0,827 · 5,659 (884) | 0,154 · 0,735 · 6,905 (105); diferencia de mediana observada, no concluyente | 2026-12-03 | Consola |
| Trabajo semanal | 0,145 · 0,739 · 1,906 (144) | 0,120 · 0,312 · 0,658 (21) | 2026-12-03 | Consola |
| Panel | 0,442 · 1,792 · 5,288 (62) | 0,213 · no comparable (9) | 2026-12-03 | Consola |
| Formulario de pago con pedido | parte de 0,120 · 1,114 · 6,643 (87, suma) | 0,140 · no comparable (13) | 2026-12-03 | Consola |
| Estadísticas, detalle de pago, formulario sin pedido | 1 · 3 · 7 peticiones | 0 peticiones (sin datos) | 2026-12-03 | Consola |
| Arranques en la ventana | 35 | 3 (05-02, 14-06 y uno suelto el 2026-12-02 13:22:13 UTC); `aplicacion_lista` no informado | 2026-12-03 | Consola (`server.log`) |
| Desconexiones en `server.log` | — | 2026-12-02: 3 / 3 / 3 (broken pipe / SIGPIPE / write error) | 2026-12-03 | Consola |
| CPU del Dashboard | 0 % · 5 % | 0 % · 3 % (3,41 s) | 2026-12-03 | Panel |
| `access.log` más antiguo | — | 2026-11-01 18:24:22 UTC (la ventana de la 05-00 ya no se puede releer completa) | 2026-12-03 | Consola |
