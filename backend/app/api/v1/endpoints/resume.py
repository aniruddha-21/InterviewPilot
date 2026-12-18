from fastapi import APIRouter, File, HTTPException, UploadFile

from app.services.resume_service import build_profile, extract_pdf_text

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
