from fastapi import APIRouter

from app.api.v1.endpoints import health, interview, llm, resume

api_router = APIRouter()

api_router.include_router(health.router, tags=["Health"])
api_router.include_router(
    llm.router,
    prefix="/llm",
    tags=["LLM"]
)
api_router.include_router(resume.router, prefix="/resume", tags=["Resume"])
api_router.include_router(interview.router, prefix="/interviews", tags=["Interviews"])
