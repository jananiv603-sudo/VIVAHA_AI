
import sqlite3
from config import DATABASE_PATH


def get_connection():
    """
    Creates and returns a connection to the Vivaha AI database.
    """
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(
        str(DATABASE_PATH),
        timeout=30
    )

    connection.row_factory = sqlite3.Row

    # Enable foreign key validation
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def check_database_connection():
    """
    Checks whether SQLite is working.
    """
    connection = get_connection()

    try:
        result = connection.execute(
            "SELECT sqlite_version()"
        ).fetchone()

        return result[0]

    finally:
        connection.close()
