# db_connector.py — Establishing a secure ODBC connection from Python to SQL Server

import os
import pyodbc
from dotenv import load_dotenv

load_dotenv()


def get_sql_connection():
    """Builds a Windows-authenticated ODBC connection to local SQL Server."""
    driver = os.getenv("ODBC_DRIVER", "ODBC Driver 18 for SQL Server")
    server = os.getenv("SQL_SERVER", "localhost")
    database = os.getenv("SQL_DATABASE", "master")

    # Trusted_Connection=yes uses your Windows login (no hardcoded SQL password needed)
    # TrustServerCertificate=yes prevents SSL self-signed cert errors on local dev laptops
    conn_str = (
        f"DRIVER={{{driver}}};"
        f"SERVER={server};"
        f"DATABASE={database};"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )
    return pyodbc.connect(conn_str, timeout=5)


def test_connection():
    """Runs a lightweight handshake query to verify SQL Server connectivity."""
    try:
        with get_sql_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT @@SERVERNAME AS server_name, DB_NAME() AS current_db;")
            row = cursor.fetchone()
            print(f"Connected successfully! Server: {row.server_name} | Database: {row.current_db}")
            return True

    except pyodbc.Error as err:
        print(f"SQL Server connection failed: {err}")
        return False


if __name__ == "__main__":
    test_connection()
