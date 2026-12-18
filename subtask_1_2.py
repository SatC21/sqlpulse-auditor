# subtask_1_2.py — Modeling multiple SQL Server databases using Lists & Dictionaries

single_db = {
    "name": "SalesDB",
    "recovery_model": "FULL",
    "size_mb": 4096,
    "hours_since_backup": 26,
    "is_online": True,
}

print("Single DB Name:", single_db["name"])
print("Hours Since Backup:", single_db["hours_since_backup"])

single_db["environment"] = "Production"
print("Updated Single DB:", single_db)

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
]

print("\nTotal databases monitored:", len(databases))
print("First database (index 0):", databases[0]["name"])
print("Last database (index -1):", databases[-1]["name"])

databases.append(
    {"name": "ReportingDB", "recovery_model": "FULL", "size_mb": 2048, "hours_since_backup": 12, "is_online": True}
)
print("New total after .append():", len(databases))
