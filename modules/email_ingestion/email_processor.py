from modules.email_ingestion.attachment_handler import (
    download_email_attachment
)
from database.database import (
    get_existing_jd_hashes,
    save_processed_jd
)

from modules.jd_extraction.document_reader import extract_text
from modules.jd_extraction.deduplication import generate_jd_hash
from modules.jd_extraction.jd_extractor import extract_job_description
from modules.email_ingestion.gmail_client import (
    fetch_placement_emails,
    fetch_email_body
)

from modules.email_ingestion.attachment_handler import (
    list_email_attachments
)

from modules.email_ingestion.email_classifier import (
    classify_email
)


def process_placement_emails(max_results=10):
    """
    Fetch placement emails, extract their content,
    detect attachments and classify each email.
    """

    # Step 1: Fetch email metadata from Gmail
    emails = fetch_placement_emails(max_results)

    processed_emails = []

    for email in emails:

        message_id = email["message_id"]

        # Step 2: Extract complete email body
        email_body = fetch_email_body(message_id)

        # Step 3: Detect email attachments
        attachments = list_email_attachments(message_id)

        attachment_names = [
            attachment["filename"]
            for attachment in attachments
        ]

        # Step 4: Classify email
        category = classify_email(
            subject=email["subject"],
            body=email_body,
            attachment_names=attachment_names
        )

        # Step 5: Store processed email information
        processed_email = {
            "message_id": message_id,
            "sender": email["sender"],
            "subject": email["subject"],
            "date": email["date"],
            "body": email_body,
            "attachments": attachments,
            "category": category
        }

        processed_emails.append(processed_email)

    return processed_emails



def process_jd_attachments(
    processed_emails,
    existing_hashes=None,
    db_path=None
):
    """
    Download JD attachments, extract text,
    detect duplicates using SQLite and send unique JDs to Gemini.
    """

    # Load previously processed hashes from SQLite
    if existing_hashes is None:
        existing_hashes = get_existing_jd_hashes(db_path)

    for email in processed_emails:

        if email["category"] != "job_description":
            continue

        email["jd_results"] = []

        for attachment in email["attachments"]:

            filename = attachment["filename"]

            if not filename.lower().endswith((".pdf", ".docx", ".txt")):
                continue

            attachment_id = attachment.get("attachment_id")

            if not attachment_id:
                email["jd_results"].append({
                    "filename": filename,
                    "status": "failed",
                    "error": "Attachment ID is missing."
                })
                continue

            try:
                file_path = download_email_attachment(
                    message_id=email["message_id"],
                    attachment_id=attachment_id,
                    filename=filename
                )

                jd_text = extract_text(file_path)

                if not jd_text.strip():
                    raise ValueError("No text found in JD document.")

                # Generate SHA-256 fingerprint
                jd_hash = generate_jd_hash(jd_text)

                # Check previously processed JDs
                if jd_hash in existing_hashes:
                    email["jd_results"].append({
                        "filename": filename,
                        "status": "duplicate",
                        "jd_hash": jd_hash,
                        "message": "This JD has already been processed."
                    })
                    continue

                # Extract structured information using Gemini
                jd_data = extract_job_description(jd_text)

                jd_data_dict = jd_data.model_dump()

                # Save extracted JD to SQLite
                saved = save_processed_jd(
                    jd_hash=jd_hash,
                    jd_data=jd_data_dict,
                    source_message_id=email["message_id"],
                    source_filename=filename,
                    db_path=db_path
                )

                # Handle a duplicate inserted by another process
                if not saved:
                    existing_hashes.add(jd_hash)

                    email["jd_results"].append({
                        "filename": filename,
                        "status": "duplicate",
                        "jd_hash": jd_hash,
                        "message": "This JD already exists in the database."
                    })
                    continue

                # Remember hash during this pipeline execution
                existing_hashes.add(jd_hash)

                email["jd_results"].append({
                    "filename": filename,
                    "status": "success",
                    "jd_hash": jd_hash,
                    "job_description": jd_data_dict
                })

            except Exception as error:
                email["jd_results"].append({
                    "filename": filename,
                    "status": "failed",
                    "error": str(error)
                })

    return processed_emails


def run_placement_pipeline(max_results=10):
    """
    Run the complete placement email processing pipeline
    and generate category statistics.
    """

    # Step 1: Fetch and classify emails
    processed_emails = process_placement_emails(
        max_results=max_results
    )

    # Step 2: Process JD attachments
    processed_emails = process_jd_attachments(
        processed_emails
    )

    # Step 3: Generate category statistics
    category_counts = {
        "job_description": 0,
        "placement_notification": 0,
        "assessment_notification": 0,
        "interview_notification": 0,
        "other": 0
    }

    for email in processed_emails:

        category = email["category"]

        if category in category_counts:
            category_counts[category] += 1

    # Step 4: Return pipeline results
    return {
        "total_emails": len(processed_emails),
        "category_counts": category_counts,
        "processed_emails": processed_emails
    }

