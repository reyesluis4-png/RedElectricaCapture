# -*- coding: utf-8 -*-
"""
dlg_tramo.py
Diálogo para captura de tramos de red con cálculos automáticos.
Ajustado a los nombres de widgets del archivo dlg_tramo.ui
"""

import os
import math
from qgis.PyQt import uic
from qgis.PyQt.QtWidgets import QDialog, QMessageBox
from qgis.PyQt.QtCore import pyqtSignal
from qgis.core import QgsGeometry, QgsPointXY

FORM_CLASS, _ = uic.loadUiType(os.path.join(
    os.path.dirname(__file__), '..', 'ui', 'dlg_tramo.ui'))


class DlgTramo(QDialog, FORM_CLASS):
    """
    Diálogo para captura de tramos con cálculos eléctricos automáticos.
    """

    tramo_guardado = pyqtSignal(int)
    tramo_eliminado = pyqtSignal(int)
    calculo_actualizado = pyqtSignal(dict)

    def __init__(self, parent=None, db_connection=None, tramo_id=None,
                 nodo_inicio=None, nodo_fin=None, geometria=None, capa_activa=None):
        super(DlgTramo, self).__init__(parent)
        self.setupUi(self)

        self.db = db_connection
        self.tramo_id = tramo_id
        self.nodo_inicio = nodo_inicio
        self.nodo_fin = nodo_fin
        self.geometria = geometria
        self.capa_activa = capa_activa
        self._modo_edicion = tramo_id is not None

        self._configurar_ui()
        self._conectar_eventos()

        if self._modo_edicion:
            self._cargar_datos_tramo()
            self.setWindowTitle(f"Editar Tramo #{tramo_id}")
        else:
            self.setWindowTitle("Nuevo Tramo de Red")
            if nodo_inicio:
                self.txt_nodo_origen_id.setText(str(nodo_inicio))
            if nodo_fin:
                self.txt_nodo_destino_id.setText(str(nodo_fin))
            if geometria:
                self._calcular_longitud_desde_geometria()

        self._ejecutar_calculos()

    def _configurar_ui(self):
        """Configura elementos visuales."""
        self.progress_calculo.setVisible(False)

        # Estilos para campos de solo lectura
        self.txt_longitud_geometria_m.setStyleSheet("background-color: #e8f4e8; color: #2e7d32;")
        self.txt_longitud_ajustada_m.setStyleSheet("background-color: #e8f4e8; color: #2e7d32;")
        self.txt_resistencia_total_ohm.setStyleSheet("background-color: #fff3e0; color: #e65100;")
        self.txt_reactancia_total_ohm.setStyleSheet("background-color: #fff3e0; color: #e65100;")
        self.txt_impedancia_total.setStyleSheet("background-color: #e3f2fd; color: #1565c0; font-weight: bold;")

    def _conectar_eventos(self):
        """Conecta señales y slots."""
        self.buttonBox.accepted.connect(self._guardar)
        self.buttonBox.rejected.connect(self.reject)

        self.btn_sel_origen.clicked.connect(lambda: self._seleccionar_nodo("origen"))
        self.btn_sel_destino.clicked.connect(lambda: self._seleccionar_nodo("destino"))

        # Cálculos automáticos al cambiar parámetros
        self.cmb_tipo_conductor.currentIndexChanged.connect(self._ejecutar_calculos)
        self.cmb_calibre.currentIndexChanged.connect(self._ejecutar_calculos)
        self.cmb_tension.currentIndexChanged.connect(self._ejecutar_calculos)
        self.cmb_fase_codigo.currentIndexChanged.connect(self._ejecutar_calculos)

    def _seleccionar_nodo(self, tipo):
        """Activa herramienta de selección de nodo."""
        QMessageBox.information(self, f"Seleccionar Nodo {tipo.title()}",
                              f"Haga clic en el nodo de {tipo} en el mapa.")

    def _calcular_longitud_desde_geometria(self):
        """Calcula longitud del tramo desde geometría."""
        if not self.geometria:
            return
        try:
            if isinstance(self.geometria, list) and len(self.geometria) >= 2:
                longitud = 0
                for i in range(len(self.geometria) - 1):
                    p1 = QgsPointXY(self.geometria[i][0], self.geometria[i][1])
                    p2 = QgsPointXY(self.geometria[i+1][0], self.geometria[i+1][1])
                    longitud += math.sqrt((p2.x()-p1.x())**2 + (p2.y()-p1.y())**2)
                self.txt_longitud_geometria_m.setText(f"{longitud:.2f}")
        except:
            pass

    def _ejecutar_calculos(self):
        """Ejecuta cálculos eléctricos automáticos."""
        try:
            # Obtener longitud geométrica
            long_geo_str = self.txt_longitud_geometria_m.text()
            long_geo = float(long_geo_str) if long_geo_str else 0

            if long_geo <= 0:
                self._limpiar_calculos()
                return

            # Factor de ajuste (3% por defecto)
            factor_ajuste = 1.03
            long_ajustada = long_geo * factor_ajuste
            self.txt_longitud_ajustada_m.setText(f"{long_ajustada:.2f}")

            # Determinar material y área del conductor
            tipo_cond = self.cmb_tipo_conductor.currentText()
            calibre = self.cmb_calibre.currentText()

            material = 'cobre' if 'CU' in tipo_cond else 'aluminio'
            area_mm2 = self._calibre_a_mm2(calibre)

            # Resistividad a 75°C
            rho_20 = 0.0172 if material == 'cobre' else 0.0282
            alpha = 0.00393 if material == 'cobre' else 0.00403
            rho_temp = rho_20 * (1 + alpha * (75 - 20))

            resistencia_km = rho_temp / area_mm2 if area_mm2 > 0 else 0
            resistencia_total = resistencia_km * (long_ajustada / 1000)

            # Reactancia típica
            reactancia_km = 0.35 if area_mm2 < 120 else 0.33
            reactancia_total = reactancia_km * (long_ajustada / 1000)

            # Impedancia
            impedancia = math.sqrt(resistencia_total**2 + reactancia_total**2)

            # Mostrar resultados
            self.txt_resistencia_total_ohm.setText(f"{resistencia_total:.4f}")
            self.txt_reactancia_total_ohm.setText(f"{reactancia_total:.4f}")
            self.txt_impedancia_total.setText(f"{impedancia:.4f}")

            self.calculo_actualizado.emit({
                'longitud_geo': long_geo,
                'longitud_ajustada': long_ajustada,
                'resistencia': resistencia_total,
                'reactancia': reactancia_total,
                'impedancia': impedancia,
            })

        except Exception as e:
            self._limpiar_calculos()

    def _limpiar_calculos(self):
        """Limpia campos de cálculos."""
        self.txt_longitud_ajustada_m.setText("")
        self.txt_resistencia_total_ohm.setText("")
        self.txt_reactancia_total_ohm.setText("")
        self.txt_impedancia_total.setText("")

    def _calibre_a_mm2(self, calibre):
        """Convierte calibre AWG/MCM a mm²."""
        tabla = {
            '6 AWG': 13.3, '4 AWG': 21.2, '2 AWG': 33.6,
            '1/0 AWG': 53.5, '2/0 AWG': 67.4, '3/0 AWG': 85.0, '4/0 AWG': 107.2,
            '266 MCM': 135.2, '336 MCM': 170.5, '397 MCM': 201.4,
            '477 MCM': 241.7, '556 MCM': 282.0,
        }
        return tabla.get(calibre, 25.0)

    def _cargar_datos_tramo(self):
        """Carga datos del tramo para edición."""
        if not self.db or not self.tramo_id:
            return

        try:
            query = """
                SELECT nodo_origen_id, nodo_destino_id, circuito, fase_codigo,
                       tension, tipo_conductor, calibre, longitud_geometria_m,
                       longitud_ajustada_m, resistencia_total_ohm,
                       reactancia_total_ohm, impedancia_total_ohm
                FROM tramos WHERE id = %s
            """
            resultado = self.db.execute_query(query, (self.tramo_id,))

            if resultado:
                row = resultado[0]
                self.txt_nodo_origen_id.setText(str(row['nodo_origen_id']) if row['nodo_origen_id'] else '')
                self.txt_nodo_destino_id.setText(str(row['nodo_destino_id']) if row['nodo_destino_id'] else '')
                self.cmb_circuito.setCurrentText(row['circuito'] or '')
                self._set_combo_text(self.cmb_fase_codigo, row['fase_codigo'])
                self._set_combo_text(self.cmb_tension, row['tension'])
                self._set_combo_text(self.cmb_tipo_conductor, row['tipo_conductor'])
                self._set_combo_text(self.cmb_calibre, row['calibre'])
                self.txt_longitud_geometria_m.setText(str(row['longitud_geometria_m']) if row['longitud_geometria_m'] else '')

                self._ejecutar_calculos()

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al cargar datos del tramo:\n{str(e)}")

    def _set_combo_text(self, combo, texto):
        if not texto:
            return
        for i in range(combo.count()):
            if combo.itemText(i) == texto:
                combo.setCurrentIndex(i)
                return

    def _guardar(self):
        """Guarda el tramo en la base de datos."""
        if not self.db:
            QMessageBox.warning(self, "Error", "No hay conexión a la base de datos.")
            return

        if not self.txt_nodo_origen_id.text().strip() or not self.txt_nodo_destino_id.text().strip():
            QMessageBox.warning(self, "Validación", "Debe seleccionar nodos de origen y destino.")
            return

        if self.txt_nodo_origen_id.text() == self.txt_nodo_destino_id.text():
            QMessageBox.warning(self, "Validación", "Los nodos origen y destino deben ser diferentes.")
            return

        # Extraer valores de cálculos
        long_geo = float(self.txt_longitud_geometria_m.text() or 0)
        long_ajustada = float(self.txt_longitud_ajustada_m.text() or 0)
        resistencia = float(self.txt_resistencia_total_ohm.text() or 0)
        reactancia = float(self.txt_reactancia_total_ohm.text() or 0)
        impedancia = float(self.txt_impedancia_total.text() or 0)

        datos = {
            'nodo_origen_id': int(self.txt_nodo_origen_id.text()),
            'nodo_destino_id': int(self.txt_nodo_destino_id.text()),
            'circuito': self.cmb_circuito.currentText() or None,
            'fase_codigo': self.cmb_fase_codigo.currentText(),
            'tension': self.cmb_tension.currentText(),
            'tipo_conductor': self.cmb_tipo_conductor.currentText(),
            'calibre': self.cmb_calibre.currentText(),
            'longitud_geometria_m': long_geo,
            'longitud_ajustada_m': long_ajustada,
            'resistencia_total_ohm': resistencia,
            'reactancia_total_ohm': reactancia,
            'impedancia_total_ohm': impedancia,
        }

        try:
            if self._modo_edicion:
                set_clause = ", ".join([f"{k} = %s" for k in datos.keys()])
                query = f"UPDATE tramos SET {set_clause}, fecha_actualizacion = NOW() WHERE id = %s RETURNING id"
                params = tuple(datos.values()) + (self.tramo_id,)
            else:
                columns = ", ".join(datos.keys())
                placeholders = ", ".join(["%s"] * len(datos))
                query = f"INSERT INTO tramos ({columns}, fecha_creacion) VALUES ({placeholders}, NOW()) RETURNING id"
                params = tuple(datos.values())

            resultado = self.db.execute_query(query, params)

            if resultado:
                tramo_id = resultado[0]['id']
                self.tramo_id = tramo_id
                self.tramo_guardado.emit(tramo_id)
                QMessageBox.information(self, "Éxito", "Tramo guardado correctamente.")
                self.accept()

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al guardar el tramo:\n{str(e)}")

    def get_tramo_id(self):
        return self.tramo_id

    def get_calculos(self):
        return {
            'longitud_geo': float(self.txt_longitud_geometria_m.text() or 0),
            'longitud_ajustada': float(self.txt_longitud_ajustada_m.text() or 0),
            'resistencia': float(self.txt_resistencia_total_ohm.text() or 0),
            'reactancia': float(self.txt_reactancia_total_ohm.text() or 0),
            'impedancia': float(self.txt_impedancia_total.text() or 0),
        }
