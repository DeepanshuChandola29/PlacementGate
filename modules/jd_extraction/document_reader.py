
from pathlib import Path
import pymupdf
from docx import Document


def extract_text(file_path: str) -> str:
    """
    Extract text from PDF, DOCX or TXT documents.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    extension = path.suffix.lower()

    # PDF extraction
    if extension == ".pdf":
        text_content = []

        with pymupdf.open(file_path) as pdf:
            for page in pdf:
                text_content.append(page.get_text())

        return "\n".join(text_content).strip()

    # DOCX extraction
    elif extension == ".docx":
        document = Document(file_path)

        text_content = []

        for paragraph in document.paragraphs:
            if paragraph.text.strip():
                text_content.append(paragraph.text)

        # Also extract text from tables
        for table in document.tables:
            for row in table.rows:
                row_text = [
                    cell.text.strip() for cell in row.cells
                ]
                text_content.append(" | ".join(row_text))

        return "\n".join(text_content).strip()

    # TXT extraction
    elif extension == ".txt":
        return path.read_text(
            encoding="utf-8",
            errors="replace"
        ).strip()

    else:
        raise ValueError(
            f"Unsupported file format: {extension}"
        )
