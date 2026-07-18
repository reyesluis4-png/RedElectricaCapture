# -*- coding: utf-8 -*-
"""
dlg_configuracion.py
Diálogo de configuración global del sistema.
Ajustado a los nombres de widgets del archivo dlg_configuracion.ui
"""

import os
from qgis.PyQt import uic
from qgis.PyQt.QtWidgets import QDialog, QMessageBox
from qgis.PyQt.QtCore import pyqtSignal, QSettings

FORM_CLASS, _ = uic.loadUiType(os.path.join(
    os.path.dirname(__file__), '..', 'ui', 'dlg_configuracion.ui'))


class DlgConfiguracion(QDialog, FORM_CLASS):
    """
    Diálogo de configuración del sistema.
    """

    configuracion_guardada = pyqtSignal()

    def __init__(self, parent=None, db_connection=None):
        super(DlgConfiguracion, self).__init__(parent)
        self.setupUi(self)

        self.db = db_connection
        self.settings = QSettings()
        self._config_modificada = False

        self._configurar_ui()
        self._cargar_configuracion()
        self._conectar_eventos()

        self.setWindowTitle("Configuración del Sistema de Captura")
        self.resize(700, 550)

    def _configurar_ui(self):
        """Configura elementos visuales iniciales."""
        self.spn_puerto.setRange(1, 65535)
        self.spn_puerto.setValue(5432)

        self.spn_factor_ajuste.setRange(1.0, 2.0)
        self.spn_factor_ajuste.setSingleStep(0.01)
        self.spn_factor_ajuste.setValue(1.03)

        self.spn_temp_conductor.setRange(20, 120)
        self.spn_temp_conductor.setValue(75)

        self.spn_limite_caida.setRange(1.0, 20.0)
        self.spn_limite_caida.setSingleStep(0.5)
        self.spn_limite_caida.setValue(5.0)

        self.spn_limite_desbalance.setRange(1.0, 50.0)
        self.spn_limite_desbalance.setSingleStep(1.0)
        self.spn_limite_desbalance.setValue(15.0)

    def _conectar_eventos(self):
        """Conecta señales y slots."""
        self.buttonBox.accepted.connect(self._guardar)
        self.buttonBox.rejected.connect(self.reject)

        self.btn_test_conexion.clicked.connect(self._probar_conexion)
        self.btn_editar_fases.clicked.connect(self._editar_fases)
        self.btn_editar_conductores.clicked.connect(self._editar_conductores)
        self.btn_editar_equipos.clicked.connect(self._editar_equipos)

        # Marcar como modificado al cambiar cualquier campo
        for widget in [self.txt_host, self.txt_bd, self.txt_usuario, self.txt_password,
                       self.spn_puerto, self.spn_factor_ajuste, self.spn_temp_conductor,
                       self.spn_limite_caida, self.spn_limite_desbalance]:
            if hasattr(widget, 'textChanged'):
                widget.textChanged.connect(self._marcar_modificado)
            elif hasattr(widget, 'valueChanged'):
                widget.valueChanged.connect(self._marcar_modificado)

    def _marcar_modificado(self):
        self._config_modificada = True

    def _cargar_configuracion(self):
        """Carga la configuración guardada desde QSettings."""
        prefix = "red_electrica/"

        # Tab: Base de Datos
        self.txt_host.setText(self.settings.value(f"{prefix}db_host", "localhost"))
        self.spn_puerto.setValue(int(self.settings.value(f"{prefix}db_port", 5432)))
        self.txt_bd.setText(self.settings.value(f"{prefix}db_name", "red_electrica"))
        self.txt_usuario.setText(self.settings.value(f"{prefix}db_user", ""))
        self.txt_password.setText(self.settings.value(f"{prefix}db_password", ""))

        # Tab: Parámetros Eléctricos
        self.spn_factor_ajuste.setValue(float(self.settings.value(f"{prefix}factor_ajuste", 1.03)))
        self.spn_temp_conductor.setValue(int(self.settings.value(f"{prefix}temp_conductor", 75)))
        self.spn_limite_caida.setValue(float(self.settings.value(f"{prefix}limite_caida", 5.0)))
        self.spn_limite_desbalance.setValue(float(self.settings.value(f"{prefix}limite_desbalance", 15.0)))

        self._config_modificada = False

    def _guardar(self):
        """Guarda toda la configuración."""
        try:
            self._aplicar_configuracion()
            self.configuracion_guardada.emit()
            QMessageBox.information(self, "Éxito", "Configuración guardada correctamente.")
            self._config_modificada = False
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al guardar la configuración:\n{str(e)}")

    def _aplicar_configuracion(self):
        """Aplica y persiste la configuración actual."""
        prefix = "red_electrica/"

        # Tab: Base de Datos
        self.settings.setValue(f"{prefix}db_host", self.txt_host.text())
        self.settings.setValue(f"{prefix}db_port", self.spn_puerto.value())
        self.settings.setValue(f"{prefix}db_name", self.txt_bd.text())
        self.settings.setValue(f"{prefix}db_user", self.txt_usuario.text())
        self.settings.setValue(f"{prefix}db_password", self.txt_password.text())

        # Tab: Parámetros Eléctricos
        self.settings.setValue(f"{prefix}factor_ajuste", self.spn_factor_ajuste.value())
        self.settings.setValue(f"{prefix}temp_conductor", self.spn_temp_conductor.value())
        self.settings.setValue(f"{prefix}limite_caida", self.spn_limite_caida.value())
        self.settings.setValue(f"{prefix}limite_desbalance", self.spn_limite_desbalance.value())

        self.settings.sync()

    def _probar_conexion(self):
        """Prueba la conexión a la base de datos."""
        from ..database.connection import DatabaseConnection

        try:
            temp_db = DatabaseConnection(
                host=self.txt_host.text(),
                port=str(self.spn_puerto.value()),
                database=self.txt_bd.text(),
                user=self.txt_usuario.text(),
                password=self.txt_password.text()
            )

            if temp_db.test_connection():
                QMessageBox.information(self, "Éxito", "Conexión exitosa a la base de datos.")
            else:
                QMessageBox.warning(self, "Error", "No se pudo conectar a la base de datos.")

        except Exception as e:
            QMessageBox.critical(self, "Error de conexión", f"Error:\n{str(e)}")

    def _editar_fases(self):
        """Abre editor de catálogo de fases."""
        QMessageBox.information(self, "Catálogo de Fases", "Editor de fases en desarrollo.")

    def _editar_conductores(self):
        """Abre editor de catálogo de conductores."""
        QMessageBox.information(self, "Catálogo de Conductores", "Editor de conductores en desarrollo.")

    def _editar_equipos(self):
        """Abre editor de catálogo de equipos."""
        QMessageBox.information(self, "Catálogo de Equipos", "Editor de equipos en desarrollo.")

    def get_db_config(self):
        """Retorna la configuración de base de datos como diccionario."""
        return {
            'host': self.txt_host.text(),
            'port': str(self.spn_puerto.value()),
            'database': self.txt_bd.text(),
            'user': self.txt_usuario.text(),
            'password': self.txt_password.text(),
        }

    def get_parametros_electricos(self):
        """Retorna los parámetros eléctricos configurados."""
        return {
            'factor_ajuste': self.spn_factor_ajuste.value(),
            'temperatura_conductor': self.spn_temp_conductor.value(),
            'limite_caida_tension': self.spn_limite_caida.value(),
            'limite_desbalance': self.spn_limite_desbalance.value(),
        }
