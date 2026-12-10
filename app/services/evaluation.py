from typing import Any, Callable

from app.models.parsed_job import ParsedJob
from app.services.llm_extractor import ExtractionError
from app.services.skill_normalizer import normalize_skill


def skill_counts(predicted, expected):
    predicted_skills = {normalize_skill(skill) for skill in predicted}
    expected_skills = {normalize_skill(skill) for skill in expected}
    tp = len(predicted_skills & expected_skills)
    fp = len(predicted_skills - expected_skills)
    fn = len(expected_skills - predicted_skills)
    return {"tp": tp, "fp": fp, "fn": fn}


def aggregate_scores(all_counts):
    total_tp = sum(counts["tp"] for counts in all_counts)
    total_fp = sum(counts["fp"] for counts in all_counts)
    total_fn = sum(counts["fn"] for counts in all_counts)

    precision = total_tp / (total_tp + total_fp) if (total_tp + total_fp) > 0 else 0
    recall = total_tp / (total_tp + total_fn) if (total_tp + total_fn) > 0 else 0
    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0

    return {"precision": precision, "recall": recall, "f1": f1}


def _normalize_title(title: str) -> str:
    return title.strip().casefold()


def _by_key(skills) -> dict[str, str]:
    return {normalize_skill(skill): skill for skill in skills}


def evaluate_case(
    case: dict[str, Any], extract: Callable[[str], ParsedJob]
) -> dict[str, Any]:
    expected = case["expected"]
    raw_response = None

    try:
        parsed = extract(case["text"])
    except ExtractionError as error:
        parsed = None
        raw_response = error.raw_response

    ok = parsed is not None
    predicted_skills = parsed.required_skills if ok else []
    predicted_by_key = _by_key(predicted_skills)
    expected_by_key = _by_key(expected["required_skills"])

    return {
        "id": case["id"],
        "split": case["split"],
        "language": case["language"],
        "failed": not ok,
        "raw_response": raw_response,
        "title": parsed.title if ok else None,
        "expected_title": expected["title"],
        "title_hit": ok and _normalize_title(parsed.title) == _normalize_title(expected["title"]),
        "experience_years": parsed.experience_years if ok else None,
        "expected_experience_years": expected["experience_years"],
        "experience_hit": ok and parsed.experience_years == expected["experience_years"],
        "skills": skill_counts(predicted_skills, expected["required_skills"]),
        "missing": sorted(
            expected_by_key[key] for key in expected_by_key.keys() - predicted_by_key.keys()
        ),
        "extra": sorted(
            predicted_by_key[key] for key in predicted_by_key.keys() - expected_by_key.keys()
        ),
    }