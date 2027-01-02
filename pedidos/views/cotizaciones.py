"""Vistas de cotizaciones: listado, creación, edición, conversión a pedido y PDF (07-01)."""
import json
import logging
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.utils import timezone

from .. import envio_unico
from ..forms import ClienteForm, ConversionCotizacionForm, CotizacionForm
from ..models import Cotizacion, Producto
from ..services import cotizaciones as servicios_cotizaciones
from ..services.items import ERRORES_DE_ITEM, DemasiadosDecimales, SinItems
from .comun import (TEXTO_ITEM_FALLIDO, TEXTO_SIN_ITEMS, _avisar_demasiados_decimales,
                    _avisar_formulario_vencido, solo_superusuario)

# Nombre fijo (D2 de la 07-01): la línea de producción sigue diciendo registrador=pedidos.views.
logger = logging.getLogger('pedidos.views')


# ==========================================
# GESTIÓN DE COTIZACIONES
# ==========================================

@login_required
def lista_cotizaciones(request):
    # 1. Base QuerySet
    cotizaciones = Cotizacion.objects.all().order_by('-created_at')

    # 2. Filtros (Estado)
    estado_filter = request.GET.get('estado')
    if estado_filter:
        cotizaciones = cotizaciones.filter(estado=estado_filter)

    # 3. Búsqueda
    busqueda = request.GET.get('busqueda')
    if busqueda:
        filtro = Q(cliente__nombre__icontains=busqueda) | Q(resumen__icontains=busqueda)
        # 14-04: también por folio exacto, con o sin «#» delante.
        numero = busqueda.strip().lstrip('#').strip()
        if numero.isdigit():
            filtro |= Q(folio=int(numero))
        cotizaciones = cotizaciones.filter(filtro)

    # 4. Paginación
    paginator = Paginator(cotizaciones, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'cotizaciones': page_obj,
        'page_obj': page_obj,
        'busqueda': busqueda,
        'estado_filter': estado_filter,
        'is_paginated': page_obj.has_other_pages(),
    }
    return render(request, 'pedidos/cotizaciones/cotizacion_list.html', context)


@login_required
def crear_cotizacion(request):
    # Inicializamos ClienteForm por si queremos crear cliente rápido (igual que en Pedidos)
    cliente_form = ClienteForm()
    # NECESARIO: Cargar productos para que el Select2 funcione en el template
    productos_disponibles = Producto.objects.all().order_by('nombre')

    estado_envio, token = None, None

    if request.method == 'POST':
        # Envío único (03-04, AUD-04-001): un envío repetido termina en la cotización ya creada.
        estado_envio, token, ya_creada = envio_unico.estado(request, 'cotizacion')
        if estado_envio == envio_unico.USADO:
            return redirect('detalle_cotizacion', pk=ya_creada)

        form = CotizacionForm(request.POST)
        if estado_envio == envio_unico.INVALIDO:
            _avisar_formulario_vencido(request)
        elif form.is_valid():
            # La cotización y sus ítems son una sola unidad, en el servicio (07-02, 03-03, RDA-019). Si un
            # ítem falla, la excepción sale del bloque atomic y se revierte todo. Las causas conocidas las
            # atiende el except (03-04); cualquier otra responde 500 con la traza en server.log.
            try:
                cotizacion = servicios_cotizaciones.crear_cotizacion(form, request.POST.get('items_json'))

                # Redirigimos al detalle para revisar antes de "enviar"
                envio_unico.consumir(request, token, cotizacion.pk)
                return redirect('detalle_cotizacion', pk=cotizacion.pk)
            except DemasiadosDecimales as error:
                # 14-08 (D2): el atomic ya revirtió todo. Va antes que ERRORES_DE_ITEM porque es un ValueError.
                _avisar_demasiados_decimales(request, error)
                # El guardado llegó a asignar un pk al objeto en memoria: se vuelve a armar el formulario.
                form = CotizacionForm(request.POST)
            except ERRORES_DE_ITEM:
                # Un ítem no se pudo guardar: el atomic ya revirtió todo (03-04, decisiones 3-B y 4-A).
                logger.exception('Un ítem de la cotización no se pudo guardar', extra={'request': request})
                messages.error(request, TEXTO_ITEM_FALLIDO, extra_tags='con_titulo')
                # El guardado llegó a asignar un pk al objeto en memoria: se vuelve a armar el formulario.
                form = CotizacionForm(request.POST)
    else:
        form = CotizacionForm(initial={'fecha_emision': timezone.localdate()})

    return render(request, 'pedidos/cotizaciones/cotizacion_form.html', {
        'form': form,
        'cliente_form': cliente_form,
        'productos_disponibles': productos_disponibles,
        'fecha_hoy': timezone.localdate().isoformat(),
        # Lo que el usuario ya armó, si el formulario vuelve con un error (03-04, decisión 4-A).
        'items_json': request.POST.get('items_json', ''),
        'token_envio': token if estado_envio == envio_unico.NUEVO else envio_unico.emitir(request, 'cotizacion'),
    })


@login_required
def editar_cotizacion(request, pk):
    cotizacion = get_object_or_404(Cotizacion, pk=pk)
    productos_disponibles = Producto.objects.all().order_by('nombre')

    if cotizacion.estado == 'ACEPTADA':
        return redirect('detalle_cotizacion', pk=pk)

    if request.method == 'POST':
        form = CotizacionForm(request.POST, instance=cotizacion)
        if form.is_valid():
            # Borrar y recrear los ítems va junto con el guardado de la cotización, en el servicio
            # (07-02, 03-03, RDA-019): si algo falla, la excepción sale del bloque y quedan los ítems y el
            # valor anteriores.
            try:
                cotizacion = servicios_cotizaciones.editar_cotizacion(form, request.POST.get('items_json'))
                return redirect('detalle_cotizacion', pk=pk)
            except SinItems:
                # 14-09: no quedaba ningún ítem y el atomic ya revirtió todo. Falta un dato, no es una falla.
                logger.info('Edición de cotización sin ítems; no se guardó nada', extra={'request': request})
                messages.error(request, TEXTO_SIN_ITEMS, extra_tags='con_titulo')
                # El total lo calcula la pantalla: vuelve con el guardado y no con el que llegó.
                cotizacion.refresh_from_db()
                datos = request.POST.copy()
                datos['valor_total'] = cotizacion.valor_total
                form = CotizacionForm(datos, instance=cotizacion)
            except DemasiadosDecimales as error:
                # 14-08 (D2): el atomic ya revirtió todo. Va antes que ERRORES_DE_ITEM porque es un ValueError.
                _avisar_demasiados_decimales(request, error)
            except ERRORES_DE_ITEM:
                # Un ítem no se pudo guardar: el atomic ya revirtió todo y la base conserva los ítems y el
                # valor anteriores. Se devuelve el formulario con lo que escribió el usuario (03-04, 3-B y 4-A).
                logger.exception('Un ítem de la cotización no se pudo guardar al editar',
                                 extra={'request': request})
                messages.error(request, TEXTO_ITEM_FALLIDO, extra_tags='con_titulo')
    else:
        form = CotizacionForm(instance=cotizacion)

    # --- NUEVO: PRE-CARGA DE ÍTEMS ---
    items_list = []
    for item in cotizacion.items.all():
        items_list.append({
            'producto_id': item.producto.id,
            'nombre': item.producto.nombre,
            'unidad': item.producto.get_unidad_display(),
            'cantidad': float(item.cantidad),
            'precio_unitario': item.precio_unitario,
            'subtotal': int(round(item.cantidad * item.precio_unitario))
        })
    # ---------------------------------

    # Si el formulario vuelve con un error, van los ítems que el usuario envió y no los de la base
    # (03-04, decisión 4-A). Sin ítems en el envío, quedan los de la base.
    items_json = request.POST.get('items_json') or json.dumps(items_list)

    return render(request, 'pedidos/cotizaciones/cotizacion_form.html', {
        'form': form,
        'productos_disponibles': productos_disponibles,
        'fecha_hoy': timezone.localdate().isoformat(),
        'items_json': items_json  # ¡Enviamos los datos!
    })


@login_required
def detalle_cotizacion(request, pk):
    cotizacion = get_object_or_404(Cotizacion, pk=pk)
    return render(request, 'pedidos/cotizaciones/cotizacion_detail.html', {'cotizacion': cotizacion})


@login_required
@solo_superusuario
def eliminar_cotizacion(request, pk):
    cotizacion = get_object_or_404(Cotizacion, pk=pk)
    if request.method == 'POST':
        cotizacion.delete()
        return redirect('lista_cotizaciones')
    return render(request, 'pedidos/cotizaciones/cotizacion_confirm_delete.html', {'cotizacion': cotizacion})


@login_required
def convertir_a_pedido(request, pk):
    """
    Toma una cotización y crea un Pedido (07-02: la lógica vive en `services.cotizaciones`).

    Todo va en una sola transacción, que abre el servicio (03-03, AUD-02-005, RDA-019). Una cotización
    ya aceptada vuelve a su detalle sin crear nada (la pantalla de detalle ya la muestra como ACEPTADA).
    """
    cotizacion = get_object_or_404(Cotizacion, pk=pk)

    if request.method == 'POST':
        resultado = servicios_cotizaciones.convertir_cotizacion(
            pk, request.user, request.POST, request.POST.get('metodo_pago', 'TRANSFERENCIA'))
        if resultado.estado == servicios_cotizaciones.YA_ACEPTADA:
            return redirect('detalle_cotizacion', pk=pk)
        if resultado.estado == servicios_cotizaciones.CONVERTIDA:
            messages.success(request, f"Cotización convertida exitosamente en el Pedido #{resultado.pedido.id}")
            return redirect('detalle_pedido', pk=resultado.pedido.pk)
        # Datos inválidos: no se escribió nada; la página vuelve con los errores y lo escrito.
        cotizacion = resultado.cotizacion
        form = resultado.form
    else:
        if cotizacion.estado == 'ACEPTADA':
            return redirect('detalle_cotizacion', pk=pk)
        form = ConversionCotizacionForm(valor_total=cotizacion.valor_total)

    context = {
        'cotizacion': cotizacion,
        'form': form,
        'fecha_sugerida': timezone.localdate() + timedelta(days=7)
    }
    return render(request, 'pedidos/cotizaciones/cotizacion_convertir.html', context)


@login_required
def exportar_cotizacion_pdf(request, pk):
    # 1. Obtener la cotización
    cotizacion = get_object_or_404(Cotizacion, pk=pk)

    # 2. Renderizar el HTML con los datos
    html_string = render_to_string('pedidos/pdf/cotizacion_pdf.html', {
        'cotizacion': cotizacion
    })

    # 3. Crear el objeto HTML de WeasyPrint.
    # Se importa aquí y no en la cabecera: WeasyPrint es pesado y solo lo usa esta vista.
    # Con un único worker que hiberna, importarlo al arrancar alarga cada arranque en frío.
    # Si su importación falla, el error aparece al exportar el PDF y no impide iniciar la app.
    import weasyprint

    html = weasyprint.HTML(string=html_string, base_url=request.build_absolute_uri())

    # 4. Generar el PDF
    result = html.write_pdf()

    # 5. Crear la respuesta HTTP con el tipo de contenido PDF
    response = HttpResponse(content_type='application/pdf')
    # 'inline' para ver en navegador, 'attachment' para descargar directo
    response['Content-Disposition'] = f'inline; filename="Cotizacion_{cotizacion.folio}.pdf"'
    response.write(result)

    return response
