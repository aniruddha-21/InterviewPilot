# InterviewPilot

InterviewPilot is a voice-first AI mock interviewer. This repository currently delivers the deliberately smaller first milestone: a configurable local LLM backend, PDF resume profiling, and an adaptive text-based technical interview loop.

## Current capabilities

- FastAPI service with health and Swagger endpoints
- Local Ollama (`qwen3:4b` by default) or Gemini provider selection
- LLM smoke-test endpoint with latency measurement
- PDF resume text extraction with PyMuPDF and deterministic first-pass skills profile
- Stateful, one-question-at-a-time text interview API that keeps only recent answers in context

Voice transport, STT, TTS, VAD, LiveKit, reports, and persistent multi-user storage are planned next. They are intentionally not represented as complete features yet.

## Run locally

1. Install [Ollama](https://ollama.com/) and run `ollama pull qwen3:4b`.
2. Create `backend/.env` from `backend/.env.example` (or use the existing file).
3. From `backend`, activate the virtual environment and install dependencies:

   ```powershell
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   uvicorn app.main:app --reload
   ```

4. Open `http://127.0.0.1:8000/` for the InterviewPilot application, or `http://127.0.0.1:8000/docs` for Swagger.

## Application flow

The main application at `/` is designed for a fast presentation:

1. Upload a PDF resume to prefill the profile, or enter the target role, candidate skills, and a short experience summary.
2. Select **Generate plan & start interview**.
3. Answer each interviewer prompt; every response includes brief feedback and a distinct next question.

The page uses the same FastAPI endpoints as Swagger, so it remains fully local and works with the configured Ollama model.

## API quick start

`GET /api/v1/health` verifies the backend.

`GET /api/v1/llm/status` checks whether Ollama is reachable and whether the configured model has been pulled.

`POST /api/v1/llm/test` accepts `{ "prompt": "Ask one Python interview question." }` and returns the response plus latency. Provider failures return a clear `503` instead of an opaque server error.

`POST /api/v1/llm/next-question` accepts an answer and returns a Pydantic-validated JSON interview decision, proving that the LLM can safely feed the future interview graph.

`POST /api/v1/resume/profile` accepts a PDF multipart field named `file` and returns a fast deterministic preliminary profile.

`POST /api/v1/resume/analyze` accepts the same PDF and uses one structured LLM call to extract skills, experience, projects, strengths, and targeted interview focus areas. Use `POST /api/v1/resume/plan` with that profile's summary and skills to generate a personalized interview plan.

`POST /api/v1/interviews/start`:

```json
{"role":"Python Developer","skills":["python","fastapi","sql"],"difficulty":"mid"}
```

Then send each candidate answer to `POST /api/v1/interviews/{session_id}/answer` with `{ "answer": "..." }`.

For a resume-driven session, include the complete object returned by `/resume/plan` as `interview_plan`. Its opening question is used immediately without another LLM call; each later answer is routed through a compact LangGraph state containing only the plan topics, current question, two recent answers, and covered topics.

## Benchmark locally

With Ollama running and `qwen3:4b` pulled, run this from `backend`:

```powershell
$env:PYTHONPATH = "."
python scripts/benchmark_llm.py
```

Copy the output latency into `docs/performance-baseline.md`. Run once after a cold start and again after the model is warm.

## Design principles

- Use Python for deterministic work; reserve the LLM for reasoning.
- Keep only compact, relevant interview state per turn.
- Generate the next question and defer deep evaluation until the final report stage.
- Keep the LLM provider behind a small interface so the interview engine is provider-agnostic.
