# alert_api.py — Loading .env secrets and sending REST API alerts via HTTP POST

import os
import requests
from dotenv import load_dotenv
from auditor_basics import run_audit

# 1. Load key-value pairs from the local .env file into Windows environment variables
load_dotenv()


def send_critical_alert(critical_dbs):
    """Sends a JSON alert payload to the configured REST API / Webhook URL."""
    webhook_url = os.getenv("ALERT_WEBHOOK_URL")
    server_name = os.getenv("SERVER_NAME", "UNKNOWN_SERVER")

    if not webhook_url:
        print("Skipping alert: ALERT_WEBHOOK_URL is not configured in .env")
        return False

    if not critical_dbs:
        print("No CRITICAL databases found. No alert sent.")
        return True

    payload = {
        "source": "SQLPulse Auditor",
        "server": server_name,
        "critical_count": len(critical_dbs),
        "alerts": critical_dbs,
    }

    try:
        # HTTP POST sends JSON data to the API; timeout=10 prevents hanging forever
        response = requests.post(webhook_url, json=payload, timeout=10)
        response.raise_for_status()  # Raises an exception if HTTP status is 4xx or 5xx
        print(f"Alert dispatched successfully! HTTP Status: {response.status_code}")
        return True

    except requests.exceptions.RequestException as err:
        print(f"Network/API error while sending alert: {err}")
        return False


def main():
    sla_hours = int(os.getenv("SLA_HOURS", "24"))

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
    ]

    results = run_audit(sample_databases, sla_hours=sla_hours)

    # Filter the list to keep ONLY databases whose status == "CRITICAL"
    critical_only = [db for db in results if db["status"] == "CRITICAL"]
    print(f"Found {len(critical_only)} CRITICAL database(s) on {os.getenv('SERVER_NAME')}.")

    send_critical_alert(critical_only)


if __name__ == "__main__":
    main()
