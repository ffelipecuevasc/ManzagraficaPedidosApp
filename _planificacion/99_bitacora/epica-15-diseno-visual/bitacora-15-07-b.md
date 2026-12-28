# Bitácora 15-07 · Estadísticas de la base de datos: etapa B (diseño)

- **Fecha:** 2026-12-28
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** En revisión. Al cerrar la etapa: sin commit, etiqueta ni despliegue. Después: commit `612902e` y despliegue preparado, sin desplegar (ver «Revisión del desarrollador»).

## Resumen

«Estadísticas de la base de datos» tiene el diseño nuevo: el veredicto arriba, las tres preguntas en un recuadro, el tamaño con su gráfico, «Qué hay guardado» y cuatro desplegables con el detalle. Los cálculos, los umbrales y la única consulta no cambiaron. Un solo despliegue con la etapa A (`v15.7-estadisticas-bd`).

## Decisiones del desarrollador (2026-12-28)

- Se aprueban los destinos marcados con ⚠ en la [bitácora de la etapa A](bitacora-15-07-a.md): se conserva lo actual («X de Y», respaldo con hora, bajada, textos que la referencia resume, títulos como subtítulos).
- Se retiran las tres cifras del eje del gráfico.
- El veredicto queda como está.

## Paso 0

`main` limpio; commit base `0cfa6f9` (etapa A y sus estilos compilados). Sin diferencias con la etapa A.

## Lo que cambió

- **Plantilla:** reescrita con los tokens de `DESIGN.md`, sin `style`, `<style>` ni animaciones. Los identificadores `disco`, `respaldo`, `mantencion`, `tamano`, `tablas`, `grafico` y `pie` se conservan, sin secciones anidadas. Se suma `entorno`, el aviso de desarrollo, arriba de todo.
- **Gráfico:** sin eje ni líneas de escala; cada barra lleva su valor y el mes en curso va en amarillo con borde. Lo horizontal va en porcentaje y lo vertical en píxeles, así el texto mide 12 px en cualquier ancho. Con más de nueve meses, en el celular se desplaza y parte mostrando el mes en curso.
- **`base_datos.py`:** `titular` (cifra grande, con hora solo si fue hoy o ayer), `frase_de_mantencion`, la geometría del gráfico y los colores de `NIVELES` con los tokens. La tarjeta del panel no usa este módulo y se ve igual.
- **Íconos:** `check-circle`, `warning`, `error`, `hard-drive-outline` y `bar-chart`, copiados de `referencias/recursos/iconos/` (2.181 bytes).
- **Estilos:** `tailwind.css` pasa de 95.199 a 96.637 bytes, compilado por el desarrollador.

## Frases nuevas, para tu revisión

Las que no estaban antes ni salen tal cual de la referencia:

- «El último respaldo es del {fecha y hora}.»
- «La última fue el {fecha y hora}.»
- Para la tercera pregunta, cuando no hay días sin fila: «Es el primer día con registro de mantención.», «Ayer la mantención corrió.» y «La mantención corrió cada uno de los últimos {N} días.»

«Se avisa si pasan más de 16 días sin uno nuevo.» solo sale cuando no hay alerta.

## Diferencias con la referencia

- Las cifras grandes miden 36 px y el título del veredicto 28 px (tokens de `DESIGN.md`); la referencia usa 40 y 32 px.
- Se ven textos que la referencia no trae o resume, por la decisión de conservarlos. La tarjeta del tamaño queda más alta que en la referencia por eso.

## Pruebas cambiadas

En `test_pantalla_bd.py` son las mismas 49; cambió dónde se busca cada texto:

| Prueba | Antes | Ahora |
| :----- | :---- | :---- |
| `a4`, `a4_bis` | `respaldo` | `pie` |
| `a6`, `a6_bis`, `a6_ter`, `a6_quater` | `mantencion` | `pie` |
| `a10` (la tabla equivalente) | `grafico` | `pie` |
| `a11` (base fija y segundos) | `disco` | `pie` |
| `a11_quater` | `disco` | `pie` |
| `a12` (frase de producción) | `disco` | `pie` |
| `a12_bis` | `disco` | `entorno` |

Un cambio que no es de identificador de sección: en `a12`, «sin aviso de desarrollo» se comprueba en toda la página y no solo en `disco`, porque el aviso ya no vive ahí.

Fuera de las 49, tres guardias fallaban porque `base_datos.py` dejó la paleta antigua:

- `test_plantillas_y_estaticos`: el patrón de clases de color reconoce también los tokens. Sin eso, un `.py` que solo usara tokens quedaba sin vigilar.
- `test_plantillas_y_estaticos`: el selector testigo de «clases escritas solo en Python» pasa de `fill-green-600` a `fill-normal`.
- `test_sistema_de_diseno`: la clase «sin nivel» es `fill-control` y el mínimo de clases baja de 15 a 10, porque cada color ya no necesita su variante oscura.

Nuevo: `test_pantalla_bd_diseno.py`, con 15 pruebas (veredicto en pantalla, tres preguntas, los cuatro desplegables, secciones sin anidar, gráfico y que cada texto fijo siga en la página). Fallaron antes de cambiar la plantilla.

## Consultas

Sin cambios: la pantalla hace 3 (sesión, usuario y 1 propia; `test_a16`) y el panel, 5 (`test_a17`).

## Verificación

- **Suite completa**, con los estilos ya compilados: 1.481 pruebas en 1.333 s, 2 omitidas y **1 falla** (`test_contiene_los_selectores_testigo`, que buscaba `fill-green-600`). Corregida la guardia, su módulo (`test_plantillas_y_estaticos`, 65 pruebas) queda en verde. La suite completa no se repitió: solo cambió esa constante de prueba.
- `python manage.py check`: sin problemas. `makemigrations --check --dry-run`: sin cambios.

### Revisión en navegador (`pruebas.md` 11.9)

Superusuario temporal solo en `manzagrafica_e2e`, `BASE_DIR` temporal con respaldos ficticios, puerto 8001 y sin abrir el panel. Se sembraron 40 filas de historial y archivos ficticios para forzar los niveles del disco.

| Qué | Resultado |
| :-- | :-------- |
| 1440 px, claro y oscuro | Correcto |
| 768 px, claro (atención) y oscuro (normal) | Correcto, tres columnas |
| 360 px, claro y oscuro | Sin desbordes; el gráfico parte en el mes en curso |
| Veredicto normal | «Todo en orden» |
| Veredicto de atención | Disco en 72,4 %: «Conviene revisar el espacio» |
| Veredicto crítico | Sin respaldos: «Hay que respaldar». Disco en 88 % con respaldo: «Queda poco espacio» |
| `<details>` con teclado | Enter cierra y Espacio abre; foco visible; los cuatro abren; 60 px de alto |
| Contraste del texto | Mínimo 4,55 en claro y 6,28 en oscuro en la pantalla |
| Contraste de barras y marcas | 3:1 o más; la barra amarilla en claro lo logra con su borde (6,85) |
| Consola | Sin mensajes |

Al terminar se borraron el superusuario, las 40 filas, el evento y la sesión; la base quedó con los conteos de antes, el servidor apagado (`000`) y el navegador cerrado.

**No se revisó en el navegador:** medición incompleta, sin base fija, sin registros y un solo mes (los cubren las pruebas de Django); con `DEBUG` desactivado; ni datos reales.

## Hallazgos fuera de alcance

- El pie común (`base.html`) tiene contraste 4,16:1 en modo oscuro.
- Los pasos 5 y 6 de `pruebas.md` 11.9 quedaron antiguos: el menú ya se oculta a 360 px (15-02) y los niveles amarillo y rojo se pueden forzar con archivos ficticios.

Ambos quedan como propuesta en `registro-pendientes.md`.

## Migraciones

- Ninguna.

## Criterios de aceptación

- [x] La lista de textos no tiene ninguno sin destino (aprobada por el desarrollador).
- [x] Veredicto correcto en sus tres niveles en el servidor de pruebas.
- [x] Los `<details>` se abren con el teclado.
- [x] Coincide con las tres referencias, a juicio del desarrollador [dicho].
- [x] Una persona que no programa la entiende [dicho].
- [x] Una consulta propia, medida.

## Revisión del desarrollador (2026-12-28)

En su réplica [dicho]:

- La pantalla se parece a las referencias; se quedan las cifras en 36 px y el título del veredicto en 28 px.
- Una persona que no programa la leyó y explicó bien qué hacer.
- Las frases nuevas quedan.

## Preparación del despliegue

`v15.7-estadisticas-bd`, con retroceso `v15.6-por-agendar`, sobre `612902e` ([`despliegue.md`](../../../docs/operacion/despliegue.md), 3.41). Entre `5966bd3` y `612902e` no cambian `requirements.txt`, migraciones ni modelos; en la aplicación cambian `base_datos.py`, `estadisticas_bd.html`, `tailwind.css` y cinco íconos nuevos (`git diff --name-status`).

**Entre el checkout y el Reload**, simulado en el PC con datos inventados (el `base_datos.py` y el CSS de `v15.6` con la plantilla nueva; no se vio en un navegador):

- Si el proceso ya había dibujado la pantalla, sigue mostrando la anterior.
- Si no, no hay error 500, pero el veredicto sale como un recuadro verde sin título ni frase, las cifras grandes de respaldo y mantención van vacías, las barras quedan fuera de su lugar y faltan 22 clases en el CSS.
- En el retroceso, el caso inverso deja las barras amontonadas a la izquierda.

**Acceso de un usuario común:** el comando de `despliegue.md` 3.41 (P11) entregó `codigo 302` en local, sin escribir nada.

## Pendientes y riesgos

- **Desarrollador:** repetir la suite completa antes de etiquetar, etiquetar y desplegar.
- Con la marca de 70 % o de 85 % cubierta por la barra del mismo color, se distingue solo por lo que sobresale arriba y abajo; el nivel lo dicen además la insignia y el veredicto.

## Commit sugerido

`Épica 15 - Iteración 15-07: rediseña las estadísticas de la base de datos con veredicto, preguntas, gráfico y detalles.`
