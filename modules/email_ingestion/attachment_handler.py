
from modules.email_ingestion.gmail_client import get_gmail_service

import base64
import re
from pathlib import Path
def list_email_attachments(message_id: str) -> list:
    """
    Find attachments in a Gmail message,
    including attachments inside nested MIME parts.
    """

    service = get_gmail_service()

    message = service.users().messages().get(
        userId="me",
        id=message_id,
        format="full"
    ).execute()

    attachments = []

    def process_parts(parts):
        for part in parts:

            filename = part.get("filename")

            if filename:
                body = part.get("body", {})

                attachments.append({
                    "filename": filename,
                    "mime_type": part.get("mimeType"),
                    "attachment_id": body.get("attachmentId"),
                    "size": body.get("size", 0)
                })

            # Check nested MIME parts
            nested_parts = part.get("parts", [])

            if nested_parts:
                process_parts(nested_parts)

    payload = message.get("payload", {})
    process_parts(payload.get("parts", []))

    return attachments


def download_email_attachment(
    message_id: str,
    attachment_id: str,
    filename: str
) -> str:
    """
    Download an email attachment from Gmail
    and save it inside the project temp folder.
    """

    allowed_extensions = {".pdf", ".docx", ".txt"}

    safe_filename = Path(filename).name
    extension = Path(safe_filename).suffix.lower()

    if extension not in allowed_extensions:
        raise ValueError(
            f"Unsupported attachment format: {extension}"
        )

    # Remove characters that are invalid in Windows filenames
    safe_filename = re.sub(
        r'[<>:"/\\|?*]',
        "_",
        safe_filename
    )

    service = get_gmail_service()

    attachment = service.users().messages().attachments().get(
        userId="me",
        messageId=message_id,
        id=attachment_id
    ).execute()

    encoded_data = attachment["data"]

    # Decode Gmail's URL-safe Base64 data
    file_data = base64.urlsafe_b64decode(
        encoded_data + "=" * (-len(encoded_data) % 4)
    )

    # Create a temporary folder for this email
    project_root = Path(__file__).resolve().parents[2]

    output_folder = (
        project_root
        / "temp"
        / "email_attachments"
        / message_id
    )

    output_folder.mkdir(
        parents=True,
        exist_ok=True
    )

    file_path = output_folder / safe_filename

    file_path.write_bytes(file_data)

    return str(file_path)

