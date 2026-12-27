import pytest

import database
import main
from models import User


def register(client, **changes):
    body = {"full_name": "Test", "email": "user@example.com", "password": "Passw0rd!"}
    return client.post("/register", json={**body, **changes})


def test_register_login_and_me(client, auth):
    response = client.get("/me", headers=auth())
    assert response.status_code == 200
    assert response.json() == {"full_name": "Test", "email": "user@example.com"}


@pytest.mark.parametrize("email", ["user@example.com", " USER@Example.com "])
def test_duplicate_email_returns_409(client, email):
    assert register(client).status_code == 200
    response = register(client, email=email)
    assert response.status_code == 409
    assert "already exists" in response.json()["detail"]


def test_duplicate_caught_by_database_returns_409(client, monkeypatch):
    """Two signups at once: the check passes, then the unique constraint fires."""
    register(client)
    monkeypatch.setattr(main.func, "lower", lambda column: "never matches", raising=False)
    assert register(client).status_code == 409
    with database.SessionLocal() as db:
        assert db.query(User).count() == 1


@pytest.mark.parametrize(
    "changes",
    [
        {"email": "notanemail"},
        {"email": "a@b"},
        {"email": "a b@example.com"},
        {"password": ""},
        {"password": "short"},
        {"password": "x" * 73},
        {"full_name": "   "},
    ],
)
def test_invalid_registration_returns_422(client, changes):
    assert register(client, **changes).status_code == 422
    with database.SessionLocal() as db:
        assert db.query(User).count() == 0


def test_login_ignores_email_case(client):
    register(client)
    response = client.post(
        "/login", data={"username": "User@Example.COM", "password": "Passw0rd!"}
    )
    assert response.status_code == 200


def test_bad_credentials_and_tokens_return_401(client):
    register(client)
    bad = client.post("/login", data={"username": "user@example.com", "password": "wrong"})
    assert bad.status_code == 401
    assert client.get("/me").status_code == 401
    assert client.get("/me", headers={"Authorization": "Bearer bad"}).status_code == 401


def test_expired_token_returns_401(client, auth, monkeypatch):
    monkeypatch.setattr("auth.ACCESS_TOKEN_EXPIRE_MINUTES", -1)
    assert client.get("/me", headers=auth()).status_code == 401
