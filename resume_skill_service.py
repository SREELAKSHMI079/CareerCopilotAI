from gemini_client import generate_structured
from schemas import ResumeSkillAnalysis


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

    return generate_structured(prompt, ResumeSkillAnalysis)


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