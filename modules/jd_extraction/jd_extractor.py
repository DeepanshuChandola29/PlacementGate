
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from modules.jd_extraction.jd_schema import JobDescriptionSchema
from modules.jd_extraction.prompt import build_jd_extraction_prompt


load_dotenv()

MODEL_NAME = "gemini-3.5-flash-lite"


def get_gemini_client():
    """Create and return a Gemini API client."""

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in .env")

    return genai.Client(api_key=api_key)


def calculate_missing_information(data: JobDescriptionSchema) -> list[str]:
    """
    Calculate missing information using Python.

    Percentage and CGPA are alternative academic thresholds.
    """

    missing = []

    if not data.required_degree:
        missing.append("required_degree")

    if not data.graduation_batch:
        missing.append("graduation_batch")

    if not data.eligible_branches:
        missing.append("eligible_branches")

    # At least one academic threshold must be available.
    if data.min_cgpa is None and data.min_percentage is None:
        missing.append("academic_threshold")

    if data.max_active_backlogs is None:
        missing.append("max_active_backlogs")

    if not data.application_deadline:
        missing.append("application_deadline")

    return missing


def extract_job_description(jd_text: str) -> JobDescriptionSchema:
    """Extract structured eligibility information from a JD."""

    if not jd_text or not jd_text.strip():
        raise ValueError("Job description text cannot be empty.")

    client = get_gemini_client()
    prompt = build_jd_extraction_prompt(jd_text)

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=JobDescriptionSchema
        )
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    extracted_data = JobDescriptionSchema.model_validate_json(
        response.text
    )

    # Python calculates missing information instead of trusting Gemini.
    missing_fields = calculate_missing_information(extracted_data)

    return extracted_data.model_copy(
        update={"missing_information": missing_fields}
    )
