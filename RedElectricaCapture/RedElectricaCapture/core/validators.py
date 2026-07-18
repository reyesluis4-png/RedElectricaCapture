# -*- coding: utf-8 -*-
"""
core/validators.py
Validaciones de datos para el sistema RedElectricaCapture.
"""

import re


class DataValidator:
    """
    Clase de validaciones para datos de entrada del sistema.
    """

    @staticmethod
    def validar_email(email):
        """Valida formato de correo electrónico."""
        if not email:
            return True  # Opcional
        patron = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(patron, email))

    @staticmethod
    def validar_cedula(numero):
        """Valida que la cédula sea numérica."""
        if not numero:
            return False
        return numero.isdigit() and len(numero) >= 5

    @staticmethod
    def validar_nit(numero):
        """Valida formato de NIT (numérico, puede incluir dígito de verificación)."""
        if not numero:
            return False
        # Permite formato: 123456789 o 123456789-0
        patron = r'^\d{6,12}(-\d{1})?$'
        return bool(re.match(patron, numero))

    @staticmethod
    def validar_telefono(telefono):
        """Valida formato de teléfono."""
        if not telefono:
            return True  # Opcional
        # Permite: +573001234567, 3001234567, (601) 123-4567
        patron = r'^[+]?[\d\s\-\(\)]{7,20}$'
        return bool(re.match(patron, telefono))

    @staticmethod
    def validar_coordenada(coord, min_val, max_val):
        """Valida que una coordenada esté dentro del rango."""
        try:
            valor = float(coord)
            return min_val <= valor <= max_val
        except (ValueError, TypeError):
            return False

    @staticmethod
    def validar_codigo(codigo, prefijo_esperado=None):
        """
        Valida formato de código.

        Args:
            codigo: Código a validar
            prefijo_esperado: Prefijo esperado ej: 'NOD', 'TRM', 'POS'
        """
        if not codigo or len(codigo) < 3:
            return False

        # Formato: XXX-001, XXX001, etc.
        patron = r'^[A-Z]{2,6}[-]?\d{1,6}$'
        if not re.match(patron, codigo.upper()):
            return False

        if prefijo_esperado:
            return codigo.upper().startswith(prefijo_esperado.upper())

        return True

    @staticmethod
    def validar_rango(valor, minimo, maximo, permitir_none=True):
        """Valida que un valor numérico esté dentro de un rango."""
        if valor is None:
            return permitir_none
        try:
            num = float(valor)
            return minimo <= num <= maximo
        except (ValueError, TypeError):
            return False

    @staticmethod
    def validar_no_vacio(valor, campo_nombre="Campo"):
        """Valida que un valor no esté vacío."""
        if valor is None:
            return False, f"{campo_nombre} es obligatorio"
        if isinstance(valor, str) and not valor.strip():
            return False, f"{campo_nombre} no puede estar vacío"
        return True, ""

    @classmethod
    def validar_nodo(cls, datos):
        """
        Valida datos completos de un nodo.

        Args:
            datos: dict con los campos del nodo

        Returns:
            tuple: (bool, list) - (válido, lista de errores)
        """
        errores = []

        ok, msg = cls.validar_no_vacio(datos.get('codigo'), "Código")
        if not ok:
            errores.append(msg)
        elif not cls.validar_codigo(datos.get('codigo')):
            errores.append("Código: formato inválido (ej: NOD-001)")

        ok, msg = cls.validar_no_vacio(datos.get('nombre'), "Nombre")
        if not ok:
            errores.append(msg)

        if not cls.validar_coordenada(datos.get('coord_x'), -180, 180):
            errores.append("Coordenada X fuera de rango (-180 a 180)")

        if not cls.validar_coordenada(datos.get('coord_y'), -90, 90):
            errores.append("Coordenada Y fuera de rango (-90 a 90)")

        if datos.get('email') and not cls.validar_email(datos['email']):
            errores.append("Email: formato inválido")

        return len(errores) == 0, errores

    @classmethod
    def validar_tramo(cls, datos):
        """Valida datos completos de un tramo."""
        errores = []

        ok, msg = cls.validar_no_vacio(datos.get('codigo'), "Código")
        if not ok:
            errores.append(msg)

        if datos.get('nodo_inicio_id') == datos.get('nodo_fin_id'):
            errores.append("Nodo de inicio y fin no pueden ser el mismo")

        if not cls.validar_rango(datos.get('longitud_m'), 0.1, 50000):
            errores.append("Longitud debe estar entre 0.1 y 50,000 metros")

        if not cls.validar_rango(datos.get('tension_kv'), 0.1, 500):
            errores.append("Tensión fuera de rango (0.1 - 500 kV)")

        if not cls.validar_rango(datos.get('factor_potencia'), 0.5, 1.0):
            errores.append("Factor de potencia debe estar entre 0.5 y 1.0")

        return len(errores) == 0, errores

    @classmethod
    def validar_cliente(cls, datos):
        """Valida datos completos de un cliente."""
        errores = []

        ok, msg = cls.validar_no_vacio(datos.get('nombres'), "Nombres")
        if not ok:
            errores.append(msg)

        ok, msg = cls.validar_no_vacio(datos.get('numero_identificacion'), "Identificación")
        if not ok:
            errores.append(msg)

        tipo_id = datos.get('tipo_identificacion', 'cedula')
        if tipo_id == 'cedula' and not cls.validar_cedula(datos.get('numero_identificacion')):
            errores.append("Cédula: debe ser numérica y tener al menos 5 dígitos")
        elif tipo_id == 'nit' and not cls.validar_nit(datos.get('numero_identificacion')):
            errores.append("NIT: formato inválido")

        if datos.get('email') and not cls.validar_email(datos['email']):
            errores.append("Email: formato inválido")

        if datos.get('telefono') and not cls.validar_telefono(datos['telefono']):
            errores.append("Teléfono: formato inválido")

        return len(errores) == 0, errores
