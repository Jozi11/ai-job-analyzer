from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

JOB_TEXT = """Junior Data Analyst
We are looking for a junior data analyst with 2 years of experience.
Requirements: Python, SQL and basic statistics."""


def test_parse_endpoint_returns_parsed_job():
    response = client.post("/jobs/parse", json={"text": JOB_TEXT})

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Junior Data Analyst"
    assert data["required_skills"] == ["Python", "SQL", "Statistics"]
    assert data["experience_years"] == 2


def test_parse_endpoint_rejects_short_text():
    response = client.post("/jobs/parse", json={"text": "Too short"})

    assert response.status_code == 422


def test_parse_endpoint_does_not_store_job():
    client.post("/jobs/parse", json={"text": JOB_TEXT})

    assert client.get("/jobs").json() == []