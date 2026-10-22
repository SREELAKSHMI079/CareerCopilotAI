def calculate_job_match_score(
    matched_required,
    total_required,
    matched_preferred,
    total_preferred
):

    if total_required > 0:
        required_score = (
            matched_required / total_required
        ) * 80
    else:
        required_score = 80

    if total_preferred > 0:
        preferred_score = (
            matched_preferred / total_preferred
        ) * 20
    else:
        preferred_score = 20

    final_score = required_score + preferred_score

    return round(final_score, 2)
