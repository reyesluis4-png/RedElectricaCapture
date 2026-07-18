# -*- coding: utf-8 -*-
"""
core/electric_calcs.py
Cálculos eléctricos para redes de distribución.
"""

import math
from ..config import Config


class ElectricCalculations:
    """
    Motor de cálculos eléctricos para análisis de red.

    Incluye:
    - Caída de tensión
    - Pérdidas por efecto Joule
    - Balance de carga
    - Cortocircuito (básico)
    - Factor de potencia
    """

    FRECUENCIA = Config.FRECUENCIA  # Hz

    @staticmethod
    def calcular_resistencia(material, area_mm2, longitud_m, temperatura_c=75):
        """
        Calcula la resistencia de un conductor.

        R = ρ * (L/A) * [1 + α * (T - 20)]

        Args:
            material: 'cobre', 'aluminio', 'acero'
            area_mm2: Sección transversal en mm²
            longitud_m: Longitud en metros
            temperatura_c: Temperatura de operación en °C

        Returns:
            float: Resistencia en ohmios (Ω)
        """
        rho_20 = Config.RESISTIVIDAD.get(material, 0.0282)
        alpha = Config.ALPHA_TEMPERATURA.get(material, 0.00403)

        rho_temp = rho_20 * (1 + alpha * (temperatura_c - 20))
        resistencia = rho_temp * (longitud_m / 1000) / area_mm2

        return resistencia

    @staticmethod
    def calcular_reactancia(tipo_conductor, area_mm2, longitud_m):
        """
        Calcula la reactancia inductiva aproximada.

        Args:
            tipo_conductor: Tipo de conductor (afecta la reactancia)
            area_mm2: Sección transversal en mm²
            longitud_m: Longitud en metros

        Returns:
            float: Reactancia en ohmios (Ω)
        """
        # Reactancia típica en Ω/km según tipo y calibre
        if 'subterraneo' in tipo_conductor or 'aislado' in tipo_conductor:
            reactancia_km = 0.12
        elif area_mm2 < 50:
            reactancia_km = 0.38
        elif area_mm2 < 120:
            reactancia_km = 0.35
        elif area_mm2 < 240:
            reactancia_km = 0.33
        else:
            reactancia_km = 0.30

        return reactancia_km * (longitud_m / 1000)

    @classmethod
    def calcular_caida_tension(cls, tension_kv, corriente_a, fp, resistencia_ohm,
                                reactancia_ohm, configuracion='trifasico'):
        """
        Calcula la caída de tensión en un tramo.

        ΔV = I * (R*cosφ + X*sinφ) * factor_config

        Args:
            tension_kv: Tensión nominal en kV
            corriente_a: Corriente en amperios
            fp: Factor de potencia (0-1)
            resistencia_ohm: Resistencia total del tramo
            reactancia_ohm: Reactancia total del tramo
            configuracion: 'monofasico', 'bifasico', 'trifasico'

        Returns:
            dict: {'caida_v': float, 'caida_porcentaje': float}
        """
        if corriente_a <= 0 or tension_kv <= 0:
            return {'caida_v': 0.0, 'caida_porcentaje': 0.0}

        angulo_phi = math.acos(fp)

        # Factor según configuración
        if configuracion == 'trifasico':
            factor = math.sqrt(3)
        elif configuracion == 'bifasico':
            factor = 2.0
        else:  # monofasico
            factor = 1.0

        caida_v = corriente_a * (resistencia_ohm * fp + reactancia_ohm * math.sin(angulo_phi)) * factor
        caida_porcentaje = (caida_v / (tension_kv * 1000)) * 100

        return {
            'caida_v': round(caida_v, 2),
            'caida_porcentaje': round(caida_porcentaje, 2)
        }

    @classmethod
    def calcular_perdidas(cls, corriente_a, resistencia_ohm, configuracion='trifasico'):
        """
        Calcula las pérdidas por efecto Joule.

        P = n * I² * R

        Args:
            corriente_a: Corriente en amperios
            resistencia_ohm: Resistencia total
            configuracion: 'monofasico', 'bifasico', 'trifasico'

        Returns:
            float: Pérdidas en kW
        """
        if corriente_a <= 0:
            return 0.0

        if configuracion == 'trifasico':
            n = 3
        elif configuracion == 'bifasico':
            n = 2
        else:
            n = 1

        perdidas_w = n * (corriente_a ** 2) * resistencia_ohm
        return round(perdidas_w / 1000, 4)

    @staticmethod
    def calcular_corriente(potencia_kw, tension_kv, fp=0.9, configuracion='trifasico'):
        """
        Calcula la corriente nominal.

        I = P / (√3 * V * fp)  (trifásico)

        Args:
            potencia_kw: Potencia en kW
            tension_kv: Tensión en kV
            fp: Factor de potencia
            configuracion: Tipo de sistema

        Returns:
            float: Corriente en amperios
        """
        if potencia_kw <= 0 or tension_kv <= 0 or fp <= 0:
            return 0.0

        if configuracion == 'trifasico':
            corriente = (potencia_kw * 1000) / (math.sqrt(3) * tension_kv * 1000 * fp)
        else:
            corriente = (potencia_kw * 1000) / (tension_kv * 1000 * fp)

        return round(corriente, 1)

    @staticmethod
    def calcular_potencia_aparente(potencia_activa_kw, fp):
        """Calcula la potencia aparente en kVA."""
        if fp <= 0 or fp > 1:
            return 0.0
        return round(potencia_activa_kw / fp, 2)

    @staticmethod
    def calcular_potencia_reactiva(potencia_activa_kw, fp):
        """Calcula la potencia reactiva en kVAR."""
        if fp <= 0 or fp > 1:
            return 0.0
        potencia_aparente = potencia_activa_kw / fp
        potencia_reactiva = math.sqrt(potencia_aparente**2 - potencia_activa_kw**2)
        return round(potencia_reactiva, 2)

    @classmethod
    def analizar_tramo_completo(cls, tension_kv, corriente_a, fp, material,
                                 area_mm2, longitud_m, temperatura_c, tipo_conductor,
                                 configuracion='trifasico'):
        """
        Realiza el análisis completo de un tramo.

        Returns:
            dict: Resultados completos del análisis
        """
        resistencia = cls.calcular_resistencia(material, area_mm2, longitud_m, temperatura_c)
        reactancia = cls.calcular_reactancia(tipo_conductor, area_mm2, longitud_m)
        impedancia = math.sqrt(resistencia**2 + reactancia**2)

        caida = cls.calcular_caida_tension(tension_kv, corriente_a, fp, resistencia, reactancia, configuracion)
        perdidas = cls.calcular_perdidas(corriente_a, resistencia, configuracion)

        return {
            'resistencia_ohm': round(resistencia, 4),
            'reactancia_ohm': round(reactancia, 4),
            'impedancia_ohm': round(impedancia, 4),
            'caida_tension_v': caida['caida_v'],
            'caida_tension_porcentaje': caida['caida_porcentaje'],
            'perdidas_kw': perdidas,
        }

    @staticmethod
    def verificar_capacidad_conductor(corriente_a, capacidad_maxima_a):
        """
        Verifica si el conductor soporta la corriente.

        Returns:
            dict: {'ok': bool, 'carga_porcentaje': float, 'mensaje': str}
        """
        if capacidad_maxima_a <= 0:
            return {'ok': False, 'carga_porcentaje': 0, 'mensaje': 'Capacidad no definida'}

        carga_pct = (corriente_a / capacidad_maxima_a) * 100

        if carga_pct > 100:
            return {'ok': False, 'carga_porcentaje': round(carga_pct, 1),
                    'mensaje': f'CONDUCTOR SOBRECARGADO ({carga_pct:.1f}%)'}
        elif carga_pct > 80:
            return {'ok': True, 'carga_porcentaje': round(carga_pct, 1),
                    'mensaje': f'Carga elevada ({carga_pct:.1f}%)'}
        else:
            return {'ok': True, 'carga_porcentaje': round(carga_pct, 1),
                    'mensaje': f'Carga normal ({carga_pct:.1f}%)'}
