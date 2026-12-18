# auditor_basics.py — Reusable core SLA evaluation engine for SQLPulse


def evaluate_database(db, sla_hours=24, warn_hours=12):
    """Evaluates a single database dictionary and returns a structured result dictionary."""
    name = db["name"]
    hours = db["hours_since_backup"]
    online = db["is_online"]
    model = db["recovery_model"]

    if not online:
        status = "CRITICAL"
        reason = "Database is OFFLINE"
    elif hours is None:
        status = "CRITICAL"
        reason = "Never backed up (no full backup found in msdb)"
    elif model == "FULL" and hours > sla_hours:
        status = "CRITICAL"
        reason = f"FULL recovery DB backup overdue ({hours}h > {sla_hours}h SLA)"
    elif hours > warn_hours:
        status = "WARNING"
        reason = f"Backup aging ({hours}h > {warn_hours}h warning threshold)"
    else:
        status = "HEALTHY"
        reason = f"Backup current ({hours}h ago)"

    return {
        "name": name,
        "recovery_model": model,
        "size_mb": db["size_mb"],
        "hours_since_backup": hours,
        "is_online": online,
        "status": status,
        "reason": reason,
    }


def run_audit(databases, sla_hours=24, warn_hours=12):
    """Loops through a list of databases, evaluates each one, and returns all results."""
    results = []
    for db in databases:
        verdict = evaluate_database(db, sla_hours=sla_hours, warn_hours=warn_hours)
        results.append(verdict)
    return results


def print_report(results):
    """Formats and prints the executive audit report to the console."""
    print("=== SQLPulse Modular Audit Report ===\n")
    counts = {"CRITICAL": 0, "WARNING": 0, "HEALTHY": 0}

    for item in results:
        status = item["status"]
        counts[status] += 1
        print(f"[{status:<8}] {item['name']:<15} | Recovery: {item['recovery_model']:<6} | {item['reason']}")

    print("\n--- Executive Summary ---")
    print(f"CRITICAL: {counts['CRITICAL']} | WARNING: {counts['WARNING']} | HEALTHY: {counts['HEALTHY']}")


def main():
    sample_databases = [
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

    audit_results = run_audit(sample_databases)
    print_report(audit_results)


if __name__ == "__main__":
    main()
