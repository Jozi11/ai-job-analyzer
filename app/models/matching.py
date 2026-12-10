from pydantic import BaseModel, Field


class ScoreWeights(BaseModel):
    skills: float = Field(default=0.8, ge=0)
    experience: float = Field(default=0.2, ge=0)


class CandidateProfile(BaseModel):
    skills: list[str]
    experience_years: float | None = Field(default=None, ge=0)


class MatchResult(BaseModel):
    matched_skills: list[str]
    missing_skills: list[str]
    skill_score: float | None
    experience_score: float | None = None
    overall_score: float | None = None