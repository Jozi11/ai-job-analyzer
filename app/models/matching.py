from pydantic import BaseModel


class CandidateProfile(BaseModel):
    skills: list[str]


class MatchResult(BaseModel):
    matched_skills: list[str]
    missing_skills: list[str]
    skill_score: float | None