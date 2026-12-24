# AGENTS.md · Manza Gráfica App

Instrucciones de trabajo para cualquier agente de IA (Claude Code, Antigravity, Codex u otro) que colabore en este repositorio. Este archivo es la entrada principal.

---

## 1. Contexto en 30 segundos

- **Cliente:** Manza Gráfica, empresa de diseño, publicidad e impresión.
- **Objetivo:** que la aplicación interna de pedidos, cotizaciones y pagos sea confiable, segura y mantenible sin poner en riesgo los datos comerciales reales que ya contiene.
- **Naturaleza:** aplicación monolítica **en producción**, con clientes, pedidos, cotizaciones y pagos reales acumulados. Todo cambio se trata como un cambio sobre datos vivos.
- **Alcance comprometido:** refactorización, corrección de defectos, endurecimiento, rendimiento y automatización descritos en `_planificacion/00_producto/plan-de-trabajo.md`. Funcionalidades de negocio nuevas quedan fuera: no las implementes sin una RDA aprobada.
- **Dominio:** manzagrafica.pythonanywhere.com.
- **Desarrollador responsable:** Francisco Felipe Cuevas Cerón · https://felipecuevas.dev.

## 2. Documentos protegidos

`AGENTS.md`, `DESIGN.md`, `README.md` (raíz) y `_planificacion/README.md` son la referencia estable del proyecto y **no los edites**.

Si crees que alguno debería cambiar, entrega al desarrollador una propuesta con:

1. El archivo y la sección.
2. El texto actual y el texto que propones.
3. Por qué conviene el cambio y qué pasa si no se hace.

El desarrollador decide y hace la edición. Mientras tanto, sigue el documento tal como está.

## 3. Orden de lectura obligatorio antes de trabajar

1. `_planificacion/00_producto/registro-pendientes.md`: qué está pendiente y cuál es la iteración activa. Es la fuente única de verdad del trabajo.
2. El archivo de la iteración activa en `_planificacion/10_epicas/<epica>/`.
3. `_planificacion/00_producto/decisiones.md`: RDA vigentes. No contradigas una RDA aceptada.
4. `_planificacion/00_producto/logica-de-negocio.md`: las reglas de negocio con su nivel y su estado en el código. Léelo siempre que la tarea toque dinero, precios, fechas, estados, permisos, clientes, cotizaciones o pagos, empezando por el índice «antes de tocar X, lee Y». Una regla en estado **Pendiente** ya tiene iteración: no la implementes por tu cuenta.
5. `DESIGN.md`: fuente de verdad del diseño. Léelo siempre que la tarea toque plantillas, estilos o JavaScript de interfaz.
6. `README.md` (raíz): descripción del proyecto y de su arquitectura.
7. `_planificacion/README.md`: estructura de la planificación, convenciones, reglas de mantenimiento y plantillas.
8. El resto de `_planificacion/` según la tarea: `plan-de-trabajo.md` para el razonamiento de cada fase, `producto.md` ante dudas de alcance, `auditoria-tecnica.md` si la iteración cierra hallazgos, y las bitácoras anteriores de la misma épica.
9. `docs/operacion/` cuando la tarea toque respaldos, réplica local, despliegue o retroceso.

Si algo de lo anterior está en conflicto, detente y pregunta.

## 4. Stack y versiones

- **Lenguaje y marco:** Python 3.13 y Django 6.0.1 (patrón Modelo-Vista-Plantilla), con el sistema de autenticación nativo de Django y plantillas del lenguaje de plantillas de Django.
- **Base de datos:** MySQL 8.0 en producción; MySQL 8.0 en un contenedor Docker en local, con la misma versión, conjunto de caracteres, colación y zona horaria que producción.
- **Dependencias Python:** fijadas con versión exacta (`==`) en `requirements.txt`. Las principales: `mysqlclient`, `dj-database-url`, `python-dotenv`, `django-widget-tweaks` y `weasyprint`.
- **Interfaz:** plantillas globales (la base, las páginas de error y el acceso) y sus parciales en `templates/` (los parciales, en `templates/partials/`) y las de cada pantalla en `pedidos/templates/pedidos/<dominio>/` (una carpeta por dominio: `pedidos/`, `clientes/`, `cotizaciones/`, `productos/`, `pagos/`, `base_de_datos/`, `estadisticas/`, `trabajo_semanal/`, `panel/` y `pdf/`; el nombre de plantilla lleva la carpeta: `pedidos/clientes/cliente_list.html`); estáticos propios en `static/` (`static/css/index.css`, `static/css/tailwind.css`, que es compilado, `static/js/index.js`, las tipografías en `static/fonts/` y los íconos SVG en `static/icons/`, que se insertan con `{% icono %}`); estilos con Tailwind CSS v3 compilado; jQuery, Select2 y Summernote, autoalojados en `static/vendor/` y cargados solo en las páginas que los usan.
- **Herramientas de Node:** solo `pnpm`, con versiones exactas y archivo de bloqueo versionado. `package.json` tiene siete dependencias de desarrollo: `@playwright/mcp` (RDA-025) y `tailwindcss` v3 con sus complementos `@tailwindcss/forms` y `@tailwindcss/typography` (RDA-010), con los que se genera `static/css/tailwind.css`. Ese archivo se versiona y no se edita a mano. Las otras tres son `jquery`, `select2` y `summernote`, que `scripts/copiar_librerias.py` copia a `static/vendor/`. Node no se usa en PythonAnywhere.
- **Navegador del agente (solo desarrollo, RDA-025):** Playwright MCP, configurado en `.mcp.json` y `.claude/mcp/playwright.config.json`, con Microsoft Edge sin ventana. Trabaja solo contra `http://127.0.0.1:8001` con la base inventada `manzagrafica_e2e`. Instalación y uso en `docs/operacion/pruebas.md`, sección 11.
- **IDE y repositorio:** PyCharm Pro; GitHub, rama única `main` con etiquetas anotadas antes de cada despliegue.
- **Hosting:** PythonAnywhere, plan gratuito: 512 MiB de disco para los archivos de la cuenta (código, entorno, caché, `media/` y `backups/`; la base MySQL y los registros de `/var/log` no cuentan, medido el 2026-12-05; el panel rotula «MB» pero cuenta en MiB), un solo worker uWSGI de un núcleo (sin hilos ni Celery), una tarea programada diaria que no se usa porque se detiene si no se renueva, 100 segundos de CPU diarios para consolas y tareas (no cuentan para la web app), acceso saliente restringido a lista blanca, hibernación por inactividad y expiración de la web app si la cuenta no registra actividad.

## 5. Comandos

```bash
# Servidor de desarrollo (requiere el MySQL local en Docker encendido)
python manage.py runserver

# Pruebas automatizadas (se ejecutan contra MySQL, nunca contra SQLite)
python manage.py test pedidos

# Compilar los estilos (lo ejecuta el desarrollador; llama a node). Obligatorio antes de la suite y del commit
# si cambian plantillas, static/js/, pedidos/forms.py, pedidos/base_datos.py, tailwind.config.js,
# frontend/entrada.css o package.json
python scripts/compilar_css.py

# Copiar las librerías a static/vendor/ (tras cambiar su versión)
python scripts/copiar_librerias.py

# Revisión de configuración
python manage.py check
# Revisión de producción: ejecútala con la variable de entorno DEBUG=False
python manage.py check --deploy

# Detectar cambios de modelo sin migración, sin crear archivos
python manage.py makemigrations --check --dry-run

# Ver el SQL exacto que ejecuta una migración (obligatorio para clasificarla)
python manage.py sqlmigrate pedidos <numero_de_migracion>

# Estado de las migraciones en la base local
python manage.py showmigrations pedidos

# Uso del disco: mide backups/ y media/ de solo lectura, muestra el porcentaje de la cuota
# y la vista previa de la rotación; no borra nada
python manage.py medir_disco
# Pedidos duplicados históricos, de solo lectura; --ids lista los números
python manage.py contar_duplicados

# Contenedor MySQL local (compose.yaml en la raíz; lo ejecuta el desarrollador)
docker compose up -d
docker compose stop
# Nunca `docker compose down -v` ni `docker volume rm mysql_data`.
# Réplica de producción y su refresco: docs/operacion/replica-local.md

# Servidor de pruebas para Playwright MCP (solo Bash; base inventada, nunca la réplica)
DATABASE_URL= DB_NAME=manzagrafica_e2e python manage.py runserver 127.0.0.1:8001
```

Usa siempre `pip` para Python y `pnpm` para Node. Nunca `npm`, `yarn` ni `npx`. No dejes servidores de desarrollo corriendo al terminar.

### Revisión de pantallas con Playwright MCP

Si el servidor `playwright` aparece conectado (`/mcp` en Claude Code), úsalo para la revisión de pantallas de la sección 10, paso 5:

1. Levanta el servidor de pruebas en segundo plano con el comando de arriba, tal cual. El puerto 8001 es solo de la base inventada `manzagrafica_e2e`.
2. Navega solo a `http://127.0.0.1:8001/...`. Entra siempre por `http://127.0.0.1:8001/accounts/login/?next=/pedidos/lista/`, escribiendo `E2E_USUARIO` y `E2E_CLAVE` en el formulario: Playwright pone los valores. Sin `next`, el acceso termina en el panel, que corre la mantención diaria.
3. Revisa a 360 × 800 (el tamaño de partida) y a 1280 × 800, en modo claro y oscuro. Para el oscuro, usa `browser_emulate_media` con `colorScheme: "dark"` y **vuelve a cargar la pantalla**: la aplicación lee la preferencia del sistema al cargar, mientras nadie haya usado el botón «Modo Oscuro» en esa sesión. El botón también sirve, y hay que probarlo si la iteración lo toca.
4. Mide con `browser_evaluate` sin pedir permiso mientras solo **leas** la página (contraste, tamaños, desbordes, tiempos). Si el código la cambia, el hook le pregunta al desarrollador; si simula clics o hace peticiones, se bloquea: usa la herramienta que corresponde.
5. El hook pregunta antes de abrir el panel (`/`), «Respaldar BD» y «Restaurar BD». No entres a ellas salvo que la iteración lo necesite. Un clic hacia esas pantallas o hacia un sitio externo no hace nada y deja un aviso `[MG-GUARDIA]` en la consola (`browser_console_messages`): no es un defecto de la aplicación.
6. Guarda capturas y archivos solo dentro de `.playwright-mcp/` (`filename: ".playwright-mcp/listado-360.png"`). Cualquier otra ruta se bloquea.
7. Detén el servidor al terminar y comprueba que quedó apagado: `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8001/accounts/login/` debe responder `000` (sin conexión). Si responde 200, el servidor sigue encendido: avisa al desarrollador.
8. En la bitácora registra qué pantallas revisaste, a qué ancho, en qué modo y el resultado. No copies capturas ni contenido de `.playwright-mcp/`.

Las pantallas de `/base_datos/` son solo para superusuario y el usuario de pruebas es común: para revisarlas sigue `docs/operacion/pruebas.md`, sección 11.9.

Si el MCP no está disponible, la revisión sigue siendo manual y la hace el desarrollador. Los datos reales (la réplica, en el puerto 8000) y producción los revisa siempre el desarrollador.

### Scripts y comandos largos

El equipo de desarrollo es Windows con Git Bash. Ahí la consola del agente corta los comandos largos y desarma las comillas y las barras invertidas, aunque la sintaxis sea correcta. El síntoma es `unexpected EOF while looking for matching`. Para no perder el intento:

1. No uses heredocs (`<<EOF`, `<<'EOF'`) ni `python -c` con código de varias líneas.
2. Si necesitas un script, créalo como archivo `.py` en tu carpeta temporal con la herramienta de escritura de archivos y ejecútalo aparte: `PYTHONIOENCODING=utf-8 python "<ruta>/script.py"`. No lo guardes en el repositorio, salvo que la iteración lo pida en `scripts/`.
3. Para cambiar Markdown, plantillas o código del proyecto usa la herramienta de edición de archivos, no un script que reemplace texto.
4. Mantén cada comando corto: el texto largo va en archivos, no en la línea de comandos.
5. Si un comando falla por comillas o por `unexpected EOF`, no lo reintentes con otro escape: pasa directo al archivo.

En Claude Code, el hook `.claude/hooks/bloquear_comandos_fragiles.py` bloquea estos comandos antes de ejecutarlos.

## 6. Límites de actuación

**Prohibido (lo hace solo el desarrollador):**

- `git commit`, `git push`, `git merge`, `git pull`, `git rebase`, `git reset`, `git tag` y cualquier operación que reescriba o publique historial.
- Desplegar o tocar PythonAnywhere de cualquier forma: consolas, SSH, recarga de la web app, tarea programada, variables de entorno del servidor, base de datos de producción.
- Ejecutar comandos contra cualquier base de datos que no sea la local en Docker.
- Leer, abrir o copiar respaldos (`backups/`, la carpeta de respaldos descargados que el desarrollador guarda fuera del repositorio y cualquier volcado de la base): contienen nombres, teléfonos y montos de clientes reales.
- Leer o editar `.env` y sus variantes (`.env.local`, `.env.production`...), editar los documentos protegidos (sección 2), `.claude/`, `.mcp.json` o `.git/`. `.env.example` sí se puede leer; editarlo lo hace el desarrollador.
- Usar el navegador de Playwright MCP contra cualquier dirección que no sea `http://127.0.0.1:8001`: ni la réplica (puerto 8000, datos reales), ni PythonAnywhere, ni sitios externos. Levantar el puerto 8001 contra otra base que no sea `manzagrafica_e2e`.
- Instalar, actualizar o configurar Playwright, ejecutar `node`, `pnpm exec` o `scripts/compilar_css.py` (que llama a `node`), leer `../playwright-e2e/` (credenciales del usuario de pruebas), subir archivos o ejecutar código en el proceso de Playwright (`browser_run_code_unsafe`, `browser_file_upload`, `browser_drop`).
- Escribir una migración de Clase 3 (sección 8, regla 1).

**Requiere consulta previa:**

- Crear una migración (`makemigrations`) o aplicarla en local (`migrate`), y editar cualquier archivo de `pedidos/migrations/`.
- Crear o cambiar de rama. El flujo vigente es rama única `main`; una rama solo existe si el desarrollador la pide.
- Editar archivos de configuración: `PedidosApp/settings.py`, `PedidosApp/urls.py`, `PedidosApp/wsgi.py`, `manage.py`, `requirements.txt`, `.gitignore`, `.env.example`, el archivo compose del contenedor y la configuración de Tailwind o de `pnpm`. `PedidosApp/wsgi.py` no se ejecuta en producción: PythonAnywhere usa su propio archivo WSGI, fuera del repositorio, documentado en `docs/operacion/archivo-wsgi-servidor.md`.
- Instalar, actualizar o eliminar dependencias de Python o de Node. Cada dependencia nueva requiere justificar su peso, su impacto en el arranque en frío y en el disco, la alternativa sin dependencia y, si es estructural, una RDA.
- Eliminar o mover archivos.
- Ejecutar `mysql`, `mysqldump` o `python manage.py dbshell`, incluso en local.

**Permitido sin consulta:** editar `pedidos/` (salvo `pedidos/migrations/`), `docs/`, `scripts/` y `_planificacion/` (salvo `_planificacion/README.md`); ejecutar los comandos de la sección 5; leer el repositorio.

## 7. Reglas de contenido

1. Todo el texto visible y toda la documentación están en **español de Chile**, trato de **tú**, lenguaje simple y directo, sin anglicismos innecesarios. Montos en pesos chilenos con punto como separador de miles (`$15.000`); teléfonos con formato `+56 9 XXXX XXXX`.
2. **No inventes datos.** Las reglas de negocio (qué significa cada estado, qué incluye un precio, qué se copia al duplicar) las confirma el cliente y están en `_planificacion/00_producto/logica-de-negocio.md`. Las cifras de producción salen de una medición, nunca de una estimación presentada como dato.
3. Si falta un dato, usa un marcador explícito: `PENDIENTE_CLIENTE` para reglas o datos del negocio y `PENDIENTE_DESARROLLADOR` para decisiones técnicas o de diseño. Regístralo en `registro-pendientes.md`.
4. **Datos personales fuera de la documentación.** Bitácoras, auditorías y evidencias registran conteos, tamaños y tiempos, nunca nombres, teléfonos, correos ni montos de clientes concretos.
5. Nombres de archivo y carpeta en ASCII: minúsculas, guiones, sin tildes ni ñ.

## 8. Reglas técnicas

1. **Clasificación de cambios de esquema.** Toda migración se clasifica antes de proponerla, mirando el SQL que entrega `sqlmigrate`:
   - **Clase 1, metadatos:** etiquetas, textos de ayuda, opciones, orden por defecto, nombres de relación inversa, comportamiento de borrado gestionado por Django. Genera migración, pero MySQL no altera la tabla. Autorizada.
   - **Clase 2, aditiva:** índices, tablas nuevas o columnas que admiten nulo. Altera la tabla sin destruir información. Autorizada, con respaldo previo y ensayo en la réplica local.
   - **Clase 3, destructiva:** renombrar, eliminar, cambiar tipo o imponer obligatoriedad sobre una columna existente. **Prohibida.** Si una corrección la necesita, detente y replantea con el desarrollador.

   Si `sqlmigrate` muestra un `ALTER` donde esperabas Clase 1, la migración no es Clase 1: detente. El SQL de cada migración se copia en la bitácora.
2. **Las migraciones aplicadas no se editan.** Un cambio sobre una migración ya aplicada en producción se hace con una migración nueva.
3. **Atomicidad.** Toda operación que escribe más de una fila relacionada (pedido e ítems, cotización e ítems, conversión de cotización, pago y estado financiero) vive en un único `transaction.atomic()`. Una excepción capturada **dentro** del bloque atómico hace que la transacción se confirme igual: la captura va **fuera** del bloque o la excepción se propaga.
4. **Nada de supresión silenciosa.** Prohibido `except Exception: pass` y equivalentes. Se captura la excepción concreta que se sabe manejar. Una captura amplia (`except Exception`) solo se permite cuando el código no puede fallar hacia el usuario sin protección (el servicio de registro, un decorador de vistas) y siempre registra el problema con `logging` (`logger = logging.getLogger(__name__)` y `logger.exception(...)`; dentro de una vista, con `extra={'request': request}` para que el registro lleve método, ruta y usuario), o con `sys.stderr` dentro del propio servicio de registro. El servicio de registro nunca puede hacer fallar una petición, por eso absorbe sus propios errores después de dejarlos en la salida de error. Nunca se muestra `str(e)` al usuario ni se usa `print` o la salida estándar para errores.
5. **GET nunca escribe.** Toda vista que crea, modifica, elimina o ejecuta procesos (respaldos, cambios de estado, duplicaciones) acepta solo POST con token CSRF y lo declara con `require_POST` o comprobación explícita del método. En las plantillas, esas acciones son formularios, no enlaces. **Única excepción:** el panel (`dashboard`) llama a la mantención diaria, que en la primera visita autenticada del día de Chile escribe como mucho una fila de `HistorialBD`, borra los eventos anteriores a la retención y, los días 1 y 15, genera un respaldo (RDA-009 y RDA-026). No se agregan otras excepciones sin una decisión del desarrollador. Una vista que solo entrega un archivo ya existente (la descarga de un respaldo o del respaldo de emergencia) lee y no escribe: responde GET y HEAD, es solo para superusuario, valida el nombre con un patrón estricto y contra el listado real, y responde el mismo 404 a cualquier fallo (RDA-028).
6. **Fechas en hora de Chile.** `USE_TZ` está activo y la base guarda UTC. «Hoy» se obtiene con `timezone.localdate()` y los límites de un día o de un mes se construyen con `timezone.localtime()`; `timezone.now().date()` entrega la fecha UTC, que en Chile continental ya es el día siguiente durante las últimas horas de la noche. Los filtros sobre un `DateTimeField` usan rangos explícitos de instantes (`__gte` y `__lt`) en lugar de `__date`, `__month`, `__day` o funciones de truncado y extracción (`TruncMonth`, `ExtractMonth` y similares): estos hacen que MySQL convierta la zona horaria columna por columna, no usan índices y devuelven nulo si el servidor no tiene cargadas sus tablas de zona horaria. `__year` con un valor exacto es la excepción: Django lo traduce a un rango de instantes y no convierte la zona horaria.
7. **Configuración.** Se importa siempre como `from django.conf import settings`, nunca desde el módulo del proyecto. Los secretos y las credenciales vienen solo de variables de entorno; `.env.example` documenta las variables sin valores.
8. **Registro, no `print`.** El diagnóstico usa `logging` y el servicio de registro del proyecto. Ningún `print` en código de aplicación.
9. **Arranque liviano.** Las bibliotecas pesadas que usa una sola vista (por ejemplo WeasyPrint) se importan dentro de la función que las necesita: con un solo worker que hiberna, cada importación al arrancar se paga en cada arranque en frío.
10. **Un worker, peticiones en serie.** Ninguna tarea periódica ni operación lenta corre en el ciclo de una petición: van a la orden de gestión de mantención diaria. **Única excepción:** esa misma orden, cuando la dispara la primera visita del día de Chile al panel, con un tope de tiempo para el volcado (RDA-026). Una **lectura de solo lectura con tope de tiempo**, visible solo para un superusuario y que no se repite por sí sola (la medición del disco en la pantalla de la base de datos, RDA-028) no cuenta como operación lenta; su tiempo dentro de la petición se mide en el día 0 de la iteración que la agrega. Ningún servicio externo de terceros en tiempo de ejecución del servidor: la lista blanca de PythonAnywhere lo impide.
11. **Disco escaso.** Toda tabla nueva nace con su política de retención y su purga implementada en la misma iteración. Ningún registro guarda objetos completos ni archivos.
12. **Consultas.** En listados y detalles, los totales y saldos se calculan con anotaciones del conjunto de consulta (`annotate`, `Coalesce`, `Sum`), no con propiedades del modelo que consultan la base por fila. Las relaciones que la plantilla recorre se cargan con `select_related` o `prefetch_related`. Toda optimización registra en la bitácora el número de consultas antes y después.
13. **Dinero y cantidades.** Los montos son enteros en pesos chilenos. Las cantidades se convierten con `Decimal`, nunca con `float`. El IVA es el 19 % del valor neto, redondeado al peso.
14. **Integridad referencial.** Un registro con historial comercial (cliente con pedidos o cotizaciones, producto usado en ítems) no se elimina en cascada: la relación protege el historial y la vista informa al usuario por qué no se puede borrar.
15. **Pruebas primero en las correcciones.** Cada defecto se corrige escribiendo antes una prueba que falla y que pasa con la corrección. Las pruebas se organizan por dominio en un paquete de pruebas, usan funciones o factorías que construyen datos coherentes y corren contra MySQL.
16. **Dependencias.** Versiones exactas siempre, en Python y en Node. `requirements.txt` se guarda en UTF-8 sin BOM y con fin de línea LF.
17. **Interfaz.** Las plantillas extienden `base.html` (en `templates/`), arman las piezas repetidas con los parciales de `templates/partials/` (`{% include %}`; los que llevan formulario o usan `request` no se incluyen con `only`), viven en la carpeta de su dominio (`pedidos/templates/pedidos/<dominio>/`; una pantalla nueva no queda suelta en la raíz) y siguen `DESIGN.md`. Ningún recurso se carga desde un CDN ni desde otro dominio. Ninguna plantilla ni script escribe `<script>` sin `src`, `<style>`, `style=` ni `on…=`: la política de contenido los bloquea. Los valores calculados van en atributos SVG. Texto y controles cumplen contraste WCAG 2.2 AA y tienen foco visible.
18. **Idioma del código.** El dominio del negocio se nombra en castellano: modelos, campos, funciones, clases, módulos, constantes, rutas y sus nombres, y pruebas (`registrar_pago`, `saldo_pendiente`, `lista_clientes`). Los comentarios y los docstrings van en castellano. Se usa inglés solo donde lo imponen Django o Python: los nombres que exige el marco (`Meta`, `save`, `clean`, `handle`, `get_queryset`, `has_view_permission`, `urlpatterns`, `setUp`, `__str__`) y los sufijos de convención (`Form`, `Admin`, `Mixin`). La regla rige para el código **nuevo y el que se toca**; no se renombra código existente por este solo motivo, y nunca los modelos ni sus campos (cambiar un nombre de tabla o de columna es una migración de Clase 3, regla 1).

## 9. Convenciones de la API

La aplicación no expone una API pública. Tiene endpoints internos JSON que el propio JavaScript de la interfaz consume (creación rápida de clientes y productos desde los formularios de pedido y cotización).

- **Rutas:** bajo el prefijo `api/`, en español, con barra final (`api/cliente/nuevo/`).
- **Autenticación:** la misma sesión de Django que el resto de la aplicación; toda ruta exige usuario autenticado.
- **Método y CSRF:** solo POST; el token CSRF viaja en la cabecera `X-CSRFToken`.
- **Respuesta:** `{"success": true, ...datos del objeto creado}` o `{"success": false, "errors": {...}}` con los errores del formulario de Django. Este contrato lo consume `index.js`: cambiarlo requiere cambiar ambos lados en la misma iteración.
- **Validación:** siempre con un formulario de Django; nunca se confía en los datos que calcula el navegador (precios, subtotales, totales). **Única excepción (RDA-030):** el servidor no verifica los precios ni el total que envía un superusuario; para un operador sí los verifica contra el catálogo.
- **Sin versionado:** el cliente y el servidor se despliegan juntos.
- **Errores del sistema:** se registran con el servicio de registro y no exponen detalles técnicos en la respuesta.

## 10. Flujo de trabajo por iteración

1. Lee el registro y la iteración activa (sección 3).
2. Trabaja sobre `main`. No crees ramas salvo que el desarrollador lo pida.
3. Implementa solo lo descrito en los criterios de aceptación. Si detectas trabajo fuera de alcance, anótalo como propuesta en `registro-pendientes.md`; no lo hagas. **Un despliegue, un propósito:** no mezcles en una iteración correcciones que pertenecen a fases distintas.
4. Ejecuta la iteración completa. Resuelve por tu cuenta todo lo que puedas en local. Lo que exige mirar producción (PythonAnywhere, datos reales, registros del servidor) no lo puedes hacer tú: sigue la sección «Evidencia de producción» de `_planificacion/README.md` y entrega al desarrollador los pasos exactos.
5. Verifica: `python manage.py test pedidos` en verde (salvo las pruebas de regresión que la iteración declara como fallidas a propósito), `python manage.py check` sin errores, `python manage.py makemigrations --check --dry-run` sin cambios no previstos, `sqlmigrate` de cada migración nueva con su clase, y revisión de las pantallas tocadas en escritorio y en un ancho de 360 px: con Playwright MCP contra el servidor de pruebas, si está disponible (sección 5, «Revisión de pantallas con Playwright MCP»); si no, la revisión manual del desarrollador contra la réplica local. Lo que dependa de los datos reales de la réplica lo revisa siempre el desarrollador.
6. Escribe la bitácora en `_planificacion/99_bitacora/<epica>/` con la plantilla de `_planificacion/README.md`.
7. Actualiza el estado en `registro-pendientes.md` siguiendo su cuadro «Cómo leer este archivo»: reescribe el resumen y la «Última actualización» de la sección 0 (la anterior pasa sin cambios al inicio de «Estados anteriores»); agrega una fila nueva al final de la tabla de su grupo; y agrega al final de la tabla del mes en curso del historial (sección 5) una línea con enlace a la bitácora, creando el subtítulo del mes si empieza uno. Conserva los finales de línea del archivo. Si corresponde, actualiza también `decisiones.md` y `auditoria-tecnica.md`.
8. Deja la iteración en `En revisión` y entrega al desarrollador un resumen con los archivos modificados, si el despliegue requiere respaldo previo y un mensaje de commit sugerido con el formato `Épica N - Iteración NN-NN: descripción`, en una sola línea de máximo 200 caracteres y en español de Chile; cuenta los caracteres antes de entregarlo. Por ejemplo: `Épica 0 - Iteración 00-06: difiere la carga de WeasyPrint y publica robots.txt`. El commit, la etiqueta y el despliegue los hace el desarrollador.

## 11. Cuándo detenerse y preguntar

- Una corrección necesita una migración de Clase 3.
- `sqlmigrate` muestra SQL distinto del esperado para la clase declarada.
- Falta una regla de negocio que decide el comportamiento (marcada `PENDIENTE_CLIENTE`).
- La tarea cambia o contradice una regla de `logica-de-negocio.md` marcada «Confirmado» o con estado «Pendiente» que pertenece a otra iteración.
- La tarea contradice una RDA, `DESIGN.md` o el plan de trabajo.
- Hay que agregar una dependencia, cambiar configuración, crear una migración o crear una rama.
- Conviene cambiar un documento protegido (sección 2).
- Un cambio aumentaría el tiempo de arranque en frío, el consumo de disco, el número de consultas por página, el tiempo de la primera visita del día al panel (donde corre la mantención diaria) o el consumo de CPU de las consolas.