import pytest

from app.models.matching import CandidateProfile
from app.models.parsed_job import ParsedJob
from app.services.matching import match_skills

JOB = ParsedJob(
    title="Data Analyst",
    required_skills=["Python", "SQL", "Docker"],
    experience_years=2,
)


def test_matched_and_missing_follow_job_order():
    candidate = CandidateProfile(skills=["Docker", "Git", "Python"])
    result = match_skills(JOB, candidate)
    assert result.matched_skills == ["Python", "Docker"]
    assert result.missing_skills == ["SQL"]


def test_spelling_variants_match_and_keep_job_names():
    job = ParsedJob(title="Backend", required_skills=["PostgreSQL", "REST APIs"])
    candidate = CandidateProfile(skills=["postgres", "REST API"])
    result = match_skills(job, candidate)
    assert result.matched_skills == ["PostgreSQL", "REST APIs"]
    assert result.missing_skills == []


def test_skill_score_is_share_of_required_skills():
    candidate = CandidateProfile(skills=["Python"])
    assert match_skills(JOB, candidate).skill_score == pytest.approx(1 / 3)


def test_full_match_scores_one():
    candidate = CandidateProfile(skills=["Python", "SQL", "Docker", "Git"])
    assert match_skills(JOB, candidate).skill_score == 1.0


def test_empty_candidate_scores_zero():
    result = match_skills(JOB, CandidateProfile(skills=[]))
    assert result.skill_score == 0.0
    assert result.missing_skills == ["Python", "SQL", "Docker"]


def test_job_without_skills_is_not_scorable():
    job = ParsedJob(title="Data Analyst", required_skills=[])
    result = match_skills(job, CandidateProfile(skills=["Python"]))
    assert result.skill_score is None


def test_duplicate_job_skills_count_once():
    job = ParsedJob(title="Data Analyst", required_skills=["Python", "python", "SQL"])
    result = match_skills(job, CandidateProfile(skills=["SQL"]))
    assert result.matched_skills == ["SQL"]
    assert result.missing_skills == ["Python"]
    assert result.skill_score == pytest.approx(1 / 2)