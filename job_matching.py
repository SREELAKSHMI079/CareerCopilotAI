def match_job_skills(resume_skills, job_required_skills, job_preferred_skills):

    resume_skills_lower = {
        skill.lower(): skill
        for skill in resume_skills
    }

    matched_required = []
    missing_required = []

    for skill in job_required_skills:

        if skill.lower() in resume_skills_lower:
            matched_required.append(skill)
        else:
            missing_required.append(skill)

    matched_preferred = []
    missing_preferred = []

    for skill in job_preferred_skills:

        if skill.lower() in resume_skills_lower:
            matched_preferred.append(skill)
        else:
            missing_preferred.append(skill)

    return {
        "matched_required_skills": matched_required,
        "missing_required_skills": missing_required,
        "matched_preferred_skills": matched_preferred,
        "missing_preferred_skills": missing_preferred
    }
