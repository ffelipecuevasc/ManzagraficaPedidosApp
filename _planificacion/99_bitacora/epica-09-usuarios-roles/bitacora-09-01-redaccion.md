# Bitácora 09-01 · Redacción de la iteración

- **Fecha:** 2027-01-01
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** iteración `Pendiente`, redactada. Sin código, pruebas, migraciones ni despliegue.

## Resumen

Se redactó la 09-01 a partir del análisis de solo lectura del 2026-12-31 y de las decisiones D1 a D9 del desarrollador. Queda una pregunta que bloquea la etapa B (P1: cantidades de 0 o negativas). Se actualizaron la definición de la épica, la RDA-030, la RDA-035, las reglas de negocio, la auditoría y el registro.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `10_epicas/epica-09-usuarios-roles/iteracion-09-01-control-de-acceso-por-rol.md` | Nuevo |
| `10_epicas/epica-09-usuarios-roles/definicion-epica-09.md` | Roles, alcance 1, criterio de término y decisiones |
| `00_producto/decisiones.md` | Actualización fechada en RDA-030 y RDA-035; índice |
| `00_producto/logica-de-negocio.md` | v1.9: USR-02, ITM-02, A-01 (solo operador) y A-04 |
| `00_producto/auditoria-tecnica.md` | AUD-05-031 resuelto |
| `00_producto/registro-pendientes.md` | Estado, pendientes, decisiones, historial y respaldo del 2027-01-01 |

## Verificación

- Lectura del código; no se ejecutaron pruebas, migraciones, servidores ni el navegador.
- Redondeo: con un cálculo en Python, 2,05 × 30 da 61 en coma flotante y 62 con enteros.
- `git ls-files --eol`: los documentos editados estaban en LF.

## Correcciones al análisis del 2026-12-31

1. La página de falla de CSRF **sí** se dibuja con la petición (`django/views/csrf.py:70`); el análisis decía que había que hacerla autónoma.
2. No se bloquean filas al validar: `test_capas` fija cuántos `select_for_update` tiene cada servicio, y hay un solo proceso que atiende las peticiones.
3. Faltó un hueco: el servidor guarda cantidades 0 y negativas, así que la validación de precio y total no basta por sí sola (P1).

## Migraciones

Ninguna. La iteración prevé la `0013`, de Clase 1.

## Decisiones tomadas

- D1 a D9, del desarrollador, anotadas en la iteración. Sin RDA nueva.

## Pendientes y riesgos

- `PENDIENTE_DESARROLLADOR`: P1 (bloquea la etapa B) y P2 de la iteración; aprobar los textos propuestos.
- `PENDIENTE_CLIENTE`, sin bloquear: ítem gratis para el operador.
- La validación suma consultas al guardar, solo para el operador; se miden en la ejecución.
- Con D7, un registro guardado con un caso de media unidad puede variar $1 al editarlo; el conteo del día 0 dice cuántas líneas son.

## Commit sugerido

`Épica 9 - Iteración 09-01: redacta el control de acceso por rol, actualiza RDA-030 y RDA-035, cierra AUD-05-031 y anota el respaldo del 2027-01-01; solo documentos.`
