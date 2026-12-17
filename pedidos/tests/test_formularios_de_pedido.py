"""Los campos de `PedidoForm` y `PedidoEdicionForm` (07-04, D8).

`PedidoForm.Meta` usaba `exclude`: un campo nuevo del modelo `Pedido` entraba al formulario sin que nadie lo
decidiera. Con `fields` cada campo es una decisión explícita. Esta prueba fija la lista exacta; sumar un
campo al formulario obliga a editar la prueba.
"""
import ast

from django.conf import settings
from django.test import SimpleTestCase

from pedidos.forms import PedidoEdicionForm, PedidoForm

CAMPOS = ['cliente', 'resumen_pedido', 'detalles_pedido', 'imagen_referencia', 'fecha_entrega', 'valor_venta']


class CamposDelFormularioTests(SimpleTestCase):
    def test_pedido_form_expone_exactamente_los_campos_decididos(self):
        self.assertEqual(list(PedidoForm.base_fields), CAMPOS + ['abono_inicial'])

    def test_pedido_edicion_form_no_trae_el_abono(self):
        self.assertEqual(list(PedidoEdicionForm().fields), CAMPOS)

    def test_los_campos_internos_no_entran(self):
        for campo in ('fecha_solicitud', 'creado_por', 'estado_pago', 'estado', 'prioridad'):
            with self.subTest(campo=campo):
                self.assertNotIn(campo, PedidoForm.base_fields)

    def test_la_meta_usa_fields_y_no_exclude(self):
        arbol = ast.parse((settings.BASE_DIR / 'pedidos' / 'forms.py').read_text(encoding='utf-8'))
        clase = next(n for n in arbol.body if isinstance(n, ast.ClassDef) and n.name == 'PedidoForm')
        meta = next(n for n in clase.body if isinstance(n, ast.ClassDef) and n.name == 'Meta')
        asignados = {t.id for n in meta.body if isinstance(n, ast.Assign) for t in n.targets}

        self.assertIn('fields', asignados)
        self.assertNotIn('exclude', asignados)
