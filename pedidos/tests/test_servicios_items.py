"""Pruebas directas del servicio de ítems, sin cliente HTTP (07-02, paso 9).

La red de seguridad de la cantidad es `test_cantidades_items.py` (por las cuatro puertas HTTP). Aquí se
fija la forma del servicio: qué crea, en qué orden lee cada línea y qué excepciones deja salir.
"""
import json
from decimal import Decimal, InvalidOperation

from django.db import transaction
from django.test import SimpleTestCase, TestCase

from pedidos.models import ItemCotizacion, ItemPedido, Producto
from pedidos.services import items as servicio

from .factorias import crear_cotizacion, crear_pedido, crear_producto


class ADecimalTests(SimpleTestCase):
    """`a_decimal` (bloque F, AUD-02-015): la cantidad pasa a `Decimal` sin pasar por `float`.

    Se ejercitan las dos rutas de entrada: el **número** JSON que manda el navegador (`json.loads` lo
    devuelve como `float`, `int` o `bool`) y el **texto** que mandan las pruebas. La tabla de lo que se
    guarda con cada entrada, por las cuatro puertas HTTP, está en `test_cantidades_items.py`.
    """

    def convertir(self, crudo):
        return servicio.a_decimal(json.loads(crudo))

    def test_un_numero_json_no_arrastra_el_error_binario_del_float(self):
        # 0.1 como float es 0.1000000000000000055...; se convierte por su texto más corto, no por su valor exacto.
        for crudo, esperado in [('0.1', '0.1'), ('2.675', '2.675'), ('1.005', '1.005'), ('0.285', '0.285'),
                                ('4.35', '4.35'), ('1e-3', '0.001'), ('12345678.904', '12345678.904')]:
            with self.subTest(numero=crudo):
                resultado = self.convertir(crudo)
                self.assertIsInstance(resultado, Decimal)
                self.assertEqual(resultado, Decimal(esperado))

    def test_el_numero_y_el_texto_dan_lo_mismo(self):
        for crudo in ['2', '1.5', '0.5', '1.125', '2.675', '0.005', '-1', '0', '99999999.99', '1e2']:
            with self.subTest(valor=crudo):
                self.assertEqual(self.convertir(crudo), self.convertir(f'"{crudo}"'))

    def test_un_entero_json_se_convierte_sin_perder_nada(self):
        self.assertEqual(self.convertir('2'), Decimal(2))
        self.assertEqual(self.convertir('12345678901234567890'), Decimal('12345678901234567890'))

    def test_los_booleanos_valen_uno_y_cero_como_con_float(self):
        self.assertEqual(self.convertir('true'), Decimal(1))
        self.assertEqual(self.convertir('false'), Decimal(0))

    def test_un_texto_con_espacios_o_signo_se_acepta_como_con_float(self):
        for texto, esperado in [(' 3 ', '3'), ('\t3\n', '3'), (' 3', '3'), ('+2', '2'), ('5.', '5'), ('.5', '0.5'),
                                ('1e2', '1E+2'), ('1_000', '1000'), ('٣', '3'), ('-0', '-0')]:
            with self.subTest(texto=texto):
                self.assertEqual(servicio.a_decimal(texto), Decimal(esperado))

    def test_un_texto_que_no_es_numero_lanza_value_error_y_no_invalid_operation(self):
        # `Decimal('abc')` lanza `decimal.InvalidOperation`, que no es un `ValueError` y no está en
        # `ERRORES_DE_ITEM`: el aviso del formulario pasaría a la página 500 (E4 de la iteración).
        for texto in ['abc', '', ' ', '1,5', '1 2', '1.2.3', '0x10', '$5', '5%', '1__0', '_1', '1_', '--5', 'e5', '1e']:
            with self.subTest(texto=texto):
                with self.assertRaises(ValueError) as contexto:
                    servicio.a_decimal(texto)
                self.assertNotIsInstance(contexto.exception, InvalidOperation)
                self.assertTrue(issubclass(ValueError, servicio.ERRORES_DE_ITEM))

    def test_null_lista_y_objeto_lanzan_type_error(self):
        for crudo in ['null', '[]', '[1]', '[0,[1],0]', '{}']:
            with self.subTest(valor=crudo):
                with self.assertRaises(TypeError):
                    self.convertir(crudo)

    def test_las_formas_no_finitas_que_float_aceptaba_salen_no_finitas(self):
        # El campo las rechaza al guardar (`ValidationError`, la página 500): igual que antes.
        for crudo in ['NaN', 'Infinity', '-Infinity', '"nan"', '"+nan"', '"-NaN"', '"inf"', '"-inf"', '" Infinity "',
                      '"iNfInItY"']:
            with self.subTest(valor=crudo):
                self.assertFalse(self.convertir(crudo).is_finite())

    def test_las_formas_no_finitas_que_float_rechazaba_siguen_siendo_un_aviso(self):
        # `Decimal` acepta `sNaN` y `NaN123`; `float` los rechazaba con `ValueError`.
        for texto in ['snan', '-sNaN', 'nan123', 'NaN0', 'infinit', 'infinityx']:
            with self.subTest(texto=texto):
                with self.assertRaises(ValueError):
                    servicio.a_decimal(texto)

    def test_lo_que_un_float_no_puede_representar_sigue_dando_un_valor_no_finito(self):
        # Antes daba `inf` (página 500); un `Decimal` con ese exponente llegaría a MySQL con miles de
        # millones de cifras: se devuelve `Infinity`, sin construir nada enorme.
        for crudo in ['1e400', '-1e400', '"1e400"', '"1e999999999"', '"-1e999999999"', '1' + '0' * 400]:
            with self.subTest(valor=crudo[:20]):
                self.assertFalse(self.convertir(crudo).is_finite())
        # El borde: el mayor `float` pasa; la mitad hacia 2**1024, no.
        self.assertTrue(servicio.a_decimal('1.7976931348623157e308').is_finite())
        self.assertFalse(servicio.a_decimal('1.797693134862315808e308').is_finite())

    def test_lo_que_un_float_dejaba_en_cero_vale_cero(self):
        # Bajo `1e-400` (sin incluirlo): un valor así no cambia lo que se guarda (0.00) y no vale la pena
        # mandarle a MySQL un texto de hasta mil millones de ceros.
        for texto in ['1e-401', '-1e-401', '1e-999999999', '0e-999999']:
            with self.subTest(texto=texto):
                self.assertEqual(servicio.a_decimal(texto), 0)
                self.assertTrue(servicio.a_decimal(texto).is_finite())

    def test_no_se_usa_float_para_convertir(self):
        # `Decimal(float)` y `Decimal(str(float))` dan resultados distintos: la ruta correcta es el texto más corto.
        self.assertNotEqual(Decimal(2.675), servicio.a_decimal(2.675))
        self.assertEqual(servicio.a_decimal(2.675), Decimal('2.675'))

    def test_con_mas_de_diez_cifras_el_valor_es_el_exacto(self):
        # Hasta 10 cifras significativas el resultado guardado es el mismo de antes (240.000 casos medidos).
        # Con más de 10, el campo redondeaba a 10 cifras al recibir un `float` y MySQL volvía a redondear:
        # 1234567.8949 se guardaba como 1234567.90. `a_decimal` entrega el valor exacto (ver
        # `CantidadConMasDeDiezCifrasTests`).
        self.assertEqual(servicio.a_decimal(json.loads('1234567.8949')), Decimal('1234567.8949'))


def linea(producto, cantidad='1', precio=1_000, **cambios):
    datos = {'producto_id': str(producto.pk), 'cantidad': cantidad, 'precio_unitario': precio}
    datos.update(cambios)
    return datos


class CrearItemsTests(TestCase):
    def setUp(self):
        self.producto = crear_producto(valor_neto=10_000)
        self.otro = crear_producto(valor_neto=5_000)

    def test_crea_los_items_de_un_pedido_en_orden(self):
        pedido = crear_pedido()
        items_json = json.dumps([linea(self.producto, '2.5', 4_000), linea(self.otro, 1, 7_000)])

        servicio.crear_items_de_pedido(pedido, items_json)

        self.assertEqual(list(pedido.items.order_by('pk').values_list('producto_id', 'cantidad', 'precio_unitario')),
                         [(self.producto.pk, Decimal('2.50'), 4_000), (self.otro.pk, Decimal('1.00'), 7_000)])

    def test_crea_los_items_de_una_cotizacion(self):
        cotizacion = crear_cotizacion()

        servicio.crear_items_de_cotizacion(cotizacion, json.dumps([linea(self.producto, '3', 2_000)]))

        self.assertEqual(list(cotizacion.items.values_list('producto_id', 'cantidad', 'precio_unitario')),
                         [(self.producto.pk, Decimal('3.00'), 2_000)])
        self.assertEqual(ItemPedido.objects.count(), 0)

    def test_una_lista_vacia_no_crea_nada(self):
        pedido = crear_pedido()

        servicio.crear_items_de_pedido(pedido, '[]')

        self.assertEqual(pedido.items.count(), 0)

    def test_cada_linea_falla_con_una_de_las_excepciones_conocidas(self):
        casos = [
            ('producto inexistente', json.dumps([linea(self.producto, producto_id='999999')]), Producto.DoesNotExist),
            ('JSON inválido', '[{"producto_id":', json.JSONDecodeError),
            ('clave ausente', json.dumps([{'cantidad': '1', 'precio_unitario': 1_000}]), KeyError),
            ('cantidad no numérica', json.dumps([linea(self.producto, cantidad='abc')]), ValueError),
            ('precio no numérico', json.dumps([linea(self.producto, precio='abc')]), ValueError),
            ('cantidad nula', json.dumps([linea(self.producto, cantidad=None)]), TypeError),
        ]
        for descripcion, items_json, excepcion in casos:
            with self.subTest(descripcion):
                with self.assertRaises(excepcion):
                    servicio.crear_items_de_pedido(crear_pedido(), items_json)

    def test_las_excepciones_conocidas_estan_en_la_tupla_de_la_vista(self):
        for excepcion in (Producto.DoesNotExist, json.JSONDecodeError, KeyError, ValueError, TypeError):
            with self.subTest(excepcion=excepcion.__name__):
                self.assertTrue(issubclass(excepcion, servicio.ERRORES_DE_ITEM))

    def test_la_segunda_linea_que_falla_deja_a_la_primera_creada_hasta_que_el_bloque_revierte(self):
        # El servicio no abre transacción: la abre quien lo llama. Dentro del bloque la primera línea
        # ya existe; al salir la excepción del bloque, el pedido queda sin ítems (03-02).
        pedido = crear_pedido()
        items_json = json.dumps([linea(self.producto), linea(self.otro, cantidad='abc')])

        with self.assertRaises(ValueError):
            with transaction.atomic():
                servicio.crear_items_de_pedido(pedido, items_json)
                self.fail('la segunda línea debía fallar')  # pragma: no cover

        self.assertEqual(pedido.items.count(), 0)

    def test_la_primera_linea_se_crea_antes_de_leer_la_segunda(self):
        pedido = crear_pedido()
        items_json = json.dumps([linea(self.producto), linea(self.otro, precio='abc')])
        try:
            with transaction.atomic():
                try:
                    servicio.crear_items_de_pedido(pedido, items_json)
                except ValueError:
                    self.assertEqual(pedido.items.count(), 1)
                    raise
        except ValueError:
            pass
        self.assertEqual(pedido.items.count(), 0)

    def test_el_servicio_no_abre_transaccion_ni_registra_eventos(self):
        # El docstring del módulo nombra el bloque de quien llama: se comprueban los nombres que usa el código.
        for nombre in ('transaction', 'registrar_evento'):
            self.assertFalse(hasattr(servicio, nombre), nombre)
