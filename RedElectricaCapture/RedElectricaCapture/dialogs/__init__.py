# -*- coding: utf-8 -*-
"""
Paquete dialogs - Diálogos de interfaz de usuario.
"""

from .dlg_nodo_red import DlgNodoRed
from .dlg_poste import DlgPoste
from .dlg_tramo import DlgTramo
from .dlg_equipo import DlgEquipo
from .dlg_cliente import DlgCliente
from .dlg_reportes import DlgReportes
from .dlg_configuracion import DlgConfiguracion

__all__ = [
    'DlgNodoRed',
    'DlgPoste', 
    'DlgTramo',
    'DlgEquipo',
    'DlgCliente',
    'DlgReportes',
    'DlgConfiguracion'
]
