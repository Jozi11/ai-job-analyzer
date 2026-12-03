import pytest

from app.services.job_parser import parse_job_text

JOB_TEXT = """Junior Data Analyst
We are looking for a junior data analyst with 2 years of experience.
Requirements: Python, SQL and basic statistics."""


def test_parse_title():
    assert parse_job_text(JOB_TEXT).title == "Junior Data Analyst"


def test_parse_skills():
    assert parse_job_text(JOB_TEXT).required_skills == ["Python", "SQL", "Statistics"]


def test_parse_experience_years():
    assert parse_job_text(JOB_TEXT).experience_years == 2


def test_no_experience_given():
    text = "Data Analyst\nYou know Python."
    assert parse_job_text(text).experience_years is None


def test_no_partial_skill_match():
    text = "Data Analyst\nExperience with GitLab and SQLite."
    assert parse_job_text(text).required_skills == []


def test_title_ignores_leading_blank_lines():
    text = "\n\nJunior Data Analyst\n..."
    assert parse_job_text(text).title == "Junior Data Analyst"


def test_experience_years_with_hyphen():
    text = "Data Analyst\nWe are looking for someone with 3-year experience."
    assert parse_job_text(text).experience_years == 3


def test_experience_years_with_plus_sign():
    text = "Data Analyst\nWe need 2+ years of experience."
    assert parse_job_text(text).experience_years == 2


def test_experience_years_german():
    text = "Data Analyst\nWir erwarten 3 Jahre Berufserfahrung."
    assert parse_job_text(text).experience_years == 3


def test_skill_alias_german():
    text = "Data Analyst\nKenntnisse in Statistik und Python."
    assert parse_job_text(text).required_skills == ["Python", "Statistics"]

def test_experience_years_range_uses_lower_bound():
    text = "DevOps Engineer\nWe need 3-5 years of experience."
    assert parse_job_text(text).experience_years == 3

@pytest.mark.parametrize(
    "suffix",
    ["(m/w/d)", "(w/m/x)", "(m/f/d)", "m/w/d", "(m/w/divers)", "(m / w / d)", "(M/W/D)"],
)
def test_title_strips_gender_suffix(suffix):
    text = f"Data Analyst {suffix}\nWe need Python."
    assert parse_job_text(text).title == "Data Analyst"