
from modules.jd_extraction.deduplication import (
    normalize_jd_text,
    generate_jd_hash,
    is_duplicate_jd
)


def test_normalize_jd_text():
    text = "  PYTHON Developer\n  Required  "

    result = normalize_jd_text(text)

    assert result == "python developer required"


def test_same_jd_generates_same_hash():
    jd1 = "Python Developer Required"
    jd2 = "PYTHON   Developer\nRequired"

    assert generate_jd_hash(jd1) == generate_jd_hash(jd2)


def test_different_jd_generates_different_hash():
    jd1 = "Python Developer Required"
    jd2 = "Java Developer Required"

    assert generate_jd_hash(jd1) != generate_jd_hash(jd2)


def test_duplicate_detection():
    jd = "Python Developer Required"

    existing_hashes = {
        generate_jd_hash(jd)
    }

    assert is_duplicate_jd(jd, existing_hashes)


def test_unique_jd_detection():
    jd = "Java Developer Required"

    existing_hashes = {
        generate_jd_hash("Python Developer Required")
    }

    assert not is_duplicate_jd(jd, existing_hashes)
