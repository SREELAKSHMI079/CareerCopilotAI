from google import genai
from dotenv import load_dotenv

import os

from schemas import JobDescriptionAnalysis


load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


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

    try:

        response = client.interactions.create(
            model="gemini-3.8-flash",
            input=prompt,
            response_format={
                "type": "text",
                "mime_type": "application/json",
                "schema": JobDescriptionAnalysis.model_json_schema()
            }
        )

        result = JobDescriptionAnalysis.model_validate_json(
            response.output_text
        )

        return result

    except Exception as e:

        return {
            "error": f"Job description analysis temporarily unavailable: {str(e)}"
        }
