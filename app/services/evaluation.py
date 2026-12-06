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


def evaluate_case(
    case: dict[str, Any], extract: Callable[[str], ParsedJob]
) -> dict[str, Any]:
    expected = case["expected"]
    expected_skills = set(expected["required_skills"])

    try:
        parsed = extract(case["text"])
    except ExtractionError:
        title = None
        experience_years = None
        predicted_skills = set()
        skills = skill_counts([], expected_skills)
        title_hit = False
        experience_hit = False
        failed = True
    else:
        title = parsed.title
        experience_years = parsed.experience_years
        predicted_skills = set(parsed.required_skills)
        skills = skill_counts(parsed.required_skills, expected_skills)
        title_hit = _normalize_title(parsed.title) == _normalize_title(expected["title"])
        experience_hit = parsed.experience_years == expected["experience_years"]
        failed = False

    return {
        "id": case["id"],
        "split": case["split"],
        "language": case["language"],
        "title": title,
        "expected_title": expected["title"],
        "experience_years": experience_years,
        "expected_experience_years": expected["experience_years"],
        "title_hit": title_hit,
        "experience_hit": experience_hit,
        "skills": skills,
        "missing": sorted(expected_skills - predicted_skills),
        "extra": sorted(predicted_skills - expected_skills),
        "failed": failed,
    }
