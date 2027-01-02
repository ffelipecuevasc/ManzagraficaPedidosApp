"""Vistas de clientes, con la creación rápida desde los formularios (07-01)."""
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import ProtectedError
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from ..eventos import registrar_evento
from ..forms import ClienteForm
from ..models import Cliente
from ..selectors.clientes import clientes_de_la_lista, totales_de_clientes
from .comun import solo_superusuario


# ==========================================
# GESTIÓN DE CLIENTES
# ==========================================
@login_required
def lista_clientes(request):
    # La consulta (búsqueda, total de pedidos y orden) y los totales viven en el selector (07-04, P3 A).
    busqueda = request.GET.get('busqueda')
    clientes = clientes_de_la_lista(busqueda)
    clientes_activos, top_cliente = totales_de_clientes(clientes)

    # Paginación (D2): de a 10, como las otras listas. Los totales son los de todo el filtro.
    paginator = Paginator(clientes, 10)
    page_obj = paginator.get_page(request.GET.get('page'))

    context = {
        'clientes': page_obj,
        'page_obj': page_obj,
        'is_paginated': page_obj.has_other_pages(),
        'total_clientes': paginator.count,
        'clientes_activos': clientes_activos,
        'top_cliente': top_cliente,
        'busqueda': busqueda,
    }
    return render(request, 'pedidos/clientes/cliente_list.html', context)


@login_required
def crear_cliente(request):
    if request.method == 'POST':
        form = ClienteForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('lista_clientes')
    else:
        form = ClienteForm()

    return render(request, 'pedidos/clientes/cliente_form.html', {'form': form})


@login_required
def editar_cliente(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    if request.method == 'POST':
        form = ClienteForm(request.POST, instance=cliente)
        if form.is_valid():
            form.save()
            return redirect('lista_clientes')
    else:
        form = ClienteForm(instance=cliente)

    return render(request, 'pedidos/clientes/cliente_form.html', {'form': form})


@login_required
@solo_superusuario
def eliminar_cliente(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    error = None
    if request.method == 'POST':
        # 04-06: Pedido.cliente y Cotizacion.cliente son PROTECT. delete() abre y revierte su
        # propia transacción; el ProtectedError se captura fuera de ella (AGENTS.md, regla 8.3).
        # El rechazo no registra evento (D3): no cambió ningún dato.
        try:
            cliente.delete()
        except ProtectedError:
            error = ('No se puede eliminar este cliente porque tiene pedidos o cotizaciones registrados. '
                     'Para conservar su historial, no está permitido borrarlo.')
        else:
            registrar_evento('cliente_eliminado', request.user, 'cliente', pk, f'Cliente #{pk} eliminado')
            return redirect('lista_clientes')
    return render(request, 'pedidos/clientes/cliente_confirm_delete.html', {'cliente': cliente, 'error': error})


@login_required
@require_POST
def api_crear_cliente_rapido(request):
    form = ClienteForm(request.POST)
    if form.is_valid():
        cliente = form.save()
        return JsonResponse({
            'success': True,
            'id': cliente.id,
            'nombre': cliente.nombre,
            'telefono': cliente.telefono
        })
    else:
        return JsonResponse({
            'success': False,
            'errors': form.errors
        })
