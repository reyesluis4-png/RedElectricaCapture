# -*- coding: utf-8 -*-
"""
dlg_poste.py
Diálogo para infraestructura física (postes).
Ajustado a los nombres de widgets del archivo dlg_poste.ui
"""

import os
from qgis.PyQt import uic
from qgis.PyQt.QtWidgets import QDialog, QMessageBox, QFileDialog
from qgis.PyQt.QtCore import pyqtSignal, QDate
from qgis.core import QgsProject, QgsVectorLayer

FORM_CLASS, _ = uic.loadUiType(os.path.join(
    os.path.dirname(__file__), '..', 'ui', 'dlg_poste.ui'))


class DlgPoste(QDialog, FORM_CLASS):
    """
    Diálogo para captura de infraestructura física (postes).
    """

    poste_guardado = pyqtSignal(int)
    poste_eliminado = pyqtSignal(int)

    def __init__(self, parent=None, db_connection=None, poste_id=None,
                 coordenadas=None, capa_activa=None):
        super(DlgPoste, self).__init__(parent)
        self.setupUi(self)

        self.db = db_connection
        self.poste_id = poste_id
        self.coordenadas = coordenadas
        self.capa_activa = capa_activa
        self._modo_edicion = poste_id is not None

        self._configurar_ui()
        self._conectar_eventos()

        if self._modo_edicion:
            self._cargar_datos_poste()
            self.setWindowTitle(f"Editar Poste #{poste_id}")
        else:
            self.setWindowTitle("Nuevo Poste")

    def _configurar_ui(self):
        """Configura elementos visuales iniciales."""
        self.spn_altura_poste.setRange(3.0, 30.0)
        self.spn_diametro_sup.setRange(10, 50)
        self.spn_diametro_inf.setRange(15, 60)

    def _conectar_eventos(self):
        """Conecta señales y slots."""
        self.buttonBox.accepted.connect(self._guardar)
        self.buttonBox.rejected.connect(self.reject)

        self.btn_seleccionar_nodo.clicked.connect(self._seleccionar_nodo)
        self.btn_capturar_foto.clicked.connect(self._capturar_foto)
        self.btn_adjuntar_foto.clicked.connect(self._adjuntar_foto)

    def _seleccionar_nodo(self):
        """Selecciona nodo asociado desde el mapa."""
        QMessageBox.information(self, "Seleccionar Nodo", "Haga clic en un nodo del mapa.")

    def _capturar_foto(self):
        """Captura foto desde cámara."""
        QMessageBox.information(self, "Capturar", "Funcionalidad de cámara.")

    def _adjuntar_foto(self):
        """Adjunta foto existente."""
        archivo, _ = QFileDialog.getOpenFileName(
            self, "Seleccionar foto", "",
            "Imágenes (*.jpg *.jpeg *.png *.bmp)"
        )
        if archivo:
            self.lbl_preview.setText(f"Foto: {os.path.basename(archivo)}")

    def _cargar_datos_poste(self):
        """Carga datos del poste para edición."""
        if not self.db or not self.poste_id:
            return

        try:
            query = """
                SELECT codigo, nodo_id, altura, material, carga_maxima,
                       diametro_sup_cm, diametro_inf_cm, estado, ruta_foto
                FROM postes WHERE id = %s
            """
            resultado = self.db.execute_query(query, (self.poste_id,))

            if resultado:
                row = resultado[0]
                self.txt_codigo_poste.setText(row['codigo'] or '')
                self.txt_nodo_id.setText(str(row['nodo_id']) if row['nodo_id'] else '')
                self.spn_altura_poste.setValue(row['altura'] or 9.0)
                self._set_combo_text(self.cmb_material_poste, row['material'])
                self._set_combo_text(self.cmb_carga_poste, row['carga_maxima'])
                self.spn_diametro_sup.setValue(row['diametro_sup_cm'] or 15)
                self.spn_diametro_inf.setValue(row['diametro_inf_cm'] or 20)
                self._set_combo_text(self.cmb_estado_poste, row['estado'])

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al cargar datos:\n{str(e)}")

    def _set_combo_text(self, combo, texto):
        if not texto:
            return
        for i in range(combo.count()):
            if combo.itemText(i) == texto:
                combo.setCurrentIndex(i)
                return

    def _guardar(self):
        """Guarda el poste en la base de datos."""
        if not self.db:
            QMessageBox.warning(self, "Error", "No hay conexión a la base de datos.")
            return

        if not self.txt_codigo_poste.text().strip():
            QMessageBox.warning(self, "Validación", "El código del poste es obligatorio.")
            return

        datos = {
            'codigo': self.txt_codigo_poste.text().strip().upper(),
            'nodo_id': int(self.txt_nodo_id.text()) if self.txt_nodo_id.text() else None,
            'altura': self.spn_altura_poste.value(),
            'material': self.cmb_material_poste.currentText(),
            'carga_maxima': self.cmb_carga_poste.currentText(),
            'diametro_sup_cm': self.spn_diametro_sup.value(),
            'diametro_inf_cm': self.spn_diametro_inf.value(),
            'estado': self.cmb_estado_poste.currentText(),
        }

        try:
            if self._modo_edicion:
                set_clause = ", ".join([f"{k} = %s" for k in datos.keys()])
                query = f"UPDATE postes SET {set_clause}, fecha_actualizacion = NOW() WHERE id = %s RETURNING id"
                params = tuple(datos.values()) + (self.poste_id,)
            else:
                columns = ", ".join(datos.keys())
                placeholders = ", ".join(["%s"] * len(datos))
                query = f"INSERT INTO postes ({columns}, fecha_creacion) VALUES ({placeholders}, NOW()) RETURNING id"
                params = tuple(datos.values())

            resultado = self.db.execute_query(query, params)

            if resultado:
                poste_id = resultado[0]['id']
                self.poste_id = poste_id
                self.poste_guardado.emit(poste_id)
                QMessageBox.information(self, "Éxito", "Poste guardado correctamente.")
                self.accept()

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al guardar:\n{str(e)}")

    def get_poste_id(self):
        return self.poste_id
