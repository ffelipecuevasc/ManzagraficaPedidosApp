"""Cotizaciones: la cotización, sus ítems y el contador de folios (`SecuenciaFolio`, `Cotizacion`,
`ItemCotizacion`)."""
from datetime import timedelta

from django.db import models, transaction
from django.db.models import Max
from django.utils import timezone

from .clientes import Cliente
from .productos import Producto


class SecuenciaFolio(models.Model):
    """Contador de folios (14-04, D5): una fila por numeración.

    MySQL admite una sola columna AUTO_INCREMENT por tabla y ya es el `id`, así que el folio lo
    asigna la aplicación. El número inicial del negocio es un dato de esta tabla, no del código (D4).
    Retención: una fila por numeración, sin crecimiento; no necesita purga (AGENTS.md 8.11).
    """
    COTIZACION = 'cotizacion'

    nombre = models.CharField(max_length=30, unique=True)
    ultimo_folio = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = 'Secuencia de folios'
        verbose_name_plural = 'Secuencias de folios'

    def __str__(self):
        return f'{self.nombre}: {self.ultimo_folio}'

    @classmethod
    def siguiente(cls, nombre, piso):
        """Reserva y devuelve el folio siguiente. Debe llamarse dentro de una transacción.

        La fila se bloquea con select_for_update hasta que la transacción termine: dos peticiones a
        la vez reciben folios distintos y, si la transacción se revierte, el incremento también.
        `piso` calcula el punto de partida si la fila no existe (el mayor folio ya usado).
        """
        fila = cls.objects.select_for_update().filter(nombre=nombre).first()
        if fila is None:
            fila, _ = cls.objects.select_for_update().get_or_create(
                nombre=nombre, defaults={'ultimo_folio': piso()})
        fila.ultimo_folio += 1
        fila.save(update_fields=['ultimo_folio'])
        return fila.ultimo_folio


# Clase de Cotizaciones, espejo de Pedidos
class Cotizacion(models.Model):
    """
    Modelo espejo de Pedido para la Fase A: Gestión de Cotizaciones.
    """
    ESTADO_COTIZACION_CHOICES = [
        ('BORRADOR', 'Borrador'),  # Aún editando
        ('ENVIADA', 'Enviada'),  # Esperando respuesta
        ('ACEPTADA', 'Aceptada'),  # Se convirtió en pedido
        ('EXPIRADA', 'Expirada'),  # Pasó la fecha sin acción
        ('RECHAZADA', 'Rechazada'),  # Cliente no quiso
    ]

    # 14-04 (D3): número visible, distinto del id (las URL siguen usando pk). Lo asigna save().
    folio = models.PositiveIntegerField(unique=True, editable=False, verbose_name='Folio')

    # Relaciones y Datos Básicos
    cliente = models.ForeignKey(Cliente, on_delete=models.PROTECT)
    resumen = models.CharField(max_length=100, help_text="Título corto del trabajo")
    detalles = models.TextField(help_text="Detalles técnicos (Summernote)")

    # Datos Económicos y Temporales
    valor_total = models.IntegerField(help_text="Precio neto propuesto")
    fecha_emision = models.DateField(default=timezone.now)  # Editable si se requiere, por defecto hoy
    validez = models.IntegerField(default=15, help_text="Días de validez de la oferta")

    estado = models.CharField(max_length=20, choices=ESTADO_COTIZACION_CHOICES, default='BORRADOR')

    # Timestamps de control interno
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def fecha_vencimiento(self):
        # Ojo: fecha_emision es Date, timedelta es tiempo. Funciona directo.
        return self.fecha_emision + timedelta(days=self.validez)

    @property
    def esta_vencida(self):
        return self.estado == 'ENVIADA' and self.fecha_vencimiento < timezone.localdate()  # Día de Chile (06-01)

    def save(self, *args, **kwargs):
        # 14-04 (B.2): toda cotización nueva recibe su folio aquí, por cualquier camino. El
        # incremento del contador y el INSERT van en la misma transacción.
        if self.folio is not None:
            return super().save(*args, **kwargs)
        guardada = False
        try:
            with transaction.atomic():
                self.folio = SecuenciaFolio.siguiente(
                    SecuenciaFolio.COTIZACION,
                    piso=lambda: Cotizacion.objects.aggregate(m=Max('folio'))['m'] or 0)
                super().save(*args, **kwargs)
            guardada = True
        finally:
            if not guardada:
                # Si algo falló, la transacción ya se revirtió y el folio no quedó consumido: la
                # instancia no lo conserva (un segundo save() pide uno nuevo). El error sigue su curso.
                self.folio = None

    def __str__(self):
        return f"Cotización folio {self.folio} - {self.cliente.nombre}"


# Clase hecha para relacionar Productos con Cotizaciones y viceversa.
class ItemCotizacion(models.Model):
    cotizacion = models.ForeignKey(Cotizacion, related_name='items', on_delete=models.CASCADE)
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT)
    cantidad = models.DecimalField(max_digits=10, decimal_places=2, default=1)
    # Guardamos el precio al momento de cotizar (por si sube después)
    precio_unitario = models.IntegerField(help_text="Precio al momento de cotizar")

    def __str__(self):
        return f"{self.cantidad} x {self.producto.nombre}"

    @property
    def subtotal(self):
        return self.cantidad * self.precio_unitario
