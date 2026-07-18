# -*- coding: utf-8 -*-
"""
dlg_equipo.py
Diálogo para captura y gestión de equipos eléctricos.
Ajustado a los nombres de widgets del archivo dlg_equipo.ui
"""

import os
from qgis.PyQt import uic
from qgis.PyQt.QtWidgets import QDialog, QMessageBox
from qgis.PyQt.QtCore import pyqtSignal

FORM_CLASS, _ = uic.loadUiType(os.path.join(
    os.path.dirname(__file__), '..', 'ui', 'dlg_equipo.ui'))


class DlgEquipo(QDialog, FORM_CLASS):
    """
    Diálogo para captura de equipos eléctricos asociados a nodos de red.
    """

    equipo_guardado = pyqtSignal(int)
    equipo_eliminado = pyqtSignal(int)

    # Mapeo de tipos de equipo (texto del combo -> valor BD)
    TIPOS_EQUIPO = {
        'TRANSFORMADOR': 'transformador',
        'SECCIONADOR': 'seccionador',
        'INTERRUPTOR': 'interruptor',
        'FUSIBLE': 'fusible',
        'PARARRAYOS': 'pararrayos',
        'RECONECTADOR': 'reconectador',
        'REGULADOR': 'regulador',
        'CONDESADOR': 'condensador',
        'MEDIDOR': 'medidor',
    }

    ESTADOS_EQUIPO = {
        'OPERATIVO': 'operativo',
        'FUERA DE SERVICIO': 'fuera_servicio',
        'MANTENIMIENTO': 'mantenimiento',
        'RESERVA': 'reserva',
    }

    def __init__(self, parent=None, db_connection=None, nodo_id=None, equipo_id=None):
        super(DlgEquipo, self).__init__(parent)
        self.setupUi(self)

        self.db = db_connection
        self.nodo_id = nodo_id
        self.equipo_id = equipo_id
        self._modo_edicion = equipo_id is not None

        self._configurar_ui()
        self._conectar_eventos()

        if self._modo_edicion:
            self._cargar_datos_equipo()
            self.setWindowTitle(f"Editar Equipo #{equipo_id}")
        else:
            self.setWindowTitle("Nuevo Equipo Eléctrico")
            if nodo_id:
                self.txt_nodo_equipo_id.setText(str(nodo_id))

    def _configurar_ui(self):
        """Configura elementos visuales iniciales."""
        # El QStackedWidget cambia según el tipo de equipo seleccionado
        self.cmb_tipo_equipo.currentIndexChanged.connect(self._cambiar_pagina_atributos)

        # Configurar spin boxes según el .ui
        self.spn_impedancia_trafo.setRange(1.0, 10.0)
        self.spn_corriente_nom.setRange(100, 5000)
        self.spn_tension_nom.setRange(0.24, 36.0)
        self.spn_capacidad_ruptura.setRange(0, 1000)

        # Fecha por defecto
        from qgis.PyQt.QtCore import QDate
        self.dt_fecha_inst_eq.setDate(QDate.currentDate())

    def _conectar_eventos(self):
        """Conecta señales y slots."""
        # buttonBox (Save/Cancel) del .ui
        self.buttonBox.accepted.connect(self._guardar)
        self.buttonBox.rejected.connect(self.reject)

        # Botón seleccionar nodo
        self.btn_sel_nodo_eq.clicked.connect(self._seleccionar_nodo)

    def _cambiar_pagina_atributos(self, index):
        """Cambia la página del QStackedWidget según el tipo de equipo."""
        tipo_texto = self.cmb_tipo_equipo.currentText()

        # Mapear tipo a página del stack
        if tipo_texto == 'TRANSFORMADOR':
            self.stack_atributos.setCurrentIndex(0)
        elif tipo_texto in ('SECCIONADOR', 'INTERRUPTOR', 'FUSIBLE', 'RECONECTADOR'):
            self.stack_atributos.setCurrentIndex(1)
        else:
            # Para otros tipos, mostrar página genérica o la primera
            self.stack_atributos.setCurrentIndex(0)

    def _seleccionar_nodo(self):
        """Activa herramienta de selección de nodo en el mapa."""
        QMessageBox.information(
            self, "Seleccionar Nodo",
            "Haga clic en un nodo del mapa para asociar este equipo."
        )

    def _cargar_datos_equipo(self):
        """Carga los datos del equipo desde la base de datos para edición."""
        if not self.db or not self.equipo_id:
            return

        try:
            query = """
                SELECT nodo_id, tipo_equipo, estado, fecha_instalacion,
                       capacidad_kva, tipo_transformador, relacion_tension,
                       impedancia_porc, conexion,
                       corriente_nominal_a, tension_nominal_kv, capacidad_ruptura_mva,
                       observaciones
                FROM equipos WHERE id = %s
            """
            resultado = self.db.execute_query(query, (self.equipo_id,))

            if resultado:
                row = resultado[0]
                self.txt_nodo_equipo_id.setText(str(row['nodo_id']) if row['nodo_id'] else '')
                self._set_combo_text(self.cmb_tipo_equipo, row['tipo_equipo'])
                self._set_combo_text(self.cmb_estado_eq, row['estado'])

                if row['fecha_instalacion']:
                    from qgis.PyQt.QtCore import QDate
                    self.dt_fecha_inst_eq.setDate(QDate(row['fecha_instalacion']))

                # Datos del transformador (página 0)
                if row['capacidad_kva']:
                    self._set_combo_text(self.cmb_capacidad_trafo, str(row['capacidad_kva']))
                self._set_combo_text(self.cmb_tipo_trafo, row['tipo_transformador'])
                self._set_combo_text(self.cmb_relacion_trafo, row['relacion_tension'])
                self.spn_impedancia_trafo.setValue(row['impedancia_porc'] or 4.0)
                self._set_combo_text(self.cmb_conexion_trafo, row['conexion'])

                # Datos del interruptor (página 1)
                self.spn_corriente_nom.setValue(row['corriente_nominal_a'] or 100)
                self.spn_tension_nom.setValue(row['tension_nominal_kv'] or 13.8)
                self.spn_capacidad_ruptura.setValue(row['capacidad_ruptura_mva'] or 0)

        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudieron cargar los datos del equipo:\n{str(e)}")

    def _set_combo_text(self, combo, texto):
        """Selecciona un ítem en un combo por su texto."""
        if not texto:
            return
        for i in range(combo.count()):
            if combo.itemText(i) == texto:
                combo.setCurrentIndex(i)
                return

    def _guardar(self):
        """Guarda el equipo en la base de datos."""
        if not self.db:
            QMessageBox.warning(self, "Error", "No hay conexión a la base de datos.")
            return

        # Validar nodo
        if not self.txt_nodo_equipo_id.text().strip():
            QMessageBox.warning(self, "Validación", "Debe asociar el equipo a un nodo de red.")
            return

        tipo_equipo = self.TIPOS_EQUIPO.get(self.cmb_tipo_equipo.currentText(), 'otro')
        estado = self.ESTADOS_EQUIPO.get(self.cmb_estado_eq.currentText(), 'operativo')

        datos = {
            'nodo_id': int(self.txt_nodo_equipo_id.text()) if self.txt_nodo_equipo_id.text() else None,
            'tipo_equipo': tipo_equipo,
            'estado': estado,
            'fecha_instalacion': self.dt_fecha_inst_eq.date().toString("yyyy-MM-dd"),
            # Transformador
            'capacidad_kva': float(self.cmb_capacidad_trafo.currentText()) if self.cmb_capacidad_trafo.currentText() else None,
            'tipo_transformador': self.cmb_tipo_trafo.currentText() or None,
            'relacion_tension': self.cmb_relacion_trafo.currentText() or None,
            'impedancia_porc': self.spn_impedancia_trafo.value(),
            'conexion': self.cmb_conexion_trafo.currentText() or None,
            # Interruptor/Seccionador
            'corriente_nominal_a': self.spn_corriente_nom.value(),
            'tension_nominal_kv': self.spn_tension_nom.value(),
            'capacidad_ruptura_mva': self.spn_capacidad_ruptura.value() or None,
        }

        try:
            if self._modo_edicion:
                set_clause = ", ".join([f"{k} = %s" for k in datos.keys()])
                query = f"UPDATE equipos SET {set_clause}, fecha_actualizacion = NOW() WHERE id = %s RETURNING id"
                params = tuple(datos.values()) + (self.equipo_id,)
            else:
                columns = ", ".join(datos.keys())
                placeholders = ", ".join(["%s"] * len(datos))
                query = f"INSERT INTO equipos ({columns}, fecha_creacion) VALUES ({placeholders}, NOW()) RETURNING id"
                params = tuple(datos.values())

            resultado = self.db.execute_query(query, params)

            if resultado:
                equipo_id = resultado[0]['id']
                self.equipo_id = equipo_id
                self.equipo_guardado.emit(equipo_id)
                QMessageBox.information(self, "Éxito", "Equipo guardado correctamente.")
                self.accept()

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al guardar el equipo:\n{str(e)}")

    def get_equipo_id(self):
        return self.equipo_id
