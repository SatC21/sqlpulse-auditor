# subtask_1_3.py — Automating Backup SLA Alerts with for loops & if/elif/else


def main():
    # Our 5-database inventory from Sub-Task 1.2
    databases = [
        {"name": "master", "recovery_model": "SIMPLE", "size_mb": 64, "hours_since_backup": 4, "is_online": True},
        {"name": "SalesDB", "recovery_model": "FULL", "size_mb": 4096, "hours_since_backup": 26, "is_online": True},
        {"name": "FinanceDB", "recovery_model": "FULL", "size_mb": 8192, "hours_since_backup": 2, "is_online": True},
        {
            "name": "LegacyArchive",
            "recovery_model": "SIMPLE",
            "size_mb": 1200,
            "hours_since_backup": 96,
            "is_online": False,
        },
        {"name": "ReportingDB", "recovery_model": "FULL", "size_mb": 2048, "hours_since_backup": 18, "is_online": True},
    ]

    # Counters to track audit summary totals
    critical_count = 0
    warning_count = 0
    healthy_count = 0

    print("=== SQLPulse Backup & Availability SLA Audit ===\n")

    # 1. 'for' loop: Visits one dictionary (db) at a time from the list
    for db in databases:
        name = db["name"]
        hours = db["hours_since_backup"]
        online = db["is_online"]
        model = db["recovery_model"]

        # 2. 'if / elif / else': Evaluates rules from top to bottom and stops at the FIRST match
        if not online:
            status = "CRITICAL"
            reason = "Database is OFFLINE"
            critical_count += 1
        elif model == "FULL" and hours > 24:
            status = "CRITICAL"
            reason = f"FULL recovery DB backup overdue ({hours}h > 24h SLA)"
            critical_count += 1
        elif hours > 12:
            status = "WARNING"
            reason = f"Backup aging ({hours}h > 12h warning threshold)"
            warning_count += 1
        else:
            status = "HEALTHY"
            reason = f"Backup current ({hours}h ago)"
            healthy_count += 1

        print(f"[{status:<8}] {name:<15} | Recovery: {model:<6} | {reason}")

    # 3. Print executive summary after the loop finishes
    print("\n--- Audit Summary ---")
    print(f"CRITICAL: {critical_count} | WARNING: {warning_count} | HEALTHY: {healthy_count}")


# Standard entry point gate: executes main() only when run directly
if __name__ == "__main__":
    main()
