from pydantic import BaseModel, Field


class CandidateProfile(BaseModel):
    name: str | None = None
    skills: list[str] = Field(default_factory=list)
    experience_summary: str
    projects: list[str] = Field(default_factory=list)
    raw_resume_text: str
