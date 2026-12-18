# Performance baseline

Record local measurements here before adding voice components. The current `POST /api/v1/llm/test` response includes end-to-end request latency.

| Date | Provider/model | Prompt | Latency (ms) | GPU VRAM | System RAM | Notes |
| --- | --- | --- | ---: | --- | --- | --- |
| | Ollama / qwen3:4b | One Python interview question | | | | |
| 2026-12-18 | Ollama / qwen3:4b | One Python backend interview question (cold) | 27087.94 | Not recorded | Not recorded | End-to-end local benchmark completed successfully. |

Target for the text milestone: first useful response in under 1.5 seconds after warm-up. Record cold-start results separately.

## How to collect

Run `python scripts/benchmark_llm.py` from `backend` after setting `PYTHONPATH=.`. The script records one complete request; run it after starting Ollama (cold) and immediately again (warm).
