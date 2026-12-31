# Bitácora 14-08 · Descuadre entre la cantidad de los ítems y el total · etapa A

- **Fecha:** 2026-12-30
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** ~~En curso: etapa A escrita; falta la corrida del desarrollador en la réplica.~~ **Etapa A completa (2026-12-31):** el conteo corrió en la réplica.

## Resumen

Script de solo lectura `scripts/diagnostico/descuadre_cantidades.py`, que cuenta por separado los pedidos y las cotizaciones cuyo total no corresponde a las cantidades guardadas, en seis categorías, y sus pruebas. No cambió el código de la aplicación (`pedidos/` solo suma pruebas), no se corrió contra la réplica ni contra datos reales y no se ejecutó `docker` ni `mysql`.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `scripts/diagnostico/descuadre_cantidades.py` | Nuevo |
| `pedidos/tests/test_script_descuadre_cantidades.py` | Nuevo, 19 pruebas; no consumen números R |
| `_planificacion/10_epicas/epica-14-mantenimiento/iteracion-14-08-descuadre-cantidad-y-total.md` | Decisiones P1 a P4, categorías 3 y 5, limitaciones, estado |
| `_planificacion/10_epicas/epica-14-mantenimiento/definicion-epica-14.md` | Estado de la 14-08 |
| `_planificacion/00_producto/registro-pendientes.md` | Estado, decisiones e historial |
| `_planificacion/99_bitacora/epica-14-mantenimiento/bitacora-14-08.md` | Este archivo |

## Verificación

- `python manage.py test pedidos.tests.test_script_descuadre_cantidades`: 19 pruebas, `OK`.
- `python manage.py test pedidos`: 1.641 pruebas, `OK` (2 omitidas), 2.303 s.
- `python manage.py check`: sin problemas.
- `python manage.py makemigrations --check --dry-run`: `No changes detected`.
- Cubierto por las pruebas: un caso por categoría y sus bordes, la precedencia, el medio peso de 0,25 × $17.850 (solo y mezclado), la coma flotante (0,29 × $3.450 da $1.000), que no escribe, que se niega con otra base, con `DATABASE_URL` y con un servidor no local antes de la primera consulta, y que sin `--ids` no muestra números ni datos.
- Sin revisión de pantallas: no cambió ninguna.
- **No verificado:** la corrida contra la réplica (es del desarrollador).

## Corrida del conteo en la réplica (2026-12-31)

**Volcado [consola]:** `respaldo_31-12-2026_00-40-54.sql`, restaurado en la réplica con paridad 0 (tamaño, huella y tiempo en [`replica-local.md`](../../../docs/operacion/replica-local.md), sección 9).

**Resultado [consola]:**

| Categoría | Pedidos | Cotizaciones |
| :-------- | ------: | -----------: |
| 1 · Sin ítems | 127 | 0 |
| 2 · Cuadra | 1.081 | 36 |
| 3 · Medio peso | 0 | 0 |
| 4 · Con IVA | 0 | 0 |
| 5 · Compatible con decimales perdidos | 1 | 0 |
| 6 · Sin explicar | 0 | 0 |
| **Total** | **1.209** | **36** |

El único registro de la categoría 5 tiene pagos, una diferencia de más de $100 y no quedaría con saldo negativo.

**Decisiones tras el conteo [dicho]:**

- **P2, resuelta:** el registro se revisó con el dueño, que confirmó el precio correcto. No se edita ni se corrige dato alguno.
- **P6, respondida:** la cantidad lleva como máximo dos decimales. D1 y D2 se mantienen.
- El total en $0 al editar un registro sin ítems se resolvió aparte, en la 14-09.
- P5 queda sin decisión aparte.

**Riesgo que queda:** el arreglo no cambia ese registro. Si alguien abre «Editar» y guarda, su total cambiará; lo único que lo evita es no guardar esa edición.

## Migraciones

- Ninguna.

## Criterios de aceptación

- [x] El script corre en la réplica y la bitácora registra la fecha del respaldo y los conteos por categoría (2026-12-31, abajo y arriba).
- Los demás son de las etapas B a E.

## Decisiones tomadas

Todas del desarrollador, el 2026-12-30 (dichas):

- **P1 = A** (la pantalla recalcula los subtotales al cargar; R27 en el navegador; etapa posterior), **P2** después del conteo, **P3** como estaba propuesta y **P4** sí, solo en pantalla con `--ids`.
- **Categoría 3 ampliada** al intervalo entre el menor y el mayor redondeo de cada línea.
- **Categoría 5:** una línea suma exacto solo si es «Unitario» y su cantidad es entera.

Las dos últimas salieron al implementar: el diseño original clasificaba como «decimales perdidos» un registro con los dos redondeos mezclados (medido: $8.925 con dos líneas de 0,25 × $17.850) y daba margen a líneas que no pueden haber perdido decimales.

## Pendientes y riesgos

- **Del desarrollador:** respaldo, refresco de la réplica y corrida (pasos abajo). Conviene antes de desplegar: cada edición guardada de un registro afectado borra su evidencia.
- **Abiertas:** P2 (tras el conteo), P5 y P6.
- **Consecuencia de P1 = A:** los registros ya guardados con el redondeo del servidor propondrán $1 de diferencia por línea de medio peso al editarlos después del arreglo. El conteo no los separa (caen en «Cuadra»).
- **Limitaciones del conteo:** las de la iteración, «Lo que el conteo no puede distinguir».

## Pasos para el desarrollador (PowerShell 7, terminal de PyCharm, raíz del repositorio)

Modifican la réplica solo los pasos 5 y 6. Nada de esto toca producción, salvo generar el respaldo.

**0. Cifrado** (PowerShell como administrador; `replica-local.md`, sección 2). Debe decir protección activada y 100,0 %, y el `.vhdx` estar en D:.

```powershell
manage-bde -status D:
Get-ChildItem "D:\Docker\datos_nuevos_nov_2026\DockerDesktopWSL" -Recurse -Filter *.vhdx | Select-Object FullName, Length
```

**1. Respaldo fresco** (`respaldo.md`, sección 2). Con un superusuario, en `https://manzagrafica.pythonanywhere.com/base_datos/respaldar_bd/`, un solo clic en «Generar Nuevo Respaldo BD», y guardar en la carpeta de respaldos.

**2. Verificar.** Lo único que se completa a mano es la carpeta.

```powershell
.\.venv\Scripts\Activate.ps1
$carpeta = "<carpeta de respaldos>"
$volcado = (Get-ChildItem $carpeta -Filter "respaldo_*.sql" | Sort-Object LastWriteTime -Descending | Select-Object -First 1).FullName
$volcado
python scripts\verificar_respaldo.py $volcado
$LASTEXITCODE
```

Seguir solo si el nombre es el de recién y el código es `0`.

**3. Encender MySQL.**

```powershell
docker compose up -d
```

**4. Confirmar que la réplica existe** (solo lee).

```powershell
docker compose exec db sh -c 'exec mysql -uroot -p"$MYSQL_ROOT_PASSWORD" -e "SHOW DATABASES LIKE ''manzagrafica_replica'';"'
```

**5. MODIFICA: borra la réplica y la crea vacía.** Revisar el nombre antes de pulsar Enter.

```powershell
docker compose exec db sh -c 'exec mysql -uroot -p"$MYSQL_ROOT_PASSWORD" -e "DROP DATABASE manzagrafica_replica; CREATE DATABASE manzagrafica_replica CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"'
```

**6. MODIFICA: restaura el volcado en la réplica** (en la misma terminal del paso 2).

```powershell
$t = Measure-Command { cmd /c "docker compose exec -T db sh -c ""exec mysql -uroot -p`$MYSQL_ROOT_PASSWORD manzagrafica_replica"" < ""$volcado""" }
"Código: $LASTEXITCODE · Segundos: $([math]::Round($t.TotalSeconds, 1))"
```

**7. Paridad y migraciones** (solo lee). Esperado: código 0 y todas las migraciones en `[X]`. No ejecutar `migrate`.

```powershell
$env:DB_NAME = "manzagrafica_replica"
python scripts\diagnostico\paridad_replica.py
$LASTEXITCODE
python manage.py showmigrations pedidos
```

**8. Conteo** (solo lee). Esta salida no trae números ni datos de clientes: es la que se copia a la bitácora.

```powershell
python scripts\diagnostico\descuadre_cantidades.py
$LASTEXITCODE
```

**9. Opcional, números de la categoría 5.** Solo para mirarlos en la aplicación; no se copian a ningún documento ni se pegan en el chat.

```powershell
python scripts\diagnostico\descuadre_cantidades.py --ids
```

**10. Cerrar.**

```powershell
Remove-Item Env:DB_NAME
docker compose stop
```

**Para registrar la corrida:** fecha y hora del volcado, tamaño y SHA-256 (salida del paso 2), tiempo de restauración y la salida del paso 8.
