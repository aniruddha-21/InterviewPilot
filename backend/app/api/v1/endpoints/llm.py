
from time import perf_counter

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.agents.llm_service import get_llm
from app.core.config import settings

router = APIRouter()


class LLMTestRequest(BaseModel):
    prompt: str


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

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"LLM request failed: {str(e)}"
        )
