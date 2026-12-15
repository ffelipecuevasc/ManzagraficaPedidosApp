# Propuesta para `DESIGN.md` · Épica 15

- **Para qué:** `DESIGN.md` es un documento protegido: **solo lo edita el desarrollador**. Aquí está el texto listo para pegar, sección por sección.
- **Cuándo:** al **empezar la 15-01**, no antes. `DESIGN.md` describe el diseño que la aplicación ya usa; aplicarlo hoy diría cosas que el código todavía no cumple.
- **Base:** `DESIGN.md` con «Por Agendar» en la sección 2.2 (edición del 2026-12-15). Si las Épicas 07, 08 o 14 lo cambiaron, la 15-01 concilia ambos textos antes de pedir la edición.
- **Origen de los valores:** referencias aprobadas el 2026-12-15 ([`referencias/`](referencias/README.md)). Contrastes calculados con la fórmula de WCAG 2.2.

## 1. Concepto visual (sección 1)

**Reemplazar** «**PENDIENTE_DESARROLLADOR.** La interfaz actual combina…» por:

> **Taller gráfico, en orden.** Amarillo de marca sobre superficies neutras, títulos y cifras en una tipografía de cartel y todo lo demás en una tipografía de lectura. La marca se expresa en el acceso; dentro de la aplicación, el color se guarda para lo que pide atención.

**Agregar** a los principios:

> 4. **Una cosa manda por pantalla.** Cada pantalla tiene una cifra o un bloque principal; lo demás es más chico o más neutro.
> 5. **El color siempre va con un texto.** Ningún estado se comunica solo con color.

## 2. Color (sección 2)

**Agregar** la tabla de tokens. Cada token es una variable CSS con un valor por modo.

| Token | Oscuro | Claro | Uso |
| :---- | :----- | :---- | :-- |
| `fondo` | `#0A0A0A` | `#F9FAFB` (acceso: `#FFFFFF`) | Fondo de página |
| `tarjeta` | `#171717` | `#FFFFFF` | Tarjetas, tablas, menú en claro |
| `elevada` | `#1F1F1F` | `#F1F5F9` | Fila al pasar el puntero, estados |
| `linea` | `#262626` | `#E2E8F0` | Separaciones decorativas |
| `control` | `#737373` | `#64748B` | Borde de campos y botones secundarios |
| `texto` | `#F1F5F9` | `#0F172A` | Texto principal |
| `apoyo` | `#94A3B8` | `#475569` | Texto de apoyo |
| `acento` | `#FBBF24` | `#854D0E` | Amarillo como texto o ícono |
| `foco` | `#FBBF24` | `#0F172A` | Contorno de foco |
| `marca` | `#FBBF24` | `#FBBF24` | Fondo del botón principal, con texto `#0A0A0A` |

| Significado | Oscuro (texto / fondo / borde) | Claro (texto / fondo / borde) | Uso |
| :---------- | :----------------------------- | :---------------------------- | :-- |
| `critico` | `#F87171` / `#2A1414` / `#4C1D1D` | `#B91C1C` / `#FEF2F2` / `#FECACA` | Zona Crítica, errores, peligro |
| `urgente` | `#FBBF24` / `#29210F` / `#4D3A0B` | `#854D0E` / `#FEFCE8` / `#FDE68A` | Zona Urgente, atención |
| `normal` | `#34D399` / `#0F231C` / `#14432F` | `#047857` / `#ECFDF5` / `#A7F3D0` | Zona Normal, correcto, pagado |
| `agendar` | `#A78BFA` / `#1E1930` / `#3B2F66` | `#6D28D9` / `#F5F3FF` / `#DDD6FE` | **Solo** la Zona Por Agendar |
| `info` | `#60A5FA` / `#131F33` / `#1E3A66` | `#1D4ED8` / `#EFF6FF` / `#BFDBFE` | Información |

**Reemplazar** «Su asignación por estado es `PENDIENTE_DESARROLLADOR`.» por:

> Los estados del pedido se muestran con un punto de color y texto neutro, igual en ambos modos: Pendiente `#EF4444`, En proceso `#FBBF24`, Terminado `#10B981`. El color de una zona del tablero no cambia el color del estado.

**Reemplazar** «El color de reemplazo para texto amarillo en modo claro es `PENDIENTE_DESARROLLADOR`.» por:

> En modo claro, el texto y los íconos amarillos usan `acento` (`#854D0E`). **Si la 08-05 ya eligió otro color para AUD-02-017, se unifican en uno solo.**

**Reemplazar** en 2.2 el texto secundario claro `#64748B` por `#475569`: da 7,25:1 sobre el fondo y 6,92:1 sobre la superficie elevada.

**Agregar** a la tabla de contraste (sección 2.3):

| Combinación | Ratio |
| :---------- | :---- |
| `apoyo` claro sobre `#F9FAFB` | 7,25:1 |
| `acento` claro sobre `#FFFFFF` | 6,85:1 |
| `critico` sobre su fondo, oscuro / claro | 6,28:1 / 5,91:1 |
| `normal` sobre su fondo, oscuro / claro | 8,55:1 / 5,21:1 |
| `agendar` sobre su fondo, oscuro / claro | 6,24:1 / 6,48:1 |
| `control` sobre `tarjeta`, oscuro / claro | 3,78:1 / 4,76:1 |

**Nota para la 10-03:** el fucsia del dato «% bajo el precio base» (RDA-031) no entra en esta tabla. Lo propone esa iteración y no se usa para nada más.

## 3. Tipografía (sección 3.1)

**Reemplazar** «PENDIENTE_DESARROLLADOR. Las plantillas usan la escala…» por:

| Rol | Fuente y tamaño | Celular |
| :-- | :-------------- | :------ |
| Título de página | Bebas Neue 44 px | 36 px |
| Título de zona | Bebas Neue 28 px | 26 px |
| Cifra principal | Bebas Neue 64 a 72 px | Igual |
| Cifra secundaria | Bebas Neue 36 a 48 px | Igual |
| Título de tarjeta | Inter 600, 18 px | Igual |
| Texto, tablas y botones | Inter 400 a 600, 14 px | Igual; los campos, 16 px |
| Apoyo y encabezados de tabla | Inter 12 a 13 px | Igual |

> 3. Ningún texto visible baja de 12 px.
> 4. Los números de las tablas usan cifras de ancho fijo (`tabular-nums`) y se alinean a la derecha.
> 5. En el celular, los campos usan 16 px: con menos, el navegador del iPhone acerca la pantalla al tocarlos.

## 4. Espaciado y forma (sección 4)

**Reemplazar** los cuatro `PENDIENTE_DESARROLLADOR`:

> - **Contenedor:** margen de 32 px desde 1024 px, 24 px desde 768 px y 16 px en el celular. Ancho máximo del contenido: 1440 px.
> - **Retícula:** separación de 16 px entre tarjetas y de 24 px entre bloques, siempre en múltiplos de 4.
> - **Radios:** 8 px en campos y botones, 12 px en tarjetas y tablas, completo solo en estados y avatar.
> - **Sombras:** ninguna en oscuro. En claro, `0 1px 2px rgba(15, 23, 42, 0.06)` en tarjetas.
> - **Altura de los controles:** 44 px como mínimo en botones principales, campos y enlaces del menú. Los botones de solo ícono miden 40 px y en el celular 44 px.

**Reemplazar** «256 px (`w-64`), fija» por «256 px desde 1024 px; en pantallas más angostas se abre con un botón».

## 5. Componentes (sección 5)

1. **Barra lateral:** agregar «Bajo 1024 px se oculta y se abre con un botón. El ítem activo lleva `aria-current="page"`.»
2. **Inputs:** reemplazar «borde `#D1D5DB` de 1 px» por «borde `control` de 1 px».
3. **Modal de confirmación (AUD-05-019):** reemplazar la fila por: «**Confirmación.** Toda acción irreversible (eliminar, reabrir, restaurar la base) se confirma en una página o un modal que explica la consecuencia antes de ejecutarla. Se envía como formulario POST.»
4. **Página de error:** quitar «con un identificador del error que el usuario puede informar»: la RDA-013 decidió que no hay identificador.
5. **Agregar:** «**Estado.** Punto de 8 px y nombre del estado sobre `elevada`, radio completo.»
6. **Agregar:** «**Tabla.** Encabezado de 12 px, filas de 56 px, líneas horizontales y sin bordes verticales. Bajo 768 px cada fila se muestra como lista.»

**Sección 5.1, foco.** Reemplazar el `PENDIENTE_DESARROLLADOR` por:

> Foco: contorno de 2 px con el token `foco`, separado 2 px del elemento, en todo lo que se puede activar con el teclado.

**Botón de peligro.** Si abre una confirmación: borde `control` y texto `critico`. El fondo rojo queda para el botón que ejecuta la acción.

## 6. Iconografía (sección 6)

**Esta sección la cambia la 08-06**, que es la que reemplaza la fuente por SVG. Texto propuesto:

> Material Symbols Rounded (Google, licencia Apache 2.0), como SVG propios en `static/icons/`, insertados en la página con `fill="currentColor"`. Tamaños: 18, 20, 24 y 28 px. Se usa la variante de trazo; la rellena, solo para un estado o el ítem activo del menú. Un ícono de otra familia requiere autorización del desarrollador.

La tabla de usos se actualiza con [mapa-de-iconos.md](mapa-de-iconos.md).

## 7. Movimiento (sección 8)

**Reemplazar** los dos `PENDIENTE_DESARROLLADOR` por:

> - No se usa: parpadeos, rebotes, entradas animadas ni cualquier movimiento que se repita solo. La única excepción es el indicador de envío en curso.
> - Con `prefers-reduced-motion: reduce` no hay transiciones ni giros. El indicador de envío conserva su texto.

## 8. Implementación (sección 9)

**Agregar:**

> - Los tokens son variables CSS en el archivo de entrada de Tailwind (`:root` y `.dark`) y la configuración los expone con su nombre. Una plantilla usa el nombre del token, no un hexadecimal ni un tono de Tailwind.
> - Ninguna plantilla usa el atributo `style` ni etiquetas `<style>`: la política de seguridad de contenido los bloquea. Las medidas que dependen de un dato van en atributos SVG.

## Lo que esta propuesta no resuelve

- Formatos y tamaño de las imágenes (sección 7): sigue `PENDIENTE_DESARROLLADOR`.
- El color claro de las tablas de prioridad normal (TAB-06): lo propone la Épica 10.
