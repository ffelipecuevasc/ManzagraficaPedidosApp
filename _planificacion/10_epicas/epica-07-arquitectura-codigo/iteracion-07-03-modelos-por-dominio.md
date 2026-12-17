# Iteración 07-03 · Modelos por dominio

- **Estado:** **`Terminada` (2026-12-17): desplegada el 2026-12-16 como `v7.4-modelos-dominio`** (etiqueta anotada con objeto `e3a6f9c` sobre el commit `55f49f7`; partida y retroceso `v7.3-cantidades-decimal`, `50493a9`; Reload único a las 23:58:58, hora de Chile) **y con el día 0 hecho en lo que se observó** [consola, dicho]: `makemigrations --check --dry-run` sin cambios y las 12 migraciones aplicadas en el servidor, pantallas de lectura sin errores y 0 `nivel=ERROR` nuevos. **Dos advertencias que el cierre no borra:** (1) `aplicacion_lista` dio 0,68 s y `ready_in` 2 s, en el borde alto de lo visto, con una sola muestra y sin causa atribuida; (2) **no hubo una operación real del negocio:** lo único que se escribió fue una prueba del desarrollador (crear, modificar y eliminar un pedido de un cliente de prueba), que además gastó un número de pedido visible; duplicar, convertir, editar una cotización, registrar un pago y una cotización con decimales siguen sin observarse en producción. Detalle en «Resultado del día 0 en producción», al final, y en la [bitácora de ejecución](../../99_bitacora/epica-07-arquitectura-codigo/bitacora-07-03-ejecucion.md). ~~**En revisión (2026-12-16): ejecutada en local, pasos 0 a 11, bloques A a D; sin commit, etiqueta ni despliegue** (falta el despliegue y su día 0, así que **no** está `Terminada`; resultado en «Resultado de la ejecución»).~~ Se resolvieron además **P1 a P3** (dichas por el desarrollador el 2026-12-16, ver «Decisiones nuevas»). ~~**Pendiente (redactada el 2026-12-16; solo documentos).** Las decisiones **D1 a D7 están resueltas** (dichas por el desarrollador el 2026-12-16, todas las recomendadas) y la iteración queda **lista para ejecutar**; espera la aprobación de inicio del desarrollador. No se ha ejecutado nada: ni código, ni pruebas, ni migraciones, ni commit, etiqueta o despliegue.~~
- **Épica:** 07 · Arquitectura del código ([definición](definicion-epica-07.md))
- **Fase del plan:** 6 (Épica 07; RDA-014 y RDA-015, punto 4: «modelos por dominio en `pedidos/models/`»)
- **Hallazgos que cierra:** ninguno. Es una refactorización pura: la 07-03 no corrige ningún defecto ni cambia ningún comportamiento.
- **Clase de migración:** ninguna. No se crea, edita ni aplica una migración. El resultado que se exige es que `makemigrations --check --dry-run` siga diciendo `No changes detected`.
- **Requiere respaldo previo al despliegue:** no (no cambia el esquema ni los datos). El respaldo de los días 1 y 15 sigue su curso normal.
- **Etiqueta propuesta** (convención de `despliegue.md`, sección 1): **`v7.4-modelos-dominio`**. Partida y retroceso: `v7.3-cantidades-decimal`. Un solo despliegue.
- **Depende de:** 07-01 y 07-02 `Terminadas` (desplegadas como `v7.1`, `v7.2` y `v7.3`). No depende de la Épica 08.
- **La esperan:** la 07-04 (el admin de los modelos de negocio, AUD-02-012, según la definición de la épica) y, a futuro, las iteraciones que agreguen columnas a los modelos (por ejemplo el cotizador, 10-03: no se toca aquí) [inferido]: nacerán en el módulo de su dominio y no en un archivo de 364 líneas.
- **Redactada:** 2026-12-16 ([bitácora de redacción](../../99_bitacora/epica-07-arquitectura-codigo/bitacora-07-03-redaccion.md)). **Base de las mediciones:** `main`, commit `f568d33`, árbol limpio.

## Objetivo

Partir `pedidos/models.py` (364 líneas, diez modelos) en un paquete `pedidos/models/` con **un módulo por dominio** (D1), **sin cambiar nada de lo que hace**: las mismas tablas, las mismas columnas, los mismos métodos, los mismos nombres de importación (`from pedidos.models import Pedido` sigue funcionando en los 63 archivos que lo usan) y **cero migraciones**. Es el último paso de la estructura por dominio de la Épica 07: las vistas (07-01) y los servicios y selectores (07-02) ya están divididos así, y los modelos son lo único que sigue en un archivo único.

## Cómo se lee este documento

- **[verificado]:** lo medí o leí en el repositorio el 2026-12-16, en `main`, commit `f568d33`, con el comando que se cita.
- **[documento]:** consta en otro documento del repositorio, que se cita.
- **[dicho]:** lo afirmó el desarrollador en el encargo de esta redacción.
- **[derivado]:** cálculo mío a partir de datos verificados (por ejemplo, el tamaño que tendrá cada módulo).
- **[inferido]:** deducción mía, razonada pero **no comprobada**.
- Los bloques «no es código del proyecto» son ejemplos inventados para entender una idea.
- Los nombres de archivos, módulos y pruebas nuevos son **propuestas**: se fijan al ejecutar y quedan en la bitácora. Lo que no se negocia es lo que dice «idéntico».

### Para quien llega: qué es un paquete de modelos y por qué `__init__.py` los reexporta

Un **modelo** de Django es una clase que representa una tabla (`Pedido`, `Cliente`…). Hoy los diez modelos viven en un solo archivo, `pedidos/models.py`. Un **paquete** de Python es una carpeta con un archivo `__init__.py`: `pedidos/models/` reemplazaría al archivo, y cada dominio tendría su propio módulo dentro (`clientes.py`, `pedidos.py`…).

Hay una particularidad de Django que no existe en las vistas ni en los servicios: **Django solo conoce los modelos que `pedidos/models/__init__.py` importa.** Al arrancar, Django importa `pedidos.models` (el paquete, no sus archivos) y registra las clases que quedan a la vista; si una clase vive en un módulo que `__init__.py` no importa, Django no sabe que existe: no da error, simplemente la tabla «desaparece» para `makemigrations` y para el ORM. Por eso el `__init__.py` de los modelos **reexporta todo** (D2). Eso además hace que ningún otro archivo tenga que cambiar su importación.

```python
# Ejemplo: no es código del proyecto (un paquete de modelos inventado, «biblioteca»).
#
# biblioteca/models/__init__.py
from .autores import Autor
from .libros import Libro          # libros.py importa Autor de .autores: el orden importa poco, no hay ciclo

__all__ = ['Autor', 'Libro']       # la lista de lo que el paquete ofrece hacia afuera

# biblioteca/models/libros.py
from django.db import models
from .autores import Autor         # un módulo del paquete importa a su hermano directamente

class Libro(models.Model):
    autor = models.ForeignKey(Autor, on_delete=models.PROTECT)

# En cualquier otro archivo de la aplicación, nada cambia:
#   from biblioteca.models import Libro
```

## Qué pasa hoy (evidencia)

### E1. Los diez modelos [verificado: script de solo lectura sobre el árbol `ast` de `pedidos/models.py`, en la carpeta temporal del agente]

`wc -l pedidos/models.py` da **364** (el archivo termina sin salto de línea final; el script cuenta 365 líneas).

| Modelo | Líneas | Largo | Campos | Relaciones salientes | Métodos y propiedades propios | `Meta` |
| :----- | :----- | ----: | -----: | :------------------- | :---------------------------- | :----- |
| `Cliente` | 10-39 | 30 | 4 | — | `telefono_whatsapp` (propiedad), `clean`, `__str__` | no |
| `Pedido` | 42-98 | 57 | 11 | `Cliente`, `User` | `__str__`; propiedades `total_pagado_real`, `saldo_pendiente`, `porcentaje_pagado` | no |
| `Pago` | 101-123 | 23 | 6 | `Pedido`, `User` | `__str__` | sí (orden y nombres) |
| `Producto` | 126-165 | 40 | 7 | — | `save` (calcula IVA y bruto), `__str__` | no |
| `SecuenciaFolio` | 167-200 | 34 | 2 | — | `__str__`, `siguiente` (`classmethod`) | sí (nombres) |
| `Cotizacion` | 204-264 | 61 | 10 | `Cliente` | propiedades `fecha_vencimiento`, `esta_vencida`; `save` (asigna el folio), `__str__` | no |
| `ItemPedido` | 267-285 | 19 | 4 | `Pedido`, `Producto` | propiedad `subtotal`, `__str__` | no |
| `ItemCotizacion` | 288-300 | 13 | 4 | `Cotizacion`, `Producto` | `__str__`, propiedad `subtotal` | no |
| `HistorialBD` | 303-318 | 16 | 6 | — | `__str__` | no |
| `RegistroEvento` | 323-365 | 43 | 6 | `User` | `__str__` | sí (orden, dos índices, nombres) |

60 campos declarados (más 10 `id` automáticos y 7 relaciones inversas: 77 «campos y relaciones» para Django); 22 métodos y propiedades propios; 3 modelos con `Meta`, y uno de ellos (`RegistroEvento`) con dos índices de nombre fijo (`evento_momento_idx`, `evento_tipo_momento_idx`). Los largos no incluyen los comentarios de encabezado de cada clase.

### E2. Los módulos de D1, sus dependencias y su tamaño [derivado de E1 y de la lectura del archivo]

| Módulo | Modelos (D1) | Importa de sus hermanos | Importa de fuera del paquete | Largo estimado |
| :----- | :----------- | :---------------------- | :--------------------------- | -------------: |
| `clientes.py` | `Cliente` | — | `django.db.models`, `..validadores` (`normalizar_rut`, `validar_rut`) | ≈ 40 |
| `productos.py` | `Producto` | — | `django.db.models` | ≈ 45 |
| `pedidos.py` | `Pedido`, `ItemPedido` | `clientes`, `productos` | `django.db.models` (`Sum`), `django.utils.timezone`, `User` | ≈ 90 |
| `pagos.py` | `Pago` | `pedidos` | `django.db.models`, `timezone`, `User` | ≈ 30 |
| `cotizaciones.py` | `SecuenciaFolio`, `Cotizacion`, `ItemCotizacion` | `clientes`, `productos` | `django.db.models` (`Max`), `transaction`, `timezone`, `timedelta` | ≈ 125 |
| `registros.py` | `HistorialBD`, `RegistroEvento` | — | `django.db.models`, `timezone`, `User` | ≈ 70 |

- **No hay ciclos:** las flechas van `pagos → pedidos → clientes y productos` y `cotizaciones → clientes y productos`; `registros`, `clientes` y `productos` no importan a nadie. `Pedido` lee `self.pagos` (la relación inversa que crea `Pago`) sin importar `pagos`, y `Cotizacion.save` usa `SecuenciaFolio`, que vive en el mismo módulo [verificado: lectura del archivo y del `ast`, que lista qué nombres usa cada clase].
- **Cada módulo usa solo parte de la cabecera actual de `models.py`** (`Max`, `Sum`, `transaction`, `timedelta`, `timezone`, `User`, `models`, `normalizar_rut`, `validar_rut`): la tabla de arriba es el reparto exacto [verificado]. Hoy no hay ninguna importación sin usar.
- **El largo es una estimación [derivado]:** la suma de los seis módulos más el `__init__` (≈ 25 líneas) queda entre 400 y 430 líneas, más que las 364 de hoy por las cabeceras repetidas. Ninguno se acerca al tope de 450.

### E3. Quién importa los modelos [verificado: `Grep` y script de solo lectura]

- **63 archivos `.py`** importan algo de `models`: **23 de la aplicación** (`admin.py`, `forms.py`, `utils.py`, `eventos.py`, `mantencion.py`, `base_datos.py`, `duplicados.py`, `paso_unico_folio.py`, una orden de gestión, 6 vistas, los 5 selectores y 3 servicios), **37 pruebas** y **3 scripts** de `scripts/diagnostico/`. Todos escriben `from .models import …`, `from ..models import …` o `from pedidos.models import …`. **Ninguno** hace `import pedidos.models` ni importa un submódulo.
- **Parches con `mock` cuyo destino sea `pedidos.models.X`: 0.** Hay 9 `mock.patch.object` sobre clases o managers de modelos (`Pedido.delete`, `ItemPedido.objects.create`, `RegistroEvento.objects.create`…), pero parchan el objeto, no una ruta de módulo: no les afecta dónde viva la clase. Más 1 parche sobre `django.db.models.Model.save` (`test_rut_folio.py:197`), ajeno al proyecto. No hay una tabla de parches que reapuntar, a diferencia de la 07-01 y la 07-02.
- **Las migraciones no importan `pedidos.models`:** citan los modelos por etiqueta de aplicación (`"pedidos.cliente"`, `"pedidos.pedido"`…); la única importación propia es `pedidos.validadores` (`0010_rut_y_folio.py:6`), que no se mueve. Hay 12 migraciones (0001 a 0012). `0011_folio_igual_id.py` usa `apps.get_model("pedidos", …)`, que tampoco depende de la ruta.
- **Nada lee `__module__` de un modelo** ni lo busca en las plantillas; nada depende del orden de `apps.get_models()` en `pedidos/` (búsqueda de `get_models`, `all_models`, `ContentType`, `dumpdata` y `__module__`: solo `_meta.get_field(...)`, en `eventos.py` y en pruebas, y `apps.get_app_config('pedidos')` en una prueba).
- `PedidosApp/settings.py` registra `pedidos.apps.PedidosConfig`; `apps.py` no importa modelos; no hay nada que cambiar allí.

### E4. Cómo registra Django los modelos [verificado: lectura del código de Django 6.0.1 instalado en `.venv`]

- `django/apps/config.py:262-269` (`AppConfig.import_models`): si existe `pedidos/models`, ejecuta **`import_module("pedidos.models")`** y nada más. Es decir: importa el **paquete**; los submódulos entran solo si el `__init__.py` los importa.
- `django/db/models/base.py:131` (`ModelBase.__new__`): el `app_label` se busca con `apps.get_containing_app_config(module)`, a partir de la ruta del módulo donde se define la clase. `pedidos.models.clientes` está contenido en la aplicación `pedidos`, así que **los modelos nuevos no necesitan `Meta.app_label`** y su tabla sigue llamándose `pedidos_cliente`, etc.
- **Consecuencia práctica (silenciosa):** un modelo nuevo definido en un submódulo que el `__init__.py` no importa no se registra, y `makemigrations` lo vería como «modelo eliminado» o no lo vería nunca. D2 y la guardia 2 existen por esto.

### E5. Citas `models.py:NNN` y comentarios de código (D4) [verificado: `git grep`]

- **Tres comentarios de código** nombran `models.py` y se reapuntan a modelo y clase: `pedidos/services/pedidos.py:134` («Solo la cantidad, nunca el monto (models.py, RegistroEvento)»), `pedidos/tests/test_fechas_locales.py:158` («`# D6, models.py:226`») y `scripts/diagnostico/linea_base.sql:15` («tomados de pedidos/models.py»). Ninguna otra línea de los archivos del repositorio que no son `.md` cita `models.py` (búsqueda de texto).
- **En `logica-de-negocio.md` (documento vivo):** 28 líneas con **35 citas explícitas `models.py:NNN`**, más listas de números que continúan la cita (por ejemplo `models.py:60 … :110, :143, :147, :225, :277, :292`, en la línea 45). Además, dos líneas de encabezado (3 y 55) y una de historia del documento (571, «se leyeron `models.py`…») hablan del archivo sin ser una cita para consulta. Son la lista de trabajo del paso 7.
- **En el resto del repositorio:** 117 apariciones de `models.py:NNN` en 44 archivos (28 líneas de `logica-de-negocio.md` incluidas), casi todas en iteraciones, bitácoras y evidencias **históricas**. **No se reescriben** (D4, y la misma regla de la nota del 2026-12-07 para `views.py:NNN`); la nota fechada de la definición de la épica lo deja dicho.
- Las iteraciones **pendientes** que citan `models.py` (10-02 y 10-03, entre las de otras épicas) se reapuntan cuando se ejecuten; no se tocan aquí (la 10-03 pertenece al cotizador, que queda fuera de esta iteración).
- Los documentos protegidos (`AGENTS.md`, `DESIGN.md`, el `README.md` de la raíz y `_planificacion/README.md`) **no nombran `models`** [verificado con `Grep`]: no hay propuesta de cambio para ellos.

### E6. Lo que `makemigrations` ve y lo que no (D5) [verificado: volcado de solo lectura, dos corridas idénticas]

`makemigrations --check --dry-run` compara el **estado de los campos y de las opciones de `Meta`** (orden, nombres, índices, restricciones). **No ve los métodos ni las propiedades:** si alguien cambia `Producto.save()` (el IVA), `Cotizacion.save()` (el folio) o cualquier `__str__`, dice `No changes detected`. Por eso D5 pide, además, un **volcado del estado de los modelos antes y después**. El volcado de prueba que hice sobre `main` (script en la carpeta temporal del agente, fuera del repositorio) registra por cada modelo sus campos (con `deconstruct`), sus relaciones inversas, su `Meta`, las constantes de clase y el **hash del código fuente de cada método y propiedad propios**: 10 modelos, 77 campos y relaciones y 61 elementos propios. Es estable (dos corridas dan el mismo archivo, 40.706 bytes).

**Lo que el volcado tampoco ve** (trampa de esta iteración): un método movido a un módulo que **olvidó una importación** (`Sum`, `timezone`, `transaction`…) tiene el mismo código fuente, el mismo hash y pasa el volcado; falla recién con `NameError` cuando alguien lo ejecuta. Para cerrar ese hueco, el script lleva una segunda parte con `symtable` (de la biblioteca estándar) que lista los nombres globales que usa cada módulo y no están definidos ni son del lenguaje; sobre el archivo actual da una lista vacía [verificado]. Se propone como **guardia 5** (aviso 3).

### E7. El arranque: los modelos se importan en `django.setup()` [verificado en local; el efecto en el servidor es inferido]

- **A diferencia de las vistas, los servicios y los selectores** (que se importan en la primera petición y por eso no movieron `aplicacion_lista`), **los modelos se importan al arrancar, dentro de `django.setup()`**, antes de que termine `PedidosConfig.ready()`. Su costo **sí cae dentro de `aplicacion_lista` y de `ready in`**. Lo que valía para la 07-01 y la 07-02 («no se espera que `aplicacion_lista` cambie») **no vale aquí**.
- **`python -X importtime` no ve `pedidos.models`.** En `python -X importtime manage.py check` no aparece ninguna línea `pedidos.models` (tampoco `django.contrib.auth.models`); sí aparecen `pedidos.views`, `pedidos.services`, `pedidos.selectors`. La causa, comprobada con otro módulo: `-X importtime` solo mide lo que entra por una sentencia `import`; `importlib.import_module('colorsys')` no deja línea, y Django importa los modelos justamente con `import_module` (E4). **Consecuencia para D6:** el «antes» del criterio relativo **no existe** en `importtime` para los modelos (el archivo `models.py` entero es invisible); después de la mudanza sí se verían los seis submódulos (los importa una sentencia `from .clientes import …` del `__init__`), pero sin cifra anterior con que compararlos. Aviso 1.
- **Medida local del costo de importar `pedidos.models`** (script de la carpeta temporal que envuelve `AppConfig.import_models` y cronometra solo la aplicación `pedidos`; 7 corridas, un proceso nuevo por corrida): 6,4 · 5,9 · 11,3 · 11,4 · 16,3 · 7,1 · 6,1 ms; **mediana 7,1 ms**, rango 5,9 a 16,3 ms. Es el «antes» de esta iteración, medido con un método que sí lo ve. La dispersión (± 5 ms) es del tamaño del efecto esperado: se mide A/B con varias corridas, como hizo la 07-02.
- **Orden de magnitud esperado [inferido]:** seis módulos nuevos más el `__init__`; la 07-02 midió en local ≈ 0,4 ms por módulo solo por existir y en el servidor ≈ 1,8 ms por módulo ([`arranque-en-frio.md`](../../../docs/operacion/arranque-en-frio.md), secciones 2.6 y 3). Eso da de unos 3 a unos 13 ms más en el arranque (siete archivos), dentro del ruido de `aplicacion_lista` (0,28 a 0,69 s en siete arranques, 0,48 s el de la `v7.3`). **No se puede afirmar que el servidor lo muestre**; el criterio es relativo y no bloquea (D6).
- Línea base local de esta redacción, para comparar al ejecutar (misma máquina, `python -X importtime manage.py check`, tres corridas): `pedidos.views` acumulado 52,98 · 27,36 · 27,72 ms (mediana 27,7 ms; la primera corrida es fría); `pedidos.forms` 7,3 y 15,3 ms en dos corridas de otra serie [verificado; cifras del equipo del desarrollador, no del servidor].

### E8. Retroceso con carpetas residuales [verificado en una carpeta temporal fuera del repositorio, Python 3.13.0]

- **`git checkout v7.3-cantidades-decimal` tras el despliegue:** Git borra los archivos versionados de `pedidos/models/` y restituye `pedidos/models.py`; la carpeta puede quedar con un `__pycache__/` (no versionado). Con `models.py` **y** una carpeta `models/` sin `__init__.py` al lado, Python **importa `models.py`** (caso A del experimento).
- **Avance de nuevo** (`models/__init__.py` presente y un `__pycache__/models.cpython-313.pyc` viejo sin su fuente): Python importa el paquete nuevo y **ignora** el `.pyc` huérfano (caso B).
- **Los dos a la vez** (`models.py` y `models/__init__.py` en la misma carpeta): Python importa **el paquete** (caso C). Es lo que hace imposible un estado intermedio probable durante la mudanza.
- Que sea lo mismo con el Python de PythonAnywhere no está comprobado: el comportamiento es el de Python 3.3 en adelante [inferido]. El día 0 lo confirma con `git status --short` limpio y la aplicación arriba.

### E9. Lo que esta iteración no toca [verificado en documentos]

| Tema | Dónde está | Qué hace la 07-03 |
| :--- | :--------- | :---------------- |
| Cotizador por medidas (RDA-031; COT-08 a COT-12; A-10 a A-12; 10-03) | Épica 10 | No crea columnas, medidas ni servicios. `Cotizacion` e `ItemCotizacion` quedan **tal cual** en `models/cotizaciones.py`; el cotizador, cuando llegue, agregará sus columnas allí |
| Política de neto, IVA y bruto (RDA-029) | Épica 14 | No se toca `Producto.save()` ni su `float` (GEN-02: solo anotado) |
| `ENTREGADO` sin uso, `prioridad`, `estado_pago` doble fuente | Épicas 13 y 14, 07-04 | No se tocan los campos |
| Admin de los modelos de negocio (AUD-02-012) | 07-04 | `admin.py` sigue importando de `.models`; no se toca |

## Alcance

1. Crear `pedidos/models/` con los seis módulos de D1 y un `__init__.py` que reexporta los diez modelos con `__all__` (D2), **moviendo el código sin cambiar una línea de lo que hace**: mismos campos, mismos argumentos, mismos métodos, mismos comentarios y mismos nombres.
2. **Eliminar `pedidos/models.py`** (D3: es el único archivo que se mueve y se elimina).
3. Reapuntar a modelo y clase las citas de `logica-de-negocio.md` y los tres comentarios de código (D4).
4. Guardias nuevas en `pedidos/tests/test_capas.py` (D5) y el volcado de estado antes y después.
5. Medir el arranque antes y después (D6) y dejar la sección de despliegue y el día 0 (D7).
6. Documentos vivos: sección 3.23 de `docs/operacion/despliegue.md` (el archivo usa finales de línea CRLF [verificado con `file`]: se conservan), `docs/operacion/arranque-en-frio.md` (cifras del día 0 y esta iteración), bitácora de ejecución y registro.

## Fuera de alcance

- Cualquier cambio de comportamiento, aunque parezca un defecto: se anota en el registro como propuesta (por ejemplo, el `float` de `Producto.save()`, GEN-02; `ENTREGADO`, que no se usa; los `help_text` con tildes inconsistentes).
- Migraciones, formularios (`forms.py`), vistas, servicios, selectores, plantillas, `index.js`, `admin.py`, `requirements.txt` y `settings.py`.
- Cambiar quién importa los modelos: los 63 archivos siguen importando de `pedidos.models` (D2).
- Unificar `estado_pago` (Clase 3, 13-05), reorganizar plantillas (Épica 08) y todo lo del cotizador (RDA-031).
- Reescribir las citas `models.py:NNN` históricas de iteraciones, bitácoras y evidencias (D4).
- Reapuntar las citas de iteraciones pendientes de otras épicas (10-02, 10-03): se hace al ejecutarlas.

## Quién hace qué

| Parte | Agente | Desarrollador |
| :---- | :----: | :-----------: |
| Pasos 0 a 11 en local | Sí | Aprueba el inicio y revisa el diff |
| Revisión de pantallas con Playwright MCP (puerto 8001, base `manzagrafica_e2e`) | Sí, si el MCP está conectado | Si no, revisión manual contra la réplica |
| Datos reales (réplica, puerto 8000) y producción | No | Sí |
| Commit, etiqueta, despliegue y día 0 en PythonAnywhere | No | Sí; el agente entrega los comandos |
| Mover y eliminar `pedidos/models.py` (`AGENTS.md`, sección 6: requiere consulta previa) | Propone | La aprobación de D3 es esa consulta |

## Decisiones (D1 a D7, resueltas por el desarrollador el 2026-12-16)

**Resultado:** D1 a D7, todas las recomendadas. **D3 es la consulta previa** de `AGENTS.md`, sección 6, para mover y eliminar `pedidos/models.py`. Ninguna contradice una RDA aceptada: D1, D2 y D3 aplican la RDA-015 (punto 4); D4 aplica la regla de la nota del 2026-12-07 sobre citas históricas; D5, D6 y D7 son de verificación y despliegue. Las alternativas se conservan como registro (son mías, de la redacción; el desarrollador resolvió con las recomendadas).

### D1. Módulos de `pedidos/models/`

**Resuelta (2026-12-16): seis módulos.**

- **A (resuelta):** `clientes` (`Cliente`), `productos` (`Producto`), `pedidos` (`Pedido`, `ItemPedido`), `pagos` (`Pago`), `cotizaciones` (`Cotizacion`, `ItemCotizacion`, `SecuenciaFolio`) y `registros` (`HistorialBD`, `RegistroEvento`).
- Descartada, un módulo por modelo (diez archivos, algunos de 15 líneas): un ítem vive con su documento y `SecuenciaFolio` solo existe para `Cotizacion.save()`; separarlos agrega importaciones sin aportar claridad, y los nombres por dominio calzan con `views/`, `services/` y `selectors/`.
- Descartada, `Pago` dentro de `pedidos`: el dominio de pagos tiene módulo propio en vistas y servicios (07-01 y 07-02) y queda más fácil de encontrar; el costo es una importación (`pagos → pedidos`) sin ciclo (E2).

**Orden de importación en `__init__.py`** (propuesta): `clientes`, `productos`, `pedidos`, `pagos`, `cotizaciones`, `registros` (dependencias primero). Dentro de cada módulo se conserva el orden relativo actual. Resulta el orden de registro `Cliente, Producto, Pedido, ItemPedido, Pago, SecuenciaFolio, Cotizacion, ItemCotizacion, HistorialBD, RegistroEvento`, distinto del de hoy (`Cliente, Pedido, Pago, Producto, SecuenciaFolio, Cotizacion, ItemPedido, ItemCotizacion, HistorialBD, RegistroEvento`) [derivado]. **Nada de `pedidos/` depende de ese orden** (E3); el volcado lo registra como informativo.

### D2. `__init__.py` reexporta todo, con `__all__`

**Resuelta (2026-12-16): reexportar.** Es una **excepción declarada** a la regla de la 07-02 («`__init__.py` sin reexportar», D1 de la 07-01 y de la 07-02).

- **Por qué la excepción:** aquella regla servía para que un parche sobre un nombre mal apuntado fallara con `AttributeError`. Aquí no hay parches de ruta (E3, 0 sobre `pedidos.models.X`) y, en cambio, **Django solo registra lo que el `__init__.py` importa** (E4): sin reexportación, los modelos no existirían. Además, reexportar mantiene idénticas las 63 importaciones actuales.
- `__all__` lista los diez nombres. La guardia 1 declara la excepción y la guardia 2 exige que `__all__`, los modelos definidos en los módulos y los modelos que Django registra sean **el mismo conjunto**.
- Descartada, `__init__.py` vacío y reapuntar los 63 archivos a `pedidos.models.pedidos`, etc.: toca 63 archivos sin ganar nada, y un olvido haría desaparecer un modelo sin error (E4).
- Descartada, mantener `models.py` como reexportación de un paquete aparte: no pueden coexistir `models.py` y `models/` con sentido, porque el paquete tapa al archivo. **Comprobado** en una carpeta temporal (caso C del experimento de E8): con `models.py` y `models/__init__.py` a la vez, Python importa el paquete.

### D3. Mover y eliminar `pedidos/models.py`

**Resuelta (2026-12-16): se autoriza mover y eliminar solo `pedidos/models.py`.** Es la consulta previa de `AGENTS.md`, sección 6 («eliminar o mover archivos»). No autoriza tocar `pedidos/migrations/`, que sigue exigiendo consulta aparte y que esta iteración no necesita.

### D4. Reapuntar las citas y los tres comentarios

**Resuelta (2026-12-16).** Se reapuntan **a modelo y clase** (por ejemplo `models/pedidos.py::Pedido.valor_venta`, **sin número de línea**, como se hizo con `views.py:NNN` el 2026-12-16): las 28 líneas de `logica-de-negocio.md` (E5) y los tres comentarios de código. **Lo histórico no se reescribe** (iteraciones, bitácoras, evidencias y las filas del registro) y lleva una nota fechada en la definición de la épica, escrita en esta redacción. Los comentarios de código son ediciones de `pedidos/` y `scripts/`, permitidas sin consulta.

### D5. Cómo se demuestra «cero cambios»

**Resuelta (2026-12-16).** Tres capas, ninguna sustituye a las otras:

1. **Guardias en `test_capas.py`** (sección «Guardias»): todo modelo exportado, sin ciclos y tope de líneas, más las que ahí se agregan.
2. **Volcado del estado de los modelos antes y después**, idéntico: campos, `Meta` y métodos propios (hash del código fuente). Se acepta que cambien `__module__`, la lista de módulos cargados y el orden de registro (informativos).
3. **`makemigrations --check --dry-run`** sin cambios.

**Aclaración (E6):** `makemigrations` ve los campos y la `Meta` (orden, nombres, índices), **pero no los métodos ni las propiedades** (`__str__`, `save` con el folio, `Producto.save` con el IVA). Por eso el volcado no es redundante: es lo único que vigila el código de los métodos, y la guardia 5 vigila lo que el volcado no ve (una importación olvidada).

### D6. Arranque: `importtime` relativo, sin tope

**Resuelta (2026-12-16).** Criterio relativo, **mediana de tres corridas antes y después, en la misma consola y el mismo día**, sin tope absoluto; se **avisa y no bloquea** (`AGENTS.md`, sección 11). Igual que la D10 de la 07-02.

**Aviso (E7):** `importtime` **no ve `pedidos.models`** (Django lo importa con `import_module`). Con la medición decidida, el «antes» de los modelos queda vacío. **Propuesta del redactor, sin decidir** (aviso 1): sumar a `importtime` la medición directa del paso 1 (el script de la carpeta temporal que cronometra `import_models`, ya usado en E7), y, en el servidor, un script de solo lectura equivalente que el desarrollador pueda correr antes y después. Si no se aprueba, el día 0 se queda con `importtime` (que sí ve `pedidos.views`, `pedidos.services`, `pedidos.selectors` y, después, los seis submódulos) y con `aplicacion_lista` y `ready_in`, sabiendo que no mide lo que cambia.

### D7. Qué hace el día 0 en producción

**Resuelta (2026-12-16).** Lecturas y **la primera operación real** del negocio, **sin crear datos** (no se crean pedidos ni cotizaciones de prueba: gastan un número visible o un folio correlativo). **No se exige observar editar, duplicar ni convertir una cotización**: solo se **anota** qué se observó y qué no, para dejar el pendiente a la vista. La 07-02 cerró así y dejó cuatro escrituras sin observar (registro, sección 3).

## Decisiones nuevas (P1 a P3, resueltas por el desarrollador el 2026-12-16, al pedir la ejecución)

Cierran el aviso 1 y la petición de visto bueno de las guardias (fila «Complemento de la medición de arranque» del registro, sección 3). Ninguna contradice una RDA.

- **P1 · Medir `import_models` además de `importtime`: sí.** En local, con un script temporal **fuera del repositorio** (el de E7, siete corridas por serie). En el servidor, **un comando corto** en `despliegue.md`, 3.23, **sin archivo nuevo** (no se crea nada en `scripts/diagnostico/`).
- **P2 · Quedan las guardias 5, 7 y 8** (nombres globales sin definir; nadie importa un submódulo desde fuera; los modelos no importan capas superiores). Ya no son «propuesta retirable».
- **P3 · El día 0 incluye `makemigrations --check --dry-run` y `showmigrations pedidos` en el servidor, antes del Reload** (3.23, B.5).
- **La etiqueta `v7.4-modelos-dominio` sigue como propuesta:** la confirma el desarrollador al etiquetar.

## Pasos

Cada paso termina con las pruebas dirigidas del dominio tocado (`python manage.py test pedidos.tests.test_<archivo>`) y, al cierre de cada **bloque**, con la suite completa. **Referencia de la suite:** 1.055 pruebas, 2 omitidas (despliegue de la `v7.3`, 2026-12-16 [documento]; **se vuelve a medir en el paso 1**). La suite tarda entre 12 y 27 minutos [documento: bitácora 07-01]; por eso las dirigidas.

**Por qué este orden:** (1) se mide todo lo que no debe cambiar antes de tocar nada; (2) las guardias se escriben **primero y en rojo**, como en las iteraciones anteriores; (3) la mudanza es **un solo paso**, porque en cuanto existe `models/__init__.py` Python importa el paquete y deja de mirar `models.py` (comprobado, E8): no existe un estado intermedio que se pueda probar; (4) después de la mudanza se verifica con el volcado y con las guardias en verde; (5) las citas y los comentarios van al final, cuando el código ya es el definitivo.

### Bloque A · Línea base y guardias en rojo

0. **Deriva.** `git log --oneline f568d33..HEAD -- pedidos/ PedidosApp/` y `git status --short`. Si cambió `pedidos/models.py` o apareció una migración nueva (por ejemplo, una iteración de la Épica 14), **se vuelven a medir E1 a E7 y se avisa** antes de seguir: los números de este documento valen para `f568d33`.
1. **Línea base.** En la carpeta temporal del agente, **fuera del repositorio**, con la base de pruebas y **datos inventados** (nunca la réplica ni producción):
   - `python manage.py test pedidos` (cifra, `OK`, omitidas), `check`, `makemigrations --check --dry-run` (`No changes detected`) y `showmigrations pedidos` (12 migraciones);
   - **volcado «antes»:** el script de E6 dos veces, comparadas (idénticas);
   - **`importtime`:** `python -X importtime manage.py check`, tres corridas, filtrando `pedidos\.(views|services|selectors|forms|models|validadores)`;
   - **`import_models`:** el script de E7, siete corridas (mediana y rango);
   - `wc -l pedidos/models.py`.
2. **Guardias en rojo.** Agregar a `test_capas.py` las guardias de la sección «Guardias» y actualizar su docstring (declara la excepción de D2). Deben fallar por lo que corresponde (todavía no existe `pedidos/models/`): no por un error de sintaxis.

### Bloque B · La mudanza

3. **Crear `pedidos/models/` y eliminar `pedidos/models.py` en un solo paso (D1, D2, D3).** Orden de trabajo: copiar cada modelo **tal cual** (con sus comentarios, `help_text`, `verbose_name` y orden de campos) al módulo que le toca (tabla de E2); dejar en cada módulo **solo** las importaciones que usa; escribir el `__init__.py` con su docstring (explica por qué reexporta), las seis importaciones en el orden de D1 y `__all__`; recién entonces borrar `models.py`. Cada módulo lleva un docstring corto con el dominio.
4. **Verificación inmediata.** `python manage.py check`; `makemigrations --check --dry-run` (`No changes detected`); **volcado «después»** comparado con el «antes» con `diff` (solo pueden diferir `__module__`, la lista de módulos cargados y el orden de registro); lista de nombres globales sin definir (E6) vacía; guardias en verde; `git diff -M -C --color-moved` para confirmar que cada cuerpo de modelo es el bloque que salió de `models.py`. Pruebas dirigidas: `test_rut_folio` (RUT y folio), `test_cotizaciones`, `test_dinero`, `test_pedidos`, `test_eventos`, `test_historial_clientes`, `test_selectores`, `test_servicios_*` y `test_capas`.
5. **Cierre del bloque B.** Suite completa: las mismas pruebas más las nuevas, 2 omitidas, sin fallos.

### Bloque C · Citas y comentarios (D4)

6. **Los tres comentarios de código** (E5): `pedidos/services/pedidos.py`, `pedidos/tests/test_fechas_locales.py` y `scripts/diagnostico/linea_base.sql`. Se reapuntan a `models/<módulo>.py::<Clase>`. Las pruebas dirigidas de esos archivos pasan igual.
7. **`logica-de-negocio.md`:** las 28 líneas de citas `models.py:NNN` (35 citas explícitas más las listas de números que continúan la cita), a `models/<módulo>.py::<Clase>.<campo o método>`, **sin números de línea**, comprobadas con una búsqueda en el código nuevo (ninguna queda sin verificar). Las líneas 3, 55 y 571 se leen una por una: la 571 es historia del documento y se deja con una nota fechada. Se agrega una frase al aviso del encabezado (como el de `views.py`): las citas históricas de otros documentos se refieren al archivo único anterior a la `v7.4`. **Las citas de `forms.py`, `utils.py`, `mantencion.py`, `admin.py` y las plantillas no se tocan.**

### Bloque D · Cierre

8. **Mutaciones** (tabla «Mutaciones del paso 8»): cada una se hace, se ve en **rojo**, se deshace a mano y se confirma con `git diff`.
9. **Verificación final:**
   - suite completa: las mismas pruebas más las nuevas, 2 omitidas, sin fallos;
   - `check` y `makemigrations --check --dry-run` sin cambios; `showmigrations pedidos` igual;
   - **volcado idéntico** (salvo lo informativo);
   - `wc -l` de cada módulo de `pedidos/models/` ≤ 450;
   - `git diff --stat f568d33 -- pedidos/` fuera de `pedidos/models/`: solo `test_capas.py`, `test_fechas_locales.py` (un comentario) y `services/pedidos.py` (un comentario); **ninguna** importación cambió (D2);
   - consultas por pantalla iguales: las pruebas que cuentan consultas (`test_consultas_por_fila`, `test_eliminar_pedido`, `test_duplicar_items`, `test_abono_edicion`) pasan sin editarse;
   - arranque local, antes y después (D6): `importtime` tres corridas y `import_models` siete, con la mediana y el rango de cada serie;
   - Playwright MCP en el 8001 a 360 × 800 y 1280 × 800, claro y oscuro: listados, detalles y formularios de pedidos, cotizaciones, clientes, productos y pagos, «Estadísticas BD», y los flujos de escritura de siempre (crear pedido con abono, crear y convertir una cotización con folio, ingresar y eliminar un pago, crear cliente y producto desde el formulario). Entrar por `/accounts/login/?next=/pedidos/lista/`, **no** por la portada (aviso 2 de la 07-01).
10. **Documentos vivos.** Sección 3.23 de `despliegue.md` (etiqueta, día 0 y retroceso; **CRLF**), `arranque-en-frio.md` (cifras locales y, tras el día 0, las del servidor), bitácora de ejecución y registro.
11. **Entrega al desarrollador:** resumen de archivos, mensaje de commit sugerido (`Épica 7 - Iteración 07-03: …`, una línea de máximo 200 caracteres) y los comandos del despliegue. El commit, la etiqueta y el despliegue los hace el desarrollador.

### Mutaciones del paso 8 (propuestas)

| # | Mutación temporal | Debe ponerse en rojo |
| :- | :---------------- | :------------------- |
| M1 | Quitar `SecuenciaFolio` de `__init__.py` (importación y `__all__`) | Guardia 2 y `makemigrations --check` (propondría eliminar el modelo) |
| M2 | Definir un undécimo modelo en un módulo sin exportarlo | Guardia 2 (Django no lo registra; sin la guardia nadie lo vería) |
| M3 | `from .pagos import Pago` dentro de `models/pedidos.py` | Guardia 3 (ciclo) |
| M4 | Borrar `from django.db.models import Sum` de `models/pedidos.py` | Guardia 5 (nombre sin definir); el volcado **no** lo ve (mismo hash) |
| M5 | Cambiar el `ordering` de `Pago` | Volcado y `makemigrations --check` |
| M6 | Cambiar el texto de `Cliente.__str__` | Volcado; **`makemigrations --check` no** (demuestra la aclaración de D5) |
| M7 | Agregar comentarios hasta pasar las 450 líneas en un módulo | Guardia 4 (tope) |
| M8 | `from ..services import pagos` dentro de `models/pagos.py` | Guardia 8 (los modelos no importan capas superiores) |
| M9 | Dejar un `from pedidos.models.clientes import Cliente` en otro archivo | Guardia 7 (todos importan del paquete) |

## Guardias (`pedidos/tests/test_capas.py`, `SimpleTestCase`, sobre `ast`; la guardia 2 también consulta el registro de aplicaciones de Django, que no necesita base)

1. **`models/__init__.py` reexporta, y es la excepción declarada** a «`__init__.py` sin reexportar» de `services/` y `selectors/` (D2): su docstring lo dice, define `__all__` y no define clases. Las guardias de la 07-02 (formas de `services/` y `selectors/`) no cambian.
2. **Todo modelo está exportado:** el conjunto de clases que heredan de `models.Model` en `pedidos/models/*.py`, el de `__all__` y el de `apps.get_app_config('pedidos').get_models()` son **el mismo** (los diez nombres, y solo esos); cada nombre de `__all__` se resuelve a una clase cuyo `__module__` es `pedidos.models.<módulo>` y el módulo es uno de los seis de D1.
3. **Sin ciclos y con dependencias permitidas** (tabla de E2): `clientes`, `productos` y `registros` no importan hermanos; `pedidos` importa `clientes` y `productos`; `pagos`, `pedidos`; `cotizaciones`, `clientes` y `productos`. El grafo de importaciones relativas entre módulos es un árbol sin ciclos.
4. **Tope de 450 líneas** por módulo de `pedidos/models/`, `__init__.py` incluido (mismo criterio que `views/`, `services/` y `selectors/`).
5. **Ningún nombre global sin definir** en los módulos de modelos (`symtable`; E6). **Es una guardia agregada por esta redacción** (aviso 3): si el desarrollador no la quiere, se retira sin afectar a las demás.
6. **`pedidos/models.py` ya no existe** y `pedidos.models` es un paquete (`__path__`), como la guardia de `consultas.py` en la 07-02.
7. **Nadie importa un submódulo de los modelos desde fuera de `pedidos/models/`:** ningún `from .models.<módulo> import …` ni `from pedidos.models.<módulo> import …` en `pedidos/`, `PedidosApp/` y `scripts/` (la fachada del `__init__` es la única puerta; D2). Las pruebas pueden importar el paquete.
8. **Los modelos no importan capas superiores:** ningún módulo de `models/` importa `views`, `services`, `selectors`, `forms` ni `utils`; solo Django, la biblioteca estándar, `..validadores` y sus hermanos.

## Cómo se demuestra «cero cambios»

1. **Volcado idéntico** (paso 4 y paso 9): campos, `Meta` y hash del código de cada método y propiedad, salvo `__module__`, módulos cargados y orden de registro.
2. **`makemigrations --check --dry-run`** sin cambios y `showmigrations pedidos` igual (12 migraciones, sin una nueva).
3. **La suite entera en verde:** las mismas pruebas, sin borrar ni saltar ninguna, más las guardias nuevas. **No cambia ninguna prueba existente** (E3): ni parches ni lecturas de código como texto apuntan a `pedidos.models`.
4. **Ninguna importación cambió** fuera de `pedidos/models/` (paso 9, `git diff --stat`).
5. **`git diff -M -C --color-moved`:** el cuerpo de cada modelo es el bloque que salió de `models.py`; se revisa cada diferencia.
6. **Mismo número de consultas** por pantalla (las pruebas que cuentan consultas, sin editar).
7. **Playwright MCP** sobre las pantallas y los flujos de escritura (paso 9).

## Despliegue y día 0 (lo hace el desarrollador)

Según `docs/operacion/despliegue.md`: etiqueta anotada **`v7.4-modelos-dominio`** (propuesta), checkout de la etiqueta, **sin `pip`, `migrate` ni `collectstatic`**, recarga de la web app. Sección propia: 3.23 (se escribe en la ejecución).

**Antes (en tu PC):** suite en verde (1.055 y las nuevas, 2 omitidas; vuelve a contarlas), `makemigrations --check --dry-run` → `No changes detected`, `check` sin problemas, `git log --oneline v7.3-cantidades-decimal..main` (si una iteración de la Épica 14 entró, viaja junta: se decide antes) y los diffs de `requirements.txt`, `pedidos/migrations` y `pedidos/static` contra `v7.3-cantidades-decimal` **vacíos**. `git diff --stat v7.3-cantidades-decimal -- pedidos/` debe mostrar `pedidos/models.py` eliminado, `pedidos/models/` nuevo, `test_capas.py`, y los dos comentarios (`services/pedidos.py` y `test_fechas_locales.py`).

Desde la consola de PythonAnywhere, con el entorno virtual activo:

1. **Antes del checkout** (con `v7.3-cantidades-decimal` desplegada): `python -X importtime manage.py check 2>&1 | grep -E 'pedidos\.(views|services|selectors|forms|models|validadores)'`, **tres corridas**; anota el acumulado de `pedidos.views` y de `pedidos.forms` (control) y saca la mediana. Cada corrida cuenta para los 100 segundos diarios de CPU de las consolas (la 07-02 usó seis corridas y el contador marcó 4,73 s). **Si se aprueba el complemento de D6 (aviso 1):** el script de solo lectura, antes y después.
2. Checkout de la etiqueta como en 3.2. Los diffs de requisitos, migraciones y estáticos contra `v7.3-cantidades-decimal` salen **vacíos**.
3. `git describe --tags` → `v7.4-modelos-dominio` y `git status --short` **vacío**.
4. **Después del checkout:** las mismas tres corridas de `importtime`, en la misma consola y el mismo día. Ahora aparecen los seis submódulos de modelos (`pedidos.models.clientes`, etc.): anótalos, pero **no tienen «antes»** (E7).
5. **`python manage.py makemigrations --check --dry-run`** → `No changes detected` y `python manage.py showmigrations pedidos` (12 aplicadas): comprobación de solo lectura de que el código nuevo ve el mismo esquema que la base de producción. **Esta es la comprobación central de la iteración.**
6. **Un solo Reload** y una sola línea `Starting uWSGI` (3.6). Con el comando de `arranque-en-frio.md`, sección 5: `aplicacion_lista` con cifra y `ready_in`. **A diferencia de la 07-01 y la 07-02, aquí sí cuenta:** los modelos se importan al arrancar. Referencia: 0,28 a 0,69 s en siete arranques, 0,48 s la `v7.3`; un valor dentro de ese rango no es evidencia de nada en ninguna dirección, y uno fuera se anota y se mira.
7. **Si la aplicación no levanta** (no sale `ready in`, o la web muestra el error de uWSGI), **retroceso inmediato**: un `ImportError` en un modelo tumba el arranque entero, no una pantalla.
8. **Lecturas, sin escribir (D7):** panel, lista y detalle de un pedido (cliente, saldo y porcentaje pagado), lista y detalle de una cotización (el folio), lista de pagos, clientes (RUT y teléfono), productos (IVA y valor bruto), estadísticas de pedidos y de pagos, trabajo semanal, «Estadísticas BD» y «Respaldar BD». **No crees ni borres nada.**
9. `server.log`: `nivel=ERROR` antes y después (referencia: 27 al 2026-12-16; vuelve a contarlos); ninguna línea con `pedidos.models`.
10. **La primera operación real del negocio** (D7): **anota cuál fue** (crear un pedido ejercita `Pedido`, `ItemPedido`, `Pago` y `RegistroEvento`; crear una cotización, además, `SecuenciaFolio` y el folio) y que no apareció un `nivel=ERROR` nuevo. **No se exige** ver editar, duplicar ni convertir; lo que no se observó se anota (cuatro escrituras ya estaban sin observar desde la 07-02).
11. **Cierre antes de «Run until»** (**2027-01-15** [dicho]) o renueva antes.

**Retroceso:** `docs/operacion/retroceso.md`, caso 1 (sin migraciones, sin estáticos): `git checkout v7.3-cantidades-decimal` y un Reload. Se retrocede ante una aplicación que no levanta, un 5xx en cualquier pantalla, un `nivel=ERROR` nuevo o un `makemigrations --check` distinto de `No changes detected`. No hay datos que deshacer. Una carpeta `pedidos/models/` que queda solo con `__pycache__/` no rompe nada (E8); `git status --short` limpio lo confirma.

## Criterios de aceptación

- [x] `pedidos/models/` existe con los seis módulos de D1 y un `__init__.py` que reexporta los diez modelos con `__all__`; `pedidos/models.py` ya no existe (D3). *(2026-12-16: siete archivos, 435 líneas en total; ver «Resultado de la ejecución».)*
- [x] El volcado de estado «después» es idéntico al «antes», salvo `__module__`, módulos cargados y orden de registro (D5). *(`modelos identicos: True`; 40.706 bytes antes.)*
- [x] `makemigrations --check --dry-run` dice `No changes detected`; no hay migraciones nuevas ni editadas; `showmigrations pedidos` da lo mismo. *(En la base local: 6 de 12 aplicadas, antes y después; ver el hallazgo.)*
- [x] Los 63 archivos que importan modelos no cambiaron su importación (`git diff --stat`). *(Fuera de `pedidos/models/`, solo cambian `test_capas.py` y un comentario en `services/pedidos.py` y en `test_fechas_locales.py`.)*
- [x] Guardias 1 a 8 en verde (la 5, 7 y 8 quedaron por la decisión P2); las mutaciones M1 a M9 constan en la bitácora, todas en rojo y deshechas.
- [x] Ningún módulo de `pedidos/models/` supera las 450 líneas. *(El mayor, `cotizaciones.py`, 126.)*
- [x] Suite completa en verde: las mismas pruebas más las nuevas, 2 omitidas; `check` sin cambios. *(1.055 antes; 1.063 después, `OK`, 2 omitidas.)*
- [x] Los tres comentarios de código y las 28 líneas de `logica-de-negocio.md` apuntan a modelo y clase, sin números de línea (D4); lo histórico, intacto. *(50 citas comprobadas una por una, 0 sin resolver, 0 `models.py:NNN` restantes.)*
- [x] `importtime` (tres corridas) y `import_models` (siete) antes y después registrados en local y, en el día 0, `importtime` en el servidor (D6); el aumento, si lo hay, se **avisa**. *(Local: `import_models` +4,4 ms. Servidor, 2026-12-16 [consola]: `import_models` 7,37 → 9,86 ms (+2,5 ms, +34 %), `pedidos.views` 29,9 → 30,8 ms y `pedidos.forms` 10,7 → 7,4 ms (medianas de tres, dentro del ruido). Se avisa; no bloquea.)*
- [x] Revisión de pantallas y flujos de escritura con Playwright MCP, o revisión manual del desarrollador. *(Hecha con Playwright MCP en el 8001; «Estadísticas BD» queda para el desarrollador: es solo de superusuario.)*
- [x] Documentos vivos (sección 3.23 de `despliegue.md`, `arranque-en-frio.md`), bitácora de ejecución y registro al día; estado `En revisión`.
- [x] **Día 0 (el desarrollador):** un solo `Starting uWSGI`; `makemigrations --check --dry-run` en el servidor sin cambios; pantallas de lectura sin error; sin `nivel=ERROR` nuevo; la primera operación real anotada (D7). *(2026-12-16 y 17 [consola, dicho]: un solo `Starting uWSGI` a las 23:58:58; `makemigrations` sin cambios y 12 migraciones `[X]`; pantallas de lectura sin errores; 27 y 27 `nivel=ERROR`, 0 desde el Reload. **Con una salvedad:** no hubo una operación real del negocio; lo anotado es una prueba del desarrollador, no la «primera operación real» que pedía D7, y además creó un dato (D7 decía «sin crear datos»). Ver «Resultado del día 0 en producción».)*

## Riesgos

| Riesgo | Efecto | Mitigación |
| :----- | :----- | :--------- |
| Un modelo queda fuera del `__init__.py` | Django no lo registra, sin error; `makemigrations` propondría borrar su tabla | Guardia 2 y mutaciones M1 y M2; `makemigrations --check` |
| Un método movido pierde una importación | Mismo código, mismo hash; falla con `NameError` al ejecutarse (`Sum`, `transaction`, `timezone`…) | Guardia 5 (M4), tabla de importaciones de E2, pruebas dirigidas de folio, saldo y vencimiento |
| Un campo o su `Meta` cambia sin querer al copiar | Una migración inesperada, o un cambio de columna | Volcado idéntico y `makemigrations --check` (M5) |
| Un `__str__` o `save` cambia sin querer | `makemigrations` no lo ve | Volcado con hash del código (M6) y las pruebas |
| Ciclo de importación entre módulos | `ImportError` o un nombre a medio cargar al arrancar | Guardia 3 (M3); el grafo de E2 no tiene ciclos |
| Estado intermedio no probable (`models/` tapa a `models.py`) | Una mudanza a medias deja la aplicación sin modelos | Mudanza en un solo paso (paso 3); nada se prueba hasta terminarla |
| El arranque en frío sube | Un arranque más lento en un plan que hiberna; **`aplicacion_lista` y `ready in` sí lo reflejan** | D6, `import_models` A/B local y `importtime` antes y después en el servidor; el aumento esperado (de unos 3 a unos 13 ms [inferido]) está dentro del ruido |
| `importtime` no ve los modelos | El «antes» del criterio relativo queda vacío | Aviso 1 y complemento propuesto |
| La aplicación no levanta en el servidor | Un `ImportError` tumba todo el arranque, no una pantalla | `makemigrations --check` y el arranque en local; día 0 con retroceso inmediato |
| Un arreglo de la Épica 14 modifica `models.py` en medio | Mudanza sobre un archivo que cambió, o una migración nueva | Paso 0; `git log` antes de etiquetar |
| Citas históricas `models.py:NNN` que ya no calzan | Confusión al leer bitácoras antiguas | Nota fechada en la definición de la épica |
| La suite tarda 12 a 27 minutos | Muchas corridas completas | Pruebas dirigidas por paso; la completa al cierre de cada bloque |

## Qué se aprende

- **Django registra lo que el `__init__.py` importa, y nada más.** Un modelo fuera de ahí no da error: desaparece. Por eso esta es la única división de la épica con un `__init__.py` que reexporta.
- **`makemigrations` ve campos y `Meta`, no métodos.** Una mudanza de modelos pura necesita, además, una comparación del código de los métodos.
- **Mover código no es lo mismo que mover sus importaciones.** El mismo texto con una importación menos pasa todas las comparaciones de texto y falla al ejecutarse.
- **Una medición solo vale si ve lo que quiere medir.** `importtime` no ve lo que Django importa con `import_module`; la medición decidida (D6) hay que complementarla o aceptar que no cubre los modelos.
- **No todo se carga en la primera petición:** los modelos se importan al arrancar, así que su costo sí aparece en `aplicacion_lista`.

## Contradicciones y avisos

1. **`importtime` no ve `pedidos.models` (D6).** Verificado en local (E7): ni `pedidos.models` ni `django.contrib.auth.models` dejan línea, y `importlib.import_module` no deja línea de ningún módulo. El criterio relativo de D6 (mediana de tres corridas antes y después) **no puede comparar los modelos**: antes no hay cifra, y después solo aparecen los seis submódulos. **Propuesta, sin decidir (`PENDIENTE_DESARROLLADOR`, registro, sección 3):** complementar con la medición directa de `import_models` (en local, el script del paso 1; en el servidor, un script de solo lectura equivalente, que se entregaría en `scripts/diagnostico/` o en el texto del despliegue). Si no se aprueba, el día 0 mide lo que `importtime` alcanza (`pedidos.views` y compañía, `aplicacion_lista`, `ready_in`) y la bitácora dice que **no mide lo que cambia**.
2. **D2 contradice la letra de la regla «`__init__.py` sin reexportar»** de la 07-01 y la 07-02. Es una **excepción declarada y justificada**: Django solo registra lo que el `__init__.py` importa (E4) y no hay parches de ruta que proteger (E3). La guardia 1 y el docstring de `test_capas.py` la dejan escrita para que nadie la lea como un olvido.
3. **Una guardia que no se pidió (la 5, nombres globales sin definir).** Sale de un hallazgo (E6): el volcado, que D5 pide, no ve una importación olvidada. Va como propuesta de esta redacción dentro de D5; no cambia ninguna decisión. Si el desarrollador la prefiere fuera, el riesgo queda cubierto por las pruebas dirigidas, que no ejercitan todos los métodos (por ejemplo, no hay garantía de que alguna prueba llame a `HistorialBD.__str__`) [inferido].
4. **El orden de registro de los modelos cambia** (D1: `Producto` y `ItemPedido` pasan antes) [derivado]. Nada de `pedidos/` depende de él (E3). En una base de pruebas nueva podría cambiar el orden de ciertas filas creadas por `migrate` (tipos de contenido y permisos), sin efecto en producción, donde no se ejecuta `migrate` [inferido].
5. **La excepción de `AGENTS.md`, sección 6** (mover y eliminar archivos) cubre solo `pedidos/models.py` (D3). Crear los archivos nuevos de `pedidos/models/` no es mover ni eliminar. Las **migraciones no se tocan**: ninguna se necesita.
6. **Citas `models.py:NNN`.** `logica-de-negocio.md` se reapunta (D4); las demás son históricas y no se reescriben. Las iteraciones pendientes 10-02 y 10-03 citan `models.py`; se reapuntan en su ejecución, y la 10-03 **no se toca aquí** (cotizador).
7. **Documentos protegidos.** Ninguno nombra `models` [verificado con `Grep`]: no hay propuesta de cambio para `AGENTS.md`, `DESIGN.md`, el `README.md` de la raíz ni `_planificacion/README.md`.
8. **`despliegue.md` usa finales de línea CRLF** [verificado con `file`]; la sección 3.23 y la fila de la sección 5 se escriben conservándolos. Los demás archivos de esta iteración y de su bitácora usan LF.
9. **Sin etiqueta fijada.** `v7.4-modelos-dominio` es una propuesta; el nombre lo confirma el desarrollador al etiquetar.

## Resultado de la ejecución (2026-12-16, en local; detalle en la [bitácora de ejecución](../../99_bitacora/epica-07-arquitectura-codigo/bitacora-07-03-ejecucion.md))

Base: `main`, `8a803e3` (solo documentos sobre `f568d33`), árbol limpio; paso 0 sin deriva. Todo [verificado] con la base de pruebas y datos inventados, salvo lo que dice otra marca.

| Qué | Resultado |
| :-- | :-------- |
| Archivos | `pedidos/models/` con `__init__.py` (34 líneas), `clientes` (37), `productos` (45), `pedidos` (90), `pagos` (32), `cotizaciones` (126) y `registros` (71): 435 líneas en total, contra las 364 de `models.py`. Ninguno pasa de 450. `pedidos/models.py` eliminado (D3) |
| «Tal cual» | Cada una de las 10 clases (con el comentario que la precede) está idéntica, carácter por carácter, en su módulo, y las líneas no vacías del original son exactamente las de los módulos nuevos, salvo las cabeceras (script de solo lectura, fuera del repositorio) |
| Suite | Antes 1.055 pruebas, `OK`, 2 omitidas, 1.579,9 s (con el equipo en uso paralelo). Después 1.063 (las mismas más 8 guardias), `OK`, 2 omitidas, 1.044,1 s al cerrar el bloque B y 1.081,5 s la corrida final. Dirigidas: 293 y 130 `OK` |
| Volcado del estado | Antes dos corridas idénticas, 40.706 bytes. Después: `modelos identicos: True` (10 modelos, 77 campos y relaciones, 61 elementos propios). Cambian solo lo informativo: `__module__` de cada modelo, los 7 módulos cargados y el orden de registro. Globales sin definir: vacío en los 7 módulos |
| `check` / `makemigrations --check --dry-run` | Sin problemas / `No changes detected`, antes y después. Sin migraciones nuevas ni editadas |
| Importaciones | Fuera de `pedidos/models/`, solo cambian `test_capas.py` (+215) y un comentario en `services/pedidos.py` y `test_fechas_locales.py`; más un comentario en `scripts/diagnostico/linea_base.sql` y 30 líneas de `logica-de-negocio.md`. Ninguna importación cambió |
| Arranque (local) | `import_models`, mediana de 7 corridas: 7,4 ms (6,0 a 11,5) antes y 11,8 ms (8,8 a 17,2) después: **+4,4 ms (+60 %)**, dentro de lo esperado; se avisa, no bloquea. `importtime` de `pedidos.views`: mediana 32,0 → 29,2 ms; `pedidos.forms` (control) 9,5 → 10,0 ms; los seis submódulos ya aparecen (0 antes). Ver `arranque-en-frio.md`, 2.7 |
| Citas (D4) | 28 líneas de `logica-de-negocio.md` reapuntadas más el encabezado y la línea de historia (30 líneas); **50 citas `models/<módulo>.py::<Clase>.<nombre>` comprobadas con `ast`, 0 sin resolver, 0 `models.py:NNN` restantes**. Tres comentarios de código reapuntados |
| Pantallas y flujos | Playwright MCP en el 8001 (base `manzagrafica_e2e`): lista y detalle de pedidos, cotizaciones, clientes, productos y pagos, estadísticas de pedidos y de pagos, trabajo semanal y los formularios nuevos, a 360 × 800 y 1280 × 800, claro y oscuro: sin desborde horizontal en lo que se midió y sin errores de consola nuevos (qué se midió y qué solo se cargó, en la bitácora; «Estadísticas BD» no se revisó). Flujos de escritura: cliente y producto desde su formulario y desde el modal rápido, pedido con abono, pago ingresado y eliminado, cotización creada (folio correlativo) y convertida con abono. Servidor apagado al terminar (`000`) |

**Mutaciones del paso 8** (hechas, vistas en rojo, deshechas a mano y comprobadas: los siete módulos y `test_capas.py` idénticos a la copia tomada antes, `git diff` sin `admin.py` ni migraciones). Lo observado difiere de la tabla de propuestas en tres puntos, que se anotan:

| # | Qué se hizo | Lo que se puso en rojo |
| :- | :---------- | :--------------------- |
| M1 | Quitar `SecuenciaFolio` del `__init__.py` (importación y `__all__`) | Guardia 2. **`makemigrations --check` dijo `No changes detected`** (la tabla proponía que lo vería): `SecuenciaFolio` sigue definida en `cotizaciones.py`, que se importa por `Cotizacion`, así que Django la registra igual. Solo la guardia 2 lo ve |
| M2 | Undécimo modelo en `productos.py`, sin exportar | Guardia 2 y `makemigrations` (propone `0013_modelodemutacion`; con `--dry-run` no se crea). **M2b (extra):** un séptimo módulo con un modelo que nadie importa: Django **no lo registra y `makemigrations` dice `No changes detected`**; las guardias se ponen en rojo (7 pruebas, por «los módulos de modelos son los seis de D1»). Es el riesgo que describe E4, visto |
| M3 | `from .pagos import Pago` en `models/pedidos.py` | Arriba del módulo: **la aplicación ni arranca** (`ImportError` circular). Al final del módulo: guardia 3, por dependencia no permitida y por ciclo (`pagos → pedidos → pagos`) |
| M4 | Borrar `from django.db.models import Sum` de `models/pedidos.py` | Guardia 5 (`modulo='pedidos'`). El volcado de métodos dio `modelos identicos: True` y `makemigrations` no vio nada: demostrado que ninguno de los dos lo ve |
| M5 | `ordering` de `Pago` a `['fecha']` | Volcado (`Pago`, `meta`) y `makemigrations` (propone `0013_alter_pago_options`) |
| M6 | `Cliente.__str__` devuelve `nombre.upper()` | Volcado (`Cliente`, `propios`); `makemigrations` y las guardias no |
| M7 | 330 líneas de comentarios en `cotizaciones.py` (456 líneas) | Guardia 4 (`456 not less than or equal to 450`) |
| M8 | `from ..services import pagos` en `models/pagos.py` | Arriba del módulo: la aplicación no arranca (`ImportError` circular, porque cualquier capa superior importa los modelos). Dentro de una función: guardia 8 (`{'services'}`) |
| M9 | `from pedidos.models.clientes import Cliente` en `admin.py` | Guardia 7 (`[6]`, la línea) |

**Hallazgos de la ejecución:**

1. **La expectativa de M1 y de M2 sobre `makemigrations` era inexacta** (ver arriba): un modelo cuyo módulo importa otro módulo del paquete queda registrado aunque el `__init__.py` no lo nombre. `makemigrations` solo se enteraría de un modelo si **todo su módulo** queda sin importar, y entonces no propone borrar nada: no dice nada. La guardia 2 y la que exige exactamente los seis módulos son la única defensa. [verificado]
2. **Un `ImportError` por ciclo o por importar una capa superior tumba el arranque**, no solo la guardia: M3 (arriba) y M8 (arriba) lo muestran. Las guardias 3 y 8 existen para el resto de formas (por ejemplo una importación dentro de una función). [verificado]
3. **`showmigrations pedidos` en la base local muestra 6 de las 12 migraciones aplicadas** (0001 a 0006), antes y después. No es de esta iteración y no se tocó (`migrate` exige consulta): la suite no depende de ella (crea su propia base) y la base del puerto 8001 es otra. El desarrollador sabrá si es lo esperado de su réplica. [verificado]
4. **`pagos/ingresar/` deja un `ReferenceError: $ is not defined` en la consola** (un script en línea usa jQuery antes de que cargue). Es **anterior a esta iteración** (no se tocó ninguna plantilla ni JavaScript) y no impide ingresar el pago. **Ya estaba registrado** como propuesta (sección 4 del registro); sin tocarlo. [verificado en el 8001; que sea anterior, por el `git status`]
5. **A 360 px la barra lateral fija tapa el formulario** y Playwright no puede pulsar los botones (el cursor lo recibe la barra): se completaron los flujos a 1280 px. También anterior a esta iteración y asunto de la Épica 08. [verificado en el 8001]
6. **`git diff -M -C --color-moved` no se pudo usar sobre los archivos nuevos** sin `git add` (que no se ejecuta): lo reemplaza la comparación por script de «Tal cual». [verificado]

**Avisos resueltos:** el 1 (medición de `import_models`, P1) y el 3 (guardia 5, P2). El 2, el 4, el 5, el 6, el 7, el 8 y el 9 siguen como estaban escritos.

**No se pudo verificar:** el efecto en el servidor (`importtime`, `import_models`, `aplicacion_lista`, `ready in`); que el comando de `import_models` de 3.23 imprima en PythonAnywhere (en local sí); `makemigrations --check` y `showmigrations pedidos` contra la base de producción; «Estadísticas BD» y el resto de `/base_datos/` (solo superusuario); nada con la réplica ni con datos reales; el retroceso con carpetas residuales en el servidor (E8, solo en local). *(Actualización 2026-12-17: el efecto en el servidor, `makemigrations` y `showmigrations` contra la base de producción y `import_models` en PythonAnywhere se midieron en el día 0; ver abajo. «Estadísticas BD» y la réplica siguen fuera de lo verificado por el agente; el retroceso no se necesitó.)*

## Resultado del día 0 en producción (2026-12-16 y 17; cierre `Terminada` el 2026-12-17)

Lo de producción es [consola] (salida que pegó el desarrollador) o [dicho] por él; [verificado en documentos] y [derivado] se marcan donde aparecen. Horas de Chile. Detalle y procedimiento en la [bitácora de ejecución](../../99_bitacora/epica-07-arquitectura-codigo/bitacora-07-03-ejecucion.md), apartado «Día 0 en producción», y en [`despliegue.md`, 3.23 y sección 5](../../../docs/operacion/despliegue.md).

| Qué | Resultado |
| :-- | :-------- |
| Etiqueta | `v7.4-modelos-dominio`, anotada, objeto `e3a6f9c` sobre `55f49f7`; partida y retroceso `v7.3-cantidades-decimal` (`50493a9`) [consola; etiqueta, objeto y commit comprobados con `git`, solo lectura]. Sin migraciones, `pip`, `collectstatic` ni respaldo previo |
| PC (antes de subir) | 1.063 pruebas, `OK`, 2 omitidas, 866 s; `makemigrations --check --dry-run` sin cambios; `check --deploy` local con `W004`, `W008`, `W009`, `W012` y `W016` (no cuentan: cuenta el del servidor); 14 archivos fuera de `docs/` y `_planificacion/` (+657 −370); los diffs de `requirements.txt`, `pedidos/migrations` y `pedidos/static` contra `v7.3-cantidades-decimal`, vacíos [consola]. Los 14 archivos son los 11 de `pedidos/` (+652 −367), `scripts/diagnostico/linea_base.sql` y dos de `.claude/` (`README.md` y `settings.json`, sin efecto en el servidor) [verificado con `git diff`, solo lectura] |
| Servidor, comprobaciones de solo lectura (el plan las pedía antes del Reload; la hora de cada una no se informó) | Checkout limpio; `pedidos/` con 11 archivos (+652 −367), igual que en el PC; `makemigrations --check --dry-run` → sin cambios y `showmigrations pedidos` con las **12 migraciones en `[X]`** (la comprobación central, P3); `check --deploy` solo con `W005` y `W021` [consola] |
| `import_models`, 7 corridas (mediana) | 7,37 → **9,86 ms** (**+2,5 ms, +34 %**; local +4,4 ms) [consola]. Solo advertencia (D6). El comando de 3.23 imprimió en el servidor |
| `importtime`, 3 corridas (mediana) | `pedidos.views` 29,9 → 30,8 ms (+0,9); `pedidos.forms` (control) 10,7 → 7,4 ms (−3,3): los dos dentro del ruido [consola]. Los seis submódulos de modelos aparecen: en la primera corrida de «después» sumaron ≈ 97 ms (compilar los `.pyc` nuevos [inferido]) y luego ≈ 10 a 15 ms |
| Arranque | Un solo `Starting uWSGI`, 2026-12-16 23:58:58; `aplicacion_lista` **0,68 s** y `ready_in` **2 s** (referencia 0,28 a 0,69 s; `v7.3`: 0,48 s y 1 s) [consola]. **Borde alto del rango, una sola muestra, sin causa atribuida** (advertencia 1) |
| Pantallas | Las de lectura del paso B.8 (panel, pedidos, cotizaciones, pagos, clientes, productos, estadísticas, trabajo semanal, «Estadísticas BD» y «Respaldar BD»), sin errores [dicho] |
| `server.log` | `nivel=ERROR`: 27 antes, 27 después y **0 desde el Reload** (revisado el 2026-12-17 a las 08:10:47, después de la prueba del desarrollador); **0 líneas con `pedidos.models`** [consola] |
| Mantención diaria | 2026-12-17 00:01:43: métricas y purga «hecho», respaldo «no corresponde hoy»; 0,60 s y CPU 0,01 s [consola]. Es la primera visita autenticada tras el Reload, así que ejercitó los modelos de registro (`HistorialBD` y `RegistroEvento`) [inferido] |
| Escrituras | **Prueba del desarrollador, no operación real:** `pedido_creado` 08:06:08, `pedido_modificado` 08:07:11 y `pedido_eliminado` 08:07:28, de un cliente de prueba; sin `nivel=ERROR` nuevo. Gastó un número de pedido visible. **Hasta entonces no hubo ninguna operación real del negocio** [consola, dicho] |
| Retroceso | No se necesitó [inferido: no se informó ninguno] |

**Qué dice este resultado, y qué no:**

- **El esquema y el arranque están sanos:** el código nuevo ve las 12 migraciones y el mismo esquema que la base de producción, la aplicación levantó con un solo Reload y no apareció un error nuevo. Es lo que la iteración tenía que demostrar.
- **El aumento de `import_models` en el servidor (+2,5 ms) es menor que el local (+4,4 ms) y que el esperado (de unos 10 a unos 13 ms [inferido]).** La extrapolación «≈ 1,8 ms por módulo» de la 07-02 no se sostuvo, igual que no se había sostenido el factor servidor/local de la 07-01: no hay un factor estable [inferido]. La advertencia queda hecha y no bloquea.
- **`aplicacion_lista` 0,68 s no se puede atribuir a los modelos.** El aumento medido en el servidor es de 2,5 ms; la diferencia con los 0,48 s de la `v7.3` es de 0,20 s, unas 80 veces mayor [derivado]. Con una sola muestra y un rango de siete arranques (0,28 a 0,69 s), lo razonable es un arranque más lento por otra causa (caché fría, hibernación) [inferido]; se vuelve a mirar en el siguiente arranque en frío (fila abierta del registro).
- **Advertencia 2, la que más importa: la prueba del desarrollador no es una operación real.** Ejercitó `Pedido`, `ItemPedido` y `RegistroEvento` en producción (crear, modificar y eliminar); no se informó si el pedido llevó abono (`Pago`), y `Cotizacion` y `SecuenciaFolio` no se ejercitaron. **Sin observar en producción con la `v7.4`** (solo las cubren las pruebas): duplicar un pedido, convertir una cotización, editar una cotización, registrar un pago y una cotización con decimales. D7 no exigía observarlas, solo anotarlas, y se anotan. Quien las use por primera vez debe mirar `server.log` buscando un `nivel=ERROR` nuevo.
- **La prueba incumplió «sin crear datos» (D7)** y gastó un número de pedido visible; el pedido se eliminó, y eliminar no devuelve el número de una columna autoincremental [inferido]; si el cliente de prueba sigue en la base, no se informó. Se anota como hecho, no como falta del cierre.
