"""Datos de la pantalla «Estadísticas de la base de datos» y de la tarjeta del panel (iteración 06-04, bloque A).

Todo es de solo lectura (regla 5): no escribe en la base, en el disco ni en los eventos, y no llama a la
mantención diaria. Lo que muestra, y de dónde sale:

- **Último respaldo (P1, P3):** la fecha y hora del **nombre** (`respaldo_dd-mm-aaaa_HH-MM-SS.sql`) del
  respaldo reconocido, no vacío, más reciente. Nunca la fecha de modificación; `emergencia_` y los nombres
  que no son de respaldo no cuentan. Alerta si pasan más de `DIAS_ALERTA_RESPALDO` días. Una sola función
  (`ultimo_respaldo`) para la pantalla y para la tarjeta del panel.
- **Última mantención y días sin fila (P4):** de `HistorialBD`, en hora de Chile (RDA-026). La fila prueba que
  la mantención **empezó**, no que la purga y el respaldo terminaron bien.
- **Filas por tabla (P5):** las de la última fila de `HistorialBD`; no se cuentan en vivo.
- **Crecimiento mensual (P6):** el último registro de cada mes de Chile, agrupado en Python (regla 8.6).
  Toda `HistorialBD` sale de **una sola consulta**.
- **Disco (P7):** `disco.medir_disco(incluir_base=False)`, una vez, sin recalcular nada. El nivel solo vale en
  producción (la base fija es la de producción).

Las cifras de tamaño son **MiB** (`obtener_peso_real_bd` divide por 1024 × 1024).
"""
import os
from dataclasses import dataclass
from datetime import timedelta
from decimal import Decimal
from typing import NamedTuple

from django.conf import settings
from django.utils import timezone
from django.utils.formats import date_format
from django.utils.text import capfirst

from . import disco
from .disco import formatear_mib, formatear_numero
from .mantencion import hay_respaldo_desde
from .models import HistorialBD
from .utils import corte_vigente, inicio_del_dia, listar_respaldos, momento_del_respaldo

DIAS_ALERTA_RESPALDO = 16     # Más de estos días desde el último respaldo: alerta (P3).
DIAS_SIN_FILA = 30            # Ventana de «días sin fila» (P4), sin contar hoy.
MESES_EN_GRAFICO = 12         # Barras del gráfico mensual (P6).
DIAS_DE_HISTORIAL = 400       # Cuánto atrás se lee `HistorialBD`: cubre 12 meses y el cierre del anterior.

MESES = ('ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic')


# ---------------------------------------------------------------------------
# Último respaldo (P1, P3)
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class UltimoRespaldo:
    nombre: str
    momento: object        # fecha y hora del nombre (de Chile, sin zona)
    dias: int              # días de Chile desde esa fecha hasta hoy (nunca negativo)


def ultimo_respaldo(directorio=None, hoy=None):
    """El respaldo más reciente por la fecha de su **nombre**; `None` si no hay ninguno que cuente.

    Cuenta un archivo regular `respaldo_dd-mm-aaaa_HH-MM-SS.sql` con fecha real y más de 0 bytes. No cuentan
    los `emergencia_`, los vacíos ni los nombres que no son de respaldo. No mira la fecha de modificación y
    no abre ningún archivo.
    """
    if directorio is None:
        directorio = os.path.join(settings.BASE_DIR, 'backups')
    hoy = timezone.localdate() if hoy is None else hoy
    mejor = None
    for nombre, tamano in listar_respaldos(directorio):
        if tamano <= 0:
            continue
        momento = momento_del_respaldo(nombre)
        if momento is not None and (mejor is None or momento > mejor[0]):
            mejor = (momento, nombre)
    if mejor is None:
        return None
    momento, nombre = mejor
    return UltimoRespaldo(nombre=nombre, momento=momento, dias=max((hoy - momento.date()).days, 0))


def antiguedad(dias):
    if dias <= 0:
        return 'Hoy'
    if dias == 1:
        return 'Ayer'
    return f'Hace {formatear_numero(dias)} días'


def titular(dias, momento):
    """La cifra grande de respaldo y mantención (15-07): con la hora solo si fue hoy o ayer."""
    return f'{antiguedad(dias)}, {momento:%H:%M}' if dias <= 1 else antiguedad(dias)


def _fecha(valor):
    return f'{valor:%d-%m-%Y}'


def _fecha_hora(valor):
    return f'{valor:%d-%m-%Y %H:%M}'


def datos_del_respaldo(hoy):
    ultimo = ultimo_respaldo(hoy=hoy)
    corte = corte_vigente(hoy)
    return {
        'hay': ultimo is not None,
        'fecha_texto': _fecha_hora(ultimo.momento) if ultimo else '',
        'antiguedad_texto': antiguedad(ultimo.dias) if ultimo else '',
        'titular_texto': titular(ultimo.dias, ultimo.momento) if ultimo else '',
        'dias': ultimo.dias if ultimo else None,
        'alerta': ultimo is None or ultimo.dias > DIAS_ALERTA_RESPALDO,
        'dias_de_alerta': DIAS_ALERTA_RESPALDO,
        'corte_texto': _fecha(corte),
        'corte_con_respaldo': hay_respaldo_desde(corte),
    }


# ---------------------------------------------------------------------------
# HistorialBD: una sola consulta y funciones puras sobre sus filas
# ---------------------------------------------------------------------------
class Registro(NamedTuple):
    momento: object        # con zona horaria, en hora de Chile
    tamano: Decimal        # MiB
    pedidos: int
    clientes: int
    cotizaciones: int
    productos: int


def leer_historial(hoy):
    """Las filas de `HistorialBD` de los últimos `DIAS_DE_HISTORIAL` días, de la más antigua a la más reciente.

    Es **la única consulta** de la pantalla: el rango es de instantes (`__gte`), sin `__date` ni funciones de
    truncado (regla 8.6), y la agrupación por día y por mes se hace en Python con la hora de Chile.
    """
    desde = inicio_del_dia(hoy - timedelta(days=DIAS_DE_HISTORIAL))
    filas = (HistorialBD.objects.filter(fecha_registro__gte=desde).order_by('fecha_registro', 'id')
             .values_list('fecha_registro', 'tamano_mb', 'total_pedidos', 'total_clientes',
                          'total_cotizaciones', 'total_productos'))
    return [Registro(timezone.localtime(momento), Decimal(tamano), pedidos, clientes, cotizaciones, productos)
            for momento, tamano, pedidos, clientes, cotizaciones, productos in filas]


def dias_sin_fila(registros, hoy, ventana=DIAS_SIN_FILA):
    """`(sin_fila, considerados)`: de los `ventana` días anteriores a hoy, cuántos no tienen fila.

    No cuenta hoy ni los días anteriores a la primera fila (no existía historia). Un día de Chile sin fila
    significa que nadie abrió el panel ese día (RDA-026): no es un fallo.
    """
    if not registros:
        return 0, 0
    con_fila = {registro.momento.date() for registro in registros}
    primero = max(hoy - timedelta(days=ventana), min(con_fila))
    ultimo = hoy - timedelta(days=1)
    dias = [primero + timedelta(days=n) for n in range((ultimo - primero).days + 1)]
    return sum(1 for dia in dias if dia not in con_fila), len(dias)


def _mes(registro):
    return registro.momento.year, registro.momento.month


def cierres_mensuales(registros):
    """El último registro de cada mes de Chile, del más antiguo al más reciente."""
    ultimos = {}
    for registro in registros:                      # ya vienen ordenados por fecha
        ultimos[_mes(registro)] = registro
    return [ultimos[clave] for clave in sorted(ultimos)]


def cierre_del_mes_anterior(registros):
    """El último registro del mes calendario anterior al de la última fila; `None` si ese mes no tiene filas."""
    if not registros:
        return None
    anio, mes = _mes(registros[-1])
    anterior = (anio - 1, 12) if mes == 1 else (anio, mes - 1)
    candidatos = [registro for registro in registros if _mes(registro) == anterior]
    return candidatos[-1] if candidatos else None


@dataclass(frozen=True)
class Crecimiento:
    diferencia: Decimal
    porcentaje: Decimal


def crecimiento_del_mes(registros):
    """Tamaño actual menos el cierre del mes anterior, en MiB y en %. `None` sin mes anterior o con base 0."""
    anterior = cierre_del_mes_anterior(registros)
    if anterior is None or anterior.tamano <= 0:
        return None
    diferencia = registros[-1].tamano - anterior.tamano
    return Crecimiento(diferencia=diferencia, porcentaje=diferencia / anterior.tamano * 100)


def con_signo(valor, decimales):
    texto = formatear_numero(abs(float(valor)), decimales)
    if float(valor) > 0:
        return f'+{texto}'
    if float(valor) < 0:
        return f'-{texto}'
    return texto


def frase_de_mantencion(sin_fila, considerados):
    """Los días sin visitas en palabras simples (15-07), para la tercera pregunta."""
    if considerados == 0:
        return 'Es el primer día con registro de mantención.'
    if sin_fila == 0:
        if considerados == 1:
            return 'Ayer la mantención corrió.'
        return f'La mantención corrió cada uno de los últimos {considerados} días.'
    return (f'En {sin_fila} de los últimos {considerados} días nadie abrió el panel, y por eso no corrió. '
            'No es una falla.')


def datos_de_mantencion(registros, hoy):
    if not registros:
        return {'hay': False}
    ultimo = registros[-1]
    sin_fila, considerados = dias_sin_fila(registros, hoy)
    dias = (hoy - ultimo.momento.date()).days
    return {
        'hay': True,
        'fecha_texto': _fecha_hora(ultimo.momento),
        'antiguedad_texto': antiguedad(dias),
        'titular_texto': titular(dias, ultimo.momento),
        'resumen_texto': frase_de_mantencion(sin_fila, considerados),
        'sin_fila': sin_fila,
        'considerados': considerados,
    }


def datos_de_tamano(registros):
    if not registros:
        return {'hay': False}
    crecimiento = crecimiento_del_mes(registros)
    datos = {'hay': True, 'tamano_texto': f'{formatear_numero(float(registros[-1].tamano), 2)} MiB',
             'crecimiento': None}
    if crecimiento is not None:
        datos['crecimiento'] = {
            'diferencia_texto': f'{con_signo(crecimiento.diferencia, 2)} MiB',
            'porcentaje_texto': f'{con_signo(crecimiento.porcentaje, 1)} %',
            'sube': crecimiento.diferencia > 0,
            'baja': crecimiento.diferencia < 0,
        }
    return datos


def datos_de_tablas(registros):
    if not registros:
        return {'hay': False}
    ultimo = registros[-1]
    anterior = cierre_del_mes_anterior(registros)
    filas = []
    for titulo, campo in (('Pedidos', 'pedidos'), ('Clientes', 'clientes'),
                          ('Cotizaciones', 'cotizaciones'), ('Productos', 'productos')):
        valor = getattr(ultimo, campo)
        cambio = None if anterior is None else valor - getattr(anterior, campo)
        filas.append({'titulo': titulo, 'valor_texto': formatear_numero(valor),
                      'cambio_texto': 'Sin datos' if cambio is None else con_signo(cambio, 0)})
    return {'hay': True, 'fecha_texto': _fecha(ultimo.momento), 'filas': filas}


# ---------------------------------------------------------------------------
# Gráfico mensual: barras SVG calculadas en el servidor (sin librerías)
# ---------------------------------------------------------------------------
# Lo horizontal va en porcentaje del ancho y lo vertical en píxeles (15-07): así el texto del gráfico mide
# 12 px en cualquier pantalla. No hay eje: cada barra lleva su valor encima.
ALTO = 228                    # Alto del dibujo.
Y_BASE = 186                  # Donde se apoyan las barras.
ALTO_DE_BARRA = 166           # La barra del mes más grande; sobre ella queda el espacio de su valor.
ANCHO_MAXIMO_DE_BARRA = 7.0   # En porcentaje: con pocos meses las barras no se ensanchan.


def datos_del_grafico(registros, hoy):
    cierres = cierres_mensuales(registros)[-MESES_EN_GRAFICO:]
    if not cierres:
        return {'hay': False}
    tope = max(float(cierre.tamano) for cierre in cierres)
    tope = tope if tope > 0 else 1.0
    espacio = 100 / len(cierres)
    ancho_barra = min(espacio * 0.72, ANCHO_MAXIMO_DE_BARRA)

    meses, barras = [], []
    anterior = None
    for indice, cierre in enumerate(cierres):
        anio, mes = _mes(cierre)
        parcial = (anio, mes) == (hoy.year, hoy.month)
        valor = float(cierre.tamano)
        alto = valor / tope * ALTO_DE_BARRA
        centro = espacio * (indice + 0.5)
        etiqueta = f'{MESES[mes - 1]} {anio}'
        cambio = '' if anterior is None else con_signo(cierre.tamano - anterior.tamano, 2)
        meses.append({'clave': f'{anio:04d}-{mes:02d}', 'etiqueta': etiqueta,
                      'tamano_texto': formatear_numero(valor, 2), 'cambio_texto': cambio or '—',
                      'parcial': parcial})
        barras.append({
            'clave': f'{anio:04d}-{mes:02d}', 'x': round(centro - ancho_barra / 2, 2),
            'y': round(Y_BASE - alto, 2), 'ancho': round(ancho_barra, 2), 'alto': round(alto, 2),
            'centro': round(centro, 2), 'mes': MESES[mes - 1],
            'anio': f'{anio % 100:02d}' if (indice == 0 or mes == 1) else '',
            'descripcion': f'{etiqueta}: {formatear_numero(valor, 2)} MiB' + (' (parcial)' if parcial else ''),
            'valor_texto': formatear_numero(valor, 2), 'y_valor': round(Y_BASE - alto - 6, 2),
            'parcial': parcial,
        })
        anterior = cierre

    return {
        'hay': True, 'meses': meses, 'barras': barras,
        'alto': ALTO, 'y_base': Y_BASE, 'y_texto_mes': Y_BASE + 18, 'y_texto_anio': Y_BASE + 34,
        'mes_en_curso': capfirst(date_format(hoy, 'F')) if barras[-1]['parcial'] else '',
        'resumen': (f'Tamaño de la base por mes, en MiB: de {meses[0]["etiqueta"]} a {meses[-1]["etiqueta"]}; '
                    f'el último es {meses[-1]["tamano_texto"]} MiB.'),
    }


# ---------------------------------------------------------------------------
# Disco (P7)
# ---------------------------------------------------------------------------
NIVELES = {
    'normal': {'texto': 'Normal', 'icono': 'check-circle-outline',
               'insignia': 'bg-normal-fondo text-normal', 'relleno': 'fill-normal'},
    'amarillo': {'texto': 'Atención', 'icono': 'warning-outline',
                 'insignia': 'bg-urgente-fondo text-urgente', 'relleno': 'fill-urgente'},
    'rojo': {'texto': 'Crítico', 'icono': 'error-outline',
             'insignia': 'bg-critico-fondo text-critico', 'relleno': 'fill-critico'},
}


def datos_del_disco():
    """Llama una vez a `disco.medir_disco(incluir_base=False)` y prepara lo que muestra la pantalla."""
    medicion = disco.medir_disco(incluir_base=False)
    nivel = NIVELES.get(medicion.nivel)
    porcentaje = medicion.porcentaje
    ancho = 0.0 if porcentaje is None else max(0.0, min(float(porcentaje), 100.0))
    texto_porcentaje = '' if porcentaje is None else f'{formatear_numero(porcentaje, 1)} %'
    etiqueta = (f'Uso estimado del disco: {texto_porcentaje} de {formatear_mib(medicion.cuota)}'
                if porcentaje is not None else 'Uso del disco: sin estimación (falta la base fija)')
    return {
        'completa': medicion.completa,
        'sin_base_fija': medicion.base_fija is None,
        'nivel': medicion.nivel,
        'nivel_texto': nivel['texto'] if nivel else '',
        'icono': nivel['icono'] if nivel else '',
        'insignia': nivel['insignia'] if nivel else '',
        'relleno': nivel['relleno'] if nivel else 'fill-control',
        'porcentaje_texto': texto_porcentaje,
        'ancho': round(ancho, 2),
        'etiqueta': etiqueta,
        'usado_texto': '' if medicion.usado is None else formatear_mib(medicion.usado),
        'cuota_texto': formatear_mib(medicion.cuota),
        'respaldos_texto': formatear_mib(medicion.backups.bytes),
        'imagenes_texto': formatear_mib(medicion.media.bytes),
        'referencias_texto': formatear_mib(medicion.referencias.bytes),
        'medido_texto': formatear_mib(medicion.total_medido),
        'medido_porcentaje_texto': f'{formatear_numero(medicion.porcentaje_medido, 1)} %',
        'base_fija_texto': '' if medicion.base_fija is None else formatear_mib(medicion.base_fija),
        'segundos_texto': f'{formatear_numero(medicion.segundos, 3)} s',
        'umbral_amarillo': disco.UMBRAL_AMARILLO,
        'umbral_rojo': disco.UMBRAL_ROJO,
        'en_desarrollo': bool(settings.DEBUG),
    }


# ---------------------------------------------------------------------------
# Veredicto (15-07): sale de los datos ya calculados, sin consultar ni medir
# ---------------------------------------------------------------------------
def datos_del_veredicto(respaldo, uso_del_disco, mantencion):
    """`{'nivel', 'titulo', 'frase'}`: se evalúa de arriba abajo y gana lo primero que se cumple.

    Recibe lo que devuelven `datos_del_respaldo`, `datos_del_disco` y `datos_de_mantencion`. El nivel usa
    los valores de `disco` (`rojo`, `amarillo`, `normal`). Un día sin mantención no cambia el resultado:
    significa que nadie abrió el panel (RDA-026).
    """
    def veredicto(nivel, titulo, frase):
        return {'nivel': nivel, 'titulo': titulo, 'frase': frase}

    if respaldo['alerta']:      # sin respaldo reconocido, o más de `DIAS_ALERTA_RESPALDO` días
        return veredicto(disco.ROJO, 'Hay que respaldar', 'No hay un respaldo reciente. Genera uno ahora.')
    if uso_del_disco['nivel'] == disco.ROJO:
        return veredicto(disco.ROJO, 'Queda poco espacio',
                         'El disco está en nivel crítico. Revisa el detalle antes de subir más archivos.')
    if uso_del_disco['nivel'] == disco.AMARILLO:
        return veredicto(disco.AMARILLO, 'Conviene revisar el espacio',
                         'El disco va pasando el nivel de atención. Todavía no es urgente.')
    if not uso_del_disco['completa'] or uso_del_disco['sin_base_fija'] or not mantencion['hay']:
        return veredicto(disco.AMARILLO, 'Falta información', 'No se pudo medir todo. Revisa el detalle.')
    return veredicto(disco.NORMAL, 'Todo en orden',
                     f'Queda espacio de sobra, el último respaldo es de {antiguedad(respaldo["dias"]).lower()} '
                     'y la mantención diaria está corriendo.')


# ---------------------------------------------------------------------------
# Todo junto
# ---------------------------------------------------------------------------
def contexto_estadisticas(hoy=None):
    """El contexto de `estadisticas_bd.html`: una sola consulta a la base y una sola medición del disco."""
    hoy = timezone.localdate() if hoy is None else hoy
    registros = leer_historial(hoy)
    respaldo = datos_del_respaldo(hoy)
    mantencion = datos_de_mantencion(registros, hoy)
    uso_del_disco = datos_del_disco()
    return {
        'veredicto': datos_del_veredicto(respaldo, uso_del_disco, mantencion),
        'respaldo': respaldo,
        'mantencion': mantencion,
        'tamano': datos_de_tamano(registros),
        'tablas': datos_de_tablas(registros),
        'grafico': datos_del_grafico(registros, hoy),
        'disco': uso_del_disco,
    }
