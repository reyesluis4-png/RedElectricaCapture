-- ============================================================
-- triggers.sql
-- Triggers y funciones SQL para RedElectricaCapture
-- PostgreSQL/PostGIS
-- ============================================================

-- Función para actualizar fecha_actualizacion automáticamente
CREATE OR REPLACE FUNCTION actualizar_fecha_modificacion()
RETURNS TRIGGER AS $$
BEGIN
    NEW.fecha_actualizacion = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Función para validar que nodo_inicio != nodo_fin en tramos
CREATE OR REPLACE FUNCTION validar_tramo_nodos()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.nodo_inicio_id = NEW.nodo_fin_id THEN
        RAISE EXCEPTION 'El nodo de inicio y fin no pueden ser el mismo';
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Función para calcular longitud desde geometría
CREATE OR REPLACE FUNCTION calcular_longitud_tramo()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.geom IS NOT NULL THEN
        NEW.longitud_m = ST_Length(NEW.geom::geography);
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Función para validar geometría de nodos (debe ser punto)
CREATE OR REPLACE FUNCTION validar_geometria_nodo()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.geom IS NOT NULL AND ST_GeometryType(NEW.geom) != 'ST_Point' THEN
        RAISE EXCEPTION 'La geometría de un nodo debe ser un punto';
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Función para validar geometría de tramos (debe ser linestring)
CREATE OR REPLACE FUNCTION validar_geometria_tramo()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.geom IS NOT NULL AND ST_GeometryType(NEW.geom) NOT IN ('ST_LineString', 'ST_MultiLineString') THEN
        RAISE EXCEPTION 'La geometría de un tramo debe ser una línea';
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Función para actualizar demanda del nodo al conectar cliente
CREATE OR REPLACE FUNCTION actualizar_demanda_nodo()
RETURNS TRIGGER AS $$
BEGIN
    UPDATE nodos_red
    SET demanda_actual_kw = COALESCE(demanda_actual_kw, 0) + COALESCE(NEW.demanda_contratada, 0)
    WHERE id = NEW.nodo_conexion_id;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Función para recalcular demanda al eliminar cliente
CREATE OR REPLACE FUNCTION recalcular_demanda_nodo_eliminar_cliente()
RETURNS TRIGGER AS $$
BEGIN
    UPDATE nodos_red
    SET demanda_actual_kw = GREATEST(0, COALESCE(demanda_actual_kw, 0) - COALESCE(OLD.demanda_contratada, 0))
    WHERE id = OLD.nodo_conexion_id;
    RETURN OLD;
END;
$$ LANGUAGE plpgsql;

-- ============================================================
-- CREACIÓN DE TRIGGERS (ejecutar después de crear las tablas)
-- ============================================================

-- Triggers para nodos_red
CREATE TRIGGER trg_nodos_fecha_mod
    BEFORE UPDATE ON nodos_red
    FOR EACH ROW
    EXECUTE FUNCTION actualizar_fecha_modificacion();

CREATE TRIGGER trg_nodos_validar_geom
    BEFORE INSERT OR UPDATE ON nodos_red
    FOR EACH ROW
    EXECUTE FUNCTION validar_geometria_nodo();

-- Triggers para tramos
CREATE TRIGGER trg_tramos_fecha_mod
    BEFORE UPDATE ON tramos
    FOR EACH ROW
    EXECUTE FUNCTION actualizar_fecha_modificacion();

CREATE TRIGGER trg_tramos_validar_nodos
    BEFORE INSERT OR UPDATE ON tramos
    FOR EACH ROW
    EXECUTE FUNCTION validar_tramo_nodos();

CREATE TRIGGER trg_tramos_calcular_longitud
    BEFORE INSERT OR UPDATE ON tramos
    FOR EACH ROW
    EXECUTE FUNCTION calcular_longitud_tramo();

CREATE TRIGGER trg_tramos_validar_geom
    BEFORE INSERT OR UPDATE ON tramos
    FOR EACH ROW
    EXECUTE FUNCTION validar_geometria_tramo();

-- Triggers para clientes
CREATE TRIGGER trg_clientes_fecha_mod
    BEFORE UPDATE ON clientes
    FOR EACH ROW
    EXECUTE FUNCTION actualizar_fecha_modificacion();

CREATE TRIGGER trg_clientes_actualizar_demanda
    AFTER INSERT ON clientes
    FOR EACH ROW
    EXECUTE FUNCTION actualizar_demanda_nodo();

CREATE TRIGGER trg_clientes_recalcular_demanda
    AFTER DELETE ON clientes
    FOR EACH ROW
    EXECUTE FUNCTION recalcular_demanda_nodo_eliminar_cliente();

-- Triggers para equipos
CREATE TRIGGER trg_equipos_fecha_mod
    BEFORE UPDATE ON equipos
    FOR EACH ROW
    EXECUTE FUNCTION actualizar_fecha_modificacion();

-- Triggers para postes
CREATE TRIGGER trg_postes_fecha_mod
    BEFORE UPDATE ON postes
    FOR EACH ROW
    EXECUTE FUNCTION actualizar_fecha_modificacion();
