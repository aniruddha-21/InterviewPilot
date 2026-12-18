
from functools import lru_cache
from types import SimpleNamespace

import httpx

from app.core.config import settings


@lru_cache
def get_llm():

    provider = settings.LLM_PROVIDER.lower()

    if provider == "ollama":
        return OllamaClient()

    if provider == "gemini":
        if not settings.GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY is required when LLM_PROVIDER=gemini")
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(
            model=settings.GEMINI_MODEL,
            google_api_key=settings.GOOGLE_API_KEY,
            temperature=0.3,
        )

    raise ValueError(f"Unsupported LLM provider: {provider}")


class OllamaClient:
    """Minimal async adapter matching the subset of the LangChain interface we use."""

    async def ainvoke(self, prompt: str) -> SimpleNamespace:
        payload = {
            "model": settings.OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0.3},
        }
        timeout = httpx.Timeout(90.0, connect=5.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(f"{settings.OLLAMA_BASE_URL}/api/generate", json=payload)
            response.raise_for_status()
        content = response.json().get("response", "").strip()
        if not content:
            raise ValueError("Ollama returned an empty response")
        return SimpleNamespace(content=content)
