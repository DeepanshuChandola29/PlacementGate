
from pathlib import Path
import base64
from html.parser import HTMLParser

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


# --------------------------------------------------
# 1. Gmail Configuration
# --------------------------------------------------

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]

PROJECT_ROOT = Path(__file__).resolve().parents[2]

CREDENTIALS_FILE = PROJECT_ROOT / "credentials.json"
TOKEN_FILE = PROJECT_ROOT / "token.json"


# --------------------------------------------------
# 2. HTML Email Parser
# --------------------------------------------------


class EmailHTMLParser(HTMLParser):
    """Convert HTML emails into clean readable text."""

    def __init__(self):
        super().__init__()
        self.text_parts = []
        self.skip_tags = {"style", "script", "head"}
        self.skip_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in self.skip_tags:
            self.skip_depth += 1

    def handle_endtag(self, tag):
        if tag in self.skip_tags and self.skip_depth > 0:
            self.skip_depth -= 1

    def handle_data(self, data):
        if self.skip_depth == 0:
            text = " ".join(data.split())

            if text:
                self.text_parts.append(text)

    def get_text(self):
        return "\n".join(self.text_parts)



# --------------------------------------------------
# 3. Gmail Authentication
# --------------------------------------------------

def get_gmail_service():
    """Authenticate with Gmail and return Gmail API service."""

    if not CREDENTIALS_FILE.exists():
        raise FileNotFoundError(
            f"Gmail credentials not found: {CREDENTIALS_FILE}"
        )

    credentials = None

    # Load previously saved authentication token
    if TOKEN_FILE.exists():
        credentials = Credentials.from_authorized_user_file(
            str(TOKEN_FILE),
            SCOPES
        )

    # Refresh expired credentials
    if credentials and credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())

    # Start OAuth authentication if required
    elif not credentials or not credentials.valid:
        flow = InstalledAppFlow.from_client_secrets_file(
            str(CREDENTIALS_FILE),
            SCOPES
        )

        credentials = flow.run_local_server(port=0)

    # Save updated authentication token
    TOKEN_FILE.write_text(
        credentials.to_json(),
        encoding="utf-8"
    )

    # Build Gmail API service
    service = build(
        "gmail",
        "v1",
        credentials=credentials
    )

    return service


# --------------------------------------------------
# 4. Fetch Placement-Related Emails
# --------------------------------------------------

def fetch_placement_emails(max_results=10):
    """Fetch recent placement-related emails."""

    service = get_gmail_service()

    query = (
        'newer_than:2y '
        '{subject:placement subject:hiring '
        'subject:recruitment subject:"job opportunity"}'
    )

    response = service.users().messages().list(
        userId="me",
        q=query,
        maxResults=max_results
    ).execute()

    messages = response.get("messages", [])

    email_list = []

    for message in messages:

        email_data = service.users().messages().get(
            userId="me",
            id=message["id"],
            format="metadata",
            metadataHeaders=["From", "Subject", "Date"]
        ).execute()

        headers = email_data.get(
            "payload", {}
        ).get("headers", [])

        email_info = {
            "message_id": message["id"],
            "sender": "",
            "subject": "",
            "date": "",
            "snippet": email_data.get("snippet", "")
        }

        for header in headers:

            name = header["name"].lower()

            if name == "from":
                email_info["sender"] = header["value"]

            elif name == "subject":
                email_info["subject"] = header["value"]

            elif name == "date":
                email_info["date"] = header["value"]

        email_list.append(email_info)

    return email_list


# --------------------------------------------------
# 5. Decode Email Content
# --------------------------------------------------

def decode_email_data(data):
    """Decode Gmail Base64 URL-safe email content."""

    decoded_bytes = base64.urlsafe_b64decode(data)

    return decoded_bytes.decode(
        "utf-8",
        errors="replace"
    )


# --------------------------------------------------
# 6. Fetch Complete Email Body
# --------------------------------------------------

def fetch_email_body(message_id):
    """Fetch and extract the complete readable email body."""

    service = get_gmail_service()

    email_data = service.users().messages().get(
        userId="me",
        id=message_id,
        format="full"
    ).execute()

    plain_text_parts = []
    html_parts = []

    def process_parts(parts):

        for part in parts:

            mime_type = part.get("mimeType", "")
            body_data = part.get("body", {}).get("data")

            # Extract email content
            if body_data:

                content = decode_email_data(body_data)

                if mime_type == "text/plain":
                    plain_text_parts.append(content)

                elif mime_type == "text/html":
                    html_parts.append(content)

            # Process nested MIME parts
            nested_parts = part.get("parts", [])

            if nested_parts:
                process_parts(nested_parts)

    payload = email_data.get("payload", {})

    process_parts([payload])

    # Prefer plain-text content
    if plain_text_parts:
        return "\n".join(plain_text_parts).strip()

    # Fall back to HTML content
    if html_parts:

        parser = EmailHTMLParser()

        parser.feed("\n".join(html_parts))
        parser.close()

        return parser.get_text()

    return "No readable email body found."
