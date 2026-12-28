"""Script versionado `scripts/diagnostico/sembrar_base_e2e.py` (08-01, paso 3; D3).

Dos guardias:

- **G1 (negativa).** El script se niega a correr si la base no es `manzagrafica_e2e`, si el servidor no es
  local, si `DATABASE_URL` está definida o si falta el nombre, y sale sin tocar ninguna fila. Son
  `SimpleTestCase`: si el script intentara consultar la base, Django haría fallar la prueba.
- **G2 (siembra).** Con la base de pruebas efímera de Django, `sembrar(hoy)` deja el volumen declarado, es
  repetible y el selector real del tablero (`tablero_semanal`) clasifica exactamente 5 críticos, 27 urgentes,
  2 futuros y 4 por agendar (15-06). Nada de esto toca `manzagrafica_e2e`: la siembra real se corre a mano.
"""
import contextlib
import importlib.util
import io
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
from unittest import mock

from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase, override_settings

from pedidos.models import Cliente, Cotizacion, ItemPedido, Pago, Pedido, Producto
from pedidos.selectors.trabajo_semanal import dia_peak, tablero_semanal
from pedidos.tests.factorias import crear_cotizacion, crear_pago, crear_pedido, crear_usuario

RUTA_SCRIPT = Path(__file__).resolve().parents[2] / 'scripts' / 'diagnostico' / 'sembrar_base_e2e.py'
BASE_E2E = 'manzagrafica_e2e'


def cargar_script():
    spec = importlib.util.spec_from_file_location('sembrar_base_e2e', RUTA_SCRIPT)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def ejecutar(script, argv=()):
    salida = io.StringIO()
    with contextlib.redirect_stdout(salida):
        codigo = script.main(list(argv))
    return codigo, salida.getvalue()


class G1NegativaTests(SimpleTestCase):
    """G1: la siembra se niega antes de hacer ninguna consulta."""

    def setUp(self):
        self.script = cargar_script()

    def test_motivo_de_rechazo_es_nulo_solo_con_la_base_e2e_local_y_sin_database_url(self):
        for host in ('', '127.0.0.1', 'localhost'):
            with self.subTest(host=host):
                self.assertIsNone(self.script.motivo_rechazo(BASE_E2E, host, ''))
                self.assertIsNone(self.script.motivo_rechazo(BASE_E2E, host, None))

    def test_motivo_de_rechazo_con_cualquier_otra_base(self):
        for nombre in ('manzagrafica_local', 'manzagrafica_replica', 'manzagrafica', 'test_manzagrafica',
                       'manzagrafica_e2e_2', 'MANZAGRAFICA_E2E'):
            with self.subTest(base=nombre):
                motivo = self.script.motivo_rechazo(nombre, '127.0.0.1', '')
                self.assertIsNotNone(motivo)
                self.assertIn(BASE_E2E, motivo)

    def test_motivo_de_rechazo_si_falta_el_nombre(self):
        for nombre in ('', None):
            with self.subTest(nombre=nombre):
                self.assertIsNotNone(self.script.motivo_rechazo(nombre, '127.0.0.1', ''))

    def test_motivo_de_rechazo_con_servidor_remoto(self):
        motivo = self.script.motivo_rechazo(BASE_E2E, 'bd.ejemplo.invalido', '')
        self.assertIn('no es local', motivo)

    def test_motivo_de_rechazo_con_database_url_y_sin_imprimirla(self):
        motivo = self.script.motivo_rechazo(BASE_E2E, '127.0.0.1', 'mysql://usuario:clave@servidor.remoto/bd')
        self.assertIn('DATABASE_URL', motivo)
        self.assertNotIn('clave', motivo)

    def test_main_se_niega_con_la_base_de_pruebas_sin_consultar_ni_sembrar(self):
        # Durante la suite la base activa es `test_manzagrafica`, que no es `manzagrafica_e2e`.
        with mock.patch.object(self.script, 'sembrar') as sembrar:
            codigo, salida = ejecutar(self.script)
        self.assertEqual(codigo, 2)
        self.assertIn('NO SE EJECUTA', salida)
        self.assertIn(BASE_E2E, salida)
        sembrar.assert_not_called()

    def test_main_se_niega_con_la_base_local_o_la_replica(self):
        for nombre in ('manzagrafica_local', 'manzagrafica_replica', 'manzagrafica'):
            with self.subTest(base=nombre):
                with mock.patch.dict(settings.DATABASES['default'], {'NAME': nombre}), \
                        mock.patch.object(self.script, 'sembrar') as sembrar:
                    codigo, salida = ejecutar(self.script)
                self.assertEqual(codigo, 2)
                self.assertIn(f'{nombre!r}', salida)
                sembrar.assert_not_called()

    def test_main_se_niega_con_un_servidor_no_local_aunque_la_base_sea_e2e(self):
        with mock.patch.dict(settings.DATABASES['default'], {'NAME': BASE_E2E, 'HOST': 'bd.ejemplo.invalido'}), \
                mock.patch.object(self.script, 'sembrar') as sembrar:
            codigo, salida = ejecutar(self.script)
        self.assertEqual(codigo, 2)
        self.assertIn('no es local', salida)
        sembrar.assert_not_called()

    def test_main_se_niega_con_database_url_aunque_la_base_sea_e2e(self):
        with mock.patch.dict(settings.DATABASES['default'], {'NAME': BASE_E2E, 'HOST': '127.0.0.1'}), \
                override_settings(DATABASE_URL='mysql://usuario:clave@servidor.remoto:3306/manzagrafica'), \
                mock.patch.object(self.script, 'sembrar') as sembrar:
            codigo, salida = ejecutar(self.script)
        self.assertEqual(codigo, 2)
        self.assertIn('DATABASE_URL', salida)
        self.assertNotIn('clave', salida)          # nunca imprime la cadena de conexión
        sembrar.assert_not_called()

    def test_main_se_niega_si_falta_el_nombre_de_la_base(self):
        with mock.patch.dict(settings.DATABASES['default'], {'NAME': ''}), \
                mock.patch.object(self.script, 'sembrar') as sembrar:
            codigo, salida = ejecutar(self.script)
        self.assertEqual(codigo, 2)
        self.assertIn('NO SE EJECUTA', salida)
        sembrar.assert_not_called()

    def test_main_no_acepta_opciones_que_salten_la_guardia(self):
        # No existe ninguna opción para forzar otra base: argparse sale con 2 (SystemExit) ante una desconocida.
        with mock.patch.object(self.script, 'sembrar') as sembrar, \
                contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as contexto:
                ejecutar(self.script, ['--base', 'manzagrafica_replica'])
        self.assertEqual(contexto.exception.code, 2)
        sembrar.assert_not_called()


class G1SegundaBarreraTests(TestCase):
    """G1: aunque la configuración diga `manzagrafica_e2e`, se comprueba la base realmente conectada."""

    def setUp(self):
        self.script = cargar_script()

    def test_la_base_conectada_de_las_pruebas_no_es_e2e(self):
        with self.assertRaises(self.script.ErrorDeSiembra):
            self.script.verificar_base_conectada()

    def test_main_se_detiene_si_la_configuracion_miente_y_no_siembra(self):
        crear_pedido()
        with mock.patch.dict(settings.DATABASES['default'], {'NAME': BASE_E2E, 'HOST': '127.0.0.1'}), \
                mock.patch.object(self.script, 'sembrar') as sembrar:
            codigo, salida = ejecutar(self.script)
        self.assertEqual(codigo, 1)
        self.assertIn('base conectada', salida)
        sembrar.assert_not_called()
        self.assertEqual(Pedido.objects.count(), 1)


class G2SiembraTests(TestCase):
    """G2: volumen, repetibilidad y zonas de Trabajo Semanal."""

    HOY = date(2026, 12, 17)

    def setUp(self):
        self.script = cargar_script()

    def zonas(self, hoy):
        tablero = tablero_semanal(hoy)
        return tablero.criticos, tablero.urgentes, tablero.normales

    def test_deja_el_volumen_declarado(self):
        r = self.script.sembrar(self.HOY)
        self.assertEqual(Cliente.objects.count(), 872)
        self.assertEqual(Producto.objects.count(), 55)
        self.assertEqual(Pedido.objects.count(), 5 + 27 + 2 + 20 + 4)
        self.assertEqual(Pedido.objects.filter(estado='TERMINADO').count(), 20)
        self.assertEqual(Pedido.objects.filter(fecha_entrega__isnull=True).count(), 4)    # 15-06
        self.assertEqual(r['clientes'], 872)
        self.assertEqual(r['productos'], 55)
        self.assertEqual(r['pedidos'], 58)
        self.assertEqual(r['sin_fecha'], 4)
        self.assertEqual(r['fecha_base'], self.HOY)

    def test_el_selector_real_clasifica_5_27_y_2_sin_terminados(self):
        self.script.sembrar(self.HOY)
        criticos, urgentes, futuros = self.zonas(self.HOY)
        self.assertEqual((len(criticos), len(urgentes), len(futuros)), (5, 27, 2))
        for zona in (criticos, urgentes, futuros):
            self.assertLessEqual({p.estado for p in zona}, {'PENDIENTE', 'EN_PROCESO'})
        self.assertEqual(len(tablero_semanal(self.HOY).activos), 38)
        por_agendar = tablero_semanal(self.HOY).por_agendar
        self.assertEqual(len(por_agendar), 4)
        self.assertLessEqual({p.estado for p in por_agendar}, {'PENDIENTE', 'EN_PROCESO'})
        # Con antigüedades distintas, para que se vea el orden de la zona.
        self.assertEqual(len({p.antiguedad for p in por_agendar}), 4)

    def test_reparto_de_fechas_de_cada_zona(self):
        self.script.sembrar(self.HOY)
        criticos, urgentes, futuros = self.zonas(self.HOY)
        self.assertEqual(sorted(p.fecha_entrega for p in criticos),
                         [self.HOY - timedelta(days=d) for d in (5, 4, 3, 2, 1)])
        por_dia = Counter((p.fecha_entrega - self.HOY).days for p in urgentes)
        self.assertEqual(sorted(por_dia), list(range(8)))          # de hoy a hoy + 7, ambos extremos
        self.assertEqual(sum(por_dia.values()), 27)
        self.assertEqual(sorted(por_dia.values()), [3, 3, 3, 3, 3, 4, 4, 4])   # 27 = 3 días con 4 + 5 con 3
        self.assertEqual(sorted((p.fecha_entrega - self.HOY).days for p in futuros), [8, 15])
        self.assertEqual(dia_peak(urgentes), (self.HOY, 4))        # el empate lo decide la fecha más cercana

    def test_las_zonas_dependen_de_la_fecha_base_y_no_del_calendario(self):
        otro_dia = date(2027, 3, 4)
        self.script.sembrar(otro_dia)
        criticos, urgentes, futuros = self.zonas(otro_dia)
        self.assertEqual((len(criticos), len(urgentes), len(futuros)), (5, 27, 2))

    def test_pedido_de_detalle_con_cuatro_items_y_dos_pagos_terminado(self):
        r = self.script.sembrar(self.HOY)
        detalle = Pedido.objects.get(resumen_pedido=self.script.RESUMEN_DETALLE)
        self.assertEqual(detalle.estado, 'TERMINADO')
        self.assertEqual(detalle.items.count(), 4)
        self.assertEqual(detalle.pagos.count(), 2)
        self.assertEqual(r['items_detalle'], 4)
        self.assertEqual(r['pagos_detalle'], 2)
        self.assertEqual(Pedido.objects.filter(resumen_pedido=self.script.RESUMEN_DETALLE).count(), 1)

    def test_datos_coherentes_y_ficticios(self):
        self.script.sembrar(self.HOY)
        for pedido in Pedido.objects.prefetch_related('items', 'pagos'):
            total = sum(item.cantidad * item.precio_unitario for item in pedido.items.all())
            self.assertEqual(pedido.valor_venta, total)
            self.assertGreater(pedido.items.count(), 0)
            pagado = sum(pago.monto for pago in pedido.pagos.all())
            esperado = 'PAGADO' if pagado >= pedido.valor_venta else ('PARCIAL' if pagado else 'PENDIENTE')
            self.assertEqual(pedido.estado_pago, esperado)
        primero = Cliente.objects.order_by('pk').first()
        self.assertEqual(primero.nombre, 'Cliente de Prueba 1')
        self.assertEqual(primero.telefono, '+56 9 0000 0001')
        self.assertEqual(set(Cliente.objects.values_list('rut', flat=True)), {'12.345.678-5'})
        self.assertEqual(len(set(Cliente.objects.values_list('nombre', flat=True))), 872)

    def test_dos_corridas_dejan_los_mismos_recuentos(self):
        primera = self.script.sembrar(self.HOY)
        en_base_1 = self.script.recuentos(self.HOY)
        segunda = self.script.sembrar(self.HOY)
        en_base_2 = self.script.recuentos(self.HOY)
        self.assertEqual(primera, segunda)
        self.assertEqual(en_base_1, en_base_2)
        self.assertEqual(Cliente.objects.count(), 872)
        self.assertEqual(Pedido.objects.count(), 58)

    def test_vacia_lo_que_habia_en_las_tablas_de_negocio(self):
        pedido = crear_pedido()
        crear_pago(pedido)
        crear_cotizacion()
        self.script.sembrar(self.HOY)
        self.assertEqual(Cotizacion.objects.count(), 0)
        self.assertFalse(Pedido.objects.filter(pk=pedido.pk).exists())
        self.assertEqual(Pago.objects.filter(pedido_id=pedido.pk).count(), 0)
        self.assertEqual(Cliente.objects.count(), 872)
        self.assertGreater(ItemPedido.objects.count(), 58)      # al menos un ítem por pedido sembrado

    def test_no_borra_usuarios_ni_toca_al_usuario_de_pruebas(self):
        usuario = crear_usuario('prueba_e2e')
        clave_antes = usuario.password
        self.script.sembrar(self.HOY)
        self.script.sembrar(self.HOY)
        modelo = get_user_model()
        self.assertEqual(modelo.objects.filter(username='prueba_e2e').count(), 1)
        self.assertEqual(modelo.objects.get(username='prueba_e2e').password, clave_antes)
        self.assertEqual(modelo.objects.count(), 1)

    def test_si_algo_falla_a_mitad_no_queda_la_base_vaciada(self):
        pedido = crear_pedido()
        with mock.patch.object(self.script, 'crear_pedidos', side_effect=RuntimeError('falla simulada')):
            with self.assertRaises(RuntimeError):
                self.script.sembrar(self.HOY)
        self.assertTrue(Pedido.objects.filter(pk=pedido.pk).exists())     # todo en un único atomic
