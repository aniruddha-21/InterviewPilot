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

4. Open `http://127.0.0.1:8000/docs`.

## API quick start

`GET /api/v1/health` verifies the backend.

`POST /api/v1/llm/test` accepts `{ "prompt": "Ask one Python interview question." }` and returns the response plus latency.

`POST /api/v1/resume/profile` accepts a PDF multipart field named `file` and returns extracted text and a preliminary profile.

`POST /api/v1/interviews/start`:

```json
{"role":"Python Developer","skills":["python","fastapi","sql"],"difficulty":"mid"}
```

Then send each candidate answer to `POST /api/v1/interviews/{session_id}/answer` with `{ "answer": "..." }`.

## Design principles

- Use Python for deterministic work; reserve the LLM for reasoning.
- Keep only compact, relevant interview state per turn.
- Generate the next question and defer deep evaluation until the final report stage.
- Keep the LLM provider behind a small interface so the interview engine is provider-agnostic.
