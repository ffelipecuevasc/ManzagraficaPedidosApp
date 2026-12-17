"""Script versionado `scripts/diagnostico/resumir_medicion_navegador.py` (08-01, paso 5; S8).

**G3.** El resumidor, con archivos de ejemplo escritos por la prueba (en el formato exacto que devuelve el
script de M8): calcula bien la mediana y el rango (con cinco valores y con un número par), cuenta «n con
quietud / n total», deja fuera del «listo» las cargas que alcanzaron el tope y reconstruye el peso en frío
contando cada URL una vez. Son `SimpleTestCase`: el resumidor no usa Django ni la base, y la prueba lo exige.
"""
import contextlib
import importlib.util
import io
import json
import tempfile
from pathlib import Path

from django.test import SimpleTestCase

RUTA_SCRIPT = Path(__file__).resolve().parents[2] / 'scripts' / 'diagnostico' / 'resumir_medicion_navegador.py'
LOCAL = '127.0.0.1:8001'


def cargar_script():
    spec = importlib.util.spec_from_file_location('resumir_medicion_navegador', RUTA_SCRIPT)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def recurso(host, ruta, red=0, comprimido=0, descomprimido=0, fin=100.0, estado=200, tipo='script'):
    return {'host': host, 'ruta': ruta, 'tipo': tipo, 'estado': estado, 'red': red, 'comprimido': comprimido,
            'descomprimido': descomprimido, 'fin': fin}


def carga(ttfb=10, fcp=100, lcp=150, dcl=200, cargado=300, listo=None, quietud=True, cls=0, recursos=(),
          estado_documento=200, doc=(1000, 900, 3000)):
    """Una carga con la forma que devuelve el script de M8 (los campos que usa el resumidor y algunos más)."""
    return {
        'agente': 'Edge de ejemplo', 'ancho': 1280, 'esquema': 'oscuro', 'claseDark': True, 'conexion': None,
        'quietud': quietud, 'esperaMs': 2100 if quietud else 15000, 'topeMs': 15000,
        'navegacion': {'estado': estado_documento, 'ttfb': ttfb, 'dcl': dcl, 'carga': cargado,
                       'red': doc[0], 'comprimido': doc[1], 'descomprimido': doc[2]},
        'pintura': {'first-paint': fcp - 5, 'first-contentful-paint': fcp},
        'lcp': lcp, 'cls': cls, 'listo': cargado if listo is None else listo,
        'ultimoRecurso': None, 'recursos': list(recursos),
    }


def escribir(carpeta, nombre, contenido):
    texto = contenido if isinstance(contenido, str) else json.dumps(contenido)
    (Path(carpeta) / nombre).write_text(texto, encoding='utf-8')


class FuncionesPurasTests(SimpleTestCase):
    def setUp(self):
        self.script = cargar_script()

    def test_nombre_de_archivo(self):
        p = self.script.parsear_nombre
        self.assertEqual(p('m-V1-oscuro-tibia-3.json'),
                         {'vista': 'V1', 'modo': 'oscuro', 'estado': 'tibia', 'n': 3, 'tanda': 1})
        self.assertEqual(p('m-R-claro-fria-2-r2.json'),
                         {'vista': 'R', 'modo': 'claro', 'estado': 'fria', 'n': 2, 'tanda': 2})
        for malo in ('m-V5-claro-tibia-1.json', 'm-V1-gris-tibia-1.json', 'm-V1-claro-tibia.json',
                     'captura.png', 'm-V1-claro-tibia-1.txt', 'x-m-V1-claro-tibia-1.json'):
            with self.subTest(nombre=malo):
                self.assertIsNone(p(malo))

    def test_mediana_y_rango_con_cinco_valores(self):
        self.assertEqual(self.script.mediana_rango([300, 100, 120, 110, 105]), (110, 100, 300))

    def test_mediana_y_rango_con_un_numero_par(self):
        self.assertEqual(self.script.mediana_rango([40, 10, 30, 20]), (25, 10, 40))

    def test_mediana_y_rango_con_un_valor_y_sin_valores(self):
        self.assertEqual(self.script.mediana_rango([7]), (7, 7, 7))
        self.assertIsNone(self.script.mediana_rango([]))

    def test_la_mediana_no_se_deja_arrastrar_por_una_corrida_rara(self):
        self.assertEqual(self.script.mediana_rango([100, 101, 102, 103, 9000])[0], 102)

    def test_lectura_de_la_salida_en_varios_formatos(self):
        original = carga(fcp=123)
        formatos = {
            'json limpio': json.dumps(original),
            'json dentro de un texto': json.dumps(json.dumps(original)),
            'bloque de codigo': '### Result\n```json\n' + json.dumps(original, indent=2) + '\n```\n',
            'con BOM': '﻿' + json.dumps(original),
        }
        for nombre, texto in formatos.items():
            with self.subTest(formato=nombre):
                self.assertEqual(self.script.leer_carga(texto)['pintura']['first-contentful-paint'], 123)

    def test_lectura_de_un_archivo_que_no_es_una_carga(self):
        for texto in ('', 'hola', '[1, 2]', '{"otra": "cosa"}'):
            with self.subTest(texto=texto):
                with self.assertRaises(ValueError):
                    self.script.leer_carga(texto)

    def test_carga_valida_o_descartada(self):
        v = self.script.motivo_descarte
        self.assertIsNone(v(carga()))
        self.assertIn('documento', v(carga(estado_documento=500)))
        self.assertIn('404', v(carga(recursos=[recurso('cdn.jsdelivr.net', '/a.js', estado=404)])))
        # `estado` 0 es lo normal en un recurso de otro dominio sin Timing-Allow-Origin: no es un fallo.
        self.assertIsNone(v(carga(recursos=[recurso('cdn.jsdelivr.net', '/a.js', estado=0)])))

    def test_formato_de_numeros(self):
        self.assertEqual(self.script.formato_ms(110), '110')
        self.assertEqual(self.script.formato_ms(25.0), '25')
        self.assertEqual(self.script.formato_ms(110.5), '110,5')
        self.assertEqual(self.script.formato_ms(None), '—')
        self.assertEqual(self.script.formato_kb(1500), '1,5')
        self.assertEqual(self.script.formato_kb(400_000), '400,0')
        self.assertEqual(self.script.formato_kb(1_234_567), '1.234,6')


class TablaTibiaTests(SimpleTestCase):
    def setUp(self):
        self.script = cargar_script()
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)

    def escribir_celda(self, vista, modo, cargas, estado='tibia'):
        for n, c in enumerate(cargas, start=1):
            escribir(self.dir.name, f'm-{vista}-{modo}-{estado}-{n}.json', c)

    def resumen(self, **kwargs):
        return '\n'.join(self.script.resumir(Path(self.dir.name), **kwargs))

    def test_mediana_y_rango_de_cinco_cargas_en_la_tabla_a(self):
        fcps = [100, 120, 110, 300, 105]
        self.escribir_celda('V1', 'oscuro', [carga(fcp=f) for f in fcps])
        texto = self.resumen()
        fila = next(linea for linea in texto.splitlines() if linea.startswith('| V1 Detalle de pedido | oscuro'))
        self.assertIn('110 (100–300)', fila)        # FCP: mediana y mín–máx
        self.assertIn('5/5', fila)                  # cargas con quietud / cargas totales
        self.assertNotIn('no estable', fila)

    def test_mediana_con_un_numero_par_de_cargas(self):
        self.escribir_celda('V2', 'claro', [carga(fcp=f) for f in (10, 20, 30, 40)])
        fila = next(linea for linea in self.resumen().splitlines() if linea.startswith('| V2 Listado de pedidos | claro'))
        self.assertIn('25 (10–40)', fila)
        self.assertIn('4/4', fila)

    def test_una_carga_con_tope_no_entra_en_la_mediana_de_listo_pero_si_en_las_demas(self):
        cargas = [carga(fcp=100, listo=1000), carga(fcp=100, listo=1100), carga(fcp=100, listo=1200),
                  carga(fcp=100, listo=1300), carga(fcp=900, listo=9999, quietud=False)]
        self.escribir_celda('V3', 'claro', cargas)
        fila = next(linea for linea in self.resumen().splitlines() if linea.startswith('| V3 Trabajo Semanal | claro'))
        self.assertIn('1150 (1000–1300)', fila)     # «listo» sin la carga del tope
        self.assertNotIn('9999', fila)
        self.assertIn('4/5', fila)
        self.assertNotIn('no estable', fila)        # una sola carga con tope no basta
        self.assertIn('100 (100–900)', fila)        # el FCP sí cuenta la carga con tope

    def test_mas_de_una_carga_con_tope_marca_la_celda_no_estable(self):
        cargas = [carga(listo=1000), carga(listo=1100), carga(listo=1200, quietud=False),
                  carga(listo=9000, quietud=False), carga(listo=1300)]
        self.escribir_celda('V4', 'oscuro', cargas)
        fila = next(linea for linea in self.resumen().splitlines() if linea.startswith('| V4 Nuevo pedido | oscuro'))
        self.assertIn('3/5', fila)
        self.assertIn('no estable', fila)

    def test_celda_sin_ninguna_carga_con_quietud_dice_sin_dato_y_no_inventa(self):
        self.escribir_celda('V1', 'claro', [carga(listo=9000, quietud=False) for _ in range(2)])
        fila = next(linea for linea in self.resumen().splitlines() if linea.startswith('| V1 Detalle de pedido | claro'))
        self.assertIn('0/2', fila)
        self.assertIn('—', fila)

    def test_ruido_mayor_a_la_mitad_de_la_mediana_se_avisa_y_el_normal_no(self):
        self.escribir_celda('V1', 'claro', [carga(fcp=f) for f in (100, 100, 100, 100, 400)])    # (400-100)/100 = 3
        self.escribir_celda('V2', 'claro', [carga(fcp=f) for f in (100, 101, 102, 103, 104)])
        texto = self.resumen()
        self.assertIn('V1 Detalle de pedido · claro · tibia', texto.split('Ruido')[1])
        self.assertNotIn('V2 Listado de pedidos · claro · tibia', texto.split('Ruido')[1])

    def test_el_calentamiento_no_cuenta(self):
        escribir(self.dir.name, 'm-V1-claro-tibia-0.json', carga(fcp=9999))
        self.escribir_celda('V1', 'claro', [carga(fcp=100)] * 5)
        fila = next(linea for linea in self.resumen().splitlines() if linea.startswith('| V1 Detalle de pedido | claro'))
        self.assertIn('100 (100–100)', fila)
        self.assertNotIn('9999', fila)

    def test_una_carga_descartada_queda_fuera_y_se_lista(self):
        cargas = [carga(fcp=100) for _ in range(4)] + [carga(fcp=7777, estado_documento=500)]
        self.escribir_celda('V1', 'claro', cargas)
        texto = self.resumen()
        fila = next(linea for linea in texto.splitlines() if linea.startswith('| V1 Detalle de pedido | claro'))
        self.assertNotIn('7777', fila)
        self.assertIn('4/4', fila)
        self.assertIn('m-V1-claro-tibia-5.json', texto.split('descartadas')[1])

    def test_una_segunda_tanda_se_informa_aparte_y_no_se_promedia(self):
        self.escribir_celda('V1', 'claro', [carga(fcp=100)] * 5)
        for n in range(1, 6):
            escribir(self.dir.name, f'm-V1-claro-tibia-{n}-r2.json', carga(fcp=500))
        filas = [linea for linea in self.resumen().splitlines() if linea.startswith('| V1 Detalle de pedido | claro')]
        self.assertEqual(len(filas), 2)
        self.assertTrue(any('100 (100–100)' in f and 'tanda 1' in f for f in filas))
        self.assertTrue(any('500 (500–500)' in f and 'tanda 2' in f for f in filas))

    def test_t_tailwind_es_el_fin_del_recurso_de_tailwind_y_no_aplica_sin_el(self):
        con = carga(recursos=[recurso('cdn.tailwindcss.com', '/', fin=480.0), recurso(LOCAL, '/static/a.css', fin=90.0)])
        sin = carga(recursos=[recurso(LOCAL, '/static/a.css', fin=90.0)])
        self.assertEqual(self.script.metricas_carga(con)['t_tailwind'], 480.0)
        self.assertIsNone(self.script.metricas_carga(sin)['t_tailwind'])

    def test_la_fila_por_carga_lista_cada_archivo(self):
        self.escribir_celda('V1', 'claro', [carga(fcp=100 + n) for n in range(5)])
        texto = self.resumen()
        for n in range(1, 6):
            self.assertIn(f'm-V1-claro-tibia-{n}.json', texto)

    def test_la_carga_con_tope_aparece_con_al_menos_en_la_fila_por_carga(self):
        self.escribir_celda('V1', 'claro', [carga(listo=9999, quietud=False)])
        self.assertIn('≥9999', self.resumen())


class ReconstruccionEnFrioTests(SimpleTestCase):
    """El peso en frío cuenta cada URL una vez, con el tamaño de su primera transferencia en la sesión."""

    def setUp(self):
        self.script = cargar_script()
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        tailwind = lambda red: recurso('cdn.tailwindcss.com', '/', red, red - 20_000, 400_000)
        select2 = lambda red: recurso('cdn.jsdelivr.net', '/npm/select2.js', red, red - 5_000, 70_000)
        css_local = lambda red: recurso(LOCAL, '/static/pedidos/css/index.css', red, red, 9_578)
        # Acceso: baja Tailwind y el CSS local. V1: baja select2; Tailwind y el CSS ya vienen de la caché (0 bytes).
        # V2: todo de la caché, más una URL repetida dos veces en la misma carga.
        self.sesion = {
            'R': carga(doc=(2_000, 1_500, 8_000), recursos=[tailwind(100_000), css_local(9_700)]),
            'V1': carga(doc=(3_000, 2_000, 12_000), recursos=[tailwind(0), css_local(0), select2(40_000)]),
            'V2': carga(doc=(4_000, 2_500, 15_000),
                        recursos=[tailwind(0), css_local(0), select2(0), select2(0)]),
        }

    def test_cada_url_cuenta_una_vez_con_el_tamano_de_su_primera_transferencia(self):
        r = self.script.reconstruir_frio(self.sesion)
        v2 = r['V2']
        self.assertEqual(v2['peticiones'], 1 + 3)                     # el documento + 3 URL únicas (select2 dos veces)
        self.assertEqual(v2['externas'], 2)
        self.assertEqual(v2['hosts_externos'], 2)
        # documento de V2 + Tailwind (de R) + CSS local (de R) + select2 (de V1)
        self.assertEqual(v2['red'], 4_000 + 100_000 + 9_700 + 40_000)
        self.assertEqual(v2['descomprimido'], 15_000 + 400_000 + 9_578 + 70_000)
        self.assertEqual(v2['comprimido'], 2_500 + 80_000 + 9_700 + 35_000)

    def test_el_acceso_se_cuenta_solo_con_lo_suyo(self):
        r = self.script.reconstruir_frio(self.sesion)
        self.assertEqual(r['R']['peticiones'], 3)
        self.assertEqual(r['R']['red'], 2_000 + 100_000 + 9_700)

    def test_una_url_que_aparece_primero_en_una_vista_se_cuenta_con_esa_vista(self):
        r = self.script.reconstruir_frio(self.sesion)
        self.assertEqual(r['V1']['red'], 3_000 + 100_000 + 9_700 + 40_000)   # select2 se estrena en V1

    def test_reparto_por_host(self):
        por_host = self.script.reconstruir_frio(self.sesion)['V2']['por_host']
        self.assertEqual(por_host['cdn.tailwindcss.com'], {'peticiones': 1, 'red': 100_000, 'descomprimido': 400_000})
        self.assertEqual(por_host['cdn.jsdelivr.net'], {'peticiones': 1, 'red': 40_000, 'descomprimido': 70_000})
        self.assertEqual(por_host[LOCAL]['peticiones'], 2)               # el documento y el CSS

    def test_una_vista_ausente_no_se_inventa(self):
        r = self.script.reconstruir_frio({'R': self.sesion['R'], 'V3': self.sesion['V2']})
        self.assertEqual(sorted(r), ['R', 'V3'])

    def test_recursos_externos_sin_tamano_se_cuentan_y_los_medidos_a_mano_los_completan(self):
        fuente = recurso('fonts.gstatic.com', '/s/inter.woff2')          # todo en cero: otro dominio sin tamaño
        sesion = {'R': carga(recursos=[fuente, recurso(LOCAL, '/static/a.css', 100, 100, 100)])}
        sin_mano = self.script.reconstruir_frio(sesion)['R']
        self.assertEqual((sin_mano['sin_tamano'], sin_mano['a_mano']), (1, 0))
        self.assertEqual(sin_mano['descomprimido'], 3_000 + 100)
        con_mano = self.script.reconstruir_frio(
            sesion, a_mano={('fonts.gstatic.com', '/s/inter.woff2'): (20_000, 25_000)})['R']
        self.assertEqual((con_mano['sin_tamano'], con_mano['a_mano']), (1, 1))
        self.assertEqual(con_mano['red'], 1_000 + 100 + 20_000)
        self.assertEqual(con_mano['descomprimido'], 3_000 + 100 + 25_000)

    def test_tablas_c_y_d_a_partir_de_tres_sesiones_usan_la_mediana(self):
        for sesion_n, delta in enumerate((0, 10_000, 20_000), start=1):
            escribir(self.dir.name, f'm-R-claro-fria-{sesion_n}.json',
                     carga(doc=(2_000, 1_500, 8_000), recursos=[recurso(LOCAL, '/static/a.css', 5_000 + delta, 5_000, 9_000)]))
        texto = '\n'.join(self.script.resumir(Path(self.dir.name)))
        fila_c = next(linea for linea in texto.splitlines() if linea.startswith('| R Acceso | claro | 2 |'))
        self.assertIn('| 17,0 |', fila_c)               # mediana de 2.000 + (5.000, 15.000, 25.000) = 17.000 B → 17,0 KB
        self.assertIn('Tabla D', texto)


class SoloLecturaTests(SimpleTestCase):
    def setUp(self):
        self.script = cargar_script()
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)

    def ejecutar(self, argv):
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            codigo = self.script.main(argv)
        return codigo, salida.getvalue()

    def test_sin_archivos_de_medicion_avisa_y_sale_con_1(self):
        codigo, salida = self.ejecutar([self.dir.name])
        self.assertEqual(codigo, 1)
        self.assertIn('No hay archivos', salida)

    def test_carpeta_inexistente_sale_con_2(self):
        codigo, salida = self.ejecutar([str(Path(self.dir.name) / 'no-existe')])
        self.assertEqual(codigo, 2)
        self.assertIn('NO SE EJECUTA', salida)

    def test_es_de_solo_lectura_no_crea_ni_cambia_archivos(self):
        escribir(self.dir.name, 'm-V1-claro-tibia-1.json', carga())
        escribir(self.dir.name, 'otra-cosa.png', 'no es json')
        antes = {p.name: p.read_bytes() for p in Path(self.dir.name).iterdir()}
        codigo, salida = self.ejecutar([self.dir.name])
        despues = {p.name: p.read_bytes() for p in Path(self.dir.name).iterdir()}
        self.assertEqual(codigo, 0)
        self.assertEqual(antes, despues)
        self.assertNotIn('otra-cosa.png', salida)           # solo mira los archivos `m-*.json`

    def test_un_archivo_ilegible_se_avisa_por_nombre_sin_su_contenido(self):
        escribir(self.dir.name, 'm-V1-claro-tibia-1.json', carga())
        escribir(self.dir.name, 'm-V1-claro-tibia-2.json', 'esto no es json: contenido-secreto')
        codigo, salida = self.ejecutar([self.dir.name])
        self.assertEqual(codigo, 0)
        self.assertIn('m-V1-claro-tibia-2.json', salida)
        self.assertNotIn('contenido-secreto', salida)

    def test_la_tabla_de_recursos_medidos_a_mano_se_lee_de_un_archivo(self):
        escribir(self.dir.name, 'm-R-claro-fria-1.json',
                 carga(recursos=[recurso('fonts.gstatic.com', '/s/inter.woff2')]))
        mano = Path(self.dir.name) / 'a-mano.json.txt'
        mano.write_text(json.dumps([{'host': 'fonts.gstatic.com', 'ruta': '/s/inter.woff2',
                                     'transferido_kb': 20.0, 'tamano_kb': 25.0}]), encoding='utf-8')
        codigo, salida = self.ejecutar([self.dir.name, '--a-mano', str(mano)])
        self.assertEqual(codigo, 0)
        fila = next(linea for linea in salida.splitlines() if linea.startswith('| R Acceso | claro | 2 |'))
        self.assertIn('| 1 | 1 |', fila)         # un recurso sin tamaño y ese mismo, medido a mano

    def test_el_resumidor_no_importa_django_ni_pide_la_base(self):
        texto = RUTA_SCRIPT.read_text(encoding='utf-8')
        self.assertNotIn('django', texto.lower())
        self.assertNotIn('import requests', texto)
