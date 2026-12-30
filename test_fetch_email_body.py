from modules.email_ingestion.gmail_client import (
    fetch_placement_emails,
    fetch_email_body
)

try:
    emails = fetch_placement_emails(max_results=10)

    if not emails:
        print("No placement emails found.")

    else:
        for index, email in enumerate(emails, start=1):
            print(f"{index}. {email['subject']}")

        selected = int(input("\nEnter email number to inspect: "))

        if selected < 1 or selected > len(emails):
            print("Invalid email number.")

        else:
            selected_email = emails[selected - 1]

            body = fetch_email_body(
                selected_email["message_id"]
            )

            print("\nSubject:", selected_email["subject"])
            print("\nComplete Email Body:\n")
            print(body)

except Exception as error:
    print("\nEmail Body Extraction Failed:", error)