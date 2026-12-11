"""Open a connection only. No schema setup or query execution here."""
import os
import sqlite3

from config import SQLSERVER_CONNECTION_ENV


def connect(source):
    if source == "sqlite":
        return sqlite3.connect(":memory:")
    if source == "sqlserver":
        connection_string = os.getenv(SQLSERVER_CONNECTION_ENV)
        if not connection_string:
            raise ValueError(f"Set {SQLSERVER_CONNECTION_ENV} outside the project.")
        try:
            import pyodbc
        except ImportError as exc:
            raise RuntimeError("SQL Server mode requires pyodbc and an ODBC driver.") from exc
        try:
            return pyodbc.connect(connection_string, timeout=5)
        except pyodbc.Error:
            raise RuntimeError("SQL Server connection failed. Check access and driver settings.") from None
    raise ValueError(f"Unsupported database source: {source}")
