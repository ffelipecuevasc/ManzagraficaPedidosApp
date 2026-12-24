# Arranque en frío

Qué pasa cuando la aplicación se despierta, cuánto cuesta, qué parte depende del código y qué parte no, y cómo leerlo en el registro del servidor. Sirve para no volver a perseguir un límite que es de la plataforma.

- **Creado en:** iteración 05-01 (2026-12-01). **Actualizado** el mismo día con el día 0 (secciones 2.4, 4 y 5). **Actualizado el 2026-12-15** con el día 0 de la 07-01 (secciones 2.5, 3 y 8) y, el mismo día, con la medición local de la 07-02 (sección 3). **Actualizado el 2026-12-16** con el día 0 de la 07-02 (secciones 2.6, 3 y 8) y, el mismo día, con `ready_in` y la corrección del «≈ 18 ms esperado» (sección 2.6). **Actualizado el 2026-12-17** con el día 0 de la 07-03 en el servidor (secciones 2.7, 3 y 8). **Actualizado el 2026-12-22** con el día 0 de la 08-02, la 08-03 y la 08-04 (secciones 2.9, 3 y 8). **Actualizado el 2026-12-23** con el día 0 de la 08-05, parte B (secciones 2.9 y 8) y, el mismo día, con el de la 08-07 (sección 2.9). **Actualizado el 2026-12-24** con el día 0 de la 08-08 (sección 2.9).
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

**Advertencia del 2026-12-01:** este reparto usa la hora del prefijo de `Starting uWSGI`. El día 0 de la 05-01 mostró que las líneas de un arranque pueden compartir el prefijo aunque entre ellas haya ≈ 2 s (sección 2.4) [consola]. Si el prefijo es la hora en que se escribió el bloque [inferido], `Starting uWSGI` pudo empezar antes de lo que dice su prefijo, y entonces el tramo 1 sería más corto y los tramos 2 + 3 más largos. Para confirmarlo hay que comparar con la hora UTC que el banner trae entre corchetes. Queda para la 05-06 o para una lectura a demanda.

**Aclaración de zonas horarias (2026-12-01, 05-07 y 05-06):** el **prefijo** de cada línea de `server.log` está en **hora de Chile**; el **banner** `Starting uWSGI … on [ … ]` y `access.log` están en **UTC**. En noviembre y diciembre (horario de verano, UTC−3) el prefijo es el banner **menos 3 horas** [consola, 05-07]. Al cruzar un arranque de `server.log` con `access.log`, suma 3 horas al prefijo. Lo que sigue abierto es si, descontadas esas 3 horas, el prefijo y el banner difieren en segundos: lo mide la lectura de la 05-06 (`evidencia-05-06.md`, B0).

### 2.4 Día 0 de la 05-01 [consola, 2026-12-01]

Primer arranque con la línea nueva, después del Reload del despliegue `v5.1-arranque-medido`:

| Línea | Hora (prefijo) | Cifra |
| :---- | :------------- | :---- |
| `Starting uWSGI` | 10:12:48 | — |
| `aplicacion_lista` | 10:12:48 | **0,33 s** |
| `ready in` | 10:12:48 | **2 s** |

- **La línea mide una fracción de la carga:** 0,33 s de los ≈ 2 s de uWSGI. El resto es lo que la línea deja fuera por diseño: importar Django, leer `settings.py` y cargar el middleware (sección 4) [inferido]. En local la proporción fue parecida: 0,15 de 0,53 s [local].
- **Una de cada una**, también después de abrir las pantallas: la línea no se repite por petición [consola].
- **Las tres líneas llevan el mismo prefijo de hora** pese a `ready_in=2s`. Por eso el prefijo no sirve para medir tiempos *dentro* de un arranque [consola; la causa, que sea la hora de escritura del bloque, es inferida].
- En la consola, `migrate --plan` y `check --deploy` escribieron 1,08 y 0,20 s: son del proceso de la consola, no del worker [consola].

### 2.5 Día 0 de la 07-01 [consola, 2026-12-15]

Primer arranque con las vistas en el paquete `pedidos/views/`, después del Reload del despliegue `v7.1-vistas-modulos` (checkout hacia las 11:39, hora de Chile):

| Línea | Hora (prefijo) | Cifra |
| :---- | :------------- | :---- |
| `Starting uWSGI` | 11:44:14 (la única) | — |
| `aplicacion_lista` | — | **0,56 s** |
| `ready in` | — | **2 s** |

- **Arranques previos sin despliegue** [consola]: 0,49 s (2026-12-09), 0,60 s (12-13) y 0,69 s (12-14). Con el 0,33 s del 12-01 y el 0,60 s del despliegue de la 05-02 (mismo día), `aplicacion_lista` ha caído entre **0,33 y 0,69 s** en seis arranques. **La referencia de 0,33 s era una sola muestra y quedó vieja:** no sirve como umbral.
- **Lectura:** 0,56 s está dentro de ese rango y las vistas no se importan dentro de `aplicacion_lista` (sección 4), así que **el cambio no se nota en esta línea** [inferido].
- **Lo que sí mueve la 07-01 es la primera petición.** `python -X importtime manage.py check` en el servidor, una corrida [consola]: `pedidos.views` **56.065 µs acumulados (56,1 ms)**, con `panel` en 36.559 µs (el mayor) y el resto en ≈ 19 ms. En local, 14,7 ms antes y 19,9 ms después (sección 3). **Ningún módulo pasa de 50 ms; la suma del paquete sí.** El umbral de 50 ms venía de medidas locales y no consta una medición de producción anterior con que comparar [verificado en documentos]. Es una sola corrida de una consola con CPU limitada: sirve como orden de magnitud, no como valor fijo.
- **Aviso (`AGENTS.md`, sección 11):** un cambio que aumenta el tiempo de arranque en frío obliga a avisar al desarrollador. Se avisa en la bitácora de despliegue y en la entrega; queda como salvedad de la 07-01 en el registro de pendientes.

### 2.6 Día 0 de la 07-02 [consola, 2026-12-16]

Primer arranque con `pedidos/services/` y `pedidos/selectors/`, después del Reload del despliegue `v7.2-servicios-selectores` (checkout a las 08:57, hora de Chile). Se había dicho «~08:50»; vale el registro:

| Línea | Hora (prefijo) | Cifra |
| :---- | :------------- | :---- |
| `Starting uWSGI` | 08:58:57 (la única) | — |
| `aplicacion_lista` | — | **0,28 s** |
| `ready in` | — | **2 s** (`ready_in=2s`) [consola, 2026-12-16 a las 12:01] ~~**no informado**~~ |

- **`aplicacion_lista` 0,28 s es la cifra más baja de siete arranques medidos** (0,33, 0,60, 0,49, 0,60, 0,69, 0,56 y ésta): el rango pasa a **0,28 a 0,69 s**. Que sea menor se atribuye a una caché tibia: la consola acababa de importar Django seis veces antes del Reload [inferido]. **No se atribuye a la 07-02:** las vistas, los servicios y los selectores no se importan dentro de `aplicacion_lista` (sección 4), como se esperaba.
- **Lo que sí mueve la 07-02 es la primera petición.** `python -X importtime manage.py check` en el servidor, tres corridas antes (con `v7.1-vistas-modulos` desplegada) y tres después, en la misma consola y el mismo día [consola]. Acumulado de `pedidos.views`, en microsegundos:

| Serie | Corridas | Mediana |
| :---- | :------- | ------: |
| Antes (`v7.1-vistas-modulos`) | 42.223 · 14.452 · 13.747 | **14.452** (14,5 ms) |
| Después (`v7.2-servicios-selectores`) | 356.592 · 34.407 · 31.138 | **34.407** (34,4 ms) |
| `pedidos.forms` antes | mediana | 7.861 |
| `pedidos.forms` después | mediana | 7.176 (sin cambio) |

- **Aumento: +20,0 ms (+138 %) en la mediana de `pedidos.views`.** En local se midió +6,5 ms (23,4 → 29,9 ms, sección 3). ~~Con el factor ≈ 2,8 que dejó la 07-01 (56,1 ms en el servidor contra 19,9 ms en local) eran ≈ 18 ms [derivado]: es del mismo orden.~~ **Corregido el 2026-12-16: el «≈ 18 ms esperado» no tenía base.** El factor 2,8 salió de una sola corrida fría de la 07-01, y la mediana de `v7.1` en el servidor hoy es 14,5 ms, menor que la local (23,4 ms); no hay un factor servidor/local estable. El +20,0 ms equivale a ≈ 1,8 ms por cada uno de los 11 módulos nuevos, contra ≈ 0,6 ms en local [inferido]. Criterio relativo de la D10 de la iteración: **no bloquea**; se avisa. **La 07-03 sumará módulos (modelos por dominio): habrá que medir el `importtime` en su día 0, antes y después, en la misma consola.**
- **La primera corrida de «después» (356,6 ms) no cuenta como medida de régimen:** compila los `.pyc` de los 11 módulos nuevos [inferido]. Por eso se usa la mediana.
- **La salvedad de la 07-01 no se cierra, pero esta medición la matiza.** Aquella midió **56,1 ms en una sola corrida** (sección 2.5). La serie «antes» de hoy, con **la misma versión**, da una mediana de 14,5 ms (su primera corrida, 42,2 ms): los 56,1 ms no se reprodujeron. Que aquella fuera una primera corrida fría es [inferido]; el umbral de producción lo decide el desarrollador. Con tres corridas por serie, la mediana ordena la magnitud, no es una cifra fija.
- **Cuenta para los 100 s diarios de CPU de las consolas:** seis corridas de `importtime`. El contador de la consola marcó 0,00 s al inicio y 4,73 s (4 %) después de usarlas [dicho]; no se sabe qué contador era (pendiente del registro, 07-01).
- **Aviso (`AGENTS.md`, sección 11):** un cambio que aumenta el tiempo de arranque en frío obliga a avisar al desarrollador. Se avisa en la bitácora de despliegue y en la entrega.

### 2.7 La 07-03 (modelos por dominio): medido en local y, el día 0, en el servidor [local, consola]

La 07-03 parte `pedidos/models.py` en el paquete `pedidos/models/` (seis módulos más el `__init__.py`). **A diferencia de las vistas, los servicios y los selectores, los modelos se importan en `django.setup()`**, dentro de `PedidosConfig.ready()`: su costo **sí** cae en `aplicacion_lista` y en `ready in`. Y `python -X importtime` **no ve `pedidos.models`** (Django lo importa con `importlib.import_module`; comprobado en local con otro módulo): antes no deja ninguna línea; después deja una por cada uno de los seis submódulos. Por eso se mide también `import_models` (decisión P1, 2026-12-16): el tiempo que tarda `AppConfig.import_models` de la aplicación `pedidos`, con un script fuera del repositorio.

| Medida (local, 2026-12-16) | Antes (`models.py`) | Después (`models/`) |
| :------------------------- | :------------------ | :------------------ |
| `import_models`, 7 corridas, un proceso por corrida | 6,0 · 6,1 · 7,2 · 7,4 · 11,2 · 11,4 · 11,5 ms; mediana **7,4**, rango 6,0 a 11,5 | 8,8 · 8,9 · 10,2 · 11,8 · 12,7 · 12,7 · 17,2 ms; mediana **11,8**, rango 8,8 a 17,2 |
| `importtime`, `pedidos.views` acumulado, 3 corridas | 49,3 · 30,8 · 32,0 ms; mediana 32,0 | 29,2 · 36,6 · 28,2 ms; mediana 29,2 |
| `importtime`, `pedidos.forms` (control), 3 corridas | 14,2 · 7,7 · 9,5 ms; mediana 9,5 | 10,0 · 7,7 · 13,8 ms; mediana 10,0 |
| Submódulos de `pedidos.models` en `importtime` | 0 | 6 (≈ 8 a 15 ms propios en total) |

- **Aumento: +4,4 ms (+60 %) en la mediana de `import_models`**, dentro de lo esperado (de unos 3 a unos 13 ms [inferido]: ≈ 0,4 ms por módulo en local, 7 archivos) y dentro del ruido local (± 5 ms; los rangos se solapan). Criterio relativo, sin tope: **no bloquea; se avisa** (`AGENTS.md`, sección 11).
- **`pedidos.views` y `pedidos.forms` no se mueven** (las medianas cambian dentro del ruido y en sentidos distintos): los modelos ya estaban cargados cuando se importan, así que su costo no se les suma.
- ~~**En el servidor** se espera un aumento mayor por módulo (la 07-02 midió ≈ 1,8 ms por módulo contra ≈ 0,6 ms en local), de unos 10 a unos 13 ms más en `import_models` [inferido, no comprobado].~~ **No se cumplió:** el día 0 dio +2,5 ms (abajo). Se midió con `despliegue.md`, 3.23: tres corridas de `importtime` y siete de `import_models` antes y después, en la misma consola y el mismo día. Un valor de `aplicacion_lista` dentro del rango de 0,28 a 0,69 s no sería evidencia de nada en ninguna dirección.
- ~~Este apartado se completa con las cifras del servidor al hacer el día 0.~~ Completado el 2026-12-17 con las cifras del servidor (siguiente apartado).

#### Día 0 de la 07-03 en el servidor [consola, 2026-12-16 y 17]

Despliegue de `v7.4-modelos-dominio` (partida `v7.3-cantidades-decimal`), Reload único con `Starting uWSGI` a las 23:58:58 del 2026-12-16, hora de Chile. Medidas antes y después en la misma consola y el mismo día:

| Medida (servidor) | Antes (`v7.3`) | Después (`v7.4`) | Cambio |
| :---------------- | :------------- | :--------------- | :----- |
| `import_models`, mediana de 7 corridas | 7,37 ms | 9,86 ms | **+2,5 ms (+34 %)**; local +4,4 ms (+60 %) |
| `importtime`, `pedidos.views`, mediana de 3 | 29,9 ms | 30,8 ms | +0,9 ms (ruido) |
| `importtime`, `pedidos.forms` (control), mediana de 3 | 10,7 ms | 7,4 ms | −3,3 ms (ruido) |
| Submódulos de `pedidos.models` que ve `importtime` | 0 | 6 | primera corrida ≈ 97 ms en total; después ≈ 10 a 15 ms |
| `aplicacion_lista` | 0,48 s (`v7.3`) | **0,68 s** | una sola muestra |
| `ready in` | 1 s (`v7.3`) | **2 s** | una sola muestra |

- **Aumento de `import_models`: +2,5 ms (+34 %) en la mediana.** Menor que en local y que el esperado. Criterio relativo, sin tope: **no bloquea; se avisa** (`AGENTS.md`, sección 11). Que la primera corrida de «después» sume ≈ 97 ms por compilar los seis `.pyc` nuevos es [inferido]; por eso se usa la mediana. El comando de `import_models` de 3.23 corrió bien en el servidor.
- **Por módulo:** ≈ 0,4 ms en el servidor y ≈ 0,6 ms en local, con siete archivos [derivado de +2,5 y +4,4 ms]. La relación servidor/local **no es estable**: con la 07-02 el servidor había dado ≈ 1,8 ms por módulo, el triple del local. Para estimar el costo de una iteración futura que agregue módulos, sirve la mediana medida, no un factor.
- **`pedidos.views` y `pedidos.forms` no se mueven de forma atribuible:** las medianas cambian dentro del ruido y en sentidos distintos, igual que en local.
- **`aplicacion_lista` 0,68 s y `ready_in` 2 s están en el borde alto del rango de siete arranques anteriores (0,28 a 0,69 s):** el rango no cambia. **Una sola muestra, sin causa atribuida.** Los modelos no la explican por tamaño: el aumento medido es de 2,5 ms y la distancia con los 0,48 s de la `v7.3` es de 0,20 s, unas 80 veces mayor [derivado]. Qué la explica no se sabe; caché fría o hibernación son hipótesis [inferido]. Se vuelve a mirar en el siguiente arranque en frío (fila abierta del registro).
- **Cuenta para los 100 s diarios de CPU de las consolas:** tres corridas de `importtime` y siete de `import_models`, antes y después. El contador de CPU de la consola **no se informó** este día.

### 2.8 La 07-04 (deuda técnica menor): medido en local y, el día 0, en el servidor [local, consola]

La 07-04 agrega **un módulo** (`pedidos/selectors/clientes.py`, la consulta de la lista de clientes) y cambia `urls.py`, `admin.py`, `forms.py` y `views/clientes.py`. **Los modelos no cambian**, así que no se mide `import_models` (S1 de la iteración). Como en la 07-02, vistas y selectores se importan en la primera petición y no deberían mover `aplicacion_lista`. Criterio relativo, sin tope; se avisa y no bloquea.

| Medida (local, 2026-12-17) | Antes (`v7.4`) | Después (`v7.5`) |
| :------------------------- | :------------- | :--------------- |
| `importtime`, `pedidos.views` acumulado, 3 corridas | 33,0 · 32,7 · 32,0 ms; mediana **32,7** | 30,8 · 27,2 · 27,6 ms; mediana **27,6** |
| `importtime`, `pedidos.forms` (control), 3 corridas | 7,8 · 9,8 · 7,9 ms; mediana 7,9 | 7,5 · 7,0 · 7,2 ms; mediana 7,2 |
| `pedidos.selectors.clientes` | no existe | ≈ 1,2 ms acumulado (incluye la primera importación de `pedidos.selectors`, ≈ 0,6 ms) |
| Definir un `@dataclass`, un `NamedTuple` y una clase simple (microprueba, mediana de 7 series de 300) | — | 0,46 · 0,16 · 0,006 ms (la de la 07-02 dio 0,42 · 0,12 · 0,006) |

- **El arranque no sube en local:** las medianas de `pedidos.views` y `pedidos.forms` cambian dentro del ruido (la corrida de «antes» tomó la primera, fría). El módulo nuevo cuesta ≈ 0,6 ms propios.
- **Los tres `@dataclass`** (`ResultadoConversion`, `ResultadoEliminacionPedido` y `TableroSemanal`) suman ≈ 1,4 ms [derivado]; se conservan (P5 A).
- ~~**En el servidor** se mide el día 0 (`despliegue.md`, 3.24): tres corridas de `importtime` antes y después, `aplicacion_lista` y `ready_in`. Referencia: 0,28 a 0,69 s; la `v7.4` dio **0,68 s** sin causa atribuida.~~ Se midió con `despliegue.md`, 3.24: tres corridas de `importtime` antes y después, en la misma consola y el mismo día. ~~*(Este apartado se completa con las cifras del servidor al hacer el día 0.)*~~ Completado el 2026-12-17 con las cifras del servidor (siguiente apartado).

#### Día 0 de la 07-04 en el servidor [consola, 2026-12-17]

Despliegue de `v7.5-deuda-tecnica-menor` (partida `v7.4-modelos-dominio`), Reload único con `Starting uWSGI` a las 12:26:39 del 2026-12-17, hora de Chile. Medidas antes y después en la misma consola y el mismo día; no se midió `import_models` porque los modelos no cambian (S1):

| Medida (servidor) | Antes (`v7.4`) | Después (`v7.5`) | Cambio |
| :---------------- | :------------- | :--------------- | :----- |
| `importtime`, `pedidos.views`, mediana de 3 | 29,0 ms | 31,8 ms | **+2,8 ms**; local −5,1 ms (32,7 → 27,6) |
| `importtime`, `pedidos.forms` (control), mediana de 3 | 10,8 ms | 11,2 ms | +0,4 ms (ruido) |
| `pedidos.selectors.clientes` (módulo nuevo) | no existe | ≈ 1,5 ms | local ≈ 1,2 ms |
| `aplicacion_lista` | 0,68 s (`v7.4`) | **0,67 s** | sin cambio |
| `ready in` | 2 s (`v7.4`) | **2 s** | sin cambio |

- **Aumento de `pedidos.views`: +2,8 ms (+10 %) en la mediana** [derivado], en sentido contrario al local (−5,1 ms, donde la corrida de «antes» tomó la primera, fría). Con tres corridas por serie, no se puede separar de la dispersión entre corridas [inferido]; en la `v7.4` la misma medida varió +0,9 ms y en la `v7.2` (11 módulos nuevos) +20,0 ms. Criterio relativo, sin tope: **no bloquea; se avisa** (`AGENTS.md`, sección 11).
- **`pedidos.selectors.clientes`:** ≈ 1,5 ms acumulado en el servidor, ≈ 1,2 ms en local; incluye la primera importación de `pedidos.selectors`, como en local.
- **`aplicacion_lista` 0,67 s y `ready_in` 2 s están en el borde alto del rango de siete arranques anteriores (0,28 a 0,69 s), y la `v7.4` también (0,68 s): dos muestras seguidas.** La 07-04 no cambia modelos ni `settings.py`; sus vistas, formularios y selectores se importan en la primera petición, fuera de `aplicacion_lista` [derivado de 2.7 y de la 07-02]. **Una corrección al primer párrafo de este apartado:** `pedidos/admin.py` **sí** se importa dentro de `django.setup()` (`django.contrib.admin` está en `INSTALLED_APPS`, `settings.py:110`, y el admin importa los `admin.py` de las aplicaciones al arrancar [inferido del comportamiento de Django, no comprobado]), y la 07-04 le agrega un mixin y cinco clases. **Ese costo no se midió** (ni en local ni en el servidor), pero `aplicacion_lista` no subió respecto de la `v7.4` (0,68 → 0,67 s), así que no hay un aumento que atribuirle [derivado; una sola muestra por versión]. Qué explica que el valor esté en el borde alto no se sabe: caché fría o hibernación son hipótesis [inferido]; que el borde alto sea ahora lo habitual es posible y no está medido. **La fila del registro sigue abierta;** no hay un umbral fijado y lo decide el desarrollador.
- **Cuenta para los 100 s diarios de CPU de las consolas:** seis corridas de `importtime`. El contador de CPU de la consola **no se informó** este día.

### 2.9 Día 0 de la 08-02 a la 08-08 y de la 08-10 (estáticos, parciales, carpetas de plantillas, Tailwind compilado, tipografías, íconos, librerías, política de contenido y candado de precio) [consola]

~~Cuatro~~ ~~Cinco~~ ~~Seis~~ ~~Siete~~ ~~Ocho~~ ~~Nueve~~ Diez despliegues de la Épica 08 (frontend). Ninguno lleva migraciones ni dependencias de Python nuevas. Las horas son de Chile.

| Medida (servidor) | 08-02 · `v8.1-estaticos-plantillas` | 08-03 · `v8.2-parciales-plantilla` | 08-04 · `v8.3-plantillas-carpetas` | 08-05 (parte A) · `v8.4-tailwind-local` | 08-05 (parte B) · `v8.5-contraste-amarillo` | 08-06 (parte A) · `v8.6-fuentes-locales` | 08-06 (parte B) · `v8.7-iconos-svg` | 08-07 · `v8.8-librerias-locales` | 08-08 · `v8.9-politica-estricta` | 08-10 · `v8.10-candado-de-precio` |
| :---------------- | :---------------------------------- | :--------------------------------- | :--------------------------------- | :--------------------------------- | :--------------------------------- | :--------------------------------- | :--------------------------------- | :--------------------------------- | :--------------------------------- | :--------------------------------- |
| Qué cambia | Estáticos propios a `static/` y plantillas globales a `templates/` | Siete parciales en `templates/partials/` | 29 plantillas a diez carpetas por dominio, sin cambiar su contenido | Tailwind compilado en vez del CDN; estáticos con huella (`STORAGES` en `settings.py`) | Color del texto amarillo en modo claro y respaldo de Bebas Neue: dos hojas CSS y cuatro plantillas | Inter y Bebas Neue desde `static/fonts/` y ruta `favicon.ico` | Íconos SVG desde `static/icons/` con la etiqueta `{% icono %}` | jQuery, Select2 y Summernote desde `static/vendor/`; SweetAlert2 retirada | La política de contenido pasa a bloquear (`settings.py`); sin código en línea en las plantillas | Candado de precio y aviso de descuento en los formularios de ítems (`index.js`, tres plantillas y el CSS) |
| Checkout | 2026-12-18, hacia las 11:49 | 2026-12-18, por la tarde | 2026-12-22, 16:06:36 | 2026-12-22, inicio del despliegue 22:49:59 | 2026-12-23, inicio del despliegue 00:33:58 | 2026-12-23, inicio del despliegue 09:11:12 | 2026-12-23, inicio del despliegue 17:45:13 | 2026-12-23, 20:50:49 | 2026-12-24, 11:32:37 | 2026-12-24, después de las 16:19:56 |
| `Starting uWSGI` (uno solo) | 2026-12-18, 11:54:14 | 2026-12-19, 08:41:09 | 2026-12-22, 16:07:45 | 2026-12-22, 22:50:47 | 2026-12-23, 00:34:27 | 2026-12-23, 09:12:00 | 2026-12-23, 17:45:42 | 2026-12-23, 20:51:20 | 2026-12-24, 11:35:06 (y 11:44:23 al pasar a bloquear) | 2026-12-24, 16:20:47 (no se informó si fue el único) |
| `aplicacion_lista` | **0,49 s** | **0,62 s** | **0,41 s** | **0,52 s** | **0,48 s** | **0,45 s** | **0,35 s** | **0,33 s** | **0,60 s** | **0,22 s** |
| `ready in` | **1 s** | **2 s** | **2 s** | no se leyó | no se informó | no se informó | no se informó | no se informó | no se informó | no se informó |

- **En producción desde el 2026-12-24:** `v8.10-candado-de-precio`. Destino de retroceso: `v8.9-politica-estricta`, con `collectstatic --noinput` antes del Reload (`despliegue.md`, 3.34). Si la falla es de la política de contenido, primero `CSP_MODO=observar` y un Reload ([politica-de-contenido.md](politica-de-contenido.md)).
- **08-10:** 0,22 s queda **bajo** el rango conocido (0,28 a 0,69 s) [derivado]. Es una sola muestra: **no se le atribuye ninguna mejora al cambio**.
- ~~**En producción desde el 2026-12-24:** `v8.9-politica-estricta`, con `CSP_MODO` sin definir en el servidor (la política bloquea). Destino de retroceso: `v8.8-librerias-locales`, con `collectstatic --noinput` antes del Reload (`despliegue.md`, 3.33). Si la falla es de la política, primero `CSP_MODO=observar` y un Reload, sin cambiar de versión ([politica-de-contenido.md](politica-de-contenido.md)).~~
- ~~**En producción desde el 2026-12-23:** `v8.8-librerias-locales`. Destino de retroceso: `v8.7-iconos-svg`, con `collectstatic --noinput` antes del Reload (`despliegue.md`, 3.32).~~

- **08-08:** 0,60 s está dentro del rango conocido (0,28 a 0,69 s) y en su parte alta, sobre la `v8.7` y la `v8.8` (0,35 y 0,33 s) [derivado]. Es una sola muestra: **no se le atribuye al cambio**. La del segundo Reload no se informó.

- **08-07:** 0,33 s está dentro del rango conocido (0,28 a 0,69 s) [derivado]. Es una sola muestra: **no se le atribuye ninguna mejora al cambio**.

- **08-06, parte B:** 0,35 s está dentro del rango conocido (0,28 a 0,69 s) [derivado]. Es una sola muestra: **no se le atribuye ninguna mejora al cambio**.

- **08-06, parte A:** 0,45 s está dentro del rango conocido (0,28 a 0,69 s) [derivado]. Es una sola muestra: **no se le atribuye ninguna mejora al cambio**.

- **08-05, parte B:** 0,48 s está dentro del rango conocido (0,28 a 0,69 s) [derivado]. Es una sola muestra: la diferencia con las anteriores **no se atribuye al cambio**.

- **08-05:** 0,52 s está dentro del rango conocido (0,28 a 0,69 s) [derivado]; es una sola muestra y no se atribuye al cambio. El manifiesto de estáticos se lee una vez por proceso y no se midió por separado.

- **Las tres cifras de `aplicacion_lista` están dentro del rango conocido (0,28 a 0,69 s)** y por debajo de las dos anteriores (0,68 s en la `v7.4` y 0,67 s en la `v7.5`) [derivado]. **Es una sola muestra por versión:** la diferencia entre ellas no se atribuye a ningún cambio.
- **No se esperaba que movieran esta línea [inferido]:** las vistas se importan en la primera petición y las plantillas se leen al dibujar la primera página, fuera de `aplicacion_lista` (sección 4). El cambio de `settings.py` de la 08-02 (`DIRS` y `STATICFILES_DIRS`) tampoco cuenta, porque la línea empieza después de leer `settings.py`.
- **No se midió `importtime`** en ninguna de las tres: entre la `v7.5` y la `v8.3` no se agregan módulos de Python a la aplicación [verificado con `git diff`].
- **No se midió cuánto cuesta dibujar la primera página en frío** (tramo 4), que es donde se cargarían las plantillas y los parciales.
- **Ventana entre el checkout y el Reload:** unos 5 minutos en la `v8.1`, unas 13 horas en la `v8.2` y 1 min 9 s en la `v8.3` [derivado]. No cambia las cifras del arranque, pero entre ambos el proceso sigue con el código anterior en memoria: cuando cambian los nombres de las plantillas, como en la 08-04, las pantallas aún no cargadas fallan hasta el Reload (`despliegue.md`, 3.27).
- **La fila abierta del registro** sobre el borde alto del rango sigue abierta. Con estas tres muestras podría cerrarse según su propio criterio; lo decide el desarrollador.

## 3. Reparto medido en local (05-01) [local]

Equipo del desarrollador (Windows, Python 3.13.0), 2026-12-01. Cada repetición es un proceso nuevo que importa `PedidosApp/wsgi.py` como lo hace uWSGI y después `PedidosApp.urls` como en la primera petición; 1 calentamiento que no cuenta y 10 repeticiones. **Son cifras de otro equipo:** sirven para el orden de magnitud y para comparar antes y después, no como cifra del servidor. **Aclaración (2026-12-06):** «archivo WSGI completo», en esta sección, es el **`PedidosApp/wsgi.py` del repositorio**, no el archivo WSGI del servidor, que es otro y no importa al primero (lo dijo el desarrollador, que lo vio en producción; ver [archivo-wsgi-servidor.md](archivo-wsgi-servidor.md)). El del servidor agrega un `sys.path.append` y una carga del `.env`: la diferencia es pequeña [inferido, no medido].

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
- **Actualización 2026-12-07 (07-01, vistas en el paquete `pedidos/views/`):** `pedidos.views` acumula **14,7 ms** antes de partirlo (mediana de 3 corridas: 14,5 a 15,7) y **19,9 ms** después (mediana de 5: 19,0 a 20,1, más una corrida con ruido de 33,0 ms), en local con `python -X importtime manage.py check`. Los ≈ 5 ms de más son el costo de importar 12 archivos en vez de uno (cada módulo pesa 0,4 a 0,7 ms propios). Sigue lejos del umbral de 50 ms. El acumulado de antes ya no era ≤ 6 ms como en la medición de la 05-01: sube con lo que la vista importa por primera vez (mantención, utilidades, base de datos), según el orden de carga. Importar las vistas sigue ocurriendo en la primera petición, fuera de `aplicacion_lista`. La medición en el servidor es parte del día 0 de `v7.1-vistas-modulos`. **Actualización 2026-12-15 (producción):** la medición del servidor dio **56,1 ms** acumulados para `pedidos.views` en una corrida (`panel` 36,6 ms), contra 19,9 ms en local; ver 2.5.
- **Actualización 2026-12-15 (07-02, servicios y selectores) [local, medido A/B]:** la 07-02 agrega 11 módulos (`pedidos/services/`: 5 con su `__init__`; `pedidos/selectors/`: 6 con su `__init__`) que `pedidos.views` importa la primera vez. Con `git archive` de `v7.1-vistas-modulos` en una carpeta temporal y el árbol de la 07-02, mismas variables de entorno ficticias, una corrida de calentamiento y **9 corridas alternadas por árbol**, el acumulado de `pedidos.views` dio una mediana de **23,4 ms** (v7.1) contra **29,9 ms** (07-02): **+6,5 ms (+28 %)**, con `pedidos.forms` sin cambio (7,9 y 7,3 ms). Los 11 módulos nuevos suman ≈ 8,5 ms propios; `pedidos/consultas.py` (≈ 0,4 ms) desaparece. Cada módulo cuesta ≈ 0,4 ms solo por existir (los más chicos, `services/items.py`, `services/pagos.py` y `selectors/pedidos.py`, 0,36 a 0,39 ms) y los **tres que definen un `@dataclass`** (`services/cotizaciones.py`, `services/pedidos.py` y `selectors/trabajo_semanal.py`) pesan 1,5 a 1,8 ms propios [medido]; definir un `@dataclass` cuesta ≈ 0,42 ms en caliente, ante 0,12 ms un `NamedTuple` y 0,006 ms una clase simple (microprueba local). Sigue lejos de 50 ms **en local**; ~~en el servidor la 07-01 midió ≈ 2,8 veces más que en local (56,1 ms contra 19,9 ms)~~ (**corregido el 2026-12-16:** ese factor salió de una sola corrida fría y no se sostiene; ver 2.6). **La medida que vale es la del servidor, antes y después en la misma consola** (`despliegue.md`, 3.21). `aplicacion_lista` no cambia: las vistas se cargan en la primera petición. **Actualización 2026-12-16 (producción):** la mediana del servidor, antes y después en la misma consola, fue **14,5 → 34,4 ms (+20,0 ms)** frente a los +6,5 ms de local; ver 2.6. **La 07-03 sumará módulos: se mide también en su día 0.**
- **Actualización 2026-12-16 (07-03, modelos por dominio) [local]:** `import_models` de `pedidos` pasa de una mediana de 7,4 ms (7 corridas) a 11,8 ms (+4,4 ms), y `importtime` ve ahora seis submódulos de modelos que antes no veía; ver 2.7. **A diferencia de las vistas, los modelos se importan en `django.setup()`, dentro de `aplicacion_lista`.** **Actualización 2026-12-17 (producción, [consola]):** la mediana del servidor, antes y después en la misma consola, fue **7,37 → 9,86 ms (+2,5 ms, +34 %)** frente a los +4,4 ms de local; `aplicacion_lista` dio 0,68 s y `ready_in` 2 s (una muestra, borde alto del rango, sin causa atribuida); ver 2.7.
- **Actualización 2026-12-17 (07-04, deuda técnica menor) [consola]:** en el servidor, antes y después en la misma consola, `pedidos.views` pasó de una mediana de 29,0 a 31,8 ms (+2,8 ms, tres corridas), `pedidos.forms` de 10,8 a 11,2 ms y el módulo nuevo `pedidos.selectors.clientes` suma ≈ 1,5 ms; `aplicacion_lista` dio **0,67 s** y `ready_in` 2 s, **segunda muestra seguida en el borde alto del rango** (la `v7.4`: 0,68 s), sin causa atribuida; ver 2.8.
- **Actualización 2026-12-22 (08-02, 08-03 y 08-04, frontend) [consola]:** en el servidor, `aplicacion_lista` dio **0,49**, **0,62** y **0,41 s**, con `ready_in` de 1, 2 y 2 s; no hay medición en local ni de `importtime` para estas tres; ver 2.9. **La `v8.4` (08-05, parte A), el mismo día:** `aplicacion_lista` **0,52 s**, sin `ready_in` leído.
- **`aplicacion_lista` empieza ≈ 12 ms después de que empieza `django.setup()`** (cuando Django configura el registro) y termina antes del middleware: por eso mide 0,15 s de los 0,53 s del archivo WSGI.

**Relación con `ready in` (regla para leer producción):** la línea de la aplicación nace cuando uWSGI ya empezó a ejecutar el archivo WSGI y termina antes que él, así que **siempre da un valor ≤ al tiempo real que mide uWSGI en `ready in N seconds`**. Su aporte no es una cifra nueva del total, sino **la resolución de décimas** (se escribe con dos decimales; uWSGI da segundos enteros) y que la cifra sale de la propia aplicación.

## 4. Qué mide cada línea de `server.log`

| Línea | Quién la escribe | Qué mide | Resolución |
| :---- | :--------------- | :------- | :--------- |
| `*** Starting uWSGI …` | uWSGI | Hora en que uWSGI empieza (tramo 2) | 1 s (prefijo de hora) |
| `🔵 nivel=INFO registrador=pedidos.apps … mensaje="aplicacion_lista segundos=X.XX"` | La aplicación (desde la 05-01) | Segundos desde que Python importó el paquete `pedidos` hasta que Django terminó `PedidosConfig.ready()` | décimas (escrita con dos decimales) |
| `WSGI app 0 (mountpoint='') ready in N seconds …` | uWSGI | Segundos que tardó en ejecutar el archivo WSGI (tramo 3 completo) | segundos enteros |

**Orden esperado:** `Starting uWSGI` → `aplicacion_lista` → `ready in`. La línea de la aplicación sale **antes** que la de uWSGI porque `ready()` corre mientras uWSGI todavía está cargando el archivo WSGI.

**El prefijo de hora no mide tiempos dentro de un arranque.** El día 0 de la 05-01, las tres líneas llevaron la misma hora (10:12:48) aunque `ready in` fue de 2 s [consola]. Para la duración usa las cifras (`ready in` y `aplicacion_lista`), nunca la resta de los prefijos. El prefijo sí sirve para ubicar el arranque en el día. La resolución de 1 s que la tabla da para `Starting uWSGI` es la de la hora de escritura, no necesariamente la del evento [inferido].

**Qué queda fuera de `aplicacion_lista`:** su cuenta empieza cuando Python importa `pedidos/__init__.py`. Eso ocurre cuando Django configura el registro (`settings.LOGGING` apunta a `pedidos.registro`), **después** de importar Django y de leer `PedidosApp/settings.py`. Quedan fuera: el arranque de uWSGI, importar Django, leer `settings.py`, cargar el middleware (después de `ready()`) y la primera petición (URL y vistas).

**Por eso `aplicacion_lista` siempre mide una parte de `ready in`** y debe dar un valor menor o igual que el tiempo real que mide uWSGI. Como uWSGI escribe segundos enteros, la comparación válida es `aplicacion_lista < ready_in + 1` [inferido: no consta si uWSGI redondea o trunca]. Un `ready in 0` significa menos de un segundo.

**Qué aporta la línea nueva:** resolución de décimas en vez de segundos enteros, y una cifra que sale de la propia aplicación, que se puede probar en local y no depende del formato de uWSGI. **No reemplaza a `ready in`:** se leen juntas.

**Registrador:** la línea sale con `registrador=pedidos.apps` (cada módulo usa `logging.getLogger(__name__)`, `pedidos/registro.py`). Su nivel lo gobierna el registrador `pedidos`, configurado en `INFO` en `settings.LOGGING`; no se tocó `settings.py`.

**También corre fuera del servidor.** Django llama a `ready()` una vez por proceso: en cada arranque del worker, pero también en cada orden de `manage.py` (`check`, `migrate`, `test`, `runserver`…). En la consola de PythonAnywhere verás la línea al correr `check --deploy`: es del proceso de la consola, no del worker, y no va a `server.log`. Con `runserver` en local sale dos veces al arrancar (el proceso que vigila los cambios y el que atiende) y una más en cada recarga automática.

**Si el cálculo falla**, la aplicación arranca igual y deja `🟡 nivel=WARNING registrador=pedidos.apps … mensaje="aplicacion_lista sin_cifra error=<tipo>"`.

## 5. Cómo leerlo en producción (solo lectura)

**El primer comando de esta sección (2026-12-01, una fila por arranque con `lista_a` y `ready_a`) no sirvió:** en el servidor salió **vacío**, por una causa que no se conoce [consola]. Funcionó uno simplificado que escribió el desarrollador: lee `server.log` y los rotados, filtra las tres líneas e imprime solo la hora y la cifra de cada una [consola]. El de abajo es un **equivalente** de ese simplificado escrito por el agente: **[local]; el simplificado original sí corrió en el servidor, este no se ha probado allí tal cual.** Si sale vacío, usa el del desarrollador y avisa.

**[PA · Bash]** Define `DESDE_CL` en hora de Chile, como en `despliegue.md`, 3.6:

```bash
S=/var/log/manzagrafica.pythonanywhere.com.server.log
DESDE_CL="2026-12-01 00:00:00"
echo "$DESDE_CL" | grep -qE '^[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}$' && echo "DESDE_CL válido: $DESDE_CL"
for f in "$S" "$S".*; do [ -f "$f" ] && zcat -f "$f"; done \
  | grep -aE 'Starting uWSGI|ready in [0-9]+ seconds|aplicacion_lista' \
  | awk -v d="$DESDE_CL" 'substr($0,1,19) >= d {
      h = substr($0,1,19); s = $0
      if (s ~ /Starting uWSGI/)              { print h " | Starting uWSGI"; next }
      if (s ~ /ready in [0-9]+ seconds/)     { sub(/.*ready in /, "", s); sub(/ seconds.*/, "", s); print h " | ready_in=" s "s"; next }
      if (s ~ /aplicacion_lista segundos=/)  { sub(/.*aplicacion_lista segundos=/, "", s); sub(/[^0-9.].*/, "", s); print h " | aplicacion_lista=" s "s"; next }
      if (s ~ /aplicacion_lista sin_cifra/)  { print h " | aplicacion_lista=sin_cifra" }
    }' \
  | sort -s -k1,2
```

- **Solo imprime la hora y la cifra**, nunca la línea del registro. Recorre también los archivos rotados (`zcat -f` lee los comprimidos y los normales). Al final ordena por hora; las líneas con la misma hora conservan su orden en el archivo.
- **Una línea por evento**, no una fila por arranque: `Starting uWSGI`, `aplicacion_lista=X.XXs` y `ready_in=Ns`. Un arranque son las líneas que siguen a cada `Starting uWSGI`.
- **La hora sale del prefijo de cada línea, que está en hora de Chile**. Sirve para ubicar el arranque, **no para medir su duración** (sección 4). El banner `*** Starting uWSGI … on [Tue Dec  2 01:00:26 2026] ***` trae entre corchetes su hora interna en **UTC**: el comando no la usa.
- **Sin columnas de diferencia:** se quitaron `lista_a` y `ready_a` (segundos entre los prefijos). No eran fiables: el día 0 las tres líneas tuvieron el mismo prefijo con `ready_in=2s` [consola].
- **Probado [local]** el 2026-12-01, con GNU Awk 5.0.0 en el equipo del agente, contra un `server.log` armado con el formato real [consola]. Incluía el arranque del día 0 (tres líneas con el mismo prefijo), un arranque anterior a la 05-01 que cruza la medianoche, uno con `sin_cifra`, un archivo rotado, uno comprimido y una línea con una dirección IP inventada. Con `DESDE_CL` 2026-12-01 10:11:21 imprimió exactamente `Starting uWSGI`, `aplicacion_lista=0.33s` y `ready_in=2s`; con un `DESDE_CL` anterior, los 4 arranques en orden. **No imprimió ninguna IP, `pid`, dirección del intérprete ni texto de mensaje.** No consta si el `awk` del servidor es el mismo.

**Salida del día 0 (2026-12-01) [consola, con el simplificado]:** `10:12:48 Starting uWSGI` · `aplicacion_lista=0.33s` · `ready_in=2s`.

**Cómo leer las líneas de un arranque:**

| Ves | Significa |
| :-- | :-------- |
| `ready_in=2s` y `aplicacion_lista=0.33s` | Normal (día 0 de la 05-01): la aplicación midió 0,33 s dentro de ≈ 2 s de uWSGI |
| `aplicacion_lista` ≥ `ready_in` + 1 | No debería pasar: revisa que las dos líneas sean del mismo arranque |
| ~~`ready_a` mucho mayor que `ready_in`~~ | ~~uWSGI tardó en empezar a cargar la aplicación (tramo 2). Así se lee el registro de despliegues del 2026-11-19~~ **Quitada el 2026-12-01:** el prefijo no mide tiempos dentro de un arranque. La diferencia del 2026-11-19 (de 7 a 27 s entre «Starting» y «listo») **sigue sin explicar** |
| `Starting uWSGI` sin `aplicacion_lista` | Arranque anterior a la 05-01, o la aplicación no llegó a cargar (busca un error en esa hora) |
| `aplicacion_lista` sin `ready_in` | El formato de la línea de uWSGI no es el esperado: avisa con el texto desde «WSGI app 0» hasta «seconds» |
| `aplicacion_lista=sin_cifra` | El cálculo falló; la aplicación arrancó igual. Avisa |
| Más de una `aplicacion_lista` tras un mismo `Starting uWSGI` | La línea se estaría repitiendo: no debería pasar (el día 0 salió una sola, también después de abrir pantallas) |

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

- **Día 0 de cada despliegue:** ~~una fila con `aplicacion_lista` (evidencia de la 05-01, paso B6)~~ un `Starting uWSGI` seguido de **una** `aplicacion_lista` con cifra y su `ready_in`, con el comando de la sección 5 (referencia: ~~0,33 s y 2 s el 2026-12-01~~ **(2026-12-15)** `aplicacion_lista` entre 0,33 y 0,69 s y `ready_in` de 2 s; ver 2.5; **2026-12-16:** el día 0 de la 07-02 dio 0,28 s y `ready_in` de 2 s, así que el rango pasa a 0,28 a 0,69 s; ver 2.6; **2026-12-16, `v7.3`:** 0,48 s y `ready_in` de 1 s; **2026-12-16, noche, `v7.4`:** 0,68 s y `ready_in` de 2 s, dentro del rango pero en su borde alto, una sola muestra, sin causa atribuida, así que el rango no cambia; ver 2.7; **2026-12-18, `v8.1`:** 0,49 s y `ready_in` de 1 s; **2026-12-19, `v8.2`:** 0,62 s y 2 s; **2026-12-22, `v8.3`:** 0,41 s y 2 s, los tres dentro del rango, que no cambia; ver 2.9; **2026-12-23, `v8.5`:** 0,48 s, `ready_in` no informado; una sola muestra, dentro del rango).
- **A demanda o en la 05-06:** los arranques solos, con el comando de la sección 5 y `access.log`. No se espera a que ocurran (RDA-021).
- **Si un arranque pasa de 5 s en `ready_in`**, busca en `server.log` qué pasó en ese minuto antes de tocar el código.