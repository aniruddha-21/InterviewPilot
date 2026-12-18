
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.api.v1.router import api_router


app = FastAPI(
    title=settings.APP_NAME,
    description="Voice-first AI Mock Interview Platform",
    version="1.0.0",
    debug=settings.DEBUG
)


app.include_router(
    api_router,
    prefix=settings.API_V1_PREFIX
)

FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
