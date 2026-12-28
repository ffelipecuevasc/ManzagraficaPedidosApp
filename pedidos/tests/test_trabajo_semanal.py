"""Trabajo Semanal (15-05 y 15-06): zonas, plazo en palabras, carga de ocho días, tramos de presión y la zona
«Por Agendar» de los pedidos sin fecha de entrega (TAB-03).

Datos inventados y «hoy» fijo (15 de octubre de 2026), para que las fechas no dependan del calendario.
"""
import re
from datetime import date, timedelta
from datetime import timezone as tz
from pathlib import Path

from django.conf import settings
from django.template.loader import render_to_string
from django.test import SimpleTestCase, TestCase
from django.utils.formats import localize

from pedidos.selectors import trabajo_semanal as selector

from . import ayudas
from .factorias import crear_pedido, crear_usuario, momento_chile
from .test_parciales import texto

HOY = date(2026, 10, 15)
# 22:00 de Chile: en UTC ya es el 16.
NOCHE = momento_chile(2026, 10, 15, hora=22).astimezone(tz.utc)
RUTA = '/pedidos/trabajo-semanal/'


def en(dias):
    return HOY + timedelta(days=dias)


class _Tablero(TestCase):
    def setUp(self):
        self.client.force_login(crear_usuario())

    def pedido(self, dias, estado='PENDIENTE'):
        return crear_pedido(estado=estado, fecha_entrega=None if dias is None else en(dias))

    def abrir(self, momento=ayudas.MEDIODIA):
        with ayudas.congelar_hora(momento):
            respuesta = self.client.get(RUTA)
        self.assertEqual(respuesta.status_code, 200)
        return respuesta


class PlazoEnPalabrasTests(SimpleTestCase):
    CASOS = (
        (-9, '9 días de atraso'), (-2, '2 días de atraso'), (-1, '1 día de atraso'),
        (0, 'Hoy'), (1, 'Mañana'), (2, 'En 2 días'), (3, 'En 3 días'), (30, 'En 30 días'),
    )

    def test_cada_caso(self):
        for dias, texto in self.CASOS:
            with self.subTest(dias=dias):
                self.assertEqual(selector.plazo_en_palabras(en(dias), HOY), texto)


class PlazoEnLaPantallaTests(_Tablero):
    def plazos(self, momento):
        contexto = self.abrir(momento).context
        return {p.pk: p.plazo for zona in ('criticos', 'urgentes', 'normales') for p in contexto[zona]}

    def test_a_las_22_de_chile_se_cuenta_desde_el_dia_de_chile(self):
        esperado = {
            self.pedido(-1).pk: '1 día de atraso',
            self.pedido(0).pk: 'Hoy',
            self.pedido(1).pk: 'Mañana',
            self.pedido(8).pk: 'En 8 días',
        }
        for momento in (ayudas.MEDIODIA, NOCHE):
            with self.subTest(momento=momento):
                self.assertEqual(self.plazos(momento), esperado)


class ZonasTests(_Tablero):
    def pks(self, pedidos):
        return [p.pk for p in pedidos]

    def test_cada_zona_va_por_fecha_de_entrega_y_en_empate_por_id(self):
        # Se crean desordenados: el orden no puede salir del orden de inserción.
        atrasado_ayer = self.pedido(-1)
        atrasado_viejo_a = self.pedido(-5)
        atrasado_viejo_b = self.pedido(-5)
        en_tres_a = self.pedido(3)
        hoy = self.pedido(0)
        en_tres_b = self.pedido(3, estado='EN_PROCESO')
        futuro_lejano = self.pedido(30)
        futuro_a = self.pedido(8)
        futuro_b = self.pedido(8)

        contexto = self.abrir().context

        self.assertEqual(self.pks(contexto['criticos']),
                         self.pks([atrasado_viejo_a, atrasado_viejo_b, atrasado_ayer]))
        self.assertEqual(self.pks(contexto['urgentes']), self.pks([hoy, en_tres_a, en_tres_b]))
        self.assertEqual(self.pks(contexto['normales']), self.pks([futuro_a, futuro_b, futuro_lejano]))

    def test_sin_fecha_va_solo_a_por_agendar_y_cuenta_en_el_total(self):
        atrasado = self.pedido(-1)
        sin_fecha = self.pedido(None)
        self.pedido(-1, estado='TERMINADO')
        self.pedido(None, estado='TERMINADO')

        contexto = self.abrir().context

        zonas = [p.pk for zona in ('criticos', 'urgentes', 'normales') for p in contexto[zona]]
        self.assertEqual(zonas, [atrasado.pk])
        self.assertEqual(self.pks(contexto['por_agendar']), [sin_fecha.pk])
        self.assertEqual(contexto['nivel_presion'], 50)    # 1 de 2 activos (D1: el sin fecha sigue contando)


class AntiguedadEnPalabrasTests(SimpleTestCase):
    CASOS = ((0, 'hoy'), (1, 'hace 1 día'), (2, 'hace 2 días'), (47, 'hace 47 días'))

    def test_cada_caso(self):
        for dias, esperado in self.CASOS:
            with self.subTest(dias=dias):
                self.assertEqual(selector.antiguedad_en_palabras(en(-dias), HOY), esperado)

    def test_una_solicitud_con_fecha_futura_dice_hoy(self):
        # Solo se puede lograr desde fuera de la aplicación: nunca «hace -3 días».
        self.assertEqual(selector.antiguedad_en_palabras(en(3), HOY), 'hoy')


class PorAgendarTests(_Tablero):
    def solicitado(self, momento, **campos):
        return crear_pedido(fecha_entrega=None, fecha_solicitud=momento, **campos)

    def test_va_del_mas_antiguo_al_mas_reciente_y_en_empate_por_id(self):
        mismo_instante = momento_chile(2026, 9, 20)
        reciente = self.solicitado(momento_chile(2026, 10, 10))
        # El id mayor se crea primero: el desempate no puede salir del orden de inserción.
        empate_b = self.solicitado(mismo_instante, id=902)
        empate_a = self.solicitado(mismo_instante, id=901, estado='EN_PROCESO')
        antiguo = self.solicitado(momento_chile(2026, 9, 1))

        por_agendar = self.abrir().context['por_agendar']

        self.assertEqual([p.pk for p in por_agendar], [antiguo.pk, empate_a.pk, empate_b.pk, reciente.pk])

    def test_los_dias_se_cuentan_con_el_dia_de_chile(self):
        anoche = self.solicitado(momento_chile(2026, 10, 14, hora=23))    # en UTC ya es el 15
        hoy = self.solicitado(momento_chile(2026, 10, 15, hora=21))       # en UTC ya es el 16

        for momento in (ayudas.MEDIODIA, NOCHE):
            with self.subTest(momento=momento):
                por_agendar = self.abrir(momento).context['por_agendar']
                self.assertEqual({p.pk: p.antiguedad for p in por_agendar},
                                 {anoche.pk: 'hace 1 día', hoy.pk: 'hoy'})


class TramosDePresionTests(_Tablero):
    def test_los_cuatro_tramos_suman_los_activos(self):
        for dias in (-3, -1, 0, 2, 7, 8, None, None, None):
            self.pedido(dias)
        self.pedido(None, estado='TERMINADO')

        tramos = self.abrir().context['tramos_presion']

        self.assertEqual(tramos, {'atrasados': 2, 'esta_semana': 3, 'futuros': 1, 'sin_fecha': 3})

    def test_sin_pedidos_los_tramos_son_cero(self):
        contexto = self.abrir().context

        self.assertEqual(contexto['tramos_presion'],
                         {'atrasados': 0, 'esta_semana': 0, 'futuros': 0, 'sin_fecha': 0})
        self.assertEqual(contexto['nivel_presion'], 0)


class CargaDeLaSemanaTests(_Tablero):
    def carga(self):
        return self.abrir().context['carga_semana']

    def test_son_ocho_dias_con_cero_en_los_vacios_y_suman_los_urgentes(self):
        for dias in (-1, 0, 2, 2, 2, 7, 7, 8, None):
            self.pedido(dias)
        self.pedido(3, estado='TERMINADO')

        contexto = self.abrir().context
        carga = contexto['carga_semana']

        self.assertEqual([d.fecha for d in carga], [en(n) for n in range(8)])
        self.assertEqual([d.cantidad for d in carga], [1, 0, 3, 0, 0, 0, 0, 2])
        self.assertEqual(sum(d.cantidad for d in carga), len(contexto['urgentes']))
        self.assertEqual([d.es_el_mas_exigente for d in carga], [n == 2 for n in range(8)])
        self.assertEqual((contexto['dia_peak_date'], contexto['dia_peak_cantidad']), (en(2), 3))

    def test_en_empate_gana_la_fecha_mas_proxima(self):
        for dias in (5, 5, 1, 1, 3):
            self.pedido(dias)

        contexto = self.abrir().context

        self.assertEqual([d.fecha for d in contexto['carga_semana'] if d.es_el_mas_exigente], [en(1)])
        self.assertEqual((contexto['dia_peak_date'], contexto['dia_peak_cantidad']), (en(1), 2))

    def test_sin_entregas_son_ocho_ceros_y_ningun_dia_marcado(self):
        for dias in (-1, 8, None):
            self.pedido(dias)

        carga = self.carga()

        self.assertEqual([d.cantidad for d in carga], [0] * 8)
        self.assertFalse(any(d.es_el_mas_exigente for d in carga))


class _Pantalla(_Tablero):
    """Lee el HTML de la pantalla (etapa B)."""

    def html(self):
        return self.abrir().content.decode('utf-8')

    def seccion(self, html, ancla):
        # La apertura exacta: el panel y su prueba cuentan con ella.
        encontrada = re.search(rf'<section id="{ancla}">(.*?)</section>', html, re.S)
        self.assertIsNotNone(encontrada, f'falta el ancla {ancla}')
        return encontrada.group(1)

    def filas(self, html):
        """{id del pedido: HTML de su fila}."""
        return {int(pk): fila for pk, fila in
                re.findall(r'<tr[^>]*?data-pedido="(\d+)"[^>]*>(.*?)</tr>', html, re.S)}

    def tramos(self, html):
        """{clave: ancho} de los tramos dibujados en la barra de presión."""
        return dict(re.findall(r'<rect data-tramo="(\w+)" x="[^"]*" width="([^"]*)%"', html))

    def columnas_de_la_carga(self, html):
        return re.findall(r'<li data-dia[^>]*>.*?</li>', html, re.S)


class TotalesEnLaPantallaTests(_Pantalla):
    """Las zonas son listas: `lista.count` dejaría el total en blanco sin dar error."""

    def totales(self):
        html = self.html()
        encontrados = []
        for ancla in ('zona-critica', 'zona-urgente', 'zona-normal'):
            cifra = re.search(r'<p data-total[^>]*>\s*(\d*)', self.seccion(html, ancla))
            self.assertIsNotNone(cifra, f'no está el total de {ancla}')
            encontrados.append(cifra.group(1))
        return encontrados

    def test_los_tres_totales_muestran_su_cifra(self):
        for dias in (-1, -2, 0, 1, 2, 9):
            self.pedido(dias)

        self.assertEqual(self.totales(), ['2', '3', '1'])

    def test_sin_pedidos_los_tres_totales_dicen_cero(self):
        self.assertEqual(self.totales(), ['0', '0', '0'])


ZONAS = (
    ('zona-critica', 'Zona Crítica', 'Pedidos con la entrega vencida, del más atrasado al más reciente.'),
    ('zona-urgente', 'Zona Urgente', 'Pedidos que se entregan entre hoy y los próximos 7 días.'),
    ('zona-normal', 'Zona Normal', 'Pedidos con entrega posterior a los próximos 7 días.'),
)


class EncabezadoYZonasTests(_Pantalla):

    def test_titulo_y_bajada(self):
        html = self.html()

        self.assertEqual(texto(re.search(r'<h1[^>]*>(.*?)</h1>', html, re.S).group(1)), 'Trabajo Semanal')
        self.assertIn('Pedidos activos ordenados por su fecha de entrega.', html)
        self.assertNotIn('Prioridad de Pedidos', html)

    def test_las_tres_zonas_tienen_su_ancla_su_nombre_y_su_explicacion(self):
        html = self.html()

        for ancla, nombre, explicacion in ZONAS:
            with self.subTest(ancla):
                seccion = self.seccion(html, ancla)
                self.assertEqual(texto(re.search(r'<h2[^>]*>(.*?)</h2>', seccion, re.S).group(1)), nombre)
                self.assertIn(explicacion, seccion)

    def test_cada_zona_tiene_las_seis_columnas(self):
        for dias in (-1, 0, 9):
            self.pedido(dias)
        html = self.html()

        for ancla, _, _ in ZONAS:
            with self.subTest(ancla):
                columnas = [texto(th) for th in re.findall(r'<th\b[^>]*scope="col"[^>]*>(.*?)</th>',
                                                           self.seccion(html, ancla), re.S)]
                self.assertEqual(columnas, ['Pedido', 'Cliente', 'Resumen', 'Entrega', 'Estado', 'Acción'])


class FilasTests(_Pantalla):

    def test_pendiente_se_ve_igual_en_las_tres_zonas(self):
        pedidos = [self.pedido(dias) for dias in (-1, 0, 9)]
        filas = self.filas(self.html())
        esperado = render_to_string('partials/_estado.html', {'estado': 'PENDIENTE'}).strip()

        for pedido in pedidos:
            with self.subTest(dias=(pedido.fecha_entrega - HOY).days):
                self.assertIn(esperado, filas[pedido.pk])

    def test_cada_fila_tiene_un_solo_enlace_con_el_numero_en_su_nombre(self):
        pedidos = [self.pedido(dias) for dias in (-1, 0, 9)]
        html = self.html()
        filas = self.filas(html)

        self.assertEqual(sorted(filas), sorted(p.pk for p in pedidos))
        for pk, fila in filas.items():
            with self.subTest(pedido=pk):
                enlaces = re.findall(r'<a\b[^>]*>', fila)
                self.assertEqual(len(enlaces), 1)
                self.assertIn(f'href="/pedidos/{pk}/"', enlaces[0])
                self.assertIn(f'aria-label="Ver el pedido {pk}"', enlaces[0])
                self.assertNotIn('<button', fila)

    def test_un_numero_de_cuatro_cifras_se_muestra_como_en_el_resto_de_la_aplicacion(self):
        # El proyecto separa los miles: lo visible va igual que en el listado; atributos, ruta y etiqueta, no.
        crear_pedido(id=1234, fecha_entrega=en(0))
        filas = self.filas(self.html())

        self.assertEqual(list(filas), [1234])
        self.assertIn(f'#{localize(1234)}<', filas[1234])
        self.assertIn('href="/pedidos/1234/"', filas[1234])
        self.assertIn('aria-label="Ver el pedido 1234"', filas[1234])

    def test_en_entrega_va_primero_el_plazo_y_debajo_la_fecha(self):
        atrasado = self.pedido(-9)
        hoy = self.pedido(0)
        filas = self.filas(self.html())

        self.assertRegex(texto(filas[atrasado.pk]), r'9 días de atraso 06 [Oo]ct 2026')
        self.assertRegex(texto(filas[hoy.pk]), r'Hoy 15 [Oo]ct 2026')
        self.assertRegex(filas[hoy.pk], r'class="[^"]*\btext-critico\b[^"]*">\s*Hoy\s*<')

    def test_en_el_celular_la_fila_entera_es_el_enlace(self):
        pedido = self.pedido(-1)
        html = self.html()

        apertura = re.search(rf'<tr[^>]*?data-pedido="{pedido.pk}"[^>]*>', html).group(0)
        self.assertIn('relative', apertura)                  # la fila es la caja del enlace
        self.assertIn('max-md:grid', apertura)
        celda = re.search(r'<td\b[^>]*data-accion-fila[^>]*>', self.filas(html)[pedido.pk]).group(0)
        # El enlace cubre la fila, con 4 px de margen para que se vea el contorno del foco.
        for clase in ('max-md:absolute', 'max-md:inset-1'):
            self.assertIn(clase, celda)
        # Un solo HTML por pedido.
        self.assertEqual(len(re.findall(rf'data-pedido="{pedido.pk}"', html)), 1)

    def test_la_tabla_conserva_sus_roles_aunque_se_vea_como_lista(self):
        self.pedido(-1)
        seccion = self.seccion(self.html(), 'zona-critica')

        for rol in ('table', 'rowgroup', 'row', 'columnheader', 'rowheader', 'cell'):
            with self.subTest(rol):
                self.assertIn(f'role="{rol}"', seccion)

    def test_las_zonas_vacias_conservan_su_mensaje_en_html_valido(self):
        html = self.html()

        mensajes = ('¡Excelente! No hay pedidos atrasados.', 'No hay pedidos urgentes para esta semana.',
                    'No hay pedidos programados para el futuro.')
        for (ancla, _, _), mensaje in zip(ZONAS, mensajes):
            with self.subTest(ancla):
                seccion = self.seccion(html, ancla)
                self.assertIn(mensaje, seccion)
                self.assertNotIn('<th', seccion)
                # La fila de `_estado_vacio` va dentro de una tabla.
                self.assertRegex(seccion, r'<table\b[^>]*>\s*<tbody[^>]*>\s*<tr>')


class ZonaPorAgendarTests(_Pantalla):
    ANCLA = 'zona-por-agendar'

    def solicitado(self, momento=momento_chile(2026, 8, 29), **campos):
        return crear_pedido(fecha_entrega=None, fecha_solicitud=momento, **campos)

    def test_va_antes_de_la_zona_critica_con_su_nombre_explicacion_total_icono_y_color(self):
        self.solicitado()
        self.solicitado()
        self.pedido(-1)
        html = self.html()
        seccion = self.seccion(html, self.ANCLA)
        dibujo = re.search(r' d="([^"]+)"', (Path(settings.BASE_DIR) / 'static/icons/event-busy-outline.svg')
                           .read_text(encoding='utf-8')).group(1)

        self.assertLess(html.index(f'<section id="{self.ANCLA}">'), html.index('<section id="zona-critica">'))
        self.assertEqual(texto(re.search(r'<h2[^>]*>(.*?)</h2>', seccion, re.S).group(1)), 'Zona Por Agendar')
        self.assertIn('Pedidos activos sin fecha de entrega. Asígnales una para que entren a la planificación.',
                      seccion)
        self.assertEqual(re.search(r'<p data-total[^>]*>\s*(\d+)', seccion).group(1), '2')
        self.assertIn(dibujo, seccion)
        for clase in ('bg-agendar-fondo', 'border-agendar-borde', 'text-agendar'):
            with self.subTest(clase):
                self.assertIn(clase, seccion)

    def test_tiene_sus_columnas_y_las_otras_zonas_conservan_las_suyas(self):
        self.solicitado()
        self.pedido(-1)
        html = self.html()

        def columnas(ancla):
            return [texto(th) for th in
                    re.findall(r'<th\b[^>]*scope="col"[^>]*>(.*?)</th>', self.seccion(html, ancla), re.S)]

        self.assertEqual(columnas(self.ANCLA), ['Pedido', 'Cliente', 'Resumen', 'Solicitado', 'Estado', 'Acción'])
        self.assertEqual(columnas('zona-critica'),
                         ['Pedido', 'Cliente', 'Resumen', 'Entrega', 'Estado', 'Acción'])

    def test_en_solicitado_va_la_fecha_y_hace_cuantos_dias(self):
        pedido = self.solicitado()
        fila = self.filas(self.html())[pedido.pk]

        self.assertRegex(texto(fila), r'29 [Aa]go 2026 hace 47 días')
        self.assertIn(render_to_string('partials/_estado.html', {'estado': 'PENDIENTE'}).strip(), fila)

    def test_la_unica_accion_de_la_fila_es_asignar_fecha_y_lleva_a_editar_ese_pedido(self):
        primero = self.solicitado()
        segundo = self.solicitado()
        filas = self.filas(self.html())

        for pedido in (primero, segundo):
            with self.subTest(pedido=pedido.pk):
                fila = filas[pedido.pk]
                enlaces = re.findall(r'<a\b[^>]*>', fila)
                self.assertEqual(len(enlaces), 1)
                self.assertIn(f'href="/pedido/editar/{pedido.pk}/"', enlaces[0])
                self.assertIn(f'aria-label="Asignar fecha al pedido {pedido.pk}"', enlaces[0])
                self.assertIn('Asignar fecha', texto(fila))
                # Nada se escribe desde el tablero.
                self.assertNotIn('<button', fila)
                self.assertNotIn('<form', fila)
                destino = self.client.get(f'/pedido/editar/{pedido.pk}/')
                self.assertEqual(destino.context['form'].instance.pk, pedido.pk)

    def test_un_numero_de_cuatro_cifras_va_sin_separador_en_atributos_y_ruta(self):
        self.solicitado(id=1234)
        filas = self.filas(self.html())

        self.assertIn(f'#{localize(1234)}<', filas[1234])
        self.assertIn('href="/pedido/editar/1234/"', filas[1234])
        self.assertIn('aria-label="Asignar fecha al pedido 1234"', filas[1234])

    def test_en_el_celular_la_fila_entera_es_el_enlace(self):
        pedido = self.solicitado()
        html = self.html()

        apertura = re.search(rf'<tr[^>]*?data-pedido="{pedido.pk}"[^>]*>', html).group(0)
        self.assertIn('relative', apertura)
        self.assertIn('max-md:grid', apertura)
        celda = re.search(r'<td\b[^>]*data-accion-fila[^>]*>', self.filas(html)[pedido.pk]).group(0)
        for clase in ('max-md:absolute', 'max-md:inset-1'):
            self.assertIn(clase, celda)
        self.assertEqual(len(re.findall(rf'data-pedido="{pedido.pk}"', html)), 1)

    def test_sin_pedidos_por_agendar_la_zona_no_esta_en_la_pagina(self):
        self.pedido(-1)
        self.solicitado(estado='TERMINADO')
        html = self.html()

        self.assertNotIn(self.ANCLA, html)
        self.assertNotIn('Zona Por Agendar', html)


class CargaEnLaPantallaTests(_Pantalla):

    def test_son_ocho_columnas_con_su_cifra_y_una_destacada(self):
        for dias in (0, 2, 2, 7):
            self.pedido(dias)
        html = self.html()
        columnas = self.columnas_de_la_carga(html)

        self.assertEqual([re.match(r'\d+', texto(c)).group(0) for c in columnas],
                         ['1', '0', '2', '0', '0', '0', '0', '1'])
        self.assertIn('Hoy', texto(columnas[0]))
        self.assertEqual(['data-mas-exigente' in c for c in columnas], [n == 2 for n in range(8)])
        self.assertIn('Sábado 17', html)
        self.assertIn('2 entregas programadas', html)

    def test_una_sola_entrega_va_en_singular(self):
        self.pedido(1)

        self.assertIn('1 entrega programada', self.html())

    def test_sin_entregas_dice_sin_carga(self):
        self.pedido(-1)
        html = self.html()

        self.assertIn('Sin carga', html)
        self.assertIn('Todo tranquilo', html)
        self.assertEqual(len(self.columnas_de_la_carga(html)), 8)
        self.assertNotIn('data-mas-exigente', html)


class BarraDePresionTests(_Pantalla):

    def leyenda(self, html):
        return [texto(li) for li in re.findall(r'<li data-leyenda[^>]*>.*?</li>', html, re.S)]

    def test_los_pedidos_sin_fecha_tienen_su_tramo(self):
        for dias in (-1, 0, 9, None):
            self.pedido(dias)
        html = self.html()

        self.assertEqual(self.tramos(html),
                         {'atrasados': '25.0', 'esta_semana': '25.0', 'futuros': '25.0', 'sin_fecha': '25.0'})
        self.assertEqual(self.leyenda(html), ['1 Atrasados', '1 Esta semana', '1 Futuros', '1 Por agendar'])

    def test_un_tramo_en_cero_no_se_dibuja_pero_sale_en_la_leyenda(self):
        for dias in (-1, 0, 1):
            self.pedido(dias)
        html = self.html()

        self.assertEqual(self.tramos(html), {'atrasados': '33.33', 'esta_semana': '66.67'})
        self.assertEqual(self.leyenda(html), ['1 Atrasados', '2 Esta semana', '0 Futuros', '0 Por agendar'])

    def por_agendar_en_la_leyenda(self, html):
        return re.findall(r'<li data-leyenda[^>]*>.*?</li>', html, re.S)[-1]

    def test_por_agendar_va_en_violeta_y_enlaza_a_su_zona(self):
        self.pedido(None)
        html = self.html()
        leyenda = self.por_agendar_en_la_leyenda(html)

        self.assertIn('href="#zona-por-agendar"', leyenda)
        # El token `agendar` (DESIGN.md, sección 9), no un tono de Tailwind.
        self.assertRegex(leyenda, r'(?<![\w-])bg-agendar(?![\w-])')
        self.assertRegex(html, r'<rect data-tramo="sin_fecha"[^>]*class="fill-agendar stroke-agendar"')
        self.assertIn('0 futuros y 1 por agendar', html)    # el nombre accesible de la barra

    def test_sin_pedidos_por_agendar_la_leyenda_no_enlaza(self):
        self.pedido(-1)

        self.assertNotIn('<a ', self.por_agendar_en_la_leyenda(self.html()))

    def test_sin_pedidos_activos(self):
        self.pedido(-1, estado='TERMINADO')
        html = self.html()

        self.assertEqual(self.tramos(html), {})
        self.assertIn('Carga controlada', html)
        self.assertIn('Sin carga', html)
        self.assertEqual(self.filas(html), {})


class SinCodigoEnLineaNiParpadeoTests(SimpleTestCase):

    def test_las_plantillas_de_la_pantalla(self):
        base = Path(settings.BASE_DIR)
        for ruta in (base / 'pedidos/templates/pedidos/trabajo_semanal/trabajo_semanal.html',
                     base / 'templates/partials/_zona_pedidos.html'):
            plantilla = ruta.read_text(encoding='utf-8')
            for prohibido in ('style=', '<style', 'animate-', 'amber'):
                with self.subTest(plantilla=ruta.name, prohibido=prohibido):
                    self.assertNotIn(prohibido, plantilla)


class ConsultasTests(_Tablero):
    """Antes de la 15-05 la pantalla hacía 8. Ahora: sesión, usuario y una sola carga de pedidos activos."""

    CONSULTAS = 3

    def test_no_crecen_con_los_pedidos(self):
        with ayudas.congelar_hora():
            with self.assertNumQueries(self.CONSULTAS):
                self.client.get(RUTA)

        for dias in (-4, -1, 0, 0, 3, 7, 9, 20, None):
            self.pedido(dias)

        with ayudas.congelar_hora():
            with self.assertNumQueries(self.CONSULTAS):
                self.client.get(RUTA)

    def test_el_selector_carga_una_vez_con_el_cliente_y_no_vuelve_a_consultar(self):
        for dias in (-1, 0, 9, None):
            self.pedido(dias)

        with self.assertNumQueries(1):
            tablero = selector.tablero_semanal(HOY)
            for grupo in (tablero.activos, tablero.criticos, tablero.urgentes, tablero.normales,
                          tablero.por_agendar):
                [p.cliente.nombre for p in grupo]
            selector.carga_de_la_semana(tablero.urgentes, HOY)
            selector.tramos_de_presion(tablero)
