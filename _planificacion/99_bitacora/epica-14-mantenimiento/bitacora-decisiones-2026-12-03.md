# Bitácora · Decisiones del 2026-12-03 (orden 14-07 / Épica 06 y AUD-05-032)

- **Fecha:** 2026-12-03 (hora de Chile)
- **Agente:** Claude Code (Opus 5.5)
- **Alcance:** solo documentos de `_planificacion/`. Sin código, pruebas, migraciones, commit ni etiqueta. No se empezó la 14-07 ni se redactó la 06-01.
- **Por qué en esta carpeta:** no existe carpeta de traspaso; la decisión d) mueve un hallazgo a la Épica 14 y la a) ordena la 14-07.
- **Rótulos:** [documentado] consta en el repositorio; [dicho] decisión del desarrollador sin documento previo; [inferido] conclusión del agente.

## Decisiones escritas [dicho, 2026-12-03]

| # | Decisión | Dónde quedó |
| :- | :------- | :---------- |
| a | Primero la 14-07, después la Épica 06; la 06-01 espera el cierre de la 14-07 | Registro (cabecera y «Depende de» de la 06-01); definición de la 06 (precondición) |
| b | El criterio «siete días seguidos» se alinea con la RDA-021: ejecución manual verificada el día 0 y primera ejecución programada con su evento, sin plazo | Definición de la 06 (criterio de término, con tachado) |
| c | La 06-02 deja en `docs/operacion/` su nota de renovación de la tarea programada (cada cuatro semanas); la 13-01 la consolida | Definición de la 06 (alcance 2) y de la 13 (alcance 1). La 13-01 no tiene archivo propio: se anotó en la definición de la épica |
| d | AUD-05-032 (Media) pasa a la Épica 14, tema arranque en frío (RDA-022) | Registro, auditoría (nota de cierre de la Épica 05, con tachado) y definición de la 14 (notas). Cierra el aviso 4 de `bitacora-epica-05-cierre.md`, que no se editó |

## Corrección del aviso

La definición de la 06 decía que la 06-02 retira la invocación desde el panel y desde las estadísticas de la base. El registro dice que la del panel queda en la 06-01 (P2 de la 04-01, resuelto el 2026-11-17) [documentado]. Se ajustó la definición al registro, con tachado y «por confirmar al redactar la 06-01». Se agregó la nota de que su última revisión (2026-10-27) es anterior a las RDA-021 a 025.

## Archivos tocados

- `10_epicas/epica-06-mantencion-respaldos/definicion-epica-06.md`
- `10_epicas/epica-13-operacion-continua/definicion-epica-13.md`
- `10_epicas/epica-14-mantenimiento/definicion-epica-14.md`
- `00_producto/auditoria-tecnica.md`
- `00_producto/registro-pendientes.md`
- Esta bitácora

## Contradicciones vistas, sin resolver

1. **Criterio de término de la 06, respaldo «un día 1 o 15»:** exige esperar a que llegue uno de esos días después del despliegue, lo que se parece a una espera (RDA-021) [inferido]. No se tocó: no estaba entre las decisiones.
2. **Definición de la 14, «Lo que ya está asignado a otra épica se queda ahí hasta que el desarrollador lo mueva»** y la frase «hoy no hay ninguna falla Media o Baja movida a esta épica» estaban desactualizadas desde antes (AUD-05-036 tenía destino en la Épica 14 desde el 2026-11-30). La segunda se tachó.
3. **Tabla del registro: la 14-07 «Depende de» 14-06 (propuesta, D4)**, todavía con D1 a D4 abiertas; la 06-01 ahora depende de una iteración con decisiones sin resolver.

## Qué no se pudo verificar

- Que la retirada de la escritura del panel siga en la 06-01: se confirma al redactarla.
- Si `docs/operacion/` ya tiene una nota de renovación de la web app que la 13-01 deba consolidar: no se revisó.
