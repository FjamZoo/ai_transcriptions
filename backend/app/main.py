from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
from contextlib import asynccontextmanager

from app.core.config import settings
from app.api.routes import transcription
from app.services.transcription import transcription_service

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    logger.info("Starting Server")
    try:
        transcription_service.initialize()
        logger.info("Transcript server fully started.")
    except Exception as e:
        logger.error(f"Failed to initialize transcription server: {str(e)}")
    yield

    logger.info("Shutting down...")
    transcription_service.cleanup()


app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    transcription.router, prefix=settings.API_V1_STR, tags=["transcription"]
)


@app.get("/")
async def root():
    return {
        "message": "AI Transcription Service",
        "status": "running",
        "model": settings.WHISPER_MODEL,
        "backend": settings.WHISPER_BACKEND,
        "docs": "/docs",
    }


@app.get("/health")
async def health():
    return {"status": "healthy", "service": settings.PROJECT_NAME}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=5000, reload=True)
