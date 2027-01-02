
def classify_email(
    subject: str,
    body: str = "",
    attachment_names: list[str] | None = None
) -> str:
    """
    Classify an email into a placement-related category.
    """

    subject = subject.lower()
    body = body.lower()
    attachment_names = attachment_names or []

    text = subject + " " + body

    # 1. Assessment notification
    assessment_keywords = [
        "assessment",
        "aptitude test",
        "communication test",
        "online test",
        "coding test",
        "test link",
        "exam schedule"
    ]

    if any(keyword in text for keyword in assessment_keywords):
        return "assessment_notification"

    # 2. Interview notification
    interview_keywords = [
        "interview schedule",
        "interview invitation",
        "technical interview",
        "interview round",
        "interview link"
    ]

    if any(keyword in text for keyword in interview_keywords):
        return "interview_notification"

    # 3. Job description
    jd_keywords = [
        "job description",
        "job title",
        "eligibility criteria",
        "required skills",
        "responsibilities",
        "qualification required",
        "role and responsibilities"
    ]

    has_supported_attachment = any(
        name.lower().endswith((".pdf", ".docx", ".txt"))
        for name in attachment_names
    )

    if any(keyword in text for keyword in jd_keywords):
        return "job_description"

    if has_supported_attachment and any(
        keyword in text
        for keyword in ["hiring", "job opening", "vacancy", "recruitment"]
    ):
        return "job_description"

    # 4. General placement notification
    placement_keywords = [
        "campus placement",
        "placement drive",
        "hiring",
        "job opportunity",
        "recruitment",
        "internship opportunity",
        "company is hiring"
    ]

    if any(keyword in text for keyword in placement_keywords):
        return "placement_notification"

    return "other"
