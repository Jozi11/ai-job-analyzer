import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

JOB_TEXT = """Junior Data Analyst
We need 2 years of experience with Python, SQL and Docker."""


def post_match(candidate, **extra):
    return client.post("/match", json={"job_text": JOB_TEXT, "candidate": candidate, **extra})


def test_match_returns_parsed_job_and_scores():
    response = post_match({"skills": ["Python", "sql"], "experience_years": 1})

    assert response.status_code == 200
    data = response.json()
    assert data["job"]["title"] == "Junior Data Analyst"
    assert data["match"]["matched_skills"] == ["Python", "SQL"]
    assert data["match"]["missing_skills"] == ["Docker"]
    assert data["match"]["skill_score"] == pytest.approx(2 / 3)
    assert data["match"]["experience_score"] == pytest.approx(0.5)
    assert data["match"]["overall_score"] == pytest.approx(0.8 * (2 / 3) + 0.2 * 0.5)


def test_custom_weights_are_used():
    response = post_match(
        {"skills": ["Python"], "experience_years": 1},
        weights={"skills": 1.0, "experience": 0.0},
    )
    match = response.json()["match"]
    assert match["overall_score"] == pytest.approx(match["skill_score"])


def test_unknown_candidate_experience_gives_no_experience_score():
    match = post_match({"skills": ["Python"]}).json()["match"]
    assert match["experience_score"] is None
    assert match["overall_score"] == pytest.approx(match["skill_score"])


def test_too_short_job_text_is_rejected():
    response = client.post("/match", json={"job_text": "Too short", "candidate": {"skills": []}})
    assert response.status_code == 422


def test_negative_experience_is_rejected():
    assert post_match({"skills": [], "experience_years": -1}).status_code == 422


def test_match_does_not_store_anything():
    post_match({"skills": ["Python"]})
    assert client.get("/jobs").json() == []