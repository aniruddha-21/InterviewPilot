from pydantic import BaseModel, Field


class CandidateProfile(BaseModel):
    name: str | None = None
    role: str = "Python Developer"
    difficulty: str = "mid"
    skills: list[str] = Field(default_factory=list)
    experience_summary: str
    projects: list[str] = Field(default_factory=list)
    raw_resume_text: str


class ResumeInsight(BaseModel):
    name: str | None = None
    role: str = "Python Developer"
    difficulty: str = Field(default="mid", pattern="^(junior|mid|senior)$")
    skills: list[str] = Field(default_factory=list, max_length=20)
    years_of_experience: float | None = Field(default=None, ge=0, le=60)
    experience_summary: str = Field(min_length=1, max_length=1_200)
    projects: list[str] = Field(default_factory=list, max_length=6)
    strengths: list[str] = Field(default_factory=list, max_length=6)
    interview_focus_areas: list[str] = Field(default_factory=list, max_length=6)


class ResumeAnalysis(BaseModel):
    profile: ResumeInsight
    extracted_text_characters: int
