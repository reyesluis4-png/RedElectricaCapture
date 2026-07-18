-- ============================================================
-- schema.sql
-- Esquema base de RedElectricaCapture (PostgreSQL / PostGIS)
-- Derivado de database/models.py, los diálogos y database/triggers.sql
-- SRID 4326 (coincide con layer_manager.py)
--
-- ORDEN DE INSTALACIÓN:
--   1) psql -d <bd> -f schema.sql
--   2) psql -d <bd> -f triggers.sql   (crea funciones y triggers)
-- ============================================================

CREATE EXTENSION IF NOT EXISTS postgis;

-- ------------------------------------------------------------
-- NODOS DE RED  (punto)
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS nodos_red (
    id                  SERIAL PRIMARY KEY,
    codigo              VARCHAR(50)  NOT NULL UNIQUE,
    nombre              VARCHAR(150),
    tipo_nodo           VARCHAR(50),
    nivel_tension       NUMERIC(10,2),
    estado              VARCHAR(30)  DEFAULT 'operativo',
    coord_x             DOUBLE PRECISION,
    coord_y             DOUBLE PRECISION,
    geom                geometry(Point, 4326),
    altura              NUMERIC(8,2),
    zona                VARCHAR(100),
    capacidad_kva       NUMERIC(12,2),
    demanda_actual_kw   NUMERIC(12,2) DEFAULT 0,
    propietario         VARCHAR(150),
    fecha_instalacion   DATE,
    observaciones       TEXT,
    fecha_creacion      TIMESTAMP DEFAULT now(),
    fecha_actualizacion TIMESTAMP
);

-- ------------------------------------------------------------
-- TRAMOS  (línea) — conecta dos nodos
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS tramos (
    id                       SERIAL PRIMARY KEY,
    codigo                   VARCHAR(50) NOT NULL UNIQUE,
    nodo_inicio_id           INTEGER REFERENCES nodos_red(id) ON DELETE RESTRICT,
    nodo_fin_id              INTEGER REFERENCES nodos_red(id) ON DELETE RESTRICT,
    tipo_conductor           VARCHAR(50),
    calibre                  VARCHAR(30),
    configuracion_fases      VARCHAR(30),
    longitud_m               NUMERIC(12,2),
    tension_kv               NUMERIC(10,2),
    corriente_a              NUMERIC(10,2),
    factor_potencia          NUMERIC(4,3),
    temperatura_c            NUMERIC(6,2),
    tipo_instalacion         VARCHAR(50),
    estado                   VARCHAR(30) DEFAULT 'operativo',
    caida_tension_v          NUMERIC(12,3),
    caida_tension_porcentaje NUMERIC(6,3),
    perdidas_kw              NUMERIC(12,3),
    resistencia_ohm          NUMERIC(12,4),
    reactancia_ohm           NUMERIC(12,4),
    geom                     geometry(LineString, 4326),
    observaciones            TEXT,
    fecha_creacion           TIMESTAMP DEFAULT now(),
    fecha_actualizacion      TIMESTAMP
);

-- ------------------------------------------------------------
-- EQUIPOS  (transformadores, interruptores, etc.) — asociados a un nodo
-- geom es opcional (nullable) para mostrarlos en el mapa si se desea.
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS equipos (
    id                    SERIAL PRIMARY KEY,
    codigo                VARCHAR(50) UNIQUE,
    tipo_equipo           VARCHAR(50),
    tipo_transformador    VARCHAR(50),
    capacidad_kva         NUMERIC(12,2),
    tension_nominal_kv    NUMERIC(10,2),
    relacion_tension      VARCHAR(30),
    impedancia_porc       NUMERIC(6,3),
    corriente_nominal_a   NUMERIC(10,2),
    capacidad_ruptura_mva NUMERIC(12,2),
    conexion              VARCHAR(30),
    nodo_id               INTEGER REFERENCES nodos_red(id) ON DELETE SET NULL,
    estado                VARCHAR(30) DEFAULT 'operativo',
    fecha_instalacion     DATE,
    observaciones         TEXT,
    geom                  geometry(Point, 4326),
    fecha_creacion        TIMESTAMP DEFAULT now(),
    fecha_actualizacion   TIMESTAMP
);

-- ------------------------------------------------------------
-- POSTES  (infraestructura física) — asociados a un nodo
-- geom opcional (nullable).
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS postes (
    id                  SERIAL PRIMARY KEY,
    codigo              VARCHAR(50) NOT NULL UNIQUE,
    altura              NUMERIC(6,2),
    material            VARCHAR(50),
    diametro_sup_cm     NUMERIC(6,2),
    diametro_inf_cm     NUMERIC(6,2),
    carga_maxima        NUMERIC(10,2),
    nodo_id             INTEGER REFERENCES nodos_red(id) ON DELETE SET NULL,
    estado              VARCHAR(30) DEFAULT 'operativo',
    observaciones       TEXT,
    geom                geometry(Point, 4326),
    fecha_creacion      TIMESTAMP DEFAULT now(),
    fecha_actualizacion TIMESTAMP
);

-- ------------------------------------------------------------
-- CLIENTES  (puntos de conexión) — conectados a un nodo
-- geom opcional (nullable).
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS clientes (
    id                    SERIAL PRIMARY KEY,
    codigo                VARCHAR(50) NOT NULL UNIQUE,
    tipo_identificacion   VARCHAR(30),
    numero_identificacion VARCHAR(50),
    nombres               VARCHAR(150),
    apellidos             VARCHAR(150),
    tipo_cliente          VARCHAR(50),
    tarifa                VARCHAR(50),
    direccion             VARCHAR(250),
    telefono              VARCHAR(50),
    email                 VARCHAR(150),
    nodo_conexion_id      INTEGER REFERENCES nodos_red(id) ON DELETE SET NULL,
    fase_conexion         VARCHAR(20),
    demanda_contratada    NUMERIC(12,2),
    factor_potencia       NUMERIC(4,3),
    numero_medidor        VARCHAR(50),
    cuenta_contrato       VARCHAR(50),
    estado_servicio       VARCHAR(30) DEFAULT 'activo',
    direccion_instalacion VARCHAR(250),
    observaciones         TEXT,
    geom                  geometry(Point, 4326),
    fecha_creacion        TIMESTAMP DEFAULT now(),
    fecha_actualizacion   TIMESTAMP
);

-- ------------------------------------------------------------
-- ÍNDICES
-- ------------------------------------------------------------
-- Espaciales (GIST)
CREATE INDEX IF NOT EXISTS idx_nodos_geom     ON nodos_red USING GIST (geom);
CREATE INDEX IF NOT EXISTS idx_tramos_geom    ON tramos    USING GIST (geom);
CREATE INDEX IF NOT EXISTS idx_equipos_geom   ON equipos   USING GIST (geom);
CREATE INDEX IF NOT EXISTS idx_postes_geom    ON postes    USING GIST (geom);
CREATE INDEX IF NOT EXISTS idx_clientes_geom  ON clientes  USING GIST (geom);

-- Claves foráneas
CREATE INDEX IF NOT EXISTS idx_tramos_nodo_ini ON tramos   (nodo_inicio_id);
CREATE INDEX IF NOT EXISTS idx_tramos_nodo_fin ON tramos   (nodo_fin_id);
CREATE INDEX IF NOT EXISTS idx_equipos_nodo    ON equipos  (nodo_id);
CREATE INDEX IF NOT EXISTS idx_postes_nodo     ON postes   (nodo_id);
CREATE INDEX IF NOT EXISTS idx_clientes_nodo   ON clientes (nodo_conexion_id);

-- ============================================================
-- Después de este archivo, ejecutar triggers.sql
-- ============================================================
