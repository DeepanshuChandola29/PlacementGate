
from modules.jd_extraction.jd_extractor import extract_job_description


sample_jd = """
Company Name: ABC Technologies

Job Role: Python Developer

Qualification: B.Tech / B.E

Eligible Branches:
Computer Science, Information Technology

Minimum CGPA: 7.0

Graduation Batch: 2027

Backlogs: No active backlogs allowed.

Application Deadline: 30 January 2027
"""


try:
    result = extract_job_description(sample_jd)

    print("\nGemini JD Extraction Successful!\n")

    print(result.model_dump_json(indent=4))

except Exception as e:
    print("JD Extraction Failed:", str(e))
