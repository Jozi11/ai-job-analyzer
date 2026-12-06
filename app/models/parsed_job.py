from pydantic import BaseModel, Field

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field


class ParsedJob(BaseModel):
    title: str
    required_skills: list[str] = Field(default_factory=list)
    experience_years: int | None = None


class JobTextRequest(BaseModel):
    text: str = Field(min_length=20)


class LLMJobOutput(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    title: str = Field(min_length=1)
    required_skills: list[str]
    experience_years: Annotated[int, Field(ge=0)] | None
    