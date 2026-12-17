"""Clientes: el modelo `Cliente`."""
from django.db import models

from ..validadores import normalizar_rut, validar_rut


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
