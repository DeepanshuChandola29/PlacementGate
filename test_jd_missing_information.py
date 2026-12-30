
from modules.jd_extraction.jd_extractor import extract_job_description


sample_jd = """
Company: ABC Technologies

Role: Software Developer

Qualification: B.Tech

Eligible Branches: CSE, IT

Minimum Percentage: 60%
"""

result = extract_job_description(sample_jd)

print("\nMissing Information Test\n")
print(result.model_dump_json(indent=4))

# Verify extracted information
assert result.company_name == "ABC Technologies"
assert result.job_role == "Software Developer"
assert result.min_percentage == 60.0

# Verify missing information
assert result.missing_information is not None

expected_missing = {
    "graduation_batch",
    "max_active_backlogs",
    "application_deadline"
}

actual_missing = set(result.missing_information)

assert expected_missing.issubset(actual_missing), (
    f"Expected missing fields: {expected_missing}. "
    f"Received: {actual_missing}"
)

print("\nAll missing information checks passed!")
