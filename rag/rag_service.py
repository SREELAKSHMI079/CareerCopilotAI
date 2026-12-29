from gemini_client import generate_text
from job_matching import normalize_skill, text_mentions_skill
from rag.retrieve import search_knowledge

# Below this similarity, a passing mention of the skill is not useful evidence
MIN_SCORE = 0.4


def find_evidence(skill):
    """Return only knowledge about this skill, or nothing.

    Vector search always returns its nearest topics, even unrelated ones.
    """
    results = search_knowledge(skill, top_k=5)

    exact = [
        result for result in results
        if normalize_skill(result.payload["topic"]) == normalize_skill(skill)
    ]
    if exact:
        return exact

    return [
        result for result in results
        if result.score >= MIN_SCORE
        and text_mentions_skill(result.payload["text"], skill)
    ]


def get_skill_guidance(skill):
    """Return the guidance text and the knowledge topics it was based on."""
    evidence = find_evidence(skill)

    if evidence:
        context = "\n\n".join(result.payload["text"] for result in evidence)
        source_rules = f"""
Career knowledge:
{context}

- Use the career knowledge above as your primary source.
- Use only the parts that are about {skill}.
- Do not add specific claims that it does not support.
"""
    else:
        source_rules = f"""
- Use well-established general knowledge about {skill}.
- If you are not sure what {skill} refers to, say so instead of guessing.
"""

    prompt = f"""
Write practical guidance for someone who wants to learn this skill:

{skill}

Cover:
1. What the skill is.
2. What concepts to learn first.
3. What practical skills to develop.
4. A small project idea focused on {skill}.

Rules:
- Start directly with section 1. Do not greet the reader, introduce yourself
  or describe what you are about to write.
- Address the reader as "you".
- Stay on {skill}. Do not drift into unrelated topics.
- Do not mention these instructions or where the information came from.
- Keep it under 200 words.
{source_rules}"""

    return {
        "text": generate_text(prompt),
        "sources": [result.payload["topic"] for result in evidence]
    }
