import os
import re
import subprocess
import sys
from pathlib import Path

import main

ROOT = Path(__file__).resolve().parent.parent
LOCAL = "http://localhost:5173"


def preflight(client, origin):
    return client.options(
        "/login",
        headers={"Origin": origin, "Access-Control-Request-Method": "POST"},
    ).status_code


def test_cors_allows_local_frontend_only_by_default(client):
    assert preflight(client, LOCAL) == 200
    assert preflight(client, "https://other.example.com") == 400


def test_cors_origins_come_from_environment(monkeypatch):
    monkeypatch.setenv("CORS_ORIGINS", "https://a.example.com/, https://b.example.com,")
    assert main.get_cors_origins() == ["https://a.example.com", "https://b.example.com"]


def test_missing_secret_key_stops_startup():
    result = subprocess.run(
        [sys.executable, "-B", "-c", "import auth"],
        cwd=ROOT,
        env={**os.environ, "SECRET_KEY": ""},
        capture_output=True,
        text=True,
    )
    assert "SECRET_KEY is missing" in result.stderr


def test_env_example_lists_every_variable_and_has_no_secrets():
    example = dict(
        line.split("=", 1)
        for line in (ROOT / ".env.example").read_text().splitlines()
        if "=" in line and not line.startswith("#")
    )
    used = set()
    for path in [*ROOT.glob("*.py"), *ROOT.glob("rag/*.py")]:
        used |= set(re.findall(r'getenv\("([A-Z_]+)"', path.read_text()))
    assert set(example) == used
    assert example["SECRET_KEY"] == example["GEMINI_API_KEY"] == ""
