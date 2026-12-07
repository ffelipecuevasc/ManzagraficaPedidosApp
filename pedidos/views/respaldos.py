"""Módulo de base de datos: respaldos, descarga, restauración y estadísticas (07-01).

Se llama `respaldos` y no `base_datos` porque `pedidos/base_datos.py` ya existe (lógica de la 06-04).
Las pruebas parchan aquí `generar_respaldo_mysql` y `restaurar_bd_mysql`: sin el parche correrían
`mysqldump` o una restauración real.
"""
import logging
import os
from datetime import datetime, timedelta

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.core.files.storage import FileSystemStorage
from django.http import FileResponse, Http404
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST, require_safe

from .. import base_datos
from ..disco import formatear_mib
from ..eventos import registrar_evento
from ..models import Cliente, Cotizacion, Pedido, Producto, RegistroEvento
from ..utils import (generar_respaldo_mysql, restaurar_bd_mysql,
                     volcado_valido, TOPE_VOLCADO_BYTES, PREFIJO_EMERGENCIA,
                     clasificar_respaldos, listar_respaldos, momento_del_respaldo, momento_descargable,
                     RESPALDOS_RECIENTES, DIAS_DE_PROTECCION)
from .comun import es_superusuario

# Nombre fijo (D2 de la 07-01): la línea de producción sigue diciendo registrador=pedidos.views.
logger = logging.getLogger('pedidos.views')


# Restauración endurecida (04-04): textos fijos, sin detalles técnicos.
TEXTO_VOLCADO_INVALIDO = ('El archivo no es un respaldo válido de esta aplicación (o supera los 20 MB). '
                          'No se tocó la base.')
TEXTO_CONFIRMACION = 'Para restaurar, escribe RESTAURAR en el campo de confirmación. No se tocó la base.'


# ==========================================
# BASE DE DATOS - RESPALDOS & RESTAURACIONES
# ==========================================

# 06-04, bloque C. Hasta dónde se busca el evento que dice quién generó un respaldo (P9). Un evento más
# antiguo ya no cuenta: el archivo se muestra «Sin registro de origen».
DIAS_DE_EVENTOS_DE_RESPALDO = 400
ORIGEN_MANTENCION = 'Mantención diaria'
ORIGEN_MANUAL = 'Manual'
ORIGEN_SIN_REGISTRO = 'Sin registro de origen'
ORIGEN_EMERGENCIA = 'Previo a una restauración'
TEXTO_CAJON_1 = 'Cajón 1'
TEXTO_A_BORRAR = 'Se borraría en la próxima rotación'
TEXTO_FUERA_DE_LA_ROTACION = 'Fuera de la rotación'
TEXTO_EMERGENCIA = 'Fuera de los cajones: se conserva solo el último'


def _origenes_de_respaldos(nombres):
    """Origen de cada nombre de `nombres` según el evento `respaldo_generado`: una sola consulta.

    Sin usuario es la mantención diaria; con usuario, el botón (límites en la iteración 06-04, P9). El
    nombre se busca dentro del resumen del evento. Sin evento, el nombre no figura en el resultado.
    """
    if not nombres:
        return {}
    desde = timezone.now() - timedelta(days=DIAS_DE_EVENTOS_DE_RESPALDO)
    eventos = (RegistroEvento.objects.filter(tipo='respaldo_generado', momento__gte=desde)
               .order_by('-momento').values_list('resumen', 'usuario_id'))
    origenes = {}
    for resumen, usuario_id in eventos:
        for nombre in nombres:
            if nombre not in origenes and nombre in resumen:
                origenes[nombre] = ORIGEN_MANUAL if usuario_id else ORIGEN_MANTENCION
    return origenes


def _texto_de_rotacion(nombre, clasificacion, cortes_de):
    """«Cajón 1», «Protegido por el corte del …» y «Se borraría …», como los decide `clasificar_respaldos`."""
    partes = []
    if nombre in clasificacion.cajon_1:
        partes.append(TEXTO_CAJON_1)
    cortes = sorted(cortes_de.get(nombre, ()))
    if cortes:
        texto = f'Protegido por el corte del {cortes[-1]:%d-%m-%Y}'
        if len(cortes) > 1:
            resto = len(cortes) - 1
            texto += f' y {resto} corte{"s" if resto > 1 else ""} más'
        partes.append(texto)
    if not partes:
        partes.append(TEXTO_A_BORRAR if nombre in clasificacion.a_borrar else TEXTO_FUERA_DE_LA_ROTACION)
    return ' · '.join(partes)


def filas_de_respaldos(directorio, hoy):
    """Las filas de la lista de respaldos: fecha del nombre, tamaño, origen y lugar en la rotación (06-04, P8).

    Solo lee nombres y tamaños (`listar_respaldos`) y una vez los eventos; no abre ni escribe nada. Primero
    los respaldos reconocidos, del más reciente al más antiguo; después los `emergencia_`; al final lo que
    no es de respaldo. `emergencia_` no entra en la rotación (D5 de la 04-04 y de la 06-04).
    """
    archivos = listar_respaldos(directorio)
    clasificacion = clasificar_respaldos(archivos, hoy)
    cortes_de = {}
    for corte, protegido in clasificacion.por_corte.items():
        if protegido is not None:
            cortes_de.setdefault(protegido, []).append(corte)
    reconocidos = [nombre for nombre, _ in archivos if momento_del_respaldo(nombre) is not None]
    origenes = _origenes_de_respaldos(reconocidos)

    filas = []
    for nombre, tamano in archivos:
        if not nombre.endswith('.sql'):
            continue  # `.gitkeep` y lo que no es un volcado no se lista (como antes).
        momento = momento_del_respaldo(nombre)
        emergencia = momento is None and nombre.startswith(PREFIJO_EMERGENCIA) \
            and momento_descargable(nombre) is not None
        if emergencia:
            momento, grupo = momento_descargable(nombre), 1
            origen, rotacion = ORIGEN_EMERGENCIA, TEXTO_EMERGENCIA
        elif momento is not None:
            grupo = 0
            origen = origenes.get(nombre, ORIGEN_SIN_REGISTRO)
            rotacion = _texto_de_rotacion(nombre, clasificacion, cortes_de)
        else:
            grupo, origen, rotacion = 2, '—', TEXTO_FUERA_DE_LA_ROTACION
        filas.append({
            'nombre': nombre, 'momento': momento, 'grupo': grupo,
            'fecha_texto': f'{momento:%d-%m-%Y %H:%M}' if momento else '—',
            'tamano_texto': formatear_mib(tamano), 'origen': origen, 'rotacion': rotacion,
            # El color de la insignia; el texto de `rotacion` y el ícono dicen lo mismo (no solo color).
            'tono': 'borrar' if rotacion == TEXTO_A_BORRAR else
                    'conserva' if grupo == 0 else 'fuera',
            'descargable': momento is not None, 'emergencia': emergencia,
        })
    filas.sort(key=lambda fila: fila['nombre'])
    filas.sort(key=lambda fila: fila['momento'] or datetime.min, reverse=True)
    filas.sort(key=lambda fila: fila['grupo'])
    return filas


@login_required
@user_passes_test(es_superusuario)
def respaldar_bd(request):
    """
    Vista Dashboard: Muestra métricas y la lista de respaldos del servidor (06-04, bloque C).
    """
    # 1. Recopilar Métricas de la BD actual
    metricas = {
        'total_pedidos': Pedido.objects.count(),
        'total_clientes': Cliente.objects.count(),
        'total_cotizaciones': Cotizacion.objects.count(),
        'total_productos': Producto.objects.count(),
    }

    # 2. Listar la carpeta 'backups': por la fecha del nombre, con origen y lugar en la rotación.
    backup_dir = os.path.join(settings.BASE_DIR, 'backups')
    return render(request, 'pedidos/respaldar_bd.html', {
        'metricas': metricas,
        'backups': filas_de_respaldos(backup_dir, timezone.localdate()),
        'respaldos_recientes': RESPALDOS_RECIENTES,
        'dias_de_proteccion': DIAS_DE_PROTECCION,
    })


@login_required
@user_passes_test(es_superusuario)
@require_safe  # Solo GET y HEAD (lectura): descargar un respaldo que ya existe no escribe nada (D3, RDA-028).
def descargar_respaldo_bd(request, nombre):
    """Entrega un `respaldo_…` o un `emergencia_…` que ya está en `backups/` (06-04, P10 y D5).

    Los volcados traen datos personales (RDA-002), así que hay dos guardas y un solo 404 para todo fallo:
    (1) el nombre cumple el patrón ASCII estricto con fecha y hora reales; (2) ese nombre está entre los
    archivos regulares que devuelve `listar_respaldos`. La ruta se arma con el nombre **del listado**, nunca
    con el texto recibido. No escribe en la base ni en el disco; deja solo una línea INFO.
    """
    if momento_descargable(nombre) is None:
        raise Http404
    directorio = os.path.join(settings.BASE_DIR, 'backups')
    del_listado = next((existente for existente, _ in listar_respaldos(directorio) if existente == nombre), None)
    if del_listado is None:
        raise Http404
    try:
        archivo = open(os.path.join(directorio, del_listado), 'rb')
    except FileNotFoundError:
        raise Http404  # Desapareció entre el listado y la apertura: el mismo 404.
    logger.info('Descarga de respaldo: %s', del_listado, extra={'request': request})
    respuesta = FileResponse(archivo, as_attachment=True, filename=del_listado,
                             content_type='application/octet-stream')
    respuesta['Cache-Control'] = 'no-store'
    return respuesta


@login_required
@user_passes_test(es_superusuario)
@require_POST  # Solo POST con CSRF (04-01, AUD-02-006 y AUD-03-002); el más interno, después del permiso.
def generar_respaldo_bd(request):
    """
    Acción: Genera el .sql y fuerza la descarga.
    """
    try:
        ruta_archivo = generar_respaldo_mysql()
        registrar_evento('respaldo_generado', request.user, 'respaldo', None,
                         f'Respaldo {os.path.basename(ruta_archivo)} generado')
        archivo = open(ruta_archivo, 'rb')
        response = FileResponse(archivo)
        nombre_archivo = os.path.basename(ruta_archivo)
        response['Content-Disposition'] = f'attachment; filename="{nombre_archivo}"'
        return response
    except Exception:
        # El detalle técnico (salida de mysqldump, rutas) va solo a server.log.
        logger.exception('Error al generar el respaldo', extra={'request': request})
        messages.error(request, 'No se pudo generar el respaldo. El detalle quedó en el registro del servidor.')
        return redirect('respaldar_bd')


@login_required
@user_passes_test(es_superusuario)
def restaurar_bd(request):
    """
    Vista delicada:
    1. GET: Muestra el formulario de advertencia y carga.
    2. POST: Recibe el archivo, hace un respaldo de emergencia y restaura la BD.
    """
    if request.method == 'POST':
        # 1. Validar que se envió un archivo
        if 'archivo_sql' not in request.FILES:
            messages.error(request, "No se seleccionó ningún archivo.")
            return redirect('restaurar_bd')

        archivo = request.FILES['archivo_sql']

        # 2. Validar extensión, sin distinguir mayúsculas (04-04, punto 1)
        if not archivo.name.lower().endswith('.sql'):
            messages.error(request, "Error: El archivo debe tener extensión .sql")
            return redirect('restaurar_bd')

        # 3. Confirmación escrita, verificada por el servidor (04-04, D3). Mismo criterio que
        # ELIMINAR en eliminar_pedido (04-10): strip() y coincidencia exacta, con mayúsculas.
        if request.POST.get('confirmacion', '').strip() != 'RESTAURAR':
            messages.error(request, TEXTO_CONFIRMACION)
            return redirect('restaurar_bd')

        # 4. Tope de tamaño (D1), antes de guardar nada en el disco.
        if archivo.size > TOPE_VOLCADO_BYTES:
            messages.error(request, TEXTO_VOLCADO_INVALIDO)
            return redirect('restaurar_bd')

        respaldo_previo = None  # nombre del respaldo de emergencia, si llega a generarse
        ruta_absoluta = None
        try:
            # 5. Guardar el archivo temporalmente en 'backups/tmp/'
            # (Usamos FileSystemStorage para manejar la subida de forma segura)
            ruta_tmp = os.path.join(settings.BASE_DIR, 'backups', 'tmp')
            if not os.path.exists(ruta_tmp):
                os.makedirs(ruta_tmp)

            fs = FileSystemStorage(location=ruta_tmp)
            nombre_archivo = fs.save(archivo.name, archivo)
            ruta_absoluta = fs.path(nombre_archivo)

            # 6. Estructura del volcado (D2), antes del respaldo de emergencia.
            if not volcado_valido(ruta_absoluta):
                messages.error(request, TEXTO_VOLCADO_INVALIDO)
                return redirect('restaurar_bd')

            # ====================================================
            # EL AIRBAG: Respaldo de Emergencia Automático
            # ====================================================
            try:
                ruta_emergencia = generar_respaldo_mysql(prefijo='emergencia')  # Si esto falla, NO restauramos
                # Punto 2: un respaldo vacío o incompleto vale lo mismo que uno fallido.
                if not volcado_valido(ruta_emergencia):
                    os.remove(ruta_emergencia)  # inservible: no debe pasar por el último de emergencia
                    raise ValueError('El respaldo de emergencia no cumple la estructura de un volcado (D2)')
                respaldo_previo = os.path.basename(ruta_emergencia)
            except Exception:
                # Si no podemos hacer el respaldo de seguridad, ABORTAMOS la misión.
                # Es mejor no restaurar que restaurar sin red de seguridad.
                logger.exception('Error al crear el respaldo de seguridad previo a restaurar',
                                 extra={'request': request})
                messages.error(request, 'Operación cancelada: no se pudo crear el respaldo de seguridad '
                                        'previo, así que la base no se tocó.')
                return redirect('restaurar_bd')

            # ====================================================
            # LA RESTAURACIÓN: El momento de la verdad
            # ====================================================
            # D4: constancia en server.log antes, que sobrevive al reemplazo de la tabla de eventos.
            logger.info('Restauración iniciada: usuario=%s archivo=%s emergencia=%s',
                        request.user.username, archivo.name, respaldo_previo, extra={'request': request})
            try:
                restaurar_bd_mysql(ruta_absoluta)
            except Exception:
                logger.info('Restauración terminada: resultado=fallida', extra={'request': request})
                raise
            logger.info('Restauración terminada: resultado=correcta', extra={'request': request})
            # Después de restaurar: la restauración reemplaza la tabla de eventos. Si el volcado no
            # trae al usuario que restauró, el evento va con usuario nulo (D4).
            autor = request.user if User.objects.filter(pk=request.user.pk).exists() else None
            registrar_evento('restauracion_ejecutada', autor, 'base_de_datos', None,
                             'Base de datos restaurada desde un archivo .sql, con respaldo previo')

            # Si llegamos aquí, es porque salió bien
            messages.success(request, f"¡Éxito! La base de datos fue restaurada con el archivo: {archivo.name}. "
                                      f"Respaldo de seguridad previo: {respaldo_previo}.")

        except Exception:
            # El detalle técnico (salida de mysql, rutas) va solo a server.log.
            logger.exception('Error en la restauración de la base de datos', extra={'request': request})
            mensaje = ('La restauración falló. La base puede haber quedado restaurada en parte: '
                       'revisa el registro del servidor antes de seguir.')
            if respaldo_previo:
                # Solo el nombre del archivo: la carpeta del servidor no se menciona (03-04, decisión 9-A).
                mensaje += f' El respaldo de seguridad previo es {respaldo_previo}.'
            messages.error(request, mensaje)
        finally:
            # Punto 6: la subida se borra siempre, también si la restauración falla.
            if ruta_absoluta and os.path.exists(ruta_absoluta):
                try:
                    os.remove(ruta_absoluta)
                except OSError:
                    logger.warning('No se pudo borrar el archivo subido para restaurar', exc_info=True,
                                   extra={'request': request})

        return redirect('restaurar_bd')

    # Si es GET, solo mostramos el formulario
    return render(request, 'pedidos/restaurar_bd.html')


@login_required
@user_passes_test(es_superusuario)
def estadisticas_bd(request):
    """
    Estadísticas de la base de datos (06-04, bloque A): disco, último respaldo, última mantención,
    filas por tabla y crecimiento mensual. Solo lectura (regla 5): no escribe y no llama a la
    mantención diaria, que dispara el panel (06-02, RDA-026). Toda `HistorialBD` sale de una sola
    consulta; el disco, de una sola medición (`pedidos/base_datos.py`).
    """
    return render(request, 'pedidos/estadisticas_bd.html', base_datos.contexto_estadisticas())
