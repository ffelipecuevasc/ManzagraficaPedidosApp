# Bitácora 07-03 · Redacción

- **Fecha:** 2026-12-16
- **Iteración:** [07-03 · Modelos por dominio](../../10_epicas/epica-07-arquitectura-codigo/iteracion-07-03-modelos-por-dominio.md)
- **Tipo:** redacción, solo documentos. No se tocó código, pruebas, plantillas ni migraciones. **No se ejecutó la suite.** Se ejecutaron comandos de solo lectura de la aplicación (`check`, `makemigrations --check --dry-run`, `python -X importtime manage.py check`) y scripts de medición que viven en la carpeta temporal del agente, **fuera del repositorio**.
- **Base:** `main`, commit `f568d33`, árbol limpio al empezar (`git status --short` sin salida). `git` solo de lectura.
- **Marcas:** [verificado] lo medí o leí con el comando que se cita; [documento] consta en otro documento; [dicho] lo afirmó el desarrollador en el encargo; [derivado] cálculo mío sobre datos verificados; [inferido] deducción mía no comprobada.

## Qué se leyó

- **Planificación:** `AGENTS.md` (completo, llegó con el contexto); `definicion-epica-07.md` completa; la 07-02 completa (el molde de estructura); la 07-01 solo por referencia desde la 07-02 (no se releyó entera); la bitácora de redacción de la 07-02 completa; del registro, la cabecera, la sección 0, la tabla de la Épica 07, el comienzo de la sección 3 y sus filas de la 07-02 (por recortes de línea), el final del historial y el formato de «Estados anteriores»; de `decisiones.md`, la RDA-007 y la RDA-015 completas; de `despliegue.md`, las secciones 3.21, 3.22 y 5 (esta última, solo las primeras columnas); `docs/operacion/arranque-en-frio.md` completo.
- **Código en `main`:** `pedidos/models.py` completo; `pedidos/tests/test_capas.py` completo (377 líneas); `pedidos/apps.py`; `pedidos/validadores.py` (solo sus importaciones); `PedidosApp/settings.py` (solo las líneas de `INSTALLED_APPS` y de `pedidos.`); `pedidos/tests/test_arranque.py` (líneas 60 a 80); de Django 6.0.1 en `.venv`, `django/apps/config.py` y `django/db/models/base.py` (solo las líneas que registran los modelos).
- **No se leyó completo:** `registro-pendientes.md` (1.150 líneas, 519 KB; se leyó por tramos), la 07-01 y sus bitácoras, `auditoria-tecnica.md`, `logica-de-negocio.md` (se leyeron las 28 líneas con `models.py` por recorte de búsqueda), `retroceso.md`, las pruebas fuera de los fragmentos citados y las iteraciones de las Épicas 08 a 15.

## Mediciones [verificado]

Todas de solo lectura, en `main`, commit `f568d33`. Los scripts están en la carpeta temporal del agente (`.../scratchpad/`), **fuera del repositorio**.

| Qué | Comando o método | Resultado |
| :-- | :--------------- | :-------- |
| Modelos, líneas, campos, relaciones, métodos y `Meta` | `medir_modelos.py` sobre `ast.parse` de `pedidos/models.py` | 10 modelos; 60 campos declarados; 22 métodos y propiedades propios; 3 modelos con `Meta`; tabla E1 de la iteración. `wc -l` = 364 (el script cuenta 365: el archivo no termina en salto de línea) |
| Qué nombres usa cada modelo (reparto de importaciones por módulo) | `nombres_por_modelo.py` | Tabla E2: cada módulo usa solo parte de la cabecera; ninguna importación sin usar hoy; grafo sin ciclos |
| Quién importa los modelos | `Grep` de `from (pedidos\.\|\.+)models import` y `medir_modelos.py` | 63 archivos `.py`: 23 de la aplicación, 37 pruebas, 3 scripts; ninguno importa un submódulo ni `import pedidos.models` |
| Parches sobre modelos | `Grep` de `patch(\.object)?(Cliente\|Pedido\|…)` y `patch(['"]pedidos\.models` | 0 con ruta `pedidos.models.X`; 9 `patch.object` sobre clases o managers; 1 sobre `django.db.models.Model.save` |
| Migraciones que citan `models` | `grep` de importaciones en `pedidos/migrations/*.py` | Ninguna importa `pedidos.models`; solo `pedidos.validadores` (`0010`) y etiquetas `"pedidos.cliente"`; 12 migraciones |
| Citas `models.py:NNN` | `git grep -hoE "models\.py:[0-9]+"` y `-c` | Repo: 117 apariciones en 44 archivos. `logica-de-negocio.md`: 28 líneas, 35 citas explícitas (más listas de números que continúan la cita). Tres comentarios de código: `services/pedidos.py:134`, `test_fechas_locales.py:158`, `scripts/diagnostico/linea_base.sql:15` |
| Menciones en documentos protegidos | `Grep` de `models` (sin distinguir mayúsculas) en `AGENTS.md`, `DESIGN.md`, `README.md` y `_planificacion/README.md` | Ninguna |
| Registro de modelos de Django | Lectura de `config.py:262-269` y `base.py:131` (Django 6.0.1) | `import_models` importa solo el paquete `pedidos.models`; `app_label` se deduce del módulo contenedor |
| Dependencia de `__module__` y del orden de registro | `Grep` de `get_models`, `all_models`, `ContentType`, `dumpdata`, `__module__`, `.models` en plantillas | Ninguna dependencia en `pedidos/` ni en plantillas |
| Volcado del estado de los modelos | `volcar_modelos.py` (dos corridas) | 10 modelos, 77 campos y relaciones, 61 elementos propios; 40.706 bytes; las dos corridas **idénticas** (después de quitar las direcciones de memoria de los validadores, que lo volvían inestable); parte `symtable`: lista de globales sin definir **vacía** |
| `makemigrations --check --dry-run` y `check` | `python manage.py ...` | `No changes detected`; `System check identified no issues (0 silenced)` |
| `importtime` local | `python -X importtime manage.py check`, 3 corridas | `pedidos.views` acumulado 52,98 · 27,36 · 27,72 ms; **no aparece ninguna línea `pedidos.models`** |
| Por qué no aparece | `python -X importtime -c "import importlib; importlib.import_module('colorsys'); import fractions"` | `colorsys` no deja línea y `fractions` sí: `importtime` no ve `import_module`, que es lo que usa Django para los modelos |
| Costo de importar `pedidos.models` | `medir_import_models.py` (envuelve `AppConfig.import_models`), 7 corridas, un proceso por corrida | 6,4 · 5,9 · 11,3 · 11,4 · 16,3 · 7,1 · 6,1 ms; mediana 7,1 ms |
| Retroceso con carpetas residuales | `prueba_retroceso.py` y `prueba_coexistencia.py`, en una carpeta temporal, Python 3.13.0 | A: `models.py` + `models/` sin `__init__` → importa el archivo; B: `models/__init__.py` + `.pyc` huérfano → importa el paquete; C: `models.py` + `models/__init__.py` → importa el paquete |
| Finales de línea | `file` y `grep -c $'\r'` | CRLF en `docs/operacion/despliegue.md`; LF en el registro, la definición, la 07-02, su bitácora de redacción y los demás de `_planificacion/` consultados |

## Hechos del encargo: reconfirmados o corregidos

| Hecho [dicho] | Resultado |
| :------------ | :-------- |
| Seis módulos: clientes, productos, pedidos (Pedido, ItemPedido), pagos, cotizaciones (Cotizacion, ItemCotizacion, SecuenciaFolio), registros (HistorialBD, RegistroEvento) | **Confirmado**: los diez modelos de `models.py` quedan repartidos; el grafo no tiene ciclos (`pagos → pedidos → clientes y productos`; `cotizaciones → clientes y productos`) |
| «No cambia ningún import fuera de `models/`» con `__init__.py` que reexporta | **Confirmado**: 63 archivos importan de `pedidos.models` por la ruta del paquete; ninguno por submódulo. **Matiz:** el `__init__` no es solo comodidad, es lo que registra los modelos (Django importa solo el paquete) |
| «Excepción a `__init__` sin reexportar de la 07-02» | **Confirmado**: la regla vive en las guardias de `services/` y `selectors/` (que iteran solo esas dos carpetas); `models/` no las infringe, pero el docstring de `test_capas.py` y la guardia 1 dejan la excepción dicha |
| Tres comentarios de código con `models.py` (`services/pedidos.py`, `test_fechas_locales.py`, `scripts/diagnostico/linea_base.sql`) | **Confirmado** (con sus líneas: 134, 158, 15) y no hay otros fuera de `.md` |
| «`makemigrations` ve `ordering` y `Meta` pero no métodos ni propiedades» | **Confirmado por lectura** (`makemigrations` compara el estado de campos y opciones); el volcado de prueba cubre lo que no ve |
| «`importtime` relativo, mediana de tres corridas antes y después» | **Parcialmente medible:** `importtime` **no ve `pedidos.models`** (Django lo importa con `import_module`). Aviso 1 de la iteración |

## Hallazgos de la redacción

1. **`importtime` no mide los modelos.** `pedidos.models` no deja línea (tampoco `django.contrib.auth.models`), por la forma en que Django los importa. El criterio relativo de D6 no tiene «antes» para lo que cambia. Se propone un complemento (medición directa de `import_models`) **sin decidir**.
2. **Los modelos se importan al arrancar, no en la primera petición.** A diferencia de la 07-01 y la 07-02, su costo cae dentro de `aplicacion_lista` y `ready in`; la frase «no se espera que `aplicacion_lista` cambie» no se repite. El aumento esperado (de unos 3 a unos 13 ms [inferido], con la medida local de 7,1 ms de mediana como base) está dentro del ruido de esa línea (0,28 a 0,69 s).
3. **El volcado de D5 no ve una importación olvidada:** un método movido sin su `Sum`, `timezone` o `transaction` tiene el mismo código fuente y el mismo hash. Se agregó la guardia 5 con `symtable` (propuesta mía, retirable).
4. **Con `models/__init__.py` presente, Python deja de mirar `models.py`** (caso C): la mudanza es un solo paso; no hay estado intermedio probable.
5. **Cero parches de ruta sobre modelos.** No hay una tabla de parches que reapuntar (a diferencia de la 07-01 y la 07-02); los 9 `patch.object` sobre modelos parchan el objeto, no su ruta.
6. **El orden de registro de los modelos cambia** al agrupar por dominio. Nada de `pedidos/` depende de él; se registra como dato informativo del volcado.
7. **Las citas `models.py:NNN`** son 117 en 44 archivos; solo `logica-de-negocio.md` (28 líneas) y tres comentarios de código se reapuntan (D4). Las iteraciones pendientes 10-02 y 10-03 también citan `models.py`: se reapuntan al ejecutarlas.
8. **`despliegue.md` usa CRLF**: la sección 3.23 se escribe en la ejecución conservándolo.
9. **Ningún documento protegido necesita cambio:** ninguno nombra `models`.
10. **La verificación más fuerte del día 0 es de solo lectura:** `makemigrations --check --dry-run` y `showmigrations pedidos` en el servidor, que confirman que el código nuevo ve el mismo esquema que la base real.

## Decisiones (D1 a D7)

Dichas por el desarrollador el 2026-12-16, **todas las recomendadas** [dicho]. Base: `main` = `f568d33`, `git status --short` vacío antes de editar.

| D | Tema | Resuelta |
| :- | :--- | :------- |
| D1 | Módulos de `pedidos/models/` | Seis: `clientes`, `productos`, `pedidos` (Pedido, ItemPedido), `pagos`, `cotizaciones` (Cotizacion, ItemCotizacion, SecuenciaFolio), `registros` (HistorialBD, RegistroEvento) |
| D2 | `__init__.py` | Reexporta todo con `__all__`; no cambia ningún import fuera de `models/`; excepción declarada a «`__init__` sin reexportar» de la 07-02 (Django registra solo lo que se importa ahí); la guardia la declara |
| D3 | Mover y eliminar `pedidos/models.py` | Autorizado, solo ese archivo (es la consulta previa de `AGENTS.md`, sección 6) |
| D4 | Citas y comentarios | Re-apuntar a modelo y clase las citas de `logica-de-negocio.md` y los tres comentarios de código; lo histórico no se reescribe y lleva nota fechada |
| D5 | «Cero cambios» | Guardias en `test_capas.py` (todo modelo exportado, sin ciclos, tope de líneas); volcado antes y después (campos, `Meta` y métodos propios) idéntico; `makemigrations --check`; aclaración de lo que `makemigrations` ve y no ve |
| D6 | Arranque | `importtime` relativo, mediana de tres corridas antes y después, misma consola y mismo día, sin tope; avisa, no bloquea |
| D7 | Día 0 | Lecturas y la primera operación real; sin crear datos; no se exige observar editar, duplicar ni convertir, solo anotarlo |

**Despliegue:** uno solo; etiqueta propuesta `v7.4-modelos-dominio`; partida y retroceso `v7.3-cantidades-decimal`; sin migraciones, `pip` ni `collectstatic`.

**Lo que agregó la redacción sin ser una de las siete decisiones** (todo marcado como propuesta en la iteración y retirable): la guardia 5 (nombres globales sin definir), las guardias 7 y 8 (nadie importa un submódulo desde fuera; los modelos no importan capas superiores), el complemento de la medición de arranque (aviso 1) y la comprobación `makemigrations --check --dry-run` en el servidor durante el día 0.

## Archivos tocados

- `_planificacion/10_epicas/epica-07-arquitectura-codigo/iteracion-07-03-modelos-por-dominio.md` (nuevo).
- `_planificacion/10_epicas/epica-07-arquitectura-codigo/definicion-epica-07.md`: estado, «Última revisión» y una nota fechada al final de «Notas»; el alcance no cambia.
- `_planificacion/00_producto/registro-pendientes.md`: sección 0 (resumen y «Última actualización», la anterior pasa intacta a «Estados anteriores»), fila de la 07-03, D1 a D7 en «Cerradas», una fila abierta por el aviso 1 y una línea de «Diciembre 2026». Finales de línea LF, sin cambio.
- Esta bitácora (nueva).

**No se tocó:** `AGENTS.md`, `DESIGN.md`, el `README.md` de la raíz, `_planificacion/README.md`, `decisiones.md`, `auditoria-tecnica.md`, `logica-de-negocio.md`, `docs/operacion/*`, el cotizador (RDA-031, COT-08 a COT-12, A-10 a A-12, 10-03), ningún archivo de `pedidos/` ni de `scripts/`.

## Qué no pude verificar

- **Nada se midió en el servidor:** ni `importtime`, ni `aplicacion_lista`, ni el efecto real de seis módulos más. Las cifras de E7 son locales (Windows, Python 3.13.0, 7 corridas con ± 5 ms de dispersión); el aumento esperado en el servidor es [inferido].
- **No ejecuté la suite** (12 a 27 minutos): la cifra de 1.055 pruebas y 2 omitidas es del despliegue de la `v7.3` [documento].
- **No probé la mudanza.** Que `makemigrations` dé `No changes detected` y que el volcado sea idéntico después de partir el archivo se **espera** (es la razón de la iteración), pero no lo comprobé: no se tocó código. Tampoco comprobé que los seis submódulos aparezcan en `importtime` (se espera, porque el `__init__` los importa con `from .x import`) [inferido].
- **El comportamiento de Python con carpetas residuales** se probó en una carpeta temporal en Windows con Python 3.13.0; no en PythonAnywhere.
- **La guardia 5 (`symtable`)** se probó como script sobre el archivo actual (lista vacía), no como prueba dentro de `test_capas.py`.
- **No revisé** las iteraciones de las Épicas 08 a 15 salvo por la búsqueda de `models.py` (10-02 y 10-03 aparecen entre las que lo citan); no sé qué otras iteraciones pendientes mencionan `pedidos/models`.
- **Playwright MCP** no se usó (no hay nada que revisar sin código).

## Pendiente

- Aprobación del desarrollador para empezar la ejecución en local.
- **Decisión sobre el complemento de la medición de arranque** (aviso 1 de la iteración, `PENDIENTE_DESARROLLADOR`, registro, sección 3): medir `import_models` además de `importtime`.
- **Visto bueno, o retiro, de las guardias que agregó la redacción** (5, 7 y 8).
- Confirmar el nombre de la etiqueta (`v7.4-modelos-dominio`, propuesta) al etiquetar.
