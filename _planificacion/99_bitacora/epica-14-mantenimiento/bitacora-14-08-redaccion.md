# Bitácora 14-08 · Redacción: descuadre entre la cantidad de los ítems y el total

- **Fecha:** 2026-12-30
- **Agente:** Claude Code (Claude Sonnet 5.6)
- **Estado final:** 14-08 **Pendiente (redactada; D1 a D3 resueltas, P1 a P6 abiertas)**. Solo documentos.

## Resumen

Se redactó la [14-08](../../10_epicas/epica-14-mantenimiento/iteracion-14-08-descuadre-cantidad-y-total.md) y se registró **AUD-05-039 (Crítica)**. Se confirmó la causa (el navegador calcula con todos los decimales y la base guarda dos) y una **segunda causa**: al editar, el servidor redondea el medio peso al par y el navegador hacia arriba. No se tocó código, pruebas, plantillas, configuración ni migraciones, y no se leyó ni escribió la réplica.

## Archivos creados o modificados

| Archivo | Cambio |
| :------ | :----- |
| `_planificacion/10_epicas/epica-14-mantenimiento/iteracion-14-08-descuadre-cantidad-y-total.md` | Nuevo |
| `_planificacion/10_epicas/epica-14-mantenimiento/definicion-epica-14.md` | Fila 14-08 |
| `_planificacion/00_producto/auditoria-tecnica.md` | AUD-05-039 |
| `_planificacion/00_producto/registro-pendientes.md` | Estado actual, estados anteriores, fila 14-08 e historial |
| Esta bitácora | Nueva |

## Verificación

- **Navegador** (Edge sin ventana, `manzagrafica_e2e`, puerto 8001, usuario común): 1,005 × $7.140 se guardó en $7.176 y «Editar» muestra $7.211; 0,25 × $17.850 se guardó en $4.463 y «Editar» muestra $4.462, que se guardó. Se crearon dos pedidos inventados y se eliminaron; sus eventos quedan en esa base. El servidor se detuvo (`curl` responde `000`).
- **Guiones temporales fuera del repositorio, sin base de datos:** filas de `TABLA` que cambian (13) y comparación de redondeos sobre una grilla sintética (8.286.000 combinaciones; 107.577 distintas).
- **No verificado:** cuántos registros reales están descuadrados (lo mide el conteo); que la pantalla de cotización reproduzca el caso en el navegador (se leyó el código: mismo guion y mismo redondeo; la 15-09 lo dedujo igual).
- Suite de pruebas: no se ejecutó (solo documentos).
- **Hook:** `bloquear_lectura_env.py` rechazó dos búsquedas (un filtro negado y un `grep -r`) porque habrían podido abrir `.env`. Se repitieron limitadas a carpetas de código.

## Migraciones

- Ninguna.

## Decisiones tomadas

- D1 a D3, del desarrollador (dichas el 2026-12-30): avisar y no agregar; rechazar en las cuatro puertas; contar sin corregir.
- Ninguna otra: P1 a P6 quedan abiertas.

## Pendientes y riesgos

- **El defecto sigue vivo** hasta desplegar la 14-08. Cada edición guardada de un registro afectado borra la evidencia para el conteo.
- El arreglo propuesto no impide que un registro **ya descuadrado** cambie de total al editarlo (P2).
- `ITM-05` en `logica-de-negocio.md` se actualiza al ejecutar la iteración.
