# live_audit.py — Querying real SQL Server DMVs and running SQLPulse SLA audit

from db_connector import get_sql_connection
from subtask_2_1 import safe_evaluate_database
from file_ops import export_to_csv

DMV_QUERY = """
SELECT
    d.name AS db_name,
    d.recovery_model_desc AS recovery_model,
    CAST(SUM(mf.size) * 8.0 / 1024 AS INT) AS size_mb,
    DATEDIFF(HOUR, MAX(b.backup_finish_date), GETDATE()) AS hours_since_backup,
    CASE WHEN d.state_desc = 'ONLINE' THEN 1 ELSE 0 END AS is_online
FROM sys.databases d
LEFT JOIN sys.master_files mf
    ON d.database_id = mf.database_id
LEFT JOIN msdb.dbo.backupset b
    ON d.name = b.database_name
    AND b.type = 'D'  -- Full database backups only
WHERE d.name <> 'tempdb'  -- tempdb is recreated on every restart and never backed up
GROUP BY d.name, d.recovery_model_desc, d.state_desc
ORDER BY d.name;
"""


def fetch_live_databases():
    """Queries SQL Server DMVs and returns a list of database dictionaries."""
    databases = []

    with get_sql_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(DMV_QUERY)

        for row in cursor.fetchall():
            databases.append(
                {
                    "name": row.db_name,
                    "recovery_model": row.recovery_model,
                    "size_mb": row.size_mb or 0,
                    "hours_since_backup": row.hours_since_backup,  # None if never backed up!
                    "is_online": bool(row.is_online),
                }
            )

    return databases


def main():
    print("=== SQLPulse Live SQL Server DMV Audit ===\n")
    live_dbs = fetch_live_databases()
    print(f"Fetched {len(live_dbs)} database(s) from SQL Server.\n")

    results = []
    for db in live_dbs:
        verdict = safe_evaluate_database(db)
        results.append(verdict)
        print(f"[{verdict['status']:<8}] {verdict['name']:<18} | {verdict['reason']}")

    csv_path = export_to_csv(results)
    print(f"\nLive CSV Audit Exported: {csv_path}")


if __name__ == "__main__":
    main()
