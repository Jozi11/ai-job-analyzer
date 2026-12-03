import pytest

from app.services.skill_normalizer import normalize_skill


def test_ignores_case_and_whitespace():
    assert normalize_skill("  python ") == normalize_skill("Python")
    assert normalize_skill("Power   BI") == normalize_skill("Power BI")


@pytest.mark.parametrize("variant", ["REST API", "REST APIs", "rest apis"])
def test_rest_api_variants(variant):
    assert normalize_skill(variant) == normalize_skill("REST APIs")


@pytest.mark.parametrize(
    "variant, canonical",
    [
        ("Postgres", "PostgreSQL"),
        ("sklearn", "scikit-learn"),
        ("scikit learn", "scikit-learn"),
        ("NodeJS", "Node.js"),
    ],
)
def test_known_synonyms(variant, canonical):
    assert normalize_skill(variant) == normalize_skill(canonical)


@pytest.mark.parametrize(
    "a, b",
    [("Java", "JavaScript"), ("Git", "GitLab"), ("SQL", "PostgreSQL"), ("C++", "C"), ("CI/CD", "CI")],
)
def test_different_skills_stay_different(a, b):
    assert normalize_skill(a) != normalize_skill(b)


def test_unknown_skill_is_kept():
    assert normalize_skill("Ahrefs") == normalize_skill("ahrefs")