import pytest
from fastapi.testclient import TestClient

import main


@pytest.fixture
def client() -> TestClient:
    return TestClient(main.app, base_url="http://localhost:8000")


def test_unknown_host_is_rejected():
    client = TestClient(main.app, base_url="http://attacker.example:8000")
    assert client.get("/health").status_code == 400


def test_foreign_origin_cannot_write(client):
    response = client.post(
        "/ai/transcribe-audio",
        files={"audio": ("a.webm", b"x", "audio/webm")},
        headers={"Origin": "https://attacker.example"},
    )
    assert response.status_code == 403


@pytest.mark.parametrize("origin", ["null", "http://localhost:3001"])
def test_opaque_and_other_local_origins_cannot_write(client, origin):
    response = client.put("/settings", json={}, headers={"Origin": origin})
    assert response.status_code == 403


def test_foreign_origin_gets_no_cors_headers(client):
    response = client.get("/health", headers={"Origin": "https://attacker.example"})
    assert "access-control-allow-origin" not in response.headers


@pytest.mark.parametrize("origin", ["http://localhost:3000", "http://localhost:8000"])
def test_frontend_and_api_docs_pass_the_guard(client, origin):
    response = client.post("/health", headers={"Origin": origin})
    assert response.status_code == 405
