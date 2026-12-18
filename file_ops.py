# file_ops.py — Exporting SQLPulse audit results to CSV and JSON files

import csv
import json
import os
from datetime import datetime
from auditor_basics import run_audit


def export_to_csv(results, folder="reports"):
    """Writes a list of audit verdict dictionaries to a timestamped CSV file."""
    os.makedirs(folder, exist_ok=True)  # Creates 'reports/' folder if it doesn't exist yet
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = os.path.join(folder, f"sqlpulse_audit_{timestamp}.csv")

    if not results:
        print("No audit results to export.")
        return None

    # Extract column headers automatically from the keys of the first dictionary
    fieldnames = list(results[0].keys())

    # 'with open(...)' opens the file safely and auto-closes it when finished
    with open(filepath, mode="w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()  # Writes column names on row 1
        writer.writerows(results)  # Writes all database dictionaries as rows

    return filepath


def export_to_json(results, folder="reports"):
    """Writes a list of audit verdict dictionaries to a formatted JSON file."""
    os.makedirs(folder, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = os.path.join(folder, f"sqlpulse_audit_{timestamp}.json")

    payload = {
        "generated_at": datetime.now().isoformat(),
        "total_databases": len(results),
        "databases": results,
    }

    with open(filepath, mode="w", encoding="utf-8") as json_file:
        # indent=2 makes the JSON human-readable instead of one giant single line
        json.dump(payload, json_file, indent=2)

    return filepath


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

    results = run_audit(sample_databases)
    csv_path = export_to_csv(results)
    json_path = export_to_json(results)

    print(f"CSV Report Saved : {csv_path}")
    print(f"JSON Report Saved: {json_path}")


if __name__ == "__main__":
    main()
