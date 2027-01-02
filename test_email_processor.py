
from modules.email_ingestion import email_processor


def test_process_placement_emails(monkeypatch):

    # Mock Gmail email fetching
    fake_emails = [
        {
            "message_id": "email001",
            "sender": "hr@technova.com",
            "subject": "Python Developer Job Description",
            "date": "30 Dec 2026",
            "snippet": "We are hiring Python developers."
        },
        {
            "message_id": "email002",
            "sender": "hr@company.com",
            "subject": "Technical Interview Invitation",
            "date": "30 Dec 2026",
            "snippet": "Your interview is scheduled."
        }
    ]

    # Mock email bodies
    fake_bodies = {
        "email001": "We are hiring Python developers. "
                    "Check the eligibility criteria.",
        "email002": "Your technical interview round is scheduled."
    }

    # Mock attachments
    fake_attachments = {
        "email001": [
            {
                "filename": "Python_JD.pdf",
                "mime_type": "application/pdf",
                "attachment_id": "attachment001",
                "size": 1000
            }
        ],
        "email002": []
    }

    # Replace real Gmail functions with mock functions
    monkeypatch.setattr(
        email_processor,
        "fetch_placement_emails",
        lambda max_results: fake_emails
    )

    monkeypatch.setattr(
        email_processor,
        "fetch_email_body",
        lambda message_id: fake_bodies[message_id]
    )

    monkeypatch.setattr(
        email_processor,
        "list_email_attachments",
        lambda message_id: fake_attachments[message_id]
    )

    # Run the email processing pipeline
    results = email_processor.process_placement_emails()

    # Verify results
    assert len(results) == 2

    assert results[0]["category"] == "job_description"
    assert results[1]["category"] == "interview_notification"

    assert results[0]["attachments"][0]["filename"] == "Python_JD.pdf"

    print("\nEmail processing test successful!")
    print("Total emails processed:", len(results))

from types import SimpleNamespace


def test_process_jd_attachments(monkeypatch, tmp_path):

    # Mock processed JD email
    processed_emails = [
        {
            "message_id": "email001",
            "subject": "Python Developer JD",
            "category": "job_description",
            "attachments": [
                {
                    "filename": "Python_JD.pdf",
                    "attachment_id": "attachment001"
                }
            ]
        }
    ]

    # Mock attachment download
    monkeypatch.setattr(
        email_processor,
        "download_email_attachment",
        lambda message_id, attachment_id, filename:
            "temp/Python_JD.pdf"
    )

    # Mock document text extraction
    monkeypatch.setattr(
        email_processor,
        "extract_text",
        lambda file_path:
            "Company: TechNova Solutions. "
            "Role: Python Developer. "
            "Required degree: B.Tech."
    )

    # Mock Gemini response
    fake_jd_data = SimpleNamespace(
        model_dump=lambda: {
            "company_name": "TechNova Solutions",
            "job_role": "Python Developer",
            "required_degree": ["B.Tech"],
            "missing_information": []
        }
    )

    monkeypatch.setattr(
        email_processor,
        "extract_job_description",
        lambda jd_text: fake_jd_data
    )

    # Execute JD attachment processing
    results = email_processor.process_jd_attachments(
    processed_emails,
    db_path=tmp_path / "test.db"
)

    # Verify results
    jd_result = results[0]["jd_results"][0]

    assert jd_result["status"] == "success"

    assert (
        jd_result["job_description"]["company_name"]
        == "TechNova Solutions"
    )

    assert (
        jd_result["job_description"]["job_role"]
        == "Python Developer"
    )

    print("\nJD attachment processing successful!")
    print("Company:", jd_result["job_description"]["company_name"])
    print("Role:", jd_result["job_description"]["job_role"])




def test_run_placement_pipeline(monkeypatch):

    fake_emails = [
        {
            "message_id": "email001",
            "sender": "hr@technova.com",
            "subject": "Python Developer JD",
            "date": "30 Dec 2026",
            "body": "Python Developer eligibility criteria.",
            "attachments": [],
            "category": "job_description"
        },
        {
            "message_id": "email002",
            "sender": "hr@company.com",
            "subject": "Interview Invitation",
            "date": "30 Dec 2026",
            "body": "Technical interview scheduled.",
            "attachments": [],
            "category": "interview_notification"
        }
    ]

    # Mock the two pipeline stages
    monkeypatch.setattr(
        email_processor,
        "process_placement_emails",
        lambda max_results: fake_emails
    )

    monkeypatch.setattr(
        email_processor,
        "process_jd_attachments",
        lambda emails: emails
    )

    # Execute pipeline
    result = email_processor.run_placement_pipeline()

    # Verify pipeline output
    assert result["total_emails"] == 2

    assert result["category_counts"]["job_description"] == 1

    assert result["category_counts"]["interview_notification"] == 1

    assert len(result["processed_emails"]) == 2

    print("\nComplete PlacementGate pipeline successful!")
    print("Total emails:", result["total_emails"])
    print("Category counts:", result["category_counts"])

def test_duplicate_jd_detection(monkeypatch, tmp_path):

    jd_text = "Python Developer Required. Minimum CGPA: 7.0"

    fake_emails = [
        {
            "message_id": "email001",
            "category": "job_description",
            "attachments": [
                {
                    "filename": "Python_JD_1.txt",
                    "attachment_id": "attachment001"
                }
            ]
        },
        {
            "message_id": "email002",
            "category": "job_description",
            "attachments": [
                {
                    "filename": "Python_JD_2.txt",
                    "attachment_id": "attachment002"
                }
            ]
        }
    ]

    monkeypatch.setattr(
        email_processor,
        "download_email_attachment",
        lambda **kwargs: str(tmp_path / kwargs["filename"])
    )

    monkeypatch.setattr(
        email_processor,
        "extract_text",
        lambda file_path: jd_text
    )

    gemini_calls = []

    def fake_extract_job_description(text):
        gemini_calls.append(text)

        from types import SimpleNamespace

        return SimpleNamespace(
            model_dump=lambda: {
                "company_name": "TechNova",
                "job_role": "Python Developer"
            }
        )

    monkeypatch.setattr(
        email_processor,
        "extract_job_description",
        fake_extract_job_description
    )

    result = email_processor.process_jd_attachments(
    fake_emails,
    db_path=tmp_path / "duplicate_test.db"
)

    assert result[0]["jd_results"][0]["status"] == "success"
    assert result[1]["jd_results"][0]["status"] == "duplicate"

    # Gemini should be called only once
    assert len(gemini_calls) == 1

    print("Duplicate JD detection integration successful!")
