
import pytest
from pydantic import ValidationError

from modules.jd_extraction.jd_schema import JobDescriptionSchema


def test_valid_job_description():
    jd = JobDescriptionSchema(
        company_name="ABC Technologies",
        job_role="Python Developer",
        min_cgpa=7.0,
        max_active_backlogs=0
    )

    assert jd.company_name == "ABC Technologies"
    assert jd.min_cgpa == 7.0
    assert jd.max_active_backlogs == 0


def test_missing_information():
    jd = JobDescriptionSchema(
        company_name="ABC Technologies"
    )

    assert jd.min_cgpa is None
    assert jd.eligible_branches is None


def test_invalid_cgpa():
    with pytest.raises(ValidationError):
        JobDescriptionSchema(min_cgpa=12.0)


def test_negative_backlogs():
    with pytest.raises(ValidationError):
        JobDescriptionSchema(max_active_backlogs=-1)
