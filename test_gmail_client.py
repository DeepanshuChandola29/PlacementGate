
from modules.email_ingestion.gmail_client import (
    fetch_placement_emails,
    fetch_email_body
)


def test_gmail_connection():

    print("\nFetching placement emails...\n")

    emails = fetch_placement_emails(max_results=5)

    for email in emails:

        print("--------------------------------")
        print("Sender:", email["sender"])
        print("Subject:", email["subject"])
        print("Date:", email["date"])
        print("Snippet:", email["snippet"])

        print("\nEmail Body:")

        body = fetch_email_body(email["message_id"])

        print(body[:1000])

    print("\nGmail integration test completed!")


if __name__ == "__main__":
    test_gmail_connection()
