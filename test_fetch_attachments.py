
from modules.email_ingestion.gmail_client import fetch_placement_emails
from modules.email_ingestion.attachment_handler import list_email_attachments

emails = fetch_placement_emails(max_results=30)

print("\nChecking emails for attachments...\n")

for index, email in enumerate(emails, start=1):

    attachments = list_email_attachments(
        email["message_id"]
    )

    if attachments:
        print(f"\nEmail {index}: {email['subject']}")

        for attachment in attachments:
            print("  Filename:", attachment["filename"])
            print("  Type:", attachment["mime_type"])
            print("  Size:", attachment["size"], "bytes")

print("\nAttachment scanning completed.")
