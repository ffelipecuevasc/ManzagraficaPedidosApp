# Bitácora 05-01 · Análisis previo: reducción del arranque en frío

- **Fecha:** 2026-11-30 (hora de Chile)
- **Agente:** Claude Code (Opus 5.5)
- **Estado:** análisis previo, **solo documentos**. Sin código, sin migraciones, sin commit, etiqueta ni despliegue. No se consultó producción ni la réplica; no se leyó ningún respaldo ni `.env`.
- **Rótulos:** **[doc]** está escrito en un documento del repositorio (se cita); **[consola]** cifra que el desarrollador sacó de producción y entregó en la 05-00 (el agente no vio la salida cruda); **[código]** leído por el agente en el repositorio hoy; **[inferido]** conclusión del agente, no comprobada.
- **Privacidad:** solo conteos y tiempos; sin IP, cadena de consulta ni datos de clientes (AUD-04-003).
- **Corrección del 2026-12-01 (desarrollador; tachado sin borrar, como en las bitácoras anteriores con correcciones):** la premisa «nadie midió la carga de Django en el servidor» es **falsa**. uWSGI escribe en `server.log`, en cada arranque, `WSGI app 0 … ready in N seconds` (resolución de 1 s). [Consola, 2026-12-01; `server.log` del 2026-01-13 al 2026-11-30]: **174 arranques, mediana 1 s, 85 % ≤ 2 s**; desde el 2026-10-28, 33 de 35 ≤ 2 s. Detalle y reparto en la iteración, sección «Corrección de la premisa», y en [bitacora-05-01](bitacora-05-01.md).

## 1. Qué se leyó y qué no

**Leído:** `AGENTS.md`; `definicion-epica-05.md`; `evidencia-05-00.md`; `bitacora-05-00-cierre.md`; `bitacora-05-00-correccion.md` (secciones del reparto Django/plataforma); `linea-base-produccion.md`, sección 10; `auditoria-tecnica.md` (AUD-01-011, AUD-04-002, AUD-04-005, AUD-05-032, AUD-05-035 y notas de la 05-00); `registro-pendientes.md` (iteración activa y próximo hito); `decisiones.md` (RDA-004, 007, 014, 021, 022); `plan-de-trabajo.md`, 5.1 y 7.6; `docs/operacion/despliegue.md` (Reload, «Detectar reinicios», observación tras hibernación); `PedidosApp/settings.py`, `PedidosApp/wsgi.py` e importaciones de `pedidos/`.

**No leído o no visto:**

- `_planificacion/README.md` y `bitacora-05-00.md` (consolidada) completos: se usaron a través del cierre y la corrección, que prevalecen sobre ella. La plantilla de iteración se toma de las iteraciones previas de la épica.
- RDA-025 solo por su título y por `AGENTS.md`: la 05-01 no usa Playwright (no toca pantallas).
- **El archivo WSGI que usa PythonAnywhere** (vive en el servidor, `/var/www/…_wsgi.py`, según la práctica de la plataforma [inferido]): ~~no consta si importa `PedidosApp/wsgi.py` o arma la aplicación por su cuenta.~~ **Nota 2026-12-06 (dicha por el desarrollador, que lo vio en producción; no verificada por el agente):** **no importa `PedidosApp/wsgi.py`**: arma la aplicación por su cuenta (agrega la ruta del proyecto a `sys.path`, carga el `.env` con `load_dotenv` y fuerza `DJANGO_SETTINGS_MODULE`). Ver [archivo-wsgi-servidor.md](../../../docs/operacion/archivo-wsgi-servidor.md). Esto decide dónde puede ir una medición de arranque (sección 3, palanca P2).
- **Las 35 horas de arranque, las primeras respuestas bloque por bloque y el formato real de las líneas de `server.log`:** nunca se pegaron (evidencia-05-00, A2 y D1/D2).
- ~~**Ninguna medición del tiempo de carga de Django en el servidor.** La cifra «≈ 2 s» es **[inferido]** desde la corrección de la 05-00 (`bitacora-05-00-correccion.md:66-67`); no hay comando ni salida que la respalde.~~ **Corregido el 2026-12-01:** la medición existía en `server.log` (`ready in N seconds` de uWSGI); mediana 1 s en 174 arranques [consola].

**Lo que puede estar desactualizado:** el «antes» de la 00-06 (importar `pedidos.urls` de 1.029,0 a 26,3 ms) es **local**, del 2026-10-25 (AUD-01-011), anterior a 04-05, 04-07 (`nh3`), 04-08, 04-09 y 14-04. La plantilla de PythonAnywhere sobre hibernación se cita del plan (`plan-de-trabajo.md:31` y `:446`) y de RDA-004, no de la documentación vigente de la plataforma.

## 2. Evidencia de partida (05-00) [consola, 2026-10-28 a 2026-11-30]

| Dato | Valor | Fuente |
| :--- | :---- | :----- |
| Arranques (`Starting uWSGI`) | 35 | `linea-base-produccion.md`, sección 10 |
| …con clic de recarga | 22; 16 con petición en 5 min: primera respuesta **mediana 0,50 s** (0,10 a 1,08 s) | ídem |
| …solos (sin clic) | **13**, ≈ 1 cada 2,6 días [inferido: 34 días / 13] | ídem |
| …solos con espera visible | 9: 5,00 · 5,21 · 5,29 · 5,51 · 5,66 · 6,12 · 6,25 · 6,97 · 7,97 s; **mediana 5,66 s**. 5 de los 9 fueron 499: **son mínimos** | ídem |
| …solos sin espera visible | 4 (0,84 · 1,72 · 0,10 · un 502 de 0,00 s). Tres de ellos por el orden de término de `access.log` [dicho] | evidencia-05-00, D2 |
| …solos que fallaron al primer intento | **6 de 13** (5 × 499, 1 × 502) | ídem |
| Caso aparte | 56,8 s el 2026-11-23, `GET` al listado con 302, no primera petición; **sin explicar** | ídem |
| Reparto de la espera | ~~Django ≈ 2 s; el resto, la plataforma al despertar~~ **Carga (`ready in`): mediana 1 s, 85 % ≤ 2 s (174 arranques); la petición llega ≈ 3 a 4 s antes de `Starting uWSGI`** (corrección del 2026-12-01) | ~~**[inferido]**, AUD-05-032~~ **[consola]** para la carga; **[inferido]** para el reparto (2026-11-06 y 2026-11-30) |

**Lectura [inferido]:** los arranques con clic muestran que, cuando el proceso ya está cargado antes de que llegue el usuario, la primera respuesta cuesta 0,50 s. En un arranque solo, el usuario paga **todo**: el despertar de la plataforma, el arranque de uWSGI, la carga de Django y la primera respuesta. ~~Hoy no hay forma de separar esas partes con los registros existentes: `server.log` dice cuándo **empezó** uWSGI, pero no cuándo **terminó** de cargar Django.~~ **Corregido el 2026-12-01:** sí se pueden separar; `server.log` también dice cuánto tardó uWSGI en cargar la aplicación (`ready in N seconds`).

## 3. Palancas dentro de RDA-004 (un worker, una tarea diaria) y RDA-007

Inventario de importaciones **[código, hoy]**: a nivel de módulo, `pedidos/` solo importa Django y la biblioteca estándar (`uuid`, `hashlib`, `ipaddress`, `subprocess`, `tempfile`, `glob`, `codecs`). WeasyPrint (`views.py:1111`) y `nh3` (`sanitizar.py:28`) ya están diferidos. `settings.py` importa `dotenv`, `dj_database_url` y `django.utils.csp`, todos livianos [inferido]. **No queda una importación pesada evidente que diferir.**

| # | Palanca | Qué hace | Cuánto recorta | Riesgo | Reversible | Cómo se verifica |
| :- | :------ | :------- | :------------- | :----- | :--------- | :--------------- |
| P1 | Confirmar 00-06 e inventariar importaciones (plan 5.1) | Medir en local con `python -X importtime` y el tiempo de `django.setup()` + carga de `PedidosApp.urls`; documentar | **≈ 0** en el código actual [inferido: ya no hay pesadas]; deja la cifra local del costo de Django | Nulo (solo medir) | Sí | Cifra local antes/después, repetible |
| P2 | Línea de registro al terminar de cargar Django | Escribir en `server.log` «aplicación lista en X s» (desde el inicio del proceso) | **0 s**: no acelera; **mide** la parte de Django en cada arranque real | Bajo: una línea `logging` en el arranque; si el WSGI del servidor no pasa por `PedidosApp/wsgi.py`, hay que ponerla en otro lado (`apps.py` `ready()`) | Sí (retroceso de etiqueta) | Día 0: la línea aparece tras el Reload; después, cada arranque solo deja su cifra sin esperar (lectura a demanda) |
| P3 | Precarga de URL y plantillas al arrancar | Forzar en el arranque lo que Django carga en la primera petición (resolver de URL, plantilla base) | En arranque **solo**: **0** (el usuario ya está esperando el arranque; solo se mueve el costo) [inferido]. En arranque **con clic**: hasta parte de los 0,50 s | Bajo | Sí | Primera respuesta tras Reload (día 0) |
| P4 | Quitar aplicaciones o middleware sin uso | Recortar `INSTALLED_APPS`/`MIDDLEWARE` | Milisegundos [inferido]; el admin y `humanize` se usan [código: admin con 6 peticiones en la ventana] | Medio: cambia configuración | Sí | Cifra local de P1 |
| P5 | Aceptar y documentar el límite (plan 5.1) | Escribir en `docs/operacion/` qué es la hibernación, cuánto cuesta (5,66 s, 6 de 13) y qué no se puede corregir con código | 0 s | Nulo | Sí | Revisión del documento |
| P6 | «Mantener despierto» con peticiones periódicas | Una petición cada pocos minutos para que no hiberne | Toda la parte de plataforma, si funciona | **Alto**: la tarea programada es **una diaria** (RDA-004), así que no alcanza; un servicio externo infringe la lista blanca/RDA-004; puede ir contra las condiciones del plan gratuito [no verificado] | — | **Decisión del desarrollador; fuera de la 05-01** |
| P7 | Plan de pago | Elimina la hibernación (`plan-de-trabajo.md:617`) | Toda la parte de plataforma | Costo mensual; cambia RDA-004 | Sí | **Decisión del desarrollador** (plan, 7.6) |

**Techo [inferido]:** P1 a P4 tocan solo la parte de Django (~~≤ ≈ 2 s, cifra no medida~~ **mediana 1 s según `ready in` de uWSGI, corrección del 2026-12-01 [consola]**). Con el código actual, P1 y P4 casi no tienen margen; P3 no ayuda al arranque solo. **La palanca útil de la 05-01 es medir (P1, P2) y documentar (P5);** la parte de la plataforma solo se elimina con P6 o P7, que no son de esta iteración.

## 4. Contradicciones con las decisiones vigentes

1. **«Confirmar el efecto de 00-06 comparando tiempos de inicialización registrados antes y después» (plan 5.1)** ~~no se puede hacer con registros de producción: la 00-06 se desplegó el 2026-10-23 [doc] y la ventana de la 05-00 empieza el 2026-10-28; no consta ningún registro del servidor anterior con tiempo de carga. Solo existe la cifra local de la 00-06.~~ **Corregido el 2026-12-01:** `server.log` tiene `ready in N seconds` desde el 2026-01-13, antes y después de la 00-06; la cola de ≥ 3 s está repartida de enero a noviembre [consola]. Ver en [bitacora-05-01](bitacora-05-01.md) por qué esa línea no refleja la 00-06. Propuesta: confirmar en local con el mismo método y declarar el límite.
2. **Numeración (RDA-014):** 05-04 y 05-05 no se reasignan. Si algo se separa de la 05-01 (por ejemplo, P2 como iteración propia de instrumentación), la nueva sería la **05-07**. Recomiendo no separar: P2 es el instrumento de la propia 05-01.
3. **Verificación frente a RDA-021:** con ≈ 1 arranque solo cada 2,6 días, el día 0 (que tiene un Reload **con clic**) **no** mostrará ningún arranque solo. Esperar días para verlos está prohibido. Salidas: (a) el criterio de la 05-01 se cumple con la cifra **local** y con que la línea de P2 aparezca en el Reload del día 0; (b) los arranques solos posteriores se leen **a demanda** o en la 05-06, sin bloquear el cierre.
4. **Alcance de la definición («diferir otras importaciones pesadas»)** presupone que quedan; el inventario de hoy no encuentra ninguna [código]. La redacción debe decir «inventariar y, si aparece alguna, diferirla».
5. **AUD-05-032 (Media)** va a la 05-01 por **excepción explícita a la RDA-022** (decisión del 2026-11-30 [doc]); no es contradicción, pero la 05-01 no puede «resolverla» si la parte grande es de plataforma: su estado esperable al cierre es «acotado y documentado», no «resuelto».
6. **«Un despliegue, un propósito» (RDA-007):** P2 (medir) y P3/P4 (cambiar arranque) en el mismo despliegue son el mismo tema (arranque) [inferido]; no mezclan fases.

## 5. Premisas sin respaldo y dudas abiertas

- **«Django carga en ≈ 2 s»:** ~~inferida, sin medición en el servidor. P2 la convierte en dato.~~ **medida por uWSGI (corrección del 2026-12-01): mediana 1 s [consola].** P2 le agrega resolución de décimas y una fuente propia.
- **Que la diferencia (≈ 3,7 s de mediana) sea «despertar de la plataforma»:** inferido por resta. **2026-12-01:** en dos casos (06-nov y 30-nov) la petición llega ≈ 3 a 4 s antes de `Starting uWSGI` [inferido].
- **El caso de 56,8 s:** sin explicar; queda fuera de la 05-01 salvo que P2 lo ilumine.
- **AUD-05-035:** los arranques del 2026-10-27 sin clic; no bloquea.
- **Si el WSGI de PythonAnywhere usa `PedidosApp/wsgi.py`:** ~~`PENDIENTE_DESARROLLADOR` (decide dónde va P2).~~ **Respondido el 2026-12-06 (dicho por el desarrollador):** no lo usa; ver la nota de la línea 18.
- **Si hay `__pycache__` escribible en el servidor** (sin él, cada arranque recompila): no consta [inferido como posible causa menor].
- **Si mantener despierta la app infringe las condiciones del plan gratuito:** no verificado; no se propone.
- **Qué ve el usuario en los 6 primeros intentos fallidos** (499 = el navegador cortó): no consta si fue un clic impaciente o un límite del proxy.

## 6. Decisiones que se piden antes de redactar

Respondidas por el desarrollador el 2026-11-30, todas con la opción recomendada:

| # | Decisión |
| :- | :------- |
| D1 | Alcance: medir + documentar (P1, P2, P5); sin P3 ni P4 |
| D2 | Verificación: cifra local + día 0; arranques solos a demanda o en la 05-06, sin bloquear |
| D3 | P6 y P7 fuera; solo se documentan como decisiones del desarrollador |
| D4 | P2 va en `pedidos/apps.py`, `ready()` |

Redacción: [iteracion-05-01](../../10_epicas/epica-05-rendimiento/iteracion-05-01-arranque-en-frio-medido-y-documentado.md). Documentos alineados: `definicion-epica-05.md` y `registro-pendientes.md`. No se editó ningún documento protegido.
