import re
from pathlib import Path

import pytest

from job_matching import match_job_skills, text_mentions_skill
from job_score import calculate_job_match_score
from role_skills import ROLE_SKILLS


@pytest.mark.parametrize(
    "text, skill, expected",
    [
        ("Python, C++, SQL", "c++", True),
        ("Modern C++17", "c++", True),
        ("Unity and C#.", "c#", True),
        ("Languages: C", "c++", False),
        ("C++ only", "c#", False),
        ("JavaScript", "java", False),
        ("GitHub", "git", False),
        ("Node.js apps", "node.js", True),
        ("Used Postgres daily", "postgresql", True),
        ("Used PostgreSQL daily", "postgresql", True),
        ("PostgreSQL", "sql", False),
    ],
)
def test_text_mentions_skill(text, skill, expected):
    assert text_mentions_skill(text, skill) is expected


@pytest.mark.parametrize(
    "resume, job", [("PostgreSQL", "Postgres"), ("postgres", "PostgreSQL")]
)
def test_postgres_names_match_and_keep_job_wording(resume, job):
    match = match_job_skills([resume], [job], [job, "MySQL"])
    assert match["matched_required_skills"] == [job]
    assert match["missing_preferred_skills"] == ["MySQL"]


@pytest.mark.parametrize(
    "counts, score",
    [
        ((0, 0, 0, 0), 0),
        ((0, 5, 0, 0), 0),
        ((0, 0, 0, 3), 0),
        ((2, 4, 0, 0), 50),
        ((2, 4, 1, 2), 50),
        ((3, 3, 0, 2), 80),
        ((3, 3, 2, 2), 100),
    ],
)
def test_job_score(counts, score):
    assert calculate_job_match_score(*counts) == score


def test_every_frontend_role_exists_in_backend():
    page = Path(__file__).parent.parent / "frontend/src/pages/ResumeAnalysis.tsx"
    block = re.search(r"const ROLES = \[(.*?)\];", page.read_text(), re.S).group(1)
    roles = re.findall(r'"([^"]+)"', block)
    assert {"Cloud Engineer", "DevOps Engineer"} <= set(roles)
    assert set(roles) <= set(ROLE_SKILLS)
