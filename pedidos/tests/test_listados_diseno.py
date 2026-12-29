"""Listados con el sistema de diseño (iteración 15-08, etapa A).

Se escribieron antes de tocar las plantillas, salvo los casos que ya se cumplían y quedan como
caracterización (los enlaces de página con búsqueda y filtro).

Los enlaces de página no cambian en esta iteración (decidido el 2026-12-29): conservan la búsqueda y el
filtro, pero no el orden elegido. Por eso ninguna prueba de aquí exige `orden` en ellos.
"""
import re
import tempfile
from datetime import date
from pathlib import Path

from django.template.loader import render_to_string
from django.test import TestCase, override_settings
from django.urls import reverse

from .factorias import (
    crear_cliente, crear_cotizacion, crear_pago, crear_pedido, crear_producto, crear_superusuario,
)
from .test_parciales import enlaces_de_pagina, texto

LISTADOS = ('lista_pedidos', 'lista_cotizaciones', 'lista_pagos', 'lista_clientes', 'lista_productos',
            'respaldar_bd')
ESTADOS_COTIZACION = {
    'BORRADOR': ('Borrador', 'bg-slate-400'),
    'ENVIADA': ('Enviada', 'bg-blue-500'),
    'ACEPTADA': ('Aceptada', 'bg-emerald-500'),
    'EXPIRADA': ('Expirada', 'bg-orange-500'),
    'RECHAZADA': ('Rechazada', 'bg-red-500'),
}


def contenido(html):
    """Lo que dibuja la pantalla, sin el menú ni el pie."""
    return html.split('<main', 1)[1].split('<footer', 1)[0]


def filas(html):
    cuerpo = re.search(r'<tbody[^>]*>(.*?)</tbody>', contenido(html), re.S)
    return re.findall(r'<tr[^>]*>(.*?)</tr>', cuerpo.group(1), re.S)


def nombres_accesibles(html):
    return re.findall(r'<(?:a|button)\b[^>]*?aria-label="([^"]*)"', contenido(html))


class ListadosBase(TestCase):
    """Superusuario (respaldos lo exige) y una carpeta temporal como `BASE_DIR`, con un respaldo ficticio."""

    def setUp(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        (Path(carpeta.name) / 'backups').mkdir()
        self.respaldo = f'respaldo_{date(2026, 12, 1):%d-%m-%Y}_10-00-00.sql'
        (Path(carpeta.name) / 'backups' / self.respaldo).write_text('ficticio', encoding='utf-8')
        parche = override_settings(BASE_DIR=Path(carpeta.name))
        parche.enable()
        self.addCleanup(parche.disable)
        self.client.force_login(crear_superusuario())

    def pagina(self, nombre, **consulta):
        respuesta = self.client.get(reverse(nombre), consulta)
        self.assertEqual(respuesta.status_code, 200)
        return respuesta.content.decode()


class EstadosTests(ListadosBase):

    def test_ninguna_pantalla_dice_completado(self):
        pedido = crear_pedido(estado='TERMINADO')
        crear_pago(pedido=pedido)
        for nombre in LISTADOS:
            with self.subTest(listado=nombre):
                self.assertNotIn('Completado', texto(contenido(self.pagina(nombre))))
        detalle = self.client.get(reverse('detalle_pedido', args=[pedido.pk])).content.decode()
        self.assertNotIn('Completado', texto(contenido(detalle)))

    def test_el_listado_de_pedidos_usa_la_pieza_de_estado(self):
        for estado in ('PENDIENTE', 'EN_PROCESO', 'TERMINADO'):
            with self.subTest(estado=estado):
                crear_pedido(estado=estado)
                fila = filas(self.pagina('lista_pedidos', estado=estado))[0]
                self.assertIn(render_to_string('partials/_estado.html', {'estado': estado}).strip(), fila)

    def test_las_cotizaciones_usan_la_misma_pieza_con_sus_estados(self):
        for estado, (nombre, punto) in ESTADOS_COTIZACION.items():
            with self.subTest(estado=estado):
                pieza = render_to_string('partials/_estado.html', {'estado': estado}).strip()
                self.assertEqual(texto(pieza), nombre)
                self.assertIn(punto, pieza)
                crear_cotizacion(estado=estado)
                self.assertIn(pieza, filas(self.pagina('lista_cotizaciones', estado=estado))[0])


class NombresAccesiblesTests(ListadosBase):
    """Cada botón de solo ícono de una fila dice sobre qué registro actúa."""

    def assert_nombres(self, nombre_ruta, esperados):
        self.assertEqual(nombres_accesibles('<main' + ''.join(filas(self.pagina(nombre_ruta)))), esperados)

    def test_pedidos_con_el_numero(self):
        pedido = crear_pedido()
        self.assert_nombres('lista_pedidos', [f'{accion} el pedido {pedido.pk}'
                                              for accion in ('Ver', 'Editar', 'Eliminar')])

    def test_cotizaciones_con_el_folio(self):
        cotizacion = crear_cotizacion()
        self.assert_nombres('lista_cotizaciones', [f'{accion} la cotización {cotizacion.folio}'
                                                   for accion in ('Ver', 'Editar', 'Eliminar')])

    def test_una_cotizacion_aceptada_solo_se_ve(self):
        cotizacion = crear_cotizacion(estado='ACEPTADA')
        self.assert_nombres('lista_cotizaciones', [f'Ver la cotización {cotizacion.folio}'])

    def test_pagos_con_el_numero(self):
        pago = crear_pago()
        self.assert_nombres('lista_pagos', [f'{accion} el pago {pago.pk}'
                                            for accion in ('Ver', 'Editar', 'Eliminar')])

    def test_clientes_con_el_nombre(self):
        crear_cliente(nombre='Alfa & Beta')
        self.assert_nombres('lista_clientes', ['Editar el cliente Alfa &amp; Beta',
                                               'Eliminar el cliente Alfa &amp; Beta'])

    def test_productos_con_el_nombre(self):
        crear_producto(nombre='Lienzo')
        self.assert_nombres('lista_productos', ['Ver la ficha de Lienzo', 'Editar el producto Lienzo',
                                                'Eliminar el producto Lienzo'])

    def test_respaldos_con_el_archivo_en_un_solo_enlace(self):
        self.assert_nombres('respaldar_bd', [f'Descargar {self.respaldo}'])


class TablaComunTests(ListadosBase):

    def setUp(self):
        super().setUp()
        self.cliente_alfa = crear_cliente(nombre='Alfa Cliente')
        crear_pago(pedido=crear_pedido(cliente=self.cliente_alfa))
        crear_cotizacion(cliente=self.cliente_alfa)
        crear_producto(nombre='Lienzo')

    def test_cada_fila_tiene_un_encabezado_con_el_nombre(self):
        esperados = {
            'lista_pedidos': 'Alfa Cliente', 'lista_cotizaciones': 'Alfa Cliente',
            'lista_pagos': 'Alfa Cliente', 'lista_clientes': 'Alfa Cliente',
            'lista_productos': 'Lienzo', 'respaldar_bd': self.respaldo,
        }
        for nombre, esperado in esperados.items():
            with self.subTest(listado=nombre):
                encabezados = [texto(celda) for fila in filas(self.pagina(nombre))
                               for celda in re.findall(r'<th\b[^>]*scope="row"[^>]*>(.*?)</th>', fila, re.S)]
                self.assertTrue(any(esperado in celda for celda in encabezados), encabezados)

    def test_cada_tabla_se_vuelve_lista_bajo_768_px_sin_dejar_de_anunciarse_como_tabla(self):
        for nombre in LISTADOS:
            with self.subTest(listado=nombre):
                html = contenido(self.pagina(nombre))
                tabla = re.search(r'<table\b[^>]*>', html).group(0)
                self.assertIn('role="table"', tabla)
                self.assertIn('max-md:block', tabla)
                for fila in re.findall(r'<tr\b[^>]*>', html):
                    self.assertIn('role="row"', fila)

    def test_ningun_texto_baja_de_12_px(self):
        for nombre in LISTADOS:
            with self.subTest(listado=nombre):
                self.assertNotRegex(contenido(self.pagina(nombre)), r'text-\[(?:\d|1[01])px\]')

    def test_los_encabezados_que_ordenan_son_botones_con_aria_sort_en_su_celda(self):
        html = contenido(self.pagina('lista_pedidos', orden='-id'))
        campos = ['id', 'cliente__nombre', 'estado', 'fecha_entrega']
        self.assertEqual(re.findall(r'<button type="button" data-sort="([^"]+)"[^>]*class="sortable\b', html), campos)
        celdas = re.findall(r'<th\b([^>]*)>(.*?)</th>', re.search(r'<thead.*?</thead>', html, re.S).group(0), re.S)
        ordenadas = [(atributos, cuerpo) for atributos, cuerpo in celdas if 'aria-sort' in atributos]
        self.assertEqual(len(ordenadas), 1)
        self.assertIn('aria-sort="descending"', ordenadas[0][0])
        self.assertIn('data-sort="id"', ordenadas[0][1])
        self.assertNotIn('data-sort', ''.join(atributos for atributos, _ in celdas))

    def test_index_js_ordena_desde_los_botones(self):
        # Desde la ubicación de este archivo: aquí `BASE_DIR` apunta a la carpeta temporal.
        codigo = (Path(__file__).resolve().parents[2] / 'static/js/index.js').read_text(encoding='utf-8')
        self.assertIn("querySelectorAll('button.sortable')", codigo)
        self.assertNotIn('th.sortable', codigo)

    def test_la_busqueda_va_dentro_del_recuadro_de_la_tabla_y_tiene_nombre(self):
        nombres = {
            'lista_pedidos': 'Buscar pedidos', 'lista_cotizaciones': 'Buscar cotizaciones',
            'lista_clientes': 'Buscar clientes', 'lista_productos': 'Buscar productos',
        }
        for nombre, etiqueta in nombres.items():
            with self.subTest(listado=nombre):
                html = contenido(self.pagina(nombre))
                recuadro = re.search(r'<section\b[^>]*data-listado[^>]*>.*?</section>', html, re.S)
                self.assertIsNotNone(recuadro)
                self.assertRegex(recuadro.group(0), rf'<input type="search"[^>]*aria-label="{etiqueta}"')
                self.assertIn('<table', recuadro.group(0))


class FiltrosDePedidosTests(ListadosBase):

    def filtros(self, **consulta):
        html = contenido(self.pagina('lista_pedidos', **consulta))
        grupo = re.search(r'<nav\b[^>]*aria-label="Filtrar por estado"[^>]*>(.*?)</nav>', html, re.S)
        self.assertIsNotNone(grupo)
        return re.findall(r'<a\b([^>]*)>(.*?)</a>', grupo.group(1), re.S)

    def test_cuatro_filtros_con_su_cantidad_y_sus_enlaces_de_siempre(self):
        for estado, cantidad in (('PENDIENTE', 3), ('EN_PROCESO', 2), ('TERMINADO', 1)):
            for _ in range(cantidad):
                crear_pedido(estado=estado)
        filtros = self.filtros()
        self.assertEqual([texto(cuerpo) for _, cuerpo in filtros],
                         ['Todos 6', 'Pendientes 3', 'En proceso 2', 'Terminados 1'])
        self.assertEqual([re.search(r'href="([^"]*)"', atributos).group(1) for atributos, _ in filtros],
                         [reverse('lista_pedidos'), '?estado=PENDIENTE', '?estado=EN_PROCESO', '?estado=TERMINADO'])

    def test_solo_el_activo_lleva_aria_current_y_borde_amarillo(self):
        for consulta, activo in (({}, 0), ({'estado': 'EN_PROCESO'}, 2)):
            with self.subTest(consulta=consulta):
                for posicion, (atributos, _) in enumerate(self.filtros(**consulta)):
                    # "true" y no "page": la página actual ya la marca el menú, y solo puede haber una.
                    self.assertEqual('aria-current="true"' in atributos, posicion == activo)
                    self.assertNotIn('aria-current="page"', atributos)
                    self.assertEqual('border-marca' in atributos, posicion == activo)


class PaginacionTests(ListadosBase):

    def setUp(self):
        super().setUp()
        cliente = crear_cliente(nombre='Alfa Cliente')
        for i in range(11):
            crear_pago(pedido=crear_pedido(cliente=cliente))
            crear_cotizacion(cliente=cliente)
            crear_producto(nombre=f'Alfa Producto {i}')
            crear_cliente(nombre=f'Alfa Otro {i}')

    def test_los_cinco_listados_anuncian_la_paginacion_en_castellano(self):
        for nombre in ('lista_pedidos', 'lista_cotizaciones', 'lista_pagos', 'lista_clientes', 'lista_productos'):
            with self.subTest(listado=nombre):
                html = self.pagina(nombre)
                self.assertEqual(len(re.findall(r'<nav\b[^>]*aria-label="Paginación"', html)), 1)
                self.assertNotIn('Pagination', html)

    def test_pedidos_y_cotizaciones_muestran_los_controles_en_el_celular(self):
        for nombre in ('lista_pedidos', 'lista_cotizaciones'):
            for pagina, visible in ((1, 'Página siguiente'), (2, 'Página anterior')):
                with self.subTest(listado=nombre, pagina=pagina):
                    html = self.pagina(nombre, page=pagina)
                    pie = re.search(r'<div data-paginacion\b.*?</nav>', html, re.S).group(0)
                    self.assertNotRegex(pie, r'class="[^"]*\bhidden\b')
                    self.assertRegex(pie, rf'<a href="\?page=\d"[^>]*aria-label="{visible}"')

    def test_los_enlaces_de_pagina_conservan_busqueda_y_filtro_tambien_con_un_orden_elegido(self):
        html = self.pagina('lista_pedidos', busqueda='Alfa', estado='PENDIENTE', orden='id')
        self.assertEqual(enlaces_de_pagina(html), ['?page=2&busqueda=Alfa&estado=PENDIENTE'])

    def test_ninguna_plantilla_dice_pagination(self):
        raiz = Path(__file__).resolve().parents[2]
        for carpeta in (raiz / 'templates', raiz / 'pedidos' / 'templates'):
            for ruta in carpeta.rglob('*.html'):
                with self.subTest(plantilla=ruta.name):
                    self.assertNotIn('Pagination', ruta.read_text(encoding='utf-8'))
