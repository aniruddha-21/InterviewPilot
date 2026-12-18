from pydantic import BaseModel, Field


class LLMTestRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=8_000)


class InterviewDecision(BaseModel):
    question: str = Field(min_length=1)
    topic: str = Field(min_length=1)
    difficulty: str = Field(pattern="^(junior|mid|senior)$")
    follow_up: bool
    feedback: str = Field(default="", max_length=180)


class StructuredDecisionRequest(BaseModel):
    role: str = "Python Developer"
    skills: list[str] = Field(default_factory=list)
    current_topic: str = "fundamentals"
    answer: str = Field(min_length=1, max_length=8_000)
