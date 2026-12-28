"""Veredicto de «Estadísticas de la base de datos» (iteración 15-07, etapa A).

La tabla se evalúa de arriba abajo y gana la primera fila que se cumple. Aquí se revisa el contexto que
recibe la plantilla; la pantalla todavía no lo muestra (etapa B).

Datos ficticios: carpeta temporal como `BASE_DIR` y medición del disco reemplazada; nunca se abre un
`backups/` real.
"""
from unittest import mock

from .test_pantalla_bd import HOY, PantallaBase, medicion, nombre
from . import factorias

RESPALDAR = {'nivel': 'rojo', 'titulo': 'Hay que respaldar',
             'frase': 'No hay un respaldo reciente. Genera uno ahora.'}
POCO_ESPACIO = {'nivel': 'rojo', 'titulo': 'Queda poco espacio',
                'frase': 'El disco está en nivel crítico. Revisa el detalle antes de subir más archivos.'}
REVISAR_ESPACIO = {'nivel': 'amarillo', 'titulo': 'Conviene revisar el espacio',
                   'frase': 'El disco va pasando el nivel de atención. Todavía no es urgente.'}
FALTA_INFORMACION = {'nivel': 'amarillo', 'titulo': 'Falta información',
                     'frase': 'No se pudo medir todo. Revisa el detalle.'}


def todo_en_orden(cuando):
    return {'nivel': 'normal', 'titulo': 'Todo en orden',
            'frase': f'Queda espacio de sobra, el último respaldo es de {cuando} '
                     'y la mantención diaria está corriendo.'}


DISCO_ROJO = dict(nivel='rojo', porcentaje=90.0, usado=483_183_820)
DISCO_AMARILLO = dict(nivel='amarillo', porcentaje=72.0, usado=386_547_056)
MEDICION_INCOMPLETA = dict(completa=False, nivel=None, porcentaje=12.0, usado=64_424_509)
SIN_BASE_FIJA = dict(base_fija=None, usado=None, porcentaje=None, nivel=None)


class VeredictoTests(PantallaBase):
    def veredicto(self, **disco):
        with mock.patch('pedidos.disco.medir_disco', return_value=medicion(**disco)):
            respuesta = self.abrir()
        self.assertEqual(respuesta.status_code, 200)
        return respuesta.context['veredicto']

    def mantencion_de_hoy(self):
        self.fila(factorias.momento_chile(2026, 12, 6, 9))

    # Primera fila: sin respaldo reconocido, o más de 16 días sin uno.
    def test_sin_ningun_respaldo_hay_que_respaldar(self):
        self.mantencion_de_hoy()
        self.assertEqual(self.veredicto(), RESPALDAR)

    def test_con_17_dias_sin_respaldo_hay_que_respaldar(self):
        self.mantencion_de_hoy()
        self.respaldo(nombre(19, 11, 2026))
        self.assertEqual(self.veredicto(), RESPALDAR)

    def test_con_16_dias_todavia_esta_en_orden(self):
        self.mantencion_de_hoy()
        self.respaldo(nombre(20, 11, 2026))
        self.assertEqual(self.veredicto(), todo_en_orden('hace 16 días'))

    # Segunda y tercera fila: el disco.
    def test_disco_en_rojo(self):
        self.mantencion_de_hoy()
        self.respaldo(nombre(6, 12, 2026))
        self.assertEqual(self.veredicto(**DISCO_ROJO), POCO_ESPACIO)

    def test_disco_en_amarillo(self):
        self.mantencion_de_hoy()
        self.respaldo(nombre(6, 12, 2026))
        self.assertEqual(self.veredicto(**DISCO_AMARILLO), REVISAR_ESPACIO)

    # Cuarta fila: cada una de sus tres condiciones por separado.
    def test_medicion_incompleta(self):
        self.mantencion_de_hoy()
        self.respaldo(nombre(6, 12, 2026))
        self.assertEqual(self.veredicto(**MEDICION_INCOMPLETA), FALTA_INFORMACION)

    def test_sin_base_fija(self):
        self.mantencion_de_hoy()
        self.respaldo(nombre(6, 12, 2026))
        self.assertEqual(self.veredicto(**SIN_BASE_FIJA), FALTA_INFORMACION)

    def test_sin_registros_de_mantencion(self):
        self.respaldo(nombre(6, 12, 2026))
        self.assertEqual(self.veredicto(), FALTA_INFORMACION)

    # Quinta fila: el texto según la antigüedad del respaldo.
    def test_todo_en_orden_dice_hoy_ayer_o_hace_n_dias(self):
        self.mantencion_de_hoy()
        # Del más antiguo al más reciente: el último escrito es el que manda.
        for dia, cuando in ((1, 'hace 5 días'), (4, 'hace 2 días'), (5, 'ayer'), (6, 'hoy')):
            with self.subTest(cuando=cuando):
                self.respaldo(nombre(dia, 12, 2026))
                self.assertEqual(self.veredicto(), todo_en_orden(cuando))

    # Precedencia: gana la primera fila que se cumple.
    def test_rojo_gana_a_amarillo(self):
        self.mantencion_de_hoy()
        self.respaldo(nombre(19, 11, 2026))
        self.assertEqual(self.veredicto(**DISCO_AMARILLO), RESPALDAR)

    def test_el_respaldo_va_antes_que_el_disco_en_rojo(self):
        self.mantencion_de_hoy()
        self.assertEqual(self.veredicto(**DISCO_ROJO), RESPALDAR)

    def test_el_disco_va_antes_que_la_falta_de_informacion(self):
        self.respaldo(nombre(6, 12, 2026))                # sin registros de mantención
        for disco, esperado in ((DISCO_ROJO, POCO_ESPACIO), (DISCO_AMARILLO, REVISAR_ESPACIO)):
            with self.subTest(nivel=disco['nivel']):
                self.assertEqual(self.veredicto(**disco), esperado)

    # RDA-026: un día sin mantención significa que nadie abrió el panel.
    def test_un_dia_sin_mantencion_no_cambia_el_veredicto(self):
        self.fila(factorias.momento_chile(2026, 12, 1, 9))
        self.fila(factorias.momento_chile(2026, 12, 3, 9))     # ni ayer ni hoy
        self.respaldo(nombre(6, 12, 2026))
        with mock.patch('pedidos.disco.medir_disco', return_value=medicion()):
            contexto = self.abrir(HOY).context
        self.assertEqual(contexto['mantencion']['sin_fila'], 3)
        self.assertEqual(contexto['veredicto'], todo_en_orden('hoy'))
