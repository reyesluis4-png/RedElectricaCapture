# -*- coding: utf-8 -*-
"""
dlg_nodo_red.py
Diálogo para captura y gestión de nodos de la red eléctrica.
Ajustado a los nombres de widgets del archivo dlg_nodo_red.ui
"""

import os
from qgis.PyQt import uic
from qgis.PyQt.QtWidgets import QDialog, QMessageBox
from qgis.PyQt.QtCore import pyqtSignal
from qgis.core import QgsProject, QgsVectorLayer, QgsFeature, QgsGeometry, QgsPointXY

FORM_CLASS, _ = uic.loadUiType(os.path.join(
    os.path.dirname(__file__), '..', 'ui', 'dlg_nodo_red.ui'))


class DlgNodoRed(QDialog, FORM_CLASS):
    """
    Diálogo para captura de nodos de red eléctrica.
    """

    nodo_guardado = pyqtSignal(int)
    nodo_eliminado = pyqtSignal(int)

    # Mapeo de tipos de nodo (texto del combo -> valor BD)
    TIPOS_NODO = {
        'POSTE': 'poste',
        'CÁMARA': 'camara',
        'EMPALME': 'empalme',
        'DERIVACIÓN': 'derivacion',
        'TRANSICIÓN': 'transicion',
        'BORDE_RED': 'borde_red',
        'SUBESTACIÓN': 'subestacion',
    }

    def __init__(self, parent=None, db_connection=None, nodo_id=None, 
                 coordenadas=None, capa_activa=None):
        super(DlgNodoRed, self).__init__(parent)
        self.setupUi(self)

        self.db = db_connection
        self.nodo_id = nodo_id
        self.coordenadas = coordenadas
        self.capa_activa = capa_activa
        self._modo_edicion = nodo_id is not None

        self._configurar_ui()
        self._conectar_eventos()

        if self._modo_edicion:
            self._cargar_datos_nodo()
            self.setWindowTitle(f"Editar Nodo de Red #{nodo_id}")
        else:
            self.setWindowTitle("Nuevo Nodo de Red")
            if coordenadas:
                self.txt_x.setText(str(round(coordenadas[0], 6)))
                self.txt_y.setText(str(round(coordenadas[1], 6)))

    def _configurar_ui(self):
        """Configura elementos visuales iniciales."""
        from qgis.PyQt.QtCore import QDate
        self.dt_fecha_inst.setDate(QDate.currentDate())

        # Configurar spin boxes según el .ui
        self.spn_altura.setRange(3.0, 30.0)
        self.spn_carga.setRange(50, 2000)
        self.spn_capacidad_sub.setRange(0, 10000)

    def _conectar_eventos(self):
        """Conecta señales y slots."""
        # buttonBox (Save/Cancel) del .ui
        self.buttonBox.accepted.connect(self._guardar)
        self.buttonBox.rejected.connect(self.reject)

        # Cambio de tipo de nodo -> ajustar campos visibles
        self.cmb_tipo_nodo.currentIndexChanged.connect(self._ajustar_campos_tipo)

    def _ajustar_campos_tipo(self, index):
        """Ajusta visibilidad de campos según el tipo de nodo."""
        tipo = self.cmb_tipo_nodo.currentText()

        # Capacidad solo visible para SUBESTACIÓN
        es_subestacion = (tipo == 'SUBESTACIÓN')
        self.lbl_capacidad.setVisible(es_subestacion)
        self.spn_capacidad_sub.setVisible(es_subestacion)

        # Altura, material, carga visibles para POSTE
        es_poste = (tipo == 'POSTE')
        self.lbl_altura.setVisible(es_poste or not es_subestacion)
        self.spn_altura.setVisible(es_poste or not es_subestacion)
        self.lbl_material.setVisible(es_poste)
        self.cmb_material.setVisible(es_poste)
        self.lbl_carga.setVisible(es_poste)
        self.spn_carga.setVisible(es_poste)

    def _cargar_datos_nodo(self):
        """Carga los datos del nodo para edición."""
        if not self.db or not self.nodo_id:
            return

        try:
            query = """
                SELECT codigo, nombre, tipo_nodo, fecha_instalacion,
                       altura, material, carga_maxima_kg, capacidad_kva,
                       coord_x, coord_y
                FROM nodos_red WHERE id = %s
            """
            resultado = self.db.execute_query(query, (self.nodo_id,))

            if resultado:
                row = resultado[0]
                self.txt_codigo.setText(row['codigo'] or '')
                self.txt_nombre.setText(row['nombre'] or '')
                self._set_combo_text(self.cmb_tipo_nodo, row['tipo_nodo'])

                if row['fecha_instalacion']:
                    from qgis.PyQt.QtCore import QDate
                    self.dt_fecha_inst.setDate(QDate(row['fecha_instalacion']))

                self.spn_altura.setValue(row['altura'] or 9.0)
                self._set_combo_text(self.cmb_material, row['material'])
                self.spn_carga.setValue(row['carga_maxima_kg'] or 150)
                self.spn_capacidad_sub.setValue(row['capacidad_kva'] or 0)
                self.txt_x.setText(str(row['coord_x']) if row['coord_x'] else '')
                self.txt_y.setText(str(row['coord_y']) if row['coord_y'] else '')

        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudieron cargar los datos del nodo:\n{str(e)}")

    def _set_combo_text(self, combo, texto):
        """Selecciona un ítem en un combo por su texto."""
        if not texto:
            return
        for i in range(combo.count()):
            if combo.itemText(i) == texto:
                combo.setCurrentIndex(i)
                return

    def _guardar(self):
        """Guarda el nodo en la base de datos."""
        if not self.db:
            QMessageBox.warning(self, "Error", "No hay conexión a la base de datos.")
            return

        # Validaciones
        if not self.txt_codigo.text().strip():
            QMessageBox.warning(self, "Validación", "El código del nodo es obligatorio.")
            return

        tipo_nodo = self.TIPOS_NODO.get(self.cmb_tipo_nodo.currentText(), 'otro')

        datos = {
            'codigo': self.txt_codigo.text().strip().upper(),
            'nombre': self.txt_nombre.text().strip() or None,
            'tipo_nodo': tipo_nodo,
            'fecha_instalacion': self.dt_fecha_inst.date().toString("yyyy-MM-dd"),
            'altura': self.spn_altura.value() if self.spn_altura.isVisible() else None,
            'material': self.cmb_material.currentText() if self.cmb_material.isVisible() else None,
            'carga_maxima_kg': self.spn_carga.value() if self.spn_carga.isVisible() else None,
            'capacidad_kva': self.spn_capacidad_sub.value() if self.spn_capacidad_sub.isVisible() else None,
            'coord_x': float(self.txt_x.text()) if self.txt_x.text() else None,
            'coord_y': float(self.txt_y.text()) if self.txt_y.text() else None,
        }

        try:
            if self._modo_edicion:
                set_clause = ", ".join([f"{k} = %s" for k in datos.keys()])
                query = f"UPDATE nodos_red SET {set_clause}, fecha_actualizacion = NOW() WHERE id = %s RETURNING id"
                params = tuple(datos.values()) + (self.nodo_id,)
            else:
                columns = ", ".join(datos.keys())
                placeholders = ", ".join(["%s"] * len(datos))
                query = f"INSERT INTO nodos_red ({columns}, fecha_creacion) VALUES ({placeholders}, NOW()) RETURNING id"
                params = tuple(datos.values())

            resultado = self.db.execute_query(query, params)

            if resultado:
                nodo_id = resultado[0]['id']
                self.nodo_id = nodo_id
                self.nodo_guardado.emit(nodo_id)
                QMessageBox.information(self, "Éxito", "Nodo guardado correctamente.")
                self.accept()

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al guardar el nodo:\n{str(e)}")

    def get_nodo_id(self):
        return self.nodo_id

    def get_coordenadas(self):
        try:
            x = float(self.txt_x.text())
            y = float(self.txt_y.text())
            return (x, y)
        except (ValueError, TypeError):
            return None
