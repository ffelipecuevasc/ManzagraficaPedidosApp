# Referencias visuales · Épica 15

- **Estado:** dirección general **aprobada por el desarrollador el 2026-12-15** [dicho].
- **Qué es:** el aspecto al que deben llegar las pantallas. **No es código para copiar a producción.**
- **Ajuste posterior a la aprobación:** el borde de los campos y botones secundarios se marcó más para llegar a 3:1 de contraste. Es el único color que cambió.
- **Datos:** todos inventados (clientes, teléfonos, correos y montos). No salen de producción ni de la réplica.
- **Commit con que se compararon las pantallas actuales:** `4daabd0` (2026-12-15).

## Cómo usar esta carpeta

| Carpeta | Contenido | Para qué |
| :------ | :-------- | :------- |
| `capturas/` | Imagen de cada pantalla aprobada | **Míralas primero:** muestran el resultado esperado |
| `html/` | La misma pantalla en HTML, con estilos en línea | Leer medidas, colores, tamaños y espaciados exactos |
| `hoy/` | Las pantallas actuales, en modo oscuro | Comparar antes y después |
| `recursos/` | `acceso-marca.svg` (imagen del acceso), las tipografías que usa el HTML e `iconos/` (íconos en SVG, licencia Apache 2.0) | La imagen y los íconos sí se usan en producción. Ver [mapa-de-iconos.md](../mapa-de-iconos.md) |

El desarrollador abre `index.html` con doble clic; no necesita internet. El agente lee las capturas y el HTML como archivos: el navegador de Playwright MCP solo abre el servidor local de pruebas (RDA-025) y no puede abrir esta carpeta.

## Pantallas

| Pantalla | Oscuro | Claro | Celular (oscuro) |
| :------- | :----- | :---- | :--------------- |
| Inicio de sesión | [captura](capturas/acceso-oscuro.webp) · [HTML](html/acceso-oscuro.html) | [captura](capturas/acceso-claro.webp) · [HTML](html/acceso-claro.html) | [captura](capturas/acceso-celular.webp) · [HTML](html/acceso-celular.html) |
| Panel de Control | [captura](capturas/panel-oscuro.webp) · [HTML](html/panel-oscuro.html) | [captura](capturas/panel-claro.webp) · [HTML](html/panel-claro.html) | [captura](capturas/panel-celular.webp) · [HTML](html/panel-celular.html) |
| Trabajo Semanal | [captura](capturas/trabajo-semanal-oscuro.webp) · [HTML](html/trabajo-semanal-oscuro.html) | [captura](capturas/trabajo-semanal-claro.webp) · [HTML](html/trabajo-semanal-claro.html) | [captura](capturas/trabajo-semanal-celular.webp) · [HTML](html/trabajo-semanal-celular.html) |
| Estadísticas de la base de datos | [captura](capturas/estadisticas-bd-oscuro.webp) · [HTML](html/estadisticas-bd-oscuro.html) | [captura](capturas/estadisticas-bd-claro.webp) · [HTML](html/estadisticas-bd-claro.html) | [captura](capturas/estadisticas-bd-celular.webp) · [HTML](html/estadisticas-bd-celular.html) |
| Listado de pedidos | [captura](capturas/listado-pedidos-oscuro.webp) · [HTML](html/listado-pedidos-oscuro.html) | [captura](capturas/listado-pedidos-claro.webp) · [HTML](html/listado-pedidos-claro.html) | No dibujado: se deriva del sistema |
| Detalle de pedido | [captura](capturas/detalle-pedido-oscuro.webp) · [HTML](html/detalle-pedido-oscuro.html) | [captura](capturas/detalle-pedido-claro.webp) · [HTML](html/detalle-pedido-claro.html) | No dibujado: se deriva del sistema |
| Sistema de diseño | [captura](capturas/sistema-oscuro.webp) · [HTML](html/sistema-oscuro.html) | [captura](capturas/sistema-claro.webp) · [HTML](html/sistema-claro.html) | — |

## Qué es obligatorio y qué no

**Obligatorio:** jerarquía y orden de los bloques, colores, tipografía y tamaños, radios, íconos, textos de títulos y botones, estados con punto de color, altura mínima de 44 px en los botones principales y ausencia de parpadeos.

**No se copia:**

1. **El HTML ni los estilos en línea.** Se implementa con plantillas de Django, los parciales de la Épica 08 y clases de Tailwind compilado.
2. **Los datos de ejemplo.** Cada cifra sale del contexto real de la vista.
3. **Los SVG de íconos incrustados.** Se usan los de `static/icons/` (08-06), familia Material Symbols Rounded.
4. **Los `href="#"`.** Van las rutas reales, con los formularios POST y el `csrf_token` vigentes.

**Se conserva aunque no se vea aquí:** aviso de acceso bloqueado (04-08), bloqueo de doble envío (00-06 y 00-07), mensajes de error, estados vacíos, confirmaciones de borrado y la advertencia de entorno de desarrollo de las estadísticas de la base.

**Si algo se contradice**, manda en este orden: `logica-de-negocio.md`, la iteración, `DESIGN.md` y por último esta carpeta. La contradicción se informa; no se resuelve en silencio.

## Decisiones que muestran las pantallas

| Decisión | Valor | Origen |
| :------- | :---- | :----- |
| Nombre de la zona sin fecha | **Zona Por Agendar** | TAB-03, aprobada por el desarrollador el 2026-12-07 [dicho] |
| Color y posición de esa zona | Violeta, **antes** de la Zona Crítica | TAB-03 (cliente, 2026-11-18; desarrollador, 2026-12-07) |
| «Pendiente» | Se mantiene en rojo | Desarrollador, 2026-12-15 [dicho] |
| Dirección general | Aprobada | Desarrollador, 2026-12-15 [dicho] |

## Lo que estas pantallas no muestran

- **La prioridad de los pedidos (TAB-06, Épica 10):** cada zona tendrá dos tablas y la tarjeta «Pedidos al Mes» pasará a «Prioritarios atrasados». La Épica 15 deja el espacio; no lo implementa.
- **Los niveles «Atención» y «Crítico»** de las estadísticas de la base, ni el caso sin respaldo reciente. Se definen en su iteración.
- **Pagos, clientes, productos, cotizaciones y formularios:** heredan el sistema de diseño.

## Valores exactos

### Superficies y texto

| Uso | Oscuro | Claro |
| :-- | :----- | :---- |
| Fondo de página | `#0A0A0A` | `#F9FAFB` |
| Tarjeta | `#171717` | `#FFFFFF` |
| Superficie elevada (hover, chips) | `#1F1F1F` | `#F1F5F9` |
| Borde suave | `#262626` | `#E2E8F0` |
| Borde de controles | `#737373` | `#64748B` |
| Texto principal | `#F1F5F9` | `#0F172A` |
| Texto de apoyo | `#94A3B8` | `#475569` |
| Acento como texto o ícono | `#FBBF24` | `#854D0E` |
| Contorno de foco | `#FBBF24` | `#0F172A` |

El acceso en modo claro usa fondo `#FFFFFF`. Marca: `#FBBF24`, con texto `#0A0A0A` encima.

### Colores con significado (texto / fondo / borde)

| Significado | Oscuro | Claro |
| :---------- | :----- | :---- |
| Crítico | `#F87171` / `#2A1414` / `#4C1D1D` | `#B91C1C` / `#FEF2F2` / `#FECACA` |
| Urgente | `#FBBF24` / `#29210F` / `#4D3A0B` | `#854D0E` / `#FEFCE8` / `#FDE68A` |
| Normal, correcto | `#34D399` / `#0F231C` / `#14432F` | `#047857` / `#ECFDF5` / `#A7F3D0` |
| Por agendar | `#A78BFA` / `#1E1930` / `#3B2F66` | `#6D28D9` / `#F5F3FF` / `#DDD6FE` |
| Información | `#60A5FA` / `#131F33` / `#1E3A66` | `#1D4ED8` / `#EFF6FF` / `#BFDBFE` |

Punto de estado, igual en ambos modos: Pendiente `#EF4444`, En proceso `#FBBF24`, Terminado `#10B981`.

### Tipografía y forma

| Elemento | Valor |
| :------- | :---- |
| Título de página | Bebas Neue 44 px (36 px en celular) |
| Título de zona | Bebas Neue 28 px (26 px en celular) |
| Cifra principal | Bebas Neue 64 a 72 px; secundaria, 36 a 48 px |
| Título de tarjeta | Inter 600, 18 px |
| Texto y tablas | Inter 400 a 600, 14 px |
| Apoyo | Inter 12 a 13 px; **nunca menos de 12 px** |
| Radios | 8 px controles, 12 px tarjetas, completo solo en estados y avatar |
| Íconos | 18, 20, 24 y 28 px |
| Sombras | Ninguna en oscuro; `0 1px 2px rgba(15,23,42,.06)` en claro |

**Contraste:** medido en el navegador sobre estas pantallas el 2026-12-15; ningún texto quedó bajo el mínimo de WCAG 2.2 AA. No cubre los estados hover ni los textos dentro de los gráficos SVG.
