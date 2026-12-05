# Evidencia 06-03 · Gestión del disco

- **Fecha del pedido:** 2026-12-05
- **Pedido por:** Claude Code (Sonnet 5.5), al terminar la **fase 1** (local)
- **Criterios que dependen de esta evidencia:** las dos constantes de la **fase 2** (`TOPE_MEDICION_SEGUNDOS`, P7, y `BASE_FIJA_BYTES`, P12 = B), V1 y V2, y el día 0 del despliegue de `v6.3-gestion-disco` (propuesta).
- **Estado (2026-12-05, fase 2):** los puntos **1 y 2 están respondidos** por el desarrollador (consola, pegadas en el chat; abajo, resumidas) y las dos constantes quedaron fijadas (`2,0` y `205.172.438`). **Sigue pendiente el punto 3** (despliegue y día 0), con una incorporación: **cronometrar `medir_disco` en producción**.

> Este archivo existe solo porque el agente no puede obtener estos datos por su cuenta. Responde solo lo que se pide. **Sin IP ni datos de clientes:** solo tamaños, conteos, tiempos y nombres de respaldo (que son fechas).

## Qué intentó el agente

| Dato | Qué intentó en local | Por qué se necesita otra fuente |
| :--- | :------------------- | :------------------------------ |
| Tiempo de la medición (P7) | Pruebas con reloj falso para el mecanismo del tope; la orden no se ejecutó contra `backups/` porque el agente no abre esa carpeta (`AGENTS.md`, sección 6) | El tiempo real lo mide el desarrollador, en la réplica y en producción. La réplica no trae `media/`: ese recorrido solo se mide en producción |
| Base fija (P12 = B) | Nada: depende de la cifra de uso del panel de PythonAnywhere | Solo el desarrollador ve el panel y la consola de producción |
| V1 (¿cuenta la base?) y V2 (registros) | Se revisó el código: la app no tiene archivos de registro propios; la base se mide a diario en `HistorialBD` | Hay que comparar el panel con `du` en producción |
| Rotación en producción | Pruebas con carpetas temporales | La rotación real solo ocurre al generar un respaldo en el servidor |

## Qué necesito del desarrollador

### 1. Corridas de `medir_disco` en la réplica (fase 2, paso 6; P7)

- **Para qué:** fijar `TOPE_MEDICION_SEGUNDOS` con margen amplio, como en la 06-02 (D3). Hacen falta **al menos 10 corridas**.
- **Cómo obtenerlo** (PowerShell, desde la raíz del repositorio, con el MySQL local en Docker encendido y el entorno de la **réplica**, el mismo con que corres el servidor del puerto 8000; la orden solo lee nombres y tamaños de `backups/` y `media/`, y el tamaño de la base):

```powershell
1..10 | ForEach-Object { python manage.py medir_disco | Select-String -Pattern 'Tiempo de la medici|Total medido' }
```

  Cada corrida imprime dos líneas. La **primera** es la de caché fría: anótala aparte. Si quieres ver la salida completa una vez (incluye la vista previa de la rotación y los nombres de los respaldos locales, que son fechas):

```powershell
python manage.py medir_disco
```

- **Respuesta [consola, 2026-12-05]:** **11 corridas** en la réplica: la primera, en frío, **0,155 s**; las otras diez, **0,012 a 0,014 s**. El desarrollador fijó el tope en **2,0 s**. (Llegó el resumen, no las 22 líneas.)
- **Ojo:** la réplica no trae `media/` y su `backups/` es el tuyo; el valor es un **piso** del tiempo de producción.

### 2. Cifras de producción, solo lectura (fase 2; P12 = B, V1 y V2)

- **Para qué:** calcular la base fija (lo que usa la cuenta y la orden no recorre) y resolver V1 y V2. Todo se anota **en el mismo minuto**.
- **Cómo obtenerlo.** Primero, a mano, en el panel de PythonAnywhere: el **uso de disco** que informa (valor y límite), con la fecha y la hora. Después, en una consola Bash, desde la carpeta de la aplicación (la que contiene `manage.py`), tres comandos de solo lectura:

```bash
python manage.py medir_disco
du -sk backups media media/referencias
du -sk ~
```

  Y para V2 (solo tamaños de archivos, ninguna línea de su contenido):

```bash
du -ch /var/log/manzagrafica.pythonanywhere.com.*
```

- **Cómo se calcula la base fija** (lo hago yo en la fase 2, con tus cifras):
  1. Del panel en bytes: el valor del panel por 1.048.576 si el panel usa MiB, o por 1.000.000 si usa MB. **Para saber cuál, compara con `du -sk ~`:** el panel de la línea base (2026-10-20) marcó 180,8 y `du` dio 181. Dime ambas cifras y yo decido la conversión.
  2. **Base fija = uso del panel en bytes − «Exacto: … bytes» del total medido** (la línea `Total medido` de `medir_disco`).
  3. Si el panel ya incluye la base MySQL (V1), la base fija la incluye también; si no, no. Por eso V1 se resuelve con estas mismas cifras: compara (a) el panel, (b) `du -sk ~` y (c) la línea «Tamaño de la base (informativo)». Si (a) ≈ (b), la base no cuenta; si (a) ≈ (b) + (c), cuenta. No sé qué rutas cuenta PythonAnywhere ni cada cuánto actualiza el panel: por eso se comparan tres números.
- **Respuesta [consola, 2026-12-05, 20:24 UTC, producción con `v6.2`]:** se midió con `find` y `du` (no con `medir_disco`, que aún no está desplegado):

  | Dato | Valor |
  | :--- | ----: |
  | `backups/` (bytes aparentes) | 8.170.235 (6 archivos: 5 respaldos y un `.gitkeep` de 0 B) |
  | `media/` (bytes aparentes) | 2.741.807 (10 archivos; `media/referencias/` 728.847 en 2) |
  | Total medido | 10.912.042 |
  | `du -sk ~` | 211.020 KiB = 216.084.480 B (206,07 MiB) frente a 185.940 KiB aparentes |
  | Panel de PythonAnywhere | 206,1 «MB» de 512,0 (40 %) |
  | `/tmp` | 8 KiB |
  | Base MySQL | 2,48 MB |
  | `/var/log` | 800 KiB |
  | `~/.cache` | 32 MiB |

- **Cómo se resolvió** (cálculo del agente, con esas cifras):
  1. **Conversión:** 216.084.480 B = 206,07 MiB = 216,08 MB. El panel marcó 206,1: **cuenta en MiB** aunque rotule «MB».
  2. **V1 (¿cuenta la base?):** el panel (206,1 MiB) coincide con `du` del directorio personal más `/tmp` (206,08 MiB); sumar la base daría 208,5. **No cuenta.**
  3. **V2 (¿cuentan los registros?):** `/var/log` está fuera del directorio personal y pesa 800 KiB; sumarlo daría 206,9. **No cuentan.**
  4. **Base fija** = 216.084.480 − 10.912.042 = **205.172.438 B** (195,7 MiB). Con ella, la producción de hoy da 40,2 %, nivel «normal».
  5. **Aviso:** `du` cuenta bloques y la orden bytes aparentes (211.020 frente a 185.940 KiB en todo el directorio personal): la orden subestima unos 2 KiB por archivo chico de `media/` [inferido]. No se cambió el código.

### 3. Despliegue y día 0 (después de la fase 2)

Los pasos del despliegue están en [la iteración](../iteracion-06-03-gestion-del-disco.md), «Despliegue y día 0», y en `docs/operacion/despliegue.md`, sección 3. Los comandos de la consola de producción:

1. **Antes del respaldo previo** (se genera con `v6.2`, que rota «5 más recientes» y **empuja fuera el más antiguo de los 5**): descarga y verifica ese más antiguo si lo quieres conservar. Luego, el respaldo previo, descargado y verificado (`respaldo.md`, secciones 2 y 3).
2. Etiqueta anotada (propuesta `v6.3-gestion-disco`), despliegue y `migrate --plan` (debe decir que no hay operaciones). Sin `collectstatic` [inferido: no se tocan estáticos; sí cambia el texto de un tooltip de una plantilla].
3. **Antes del respaldo forzado,** la vista previa y la lista de archivos:

```bash
ls -l backups/
python manage.py medir_disco
```

4. **Respaldo forzado** (primera rotación real con el código nuevo) y la comprobación:

```bash
python manage.py mantencion_diaria --forzar-respaldo
ls -l backups/
python manage.py medir_disco
```

   **Lo esperado** (se recalcula con los nombres reales antes de ejecutar): la lista de después coincide con lo que la vista previa de antes dijo que se borraría. Con 5 archivos de partida más el nuevo, **no se borra ninguno** y quedan 6: el más antiguo es el primero ≥ cada corte de la ventana, así que el cajón 2 lo protege.

5. **Qué hizo la mantención, desde la base y no desde los logs** (una sola línea; el resumen del evento solo trae el nombre del respaldo):

```bash
python manage.py shell -c "from pedidos.models import RegistroEvento as R; print([(str(e.momento), e.usuario_id, e.resumen) for e in R.objects.filter(tipo='respaldo_generado').order_by('-momento')[:2]])"
```

   Lo esperado: el evento más reciente con `usuario_id` en `None` y «Origen: mantencion_diaria».
6. Verificar el respaldo nuevo con `scripts/verificar_respaldo.py` (protocolo).
7. **Sin escrituras de más:** el conteo de `HistorialBD` no cambia por `medir_disco` (la orden no escribe).

8. **Nuevo en la fase 2:** en el paso 3, **cronometra** `medir_disco` en producción (la línea «Tiempo de la medición») y anota el uso del panel en ese minuto. Con eso se comprueba el tope de 2,0 s con `media/` real y se aplica la **regla de recalibración**: si el panel y *(base fija + total medido)* difieren en más de 2 MiB, hay una base fija nueva (panel en bytes − «Exacto» de `medir_disco`).

- **Respuesta:** (listas de `backups/` antes y después, salidas de `medir_disco` con su tiempo, uso del panel, línea del evento, resultado de la verificación)

## Lo que no se pudo verificar

- Que `medir_disco` funcione contra el `backups/` real y contra `media/` con archivos reales: las pruebas usan carpetas temporales; el agente no abre `backups/` ni ejecuta la orden contra él.
- La prueba de enlaces simbólicos queda **omitida en Windows** (crear enlaces exige privilegios); se ejecuta donde el sistema lo permite.
- ~~El tiempo real de la medición (P7), la conversión del panel (MB frente a MiB), V1 y V2.~~ **Fase 2:** la conversión (MiB), V1 y V2 quedaron resueltas. **Sigue sin verse** el tiempo de `medir_disco` en producción (solo se midió con `find` y `du`) y que la orden funcione contra el `backups/` y el `media/` reales.
- Que la primera rotación automática de un día 1 o 15 (el siguiente es el 2026-12-15 [inferido por calendario]) coincida con la vista previa: queda como evento por registrar, sin plazo y sin bloquear el cierre.
