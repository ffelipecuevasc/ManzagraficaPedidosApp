from django.contrib import admin
from django.utils import timezone

from .forms import FormularioAccesoAdmin
from .models import (
    Cliente, Cotizacion, HistorialBD, ItemCotizacion, ItemPedido, Pago, Pedido, Producto, RegistroEvento,
)

# 04-08: el acceso del admin revisa el mismo límite de intentos que accounts/login/.
admin.site.login_form = FormularioAccesoAdmin


class SoloLecturaSuperusuarioAdmin(admin.ModelAdmin):
    """Consulta sin escritura y solo para superusuarios (01-05; 07-04, D5, AUD-02-012).

    Los modelos de negocio se escriben por las vistas y los servicios, que recalculan saldos, dejan el
    evento y cuidan las transacciones: el admin los muestra y no los toca. Los cinco permisos son los de
    `RegistroEventoAdmin` desde la 01-05.
    """

    def has_module_permission(self, request):
        return request.user.is_active and request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_active and request.user.is_superuser

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'telefono', 'email')
    search_fields = ('nombre', 'telefono')

@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    # 07-04 (D5): sin `list_editable` de `estado` (saltaba el servicio de estados y su evento) y sin el saldo
    # por fila (una consulta por pedido): el saldo se ve en el detalle del pedido de la aplicación.
    list_display = ('id', 'cliente', 'resumen_pedido', 'estado', 'fecha_entrega')
    list_filter = ('estado', 'fecha_entrega')
    search_fields = ('cliente__nombre', 'resumen_pedido')
    list_per_page = 20

@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'unidad', 'valor_neto', 'iva', 'valor_bruto', 'fecha_ingreso')
    search_fields = ('nombre',)
    readonly_fields = ('iva', 'valor_bruto')

@admin.register(RegistroEvento)
class RegistroEventoAdmin(SoloLecturaSuperusuarioAdmin):
    """Consulta de eventos de negocio (01-05): solo lectura y solo superusuarios."""
    list_display = ('momento_chile', 'tipo', 'usuario', 'entidad', 'entidad_id', 'resumen')
    list_filter = (('momento', admin.DateFieldListFilter), 'tipo',
                   ('usuario', admin.RelatedOnlyFieldListFilter))
    search_fields = ('=entidad_id',)  # número exacto: pedido, pago, cliente…
    search_help_text = 'Busca por el identificador de la entidad (por ejemplo, el número de pedido).'
    list_select_related = ('usuario',)
    ordering = ('-momento',)
    list_per_page = 50
    fields = readonly_fields = ('momento_chile', 'tipo', 'usuario', 'entidad', 'entidad_id', 'resumen')

    @admin.display(description='Momento (hora de Chile)', ordering='momento')
    def momento_chile(self, obj):
        local = timezone.localtime(obj.momento)
        return f'{local:%d-%m-%Y %H:%M:%S} (UTC{local:%z})'   # p. ej. «… (UTC-0300)»


@admin.register(Pago)
class PagoAdmin(SoloLecturaSuperusuarioAdmin):
    """Los pagos, en solo lectura (07-04). La columna del pedido muestra `Pedido.__str__`, que lee el cliente."""
    list_display = ('id', 'pedido', 'monto', 'metodo', 'fecha', 'registrado_por')
    list_filter = ('metodo',)
    search_fields = ('=pedido__id',)
    search_help_text = 'Busca por el número de pedido.'
    list_select_related = ('pedido__cliente', 'registrado_por')
    ordering = ('-fecha',)
    list_per_page = 50


@admin.register(ItemPedido)
class ItemPedidoAdmin(SoloLecturaSuperusuarioAdmin):
    """Los ítems de pedido, en solo lectura (07-04)."""
    list_display = ('id', 'pedido', 'producto', 'cantidad', 'precio_unitario')
    search_fields = ('=pedido__id',)
    search_help_text = 'Busca por el número de pedido.'
    list_select_related = ('pedido__cliente', 'producto')   # `Pedido.__str__` lee el cliente
    ordering = ('-id',)
    list_per_page = 50


@admin.register(Cotizacion)
class CotizacionAdmin(SoloLecturaSuperusuarioAdmin):
    """Las cotizaciones, en solo lectura (07-04). El HTML de `detalles` se muestra escapado."""
    list_display = ('folio', 'cliente', 'resumen', 'estado', 'valor_total', 'fecha_emision')
    list_filter = ('estado',)
    search_fields = ('=folio',)
    search_help_text = 'Busca por el folio.'
    list_select_related = ('cliente',)
    ordering = ('-id',)
    list_per_page = 50


@admin.register(ItemCotizacion)
class ItemCotizacionAdmin(SoloLecturaSuperusuarioAdmin):
    """Los ítems de cotización, en solo lectura (07-04)."""
    list_display = ('id', 'cotizacion', 'producto', 'cantidad', 'precio_unitario')
    list_select_related = ('cotizacion__cliente', 'producto')   # `Cotizacion.__str__` lee el cliente
    ordering = ('-id',)
    list_per_page = 50


@admin.register(HistorialBD)
class HistorialBDAdmin(SoloLecturaSuperusuarioAdmin):
    """El historial de tamaño de la base, en solo lectura (07-04)."""
    list_display = ('fecha_registro', 'tamano_mb', 'total_pedidos', 'total_clientes',
                    'total_cotizaciones', 'total_productos')
    ordering = ('-fecha_registro',)
    list_per_page = 50
