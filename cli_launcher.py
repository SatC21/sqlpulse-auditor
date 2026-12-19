from live_audit import fetch_live_databases
from subtask_2_1 import safe_evaluate_database
from file_ops import export_to_csv

DEMO_DATABASES = [
    {"name": "master", "recovery_model": "SIMPLE", "size_mb": 64, "hours_since_backup": 4, "is_online": True},
    {"name": "SalesDB", "recovery_model": "FULL", "size_mb": 4096, "hours_since_backup": 26, "is_online": True},
    {"name": "FinanceDB", "recovery_model": "FULL", "size_mb": 8192, "hours_since_backup": 2, "is_online": True},
]


def main():
    print("==========================================")
    print("   SQLPulse Standalone Windows Auditor    ")
    print("==========================================\n")
    try:
        dbs = fetch_live_databases()
        print(f"[LIVE] Connected to SQL Server — auditing {len(dbs)} database(s)...\n")
    except Exception as err:
        print(f"[DEMO MODE] SQL Server unreachable ({err}) — auditing sample inventory...\n")
        dbs = DEMO_DATABASES

    results = []
    for db in dbs:
        verdict = safe_evaluate_database(db)
        results.append(verdict)
        print(f"[{verdict['status']:<8}] {verdict['name']:<18} | {verdict['reason']}")

    csv_path = export_to_csv(results)
    print(f"\nReport exported to: {csv_path}")
    input("\nPress Enter to close SQLPulse...")


if __name__ == "__main__":
    main()
