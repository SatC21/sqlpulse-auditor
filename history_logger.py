# history_logger.py — Archiving live audit snapshots into SQL Server & analyzing with pandas

import pandas as pd
from db_connector import get_sql_connection
from live_audit import fetch_live_databases
from subtask_2_1 import safe_evaluate_database

CREATE_LOG_TABLE_SQL = """
IF OBJECT_ID('dbo.SQLPulseAuditHistory', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.SQLPulseAuditHistory (
        AuditID INT IDENTITY(1,1) PRIMARY KEY,
        AuditTimestamp DATETIME2 DEFAULT SYSDATETIME(),
        ServerName SYSNAME,
        DatabaseName SYSNAME,
        RecoveryModel NVARCHAR(20),
        SizeMB INT,
        HoursSinceBackup INT NULL,
        Status NVARCHAR(20),
        Reason NVARCHAR(255)
    );
END
"""

INSERT_AUDIT_SQL = """
INSERT INTO dbo.SQLPulseAuditHistory
    (ServerName, DatabaseName, RecoveryModel, SizeMB, HoursSinceBackup, Status, Reason)
VALUES
    (@@SERVERNAME, ?, ?, ?, ?, ?, ?);
"""


def save_audit_to_sql(results):
    """Creates the history table if needed and inserts each audit verdict safely."""
    with get_sql_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(CREATE_LOG_TABLE_SQL)

        for item in results:
            # Parameterized tuple (?) prevents SQL injection and maps Python None -> SQL NULL
            params = (
                item["name"],
                item["recovery_model"],
                item["size_mb"],
                item["hours_since_backup"],
                item["status"],
                item["reason"],
            )
            cursor.execute(INSERT_AUDIT_SQL, params)

        conn.commit()  # Commits the transaction permanently to SQL Server
    print(f"Successfully inserted {len(results)} audit row(s) into dbo.SQLPulseAuditHistory.")


def read_history_with_pandas():
    """Reads recent audit history into a pandas DataFrame for summary reporting."""
    query = """
    SELECT TOP 12
        AuditID,
        FORMAT(AuditTimestamp, 'yyyy-MM-dd HH:mm:ss') AS AuditTime,
        DatabaseName,
        SizeMB,
        HoursSinceBackup,
        Status
    FROM dbo.SQLPulseAuditHistory
    ORDER BY AuditID DESC;
    """
    with get_sql_connection() as conn:
        df = pd.read_sql(query, conn)

    print("\n=== Latest Audit History (via pandas DataFrame) ===")
    print(df.to_string(index=False))

    print("\n=== Status Breakdown Count ===")
    print(df["Status"].value_counts().to_string())


def main():
    live_dbs = fetch_live_databases()
    results = [safe_evaluate_database(db) for db in live_dbs]

    save_audit_to_sql(results)
    read_history_with_pandas()


if __name__ == "__main__":
    main()
