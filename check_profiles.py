
import sqlite3
from pathlib import Path

DATABASE_PATH = Path(__file__).resolve().parent / "data" / "matrimonial.db"

connection = sqlite3.connect(DATABASE_PATH)
connection.row_factory = sqlite3.Row

cursor = connection.cursor()

print("\n========== VIVAHA AI PROFILE CHECK ==========\n")

cursor.execute("""
    SELECT gender, COUNT(*) AS total
    FROM profiles
    GROUP BY gender
""")

print("PROFILE COUNT BY GENDER:")

for row in cursor.fetchall():
    print(f"{row['gender']}: {row['total']}")

print("\nALL REGISTERED PROFILES:")

cursor.execute("""
    SELECT id, candidate_id, full_name, gender, age
    FROM profiles
    ORDER BY id
""")

for row in cursor.fetchall():
    print(
        f"ID: {row['id']} | "
        f"Candidate ID: {row['candidate_id']} | "
        f"Name: {row['full_name']} | "
        f"Gender: {row['gender']} | "
        f"Age: {row['age']}"
    )

print("\n========== PROFILE CHECK COMPLETED ==========")

connection.close()
