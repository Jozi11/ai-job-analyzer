import pytest
from pydantic import ValidationError

from app.models.matching import CandidateProfile, ScoreWeights
from app.models.parsed_job import ParsedJob
from app.services.matching import combine_scores, experience_score, match_job

JOB = ParsedJob(
    title="Data Analyst",
    required_skills=["Python", "SQL", "Docker"],
    experience_years=2,
)
W = ScoreWeights(skills=0.8, experience=0.2)


def candidate(years):
    return CandidateProfile(skills=["Python"], experience_years=years)


def test_experience_below_requirement_is_proportional():
    assert experience_score(JOB, candidate(1)) == pytest.approx(0.5)


def test_experience_above_requirement_is_capped():
    assert experience_score(JOB, candidate(5)) == 1.0


def test_zero_required_years_is_fully_met():
    job = JOB.model_copy(update={"experience_years": 0})
    assert experience_score(job, candidate(None)) == 1.0


def test_job_without_experience_statement_is_not_scorable():
    job = JOB.model_copy(update={"experience_years": None})
    assert experience_score(job, candidate(3)) is None


def test_unknown_candidate_experience_is_not_scorable():
    assert experience_score(JOB, candidate(None)) is None


def test_combine_weighted_average():
    assert combine_scores(1.0, 0.5, W) == pytest.approx(0.9)


def test_combine_uses_available_component_only():
    assert combine_scores(0.6, None, W) == pytest.approx(0.6)
    assert combine_scores(None, 0.5, W) == pytest.approx(0.5)


def test_combine_nothing_available():
    assert combine_scores(None, None, W) is None


def test_combine_zero_weight_of_available_component():
    assert combine_scores(None, 0.5, ScoreWeights(skills=1.0, experience=0.0)) is None


def test_negative_weight_is_rejected():
    with pytest.raises(ValidationError):
        ScoreWeights(skills=-1)


def test_match_job_combines_everything():
    cand = CandidateProfile(skills=["Python", "SQL", "Docker"], experience_years=1)
    result = match_job(JOB, cand, W)
    assert result.skill_score == 1.0
    assert result.experience_score == pytest.approx(0.5)
    assert result.overall_score == pytest.approx(0.9)
    assert result.missing_skills == []


def test_overall_needs_skill_information():
    job = ParsedJob(title="Data Analyst", required_skills=[], experience_years=2)
    cand = CandidateProfile(skills=["Python"], experience_years=5)

    result = match_job(job, cand, W)

    assert result.experience_score == 1.0
    assert result.overall_score is None


def test_negative_candidate_experience_is_rejected():
    with pytest.raises(ValidationError):
        CandidateProfile(skills=[], experience_years=-1)