from gemini_client import generate_structured
from schemas import JobDescriptionAnalysis


def analyze_job_description(job_description):

    prompt = f"""
You are a job description analyzer for CareerCopilotAI.

Analyze the following job description and extract the important
information needed to compare the job with a candidate's resume.

Job Description:
{job_description}

Extract:

1. Required skills
2. Preferred skills
3. Responsibilities
4. Qualifications

Important:
- Extract skills directly relevant to the job.
- Keep skill names concise and standardized where possible.
- Do not invent requirements that are not present in the job description.
- Return the information according to the requested structure.
"""

    return generate_structured(prompt, JobDescriptionAnalysis)
