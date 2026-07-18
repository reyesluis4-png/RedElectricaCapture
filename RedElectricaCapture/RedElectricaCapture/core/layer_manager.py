# -*- coding: utf-8 -*-
"""
core/layer_manager.py
Gestión de capas espaciales en QGIS para RedElectricaCapture.
"""

from qgis.core import (
    QgsProject, QgsVectorLayer, QgsField, QgsFeature,
    QgsCoordinateReferenceSystem, QgsWkbTypes, QgsSymbol,
    QgsSingleSymbolRenderer, QgsCategorizedSymbolRenderer,
    QgsRendererCategory, QgsMarkerSymbol, QgsLineSymbol,
    QgsFillSymbol, QgsPalLayerSettings, QgsVectorLayerSimpleLabeling
)
from qgis.PyQt.QtCore import QVariant
from qgis.PyQt.QtGui import QColor

from ..config import Config


class LayerManager:
    """
    Gestor de capas espaciales del plugin.

    Responsabilidades:
    - Crear/verificar capas requeridas
    - Aplicar estilos por defecto
    - Configurar etiquetas
    - Sincronizar con base de datos (PostGIS)
    """

    def __init__(self, iface):
        """
        Inicializa el gestor de capas.

        Args:
            iface: Interfaz de QGIS (QgisInterface)
        """
        self.iface = iface
        self.project = QgsProject.instance()
        self._capas = {}

    # ============================================================
    # GESTIÓN DE CAPAS
    # ============================================================

    def get_capa(self, nombre_capa):
        """
        Retorna una capa por su nombre lógico.

        Args:
            nombre_capa: Clave de Config.CAPAS_REQUERIDAS

        Returns:
            QgsVectorLayer o None
        """
        if nombre_capa in self._capas and self._capas[nombre_capa].isValid():
            return self._capas[nombre_capa]

        # Buscar en el proyecto
        config = Config.CAPAS_REQUERIDAS.get(nombre_capa)
        if not config:
            return None

        # Buscar por nombre
        layers = self.project.mapLayersByName(config['nombre'])
        if layers:
            self._capas[nombre_capa] = layers[0]
            return layers[0]

        return None

    def crear_capa_memoria(self, nombre_capa, campos, geometria='Point', crs='EPSG:4326'):
        """
        Crea una capa en memoria.

        Args:
            nombre_capa: Nombre de la capa
            campos: Lista de tuplas (nombre, tipo_qvariant)
            geometria: 'Point', 'LineString', 'Polygon'
            crs: Sistema de coordenadas

        Returns:
            QgsVectorLayer
        """
        tipo_geom = {
            'Point': 'Point',
            'LineString': 'LineString',
            'Polygon': 'Polygon',
        }.get(geometria, 'Point')

        uri = f"{tipo_geom}?crs={crs}&field=id:integer"
        layer = QgsVectorLayer(uri, nombre_capa, "memory")

        if not layer.isValid():
            raise RuntimeError(f"No se pudo crear la capa {nombre_capa}")

        # Agregar campos
        provider = layer.dataProvider()
        atributos = []
        for nombre_campo, tipo in campos:
            atributos.append(QgsField(nombre_campo, tipo))

        provider.addAttributes(atributos)
        layer.updateFields()

        self.project.addMapLayer(layer)
        self._capas[nombre_capa] = layer

        return layer

    def cargar_capa_postgis(self, nombre_capa, tabla, esquema='public',
                            geometria='geom', filtro=None):
        """
        Carga una capa desde PostgreSQL/PostGIS.

        Args:
            nombre_capa: Nombre para mostrar en QGIS
            tabla: Nombre de la tabla
            esquema: Esquema de la base de datos
            geometria: Nombre de la columna geométrica
            filtro: Filtro SQL opcional
        """
        from ..config import Config
        db_config = Config.get_db_config()

        uri = (
            f"dbname='{db_config['database']}' "
            f"host={db_config['host']} "
            f"port={db_config['port']} "
            f"user='{db_config['user']}' "
            f"password='{db_config['password']}' "
            f"sslmode={'require' if db_config['ssl'] else 'prefer'} "
            f"key='id' "
            f"srid=4326 "
            f"type=POINT "
            f'table="{esquema}"."{tabla}"({geometria})'
        )

        if filtro:
            uri += f" sql={filtro}"

        layer = QgsVectorLayer(uri, nombre_capa, "postgres")

        if layer.isValid():
            self.project.addMapLayer(layer)
            self._capas[nombre_capa] = layer
            return layer
        else:
            raise RuntimeError(f"No se pudo cargar la capa {nombre_capa} desde PostGIS")

    # ============================================================
    # ESTILOS
    # ============================================================

    def aplicar_estilo_nodos(self, layer):
        """Aplica estilo categorizado por nivel de tensión."""
        if not layer or not layer.isValid():
            return

        categorias = []
        for nivel in Config.NIVELES_TENSION:
            symbol = QgsMarkerSymbol.createSimple({
                'name': 'circle',
                'color': nivel['color'],
                'size': '6',
                'outline_color': '#000000',
                'outline_width': '0.5'
            })
            categoria = QgsRendererCategory(
                nivel['valor'],
                symbol,
                nivel['nombre']
            )
            categorias.append(categoria)

        renderer = QgsCategorizedSymbolRenderer('nivel_tension', categorias)
        layer.setRenderer(renderer)
        layer.triggerRepaint()

    def aplicar_estilo_tramos(self, layer):
        """Aplica estilo de líneas con grosor según calibre."""
        if not layer or not layer.isValid():
            return

        symbol = QgsLineSymbol.createSimple({
            'color': '#333333',
            'width': '1.5',
            'line_style': 'solid'
        })
        renderer = QgsSingleSymbolRenderer(symbol)
        layer.setRenderer(renderer)
        layer.triggerRepaint()

    def aplicar_estilo_estado(self, layer, campo_estado='estado'):
        """Aplica estilo categorizado por estado operativo."""
        if not layer or not layer.isValid():
            return

        estados = {
            'operativo': '#00AA00',
            'activo': '#00AA00',
            'bueno': '#00AA00',
            'regular': '#FFAA00',
            'mantenimiento': '#FFAA00',
            'fuera_servicio': '#FF0000',
            'malo': '#FF0000',
            'critico': '#AA0000',
            'dado_baja': '#808080',
        }

        categorias = []
        for estado, color in estados.items():
            symbol = QgsMarkerSymbol.createSimple({
                'name': 'circle',
                'color': color,
                'size': '5'
            })
            categoria = QgsRendererCategory(estado, symbol, estado.title())
            categorias.append(categoria)

        renderer = QgsCategorizedSymbolRenderer(campo_estado, categorias)
        layer.setRenderer(renderer)
        layer.triggerRepaint()

    # ============================================================
    # ETIQUETAS
    # ============================================================

    def configurar_etiquetas(self, layer, campo, tamano=8, negrita=False):
        """Configura etiquetas para una capa."""
        if not layer or not layer.isValid():
            return

        settings = QgsPalLayerSettings()
        settings.enabled = True
        settings.fieldName = campo
        settings.isExpression = False
        settings.placement = QgsPalLayerSettings.OverPoint

        text_format = settings.format()
        text_format.setSize(tamano)
        text_format.setColor(QColor('#000000'))
        if negrita:
            text_format.setNamedStyle('Bold')
        settings.setFormat(text_format)

        labeling = QgsVectorLayerSimpleLabeling(settings)
        layer.setLabeling(labeling)
        layer.setLabelsEnabled(True)
        layer.triggerRepaint()

    # ============================================================
    # UTILIDADES
    # ============================================================

    def refrescar_todas(self):
        """Refresca todas las capas gestionadas."""
        for layer in self._capas.values():
            if layer and layer.isValid():
                layer.triggerRepaint()

    def zoom_a_capa(self, nombre_capa):
        """Hace zoom a la extensión de una capa."""
        layer = self.get_capa(nombre_capa)
        if layer and layer.isValid():
            self.iface.mapCanvas().setExtent(layer.extent())
            self.iface.mapCanvas().refresh()

    def seleccionar_feature(self, nombre_capa, feature_id):
        """Selecciona una feature específica en una capa."""
        layer = self.get_capa(nombre_capa)
        if layer and layer.isValid():
            layer.selectByIds([feature_id])
            self.zoom_a_capa(nombre_capa)
