from dataclasses import dataclass, field
from uuid import uuid4

from app.agents.interview_graph import interview_graph
from app.schemas.interview import InterviewStartRequest, InterviewTurn


@dataclass
class Session:
    role: str
    skills: list[str]
    difficulty: str
    candidate_summary: str
    planned_topics: list[str]
    opening_question: str
    current_question: str = ""
    current_topic: str = "fundamentals"
    covered_topics: list[str] = field(default_factory=list)
    recent_answers: list[str] = field(default_factory=list)
    asked_questions: list[str] = field(default_factory=list)
    latest_feedback: str | None = None


class InterviewService:
    def __init__(self) -> None:
        self.sessions: dict[str, Session] = {}

    async def start(self, request: InterviewStartRequest) -> InterviewTurn:
        plan = request.interview_plan
        planned_topics = plan.topics if plan else request.skills
        session_id = str(uuid4())
        session = Session(
            role=plan.role if plan else request.role,
            skills=request.skills,
            difficulty=plan.difficulty if plan else request.difficulty,
            candidate_summary=request.candidate_summary,
            planned_topics=planned_topics,
            opening_question=plan.opening_question if plan else "",
            current_topic=planned_topics[0] if planned_topics else "fundamentals",
        )
        self.sessions[session_id] = session
        await self._advance(session)
        return self._turn(session_id)

    async def answer(self, session_id: str, answer: str) -> InterviewTurn:
        session = self.sessions.get(session_id)
        if not session:
            raise KeyError(session_id)
        session.covered_topics.append(session.current_topic)
        session.recent_answers = (session.recent_answers + [answer])[-2:]
        session.opening_question = ""
        await self._advance(session)
        return self._turn(session_id)

    async def _advance(self, session: Session) -> None:
        result = await interview_graph.ainvoke({
            "role": session.role,
            "skills": session.skills,
            "difficulty": session.difficulty,
            "planned_topics": session.planned_topics,
            "current_topic": session.current_topic,
            "current_question": session.current_question,
            "opening_question": session.opening_question,
            "recent_answers": session.recent_answers,
            "covered_topics": session.covered_topics,
            "asked_questions": session.asked_questions,
            "question": "",
            "topic": session.current_topic,
            "feedback": None,
        })
        session.current_question = result["question"]
        session.current_topic = result["topic"]
        session.latest_feedback = result["feedback"]
        session.asked_questions.append(session.current_question)

    def _turn(self, session_id: str) -> InterviewTurn:
        session = self.sessions[session_id]
        return InterviewTurn(
            session_id=session_id,
            question=session.current_question,
            topic=session.current_topic,
            difficulty=session.difficulty,
            covered_topics=session.covered_topics,
            turn_count=len(session.recent_answers),
            feedback=session.latest_feedback,
        )


interview_service = InterviewService()
