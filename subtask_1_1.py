# subtask_1_1.py — Modeling a single SQL Server database with Python variables

# 1. String (str): Text enclosed in single or double quotes
server_name = "VM-SQL2022-LAB"
db_name = "SalesDB"
recovery_model = "FULL"

# 2. Integer (int): Whole numbers (no quotes, no decimals)
db_size_mb = 4096
hours_since_last_backup = 26

# 3. Float (float): Decimal numbers
free_disk_gb = 18.75

# 4. Boolean (bool): True or False (must be capitalized in Python)
is_online = True
has_tde_encryption = False

# 5. Basic Arithmetic & String Methods
db_size_gb = db_size_mb / 1024
db_name_upper = db_name.upper()

# 6. f-Strings (Formatted String Literals): Inject variables directly into text using { }
summary = (
    f"[{server_name}] Database: {db_name} ({db_name_upper}) | "
    f"State Online: {is_online} | Recovery: {recovery_model} | "
    f"Size: {db_size_gb:.1f} GB | Free Disk: {free_disk_gb} GB | "
    f"Last Backup: {hours_since_last_backup}h ago"
)

print("--- SQLPulse Single-Database Check ---")
print(summary)
print("Data type of db_size_gb:", type(db_size_gb))
print("Data type of is_online:", type(is_online))
