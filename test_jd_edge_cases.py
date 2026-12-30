
from modules.jd_extraction.jd_extractor import (
    extract_job_description
)


# Test 1: CGPA instead of percentage
jd_cgpa = """
Company: ABC Technologies
Role: Software Engineer
Degree: B.Tech
Branches: CSE, IT
Graduation Batch: 2027
Minimum CGPA: 7.5
No active backlogs allowed.
"""

# Test 2: Both percentage and CGPA
jd_both = """
Company: XYZ Technologies
Role: Graduate Trainee
Degree: B.Tech
Branches: CSE, IT
Graduation Batch: 2027
Minimum CGPA: 7.0
Minimum Percentage: 65%
Maximum active backlogs allowed: 1
"""

# Test 3: No academic threshold
jd_no_threshold = """
Company: Tech Solutions
Role: Python Developer
Degree: B.Tech
Branches: CSE, IT
Graduation Batch: 2027
No active backlogs allowed.
"""


def run_test(name, jd, expected_cgpa, expected_percentage):
    result = extract_job_description(jd)

    print(f"\n{name}")
    print(result.model_dump_json(indent=4))

    assert result.min_cgpa == expected_cgpa
    assert result.min_percentage == expected_percentage

    if expected_cgpa is None and expected_percentage is None:
        assert "academic_threshold" in result.missing_information

    else:
        assert "academic_threshold" not in result.missing_information

    print(f"{name}: PASSED")


run_test(
    "CGPA Test",
    jd_cgpa,
    7.5,
    None
)

run_test(
    "Both Academic Criteria Test",
    jd_both,
    7.0,
    65.0
)

run_test(
    "No Academic Threshold Test",
    jd_no_threshold,
    None,
    None
)

print("\nAll edge-case tests passed!")
