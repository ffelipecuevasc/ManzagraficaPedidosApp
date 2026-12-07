# Bitácora 07-01 · Redacción

- **Fecha:** 2026-12-07
- **Iteración:** [07-01 · Modularización de las vistas](../../10_epicas/epica-07-arquitectura-codigo/iteracion-07-01-modularizacion-de-las-vistas.md)
- **Tipo:** redacción, solo documentos. No se tocó código, pruebas, plantillas ni migraciones. No se ejecutó la suite.
- **Base:** `main`, commit `df3fa5f`, con la limpieza documental del mismo día sin commit.

## Qué se leyó

`AGENTS.md`; `definicion-epica-07.md`; en `decisiones.md`, las RDA-007, 013, 014, 015, 019, 021 y 028 (la RDA-028 solo su título y estructura); la cabecera y la fila 07-01 de `registro-pendientes.md`; los títulos de sección de `iteracion-06-05-modo-estricto-de-sql-mode.md`, usados como modelo de formato; en `docs/operacion/despliegue.md`, los títulos y las líneas sobre etiquetas y retroceso; en `arranque-en-frio.md`, las líneas sobre `aplicacion_lista` e `importtime`; `pedidos/views.py` (estructura, importaciones y firmas); `pedidos/urls.py`; las pruebas que parchan o leen `pedidos.views`.

**No se leyó completo:** `despliegue.md` (1.073 líneas: sobre el límite de lectura), la RDA-028 en detalle, `retroceso.md` y el cuerpo de la 06-05.

## Mediciones [verificado]

| Qué | Comando | Resultado |
| :-- | :------ | :-------- |
| Líneas | `wc -l pedidos/views.py pedidos/models.py` | 1.804 y 364 |
| Funciones y clases | `grep -cE '^(def\|class\|async def) ' pedidos/views.py` | 50 |
| `transaction.atomic` | `grep -c 'transaction.atomic' pedidos/views.py` | 11 |
| Líneas por dominio y usos de los nombres compartidos | script de solo lectura con `ast`, guardado en la carpeta temporal del agente (no en el repositorio) | tabla E1 y E2 de la iteración; coincide con lo dicho por el desarrollador |
| Parches | Grep en `pedidos/tests/` de `patch\(\s*['"]pedidos\.views\.` (7) y `patch\.object\(\s*views` (28), más lectura de `test_restauracion_endurecida.py:168-181` (2 en tupla) | 37 |
| Atributos de `views` leídos en pruebas | `grep -ohE "\bviews\.[A-Za-z_]+" *.py \| sort \| uniq -c` | `TEXTO_VOLCADO_INVALIDO` 4, `TEXTO_CONFIRMACION` 1, `settings` 1, más vistas y nombres parchados |
| `pedidos/base_datos.py` | `ls pedidos/*.py` | existe |
| Referencias vivas a `views.py` fuera de `_planificacion/` | Grep | `respaldar_bd.html:6`, `scripts/diagnostico/tiempo_pdf_cotizacion.py:4`, `arranque-en-frio.md:97`, 13 menciones en `despliegue.md`, 2 en `pruebas.md` (nombre del registrador, no cambia) |

## Hallazgos de la redacción

1. **37 y no 35 parches.** La limpieza documental del mismo día midió 35. Su búsqueda no veía dos parches escritos como `(views, 'nombre', …)` dentro de una tupla. Se corrigió la definición con una nota, sin borrar la cifra anterior.
2. **`test_arranque.py` perdería su vigilancia** con un paquete: `importlib.reload` recarga solo `__init__.py` [inferido]. Se ajusta en el paso 13.
3. **`views.settings`** (`test_configuracion.py:49`) y los textos de respaldo leídos como `views.TEXTO_…` fallarían con D1. Se reapuntan en los pasos 10 y 13.
4. **La ayuda `falla_al_final()`** de `test_fronteras_transaccionales.py` sirve a vistas de tres dominios. Pasa a recibir el módulo.
5. **Parches que no se delatan solos** si quedan mal apuntados: `test_eventos.py:66`, `test_respaldos_descarga.py:141` (`open` con `create=True`), `:419` (en parte) y `test_pantalla_bd.py:504`. Para ellos está la comprobación deliberada del paso 14.
6. **`aplicacion_lista` no incluye la carga de las vistas** (`arranque-en-frio.md:114`). La medida del cambio es `importtime`.
7. **«Acceso» no es un dominio de vistas:** el ingreso es `LoginView` en `PedidosApp/urls.py`.

## Decisiones registradas

D1 a D4, dichas por el desarrollador el 2026-12-07, quedan escritas en la iteración. No hizo falta una RDA nueva: D1 a D4 aplican la RDA-015 y la RDA-007 sin contradecirlas.

## Archivos tocados

- `_planificacion/10_epicas/epica-07-arquitectura-codigo/iteracion-07-01-modularizacion-de-las-vistas.md` (nuevo).
- `_planificacion/10_epicas/epica-07-arquitectura-codigo/definicion-epica-07.md`: criterio de 450 líneas, dominios, 37 parches y nota sobre las citas `views.py:NNN`.
- `_planificacion/00_producto/registro-pendientes.md`: cabecera, fila 07-01 e historial. Conserva CRLF en la copia de trabajo (`file`; `git ls-files --eol` da `i/lf w/crlf`).
- Esta bitácora (nueva).

## Pendiente

- Aprobación del desarrollador para empezar la ejecución en local.
