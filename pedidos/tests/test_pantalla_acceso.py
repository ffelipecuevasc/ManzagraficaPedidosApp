"""15-03 · Inicio de sesión: imagen de marca, avisos sin parpadeo y campos con autocompletado.

El límite de intentos (04-08) y el doble envío (00-06, G48) tienen sus propias pruebas y no cambian.
La caché del límite persiste entre pruebas: cada una la vacía en `setUp`.
"""
import hashlib
import re
from pathlib import Path

from django.conf import settings
from django.core.cache import caches
from django.templatetags.static import static
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from pedidos.limite_acceso import FALLOS_POR_USUARIO

from . import factorias

BASE_DIR = Path(settings.BASE_DIR)
IMAGEN = BASE_DIR / 'static' / 'img' / 'acceso-marca.svg'
CSS_COMPILADO = BASE_DIR / 'static' / 'css' / 'tailwind.css'
# SHA-256 de `referencias/recursos/acceso-marca.svg`, con fin de línea LF: la imagen se copia sin modificar.
HUELLA_IMAGEN = 'd143b95c08c65121cf78a3861767ff430c5c75482e076d53d3263c189e0e82fd'
TEXTO_BLOQUEO = 'Hubo demasiados intentos fallidos. Espera 15 minutos y vuelve a intentarlo.'


def etiqueta_con_id(html, identificador):
    """La etiqueta de apertura que lleva ese `id`."""
    hallada = re.search(rf'<[a-z]+\b[^>]*?\bid="{identificador}"[^>]*>', html)
    return hallada.group(0) if hallada else ''


def aviso(html):
    """El tramo que va desde el aviso (`role="alert"`) hasta el formulario, que va debajo."""
    return html[html.index('role="alert"'):html.index('<form')]


class BaseDelAcceso(TestCase):
    def setUp(self):
        caches['acceso'].clear()
        self.addCleanup(caches['acceso'].clear)

    def pagina(self, consulta=''):
        respuesta = self.client.get(reverse('login') + consulta)
        self.assertEqual(respuesta.status_code, 200)
        return respuesta.content.decode()

    def intentar(self, usuario='inventado', clave='equivocada'):
        return self.client.post(reverse('login'), {'username': usuario, 'password': clave}).content.decode()


class FormularioTests(BaseDelAcceso):
    def test_conserva_los_identificadores_el_destino_y_el_token(self):
        html = self.pagina('?next=/pedidos/lista/')

        for identificador in ('id_username', 'id_password', 'form-acceso', 'btn-acceso', 'theme-toggle'):
            with self.subTest(identificador=identificador):
                self.assertEqual(html.count(f'id="{identificador}"'), 1)
        self.assertIn('<input type="hidden" name="next" value="/pedidos/lista/">', html)
        self.assertIn('name="csrfmiddlewaretoken"', html)
        self.assertIn('name="username"', etiqueta_con_id(html, 'id_username'))
        self.assertIn('name="password"', etiqueta_con_id(html, 'id_password'))

    def test_los_campos_declaran_el_autocompletado(self):
        html = self.pagina()

        self.assertIn('autocomplete="username"', etiqueta_con_id(html, 'id_username'))
        self.assertIn('autocomplete="current-password"', etiqueta_con_id(html, 'id_password'))


class MarcaYTextosTests(BaseDelAcceso):
    def test_la_imagen_de_marca_declara_texto_alternativo_y_medidas(self):
        html = self.pagina()

        imagenes = re.findall(r'<img\b[^>]*>', html)
        self.assertEqual(len(imagenes), 1)
        self.assertIn(f'src="{static("img/acceso-marca.svg")}"', imagenes[0])
        self.assertIn('alt="Composición gráfica en amarillo con el nombre Manza Gráfica:', imagenes[0])
        self.assertIn('width="864"', imagenes[0])
        self.assertIn('height="900"', imagenes[0])
        self.assertIn('object-cover', imagenes[0])

    def test_muestra_los_textos_aprobados(self):
        html = self.pagina()

        for texto in ('Sistema de control interno', 'Bienvenido', 'Ingresar al sistema', 'Modo claro',
                      'Modo oscuro', '&copy; 2026 Manza Gráfica App'):
            with self.subTest(texto=texto):
                self.assertIn(texto, html)


class AvisosTests(BaseDelAcceso):
    def test_sin_errores_no_hay_aviso(self):
        self.assertNotIn('role="alert"', self.pagina())

    def test_con_credenciales_malas_muestra_su_aviso_sin_parpadeo(self):
        html = self.intentar()

        self.assertEqual(html.count('role="alert"'), 1)
        self.assertIn('Credenciales incorrectas', aviso(html))
        self.assertIn('Usuario o contraseña no válidos.', aviso(html))
        self.assertIn('data-icono="gpp-bad-outline"', aviso(html))
        self.assertNotIn('animate-pulse', html)

    def test_con_el_acceso_bloqueado_muestra_su_aviso_sin_parpadeo(self):
        factorias.crear_usuario('inventado', password='clave-correcta-123')
        for _ in range(FALLOS_POR_USUARIO):
            self.intentar()
        html = self.intentar(clave='clave-correcta-123')

        self.assertEqual(html.count('role="alert"'), 1)
        self.assertIn('Acceso bloqueado por 15 minutos', aviso(html))
        self.assertIn(TEXTO_BLOQUEO, aviso(html))
        self.assertIn('data-icono="lock-clock-outline"', aviso(html))
        self.assertNotIn('Credenciales incorrectas', html)
        self.assertNotIn('animate-pulse', html)


class ImagenDeMarcaTests(SimpleTestCase):
    def test_la_imagen_es_la_de_la_referencia_sin_modificar(self):
        self.assertTrue(IMAGEN.is_file(), 'falta static/img/acceso-marca.svg')
        contenido = IMAGEN.read_bytes().replace(b'\r\n', b'\n')
        self.assertEqual(hashlib.sha256(contenido).hexdigest(), HUELLA_IMAGEN)


class EstilosDelAccesoTests(SimpleTestCase):
    def test_las_piezas_propias_del_acceso_estan_compiladas(self):
        css = CSS_COMPILADO.read_text(encoding='utf-8')

        self.assertRegex(css, r'\.acceso-banda\{[^}]*height:clamp\(')
        # En pantallas anchas y altas (tablet) la banda crece para que el nombre de la imagen se vea completo.
        self.assertRegex(css, r'\.acceso-banda\{[^}]*height:clamp\([^}]*70vw')
        self.assertRegex(css, r'input\.campo-acceso\{')
        self.assertRegex(css, r'\.dark form input\.campo-acceso\{[^}]*!important')
