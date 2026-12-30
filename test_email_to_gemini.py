
from modules.email_ingestion.gmail_client import fetch_placement_emails

from modules.email_ingestion.attachment_handler import (
    list_email_attachments,
    download_email_attachment
)

from modules.jd_extraction.document_reader import extract_text

from modules.jd_extraction.jd_extractor import extract_job_description


try:
    # Step 1: Fetch emails
    emails = fetch_placement_emails(max_results=10)

    found_attachments = []

    for email in emails:
        attachments = list_email_attachments(
            email["message_id"]
        )

        for attachment in attachments:
            if attachment["filename"].lower().endswith(
                (".pdf", ".docx", ".txt")
            ):
                found_attachments.append({
                    "email": email,
                    "attachment": attachment
                })

    if not found_attachments:
        print("No supported attachments found.")

    else:
        print("\nAvailable JD attachments:\n")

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

            # Step 2: Download attachment
            file_path = download_email_attachment(
                message_id=email["message_id"],
                attachment_id=attachment["attachment_id"],
                filename=attachment["filename"]
            )

            print("\nAttachment downloaded successfully!")

            # Step 3: Extract document text
            jd_text = extract_text(file_path)

            print("\nDocument text extracted successfully!")

            # Step 4: Send extracted text to Gemini
            print("\nSending JD to Gemini...")

            result = extract_job_description(jd_text)

            print("\nGemini extraction successful!")

            # Step 5: Display structured result
            print("\nStructured Job Description:\n")

            print(
                result.model_dump_json(indent=4)
            )

except Exception as error:
    print("\nPipeline failed:", error)
