
import pytest

from modules.jd_extraction.document_reader import extract_text


def test_extract_text_from_txt(tmp_path):
    file_path = tmp_path / "sample.txt"

    file_path.write_text(
        "Python Developer Required",
        encoding="utf-8"
    )

    result = extract_text(str(file_path))

    assert result == "Python Developer Required"


def test_file_not_found():
    with pytest.raises(FileNotFoundError):
        extract_text("non_existing_file.txt")


def test_unsupported_file_format(tmp_path):
    file_path = tmp_path / "sample.csv"
    file_path.write_text("name,age", encoding="utf-8")

    with pytest.raises(ValueError):
        extract_text(str(file_path))
