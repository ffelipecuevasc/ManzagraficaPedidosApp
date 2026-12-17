"""Pedidos: el pedido y sus ítems (`Pedido`, `ItemPedido`)."""
from django.contrib.auth.models import User
from django.db import models
from django.db.models import Sum
from django.utils import timezone

from .clientes import Cliente
from .productos import Producto


# Clase de Pedidos hecha a la medida
class Pedido(models.Model):
    ESTADO_CHOICES = [
        ('PENDIENTE', 'Pendiente'),
        ('EN_PROCESO', 'En Proceso'),
        ('TERMINADO', 'Terminado'),
        ('ENTREGADO', 'Entregado'),
    ]

    cliente = models.ForeignKey(Cliente, on_delete=models.PROTECT, verbose_name="Cliente")

    # --- TUS CAMPOS ORIGINALES RESTAURADOS ---
    resumen_pedido = models.CharField(max_length=150, verbose_name="Resumen del Pedido")
    detalles_pedido = models.TextField(verbose_name="Detalles Técnicos", blank=True, null=True)
    imagen_referencia = models.ImageField(upload_to='referencias/', blank=True, null=True, verbose_name="Imagen Referencia")

    fecha_solicitud = models.DateTimeField(default=timezone.now, verbose_name="Fecha Solicitud")
    fecha_entrega = models.DateField(verbose_name="Fecha de Entrega", blank=True, null=True)

    valor_venta = models.PositiveIntegerField(verbose_name="Valor Total ($)", default=0)
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='PENDIENTE', verbose_name="Estado Operativo")

    ESTADO_PAGO_CHOICES = [
        ('PENDIENTE', 'Pendiente de Pago'),
        ('PARCIAL', 'Abono Parcial'),
        ('PAGADO', 'Pagado Total'),
    ]
    estado_pago = models.CharField(max_length=20, choices=ESTADO_PAGO_CHOICES, default='PENDIENTE', verbose_name="Estado Financiero")

    prioridad = models.IntegerField(default=1, verbose_name="Prioridad (1-3)")
    creado_por = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"Pedido #{self.id} - {self.cliente.nombre}"

    # --- NUEVAS PROPIEDADES CALCULADAS (CON TUS NOMBRES CORRECTOS) ---

    @property
    def total_pagado_real(self):
        """Suma todos los registros de la tabla Pago relacionados a este pedido."""
        total = self.pagos.aggregate(total=Sum('monto'))['total']
        return total if total is not None else 0

    @property
    def saldo_pendiente(self):
        """Calcula cuánto falta por pagar."""
        # Corregido para usar 'valor_venta' en lugar de 'precio_total'
        return self.valor_venta - self.total_pagado_real

    @property
    def porcentaje_pagado(self):
        """Para barras de progreso.

        Con enteros (05-02, AUD-02-025): `int(29 / 100 * 100)` daba 28 por el error del `float`;
        `29 * 100 // 100` da 29. Sigue truncando (no redondea) y con valor 0 sigue dando 100.
        """
        if self.valor_venta == 0: return 100
        return self.total_pagado_real * 100 // self.valor_venta


# Clase hecha para relacionar Productos con Pedidos y viceversa.
class ItemPedido(models.Model):
    """
    Tabla intermedia para relacionar Pedidos con Productos.
    Guarda el precio histórico al momento de la venta.
    """
    pedido = models.ForeignKey(Pedido, related_name='items', on_delete=models.CASCADE)
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT)
    # Usamos PROTECT para que si borras un producto del catálogo, no se borren los pedidos históricos.

    cantidad = models.DecimalField(max_digits=10, decimal_places=2, default=1)
    precio_unitario = models.IntegerField(help_text="Precio al momento de la venta")

    # El subtotal se calcula, pero a veces es útil guardarlo o calcularlo al vuelo
    @property
    def subtotal(self):
        return self.cantidad * self.precio_unitario

    def __str__(self):
        return f"{self.cantidad}x {self.producto.nombre} en Pedido #{self.pedido.id}"
