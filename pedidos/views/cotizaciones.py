"""Vistas de cotizaciones: listado, creación, edición, conversión a pedido y PDF (07-01)."""
import json
import logging
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.utils import timezone

from .. import envio_unico
from ..eventos import registrar_evento
from ..forms import ClienteForm, ConversionCotizacionForm, CotizacionForm
from ..models import Cotizacion, ItemCotizacion, ItemPedido, Pago, Pedido, Producto
from .comun import (ERRORES_DE_ITEM, TEXTO_ITEM_FALLIDO, _avisar_formulario_vencido,
                    actualizar_estado_pago_pedido)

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
    return render(request, 'pedidos/cotizacion_list.html', context)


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
            # La cotización y sus ítems son una sola unidad (03-03, RDA-019). Si un ítem falla, la
            # excepción sale del bloque atomic y se revierte todo. Las causas conocidas las atiende el
            # except (03-04); cualquier otra responde 500 con la traza en server.log.
            try:
                with transaction.atomic():
                    cotizacion = form.save()

                    # --- Guardar Ítems (Espejo de crear_pedido) ---
                    items_json = request.POST.get('items_json')
                    if items_json:
                        data_items = json.loads(items_json)
                        for item in data_items:
                            # item es: {'producto_id': '5', 'cantidad': 2, 'precio_unitario': 15000, ...}
                            producto_obj = Producto.objects.get(pk=item['producto_id'])

                            ItemCotizacion.objects.create(
                                cotizacion=cotizacion,
                                producto=producto_obj,
                                cantidad=float(item['cantidad']),
                                precio_unitario=int(item['precio_unitario'])
                            )
                    # -----------------------------------------------

                # Redirigimos al detalle para revisar antes de "enviar"
                envio_unico.consumir(request, token, cotizacion.pk)
                return redirect('detalle_cotizacion', pk=cotizacion.pk)
            except ERRORES_DE_ITEM:
                # Un ítem no se pudo guardar: el atomic ya revirtió todo (03-04, decisiones 3-B y 4-A).
                logger.exception('Un ítem de la cotización no se pudo guardar', extra={'request': request})
                messages.error(request, TEXTO_ITEM_FALLIDO)
                # El guardado llegó a asignar un pk al objeto en memoria: se vuelve a armar el formulario.
                form = CotizacionForm(request.POST)
    else:
        form = CotizacionForm(initial={'fecha_emision': timezone.localdate()})

    return render(request, 'pedidos/cotizacion_form.html', {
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
            # Borrar y recrear los ítems va junto con el guardado de la cotización (03-03, RDA-019):
            # si algo falla, la excepción sale del bloque y quedan los ítems y el valor anteriores.
            try:
                with transaction.atomic():
                    cotizacion = form.save()

                    items_json = request.POST.get('items_json')
                    if items_json:
                        cotizacion.items.all().delete()
                        data_items = json.loads(items_json)
                        for item in data_items:
                            producto_obj = Producto.objects.get(pk=item['producto_id'])
                            ItemCotizacion.objects.create(
                                cotizacion=cotizacion,
                                producto=producto_obj,
                                cantidad=float(item['cantidad']),
                                precio_unitario=int(item['precio_unitario'])
                            )
                return redirect('detalle_cotizacion', pk=pk)
            except ERRORES_DE_ITEM:
                # Un ítem no se pudo guardar: el atomic ya revirtió todo y la base conserva los ítems y el
                # valor anteriores. Se devuelve el formulario con lo que escribió el usuario (03-04, 3-B y 4-A).
                logger.exception('Un ítem de la cotización no se pudo guardar al editar',
                                 extra={'request': request})
                messages.error(request, TEXTO_ITEM_FALLIDO)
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

    return render(request, 'pedidos/cotizacion_form.html', {
        'form': form,
        'productos_disponibles': productos_disponibles,
        'fecha_hoy': timezone.localdate().isoformat(),
        'items_json': items_json  # ¡Enviamos los datos!
    })


@login_required
def detalle_cotizacion(request, pk):
    cotizacion = get_object_or_404(Cotizacion, pk=pk)
    return render(request, 'pedidos/cotizacion_detail.html', {'cotizacion': cotizacion})


@login_required
def eliminar_cotizacion(request, pk):
    cotizacion = get_object_or_404(Cotizacion, pk=pk)
    if request.method == 'POST':
        cotizacion.delete()
        return redirect('lista_cotizaciones')
    return render(request, 'pedidos/cotizacion_confirm_delete.html', {'cotizacion': cotizacion})


@login_required
def convertir_a_pedido(request, pk):
    """
    Toma una cotización y crea un Pedido.
    Copia el cliente, datos, productos y GENERA EL PAGO INICIAL SI EXISTE.

    Todo va en una sola transacción (03-03, AUD-02-005, RDA-019): el pedido, sus ítems, el pago,
    el estado financiero y el cierre de la cotización se confirman juntos o no queda nada. La
    cotización se bloquea mientras se convierte, y una ya aceptada vuelve a su detalle sin crear
    nada (la pantalla de detalle ya la muestra como ACEPTADA).
    """
    cotizacion = get_object_or_404(Cotizacion, pk=pk)

    if request.method == 'POST':
        with transaction.atomic():
            cotizacion = get_object_or_404(Cotizacion.objects.select_for_update(), pk=pk)
            if cotizacion.estado == 'ACEPTADA':
                return redirect('detalle_cotizacion', pk=pk)

            # 1. Validar los datos del formulario (fecha y abono)
            form = ConversionCotizacionForm(request.POST, valor_total=cotizacion.valor_total)
            if form.is_valid():
                abono = form.cleaned_data['valor_abonado']

                # 2. Crear el Pedido (Cabecera)
                # IMPORTANTE: Inicializamos valor_abonado en 0. Si hay abono, lo sumará la lógica de Pago.
                pedido = Pedido.objects.create(
                    cliente=cotizacion.cliente,
                    resumen_pedido=cotizacion.resumen,
                    detalles_pedido=cotizacion.detalles,
                    valor_venta=cotizacion.valor_total,
                    fecha_entrega=form.cleaned_data['fecha_entrega'],
                    estado='PENDIENTE',
                    creado_por=request.user
                )

                # 3. Traspasar Productos
                for item_cot in cotizacion.items.all():
                    ItemPedido.objects.create(
                        pedido=pedido,
                        producto=item_cot.producto,
                        cantidad=item_cot.cantidad,
                        precio_unitario=item_cot.precio_unitario
                    )

                # 4. --- LÓGICA DE PAGO INICIAL ---
                if abono > 0:
                    metodo = request.POST.get('metodo_pago', 'TRANSFERENCIA')
                    Pago.objects.create(
                        pedido=pedido,
                        monto=abono,
                        metodo=metodo,
                        fecha=timezone.now(),
                        registrado_por=request.user,
                        nota=f'Abono inicial por conversión de la cotización folio {cotizacion.folio}'
                    )

                    # Calcular estado financiero
                    actualizar_estado_pago_pedido(pedido)
                # ---------------------------------------------

                # 5. Cerrar la Cotización
                cotizacion.estado = 'ACEPTADA'
                cotizacion.save()
                registrar_evento('cotizacion_convertida', request.user, 'cotizacion', cotizacion.pk,
                                 f'Cotización folio {cotizacion.folio} convertida en el pedido #{pedido.pk}')

                # 6. Redirigir al nuevo pedido
                messages.success(request, f"Cotización convertida exitosamente en el Pedido #{pedido.id}")
                return redirect('detalle_pedido', pk=pedido.pk)
        # Datos inválidos: no se escribió nada; la página vuelve con los errores y lo escrito.
    else:
        if cotizacion.estado == 'ACEPTADA':
            return redirect('detalle_cotizacion', pk=pk)
        form = ConversionCotizacionForm(valor_total=cotizacion.valor_total)

    context = {
        'cotizacion': cotizacion,
        'form': form,
        'fecha_sugerida': timezone.localdate() + timedelta(days=7)
    }
    return render(request, 'pedidos/cotizacion_convertir.html', context)


@login_required
def exportar_cotizacion_pdf(request, pk):
    # 1. Obtener la cotización
    cotizacion = get_object_or_404(Cotizacion, pk=pk)

    # 2. Renderizar el HTML con los datos
    html_string = render_to_string('pedidos/cotizacion_pdf.html', {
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
