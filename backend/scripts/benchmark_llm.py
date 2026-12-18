"""Measure local Ollama generation latency without starting FastAPI."""
import asyncio
from pathlib import Path
import sys
from time import perf_counter

# Running a file inside scripts/ does not automatically put backend/ on sys.path.
BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.agents.llm_service import LLMServiceError, get_llm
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
    try:
        asyncio.run(main())
    except LLMServiceError as exc:
        print(f"Benchmark failed: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
