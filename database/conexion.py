"""Clase de conexión a MySQL con soporte explícito para transacciones atómicas."""

from __future__ import annotations

from contextlib import contextmanager
from typing import Any, Callable, Iterable, Sequence, TypeVar

import mysql.connector
from mysql.connector import Error as MySQLError

from config import DB_CONFIG, DbConfig

T = TypeVar("T")


class DatabaseError(Exception):
    """Error controlado de base de datos con mensaje legible para el usuario."""


class DatabaseConnection:
    """Administra conexiones, llamadas a procedimientos almacenados y transacciones."""

    def __init__(self, db_config: DbConfig = DB_CONFIG) -> None:
        self._config = db_config

    def _crear_conexion(self, autocommit: bool = True):
        return mysql.connector.connect(
            host=self._config.host,
            port=self._config.port,
            user=self._config.user,
            password=self._config.password,
            database=self._config.database,
            charset="utf8mb4",
            collation="utf8mb4_unicode_ci",
            autocommit=autocommit,
        )

    @contextmanager
    def _conexion(self, autocommit: bool = True):
        conn = None
        try:
            conn = self._crear_conexion(autocommit=autocommit)
            yield conn
        except MySQLError as exc:
            raise DatabaseError(self._formatear_error_mysql(exc)) from exc
        finally:
            if conn is not None and conn.is_connected():
                conn.close()

    @staticmethod
    def _formatear_error_mysql(exc: MySQLError) -> str:
        """Extrae un mensaje claro desde errores MySQL o SIGNAL SQLSTATE '45000'."""
        msg = getattr(exc, "msg", None) or str(exc)
        return msg.strip()

    @staticmethod
    def _extraer_filas(cursor) -> list[dict[str, Any]]:
        filas: list[dict[str, Any]] = []
        for result in cursor.stored_results():
            cols = list(result.column_names)
            for row in result.fetchall():
                filas.append(dict(zip(cols, row)))
        return filas

    def probar_conexion(self) -> bool:
        """Verifica si la base de datos responde correctamente."""
        with self._conexion() as conn:
            return conn.is_connected()

    def consultar_procedimiento(
        self, nombre_sp: str, params: Sequence[Any] = ()
    ) -> list[dict[str, Any]]:
        """Ejecuta un procedimiento de lectura y retorna una lista de diccionarios."""
        with self._conexion(autocommit=True) as conn:
            cursor = conn.cursor()
            try:
                cursor.callproc(nombre_sp, list(params))
                return self._extraer_filas(cursor)
            finally:
                cursor.close()

    def ejecutar_procedimiento(
        self, nombre_sp: str, params: Sequence[Any] = ()
    ) -> list[Any]:
        """Ejecuta un procedimiento con su propia transacción interna y retorna sus args."""
        with self._conexion(autocommit=True) as conn:
            cursor = conn.cursor()
            try:
                resultado = cursor.callproc(nombre_sp, list(params))
                return list(resultado)
            finally:
                cursor.close()

    def ejecutar_transaccion(self, operacion: Callable[[Any], T]) -> T:
        """Ejecuta múltiples procedimientos dentro de una única transacción atómica.

        En MySQL las transacciones no se anidan; por ello los procedimientos llamados
        dentro de `operacion` no deben invocar START TRANSACTION ni COMMIT.
        Si todo finaliza sin errores se ejecuta COMMIT; ante cualquier fallo, ROLLBACK.
        """
        conn = None
        try:
            conn = self._crear_conexion(autocommit=False)
            conn.start_transaction()
            tx_session = TransaccionSession(conn)
            resultado = operacion(tx_session)
            conn.commit()
            return resultado
        except DatabaseError:
            if conn is not None and conn.is_connected():
                conn.rollback()
            raise
        except MySQLError as exc:
            if conn is not None and conn.is_connected():
                conn.rollback()
            raise DatabaseError(self._formatear_error_mysql(exc)) from exc
        except Exception:
            if conn is not None and conn.is_connected():
                conn.rollback()
            raise
        finally:
            if conn is not None and conn.is_connected():
                conn.close()


class TransaccionSession:
    """Contexto de ejecución sobre una transacción abierta en MySQL."""

    def __init__(self, conn) -> None:
        self._conn = conn

    def llamar_procedimiento(
        self, nombre_sp: str, params: Iterable[Any] = ()
    ) -> list[Any]:
        cursor = self._conn.cursor()
        try:
            resultado = cursor.callproc(nombre_sp, list(params))
            return list(resultado)
        finally:
            cursor.close()

    def consultar_procedimiento(
        self, nombre_sp: str, params: Iterable[Any] = ()
    ) -> list[dict[str, Any]]:
        cursor = self._conn.cursor()
        try:
            cursor.callproc(nombre_sp, list(params))
            return DatabaseConnection._extraer_filas(cursor)
        finally:
            cursor.close()
