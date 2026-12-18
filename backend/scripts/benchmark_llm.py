"""Measure local Ollama generation latency without starting FastAPI."""
import asyncio
from time import perf_counter

from app.agents.llm_service import get_llm
from app.core.config import settings

PROMPT = "Ask one concise Python backend interview question."


async def main() -> None:
    started_at = perf_counter()
    response = await get_llm().ainvoke(PROMPT)
    elapsed_ms = (perf_counter() - started_at) * 1_000
    print(f"provider={settings.LLM_PROVIDER}")
    print(f"model={settings.OLLAMA_MODEL}")
    print(f"latency_ms={elapsed_ms:.2f}")
    print(f"response={response.content}")


if __name__ == "__main__":
    asyncio.run(main())
