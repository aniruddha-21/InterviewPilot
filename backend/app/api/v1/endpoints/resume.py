from fastapi import APIRouter, File, HTTPException, UploadFile

from pydantic import ValidationError

from app.agents.llm_service import LLMServiceError
from app.core.config import settings
from app.schemas.candidate import ResumeAnalysis
from app.schemas.interview import InterviewPlan, InterviewPlanRequest
from app.services.resume_service import analyze_resume, build_profile, extract_pdf_text, generate_interview_plan

router = APIRouter()


async def read_pdf(file: UploadFile) -> bytes:
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=415, detail="Please upload a PDF resume.")

    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    contents = await file.read(max_bytes + 1)
    if not contents:
        raise HTTPException(status_code=400, detail="The uploaded PDF is empty.")
    if len(contents) > max_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"Resume exceeds the {settings.MAX_UPLOAD_SIZE_MB} MB upload limit.",
        )
    if not contents.startswith(b"%PDF-"):
        raise HTTPException(status_code=400, detail="The uploaded file is not a valid PDF.")
    return contents


@router.post("/profile")
async def create_profile(file: UploadFile = File(...)):
    contents = await read_pdf(file)
    try:
        return build_profile(extract_pdf_text(contents))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not read PDF: {exc}") from exc


@router.post("/analyze", response_model=ResumeAnalysis)
async def analyze_uploaded_resume(file: UploadFile = File(...)):
    contents = await read_pdf(file)
    try:
        text = extract_pdf_text(contents)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not read PDF: {exc}") from exc
    if not text:
        raise HTTPException(status_code=400, detail="No text could be extracted from this PDF.")
    try:
        return ResumeAnalysis(profile=await analyze_resume(text), extracted_text_characters=len(text))
    except LLMServiceError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail=f"Invalid profile returned by model: {exc}") from exc


@router.post("/plan", response_model=InterviewPlan)
async def create_interview_plan(request: InterviewPlanRequest):
    try:
        return await generate_interview_plan(request)
    except LLMServiceError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail=f"Invalid plan returned by model: {exc}") from exc
