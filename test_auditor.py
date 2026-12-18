# test_auditor.py — Automated Unit Tests for SQLPulse using pytest

from auditor_basics import evaluate_database, run_audit
from subtask_2_1 import safe_evaluate_database


def test_healthy_database():
    db = {"name": "FinanceDB", "recovery_model": "FULL", "size_mb": 8192, "hours_since_backup": 2, "is_online": True}
    result = evaluate_database(db, sla_hours=24, warn_hours=12)
    assert result["status"] == "HEALTHY"


def test_overdue_full_backup_is_critical():
    db = {"name": "SalesDB", "recovery_model": "FULL", "size_mb": 4096, "hours_since_backup": 26, "is_online": True}
    result = evaluate_database(db, sla_hours=24, warn_hours=12)
    assert result["status"] == "CRITICAL"


def test_offline_database_is_critical():
    db = {
        "name": "LegacyArchive",
        "recovery_model": "SIMPLE",
        "size_mb": 1200,
        "hours_since_backup": 1,
        "is_online": False,
    }
    result = evaluate_database(db)
    assert result["status"] == "CRITICAL"
    assert "OFFLINE" in result["reason"]


def test_never_backed_up_is_critical():
    db = {"name": "BrandNewDB", "recovery_model": "FULL", "size_mb": 512, "hours_since_backup": None, "is_online": True}
    result = evaluate_database(db)
    assert result["status"] == "CRITICAL"


def test_missing_fields_handled_safely():
    broken_db = {"name": "CorruptEntry", "size_mb": 100}
    result = safe_evaluate_database(broken_db)
    assert result["status"] == "ERROR"


def test_run_audit_batch():
    dbs = [
        {"name": "DB1", "recovery_model": "FULL", "size_mb": 100, "hours_since_backup": 2, "is_online": True},
        {"name": "DB2", "recovery_model": "FULL", "size_mb": 100, "hours_since_backup": 15, "is_online": True},
    ]
    results = run_audit(dbs)
    assert len(results) == 2
    assert results[0]["status"] == "HEALTHY"
    assert results[1]["status"] == "WARNING"
