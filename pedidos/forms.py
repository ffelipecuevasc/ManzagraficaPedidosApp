from datetime import timedelta

from django import forms
from django.contrib.admin.forms import AdminAuthenticationForm
from django.contrib.auth.forms import AuthenticationForm
from django.core.files.uploadedfile import UploadedFile
from django.utils import timezone
from . import limite_acceso
from .models import Pedido, Cliente, Cotizacion, Producto, Pago
from .sanitizar import sanitizar_html


class FechaInput(forms.DateInput):
    """Campo de fecha del navegador (`<input type="date">`) que pinta `aaaa-mm-dd` (14-05, AUD-05-026).

    Con `es-cl`, un `DateInput` sin `format` pinta `dd/mm/aaaa`; el navegador exige `aaaa-mm-dd` en
    un `type="date"`, descarta el valor y deja el campo vacío, y guardar sin retocar la fecha la
    borra. Todo campo de fecha con calendario del navegador usa este widget. La lectura no cambia:
    el servidor acepta ISO además de los formatos de `es-cl`.
    """
    input_type = 'date'

    def __init__(self, attrs=None):
        super().__init__(attrs=attrs, format='%Y-%m-%d')


class AreaDeEditor(forms.Textarea):
    """Área de texto que alimenta el editor de texto: entrega el valor ya limpio (08-08, D4).

    El editor inserta como HTML lo que recibe. Lo guardado antes de la 04-07, o escrito sin pasar
    por un formulario, podría traer código. Se limpia al pintar, también cuando el formulario vuelve
    con errores; lo guardado no se toca.

    Tampoco lleva `required` en el HTML (15-09): el editor esconde el área, y el navegador frenaba el
    envío en silencio porque no podía mostrar su aviso. La obligación la comprueba el servidor, que
    devuelve el mensaje junto al campo.
    """

    def use_required_attribute(self, initial):
        return False

    def format_value(self, value):
        return sanitizar_html(super().format_value(value))


class LimiteAccesoMixin:
    """Revisa el bloqueo ANTES de autenticar (04-08, D1 y D2).

    Si el usuario o la dirección están bloqueados, corta sin llamar a `authenticate()`: así el
    intento no emite `user_login_failed` ni escribe otra fila de evento. El mensaje es el mismo
    exista o no el usuario. `bloqueado` lo usa la plantilla para mostrar la rama del bloqueo.
    """

    bloqueado = False

    def clean(self):
        if self.request is not None and limite_acceso.esta_bloqueado(self.request, self.cleaned_data.get('username')):
            self.bloqueado = True
            raise forms.ValidationError(limite_acceso.TEXTO_BLOQUEO, code='bloqueado')
        return super().clean()


class FormularioAcceso(LimiteAccesoMixin, AuthenticationForm):
    """Acceso de `accounts/login/`."""


class FormularioAccesoAdmin(LimiteAccesoMixin, AdminAuthenticationForm):
    """Acceso del admin de Django (`admin.site.login_form`); comparte los contadores."""


class ErroresAccesiblesMixin:
    """Enlaza cada campo con error a su mensaje (03-04, AGENTS.md 8.17).

    La plantilla escribe el mensaje con `id="error-<campo>"` y `role="alert"`; aquí el campo recibe
    `aria-invalid` y `aria-describedby` para que un lector de pantalla los una. Se aplica al validar,
    en la copia de campos de cada formulario.
    """

    def full_clean(self):
        super().full_clean()
        for nombre in self.errors:
            campo = self.fields.get(nombre)
            if campo is not None:
                campo.widget.attrs.update({'aria-invalid': 'true', 'aria-describedby': f'error-{nombre}'})


class ClienteForm(ErroresAccesiblesMixin, forms.ModelForm):
    class Meta:
        model = Cliente
        fields = '__all__'
        widgets = {
            # Mantenemos placeholder porque es un atributo útil de guía, no solo estilo
            'email': forms.TextInput(attrs={'placeholder': 'Ej: correo@ejemplo.com o "No registrado"'}),
        }
        # El nombre del campo no lleva tilde; lo que se lee, sí (15-09).
        labels = {'telefono': 'Teléfono'}

class CotizacionForm(ErroresAccesiblesMixin, forms.ModelForm):
    class Meta:
        model = Cotizacion
        fields = ['cliente', 'resumen', 'detalles', 'valor_total', 'validez', 'fecha_emision']
        widgets = {
            # Calendario del navegador, con la fecha en `aaaa-mm-dd` (14-05)
            'fecha_emision': FechaInput(),
            'detalles': AreaDeEditor(),
        }

    def clean_detalles(self):
        # HTML del editor: solo la lista blanca de la 04-07 (D1, al guardar).
        return sanitizar_html(self.cleaned_data.get('detalles'))

class PedidoForm(ErroresAccesiblesMixin, forms.ModelForm):
    # CAMPO VIRTUAL: No existe en el modelo Pedido, sirve para crear el Pago automáticamente
    abono_inicial = forms.IntegerField(
        required=False,
        initial=0,
        label="Abono Inicial ($)",
        min_value=0,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0'})
    )

    class Meta:
        model = Pedido
        # 07-04 (D8): `fields` y no `exclude`: un campo nuevo del modelo no entra al formulario sin una decisión.
        # Quedan fuera `fecha_solicitud`, `creado_por`, `estado_pago`, `estado` y `prioridad`.
        fields = ['cliente', 'resumen_pedido', 'detalles_pedido', 'imagen_referencia', 'fecha_entrega',
                  'valor_venta']

        widgets = {
            'cliente': forms.Select(attrs={'class': 'form-select select2'}),
            'resumen_pedido': forms.TextInput(
                attrs={'class': 'form-control', 'placeholder': 'Ej: Tarjetas de Presentación'}),
            'detalles_pedido': AreaDeEditor(attrs={'class': 'form-control', 'rows': 4}),

            # Calendario del navegador, con la fecha en `aaaa-mm-dd`: sin esto, al editar el campo
            # salía vacío y guardar sin retocarlo borraba la fecha (14-05, AUD-05-026)
            'fecha_entrega': FechaInput(attrs={'class': 'form-control'}),

            'valor_venta': forms.NumberInput(attrs={'class': 'form-control'}),
            # 'estado' y 'prioridad' se eliminan de widgets porque ya no están en el form
        }

    def clean_detalles_pedido(self):
        # HTML del editor: solo la lista blanca de la 04-07 (D1, al guardar).
        return sanitizar_html(self.cleaned_data.get('detalles_pedido'))

    def clean_imagen_referencia(self):
        # 04-08 (D5): tope de 5 MB. Solo se mide una imagen recién subida, no la ya guardada.
        imagen = self.cleaned_data.get('imagen_referencia')
        if isinstance(imagen, UploadedFile) and imagen.size > limite_acceso.TOPE_IMAGEN_BYTES:
            raise forms.ValidationError(
                'La imagen de referencia supera los 5 MB. Elige una imagen más liviana.', code='imagen_grande')
        return imagen

    def clean_abono_inicial(self):
        """Validar que el abono no sea mayor al total."""
        abono = self.cleaned_data.get('abono_inicial') or 0
        total = self.cleaned_data.get('valor_venta') or 0

        if total > 0 and abono > total:
            raise forms.ValidationError("El abono inicial no puede ser mayor al valor total del pedido.")
        return abono


class PedidoEdicionForm(PedidoForm):
    """El pedido al editar, sin `abono_inicial` (14-06, D2 A, AUD-05-037).

    La edición nunca creó pagos: el campo se mostraba y lo escrito se perdía en silencio. Los pagos
    posteriores se registran con «Ingresar Pago». Si un envío trae igual un abono (una página
    abierta antes del despliegue), `editar_pedido` lo revisa en `request.POST` y lo rechaza (D1 A).
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        del self.fields['abono_inicial']

class PagoForm(ErroresAccesiblesMixin, forms.ModelForm):
    class Meta:
        model = Pago
        fields = ['pedido', 'monto', 'metodo', 'nota']
        widgets = {
            'pedido': forms.Select(attrs={'class': 'form-select select2'}),
            'monto': forms.NumberInput(attrs={'class': 'form-control'}),
            'metodo': forms.Select(attrs={'class': 'form-select'}),
            'nota': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Detalles opcionales...'}),
        }
        # Aviso con tuteo cuando el pedido no se reconoce (14-01, D4, AUD-05-010).
        error_messages = {
            'pedido': {
                'invalid_choice': "No se reconoció el pedido. Vuelve a abrir el pago desde el pedido o elígelo en la lista.",
            },
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Pedidos por id descendente. `select_related('cliente')` porque cada opción pinta
        # `Pedido.__str__`, que lee el cliente: sin él, una consulta por pedido (14-01, AUD-05-011).
        self.fields['pedido'].queryset = Pedido.objects.select_related('cliente').order_by('-id')

class ConversionCotizacionForm(forms.Form):
    """Datos de la conversión de una cotización en pedido (03-03, AUD-02-005 y AUD-02-027).

    Valida la fecha de entrega y el abono inicial. El estado de la cotización lo comprueba el servicio
    `convertir_cotizacion` (`services/cotizaciones.py`), dentro de la transacción. El método de pago se sigue
    leyendo de la petición, como antes.
    """
    fecha_entrega = forms.DateField(
        label="Fecha de entrega",
        error_messages={
            'required': "Indica para cuándo es el trabajo.",
            'invalid': "Escribe una fecha de entrega válida.",
        },
    )
    valor_abonado = forms.IntegerField(
        required=False,
        min_value=0,
        label="Pago inicial ($)",
        error_messages={
            'invalid': "El pago inicial debe ser un número entero, sin puntos ni decimales.",
            'min_value': "El pago inicial no puede ser negativo.",
        },
    )

    def __init__(self, *args, valor_total, **kwargs):
        super().__init__(*args, **kwargs)
        self.valor_total = valor_total

    def clean_valor_abonado(self):
        """Vacío equivale a 0. No puede superar el total, salvo que el total sea 0 (como `PedidoForm`)."""
        abono = self.cleaned_data.get('valor_abonado') or 0
        if self.valor_total > 0 and abono > self.valor_total:
            raise forms.ValidationError("El abono no puede ser mayor al valor total de la cotización.")
        return abono


class FechaDesdeMananaValidator:
    """Exige una fecha desde mañana en hora de Chile (14-02, respuesta f del cliente; regla 8.6).

    Reutilizable: por ahora solo lo usa `ReabrirPedidoForm`. Aplicarlo al crear, editar o
    convertir es trabajo de la Épica 10.
    """
    mensaje = "La fecha de entrega debe ser desde mañana."

    def minimo(self):
        return timezone.localdate() + timedelta(days=1)

    def __call__(self, valor):
        if valor is not None and valor < self.minimo():
            raise forms.ValidationError(self.mensaje, code='fecha_minima')


class ReabrirPedidoForm(ErroresAccesiblesMixin, forms.Form):
    """Fecha de entrega del pedido reabierto (14-02, D4): obligatoria, vacía al abrir y desde mañana."""
    fecha_entrega = forms.DateField(
        label="Fecha de entrega del pedido nuevo",
        validators=[FechaDesdeMananaValidator()],
        widget=FechaInput(),
        error_messages={
            'required': "Indica para cuándo es el pedido nuevo.",
            'invalid': "Escribe una fecha de entrega válida.",
        },
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # El navegador ayuda con el mínimo; la regla la valida el servidor.
        self.fields['fecha_entrega'].widget.attrs['min'] = FechaDesdeMananaValidator().minimo().isoformat()


class ProductoForm(ErroresAccesiblesMixin, forms.ModelForm):
    class Meta:
        model = Producto
        fields = ['nombre', 'unidad', 'valor_neto', 'descripcion']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Tarjetas de Visita'}),
            'unidad': forms.Select(attrs={'class': 'form-control'}),  # Tres opciones: sin buscador (08-07, D5)
            'valor_neto': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0'}),
            'descripcion': AreaDeEditor(attrs={'class': 'form-control summernote-editor', 'rows': 3}),
        }
        labels = {
            'valor_neto': 'Valor Neto (Sin IVA)',
            'unidad': 'Unidad de Medida',
            'descripcion': 'Descripción',
        }

    def clean_descripcion(self):
        # HTML del editor (también la creación rápida): solo la lista blanca de la 04-07 (D1).
        return sanitizar_html(self.cleaned_data.get('descripcion'))