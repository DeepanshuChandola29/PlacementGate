
from modules.email_ingestion.email_classifier import classify_email


def test_job_description_email():
    result = classify_email(
        subject="Python Developer Job Description",
        body="We are hiring Python developers. Check eligibility criteria.",
        attachment_names=["Python_JD.pdf"]
    )
    assert result == "job_description"


def test_placement_notification():
    result = classify_email(
        subject="Campus Placement Drive",
        body="Our company is hiring fresh graduates."
    )
    assert result == "placement_notification"


def test_assessment_notification():
    result = classify_email(
        subject="Communication Assessment",
        body="Your online test is scheduled."
    )
    assert result == "assessment_notification"


def test_interview_notification():
    result = classify_email(
        subject="Technical Interview Invitation",
        body="Your interview round is scheduled."
    )
    assert result == "interview_notification"


def test_other_email():
    result = classify_email(
        subject="Monthly Newsletter",
        body="Here are this month's company updates."
    )
    assert result == "other"
