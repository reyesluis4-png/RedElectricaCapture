# -*- coding: utf-8 -*-
"""
database/connection.py
Conexión a PostgreSQL/PostGIS con patrón Singleton.
"""

import psycopg2
from psycopg2.extras import RealDictCursor
from psycopg2.pool import ThreadedConnectionPool


class DatabaseConnection:
    """
    Gestor de conexión a PostgreSQL/PostGIS.
    Implementa patrón Singleton para reutilizar la conexión.
    """

    _instance = None
    _pool = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super(DatabaseConnection, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self, host='localhost', port='5432', database='red_electrica',
                 user='postgres', password='', schema='public', ssl=False):
        if self._initialized:
            return

        self.host = host
        self.port = int(port) if port else 5432
        self.database = database
        self.user = user
        self.password = password
        self.schema = schema
        self.ssl = ssl
        self._conn = None
        self._initialized = True

    def connect(self):
        """Establece la conexión a la base de datos."""
        if self._conn is not None and not self._conn.closed:
            return self._conn

        try:
            self._conn = psycopg2.connect(
                host=self.host,
                port=self.port,
                database=self.database,
                user=self.user,
                password=self.password,
                sslmode='require' if self.ssl else 'prefer',
                options=f'-c search_path={self.schema}'
            )
            self._conn.autocommit = False
            return self._conn
        except psycopg2.Error as e:
            raise ConnectionError(f"Error conectando a PostgreSQL: {e}")

    def test_connection(self):
        """Prueba la conexión y retorna True si es exitosa."""
        try:
            conn = self.connect()
            with conn.cursor() as cur:
                cur.execute("SELECT version(), PostGIS_Version()")
                row = cur.fetchone()
                return True
        except Exception:
            return False

    def execute_query(self, query, params=None):
        """
        Ejecuta una consulta SELECT y retorna resultados como lista de diccionarios.
        """
        conn = self.connect()
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(query, params)
            if cur.description:
                return [dict(row) for row in cur.fetchall()]
            return []

    def execute_command(self, query, params=None):
        """
        Ejecuta un comando INSERT/UPDATE/DELETE.
        Retorna el número de filas afectadas.
        """
        conn = self.connect()
        with conn.cursor() as cur:
            cur.execute(query, params)
            conn.commit()
            return cur.rowcount

    def execute_many(self, query, params_list):
        """Ejecuta una consulta con múltiples parámetros (batch insert)."""
        conn = self.connect()
        with conn.cursor() as cur:
            cur.executemany(query, params_list)
            conn.commit()
            return cur.rowcount

    def get_cursor(self):
        """Retorna un cursor para operaciones manuales."""
        conn = self.connect()
        return conn.cursor(cursor_factory=RealDictCursor)

    def commit(self):
        """Confirma la transacción actual."""
        if self._conn and not self._conn.closed:
            self._conn.commit()

    def rollback(self):
        """Revierte la transacción actual."""
        if self._conn and not self._conn.closed:
            self._conn.rollback()

    def close(self):
        """Cierra la conexión."""
        if self._conn and not self._conn.closed:
            self._conn.close()
            self._conn = None

    def __del__(self):
        self.close()
