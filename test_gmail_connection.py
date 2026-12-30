from modules.email_ingestion.gmail_client import get_gmail_service

try:
    service = get_gmail_service()

    profile = service.users().getProfile(
        userId="me"
    ).execute()

    print("\nGmail Connection Successful!")
    print("Email Address:", profile["emailAddress"])
    print("Total Messages:", profile["messagesTotal"])

except Exception as error:
    print("\nGmail Connection Failed:", str(error))