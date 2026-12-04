"""Script versionado `scripts/diagnostico/medir_volcado.py` (06-02, D3 = A).

Cubre lo que el script promete, sin ejecutar `mysqldump` ni tocar la réplica:
    (a) se niega con cualquier base que no sea `manzagrafica_replica`, sin consultar;
    (b) resume con mínimo, mediana y máximo;
    (c) mide con una función de volcado reemplazada, en una carpeta temporal que se borra y sin
        dejar `BASE_DIR` cambiado;
    (d) avisa si hay menos de 10 corridas y no imprime nada que no sea un número.
"""
import contextlib
import importlib.util
import io
import os
import subprocess
from pathlib import Path
from unittest import mock

from django.conf import settings
from django.test import SimpleTestCase, TestCase

RUTA_SCRIPT = Path(__file__).resolve().parents[2] / 'scripts' / 'diagnostico' / 'medir_volcado.py'


def cargar_script():
    spec = importlib.util.spec_from_file_location('medir_volcado', RUTA_SCRIPT)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def ejecutar_main(script, *argumentos):
    salida = io.StringIO()
    with contextlib.redirect_stdout(salida):
        codigo = script.main(list(argumentos))
    return codigo, salida.getvalue()


class NegativaDeReplicaTests(SimpleTestCase):
    def setUp(self):
        self.script = cargar_script()

    def test_con_la_base_de_pruebas_se_niega(self):
        codigo, salida = ejecutar_main(self.script)
        self.assertEqual(codigo, 2)
        self.assertIn('NO SE EJECUTA', salida)
        self.assertIn('manzagrafica_replica', salida)

    def test_con_la_base_local_o_de_produccion_se_niega(self):
        for nombre in ('manzagrafica_local', 'manzagrafica', 'manzagrafica_e2e'):
            with self.subTest(base=nombre):
                with mock.patch.dict(settings.DATABASES['default'], {'NAME': nombre}):
                    codigo, salida = ejecutar_main(self.script)
                self.assertEqual(codigo, 2)
                self.assertIn(f'{nombre!r}', salida)

    def test_con_un_servidor_no_local_se_niega_aunque_la_base_sea_la_replica(self):
        with mock.patch.dict(settings.DATABASES['default'],
                             {'NAME': 'manzagrafica_replica', 'HOST': 'bd.ejemplo.invalido'}):
            codigo, salida = ejecutar_main(self.script)
        self.assertEqual(codigo, 2)
        self.assertIn('no es local', salida)

    def test_sin_corridas_no_se_ejecuta(self):
        codigo, salida = ejecutar_main(self.script, '--corridas', '0')
        self.assertEqual(codigo, 2)
        self.assertIn('NO SE EJECUTA', salida)


class ResumenTests(SimpleTestCase):
    def setUp(self):
        self.script = cargar_script()

    def test_minimo_mediana_y_maximo(self):
        self.assertEqual(self.script.resumen([0.9, 0.3, 0.5, 2.0, 0.4]), (0.3, 0.5, 2.0))

    def test_pide_al_menos_diez_corridas_por_defecto(self):
        self.assertEqual(self.script.CORRIDAS_POR_DEFECTO, 10)
        self.assertEqual(self.script.MINIMO_DE_CORRIDAS, 10)


class MedicionConVolcadoReemplazadoTests(TestCase):
    """(c) y (d): el camino completo del script con una función que escribe un archivo pequeño."""

    def setUp(self):
        self.script = cargar_script()
        self.rutas = []
        # No espera un segundo entre corridas: el volcado es un doble.
        parche = mock.patch.object(self.script, 'esperar_otro_segundo', return_value=0)
        parche.start()
        self.addCleanup(parche.stop)

    def volcado_falso(self, prefijo='respaldo'):
        ruta = os.path.join(settings.BASE_DIR, f'{prefijo}_falso_{len(self.rutas)}.sql')
        with open(ruta, 'wb') as archivo:
            archivo.write(b'-- volcado de prueba\n')
        self.rutas.append(ruta)
        return ruta

    def ejecutar(self, corridas):
        lineas = []
        self.script.ejecutar(lineas.append, corridas, generar=self.volcado_falso)
        return '\n'.join(lineas)

    def test_mide_las_corridas_pedidas_con_el_prefijo_de_medicion(self):
        texto = self.ejecutar(10)
        self.assertEqual(len(self.rutas), 10)
        self.assertTrue(all(os.path.basename(r).startswith('medicion_') for r in self.rutas))
        self.assertIn('Corrida 1 (caché fría)', texto)
        self.assertIn('mediana (s)', texto)
        self.assertNotIn('AVISO', texto)

    def test_los_volcados_van_a_una_carpeta_temporal_que_se_borra(self):
        original = settings.BASE_DIR
        self.ejecutar(3)
        self.assertEqual(settings.BASE_DIR, original)
        carpetas = {os.path.dirname(r) for r in self.rutas}
        self.assertEqual(len(carpetas), 1)
        carpeta = carpetas.pop()
        self.assertNotEqual(Path(carpeta), Path(original) / 'backups')
        self.assertFalse(os.path.exists(carpeta), 'la carpeta temporal se borra al terminar')

    def test_avisa_si_son_menos_de_diez_corridas(self):
        self.assertIn('AVISO', self.ejecutar(3))

    def test_imprime_solo_numeros_y_encabezados(self):
        texto = self.ejecutar(10)
        self.assertNotIn(str(settings.BASE_DIR), texto)
        self.assertNotIn('.sql', texto)


# ---------------------------------------------------------------------------
# Medir por `docker exec` cuando el PC no tiene `mysqldump` (decisión del 2026-12-04)
# ---------------------------------------------------------------------------
CLAVE_DE_PRUEBA = 'clave-secreta-de-prueba-9x'


def sin_mysqldump_con_docker(programa):
    """Reemplazo de `shutil.which`: solo `docker` está en el PATH."""
    return 'C:\\docker.exe' if programa == 'docker' else None


def con_mysqldump(programa):
    return f'/usr/bin/{programa}' if programa == 'mysqldump' else None


def sin_nada(programa):
    return None


class ElegirMetodoTests(SimpleTestCase):
    """Con `mysqldump` en el PATH el script sigue como antes; sin él, usa `docker exec`."""

    def setUp(self):
        self.script = cargar_script()

    def test_con_mysqldump_usa_generar_respaldo_mysql(self):
        from pedidos.utils import generar_respaldo_mysql
        with mock.patch.object(self.script.shutil, 'which', side_effect=con_mysqldump):
            metodo, generar = self.script.elegir_volcado()
        self.assertEqual(metodo, self.script.METODO_MYSQLDUMP)
        self.assertIs(generar, generar_respaldo_mysql)

    def test_con_mysqldump_y_docker_prefiere_mysqldump(self):
        with mock.patch.object(self.script.shutil, 'which', side_effect=lambda p: f'/bin/{p}'):
            metodo, _ = self.script.elegir_volcado()
        self.assertEqual(metodo, self.script.METODO_MYSQLDUMP)

    def test_sin_mysqldump_pero_con_docker_usa_docker_exec(self):
        with mock.patch.object(self.script.shutil, 'which', side_effect=sin_mysqldump_con_docker):
            metodo, generar = self.script.elegir_volcado()
        self.assertEqual(metodo, self.script.METODO_DOCKER)
        self.assertIs(generar, self.script.volcar_con_docker)

    def test_sin_mysqldump_ni_docker_explica_que_falta(self):
        with mock.patch.object(self.script.shutil, 'which', side_effect=sin_nada):
            with self.assertRaises(self.script.ErrorDeMedicion) as contexto:
                self.script.elegir_volcado()
        mensaje = str(contexto.exception)
        self.assertIn('mysqldump', mensaje)
        self.assertIn('docker', mensaje)

    def test_ninguna_eleccion_ejecuta_nada(self):
        with mock.patch.object(self.script.shutil, 'which', side_effect=sin_mysqldump_con_docker), \
                mock.patch.object(self.script.subprocess, 'run') as ejecutar:
            self.script.elegir_volcado()
        ejecutar.assert_not_called()


class VolcadoPorDockerTests(SimpleTestCase):
    """`volcar_con_docker` arma el `docker exec` contra el contenedor de la réplica; `subprocess.run`
    está reemplazado: ninguna prueba ejecuta `docker` ni `mysqldump`."""

    def setUp(self):
        self.script = cargar_script()
        import tempfile
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.temporal = temporal.name
        ajuste = mock.patch.object(settings, 'BASE_DIR', self.temporal)
        ajuste.start()
        self.addCleanup(ajuste.stop)
        clave = mock.patch.dict(settings.DATABASES['default'], {'PASSWORD': CLAVE_DE_PRUEBA})
        clave.start()
        self.addCleanup(clave.stop)

    def volcar(self, contenido=b'-- volcado de prueba\n', efecto=None):
        llamadas = []

        def falso(argumentos, **opciones):
            llamadas.append((argumentos, opciones))
            if efecto:
                opciones['stdout'].write(b'-- parcial\n')
                raise efecto
            opciones['stdout'].write(contenido)
            return subprocess.CompletedProcess(argumentos, 0, b'', b'')

        with mock.patch.object(self.script.subprocess, 'run', side_effect=falso):
            ruta = self.script.volcar_con_docker(prefijo='medicion')
        return ruta, llamadas

    def test_ejecuta_docker_exec_contra_el_contenedor_de_la_replica(self):
        _, llamadas = self.volcar()
        (argumentos, _), = llamadas
        self.assertEqual(argumentos[:6], ['docker', 'exec', 'manzagrafica-mysql', 'sh', '-c', argumentos[5]])
        comando = argumentos[5]
        for parte in ('exec mysqldump', '-uroot', '--no-tablespaces', '--set-gtid-purged=OFF',
                      'manzagrafica_replica'):
            self.assertIn(parte, comando)

    def test_la_contrasena_se_lee_dentro_del_contenedor_y_no_viaja_ni_se_imprime(self):
        ruta, llamadas = self.volcar()
        (argumentos, opciones), = llamadas
        comando = argumentos[5]
        self.assertIn('$MYSQL_ROOT_PASSWORD', comando)            # la expande `sh` dentro del contenedor
        self.assertNotIn(CLAVE_DE_PRUEBA, ' '.join(argumentos))   # ni la del archivo de configuración
        self.assertNotIn(CLAVE_DE_PRUEBA, repr(opciones))
        self.assertNotIn(CLAVE_DE_PRUEBA, ruta)
        self.assertFalse(opciones.get('shell', False), 'sin shell en el equipo: nada que expandir ahí')

    def test_el_volcado_va_a_la_carpeta_temporal_y_no_a_backups(self):
        ruta, _ = self.volcar(contenido=b'x' * 123)
        self.assertEqual(Path(ruta).parent, Path(self.temporal) / 'backups')
        self.assertTrue(os.path.basename(ruta).startswith('medicion_'))
        self.assertEqual(os.path.getsize(ruta), 123)

    def test_si_docker_falla_borra_el_parcial_y_explica_sin_la_contrasena(self):
        error = subprocess.CalledProcessError(
            1, 'docker', stderr=('Error response from daemon: No such container: manzagrafica-mysql\n'
                                 'otra línea').encode())
        with self.assertRaises(self.script.ErrorDeMedicion) as contexto:
            self.volcar(efecto=error)
        mensaje = str(contexto.exception)
        self.assertIn('No such container', mensaje)
        self.assertNotIn('otra línea', mensaje)
        self.assertNotIn(CLAVE_DE_PRUEBA, mensaje)
        self.assertEqual(os.listdir(Path(self.temporal) / 'backups'), [])

    def test_el_aviso_de_contrasena_en_la_linea_de_comandos_no_tapa_el_error_real(self):
        error = subprocess.CalledProcessError(
            2, 'docker', stderr=(b'mysqldump: [Warning] Using a password on the command line interface '
                                 b'can be insecure.\nmysqldump: Got error: 1045: Access denied for user\n'))
        with self.assertRaises(self.script.ErrorDeMedicion) as contexto:
            self.volcar(efecto=error)
        self.assertIn('Access denied', str(contexto.exception))
        self.assertNotIn('Using a password', str(contexto.exception))

    def test_si_docker_desaparece_del_equipo_lo_explica_y_no_deja_parcial(self):
        with self.assertRaises(self.script.ErrorDeMedicion) as contexto:
            self.volcar(efecto=FileNotFoundError('docker'))
        self.assertIn('No se pudo ejecutar `docker`', str(contexto.exception))
        self.assertEqual(os.listdir(Path(self.temporal) / 'backups'), [])

    def test_si_docker_no_responde_el_mensaje_sugiere_encender_el_contenedor(self):
        error = subprocess.CalledProcessError(1, 'docker', stderr=b'')
        with self.assertRaises(self.script.ErrorDeMedicion) as contexto:
            self.volcar(efecto=error)
        self.assertIn('docker compose up -d', str(contexto.exception))


class EjecutarPorDockerTests(TestCase):
    """El camino completo con `docker exec` reemplazado: qué dice el informe y dónde quedan los archivos."""

    def setUp(self):
        self.script = cargar_script()
        for parche in (mock.patch.object(self.script, 'esperar_otro_segundo', return_value=0),
                       mock.patch.dict(settings.DATABASES['default'], {'PASSWORD': CLAVE_DE_PRUEBA})):
            parche.start()
            self.addCleanup(parche.stop)
        self.destinos = []

    def correr(self, which, corridas=10):
        def falso(argumentos, **opciones):
            opciones['stdout'].write(b'-- volcado de prueba\n')
            self.destinos.append(opciones['stdout'].name)
            return subprocess.CompletedProcess(argumentos, 0, b'', b'')

        lineas = []
        with mock.patch.object(self.script.shutil, 'which', side_effect=which), \
                mock.patch.object(self.script.subprocess, 'run', side_effect=falso):
            self.script.ejecutar(lineas.append, corridas)
        return '\n'.join(lineas)

    def test_sin_mysqldump_mide_por_docker_exec_y_lo_dice_con_claridad(self):
        texto = self.correr(sin_mysqldump_con_docker)
        self.assertEqual(len(self.destinos), 10)
        self.assertIn('`docker exec`', texto)
        self.assertIn('incluye su costo, unas décimas de segundo', texto)
        self.assertIn('piso', texto)

    def test_el_informe_aclara_que_docker_exec_no_pasa_por_generar_respaldo_mysql(self):
        texto = self.correr(sin_mysqldump_con_docker)
        self.assertIn('no pasa por `generar_respaldo_mysql()`', texto)

    def test_con_mysqldump_el_informe_dice_generar_respaldo_mysql(self):
        llamadas = []
        lineas = []

        def volcado(prefijo='respaldo'):
            llamadas.append(prefijo)
            ruta = os.path.join(settings.BASE_DIR, f'{prefijo}_falso.sql')
            with open(ruta, 'wb') as archivo:
                archivo.write(b'x')
            return ruta

        with mock.patch.object(self.script.shutil, 'which', side_effect=con_mysqldump), \
                mock.patch('pedidos.utils.generar_respaldo_mysql', side_effect=volcado):
            self.script.ejecutar(lineas.append, 10)
        texto = '\n'.join(lineas)
        self.assertEqual(len(llamadas), 10)
        self.assertIn('`generar_respaldo_mysql()`', texto)
        self.assertNotIn('docker exec', texto)
        self.assertIn('piso', texto)

    def test_los_archivos_quedan_en_la_carpeta_temporal_que_se_borra(self):
        original = settings.BASE_DIR
        self.correr(sin_mysqldump_con_docker, corridas=3)
        carpetas = {os.path.dirname(destino) for destino in self.destinos}
        self.assertEqual(len(carpetas), 1)
        carpeta = carpetas.pop()
        self.assertNotEqual(Path(carpeta), Path(original) / 'backups')
        self.assertFalse(os.path.exists(carpeta), 'la carpeta temporal se borra al terminar')
        self.assertEqual(settings.BASE_DIR, original)

    def test_no_imprime_la_contrasena_ni_rutas(self):
        texto = self.correr(sin_mysqldump_con_docker)
        self.assertNotIn(CLAVE_DE_PRUEBA, texto)
        self.assertNotIn('MYSQL_ROOT_PASSWORD', texto)
        self.assertNotIn(str(settings.BASE_DIR), texto)

    def test_sin_mysqldump_ni_docker_no_corre_nada_y_avisa(self):
        with self.assertRaises(self.script.ErrorDeMedicion):
            self.correr(sin_nada)
        self.assertEqual(self.destinos, [])
