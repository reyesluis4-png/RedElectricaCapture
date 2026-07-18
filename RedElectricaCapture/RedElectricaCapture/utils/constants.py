# -*- coding: utf-8 -*-
"""
utils/constants.py
Constantes eléctricas y físicas para cálculos de red.
"""

# ============================================================
# CONSTANTES FÍSICAS
# ============================================================

# Permeabilidad magnética del vacío (H/m)
MU_0 = 4 * 3.141592653589793 * 1e-7

# Permitividad del vacío (F/m)
EPSILON_0 = 8.854187817e-12

# ============================================================
# CONSTANTES ELÉCTRICAS DEL SISTEMA
# ============================================================

# Frecuencia del sistema (Hz)
# 60 Hz: América, parte de Asia
# 50 Hz: Europa, África, Australia, parte de Asia
FRECUENCIA_SISTEMA = 60.0

# Velocidad angular (rad/s)
OMEGA = 2 * 3.141592653589793 * FRECUENCIA_SISTEMA

# ============================================================
# NIVELES DE TENSIÓN (kV)
# ============================================================

VOLTAGE_LEVELS = {
    'BT': {  # Baja Tensión
        'min': 0,
        'max': 1.0,
        'nominal': [0.12, 0.208, 0.22, 0.24, 0.44],
    },
    'MT': {  # Media Tensión
        'min': 1.0,
        'max': 35.0,
        'nominal': [2.4, 4.16, 6.6, 11.4, 13.2, 13.8, 22.0, 25.0, 34.5],
    },
    'AT': {  # Alta Tensión
        'min': 35.0,
        'max': 230.0,
        'nominal': [66.0, 110.0, 115.0, 132.0, 138.0, 220.0],
    },
    'EAT': {  # Extra Alta Tensión
        'min': 230.0,
        'max': 800.0,
        'nominal': [230.0, 400.0, 500.0, 765.0],
    },
}

# ============================================================
# CONSTANTES DE MATERIALES CONDUCTORES
# ============================================================

ELECTRIC_CONSTANTS = {
    'cobre': {
        'resistividad_20c': 0.0172,      # Ω·mm²/m
        'coef_temperatura': 0.00393,     # 1/°C
        'densidad': 8.96,                # g/cm³
        'modulo_young': 127000,          # MPa
        'coef_expansion': 17e-6,         # 1/°C
        'temperatura_maxima': 90,        # °C (aislado) / 250 (desnudo)
    },
    'aluminio': {
        'resistividad_20c': 0.0282,
        'coef_temperatura': 0.00403,
        'densidad': 2.70,
        'modulo_young': 70000,
        'coef_expansion': 23e-6,
        'temperatura_maxima': 90,
    },
    'acero': {
        'resistividad_20c': 0.150,
        'coef_temperatura': 0.00450,
        'densidad': 7.85,
        'modulo_young': 200000,
        'coef_expansion': 11.5e-6,
        'temperatura_maxima': 200,
    },
    'acsr': {  # Aluminio-Acero
        'resistividad_20c': 0.0320,
        'coef_temperatura': 0.00403,
        'densidad': 3.0,  # Aproximado
        'modulo_young': 80000,
        'coef_expansion': 19e-6,
        'temperatura_maxima': 90,
    },
    'caa': {  # Cable de Aluminio Aleado
        'resistividad_20c': 0.0300,
        'coef_temperatura': 0.00403,
        'densidad': 2.7,
        'modulo_young': 65000,
        'coef_expansion': 23e-6,
        'temperatura_maxima': 90,
    },
}

# ============================================================
# CAPACIDADES TÍPICAS DE CONDUCTORES (A) a 75°C
# ============================================================

CAPACIDAD_CONDUCTORES = {
    'cobre_desnudo': {
        13.3: 170,   # 6 AWG
        21.2: 225,   # 4 AWG
        33.6: 300,   # 2 AWG
        53.5: 385,   # 1/0 AWG
        67.4: 445,   # 2/0 AWG
        85.0: 510,   # 3/0 AWG
        107.2: 585,  # 4/0 AWG
    },
    'aluminio_desnudo': {
        13.3: 135,
        21.2: 180,
        33.6: 240,
        53.5: 310,
        67.4: 360,
        85.0: 410,
        107.2: 470,
        135.2: 530,   # 266.8 MCM
        170.5: 600,   # 336.4 MCM
        201.4: 660,   # 397.5 MCM
        241.7: 730,   # 477 MCM
        282.0: 790,   # 556.5 MCM
        322.3: 840,   # 636 MCM
    },
}

# ============================================================
# FACTORES DE CORRECCIÓN
# ============================================================

# Factor de corrección por temperatura ambiente
FACTOR_TEMPERATURA_AMBIENTE = {
    10: 1.12,
    15: 1.08,
    20: 1.04,
    25: 1.00,
    30: 0.96,
    35: 0.92,
    40: 0.88,
    45: 0.83,
    50: 0.78,
}

# Factor de corrección por agrupamiento
FACTOR_AGRUPAMIENTO = {
    1: 1.00,
    2: 0.88,
    3: 0.82,
    4: 0.77,
    5: 0.73,
    6: 0.70,
}

# ============================================================
# LÍMITES REGULATORIOS
# ============================================================

# Caída de tensión máxima permitida (%)
LIMITE_CAIDA_TENSION = {
    'iluminacion': 3.0,
    'motores': 5.0,
    'general': 5.0,
    'rural': 7.0,
}

# Pérdidas máximas permitidas (%)
LIMITE_PERDIDAS = {
    'transformadores': 2.0,
    'lineas_bt': 4.0,
    'lineas_mt': 3.0,
    'total_sistema': 10.0,
}

# Factor de potencia mínimo
FP_MINIMO = 0.85

# ============================================================
# UNIDADES Y CONVERSIONES
# ============================================================

CONVERSIONES = {
    'longitud': {
        'm_a_km': 0.001,
        'km_a_m': 1000,
        'ft_a_m': 0.3048,
        'm_a_ft': 3.28084,
        'mi_a_km': 1.60934,
        'km_a_mi': 0.621371,
    },
    'potencia': {
        'kw_a_hp': 1.34102,
        'hp_a_kw': 0.7457,
        'kw_a_mw': 0.001,
        'mw_a_kw': 1000,
        'kva_a_kw': lambda fp: fp,  # requiere factor de potencia
    },
    'tension': {
        'v_a_kv': 0.001,
        'kv_a_v': 1000,
        'v_a_mv': 0.000001,
    },
}
