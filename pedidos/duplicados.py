"""Pedidos duplicados históricos, de solo lectura (iteración 06-04, bloque B; D2, P12 y P13).

Un **duplicado** es un pedido del mismo cliente, con los mismos ítems (producto y cantidad), creado con
hasta 60 s de diferencia de otro. Esta consulta **solo cuenta**: no borra, no escribe, no deja eventos y
no hace falta migración. Borrar un pedido es otra decisión, con confirmación del cliente, caso por caso.

Cómo se define (P13, que afina D2 sin cambiarla):

- **Instante:** `fecha_solicitud`. `Pedido` no tiene fecha de creación; la fecha no está en el formulario
  y se fija al crear por los tres caminos (crear, duplicar y convertir).
- **Firma:** el cliente más el multiconjunto de `(producto, cantidad)` de sus ítems. Se ignoran el orden
  y el precio unitario. Las cantidades se comparan como `Decimal` por valor (`2` y `2,00` son iguales).
- **Grupo:** pedidos de la misma firma, ordenados por fecha, donde la diferencia entre **consecutivos** es
  de 60 s o menos (inclusive). Tres pedidos a 40 s cada uno son un grupo de 3.
- **Sobrantes:** pedidos en grupos menos grupos.
- **Piso:** los duplicados que ya se borraron no aparecen, y un pedido cuyos ítems se editaron después tiene
  otra firma. La cifra es un mínimo del problema histórico, no el total.

Costo: dos consultas, sin consulta por fila (regla 8.12): los pedidos, y los ítems solo de los pedidos
**candidatos** (los que tienen otro del mismo cliente a 60 s o menos). Con ningún candidato es una sola.
El mes de cada grupo es el de Chile del primer pedido, calculado aquí con `timezone.localtime` y no con
funciones de la base (regla 8.6).
"""
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal
from typing import NamedTuple

from django.utils import timezone

from .models import ItemPedido, Pedido

VENTANA = timedelta(seconds=60)     # «Hasta 60 s», inclusive, entre pedidos consecutivos.
CINCO_SEGUNDOS = timedelta(seconds=5)


class FilaPedido(NamedTuple):
    id: int
    cliente_id: int
    momento: datetime        # `fecha_solicitud`, con zona horaria.
    resumen: str             # Solo para saber si dos pedidos lo comparten; nunca se muestra.
    valor_venta: int         # Ídem.


@dataclass(frozen=True)
class Grupo:
    pedidos: tuple                 # Números de pedido, en orden de fecha.
    momento_inicial: datetime      # Fecha del primero.
    diferencia_maxima: timedelta   # La mayor diferencia entre consecutivos del grupo.
    sin_items: bool                # Firma vacía: evidencia débil.
    mismo_resumen: bool
    mismo_valor: bool
    mes: str                       # `AAAA-MM`, mes de Chile del primer pedido.


@dataclass(frozen=True)
class Resultado:
    pedidos_revisados: int
    grupos: tuple

    @property
    def pedidos_en_grupos(self):
        return sum(len(grupo.pedidos) for grupo in self.grupos)

    @property
    def sobrantes(self):
        return self.pedidos_en_grupos - len(self.grupos)

    @property
    def de_dos(self):
        return sum(1 for grupo in self.grupos if len(grupo.pedidos) == 2)

    @property
    def de_tres_o_mas(self):
        return sum(1 for grupo in self.grupos if len(grupo.pedidos) >= 3)

    @property
    def hasta_5s(self):
        """Grupos cuya mayor diferencia entre consecutivos es de 5 s o menos."""
        return sum(1 for grupo in self.grupos if grupo.diferencia_maxima <= CINCO_SEGUNDOS)

    @property
    def de_5_a_60s(self):
        """Grupos con una diferencia mayor de 5 s y de hasta 60 s (suman con `hasta_5s` el total)."""
        return len(self.grupos) - self.hasta_5s

    @property
    def sin_items(self):
        return sum(1 for grupo in self.grupos if grupo.sin_items)

    @property
    def mismo_resumen(self):
        return sum(1 for grupo in self.grupos if grupo.mismo_resumen)

    @property
    def mismo_valor(self):
        return sum(1 for grupo in self.grupos if grupo.mismo_valor)

    @property
    def por_mes(self):
        """Grupos por mes de Chile (`AAAA-MM`), del más antiguo al más reciente."""
        meses = defaultdict(int)
        for grupo in self.grupos:
            meses[grupo.mes] += 1
        return dict(sorted(meses.items()))


# ---------------------------------------------------------------------------
# Lógica pura (sin base de datos)
# ---------------------------------------------------------------------------
def firma_de_items(items):
    """Multiconjunto de `(producto, cantidad)` como una tupla ordenada. Sin ítems: tupla vacía.

    Las cantidades se normalizan para que `Decimal('2')`, `Decimal('2.00')` y `Decimal('2E+0')` sean
    la misma. Una línea repetida cuenta dos veces: dos líneas de 1 no son una línea de 2.
    """
    return tuple(sorted((producto_id, Decimal(cantidad).normalize()) for producto_id, cantidad in items))


def _por_cliente(filas):
    ordenadas = sorted(filas, key=lambda fila: (fila.cliente_id, fila.momento, fila.id))
    cliente_actual, tanda = None, []
    for fila in ordenadas:
        if fila.cliente_id != cliente_actual and tanda:
            yield tanda
            tanda = []
        cliente_actual = fila.cliente_id
        tanda.append(fila)
    if tanda:
        yield tanda


def candidatos(filas):
    """Números de los pedidos que tienen, para el mismo cliente, otro a 60 s o menos.

    Es un filtro barato para no traer los ítems de todos los pedidos: contiene a todos los que pueden
    estar en un grupo, porque dos pedidos de la misma firma a 60 s o menos dejan, entre ellos, solo
    pedidos que también están a 60 s o menos del primero.
    """
    resultado = set()
    for tanda in _por_cliente(filas):
        for anterior, siguiente in zip(tanda, tanda[1:]):
            if siguiente.momento - anterior.momento <= VENTANA:
                resultado |= {anterior.id, siguiente.id}
    return resultado


def agrupar(filas, firmas):
    """Los grupos de duplicados. `firmas` es `{pedido: firma}` para los pedidos que importan.

    Un pedido sin firma en `firmas` no se considera. Devuelve los grupos ordenados por su fecha inicial.
    """
    por_clave = defaultdict(list)
    for fila in filas:
        if fila.id in firmas:
            por_clave[(fila.cliente_id, firmas[fila.id])].append(fila)

    grupos = []
    for (_, firma), pedidos in por_clave.items():
        pedidos.sort(key=lambda fila: (fila.momento, fila.id))
        cadena = [pedidos[0]]
        for fila in pedidos[1:]:
            if fila.momento - cadena[-1].momento <= VENTANA:
                cadena.append(fila)
            else:
                _cerrar(cadena, firma, grupos)
                cadena = [fila]
        _cerrar(cadena, firma, grupos)
    return sorted(grupos, key=lambda grupo: (grupo.momento_inicial, grupo.pedidos))


def _cerrar(cadena, firma, grupos):
    if len(cadena) < 2:
        return
    diferencias = [b.momento - a.momento for a, b in zip(cadena, cadena[1:])]
    primero = timezone.localtime(cadena[0].momento)
    grupos.append(Grupo(
        pedidos=tuple(fila.id for fila in cadena),
        momento_inicial=cadena[0].momento,
        diferencia_maxima=max(diferencias),
        sin_items=not firma,
        mismo_resumen=len({fila.resumen for fila in cadena}) == 1,
        mismo_valor=len({fila.valor_venta for fila in cadena}) == 1,
        mes=f'{primero.year:04d}-{primero.month:02d}',
    ))


# ---------------------------------------------------------------------------
# Lectura de la base (solo `SELECT`)
# ---------------------------------------------------------------------------
def buscar_duplicados():
    """Cuenta los pedidos duplicados históricos. Solo lee: dos consultas como máximo."""
    filas = [FilaPedido(*fila) for fila in Pedido.objects.order_by('cliente_id', 'fecha_solicitud', 'id')
             .values_list('id', 'cliente_id', 'fecha_solicitud', 'resumen_pedido', 'valor_venta')]

    de_interes = candidatos(filas)
    items = defaultdict(list)
    if de_interes:
        for pedido_id, producto_id, cantidad in (
                ItemPedido.objects.filter(pedido_id__in=de_interes)
                .values_list('pedido_id', 'producto_id', 'cantidad')):
            items[pedido_id].append((producto_id, cantidad))

    firmas = {pedido_id: firma_de_items(items.get(pedido_id, ())) for pedido_id in de_interes}
    return Resultado(pedidos_revisados=len(filas), grupos=tuple(agrupar(filas, firmas)))
