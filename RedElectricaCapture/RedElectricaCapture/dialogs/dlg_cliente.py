# -*- coding: utf-8 -*-
"""
dlg_cliente.py
Diálogo para captura y gestión de clientes/usuarios.
Ajustado a los nombres de widgets del archivo dlg_cliente.ui
"""

import os
import re
from qgis.PyQt import uic
from qgis.PyQt.QtWidgets import QDialog, QMessageBox
from qgis.PyQt.QtCore import pyqtSignal

FORM_CLASS, _ = uic.loadUiType(os.path.join(
    os.path.dirname(__file__), '..', 'ui', 'dlg_cliente.ui'))


class DlgCliente(QDialog, FORM_CLASS):
    """
    Diálogo para captura de clientes/usuarios del sistema eléctrico.
    """

    cliente_guardado = pyqtSignal(int)
    cliente_eliminado = pyqtSignal(int)

    # Mapeo de tipos de servicio
    TIPOS_SERVICIO = {
        'RESIDENCIAL': 'residencial',
        'COMERCIAL': 'comercial',
        'INDUSTRIAL': 'industrial',
        'OFICIAL': 'oficial',
        'ALUMBRADO PÚBLICO': 'alumbrado_publico',
    }

    # Mapeo de categorías de tarifa
    CATEGORIAS_TARIFA = {
        'RESIDENCIAL (R)': 'residencial',
        'COMERCIAL (C)': 'comercial',
        'INDUSTRIAL BAJA (IB)': 'industrial_baja',
        'INDUSTRIAL MEDIA (IM)': 'industrial_media',
        'OFICIAL (O)': 'oficial',
        'ALUMBRADO PÚBLICO (AP)': 'alumbrado_publico',
    }

    def __init__(self, parent=None, db_connection=None, nodo_id=None, cliente_id=None):
        super(DlgCliente, self).__init__(parent)
        self.setupUi(self)

        self.db = db_connection
        self.nodo_id = nodo_id
        self.cliente_id = cliente_id
        self._modo_edicion = cliente_id is not None

        self._configurar_ui()
        self._conectar_eventos()

        if self._modo_edicion:
            self._cargar_datos_cliente()
            self.setWindowTitle(f"Editar Cliente #{cliente_id}")
        else:
            self.setWindowTitle("Nuevo Cliente")

    def _configurar_ui(self):
        """Configura elementos visuales iniciales."""
        self.spn_carga_contratada.setRange(0.5, 5000)
        self.spn_carga_contratada.setSingleStep(0.5)
        self.spn_lectura_inicial.setRange(0, 999999)

    def _conectar_eventos(self):
        """Conecta señales y slots."""
        self.buttonBox.accepted.connect(self._guardar)
        self.buttonBox.rejected.connect(self.reject)

        self.btn_sel_tramo_acom.clicked.connect(self._seleccionar_tramo_acometida)

        # Validación email en tiempo real
        # (No hay campo email en el .ui, se omite)

    def _seleccionar_tramo_acometida(self):
        """Selecciona tramo de acometida desde el mapa."""
        QMessageBox.information(
            self, "Seleccionar Tramo",
            "Haga clic en el tramo de acometida en el mapa."
        )

    def _cargar_datos_cliente(self):
        """Carga los datos del cliente para edición."""
        if not self.db or not self.cliente_id:
            return

        try:
            query = """
                SELECT nic, nombre, direccion, tipo_servicio,
                       tramo_acometida_id, fase_conexion, tension_suministro,
                       carga_contratada_kw, categoria_tarifa,
                       numero_medidor, tipo_medidor, lectura_inicial
                FROM clientes WHERE id = %s
            """
            resultado = self.db.execute_query(query, (self.cliente_id,))

            if resultado:
                row = resultado[0]
                self.txt_nic.setText(row['nic'] or '')
                self.txt_nombre_cli.setText(row['nombre'] or '')
                self.txt_direccion_cli.setPlainText(row['direccion'] or '')
                self._set_combo_text(self.cmb_tipo_servicio, row['tipo_servicio'])
                self.txt_tramo_acometida_id.setText(str(row['tramo_acometida_id']) if row['tramo_acometida_id'] else '')
                self._set_combo_text(self.cmb_fase_conexion, row['fase_conexion'])
                self._set_combo_text(self.cmb_tension_suministro, row['tension_suministro'])
                self.spn_carga_contratada.setValue(row['carga_contratada_kw'] or 0)
                self._set_combo_text(self.cmb_categoria_tarifa, row['categoria_tarifa'])
                self.txt_num_medidor.setText(row['numero_medidor'] or '')
                self._set_combo_text(self.cmb_tipo_medidor, row['tipo_medidor'])
                self.spn_lectura_inicial.setValue(row['lectura_inicial'] or 0)

        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudieron cargar los datos del cliente:\n{str(e)}")

    def _set_combo_text(self, combo, texto):
        """Selecciona un ítem en un combo por su texto."""
        if not texto:
            return
        for i in range(combo.count()):
            if combo.itemText(i) == texto:
                combo.setCurrentIndex(i)
                return

    def _validar_formulario(self):
        """Valida campos obligatorios."""
        errores = []

        if not self.txt_nic.text().strip():
            errores.append("• El NIC es obligatorio.")

        if not self.txt_nombre_cli.text().strip():
            errores.append("• El nombre es obligatorio.")

        if not self.txt_tramo_acometida_id.text().strip():
            errores.append("• Debe seleccionar un tramo de acometida.")

        if errores:
            QMessageBox.warning(
                self,
                "Validación",
                "Por favor corrija los siguientes errores:\n\n" + "\n".join(errores)
            )
            return False
        return True

    def _guardar(self):
        """Guarda el cliente en la base de datos."""
        if not self._validar_formulario():
            return

        if not self.db:
            QMessageBox.warning(self, "Error", "No hay conexión a la base de datos.")
            return

        datos = {
            'nic': self.txt_nic.text().strip().upper(),
            'nombre': self.txt_nombre_cli.text().strip(),
            'direccion': self.txt_direccion_cli.toPlainText().strip() or None,
            'tipo_servicio': self.TIPOS_SERVICIO.get(self.cmb_tipo_servicio.currentText(), 'residencial'),
            'tramo_acometida_id': int(self.txt_tramo_acometida_id.text()) if self.txt_tramo_acometida_id.text() else None,
            'fase_conexion': self.cmb_fase_conexion.currentText(),
            'tension_suministro': self.cmb_tension_suministro.currentText(),
            'carga_contratada_kw': self.spn_carga_contratada.value(),
            'categoria_tarifa': self.CATEGORIAS_TARIFA.get(self.cmb_categoria_tarifa.currentText(), 'residencial'),
            'numero_medidor': self.txt_num_medidor.text().strip() or None,
            'tipo_medidor': self.cmb_tipo_medidor.currentText() or None,
            'lectura_inicial': self.spn_lectura_inicial.value(),
        }

        try:
            if self._modo_edicion:
                set_clause = ", ".join([f"{k} = %s" for k in datos.keys()])
                query = f"UPDATE clientes SET {set_clause}, fecha_actualizacion = NOW() WHERE id = %s RETURNING id"
                params = tuple(datos.values()) + (self.cliente_id,)
            else:
                columns = ", ".join(datos.keys())
                placeholders = ", ".join(["%s"] * len(datos))
                query = f"INSERT INTO clientes ({columns}, fecha_creacion) VALUES ({placeholders}, NOW()) RETURNING id"
                params = tuple(datos.values())

            resultado = self.db.execute_query(query, params)

            if resultado:
                cliente_id = resultado[0]['id']
                self.cliente_id = cliente_id
                self.cliente_guardado.emit(cliente_id)
                QMessageBox.information(self, "Éxito", "Cliente guardado correctamente.")
                self.accept()

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al guardar el cliente:\n{str(e)}")

    def get_cliente_id(self):
        return self.cliente_id
