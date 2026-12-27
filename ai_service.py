from gemini_client import generate_text


def analyze_resume_with_ai(resume_text, target_role):

    prompt = f"""
Analyze a resume for its owner, who will read your response.

Target role:
{target_role}

Resume:
{resume_text}

Analyze the resume for the target role.

Provide:
1. A short summary of the candidate's profile.
2. The candidate's strongest skills and experience relevant to the role.
3. Areas where the candidate could improve.
4. Specific suggestions for improving their resume for this role.

Rules:
- Start directly with section 1. Do not greet the reader, introduce yourself
  or describe what you are about to write.
- Address the reader as "you". Never assume gender from a name or anything
  else, and never use "he", "she", "him", "her" or "his".
- Only describe experience that the resume supports.
- Keep the response practical and concise.
"""

    return generate_text(prompt)
