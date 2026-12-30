
from modules.email_ingestion.gmail_client import fetch_placement_emails

from modules.email_ingestion.attachment_handler import (
    list_email_attachments,
    download_email_attachment
)

try:
    emails = fetch_placement_emails(max_results=10)

    found_attachments = []

    for email in emails:
        attachments = list_email_attachments(
            email["message_id"]
        )

        for attachment in attachments:
            found_attachments.append({
                "email": email,
                "attachment": attachment
            })

    if not found_attachments:
        print("No attachments found.")

    else:
        print("\nAttachments available:\n")

        for index, item in enumerate(found_attachments, start=1):
            print(
                f"{index}. "
                f"{item['attachment']['filename']}"
            )

        selected = int(input("\nSelect attachment number: "))

        if selected < 1 or selected > len(found_attachments):
            print("Invalid selection.")

        else:
            item = found_attachments[selected - 1]

            email = item["email"]
            attachment = item["attachment"]

            file_path = download_email_attachment(
                message_id=email["message_id"],
                attachment_id=attachment["attachment_id"],
                filename=attachment["filename"]
            )

            print("\nAttachment downloaded successfully!")
            print("Saved at:", file_path)

except Exception as error:
    print("\nDownload failed:", error)
