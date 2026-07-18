# -*- coding: utf-8 -*-
"""
plugin.py
Clase principal del plugin RedElectricaCapture para QGIS.

Este archivo es el punto de entrada del plugin. QGIS carga esta clase
mediante la función classFactory() definida en __init__.py.

Funcionalidades principales:
- Barra de herramientas con botones de captura
- Menú desplegable en la barra de plugins
- Gestión de capas espaciales
- Conexión a base de datos PostgreSQL/PostGIS
- Coordinación entre diálogos y el canvas de QGIS
"""

import os
from qgis.PyQt.QtCore import Qt, QSettings, QTranslator, QCoreApplication
from qgis.PyQt.QtWidgets import QAction, QMessageBox, QToolBar, QMenu, QDialog
from qgis.PyQt.QtGui import QIcon
from qgis.core import (
    QgsProject, QgsVectorLayer, QgsWkbTypes,
    QgsCoordinateReferenceSystem, QgsApplication
)

from .config import Config
from .database.connection import DatabaseConnection
from .dialogs import (
    DlgNodoRed, DlgPoste, DlgTramo, DlgEquipo,
    DlgCliente, DlgReportes, DlgConfiguracion
)
from .core.layer_manager import LayerManager
from .core.electric_calcs import ElectricCalculations


class RedElectricaCapturePlugin:
    """
    Clase principal del plugin RedElectricaCapture.

    Attributes:
        iface: Referencia a QgisInterface (proporcionada por QGIS).
        db: Instancia singleton de conexión a base de datos.
        layer_manager: Gestor de capas espaciales.
        toolbar: Barra de herramientas del plugin.
        actions: Diccionario de acciones QAction.
        menu: Menú principal del plugin.
        translator: Traductor para internacionalización.
    """

    def __init__(self, iface):
        """
        Constructor del plugin.

        Args:
            iface: Interfaz de QGIS (QgisInterface).
        """
        self.iface = iface
        self.plugin_dir = os.path.dirname(__file__)

        # Internacionalización
        locale = QSettings().value('locale/userLocale')[0:2]
        locale_path = os.path.join(self.plugin_dir, 'i18n', f'RedElectricaCapture_{locale}.qm')
        if os.path.exists(locale_path):
            self.translator = QTranslator()
            self.translator.load(locale_path)
            QCoreApplication.installTranslator(self.translator)

        # Referencias a componentes
        self.db = None
        self.layer_manager = None
        self.toolbar = None
        self.menu = None
        self.actions = {}

        # Estado del plugin
        self._capturando = False
        self._modo_captura = None  # 'nodo', 'poste', 'tramo', etc.

    # ============================================================
    # MÉTODOS DE INICIALIZACIÓN Y CIERRE (requeridos por QGIS)
    # ============================================================

    def initGui(self):
        """
        Inicializa la interfaz gráfica del plugin.
        Llamado automáticamente por QGIS al cargar el plugin.
        """
        # Crear barra de herramientas
        self.toolbar = self.iface.addToolBar("RedElectricaCapture")
        self.toolbar.setObjectName("RedElectricaCaptureToolbar")

        # Crear menú
        self.menu = QMenu("RedElectricaCapture", self.iface.mainWindow())
        self.menu.setIcon(self._get_icon("icon.png"))

        # Agregar acciones
        self._crear_acciones()
        self._agregar_acciones_a_toolbar()
        self._agregar_acciones_a_menu()

        # Agregar menú a la barra de menús de QGIS
        self.iface.pluginMenu().addMenu(self.menu)

        # Inicializar gestor de capas
        self.layer_manager = LayerManager(self.iface)

        # Intentar conectar a la base de datos
        self._conectar_base_datos()

    def unload(self):
        """
        Descarga el plugin y libera recursos.
        Llamado automáticamente por QGIS al desactivar el plugin.
        """
        # Remover acciones del menú
        for action in self.actions.values():
            self.iface.removePluginMenu("RedElectricaCapture", action)
            self.iface.removeToolBarIcon(action)

        # Remover barra de herramientas
        if self.toolbar:
            del self.toolbar

        # Cerrar conexión a base de datos
        if self.db:
            self.db.close()
            self.db = None

    # ============================================================
    # CREACIÓN DE ACCIONES
    # ============================================================

    def _crear_acciones(self):
        """Crea todas las acciones (botones) del plugin."""

        # Acción: Capturar Nodo
        self.actions['nodo'] = QAction(
            self._get_icon("nodo.png"),
            "Capturar Nodo de Red",
            self.iface.mainWindow()
        )
        self.actions['nodo'].setWhatsThis("Captura un nuevo nodo en la red eléctrica")
        self.actions['nodo'].setStatusTip("Haga clic en el mapa para capturar un nodo")
        self.actions['nodo'].triggered.connect(self._capturar_nodo)

        # Acción: Capturar Poste
        self.actions['poste'] = QAction(
            self._get_icon("poste.png"),
            "Capturar Infraestructura",
            self.iface.mainWindow()
        )
        self.actions['poste'].setStatusTip("Captura poste o estructura de soporte")
        self.actions['poste'].triggered.connect(self._capturar_poste)

        # Acción: Capturar Tramo
        self.actions['tramo'] = QAction(
            self._get_icon("tramo.png"),
            "Capturar Tramo",
            self.iface.mainWindow()
        )
        self.actions['tramo'].setStatusTip("Dibuje un tramo entre dos nodos")
        self.actions['tramo'].triggered.connect(self._capturar_tramo)

        # Acción: Capturar Equipo
        self.actions['equipo'] = QAction(
            self._get_icon("equipo.png"),
            "Capturar Equipo",
            self.iface.mainWindow()
        )
        self.actions['equipo'].setStatusTip("Registra un equipo eléctrico")
        self.actions['equipo'].triggered.connect(self._capturar_equipo)

        # Acción: Capturar Cliente
        self.actions['cliente'] = QAction(
            self._get_icon("cliente.png"),
            "Capturar Cliente",
            self.iface.mainWindow()
        )
        self.actions['cliente'].setStatusTip("Registra un nuevo cliente")
        self.actions['cliente'].triggered.connect(self._capturar_cliente)

        # Separador
        self.actions['sep1'] = None

        # Acción: Reportes
        self.actions['reportes'] = QAction(
            self._get_icon("reporte.png"),
            "Reportes y Análisis",
            self.iface.mainWindow()
        )
        self.actions['reportes'].setStatusTip("Genera reportes y análisis de la red")
        self.actions['reportes'].triggered.connect(self._abrir_reportes)

        # Acción: Configuración
        self.actions['configuracion'] = QAction(
            self._get_icon("config.png"),
            "Configuración",
            self.iface.mainWindow()
        )
        self.actions['configuracion'].setStatusTip("Configura el plugin y la conexión a BD")
        self.actions['configuracion'].triggered.connect(self._abrir_configuracion)

        # Acción: Ayuda
        self.actions['ayuda'] = QAction(
            self._get_icon("ayuda.png"),
            "Ayuda",
            self.iface.mainWindow()
        )
        self.actions['ayuda'].setStatusTip("Muestra la ayuda del plugin")
        self.actions['ayuda'].triggered.connect(self._mostrar_ayuda)

    def _agregar_acciones_a_toolbar(self):
        """Agrega las acciones a la barra de herramientas."""
        orden = ['nodo', 'poste', 'tramo', 'equipo', 'cliente', 'sep1', 'reportes', 'configuracion']
        for key in orden:
            if key == 'sep1':
                self.toolbar.addSeparator()
            elif key in self.actions:
                self.toolbar.addAction(self.actions[key])

    def _agregar_acciones_a_menu(self):
        """Agrega las acciones al menú desplegable."""
        # Menú de captura
        menu_captura = self.menu.addMenu("Captura")
        for key in ['nodo', 'poste', 'tramo', 'equipo', 'cliente']:
            if key in self.actions:
                menu_captura.addAction(self.actions[key])

        self.menu.addSeparator()

        # Acciones directas
        for key in ['reportes', 'configuracion']:
            if key in self.actions:
                self.menu.addAction(self.actions[key])

        self.menu.addSeparator()
        self.menu.addAction(self.actions['ayuda'])

    # ============================================================
    # MÉTODOS AUXILIARES
    # ============================================================

    def _get_icon(self, filename):
        """Retorna un QIcon desde el directorio de iconos."""
        path = os.path.join(Config.icons_dir(), filename)
        if os.path.exists(path):
            return QIcon(path)
        # Icono por defecto si no existe
        return QIcon()

    def _conectar_base_datos(self):
        """Intenta establecer conexión a la base de datos."""
        try:
            config = Config.get_db_config()
            self.db = DatabaseConnection(**config)
            if self.db.test_connection():
                self.iface.messageBar().pushMessage(
                    "RedElectricaCapture",
                    "Conectado a la base de datos correctamente",
                    level=0,  # Info
                    duration=3
                )
            else:
                self.iface.messageBar().pushMessage(
                    "RedElectricaCapture",
                    "No se pudo conectar a la base de datos. Revise la configuración.",
                    level=1,  # Warning
                    duration=5
                )
        except Exception as e:
            self.iface.messageBar().pushMessage(
                "RedElectricaCapture",
                f"Error de conexión: {str(e)}",
                level=2,  # Critical
                duration=5
            )

    def _get_cordenadas_click(self):
        """
        Activa la herramienta de captura de punto en el canvas.
        Retorna las coordenadas donde el usuario hace clic.

        Returns:
            tuple: (x, y) en el CRS del proyecto, o None si se cancela.
        """
        # Aquí se implementaría una herramienta de mapa personalizada
        # que capture el evento de clic y retorne las coordenadas
        # Por ahora retorna el centro del canvas como placeholder
        canvas = self.iface.mapCanvas()
        center = canvas.center()
        return (center.x(), center.y())

    def _get_nodo_seleccionado(self):
        """
        Retorna el ID del nodo seleccionado en la capa activa.

        Returns:
            int: ID del nodo, o None si no hay selección.
        """
        layer = self.iface.activeLayer()
        if not layer or not isinstance(layer, QgsVectorLayer):
            return None

        selected = layer.selectedFeatures()
        if selected:
            return selected[0].id()
        return None

    # ============================================================
    # HANDLERS DE ACCIONES
    # ============================================================

    def _capturar_nodo(self):
        """Abre el diálogo para capturar un nuevo nodo de red."""
        coordenadas = self._get_cordenadas_click()
        capa = self.layer_manager.get_capa('nodos_red')

        dialogo = DlgNodoRed(
            parent=self.iface.mainWindow(),
            db_connection=self.db,
            nodo_id=None,
            coordenadas=coordenadas,
            capa_activa=capa
        )

        if dialogo.exec_() == QDialog.Accepted:
            nodo_id = dialogo.get_nodo_id()
            self.iface.messageBar().pushMessage(
                "Éxito",
                f"Nodo #{nodo_id} guardado correctamente",
                level=0,
                duration=3
            )
            # Refrescar capa
            if capa:
                capa.triggerRepaint()

    def _capturar_poste(self):
        """Abre el diálogo para capturar infraestructura física."""
        coordenadas = self._get_cordenadas_click()
        capa = self.layer_manager.get_capa('postes')

        dialogo = DlgPoste(
            parent=self.iface.mainWindow(),
            db_connection=self.db,
            poste_id=None,
            coordenadas=coordenadas,
            capa_activa=capa
        )

        if dialogo.exec_() == QDialog.Accepted:
            poste_id = dialogo.get_poste_id()
            self.iface.messageBar().pushMessage(
                "Éxito",
                f"Infraestructura #{poste_id} guardada correctamente",
                level=0,
                duration=3
            )

    def _capturar_tramo(self):
        """Abre el diálogo para capturar un tramo de red."""
        # Solicitar nodos de inicio y fin
        nodo_inicio = self._get_nodo_seleccionado()

        dialogo = DlgTramo(
            parent=self.iface.mainWindow(),
            db_connection=self.db,
            tramo_id=None,
            nodo_inicio=nodo_inicio,
            nodo_fin=None,
            capa_activa=self.layer_manager.get_capa('tramos')
        )

        if dialogo.exec_() == QDialog.Accepted:
            tramo_id = dialogo.get_tramo_id()
            calculos = dialogo.get_calculos()

            msg = f"Tramo #{tramo_id} guardado. "
            if calculos.get('caida_tension_pct', 0) > Config.CAIDA_TENSION_MAXIMA:
                msg += "⚠️ Caída de tensión CRÍTICA."
                level = 2  # Critical
            elif calculos.get('caida_tension_pct', 0) > Config.CAIDA_TENSION_ADVERTENCIA:
                msg += "⚠️ Caída de tensión elevada."
                level = 1  # Warning
            else:
                msg += "✓ Parámetros eléctricos dentro de límites."
                level = 0  # Info

            self.iface.messageBar().pushMessage("RedElectricaCapture", msg, level=level, duration=5)

    def _capturar_equipo(self):
        """Abre el diálogo para capturar un equipo eléctrico."""
        nodo_id = self._get_nodo_seleccionado()

        dialogo = DlgEquipo(
            parent=self.iface.mainWindow(),
            db_connection=self.db,
            nodo_id=nodo_id,
            equipo_id=None
        )

        if dialogo.exec_() == QDialog.Accepted:
            equipo_id = dialogo.get_equipo_id()
            self.iface.messageBar().pushMessage(
                "Éxito",
                f"Equipo #{equipo_id} guardado correctamente",
                level=0,
                duration=3
            )

    def _capturar_cliente(self):
        """Abre el diálogo para capturar un cliente."""
        nodo_id = self._get_nodo_seleccionado()

        dialogo = DlgCliente(
            parent=self.iface.mainWindow(),
            db_connection=self.db,
            nodo_id=nodo_id,
            cliente_id=None
        )

        if dialogo.exec_() == QDialog.Accepted:
            cliente_id = dialogo.get_cliente_id()
            self.iface.messageBar().pushMessage(
                "Éxito",
                f"Cliente #{cliente_id} guardado correctamente",
                level=0,
                duration=3
            )

    def _abrir_reportes(self):
        """Abre el diálogo de reportes y análisis."""
        dialogo = DlgReportes(
            parent=self.iface.mainWindow(),
            db_connection=self.db
        )
        dialogo.exec_()

    def _abrir_configuracion(self):
        """Abre el diálogo de configuración del sistema."""
        dialogo = DlgConfiguracion(
            parent=self.iface.mainWindow(),
            db_connection=self.db
        )

        # Si se guardó la configuración, reconectar BD si cambió
        dialogo.configuracion_guardada.connect(self._reconectar_si_necesario)
        dialogo.exec_()

    def _reconectar_si_necesario(self):
        """Reconecta a la base de datos si la configuración cambió."""
        if self.db:
            self.db.close()
        self._conectar_base_datos()

    def _mostrar_ayuda(self):
        """Muestra la ayuda del plugin."""
        QMessageBox.information(
            self.iface.mainWindow(),
            "Ayuda - RedElectricaCapture",
            """<h2>RedElectricaCapture v1.0.0</h2>
            <p>Plugin para captura y gestión de redes eléctricas de distribución.</p>

            <h3>Funcionalidades principales:</h3>
            <ul>
                <li><b>Capturar Nodo:</b> Registra puntos de interconexión de la red</li>
                <li><b>Capturar Infraestructura:</b> Postes, torres y estructuras de soporte</li>
                <li><b>Capturar Tramo:</b> Líneas conductoras con cálculos eléctricos automáticos</li>
                <li><b>Capturar Equipo:</b> Transformadores, interruptores, medidores, etc.</li>
                <li><b>Capturar Cliente:</b> Usuarios conectados a la red</li>
                <li><b>Reportes:</b> Análisis y generación de informes</li>
                <li><b>Configuración:</b> Base de datos, cálculos y preferencias</li>
            </ul>

            <h3>Atajos de teclado:</h3>
            <ul>
                <li>Ctrl+N: Nuevo nodo</li>
                <li>Ctrl+T: Nuevo tramo</li>
                <li>Ctrl+R: Abrir reportes</li>
            </ul>

            <p>Para más información visite la documentación del proyecto.</p>
            """
        )

    # ============================================================
    # MÉTODOS PÚBLICOS (API del plugin)
    # ============================================================

    def get_database(self):
        """Retorna la instancia de conexión a base de datos."""
        return self.db

    def get_layer_manager(self):
        """Retorna el gestor de capas."""
        return self.layer_manager

    def refrescar_capas(self):
        """Refresca todas las capas del proyecto relacionadas con el plugin."""
        if self.layer_manager:
            self.layer_manager.refrescar_todas()
