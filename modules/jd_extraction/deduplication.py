
import hashlib
import re


def normalize_jd_text(jd_text: str) -> str:
    """
    Normalize JD text before generating its hash.
    """

    if not isinstance(jd_text, str):
        raise TypeError("JD text must be a string.")

    # Convert text to lowercase
    text = jd_text.lower()

    # Remove extra whitespace and newlines
    text = re.sub(r"\s+", " ", text)

    # Remove leading and trailing spaces
    text = text.strip()

    return text


def generate_jd_hash(jd_text: str) -> str:
    """
    Generate a unique SHA-256 hash for JD content.
    """

    normalized_text = normalize_jd_text(jd_text)

    hash_object = hashlib.sha256(
        normalized_text.encode("utf-8")
    )

    return hash_object.hexdigest()


def is_duplicate_jd(
    jd_text: str,
    existing_hashes: set
) -> bool:
    """
    Check whether a JD already exists.
    """

    current_hash = generate_jd_hash(jd_text)

    return current_hash in existing_hashes
