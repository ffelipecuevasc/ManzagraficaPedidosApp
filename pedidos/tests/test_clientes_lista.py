"""La lista de clientes paginada (07-04, D2 y P2 A, AUD-01-017).

De a 10, como las otras listas; orden `-id` (el más nuevo primero) con el «principal» desempatado por el
id menor; la búsqueda se conserva (codificada) en los enlaces de página; las tarjetas de total, activos y
principal cubren todos los clientes filtrados, no solo la página; y el número de consultas no crece con
los clientes.
"""
import warnings

from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext

from pedidos.models import Cliente

from . import factorias

LISTA = '/clientes/lista/'


def crear_clientes(cantidad, **campos):
    return [factorias.crear_cliente(**campos) for _ in range(cantidad)]


def ids_de_la_pagina(respuesta):
    return [cliente.pk for cliente in respuesta.context['clientes']]


class PaginacionTests(TestCase):
    def setUp(self):
        self.client.force_login(factorias.crear_usuario())

    def test_de_a_diez_con_su_pie(self):
        crear_clientes(25)

        primera = self.client.get(LISTA)
        ultima = self.client.get(LISTA, {'page': 3})

        self.assertEqual(len(ids_de_la_pagina(primera)), 10)
        self.assertEqual(primera.context['page_obj'].paginator.num_pages, 3)
        self.assertContains(primera, 'Página 1 de 3')
        self.assertEqual(len(ids_de_la_pagina(ultima)), 5)

    def test_una_pagina_fuera_de_rango_entrega_la_ultima_y_una_no_numerica_la_primera(self):
        crear_clientes(25)

        self.assertEqual(self.client.get(LISTA, {'page': 99}).context['page_obj'].number, 3)
        self.assertEqual(self.client.get(LISTA, {'page': 'abc'}).context['page_obj'].number, 1)

    def test_el_orden_es_el_mas_nuevo_primero_y_las_paginas_no_repiten_ni_pierden_filas(self):
        creados = crear_clientes(25)

        vistos = []
        for pagina in (1, 2, 3):
            vistos += ids_de_la_pagina(self.client.get(LISTA, {'page': pagina}))

        self.assertEqual(vistos, sorted((c.pk for c in creados), reverse=True))

    def test_paginar_no_emite_la_advertencia_de_lista_sin_orden(self):
        crear_clientes(12)

        with warnings.catch_warnings():
            warnings.simplefilter('error')
            respuesta = self.client.get(LISTA, {'page': 2})

        self.assertEqual(respuesta.status_code, 200)

    def test_sin_mas_de_diez_no_hay_pie(self):
        crear_clientes(10)

        respuesta = self.client.get(LISTA)

        self.assertFalse(respuesta.context['is_paginated'])
        self.assertNotContains(respuesta, 'Página 1 de')

    def test_sin_clientes_sale_el_estado_vacio(self):
        respuesta = self.client.get(LISTA)

        self.assertContains(respuesta, 'No hay clientes registrados')
        self.assertEqual(respuesta.context['total_clientes'], 0)


class TotalesTests(TestCase):
    def setUp(self):
        self.client.force_login(factorias.crear_usuario())

    def test_total_activos_y_principal_cubren_todos_los_clientes_y_no_solo_la_pagina(self):
        # 25 clientes; el más antiguo (última página con `-id`) es el principal, con 3 pedidos.
        clientes = crear_clientes(25)
        principal = clientes[0]
        for _ in range(3):
            factorias.crear_pedido(cliente=principal, valor_venta=1_000)
        for cliente in clientes[1:12]:
            factorias.crear_pedido(cliente=cliente, valor_venta=1_000)

        respuesta = self.client.get(LISTA)   # la página 1 no contiene al principal

        self.assertNotIn(principal.pk, ids_de_la_pagina(respuesta))
        self.assertEqual(respuesta.context['total_clientes'], 25)
        self.assertEqual(respuesta.context['clientes_activos'], 12)
        self.assertEqual(respuesta.context['top_cliente'].pk, principal.pk)
        self.assertEqual(respuesta.context['top_cliente'].total_pedidos, 3)

    def test_el_empate_del_principal_lo_gana_el_id_menor(self):
        a, b = crear_clientes(2)
        for cliente in (a, b):
            factorias.crear_pedido(cliente=cliente, valor_venta=1_000)

        self.assertEqual(self.client.get(LISTA).context['top_cliente'].pk, a.pk)

    def test_con_busqueda_los_totales_son_los_del_filtro(self):
        alfas = crear_clientes(15, nombre='Alfa')
        crear_clientes(10, nombre='Beta')
        factorias.crear_pedido(cliente=alfas[0], valor_venta=1_000)

        respuesta = self.client.get(LISTA, {'busqueda': 'Alfa'})

        self.assertEqual(respuesta.context['total_clientes'], 15)
        self.assertEqual(respuesta.context['clientes_activos'], 1)
        self.assertEqual(respuesta.context['page_obj'].paginator.num_pages, 2)
        self.assertEqual(respuesta.context['top_cliente'].pk, alfas[0].pk)


class BusquedaEnLosEnlacesTests(TestCase):
    def setUp(self):
        self.client.force_login(factorias.crear_usuario())

    def test_la_busqueda_se_conserva_al_pasar_de_pagina(self):
        crear_clientes(25, nombre='Alfa')

        primera = self.client.get(LISTA, {'busqueda': 'Alfa'})
        segunda = self.client.get(LISTA, {'busqueda': 'Alfa', 'page': 2})

        self.assertContains(primera, '?page=2&amp;busqueda=Alfa')
        self.assertContains(segunda, '?page=1&amp;busqueda=Alfa')
        self.assertContains(segunda, '?page=3&amp;busqueda=Alfa')

    def test_una_busqueda_con_ampersand_y_espacios_va_codificada(self):
        crear_clientes(12, nombre='Tom & Jerry')

        respuesta = self.client.get(LISTA, {'busqueda': 'Tom & Jerry'})

        self.assertEqual(respuesta.context['total_clientes'], 12)
        self.assertContains(respuesta, '?page=2&amp;busqueda=Tom%20%26%20Jerry')

    def test_el_siguiente_enlace_lleva_a_las_filas_del_mismo_filtro(self):
        crear_clientes(11, nombre='Alfa')
        crear_clientes(11, nombre='Beta')

        segunda = self.client.get(LISTA, {'busqueda': 'Alfa', 'page': 2})

        self.assertEqual(len(ids_de_la_pagina(segunda)), 1)
        self.assertEqual(segunda.context['clientes'][0].nombre, 'Alfa')


class ConsultasTests(TestCase):
    def setUp(self):
        self.client.force_login(factorias.crear_usuario())

    def consultas(self, **parametros):
        self.client.get(LISTA, parametros)   # calienta la sesión
        with CaptureQueriesContext(connection) as capturadas:
            self.client.get(LISTA, parametros)
        return len(capturadas)

    def test_el_numero_de_consultas_no_crece_con_los_clientes(self):
        for cliente in crear_clientes(25):
            factorias.crear_pedido(cliente=cliente, valor_venta=1_000)
        con_25 = self.consultas()
        for cliente in crear_clientes(75):
            factorias.crear_pedido(cliente=cliente, valor_venta=1_000)
        con_100 = self.consultas()
        con_100_pagina_ultima = self.consultas(page=10)

        self.assertEqual(Cliente.objects.count(), 100)
        self.assertEqual(con_25, con_100)
        self.assertEqual(con_100, con_100_pagina_ultima)
