import os
from dotenv import load_dotenv

try:
    import pyodbc
except ImportError:
    pyodbc = None

load_dotenv()


def get_sql_connection():
    """Builds a Windows-authenticated ODBC connection to local SQL Server."""
    if pyodbc is None:
        raise RuntimeError("pyodbc is not installed in this environment (Cloud Demo Mode).")

    driver = os.getenv("ODBC_DRIVER", "ODBC Driver 18 for SQL Server")
    server = os.getenv("SQL_SERVER", "localhost")
    database = os.getenv("SQL_DATABASE", "master")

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
    except Exception as err:
        print(f"SQL Server connection failed: {err}")
        return False


if __name__ == "__main__":
    test_connection()
