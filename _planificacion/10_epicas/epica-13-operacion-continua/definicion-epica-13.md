# Épica 13 · Operación continua

- **Estado:** Pendiente
- **Fase del plan:** 7 (`plan-de-trabajo.md`, «FASE 7»). Era la Épica 07 hasta el 2026-10-27; pasa a ser la 13 para que su número coincida con su orden (RDA-014, decisión del desarrollador).
- **Objetivo:** sostener lo construido. Esta épica no termina: sus iteraciones instalan rutinas que se repiten.
- **Precondición:** cada iteración tiene la suya (ver `registro-pendientes.md`). La vigilancia de la expiración (13-01) puede empezar apenas exista la línea base, porque el riesgo de apagado silencioso existe hoy; el desarrollador decidió el 2026-10-27 mantenerla en el orden de la épica.
- **Última revisión:** 2026-11-28 (exclusión de Playwright en las rutinas de producción, RDA-025). El 2026-10-27 fue renumerada de 07 a 13 y ampliada con las rutinas que agregan las épicas 06, 08, 11 y 14.
- **Sin Playwright en producción (RDA-025, 2026-11-28):** todas las rutinas de esta épica que miran producción (la visita rutinaria y la renovación de la 13-01, el despliegue de la 13-02, la lectura de registros de la 13-03) las hace el desarrollador. El navegador del agente (Playwright MCP) solo trabaja contra `http://127.0.0.1:8001` con la base inventada, y su hook bloquea cualquier dirección de PythonAnywhere. Si una rutina necesita una comprobación automática de producción, eso es una decisión nueva con su RDA, no un uso de Playwright.

## Alcance

1. Recordatorios externos de renovación, procedimiento escrito y visita rutinaria:
   - la **web app** (expira al mes sin renovación);
   - la **tarea programada** de la 06-02, que en el plan gratuito se detiene cada **cuatro semanas** si no se renueva desde el correo de aviso de PythonAnywhere (verificado el 2026-10-27). **(2026-12-03, decisión del desarrollador):** la 06-02 deja su propia nota de renovación de la tarea en `docs/operacion/`; la 13-01 la consolida.
2. Lista de comprobación de despliegue consolidada con los pasos de todas las épicas (incluidos «compilar estilos» de la 08-05 y la revisión de la política de seguridad de contenido de la 08-08), como documento vivo en `docs/operacion/despliegue.md`.
3. Rutinas de revisión:
   - **semanal:** errores en `server.log` y ejecución de la tarea diaria;
   - **mensual:** crecimiento de tablas, disco, registro del servidor, que existan los respaldos de los días 1 y 15, y que lleguen los correos de la Épica 11;
   - el hábito de convertir cada error recurrente en una prueba antes de corregirlo.
4. Ensayo semestral de recuperación: restaurar un respaldo en la réplica (~~y, desde la Épica 14, uno descargado de S3~~ **superado el 2026-11-18, RDA-022: sin S3;** si la Épica 14 deja una copia fuera del servidor, el ensayo incluye restaurar esa copia) y verificar su integridad.
5. Registro de la deuda diferida: unificación de `estado_pago` (Clase 3), copia de ítems al duplicar (decisión del cliente), nomenclatura del código e integración continua.
6. Señales que justificarían evaluar un plan de pago, definidas con datos y no por frustración.
7. **Hallazgos de producción del 2026-10-27:**
   - Procedimiento de acceso al panel de PythonAnywhere: quién recarga o despliega (AUD-04-002), en la 13-02.
   - Procedimiento «la app no responde» para el cliente: esperar 15 s, refrescar la página, no recargar desde el panel y avisar con la hora y la pantalla (AUD-04-002), en la 13-02.
   - Guía para leer los registros: `access.log` (502, 499, `response-time`, UTC) y el filtro de las desconexiones (`SIGPIPE`, `Broken pipe`, `write error`), en la 13-03 (AUD-04-002, AUD-04-004, AUD-04-005).
   - Conteo de `Starting uWSGI` y de 502 en la revisión periódica, en la 13-03 (AUD-04-002).

## Para la redacción de 13-02

- **Acceso al panel (AUD-04-002):** quién puede recargar o desplegar, y que la recarga fuera de un despliegue no es una solución a la lentitud. Las credenciales se revisan en la 04-03.
- **«La app no responde»:** guía corta para el cliente: esperar 15 s, refrescar la página, no recargar desde el panel y avisar al desarrollador con la hora y la pantalla.

## Para la redacción de 13-03

- **Guía de lectura de `access.log`** (derivada de la 01-06, evidencia del 2026-10-27): hora en UTC (Chile, UTC−3), qué significan 502 (aplicación reiniciando) y 499 (el navegador cerró antes de la respuesta), cómo leer `response-time` y cómo cruzar con `server.log` (hora de Chile). Sin datos personales: la cadena de consulta de las búsquedas no se copia a ningún documento (AUD-04-003).
- **Filtro de desconexiones (AUD-04-004):** `SIGPIPE`, `Broken pipe` y `OSError: write error` los escribe uWSGI y no se pueden bajar de nivel; la guía los separa de los errores reales. Vigilar la tendencia de `write error`, que estuvo en 0 durante 89 días (línea base al 2026-10-20) y aparece desde el 2026-10-23.
- **Conteo de `Starting uWSGI` y de 502** por semana (AUD-04-002): recargas fuera de un despliegue.
- **Reevaluación de índices (05-03, D5 = A; 2026-12-01):** en una revisión periódica o a demanda (RDA-021), repetir en una réplica refrescada el SQL de la sección 6 de [bitacora-05-03-analisis](../../99_bitacora/epica-05-rendimiento/bitacora-05-03-analisis.md), con 7 corridas y la mediana de la 3 a la 7. Si una consulta cumple los umbrales de la 05-03 (≥ 5 ms, ≥ 10× filas examinadas frente a devueltas y ≥ 20 % de su página), se abre una iteración de índices. Primer candidato: el trabajo semanal (sus tres consultas suman ≈ 22 % de la página).
- **P1, P3 y P5:** la guía debe permitir distinguir un arranque en frío, una recarga y un error real.

## Iteraciones

| Iteración | Nombre | Subfase | Antes |
| :-------- | :----- | :------ | :---- |
| 13-01 | Vigilancia de la expiración de la web app y de la tarea programada | 7.1 | 07-01 |
| 13-02 | Ritual de despliegue consolidado | 7.2 | 07-02 |
| 13-03 | Revisión periódica de registros | 7.3 | 07-03 |
| 13-04 | Ensayo de recuperación ante desastres | 7.4 | 07-04 |
| 13-05 | Deuda diferida y evolución | 7.5 | 07-05 |
| 13-06 | Criterios para evaluar el cambio de plan | 7.6 | 07-06 |

## Decisiones de la épica

- El recordatorio de renovación vive fuera del sistema (calendario personal del desarrollador): si la aplicación se apaga, un aviso dentro de ella no sirve.
- Cada ejecución de una rutina deja una bitácora con un sufijo que dice qué se revisó (`bitacora-13-03-mensual.md`, `bitacora-13-03-mensual-2.md`…). La fecha va dentro del archivo, no en el nombre.
- Respaldo de `media/` (AUD-02-023): la iteración que lo implemente la define el desarrollador; candidatos: una rutina manual en esta épica o el respaldo externo de la Épica 14.

## Criterio de término

- No tiene término: cada iteración se da por instalada cuando su rutina se ejecutó una vez con bitácora, y desde ahí se repite.

## Notas

- **2026-10-27 (reorganización, RDA-014):** renumerada de 07 a 13. Las referencias a 07-01…07-06 en documentos anteriores a esta fecha (bitácoras, auditorías, RDA-013, `docs/operacion/retroceso.md`) se leen como 13-01…13-06. La carpeta cambia de `epica-07-operacion-continua` a `epica-13-operacion-continua`.
- **2026-10-27 (Auditoría 04):** se suma el punto 7 del alcance, con las secciones «Para la redacción» de 13-02 y 13-03 (AUD-04-002, AUD-04-004, AUD-04-005). La guía de `access.log` viene de la 01-06 por decisión del desarrollador, para no sumar trabajo a su parte D.
