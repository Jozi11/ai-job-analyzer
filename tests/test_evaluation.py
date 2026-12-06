import pytest

from app.models.parsed_job import ParsedJob
from app.services.evaluation import aggregate_scores, evaluate_case, skill_counts
from app.services.llm_extractor import ExtractionError


def test_skill_counts():
    counts = skill_counts(predicted=["Python", "Git"], expected=["Python", "SQL"])
    assert counts == {"tp": 1, "fp": 1, "fn": 1}


def test_skill_counts_ignores_spelling_variants():
    counts = skill_counts(predicted=["REST API", "Postgres"], expected=["REST APIs", "PostgreSQL"])
    assert counts == {"tp": 2, "fp": 0, "fn": 0}


def test_aggregate_scores():
    all_counts = [
        {"tp": 1, "fp": 1, "fn": 1},
        {"tp": 3, "fp": 0, "fn": 1},
    ]
    scores = aggregate_scores(all_counts)
    assert scores["precision"] == 4 / 5
    assert scores["recall"] == 4 / 6
    assert round(scores["f1"], 4) == round(2 * (4 / 5) * (4 / 6) / (4 / 5 + 4 / 6), 4)


def test_aggregate_scores_without_predictions():
    scores = aggregate_scores([{"tp": 0, "fp": 0, "fn": 2}])
    assert scores["precision"] == 0.0
    assert scores["recall"] == 0.0
    assert scores["f1"] == 0.0


CASE = {
    "id": "t-01",
    "split": "dev",
    "language": "en",
    "text": "Data Analyst\nPython and SQL, 2 years.",
    "expected": {
        "title": "Data Analyst",
        "required_skills": ["Python", "SQL"],
        "experience_years": 2,
    },
}


def test_successful_extraction_is_scored():
    def extract(text):
        return ParsedJob(title="Data Analyst", required_skills=["Python"], experience_years=2)

    result = evaluate_case(CASE, extract)

    assert result["failed"] is False
    assert result["title_hit"] is True
    assert result["experience_hit"] is True
    assert result["skills"] == {"tp": 1, "fp": 0, "fn": 1}


def test_extraction_error_counts_as_failure():
    def extract(text):
        raise ExtractionError("invalid", raw_response="garbage")

    result = evaluate_case(CASE, extract)

    assert result["failed"] is True
    assert result["title_hit"] is False
    assert result["experience_hit"] is False
    assert result["skills"] == {"tp": 0, "fp": 0, "fn": 2}


def test_other_errors_are_not_swallowed():
    def extract(text):
        raise ConnectionError("network down")

    with pytest.raises(ConnectionError):
        evaluate_case(CASE, extract)


def test_missing_and_extra_use_normalized_names():
    case = {
        **CASE,
        "expected": {**CASE["expected"], "required_skills": ["REST APIs", "PostgreSQL"]},
    }

    def extract(text):
        return ParsedJob(
            title="Data Analyst", required_skills=["REST API", "Kafka"], experience_years=2
        )

    result = evaluate_case(case, extract)

    assert result["skills"] == {"tp": 1, "fp": 1, "fn": 1}
    assert result["missing"] == ["PostgreSQL"]
    assert result["extra"] == ["Kafka"]


def test_failure_keeps_raw_response():
    def extract(text):
        raise ExtractionError("invalid", raw_response="garbage")

    assert evaluate_case(CASE, extract)["raw_response"] == "garbage"