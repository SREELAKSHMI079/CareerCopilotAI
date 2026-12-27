def calculate_job_match_score(
    matched_required,
    total_required,
    matched_preferred,
    total_preferred
):

    # A category the job does not mention must not earn free points
    earned = 0
    available = 0

    if total_required > 0:
        earned += (matched_required / total_required) * 80
        available += 80

    if total_preferred > 0:
        earned += (matched_preferred / total_preferred) * 20
        available += 20

    if available == 0:
        return 0

    final_score = earned / available * 100

    return round(final_score, 2)
