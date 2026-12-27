import re

# Different names for the same skill, in lowercase
SKILL_ALIASES = {
    "postgres": "postgresql",
    "postgre sql": "postgresql",
    "k8s": "kubernetes",
}


def normalize_skill(skill):
    name = " ".join(skill.lower().split())
    return SKILL_ALIASES.get(name, name)


def text_mentions_skill(text, skill):
    """Whole-word search that also works for names like C++ and C#."""
    target = normalize_skill(skill)
    names = {target} | {
        alias for alias, name in SKILL_ALIASES.items() if name == target
    }

    for name in names:
        # \b fails next to symbols, so only guard an end that is a word character
        end = r"(?!\w)" if name[-1].isalnum() else ""
        if re.search(r"(?<!\w)" + re.escape(name) + end, text.lower()):
            return True

    return False


def match_job_skills(resume_skills, job_required_skills, job_preferred_skills):

    resume_skills_lower = {
        normalize_skill(skill): skill
        for skill in resume_skills
    }

    matched_required = []
    missing_required = []

    for skill in job_required_skills:

        if normalize_skill(skill) in resume_skills_lower:
            matched_required.append(skill)
        else:
            missing_required.append(skill)

    matched_preferred = []
    missing_preferred = []

    for skill in job_preferred_skills:

        if normalize_skill(skill) in resume_skills_lower:
            matched_preferred.append(skill)
        else:
            missing_preferred.append(skill)

    return {
        "matched_required_skills": matched_required,
        "missing_required_skills": missing_required,
        "matched_preferred_skills": matched_preferred,
        "missing_preferred_skills": missing_preferred
    }
