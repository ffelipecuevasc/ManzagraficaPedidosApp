"""Pantalla «Estadísticas de la base de datos» y tarjeta del panel (iteración 06-04, bloque A; P1 a P7, P14 y P16).

Lo que fijan estas pruebas, escritas antes del código:

- «Último respaldo» sale de **una sola función** por la fecha del **nombre** (`respaldo_dd-mm-aaaa_HH-MM-SS.sql`),
  no vacío, sin `emergencia_`; nunca por la fecha de modificación. Alerta sobre 16 días y línea del corte vigente.
- «Última mantención» y días sin fila salen de `HistorialBD` (hora de Chile), no de los logs.
- Las filas por tabla son las de la última fila de `HistorialBD`; el crecimiento es mensual y en MiB.
- El disco usa `disco.medir_disco(incluir_base=False)`, una sola vez, sin recalcular nada.
- GET no escribe, la vista no llama a la mantención y las consultas propias de la pantalla son 1.

Datos ficticios: las pruebas crean sus propios usuarios y una carpeta temporal como `BASE_DIR`; nunca se
abre un `backups/` real.
"""
import os
import re
import tempfile
from datetime import timedelta
from unittest import mock

from django.db import connection
from django.test import SimpleTestCase, TestCase, override_settings
from django.test.utils import CaptureQueriesContext

from pedidos import disco
from pedidos.models import HistorialBD, Pedido, RegistroEvento
from pedidos.utils import clasificar_respaldos

from . import ayudas, factorias

RUTA = '/base_datos/estadisticas_bd/'
HOY = factorias.momento_chile(2026, 12, 6, 12)      # domingo 6 de diciembre de 2026, mediodía de Chile


def nombre(dia, mes, anio, hora='10-00-00', prefijo='respaldo'):
    return f'{prefijo}_{dia:02d}-{mes:02d}-{anio}_{hora}.sql'


def seccion(html, identificador):
    """El HTML de `<section id="identificador">…</section>`; falla si la pantalla no la tiene."""
    coincidencia = re.search(rf'<section id="{identificador}".*?</section>', html, re.DOTALL)
    if coincidencia is None:
        raise AssertionError(f'La pantalla no tiene la sección «{identificador}».')
    return coincidencia.group(0)


class PantallaBase(TestCase):
    def setUp(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.raiz = carpeta.name
        ajuste = override_settings(BASE_DIR=self.raiz)
        ajuste.enable()
        self.addCleanup(ajuste.disable)
        os.makedirs(os.path.join(self.raiz, 'backups'))
        self.admin = factorias.crear_superusuario()
        self.client.force_login(self.admin)

    def respaldo(self, archivo, tamano=10, modificado=None):
        ruta = os.path.join(self.raiz, 'backups', archivo)
        with open(ruta, 'wb') as f:
            f.write(b'x' * tamano)
        if modificado is not None:
            sello = modificado.timestamp()
            os.utime(ruta, (sello, sello))
        return ruta

    def fila(self, momento, tamano='2.00', pedidos=0, clientes=0, cotizaciones=0, productos=0):
        """Una fila de `HistorialBD` con su fecha (se fija después: `fecha_registro` es `auto_now_add`)."""
        fila = HistorialBD.objects.create(tamano_mb=tamano, total_pedidos=pedidos, total_clientes=clientes,
                                          total_cotizaciones=cotizaciones, total_productos=productos)
        HistorialBD.objects.filter(pk=fila.pk).update(fecha_registro=momento)
        return fila

    def abrir(self, hoy=HOY, ruta=RUTA, **extra):
        with ayudas.congelar_hora(hoy):
            return self.client.get(ruta, **extra)

    def html(self, hoy=HOY):
        respuesta = self.abrir(hoy)
        self.assertEqual(respuesta.status_code, 200)
        return respuesta.content.decode()

    def foto(self):
        resultado = {}
        for carpeta, _, archivos in os.walk(self.raiz):
            for archivo in archivos:
                ruta = os.path.join(carpeta, archivo)
                estado = os.stat(ruta)
                resultado[ruta] = (estado.st_size, estado.st_mtime_ns)
        return resultado


def medicion(**cambios):
    """Una `MedicionDisco` fija para no depender del disco real (se reemplaza `disco.medir_disco`)."""
    valores = dict(
        backups=disco.UsoCarpeta(8_170_235, 6), media=disco.UsoCarpeta(2_741_807, 10),
        referencias=disco.UsoCarpeta(728_847, 2),
        reparto=clasificar_respaldos([], HOY.date()),
        total_medido=10_912_042, cuota=disco.CUOTA_BYTES, porcentaje_medido=2.0,
        base_fija=205_172_438, usado=216_084_480, porcentaje=40.2, nivel='normal',
        completa=True, segundos=0.012, peso_base_mib=None, hoy=HOY.date(),
    )
    valores.update(cambios)
    return disco.MedicionDisco(**valores)


# ---------------------------------------------------------------------------
# A1 y A2 · El último respaldo: por el nombre, no vacío, sin emergencia
# ---------------------------------------------------------------------------
class UltimoRespaldoTests(PantallaBase):
    def test_a1_el_ultimo_respaldo_es_el_del_nombre_y_no_el_de_modificacion(self):
        # El del 01-12 se «tocó» después (por ejemplo, copiado desde Files): por modificación sería el último.
        self.respaldo(nombre(1, 12, 2026), modificado=factorias.momento_chile(2026, 12, 6, 11))
        self.respaldo(nombre(4, 12, 2026), modificado=factorias.momento_chile(2026, 12, 4, 10))
        html = self.html()
        self.assertIn('04-12-2026 10:00', seccion(html, 'respaldo'))
        self.assertNotIn('06-12-2026 11:00', html)
        self.assertNotIn('01-12-2026 10:00', seccion(html, 'respaldo'))

    def test_a1_bis_el_panel_usa_el_mismo_ultimo_respaldo(self):
        self.respaldo(nombre(1, 12, 2026), modificado=factorias.momento_chile(2026, 12, 6, 11))
        self.respaldo(nombre(4, 12, 2026), modificado=factorias.momento_chile(2026, 12, 4, 10))
        self.fila(HOY - timedelta(hours=1))            # hay fila de hoy: el panel no ejecuta la mantención
        respuesta = self.abrir(ruta='/')
        self.assertEqual(respuesta.status_code, 200)
        fecha = respuesta.context['ultimo_respaldo_fecha']
        self.assertEqual((fecha.year, fecha.month, fecha.day, fecha.hour, fecha.minute), (2026, 12, 4, 10, 0))

    def test_a2_lo_que_no_cuenta(self):
        self.respaldo(nombre(1, 12, 2026))                                       # el único que cuenta
        self.respaldo(nombre(5, 12, 2026, prefijo='emergencia'))                 # más nuevo, pero de emergencia
        self.respaldo(nombre(5, 12, 2026, hora='12-00-00'), tamano=0)            # vacío
        self.respaldo('medicion_05-12-2026_09-00-00.sql')                        # nombre que no es de respaldo
        self.respaldo('notas.sql')
        html = self.html()
        self.assertIn('01-12-2026 10:00', seccion(html, 'respaldo'))
        self.assertNotIn('05-12-2026', seccion(html, 'respaldo'))

    def test_a2_bis_sin_respaldos_reconocidos(self):
        self.respaldo(nombre(5, 12, 2026), tamano=0)                             # un vacío no es un respaldo
        self.respaldo(nombre(5, 12, 2026, prefijo='emergencia'))
        html = self.html()
        self.assertIn('Sin respaldos reconocidos', seccion(html, 'respaldo'))
        self.assertNotIn('Copia de seguridad exitosa', html)

    def test_a2_ter_la_pantalla_ya_no_promete_que_el_respaldo_sirve(self):
        self.respaldo(nombre(5, 12, 2026))
        html = self.html()
        self.assertNotIn('exitosa', html)
        self.assertIn('Último respaldo reconocido', seccion(html, 'respaldo'))


# ---------------------------------------------------------------------------
# A3 y A4 · La alerta de 16 días y el corte vigente
# ---------------------------------------------------------------------------
class AlertaDeRespaldoTests(PantallaBase):
    def vaciar(self):
        for existente in os.listdir(os.path.join(self.raiz, 'backups')):
            os.remove(os.path.join(self.raiz, 'backups', existente))

    def alerta(self, hoy, archivo):
        """¿Alerta la pantalla con **un solo** respaldo, el de ese nombre?"""
        self.vaciar()
        self.respaldo(archivo)
        with ayudas.congelar_hora(hoy):
            # La sesión se abre con el reloj congelado: si no, vence cuando `hoy` es dos semanas posterior.
            self.client.force_login(self.admin)
        return 'Pasaron más de 16 días sin respaldo' in seccion(self.html(hoy), 'respaldo')

    def test_a3_16_dias_no_alerta_y_17_si(self):
        self.assertFalse(self.alerta(HOY, nombre(20, 11, 2026)))          # 16 días
        self.assertTrue(self.alerta(HOY, nombre(19, 11, 2026)))           # 17 días
        # El más reciente manda: con uno de hoy, el viejo ya no importa.
        self.respaldo(nombre(6, 12, 2026, hora='08-00-00'))
        self.assertNotIn('Pasaron más de 16 días', seccion(self.html(), 'respaldo'))

    def test_a3_bis_cambio_de_mes_y_de_ano(self):
        casos = [
            ('mes', factorias.momento_chile(2026, 3, 2, 12), nombre(14, 2, 2026), False),    # 16 días
            ('mes', factorias.momento_chile(2026, 3, 2, 12), nombre(13, 2, 2026), True),     # 17 días
            ('año', factorias.momento_chile(2027, 1, 10, 12), nombre(25, 12, 2026), False),
            ('año', factorias.momento_chile(2027, 1, 10, 12), nombre(24, 12, 2026), True),
        ]
        for etiqueta, hoy, archivo, esperado in casos:
            with self.subTest(cambio=etiqueta, archivo=archivo):
                self.assertEqual(self.alerta(hoy, archivo), esperado)

    def test_a3_ter_a_las_22_de_chile_del_dia_31_se_usa_el_dia_de_chile(self):
        # 2026-12-31 22:00 en Chile son las 01:00 UTC del 2027-01-01: con el día de UTC serían 17 días.
        hoy = factorias.momento_chile(2026, 12, 31, 22)
        self.assertFalse(self.alerta(hoy, nombre(15, 12, 2026)))

    def test_a3_quater_sin_respaldos_tambien_alerta(self):
        self.assertIn('Sin respaldos reconocidos', seccion(self.html(), 'respaldo'))

    def test_a4_corte_vigente_con_y_sin_respaldo(self):
        # hoy = 06-12: el corte vigente es el 01-12. Misma lógica que `hay_respaldo_desde` (fecha del nombre).
        self.respaldo(nombre(30, 11, 2026))
        texto = seccion(self.html(), 'pie')
        self.assertIn('Corte vigente: 01-12-2026', texto)
        self.assertIn('sin respaldo', texto)
        self.respaldo(nombre(1, 12, 2026, hora='00-00-01'))
        texto = seccion(self.html(), 'pie')
        self.assertIn('Corte vigente: 01-12-2026', texto)
        self.assertIn('con respaldo', texto)
        self.assertNotIn('sin respaldo', texto)

    def test_a4_bis_el_corte_del_15(self):
        self.respaldo(nombre(14, 12, 2026))
        texto = seccion(self.html(factorias.momento_chile(2026, 12, 15, 9)), 'pie')
        self.assertIn('Corte vigente: 15-12-2026', texto)
        self.assertIn('sin respaldo', texto)


# ---------------------------------------------------------------------------
# A5 y A6 · Última mantención y días sin fila
# ---------------------------------------------------------------------------
class UltimaMantencionTests(PantallaBase):
    def test_a5_la_fecha_es_la_de_chile(self):
        # 23:30 de Chile del 05-12 son las 02:30 UTC del 06-12.
        self.fila(factorias.momento_chile(2026, 12, 5, 23, 30))
        texto = seccion(self.html(), 'mantencion')
        self.assertIn('05-12-2026 23:30', texto)
        self.assertNotIn('06-12-2026 02:30', texto)
        self.assertIn('Ayer', texto)

    def test_a5_bis_sin_filas(self):
        self.assertIn('Todavía no hay registros de mantención', seccion(self.html(), 'mantencion'))

    def test_a5_ter_la_fila_de_hoy_dice_hoy(self):
        self.fila(factorias.momento_chile(2026, 12, 6, 9, 5))
        texto = seccion(self.html(), 'mantencion')
        self.assertIn('06-12-2026 09:05', texto)
        self.assertIn('Hoy', texto)

    def test_a6_dias_sin_fila_en_los_ultimos_30_sin_contar_hoy(self):
        # Ventana: del 06-11 al 05-12 (30 días). Hay fila todos los días salvo el 10, el 11 y el 20 de noviembre.
        for dia in range(6, 31):
            if dia not in (10, 11, 20):
                self.fila(factorias.momento_chile(2026, 11, dia, 10))
        for dia in range(1, 7):                                  # diciembre, incluido hoy
            self.fila(factorias.momento_chile(2026, 12, dia, 10))
        texto = seccion(self.html(), 'pie')
        self.assertIn('<strong>3</strong> de 30', texto)

    def test_a6_bis_no_cuenta_los_dias_anteriores_a_la_primera_fila(self):
        # La primera fila es del 20-11: de la ventana (06-11 al 05-12) solo cuentan los 16 días desde el 20-11.
        for dia in (20, 21, 23, 24, 25, 26, 27, 28, 29, 30):     # faltan el 22, y los de diciembre hasta el 3
            self.fila(factorias.momento_chile(2026, 11, dia, 10))
        self.fila(factorias.momento_chile(2026, 12, 4, 10))
        self.fila(factorias.momento_chile(2026, 12, 5, 10))
        texto = seccion(self.html(), 'pie')
        # Días 20-11 a 05-12 = 16; con fila: 10 de noviembre + 2 de diciembre = 12; sin fila: 4 (22-11, 01, 02 y 03-12).
        self.assertIn('<strong>4</strong> de 16', texto)

    def test_a6_ter_el_borde_de_medianoche(self):
        # Una fila a las 23:59 de Chile del 05-12 es del 05-12 (y no del 06-12 de UTC).
        for dia in range(6, 31):
            self.fila(factorias.momento_chile(2026, 11, dia, 10))
        for dia in range(1, 5):
            self.fila(factorias.momento_chile(2026, 12, dia, 10))
        self.fila(factorias.momento_chile(2026, 12, 5, 23, 59))
        self.assertIn('<strong>0</strong> de 30', seccion(self.html(), 'pie'))

    def test_a6_quater_explica_que_un_dia_sin_fila_no_es_un_fallo(self):
        self.fila(factorias.momento_chile(2026, 12, 5, 10))
        texto = seccion(self.html(), 'pie')
        self.assertIn('nadie abrió el panel ese día', texto)
        self.assertNotIn('text-red', texto)        # sin color de alerta (D5 = A de la 06-02)


# ---------------------------------------------------------------------------
# A7 · Filas por tabla
# ---------------------------------------------------------------------------
class FilasPorTablaTests(PantallaBase):
    def celda(self, html, titulo):
        coincidencia = re.search(rf'{titulo}</th>\s*<td[^>]*>\s*([^<]*?)\s*</td>', seccion(html, 'tablas'))
        self.assertIsNotNone(coincidencia, f'No hay fila «{titulo}»')
        return coincidencia.group(1)

    def test_a7_salen_de_la_ultima_fila_y_no_de_un_conteo_en_vivo(self):
        self.fila(factorias.momento_chile(2026, 12, 5, 10), pedidos=5, clientes=4, cotizaciones=3, productos=2)
        for _ in range(3):
            factorias.crear_pedido()                     # después de la fila: no deben verse
        html = self.html()
        self.assertEqual(self.celda(html, 'Pedidos'), '5')
        self.assertEqual(self.celda(html, 'Clientes'), '4')
        self.assertEqual(self.celda(html, 'Cotizaciones'), '3')
        self.assertEqual(self.celda(html, 'Productos'), '2')
        self.assertIn('05-12-2026', seccion(html, 'tablas'))

    def test_a7_bis_sin_filas_no_inventa_cifras(self):
        texto = seccion(self.html(), 'tablas')
        self.assertIn('Todavía no hay registros', texto)

    def test_a7_ter_el_cambio_del_mes_usa_el_cierre_del_mes_anterior(self):
        self.fila(factorias.momento_chile(2026, 11, 30, 22), pedidos=100)
        self.fila(factorias.momento_chile(2026, 12, 5, 10), pedidos=107)
        html = self.html()
        coincidencia = re.search(r'Pedidos</th>\s*<td[^>]*>[^<]*</td>\s*<td[^>]*>\s*([^<]*?)\s*</td>',
                                 seccion(html, 'tablas'))
        self.assertEqual(coincidencia.group(1), '+7')


# ---------------------------------------------------------------------------
# A8 a A10 · Crecimiento mensual y gráfico
# ---------------------------------------------------------------------------
class CrecimientoMensualTests(PantallaBase):
    def cargar_tres_meses(self):
        # 31-10 a las 23:30 de Chile son las 02:30 UTC del 01-11: es de octubre, no de noviembre.
        self.fila(factorias.momento_chile(2026, 10, 31, 23, 30), tamano='1.00')
        self.fila(factorias.momento_chile(2026, 11, 5, 10), tamano='1.80')
        self.fila(factorias.momento_chile(2026, 11, 30, 22), tamano='2.20')
        self.fila(factorias.momento_chile(2026, 12, 6, 9), tamano='2.50')

    def test_a8_el_mes_es_el_de_chile_y_el_tamano_es_el_ultimo_del_mes(self):
        self.cargar_tres_meses()
        grafico = seccion(self.html(), 'grafico')
        self.assertRegex(grafico, r'(?s)oct 2026.*?1,00')
        self.assertRegex(grafico, r'(?s)nov 2026.*?2,20')
        self.assertNotIn('1,80', grafico)

    def test_a8_bis_el_crecimiento_compara_con_el_cierre_del_mes_anterior(self):
        self.cargar_tres_meses()
        texto = seccion(self.html(), 'tamano')
        self.assertIn('Crecimiento del mes', texto)
        self.assertIn('+0,30 MiB', texto)           # 2,50 menos 2,20
        self.assertIn('13,6 %', texto)              # 0,30 sobre 2,20
        self.assertIn('2,50 MiB', texto)

    def test_a8_ter_sin_mes_anterior_dice_sin_datos(self):
        self.fila(factorias.momento_chile(2026, 12, 6, 9), tamano='2.50')
        texto = seccion(self.html(), 'tamano')
        self.assertIn('Sin datos para comparar', texto)
        self.assertNotIn('+0', texto)

    def test_a8_quater_con_base_cero_no_inventa_un_100_por_ciento(self):
        self.fila(factorias.momento_chile(2026, 11, 30, 22), tamano='0.00')
        self.fila(factorias.momento_chile(2026, 12, 6, 9), tamano='1.00')
        texto = seccion(self.html(), 'tamano')
        self.assertIn('Sin datos para comparar', texto)
        self.assertNotIn('100', texto)

    def test_a8_quinquies_si_el_mes_baja_el_cambio_es_negativo(self):
        self.fila(factorias.momento_chile(2026, 11, 30, 22), tamano='2.50')
        self.fila(factorias.momento_chile(2026, 12, 6, 9), tamano='2.00')
        texto = seccion(self.html(), 'tamano')
        self.assertIn('-0,50 MiB', texto)
        self.assertIn('-20,0 %', texto)

    def test_a10_hasta_12_meses_con_titulo_rol_y_tabla_equivalente(self):
        for mes in range(1, 13):                                    # 2026-01 a 2026-12 (hoy es el 06-12)
            self.fila(factorias.momento_chile(2026, mes, 5 if mes == 12 else 10), tamano=f'{mes}.00')
        self.fila(factorias.momento_chile(2025, 12, 10), tamano='9.00')     # el decimotercero más antiguo
        grafico = seccion(self.html(), 'grafico')
        self.assertEqual(grafico.count('data-mes="'), 12)
        self.assertNotIn('dic 2025', grafico)
        self.assertIn('role="img"', grafico)
        self.assertRegex(grafico, r'<svg[^>]*role="img"[^>]*>\s*<title[^>]*>')
        tabla = seccion(self.html(), 'pie')
        self.assertIn('<table', tabla)
        self.assertEqual(len(re.findall(r'<tr[^>]*data-mes-fila', tabla)), 12)

    def test_a10_bis_un_solo_mes_no_divide_por_cero(self):
        self.fila(factorias.momento_chile(2026, 12, 5, 10), tamano='2.50')
        grafico = seccion(self.html(), 'grafico')
        self.assertEqual(grafico.count('data-mes="'), 1)
        self.assertNotRegex(grafico.lower(), r'\bnan\b')

    def test_a10_ter_el_mes_en_curso_se_marca_parcial_y_sin_registros_no_hay_grafico(self):
        self.fila(factorias.momento_chile(2026, 11, 30, 22), tamano='2.20')
        self.fila(factorias.momento_chile(2026, 12, 5, 10), tamano='2.50')
        self.assertIn('parcial', seccion(self.html(), 'grafico'))
        HistorialBD.objects.all().delete()
        grafico = seccion(self.html(), 'grafico')
        self.assertEqual(grafico.count('data-mes="'), 0)
        self.assertIn('Todavía no hay registros', grafico)


# ---------------------------------------------------------------------------
# A9 · Textos
# ---------------------------------------------------------------------------
class TextosTests(PantallaBase):
    def test_a9_ya_no_estan_los_textos_falsos_ni_en_ingles_y_la_unidad_es_mib(self):
        self.fila(factorias.momento_chile(2026, 12, 5, 10), tamano='2.50')
        html = self.html()
        for viejo in ('Crecimiento (30 días)', 'Últimos 6 registros', 'Database Monitoring Dashboard',
                      'Servidor Online', 'Copia de seguridad exitosa', 'Tendencia de Crecimiento'):
            with self.subTest(viejo=viejo):
                self.assertNotIn(viejo, html)
        self.assertIn('Estadísticas de la base de datos', html)
        self.assertIn('MiB', html)
        contenido = html[html.index('<main'):] if '<main' in html else html
        self.assertNotRegex(contenido, r'\bMB\b')

    def test_a9_bis_el_pie_dice_que_mide_y_que_no(self):
        pie = seccion(self.html(), 'pie')
        for frase in ('estimado', 'MySQL no cuenta', 'solo vale en producción', 'última mantención'):
            with self.subTest(frase=frase):
                self.assertIn(frase, pie)


# ---------------------------------------------------------------------------
# A11 a A14 · El disco
# ---------------------------------------------------------------------------
class DiscoEnPantallaTests(PantallaBase):
    def abrir_con(self, valor, hoy=HOY):
        with mock.patch('pedidos.disco.medir_disco', return_value=valor) as medir:
            html = self.html(hoy)
        return html, medir

    def test_a11_no_recalcula_nada_y_la_llama_una_vez_sin_la_base(self):
        html, medir = self.abrir_con(medicion())
        medir.assert_called_once_with(incluir_base=False)
        texto = seccion(html, 'disco')
        self.assertIn('40,2 %', texto)
        self.assertIn('Normal', texto)
        self.assertIn('195,7 MiB', seccion(html, 'pie'))             # la base fija
        self.assertIn('0,012 s', seccion(html, 'pie'))                # los segundos de la medición
        self.assertIn('de 512,0 MiB', texto)

    def test_a11_bis_los_numeros_salen_de_la_medicion_y_no_de_otra_cuenta(self):
        html, _ = self.abrir_con(medicion(usado=300 * 1024 * 1024, porcentaje=58.59375, nivel='normal',
                                          total_medido=50 * 1024 * 1024, porcentaje_medido=9.765625))
        texto = seccion(html, 'disco')
        self.assertIn('58,6 %', texto)
        self.assertIn('300,0 MiB', texto)

    def test_a11_ter_sin_base_fija_no_hay_nivel(self):
        html, _ = self.abrir_con(medicion(base_fija=None, usado=None, porcentaje=None, nivel=None))
        texto = seccion(html, 'disco')
        self.assertIn('Sin base fija', texto)
        for nivel in ('Normal', 'Atención', 'Crítico'):
            self.assertNotIn(nivel, texto)

    def test_a11_quater_el_desglose(self):
        html, _ = self.abrir_con(medicion())
        texto = seccion(html, 'pie')
        for etiqueta in ('Respaldos', 'Imágenes', 'referencias', 'Base fija'):
            with self.subTest(etiqueta=etiqueta):
                self.assertIn(etiqueta, texto)

    def test_a12_el_aviso_de_produccion_siempre_esta(self):
        html, _ = self.abrir_con(medicion())
        texto = seccion(html, 'pie')
        self.assertIn('La base fija es la de producción: fuera de producción el porcentaje y el nivel '
                      'no describen ningún disco real.', texto)
        self.assertNotIn('entorno de desarrollo', html)

    @override_settings(DEBUG=True)
    def test_a12_bis_con_debug_el_aviso_es_reforzado(self):
        html, _ = self.abrir_con(medicion())
        texto = seccion(html, 'entorno')
        self.assertIn('Estás en un entorno de desarrollo (DEBUG activo): este porcentaje no describe '
                      'ningún disco real.', texto)

    def test_a13_los_niveles_llevan_texto_e_icono(self):
        casos = (('normal', 40.2, 'Normal', 'check-circle-outline'),
                 ('amarillo', 72.0, 'Atención', 'warning-outline'),
                 ('rojo', 90.0, 'Crítico', 'error-outline'))
        for nivel, porcentaje, palabra, icono in casos:
            with self.subTest(nivel=nivel):
                usado = int(disco.CUOTA_BYTES * porcentaje / 100)
                html, _ = self.abrir_con(medicion(nivel=nivel, porcentaje=porcentaje, usado=usado))
                texto = seccion(html, 'disco')
                self.assertIn(palabra, texto)
                self.assertIn(f'data-icono="{icono}" aria-hidden="true"><svg', texto)

    def test_a13_bis_la_barra_es_un_grafico_con_texto_alternativo(self):
        html, _ = self.abrir_con(medicion())
        texto = seccion(html, 'disco')
        self.assertRegex(texto, r'(?s)<svg[^>]*role="img"[^>]*>\s*<title[^>]*>[^<]*40,2 %')
        self.assertNotIn('style="width', texto)         # sin estilos en línea: el ancho va en un atributo SVG

    def test_a14_una_medicion_incompleta_no_rompe_la_pagina_ni_declara_nivel(self):
        valor = medicion(completa=False, nivel=None, porcentaje=12.0, usado=int(disco.CUOTA_BYTES * 0.12),
                         segundos=2.0)
        html, _ = self.abrir_con(valor)
        texto = seccion(html, 'disco')
        self.assertIn('Medición incompleta', texto)
        for nivel in ('Normal', 'Atención', 'Crítico'):
            self.assertNotIn(nivel, texto)

    def test_a14_bis_con_el_disco_real_de_una_carpeta_vacia_la_pagina_carga(self):
        respuesta = self.abrir()
        self.assertEqual(respuesta.status_code, 200)
        self.assertIn('id="disco"', respuesta.content.decode())


# ---------------------------------------------------------------------------
# A15 a A17 · Solo lectura y consultas
# ---------------------------------------------------------------------------
class SoloLecturaYConsultasTests(PantallaBase):
    def cargar(self):
        self.respaldo(nombre(1, 12, 2026))
        self.respaldo(nombre(4, 12, 2026))
        for dia in range(1, 6):
            self.fila(factorias.momento_chile(2026, 12, dia, 10), tamano='2.50', pedidos=dia)

    def test_a15_get_no_escribe_ni_llama_a_la_mantencion(self):
        self.cargar()
        antes = self.foto()
        filas = (HistorialBD.objects.count(), RegistroEvento.objects.count(), Pedido.objects.count())
        # 07-01 (decisión del desarrollador tras la mutación M4): se parcha en el módulo de la vista que
        # abre la prueba (estadisticas_bd), con create=True porque hoy ese módulo no importa la mantención.
        with mock.patch('pedidos.views.respaldos.mantencion_si_corresponde', create=True) as mantencion, \
                mock.patch('pedidos.mantencion.ejecutar_mantencion') as ejecutar, \
                mock.patch('pedidos.eventos.registrar_evento') as evento, \
                CaptureQueriesContext(connection) as consultas:
            self.html()
        self.assertEqual(self.foto(), antes)
        self.assertEqual(filas, (HistorialBD.objects.count(), RegistroEvento.objects.count(), Pedido.objects.count()))
        mantencion.assert_not_called()
        ejecutar.assert_not_called()
        evento.assert_not_called()
        escrituras = [c['sql'] for c in consultas.captured_queries
                      if c['sql'].lstrip().upper().startswith(('INSERT', 'UPDATE', 'DELETE'))]
        # Solo la sesión puede escribirse (actualiza su fecha): la pantalla no escribe nada propio.
        self.assertEqual([s for s in escrituras if 'django_session' not in s], [])

    def test_a16_las_consultas_propias_son_una(self):
        self.cargar()
        # Total = sesión + usuario + una sola consulta a `HistorialBD`. Antes de la 06-04 eran 7 (5 propias).
        with self.assertNumQueries(3):
            respuesta = self.abrir()
        self.assertEqual(respuesta.status_code, 200)

    def test_a16_bis_las_consultas_no_crecen_con_las_filas(self):
        self.cargar()
        with CaptureQueriesContext(connection) as pocas:
            self.abrir()
        for dia in range(1, 29):
            self.fila(factorias.momento_chile(2026, 11, dia, 10), tamano='2.10', pedidos=dia)
        with CaptureQueriesContext(connection) as muchas:
            self.abrir()
        self.assertEqual(len(pocas), len(muchas))

    def test_a16_ter_toda_la_historia_sale_de_una_sola_consulta(self):
        self.cargar()
        with CaptureQueriesContext(connection) as consultas:
            self.abrir()
        historial = [c for c in consultas.captured_queries if 'pedidos_historialbd' in c['sql']]
        self.assertEqual(len(historial), 1)
        self.assertNotIn('COUNT(', historial[0]['sql'].upper())

    def test_a17_el_panel_mantiene_sus_consultas(self):
        self.cargar()
        self.fila(HOY - timedelta(hours=1))                    # hay fila de hoy: la mantención no corre
        # Medido antes de la 06-04: 5 consultas (sesión, usuario, la comprobación de la mantención, los
        # conteos de pedidos y los clientes con más pedidos). La tarjeta de respaldo no usa la base.
        with self.assertNumQueries(5):
            respuesta = self.abrir(ruta='/')
        self.assertEqual(respuesta.status_code, 200)


# ---------------------------------------------------------------------------
# La función única (sin pantalla)
# ---------------------------------------------------------------------------
class FuncionUnicaTests(SimpleTestCase):
    def setUp(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.carpeta = carpeta.name

    def escribir(self, archivo, tamano=1):
        with open(os.path.join(self.carpeta, archivo), 'wb') as f:
            f.write(b'x' * tamano)

    def test_ultimo_respaldo_por_nombre_no_vacio_sin_emergencia(self):
        from pedidos import base_datos
        self.escribir(nombre(1, 12, 2026))
        self.escribir(nombre(4, 12, 2026, hora='09-30-00'))
        self.escribir(nombre(5, 12, 2026), tamano=0)
        self.escribir(nombre(5, 12, 2026, prefijo='emergencia'))
        self.escribir('respaldo_final.sql')
        ultimo = base_datos.ultimo_respaldo(self.carpeta, hoy=factorias.momento_chile(2026, 12, 6).date())
        self.assertEqual(ultimo.nombre, nombre(4, 12, 2026, hora='09-30-00'))
        self.assertEqual((ultimo.momento.hour, ultimo.momento.minute), (9, 30))
        self.assertEqual(ultimo.dias, 2)

    def test_sin_carpeta_o_sin_respaldos_devuelve_none(self):
        from pedidos import base_datos
        hoy = factorias.momento_chile(2026, 12, 6).date()
        self.assertIsNone(base_datos.ultimo_respaldo(os.path.join(self.carpeta, 'no-existe'), hoy=hoy))
        self.assertIsNone(base_datos.ultimo_respaldo(self.carpeta, hoy=hoy))

    def test_la_constante_de_la_alerta(self):
        from pedidos import base_datos
        self.assertEqual(base_datos.DIAS_ALERTA_RESPALDO, 16)
