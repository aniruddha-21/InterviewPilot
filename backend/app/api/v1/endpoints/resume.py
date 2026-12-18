from fastapi import APIRouter, File, HTTPException, UploadFile

from pydantic import ValidationError

from app.agents.llm_service import LLMServiceError
from app.schemas.candidate import ResumeAnalysis
from app.schemas.interview import InterviewPlan, InterviewPlanRequest
from app.services.resume_service import analyze_resume, build_profile, extract_pdf_text, generate_interview_plan

router = APIRouter()


@router.post("/profile")
async def create_profile(file: UploadFile = File(...)):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=415, detail="Please upload a PDF resume.")
    contents = await file.read()
    if not contents:
        raise HTTPException(status_code=400, detail="The uploaded PDF is empty.")
    try:
        return build_profile(extract_pdf_text(contents))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not read PDF: {exc}") from exc


@router.post("/analyze", response_model=ResumeAnalysis)
async def analyze_uploaded_resume(file: UploadFile = File(...)):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=415, detail="Please upload a PDF resume.")
    try:
        text = extract_pdf_text(await file.read())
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
