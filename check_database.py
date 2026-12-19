
import sqlite3
from pathlib import Path

DATABASE_PATH = (
    Path(__file__).resolve().parent
    / "data"
    / "matrimonial.db"
)

def inspect_database():

    if not DATABASE_PATH.exists():
        print("ERROR: Database file not found!")
        print(DATABASE_PATH)
        return

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    print("\n================================")
    print("     VIVAHA AI DATABASE CHECK")
    print("================================")

    tables = cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        AND name NOT LIKE 'sqlite_%'
        ORDER BY name
    """).fetchall()

    for (table_name,) in tables:

        print(f"\nTABLE: {table_name}")
        print("-" * 45)

        columns = cursor.execute(
            f'PRAGMA table_info("{table_name}")'
        ).fetchall()

        for column in columns:
            print(
                f"Column: {column[1]} | "
                f"Type: {column[2]} | "
                f"Required: {column[3]} | "
                f"Primary Key: {column[5]}"
            )

        foreign_keys = cursor.execute(
            f'PRAGMA foreign_key_list("{table_name}")'
        ).fetchall()

        for fk in foreign_keys:
            print(
                f"Foreign Key: {fk[3]} -> "
                f"{fk[2]}.{fk[4]}"
            )

    connection.close()

    print("\n================================")
    print("DATABASE CHECK COMPLETED")
    print("No database records were modified.")
    print("================================")


if __name__ == "__main__":
    inspect_database()
