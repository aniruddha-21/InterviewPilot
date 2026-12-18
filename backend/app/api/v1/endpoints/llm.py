
from time import perf_counter

from fastapi import APIRouter, HTTPException

from app.agents.llm_service import LLMServiceError, OllamaClient, generate_json, get_llm
from app.core.config import settings
from app.schemas.llm import InterviewDecision, LLMTestRequest, StructuredDecisionRequest

router = APIRouter()


@router.post("/test")
async def test_llm(request: LLMTestRequest):

    try:
        llm = get_llm()

        started_at = perf_counter()
        response = await llm.ainvoke(request.prompt)

        return {
            "provider": settings.LLM_PROVIDER,
            "model": settings.OLLAMA_MODEL if settings.LLM_PROVIDER == "ollama" else settings.GEMINI_MODEL,
            "latency_ms": round((perf_counter() - started_at) * 1000, 2),
            "model_response": response.content
        }

    except LLMServiceError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"LLM request failed: {exc}") from exc


@router.get("/status")
async def llm_status():
    """Return a fast local readiness check without generating tokens."""
    if settings.LLM_PROVIDER.lower() != "ollama":
        return {"provider": settings.LLM_PROVIDER, "configured_model": settings.GEMINI_MODEL, "ready": True}
    try:
        models = await get_llm().models()
    except LLMServiceError as exc:
        return {"provider": "ollama", "configured_model": settings.OLLAMA_MODEL, "ready": False, "detail": str(exc)}
    return {"provider": "ollama", "configured_model": settings.OLLAMA_MODEL, "ready": settings.OLLAMA_MODEL in models, "available_models": models}


@router.post("/next-question", response_model=InterviewDecision)
async def next_question(request: StructuredDecisionRequest):
    """Proof that local inference can produce validated state for the interview engine."""
    prompt = (
        "Return JSON only with keys question, topic, difficulty, follow_up. "
        "difficulty must be junior, mid, or senior and follow_up must be boolean. "
        f"You are interviewing a {request.role}. Skills: {', '.join(request.skills) or 'general programming'}. "
        f"Current topic: {request.current_topic}. Candidate answer: {request.answer}. "
        "Ask exactly one concise next technical question."
    )
    try:
        return InterviewDecision.model_validate(await generate_json(prompt))
    except LLMServiceError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=f"Invalid structured model output: {exc}") from exc
