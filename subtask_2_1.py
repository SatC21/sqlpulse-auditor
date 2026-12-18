# subtask_2_1.py — Safe Error Handling with try/except and dictionary .get()

from auditor_basics import evaluate_database  # Importing your own Stage 1 module!


def safe_evaluate_database(db, sla_hours=24, warn_hours=12):
    """Wraps evaluate_database() in try/except so bad data never crashes the audit."""
    # .get("name", "UNKNOWN_DB") safely returns a fallback instead of crashing if "name" is missing
    db_label = db.get("name", "UNKNOWN_DB")

    try:
        # Attempt to run our Stage 1 evaluation function
        verdict = evaluate_database(db, sla_hours=sla_hours, warn_hours=warn_hours)
        return verdict

    except KeyError as err:
        # Fires if a required dictionary column (like 'recovery_model') is missing
        return {
            "name": db_label,
            "recovery_model": "UNKNOWN",
            "size_mb": db.get("size_mb", 0),
            "hours_since_backup": None,
            "is_online": False,
            "status": "ERROR",
            "reason": f"Missing required field in metadata: {err}",
        }

    except TypeError as err:
        # Fires if a value has the wrong type (e.g., hours_since_backup is None instead of a number)
        return {
            "name": db_label,
            "recovery_model": db.get("recovery_model", "UNKNOWN"),
            "size_mb": db.get("size_mb", 0),
            "hours_since_backup": None,
            "is_online": db.get("is_online", False),
            "status": "ERROR",
            "reason": f"Invalid data type encountered: {err}",
        }


def main():
    # Realistic messy inventory: includes healthy rows AND two broken records!
    messy_databases = [
        {"name": "SalesDB", "recovery_model": "FULL", "size_mb": 4096, "hours_since_backup": 26, "is_online": True},
        {"name": "BrandNewDB", "recovery_model": "FULL", "size_mb": 512, "hours_since_backup": None, "is_online": True},
        {"name": "CorruptEntry", "size_mb": 100},  # Missing 'recovery_model', 'hours_since_backup', 'is_online'
        {"name": "FinanceDB", "recovery_model": "FULL", "size_mb": 8192, "hours_since_backup": 2, "is_online": True},
    ]

    print("=== SQLPulse Fault-Tolerant Audit ===\n")
    for db in messy_databases:
        result = safe_evaluate_database(db)
        print(f"[{result['status']:<8}] {result['name']:<15} | {result['reason']}")


if __name__ == "__main__":
    main()
