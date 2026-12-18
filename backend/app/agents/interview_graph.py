from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from app.agents.llm_service import generate_json
from app.schemas.llm import InterviewDecision


class InterviewGraphState(TypedDict):
    role: str
    skills: list[str]
    difficulty: str
    planned_topics: list[str]
    current_topic: str
    current_question: str
    opening_question: str
    recent_answers: list[str]
    covered_topics: list[str]
    question: str
    topic: str


async def choose_question(state: InterviewGraphState) -> dict:
    """Generate one validated question using only compact per-turn state."""
    if state["opening_question"] and not state["recent_answers"]:
        return {
            "question": state["opening_question"],
            "topic": state["planned_topics"][0] if state["planned_topics"] else state["current_topic"],
        }

    remaining_topics = [topic for topic in state["planned_topics"] if topic not in state["covered_topics"]]
    topic_guidance = remaining_topics[0] if remaining_topics else state["current_topic"]
    prompt = (
        "Return JSON only with keys question, topic, difficulty, follow_up. "
        "difficulty must be junior, mid, or senior; follow_up must be boolean. "
        f"Interview role: {state['role']}. Candidate skills: {', '.join(state['skills']) or 'general programming'}. "
        f"Required difficulty: {state['difficulty']}. Current topic: {state['current_topic']}. "
        f"Suggested next topic: {topic_guidance}. Current question: {state['current_question']}. "
        f"Recent answers: {' | '.join(state['recent_answers'])}. "
        "Silently assess the answer. Ask exactly one concise technical follow-up when depth is missing; "
        "otherwise advance toward the suggested topic. Never include feedback, greetings, or an explanation."
    )
    decision = InterviewDecision.model_validate(await generate_json(prompt))
    return {"question": decision.question, "topic": decision.topic}


def build_interview_graph():
    graph = StateGraph(InterviewGraphState)
    graph.add_node("choose_question", choose_question)
    graph.add_edge(START, "choose_question")
    graph.add_edge("choose_question", END)
    return graph.compile()


interview_graph = build_interview_graph()
