# -*- coding: utf-8 -*-
"""
RedElectricaCapture
Plugin QGIS para captura y gestión de redes eléctricas de distribución.
"""

def classFactory(iface):
    """Carga la clase principal del plugin."""
    from .plugin import RedElectricaCapturePlugin
    return RedElectricaCapturePlugin(iface)
