"""Vistas de productos, con la creación rápida desde los formularios (07-01)."""
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import ProtectedError, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from ..eventos import registrar_evento
from ..forms import ProductoForm
from ..models import Producto
from .comun import solo_superusuario


# ==========================================
# GESTIÓN DE PRODUCTOS (INVENTARIO)
# ==========================================

@login_required
def lista_productos(request):
    # 1. Base QuerySet
    productos = Producto.objects.all().order_by('-fecha_ingreso')

    # 2. Búsqueda
    busqueda = request.GET.get('busqueda')
    if busqueda:
        productos = productos.filter(
            Q(nombre__icontains=busqueda) |
            Q(descripcion__icontains=busqueda)
        )

    # 3. Paginación (10 productos por página)
    paginator = Paginator(productos, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'productos': page_obj,
        'page_obj': page_obj,
        'busqueda': busqueda,
        'total_productos': Producto.objects.count(),
        'is_paginated': page_obj.has_other_pages(),
    }
    return render(request, 'pedidos/productos/producto_list.html', context)


@login_required
@solo_superusuario
def crear_producto(request):
    if request.method == 'POST':
        form = ProductoForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('lista_productos')
    else:
        form = ProductoForm()

    return render(request, 'pedidos/productos/producto_form.html', {'form': form})


@login_required
@solo_superusuario
def editar_producto(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        form = ProductoForm(request.POST, instance=producto)
        if form.is_valid():
            form.save()
            return redirect('lista_productos')
    else:
        form = ProductoForm(instance=producto)

    return render(request, 'pedidos/productos/producto_form.html', {'form': form})


@login_required
@solo_superusuario
def eliminar_producto(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    error_message = None  # Variable para guardar el mensaje de error

    if request.method == 'POST':
        try:
            producto.delete()
            registrar_evento('producto_eliminado', request.user, 'producto', pk, f'Producto #{pk} eliminado')
            return redirect('lista_productos')
        except ProtectedError:
            # Aquí capturamos el bloqueo de seguridad
            error_message = "No se puede eliminar este producto porque ya forma parte de Pedidos o Cotizaciones históricas. Para mantener la integridad de los datos, no está permitido borrarlo."

    return render(request, 'pedidos/productos/producto_confirm_delete.html', {
        'producto': producto,
        'error': error_message  # Pasamos el error al HTML
    })


@login_required
def detalle_producto(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    return render(request, 'pedidos/productos/producto_detail.html', {'producto': producto})


@login_required
@solo_superusuario(en_json=True)
@require_POST
def api_crear_producto_rapido(request):
    """
    Endpoint AJAX para crear productos desde el formulario de pedido.
    Recibe 'valor_neto', deja que el modelo calcule el IVA/Bruto,
    y retorna el 'valor_bruto' como precio sugerido.
    """
    form = ProductoForm(request.POST)
    if form.is_valid():
        producto = form.save()  # El modelo calcula iva y valor_bruto aquí

        return JsonResponse({
            'success': True,
            'id': producto.id,
            'nombre': producto.nombre,
            # Devolvemos el valor_bruto para el JS
            'precio': producto.valor_bruto,
            # NUEVO: Devolvemos el nombre legible de la unidad para la tabla (ej: "Metro Cuadrado")
            'unidad': producto.get_unidad_display()
        })
    else:
        return JsonResponse({
            'success': False,
            'errors': form.errors
        })
