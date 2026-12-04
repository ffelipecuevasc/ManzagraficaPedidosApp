"""Pruebas de la app pedidos, organizadas por dominio (iteración 02-01).

Procedimiento y convenciones: docs/operacion/pruebas.md.
"""
import os

from django.conf import settings

from pedidos import mantencion


def _respaldo_que_no_ejecuta_mysqldump(prefijo='respaldo', tope_segundos=None):
    """Red de seguridad de la 06-02: ninguna prueba ejecuta `mysqldump` por accidente.

    Desde la 06-02 el panel (`GET /`) corre la mantención diaria y, si el corte de los días 1 y 15
    está pendiente, generaría un respaldo real: escribiría en `backups/` y su rotación borraría
    respaldos reales del PC de desarrollo. Mientras corren las pruebas, el punto donde la
    mantención busca `generar_respaldo_mysql` entrega una ruta ficticia sin escribir nada. Las
    pruebas que miran el respaldo lo reemplazan con su propio `mock.patch.object`, que restaura
    este reemplazo al terminar.
    """
    return os.path.join(settings.BASE_DIR, 'backups', 'respaldo_ficticio_de_prueba.sql')


mantencion.generar_respaldo_mysql = _respaldo_que_no_ejecuta_mysqldump
