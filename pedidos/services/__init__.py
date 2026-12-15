"""Servicios: los casos de uso que escriben, por dominio (07-02, RDA-015).

No reexporta nada (D1 de la 07-02): las vistas importan el módulo (`from ..services import pagos`) y
un parche apunta al módulo donde se usa el nombre, por ejemplo `pedidos.services.cotizaciones.registrar_evento`.
Un servicio no recibe la petición; recibe datos ya listos y devuelve un resultado.
"""
