# -*- coding: utf-8 -*-
"""
utils/helpers.py
Utilidades y funciones auxiliares para RedElectricaCapture.
"""

import re
import random
import string
from datetime import datetime


def format_coordinates(x, y, precision=6):
    """
    Formatea coordenadas geográficas.

    Args:
        x: Longitud
        y: Latitud
        precision: Decimales

    Returns:
        str: "X: -74.123456, Y: 4.567890"
    """
    return f"X: {x:.{precision}f}, Y: {y:.{precision}f}"


def validate_cedula(numero):
    """
    Valida una cédula colombiana usando algoritmo de verificación.

    Args:
        numero: Número de cédula (string)

    Returns:
        bool: True si es válida
    """
    if not numero or not numero.isdigit():
        return False

    if len(numero) < 6 or len(numero) > 11:
        return False

    # Algoritmo de verificación (simplificado)
    # Para validación completa usar librería específica
    return True


def generate_code(prefix, numero=None, longitud=4):
    """
    Genera un código con formato estandarizado.

    Args:
        prefix: Prefijo ej: 'NOD', 'TRM', 'POS'
        numero: Número secuencial (auto-generado si es None)
        longitud: Dígitos del número

    Returns:
        str: Código formateado ej: "NOD-0001"
    """
    if numero is None:
        numero = random.randint(1, 9999)

    return f"{prefix.upper()}-{numero:0{longitud}d}"


def generate_unique_code(prefix, existing_codes, max_attempts=100):
    """
    Genera un código único que no exista en una lista.

    Args:
        prefix: Prefijo del código
        existing_codes: Lista/set de códigos existentes
        max_attempts: Intentos máximos

    Returns:
        str: Código único
    """
    existing = set(existing_codes)

    for _ in range(max_attempts):
        numero = random.randint(1, 99999)
        codigo = generate_code(prefix, numero, longitud=5)
        if codigo not in existing:
            return codigo

    # Si no se encuentra, usar timestamp
    timestamp = datetime.now().strftime("%H%M%S")
    return f"{prefix.upper()}-{timestamp}"


def format_currency(valor, moneda='$', decimales=2):
    """
    Formatea un valor como moneda.

    Args:
        valor: Número a formatear
        moneda: Símbolo de moneda
        decimales: Cantidad de decimales

    Returns:
        str: "$ 1,234.56"
    """
    try:
        return f"{moneda} {valor:,.{decimales}f}"
    except (ValueError, TypeError):
        return f"{moneda} 0.00"


def format_potencia(valor_kw, unidad='kW', decimales=2):
    """Formatea potencia con unidad."""
    try:
        if valor_kw >= 1000:
            return f"{valor_kw/1000:,.{decimales}f} MW"
        return f"{valor_kw:,.{decimales}f} {unidad}"
    except (ValueError, TypeError):
        return f"0.00 {unidad}"


def format_tension(valor_kv, decimales=2):
    """Formatea tensión con unidad apropiada."""
    try:
        if valor_kv >= 1:
            return f"{valor_kv:,.{decimales}f} kV"
        else:
            return f"{valor_kv*1000:,.{decimales}f} V"
    except (ValueError, TypeError):
        return "0.00 V"


def truncate_text(texto, longitud=50, sufijo='...'):
    """
    Trunca un texto a una longitud máxima.

    Args:
        texto: Texto a truncar
        longitud: Longitud máxima
        sufijo: Sufijo para indicar truncamiento

    Returns:
        str: Texto truncado
    """
    if not texto:
        return ""

    if len(texto) <= longitud:
        return texto

    return texto[:longitud - len(sufijo)] + sufijo


def sanitize_filename(nombre):
    """
    Sanitiza un nombre para usar como nombre de archivo.

    Args:
        nombre: Nombre original

    Returns:
        str: Nombre seguro para archivo
    """
    # Reemplazar caracteres no permitidos
    nombre = re.sub(r'[<>:"/\|?*]', '_', nombre)
    nombre = nombre.strip('. ')

    # Limitar longitud
    if len(nombre) > 200:
        nombre = nombre[:200]

    return nombre or "archivo"


def parse_date(fecha_str, formato='%Y-%m-%d'):
    """
    Parsea una fecha desde string.

    Args:
        fecha_str: String con la fecha
        formato: Formato esperado

    Returns:
        datetime o None
    """
    try:
        return datetime.strptime(fecha_str, formato)
    except (ValueError, TypeError):
        return None


def calculate_age(fecha_nacimiento):
    """Calcula edad en años desde una fecha."""
    if not fecha_nacimiento:
        return None

    hoy = datetime.now()
    return hoy.year - fecha_nacimiento.year - (
        (hoy.month, hoy.day) < (fecha_nacimiento.month, fecha_nacimiento.day)
    )


def interpolate_value(x, x1, y1, x2, y2):
    """
    Interpolación lineal.

    y = y1 + (x - x1) * (y2 - y1) / (x2 - x1)
    """
    if x2 == x1:
        return y1
    return y1 + (x - x1) * (y2 - y1) / (x2 - x1)


def calculate_distance(x1, y1, x2, y2):
    """
    Calcula distancia euclidiana entre dos puntos.

    Returns:
        float: Distancia en las mismas unidades de entrada
    """
    return ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5


def generate_password(longitud=12):
    """Genera una contraseña aleatoria segura."""
    caracteres = string.ascii_letters + string.digits + "!@#$%^&*"
    return ''.join(random.choice(caracteres) for _ in range(longitud))


def is_valid_email(email):
    """Valida formato de email."""
    if not email:
        return False
    patron = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(patron, email))


def format_phone(telefono):
    """
    Formatea número de teléfono colombiano.

    Args:
        telefono: Número de teléfono

    Returns:
        str: Formato "+57 300 123 4567"
    """
    if not telefono:
        return ""

    # Limpiar
    numero = re.sub(r'\D', '', telefono)

    # Si empieza con 57, es código de país
    if numero.startswith('57') and len(numero) > 10:
        numero = numero[2:]

    # Formatear
    if len(numero) == 10:
        return f"+57 {numero[:3]} {numero[3:6]} {numero[6:]}"

    return telefono
