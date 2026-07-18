# -*- coding: utf-8 -*-
"""
database/models.py
Modelos de datos para NodoRed, Tramo y Cliente.
"""

from datetime import datetime


class NodoRed:
    """Modelo de datos para nodos de la red eléctrica."""

    def __init__(self, id=None, codigo=None, nombre=None, tipo_nodo=None,
                 nivel_tension=None, estado='operativo', coord_x=None, coord_y=None,
                 geom=None, altura=None, zona=None, capacidad_kva=None,
                 demanda_actual_kw=None, propietario=None, fecha_instalacion=None,
                 observaciones=None, fecha_creacion=None, fecha_actualizacion=None):
        self.id = id
        self.codigo = codigo
        self.nombre = nombre
        self.tipo_nodo = tipo_nodo
        self.nivel_tension = nivel_tension
        self.estado = estado
        self.coord_x = coord_x
        self.coord_y = coord_y
        self.geom = geom
        self.altura = altura
        self.zona = zona
        self.capacidad_kva = capacidad_kva
        self.demanda_actual_kw = demanda_actual_kw
        self.propietario = propietario
        self.fecha_instalacion = fecha_instalacion
        self.observaciones = observaciones
        self.fecha_creacion = fecha_creacion or datetime.now()
        self.fecha_actualizacion = fecha_actualizacion

    def to_dict(self):
        return {k: v for k, v in self.__dict__.items() if not k.startswith('_')}

    @classmethod
    def from_db_row(cls, row):
        return cls(**row)


class Tramo:
    """Modelo de datos para tramos de la red eléctrica."""

    def __init__(self, id=None, codigo=None, nodo_inicio_id=None, nodo_fin_id=None,
                 tipo_conductor=None, calibre=None, configuracion_fases='trifasico',
                 longitud_m=None, tension_kv=None, corriente_a=None,
                 factor_potencia=0.9, temperatura_c=75, tipo_instalacion='aerea',
                 estado='operativo', caida_tension_v=None, caida_tension_porcentaje=None,
                 perdidas_kw=None, resistencia_ohm=None, reactancia_ohm=None,
                 geom=None, observaciones=None, fecha_creacion=None, fecha_actualizacion=None):
        self.id = id
        self.codigo = codigo
        self.nodo_inicio_id = nodo_inicio_id
        self.nodo_fin_id = nodo_fin_id
        self.tipo_conductor = tipo_conductor
        self.calibre = calibre
        self.configuracion_fases = configuracion_fases
        self.longitud_m = longitud_m
        self.tension_kv = tension_kv
        self.corriente_a = corriente_a
        self.factor_potencia = factor_potencia
        self.temperatura_c = temperatura_c
        self.tipo_instalacion = tipo_instalacion
        self.estado = estado
        self.caida_tension_v = caida_tension_v
        self.caida_tension_porcentaje = caida_tension_porcentaje
        self.perdidas_kw = perdidas_kw
        self.resistencia_ohm = resistencia_ohm
        self.reactancia_ohm = reactancia_ohm
        self.geom = geom
        self.observaciones = observaciones
        self.fecha_creacion = fecha_creacion or datetime.now()
        self.fecha_actualizacion = fecha_actualizacion

    def to_dict(self):
        return {k: v for k, v in self.__dict__.items() if not k.startswith('_')}

    @classmethod
    def from_db_row(cls, row):
        return cls(**row)


class Cliente:
    """Modelo de datos para clientes/usuarios."""

    def __init__(self, id=None, codigo=None, tipo_identificacion='cedula',
                 numero_identificacion=None, nombres=None, apellidos=None,
                 tipo_cliente='residencial', tarifa='residencial',
                 direccion=None, telefono=None, email=None,
                 nodo_conexion_id=None, fase_conexion='monofasico',
                 demanda_contratada=None, factor_potencia=0.9,
                 numero_medidor=None, cuenta_contrato=None,
                 estado_servicio='activo', direccion_instalacion=None,
                 observaciones=None, fecha_creacion=None, fecha_actualizacion=None):
        self.id = id
        self.codigo = codigo
        self.tipo_identificacion = tipo_identificacion
        self.numero_identificacion = numero_identificacion
        self.nombres = nombres
        self.apellidos = apellidos
        self.tipo_cliente = tipo_cliente
        self.tarifa = tarifa
        self.direccion = direccion
        self.telefono = telefono
        self.email = email
        self.nodo_conexion_id = nodo_conexion_id
        self.fase_conexion = fase_conexion
        self.demanda_contratada = demanda_contratada
        self.factor_potencia = factor_potencia
        self.numero_medidor = numero_medidor
        self.cuenta_contrato = cuenta_contrato
        self.estado_servicio = estado_servicio
        self.direccion_instalacion = direccion_instalacion
        self.observaciones = observaciones
        self.fecha_creacion = fecha_creacion or datetime.now()
        self.fecha_actualizacion = fecha_actualizacion

    def nombre_completo(self):
        return f"{self.nombres or ''} {self.apellidos or ''}".strip()

    def to_dict(self):
        return {k: v for k, v in self.__dict__.items() if not k.startswith('_')}

    @classmethod
    def from_db_row(cls, row):
        return cls(**row)
