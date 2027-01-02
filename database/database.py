
import json
import sqlite3
from pathlib import Path


# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Default database location
DEFAULT_DB_PATH = PROJECT_ROOT / "data" / "placementgate.db"


def get_connection(db_path=None):
    """
    Create and return a SQLite database connection.
    """

    if db_path is None:
        db_path = DEFAULT_DB_PATH

    db_path = Path(db_path)

    db_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(
        db_path,
        timeout=30
    )

    return connection


def initialize_database(db_path=None):
    """
    Create the processed_jds table if it does not exist.
    """

    connection = get_connection(db_path)

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS processed_jds (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                jd_hash TEXT UNIQUE NOT NULL,
                company_name TEXT,
                job_role TEXT,
                jd_data_json TEXT NOT NULL,
                source_message_id TEXT,
                source_filename TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.commit()

    finally:
        connection.close()


def save_processed_jd(
    jd_hash,
    jd_data,
    source_message_id=None,
    source_filename=None,
    db_path=None
):
    """
    Save successfully extracted JD information.
    """

    initialize_database(db_path)

    connection = get_connection(db_path)

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT OR IGNORE INTO processed_jds (
                jd_hash,
                company_name,
                job_role,
                jd_data_json,
                source_message_id,
                source_filename
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            jd_hash,
            jd_data.get("company_name"),
            jd_data.get("job_role"),
            json.dumps(jd_data),
            source_message_id,
            source_filename
        ))

        connection.commit()

        return cursor.rowcount == 1

    finally:
        connection.close()

def get_existing_jd_hashes(db_path=None):
    """
    Retrieve hashes of all previously processed JDs.
    """

    initialize_database(db_path)

    connection = get_connection(db_path)

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT jd_hash
            FROM processed_jds
        """)

        rows = cursor.fetchall()

        return {row[0] for row in rows}

    finally:
        connection.close()
