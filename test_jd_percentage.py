
from modules.jd_extraction.jd_extractor import extract_job_description


sample_jd = """
Company: XYZ Technologies

Role: Graduate Engineer Trainee

Qualification: B.Tech / B.E

Eligible Branches: CSE, IT, ECE

Minimum academic percentage: 60%

Graduation Batch: 2027

No active backlogs allowed.
"""

result = extract_job_description(sample_jd)

print("\nPercentage Extraction Test\n")
print(result.model_dump_json(indent=4))

assert result.min_percentage == 60.0
assert result.min_cgpa is None
assert result.max_active_backlogs == 0

print("\nAll percentage extraction checks passed!")
