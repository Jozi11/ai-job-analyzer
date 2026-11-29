from pydantic import BaseModel, Field


class ParsedJob(BaseModel):
    title: str
    required_skills: list[str] = Field(default_factory=list)
    experience_years: int | None = None


class JobTextRequest(BaseModel):
    text: str = Field(min_length=20)