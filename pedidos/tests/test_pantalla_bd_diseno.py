"""Diseño de «Estadísticas de la base de datos» (iteración 15-07, etapa B).

Lo que se puede comprobar en el HTML: el veredicto arriba, las tres preguntas, los cuatro `<details>`, el gráfico
con el valor sobre cada barra y que ningún texto de la 06-04 se perdió. Las cifras las prueba `test_pantalla_bd`.

Datos ficticios: carpeta temporal como `BASE_DIR` y medición del disco reemplazada.
"""
import re
from unittest import mock

from django.test import SimpleTestCase, override_settings

from pedidos import base_datos

from . import factorias
from .test_pantalla_bd import PantallaBase, medicion, nombre, seccion

SECCIONES = ('disco', 'respaldo', 'mantencion', 'tamano', 'tablas', 'grafico', 'pie')
SIN_BASE_FIJA = dict(base_fija=None, usado=None, porcentaje=None, nivel=None)


def veredicto_de(html):
    hallado = re.search(r'<section[^>]*data-veredicto="(\w+)".*?</section>', html, re.DOTALL)
    if hallado is None:
        raise AssertionError('La pantalla no tiene el veredicto.')
    return hallado.group(1), hallado.group(0)


class _Diseno(PantallaBase):
    def pagina(self, **disco):
        with mock.patch('pedidos.disco.medir_disco', return_value=medicion(**disco)):
            return self.html()

    def con_datos(self):
        """Respaldo de hoy, una fila del mes anterior y la de hoy."""
        self.respaldo(nombre(6, 12, 2026, hora='08-00-00'))
        self.fila(factorias.momento_chile(2026, 11, 30, 22), tamano='2.20', pedidos=100)
        self.fila(factorias.momento_chile(2026, 12, 6, 9, 5), tamano='2.50', pedidos=107)


class VeredictoEnPantallaTests(_Diseno):
    def comprobar(self, html, nivel, titulo, icono):
        hallado, bloque = veredicto_de(html)
        self.assertEqual(hallado, nivel)
        self.assertIn(titulo, bloque)
        self.assertIn(f'data-icono="{icono}"', bloque)
        self.assertRegex(bloque, r'(?s)<a href="/base_datos/respaldar_bd/".*?Ver los respaldos\s*</a>')
        self.assertLess(html.index('data-veredicto='), html.index('<section id="disco"'))

    def test_normal(self):
        self.con_datos()
        self.comprobar(self.pagina(), 'normal', 'Todo en orden', 'check-circle')

    def test_atencion(self):
        self.con_datos()
        self.comprobar(self.pagina(nivel='amarillo', porcentaje=72.0, usado=386_547_056),
                       'amarillo', 'Conviene revisar el espacio', 'warning')

    def test_critico(self):
        self.comprobar(self.pagina(), 'rojo', 'Hay que respaldar', 'error')


class TresPreguntasTests(_Diseno):
    def test_cada_pregunta_con_su_cifra_grande(self):
        self.con_datos()
        html = self.pagina()
        for identificador, pregunta, cifra in (
                ('disco', '¿Queda espacio en el disco?', '40,2 % usado'),
                ('respaldo', '¿Está respaldada la información?', 'Hoy, 08:00'),
                ('mantencion', '¿Se está haciendo la mantención?', 'Hoy, 09:05')):
            with self.subTest(seccion=identificador):
                texto = seccion(html, identificador)
                self.assertIn(pregunta, texto)
                self.assertIn(cifra, texto)

    def test_con_mas_de_un_dia_la_cifra_no_lleva_hora(self):
        self.respaldo(nombre(1, 12, 2026))
        texto = seccion(self.pagina(), 'respaldo')
        self.assertIn('Hace 5 días', texto)
        self.assertNotIn('Hace 5 días,', texto)
        self.assertIn('Se avisa si pasan más de 16 días sin uno nuevo.', texto)

    def test_los_rotulos_de_la_barra_solo_salen_con_nivel(self):
        con_nivel = seccion(self.pagina(), 'disco')
        self.assertIn('Atención 70 %', con_nivel)
        self.assertIn('Crítico', con_nivel)
        sin_nivel = seccion(self.pagina(**SIN_BASE_FIJA), 'disco')
        self.assertNotIn('Atención', sin_nivel)
        self.assertNotIn('Crítico', sin_nivel)


class FraseDeMantencionTests(SimpleTestCase):
    def test_cada_caso(self):
        casos = (
            (0, 0, 'Es el primer día con registro de mantención.'),
            (0, 1, 'Ayer la mantención corrió.'),
            (0, 30, 'La mantención corrió cada uno de los últimos 30 días.'),
            (5, 30, 'En 5 de los últimos 30 días nadie abrió el panel, y por eso no corrió. No es una falla.'),
            (1, 16, 'En 1 de los últimos 16 días nadie abrió el panel, y por eso no corrió. No es una falla.'),
        )
        for sin_fila, considerados, frase in casos:
            with self.subTest(sin_fila=sin_fila, considerados=considerados):
                self.assertEqual(base_datos.frase_de_mantencion(sin_fila, considerados), frase)


class EstructuraTests(_Diseno):
    def test_cuatro_detalles_nativos_con_el_del_disco_abierto(self):
        self.con_datos()
        pie = seccion(self.pagina(), 'pie')
        detalles = re.findall(r'<details\b([^>]*)>(.*?)</details>', pie, re.DOTALL)
        titulos = ('Cómo se calcula el uso del disco', 'Tamaño de la base, mes a mes',
                   'Qué significan las fechas de respaldo y mantención', 'Qué no comprueba esta pantalla')
        self.assertEqual(len(detalles), 4)
        for (atributos, cuerpo), titulo in zip(detalles, titulos):
            with self.subTest(titulo=titulo):
                self.assertRegex(cuerpo, rf'(?s)<summary\b.*?{titulo}.*?</summary>')
        self.assertEqual([bool(re.search(r'\sopen\b', atributos)) for atributos, _ in detalles],
                         [True, False, False, False])

    def test_las_secciones_no_se_anidan_y_cada_identificador_esta_una_vez(self):
        self.con_datos()
        html = self.pagina()
        abiertas = 0
        for etiqueta in re.findall(r'<section\b|</section>', html):
            abiertas += 1 if etiqueta == '<section' else -1
            self.assertIn(abiertas, (0, 1), 'hay una sección dentro de otra')
        for identificador in SECCIONES:
            with self.subTest(identificador=identificador):
                self.assertEqual(html.count(f'<section id="{identificador}"'), 1)

    def test_sin_estilos_en_linea_ni_animaciones(self):
        self.con_datos()
        html = self.pagina()
        contenido = html[html.index('<main'):html.index('</main>')]
        for prohibido in (' style=', '<style', 'animate-'):
            with self.subTest(prohibido=prohibido):
                self.assertNotIn(prohibido, contenido)

    @override_settings(DEBUG=True)
    def test_el_aviso_de_desarrollo_va_arriba_y_fuera_de_los_bloques_cerrados(self):
        self.con_datos()
        html = self.pagina()
        self.assertIn('entorno de desarrollo (DEBUG activo)', seccion(html, 'entorno'))
        self.assertLess(html.index('<section id="entorno"'), html.index('data-veredicto='))
        self.assertLess(html.index('<section id="entorno"'), html.index('<details'))


class GraficoTests(_Diseno):
    def test_el_valor_va_sobre_cada_barra_y_no_hay_eje(self):
        self.con_datos()
        html = self.pagina()
        grafico = seccion(html, 'grafico')
        self.assertRegex(grafico, r'<text[^>]*>2,20</text>')
        self.assertRegex(grafico, r'<text[^>]*>2,50</text>')
        self.assertEqual(grafico.count('<line'), 1)          # solo la base de las barras
        self.assertEqual(len(re.findall(r'<text[^>]*>\d+,\d</text>', grafico)), 0)     # la escala tenía 1 decimal
        self.assertIn('Diciembre va en curso.', html)

    def test_solo_el_mes_en_curso_va_en_amarillo(self):
        self.con_datos()
        grafico = seccion(self.pagina(), 'grafico')
        barras = dict(re.findall(r'<rect data-mes="([\d-]+)"[^>]*class="([^"]*)"', grafico))
        self.assertIn('fill-marca', barras['2026-12'])
        self.assertNotIn('fill-marca', barras['2026-11'])

    def test_sin_registros_del_mes_no_dice_que_va_en_curso(self):
        self.fila(factorias.momento_chile(2026, 11, 30, 22), tamano='2.20')
        self.assertNotIn('va en curso', self.pagina())


class NadaSePierdeTests(_Diseno):
    """Los textos fijos de la 06-04 (lista de la bitácora 15-07), palabra por palabra."""

    TEXTOS = (
        'Cuánto disco queda, cuál es el último respaldo, si la mantención diaria está corriendo y cuánto crece '
        'la base.',
        'Uso del disco',
        'Las marcas verticales son los umbrales: amarillo desde 70 % y rojo desde 85 %.',
        'Respaldos', 'Imágenes', 'De ellas, referencias', 'Total medido', 'Base fija (código, entorno y caché)',
        'Medido en 0,012 s.',
        'La base fija es la de producción: fuera de producción el porcentaje y el nivel no describen ningún '
        'disco real.',
        'Último respaldo', 'Último respaldo reconocido, por la fecha de su nombre.', 'Corte vigente:',
        'Ver los respaldos del servidor',
        'Última mantención', 'Días sin fila en los últimos 30 días (sin contar hoy):',
        'Un día sin fila significa que nadie abrió el panel ese día; no es un fallo.',
        'La fila se crea al empezar la mantención: prueba que empezó, no que la purga y el respaldo terminaron '
        'bien.',
        'Tamaño de la base', 'Datos más índices, según la última mantención.', 'Crecimiento del mes',
        'Frente al último registro del mes anterior.',
        'Filas por tabla', 'no se cuentan en vivo.', '>Tabla</th>', '>Filas</th>', '>Cambio en el mes</th>',
        'Tamaño de la base por mes (MiB)',
        'El último registro de cada mes de Chile, hasta 12 meses. El mes en curso es parcial.',
        'Los mismos valores del gráfico, mes a mes', '>Tamaño (MiB)</th>', '>Cambio (MiB)</th>',
        'El uso del disco es estimado: suma lo que miden los respaldos y las imágenes más una base fija (código, '
        'entorno y caché). La base de datos MySQL no cuenta contra la cuota.',
        'El nivel solo vale en producción.',
        'Las cifras de tamaño y de filas son las de la última mantención del día indicado.',
        'El último respaldo se toma de la fecha de su nombre. Esta pantalla no comprueba que el archivo sirva: '
        'eso lo hace el procedimiento de verificación de respaldos.',
    )

    def test_cada_texto_sigue_en_la_pantalla(self):
        self.con_datos()
        html = re.sub(r'\s+', ' ', self.pagina())
        for texto in self.TEXTOS:
            with self.subTest(texto=texto[:50]):
                self.assertIn(texto, html)
