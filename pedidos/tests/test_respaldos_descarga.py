"""Lista de respaldos con descarga (iteración 06-04, bloque C; D3, D5; RDA-002, RDA-028).

Pruebas escritas **antes** que el código (regla 15). Ninguna ejecuta `mysqldump` ni abre el
`backups/` real: `BASE_DIR` apunta a una carpeta temporal con archivos de pocos bytes. La hora se
congela con `ayudas.congelar_hora` donde la rotación depende de «hoy».

Qué fijan:

- Los patrones de nombre (`_NOMBRE_DE_RESPALDO` endurecido y el de la descarga con `emergencia`).
- La lista: orden y fecha por el nombre, origen (una sola consulta de eventos), columna «Rotación»
  que coincide con `clasificar_respaldos`, pie sin «últimos 5» y generar sigue siendo POST con CSRF.
- La descarga: solo superusuario, GET y HEAD, doble guarda (patrón y presencia en el listado), el
  mismo 404 para todo fallo, cabeceras, una línea INFO y cero escrituras.
- Lo que no cambia (D5): la rotación sigue sin reconocer `emergencia_`.
"""
import logging
import os
import re
import tempfile
from datetime import date, datetime, timedelta
from unittest import mock
from urllib.parse import quote

from django.db import connection
from django.http import Http404
from django.test import RequestFactory, SimpleTestCase, TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from pedidos import utils, views
from pedidos.models import RegistroEvento

from . import ayudas
from .factorias import crear_evento, crear_superusuario, crear_usuario, momento_chile
from .test_acceso import LOGIN, conteos
from .test_rotacion_respaldos import SECUENCIA_01_AL_04

PAGINA = '/base_datos/respaldar_bd/'
RUTA_DESCARGA = '/base_datos/respaldar_bd/descargar/'


def nombre(dia, hora='08-00-00', prefijo='respaldo'):
    """`<prefijo>_dd-mm-aaaa_HH-MM-SS.sql`, el nombre que da `generar_respaldo_mysql`."""
    return f'{prefijo}_{dia:%d-%m-%Y}_{hora}.sql'


def invalidos(prefijo):
    """Nombres que NO deben descargarse nunca, con el prefijo dado (`respaldo` o `emergencia`)."""
    base = f'{prefijo}_01-12-2026_10-00-00'
    return [
        f'{prefijo}_31-02-2026_10-00-00.sql',                 # fecha imposible
        f'{prefijo}_01-12-2026_25-00-00.sql',                 # hora imposible
        f'{prefijo}_01-12-2026.sql',                          # sin hora
        f'{base}.sql.parcial', f'{base}.sql.gz', f'{base}.SQL', base,
        f'{base}.sql\n',                                      # salto de línea final (`$` lo aceptaba)
        f'{base}.sql ', f' {base}.sql', f'{prefijo}_01-12-2026 10-00-00.sql',
        f'{prefijo}_٠١-١٢-٢٠٢٦_١٠-٠٠-٠٠.sql',                 # dígitos arábigo-índicos (`\d` los aceptaba)
        f'{prefijo}_０１-１２-２０２６_１０-００-００.sql',         # dígitos de ancho completo
        f'{prefijo.upper()}_01-12-2026_10-00-00.sql', f'{prefijo.capitalize()}_01-12-2026_10-00-00.sql',
        'emergencia_respaldo_01-12-2026_10-00-00.sql', 'respaldo_respaldo_01-12-2026_10-00-00.sql',
        'respaldo_emergencia_01-12-2026_10-00-00.sql',
        f'../{base}.sql', f'..%2F{base}.sql', f'%2e%2e/{base}.sql', f'%2e%2e%2f{base}.sql',
        f'/etc/{base}.sql', f'C:\\{base}.sql', f'{base}.sql\x00', f'{base}.sql%00',
        f'{prefijo}_' + 'a' * 300 + '.sql',                   # muy largo
    ]


AJENOS = ['medicion_01-12-2026_10-00-00.sql', 'copia_01-12-2026_10-00-00.sql',
          '.gitkeep', 'tmp', 'tmp/', '', 'notas.sql']


def instantanea(carpeta):
    """Nombre -> (bytes, fecha de modificación) de lo que hay en la carpeta, sin abrir nada."""
    resultado = {}
    with os.scandir(carpeta) as entradas:
        for entrada in entradas:
            datos = entrada.stat(follow_symlinks=False)
            resultado[entrada.name] = (datos.st_size, datos.st_mtime_ns)
    return resultado


def fila(html, archivo):
    """Texto de la fila de la tabla que menciona `archivo`, sin etiquetas y con espacios simples."""
    for contenido in re.findall(r'<tr[^>]*>(.*?)</tr>', html, re.S):
        if archivo in contenido:
            return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', contenido)).strip()
    raise AssertionError(f'No hay una fila para {archivo}')


class RespaldosBase(TestCase):
    """Carpeta temporal como `BASE_DIR` y un superusuario con sesión iniciada."""

    def setUp(self):
        super().setUp()
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.carpeta = carpeta.name
        parche = self.settings(BASE_DIR=carpeta.name)
        parche.enable()
        self.addCleanup(parche.disable)
        self.backups = os.path.join(self.carpeta, 'backups')
        os.makedirs(self.backups)
        self.superusuario = crear_superusuario()
        self.client.force_login(self.superusuario)

    def crear(self, archivo, contenido=None):
        """Crea `archivo` en `backups/` y devuelve (ruta, contenido). El contenido es distinto por archivo."""
        if contenido is None:
            contenido = f'-- volcado ficticio de {archivo}\n'.encode()
        ruta = os.path.join(self.backups, archivo)
        with open(ruta, 'wb') as destino:
            destino.write(contenido)
        return ruta, contenido

    def ruta(self, archivo):
        return reverse('descargar_respaldo_bd', args=[archivo])

    def ruta_cruda(self, archivo):
        return RUTA_DESCARGA + quote(archivo, safe='') + '/'

    def pagina(self):
        return self.client.get(PAGINA).content.decode()

    @staticmethod
    def cuerpo(respuesta):
        contenido = b''.join(respuesta.streaming_content)
        ayudas.cerrar_respuesta(respuesta)
        return contenido

    def pedir_directo(self, archivo, listado=None):
        """Llama a la vista sin pasar por el resolvedor de rutas, con el listado forzado.

        Prueba que la guarda del patrón actúa sola: el listado dice que el archivo existe y `open`
        explota si la vista llega a abrirlo.
        """
        solicitud = RequestFactory().get('/descarga/')
        solicitud.user = self.superusuario
        listado = [(archivo, 10)] if listado is None else listado
        with mock.patch.object(views.respaldos, 'listar_respaldos', return_value=listado), \
                mock.patch.object(views.respaldos, 'open', create=True,
                                  side_effect=AssertionError('la vista abrió un archivo')) as abrir:
            with self.assertRaises(Http404):
                views.descargar_respaldo_bd(solicitud, archivo)
        abrir.assert_not_called()


# ---------------------------------------------------------------------------
# Patrones de nombre (R12: se endurece lo de la 06-03; P10 y D5: el de la descarga)
# ---------------------------------------------------------------------------
class PatronesDeNombreTests(SimpleTestCase):
    VALIDO_R = 'respaldo_01-12-2026_10-20-30.sql'
    VALIDO_E = 'emergencia_01-12-2026_10-20-30.sql'
    MOMENTO = datetime(2026, 12, 1, 10, 20, 30)

    def test_la_rotacion_reconoce_el_nombre_que_genera_la_aplicacion(self):
        self.assertEqual(utils.momento_del_respaldo(self.VALIDO_R), self.MOMENTO)

    def test_la_rotacion_rechaza_salto_de_linea_final_y_digitos_de_otro_alfabeto(self):
        # `$` aceptaba un salto de línea final y `\d` los dígitos de otros alfabetos (R12).
        for malo in (self.VALIDO_R + '\n', 'respaldo_٠١-١٢-٢٠٢٦_١٠-٢٠-٣٠.sql',
                     'respaldo_０１-１２-２０２６_１０-２０-３０.sql', ' ' + self.VALIDO_R,
                     self.VALIDO_R + ' ', self.VALIDO_R.upper(), self.VALIDO_R + '.parcial'):
            with self.subTest(nombre=repr(malo)):
                self.assertIsNone(utils.momento_del_respaldo(malo))
                self.assertIsNone(utils.fecha_del_respaldo(malo))

    def test_la_rotacion_no_reconoce_emergencia_d5(self):
        self.assertIsNone(utils.momento_del_respaldo(self.VALIDO_E))
        self.assertIsNone(utils.fecha_del_respaldo(self.VALIDO_E))

    def test_la_rotacion_sigue_rechazando_fechas_y_horas_imposibles(self):
        for malo in ('respaldo_31-02-2026_10-00-00.sql', 'respaldo_01-13-2026_10-00-00.sql',
                     'respaldo_01-12-2026_24-00-00.sql', 'respaldo_01-12-2026_10-60-00.sql'):
            with self.subTest(nombre=malo):
                self.assertIsNone(utils.momento_del_respaldo(malo))

    def test_la_descarga_acepta_respaldo_y_emergencia_con_fecha_y_hora_reales(self):
        self.assertEqual(utils.momento_descargable(self.VALIDO_R), self.MOMENTO)
        self.assertEqual(utils.momento_descargable(self.VALIDO_E), self.MOMENTO)

    def test_la_descarga_rechaza_todo_lo_demas(self):
        for prefijo in ('respaldo', 'emergencia'):
            for malo in invalidos(prefijo) + AJENOS:
                with self.subTest(nombre=repr(malo)):
                    self.assertIsNone(utils.momento_descargable(malo))

    def test_el_patron_de_la_descarga_no_cambia_el_de_la_rotacion(self):
        # D5: la descarga ampliada no hace que la rotación cuente ni borre un `emergencia_`.
        self.assertIsNotNone(utils.momento_descargable(self.VALIDO_E))
        self.assertIsNone(utils.momento_del_respaldo(self.VALIDO_E))


# ---------------------------------------------------------------------------
# C1 · La lista ordena y muestra por la fecha del nombre; ya no dice «últimos 5»
# ---------------------------------------------------------------------------
class ListaOrdenTests(RespaldosBase):
    def test_c1_ordena_por_la_fecha_del_nombre_aunque_la_de_modificacion_este_invertida(self):
        antiguo = nombre(date(2026, 12, 1), '10-00-00')
        reciente = nombre(date(2026, 12, 4), '10-00-00')
        ruta_antigua, _ = self.crear(antiguo)
        ruta_reciente, _ = self.crear(reciente)
        os.utime(ruta_antigua, (1_800_000_000, 1_800_000_000))    # el antiguo, modificado después
        os.utime(ruta_reciente, (1_700_000_000, 1_700_000_000))   # el reciente, modificado antes

        html = self.pagina()

        self.assertLess(html.index(reciente), html.index(antiguo))
        self.assertIn('04-12-2026 10:00', fila(html, reciente))
        self.assertIn('01-12-2026 10:00', fila(html, antiguo))

    def test_c1_el_pie_ya_no_dice_los_ultimos_5(self):
        self.crear(nombre(date(2026, 12, 1)))
        html = self.pagina()

        self.assertNotIn('últimos 5', html)
        self.assertNotIn('ultimos 5', html)

    def test_c1_los_no_reconocidos_y_emergencia_van_al_final_y_el_gitkeep_no_aparece(self):
        reconocido = nombre(date(2026, 12, 1))
        emergencia = nombre(date(2026, 12, 3), prefijo='emergencia')
        ajeno = 'medicion_05-12-2026_10-00-00.sql'
        for archivo in (reconocido, emergencia, ajeno, nombre(date(2026, 12, 2))):
            self.crear(archivo)
        self.crear('.gitkeep', b'')

        html = self.pagina()

        orden = [html.index(archivo) for archivo in (nombre(date(2026, 12, 2)), reconocido, emergencia, ajeno)]
        self.assertEqual(orden, sorted(orden))
        self.assertNotIn('.gitkeep', html)

    def test_c1_sin_respaldos_dice_que_no_hay(self):
        self.assertIn('No hay respaldos generados todavía.', self.pagina())


# ---------------------------------------------------------------------------
# C2 · Origen (P9) con una sola consulta de eventos
# ---------------------------------------------------------------------------
class ListaOrigenTests(RespaldosBase):
    def test_c2_origen_de_cada_respaldo(self):
        diaria = nombre(date(2026, 12, 1), '08-00-00')
        manual = nombre(date(2026, 12, 2), '08-00-00')
        sin_evento = nombre(date(2026, 12, 3), '08-00-00')
        emergencia = nombre(date(2026, 12, 4), '08-00-00', prefijo='emergencia')
        for archivo in (diaria, manual, sin_evento, emergencia):
            self.crear(archivo)
        crear_evento(tipo='respaldo_generado', usuario=None, entidad='respaldo',
                     resumen=f'Origen: mantencion_diaria · Respaldo {diaria} generado')
        crear_evento(tipo='respaldo_generado', usuario=self.superusuario, entidad='respaldo',
                     resumen=f'Respaldo {manual} generado')
        # Un evento con otro nombre (una hora distinta) y uno de otro tipo no contaminan al respaldo sin evento.
        crear_evento(tipo='respaldo_generado', usuario=None, entidad='respaldo',
                     resumen=f'Respaldo {nombre(date(2026, 12, 3), "08-00-01")} generado')
        crear_evento(tipo='pedido_creado', usuario=self.superusuario,
                     resumen=f'Respaldo {sin_evento} generado')

        html = self.pagina()

        self.assertIn('Mantención diaria', fila(html, diaria))
        self.assertNotIn('Manual', fila(html, diaria))
        self.assertIn('Manual', fila(html, manual))
        self.assertNotIn('Mantención diaria', fila(html, manual))
        self.assertIn('Sin registro de origen', fila(html, sin_evento))
        self.assertIn('Previo a una restauración', fila(html, emergencia))
        self.assertNotIn('Sin registro de origen', fila(html, emergencia))

    def test_c2_el_emergencia_se_deduce_del_nombre_aunque_no_haya_ni_un_evento(self):
        emergencia = nombre(date(2026, 12, 4), prefijo='emergencia')
        self.crear(emergencia)
        self.assertFalse(RegistroEvento.objects.exists())

        self.assertIn('Previo a una restauración', fila(self.pagina(), emergencia))

    def test_c2_limite_b_un_usuario_borrado_se_lee_como_mantencion_diaria(self):
        # `usuario` es SET_NULL: el respaldo manual de un usuario que ya no existe queda sin usuario.
        archivo = nombre(date(2026, 12, 1))
        self.crear(archivo)
        otro = crear_usuario()
        crear_evento(tipo='respaldo_generado', usuario=otro, entidad='respaldo',
                     resumen=f'Respaldo {archivo} generado')
        otro.delete()

        self.assertIn('Mantención diaria', fila(self.pagina(), archivo))

    def test_c2_limite_c_un_evento_de_hace_mas_de_400_dias_ya_no_cuenta(self):
        archivo = nombre(date(2026, 12, 1))
        self.crear(archivo)
        crear_evento(momento=timezone.now() - timedelta(days=401), tipo='respaldo_generado',
                     usuario=self.superusuario, entidad='respaldo', resumen=f'Respaldo {archivo} generado')

        self.assertIn('Sin registro de origen', fila(self.pagina(), archivo))

    def test_c2_una_sola_consulta_de_eventos_para_toda_la_lista(self):
        for cantidad in (1, 8):
            with self.subTest(archivos=cantidad):
                for dia in range(1, cantidad + 1):
                    self.crear(nombre(date(2026, 11, dia)))
                with CaptureQueriesContext(connection) as consultas:
                    self.client.get(PAGINA)
                de_eventos = [c for c in consultas.captured_queries if 'pedidos_registroevento' in c['sql']]
                self.assertEqual(len(de_eventos), 1)


# ---------------------------------------------------------------------------
# C3 · «Rotación» coincide con clasificar_respaldos
# ---------------------------------------------------------------------------
class ListaRotacionTests(RespaldosBase):
    CAJON_1 = 'Cajón 1'
    A_BORRAR = 'Se borraría en la próxima rotación'
    FUERA = 'Fuera de la rotación'
    EMERGENCIA = 'Fuera de los cajones: se conserva solo el último'

    def pagina_el(self, dia, mes=12, anio=2026):
        with ayudas.congelar_hora(momento_chile(anio, mes, dia)):
            return self.pagina()

    def test_c3_la_secuencia_del_01_al_04_de_diciembre(self):
        for archivo in SECUENCIA_01_AL_04:
            self.crear(archivo)

        html = self.pagina_el(4)

        primero = nombre(date(2026, 12, 1), '10-08-08')
        self.assertIn('Protegido por el corte del 01-12-2026 y 5 cortes más', fila(html, primero))
        for borrable in (nombre(date(2026, 12, 1), '14-05-14'), nombre(date(2026, 12, 1), '20-08-25')):
            self.assertIn(self.A_BORRAR, fila(html, borrable))
        for reciente in SECUENCIA_01_AL_04[3:]:
            texto = fila(html, reciente)
            self.assertIn(self.CAJON_1, texto)
            self.assertNotIn(self.A_BORRAR, texto)
            self.assertNotIn('Protegido', texto)

    def test_c3_cada_fila_coincide_con_la_clasificacion_de_la_rotacion(self):
        for archivo in SECUENCIA_01_AL_04:
            self.crear(archivo)
        hoy = date(2026, 12, 4)
        clasificacion = utils.clasificar_respaldos(utils.listar_respaldos(self.backups), hoy)

        html = self.pagina_el(4)

        for archivo in SECUENCIA_01_AL_04:
            texto = fila(html, archivo)
            with self.subTest(archivo=archivo):
                self.assertEqual(self.CAJON_1 in texto, archivo in clasificacion.cajon_1)
                self.assertEqual('Protegido por' in texto, archivo in clasificacion.cajon_2)
                self.assertEqual(self.A_BORRAR in texto, archivo in clasificacion.a_borrar)

    def test_c3_un_archivo_en_los_dos_cajones_dice_las_dos_cosas(self):
        archivo = nombre(date(2026, 12, 4), '10-00-00')
        self.crear(archivo)

        texto = fila(self.pagina_el(4), archivo)

        self.assertIn(self.CAJON_1, texto)
        self.assertIn('Protegido por el corte del 01-12-2026 y 5 cortes más', texto)

    CORTES = [date(2026, 9, 15), date(2026, 10, 1), date(2026, 10, 15), date(2026, 11, 1),
              date(2026, 11, 15), date(2026, 12, 1)]

    def crear_un_respaldo_por_corte(self, sin=()):
        for corte in self.CORTES:
            if corte not in sin:
                self.crear(nombre(corte, '09-00-00'))
        for minuto in range(5):   # los cinco más recientes llenan el cajón 1
            self.crear(nombre(date(2026, 12, 3), f'10-0{minuto}-00'))

    def test_c3_un_solo_corte_protegido_se_dice_en_singular(self):
        self.crear_un_respaldo_por_corte()

        texto = fila(self.pagina_el(4), nombre(date(2026, 12, 1), '09-00-00'))

        self.assertIn('Protegido por el corte del 01-12-2026', texto)
        self.assertNotIn('cortes más', texto)
        self.assertNotIn('corte más', texto)
        self.assertNotIn(self.CAJON_1, texto)

    def test_c3_dos_cortes_protegidos_dicen_un_corte_mas(self):
        self.crear_un_respaldo_por_corte(sin=(date(2026, 11, 15),))   # el del 01-12 también cubre el 15-11

        texto = fila(self.pagina_el(4), nombre(date(2026, 12, 1), '09-00-00'))

        self.assertIn('Protegido por el corte del 01-12-2026 y 1 corte más', texto)

    def test_c3_emergencia_y_no_reconocidos_dicen_que_estan_fuera(self):
        emergencia = nombre(date(2026, 12, 3), prefijo='emergencia')
        ajeno = 'medicion_05-12-2026_10-00-00.sql'
        imposible = 'respaldo_31-02-2026_10-00-00.sql'
        for archivo in (emergencia, ajeno, imposible, nombre(date(2026, 12, 1))):
            self.crear(archivo)

        html = self.pagina_el(5)

        self.assertIn(self.EMERGENCIA, fila(html, emergencia))
        self.assertIn(self.FUERA, fila(html, ajeno))
        self.assertIn(self.FUERA, fila(html, imposible))
        self.assertNotIn(self.CAJON_1, fila(html, emergencia))
        self.assertNotIn(self.A_BORRAR, fila(html, ajeno))

    def test_c3_el_pie_explica_los_cajones_con_las_constantes_reales(self):
        self.crear(nombre(date(2026, 12, 1)))

        html = self.pagina_el(4)

        self.assertIn(str(utils.RESPALDOS_RECIENTES), html)
        self.assertIn(str(utils.DIAS_DE_PROTECCION), html)
        self.assertIn('no valida el contenido', html)


# ---------------------------------------------------------------------------
# C4 · Descarga correcta; C14 · lo mismo con emergencia_
# ---------------------------------------------------------------------------
class DescargaTests(RespaldosBase):
    def comprobar_descarga(self, archivo):
        _, contenido = self.crear(archivo)
        otros = [self.crear(nombre(date(2026, 11, dia)))[0] for dia in (1, 2)]
        antes, filas = instantanea(self.backups), conteos()

        with mock.patch.object(views.respaldos, 'registrar_evento') as evento:
            respuesta = self.client.get(self.ruta(archivo))
            entregado = self.cuerpo(respuesta)

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta['Content-Disposition'], f'attachment; filename="{archivo}"')
        self.assertEqual(entregado, contenido)
        self.assertIn('no-store', respuesta['Cache-Control'])
        self.assertTrue(respuesta.streaming)
        # Cero escrituras: la carpeta, los eventos y las filas quedan igual.
        self.assertEqual(instantanea(self.backups), antes)
        self.assertEqual(conteos(), filas)
        evento.assert_not_called()
        self.assertEqual(len(otros), 2)

    def test_c4_el_superusuario_descarga_un_respaldo(self):
        self.comprobar_descarga(nombre(date(2026, 12, 1), '10-20-30'))

    def test_c14_el_superusuario_descarga_un_emergencia(self):
        self.comprobar_descarga(nombre(date(2026, 12, 1), '10-20-30', prefijo='emergencia'))

    def test_c4_head_responde_las_mismas_cabeceras_sin_cuerpo_y_sin_escribir(self):
        archivo = nombre(date(2026, 12, 1), '10-20-30')
        self.crear(archivo)
        antes, filas = instantanea(self.backups), conteos()

        respuesta = self.client.head(self.ruta(archivo))
        entregado = self.cuerpo(respuesta)

        self.assertEqual(respuesta.status_code, 200)
        self.assertIn('attachment', respuesta['Content-Disposition'])
        self.assertIn('no-store', respuesta['Cache-Control'])
        self.assertEqual(entregado, b'')
        self.assertEqual(instantanea(self.backups), antes)
        self.assertEqual(conteos(), filas)

    def test_c14_head_de_un_emergencia(self):
        archivo = nombre(date(2026, 12, 1), '10-20-30', prefijo='emergencia')
        self.crear(archivo)

        respuesta = self.client.head(self.ruta(archivo))
        self.cuerpo(respuesta)

        self.assertEqual(respuesta.status_code, 200)
        self.assertIn('attachment', respuesta['Content-Disposition'])

    def test_c4_descargar_un_respaldo_vacio_o_ajeno_a_la_rotacion_tambien_funciona(self):
        # La descarga entrega lo que el listado muestra y tiene nombre válido; el tamaño no importa.
        archivo = nombre(date(2026, 12, 1), '10-20-30')
        self.crear(archivo, contenido=b'')

        respuesta = self.client.get(self.ruta(archivo))

        self.assertEqual(self.cuerpo(respuesta), b'')
        self.assertEqual(respuesta.status_code, 200)

    def test_c4_la_ruta_se_arma_con_el_nombre_del_listado(self):
        archivo = nombre(date(2026, 12, 1), '10-20-30')
        self.crear(archivo)
        otro = nombre(date(2026, 12, 2), '10-20-30')
        self.crear(otro)

        with mock.patch.object(views.respaldos, 'open', create=True, wraps=open) as abrir:
            respuesta = self.client.get(self.ruta(archivo))
            self.cuerpo(respuesta)

        abrir.assert_called_once()
        self.assertEqual(abrir.call_args.args[0], os.path.join(self.backups, archivo))


# ---------------------------------------------------------------------------
# C5 y C17 · Acceso
# ---------------------------------------------------------------------------
class DescargaAccesoTests(RespaldosBase):
    def setUp(self):
        super().setUp()
        self.respaldo = nombre(date(2026, 12, 1), '10-20-30')
        self.emergencia = nombre(date(2026, 12, 1), '10-20-30', prefijo='emergencia')
        self.contenidos = {archivo: self.crear(archivo)[1] for archivo in (self.respaldo, self.emergencia)}

    def comprobar_redireccion(self, respuesta, archivo):
        ruta = self.ruta(archivo)
        self.assertRedirects(respuesta, f'{LOGIN}?next={ruta}', fetch_redirect_response=False)
        self.assertNotIn(self.contenidos[archivo], respuesta.content)
        self.assertFalse(respuesta.streaming)

    def comprobar_403(self, respuesta, archivo):
        self.assertEqual(respuesta.status_code, 403)
        self.assertNotIn(self.contenidos[archivo], respuesta.content)
        self.assertFalse(respuesta.streaming)

    def test_c5_anonimo_va_al_acceso_y_usuario_comun_recibe_403_sin_el_archivo(self):
        for descripcion in ('anónimo', 'común'):
            self.client.logout()
            if descripcion == 'común':
                self.client.force_login(crear_usuario())
            for archivo in (self.respaldo, self.emergencia):
                for metodo in ('get', 'head'):
                    with self.subTest(usuario=descripcion, archivo=archivo, metodo=metodo):
                        respuesta = getattr(self.client, metodo)(self.ruta(archivo))
                        if descripcion == 'común':
                            self.comprobar_403(respuesta, archivo)   # 09-01 (D6)
                        else:
                            self.comprobar_redireccion(respuesta, archivo)

    def test_c17_el_post_da_405_al_superusuario_403_al_comun_y_lleva_al_anonimo_al_acceso(self):
        for archivo in (self.respaldo, self.emergencia):
            with self.subTest(archivo=archivo, quien='superusuario'):
                for metodo in ('post', 'put', 'delete', 'patch'):
                    respuesta = getattr(self.client, metodo)(self.ruta(archivo))
                    self.assertEqual(respuesta.status_code, 405)
                    self.assertNotIn(self.contenidos[archivo], respuesta.content)

        self.client.force_login(crear_usuario())
        for archivo in (self.respaldo, self.emergencia):
            with self.subTest(archivo=archivo, quien='común'):
                self.comprobar_403(self.client.post(self.ruta(archivo)), archivo)
        self.client.logout()
        for archivo in (self.respaldo, self.emergencia):
            with self.subTest(archivo=archivo, quien='anónimo'):
                self.comprobar_redireccion(self.client.post(self.ruta(archivo)), archivo)

    def test_c5_el_post_no_borra_ni_cambia_nada(self):
        antes = instantanea(self.backups)
        self.client.post(self.ruta(self.respaldo))
        self.assertEqual(instantanea(self.backups), antes)


# ---------------------------------------------------------------------------
# C6, C7, C15 · Todo lo inválido o inexistente da el mismo 404
# ---------------------------------------------------------------------------
class DescargaNombresInvalidosTests(RespaldosBase):
    @staticmethod
    def igual(respuesta):
        """(estado, cuerpo) de una respuesta sin el token CSRF, que cambia en cada petición."""
        return respuesta.status_code, re.sub(rb'(?<=value=")[A-Za-z0-9]{64}(?=")', b'TOKEN', respuesta.content)

    def referencia_404(self):
        """El 404 de un nombre válido que no existe: todos los demás fallos tienen que ser idénticos."""
        respuesta = self.client.get(self.ruta(nombre(date(2026, 1, 1), '00-00-01')))
        self.assertEqual(respuesta.status_code, 404)
        return respuesta

    def test_c6_c15_un_nombre_invalido_da_404_por_el_resolvedor_o_por_la_vista(self):
        # Con el listado vacío y con un respaldo real presente: ninguno cambia el resultado.
        self.crear(nombre(date(2026, 12, 1), '10-00-00'))
        self.crear(nombre(date(2026, 12, 1), '10-00-00', prefijo='emergencia'))
        referencia = self.referencia_404()
        for prefijo in ('respaldo', 'emergencia'):
            for malo in invalidos(prefijo) + AJENOS:
                with self.subTest(prefijo=prefijo, nombre=repr(malo)):
                    respuesta = self.client.get(self.ruta_cruda(malo))
                    self.assertEqual(respuesta.status_code, 404)
                    self.assertEqual(self.igual(respuesta), self.igual(referencia))

    def test_c6_c15_la_guarda_del_patron_actua_sola_aunque_el_listado_diga_que_existe(self):
        # El listado forzado incluye el nombre y `open` explota si se llega a abrir: solo el patrón lo frena.
        for prefijo in ('respaldo', 'emergencia'):
            for malo in invalidos(prefijo) + AJENOS:
                with self.subTest(prefijo=prefijo, nombre=repr(malo)):
                    self.pedir_directo(malo)

    def test_c6_la_vista_no_acepta_rutas_aunque_el_listado_las_incluya(self):
        for malo in ('../fuera.sql', '/etc/passwd', 'backups/respaldo_01-12-2026_10-00-00.sql',
                     'tmp/respaldo_01-12-2026_10-00-00.sql', '..\\respaldo_01-12-2026_10-00-00.sql'):
            with self.subTest(nombre=malo):
                self.pedir_directo(malo)

    def test_c6_un_archivo_fuera_de_backups_no_se_entrega_con_ninguna_ruta(self):
        secreto = os.path.join(self.carpeta, 'respaldo_01-12-2026_10-00-00.sql')
        with open(secreto, 'wb') as destino:
            destino.write(b'SECRETO')   # existe en BASE_DIR, pero no en backups/
        for intento in ('../respaldo_01-12-2026_10-00-00.sql', '..%2Frespaldo_01-12-2026_10-00-00.sql',
                        '%2e%2e/respaldo_01-12-2026_10-00-00.sql'):
            with self.subTest(intento=intento):
                respuesta = self.client.get(self.ruta_cruda(intento))
                self.assertEqual(respuesta.status_code, 404)
                self.assertNotIn(b'SECRETO', respuesta.content)

    def test_c6_el_nombre_con_salto_de_linea_no_sirve_al_archivo_que_si_existe(self):
        existente = nombre(date(2026, 12, 1), '10-00-00')
        _, contenido = self.crear(existente)

        respuesta = self.client.get(self.ruta_cruda(existente + '\n'))

        self.assertEqual(respuesta.status_code, 404)
        self.assertNotIn(contenido, respuesta.content)

    def test_c7_un_nombre_valido_que_no_existe_da_el_mismo_404_que_uno_invalido(self):
        referencia = self.referencia_404()
        for prefijo in ('respaldo', 'emergencia'):
            for inexistente in (nombre(date(2026, 12, 9), '10-00-00', prefijo=prefijo),
                                nombre(date(2020, 2, 29), '00-00-00', prefijo=prefijo)):
                with self.subTest(nombre=inexistente):
                    respuesta = self.client.get(self.ruta(inexistente))
                    self.assertEqual(self.igual(respuesta), self.igual(referencia))
                    self.assertEqual(self.client.head(self.ruta(inexistente)).status_code, 404)

    def test_c7_la_segunda_guarda_frena_un_nombre_valido_que_no_esta_en_el_listado(self):
        self.pedir_directo(nombre(date(2026, 12, 9)), listado=[])
        self.pedir_directo(nombre(date(2026, 12, 9), prefijo='emergencia'),
                           listado=[(nombre(date(2026, 12, 8)), 10)])

    def test_c8_un_directorio_con_nombre_de_respaldo_da_404(self):
        for prefijo in ('respaldo', 'emergencia'):
            carpeta = nombre(date(2026, 12, 1), '10-00-00', prefijo=prefijo)
            with self.subTest(nombre=carpeta):
                os.mkdir(os.path.join(self.backups, carpeta))
                respuesta = self.client.get(self.ruta(carpeta))
                self.assertEqual(respuesta.status_code, 404)

    def test_c8_un_enlace_simbolico_con_nombre_valido_da_404(self):
        objetivo = os.path.join(self.carpeta, 'fuera.sql')
        with open(objetivo, 'wb') as destino:
            destino.write(b'SECRETO')
        for prefijo in ('respaldo', 'emergencia'):
            enlace = nombre(date(2026, 12, 1), '10-00-00', prefijo=prefijo)
            try:
                os.symlink(objetivo, os.path.join(self.backups, enlace))
            except (OSError, NotImplementedError):
                self.skipTest('Este sistema no permite crear enlaces simbólicos sin privilegios (Windows).')
            with self.subTest(nombre=enlace):
                respuesta = self.client.get(self.ruta(enlace))
                self.assertEqual(respuesta.status_code, 404)
                self.assertNotIn(b'SECRETO', respuesta.content)

    def test_c9_un_respaldo_que_desaparece_entre_el_listado_y_la_apertura_da_404(self):
        for prefijo in ('respaldo', 'emergencia'):
            fantasma = nombre(date(2026, 12, 1), '10-00-00', prefijo=prefijo)   # el listado lo cree, el disco no
            with self.subTest(nombre=fantasma):
                with mock.patch.object(views.respaldos, 'listar_respaldos', return_value=[(fantasma, 10)]):
                    respuesta = self.client.get(self.ruta(fantasma))
                self.assertEqual(respuesta.status_code, 404)
                self.assertEqual(self.igual(respuesta), self.igual(self.referencia_404()))

    def test_c16_un_emergencia_que_desaparece_al_abrirlo_da_404_y_no_500(self):
        for prefijo in ('emergencia', 'respaldo'):
            archivo = nombre(date(2026, 12, 1), '10-00-00', prefijo=prefijo)
            self.crear(archivo)
            with self.subTest(nombre=archivo):
                with mock.patch.object(views.respaldos, 'open', create=True, side_effect=FileNotFoundError):
                    respuesta = self.client.get(self.ruta(archivo))
                self.assertEqual(respuesta.status_code, 404)
                self.assertEqual(self.igual(respuesta), self.igual(self.referencia_404()))

    def test_c11_un_nombre_con_forma_valida_pero_de_otro_prefijo_da_404(self):
        for ajeno in ('medicion_01-12-2026_10-00-00.sql', 'copia_01-12-2026_10-00-00.sql',
                      'Emergencia_01-12-2026_10-00-00.sql', 'EMERGENCIA_01-12-2026_10-00-00.sql'):
            _, contenido = self.crear(ajeno)
            with self.subTest(nombre=ajeno):
                respuesta = self.client.get(self.ruta(ajeno))
                self.assertEqual(respuesta.status_code, 404)
                self.assertNotIn(contenido, respuesta.content)


# ---------------------------------------------------------------------------
# C10 · Una línea INFO
# ---------------------------------------------------------------------------
class DescargaRegistroTests(RespaldosBase):
    def test_c10_una_linea_info_con_el_nombre_el_metodo_la_ruta_y_el_usuario(self):
        archivo = nombre(date(2026, 12, 1), '10-20-30', prefijo='emergencia')
        self.crear(archivo)

        with self.assertLogs('pedidos.views', 'INFO') as registro:
            self.cuerpo(self.client.get(self.ruta(archivo)))

        self.assertEqual(len(registro.records), 1)
        linea = registro.records[0]
        self.assertEqual(linea.levelno, logging.INFO)
        self.assertIn(archivo, linea.getMessage())
        self.assertNotIn(self.carpeta, linea.getMessage())   # sin rutas del servidor
        solicitud = linea.request                             # de ahí el filtro saca método, ruta y usuario
        self.assertEqual((solicitud.method, solicitud.path), ('GET', self.ruta(archivo)))
        self.assertEqual(solicitud.user.pk, self.superusuario.pk)

    def test_c10_un_nombre_rechazado_no_deja_la_linea_de_descarga(self):
        with self.assertNoLogs('pedidos.views', 'INFO'):
            self.client.get(self.ruta(nombre(date(2026, 12, 9))))
            self.client.get(self.ruta_cruda('respaldo_01-12-2026_10-00-00.sql\n'))


# ---------------------------------------------------------------------------
# C12 · La plantilla
# ---------------------------------------------------------------------------
class PlantillaTests(RespaldosBase):
    def test_c12_descargar_es_un_enlace_de_lectura_y_generar_sigue_siendo_un_formulario_post(self):
        respaldo = nombre(date(2026, 12, 1))
        emergencia = nombre(date(2026, 12, 2), prefijo='emergencia')
        ajeno = 'medicion_05-12-2026_10-00-00.sql'
        for archivo in (respaldo, emergencia, ajeno):
            self.crear(archivo)

        html = self.pagina()

        self.assertIn(f'<a href="{self.ruta(respaldo)}"', html)
        self.assertIn(f'<a href="{self.ruta(emergencia)}"', html)
        self.assertNotIn(RUTA_DESCARGA + ajeno, html)           # lo que no se descarga no tiene enlace
        self.assertNotIn(f'action="{self.ruta(respaldo)}"', html)   # la descarga no es un formulario
        self.assertIn('<form method="post" action="/base_datos/respaldar_bd/accion/"', html)
        self.assertIn('name="csrfmiddlewaretoken"', html)
        self.assertNotIn('href="/base_datos/respaldar_bd/accion/"', html)

    def test_c12_el_enlace_de_descarga_lleva_el_nombre_del_archivo_en_su_texto_accesible(self):
        archivo = nombre(date(2026, 12, 1))
        self.crear(archivo)

        html = self.pagina()

        enlace = re.search(rf'<a href="{re.escape(self.ruta(archivo))}"[^>]*>', html)
        self.assertIsNotNone(enlace)
        self.assertIn(f'aria-label="Descargar {archivo}"', enlace.group(0))


# ---------------------------------------------------------------------------
# C13 · Consultas
# ---------------------------------------------------------------------------
class ConsultasTests(RespaldosBase):
    def test_c13_respaldar_bd_hace_cinco_consultas_propias_y_no_crecen_con_los_archivos(self):
        # Sesión y usuario (2) + 4 conteos de las tarjetas + 1 de eventos = 7. Antes de la 06-04: 6.
        for cantidad in (1, 9):
            with self.subTest(archivos=cantidad):
                for dia in range(1, cantidad + 1):
                    self.crear(nombre(date(2026, 10, dia)))
                with CaptureQueriesContext(connection) as consultas:
                    self.assertEqual(self.client.get(PAGINA).status_code, 200)
                self.assertEqual(len(consultas), 7, [c['sql'][:80] for c in consultas.captured_queries])

    def test_c13_la_lista_no_escribe_nada(self):
        self.crear(nombre(date(2026, 12, 1)))
        antes, filas = instantanea(self.backups), conteos()

        self.client.get(PAGINA)

        self.assertEqual(instantanea(self.backups), antes)
        self.assertEqual(conteos(), filas)


# ---------------------------------------------------------------------------
# C18 · La rotación no cambia (D5)
# ---------------------------------------------------------------------------
class RotacionNoCambiaTests(RespaldosBase):
    HOY = date(2026, 12, 4)

    def test_c18_listar_respaldos_entrega_el_emergencia_y_la_clasificacion_lo_ignora(self):
        emergencia = nombre(date(2026, 12, 3), prefijo='emergencia')
        reciente = nombre(date(2026, 12, 4))
        self.crear(emergencia)
        self.crear(reciente)

        listado = {archivo for archivo, _ in utils.listar_respaldos(self.backups)}
        clasificacion = utils.clasificar_respaldos(utils.listar_respaldos(self.backups), self.HOY)

        self.assertEqual(listado, {emergencia, reciente})          # la segunda guarda lo ve
        self.assertIn(emergencia, clasificacion.ignorados)
        for cajon in (clasificacion.cajon_1, clasificacion.cajon_2, clasificacion.a_borrar):
            self.assertNotIn(emergencia, cajon)

    def test_c18_rotar_no_borra_el_emergencia_y_descargarlo_no_lo_mueve(self):
        emergencia = nombre(date(2026, 12, 3), prefijo='emergencia')
        self.crear(emergencia)
        for dia in range(1, 9):
            self.crear(nombre(date(2026, 11, dia)))
        antes = instantanea(self.backups)[emergencia]

        self.cuerpo(self.client.get(self.ruta(emergencia)))
        utils.limpiar_backups_antiguos(self.backups, hoy=self.HOY)

        self.assertIn(emergencia, os.listdir(self.backups))
        self.assertEqual(instantanea(self.backups)[emergencia], antes)
