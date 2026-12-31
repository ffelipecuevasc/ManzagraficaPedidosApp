"""Ayudas para las pruebas de flujos (iteración 02-03).

- `items_json`: arma el campo oculto `items_json` que envía el JavaScript de los formularios.
- `cambiar_estado` y `duplicar`: concentran el método HTTP de esas rutas (POST desde la 04-01).
  `duplicar` envía además la fecha de entrega que exige la 14-02 (`datos_reabrir`).
- `valor_que_envia_un_input_date`, `campos_input` y `valor_pintado`: emulan el navegador en las
  pruebas de fechas (14-05): lo que se pinta en un `<input>` y lo que de verdad se envía.
- `congelar_hora`: fija `timezone.now()` donde lo buscan las vistas (decisión D3 de la 02-02).
  Es la única definición: `test_dinero.py` la importa desde aquí (tarea 0 de la 02-04).
- `cerrar_respuesta`: cierra un `FileResponse` sin romper la transacción de la prueba (02-05).
- `estado_pago_esperado`: oráculo de `estado_pago` para las regresiones R10 a R12 (02-04).
- `ruta_del_detalle`: la dirección del detalle de un pedido, por su nombre (07-04, S3): así un cambio de
  la ruta no obliga a editar las pruebas. El literal `pedidos/<n>/` lo fija solo `test_rutas.py`.
"""
import json
import re
from datetime import date
from html.parser import HTMLParser
from unittest import mock

from django.core.signals import request_finished
from django.db import close_old_connections
from django.urls import reverse

from .factorias import momento_chile

# Mediodía de Chile, lejos de los bordes de día y de mes en UTC (AUD-02-003, 02-04).
MEDIODIA = momento_chile(2026, 10, 15)


def items_json(*items):
    """`items` son tuplas (producto, cantidad, precio_unitario), como las envía el navegador."""
    return json.dumps([
        {'producto_id': str(producto.pk), 'cantidad': str(cantidad), 'precio_unitario': precio}
        for producto, cantidad, precio in items
    ])


def cambiar_estado(client, pedido, estado):
    # Solo POST desde la 04-01 (AUD-02-006); antes escribía con GET.
    return client.post(f'/pedido/{pedido.pk}/cambiar/{estado}/')


def datos_reabrir():
    """Fecha de entrega válida para Reabrir Pedido: mañana en hora de Chile (14-02, D4)."""
    from datetime import timedelta

    from django.utils import timezone
    return {'fecha_entrega': (timezone.localdate() + timedelta(days=1)).isoformat()}


def duplicar(client, pedido):
    # Solo escribe por POST (04-01, AUD-02-006). Desde la 14-02 (D4) el POST exige la fecha de entrega.
    return client.post(f'/pedido/duplicar/{pedido.pk}/', datos_reabrir())


def valor_que_envia_un_input_date(valor):
    """Lo que envía el navegador por un `<input type="date">` que se pintó con `valor` (14-05).

    Regla del estándar HTML: si el valor no es una fecha `aaaa-mm-dd` válida, el navegador lo
    descarta, deja el campo vacío y envía una cadena vacía (el aviso de consola dice «does not
    conform to the required format, "yyyy-MM-dd"»). Con ella las pruebas emulan el navegador.
    """
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', valor or ''):
        return ''
    try:
        date.fromisoformat(valor)
    except ValueError:
        return ''
    return valor


class _BuscadorDeCampos(HTMLParser):
    """Junta los atributos de cada `<input>` de una página."""

    def __init__(self):
        super().__init__()
        self.campos = []

    def handle_starttag(self, tag, attrs):
        if tag == 'input':
            self.campos.append(dict(attrs))


def campos_input(html):
    """Lista de diccionarios con los atributos de cada `<input>` del HTML (14-05)."""
    buscador = _BuscadorDeCampos()
    buscador.feed(html)
    return buscador.campos


def valor_pintado(html, nombre):
    """El `value` del `<input name="nombre">` que pinta la página; `''` si no lo trae (14-05)."""
    coincidencias = [campo for campo in campos_input(html) if campo.get('name') == nombre]
    if len(coincidencias) != 1:
        raise AssertionError(f'Se esperaba un campo «{nombre}» y hay {len(coincidencias)}.')
    return coincidencias[0].get('value') or ''


class _LectorDeAvisos(HTMLParser):
    """El texto visible de cada caja `role="alert"`."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.avisos, self._profundidad = [], 0

    def handle_starttag(self, tag, attrs):
        if self._profundidad:
            self._profundidad += tag == 'div'
        elif tag == 'div' and dict(attrs).get('role') == 'alert':
            self._profundidad = 1
            self.avisos.append([])

    def handle_endtag(self, tag):
        if tag == 'div' and self._profundidad:
            self._profundidad -= 1

    def handle_data(self, data):
        if self._profundidad:
            self.avisos[-1].append(data)


def texto_de_los_avisos(html):
    """Lo que se lee en cada caja `role="alert"`, con los espacios colapsados."""
    lector = _LectorDeAvisos()
    lector.feed(html)
    return [' '.join(' '.join(trozos).split()) for trozos in lector.avisos]


def assertAviso(caso, respuesta, texto):
    """La página responde 200 y uno de sus avisos dice `texto` completo (15-02: puede ir en título y detalle)."""
    caso.assertEqual(respuesta.status_code, 200)
    avisos = texto_de_los_avisos(respuesta.content.decode())
    caso.assertTrue(any(texto in aviso for aviso in avisos), f'ningún aviso dice «{texto}»: {avisos}')


def congelar_hora(momento=MEDIODIA):
    """Las vistas usan `timezone.now()` del módulo: se parcha `django.utils.timezone.now`.

    No alcanza a los `default=timezone.now` de los modelos (quedan ligados a la función
    original al cargar la clase): esas fechas se pasan explícitas o se acotan con el reloj.
    """
    return mock.patch('django.utils.timezone.now', return_value=momento)


def ruta_del_detalle(pk):
    """La dirección del detalle del pedido `pk`, resuelta por el nombre de la ruta (07-04, S3)."""
    return reverse('detalle_pedido', args=[pk])


def estado_pago_esperado(pedido):
    """Oráculo de `estado_pago` (02-04, tarea 2), con la regla de
    `scripts/diagnostico/linea_base.sql`: `PAGADO` si el saldo es menor o igual a 0;
    `PARCIAL` si hay pagos; `PENDIENTE` si no. Suma los pagos en Python, sin usar las
    propiedades del modelo ni la función de la vista.
    """
    pagado = sum(pago.monto for pago in pedido.pagos.all())
    if pedido.valor_venta - pagado <= 0:
        return 'PAGADO'
    if pagado > 0:
        return 'PARCIAL'
    return 'PENDIENTE'


def cerrar_respuesta(respuesta):
    """Cierra la respuesta (y el archivo de un `FileResponse`) sin cerrar la conexión.

    `respuesta.close()` emite `request_finished`, que llama a `close_old_connections`: dentro
    de la transacción de `TestCase` eso deja la conexión marcada para revertir y la siguiente
    consulta falla. El cliente de pruebas de Django desconecta la misma señal en cada petición.
    """
    request_finished.disconnect(close_old_connections)
    try:
        respuesta.close()
    finally:
        request_finished.connect(close_old_connections)


# Textos aprobados por el desarrollador el 2026-11-04 (03-04). Se escriben literales a propósito:
# si el texto de la aplicación cambia, las pruebas lo notan.
TEXTO_ITEM_FALLIDO = ('No pudimos guardar el detalle de productos. Lo que escribiste sigue en pantalla: '
                      'revísalo y vuelve a guardar. Si el problema sigue, avisa en qué pantalla estabas y a qué hora.')
TEXTO_DEMASIADOS_DECIMALES = (  # 14-08, D2: se completa con `.format(producto=...)`.
    'No se guardó: hay una cantidad con más de dos decimales. Revisa «{producto}»: quítalo de la lista, '
    'agrégalo de nuevo con dos decimales como máximo (por ejemplo, 1,25) y vuelve a guardar. Lo demás que '
    'escribiste sigue en pantalla.')
TEXTO_FORMULARIO_VENCIDO = 'Este formulario venció y no se guardó. Revisa los datos y vuelve a guardar.'
TEXTO_IMAGEN = 'Vuelve a elegir la imagen de referencia: el navegador no la conserva.'
TEXTO_PAGINA_500 = 'Si el problema sigue, avísale al administrador y cuéntale en qué pantalla estabas y a qué hora.'


# Volcado mínimo que cumple la estructura de D2 de la 04-04: cabecera, las dos tablas propias
# y la línea de cierre. No trae datos.
VOLCADO_VALIDO = (
    b'-- MySQL dump 10.13  Distrib 8.0.46, for Linux (x86_64)\n'
    b'--\n-- Host: 127.0.0.1    Database: base_de_prueba\n\n'
    b'/*!40101 SET NAMES utf8mb4 */;\n'
    b'DROP TABLE IF EXISTS `django_migrations`;\n'
    b'CREATE TABLE `django_migrations` (\n  `id` bigint NOT NULL AUTO_INCREMENT\n);\n'
    b'DROP TABLE IF EXISTS `pedidos_pedido`;\n'
    b'CREATE TABLE `pedidos_pedido` (\n  `id` bigint NOT NULL AUTO_INCREMENT\n);\n'
    b'\n-- Dump completed on 2026-11-19 14:13:28\n'
)


def volcado_subido(nombre='ficticio.sql', contenido=VOLCADO_VALIDO):
    """Archivo subido para `restaurar_bd`; por defecto, un volcado válido (04-04, D2)."""
    from django.core.files.uploadedfile import SimpleUploadedFile
    return SimpleUploadedFile(nombre, contenido)


def datos_restaurar(archivo=None, confirmacion='RESTAURAR'):
    """POST de `restaurar_bd` con el archivo y la confirmación escrita (04-04, D3)."""
    return {'archivo_sql': archivo if archivo is not None else volcado_subido(),
            'confirmacion': confirmacion}


def respaldo_de_emergencia(carpeta, contenido=VOLCADO_VALIDO):
    """`side_effect` para reemplazar `generar_respaldo_mysql`: escribe un respaldo `emergencia_`
    con ese contenido en `<carpeta>/backups/` y devuelve su ruta, como la función real."""
    import os

    def generar(*args, **kwargs):
        destino = os.path.join(carpeta, 'backups')
        os.makedirs(destino, exist_ok=True)
        ruta = os.path.join(destino, 'emergencia_01-01-2026_00-00-00.sql')
        with open(ruta, 'wb') as archivo:
            archivo.write(contenido)
        return ruta
    return generar


def token_de(respuesta):
    """Token de envío único de un formulario (03-04): el campo oculto `token_envio`, o '' si no hay."""
    coincidencia = re.search(r'name="token_envio" value="([^"]+)"', respuesta.content.decode())
    return coincidencia.group(1) if coincidencia else ''


# Rutas de creación que exigen el token de envío único (03-04, decisión 7-A).
RUTAS_CON_TOKEN = ('/pedidos/nuevo/', '/cotizaciones/nueva/', '/pagos/ingresar/')


def con_token(client, ruta, datos):
    """Devuelve `datos` con el token que el navegador recibiría al abrir el formulario.

    Solo para las rutas de creación; si `datos` ya trae `token_envio`, no lo toca. Las pruebas del
    contrato del token no lo usan: arman el envío a mano.
    """
    if not ruta.startswith(RUTAS_CON_TOKEN) or 'token_envio' in datos:
        return datos
    return {**datos, 'token_envio': token_de(client.get(ruta))}
