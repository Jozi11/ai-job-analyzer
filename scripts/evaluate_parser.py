import json
from pathlib import Path
from typing import Any

from app.services.evaluation import aggregate_scores, evaluate_case
from app.services.job_parser import parse_job_text

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_PATH = PROJECT_ROOT / "data" / "eval" / "jobs.json"


def _rate(hits: int, total: int) -> float:
    return hits / total if total else 0.0


def summarize(results: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(results)
    return {
        "jobs": n,
        "errors": sum(r["failed"] for r in results),
        "title_rate": _rate(sum(r["title_hit"] for r in results), n),
        "experience_rate": _rate(sum(r["experience_hit"] for r in results), n),
        **aggregate_scores([r["skills"] for r in results]),
    }


def print_summary(label: str, summary: dict[str, Any]) -> None:
    print(
        f"{label:<8} n={summary['jobs']:<3} "
        f"fail={summary['errors']}/{summary['jobs']} "
        f"P={summary['precision']:.2f} R={summary['recall']:.2f} F1={summary['f1']:.2f} "
        f"title={summary['title_rate']:.0%} exp={summary['experience_rate']:.0%}"
    )


def describe_mismatch(r: dict[str, Any]) -> str | None:
    parts = []
    if r["missing"]:
        parts.append(f"missing={r['missing']}")
    if r["extra"]:
        parts.append(f"extra={r['extra']}")
    if not r["title_hit"]:
        parts.append(f"title: expected={r['expected_title']!r}, found={r['title']!r}")
    if not r["experience_hit"]:
        parts.append(
            f"experience: expected={r['expected_experience_years']!r}, "
            f"found={r['experience_years']!r}"
        )
    return f"  {r['id']}: " + " | ".join(parts) if parts else None


def main() -> None:
    with DATASET_PATH.open(encoding="utf-8") as f:
        jobs = json.load(f)

    results = [evaluate_case(job, parse_job_text) for job in jobs]

    print_summary("all", summarize(results))
    for split in sorted({r["split"] for r in results}):
        subset = [r for r in results if r["split"] == split]
        print_summary(split, summarize(subset))

    for language in sorted({r["language"] for r in results}):
        subset = [r for r in results if r["language"] == language]
        print_summary(language, summarize(subset))

    print("\nMismatches:")
    for r in results:
        line = describe_mismatch(r)
        if line:
                print(line)

if __name__ == "__main__":
    main()