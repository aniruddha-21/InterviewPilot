from pydantic import BaseModel, Field


class InterviewStartRequest(BaseModel):
    role: str = "Python Developer"
    skills: list[str] = Field(default_factory=list)
    difficulty: str = "mid"


class AnswerRequest(BaseModel):
    answer: str = Field(min_length=1, max_length=8000)


class InterviewTurn(BaseModel):
    session_id: str
    question: str
    topic: str
    difficulty: str
    covered_topics: list[str]
    turn_count: int
