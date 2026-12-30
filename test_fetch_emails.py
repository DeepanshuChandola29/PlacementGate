
from modules.email_ingestion.gmail_client import (
    fetch_placement_emails
)


try:
    emails = fetch_placement_emails(max_results=10)

    print("\nPlacement Emails Retrieved:", len(emails))

    for index, email in enumerate(emails, start=1):

        print(f"\n--- Email {index} ---")
        print("Sender:", email["sender"])
        print("Subject:", email["subject"])
        print("Date:", email["date"])
        print("Snippet:", email["snippet"])

    print("\nGmail Email Fetch Test Completed!")

except Exception as error:
    print("\nEmail Fetch Failed:", str(error))
