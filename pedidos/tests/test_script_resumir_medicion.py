"""Script versionado `scripts/diagnostico/resumir_medicion_navegador.py` (08-01, paso 5; S8) — método ajustado tras el sondeo.

**G3.** El resumidor, con archivos de ejemplo escritos por la prueba (en el formato exacto que guarda
Playwright MCP): calcula bien la mediana y el rango (con cinco valores y con un número par), cuenta «n con
quietud / n total», deja fuera del «listo» las cargas con tope, **saca el peso y las peticiones de cada carga
(sin fría ni tibia: Playwright MCP no usa la caché)** y toma el conteo de peticiones de la lista de
`browser_network_requests`. Son `SimpleTestCase`: el resumidor no usa Django ni la base, y la prueba lo exige.

Nombres de archivo: `m-<vista>-<modo>-<n>.json` (n = 0 es el calentamiento) para cada carga y
`p-<vista>-<modo>.txt` para la lista de peticiones de la pantalla.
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
URL_LOCAL = 'http://127.0.0.1:8001'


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


def como_lo_guarda_playwright(objeto):
    """El archivo de `browser_evaluate` cuando la función devuelve `JSON.stringify(objeto)`: JSON de una cadena."""
    return json.dumps(json.dumps(objeto, separators=(',', ':'), ensure_ascii=False), ensure_ascii=False)


def lista_de_peticiones(urls):
    """El texto que guarda `browser_network_requests` con `filename`: una línea por petición."""
    lineas = []
    for i, url in enumerate(urls, start=1):
        estado, motivo = (302, '') if url.endswith('?plugins=forms,typography') else (200, 'OK')
        lineas.append(f'{i}. [GET] {url} => [{estado}] {motivo}')
    return '\n'.join(lineas) + '\n'


def escribir(carpeta, nombre, contenido):
    texto = contenido if isinstance(contenido, str) else json.dumps(contenido)
    (Path(carpeta) / nombre).write_text(texto, encoding='utf-8')


class FuncionesPurasTests(SimpleTestCase):
    def setUp(self):
        self.script = cargar_script()

    def test_nombre_de_archivo_de_carga(self):
        p = self.script.parsear_nombre
        self.assertEqual(p('m-V1-oscuro-3.json'), {'vista': 'V1', 'modo': 'oscuro', 'n': 3, 'tanda': 1})
        self.assertEqual(p('m-R-claro-0.json'), {'vista': 'R', 'modo': 'claro', 'n': 0, 'tanda': 1})
        self.assertEqual(p('m-V4-claro-2-r2.json'), {'vista': 'V4', 'modo': 'claro', 'n': 2, 'tanda': 2})

    def test_los_nombres_con_fria_o_tibia_ya_no_son_cargas(self):
        for viejo in ('m-V1-oscuro-tibia-3.json', 'm-R-claro-fria-2.json', 'm-V1-claro-tibia-3-r2.json'):
            with self.subTest(nombre=viejo):
                self.assertIsNone(self.script.parsear_nombre(viejo))

    def test_nombres_que_no_son_cargas(self):
        for malo in ('m-V5-claro-1.json', 'm-V1-gris-1.json', 'm-V1-claro.json', 'captura.png', 'm-V1-claro-1.txt',
                     'x-m-V1-claro-1.json', 'p-V1-claro.txt', 'm-V1-claro-1.json.bak'):
            with self.subTest(nombre=malo):
                self.assertIsNone(self.script.parsear_nombre(malo))

    def test_nombre_de_archivo_de_peticiones(self):
        p = self.script.parsear_nombre_peticiones
        self.assertEqual(p('p-V1-oscuro.txt'), {'vista': 'V1', 'modo': 'oscuro', 'tanda': 1})
        self.assertEqual(p('p-R-claro-r2.txt'), {'vista': 'R', 'modo': 'claro', 'tanda': 2})
        for malo in ('p-V5-claro.txt', 'p-V1-gris.txt', 'p-V1-claro.json', 'm-V1-claro-1.json', 'p-V1-claro-1.txt'):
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

    def test_lectura_del_formato_exacto_que_guarda_playwright_con_json_stringify(self):
        # Probado el 2026-12-17: `browser_evaluate` guarda lo que devuelve `JSON.stringify(objeto)` como el JSON de
        # una cadena (doble codificación): comillas dobles escapadas y un apóstrofo sin escapar.
        texto = ('"{\\"navegacion\\":{\\"estado\\":200,\\"ttfb\\":16.1},\\"pintura\\":{\\"first-paint\\":920},'
                 '\\"recursos\\":[{\\"host\\":\\"127.0.0.1:8001\\",\\"ruta\\":\\"/static/it\'s.js\\",\\"red\\":559}],'
                 '\\"e\\":\\"it\'s\\"}"')
        c = self.script.leer_carga(texto)
        self.assertEqual(c['navegacion'], {'estado': 200, 'ttfb': 16.1})
        self.assertEqual(c['recursos'][0]['ruta'], "/static/it's.js")
        self.assertEqual(c['e'], "it's")

    def test_lectura_de_una_carga_completa_guardada_como_lo_hace_playwright(self):
        original = carga(fcp=321, recursos=[recurso('cdn.jsdelivr.net', '/npm/sweetalert2@11', 18636, 18336, 79003)])
        guardado = como_lo_guarda_playwright(original) + '\n'
        self.assertTrue(guardado.startswith('"{\\"') and guardado.rstrip().endswith('}"'))
        leida = self.script.leer_carga(guardado)
        self.assertEqual(leida, original)

    def test_un_archivo_cortado_no_se_acepta(self):
        guardado = como_lo_guarda_playwright(carga(recursos=[recurso('cdn.jsdelivr.net', '/a.js', 1, 1, 1)]))
        with self.assertRaises(ValueError):
            self.script.leer_carga(guardado[:len(guardado) // 2])

    def test_lectura_de_un_archivo_que_no_es_una_carga(self):
        for texto in ('', 'hola', '[1, 2]', '{"otra": "cosa"}'):
            with self.subTest(texto=texto):
                with self.assertRaises(ValueError):
                    self.script.leer_carga(texto)

    def test_lectura_de_la_lista_de_peticiones_con_el_formato_de_la_herramienta(self):
        texto = (
            f'1. [GET] {URL_LOCAL}/accounts/login/?next=/pedidos/lista/ => [200] OK\n'
            f'2. [GET] {URL_LOCAL}/static/pedidos/css/index.css => [200] OK\n'
            '3. [GET] https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Inter:wght@300;400 => [200] \n'
            '4. [GET] https://cdn.tailwindcss.com/?plugins=forms,typography => [302] \n'
            '5. [GET] https://cdn.tailwindcss.com/3.4.17?plugins=forms@0.5.10,typography@0.5.16 => [200] \n'
            '6. [GET] https://fonts.gstatic.com/s/inter/v21/UcC73FwrK3iLTeHuS_nVMrMxCp50SjIa1ZL7.woff2 => [200] \n'
        )
        peticiones = self.script.leer_peticiones(texto)
        self.assertEqual(len(peticiones), 6)
        self.assertEqual(peticiones[0]['host'], LOCAL)
        self.assertEqual(peticiones[0]['ruta'], '/accounts/login/')
        self.assertEqual((peticiones[3]['host'], peticiones[3]['ruta'], peticiones[3]['estado']),
                         ('cdn.tailwindcss.com', '/', 302))
        self.assertEqual(peticiones[4]['ruta'], '/3.4.17')
        self.assertEqual(peticiones[5]['host'], 'fonts.gstatic.com')

    def test_la_lista_de_peticiones_tolera_cabeceras_lineas_vacias_y_crlf(self):
        texto = f'### Result\r\n\r\n1. [GET] {URL_LOCAL}/a => [200] OK\r\n2. [POST] {URL_LOCAL}/b => [201] Created\r\n\r\n'
        self.assertEqual([p['ruta'] for p in self.script.leer_peticiones(texto)], ['/a', '/b'])

    def test_una_lista_de_peticiones_sin_peticiones_no_se_acepta(self):
        for texto in ('', 'hola\nmundo', '### Result\n'):
            with self.subTest(texto=texto):
                with self.assertRaises(ValueError):
                    self.script.leer_peticiones(texto)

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


class TablaDeTiemposTests(SimpleTestCase):
    """Tabla A: una sola serie por pantalla y modo (sin fría ni tibia), con 5 cargas medidas."""

    def setUp(self):
        self.script = cargar_script()
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)

    def escribir_celda(self, vista, modo, cargas, formato=None):
        for n, c in enumerate(cargas, start=1):
            escribir(self.dir.name, f'm-{vista}-{modo}-{n}.json', formato(c) if formato else c)

    def resumen(self, **kwargs):
        return '\n'.join(self.script.resumir(Path(self.dir.name), **kwargs))

    def fila(self, texto, prefijo):
        return next(linea for linea in texto.splitlines() if linea.startswith(prefijo))

    def test_mediana_y_rango_de_cinco_cargas_en_la_tabla_a(self):
        self.escribir_celda('V1', 'oscuro', [carga(fcp=f) for f in (100, 120, 110, 300, 105)])
        fila = self.fila(self.resumen(), '| V1 Detalle de pedido | oscuro')
        self.assertIn('110 (100–300)', fila)        # FCP: mediana y mín–máx
        self.assertIn('5/5', fila)                  # cargas con quietud / cargas totales
        self.assertNotIn('no estable', fila)

    def test_el_acceso_tambien_es_una_fila_de_la_tabla_a(self):
        self.escribir_celda('R', 'claro', [carga(fcp=900)] * 5)
        self.assertIn('| R Acceso | claro', self.resumen())

    def test_ya_no_hay_tablas_de_cache_fria_ni_tibia(self):
        self.escribir_celda('V1', 'claro', [carga()] * 5)
        texto = self.resumen().lower()
        for palabra in ('fría', 'fria', 'tibia', 'reconstru'):
            with self.subTest(palabra=palabra):
                self.assertNotIn(palabra, texto)

    def test_mediana_con_un_numero_par_de_cargas(self):
        self.escribir_celda('V2', 'claro', [carga(fcp=f) for f in (10, 20, 30, 40)])
        fila = self.fila(self.resumen(), '| V2 Listado de pedidos | claro')
        self.assertIn('25 (10–40)', fila)
        self.assertIn('4/4', fila)

    def test_una_carga_con_tope_no_entra_en_la_mediana_de_listo_pero_si_en_las_demas(self):
        cargas = [carga(fcp=100, listo=1000), carga(fcp=100, listo=1100), carga(fcp=100, listo=1200),
                  carga(fcp=100, listo=1300), carga(fcp=900, listo=9999, quietud=False)]
        self.escribir_celda('V3', 'claro', cargas)
        fila = self.fila(self.resumen(), '| V3 Trabajo Semanal | claro')
        self.assertIn('1150 (1000–1300)', fila)     # «listo» sin la carga del tope
        self.assertNotIn('9999', fila)
        self.assertIn('4/5', fila)
        self.assertNotIn('no estable', fila)        # una sola carga con tope no basta
        self.assertIn('100 (100–900)', fila)        # el FCP sí cuenta la carga con tope

    def test_mas_de_una_carga_con_tope_marca_la_celda_no_estable(self):
        cargas = [carga(listo=1000), carga(listo=1100), carga(listo=1200, quietud=False),
                  carga(listo=9000, quietud=False), carga(listo=1300)]
        self.escribir_celda('V4', 'oscuro', cargas)
        fila = self.fila(self.resumen(), '| V4 Nuevo pedido | oscuro')
        self.assertIn('3/5', fila)
        self.assertIn('no estable', fila)

    def test_celda_sin_ninguna_carga_con_quietud_dice_sin_dato_y_no_inventa(self):
        self.escribir_celda('V1', 'claro', [carga(listo=9000, quietud=False) for _ in range(2)])
        fila = self.fila(self.resumen(), '| V1 Detalle de pedido | claro')
        self.assertIn('0/2', fila)
        self.assertIn('—', fila)

    def test_ruido_mayor_a_la_mitad_de_la_mediana_se_avisa_y_el_normal_no(self):
        self.escribir_celda('V1', 'claro', [carga(fcp=f) for f in (100, 100, 100, 100, 400)])    # (400-100)/100 = 3
        self.escribir_celda('V2', 'claro', [carga(fcp=f) for f in (100, 101, 102, 103, 104)])
        seccion = self.resumen().split('Ruido')[1].split('\n## ')[0]      # solo la sección de ruido
        self.assertIn('V1 Detalle de pedido · claro', seccion)
        self.assertNotIn('V2 Listado de pedidos · claro', seccion)

    def test_el_calentamiento_no_cuenta(self):
        escribir(self.dir.name, 'm-V1-claro-0.json', carga(fcp=9999))
        self.escribir_celda('V1', 'claro', [carga(fcp=100)] * 5)
        fila = self.fila(self.resumen(), '| V1 Detalle de pedido | claro')
        self.assertIn('100 (100–100)', fila)
        self.assertNotIn('9999', fila)
        self.assertIn('calentamiento', self.resumen())      # la fila por carga lo dice

    def test_una_carga_descartada_queda_fuera_y_se_lista(self):
        cargas = [carga(fcp=100) for _ in range(4)] + [carga(fcp=7777, estado_documento=500)]
        self.escribir_celda('V1', 'claro', cargas)
        texto = self.resumen()
        fila = self.fila(texto, '| V1 Detalle de pedido | claro')
        self.assertNotIn('7777', fila)
        self.assertIn('4/4', fila)
        self.assertIn('m-V1-claro-5.json', texto.split('descartadas')[1])

    def test_una_segunda_tanda_se_informa_aparte_y_no_se_promedia(self):
        self.escribir_celda('V1', 'claro', [carga(fcp=100)] * 5)
        for n in range(1, 6):
            escribir(self.dir.name, f'm-V1-claro-{n}-r2.json', carga(fcp=500))
        tabla_a = self.resumen().split('## Tabla B')[0]                     # solo la tabla A
        filas = [linea for linea in tabla_a.splitlines() if linea.startswith('| V1 Detalle de pedido | claro')]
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
            self.assertIn(f'm-V1-claro-{n}.json', texto)

    def test_la_carga_con_tope_aparece_con_al_menos_en_la_fila_por_carga(self):
        self.escribir_celda('V1', 'claro', [carga(listo=9999, quietud=False)])
        self.assertIn('≥9999', self.resumen())

    def test_las_cargas_guardadas_como_lo_hace_playwright_se_leen_igual(self):
        self.escribir_celda('V1', 'oscuro', [carga(fcp=f) for f in (100, 120, 110, 300, 105)],
                            formato=como_lo_guarda_playwright)
        fila = self.fila(self.resumen(), '| V1 Detalle de pedido | oscuro')
        self.assertIn('110 (100–300)', fila)

    def test_listo_puede_superar_a_la_carga_por_el_favicon_y_no_se_redefine(self):
        # Observación del sondeo: `listo` = max(carga, fin del último recurso) llega unos ms después de `carga`
        # porque el favicon termina después. La definición de «listo» no cambia.
        m = self.script.metricas_carga(carga(cargado=500, listo=520.5))
        self.assertEqual((m['carga'], m['listo']), (500, 520.5))


class PesoYPeticionesTests(SimpleTestCase):
    """Tablas B y C: el peso sale de cada carga (sin reconstrucción por URL única) y el conteo, de la lista de Playwright."""

    def setUp(self):
        self.script = cargar_script()
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        # Una pantalla de ejemplo: el documento, un CSS propio, Tailwind (la API lo ve con tamaño 0 y con una sola
        # entrada) y select2. Playwright ve además la segunda petición de Tailwind y una fuente que la API no registra.
        self.recursos = [
            recurso('cdn.tailwindcss.com', '/', 0, 0, 0),
            recurso(LOCAL, '/static/pedidos/css/index.css', 5_000, 5_000, 9_000),
            recurso('cdn.jsdelivr.net', '/npm/select2.js', 40_000, 35_000, 70_000),
        ]
        self.carga = carga(doc=(2_000, 1_500, 8_000), recursos=self.recursos)
        self.urls = [
            f'{URL_LOCAL}/pedidos/nuevo/', f'{URL_LOCAL}/static/pedidos/css/index.css',
            'https://cdn.tailwindcss.com/?plugins=forms,typography',
            'https://cdn.tailwindcss.com/3.4.17?plugins=forms@0.5.10,typography@0.5.16',
            'https://cdn.jsdelivr.net/npm/select2.js', 'https://fonts.gstatic.com/s/inter/v21/abc.woff2',
        ]
        self.peticiones = self.script.leer_peticiones(lista_de_peticiones(self.urls))
        self.a_mano = {
            ('cdn.tailwindcss.com', '/'): (300, 0),
            ('cdn.tailwindcss.com', '/3.4.17'): (100_000, 400_000),
            ('fonts.gstatic.com', '/s/inter/v21/abc.woff2'): (20_000, 25_000),
        }

    def test_sin_lista_ni_a_mano_todo_sale_de_la_api(self):
        p = self.script.peso_de_carga(self.carga)
        self.assertEqual(p['peticiones'], 4)                           # el documento + 3 recursos
        self.assertEqual(p['fuente_peticiones'], 'API')
        self.assertEqual(p['red'], 2_000 + 0 + 5_000 + 40_000)
        self.assertEqual(p['comprimido'], 1_500 + 0 + 5_000 + 35_000)
        self.assertEqual(p['descomprimido'], 8_000 + 0 + 9_000 + 70_000)
        self.assertEqual((p['externas'], p['hosts_externos']), (2, 2))
        self.assertEqual((p['sin_tamano'], p['a_mano']), (1, 0))       # Tailwind no informó su tamaño

    def test_cada_entrada_suma_sin_deduplicar_por_url(self):
        doble = carga(doc=(100, 100, 100), recursos=[recurso(LOCAL, '/a.js', 10, 10, 10), recurso(LOCAL, '/a.js', 10, 10, 10)])
        p = self.script.peso_de_carga(doble)
        self.assertEqual((p['peticiones'], p['red']), (3, 120))

    def test_el_conteo_sale_de_la_lista_de_playwright(self):
        p = self.script.peso_de_carga(self.carga, peticiones=self.peticiones)
        self.assertEqual(p['peticiones'], 6)
        self.assertEqual(p['peticiones_api'], 4)
        self.assertEqual(p['fuente_peticiones'], 'Playwright')
        self.assertEqual((p['externas'], p['hosts_externos']), (4, 3))   # Tailwind x2, select2 y la fuente; 3 hosts

    def test_lo_medido_a_mano_completa_y_agrega_lo_que_la_api_no_vio(self):
        p = self.script.peso_de_carga(self.carga, peticiones=self.peticiones, a_mano=self.a_mano)
        self.assertEqual((p['sin_tamano'], p['a_mano']), (3, 3))        # Tailwind '/', Tailwind '/3.4.17' y la fuente
        self.assertEqual(p['red'], 2_000 + 300 + 5_000 + 40_000 + 100_000 + 20_000)
        self.assertEqual(p['descomprimido'], 8_000 + 0 + 9_000 + 70_000 + 400_000 + 25_000)
        self.assertEqual(p['comprimido'], 1_500 + 300 + 5_000 + 35_000 + 100_000 + 20_000)  # transferido hace de comprimido

    def test_lo_medido_a_mano_no_se_agrega_si_la_pantalla_no_pidio_esa_url(self):
        sin_fuente = [u for u in self.urls if 'fonts.gstatic' not in u]
        p = self.script.peso_de_carga(self.carga, peticiones=self.script.leer_peticiones(lista_de_peticiones(sin_fuente)),
                                      a_mano=self.a_mano)
        self.assertEqual(p['red'], 2_000 + 300 + 5_000 + 40_000 + 100_000)
        self.assertEqual((p['sin_tamano'], p['a_mano']), (2, 2))

    def test_sin_la_lista_solo_se_completa_lo_que_la_api_vio_en_cero(self):
        p = self.script.peso_de_carga(self.carga, a_mano=self.a_mano)
        self.assertEqual((p['sin_tamano'], p['a_mano']), (1, 1))
        self.assertEqual(p['red'], 2_000 + 300 + 5_000 + 40_000)

    def test_reparto_por_host(self):
        por_host = self.script.peso_de_carga(self.carga, peticiones=self.peticiones, a_mano=self.a_mano)['por_host']
        self.assertEqual(por_host[LOCAL], {'peticiones': 2, 'red': 7_000, 'descomprimido': 17_000})   # documento y CSS
        self.assertEqual(por_host['cdn.tailwindcss.com'], {'peticiones': 2, 'red': 100_300, 'descomprimido': 400_000})
        self.assertEqual(por_host['cdn.jsdelivr.net'], {'peticiones': 1, 'red': 40_000, 'descomprimido': 70_000})
        self.assertEqual(por_host['fonts.gstatic.com'], {'peticiones': 1, 'red': 20_000, 'descomprimido': 25_000})

    def montar_pantalla(self, con_lista=True, redes=(5_000, 5_000, 5_000, 5_000, 5_000)):
        for n, red in enumerate(redes, start=1):
            recursos = [self.recursos[0], recurso(LOCAL, '/static/pedidos/css/index.css', red, 5_000, 9_000), self.recursos[2]]
            escribir(self.dir.name, f'm-V4-claro-{n}.json', carga(doc=(2_000, 1_500, 8_000), recursos=recursos))
        if con_lista:
            escribir(self.dir.name, 'p-V4-claro.txt', lista_de_peticiones(self.urls))

    def resumen(self, a_mano=None):
        return '\n'.join(self.script.resumir(Path(self.dir.name), a_mano))

    def test_tabla_b_una_fila_por_pantalla_y_modo(self):
        self.montar_pantalla()
        fila = next(l for l in self.resumen(self.a_mano).splitlines() if l.startswith('| V4 Nuevo pedido | claro | 6 |'))
        self.assertEqual(fila, '| V4 Nuevo pedido | claro | 6 | 4 | 4 | 3 | 167,3 | 161,8 | 512,0 | 3 | 3 |')

    def test_la_mediana_del_peso_se_calcula_entre_las_cargas(self):
        self.montar_pantalla(redes=(5_000, 6_000, 7_000, 9_000, 20_000))
        fila = next(l for l in self.resumen().splitlines() if l.startswith('| V4 Nuevo pedido | claro | 6 |'))
        # Sin lo medido a mano: documento 2.000 + CSS (mediana de 5.000, 6.000, 7.000, 9.000 y 20.000 = 7.000) + select2 40.000.
        self.assertIn('| 49,0 |', fila)

    def test_el_calentamiento_no_entra_al_peso(self):
        self.montar_pantalla()
        escribir(self.dir.name, 'm-V4-claro-0.json', carga(doc=(900_000, 1, 1), recursos=self.recursos))
        fila = next(l for l in self.resumen().splitlines() if l.startswith('| V4 Nuevo pedido | claro | 6 |'))
        self.assertNotIn('900,0', fila)

    def test_sin_lista_de_playwright_se_usa_la_api_y_se_avisa(self):
        self.montar_pantalla(con_lista=False)
        texto = self.resumen()
        fila = next(l for l in texto.splitlines() if l.startswith('| V4 Nuevo pedido | claro | 4 |'))
        self.assertIn('| 4 | 2 | 2 |', fila)
        self.assertIn('Sin lista de peticiones de Playwright', texto)
        self.assertIn('V4 Nuevo pedido · claro', texto.split('Sin lista de peticiones de Playwright')[1])

    def test_tabla_c_reparto_por_host(self):
        self.montar_pantalla()
        texto = self.resumen(self.a_mano)
        self.assertIn('| V4 Nuevo pedido | claro | cdn.tailwindcss.com | 2 | 100,3 | 400,0 |', texto)
        self.assertIn('| V4 Nuevo pedido | claro | fonts.gstatic.com | 1 | 20,0 | 25,0 |', texto)
        self.assertIn('| V4 Nuevo pedido | claro | 127.0.0.1:8001 | 2 | 7,0 | 17,0 |', texto)

    def test_una_lista_ilegible_se_avisa_por_nombre_y_se_usa_la_api(self):
        self.montar_pantalla(con_lista=False)
        escribir(self.dir.name, 'p-V4-claro.txt', 'esto no es una lista: contenido-secreto')
        texto = self.resumen()
        self.assertIn('p-V4-claro.txt', texto)
        self.assertNotIn('contenido-secreto', texto)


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
        escribir(self.dir.name, 'm-V1-claro-1.json', carga())
        escribir(self.dir.name, 'p-V1-claro.txt', lista_de_peticiones([f'{URL_LOCAL}/pedidos/1/']))
        escribir(self.dir.name, 'otra-cosa.png', 'no es json')
        antes = {p.name: p.read_bytes() for p in Path(self.dir.name).iterdir()}
        codigo, salida = self.ejecutar([self.dir.name])
        despues = {p.name: p.read_bytes() for p in Path(self.dir.name).iterdir()}
        self.assertEqual(codigo, 0)
        self.assertEqual(antes, despues)
        self.assertNotIn('otra-cosa.png', salida)           # solo mira los archivos `m-*.json` y `p-*.txt`

    def test_un_archivo_ilegible_se_avisa_por_nombre_sin_su_contenido(self):
        escribir(self.dir.name, 'm-V1-claro-1.json', carga())
        escribir(self.dir.name, 'm-V1-claro-2.json', 'esto no es json: contenido-secreto')
        codigo, salida = self.ejecutar([self.dir.name])
        self.assertEqual(codigo, 0)
        self.assertIn('m-V1-claro-2.json', salida)
        self.assertNotIn('contenido-secreto', salida)

    def test_la_tabla_de_recursos_medidos_a_mano_se_lee_de_un_archivo(self):
        escribir(self.dir.name, 'm-R-claro-1.json', carga(recursos=[recurso('fonts.gstatic.com', '/s/inter.woff2')]))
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
