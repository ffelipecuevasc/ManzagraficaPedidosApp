from django.db import models, transaction
from datetime import timedelta
from django.utils import timezone
from django.db.models import Max, Sum
from django.contrib.auth.models import User

from .validadores import normalizar_rut, validar_rut

# Clase básica de Clientes
class Cliente(models.Model):
    nombre = models.CharField(max_length=100)
    # 14-04 (D1): obligatorio y sin índice único (los clientes anteriores comparten el provisorio
    # 00.000.000-0). La validación vive aquí, no en MySQL, para que la apliquen el formulario, el
    # admin y el modal de cliente rápido.
    rut = models.CharField(max_length=12, verbose_name='RUT', validators=[validar_rut],
                           help_text='Con o sin puntos y guion. Ej: 12.345.678-5')
    telefono = models.CharField(max_length=20, help_text='Formato WhatsApp')
    email = models.CharField(max_length=100, blank=True, null=True)

    @property
    def telefono_whatsapp(self):
        """
        Toma el teléfono (ej: '+56 9 1234-5678') y lo deja limpio
        para la URL de WhatsApp (ej: '56912345678').
        """
        if not self.telefono:
            return ""
        # Quitamos espacios, el signo +, guiones y paréntesis
        limpio = self.telefono.replace(" ", "").replace("+", "").replace("-", "").replace("(", "").replace(")", "")
        return limpio

    def clean(self):
        # Único lugar de la normalización (14-04, A.4): formulario, admin y modal pasan por
        # full_clean(), que llama a clean() después de los validadores de campo.
        super().clean()
        self.rut = normalizar_rut(self.rut)

    def __str__(self):
        return self.nombre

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

# Clase minimizada de Productos
class Producto(models.Model):
    """
    Maestro de Productos / Servicios (Refactorizado con IVA 19%).
    """
    UNIDAD_CHOICES = [
        ('UNITARIO', 'Unitario'),
        ('METRO_CUADRADO', 'Metro Cuadrado (m2)'),
        ('METRO_LINEAL', 'Metro Lineal (ml)'),
    ]

    nombre = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True, null=True, help_text="Detalles técnicos o especificaciones base")

    # Nuevo campo: Unidad de medida
    unidad = models.CharField(max_length=20, choices=UNIDAD_CHOICES, default='UNITARIO')

    # Nuevo campo: Precio Base (Neto)
    valor_neto = models.IntegerField(help_text="Valor base sin impuestos")

    # Campos Calculados (Se llenan solos en el save)
    iva = models.IntegerField(help_text="19% del valor neto", editable=False)
    valor_bruto = models.IntegerField(help_text="Precio final con IVA (Neto + IVA)", editable=False)

    fecha_ingreso = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        """
        Sobrescribimos el guardar para calcular IVA y Bruto automáticamente.
        """
        # Calcular IVA (19%) - Usamos round para redondear matemáticamente antes de convertir a entero
        self.iva = int(round(self.valor_neto * 0.19))

        # Calcular Bruto
        self.valor_bruto = self.valor_neto + self.iva

        super().save(*args, **kwargs)

    def __str__(self):
        # Mostramos el precio final en el admin/selects para facilitar la vida
        return f"{self.nombre} (${self.valor_bruto} IVA inc.)"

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

# Clase preparada para guardar estadísticas de uso de la base de datos
class HistorialBD(models.Model):
    """
    Modelo técnico para registrar el crecimiento de la base de datos a lo largo del tiempo.
    Se llena automáticamente una vez al día para generar gráficos de tendencia.
    """
    fecha_registro = models.DateTimeField(auto_now_add=True)
    tamano_mb = models.DecimalField(max_digits=10, decimal_places=2, help_text="Tamaño ocupado en Megabytes")

    # Métricas de contexto (para correlacionar crecimiento con actividad)
    total_pedidos = models.IntegerField(default=0)
    total_clientes = models.IntegerField(default=0)
    total_cotizaciones = models.IntegerField(default=0)
    total_productos = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.fecha_registro.strftime('%d/%m/%Y')} - {self.tamano_mb} MB"


# Registro de eventos de negocio (Épica 01, RDA-008 y RDA-013).
# Responde «¿quién hizo qué y cuándo?». La retención y la purga están en pedidos/eventos.py.
class RegistroEvento(models.Model):
    # Inventario cerrado de 01-04. Cambiar las opciones es Clase 1 y obliga a estimar
    # de nuevo el crecimiento (RDA-008).
    TIPO_CHOICES = [
        ('pedido_creado', 'Pedido creado'),
        ('pedido_modificado', 'Pedido modificado'),
        ('pedido_eliminado', 'Pedido eliminado'),
        ('pedido_estado_cambiado', 'Estado de pedido cambiado'),
        ('pedido_duplicado', 'Pedido duplicado'),
        ('pago_registrado', 'Pago registrado'),
        ('pago_modificado', 'Pago modificado'),
        ('pago_eliminado', 'Pago eliminado'),
        ('cotizacion_convertida', 'Cotización convertida a pedido'),
        ('cliente_eliminado', 'Cliente eliminado'),
        ('producto_eliminado', 'Producto eliminado'),
        ('acceso_exitoso', 'Acceso exitoso'),
        ('acceso_fallido', 'Acceso fallido'),
        ('acceso_bloqueado', 'Acceso bloqueado'),
        ('respaldo_generado', 'Respaldo generado'),
        ('restauracion_ejecutada', 'Restauración ejecutada'),
    ]

    momento = models.DateTimeField(default=timezone.now, verbose_name="Momento")
    tipo = models.CharField(max_length=40, choices=TIPO_CHOICES, verbose_name="Tipo de evento")
    # Nulo para los eventos del sistema; si se elimina el usuario, el evento se conserva.
    usuario = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='eventos_registrados', verbose_name="Usuario")
    entidad = models.CharField(max_length=30, blank=True, verbose_name="Entidad afectada")
    entidad_id = models.PositiveIntegerField(null=True, blank=True, verbose_name="Identificador de la entidad")
    # Solo identificadores: nada de nombres, teléfonos, montos ni copias de objetos.
    resumen = models.CharField(max_length=255, verbose_name="Resumen")

    class Meta:
        verbose_name = "Registro de evento"
        verbose_name_plural = "Registro de eventos"
        ordering = ['-momento']
        indexes = [
            models.Index(fields=['momento'], name='evento_momento_idx'),
            models.Index(fields=['tipo', 'momento'], name='evento_tipo_momento_idx'),
        ]

    def __str__(self):
        return f"{self.get_tipo_display()} · {timezone.localtime(self.momento):%d/%m/%Y %H:%M}"