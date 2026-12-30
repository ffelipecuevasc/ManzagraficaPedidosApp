# DESIGN.md · Sistema de diseño de Manza Gráfica App

Fuente única de verdad del diseño de la interfaz. Documenta el diseño que la aplicación ya usa: sus valores salen de la configuración de Tailwind, de la hoja `static/css/index.css` y de las plantillas. Lo que el diseño todavía no define queda marcado como `PENDIENTE_DESARROLLADOR` y no se completa con valores supuestos. Desde la Épica 15 incluye además el diseño aprobado el 2026-12-15, que las pantallas adoptaron iteración por iteración (15-01 a 15-10).

---

## 1. Concepto visual

**Taller gráfico, en orden.** Amarillo de marca sobre superficies neutras, títulos y cifras en una tipografía de cartel y todo lo demás en una tipografía de lectura. La marca se expresa en el acceso; dentro de la aplicación, el color se guarda para lo que pide atención.

Principios:

1. **Herramienta de trabajo antes que vitrina.** La usa el equipo de la empresa para operar el día a día: la información urgente (atrasos, saldos) se ve primero.
2. **El amarillo marca acción o énfasis, nunca texto largo.** Ver la regla de contraste.
3. **Dos modos completos.** Cada pantalla funciona en modo claro y en modo oscuro.
4. **Una cosa manda por pantalla.** Cada pantalla tiene una cifra o un bloque principal; lo demás es más chico o más neutro.
5. **El color siempre va con un texto.** Ningún estado se comunica solo con color.

## 2. Color

### 2.1 Superficies

| Token | Claro | Oscuro | Uso |
| :---- | :---- | :----- | :-- |
| `fondo` | `#F9FAFB` | `#0A0A0A` | Fondo de página y, en oscuro, barra lateral |
| `tarjeta` | `#FFFFFF` | `#171717` | Tarjetas y paneles; en claro, también barra lateral y campos; en oscuro, el menú al pasar el puntero |
| `linea` | `#E2E8F0` | `#262626` | Bordes de separación |

### 2.2 Acento y texto

| Token | Hex | Uso |
| :---- | :-- | :-- |
| `primary` | `#FBBF24` | Amarillo de marca: botón principal, resaltado del logotipo, íconos activos |
| Texto principal claro | `#0F172A` (slate-900) | Texto sobre superficies claras |
| Texto principal oscuro | `#F1F5F9` (slate-100) | Texto sobre superficies oscuras |
| Texto secundario claro | `#475569` (slate-600) | Etiquetas y textos de apoyo en modo claro. Quedan textos sueltos en `#64748B` en «Convertir», «Reabrir», «Restaurar BD» y los formularios de pedido y cotización |
| Texto secundario oscuro | `#94A3B8` (slate-400) | Etiquetas y textos de apoyo en modo oscuro |
| Peligro | `#DC2626` (red-600) | Botones de acciones destructivas |
| Advertencia | Token `urgente`: `#854D0E` en claro; `#FBBF24` en oscuro | Avisos que informan y no bloquean, siempre con ícono y texto. |

Los colores de estado (verde, azul, rojo, amarillo y violeta de Tailwind en sus variantes 50, 100, 400, 600 y 900) se usan en etiquetas de estado de pedidos y pagos; el violeta se reserva para la zona «Por Agendar» del tablero semanal (pedidos sin fecha de entrega), para que se distinga de los demás estados. Los estados del pedido se muestran con un punto de color y texto neutro, igual en ambos modos: Pendiente `#EF4444`, En proceso `#FBBF24`, Terminado `#10B981`. El color de una zona del tablero no cambia el color del estado.

### 2.3 Contraste

Contrastes medidos según WCAG 2.2:

| Combinación | Ratio | Resultado |
| :---------- | :---- | :-------- |
| Negro `#000000` sobre `primary` | 12,58:1 | AAA. Texto de botones principales |
| `primary` sobre `fondo` oscuro | 11,86:1 | AAA |
| `primary` sobre `tarjeta` oscura | 10,74:1 | AAA |
| `primary` sobre blanco | 1,67:1 | **Falla.** No sirve ni para texto grande |
| `primary` sobre `fondo` claro | 1,60:1 | **Falla.** No sirve ni para texto grande |
| slate-900 sobre `fondo` claro | 17,08:1 | AAA |
| slate-100 sobre `fondo` oscuro | 18,07:1 | AAA |
| slate-500 sobre blanco | 4,76:1 | AA |
| slate-400 sobre `tarjeta` oscura | 6,99:1 | AA |
| slate-400 sobre `fondo` oscuro | 7,72:1 | AAA |
| Blanco sobre red-600 | 4,83:1 | AA |
| `#854D0E` sobre blanco | 6,85:1 | AA. Texto `primary` en modo claro |
| `#854D0E` sobre `fondo` claro | 6,56:1 | AA |
| `apoyo` claro sobre `#F9FAFB` | 7,25:1 | AAA |
| `apoyo` claro sobre `elevada` `#F1F5F9` | 6,92:1 | AA |
| `critico` sobre su fondo, oscuro / claro | 6,28:1 / 5,91:1 | AA |
| `urgente` sobre su fondo, oscuro / claro | 9,54:1 / 6,62:1 | AAA / AA |
| `normal` sobre su fondo, oscuro / claro | 8,55:1 / 5,21:1 | AAA / AA |
| `agendar` sobre su fondo, oscuro / claro | 6,24:1 / 6,48:1 | AA |
| `info` sobre su fondo, oscuro / claro | 6,50:1 / 6,16:1 | AA |
| `control` sobre `tarjeta`, oscuro / claro | 3,78:1 / 4,76:1 | Cumple 3:1 (bordes de controles) |

Regla práctica: la clase `text-primary` pinta `#854D0E` en modo claro y `#FBBF24` en modo oscuro, mediante la variable `--texto-primary` (definida en `frontend/entrada.css`; `tailwind.config.js` la asigna solo al color de **texto**). Los fondos `primary` siguen amarillos en los dos modos, con texto negro encima. No uses `text-primary` sobre una superficie oscura que se vea también en modo claro: quedaría café sobre oscuro. Un enlace con `text-primary` oscurece al pasar el puntero en modo claro (`hover:text-yellow-900`) y en modo oscuro declara su propio color con `dark:hover:`. Es el mismo color del token `acento`.

### 2.4 Tokens del sistema

Cada token es una variable CSS con un valor por modo. Donde difieran de las tablas 2.1 y 2.2, mandan los tokens.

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
| `urgente` | `#FBBF24` / `#29210F` / `#4D3A0B` | `#854D0E` / `#FEFCE8` / `#FDE68A` | Zona Urgente, atención y advertencias |
| `normal` | `#34D399` / `#0F231C` / `#14432F` | `#047857` / `#ECFDF5` / `#A7F3D0` | Zona Normal, correcto, pagado |
| `agendar` | `#A78BFA` / `#1E1930` / `#3B2F66` | `#6D28D9` / `#F5F3FF` / `#DDD6FE` | **Solo** la Zona Por Agendar |
| `info` | `#60A5FA` / `#131F33` / `#1E3A66` | `#1D4ED8` / `#EFF6FF` / `#BFDBFE` | Información |

El fucsia del dato «% bajo el precio base» (10-03, RDA-031) no entra en esta tabla: lo propone esa iteración y no se usa para nada más.

## 3. Tipografía

| Rol | Familia | Pesos | Uso |
| :-- | :------ | :---- | :-- |
| Display | Bebas Neue | 400 | Logotipo, títulos de página y cifras destacadas (clases `font-display` y `display-font`) |
| Texto | Inter | 400, 500, 600, 700 | Todo el resto de la interfaz |

Fallbacks: `sans-serif` para ambas familias. Bebas Neue no usa `cursive` como respaldo: si la fuente no carga, una cursiva del sistema rompe la lectura de títulos y cifras. Las dos se sirven desde `static/fonts/` en `woff2`, con licencia SIL OFL 1.1, y se declaran en `index.css` con `font-display: swap`. No se piden a servicios externos. `font-black` se dibuja con el peso 700.

### 3.1 Escala tipográfica

| Rol | Fuente y tamaño | Celular |
| :-- | :-------------- | :------ |
| Título de página | Bebas Neue 44 px | 36 px |
| Título de zona | Bebas Neue 28 px | 26 px |
| Cifra principal | Bebas Neue 64 a 72 px | Igual |
| Cifra secundaria | Bebas Neue 36 a 48 px | Igual |
| Título de tarjeta | Inter 600, 18 px | Igual |
| Texto, tablas y botones | Inter 400 a 600, 14 px | Igual; los campos, 16 px |
| Apoyo y encabezados de tabla | Inter 12 a 13 px | Igual |

Reglas:

1. Bebas Neue solo en títulos y cifras, nunca en párrafos ni en etiquetas de formulario: es una fuente condensada de mayúsculas y pierde legibilidad en tamaños pequeños.
2. Las etiquetas de formulario usan Inter 600 a 14 px (`0.875rem`); los textos de ayuda, 12 px (`0.75rem`).
3. Ningún texto visible baja de 12 px.
4. Los números de las tablas usan cifras de ancho fijo (`tabular-nums`) y se alinean a la derecha.
5. En el celular, los campos usan 16 px: con menos, el navegador del iPhone acerca la pantalla al tocarlos.

## 4. Espaciado, retícula y forma

| Token | Valor |
| :---- | :---- |
| Ancho de la barra lateral | 256 px (`w-64`) desde 1024 px; en pantallas más angostas se abre con un botón |
| Relleno de inputs | `0.625rem 1rem` |
| Separación entre campos de formulario | `1.5rem` |

- **Contenedor:** margen de 32 px desde 1024 px, 24 px desde 768 px y 16 px en el celular. Ancho máximo del contenido: 1440 px.
- **Retícula:** separación de 16 px entre tarjetas y de 24 px entre bloques, siempre en múltiplos de 4.
- **Radios:** 8 px en campos y botones, 12 px en tarjetas y tablas, completo solo en estados y avatar.
- **Sombras:** ninguna en oscuro. En claro, `0 1px 2px rgba(15, 23, 42, 0.06)` en tarjetas.
- **Altura de los controles:** 44 px como mínimo en botones principales, campos y enlaces del menú. Los botones de solo ícono miden 40 px y en el celular 44 px. Ningún control propio mide menos de 24 × 24 px, salvo los enlaces dentro de una línea de texto, como el del pie.

## 5. Componentes

| Componente | Descripción y reglas |
| :--------- | :------------------- |
| Barra lateral | Navegación a la izquierda, con secciones en acordeón (Pedidos, Clientes, Cotizaciones, Productos, Pagos, Base de datos). Fija desde 1024 px; en pantallas más angostas se oculta y se abre con un botón. El ítem activo se marca según la ruta actual y lleva `aria-current="page"`. |
| Inputs, selects y áreas de texto | Ancho completo, borde `control` de 1 px, radio `0.5rem`, texto `#111827` sobre blanco en modo claro, con su variante oscura en `index.css`. |
| Selectores con búsqueda | Select2 para buscar clientes, pedidos y productos; las listas cortas usan el selector nativo. |
| Editor de texto enriquecido | Summernote solo en los campos de detalle técnico. |
| Precio con candado | Solo lectura, con borde segmentado; un superusuario lo abre con la casilla «Editar el precio». El estado se explica con texto, no solo con color. |
| Confirmación | Toda acción irreversible (eliminar, reabrir, restaurar la base) se confirma en una página o un modal que explica la consecuencia antes de ejecutarla. Se envía como formulario POST. |
| Paginación | Un pie de listado con «Página X de Y» y enlaces a la página anterior y siguiente, que conservan la búsqueda y el estado del listado (con la búsqueda codificada para la dirección). Todos los listados usan `partials/_paginacion.html`. |
| Mensajes | Los errores de una acción se muestran en una caja roja con `role="alert"` arriba del contenido; los mensajes de éxito no se muestran (la excepción es el resultado de restaurar la base). Cuando la acción ocurre sin recargar la página (alta rápida de cliente o producto), se avisa con la ventana de la aplicación y su botón «Entendido»; no se usa `alert()`. |
| Estado vacío | Cuando una lista no tiene filas, una fila con un ícono y una frase que dice qué hacer («Comienza agregando…»); en los listados con búsqueda, el texto apunta a cambiar la búsqueda. |
| Página de error | Mensaje comprensible, sin detalles técnicos, con un enlace al panel de control. |
| Estado | Punto de 8 px y nombre del estado sobre `elevada`, radio completo. |
| Tabla | Encabezado de 12 px, filas de 56 px, líneas horizontales y sin bordes verticales. Bajo 768 px cada fila se muestra como lista. |

### 5.1 Botones

| Variante | Fondo | Texto | Hover |
| :------- | :---- | :---- | :---- |
| Principal | `primary` `#FBBF24` | Negro | `yellow-400` |
| Secundario | Blanco / `neutral-800` en oscuro, con borde | slate-700 / slate-300 en oscuro | `slate-50` / `neutral-700` |
| Peligro | `red-600` | Blanco | `red-700` |
| WhatsApp | `#25D366`, solo en enlaces que abren WhatsApp (excepción a la sección 9) | Negro (texto e ícono) | El mismo verde al 95 % de brillo |

Todos: texto en negrita, ícono opcional a la izquierda. Foco: contorno de 2 px con el token `foco`, separado 2 px del elemento, en todo lo que se puede activar con el teclado. Un botón que envía un formulario se deshabilita después del primer clic para evitar envíos dobles.

Un botón de peligro que abre una confirmación lleva borde `control` y texto `critico`. El fondo rojo queda para el botón que ejecuta la acción.

Bajo 768 px los botones de una fila se apilan en el mismo orden del teclado: el principal queda abajo. No se invierte la fila.

## 6. Iconografía

Material Symbols Rounded (Google, licencia Apache 2.0), como SVG propios en `static/icons/`, insertados con `{% icono 'nombre' 'clases' %}` y `fill="currentColor"`. El tamaño lo da la clase de texto (`text-lg`, `text-xl`…). Tamaños: 18, 20, 24 y 28 px. Se usa la variante de trazo; la rellena, solo para un estado o el ítem activo del menú. Un ícono de otra familia requiere autorización del desarrollador.

| Uso | Ícono |
| :-- | :---- |
| Panel de control | `dashboard-outline` |
| Pedidos | `assignment-outline` |
| Estadísticas | `analytics-outline` |
| Listados | `toc-outline` |
| Editar | `edit-outline` |
| Eliminar | `delete-outline` |
| Iniciar pedido | `play-arrow-outline` |
| Terminar pedido | `done-all-outline` |
| Reabrir pedido | `refresh-outline` |

Íconos decorativos con `aria-hidden="true"`; los que actúan solos como botón llevan `aria-label` en el elemento interactivo. La etiqueta oculta el ícono al lector de pantalla; el nombre del control va siempre en `aria-label`.

## 7. Imágenes

1. Las imágenes de contenido son las de referencia que el equipo sube a un pedido (se guardan en `media/referencias/` y consumen el mismo disco que la base de datos) y la imagen de marca del acceso (`static/img/acceso-marca.svg`, un archivo fijo del proyecto que no se edita). Desde 1024 px, en ventanas más altas que 7:5, la imagen de marca se muestra completa sobre franjas amarillas; no se recorta.
2. Formatos aceptados, tamaño máximo y optimización: PENDIENTE_DESARROLLADOR.
3. Todas con texto alternativo descriptivo en español y dimensiones explícitas.

## 8. Movimiento

- Permitido: transiciones de color y de fondo en hover y foco (`transition-colors`, 200 a 300 ms) y el giro del chevron del acordeón.
- No se usa: parpadeos, rebotes, entradas animadas ni cualquier movimiento que se repita solo. La única excepción es el indicador de envío en curso.
- Con `prefers-reduced-motion: reduce` no hay transiciones ni giros. El indicador de envío conserva su texto.

## 9. Implementación de los tokens

- Los tokens son variables CSS en `frontend/entrada.css` (`:root` y `.dark`) y `tailwind.config.js` los expone con su nombre, junto con las familias tipográficas (Tailwind CSS v3, compilado localmente con pnpm). El resultado es `static/css/tailwind.css`, que se enlaza **después** de `index.css` y de las hojas de las librerías y no se edita a mano. Ninguna plantilla define su propia configuración, carga el compilador ni pone un `<style>` en el `<head>` después de él.
- Una plantilla usa el nombre del token, no un hexadecimal ni un tono de Tailwind. Quedan tonos sueltos de Tailwind (grises `slate` y `neutral`, azules y amarillos) en algunos formularios; están anotados como propuesta en el registro. La única excepción escrita es el verde de WhatsApp (5.1), que es un color de marca externa.
- Ninguna plantilla usa el atributo `style` ni etiquetas `<style>`: la política de seguridad de contenido los bloquea. Las medidas que dependen de un dato van en atributos SVG.
- El modo oscuro usa la estrategia `class`: la clase `dark` en `<html>` activa las variantes `dark:`. La preferencia se guarda en `localStorage` con la clave `color-theme`; sin preferencia guardada, se respeta `prefers-color-scheme`.
- `index.css` contiene solo lo que Tailwind no cubre: estilos globales de formularios generados por Django, ajustes de Select2 y Summernote, y la barra de desplazamiento.

## 10. Voz y textos

- Español de Chile, trato de tú, frases cortas. Primero la acción, después la explicación.
- Los botones dicen lo que hacen («Registrar pago», «Terminar pedido»), no «Aceptar».
- Los montos se muestran como `$15.000`, con punto como separador de miles y sin decimales.
- Los mensajes de error dicen qué pasó y qué puede hacer la persona, sin términos técnicos.