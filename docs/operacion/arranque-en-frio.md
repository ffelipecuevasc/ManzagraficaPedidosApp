# Arranque en frío

Qué pasa cuando la aplicación se despierta, cuánto cuesta, qué parte depende del código y qué parte no, y cómo leerlo en el registro del servidor. Sirve para no volver a perseguir un límite que es de la plataforma.

- **Creado en:** iteración 05-01 (2026-12-01).
- **Lo usa:** el desarrollador. Los agentes no acceden a PythonAnywhere.
- **Fuentes:** **[consola]** cifra que el desarrollador sacó de producción; **[local]** medida por el agente en su equipo; **[doc]** escrita en otro documento del repositorio; **[inferido]** conclusión no comprobada.

## 1. Qué es un arranque en frío

En el plan gratuito, PythonAnywhere **hiberna** la aplicación tras un rato sin visitas y la vuelve a levantar cuando llega alguien (RDA-004). También la reinicia un **Reload** del panel. Cada vez que el proceso arranca desde cero pasa por cuatro tramos:

| # | Tramo | Qué pasa | Depende del código |
| :- | :---- | :------- | :----------------- |
| 1 | Despertar | La plataforma recibe la petición y decide levantar el proceso | No |
| 2 | Arranque de uWSGI | uWSGI empieza (`*** Starting uWSGI`) y prepara Python | No |
| 3 | Carga de la aplicación | uWSGI ejecuta el archivo WSGI: Python importa Django, lee `settings.py`, carga las aplicaciones (`ready()`) y el middleware | **Sí** |
| 4 | Primera petición | Django importa las URL y las vistas (la primera vez), atiende la vista y responde | **Sí** |

- **Con clic de Reload**, los tramos 1 a 3 ocurren **antes** de que llegue el usuario: solo paga el 4.
- **En un arranque solo** (tras hibernar), el usuario que despierta la aplicación **espera los cuatro**.

## 2. Cifras de producción

### 2.1 Arranques de la ventana de la 05-00 [consola, 2026-10-28 a 2026-11-30]

| Dato | Valor |
| :--- | :---- |
| Arranques (`Starting uWSGI`) | 35 |
| Con clic de recarga | 22; 16 con petición en 5 min: primera respuesta **mediana 0,50 s** (0,10 a 1,08 s) |
| Solos | 13; ≈ 1 cada 2,6 días [inferido] |
| Solos con espera visible | 9, de 5,00 a 7,97 s, **mediana 5,66 s** (5 de esos 9 fueron 499: son mínimos) |
| Solos que fallaron al primer intento | **6 de 13** (5 × 499 y 1 × 502) |
| Caso aparte | 56,8 s el 2026-11-23, no era la primera petición de un arranque; sin explicar |

Fuente: `_planificacion/00_producto/linea-base-produccion.md`, sección 10, y `evidencia-05-00.md`.

### 2.2 Carga de la aplicación según uWSGI [consola, 2026-12-01; `server.log` del 2026-01-13 al 2026-11-30]

uWSGI escribe en cada arranque `WSGI app 0 (mountpoint='') ready in N seconds …`: el tiempo del tramo 3, en **segundos enteros**.

| `ready in` | 0 s | 1 s | 2 s | 3 s | 4 s | 5 s | 6 s | 8 s | 13 s | 53 s | Total |
| :--------- | --: | --: | --: | --: | --: | --: | --: | --: | ---: | ---: | ----: |
| Arranques | 3 | 87 | 58 | 14 | 6 | 2 | 1 | 1 | 1 | 1 | **174** |

- **Mediana 1 s; 148 de 174 (85 %) ≤ 2 s.**
- **Desde el 2026-10-28: 33 de 35 ≤ 2 s**; los otros dos, de 3 s (2026-11-06 y 2026-11-19).
- La cola de ≥ 3 s (26 casos) está repartida de enero a noviembre, no solo antes de la 00-06.
- El 2026-10-27 hubo una carga de 8 s, el día de los arranques sin clic de AUD-05-035 [consola]; podría explicar la espera que se atribuyó a recargas del cliente [inferido].
- **Por qué la 00-06 no se ve en esta cifra [inferido, comprobado en local, sección 3]:** la 00-06 difirió WeasyPrint, que se cargaba al importar las vistas. Las vistas se importan en la **primera petición** (tramo 4), no al ejecutar el archivo WSGI (tramo 3). `ready in` nunca contó esa importación.

### 2.3 Reparto de la espera de un arranque solo [inferido, casos del 2026-11-06 y del 2026-11-30]

| Tramo | Duración aproximada |
| :---- | :------------------ |
| 1. Despertar (la petición llega antes de `Starting uWSGI`) | ≈ 3 a 4 s |
| 2 + 3. Arranque de uWSGI y carga de la aplicación | ≈ 1 a 2 s |
| 4. Vista | casi nada |

**Lectura:** de una espera típica de 5,66 s, la parte que depende del código es ≈ 1 a 2 s. El resto es la plataforma.

## 3. Reparto medido en local (05-01) [local]

Equipo del desarrollador (Windows, Python 3.13.0), 2026-12-01. Cada repetición es un proceso nuevo que importa `PedidosApp/wsgi.py` como lo hace uWSGI y después `PedidosApp.urls` como en la primera petición; 1 calentamiento que no cuenta y 10 repeticiones. **Son cifras de otro equipo:** sirven para el orden de magnitud y para comparar antes y después, no como cifra del servidor.

| Tramo (local) | Antes: mediana / máximo | Después: mediana / máximo |
| :------------ | :---------------------- | :------------------------ |
| Archivo WSGI completo (lo que cuenta `ready in`) | 556 / 637 ms | 525 / 678 ms |
| …de eso, `django.setup()` | 189 / 210 ms | 165 / 233 ms |
| …de eso, cargar el middleware | 7,0 / 13,5 ms | 7,2 / 13,0 ms |
| Importar `PedidosApp.urls` y las vistas (primera petición) | 11,8 / 18,3 ms | 11,0 / 13,7 ms |
| `django.setup()` + importar `PedidosApp.urls` (criterio 1) | 200,4 / 226,4 ms | 176,5 / 243,6 ms |
| Línea `aplicacion_lista` | no existe | **0,15 s** (0,13 a 0,21 s), una por proceso |

- **El costo de la línea es 0,03 ms** (mediana de 1.000 llamadas con el registro real) e importar el paquete `pedidos` pasó de 0,5 a 0,4 ms. Entre corridas, las cifras de arriba varían ± 30 ms por el equipo: la diferencia antes/después es ruido, no efecto de la línea.
- **El resto del archivo WSGI (≈ 350 ms)** es importar las piezas de Django que usa `get_wsgi_application()` (manejador WSGI, URL, respuestas HTTP, señales). No es código de `pedidos`.
- **Ni las URL ni las vistas se cargan al ejecutar el archivo WSGI**, y WeasyPrint no se carga ni siquiera después de importar las URL (10 de 10). La 00-06 sigue vigente.
- **Ninguna importación de `pedidos/` ni de `settings.py` pesa más de 50 ms** (`python -X importtime manage.py check`, mediana de 3 corridas): las mayores propias son `pedidos.forms` y `pedidos.views`, ≤ 6 ms acumulados; la mayor de terceros, `dj_database_url`, de 7 a 13 ms según la corrida. No hay nada que diferir.
- **`aplicacion_lista` empieza ≈ 12 ms después de que empieza `django.setup()`** (cuando Django configura el registro) y termina antes del middleware: por eso mide 0,15 s de los 0,53 s del archivo WSGI.

**Relación con `ready in` (regla para leer producción):** la línea de la aplicación nace cuando uWSGI ya empezó a ejecutar el archivo WSGI y termina antes que él, así que **siempre da un valor ≤ al tiempo real que mide uWSGI en `ready in N seconds`**. Su aporte no es una cifra nueva del total, sino **la resolución de décimas** (se escribe con dos decimales; uWSGI da segundos enteros) y que la cifra sale de la propia aplicación.

## 4. Qué mide cada línea de `server.log`

| Línea | Quién la escribe | Qué mide | Resolución |
| :---- | :--------------- | :------- | :--------- |
| `*** Starting uWSGI …` | uWSGI | Hora en que uWSGI empieza (tramo 2) | 1 s (prefijo de hora) |
| `🔵 nivel=INFO registrador=pedidos.apps … mensaje="aplicacion_lista segundos=X.XX"` | La aplicación (desde la 05-01) | Segundos desde que Python importó el paquete `pedidos` hasta que Django terminó `PedidosConfig.ready()` | décimas (escrita con dos decimales) |
| `WSGI app 0 (mountpoint='') ready in N seconds …` | uWSGI | Segundos que tardó en ejecutar el archivo WSGI (tramo 3 completo) | segundos enteros |

**Orden esperado:** `Starting uWSGI` → `aplicacion_lista` → `ready in`. La línea de la aplicación sale **antes** que la de uWSGI porque `ready()` corre mientras uWSGI todavía está cargando el archivo WSGI.

**Qué queda fuera de `aplicacion_lista`:** su cuenta empieza cuando Python importa `pedidos/__init__.py`. Eso ocurre cuando Django configura el registro (`settings.LOGGING` apunta a `pedidos.registro`), **después** de importar Django y de leer `PedidosApp/settings.py`. Quedan fuera: el arranque de uWSGI, importar Django, leer `settings.py`, cargar el middleware (después de `ready()`) y la primera petición (URL y vistas).

**Por eso `aplicacion_lista` siempre mide una parte de `ready in`** y debe dar un valor menor o igual que el tiempo real que mide uWSGI. Como uWSGI escribe segundos enteros, la comparación válida es `aplicacion_lista < ready_in + 1` [inferido: no consta si uWSGI redondea o trunca]. Un `ready in 0` significa menos de un segundo.

**Qué aporta la línea nueva:** resolución de décimas en vez de segundos enteros, y una cifra que sale de la propia aplicación, que se puede probar en local y no depende del formato de uWSGI. **No reemplaza a `ready in`:** se leen juntas.

**Registrador:** la línea sale con `registrador=pedidos.apps` (cada módulo usa `logging.getLogger(__name__)`, `pedidos/registro.py`). Su nivel lo gobierna el registrador `pedidos`, configurado en `INFO` en `settings.LOGGING`; no se tocó `settings.py`.

**También corre fuera del servidor.** Django llama a `ready()` una vez por proceso: en cada arranque del worker, pero también en cada orden de `manage.py` (`check`, `migrate`, `test`, `runserver`…). En la consola de PythonAnywhere verás la línea al correr `check --deploy`: es del proceso de la consola, no del worker, y no va a `server.log`. Con `runserver` en local sale dos veces al arrancar (el proceso que vigila los cambios y el que atiende) y una más en cada recarga automática.

**Si el cálculo falla**, la aplicación arranca igual y deja `🟡 nivel=WARNING registrador=pedidos.apps … mensaje="aplicacion_lista sin_cifra error=<tipo>"`.

## 5. Cómo leerlo en producción (solo lectura)

**[PA · Bash]** Define `DESDE_CL` en hora de Chile, como en `despliegue.md`, 3.6:

```bash
S=/var/log/manzagrafica.pythonanywhere.com.server.log
DESDE_CL="2026-12-01 00:00:00"
echo "$DESDE_CL" | grep -qE '^[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}$' && echo "DESDE_CL válido"
for f in "$S" "$S".*; do [ -f "$f" ] && zcat -f "$f"; done \
  | grep -aE '^20[0-9]{2}-[0-9]{2}-[0-9]{2} [0-9:]{8} .*(\*\*\* Starting uWSGI|WSGI app 0 .*ready in [0-9]+ seconds|aplicacion_lista)' \
  | awk -v d="$DESDE_CL" 'substr($0,1,19) >= d' \
  | sort -s -k1,2 \
  | awk '
      function seg(h) { return substr(h,12,2)*3600 + substr(h,15,2)*60 + substr(h,18,2) }
      function dif(t) { if (t == "") return "-"; x = seg(t) - seg(ini); if (x < 0) x += 86400; return "+" x "s" }
      function fin() { if (ini == "") return
        print ini " | ready_in=" (r == "" ? "-" : r "s") " | aplicacion_lista=" (a == "" ? "-" : a) " | lista_a=" dif(hl) " | ready_a=" dif(hr) }
      { h = substr($0,1,19) }
      /\*\*\* Starting uWSGI/ { fin(); ini = h; r = ""; a = ""; hl = ""; hr = ""; next }
      /ready in [0-9]+ seconds/ { s = $0; sub(/.*ready in /, "", s); sub(/ seconds.*/, "", s); r = s; hr = h; next }
      /aplicacion_lista segundos=/ { s = $0; sub(/.*aplicacion_lista segundos=/, "", s); sub(/[^0-9.].*/, "", s); a = s "s"; hl = h; next }
      /aplicacion_lista sin_cifra/ { a = "sin_cifra"; hl = h; next }
      END { fin() }'
```

- **Solo imprime horas y cifras**, nunca la línea del registro. Recorre también los archivos rotados (`zcat -f` lee los comprimidos y los normales) y los ordena por hora antes de unir las líneas.
- **Una fila por arranque:** `inicio` (hora de `Starting uWSGI`, del prefijo de la línea) | `ready_in` (uWSGI) | `aplicacion_lista` (la aplicación) | `lista_a` y `ready_a` (segundos desde `Starting uWSGI` hasta la línea de la aplicación y hasta la de `ready in`, según el prefijo de hora, con resolución de 1 s).
- **La hora sale del prefijo de cada línea, que está en hora de Chile.** El banner `*** Starting uWSGI … on [Tue Dec  2 01:00:26 2026] ***` trae entre corchetes su hora interna en **UTC**: el comando no la usa.
- **Probado** el 2026-12-01 en el equipo del agente contra un `server.log` armado con el **formato real** que entregó el desarrollador [consola]: banner de `Starting uWSGI` con hora UTC, `WSGI app 0 (mountpoint='') ready in N seconds on interpreter … pid: 1 (default app)`, líneas de la aplicación con emoji y `clave=valor`, otras líneas de uWSGI (una con una dirección IP inventada), un archivo rotado y uno comprimido. Unió bien 6 arranques (uno anterior a la 05-01, uno con `sin_cifra`, uno fallido sin `ready in`), cruzó la medianoche, respetó `DESDE_CL` y **no imprimió ninguna IP, `pid` ni dirección del intérprete**. **No probado en el servidor.**

**Cómo leer una fila:**

| Ves | Significa |
| :-- | :-------- |
| `ready_in=1s`, `aplicacion_lista=0.84s` | Normal: la aplicación midió 0,84 s dentro de ≈ 1 s de uWSGI |
| `aplicacion_lista` ≥ `ready_in` + 1 | No debería pasar: revisa que las dos líneas sean del mismo arranque |
| `ready_a` mucho mayor que `ready_in` | uWSGI tardó en **empezar** a cargar la aplicación después de `Starting uWSGI` (tramo 2): no es código. Así se lee el registro de despliegues del 2026-11-19, que anota de 7 a 27 s entre «Starting» y «listo» [doc] |
| `aplicacion_lista=-` | Arranque anterior a la 05-01, o la aplicación no llegó a cargar (busca un error en esa hora) |
| `ready_in=-` con `aplicacion_lista` con cifra | El formato de la línea de uWSGI no es el esperado: avisa con el texto desde «WSGI app 0» hasta «seconds» |
| `aplicacion_lista=sin_cifra` | El cálculo falló; la aplicación arrancó igual. Avisa |

**Espera del usuario en un arranque solo:** compara la hora de `Starting uWSGI` con la de la primera petición de `access.log` después de esa hora (la petición que despertó la aplicación entra antes de `Starting uWSGI`). La diferencia es el tramo 1.

## 6. Qué no se corrige con código

- **El despertar (tramo 1), ≈ 3 a 4 s [inferido]:** ocurre antes de que exista el proceso. Ningún cambio en la aplicación lo toca.
- **Los 499 y 502 del primer intento** (6 de 13 arranques solos): el navegador o el proxy cortan mientras la plataforma despierta.
- **La hibernación misma:** está en el plan gratuito y no se desactiva (RDA-004; plan de trabajo, 5.1).

Lo que sí depende del código (tramos 3 y 4) ya es chico: mediana 1 s en el servidor y las cifras locales de la sección 3. La 05-01 **no encontró** importaciones pesadas por diferir.

## 7. Salidas de plataforma (decisión del desarrollador, fuera de la 05-01)

Ninguna se implementa (D3). Quedan escritas para decidir con datos.

| Salida | Qué resuelve | Costo | Riesgo |
| :----- | :----------- | :---- | :----- |
| **«Mantener despierta»** con peticiones periódicas | El tramo 1 y los 499 del primer intento, mientras funcione | Sin costo en dinero | **Alto.** La tarea programada es **una diaria** (RDA-004): no alcanza para evitar la hibernación. Un servicio externo que haga las peticiones queda fuera de la lista blanca y de RDA-004. Puede ir contra las condiciones del plan gratuito [no verificado]. Gasta CPU diaria y llena `access.log` |
| **Plan de pago** | Elimina la hibernación, amplía el disco, permite varias tareas programadas y libera el acceso saliente (plan de trabajo, 7.6) [doc] | Mensual. **Precio vigente: `PENDIENTE_DESARROLLADOR`** (verificar en la página de precios de PythonAnywhere; no se copia aquí una cifra sin fuente) | Cambia RDA-004 (requiere una RDA nueva). Sigue siendo un solo worker si no se contratan más |

Criterios del plan de trabajo para reconsiderar el plan de pago (7.6) [doc]: el arranque en frío sigue afectando la operación diaria pese a las optimizaciones; hace falta más de una tarea programada; la expiración silenciosa ocurre alguna vez; se requiere acceso saliente.

## 8. Cuándo volver a mirar

- **Día 0 de cada despliegue:** una fila con `aplicacion_lista` (evidencia de la 05-01, paso B6).
- **A demanda o en la 05-06:** los arranques solos, con el comando de la sección 5 y `access.log`. No se espera a que ocurran (RDA-021).
- **Si un arranque pasa de 5 s en `ready_in`**, busca en `server.log` qué pasó en ese minuto antes de tocar el código.
