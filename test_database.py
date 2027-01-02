from database.database import save_processed_jd
from database.database import get_existing_jd_hashes
from database.database import (
    get_connection,
    initialize_database
)


def test_database_connection(tmp_path):

    db_path = tmp_path / "test.db"

    connection = get_connection(db_path)

    assert connection is not None

    connection.close()

    assert db_path.exists()


def test_database_initialization(tmp_path):

    db_path = tmp_path / "test.db"

    initialize_database(db_path)

    connection = get_connection(db_path)

    cursor = connection.cursor()

    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type='table'
        AND name='processed_jds'
    """)

    result = cursor.fetchone()

    connection.close()

    assert result is not None

def test_save_processed_jd(tmp_path):

    db_path = tmp_path / "test.db"

    jd_data = {
        "company_name": "TechNova",
        "job_role": "Python Developer",
        "min_cgpa": 7.0
    }

    result = save_processed_jd(
        jd_hash="hash001",
        jd_data=jd_data,
        source_message_id="email001",
        source_filename="Python_JD.pdf",
        db_path=db_path
    )

    assert result is True
def test_get_existing_jd_hashes(tmp_path):

    db_path = tmp_path / "test.db"

    jd_data = {
        "company_name": "TechNova",
        "job_role": "Python Developer"
    }

    save_processed_jd(
        jd_hash="hash001",
        jd_data=jd_data,
        db_path=db_path
    )

    hashes = get_existing_jd_hashes(db_path)

    assert "hash001" in hashes
    assert len(hashes) == 1