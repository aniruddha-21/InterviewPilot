
from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
async def health_check():

    return {
        "status": "healthy",
        "application": "InterviewPilot",
        "message": "Backend is running successfully"
    }
