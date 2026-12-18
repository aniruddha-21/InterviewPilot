from dataclasses import dataclass, field
from uuid import uuid4

from app.agents.llm_service import get_llm
from app.schemas.interview import InterviewStartRequest, InterviewTurn


@dataclass
class Session:
    role: str
    skills: list[str]
    difficulty: str
    current_question: str
    current_topic: str
    covered_topics: list[str] = field(default_factory=list)
    recent_answers: list[str] = field(default_factory=list)


class InterviewService:
    def __init__(self) -> None:
        self.sessions: dict[str, Session] = {}

    async def start(self, request: InterviewStartRequest) -> InterviewTurn:
        skill_context = ", ".join(request.skills) or "core programming and problem solving"
        prompt = (
            f"You are a concise, realistic technical interviewer hiring a {request.role}. "
            f"Candidate skills: {skill_context}. Difficulty: {request.difficulty}. "
            "Ask exactly one specific opening technical question. Do not add greetings, hints, or evaluation."
        )
        question = (await get_llm().ainvoke(prompt)).content.strip()
        session_id = str(uuid4())
        topic = request.skills[0] if request.skills else "fundamentals"
        self.sessions[session_id] = Session(request.role, request.skills, request.difficulty, question, topic)
        return self._turn(session_id)

    async def answer(self, session_id: str, answer: str) -> InterviewTurn:
        session = self.sessions.get(session_id)
        if not session:
            raise KeyError(session_id)
        session.recent_answers.append(answer)
        session.recent_answers = session.recent_answers[-2:]
        history = "\n".join(f"Answer: {item}" for item in session.recent_answers)
        prompt = (
            f"You are interviewing a {session.role} at {session.difficulty} level. "
            f"Current topic: {session.current_topic}. Current question: {session.current_question}\n"
            f"Recent candidate answers:\n{history}\n"
            "Silently assess the answer, then ask exactly one concise next question. "
            "Use a follow-up if depth is missing; otherwise move to a complementary skill. "
            "Do not explain your assessment or say 'great'."
        )
        session.covered_topics.append(session.current_topic)
        session.current_question = (await get_llm().ainvoke(prompt)).content.strip()
        untested = [skill for skill in session.skills if skill not in session.covered_topics]
        session.current_topic = untested[0] if untested else session.current_topic
        return self._turn(session_id)

    def _turn(self, session_id: str) -> InterviewTurn:
        session = self.sessions[session_id]
        return InterviewTurn(
            session_id=session_id,
            question=session.current_question,
            topic=session.current_topic,
            difficulty=session.difficulty,
            covered_topics=session.covered_topics,
            turn_count=len(session.recent_answers),
        )


interview_service = InterviewService()
