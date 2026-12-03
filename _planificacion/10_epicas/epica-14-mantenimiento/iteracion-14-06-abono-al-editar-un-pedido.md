# Iteración 14-06 · Arreglo urgente: abono al editar un pedido

- **Épica:** 14 · Mantenimiento
- **Estado:** **Terminada · verificada en producción (2026-12-01).** `v14.5-abono-edicion` (`a9c2c93`); un solo `Starting uWSGI` a las 20:14:07 (hora de Chile); sin retroceso; día 0 con crear con abono, «Ingresar Pago», editar con guardado y borrado ([evidencia-14-06](evidencia-14-mantenimiento/evidencia-14-06.md), [bitacora-14-06-cierre](../../99_bitacora/epica-14-mantenimiento/bitacora-14-06-cierre.md)). **Versión estable vigente: `v14.5-abono-edicion`.** Primer uso real: el dueño creó el pedido #1104 con abono inicial a las 20:16:46 [PA]. **No verificado:** otros equipos o celulares del dueño; el dueño aún no ha hecho una edición real.
- ~~**Estado:** **En revisión (2026-12-01): implementada en local**, pendiente de la revisión del desarrollador con la réplica y del día 0 en producción ([bitacora-14-06](../../99_bitacora/epica-14-mantenimiento/bitacora-14-06.md)). Decisiones del desarrollador (2026-12-01): **D1 A, D2 A, D3 A** (se mantiene «Ingresar Pago»), **D4: se toca `index.js` en esta iteración** (consultado: D4-B no se cumplía porque los pasos 2 y 3 se muestran por JavaScript; el desarrollador eligió hacerlo aquí), **D5 `v14.5-abono-edicion`** (propuesta; la fija el desarrollador). ~~Pendiente (redactada, decisiones abiertas).~~ Redactada el 2026-12-01 ([bitacora-14-06-redaccion](../../99_bitacora/epica-14-mantenimiento/bitacora-14-06-redaccion.md)).~~
- **Subfase del plan:** ninguna (arreglo urgente, RDA-022).
- **Depende de:** ninguna. Por ser Crítica, va **antes de cualquier otra iteración pendiente** (tabla de gravedades de la Épica 14). Versión estable vigente al desplegar: ~~`v5.1-arranque-medido` (la 05-07 no desplegó; dato del registro, sin verificar en el servidor)~~ **`v5.2-consultas-por-fila` (`815a250`)**, confirmada con `git describe --tags` en el servidor (2026-12-01) [PA]; el dato anterior estaba desactualizado.
- **RDA relacionadas:** RDA-007 (un despliegue, un propósito; aviso al cliente), RDA-021 (sin esperas: día 0 y plan de retroceso), RDA-022 (Crítica = arreglo urgente), RDA-024 (alcance de la Épica 14).
- **Hallazgos que cierra:** AUD-05-037 (Crítica). Antecedente: AUD-02-004 (parte del abono, decisión 8-A de la 03-03). **No repara datos históricos:** eso es la 14-07.
- **Cambio de esquema:** ninguno. No hay migración. **Si la ejecución descubriera que hace falta una, la iteración se detiene y se informa.**
- **Respaldo previo al despliegue:** no lo exige por sí misma (formulario, vista y plantilla; ni esquema ni datos). Si el desarrollador quiere uno, se usa el protocolo normal.
- **Etiqueta y ventana:** `PENDIENTE_DESARROLLADOR` (D5). Propuesta: **`v14.5-abono-edicion`**. Retroceso: la versión estable vigente al desplegar (~~hoy `v5.1-arranque-medido`~~ **`v5.2-consultas-por-fila`**, corregido el 2026-12-01). **Etiqueta fijada: `v14.5-abono-edicion`.**
- **Archivos que tocará la ejecución:** `pedidos/forms.py` (formulario de edición), `pedidos/views.py` (`editar_pedido`), `pedidos/templates/pedidos/pedido_form.html` (bloque de pago) y pruebas nuevas. **No toca** configuración, dependencias, estáticos ni migraciones. `index.js` solo si D4 lo exige, lo que se consultaría antes.

## Objetivo

Que la edición de un pedido no pueda aceptar ni mostrar un abono de forma engañosa, y que el usuario llegue al camino correcto para abonar: el botón «Ingresar Pago» del detalle (`ingresar_pago`).

## Cómo se lee este documento

- **Verificado en el repo:** leído el 2026-12-01 en `main` (`aa76525`), con archivo y línea.
- **Dicho por el dueño o el desarrollador:** el caso del pedido 1061 y que el defecto existe desde `v0.0-inicial`. El agente no lo comprobó.
- **Inferido:** sale de leer el código, sin reproducirlo en pantalla. La primera prueba lo confirma o lo desmiente.

## Qué pasa hoy (AUD-05-037, Crítica)

- `pedido_form.html:381-420` muestra, al crear **y al editar**, el bloque «Pago Inicial (Opcional)» con «Monto a Abonar» (`name="abono_inicial"`, `id="id_valor_abonado"`) y «Método de Pago» (`metodo_pago`, deshabilitado hasta que `index.js:797-800` lo habilita al escribir un monto).
- `PedidoForm` declara `abono_inicial` (`forms.py:92`) y lo valida contra el valor de venta (`clean_abono_inicial`, `forms.py:130`). `Meta.exclude` (`forms.py:102`) deja dentro todos los demás campos del modelo.
- `editar_pedido` (`views.py:320-361`) guarda el pedido, rehace los ítems, recalcula `estado_pago` (R11) y registra `pedido_modificado`. **Nunca lee `abono_inicial`.** Solo `crear_pedido` crea el `Pago` (`views.py:256-280`).
- **Resultado:** con un abono mayor que 0 y no mayor que el valor, la edición se guarda y el abono desaparece sin aviso. Con un abono mayor que el valor, el formulario muestra un error y no guarda nada. Ese caso no es silencioso, pero sigue siendo engañoso.
- **Caso real:** pedido 1061 (ver AUD-05-037). No quedan rastros recuperables en `Pago`, `RegistroEvento` ni `access.log`.
- **Nombre del botón [verificado]:** en el detalle, el camino correcto se llama **«Ingresar Pago»** (`pedido_detail.html:274-276`, `{% url 'ingresar_pago' pedido.id %}`), no «Registrar pago». El texto del aviso tiene que usar el nombre que ve el usuario o cambiar el botón: lo fija D3.

## Decisiones abiertas (las resuelve el desarrollador)

| # | Decisión | Opciones |
| :- | :------- | :------- |
| D1 | Qué hace el servidor si la edición recibe `abono_inicial` mayor que 0 (por ejemplo, una página vieja abierta antes del despliegue o un envío manual) | **A (Recomendada):** rechazar con un aviso visible («Los pagos no se registran al editar. Usa "Ingresar Pago" en el detalle del pedido») y no guardar nada; el formulario vuelve con lo escrito (mismo contrato de error de la 03-04). Es lo único que no pierde nada en silencio: el usuario sabe que el abono no entró. B: guardar el resto del pedido y avisar que el abono se ignoró (mensaje después de la redirección). Es más cómodo, pero el aviso puede pasar inadvertido tras redirigir al detalle. C: ignorarlo sin aviso. **Es el comportamiento actual**; se deja solo como constancia. |
| D2 | Cómo se arma el formulario de edición | **A (Recomendada):** un formulario de edición sin el campo `abono_inicial` (subclase de `PedidoForm` que lo quita). Con A, el formulario ya no ve el valor enviado, así que D1-A exige revisar `request.POST` en la vista de forma explícita. B: el mismo formulario con el campo `disabled`. Django ignora el valor enviado y usa el inicial, así que también descarta en silencio y no sirve para D1-A sin una revisión explícita. |
| D3 | Qué ve el usuario en lugar del campo al editar | **A (Recomendada):** total pagado, saldo y lista de pagos (fecha, método, monto) en solo lectura, y un botón «Ingresar Pago» que abre `ingresar_pago` con el pedido ya elegido. Agrega consultas: se cargan con una anotación o un `prefetch_related` y se cuentan antes y después (regla 8.12). B: el contenedor deshabilitado (gris), sin datos. Es engañoso porque parece que se pudiera habilitar. C: ocultar el bloque. Es lo más simple, pero el usuario no encuentra el camino correcto. **Subdecisión:** el texto del botón y del aviso dice «Ingresar Pago» (como hoy en el detalle) o se cambia el botón del detalle a «Registrar pago». Cambiarlo amplía el alcance: se recomienda mantener «Ingresar Pago». |
| D4 | «Paso 4» propio para el pago inicial al **crear** (propuesta del desarrollador) | Hoy el formulario tiene tres contenedores con `<h2>` (`pedido_form.html:58`, `:135` y `:284`) y el pago inicial vive al final del tercero (`:381`). **A:** moverlo a un cuarto contenedor en esta iteración, si es solo mover marcado. **B (Recomendada):** hacerlo aquí solo si no cambia `index.js` ni estilos. `index.js` busca los elementos por `id` (`id_valor_abonado`, `metodo_pago`, `container-metodo`), así que mover el bloque no debería romperlo [inferido, sin probar]. Si la revisión muestra que hace falta tocar JavaScript o CSS, se deriva a la Épica 08. **Por qué B y no A:** el cambio es pequeño, pero toca la pantalla de creación, que no tiene el defecto. Si el despliegue falla, se querrá saber si la causa es el arreglo o el cambio de diseño (RDA-007). B lo acota a mover marcado. C: derivarlo completo a la Épica 08. Es la opción más limpia si el desarrollador prefiere que el arreglo urgente no toque la creación. |
| D5 | Etiqueta y ventana de despliegue | `PENDIENTE_DESARROLLADOR`. Propuesta: **`v14.5-abono-edicion`** (patrón `v<fase>.<correlativo>-<propósito>` de `despliegue.md`, sección 1; la última de la épica fue `v14.4-fecha-entrega`). Ventana: lo antes posible, por ser Crítica. |

## Alcance

1. **Formulario de edición** (`forms.py`), según D2.
2. **`editar_pedido`** (`views.py`): la regla de D1 y, si D3 = A, el total pagado, el saldo y los pagos en el contexto, con consultas medidas.
3. **`pedido_form.html`:** el bloque de pago, solo en modo creación; en modo edición, lo que decida D3. Y lo que decida D4.
4. **Pruebas** escritas antes del arreglo (sección siguiente).
5. **Documentación:** bitácora, registro, auditoría (AUD-05-037 pasa a «Resuelto en 14-06» al verificarse en producción) y la fila del despliegue en `docs/operacion/despliegue.md`, sección 5 (la agrega el desarrollador).

## Pruebas (regla 15: se escriben antes y fallan con el código actual)

Archivo nuevo **`pedidos/tests/test_abono_edicion.py`**, con las factorías de `factorias.py` y pedidos con id ≥ 1000 (lección de la 14-01). Las regresiones se anotan en el encabezado de `test_regresiones.py`, como las anteriores. **Suman 2 regresiones nuevas: R22 y R23** (la última usada es R21).

- **T1 · R22 · el abono al editar no se pierde en silencio.** Pedido con valor $40.000 y un pago de $20.000. `POST` a la edición con `abono_inicial=20000`, `metodo_pago=TRANSFERENCIA` e ítems válidos. Se espera: el número y los montos de los pagos no cambian, y la respuesta trae un aviso visible (`role="alert"` con el texto aprobado en D1). Con D1-A, además, el pedido no cambia. Con D1-B, el pedido cambia y el aviso aparece tras la redirección. **Falla hoy:** redirige al detalle sin aviso.
- **T2 · R23 · la edición no ofrece el campo de abono editable.** `GET` a la edición de un pedido: el HTML no contiene un `<input>` editable con `name="abono_inicial"` ni un `<select name="metodo_pago">`. **Falla hoy:** el bloque se muestra sin condición.
- **T3 · la creación no cambia.** `GET /pedidos/nuevo/` sigue mostrando «Monto a Abonar» y «Método de Pago». `POST` con abono crea un `Pago` con monto y método. Sin abono no crea pagos. Un abono mayor que el valor sigue dando error. No es regresión nueva: protege lo que ya cubren `test_pedidos.py:135` y `test_contrato_error.py`, que deben seguir en verde sin cambios.
- **T4 · la edición muestra los pagos en solo lectura** (solo si D3 = A). Pedido con dos pagos: el HTML de la edición muestra el total pagado y el saldo con formato `$20.000`, un elemento por pago y un enlace a `ingresar_pago` del pedido (`|unlocalize` en el id). Con `CaptureQueriesContext`, el número de consultas es **igual con 2 y con 10 pagos**. **Falla hoy.**

## Pasos

0. Sin consulta previa, salvo que D4 lleve a tocar `index.js` o estilos: entonces se consulta.
1. **Línea base local:** `python manage.py test pedidos` (547 pruebas, `OK (expected failures=2)` el 2026-12-01; se anota el número vigente), `check` y `makemigrations --check --dry-run`. Consultas de `GET` a la edición, antes del cambio.
2. **Pruebas primero:** T1, T2 y T4 **fallan** con el código actual. Si T1 no falla, la causa no es la leída: se detiene y se vuelve a diagnosticar.
3. Corregir (alcance 1 a 3) hasta que pasen.
4. Suite completa, `check` y `makemigrations --check --dry-run` sin cambios. **Si aparece una migración, se detiene la iteración y se informa.**
5. Consultas de la edición, después del cambio (regla 8.12).
6. **Revisión de pantallas** (`AGENTS.md`, sección 5): con Playwright MCP contra `127.0.0.1:8001` (`manzagrafica_e2e`) si está disponible: crear y editar pedido a 360 × 800 y 1280 × 800, claro y oscuro. La revisión con datos reales de la réplica la hace el desarrollador.
7. Bitácora, registro y auditoría; estado «En revisión»; pasos de producción y mensaje de commit.

## Aviso al cliente (RDA-007)

- **Antes del despliegue:** aviso breve de la hora de la actualización (texto literal por aprobar).
- **Ya, sin esperar el despliegue:** el mensaje al dueño de [bitacora-14-06-redaccion](../../99_bitacora/epica-14-mantenimiento/bitacora-14-06-redaccion.md) (abonar solo desde «Ingresar Pago» y no cobrar deudas antiguas sin revisar). Lo envía el desarrollador.

## Verificación el mismo día (RDA-021; la hace el desarrollador)

1. **[PC]** Lista de `despliegue.md`, sección 2: pruebas en verde, `check --deploy` con las advertencias conocidas, `makemigrations --check --dry-run` → `No changes detected` y etiqueta publicada.
2. **[PC]** `git diff --stat <retroceso> <etiqueta> -- requirements.txt pedidos/migrations PedidosApp/settings.py pedidos/static` **sin salida**. Si D4 tocara estáticos, habría `collectstatic` y se anota.
3. **[PA]** Despliegue sin `pip` ni `migrate`; `git describe --tags`; `check`; un solo **Reload**.
4. **[Navegador]** Pantallas de `despliegue.md`, sección 3.7.
5. **[Navegador]** Editar un pedido de prueba: no aparece «Monto a Abonar»; se ve lo que decidió D3; el botón lleva a `ingresar_pago` con el pedido elegido y un pago de prueba de $1.000 se guarda. Crear un pedido de prueba con abono: el `Pago` se crea. Después se borran los datos de prueba con el protocolo vigente (`PENDIENTE_DESARROLLADOR`: confirmarlo, como en la 14-01).
6. **[PA]** `server.log` desde el reinicio: sin `nivel=ERROR` nuevos.

## Plan de retroceso

- **Disparadores:** un 500 al crear o editar pedidos; la creación deja de guardar el abono inicial; la edición no guarda.
- **Cómo:** `retroceso.md`, caso 1 (sin migraciones): volver a la etiqueta de retroceso, `check`, Reload y las pantallas de la sección 3.7.
- **Qué no se pierde:** ningún dato. Lo único que vuelve es el defecto, que ya existía.

## Criterios de aceptación (criterio de término)

- [ ] T1, T2 y T4 (si aplica) fallan antes del arreglo y pasan después; T3 y las pruebas existentes de creación siguen en verde.
- [ ] Suite completa en verde; `check` y `makemigrations --check --dry-run` sin cambios; **ninguna migración**.
- [ ] Consultas de la edición medidas antes y después en la bitácora (si D3 = A, constantes con el número de pagos).
- [ ] Revisión de pantallas de crear y editar a 360 px y escritorio, claro y oscuro, registrada.
- [ ] Día 0 en producción: la edición no ofrece el abono y el camino «Ingresar Pago» guarda el pago (verificación 5), sin `ERROR` nuevos.
- [ ] AUD-05-037 pasa a «Resuelto en 14-06» solo en lo que toca al código. Los abonos ya perdidos siguen en la 14-07.

## Resultado del cierre (2026-12-01)

| Criterio | Estado | Dónde |
| :------- | :----- | :---- |
| T1, T2 y T4 fallan antes y pasan después | Cumplido | [bitacora-14-06](../../99_bitacora/epica-14-mantenimiento/bitacora-14-06.md) |
| Suite en verde, sin migraciones | Cumplido | Evidencia A y B |
| Consultas medidas (7 → 8, constantes) | Cumplido | [bitacora-14-06](../../99_bitacora/epica-14-mantenimiento/bitacora-14-06.md) |
| Pantallas a 360 px y escritorio | Escritorio cumplido; **360 px no conforme** por el menú lateral fijo, anterior a la iteración | [bitacora-14-06](../../99_bitacora/epica-14-mantenimiento/bitacora-14-06.md) |
| Día 0 | Cumplido: edición guardada (#1108, 21:03:39), «Ingresar Pago» (pago #1319), crear con abono (#1104 real), 0 errores | Evidencia C, E y F |
| AUD-05-037 solo en el código | Cumplido | Auditoría |

Las casillas de arriba no se marcan aquí: el detalle de cada criterio está en esta tabla.

## Riesgos

- **Páginas abiertas antes del despliegue:** un formulario de edición cargado con la versión anterior todavía envía `abono_inicial`. D1 decide qué pasa en ese caso, y T1 lo cubre.
- **Engaño residual:** si D3 = B, el contenedor gris sigue sugiriendo que el pago se puede hacer ahí.
- **Arreglar no recupera:** los abonos perdidos no vuelven con este arreglo. Su conciliación es la 14-07.

## Fuera de alcance

- **Cambiar `exclude` por `fields` en `PedidoForm`** (`forms.py:102`) y en las otras vistas que lo usan. **Evaluación:** `exclude` admite cualquier campo nuevo del modelo sin decisión explícita, que es la misma clase de descuido que este hallazgo. Pero cambiarlo afecta `crear_pedido`, la duplicación y la conversión, y es otro propósito. **Propuesta:** Épica 07 (07-04, deuda técnica menor) o Épica 04 si se trata como asignación masiva. Va como propuesta en el registro.
- **Reparar o conciliar datos históricos:** 14-07.
- **Rediseño general del formulario:** Épica 08 (y D4 si se deriva).
- **Sobrepago y la regla de saldos:** propuesta existente de la Épica 14 (respuesta 6 del cliente).
- `index.js:302` (`btn-submit-pedido` inexistente): propuesta ya registrada, sin iteración.
