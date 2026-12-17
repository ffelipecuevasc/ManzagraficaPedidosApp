"""Pagos: los abonos de un pedido (`Pago`)."""
from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone

from .pedidos import Pedido


# Clase de Pagos (Nueva)
class Pago(models.Model):
    METODOS_PAGO = [
        ('EFECTIVO', 'Efectivo'),
        ('TRANSFERENCIA', 'Transferencia Bancaria'),
        ('DEBITO', 'Tarjeta Débito'),
        ('CREDITO', 'Tarjeta Crédito'),
    ]

    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name='pagos', verbose_name="Pedido Asociado")
    monto = models.PositiveIntegerField(verbose_name="Monto ($)")
    fecha = models.DateTimeField(default=timezone.now, verbose_name="Fecha y Hora")
    metodo = models.CharField(max_length=50, choices=METODOS_PAGO, default='EFECTIVO', verbose_name="Método de Pago")
    nota = models.TextField(blank=True, null=True, verbose_name="Nota Interna")
    registrado_por = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                       verbose_name="Registrado por")

    class Meta:
        ordering = ['-fecha']
        verbose_name = "Pago"
        verbose_name_plural = "Pagos"

    def __str__(self):
        return f"Pago #{self.id} - ${self.monto} ({self.get_metodo_display()})"
