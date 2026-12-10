from app.models.matching import CandidateProfile, MatchResult, ScoreWeights
from app.models.parsed_job import ParsedJob
from app.services.skill_normalizer import normalize_skill


def match_skills(job: ParsedJob, candidate: CandidateProfile) -> MatchResult:
    candidate_keys = {normalize_skill(skill) for skill in candidate.skills}
    matched_skills = []
    missing_skills = []
    seen = set()

    for skill in job.required_skills:
        key = normalize_skill(skill)
        if key in seen:
            continue
        seen.add(key)
        if key in candidate_keys:
            matched_skills.append(skill)
        else:
            missing_skills.append(skill)

    total = len(matched_skills) + len(missing_skills)
    skill_score = len(matched_skills) / total if total else None

    return MatchResult(
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        skill_score=skill_score,
    )


def experience_score(
    job: ParsedJob, candidate: CandidateProfile
) -> float | None:
    required_years = job.experience_years
    if required_years is None:
        return None
    if required_years == 0:
        return 1.0
    if candidate.experience_years is None:
        return None
    return min(candidate.experience_years / required_years, 1.0)


def combine_scores(
    skill_score: float | None,
    experience_score: float | None,
    weights: ScoreWeights,
) -> float | None:
    components = [
        (weights.skills, skill_score),
        (weights.experience, experience_score),
    ]
    available = [
        (weight, value)
        for weight, value in components
        if value is not None
    ]
    total_weight = sum(weight for weight, _ in available)
    if total_weight == 0:
        return None
    return sum(weight * value for weight, value in available) / total_weight


def match_job(
    job: ParsedJob,
    candidate: CandidateProfile,
    weights: ScoreWeights | None = None,
) -> MatchResult:
    if weights is None:
        weights = ScoreWeights()
    result = match_skills(job, candidate)
    exp_score = experience_score(job, candidate)
    overall_score = (
        combine_scores(result.skill_score, exp_score, weights)
        if result.skill_score is not None
        else None
    )
    return result.model_copy(
        update={"experience_score": exp_score, "overall_score": overall_score}
    )