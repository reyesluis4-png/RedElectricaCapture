# -*- coding: utf-8 -*-
"""
dlg_reportes.py
Diálogo para análisis y reportes de red eléctrica.
Ajustado a los nombres de widgets del archivo dlg_reportes.ui
"""

import os
import csv
from datetime import datetime
from qgis.PyQt import uic
from qgis.PyQt.QtWidgets import (
    QDialog, QMessageBox, QFileDialog, QTableWidgetItem
)
from qgis.PyQt.QtCore import pyqtSignal, Qt

FORM_CLASS, _ = uic.loadUiType(os.path.join(
    os.path.dirname(__file__), '..', 'ui', 'dlg_reportes.ui'))


class DlgReportes(QDialog, FORM_CLASS):
    """
    Diálogo para generación de reportes y análisis de red eléctrica.
    """

    reporte_generado = pyqtSignal(str)

    def __init__(self, parent=None, db_connection=None):
        super(DlgReportes, self).__init__(parent)
        self.setupUi(self)

        self.db = db_connection
        self._datos_reporte = []

        self._configurar_ui()
        self._conectar_eventos()

        self.setWindowTitle("Cálculos y Reportes de Red")
        self.resize(900, 700)

    def _configurar_ui(self):
        """Configura elementos visuales iniciales."""
        self.tbl_resultados.setColumnCount(8)
        self.tbl_resultados.setHorizontalHeaderLabels([
            'Nodo', 'V (V)', '% Caída', 'Fase A (A)', 'Fase B (A)',
            'Fase C (A)', 'Desbalance %', 'Estado'
        ])
        self.tbl_resultados.setAlternatingRowColors(True)

    def _conectar_eventos(self):
        """Conecta señales y slots."""
        self.btn_ejecutar.clicked.connect(self._ejecutar_analisis)
        self.btn_exportar_csv.clicked.connect(self._exportar_csv)
        self.btn_exportar_pdf.clicked.connect(self._exportar_pdf)
        self.btn_guardar_capa.clicked.connect(self._guardar_capa)
        self.buttonBox.rejected.connect(self.reject)

        # Cambio de tipo de análisis
        self.rad_caida_tension.toggled.connect(self._cambiar_tipo_analisis)
        self.rad_balance_fases.toggled.connect(self._cambiar_tipo_analisis)
        self.rad_diagrama_unifilar.toggled.connect(self._cambiar_tipo_analisis)
        self.rad_flujo_carga.toggled.connect(self._cambiar_tipo_analisis)

    def _cambiar_tipo_analisis(self):
        """Ajusta la interfaz según el tipo de análisis seleccionado."""
        if self.rad_caida_tension.isChecked():
            self.grp_parametros.setTitle("Parámetros - Caída de Tensión")
        elif self.rad_balance_fases.isChecked():
            self.grp_parametros.setTitle("Parámetros - Balance de Fases")
        elif self.rad_diagrama_unifilar.isChecked():
            self.grp_parametros.setTitle("Parámetros - Diagrama Unifilar")
        elif self.rad_flujo_carga.isChecked():
            self.grp_parametros.setTitle("Parámetros - Flujo de Carga")

    def _ejecutar_analisis(self):
        """Ejecuta el análisis seleccionado."""
        if not self.db:
            QMessageBox.warning(self, "Error", "No hay conexión a la base de datos.")
            return

        try:
            self._datos_reporte = []
            self.tbl_resultados.setRowCount(0)

            if self.rad_caida_tension.isChecked():
                self._analisis_caida_tension()
            elif self.rad_balance_fases.isChecked():
                self._analisis_balance_fases()
            elif self.rad_diagrama_unifilar.isChecked():
                self._analisis_diagrama_unifilar()
            elif self.rad_flujo_carga.isChecked():
                self._analisis_flujo_carga()

            self._actualizar_resumen()

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al ejecutar análisis:\n{str(e)}")

    def _analisis_caida_tension(self):
        """Análisis de caída de tensión por nodo."""
        query = """
            SELECT n.codigo, n.nivel_tension, n.demanda_actual_kw,
                   t.caida_tension_porcentaje, t.estado
            FROM nodos_red n
            LEFT JOIN tramos t ON n.id = t.nodo_destino_id
            WHERE n.estado = 'operativo'
            ORDER BY t.caida_tension_porcentaje DESC NULLS LAST
        """
        resultado = self.db.execute_query(query)

        for row in resultado:
            self._agregar_fila_tabla([
                row.get('codigo', ''),
                f"{row.get('nivel_tension', 0)} kV",
                f"{row.get('caida_tension_porcentaje', 0):.2f}" if row.get('caida_tension_porcentaje') else '--',
                '--', '--', '--', '--',
                row.get('estado', '')
            ])
            self._datos_reporte.append(row)

    def _analisis_balance_fases(self):
        """Análisis de balance de fases."""
        # Placeholder - requiere datos de fases por cliente
        QMessageBox.information(self, "Info", "Análisis de balance de fases en desarrollo.")

    def _analisis_diagrama_unifilar(self):
        """Generación de diagrama unifilar."""
        QMessageBox.information(self, "Info", "Generación de diagrama unifilar en desarrollo.")

    def _analisis_flujo_carga(self):
        """Análisis de flujo de carga."""
        QMessageBox.information(self, "Info", "Análisis de flujo de carga en desarrollo.")

    def _agregar_fila_tabla(self, valores):
        """Agrega una fila a la tabla de resultados."""
        row = self.tbl_resultados.rowCount()
        self.tbl_resultados.insertRow(row)
        for col, valor in enumerate(valores):
            item = QTableWidgetItem(str(valor))
            item.setFlags(item.flags() & ~Qt.ItemIsEditable)
            self.tbl_resultados.setItem(row, col, item)

    def _actualizar_resumen(self):
        """Actualiza el label de resumen."""
        total = len(self._datos_reporte)
        if self.rad_caida_tension.isChecked():
            self.lbl_resumen.setText(f"Total nodos analizados: {total} | Caída máxima: -- | Nodo crítico: --")
        else:
            self.lbl_resumen.setText(f"Total registros: {total}")

    def _exportar_csv(self):
        """Exporta resultados a CSV."""
        if not self._datos_reporte:
            QMessageBox.warning(self, "Advertencia", "No hay datos para exportar.")
            return

        archivo, _ = QFileDialog.getSaveFileName(
            self, "Exportar a CSV", "reporte_red.csv", "CSV (*.csv)"
        )
        if not archivo:
            return

        try:
            with open(archivo, 'w', newline='', encoding='utf-8-sig') as f:
                if self._datos_reporte:
                    writer = csv.DictWriter(f, fieldnames=self._datos_reporte[0].keys())
                    writer.writeheader()
                    writer.writerows(self._datos_reporte)

            self.reporte_generado.emit(archivo)
            QMessageBox.information(self, "Éxito", f"Reporte exportado a:\n{archivo}")

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al exportar:\n{str(e)}")

    def _exportar_pdf(self):
        """Exporta resultados a PDF."""
        QMessageBox.information(self, "Info", "Exportación a PDF en desarrollo.")

    def _guardar_capa(self):
        """Guarda resultados como capa en QGIS."""
        QMessageBox.information(self, "Info", "Guardar como capa en desarrollo.")

    def get_datos_reporte(self):
        return self._datos_reporte
