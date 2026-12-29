"""Piezas comunes de las pantallas (15-02).

- `{% encabezado_pagina %}título{% bajada %}texto{% acciones %}marcado{% fin_encabezado_pagina %}`: el
  encabezado de página (`partials/_encabezado_pagina.html`). Es una etiqueta y no un `include` porque la
  bajada y las acciones traen marcado, enlaces y formularios. Las tres partes se dibujan con el contexto de
  la pantalla, así que `csrf_token`, `request` y los formularios siguen a mano. `bajada` y `acciones` son
  opcionales. Admite `clases="..."` para el `<header>`.
- `{% seccion_del_menu %}`: la sección del menú de una pantalla que no tiene enlace propio en él.
- `campo|id_del_error`: el id del mensaje de error de un campo de formulario (15-09).
- `primera_frase` y `demas_frases`: parten un aviso largo en título y detalle, sin cambiar sus palabras.
"""
from django import template
from django.template.base import token_kwargs
from django.utils.safestring import mark_safe

register = template.Library()

PARTES = ('bajada', 'acciones')
FIN = 'fin_encabezado_pagina'

# Ruta que no está en el menú -> la sección que debe abrirse al entrar (decisión del 2026-12-25). Ninguno de
# sus enlaces queda marcado. Una pantalla nueva fuera del menú se anota aquí (lo vigila una prueba).
SECCION_DE_RUTA = {
    ruta: seccion
    for seccion, rutas in {
        'menu-pedidos': ('detalle_pedido', 'editar_pedido', 'eliminar_pedido', 'duplicar_pedido'),
        'menu-pagos': ('ingresar_pago', 'detalle_pago', 'editar_pago', 'eliminar_pago'),
        'menu-cotizaciones': ('detalle_cotizacion', 'editar_cotizacion', 'eliminar_cotizacion',
                              'convertir_a_pedido'),
        'menu-productos': ('detalle_producto', 'editar_producto', 'eliminar_producto'),
        'menu-clientes': ('editar_cliente', 'eliminar_cliente'),
    }.items()
    for ruta in rutas
}


class EncabezadoDePagina(template.Node):
    def __init__(self, partes, clases):
        self.partes = partes
        self.clases = clases

    def render(self, context):
        valores = {nombre: '' for nombre in ('titulo', *PARTES)}
        for nombre, nodos in self.partes.items():
            # Lo dibujado ya viene escapado; `strip` devuelve un texto común y hay que volver a marcarlo.
            valores[nombre] = mark_safe(nodos.render(context).strip())
        valores['clases'] = self.clases.resolve(context) if self.clases else ''
        plantilla = context.template.engine.get_template('partials/_encabezado_pagina.html')
        with context.push(valores):
            return plantilla.render(context)


@register.tag
def encabezado_pagina(parser, token):
    nombre_etiqueta, *argumentos = token.split_contents()
    opciones = token_kwargs(argumentos, parser)
    if argumentos or set(opciones) - {'clases'}:
        raise template.TemplateSyntaxError(f'{nombre_etiqueta} solo admite clases="..."')

    partes, actual = {}, 'titulo'
    while True:
        partes[actual] = parser.parse((*PARTES, FIN))
        actual = parser.next_token().contents.split()[0]
        if actual == FIN:
            return EncabezadoDePagina(partes, opciones.get('clases'))
        if actual in partes:
            raise template.TemplateSyntaxError(f'{nombre_etiqueta}: «{actual}» está dos veces')


@register.simple_tag(takes_context=True)
def seccion_del_menu(context):
    # La página 500 se dibuja sin petición ni ruta: no abre ninguna sección.
    ruta = getattr(context.get('request'), 'resolver_match', None)
    return SECCION_DE_RUTA.get(getattr(ruta, 'url_name', None), '')


@register.filter
def id_del_error(campo):
    """El id del mensaje de error de un campo: el que ya nombra el `aria-describedby` de su control."""
    return campo.field.widget.attrs.get('aria-describedby') or f'{campo.auto_id}_error'


@register.filter
def primera_frase(texto):
    antes, punto, _ = str(texto).partition('. ')
    return antes + punto.strip()


@register.filter
def demas_frases(texto):
    return str(texto).partition('. ')[2]
