from app.models.matching import CandidateProfile, MatchResult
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