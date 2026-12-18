from fastapi import APIRouter, HTTPException

from app.schemas.interview import AnswerRequest, InterviewStartRequest
from app.services.interview_service import interview_service

router = APIRouter()


@router.post("/start")
async def start_interview(request: InterviewStartRequest):
    return await interview_service.start(request)


@router.post("/{session_id}/answer")
async def submit_answer(session_id: str, request: AnswerRequest):
    try:
        return await interview_service.answer(session_id, request.answer)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Interview session not found.") from exc
