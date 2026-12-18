
from functools import lru_cache
import json
from types import SimpleNamespace

import httpx

from app.core.config import settings


class LLMServiceError(RuntimeError):
    """A provider failure safe to expose as an API error."""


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

    async def ainvoke(self, prompt: str, *, json_mode: bool = False) -> SimpleNamespace:
        payload = {
            "model": settings.OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0.3},
        }
        if json_mode:
            payload["format"] = "json"
        timeout = httpx.Timeout(settings.LLM_TIMEOUT_SECONDS, connect=5.0)
        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                response = await client.post(f"{settings.OLLAMA_BASE_URL}/api/generate", json=payload)
                response.raise_for_status()
        except httpx.ConnectError as exc:
            raise LLMServiceError("Cannot reach Ollama. Start Ollama and verify OLLAMA_BASE_URL.") from exc
        except httpx.TimeoutException as exc:
            raise LLMServiceError("Ollama request timed out. Try a smaller model or increase LLM_TIMEOUT_SECONDS.") from exc
        except httpx.HTTPStatusError as exc:
            detail = exc.response.text[:300]
            raise LLMServiceError(f"Ollama returned HTTP {exc.response.status_code}: {detail}") from exc
        content = response.json().get("response", "").strip()
        if not content:
            raise LLMServiceError("Ollama returned an empty response")
        return SimpleNamespace(content=content)

    async def models(self) -> list[str]:
        try:
            async with httpx.AsyncClient(timeout=httpx.Timeout(5.0, connect=3.0)) as client:
                response = await client.get(f"{settings.OLLAMA_BASE_URL}/api/tags")
                response.raise_for_status()
        except httpx.HTTPError as exc:
            raise LLMServiceError("Cannot reach Ollama. Start Ollama and verify OLLAMA_BASE_URL.") from exc
        return [model["name"] for model in response.json().get("models", [])]


async def generate_json(prompt: str) -> dict:
    """Request strict JSON and reject malformed model output before it reaches callers."""
    llm = get_llm()
    if isinstance(llm, OllamaClient):
        response = await llm.ainvoke(prompt, json_mode=True)
    else:
        response = await llm.ainvoke(prompt)
    try:
        return json.loads(response.content)
    except json.JSONDecodeError as exc:
        raise LLMServiceError("Model returned invalid JSON. Retry the request.") from exc
