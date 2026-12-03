# Bitácora 05-02 · Consultas por fila en plantillas (ejecución local)

- **Fecha:** 2026-12-01 (hora de Chile)
- **Agente:** Claude Code (Opus 5.5)
- **Estado final:** **En revisión**; falta el día 0 ([evidencia-05-02](../../10_epicas/epica-05-rendimiento/evidencia-05-rendimiento/evidencia-05-02.md)) y la cifra de la réplica.
- **Decisiones aplicadas (dichas por el desarrollador, 2026-12-01):** D1 = C, D2 = A, D3 = C (**excepción explícita a RDA-007**, retroceso todo-o-nada), D4 = A, D5 = A; D6 (etiqueta) `PENDIENTE_DESARROLLADOR`.
- **Rótulos:** [consola local] salida vista por el agente en este equipo; [código]; [inferido].
- **Sin** producción, réplica, `.env`, respaldos, commit ni etiqueta.

## 1. Avisos (lo escrito antes frente a lo decidido)

1. **«Sin `models.py`» y «cero cambios en cifras»** de la iteración quedaron superados por D3 = C: `models.py` cambia solo en `porcentaje_pagado`, y esa cifra sube 1 punto en los casos que el `float` truncaba mal. Ninguna pantalla la muestra [código]. Tachado en la iteración.
2. **Valor 0 (AUD-02-026) y pago de más:** sin cambio. Valor 0 sigue dando 100 (rama propia); el pago de más sigue en 120 (`12.000 * 100 // 10.000`). Lo cubre `test_matriz_de_saldos`, que cambió **solo** el caso «error de float al truncar» (28 → 29); los casos de tercios y 99,9 % dan lo mismo con enteros [consola local].
3. **Fallas esperadas: de 3 a 2** (R8 y R9). R15 sin `@expectedFailure`; su comentario «06-05» se corrigió (renumerada a 07-02 por RDA-014).
4. **AUD-02-025 y la 07-02:** la 07-02 ya no lo recibe; AUD-02-015 sigue allí. Nota en la fila de la auditoría y en `definicion-epica-07.md`.
5. **`editar_pago` también pinta `pago_form.html`** [código]: para que la plantilla lea `saldo_db`, esa vista también trae el pedido anotado (misma cantidad de consultas que `pago.pedido`). Es una quinta vista tocada, dentro de la pantalla «formulario de pago» de D1 = C.
6. **El separador de miles es un espacio duro**, no un punto (`intcomma` con `es-cl`, ya anotado en `test_eliminar_pedido.py`, `PENDIENTE_DESARROLLADOR` de la 04-10). Las pruebas de cifra lo usan; no se cambió.
7. **Incidente propio, corregido:** un `sed` mío dejó `test_consultas_por_fila.py` con una codificación distinta de UTF-8; lo borré y lo escribí de nuevo (archivo nuevo, sin historial). Desde ahí, las plantillas se cambiaron con reemplazos solo ASCII.

## 2. Qué se hizo

| Paso | Resultado |
| :--- | :-------- |
| Medir «antes» | `consultas_por_pagina.py` en fábrica → [consultas-fabrica-05-02-antes.txt](consultas-fabrica-05-02-antes.txt) |
| Prueba primero | `pedidos/tests/test_consultas_por_fila.py`, 9 pruebas: **antes, las 5 de consultas fallan** (16 ≠ 8 con 5 deudores; 9 ≠ esperado en el detalle de pedido; 8 en el detalle de pago; 9 en el formulario) **y las 4 de cifra pasan** [consola local]. R15 fallaba (fallo esperado) |
| `con_saldos` | `pedidos/consultas.py`: `Coalesce(Sum('pagos__monto'), Value(0), output_field=IntegerField())` y `saldo_db`; un solo join a pagos; comentario de la trampa de las dos sumas |
| Vistas | `detalle_pedido`, `ingresar_pago`, `editar_pago`, `detalle_pago` (deja el pedido anotado en `pago.pedido`), `estadisticas_pagos` (misma anotación, ahora importada) |
| Plantillas | `saldo_pendiente` → `saldo_db` y `total_pagado_real` → `pagado_db` en las cuatro; sin cambio de marcado ni de clases |
| `porcentaje_pagado` | `self.total_pagado_real * 100 // self.valor_venta`; rama de valor 0 intacta |
| Medir «después» | → [consultas-fabrica-05-02-despues.txt](consultas-fabrica-05-02-despues.txt) |

## 3. Cifras antes y después [consola local, fábrica, 2.ª llamada]

| Pantalla | Caso | Antes (N → 3N) | Después (N → 3N) |
| :------- | :--- | :------------- | :--------------- |
| Estadísticas de pagos | peor caso (con WhatsApp), 4 → 12 deudores | 14 → 30 (crece +2) | **6 → 6 (constante)** |
| Estadísticas de pagos | mejor caso (sin WhatsApp) | 10 → 18 (crece +1) | **6 → 6** |
| Detalle de pedido | sin pagos ni ítems | 9 | **6** |
| Detalle de pedido | N pagos y 0 ítems | 9 → 9 | **6 → 6** |
| Detalle de pedido | N ítems (AUD-05-036, sin tocar) | 19 → 39 | 16 → 36 (sigue +1 por ítem) |
| Detalle de pago | pedido con N pagos | 8 | **5** |
| Formulario de pago | con pedido | 9 | **7** (prueba `assertNumQueries`) |
| Formulario de pago | selector general | 6 | 6 |
| Listado, trabajo semanal, panel | — | 5, 8, 5 | sin cambio (no se tocaron) |

**Réplica:** antes, 104 consultas con 49 deudores (05-00) [consola]; después, `PENDIENTE` (comando en la sección 5). Esperado ≈ 6 [inferido].

## 4. Verificación [consola local]

- `python manage.py test pedidos`: **538 pruebas, `OK (expected failures=2)`** (R8 y R9).
- `python manage.py check`: sin problemas. `makemigrations --check --dry-run`: «No changes detected».
- Sin cambios en `settings.py`, `requirements.txt`, migraciones, `index.js`, `admin.py`, `item.producto` ni `views.py` «hoy» (antes `:1770`).
- **Revisión de pantallas:** no se hizo con Playwright en esta sesión. Las plantillas solo cambian el nombre de la variable (sin marcado ni clases nuevos); la comparación visual queda para el desarrollador, en la réplica (cuatro pantallas, 360 px y escritorio).

## 5. Comando para la réplica (lo corre el desarrollador, PowerShell)

```powershell
$env:DB_NAME = "manzagrafica_replica"
python scripts/diagnostico/consultas_por_pagina.py --replica --salida _planificacion/99_bitacora/epica-05-rendimiento/consultas-replica-05-02.txt
Remove-Item Env:DB_NAME
```

Informar: la fila de estadísticas de pagos (consultas y ms), el detalle de pedido, el detalle de pago y el formulario con pedido.

## 6. Archivos tocados

`pedidos/consultas.py` (nuevo), `pedidos/views.py`, `pedidos/models.py` (solo `porcentaje_pagado`), `pedidos/templates/pedidos/{estadisticas_pagos,pedido_detail,pago_detail,pago_form}.html`, `pedidos/tests/test_consultas_por_fila.py` (nuevo), `pedidos/tests/test_dinero.py`, `pedidos/tests/test_regresiones.py`; en `_planificacion/`: la iteración, `evidencia-05-02.md` (nuevo), esta bitácora y las dos salidas del script (nuevas), `definicion-epica-05.md`, `definicion-epica-07.md`, `registro-pendientes.md` y `auditoria-tecnica.md` (AUD-01-008 y AUD-02-025).

**Respaldo previo del despliegue:** sin migración; lo decide el desarrollador, como en la 05-01.
