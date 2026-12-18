from pydantic import BaseModel, Field


class InterviewPlan(BaseModel):
    role: str
    difficulty: str
    estimated_minutes: int = Field(ge=10, le=90)
    opening_question: str = Field(min_length=1)
    topics: list[str] = Field(min_length=3, max_length=6)
    evaluation_criteria: list[str] = Field(min_length=3, max_length=6)


class InterviewStartRequest(BaseModel):
    role: str = "Python Developer"
    skills: list[str] = Field(default_factory=list)
    difficulty: str = "mid"
    candidate_summary: str = Field(default="", max_length=1_500)
    interview_plan: InterviewPlan | None = None


class AnswerRequest(BaseModel):
    answer: str = Field(min_length=1, max_length=8000)


class InterviewTurn(BaseModel):
    session_id: str
    question: str
    topic: str
    difficulty: str
    covered_topics: list[str]
    turn_count: int
    feedback: str | None = None


class InterviewPlanRequest(BaseModel):
    role: str = "Python Developer"
    difficulty: str = "mid"
    candidate_skills: list[str] = Field(default_factory=list)
    candidate_summary: str = Field(min_length=1, max_length=1_500)
    focus_areas: list[str] = Field(default_factory=list)


__all__ = ["AnswerRequest", "InterviewPlan", "InterviewPlanRequest", "InterviewStartRequest", "InterviewTurn"]

