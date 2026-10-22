from google import genai
from dotenv import load_dotenv

import os
import time

from schemas import ResumeSkillAnalysis


load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


def extract_resume_skills(resume_text):

    prompt = f"""
You are a resume skill extraction system for CareerCopilotAI.

Analyze the following resume and extract the technical and
professional skills explicitly mentioned in it.

Resume:
{resume_text}

Extract:
- Programming languages
- Frameworks and libraries
- Databases
- Cloud technologies
- AI/ML technologies
- Developer tools
- Relevant technical concepts

Important:
- Only extract skills that are explicitly supported by the resume.
- Do not infer skills simply because a project may normally require them.
- Keep skill names concise and standardized.
- Avoid duplicates.
- Return only the requested structured information.
"""

    for attempt in range(3):

        try:

            response = client.interactions.create(
                model="gemini-3.8-flash",
                input=prompt,
                response_format={
                    "type": "text",
                    "mime_type": "application/json",
                    "schema": ResumeSkillAnalysis.model_json_schema()
                }
            )

            result = ResumeSkillAnalysis.model_validate_json(
                response.output_text
            )

            return result

        except Exception as e:

            error_message = str(e)

            if "503" in error_message and attempt < 2:

                time.sleep(3)

                continue

            return {
                "error": (
                    "Resume skill extraction temporarily unavailable: "
                    + error_message
                )
            }


if __name__ == "__main__":

    sample_resume = """
    Computer Science student with experience in Python, SQL,
    FastAPI, PostgreSQL and Machine Learning.

    Built a resume analysis application using FastAPI and
    PostgreSQL. Worked with Docker and GitHub.
    """

    result = extract_resume_skills(sample_resume)

    print("\nRESUME SKILLS:")
    print(result)