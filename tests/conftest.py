"""Test setup: temporary SQLite only, and no real Gemini or RAG calls."""
import os
import sys
import tempfile
import types
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# Set before importing the app: load_dotenv() does not replace existing values,
# so the real database URL and API key in .env are never used.
_tmp = tempfile.TemporaryDirectory()
os.environ.update(
    DATABASE_URL=f"sqlite:///{_tmp.name}/test.db",
    SECRET_KEY="test-secret-key-that-is-long-enough",
    ALGORITHM="HS256",
    ACCESS_TOKEN_EXPIRE_MINUTES="30",
    GEMINI_API_KEY="not-a-real-key",
    CORS_ORIGINS="",
)

# main.py creates tables on import, so check the target first.
import database  # noqa: E402

if database.engine.dialect.name != "sqlite":
    pytest.exit("Tests must only run against SQLite", returncode=1)

# The real module loads the embedding model and opens Qdrant.
_retrieve = types.ModuleType("rag.retrieve")
_retrieve.search_knowledge = lambda query, top_k=3: [
    types.SimpleNamespace(
        score=0.9, payload={"topic": query, "text": f"About {query}"}
    )
]
sys.modules["rag.retrieve"] = _retrieve

import gemini_client  # noqa: E402
import main  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402


@pytest.fixture(autouse=True)
def isolated_app(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "UPLOAD_DIR", str(tmp_path))
    with database.engine.begin() as connection:
        for table in reversed(database.Base.metadata.sorted_tables):
            connection.execute(table.delete())


class FakeGemini:
    """Stands in for the Gemini client. Set `reply` to a function of the prompt."""

    def __init__(self):
        self.calls = []
        self.reply = lambda prompt: "AI text"
        self.interactions = self

    def create(self, **kwargs):
        self.calls.append(kwargs)
        return types.SimpleNamespace(output_text=self.reply(kwargs["input"]))


@pytest.fixture(autouse=True)
def gemini(monkeypatch):
    """Used by every test, so none can reach the real API."""
    fake = FakeGemini()
    monkeypatch.setattr(gemini_client, "get_client", lambda: fake)
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    monkeypatch.delenv("GEMINI_TIMEOUT_SECONDS", raising=False)
    return fake


@pytest.fixture
def client():
    return TestClient(main.app, raise_server_exceptions=False)


@pytest.fixture
def auth(client):
    def _auth(email="user@example.com", password="Passw0rd!"):
        client.post(
            "/register",
            json={"full_name": "Test", "email": email, "password": password},
        )
        response = client.post(
            "/login", data={"username": email, "password": password}
        )
        return {"Authorization": f"Bearer {response.json()['access_token']}"}

    return _auth
