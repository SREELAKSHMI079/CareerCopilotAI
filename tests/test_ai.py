import json
import threading
import time

import pytest

import database
import gemini_client
from models import Resume, User

JOB = {"required_skills": ["Python", "Postgres"], "preferred_skills": ["AWS"],
       "responsibilities": [], "qualifications": []}


class ProviderError(Exception):
    def __init__(self, status_code):
        super().__init__("secret provider detail")
        self.status_code = status_code


class APITimeoutError(Exception):
    pass


@pytest.fixture
def resume(auth):
    headers = auth()
    with database.SessionLocal() as db:
        item = Resume(user_id=db.query(User).one().id, filename="r.pdf",
                      file_path="r.pdf", resume_text="Python, C++ and Docker")
        db.add(item)
        db.commit()
        return item.id, headers


def analyze(client, resume, role="Data Engineer"):
    return client.post(f"/resume/analyze/{resume[0]}", headers=resume[1],
                       json={"target_role": role})


def match(client, resume, text="Backend engineer"):
    return client.post("/job/analyze", headers=resume[1],
                       json={"resume_id": resume[0], "job_description": text})


def job_reply(job=JOB, skills=("Python", "PostgreSQL")):
    def reply(prompt):
        if "resume skill extraction" in prompt:
            return json.dumps({"skills": list(skills)})
        if "job description analyzer" in prompt:
            return json.dumps(job)
        return "Guidance text"
    return reply


def fail(error):
    def reply(prompt):
        raise error
    return reply


def test_analysis_uses_gemini_and_limits_guidance(client, resume, gemini):
    gemini.reply = lambda p: "Guide" if "learn this skill" in p else "Real analysis"
    body = analyze(client, resume).json()
    assert body["ai_analysis"] == "Real analysis"
    assert body["ai_error"] is None
    assert len(body["missing_skills"]) > 3
    assert list(body["rag_guidance"]) == body["missing_skills"][:3]
    assert body["guidance_sources"]["etl"] == ["etl"]
    assert len(gemini.calls) == 4
    assert any("Python, C++ and Docker" in call["input"] for call in gemini.calls)


@pytest.mark.parametrize("role", ["Cloud Engineer", "DevOps Engineer"])
def test_cloud_and_devops_roles(client, resume, role):
    response = analyze(client, resume, role)
    assert response.status_code == 200
    assert response.json()["found_skills"] == ["docker"]


def test_model_default_and_override(client, resume, gemini, monkeypatch):
    analyze(client, resume)
    assert {call["model"] for call in gemini.calls} == {"gemini-3.5-flash-lite"}
    gemini.calls.clear()
    monkeypatch.setenv("GEMINI_MODEL", "other-model")
    analyze(client, resume)
    assert {call["model"] for call in gemini.calls} == {"other-model"}


def test_calls_run_in_parallel(client, resume, gemini):
    """All four calls must be waiting together, or the barrier breaks."""
    barrier = threading.Barrier(4, timeout=5)

    def reply(prompt):
        barrier.wait()
        return "ok"

    gemini.reply = reply
    body = analyze(client, resume).json()
    assert body["ai_analysis"] == "ok"
    assert body["guidance_errors"] == {}


@pytest.mark.parametrize(
    "error, text",
    [
        (APITimeoutError("secret"), "too long"),
        (ProviderError(429), "usage limit"),
        (ProviderError(401), "API key"),
        (ProviderError(500), "temporarily unavailable"),
    ],
)
def test_failed_analysis_returns_error_not_fake_text(client, resume, gemini, error, text):
    gemini.reply = fail(error)
    response = analyze(client, resume)
    body = response.json()
    assert body["ai_analysis"] is None
    assert text in body["ai_error"]
    assert body["rag_guidance"] == {}
    assert len(body["guidance_errors"]) == 3
    assert body["found_skills"] == ["python"]
    assert "secret" not in response.text


def test_empty_reply_is_an_error(client, resume, gemini):
    gemini.reply = lambda prompt: "  "
    body = analyze(client, resume).json()
    assert body["ai_analysis"] is None and "empty" in body["ai_error"]


def test_one_guidance_failure_keeps_the_rest(client, resume, gemini):
    def reply(prompt):
        if "this skill:\n\netl\n" in prompt:
            raise ProviderError(500)
        return "ok"

    gemini.reply = reply
    body = analyze(client, resume).json()
    assert body["ai_analysis"] == "ok"
    assert list(body["guidance_errors"]) == ["etl"]
    assert len(body["rag_guidance"]) == 2


def test_overall_deadline(client, resume, gemini, monkeypatch):
    monkeypatch.setenv("GEMINI_TIMEOUT_SECONDS", "0.3")
    release = threading.Event()
    gemini.reply = lambda prompt: release.wait(5) and "late"
    start = time.monotonic()
    body = analyze(client, resume).json()
    elapsed = time.monotonic() - start
    release.set()
    assert elapsed < 2
    assert body["ai_analysis"] is None and "too long" in body["ai_error"]


def test_no_database_connection_held_during_ai(client, resume, gemini):
    held = []

    def reply(prompt):
        held.append(database.engine.pool.checkedout())
        return job_reply()(prompt)

    gemini.reply = reply
    assert analyze(client, resume).status_code == 200
    assert match(client, resume).status_code == 200
    assert set(held) == {0}


def test_job_match(client, resume, gemini):
    gemini.reply = job_reply()
    body = match(client, resume).json()
    assert body["matched_required_skills"] == ["Python", "Postgres"]
    assert body["match_score"] == 80
    assert body["rag_guidance"] == {"AWS": "Guidance text"}


@pytest.mark.parametrize("text", ["", "   \n"])
def test_blank_job_is_rejected_without_calling_gemini(client, resume, gemini, text):
    assert match(client, resume, text).status_code == 422
    assert gemini.calls == []


def test_job_without_skills_is_not_scored(client, resume, gemini):
    gemini.reply = job_reply({**JOB, "required_skills": [], "preferred_skills": []})
    response = match(client, resume)
    assert response.status_code == 422
    assert "No skills were found" in response.json()["detail"]


@pytest.mark.parametrize(
    "reply, status",
    [
        (fail(APITimeoutError("secret")), 504),
        (fail(ProviderError(503)), 503),
        (lambda prompt: "not json", 502),
    ],
)
def test_job_match_failure_status(client, resume, gemini, reply, status):
    gemini.reply = reply
    response = match(client, resume)
    assert response.status_code == status
    assert isinstance(response.json()["detail"], str)
    assert "secret" not in response.text


def test_missing_api_key_is_a_clear_error(monkeypatch):
    monkeypatch.undo()
    gemini_client.get_client.cache_clear()
    monkeypatch.setenv("GEMINI_API_KEY", "")
    with pytest.raises(gemini_client.AIServiceError, match="not configured"):
        gemini_client.get_client()
