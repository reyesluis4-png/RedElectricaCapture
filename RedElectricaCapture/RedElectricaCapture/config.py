# -*- coding: utf-8 -*-
"""
config.py
Configuración global del plugin RedElectricaCapture.
Centraliza parámetros, constantes y valores por defecto del sistema.
"""

import os
from qgis.PyQt.QtCore import QSettings


class Config:
    """
    Clase de configuración global del plugin.

    Proporciona acceso centralizado a:
    - Parámetros de base de datos
    - Constantes eléctricas
    - Rutas de recursos
    - Opciones de visualización
    - Umbrales de alerta
    """

    # ============================================
    # INFORMACIÓN DEL PLUGIN
    # ============================================
    PLUGIN_NAME = "RedElectricaCapture"
    PLUGIN_VERSION = "1.0.0"
    PLUGIN_AUTHOR = "Tu Nombre"
    PLUGIN_EMAIL = "tu.email@ejemplo.com"

    # ============================================
    # RUTAS
    # ============================================
    @classmethod
    def plugin_dir(cls):
        """Retorna el directorio base del plugin."""
        return os.path.dirname(os.path.dirname(__file__))

    @classmethod
    def ui_dir(cls):
        """Directorio de archivos .ui de Qt Designer."""
        return os.path.join(cls.plugin_dir(), "ui")

    @classmethod
    def resources_dir(cls):
        """Directorio de recursos (iconos, estilos)."""
        return os.path.join(cls.plugin_dir(), "resources")

    @classmethod
    def icons_dir(cls):
        """Directorio de iconos."""
        return os.path.join(cls.resources_dir(), "icons")

    @classmethod
    def styles_dir(cls):
        """Directorio de estilos CSS/QSS."""
        return os.path.join(cls.resources_dir(), "styles")

    # ============================================
    # BASE DE DATOS - Valores por defecto
    # ============================================
    DB_DEFAULTS = {
        'host': 'localhost',
        'port': '5432',
        'database': 'red_electrica',
        'user': 'postgres',
        'password': '',
        'schema': 'public',
        'ssl': False,
    }

    # ============================================
    # CONSTANTES ELÉCTRICAS
    # ============================================
    # Frecuencia del sistema (Hz)
    FRECUENCIA = 60.0  # América / 50.0 Europa

    # Resistividad de materiales a 20°C (Ω·mm²/m)
    RESISTIVIDAD = {
        'cobre': 0.0172,
        'aluminio': 0.0282,
        'acero': 0.150,
    }

    # Coeficiente de temperatura (1/°C)
    ALPHA_TEMPERATURA = {
        'cobre': 0.00393,
        'aluminio': 0.00403,
        'acero': 0.00450,
    }

    # ============================================
    # UMBRALES DE ALERTA
    # ============================================
    # Caída de tensión máxima permitida (%)
    CAIDA_TENSION_MAXIMA = 5.0      # Alerta roja
    CAIDA_TENSION_ADVERTENCIA = 3.0  # Alerta amarilla

    # Carga máxima del conductor (%)
    CARGA_MAXIMA = 100.0            # Alerta roja
    CARGA_ADVERTENCIA = 80.0        # Alerta amarilla

    # Pérdidas máximas (%)
    PERDIDAS_MAXIMAS = 10.0
    PERDIDAS_ADVERTENCIA = 5.0

    # ============================================
    # NIVELES DE TENSIÓN PREDEFINIDOS
    # ============================================
    NIVELES_TENSION = [
        {'nombre': 'Baja Tensión', 'valor': 0.22, 'color': '#00AA00', 'tolerancia': 0.05},
        {'nombre': 'Media Tensión', 'valor': 13.2, 'color': '#FFAA00', 'tolerancia': 0.05},
        {'nombre': 'Alta Tensión', 'valor': 34.5, 'color': '#FF0000', 'tolerancia': 0.05},
        {'nombre': 'Extra Alta Tensión', 'valor': 110.0, 'color': '#AA00AA', 'tolerancia': 0.03},
    ]

    # ============================================
    # PARÁMETROS DE CÁLCULO
    # ============================================
    CALCULOS_DEFAULTS = {
        'temperatura_ambiente': 25.0,       # °C
        'temperatura_conductor': 75.0,      # °C
        'factor_simultaneidad': 0.8,
        'perdida_maxima': 5.0,             # %
        'caida_tension_maxima': 3.0,       # %
    }

    # ============================================
    # OPCIONES DE VISUALIZACIÓN
    # ============================================
    VISUALIZACION_DEFAULTS = {
        'precision_decimales': 2,
        'snap_tolerance': 5.0,            # metros
        'auto_guardar': True,
        'validar_geometria': True,
        'mostrar_etiquetas': True,
        'confirmar_eliminar': True,
    }

    # ============================================
    # CAPAS ESPERADAS EN QGIS
    # ============================================
    CAPAS_REQUERIDAS = {
        'nodos_red': {
            'nombre': 'Nodos de Red',
            'geometria': 'Point',
            'campos': ['id', 'codigo', 'nombre', 'tipo_nodo', 'nivel_tension', 'estado'],
        },
        'tramos': {
            'nombre': 'Tramos de Red',
            'geometria': 'LineString',
            'campos': ['id', 'codigo', 'nodo_inicio_id', 'nodo_fin_id', 'tipo_conductor', 'estado'],
        },
        'postes': {
            'nombre': 'Infraestructura Física',
            'geometria': 'Point',
            'campos': ['id', 'codigo', 'tipo_estructura', 'material', 'estado'],
        },
        'equipos': {
            'nombre': 'Equipos Eléctricos',
            'geometria': 'Point',
            'campos': ['id', 'codigo', 'tipo_equipo', 'capacidad', 'estado'],
        },
        'clientes': {
            'nombre': 'Clientes',
            'geometria': 'Point',
            'campos': ['id', 'codigo', 'nombres', 'tipo_cliente', 'estado_servicio'],
        },
    }

    # ============================================
    # MÉTODOS DE ACCESO A CONFIGURACIÓN
    # ============================================
    @classmethod
    def get_db_config(cls):
        """Retorna configuración de base de datos desde QSettings."""
        settings = QSettings()
        prefix = "red_electrica/db_"
        return {
            'host': settings.value(f"{prefix}host", cls.DB_DEFAULTS['host']),
            'port': settings.value(f"{prefix}port", cls.DB_DEFAULTS['port']),
            'database': settings.value(f"{prefix}name", cls.DB_DEFAULTS['database']),
            'user': settings.value(f"{prefix}user", cls.DB_DEFAULTS['user']),
            'password': settings.value(f"{prefix}password", cls.DB_DEFAULTS['password']),
            'schema': settings.value(f"{prefix}schema", cls.DB_DEFAULTS['schema']),
            'ssl': settings.value(f"{prefix}ssl", cls.DB_DEFAULTS['ssl']) in (True, "true", "True"),
        }

    @classmethod
    def set_db_config(cls, config):
        """Guarda configuración de base de datos en QSettings."""
        settings = QSettings()
        prefix = "red_electrica/db_"
        for key, value in config.items():
            settings.setValue(f"{prefix}{key}", value)
        settings.sync()

    @classmethod
    def get_calculos_config(cls):
        """Retorna configuración de cálculos eléctricos."""
        settings = QSettings()
        prefix = "red_electrica/"
        return {
            'temperatura_ambiente': float(settings.value(f"{prefix}temp_ambiente", cls.CALCULOS_DEFAULTS['temperatura_ambiente'])),
            'temperatura_conductor': float(settings.value(f"{prefix}temp_conductor", cls.CALCULOS_DEFAULTS['temperatura_conductor'])),
            'factor_simultaneidad': float(settings.value(f"{prefix}factor_simultaneidad", cls.CALCULOS_DEFAULTS['factor_simultaneidad'])),
            'perdida_maxima': float(settings.value(f"{prefix}perdida_maxima", cls.CALCULOS_DEFAULTS['perdida_maxima'])),
            'caida_tension_maxima': float(settings.value(f"{prefix}caida_tension_max", cls.CALCULOS_DEFAULTS['caida_tension_maxima'])),
        }

    @classmethod
    def get_visualizacion_config(cls):
        """Retorna configuración de visualización."""
        settings = QSettings()
        prefix = "red_electrica/"
        return {
            'precision_decimales': int(settings.value(f"{prefix}precision_decimales", cls.VISUALIZACION_DEFAULTS['precision_decimales'])),
            'snap_tolerance': float(settings.value(f"{prefix}snap_tolerance", cls.VISUALIZACION_DEFAULTS['snap_tolerance'])),
            'auto_guardar': settings.value(f"{prefix}auto_guardar", cls.VISUALIZACION_DEFAULTS['auto_guardar']) in (True, "true", "True"),
            'validar_geometria': settings.value(f"{prefix}validar_geometria", cls.VISUALIZACION_DEFAULTS['validar_geometria']) in (True, "true", "True"),
            'mostrar_etiquetas': settings.value(f"{prefix}mostrar_etiquetas", cls.VISUALIZACION_DEFAULTS['mostrar_etiquetas']) in (True, "true", "True"),
            'confirmar_eliminar': settings.value(f"{prefix}confirmar_eliminar", cls.VISUALIZACION_DEFAULTS['confirmar_eliminar']) in (True, "true", "True"),
        }

    @classmethod
    def get_nivel_tension_color(cls, valor_kv):
        """Retorna el color asociado a un nivel de tensión."""
        for nivel in cls.NIVELES_TENSION:
            if abs(nivel['valor'] - valor_kv) < 0.5:
                return nivel['color']
        return '#808080'  # Gris por defecto

    @classmethod
    def get_estado_color(cls, estado):
        """Retorna el color asociado a un estado operativo."""
        colores = {
            'operativo': '#00AA00',
            'activo': '#00AA00',
            'bueno': '#00AA00',
            'regular': '#FFAA00',
            'mantenimiento': '#FFAA00',
            'fuera_servicio': '#FF0000',
            'malo': '#FF0000',
            'critico': '#AA0000',
            'suspendido': '#AA0000',
            'cortado': '#AA0000',
            'dado_baja': '#808080',
            'retirado': '#808080',
            'proyectado': '#0088FF',
            'pendiente': '#0088FF',
            'reserva': '#888888',
        }
        return colores.get(estado.lower(), '#808080')
